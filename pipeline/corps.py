"""Teryel's body: the CC0 anatomical body pulled onto her hunched skeleton and starved.

The dress and the hair fall on it; only the shins and feet are ever visible.
"""
from visage import *
from mains import seg

#        base joint a, base joint b, bone, scale across x, scale front to back
SEGS = [((0, -.010, .86), (0, -.015, 1.02), "hips", .90, .74), ((0, -.015, 1.02), (0, -.010, 1.17), "spine", .80, .62), ((0, -.010, 1.17), (0, .005, 1.345), "chest", .80, .76),
        ((.165, .010, 1.325), (.2475, .0237, 1.088), "arm", .60, .60), ((.2475, .0237, 1.088), (.343, -.0249, .865), "fore", .74, .74),
        ((.090, .0, .86), (.105, .005, .47), "thigh", .62, .62), ((.105, .005, .47), (.122, .040, .075), "shin", .70, .70), ((.122, .040, .075), (.152, -.100, .020), "foot", .92, .95)]


def corps(bones):
    """(vertices, faces, bone names, weights, base vertices) without head and hands."""
    d = np.load(BASE); v, ls, lv, fs = d["corps_v"], d["corps_ls"], d["corps_lv"], d["corps_fs"]
    q = np.repeat(ls == 4, ls); f = lv[q].reshape(-1, 4); fs = fs[ls == 4]
    k = (v[f][:, :, 2] < 1.40).all(1) & ~((np.abs(v[f][:, :, 0]) > .30) & (v[f][:, :, 2] < .90) & (v[f][:, :, 2] > .5)).any(1); f, fs = f[k], fs[k]
    v, f, _, fs = subdivide(v, f, np.zeros((len(f), 4, 2), F), fs)
    u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 4)
    m = ss(v[:, 2], 1.06, 1.12) * (1 - ss(v[:, 2], 1.25, 1.33)) * (np.abs(v[:, 0]) < .17)                     # flat, starved chest
    v[:, 1] = v[:, 1] + m * np.maximum(-.084 + .25 * np.maximum(np.abs(v[:, 0]) - .06, 0) - v[:, 1], 0) * .92
    S = []
    for a, b, n, sx, sy in SEGS:
        a, b = A(*a), A(*b)
        for s, t in (((1, "L"), (-1, "R")) if a[0] else ((1, ""),)):
            m = A(s, 1, 1); c, e = (A(*bones[n + t][j]) for j in (0, 1)); S.append((a * m, b * m, c, e, n + t, sx, sy, s if a[0] else 0))
    dist = np.stack([seg(v, a, b)[0] + (.5 * np.maximum(-v[:, 0] * s, 0) if s else 0) for a, b, *_, s in S], 1) + .012
    for j, (*_, n, sx, sy, s) in enumerate(S):
        if n[:-1] in ("arm", "fore"):
            dist[:, j] += .30 * ss(.200 - np.abs(v[:, 0]) - .30 * (1.32 - v[:, 2]), 0, .06) * (v[:, 2] < 1.31)     # ribs do not follow the arm
        if n[:-1] in ("thigh", "shin", "foot"):
            dist[:, j] += .3 * ss(v[:, 2], .84, .95)
    w = (dist.min(1, keepdims=True) / dist) ** 5; w[w < .02] = 0; w /= w.sum(1, keepdims=True)
    P = np.zeros_like(v)
    for j, (a, b, c, e, n, sx, sy, s) in enumerate(S):
        k0 = A(1, 0, 0)
        def frame(a, b):
            d = (b - a) / np.linalg.norm(b - a); x = k0 - d * (k0 @ d); x /= np.linalg.norm(x); return np.stack([d, x, np.cross(d, x)], 1)
        M = frame(c, e) @ np.diag([np.linalg.norm(e - c) / np.linalg.norm(b - a), sx, sy]).astype(F) @ frame(a, b).T
        P += w[:, j:j + 1] * ((v - a) @ M.T + c)
    names = [s[4] for s in S]
    return P, f, names, w, v


def poitrine(bones):
    """Skin under the neckline."""
    P, f, names, w, v = corps(bones)
    k = (P[f][:, :, 2] > 1.46).all(1) & (P[f][:, :, 1] < .02).all(1) & (np.abs(P[f][:, :, 0]) < .15).all(1); f = f[k]; u, i = np.unique(f, return_inverse=True); q = P[u]
    rib = np.sin((q[:, 2] + .35 * np.abs(q[:, 0])) / .021 * 2 * np.pi) * .0009
    return q + normals(q, i.reshape(-1, 4)) * (rib - .0015)[:, None], i.reshape(-1, 4), np.broadcast_to(A(.36, .31, .26), q.shape) * (.8 + .35 * noise(q, 40, 3, 3))[:, None], names, w[u]


def jambes(bones):
    """Shins and feet, with paint: (vertices, faces, colour, bone names, weights)."""
    P, f, names, w, v = corps(bones)
    k = (v[f][:, :, 2] < .60).all(1) & (np.abs(v[f][:, :, 0]) < .25).all(1); f = f[k]; u, i = np.unique(f, return_inverse=True)
    P, w, v, f = P[u], w[u], v[u], i.reshape(-1, 4)
    from bl import bpy                                                                         # one more level: toes are seen on the tiles
    P2, f2, _, _ = subdivide(np.hstack([P])[:, :3], f, np.zeros((len(f), 4, 2), F), np.zeros(len(f), int))
    v2, _, _, _ = subdivide(v, f, np.zeros((len(f), 4, 2), F), np.zeros(len(f), int))
    from scipy.spatial import cKDTree
    dd, ii = cKDTree(v).query(v2, 4); q = 1 / (dd + 1e-5); q /= q.sum(1, keepdims=True); w2 = (w[ii] * q[..., None]).sum(1)
    N = normals(P2, f2); X = np.abs(v2[:, 0])
    ven = ss(1 - np.abs(noise(v2, (48, 48, 26), 241, 2)), .86, .98)
    shin = np.exp(-((v2[:, 1] - np.interp(v2[:, 2], [.1, .45], [.004, -.030])) / .010) ** 2) * (v2[:, 2] > .12)
    ten = np.zeros(len(v2), F)
    for t in ((.141, -.135), (.165, -.131), (.177, -.120), (.187, -.107), (.195, -.096)):
        dpt, tt, _ = path(np.stack([X, v2[:, 1]], 1), [(.128, .005), t]); ten = np.maximum(ten, np.exp(-(dpt / .0032) ** 2) * ss(tt, .1, .4) * (1 - ss(tt, .78, .95)))
    top = ss(N[:, 2], .1, .6) * (v2[:, 2] < .11)
    P2 = P2 + N * ((ven * .0010 * (1 - top * .3) + shin * .0025 + ten * top * .0028 + noise(v2, 60, 5, 2) * .0009)[:, None])
    n1, n2 = noise(v2, 26, 61, 4), noise(v2, 90, 62, 4)
    col = np.broadcast_to(A(.62, .56, .50), v2.shape).copy()
    mix(col, .5 + .6 * n1, (.42, .38, .34)); mix(col, ven * .5, (.28, .32, .36))
    mix(col, np.clip(1.1 - v2[:, 2] / .10 + n2 * .7, 0, 1) * .85, (.10, .072, .052)); mix(col, np.clip(n2, 0, 1) * .6, (.20, .14, .10))
    return P2, f2, col, names, w2
