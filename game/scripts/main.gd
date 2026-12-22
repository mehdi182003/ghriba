extends Node3D
## Entry point. Options after "--": --photo=<name> --sortie=<dir> | --film | --test

var monde: Monde
var joueur: Joueur
var teryel: Teryel
var sons: Sons
var ui: Ecrans
var recit: Recit


func _ready() -> void:
	_touches()
	monde = Monde.new()
	add_child(monde)
	joueur = Joueur.new()
	add_child(joueur)
	joueur.position = Vector3(0, .02, -.75)
	teryel = Teryel.new()
	add_child(teryel)
	sons = Sons.new()
	add_child(sons)
	ui = Ecrans.new()
	add_child(ui)
	joueur.pas.connect(func(t: bool) -> void: sons.pas(joueur.global_position, t))
	recit = Recit.new()
	recit.m = self
	add_child(recit)
	var a := OS.get_cmdline_user_args()
	for x in a:
		if x.begins_with("--photo") or x == "--film" or x == "--test":
			var d: Node = load("res://scripts/demo.gd").new()
			d.m = self
			d.args = a
			add_child(d)
			return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	recit.titre()


func _touches() -> void:
	var k := {
		"avancer": [KEY_W, KEY_UP], "reculer": [KEY_S, KEY_DOWN], "gauche": [KEY_A, KEY_LEFT], "droite": [KEY_D, KEY_RIGHT],
		"courir": [KEY_SHIFT], "agir": [KEY_E], "lampe": [KEY_F], "pause": [KEY_ESCAPE], "regard_g": [], "regard_d": [], "regard_h": [], "regard_b": [],
	}
	for n: String in k:
		InputMap.add_action(n, .2)
		for c: Key in k[n]:              # physical keys: WASD and ZQSD keyboards both work
			var e := InputEventKey.new()
			e.physical_keycode = c
			InputMap.action_add_event(n, e)
	for q: Array in [["avancer", JOY_AXIS_LEFT_Y, -1], ["reculer", JOY_AXIS_LEFT_Y, 1], ["gauche", JOY_AXIS_LEFT_X, -1], ["droite", JOY_AXIS_LEFT_X, 1],
			["regard_g", JOY_AXIS_RIGHT_X, -1], ["regard_d", JOY_AXIS_RIGHT_X, 1], ["regard_h", JOY_AXIS_RIGHT_Y, -1], ["regard_b", JOY_AXIS_RIGHT_Y, 1], ["courir", JOY_AXIS_TRIGGER_LEFT, 1]]:
		var e := InputEventJoypadMotion.new()
		e.axis = q[1]
		e.axis_value = q[2]
		InputMap.action_add_event(q[0], e)
	for q: Array in [["agir", JOY_BUTTON_A], ["lampe", JOY_BUTTON_Y], ["pause", JOY_BUTTON_START]]:
		var e := InputEventJoypadButton.new()
		e.button_index = q[1]
		InputMap.action_add_event(q[0], e)


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pause"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			get_tree().paused = false
			ui.petit.text = "Échap : quitter      Clic : reprendre"
		else:
			get_tree().quit()
	elif e is InputEventMouseButton and e.pressed and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE and recit.commence:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		ui.petit.text = ""
