"""The bride of the spring: two attitudes, each a dressed body and the soaked veil that fell on it. Never both at once. Origin between her feet, she faces -Y.

usage: objets_mariee.py [mariee_loin] [mariee_pres] [--image] [--res=1000x750] [--spp=24]
       objets_mariee.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
import atelier
from objets_enigmes import *
import mariee as M
import textures_enigmes as TE

AVANT_M = set(ATELIER)
lieu("source")
ICI_M = dict(mariee_loin=(-1.55, 1.30), mariee_pres=(-1.55, 1.30))             # where she stands by default; the game puts her where it likes


def grille(nom, X, mat, UV, ferme=False):
    nu, nv = X.shape[:2]; return make(nom, X.reshape(-1, 3).tolist(), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)], mat, True, [tuple(q) for q in UV.reshape(-1, 2)])


def adoucir(X, k=1):
    for _ in range(k):
        Y = X.copy(); Y[1:-1] = X[1:-1] * .5 + (X[2:] + X[:-2]) * .25; Z_ = Y.copy(); Z_[:, 1:-1] = Y[:, 1:-1] * .5 + (Y[:, 2:] + Y[:, :-2]) * .25; X = Z_
    return X


def amincir(o, tris, angle=80):
    """Thins the cloth, keeping the normals of the full one."""
    o["uv"] = 1; return alleger(o, tris)


def dehors(o, sens):
    """Turns the sheet so that its outside is on the side of sens(point) -> vector."""
    s = sum(p.area * p.normal.dot(Vector(sens(p.center))) for p in o.data.polygons)
    if s < 0:
        o.data.flip_normals()
    return o


def voile_porte(pose, tris):
    x = M.garder("voile_" + pose, M.voile, pose=pose, v=M.VV[pose])[..., :3]; nu, nv = x.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); o = grille("voile", adoucir(x, 1), "voile_noye", np.stack([u, v], 2)); o = dehors(o, lambda c: (c.x, c.y + .02, .3 if c.z > 1.5 else 0))
    if M.POSES[pose]["bouche"]:                                               # hands and face keep their points: nothing may come through once thinned
        C = [M.bout_main(pose, k) for k in (0, 1)]; g = o.vertex_groups.new(name="garder"); X = np.array([q.co for q in o.data.vertices]); w = np.max([1 - np.clip((np.linalg.norm(X - c, axis=1) - .10) / .05, 0, 1) for c in C], 0); [g.add(np.nonzero(np.round(w, 1) == t)[0].tolist(), float(t), "REPLACE") for t in np.unique(np.round(w, 1)) if t > 0]
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; m.vertex_group = "garder"; m.invert_vertex_group = True; m.vertex_group_factor = 1.0; apply(o); o.vertex_groups.clear(); return lisser(o, 80)
    return amincir(o, tris)


def robe_portee(pose, tris):
    x = M.garder("robe_" + pose, M.robe, pose=pose, v=M.VR); nu, nv = x.shape[:2]; T = SIZE["robe_noyee"]; a = np.linalg.norm(np.diff(x, axis=0), axis=2).mean(1); b = np.linalg.norm(np.diff(x, axis=1), axis=2).mean(0); tour_ = np.r_[0, np.cumsum(a)]; tour_ *= round(tour_[-1] / T) * T / tour_[-1]; l = np.r_[0, np.cumsum(b)]; l = l[-1] - l; u, v = np.meshgrid(tour_ / T, l / T, indexing="ij")
    j0 = int(np.argmax(x[..., 2].mean(0) < 1.165)); x, u, v = x[:, j0:], u[:, j0:], v[:, j0:]; x = adoucir(x, 1); x[0] = x[-1] = (x[0] + x[-1]) / 2; o = grille("robe", x, "robe_noyee", np.stack([u, v], 2)); return amincir(dehors(o, lambda c: (c.x, c.y + .01, 0)), tris)


def chair_noyee(pose, tris):
    """What the veil lets guess: head, neck, hands; the sleeves and the top of the dress."""
    v0, v, F_, arm, fond, tete, R = M.attitude(pose, True); z0, x0 = v0[:, 2], np.abs(v0[:, 0]); lon = np.where(arm > .5, 1.0, 0.0); out = []
    manche = lambda f: (arm[f].mean() > .5 and z0[f].mean() > .835) or (arm[f].mean() <= .5 and 1.06 < z0[f].mean() < 1.372)
    peau_ = lambda f: (arm[f].mean() > .5 and z0[f].mean() <= .85) or (arm[f].mean() <= .5 and z0[f].mean() >= 1.360)
    crane = lambda f: z0[f].mean() > 1.445 and (z0[f].mean() > 1.578 or v0[f, 1].mean() > -.052 + .55 * (z0[f].mean() - 1.50)) and x0[f].mean() < .076
    for nom, garde, mat, recul in (("manches", manche, "robe_noyee", -.0004), ("peau", lambda f: peau_(f) and not crane(f), "peau_noyee", -.0022), ("cheveux", lambda f: peau_(f) and crane(f), "cheveux_noyes", -.0004)):
        Q = [f for f in F_ if garde(f)]; g = np.unique(np.concatenate([np.asarray(f) for f in Q])); inv = np.zeros(len(v), int); inv[g] = np.arange(len(g)); o = make(nom, v[g].tolist(), [inv[f].tolist() for f in Q], mat, True)
        if nom == "peau":
            o.data.materials.append(bpy.data.materials.get("noir_use") or material("noir_use"))
            for p, f in zip(o.data.polygons, Q):
                p.material_index = 1 if fond[f].min() > 0 else 0
        for q in o.data.vertices:
            q.co += q.normal * recul
        boxuv(o); o["uv"] = 1
        if nom == "manches":
            for q in o.data.uv_layers.active.data:
                q.uv = (q.uv[0], .55 + .42 * abs((q.uv[1] * 1.3) % 2 - 1))
        out.append(o)
    n = sum(len(o.data.polygons) for o in out) * 2
    for o in out:
        alleger(o, int(tris * len(o.data.polygons) * 2 / n))
    ch = tete((0, .045, 1.560)); c = solide(lambda x, y, z: np.sqrt((x - ch[0]) ** 2 + (y - ch[1]) ** 2 / 1.15 + (z - ch[2]) ** 2) - .068 + .003 * bruit(x * 3, y, z * 3, 40), tuple(ch - .085), tuple(ch + .085), .008, "cheveux_noyes", 500); boxuv(c); out.append(c); return out


def diademe(o, pose):
    """Silver band of a bride, laid over the veil: hinged plates round the brow, coral and enamel, a fringe of drops. It follows the cloth."""
    t = arbre(o); v0, v, _, _, _, tete, R = M.attitude(pose); n = 17; P = []; ha = Vector(R @ np.array((0, 0, 1.0)))
    for k in range(n):
        a = -PI / 2 + (k - (n - 1) / 2) * 2 * PI / 30; c = Vector(tete((0, -.025, 1.572 + .012 * math.cos(a + PI / 2)))); d = Vector(R @ np.array((math.cos(a), math.sin(a) * 1.0, 0))); q = t.ray_cast(c + d * .30, -d); P.append((q[0] if q[0] is not None else c + d * .11, d))
    out = []; r = random.Random(77)
    for k, (p, d) in enumerate(P):
        d2 = (P[min(k + 1, n - 1)][0] - P[max(k - 1, 0)][0]).normalized(); h = ha - d2 * ha.dot(d2); h.normalize(); nor = d2.cross(h).normalized(); nor = nor if nor.dot(d) > 0 else -nor; ecart = max((P[min(k + 1, n - 1)][0] - p).length, (P[max(k - 1, 0)][0] - p).length); w = ecart * .40; gr = k == n // 2; hh = .0155 if gr else .0112; Mx = Matrix((tuple(d2) + (0,), tuple(h) + (0,), tuple(nor) + (0,), (0, 0, 0, 1))).transposed(); Mx = Matrix.Translation(p + nor * .0030) @ Mx
        if Mx.determinant() < 0:
            Mx = Mx @ Matrix.Diagonal((-1, 1, 1, 1))
        C = arrondi([(-w, -hh), (w, -hh), (w, hh * .6), (w * .55, hh), (-w * .55, hh), (-w, hh * .6)], .0018, 2); pl = plaque([C], .0016, .0004, "argent_emaille" if k % 2 == 0 else "argent_use"); cab = [tour(arrondi([(.0046 * (1.35 if gr else 1), 0), (.0045 * (1.35 if gr else 1), .0012), (.0036 * (1.35 if gr else 1), .0019)], .0003, 1), "argent_use", 12, (0, .0005, .0014)), tour([(.0037 * (1.35 if gr else 1), .0012), (.0030 * (1.35 if gr else 1), .0031), (.0016, .0040), (0, .0043)], "corail", 10, (0, .0005, .0014))]; o_ = [pl] + cab
        if k:
            for y in (-hh * .45, hh * .35):
                o_.append(tube([(-w - ecart * .02 + .0016 * math.cos(b), y + .0016 * math.sin(b), .0010 + .0006 * math.sin(b * 2)) for b in np.linspace(0, 2 * PI, 8)], .00042, "argent_use", 4))
        out += poser(o_, M=Mx)
        for s in ((-.5, .5) if not gr else (-.6, 0, .6)):                      # drops: they hang from the plate, down the cloth
            a0 = Mx @ Vector((w * s, -hh + .0012, .0014)); q = t.ray_cast(a0 + nor * .05 - Vector((0, 0, .015)), -nor); b0 = (q[0] + nor * .0022) if q[0] is not None and (q[0] - a0).length < .04 else a0 - Vector((0, 0, .015)); m = a0.lerp(b0, .5) + nor * .0008; out.append(tube([tuple(a0), tuple(m), tuple(b0)], .00045, "argent_use", 4)); g = tour(arrondi([(0, -.0052), (.0021, -.0030), (.0019, 0), (.0008, .0014), (0, .0016)], .0004, 1), "argent_use" if r.random() < .75 else "corail", 8); out += poser([g], M=Matrix.Translation(b0 - Vector((0, 0, .0012))))
    return out


def rentrer(o, voile, pose):
    """Finger by finger, the skin goes back under the cloth it pushes, by just what is missing."""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([q.co.copy() for q in voile.data.vertices], [tuple(q.vertices) for q in voile.data.polygons]); X = np.array([q.co for q in o.data.vertices])
    for k in (0, 1, 0, 1, 0, 1):
        c, w = M.bout_main(pose, k), M.A(M.POSES[pose]["poignet"][k], float); u = (c - w) / np.linalg.norm(c - w); s = np.cross(u, (0, -1, 0)); s /= np.linalg.norm(s); i = np.nonzero(np.linalg.norm(X - c, axis=1) < .16)[0]; d, l = (X[i] - c) @ u, (X[i] - c) @ s; b = np.zeros(len(i))
        for n, p in enumerate(X[i]):
            while b[n] < .09 and any(t.ray_cast(Vector(p - u * b[n]), Vector(r), .3)[0] is None for r in (u, u * .7 + (0, -.7, 0))):
                b[n] += .002
        b[d < -.06] = 0; L = np.linspace(l.min(), l.max(), 60); e = np.array([b[np.abs(l - q) < .011].max(initial=0) for q in L]); e = np.convolve(np.pad(e, 3, "edge"), np.ones(7) / 7, "valid"); e = np.interp(l, L, np.where(e > 0, e * 1.1 + .003, 0)); X[i] -= np.outer(e * np.clip((d + .07) / .08, 0, 1), u); print("main", k, "rentree de %.0f mm au plus" % (e.max() * 1e3))
    o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()); o.data.update()


def elle(pose, tris):
    nom = "mariee_" + pose; x, y = ICI_M[nom]; z = max(float(np.max(sol_s(np.array([x + a]), np.array([y + b])))) for a in (-.3, 0, .3) for b in (-.3, 0, .3)); v = voile_porte(pose, tris); chair = chair_noyee(pose, 6500); [rentrer(q, v, pose) for q in chair if M.POSES[pose]["bouche"] and q.data.materials[0].name.startswith("peau")]; o = [robe_portee(pose, 9000)] + chair + diademe(v, pose); T = Tr(x, y, z)
    return [Piece(nom, poser(o, M=T), "rechange", (x, y, z), son="tissu mouillé", montre=0, note="la mariée de la source, " + dict(loin="immobile, tête penchée", pres="les paumes et le visage contre le voile, bouche ouverte")[pose] + " ; origine entre les pieds, elle regarde vers -Y ; avec " + nom + "_voile, jamais les deux attitudes ensemble"),
            Piece(nom + "_voile", poser([v], M=T), "rechange", (x, y, z), son="tissu mouillé", montre=0, note="son voile trempé, à part : transparent, deux faces, sans collision")]


FOND_M = ("source_sol", "source_massif", "source_facade", "source_voute", "source_murs", "source_tympan", "roche_oeil", "bassin_oeil", "bassin_becs", "bassin_cruches", "eau_source_1", "eau_source_2", "eau_source_3")


@objet((-2.35, .55, -.15), (-.75, 2.10, 1.95), (-1.35, -2.10, 1.45), (-1.52, 1.25, .92), (-2.2, -1.9, 2.0), haut=True, angle=36, fond=FOND_M)
def mariee_loin():
    """She stands and waits, hands crossed, head bent. The veil hides everything; it only drips."""
    return elle("loin", 30000)


@objet((-2.35, .45, -.15), (-.75, 2.25, 1.95), (-1.70, -1.10, 1.50), (-1.54, 1.05, 1.18), (-2.3, -1.0, 2.0), haut=True, angle=36, fond=FOND_M)
def mariee_pres():
    """The same, one step away: both palms and the face pushed into the wet cloth, the mouth breathing it in."""
    return elle("pres", 32000)


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT_M])
