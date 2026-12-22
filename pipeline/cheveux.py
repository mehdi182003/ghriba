"""Teryel's hair, strand by strand: guide locks fall under gravity on her head, back and dress, then every strand follows its lock.

`python pipeline/cheveux.py` writes build/cheveux.npz (centre lines); the engine turns them into camera-facing ribbons.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import visage
from champ import ss, noise as bruit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NG, NS, SEG = 330, 7200, 26                        # locks, strands, points per strand
V = lambda *a: np.array(a, np.float32)


def tirage(rng, R, P, f, fs, n):
    """Random roots over the scalp: thin on top, thicker at the hairline and the sides."""
    line = np.interp(R[:, 1], [-.02, .0, .03, .055, .09, .13, .18], [.083, .081, .057, .013, -.014, -.036, -.048])
    h = R[:, 2] - line - .006 * np.exp(-((np.abs(R[:, 0]) - .045) / .016) ** 2) * (R[:, 1] < .04) + bruit(R, 90, 3, 2) * .004
    ok = (h > 0) & ~visage.vmask(len(R), f, fs, (3, 4, 5, 6, 7)); q = f[ok[f].all(1)]
    a = np.linalg.norm(np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 1]]), axis=1); c = R[q].mean(1)
    bald = np.exp(-(((c[:, 0] - .012) / .030) ** 2 + ((c[:, 1] - .075) / .050) ** 2)) * (c[:, 2] > .05)              # she tears it out
    a = a * (1 - .72 * bald) * (1 + .5 * bruit(c.astype(np.float32), 45, 9, 2))
    k = rng.choice(len(q), n, p=np.maximum(a, 0) / np.maximum(a, 0).sum()); w = rng.dirichlet((1, 1, 1, 1), n).astype(np.float32)
    N = visage.normals(P, f)
    return (P[q[k]] * w[..., None]).sum(1), (R[q[k]] * w[..., None]).sum(1), N[q[k]].mean(1)


def chute(rng, tree, p, r, n, off):
    """One lock: leaves the parting, clings to the skull, then hangs."""
    s = np.sign(r[0] - .004) or 1.0
    front = r[1] < .075 and rng.random() < (.88 if r[1] < .045 else .45)                                             # forward of the shoulder, or down the back
    cross = r[1] < .03 and rng.random() < .10                                                                       # crosses her face
    d = V(s * (1.0 if r[1] < .10 else .30), .10 if front else .75, .05)
    if cross:
        d = V(s * .30, -.45, -.10)
    d = d - n * (d @ n); d = d / np.linalg.norm(d) + n * .10
    L = rng.uniform(.62, 1.02) if rng.random() < .75 else rng.uniform(.30, .62); m = 44; st = L / (m - 1)
    ph = rng.random(4) * 6.28; k1, k2 = rng.uniform(.18, .34), rng.uniform(.45, .8); amp = rng.uniform(.06, .20)
    pts = [p]; nn = [n]
    for j in range(m - 1):
        t = j / m; q = pts[-1] - visage_origine
        g = .10 + .34 * min(1, j * st / .10)
        d = d / np.linalg.norm(d) * (1 - g) + V(0, 0, -1) * g
        d = d + V(math.sin(ph[0] + j * k1), .8 * math.sin(ph[1] + j * k1 * 1.1), 0) * amp * (.3 + t) + V(math.sin(ph[2] + j * k2), math.sin(ph[3] + j * k2), 0) * .05
        if not cross and q[1] < .05 and -.15 < q[2] < .09 and abs(q[0]) < .058:
            d[0] += s * .42
        if front and q[2] < -.12:
            d[1] -= .16 * (1 - t)                                                                                    # over the collarbone
            d[0] -= s * .05
        elif not front and q[2] < .0:
            d[1] += .12
        d = d / np.linalg.norm(d); x = pts[-1] + d * st
        for _ in range(3):
            h = tree.find_nearest(Vector(x), .15)
            if h[0] is None:
                break
            c, hn = np.array(h[0], np.float32), np.array(h[1], np.float32); sd = (x - c) @ hn
            if sd >= off * (1 + t):
                break
            x = c + hn * off * (1 + t) * 1.02; nn[-1] = hn
        d = x - pts[-1]; pts.append(x); nn.append(nn[-1])
    return np.array(pts, np.float32), np.array(nn, np.float32), cross


def coiffer(corps_v, corps_f, origine):
    global visage_origine
    visage_origine = origine
    rng = np.random.default_rng(31)
    R, P, f, _, fs = visage.tete(); P = P + origine
    tree = BVHTree.FromPolygons(np.vstack([P, corps_v]).tolist(), f.tolist() + (np.asarray(corps_f) + len(P)).tolist())
    gp, gr, gn = tirage(rng, R, P, f, fs, NG)
    G = [chute(rng, tree, gp[i], gr[i], gn[i], rng.uniform(.0025, .011)) for i in range(NG)]
    path = np.stack([g[0] for g in G]); cross = np.array([g[2] for g in G])
    rp, rr, rn = tirage(rng, R, P, f, fs, NS)
    d, near = cKDTree(gp).query(rp, 3); d2 = d + np.where(np.sign(gr[near][:, :, 0] - .004) != np.sign(rr[:, :1] - .004), .05, 0) + cross[near] * .012   # never across the parting
    g = near[np.arange(NS), d2.argmin(1)]
    t = np.linspace(0, 1, SEG) ** 1.15; m = path.shape[1]; end = np.clip(rng.normal(.86, .16, NS), .30, 1.0)
    x = t[None] * end[:, None] * (m - 1); i = np.minimum(x.astype(int), m - 2); w = (x - i)[..., None]
    base = path[g[:, None], i] * (1 - w) + path[g[:, None], i + 1] * w
    off = rp - gp[g]; arc = x / (m - 1)
    clump = 1 - rng.uniform(.62, .95, NS)[:, None] * ss(arc, .03, .50)                                               # strands gather, then fray
    fray = ss(arc, .55, 1.0) * rng.uniform(0, 1, NS)[:, None] ** 2 * 1.3
    S = base + off[:, None] * (clump + fray)[..., None]
    fly = (rng.random(NS) < .09)[:, None] * 1.0; ph = rng.random((NS, 6)) * 6.28
    a = (.0010 + .0060 * arc) * (1 + 3.2 * fly) * rng.uniform(.4, 1.6, NS)[:, None]
    for ax in range(3):
        S[..., ax] += a * (np.sin(ph[:, ax:ax + 1] + arc * rng.uniform(10, 30, NS)[:, None]) + .5 * np.sin(ph[:, ax + 3:ax + 4] + arc * rng.uniform(35, 80, NS)[:, None])) * ss(arc, 0, .06) * (.7 if ax == 2 else 1)
    S[:, 0] = rp - rn * .0008
    lay = rng.uniform(.0007, .0045, NS)                                                                              # nothing sinks into skin or cloth
    for a_ in range(NS):
        for b in range(1, SEG):
            p = S[a_, b]; h = tree.find_nearest(Vector(p), .02)
            if h[0] is not None:
                c, hn = np.array(h[0], np.float32), np.array(h[1], np.float32); sd = (p - c) @ hn
                if sd < lay[a_]:
                    S[a_, b] = c + hn * lay[a_]
    S[:, 1:-1] = S[:, 1:-1] * .5 + (S[:, :-2] + S[:, 2:]) * .25
    # colour: filthy near-black, whole locks gone grey, dusty ends
    lock = rng.beta(.55, 1.5, NG)[g]; grey = np.clip(lock + rng.normal(0, .16, NS), 0, 1) ** 1.2
    tone = V(.020, .015, .013) * (1 - grey[:, None]) + V(.330, .305, .270) * grey[:, None]
    C = tone[:, None] * (1.12 - .35 * arc[..., None]) * rng.uniform(.75, 1.2, NS)[:, None, None]
    depth = np.linalg.norm(off, axis=1); occ = np.clip(.45 + .55 * depth / np.quantile(depth, .8), 0, 1)[:, None] * (.55 + .45 * ss(arc, 0, .12))
    W = (rng.uniform(.00030, .00062, NS)[:, None] * (1 - ss(arc / end[:, None], .70, 1.0) * .85) * (.75 + .25 * ss(arc, 0, .05))).astype(np.float32)
    return S.astype(np.float32), W, C.astype(np.float32), occ.astype(np.float32)


if __name__ == "__main__":
    import teryel, robe
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P, f, H, hf = robe.soutien(teryel.BONES, teryel.YEUX); d = np.load(robe.CACHE)
    k = P[:, 2] > .9
    S, W, C, O = coiffer(np.vstack([P, d["v"]]), np.vstack([f, d["f"] + len(P)]), teryel.YEUX)
    os_ = ["head", "neck", "chest", "spine", "hips"]; q = S.reshape(-1, 3)
    D = np.stack([np.maximum(teryel.capsule(q, *teryel.BONES[b][:2], 0.0), .01) for b in os_], 1); D[:, 0] *= .55
    B = (D.min(1, keepdims=True) / D) ** 3; hd = ss(q[:, 2], 1.70, 1.80)[:, None]; B[:, 1:] *= 1 - hd; B[B < .02] = 0; B /= B.sum(1, keepdims=True)
    np.savez_compressed(os.path.join(ROOT, "build/cheveux.npz"), p=S, w=W, c=C, o=O, b=B.astype(np.float32), os=np.array(os_))
    # raw floats for the engine tool: point, width, colour, occlusion, five bone weights
    raw = np.concatenate([q, W.reshape(-1, 1), C.reshape(-1, 3), O.reshape(-1, 1), B], 1).astype("<f4")
    open(os.path.join(ROOT, "build/cheveux.bin"), "wb").write(np.array([S.shape[0], S.shape[1]], "<i4").tobytes() + raw.tobytes())
    print("cheveux", S.shape, S.reshape(-1, 3).min(0), S.reshape(-1, 3).max(0))
