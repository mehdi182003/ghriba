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


def pres():
    """The hair for close shots: the same roots and colours, but the greasy locks come apart into single strands, and what hung in front of the face is parted and falls along the cheeks. -> build/v4/cheveux_pres.npz"""
    import acteur
    from scipy.ndimage import gaussian_filter
    d = dict(np.load(os.path.join(V4, "cheveux_v2.npz"))); l, p = d["l"], d["p"].astype(float); b = np.r_[0, np.cumsum(l)]; n = len(l); qui = np.repeat(np.arange(n), l); t = np.concatenate([np.linspace(0, 1, k) for k in l]); r = np.random.default_rng(1989); rouge = (np.add.reduceat(d["c"], b[:-1], 0) / l[:, None]); rouge = rouge[:, 0] > rouge[:, 1] * 3
    V, _, J, W, _, noms = acteur.peau(); dom = np.array(noms)[J[np.arange(len(V)), W.argmax(1)]]; ok = np.isin(dom, ("head", "neck", "chest", "jaw", "spine", "hips", "levre")); v = V[ok]; tete = v[np.isin(dom[ok], ("head",))]; ax = (0, (tete[:, 1].min() + tete[:, 1].max()) / 2 + .012); haut, menton = tete[:, 2].max(), v[dom[ok] == "jaw"][:, 2].min(); print("tete %.3f a %.3f, axe y %.3f" % (menton, haut, ax[1]))
    pol = lambda x: (np.degrees(np.arctan2(x[:, 0], -(x[:, 1] - ax[1]))), np.hypot(x[:, 0], x[:, 1] - ax[1])); a, q = pol(v); NZ, NA = 90, 72; z0, z1 = v[:, 2].min(), haut + .02; iz = lambda z: np.clip((z - z0) / (z1 - z0) * (NZ - 1), 0, NZ - 1); G_ = np.zeros((NZ, NA)); np.maximum.at(G_, (iz(v[:, 2]).round().astype(int), ((a + 180) / 360 * NA).astype(int) % NA), q); G_ = np.where(G_ == 0, np.nan, G_)
    for k in range(NZ):                                                          # holes of the table filled from the neighbours
        m = np.isnan(G_[k]); G_[k] = np.interp(np.arange(NA), np.nonzero(~m)[0], G_[k][~m], period=NA) if (~m).sum() > 6 else G_[k - 1] if k else .1
    G_ = gaussian_filter(G_, (1.0, 1.0), mode=("nearest", "wrap")); from scipy.ndimage import map_coordinates; Rs = lambda a, z: map_coordinates(np.hstack([G_, G_[:, :1]]), [iz(z), ((a + 180) / 360 * NA - .5) % NA], order=1, mode="nearest")
    a, q = pol(p); z = p[:, 2]; raie = 9.0; aa = (a - raie + 180) % 360 - 180; ouvert = 62 * ss(t, .02, .22) * ss(z, menton - .42, menton - .02) + 34 * ss(t, .02, .22) * (1 - ss(z, menton - .42, menton - .02)); folle = r.random(n) < .012; ouvert = ouvert * np.where(folle, .35, 1)[qui]; ouvert = np.where(rouge[qui], 0, ouvert); g = np.where(r.random(n) < .5, 1, -1)[qui]; s = np.where(np.abs(aa) < 1e-3, g, np.sign(aa)); a2 = s * (ouvert + np.abs(aa) * (1 - ouvert / 180)) + raie * (1 - 0 * t)
    q2 = np.maximum(Rs(a2, z) + np.maximum(q - Rs(a, z), 0) * .75, Rs(a2, z) + .0025 * np.minimum(t * 12, 1)); k = ss(t, 0, .10) * ~rouge[qui]; a3, q3 = a + ((a2 - a + 180) % 360 - 180) * k, q + (q2 - q) * k; x = np.stack([q3 * np.sin(np.radians(a3)), ax[1] - q3 * np.cos(np.radians(a3)), z], 1)
    e = r.normal(0, 1, (n, 3))[qui]; f1, f2, f3 = r.uniform(3, 9, n)[qui], r.uniform(9, 22, n)[qui], r.uniform(0, 6.28, (n, 2))[qui]; u = r.normal(0, 1, (n, 3))[qui]; am = np.where(rouge[qui], 0, 1) * ss(t, .04, .5); x += e * (.0052 * am + .0050 * am * t)[:, None] * (1, 1, .4) + u * (np.sin(f1 * t * 2 + f3[:, 0]) * .0022 * am + np.sin(f2 * t * 2 + f3[:, 1]) * .0008 * am)[:, None]
    # never combed: a third stays glued in thin rat tails, a tenth wanders on its own, and felted knots hold a few of them
    from scipy.spatial import cKDTree
    mi = b[:-1] + (l * .45).astype(int); ch = np.nonzero(~rouge)[0]; tetes = r.choice(ch, 420, replace=False); dist, w_ = cKDTree(x[mi[tetes]] * (1, 1, .35)).query(x[mi] * (1, 1, .35)); colle = np.where(rouge | (r.random(n) > .40) | (dist > .03), 0, r.uniform(.55, .92, n)); T_ = np.linspace(0, 1, 48); chef = np.stack([np.stack([np.interp(T_, np.linspace(0, 1, l[i]), x[b[i]:b[i] + l[i], k]) for k in range(3)], 1) for i in tetes]); u_ = t * 47; i0 = np.minimum(u_.astype(int), 46); fr = (u_ - i0)[:, None]; c_ = chef[w_[qui], i0] * (1 - fr) + chef[w_[qui], i0 + 1] * fr; m_ = (colle[qui] * ss(t, .12, .55))[:, None]; x = x * (1 - m_) + c_ * m_
    seul = ((r.random(n) < .11) & ~rouge)[qui]; v_ = r.normal(0, 1, (n, 3))[qui]; x += (v_ * (.020 * ss(t, .10, 1.0))[:, None] + np.stack([np.sin(f2 * t * 2.2 + f3[:, 0]), np.cos(f2 * t * 1.7 + f3[:, 1]), 0 * t], 1) * (.0060 * ss(t, .1, .5))[:, None]) * seul[:, None]
    for i in r.choice(tetes, 26, replace=False):                                  # the knots
        o_ = x[b[i] + int(l[i] * r.uniform(.35, .7))]; dd = np.linalg.norm((x - o_) * (1, 1, .8), axis=1); k = np.exp(-(dd / .020) ** 2) * ~rouge[qui]; x += ((o_ - x) * .62 + r.normal(0, .0028, x.shape)) * k[:, None]
    a, q = pol(x); lim = Rs(a, x[:, 2]) + .0015; c = np.where((q < lim) & (t > .06) & ~rouge[qui], lim / np.maximum(q, 1e-4), 1); x[:, 0] *= c; x[:, 1] = ax[1] + (x[:, 1] - ax[1]) * c
    for _ in range(2):                                                           # each strand keeps an even flow
        y = x.copy(); m = (t > 0) & (t < 1); i = np.nonzero(m)[0]; y[i] = x[i] * .5 + (x[i - 1] + x[i + 1]) * .25; x = np.where((t > .03)[:, None], y, x)
    garde = np.minimum(l, np.maximum(6, (l * np.where(rouge, 1, np.where(r.random(n) < .14, r.uniform(.12, .55, n), np.clip(r.normal(.92, .13, n), .35, 1)))).astype(int))); w = d["w"] * np.where(rouge[qui], 1, .62) * (1 - .35 * t); m = (np.arange(len(p)) - np.repeat(b[:-1], l)) < np.repeat(garde, l); out = dict(d); out.update(p=x[m].astype(np.float32), l=garde.astype(np.int32), w=w[m].astype(np.float32), c=d["c"][m], o=d["o"][m]); np.savez_compressed(os.path.join(V4, "cheveux_pres.npz"), **out)
    f = lambda y: (lambda a, q, z: ((np.abs(a) < 40) & (z > menton + .01) & (z < haut - .075)).mean() * 100)(*pol(y), y[:, 2]); print("points devant le visage : %.1f %% -> %.1f %%" % (f(p), f(x)), n, "brins")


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


def endroit(o):
    """Closed pieces (eyes, nails, beads) whose faces look inwards are turned over: Unreal only draws the outside. Returns how many."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); vu = set(); n = 0
    for f in b.faces:
        if f.index in vu:
            continue
        pile, lot = [f], []; vu.add(f.index)
        while pile:
            q = pile.pop(); lot.append(q)
            for e in q.edges:
                for r in e.link_faces:
                    if r.index not in vu:
                        vu.add(r.index); pile.append(r)
        cle = lambda w: tuple(round(k, 5) for k in w.co); coupe = {}
        for q in lot:                                                          # edges by position: a seam of the drawing is not a hole
            for e in q.edges:
                k = frozenset((cle(e.verts[0]), cle(e.verts[1]))); coupe[k] = coupe.get(k, 0) + 1
        bord = sum(1 for k, m in coupe.items() if m == 1 and len(k) == 2); c = sum((q.calc_center_median() for q in lot), Vector()) / len(lot); v = sum(q.normal.dot(q.calc_center_median() - c) * q.calc_area() for q in lot)
        if v < 0 and not bord and len(lot) > 8:                                # an open sheet (palate, gum) cannot be judged that way: left as it was made
            bmesh.ops.reverse_faces(b, faces=lot); n += len(lot)
    b.to_mesh(o.data); b.free(); return n


def meches(d, nom, k, M):
    """One groom: centimetres, Y up, widths in centimetres too, which is what Unreal reads."""
    l, p, w = d["l"], d["p"] * carrure.GRANDEUR, d["w"] * carrure.GRANDEUR * 100; b = np.r_[0, np.cumsum(l)]; bpy.ops.wm.read_factory_settings(use_empty=True); i = np.concatenate([np.arange(b[j], b[j + 1]) for j in np.nonzero(k)[0]]); h = bpy.data.hair_curves.new("cheveux"); h.add_curves(l[k].tolist()); h.points.foreach_set("position", p[i].astype(np.float32).ravel()); h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", (w[i] * .5).astype(np.float32)); o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o); f = M + nom + ".abc"
    bpy.ops.wm.alembic_export(filepath=f, start=1, end=1, global_scale=100.0); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.alembic_import(filepath=f); o = [q for q in bpy.context.scene.objects if q.type == "CURVES"][0]; r = np.empty(len(o.data.points), np.float32); a = o.data.attributes.get("radius"); a.data.foreach_get("value", r) if a else None; z = np.empty(len(r) * 3, np.float32); o.data.points.foreach_get("position", z); print("abc", nom, os.path.getsize(f) // 1024, "Ko, relu :", len(o.data.curves), "brins,", len(r), "points, diametre median %.4f cm" % (np.median(r) * 2), "etendue", np.ptp(z.reshape(-1, 3), axis=0).round(2).tolist())


def cheveux4():
    M = os.path.join(ROOT, "game/assets/models/")
    for f, suite in (("cheveux_v2.npz", ""), ("cheveux_pres.npz", "_pres")):
        if not os.path.exists(os.path.join(V4, f)):
            print("absent :", f); continue
        d = dict(np.load(os.path.join(V4, f))); b = np.r_[0, np.cumsum(d["l"])]; moy = np.add.reduceat(d["c"], b[:-1], 0) / d["l"][:, None]; rouge = moy[:, 0] > moy[:, 1] * 3; gris = ~rouge & (moy.mean(1) > .062)
        for nom, k in (("", ~rouge & ~gris), ("_gris", gris), ("_laine", rouge)):
            if k.any() and not (suite and nom == "_laine"):
                meches(d, "teryel_v4_cheveux" + suite + nom, k, M)


def exporter4():
    """The third version's export, at her true size: the root bone carries no scale, everything is told 1.2 times larger."""
    import mouvements
    M = os.path.join(ROOT, "game/assets/models/"); bpy.ops.wm.open_mainfile(filepath=BLEND4)
    for m in bpy.data.materials:
        if m.node_tree:
            nt = m.node_tree; nt.nodes.clear(); nt.links.new(nt.nodes.new("ShaderNodeBsdfPrincipled").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    arma = bpy.data.objects["squelette"]; objs = [o for o in bpy.data.objects if o.type == "MESH"]; vol = [o for o in objs if o.name.startswith("bracelet_vole")]; S_ = Matrix.Scale(carrure.GRANDEUR, 4); arma.data.transform(S_)
    for o in objs:
        r = endroit(o) if not o.name.startswith(("robe", "fouta", "tete", "corps", "bras", "jambe")) else 0; o.data.transform(S_)
        if r:
            print("  retourne :", o.name, r, "faces")
    for lot, nom, f in (([o for o in objs if o not in vol], "teryel", "teryel_v4"), (vol, "bracelets_voles", "teryel_v4_bracelets")):
        bpy.ops.object.select_all(action="DESELECT")
        for o in lot:
            for k in list(o.data.color_attributes):
                o.data.color_attributes.remove(k)
            o.data.uv_layers[0].name = "UVMap"; o.select_set(True)
        bpy.context.view_layer.objects.active = lot[0]; bpy.ops.object.join(); lot[0].name = lot[0].data.name = nom; [lot[0].modifiers.remove(q) for q in [q for q in lot[0].modifiers if q.type == "ARMATURE"][1:]]; bpy.ops.object.select_all(action="DESELECT"); lot[0].select_set(True); arma.select_set(True); v = np.empty(len(lot[0].data.vertices) * 3, np.float32); lot[0].data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        bpy.ops.export_scene.gltf(filepath=M + f + ".glb", use_selection=True, export_image_format="NONE", export_apply=False, export_yup=True, export_vertex_color="NONE", export_animations=False, export_skins=True, export_def_bones=False); print(f, os.path.getsize(M + f + ".glb") // 1024, "Ko, de %s a %s" % (v.min(0).round(3).tolist(), v.max(0).round(3).tolist()))
    animations(M + "teryel_v4.glb", list(mouvements.CLIPS), carrure.GRANDEUR); print("teryel_v4.glb", os.path.getsize(M + "teryel_v4.glb") // 1024, "Ko avec", len(mouvements.CLIPS), "mouvements")


if __name__ == "__main__":
    if "corps" in sys.argv:
        corps()
    elif "repos" in sys.argv:
        i = sys.argv.index("repos"); f = os.path.join(V4, "repos.blend"); assembler4(False) if "vite" not in sys.argv else None; teryel_v2.BLEND = f; bpy.ops.wm.open_mainfile(filepath=f)
        a = bpy.data.objects["squelette"]; a.animation_data_create(); bpy.ops.wm.save_as_mainfile(filepath=f); vues(sys.argv[i + 1], sys.argv[i + 2].split(","))
    elif "planche" in sys.argv:
        i = sys.argv.index("planche"); r = sys.argv[i + 1:]; planche3(r[0], r[1], [float(k) for k in r[2].split(",")] if len(r) > 2 and r[2] != "-" else None, r[3] if len(r) > 3 else None)
    elif "pres" in sys.argv:
        pres()
    elif "cheveux" in sys.argv:
        cheveux4()
    elif "export" in sys.argv:
        exporter4()
    else:
        assembler4()
