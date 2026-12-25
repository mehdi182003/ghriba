"""Teryel's skeleton in numpy: forward kinematics, two-bone inverse kinematics for arms and legs, and the curves used to write her movements.

Every array has one row per frame. Rotations are 3x3, in the axes of the house (she faces -Y, her left is +X, Z up).
A bone's turn is told in the rest pose, about its head, the parent already posed: G[b] = G[parent] @ R[b].
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

IPS = 30
A = lambda *a: np.array(a, np.float64)
AVANT, GAUCHE, HAUT = A(0, -1, 0), A(1, 0, 0), A(0, 0, 1)


QUATRE = os.environ.get("TERYEL") == "4"                                          # her fourth version, broad and heavy: see carrure.py


def os_repos():
    import teryel
    if QUATRE:
        import carrure
        return {k: (np.array(a, float), np.array(b, float), p) for k, (a, b, p) in carrure.os4().items()}
    return {k: (np.array(a, float), np.array(b, float), p) for k, (a, b, p) in teryel.BONES.items()}


# ---------------------------------------------------------------- small algebra, all vectorised on frames
def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def rot(axe, deg):
    """Rotation matrices about one fixed axis (vector) or one axis per frame, degrees per frame."""
    a = np.radians(np.asarray(deg, float)); u = unit(np.asarray(axe, float)); u = np.broadcast_to(u, a.shape + (3,)); c, s = np.cos(a), np.sin(a); x, y, z = u[..., 0], u[..., 1], u[..., 2]; k = 1 - c
    return np.stack([np.stack([c + x * x * k, x * y * k - z * s, x * z * k + y * s], -1), np.stack([y * x * k + z * s, c + y * y * k, y * z * k - x * s], -1), np.stack([z * x * k - y * s, z * y * k + x * s, c + z * z * k], -1)], -2)


def euler(tangage=0.0, roulis=0.0, lacet=0.0, n=None):
    """Lean forward, tilt to her left, turn to her left, in degrees; turned first, then tilted, then leant."""
    n = n or max(np.size(tangage), np.size(roulis), np.size(lacet)); f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)); return rot(HAUT, f(lacet)) @ rot(AVANT, -f(roulis)) @ rot(GAUCHE, f(tangage))


def ap(M, v):
    return np.einsum("...ij,...j->...i", M, v)


def repere(d, n):
    """Orthonormal frame: first axis along d, second the part of n across it."""
    d = unit(d); n = unit(n - d * (n * d).sum(-1, keepdims=True)); return np.stack([d, n, np.cross(d, n)], -1)


def tr(M):
    return np.swapaxes(M, -1, -2)


def quat(M):
    """Matrices to quaternions (w x y z), continuous in time."""
    from scipy.spatial.transform import Rotation as R
    q = R.from_matrix(M).as_quat()[:, [3, 0, 1, 2]]
    for i in range(1, len(q)):
        if (q[i] * q[i - 1]).sum() < 0:
            q[i] = -q[i]
    return q


def melange(Ma, Mb, w):
    """Between two orientations, w in 0..1 per frame."""
    from scipy.spatial.transform import Rotation as R
    d = R.from_matrix(tr(Ma) @ Mb).as_rotvec(); return Ma @ R.from_rotvec(d * np.broadcast_to(np.asarray(w, float), (len(Ma),))[:, None]).as_matrix()


# ---------------------------------------------------------------- curves
def ss(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def cles(t, K, boucle=None):
    """Curve through keys (time, value[, sharpness]). Monotone between keys: it never overshoots by itself. `boucle`: length of a loop."""
    from scipy.interpolate import PchipInterpolator
    K = sorted(K, key=lambda k: k[0]); T = A(*[k[0] for k in K]); V = np.array([np.atleast_1d(k[1]) for k in K], float)
    if boucle:
        T = np.concatenate([T - boucle, T, T + boucle]); V = np.concatenate([V] * 3)
        k = np.r_[True, np.diff(T) > 1e-6]; T, V = T[k], V[k]
    if len(T) == 1:
        r = np.repeat(V, len(t), 0)
    else:
        r = PchipInterpolator(T, V, axis=0, extrapolate=False)(np.clip(t, T[0], T[-1]))
        if not boucle:                                                          # flat ends: starts and stops at rest
            for i in range(len(T) - 1):
                m = (t >= T[i]) & (t <= T[i + 1])
                if i in (0, len(T) - 2):
                    u = (t[m] - T[i]) / (T[i + 1] - T[i]); e = u * u * (3 - 2 * u); w = (1 - u if i == 0 else u)[:, None]; r[m] = r[m] * (1 - w) + (V[i] + (V[i + 1] - V[i]) * e[:, None]) * w
    return r[:, 0] if r.shape[1] == 1 else r


def bruit(t, f, graine=0, boucle=None, d=1):
    """Smooth noise around 0, about -1..1; it loops if asked."""
    r = np.random.default_rng(graine); out = np.zeros((len(t), d))
    if boucle:
        for k in range(1, max(2, int(round(f * boucle * 2))) + 1):
            a = math.exp(-.5 * ((k / boucle) / f) ** 2); out += a * np.sin(2 * math.pi * k * t[:, None] / boucle + r.uniform(0, 6.28, d)) * r.normal(0, 1, d)
        out /= max(1e-6, np.sqrt((out ** 2).mean())) * 1.7
    else:
        for k in range(7):
            out += np.sin(2 * math.pi * t[:, None] * f * r.uniform(.25, 1.35) + r.uniform(0, 6.28, d)) / 3.2
    return out[:, 0] if d == 1 else out


def ressort(x, f=2.0, z=.45, boucle=False, ips=IPS):
    """Follows x like a mass on a spring: late, and it overshoots when z < 1. f in hertz."""
    x = np.asarray(x, float); un = x.ndim == 1; x = x[:, None] if un else x; n = len(x); X = np.concatenate([x] * 3) if boucle else x; y = X[0].copy(); v = np.zeros_like(y); out = np.empty_like(X); w = 2 * math.pi * f; S = 8; dt = 1 / ips / S
    for i in range(len(X)):
        a = X[i - 1] if i else X[0]
        for s in range(S):
            c = a + (X[i] - a) * (s + 1) / S; v += (w * w * (c - y) - 2 * z * w * v) * dt; y = y + v * dt
        out[i] = y
    out = out[2 * n:] if boucle else out; return out[:, 0] if un else out


def coup(t, t0, monte=.05, descend=.25):
    """A jolt: up in `monte`, back in `descend`."""
    u = np.asarray(t, float) - t0; return np.where(u < 0, 0, np.where(u < monte, ss(u, 0, monte), np.exp(-np.maximum(u - monte, 0) / descend * 2.5)))


# ---------------------------------------------------------------- the rig
class Squelette:
    def __init__(s):
        s.os = os_repos(); s.noms = list(s.os); s.parent = {k: v[2] for k, v in s.os.items()}; s.tete = {k: v[0] for k, v in s.os.items()}; s.bout = {k: v[1] for k, v in s.os.items()}
        s.par = {}
        for c, n in ((1, "L"), (-1, "R")):
            for haut, bas in (("arm", "fore"), ("thigh", "shin")):
                a, b, e = s.tete[haut + n], s.tete[bas + n], s.bout[bas + n]; u, v = unit(b - a), unit(e - b); s.par[haut + n] = dict(l1=np.linalg.norm(b - a), l2=np.linalg.norm(e - b), F1=repere(u, np.cross(u, v)), F2=repere(v, np.cross(u, v)))
            d = s.bout["hand" + n] - s.tete["hand" + n]; s.par["hand" + n] = repere(d, A(-c, 0, 0))                     # first axis: towards the fingers; second: out of the palm

    def poser(s, R, bassin, racine_p, racine_R):
        """Turns told bone by bone -> global turns G and places of the heads P."""
        n = len(racine_p); I = np.broadcast_to(np.eye(3), (n, 3, 3)); G, P = {}, {}
        for b in s.noms:
            p = s.parent[b]
            if p is None:
                G[b] = racine_R; P[b] = racine_p + ap(racine_R, s.tete[b])
                continue
            P[b] = P[p] + ap(G[p], s.tete[b] - s.tete[p] + (bassin if b == "hips" else 0)); G[b] = G[p] @ R.get(b, I)
        return G, P

    def deux_os(s, haut, S, C, pole):
        """Turns of the two bones of a limb whose root is at S and whose end must reach C, the joint pointing to `pole` (direction). Returns G1, G2, the joint and the end really reached."""
        q = s.par[haut]; l1, l2 = q["l1"], q["l2"]; d = C - S; L = np.linalg.norm(d, axis=-1); lim = (l1 + l2) * .9985; Lc = np.where(L > lim * .97, lim * .97 + (lim - lim * .97) * (1 - np.exp(-(L - lim * .97) / (lim * .03))), np.maximum(L, abs(l1 - l2) + .02)); u = unit(d)
        c = np.clip((l1 * l1 + Lc * Lc - l2 * l2) / (2 * l1 * Lc), -1, 1); h = unit(pole - u * (pole * u).sum(-1, keepdims=True)); E = S + u * (l1 * c)[:, None] + h * (l1 * np.sqrt(1 - c * c))[:, None]; W = S + u * Lc[:, None]
        a, b = unit(E - S), unit(W - E); ax = np.cross(a, b); ax = np.where(np.linalg.norm(ax, axis=-1, keepdims=True) > 1e-5, ax, np.cross(h, -u) * -1); return repere(a, ax) @ q["F1"].T, repere(b, ax) @ q["F2"].T, E, W


def peau_glb(chemin):
    """Points, triangles, joints, weights and material index of a skinned glb, in Blender axes: for quick looks without Blender."""
    import json, struct
    b = open(chemin, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def lire(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; d = T[a["componentType"]]; k = N[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride", 0) or d().itemsize * k
        return np.ndarray((a["count"], k), d, B, o, (p, d().itemsize)).copy()
    V, F, J, W, M = [], [], [], [], []; k = 0; noms = [g["nodes"][j]["name"] for j in g["skins"][0]["joints"]]
    for m in g["meshes"]:
        for p in m["primitives"]:
            q = p["attributes"]; v = lire(q["POSITION"]); V.append(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)); f = lire(p["indices"]).reshape(-1, 3).astype(np.int64); F.append(f + k); J.append(lire(q["JOINTS_0"])); w = lire(q["WEIGHTS_0"]).astype(np.float32); W.append(w / w.sum(1, keepdims=True)); M += [g["materials"][p["material"]]["name"]] * len(f); k += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(J).astype(np.int64), np.vstack(W), np.array(M), noms


def deformer(V, J, W, noms, G, P, tete, i):
    """Skinned points at frame i."""
    M = np.stack([G[b][i] for b in noms]); T = np.stack([P[b][i] - G[b][i] @ tete[b] for b in noms]); X = np.zeros_like(V, np.float64)
    for k in range(4):
        j = J[:, k]; X += W[:, k:k + 1] * (np.einsum("nij,nj->ni", M[j], V) + T[j])
    return X
