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
        r = q.r
        for x0, a0, L in ((.36, -.18, .74), (.62, .16, .84), (.50, .02, .95), (.46, -.35, .52), (.56, .38, .55)):
            P = q.courbe(x0, 0, a0, L, r.uniform(-.25, .25), 16, .03); q.ruban(P, .013, .005, _teinte(r, (92, 84, 48), V3), 110)
            for k in range(3, 17):
                t = k / 16; l = .150 * math.sin(math.pi * min(1, t * .85 + .14)) ** .8 + .03
                for sg in ((-1, 1) if k % 2 else (-1, 1)):
                    if r.random() < .86:
                        q.feuille(*P[k], sg * r.uniform(1.15, 1.75) + a0, l * r.uniform(.8, 1.1), l * .30, _teinte(r, V1, V3, (64, 82, 44)) if r.random() < .82 else _teinte(r, S2, (132, 118, 56)), lambda t: min(1, t * 7) ** .6 * (1 - t) ** .75 * 1.25, True, 130 + k * 5, 5, sg * .20)
    def ronce(q):
        r = q.r
        for x0, a0, L, to in ((.12, .30, 1.05, 1.3), (.30, .05, .95, .9), (.75, -.35, .98, -1.0), (.55, .20, .72, 1.6)):
            P = q.courbe(x0, 0, a0, L, to, 22, .03); q.ruban(P, .012, .005, _teinte(r, (104, 58, 48), (92, 74, 50)), 120)
            for k in range(1, 22):                                             # thorns, then leaves in threes
                a = math.atan2(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); q.feuille(*P[k], a + r.choice((-1.2, 1.2)), .020, .0035, (120, 74, 56), veines=0, z=150)
                if k % 2 == 0 and k > 2:
                    sg = 1 if k % 4 else -1; T = q.courbe(*P[k], a + sg * 1.1, .055, sg * .3, 4); q.ruban(T, .005, .004, (110, 76, 52), 150, False); b = a + sg * 1.0; col = _teinte(r, V1, V3, (60, 74, 40)) if r.random() < .68 else _teinte(r, (112, 66, 46), (132, 104, 56))
                    for e, l in ((-.95, .085), (.95, .085), (0, .115)):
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


# ------------------------------------------------------------------ trees of the slope, photographed from trees grown for it
PI = math.pi


def _portrait(graine, H_, centre, rayon, tronc, feuille, n_f, t_f, col, creux=.36, bas=1.2, bout=.006, monte=.10, m=1024):
    """Grows a tree, gives it real leaves, takes its picture straight on: colour with its own shade, cover, depth."""
    import bpy, tempfile
    from arbres import Arbre
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; A = Arbre(graine); g = A.g; n = len(A.membre([(0, 0, -.2), (.06, .02, bas * .5), (tronc[1], .05, bas)], tronc[0], tronc[0] * .72)); C_, R_ = np.array(centre), np.array(rayon); pts = []
    while len(pts) < 2600:
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q); a = math.atan2(q[1], q[0])
        if creux < l < .84 + .10 * math.sin(4 * a + graine) + .08 * math.sin(6 * q[2] + 3 * a) and g.random() < .2 + .8 * l:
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
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.15; cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = H_; co = bpy.data.objects.new("c", cd); co.location = (0, -30, H_ / 2); co.rotation_euler = (PI / 2, 0, 0); cd.clip_end = 60; sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = "CYCLES"; sc.render.resolution_x = sc.render.resolution_y = m; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; f = os.path.join(tempfile.mkdtemp(), "a.png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(f).convert("RGBA"), np.float32) / 255; os.remove(f)
    from scipy.ndimage import gaussian_filter
    al = a[..., 3]; h = gaussian_filter(a[..., :3].mean(-1) * al, 2.0) * .6 + gaussian_filter(al, 26) * .9; return a[..., :3], al, h


@mat(7.0, "nouvelle matière : arbres du versant (olivier, chêne vert, frêne, lentisque), photographiés sur de vrais arbres modélisés ; découpés par l'alpha, deux faces ; planche 2 x 2", 2048, True)
def arbres_loin():
    n = 2048; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32)
    for k, q in enumerate(((3, 6.0, (0, 0, 3.75), (2.85, 2.6, 2.1), (.30, .10), .16, 52000, .085, ((.120, .140, .085), (.170, .185, .130), (.085, .100, .060))), (8, 7.6, (0, 0, 4.4), (3.5, 3.2, 3.0), (.26, -.08), .30, 60000, .085, ((.040, .056, .024), (.058, .076, .032), (.030, .042, .020))), (12, 9.0, (0, 0, 5.4), (3.2, 3.0, 3.5), (.17, .12), .24, 7000, .11, ((.200, .150, .060), (.165, .105, .045), (.120, .120, .050)), .20, 2.2, .008, .30), (17, 2.6, (0, 0, .92), (1.24, 1.1, 1.05), (.05, .04), .26, 34000, .050, ((.050, .066, .030), (.075, .086, .036), (.110, .060, .036)), .25, .06, .004, .02))):
        c, al, h = _portrait(*q); al = al.copy(); al[:3] = 0; al[:, :4] = 0; al[:, -4:] = 0; X, Y = (k % 2) * m, (k // 2) * m; C[Y:Y + m, X:X + m] = etale(c, al); A_[Y:Y + m, X:X + m] = al; H[Y:Y + m, X:X + m] = h
    save("arbres_loin", C, H * .10, .88, size=7.0, ao_k=.1, alpha=smooth(A_, .25, .70))


if __name__ == "__main__":
    N_ = sys.argv[1:] or NOMS
    for k in N_:
        globals()[k](); print("ok", k, flush=True)
