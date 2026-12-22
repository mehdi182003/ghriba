class_name Recit
extends Node
## The five minutes of the demo. The old tale drives the only rule: listen for the bracelets before you open.

enum E { TITRE, ARRIVEE, LETTRE_LUE, FRAPPE_FAUSSE, ATTENTE, FRAPPE_VRAIE, OUVERTE, NOIR_FEU, RALLUME, FUITE, FIN }

const PORTE := Vector3(0, 1.1, -11.0)
const TELE := Vector3(-1.8, .8, -6.5)
const METIER := Vector3(0, 1.0, -17.35)

var m: Node3D                       # main
var etat := E.TITRE
var commence := false
var a_cle := false
var a_ecoute := false
var lit_lettre := false
var occupe := false
var souffle_feu := 0.0
var points: Array[Dictionary] = []
var cible := {}
var _t_etat := 0.0
var _coups := 0.0
var _tenir := false
var _vu := false


func _ready() -> void:
	points = [
		{"id": "lettre", "p": Vector3(-3.16, .33, -5.42), "d": 1.9, "t": "Lire la lettre", "si": func() -> bool: return not lit_lettre},
		{"id": "cle", "p": Vector3(-3.45, .34, -5.44), "d": 1.9, "t": "Prendre la clé", "si": func() -> bool: return not a_cle},
		{"id": "tele", "p": Vector3(-1.75, .8, -6.5), "d": 1.7, "t": "Éteindre la télévision", "si": func() -> bool: return m.monde.niveau.tele > .1 and etat < E.FUITE},
		{"id": "miroir", "p": Vector3(.86, 1.5, -2.75), "d": 1.4, "t": "Soulever le voile", "si": func() -> bool: return true},
		{"id": "telephone", "p": Vector3(.76, .86, -2.6), "d": 1.3, "t": "Raccrocher", "si": func() -> bool: return m.sons._cible.tonalite > 0},
		{"id": "entree", "p": Vector3(.3, 1.1, 0), "d": 1.5, "t": "Sortir", "si": func() -> bool: return etat >= E.ARRIVEE and etat < E.FIN},
		{"id": "ecouter", "p": Vector3(-.15, 1.35, -11.1), "d": 1.5, "t": "Écouter à la porte", "si": func() -> bool: return etat in [E.FRAPPE_FAUSSE, E.ATTENTE, E.FRAPPE_VRAIE] and not a_ecoute},
		{"id": "porte", "p": Vector3(.36, .95, -11.1), "d": 1.6, "t": "Ouvrir la vieille porte", "si": func() -> bool: return etat < E.OUVERTE and etat > E.TITRE},
		{"id": "bracelets", "p": Vector3(.62, .16, -17.33), "d": 2.2, "t": "Prendre les bracelets", "si": func() -> bool: return etat == E.OUVERTE},
		{"id": "feu", "p": Vector3(1.25, .0, -14.7), "d": 1.9, "t": "Maintenir pour souffler sur les braises", "si": func() -> bool: return etat == E.NOIR_FEU},
	]
	m.sons.lit("pluie", .55)
	m.sons.lit("vent", .35)


# ------------------------------------------------------------------ opening
func titre() -> void:
	m.ui.noir.color.a = 1
	m.ui.titre.text = "GHRIBA"
	m.ui.petit.text = "Appuie sur une touche"
	m.ui.titre.modulate.a = 0
	m.ui.petit.modulate.a = 0
	var t := create_tween()
	t.tween_property(m.ui.titre, "modulate:a", 1.0, 3.0)
	t.tween_property(m.ui.petit, "modulate:a", 1.0, 1.0)


func _input(e: InputEvent) -> void:
	if etat == E.TITRE and not commence and (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton) and e.is_pressed() and not e.is_action("pause"):
		demarrer()
	elif e.is_action_pressed("agir") and m.joueur.actif and cible:
		agir(cible.id)
	elif lit_lettre and m.ui.lettre.visible and e.is_action_pressed("agir"):
		fermer_lettre()


func demarrer(vite := false) -> void:
	commence = true
	m.sons.lit("nappe", .45)
	if not vite:
		var t := create_tween()
		t.tween_property(m.ui.titre, "modulate:a", 0.0, 1.2)
		t.parallel().tween_property(m.ui.petit, "modulate:a", 0.0, .6)
		await t.finished
		m.ui.dire("Kabylie, novembre. Trois jours après l'enterrement de ta grand-mère.", 4.5)
		await get_tree().create_timer(4.6).timeout
		m.sons.joue("porte_claque", Vector3(0, 1, .2), .6)
		await get_tree().create_timer(.5).timeout
	m.ui.titre.text = ""
	m.ui.petit.text = ""
	m.ui.petit.modulate.a = 1
	_etat(E.ARRIVEE)
	m.sons.lit("tonalite", .5)
	m.sons.lit("bourdon_ampoule", .5)
	m.joueur.actif = true
	m.ui.point.visible = true
	if vite:
		m.ui.noir.color.a = 0
	else:
		await m.ui.fondu(0, 2.5)
		m.ui.dire("La maison n'a pas changé. Elle disait avoir laissé quelque chose pour moi, au salon.", 5)
		await get_tree().create_timer(6).timeout
		if etat == E.ARRIVEE:
			m.ui.petit.text = "ZQSD : marcher     Maj : courir     E : agir     F : lampe"
			await get_tree().create_timer(6).timeout
			m.ui.petit.text = ""


func _etat(e: E) -> void:
	etat = e
	_t_etat = 0
	_coups = 0


# ------------------------------------------------------------------ frame loop
func _process(dt: float) -> void:
	_t_etat += dt
	_viser()
	_tenir = Input.is_action_pressed("agir") and cible.get("id", "") == "feu"
	match etat:
		E.LETTRE_LUE:
			if a_cle and _t_etat > 3.0 and not occupe:
				_premiers_coups()
		E.FRAPPE_FAUSSE:
			_coups += dt
			if _coups > 14:
				_coups = 0
				_frapper(false)
			if a_ecoute and _t_etat > 6:
				_silence()
		E.FRAPPE_VRAIE:
			_coups += dt
			if _coups > 15:
				_coups = 0
				_frapper(true)
		E.NOIR_FEU:
			_feu(dt)
		E.FUITE:
			_fuite()
	if m.teryel.visible and etat in [E.NOIR_FEU, E.FUITE]:
		m.teryel.tourner_vers(m.joueur.global_position, dt)


func _viser() -> void:
	cible = {}
	if not m.joueur.actif:
		m.ui.invite.text = ""
		return
	var o: Vector3 = m.joueur.cam.global_position
	var f: Vector3 = -m.joueur.cam.global_basis.z
	var best := .90
	for p in points:
		var d: Vector3 = p.p - o
		var h := Vector2(d.x, d.z).length()
		var s := f.dot(d.normalized())
		if h < p.d and s > best and p.si.call():
			best = s
			cible = p
	m.ui.invite.text = "[E]  " + cible.t if cible else ""


func agir(id: String) -> void:
	match id:
		"lettre":
			lit_lettre = true
			m.joueur.actif = false
			m.sons.joue("papier")
			m.monde.objets.lettre.visible = false
			await get_tree().create_timer(.15).timeout
			m.ui.lettre.visible = true
			m.ui.petit.text = ""
		"cle":
			a_cle = true
			m.monde.objets.cle.visible = false
			m.sons.joue("cle")
			m.ui.dire("La clé de la vieille maison. Elle ne la quittait jamais.", 4)
			_verifier()
		"tele":
			m.monde.niveau.tele = 0.0
			m.sons.lit("neige", 0)
			m.ui.dire("Elle n'était même pas branchée.", 3)
		"miroir":
			m.ui.dire("Non. Si elle l'a couvert, c'est qu'elle avait une raison.", 4)
		"telephone":
			m.sons.lit("tonalite", 0)
			m.sons.joue("serrure", Vector3(.76, .86, -2.6), .3, 1.6)
		"entree":
			m.sons.joue("serrure", Vector3(.3, 1, 0), .8, .8)
			m.ui.dire("La porte ne s'ouvre plus." if etat < E.FUITE else "Ouvre-toi. Ouvre-toi !", 3)
		"ecouter":
			ecouter()
		"porte":
			ouvrir()
		"bracelets":
			prendre()


func fermer_lettre() -> void:
	m.ui.lettre.visible = false
	m.joueur.actif = true
	m.sons.joue("papier", Vector3.INF, .7, 1.2)
	_verifier()


func _verifier() -> void:
	if lit_lettre and etat == E.ARRIVEE:
		_etat(E.LETTRE_LUE)
		if not a_cle:
			m.ui.dire("Une clé, dans le plateau.", 3)


# ------------------------------------------------------------------ the door
func _premiers_coups() -> void:
	occupe = true
	m.sons.joue("frappe", PORTE, 1.0)
	m.sons.lit("nappe", .2)
	await get_tree().create_timer(3.4).timeout
	m.monde.niveau.tele = 1.0
	m.sons.lit("neige", .8)
	m.joueur.scintiller(.6)
	await get_tree().create_timer(2.0).timeout
	_etat(E.FRAPPE_FAUSSE)
	_frapper(false)
	occupe = false


func _frapper(vraie: bool) -> void:
	var e := etat
	m.sons.joue("frappe", PORTE, 1.0)
	await get_tree().create_timer(2.9).timeout
	if etat != e:
		return
	m.sons.joue("voix_porte", PORTE, 1.0, 1.0 if vraie else .92)
	m.ui.dire("« Lli-yi tabburt, a yelli… »\nOuvre-moi la porte, ma fille.", 4.5)
	if vraie:
		await get_tree().create_timer(2.6).timeout
		if etat == e:
			m.sons.joue("bracelets", PORTE, .8)


func ecouter() -> void:
	if occupe:
		return
	occupe = true
	m.joueur.actif = false
	m.joueur.regard_force = Vector3(-.15, 1.4, -11.1)
	var vraie := etat == E.FRAPPE_VRAIE
	m.sons.lit("pluie", .1)
	m.sons.lit("vent", .05)
	m.sons.lit("coeur", .5)
	await get_tree().create_timer(1.6).timeout
	if vraie:
		m.sons.joue("bracelets", PORTE, 1.0)
		m.ui.dire("Les bracelets. Ils tintent.", 3.5)
		await get_tree().create_timer(3.4).timeout
	else:
		m.sons.lit("souffle", 1.0)
		await get_tree().create_timer(3.6).timeout
		m.ui.dire("Quelqu'un respire, collé au bois. Aucun bracelet.", 4)
		await get_tree().create_timer(2.6).timeout
	m.sons.lit("souffle", 0)
	m.sons.lit("coeur", 0)
	m.sons.lit("pluie", .55)
	m.sons.lit("vent", .35)
	m.joueur.regard_force = Vector3.INF
	m.joueur.actif = true
	a_ecoute = true
	occupe = false


func _silence() -> void:
	_etat(E.ATTENTE)
	m.monde.niveau.tele = 0.0
	m.sons.lit("neige", 0)
	await get_tree().create_timer(3).timeout
	m.sons.joue("frappe_forte", PORTE, 1.0)
	m.joueur.scintiller(1.2)
	m.monde.niveau.ampoule = .35
	await get_tree().create_timer(9).timeout
	if etat != E.ATTENTE:
		return
	m.monde.niveau.ampoule = 1.0
	a_ecoute = false
	_etat(E.FRAPPE_VRAIE)
	_frapper(true)


func ouvrir() -> void:
	if occupe:
		return
	if not a_cle:
		m.sons.joue("serrure", PORTE, .7)
		m.ui.dire("Fermée à clé.", 2.5)
		return
	if etat < E.FRAPPE_FAUSSE:
		m.ui.dire("Pas maintenant. Je n'ai rien à faire là-dedans.", 3)
		return
	occupe = true
	m.sons.joue("serrure", PORTE, 1.0)
	if etat != E.FRAPPE_VRAIE:
		_mourir("Tu as ouvert à la voix.")
		return
	_etat(E.OUVERTE)
	await get_tree().create_timer(.9).timeout
	m.sons.joue("porte_grince", PORTE, .9)
	m.sons.lit("feu", 1.0)
	m.sons.lit("metier", .8)
	m.sons.lit("nappe", .5)
	await m.monde.ouvrir_porte(104, 3.2).finished
	occupe = false
	m.ui.dire("Personne. Mais quelqu'un a allumé le feu.", 4)


func _mourir(phrase: String) -> void:
	m.joueur.actif = false
	var j: Vector3 = m.joueur.global_position
	m.joueur.global_position = Vector3(0, j.y, -10.05)
	m.joueur.regard_force = Vector3(0, 1.75, -11.4)
	await get_tree().create_timer(.7).timeout
	m.sons.joue("porte_claque", PORTE, 1.0)
	m.monde.ouvrir_porte(108, .16)
	m.teryel.montrer(Vector3(0, -.06, -11.75), m.joueur.global_position, "saisie")
	m.sons.joue("cri")
	_saisir(1.05)
	await get_tree().create_timer(1.05).timeout
	m.ui.noir.color.a = 1
	m.teryel.cacher()
	m.ui.petit.text = phrase
	await get_tree().create_timer(3.5).timeout
	# back to the moment before the knocks
	m.ui.petit.text = ""
	m.monde.porte.rotation.y = 0
	m.monde.porte_angle = 0
	m.joueur.regard_force = Vector3.INF
	m.joueur.global_position = Vector3(-.2, .02, -8.0)
	m.joueur.peur = 0
	m.ui.film.set_shader_parameter("peur", 0.0)
	a_ecoute = false
	_etat(E.FRAPPE_FAUSSE)
	_coups = 8
	m.ui.fondu(0, 2)
	m.joueur.actif = true
	occupe = false


func _saisir(duree: float) -> void:
	m.joueur.peur = 1.0
	var t := create_tween()
	t.set_parallel()
	t.tween_method(func(v: float) -> void: m.ui.film.set_shader_parameter("peur", v), 0.0, 1.0, duree * .5)
	var f: Vector3 = m.joueur.global_position - m.teryel.global_position
	f.y = 0
	t.tween_property(m.teryel, "global_position", m.joueur.global_position - f.normalized() * .62 + Vector3(0, -.12, 0), duree).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


# ------------------------------------------------------------------ the old house
func prendre() -> void:
	occupe = true
	m.monde.objets.bracelets.visible = false
	m.sons.joue("bracelets", Vector3.INF, .7)
	m.sons.lit("metier", 0)
	m.ui.dire("Ses bracelets. Alors qui les faisait tinter ?", 4)
	_etat(E.NOIR_FEU)
	await get_tree().create_timer(2.8).timeout
	m.sons.joue("porte_claque", PORTE, 1.0)
	m.monde.ouvrir_porte(0, .18)
	var t := create_tween().set_parallel()
	t.tween_property(m.monde, "niveau:foyer", .035, 2.2)
	t.tween_property(m.monde, "niveau:mesbah", 0.0, .3).set_delay(.8)
	t.tween_property(m.monde, "niveau:ampoule", 0.0, .1)
	m.sons.lit("feu", .12)
	m.sons.lit("nappe", .2)
	m.sons.lit("tension", .35)
	m.joueur.scintiller(1.6)
	await t.finished
	m.ui.dire("Le feu ! Ne laisse jamais mourir le feu.", 4)
	m.teryel.montrer(Vector3(-.15, -.16, -17.95), m.joueur.global_position, "tissage")
	souffle_feu = 0
	_t_etat = 0
	occupe = false


func _feu(dt: float) -> void:
	if occupe:
		return
	# each flicker of the torch, she is a little closer
	var j: Vector3 = m.joueur.global_position
	var t: Vector3 = m.teryel.global_position
	_coups += dt
	if _coups > 4.2 and _t_etat > 3.0:
		_coups = 0
		m.joueur.scintiller(.75)
		m.sons.joue("bracelets", t + Vector3.UP, .5, .8)
		await get_tree().create_timer(.35).timeout
		if etat != E.NOIR_FEU:
			return
		var but := Vector3(j.x, -.16, j.z)
		var d := but - t
		d.y = 0
		var saut := minf(1.05, maxf(0, d.length() - .75))
		var p := t + d.normalized() * saut
		if t.z < -17.2:                  # around the loom, never through it
			p = Vector3(-1.62, -.16, -17.3)
		m.teryel.montrer(p, j, "attente")
	if t.distance_to(j) < 1.0 and _t_etat > 6.0:
		occupe = true
		m.joueur.actif = false
		m.joueur.regard_force = t + Vector3(0, 1.8, 0)
		m.teryel.jouer("saisie", 1.0, .1)
		m.sons.joue("cri")
		_saisir(.9)
		await get_tree().create_timer(.95).timeout
		m.ui.noir.color.a = 1
		m.teryel.cacher()
		m.ui.petit.text = "Le feu est mort."
		await get_tree().create_timer(3).timeout
		m.ui.petit.text = ""
		m.ui.film.set_shader_parameter("peur", 0.0)
		m.joueur.peur = 0
		m.joueur.regard_force = Vector3.INF
		m.joueur.global_position = Vector3(.5, -.1, -16.6)
		m.teryel.montrer(Vector3(-.15, -.16, -17.95), m.joueur.global_position, "tissage")
		souffle_feu = 0
		_etat(E.NOIR_FEU)
		m.ui.fondu(0, 1.0)
		m.joueur.actif = true
		occupe = false
		return
	souffle_feu = clampf(souffle_feu + (dt / 4.5 if _tenir else -dt / 9.0), 0, 1)
	m.monde.niveau.foyer = .035 + .30 * souffle_feu * souffle_feu
	m.sons.lit("feu", .12 + .5 * souffle_feu)
	m.sons.lit("souffle", .5 if _tenir else 0.0)
	if souffle_feu >= 1.0:
		_rallumer()


func _rallumer() -> void:
	_etat(E.RALLUME)
	m.sons.lit("souffle", 0)
	m.sons.lit("tension", 0)
	m.sons.lit("feu", 1.0)
	m.teryel.cacher()
	var t := create_tween().set_parallel()
	t.tween_property(m.monde, "niveau:foyer", 1.15, .8)
	t.tween_property(m.monde, "niveau:mesbah", 1.0, .5).set_delay(.6)
	m.sons.joue("impact", Vector3.INF, .6)
	await get_tree().create_timer(2.5).timeout
	m.ui.dire("Elle n'est plus là.", 3)
	await get_tree().create_timer(2.5).timeout
	m.sons.joue("serrure", PORTE, .8)
	await get_tree().create_timer(.7).timeout
	m.sons.joue("porte_grince", PORTE, .8)
	m.monde.ouvrir_porte(100, 3.0)
	m.monde.niveau.ampoule = 1.0
	m.ui.dire("Sors d'ici.", 3)
	_etat(E.FUITE)


# ------------------------------------------------------------------ the way out
func _fuite() -> void:
	if occupe:
		return
	var z: float = m.joueur.global_position.z
	if not _vu and z > -9.4:
		_vu = true
		occupe = true
		m.monde.niveau.tele = 1.0
		m.sons.lit("neige", .7)
		m.sons.lit("coeur", .7)
		await get_tree().create_timer(.4).timeout
		m.teryel.montrer(Vector3(0, 0, -3.6), m.joueur.global_position, "attente")
		m.sons.joue("bracelets", Vector3(0, 1, -3.6), 1.0, .9)
		await get_tree().create_timer(2.6).timeout
		m.sons.joue("ampoule_claque", Vector3(0, 2.3, -2.6), 1.0)
		m.monde.niveau.ampoule = 0.0
		m.sons.lit("bourdon_ampoule", 0)
		m.joueur.scintiller(1.0)
		await get_tree().create_timer(.5).timeout
		m.teryel.cacher()
		await get_tree().create_timer(1.6).timeout
		m.ui.dire("La porte. Vite.", 2.5)
		occupe = false
	elif _vu and z > -4.6:
		_fin()


func _fin() -> void:
	_etat(E.FIN)
	occupe = true
	m.joueur.scintiller(.5)
	m.sons.joue("bracelets", m.joueur.global_position + Vector3(0, 1.4, -.8), 1.0)
	m.joueur.actif = false
	m.sons.lit("neige", 0)
	await get_tree().create_timer(1.3).timeout
	m.joueur.lampe_ok = false
	m.sons.joue("voix_ghriba", m.joueur.global_position + Vector3(0, 1.5, -.5), 1.0)
	m.ui.dire("« Ghriba… »", 2)
	await get_tree().create_timer(1.9).timeout
	m.teryel.montrer(m.joueur.global_position + Vector3(0, -.02, -1.5), m.joueur.global_position, "attente")
	m.joueur.regard_force = m.joueur.global_position + Vector3(0, 1.72, -1.5)
	await get_tree().create_timer(1.1).timeout
	m.joueur.lampe_ok = true
	m.joueur.lampe_on = true
	await get_tree().create_timer(.55).timeout
	m.teryel.jouer("saisie", 1.1, .05)
	m.sons.joue("cri")
	_saisir(.75)
	await get_tree().create_timer(.8).timeout
	m.ui.noir.color.a = 1
	m.sons.joue("impact")
	for n: String in m.sons.lits:
		m.sons.lit(n, 0)
	m.sons.lit("pluie", .4)
	m.teryel.cacher()
	m.ui.point.visible = false
	m.ui.film.set_shader_parameter("peur", 0.0)
	await get_tree().create_timer(2.5).timeout
	m.ui.titre.text = "GHRIBA"
	m.ui.titre.modulate.a = 0
	m.ui.petit.text = "Fin de la maquette"
	create_tween().tween_property(m.ui.titre, "modulate:a", 1.0, 2.5)
