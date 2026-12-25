"""Her new build: broad, heavy, long-armed. One smooth change of the rest shape, applied alike to the skin, the cloth, the hair and the 52 bones.

Everything is told at the scale of the third version; the finished model is then enlarged by GRANDEUR. The movements, their timing and their
distances therefore stay those of the third version enlarged by as much, which is what the game already plays.
Set TERYEL=4 in the environment (teryel_v4.py does) and squelette.py, acteur.py, drape.py and chevelure.py work on this body.
"""
import os
import numpy as np
from teryel import BONES as B3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRANDEUR = 1.2                                                                   # 1.96 m upright becomes 2.35 m
TETE = .95                                                                       # the face keeps its features, the head only looks small on such shoulders
PIED = 1.10
A = lambda *a: np.array(a, np.float64)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

# along the bone, across it; or along x, y, z for the trunk and the feet
MEMBRES = dict(arm=(1.07, 1.30), fore=(1.11, 1.26), hand=(1.18, 1.24), thigh=(1.0, 1.16), shin=(1.0, 1.14), f=(1.24, 1.17), t=(1.20, 1.22))
TRONC = dict(root=(1, 1, 1), hips=(1.10, 1.08, 1), spine=(1.20, 1.14, 1), chest=(1.33, 1.18, 1), clav=(1.33, 1.18, 1.04), neck=(1.62, 1.50, 1), head=(TETE,) * 3, jaw=(TETE,) * 3, oeil=(TETE,) * 3, levre=(TETE,) * 3, foot=(PIED, PIED, 1))


def _echelle(b):
    k = b if b in TRONC else b[:-1] if b[:-1] in TRONC or b[:-1] in MEMBRES else b[0]
    if k in TRONC:
        return np.diag(TRONC[k]).astype(float)
    l, e = MEMBRES[k]; h, q = np.array(B3[b][0], float), np.array(B3[b][1], float); d = (q - h) / np.linalg.norm(q - h); return np.eye(3) * e + np.outer(d, d) * (l - e)


S = {b: _echelle(b) for b in B3}
TETES = {}
for _b, (_h, _t, _p) in B3.items():                                              # each joint goes where its parent takes it
    TETES[_b] = np.array(_h, float) if _p is None else TETES[_p] + S[_p] @ (np.array(_h, float) - np.array(B3[_p][0], float))


def porter(b, x):
    """Where bone b takes the points x of the rest pose."""
    return (np.asarray(x, float) - np.array(B3[b][0], float)) @ S[b].T + TETES[b]


def bosse(x):
    """Hump of the upper back and heavy muscles between neck and shoulders."""
    x = np.asarray(x, float); a, b, c = x[..., 0], x[..., 1], x[..., 2]; d = np.exp(-(a / .185) ** 2 - ((c - 1.485) / .135) ** 2) * ss(b, -.030, .085); e = np.exp(-((np.abs(a) - .085) / .060) ** 2 - ((c - 1.625) / .055) ** 2) * ss(b, -.11, -.03) * (1 - ss(b, .10, .17)); return np.stack([a * .05 * d, .046 * d, .016 * d + .026 * e], -1)


def gonfler(x, noms, W, dos=True):
    """New place of points told by their bones and weights."""
    x = np.asarray(x, float); W = np.asarray(W, float); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); y = np.zeros_like(x)
    for j, b in enumerate(noms):
        k = W[:, j] > 1e-5; y[k] += W[k, j:j + 1] * porter(str(b), x[k])
    return y + bosse(y) if dos else y


def os4():
    """The 52 bones on the new body: {name: (head, tail, parent)}."""
    return {b: (TETES[b], porter(b, t), p) for b, (h, t, p) in B3.items()}


def capsules(C):
    """The body told by round cones [(bone, a, b, ra, rb)], brought to the new build."""
    out = []
    for b, u, v, r, s in C:
        d = np.asarray(v, float) - np.asarray(u, float); d /= np.linalg.norm(d) + 1e-9; e = np.linalg.eigvalsh((np.eye(3) - np.outer(d, d)) @ S[b] @ S[b].T @ (np.eye(3) - np.outer(d, d))); k = float(np.sqrt(np.sqrt(e[1] * e[2])))
        out.append((b, tuple(porter(b, u)), tuple(porter(b, v)), r * k, s * k))
    return out


def etoffe(x, T, noms, W, epaules=True):
    """The draped dress on the new build: same folds, shoulders rounded where the old bones stuck out. Returns how far each point goes."""
    y = gonfler(x, noms, W)
    if epaules:
        from scipy.sparse import coo_matrix, diags
        e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); M = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(x),) * 2).tocsr(); M.data[:] = 1; M = diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
        k = np.exp(-(((np.abs(y[:, 0]) - .285) / .085) ** 2 + ((y[:, 2] - 1.585) / .080) ** 2) ** 2)[:, None]
        for i in range(260):
            y = y + (M @ y - y) * k * (.62 if i % 2 == 0 else -.50)
    return y - x


def suivre(o_x, d, x):
    """The points x go with the cloth o_x, which moves by d."""
    from scipy.spatial import cKDTree
    l, i = cKDTree(o_x).query(x, 6); q = 1 / (l + 2e-3) ** 2; q /= q.sum(1, keepdims=True); return x + (d[i] * q[..., None]).sum(1)
