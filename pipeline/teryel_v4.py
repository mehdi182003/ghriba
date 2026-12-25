"""Teryel, fourth version: the third one with a new build (carrure.py). Taller, broader, heavy hands; same face, same 52 bones, same movements.

python pipeline/teryel_v4.py corps                 body, hair and light cloth on the new build     -> build/v4/
python pipeline/drape.py simuler|os|tours ...      with TERYEL=4 in the environment
python pipeline/teryel_v4.py                       assembles build/v4/teryel_v4.blend
python pipeline/teryel_v4.py export                writes game/assets/models/teryel_v4*.glb and the three grooms, at their true size
python pipeline/teryel_v4.py planche out.png clip [t0,t1,..] [views]      contact sheet, as in teryel_v3.py
python pipeline/teryel_v4.py repos out.png v1,v2   pictures of the rest pose
"""
import os, sys
os.environ["TERYEL"] = "4"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teryel_v3
from teryel_v3 import *
import carrure

V4 = os.path.join(ROOT, "build/v4"); BLEND4 = os.path.join(V4, "teryel_v4.blend"); os.makedirs(os.path.join(V4, "drape"), exist_ok=True)
teryel_v3.BLEND3 = BLEND4                                                        # the pictures and the export open this one


def poids_robe():
    """The draped dress of the third version and how far each point goes: {piece: (points, moves)}."""
    d = np.load(ROBE); q = {}
    for n, m in (("robe", True), ("fouta", False)):
        bs, W = poids_etoffe(d[n + "_x"], d[n + "_p"], d[n + "_t"], m); q[n] = d[n + "_x"].astype(float), carrure.etoffe(d[n + "_x"].astype(float), d[n + "_t"], bs, W, m)
    x = q["fouta"][0]; X = np.vstack([q["robe"][0], x]); W = np.zeros((len(X), len(bs))); z = ss(X[:, 2], 1.0, 1.16); W[:, 0], W[:, 1] = 1 - z * .5, z * .5; q["ceinture"] = X, carrure.gonfler(X, bs, W) - X; q["collier"] = q["robe"]; return q


def corps():
    """What does not need the assembled body: hair and light cloth."""
    d = dict(np.load(os.path.join(ROOT, "build/cheveux_v2.npz"))); f = lambda x: (lambda y: y + carrure.bosse(y))(carrure.porter("head", x)); d["p"], d["g"], d["w"] = f(d["p"]).astype(np.float32), f(d["g"]).astype(np.float32), d["w"] * 1.0; np.savez_compressed(os.path.join(V4, "cheveux_v2.npz"), **d)
    m = dict(np.load(os.path.join(ROOT, "build/drape/modele.npz"))); X = m["X"]; Q = poids_robe(); Y = carrure.gonfler(X, m["bs"], m["W"]); [Y.__setitem__(m["couche"] == k, carrure.suivre(*Q[n], X[m["couche"] == k])) for k, n in ((0, "robe"), (1, "fouta"))]; l = lambda x: np.linalg.norm(x[m["E"][:, 0]] - x[m["E"][:, 1]], axis=1); lr = lambda x: np.linalg.norm(x[int(m["nv"]):][m["DE"][:, 0]] - x[int(m["nv"]):][m["DE"][:, 1]], axis=1) if m["DE"].max() < int(m["nv"]) else np.linalg.norm(x[m["DE"][:, 0]] - x[m["DE"][:, 1]], axis=1)
    print("indices de la doublure : min", m["DE"].min(), "nv", int(m["nv"])); L0 = l(X); m["L"] = m["L"] * l(Y) / L0; m["DL"] = m["DL"] * lr(Y) / lr(X); m["X"] = Y; np.savez_compressed(os.path.join(V4, "drape/modele.npz"), **m); print("tissu leger : longueurs x %.3f en moyenne" % (l(Y) / L0).mean(), "largeur %.3f -> %.3f m" % (np.ptp(X[:, 0]), np.ptp(Y[:, 0])))


def rig4():
    import teryel
    v = teryel.BONES; teryel.BONES = carrure.os4()
    try:
        return teryel.rig()
    finally:
        teryel.BONES = v


def assembler4(tissu=True):
    """Opens the third version, moves every point to the new build, gives the cloth its new bones and weights."""
    from scipy.spatial import cKDTree
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "build/teryel_v3.blend")); Q = poids_robe(); va = bpy.data.objects["squelette"]; objs = [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups]; plis_ = {}
    for o in objs:
        n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); cle = o.name.split(".")[0].split("_f")[0]
        if cle in Q:
            y = carrure.suivre(*Q[cle], v); plis_[cle] = (o, v, y)
        else:
            g = [q.name for q in o.vertex_groups]; W = np.zeros((n, len(g)))
            for i, q in enumerate(o.data.vertices):
                for e in q.groups:
                    W[i, e.group] = e.weight
            y = carrure.gonfler(v, g, W, dos=not cle.startswith(("jambes", "ongle", "bras", "bracelet", "tresses", "lien")))
        o.data.vertices.foreach_set("co", y.astype(np.float32).ravel()); o.data.update()
    print(sorted({o.name for o in objs})); m0 = [m for m in objs if any(q.type == "ARMATURE" for q in m.modifiers)]; bpy.data.objects.remove(va)
    for a in list(bpy.data.armatures):
        bpy.data.armatures.remove(a)
    if tissu:
        o_ = os_drape(); arma = squelette_v4(o_); m = drape.visible(np.load(os.path.join(drape.D, "modele.npz"))); X, p, W, c = m["X"], m["p"], o_["W"], m["couche"]; noms = FIXES + noms_os(o_); d = np.load(ROBE)
        for cle, (o, v0, v) in plis_.items():
            o.vertex_groups.clear()
            if cle in ("robe", "fouta"):
                k = 0 if cle == "robe" else 1; pf = d[cle + "_p"][cKDTree(d[cle + "_x"]).query(v0)[1]]; s = c == k; F_ = lambda x, r: np.hstack([x, r * .6]); dd, i = cKDTree(F_(X[s], p[s])).query(F_(v, pf), 5); w = 1 / (dd + .004) ** 2; w /= w.sum(1, keepdims=True); w = (W[s][i] * w[..., None]).sum(1); o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); w = adoucir(w, t.reshape(-1, 3), len(v), 3)
            else:
                s = (~m["manche"]) & ((X[:, 2] > .55) if cle == "ceinture" else (c == 0) & (X[:, 2] > 1.2)); dd, i = cKDTree(X[s]).query(v, 24 if cle == "ceinture" else 12); w = 1 / (dd + .02) ** 2; w /= w.sum(1, keepdims=True); w = (W[s][i] * w[..., None]).sum(1)
            for q in list(o.modifiers):
                o.modifiers.remove(q)
            skin(o, noms, arma, W=w)
    else:
        arma = rig4()
    for o in objs:
        for q in [q for q in o.modifiers if q.type == "ARMATURE"]:
            q.object = arma
        o.parent = arma
    h = bpy.data.objects.get("cheveux")
    if h:
        h.parent = None; h.matrix_world = Matrix.Identity(4); h.data.points.foreach_set("position", np.load(os.path.join(V4, "cheveux_v2.npz"))["p"].ravel()); h.data.update_tag()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND4 if tissu else os.path.join(V4, "repos.blend"))


def squelette_v4(o):
    a = rig4(); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
    for n, c, g in zip(noms_os(o), o["centre"], o["groupe"]):
        b = a.data.edit_bones.new(n); b.head = c; b.tail = c + np.array([0, 0, .04]); b.roll = 0; b.parent = a.data.edit_bones["hips" if g == 0 else "armL" if g > 0 else "armR"]
    bpy.ops.object.mode_set(mode="OBJECT"); return a


if __name__ == "__main__":
    if "corps" in sys.argv:
        corps()
    elif "repos" in sys.argv:
        i = sys.argv.index("repos"); f = os.path.join(V4, "repos.blend"); assembler4(False) if "vite" not in sys.argv else None; teryel_v2.BLEND = f; bpy.ops.wm.open_mainfile(filepath=f)
        a = bpy.data.objects["squelette"]; a.animation_data_create(); bpy.ops.wm.save_as_mainfile(filepath=f); vues(sys.argv[i + 1], sys.argv[i + 2].split(","))
    elif "planche" in sys.argv:
        i = sys.argv.index("planche"); r = sys.argv[i + 1:]; planche3(r[0], r[1], [float(k) for k in r[2].split(",")] if len(r) > 2 and r[2] != "-" else None, r[3] if len(r) > 3 else None)
    elif "export" in sys.argv:
        exporter4()
    else:
        assembler4()
