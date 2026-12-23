"""Teryel's hair, second version: guide locks fall with the cloth solver on her head, shoulders and dress and push each other apart; every strand then follows its lock.

Grease gathers them into strings, some have felted into ropes, a few are still plaited with red wool, short broken hair stands along the forehead.
`python pipeline/cheveux_v2.py` writes build/cheveux_v2.npz.
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
import visage, cheveux
from champ import ss, noise as bruit
from etoffe import Grille, Solveur
from robe_v2 import CACHE as ROBE, normales, corps_solide

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); SORTIE = os.path.join(ROOT, "build/cheveux_v2.npz")
NG, NS, M, SEG = 1000, 13000, 44, 34
V = lambda *a: np.array(a, np.float32)


def grille(yeux, bones, h=.005):
    """Distance to skull, skin and clothes."""
    lo, hi = np.array((-.44, -.36, .60)), np.array((.44, .40, 2.06)); d = np.load(ROBE); X = np.vstack([d["robe_x"], d["fouta_x"]]).astype(np.float64); T = np.vstack([d["robe_t"], d["fouta_t"] + len(d["robe_x"])]); N = normales(X, T); R, P, f, _, fs = visage.tete(); n = visage.normals(P, f); ok = ~visage.vmask(len(P), f, fs, visage.BAG + visage.SOCKETS)
    g = Grille.maillage([(X, N, .001), ((P + yeux)[ok], n[ok], .0)], lo, hi, h); return Grille(gaussian_filter(g.D, .5), lo, h), X, T


def ondes(rng, n, m, L):
    """Natural shape of each lock, free of gravity: slow waves, tighter ones towards the tips, a few kinks where it was tied or torn."""
    t = np.linspace(0, 1, m)[None]; e = L[:, None] / (m - 1); s = t * L[:, None]; a = np.zeros((n, m, 2))
    for k in range(2):
        for f, amp in ((rng.uniform(4, 8, (n, 1)), rng.uniform(.10, .45, (n, 1))), (rng.uniform(11, 20, (n, 1)), rng.uniform(.10, .55, (n, 1)) * (.3 + t)), (rng.uniform(28, 46, (n, 1)), rng.uniform(.05, .45, (n, 1)) * t)):
            a[..., k] += amp * np.sin(s * f * 2 + rng.uniform(0, 6.28, (n, 1)))
        for _ in range(2):
            a[..., k] += rng.normal(0, .45, (n, 1)) * np.exp(-((t - rng.uniform(.25, .95, (n, 1))) / .03) ** 2)
    d = np.stack([np.sin(a[..., 0]), np.sin(a[..., 1]), -np.cos(a[..., 0]) * np.cos(a[..., 1])], -1); d /= np.linalg.norm(d, axis=2, keepdims=True); return np.concatenate([np.zeros((n, 1, 3)), np.cumsum(d[:, 1:] * e[..., None], 1)], 1)


def simuler(G, P0, L, w, rng, duree=1.5, soi=.0055):
    """P0: guides (n, m, 3). Lengths are kept and each lock keeps its own waves as far as its weight allows."""
    n, m = P0.shape[:2]; x = P0.reshape(-1, 3).astype(np.float64); i = np.arange(n * m).reshape(n, m); R0 = ondes(rng, n, m, L); E, l, c = [], [], []; t = np.linspace(0, 1, m)
    for k, (c0, c1) in ((1, (1e-8, 1e-8)), (2, (2e-6, 1.2e-5)), (5, (6e-6, 5e-5)), (9, (3e-5, 2.2e-4))):
        E.append(np.stack([i[:, :-k], i[:, k:]], -1).reshape(-1, 2)); l.append(np.linalg.norm(R0[:, k:] - R0[:, :-k], axis=2).ravel()); c.append(np.tile(c0 * (c1 / c0) ** np.minimum(1, t[:-k] * 3), n))
    r0 = np.stack([np.repeat(np.arange(n) * 1.0, m), np.zeros(n * m), (t[None] * L[:, None]).ravel()], 1); S = Solveur(x, np.vstack(E), np.concatenate(l), np.concatenate(c), np.repeat(np.arange(n), m), r0, w.ravel()); t0 = time.time(); N = int(duree * 660)
    for k in range(N):
        S.pas(1 / 660, G, .0022, .22, soi=soi, mu_soi=.05, tous=3, frein=.9975 if k < N * .7 else .992, vmax=2.0)
        if k % 330 == 329:
            print("   %.1f s : vitesse %.3f, %.0f s" % ((k + 1) / 660, np.linalg.norm(S.v, axis=1).mean(), time.time() - t0), flush=True)
    return S.x.reshape(n, m, 3)


def reposer(G, S, marge):
    """Nothing sinks into skin or cloth."""
    q = S.reshape(-1, 3).astype(np.float64); mg = np.repeat(marge, S.shape[1])
    for _ in range(3):
        d = G(q); k = np.nonzero(d < mg)[0]; g = np.stack([G(q[k] + e) - G(q[k] - e) for e in np.eye(3) * .004], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; q[k] += g * (mg[k] - d[k])[:, None]
    return q.reshape(S.shape)


def reperes(C):
    """Two directions across a curve, carried along it."""
    T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; a = np.zeros_like(C); a[..., 0] = 1; U = a - T * (a * T).sum(2, keepdims=True); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; return U, np.cross(T, U)


def coiffer(bones, yeux):
    t0 = time.time(); rng = np.random.default_rng(47); G, X, T = grille(yeux, bones); print("grille %.0f s" % (time.time() - t0), flush=True); R, P, f, _, fs = visage.tete(); P = P + yeux; cheveux.visage_origine = yeux; tree = BVHTree.FromPolygons(np.vstack([P, X]).tolist(), f.tolist() + (T + len(P)).tolist())
    gp, gr, gn = cheveux.tirage(rng, R, P, f, fs, NG); gd = [cheveux.chute(rng, tree, gp[i], gr[i], gn[i], rng.uniform(.004, .016)) for i in range(NG)]; C0 = np.stack([g[0] for g in gd]); cross = np.array([g[2] for g in gd]); L = np.linalg.norm(np.diff(C0, axis=1), axis=2).sum(1); k = rng.uniform(.80, 1.30, NG); C0 = gp[:, None] + (C0 - gp[:, None]) * k[:, None, None]; L = L * k
    C0 = reposer(G, C0, np.full(NG, .003)); w = np.ones((NG, M)); w[:, :2] = 0; Gd = simuler(G, C0, L, w, rng); print("guides %.0f s" % (time.time() - t0), flush=True)
    # grease: neighbouring guides are drawn into one string, more and more towards the tips
    nc = 300; cc = rng.choice(NG, nc, False); cote = np.sign(gr[:, 0] - .004); d = np.linalg.norm(Gd[:, None, 12] - Gd[cc][None, :, 12], axis=2) + (cote[:, None] != cote[cc][None]) * 1.0 + np.linalg.norm(gp[:, None] - gp[cc][None], axis=2) * .6; own = cc[d.argmin(1)]; a = np.linspace(0, 1, M)[None, :, None]; s = L[:, None, None] * a
    idx = np.clip(np.linspace(0, 1, M)[None] * (L / L[own])[:, None] * (M - 1), 0, M - 1.001); i0 = idx.astype(int); fr = (idx - i0)[..., None]; cible = Gd[own[:, None], i0] * (1 - fr) + Gd[own[:, None], i0 + 1] * fr; tir = rng.uniform(.35, .92, NG)[:, None, None] * ss(a.astype(np.float32), .10, .60) * (d.min(1) < .05)[:, None, None]; Gd = Gd * (1 - tir) + (cible + (Gd - cible) * .12) * tir
    # who gets what: ropes of felted hair, plaits, or loose hair
    av = np.nonzero((Gd[:, 30, 1] < -.10) & (np.abs(Gd[:, 30, 0]) > .05) & (L > .62) & ~cross)[0]; rng.shuffle(av); nattes = []
    for i in av:
        if all(np.linalg.norm(Gd[i, 25] - Gd[j, 25]) > .055 for j in nattes):
            nattes.append(i)
        if len(nattes) == 4:
            break
    reste = np.setdiff1d(np.nonzero(L > .5)[0], nattes); cordes = rng.choice(reste, 46, False); cordes = [i for i in cordes if not cross[i]]
    lots = []; ton = rng.beta(.42, 1.9, NG); meches_blanches = rng.random(NG) < .07; ton[meches_blanches] = rng.uniform(.85, 1.0, meches_blanches.sum()); ton = .30 * ton + .70 * ton[own]
    def courbe(g, seg, fin=1.0, t=None):
        t = np.linspace(0, 1, seg)[None] ** 1.12 * np.broadcast_to(np.asarray(fin, float), (len(g),))[:, None] * (M - 1); i = np.minimum(t.astype(int), M - 2); q = (t - i)[..., None]; return Gd[g[:, None], i] * (1 - q) + Gd[g[:, None], i + 1] * q
    # loose hair
    n = NS - 46 * 46 - 4 * 150 - 900; rp, rr, rn = cheveux.tirage(rng, R, P, f, fs, n); dd, near = cKDTree(gp).query(rp, 4); dd = dd + np.where(np.sign(gr[near][:, :, 0] - .004) != np.sign(rr[:, :1] - .004), .05, 0) + cross[near] * .010 + np.isin(near, nattes) * .02; g = near[np.arange(n), dd.argmin(1)]; fin = np.clip(rng.normal(.88, .14, n), .32, 1.0); base = courbe(g, SEG, fin); arc = np.linspace(0, 1, SEG)[None] ** 1.12
    off = rp - gp[g]; serre = rng.uniform(.70, .97, n)[:, None]; k = 1 - serre * ss(np.broadcast_to(arc, (n, SEG)).astype(np.float32), .02, .42); eff = ss(arc.astype(np.float32), .60, 1.0) * rng.uniform(0, 1, n)[:, None] ** 2.2 * 1.6; S = base + off[:, None] * (k + eff)[..., None]; fol = (rng.random(n) < .11).astype(float)[:, None]; ph = rng.random((n, 9)) * 6.28; ampl = (.0007 + .0056 * arc) * (1 + 4.2 * fol) * rng.uniform(.35, 1.5, n)[:, None]
    for ax in range(3):
        S[..., ax] += ampl * (np.sin(ph[:, ax:ax + 1] + arc * rng.uniform(8, 22, n)[:, None]) + .45 * np.sin(ph[:, ax + 3:ax + 4] + arc * rng.uniform(28, 60, n)[:, None])) * ss(arc.astype(np.float32), 0, .06) * (.6 if ax == 2 else 1)
    S[:, 0] = rp - rn * .0008; lots.append((S, g, rng.uniform(.00011, .00021, n), np.linalg.norm(off, axis=1), np.zeros(n)))
    # felted ropes
    for i in cordes:
        m = 46; c = np.repeat(courbe(np.array([i]), SEG, rng.uniform(.75, 1.0)), m, 0); U, W = reperes(c); r = rng.uniform(.0028, .0052) * np.sqrt(rng.random(m))[:, None]; tw = rng.random(m)[:, None] * 6.28 + arc * rng.uniform(20, 44) * rng.choice((-1, 1)); prof = (.55 + .45 * ss(arc.astype(np.float32), .0, .15)) * (1 - .55 * ss(arc.astype(np.float32), .75, 1)) * (1 + .22 * np.sin(arc * 38 + i) + .16 * np.sin(arc * 90 + i * 2)); S = c + (U * np.cos(tw)[..., None] + W * np.sin(tw)[..., None]) * (r * prof)[..., None] + bruit((c * 1).reshape(-1, 3).astype(np.float32) + np.repeat(rng.random((m, 1, 3)), SEG, 1).reshape(-1, 3).astype(np.float32), 160, 3, 2).reshape(m, SEG)[..., None] * .0011; lots.append((S, np.full(m, i), rng.uniform(.00014, .00024, m), r[:, 0], np.full(m, 1)))
    # plaits, one strand in twelve is red wool
    for i in nattes:
        m = 150; c = np.repeat(courbe(np.array([i]), SEG * 3, .96), m, 0); U, W = reperes(c); a3 = np.linspace(0, 1, SEG * 3)[None] ** 1.12; b = np.arange(m) % 3; g_ = a3 * L[i] / .0225 * math.pi + b[:, None] * 2 * np.pi / 3; e = (1 - .45 * a3) * ss(a3.astype(np.float32), .0, .05); q = rng.random(m) * 6.28; r = np.sqrt(rng.random(m)) * .0021; S = c + (U * (np.sin(g_) * .0043 * e + np.cos(q)[:, None] * r[:, None] * e)[..., None] + W * (np.sin(2 * g_) * .0021 * e + np.sin(q)[:, None] * r[:, None] * e)[..., None]); bout = ss(a3.astype(np.float32), .955, 1.0) * rng.uniform(.2, 1, m)[:, None] * .010; S += (U * np.cos(q)[:, None, None] + W * np.sin(q)[:, None, None]) * bout[..., None]
        lots.append((S, np.full(m, i), rng.uniform(.00016, .00026, m), r, np.where(rng.random(m) < .085, 3, 2)))
    # short broken hair along the forehead, the parting and the nape
    n = 900; rp, rr, rn = cheveux.tirage(rng, R, P, f, fs, n * 3); k = np.argsort(rng.random(len(rp)) + (rr[:, 1] > .05) * .6)[:n]; rp, rr, rn = rp[k], rr[k], rn[k]; dd, near = cKDTree(gp).query(rp); l = rng.uniform(.015, .085, n); dir_ = Gd[near, 4] - Gd[near, 0]; dir_ /= np.linalg.norm(dir_, axis=1, keepdims=True); d0 = dir_ + rn * rng.uniform(.15, .9, n)[:, None] + rng.normal(0, .35, (n, 3)); d0 /= np.linalg.norm(d0, axis=1, keepdims=True); a = np.linspace(0, 1, 12)[None, :, None]; cour = rng.normal(0, .5, (n, 3)) + [0, 0, -.55]; S = rp[:, None] + (d0[:, None] * a + cour[:, None] * a * a * .5) * l[:, None, None]; S[:, 0] = rp - rn * .0008; lots.append((S, near, rng.uniform(.00008, .00014, n), np.zeros(n) + .003, np.full(n, 4)))
    Pt, Ln, Wd, Cl, Oc = [], [], [], [], []
    for S, g, l, off, genre in lots:
        m, q = S.shape[:2]; S = reposer(G, S, rng.uniform(.0006, .0042, m)); S[:, 1:-1] = S[:, 1:-1] * .5 + (S[:, :-2] + S[:, 2:]) * .25 if q == SEG else S[:, 1:-1]; a = np.linspace(0, 1, q)[None]; gris = np.clip(ton[g] + rng.normal(0, .15, m), 0, 1) ** 1.25; c = V(.017, .0125, .0110) * (1 - gris[:, None]) + V(.345, .318, .280) * gris[:, None]; c = c[:, None] * (1.10 - .30 * a[..., None]) * rng.uniform(.72, 1.22, m)[:, None, None]; po = np.clip(bruit(S.reshape(-1, 3).astype(np.float32), 14, 6, 2).reshape(m, q) * .7 + .1, 0, 1)[..., None] * .5 * ss(a.astype(np.float32), .05, .5)[..., None]; c = c * (1 - po) + V(.060, .046, .033) * po
        if (genre == 1).all():
            c = c * .8 + V(.050, .036, .026) * .25
        c = np.where((genre == 3)[:, None, None], V(.150, .018, .014), c); oc = np.clip(.40 + .60 * off / max(np.quantile(off, .8), 1e-6), 0, 1)[:, None] * (.55 + .45 * ss(a.astype(np.float32), 0, .12)); wd = l[:, None] * (1 - ss(a.astype(np.float32), .72, 1.0) * .82) * (.75 + .25 * ss(a.astype(np.float32), 0, .05))
        Pt.append(S.reshape(-1, 3)); Ln.append(np.full(m, q)); Wd.append(np.broadcast_to(wd, (m, q)).ravel()); Cl.append(np.broadcast_to(c, (m, q, 3)).reshape(-1, 3)); Oc.append(np.broadcast_to(oc, (m, q)).ravel())
    print("%d brins, %.0f s" % (sum(len(l) for l in Ln), time.time() - t0)); return [np.concatenate(k) for k in (Pt, Ln, Wd, Cl, Oc)] + [Gd]


if __name__ == "__main__":
    import teryel
    bpy.ops.wm.read_factory_settings(use_empty=True); p, l, w, c, o, g = coiffer(teryel.BONES, teryel.YEUX); np.savez_compressed(SORTIE, p=p.astype(np.float32), l=l.astype(np.int32), w=w.astype(np.float32), c=c.astype(np.float32), o=o.astype(np.float32), g=g.astype(np.float32)); print(p.min(0), p.max(0))
