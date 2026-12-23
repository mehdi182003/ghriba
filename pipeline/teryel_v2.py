"""Teryel, second version: same skeleton, same clips, same face; new cloth, skin, hands, feet, jewels and hair.

python pipeline/teryel_v2.py                    builds build/teryel_v2.blend and game/assets/models/teryel_v2.glb
python pipeline/teryel_v2.py vue out.png v1,v2  pictures by torchlight (views below)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teryel import *
import teryel
from robe_v2 import CACHE as ROBE, normales
import robe_peinte, robe_v2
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
            W[:, j] = (1 - m) * (D[:, :3].min(1) / D[:, j]) ** 3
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
        o = join(objs, nom); out.append((o, bs, reporter(o, x, W)))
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


def buste():
    """The validated head, face untouched, with the breastbone kept a little lower so that no gap shows at the neck."""
    import visage
    F_ = visage.F; d = np.load(visage.BASE); v, f, uv, fs = visage.subdivide(d["tete_v"], d["tete_f"], d["tete_uv"].reshape(-1, 4, 2), d["tete_fs"]); p = visage.sculpt(v, f, fs); inner = visage.vmask(len(v), f, fs, visage.BAG + visage.SOCKETS); big, _ = visage.relief(v, False); p += visage.normals(p, f) * (big * 1e-3 * ~inner)[:, None]; k = (v[f][:, :, 2] > -.335).all(1); f, uv, fs = f[k], uv[k], fs[k]; u, i = np.unique(f, return_inverse=True); v, p, f = v[u], p[u], i.reshape(-1, 4)
    e = np.concatenate([np.stack([f[:, k], f[:, (k + 1) % 4], np.arange(len(f)), np.full(len(f), k)], 1) for k in range(4)]); q = np.sort(e[:, :2], 1); _, inv, nb = np.unique(q, axis=0, return_inverse=True, return_counts=True); e = e[(nb[inv.ravel()] == 1) & (v[e[:, 0], 2] < -.20)]; ids = np.unique(e[:, :2]); L = [p]; Lv = [v]; Fc, Fu, n0 = [f], [uv], len(v); prec = {int(a): int(a) for a in ids}
    for r in range(4):                                                         # the edge of the bust turned down under the dress
        c = np.array([0, .035, 0]); t = (r + 1) / 4; bas = p[ids] + [0, 0, -.075 * t] + (c - p[ids]) * [1, 1, 0] * .05 * t; L.append(bas); Lv.append(v[ids] + [0, 0, -.075 * t]); neuf = {int(a): n0 + r * len(ids) + j for j, a in enumerate(ids)}; Fc.append(np.array([[prec[b], prec[a], neuf[a], neuf[b]] for a, b in e[:, :2].tolist()])); Fu.append(np.stack([uv[e[:, 2], (e[:, 3] + 1) % 4], uv[e[:, 2], e[:, 3]], uv[e[:, 2], e[:, 3]], uv[e[:, 2], (e[:, 3] + 1) % 4]], 1)); prec = neuf
    v, p, f, uv = np.vstack(Lv).astype(F_), np.vstack(L).astype(F_), np.vstack(Fc), np.vstack(Fu); fs = np.r_[fs, np.full(len(f) - len(fs), fs[e[0, 2]])]; visage._T = v, p, f, uv, fs; return visage._T


def cheveux_v2():
    """Strands as a curves object, for the pictures and for the Alembic file."""
    d = np.load(os.path.join(ROOT, "build/cheveux_v2.npz")); h = bpy.data.hair_curves.new("cheveux"); h.add_curves(d["l"].tolist()); h.points.foreach_set("position", d["p"].ravel()); h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", d["w"] * .5); c = d["c"] * (.55 + .45 * d["o"][:, None])
    h.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.hstack([c, np.ones((len(c), 1), np.float32)]).astype(np.float32).ravel()); o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("cheveux"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .34; b.inputs["Specular IOR Level"].default_value = .6; t = nt.nodes.new("ShaderNodeAttribute"); t.attribute_name = "Col"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); h.materials.append(m); return o


# ---------------------------------------------------------------- pictures
VUES = dict(corps=((.9, -3.9, 1.35), (0, 0, 1.02), 62), face=((.10, -1.05, 1.80), (0, -.16, 1.76), 58), buste=((-.55, -1.75, 1.55), (0, -.05, 1.42), 58), main=((.85, -.95, .85), (.32, -.12, .66), 60), taille=((.55, -1.5, 1.2), (.02, 0, 1.02), 62), bas=((-.6, -1.6, .55), (0, 0, .30), 58),
            dos=((-1.5, 3.7, 1.5), (0, 0, 1.02), 62), dosh=((-.8, 1.9, 1.75), (0, 0, 1.40), 60), profil=((3.9, -1.2, 1.3), (0, 0, 1.0), 62), pieds=((.35, -.95, .32), (0, -.02, .07), 60), tatou=((.62, -.62, .80), (.33, -.14, .70), 75), couloir=((.25, -5.2, 1.60), (0, 0, 1.15), 40))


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
    bpy.ops.wm.open_mainfile(filepath=BLEND); a = bpy.data.objects["squelette"]
    for t in a.animation_data.nla_tracks:
        t.mute = t.name != clip
    bpy.context.scene.frame_set(image_); res = tuple(int(k) for k in os.environ.get("RES", "640x800").split("x")); ims = []
    for i, v in enumerate(noms):
        scene_vue(v, res, int(os.environ.get("SPP", "24"))); q = out + ".%d.png" % i; bpy.context.scene.render.filepath = os.path.abspath(q); bpy.ops.render.render(write_still=True); ims.append(Image.open(q).convert("RGB")); os.remove(q)
    o = Image.new("RGB", (res[0] * len(ims), res[1])); [o.paste(m, (i * res[0], 0)) for i, m in enumerate(ims)]; o.save(out)


def assembler():
    reset(); room("teryel"); buste(); reset(); matieres(); arma = rig(); parts = []
    h, bs, W = tete(); skin(h, bs, arma, W=W); parts.append(h)
    for o, b in yeux() + bouche():
        skin(o, None, arma, rigid=b); parts.append(o)
    for n in "LR":
        a, bs, W, nails, br = arm(n); skin(a, bs, arma, W=W); parts.append(a)
        for o, b in nails:
            skin(o, None, arma, rigid=b); parts.append(o)
        for b in br:
            bpy.data.objects.remove(b)
        v = np.empty(len(a.data.vertices) * 3, np.float32); a.data.vertices.foreach_get("co", v)
        for b in poignets(v.reshape(-1, 3).astype(np.float64), n):
            skin(b, None, arma, rigid="fore" + n); parts.append(b)
    for o, bs, W in vetements() + peau_nue():
        skin(o, bs, arma, W=W); parts.append(o)
    anims(arma); print({p.name: len(p.data.loop_triangles) or len(p.data.polygons) for p in parts}); cheveux_v2(); bpy.ops.wm.save_as_mainfile(filepath=BLEND)


if __name__ == "__main__":
    if "vue" in sys.argv:
        i = sys.argv.index("vue"); vues(sys.argv[i + 1], sys.argv[i + 2].split(","), *( [sys.argv[i + 3], int(sys.argv[i + 4])] if len(sys.argv) > i + 4 else []))
    else:
        assembler()
