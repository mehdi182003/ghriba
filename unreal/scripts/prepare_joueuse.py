"""The player's own body, outside Unreal: arms and hands seen in front of the eyes, the body seen when looking down, her shadow, the torch, their textures and movements.

python unreal/scripts/prepare_joueuse.py [textures] [corps] [gestes]        nothing named: everything -> build/unreal/joueuse/

She is the granddaughter, a young woman of 1989: a hand-knitted wool jumper, jeans, laced ankle boots, a chromed torch with a bulb.
The anatomy is the one Teryel was made from (pipeline/base/humain_cc0.npz, CC0); the clothes are fitted on it here, without Blender. pipeline/ is only read.
Blender axes: metres, she faces -Y, her left is +X, Z up. The arms have their origin between the eyes, the body on the ground.
"""
import json, math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import champ, mains, visage
from champ import noise, cells, ss, srgb, Peau
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
OUT = os.path.join(ROOT, "build/unreal/joueuse"); F = np.float32
A = lambda *a: np.array(a, float)
MIR = np.diag([-1.0, 1, 1])
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ------------------------------------------------------------------ meshes
def finer(v, f, uv, fs):
    """One level of Catmull-Clark on quads; open borders keep their shape. Same call as visage.subdivide, which needs Blender."""
    v = np.asarray(v, float); n, m = len(v), len(f); e = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); E, inv = np.unique(np.sort(e, 1), axis=0, return_inverse=True); inv = inv.reshape(-1, 4); k = np.bincount(inv.ravel(), minlength=len(E))
    c = v[f].mean(1); mid = v[E].mean(1); s = np.zeros((len(E), 3)); np.add.at(s, inv.ravel(), np.repeat(c, 4, 0)); inner = k == 2; ep = np.where(inner[:, None], (mid * 2 + s) / 4, mid)
    val = np.bincount(f.ravel(), minlength=n).astype(float); Q = np.zeros((n, 3)); np.add.at(Q, f.ravel(), np.repeat(c, 4, 0)); ne = np.bincount(E.ravel(), minlength=n).astype(float); R = np.zeros((n, 3)); np.add.at(R, E.ravel(), np.repeat(mid, 2, 0))
    with np.errstate(divide="ignore", invalid="ignore"):
        w = (Q / val[:, None] + 2 * R / ne[:, None] + (val[:, None] - 3) * v) / val[:, None]
    b = E[~inner]; rim = np.zeros(n, bool); rim[b.ravel()] = True; B = np.zeros((n, 3)); np.add.at(B, b.ravel(), np.repeat(v[b].sum(1), 2, 0)); nb = np.bincount(b.ravel(), minlength=n)
    keep = rim & ((nb != 2) | (val == 1)); w = np.where(rim[:, None], (B - v * nb[:, None]) * .125 + v * .75, w); w[keep | (val == 0)] = v[keep | (val == 0)]
    q = np.concatenate([np.stack([f[:, i], n + inv[:, i], np.full(m, 0) + n + len(E) + np.arange(m), n + inv[:, i - 1]], 1) for i in range(4)]); u0 = uv.mean(1)
    u = np.concatenate([np.stack([uv[:, i], (uv[:, i] + uv[:, (i + 1) % 4]) / 2, u0, (uv[:, i] + uv[:, i - 1]) / 2], 1) for i in range(4)])
    return np.vstack([w, ep, c]).astype(F), q.astype(np.int64), u.astype(F), np.tile(fs, 4)


visage.subdivide = mains.subdivide = finer
normals = lambda v, f: visage.normals(np.asarray(v, float), f)


def tidy(v, f, *at):
    """Only what the faces use."""
    u, i = np.unique(f, return_inverse=True); return (v[u], i.reshape(f.shape)) + tuple(a[u] for a in at)


def grid(P, U, close=True):
    """Rings of points (rows, columns, 3) to quads. The last column repeats the first when `close`, so that the texture has its seam; normals are shared across it."""
    r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); N = np.zeros((r, c, 3))
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    if close:
        du[:, 0] = du[:, -1] = (P[:, 1] - P[:, -2]) / 2
    N = unit(np.cross(du, dv)); return P.reshape(-1, 3), f, U.reshape(-1, 2), N.reshape(-1, 3)


# ------------------------------------------------------------------ the anatomy, and her skeleton read from it
class Corps:
    def __init__(s):
        d = np.load(visage.BASE); v, ls, lv, fs = d["corps_v"].astype(float), d["corps_ls"], d["corps_lv"], d["corps_fs"]; q = np.repeat(ls == 4, ls); f, fs = lv[q].reshape(-1, 4), fs[ls == 4]
        s.v, s.f, _, s.fs = finer(v, f, np.zeros((len(f), 4, 2), F), fs); s.v = s.v.astype(float); s.brut = (v, f, fs)
        s.main = mains.source(); J, wr, el = (s.main[4], np.array(s.main[5], float), np.array(s.main[6], float)); sh = A(.165, .010, 1.325)
        s.J = {k: [np.array(p, float) for p in q] for k, q in J.items()}; k = s.J["t"]; cmc = wr + (k[0] - wr) * .42; s.os = dict(armL=(sh, el, None), foreL=(el, wr, "armL"), twL=((el + wr) / 2, wr, "foreL"), handL=(wr, s.J[1][0], "foreL"))
        for i in range(4):
            for j in range(3):
                s.os["f%d%dL" % (i, j)] = (s.J[i][j], s.J[i][j + 1], "f%d%dL" % (i, j - 1) if j else "handL")
        s.os.update(t0L=(cmc, k[1], "handL"), t1L=(k[1], k[2], "t0L"), t2L=(k[2], k[3], "t1L"))
        s.oeil = A(0, -.085, 1.532)
        for n in list(s.os):
            a, b, p = s.os[n]; s.os[n[:-1] + "R"] = (MIR @ a, MIR @ b, p and p[:-1] + "R")
        # below: what looking down shows
        s.bas = dict(hips=(A(0, .010, .90), A(0, 0, 1.02), None), spine=(A(0, 0, 1.02), A(0, .010, 1.17), "hips"), chest=(A(0, .010, 1.17), A(0, .030, 1.36), "spine"), head=(A(0, .030, 1.40), A(0, -.01, 1.60), "chest"))
        for n, m in (("L", np.eye(3)), ("R", MIR)):
            for b, a, e, p in (("thigh", (.090, .010, .86), (.105, .005, .475), "hips"), ("shin", (.105, .005, .475), (.122, .040, .085), "thigh" + n), ("foot", (.122, .040, .085), (.150, -.075, .025), "shin" + n), ("toe", (.150, -.075, .025), (.160, -.130, .015), "foot" + n)):
                s.bas[b + n] = (m @ A(*a), m @ A(*e), p)
            s.bas["arm" + n] = (m @ sh, m @ el, "chest"); s.bas["fore" + n] = (m @ el, m @ wr, "arm" + n)


# ------------------------------------------------------------------ hands
def hand(C):
    """Left hand and wrist: points, quads, UV per corner, normals, weights by bone, and the fields the paint needs."""
    R, f, uv, fs, J, wr, el = C.main; R = R.astype(float); t = mains.seg(R, el, wr)[1]; keep = (t[f] > .87).all(1); f, uv, fs = f[keep], uv[keep], fs[keep]
    nail = np.zeros(len(R)); cnt = np.zeros(len(R)); np.add.at(nail, f.ravel(), np.repeat(np.isin(fs, [79, 75, 71, 67, 83]).astype(float), 4)); np.add.at(cnt, f.ravel(), 1); nail = nail / np.maximum(cnt, 1)
    big, _, k = mains.relief_main(R.astype(F), (J, wr, el)); N = normals(R, f); P = R + N * (big * .16e-3 * (1 - nail))[:, None]        # a hint of tendons and knuckles: the same field makes the old hands of Teryel
    # weights: along its own finger for a phalanx, by nearness for the palm, then smoothed over the skin
    lab = np.full(len(R), -1); groups = [list(g) for g in mains.DOIGTS] + [list(mains.POUCE)]
    for i, g in enumerate(groups):
        lab[f[np.isin(fs, g)].ravel()] = i
    B = [b[:-1] for b in C.os if b.endswith("L")]; col = {b: i for i, b in enumerate(B)}; W = np.zeros((len(R), len(B))); D = np.stack([mains.seg(R, *(np.array(q, float) for q in C.os["%s0L" % ("f%d" % i if i < 4 else "t")][:2]))[0] for i in range(5)], 1)
    near = np.exp(-(D - D.min(1, keepdims=True)) / .0030); near /= near.sum(1, keepdims=True); own = np.eye(6)[lab][:, :5]; near = np.where((lab >= 0)[:, None], own, near); rest = np.ones(len(R))
    for i in range(5):
        n = "f%d" % i if i < 4 else "t"; a = [C.os["%s%dL" % (n, j)] for j in range(3)]; along = lambda q: (R - q[0]) @ unit(q[1] - q[0])
        w0 = ss(along(a[0]), -.012, .010) if i < 4 else ss(along(a[0]), -.006, .034); w1 = ss(along(a[1]), -.0070, .0070) * (lab == i); w2 = ss(along(a[2]), -.0055, .0055) * (lab == i); g = near[:, i]
        W[:, col[n + "2"]] = g * w0 * w1 * w2; W[:, col[n + "1"]] = g * w0 * w1 * (1 - w2); W[:, col[n + "0"]] = g * w0 * (1 - w1); rest = rest - g * w0
    h = ss((R - wr) @ unit(J[1][0] - wr), -.006, .020); W[:, col["hand"]] = rest * h; W[:, col["tw"]] = rest * (1 - h)
    e = np.concatenate([np.stack([f[:, i], f[:, (i + 1) % 4]], 1) for i in range(4)]); from scipy.sparse import coo_matrix
    M = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(R),) * 2).tocsr(); d = np.maximum(np.asarray(M.sum(1)).ravel(), 1)[:, None]
    for _ in range(5):
        W = .5 * W + .5 * (M @ W) / d
    W /= W.sum(1, keepdims=True) + 1e-9
    P, f2, R2, W, nail, cat = tidy(P, f, R, W, nail, np.stack([k["near"], k["fing"].astype(float), k["side"], k["al"], k["vein"]], 1)); return dict(P=P, f=f2, uv=uv, N=normals(P, f2), W=W, B=B, R=R2, nail=nail, cat=cat)


# ------------------------------------------------------------------ clothes: rings around an axis, at the distance the body asks for
def around(pts, C_, X, Y, T, tp, rows, cols, blur):
    """How far the body goes from an axis, per place along it and per angle: the outline a cloth lies on. C_, X, Y: centre and frame per row; T: place of the rows; tp: place of each point."""
    k = np.clip(np.searchsorted(T, tp), 1, len(T) - 1); u = ((tp - T[k - 1]) / (T[k] - T[k - 1]))[:, None]; mix = lambda a: a[k - 1] * (1 - u) + a[k] * u; q = pts - mix(C_); x, y = (q * mix(X)).sum(1), (q * mix(Y)).sum(1); r, th = np.hypot(x, y), np.arctan2(y, x)
    H = np.zeros((rows, cols)); i = np.clip(np.round((tp - T[0]) / (T[-1] - T[0]) * (rows - 1)).astype(int), 0, rows - 1); j = np.round((th / (2 * np.pi)) * cols).astype(int) % cols; np.maximum.at(H, (i, j), r)
    a = np.arange(cols) * 2 * np.pi / cols; known = H > 0; tree = cKDTree(np.stack([np.nonzero(known)[0] / rows * 3, np.cos(a[np.nonzero(known)[1]]), np.sin(a[np.nonzero(known)[1]])], 1)); I, K = np.mgrid[0:rows, 0:cols]
    d, n = tree.query(np.stack([I.ravel() / rows * 3, np.cos(a[K.ravel()]), np.sin(a[K.ravel()])], 1), 5); w = 1 / (d + .02) ** 2; H = ((H[known][n] * w).sum(1) / w.sum(1)).reshape(rows, cols)
    return gaussian_filter(H, blur, mode=("nearest", "wrap"))


def ring(H, C_, X, Y, cols):
    a = np.append(np.arange(cols), 0) * 2 * np.pi / cols; H = np.concatenate([H, H[:, :1]], 1); return C_[:, None] + X[:, None] * (H * np.cos(a))[..., None] + Y[:, None] * (H * np.sin(a))[..., None], a


def tube(H, C_, X, Y, across, length):
    """Points and real-scale UV (metres) of a tube of cloth."""
    P, a = ring(H, C_, X, Y, H.shape[1]); u = np.linspace(0, 1, len(a)) * across; U = np.stack(np.broadcast_arrays(u[None], length[:, None]), -1); return P, U


def plis(shape, q, sd, st, blur=(1.6, 1.2)):
    """Soft folds of a heavy cloth: (swell, ridges 0..1). q: place on the cloth, st: how the ridges lie."""
    big = noise(q, 1.0, sd, 2).reshape(shape); w = q * np.array(st, F); w = w + np.stack([noise(q * .7, 1.0, sd + 5 + i, 2) for i in range(3)], 1) * .55; r = 1 - np.abs(noise(w.astype(F), 1.0, sd + 3, 1).reshape(shape)) * 1.9
    m = ("nearest", "wrap"); return gaussian_filter(big, blur, mode=m), gaussian_filter(np.clip(r, 0, 1) ** 2, blur, mode=m)


def sleeve(C):
    """Left sleeve from the shoulder to the cuff, knitted: (knit part, ribbed cuff)."""
    sh, el, wr = C.os["armL"][0], C.os["armL"][1], C.os["foreL"][1]; l1, l2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el); rows, cols = 120, 56; end = l1 + l2 - .016; T = np.linspace(-.02, end, rows)
    def axe(t):
        t = np.asarray(t)[:, None]; a = np.where(t < l1, sh + (el - sh) * t / l1, el + (wr - el) * (t - l1) / l2); return a
    c = np.stack([gaussian_filter1d(axe(T)[:, i], 3, mode="nearest") for i in range(3)], 1); c[-14:] = axe(T[-14:]); d = unit(np.gradient(c, axis=0)); X = unit(np.cross(d, A(0, 1, 0)) * 1.0); Y = np.cross(d, X)
    arm = (C.v[:, 0] > .150) & (C.v[:, 2] > .80); p = C.v[arm]; p = p[np.minimum(mains.seg(p, sh, el)[0], mains.seg(p, el, wr)[0]) < .056]; tp = np.where((p - el) @ unit(wr - el) > 0, l1 + (p - el) @ unit(wr - el), np.clip((p - sh) @ unit(el - sh), -.02, l1)); ok = (tp > -.02) & (tp < end); H = around(p[ok], c, X, Y, T, tp[ok], rows, cols, (2.5, 1.5))
    s, a = T[:, None], np.arange(cols) * 2 * np.pi / cols; cuff = end - .062; ease = np.interp(T, [0, l1 * .5, l1, cuff - .05, cuff - .012, cuff], [.013, .012, .012, .0135, .0110, .0045])[:, None]
    wrist = np.minimum(H, .034 + 0 * H); H = np.where(s > cuff - .03, H * (1 - ss(s, cuff - .03, cuff)) + (wrist * .55 + H.mean(1, keepdims=True) * .45) * ss(s, cuff - .03, cuff), H)
    q = np.stack(np.broadcast_arrays(np.cos(a) * 1.1, np.sin(a) * 1.1, s * 9), -1).reshape(-1, 3).astype(F); big, rid = plis((rows, cols), q, 11, (.8, .8, 2.2))
    bend = np.exp(-((s - l1) / .075) ** 2); low = np.exp(-((s - cuff + .035) / .040) ** 2); full = 1 - ss(s, cuff - .02, cuff)
    fold = (big * .0055 + (rid - .35) * (.0050 + .0060 * bend + .0050 * low)) * full + np.sin((s - cuff) / .0190 * np.pi + 1.2 * np.sin(a + 1) + big * 2.2) * .0024 * low * full
    H = H + ease + fold; k = np.nonzero(T <= cuff + 1e-6)[0]; r0 = H[k][-1]; X[k[-1]:], Y[k[-1]:] = X[-1], Y[-1]
    k = np.append(k, [k[-1]] * 3); T = T[k] + np.r_[np.zeros(len(k) - 3), .0022, .0030, .0020]; H = H[k]; H[-3:] = r0[None] - np.array([.0022, .0065, .0140])[:, None]; c, X, Y = c[k], X[k], Y[k]; c[-3:] += d[-1] * np.array([.0022, .0030, .0020])[:, None]; fold = fold[k]; k = slice(None); P, U = tube(H, c, X, Y, .27, T); body = (P, U)      # its end is gathered into the cuff
    # the cuff: turned up on itself, a lip at each end, and it goes back inside so that one does not see through
    t = np.linspace(cuff - .014, end + .010, 24); e = np.interp(t, [cuff - .014, cuff - .002, cuff + .004, cuff + .012, end - .008, end + .006, end + .010], [-.0060, -.0010, .0052, .0062, .0058, .0054, .0034]); Hc = np.repeat((r0 * .82 + r0.mean() * .18 - .0045)[None], len(t), 0) * np.interp(t, [cuff, end], [1.0, .975])[:, None] + e[:, None] + noise(np.stack(np.broadcast_arrays(np.cos(a) * 1.5, np.sin(a) * 1.5, t[:, None] * 25), -1).reshape(-1, 3).astype(F), 1.0, 31, 2).reshape(len(t), cols) * .0012
    t2 = np.linspace(end + .009, end - .035, 9); H2 = Hc[-1][None] - np.interp(np.arange(9), [0, 1, 8], [.0012, .0026, .0030])[:, None]; tt = np.r_[t, t2]; HH = np.vstack([Hc, H2]); at = lambda t: (axe(np.minimum(t, l1 + l2)) + unit(wr - el) * np.maximum(t - l1 - l2, 0)[:, None]); n = len(tt); P2, U2 = tube(HH, at(tt), np.repeat(X[-1:], n, 0), np.repeat(Y[-1:], n, 0), .20, np.r_[t, 2 * t[-1] - t2])
    def weights(P, s):
        B = [b[:-1] for b in C.os if b.endswith("L")]; W = np.zeros((len(P), len(B))); i = B.index; k = ss(s, l1 - .055, l1 + .055); r = np.clip((s - l1) / l2, 0, 1) ** 1.1; W[:, i("arm")] = 1 - k; W[:, i("tw")] = k * r; W[:, i("fore")] = k * (1 - r); return W
    out = []
    for (P, U), s, cav in ((body, np.repeat(T[k], cols + 1), None), ((P2, U2), np.repeat(tt, cols + 1), None)):
        v, f, u, N = grid(P, U); out.append(dict(P=v, f=f, uv=u[f], N=N, W=weights(v, s)))
    sh_ = np.concatenate([fold, fold[:, :1]], 1)[k].ravel(); out[0]["C"] = np.stack([ss(sh_, -.008, .003) * .6 + .4, .5 + 0 * sh_, .5 + 0 * sh_, 1 + 0 * sh_], 1); z = np.repeat(tt, cols + 1); out[1]["C"] = np.stack([np.r_[np.ones(len(t) * (cols + 1)), np.repeat(np.linspace(.6, .1, 9), cols + 1)], .5 + 0 * z, .5 + 0 * z, 1 + 0 * z], 1); return out


def jumper(C):
    """The knitted body seen from above: neck to hips, and its ribbed hem."""
    v = C.v; k = (np.abs(v[:, 0]) < np.where(v[:, 2] < 1.12, .205, .180)) & (v[:, 2] > .76) & (v[:, 2] < 1.43); p = v[k]; rows, cols = 96, 88; T = np.linspace(.80, 1.42, rows); c = np.stack([0 * T, np.interp(T, [.8, 1.0, 1.2, 1.42], [.012, .0, .0, .030]), T], 1); X, Y = np.repeat(A(1, 0, 0)[None], rows, 0), np.repeat(A(0, 1, 0)[None], rows, 0)
    H = around(p, c, X, Y, T, np.clip(p[:, 2], .80, 1.42), rows, cols, (3.0, 1.6)); a = np.arange(cols) * 2 * np.pi / cols; s = T[:, None]; hem = .858; q = np.stack(np.broadcast_arrays(np.cos(a) * 1.2, np.sin(a) * 1.2, s * 6), -1).reshape(-1, 3).astype(F); big, rid = plis((rows, cols), q, 51, (1.5, 1.5, .8))
    H = np.maximum(H, gaussian_filter1d(H, 8, axis=0, mode="nearest") - .004); blouse = np.exp(-((s - hem - .035) / .045) ** 2) * .016; fold = big * .007 + (rid - .35) * .011 * ss(s, hem, hem + .06); H = H + .014 + blouse + fold * ss(s, hem - .01, hem + .05); H = np.where(s < hem, H[np.searchsorted(T, hem)][None] - .006 + .003 * np.sin((s - .80) / .058 * np.pi), H)
    W = lambda z: (lambda h, m: np.stack([1 - h, h * (1 - m), h * m], 1))(ss(z, .93, 1.08), ss(z, 1.08, 1.24)); out = []
    for lo, hi, w in ((np.searchsorted(T, hem) - 1, rows, .95), (0, np.searchsorted(T, hem), .95)):
        HH, cc, tt, ff = H[lo:hi], c[lo:hi], T[lo:hi], fold[lo:hi]
        if hi == rows:                                                          # the collar turns in, and nothing is seen through the neck
            HH = np.vstack([HH, HH[-1] * .97, HH[-1] * .90, HH[-1] * .5, HH[-1] * .02]); cc = np.vstack([cc, cc[-1:] + A(0, 0, .004), cc[-1:] + A(0, 0, .001), cc[-1:] - A(0, 0, .035), cc[-1:] - A(0, 0, .045)]); tt = np.r_[tt, tt[-1] + np.array([.004, .010, .05, .09])]; ff = np.vstack([ff, ff[-1:], ff[-1:] * 0 - .05, ff[-1:] * 0 - .05, ff[-1:] * 0 - .05])
        P, U = tube(HH, cc, X[:1].repeat(len(tt), 0), Y[:1].repeat(len(tt), 0), w, tt); v_, f, u, N = grid(P, U); fo = np.concatenate([ff, ff[:, :1]], 1).ravel(); out.append(dict(P=v_, f=f, uv=u[f], N=N, W=W(v_[:, 2]), B=["hips", "spine", "chest"], C=np.stack([ss(fo, -.012, .004) * .6 + .4, .5 + 0 * fo, .5 + 0 * fo, 1 + 0 * fo], 1)))
    return out


def trousers(C):
    """Left leg of the jeans, straight, breaking on the boot."""
    v = C.v; hip, kn, an = C.bas["thighL"][0], C.bas["thighL"][1], C.bas["shinL"][1]; rows, cols = 150, 60; lo, hi = .052, .925; T = np.linspace(lo, hi, rows); ax = lambda z: np.stack([np.interp(z, [an[2], kn[2], hip[2], 1.0], [an[0], kn[0], hip[0], .082]), np.interp(z, [an[2], kn[2], hip[2], 1.0], [an[1] - .004, kn[1], hip[1], .012]), z], 1); c = ax(T); X, Y = np.repeat(A(1, 0, 0)[None], rows, 0), np.repeat(A(0, 1, 0)[None], rows, 0)
    k = (v[:, 0] > .002) & (v[:, 2] > lo) & (v[:, 2] < hi) & ~((np.abs(v[:, 0]) > .20) & (v[:, 2] > .55)); p = v[k]; H = around(p, c, X, Y, T, p[:, 2], rows, cols, (2.0, 1.4)); a = np.arange(cols) * 2 * np.pi / cols; s = T[:, None]
    # below the knee a straight leg hangs from the calf: it never comes back in
    cut = np.interp(T, [lo, .20, .33, .47, .60, .80, hi], [.0800, .0770, .0745, .0735, .0780, .0650, .0])[:, None]; oval = 1 + .09 * np.cos(2 * a + np.pi) * (s < .5); d = H + .007 - cut * oval; H = gaussian_filter(cut * oval + .5 * (d + np.sqrt(d * d + .008 ** 2)), (2.5, .8), mode=("nearest", "wrap")) - .012 * ss(s, .84, .90)
    q = np.stack(np.broadcast_arrays(np.cos(a) * 1.0, np.sin(a) * 1.0, s * 5), -1).reshape(-1, 3).astype(F); big, rid = plis((rows, cols), q, 71, (.6, .6, 2.4)); back, front = .5 + .5 * np.sin(a), .5 - .5 * np.sin(a)
    kneeb = np.exp(-((s - .485) / .055) ** 2); stack = np.exp(-((s - .105) / .055) ** 2); groin = np.exp(-((s - .80) / .05) ** 2) * front
    fold = big * .0060 + (rid - .35) * (.0040 + .0120 * kneeb * back + .0045 * kneeb + .0095 * stack + .0080 * groin) + np.sin((s - lo) / .0240 * np.pi + 1.1 * np.sin(a + .6) + big * 2.4) * .0052 * stack; edge = ss(s, lo, lo + .012); H = H + fold * edge + (1 - edge) * .0015
    H = np.vstack([H[0][None] - .0030, H[0][None] - .0030, H]); T2 = np.r_[lo + .030, lo + .0005, T]; P, U = tube(H, ax(T2), np.repeat(X[:1], rows + 2, 0), np.repeat(Y[:1], rows + 2, 0), .48, T2); v_, f, u, N = grid(P, U); N[:cols + 1] *= -1
    z = v_[:, 2]; kn_ = ss(z, .415, .540); up = ss(z, .775, .935) * (1 - .55 * ss(v_[:, 0], .06, .14) * (1 - ss(z, .84, .95))); W = np.stack([up, kn_ * (1 - up), (1 - kn_) * (1 - up)], 1)
    fo = np.concatenate([fold, fold[:, :1]], 1); fo = np.vstack([fo[:1] * 0, fo[:1] * 0, fo]).ravel(); aa = np.tile(np.append(a, 0), rows + 2); fr = .5 - .5 * np.sin(aa); seam = np.exp(-(np.minimum(np.abs(np.angle(np.exp(1j * aa))), np.abs(np.angle(np.exp(1j * (aa - np.pi))))) / .055) ** 2)
    worn = np.clip(fr ** 2 * (.75 * np.exp(-((z - .66) / .13) ** 2) + .85 * np.exp(-((z - .485) / .06) ** 2)) + ss(fo, .002, .010) * .45 + seam * .25 + np.exp(-((z - lo) / .010) ** 2) * .5, 0, 1); dirt = ss(-z, -.24, -.06) * .8
    return [dict(P=v_, f=f, uv=u[f], N=N, W=W, B=["hips", "thighL", "shinL"], C=np.stack([ss(fo, -.012, .004) * .65 + .35, worn, dirt, 1 + 0 * z], 1))]


def boot(C):
    """Left ankle boot, grown around the bare foot in a small volume: leather, then the sole, then the laces."""
    from skimage.measure import marching_cubes
    from scipy.ndimage import distance_transform_edt, binary_fill_holes
    v = C.v; p = v[(v[:, 0] > .02) & (v[:, 2] < .22)]; an = C.bas["footL"][0]; tip = C.bas["toeL"][1]; d = unit((tip - an) * A(1, 1, 0)); side = A(-d[1], d[0], 0); O = A(an[0], an[1], 0); L = np.stack([(p - O) @ d, (p - O) @ side, p[:, 2]], 1); h = .0032; lo, hi = A(-.115, -.075, -.02), A(.215, .075, .20); n = ((hi - lo) / h).astype(int) + 1; V = np.zeros(n, bool)
    from scipy.spatial import ConvexHull, Delaunay
    y, z = np.meshgrid(lo[1] + h * np.arange(n[1]), lo[2] + h * np.arange(n[2]), indexing="ij"); g = np.stack([y.ravel(), z.ravel()], 1)
    for i in range(n[0]):                                                       # each slice of the foot wrapped tight: no toes
        x = lo[0] + h * i; q = L[(np.abs(L[:, 0] - x) < .008) & (L[:, 2] < .10)][:, 1:]
        if len(q) > 8:
            V[i] |= (Delaunay(q).find_simplex(g) >= 0).reshape(n[1], n[2])
    x, y2 = np.meshgrid(lo[0] + h * np.arange(n[0]), lo[1] + h * np.arange(n[1]), indexing="ij"); g = np.stack([x.ravel(), y2.ravel()], 1)
    for k in range(n[2]):
        z0 = lo[2] + h * k; q = L[(np.abs(L[:, 2] - z0) < .008) & (L[:, 0] < .075)][:, :2]
        if z0 > .06 and len(q) > 8:
            V[:, :, k] |= (Delaunay(q).find_simplex(g) >= 0).reshape(n[0], n[1])
    sd = lambda m: (distance_transform_edt(~m) - distance_transform_edt(m)) * h; X, Y, Z = np.meshgrid(*(lo[i] + h * np.arange(n[i]) for i in range(3)), indexing="ij"); S = gaussian_filter(sd(V), 2.6) - .0065; toe = ss(X, .09, .16); S = S - toe * .0025
    plan = gaussian_filter(np.where((Z > .004) & (Z < .05), S, 9).min(2), 1.5); SO = plan[:, :, None] - .0050; heel = X < -.012; thick = np.where(heel, .030, .0145 + .006 * ss(X, .10, .19)); base = .0 + 0 * X; sole = np.maximum(SO + ss(-X, .0, .1) * .001, np.abs(Z - thick / 2) - thick / 2); gap = np.maximum(np.abs(X - .012) - .024, Z - .0125); sole = np.maximum(sole, -gap)
    up = np.maximum(S, .010 - Z); up = np.maximum(up, Z - .165); out = []; to = lambda q: O + q[:, :1] * d + q[:, 1:2] * side + q[:, 2:] * A(0, 0, 1); BB = ["shinL", "footL", "toeL"]
    toel = (C.bas["toeL"][0] - O) @ d; WW = lambda q: (lambda s, t: np.stack([s, (1 - s) * (1 - t), (1 - s) * t], 1))(ss(q[:, 2], .070, .135) * (1 - ss(q[:, 0], .06, .11)), ss(q[:, 0], toel - .022, toel + .022))
    for vol, name in ((up, "cuir"), (sole, "semelle")):
        q, t, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h)); q = q + lo; e = .0006; N = np.stack(np.gradient(vol, h), -1); N = unit(np.stack([map_coordinates(N[..., i], ((q - lo) / h).T, order=1) for i in range(3)], 1)); c = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t = np.where(((c * N[t].mean(1)).sum(1) < 0)[:, None], t[:, ::-1], t)
        m = np.abs(N[t].mean(1)).argmax(1); ij = np.array([[1, 2], [0, 2], [0, 1]])[m]; uv = np.take_along_axis(q[t], np.repeat(ij[:, None], 3, 1), 2); z = q[:, 2]; ed = np.exp(-((z - .020) / .008) ** 2) * (name == "cuir")
        R3 = np.stack([d, side, A(0, 0, 1)]); worn = np.clip(ss(q[:, 0], .15, .19) * .8 + noise(q.astype(F), 40, 91, 3) * .35 + .1, 0, 1); out.append(dict(P=to(q), f=t, uv=uv, N=N @ R3, W=WW(q), B=BB, mat=name, C=np.stack([1 - .55 * ed, worn, ss(-z, -.075, -.01) * .8, 1 + 0 * z], 1)))
    # laces: five crossings on the instep, and the knot
    top = lambda xx, yy: np.array([lo[2] + h * np.max(np.nonzero(up[int((a - lo[0]) / h), int((b - lo[1]) / h)] < 0)[0]) for a, b in zip(xx, yy)]); pts = []
    for i in range(5):
        x0 = .098 - .0185 * i; w = .014 + .0015 * i
        for sg in (1, -1):
            u = np.linspace(-1, 1, 9); xx, yy = x0 - .009 * u * sg, u * w; pts.append(np.stack([xx, yy, gaussian_filter1d(top(xx, yy), .8, mode="nearest") + .0022 + .0008 * (sg > 0)], 1))
    k = pts[-1][4]
    for sg in (1, -1):
        u = np.linspace(0, 2 * np.pi, 14); pts.append(k + np.stack([-.004 - .004 * np.sin(u) + 0 * u, sg * (.012 - .012 * np.cos(u)), .003 + .003 * np.sin(u) - .006 * (1 - np.cos(u)) / 2], 1)); u = np.linspace(0, 1, 8); pts.append(k + np.stack([.030 * u, sg * (.004 + .020 * u), .002 - .012 * u - .010 * u * u], 1))
    P, f, N, m = [], [], [], 0
    for q in pts:
        a = np.arange(7) * 2 * np.pi / 6; t = unit(np.gradient(q, axis=0)); b = unit(np.cross(t, A(0, 0, 1))); c = np.cross(b, t); o = b[:, None] * np.cos(a)[None, :, None] + c[:, None] * np.sin(a)[None, :, None]; pp = q[:, None] + o * .0016; i = np.arange(pp.size // 3).reshape(len(q), 7) + m; P.append(pp.reshape(-1, 3)); N.append(o.reshape(-1, 3)); f.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); m += pp.size // 3
    P, N, f = np.vstack(P), np.vstack(N), np.vstack(f); R3 = np.stack([d, side, A(0, 0, 1)]); out.append(dict(P=to(P), f=f, uv=(P[:, :2] * 1.0)[f], N=N @ R3, W=WW(P), B=BB, mat="lacet", C=np.ones((len(P), 4)) * A(1, .5, .3, 1))); return out


def torch():
    """A chromed torch of the eighties, pointing to +X, origin where the hand holds it: ridged barrel, flared head, glass, switch."""
    prof = [(-.088, .0), (-.088, .0125), (-.0865, .0150), (-.080, .0158), (-.079, .0172)]
    for i in range(14):                                                         # ridges of the grip
        x = -.075 + i * .0068; prof += [(x, .0172), (x + .0012, .0164), (x + .0034, .0164), (x + .0046, .0172)]
    prof += [(.0245, .0172), (.030, .0168), (.031, .0178), (.036, .0180), (.050, .0232), (.0545, .0262), (.056, .0274), (.0600, .0278), (.0605, .0268), (.0635, .0268), (.0640, .0280), (.0700, .0280), (.0712, .0272), (.0712, .0250), (.0690, .0244)]
    q = np.array(prof); n = 49; a = np.linspace(0, 2 * np.pi, n); out = []
    def lathe(q, mat, smooth=.0):
        # every edge sharper than 20 degrees gets its own normals
        P, N, f, m = [], [], [], 0
        for (x0, r0), (x1, r1) in zip(q, q[1:]):
            t = unit(A(x1 - x0, r1 - r0)); nr = A(-t[1], t[0]); s = np.stack([[x0, r0], [x1, r1]]); P.append(np.stack([np.repeat(s[:, :1], n, 1), s[:, 1:] * np.cos(a), s[:, 1:] * np.sin(a)], -1).reshape(-1, 3)); N.append(np.tile(np.stack([np.full(n, nr[0]), nr[1] * np.cos(a), nr[1] * np.sin(a)], -1), (2, 1))); i = np.arange(2 * n).reshape(2, n) + m; f.append(np.stack([i[0, :-1], i[1, :-1], i[1, 1:], i[0, 1:]], -1)); m += 2 * n
        P, N, f = np.vstack(P), np.vstack(N), np.vstack(f); g = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 3]] - P[f[:, 0]]); g += np.cross(P[f[:, 2]] - P[f[:, 1]], P[f[:, 3]] - P[f[:, 2]]); w = (g * N[f].mean(1)).sum(1) < 0; f[w] = f[w][:, ::-1]; uv = np.stack([np.tile(a / (2 * np.pi) * .11, len(P) // n), P[:, 0]], 1); return dict(P=P, f=f, uv=uv[f], N=N, mat=mat)
    out.append(lathe(q, "chrome")); out.append(lathe(np.array([(.0690, .0244), (.060, .0160), (.0575, .0060), (.0575, .0)]), "reflecteur")); g = lathe(np.array([(.0692, .0246), (.0697, .012), (.0698, .0)]), "verre"); out.append(g)
    b = lathe(np.array([(.0575, .0024), (.0610, .0030), (.0635, .0024), (.0645, .0)]), "ampoule"); out.append(b)
    # sliding switch on its plate, on the top side (+Z)
    def box(lo, hi, mat):
        lo, hi = np.array(lo), np.array(hi); P, f, N = [], [], []
        for ax in range(3):
            for s in (0, 1):
                u, w = [i for i in range(3) if i != ax]; q = np.zeros((4, 3)); q[:, ax] = (lo, hi)[s][ax]; q[:, u] = [lo[u], hi[u], hi[u], lo[u]]; q[:, w] = [lo[w], lo[w], hi[w], hi[w]]; nn = np.zeros(3); nn[ax] = 1 if s else -1; g = np.cross(q[1] - q[0], q[2] - q[0]); q = q if g @ nn > 0 else q[::-1]; f.append(np.arange(4) + 4 * len(f)); P.append(q); N.append(np.repeat(nn[None], 4, 0))
        P = np.vstack(P); f = np.array(f); return dict(P=P, f=f, uv=P[:, :2][f], N=np.vstack(N), mat=mat)
    out += [box((.002, -.0050, .0150), (.028, .0050, .0186), "chrome"), box((.010, -.0032, .0180), (.019, .0032, .0214), "bakelite")]; return out


def shade(C):
    """Her shadow: the whole body, dressed and with her hair tied, in few triangles. Never seen."""
    v, f, fs = C.brut; k = ~((np.abs(v[f][:, :, 0]) > .33) & (v[f][:, :, 2] > .5)).any(1); v, f = tidy(v, f[k]); N = normals(v, f); z = v[:, 2]; v = v + N * np.interp(z, [0, .1, .45, .80, .86, 1.36, 1.40, 1.45], [.006, .030, .016, .010, .026, .020, .010, .022])[:, None]; B = ["hips", "spine", "chest", "head", "thighL", "shinL", "footL", "thighR", "shinR", "footR", "armL", "foreL", "armR", "foreR"]; D = []
    for b in B:
        a, e, _ = C.bas[b]; d = mains.seg(v, a, e)[0]; s = {"L": 1, "R": -1}.get(b[-1], 0)
        D.append(d + (.6 * np.maximum(-v[:, 0] * s, 0) if s else 0) + (.3 * ss(.200 - np.abs(v[:, 0]) - .30 * (1.32 - z), 0, .06) if b[:3] in ("arm", "for") else 0) + (.3 * ss(z, .84, .95) if b[:3] in ("thi", "shi", "foo") else 0))
    D = np.stack(D, 1) + .012; W = (D.min(1, keepdims=True) / D) ** 5; W[W < .03] = 0; W /= W.sum(1, keepdims=True); hair = [((0, .075, 1.60), .060), ((0, .105, 1.54), .050), ((0, .110, 1.46), .038), ((0, .105, 1.38), .030)]; out = [dict(P=v, f=f, uv=np.zeros((len(f), 4, 2)), N=normals(v, f), W=W, B=B, mat="ombre")]
    for c, r in hair:
        a, b = np.linspace(0, 2 * np.pi, 13), np.linspace(0, np.pi, 8); P = A(*c) + r * np.stack(np.broadcast_arrays(np.sin(b)[:, None] * np.cos(a), np.sin(b)[:, None] * np.sin(a), np.cos(b)[:, None]), -1); p, g, u, n = grid(P, np.zeros((8, 13, 2))); out.append(dict(P=p, f=g, uv=u[g], N=unit(p - A(*c)), W=np.ones((len(p), 1)), B=["head"], mat="ombre"))
    return out


def mirror(d):
    """The right side from the left one."""
    e = dict(d); e["P"], e["N"] = d["P"] * A(-1, 1, 1), d["N"] * A(-1, 1, 1); e["f"], e["uv"] = d["f"][:, ::-1], d["uv"][:, ::-1]; e["B"] = [b[:-1] + "R" if b.endswith("L") else b for b in d["B"]]; return e


# ------------------------------------------------------------------ glTF
GL = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])                          # Blender axes -> glTF axes


class Sortie:
    def __init__(s):
        s.b, s.j = bytearray(), dict(asset=dict(version="2.0", generator="GHRIBA"), scene=0, scenes=[dict(nodes=[])], nodes=[], accessors=[], bufferViews=[], materials=[], meshes=[])

    def acc(s, a, kind, comp, box=False):
        a = np.ascontiguousarray(a); s.b += b"\0" * (-len(s.b) % 4); v = dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes); s.b += a.tobytes(); s.j["bufferViews"].append(v); q = dict(bufferView=len(s.j["bufferViews"]) - 1, componentType=comp, count=len(a), type=kind)
        if box:
            q.update(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist())
        s.j["accessors"].append(q); return len(s.j["accessors"]) - 1

    def joints(s, bones):
        """Bones as nodes without rotation: a turn told in the axes of the house is the local turn."""
        names = list(bones); at = {}
        for n in names:
            h, _, p = bones[n]; q = h - (bones[p][0] if p else 0); at[n] = len(s.j["nodes"]); s.j["nodes"].append(dict(name=n, translation=(GL @ q).tolist(), rotation=[0, 0, 0, 1], scale=[1, 1, 1]))
            if p:
                s.j["nodes"][at[p]].setdefault("children", []).append(at[n])
        roots = [at[n] for n in names if not bones[n][2]]; s.j["nodes"].append(dict(name="racine", children=roots, translation=[0, 0, 0], rotation=[0, 0, 0, 1], scale=[1, 1, 1])); r = len(s.j["nodes"]) - 1; order = ["racine"] + names; at["racine"] = r; inv = []
        for n in order:
            m = np.eye(4); m[:3, 3] = -(GL @ bones[n][0]) if n != "racine" else 0; inv.append(m.T)
        s.j["skins"] = [dict(joints=[at[n] for n in order], skeleton=r, inverseBindMatrices=s.acc(np.array(inv, F).reshape(-1, 16), "MAT4", 5126))]; s.at, s.order = at, order; s.j["scenes"][0]["nodes"].append(r)

    def mesh(s, name, parts, skinned=True):
        prims, mats = [], sorted({p["mat"] for p in parts})
        for m in mats:
            P, N, U, I, JJ, WW, CC, k = [], [], [], [], [], [], [], 0
            for d in (p for p in parts if p["mat"] == m):
                f = d["f"]; f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f; uv = d["uv"]; uv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]) if uv.shape[1] == 4 else uv
                key = np.c_[f.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 1e5)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f.reshape(-1)[first]; P.append(d["P"][vi] @ GL.T); N.append(unit(d["N"][vi]) @ GL.T); q = uv.reshape(-1, 2)[first].copy(); q[:, 1] = 1 - q[:, 1]; U.append(q); I.append(inv.reshape(-1, 3) + k); k += len(vi)
                if "C" in d:
                    CC.append(d["C"][vi])
                if skinned:
                    w = d["W"][vi]; o = np.argsort(-w, 1)[:, :4]; w4 = np.take_along_axis(w, o, 1); ids = np.array([s.order.index(b) for b in d["B"]])[o]
                    if o.shape[1] < 4:
                        ids = np.pad(ids, ((0, 0), (0, 4 - o.shape[1]))); w4 = np.pad(w4, ((0, 0), (0, 4 - o.shape[1])))
                    w4 = np.where(w4 < .004, 0, w4); JJ.append(np.where(w4 > 0, ids, 0)); WW.append(w4 / w4.sum(1, keepdims=True))
            at = dict(POSITION=s.acc(np.vstack(P).astype(F), "VEC3", 5126, True), NORMAL=s.acc(np.vstack(N).astype(F), "VEC3", 5126), TEXCOORD_0=s.acc(np.vstack(U).astype(F), "VEC2", 5126))
            if CC:
                at["COLOR_0"] = s.acc(np.clip(np.vstack(CC), 0, 1).astype(F), "VEC4", 5126)
            if skinned:
                at["JOINTS_0"] = s.acc(np.vstack(JJ).astype(np.uint16), "VEC4", 5123); at["WEIGHTS_0"] = s.acc(np.vstack(WW).astype(F), "VEC4", 5126)
            s.j["materials"].append(dict(name=m)); prims.append(dict(attributes=at, indices=s.acc(np.vstack(I).astype(np.uint32).reshape(-1), "SCALAR", 5125), material=len(s.j["materials"]) - 1))
        s.j["meshes"].append(dict(name=name, primitives=prims)); n = dict(name=name, mesh=0)
        if skinned:
            n["skin"] = 0
        s.j["nodes"].append(n); s.j["scenes"][0]["nodes"].append(len(s.j["nodes"]) - 1); return sum(s.j["accessors"][p["indices"]]["count"] // 3 for p in prims)

    def animation(s, name, bones, G, P, ips=30):
        """G: turns in the axes of the house, P: heads, one per frame."""
        from squelette import quat
        T = len(next(iter(G.values()))); t = s.acc((np.arange(T) / ips).astype(F), "SCALAR", 5126, True); an = dict(name=name, samplers=[], channels=[])
        for n, (h, _, p) in bones.items():
            R = G[n] if not p else np.swapaxes(G[p], 1, 2) @ G[n]; d = P[n] if not p else np.einsum("nji,nj->ni", G[p], P[n] - P[p]); q = quat(GL @ R @ GL.T)[:, [1, 2, 3, 0]]
            for path, a, k in (("rotation", q, "VEC4"), ("translation", d @ GL.T, "VEC3")):
                an["samplers"].append(dict(input=t, output=s.acc(a.astype(F), k, 5126), interpolation="LINEAR")); an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=s.at[n], path=path)))
        s.j.setdefault("animations", []).append(an)

    def write(s, path):
        s.b += b"\0" * (-len(s.b) % 4); s.j["buffers"] = [dict(byteLength=len(s.b))]; j = json.dumps(s.j, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as o:
            o.write(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(j) + len(s.b), len(j), b"JSON") + j + struct.pack("<I4s", len(s.b), b"BIN\0") + s.b)


# ------------------------------------------------------------------ all the pieces
def pieces(C):
    """(arms, body, shadow, torch): lists of parts with their material."""
    h = hand(C); h["mat"] = "joueuse_main"; h["C"] = np.ones((len(h["P"]), 4)); s = sleeve(C); s[0]["mat"], s[1]["mat"] = "joueuse_maille", "joueuse_cotes"; arms = []
    for d in (h, s[0], s[1]):
        d.setdefault("B", h["B"]); d["B"] = [b + "L" if not b.endswith("L") else b for b in d["B"]]; arms += [d, mirror(d)]
    j = jumper(C); j[0]["mat"], j[1]["mat"] = "joueuse_maille", "joueuse_cotes"; t = trousers(C); t[0]["mat"] = "joueuse_jean"; b = boot(C)
    for d in b:
        d["mat"] = dict(cuir="joueuse_cuir", semelle="joueuse_semelle", lacet="joueuse_lacet")[d["mat"]]
    return arms, j + [q for d in t + b for q in (d, mirror(d))], shade(C), torch(), h


def main():
    todo = set(sys.argv[1:]) or {"textures", "corps", "gestes"}; os.makedirs(OUT, exist_ok=True); C = Corps()
    if "corps" in todo or "gestes" in todo:
        arms, body, dark, lamp, h = pieces(C); o = {n: (a - C.oeil, b - C.oeil, p) for n, (a, b, p) in C.os.items()}
        for d in arms:
            d["P"] = d["P"] - C.oeil
        for name, parts, bones in (("SK_Joueuse_Bras", arms, o), ("SK_Joueuse_Corps", body, C.bas), ("SK_Joueuse_Ombre", dark, C.bas), ("SM_Torche", lamp, None)):
            s = Sortie()
            if bones:
                s.joints(bones)
            print(name, s.mesh(name, parts, bool(bones)), "triangles", sorted({p["mat"] for p in parts})); s.write(os.path.join(OUT, name + ".glb"))
    if "gestes" in todo:
        import gestes_joueuse; gestes_joueuse.write(C, o)
    if "textures" in todo:
        import textures_joueuse; textures_joueuse.write(C)


if __name__ == "__main__":
    main()
