class_name Ecrans
extends CanvasLayer
## Title, subtitles, prompt, letter. Nothing else on screen.

var film: ShaderMaterial
var noir: ColorRect
var titre: Label
var sous_titre: Label
var invite: Label
var petit: Label
var lettre: Control
var point: ColorRect
var _st := 0.0


func _ready() -> void:
	layer = 10
	var fond := ColorRect.new()
	fond.set_anchors_preset(Control.PRESET_FULL_RECT)
	fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	film = ShaderMaterial.new()
	film.shader = load("res://shaders/pellicule.gdshader")
	fond.material = film
	add_child(fond)
	noir = ColorRect.new()
	noir.color = Color.BLACK
	noir.set_anchors_preset(Control.PRESET_FULL_RECT)
	noir.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(noir)
	point = ColorRect.new()
	point.color = Color(1, 1, 1, .55)
	point.size = Vector2(4, 4)
	point.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	point.visible = false
	add_child(point)
	var serif := SystemFont.new()
	serif.font_names = PackedStringArray(["Cormorant Garamond", "Garamond", "Palatino Linotype", "Georgia", "Liberation Serif", "serif"])
	titre = _label(serif, 128, Color(.82, .78, .70), .42)
	petit = _label(serif, 30, Color(.62, .58, .52), .585)
	sous_titre = _label(serif, 34, Color(.93, .90, .84), .84)
	invite = _label(serif, 26, Color(.88, .85, .78, .9), .60)
	lettre = _lettre(serif)


func _label(f: Font, t: int, c: Color, y: float) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", t)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .9))
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.add_theme_constant_override("shadow_outline_size", 6)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.anchor_left = .15
	l.anchor_right = .85
	l.anchor_top = y
	l.anchor_bottom = y
	l.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(l)
	return l


func _lettre(f: Font) -> Control:
	var r := TextureRect.new()
	r.texture = Matieres.tex("enduit_albedo")
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.modulate = Color(1.05, .92, .74)
	r.anchor_left = .5
	r.anchor_right = .5
	r.anchor_top = .5
	r.anchor_bottom = .5
	r.offset_left = -330
	r.offset_right = 330
	r.offset_top = -430
	r.offset_bottom = 430
	r.rotation = -.012
	var l := Label.new()
	l.text = Textes.LETTRE
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", 29)
	l.add_theme_color_override("font_color", Color(.10, .06, .05))
	l.add_theme_constant_override("line_spacing", 5)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 56)
	r.add_child(l)
	r.visible = false
	add_child(r)
	return r


func dire(t: String, duree := 4.0) -> void:
	sous_titre.text = t
	sous_titre.modulate.a = 1
	_st = duree


func _process(dt: float) -> void:
	_st -= dt
	if _st < 0:
		sous_titre.modulate.a = maxf(0, sous_titre.modulate.a - dt * 1.6)


func fondu(vers_noir: float, duree: float) -> void:
	var t := create_tween()
	t.tween_property(noir, "color:a", vers_noir, duree)
	await t.finished
