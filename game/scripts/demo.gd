extends Node
## Tooling: stills, scripted film and an end-to-end run of the story. Not used by players.

var m: Node3D
var args: PackedStringArray
var sortie := "user://"

## name -> [eye, target, torch on, setup]
const VUES := {
	"couloir": [Vector3(.12, 1.58, -.55), Vector3(-.10, 1.25, -9.0), false, ""],
	"couloir_lampe": [Vector3(.2, 1.58, -6.9), Vector3(-.12, 1.25, -11.0), true, "sombre"],
	"salon": [Vector3(-1.45, 1.55, -4.15), Vector3(-4.0, .72, -6.0), false, "tele"],
	"axxam": [Vector3(.05, 1.52, -12.0), Vector3(-.12, 1.0, -17.3), false, "ouvert"],
	"metier": [Vector3(.50, 1.42, -15.7), Vector3(-.14, 1.27, -17.9), true, "metier"],
	"foyer": [Vector3(-.35, 1.05, -13.1), Vector3(1.6, .25, -15.4), false, "ouvert"],
	"apparition": [Vector3(.1, 1.58, -8.4), Vector3(0, 1.32, -1.1), false, "apparition"],
	"visage": [Vector3(.16, 1.68, -4.78), Vector3(.03, 1.74, -5.42), true, "visage"],
	"jarres": [Vector3(.2, 1.55, -13.2), Vector3(-2.4, 1.15, -16.6), false, "ouvert"],
	"mains": [Vector3(.05, 1.5, -9.55), Vector3(-.12, 1.30, -11.0), true, "sombre"],
	"tele": [Vector3(-4.75, 1.35, -4.0), Vector3(-1.9, .75, -6.45), false, "tele"],
	"miroir": [Vector3(-.55, 1.55, -1.75), Vector3(.85, 1.30, -2.85), false, ""],
	"portraits": [Vector3(-.05, 1.60, -1.7), Vector3(-.95, 1.55, -2.35), true, ""],
}


func _ready() -> void:
	for a in args:
		if a.begins_with("--sortie="):
			sortie = a.trim_prefix("--sortie=")
	m.recit.commence = true
	for a in args:
		if a.begins_with("--photo="):
			_photo(a.trim_prefix("--photo=").split(","))
		elif a == "--film":
			_film()
		elif a == "--test":
			_test()


func _cadre(o: Vector3, c: Vector3) -> void:
	m.joueur.set_physics_process(false)
	var cam: Camera3D = m.joueur.cam
	cam.top_level = true
	cam.global_position = o
	cam.look_at(c)
	var l: SpotLight3D = m.joueur.lampe
	l.global_position = o + cam.global_basis * Vector3(.17, -.2, -.05)
	l.look_at(c + cam.global_basis * Vector3(.05, -.05, 0))
	var d := o.distance_to(c)
	m.joueur.rebond.global_position = c + (o - c).normalized() * minf(.6, d * .3)
	l.light_energy = Joueur.PUISSANCE * Joueur.eblouissement(d) if l.visible else 0.0
	m.joueur.rebond.light_energy = .42 * Joueur.eblouissement(d) / (1.0 + d * d * .10)


func _regler(quoi: String, torche: bool) -> void:
	var w: Monde = m.monde
	w.niveau.ampoule = 1.0
	w.niveau.foyer = 1.0
	w.niveau.mesbah = 1.0
	w.niveau.tele = 0.0
	w.porte.rotation.y = 0
	m.teryel.cacher()
	m.joueur.lampe.visible = torche
	m.joueur.rebond.visible = torche
	m.joueur.lampe.light_energy = Joueur.PUISSANCE if torche else 0.0
	match quoi:
		"sombre":
			w.niveau.ampoule = 0.0
		"tele":
			w.niveau.tele = 1.0
		"ouvert":
			w.porte.rotation.y = deg_to_rad(104)
		"metier":
			w.niveau.foyer = .10
			w.niveau.mesbah = 0.0
			w.niveau.ampoule = 0.0
			m.teryel.montrer(Vector3(-.12, -.16, -17.95), Vector3(.4, 0, -14.9), "tissage")
		"apparition":
			w.niveau.tele = .6
			w.niveau.ampoule = 1.0
			m.teryel.montrer(Vector3(0, 0, -3.6), Vector3(0, 0, -8), "attente")
		"visage":
			w.niveau.ampoule = 0.0
			m.teryel.montrer(Vector3(0, -.06, -5.62), Vector3(0, 0, -4.6), "attente")


func _photo(noms: PackedStringArray) -> void:
	m.ui.noir.color.a = 0
	var e: Environment = m.monde.env
	for a in args:                    # --sans=ssil,ssao,... to find what costs
		if a.begins_with("--sans="):
			for x in a.trim_prefix("--sans=").split(","):
				if x == "ombres":
					for l: String in m.monde.lampes:
						m.monde.lampes[l].node.shadow_enabled = false
				else:
					e.set({"brume": "volumetric_fog"}.get(x, x) + "_enabled", false)
	if "--sans-taa" in args:
		get_viewport().use_taa = false
	for n in noms:
		var v: Array = VUES[n]
		_regler(v[3], v[2])
		_cadre(v[0], v[1])
		var k := 14
		for a in args:
			if a.begins_with("--images="):
				k = int(a.trim_prefix("--images="))
		for i in k:
			var t0 := Time.get_ticks_msec()
			await get_tree().process_frame
			if "--chrono" in args:
				print("image ", i, " ", Time.get_ticks_msec() - t0, " ms")
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(sortie.path_join(n + ".png"))
		print("photo ", n)
	get_tree().quit()


# ------------------------------------------------------------------ end-to-end check of the story
func _attendre(c: Callable, s: float, quoi: String) -> void:
	var t := 0.0
	while not c.call():
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		if t > s:
			push_error("ECHEC " + quoi)
			get_tree().quit(1)
			await get_tree().create_timer(99).timeout
	print("ok  ", quoi)


func _aller(p: Vector3, s := 14.0) -> void:
	var j: Joueur = m.joueur
	var t := 0.0
	while Vector2(p.x - j.global_position.x, p.z - j.global_position.z).length() > .18:
		var d := p - j.global_position
		j.viser(atan2(-d.x, -d.z), 0)
		Input.action_press("avancer")
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		if t > s:
			push_error("ECHEC bloqué en %s vers %s" % [j.global_position, p])
			get_tree().quit(1)
			await get_tree().create_timer(99).timeout
	Input.action_release("avancer")


func _viser(id: String) -> void:
	var r: Recit = m.recit
	for p in r.points:
		if p.id == id:
			var d: Vector3 = p.p - m.joueur.cam.global_position
			m.joueur.viser(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x, d.z).length()))
	for i in 3:
		await get_tree().process_frame
	if r.cible.get("id", "") != id:
		push_error("ECHEC cible %s, obtenu %s (joueur %s)" % [id, r.cible.get("id", "rien"), m.joueur.global_position])
		get_tree().quit(1)
		await get_tree().create_timer(99).timeout
	print("ok   vise ", id)


func _test() -> void:
	var r: Recit = m.recit
	var j: Joueur = m.joueur
	Engine.time_scale = 4.0
	Engine.max_physics_steps_per_frame = 32
	r.demarrer(true)
	await _aller(Vector3(0, 0, -4.45))
	await _aller(Vector3(-1.9, 0, -4.48))
	await _aller(Vector3(-2.75, 0, -4.70))
	await _viser("lettre"); r.agir("lettre")
	await _attendre(func() -> bool: return m.ui.lettre.visible, 3, "lettre affichée")
	r.fermer_lettre()
	await _viser("cle"); r.agir("cle")
	await _attendre(func() -> bool: return r.etat == Recit.E.FRAPPE_FAUSSE, 20, "premiers coups")
	await _aller(Vector3(-1.9, 0, -4.48))
	await _aller(Vector3(0, 0, -4.7))
	await _aller(Vector3(-.2, 0, -10.2))
	await _viser("porte"); r.agir("porte")
	await _attendre(func() -> bool: return m.ui.noir.color.a > .9, 10, "ouvrir trop tôt tue")
	await _attendre(func() -> bool: return j.actif and m.ui.noir.color.a < .1, 12, "reprise après la mort")
	await _aller(Vector3(-.2, 0, -10.2))
	await _viser("ecouter"); r.agir("ecouter")
	await _attendre(func() -> bool: return r.etat == Recit.E.FRAPPE_VRAIE, 40, "les bracelets tintent")
	await _viser("ecouter"); r.agir("ecouter")
	await _attendre(func() -> bool: return j.actif and not r.occupe, 12, "seconde écoute")
	await _viser("porte"); r.agir("porte")
	await _attendre(func() -> bool: return r.etat == Recit.E.OUVERTE and not r.occupe, 12, "porte ouverte")
	await _aller(Vector3(0, 0, -10.8))
	await _aller(Vector3(0, 0, -12.6))
	await _aller(Vector3(.4, 0, -16.2))
	await _viser("bracelets"); r.agir("bracelets")
	await _attendre(func() -> bool: return m.teryel.visible and not r.occupe, 12, "elle est derrière le métier")
	await _aller(Vector3(.45, 0, -15.0))
	await _viser("feu")
	Input.action_press("agir")
	await _attendre(func() -> bool: return r.etat == Recit.E.FUITE, 30, "feu rallumé, porte rouverte")
	Input.action_release("agir")
	await get_tree().create_timer(4).timeout
	await _aller(Vector3(0, 0, -12.6))
	await _aller(Vector3(-.2, 0, -10.6))
	await _aller(Vector3(-.2, 0, -9.0))
	await _attendre(func() -> bool: return m.teryel.visible, 6, "elle attend au bout du couloir")
	await _attendre(func() -> bool: return not r.occupe, 12, "ampoule éclatée")
	await _aller(Vector3(0, 0, -4.4))
	await _attendre(func() -> bool: return m.ui.titre.text == "GHRIBA", 20, "carton de fin")
	print("TEST COMPLET REUSSI")
	get_tree().quit(0)


# ------------------------------------------------------------------ film
func _film() -> void:
	m.joueur.lampe_ok = false
	m.ui.point.visible = false
	var plans := [                    # seconds, from, to, look from, look to, torch, setup
		[4.5, Vector3(.18, 1.56, -.6), Vector3(.05, 1.56, -2.0), Vector3(-.1, 1.3, -9), Vector3(-.1, 1.25, -9), false, ""],
		[4.0, Vector3(-1.5, 1.5, -4.1), Vector3(-1.9, 1.45, -4.3), Vector3(-3.7, .7, -6.2), Vector3(-3.9, .75, -5.7), false, "tele"],
		[4.0, Vector3(.25, 1.58, -7.0), Vector3(.05, 1.58, -8.9), Vector3(-.1, 1.2, -11), Vector3(0, 1.2, -11), true, "sombre"],
		[5.5, Vector3(0, 1.52, -11.2), Vector3(.0, 1.50, -13.0), Vector3(-.1, 1.1, -17.3), Vector3(-.2, 1.0, -17.3), false, "ouvert"],
		[4.0, Vector3(-.5, 1.1, -13.0), Vector3(-.3, 1.0, -13.3), Vector3(1.5, .3, -15.2), Vector3(1.4, .25, -15.0), false, "ouvert"],
		[4.5, Vector3(.7, 1.45, -14.6), Vector3(.35, 1.45, -15.6), Vector3(-.1, 1.2, -17.9), Vector3(-.12, 1.35, -17.9), true, "metier"],
		[4.0, Vector3(.1, 1.58, -8.8), Vector3(.05, 1.58, -8.2), Vector3(0, 1.3, -1.2), Vector3(0, 1.35, -1.2), true, "apparition"],
	]
	for a in args:                    # --plan=i renders one shot, so shots can be computed in parallel
		if a.begins_with("--plan="):
			plans = [plans[int(a.trim_prefix("--plan="))]]
	m.ui.noir.color.a = 0
	for p: Array in plans:
		_regler(p[6], p[5])
		var t := 0.0
		while t < p[0]:
			var k: float = smoothstep(0.0, 1.0, t / float(p[0])) * .5 + t / p[0] * .5
			var w: Vector3 = Vector3(sin(t * 1.7) * .010, absf(sin(t * 3.0)) * .012, 0)
			_cadre((p[1] as Vector3).lerp(p[2], k) + w, (p[3] as Vector3).lerp(p[4], k) + Vector3(sin(t * .9) * .05, sin(t * 1.3) * .03, 0))
			await get_tree().process_frame
			t += get_process_delta_time()
	get_tree().quit()
