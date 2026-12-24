"""Teryel's whole limbs, for when she runs, crawls or reaches and the dress no longer hides them: legs up to the hips in one piece, upper arms, and what she ties under her elbows.

`python pipeline/membres.py [vite] [jambes] [bras]` writes teryel_jambe and teryel_bras and keeps the unwrapped parts in build/extremites_jambes.npz and build/extremites_bras.npz.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import corps, mains
from champ import noise, cells, ss, mix, creases, F
from peau_v2 import A, chair, reseau, finir
from extremites import deplier, ciel, toile, pieds, CACHE
from visage import subdivide, normals

JOINT = .115                                                                     # where the upper arm goes under the skin of the forearm, as a share of the forearm


def cadre(a, b):
    ax = (b - a) / np.linalg.norm(b - a); u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); return ax, u, np.cross(ax, u)


def haut_bras(bones):
    """Left upper arm on the rest pose: (vertices, quads, anatomical place, bone names, weights). Starved: the bone shows, the muscle hangs like a cord."""
    P, f, noms, w, v = corps.corps(bones); i = {n: noms.index(n) for n in ("armL", "foreL", "chest")}; el, wr = (np.array(q, float) for q in bones["foreL"][:2]); sh = np.array(bones["armL"][0], float); t = ((P - el) @ (wr - el)) / ((wr - el) @ (wr - el)); k = (w[:, i["armL"]] + w[:, i["foreL"]] > .42) & (P[:, 0] > .10) & (t < JOINT + .075); f = f[k[f].all(1)]
    u, j = np.unique(f, return_inverse=True); P, w, v, f = P[u].astype(float), w[u], v[u], j.reshape(-1, 4)
    for _ in range(2):                                                           # finer, with the weights carried along
        n = len(P); e = np.concatenate([np.stack([f[:, q], f[:, (q + 1) % 4]], 1) for q in range(4)]); s, inv = np.unique(np.sort(e, 1), axis=0, return_inverse=True); inv = inv.ravel().reshape(4, -1).T; P, w, v = (np.vstack([x, x[s].mean(1), x[f].mean(1)]) for x in (P, w, v)); c = n + len(s) + np.arange(len(f)); f = np.concatenate([np.stack([f[:, q], n + inv[:, q], c, n + inv[:, (q - 1) % 4]], 1) for q in range(4)]); e = np.concatenate([np.stack([f[:, q], f[:, (q + 1) % 4]], 1) for q in range(4)]); from scipy.sparse import coo_matrix
        M = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(P),) * 2).tocsr(); d = np.asarray(M.sum(1)).ravel()[:, None]
        for q in (.5, -.52):
            P = P + q * (M @ P / d - P)
    ax, a1, a2 = cadre(sh, el); T_ = ((P - sh) @ ax) / np.linalg.norm(el - sh); q = P - sh; q = q - (q @ ax)[:, None] * ax; r = np.linalg.norm(q, axis=1); th = np.arctan2(q @ a2, q @ a1); N = normals(P.astype(F), f).astype(float); bi = np.exp(-((T_ - .52) / .20) ** 2)
    creux = .0060 * np.exp(-((T_ - .46) / .24) ** 2) * (.5 + .5 * np.cos(2 * th + .6)); cou = np.exp(-(np.linalg.norm(P - el - (wr - el) / np.linalg.norm(wr - el) * -.004, axis=1) / .030) ** 2); P = P - N * creux[:, None]        # flesh gone on both sides of the bone
    dos = np.clip(N @ np.array([.25, 1.0, 0.]), 0, 1); P = P + N * (cou * dos * .0045 + bi * .0022 * np.exp(-((th + 1.2) / .30) ** 2) + noise(v.astype(F), 55, 7, 3) * .0008)[:, None]
    # under the skin of the forearm
    _, Pm, fm, *_ = mains.bras(bones); Pm = Pm[np.unique(fm)].astype(float); ax, a1, a2 = cadre(el, wr); L = np.linalg.norm(wr - el); coupe = lambda X: ((X - el) @ ax / L, np.arctan2((X - el) @ a2, (X - el) @ a1), np.linalg.norm(X - el - ((X - el) @ ax)[:, None] * ax, axis=1)); tm, hm, rm = coupe(Pm); tp, hp, rp = coupe(P); from scipy.spatial import cKDTree
    k = tm < .26; q = np.c_[np.cos(hm), np.sin(hm), tm * 6][k]; d, j = cKDTree(q).query(np.c_[np.cos(hp), np.sin(hp), np.clip(tp, JOINT + .004, None) * 6], 6); R = (rm[k][j] / (d + .02)).sum(1) / (1 / (d + .02)).sum(1); g = ss(tp, JOINT - .10, JOINT - .005); cible = R - .0004 - .0030 * ss(tp, JOINT + .012, JOINT + .035); n_ = rp * (1 - g) + cible * g; dirr = (P - el) - ((P - el) @ ax)[:, None] * ax; P = P + dirr * ((n_ / np.maximum(rp, 1e-6) - 1) * (tp > JOINT - .12))[:, None]
    w = w.copy(); ia, ib = i["armL"], i["foreL"]; s = ss(tp, -.075, .085); tot = w[:, ia] + w[:, ib]; w[:, ia], w[:, ib] = tot * (1 - s), tot * s; w /= w.sum(1, keepdims=True); return P, f, v, noms, w


def bras(bones, n):
    P, f, v, noms, W = haut_bras(bones); x, t, uv, X = deplier(P, f, 9000, np.hstack([W, v])); W, r = X[:, :-3], X[:, -3:]; occ = ciel(x, t, .05); np.savez_compressed(CACHE("bras"), v=x, f=t, uv=uv, W=W, noms=np.array(noms)); c = toile(x, t, uv, n, np.hstack([occ[:, None]])); r = c.rest; o = c.extra[:, 0]; el, wr, sh = (np.array(q, F) for q in (*bones["foreL"][:2], bones["armL"][0])); tf = ((r - el) @ (wr - el)) / ((wr - el) @ (wr - el)); n1, n2, n3 = noise(r, 34, 401, 4), noise(r, 95, 402, 4), noise(r, 300, 403, 3)
    col = np.broadcast_to(A(.232, .188, .146), (len(r), 3)).copy(); mix(col, .5 + .6 * n1, (.172, .147, .120)); mix(col, ss(n2, .1, .9) * .5, (.285, .222, .162))
    f1, f2, _ = cells(r, (820, 820, 640), 1); h = -np.exp(-((f2 - f1) / .20) ** 2) * .000055; f1, f2, _ = cells(r, 420, 5); h -= np.exp(-((f2 - f1) / .16) ** 2) * .000055; h += noise(r, 420, 34, 3) * .00005; coude = np.exp(-(np.linalg.norm(r - el, axis=1) / .034) ** 2); pl = creases((r - el) @ ((wr - el) / np.linalg.norm(wr - el)) + noise(r, 70, 404, 3) * .0036, .0042, .30, 31); h += pl * (.00010 + .00034 * coude); pend = creases((r - el) @ ((el - sh) / np.linalg.norm(el - sh)) + noise(r, 40, 405, 3) * .008, .0085, .34, 32); h += pend * .00022
    ro = .60 + .05 * n2; force = np.ones(len(r), F); col, h, ro = chair(r, col, h, ro, force, (.55 + .45 * ss(n1, -.4, .4)).astype(F), n2, 1.1, 1.1); mix(col, coude * (.55 + .4 * n2), (.120, .072, .050)); fe = reseau(r, (210, 210, 300), 411, .09, .7) * coude; h -= fe * .00030; mix(col, fe * .8, (.055, .018, .014))
    cav, cav2 = c.cavity(h * 1e3, .45), c.cavity(h * 1e3, 1.6); mix(col, np.clip(-cav * 8, 0, 1) * .60, (.024, .017, .014)); mix(col, np.clip(cav * 5 - .1, 0, 1) * .22, (.300, .235, .168)); mix(col, ss(n1 + .5 * n2, .0, .7) * .45, (.060, .044, .033)); mix(col, ss(tf, .0, .10) * ss(n2 + n1, -.5, .4) * .55, (.075, .050, .038))
    ro = ro + n3 * .05 + np.clip(-cav * 2, 0, .12); col *= (1 - .45 * (1 - ss(o, .15, .75)))[:, None]; finir(c, "teryel_bras", col, h, np.clip(.4 + .7 * o, 0, 1) * (1 - .3 * np.clip(-cav2 * 3, 0, 1)), ro, n, 1.2); print("bras", x.shape, t.shape)


def lien_coude(P, bones, n):
    """Red and black yarn wound under the elbow, two leather-black knots, a bone and a tooth of coral: it also covers where the two skins meet. P: points of the forearm."""
    import math; from parure import anneau, brin
    a, b = (np.array(q, np.float64) for q in bones["fore" + n][:2]); rg = np.random.default_rng(5 if n == "L" else 6); out = []; L = np.linalg.norm(b - a); t0, t1 = JOINT - .012, JOINT + (.066 if n == "L" else .050); coupes = [anneau(P, a, b, t, 0.0) for t in np.linspace(t0 + .012, t1 + .004, 6)]; ts = np.linspace(t0 + .012, t1 + .004, 6)
    def lieu(th, t, e):
        q = np.array([np.interp((th + np.pi) % (2 * np.pi) - np.pi, np.r_[c[4], np.pi], np.r_[c[5], c[5][0]]) for c in coupes]); r = np.interp(t, ts, q) + e; c, ax, u, w = coupes[0][:4]; d = u * math.cos(th) + w * math.sin(th); return a + (b - a) * t + d * r, d, ax
    tours = 9 if n == "L" else 7; m = tours * 26
    for nom, dec, e, ray in (("rouge", 0.0, .0008, .00185), ("noir", .33, .0006, .00150), ("rouge", .62, .0010, .00180)):
        s = np.linspace(0, 1, m); th = (s * tours + dec) * 2 * np.pi; ph = rg.uniform(0, 6, 4); out.append(brin([lieu(q, t0 + (t1 - t0) * (z + .030 * math.sin(q * .5 + ph[0]) + .018 * math.sin(q * 1.31 + ph[1])), e + .0009 * (1 + math.sin(q * .77 + ph[2])))[0] for q, z in zip(th, s)], ray, nom, 6, rg.random()))
    for i, th in enumerate((.4, 2.1) if n == "L" else (2.6,)):                   # knots and what hangs from them
        p, d, ax = lieu(th, (t0 + t1) / 2 + .01 * (i - .5), .0030); c = np.cross(ax, d); out.append(brin([p + d * .001 + c * z for z in np.linspace(-.006, .006, 6)], [.002, .0044, .0052, .0050, .0042, .002], "noir" if i else "rouge", 7, .2))
        for k in range(6):
            g = np.array([0, 0, -1.0]) * .85 + d * rg.uniform(.10, .40) + c * rg.normal(0, .25); l = rg.uniform(.030, .070); out.append(brin([p + d * .004 + g * l * v + rg.normal(0, .0014, 3) * v for v in np.linspace(0, 1, 7)], [.0015, .0014, .0013, .0012, .0011, .0009, .0004], ("rouge", "noir", "cheveu")[k % 3], 5, rg.random(), False))
        g = np.array([0, 0, -1.0]) + d * .22; q = p + d * .006; out.append(brin([q + g * z for z in np.linspace(0, .034, 5)], .0007, "noir", 4, 0, False)); q = q + g * .032; out.append(brin([q + g * z for z in np.linspace(0, .024, 8)], np.array([.0016, .0030, .0034, .0026, .0024, .0028, .0036, .0020]), "os" if not i else "dent", 9, rg.random()))
    return out


if __name__ == "__main__":
    from teryel import BONES
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 1024 if "vite" in sys.argv else 2048; tout = not {"jambes", "bras"} & set(sys.argv)
    if tout or "bras" in sys.argv:
        bras(BONES, n)
    if tout or "jambes" in sys.argv:
        pieds(BONES, n, .845, 34000, "jambes", "teryel_jambe")
