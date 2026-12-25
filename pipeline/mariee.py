"""The bride of the spring, first half: her body in two attitudes and the cloth that really falls on it. The falls are kept in build/drapes.

The body is the CC0 anatomical mannequin already used for Teryel; nobody ever sees it: only what the wet cloth tells of it.
usage: mariee.py loin|pres        computes the falls
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from etoffe import Grille
from drapes import tomber, garder, laisses

A = np.array; PI = math.pi
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "base/humain_cc0.npz")
EPAULE, COUDE, POIGNET, MAIN = A((.172, .030, 1.315)), A((.270, .034, 1.045)), A((.365, -.018, .815)), A((.402, -.050, .700))
COU, TETE = A((0, .010, 1.400)), A((0, -.045, 1.475))
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

VR, VV = 7, dict(loin=7, pres=10)                                                       # versions of the falls kept in build/drapes

POSES = dict(
    # arms hanging in front, hands crossed low, head bowed a little to one side
    loin=dict(coude=((.215, -.030, 1.060), (-.200, -.045, 1.062)), poignet=((.075, -.190, .905), (-.040, -.205, .890)), main=((-.030, -.235, .845), (.060, -.255, .822)), tete=(.30, .10, .08), bouche=0.0),
    # both palms pushed into the cloth, head thrown forward and leaning, mouth open
    pres=dict(coude=((.250, -.110, 1.075), (-.255, -.090, 1.085)), poignet=((.205, -.330, 1.215), (-.165, -.345, 1.250)), main=((.215, -.375, 1.325), (-.150, -.385, 1.365)), tete=(-.10, .24, -.10), bouche=1.0),
)


# sunken eyes and open mouth, on the head at rest: middle, half sizes
CREUX = (((-.0325, -.1300, 1.5150), (.0215, .0190, .0150)), ((.0325, -.1300, 1.5150), (.0215, .0190, .0150)), ((0, -.140, 1.4300), (.0195, .0300, .0210)))


def rot(axe, a):
    x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); c, s = math.cos(a), math.sin(a); return A([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def vers(a, b, pa, pb):
    """Rotation that brings the direction a on b, and the side pa towards pb."""
    def base(d, p):
        d = np.asarray(d, float) / np.linalg.norm(d); p = np.asarray(p, float) - d * (np.asarray(p, float) @ d); p /= np.linalg.norm(p); return np.stack([d, p, np.cross(d, p)], 1)
    return base(b, pb) @ base(a, pa).T


def attitude(pose, creux=False):
    """The mannequin in the attitude asked for: points at rest, points posed, faces, share of the arms, frame of the head. creux: sunken eyes, open mouth."""
    q = POSES[pose]; d = np.load(BASE); v = d["corps_v"].astype(float); fond = np.zeros(len(v), int)
    for k, (c, r_) in enumerate(CREUX[:3 if q["bouche"] else 2] if creux else ()):
        w = (v - A(c)) / A(r_); m = ((w ** 2).sum(1) < 1.15) & (v[:, 1] < c[1] + r_[1] * .8); fond[m] = 1 + (k > 1); v[m, 1] = np.maximum(v[m, 1], c[1] + r_[1] * np.sqrt(np.maximum(0, 1 - np.minimum(1, w[m, 0] ** 2 + w[m, 2] ** 2))) * .92)
    ls, lv = d["corps_ls"], d["corps_lv"]; st = np.r_[0, np.cumsum(ls)[:-1]]; F_ = [lv[a:a + n].tolist() for a, n in zip(st, ls)]
    x, y, z = v.T; out = v.copy(); arm = np.zeros(len(v))
    for k, s in enumerate((1, -1)):                                            # arms: shoulder, elbow, wrist
        m = A((s, 1, 1)); S_, E, W, H = (p * m for p in (EPAULE, COUDE, POIGNET, MAIN)); e, w, h = (A(q[c][k], float) for c in ("coude", "poignet", "main")); xs = x * s; d1 = (E - S_) / np.linalg.norm(E - S_); t1 = (v - S_) @ d1; l1 = np.linalg.norm(E - S_); d2 = (W - E) / np.linalg.norm(W - E); t2 = (v - E) @ d2; l2 = np.linalg.norm(W - E); t3 = (v - W) @ ((H - W) / np.linalg.norm(H - W))
        dehors = xs > np.where(z < 1.235, .155 + (1.235 - z) * .155, .120 + np.clip(1.30 - z, 0, .1) * .4); w1 = smooth(t1, -.055, .045) * dehors * (z < 1.40); w2 = smooth(t2, -.030, .030) * dehors * (t1 > l1 * .7); w3 = smooth(t3, -.022, .018) * dehors * (t2 > l2 * .7); arm = np.maximum(arm, w1)
        e = S_ + (e - S_) / np.linalg.norm(e - S_) * l1; w = e + (w - e) / np.linalg.norm(w - e) * l2; h = w + (h - w); pal = A((-.80 * s, -.45, -.20)) if pose == "pres" else A((-.6 * s, .2, 0)); vis = A((0, -1.0, .10)) if pose == "pres" else A((0, 1.0, .25))       # palms: in the mannequin they face the thighs
        dev = A((0, -1.0, 0)); R1 = vers(E - S_, e - S_, dev, A((-.4 * s, -1, .3)) if pose == "pres" else dev); R3 = vers(H - W, h - w, pal, vis); R2 = vers(W - E, w - e, dev, R3 @ dev * .5 + R1 @ dev * .5); P1 = S_ + (v - S_) @ R1.T; P2 = e + (v - E) @ R2.T; P3 = w + (v - W) @ R3.T
        for P_, a in ((P1, w1), (P2, w2), (P3, w3)):
            out = out * (1 - a[:, None]) + P_ * a[:, None]
    p, r_, l = q["tete"]; R = rot((0, 0, 1), l) @ rot((0, 1, 0), r_) @ rot((1, 0, 0), p); k = smooth(z, 1.375, 1.475)[:, None] * (np.abs(x) < .16)[:, None]; T = COU + (v - COU) @ (rot((1, 0, 0), p * .5) @ rot((0, 1, 0), r_ * .5)).T; T2 = (COU + (TETE - COU) @ (rot((1, 0, 0), p * .5) @ rot((0, 1, 0), r_ * .5)).T) + (v - TETE) @ R.T; k1 = smooth(z, 1.355, 1.42)[:, None] * (np.abs(x) < .12)[:, None]; k2 = smooth(z, 1.42, 1.50)[:, None]
    out = out * (1 - k1) + (T * (1 - k2) + T2 * k2) * k1; tete = lambda c: (COU + (TETE - COU) @ (rot((1, 0, 0), p * .5) @ rot((0, 1, 0), r_ * .5)).T) + (A(c, float) - TETE) @ R.T
    return v, out, F_, arm, fond, tete, R


def corps(pose, bras=True):
    """Points and outward normals of the mannequin in the attitude asked for, dense."""
    import bpy
    v, out, F_, arm, _, tete, R = attitude(pose); x, y, z = v.T
    if not bras:
        F_ = [f for f in F_ if arm[f].max() < .12 and not (np.abs(x[f]).max() > .158 and z[f].min() > 1.10)]; g = np.unique(np.concatenate(F_)); inv = np.zeros(len(out), int); inv[g] = np.arange(len(g)); F_ = [inv[f].tolist() for f in F_]; out = out[g]      # no loose points left
    me = bpy.data.meshes.new("corps"); me.from_pydata(out.tolist(), [], F_); o = bpy.data.objects.new("corps", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SUBSURF"); m.levels = 2; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); n = len(e.vertices); P, N = np.empty(n * 3), np.empty(n * 3); e.vertices.foreach_get("co", P); e.vertices.foreach_get("normal", N); bpy.data.objects.remove(o); return P.reshape(-1, 3), N.reshape(-1, 3), tete, R


def bout_main(pose, k):
    """Middle of a posed hand, fingers included."""
    q = POSES[pose]; w, h = A(q["poignet"][k], float), A(q["main"][k], float); d = h - w; return w + d / np.linalg.norm(d) * .100


def coque(P, N, lo, hi, h):
    """Signed distance to a cloud of oriented points: the plane of the nearest ones near the surface, the distance further away."""
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; n = [len(a) for a in ax]; D = np.full(n, .08, np.float32); t = cKDTree(P)
    for i in range(0, n[0], 16):
        Q = np.stack(np.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing="ij"), -1).reshape(-1, 3); d, k = t.query(Q, k=1, distance_upper_bound=.08, workers=-1); m = np.isfinite(d); s = ((Q[m] - P[k[m]]) * N[k[m]]).sum(1); q = np.full(len(Q), .08); q[m] = np.where(d[m] < h * 1.2, s, np.sign(s) * d[m]); D[i:i + 16] = q.reshape(-1, n[1], n[2])
    return D


def creuser(D, lo, h, c, r):
    """Hollows an ellipsoid out of the solid."""
    i0 = [max(0, int((c[k] - r[k] * 2 - lo[k]) / h)) for k in range(3)]; i1 = [min(D.shape[k], int((c[k] + r[k] * 2 - lo[k]) / h) + 2) for k in range(3)]; s = tuple(slice(a, b) for a, b in zip(i0, i1)); g = np.meshgrid(*[lo[k] + np.arange(i0[k], i1[k]) * h for k in range(3)], indexing="ij"); q = np.sqrt(sum(((g[k] - c[k]) / r[k]) ** 2 for k in range(3))); D[s] = np.maximum(D[s], (1 - q) * min(r)); return D


LO, HI, PAS = (-.46, -.62, -.02), (.46, .42, 1.72), .0062


def volume(pose, robe=None):
    """What the cloth falls on. Without robe: the body without its arms, for the dress. With it: everything, for the veil."""
    P, N, tete, R = corps(pose, robe is not None); q = np.ones(len(P), bool) if robe is not None else P[:, 2] < 1.10; P, N = P[q], N[q]; D = coque(P, N, LO, HI, PAS); g = [LO[k] + np.arange(D.shape[k]) * PAS for k in range(3)]; X, Y, Z = np.meshgrid(*g, indexing="ij", sparse=True)
    if robe is not None:
        for c, r_ in CREUX[:3 if POSES[pose]["bouche"] else 2]:
            D = creuser(D, LO, PAS, tete(c), r_)
        for k in (0, 1):                                                       # stouter hands, the gaps between the fingers half filled: the cloth has to rest on them
            c = bout_main(pose, k); i0 = [max(0, int((c[q] - .16 - LO[q]) / PAS)) for q in range(3)]; b = tuple(slice(q, q + int(.32 / PAS)) for q in i0); Q = np.stack(np.meshgrid(*[g[q][b[q]] for q in range(3)], indexing="ij"), -1)
            d = cKDTree(P[np.linalg.norm(P - c, axis=1) < .30]).query(Q.reshape(-1, 3), workers=-1)[0].reshape(Q.shape[:3]).astype(np.float32); D[b] = np.minimum(D[b], np.where(D[b] < 0, D[b], d) - .0085)
        ch = tete((0, .045, 1.560)); D = np.minimum(D, np.sqrt((X - ch[0]) ** 2 / 1.0 + (Y - ch[1]) ** 2 / 1.15 + (Z - ch[2]) ** 2 / 1.0) - .072)       # hair gathered at the back
        V, NV = robe; q = V[:, 2] < 1.14; V, NV = V[q], NV[q]; D = np.minimum(D, coque(V, NV, LO, HI, PAS) - .003)
    else:                                                                      # bodice: thick layers, nothing shows
        D = np.minimum(D, np.sqrt((X / .175) ** 2 + ((Y + .030) / .130) ** 2 + ((Z - 1.17) / .20) ** 2) * .13 - .13)
    return Grille(D, LO, PAS), tete, R


def onde(th, graine, n):
    """Uneven folds round a body: -1..1, about n of them, never two alike."""
    r = np.random.default_rng(graine); p = r.uniform(0, 6.28, 4); a = th + .10 * np.sin(2 * th + p[0]) + .07 * np.sin(3 * th + p[1]) + .035 * np.sin(5 * th + p[2]); return np.sin(n * a + p[3]) * (.80 + .20 * np.sin(4 * th + p[1]))


def amplitude(rho, L, n):
    """Depth of the folds that hides a length L of cloth in a turn of radius rho."""
    t = np.linspace(0, 2 * PI, 1440); f = np.sin(n * t); g = np.zeros_like(rho); h = np.full_like(rho, .60)
    for _ in range(26):
        m = (g + h) / 2; q = rho[:, None] + m[:, None] * f[None]; l = np.hypot(np.diff(q * np.cos(t), axis=1), np.diff(q * np.sin(t), axis=1)).sum(1); g, h = np.where(l < L, m, g), np.where(l < L, h, m)
    return g


def robe(pose="loin", nu=250, nv=130, graine=3, v=3):
    """Wide dress gathered under the arms, too long: the hem lies on the wet stone. Its rest shape is the wide skirt it starts from."""
    G, _, _ = volume(pose); a = np.linspace(0, 2 * PI, nu + 1) + PI / 2; Z_ = A([1.300, 1.270, 1.10, .95, .60, .25, .055, .022, .020]); R_ = A([.176, .186, .232, .262, .320, .372, .405, .425, .478]); s = np.r_[0, np.cumsum(np.hypot(np.diff(Z_), np.diff(R_)))]; from scipy.interpolate import PchipInterpolator as Q
    l = np.linspace(0, s[-1], nv); z, R = Q(s, Z_)(l), Q(s, R_)(l); am = .004 + .052 * smooth(l, .04, .75) * (1 + .35 * smooth(l, 1.05, 1.4)); q = R[None] + am[None] * onde(a, graine, 17)[:, None]; ex = 1 - .24 * (1 - smooth(l, .15, .6)); X = np.stack([np.cos(a)[:, None] * q * 1.02, np.sin(a)[:, None] * q * ex[None] - .010, np.broadcast_to(z, q.shape) * 1.0], 2); X[-1] = X[0]
    I = np.arange((nu + 1) * nv).reshape(nu + 1, nv); haut = I[:, :3].ravel()
    def couture(s):                                                            # both edges are one seam, at the back
        m = (s.x[I[0]] + s.x[I[-1]]) / 2; s.x[I[0]] = m; s.x[I[-1]] = m
    return tomber(X, None, grille=G, fixes=haut, duree=1.7, raide=1.5e-4, ep=.004, soi=.0075, sous=16, mu=.5, sol=.004, frein=.9955, graine=graine, laisse=laisses(X, haut, 1.03), bavard="robe " + pose, couture=couture)


def sous_le_voile(X, P):
    """Share of the points P that the starting veil already covers: the others would come through."""
    from scipy.spatial import cKDTree as T; a = lambda q: np.stack([np.arctan2(q[:, 1] + .02, q[:, 0]) * .3, q[:, 2]], 1); V = X.reshape(-1, 3); d, i = T(a(V)).query(a(P)); return float((np.hypot(P[:, 0], P[:, 1] + .02) < np.hypot(V[i, 0], V[i, 1] + .02) - .006).mean())


def normales_grille(X):
    n = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); return n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-12)


def voile(pose="loin", nu=300, nv=350, graine=5, v=3):
    """The wedding veil, soaked: thrown over the head, falling to the knees in front and to the heels behind."""
    Rb = garder("robe_" + pose, robe, pose=pose, v=VR); V = np.concatenate([Rb, ]); nn = normales_grille(Rb); c = Rb - A((0, 0, 0)); s_ = np.sign((nn[..., :2] * c[..., :2]).sum(2).mean()); nn = nn * s_; k = 3; from scipy.ndimage import zoom
    Pd = zoom(Rb, (2, 2, 1), order=1).reshape(-1, 3); Nd = zoom(nn, (2, 2, 1), order=1).reshape(-1, 3); G, tete, R = volume(pose, (Pd, Nd)); r = np.random.default_rng(graine); ph = r.uniform(0, 6.28, 6)
    W, av, ar = 1.90, 1.16, 1.34; x = np.linspace(-W / 2, W / 2, nu); y = np.linspace(-av, ar, nv); x_, y_ = np.meshgrid(x, y, indexing="ij"); s = np.hypot(x_, y_); th = np.arctan2(y_, x_); som = tete((0, -.010, 1.6420)); S_ = A([0, .05, .10, .16, .24, .33, .43, .55, .80, 1.3, 1.9]); RR = A([0, .0495, .098, .145, .175, .215, .270, .330, .410, .520, .640]); s0 = np.linspace(0, 1.9, 400); ro = np.interp(s0, S_, RR)
    n = 15; am = amplitude(ro, 2 * PI * s0, n) * smooth(s0, .06, .16); dz = np.sqrt(np.maximum(1 - np.gradient(ro, s0) ** 2, .02)); zz = -np.r_[0, np.cumsum((dz[1:] + dz[:-1]) / 2 * np.diff(s0))]; rho = np.interp(s, s0, ro) + np.interp(s, s0, am) * onde(th, graine, n); z = np.interp(s, s0, zz); av_ = np.clip(-np.sin(th), 0, 1) ** .5; fy = 1 + av_ * (.10 if pose == "loin" else 1.0); k = smooth(s, .2, .6)
    X = np.stack([som[0] * (1 - k) + np.cos(th) * rho, som[1] * (1 - k) - .010 * k + np.sin(th) * rho * (1 + (fy - 1) * (smooth(s, .25, .5) if pose == "loin" else smooth(s, .10, .34))), np.maximum(som[2] + .012 + z, .010 + .03 * (s / 1.9))], 2)
    Pc = corps(pose)[0]; print("mains couvertes au départ :", [round(sous_le_voile(X, Pc[np.linalg.norm(Pc - bout_main(pose, k), axis=1) < .12]), 3) for k in (0, 1)], flush=True)
    Rp = np.stack([x_, y_], 2); I = np.arange(nu * nv).reshape(nu, nv); haut = I[s < .035]; tir = []
    O = tete((0, 0, 0)); mains = [bout_main(pose, k) for k in (0, 1)]; Xf = X.reshape(-1, 3)
    def aspirer(q):                                                            # she breathes in: the cloth goes to her eyes, her nose, into her mouth; it also clings to her hands
        aspirer.k += 1; t = aspirer.k / 960; f = float(smooth(t, 1.10, 1.6))
        if not POSES[pose]["bouche"] or f <= 0:
            return
        l = (q.x - O) @ R; m = (np.abs(l[:, 0]) < .074) & (l[:, 1] < -.045) & (l[:, 2] > 1.385) & (l[:, 2] < 1.600); v_ = np.where(m, .055, 0.0); port = np.where(m, .075, 0.0)
        for c in mains:
            w = ((q.x - c) ** 2).sum(1) < .105 ** 2; v_[w], port[w] = .035, .012
        i = np.nonzero(v_ > 0)[0]; P_ = q.x[i]; d = G(P_); k = (d < port[i]) & (d > .0032); i, P_, d = i[k], P_[k], d[k]
        if len(i):
            h = .004; g_ = np.stack([G(P_ + e) - G(P_ - e) for e in np.eye(3) * h], 1); g_ /= np.linalg.norm(g_, axis=1)[:, None] + 1e-9; q.x[i] -= g_ * np.minimum(v_[i] * f / 960 * 4, np.maximum(d - .0030, 0))[:, None]
    aspirer.k = 0
    fort = 4.6 if POSES[pose]["bouche"] else 1.7
    colle = lambda t: (0.5 * math.sin(t * 5) * math.exp(-((t - 1.0) / .6) ** 2), fort * float(smooth(t, 1.0, 1.7)), 0)      # a breath out of the vault lays it on her face and on her palms
    xx = tomber(X, Rp, grille=G, fixes=haut, tirer=tir, duree=2.7, raide=6e-5, ep=.0030, soi=.0052, sous=16, mu=.55, sol=.004, vent=colle, graine=graine, laisse=laisses(np.dstack([Rp, np.zeros((nu, nv))]), haut, 1.04), bavard="voile " + pose, couture=aspirer); return np.concatenate([xx, G(xx.reshape(-1, 3)).reshape(nu, nv, 1)], 2)


if __name__ == "__main__":
    import time
    for p in [q for q in sys.argv[1:] if q != "robe"]:
        t = time.time(); garder("robe_" + p, robe, pose=p, v=VR); print("robe %s : %.0f s" % (p, time.time() - t), flush=True)
        if "robe" in sys.argv:
            continue
        t = time.time(); garder("voile_" + p, voile, pose=p, v=VV[p]); print("voile %s : %.0f s" % (p, time.time() - t), flush=True)
