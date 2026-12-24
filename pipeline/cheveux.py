"""Wet hair. Locks are chains let fall by a small position based solver (weight, contact, friction, water that glues neighbours together),
then dressed: several strand bundles per lock, flat wisps cut out by the alpha, single hairs.
"""
from formes import *
from maconnerie import maille
import numba as nb

PI = math.pi
SERRE, BRINS = "cheveux_noyes", "cheveux_noyes_brins"
LONG = .36                                                     # one height of the textures covers this length of hair


def champ_distance(objs, lo, hi, h=.006):
    """Signed distance to closed shells, on a grid. Returns (values, origin, step)."""
    from scipy.spatial import cKDTree
    A, N = [], []
    for o in objs:
        m = o.matrix_world; o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            a, b, c = (np.array(m @ o.data.vertices[i].co) for i in t.vertices)
            if min(q[0] for q in (a, b, c)) > hi[0] + .05 or max(q[0] for q in (a, b, c)) < lo[0] - .05 or max(q[1] for q in (a, b, c)) < lo[1] - .05:
                continue
            k = max(1, int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / .004)); u, v = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k); g = u + v <= 1.0001; u, v = u[g][:, None], v[g][:, None]; A.append(a + (b - a) * u + (c - a) * v); N.append(np.repeat(np.array(t.normal)[None], len(u), 0))
    A, N = np.concatenate(A), np.concatenate(N); X = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*X, indexing="ij"), -1); d, i = cKDTree(A).query(G.reshape(-1, 3), distance_upper_bound=.05, workers=2); ok = np.isfinite(d); D = np.full(len(d), .05, np.float32); q = ((G.reshape(-1, 3)[ok] - A[i[ok]]) * N[i[ok]]).sum(1); d = d[ok]; D[ok] = np.where(np.abs(q) > d * .5, np.where(d < .012, q, np.copysign(d, q)), np.copysign(d, q)); D = D.reshape(G.shape[:3])
    return D, np.array(lo, float), h


@nb.njit(cache=True)
def lire(D, o, h, x, y, z):
    """Distance and its gradient."""
    a, b, c = (x - o[0]) / h, (y - o[1]) / h, (z - o[2]) / h; i, j, k = int(math.floor(a)), int(math.floor(b)), int(math.floor(c))
    if i < 0 or j < 0 or k < 0 or i >= D.shape[0] - 1 or j >= D.shape[1] - 1 or k >= D.shape[2] - 1:
        return .05, 0.0, 0.0, 1.0
    u, v, w = a - i, b - j, c - k; s = gx = gy = gz = 0.0
    for p in range(2):
        for q in range(2):
            for r in range(2):
                e = D[i + p, j + q, k + r]; fu, fv, fw = (u if p else 1 - u), (v if q else 1 - v), (w if r else 1 - w); s += e * fu * fv * fw; gx += e * (1 if p else -1) * fv * fw; gy += e * fu * (1 if q else -1) * fw; gz += e * fu * fv * (1 if r else -1)
    n = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9; return s, gx / n, gy / n, gz / n


@nb.njit(cache=True)
def sol_(S, o, h, x, y):
    a, b = (x - o[0]) / h, (y - o[1]) / h; i, j = min(max(int(a), 0), S.shape[0] - 2), min(max(int(b), 0), S.shape[1] - 2); u, v = min(max(a - i, 0), 1), min(max(b - j, 0), 1)
    return (S[i, j] * (1 - u) + S[i + 1, j] * u) * (1 - v) + (S[i, j + 1] * (1 - u) + S[i + 1, j + 1] * u) * v


@nb.njit(cache=True)
def tomber(P, deb, R, W, clan, D, od, hd, S, os_, hs, pas, iters, colle, seuil):
    """P: points of every chain; deb: first index of each chain (+ end); R: radius; W: 0 = held; clan: locks glued together."""
    n = len(P); m = len(deb) - 1; Q = P.copy(); L = np.zeros(n); L2 = np.zeros(n); ch = np.zeros(n, np.int64)
    for c in range(m):
        for i in range(deb[c], deb[c + 1]):
            ch[i] = c
            if i + 1 < deb[c + 1]:
                L[i] = math.sqrt(((P[i + 1] - P[i]) ** 2).sum())
            if i + 2 < deb[c + 1]:
                L2[i] = math.sqrt(((P[i + 2] - P[i]) ** 2).sum())
    H = 1 << 16; cel = .013; tete = np.empty(H, np.int64); suite = np.empty(n, np.int64)
    for t in range(pas):
        g = .0014 * min(1.0, t / 20)
        for i in range(n):
            if W[i] > 0:
                for a in range(3):
                    v = (P[i, a] - Q[i, a]) * .90; v = max(-.006, min(.006, v)); Q[i, a] = P[i, a]; P[i, a] += v
                if P[i, 2] > seuil or P[i, 1] > 2.215:                      # floats under the water
                    P[i, 2] -= g
            else:
                Q[i] = P[i]
        tete[:] = -1
        for i in range(n):
            k = (int(P[i, 0] / cel) * 73856093 ^ int(P[i, 1] / cel) * 19349663 ^ int((P[i, 2] + 1) / cel) * 83492791) & (H - 1); suite[i] = tete[k]; tete[k] = i
        for it in range(iters):
            for c in range(m):
                for i in range(deb[c], deb[c + 1] - 1):
                    dx, dy, dz = P[i + 1, 0] - P[i, 0], P[i + 1, 1] - P[i, 1], P[i + 1, 2] - P[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; w = W[i] + W[i + 1]
                    if w > 0:
                        k = (d - L[i]) / d / w; P[i, 0] += dx * k * W[i]; P[i, 1] += dy * k * W[i]; P[i, 2] += dz * k * W[i]; P[i + 1, 0] -= dx * k * W[i + 1]; P[i + 1, 1] -= dy * k * W[i + 1]; P[i + 1, 2] -= dz * k * W[i + 1]
                for i in range(deb[c], deb[c + 1] - 2):
                    dx, dy, dz = P[i + 2, 0] - P[i, 0], P[i + 2, 1] - P[i, 1], P[i + 2, 2] - P[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; w = W[i] + W[i + 2]
                    if w > 0 and d < L2[i]:
                        k = .12 * (d - L2[i]) / d / w; P[i, 0] += dx * k * W[i]; P[i, 1] += dy * k * W[i]; P[i, 2] += dz * k * W[i]; P[i + 2, 0] -= dx * k * W[i + 2]; P[i + 2, 1] -= dy * k * W[i + 2]; P[i + 2, 2] -= dz * k * W[i + 2]
            if it % 3 == 0:
                for i in range(n):
                    ci, cj, ck = int(P[i, 0] / cel), int(P[i, 1] / cel), int((P[i, 2] + 1) / cel)
                    for a in range(-1, 2):
                        for b in range(-1, 2):
                            for e in range(-1, 2):
                                j = tete[((ci + a) * 73856093 ^ (cj + b) * 19349663 ^ (ck + e) * 83492791) & (H - 1)]
                                while j >= 0:
                                    if j > i and ch[j] != ch[i] and W[i] + W[j] > 0:
                                        dx, dy, dz = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1], P[j, 2] - P[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; pend = P[i, 2] > .10; r = (R[i] + R[j]) * (.58 if pend else .86); k = 0.0
                                        if d < r:
                                            k = .45 * (d - r) / d
                                        elif clan[ch[i]] == clan[ch[j]] and d < r * (4.0 if pend else 2.6):
                                            k = (.045 if pend else colle) * (d - r) / d
                                        if k != 0.0:
                                            w = W[i] + W[j]; P[i, 0] += dx * k * W[i] / w; P[i, 1] += dy * k * W[i] / w; P[i, 2] += dz * k * W[i] / w; P[j, 0] -= dx * k * W[j] / w; P[j, 1] -= dy * k * W[j] / w; P[j, 2] -= dz * k * W[j] / w
                                    j = suite[j]
            for i in range(n):
                if W[i] == 0:
                    continue
                s, gx, gy, gz = lire(D, od, hd, P[i, 0], P[i, 1], P[i, 2]); r = R[i] * .55; touche_ = False
                if s < r:
                    P[i, 0] += gx * (r - s); P[i, 1] += gy * (r - s); P[i, 2] += gz * (r - s); touche_ = True
                z = sol_(S, os_, hs, P[i, 0], P[i, 1]) + r
                if P[i, 2] < z:
                    P[i, 2] = z; touche_ = True
                if touche_:                                                   # wet: it hardly slides
                    for a in range(3):
                        P[i, a] += (Q[i, a] - P[i, a]) * .30
    return P


def lisse_(P, k=2):
    P = np.array(P, float)
    for _ in range(k):
        P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    return P


def allege(P, tol):
    """Indices kept: a chain without the points that a straight line would replace."""
    garde = {0, len(P) - 1}; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2:
            continue
        d = P[b] - P[a]; l = np.linalg.norm(d) + 1e-9; q = P[a + 1:b] - P[a]; e = np.linalg.norm(q - np.outer(q @ d / l, d / l), axis=1); k = int(e.argmax())
        if e[k] > tol or b - a > 9:
            k = a + 1 + k if e[k] > tol else (a + b) // 2; garde.add(k); pile += [(a, k), (k, b)]
    return sorted(garde)


def fin(P, pas):
    """Even points along a smooth curve through P."""
    from scipy.interpolate import CubicSpline
    s = np.concatenate([[0], np.cumsum(np.maximum(1e-6, np.linalg.norm(np.diff(P, axis=0), axis=1)))]); n = max(6, int(s[-1] / pas)); t = np.linspace(0, s[-1], n); return CubicSpline(s, P)(t), t


class Chevelure:
    """Collects the geometry. normale(points): direction away from what the hair lies on, and how close it is (1 = lying).
    Every vertex gets its own normal, rounded across the lock: flat wisps then shine like one mass of hair."""
    def __init__(self, normale, graine=1):
        self.nor, self.r = normale, np.random.default_rng(graine); self.V, self.F, self.U, self.K, self.N = [], [], [], [], []

    def repere(self, P):
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; N, pres = self.nor(P); N = N - d * (N * d).sum(1)[:, None]; l = np.linalg.norm(N, axis=1); N[l < .15] = 0
        for i in range(1, len(N)):                                             # where nothing gives a direction, keep the one before
            if l[i] < .15:
                N[i] = N[i - 1] - d[i] * (N[i - 1] @ d[i])
        for i in range(len(N) - 2, -1, -1):
            if np.linalg.norm(N[i]) < 1e-3:
                N[i] = N[i + 1] - d[i] * (N[i + 1] @ d[i])
        N = lisse_(N, 4); N -= d * (N * d).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; return d, N, np.cross(d, N), pres

    def meche(self, P, R, m=5, tol=.0005, plat=.62, rep=None):
        """One bundle: a flattened tube that follows P with half width R."""
        k = allege(P, tol); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])[k]; d, N, B, pres = rep or self.repere(P); plat = np.broadcast_to(plat, (len(P),))[k]; P, R, N, B = P[k], R[k], N[k], B[k]; b0 = len(self.V); u0, v0 = self.r.random(2); larg = 2 * PI * float(np.mean(R)) / SIZE[SERRE]
        for i in range(len(k)):
            for j in range(m + 1):
                a = 2 * PI * j / m + .5; self.V.append(tuple(P[i] + B[i] * math.cos(a) * R[i] + N[i] * math.sin(a) * R[i] * plat[i])); self.U.append((u0 + larg * j / m, v0 + s[i] / LONG)); self.N.append(tuple(B[i] * math.cos(a) + N[i] * math.sin(a)))
        self.F += [(b0 + i * (m + 1) + j, b0 + (i + 1) * (m + 1) + j, b0 + (i + 1) * (m + 1) + j + 1, b0 + i * (m + 1) + j + 1) for i in range(len(k) - 1) for j in range(m)]; self.K += [0] * ((len(k) - 1) * m)

    def ruban(self, P, w, tol=.0007, col=None, rep=None, bombe=.55, penche=0.0):
        """Wisp: a flat strip of separate hairs, lying across the way it is told; penche: leans to one side (radians, one for each point)."""
        k = allege(P, tol); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s[-1]; s = s[k]; d, N, B, pres = rep or self.repere(P); a = np.broadcast_to(penche, (len(P),))[:, None]; B, N = B * np.cos(a) - N * np.sin(a), N * np.cos(a) + B * np.sin(a)
        P, B, N, w = P[k], B[k], N[k], np.broadcast_to(w, (len(d),))[k]; col = self.r.integers(4) if col is None else col; b0 = len(self.V); v1 = 1 - self.r.uniform(0, .04); inv = self.r.random() < .5
        for i in range(len(k)):                                                # the tips of the picture end on the tip of the lock
            for c in (-.5, .5):
                self.V.append(tuple(P[i] + B[i] * w[i] * c)); self.U.append(((col + .5 + (-c if inv else c) * .96) / 4, v1 - (L - s[i]) / max(LONG, L))); q = N[i] + B[i] * c * 2 * bombe; self.N.append(tuple(q / max(1e-6, np.linalg.norm(q))) if np.linalg.norm(q) > 1e-6 else (0, 0, 1))
        self.F += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(len(k) - 1)]; self.K += [1] * (len(k) - 1)

    def cheveu(self, P, r_, tol=.0006):
        """Single hair."""
        P = np.array(P); self.meche(P, np.full(len(P), r_) * np.linspace(1, .5, len(P)), 3, tol, 1)

    def boucle(self, P, R, couches=6, tol=.0009, bout=True, coeur=.50, pas=.006, lon=(.22, .60), etale=0.0):
        """A wet lock: a dark core, and layers of wisps that wander over it, overlap and part. P: even points, pas apart. bout: it ends on a free point.
        etale: 1 where the lock lies on the ground and spreads flat (one value for each point)."""
        rep = self.repere(P); d, N, B, pres = rep; n = len(P); t = np.arange(n) * pas; e_ = np.broadcast_to(etale, (n,)); R0, R = R, R * (1 + .95 * e_); haut = .60 * (1 - .62 * e_); self.meche(P - N * (R0 * (.10 + .30 * e_))[:, None], np.maximum(R * coeur, .0003), 4, tol * 1.3, .60 * (1 - .60 * e_), rep)
        for j in range(couches):
            i = 0 if j < 2 else int(self.r.integers(0, max(1, n // 4))); s0 = (j + .5) / couches * 2 - 1
            while i < n - 8:
                m = min(n - i, max(16, int(self.r.uniform(*lon) / pas))); m = n - i if n - i - m < 18 else m; q = slice(i, i + m); f1, f2, p1, p2 = self.r.uniform(6, 15), self.r.uniform(16, 34), *self.r.uniform(0, 6.28, 2); c = s0 * 1.05 + .42 * np.sin(t[q] * f1 + p1) + .16 * np.sin(t[q] * f2 + p2); fuite = self.r.choice((0, 0, 0, 1, -1)) * np.clip((np.linspace(0, 1, m) - .45) * 1.9, 0, 1) ** 1.6 * self.r.uniform(.8, 2.4); c = np.where(np.abs(c) > 1.25, np.sign(c) * 1.25, c) + fuite
                h = np.sqrt(np.clip(1 - (c / 1.5) ** 2, 0, 1)) * R0[q] * haut[q] - R0[q] * .30 * e_[q] + .0003 + .0009 * self.r.random(); w = np.maximum(R[q] * self.r.uniform(1.9, 3.4), .0040) * np.clip(np.linspace(.35, 5, m), 0, 1); self.ruban(P[q] + B[q] * (c * R[q])[:, None] + N[q] * h[:, None], w, tol, int(self.r.choice((0, 0, 0, 0, 1, 1, 2))), tuple(x[q] for x in rep), .7, np.clip(c, -1.4, 1.4) * .55); i += int(m * self.r.uniform(.55, .80))

    def voile(self, A, C_, w, borne=None, u=(0, 1), col=None, rep=None, tol=.0009, pas=.006):
        """Fine hairs stretched between two locks, wandering from one to the other. borne(points): puts them back outside what they lie on."""
        n = min(len(A), len(C_)); i0, i1 = int(u[0] * (n - 1)), int(u[1] * (n - 1))
        if i1 - i0 < 10:
            return
        s = np.linspace(0, 1, n)[i0:i1]; pa, pc = [np.stack([np.interp(s, np.linspace(0, 1, len(q)), q[:, k]) for k in range(3)], 1) for q in (A, C_)]; t = np.arange(len(s)) * pas; f1, f2, p1, p2 = self.r.uniform(4, 11), self.r.uniform(13, 28), *self.r.uniform(0, 6.28, 2); k = np.clip(self.r.uniform(.1, .9) + .38 * np.sin(t * f1 + p1) + .13 * np.sin(t * f2 + p2), -.35, 1.35)[:, None]; P = lisse_(pa * (1 - k) + pc * k, 2); P = borne(P) if borne else P; P, _ = fin(P, pas)
        self.ruban(P, w * np.clip(np.linspace(.4, 6, len(P)), 0, 1), tol, int(self.r.choice((1, 2, 2, 3))) if col is None else col, None, .5)

    def objet(self, nom, choix=None):
        """choix(centre): keeps a face or not."""
        G = [i for i, f in enumerate(self.F) if choix is None or choix(np.mean([self.V[k] for k in f], 0))]; F_ = [self.F[i] for i in G]; o = maille(nom, self.V, F_, [SERRE, BRINS], [self.K[i] for i in G], [[self.U[i] for i in f] for f in F_]); me = o.data; me.normals_split_custom_set([self.N[i] for f in F_ for i in f]); return o
