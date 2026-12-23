"""Teryel's dress, second version: a gandoura cut from a flat pattern, sewn, torn, belted and dropped on her bones; then the fouta tied over it.

`python pipeline/robe_v2.py [robe] [fouta]` writes build/robe_v2.npz. The pattern gives the UVs: one metre of cloth is one metre of texture everywhere.
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit, prange
from champ import ss, noise, path
from etoffe import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); CACHE = os.path.join(ROOT, "build/robe_v2.npz")
A = lambda *a: np.array(a, np.float64)
PAS = .0078
TAILLE, PLI = 1.075, .006                                     # height of the belt on her, extra length that blouses over it
CAPT = 1.075 - PLI                                            # pattern height caught by the belt
HEM = .150


@njit(parallel=True, cache=True)
def _dedans_poly(p, q):
    r = np.empty(len(p), np.bool_); n = len(q)
    for k in prange(len(p)):
        c = False; j = n - 1; x, y = p[k, 0], p[k, 1]
        for i in range(n):
            if (q[i, 1] > y) != (q[j, 1] > y) and x < (q[j, 0] - q[i, 0]) * (y - q[i, 1]) / (q[j, 1] - q[i, 1]) + q[i, 0]:
                c = not c
            j = i
        r[k] = c
    return r


def poly(p, q):
    d, _, _ = path(p, np.vstack([q, q[:1]])); return np.where(_dedans_poly(np.asarray(p, np.float64), np.asarray(q, np.float64)), -d, d)


def lisser(pts, n=10):
    """Smooth curve through points."""
    from scipy.interpolate import PchipInterpolator
    p = A(*pts); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], len(p) * n); return np.stack([PchipInterpolator(s, p[:, k])(t) for k in range(2)], 1)


def contour():
    """Left half of the gandoura, arms spread: shoulder edge and side seam (both sewn front to back)."""
    haut = lisser([(.082, 1.668), (.17, 1.648), (.40, 1.634), (.745, 1.622)]); bas = lisser([(.765, 1.262), (.55, 1.262), (.40, 1.250), (.335, 1.215), (.318, 1.13), (.325, 1.00), (.385, .60), (.445, HEM - .06)])
    return haut, bas


def dechirures(rng, face):
    """Tears [(polyline, width at the open end)] and holes [(x, z, radius)]."""
    T, H = [], []
    n = 15; xs = np.linspace(-.40, .40, n) + rng.normal(0, .016, n)
    for i, x in enumerate(xs):                                                       # from the hem: many short, a few up to the thigh
        L = rng.uniform(.05, .16) if rng.random() < .55 else rng.uniform(.20, .52); z = HEM - .08; q = [(x, z)]; k = rng.normal(0, .05); m = max(3, int(L / .035))
        for j in range(m):
            q.append((q[-1][0] + (k + rng.normal(0, .10)) * L / m - x * .10 * L / m, z + (j + 1) * (L + .06) / m))
        T.append((A(*q), rng.uniform(.012, .030) if L < .2 else rng.uniform(.020, .050)))
    for s in (-1, 1):                                                                 # sleeve ends in strips
        for z in np.linspace(1.29, 1.60, 7) + rng.normal(0, .010, 7):
            L = rng.uniform(.04, .10) if rng.random() < .5 else rng.uniform(.12, .24); q = [(s * .78, z)]; m = max(3, int(L / .03)); k = rng.normal(0, .08)
            for j in range(m):
                q.append((s * (.78 - (j + 1) * (L + .02) / m), q[-1][1] + (k + rng.normal(0, .10)) * L / m))
            T.append((A(*q), rng.uniform(.010, .030)))
    for _ in range(26):                                                               # moth holes, in families
        cx, cz = rng.uniform(-.36, .36), HEM + .72 * rng.random() ** 1.7
        for _ in range(rng.integers(1, 5)):
            H.append((cx + rng.normal(0, .022), cz + rng.normal(0, .030), rng.uniform(.0025, .0085) if rng.random() < .75 else rng.uniform(.010, .022)))
    for s in (-1, 1):
        for _ in range(6):
            H.append((s * rng.uniform(.42, .74), rng.uniform(1.30, 1.60), rng.uniform(.003, .012)))
    for _ in range(5):                                                                # short rips across the skirt, where it caught on thorns
        x, z = rng.uniform(-.33, .33), rng.uniform(.35, .85); a = rng.normal(0, .5); L = rng.uniform(.02, .055); d = A(math.cos(a), math.sin(a)); T.append((np.stack([A(x, z) - d * L, A(x, z) + d * L * .1, A(x, z) + d * L]), -rng.uniform(.006, .013)))
    if face == 0:
        T.append((A((-.004, 1.70), (-.002, 1.62), (.003, 1.590), (.006, 1.562)), .010))       # the slit of the neck, torn further
    else:
        T.append((A((.10, 1.44), (.075, 1.36), (.085, 1.29), (.060, 1.215)), -.026)); T.append((A((-.16, 1.52), (-.12, 1.47), (-.13, 1.42)), -.014))      # back split over the spine
    return T, H


FACES = [dechirures(np.random.default_rng(41 + 7 * k), k) for k in (0, 1)]
_haut, _bas = contour(); _miroir = lambda q: q * [-1, 1]
CONTOUR = np.vstack([_haut, _bas, _miroir(_bas[::-1]), _miroir(_haut[::-1])])


def etoffe_sdf(p, face, frange=0.0, cousu=True):
    """Below zero on the cloth. frange: grows the tears and the hem (for the drawing of the worn edge)."""
    p = np.asarray(p, np.float64); q = np.c_[p, np.full(len(p), face * 3.0)].astype(F); X, Z = p[:, 0], p[:, 1]
    d = poly(p, CONTOUR) if cousu else np.full(len(p), -1.0); w1 = noise(q, 26, 3, 3) * .0035; w2 = noise(q, 9, 5, 3)
    d = np.maximum(d, HEM - .012 + w2 * .030 + noise(q, 48, 6, 2) * .007 - Z + frange)                                                                  # gnawed hem
    d = np.maximum(d, np.abs(X) - (.735 + w2 * .018 + noise(q, 40, 7, 2) * .006) + frange)
    f = np.hypot(X / .088, (Z - 1.662) / (.046 if face == 0 else .018)); d = np.maximum(d, (1 - f) * (.046 if face == 0 else .018) + w1 * .4 + frange * .5)                       # neck
    T, H = FACES[face]
    for l, w in T:
        m = np.nonzero(((p > l.min(0) - abs(w) - .03) & (p < l.max(0) + abs(w) + .03)).all(1))[0]
        if len(m):
            e, t, _ = path(p[m], l); t = np.clip(t, 0, 1); prof = (1 - t) ** .75 if w > 0 else np.maximum(np.sin(t * np.pi), 0) ** .7; d[m] = np.maximum(d[m], abs(w) / 2 * prof + w1[m] * .5 * np.minimum(1, prof * 3) - e + frange * np.minimum(1, prof * 4))
    for x, z, r in H:
        m = (np.abs(X - x) < .06) & (np.abs(Z - z) < .06)
        if m.any():
            d[m] = np.maximum(d[m], r - np.hypot(X[m] - x, Z[m] - z) * (1 + .35 * noise(q[m] + 7, 70, 11, 2)) + frange)
    return d


# ---------------------------------------------------------------- her body, for the cloth
def os_saillants(P, N):
    """What starvation shows through the cloth: vertebrae, shoulder blades, hip bones, knees."""
    h = np.zeros(len(P)); y = np.interp(P[:, 2], [.98, 1.17, 1.40, 1.60], [.03, .055, .090, .03]); dos = ss(P[:, 1] - y, .0, .03) * (np.abs(P[:, 0]) < .17)
    z = (P[:, 2] - .98) / .036; h += dos * np.exp(-(P[:, 0] / .012) ** 2) * (P[:, 2] > .95) * (.006 + .011 * np.exp(-((z % 1 - .5) / .26) ** 2))
    for s in (-1, 1):
        d, t, _ = path(np.stack([P[:, 0] * s, P[:, 2]], 1), [(.045, 1.50), (.052, 1.42), (.075, 1.345), (.110, 1.43), (.150, 1.555)]); h += dos * np.exp(-(d / .013) ** 2) * .014
        e = np.linalg.norm(P - A(s * .115, -.045, 1.045), axis=1); h += np.exp(-(e / .028) ** 2) * .016
        e = np.linalg.norm(P - A(s * .095, -.075, .53), axis=1); h += np.exp(-(e / .032) ** 2) * .010
    return h


def corps_solide(bones, yeux, h=.0065):
    """Still part of the body as a distance grid, and the arms as round cones."""
    import corps, visage
    P, f, names, w, _ = corps.corps(bones); N = visage.normals(P, f); P = P + N * os_saillants(P, N)[:, None]; N = visage.normals(P, f)
    bras = sum(w[:, names.index(b + s)] for b in ("arm", "fore") for s in "LR"); k = (bras < .55) | (np.abs(P[:, 0]) < .172)
    R, H, hf, _, hs = visage.tete(); H = H + yeux; HN = visage.normals(H, hf); c = H[:, 2] < 1.74
    g = Grille.maillage([(P[k], N[k], .0), (H[c], HN[c], 0.0)], (-.42, -.34, -.02), (.42, .36, 1.80), h, .7)
    return g


def bras_cones(bones, leve):
    """Arm cones with the arm lifted sideways by `leve` (0 rest, 1 spread)."""
    A_, B_, ra, rb = [], [], [], []
    for s, n in ((1, "L"), (-1, "R")):
        sh, el, wr = (A(*q) for q in (bones["arm" + n][0], bones["fore" + n][0], bones["fore" + n][1])); a = math.atan2(sh[2] - el[2], abs(el[0] - sh[0])) * leve * s; c, d = math.cos(a), math.sin(a)
        r = lambda q: sh + A((q - sh)[0] * c - (q - sh)[2] * d, (q - sh)[1], (q - sh)[0] * d + (q - sh)[2] * c)
        e, w = r(el), r(wr); A_ += [sh, e]; B_ += [e, w]; ra += [.046, .034]; rb += [.034, .023]
    return A(*A_), A(*B_), A(*ra), A(*rb)


def coudre():
    """Two panels sewn at the shoulders, sleeves and sides: points of the pattern (x, z), panel sign, triangles."""
    haut, bas = (reechantillonner(q, PAS) for q in (_haut, _bas)); C = np.vstack([haut, bas, _miroir(haut), _miroir(bas)]); lots = []
    for k in (0, 1):
        P, T = trianguler(lambda p, k=k: np.maximum(etoffe_sdf(p, k), poly(p, CONTOUR)), ((-.80, .02), (.80, 1.70)), PAS, C, rng=np.random.default_rng(k)); lots.append((P, T))
    n = len(C); (P0, T0), (P1, T1) = lots; m = len(P0); T1 = np.where(T1 < n, T1, T1 - n + m)[:, ::-1]; P = np.vstack([P0, P1[n:]]); cote = np.r_[np.zeros(n), -np.ones(m - n), np.ones(len(P1) - n)]
    T = np.vstack([T0, T1]); face = np.r_[np.zeros(len(T0), int), np.ones(len(T1), int)]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = aretes(T); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))), False); g = np.bincount(lab).argmax(); k = lab[T[:, 0]] == g; T, face = T[k], face[k]     # no scrap floating by itself
    P, T, u = souder(P, T); return P, cote[u], T, face


def contraintes(P, T, C=None):
    """Stretch and fold constraints, with lengths read on the pattern."""
    E = aretes(T); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); B, k = plis(T); a, b = P[k[:, 0]], P[k[:, 1]]; d = b - a; l = np.linalg.norm(d, axis=1) + 1e-9; d = d / l[:, None]
    u, v = P[B[:, 0]] - a, P[B[:, 1]] - a; pu, pv = (u * d).sum(1), (v * d).sum(1); hu, hv = (np.abs(q[:, 0] * d[:, 1] - q[:, 1] * d[:, 0]) for q in (u, v)); LB = np.hypot(pu - pv, hu + hv); return E, L, B, LB


def couper_fouta():
    P, T = trianguler(fouta_sdf, ((-FL / 2 - .02, -.03), (FL / 2 + .02, FH + .004)), PAS); e = aretes(T)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))), False); P, T, _ = souder(P, T[lab[T[:, 0]] == np.bincount(lab).argmax()]); return P, T


def patrons(refaire=False):
    f = os.path.join(ROOT, "build/patron_teryel.npz")
    if refaire or not os.path.exists(f):
        P, cote, T, face = coudre(); Q, U = couper_fouta(); np.savez_compressed(f, P=P, cote=cote, T=T, face=face, Q=Q, U=U)
    d = np.load(f); return [d[k] for k in ("P", "cote", "T", "face", "Q", "U")]


def simuler(bones, yeux, duree=(1.3, 1.5), ips=60, sous=11):
    """Gandoura and fouta together: the belt gathers both, the arms come down, everything falls into place."""
    t0 = time.time(); G = corps_solide(bones, yeux); P, cote, T, face, Q, U = patrons("patron" in sys.argv); n, m = len(P), len(Q); print("patron %d + %d points, %.0f s" % (n, m, time.time() - t0), flush=True)
    dc = np.maximum(-poly(P, CONTOUR), 0); X, Z = P[:, 0], P[:, 1]
    # sewn flat pieces opened around her, arms spread
    corps_ = np.abs(X) < .33; pr = np.sqrt(np.clip(dc / np.where(corps_, .20, .15), 0, 1)); yc = np.interp(Z, [.3, .98, 1.17, 1.40, 1.60, 1.67], [.02, .03, .055, .07, .02, .0]); yc = np.where(np.abs(X) > .17, yc + (np.interp(np.abs(X), [.17, .58, .80], [.005, .005, .02]) - yc) * ss(np.abs(X), .17, .32), yc)
    x = np.c_[X, yc + cote * pr * np.where(corps_, .215, .085), Z + .012]; r0 = np.c_[X, cote * np.minimum(dc, .05), Z]
    E, L, B, LB = contraintes(P, T); E2, L2, B2, LB2 = contraintes(Q, U); Zf = TAILLE + .022 - (FH - Q[:, 1])
    # the fouta starts as a wide half cylinder in front of the skirt
    rx, ry = .375, .265; a = np.linspace(-np.pi, np.pi, 2001); c = np.c_[np.sin(a) * rx, -np.cos(a) * ry]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s -= s[1000]; an = np.interp(Q[:, 0] + DECALE, s, a); ev = 1 + (TAILLE - Zf) * .22
    xf = np.c_[np.sin(an) * rx * ev, .035 - np.cos(an) * ry * ev, Zf]; rf = np.c_[Q[:, 0], Q[:, 0] * 0, Q[:, 1]]
    S = Solveur(np.vstack([x, xf]), np.vstack([E, B, E2 + n, B2 + n]), np.r_[L, LB, L2, LB2], np.r_[np.full(len(L), 2e-7), np.full(len(LB), 1.0e-3), np.full(len(L2), 2e-7), np.full(len(LB2), 3e-4)], np.r_[np.zeros(n), np.ones(m)], np.vstack([r0, rf])); print("%d contraintes, %d couleurs" % (len(S.E), len(S.st) - 1), flush=True)
    dt = 1 / ips / sous; N1, N2 = int(duree[0] * ips), int(duree[1] * ips); b1 = np.nonzero((np.abs(Z - CAPT) < .024) & (np.abs(X) < .345))[0]; b2 = np.nonzero(Zf > TAILLE - .024)[0] + n; bande = np.r_[b1, b2]; cz = np.r_[TAILLE + (Z[b1] - CAPT), Zf[b2 - n]]; lim0 = np.r_[np.full(len(b1), .0060), np.full(len(b2), .0125)]; f = 0.0
    def ceinture(S):
        q = S.x[bande]; d = G(q); g = np.stack([G(q + e) - G(q - e) for e in np.eye(3) * .008], 1) / .016; g[:, 2] = 0; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
        S.x[bande] -= g * np.minimum(np.maximum(d - lim0 - .26 * (1 - f), 0) * .25, .0012)[:, None]; S.x[bande, 2] += (cz - q[:, 2]) * .12; b = S.x[:, 2] < .006; S.x[b, 2] = .006; S.x[b, :2] = S.p[b, :2]
    for i in range(N1 + N2):
        a, a2 = (ss(np.float32(min((i + u) / N1, 1)), .30, 1.0) for u in (0, 1)); f = float(ss(np.float32(i / ips), .02, .75)); fr = .9985 if i < N1 + N2 * .6 else .996
        for j in range(sous):
            q0, q1 = (bras_cones(bones, 1 - (a + (a2 - a) * u / sous)) for u in (j, j + 1)); cones = (q1[0], q1[1], q1[2], q1[3], q1[0] - q0[0], q1[1] - q0[1]); S.pas(dt, G, .0032, .45, cones, soi=.0056, frein=fr, extra=ceinture)
        if i % 30 == 29:
            print("   %.1f s : vitesse %.3f m/s, etirement %.3f, %.0f s" % ((i + 1) / ips, np.linalg.norm(S.v, axis=1).mean(), np.mean(np.linalg.norm(S.x[E[:, 0]] - S.x[E[:, 1]], axis=1) / L) - 1, time.time() - t0), flush=True)
    ecrire(robe_x=S.x[:n].astype(F), robe_p=P.astype(F), robe_cote=cote.astype(F), robe_t=T.astype(np.int32), robe_face=face.astype(np.int8), fouta_x=S.x[n:].astype(F), fouta_p=Q.astype(F), fouta_t=U.astype(np.int32)); print("robe", S.x.min(0), S.x.max(0))


# ---------------------------------------------------------------- the fouta: striped cloth tied over the skirt
FL, FH, DECALE = 1.04, .80, .06                               # width round the hips, length, how far it is turned to her left


def _fouta_abimee():
    r = np.random.default_rng(77); T = []
    for x in np.linspace(-.46, .46, 11) + r.normal(0, .02, 11):
        L = r.uniform(.03, .09) if r.random() < .6 else r.uniform(.14, .38); q = [(x, -.02)]; m = max(3, int(L / .03)); k = r.normal(0, .06)
        for j in range(m):
            q.append((q[-1][0] + (k + r.normal(0, .08)) * L / m, (j + 1) * (L + .02) / m))
        T.append((A(*q), r.uniform(.008, .03)))
    H = [(r.uniform(-.45, .45), .02 + .6 * r.random() ** 1.5, r.uniform(.003, .010) if r.random() < .8 else r.uniform(.012, .026)) for _ in range(34)]; T.append((A((.55, .30), (.44, .27), (.38, .18), (.30, .12), (.29, -.03)), .05)); return T, H


FOUTA = _fouta_abimee()


def fouta_sdf(p, frange=0.0):
    p = np.asarray(p, np.float64); q = np.c_[p, np.full(len(p), 9.0)].astype(F); X, Z = p[:, 0], p[:, 1]; w1 = noise(q, 26, 23, 3) * .0035
    d = np.maximum(np.maximum(np.abs(X) - FL / 2 - noise(q, 40, 27, 2) * .003 + frange, Z - FH), .006 + noise(q, 10, 25, 3) * .016 + noise(q, 60, 26, 2) * .005 - Z + frange)
    d = np.maximum(d, .11 - np.hypot(X - .56, Z + .0) + w1 * 3 + frange); T, H = FOUTA
    for l, w in T:
        m = np.nonzero(((p > l.min(0) - abs(w) - .03) & (p < l.max(0) + abs(w) + .03)).all(1))[0]
        if len(m):
            e, t, _ = path(p[m], l); prof = np.maximum(1 - np.clip(t, 0, 1), 0) ** .75; d[m] = np.maximum(d[m], w / 2 * prof + w1[m] * .5 * np.minimum(1, prof * 3) - e + frange * np.minimum(1, prof * 4))
    for x, z, r in H:
        m = (np.abs(X - x) < .07) & (np.abs(Z - z) < .07)
        if m.any():
            d[m] = np.maximum(d[m], r - np.hypot(X[m] - x, Z[m] - z) * (1 + .35 * noise(q[m] + 3, 70, 31, 2)) + frange)
    return d


def normales(x, T):
    n = np.zeros_like(x); a = np.cross(x[T[:, 1]] - x[T[:, 0]], x[T[:, 2]] - x[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def ecrire(**k):
    d = dict(np.load(CACHE)) if os.path.exists(CACHE) else {}; d.update(k); np.savez_compressed(CACHE, **d)


if __name__ == "__main__":
    import teryel
    simuler(teryel.BONES, teryel.YEUX)
