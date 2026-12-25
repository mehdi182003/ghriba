"""Teryel, the ogress, inside Unreal. Two halves in one file:

python unreal/scripts/build_teryel.py            outside the editor: splits teryel_v3.glb (mesh, bracelets, one file per movement), converts the textures, finds when feet and hands touch the ground -> build/unreal/teryel/
build_teryel.run(["import_", ...])               inside the editor. steps: import_, matieres, cheveux, sons, blueprint, essai (default: all). Needs the editor in English (-culture=en)

Can be run again at any time: a file that has not changed is not imported twice, assets are updated in place.
"""
import hashlib, json, math, os, struct, sys
try:
    import unreal
except ImportError:
    unreal = None
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
GAME, SRC = os.path.join(ROOT, "game/assets"), os.path.join(ROOT, "build/unreal/teryel")
DIR = "/Game/Teryel"
ANIM, TEX, MAT, SND, MESH, HAIR = (DIR + "/" + d for d in ("Mouvements", "Textures", "Matieres", "Sons", "Mesh", "Cheveux"))
SK, BRACELETS = MESH + "/SK_Teryel", MESH + "/SK_Teryel_Bracelets"

SKIN = ["teryel_tete", "teryel_main", "teryel_bras", "teryel_jambe"]
SETS = SKIN + ["teryel_bouche", "teryel_ongles", "teryel_parure", "teryel_robe", "teryel_fouta"]
COMMON = ["argent_emaille", "argent_use", "corail"]                          # made by matieres.py


# ------------------------------------------------------------------ outside the editor
def fingerprint(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:16]


class Glb:
    TYPES = {5126: ("f4", 4), 5121: ("u1", 1), 5123: ("u2", 2), 5125: ("u4", 4)}; WIDTH = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)

    def __init__(s, p):
        b = open(p, "rb").read(); n, = struct.unpack("<I", b[12:16]); s.j = json.loads(b[20:20 + n]); m, = struct.unpack("<I", b[20 + n:24 + n]); s.b = b[28 + n:28 + n + m]; s.nodes = s.j["nodes"]
        s.par = {c: i for i, q in enumerate(s.nodes) for c in q.get("children", [])}; s.joints = s.j["skins"][0]["joints"]

    def acc(s, i):
        import numpy as np
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; d, _ = s.TYPES[a["componentType"]]; n = s.WIDTH[a["type"]]
        return np.frombuffer(s.b, "<" + d, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)

    def poses(s, anim, only):
        """World matrices of some bones on every frame, Blender axes, metres."""
        import numpy as np
        T = max(s.j["accessors"][q["input"]]["count"] for q in anim["samplers"]); L, W = {}, {}
        for c in anim["channels"]:
            x = s.acc(anim["samplers"][c["sampler"]]["output"]).astype(float); L.setdefault(c["target"]["node"], {})[c["target"]["path"]] = np.repeat(x[:1], T, 0) if len(x) != T else x

        def world(i):
            if i in W:
                return W[i]
            n, l = s.nodes[i], L.get(i, {}); r = l.get("rotation", np.tile(n.get("rotation", [0, 0, 0, 1]), (T, 1))); x, y, z, w = (r / np.linalg.norm(r, axis=1, keepdims=True)).T; M = np.zeros((T, 4, 4)); M[:, 3, 3] = 1
            M[:, :3, :3] = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
            M[:, :3, :3] *= np.array(n.get("scale", [1, 1, 1])); M[:, :3, 3] = l.get("translation", np.tile(n.get("translation", [0, 0, 0]), (T, 1))); W[i] = world(s.par[i]) @ M if i in s.par else M; return W[i]
        return {s.nodes[i]["name"]: AXES() @ world(i) for i in s.joints if s.nodes[i]["name"] in only}


def AXES():
    import numpy as np
    B = np.eye(4); B[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]; return B       # glTF -> Blender


def write_glb(path, J, blobs):
    """blobs: bytes of each bufferView, in order."""
    out = bytearray(); views = []
    for b in blobs:
        out += b"\0" * (-len(out) % 4); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b))); out += b
    out += b"\0" * (-len(out) % 4); J = dict(J, bufferViews=views, buffers=[dict(byteLength=len(out))]); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    data = struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(out), 0x004E4942) + bytes(out)
    if not os.path.exists(path) or open(path, "rb").read() != data:
        open(path, "wb").write(data); return True


def subset(g, prims, anim):
    """glTF with only these primitives and this movement."""
    acc, blobs, new = [], [], {}
    def take(i):
        if i not in new:
            a = dict(g.j["accessors"][i]); v = g.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0); new[i] = len(acc); a["bufferView"] = len(blobs); blobs.append(g.b[o:o + v["byteLength"]]); acc.append(a)
        return new[i]
    mats = sorted({p["material"] for p in prims}); sk = g.j["skins"][0]
    J = dict(asset=g.j["asset"], scene=0, scenes=g.j["scenes"], nodes=g.nodes, materials=[g.j["materials"][m] for m in mats], skins=[dict(sk, inverseBindMatrices=take(sk["inverseBindMatrices"]))],
             meshes=[dict(name=g.j["meshes"][0]["name"], primitives=[dict(attributes={k: take(i) for k, i in p["attributes"].items()}, indices=take(p["indices"]), material=mats.index(p["material"])) for p in prims])], accessors=acc)
    if anim:
        J["animations"] = [dict(name=anim["name"], channels=anim["channels"], samplers=[dict(q, input=take(q["input"]), output=take(q["output"])) for q in anim["samplers"]])]
    return J, blobs


def contacts(g, anim):
    """Seconds at which each foot and hand lands, how far the root goes, how far it turns."""
    import numpy as np
    B, inv = AXES(), g.acc(g.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); names = [g.nodes[j]["name"] for j in g.joints]
    W = g.poses(anim, {"root", "head", "footL", "footR", "handL", "handR", "f22L", "f22R"}); rest = {n: B @ np.linalg.inv(inv[names.index(n)]) for n in W}; out = {}
    height = lambda b, p: (W[b] @ (np.linalg.inv(rest[b]) @ np.array([*p, 1.0])))[:, 2]
    def land(z, up, down):
        ev, high = [], False
        for k, v in enumerate(z):
            if v > up:
                high = True
            elif v < down and high:
                ev.append(round(k / 30, 3)); high = False
        return ev
    for s, x in (("L", 1), ("R", -1)):
        out["foot" + s] = land(np.minimum(height("foot" + s, (x * .115, -.10, 0)), height("foot" + s, (x * .10, .05, 0))), .030, .018)
        out["hand" + s] = land(np.minimum(height("hand" + s, rest["hand" + s][:3, 3] - [0, 0, .10]), height("f22" + s, rest["f22" + s][:3, 3])), .12, .05)
    r, R = W["root"][:, :3, 3], W["root"][:, :3, :3]; t = R[-1] @ R[0].T
    return dict(out, frames=len(r), start=[round(float(v), 4) for v in r[0]], travel=[round(float(v), 4) for v in r[-1] - r[0]], turn=round(float(np.degrees(np.arctan2(t[1, 0], t[0, 0]))), 1), head=[round(float(v), 3) for v in W["head"][0][:3, 3]])


def fill(a):
    """Colour under the cut-out parts taken from the nearest threads, so that the small mips have no black or white edge."""
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    hole = a[..., 3] < 128; i = distance_transform_edt(hole, return_distances=False, return_indices=True); a = a.copy(); a[..., :3] = a[i[0], i[1], :3]; return a


def prepare():
    import numpy as np
    from PIL import Image
    for d in ("tex", "anim"):
        os.makedirs(os.path.join(SRC, d), exist_ok=True)
    g = Glb(os.path.join(GAME, "models/teryel_v3.glb")); prims = g.j["meshes"][0]["primitives"]; names = [q["name"] for q in g.j["materials"]]; new = 0
    new += bool(write_glb(os.path.join(SRC, "SK_Teryel.glb"), *subset(g, prims, None)))
    b = Glb(os.path.join(GAME, "models/teryel_v3_bracelets.glb")); new += bool(write_glb(os.path.join(SRC, "SK_Teryel_Bracelets.glb"), *subset(b, b.j["meshes"][0]["primitives"], None)))
    small = [min(prims, key=lambda p: g.j["accessors"][p["indices"]]["count"])]                        # a movement needs a skinned mesh to be recognised: the lightest part
    for a in g.j["animations"]:
        new += bool(write_glb(os.path.join(SRC, "anim", a["name"] + ".glb"), *subset(g, small, a)))
    info = {a["name"]: contacts(g, a) for a in g.j["animations"]}
    tris = {names[p["material"]]: g.j["accessors"][p["indices"]]["count"] // 3 for p in prims}
    json.dump(dict(bones=[g.nodes[j]["name"] for j in g.joints], triangles=tris, moves=info), open(os.path.join(SRC, "teryel.json"), "w"), indent=0)
    conv = 0
    for n in [s + "_" + k for s in SETS for k in ("albedo", "normal", "orm")] + ["oeil_albedo"]:
        s, o = os.path.join(GAME, "textures", n + ".webp"), os.path.join(SRC, "tex", n + ".png")
        if os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(s):
            continue
        i = Image.open(s); i = Image.fromarray(fill(np.asarray(i))) if i.mode == "RGBA" else i.convert("RGB"); i.save(o, compress_level=3); conv += 1
    print("glb written:", new, "| textures converted:", conv, "|", len(info), "movements,", sum(tris.values()), "triangles")


if unreal is None:
    if __name__ == "__main__":
        prepare()
    sys.exit()


# ------------------------------------------------------------------ inside the editor
EAL, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
ABL, SMES, P = unreal.AnimationLibrary, unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem), unreal.MaterialProperty
TAG = "ghriba"


def info():
    return json.load(open(os.path.join(SRC, "teryel.json")))


def put(o, **k):
    for a, b in k.items():
        o.set_editor_property(a, b)
    return o


def fresh(a, s):
    return a is not None and EAL.get_metadata_tag(a, TAG) == s


def seal(a, s):
    EAL.set_metadata_tag(a, TAG, s); EAL.save_loaded_asset(a, False)


def importer(src, dest, skeleton=None, move=False):
    """One glTF, without materials: the mesh, or only the movement."""
    p = unreal.InterchangeGenericAssetsPipeline(); get = p.get_editor_property
    put(get("material_pipeline"), import_materials=False)
    put(get("common_meshes_properties"), recompute_normals=False, recompute_tangents=True, use_mikk_t_space=True, keep_sections_separate=False)
    put(get("mesh_pipeline"), import_static_meshes=False, import_skeletal_meshes=not move, create_physics_asset=False, build_nanite=False, import_morph_targets=False, import_geometry_caches=False)
    put(get("animation_pipeline"), import_animations=move, import_bone_tracks=True, custom_bone_animation_sample_rate=30)
    s = get("common_skeletal_meshes_and_animations_properties"); put(s, import_only_animations=move)
    if skeleton:
        put(s, skeleton=skeleton)
    r = put(unreal.ImportAssetParameters(), is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(p.get_path_name())])
    unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dest, unreal.InterchangeManager.create_source_data(src), r)


def body():
    """Mesh and bracelets, on one skeleton. Checks that nothing was split or lost."""
    I = info(); out = []
    for path in (SK, BRACELETS):
        n = path.split("/")[-1]; src = os.path.join(SRC, n + ".glb"); f = fingerprint(src); m = unreal.load_asset(path)
        if fresh(m, f) and m.skeleton:
            continue
        importer(src, MESH, unreal.load_asset(SK).skeleton if path != SK else None); m = unreal.load_asset(path); assert isinstance(m, unreal.SkeletalMesh), "not imported: %s, folder has %s" % (path, EAL.list_assets(MESH))
        assert m.skeleton, "no skeleton: " + path
        EAL.save_loaded_asset(m.skeleton, False); seal(m, f); out.append(n)
    return out


def moves(names=None):
    """The movements that changed, root motion where the root travels or turns."""
    I = info()["moves"]; sk = unreal.load_asset(SK).skeleton; out = []; assert sk, "no skeleton: run body() first"
    for n, d in I.items():
        if names is not None and n not in names:
            continue
        src = os.path.join(SRC, "anim", n + ".glb"); f = fingerprint(src); path = ANIM + "/" + n; a = unreal.load_asset(path) if EAL.does_asset_exist(path) else None
        if fresh(a, f) and a.get_editor_property("skeleton") == sk:
            continue
        importer(src, ANIM, sk, True); a = unreal.load_asset(path); assert isinstance(a, unreal.AnimSequence), "not imported: %s, folder has %s" % (path, EAL.list_assets(ANIM))
        assert a.get_editor_property("skeleton") == sk, "%s has lost its skeleton and a new import keeps it that way: remove the file with the editor closed" % n
        moving = abs(d["travel"][1]) > .02 or abs(d["turn"]) > 5
        ABL.set_root_motion_enabled(a, moving); ABL.set_root_motion_lock_type(a, unreal.RootMotionRootLock.REF_POSE)
        seal(a, f); out.append(n)
    return out


def check():
    """What Unreal holds against the source files: length, travel and turn of the root, place of the head on the first and last frame."""
    I, bad = info(), []; chain = ["root", "hips", "spine", "chest", "neck", "head"]
    def head(a, t):
        T = None
        for b in chain:
            q = ABL.get_bone_pose_for_time(a, b, t, False); T = q if T is None else unreal.MathLibrary.compose_transforms(q, T)
        return T.translation
    for n, d in I["moves"].items():
        a = unreal.load_asset(ANIM + "/" + n)
        if not a or not a.get_editor_property("skeleton"):       # reading a movement without skeleton brings the whole editor down
            bad.append((n, "no skeleton" if a else "absent")); continue
        L = a.get_play_length(); e = ABL.extract_root_track_transform(a, L); s = ABL.extract_root_track_transform(a, 0.0); go = e.translation - s.translation; turn = unreal.MathLibrary.normalized_delta_rotator(e.rotation.rotator(), s.rotation.rotator()).yaw; h = head(a, 0.0)
        for what, got, want, tol in (("length", L, (d["frames"] - 1) / 30, .002), ("x", go.x, d["travel"][0] * 100, .2), ("y", go.y, -d["travel"][1] * 100, .2), ("turn", abs(turn), abs(d["turn"]), .5), ("head x", h.x, d["head"][0] * 100, .5), ("head y", h.y, -d["head"][1] * 100, .5), ("head z", h.z, d["head"][2] * 100, .5)):
            if abs(got - want) > tol:
                bad.append((n, what, round(got, 2), round(want, 2)))
    return bad


# ------------------------------------------------------------------ textures and materials
def tex(n):
    return unreal.load_asset(TEX + "/T_" + n) if n.startswith(("teryel", "oeil")) else unreal.load_asset("/Game/Commun/Textures/T_" + n)


def textures():
    C = unreal.TextureCompressionSettings; todo = []
    for n in [s + "_" + k for s in SETS for k in ("albedo", "normal", "orm")] + ["oeil_albedo"]:
        src = os.path.join(SRC, "tex", n + ".png"); f = fingerprint(src); p = TEX + "/T_" + n
        if not fresh(unreal.load_asset(p) if EAL.does_asset_exist(p) else None, f):
            todo.append((n, src, f))
    AT.import_asset_tasks([put(unreal.AssetImportTask(), filename=s, destination_path=TEX, destination_name="T_" + n, automated=True, replace_existing=True, save=False) for n, s, _ in todo])
    for n, _, f in todo:
        t, k = tex(n), n.split("_")[-1]; assert t, "texture not imported: " + n
        put(t, srgb=k == "albedo", compression_settings=dict(albedo=C.TC_DEFAULT, normal=C.TC_NORMALMAP, orm=C.TC_MASKS)[k])
        if k == "normal":
            t.set_editor_property("flip_green_channel", True)                     # OpenGL relief -> DirectX
        if n in ("teryel_robe_albedo", "teryel_fouta_albedo"):
            put(t, do_scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .5))      # the threads of the hem survive in the small mips
        seal(t, f)
    return [n for n, _, _ in todo]


def material(n, **k):
    m = unreal.load_asset(MAT + "/" + n) if EAL.does_asset_exist(MAT + "/" + n) else None
    if m:
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(n, MAT, unreal.Material, unreal.MaterialFactoryNew())
    return put(m, **k)


def asset(n, folder, cls, factory):
    p = folder + "/" + n; return unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, folder, cls, factory)


def profile(n, **k):
    """How light travels under the skin. Distances in centimetres."""
    a = asset(n, MAT, unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory()); s = a.get_editor_property("settings"); put(s, **k); a.set_editor_property("settings", s); EAL.save_loaded_asset(a, False); return a


def collection():
    """The torch, as the eyes see it: written every frame by BP_Teryel."""
    c = asset("MPC_Lampe", MAT, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    if not c.get_editor_property("vector_parameters"):
        c.set_editor_property("vector_parameters", [put(unreal.CollectionVectorParameter(), parameter_name=n, default_value=unreal.LinearColor(0, 0, 0, 0)) for n in ("Lieu", "Sens")])       # Lieu.w: candelas
        EAL.save_loaded_asset(c, False)
    return c


def common_nodes(m, bc, shade=.35):
    """Albedo * tint * (part of the occlusion), relief, roughness: the inputs every material of hers shares."""
    S = unreal.MaterialSamplerType; X = lambda c: getattr(unreal, "MaterialExpression" + c)
    al = bc.node(m, X("TextureSampleParameter2D"), -1000, 0, parameter_name="Albedo", texture=tex("teryel_tete_albedo"), sampler_type=S.SAMPLERTYPE_COLOR)
    no = bc.node(m, X("TextureSampleParameter2D"), -1000, 300, parameter_name="Normal", texture=tex("teryel_tete_normal"), sampler_type=S.SAMPLERTYPE_NORMAL)
    orm = bc.node(m, X("TextureSampleParameter2D"), -1000, 600, parameter_name="ORM", texture=tex("teryel_tete_orm"), sampler_type=S.SAMPLERTYPE_MASKS)
    c = bc.custom(m, "Relief_ = normalize(float3(N.xy * Relief, max(N.z, 0.05))); Rugosite_ = clamp(ORM.g * Rugosite, 0.04, 1.0); return A * Teinte * lerp(1.0, ORM.r, Creux);", ["A", "N", "ORM", "Teinte", "Relief", "Rugosite", "Creux"], [("Relief_", 3), ("Rugosite_", 1)], "Teryel")
    bc.link(al, "RGB", c, "A"); bc.link(no, "RGB", c, "N"); bc.link(orm, "RGB", c, "ORM")
    bc.link(bc.node(m, X("VectorParameter"), -1000, 850, parameter_name="Teinte", default_value=unreal.LinearColor(1, 1, 1, 1)), "", c, "Teinte")
    for k, (n, v) in enumerate((("Relief", 1.0), ("Rugosite", 1.0), ("Creux", shade))):
        bc.link(bc.node(m, X("ScalarParameter"), -1000, 1050 + 100 * k, parameter_name=n, default_value=v), "", c, n)
    bc.to(c, "return", P.MP_BASE_COLOR); bc.to(c, "Relief_", P.MP_NORMAL); bc.to(c, "Rugosite_", P.MP_ROUGHNESS); bc.to(orm, "R", P.MP_AMBIENT_OCCLUSION)
    bc.to(bc.node(m, X("ScalarParameter"), -400, 700, parameter_name="Speculaire", default_value=.4), "", P.MP_SPECULAR)
    return al, orm, c


RETRO = r"""
float3 L = Lieu.xyz - W; float d = length(L); L /= d;
float cone = smoothstep(0.80, 0.92, dot(-L, Sens.xyz));                       // inside the beam
float back = pow(saturate(dot(V, L)), 26.0);                                    // only for an eye close to the lamp
float r = length(UV - 0.5);
float iris = smoothstep(0.150, 0.125, r) * 0.85 + 0.15 * smoothstep(0.30, 0.10, r);
float lux = Lieu.w / max(d * d * 0.0001, 0.02);
return Couleur * (Retro * iris * back * cone * lux * 0.318);
"""


def matieres():
    import build_couloir as bc
    X = lambda c: getattr(unreal, "MaterialExpression" + c); SM, BM = unreal.MaterialShadingModel, unreal.BlendMode; print("textures:", len(textures()))
    skin = profile("SP_Peau", surface_albedo=unreal.LinearColor(.62, .36, .28, 1), mean_free_path_color=unreal.LinearColor(1, .22, .13, 1), mean_free_path_distance=.9, world_unit_scale=.1, roughness0=.80, roughness1=1.35, lobe_mix=.75, ior=1.45, extinction_scale=1.0, normal_scale=.08, scattering_distribution=.93)
    flesh = profile("SP_Bouche", surface_albedo=unreal.LinearColor(.70, .16, .12, 1), mean_free_path_color=unreal.LinearColor(1, .12, .08, 1), mean_free_path_distance=1.6, world_unit_scale=.1, roughness0=.55, roughness1=1.2, lobe_mix=.7)
    # skin, nails, mouth
    m = material("M_Peau", shading_model=SM.MSM_SUBSURFACE_PROFILE, subsurface_profile=skin, used_with_skeletal_mesh=True, used_with_nanite=True)
    al, orm, c = common_nodes(m, bc); bc.to(bc.node(m, X("ScalarParameter"), -400, 850, parameter_name="Chair", default_value=1.0), "", P.MP_OPACITY); bc.finish(m); peau = m
    # torn wool, thin enough for the light to come through
    m = material("M_Etoffe", shading_model=SM.MSM_TWO_SIDED_FOLIAGE, blend_mode=BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.5, used_with_skeletal_mesh=True, used_with_nanite=True)
    al, orm, c = common_nodes(m, bc, .6); bc.to(al, "A", P.MP_OPACITY_MASK)
    bc.to(bc.mul(m, c, "return", bc.node(m, X("ScalarParameter"), -400, 950, parameter_name="Transparence", default_value=.30), "", -200, 900), "", P.MP_SUBSURFACE_COLOR); bc.finish(m); etoffe = m
    # belt, necklace, silver, coral
    m = material("M_Parure", used_with_skeletal_mesh=True, used_with_nanite=True); al, orm, c = common_nodes(m, bc); bc.to(orm, "B", P.MP_METALLIC); bc.finish(m); parure = m
    # wet eyes that throw the torch back
    m = material("M_Oeil", used_with_skeletal_mesh=True, used_with_nanite=True); col = collection()
    a = bc.node(m, X("TextureSampleParameter2D"), -900, 0, parameter_name="Albedo", texture=tex("oeil_albedo"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); bc.to(a, "RGB", P.MP_BASE_COLOR)
    bc.to(bc.node(m, X("ScalarParameter"), -300, 200, parameter_name="Rugosite", default_value=.07), "", P.MP_ROUGHNESS); bc.to(bc.node(m, X("ScalarParameter"), -300, 300, parameter_name="Speculaire", default_value=.5), "", P.MP_SPECULAR)
    c = bc.custom(m, RETRO, ["Lieu", "Sens", "W", "V", "UV", "Couleur", "Retro"], [], "Oeil qui renvoie la lampe")
    for k, n in enumerate(("Lieu", "Sens")):
        bc.link(bc.node(m, X("CollectionParameter"), -900, 500 + 100 * k, collection=col, parameter_name=n), "", c, n)
    bc.link(bc.node(m, X("WorldPosition"), -900, 700), "", c, "W"); bc.link(bc.node(m, X("CameraVectorWS"), -900, 800), "", c, "V"); bc.link(bc.node(m, X("TextureCoordinate"), -900, 900), "", c, "UV")
    bc.link(bc.node(m, X("VectorParameter"), -900, 1000, parameter_name="Couleur", default_value=unreal.LinearColor(1.0, .90, .66, 1)), "", c, "Couleur"); bc.link(bc.node(m, X("ScalarParameter"), -900, 1200, parameter_name="Retro", default_value=.55), "", c, "Retro")
    bc.to(c, "", P.MP_EMISSIVE_COLOR); bc.finish(m); oeil = m
    # instances. relief, roughness, specular
    sets = lambda n: dict(Albedo=tex(n + "_albedo"), Normal=tex(n + "_normal"), ORM=tex(n + "_orm"))
    for n in SKIN:
        instance(n, peau, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.42, Chair=1.0, Creux=.35))
    instance("teryel_ongles", peau, sets("teryel_ongles"), dict(Relief=1.0, Rugosite=.9, Speculaire=.5, Chair=.5, Creux=.35))
    instance("teryel_bouche", peau, sets("teryel_bouche"), dict(Relief=1.0, Rugosite=.75, Speculaire=.6, Chair=.8, Creux=.6))
    b = put(unreal.load_asset(MAT + "/MI_teryel_bouche"), override_subsurface_profile=True, subsurface_profile=flesh); EAL.save_loaded_asset(b, False)
    for n in ("teryel_robe", "teryel_fouta"):
        instance(n, etoffe, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.18, Creux=.6, Transparence=.30))
    for n in ["teryel_parure"] + COMMON:
        instance(n, parure, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.4, Creux=.35))
    instance("oeil", oeil)
    dress()


def instance(n, parent, tx={}, sc={}, ve={}):
    i = asset("MI_" + n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, parent)
    for k, v in tx.items():
        assert v, "no texture %s for %s" % (k, n)
        MEL.set_material_instance_texture_parameter_value(i, k, v)
    for k, v in sc.items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in ve.items():
        MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1))
    MEL.update_material_instance(i); EAL.save_loaded_asset(i, False); return i


def dress():
    """Slots are named after the materials."""
    for p in (SK, BRACELETS):
        m = unreal.load_asset(p); sl = list(m.get_editor_property("materials"))
        for s in sl:
            s.set_editor_property("material_interface", unreal.load_asset("%s/MI_%s" % (MAT, s.get_editor_property("material_slot_name"))))
        m.set_editor_property("materials", sl); EAL.save_loaded_asset(m, False)


# ------------------------------------------------------------------ hair
# name: file, linear colour, random spread of the brightness, strand diameter at the root (cm), tip / root
GROOMS = dict(GR_Noir=("teryel_v2_cheveux.abc", (.017, .0125, .011), .35, .0160, .35), GR_Gris=("teryel_v2_cheveux_gris.abc", (.345, .318, .280), .26, .0160, .35), GR_Laine=("teryel_v2_cheveux_laine.abc", (.150, .018, .014), .15, .0300, .80))


def hair_material(bc):
    X = lambda c: getattr(unreal, "MaterialExpression" + c)
    m = material("M_Cheveux", shading_model=unreal.MaterialShadingModel.MSM_HAIR, used_with_hair_strands=True, two_sided=True)
    h = bc.node(m, X("HairAttributes"), -900, 0)
    c = bc.custom(m, "float g = lerp(1.0 - Ecart, 1.0 + Ecart, Graine); return lerp(Couleur.rgb * g, float3(.060, .046, .033), Poussiere * saturate(0.25 + 0.75 * frac(Graine * 7.31)));", ["Couleur", "Ecart", "Graine", "Poussiere"], [], "Cheveux gras et poussiereux")
    bc.link(bc.node(m, X("VectorParameter"), -900, 300, parameter_name="Couleur", default_value=unreal.LinearColor(.017, .0125, .011, 1)), "", c, "Couleur"); bc.link(bc.node(m, X("ScalarParameter"), -900, 500, parameter_name="Ecart", default_value=.3), "", c, "Ecart")
    bc.link(h, "Seed", c, "Graine"); bc.link(bc.node(m, X("ScalarParameter"), -900, 600, parameter_name="Poussiere", default_value=.22), "", c, "Poussiere"); bc.to(c, "", P.MP_BASE_COLOR)
    for k, (n, v, p) in enumerate((("Rugosite", .34, P.MP_ROUGHNESS), ("Speculaire", .6, P.MP_SPECULAR), ("Diffusion", .5, P.MP_METALLIC))):
        bc.to(bc.node(m, X("ScalarParameter"), -400, 300 + 100 * k, parameter_name=n, default_value=v), "", p)
    bc.finish(m); return m


def cheveux(only=None, force=False):
    """The three files, turned into the mesh's axes (the file is Y up and mirrored for Unreal), widths rewritten in centimetres."""
    import build_couloir as bc
    m = hair_material(bc); out = []
    for n, (f, col, spread, w, tip) in GROOMS.items():
        if only and n not in only:
            continue
        mi = instance("Cheveux_" + n[3:], m, sc=dict(Ecart=spread, Poussiere=.22 if n != "GR_Laine" else .35, Rugosite=.34 if n != "GR_Laine" else .6), ve=dict(Couleur=col))
        src = os.path.join(GAME, "models", f); p = HAIR + "/" + n; g = unreal.load_asset(p) if EAL.does_asset_exist(p) else None; tag = fingerprint(src) + "a"
        if force or not fresh(g, tag):
            o = unreal.GroomImportOptions(); o.set_editor_property("conversion_settings", put(unreal.GroomConversionSettings(), rotation=unreal.Vector(90, 0, 0), scale=unreal.Vector(1, 1, -1)))
            AT.import_asset_tasks([put(unreal.AssetImportTask(), filename=src, destination_path=HAIR, destination_name=n, automated=True, replace_existing=True, save=False, options=o)])
            g = unreal.load_asset(p); assert isinstance(g, unreal.GroomAsset), "groom not imported: " + n; out.append(n)
        r = list(g.get_editor_property("hair_groups_rendering"))
        for x in r:
            q = x.get_editor_property("geometry_settings"); put(q, hair_width=w, hair_width_override=True, hair_root_scale=1.0, hair_tip_scale=tip); x.set_editor_property("geometry_settings", q); x.import_text('(MaterialSlotName="cheveux")')
        g.set_editor_property("hair_groups_rendering", r); g.set_editor_property("hair_groups_materials", [put(unreal.HairGroupsMaterial(), material=mi, slot_name="cheveux")]); seal(g, tag)
    return out


# ------------------------------------------------------------------ Blueprint
"""BP_Teryel, a Character. One in the game, hidden until it is asked for.
Montrer(Ou, Vers, Geste)   feet at Ou (cm, on the floor), facing Vers, plays the movement called Geste; unknown name: attente
Jouer(Geste)               changes movement on the spot, short blend. A movement that does not loop falls back to attente, except HELD (last image stays)
Cacher()                   gone: no picture, no collision, no sound, nothing ticks
Regarder(Point, Poids)     head and neck turn towards Point; Poids 0 to 1
Visible, Attrape (bool), EnCours (string, what is playing), Bracelets (bool, read by Montrer)
"""
LOOPS = ["attente", "marche", "ecoute", "traque", "course", "quatre_pattes", "recule", "cherche", "tissage", "mange", "berce", "imite", "traine", "assise"]
HELD = ["s_effondre", "tue", "recule_noir"]
HALF = 90.0                                                    # half height of the capsule: under a 1.80 m lintel
BP, ABP = DIR + "/BP_Teryel", DIR + "/ABP_Teryel"


def animation_blueprint(J):
    """attente underneath, the asked movement in a slot on top, then the neck and the head turned a little more (Cou, Tete)."""
    B, f = J.B, put(unreal.AnimBlueprintFactory(), target_skeleton=unreal.load_asset(SK).skeleton)
    bp = unreal.load_asset(ABP) if EAL.does_asset_exist(ABP) else AT.create_asset("ABP_Teryel", DIR, unreal.AnimBlueprint, f)
    have = B.list_variables(bp)
    for n in ("Cou", "Tete"):
        if n not in have:
            B.add_variable(bp, n, "Rotator"); B.set_variable_instance_editable(bp, n, True)
    B.compile_blueprint(bp); g = B.get_graph(bp, "AnimGraph"); root = None
    for n in B.find_nodes(g):
        if n.get_class().get_name() == "AnimGraphNode_Root":
            root = n
        else:
            B.delete_node(n)
    at = lambda t, x, y=0: B.create_node(g, t, unreal.IntPoint(x, y)); ins, outs = lambda n: B._get_node_info(n).input_pins, lambda n: B._get_node_info(n).output_pins
    pose = lambda n: next(q for q in ins(n) if q.name in ("Result", "Source", "ComponentPose", "LocalPose"))
    join = lambda a, b: B.connect_pins(outs(a)[0].pin_id, pose(b).pin_id)
    base = at("Animation|Sequences|Play'attente'", -1400); d = base.get_editor_property("node"); d.set_editor_property("loop_animation", True); base.set_editor_property("node", d)
    slot = at("Animation|Montage|Slot'DefaultSlot'", -1100); join(base, slot); last, x = at("Animation|ConvertSpaces|LocalToComponent", -850), -600; join(slot, last)
    for bone, var in (("neck", "Cou"), ("head", "Tete")):
        k = at("Animation|SkeletalControls|Transform(Modify)Bone", x); d = k.get_editor_property("node")
        put(d, bone_to_modify=put(unreal.BoneReference(), bone_name=bone), rotation_mode=unreal.BoneModificationMode.BMM_ADDITIVE, rotation_space=unreal.BoneControlSpace.BCS_COMPONENT_SPACE); k.set_editor_property("node", d)
        B.connect_pins(outs(at("Variables|Default|Get" + var, x - 200, 250))[0].pin_id, next(q for q in ins(k) if q.name == "Rotation").pin_id); join(last, k); last = k; x += 300
    end = at("Animation|ConvertSpaces|ComponentToLocal", x); join(last, end); join(end, root)
    B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False); return bp


def blueprint():
    import build_joueur as J
    B, V3, ROT = J.B, J.V3, J.ROT; I = info(); abp = animation_blueprint(J); J.DIR = DIR; names = list(I["moves"]); names.remove("attente"); names.insert(0, "attente")
    try:
        bp = J.blueprint("BP_Teryel", unreal.Character, [
            ("Visible", "bool", False), ("Attrape", "bool", False), ("EnCours", "string", None), ("Numero", "int", 0), ("Temps", "float", 0.0), ("Fin", "float", 0.0), ("Regard", "float", 0.0), ("Bracelets", "bool", True), ("Oriente", "Rotator", None),
            ("Anim", abp.generated_class(), None), ("Noms", ["string"], names), ("Mouvements", [unreal.AnimSequence], [unreal.load_asset(ANIM + "/" + n) for n in names]), ("Tours", ["int"], [1000 if n in LOOPS else 1 for n in names]),
            ("Tenu", ["bool"], [n in HELD for n in names])], [(unreal.AudioComponent, "Voix")])
    finally:
        J.DIR = "/Game/Joueur"
    there = {x.get_name().replace("_GEN_VARIABLE", "") for x in J.ActorTools.get_components(B.get_default_object(bp))}
    for cls, n in [(unreal.SkeletalMeshComponent, "Bijoux")] + [(unreal.GroomComponent, g) for g in GROOMS]:          # children of the body
        if n not in there:
            J.ActorTools.add_component(B.get_default_object(bp).mesh, cls.static_class(), n)
    B.compile_blueprint(bp)
    d = B.get_default_object(bp); c = {x.get_name().replace("_GEN_VARIABLE", ""): x for x in J.ActorTools.get_components(d)}; cap, mesh, mov = d.capsule_component, d.mesh, d.character_movement
    cap.set_editor_property("capsule_radius", 30.0); cap.set_editor_property("capsule_half_height", HALF)
    put(mesh, skeletal_mesh_asset=unreal.load_asset(SK), animation_mode=unreal.AnimationMode.ANIMATION_BLUEPRINT, relative_location=unreal.Vector(0, 0, -HALF), relative_rotation=unreal.Rotator(0, 0, -90), visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES, bounds_scale=1.6)
    mesh.set_editor_property("anim_class", abp.generated_class()); mesh.set_collision_profile_name("NoCollision")
    put(mov, run_physics_with_no_controller=True, max_walk_speed=340.0, max_acceleration=1200.0, orient_rotation_to_movement=False, max_step_height=20.0)
    put(d, hidden=True, auto_possess_ai=unreal.AutoPossessAI.DISABLED, use_controller_rotation_yaw=False)
    put(c["Bijoux"], skeletal_mesh_asset=unreal.load_asset(BRACELETS)); c["Bijoux"].set_collision_profile_name("NoCollision")
    for n in GROOMS:                                           # follow the head bone; no binding asset needed for that
        put(c[n], groom_asset=unreal.load_asset(HAIR + "/" + n), attachment_name="head")
    put(c["Voix"], auto_activate=False)
    M, CM = "(Variables|Character|GetMesh)", "(Variables|Character|GetCharacterMovement)"
    # one movement, blended in Fondu seconds; the last image of the ones that end the scene is kept by EventTick
    J.func(bp, "Lancer", [("Nom", "string"), ("Fondu", "float")], """
      (@Numero (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem :TargetArray $Noms :ItemToFind Nom)))
      (@EnCours (Utilities|Array|Get(acopy) $Noms $Numero))
      (@Temps 0.0)
      (bind anim (Utilities|Array|Get(acopy) $Mouvements $Numero))
      (@Fin (select (Utilities|Array|Get(acopy) $Tenu $Numero) (- (Animation|GetPlayLength :self anim) 0.08) 1000000.0))
      (Components|SkinnedMesh|ShowAllMaterialSections :self %(m)s :LODIndex 0)
      (Animation|Montage|PlaySlotAnimationasDynamicMontage :self (Components|SkeletalMesh|GetAnimInstance :self %(m)s) :Asset anim :SlotNodeName "DefaultSlot" :BlendInTime Fondu :BlendOutTime 0.25 :InPlayRate 1.0
        :LoopCount (Utilities|Array|Get(acopy) $Tours $Numero) :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)""" % dict(m=M))
    J.func(bp, "Jouer", [("Geste", "string")], "      (if $Visible (CallFunction|Lancer :Nom Geste :Fondu 0.2))")
    ticks = lambda on: "(for x (Actor|GetComponentsByClass :ComponentClass \"/Script/Engine.ActorComponent\") (Components|Tick|SetComponentTickEnabled :self x :bEnabled %s))" % on
    solid = lambda r: "".join('(Collision|SetCollisionResponsetoChannel :self (Variables|Character|GetCapsuleComponent) :Channel "%s" :NewResponse "%s")' % (ch, r) for ch in ("ECC_WorldStatic", "ECC_WorldDynamic", "ECC_PhysicsBody"))      # a scene goes where it was told to, walls or not
    J.func(bp, "Montrer", [("Ou", "Vector"), ("Vers", "Vector"), ("Geste", "string")], """
      (@Visible true)
      (@Attrape false)
      (Rendering|SetActorHiddenInGame :bNewHidden false)
      (Collision|SetActorEnableCollision :bNewActorEnableCollision true)
      (Actor|Tick|SetActorTickEnabled :bEnabled true)
      %(on)s
      (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Flying")
      (Transformation|SetActorLocationAndRotation :NewLocation (+ Ou (%(v)s 0.0 0.0 %(h)s)) :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Math|Rotator|FindLookatRotation Ou Vers))) :bTeleport true)
      (Rendering|SetVisibility :self $Bijoux :bNewVisibility $Bracelets)
      %(libre)s
      (CallFunction|Lancer :Nom Geste :Fondu 0.0)""" % dict(on=ticks("true"), libre=solid("ECR_Ignore"), cm=CM, v=V3, rot=ROT, h=HALF))
    J.func(bp, "Cacher", [], """
      (@Visible false)
      (@EnCours "")
      (Rendering|SetActorHiddenInGame :bNewHidden true)
      (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
      (AudioComponent!!Audio|Components|Audio|Stop :self $Voix)
      (Animation|Montage|MontageStop :self (Components|SkeletalMesh|GetAnimInstance :self %(m)s) :InBlendOutTime 0.0)
      (Pawn|Components|CharacterMovement|DisableMovement :self %(cm)s)
      %(off)s
      (Actor|Tick|SetActorTickEnabled :bEnabled false)""" % dict(m=M, cm=CM, off=ticks("false")))
    J.events(bp, """
    (event EventBeginPlay
      (Components|SkinnedMesh|SetLeaderPoseComponent :self $Bijoux :NewLeaderBoneComponent %(m)s)
      (if (not $Visible) (CallFunction|Cacher)))
    (event EventTick (DeltaSeconds)
      (@Temps (+ $Temps DeltaSeconds))
      (if (> $Temps $Fin) (@Fin 1000000.0) (Animation|Montage|MontagePause :self (Components|SkeletalMesh|GetAnimInstance :self %(m)s))))
    """ % dict(m=M))
    B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False); return bp


# ------------------------------------------------------------------ a dark room to look at her, and the pictures
ROOM = "/Game/Essais/Teryel"
PHOTOS = os.path.join(ROOT, "build/unreal/captures/teryel")
VIEW = dict(actor=None, extra=[], rt=None)


def essai():
    """A bare room of 6 x 7 m, same exposure as the corridor, a dying ember behind her, a camera and BP_Teryel. She faces -y in metres, like the source file."""
    import build_maison as bm, build_couloir as bc
    les, act = bm.opened(ROOM); spawn = bm.spawner(act); cube = unreal.load_asset("/Engine/BasicShapes/Cube"); V = unreal.Vector
    for n, at, size, mat in (("sol", (0, 0, -.10), (6, 7, .2), "MI_granito_salon"), ("plafond", (0, 0, 2.95), (6, 7, .2), "MI_chaux"), ("mur_fond", (0, 3.6, 1.42), (6, .2, 2.85), "MI_chaux"), ("mur_devant", (0, -3.6, 1.42), (6, .2, 2.85), "MI_chaux"),
                             ("mur_g", (-3.1, 0, 1.42), (.2, 7.4, 2.85), "MI_chaux"), ("mur_d", (3.1, 0, 1.42), (.2, 7.4, 2.85), "MI_chaux")):
        c = spawn(unreal.StaticMeshActor, n, bm.ue(*at), folder="Piece").static_mesh_component; c.set_static_mesh(cube); c.set_world_scale3d(V(*size)); c.set_material(0, unreal.load_asset("/Game/Commun/Matieres/" + mat)); c.set_collision_profile_name("BlockAll")
    bm.picture(spawn, (0, 0, 1)); bm.light(spawn, "point", "braise", (1.9, 2.6, .35), None, 6.0, (1, .36, .10), .08, 6, 1, {})
    spawn(unreal.load_asset(BP).generated_class(), "Teryel", V(0, 0, HALF), unreal.Rotator(0, 0, 90)); cam = spawn(unreal.CameraActor, "camera", bm.ue(0, -2.6, 1.62), unreal.Rotator(0, 0, -90)); cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    l = spawn(unreal.SpotLight, "torche", bm.ue(.2, -2.6, 1.40), unreal.MathLibrary.find_look_at_rotation(bm.ue(.2, -2.6, 1.40), bm.ue(0, 0, 1.1)), "Lumieres").light_component; torch(l)
    spawn(unreal.PlayerStart, "depart", bm.ue(0, -2.8, .95), unreal.Rotator(0, 0, -90)); les.save_current_level(); return ROOM


def torch(l, cd=260.0):
    """The player's lamp."""
    l.set_mobility(unreal.ComponentMobility.MOVABLE); put(l, intensity_units=unreal.LightUnits.CANDELAS, inner_cone_angle=26.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True, light_function_material=unreal.load_asset("/Game/Commun/Matieres/M_Faisceau"))
    l.set_editor_property("intensity", cd); l.set_light_color(unreal.LinearColor(1, .79, .51, 1))


def pose(name="attente", t=0.0, hair=True, at=(0, 0, 0), yaw=0.0):
    """She stands in the editor in one image of a movement. Never saved: leave() takes her away."""
    import build_maison as bm
    leave(); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); p = bm.ue(*at); a = act.spawn_actor_from_class(unreal.load_asset(BP).generated_class(), p + unreal.Vector(0, 0, HALF), unreal.Rotator(0, 0, 90 + yaw)); VIEW["actor"] = a
    a.set_actor_hidden_in_game(False); m = a.mesh; anim = unreal.load_asset(ANIM + "/" + name); assert anim and anim.get_editor_property("skeleton"), "no movement " + name
    b = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Bijoux")
    for c in (m, b):
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.set_update_animation_in_editor(True); c.set_animation(anim); c.set_play_rate(0.0); c.set_position(t, False)
    for c in a.get_components_by_class(unreal.GroomComponent):
        c.set_visibility(hair)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([]); return a


def camera(cam, to, fov=45.0, lamp=(20, -22), cd=260.0, size=(1280, 720)):
    """Camera in metres, Blender axes. lamp: right and up of the eye, in cm, or None. Then shot() a few seconds later."""
    import build_maison as bm
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); act.destroy_actors([x for x in VIEW["extra"] if x]); VIEW["extra"] = []; p, t = bm.ue(*cam), bm.ue(*to); r = unreal.MathLibrary.find_look_at_rotation(p, t)
    unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 1")
    a = act.spawn_actor_from_class(unreal.SceneCapture2D, p, r); c = a.capture_component2d; VIEW["extra"].append(a); VIEW["cap"] = c; world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    VIEW["rt"] = unreal.RenderingLibrary.create_render_target2d(world, *size, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    put(c, texture_target=VIEW["rt"], fov_angle=fov, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True); q = c.get_editor_property("post_process_settings")
    for k, v in dict(dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=unreal.ReflectionMethod.LUMEN).items():
        q.set_editor_property("override_" + k, True); q.set_editor_property(k, v)
    put(c, post_process_settings=q, post_process_blend_weight=1.0, show_flag_settings=[unreal.EngineShowFlagsSetting(n, True) for n in ("LocalExposure", "VolumetricFog", "LumenGlobalIllumination", "LumenReflections")])
    col = collection(); L = unreal.MaterialLibrary
    if lamp:
        f, s = r.get_forward_vector(), r.get_right_vector(); o = p + s * lamp[0] + unreal.Vector(0, 0, lamp[1]); d = unreal.MathLibrary.find_look_at_rotation(o, t); x = act.spawn_actor_from_class(unreal.SpotLight, o, d); VIEW["extra"].append(x); l = x.light_component
        torch(l, cd); g = d.get_forward_vector(); eye = (unreal.LinearColor(o.x, o.y, o.z, cd), unreal.LinearColor(g.x, g.y, g.z, 0))
    else:
        eye = (unreal.LinearColor(0, 0, 0, 0),) * 2
    for n, v in zip(("Lieu", "Sens"), eye):
        L.set_vector_parameter_value(world, col, n, v)
    for _ in range(4):
        c.capture_scene()


def shot(name, n=24):
    for _ in range(n):
        VIEW["cap"].capture_scene()
    os.makedirs(PHOTOS, exist_ok=True); unreal.RenderingLibrary.export_render_target(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), VIEW["rt"], PHOTOS, name + ".png")


def leave():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actors([a for a in [VIEW["actor"]] + VIEW["extra"] if a]); VIEW.update(actor=None, extra=[], cap=None); unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 0")
