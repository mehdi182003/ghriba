class_name Teryel
extends Node3D
## The ogress: a rigged body, a few clips, and the patience to stand still.

var anim: AnimationPlayer
var corps: Node3D
var _mats: Array[ShaderMaterial] = []
var _corps_rayon: CollisionShape3D


func _ready() -> void:
	corps = (load("res://assets/models/teryel.glb") as PackedScene).instantiate()
	add_child(corps)
	var m := Matieres.new()
	var faits := {}
	for mi: MeshInstance3D in corps.find_children("*", "MeshInstance3D", true, false):
		mi.extra_cull_margin = 1.0
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for s in mi.mesh.get_surface_count():
			var n := Monde._nom(mi, s)
			if n not in faits:
				faits[n] = m.creature(n)
				_mats.append(faits[n])
			mi.set_surface_override_material(s, faits[n])
	anim = corps.find_children("*", "AnimationPlayer", true, false)[0]
	for c in ["attente", "tissage", "marche"]:
		anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	var b := StaticBody3D.new()               # only the torch ray sees it (layer 2)
	b.collision_layer = 2
	b.collision_mask = 0
	var cs := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = .22
	c.height = 2.0
	cs.shape = c
	cs.position.y = 1.0
	b.add_child(cs)
	add_child(b)
	_corps_rayon = cs
	jouer("attente")
	cacher()


func jouer(clip: String, vitesse := 1.0, fondu := .4) -> void:
	anim.play(clip, fondu, vitesse)


func montrer(p: Vector3, regarde: Vector3, clip := "attente") -> void:
	global_position = p
	var d := regarde - p
	rotation.y = atan2(d.x, d.z)             # she faces +Z
	jouer(clip, 1.0, 0.0)
	visible = true
	_corps_rayon.disabled = false


func cacher() -> void:
	visible = false
	_corps_rayon.disabled = true


func tourner_vers(p: Vector3, dt: float, k := 2.0) -> void:
	var d := p - global_position
	rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-dt * k))


func ambiance(c: Color) -> void:
	for m in _mats:
		m.set_shader_parameter("ambient", Vector3(c.r, c.g, c.b))
