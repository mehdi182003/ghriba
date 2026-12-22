class_name Monde
extends Node3D
## The house: meshes, baked + live lights, fire, rain, decals, collisions.

const LM_REF := {}                  # filled from lights.json
var mat := Matieres.new()
var lampes := {}                    # name -> {node, base, group, room, lm}
var niveau := {}                    # name -> 0..1 dimmer driven by the story
var flammes: Array[MeshInstance3D] = []
var braises: ShaderMaterial
var ampoule_mat: ShaderMaterial
var tele_mat: ShaderMaterial
var porte: AnimatableBody3D
var porte_angle := 0.0
var objets := {}
var env: Environment
var _t := 0.0
var _teintes := {}
var _bruit := Matieres.bruit()
var _etincelles: GPUParticles3D
var _fente: OmniLight3D                    # firelight leaking under the old door


static func g(v: Array) -> Vector3:            # Blender -> Godot axes
	return Vector3(v[0], v[2], -v[1])


func _ready() -> void:
	_teintes = JSON.parse_string(FileAccess.get_file_as_string("res://assets/lightmaps/teintes.json"))
	for r: String in ["couloir", "salon", "axxam"]:
		var n: Node3D = (load("res://assets/models/%s.glb" % r) as PackedScene).instantiate()
		add_child(n)
		for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			mi.set_meta("piece", r)
			_sans_ombre(mi)
			for s in mi.mesh.get_surface_count():
				mi.set_surface_override_material(s, mat.statique(_nom(mi, s), r))
	ampoule_mat = mat._cache["couloir/ampoule"]
	braises = mat._cache["axxam/braise"]
	tele_mat = mat._cache["salon/ecran"]
	_environnement()
	_lumieres()
	_lueur()
	_objets()
	_feu()
	_decalques()
	_pluie()
	_collisions()


## Lamp glass must not shadow the lamp inside it: those surfaces move to a mesh that casts nothing.
func _sans_ombre(mi: MeshInstance3D) -> void:
	var pleins := ArrayMesh.new()
	var clairs := ArrayMesh.new()
	for s in mi.mesh.get_surface_count():
		var cible := clairs if _nom(mi, s) in ["ampoule", "verre"] else pleins
		cible.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(s))
		cible.surface_set_material(cible.get_surface_count() - 1, mi.mesh.surface_get_material(s))
	if clairs.get_surface_count() == 0:
		return
	mi.mesh = pleins
	var c := MeshInstance3D.new()
	c.mesh = clairs
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	c.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.add_child(c)
	for s in clairs.get_surface_count():
		c.set_surface_override_material(s, mat.statique(_nom(c, s), mi.get_meta("piece", "couloir")))


static func _nom(mi: MeshInstance3D, s: int) -> String:
	var m := mi.mesh.surface_get_material(s)
	return m.resource_name if m else "noir"


func _environnement() -> void:
	env = Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/ciel.gdshader")
	sm.set_shader_parameter("bruit", _bruit)
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(.35, .45, .60)
	env.ambient_light_energy = .0035
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 2.1
	env.tonemap_agx_contrast = 1.35
	env.ssao_enabled = true
	env.ssao_radius = .55
	env.ssao_intensity = 2.6
	env.ssao_light_affect = .15
	env.ssil_enabled = true
	env.ssil_radius = 3.0
	env.ssil_intensity = .8
	env.ssr_enabled = true
	env.ssr_max_steps = 48
	env.ssr_fade_in = .1
	env.ssr_fade_out = 1.5
	env.glow_enabled = true
	env.glow_intensity = .40
	env.glow_bloom = .02
	env.glow_hdr_threshold = 1.1
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = .022
	env.volumetric_fog_albedo = Color(.80, .82, .86)
	env.volumetric_fog_anisotropy = .45
	env.volumetric_fog_length = 22.0
	env.volumetric_fog_ambient_inject = 0.0
	env.volumetric_fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_saturation = .90
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _lumieres() -> void:
	for l: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/lights.json")):
		var n: Light3D
		if l.type == "spot":
			var s := SpotLight3D.new()
			s.spot_range = l.range
			s.spot_attenuation = 2.0
			s.spot_angle = l.angle
			s.spot_angle_attenuation = .5
			n = s
		else:
			var o := OmniLight3D.new()
			o.omni_range = l.range
			o.omni_attenuation = 2.0
			n = o
		add_child(n)
		n.name = l.name
		n.position = g(l.pos)
		if l.type == "spot":
			n.look_at(g(l.target), Vector3.UP if absf((g(l.target) - g(l.pos)).normalized().y) < .95 else Vector3.RIGHT)
		var c := Color(l.color[0], l.color[1], l.color[2])
		n.light_color = c.linear_to_srgb()
		n.light_energy = l.energy
		n.light_size = l.radius
		n.light_specular = .6
		n.shadow_enabled = true
		n.shadow_bias = .03
		n.shadow_normal_bias = .8
		n.shadow_blur = 1.4
		n.light_volumetric_fog_energy = {"lune_couloir": 1.6, "lune_salon": 1.6, "lune_axxam": 2.0, "foyer": .5, "ampoule": .5}.get(l.name, .6)
		lampes[l.name] = {"node": n, "base": float(l.energy), "group": int(l.group), "room": l.room, "color": c}
		niveau[l.name] = 1.0
	niveau["tele"] = 0.0


func _lueur() -> void:
	_fente = OmniLight3D.new()
	_fente.position = Vector3(0, .075, -10.99)
	_fente.omni_range = 1.7
	_fente.omni_attenuation = 1.3
	_fente.light_color = Color(1.0, .52, .20)
	_fente.light_specular = 1.5
	_fente.light_volumetric_fog_energy = 2.0
	add_child(_fente)


func _process(dt: float) -> void:
	_t += dt
	var gain := {}
	for n: String in lampes:
		var f: float = niveau[n]
		match n:
			"foyer":
				f *= 1.0 + .20 * sin(_t * 9.1) * sin(_t * 5.3 + 1.0) + .16 * sin(_t * 17.0 + sin(_t * 3.0) * 2.0) + .10 * sin(_t * 2.3)
				lampes[n].node.position = g([1.25 + .025 * sin(_t * 7.0), 14.7 + .025 * sin(_t * 5.7), .16 + .03 * sin(_t * 11.0)])
			"mesbah", "bougies_salon":
				f *= 1.0 + .07 * sin(_t * 11.0 + n.length()) * sin(_t * 3.1) + .05 * sin(_t * 23.0)
			"ampoule":
				f *= .96 + .04 * sin(_t * 60.0)
				if fmod(_t, 7.3) < .30 and niveau[n] < 1.01:
					f *= .35 + .65 * absf(sin(_t * 71.0))
			"tele":
				f *= .75 + .25 * sin(_t * 47.0) * sin(_t * 13.0) + .15 * sin(_t * 5.0)
		gain[n] = f
		var L: Dictionary = lampes[n]
		(L.node as Light3D).light_energy = L.base * f
		(L.node as Light3D).visible = f > .002
	_fente.light_energy = .16 * gain.foyer * (1.0 if absf(porte_angle) < 3.0 else 0.0)
	_indirect("couloir", [["ampoule", gain.ampoule], ["lune_couloir", gain.lune_couloir], ["tele", gain.tele]])
	_indirect("salon", [["bougies_salon", gain.bougies_salon], ["lune_salon", gain.lune_salon], ["tele", gain.tele]])
	_indirect("axxam", [["foyer", gain.foyer], ["lune_axxam", gain.lune_axxam], ["mesbah", gain.mesbah]])
	ampoule_mat.set_shader_parameter("glow", Vector3(9, 5.6, 2.4) * gain.ampoule)
	braises.set_shader_parameter("glow", Vector3(2.6, .50, .06) * (.10 + 1.1 * gain.foyer) * (.8 + .2 * sin(_t * 2.0)))
	tele_mat.set_shader_parameter("allume", niveau.tele)
	for i in flammes.size():
		var fm := flammes[i]
		var k: float = niveau[fm.get_meta("lampe")]
		(fm.material_override as ShaderMaterial).set_shader_parameter("force", minf(k, 1.2))
		fm.visible = k > .02
		fm.scale.y = fm.get_meta("h") * (.45 + .55 * minf(k, 1.0))
	_etincelles.emitting = niveau.foyer > .3


func _indirect(piece: String, groupes: Array) -> void:
	var v := []
	for i in 3:
		var c: Color = lampes[groupes[i][0]].color
		var t: Array = _teintes["%s_%d" % [piece, i]]
		v.append(Vector3(c.r * t[0], c.g * t[1], c.b * t[2]) * groupes[i][1])
	for m: ShaderMaterial in mat.pieces[piece]:
		m.set_shader_parameter("lm_a", v[0])
		m.set_shader_parameter("lm_b", v[1])
		m.set_shader_parameter("lm_c", v[2])


# ------------------------------------------------------------------ movable things
func _objet(n: String, amb: Color) -> Node3D:
	var o: Node3D = (load("res://assets/models/%s.glb" % n) as PackedScene).instantiate()
	for mi: MeshInstance3D in o.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			mi.set_surface_override_material(s, mat.mobile(_nom(mi, s), amb))
	objets[n] = o
	return o


func _objets() -> void:
	porte = AnimatableBody3D.new()
	porte.sync_to_physics = false
	porte.position = g([-.48, 11.16, .06])
	add_child(porte)
	porte.add_child(_objet("porte_ancienne", Color(.004, .003, .002)))
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(.96, 1.8, .08)
	cs.shape = b
	cs.position = Vector3(.48, .9, 0)
	porte.add_child(cs)
	add_child(_objet("sel", Color(.004, .003, .002)))
	var cle := _objet("cle", Color(.01, .008, .006))
	add_child(cle)
	cle.position = Vector3(-3.50, .334, -5.44)
	cle.rotation.y = .7
	var br := _objet("bracelets", Color(.02, .01, .004))
	add_child(br)
	br.position = Vector3(.62, .155, -17.33)
	br.rotation = Vector3(.0, .4, .0)
	var le := _objet("lettre", Color(.012, .009, .006))
	add_child(le)
	le.position = Vector3(-3.16, .322, -5.42)
	le.rotation.y = -.45


func ouvrir_porte(angle: float, duree: float) -> Tween:
	var t := create_tween()
	t.tween_method(func(a: float) -> void:
		porte_angle = a
		porte.rotation.y = deg_to_rad(a), porte_angle, angle, duree).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	return t


# ------------------------------------------------------------------ fire, candles, rain
func _flamme(p: Vector3, l: float, h: float, fine: bool, lampe: String, i: int) -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.center_offset = Vector3(0, .5, 0)
	q.subdivide_depth = 1
	var m := MeshInstance3D.new()
	m.mesh = q
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/flamme.gdshader")
	sm.set_shader_parameter("bruit", _bruit)
	sm.set_shader_parameter("graine", i * .371)
	sm.set_shader_parameter("finesse", 1.0 if fine else 0.0)
	m.material_override = sm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position = p
	m.scale = Vector3(l, h, l)
	m.set_meta("lampe", lampe)
	m.set_meta("h", h)
	m.custom_aabb = AABB(Vector3(-1, -.2, -1), Vector3(2, 1.6, 2))
	add_child(m)
	flammes.append(m)


func _feu() -> void:
	var c := g([1.25, 14.7, -.20])
	for i in 5:
		var a := i * TAU / 5.0
		_flamme(c + Vector3(cos(a) * .07, .02 * (i % 2), sin(a) * .07), .30 + .05 * (i % 3), .42 + .09 * ((i * 2) % 3), false, "foyer", i)
	var bz := -.16 + .42
	for p: Array in [[2.72, 16.10, bz + .120], [2.77, 16.02, bz + .070]]:
		_flamme(g(p), .05, .062, true, "mesbah", flammes.size())
	for k in 3:                           # the three wicks of the oil lamp
		var a := PI + (k - 1) * .8
		_flamme(g([2.80 + cos(a) * .1455, 16.35 + sin(a) * .1455, bz + .214]), .05, .058, true, "mesbah", flammes.size())
	for p: Array in [[-2.78, 3.27, 1.026], [-2.70, 3.21, .986]]:
		_flamme(g(p), .05, .060, true, "bougies_salon", flammes.size())
	_etincelles = GPUParticles3D.new()
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = .12
	pm.direction = Vector3.UP
	pm.spread = 22
	pm.initial_velocity_min = .3
	pm.initial_velocity_max = 1.0
	pm.gravity = Vector3(0, .35, 0)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = .7
	pm.turbulence_noise_scale = 2.2
	pm.scale_min = .3
	pm.scale_max = 1.0
	_etincelles.process_material = pm
	_etincelles.amount = 26
	_etincelles.lifetime = 2.2
	_etincelles.randomness = .8
	var q := QuadMesh.new()
	q.size = Vector2(.007, .007)
	var em := StandardMaterial3D.new()
	em.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	em.albedo_color = Color(6, 1.9, .35)
	em.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	q.material = em
	_etincelles.draw_pass_1 = q
	_etincelles.position = c + Vector3(0, .15, 0)
	_etincelles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_etincelles)
	# dust in the air of the three rooms
	for z: Array in [[Vector3(0, 1.4, -5.5), Vector3(.9, 1.3, 5.4)], [Vector3(-3.2, 1.4, -5.3), Vector3(2, 1.3, 2.2)], [Vector3(-.4, 1.5, -15), Vector3(3.3, 1.7, 3.3)]]:
		var d := GPUParticles3D.new()
		var dm := ParticleProcessMaterial.new()
		dm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		dm.emission_box_extents = z[1]
		dm.gravity = Vector3(0, -.004, 0)
		dm.initial_velocity_max = .02
		dm.turbulence_enabled = true
		dm.turbulence_noise_strength = .05
		dm.scale_min = .3
		dm.scale_max = 1.0
		d.process_material = dm
		d.amount = 260
		d.lifetime = 14
		d.preprocess = 12
		var dq := QuadMesh.new()
		dq.size = Vector2(.0038, .0038)
		var dmat := StandardMaterial3D.new()
		dmat.albedo_color = Color(.55, .52, .46)
		dmat.roughness = 1.0
		dmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		dq.material = dmat
		d.draw_pass_1 = dq
		d.position = z[0]
		d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(d)


func _pluie() -> void:
	for z: Array in [[Vector3(2.9, 3.2, -6.7), Vector3(1.4, .2, 2.2)], [Vector3(-7.2, 3.2, -5.3), Vector3(1.4, .2, 2.2)]]:
		var p := GPUParticles3D.new()
		var m := ParticleProcessMaterial.new()
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		m.emission_box_extents = z[1]
		m.direction = Vector3(.06, -1, 0)
		m.spread = 1.5
		m.initial_velocity_min = 8.0
		m.initial_velocity_max = 10.0
		m.gravity = Vector3(0, -6, 0)
		p.process_material = m
		p.amount = 420
		p.lifetime = .42
		p.preprocess = .5
		var q := QuadMesh.new()
		q.size = Vector2(.0035, .17)
		var r := StandardMaterial3D.new()
		r.albedo_color = Color(.55, .65, .8, .28)
		r.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		r.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		r.albedo_color = Color(.10, .13, .18, .35)
		r.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
		q.material = r
		p.draw_pass_1 = q
		p.position = z[0]
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)


# ------------------------------------------------------------------ paint and prints on the walls
func _decal(n: String, p: Vector3, taille: Vector3, dir: Vector3, roulis := 0.0, a := 1.0) -> Decal:
	var d := Decal.new()
	d.texture_albedo = Matieres.tex(n)
	d.size = taille                       # x: width, y: depth of projection, z: height
	d.modulate = Color(1, 1, 1, a)
	d.upper_fade = .02
	d.lower_fade = .02
	d.normal_fade = .35
	var y := -dir.normalized()            # decals project along -Y
	var z := Vector3.DOWN if absf(y.y) < .9 else Vector3.BACK
	var x := y.cross(z).normalized()
	z = x.cross(y).normalized()
	d.basis = Basis(x, y, z) * Basis(Vector3.UP, roulis)
	d.position = p
	add_child(d)
	return d


func _decalques() -> void:
	# henna hands around the old door: the grandmother kept counting them
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for q: Array in [[-.72, 1.30], [-.74, 1.62], [.70, 1.18], [.76, 1.47], [.68, 1.74], [-.36, 2.20], [.28, 2.24]]:
		_decal("main_henne", Vector3(q[0], q[1] - .03, -11.0), Vector3(.30, .22, .30), Vector3.FORWARD, rng.randf_range(-.3, .3), rng.randf_range(.65, .95))
	for q: Array in [[8.05, 1.30], [8.45, 1.42], [8.95, 1.22], [9.5, 1.36], [10.1, 1.18]]:
		_decal("main_henne", Vector3(-.95, q[1], -q[0]), Vector3(.29, .2, .29), Vector3.LEFT, -.9 + rng.randf_range(-.2, .2), .8)
	# red and black band painted around the old house
	for i in 4:
		_decal("frise", Vector3(-3.3 + i * 1.9 + .5, 1.42, -18.5), Vector3(1.9, .5, .71), Vector3.FORWARD, 0, 1.0)
	for i in 3:
		_decal("frise", Vector3(3.2, 1.42, -12.75 - i * 2.05), Vector3(2.05, .5, .77), Vector3.RIGHT, 0, 1.0)
	# soot above the hearth lamp, damp on floors
	_decal("flaque", Vector3(3.2, 1.05, -16.2), Vector3(1.3, .5, 1.6), Vector3.RIGHT, 0, .6)
	for q: Array in [[.35, 7.6, 1.5, .8], [-.5, 9.9, 1.1, .75], [.2, 1.4, 1.2, .45], [-3.9, 3.7, 1.8, .6]]:
		_decal("flaque", Vector3(q[0], 0, -q[1]), Vector3(q[2], .25, q[2] * 1.3), Vector3.DOWN, q[1], q[3])


# ------------------------------------------------------------------ collisions: plain boxes, nothing to snag on
func _collisions() -> void:
	var b := StaticBody3D.new()
	add_child(b)
	# x0, x1, y0, y1, z0, z1 in Blender axes
	for q: Array in [
		[-6, 4, -1, 11.35, -.2, 0], [-1.15, -.95, 0, 4.0, 0, 3], [-1.15, -.95, 4.95, 11.6, 0, 3], [-1.15, -.95, 4, 4.95, 2.1, 3], [.95, 1.25, 0, 11.6, 0, 3], [-1.2, 1.2, -.3, 0, 0, 3],
		[-.95, -.53, 11, 11.62, 0, 3], [.53, .95, 11, 11.62, 0, 3], [-.6, .6, 11, 11.62, 1.86, 3],
		[.58, .95, 2.25, 3.25, 0, 1.0], [.55, .95, 4.4, 5.1, 0, .5], [.70, .95, 8.6, 9.2, 0, 2.0], [.22, .8, 9.45, 10.05, 0, .5],
		[-5.6, -1.15, 2.8, 3.0, 0, 3], [-5.6, -1.15, 7.6, 7.8, 0, 3], [-5.6, -5.35, 3, 7.6, 0, 3], [-5.2, -1.55, 6.8, 7.6, 0, .6], [-5.35, -4.55, 4.0, 6.75, 0, .6], [-3.85, -2.95, 5.15, 6.05, 0, .5],
		[-1.8, -1.15, 6.0, 7.1, 0, 1.2], [-3.98, -2.42, 3.0, 3.48, 0, 1.2], [-2.15, -1.65, 3.5, 4.0, 0, .9],
		[-2.1, 3.4, 11.3, 18.7, -.36, -.16], [-4.5, 3.5, 18.45, 18.8, -1, 4.5], [3.15, 3.5, 11.6, 18.6, -1, 4.5], [-2.5, -2.05, 13.0, 18.6, -1, 3], [-4.5, -4.3, 11.6, 18.6, -1, 4.5],
		[-4.5, -.5, 11.3, 11.65, -1, 4.5], [.5, 3.5, 11.3, 11.65, -1, 4.5], [-2.15, -1.45, 11.9, 13.1, -.5, 3],
		[.90, 1.60, 14.35, 15.05, -.2, .25], [1.70, 2.10, 14.85, 15.25, -.2, 4], [2.5, 3.2, 14.1, 18.4, -.2, .75], [2.15, 2.75, 13.3, 13.9, -.2, .3], [2.0, 3.2, 11.6, 12.65, -.2, .7],
		[-1.35, 1.35, 17.2, 17.45, -.2, 2.4], [-2.1, -2.0, 11.6, 13.2, -.5, 3],
	]:
		var s := CollisionShape3D.new()
		var x := BoxShape3D.new()
		x.size = Vector3(q[1] - q[0], q[5] - q[4], q[3] - q[2])
		s.shape = x
		s.position = Vector3((q[0] + q[1]) / 2.0, (q[4] + q[5]) / 2.0, -(q[2] + q[3]) / 2.0)
		b.add_child(s)
	# threshold: a ramp, so nobody trips on the step down
	var r := CollisionShape3D.new()
	var rb := BoxShape3D.new()
	rb.size = Vector3(1.2, .1, 1.3)
	r.shape = rb
	r.position = Vector3(0, -.10, -11.75)
	r.rotation.x = -.16
	b.add_child(r)
