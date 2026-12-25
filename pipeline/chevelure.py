"""Teryel's hair in movement: the thousand guides of cheveux_v2 fall, swing and lag behind her head on any clip; the 13 000 strands follow the guides nearest to them.

Used for the pictures and the films. In Unreal the groom has its own simulation: the settings that match this one are in docs/OBJETS.md.
`python pipeline/chevelure.py course,s_effondre` writes build/drape/ch_<clip>.npz.
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit, prange
from squelette import *
from acteur import SQ
from drape import CORPS, D, Vue

NP = 22                                                                          # points kept on each guide
TETE = [((0, -.100, 1.880), .093), ((0, -.140, 1.872), .082), ((0, -.165, 1.800), .055), ((0, -.045, 1.72), .056)]
if QUATRE:
    import carrure
    TETE = [(tuple(carrure.porter("head", c)), r * carrure.TETE) for c, r in TETE]


def guides():
    g = np.load(os.path.join(os.path.dirname(D), "cheveux_v2.npz"))["g"].astype(np.float64); s = np.concatenate([np.zeros((len(g), 1)), np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=2), 1)], 1); out = np.empty((len(g), NP, 3))
    for i in range(len(g)):
        t = np.linspace(0, 1, NP) ** 1.12 * s[i, -1]; out[i] = np.stack([np.interp(t, s[i], g[i, :, k]) for k in range(3)], 1)
    return out


@njit(parallel=True, cache=True, fastmath=True)
def _pas(x, v, rac, dirs, L, A, B, rA, rB, vA, vB, frac, dt, sub, vent, sol, mu, raide):
    """One frame of every strand, sub steps inside. rac (sub+1, n, 2, 3): root and second point; dirs (sub+1, n, m, 3): where each link would like to point. frac: share of each collider's radius a point keeps to."""
    n, m = x.shape[0], x.shape[1]; q = len(rA)
    for i in prange(n):
        p = np.empty((m, 3)); d = np.empty((m, 3))
        for s in range(1, sub + 1):
            u = s / sub
            for k in range(3):
                p[0, k] = rac[s, i, 0, k]; p[1, k] = rac[s, i, 1, k]; d[0, k] = 0; d[1, k] = 0
            for j in range(2, m):
                for k in range(3):
                    p[j, k] = x[i, j, k] + dt * (v[i, j, k] + dt * (-9.81 if k == 2 else 0.0)) + dt * vent[k] * .012 * j / m
                e = raide * np.exp(-(j - 2) / 3.2) + .0012                       # hair remembers how it leaves the head
                for k in range(3):
                    p[j, k] += e * (p[j - 1, k] + dirs[s, i, j, k] * L[i, j] - p[j, k])
                a0, a1, a2 = p[j, 0], p[j, 1], p[j, 2]
                for tour in range(2):
                    dx, dy, dz = p[j, 0] - p[j - 1, 0], p[j, 1] - p[j - 1, 1], p[j, 2] - p[j - 1, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; f = L[i, j] / l; p[j, 0] = p[j - 1, 0] + dx * f; p[j, 1] = p[j - 1, 1] + dy * f; p[j, 2] = p[j - 1, 2] + dz * f
                    for c in range(q):
                        w0 = 1 - u; ax, ay, az = A[c, 0] - vA[c, 0] * w0, A[c, 1] - vA[c, 1] * w0, A[c, 2] - vA[c, 2] * w0; hx, hy, hz = B[c, 0] - vB[c, 0] * w0 - ax, B[c, 1] - vB[c, 1] * w0 - ay, B[c, 2] - vB[c, 2] * w0 - az; ex, ey, ez = p[j, 0] - ax, p[j, 1] - ay, p[j, 2] - az; t = (ex * hx + ey * hy + ez * hz) / (hx * hx + hy * hy + hz * hz + 1e-9); t = min(1.0, max(0.0, t)); gx, gy, gz = ex - t * hx, ey - t * hy, ez - t * hz; r = (rA[c] + (rB[c] - rA[c]) * t) * frac[i, j, c]; l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
                        if l < r:
                            f = r / l - 1; p[j, 0] += gx * f; p[j, 1] += gy * f; p[j, 2] += gz * f
                            fr = min(1.0, mu * (r - l) / (L[i, j] * .02 + 1e-9)) * .22       # it clings to the wool
                            for k in range(3):
                                vc = (vA[c, k] + (vB[c, k] - vA[c, k]) * t) / (dt * sub); p[j, k] -= (p[j, k] - x[i, j, k] - vc * dt) * fr
                    if p[j, 2] < sol:
                        p[j, 2] = sol; p[j, 0] += (x[i, j, 0] - p[j, 0]) * .30; p[j, 1] += (x[i, j, 1] - p[j, 1]) * .30
                d[j, 0], d[j, 1], d[j, 2] = p[j, 0] - a0, p[j, 1] - a1, p[j, 2] - a2
            for j in range(2, m):                                                # follow the leader, the pull handed on so that nothing drags
                for k in range(3):
                    c = -.92 * d[j + 1, k] if j + 1 < m else 0.0; v[i, j, k] = (p[j, k] - x[i, j, k] + c) / dt
                l = np.sqrt(v[i, j, 0] ** 2 + v[i, j, 1] ** 2 + v[i, j, 2] ** 2); f = .9965 if l < 9 else 9 / l
                for k in range(3):
                    v[i, j, k] *= f; x[i, j, k] = p[j, k]
            for j in range(2):
                for k in range(3):
                    x[i, j, k] = p[j, k]


def simuler(a, vite=1):
    """Guides on every frame of a clip: (frames, guides, points, 3)."""
    g = guides()[::vite]; V = Vue(a); n = len(g); cc = [("head", c, c, r, r) for c, r in TETE] + [(b, u, v, r + .020, s + .020) for b, u, v, r, s in CORPS if b[:-1] not in ("foot", "shin")]; os_ = [c[0] for c in cc]; U, W = (np.array([c[k] for c in cc], float) for k in (1, 2)); W = W + (np.abs(W - U).sum(1) == 0)[:, None] * 1e-5; rA, rB = np.array([c[3] for c in cc]), np.array([c[4] for c in cc])
    lieu = lambda i: tuple(np.stack([V.P[b][i] + V.G[b][i] @ (q - SQ.tete[b]) for b, q in zip(os_, X)]) for X in (U, W)); frac = np.empty((n, NP, len(cc)))
    for c in range(len(cc)):                                                     # never asks for more room than the combed hair had
        d = W[c] - U[c]; t = np.clip(((g - U[c]) @ d) / (d @ d), 0, 1); e = np.linalg.norm(g - U[c] - t[..., None] * d, axis=2); frac[:, :, c] = np.clip((e - .001) / (rA[c] + (rB[c] - rA[c]) * t), .0, 1)
    frac = np.minimum.accumulate(frac[:, ::-1], 1)[:, ::-1] * .5 + frac * .5; frac = np.maximum(frac, .55); h = SQ.tete["head"]; L = np.r_["1", np.zeros((n, 1)), np.linalg.norm(np.diff(g, axis=1), axis=2)]; dr = np.concatenate([np.zeros((n, 1, 3)), np.diff(g, axis=1)], 1) / np.maximum(L, 1e-9)[..., None]; tete = lambda R, p: (g[:, :2] - h) @ R.T + p; bout = max(np.linalg.norm(np.diff(V.P["head"], axis=0), axis=1).max(), 1e-3); sub = int(np.clip(np.ceil(bout / .012), 8, 24)); dt = 1 / IPS / sub; x = (g - h) @ V.G["head"][0].T + V.P["head"][0]; v = np.zeros_like(x) + V.v0; out = []; rng = np.random.default_rng(8); vt = np.zeros(3); A0, B0 = lieu(0); R0, p0 = V.G["head"][0], V.P["head"][0]; t0 = time.time()
    for i in range(V.n):
        R1, p1 = V.G["head"][i], V.P["head"][i]; A1, B1 = lieu(i); vt = vt * .93 + rng.normal(0, .12, 3); us = np.linspace(0, 1, sub + 1); rs = []
        for u in us:
            M = R0 + (R1 - R0) * u; a_, _, c_ = np.linalg.svd(M); rs.append(a_ @ c_)
        rac = np.stack([tete(M, p0 + (p1 - p0) * u) for M, u in zip(rs, us)]); dirs = np.stack([dr @ M.T for M in rs]); _pas(x, v, rac, dirs, L, A1, B1, rA, rB, A1 - A0, B1 - B0, frac, dt, sub, vt, .006, .30, .10); R0, p0, A0, B0 = R1, p1, A1, B1
        if i >= V.debut and len(out) < a.n:
            out.append(x.astype(np.float32))
    out = np.array(out); 
    if a.boucle:
        pas = a.racine[-1] - a.racine[0]; out -= (V.P["root"][V.debut] - a.P["root"][0]).astype(np.float32); q = min(a.n // 2, 14); e = ss(np.arange(a.n), a.n - 1 - q, a.n - 1)[:, None, None, None]; out = (out + e * ((out[0] + pas) - out[-1])).astype(np.float32)
    print("cheveux %-16s %d images, %d sous-pas, %.0f s" % (a.nom, a.n, sub, time.time() - t0), flush=True); return out


def attacher():
    """For every point of the 13 000 strands: three guides, their shares, the place along them, and the gap at rest."""
    from scipy.spatial import cKDTree
    d = np.load(os.path.join(os.path.dirname(D), "cheveux_v2.npz")); p, l = d["p"].astype(np.float64), d["l"]; g = guides(); b = np.r_[0, np.cumsum(l)]; brin = np.repeat(np.arange(len(l)), l); u = (np.arange(len(p)) - b[brin]) / np.maximum(l[brin] - 1, 1); sig = lambda P: P.reshape(len(P), -1)
    q = np.stack([p[b[:-1] + np.round((l - 1) * t).astype(int)] for t in (0, .08, .25, .5, .8, 1)], 1); e = np.stack([g[:, int(round((NP - 1) * t))] for t in (0, .08, .25, .5, .8, 1)], 1); w = np.array([1.6, 1.2, 1, .8, .6, .5])[None, :, None]; dd, k = cKDTree(sig(e * w)).query(sig(q * w), 3); w = 1 / (dd + .004) ** 2; w /= w.sum(1, keepdims=True); s = u * (NP - 1); j = np.minimum(s.astype(int), NP - 2); f = s - j; return dict(brin=brin, k=k, w=w, j=j, f=f, g=g, p=p, l=l)


def meches(T, x, R, P):
    """The strands on one frame. x: guides of that frame; R, P: turn and place of the head bone."""
    h = SQ.tete["head"]; ec = x - ((T["g"] - h) @ R.T + P); b, j, f = T["brin"], T["j"], T["f"][:, None]; out = (T["p"] - h) @ R.T + P
    for c in range(3):
        k = T["k"][b, c]; out += T["w"][b, c][:, None] * (ec[k, j] * (1 - f) + ec[k, j + 1] * f)
    return out.astype(np.float32)


if __name__ == "__main__":
    import mouvements
    for nom in sys.argv[1].split(","):
        np.savez(os.path.join(D, "ch_" + nom + ".npz"), x=simuler(mouvements.jouer(nom)))
