class_name Matieres
extends RefCounted
## Builds every material by name: the names come from the Blender files.

const TEX := "res://assets/textures/"
const SURF := preload("res://shaders/surface.gdshader")
const MUR := preload("res://shaders/mur.gdshader")
const PEAU := preload("res://shaders/peau.gdshader")
const TISSU := preload("res://shaders/tissu.gdshader")
const ECRAN := preload("res://shaders/ecran.gdshader")

## Untextured materials: colour, roughness, metallic.
const UNIS := {
	"noir": [Color(.012, .011, .010), .42, 0.0], "verre": [Color(.02, .025, .022), .06, 0.0], "plastique_bleu": [Color(.02, .09, .26), .38, 0.0],
	"plastique_gris": [Color(.10, .095, .085), .42, 0.0], "email": [Color(.50, .48, .42), .22, 0.0], "cire": [Color(.62, .50, .32), .45, 0.0],
	"fer": [Color(.09, .075, .065), .62, .85], "cendre": [Color(.17, .16, .15), 1.0, 0.0], "braise": [Color(.05, .02, .01), .9, 0.0], "sel": [Color(.80, .79, .76), .85, 0.0],
	"papier": [Color(.50, .41, .27), .85, 0.0], "ail": [Color(.42, .37, .30), .7, 0.0], "piment": [Color(.20, .02, .012), .4, 0.0], "ampoule": [Color(.5, .47, .4), .15, 0.0], "ampoule_morte": [Color(.16, .15, .13), .10, 0.0],
	"miroir": [Color(.5, .5, .48), .08, 1.0], "cuir": [Color(.05, .03, .02), .5, 0.0], "peau_mouton": [Color(.34, .28, .20), 1.0, 0.0],
	"fil": [Color(.27, .23, .17), .95, 0.0], "charbon": [Color(.016, .014, .013), .95, 0.0], "corne": [Color(.055, .035, .025), .45, 0.0], "crane": [Color(.012, .009, .008), .7, 0.0],
}
## Small corrections on top of the texture sets.
const REGLAGES := {
	"carreaux": {"roughness_mul": .72, "tint": Color(.82, .80, .78)}, "granito": {"roughness_mul": .8, "tint": Color(.85, .83, .80)},
	"peau_mouton": {}, "bois_verni": {"tint": Color(.72, .66, .62)}, "laine": {"tint": Color(.80, .76, .70)}, "cuivre": {"tint": Color(.8, .74, .66)},
}

var pieces := {}                    # room -> Array[ShaderMaterial] that listen to its lights
var _cache := {}
var _lm := {}


static func tex(n: String) -> Texture2D:
	return load(TEX + n + ".webp")


func _surface(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SURF
	if n in UNIS:
		var u: Array = UNIS[n]
		# colours above are linear, like in Blender; the shader expects sRGB input
		m.set_shader_parameter("tint", (u[0] as Color).linear_to_srgb())
		m.set_shader_parameter("roughness_mul", u[1])
		m.set_shader_parameter("metallic_add", u[2])
		m.set_shader_parameter("albedo_tex", _blanc())
		var orm := _blanc_rm()
		m.set_shader_parameter("orm_tex", orm)
		if n in ["peau_mouton", "cendre"]:
			m.set_shader_parameter("normal_tex", tex("terre_battue_normal"))
	elif n.begins_with("photo"):
		m.set_shader_parameter("albedo_tex", tex(n))
		m.set_shader_parameter("orm_tex", _blanc_rm())
		m.set_shader_parameter("roughness_mul", .16)
	else:
		m.set_shader_parameter("albedo_tex", tex(n + "_albedo"))
		m.set_shader_parameter("normal_tex", tex(n + "_normal"))
		m.set_shader_parameter("orm_tex", tex(n + "_orm"))
		for k: String in REGLAGES.get(n, {}):
			m.set_shader_parameter(k, REGLAGES[n][k])
	return m


static func _uni(c: Color) -> ImageTexture:
	var i := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	i.fill(c)
	return ImageTexture.create_from_image(i)


var _w: ImageTexture
var _rm: ImageTexture
func _blanc() -> ImageTexture:
	if not _w: _w = _uni(Color.WHITE)
	return _w
func _blanc_rm() -> ImageTexture:
	if not _rm: _rm = _uni(Color(1, 1, 0))
	return _rm


func _mur(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = MUR
	for k: Array in [["bas", "peinture"], ["haut", "enduit"]]:
		m.set_shader_parameter(k[0] + "_a", tex(k[1] + "_albedo"))
		m.set_shader_parameter(k[0] + "_n", tex(k[1] + "_normal"))
		m.set_shader_parameter(k[0] + "_o", tex(k[1] + "_orm"))
	m.set_shader_parameter("nu_a", tex("platre_nu_albedo"))
	m.set_shader_parameter("nu_n", tex("platre_nu_normal"))
	m.set_shader_parameter("ecaille", tex("ecaille"))
	if n == "mur_c":                 # the damp spreads from the old house
		m.set_shader_parameter("foyer_humide", Vector3(0, .8, -11.2))
	else:
		m.set_shader_parameter("teinte_bas", Color(1.0, .66, .46))
		m.set_shader_parameter("foyer_humide", Vector3(-5.3, .3, -7.6))
		m.set_shader_parameter("usure", -.25)
	return m


## Material of a static surface in a room, wired to the room's light map.
func statique(n: String, piece: String) -> ShaderMaterial:
	var k := piece + "/" + n
	if k in _cache:
		return _cache[k]
	var m: ShaderMaterial
	if n.begins_with("mur"):
		m = _mur(n)
	elif n == "ecran":
		m = ShaderMaterial.new()
		m.shader = ECRAN
		m.set_shader_parameter("silhouette", _silhouette())
	else:
		m = _surface(n)
	if n != "ecran":
		if piece not in _lm:
			_lm[piece] = load("res://assets/lightmaps/%s.exr" % piece)
		m.set_shader_parameter("lightmap", _lm[piece])
		pieces.get_or_add(piece, []).append(m)
	_cache[k] = m
	return m


## Movable props have no light map: a small constant stands in for the bounce light.
func mobile(n: String, ambiance: Color) -> ShaderMaterial:
	var m := _surface(n)
	m.set_shader_parameter("ambient", Vector3(ambiance.r, ambiance.g, ambiance.b))
	return m


func creature(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	match n:
		"cheveux":
			m.shader = preload("res://shaders/cheveux.gdshader")
		"robe":
			m.shader = TISSU
			for t: String in ["albedo", "normal", "orm"]:
				m.set_shader_parameter(t + "_tex", tex(n + "_" + t))
			m.set_shader_parameter("tint", Color(.46, .45, .47))
			m.set_shader_parameter("bas", .9)
			m.set_shader_parameter("vent", .012)
		"argent":
			return mobile(n, Color.BLACK)
		_:
			m.shader = PEAU
			if n.begins_with("peau"):               # peau: legs; peau_tete, peau_main: painted 4K skins
				for t: String in ["albedo", "normal", "orm"]:
					m.set_shader_parameter(t + "_tex", tex(n + "_" + t))
				m.set_shader_parameter("sss", .05)
				if n != "peau":
					m.set_shader_parameter("tint", Color(.86, .84, .82))
				m.set_shader_parameter("relief", 1.0)
				m.set_shader_parameter("peint", 1.0 if n == "peau" else 0.0)
			elif n == "oeil":
				m.set_shader_parameter("albedo_tex", tex("oeil_albedo"))
				m.set_shader_parameter("peint", 0.0)
				m.set_shader_parameter("sss", 0.0)
				m.set_shader_parameter("rough", .07)
				m.set_shader_parameter("retro", .22)
			else:
				m.set_shader_parameter("sss", 0.0)
				m.set_shader_parameter("rough", {"dent": .28, "gencive": .2, "corne": .38}.get(n, .5))
				if n in UNIS:
					m.set_shader_parameter("peint", 0.0)
					m.set_shader_parameter("tint", (UNIS[n][0] as Color).linear_to_srgb())
	return m


static func bruit() -> NoiseTexture2D:
	var f := FastNoiseLite.new()
	f.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	f.frequency = .018
	f.fractal_octaves = 4
	var t := NoiseTexture2D.new()
	t.noise = f
	t.seamless = true
	t.width = 256
	t.height = 256
	return t


func _silhouette() -> ImageTexture:
	var i := Image.create(96, 96, false, Image.FORMAT_RGBA8)
	for y in 96:
		for x in 96:
			var u := (x - 48) / 48.0
			var v := y / 96.0
			var w := .16 * sqrt(maxf(0, 1.0 - pow((v - .22) / .15, 2))) if v < .30 else .0
			w = maxf(w, .13 + clampf((v - .26) * 2.6, 0, .24) + (v - .4) * .16) if v > .24 else w
			i.set_pixel(x, y, Color(0, 0, 0, clampf((w - absf(u)) * 14.0, 0, 1)))
	return ImageTexture.create_from_image(i)


## Projector cookie: uneven rings of a cheap torch.
static func faisceau() -> ImageTexture:
	var n := 256
	var i := Image.create(n, n, false, Image.FORMAT_RGB8)
	for y in n:
		for x in n:
			var p := Vector2(x + .5, y + .5) / n * 2.0 - Vector2.ONE
			p += Vector2(.03, -.02)
			var r := p.length()
			var a := p.angle()
			var v := .30 * smoothstep(1.0, .55, r) + .62 * smoothstep(.52, .10, r)
			v += .10 * exp(-pow((r - .56) / .035, 2)) + .07 * exp(-pow((r - .78) / .03, 2)) - .10 * exp(-pow((r - .20) / .05, 2))
			v *= 1.0 + .05 * sin(a * 5.0 + 1.0) * smoothstep(.2, .7, r)
			v *= smoothstep(1.0, .92, r)
			i.set_pixel(x, y, Color(v, v * .97, v * .90))
	return ImageTexture.create_from_image(i)
