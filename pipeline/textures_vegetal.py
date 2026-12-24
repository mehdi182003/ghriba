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


# ------------------------------------------------------------------ wild plants
class Herbier:
    """Draws plants on a cell, colour and relief, four times too large then reduced. x, y in 0..1, y up, the foot at the bottom."""
    def __init__(s, m, graine, ss=3):
        s.M = m * ss; s.m = m; s.im = Image.new("RGBA", (s.M, s.M), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.hz = Image.new("L", (s.M, s.M), 0); s.dh = ImageDraw.Draw(s.hz); s.r = random.Random(graine)

    def p(s, x, y):
        return (x * s.M, (1 - y) * s.M)

    def ruban(s, P, w0, w1, col, z=120, nerf=True):
        """Blade or stem through P, w0 to w1 wide, darker on one side."""
        n = len(P); G, D_ = [], []
        for i, (x, y) in enumerate(P):
            a = math.atan2(P[min(i + 1, n - 1)][0] - P[max(i - 1, 0)][0], P[min(i + 1, n - 1)][1] - P[max(i - 1, 0)][1]); w = (w0 + (w1 - w0) * (i / (n - 1)) ** 1.6) / 2; G.append((x - math.cos(a) * w, y + math.sin(a) * w)); D_.append((x + math.cos(a) * w, y - math.sin(a) * w))
        s.d.polygon([s.p(*q) for q in G + D_[::-1]], fill=(*col, 255)); s.dh.polygon([s.p(*q) for q in G + D_[::-1]], fill=z)
        if nerf:
            s.d.polygon([s.p(*q) for q in [*P] + D_[::-1]], fill=(*[int(c * .80) for c in col], 255)); s.dh.line([s.p(*q) for q in P], fill=max(0, z - 40), width=max(1, int(w0 * .2 * s.M)))

    def courbe(s, x, y, a, L, tombe, n=9, bruit=.05):
        P = [(x, y)]
        for i in range(n):
            a += tombe / n + s.r.gauss(0, bruit); x += math.sin(a) * L / n; y += math.cos(a) * L / n; P.append((x, y))
        return P

    def feuille(s, x, y, a, L, l, col, forme=lambda t: math.sin(math.pi * t ** .75) ** .8, dents=0, z=150, veines=5, plie=0):
        """Leaf at x, y pointing to a, L long, l wide at most."""
        n = 26; ca, sa = math.cos(a), math.sin(a); G, D_ = [], []
        for i in range(n + 1):
            t = i / n; w = l * forme(t) * (1 + (.14 * ((i % 2) * 2 - 1) if dents and 0 < i < n else 0)); b = plie * t * t * L; ax, ay = x + sa * t * L + ca * b, y + ca * t * L - sa * b; G.append((ax - ca * w, ay + sa * w)); D_.append((ax + ca * w, ay - sa * w))
        s.d.polygon([s.p(*q) for q in G + D_[::-1]], fill=(*col, 255)); s.dh.polygon([s.p(*q) for q in G + D_[::-1]], fill=z); mi = [((g[0] + d[0]) / 2, (g[1] + d[1]) / 2) for g, d in zip(G, D_)]; som = tuple(int(c * .80) for c in col); cl = tuple(min(255, int(c * 1.30 + 14)) for c in col); s.d.polygon([s.p(*q) for q in mi + D_[::-1]], fill=(*som, 255)); e = max(1, int(l * .10 * s.M)); s.d.line([s.p(*q) for q in mi], fill=(*cl, 255), width=e); s.dh.line([s.p(*q) for q in mi], fill=min(255, z + 60), width=e)
        for k in range(1, veines + 1):
            i = int(k / (veines + 1) * n * .85) + 1; j = min(n, i + 3); [(s.d.line([s.p(*mi[i]), s.p(mi[j][0] * .2 + B[j][0] * .8, mi[j][1] * .2 + B[j][1] * .8)], fill=(*cl, 255), width=max(1, e // 2)), s.dh.line([s.p(*mi[i]), s.p(mi[j][0] * .2 + B[j][0] * .8, mi[j][1] * .2 + B[j][1] * .8)], fill=min(255, z + 35), width=max(1, e // 2))) for B in (G, D_)]

    def rend(s):
        a = np.asarray(s.im.resize((s.m, s.m), Image.LANCZOS), np.float32) / 255; h = np.asarray(s.hz.resize((s.m, s.m), Image.LANCZOS), np.float32) / 255; al = a[..., 3]; bord = 5; al = al.copy(); al[:2] = 0; al[:, :bord] = 0; al[:, -bord:] = 0; c = np.asarray(s.im.convert("RGB").resize((s.m, s.m), Image.NEAREST), np.float32) / 255; return c, al, h


def _teinte(r, *C, e=.14):
    a, b = r.choice(C), r.choice(C); t = r.random(); k = 1 + r.uniform(-e, e); return tuple(int(max(0, min(255, (x * (1 - t) + y * t) * k))) for x, y in zip(a, b))


def planche(nom, cellules, rough, size, seed, ao=.5):
    """Assembles four cells into a sheet: grain, spots, soiled feet."""
    n = 2048; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32)
    for k, f in enumerate(cellules):
        q = Herbier(m, seed + k); f(q); c, al, h = q.rend(); b, g_ = champ(m, seed + 20 + k, 1.6, 12), spectral(m, seed + 30 + k, .9, 60); c = np.power(np.clip(c, 0, 1), 1.0); c = c * (.80 + .30 * b + g_ * .05)[..., None]; ta = smooth(champ(m, seed + 40 + k, 1.2, 30), .80, .88)[..., None]; c = c * (1 - ta * .45); y = (np.arange(m) / m)[:, None, None]; c = c * (1 - .35 * smooth(y, .80, 1.0)); X, Y = (k % 2) * m, (k // 2) * m; C[Y:Y + m, X:X + m] = etale(c, al); A_[Y:Y + m, X:X + m] = al; H[Y:Y + m, X:X + m] = h * .0030 + b * .0004
    save(nom, C, H, rough, size=size, ao_k=ao, alpha=A_)


@mat(.80, "nouvelle matière : plantes sauvages (touffe d'herbe, orties, ronce, fenouil sec ; découpées par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def plantes_sauvages():
    V1, V2, V3, S1, S2 = (72, 88, 40), (96, 106, 50), (54, 70, 34), (150, 128, 78), (118, 98, 60)
    def touffe(q):
        r = q.r
        for i in range(150):
            x = .5 + r.gauss(0, .10); a = (x - .5) * 2.6 + r.gauss(0, .22); L = r.uniform(.30, .92) * (1 - abs(x - .5) * 1.2); sec = r.random() < .42; q.ruban(q.courbe(x, -.01, a, L, (1 if a > 0 else -1) * r.uniform(.2, 1.5), 12), r.uniform(.006, .012), .0012, _teinte(r, S1, S2) if sec else _teinte(r, V1, V2, V3), 60 + int(i * .9))
        for i in range(7):                                                     # ears
            x = .5 + r.gauss(0, .06); P = q.courbe(x, 0, (x - .5) * 1.5, r.uniform(.70, .90), r.uniform(-.4, .4), 14, .02); q.ruban(P, .004, .003, _teinte(r, S1), 200, False)
            for k in range(8, 15):
                for sg in (-1, 1):
                    q.feuille(*P[k], sg * .5 + math.atan2(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]), .035, .005, _teinte(r, S1), veines=0, z=215)
    def ortie(q):
        """Nettles in November: many thin stems, small hanging leaves in pairs, every other pair seen end on, tassels gone to seed, the lower leaves yellow or fallen."""
        r = q.r; T_ = [(min(.72, max(.28, .5 + r.gauss(0, .100))), r.uniform(.42, .97)) for _ in range(13)]
        for s_, (x0, L) in enumerate(sorted(T_, key=lambda t: -t[1])):
            a0 = (x0 - .5) * .95 + r.gauss(0, .07); P = q.courbe(x0, -.01, a0, L, r.uniform(-.30, .30), 22, .025); q.ruban(P, .0065, .0028, _teinte(r, (96, 88, 50), (86, 60, 44), V3), 70 + s_ * 9)
            for k in range(4, 23, 2):
                t = k / 22; a = math.atan2(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); l = (.040 + .070 * math.sin(math.pi * min(1, t * .80 + .14))) * (.75 + .3 * L); bas = t < .42; z = 80 + s_ * 9 + k
                if bas and r.random() < .55:
                    continue
                for sg in (-1, 1):
                    if r.random() < .12:
                        continue
                    face = (k // 2) % 2; col = _teinte(r, S2, (132, 118, 56), (112, 104, 48)) if r.random() < (.45 if bas else .07) else _teinte(r, V1, V3, (64, 82, 44), (80, 96, 48)); an = a + sg * (r.uniform(1.25, 1.95) if face else r.uniform(2.1, 2.7)); pt = q.courbe(*P[k], a + sg * 1.0, l * .22, sg * .4, 3, 0); q.ruban(pt, .0028, .0022, _teinte(r, V3, S2), z, False)
                    q.feuille(*pt[-1], an, l * (r.uniform(.85, 1.1) if face else .62), l * (.27 if face else .20), col, lambda t: min(1, t * 6) ** .6 * (1 - t) ** .85 * 1.3, True, z, 4, sg * .35)
                    if t > .55 and r.random() < .6:
                        g = q.courbe(*P[k], a + sg * 1.7, r.uniform(.03, .06), sg * 1.1, 7, .03); q.ruban(g, .0040, .0018, _teinte(r, (112, 104, 62), (92, 80, 50)), z + 2, False)
    def ronce(q):
        r = q.r
        for x0, a0, L, to in ((.12, .30, 1.05, 1.3), (.30, .05, .95, .9), (.75, -.35, .98, -1.0), (.55, .20, .72, 1.6)):
            P = q.courbe(x0, 0, a0, L, to, 22, .03); q.ruban(P, .012, .005, _teinte(r, (104, 58, 48), (92, 74, 50)), 120)
            for k in range(1, 22):                                             # thorns, then leaves in threes
                a = math.atan2(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); q.feuille(*P[k], a + r.choice((-1.2, 1.2)), .020, .0035, (120, 74, 56), veines=0, z=150)
                if k % 2 == 0 and k > 2:
                    sg = 1 if k % 4 else -1; T = q.courbe(*P[k], a + sg * 1.1, .055, sg * .3, 4); q.ruban(T, .005, .004, (110, 76, 52), 150, False); b = a + sg * 1.0; col = _teinte(r, V1, V3, (60, 74, 40)) if r.random() < .68 else _teinte(r, (112, 66, 46), (132, 104, 56))
                    for e, l in ((-1.05, .066), (1.05, .066), (0, .092)):
                        q.feuille(*T[-1], b + e + r.gauss(0, .08), l * r.uniform(.85, 1.1), l * .36, tuple(int(v * r.uniform(.9, 1.1)) for v in col), lambda t: math.sin(math.pi * min(1, t ** .8)) ** .75, True, 165 + k * 3, 5)
    def fenouil(q):
        r = q.r
        for i in range(60):
            x = .5 + r.gauss(0, .13); a = (x - .5) * 2.2 + r.gauss(0, .3); q.ruban(q.courbe(x, -.01, a, r.uniform(.12, .42), r.uniform(-1.2, 1.2), 9), .007, .0012, _teinte(r, S1, S2, (92, 78, 52)), 60 + i)
        for x0, a0, L in ((.42, -.12, .74), (.55, .06, .86), (.66, .22, .62), (.32, -.26, .55)):
            P = q.courbe(x0, 0, a0, L, r.uniform(-.2, .2), 14, .025); q.ruban(P, .012, .006, _teinte(r, (142, 118, 80), (110, 92, 64)), 140)
            for k, e in ((14, 1.0), (10, .6), (7, .5)):
                b0 = r.choice((-.7, .7)) if k < 14 else 0; T = q.courbe(*P[k], a0 + b0, .10 if k < 14 else .01, -b0 * .5, 5); q.ruban(T, .006, .004, (124, 104, 72), 150, False)
                for w in range(15):                                            # umbels gone to seed
                    b = a0 + (w - 7) / 7 * 1.05; R_ = q.courbe(*T[-1], b, .115 * e, -(w - 7) * .05, 6, .02); q.ruban(R_, .003, .002, (136, 114, 78), 170, False)
                    for z in range(6):
                        c = b + (z - 2.5) * .4; g = q.courbe(*R_[-1], c, .020 * e, 0, 2, 0); q.ruban(g, .002, .002, (124, 102, 68), 190, False); q.d.ellipse([*q.p(g[-1][0] - .0036, g[-1][1] + .0036), *q.p(g[-1][0] + .0036, g[-1][1] - .0036)], fill=(*_teinte(r, (96, 76, 48), (74, 58, 40)), 255)); q.dh.ellipse([*q.p(g[-1][0] - .0036, g[-1][1] + .0036), *q.p(g[-1][0] + .0036, g[-1][1] - .0036)], fill=230)
    planche("plantes_sauvages", (touffe, ortie, ronce, fenouil), .82, .80, 16301)


@mat(.50, "nouvelle matière : lierre (rameaux découpés par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def lierre():
    """Ivy: runs that cling to the wall, large lobed leaves with pale veins, some of last year's gone red."""
    V1, V2 = (44, 60, 34), (62, 76, 40)
    def feuille_lierre(q, x, y, a, l, col, z):
        r = q.r; ca, sa = math.cos(a), math.sin(a); g = lambda u, v: (x + sa * v * l + ca * u * l, y + ca * v * l - sa * u * l); D_ = [(0, 0), (.16, -.12), (.42, -.14), (.52, .06), (.36, .22), (.56, .42), (.62, .60), (.40, .56), (.20, .58), (.10, .82), (0, 1.0)]; P = [g(*p) for p in D_] + [g(-u, v) for u, v in D_[::-1]]; P = [((P[i][0] * 2 + P[(i + 1) % len(P)][0]) / 3, (P[i][1] * 2 + P[(i + 1) % len(P)][1]) / 3) if k == 0 else ((P[i][0] + 2 * P[(i + 1) % len(P)][0]) / 3, (P[i][1] + 2 * P[(i + 1) % len(P)][1]) / 3) for i in range(len(P)) for k in (0, 1)]; q.d.polygon([q.p(*p) for p in P], fill=(*col, 255)); q.dh.polygon([q.p(*p) for p in P], fill=z)
        dr = [q.p(*g(*p)) for p in D_]; q.d.polygon(dr, fill=(*[int(c * .84) for c in col], 255)); cl = tuple(min(255, int(c * 1.45 + 26)) for c in col)
        for u, v in ((0, .92), (.50, .50), (-.50, .50), (.42, -.04), (-.42, -.04)):
            q.d.line([q.p(*g(0, .04)), q.p(*g(u, v))], fill=(*cl, 255), width=max(1, int(l * .028 * q.M))); q.dh.line([q.p(*g(0, .04)), q.p(*g(u, v))], fill=min(255, z + 45), width=max(1, int(l * .03 * q.M)))
            for t in (.4, .65):
                for sg in (-1, 1):
                    b = math.atan2(u, v) + sg * .7; q.d.line([q.p(*g(u * t, v * t + .04)), q.p(*g(u * t + math.sin(b) * .13, v * t + .04 + math.cos(b) * .13))], fill=(*cl, 255), width=max(1, int(l * .014 * q.M)))
    def rameau(dense, L0):
        def f(q):
            r = q.r; Z = []
            def court(x, y, a, L, niv):
                P = q.courbe(x, y, a, L, r.uniform(-.8, .8), int(L * 34) + 3, .12); q.ruban(P, .009 - .002 * niv, .004, _teinte(r, (92, 76, 58), (70, 58, 44)), 70, False)
                for k in range(1, len(P)):
                    if niv < 2 and r.random() < .20 * dense:
                        court(*P[k], a + r.choice((-1, 1)) * r.uniform(.5, 1.2), L * r.uniform(.35, .6), niv + 1)
                    if r.random() < .80 * dense + .1:
                        Z.append((*P[k], a + r.choice((-1, 1)) * r.uniform(.4, 1.7) + 0, r.uniform(.055, .115)))
            for k in range(3 if dense > .8 else 2):
                court(.5 + r.uniform(-.14, .14), 0, r.uniform(-.35, .35), L0 * r.uniform(.8, 1.05), 0)
            r.shuffle(Z)
            for i, (x, y, a, l) in enumerate(Z):
                if .125 < x < .875 and .03 < y < .88:
                    feuille_lierre(q, x, y, a, l, _teinte(r, V1, V2, (38, 54, 34)) if r.random() < .93 else _teinte(r, (92, 56, 42), (108, 90, 52)), 100 + int(130 * i / len(Z)))
        return f
    planche("lierre", (rameau(1.0, .92), rameau(.75, .95), rameau(1.0, .70), rameau(.55, .90)), .48, .50, 16401)


@mat(.40, "nouvelle matière : feuilles de vigne en novembre et grappe oubliée (découpées par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def feuilles_vigne():
    """Three vine leaves of November, five lobes, burnt at the edge; a bunch nobody picked."""
    from scipy.ndimage import gaussian_filter, distance_transform_edt
    n = 2048; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32); y, x = np.mgrid[0:m, 0:m].astype(np.float32); y = 1 - (y + .5) / m; x = (x + .5) / m
    for k in range(3):
        r = random.Random(16500 + k); cx, cy = .5, .34; dx, dy = x - cx, y - cy; a = np.arctan2(dx, dy); q = np.hypot(dx, dy); lobes = [(0, .54, .44), (.98, .46, .42), (-.98, .45, .42), (1.98, .36, .44), (-1.98, .35, .44)]; bord = np.zeros((m, m), np.float32) + .20
        for b, L, w in lobes:
            b += r.uniform(-.06, .06); L *= r.uniform(.94, 1.05); d = np.abs((a - b + PI) % (2 * PI) - PI); bord = np.maximum(bord, L * (1 - .42 * np.clip(d / (w * 1.35), 0, 1.6) ** 1.15))
        dent = np.abs(((a * 17 + 1.2 * np.sin(a * 5 + k)) % (2 * PI)) / PI - 1); bord = bord * (.875 + .15 * dent ** .8); bord *= 1 - .75 * np.exp(-((np.abs(a) - PI) / .22) ** 2); al = smooth(bord - q, 0, .004); ner = np.zeros((m, m), np.float32)
        for b, L, w in lobes:                                                  # veins
            ux, uy = math.sin(b), math.cos(b); t = dx * ux + dy * uy; e = np.abs(dx * uy - dy * ux); ner = np.maximum(ner, np.exp(-(e / (.0055 * (1.15 - np.clip(t / L, 0, 1)))) ** 2) * (t > 0) * (t < L))
            for j in range(1, 6):
                for sg in (-1, 1):
                    px, py = ux * L * j / 6.5, uy * L * j / 6.5; b2 = b + sg * .78; vx, vy = math.sin(b2), math.cos(b2); t2 = (dx - px) * vx + (dy - py) * vy; e2 = np.abs((dx - px) * vy - (dy - py) * vx); ner = np.maximum(ner, .65 * np.exp(-(e2 / .0026) ** 2) * (t2 > 0) * (t2 < L * .42 * (1 - j / 8)))
        f, g_, h_ = champ(m, 16510 + k, 1.5, 8), champ(m, 16520 + k, 1.2, 40), spectral(m, 16530 + k, .8, 80); be = np.clip((bord - q) / .16, 0, 1); T1, T2, T3 = ((rgb(150, 108, 44), rgb(112, 58, 34), rgb(88, 92, 44)), (rgb(118, 46, 34), rgb(82, 40, 30), rgb(140, 96, 44)), (rgb(120, 88, 56), rgb(86, 62, 42), rgb(140, 112, 72)))[k]; c = mix(mix(np.broadcast_to(T1, (m, m, 3)).astype(np.float32), np.broadcast_to(T2, (m, m, 3)).astype(np.float32), smooth(f + .35 * (1 - be), .45, .95)), np.broadcast_to(T3, (m, m, 3)).astype(np.float32), smooth(ner + .5 * np.exp(-(1 - gaussian_filter(ner, 9) / .5) ** 2 * 3) - .1, .2, 1) * .55); c = c * (.80 + .26 * g_ + .05 * h_)[..., None]; c = mix(c, np.broadcast_to(rgb(58, 40, 28), (m, m, 3)).astype(np.float32), smooth(1 - be + .5 * (g_ - .5), .72, 1.0) * .8); trou = smooth(blur(champ(m, 16540 + k, 2.4, 5), 3), .86, .875) * (1 - ner); al = al * (1 - trou); tg = np.exp(-((dx - .03 * np.sin((cy - y) * 9)) / .0085) ** 4) * (y < cy + .01) * (y > .02); c = mix(c, np.broadcast_to(rgb(116, 70, 48), (m, m, 3)).astype(np.float32), smooth(tg, .3, .7)); al = np.maximum(al, smooth(tg, .35, .65)); X, Y = (k % 2) * m, (k // 2) * m; C[Y:Y + m, X:X + m] = etale(c, al); A_[Y:Y + m, X:X + m] = al; H[Y:Y + m, X:X + m] = ner * .0011 + gaussian_filter(1 - ner, 7) * .0012 + g_ * .0003
    r = random.Random(16599); c = np.zeros((m, m, 3), np.float32); al = np.zeros((m, m), np.float32); h = np.zeros((m, m), np.float32); g_ = champ(m, 16551, 1.3, 50)
    ti = np.exp(-((x - .5 - .015 * np.sin(y * 14)) / .010) ** 4) * (y < .97); c[:] = rgb(104, 78, 54); al = smooth(ti * (y > .2), .3, .7); h = ti * .003; G = []                      # hangs down: the stalk is at the top, laid with the cell turned over
    for _ in range(210):
        t = r.random() ** .8; w = .15 * math.sin(PI * min(1, .18 + t * .80)) ** .8; G.append((r.random(), .5 + r.uniform(-w, w), .84 - .66 * t, r.uniform(.018, .030)))
    for z, gx, gy, R_ in sorted(G):
        d = np.hypot((x - gx) * (1 + .15 * math.sin(gx * 90)), (y - gy)) / R_; w = d < 1; e = np.sqrt(np.clip(1 - d * d, 0, 1)); pl = .5 + .5 * np.sin(np.arctan2(y - gy, x - gx) * 5 + gx * 60 + 3 * d); col = mix(rgb(58, 34, 44), rgb(96, 62, 48), np.float32(r.random())); c = np.where(w[..., None], col * (.42 + .75 * e * (.72 + .40 * pl) + .20 * g_)[..., None], c); al = np.where(w, 1, al); h = np.where(w, .004 * e + .0010 * pl + z * .003, h)
    C[m:, m:] = etale(c, al)[::-1]; A_[m:, m:] = al[::-1]; H[m:, m:] = h[::-1]; save("feuilles_vigne", C, H, .72, size=.40, ao_k=.4, alpha=smooth(A_, .3, .7))


@mat(8.8, "nouvelle matière : coulures de pluie, humidité, salpêtre, fissures (voile sur les façades ; à poser en Decal ou en matière translucide)", 2048, True)
def coulures_facade():
    """What thirty winters leave on a limewashed wall: soot-coloured runs under the roof, green damp and salt at the foot, thrown mud, cracks. One sheet of 8.8 x 4.4 m, continuous from side to side; the wall uses the lower part."""
    n = 2048; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; z = (1 - y) * 4.4 - .45; r = random.Random(16601); fx = champ(n, 16602, 1.2, 30, None, (1, .02)); fx2 = champ(n, 16603, 1.0, 120, None, (1, .015)); big = champ(n, 16604, 1.7, 4); a, b, f = champ(n, 16605, 1.5, 10), champ(n, 16606, 1.2, 60), spectral(n, 16607, .8, 200); lon = champ(n, 16608, 1.3, 14, None, (1, .01))
    pl = np.zeros((n, n), np.float32); xm = x * 8.8; w1 = .012 * np.sin(z * 5 + 6 * lon) + .006 * f
    for i in range(330):                                                       # runs: each starts under the slab, wanders and dies out
        u, w, L, q = r.uniform(0, 8.8), math.exp(r.gauss(-4.0, .75)), min(2.7, .25 + abs(r.gauss(0, .85))), r.uniform(.12, .62); i0, i1 = int((u - 4 * w - .05) / 8.8 * n), int((u + 4 * w + .05) / 8.8 * n) + 1; K = np.arange(i0, i1) % n; X_ = np.arange(i0, i1)[None] / n * 8.8; zz = z[:, K]; t = np.clip((2.99 - zz) / L, 0, 9); e = (X_ - u - w1[:, K] - .02 * np.sin(zz * 2 + i)) / (w * (1 - .45 * np.clip(t, 0, 1))); v = q * np.exp(-np.abs(e) ** 2.4) * np.clip(1 - t, 0, 1) ** .8 * (zz < 3.05); pl[:, K] = pl[:, K] + v * (1 - pl[:, K])
    pl *= .62 + .55 * b; som = smooth(z, 2.70, 3.0) * (.30 + .5 * a); eau = np.clip(pl + som * .40, 0, .85)
    ht = .22 + .75 * big + .16 * a + .05 * f; hum = smooth(ht - z, -.05, .30) * (.45 + .55 * a) * .62; sel = np.exp(-((z - ht) / .045) ** 2) * smooth(b, .35, .75) * .55; mousse = smooth(ht * .55 - z, -.05, .30) * smooth(a * .6 + b * .5, .50, .75) * .75; boue = np.zeros((n, n), np.float32); im = Image.new("L", (n * 2, n * 2), 0); d = ImageDraw.Draw(im)
    for _ in range(2600):                                                      # splashes of mud
        u, v = r.random(), -.42 + abs(r.gauss(0, .24)); q = r.uniform(.4, 1) * .0016 * math.exp(-max(0, v)) * r.choice((1, 1, 1, 2.2)); X, Y = u * 2 * n, (1 - (v + .45) / 4.4) * 2 * n; q *= 2 * n; [d.ellipse((X + e - q, Y - q * 1.2, X + e + q, Y + q * 1.3), fill=r.randint(120, 235)) for e in (-2 * n, 0, 2 * n)]
    boue = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; w_ = [champ(n, 16611 + k, 1.2, 60, 700) - .5 for k in (0, 1)]; yy, xx = np.mgrid[0:n, 0:n]; dx, dy = ((q * 26).astype(int) for q in w_); boue = boue[np.clip(yy + dy, 0, n - 1), (xx + dx) % n]      # no drop of mud is round
    gr = champ(n, 16613, .9, 90); go = np.maximum.reduce([np.roll(boue, k, 0) * (1 - k / 26) for k in range(0, 26, 2)]) * smooth(fx2, .52, .70); gr2 = champ(n, 16614, 1.4, 25); pied = smooth(-.16 + .30 * a + .16 * (gr - .5) - z, -.05, .16); trou_ = smooth(gr * .62 + gr2 * .38, .40, .56); boue = np.clip(np.maximum(boue * (.45 + .5 * gr), go * .5) + pied * (.16 + .50 * trou_), 0, .72); im = Image.new("L", (n * 2, n * 2), 0); d = ImageDraw.Draw(im)
    def fissure(u, v, an, L, w, niv=0):
        P = [(u, v)]; k = int(L / .035); an0 = an
        for i in range(k):
            an += r.gauss(0, .22) + (an0 - an) * .16; an2 = an + r.gauss(0, .45); u += math.sin(an2) * .035; v += math.cos(an2) * .035; P.append((u, v))
            if niv < 2 and r.random() < .05:
                fissure(u, v, an + r.choice((-1, 1)) * r.uniform(.5, 1.1), L * r.uniform(.15, .4), w * .55, niv + 1)
        for i in range(len(P) - 1):
            for e in (-8.8, 0, 8.8):
                d.line([((p[0] + e) / 8.8 * 2 * n, (1 - (p[1] + .45) / 4.4) * 2 * n) for p in P[i:i + 2]], fill=255, width=max(1, int(w * (1 - .7 * i / len(P)) / 8.8 * 2 * n)))
    for u, v, an, L, w in ((.55, 2.15, -.5, 1.1, .010), (1.85, 2.98, 2.9, 1.7, .008), (4.4, -.2, .35, 2.1, .010), (6.9, 2.95, 3.6, 1.5, .008), (8.1, .1, -.45, 1.3, .007), (3.3, 2.9, 3.0, .8, .005), (5.7, 1.2, 1.4, .9, .005)):
        fissure(u, v, an, L, w)
    fi = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; bf = blur(fi, 5); coul = [(eau, rgb(62, 55, 46)), (hum, rgb(74, 76, 62)), (mousse, rgb(46, 58, 34)), (sel, rgb(206, 200, 186)), (boue, rgb(84, 64, 46)), (np.clip(bf * 1.6, 0, .35), rgb(70, 60, 50)), (np.clip(fi * 1.2, 0, 1), rgb(26, 22, 19))]; al = np.zeros((n, n), np.float32); C = np.zeros((n, n, 3), np.float32)
    for q, c in coul:                                                          # each layer laid over the last
        q = np.clip(q, 0, 1); na = q + al * (1 - q); C = np.where((na > 1e-4)[..., None], (c * q[..., None] + C * (al * (1 - q))[..., None]) / np.maximum(na, 1e-4)[..., None], C); al = na
    sec = smooth(gr2 * .5 + gr * .5, .44, .62) * smooth(boue, .12, .5); C = mix(C, rgb(128, 106, 78), sec * .62)                # the mud dries pale where it is thin
    C = C * (.86 + .20 * b + .04 * f)[..., None] * (1 - boue * .35 * (1 - gr) * 1.6)[..., None]; save("coulures_facade", np.clip(C, 0, 1), -fi * .004 + boue * (.0012 + .0030 * gr) + hum * .0008 * gr, .9 - .25 * hum, size=8.8, ao_k=.2, alpha=np.clip(al, 0, .97), etaler=.04)


# ------------------------------------------------------------------ trees of the slope, photographed from trees grown for it
PI = math.pi


def _portrait(graine, H_, centre, rayon, tronc, feuille, n_f, t_f, col, creux=.36, bas=1.2, bout=.006, monte=.10, amas=17, m=1024):
    """Grows a tree, gives it real leaves, takes its picture straight on: colour with its own shade, cover, depth."""
    import bpy, tempfile
    from arbres import Arbre
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; A = Arbre(graine); g = A.g; n = len(A.membre([(0, 0, -.2), (.06, .02, bas * .5), (tronc[1], .05, bas)], tronc[0], tronc[0] * .72)); C_, R_ = np.array(centre), np.array(rayon); pts = []
    masses = []                                                                # the crown is a heap of rounded masses, with sky and shade between them
    while len(masses) < amas:
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q); t = g.uniform(.24, .40)
        if .34 < l < .74 and abs(q[0]) + t < .94 and (all(np.linalg.norm(q - p) > .74 * (t + w) for p, w in masses) or g.random() < .0004):
            masses.append((q, t))
    while len(pts) < 2600:
        q, t = masses[g.integers(len(masses))]; d = g.normal(0, 1, 3); d /= np.linalg.norm(d); e = g.uniform(.35, 1.0) ** .6; q = q + d * t * e * (1, 1, .80)
        if np.linalg.norm(q) > creux * .8:
            pts.append(C_ + q * R_)
    A.coloniser(pts, pas=H_ / 48, di=H_ / 3.5, dk=H_ / 34, monte=monte, inertie=.6, hasard=.2, tours=160, depuis=max(0, n - 4)); A.girth(bout, 2.25); V, Q, K = [], [], []; P = np.array(A.P); t_ = A.R[n] * 1.12; A.R[:n] = [t_ + (tronc[0] - t_) * (1 - j / n) ** 1.6 for j in range(n)]
    for i, p in enumerate(A.pa):                                               # wood: a four-sided stick for each step
        if p < 0:
            continue
        d = P[i] - P[p]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (.3, .9, .2)); u /= np.linalg.norm(u); w = np.cross(d, u); k = len(V); ra = min(A.R[p], A.R[i] * 1.4); d_ = d * min(.35 * A.R[i], .02)
        for o_, r_ in ((P[p] - d_, ra), (P[i] + d_, A.R[i])):
            V += [o_ + (u * math.cos(t) + w * math.sin(t)) * r_ for t in np.arange(8) * 2 * PI / 8]
        Q += [(k + e, k + (e + 1) % 8, k + 8 + (e + 1) % 8, k + 8 + e) for e in range(8)]; K += [0] * 8
    fins = [i for i in range(n, len(P)) if A.R[i] < bout * 2.6]
    for _ in range(n_f):                                                       # leaves
        i = fins[g.integers(len(fins))]; c = P[i] + g.normal(0, t_f * 1.1, 3); d = g.normal(0, 1, 3) + np.array((0, 0, -.2)); d /= np.linalg.norm(d); e = np.cross(d, g.normal(0, 1, 3)); e /= np.linalg.norm(e); k = len(V); L = t_f * g.uniform(.7, 1.3); V += [c, c + d * L * .45 + e * L * feuille, c + d * L, c + d * L * .45 - e * L * feuille]; Q.append((k, k + 1, k + 2, k + 3)); K.append(1 + int(g.integers(len(col))))
    me = bpy.data.meshes.new("a"); me.from_pydata([tuple(v) for v in V], [], Q); me.polygons.foreach_set("material_index", K); ob = bpy.data.objects.new("a", me); sc.collection.objects.link(ob)
    for c in ((.115, .098, .080), *col):
        q = bpy.data.materials.new("m"); q.use_nodes = True; b = q.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; me.materials.append(q)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .78; so = bpy.data.lights.new("s", "SUN"); so.energy, so.angle = 2.1, 1.1; so_ = bpy.data.objects.new("s", so); so_.rotation_euler = (.42, 0, 0); sc.collection.objects.link(so_); cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = H_; co = bpy.data.objects.new("c", cd); co.location = (0, -30, H_ / 2); co.rotation_euler = (PI / 2, 0, 0); cd.clip_end = 60; sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = "CYCLES"; sc.render.resolution_x = sc.render.resolution_y = m; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; f = os.path.join(tempfile.mkdtemp(), "a.png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(f).convert("RGBA"), np.float32) / 255; os.remove(f)
    from scipy.ndimage import gaussian_filter
    al = a[..., 3]; W = np.array([V[q[0]] for q, k in zip(Q, K)]); o = np.argsort(-W[:, 1]); W = W[o]; X = np.clip((W[:, 0] / H_ + .5) * m, 0, m - 1).astype(int); Y = np.clip((1 - W[:, 2] / H_) * m, 0, m - 1).astype(int); D_ = np.zeros((m, m), np.float32); O = np.zeros((m, m), np.float32); O[Y, X] = 1; D_[Y, X] = R_[1] * 1.1 - W[:, 1]      # nearest leaf in each pixel: true depth of the crown
    f1 = lambda s_: gaussian_filter(D_, s_) / (gaussian_filter(O, s_) + 1e-3); plein = (gaussian_filter(al, 6) > .30).astype(np.float32); bord = np.clip((gaussian_filter(plein, 26) - .42) / .58, 0, 1) ** .6; h = gaussian_filter((.22 * f1(6) + .78 * f1(20)) * bord, 2.5) / H_ + gaussian_filter(a[..., :3].mean(-1) * al, 1.2) * .010; return a[..., :3], al, h


@mat(7.0, "nouvelle matière : arbres du versant (olivier, chêne vert, frêne, lentisque), photographiés sur de vrais arbres modélisés ; découpés par l'alpha, deux faces ; planche 2 x 2", 2048, True)
def arbres_loin():
    n = 2048; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32)
    for k, q in enumerate(((3, 6.0, (0, 0, 3.75), (2.85, 2.6, 2.1), (.30, .10), .16, 52000, .085, ((.085, .100, .058), (.120, .132, .090), (.060, .072, .042))), (8, 7.6, (0, 0, 4.4), (3.5, 3.2, 3.0), (.26, -.08), .30, 60000, .085, ((.040, .056, .024), (.058, .076, .032), (.030, .042, .020))), (12, 9.0, (0, 0, 5.4), (3.2, 3.0, 3.5), (.17, .12), .24, 7000, .11, ((.200, .150, .060), (.165, .105, .045), (.120, .120, .050)), .20, 2.2, .008, .30), (17, 2.6, (0, 0, .92), (1.24, 1.1, 1.05), (.05, .04), .26, 34000, .050, ((.050, .066, .030), (.075, .086, .036), (.110, .060, .036)), .25, .06, .004, .02))):
        c, al, h = _portrait(*q); al = al.copy(); al[:3] = 0; al[:, :4] = 0; al[:, -4:] = 0; X, Y = (k % 2) * m, (k // 2) * m; C[Y:Y + m, X:X + m] = etale(c, al); A_[Y:Y + m, X:X + m] = al; H[Y:Y + m, X:X + m] = h
    save("arbres_loin", C, H * 3.5 * .42, .88, size=7.0, ao_k=.1, alpha=smooth(A_, .25, .70))


if __name__ == "__main__":
    N_ = sys.argv[1:] or NOMS
    for k in N_:
        globals()[k](); print("ok", k, flush=True)
