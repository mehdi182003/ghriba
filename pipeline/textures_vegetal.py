"""Materials of the great trees and of the wild plants outside: bark, leaves, grass, ivy, litter. Same conventions as textures_maison.py.

`python pipeline/textures_vegetal.py [name ...]`
"""
from textures_facade import *
import textures_facade as _tf

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def etale(C, A_, seuil=.5):
    """Colour carried out past the cut edge, so that no dark or bright rim shows in the small mips."""
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(A_ < seuil, return_distances=False, return_indices=True); D = C[i[0], i[1]]; w = 24; return np.where((A_ > seuil)[..., None], C, np.stack([blur(D[..., k], w * .25) for k in range(3)], -1))


# ------------------------------------------------------------------ fig tree
def limbe_figue(m, seed, lobes, creux, dent=.006):
    """One fig leaf in a cell of m pixels. lobes: [(angle, length, half width)], blunt, widest near their end; creux: how deep the bays go. Returns signed distance to the edge (inside > 0), veins 0..1, stalk 0..1, x, y in cell units."""
    y, x = np.mgrid[0:m, 0:m].astype(np.float32); x = (x + .5) / m - .5; y = 1 - (y + .5) / m - .27; w = lambda k: blur(spectral(m, seed + k, 2.6, 2, 9), 8) * .0085; x, y = x + w(1), y + w(2); rng = np.random.default_rng(seed); d = np.full((m, m), -9.0, np.float32); ve = np.zeros((m, m), np.float32)
    an = np.arctan2(x, y); bord = dent * (np.sin(an * 46 + 3 * spectral(m, seed + 3, 2.4, 2, 8)) * .55 + np.sin(an * 23 + 1.3) * .45)
    for q, (a, l, la) in enumerate(lobes):
        a = a + rng.uniform(-.05, .05); s, c = math.sin(a), math.cos(a); t = (x * s + y * c) / l; o = x * c - y * s; o = o + .020 * np.sin(np.clip(t, 0, 1) * 3) * (1 if q % 2 else -1); pr = la * (creux + (1 - creux) * smooth(t, .20, .66)) * np.sqrt(np.clip(1 - np.clip((t - .62) / .38, 0, 1) ** 2.3, 0, 1)); e = np.where((t > -.02) & (t < 1), pr - np.abs(o), -np.hypot(o, np.maximum(t - 1, -t) * l)); k = .022
        h = np.clip(.5 + .5 * (e - d) / k, 0, 1); d = d * (1 - h) + e * h + k * h * (1 - h)
        g = lambda e_, r: np.clip(1 - (np.abs(e_) / r) ** 2, 0, 1); ve = np.maximum(ve, g(o, .0052 * np.clip(1.15 - t, .25, 1)) * (t > 0) * (t < .97))
        for j in range(1, 10):                                                 # side veins, bowed towards the tip
            tj = .06 + j * .092; b = np.abs(o) / l; f = t - tj - b * .80 + b * b * 1.1; ve = np.maximum(ve, g(f * l, .0024) * (b > 0) * (np.abs(o) < pr) * (t > tj - .02) * (t < 1) * .62)
    d = np.maximum(d, .085 - np.hypot(x, (y - .035) * 1.1)); d = d + bord; pet = np.clip(1 - (np.abs(x + .022 * np.sin(y * 10)) / (.0088 + .005 * smooth(-y, .18, .26))) ** 2, 0, 1) * (y < .02) * (y > -.262); return d, ve, pet, x, y


@mat(.60, "nouvelle matière : feuilles du grand figuier (découpées par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def feuilles_figue():
    """Four fig leaves: still green, turning yellow, brown at the rim, dead and curled. Blunt lobes, deep rounded bays, thick pale veins."""
    n = 2048; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32); R_ = np.full((n, n), .7, np.float32)
    F5 = lambda k: [(0, .66 * k, .135), (.92, .50 * k, .115), (-.92, .50 * k, .115), (1.92, .30 * k, .085), (-1.92, .30 * k, .085)]; F3 = lambda k: [(0, .64 * k, .165), (.98, .47 * k, .140), (-.98, .47 * k, .140), (1.95, .26 * k, .10), (-1.95, .26 * k, .10)]
    pal = [(rgb(74, 94, 40), rgb(104, 116, 48), rgb(150, 156, 98), .10), (rgb(146, 132, 54), rgb(104, 110, 48), rgb(186, 172, 104), .30), (rgb(124, 98, 50), rgb(88, 64, 38), rgb(150, 126, 82), .55), (rgb(82, 63, 46), rgb(58, 44, 33), rgb(108, 88, 66), .85)]
    for k, (cx, cy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        s = 16001 + k * 40; d, ve, pet, x, y = limbe_figue(m, s, (F5, F3, F5, F3)[k](1.0), (.42, .62, .36, .55)[k]); a, b, g_ = champ(m, s + 11, 2.2, 3), champ(m, s + 12, 1.6, 12), spectral(m, s + 13, .9, 60); base, autre, vn, sec = pal[k]; rim = np.exp(-np.clip(d, 0, 1) / .030); c = mix(np.broadcast_to(base, (m, m, 3)), autre, smooth(a * .7 + b * .3, .35, .70)) * (.92 + .16 * b + g_ * .05)[..., None]
        ent = np.exp(-np.abs(ve - 1) * 0) * 0 + blur(ve, 9); c = mix(c, vn * .82, np.clip(ent * .9, 0, .45)); br = smooth(rim * .75 + b * .42 + a * .18 - ent * .25, 1.02 - sec * .62, 1.22 - sec * .55); c = mix(c, mix(rgb(96, 62, 32), rgb(70, 46, 28), b), br * .90); ta = smooth(champ(m, s + 14, 1.2, 26), .80, .86); c = mix(c, rgb(54, 36, 22), ta * .75); c = mix(c, vn, np.clip(ve, 0, 1) * .80); c = c * (.82 + .18 * smooth(d, 0, .012))[..., None]
        tr = smooth(blur(champ(m, s + 15, 1.7, 8), 2), .86 - .07 * (k > 1), .87 - .07 * (k > 1)); al = np.maximum(smooth(d, -.0006, .0010) * (1 - tr), (pet > .05) * 1.0); c = np.where((pet > .05)[..., None] & (d < .012)[..., None], mix(rgb(128, 116, 66), rgb(104, 84, 52), a), c); X, Y = cx * m, cy * m; b_ = 6; al[:b_], al[-b_:], al[:, :b_], al[:, -b_:] = 0, 0, 0, 0
        C[Y:Y + m, X:X + m] = etale(c, al); A_[Y:Y + m, X:X + m] = al; H[Y:Y + m, X:X + m] = ve * .0016 + pet * .003 + b * .0009 - ent * .0009 + ta * .0002; R_[Y:Y + m, X:X + m] = (.52, .60, .70, .82)[k] + br * .12
    save("feuilles_figue", C, H, R_, size=.60, ao_k=.4, alpha=A_)


@mat(1.2, "nouvelle matière : écorce du grand figuier (V le long de la branche)", 2048)
def ecorce_vieux_figuier():
    """Bark like the hide of an elephant: silver grey, smooth, folded across where the limb bends, rows of lenticels, pale lichen in rounds, black tears of rain, a green shade."""
    n = 2048; u, v = grid(n); a, b, g_ = champ(n, 16201, 2.4, 2), champ(n, 16202, 1.8, 7), spectral(n, 16203, .9, 90); fi = spectral(n, 16204, 1.5, 10, 260, (.16, 1)); mu = champ(n, 16205, 2.3, 3, 20)
    o = v * 34 + spectral(n, 16206, 3.0, 2, 26) * 1.5; pl = np.abs((o % 1) - .5) * 2; ou = smooth(champ(n, 16207, 2.0, 5), .46, .74); ri = (1 - smooth(1 - pl, .0, .20)) * ou; o2 = v * 96 + spectral(n, 16208, 2.6, 3, 60) * 1.9; ri2 = (1 - smooth(1 - np.abs((o2 % 1) - .5) * 2, 0, .26)) * smooth(champ(n, 16209, 1.8, 8), .42, .70)
    c = mix(rgb(140, 134, 121), rgb(100, 95, 84), a * .7 + b * .3) * (1 + fi * .055 + g_ * .045)[..., None]; c = mix(c, rgb(150, 144, 130), smooth(mu, .55, .85) * .5); c = mix(c, rgb(62, 55, 46), ri * .85 + ri2 * .45)
    d, i = voronoi(n, 5200, 16210, 1, (.55, 1)); r = np.random.default_rng(16211).random((5200, 2)).astype(np.float32)[i]; le = (r[..., 0] > .45) * (1 - smooth(d[..., 0], .0012 + .0012 * r[..., 1], .0026 + .0020 * r[..., 1])); c = mix(c, rgb(156, 142, 116), le * .55)
    d, i = voronoi(n, 130, 16212, 1, wobble=.007); r = np.random.default_rng(16213).random((130, 3)).astype(np.float32)[i]; R_ = .010 + .030 * r[..., 1]; ro = (r[..., 0] > .52) * (1 - smooth(d[..., 0], R_ * .82, R_)); an = np.exp(-((d[..., 0] - R_ * .86) / .0022) ** 2) * (r[..., 0] > .52); co = np.stack([rgb(178, 180, 166), rgb(160, 166, 146), rgb(166, 148, 96)])[(r[..., 2] * 2.12).astype(int)]; c = mix(c, co * (.90 + .2 * b)[..., None], ro * .55 * (.5 + .5 * smooth(champ(n, 16214, 1.2, 40), .3, .6))); c = mix(c, rgb(190, 190, 176), an * .30)
    f = cracks(n, 40, 16215, .0028, .02, .45); c = mix(c, rgb(58, 50, 42), f * .85); cou = smooth(champ(n, 16216, 2.0, 2, 16, (1, .10)), .60, .92); c = mix(c, rgb(66, 62, 54), cou * .50); al = smooth(champ(n, 16217, 1.9, 4) * .8 + b * .2, .58, .84); c = mix(c, rgb(92, 102, 62), al * .50)
    save("ecorce_vieux_figuier", c, mu * .0050 - ri * .0052 - ri2 * .0020 + le * .0009 + ro * .0006 + an * .0004 - f * .0035 + fi * .0005 + g_ * .00015, .74 + ro * .14 + a * .06 - cou * .10, size=1.2, ao_k=.9)


if __name__ == "__main__":
    N_ = sys.argv[1:] or NOMS
    for k in N_:
        globals()[k](); print("ok", k, flush=True)
