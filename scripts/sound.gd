extends Node
## Factory score and switch sounds. The production rate only changes the mix,
## never the pitch of a sustained note. All three beds share a 72 BPM clock.

const SCORE = preload("res://art/audio/timetable.ogg")
const AIR = preload("res://art/audio/yard.ogg")
const DRIVE = preload("res://art/audio/drive.ogg")
const CUES = {
	"click": preload("res://art/audio/click.wav"),
	"select": preload("res://art/audio/select.wav"),
	"build": preload("res://art/audio/build.wav"),
	"remove": preload("res://art/audio/remove.wav"),
	"error": preload("res://art/audio/error.wav"),
	"save": preload("res://art/audio/save.wav"),
	"reward": preload("res://art/audio/reward.wav"),
	"research": preload("res://art/audio/research.wav"),
}
const POOL_SIZE := 8

var enabled := true:
	set(value):
		enabled = value
		if not value:
			for voice in _voices:
				voice.stop()
var music := true

var _score: AudioStreamPlayer
var _air: AudioStreamPlayer
var _drive: AudioStreamPlayer
var _voices: Array[AudioStreamPlayer] = []
var _index := 0
var _target := 0.0
var _activity := 0.0
var _master := 0.0
var _music := 0.0
var _last_tap := -100
var _random := RandomNumberGenerator.new()


func _ready() -> void:
	# Skip decoding background loops in CI or on machines without audio.
	if AudioServer.get_driver_name() == "Dummy":
		set_process(false)
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	_score = _bed(SCORE)
	_air = _bed(AIR)
	_drive = _bed(DRIVE)
	for i in POOL_SIZE:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)


func _bed(stream: AudioStreamOggVorbis) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	stream.loop = true
	player.stream = stream
	player.volume_linear = 0.0
	add_child(player)
	player.play()
	return player


func play(id: String) -> void:
	if not enabled or _voices.is_empty() or not CUES.has(id):
		return
	# A whole row of rails may be laid down in one mouse motion.
	var tactile := id in ["build", "remove", "click", "select", "error"]
	if tactile:
		var now := Time.get_ticks_msec()
		if now - _last_tap < 47:
			return
		_last_tap = now
	var voice := _voices[_index]
	_index = (_index + 1) % POOL_SIZE
	voice.stream = CUES[id]
	voice.volume_db = -7.0 if tactile else -8.5
	voice.pitch_scale = _random.randf_range(0.966, 1.034) if tactile else 1.0
	voice.play()


func ambience(activity: float) -> void:
	_target = clampf(activity, 0.0, 1.0)


func _process(delta: float) -> void:
	_activity = lerpf(_activity, _target, 1.0 - exp(-1.8 * delta))
	_master = move_toward(_master, 1.0 if enabled else 0.0, delta * 8.0)
	_music = move_toward(_music, 1.0 if music else 0.0, delta * 4.0)
	_score.volume_linear = _master * _music * 0.25
	_air.volume_linear = _master * (0.041 + _activity * 0.014)
	_drive.volume_linear = _master * _activity * 0.19
