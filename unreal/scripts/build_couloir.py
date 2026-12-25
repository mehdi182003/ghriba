"""Builds the corridor inside Unreal. Run in the editor (Python), after prepare_couloir.py.

Can be run again at any time: assets are updated in place and the level is rebuilt from scratch.
steps: textures, materials, meshes, joueur, level  (default: all). "joueur" needs the editor in English: -culture=en
"""
import json, math, os, sys
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_joueur

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
SRC = os.path.join(ROOT, "build/unreal")
DIR, TEX, MAT, MESH, LEVEL = "/Game/Couloir", "/Game/Commun/Textures", "/Game/Commun/Matieres", "/Game/Couloir/Mesh", "/Game/Couloir/Couloir"
EAL, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
P = unreal.MaterialProperty

# ---- same values as game/scripts/matieres.gd. Plain materials: linear colour, roughness, metal
PLAIN = {
    "verre": ((.02, .025, .022), .06, 0), "plastique_bleu": ((.025, .075, .17), .46, 0), "plastique_gris": ((.10, .095, .085), .42, 0),
    "email": ((.50, .48, .42), .22, 0), "fer": ((.09, .075, .065), .62, .85), "ampoule": ((.5, .47, .4), .15, 0),
    "cuir": ((.05, .03, .02), .5, 0),
}
SETS = ["carreaux", "enduit", "peinture", "platre_nu", "chaux", "bois_vieux", "bois_verni", "metal_peint", "granito", "pierre", "laine"]
SINGLE = ["ecaille", "photo1", "photo2", "photo3", "main_henne", "flaque"]
ADJUST = {"carreaux": (.60, (.82, .80, .78)), "granito": (.8, (.85, .83, .80)), "bois_verni": (1, (.60, .56, .53)), "laine": (1, (.74, .70, .64))}   # roughness, sRGB tint
DIRT = {"carreaux": (1.0, 1.0, .95), "bois_verni": (.55, 0, 0), "bois_vieux": (.5, 0, 0), "metal_peint": (.5, 0, 0), "laine": (.6, 0, 0), "granito": (.5, 0, 0)}       # grime, water, half width

CLEAR = {"verre", "ampoule", "ampoule_morte"}                  # glass: lets the moon and the lamps through
SHELL = {"sol", "plafond", "mur_gauche", "mur_droit", "mur_entree", "mur_vieux", "plinthes", "cables", "gravats"}

# ---- light. One candela scale for every lamp keeps the balance of the mock-up; exposure is fixed.
CANDELA = 30.0
EXPOSURE = -2.4


def lin(c):
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def ue(x, y, z):                    # Blender metres (Z up) -> Unreal centimetres
    return unreal.Vector(x * 100, -y * 100, z * 100)


def tex(n):
    return unreal.load_asset(TEX + "/T_" + n)


def log(*a):
    unreal.log("GHRIBA " + " ".join(str(x) for x in a))


# ------------------------------------------------------------------ textures
def textures():
    C = unreal.TextureCompressionSettings
    todo = [(s + "_" + k, k) for s in SETS for k in ("albedo", "normal", "orm")] + [(s, "raw" if s == "ecaille" else "albedo") for s in SINGLE]
    tasks = []
    for n, _ in todo:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(SRC, "tex", n + ".png"), destination_path=TEX, destination_name="T_" + n, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        tasks.append(t)
    AT.import_asset_tasks(tasks)
    for n, k in todo:
        t = tex(n)
        assert t, "texture not imported: " + n
        t.set_editor_property("srgb", k == "albedo")
        t.set_editor_property("compression_settings", {"albedo": C.TC_DEFAULT, "normal": C.TC_NORMALMAP, "orm": C.TC_MASKS, "raw": C.TC_MASKS}[k])
        if k == "normal":
            t.set_editor_property("flip_green_channel", True)      # OpenGL relief -> DirectX
        EAL.save_loaded_asset(t, False)
    log("textures", len(todo))


# ------------------------------------------------------------------ materials
def new_material(n):
    m = unreal.load_asset(MAT + "/" + n)
    if m:
        MEL.delete_all_material_expressions(m)
        return m
    return AT.create_asset(n, MAT, unreal.Material, unreal.MaterialFactoryNew())


def node(m, cls, x, y, **k):
    e = MEL.create_material_expression(m, cls, x, y)
    for a, b in k.items():
        e.set_editor_property(a, b)
    return e


def link(a, out, b, inp):
    assert MEL.connect_material_expressions(a, out, b, inp), "link %s.%s -> %s.%s" % (a.get_name(), out, b.get_name(), inp)


def to(a, out, prop):
    assert MEL.connect_material_property(a, out, prop), "link %s.%s -> %s" % (a.get_name(), out, prop)


def finish(m):
    MEL.layout_material_expressions(m); MEL.recompile_material(m); EAL.save_loaded_asset(m, False)


def mul(m, a, ao, b, bo, x, y):
    e = node(m, unreal.MaterialExpressionMultiply, x, y); link(a, ao, e, "A"); link(b, bo, e, "B"); return e


# years of dirt, thicker along the walls (Bord = half width of the room in metres, 0 = everywhere the same), and standing water
GRIME = r"""
float2 p = W.xy * 0.01 + W.z * float2(0.0071, 0.0053);
float px = W.x * 0.01;
float3 a = Texture2DSample(Ecaille, EcailleSampler, p * 0.23).rgb, b = Texture2DSample(Ecaille, EcailleSampler, p * 0.9 + 0.37).rgb, d = Texture2DSample(Ecaille, EcailleSampler, p * 3.1).rgb;
float edge = Bord > 0 ? smoothstep(Bord - 0.42, Bord, abs(px) + (b.g - 0.5) * 0.25) : 0;
float g = saturate(smoothstep(0.42, 0.78, a.g * 0.5 + b.r * 0.35 + d.g * 0.2) * 0.85 + edge * 0.8) * Crasse;
float pool = a.b * 0.7 + b.g * 0.3 - edge * 0.06;
float damp = smoothstep(0.52, 0.62, pool) * Eau, wet = smoothstep(0.605, 0.635, pool) * Eau;
float3 col = lerp(Alb, Alb * float3(0.30, 0.25, 0.19) + float3(0.010, 0.008, 0.005), g);
col *= lerp(1.0, 0.50, damp);
Rugosite = clamp(lerp(lerp(Rug, 0.88, g * 0.75), 0.13, max(wet, damp * 0.35)), 0.08, 1.0);
Normale = normalize(lerp(Nor, float3(0, 0, 1), max(wet * 0.97, damp * 0.6)));
return col;
"""


def custom(m, code, inputs, outputs, title):
    T = unreal.CustomMaterialOutputType
    c = node(m, unreal.MaterialExpressionCustom, -300, 0, code=code, description=title, output_type=T.CMOT_FLOAT3)
    ins, outs = [], []
    for n in inputs:
        i = unreal.CustomInput(); i.set_editor_property("input_name", n); ins.append(i)
    for n, k in outputs:
        o = unreal.CustomOutput(); o.set_editor_property("output_name", n); o.set_editor_property("output_type", T.CMOT_FLOAT3 if k == 3 else T.CMOT_FLOAT1); outs.append(o)
    c.set_editor_property("inputs", ins); c.set_editor_property("additional_outputs", outs)
    return c


def m_surface():
    """Textured props: albedo * tint, relief, occlusion/roughness/metal."""
    S = unreal.MaterialSamplerType
    m = new_material("M_Surface")
    al = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 0, parameter_name="Albedo", texture=tex("enduit_albedo"), sampler_type=S.SAMPLERTYPE_COLOR)
    no = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 300, parameter_name="Normal", texture=tex("enduit_normal"), sampler_type=S.SAMPLERTYPE_NORMAL)
    orm = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 600, parameter_name="ORM", texture=tex("enduit_orm"), sampler_type=S.SAMPLERTYPE_MASKS)
    tint = node(m, unreal.MaterialExpressionVectorParameter, -800, -250, parameter_name="Teinte", default_value=unreal.LinearColor(1, 1, 1, 1))
    ro = node(m, unreal.MaterialExpressionScalarParameter, -800, 850, parameter_name="Rugosite", default_value=1.0)
    c = custom(m, GRIME, ["Alb", "Nor", "Rug", "Ecaille", "W", "Crasse", "Eau", "Bord"], [("Normale", 3), ("Rugosite", 1)], "Crasse et eau")
    link(mul(m, al, "RGB", tint, "", -400, 0), "", c, "Alb"); link(no, "RGB", c, "Nor"); link(mul(m, orm, "G", ro, "", -400, 600), "", c, "Rug")
    link(node(m, unreal.MaterialExpressionTextureObjectParameter, -800, 1000, parameter_name="Ecaille", texture=tex("ecaille"), sampler_type=S.SAMPLERTYPE_MASKS), "", c, "Ecaille")
    link(node(m, unreal.MaterialExpressionWorldPosition, -800, 1150), "", c, "W")
    for k, (n, v) in enumerate((("Crasse", 0.0), ("Eau", 0.0), ("Bord", 0.0))):
        link(node(m, unreal.MaterialExpressionScalarParameter, -800, 1250 + 100 * k, parameter_name=n, default_value=v), "", c, n)
    to(c, "return", P.MP_BASE_COLOR); to(c, "Normale", P.MP_NORMAL); to(c, "Rugosite", P.MP_ROUGHNESS)
    to(orm, "B", P.MP_METALLIC); to(orm, "R", P.MP_AMBIENT_OCCLUSION)
    finish(m); return m


def m_plain():
    """No texture: colour, roughness, metal, glow."""
    m = new_material("M_Uni")
    c = custom(m, GRIME, ["Alb", "Nor", "Rug", "Ecaille", "W", "Crasse", "Eau", "Bord"], [("Normale", 3), ("Rugosite", 1)], "Crasse et eau")
    link(node(m, unreal.MaterialExpressionVectorParameter, -900, 0, parameter_name="Couleur", default_value=unreal.LinearColor(.1, .1, .1, 1)), "", c, "Alb")
    link(node(m, unreal.MaterialExpressionConstant3Vector, -900, 150, constant=unreal.LinearColor(0, 0, 1, 0)), "", c, "Nor")
    link(node(m, unreal.MaterialExpressionScalarParameter, -900, 250, parameter_name="Rugosite", default_value=.5), "", c, "Rug")
    link(node(m, unreal.MaterialExpressionTextureObjectParameter, -900, 700, parameter_name="Ecaille", texture=tex("ecaille"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS), "", c, "Ecaille")
    link(node(m, unreal.MaterialExpressionWorldPosition, -900, 850), "", c, "W")
    link(node(m, unreal.MaterialExpressionScalarParameter, -900, 950, parameter_name="Crasse", default_value=0.0), "", c, "Crasse")
    zero = node(m, unreal.MaterialExpressionConstant, -900, 1050, r=0.0); link(zero, "", c, "Eau"); link(zero, "", c, "Bord")
    to(c, "return", P.MP_BASE_COLOR); to(c, "Rugosite", P.MP_ROUGHNESS)
    to(node(m, unreal.MaterialExpressionScalarParameter, -400, 350, parameter_name="Metal", default_value=0.0), "", P.MP_METALLIC)
    to(node(m, unreal.MaterialExpressionVectorParameter, -400, 450, parameter_name="Lueur", default_value=unreal.LinearColor(0, 0, 0, 1)), "", P.MP_EMISSIVE_COLOR)
    finish(m); return m


def m_photo():
    m = new_material("M_Photo")
    to(node(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0, parameter_name="Albedo", texture=tex("photo1")), "RGB", P.MP_BASE_COLOR)
    to(node(m, unreal.MaterialExpressionScalarParameter, -400, 300, parameter_name="Rugosite", default_value=.16), "", P.MP_ROUGHNESS)
    finish(m); return m


def m_decal():
    m = new_material("M_Decalque")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_DEFERRED_DECAL)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    t = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, 0, parameter_name="Albedo", texture=tex("main_henne"))
    a = node(m, unreal.MaterialExpressionScalarParameter, -600, 300, parameter_name="Opacite", default_value=1.0)
    to(t, "RGB", P.MP_BASE_COLOR); to(mul(m, t, "A", a, "", -300, 200), "", P.MP_OPACITY)
    to(node(m, unreal.MaterialExpressionScalarParameter, -600, 420, parameter_name="Rugosite", default_value=.7), "", P.MP_ROUGHNESS)
    finish(m); return m


# port of game/shaders/mur.gdshader: oil paint below, limewash above, both flaking off the bare render
WALL = r"""
float3 wp = float3(W.x, W.z, W.y) * 0.01;                       // metres, Y up
#define CHAMP(p) (Texture2DSample(Ecaille, EcailleSampler, (p) * 0.61).r * 0.8 + Texture2DSample(Ecaille, EcailleSampler, (p) * 2.3).r * 0.2)
float3 slow = Texture2DSample(Ecaille, EcailleSampler, UV * 0.37).rgb;
float ln = Hauteur + (slow.g - 0.5) * 0.012;
float low = 1.0 - smoothstep(ln - 0.002, ln + 0.002, wp.y);
float band = smoothstep(ln - 0.034, ln - 0.031, wp.y) * low;

float damp = exp(-distance(wp, Humide) * 0.42);
float thr = lerp(0.90, 0.80, low) - Usure * 0.12 - damp * 0.42 - (slow.g - 0.5) * 0.20;
thr -= 0.20 * exp(-wp.y * 7.0) + 0.10 * exp(-abs(wp.y - Hauteur) * 14.0) * slow.b;
float f = CHAMP(UV);
float bare = smoothstep(thr, thr + 0.012, f);
float lift = smoothstep(thr - 0.05, thr, f) * (1.0 - bare);     // curled rim around each flake
float e = 0.0016;
float2 grad = float2(CHAMP(UV + float2(e, 0)) - f, CHAMP(UV + float2(0, e)) - f) / e;
float rim = smoothstep(thr - 0.035, thr, f) * (1.0 - smoothstep(thr + 0.012, thr + 0.05, f));

float3 col = lerp(Texture2DSample(HautA, HautASampler, UV).rgb, Texture2DSample(BasA, BasASampler, UV).rgb * Teinte, low);
col = lerp(col, float3(0.055, 0.032, 0.022), band * 0.9);
float ro = lerp(Texture2DSample(HautO, HautOSampler, UV).g, Texture2DSample(BasO, BasOSampler, UV).g, low);
float3 n = lerp(UnpackNormalMap(Texture2DSample(HautN, HautNSampler, UV)).xyz, UnpackNormalMap(Texture2DSample(BasN, BasNSampler, UV)).xyz, low);
col *= 1.0 + lift * 0.35;
float3 raw = Texture2DSample(NuA, NuASampler, UV * 1.3).rgb;
raw *= lerp(1.0, 0.55, smoothstep(0.03, 0.0, f - thr));         // contact shadow under the flakes
col = lerp(col, raw, bare);
n.xy *= Relief;
n = lerp(n, UnpackNormalMap(Texture2DSample(NuN, NuNSampler, UV * 1.3)).xyz, bare);
n.xy += clamp(grad * float2(-1.0, -1.0) * 0.020, -0.64, 0.64) * rim;   // green already flipped for DirectX

float leak = smoothstep(0.50, 0.68, Texture2DSample(Ecaille, EcailleSampler, float2((wp.x + wp.z) * 0.19, 0.31)).g);      // where the ceiling leaks
float along = wp.x * 0.7 + wp.z + (slow.r - 0.5) * 0.10 + (Texture2DSample(Ecaille, EcailleSampler, UV * 1.1).g - 0.5) * 0.05;
float drip = Texture2DSample(Ecaille, EcailleSampler, float2(along * 0.9, wp.y * 0.09)).b * 0.55 + Texture2DSample(Ecaille, EcailleSampler, float2(along * 2.7, wp.y * 0.22)).g * 0.45;
float runs = smoothstep(0.55, 0.95, slow.b) * smoothstep(0.6, 2.6, wp.y + slow.r) * 0.65 + smoothstep(0.46, 0.74, drip) * smoothstep(1.2 - leak, 2.9, wp.y + slow.r * 0.8) * leak * 0.75;
col = lerp(col, col * float3(0.42, 0.34, 0.25), clamp(runs * Coulures + damp * 0.8, 0.0, 0.88));
col *= lerp(0.45, 1.0, smoothstep(0.0, 0.45, wp.y + slow.r * 0.12));
col *= lerp(0.60, 1.0, smoothstep(2.86, 2.35, wp.y + slow.g * 0.2));

Normale = normalize(n);
Rugosite = clamp(lerp(ro, 0.93, bare) - damp * 0.30 * (1.0 - bare), 0.05, 1.0);
Speculaire = lerp(0.5, 0.25, bare);
Occlusion = 1.0 - rim * 0.4;
return col;
"""


def m_wall():
    S = unreal.MaterialSamplerType
    m = new_material("M_Mur")
    T = [("BasA", "peinture_albedo"), ("BasN", "peinture_normal"), ("BasO", "peinture_orm"), ("HautA", "enduit_albedo"), ("HautN", "enduit_normal"), ("HautO", "enduit_orm"),
         ("NuA", "platre_nu_albedo"), ("NuN", "platre_nu_normal"), ("Ecaille", "ecaille")]
    c = custom(m, WALL, ["UV", "W"] + [t[0] for t in T] + ["Hauteur", "Usure", "Relief", "Coulures", "Humide", "Teinte"], [("Normale", 3), ("Rugosite", 1), ("Speculaire", 1), ("Occlusion", 1)], "Peinture et chaux qui s'ecaillent")
    link(node(m, unreal.MaterialExpressionTextureCoordinate, -900, -200), "", c, "UV")
    link(node(m, unreal.MaterialExpressionWorldPosition, -900, -100), "", c, "W")
    for k, (n, t) in enumerate(T):
        st = S.SAMPLERTYPE_COLOR if t.endswith("albedo") else S.SAMPLERTYPE_NORMAL if t.endswith("normal") else S.SAMPLERTYPE_MASKS
        link(node(m, unreal.MaterialExpressionTextureObjectParameter, -900, 100 * k, parameter_name=n, texture=tex(t), sampler_type=st), "", c, n)
    for k, (n, v) in enumerate((("Hauteur", 1.35), ("Usure", .8), ("Relief", .6), ("Coulures", .85))):
        link(node(m, unreal.MaterialExpressionScalarParameter, -900, 1000 + 100 * k, parameter_name=n, default_value=v), "", c, n)
    # the damp spreads from the old house (Godot axes, metres)
    for k, (n, v) in enumerate((("Humide", (0, .8, -11.2)), ("Teinte", (1, 1, 1)))):
        link(node(m, unreal.MaterialExpressionVectorParameter, -900, 1450 + 200 * k, parameter_name=n, default_value=unreal.LinearColor(*v, 1)), "", c, n)
    to(c, "return", P.MP_BASE_COLOR)
    for n, p in (("Normale", P.MP_NORMAL), ("Rugosite", P.MP_ROUGHNESS), ("Speculaire", P.MP_SPECULAR), ("Occlusion", P.MP_AMBIENT_OCCLUSION)):
        to(c, n, p)
    finish(m); return m


def instance(n, parent, tx={}, sc={}, ve={}):
    i = unreal.load_asset(MAT + "/MI_" + n) or AT.create_asset("MI_" + n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, parent)
    for k, v in tx.items():
        MEL.set_material_instance_texture_parameter_value(i, k, v)
    for k, v in sc.items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in ve.items():
        MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1))
    MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
    return i


def materials():
    surf, plain, photo, decal, wall = m_surface(), m_plain(), m_photo(), m_decal(), m_wall()
    for s in SETS:
        r, c = ADJUST.get(s, (1, (1, 1, 1)))
        instance(s, surf, dict(Albedo=tex(s + "_albedo"), Normal=tex(s + "_normal"), ORM=tex(s + "_orm")), dict(Rugosite=r, **dict(zip(("Crasse", "Eau", "Bord"), DIRT.get(s, (0, 0, 0))))), dict(Teinte=lin(c)))
    for n, (c, r, me) in PLAIN.items():
        instance(n, plain, {}, dict(Rugosite=r, Metal=me, Crasse=.95 if n.startswith("plastique") else .6 if n in ("email", "fer") else 0), dict(Couleur=c, Lueur=(900, 560, 240) if n == "ampoule" else (0, 0, 0)))
    for n in ("photo1", "photo2", "photo3"):
        instance(n, photo, dict(Albedo=tex(n)))
    instance("mur_c", wall)
    instance("main_henne", decal, dict(Albedo=tex("main_henne")), dict(Opacite=1.25)); instance("flaque", decal, dict(Albedo=tex("flaque")), dict(Opacite=.7, Rugosite=.12))
    instance("nuit", plain, {}, dict(Rugosite=1), dict(Couleur=(0, 0, 0), Lueur=(.35, .50, .85)))          # sky seen through the window
    instance("vide", plain, {}, dict(Rugosite=1), dict(Couleur=(.004, .004, .004)))                        # stands for the rooms not imported yet
    man = json.load(open(os.path.join(SRC, "couloir.json")))                                                # what the new props need on top
    import matieres
    matieres.ensure(sorted({m for d in man.values() for m in d["mats"]} - set(SETS) - set(PLAIN) - {"mur_c"}))
    log("materials ok")


# ------------------------------------------------------------------ meshes
# what lies loose in the corridor (BP_Libre): shape of the collision, kilos, family of sounds
LIBRES = dict(chaise=("convexe:12", 3.5, "bois"), bidon_bleu=("convexe:1", 7.0, "plastique"), bidon_gris=("convexe:1", 5.0, "plastique"))


def meshes(only=None):
    """only: the names to bring in again, after prepare_couloir.py"""
    man = {n: d for n, d in json.load(open(os.path.join(SRC, "couloir.json"))).items() if not only or n in only}
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    pipe = unreal.InterchangeGenericAssetsPipeline()
    pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
    mp = pipe.get_editor_property("mesh_pipeline")
    for k, v in dict(build_nanite=False, collision=False, import_skeletal_meshes=False).items():
        mp.set_editor_property(k, v)
    pr = unreal.ImportAssetParameters()
    pr.set_editor_property("is_automated", True); pr.set_editor_property("replace_existing", True)
    pr.set_editor_property("override_pipelines", [unreal.SoftObjectPath(pipe.get_path_name())])
    for n, d in man.items():
        path = "%s/%s" % (MESH, n)
        mgr.import_asset(MESH, unreal.InterchangeManager.create_source_data(os.path.join(SRC, "mesh", n + ".glb")), pr)
        m = unreal.load_asset(path)
        assert isinstance(m, unreal.StaticMesh), "not imported: " + path
        slots = [str(s.get_editor_property("material_slot_name")) for s in m.get_editor_property("static_materials")]
        assert sorted(slots) == sorted(d["mats"]), "slots of %s: %s, expected %s" % (n, slots, d["mats"])
        sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); bs = sms.get_lod_build_settings(m, 0)
        bs.set_editor_property("generate_distance_field_as_if_two_sided", n in ("sol", "plafond", "burnous", "console_miroir_telephone"))
        bs.set_editor_property("distance_field_resolution_scale", 2.0 if n in SHELL else 1.0)
        sms.set_lod_build_settings(m, 0, bs)
        for i, s in enumerate(slots):
            sms.enable_section_cast_shadow(m, s not in CLEAR, 0, i)
        # check scale and axes against the source file: centimetres, (x, z, y)
        b, k = m.get_bounding_box(), 100
        lo = [(d["lo"][i] - d["pivot"][i]) * k for i in (0, 2, 1)]
        err = max(abs(a - c) for a, c in zip((b.min.x, b.min.y, b.min.z), lo))
        assert err < .5, "%s: bounds off by %.2f cm" % (n, err)
        if n in LIBRES:
            import build_maison; build_maison.shape(sms, m, LIBRES[n][0])
        EAL.save_loaded_asset(m, False)
    assign()
    log("meshes", len(man))


def assign():
    """Puts MI_<slot> on every slot. Returns the materials that do not exist yet."""
    man, missing = json.load(open(os.path.join(SRC, "couloir.json"))), set()
    for n in man:
        m = unreal.load_asset("%s/%s" % (MESH, n))
        for i, s in enumerate(m.get_editor_property("static_materials")):
            s = str(s.get_editor_property("material_slot_name")); mi = unreal.load_asset(MAT + "/MI_" + s)
            if not mi:
                missing.add(s)
            elif m.get_material(i) != mi:
                m.set_material(i, mi)
        EAL.save_loaded_asset(m, True)
    log("missing materials:", " ".join(sorted(missing)) or "none")
    return sorted(missing)


# ------------------------------------------------------------------ level
def level():
    les, act = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist(LEVEL):
        les.load_level(LEVEL); act.destroy_actors([a for a in act.get_all_level_actors() if not isinstance(a, unreal.WorldSettings) and type(a) is not unreal.Brush])
    else:
        les.new_level(LEVEL)

    def spawn(cls, name, loc, rot=None, folder="", **k):
        a = act.spawn_actor_from_class(cls, loc, rot or unreal.Rotator()); a.set_actor_label(name); a.set_folder_path(folder)
        for x, y in k.items():
            a.set_editor_property(x, y)
        return a

    def mesh(name, asset, loc, rot=None, scale=None, folder="Couloir", mat=None, shadow=True):
        a = spawn(unreal.StaticMeshActor, name, loc, rot, folder); c = a.static_mesh_component
        c.set_static_mesh(unreal.load_asset(asset)); c.set_editor_property("cast_shadow", shadow); c.set_editor_property("cast_shadow_as_two_sided", shadow)
        if scale:
            a.set_actor_scale3d(scale)
        if mat:
            c.set_material(0, unreal.load_asset(MAT + "/MI_" + mat))
        return a

    man = json.load(open(os.path.join(SRC, "couloir.json")))
    # once the kitchen and the bedroom exist, their walls and skirtings with a doorway take the place of the plain ones
    swap = {"mur_droit": ("cuisine", ["/Game/Cuisine/Mesh/couloir_mur_d_ouvert"]), "mur_gauche": ("chambre", ["/Game/Chambre/Mesh/couloir_mur_g_ouvert"])}
    if build_joueur.ready("cuisine") and build_joueur.ready("chambre"):
        swap["plinthes"] = ("cuisine", ["/Game/Cuisine/Mesh/couloir_plinthe_d_ouverte", "/Game/Chambre/Mesh/couloir_plinthe_g_ouverte"])
    for n, d in man.items():
        x, y, z = d["pivot"]
        if n in swap and build_joueur.ready(swap[n][0]):
            for m in swap[n][1]:
                mesh(m.split("/")[-1], m, unreal.Vector(0, 0, 0), folder="Couloir/Murs")
            continue
        if n in LIBRES and EAL.does_asset_exist("/Game/Commun/Jeu/BP_Libre"):
            a = spawn(EAL.load_blueprint_class("/Game/Commun/Jeu/BP_Libre"), n, unreal.Vector(x * 100, z * 100, y * 100), None, "Couloir/Objets", tags=[unreal.Name(t) for t in ("couloir", n, "libre", "piece:" + n)]); c = a.get_component_by_class(unreal.StaticMeshComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset("%s/%s" % (MESH, n))); a.set_editor_property("Masse", LIBRES[n][1]); a.set_editor_property("Son", LIBRES[n][2]); c.set_editor_property("cast_shadow_as_two_sided", True); continue
        clear = n in ("ampoule", "ampoule_morte", "fil_ampoule")          # the socket would print a black disc on the ceiling
        if n == "porte_ancienne":
            mesh(n, "%s/%s" % (MESH, n), ue(-.48, 11.16, .06), folder="Couloir/Portes"); continue
        a = mesh(n, "%s/%s" % (MESH, n), unreal.Vector(x * 100, z * 100 + (4 if n == "encadrement_ancien" else 0), y * 100), folder="Couloir/Murs" if n in SHELL else "Couloir/Objets", shadow=not clear)
        if clear:
            a.static_mesh_component.set_editor_property("affect_dynamic_indirect_lighting", False)

    # stand-ins until the other rooms are imported: dark boxes behind the living-room opening and the old door, night sky at the window
    cube = "/Engine/BasicShapes/Cube"
    if not build_joueur.ready("salon"):
        mesh("bouchon_salon", cube, ue(-2.3, 4.475, 1.1), scale=unreal.Vector(.1, 3, 3), folder="Provisoire", mat="vide")
        for n, y in (("a", 3.2), ("b", 5.75)):
            mesh("bouchon_salon_" + n, cube, ue(-1.75, y, 1.1), scale=unreal.Vector(1.2, .1, 3), folder="Provisoire", mat="vide")
        for n, z in (("sol", -.08), ("haut", 2.5)):
            mesh("bouchon_salon_" + n, cube, ue(-1.75, 4.475, z), scale=unreal.Vector(1.2, 2.7, .1), folder="Provisoire", mat="vide")
    if not EAL.does_asset_exist("/Game/Axxam/Axxam"):
        mesh("bouchon_axxam", cube, ue(0, 11.9, 1.0), scale=unreal.Vector(2.2, .1, 3), folder="Provisoire", mat="vide")
    # the old house is loaded from the middle of the corridor on: seen from further, its open door showed the sky. Black, inside the thickness of its far wall and of its floor
    for n, p, k in (("mur", (-.55, 18.7, .95), (7.4, .05, 3.2)), ("sol", (.55, 15.0, -.22), (5.0, 7.3, .03))):
        c = mesh("fond_axxam_" + n, cube, ue(*p), scale=unreal.Vector(*k), folder="Fonds", mat="vide", shadow=False).static_mesh_component; c.set_collision_profile_name("NoCollision"); c.set_editor_property("affect_dynamic_indirect_lighting", False)
    if not EAL.does_asset_exist("/Game/Cour/Cour"):                          # the real yard and the real sky are there now: from the street this panel stuck out of the wall
        mesh("ciel_fenetre", cube, ue(9.0, 7.2, 2.0), scale=unreal.Vector(.1, 14, 8), folder="Provisoire", mat="nuit", shadow=False)

    U = unreal.LightUnits.CANDELAS
    def light(cls, name, loc, rot, cd, color, radius, reach, fog, **k):
        a = spawn(cls, name, loc, rot, "Lumieres"); c = a.light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for x, y in dict(intensity_units=U, intensity=cd, source_radius=radius * 100, attenuation_radius=reach * 100, volumetric_scattering_intensity=fog, cast_volumetric_shadow=True, **k).items():
            c.set_editor_property(x, y)
        c.set_light_color(unreal.LinearColor(*color, 1)); return a

    for l in json.load(open(os.path.join(ROOT, "game/assets/lights.json"))):
        if l["room"] != "couloir":
            continue
        p, cd = ue(*l["pos"]), l["energy"] * CANDELA
        if l["type"] == "spot":
            light(unreal.SpotLight, l["name"], p, unreal.MathLibrary.find_look_at_rotation(p, ue(*l["target"])), cd, l["color"], l["radius"], l["range"], 12.0, outer_cone_angle=l["angle"], inner_cone_angle=l["angle"] * .7)
        else:
            light(unreal.PointLight, l["name"], p, None, cd, l["color"], l["radius"], l["range"], .5)
    light(unreal.PointLight, "lueur_sous_la_porte", ue(0, 10.99, .075), None, .16 * 2.3 * CANDELA, lin((1.0, .52, .20)), .01, 1.7, 2.0)

    # density x extinction scale is what the rooms see near the eye; the density alone is what hides the mountains and the sky
    fog = spawn(unreal.ExponentialHeightFog, "brouillard", ue(0, 5, 0), folder="Lumieres").component
    for k, v in dict(fog_density=.015, fog_height_falloff=.001, fog_max_opacity=1.0, fog_cutoff_distance=30000.0, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.45, volumetric_fog_extinction_scale=20.0, volumetric_fog_distance=2200.0,
                     volumetric_fog_albedo=unreal.Color(r=204, g=209, b=219, a=255)).items():
        fog.set_editor_property(k, v)
    fog.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0, 0, 0, 1))

    pp = spawn(unreal.PostProcessVolume, "image", ue(0, 5, 1), folder="Lumieres", unbound=True); s = pp.get_editor_property("settings")
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=EXPOSURE, bloom_intensity=.6, vignette_intensity=.55, scene_fringe_intensity=.25,
                     film_grain_intensity=.2, color_saturation=unreal.Vector4(.86, .86, .86, 1),
                     film_toe=.50, film_slope=.86, local_exposure_shadow_contrast_scale=.80, local_exposure_highlight_contrast_scale=.75, indirect_lighting_intensity=1.0, lumen_diffuse_color_boost=1.5, lumen_scene_lighting_quality=1.0, lumen_scene_detail=2.0, lumen_final_gather_quality=1.5, lumen_reflection_quality=1.0).items():
        s.set_editor_property("override_" + k, True); s.set_editor_property(k, v)
    pp.set_editor_property("settings", s)

    # wet floor, and the henna hands round the old door: the grandmother kept counting them
    def decal(name, m, loc, rot, half):
        a = spawn(unreal.DecalActor, name, loc, rot, "Decalques"); a.decal.set_editor_property("decal_size", unreal.Vector(*half)); a.set_decal_material(unreal.load_asset(MAT + "/MI_" + m))
    for i, (x, z, r) in enumerate(((-.72, 1.30, -12), (-.74, 1.62, 9), (.70, 1.18, 4), (.76, 1.47, -7), (.68, 1.74, 15), (-.36, 2.20, -4), (.28, 2.24, 8))):
        decal("main_porte_%d" % i, "main_henne", ue(x, 11.0, z - .03), unreal.Rotator(pitch=0, yaw=-90, roll=90 + r), (11, 15, 15))
    for i, (y, z, r) in enumerate(((8.05, 1.30, -51), (8.45, 1.42, -60), (8.95, 1.22, -42), (9.5, 1.36, -55), (10.1, 1.18, -48))):
        decal("main_mur_%d" % i, "main_henne", ue(-.95, y, z), unreal.Rotator(pitch=0, yaw=180, roll=90 + r), (10, 14.5, 14.5))
    for i, (x, y, w) in enumerate(((.35, 7.6, 1.5), (-.5, 9.9, 1.1), (.2, 1.4, 1.2))):
        decal("flaque_%d" % i, "flaque", ue(x, y, 0), unreal.Rotator(pitch=-90, yaw=y * 57, roll=0), (12, w * 50, w * 65))

    # same framings as game/scripts/demo.gd (couloir, couloir_lampe, miroir). Godot gives a vertical field of view of 68 degrees
    for n, p, t in (("camera_couloir", (.12, .55, 1.58), (-.10, 9.0, 1.25)), ("camera_fond", (.2, 6.9, 1.58), (-.12, 11.0, 1.25)), ("camera_miroir", (-.55, 1.75, 1.55), (.85, 2.85, 1.30))):
        p, t = ue(*p), ue(*t)
        c = spawn(unreal.CameraActor, n, p, unreal.MathLibrary.find_look_at_rotation(p, t), "Cameras").camera_component
        c.set_editor_property("field_of_view", math.degrees(2 * math.atan(math.tan(math.radians(34)) * 16 / 9))); c.set_editor_property("aspect_ratio", 16 / 9)
    spawn(unreal.PlayerStart, "depart", ue(0, .8, .95), unreal.Rotator(yaw=-90))
    if EAL.does_asset_exist("/Game/Joueur/BP_Couloir"):
        build_joueur.place(spawn, mesh, ue)
        if EAL.does_asset_exist("/Game/Joueur/BP_Etape"):
            import build_enigmes; build_enigmes.place("couloir", lambda cls, name, loc, rot=None, folder="", tags=(), **k: spawn(cls, name, loc, rot, folder, tags=[unreal.Name(str(t)) for t in tags], **k))
    if EAL.does_asset_exist("/Game/Commun/Jeu/BP_Libre"):
        import build_physique; build_physique.nommer()
    import lumieres; lumieres.poser(save=False)
    les.save_current_level()
    log("level", len(act.get_all_level_actors()), "actors")


def run(steps):
    for s in steps:
        with unreal.ScopedSlowTask(1, "Ghriba: " + s):
            dict(textures=textures, materials=materials, meshes=meshes, joueur=build_joueur.build, level=level)[s]()
    log("done:", " ".join(steps))


if __name__ == "__main__":
    ALL = ["textures", "materials", "meshes", "joueur", "level"]
    run([a for a in sys.argv[1:] if a in ALL] or ALL)
