class_name Sons
extends Node3D
## Sound: beds that fade, one-shots placed in space.

var lits := {}
var _cible := {}


func _ready() -> void:
	for n: String in ["pluie", "vent", "nappe", "tension", "coeur", "souffle"]:
		var p := AudioStreamPlayer.new()
		p.stream = _s(n + "_boucle")
		p.volume_linear = 0
		add_child(p)
		p.play()
		lits[n] = p
		_cible[n] = 0.0
	_source("feu", Vector3(1.25, 0, -14.7), 7)
	_source("neige", Vector3(-1.8, .8, -6.5), 6)
	_source("tonalite", Vector3(.72, .85, -2.8), 3)
	_source("bourdon_ampoule", Vector3(0, 2.4, -2.6), 3.5)
	_source("metier", Vector3(0, 1, -17.3), 9)


func _s(n: String) -> AudioStream:
	return load("res://assets/audio/%s.ogg" % n)


func _source(n: String, p: Vector3, portee: float) -> void:
	var a := AudioStreamPlayer3D.new()
	a.stream = _s(n + "_boucle")
	a.position = p
	a.unit_size = portee * .35
	a.max_distance = portee * 3.0
	a.volume_linear = 0
	add_child(a)
	a.play()
	lits[n] = a
	_cible[n] = 0.0


func lit(n: String, v: float) -> void:
	_cible[n] = v


func _process(dt: float) -> void:
	for n: String in lits:
		lits[n].volume_linear = move_toward(lits[n].volume_linear, _cible[n], dt * .7)


func joue(n: String, p := Vector3.INF, v := 1.0, hauteur := 1.0) -> void:
	var a: Node
	if p == Vector3.INF:
		a = AudioStreamPlayer.new()
	else:
		a = AudioStreamPlayer3D.new()
		a.position = p
		a.unit_size = 4.0
		a.max_distance = 40.0
	a.stream = _s(n)
	a.volume_linear = v
	a.pitch_scale = hauteur
	add_child(a)
	a.play()
	a.finished.connect(a.queue_free)


func pas(p: Vector3, terre: bool) -> void:
	joue(("pas_terre_%d" if terre else "pas_carreaux_%d") % randi_range(1, 5), p, .55, randf_range(.92, 1.08))
