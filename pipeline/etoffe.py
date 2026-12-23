"""Cloth and hair solver (extended position-based dynamics, small substeps) and the tools to cut a garment from a flat pattern.

    tissu = trianguler(contour, bord, dehors, pas)      flat pattern -> points and triangles, holes and tears included
    S = Solveur(x, tri, repos)                          rest lengths are read on the flat pattern, so gathers and folds come by themselves
    S.avancer(...)                                      collides with a distance grid (body) and with moving round cones (arms)
"""
import numpy as np
from numba import njit, prange
from scipy.spatial import Delaunay, cKDTree
from scipy.ndimage import distance_transform_edt, gaussian_filter
from skimage.measure import find_contours

F = np.float32


# ---------------------------------------------------------------- pattern
def reechantillonner(p, pas, ferme=False):
    """Polyline with even steps."""
    p = np.asarray(p, np.float64)
    if ferme and np.linalg.norm(p[0] - p[-1]) > 1e-9:
        p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / pas))); t = np.linspace(0, s[-1], n + 1)
    q = np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1)
    return q[:-1] if ferme else q


def trianguler(dedans, boite, pas, couture=None, fin=.0012, rng=None):
    """Triangles over the region where dedans(p) < 0 (metres, negative inside). couture: points that must exist, in order (sewn edges).
    Returns points (couture first) and triangles."""
    rng = rng or np.random.default_rng(0)
    (x0, y0), (x1, y1) = boite; nx, ny = int((x1 - x0) / fin) + 1, int((y1 - y0) / fin) + 1
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij"); D = dedans(np.stack([X.ravel(), Y.ravel()], 1)).reshape(nx, ny)
    L = []
    for c in find_contours(np.pad(D, 1, constant_values=1.0), 0):
        c = (c - 1) * [(x1 - x0) / (nx - 1), (y1 - y0) / (ny - 1)] + [x0, y0]
        if len(c) < 6 or np.linalg.norm(np.diff(c, axis=0), axis=1).sum() < pas * 2.5:
            continue
        L.append(reechantillonner(c, pas * .92, ferme=np.linalg.norm(c[0] - c[-1]) < fin * 3))
    L = np.vstack(L) if L else np.zeros((0, 2))
    if couture is not None and len(L):
        L = L[cKDTree(couture).query(L)[0] > pas * .62]
    h = pas * np.sqrt(3) / 2; I, J = np.meshgrid(np.arange(int((x1 - x0) / pas) + 2), np.arange(int((y1 - y0) / h) + 2), indexing="ij")
    G = np.stack([x0 + (I + (J % 2) * .5) * pas, y0 + J * h], -1).reshape(-1, 2) + rng.normal(0, pas * .10, (I.size, 2))
    fixe = np.vstack([q for q in (couture, L) if q is not None and len(q)])
    G = G[dedans(G) < -pas * .45]; G = G[cKDTree(fixe).query(G)[0] > pas * .72]
    P = np.vstack([fixe, G]); T = Delaunay(P).simplices
    c = P[T].mean(1); a = P[T]; e = np.stack([np.linalg.norm(a[:, i] - a[:, (i + 1) % 3], axis=1) for i in range(3)], 1)
    ar = .5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]))
    m = [dedans((a[:, i] + a[:, (i + 1) % 3]) / 2) < fin * .8 for i in range(3)]
    ok = (dedans(c) < 0) & m[0] & m[1] & m[2] & (e.max(1) < pas * 2.6) & (ar > pas * pas * .012); T = T[ok]
    s = np.cross(np.c_[a[ok][:, 1] - a[ok][:, 0], np.zeros(len(T))], np.c_[a[ok][:, 2] - a[ok][:, 0], np.zeros(len(T))])[:, 2] < 0; T[s] = T[s][:, ::-1]
    return P, T


def souder(P, T):
    """Drops the points no triangle uses. Returns points, triangles and the old index of each point."""
    u, i = np.unique(T, return_inverse=True); return P[u], i.reshape(-1, 3), u


# ---------------------------------------------------------------- constraints
def aretes(T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); return np.unique(e, axis=0)


def plis(T):
    """Pairs of points facing each other across a shared edge, with the edge itself."""
    n = len(T); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); o = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); k = np.sort(e, 1); i = np.lexsort((k[:, 1], k[:, 0])); k, o = k[i], o[i]
    d = np.nonzero((k[1:] == k[:-1]).all(1))[0]; return np.stack([o[d], o[d + 1]], 1), k[d]


@njit(cache=True)
def _couleurs(E, n):
    """Greedy colouring: two constraints of one colour never share a point, so a colour can run in parallel."""
    use = np.zeros(n, np.uint64); c = np.empty(len(E), np.int32); un = np.uint64(1)
    for k in range(len(E)):
        m = use[E[k, 0]] | use[E[k, 1]]; q = 0
        while (m >> np.uint64(q)) & un:
            q += 1
        c[k] = q; b = un << np.uint64(q); use[E[k, 0]] |= b; use[E[k, 1]] |= b
    return c


def colorer(E, n):
    c = _couleurs(E, n); i = np.argsort(c, kind="stable"); return i, np.r_[0, np.cumsum(np.bincount(c))].astype(np.int64)


@njit(parallel=True, cache=True, fastmath=True)
def _distances(x, w, E, L, st, a, mode):
    """a: compliance over dt squared. mode 0: both ways; 1: only when stretched (thread); 2: only when squeezed."""
    for c in range(len(st) - 1):
        for k in prange(st[c], st[c + 1]):
            i, j = E[k, 0], E[k, 1]; s = w[i] + w[j]
            if s == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; C = l - L[k]
            if (mode == 1 and C < 0) or (mode == 2 and C > 0):
                continue
            q = -C / (s + a[k]) / l; u, v = q * w[i], q * w[j]
            x[i, 0] += dx * u; x[i, 1] += dy * u; x[i, 2] += dz * u; x[j, 0] -= dx * v; x[j, 1] -= dy * v; x[j, 2] -= dz * v


# ---------------------------------------------------------------- colliders
@njit(cache=True, fastmath=True, inline="always")
def _tri(G, o, h, x, y, z):
    """Trilinear value and gradient of a grid."""
    a, b, c = (x - o[0]) / h, (y - o[1]) / h, (z - o[2]) / h; i, j, k = int(np.floor(a)), int(np.floor(b)), int(np.floor(c))
    if i < 0 or j < 0 or k < 0 or i >= G.shape[0] - 1 or j >= G.shape[1] - 1 or k >= G.shape[2] - 1:
        return 1.0, 0.0, 0.0, 0.0
    a -= i; b -= j; c -= k
    g000, g100, g010, g110 = G[i, j, k], G[i + 1, j, k], G[i, j + 1, k], G[i + 1, j + 1, k]; g001, g101, g011, g111 = G[i, j, k + 1], G[i + 1, j, k + 1], G[i, j + 1, k + 1], G[i + 1, j + 1, k + 1]
    x00, x10, x01, x11 = g000 + (g100 - g000) * a, g010 + (g110 - g010) * a, g001 + (g101 - g001) * a, g011 + (g111 - g011) * a
    y0, y1 = x00 + (x10 - x00) * b, x01 + (x11 - x01) * b; v = y0 + (y1 - y0) * c
    gx = ((g100 - g000) * (1 - b) + (g110 - g010) * b) * (1 - c) + ((g101 - g001) * (1 - b) + (g111 - g011) * b) * c
    gy = (x10 - x00) * (1 - c) + (x11 - x01) * c
    return v, gx / h, gy / h, (y1 - y0) / h


@njit(parallel=True, cache=True, fastmath=True)
def _corps(x, p, w, G, o, h, ep, mu):
    """Pushes the points out of the grid's solid, with friction against the still body."""
    for i in prange(len(x)):
        if w[i] == 0:
            continue
        d, gx, gy, gz = _tri(G, o, h, x[i, 0], x[i, 1], x[i, 2]); q = ep - d
        if q > 0:
            l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9; gx /= l; gy /= l; gz /= l; q = min(q, .02)
            x[i, 0] += gx * q; x[i, 1] += gy * q; x[i, 2] += gz * q
            dx, dy, dz = x[i, 0] - p[i, 0], x[i, 1] - p[i, 1], x[i, 2] - p[i, 2]; n = dx * gx + dy * gy + dz * gz; dx -= n * gx; dy -= n * gy; dz -= n * gz
            t = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; f = 1.0 if t < mu * q else mu * q / t; x[i, 0] -= dx * f; x[i, 1] -= dy * f; x[i, 2] -= dz * f


@njit(parallel=True, cache=True, fastmath=True)
def _cones(x, p, w, A, B, rA, rB, vA, vB, ep, mu):
    """Round cones that move: A, B ends; vA, vB displacement of the ends during the substep (the sleeve follows the arm)."""
    for i in prange(len(x)):
        if w[i] == 0:
            continue
        for k in range(len(A)):
            dx, dy, dz = B[k, 0] - A[k, 0], B[k, 1] - A[k, 1], B[k, 2] - A[k, 2]; ex, ey, ez = x[i, 0] - A[k, 0], x[i, 1] - A[k, 1], x[i, 2] - A[k, 2]
            t = (ex * dx + ey * dy + ez * dz) / (dx * dx + dy * dy + dz * dz); t = min(1.0, max(0.0, t)); nx, ny, nz = ex - t * dx, ey - t * dy, ez - t * dz
            l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; q = rA[k] + (rB[k] - rA[k]) * t + ep - l
            if q > 0:
                nx /= l; ny /= l; nz /= l; q = min(q, .02); x[i, 0] += nx * q; x[i, 1] += ny * q; x[i, 2] += nz * q
                mx, my, mz = x[i, 0] - p[i, 0] - (vA[k, 0] + (vB[k, 0] - vA[k, 0]) * t), x[i, 1] - p[i, 1] - (vA[k, 1] + (vB[k, 1] - vA[k, 1]) * t), x[i, 2] - p[i, 2] - (vA[k, 2] + (vB[k, 2] - vA[k, 2]) * t)
                n = mx * nx + my * ny + mz * nz; mx -= n * nx; my -= n * ny; mz -= n * nz; s = np.sqrt(mx * mx + my * my + mz * mz) + 1e-12; f = 1.0 if s < mu * q else mu * q / s
                x[i, 0] -= mx * f; x[i, 1] -= my * f; x[i, 2] -= mz * f


@njit(cache=True)
def _hachage(x, h, n):
    """Counting sort of the points into hashed cells."""
    m = len(x); c = np.empty(m, np.int64)
    for i in range(m):
        c[i] = (int(np.floor(x[i, 0] / h)) * 73856093 ^ int(np.floor(x[i, 1] / h)) * 19349663 ^ int(np.floor(x[i, 2] / h)) * 83492791) % n
    st = np.zeros(n + 1, np.int64)
    for i in range(m):
        st[c[i] + 1] += 1
    for k in range(n):
        st[k + 1] += st[k]
    q = st[:-1].copy(); o = np.empty(m, np.int64)
    for i in range(m):
        o[q[c[i]]] = i; q[c[i]] += 1
    return st, o


@njit(parallel=True, cache=True, fastmath=True)
def _soi(x, p, w, r0, ep, gr, h, st, od, n, mu, D):
    """Points keep the thickness of the cloth between them, unless they are neighbours on the flat pattern. gr: layer or strand of each point."""
    for i in prange(len(x)):
        a, b, c = int(np.floor(x[i, 0] / h)), int(np.floor(x[i, 1] / h)), int(np.floor(x[i, 2] / h)); sx = sy = sz = 0.0; k = 0
        for u in range(-1, 2):
            for v in range(-1, 2):
                for t in range(-1, 2):
                    q = ((a + u) * 73856093 ^ (b + v) * 19349663 ^ (c + t) * 83492791) % n
                    for s in range(st[q], st[q + 1]):
                        j = od[s]
                        if j == i:
                            continue
                        dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]; l = dx * dx + dy * dy + dz * dz
                        if l >= ep * ep:
                            continue
                        e = ep
                        if gr[i] == gr[j]:
                            R = np.sqrt((r0[i, 0] - r0[j, 0]) ** 2 + (r0[i, 1] - r0[j, 1]) ** 2 + (r0[i, 2] - r0[j, 2]) ** 2)
                            if R < ep * 2.2:
                                e = min(ep, R * .8)
                        l = np.sqrt(l) + 1e-9
                        if l >= e:
                            continue
                        g = (e - l) / l * w[i] / (w[i] + w[j] + 1e-12); sx += dx * g; sy += dy * g; sz += dz * g; k += 1
                        # friction between layers
                        fx, fy, fz = (x[j, 0] - p[j, 0]) - (x[i, 0] - p[i, 0]), (x[j, 1] - p[j, 1]) - (x[i, 1] - p[i, 1]), (x[j, 2] - p[j, 2]) - (x[i, 2] - p[i, 2]); sx += fx * mu * .5; sy += fy * mu * .5; sz += fz * mu * .5
        f = 1.0 / max(k, 1) if k > 0 else 0.0; f = min(1.0, f * 1.6); D[i, 0] = sx * f; D[i, 1] = sy * f; D[i, 2] = sz * f


@njit(parallel=True, cache=True, fastmath=True)
def _prevoir(x, v, p, w, dt, g, k, vmax, vent):
    for i in prange(len(x)):
        for a in range(3):
            p[i, a] = x[i, a]
        if w[i] == 0:
            continue
        v[i, 2] -= g * dt; s = np.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2); f = k * (min(1.0, vmax / s) if s > 0 else 1.0)
        for a in range(3):
            v[i, a] = v[i, a] * f + vent[a] * dt; x[i, a] += v[i, a] * dt


@njit(parallel=True, cache=True, fastmath=True)
def _vitesse(x, v, p, dt):
    for i in prange(len(x)):
        for a in range(3):
            v[i, a] = (x[i, a] - p[i, a]) / dt


class Grille:
    """Signed distance on a regular grid, negative inside."""
    def __init__(self, D, o, h):
        self.D, self.o, self.h = np.ascontiguousarray(D.astype(F)), np.asarray(o, np.float64), float(h)

    def __call__(self, P):
        return _lire(self.D, self.o, self.h, np.asarray(P, np.float64))

    @staticmethod
    def maillage(lots, lo, hi, h, sigma=0.0, ferme=.0):
        """Grid of closed or nearly closed meshes: [(points, normals, thickness added)]. The side is told by the normal of the nearest points."""
        ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; n = [len(a) for a in ax]; Q = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3).astype(F); D = np.full(len(Q), 9.0, F)
        for P, N_, e in lots:
            t = cKDTree(P); d, i = t.query(Q, k=1, distance_upper_bound=.09, workers=-1); m = np.isfinite(d); q = np.full(len(Q), .09, F)
            j = i[m]; s = ((Q[m] - P[j]) * N_[j]).sum(1); q[m] = np.where(s < 0, -d[m], d[m]); D = np.minimum(D, q - e)
        D = D.reshape(n)
        dedans = D < 0; from_ = distance_transform_edt(~dedans) * h; into = distance_transform_edt(dedans) * h                                       # far values, and a clean gradient deep inside
        E = np.where(np.abs(D) < 2.5 * h, D, np.where(dedans, -into + h * .5, from_ - h * .5)); E = gaussian_filter(E.astype(F), sigma) if sigma else E
        return Grille(E, lo, h)


@njit(parallel=True, cache=True)
def _lire(G, o, h, P):
    r = np.empty(len(P), np.float32)
    for i in prange(len(P)):
        r[i] = _tri(G, o, h, P[i, 0], P[i, 1], P[i, 2])[0]
    return r


class Solveur:
    def __init__(self, x, E, L, souple, groupe=None, repos=None, w=None):
        """E: pairs, L: rest lengths, souple: compliance of each pair (m/N, for 1 kg points)."""
        self.x = np.ascontiguousarray(x, np.float64).copy(); n = len(x); self.v = np.zeros_like(self.x); self.p = self.x.copy(); self.w = np.ones(n) if w is None else np.asarray(w, np.float64).copy()
        i, self.st = colorer(E.astype(np.int64), n); self.E, self.L, self.a = E[i].astype(np.int64), np.asarray(L, np.float64)[i], np.asarray(souple, np.float64)[i]
        self.gr = np.zeros(n, np.int64) if groupe is None else np.asarray(groupe, np.int64); self.r0 = self.x.copy() if repos is None else np.ascontiguousarray(repos, np.float64); self.D = np.zeros_like(self.x); self.ncell = int(2 ** np.ceil(np.log2(max(n, 1024) * 1.5))) - 1; self.hach = None; self.k = 0

    def pas(self, dt, grille=None, ep=.003, mu=.4, cones=None, soi=0.0, mu_soi=.2, tous=2, g=9.81, frein=.999, vmax=3.0, vent=(0, 0, 0), extra=None):
        x, v, p, w = self.x, self.v, self.p, self.w
        _prevoir(x, v, p, w, dt, g, frein, vmax, np.asarray(vent, np.float64)); _distances(x, w, self.E, self.L, self.st, self.a / (dt * dt), 0)
        if extra:
            extra(self)
        if soi and self.k % tous == 0:
            if self.hach is None or self.k % (tous * 3) == 0:
                self.hach = _hachage(x, soi * 1.25, self.ncell)
            _soi(x, p, w, self.r0, soi, self.gr, soi * 1.25, *self.hach, self.ncell, mu_soi, self.D); x += self.D
        if cones is not None:
            _cones(x, p, w, *cones, ep, mu)
        if grille is not None:
            _corps(x, p, w, grille.D, grille.o, grille.h, ep, mu)
        _vitesse(x, v, p, dt); self.k += 1
