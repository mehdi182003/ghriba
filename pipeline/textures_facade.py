"""Materials of the street side: limewash and its blue dado, mud of the lane, dry-stone wall, olive leaves, tarpaulin, hillside, snow on the ridge, papers of the letter box. Same conventions as textures_maison.py.

`python pipeline/textures_facade.py [name ...]`
"""
import math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
from textures_cuisine import *
from textures_maison import mat as mat_, ecailles, brins
from textures_eau import texte

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


# ------------------------------------------------------------------ walls
def chaux(nom, seed, bas):
    """Limewash in ten coats over roughcast: brush strokes, scales, black tears under the roof. bas: V is the height over the ground; a blue dado to 1.10 m, its edge drawn by hand, mud thrown up by the cars."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big, b2 = champ(n, seed, 2.5, 1), champ(n, seed + 1, 1.8, 6); g = spectral(n, seed + 2, .8, 80); d, i = voronoi(n, 15000, seed + 3, 1, wobble=.0016); r = np.random.default_rng(seed).random((15000, 2)).astype(np.float32)[i]; grain = (r[..., 0] > .35) * np.sqrt(np.clip(1 - (d[..., 0] / (.0028 + .0020 * r[..., 1])) ** 2, 0, 1)); br = spectral(n, seed + 4, 1.4, 20, 300, (.10, 1)); br2 = spectral(n, seed + 5, 1.4, 20, 300, (1, .12)); br = np.where(champ(n, seed + 6, 2.4, 2) > .5, br, br2)
    c = mix(rgb(196, 188, 166), rgb(172, 162, 138), big) * (1 + br * .035 + g * .02)[..., None]; c = c * (.90 + .12 * grain)[..., None]; oc = smooth(champ(n, seed + 7, 2.1, 3), .55, .80); c = mix(c, rgb(178, 146, 98), oc * .35)
    if bas:                                                                    # the blue, two coats of different years
        ligne = np.interp(np.arange(n) / n, np.arange(65) / 64, np.append(q_ := np.random.default_rng(seed + 8).normal(0, 1, 64), q_[0])); bord = 1.10 + blur(np.broadcast_to(ligne, (n, n)).astype(np.float32), 14) * .009 + (g * .0016 + (grain - .4) * .003); m = 1 - smooth(z, bord - .002, bord + .002); bl = mix(rgb(66, 96, 122), rgb(104, 130, 140), b2 * .6 + big * .4) * (1 + br * .07 + g * .03)[..., None]; bl = mix(bl, rgb(128, 156, 160), smooth(champ(n, seed + 9, 1.9, 7), .52, .88) * .7); bl = mix(bl, rgb(152, 160, 150), smooth(champ(n, seed + 11, 1.7, 14, None, (1, .035)), .56, .90) * .55); us = smooth(b2 * .5 + champ(n, seed + 10, 1.6, 22) * .5, .58, .70); m = m * (1 - us * .75); c = mix(c, bl, m)
    cou = champ(n, seed + 12, 2.0, 2, 13, (1, .10)); al = smooth(cou, .50, .86) * smooth(champ(n, seed + 13, 2.3, 1), .22, .70) * .45; c = mix(c, rgb(84, 78, 64), al * .50); fin = smooth(champ(n, seed + 14, 1.9, 5, 90), .52, .86); c = mix(c, rgb(150, 138, 112), fin * .30)
    nu, rim = ecailles(n, seed + 15, .12 + (.22 * smooth(.75 - z, 0, .75) if bas else 0)); ci = mix(rgb(136, 122, 98), rgb(104, 94, 78), b2) * (1 + g * .08)[..., None] * (.85 + .18 * grain)[..., None]; c = mix(c, ci, nu); f = cracks(n, 11, seed + 20, .0009, .02, .45); c = mix(c, rgb(46, 40, 33), f * .9); fa = cracks(n, 420, seed + 21, .0004, .004, .6) * smooth(champ(n, seed + 22, 2.0, 3), .5, .75) * (1 - nu); c = mix(c, rgb(96, 88, 72), fa * .5)
    h = grain * .0011 * (1 - nu * .3) + b2 * .0016 + br * .00010 - nu * .0022 + rim * .0008 - f * .0024 - fa * .0003; ro = .88 + nu * .05
    if bas:
        w = champ(n, seed + 23, 2.0, 3) - .5; ecl = smooth(champ(n, seed + 24, 1.1, 45), .62, .80) * smooth(.62 + w * .5 - z, 0, .55); bo = np.clip(smooth(.26 + w * .35 - z, 0, .26) + ecl * .8, 0, 1); c = mix(c, mix(rgb(98, 76, 52), rgb(72, 58, 42), b2) * (.85 + .22 * grain)[..., None], bo * .82); mo = smooth(.40 + w * .6 - z, 0, .35) * smooth(champ(n, seed + 25, 1.6, 9), .50, .76); c = mix(c, rgb(56, 64, 36), mo * .65); h = h + bo * .0006 * (.5 + grain) + mo * .0007; ro = ro - bo * .06
    save(nom, c, h, ro, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : façade blanchie à la chaux, plus de 1,25 m au-dessus de la rue", 2048)
def facade_chaux():
    chaux("facade_chaux", 15001, False)


@mat(2.0, "nouvelle matière : bas de la façade, soubassement bleu, de 0 à 1,25 m (V = hauteur)", 2048)
def facade_bleu():
    chaux("facade_bleu", 15001, True)


@mat(2.0, "nouvelle matière : murets de pierre sèche, au bord de la rue", 2048)
def pierre_seche():
    """Schist and limestone laid without mortar: black gaps, small wedges, lichen, moss on the shaded side."""
    n = 2048; st, e, i, r = pierres(n, 190, 15101, .0065, (1, 1.9), .0046); a = champ(n, 15102, 1.7, 6); g_ = spectral(n, 15103, .9, 80); lit = spectral(n, 15104, 1.6, 10, 240, (1.0, .10)); t = r[i]; dome = 1 - np.exp(-np.clip(e, 0, None) / .011); facet = champ(n, 15105, 2.2, 6, 60); prof = t[..., 0]
    h = st * (.030 + .034 * prof) * dome + st * (facet - .5) * .014 + st * (lit * .0008 + champ(n, 15106, 1.9, 30, 300) * .0022) + g_ * .0003; pal = np.stack([rgb(132, 126, 112), rgb(104, 102, 98), rgb(146, 130, 104), rgb(92, 84, 76), rgb(120, 118, 112), rgb(110, 88, 68)]); c = pal[(t[..., 2] * 5.999).astype(int)] * (.74 + .36 * a + g_ * .06 + lit * .07)[..., None]; c = c * (.45 + .55 * dome)[..., None]; c = mix(c, rgb(22, 19, 15), 1 - st)
    li = smooth(champ(n, 15108, 1.6, 12) + (t[..., 3] - .5) * .30, .66, .80) * st * dome; c = mix(c, mix(rgb(158, 160, 142), rgb(150, 122, 54), smooth(champ(n, 15109, 2, 5), .55, .65)), li * .62); m = smooth(champ(n, 15111, 1.8, 6) * .7 + (1 - dome) * .35, .62, .82); c = mix(c, mix(rgb(58, 66, 34), rgb(82, 86, 44), a), m * .70); releve("pierre_seche", h); save("pierre_seche", c, h + m * .002, .93 - li * .02, size=2.0, ao_k=1.0)


# ------------------------------------------------------------------ ground
@mat(2.0, "nouvelle matière : rue du village, terre détrempée et pierres", 2048)
def rue_terre():
    """The lane after rain: clay shining in the hollows, gravel tipped in the holes, stones polished by tyres, olive leaves trodden in."""
    n = 2048; a, b, g_ = champ(n, 15121, 2.4, 1), champ(n, 15122, 1.7, 6), spectral(n, 15123, .9, 90); hu = smooth(champ(n, 15124, 2.4, 2), .38, .66); c = mix(rgb(108, 88, 66), rgb(82, 68, 52), a) * (.84 + .26 * b + g_ * .06)[..., None]; h = blur(b, 9) * .0100 + blur(b, 2.5) * .0014 + g_ * .00016 * (1.3 - hu)
    for nb, p, r0, s in ((300, .52, .0190, 0), (1100, .55, .0095, 1), (6000, .55, .0044, 2), (26000, .42, .0019, 3)):
        d, i = voronoi(n, nb, 15130 + s * 7, 1, wobble=.0024 if s == 0 else .0016); r = np.random.default_rng(15150 + s).random((nb, 4)).astype(np.float32)[i]; R_ = r0 * (.5 + r[..., 1]); k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < p * (1.10 - hu * .75)) * smooth(k, .05, .30); col = np.stack([rgb(136, 128, 114), rgb(104, 98, 90), rgb(148, 134, 108), rgb(112, 84, 64)])[(r[..., 2] * 3.999).astype(int)] * (.82 + .28 * r[..., 3])[..., None]; c = mix(c, col * (1 + g_ * .05)[..., None], q * .90); h = h + q * np.sqrt(k) * R_ * (.40 if s == 0 else .55)
    fe = brins(n, 15160, 900, .022, .0026, 1.6); c = mix(c, mix(rgb(92, 92, 62), rgb(74, 56, 38), b), fe * .85); br = brins(n, 15161, 260, .060, .0024, 2.0); c = mix(c, rgb(56, 44, 34), br * .8); c = c * (1 - .42 * hu)[..., None]; fil = smooth(champ(n, 15162, 2.6, 2), .74, .82) * hu; h = h * (1 - fil * .7)
    save("rue_terre", c, h + fe * .0007 + br * .0013, .95 - hu * .20 - fil * .25, size=2.0, ao_k=.8)


@mat(9.0, "nouvelle matière : versant vu de loin (herbe sèche, terre, buissons)", 2048)
def versant():
    """Hillside: burnt grass, bare clay, schist showing, round bushes of lentisk with their shadow."""
    n = 2048; a, b, g_ = champ(n, 15201, 2.3, 2), champ(n, 15202, 1.7, 10), spectral(n, 15203, .8, 120); c = mix(rgb(112, 100, 66), rgb(92, 76, 52), a) * (.78 + .36 * b + g_ * .08)[..., None]; ro = smooth(champ(n, 15204, 1.8, 7) + g_ * .03, .66, .78); c = mix(c, rgb(120, 114, 102) * (.8 + .3 * b)[..., None], ro * .8); h = b * .05 + ro * .10
    for nb, p, R0, s in ((160, .45, .42, 1), (700, .40, .18, 2)):
        d, i = voronoi(n, nb, 15210 + s, 1, wobble=.004); r = np.random.default_rng(15220 + s).random((nb, 3)).astype(np.float32)[i]; R_ = R0 * (.5 + .8 * r[..., 1]); k = np.clip(1 - (d[..., 0] * 9.0 / R_) ** 2, 0, 1); q = (r[..., 0] < p) * smooth(k + (b - .5) * .8, .10, .30); c = mix(c, mix(rgb(50, 52, 36), rgb(74, 72, 50), b) * (.65 + .5 * r[..., 2])[..., None], q); h = h + q * np.sqrt(k) * R_ * .6
    save("versant", c * .80, h * .25, .95, size=9.0, ao_k=1.0)


def relief_montagne(n=2048):
    """Height field of the ridge, 0..1, x along the ridge, y from the valley (0) to behind it (1): crags, gullies, snow fields."""
    from scipy.ndimage import map_coordinates
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; y = 1 - y; rng = np.random.default_rng(15301); crete = .62 + .05 * np.sin(x * 9.0 + .7) + .10 * (norm01(spectral(n, 15302, 2.0, 2, 60))[0] - .5); b = np.clip(1 - np.abs(y - .72) / np.where(y < .72, .70, .28), 0, 1); w = spectral(n, 15303, 2.2, 2, 40) * .035; rd = np.zeros((n, n), np.float32); am = .5
    for k, f in enumerate((5, 11, 23, 47, 97)):                                # ridged noise
        q = norm01(spectral(n, 15310 + k, 2.6, f * .6, f * 1.8, (1, .7))); rd += am * (1 - np.abs(q * 2 - 1)) ** 1.6; am *= .52
    rd = rd / rd.max(); h = b ** 1.25 * (crete * .82 + .30 * (rd - .45)) + .05 * rd * smooth(y, 0, .2); return np.clip(h, 0, 1).astype(np.float32), rd


@mat(2.0, "nouvelle matière : crête enneigée du Djurdjura, au fond (posée une fois)", 2048, True)
def montagne():
    """Limestone ridge with the first snow of November: held in the gullies, blown off the crags; forest at the foot."""
    n = 2048; h, rd = relief_montagne(n); gy, gx = np.gradient(blur(h, 4.5) * n * .42); pente = np.hypot(gx, gy); a, b, g_ = champ(n, 15321, 2.2, 3), champ(n, 15322, 1.6, 14), spectral(n, 15323, .8, 140)
    c = mix(rgb(104, 102, 100), rgb(76, 72, 70), b) * (1 + g_ * .10)[..., None]; bas = 1 - smooth(h + (a - .5) * .12, .20, .36); c = mix(c, mix(rgb(44, 50, 34), rgb(66, 62, 44), b), bas); ne = smooth(h + (a - .5) * .16 + (b - .5) * .08, .34, .44) * (1 - smooth(pente / np.percentile(pente[(h > .34)], 70), .85, 1.25) * .90); c = mix(c, mix(rgb(206, 208, 212), rgb(182, 188, 200), a), ne)
    save("montagne", c, h * .06, .92 - ne * .25, size=2.0, ao_k=.6)


# ------------------------------------------------------------------ plants
@mat(.44, "nouvelle matière : rameaux d'olivier (découpés par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def feuilles_olivier():
    """Four sprigs, stalk at the bottom of each cell: narrow leaves in pairs, dark above, silver below, a few olives, one half dead."""
    n = 2048; ss = 2; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32); r = random.Random(15401)
    for k in range(4):
        M = m * ss; im = Image.new("RGBA", (M, M), (78, 84, 58, 0)); d = ImageDraw.Draw(im); hz = Image.new("L", (M, M), 0); dh = ImageDraw.Draw(hz); q = lambda x, y: ((x + .5) * M, (1 - y) * M)
        def tige(x, y, a, L, w, niv):
            P = [(x, y)]; pas = .020; s = 0; b = r.uniform(-.8, .8)
            while s < L:
                a += b * pas * 1.5 + r.gauss(0, .035); x += math.sin(a) * pas; y += math.cos(a) * pas; s += pas; P.append((x, y))
            for i in range(len(P) - 1):
                e = w * (1 - .75 * i / len(P)) * M; d.line([q(*P[i]), q(*P[i + 1])], fill=(112, 102, 78, 255), width=max(2, int(e))); dh.line([q(*P[i]), q(*P[i + 1])], fill=120, width=max(2, int(e)))
            for i in range(2, len(P)):
                a_ = math.atan2(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); f = i / len(P)
                if i % 2 == 0 or f > .85:
                    for sg in (-1, 1):
                        if r.random() < (.60 if k == 3 else .94):
                            feuille(*P[i], a_ + sg * r.uniform(.45, 1.05) * (1 - .35 * f), r.uniform(.085, .135) * (1.1 - .35 * f))
                if k in (0, 2) and r.random() < .10:                           # an olive
                    ox, oy = P[i][0] + r.uniform(-.02, .02), P[i][1] - .022; X, Y = q(ox, oy); R_ = .0135 * M; col = r.choice(((58, 46, 58), (88, 96, 52), (44, 36, 46))); d.ellipse((X - R_ * .78, Y - R_, X + R_ * .78, Y + R_), fill=col + (255,)); d.ellipse((X - R_ * .4, Y - R_ * .6, X, Y - R_ * .1), fill=tuple(int(v * 1.6) for v in col) + (255,)); dh.ellipse((X - R_ * .78, Y - R_, X + R_ * .78, Y + R_), fill=235)
                if niv == 0 and i in (5, 8, 12, 16, 20) and k != 3 or niv == 0 and i in (9, 17):
                    tige(*P[i], a_ + (1 if i % 2 else -1) * r.uniform(.45, .85), L * r.uniform(.30, .55), w * .7, 1)
            feuille(*P[-1], a, .10); feuille(*P[-1], a + .3, .08)
        def feuille(x, y, a, L):
            """Lance-shaped, .1 long, folded along the rib."""
            w = L * r.uniform(.085, .115); dos = r.random() < .30; mort = r.random() < (.55 if k == 3 else .05); cb = r.uniform(-.5, .5); t = r.uniform(.80, 1.15); col = (150, 128, 78) if mort else (150, 156, 132) if dos else (82, 94, 58); g, dr, mi = [], [], []
            for i in range(9):
                s = i / 8; aa = a + cb * s; X, Y = x + math.sin(aa) * L * s, y + math.cos(aa) * L * s; e = w * math.sin(math.pi * min(1, s * .96 + .02) ** .85) ** .8; g.append(q(X - math.cos(aa) * e, Y + math.sin(aa) * e)); dr.append(q(X + math.cos(aa) * e, Y - math.sin(aa) * e)); mi.append(q(X, Y))
            f = lambda z: tuple(int(min(255, v * t * z)) for v in col) + (255,); d.polygon(g + mi[::-1], fill=f(1.0)); d.polygon(dr + mi[::-1], fill=f(.84)); d.line(mi, fill=f(1.28), width=max(2, int(.0022 * M))); dh.polygon(g + mi[::-1], fill=180); dh.polygon(dr + mi[::-1], fill=150); dh.line(mi, fill=110, width=max(2, int(.0022 * M)))
        tige((-.02, .02, 0, .03)[k], .0, (.05, -.1, .1, -.05)[k], .84, .012, 0); im = im.resize((m, m), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; oy, ox = (k // 2) * m, (k % 2) * m; al = a[..., 3]
        rgb_ = a[..., :3]; flou = np.stack([blur(rgb_[..., j] * al, 6) for j in range(3)], -1) / np.maximum(blur(al, 6), .02)[..., None]; C[oy:oy + m, ox:ox + m] = np.where((al > .5)[..., None], rgb_, np.clip(flou, 0, 1)); A_[oy:oy + m, ox:ox + m] = al; H[oy:oy + m, ox:ox + m] = np.asarray(hz.resize((m, m), Image.LANCZOS), np.float32) / 255
    a, g_ = champ(n, 15411, 1.7, 12), spectral(n, 15412, .9, 90); C = C * (.80 + .34 * a + g_ * .05)[..., None]; save("feuilles_olivier", C, H * .0016 + a * .0002, .58 + a * .12, size=.44, ao_k=.3, alpha=smooth(A_, .35, .65))


@mat(9.0, "nouvelle matière : oliviers vus de loin (découpés par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def oliviers_loin():
    """Four whole trees for the far slopes: twisted trunk, crown of small tufts lit from above."""
    n = 1024; ss = 2; m = n // 2; M = m * ss; r = random.Random(15501); C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32)
    for k in range(4):
        im = Image.new("RGBA", (M, M), (62, 68, 48, 0)); d = ImageDraw.Draw(im); q = lambda x, y: ((x + .5) * M, (1 - y) * M); br = []
        def branche(x, y, a, L, w, niv):
            for i in range(8):
                a += r.gauss(0, .16); X, Y = x + math.sin(a) * L / 8, y + math.cos(a) * L / 8; d.line([q(x, y), q(X, Y)], fill=(70, 62, 50, 255), width=max(2, int(w * (1 - .06 * i) * M))); x, y = X, Y
            if niv < 2:
                for s in (-1, 0, 1)[:3 if niv == 0 else 2]:
                    branche(x, y, a * .5 + s * r.uniform(.45, .85), L * r.uniform(.62, .85), w * .55, niv + 1)
            else:
                br.append((x, y))
        for b in range(1 + (k % 2)):
            branche((b - .5 * (k % 2)) * .07, 0, r.uniform(-.25, .25), .26, .050, 0)
        T = []
        for x, y in br + [(r.gauss(0, .16), .62 + r.gauss(0, .10)) for _ in range(12)]:
            T += [(x + r.gauss(0, .055), y + .03 + r.gauss(0, .045)) for _ in range(9)]
        T.sort(key=lambda p: p[1])
        for x, y in T:                                                         # tufts of strokes, dark below, pale above
            for _ in range(46):
                X, Y = x + r.gauss(0, .026), y + r.gauss(0, .019); l = r.uniform(.010, .022); a = r.uniform(-1.3, 1.3); t = .55 + .75 * min(1, max(0, (Y - y + .035) / .07)) + r.uniform(-.12, .12); d.line([q(X, Y), q(X + math.sin(a) * l, Y + math.cos(a) * l)], fill=tuple(int(v * t) for v in (88, 96, 70)) + (255,), width=3)
        im = im.resize((m, m), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; oy, ox = (k // 2) * m, (k % 2) * m; C[oy:oy + m, ox:ox + m] = a[..., :3]; A_[oy:oy + m, ox:ox + m] = a[..., 3]
    g_ = spectral(n, 15511, .9, 60); save("oliviers_loin", C * (1 + g_ * .06)[..., None], g_ * .001, .9, size=9.0, ao_k=.2, alpha=smooth(A_, .35, .65))


# ------------------------------------------------------------------ cloth, wood, papers
@mat(1.5, "nouvelle matière : bâche de toile cirée, verte, moisie (voiture)", 2048)
def bache():
    """Lorry canvas, waxed green long ago: weave, creases rubbed white, mildew, bird droppings, dried puddles of rain and dust."""
    n = 2048; u, v = grid(n); a, b, g_ = champ(n, 15601, 2.3, 2), champ(n, 15602, 1.8, 8), spectral(n, 15603, .9, 90); f = 420; tr = .5 + .5 * np.sin(u * f * 2 * np.pi) * np.sin(v * f * 2 * np.pi); c = mix(rgb(82, 90, 66), rgb(62, 68, 52), a) * (.90 + .14 * tr + g_ * .04)[..., None]; c = mix(c, rgb(118, 116, 92), smooth(b, .52, .90) * .45)
    pl = cracks(n, 46, 15604, .0012, .02, .65); pf = cracks(n, 420, 15605, .0006, .006, .5); c = mix(c, rgb(150, 146, 120), pl * .55 + pf * .22); mo = smooth(champ(n, 15606, 1.0, 40) * .6 + champ(n, 15607, 2.1, 3) * .5, .70, .88); c = mix(c, rgb(38, 40, 30), mo * .75); fl = champ(n, 15608, 2.5, 2); au = np.exp(-((fl - .62) / .012) ** 2); c = mix(c, rgb(146, 128, 94), au * .6 + smooth(fl, .62, .75) * .28); d, i = voronoi(n, 60, 15609, 1, wobble=.010); r = np.random.default_rng(15610).random((60, 2)).astype(np.float32)[i]; fi = (r[..., 0] > .92) * (1 - smooth(d[..., 0], .006 + .008 * r[..., 1], .009 + .010 * r[..., 1])); c = mix(c, rgb(186, 184, 170), fi * .85)
    save("bache", c, tr * .00016 + pl * .0009 + pf * .0003 + b * .0010 + fi * .0002, .58 + mo * .25 + smooth(fl, .6, .8) * .15, size=1.5, ao_k=.6)


@mat(1.0, "nouvelle matière : roche nue, calcaire et schiste (blocs éboulés, pierres isolées, dessus des murets)", 2048)
def rocher():
    """Broken limestone and schist: beds, fresh breaks, white veins, grey and orange lichen. Grey in one corner of the sheet, ochre in another, so that no two stones match."""
    n = 2048; u, v = grid(n); a, b, k = champ(n, 15801, 2.6, 1, 4), champ(n, 15802, 1.8, 7), spectral(n, 15803, .9, 90); lit = spectral(n, 15804, 1.5, 12, 260, (.12, 1)); f = champ(n, 15805, 2.0, 5, 70); d, i = voronoi(n, 700, 15806, 2, (.5, 1), wobble=.010); r = np.random.default_rng(15807).random((700, 2)).astype(np.float32)[i]; q = r[..., 0] * .6 + f * .6; ar = smooth(d[..., 1] - d[..., 0], .0002, .0035); g_ = champ(n, 15808, 1.3, 60)
    c = mix(rgb(132, 127, 115), rgb(142, 127, 104), smooth(a, .30, .75)); c = mix(c, rgb(106, 102, 95), smooth(champ(n, 15809, 2.4, 1, 5), .50, .85) * .75) * (.80 + .30 * q + lit * .09 + k * .06)[..., None]; ve = cracks(n, 16, 15811, .0042, .03, .6); c = mix(c, rgb(186, 180, 166), ve * .6); fi = cracks(n, 130, 15812, .0018, .012, .6); c = mix(c, rgb(44, 38, 32), fi * .8); c = c * (.80 + .20 * ar)[..., None]
    li = smooth(champ(n, 15813, 1.35, 14) * .75 + b * .3, .57, .66); c = mix(c, mix(rgb(160, 162, 144), rgb(168, 124, 48), smooth(champ(n, 15814, 1.9, 5), .60, .68)), li * .62); sp = smooth(g_, .80, .90) * .5; c = mix(c, rgb(58, 56, 50), sp); mo = smooth(champ(n, 15815, 1.9, 4) * .8 + (1 - q) * .2, .66, .84); c = mix(c, rgb(62, 68, 36), mo * .55)
    save("rocher", c, q * .0090 + f * .0040 + lit * .0010 + k * .0003 - fi * .0030 + ve * .0008 + li * .0005 + mo * .0012, .90, size=1.0, ao_k=.9)


@mat(1.0, "nouvelle matière : écorce d'un olivier très vieux (V le long du tronc)", 2048)
def ecorce_ancienne():
    """Bark five centuries old: long furrows that part and meet again, plates cracked across, silver grey, a rust lichen on the side of the rain."""
    n = 2048; u, v = grid(n); w = spectral(n, 15701, 2.6, 2, 30, (1, .25)); w = w / (np.abs(w).max() + 1e-6); d, i = voronoi(n, 300, 15702, 2, (1, .20), wobble=.010); e = d[..., 1] - d[..., 0]; r = np.random.default_rng(15703).random((300, 3)).astype(np.float32)[i]; d2, i2 = voronoi(n, 5200, 15704, 2, (1, .55), wobble=.006); e2 = d2[..., 1] - d2[..., 0]; r2 = np.random.default_rng(15705).random((5200, 2)).astype(np.float32)[i2]
    fi = spectral(n, 15706, 1.3, 20, 300, (1, .10)); a, b, g_ = champ(n, 15707, 2.3, 2), champ(n, 15708, 1.7, 9), spectral(n, 15709, .9, 90); sil = smooth(e, .0003 + .0012 * a, .0034 + .0030 * a); pl = smooth(e2, .0002, .0013); dome = 1 - np.exp(-np.clip(e, 0, None) / .0060); esc = smooth(r2[..., 0], .80, .84) * pl * sil
    c = mix(rgb(112, 106, 94), rgb(82, 74, 64), r[..., 0] * .6 + b * .4) * (1 + fi * .13 + g_ * .06 + (r2[..., 1:2][..., 0] - .5) * .22)[..., None]; c = mix(c, rgb(138, 132, 116), smooth(dome * .6 + a * .5, .62, .95) * .45); c = mix(c, rgb(122, 86, 58), esc * .75); c = mix(c, rgb(52, 42, 33), (1 - pl) * .60); c = mix(c, rgb(24, 19, 15), (1 - sil) * .93)
    li = smooth(champ(n, 15711, 1.35, 16) * .7 + a * .35, .66, .76) * sil; c = mix(c, mix(rgb(150, 150, 128), rgb(164, 128, 62), smooth(champ(n, 15712, 2.0, 4), .60, .68)), li * .55 * (.7 + .3 * pl)); mo = smooth(champ(n, 15713, 1.8, 5) * .7 + (1 - dome) * .35, .66, .86); c = mix(c, rgb(56, 62, 34), mo * .62)
    save("ecorce_ancienne", c, sil * (.0060 + .0050 * r[..., 1]) + dome * .0040 + pl * sil * .0016 - esc * .0018 + fi * .0007 + g_ * .0002 + li * .0004, .93, size=1.0, ao_k=1.0)


@mat(1.2, "nouvelle matière : poteau de bois créosoté (V le long du poteau)", 1024)
def poteau_bois():
    """Creosoted pole: silver where the rain runs, long splits, holes of the climbing irons, tar weeping."""
    n = 1024; u, v = grid(n); fi = spectral(n, 15651, 1.2, 40, None, (1, .02)); a, b, g_ = champ(n, 15652, 2.2, 2), champ(n, 15653, 1.7, 8, None, (1, .2)), spectral(n, 15654, .9, 80); c = mix(rgb(88, 74, 58), rgb(56, 44, 34), a * .6 + b * .4) * (1 + fi * .14 + g_ * .04)[..., None]; c = mix(c, rgb(128, 122, 108), smooth(b, .55, .9) * .45); fe = smooth(champ(n, 15655, 1.5, 9, None, (1, .025)), .80, .86); c = mix(c, rgb(20, 16, 13), fe * .92); go = smooth(champ(n, 15656, 1.6, 12, None, (1, .06)), .82, .9) * (1 - fe); c = mix(c, rgb(26, 21, 18), go * .7); d, i = voronoi(n, 120, 15657, 1, wobble=.003); r = np.random.default_rng(15658).random((120, 1)).astype(np.float32)[i]; tr = (r[..., 0] > .7) * (1 - smooth(d[..., 0], .003, .005)); c = mix(c, rgb(20, 16, 13), tr)
    save("poteau_bois", c, fi * .0007 + b * .0006 - fe * .0060 - tr * .0050, .86 - go * .35, size=1.2, ao_k=.9)


PAPIERS_F = {"numero": (0, 0, 512, 384), "boite": (540, 0, 600, 220), "plaque": (1170, 0, 860, 230), "avion": (0, 420, 900, 560), "avion_dos": (930, 420, 560, 350), "facture": (0, 1010, 620, 900), "avis": (650, 1010, 640, 900), "carte": (1320, 1010, 640, 440), "carte_dos": (1320, 1470, 640, 440)}


@mat(1.0, "nouvelle matière : plaques et papiers de la façade (planche)", 2048, True)
def papiers_facade():
    """Number of the house, label of the letter box, number plate, letters nobody took in. Names and firms are invented."""
    n = 2048; im = Image.new("RGB", (n, n), (176, 160, 128)); d = ImageDraw.Draw(im); T = lambda *a, **k: texte(d, *a, **k); P = PAPIERS_F; cr, en = (206, 198, 174), (50, 52, 74); r = random.Random(15701)
    def main_(x, y, w, l, col=en, h=17):                                       # a line of handwriting
        X = x
        while X < x + w:
            m = r.randint(26, 92); p = [(X + i * 6.5, y + r.uniform(-h * .35, h * .35) - (h * .8 if r.random() < .16 else 0)) for i in range(max(3, int(m / 6.5)))]; d.line(p, fill=col, width=l, joint="curve"); X += m + 20
    x, y, w, h = P["numero"]; d.rectangle((x, y, x + w, y + h), fill=(24, 48, 98)); d.rounded_rectangle((x + 16, y + 16, x + w - 16, y + h - 16), 26, outline=(208, 206, 194), width=10); T(x + w / 2, y + h / 2 + 6, "17", 250, (212, 210, 198), g=6)
    x, y, w, h = P["boite"]; d.rectangle((x, y, x + w, y + h), fill=cr); T(x + w / 2, y + 80, "Nna Tassadit", 74, en, g=1); T(x + w / 2, y + 168, "17", 56, en, g=1)
    x, y, w, h = P["plaque"]; d.rectangle((x, y, x + w, y + h), fill=(196, 192, 180)); d.rounded_rectangle((x + 10, y + 10, x + w - 10, y + h - 10), 18, outline=(26, 26, 26), width=8); T(x + w / 2, y + h / 2 + 6, "03418 178 15", 128, (24, 24, 24), g=4)
    for k in ("avion", "avion_dos"):
        x, y, w, h = P[k]; d.rectangle((x, y, x + w, y + h), fill=(204, 206, 200)); s = 38
        for i in range(-2, int((w + h) / s) + 2):                              # red and blue border
            col = (160, 44, 40) if i % 4 == 0 else (40, 66, 122) if i % 4 == 2 else None
            if col:
                for a, b, c_, e in ((x + i * s, y, 0, 0), (x + i * s, y + h - 22, 0, 0)):
                    q = [(a, b), (a + s, b), (a + s - 12, b + 22), (a - 12, b + 22)]; q = [(min(max(X, x), x + w), Y) for X, Y in q]; d.polygon(q, fill=col)
                for a in (x, x + w - 22):
                    q = [(a, y + i * s), (a, y + (i + 1) * s), (a + 22, y + (i + 1) * s - 12), (a + 22, y + i * s - 12)]; q = [(X, min(max(Y, y), y + h)) for X, Y in q]; d.polygon(q, fill=col)
    x, y, w, h = P["avion"]; T(x + 190, y + 74, "PAR AVION", 44, (40, 66, 122), g=1); T(x + 440, y + 300, "Mme Tassadit", 44, en); main_(x + 590, y + 302, 190, 5, (96, 104, 122), 22); T(x + 540, y + 370, "Village d'Ighil", 42, en); T(x + 540, y + 436, "Algérie", 48, en); d.line((x + 470, y + 466, x + 616, y + 462), fill=en, width=4); d.rectangle((x + 700, y + 50, x + 850, y + 226), fill=(148, 84, 66)); d.rectangle((x + 712, y + 62, x + 838, y + 214), outline=(206, 198, 178), width=5); T(x + 775, y + 120, "3,60", 48, (212, 204, 186), g=1); T(x + 775, y + 180, "POSTE", 26, (212, 204, 186))
    for R_ in (84, 70):
        d.ellipse((x + 660 - R_, y + 176 - R_, x + 660 + R_, y + 176 + R_), outline=(40, 38, 40), width=4)
    T(x + 660, y + 160, "24 OCT.", 28, (40, 38, 40)); T(x + 660, y + 194, "1989", 30, (40, 38, 40))
    x, y, w, h = P["avion_dos"]; d.line((x + 30, y + 30, x + w / 2, y + h * .56), fill=(166, 168, 162), width=5); d.line((x + w - 30, y + 30, x + w / 2, y + h * .56), fill=(166, 168, 162), width=5); main_(x + 90, y + h - 110, 240, 4); main_(x + 90, y + h - 72, 190, 4)
    x, y, w, h = P["facture"]; d.rectangle((x, y, x + w, y + h), fill=(200, 196, 180)); d.rectangle((x, y, x + w, y + 96), fill=(150, 62, 44)); T(x + w / 2, y + 50, "ÉLECTRICITÉ RURALE", 46, cr, g=1); T(x + w / 2, y + 150, "Relevé du 2 novembre 1989", 32, (50, 48, 46)); T(x + w / 2, y + 640, "DERNIER RAPPEL", 60, (150, 40, 34), g=2)
    for i in range(9):
        Y = y + 220 + i * 42; d.line((x + 40, Y + 30, x + w - 40, Y + 30), fill=(150, 144, 128), width=2); d.rectangle((x + 50, Y + 8, x + 50 + r.randint(120, 300), Y + 18), fill=(110, 106, 98)); d.rectangle((x + w - 150, Y + 8, x + w - 60, Y + 18), fill=(110, 106, 98))
    T(x + w / 2, y + 740, "coupure le 30 novembre", 34, (50, 48, 46)); d.rectangle((x + 60, y + 800, x + w - 60, y + 850), outline=(110, 106, 98), width=3)
    x, y, w, h = P["avis"]; d.rectangle((x, y, x + w, y + h), fill=(196, 176, 122)); T(x + w / 2, y + 90, "AVIS", 100, (40, 36, 34), g=4); T(x + w / 2, y + 190, "aux habitants", 48, (40, 36, 34), g=1); T(x + w / 2, y + 300, "L'eau sera coupée", 46, (40, 36, 34), g=1); T(x + w / 2, y + 362, "deux jours sur trois", 46, (40, 36, 34), g=1); T(x + w / 2, y + 470, "Faites des réserves.", 40, (40, 36, 34)); T(x + w / 2, y + 590, "Ne sortez pas", 54, (120, 34, 28), g=2); T(x + w / 2, y + 656, "le bétail la nuit.", 54, (120, 34, 28), g=2); T(x + w / 2, y + 790, "novembre 1989", 34, (40, 36, 34)); d.ellipse((x + w - 220, y + 730, x + w - 80, y + 870), outline=(86, 60, 110), width=6); d.ellipse((x + w - 200, y + 750, x + w - 100, y + 850), outline=(86, 60, 110), width=3)
    x, y, w, h = P["carte"]; g = np.linspace(0, 1, h)[:, None, None]; ciel = (rgb(120, 150, 170) * (1 - g) + rgb(206, 186, 150) * g); im.paste(Image.fromarray((np.broadcast_to(ciel, (h, w, 3)) * 255).astype("uint8")), (x, y)); d.polygon([(x, y + 270), (x + 130, y + 170), (x + 240, y + 236), (x + 360, y + 130), (x + 470, y + 226), (x + w, y + 180), (x + w, y + h), (x, y + h)], fill=(96, 104, 112)); d.rectangle((x, y + 320, x + w, y + h), fill=(70, 96, 112))
    for i in range(9):
        a = x + 30 + i * 68; b = y + 320 - r.randint(24, 70); d.rectangle((a, b, a + 56, y + 326), fill=r.choice(((204, 192, 166), (188, 160, 128), (212, 206, 190)))); d.rectangle((a + 12, b + 14, a + 22, b + 28), fill=(70, 70, 74))
    T(x + w / 2, y + 46, "Souvenir de Marseille", 40, (240, 232, 210), g=1)
    x, y, w, h = P["carte_dos"]; d.rectangle((x, y, x + w, y + h), fill=(208, 202, 182)); d.line((x + w / 2 + 30, y + 30, x + w / 2 + 30, y + h - 30), fill=(120, 116, 104), width=3); d.rectangle((x + w - 120, y + 26, x + w - 26, y + 140), fill=(70, 100, 90))
    for i in range(7):
        main_(x + 26, y + 60 + i * 50, 270, 4)
    for i in range(3):
        main_(x + w / 2 + 54, y + 220 + i * 56, 200, 4)
    c = np.asarray(im, np.float32) / 255; a, b, f = champ(n, 15711, 2.0, 5), champ(n, 15712, 1.7, 14), spectral(n, 15713, .9, 80); c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 130, 92), .10 + smooth(a, .5, .95) * .25); c = mix(c, rgb(66, 58, 42), smooth(b, .76, .93) * .32); au = np.exp(-((champ(n, 15714, 2.4, 3) - .60) / .010) ** 2); c = mix(c, rgb(122, 96, 60), au * .45); u, v = grid(n); X, Y = u * n, v * n; email = np.zeros((n, n), np.float32)
    for k in ("numero", "plaque"):                                             # enamel and pressed tin: chips, rust
        x, y, w, h = P[k]; m = ((X > x) & (X < x + w) & (Y > y) & (Y < y + h)).astype(np.float32); b_ = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)); ch = m * smooth(champ(n, 15715, 1.9, 14, 200) + np.exp(-np.clip(b_, 0, 999) / 16) * .22, .80, .82); c = mix(c, mix(rgb(70, 42, 28), rgb(120, 70, 38), b), ch); co = m * smooth(champ(n, 15716, 1.6, 20, None, (1, .05)), .74, .92); c = mix(c, rgb(120, 78, 46), co * .4); email = np.maximum(email, m * (1 - ch))
    save("papiers_facade", c, f * .00002 + (a - .5) * .0004 * (1 - email) + email * .0002, .64 + a * .15 - email * .42, size=1.0, ao_k=.2)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
