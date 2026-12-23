"""Teryel, second version: same skeleton, same clips, same face; new cloth, skin, hands, feet, jewels and hair.

python pipeline/teryel_v2.py                    builds build/teryel_v2.blend and game/assets/models/teryel_v2.glb
python pipeline/teryel_v2.py vue out.png v1,v2  pictures by torchlight (views below)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teryel import *
import teryel
from robe_v2 import CACHE as ROBE, normales
import robe_peinte, robe_v2, peau_v2, extremites
from atelier import SIZE as _  # the names of the house materials

BLEND = os.path.join(ROOT, "build/teryel_v2.blend")


# ---------------------------------------------------------------- weights of the clothes
def adoucir(W, T, n, tours):
    """Averages weights over the cloth itself, so that a fold never jumps from one bone to another."""
    from scipy.sparse import coo_matrix, diags
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); M = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); M.data[:] = 1; M = diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
    for _ in range(tours):
        W = .5 * W + .5 * (M @ W)
    return W / W.sum(1, keepdims=True)


def poids_etoffe(x, p, T, manche):
    """x: points on the body; p: points on the pattern. The sleeves follow the arms, the skirt the hips and, less and less loosely, the legs."""
    bs = ["hips", "spine", "chest"] + [b + n for b in ("clav", "arm", "fore", "thigh", "shin") for n in "LR"]; D = np.stack([np.maximum(capsule(x, *BONES[b][:2], 0.0), .02) for b in bs], 1); W = np.zeros_like(D); s = np.sign(p[:, 0]); m = ss(np.abs(p[:, 0]), .20, .40) * (p[:, 1] > 1.18) if manche else np.zeros(len(x))
    for j, b in enumerate(bs):
        c = 1 if b[-1] == "L" else -1
        if b in ("hips", "spine", "chest"):
            W[:, j] = (1 - m) * (D[:, :3].min(1) / D[:, j]) ** 3 * (1 if j == 0 else ss(x[:, 2], .97, 1.13)) + 1e-6      # under the belt nothing follows the back
        elif b[:-1] == "clav":
            W[:, j] = .35 * (1 - m) * (s == c) * ss(np.abs(p[:, 0]), .06, .20) * ss(x[:, 2], 1.45, 1.58)
        elif b[:-1] in ("arm", "fore"):
            k = bs.index("arm" + b[-1]), bs.index("fore" + b[-1]); W[:, j] = m * (s == c) * (np.minimum(D[:, k[0]], D[:, k[1]]) / D[:, j]) ** 4 * 2
        else:
            z = x[:, 2]; g = ss(np.float32(1.02) - z, .0, .30) * ss(x[:, 0] * c, -.10, .10); t = ss(np.float32(.60) - z, -.12, .16); W[:, j] = g * ((1 - t) if b[:-1] == "thigh" else t) * 1.6
    W = W.astype(np.float64); W /= W.sum(1, keepdims=True); return bs, adoucir(W, T, len(x), 30)


def reporter(o, x, W):
    """Weights of the simulated cloth brought to the thinned game mesh."""
    from scipy.spatial import cKDTree
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); d, i = cKDTree(x).query(v.reshape(-1, 3), 3); q = 1 / (d + 1e-5); q /= q.sum(1, keepdims=True); return (W[i] * q[..., None]).sum(1)


def vetements():
    """Gandoura, fouta, belt and necklace, with their weights."""
    d = np.load(ROBE); r, f = robe_peinte.etoffes(); r.data.materials.append(decoupe("teryel_robe")); f.data.materials.append(decoupe("teryel_fouta")); out = []; P = []
    for o, x, p, T, m in ((r, d["robe_x"], d["robe_p"], d["robe_t"], True), (f, d["fouta_x"], d["fouta_p"], d["fouta_t"], False)):
        bs, W = poids_etoffe(x, p, T, m); out.append((o, bs, reporter(o, x, W))); P.append((x, W))
    import parure
    X = np.vstack([d["robe_x"], d["fouta_x"]]); T = np.vstack([d["robe_t"], d["fouta_t"] + len(d["robe_x"])]); C = robe_v2.corps_solide(BONES, YEUX); G = parure.grille_vetue(C, X, T); k = np.abs(np.vstack([d["robe_p"], d["fouta_p"] * [0, 1]])[T][..., 0]).max(1) < .30; T2 = T[k]; u, i = np.unique(T2, return_inverse=True); Gc = parure.grille_vetue(C, X[u], i.reshape(-1, 3))      # the belt passes under the sleeves
    for nom, objs, (x, W) in (("ceinture", parure.ceinture(Gc), (X, np.vstack([P[0][1], P[1][1]]))), ("collier", parure.collier(G), P[0])):
        o = join(objs, nom)
        if nom == "ceinture":                                                  # never pulled by a sleeve
            k = np.zeros(W.shape, np.float32); z = ss(x[:, 2], 1.0, 1.16); k[:, 0], k[:, 1] = 1 - z * .5, z * .5; W = k
        out.append((o, bs, reporter(o, x, W)))
    return out


def poignets(P, n):
    """Plaits of hair on her wrist and, apart, the silver bracelet she takes from Ghriba."""
    import parure
    a, b = (np.array(q, np.float64) for q in BONES["fore" + n][:2]); k = 0 if n == "L" else 2; o = join(sum([parure.tresse_poignet(P, a, b, t, 3 + i + k * 5) for i, t in enumerate(((.74, .80, .845) if n == "L" else (.77, .825)))], []), "tresses" + n)
    for m in list(bpy.data.materials):
        m.name = "maison_" + m.name                                          # the importer must not take our names
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "game/assets/models/objets/bracelet_%d.glb" % (1 if n == "L" else 2))); g = [q for q in bpy.context.selected_objects if q.type == "MESH"][0]; g.data.transform(g.matrix_world); g.matrix_world = Matrix.Identity(4); g.parent = None
    v = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); e = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][2]; c, ax, u, w, T, R = parure.anneau(P, a, b, .925, 0.0); ax = ax * np.sign(ax[2]); e = e * np.sign(e[2]); q = Vector(e).rotation_difference(Vector(ax)); ri = np.linalg.norm((v - v.mean(0)) - ((v - v.mean(0)) @ e)[:, None] * e, axis=1).min()
    bas = Vector((0, 0, -1)); bas = (bas - Vector(ax) * bas.dot(Vector(ax))).normalized(); inc = Matrix.Rotation(.20 if n == "L" else -.26, 4, bas.cross(Vector(ax)).normalized()); g.data.transform(Matrix.Translation(Vector(c) + bas * max(0.0, ri - float(R.max())) * .9) @ inc @ q.to_matrix().to_4x4() @ Matrix.Translation(-Vector(v.mean(0))))
    m = g.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 7000 / max(len(g.data.polygons), 1)); bpy.context.view_layer.objects.active = g; bpy.ops.object.modifier_apply(modifier="d"); g.name = "bracelet_vole_" + n; print("bracelet", n, "rayon interieur %.1f mm, poignet %.1f mm" % (ri * 1e3, R.max() * 1e3))
    noms = [m.name.split(".")[0] for m in g.data.materials]
    for m in list(bpy.data.materials):
        m.name = m.name[7:] if m.name.startswith("maison_") else "importe_" + m.name
    for i, m in enumerate(noms):
        g.data.materials[i] = material(m)
    return [o, g]


def decoupe(nom):
    m = material(nom); nt = m.node_tree; t = next(q for q in nt.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name); nt.links.new(t.outputs[1], nt.nodes["Principled BSDF"].inputs["Alpha"]); return m


def cheveux_v2():
    """Strands as a curves object, for the pictures and for the Alembic file."""
    d = np.load(os.path.join(ROOT, "build/cheveux_v2.npz")); h = bpy.data.hair_curves.new("cheveux"); h.add_curves(d["l"].tolist()); h.points.foreach_set("position", d["p"].ravel()); h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", d["w"] * .5); c = d["c"] * (.55 + .45 * d["o"][:, None])
    h.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.hstack([c, np.ones((len(c), 1), np.float32)]).astype(np.float32).ravel()); o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("cheveux"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .34; b.inputs["Specular IOR Level"].default_value = .6; t = nt.nodes.new("ShaderNodeAttribute"); t.attribute_name = "Col"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); h.materials.append(m); return o


# ---------------------------------------------------------------- pictures
VUES = dict(corps=((.9, -3.9, 1.35), (0, 0, 1.02), 62), face=((.10, -1.05, 1.80), (0, -.16, 1.76), 58), buste=((-.55, -1.75, 1.55), (0, -.05, 1.42), 58), main=((.85, -.95, .85), (.32, -.12, .66), 60), taille=((.55, -1.5, 1.2), (.02, 0, 1.02), 62), bas=((-.6, -1.6, .55), (0, 0, .30), 58),
            dos=((-1.5, 3.7, 1.5), (0, 0, 1.02), 62), dosh=((-.8, 1.9, 1.75), (0, 0, 1.40), 60), profil=((3.9, -1.2, 1.3), (0, 0, 1.0), 62), pieds=((.42, -.85, .40), (.10, -.06, .05), 75), bouche=((.10, -.52, 1.70), (0, -.23, 1.775), 75), cou=((-.30, -1.05, 1.62), (-.02, -.12, 1.60), 80), doigts=((.62, -.86, .66), (.31, -.24, .56), 80), tatou=((.62, -.62, .80), (.33, -.14, .70), 75), couloir=((.25, -5.2, 1.60), (0, 0, 1.15), 40))


def scene_vue(v, res, spp, torche=1.0):
    s = bpy.context.scene; c, t, f = VUES[v]
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = f
    def lampe(p, e, col, r, vers=None, ang=None):
        l = bpy.data.lights.new("l", "SPOT" if ang else "AREA"); l.energy = e; l.color = col
        if ang:
            l.spot_size = math.radians(ang); l.spot_blend = .8; l.shadow_soft_size = r
        else:
            l.size = r
        o = bpy.data.objects.new("l", l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(vers or t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    d = (Vector(t) - Vector(c)); k = d.length; dr = d.normalized(); cote = dr.cross(Vector((0, 0, 1))).normalized()
    lampe(Vector(c) + cote * .42 * min(1, k / 2) + Vector((0, 0, .30 * min(1, k / 2))), 30 * k * k * torche, (1, .90, .76), .02, None, 46)                      # the player's torch, a hand to the right of the eye
    lampe((1.9, 1.7, 2.3), 16, (.45, .62, 1), .5); lampe((-2.2, 1.0, 1.2), 5, (.9, .45, .20), .4)                                                                  # moon behind, embers low on the side
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .012, .016, 1)
    s.render.engine = "CYCLES"; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 32; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = "AgX"; s.view_settings.exposure = .55
    s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("FILS", "4"))


def vues(out, noms, clip=None, image_=0):
    from PIL import Image
    bpy.ops.wm.open_mainfile(filepath=BLEND); a = bpy.data.objects["squelette"]; bpy.data.objects["cheveux"].hide_render = "CHAUVE" in os.environ
    for t in a.animation_data.nla_tracks:
        t.mute = t.name != clip
    bpy.context.scene.frame_set(image_); res = tuple(int(k) for k in os.environ.get("RES", "640x800").split("x")); ims = []
    for i, v in enumerate(noms):
        scene_vue(v, res, int(os.environ.get("SPP", "24"))); q = out + ".%d.png" % i; bpy.context.scene.render.filepath = os.path.abspath(q); bpy.ops.render.render(write_still=True); ims.append(Image.open(q).convert("RGB")); os.remove(q)
    o = Image.new("RGB", (res[0] * len(ims), res[1])); [o.paste(m, (i * res[0], 0)) for i, m in enumerate(ims)]; o.save(out)


def chair(o, nom):
    """Gives a part its new skin."""
    m = material(nom); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = .2; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = .004
    o.data.materials[0] = m; o["mat"] = nom; return o


def alleger(o, W, cible, garder):
    """Thins a mesh to `cible` triangles, sparing the points where `garder` is 1; the weights follow."""
    x = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", x); x = x.reshape(-1, 3); g = o.vertex_groups.new(name="garder"); q = np.round(np.clip(garder(x), 0, 1), 2)
    for k in np.unique(q[q > 0]):
        g.add(np.nonzero(q == k)[0].tolist(), float(k), "REPLACE")
    o.data.calc_loop_triangles(); m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / len(o.data.loop_triangles); m.vertex_group = "garder"; m.invert_vertex_group = True; m.vertex_group_factor = 1.0; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d"); o.vertex_groups.clear(); return reporter(o, x, W)


def piece(nom, v, f, uv, mat):
    """Mesh from arrays, UV per corner, faces of any size."""
    o = make(nom, np.asarray(v, float), [list(map(int, q)) for q in f], mat, True); l = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.concatenate([np.asarray(q, np.float32).ravel() for q in uv])); o["uv"] = 1; return o


def bouche_v2():
    """Teeth, gums and tongue in two meshes, skull and jaw."""
    d = np.load(extremites.CACHE("bouche")); bas = d["bas"][d["f"]].mean(1) > .5; out = []
    for k, os_ in ((~bas, "head"), (bas, "jaw")):
        u, i = np.unique(d["f"][k], return_inverse=True); out.append((piece("bouche_" + os_, d["v"][u] + YEUX, i.reshape(-1, 3), d["uv"][k], "teryel_bouche"), os_))
    return out


def assembler():
    peau_v2.buste(BONES, YEUX); reset(); room("teryel"); matieres(); arma = rig(); parts = []
    h, bs, W = tete(); chair(h, "teryel_tete"); W = alleger(h, W, 80000, lambda x: ss(.055 - (x[:, 1] - YEUX[1]), 0, .03) * ss(x[:, 2] - YEUX[2], -.17, -.13) * (1 - ss(x[:, 2] - YEUX[2], .085, .105))); skin(h, bs, arma, W=W); parts.append(h)
    for o, b in yeux() + bouche_v2():
        skin(o, None, arma, rigid=b); parts.append(o)
    for n in "LR":
        a, bs, W, nails, br = arm(n); chair(a, "teryel_main")
        for b in [q for q, _ in nails] + br:
            bpy.data.objects.remove(b)
        v = np.empty(len(a.data.vertices) * 3, np.float32); a.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); f = np.array([p.vertices for p in a.data.polygons])
        for b, (vo, fo, uo) in extremites.griffes(v, f, BONES, n):
            o = piece("ongle_" + b, vo, fo, uo, "teryel_ongles"); skin(o, None, arma, rigid=b); parts.append(o)
        for b in poignets(v.astype(np.float64), n):
            skin(b, None, arma, rigid="fore" + n); parts.append(b)
        W = alleger(a, W, 21500, lambda x: 1 - ss(x[:, 2], .74, .84)); skin(a, bs, arma, W=W); parts.append(a)
    d = np.load(extremites.CACHE("pieds")); j = piece("jambes", d["v"], d["f"], d["uv"], "teryel_pied"); chair(j, "teryel_pied"); skin(j, [str(q) for q in d["noms"]], arma, W=d["W"]); parts.append(j)
    for b, (vo, fo, uo) in extremites.ongles_pieds(d["v"], d["f"]):
        o = piece("ongle_pied", vo, fo, uo, "teryel_ongles"); skin(o, None, arma, rigid=b); parts.append(o)
    for o, bs, W in vetements():
        skin(o, bs, arma, W=W); parts.append(o)
    tri = {}
    for p in parts:
        p.data.calc_loop_triangles(); k = p.name.split(".")[0].split("_f")[0]; tri[k] = tri.get(k, 0) + len(p.data.loop_triangles)
    anims(arma); print(tri, sum(tri.values())); h = cheveux_v2(); h.parent = arma; h.parent_type = "BONE"; h.parent_bone = "head"; bpy.context.view_layer.update(); b = arma.data.bones["head"]; h.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); bpy.ops.wm.save_as_mainfile(filepath=BLEND)


def exporter():
    """teryel_v2.glb (one skinned mesh, the four clips), the stolen bracelets apart on the same skeleton, and three grooms: dark hair, grey hair, red wool."""
    M = os.path.join(ROOT, "game/assets/models/"); bpy.ops.wm.open_mainfile(filepath=BLEND)
    for m in bpy.data.materials:
        if m.node_tree:
            nt = m.node_tree; nt.nodes.clear(); nt.links.new(nt.nodes.new("ShaderNodeBsdfPrincipled").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    arma = bpy.data.objects["squelette"]; objs = [o for o in bpy.data.objects if o.type == "MESH"]; vol = [o for o in objs if o.name.startswith("bracelet_vole")]; corps = [o for o in objs if o not in vol]
    for lot, nom in ((corps, "teryel"), (vol, "bracelets_voles")):
        bpy.ops.object.select_all(action="DESELECT")
        for o in lot:
            for k in list(o.data.color_attributes):
                o.data.color_attributes.remove(k)
            o.data.uv_layers[0].name = "UVMap"; o.select_set(True)
        bpy.context.view_layer.objects.active = lot[0]; bpy.ops.object.join(); lot[0].name = lot[0].data.name = nom
        m = [q for q in lot[0].modifiers if q.type == "ARMATURE"]; [lot[0].modifiers.remove(q) for q in m[1:]]
    for nom, o, anim in (("teryel_v2", corps[0], True), ("teryel_v2_bracelets", vol[0], False)):
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arma.select_set(True)
        bpy.ops.export_scene.gltf(filepath=M + nom + ".glb", use_selection=True, export_image_format="NONE", export_apply=False, export_yup=True, export_vertex_color="NONE", export_animations=anim, export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_skins=True, export_def_bones=False)
        print("glb", nom, os.path.getsize(M + nom + ".glb") // 1024, "Ko")
    d = np.load(os.path.join(ROOT, "build/cheveux_v2.npz")); l, p, w, c = d["l"], d["p"], d["w"], d["c"]; b = np.r_[0, np.cumsum(l)]; moy = np.add.reduceat(c, b[:-1], 0) / l[:, None]; rouge = moy[:, 0] > moy[:, 1] * 3; gris = ~rouge & (moy.mean(1) > .062)
    for nom, k in (("teryel_v2_cheveux", ~rouge & ~gris), ("teryel_v2_cheveux_gris", gris), ("teryel_v2_cheveux_laine", rouge)):
        bpy.ops.wm.read_factory_settings(use_empty=True); i = np.concatenate([np.arange(b[j], b[j + 1]) for j in np.nonzero(k)[0]]); h = bpy.data.hair_curves.new("cheveux"); h.add_curves(l[k].tolist()); h.points.foreach_set("position", p[i].ravel()); h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", w[i] * .5); o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o); f = M + nom + ".abc"
        bpy.ops.wm.alembic_export(filepath=f, start=1, end=1, global_scale=100.0); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.alembic_import(filepath=f); o = [q for q in bpy.context.scene.objects if q.type == "CURVES"][0]; print("abc", nom, os.path.getsize(f) // 1024, "Ko, relu :", len(o.data.curves), "brins,", len(o.data.points), "points, couleur moyenne", (moy[k].mean(0) ** (1 / 2.2) * 255).astype(int).tolist())


if __name__ == "__main__":
    if "export" in sys.argv:
        exporter(); sys.exit()
    if "vue" in sys.argv:
        i = sys.argv.index("vue"); vues(sys.argv[i + 1], sys.argv[i + 2].split(","), *( [sys.argv[i + 3], int(sys.argv[i + 4])] if len(sys.argv) > i + 4 else []))
    else:
        assembler()
