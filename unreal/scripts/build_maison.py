"""The whole house inside Unreal, from build/unreal/maison.json (run prepare_maison.py first). Run in the editor (Python).

meshes(lieu, a, b)   imports the parts that changed, a slice at a time; returns how many are left. Call it until 0
assign(lieu)         puts the materials back on the slots without importing; returns the names still missing
level(lieu)          /Game/<Lieu>/<Lieu>, erased then rebuilt: parts, lamps, flames, cameras
maison()             /Game/Maison/Maison, erased then rebuilt: fog, picture settings and every place in streaming
look(), shoot()      control pictures of the open level in build/unreal/captures/maison/

Everything can be run again: nothing piles up. A part keeps the fingerprint of its .glb in a metadata tag.
Actors carry tags: place, prop, kind, "piece:<name of the .glb>", "rechange" and "remplace:<part>" (hidden until the game swaps them), "courant" (lamps off until the power is back), "flamme:<part>".
"""
import json, math, os, sys, time
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_couloir as bc
import enigmes
from build_couloir import CANDELA, EXPOSURE, EAL, MEL, AT, MAT, P, ROOT, custom, link, lin, new_material, node, to, ue

HOME, JEU = "/Game/Maison", "/Game/Commun/Jeu"
DATA = os.path.join(ROOT, "build/unreal/maison.json")
PHOTOS = os.path.join(ROOT, "build/unreal/captures/maison")
OF = lambda c: unreal.get_editor_subsystem(c)
V, R = unreal.Vector, unreal.Rotator
MOON, FIRE, OIL, WAX, BULB = (.50, .66, 1.0), (1.0, .43, .13), (1.0, .56, .22), (1.0, .60, .26), (1.0, .72, .38)
MOON_AT = (4.45, -1.27, 3.38)                               # towards the moon, Blender axes: the disc of dehors/lune


def log(*a):
    unreal.log("GHRIBA maison " + " ".join(str(x) for x in a))


def data():
    return json.load(open(DATA, encoding="utf8"))


def parts(lieu, D=None):
    return {p["nom"]: p for p in (D or data())["pieces"].values() if p["lieu"] == lieu}


def folder(lieu, D=None):
    return "/Game/" + (D or data())["lieux"][lieu]


# ------------------------------------------------------------------ meshes
def stamp(p, rules):
    return "%s/%d/%s%d%d" % (p["empreinte"], rules, p["collision"], p["nanite"], p["deux_faces"])


def todo(lieu):
    D = data(); out = []
    for n, p in parts(lieu, D).items():
        a = "%s/Mesh/%s" % (folder(lieu, D), n)
        if not EAL.does_asset_exist(a) or EAL.get_metadata_tag(unreal.load_asset(a), "Ghriba") != stamp(p, D["regles"]):
            out.append(n)
    return out


def meshes(lieu, a=0, b=30, seconds=50):
    """Imports the parts a to b of those that changed, stops after `seconds`. Returns the number of parts left to do."""
    D = data(); P_, dst, names = parts(lieu, D), folder(lieu, D) + "/Mesh", todo(lieu); t0, done, lack = time.time(), 0, set()
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted(); sms = OF(unreal.StaticMeshEditorSubsystem); sets = {}
    for n in names[a:b]:
        if time.time() - t0 > seconds:
            break
        p = P_[n]; k = (p["nanite"], p["deux_faces"], 1.5 if p["geo"]["tris"] > 6000 or p["collision"] == "exact" else 1.0)
        if k not in sets:
            pipe = unreal.InterchangeGenericAssetsPipeline(); pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False); mp = pipe.get_editor_property("mesh_pipeline")
            for x, y in dict(build_nanite=k[0], nanite_triangle_threshold=0, collision=False, import_skeletal_meshes=False, generate_lightmap_u_vs=False, generate_distance_field_as_if_two_sided=k[1], distance_field_resolution_scale=k[2]).items():
                mp.set_editor_property(x, y)
            pr = unreal.ImportAssetParameters(); pr.set_editor_property("is_automated", True); pr.set_editor_property("replace_existing", True); pr.set_editor_property("override_pipelines", [unreal.SoftObjectPath(pipe.get_path_name())]); sets[k] = (pr, pipe)
        path = "%s/%s" % (dst, n); mgr.import_asset(dst, unreal.InterchangeManager.create_source_data(os.path.join(ROOT, p["fichier"])), sets[k][0])
        m = unreal.load_asset(path); assert isinstance(m, unreal.StaticMesh), "not imported: " + path
        slots = names_of(m); assert sorted(slots) == sorted(p["geo"]["mats"]), "slots of %s: %s, expected %s" % (n, slots, p["geo"]["mats"])
        b_ = m.get_bounding_box(); err = max(abs(x - y) for x, y in zip((*b_.min.to_tuple(), *b_.max.to_tuple()), p["lo"] + p["hi"])); assert err < .5, "%s: bounds off by %.2f cm" % (n, err)
        if k[0]:                                            # the fallback serves the collision and Lumen: keep it whole
            s = sms.get_nanite_settings(m); s.set_editor_property("enabled", True); s.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES); s.set_editor_property("fallback_percent_triangles", 1.0); sms.set_nanite_settings(m, s, True)
        for i, s in enumerate(slots):
            if s in p["sans_ombre"] and len(slots) > 1:
                sms.enable_section_cast_shadow(m, False, 0, i)
        shape(sms, m, p["collision"]); lack |= dress(m)
        EAL.set_metadata_tag(m, "Ghriba", stamp(p, D["regles"])); EAL.save_loaded_asset(m, False); done += 1
    left = len(names) - done; log("meshes", lieu, done, "done,", left, "left, %.0f s" % (time.time() - t0), "without material: " + " ".join(sorted(lack)) if lack else ""); return left


def names_of(m):
    return [str(s.get_editor_property("material_slot_name")) for s in m.get_editor_property("static_materials")]


def shape(sms, m, kind):
    T = unreal.CollisionTraceFlag; sms.remove_collisions(m)
    if kind == "boite":
        sms.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
    elif kind == "convexe:1":
        sms.add_simple_collisions(m, unreal.ScriptCollisionShapeType.NDOP26)
    elif kind.startswith("convexe"):
        if not sms.set_convex_decomposition_collisions(m, int(kind[8:]), 16, 60000):
            sms.add_simple_collisions(m, unreal.ScriptCollisionShapeType.NDOP26)
    m.get_editor_property("body_setup").set_editor_property("collision_trace_flag", T.CTF_USE_COMPLEX_AS_SIMPLE if kind == "exact" else T.CTF_USE_DEFAULT)


# ------------------------------------------------------------------ materials
def dress(m):
    """Puts MI_<slot> on every slot. Returns the names that do not exist yet."""
    lack = set()
    for i, s in enumerate(names_of(m)):
        a = MAT + "/MI_" + s
        if not EAL.does_asset_exist(a):
            lack.add(s); continue
        a = unreal.load_asset(a)
        if m.get_material(i) != a:
            m.set_material(i, a)
    return lack


def assign(lieu):
    lack, n = set(), 0
    for p in parts(lieu):
        a = "%s/Mesh/%s" % (folder(lieu), p)
        if EAL.does_asset_exist(a):
            m = unreal.load_asset(a); old = [m.get_material(i) for i in range(len(names_of(m)))]; lack |= dress(m)
            if old != [m.get_material(i) for i in range(len(old))]:
                EAL.save_loaded_asset(m, False); n += 1
    log("assign", lieu, n, "meshes changed, missing:", " ".join(sorted(lack)) or "none"); return sorted(lack)


# ------------------------------------------------------------------ fire. A quad that turns to the eye around its foot (Largeur x Hauteur in centimetres)
TURN = r"""
float2 f = normalize(VersOeil.xy + float2(0.001, 0));
return float3(-f.y, f.x, 0) * (0.5 - UV.x) * Largeur + float3(0, 0, 1 - UV.y) * Hauteur - Depuis;
"""
CANDLE = r"""
float t = T + Phase * 17.3;
float2 p = float2(UV.x * 2 - 1, 1 - UV.y);                      // y: 0 at the wick, 1 at the top of the quad
p.x += (sin(t * 5.1 + p.y * 2.5) * 0.5 + sin(t * 11.7 - p.y * 4.0) * 0.22 + sin(t * 1.9 + Phase) * 0.5) * 0.13 * p.y * p.y;
float y = p.y / (0.80 + 0.07 * sin(t * 3.3) + 0.05 * sin(t * 13.1 + Phase));
float w = 0.66 * pow(saturate(y), 0.45) * pow(saturate(1 - y), 0.80);
float d = abs(p.x) / max(w, 0.001), body = smoothstep(1.0, 0.30, d), core = smoothstep(0.80, 0.0, d) * smoothstep(0.05, 0.30, y);
float3 c = lerp(float3(1.0, 0.26, 0.03), float3(1.0, 0.66, 0.26), core) * body * (0.25 + core) * lerp(0.35, 1.0, smoothstep(0.0, 0.35, y));
return (c + float3(0.03, 0.08, 0.40) * body * smoothstep(0.26, 0.0, y) * 0.35) * smoothstep(1.0, 0.86, max(abs(UV.x * 2 - 1), 0)) * Force;
"""
BLAZE = r"""
struct N {
    float h(float2 p) { p = frac(p * float2(123.34, 345.45)); p += dot(p, p + 34.345); return frac(p.x * p.y); }
    float v(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + 1), f.x), f.y); }
    float s(float2 p) { return v(p) * 0.53 + v(p * 2.03 + 7.1) * 0.29 + v(p * 4.1 + 3.7) * 0.18; }
} n;
float t = T + Phase * 9.7;
float2 p = float2(UV.x * 2 - 1, 1 - UV.y);
float a = n.s(float2(p.x * 1.5 + Phase * 5, p.y * 1.7 - t * 1.35)), b = n.s(float2(p.x * 3.6 - Phase * 3, p.y * 2.6 - t * 2.3));
float x = p.x + (a - 0.5) * 1.15 * p.y;                         // tongues lean more as they rise
float w = 0.70 * pow(saturate(1 - p.y), 0.62) * smoothstep(-0.10, 0.22, p.y) * (0.55 + 0.75 * b);
float f = saturate(1 - abs(x) / max(w, 0.001)) * saturate(1.30 - p.y * 1.05 - (1 - b) * p.y * 1.25);
f = smoothstep(0.04, 0.80, f) * smoothstep(1.0, 0.80, abs(UV.x * 2 - 1));
return (float3(1.0, 0.24, 0.035) * f + float3(0.85, 0.52, 0.18) * f * f * f) * Force;
"""


THREAD = r"""
float px = 2 * length(P - LWCToFloat(ResolvedView.TranslatedWorldCameraOrigin)) / (ResolvedView.ViewToClip[0][0] * ResolvedView.ViewSizeAndInvSize.x);
return min(max(Pixels * 0.5 * px, Rayon), Rayon * 5) - Rayon;
"""


def thread(name, mat, radius):
    """A yarn seen from afar is thinner than a pixel and breaks into dots: the tube swells to stay Pixels wide, and darkens as it does."""
    X = unreal; p = HOME + "/Feu/M_Fil"; m = X.load_asset(p) if EAL.does_asset_exist(p) else None; src = X.load_asset(MAT + "/MI_" + mat); T = {str(n): MEL.get_material_instance_texture_parameter_value(src, n) for n in MEL.get_texture_parameter_names(src)}
    if m:
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset("M_Fil", HOME + "/Feu", X.Material, X.MaterialFactoryNew())
    S = lambda n, v, y: node(m, X.MaterialExpressionScalarParameter, -1100, y, parameter_name=n, default_value=v)
    pos = node(m, X.MaterialExpressionWorldPosition, -1100, 500, world_position_shader_offset=X.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE_NO_OFFSETS)
    g = custom(m, THREAD.replace("LWCToFloat(ResolvedView.TranslatedWorldCameraOrigin)", "0"), ["P", "Pixels", "Rayon"], [], "Largeur minimale")
    link(pos, "", g, "P"); link(S("Pixels", .85, 600), "", g, "Pixels"); rad = S("Rayon", radius, 700); link(rad, "", g, "Rayon")
    n = node(m, X.MaterialExpressionVertexNormalWS, -500, 700); w = node(m, X.MaterialExpressionMultiply, -300, 600); link(g, "", w, "A"); link(n, "", w, "B"); to(w, "", P.MP_WORLD_POSITION_OFFSET)
    al = node(m, X.MaterialExpressionTextureSample, -1100, 0, texture=T["Albedo"]); d = custom(m, "return C * sqrt(Rayon / (Rayon + max(G, 0)));", ["C", "G", "Rayon"], [], "Plus sombre de loin"); link(al, "RGB", d, "C"); link(g, "", d, "G"); link(rad, "", d, "Rayon")
    to(d, "", P.MP_BASE_COLOR); to(S("Rugosite", .92, 300), "", P.MP_ROUGHNESS); MEL.layout_material_expressions(m); MEL.recompile_material(m); EAL.save_loaded_asset(m, False)
    p = HOME + "/Feu/MI_" + name; i = X.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_" + name, HOME + "/Feu", X.MaterialInstanceConstant, X.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, m); MEL.set_material_usage_override(i, X.MaterialUsage.MATUSAGE_NANITE, True, True); MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)


def fire():
    """M_Bougie, M_Feu and their instances. Additive, unlit, no texture."""
    X = unreal
    for name, code, force, w, h in (("M_Bougie", CANDLE, 150.0, 2.2, 4.2), ("M_Feu", BLAZE, 15.0, 26.0, 34.0)):
        p = "%s/Feu/%s" % (HOME, name); m = X.load_asset(p) if EAL.does_asset_exist(p) else None
        if m:
            MEL.delete_all_material_expressions(m)
        else:
            m = AT.create_asset(name, HOME + "/Feu", X.Material, X.MaterialFactoryNew())
        for a, b in dict(blend_mode=X.BlendMode.BLEND_ADDITIVE, shading_model=X.MaterialShadingModel.MSM_UNLIT, two_sided=True).items():
            m.set_editor_property(a, b)
        S = lambda n, v, y: node(m, X.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
        uv, tm, ph = node(m, X.MaterialExpressionTextureCoordinate, -900, 0), node(m, X.MaterialExpressionTime, -900, 100), S("Phase", 0.0, 200)
        c = custom(m, code, ["UV", "T", "Phase", "Force"], [], "Flamme"); link(uv, "", c, "UV"); link(tm, "", c, "T"); link(ph, "", c, "Phase"); link(S("Force", force, 300), "", c, "Force"); to(c, "", P.MP_EMISSIVE_COLOR)
        pos, at, eye = node(m, X.MaterialExpressionWorldPosition, -1200, 500, world_position_shader_offset=X.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), node(m, X.MaterialExpressionActorPositionWS, -1200, 600), node(m, X.MaterialExpressionCameraPositionWS, -1200, 700)
        def sub(a, b, y):
            e = node(m, X.MaterialExpressionSubtract, -900, y); link(a, "", e, "A"); link(b, "", e, "B"); return e
        g = custom(m, TURN, ["UV", "VersOeil", "Depuis", "Largeur", "Hauteur"], [], "Tourne vers l'oeil"); link(uv, "", g, "UV"); link(sub(eye, at, 500), "", g, "VersOeil"); link(sub(pos, at, 600), "", g, "Depuis"); link(S("Largeur", w, 700), "", g, "Largeur"); link(S("Hauteur", h, 800), "", g, "Hauteur")
        to(g, "", P.MP_WORLD_POSITION_OFFSET); MEL.layout_material_expressions(m); MEL.recompile_material(m); EAL.save_loaded_asset(m, False)
    def inst(n, parent, **sc):
        p = "%s/Feu/MI_%s" % (HOME, n); i = X.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_" + n, HOME + "/Feu", X.MaterialInstanceConstant, X.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, X.load_asset(parent if "/" in parent else "%s/Feu/%s" % (HOME, parent)))
        for k, v in sc.items():
            MEL.set_material_instance_scalar_parameter_value(i, k, v)
        MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
    if EAL.does_asset_exist(MAT + "/MI_ecran"):
        inst("ecran_allume", MAT + "/MI_ecran", Allume=1.0)
    for n, src, k in (("ciel_vif", "ciel_nuit", 5.5), ("montagnes_vives", "fond_montagnes", 5.0)):      # brighter than the texture says, to go with the moon
        if EAL.does_asset_exist(MAT + "/MI_" + src):
            inst(n, MAT + "/MI_" + src, Intensite=k)
    for k in range(4):
        inst("bougie_%d" % k, "M_Bougie", Phase=k * .37, Largeur=2.1 + .1 * k, Hauteur=4.4 - .3 * k)
        inst("feu_%d" % k, "M_Feu", Phase=k * .61 + .1, Largeur=(34, 27, 22, 17)[k], Hauteur=(46, 36, 28, 20)[k])
    thread("fil_chaine", "laine_filee", .11); log("fire ok")


# ------------------------------------------------------------------ light. Positions in metres, Blender axes; strengths in candelas on the scale of the corridor
# (type, name, position, target, candelas, colour, source radius, reach, fog, extras). extras: angle, w, h (rect, metres), ombre=False, tag
def json_lights(room):
    out = []
    for l in json.load(open(os.path.join(ROOT, "game/assets/lights.json"))):
        if l["room"] == room:
            out.append((l["type"], l["name"], l["pos"], l.get("target"), l["energy"] * CANDELA, l["color"], l["radius"], l["range"], 12.0 if "lune" in l["name"] else .3 if l["type"] == "spot" else .5, dict(angle=l["angle"], tag="tele" if l["name"] == "tele" else None) if "angle" in l else {}))
    return out


def moonbeam(name, at, lux, angle, away, d=None):
    """The moon through an opening `at`: a narrow spot far outside, on the side of the moon (or along d)."""
    d = d or tuple(-c for c in MOON_AT); k = away / math.sqrt(sum(c * c for c in d)); return ("spot", name, tuple(a - c * k for a, c in zip(at, d)), at, lux * away * away, MOON, .05, away + 9, 12.0, dict(angle=angle))


def soft(name, at, cd, color, reach, **k):
    """The light of a room that no single bounce carries: no shadow, no highlight, no fog. Keeps the dark readable without greying it."""
    return ("point", "douceur_" + name, at, None, cd, color, .3, reach, 0.0, dict(ombre=False, doux=True, **k))


def lamps(lieu, P_):
    """The table of the place. Wicks come from the models, so that a flame follows its candle.
    Seen and tuned in Unreal: salon, axxam. The others come from pipeline/vue_piece.py and still have to be looked at."""
    L = json_lights(lieu)
    def at(n, up=0.0):                                      # origin of a part, in metres
        x, y, z = P_[n]["pos"]; return (x / 100, -y / 100, z / 100 + up)
    def mid(n):                                             # middle of a part whose origin is the one of the house
        a, b = P_[n]["monde"]; return ((a[0] + b[0]) / 200, -(a[1] + b[1]) / 200, (a[2] + b[2]) / 200)
    def oil(n, cd=5.0, **k):
        for i, w in enumerate(wicks(P_, n)):
            L.append(("point", "%s_lueur_%d" % (n, i), (w[0], w[1], w[2] + .03), None, cd, OIL, .012, 6, .6, k))
    if lieu == "salon":                                     # the set lights the room by itself; a breath of sky leaks round the shutters
        L += [soft("bougies", (-2.75, 4.35, 1.55), 9, (1.0, .66, .38), 4.5), soft("fenetre", (-4.45, 5.4, 1.75), 7, (.50, .66, 1.0), 4.0), soft("tele", (-2.6, 6.2, 1.3), 5, (.55, .72, 1.0), 3.5, tag="tele")]
    if lieu == "axxam":
        L.append(("point", "braises", (1.21, 14.68, -.02), None, 14.0, (1.0, .30, .07), .16, 4, .4, {}))
        L += [soft("foyer", (.25, 14.9, 1.7), 20, (1.0, .62, .34), 6.5), soft("etable", (-3.3, 15.4, 1.1), 9, (.58, .68, .95), 4.5), soft("toit", (-.6, 15.2, 2.9), 7, (1.0, .66, .40), 5.0)]
        L = [q if q[1] != "foyer" else q[:5] + ((1.0, .50, .19),) + q[6:] for q in L]
    if lieu == "cuisine":
        L += [soft("lampe", (2.6, 1.3, 1.6), 9, (1.0, .66, .36), 4.5), soft("fenetre", (3.3, 3.0, 1.7), 6, (.50, .66, 1.0), 3.5), ("rect", "ciel_cuisine", (3.45, 4.02, 1.75), (3.3, 2.0, .7), 60.0, (.45, .60, 1), 0, 6, 0.0, dict(w=.9, h=.8)),
              ("rect", "neon", (2.90, 1.80, 2.735), (2.90, 1.80, 0), 130.0, (.90, 1, .92), 0, 8, .5, dict(w=1.1, h=.05, tag="courant"))]; oil("lampe_petrole", 25.0, tag="lampe_petrole")
    if lieu == "cour":
        L += [("point", "applique", mid("applique_cour_ampoule"), None, 130.0, BULB, .045, 10, 1.0, dict(tag="courant")), soft("ciel", (4.3, 7.4, 2.6), 26, (.42, .60, 1.0), 6.5), soft("puits", (3.4, 9.7, 2.0), 7, (.42, .60, 1.0), 4.0), soft("four", (5.0, 7.2, 1.7), 28, (.42, .60, 1.0), 4.0)]
    if lieu == "chambre":
        L += [soft("fenetre", (-4.3, 9.4, 1.6), 9, (.50, .66, 1.0), 4.5), soft("armoire", (-2.6, 9.1, 1.4), 22, (.80, .76, .84), 4.5), soft("sol", (-3.4, 8.6, .8), 8, (.62, .70, .95), 3.5), moonbeam("lune_chambre", (-5.35, 9.83, 1.60), 100, 7, 7, (4.25, 1.3, -3.65)), ("rect", "ciel_chambre", (-5.95, 9.83, 1.7), (-3, 9.83, 1.2), 30.0, (.45, .60, 1), 0, 6, 0.0, dict(w=1.4, h=1.4)), ("point", "plafonnier", (-3.25, 9.325, 2.20), None, 60.0, BULB, .03, 8, .5, dict(tag="courant"))]
    if lieu == "salle_eau":
        L += [soft("fenetre", (6.3, 2.3, 1.7), 9, (.52, .70, .95), 3.5), soft("sol", (5.5, 2.8, 1.1), 6, (.55, .72, .90), 3.0), moonbeam("lune_eau", (7.10, 2.06, 2.03), 100, 4.5, 7), ("rect", "ciel_eau", (7.45, 2.06, 2.1), (5, 2.06, 1.5), 20.0, (.45, .60, 1), 0, 5, 0.0, dict(w=.7, h=.6)), ("point", "hublot", (5.95, 3.46, 2.345), None, 50.0, BULB, .05, 6, .5, dict(tag="courant"))]
    if lieu == "facade":
        x, y, z = at("lampadaire_ampoule"); L += [soft("rue", (1.0, -3.0, 2.4), 16, (.42, .60, 1.0), 7.0), soft("jardin", (-4.5, -2.6, 2.4), 14, (.42, .60, 1.0), 6.0), soft("ruelle", (9.0, 4.0, 2.4), 16, (.42, .60, 1.0), 7.0)]; L.append(("spot", "lampadaire", (x, y, z - .12), (x, y, z - 5), 900.0, (1, .70, .36), .05, 14, 2.0, dict(angle=75, tag="courant")))
    if lieu == "dehors":
        L.append(("sun", "lune", MOON_AT, (0, 0, 0), 25.0, (.50, .67, 1), 0, 0, .6, dict(tag="lune_dehors")))      # put out by BP_Couloir.Lune while the player is deep inside
    if lieu == "sous_sol":
        for n in P_:
            if n.startswith(("lampe_", "bougie_")):
                oil(n, 16.0 if n[0] == "l" else 5.0)
        L.append(("point", "braises", (-3.95, 25.35, -10.02), None, 30.0, (1, .30, .06), .10, 8, .5, {}))
        L += [soft("silos", (-2.2, 24.2, -2.9), 30, (.80, .70, .56), 5.0), soft("galerie", (3.1, 26.1, -4.0), 14, (.72, .70, .64), 4.0), soft("galerie_fond", (5.2, 29.3, -4.9), 14, (.72, .70, .64), 4.0), soft("ossuaire", (3.2, 33.6, -4.7), 14, (.90, .72, .50), 3.5),
              soft("caverne", (-1.8, 27.0, -7.8), 42, (.50, .62, .70), 7.0), soft("nid", (-3.2, 24.8, -8.4), 16, (1.0, .52, .26), 4.0)]
    if lieu == "moulin":
        oil("bougies_settut", 5.0); L.append(("sun", "lune_moulin", (3.16, -.79, 2.80), (0, 0, 0), 25.0, (.50, .67, 1), 0, 0, .6, {}))   # the hole of the roof puts it on the millstone (checked with rays)
        L += [moonbeam("rayon_meule", (7.30, 1.98, 3.60), 100, 4.5, 6, (-3.16, .79, -2.80)), ("point", "cendres", (8.98, 5.18, .20), None, 6.0, (1, .30, .07), .10, 4, .4, {}), soft("presse", (7.3, 2.3, 1.9), 24, (.55, .66, .95), 4.5), soft("lune", (4.0, 2.9, 2.3), 34, (.50, .66, 1.0), 5.5), soft("bougies", (1.4, 4.7, 1.2), 20, (1.0, .62, .34), 3.5)]
    if lieu == "source":                                    # the lamps are the puzzle's (build_mecanismes)
        L += [("sun", "lune_source", (-2.05, -3.60, 2.50), (0, 0, 0), 25.0, (.50, .67, 1), 0, 0, .6, {}), soft("voute", (0, 2.2, 1.7), 26, (.45, .66, .85), 6.0)]
    if lieu == "foret":                                     # the moon comes over the shoulder of who faces the three doors; the braziers and the oil lamps are the only warm things of the wood
        for n in ("lampe_porte_1", "lampe_porte_2", "lampe_porte_3"):
            oil(n, 6.0)
        oil("lampe_table", 14.0); x, y, z = mid("foyer_grotte_braises"); L.append(("point", "braises", (x, y, z + .22), None, 17.0, (1, .40, .13), .12, 7, .5, {}))
        L += [("sun", "lune_foret", (.46, -.62, .63), (0, 0, 0), 18.0, (.50, .67, 1), 0, 0, .5, {}), soft("portes", (0, -3.2, 2.3), 10, (.46, .62, 1.0), 6.0), soft("ronde", (-.5, 11.2, 1.1), 10, (1.0, .60, .32), 4.0), soft("passage", (1.6, 4.5, .9), 3, (.60, .62, .70), 4.0)]
    if lieu == "ecole":                                     # the moon stands high over the yard, through the missing sheet onto the hopscotch; the classroom only gets the sky
        L += [("sun", "lune_ecole", (.25, -.35, .90), (0, 0, 0), 16.0, (.50, .67, 1), 0, 0, .6, {}), ("rect", "ciel_ravin", (4.3, 5.95, 2.0), (4.3, 2.0, .8), 40.0, (.45, .60, 1), 0, 9, 0.0, dict(w=6.6, h=1.4)), ("rect", "ciel_preau", (5.0, .28, 2.0), (4.8, 3.0, .7), 22.0, (.45, .60, 1), 0, 7, 0.0, dict(w=3.6, h=1.2)),
              soft("classe", (4.3, 3.1, 2.2), 11, (.50, .64, 1.0), 6.0), soft("preau", (4.3, -2.6, 1.3), 4, (.46, .62, 1.0), 7.0), soft("reserve", (-1.0, 5.0, 1.6), 2, (.50, .62, .95), 2.5)]
    for i, l in enumerate(L):
        if l[1] == "rayon_meule":                           # shown by BP_Couloir.Lune to who stands in the mill: from outside it hangs over the roof
            L[i] = l[:-1] + (dict(l[-1], tag="rayon_dedans"),)
    return L


LIT = {"tele", "lampe_petrole"}                                              # tags already on when the level opens
GLOWS = {"television": {"ecran": "ecran_allume"}, "metier_tissage": {"laine_filee": "fil_chaine"}, "ciel_nuit": {"ciel_nuit": "ciel_vif"}, "fond_montagnes": {"fond_montagnes": "montagnes_vives"}}           # part -> slot -> instance of /Game/Maison/Feu, when it starts lit
UNLIT = {"lampe_huile_2", "poterie_tombe_2", "poterie_tombe_6", "lampe_moulin", "offrande_bougies"} | {"place_lampe_%d" % i for i in range(1, 10)}            # wicks without a flame at the start
# the mill and the spring stand far from the house: they bring their own horizon (part of dehors, turn in degrees), so that the moon is where its light comes from
SKY = dict(moulin=dict(ciel_nuit=0, lune=0, fond_montagnes=0), source=dict(ciel_nuit=-104, lune=-104, fond_montagnes=40), ecole=dict(ciel_nuit=70, fond_montagnes=150))      # the moon of the school is too high to be seen
BLAZES = dict(axxam=[(1.21, 14.70, -.17, 0), (1.12, 14.62, -.17, 1), (1.31, 14.66, -.17, 2), (1.22, 14.57, -.16, 3), (1.16, 14.80, -.16, 3)], sous_sol=[(-3.95, 25.35, -10.12, 1)], foret=[(1.02, 11.10, -.30, 1)])
CAMERAS = dict(salon=[("tele", (-4.95, 3.70, 1.58), (-1.75, 6.05, .80)), ("salon", (-1.85, 3.75, 1.60), (-4.75, 6.95, .65)), ("buffet", (-2.05, 6.55, 1.50), (-3.45, 3.10, 1.05)), ("entree", (.25, 4.05, 1.60), (-3.6, 5.75, .70))],
               axxam=[("axxam", (-1.05, 12.15, 1.55), (.75, 17.40, .75)), ("metier", (.45, 13.75, 1.45), (-.10, 17.30, .95)), ("foyer", (-.75, 13.55, 1.30), (1.75, 15.35, .15)), ("etable", (1.05, 17.0, 1.50), (-3.20, 13.9, .85))],
               cuisine=[("cuisine", (1.75, .45, 1.60), (3.95, 3.35, .95)), ("buffet", (3.55, 2.95, 1.55), (2.45, .15, 1.10)), ("porte", (3.9, .9, 1.55), (1.4, 2.6, 1.0))],
               cour=[("puits", (5.5, 6.35, 1.45), (2.7, 9.0, 1.05)), ("four", (3.9, 8.0, 1.45), (6.7, 7.0, .45)), ("maison", (6.5, 10.3, 1.45), (3.0, 4.6, 1.30))],
               chambre=[("lit", (-1.65, 9.75, 1.60), (-4.9, 8.75, .80)), ("armoire", (-1.75, 8.55, 1.55), (-4.35, 10.6, 1.05)), ("commode", (-3.7, 10.0, 1.50), (-2.4, 7.9, .80))],
               salle_eau=[("bain", (5.15, 3.35, 1.60), (6.2, 1.75, .70)), ("lavabo", (5.0, 2.55, 1.55), (6.95, 3.05, 1.10))],
               facade=[("porte", (1.4, -3.0, 1.15), (.0, -.2, .95)), ("rue", (-4.9, -4.4, 1.25), (3.2, -.8, 1.0)), ("vallee", (-1.0, -1.6, 1.25), (4.0, -30, 4.0)), ("treille", (5.5, -4.6, 1.2), (-2.5, -.6, 1.3))],
               moulin=[("meule", (1.55, 1.0, 1.55), (5.2, 3.6, .85)), ("pressoir", (5.9, 1.2, 1.55), (8.6, 3.2, 1.1)), ("settut", (2.9, 3.3, 1.5), (.3, 5.2, .5)), ("aire", (-.9, -6.3, 1.5), (4.2, -.6, 1.2))],
               source=[("arrivee", (-1.3, -4.4, 1.6), (.4, .4, 1.3)), ("oeil", (-1.4, 1.0, 1.55), (.6, 3.8, .9)), ("lavoir", (.4, -1.6, 1.55), (-2.6, -4.3, .4)), ("abreuvoir", (0, -4.2, 1.5), (3.8, -6.5, .2))],
               sous_sol=[("silos", (-.75, 23.2, -2.85), (-3.6, 25.0, -3.95)), ("galerie", (1.2, 24.9, -3.55), (4.0, 27.2, -4.55)), ("ossuaire", (3.1, 32.25, -5.25), (3.25, 35.2, -5.75)), ("garde_manger", (-.6, 23.3, -8.70), (-3.6, 26.2, -9.3)), ("nid", (-3.9, 23.6, -8.7), (-1.0, 28.6, -9.6))],
               foret=[("entree", (-6.6, -62.5, -3.95), (-5.2, -54, -4.7)), ("ruisseau", (2.6, -47.3, -3.35), (4.2, -37, -4.1)), ("tronc", (4.4, -39.0, -2.75), (4.3, -32.5, -3.1)), ("chene", (-3.7, -24.0, -.25), (.4, -20.6, -.75)), ("clairiere", (-.5, -9.9, 1.6), (.3, 0, 1.15)), ("grotte", (1.0, 9.3, .95), (-1.7, 12.1, .45))],
               ecole=[("cour", (6.2, -12.2, 1.25), (3.6, 0, 1.5)), ("preau", (8.1, -2.2, 1.40), (1.0, -1.0, .7)), ("classe", (7.4, 1.95, 1.60), (.4, 3.6, 1.15)), ("fond", (1.95, 4.1, 1.72), (8.2, 2.6, .80))])
# the ground goes on beyond what the player may see: unseen walls. Forest: 6 m from the path of pipeline/objets_foret.py, 2 m round the clearing. {place: [(closed line, bottom, top)]}
BORNES = dict(foret=[([(-8.0, -71.9), (-10.7, -70.7), (-12.5, -68.3), (-13.6, -63.6), (-13.3, -58.8), (-12.3, -55.4), (-10.6, -51.9), (-2.6, -40.8), (-1.7, -38.5), (-1.3, -36.3), (-2.3, -33.4), (-7.9, -27.6), (-10.0, -23.4), (-10.4, -20.4), (-10.1, -17.1), (-9.1, -13.8), (-7.3, -10.3), (-9.1, -7.6), (-9.4, -4.6), (-8.2, -1.6), (-5.8, .7)], -8, 12),
                      ([(7.0, -.2), (8.5, -2.0), (9.3, -4.1), (9.4, -6.2), (8.8, -8.2), (7.6, -10.0), (5.7, -11.6), (2.2, -17.9), (1.9, -20.2), (6.4, -25.0), (9.0, -29.0), (10.5, -33.7), (10.5, -38.8), (9.5, -43.0), (7.7, -46.9), (.4, -57.0), (-1.1, -59.7), (-1.6, -62.2), (-1.0, -66.4), (-1.7, -68.9), (-2.9, -70.4), (-4.4, -71.4), (-6.2, -71.9), (-8.0, -71.9)], -8, 12),
                      ([(8.4, -31.2), (10.6, -31.2)], -8, 4), ([(-3.4, -34.6), (-1.2, -34.6)], -8, 4)],      # both ends of the fallen oak: one crawls under it, nobody walks round
              ecole=[([(1.0, -14.1), (1.0, -18.5), (9.0, -18.5), (9.0, -14.1)], -2, 5)],
              moulin=[([(3 + 38 * math.cos(math.pi * k / 10), -4 + 38 * math.sin(math.pi * k / 10)) for k in range(21)], -25, 25)])
RAMPES = dict(foret=[([(1.72, -45.51, -4.700), (1.93, -45.00, -4.635), (2.31, -44.07, -4.590), (2.69, -43.15, -4.503), (3.19, -41.94, -4.495), (3.98, -40.00, -4.350), (4.36, -39.08, -4.360), (4.57, -38.57, -4.420)], 1.1)])      # what one walks on where the model is too rough for the feet: (line on top, width). Loose things fall through
# rock where the model leaves a hole: (y from, y to, up to z, material, profile of the vault it goes round), metres. Between the wall of the cave and the passage behind its door, one saw the sky
MASQUES = dict(foret=[(.42, .54, 2.6, "roche_caverne", [(1.0, 0), (1.35, 0), (1.42, 1.35), (1.5, 1.68), (1.58, 1.81), (1.66, 1.9), (1.74, 1.94), (1.82, 1.99), (1.9, 2.03), (2.14, 2.04), (2.22, 2.02), (2.3, 1.97), (2.38, 1.91), (2.46, 1.82), (2.54, 1.73), (2.62, 1.63), (2.7, 1.37), (2.75, 0), (3.1, 0)])])
# boxes that nobody sees and that only cast a shadow: the moon came through the joints of the cave. Open towards the door, or the player's lamp would stop there
OMBRES = dict(foret=[((-3.3, .7, 2.15), (4.1, 14.2, 2.35)), ((-3.3, .7, -1), (-3.1, 14.2, 2.2)), ((3.9, .7, -1), (4.1, 14.2, 2.2)), ((-3.3, 14, -1), (4.1, 14.2, 2.2))])
ENTROUVERTS = dict(barriere_foret=40)                                        # degrees: somebody went through before him
CEDENT = {"passerelle_planche"}                                               # falls as he walks by
TRONCS = dict(zeen_a=1.05, zeen_b=.45, zeen_c=.17, zeen_mort=.46)            # metres at chest height, scale 1
VUE = dict(fougere=26, houx=45, lentisque=70)                                # metres: small things in the mist are not drawn further


def wicks(P_, n):
    x, y, z = P_[n]["pos"]; return [((x + w[0]) / 100, -(y + w[1]) / 100, (z + w[2]) / 100) for w in P_[n]["geo"]["meches"]]


# ------------------------------------------------------------------ levels
def opened(path):
    """Opens the level, or creates it, and empties it."""
    les, act = OF(unreal.LevelEditorSubsystem), OF(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist(path):
        les.load_level(path); w = OF(unreal.UnrealEditorSubsystem).get_editor_world(); U = unreal.EditorLevelUtils
        for l in [l for l in U.get_levels(w) if l and l.get_outer() != w]:                # adding a place twice opens a dialog that freezes the editor: the old places leave first
            U.remove_level_from_world(l)
        act.destroy_actors([a for a in act.get_all_level_actors() if not isinstance(a, unreal.WorldSettings) and type(a) is not unreal.Brush])
    else:
        les.new_level(path)
    return les, act


def spawner(act):
    def spawn(cls, name, loc, rot=None, folder="", tags=(), **k):
        a = act.spawn_actor_from_class(cls, loc, rot or R()); a.set_actor_label(name); a.set_folder_path(folder); a.set_editor_property("tags", [unreal.Name(str(t)) for t in tags if t])
        for x, y in k.items():
            a.set_editor_property(x, y)
        return a
    return spawn


def put(c, **k):
    for x, y in k.items():
        c.set_editor_property(x, y)


# the mist of each place: density, how far the lit part of it reaches (cm), its strength there, light it holds by itself. The corridor's fog is the only one: BP_Couloir.Lune gives it these values when the player gets there
BRUMES = dict(maison=(.015, 2200.0, 20.0, (0, 0, 0), 30000.0), foret=(.37, 6000.0, 1.0, (.145, .215, .30), 0.0), ecole=(.05, 4000.0, 3.0, (.12, .17, .23), 30000.0), grotte=(.03, 2200.0, 4.0, (0, 0, 0), 30000.0))      # grotte: from the middle of the low passage, where one no longer sees out



def glow(b):
    """Within the reach of the volumetric fog, Unreal forgets the colour of the fog: it has to shine by itself, as much as it swallows (half its density, per centimetre)."""
    return tuple(round(5 * b[0] * b[2] * c, 5) for c in b[3])


def picture(spawn, where):
    """Fog and picture settings (values of build_couloir.level). There must be one of each in the game: the corridor brings them and is always loaded, so neither the places nor Maison have any (see one_picture).
    Only used to look at a place alone, or for a house without the corridor. The fog is thin but multiplied near the eye: same shafts of light indoors, and the mountains stay visible."""
    fog = spawn(unreal.ExponentialHeightFog, "brouillard", ue(*where), folder="Image").component
    put(fog, fog_density=.015, fog_height_falloff=.001, fog_max_opacity=1.0, fog_cutoff_distance=30000.0, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.45, volumetric_fog_extinction_scale=20.0, volumetric_fog_distance=2200.0,
        volumetric_fog_albedo=unreal.Color(r=204, g=209, b=219, a=255), fog_inscattering_luminance=unreal.LinearColor(0, 0, 0, 1))
    b = BRUMES.get(OF(unreal.UnrealEditorSubsystem).get_editor_world().get_name().lower())
    if b:
        put(fog, fog_density=b[0], volumetric_fog_distance=b[1], volumetric_fog_extinction_scale=b[2], fog_inscattering_luminance=unreal.LinearColor(*b[3], 1), volumetric_fog_emissive=unreal.LinearColor(*glow(b), 1), fog_cutoff_distance=b[4])
    pp = spawn(unreal.PostProcessVolume, "image", ue(*where), folder="Image", unbound=True); s = pp.get_editor_property("settings")
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=EXPOSURE, bloom_intensity=.6, vignette_intensity=.55, scene_fringe_intensity=.25, film_grain_intensity=.2, color_saturation=unreal.Vector4(.86, .86, .86, 1),
                     film_toe=.50, film_slope=.86, local_exposure_shadow_contrast_scale=.80, local_exposure_highlight_contrast_scale=.75, indirect_lighting_intensity=1.0, lumen_diffuse_color_boost=1.5, lumen_scene_lighting_quality=1.0, lumen_scene_detail=2.0, lumen_final_gather_quality=1.5, lumen_reflection_quality=1.0).items():
        s.set_editor_property("override_" + k, True); s.set_editor_property(k, v)
    pp.set_editor_property("settings", s); return [a for a in OF(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, (unreal.ExponentialHeightFog, unreal.PostProcessVolume))]


def one_picture():
    """Exactly one fog and one unbound picture setting among the loaded levels, or it stops."""
    A = OF(unreal.EditorActorSubsystem).get_all_level_actors(); f, p = [a for a in A if isinstance(a, unreal.ExponentialHeightFog)], [a for a in A if isinstance(a, unreal.PostProcessVolume) and a.get_editor_property("unbound")]
    assert len(f) == 1 and len(p) == 1, "fogs: %s, pictures: %s" % ([a.get_path_name() for a in f], [a.get_path_name() for a in p]); return [f[0].get_outermost().get_name(), p[0].get_outermost().get_name()]


def light(spawn, kind, name, pos, target, cd, color, radius, reach, fog, x):
    cls = dict(point=unreal.PointLight, spot=unreal.SpotLight, rect=unreal.RectLight, sun=unreal.DirectionalLight)[kind]; p = ue(*pos)
    a = spawn(cls, name, p, unreal.MathLibrary.find_look_at_rotation(p, ue(*target)) if target else None, "Lumieres", ["lumiere", x.get("tag")]); c = a.light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE); put(c, intensity=cd, volumetric_scattering_intensity=fog, cast_volumetric_shadow=fog > 1, cast_shadows=x.get("ombre", True)); c.set_light_color(unreal.LinearColor(*color, 1))
    if kind != "sun":
        put(c, intensity_units=unreal.LightUnits.CANDELAS, attenuation_radius=reach * 100); c.set_editor_property("intensity", cd)
    if kind in ("point", "spot"):
        put(c, source_radius=radius * 100)
    if kind == "spot":
        put(c, outer_cone_angle=x["angle"], inner_cone_angle=x["angle"] * .7)
    if kind == "rect":
        put(c, source_width=x["w"] * 100, source_height=x["h"] * 100)
    if x.get("doux"):
        put(c, specular_scale=0.0, affect_translucent_lighting=False, indirect_lighting_intensity=0.0)
    if x.get("tag") and x["tag"] not in LIT and x["tag"] not in ("lune_dehors", "rayon_dedans"):
        c.set_visibility(False)                             # off until the game switches it on
    return a


def flame(spawn, name, pos, kind, tag):
    a = spawn(unreal.StaticMeshActor, name, ue(*pos), folder="Lumieres/Flammes", tags=["flamme", "flamme:" + tag]); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane")); c.set_material(0, unreal.load_asset("%s/Feu/MI_%s" % (HOME, kind))); a.set_actor_scale3d(V(.1, .1, .1) if "bougie" in kind else V(.4, .4, .4))
    put(c, cast_shadow=False, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False, bounds_scale=3.0); c.set_collision_profile_name("NoCollision"); return a


def arbres(lieu, spawn):
    """The trees in the round (docs/LIEUX.md): a few models, repeated. Unreal groups identical meshes by itself. In the forest, the trunks one can touch are solid."""
    from axes import ue as cm, quat
    J = json.load(open(os.path.join(ROOT, "game/assets/models/arbres/poses.json"), encoding="utf8"))["lieux"].get(lieu, []); P_ = parts("arbres"); root = folder("arbres") + "/Mesh/"; lack = set()
    lines = [q for l, _, _ in BORNES.get(lieu, ()) for q in l]
    for i, p in enumerate(J):
        m = p["modele"]; at = V(*cm(p["origine"])); turn = unreal.Quat(*quat(*p["rotation"])).rotator()
        for n in (m, m + "_feuilles") if p["detail"] == "plein" else (m + "_leger",):
            if n not in P_:                                 # bushes have no leaves apart
                continue
            if not EAL.does_asset_exist(root + n):
                lack.add("arbres/" + n); continue
            o = spawn(unreal.StaticMeshActor, "arbre_%03d_%s" % (i, n), at, turn, "Arbres", [lieu, "arbre"]); o.set_actor_scale3d(V(*[p["echelle"]] * 3)); c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset(root + n)); c.set_collision_profile_name("NoCollision")
            wood = not n.endswith(("_feuilles", "_leger")) and m.split("_")[0] not in VUE and "loin" not in m
            put(c, affect_dynamic_indirect_lighting=wood, affect_distance_field_lighting=wood, cast_shadow="loin" not in m and not m.startswith("fougere"), cast_shadow_as_two_sided=n.endswith("_feuilles"), ld_max_draw_distance=100.0 * VUE.get(m.split("_")[0], 0))
        r = TRONCS.get(m)
        if r and lieu == "foret" and min(math.dist(p["origine"][:2], q) for q in lines) < 9:
            c = spawn(unreal.StaticMeshActor, "tronc_%03d" % i, at + V(0, 0, 150), turn, "Bornes", [lieu, "borne"]); c.set_actor_scale3d(V(2 * r * p["echelle"], 2 * r * p["echelle"], 4)); c = c.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cylinder")); c.set_collision_profile_name("BlockAll"); c.set_visibility(False)
    return sorted(lack)


def bornes(lieu, spawn):
    """The unseen walls of BORNES: they stop the player, not the hand nor the light."""
    for k, (line, lo, hi) in enumerate(BORNES.get(lieu, ())):
        for i, (a, b) in enumerate(zip(line, line[1:])):
            n = math.dist(a, b); o = spawn(unreal.StaticMeshActor, "borne_%d_%02d" % (k, i), ue((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (lo + hi) / 2), R(yaw=-math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), "Bornes", [lieu, "borne"]); o.set_actor_scale3d(V(n + .2, .2, hi - lo))
            c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube")); c.set_collision_profile_name("InvisibleWall"); c.set_visibility(False)
    for k, (line, wide) in enumerate(RAMPES.get(lieu, ())):
        for i, (a, b) in enumerate(zip(line, line[1:])):
            o = spawn(unreal.StaticMeshActor, "rampe_%d_%02d" % (k, i), ue(*[(q + r) / 2 for q, r in zip(a, b)]) - V(0, 0, 5), unreal.MathLibrary.find_look_at_rotation(ue(*a), ue(*b)), "Bornes", [lieu, "borne"]); o.set_actor_scale3d(V(math.dist(a, b) + .02, wide, .1))
            c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube")); c.set_collision_profile_name("InvisibleWall"); c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PHYSICS_BODY, unreal.CollisionResponseType.ECR_IGNORE); c.set_visibility(False)


def masques(lieu, spawn):
    """Columns side by side, each standing on the vault; and the boxes of OMBRES."""
    for i, (a, b) in enumerate(OMBRES.get(lieu, ())):
        o = spawn(unreal.StaticMeshActor, "ombre_%02d" % i, ue(*[(q + r) / 2 for q, r in zip(a, b)]), R(), "Bornes", [lieu]); o.set_actor_scale3d(V(*[r - q for q, r in zip(a, b)]))
        c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube")); c.set_collision_profile_name("NoCollision"); c.set_visibility(False); c.set_editor_property("cast_hidden_shadow", True)
    for k, (y0, y1, top, mat, line) in enumerate(MASQUES.get(lieu, ())):
        cols = []
        for (a, za), (b, zb) in zip(line, line[1:]):
            n = 1 if za == zb else max(1, round((b - a) / .04)); cols += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, za + (zb - za) * (i + .5) / n) for i in range(n)]
        for i, (a, b, z) in enumerate(cols):
            o = spawn(unreal.StaticMeshActor, "masque_%d_%02d" % (k, i), ue((a + b) / 2, (y0 + y1) / 2, (z + top) / 2), R(), "Bornes", [lieu]); o.set_actor_scale3d(V(b - a + .002, y1 - y0, top - z))
            c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube")); c.set_material(0, unreal.load_asset("/Game/Commun/Matieres/MI_" + mat)); c.set_collision_profile_name("NoCollision")


# what one hears without touching anything: (name, wave, where, loudness, range in metres, 0: everywhere)
SONS = dict(foret=[("vent_chenes", "vent_chenes_boucle", (0, -30, 4), .8, 0), ("ruisseau", "ruisseau_boucle", (3.4, -42.4, -4.8), .8, 25), ("bracelets_vent", "bracelets_vent_boucle", (0, -.9, 2.4), .7, 20), ("feu_grotte", "feu_boucle", (1.02, 11.1, -.1), .5, 8)],
            ecole=[("drisse", "drisse_boucle", (10.6, -6.4, 3.0), .55, 40)])


def sons(lieu, spawn):
    if not SONS.get(lieu) or not EAL.does_asset_exist("/Game/Joueur"):
        return
    import build_joueur as bj; bj.import_sounds({w: w for _, w, _, _, _ in SONS[lieu]})
    for n, w, at, vol, far in SONS[lieu]:
        c = spawn(unreal.AmbientSound, n, ue(*at), folder="Sons", tags=[lieu]).audio_component; c.set_sound(unreal.load_asset(bj.snd(w))); put(c, volume_multiplier=vol)
        put(c, **(dict(override_attenuation=True, attenuation_overrides=bj.attenuation(far * 10, far * 90)) if far else dict(allow_spatialization=False)))


def level(lieu):
    """Rebuilds the level of a place. If anything fails nothing is saved, and the old level comes back from the disk."""
    try:
        return build(lieu)
    except Exception:
        D = data(); root = folder(lieu, D); OF(unreal.LevelEditorSubsystem).load_level("%s/%s" % (root, root.split("/")[-1])); raise


def build(lieu):
    D = data(); P_ = parts(lieu, D); root = folder(lieu, D); path = "%s/%s" % (root, root.split("/")[-1]); les, act = opened(path); spawn = spawner(act); lack = []; glow = {}; taken = set(enigmes.pris(lieu))      # what goes into the player's bag: moved by BP_Etape, not by physics
    game = {g: unreal.load_asset("%s/%s" % (JEU, b)).generated_class() for g, b in (("ouvrant", "BP_Ouvrant"), ("libre", "BP_Libre")) if EAL.does_asset_exist("%s/%s" % (JEU, b))}
    for n, p in P_.items():
        a = "%s/Mesh/%s" % (root, n)
        if not EAL.does_asset_exist(a):
            lack.append(n); continue
        g = p["genre"]; swap = g == "rechange"; tags = [lieu, p["objet"], g, "piece:" + n] + (["remplace:" + p["remplace"]] if p.get("remplace") else [])
        bp = game.get(g) if n not in taken else None
        o = spawn(bp or unreal.StaticMeshActor, n, V(*p["pos"]), unreal.Quat(*p["quat"]).rotator(), dict(fixe="Decor", ouvrant="Ouvrants", libre="Objets", rechange="Rechange")[g] + "/" + p["objet"], tags); c = o.get_component_by_class(unreal.StaticMeshComponent)
        for i, k in enumerate(names_of(unreal.load_asset(a)) if n in GLOWS else ()):
            if k in GLOWS[n]:
                glow[c] = (i, "%s/Feu/MI_%s" % (HOME, GLOWS[n][k])); o.set_editor_property("tags", list(o.tags) + [unreal.Name(n)])
        if g in ("ouvrant", "libre") or n in taken:
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(unreal.load_asset(a))
        if c in glow:
            c.set_material(glow[c][0], unreal.load_asset(glow[c][1]))
        if bp:                                              # built by build_physique.py
            for x, y in (dict(Axe=V(*p["axe"]), Course=p["course"], Glisse=p["glisse"]) if g == "ouvrant" else dict(Suspendu=p["suspendu"])).items():
                o.set_editor_property(x, y)
            if n in ENTROUVERTS:                            # it rests ajar: the hinge is the origin
                ajar = math.copysign(ENTROUVERTS[n], p["course"]); o.set_actor_rotation(unreal.MathLibrary.compose_rotators(o.get_actor_rotation(), unreal.MathLibrary.rotator_from_axis_and_angle(V(*p["axe"]), ajar)), False); o.set_editor_property("Course", p["course"] - ajar)
            if n in CEDENT:
                o.set_editor_property("Cede", True)
            o.set_editor_property("Masse", p["masse"] or .1); o.set_editor_property("Son", p["son"])
        shade = not set(p["geo"]["mats"]) <= set(p["sans_ombre"]) and not p["decor"]
        put(c, cast_shadow=shade, cast_shadow_as_two_sided=shade and p["deux_faces"], affect_dynamic_indirect_lighting=shade, affect_distance_field_lighting=shade)
        if not bp:
            c.set_collision_profile_name("NoCollision" if swap or n in taken or p["collision"] == "aucune" else "BlockAll")
        if swap:
            c.set_visibility(False)
    for l in lamps(lieu, P_):
        light(spawn, *l)
    k = 0
    for n in P_:
        for w in [] if n in UNLIT else wicks(P_, n):
            flame(spawn, "flamme_%s_%d" % (n, k), w, "bougie_%d" % (k % 4), n); k += 1
    for i, (x, y, z, v) in enumerate(BLAZES.get(lieu, ())):
        flame(spawn, "feu_%d" % i, (x, y, z), "feu_%d" % v, "foyer")
    for n, p, t in CAMERAS.get(lieu, ()):
        c = spawn(unreal.CameraActor, "camera_" + n, ue(*p), unreal.MathLibrary.find_look_at_rotation(ue(*p), ue(*t)), "Cameras").camera_component; put(c, field_of_view=78.0, aspect_ratio=16 / 9)
    for n, turn in SKY.get(lieu, {}).items():
        a = folder("dehors", D) + "/Mesh/" + n
        if EAL.does_asset_exist(a):
            c = spawn(unreal.StaticMeshActor, n, ue(4.5, -6, -1), R(yaw=-turn), "Horizon", [lieu, "horizon"]).static_mesh_component; c.set_static_mesh(unreal.load_asset(a)); c.set_collision_profile_name("NoCollision")
            for i, k in enumerate(names_of(unreal.load_asset(a))):
                if k in GLOWS.get(n, ()):
                    c.set_material(i, unreal.load_asset("%s/Feu/MI_%s" % (HOME, GLOWS[n][k])))
            put(c, cast_shadow=False, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False)
        else:
            lack.append("dehors/" + n)
    lack += arbres(lieu, spawn); bornes(lieu, spawn); masques(lieu, spawn); sons(lieu, spawn)
    if lieu in ("dehors", "foret") or lieu in SKY:
        s = spawn(unreal.SkyLight, "ciel", ue(0, 0, 3), folder="Lumieres").light_component; s.set_mobility(unreal.ComponentMobility.MOVABLE); put(s, sky_distance_threshold=35000.0, intensity=2.0 if lieu == "foret" else 3.0); s.recapture_sky()
    if EAL.does_asset_exist("/Game/Joueur/BP_Etape"):
        import build_enigmes; build_enigmes.place(lieu, spawn)
    if game:                                                # "Prendre le vase" rather than "Prendre" (noms_objets.py)
        import build_physique; build_physique.nommer()
    import lumieres; lumieres.poser(save=False)
    les.save_current_level(); log("level", lieu, len(act.get_all_level_actors()), "actors", "not imported: " + " ".join(lack) if lack else ""); return lack


# where the player stands for a place to be loaded (metres, Blender axes: from, to). None: always there. A shut door is enough warning to load the next room
AREAS = dict(couloir=None, cachettes=None, objets=None, salon=((-7, -1, -1), (1.3, 11.2, 4)), axxam=((-7, 2.6, -6), (4, 20, 6)), cuisine=((-1.2, -1, -1), (8, 11.5, 4)), cour=((-1.2, -8, -1), (18, 15, 8)), chambre=((-7, 5, -1), (1.3, 13, 4)), salle_eau=((1, 0, -1), (9, 11.5, 4)),
             facade=[((-20, -15, -4), (20, 3, 10)), ((1.3, 0, -1), (20, 14.5, 8))], dehors=((-60, -60, -30), (60, 60, 40)), sous_sol=((-8, 15, -13), (8, 38, 1.5)), moulin=((-60, -60, -20), (60, 60, 30)), source=((-60, -60, -20), (60, 60, 30)), foret=((-60, -95, -20), (60, 50, 30)), ecole=((-45, -45, -25), (50, 45, 15)))


def maison(only=None, name="Maison"):
    """only: list of places (all those that have a level by default). The mill, the spring, the forest and the school have their own frame: they stand far away (enigmes.LOIN), the game carries the player there.
    name: another level than Maison, to look at some places together without touching the game."""
    D = data(); les, act = opened(HOME + "/" + name); spawn, X = spawner(act), unreal; world = OF(X.UnrealEditorSubsystem).get_editor_world()
    spawn(X.PlayerStart, "depart", ue(0, .8, .95), R(yaw=-90)); todo_ = []
    if only and "couloir" not in only:
        picture(spawn, (0, 5, 1))
    for l, box in AREAS.items():                            # the persistent level first: a level added to the world becomes the current one
        p = "/Game/Couloir/Couloir" if l == "couloir" else "%s/%s" % (folder(l, D), D["lieux"][l]); v = []
        if (only and l not in only) or not EAL.does_asset_exist(p):
            continue
        for i, one in enumerate(box if isinstance(box, list) else [box] if box else []):      # the street runs along the house and past the gate of the yard: two boxes
            a, b = (enigmes.monde(l, q) for q in one); v.append(spawn(X.LevelStreamingVolume, "zone_" + l + "_2" * i, ue(*[(u + w) / 2 for u, w in zip(a, b)]), folder="Zones")); v[-1].set_actor_scale3d(V(*[(w - u) / 2 for u, w in zip(a, b)]))
        todo_.append((l, p, v))
    for l, p, v in todo_:
        assert not X.GameplayStatics.get_streaming_level(world, p.split("/")[-1]), "already there: " + p
        s = X.EditorLevelUtils.add_level_to_world_with_transform(world, p, X.LevelStreamingDynamic if v else X.LevelStreamingAlwaysLoaded, X.Transform(location=ue(*enigmes.monde(l, (0, 0, 0))))); assert s, "not added: " + p
        if v:
            s.set_editor_property("editor_streaming_volumes", v)
    les.set_current_level_by_name(name)
    # where Teryel may walk: the house and its yard, then the cellar. Built while the game runs (DefaultEngine.ini), because the places come and go
    for n, p, q in (("maison", (-7, -.5, -.6), (18, 20, 3)), ("sous_sol", (-8, 15, -13), (8, 38, 1.5))):
        v = spawn(X.NavMeshBoundsVolume, "chemins_" + n, ue(*[(u + w) / 2 for u, w in zip(p, q)]), folder="Zones"); v.set_actor_scale3d(V(*[(w - u) / 2 for u, w in zip(p, q)]))
    les.save_current_level(); log("maison ok, fog and picture from", *one_picture())


# ------------------------------------------------------------------ pictures
LOOK = dict(mine=[], undo=[], cap=None)


def look(cam, to, fov=78.0, lamp=False, on=(), off=(), hide=(), size=(1280, 720)):
    """Sets a camera (metres, Blender axes) and lets the textures come; shoot() some seconds later. lamp: the player's. on, off: tags to light or put out. hide: folders.
    A scene capture: it renders even when the editor is in the background, which the high resolution screenshot does not."""
    clean(); act = OF(unreal.EditorActorSubsystem); p, t = ue(*cam), ue(*to); r = unreal.MathLibrary.find_look_at_rotation(p, t); fog = False
    unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 1")
    for a in act.get_all_level_actors():
        g = {str(x) for x in a.tags}; v = True if g & set(on) else False if g & set(off) or str(a.get_folder_path()).split("/")[0] in hide else None; fog |= isinstance(a, unreal.ExponentialHeightFog)
        for x in a.get_components_by_class(unreal.SceneComponent) if v is not None else ():
            LOOK["undo"].append((x, x.is_visible())); x.set_visibility(v)
    a = act.spawn_actor_from_class(unreal.SceneCapture2D, p, r); c = LOOK["cap"] = a.capture_component2d; LOOK["mine"] = [a] + ([torch(act, a)] if lamp else []) + ([] if fog else picture(spawner(act), cam))
    LOOK["rt"] = unreal.RenderingLibrary.create_render_target2d(OF(unreal.UnrealEditorSubsystem).get_editor_world(), *size, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    put(c, texture_target=LOOK["rt"], fov_angle=fov, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True)
    q = c.get_editor_property("post_process_settings")      # captures come without Lumen
    for k, v in dict(dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=unreal.ReflectionMethod.LUMEN).items():
        q.set_editor_property("override_" + k, True); q.set_editor_property(k, v)
    put(c, post_process_settings=q, post_process_blend_weight=1.0)
    put(c, show_flag_settings=[unreal.EngineShowFlagsSetting(n, True) for n in ("LocalExposure", "VolumetricFog", "LumenGlobalIllumination", "LumenReflections")])
    for _ in range(4):
        c.capture_scene()


def shoot(name, n=24):
    for _ in range(n):                                      # Lumen and the fog settle over a few passes
        LOOK["cap"].capture_scene()
    os.makedirs(PHOTOS, exist_ok=True); unreal.RenderingLibrary.export_render_target(OF(unreal.UnrealEditorSubsystem).get_editor_world(), LOOK["rt"], PHOTOS, name + ".png")


def clean():
    """Takes the camera and the lamp away. The level must not be saved with them."""
    for x, v in LOOK["undo"]:
        x.set_visibility(v)
    if LOOK["mine"]:
        OF(unreal.EditorActorSubsystem).destroy_actors(LOOK["mine"])
    LOOK.update(mine=[], undo=[], cap=None); unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 0")


def torch(act, c):
    """The player's lamp, held low on the right (as in capture.py)."""
    p, r = c.get_actor_location(), c.get_actor_rotation(); f, s = r.get_forward_vector(), r.get_right_vector(); o = p + s * 20 + V(0, 0, -22)
    a = act.spawn_actor_from_class(unreal.SpotLight, o, unreal.MathLibrary.find_look_at_rotation(o, p + f * 600)); l = a.light_component
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=260.0, inner_cone_angle=5.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True).items():
        l.set_editor_property(k, v)
    l.set_light_color(unreal.LinearColor(1, .79, .51, 1)); return a
