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


def tomber(X0, R0=None, cones=None, grille=None, tirer=(), fixes=(), duree=2.0, raide=4e-4, ep=.004, soi=None, mu=.45, sous=14, frein=.997, vent=None, g=9.81, vmax=3.0, bruit=.0015, graine=0, sol=None, bavard=""):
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
            if sol is not None:
                b = s.x[:, 2] < sol + ep; s.x[b, 2] = sol + ep; s.x[b, :2] += (s.p[b, :2] - s.x[b, :2]) * .8
        S.pas(dt, grille, ep, mu, cones, soi if soi is not None else .010, .2, 2, g, frein, vmax, vent(t) if vent else (0, 0, 0), main)
    if bavard:
        v = np.linalg.norm(S.v, axis=1); print("%s : %d points, vitesse restante %.3f m/s" % (bavard, len(x), np.quantile(v, .95)), flush=True)
    return S.x.reshape(nu, nv, 3).copy()
