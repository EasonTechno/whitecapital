"""Validate the on-disk WCM1 geometry and the in-game catalogue without importing Godot."""
from collections import Counter
from hashlib import sha256
from json import loads
from math import cos, sin, radians, isfinite
from pathlib import Path
import re
from struct import iter_unpack, unpack_from
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
# Match World.study(): yaw 39°, elevation 29°. The profile is an order-independent
# check on the projected outline, separate from the exact position-buffer digest.
CX, SX = cos(radians(39)), sin(radians(39))
CY, SY = cos(radians(29)), sin(radians(29))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_motion(meta, first):
    def number(key):
        value = meta.get(key)
        require(type(value) in (int, float) and isfinite(value), f"invalid {key}")
        return value

    def vector(key):
        v = meta.get(key)
        require(isinstance(v, list) and len(v) == 3 and
                all(type(c) in (int, float) and isfinite(c) for c in v), f"invalid {key}")
        return sum(c * c for c in v)

    mode = meta.get("mode")
    if first:
        require(mode == "fixed", "missing fixed base")
        return
    require(mode in ("spin", "hinge", "slide"), f"invalid motion {mode!r}")
    if mode != "spin":
        require(number("period") > 0, "non-positive period")
    if mode == "slide":
        require(vector("offset") > 0, "zero travel")
    else:
        vector("pivot")
        require(abs(vector("axis") - 1) < 1e-5, "rotation axis is not a unit vector")
        require(number("speed" if mode == "spin" else "angle") != 0, "zero rotation")


def check_mesh(path):
    """Return vertex, triangle and actuator totals plus position and outline fingerprints."""
    data = path.read_bytes()
    cursor = 0

    def take(n):
        nonlocal cursor
        start = cursor
        cursor += n
        require(cursor <= len(data), "truncated mesh")
        return data[start:cursor]

    def u32():
        return int.from_bytes(take(4), "little")

    def block(expected):
        packed, size = u32(), u32()
        require(size == expected, f"block length {size}, expected {expected}")
        stream = zlib.decompressobj()
        raw = stream.decompress(take(packed), expected + 1)
        require(len(raw) == size and stream.eof and not stream.unused_data, "invalid zlib block")
        return raw

    require(take(4) == b"WCM1", "invalid magic")
    groups = u32()
    require(groups > 0, "empty mesh")
    digest = sha256()
    profile = {}
    vertices = triangles = 0
    for i in range(groups):
        meta = loads(take(u32()))
        require(isinstance(meta, dict), "invalid group metadata")
        check_motion(meta, i == 0)
        nv, ni = meta.get("vertices"), meta.get("indices")
        require(type(nv) is int and nv >= 3 and type(ni) is int and ni >= 3 and ni % 3 == 0,
                f"invalid group {i} vertex or index count")
        vertices += nv
        triangles += ni // 3
        raw = block(nv * 12)
        digest.update(raw)
        points = list(iter_unpack("<fff", raw))
        for x, y, z in set(points):
            require(isfinite(x + y + z), "non-finite vertex")
            column = round(32 * (CX * x - SX * z))
            height = round(32 * (CY * y - SY * (SX * x + CX * z)))
            if column not in profile or profile[column] < height:
                profile[column] = height
        for x, y, z in iter_unpack("<fff", block(nv * 12)):
            if not 0.9999 < x*x + y*y + z*z < 1.0001:
                raise ValueError(f"group {i}: invalid normal")
        for r, g, b, a in iter_unpack("<ffff", block(nv * 16)):
            if not (0 <= r == g == b <= 1 and a == 1):
                raise ValueError(f"group {i}: invalid opaque grayscale")
        for a, b, c in iter_unpack("<III", block(ni * 4)):
            if a >= nv or b >= nv or c >= nv:
                raise ValueError(f"group {i}: out-of-bounds triangle index")
            if points[a] == points[b] or points[a] == points[c] or points[b] == points[c]:
                raise ValueError(f"group {i}: collapsed triangle")
    require(cursor == len(data), "trailing mesh data")
    return vertices, triangles, groups - 1, digest.digest(), tuple(sorted(profile.items()))


def check_plate(path):
    # Image.save_webp(lossy=false) produces one VP8L chunk. Hash just that chunk
    # so padding and container metadata cannot make duplicate images look distinct.
    data = path.read_bytes()
    require(len(data) > 25, "truncated WebP")
    riff, size, tag, kind, length, signature, bits = unpack_from("<4sI4s4sIBI", data)
    require((riff, tag, kind, signature) == (b"RIFF", b"WEBP", b"VP8L", 0x2F), "expected lossless WebP")
    require(size + 8 == len(data) == 20 + length + (length & 1), "bad RIFF or VP8L length")
    width, height = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    require((width, height) == (216, 216) and bits >> 29 == 0, "wrong plate size or VP8L version")
    return sha256(data[20:20 + length]).digest()


def catalog():
    source = (ROOT / "sim/catalog.gd").read_text(encoding="utf-8")
    section = re.search(r"(?ms)^const\s+BUILD\s*=\s*\{(.*?)^\}", source)
    require(section, "missing BUILD dictionary")
    names = re.findall(r'(?m)^\s*"([a-z0-9_]+)"\s*:', section.group(1))
    require(len(names) == len(set(names)) and "rail" in names, "duplicate BUILD key or missing rail")
    return set(names)


def check():
    names = catalog()
    specs = loads((ART / "specs.json").read_text(encoding="utf-8"))
    require(isinstance(specs, dict), "bad specs.json")
    models = {"railx" if name == "rail" else name for name in names}
    plates = {p.stem for p in (ART / "plates").glob("*.webp")}
    meshes = {p.stem for p in ART.glob("*.bin")}
    require(not models - meshes, f"missing BUILD meshes: {sorted(models - meshes)}")
    require(plates == names, f"plate/BUILD mismatch: {sorted(plates ^ names)}")
    require(meshes == set(specs), f"mesh/specs mismatch: {sorted(meshes ^ set(specs))}")

    seen = {"positions": {}, "outline": {}, "plate": {}}
    stats = Counter()

    def unique(kind, digest, name):
        other = seen[kind].setdefault(digest, name)
        require(other == name, f"duplicate {kind}: {name} and {other}")

    for name in sorted(meshes):
        try:
            nv, nt, moves, fingerprint, outline = check_mesh(ART / f"{name}.bin")
            spec = specs[name]
            require(isinstance(spec, list) and len(spec) == 3 and all(type(n) is int for n in spec)
                    and spec[0] > 0 and spec[1:] == [nt, moves], "wrong [parts, triangles, motion] in specs.json")
            unique("positions", fingerprint, name)
            if name in models:
                require(name == "railx" or moves > 0, "no animated part")
                unique("outline", outline, name)
                stats.update(vertices=nv, triangles=nt, motions=moves, parts=spec[0])
        except (ValueError, OSError, zlib.error) as exc:
            raise ValueError(f"{name}.bin: {exc}") from exc
    for name in sorted(names):
        try:
            unique("plate", check_plate(ART / "plates" / f"{name}.webp"), name)
        except (ValueError, OSError) as exc:
            raise ValueError(f"{name}.webp: {exc}") from exc
    print(f"OK: {len(meshes)} WCM1 meshes, {len(models)} catalogue models and {len(plates)} unique plates.")
    print("Catalogue totals:", ", ".join(f"{value:,} {key}" for key, value in stats.items()))


if __name__ == "__main__":
    try:
        check()
    except (ValueError, OSError) as error:
        sys.exit(f"Model check failed: {error}")
