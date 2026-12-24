"""The country round the house, as it is seen from the lane and over the walls of the yard: the Djurdjura under the moon in November.
A relief of 14 km is raised and worn down by water, planted with trees and villages, rendered once from the door of the house, then drowned in mist. Gives two textures: `fond_montagnes` (band of 360 x 52 degrees, cut out along the ridges) and `ciel_nuit` (dome).

usage: paysage.py relief | rendu [--moitie] [--tranche=k/n] | ciel | compose        in this order; the intermediate files stay in build/paysage/
"""
import heapq, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ICI, "build", "paysage"); os.makedirs(D, exist_ok=True)
F = np.float32
X0, Y0, PAS, N = -7000.0, -9500.0, 10.0, 1400                      # south-west corner, cell and size of the relief
OEIL = (1.5, -4.0, 1.75)                                           # eye: in the lane, before the door
VERS_LUNE = np.array((4.45, -1.27, 3.38)) / np.linalg.norm((4.45, -1.27, 3.38))
W, H, BAS, HAUT = 8192, 1024, -24.0, 28.0                          # the band


# ------------------------------------------------------------------ relief
def fbm(n, graine, base, oct_, persist=.5, ride=False):
    """Gradient-free fractal noise on n x n, base cells across; ride: ridged."""
    r = np.random.default_rng(graine); out = np.zeros((n, n), F); a, t = 1.0, 0; w = np.ones((n, n), F)
    for o in range(oct_):
        k = int(base * 2 ** o) + 3; g = r.normal(0, 1, (k + 3, k + 3)).astype(F); c = np.linspace(1, k, n); m = map_coordinates(g, np.meshgrid(c, c, indexing="ij"), order=3, mode="reflect") * .75
        if ride:
            m = (1 - np.abs(np.clip(m, -1, 1))) ** 2 * w; w = np.clip(m * 1.6, 0, 1); m = m * 2 - 1
        out += a * m; t += a; a *= persist
        if k > n // 2:
            break
    return out / t


def rampe(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


@njit(cache=True)
def eroder(h, gouttes, graine, inertie=.05, capa=4.0, mini=.01, depot=.30, prise=.30, evap=.012, grav=4.0, rayon=3, vie=64):
    """Drops of rain that roll down, dig and drop their load. h in cells."""
    np.random.seed(graine); n = h.shape[0]; B = []
    for i in range(-rayon, rayon + 1):
        for j in range(-rayon, rayon + 1):
            d = math.sqrt(i * i + j * j)
            if d < rayon:
                B.append((i, j, 1 - d / rayon))
    s = 0.0
    for b in B:
        s += b[2]
    for _ in range(gouttes):
        x, y = np.random.random() * (n - 3) + 1, np.random.random() * (n - 3) + 1; dx = dy = 0.0; v, eau, sed = 1.0, 1.0, 0.0
        for _ in range(vie):
            i, j = int(x), int(y); u, w = x - i, y - j; a, b, c, d = h[i, j], h[i + 1, j], h[i, j + 1], h[i + 1, j + 1]; gx = (b - a) * (1 - w) + (d - c) * w; gy = (c - a) * (1 - u) + (d - b) * u; z = a * (1 - u) * (1 - w) + b * u * (1 - w) + c * (1 - u) * w + d * u * w; dx = dx * inertie - gx * (1 - inertie); dy = dy * inertie - gy * (1 - inertie); l = math.sqrt(dx * dx + dy * dy)
            if l < 1e-9:
                break
            dx /= l; dy /= l; x += dx; y += dy
            if x < 1 or y < 1 or x > n - 3 or y > n - 3:
                break
            i2, j2 = int(x), int(y); u2, w2 = x - i2, y - j2; z2 = h[i2, j2] * (1 - u2) * (1 - w2) + h[i2 + 1, j2] * u2 * (1 - w2) + h[i2, j2 + 1] * (1 - u2) * w2 + h[i2 + 1, j2 + 1] * u2 * w2; dz = z2 - z; cap = max(-dz * v * eau * capa, mini)
            if sed > cap or dz > 0:
                q = min(dz, sed) if dz > 0 else (sed - cap) * depot; sed -= q; h[i, j] += q * (1 - u) * (1 - w); h[i + 1, j] += q * u * (1 - w); h[i, j + 1] += q * (1 - u) * w; h[i + 1, j + 1] += q * u * w
            else:
                q = min((cap - sed) * prise, -dz)
                for bi, bj, bw in B:
                    a_, b_ = i + bi, j + bj
                    if 0 <= a_ < n and 0 <= b_ < n:
                        h[a_, b_] -= q * bw / s
                sed += q
            v = math.sqrt(max(0.0, v * v - dz * grav)); eau *= 1 - evap
    return h


@njit(cache=True)
def ebouler(h, pente, tours):
    """Screes: what is steeper than the slope slides."""
    n = h.shape[0]
    for _ in range(tours):
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    d = h[i, j] - h[i + a, j + b] - pente
                    if d > 0:
                        h[i, j] -= d * .22; h[i + a, j + b] += d * .22
    return h


@njit(cache=True)
def _combler(h, base):
    """Every cell drains: priority flood from the base levels. Returns the order of visit and the cell each one drains to."""
    n = h.shape[0]; m = n * n; H_ = h.ravel(); vu = np.zeros(m, np.bool_); rec = np.arange(m); ordre = np.empty(m, np.int64); q = 0; T = [(H_[0], 0)]; T.pop()
    for i in range(m):
        if base[i]:
            heapq.heappush(T, (H_[i], i)); vu[i] = True
    while T:
        z, i = heapq.heappop(T); ordre[q] = i; q += 1; a, b = i // n, i % n
        for da in (-1, 0, 1):
            for db in (-1, 0, 1):
                c, d = a + da, b + db
                if (da or db) and 0 <= c < n and 0 <= d < n:
                    k = c * n + d
                    if not vu[k]:
                        vu[k] = True; rec[k] = i
                        if H_[k] <= z:
                            H_[k] = z + 1e-3
                        heapq.heappush(T, (H_[k], k))
    return ordre[:q], rec


@njit(cache=True)
def soulever(h, U, K, base, dx, dt, tours, m_=.45, pente=1.0):
    """The land rises, the streams cut it down (Braun and Willett, slope to the power 1), the slopes give way when too steep."""
    n = h.shape[0]; m = n * n
    for t in range(tours):
        H_ = h.ravel(); u = U.ravel(); k = K.ravel()
        for i in range(m):
            if not base[i]:
                H_[i] += u[i] * dt
        ordre, rec = _combler(h, base)
        for i in range(m):                                                     # steepest way down, now that every cell has one
            if base[i]:
                continue
            a, b = i // n, i % n; best = 0.0
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    c, d = a + da, b + db
                    if (da or db) and 0 <= c < n and 0 <= d < n:
                        s = (H_[i] - H_[c * n + d]) / (1.41421356 if da and db else 1.0)
                        if s > best:
                            best = s; rec[i] = c * n + d
        A = np.full(m, dx * dx); idx = np.argsort(H_)
        for q in range(m - 1, -1, -1):
            i = idx[q]
            if rec[i] != i:
                A[rec[i]] += A[i]
        for q in range(m):
            i = idx[q]; r = rec[i]
            if r != i and not base[i]:
                l = dx * (1.41421356 if (abs(i // n - r // n) + abs(i % n - r % n)) == 2 else 1.0); f = k[i] * dt * A[i] ** m_ / l; H_[i] = (H_[i] + f * H_[r]) / (1 + f); H_[i] = min(H_[i], H_[r] + pente * l)
    return h, A.reshape(n, n)


def _force(x, y):
    """Uplift: a wall of limestone in the south, foothills before it, our own hills; the wadi between them."""
    n = len(x); oued = -1500 + 330 * np.sin(x / 1150 + .6) + 160 * np.sin(x / 430 + 2); crete = -5300 + 380 * np.sin(x / 1900 + 1.1) + 150 * np.sin(x / 600); pics = 1 + .34 * np.exp(-((x + 1250) / 560) ** 2) + .18 * np.exp(-((x - 250) / 380) ** 2) + .28 * np.exp(-((x - 1900) / 620) ** 2) - .22 * np.exp(-((x - 1050) / 330) ** 2) - .20 * np.exp(-((x + 2450) / 480) ** 2) + .16 * np.exp(-((x + 3700) / 700) ** 2); b1, b2 = fbm(n, 21, 6, 4), fbm(n, 22, 16, 4)
    d = np.abs(y - crete - 160 * b1); mur = np.exp(-(d / 1050) ** 2.6) * pics; pied = np.exp(-((y + 3000) / 1500) ** 2); nous = rampe((y - oued) / 900); return (.10 + 1.35 * mur + .24 * pied + .34 * nous) * (1 + .35 * b1 + .25 * b2), mur, oued


def relief():
    t = time.time(); n = N // 2; e = PAS * 2; x, y = np.meshgrid(X0 + np.arange(n) * e, Y0 + np.arange(n) * e, indexing="ij"); U, mur, oued = _force(x, y); bz_ = 60 * fbm(n, 24, 10, 5) + 25 * fbm(n, 25, 30, 4); lit = np.abs(y - oued) < e * 1.2; bord = np.zeros((n, n), bool); bord[0], bord[-1], bord[:, 0], bord[:, -1] = True, True, True, True; h = np.where(lit | bord, 0, 5 + np.clip(bz_, -4, 60)).astype(np.float64); h[lit] = (40 + x[lit] * .006); base = (lit | bord); K = 1.0 * (1 - .45 * np.clip(mur, 0, 1)) * (1 + .35 * fbm(n, 26, 24, 4))
    h, A = soulever(h, (U * 1.0).astype(np.float64), (K * .0065).astype(np.float64), base.ravel(), e, 6.0, 130, .45, .92); print("fleuves", h.min(), h.max(), round(time.time() - t), "s", flush=True)
    h = zoom(h, 2, order=3)[:N, :N]; x, y = np.meshgrid(X0 + np.arange(N) * PAS, Y0 + np.arange(N) * PAS, indexing="ij"); _, mur, _ = _force(x, y); roc = fbm(N, 35, 15, 6, .48, True); c_ = np.clip(mur, 0, 1.35) ** 2.2; h = h * (1 + .30 * np.clip(mur, 0, 1)) + c_ * (roc * 260 + 90 * fbm(N, 37, 9, 3)); h = h + fbm(N, 31, 60, 5) * 7 + fbm(N, 32, 34, 5, .55, True) * 16 * np.clip(h / 500, .2, 2); u = ebouler((h / PAS).astype(np.float64), 1.25, 5); u = eroder(u, 1100000, 5, rayon=3, prise=.30, capa=4.0); u = ebouler(u, 1.5, 3); h = (gaussian_filter(u, .35) * PAS).astype(F); np.save(os.path.join(D, "relief_brut.npy"), h); print(h.min(), h.max(), round(time.time() - t), "s"); ombre(h)


def ombre(h):
    gx, gy = np.gradient(h, PAS); n = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); s = np.clip((-gx * VERS_LUNE[0] - gy * VERS_LUNE[1] + VERS_LUNE[2]) * n, 0, 1); from PIL import Image; Image.fromarray((np.clip(s.T[::-1] ** .8, 0, 1) * 255).astype(np.uint8)).resize((1000, 1000)).save(os.path.join(D, "relief.png"))


# ------------------------------------------------------------------ the country as a function
_R = {}


def sol(x, y):
    """Height above the threshold of the house: the relief, joined to the ground modelled round the lane."""
    if not _R:
        import objets_rue as ru
        h = gaussian_filter(np.load(os.path.join(D, "relief_brut.npy")), .75); t = np.linspace(np.pi * 1.1, np.pi * 1.9, 181); e = 0
        for q in (110, 160, 210):
            a, b = q * np.cos(t), q * np.sin(t); e += float(np.mean(_lire(h, a, b) - ru.terrain(a, b))) / 3
        _R.update(h=h - e, t=ru.terrain)
    if np.ndim(x) == 0:
        return sol(np.array([x], float), np.array([y], float))[0]
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.hypot(x, y); k = rampe((q - 60) / (130 + 110 * rampe((40 - y) / 130))); z = _lire(_R["h"], x, y); w = k < 1
    if w.any():
        z = np.where(w, z * k + np.where(w, _R["t"](np.where(w, x, 0), np.where(w, y, 0)), 0) * (1 - k), z)
    return z


def _lire(h, x, y):
    return map_coordinates(h, [np.clip((np.asarray(x, float) - X0) / PAS, 1, N - 2), np.clip((np.asarray(y, float) - Y0) / PAS, 1, N - 2)], order=1)


def pente(x, y, e=9.0):
    gx, gy = (sol(x + e, y) - sol(x - e, y)) / (2 * e), (sol(x, y + e) - sol(x, y - e)) / (2 * e); return gx, gy


_B = {}


def tache(x, y, echelle, graine):
    """Patches, about 0..1, the size of echelle metres."""
    if graine not in _B:
        _B[graine] = np.random.default_rng(graine).random((256, 256)).astype(F)
    u = lambda e, d: map_coordinates(_B[graine], [(np.asarray(x) / e + d) % 256, (np.asarray(y) / e + d * 1.7) % 256], order=1, mode="wrap"); return .58 * u(echelle, 3.1) + .28 * u(echelle / 2.1, 40.7) + .14 * u(echelle / 4.3, 90.2)


VILLAGES = [((-42, -24), (500, 1500), 70), ((20, 44), (450, 1500), 80), ((-10, 8), (1500, 2700), 90), ((8, 24), (2300, 3400), 60), ((-30, -13), (2600, 3800), 50)]      # azimuth from the south, positive to the west; how far; houses


def visible(px, py, h):
    """Is the ground at px, py, raised by h, in sight from the lane?"""
    px, py = np.atleast_1d(px).astype(float), np.atleast_1d(py).astype(float); t = np.linspace(.03, .985, 150)[None]; x = OEIL[0] + (px - OEIL[0])[:, None] * t; y = OEIL[1] + (py - OEIL[1])[:, None] * t; zc = OEIL[2] + (sol(px, py) + h - OEIL[2])[:, None] * t; return ((sol(x, y) < zc) | (np.hypot(x, y) < 40)).all(1)


def cretes():
    """Where the villages sit: the highest shoulder in each window, then houses crowded along the crest."""
    r = np.random.default_rng(31); out = []
    for (a0, a1), (d0, d1), nb in VILLAGES:
        an, d = np.meshgrid(np.radians(np.linspace(a0, a1, 44)), np.linspace(d0, d1, 60), indexing="ij"); a, b = _xy(an, d); z = sol(a, b); t = np.linspace(0, 2 * np.pi, 13)[:-1]; tour = np.mean([sol(a + 130 * np.cos(k), b + 130 * np.sin(k)) for k in t], 0); v = visible(a.ravel(), b.ravel(), 4.0).reshape(a.shape).astype(F); sc = np.clip(z - tour, -40, 45) + 70 * gaussian_filter(v, 1.6) - 55 * np.clip(np.hypot(*pente(a, b)) - .45, 0, 1); i = np.unravel_index(np.argmax(sc), sc.shape); px, py = float(a[i]), float(b[i]); M = []; essai = 0
        while len(M) < nb and essai < 6000:
            essai += 1; e = 34 + 12 * math.sqrt(nb) * min(1, essai / 900); x, y = px + r.normal(0, e), py + r.normal(0, e * .8); z = float(sol(x, y))
            if float(sol(px, py)) - z > 14 + e * .28 or any(math.hypot(x - q[0], y - q[1]) < 10.2 for q in M) or math.hypot(x, y) < 330 or not visible(x, y, 7)[0]:
                continue
            gx, gy = pente(x, y); M.append((x, y, z, math.atan2(gy, gx) + r.normal(0, .16) + (math.pi / 2 if r.random() < .3 else 0), r.random()))
        out.append(M)
    return out


# ------------------------------------------------------------------ dressing and picture
def _grille(moitie):
    """Fan of the ground round the eye, finer to the south, where the view opens. 0 = south, turning to the west."""
    f = 2 if moitie else 1; a = np.radians(np.r_[np.linspace(-120, 120, 3600 // f, endpoint=False), np.linspace(120, 240, 600 // f, endpoint=False)]); R = np.r_[np.geomspace(36, 400, 120 // f, endpoint=False), np.linspace(400, 2600, 230 // f, endpoint=False), np.linspace(2600, 7600, 430 // f)]; return a, R


def _xy(a, R):
    return OEIL[0] - np.sin(a) * R, OEIL[1] - np.cos(a) * R                    # south first, west (x < 0) on the right of who looks


def habits(x, y, z):
    """Colour of the ground: fields and hedges, scrub, limestone, screes, snow over 550 m above the village."""
    from scipy.spatial import cKDTree
    gx, gy = pente(x, y, 11); p = np.hypot(gx, gy); g = np.random.default_rng(41); C = lambda *c: np.array(c, F)
    n1, n2, n3 = tache(x, y, 260, 51), tache(x, y, 60, 52), tache(x, y, 14, 53); c = C(.085, .088, .040) * (1 - n1)[..., None] + C(.115, .095, .058) * n1[..., None]; c = c * (.70 + .60 * n2)[..., None]
    S = np.stack([g.uniform(-4500, 4500, 26000), g.uniform(-5000, 2500, 26000)], 1); K = cKDTree(S); q = np.stack([x.ravel() + 14 * n2.ravel(), y.ravel() + 14 * n1.ravel()], 1); d, j = K.query(q, k=2, workers=-1); haie = np.exp(-((d[:, 1] - d[:, 0]) / 5.0) ** 2).reshape(x.shape); j = j[:, 0].reshape(x.shape); T_ = g.random((26000, 3)).astype(F); tr = T_[j]; ch = rampe((.42 - p) / .16) * rampe((330 - z) / 120)      # small fields with their hedges on the gentle slopes
    champ_ = np.where((tr[..., 0] < .34)[..., None], C(.105, .072, .045), np.where((tr[..., 0] < .70)[..., None], C(.080, .100, .038), C(.165, .150, .085))) * (.75 + .5 * tr[..., 1:2]) * (.85 + .3 * n3)[..., None]; ch = ch[..., None]; c = c * (1 - ch * .8) + champ_ * ch * .8; c = c * (1 - (.72 * haie)[..., None] * ch)
    maq = rampe((n2 * .6 + n3 * .4 + .34 * np.clip(p, 0, 1.2) - .50) / .16) * rampe((760 - z) / 200); c = c * (1 - maq[..., None] * .85) + C(.026, .034, .017) * (maq * .85)[..., None]
    ro = rampe((p + .22 * (n2 - .5) + .25 * rampe((z - 250) / 500) - .66 - .62 * (1 - rampe((z - 40) / 330))) / .22); st = .5 + .5 * np.sin(z * .20 + 7 * n1 + 5 * n2); c = c * (1 - ro)[..., None] + (C(.185, .177, .160) * (.50 + .34 * st + .46 * n3)[..., None]) * ro[..., None]
    ne = rampe((z + 190 * (n1 - .5) + 150 * (n2 - .5) + 120 * (n3 - .5) - 190 * np.clip(p - .75, 0, 1) * 2.2 + 60 * np.clip(-gy, -1, 1) - 640) / 170); c = c * (1 - ne)[..., None] + C(.72, .76, .82) * (ne * (.88 + .12 * n3))[..., None]
    oued = -1500 + 330 * np.sin(x / 1150 + .6) + 160 * np.sin(x / 430 + 2); li = np.exp(-((y - oued) / 26) ** 4); c = c * (1 - li)[..., None] + C(.24, .23, .21) * (li * (.7 + .5 * n3))[..., None]; return np.clip(c, 0, 1), p, ne, ro


def terrasses(x, y, z):
    """Dry-stone terraces of the gentle slopes near the villages: height added, and how much of a wall shows."""
    p = np.hypot(*pente(x, y, 14)); m = rampe((p - .10) / .10) * rampe((.62 - p) / .14) * rampe((tache(x, y, 230, 71) - .47) / .07) * rampe((170 - z) / 60) * rampe((1500 - np.hypot(x, y)) / 400) * rampe((np.hypot(x, y) - 75) / 60); e = 3.1; t = (z + 1.6 * tache(x, y, 60, 72)) / e; f = t - np.floor(t); return m * e * .82 * (rampe((f - .74) / .22) - f), m * np.exp(-((f - .86) / .10) ** 2) * (.55 + .7 * tache(x, y, 7, 73))


def rendu(moitie=False, tranche=None, spp=20):
    t0 = time.time(); import bpy, bmesh, random
    from bl import make, Vector, Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = random.Random(9); g = np.random.default_rng(9); a, R = _grille(moitie); A, RR = np.meshgrid(a, R, indexing="ij"); x, y = _xy(A, RR); z = sol(x, y); loin = rampe((RR - 2600) / 800); z = z + (tache(x, y, 9, 61) - .5) * 1.6 * rampe((RR - 60) / 200) * (1 + 3 * loin); c, p, ne, ro = habits(x, y, z); dz, pierre = terrasses(x, y, z); z = z + dz; pierre = np.clip(pierre, 0, 1)[..., None]; c = c * (1 - pierre) + np.array((.21, .195, .165), F) * pierre; c = c * (.62 + .52 * tache(x, y, 4.5, 74) + .24 * tache(x, y, 1.7, 75))[..., None]
    print("sol", x.shape, round(time.time() - t0), "s", flush=True); na, nr = x.shape

    def matiere(nom, col=None, rough=.95, attr=None, trans=0, emi=None):
        m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .15
        if attr:
            q = t.nodes.new("ShaderNodeAttribute"); q.attribute_name = attr; t.links.new(q.outputs["Color"], b.inputs["Base Color"])
        elif col:
            b.inputs["Base Color"].default_value = (*col, 1)
        if trans:                                                              # leaves: they let some of the moon through
            o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); tr, mi = t.nodes.new("ShaderNodeBsdfTranslucent"), t.nodes.new("ShaderNodeMixShader"); tr.inputs[0].default_value = (*[k * 1.2 for k in col], 1); mi.inputs[0].default_value = trans; t.links.new(b.outputs[0], mi.inputs[1]); t.links.new(tr.outputs[0], mi.inputs[2]); t.links.new(mi.outputs[0], o.inputs[0])
        if emi:
            b.inputs["Emission Color"].default_value = (*emi, 1); b.inputs["Emission Strength"].default_value = 1
        return m

    def maillage(nom, V, Fq, mat, col=None):
        me = bpy.data.meshes.new(nom); V, Fq = np.asarray(V, F), np.asarray(Fq, np.int32); k = Fq.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel()); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, k, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool)) if col is not None else None
        me.update(calc_edges=True)
        if col is not None:
            q = me.color_attributes.new("teinte", "FLOAT_COLOR", "POINT"); q.data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(F).ravel())
        me.materials.append(mat); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
    i, j = np.meshgrid(np.arange(na), np.arange(nr - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); i2 = (i + 1) % na; maillage("sol", np.stack([x, y, z], -1).reshape(-1, 3), np.stack([i * nr + j, i * nr + j + 1, i2 * nr + j + 1, i2 * nr + j], 1), matiere("sol", attr="teinte"), c.reshape(-1, 3))
    el = np.degrees(np.arctan2(z - OEIL[2], RR)); hor = np.maximum.accumulate(el, 1)      # what the eye sees

    def vu(px, py, pz, h):
        d = np.hypot(px - OEIL[0], py - OEIL[1]); an = np.degrees(np.arctan2(-(px - OEIL[0]), -(py - OEIL[1]))); an = np.where(an < -120, an + 360, an); ia = np.clip(np.searchsorted(np.degrees(a), an), 0, na - 1); ir = np.clip(np.searchsorted(R, d) - 2, 0, nr - 1); return (np.degrees(np.arctan2(pz + h - OEIL[2], d)) > hor[ia, ir] - .10) & (d > 60) & (d < 6500)

    # trees: trunk and tufts of leaves in cards
    def arbre(nom, H_, l, feuille, mat, nf, bas, forme_, taille):
        nf, taille = (nf * 7, taille * .42) if nom[0] == "+" else (nf, taille); gg = np.random.default_rng(len(nom) * 7 + nf); V, Q = [], []; u = gg.normal(0, 1, (nf, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; k = gg.uniform(.55, 1, nf) ** .6; bos = 1 + .22 * np.sin(u[:, 0] * 5 + nf) + .18 * np.sin(u[:, 1] * 6 + 1) + .14 * np.sin(u[:, 2] * 7)
        P = u * k[:, None] * bos[:, None]; h01 = P[:, 2] * .5 + .5
        P = np.stack([P[:, 0] * l * forme_(h01), P[:, 1] * l * forme_(h01), bas + (H_ - bas) * np.clip(h01, -.05, 1.1)], 1); n = u + gg.normal(0, .5, (nf, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; e1 = np.cross(n, gg.normal(0, 1, (nf, 3))); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(n, e1); s_ = taille * gg.uniform(.6, 1.3, nf)[:, None]
        V = np.stack([P - e1 * s_ * .5 - e2 * s_ * .28, P + e1 * s_ * .1 - e2 * s_ * .5, P + e1 * s_ * .55 + e2 * s_ * .2, P - e1 * s_ * .1 + e2 * s_ * .5], 1).reshape(-1, 3); Q = np.arange(len(V)).reshape(-1, 4); t = 2 * math.pi * np.arange(5) / 5; w = .055 * H_ ** .8; T_ = np.r_[np.stack([np.cos(t) * w, np.sin(t) * w, 0 * t - .4], 1), np.stack([np.cos(t) * w * .6, np.sin(t) * w * .6, 0 * t + bas + .4 * (H_ - bas)], 1)]; Q2 = [[len(V) + q, len(V) + (q + 1) % 5, len(V) + 5 + (q + 1) % 5, len(V) + 5 + q] for q in range(5)]
        o = maillage(nom, np.r_[V, T_], np.r_[Q, Q2], mat); o.data.materials.append(bois); [setattr(f, "material_index", 1) for f in o.data.polygons[len(Q):]]; return o
    bois = matiere("bois", (.10, .085, .07)); ml = matiere("olivier", (.085, .100, .062), .7, trans=.22); mc = matiere("chene", (.030, .042, .019), .8, trans=.18); mk = matiere("cedre", (.024, .038, .026), .85, trans=.10); mf = matiere("frene", (.105, .080, .035), .8, trans=.25); my = matiere("cypres", (.022, .034, .020), .85, trans=.1); boule = lambda h: np.sqrt(np.clip(1.05 - (np.clip(h, 0, 1) * 1.5 - .62) ** 2, .1, 1)); cone = lambda h: np.clip(1.08 - h, .05, 1); fus = lambda h: np.sqrt(np.clip(np.sin(np.pi * np.clip(h * .92 + .06, 0, 1)), .02, 1))
    M = dict(olivier=[arbre("olivier%d" % q, 5.2, 2.7, 0, ml, 1500, 1.5, boule, .40) for q in range(3)], chene=[arbre("chene%dx" % q, 7.5, 3.3, 0, mc, 1500, 1.2, boule, .50) for q in range(2)], cedre=[arbre("cedre%dxy" % q, 13, 3.4, 0, mk, 900, 1.0, cone, .85) for q in range(2)], frene=[arbre("frene%dxyz" % q, 9.5, 2.6, 0, mf, 190, 2.4, boule, .6) for q in range(2)], cypres=[arbre("cypres_", 11, 1.0, 0, my, 380, .6, fus, .7)])
    M.update({"+olivier": [arbre("+olivier%d" % q, 5.2, 2.7, 0, ml, 1500, 1.5, boule, .40) for q in range(3)], "+chene": [arbre("+chene%dx" % q, 7.5, 3.3, 0, mc, 1500, 1.2, boule, .50) for q in range(2)], "+frene": [arbre("+frene%dxyz" % q, 9.5, 2.6, 0, mf, 190, 2.4, boule, .6) for q in range(2)], "+buisson": [arbre("+lentisque_%d" % q, 7.5, 5.2 + q, 0, mc if q else ml, 700, .2, boule, .95) for q in range(2)]})

    def semer(especes, P):
        """One instance for each row x, y, z, size, turn; the kinds are dealt at random."""
        if "+" + especes in M:                                                 # those near the house have seven times the leaves
            pr = np.hypot(P[:, 0], P[:, 1]) < 330; semer("+" + especes, P[pr]); P = P[~pr]
        o_ = M[especes]; k = g.integers(0, len(o_), len(P))
        for q, src in enumerate(o_):
            w = P[k == q]
            if not len(w):
                continue
            s_ = w[:, 3:4]; ca, sa = np.cos(w[:, 4:5]), np.sin(w[:, 4:5]); e1, e2 = np.c_[ca, sa, 0 * ca], np.c_[-sa, ca, 0 * ca]; V = np.stack([w[:, :3] + (-e1 - e2) * s_ / 2, w[:, :3] + (e1 - e2) * s_ / 2, w[:, :3] + (e1 + e2) * s_ / 2, w[:, :3] + (-e1 + e2) * s_ / 2], 1).reshape(-1, 3); p_ = maillage("semis_" + src.name, V, np.arange(len(V)).reshape(-1, 4), bois); src.parent = p_; p_.instance_type = "FACES"; p_.use_instance_faces_scale = True; p_.instance_faces_scale = 1; p_.show_instancer_for_render = False
    vill = cretes(); mais = np.array([m[:2] for v in vill for m in v]); from scipy.spatial import cKDTree; KM = cKDTree(mais); nb = {}
    f_ = .5 if moitie else 1; q = int(2000000 * f_); d = 70 + 4300 * g.random(q) ** .62; an = np.radians(g.uniform(-180, 180, q)); px, py = _xy(an, d); pz = sol(px, py); gx, gy = pente(px, py); pp = np.hypot(gx, gy); n1, n2, n3 = tache(px, py, 260, 51), tache(px, py, 60, 52), tache(px, py, 130, 63); ok = vu(px, py, pz, 6) & (KM.query(np.c_[px, py])[0] > 7) & (np.abs(py - (-1500 + 330 * np.sin(px / 1150 + .6) + 160 * np.sin(px / 430 + 2))) > 24); u = g.random(q)
    ol = ok & (n3 > .50) & (pp < .72) & (pz < 90) & (u < .55); ce = ok & ~ol & (pz > 260) & (pz < 780) & (tache(px, py, 420, 66) > .47) & (pp < 1.25) & (u < .8); ch = ok & ~ol & ~ce & (pz < 520) & (n2 + .28 * np.clip(pp, 0, 1) > .63) & (u < .55); fr = ok & ~ol & ~ce & ~ch & (pz < 200) & (n2 > .50) & (u > .93); cy = ok & ~ol & ~ce & ~ch & ~fr & (KM.query(np.c_[px, py])[0] < 70) & (u < .30)
    k = int(560000 * f_); d = 62 + 1100 * g.random(k) ** .75; an = np.radians(g.uniform(-180, 180, k)); bx, by = _xy(an, d); bz = sol(bx, by); bp = np.hypot(*pente(bx, by)); w = vu(bx, by, bz, 1.2) & (tache(bx, by, 60, 52) * .6 + tache(bx, by, 14, 53) * .4 + .30 * np.clip(bp, 0, 1.2) > .50 + .22 * g.random(k)) & (KM.query(np.c_[bx, by])[0] > 7); w = np.nonzero(w)[0]; nb["buissons"] = len(w)      # scrub: lentisk, broom, oak cut short
    M["buisson"] = [arbre("lentisque_%d" % q, 7.5, 5.2 + q, 0, mc if q else ml, 700, .2, boule, .95) for q in range(2)]; semer("buisson", np.c_[bx[w], by[w], bz[w] - .1, .10 + .22 * g.random(len(w)) ** 1.6, g.uniform(0, 6.28, len(w))])
    for nom, w, h in (("olivier", ol, 1), ("chene", ch, .9), ("cedre", ce, 1), ("frene", fr, 1), ("cypres", cy, 1)):
        w = np.nonzero(w)[0]; e = 6.2 if nom in ("olivier", "chene") else 5.0; cle = np.round(np.c_[px[w], py[w]] / e).astype(int); _, k = np.unique(cle, axis=0, return_index=True); w = w[k]; nb[nom] = len(w); semer(nom, np.c_[px[w], py[w], pz[w] - .15, h * g.uniform(.65, 1.30, len(w)), g.uniform(0, 6.28, len(w))])

    # houses of the villages, their lamps
    chaux, brique, cim, tuile, noir, bet = matiere("chaux", (.50, .47, .41)), matiere("brique", (.24, .115, .075)), matiere("ciment", (.24, .23, .21)), matiere("tuile", (.20, .085, .050)), matiere("noir", (.012, .012, .014), .3), matiere("beton", (.20, .195, .18)); Lu = []; vit = matiere("fenetre", (.02, .02, .02), emi=(1.0, .50, .17)); neon = matiere("neon", (.02, .02, .02), emi=(.22, 1.0, .50)); lampe = matiere("lampadaire", (.02, .02, .02), emi=(1.0, .56, .20)); V, Q, G_ = [], [], []; mats = [chaux, brique, cim, tuile, noir, bet, vit, neon, lampe, matiere("moellon", (.17, .155, .13))]

    def boite(M_, l, p_, h, m, z0=0.0, cx=0.0, cy=0.0):
        k = len(V); V.extend(M_ @ Vector((cx + sx * l / 2, cy + sy * p_ / 2, z0 + sz * h)) for sz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))); Q.extend([(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7)] + [(k + e, k + (e + 1) % 4, k + 4 + (e + 1) % 4, k + 4 + e) for e in range(4)]); G_.extend([m] * 6)
    for iv, v in enumerate(vill):
        for im, (hx, hy, hz, ha, u) in enumerate(v):
            l, p_, h = r.uniform(7, 12.5), r.uniform(5.2, 7.4), r.choice((3.0, 3.1, 3.3, 5.6, 5.9, 5.8, 8.2)) * r.uniform(.94, 1.06); M_ = Matrix.Translation((hx, hy, hz - 1.6)) @ Matrix.Rotation(ha, 4, "Z"); mm = r.choice((0, 0, 0, 1, 1, 2, 2)); boite(M_, l, p_, h + 1.6, mm); boite(M_, l + .25, p_ + .25, 5.6, 9, -4.0)
            if r.random() < .75:                                               # lean-to, yard wall
                a_ = r.choice((-1, 1)); boite(M_, r.uniform(3, 5), r.uniform(2.6, 4), 7.0, r.choice((0, 1, 2, 9)), -3.2, a_ * (l / 2 + 1.2), r.uniform(-1.5, 1.5)); boite(M_, r.uniform(6, 10), .45, 6.0, 9, -3.6, -a_ * r.uniform(1, 4), r.choice((-1, 1)) * (p_ / 2 + r.uniform(2.5, 4)))
            if r.random() < .62:                                               # tiled, two slopes
                k = len(V); fa = p_ * .27; e = .35; V.extend(M_ @ Vector(q) for q in ((-l / 2 - e, -p_ / 2 - e, h + 1.5), (l / 2 + e, -p_ / 2 - e, h + 1.5), (l / 2 + e, p_ / 2 + e, h + 1.5), (-l / 2 - e, p_ / 2 + e, h + 1.5), (-l / 2 - e, 0, h + 1.6 + fa), (l / 2 + e, 0, h + 1.6 + fa))); Q.extend([(k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 4, k + 5), (k + 1, k + 2, k + 5, k + 5), (k + 3, k, k + 4, k + 4)]); G_.extend([3, 3, mm, mm])
            else:                                                              # flat slab, posts waiting for a storey
                boite(M_, l + .5, p_ + .5, .22, 5, h + 1.6); [boite(M_, .28, .28, r.uniform(.5, 1.3), 5, h + 1.8, sx * (l / 2 - .3), sy * (p_ / 2 - .3)) for sx in (-1, 1) for sy in (-1, 1) if r.random() < .7]
            for et in range(max(1, int(h // 2.7))):
                for sx in range(int(l // 2.4)):
                    for face in (-1, 1):
                        if r.random() < .72:
                            cx = (sx + .5) / int(l // 2.4) * l - l / 2; allume = r.random() < .016; boite(M_, .95, .08, 1.15, 6 if allume else 4, 1.6 + et * 2.75 + .95, cx, face * p_ / 2)
                            if allume:
                                w = M_ @ Vector((cx, face * (p_ / 2 + .2), 1.6 + et * 2.75 + 1.5)); Lu.append((*w, 0, 1.0))
                for sx in (-1, 1):                                             # one or two in the gables
                    for cy_ in (-.24, .24):
                        if r.random() < .5:
                            boite(M_, .08, .8, 1.05, 4, 1.6 + et * 2.75 + .95, sx * l / 2, cy_ * p_)
        for k in range(max(1, len(v) // 26)):                                  # a few street lamps
            hx, hy, hz, ha, u = r.choice(v); w = (hx + 5, hy + 3, float(sol(hx + 5, hy + 3)) + 6.2); boite(Matrix.Translation(w), .5, .5, .35, 8); boite(Matrix.Translation((w[0], w[1], w[2] - 6.2)), .16, .16, 6.2, 2); Lu.append((*w, 1, 1.0))
        if iv in (1, 2):                                                       # the mosque: a square minaret, a green tube round its lantern
            hx, hy = v[0][0] + 9, v[0][1] + 4; hz = float(sol(hx, hy)); M_ = Matrix.Translation((hx, hy, hz - 1)); boite(M_, 3.0, 3.0, 17, 0); boite(M_, 3.7, 3.7, .5, 5, 16.6); boite(M_, 1.7, 1.7, 4.2, 0, 17); boite(M_, 1.9, 1.9, .28, 7, 19.4); boite(M_, .9, .9, 1.4, 5, 21.2); boite(M_, 12, 9, 5.5, 0, 0, 7.5, 0); Lu.append((hx, hy, hz + 18.6, 2, 1.0))
    me = bpy.data.meshes.new("villages"); me.from_pydata([tuple(q) for q in V], [], [tuple(dict.fromkeys(q)) for q in Q]); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", G_); sc.collection.objects.link(bpy.data.objects.new("villages", me)); np.save(os.path.join(D, "lampes.npy"), np.array(Lu)); print("arbres", nb, "maisons", len(mais), "lampes", len(Lu), round(time.time() - t0), "s", flush=True)

    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = 3.0, (1, 1, 1), math.radians(.55); o = bpy.data.objects.new("lune", l); o.rotation_euler = Vector(-VERS_LUNE).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .16
    cd = bpy.data.cameras.new("c"); cd.type = "PANO"; k = cd if hasattr(cd, "panorama_type") else cd.cycles; k.panorama_type = "EQUIRECTANGULAR"; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co; co.location = OEIL; co.rotation_euler = (math.pi / 2, 0, math.pi); cd.clip_start, cd.clip_end = 1, 20000
    n_, tot = (int(q) for q in (tranche or "0/1").split("/")); a0, a1 = -180 + 360 * n_ / tot, -180 + 360 * (n_ + 1) / tot; k.longitude_min, k.longitude_max, k.latitude_min, k.latitude_max = math.radians(a0), math.radians(a1), math.radians(BAS), math.radians(HAUT)
    f = 2 if moitie else 1; sc.render.engine = "CYCLES"; sc.render.resolution_x, sc.render.resolution_y = W // f // tot, H // f; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.image_settings.color_mode = "RGBA"; sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("FILS", 4)); sx = "_m" if moitie else ""
    sc.render.filepath = os.path.join(D, "couleur%s_%d.exr" % (sx, n_)); bpy.ops.render.render(write_still=True); print("couleur", round(time.time() - t0), "s", flush=True)
    for m in bpy.data.materials:                                               # second picture: how far everything is, in km
        t = m.node_tree; o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); e, c_, d_ = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeCameraData"), t.nodes.new("ShaderNodeMath"); d_.operation = "MULTIPLY"; d_.inputs[1].default_value = .001; t.links.new(c_.outputs["View Distance"], d_.inputs[0]); t.links.new(d_.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
    l.energy = 0; w.node_tree.nodes["Background"].inputs[1].default_value = 0; sc.cycles.samples = 6; sc.cycles.max_bounces = 0; sc.render.filepath = os.path.join(D, "distance%s_%d.exr" % (sx, n_)); bpy.ops.render.render(write_still=True); print("fini", round(time.time() - t0), "s", flush=True)


# ------------------------------------------------------------------ sky and mist
@njit(cache=True, fastmath=True)
def _h(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0


@njit(cache=True, fastmath=True)
def _br(x, y, z):
    """Value noise, 0..1."""
    i, j, k = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - i, y - j, z - k; u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w); i, j, k = int(i), int(j), int(k)
    a = (_h(i, j, k) * (1 - u) + _h(i + 1, j, k) * u) * (1 - v) + (_h(i, j + 1, k) * (1 - u) + _h(i + 1, j + 1, k) * u) * v; b = (_h(i, j, k + 1) * (1 - u) + _h(i + 1, j, k + 1) * u) * (1 - v) + (_h(i, j + 1, k + 1) * (1 - u) + _h(i + 1, j + 1, k + 1) * u) * v; return a * (1 - w) + b * w


BA, HA = 1500.0, 1150.0                                            # base and thickness of the clouds


@njit(cache=True, fastmath=True)
def _dens(x, y, z, fin):
    h = (z - BA) / HA
    if h <= 0 or h >= 1:
        return 0.0
    e = 1 / 2600.0; b = .60 * _br(x * e + 7.3, y * e + 1.9, z * e) + .27 * _br(x * e * 2.3, y * e * 2.3 + 11, z * e * 2.6) + .13 * _br(x * e * 5.1 + 3, y * e * 5.1, z * e * 5.6); f = min(1.0, h * 7) * (1 - h) ** .55; couv = .50 + .20 * (_br(x / 9000.0 + 31, y / 9000.0 + 4, .5) - .5) * 2; d = b * f ** .35 - (1 - couv)
    if d <= 0:
        return 0.0
    if fin:
        e = 1 / 310.0; b = .5 * abs(2 * _br(x * e, y * e, z * e) - 1) + .3 * abs(2 * _br(x * e * 2.2, y * e * 2.2 + 5, z * e * 2.2) - 1) + .2 * abs(2 * _br(x * e * 4.7, y * e * 4.7, z * e * 4.7 + 9) - 1); d -= .19 * (1 - b) * math.exp(-d * 4)
    return max(0.0, d) * 3.2


@njit(cache=True, fastmath=True)
def _hg(c, g):
    return (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * c) ** 1.5)


@njit(parallel=True, cache=True, fastmath=True)
def _nuages(D_, L, pas, larg):
    """Marches through the cloud deck. D_: directions. Returns light, transmittance, mean distance."""
    n, m = D_.shape[0], D_.shape[1]; out = np.zeros((n, m, 3), np.float32); RT = 6.371e6
    for i in prange(n):
        for j in range(m):
            dx, dy, dz = D_[i, j, 0], D_[i, j, 1], D_[i, j, 2]
            if dz < .004:
                out[i, j, 1] = 1; continue
            q = RT * dz; t0 = -q + math.sqrt(q * q + 2 * RT * BA); t1 = -q + math.sqrt(q * q + 2 * RT * (BA + HA)); t1 = min(t1, t0 + 9000); st = (t1 - t0) / pas; T = 1.0; S_ = 0.0; dm = 0.0; wm = 1e-6; c = dx * L[0] + dy * L[1] + dz * L[2]; ph = .55 * _hg(c, .78) + .45 * _hg(c, .12) + .04; dec = _h(i, j, 5)
            for k in range(pas):
                t = t0 + (k + dec) * st; x, y = OEIL[0] + dx * t, OEIL[1] + dy * t; z = dz * t + t * t * (1 - dz * dz) / (2 * RT); d = _dens(x, y, z, t < 26000)
                if d > 0:
                    o = 0.0
                    for l_ in range(larg):
                        s = 45.0 * 1.9 ** l_; o += _dens(x + L[0] * s, y + L[1] * s, z + L[2] * s, l_ < 2) * s * .9
                    lum = math.exp(-o * .0085) + .30 * math.exp(-o * .0017); tau = d * st * .0085; a = 1 - math.exp(-tau); h = (z - BA) / HA; S_ += T * a * (ph * lum * 9.0 + .055 * (.45 + .55 * h)); dm += T * a * t; wm += T * a; T *= 1 - a
                    if T < .01:
                        T = 0; break
            out[i, j, 0], out[i, j, 1], out[i, j, 2] = S_, T, dm / wm
    return out


BLEU, HORIZON = np.array((.0052, .0098, .0215)), np.array((.020, .034, .058))      # zenith and foot of the sky


def _fond_ciel(d):
    """Air lit by the moon, without clouds."""
    c = np.clip(d @ VERS_LUNE, -1, 1); e = np.clip(d[..., 2], 0, 1); a = np.exp(-e * 4.2)[..., None]; hg = lambda g: (1 - g * g) / (1 + g * g - 2 * g * c) ** 1.5; return BLEU * (1 - a) + HORIZON * a + np.array((.75, .88, 1.0)) * (.0024 * hg(.76) + .00016 * hg(.965))[..., None]


CIEL_BAS, CIEL_W, CIEL_H = -12.0, 8192, 2048


def ciel(f=1):
    """Dome: air, stars, clouds. The disc of the moon is a piece of its own."""
    t0 = time.time(); w, h = CIEL_W // f, CIEL_H // f; lo = -np.pi + (np.arange(w) + .5) / w * 2 * np.pi; la = np.radians(90 - (np.arange(h) + .5) / h * (90 - CIEL_BAS)); d = np.stack([-np.sin(lo)[None] * np.cos(la)[:, None], -np.cos(lo)[None] * np.cos(la)[:, None], np.broadcast_to(np.sin(la)[:, None], (h, w))], -1); C = _fond_ciel(d)
    r = np.random.default_rng(3); n = 5200; u = r.normal(0, 1, (n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; mag = r.power(.34, n) * 0 + 10 ** (-r.exponential(.55, n)[::1]); mag = np.sort(r.pareto(1.35, n) + .25)[::-1] * .012; et = np.zeros((h, w, 3)); te = np.array([(1, .82, .62), (1, .95, .88), (.80, .88, 1), (.70, .80, 1)])[r.integers(0, 4, n)]
    for k in range(n):                                                         # stars, a pixel or two across
        if u[k, 2] < .03:
            continue
        x, y = (np.arctan2(-u[k, 0], -u[k, 1]) + np.pi) / (2 * np.pi) * w, (90 - np.degrees(np.arcsin(u[k, 2]))) / (90 - CIEL_BAS) * h; i, j = int(y), int(x); g = min(mag[k], .55) * rampe(u[k, 2] / .35)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if 0 <= i + a < h:
                    et[i + a, (j + b) % w] += te[k] * g * math.exp(-((i + a + .5 - y) ** 2 + (j + b + .5 - x) ** 2) / .55)
    C = C + et * (1 - .8 * np.exp(-np.degrees(np.arccos(np.clip(d @ VERS_LUNE, -1, 1))) / 14))[..., None]; print("etoiles", round(time.time() - t0), "s", flush=True)
    N_ = _nuages(d.astype(np.float32), VERS_LUNE.astype(np.float64), 40 if f == 1 else 28, 5); N_ = np.stack([gaussian_filter(N_[..., k], .55, mode=("nearest", "wrap")) for k in range(3)], -1); print("nuages", round(time.time() - t0), "s", flush=True); lum, T, di = N_[..., 0:1], N_[..., 1:2], N_[..., 2:3]; air = np.exp(-di / 24000); base = _fond_ciel(d); nu = lum * np.array((.60, .76, 1.0)) * .20 * air + base * (1 - air) * (1 - T); C = C * T + nu
    np.save(os.path.join(D, "ciel%s.npy" % ("" if f == 1 else "_%d" % f)), C.astype(F)); print("ciel", C.max(), round(time.time() - t0), "s")


OX, OY, OP, ON = -6000.0, -6500.0, 25.0, 480                       # shadow of the hills on the mist: corner, cell, size


def _ombres():
    """Height under which the moon is hidden by the relief, for every place of the valley."""
    x, y = np.meshgrid(OX + np.arange(ON) * OP, OY + np.arange(ON) * OP, indexing="ij"); s = np.full(x.shape, -999.0); lh = math.hypot(*VERS_LUNE[:2])
    for d in np.geomspace(40, 2600, 56):
        s = np.maximum(s, sol(x + VERS_LUNE[0] / lh * d, y + VERS_LUNE[1] / lh * d) - d * VERS_LUNE[2] / lh)
    return s.astype(np.float64)


@njit(parallel=True, cache=True, fastmath=True)
def _brume(D_, dist, L, OM):
    """Sea of mist lying in the valley, its back swollen like clouds, with the shadow of the hills on it: what is left of the light, and what the mist sends back."""
    n, m = dist.shape; out = np.zeros((n, m, 2), np.float32); pas = 130
    for i in prange(n):
        for j in range(m):
            dx, dy, dz = D_[i, j, 0], D_[i, j, 1], D_[i, j, 2]; fin = dist[i, j]; c = dx * L[0] + dy * L[1] + dz * L[2]; ph = .5 * _hg(c, .6) + .5 * _hg(c, .05); T, S_ = 1.0, 0.0; dec = _h(i, j, 9); prec = 0.0
            for k in range(pas):
                t = 40 + (fin - 40) * ((k + dec) / pas) ** 1.5
                if t <= prec:
                    continue
                st = t - prec; prec = t; x, y, z = OEIL[0] + dx * t, OEIL[1] + dy * t, OEIL[2] + dz * t; rho = .00095 * math.exp(-max(0.0, z + 225) / 90.0) + .000018; ec = 1.0
                if z < 60:
                    e = 1 / 900.0; o = .60 * _br(x * e + 3, y * e + 8, 0.0) + .40 * _br(x * e * 2.6, y * e * 2.6, 3.0); q1 = _br(x / 230.0, y / 230.0, 1.5); q2 = _br(x / 92.0 + 3, y / 92.0, z / 70.0); q3 = _br(x / 36.0, y / 36.0 + 7, z / 30.0); bo = .55 * (1 - abs(2 * q1 - 1)) + .30 * (1 - abs(2 * q2 - 1)) + .15 * (1 - abs(2 * q3 - 1)); haut = -205.0 + 230 * (o - .5) + 92 * (bo - .55); q = (haut - z) / 13.0; dn = max(0.0, min(1.0, .5 + .5 * q)); rho += .0105 * dn + .0016 * max(0.0, min(1.0, 1 - (z - haut) / 70.0)) * max(0.0, 2.4 * q2 * q1 * 2 - .7) * (1 - dn); ec = math.exp(-max(0.0, haut - z) * .021 / max(.15, L[2]) * .6)
                a = 1 - math.exp(-rho * st); u, v = (x - OX) / OP, (y - OY) / OP; lu = 1.0
                if 0 <= u < ON - 1 and 0 <= v < ON - 1:
                    a0, b0 = int(u), int(v); fu, fv = u - a0, v - b0; h = (OM[a0, b0] * (1 - fu) + OM[a0 + 1, b0] * fu) * (1 - fv) + (OM[a0, b0 + 1] * (1 - fu) + OM[a0 + 1, b0 + 1] * fu) * fv; lu = max(0.0, min(1.0, .5 + (z - h) / 50.0))
                S_ += T * a * (ph * (.12 + .88 * ec) * lu * 6.6 + .080 * (.45 + .55 * ec)); T *= 1 - a
            out[i, j, 0], out[i, j, 1] = S_, T
    return out


def _exr(chemin):
    import bpy
    i = bpy.data.images.load(chemin); w, h = i.size; a = np.empty(w * h * 4, F); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1].copy()


def _pose(lin, gain):
    """Linear light to an 8 bit picture, with a grain of noise against the steps in the dark."""
    c = np.clip(lin * gain, 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); return np.clip(c * 255 + np.random.default_rng(1).random(c.shape[:2])[..., None], 0, 255).astype(np.uint8)


GAIN = 3.0                                                         # the textures hold the light times this: divide in the material


def bande(f=1):
    """The rendered country under the mist, as linear light and cover."""
    sx = "" if f == 1 else "_m"; A = _exr(os.path.join(D, "couleur%s_0.exr" % sx)); Q = _exr(os.path.join(D, "distance%s_0.exr" % sx)); h, w = A.shape[:2]; al = np.clip(A[..., 3:], 0, 1); c = A[..., :3]; dist = np.where(al[..., 0] > .02, Q[..., 0] / np.maximum(Q[..., 3], .02) * 1000, 9000).astype(np.float64); lo = -np.pi + (np.arange(w) + .5) / w * 2 * np.pi; la = np.radians(HAUT - (np.arange(h) + .5) / h * (HAUT - BAS)); d = np.stack([-np.sin(lo)[None] * np.cos(la)[:, None], -np.cos(lo)[None] * np.cos(la)[:, None], np.broadcast_to(np.sin(la)[:, None], (h, w))], -1)
    g = c @ np.array((.25, .60, .15)); chaud = np.clip((c[..., 0] - c[..., 2]) - .30, 0, 1)[..., None]; vert = np.clip(c[..., 1] - c[..., 0] - .25, 0, 1)[..., None]; nuit = (c * .62 + g[..., None] * .38) * np.array((.60, .76, 1.0)) * .42; lin = np.where((chaud > 0) | (vert > 0), c * .9, nuit)
    Bm = _brume(d.astype(np.float32), dist, VERS_LUNE.astype(np.float64), _ombres()); Bm = np.stack([gaussian_filter(Bm[..., k], 1.0 / f, mode=("nearest", "wrap")) for k in (0, 1)], -1); S_, T = Bm[..., :1], Bm[..., 1:]; hz = np.exp(-dist / 24000)[..., None]; loin = _fond_ciel(np.stack([d[..., 0], d[..., 1], np.maximum(d[..., 2], .02)], -1)); lin = lin * T * hz + S_ * np.array((.62, .78, 1.0)) * .115 + loin * (1 - hz) * T * .8
    ec = np.zeros((h, w, 3)); Lu = np.load(os.path.join(D, "lampes.npy")); teinte = np.array([(1.0, .52, .18), (1.0, .60, .24), (.25, 1.0, .55)]); px = w / 360
    for x, y, z, k, _ in Lu:                                                   # halo of the lamps
        if not visible(x, y, z - sol(x, y))[0]:
            continue
        v = np.array((x, y, z)) - OEIL; q = np.linalg.norm(v); a = np.degrees(np.arctan2(-v[0], -v[1])) + 180; e = np.degrees(np.arcsin(v[2] / q)); cx, cy = a * px, (HAUT - e) * px; k = int(k); I = (.24, .85, .8)[k] * (700 / max(q, 350)) ** 1.1
        for s_, p_ in ((.055, .85), (.30, .10), (1.3, .012)):
            s_ = max(s_ * px, .7); R = int(s_ * 3.2) + 1; x0, y0 = int(cx) - R, int(cy) - R; X, Y = np.meshgrid(np.arange(x0, x0 + 2 * R + 1), np.arange(y0, y0 + 2 * R + 1)); G = np.exp(-((X + .5 - cx) ** 2 + (Y + .5 - cy) ** 2) / (2 * s_ * s_)) * p_ * I; ok = (Y >= 0) & (Y < h); np.add.at(ec, (Y[ok], X[ok] % w), G[ok][:, None] * teinte[k])
    voile = np.stack([gaussian_filter(ec[..., k], .22 * px, mode=("nearest", "wrap")) for k in range(3)], -1); lin = lin + (ec * T ** 1.5 + voile * (1 - T) * .8) * al * .55; return lin, al


def compose(f=1):
    """Writes the two textures, and a view of both together to judge them by."""
    from PIL import Image
    lin, al = bande(f); q = os.path.join(D, "ciel%s.npy" % ("" if f == 1 else "_%d" % f)); fini = os.path.exists(q); C = np.load(q if fini else os.path.join(D, "ciel_8.npy")); h, w = lin.shape[:2]; tx = os.path.join(ICI, "game", "assets", "textures"); B = _pose(lin, GAIN); a = (al[..., 0] * 255).round().astype(np.uint8)
    if f == 1:
        Image.fromarray(np.dstack([B, a]), "RGBA").save(os.path.join(tx, "fond_montagnes_albedo.webp"), quality=92, method=5)
        if fini:
            Image.fromarray(_pose(C, GAIN)).save(os.path.join(tx, "ciel_nuit_albedo.webp"), quality=92, method=5)
    ch, cw = C.shape[:2]; y = (90 - (HAUT - (np.arange(h) + .5) / h * (HAUT - BAS))) / (90 - CIEL_BAS) * ch; X, Y = np.meshgrid((np.arange(w) + .5) / w * cw, y); ci = np.stack([map_coordinates(C[..., k], [np.clip(Y, 0, ch - 1), X], order=1, mode="nearest") for k in range(3)], -1); V = lin * al + ci * (1 - al); np.save(os.path.join(D, "vue.npy"), V.astype(F)); Image.fromarray(_pose(V, GAIN)).save(os.path.join(D, "vue.png")); print("ok", V.shape)


def lune():
    """Disc of the moon: seas, bright craters and their rays, one edge going into the shade."""
    from PIL import Image
    n = 512; y, x = np.mgrid[1:-1:n * 1j, 1:-1:n * 1j] * 1.10; q = np.hypot(x, y); z = np.sqrt(np.clip(1 - q * q, 0, 1)); r = np.random.default_rng(1969); b = gaussian_filter(r.random((n, n)), 1.2); g1, g2, g3 = (gaussian_filter(r.random((n, n)), k, mode="wrap") for k in (3, 9, 26)); g1, g2, g3 = ((k - k.mean()) / k.std() for k in (g1, g2, g3)); mer = np.zeros((n, n))
    for a, c, l, h, f in ((-.42, .42, .30, .26, 1), (-.62, .05, .30, .36, .9), (-.30, -.22, .22, .16, .75), (.18, .52, .20, .17, .95), (.34, .18, .23, .20, 1), (.56, .02, .17, .23, .85), (.42, -.24, .13, .13, .8), (.72, .30, .10, .14, .9), (-.10, .72, .34, .06, .6), (-.55, -.40, .13, .12, .7)):
        mer = np.maximum(mer, f * rampe((1.18 - np.hypot((x - a) / l, (y - c) / h) + .10 * g2 + .10 * g3) / .42))
    c_ = .86 - .40 * mer + .030 * g1 + .035 * g2
    for a, c, l, k in ((-.10, -.70, .045, 1), (-.33, .13, .034, .7), (-.62, .14, .022, .5), (.10, -.28, .02, .3), (-.68, .40, .018, .45)):      # Tycho, Copernicus, Kepler
        d = np.hypot(x - a, y - c); t = np.arctan2(y - c, x - a); ra = sum(np.cos(t * f + p) for f, p in ((7, 1), (11, 2.2), (17, .4), (5, 3))) / 4; c_ += k * (.30 * np.exp(-(d / l) ** 2) + .16 * np.clip(ra, 0, 1) * np.exp(-d / (.42 * k + .05)) * (d > l))
    for _ in range(420):
        a, c = r.uniform(-.95, .95, 2); l = .006 + .018 * r.random() ** 3; d = np.hypot((x - a), (y - c)) / l; w = d < 2.2; c_[w] += (.09 * np.exp(-((d - 1) / .35) ** 2) - .06 * np.exp(-(d / .7) ** 2))[w]
    ph = rampe((x * .985 + z * .30 + .22) / .34); lum = np.clip(c_, .25, 1.25) * (.80 + .20 * z) * (.02 + .98 * ph); C = lum[..., None] * np.array((1.0, .955, .86)); al = np.clip((1 - q) * n / 2.2 / 1.4 + .5, 0, 1); C8 = _pose(C * .92, 1.0); im = Image.fromarray(np.dstack([C8, (al * 255).astype(np.uint8)]), "RGBA"); im.save(os.path.join(ICI, "game", "assets", "textures", "lune_albedo.webp"), quality=95, method=5); print("ok lune")


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if not a.startswith("--")]; opt = {a[2:].split("=")[0]: a.split("=")[1] if "=" in a else True for a in sys.argv[1:] if a.startswith("--")}
    for k in noms:
        rendu("moitie" in opt, opt.get("tranche"), int(opt.get("spp", 20))) if k == "rendu" else globals()[k](int(opt["reduit"])) if "reduit" in opt else globals()[k]()
