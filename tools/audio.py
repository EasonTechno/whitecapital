"""Generate 白都's original score, factory soundscape and switchgear.

Run python3 tools/audio.py with NumPy, SciPy and ffmpeg (libvorbis) installed.
A fixed seed, no samples. Each scene gets its own random stream. The score,
air and flywheel are circular mixes: events and reverb wrap past the loop.
"""
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1] / 'art' / 'audio'
RATE = 44100
BEAT = 60 / 72
TAU = 2 * math.pi
F32 = np.float32


def clock(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def tone(frequency, t, phase=0):
    return np.sin(TAU * frequency * t + phase)


def noise(rng, t, low, high):
    sos = signal.butter(2, [low, high], btype='bandpass', fs=RATE, output='sos')
    sample = signal.sosfilt(sos, rng.standard_normal(len(t)))
    return sample / sample.std()


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def envelope(t, attack, release):
    return (1 - np.exp(-t / attack)) * np.exp(-t / release)


def body(t, partials, decay):
    """A collection of resonant modes excited with a single impulse."""
    return sum(
        gain * tone(f, t) * envelope(t, .0006, decay * tail)
        for f, gain, tail in partials
    )


class Mix:
    def __init__(self, seconds, seed, loop=True):
        self.data = np.zeros((2, round(seconds * RATE)), F32)
        self.rng = np.random.default_rng(seed)
        self.loop = loop

    def add(self, when, sample, gain=1, pan=0):
        start = round(when * RATE) % self.data.shape[1]
        sample = np.asarray(sample, F32)
        length = min(len(sample), self.data.shape[1] - start)
        lr = np.sqrt([1 - pan, 1 + pan]) * gain
        for dest, scale in zip(self.data, lr):
            dest[start:start + length] += sample[:length] * scale
            if self.loop and length < len(sample):
                dest[:len(sample) - length] += sample[length:] * scale

    def space(self, length, amount):
        """Uneven first reflections and a diffusing, progressively darker tail."""
        t = clock(length)
        mono = self.data.mean(axis=0)
        for i, channel in enumerate(self.data):
            response = np.zeros_like(t)
            for band, rt, amp in [((130, 1050), 6, 1), ((1050, 4600), 11, .42),
                                  ((4600, 10800), 23, .22)]:
                response += amp * noise(self.rng, t, *band) * np.exp(-rt * t / length)
            response *= np.clip((t - length * .009) * 130, 0, 1)
            response /= np.linalg.norm(response)
            for j, delay in enumerate([.012, .021, .029, .037]):
                response[round(RATE * (delay + i * .002))] += (-1) ** j * .31
            wet = signal.oaconvolve(mono, response.astype(F32)) * amount
            channel += wet[:len(channel)]
            if self.loop:
                tail = wet[len(channel):]
                channel[:len(tail)] += tail

    def write(self, name, peak=.75, gain=1.0):
        data = self.data
        if peak is not None:
            data *= peak / np.max(np.abs(data))
        data *= gain
        if not self.loop:
            data[:, -441:] *= np.linspace(1, 0, 441)
        assert np.isfinite(data).all() and abs(data).max() <= 1
        rms = 20 * np.log10(np.sqrt((data ** 2).mean()))
        crest = 20 * np.log10(abs(data).max())
        print(f'{name:10s} RMS {rms:5.1f}  peak {crest:5.1f} dBFS', flush=True)
        if self.loop:
            subprocess.run([
                'ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le',
                '-ar', str(RATE), '-ac', '2', '-i', 'pipe:0',
                '-c:a', 'libvorbis', '-q:a', '3', str(ROOT / f'{name}.ogg')
            ], input=data.T.astype('<f4', copy=False).tobytes(), check=True)
        else:
            wavfile.write(ROOT / f'{name}.wav', RATE, (data.T * 32766).astype('<i2'))


@lru_cache(maxsize=96)
def felt(note, firm=False):
    """Slightly inharmonic wire pairs, a felt impact, and a wooden soundboard."""
    rng = np.random.default_rng(note)
    f = hz(note)
    t = clock(7.5 if note < 61 else 5.8)
    release = 1.6 * (180 / f) ** .24
    metal = .00016 * (f / 300) ** .38
    sample = np.zeros_like(t)
    for k, gain in enumerate([1, .57, .29, .13, .08, .039, .022, .011], 1):
        freq = f * k * math.sqrt(1 + metal * k ** 2)
        wave = .56 * tone(freq, t) + .44 * tone(freq * 1.00125, t, .13 * k)
        duration = release / (1 + .13 * (k - 1) ** 2)
        if firm and k > 2:
            gain *= 1.65
        sample += gain * wave * envelope(t, .0025 + .0006 * k, duration)
    sample += .065 * noise(rng, t, 295, 2550) * envelope(t, .0015, .021)
    sample += .18 * body(t, [(119, .57, 1), (255, .18, .3)], .063)
    sample[-RATE // 3:] *= np.linspace(1, 0, RATE // 3)
    return (sample * (min(1.6, (230 / f) ** .28))).astype(F32)


def celesta(note, duration=.78):
    t = clock(5 * duration)
    f = hz(note)
    shape = [(f, .8, 1), (f * 2.009, .37, .48), (f * 3.97, .18, .22),
             (f * 6.21, .07, .082), (f * 8.18, .024, .047)]
    res = body(t, shape, duration)
    res[-1200:] *= np.linspace(1, 0, 1200)
    return res.astype(F32)


def bowed(mix, when, note, gain, pan, duration):
    """Slow glass harmonics over a slightly wandering lower string."""
    t = clock(duration)
    f = hz(note)
    env = np.sin(math.pi * t / duration) ** 1.7
    drift = .00048 * tone(.29, t, pan) + .000077 * tone(4.5, t, f)
    for side in (-1, 1):
        u = t + drift * side
        freq = f * (1 + side * .0011)
        sample = tone(freq, u) + .28 * tone(freq * 2, u) + .1 * tone(freq * 3, u)
        mix.add(when, env * sample, gain * .5, side * .52 + pan)


# 冬季时刻表 / Winter Timetable. Four eight-bar phrases, each revisited
# in a different register. Voicings are bass, tenor, two inner voices.
A = [(35, 54, 61, 62), (31, 50, 59, 66), (38, 57, 61, 66), (33, 52, 59, 61),
     (40, 55, 62, 66), (30, 50, 57, 61), (31, 54, 59, 62), (33, 52, 57, 62)]
B = [(31, 50, 59, 66), (33, 52, 57, 61), (35, 54, 57, 62), (42, 52, 57, 61),
     (40, 50, 55, 59), (38, 54, 57, 64), (37, 52, 57, 61), (33, 52, 59, 64)]
C = [(26, 50, 57, 66), (33, 52, 61, 64), (35, 54, 62, 69), (31, 50, 59, 66),
     (28, 52, 59, 62), (30, 50, 57, 64), (31, 54, 59, 62), (33, 52, 57, 64)]
D = [(35, 54, 57, 62), (31, 50, 57, 59), (40, 55, 59, 62), (30, 50, 57, 61),
     (31, 54, 59, 62), (38, 54, 57, 64), (33, 52, 59, 62), (33, 52, 57, 61)]

# Rhythms are specified in eighth notes within the individual bar.
MOTIF = [
    [(1, 73), (3, 74), (6, 78)], [(2, 76), (4, 74)], [(0, 69), (5, 73), (7, 76)],
    [(2, 71)], [(1, 71), (4, 78), (7, 76)], [(2, 74), (6, 69)], [(3, 71)], [],
]
ANSWER = [
    [(0, 78), (4, 76), (5, 74)], [(1, 73), (4, 69)], [(3, 71), (7, 73)],
    [(0, 69)], [(2, 67), (5, 71), (7, 74)], [(3, 76)], [(0, 73), (6, 71)], [(2, 69)],
]
RETURN = [
    [(2, 74), (5, 76)], [(0, 81), (4, 76), (6, 73)], [(1, 74), (3, 78)],
    [(0, 83), (6, 81)], [(1, 79), (4, 78)], [(0, 76), (6, 74)], [(1, 71), (4, 74)], [],
]


def score():
    mix = Mix(64 * 4 * BEAT, 310)
    rng = mix.rng
    # Lead is first a single piano, then shadowed by an overhead music box.
    sections = [(A, MOTIF, .55), (B, ANSWER, .73), (C, RETURN, .85), (D, MOTIF, .48),
                (B, ANSWER, .63), (C, RETURN, 1), (A, MOTIF, .87), (D, ANSWER, .45)]
    for section, (chords, melody, strength) in enumerate(sections):
        for bar, ((bass, tenor, mid, top), line) in enumerate(zip(chords, melody)):
            begin = ((section * 8 + bar) * 4 + .08) * BEAT

            def hit(beat, note, gain, bright=False):
                delay = rng.normal(0, .014)
                level = gain * rng.uniform(.93, 1.06) * (.54 + .46 * strength)
                pan = np.clip((note - 59) / 82 + rng.normal(0, .045), -.38, .38)
                mix.add(begin + beat * BEAT + delay, felt(note, bright), level, pan)

            if section == 7 and bar == 7:
                continue
            hit(0, bass, .47)
            if section not in [0, 7] or bar % 2:
                bowed(mix, begin - .91, bass + 12, .28 * strength, -.16, BEAT * 6.25)
                bowed(mix, begin - .43, top, .18 * strength, .23, BEAT * 5.65)
            if strength >= .7:
                events = [(0.51, tenor, .31), (1, mid, .32), (1.53, top, .36),
                          (2.5, tenor, .26), (3, mid, .26), (3.5, top, .2)]
                for beat, note, vol in events:
                    if beat < 2 or bar % 4 < 3:
                        hit(beat, note, vol, strength > .9)
                if section in [2, 5] and bar < 7:
                    hit(2, bass + 12, .28)
            elif section == 7 or section == 3:
                hit(.52, tenor, .27)
                hit(1.52, top, .27)
                if bar % 2 == 0:
                    hit(2.53, mid, .24)
            else:
                hit(.49, tenor, .35)
                hit(1.5, mid, .32)
                hit(2.02, top, .26)
            for index, (eighth, note) in enumerate(line):
                if section == 3 and bar % 2:
                    continue
                if section == 7 and bar > 4:
                    continue
                if section == 4 or section == 7:
                    note -= 12
                beat = eighth / 2
                hit(beat, note, .62 if index == 0 else .53, strength > .8)
                if section in [1, 3, 5, 6] and index == 0:
                    mix.add(begin + (beat + .04) * BEAT, celesta(note + 12), .123,
                            -.46 if bar % 2 else .32)
            if section in [2, 4, 5, 6] and bar % 4 != 3:
                # Mechanical escapement percussion, always tucked behind the keys.
                for half in range(8):
                    t = clock(.083)
                    tick = noise(rng, t, 1300, 5600) * envelope(t, .0011, .011)
                    mix.add(begin + half * .5 * BEAT, tick,
                            .016 if half % 2 else .031, -.45 if half % 2 else .35)
    mix.space(3.45, .29)
    mix.write('timetable', .8)


def ambience():
    # The field and the powered machinery are deliberately separate layers.
    yard = Mix(8 * 4 * BEAT, 257)
    rng = yard.rng
    t = clock(4 * BEAT)
    for step in range(16):
        # Overlapping pressure swells add up to a continuous band of sound.
        for pan in (-.6, .6):
            air = noise(rng, t, 83, 590) + .13 * noise(rng, t, 650, 3400)
            air *= np.sin(np.pi * t / t[-1]) ** 1.25
            yard.add(step * 2 * BEAT, air, rng.uniform(.18, .27), pan)
    for beat, pan, note in [(2, -.62, 50), (19, .73, 45)]:
        # Far horn and a quiet echo from across the yard.
        u = clock(4.65)
        f = hz(note)
        horn = (tone(f, u) + .44 * tone(2 * f, u) + .33 * tone(f * 1.502, u))
        horn *= envelope(u, .42, 1.02) * np.clip((u[-1] - u) / .3, 0, 1)
        yard.add(beat * BEAT, horn, .15, pan)
        yard.add(beat * BEAT + .49, horn, .086, -pan)
    yard.space(1.8, .21)
    yard.write('yard')

    motor = Mix(4 * 4 * BEAT, 277)
    rng = motor.rng
    t = clock(16 * BEAT)
    # Integer rotations over the loop: no discontinuity at the seam.
    shaft = (tone(54, t) + .47 * tone(108, t) + .13 * tone(216, t))
    motor.add(0, shaft * (.16 + .032 * tone(1.2, t)), 1)
    for beat in range(16):
        t = clock(.91)
        air = noise(rng, t, 570, 3500) * envelope(t, .042, .152)
        motor.add((beat + .06) * BEAT, air, rng.uniform(.12, .23), .48)
        for pos, pitch, gain in [(0, 1, .55), (.25, 2.3, .14), (.53, 1.4, .3)]:
            t = clock(.35)
            bob = body(t, [(83 * pitch, 1., 1), (271 * pitch, .58, .46),
                           (756 * pitch, .19, .21)], .045)
            bob += noise(rng, t, 198, 1700) * envelope(t, .002, .037)
            motor.add((beat + pos) * BEAT, bob, gain, -.32 + pos)
    for beat in [3, 11]:
        t = clock(2.4)
        steam = noise(rng, t, 1480, 7500) * envelope(t, .108, .45)
        motor.add(beat * BEAT, steam, .14, -.52)
    motor.space(.97, .19)
    motor.write('drive')


def cues():
    # All buttons share the same two-piece metal switch assembly.
    def latch(mix, when, pitch=1., gain=1., pan=0.):
        t = clock(.17)
        taps = [(390, .59, .9), (1320, .6, .51), (2760, .41, .32), (3600, .34, .23)]
        spring = body(t, [(f * pitch, a, d) for f, a, d in taps], .029)
        spring += .48 * noise(mix.rng, t, 2200, 8700) * envelope(t, .0002, .006)
        mix.add(when, spring, gain, pan)

    def stop(mix, when, gain):
        t = clock(.42)
        impact = body(t, [(97, 1., 1), (216, .64, .8), (432, .23, .43)], .07)
        impact += noise(mix.rng, t, 70, 980) * envelope(t, .0009, .03) * .68
        mix.add(when, impact, gain)

    def exhaust(mix, when, gain):
        t = clock(.49)
        steam = noise(mix.rng, t, 880, 4610) * envelope(t, .018, .072)
        mix.add(when, steam, gain, .29)

    click = Mix(.23, 10, False)
    latch(click, 0, 1.29, .65)
    latch(click, .034, .96, .43)
    click.write('click', .43)

    select = Mix(.38, 11, False)
    latch(select, 0, .82, .51)
    latch(select, .047, 1.37, .29)
    select.add(.018, celesta(78, .073), .32)
    select.space(.16, .1)
    select.write('select', .45)

    build = Mix(.78, 12, False)
    stop(build, 0, .98)
    exhaust(build, .026, .33)
    latch(build, .084, .68, .59, -.26)
    latch(build, .133, 1.15, .43, .17)
    build.add(.108, celesta(62, .139), .33)
    build.space(.45, .19)
    build.write('build', .79)

    remove = Mix(.61, 13, False)
    exhaust(remove, .003, .46)
    for k in range(5):
        latch(remove, k * .039, 1.35 - .154 * k, .34, -.23 + k * .1)
    stop(remove, .21, .51)
    remove.space(.32, .14)
    remove.write('remove', .6)

    denied = Mix(.44, 14, False)
    latch(denied, 0, .63, .23)
    t = clock(.245)
    for when, f in [(0, 208), (.1, 165)]:
        denied.add(when, body(t, [(f, .69, 1), (2.04 * f, .22, .6)], .046))
    denied.write('error', .41)

    save = Mix(.54, 15, False)
    latch(save, .002, 1.21, .4, -.17)
    latch(save, .075, .86, .32, .17)
    save.add(.078, celesta(81, .095), .34)
    save.write('save', .41)

    for idx, (name, notes) in enumerate([('reward', [62, 69, 73, 78]),
                                         ('research', [59, 66, 71, 74, 81])]):
        fanfare = Mix(2.25, 16 + idx, False)
        latch(fanfare, 0, .86, .28)
        fanfare.add(0, felt(notes[0] - 12), .47)
        for k, note in enumerate(notes):
            start = .033 + k * (.119 - idx * .034)
            fanfare.add(start, celesta(note, .391), .52, -.52 + .25 * k)
            fanfare.add(start, felt(note), .36)
        fanfare.space(1.33, .24)
        fanfare.data[:, -RATE:] *= np.linspace(1, 0, RATE)
        fanfare.write(name, .67)


if __name__ == '__main__':
    ROOT.mkdir(exist_ok=True, parents=True)
    cues()
    ambience()
    score()
