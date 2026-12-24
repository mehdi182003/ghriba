"""Materials of the street side: limewash and its blue dado, mud of the lane, dry-stone wall, olive leaves, tarpaulin, hillside, snow on the ridge, papers of the letter box. Same conventions as textures_maison.py.

`python pipeline/textures_facade.py [name ...]`
"""
import math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
from textures_cuisine import *
from textures_maison import mat as mat_, ecailles, brins, fil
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
        ligne = np.interp(np.arange(n) / n, np.arange(65) / 64, np.append(q_ := np.random.default_rng(seed + 8).normal(0, 1, 64), q_[0])); bord = 1.10 + blur(np.broadcast_to(ligne, (n, n)).astype(np.float32), 14) * .009 + (g * .0016 + (grain - .4) * .003); m = 1 - smooth(z, bord - .002, bord + .002); bl = mix(rgb(66, 96, 122), rgb(104, 130, 140), b2 * .6 + big * .4) * (1 + br * .07 + g * .03)[..., None]; bl = mix(bl, rgb(128, 156, 160), smooth(champ(n, seed + 9, 1.9, 7), .52, .88) * .7); bl = mix(bl, rgb(152, 160, 150), coulures(n, seed + 11, 60, 2.0, .16, .5) * .60); us = smooth(b2 * .5 + champ(n, seed + 10, 1.6, 22) * .5, .58, .70); m = m * (1 - us * .75); c = mix(c, bl, m)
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
    n = 2048; st, e, i, r = pierres(n, 190, 15101, .0065, (1, 1.9), .0046); a = champ(n, 15102, 1.7, 6); g_ = spectral(n, 15103, .9, 80); lit = spectral(n, 15104, 1.6, 10, 240, (.16, 1.0)); t = r[i]; dome = 1 - np.exp(-np.clip(e, 0, None) / .011); facet = champ(n, 15105, 2.2, 6, 60); prof = t[..., 0]
    h = st * (.030 + .034 * prof) * dome + st * (facet - .5) * .014 + st * (lit * .0008 + champ(n, 15106, 1.9, 30, 300) * .0022) + g_ * .0003; pal = np.stack([rgb(132, 126, 112), rgb(104, 102, 98), rgb(146, 130, 104), rgb(92, 84, 76), rgb(120, 118, 112), rgb(110, 88, 68)]); c = pal[(t[..., 2] * 5.999).astype(int)] * (.74 + .36 * a + g_ * .06 + lit * .035)[..., None]; c = c * (.45 + .55 * dome)[..., None]; c = mix(c, rgb(22, 19, 15), 1 - st)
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


@mat(9.0, "nouvelle matière : versant vu de loin (herbe sèche en touffes, terre, schiste à nu)", 2048)
def versant():
    """Hillside in November: burnt grass in tussocks, each with its blades and its shadow, wet clay between them, schist coming through in slabs, stones, dead thistles. The bushes are not painted: they stand on it (broussailles)."""
    n = 2048; L = 9.0; a, b, g_ = champ(n, 15201, 2.3, 2), champ(n, 15202, 1.7, 10), spectral(n, 15203, .8, 120); c = mix(rgb(84, 70, 52), rgb(62, 52, 40), a) * (.80 + .34 * b + g_ * .07)[..., None]; h = b * .035 + g_ * .0012
    st, e, i, r = pierres(n, 420, 15204, .004, (1, 2.4), .006); t = r[i]; ro = smooth(champ(n, 15205, 2.2, 3) + (t[..., 0] - .5) * .34, .66, .70) * st; dome = 1 - np.exp(-np.clip(e, 0, None) / .004); lit = spectral(n, 15206, 1.6, 10, 240, (.16, 1.0)); c = mix(c, mix(rgb(104, 104, 100), rgb(84, 76, 68), t[..., 1]) * (.70 + .34 * b + lit * .05)[..., None] * (.55 + .45 * dome)[..., None], ro); h = h + ro * (dome * (.05 + .07 * t[..., 2]) + lit * .003)
    for nb, p, R0, s in ((900, .55, .085, 0), (7000, .45, .034, 1), (40000, .35, .014, 2)):                       # loose stones
        d, i = voronoi(n, nb, 15210 + s, 1, wobble=.0012); r = np.random.default_rng(15215 + s).random((nb, 4)).astype(np.float32)[i]; R_ = R0 * (.5 + r[..., 1]); k = np.clip(1 - (d[..., 0] * L / R_) ** 2, 0, 1); q = (r[..., 0] < p) * smooth(k, .05, .30); c = mix(c, mix(rgb(118, 112, 100), rgb(84, 78, 72), r[..., 2]) * (.72 + .30 * r[..., 3] + g_ * .06)[..., None], q * .9); h = h + q * np.sqrt(k) * R_ * .5
    dens = smooth(champ(n, 15220, 2.0, 5) + b * .25, .34, .66) * (1 - ro * .85)
    for nb, R0, s in ((2600, .20, 0), (9000, .11, 1)):                                                         # tussocks: a mound, dark at the foot
        d, i = voronoi(n, nb, 15230 + s, 1, wobble=.0022); r = np.random.default_rng(15235 + s).random((nb, 4)).astype(np.float32)[i]; R_ = R0 * (.55 + .8 * r[..., 1]); k = np.clip(1 - (d[..., 0] * L / R_) ** 2, 0, 1); q = smooth(k + g_ * .10, .04, .40) * (r[..., 0] < dens * .95); c = mix(c, mix(mix(rgb(104, 92, 58), rgb(84, 82, 50), r[..., 2]), rgb(118, 106, 72), r[..., 3] ** 2) * (.44 + .62 * k)[..., None], q * .85); h = h + q * np.sqrt(k) * R_ * .55
    for s, (nb, lo, w, C1, C2) in enumerate(((52000, .0170, .00062, (150, 134, 88), (108, 98, 58)), (40000, .0125, .00058, (112, 108, 62), (78, 82, 44)), (9000, .0200, .00070, (168, 152, 112), (134, 116, 78)))):
        br = brins(n, 15240 + s, nb, lo, w, 1.5) * smooth(dens + (b - .5) * .3, .16, .52); c = mix(c, mix(rgb(*C1), rgb(*C2), b) * (.80 + .25 * a)[..., None], br * .82); h = h + br * .014
    save("versant", c * .66, h * .22, .96, size=L, ao_k=1.0)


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
    """Creosoted pole: tar left in the grooves, silver on the ridges where the rain runs, splits as long as an arm, holes of the climbing irons, tar weeping."""
    n = 1024; hi, fib, fib2, kn, ck, dk, fe, lv = fil(n, 15651, 96, ((.30, .62, .016), (.79, .21, .020)), 40, .80, .42, .050); a, b = champ(n, 15661, 2.2, 2), champ(n, 15662, 1.7, 6, None, (1, .2)); la = smooth(b * .7 + a * .3, .45, .80)
    c = mix(rgb(46, 37, 29), mix(rgb(94, 78, 60), rgb(140, 134, 120), la), np.clip(hi * .82 + .06 + fib * .12, 0, 1)); c = c * (.86 + .26 * a + fib2 * .05)[..., None]; c = mix(c, mix(rgb(52, 41, 32), rgb(86, 70, 54), ck), kn * .85); c = mix(c, rgb(34, 27, 21), smooth(np.exp(-((dk - 1.12) / .10) ** 2), .2, .9) * .7); c = mix(c, rgb(38, 31, 25), lv * .40); c = mix(c, rgb(15, 12, 10), fe * .94)
    go = smooth(champ(n, 15656, 1.6, 12, None, (1, .06)), .80, .92) * (1 - fe); c = mix(c, rgb(24, 19, 16), go * .75); d, i = voronoi(n, 120, 15657, 1, wobble=.004); r = np.random.default_rng(15658).random((120, 1)).astype(np.float32)[i]; tr = (r[..., 0] > .7) * (1 - smooth(d[..., 0], .0025, .0055)); c = mix(c, rgb(20, 16, 13), tr)
    save("poteau_bois", c, hi * .0012 + fib * .0002 + fib2 * .0002 - fe * .0055 - tr * .0050 + go * .0004 + kn * .0006, .88 - go * .42, size=1.2, ao_k=.9)


PAPIERS_F = {"numero": (0, 0, 512, 384), "boite": (540, 0, 600, 220), "plaque": (1170, 0, 860, 230), "avion": (0, 420, 900, 560), "avion_dos": (930, 420, 560, 350), "facture": (0, 1010, 620, 900), "facture_dos": (1526, 262, 500, 726), "avis": (650, 1010, 640, 900), "carte": (1320, 1010, 640, 440), "carte_dos": (1320, 1470, 640, 440)}


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
