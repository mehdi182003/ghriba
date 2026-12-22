class_name Teryel
extends Node3D
## The ogress: a rigged body, a few clips, and the patience to stand still.

var anim: AnimationPlayer
var corps: Node3D
var _mats: Array[ShaderMaterial] = []
var _corps_rayon: CollisionShape3D
var _sq: Skeleton3D
var _yeux: Array[int] = []
var _saccade := Vector3.ZERO
var _prochaine := 0.0


func _ready() -> void:
	corps = (load("res://assets/models/teryel.glb") as PackedScene).instantiate()
	add_child(corps)
	var m := Matieres.new()
	var faits := {}
	_sq = corps.find_children("*", "Skeleton3D", true, false)[0]
	var ch := MeshInstance3D.new()            # strand hair shares the skin of her body
	ch.mesh = load("res://assets/models/cheveux.res")
	for mi: MeshInstance3D in _sq.find_children("*", "MeshInstance3D", true, false):
		if mi.skin and mi.skin.get_bind_count() > 5:
			ch.skin = mi.skin
	var mc := m.creature("cheveux")
	_mats.append(mc)
	ch.set_surface_override_material(0, mc)
	ch.extra_cull_margin = 1.0
	ch.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	_sq.add_child(ch)
	ch.skeleton = NodePath("..")
	for n in ["oeilL", "oeilR"]:
		_yeux.append(_sq.find_bone(n))
	for mi: MeshInstance3D in corps.find_children("*", "MeshInstance3D", true, false):
		if mi == ch:
			continue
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
	anim.mixer_applied.connect(_regarder)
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


## Her eyes follow the camera on their own, after the clip has posed the head.
func _regarder() -> void:
	var cam := get_viewport().get_camera_3d()
	if not visible or cam == null:
		return
	var t := Time.get_ticks_msec() * .001
	if t > _prochaine:
		_prochaine = t + randf_range(.25, 1.6)
		_saccade = Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * .035
	for i in _yeux:
		var g := _sq.global_transform * _sq.get_bone_global_pose(_sq.get_bone_parent(i)) * _sq.get_bone_rest(i)
		var avant := (g.basis * _sq.get_bone_global_rest(i).basis.inverse() * Vector3(0, 0, 1)).normalized()
		var vise := ((cam.global_position - g.origin).normalized() + _saccade).normalized()
		var a := minf(avant.angle_to(vise), .50)
		var axe := avant.cross(vise)
		if axe.length() < .001:
			continue
		var p := (_sq.global_transform * _sq.get_bone_global_pose(_sq.get_bone_parent(i))).basis.orthonormalized()
		var r := p.inverse() * Basis(axe.normalized(), a) * p * _sq.get_bone_rest(i).basis
		_sq.set_bone_pose_rotation(i, r.get_rotation_quaternion())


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
