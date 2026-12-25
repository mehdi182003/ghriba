"""Bou Berrak, the weight that sits on sleepers (Algerian tales of the nightmare): squatting on a school desk under a wool blanket. Body, falls of the cloth, flesh.

Frame of a desk (objets_classe.pupitre): x = 0 front edge, he faces -X, y = 0 middle, floor at z = 0. The falls are kept in build/drapes.
usage: berrak.py 1|2|3        computes the fall of one attitude
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from etoffe import Grille
from drapes import tomber, garder, laisses
from mariee import BASE, rot, vers, smooth, coque, COU, TETE, CREUX, COUDE, POIGNET, MAIN

A = np.array; PI = math.pi; VB = {1: 3, 2: 3, 3: 4}
PEN = .055 / .36; LID = lambda x: .738 - np.clip(x - .118, 0, .372) * PEN     # top of the desk
# head: middle and tilt (nod, lean); lean: how far the back goes forward; main: the hand that leaves the edge (None: both hold it)
POSES = {1: dict(tete=(-.05, 0, 1.560), hoche=.75, penche=.05, avance=0.0, main=None, bouche=0),
         2: dict(tete=(-.10, .02, 1.640), hoche=.18, penche=-.32, avance=.03, main=None, bouche=0),
         3: dict(tete=(-.25, -.02, 1.610), hoche=-.12, penche=.16, avance=.12, main=((-.42, .30, 1.08), (-.62, .24, 1.13)), bouche=1)}
ET = 1.32                                                      # head and hands against the mannequin's

LO, HI, PAS = (-.75, -.98, -.02), (1.42, .98, 2.02), .010


def capsule(X, Y, Z, a, b, ra, rb):
    a, b = A(a, float), A(b, float); d = b - a; l = d @ d; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / l, 0, 1); return np.sqrt((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)


def ell(X, Y, Z, c, r):
    k = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2); return (k - 1) * min(r)


def union(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def epaule(p, s):
    return A((.17 - p["avance"] * 1.2, s * .345, 1.475 - p["avance"] * .3))


def poignets(p):
    """Wrist, direction of the fingers, side of the palm, for each hand."""
    q = [(A((.075, s * .285, .803)), A((-1, -s * .10, -.06)), A((0, 0, -1))) for s in (1, -1)]
    if p["main"]:
        w, h = A(p["main"][0]), A(p["main"][1]); d = (h - w) / np.linalg.norm(h - w); q[0] = (w, d, A((-.25, -.35, -1)))
    return q


def coudes(p):
    c = []
    for s, (w, d, n) in zip((1, -1), poignets(p)):
        e = epaule(p, s); m = (e + w) / 2; c.append(m + A((.05, s * .115, -.05)))
    return c


def corps(X, Y, Z, k_=1.0, tete=True, bras=True):
    """Distance to the squatting body; feet flat on the lid, knees by the ears, a back like a sack."""
    p = POSES[corps.pose]; a = p["avance"]; D = ell(X, Y, Z, (.40, 0, .95), (.215, .235, .165)); D = union(D, ell(X, Y, Z, (.33 - a * .5, 0, 1.24), (.265, .325, .330)), .12); D = union(D, ell(X, Y, Z, (.36 - a, 0, 1.52 - a * .2), (.250, .300, .225)), .12); D = union(D, ell(X, Y, Z, (.46 - a * .7, .03, 1.60 - a * .3), (.150, .190, .150)), .10)
    for s in (1, -1):
        c, g, h = (.305, s * .205, .765), (.035, s * .330, 1.115), (.385, s * .150, .955); D = union(D, capsule(X, Y, Z, c, g, .050, .074), .03); D = union(D, capsule(X, Y, Z, g, h, .082, .128), .05); e = epaule(p, s); D = union(D, ell(X, Y, Z, e, (.105, .115, .110)), .09)
        if bras:
            w = poignets(p)[0 if s > 0 else 1][0]; k = coudes(p)[0 if s > 0 else 1]; D = union(D, capsule(X, Y, Z, e, k, .082, .060), .04); D = union(D, capsule(X, Y, Z, k, w, .058, .034), .02)
    if tete:
        t = A(p["tete"]); D = union(D, capsule(X, Y, Z, tuple(t + A((.07, 0, -.05))), (.22 - a, 0, 1.50), .085, .13), .05); c = repere_tete(p)[0]((0, .018, 1.352)); D = union(D, ell(X, Y, Z, tuple(c), (.118, .128, .046)), .03)
    return D


corps.pose = 1


def repere_tete(p):
    """Maps the mannequin's head (facing -Y) to his (facing -X)."""
    R = rot((0, 0, 1), -PI / 2) @ rot((0, 1, 0), p["penche"]) @ rot((1, 0, 0), p["hoche"]); c0 = A((0, -.030, 1.520)); t = A(p["tete"], float); return lambda q: t + (np.asarray(q, float) - c0) * ET @ R.T, R


def affiner(v, F, niv=2):
    """The same surface, smoothly cut finer."""
    import bpy
    g = np.unique(np.concatenate([np.asarray(f) for f in F])); inv = np.zeros(len(v), int); inv[g] = np.arange(len(g)); me = bpy.data.meshes.new("t"); me.from_pydata(v[g].tolist(), [], [inv[f].tolist() for f in F]); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SUBSURF"); m.levels = niv; m.boundary_smooth = "PRESERVE_CORNERS"
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.array([q.co for q in e.vertices], float); Q = [list(q.vertices) for q in e.polygons]; bpy.data.objects.remove(o); return P, Q


def visage(v, F, bouche):
    """A sleeper's face on the mannequin's (rest space, facing -Y): bags, heavy cheeks that slide down, furrows; in the last attitude the jaw hangs. Returns points and the darkness of the mouth and of the nostrils.
    Landmarks of the base: eyes x .033 z 1.535, tip of the nose z 1.503, line of the lips z 1.4656, chin z 1.420."""
    v = v.copy(); x, y, z = v.T; ax = np.abs(x); av = smooth(y, -.055, -.095); trou = ((ax < .027) & (y > -.1340) & (y < -.055) & (z > 1.437) & (z < 1.502)).astype(float); peau = av * (1 - trou); g = lambda cx, cz, sx, sz: np.exp(-((ax - cx) / sx) ** 2 - ((z - cz) / sz) ** 2) * peau; dy = np.zeros(len(v)); dz = np.zeros(len(v)); dx = np.zeros(len(v)); tr = lambda d, l: np.exp(-(d / l) ** 2) * peau
    dy -= .0070 * g(.0345, 1.5140, .0165, .0062); dy += .0034 * tr(z - 1.5055 - .16 * (ax - .034), .0021) * smooth(np.abs(ax - .036), .024, .012); dy += .0020 * tr(z - 1.5225 - .10 * (ax - .034), .0015) * smooth(np.abs(ax - .036), .020, .010)      # bags
    dy -= .0080 * g(.0340, 1.5480, .0200, .0060); dz -= .0050 * g(.0420, 1.5480, .0160, .0080)                                                            # the brow sinks over the eye
    dy -= .0100 * g(.0480, 1.4760, .0220, .0190); dx += np.sign(x) * .0110 * g(.0600, 1.4600, .0240, .0260); dz -= .0100 * g(.0480, 1.4620, .0260, .0200)            # cheeks
    dy += .0055 * tr(ax - .0205 - (1.4960 - z) * .42, .0030) * smooth(np.abs(z - 1.4680), .036, .014)                                                    # fold from the nose to the mouth
    for k, q in enumerate((1.5700, 1.5795, 1.5895, 1.6000)):                                                                                               # furrows of the brow
        dy += (.0025 - .0002 * k) * tr(z - q - .0022 * np.sin(x * 70 + k * 1.7) + .10 * ax ** 1.5, .0017) * smooth(ax, .058, .034)
    dy += .0034 * tr(ax - .0060 - (z - 1.548) * .15, .0017) * smooth(np.abs(z - 1.5520), .012, .004); dx += np.sign(x) * .0060 * g(.0150, 1.4960, .0110, .0100); dy -= .0030 * g(0, 1.4990, .0200, .0110)      # frown, broad nose
    dy += .0026 * tr(ax - .0290 - (1.4640 - z) * .35, .0022) * smooth(np.abs(z - 1.4540), .016, .006); v += np.stack([dx, dy, dz], 1)                          # corners of the mouth
    if bouche:
        N = np.zeros_like(v); Q = np.array([f[:4] for f in F if len(f) == 4]); n_ = np.cross(v[Q[:, 2]] - v[Q[:, 0]], v[Q[:, 3]] - v[Q[:, 1]]); [np.add.at(N, Q[:, k], n_) for k in range(4)]
        zl = np.interp(ax, (0, .0083, .0120, .0148, .0170, .0195, .0212, .0228, .0240), (1.4671, 1.4671, 1.4670, 1.4668, 1.4664, 1.4660, 1.4655, 1.4651, 1.4650)); bas = np.where((np.abs(z - zl) < .0013) & (y < -.125), N[:, 2] > 0, z < zl)               # which lip a point belongs to
        m = np.maximum(bas * np.sqrt(np.clip(1 - (ax / .0232) ** 2, 0, 1)) * smooth(z, 1.40, 1.44), smooth(z, zl - .004, zl - .042) * smooth(ax, .082, .040)) * smooth(y, -.02, -.07); a = m * .42; c = A((0, -.035, 1.4750)); u, w = v[:, 1] - c[1], v[:, 2] - c[2]; v[:, 1] = c[1] + u * np.cos(a) - w * np.sin(a); v[:, 2] = c[2] + u * np.sin(a) + w * np.cos(a); v[:, 0] *= 1 - .10 * m * smooth(ax, .045, .02)
    return v, trou


def paupieres(n=14):
    """Two swollen lids, shut: the lower edge of the upper one lies over the lower one."""
    out = []
    for s in (1, -1):
        V = []; F = []
        for j in range(n + 1):
            for i in range(n * 2 + 1):
                a, b = i / n - 1, j / n * 2 - 1; l = math.sqrt(max(0, 1 - abs(a) ** 2.4)); x = .0325 + a * .0172; h = b * .0118 * (l * .94 + .06); z = 1.5350 + h - .0016 * a; r = min(1, a * a + (h / .0118) ** 2); rim = -.1338 + ((x - .0285) / .020) ** 2 * .0088; li = 1.5310 + .0042 * a * a - .0016 * a; k = .0068 * (1 - r) ** .72; cr = .0024 * math.exp(-((z - li) / .0011) ** 2) * (1 - r) ** .4 - .0012 * math.exp(-((z - li - .0026) / .0018) ** 2) * (1 - r) ** .5; pl = .0010 * math.exp(-((z - 1.5408 + .0030 * a * a) / .0010) ** 2)
                V.append((s * x, rim + .0022 - k + cr + pl, z))
        m = n * 2 + 1; F = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i][::s] for j in range(n) for i in range(n * 2)]; out.append((A(V), F))
    return out


def chair(pose):
    """Head, hands and feet of the mannequin, swollen and set in place: list of (name, points, faces, dark faces)."""
    p = POSES[pose]; d = np.load(BASE); v = d["corps_v"].astype(float); ls, lv = d["corps_ls"], d["corps_lv"]; st = np.r_[0, np.cumsum(ls)[:-1]]; F = [lv[a:a + n].tolist() for a, n in zip(st, ls)]; out = []
    x, y, z = v.T; T, R = repere_tete(p); f_ = [f for f in F if z[f].mean() > 1.352 and np.abs(x[f]).max() < .100]; v1, f_ = affiner(v, f_, 1); v1, n = visage(v1, f_, p["bouche"]); z1 = v1[:, 2]; kk = smooth(z1, 1.46, 1.40); v1[:, 0] *= (1 + .16 * kk) * (1 - .40 * smooth(z1, 1.392, 1.358)); v1[:, 1] = .012 + (v1[:, 1] - .012) * (1 - .40 * smooth(z1, 1.392, 1.358)); v1[:, 1] = np.where(v1[:, 1] < 0, v1[:, 1] * (1 + .10 * kk), v1[:, 1]); out.append(("tete", T(v1), f_, n)); out += [("paupiere", T(P), g_, None) for P, g_ in paupieres()]
    for k, s in enumerate((1, -1)):                                            # hands: forearm, palm, fingers that bend over the edge
        m = A((s, 1, 1)); E, W, H = (q * m for q in (COUDE, POIGNET, MAIN)); w, dirn, pal = poignets(p)[k]; e = coudes(p)[k]; dirn = dirn / np.linalg.norm(dirn); d3 = (H - W) / np.linalg.norm(H - W); pal0 = A((-.80 * s, -.45, -.20)); pal0 -= d3 * (pal0 @ d3); pal0 /= np.linalg.norm(pal0); pal = pal - dirn * (pal @ dirn); pal /= np.linalg.norm(pal); lat0 = np.cross(d3, pal0); lat = np.cross(dirn, pal)
        q = v - W; t, n, l = q @ d3 * ET, q @ pal0 * ET, q @ lat0 * ET; ouv = 0 if not (p["main"] and k == 0) else 1; t0, L_, th = (.128, .085, 1.45) if not ouv else (.120, .150, .55); u = np.clip((t - t0) / L_, 0, 1); a = u * th; r_ = L_ / th; c_t = np.where(t < t0, t, t0 + r_ * np.sin(a) + np.maximum(t - t0 - L_, 0) * math.cos(th)); c_n = np.where(t < t0, 0, r_ * (1 - np.cos(a)) + np.maximum(t - t0 - L_, 0) * math.sin(th))
        P3 = w + (c_t - n * np.sin(a))[:, None] * dirn + (c_n + n * np.cos(a))[:, None] * pal + l[:, None] * lat; d2 = (W - E) / np.linalg.norm(W - E); b2 = (w - e) / np.linalg.norm(w - e); R2 = vers(d2, b2, pal0, pal); P2 = w + (v - W) * (1 + (ET - 1) * smooth(q @ d2, -.20, -.02))[:, None] @ R2.T; w3 = smooth(q @ d3, -.022, .018)[:, None]; P = P2 * (1 - w3) + P3 * w3
        g_ = [f for f in F if x[f].min() * s > .16 and z[f].max() < 1.02 and (x[f].mean() * s) > .22]; out.append(("main_%s" % "dg"[k], P, g_, None))
    for k, s in enumerate((1, -1)):                                            # feet
        R_ = rot((0, 0, 1), -PI / 2 + s * -.16); c0 = A((s * .095, .02, 0)); q = (v - c0) @ R_.T * 1.28; q = q @ rot((0, 1, 0), PEN).T; P = q + A((.24, s * .205, 0)); P[:, 2] += LID(.24) + .003; g_ = [f for f in F if x[f].mean() * s > 0 and z[f].max() < .20 and np.abs(x[f]).max() < .30]; out.append(("pied_%s" % "dg"[k], P, g_, None))
    return out


def volume(pose):
    """What the cloth falls on: the body, its hands and its head, the desk under it."""
    corps.pose = pose; g = [np.arange(a, b, PAS, dtype=np.float32) for a, b in zip(LO, HI)]; X, Y, Z = np.meshgrid(*g, indexing="ij", sparse=True); D = corps(X, Y, Z); T, R = repere_tete(POSES[pose]); t = T((0, -.030, 1.545))
    _, P, F_, _ = chair(pose)[0]; N = np.zeros_like(P); Q = np.array([f for f in F_ if len(f) == 4]); n = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); [np.add.at(N, Q[:, k], n) for k in range(4)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    if (N * (P - P.mean(0))).sum() < 0:
        N = -N
    D = np.minimum(D, coque(P, N, LO, HI, PAS)[:D.shape[0], :D.shape[1], :D.shape[2]] - .0035); D = np.minimum(D, ell(X, Y, Z, tuple(T((0, -.045, 1.545))), (.100, .092, .105)))
    for w, d, n in poignets(POSES[pose]):
        d = d / np.linalg.norm(d); D = np.minimum(D, capsule(X, Y, Z, w, w + d * .15, .042, .050))
    B = lambda x0, x1, y0, y1, z0, z1: np.maximum(np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)), np.maximum(z0 - Z, Z - z1))
    D = np.minimum(D, np.maximum(B(-.012, .495, -.60, .60, .57, 2), Z - np.where(X < .118, .738, .738 - (X - .118) * PEN) - .004)); D = np.minimum(D, B(.655, .945, -.608, .608, .43, .472)); D = np.minimum(D, B(.922, .984, -.612, .612, .10, .758))
    return Grille(D.astype(np.float32), LO, PAS)


def couverture(pose=1, graine=4, v=1):
    """A wool blanket thrown over him from the front: its edge falls on his forehead, its corners on the bench and on the floor."""
    G = volume(pose); p = POSES[pose]; t = p["tete"]; h = .0115; y = np.arange(-1.18, 1.18 + h, h); L = 1.84; s = np.arange(0, L + h, h); x_, y_ = np.meshgrid(s, y, indexing="ij"); a = np.abs(y_ - t[1]); av = t[0] - .245 + .022 * np.sin(y_ * 5 + 1) + (.205 - t[0] * .6) * smooth(a, .17, .50); r = np.random.default_rng(graine); q = r.uniform(0, 6.28, 6)
    X = np.stack([av + x_ * (1 - .10 * smooth(a, .15, .46)), y_, np.full_like(x_, t[2] + .235)], 2); cr = repere_tete(p)[0]((0, -.036, 1.6415)); X[..., 2] += .012 * np.sin(x_ * 7 + q[0]) * np.sin(y_ * 6 + q[1]) - .10 * smooth(a, .25, 1.1) - .22 * smooth(X[..., 0], .55, 1.9)
    q_ = X.reshape(-1, 3); i = np.nonzero(np.hypot(q_[:, 0] - cr[0], q_[:, 1] - cr[1]) < .060)[0]; but = q_[i].copy(); d = np.hypot(but[:, 0] - cr[0], but[:, 1] - cr[1]); but[:, 2] = cr[2] + .016 - d * d / .24                       # it stays on the crown of his head
    return tomber(X, None, grille=G, tirer=((i, but, .0, .18),), duree=2.6, raide=3.5e-4, ep=.0055, soi=.0105, sous=14, mu=.60, sol=.004, frein=.996, graine=graine, bavard="couverture %d" % pose)


def tombee(pose):
    return garder("berrak", couverture, pose=pose, v=VB[pose])


if __name__ == "__main__":
    for k in sys.argv[1:]:
        x = tombee(int(k)); print("ok", k, x.shape, x.reshape(-1, 3).min(0).round(3), x.reshape(-1, 3).max(0).round(3))
