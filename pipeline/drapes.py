"""Cloth that falls, for the props: a sheet of any flat pattern dropped, hung, pinched or pulled by a few of its points, on capsules and solid shapes.

    x = tomber(X0, R0, cones=..., tirer=[(indices, target or f(t), t0, t1)], duree=2.0)
X0 (nu, nv, 3) is where the sheet starts, R0 (nu, nv, 2) its flat pattern (default: the lengths of X0). Built on the solver of the dress (etoffe.py).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from etoffe import Solveur, Grille


def liens(X0, R0, raide):
    """Threads, bias and bending of a grid."""
    nu, nv = X0.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); P = (X0 if R0 is None else R0).reshape(nu * nv, -1); E, c = [], []
    for a, b, k in ((I[:-1], I[1:], 2e-7), (I[:, :-1], I[:, 1:], 2e-7), (I[:-1, :-1], I[1:, 1:], 2e-5), (I[1:, :-1], I[:-1, 1:], 2e-5), (I[:-2], I[2:], raide), (I[:, :-2], I[:, 2:], raide)):
        E.append(np.c_[a.ravel(), b.ravel()]); c.append(np.full(a.size, k))
    E = np.vstack(E); return E, np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1), np.concatenate(c)


def tomber(X0, R0=None, cones=None, grille=None, tirer=(), fixes=(), duree=2.0, raide=4e-4, ep=.004, soi=None, mu=.45, sous=14, frein=.997, vent=None, g=9.81, vmax=3.0, bruit=.0015, graine=0, sol=None, laisse=None, relief=None, bavard="", couture=None):
    nu, nv = X0.shape[:2]; r = np.random.default_rng(graine); x = X0.reshape(-1, 3).astype(float) + r.normal(0, bruit, (nu * nv, 3)); E, L, c = liens(X0, R0, raide); w = np.ones(nu * nv)
    fixes = np.asarray(fixes, int).ravel(); w[fixes] = 0; x[fixes] = X0.reshape(-1, 3)[fixes]; S = Solveur(x, E, L, c, None, X0.reshape(-1, 3) if R0 is None else np.c_[R0.reshape(-1, 2), np.zeros(nu * nv)], w); n = int(duree * 60 * sous); dt = 1 / (60 * sous); etat = [None] * len(tirer)
    if cones is not None:
        a, b, ra, rb = (np.array(q, float) for q in zip(*cones)); cones = (a, b, ra, rb, np.zeros_like(a), np.zeros_like(a))
    for k in range(n):
        t = k * dt
        def main(s, t=t):
            for q, (i, but, t0, t1) in enumerate(tirer):
                if t < t0:
                    continue
                i = np.asarray(i, int).ravel()
                if etat[q] is None:
                    etat[q] = s.x[i].copy(); s.w[i] = 0
                f = min(1.0, (t - t0) / max(t1 - t0, 1e-6)); f = f * f * (3 - 2 * f); c = but(t) if callable(but) else np.asarray(but, float); s.x[i] = etat[q] * (1 - f) + c * f
            if laisse is not None:                                             # no point goes further from what holds it than the cloth allows
                i, anc, lg = laisse; d = s.x[i] - s.x[anc]; q = np.linalg.norm(d, axis=1); m = q > lg; s.x[i[m]] -= d[m] * (1 - lg[m] / q[m])[:, None]
            if relief is not None:                                             # uneven ground: heights on a regular grid, x0, y0, step, Z
                x0, y0, pas, Z = relief; i, j = np.clip((s.x[:, 0] - x0) / pas, 0, Z.shape[0] - 1.001), np.clip((s.x[:, 1] - y0) / pas, 0, Z.shape[1] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
                h = Z[a, b] * (1 - u) * (1 - v) + Z[a + 1, b] * u * (1 - v) + Z[a, b + 1] * (1 - u) * v + Z[a + 1, b + 1] * u * v + ep; m = s.x[:, 2] < h; s.x[m, 2] = h[m]; s.x[m, :2] += (s.p[m, :2] - s.x[m, :2]) * .75
            if couture is not None:                                            # edges sewn together
                couture(s)
            if sol is not None:
                b = s.x[:, 2] < sol + ep; s.x[b, 2] = sol + ep; s.x[b, :2] += (s.p[b, :2] - s.x[b, :2]) * .8
        S.pas(dt, grille, ep, mu, cones, soi if soi is not None else .010, .2, 2, g, frein, vmax, vent(t) if vent else (0, 0, 0), main)
    if bavard:
        v = np.linalg.norm(S.v, axis=1); print("%s : %d points, vitesse restante %.3f m/s" % (bavard, len(x), np.quantile(v, .95)), flush=True)
    return S.x.reshape(nu, nv, 3).copy()



def laisses(X, tenus, mou=1.01):
    """Leashes: for each point of a grid, the nearest held point through the cloth, and the length of cloth between the two."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    nu, nv = X.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); P = X.reshape(-1, 3); E = np.vstack([np.c_[a.ravel(), b.ravel()] for a, b in ((I[:-1], I[1:]), (I[:, :-1], I[:, 1:]), (I[:-1, :-1], I[1:, 1:]), (I[1:, :-1], I[:-1, 1:]), (I[:-1, :-2], I[1:, 2:]), (I[1:, :-2], I[:-1, 2:]))])
    L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); G = coo_matrix((np.r_[L, L], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (nu * nv,) * 2).tocsr(); d, _, src = dijkstra(G, indices=np.asarray(tenus).ravel(), min_only=True, return_predecessors=True); i = np.nonzero((d > 1e-6) & np.isfinite(d))[0]; return i, src[i], d[i] * mou


def garder(nom, f, **k):
    """Keeps a fall in build/drapes: long to compute, always the same."""
    import hashlib
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build/drapes"); os.makedirs(d, exist_ok=True); p = os.path.join(d, "%s_%s.npy" % (nom, hashlib.md5(repr(sorted(k.items())).encode()).hexdigest()[:10]))
    if not os.path.exists(p):
        np.save(p, f(**k))
    return np.load(p)


def longueurs(X):
    """Arc lengths of a grid along both directions (metres), averaged: its flat pattern, for the UVs."""
    a = np.linalg.norm(np.diff(X, axis=0), axis=2); b = np.linalg.norm(np.diff(X, axis=1), axis=2); u = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(a, 0)]); v = np.hstack([np.zeros((X.shape[0], 1)), np.cumsum(b, 1)]); return u - u.mean(0)[None], np.broadcast_to(v.mean(0)[None], u.shape)


def drape(nom, x, mat, taille, tris, ep=.0024, uv=None, lissage=1, dessus=0.0, decal=(0, 0), angle=80, garde=None):
    """The fallen sheet as an object: smoothed once, thinned, given a thickness and its UVs in metres."""
    import bpy
    from formes import make, lisser, apply
    nu, nv = x.shape[:2]; U, V = longueurs(x) if uv is None else uv
    for _ in range(lissage):
        y = x.copy(); y[1:-1] = y[1:-1] * .5 + (x[2:] + x[:-2]) * .25; z = y.copy(); z[:, 1:-1] = z[:, 1:-1] * .5 + (y[:, 2:] + y[:, :-2]) * .25; x = z
    o = make(nom, x.reshape(-1, 3).tolist(), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1) if garde is None or garde[i, j]], mat, True, [(U[i, j] / taille + decal[0], -V[i, j] / taille + decal[1]) for i in range(nu) for j in range(nv)])
    if garde is not None:                                                      # torn or worn away: loose points go
        import bmesh
        q = bmesh.new(); q.from_mesh(o.data); bmesh.ops.delete(q, geom=[p for p in q.verts if not p.link_faces], context="VERTS"); q.to_mesh(o.data); q.free()
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; apply(o)
    if ep:
        m = o.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = ep, dessus; apply(o)
    return lisser(o, angle)
