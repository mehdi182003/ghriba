"""The basement as one hollow: a single distance field for the stair, the silos, the low gallery, the ossuary, the steps down and the larder, cut into floor, walls and ceiling afterwards.

Everything comes from the same mesh, so neighbouring parts share their border exactly. f(p) < 0 in the air.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from champ import noise, facettes, ss, F

A = lambda *a: np.array(a, np.float64)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build/caverne.npz")
TX, TY, TT, SZ = -3.45, 17.30, .40, -.66
RISER = .24
# paths: x, y, floor, half width, height
ESCALIER = A((-3.45, 16.90, -.90, .40, 2.6), (-3.45, 17.72, -2.20, .42, 1.75), (-3.45, 18.62, -2.98, .45, 1.90), (-3.40, 19.60, -3.10, .52, 1.95), (-3.10, 20.60, -3.80, .47, 1.90), (-2.80, 21.85, -4.40, .52, 1.95), (-2.75, 22.6, -4.40, .52, 1.95))
GALERIE = A((-.2, 24.6, -4.40, .56, 1.50), (.9, 24.7, -4.42, .54, 1.45), (2.3, 25.3, -4.52, .52, 1.42), (4.3, 27.0, -5.02, .52, 1.36), (5.5, 29.4, -5.62, .50, 1.30), (4.8, 31.5, -6.25, .50, 1.24), (3.9, 32.7, -6.58, .52, 1.35))
DESCENTE = A((1.9, 33.6, -6.60, .48, 1.70), (1.1, 33.55, -6.70, .46, 1.75), (-.4, 33.0, -7.70, .46, 1.85), (-1.8, 31.9, -8.90, .48, 1.95), (-2.35, 30.5, -9.95, .55, 2.05), (-2.4, 29.2, -10.18, .60, 2.1))
B = dict(c=(-2.6, 24.4), r=(3.2, 2.7), z=-4.40, h=2.40)
D = dict(c=(3.2, 33.6), r=(2.05, 2.05), z=-6.60, h=2.60)
E = dict(c=(-2.4, 26.2), r=(3.6, 4.2), z=-10.20, h=3.50)
PILIERS = ((-3.65, 23.35, .30), (-1.25, 25.55, .34))
SILOS = ((-4.55, 25.05, 1.90), (-2.55, 25.75, 1.75), (-2.05, 23.30, 1.90))              # the middle one lost its bottom
NICHES = [(.115, -1, 1.80), (.27, 1, 1.85), (.44, -1, 1.80), (.60, 1, 1.75), (.78, -1, 1.70)]   # burial niches: place along the gallery, side, length
LAMPES = [(-3.40, 19.60, -2.02, 1, 0), (-4.62, 22.62, -3.28, -1, -1), (.05, 25.9, -3.32, 1, .6), (3.2, 35.62, -5.55, 0, 1)]              # small lamp niches: x, y, z, direction
POUDRE = (-.05, 24.35)                                                                    # pool of the larder: centre x, y
smin = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
smax = lambda a, b, k: -smin(-a, -b, k)


def fil(x, y, P, marche=0.0):
    """Nearest point of a path in plan: distance, side, arc length, floor, half width, height. marche: height of the steps, 0 for a slope."""
    best = np.full(x.shape, 1e9); s = np.zeros_like(best); cote = np.zeros_like(best); z = np.zeros_like(best); w = np.zeros_like(best); h = np.zeros_like(best); L = 0
    for a, b in zip(P, P[1:]):
        d = b[:2] - a[:2]; l = np.hypot(*d); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l ** 2, 0, 1); dx, dy = x - a[0] - t * d[0], y - a[1] - t * d[1]; q = np.hypot(dx, dy); m = q < best; best = np.where(m, q, best); s = np.where(m, L + t * l, s); cote = np.where(m, np.sign(d[0] * dy - d[1] * dx), cote)
        for o, k in ((z, 2), (w, 3), (h, 4)):
            np.copyto(o, a[k] + t * (b[k] - a[k]), where=m)
        L += l
    if marche:
        z0 = P[0, 2]; k = (z0 - z) / marche; i = np.floor(k); fr = k - i; pl = z0 - marche * (i + ss(fr.astype(F), .80, .98)); pente = np.abs(P[-1, 2] - P[0, 2]); z = pl
    return best, cote, s, z, w, h


def boyau(x, y, z, P, marche=0.0, ondule=.0, usure=.0):
    """Arched passage along a path."""
    d, c, s, zf, w, h = fil(x, y, P, marche); zc = fil(x, y, P)[3] if marche else zf; w = w * (1 + ondule * np.sin(s * 2.1 + c)); zn = zc + h * .50; r = np.maximum(h * .50, .2); u = np.maximum(z - zn, 0) / r; e = (np.sqrt((d / w) ** 2 + u ** 2) - 1) * np.minimum(w, r); bas = zf - usure * np.exp(-(d / .17) ** 2) + .05 * ss((d / w).astype(F), .72, 1.0) - z; return smax(e, bas, .04)


def salle(x, y, z, q, carre=2.3, dome=.55, k=.10):
    """Room with an oval plan, walls that lean out a little, flat dome."""
    dx, dy = np.abs(x - q["c"][0]) / q["r"][0], np.abs(y - q["c"][1]) / q["r"][1]; rp = (dx ** carre + dy ** carre) ** (1 / carre); zn = q["z"] + q["h"] * (1 - dome); u = np.maximum(z - zn, 0) / (q["h"] * dome); m = min(q["r"]); e = (np.sqrt(rp ** 2 + u ** 2) - 1) * np.where(u > 0, np.minimum(m, q["h"] * dome * 1.3), m); return smax(e, q["z"] - z, k)


def silo(x, y, z, q, haut=-4.40):
    """Bell-shaped grain pit under the floor."""
    d = np.hypot(x - q[0], y - q[1]); t = haut - z; r = np.interp(t, [-.3, .0, .10, .34, .62, 1.05, 1.45, q[2] - .12, q[2]], [.36, .33, .30, .31, .52, .72, .76, .64, .52]); return smax((d - r) * .85, np.maximum(-q[2] - (z - haut), z - haut - .12), .06)


def niche(x, y, z, P, q):
    """Bed cut in the side of the gallery."""
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = q[0] * L[-1]; i = np.searchsorted(L, s) - 1; t = (s - L[i]) / (L[i + 1] - L[i]); a, b = P[i], P[i + 1]; c = a + t * (b - a); d = (b[:2] - a[:2]) / np.hypot(*(b[:2] - a[:2])); n = A(-d[1], d[0]) * q[1]; u, v = (x - c[0]) * d[0] + (y - c[1]) * d[1], (x - c[0]) * n[0] + (y - c[1]) * n[1]; w = z - (c[2] + .34); m = q[2] / 2
    return smax(smax(np.abs(u) - m, np.abs(v - c[3] - .20) - .36, .10), smax(-w, w - .50 + .10 * (u / m) ** 2 * 1.2, .06), .05), dict(c=(c[0] + n[0] * (c[3] + .24), c[1] + n[1] * (c[3] + .24), c[2] + .34), d=tuple(d), n=tuple(n), l=q[2])


def lieux():
    """Where the beds are: for the props."""
    o = np.zeros(1); return [niche(o, o, o, GALERIE, q)[1] for q in NICHES]


def vide(x, y, z, fin=True):
    """The hollow. Returns the field and the number of the nearest zone: 0 stair, 1 silos, 2 gallery, 3 ossuary, 4 steps down, 5 larder."""
    x, y, z = (np.asarray(q, np.float64).ravel() for q in (x, y, z)); p = np.stack([x, y, z], 1).astype(F); n0, n1 = noise(p, .55, 11, 2), noise(p, 1.7, 12, 3)
    esc = boyau(x, y, z, ESCALIER, RISER, .06, .035); puits = smax(smax(np.abs(x - TX) - TT + .010, np.abs(y - TY) - TT + .010, .03), smax(-1.75 - z, z - SZ + .004, .02), .02); esc = np.minimum(esc, puits); esc = np.where((z > -.80) & (np.maximum(np.abs(x - TX), np.abs(y - TY)) > TT - .010), np.maximum(esc, np.maximum(.80 + z, puits)), esc)
    b = salle(x, y, z + .05 * n1, B, 2.5, .50) + .10 * n0 + .05 * n1
    for px, py, r in PILIERS:
        d = np.hypot(x - px, y - py); t = np.clip((z - B["z"]) / 2.0, 0, 1.2); b = smax(b, r * (1 + .9 * np.maximum(t - .55, 0) ** 1.5 * 3 + .35 * np.maximum(.16 - t, 0) * 6) + .05 * n1 - d, .14)
    si = np.minimum.reduce([silo(x, y, z, q) for q in SILOS]); trou = np.hypot(x - SILOS[1][0] - .05 * n1 * 4, y - SILOS[1][1]) - (.30 + .16 * ss((-z - 6.0).astype(F), 0, .8) + .10 * n1); trou = smax(trou, smax(z + 5.85, -7.35 - z, .02), .05); si = np.minimum(si, trou) + .015 * n1
    c = boyau(x, y, z, GALERIE, 0, .10, .03) + .045 * n1 + .03 * n0; ni = np.minimum.reduce([niche(x, y, z, GALERIE, q)[0] for q in NICHES]); c = smin(c, ni + .02 * n1, .05)
    o = salle(x, y, z + .03 * n1, D, 2.0, .62) + .05 * n1; de = boyau(x, y, z, DESCENTE, .22, .08, .03) + .02 * n1
    n2 = noise(p, .9, 13, 3); n3 = noise(p, 3.4, 14, 3); g = salle(x, y, z + .10 * n1, E, 2.0, .72, .18) + .34 * n2 + .13 * n1 + .05 * n3; g = smin(g, (np.sqrt(((x + 4.9) / 1.5) ** 2 + ((y - 28.6) / 1.4) ** 2 + ((z + 9.3) / 1.3) ** 2) - 1) * 1.3 + .20 * n2, .35); g = smax(g, E["z"] + .10 * n1 + .05 * n3 - .30 * np.exp(-(((x - POUDRE[0]) / 1.15) ** 2 + ((y - POUDRE[1]) / 1.0) ** 2) ** 2) - z, .12)
    fi = smax(np.abs((x - .4) * .45 - (y - 23.4) * .89 + .18 * n2) - (.26 - .045 * np.clip(x - .2, 0, 5)), smax(np.abs(z + 9.0) - 1.25 + .28 * np.clip(x - .2, 0, 9), smax(x - 4.2, -x - .4, .1), .2), .10) + .05 * n3; g = smin(g, fi, .15)                 # crack where the draught comes from
    la = np.minimum.reduce([(np.sqrt(((x - a - dx * .06) / .15) ** 2 + ((y - e - dy * .06) / .15) ** 2 + (np.maximum(z - h, 0) / .20) ** 2 + (np.minimum(z - h, 0) / .06) ** 2) - 1) * .09 for a, e, h, dx, dy in lampes()]); q = np.stack([esc, b, c, o, de, g]); zone = q.argmin(0); f = smin(smin(esc, b, .10), smin(c, smin(o, de, .10), .10), .10); f = smin(smin(f, si, .04), g, .12); f = smin(f, la, .02); zone = np.where((si < q.min(0) + .02), 1, zone)
    if fin:                                                                         # flat flakes left by the pick, shallow on the treads and in the larder
        k = np.abs(f) < .20; pk = p[k]                                              # floors are trodden: fewer edges there
        w = pk + np.stack([noise(pk, 4, 15), noise(pk, 4, 16), noise(pk, 4, 17)], 1) * .012; zk = zone[k]; h1 = facettes(w, (5.2, 5.2, 4.4), 18); bas = np.select([zk == 1, zk == 3, zk == 2], [np.full(len(pk), B["z"]), np.full(len(pk), D["z"]), fil(x[k], y[k], GALERIE)[3]], -99.0); sol_ = 1 - .72 * ss((.20 - (z[k] - bas)).astype(F), .0, .14); m = np.where(zk == 5, .25, np.where((zk == 0) & (z[k] > -1.2) & (np.maximum(np.abs(x[k] - TX), np.abs(y[k] - TY)) < .52), .15, np.where((zk == 0) | (zk == 4), .60, 1.0))) * sol_; f[k] = f[k] + (h1 - .10) * .085 * m + noise(pk, 11, 19, 2) * .006
    return f, zone


def lampes():
    """Lamp niches pushed onto the wall they are cut in."""
    out = []
    for x, y, z, dx, dy in LAMPES:
        l = np.hypot(dx, dy) or 1; out.append((x, y, z, dx / l, dy / l))
    return _L or out


_L = []


def caler():
    """Finds the wall in front of each lamp niche, once."""
    global _L
    if not _L:
        L0 = lampes(); out = []
        for x, y, z, dx, dy in L0:
            t = np.linspace(0, 3.5, 700); _L = [(99, 99, 99, 1, 0)]; f = vide(x + dx * t, y + dy * t, z + t * 0, False)[0]; _L = []; k = np.argmax((f > 0) & (t > .05)); out.append((x + dx * t[k], y + dy * t[k], z, dx, dy))
        _L = out
    return _L


def mailler(pas=.045):
    """Marching cubes in slabs: (vertices, triangles, zone per vertex, normals pointing into the air)."""
    from skimage.measure import marching_cubes
    caler(); lo, hi = A(-7.0, 16.2, -10.9), A(6.9, 36.3, -.55); ax = [np.arange(lo[i], hi[i], pas) for i in range(3)]; vol = np.empty([len(a) for a in ax], F); Y, Z = np.meshgrid(ax[1], ax[2], indexing="ij")
    for i, a in enumerate(ax[0]):
        gros = vide(np.full(Y.size, a), Y.ravel(), Z.ravel())[0]; vol[i] = gros.reshape(Y.shape)
    np.clip(vol, -.5, .5, vol); vol[:, :, -1] = np.maximum(vol[:, :, -1], .02); v, t, _, _ = marching_cubes(vol, 0.0, spacing=(pas,) * 3, gradient_direction="ascent"); v = v + lo; return v, t


if __name__ == "__main__":
    import time
    t0 = time.time(); v, t = mailler(float(sys.argv[1]) if len(sys.argv) > 1 else .045); print(len(v), len(t), "%.0f s" % (time.time() - t0)); np.savez(CACHE, v=v.astype(F), t=t.astype(np.int32), lampes=np.array(caler()))
