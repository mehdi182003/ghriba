"""Teryel, third version: whole limbs under the dress, bones that carry the cloth, forty movements with the simulated dress baked in.

`python pipeline/teryel_v3.py` assembles build/teryel_v3.blend; `... export` writes game/assets/models/teryel_v3.glb and teryel_v3_bracelets.glb;
`... planche sortie.png clip [t0,t1,..] [vue]` renders a contact sheet with her skin, dress and hair. The face, the 52 bones and the names of the first four clips are those of the validated version.
"""
import sys, os, json, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teryel_v2 import *
import teryel_v2, membres, drape
from squelette import quat, IPS
from acteur import SQ

BLEND3 = os.path.join(ROOT, "build/teryel_v3.blend"); FIXES = drape.FIXES
os_drape = lambda: dict(np.load(os.path.join(drape.D, "os.npz")))


def noms_os(o):
    """Names of the bones that carry the cloth: e_jupe_00.., e_mancheL_00.., e_mancheR_00.."""
    c, out = {}, []
    for g in o["groupe"]:
        k = {0: "jupe", 1: "mancheL", -1: "mancheR"}[int(g)]; out.append("e_%s_%02d" % (k, c.get(k, 0))); c[k] = c.get(k, 0) + 1
    return out


def squelette_v3(o):
    a = rig(); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
    for n, c, g in zip(noms_os(o), o["centre"], o["groupe"]):
        b = a.data.edit_bones.new(n); b.head = c; b.tail = c + np.array([0, 0, .04]); b.roll = 0; b.parent = a.data.edit_bones["hips" if g == 0 else "armL" if g > 0 else "armR"]
    bpy.ops.object.mode_set(mode="OBJECT"); return a


def etoffes_v3(o):
    """Dress, fouta, belt and necklace with the weights learnt from the simulation: [(object, bone names, weights)]."""
    from scipy.spatial import cKDTree
    import parure
    m = drape.visible(np.load(os.path.join(drape.D, "modele.npz"))); X, p, W, c = m["X"], m["p"], o["W"], m["couche"]; noms = FIXES + noms_os(o); out = []; d = np.load(ROBE); sortie = {q[0].name.split(".")[0].split("_f")[0]: q for q in vetements()}; print(list(sortie))
    for nom, k, cle in (("robe", 0, "robe"), ("fouta", 1, "fouta")):
        q = sortie[nom][0]; v = np.empty(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); pf = d[cle + "_p"][cKDTree(d[cle + "_x"]).query(v)[1]]; s = c == k; F_ = lambda x, r: np.hstack([x, r * .6]); dd, i = cKDTree(F_(X[s], p[s])).query(F_(v, pf), 5); w = 1 / (dd + .004) ** 2; w /= w.sum(1, keepdims=True); w = (W[s][i] * w[..., None]).sum(1); q.data.calc_loop_triangles(); t = np.empty(len(q.data.loop_triangles) * 3, np.int32); q.data.loop_triangles.foreach_get("vertices", t); out.append((q, noms, adoucir(w, t.reshape(-1, 3), len(v), 3)))
    for nom in ("ceinture", "collier"):
        q = sortie[nom][0]; v = np.empty(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); s = (~m["manche"]) & ((X[:, 2] > .55) if nom == "ceinture" else (c == 0) & (X[:, 2] > 1.2)); dd, i = cKDTree(X[s]).query(v, 24 if nom == "ceinture" else 12); w = 1 / (dd + .02) ** 2; w /= w.sum(1, keepdims=True); out.append((q, noms, (W[s][i] * w[..., None]).sum(1)))
    return out


def assembler3():
    o_ = os_drape(); peau_v2.buste(BONES, YEUX); reset(); room("teryel"); matieres(); arma = squelette_v3(o_); parts = []
    h, bs, W = tete(); chair(h, "teryel_tete"); W = alleger(h, W, 80000, lambda x: ss(.055 - (x[:, 1] - YEUX[1]), 0, .03) * ss(x[:, 2] - YEUX[2], -.17, -.13) * (1 - ss(x[:, 2] - YEUX[2], .085, .105))); skin(h, bs, arma, W=W); parts.append(h)
    for o, b in yeux() + bouche_v2():
        skin(o, None, arma, rigid=b); parts.append(o)
    db = np.load(extremites.CACHE("bras"))
    for n in "LR":
        a, bs, W, nails, br = arm(n); chair(a, "teryel_main")
        for b in [q for q, _ in nails] + br:
            bpy.data.objects.remove(b)
        v = np.empty(len(a.data.vertices) * 3, np.float32); a.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); f = np.array([p.vertices for p in a.data.polygons])
        for b, (vo, fo, uo) in extremites.griffes(v, f, BONES, n):
            o = piece("ongle_" + b, vo, fo, uo, "teryel_ongles"); skin(o, None, arma, rigid=b); parts.append(o)
        for b in poignets(v.astype(np.float64), n):
            skin(b, None, arma, rigid="fore" + n); parts.append(b)
        o = join(membres.lien_coude(v.astype(np.float64), BONES, n), "lien_coude" + n); skin(o, None, arma, rigid="fore" + n); parts.append(o)
        W = alleger(a, W, 21500, lambda x: 1 - ss(x[:, 2], .74, .84)); skin(a, bs, arma, W=W); parts.append(a)
        s = 1 if n == "L" else -1; f, uv = (db["f"], db["uv"]) if s > 0 else (db["f"][:, ::-1], db["uv"][:, ::-1]); o = piece("haut_bras" + n, db["v"] * [s, 1, 1], f, uv, "teryel_bras"); chair(o, "teryel_bras"); skin(o, [q if s > 0 or q[-1] != "L" else q[:-1] + "R" for q in map(str, db["noms"]) if q[-1] != "R"], arma, W=db["W"][:, [i for i, q in enumerate(db["noms"]) if str(q)[-1] != "R"]]); parts.append(o)
    d = np.load(extremites.CACHE("jambes")); j = piece("jambes", d["v"], d["f"], d["uv"], "teryel_jambe"); chair(j, "teryel_jambe"); skin(j, [str(q) for q in d["noms"]], arma, W=d["W"]); parts.append(j)
    for b, (vo, fo, uo) in extremites.ongles_pieds(d["v"], d["f"]):
        o = piece("ongle_pied", vo, fo, uo, "teryel_ongles"); skin(o, None, arma, rigid=b); parts.append(o)
    for o, bs, W in etoffes_v3(o_):
        skin(o, bs, arma, W=W); parts.append(o)
    tri = {}
    for p in parts:
        p.data.calc_loop_triangles(); k = p.name.split(".")[0].split("_f")[0]; tri[k] = tri.get(k, 0) + len(p.data.loop_triangles)
    print(tri, sum(tri.values())); cheveux_v2(); bpy.ops.wm.save_as_mainfile(filepath=BLEND3)


# ---------------------------------------------------------------- posing without Blender's armature
RETOMBE = dict(s_effondre=None)      # clips whose dress must stay as it fell; the others lean towards rest over their last 0.7 s


def _depuis(q):
    """(w, x, y, z) -> matrix, any shape."""
    w, x, y, z = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


_NEUTRE = {}
def retomber(nom, a, R, t):
    """A clip that ends standing at ease ends with the dress of `attente`, frame 0: movements can follow one another without a jump of the cloth."""
    import mouvements
    if not _NEUTRE:
        b = mouvements.jouer("attente"); q = np.load(os.path.join(drape.D, "tours_attente.npz")); o = os_drape(); _NEUTRE.update(a=b, R=q["R"][0].astype(float), t=q["t"][0].astype(float), c=o["centre"], par=["hips" if g == 0 else "armL" if g > 0 else "armR" for g in o["groupe"]])
    N = _NEUTRE; b = N["a"]; loc = lambda q, i: {j: q.G["hips"][i].T @ (q.P[j][i] - q.P["hips"][i]) for j in SQ.noms}; u, v = loc(a, a.n - 1), loc(b, 0); ec = max(np.linalg.norm(u[j] - v[j]) for j in ("kneeL", "kneeR", "foreL", "foreR", "head") if j in u)
    if a.boucle or RETOMBE.get(nom, 1) is None or ec > .06 and nom not in RETOMBE:
        return R, t
    T = np.arange(a.n) / IPS; t0, t1 = RETOMBE.get(nom, (T[-1] - .75, T[-1] - .04)); k = np.clip((T - t0) / (t1 - t0), 0, 1); k = k * k * (3 - 2 * k); R, t = R.astype(float).copy(), t.astype(float).copy(); fr = np.nonzero(k > 0)[0]
    for j, p in enumerate(N["par"]):
        r0 = b.G[p][0].T @ N["R"][j]; x0 = b.G[p][0].T @ (N["R"][j] @ N["c"][j] + N["t"][j] - b.P[p][0]); G = a.G[p][fr]; Rb = G @ r0; xb = np.einsum("fij,j->fi", G, x0) + a.P[p][fr]; xa = np.einsum("fij,j->fi", R[fr, j], N["c"][j]) + t[fr, j]; qa, qb = quat(R[fr, j]), quat(Rb); qb = qb * np.where((qa * qb).sum(1) < 0, -1, 1)[:, None]; q = qa + (qb - qa) * k[fr][:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True); m = _depuis(q); R[fr, j] = m; t[fr, j] = xa + (xb - xa) * k[fr][:, None] - np.einsum("fij,j->fi", m, N["c"][j])
    print(nom, "robe rendue au repos de %.2f a %.2f s" % (t0, t1)); return R, t


class Clip:
    """One movement: where every bone is on every frame, as (turn, shift) from the rest pose."""
    def __init__(s, nom, cheveux=False, brut=False):
        import mouvements
        s.nom, s.a = nom, mouvements.jouer(nom); s.n = s.a.n; t = np.load(os.path.join(drape.D, "tours_" + nom + ".npz")); s.R, s.t = retomber(nom, s.a, t["R"], t["t"]); s.noms = noms_os(os_drape()); s.ch = None
        if cheveux:
            import chevelure
            f = os.path.join(drape.D, "ch_" + nom + ".npz")
            if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(os.path.join(drape.D, nom + ".npz")):
                np.savez(f, x=chevelure.simuler(s.a))
            s.ch = np.load(f)["x"]
    def os_(s, i):
        D = {b: (s.a.G[b][i], s.a.P[b][i] - s.a.G[b][i] @ SQ.tete[b]) for b in SQ.noms}; D.update({b: (s.R[i, j], s.t[i, j]) for j, b in enumerate(s.noms)}); return D


class Marionnette:
    """The assembled Teryel, put in any pose by moving her points."""
    def __init__(s, ouvrir=True):
        if ouvrir:
            bpy.ops.wm.open_mainfile(filepath=BLEND3)
        s.pieces = []; s.att = None
        for o in [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups]:
            n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); g = [q.name for q in o.vertex_groups]; I, W = np.zeros((n, 4), int), np.zeros((n, 4))
            for i, q in enumerate(o.data.vertices):
                for j, e in enumerate(sorted(q.groups, key=lambda e: -e.weight)[:4]):
                    I[i, j], W[i, j] = e.group, e.weight
            W /= np.maximum(W.sum(1, keepdims=True), 1e-9); s.pieces.append((o, v.reshape(-1, 3).astype(float), g, I, W)); [o.modifiers.remove(q) for q in list(o.modifiers) if q.type == "ARMATURE"]; o.parent = None
        s.cheveux = bpy.data.objects.get("cheveux")
        if s.cheveux:
            s.cheveux.parent = None; s.cheveux.matrix_world = Matrix.Identity(4)
    def poser(s, D, guides=None):
        for o, v, g, I, W in s.pieces:
            R, t = np.stack([D[b][0] for b in g]), np.stack([D[b][1] for b in g]); x = np.zeros_like(v)
            for j in range(4):
                k = np.nonzero(W[:, j] > 0)[0]; b = I[k, j]; x[k] += W[k, j][:, None] * (np.einsum("nij,nj->ni", R[b], v[k]) + t[b])
            o.data.vertices.foreach_set("co", x.astype(np.float32).ravel()); o.data.update()
        if s.cheveux and guides is not None:
            import chevelure
            s.att = s.att or chevelure.attacher(); R, t = D["head"]; s.cheveux.data.points.foreach_set("position", chevelure.meches(s.att, guides, R, R @ SQ.tete["head"] + t).ravel()); s.cheveux.data.update_tag()


def planche3(sortie, nom, temps=None, vue=None):
    from PIL import Image, ImageDraw
    c = Clip(nom, "CHAUVE" not in os.environ); M = Marionnette(); M.cheveux.hide_render = "CHAUVE" in os.environ; temps = temps or [c.n / IPS * k / 5 for k in range(6)]; res = tuple(int(k) for k in os.environ.get("RES", "420x620").split("x")); ims = []; spp = int(os.environ.get("SPP", "10")); az = [float(k) for k in (vue or "25").split(",")]
    bpy.ops.mesh.primitive_plane_add(size=30); sol = bpy.context.object; sm = bpy.data.materials.new("sol"); sm.use_nodes = True; sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.09, .08, .07, 1); sol.data.materials.append(sm)
    for a_ in az:
        for t in temps:
            i = min(int(round(t * IPS)), c.n - 1); D = c.os_(i); M.poser(D, None if c.ch is None else c.ch[i]); b = c.a.P["hips"][i]; k = math.radians(a_); z = float(os.environ.get("HAUT", "1.0")); d = float(os.environ.get("DIST", "4.2")); e = float(os.environ.get("COTE", "0")); ex, ey = b[0] + e * math.cos(k), b[1] + e * math.sin(k); teryel_v2.VUES["_"] = ((ex + d * math.sin(k), ey - d * math.cos(k), z + .35), (ex, ey, z), 45); scene_vue("_", res, spp); q = sortie + ".tmp.png"; bpy.context.scene.render.filepath = os.path.abspath(q); bpy.ops.render.render(write_still=True); im = Image.open(q).convert("RGB"); ImageDraw.Draw(im).text((6, 4), "%s %.2f s" % (nom, t), fill=(255, 220, 90)); ims.append(im); os.remove(q)
    o = Image.new("RGB", (res[0] * len(temps), res[1] * len(az))); [o.paste(m, (i % len(temps) * res[0], i // len(temps) * res[1])) for i, m in enumerate(ims)]; o.save(sortie)


# ---------------------------------------------------------------- glTF
def animations(chemin, clips, k_=1.0):
    """Writes the clips straight into the glb: turns and shifts of every joint, thirty keys a second."""
    b = open(chemin, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:28 + n + struct.unpack("<I", b[20 + n:24 + n])[0]]); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); nodes = J["nodes"]; idx = {q.get("name"): i for i, q in enumerate(nodes)}; par = {c: i for i, q in enumerate(nodes) for c in q.get("children", [])}
    def mat(q):
        M = np.eye(4); x, y, z, w = q.get("rotation", [0, 0, 0, 1]); M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; M[:3, :3] *= np.array(q.get("scale", [1, 1, 1])); M[:3, 3] = q.get("translation", [0, 0, 0]); return M
    def glob(i):
        return (glob(par[i]) if i in par else np.eye(4)) @ mat(nodes[i])
    joints = [j for j in J["skins"][0]["joints"]]; G0 = {j: glob(j) for j in joints}; J["animations"] = []
    def acc(x, typ, bornes=False):
        while len(B) % 4:
            B.append(0)
        x = np.ascontiguousarray(x, np.float32); J["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B.extend(x.tobytes()); a = dict(bufferView=len(J["bufferViews"]) - 1, componentType=5126, count=len(x), type=typ)
        if bornes:
            a.update(min=[float(x.min())], max=[float(x.max())])
        J["accessors"].append(a); return len(J["accessors"]) - 1
    for nom in clips:
        c = Clip(nom); T = c.n; W = {}; te = acc(np.arange(T) / IPS, "SCALAR", True); ch, sa = [], []
        for j in joints:
            q = nodes[j]["name"]; R, t = (c.a.G[q], c.a.P[q] - np.einsum("fij,j->fi", c.a.G[q], SQ.tete[q])) if q in SQ.tete else (c.R[:, c.noms.index(q)].astype(float), c.t[:, c.noms.index(q)].astype(float)); D = np.zeros((T, 4, 4)); D[:, 3, 3] = 1; D[:, :3, :3] = C @ R @ C.T; D[:, :3, 3] = t @ C.T * k_; W[j] = D @ G0[j]
        for j in joints:
            p = par.get(j); L = np.linalg.inv(W[p] if p in W else glob(p) if p is not None else np.eye(4)) @ W[j]; M = L[:, :3, :3] / np.linalg.norm(L[:, :3, :3], axis=1, keepdims=True); q = quat(M); q = q[:, [1, 2, 3, 0]]; s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; tr = L[:, :3, 3]
            for x, typ, voie, bouge in ((q, "VEC4", "rotation", True), (tr, "VEC3", "translation", np.ptp(tr, axis=0).max() > 2e-5)):
                if not bouge:
                    x = x[:1]
                cst = np.ptp(x, axis=0).max() < 1e-6; k = acc(np.repeat(x[:1], 2, 0) if cst else x, typ); sa.append(dict(input=acc([0, (T - 1) / IPS], "SCALAR", True) if cst else te, output=k, interpolation="LINEAR")); ch.append(dict(sampler=len(sa) - 1, target=dict(node=j, path=voie)))
        J["animations"].append(dict(name=nom, channels=ch, samplers=sa))
    while len(B) % 4:
        B.append(0)
    J["buffers"][0]["byteLength"] = len(B); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); open(chemin, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(B), 0x004E4942) + bytes(B)); print(os.path.basename(chemin), len(clips), "clips", len(joints), "os", os.path.getsize(chemin) // 1024, "Ko")


def exporter3():
    import mouvements
    M = os.path.join(ROOT, "game/assets/models/"); bpy.ops.wm.open_mainfile(filepath=BLEND3)
    for m in bpy.data.materials:
        if m.node_tree:
            nt = m.node_tree; nt.nodes.clear(); nt.links.new(nt.nodes.new("ShaderNodeBsdfPrincipled").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    arma = bpy.data.objects["squelette"]; objs = [o for o in bpy.data.objects if o.type == "MESH"]; vol = [o for o in objs if o.name.startswith("bracelet_vole")]
    for lot, nom, f in (([o for o in objs if o not in vol], "teryel", "teryel_v3"), (vol, "bracelets_voles", "teryel_v3_bracelets")):
        bpy.ops.object.select_all(action="DESELECT")
        for o in lot:
            for k in list(o.data.color_attributes):
                o.data.color_attributes.remove(k)
            o.data.uv_layers[0].name = "UVMap"; o.select_set(True)
        bpy.context.view_layer.objects.active = lot[0]; bpy.ops.object.join(); lot[0].name = lot[0].data.name = nom; [lot[0].modifiers.remove(q) for q in [q for q in lot[0].modifiers if q.type == "ARMATURE"][1:]]; bpy.ops.object.select_all(action="DESELECT"); lot[0].select_set(True); arma.select_set(True)
        bpy.ops.export_scene.gltf(filepath=M + f + ".glb", use_selection=True, export_image_format="NONE", export_apply=False, export_yup=True, export_vertex_color="NONE", export_animations=False, export_skins=True, export_def_bones=False); print(f, os.path.getsize(M + f + ".glb") // 1024, "Ko")
    animations(M + "teryel_v3.glb", list(mouvements.CLIPS))


if __name__ == "__main__":
    if "export" in sys.argv:
        exporter3()
    elif "planche" in sys.argv:
        i = sys.argv.index("planche"); r = sys.argv[i + 1:]; planche3(r[0], r[1], [float(k) for k in r[2].split(",")] if len(r) > 2 and r[2] != "-" else None, r[3] if len(r) > 3 else None)
    else:
        assembler3()
