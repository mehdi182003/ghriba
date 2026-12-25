"""Materials of the oil mill: greasy walls and floor, oiled stone and wood, olive paste, press mats, harness, prints on the track. Same conventions as textures_maison.py.

`python pipeline/textures_moulin.py [name ...]`
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from textures_cuisine import *
from textures_maison import assagir, mat as mat_, brins, ecailles, veines, fil, coulures, releve, pierres

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def alea(nb, k, seed, i):
    """k random numbers per cell, read through the cell map i."""
    return np.random.default_rng(seed).random((nb, k)).astype(np.float32)[i]


def cellules(n, nb, seed, onde, beta=4.2):
    """Voronoi cells with softly bent borders (voronoi() shreds them when they have to bend a lot). Distances to the two nearest points, cell map."""
    from scipy.spatial import cKDTree
    u, v = grid(n); u, v = (np.clip((q + spectral(n, seed + k, beta, 3, 60) * onde) % 1, 0, 1 - 1e-6) for k, q in ((1, u), (2, v))); d, i = cKDTree(np.random.default_rng(seed).random((nb, 2)), boxsize=(1, 1)).query(np.stack([u.ravel(), v.ravel()], 1), k=2, workers=2); return d.reshape(n, n, 2).astype(np.float32), i.reshape(n, n, 2)[..., 0]


# ------------------------------------------------------------------ walls and floors
def enduit(s, bas):
    """Earth and lime laid by hand over the rubble. bas: V is the height over the floor; oil soaked in to the shoulder, rubbed glossy by sacks and beasts, splashes above."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; a, b, g_ = champ(n, s + 1, 2.4, 1), champ(n, s + 2, 1.7, 6), spectral(n, s + 3, .9, 90); main = spectral(n, s + 4, 2.5, 5, 60, (.5, 1)); dome = champ(n, s + 5, 2.8, 3, 24)
    nu, rim = ecailles(n, s + 6, .30 + .14 * a); nu, rim = blur(nu, 1.1), blur(rim, .8); terre = mix(rgb(132, 104, 72), rgb(98, 76, 52), b) * (1 + g_ * .06)[..., None]; pa = brins(n, s + 7, 1500, .024, .0013, 2.0) * (.35 + .65 * nu)
    c = mix(rgb(176, 160, 128), rgb(138, 120, 92), a * .6 + b * .4) * (.90 + .07 * main * .5 + g_ * .035)[..., None]; c = mix(c, rgb(112, 92, 66), smooth(1 - dome, .55, .95) * .40); c = mix(c, terre, nu); c = mix(c, rgb(168, 138, 88), pa * .55)
    vo = coulures(n, s + 8, 70, 2.0, .16, .30); c = mix(c, rgb(74, 58, 40), vo * .50); su = smooth(champ(n, s + 9, 2.3, 1) * .75 + champ(n, s + 10, 1.4, 14, None, (.30, 1)) * .25, .48, .92); c = mix(c, rgb(38, 31, 25), su * .42)
    crq = cracks(n, 30, s + 11, .0009, .02, .55); fin = cracks(n, 800, s + 12, .0006, .005, .32) * (1 - nu); f = np.clip(crq + fin * .5, 0, 1); ro = .90 + nu * .04 - su * .06; h = dome * .0052 + main * .00040 + b * .0006 - nu * .0022 + rim * .0009 + pa * .0005 + g_ * .00007 - crq * .0032 - fin * .0004
    if bas:
        w = champ(n, s + 20, 2.2, 1) - .5; w2 = champ(n, s + 21, 1.6, 8) - .5; ligne = 1.18 + w * .62 + w2 * .22; gras = smooth(ligne - z, -.04, .34); cou = coulures(n, s + 22, 90, 2.6, .20, 0) * smooth(1.75 - z, 0, .5); tache = smooth(champ(n, s + 23, 1.7, 9), .72, .84) * smooth(1.85 - z, 0, .4)
        gi = np.zeros((n, n), np.float32); d, i = voronoi(n, 2600, s + 24, 1, wobble=.0010); r = alea(2600, 3, s + 25, i); gi = (r[..., 0] < .34 * smooth(1.9 - z, .1, 1.2)) * (1 - smooth(d[..., 0] * 2.0, .002 + .010 * r[..., 1] ** 3, .004 + .013 * r[..., 1] ** 3)); huile = np.clip(np.maximum.reduce([gras * (.72 + .28 * b), cou * .85, tache * .55, gi * .8]), 0, 1)
        frot = smooth(1 - np.abs(z - .92 - w * .3) / .55, .1, .9) * smooth(champ(n, s + 26, 2.0, 3), .30, .70) * gras; c = mix(c, c * rgb(118, 82, 46)[None, None] * 1.02, huile * .92); c = mix(c, rgb(26, 19, 13), smooth(huile, .55, 1) * (.42 + .30 * smooth(1 - dome, .4, .9))); c = mix(c, rgb(92, 66, 40), frot * dome * .34)
        croute = smooth(.34 + w * .30 - z, 0, .22); cg = champ(n, s + 27, 1.3, 40); c = mix(c, mix(rgb(38, 26, 22), rgb(62, 44, 32), cg), croute * .80); h = h + croute * cg * .0030 + gi * .0003; f = f * (1 - .6 * croute); ro = ro - huile * .34 - frot * .20 + croute * .22 * (cg - .3); h = h - blur(h - blur(h, 6), 1) * (frot * .7)
    return mix(c, rgb(28, 21, 15), f * .85), h, np.clip(ro, .26, .95)


@mat(2.0, "nouvelle matière : murs du moulin, de 0 à 1,9 m (V = hauteur), noircis par l'huile ; image deux fois plus large que haute : 4 m sur 2 m", 2048)
def moulin_mur():
    """Two different stretches of wall side by side, melted into each other: the oil line does not come back before four metres. The top joins moulin_haut."""
    n = 2048; A, B, H = enduit(14000, True), enduit(15300, True), enduit(14000, False); u, v = grid(n); z = (1 - v) * 2.0; w = (champ(n, 15390, 2.0, 5) - .5) * .5; k = smooth(1.74 - z + w * .3, -.08, .08) * smooth(np.minimum(u, 1 - u) + w * .06, .015, .060)      # share of B in the right half
    f = lambda q, a, b: q[..., None] * b + (1 - q[..., None]) * a if a.ndim == 3 else q * b + (1 - q) * a; F_ = [np.concatenate([f(1 - smooth(1.86 - z, 0, .10), a, np.asarray(h)), f(k, f(1 - smooth(1.86 - z, 0, .10), a, np.asarray(h)), b)], 1) for a, b, h in zip(A, B, H)]; save("moulin_mur", F_[0], assagir(F_[1].astype(np.float32), 2.0), F_[2], size=4.0, ao_k=.8)


@mat(2.0, "nouvelle matière : murs du moulin, plus haut (même dessin, sans huile)", 2048)
def moulin_haut():
    c, h, ro = enduit(14000, False); save("moulin_haut", c, h, ro, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : sol du moulin, terre et grignons tassés, gras", 2048)
def moulin_sol():
    """Floor made of earth, pomace and oil, beaten by sixty winters of feet and hooves: black crust, ground olive stones, shiny where people stood."""
    n = 2048; s = 14100; a, b, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), spectral(n, s + 2, .9, 90); fo = champ(n, s + 3, 2.2, 2); c = mix(rgb(86, 64, 44), rgb(52, 38, 28), a) * (.82 + .32 * b + g_ * .06)[..., None]; gras = smooth(fo + (b - .5) * .30, .34, .72); c = mix(c, rgb(31, 23, 17), gras * .72); bo = blur(champ(n, s + 4, 2.0, 5, 60), 2); h = bo * .0065 + b * .0012 + g_ * .00012
    d, i = voronoi(n, 42000, s + 5, 1, wobble=.0009); r = alea(42000, 4, s + 6, i); R_ = .0016 + .0024 * r[..., 1]; k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < .24 + .34 * smooth(champ(n, s + 7, 2.0, 3), .5, .8)) * smooth(k, .08, .4); c = mix(c, mix(rgb(132, 98, 62), rgb(82, 56, 36), r[..., 2]) * (.7 + .5 * r[..., 3])[..., None], q * .72); h = h + q * np.sqrt(k) * R_ * .40      # crushed stones of olives
    d, i = voronoi(n, 700, s + 8, 1, wobble=.002); r = alea(700, 4, s + 9, i); R_ = .006 + .010 * r[..., 1]; k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < .30) * smooth(k, .05, .3); c = mix(c, mix(rgb(118, 106, 88), rgb(84, 74, 62), r[..., 2]), q * (.80 - .45 * gras)); h = h + q * np.sqrt(k) * R_ * .34
    po = smooth(champ(n, s + 10, 2.3, 2), .56, .82); pl = smooth(champ(n, s + 11, 2.5, 1), .30, .55); pol = po * pl; crq = cracks(n, 150, s + 12, .0011, .012, .55) * (1 - pol); fin = cracks(n, 1500, s + 13, .0008, .006, .35) * (1 - pol); pa = brins(n, s + 14, 900, .030, .0014, 2.0); c = mix(c, rgb(128, 100, 62), pa * .55 * (1 - .5 * gras)); c = mix(c, rgb(16, 12, 9), np.clip(crq + fin * .4, 0, 1) * .9); c = mix(c, rgb(64, 45, 30), pol * smooth(bo, .5, .9) * .45)
    save("moulin_sol", c, h - crq * .0034 - fin * .0008 + pa * .0005, np.clip(.84 - gras * .26 - pol * .26 + q * .1 + g_ * .02, .24, .95), size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : aire devant le moulin, terre tachée de grignons", 2048)
def moulin_aire():
    """The yard where the cakes were shaken out: grey earth and gravel, black fans of pomace, grass roots, wheel ruts filled in."""
    n = 2048; s = 14200; a, b, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), spectral(n, s + 2, .9, 90); c = mix(rgb(126, 106, 80), rgb(92, 76, 58), a) * (.82 + .30 * b + g_ * .06)[..., None]; h = blur(b, 8) * .009 + blur(b, 2.5) * .0014 + g_ * .00014
    for nb, p, r0, k_ in ((700, .55, .0100, 1), (5200, .46, .0044, 2), (30000, .40, .0019, 3)):
        d, i = voronoi(n, nb, s + 10 + k_, 1, wobble=.0016); r = alea(nb, 4, s + 20 + k_, i); R_ = r0 * (.5 + r[..., 1]); k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < p) * smooth(k, .05, .30); col = np.stack([rgb(142, 132, 116), rgb(112, 102, 90), rgb(152, 138, 112), rgb(104, 92, 80)])[(r[..., 2] * 3.999).astype(int)] * (.85 + .25 * r[..., 3])[..., None]; c = mix(c, col, q * .9); h = h + q * np.sqrt(k) * R_ * .5
    m = smooth(champ(n, s + 30, 2.3, 1) + (b - .5) * .25, .46, .70); gr = champ(n, s + 31, 1.1, 60); c = mix(c, mix(rgb(34, 25, 20), rgb(66, 47, 34), gr), m * .84); h = h * (1 - .3 * m) + m * gr * .0022; pa = brins(n, s + 32, 900, .034, .0014, 2.0); c = mix(c, rgb(146, 122, 76), pa * .6); br = brins(n, s + 33, 260, .05, .0024, 2.0); c = mix(c, rgb(60, 48, 36), br * .8)
    f = cracks(n, 110, s + 34, .0011, .010, .5); c = mix(c, rgb(40, 30, 22), f * .7); hu = smooth(champ(n, s + 35, 2.5, 1), .60, .86); c = c * (1 - .30 * hu)[..., None]; save("moulin_aire", c, h + pa * .0006 + br * .0012 - f * .0028, .92 - hu * .24 - m * .10, size=2.0, ao_k=.8)


# ------------------------------------------------------------------ stone, wood, leather
@mat(1.0, "nouvelle matière : pierre du moulin, imbibée d'huile (bassin, table du pressoir)", 2048)
def pierre_moulin():
    """Hard limestone dressed with a point, then oiled by every harvest: amber skin, black paste in every pit, tool strokes worn away on the high parts, a few shells."""
    n = 2048; s = 14300; a, b, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 6), spectral(n, s + 2, .9, 100); d, i = voronoi(n, 2600, s + 3, 2, wobble=.006); r = alea(2600, 4, s + 4, i); u, v = grid(n); an = .7 + (r[..., 0] - .5) * .9; t = np.sin((u * np.cos(an) + v * np.sin(an)) * 2 * np.pi * 95 + r[..., 1] * 6.28 + spectral(n, s + 5, 2, 6, 60) * .22); us = smooth(champ(n, s + 6, 2.2, 2), .30, .60); trait = blur(np.clip(t, 0, 1) ** 1.5 * (r[..., 2] > .62) * (.3 + .7 * r[..., 3]), 1.0) * (1 - us)
    dp, ip = voronoi(n, 15000, s + 7, 1, wobble=.0007); rp = alea(15000, 2, s + 8, ip); tr = blur((rp[..., 0] > .55) * (1 - smooth(dp[..., 0] * (1 + .5 * (champ(n, s + 15, 2.0, 60, 260) - .5)), .0004 + .0022 * rp[..., 1] ** 3, .0013 + .0034 * rp[..., 1] ** 3)), .7) * (.35 + .65 * champ(n, s + 16, 1.8, 4)); eclat = smooth(champ(n, s + 9, 2.1, 7, 90), .72, .78) * (1 - us * .5)
    h = b * .0030 + champ(n, s + 10, 1.8, 20, 200) * .0012 - trait * .0010 - tr * .0022 - eclat * .0022 + g_ * .00007; creux = np.clip((blur(h, 14) - h) * 700, 0, 1); c = mix(rgb(142, 132, 112), rgb(98, 89, 73), a * .55 + b * .45) * (1 + g_ * .045)[..., None]; hu = smooth(champ(n, s + 11, 2.4, 1) * .7 + b * .3, .20, .72); c = mix(c, c * rgb(188, 162, 124)[None, None] * .86, hu * .85); c = mix(c, rgb(58, 45, 33), hu * .46 * (1 - us * .6)); c = mix(c, rgb(26, 19, 14), np.clip(creux * .50 + tr * .78 + trait * .20, 0, 1)); c = mix(c, rgb(150, 136, 110), us * smooth(h, .0020, .0040) * .30)
    dc, ic = voronoi(n, 46, s + 12, 1, wobble=.02); rc = alea(46, 2, s + 13, ic); co = np.exp(-((dc[..., 0] * 1.0 - .012 - .010 * rc[..., 1]) / .0016) ** 2) * (rc[..., 0] > .5) * us; c = mix(c, rgb(190, 172, 134), co * .45); lig = cracks(n, 9, s + 14, .0009, .03, .6); c = mix(c, rgb(34, 25, 18), lig * .8)
    releve("pierre_moulin", h - lig * .002); save("pierre_moulin", c, h - lig * .002 + co * .0002, np.clip(.72 - hu * .24 - us * .20 + creux * .20, .24, .9), size=1.0, ao_k=.8)


@mat(1.32, "nouvelle matière : flanc de la meule (disque posé une fois, centre au milieu)", 2048, True)
def meule_flanc():
    """Side of the runner stone: rings scored by grit, oil climbing from the rim, a mason's cross, a repair of iron and lead, cracks from the eye."""
    n = 2048; s = 14400; u, v = grid(n); x, y = (u - .5) * 1.32, (.5 - v) * 1.32; r_ = np.hypot(x, y); th = np.arctan2(y, x); a, b, g_ = champ(n, s, 2.4, 2), champ(n, s + 1, 1.7, 9), spectral(n, s + 2, .9, 120); q = champ(n, s + 3, 2.0, 3)
    pr = np.random.default_rng(s + 4); k = 700; raie = np.interp(r_.ravel() * k / .66, np.arange(k + 1), blur(pr.random((1, k + 1)).astype(np.float32), 0.6)[0]).reshape(n, n); raie2 = np.interp(r_.ravel() * 90 / .66, np.arange(91), pr.random(91)).reshape(n, n); arc = smooth(champ(n, s + 5, 2.1, 3), .35, .65) * smooth(r_, .20, .34)
    d, i = voronoi(n, 15000, s + 6, 1, wobble=.0007); rp = alea(15000, 2, s + 7, i); tr = blur((rp[..., 0] > .50) * (1 - smooth(d[..., 0] * (1 + .5 * (champ(n, s + 15, 2.0, 60, 260) - .5)), .0004 + .0018 * rp[..., 1] ** 3, .0011 + .0028 * rp[..., 1] ** 3)), .7) * (.35 + .65 * champ(n, s + 16, 1.8, 4)); pic = np.sin((x * .8 + y * .6) * 2 * np.pi * 62 + spectral(n, s + 8, 2, 5, 50)) * (1 - arc) * smooth(q, .2, .5)
    h = b * .0026 + champ(n, s + 9, 1.8, 26, 240) * .0012 - (1 - raie) * arc * .00075 - raie2 * arc * .0010 + np.clip(pic, 0, 1) * .0007 - tr * .0024 + g_ * .00006; c = mix(rgb(150, 139, 118), rgb(106, 96, 78), a * .5 + b * .5) * (.92 + .10 * raie * arc + g_ * .04)[..., None]
    hu = smooth(r_ + (a - .5) * .16 + (b - .5) * .05, .34, .60); tache = smooth(champ(n, s + 10, 1.8, 5), .66, .82); hu = np.maximum(hu, tache * .55); ang = coulures(n, s + 11, 40, 2.4, .20, 0); c = mix(c, c * rgb(172, 142, 104)[None, None] * .80, np.maximum(hu, ang * .6) * .9); c = mix(c, rgb(30, 21, 15), smooth(r_ + (b - .5) * .05, .575, .625) * .72); c = mix(c, rgb(26, 19, 14), np.clip(tr * .9 + np.clip((blur(h, 14) - h) * 600, 0, 1) * .5, 0, 1))
    cr = np.zeros((n, n), np.float32)
    for t0, L, am in ((.55, .46, .05), (2.3, .30, .07), (3.95, .22, .05)):                      # cracks from the eye
        tt = t0 + am * np.sin(r_ * 30 + t0) + .03 * np.sin(r_ * 80); dd = np.abs((th - tt + np.pi) % (2 * np.pi) - np.pi) * r_; cr = np.maximum(cr, (1 - smooth(dd, .0006, .0020)) * (r_ > .10) * (1 - smooth(r_, L * .7, L)))
    gx, gy = x + .20, y - .25; cx = np.maximum((np.abs(gx) < .034) * np.exp(-(gy / .0032) ** 2), (np.abs(gy) < .034) * np.exp(-(gx / .0032) ** 2)); cx = np.maximum(cx, np.exp(-((np.hypot(gx, gy) - .050) / .0032) ** 2)); cx = cx * (.5 + .5 * b); c = mix(c, rgb(38, 28, 20), np.clip(cr * .9 + cx * .62, 0, 1))
    save("meule_flanc", c, h - cr * .0040 - cx * .0026, np.clip(.76 - hu * .30 - arc * .06 + tr * .15, .26, .9), size=1.32, ao_k=.8)


@mat(.24, "nouvelle matière : tranche des scourtins, tresse d'alfa trempée d'huile et de pâte", 1024)
def tresse_huile():
    """Edge of a press mat: a flat braid of esparto, U along the edge. Black with oil in the hollows, straw showing only where a strand has been rubbed."""
    n = 1024; s = 14650; u, v = grid(n); T = .24; k = 20; m = 10                # k strands crossing along U, m rows across V
    H = np.zeros((n, n), np.float32); I = np.zeros((n, n), np.float32); g_ = spectral(n, s, .9, 90)
    for sens in (1, -1):
        q = u * k + sens * v * m; j = np.floor(q); f = q - j; dessus = np.cos(2 * np.pi * (u * k * .5 - sens * v * m * .5 + .25 * (1 - sens))) * .5 + .5; pr = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)) * (.45 + .55 * dessus); H, I = np.where(pr > H, pr, H), np.where(pr > H, j % (k * 1) * 2 + (sens > 0) + 7, I)
        fib = np.sin((q * 7 + spectral(n, s + 2 + sens, 1.6, 6, 60) * .35) * 2 * np.pi) * .5 + .5; H = H - .10 * fib * (pr >= H - 1e-6)
    r = alea(200, 3, s + 5, I.astype(int)); a, b = champ(n, s + 6, 2.0, 2), champ(n, s + 7, 1.6, 9); c = mix(rgb(70, 52, 33), rgb(40, 29, 20), np.clip(r[..., 0] * .6 + a * .5, 0, 1)) * (1 + g_ * .05)[..., None]; use = smooth(H, .78, .98) * smooth(r[..., 1] * .5 + b * .5, .50, .74); c = mix(c, rgb(128, 101, 64), use * .62); c = mix(c, rgb(17, 12, 9), (1 - smooth(H, .10, .55)) * .92); pa = smooth(champ(n, s + 8, 1.9, 5, 120), .56, .68); c = mix(c, rgb(46, 27, 26), pa * .85)
    h = H * .0020 + g_ * .00004; h = h * (1 - pa * .55) + pa * (.0016 + .0006 * champ(n, s + 9, 1.6, 20, 200)); save("tresse_huile", c, h, np.clip(.52 - pa * .14 + use * .24 + (1 - H) * .10, .28, .9), size=T, ao_k=.9)


@mat(1.0, "nouvelle matière : bois du moulin et du pressoir, imbibé d'huile", 2048)
def bois_huile():
    """Olive and oak wood that drank oil for a century, V along the grain: near black in the checks, honey where hands polish it, axe facets."""
    n = 2048; s = 14500; hi, fib, fib2, kn, ck, dk, fe, lv = fil(n, s, 22, [(.22, .30, .020), (.71, .78, .028), (.55, .12, .013)], 34, .55, .25); a, b = champ(n, s + 1, 2.4, 1, None, (1, .4)), champ(n, s + 2, 1.7, 6, None, (1, .35)); fa = champ(n, s + 3, 2.3, 6, 44, (1, .5)); g_ = spectral(n, s + 4, .9, 100)
    c = mix(rgb(112, 88, 64), rgb(50, 37, 27), np.clip(hi * .86 + fib * .11 + fib2 * .05 + .06, 0, 1)) * (.93 + .12 * fa + g_ * .03 + fib * .035)[..., None]; hu = smooth(a * .6 + b * .4, .22, .78); c = mix(c, c * rgb(152, 128, 104)[None, None], hu * .75); lu = smooth(champ(n, s + 5, 2.2, 1, None, (1, .5)), .46, .76) * smooth(fa, .40, .80); c = mix(c, c * 1.35 + .02, lu * .55); c = mix(c, rgb(58, 36, 22), kn * .55); c = mix(c, rgb(15, 10, 7), np.clip(fe * 1.0 + np.clip(-fib2, 0, 2) * .10, 0, 1)); cr = smooth(champ(n, s + 6, 1.8, 5), .70, .86) * (1 - lu); c = mix(c, rgb(34, 24, 18), cr * .60)
    h = fa * .0040 + hi * .00030 + fib * .00006 + lv * .0005 - fe * .0052 + kn * .0010 + cr * champ(n, s + 7, 1.2, 60) * .0010; save("bois_huile", c, h, np.clip(.66 - hu * .16 - lu * .24 + fe * .2 + cr * .16, .22, .9), size=1.0, ao_k=.8)


@mat(.40, "nouvelle matière : cuir de harnais, sec et craquelé", 1024)
def cuir_harnais():
    """Harness leather nobody greased again: the grain has split into plates, salt of old sweat, hair of the mule caught in the cracks."""
    n = 1024; s = 14600; d, i = voronoi(n, 5200, s, 2, stretch=(1, .6), wobble=.006); r = alea(5200, 2, s + 1, i); jo = 1 - smooth(d[..., 1] - d[..., 0], .0006, .0040); a, b, g_ = champ(n, s + 2, 2.2, 2), champ(n, s + 3, 1.6, 9), spectral(n, s + 4, .9, 80); gr = cracks(n, 90, s + 5, .0028, .02, .6); us = smooth(a, .52, .82); c = mix(rgb(66, 40, 24), rgb(38, 24, 16), b) * (.86 + .22 * r[..., 0] + g_ * .04)[..., None]; c = mix(c, rgb(122, 84, 52), us * .52); c = mix(c, rgb(20, 13, 9), np.clip(jo * .55 + gr * .9, 0, 1)); se = smooth(champ(n, s + 6, 1.5, 7), .70, .90); c = mix(c, rgb(150, 138, 118), se * .30)
    p = brins(n, s + 7, 90, .020, .0004, .40); c = mix(c, rgb(120, 104, 82), p * .6); save("cuir_harnais", c, r[..., 1] * .00022 - jo * .00035 - gr * .0014 + g_ * .00004 + p * .0001, .62 + jo * .1 + se * .2 - us * .14, size=.40, ao_k=.8)


@mat(.50, "nouvelle matière : peau de mulet desséchée, poil ras", 1024)
def peau_mulet():
    """Hide dried on the bones: short coat lying one way, bald patches like parchment, tide marks, folds."""
    n = 1024; s = 14650; a, b = champ(n, s, 2.3, 1), champ(n, s + 1, 1.7, 6); w = spectral(n, s + 2, 2.4, 2, 12) * 5; f = warp(spectral(n, s + 3, .9, 40, None, (1, .10)), w, w * 0); f2 = warp(spectral(n, s + 4, 1.0, 14, 160, (1, .12)), w, w * 0); nu = smooth(a + (b - .5) * .35, .56, .74); c = mix(rgb(74, 56, 42), rgb(46, 35, 27), b) * (1 + f * .16 + f2 * .10)[..., None]; pc = mix(rgb(128, 98, 64), rgb(78, 56, 38), b) * (1 + spectral(n, s + 5, .9, 60) * .03)[..., None]; c = mix(c, pc, nu); bord = np.exp(-((a + (b - .5) * .35 - .60) / .030) ** 2); c = mix(c, rgb(44, 30, 21), bord * .5); pl = np.clip(1 - np.abs(spectral(n, s + 6, 2.6, 2, 16, (1, .4))) / .20, 0, 1); cr = cracks(n, 60, s + 7, .0020, .02, .5) * nu; c = mix(c, rgb(30, 20, 14), np.clip(cr + pl * .25, 0, 1)); save("peau_mulet", c, f * .00022 * (1 - nu) + f2 * .0002 * (1 - nu) + pl * .0018 - cr * .0012 + b * .0006, .84 - nu * .26, size=.50, ao_k=.8)


# ------------------------------------------------------------------ olives, paste, oil
def poser_grains(n, seed, nb, taille, tons, lon, large, haut, forme=2.3, rides=.0):
    """Olives, whole or half crushed, one by one, the highest laid last. Returns colour, height, id, random per grain."""
    r = np.random.default_rng(seed); Z = np.full((n, n), -1., np.float32); C = np.zeros((n, n, 3), np.float32); I = np.zeros((n, n), np.int32); k = n / taille; pal = np.array([q[0] for q in tons], np.float32); p = np.array([q[1] for q in tons], float); T = pal[r.choice(len(tons), nb, p=p / p.sum())]; al = r.random((nb, 7)).astype(np.float32); al = al[np.argsort(al[:, 5])]
    for g in range(nb):
        l, w = lon * k / 2 * (.80 + .40 * al[g, 0]), large * k / 2 * (.82 + .36 * al[g, 1]); a = al[g, 2] * 6.2832; x, y = r.random(2) * n; m = int(max(l, w) * 1.2) + 2; ox, oy = int(x), int(y); Y, X = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32); X -= x - ox; Y -= y - oy; s, t = (X * math.cos(a) + Y * math.sin(a)) / l, (Y * math.cos(a) - X * math.sin(a)) / w; q = np.abs(s) ** forme + np.abs(t) ** 2; dd = q < 1
        dome = np.sqrt(np.clip(1 - q, 0, 1)); ri = np.sin(t * 9 + np.sin(s * 5 + al[g, 6] * 9) * 1.6 + al[g, 3] * 6) * np.sin(s * 6 + al[g, 4] * 6 + t * 2); z = al[g, 5] * haut + large * .5 * dome + rides * ri * dome * al[g, 6] + s * (al[g, 3] - .5) * large * .25; f = (.52 + .48 * dome) * (.90 + .14 * rides / max(rides, 1e-9) * ri * al[g, 6]) if rides else (.52 + .48 * dome); c = T[g] * (np.asarray(f) * (.82 + .36 * al[g, 1]))[..., None]
        ix, iy = (np.arange(-m, m + 1) + ox) % n, (np.arange(-m, m + 1) + oy) % n; G = np.ix_(iy, ix); q = Z[G]; q[dd] = z[dd]; Z[G] = q; q = C[G]; q[dd] = c[dd]; C[G] = q; q = I[G]; q[dd] = g + 1; I[G] = q
    Z = np.maximum(Z, 0); om = np.clip((blur(Z, 7) - Z) / (large * .55), 0, 1); return C * (1 - .62 * om)[..., None], Z, I, al


OLIVES = [(rgb(36, 27, 30), 6), (rgb(54, 34, 36), 3.4), (rgb(70, 46, 36), 2.4), (rgb(74, 62, 40), .7), (rgb(92, 70, 48), .9)]


@mat(.42, "nouvelle matière : olives ridées en tas (cases du moulin)", 2048)
def olives_tas():
    """Olives forgotten in their bin: shrivelled, dull, grey bloom, white mould in threads, long dry leaves and twigs."""
    n = 2048; s = 14700; C, Z, I, al = poser_grains(n, s, 2700, .42, OLIVES, .0205, .0145, .016, 2.2, .0015); b, g_ = champ(n, s + 1, 1.8, 5), spectral(n, s + 2, .9, 90); C = C * (1 + g_ * .05)[..., None]; pr = smooth(b, .40, .78) * smooth(champ(n, s + 3, 1.2, 40), .35, .7); C = mix(C, rgb(104, 98, 98), pr * .30); mo = smooth(champ(n, s + 4, 2.2, 3), .68, .88); fl = smooth(np.clip(1 - np.abs(spectral(n, s + 5, 1.6, 30, 400)) / .30, 0, 1), .3, .9); C = mix(C, rgb(166, 162, 150), mo * (.18 + .50 * fl)); h = Z + mo * fl * .0006
    CF, ZF, IF, af = poser_grains(n, s + 6, 44, .42, [(rgb(66, 54, 36), 3), (rgb(52, 40, 29), 3), (rgb(88, 84, 68), 1)], .054, .0092, .006, 1.35); d = IF > 0; C = np.where(d[..., None], CF * 1.1, C); h = np.where(d, np.maximum(h, .016) + ZF, h); br = brins(n, s + 7, 34, .050, .0016, .42); C = mix(C, rgb(66, 50, 36), br); releve("olives_tas", Z); save("olives_tas", C, h + br * .0014, .64 + pr * .16 + mo * .22 + d * .14, size=.42, ao_k=.9)


@mat(.60, "nouvelle matière : pâte d'olive sèche au fond du bassin", 2048)
def pate_olive():
    """Crushed paste that dried where it was: plum black, cracked into curling plates, broken stones, a film of oil still wet in places."""
    n = 2048; s = 14750; a, b, g_ = champ(n, s, 2.3, 1), champ(n, s + 1, 1.7, 7), spectral(n, s + 2, .9, 90); d, i = cellules(n, 150, s + 3, .010); r = alea(150, 3, s + 4, i); e = (d[..., 1] - d[..., 0]) * .60; hum = smooth(champ(n, s + 5, 2.4, 1), .66, .80); large = .0016 + .0042 * champ(n, s + 9, 2.0, 2); fe = (1 - smooth(e, large * .45, large)) * (1 - hum); rel = np.exp(-np.clip(e - large, 0, 1) / .0065) * (1 - fe) * (1 - hum) * (.3 + .7 * r[..., 1]); d2, i2 = cellules(n, 1300, s + 6, .003); f2 = (1 - smooth((d2[..., 1] - d2[..., 0]) * .60, .0004, .0013)) * (1 - hum) * smooth(b, .40, .55)
    dn, i_ = voronoi(n, 15000, s + 7, 1, wobble=.0004); rn = alea(15000, 4, s + 8, i_); R_ = .0011 + .0024 * rn[..., 1]; k = np.clip(1 - (dn[..., 0] * .60 / R_) ** 2, 0, 1); no = (rn[..., 0] < .30) * smooth(k, .05, .5) * (1 - fe); c = mix(rgb(74, 52, 46), rgb(46, 33, 30), a * .5 + b * .5) * (.80 + .34 * r[..., 0] + g_ * .07)[..., None]; c = mix(c, mix(rgb(142, 112, 76), rgb(92, 66, 46), rn[..., 2]) * (.7 + .5 * rn[..., 3])[..., None], no * .74); c = mix(c, rgb(122, 98, 82), rel * .42); c = mix(c, rgb(9, 7, 6), np.clip(fe * .97 + f2 * .75, 0, 1)); c = c * (1 - .45 * hum)[..., None]
    save("pate_olive", c, b * .0030 + rel * .0042 + no * np.sqrt(k) * R_ * .5 + g_ * .00015 - fe * .0085 - f2 * .0020, np.clip(.84 - hum * .64 + fe * .1, .14, .95), size=.60, ao_k=.9)


@mat(.40, "nouvelle matière : grignons (marc d'olive), tas et sol", 2048)
def grignons():
    """Pomace: shards of olive stones with sharp edges, skins, black meal between them; dried pale on top, pieces of cake that kept together."""
    n = 2048; s = 14800; a, b, g_ = champ(n, s + 1, 2.2, 2), champ(n, s + 2, 1.5, 12), spectral(n, s + 3, .8, 120); C = mix(rgb(62, 44, 33), rgb(36, 26, 21), b) * (.82 + g_ * .16 + .22 * b)[..., None]; h = b * .0016 + g_ * .00028; u, v = grid(n)
    for q, (nb, part, ep) in enumerate(((52000, .34, .0009), (20000, .30, .0017), (7000, .24, .0028))):      # shards: cells of a mosaic, each tilted its own way, small ones first
        d, i = voronoi(n, nb, s + 10 + q, 2, wobble=.0006); r = alea(nb, 7, s + 20 + q, i); e = (d[..., 1] - d[..., 0]) * .40; w = .40 / math.sqrt(nb); bo = smooth(e, w * .10, w * .22); m = (r[..., 0] < part * (1.35 - .8 * smooth(a, .45, .75))) * bo; an = r[..., 1] * 6.2832; pente = (np.cos(an) * np.sin(u * 2 * np.pi * .40 / w * .16 + r[..., 2] * 6) + np.sin(an) * np.sin(v * 2 * np.pi * .40 / w * .16 + r[..., 3] * 6)); z = ep * (.7 + .5 * r[..., 4] + .28 * pente); pal = np.stack([rgb(120, 88, 56), rgb(84, 58, 39), rgb(56, 38, 30), rgb(150, 118, 78), rgb(44, 28, 30)])[(r[..., 5] * 4.999).astype(int)]
        ombre = 1 - .45 * np.clip(blur(m, 5) - m, 0, 1); C = C * ombre[..., None]; C = mix(C, pal * (.74 + .34 * r[..., 6] + .10 * pente + g_ * .05)[..., None], m * .96); h = h * (1 - m) + (h + z) * m
    ga = smooth(a + (b - .5) * .3, .66, .74); C = mix(C, rgb(92, 72, 54) * (.8 + .3 * b)[..., None], ga * .35); C = mix(C, rgb(138, 128, 110), smooth(champ(n, s + 4, 1.6, 6), .74, .94) * .28); releve("grignons", h); save("grignons", C, h, .90 - .05 * ga, size=.40, ao_k=.9)


def disque(nom, s, cheveux):
    """Press mat, seen flat: a flat plait of esparto sewn in a spiral, a hole in the middle, soaked and crushed. cheveux: woven of hair."""
    n = 2048; T = .68; u, v = grid(n); x, y = (u - .5) * T, (.5 - v) * T; r_ = np.hypot(x, y) + spectral(n, s, 2.6, 2, 9) * .0016; th = np.arctan2(y, x); pas = .0165; ph = r_ / pas - th / (2 * np.pi); k = np.floor(ph); f = ph - k; lon = th * np.maximum(k, 1) * pas + k * 7.1; a, b, g_ = champ(n, s + 1, 2.2, 2), champ(n, s + 2, 1.6, 9), spectral(n, s + 3, .9, 100)
    p = lon / .0145; q = p % 1; br_ = (p.astype(int) % 2 == 0); biais = (f - .5) * (1.1 * np.where(br_, 1, -1)) + q; bb = biais % 1; to = np.sqrt(np.clip(1 - (bb * 2 - 1) ** 2, 0, 1)); mou = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)); fibre = .5 + .5 * np.sin(bb * 2 * np.pi * (9 if cheveux else 4) + k * 2.1 + f * 3); fi = spectral(n, s + 4, .9, 120); cou = (np.abs((lon / .034) % 1 - .5) < .055) * smooth(np.abs(f - .5), .30, .42)
    if cheveux:
        id_ = (np.floor(biais) + np.floor(p) * 3 + k * 911).astype(int); ton = np.random.default_rng(s + 5).random(4096).astype(np.float32)[id_ % 4096]; brin = np.random.default_rng(s + 6).random(8192).astype(np.float32)[(np.floor(bb * 26) + id_ * 31).astype(int) % 8192]; c = mix(rgb(34, 27, 23), rgb(58, 45, 35), ton); c = mix(c, rgb(112, 106, 97), (smooth(ton, .80, .90) * .55 + .30) * (brin > .74)); c = mix(c, rgb(84, 44, 27), smooth(ton, .10, .05) * .6 * (brin > .35)); c = c * (.40 + .56 * to * mou + .20 * brin + fi * .04)[..., None]
    else:
        c = mix(rgb(138, 108, 64), rgb(98, 72, 42), b) * (.42 + .50 * to * mou + .12 * fibre + fi * .05)[..., None]
    hu = smooth(a * .6 + b * .4 + r_ * .6, .30, .85); c = mix(c, c * rgb(140, 98, 64)[None, None] * .95, hu * (.75 if not cheveux else .25)); pa = smooth(champ(n, s + 6, 1.5, 8) + (1 - mou) * .22, .50, .74); gr = champ(n, s + 7, 1.0, 90); pate = mix(rgb(30, 21, 19), rgb(70, 48, 36), smooth(gr, .4, .9)); c = mix(c, pate, pa * (.80 if not cheveux else .34)); c = mix(c, rgb(85, 70, 51) if cheveux else rgb(108, 84, 50), cou * .55)
    h = to * mou * .0030 + mou * .0016 + (fibre if not cheveux else brin) * .0003 + fi * .00006 + cou * .0008; h = h * (1 - pa * .55) + pa * (.0020 + gr * .0012); al = smooth(r_, .040, .042) * (1 - smooth(r_, .322, .326)); save(nom, c, h, np.clip(.80 - hu * .26 + pa * .10, .3, .95), size=T, ao_k=1.0)


@mat(.68, "nouvelle matière : scourtin d'alfa (disque posé une fois, centre au milieu)", 2048, True)
def scourtin():
    disque("scourtin", 14850, False)


@mat(.68, "nouvelle matière : scourtin tressé en cheveux (même disque)", 2048, True)
def scourtin_cheveux():
    disque("scourtin_cheveux", 14870, True)


@mat(1.0, "nouvelle matière : huile rance et eau noire dans les bacs", 1024)
def huile_rance():
    """What is left in the vats: old oil gone thick, amber where it is thin, a wrinkled skin, dust, a few drowned flies."""
    n = 1024; s = 14900; a, b = champ(n, s, 2.4, 1), champ(n, s + 1, 1.8, 5); pe = smooth(a + (b - .5) * .25, .50, .66); ri = np.clip(1 - np.abs(spectral(n, s + 2, 2.3, 8, 90)) / .25, 0, 1) * pe; po = smooth(champ(n, s + 3, 1.0, 50), .55, .9) * pe; c = mix(rgb(52, 35, 10), rgb(24, 16, 8), b); c = mix(c, rgb(96, 72, 30), pe * .50); c = mix(c, rgb(136, 116, 74), ri * .35 + po * .22); m = brins(n, s + 4, 26, .007, .0030, 1.0); c = mix(c, rgb(14, 11, 9), m); save("huile_rance", c, ri * .0007 + spectral(n, s + 5, 2.8, 2, 10) * .00012 + m * .0012, np.clip(.07 + pe * .26 + ri * .12 + po * .2 + m * .5, .05, .8), size=1.0, ao_k=0)


@mat(1.0, "nouvelle matière : huile fraîche (nappe, filet du pressoir)", 512)
def huile_neuve():
    """New oil in the light of a lamp: green gold, thick, bubbles at the edge."""
    n = 512; s = 14920; a = champ(n, s, 2.4, 1); d, i = voronoi(n, 900, s + 1, 1); r = alea(900, 2, s + 2, i); R_ = .0016 + .0030 * r[..., 1]; bu = (r[..., 0] > .88) * np.exp(-((d[..., 0] - R_) / .0007) ** 2); c = mix(rgb(72, 58, 9), rgb(44, 39, 6), a); c = mix(c, rgb(150, 128, 44), bu * .5); save("huile_neuve", c, spectral(n, s + 3, 2.8, 2, 10) * .00010 + bu * .0005, .045 + bu * .1, size=1.0, ao_k=0)


@mat(1.0, "nouvelle matière : jus rouge sombre (margines) qui sort avant l'huile", 512)
def jus_olive():
    """The water of the fruit comes first: dark red, froth at the edges. It is only olive water."""
    n = 512; s = 14930; a = champ(n, s, 2.4, 1); d, i = voronoi(n, 3000, s + 1, 1); r = alea(3000, 2, s + 2, i); R_ = .0010 + .0040 * r[..., 1] ** 2; ec = smooth(champ(n, s + 3, 2.2, 2), .62, .80); bu = (r[..., 0] > .30) * np.exp(-((d[..., 0] - R_) / .0007) ** 2) * ec; c = mix(rgb(40, 7, 9), rgb(22, 4, 6), a); c = mix(c, rgb(118, 56, 52), np.clip(ec * .35 + bu * .5, 0, 1)); save("jus_olive", c, spectral(n, s + 4, 2.8, 2, 10) * .00010 + bu * .0006, .05 + ec * .25, size=1.0, ao_k=0)


# ------------------------------------------------------------------ what people and beasts left
@mat(2.2, "nouvelle matière : piste de la meule, sabots et pieds nus (découpe ; U le long de la piste sur 2,2 m, V du mur vers le bassin sur 1,1 m)", 2048, True)
def empreintes_moulin():
    """The track round the basin: shod hooves going one way, worn into each other for sixty years, then a pair of bare feet, fresh, going the other way. U repeats."""
    n = 2048; s = 14950; k = 2; W, H_ = n * k, n * k; px, py = W / 2.2, H_ / 1.1; r = np.random.default_rng(s); vieux, neuf, fr_ = (Image.new("L", (W, H_), 0) for _ in range(3)); dv, dn, df = (ImageDraw.Draw(q) for q in (vieux, neuf, fr_))
    def poly(d, P, x, y, a, val, trou=None):
        c, s_ = math.cos(a), math.sin(a)
        for ox in (-2.2, 0, 2.2):
            d.polygon([((x + ox + p * c - q * s_) * px, (y + p * s_ + q * c) * py) for p, q in P], fill=val)
    def sabot(d, x, y, a, val):                                                # a mule's shoe: long, narrow, open at the heels, print of the frog. Toe towards +p
        ext = [(.062 * math.cos(t) * (1.12 if abs(t) < 1.2 else 1), .044 * math.sin(t)) for t in np.linspace(-2.3, 2.3, 22)]; inn = [(.040 * math.cos(t), .025 * math.sin(t)) for t in np.linspace(2.35, -2.35, 22)]; poly(d, ext + inn, x, y, a, val); poly(d, [(-.040, -.016), (.012, 0), (-.040, .016), (-.028, 0)], x, y, a, int(val * .7))
    for _ in range(150):                                                       # old hooves, all towards +U, the mule walks a narrow lane
        sabot(dv, r.uniform(0, 2.2), .56 + r.normal(0, .115), r.normal(0, .16), int(r.uniform(60, 190)))
    for x, y in ((.10, .50), (.52, .63), (.98, .49), (1.40, .64), (1.86, .50)):
        sabot(dv, x + r.normal(0, .02), y + r.normal(0, .02), r.normal(0, .08), 255)
    def pied(x, y, a, sg):
        E = lambda cx, cy, rx, ry, an=0.0: [(cx + rx * math.cos(t) * math.cos(an) - ry * math.sin(t) * math.sin(an), sg * (cy + rx * math.cos(t) * math.sin(an) + ry * math.sin(t) * math.cos(an))) for t in np.linspace(0, 2 * np.pi, 26)[:-1]]
        for e in (E(-.088, 0, .034, .026), E(-.070, .005, .034, .025), E(-.030, .016, .070, .020, .03), E(-.005, .013, .060, .025, -.02), E(.050, .003, .036, .037, -.30), E(.066, -.012, .026, .024), E(.030, .018, .045, .026, -.10)):
            poly(dn, e, x, y, a, 255)
        for cx, cy, q in ((.111, -.025, .0118), (.119, -.004, .0080), (.112, .0125, .0075), (.100, .0265, .0070), (.085, .0385, .0066)):
            poly(df, E(cx, cy, q * 1.45, q), x, y, a, 255)
    for i, (x, y) in enumerate(((2.02, .44), (1.58, .60), (1.12, .45), (.70, .61), (.24, .46))):      # bare feet, towards -U
        pied(x, y, np.pi + r.normal(0, .07), 1 if i % 2 else -1)
    a, b, g_ = champ(n, s + 1, 2.2, 2), champ(n, s + 2, 1.6, 9), spectral(n, s + 3, .9, 90); redu = lambda im, f: blur(np.asarray(im.resize((n, n), Image.BOX), np.float32) / 255, f); vi, ne, do = redu(vieux, 2.0), redu(neuf, 7.0), redu(fr_, 2.4)[::-1]; u, v = grid(n); v = 1 - v; vi, ne = vi[::-1], ne[::-1]      # V grows upwards
    cs = champ(n, s + 4, 1.7, 30, 300, (.5, 1)); vi = np.clip(vi * (.35 + 1.0 * champ(n, s + 5, 2.0, 5, 60, (.5, 1))) - .22 * smooth(cs, .45, .8), 0, 1); vi = blur(vi, 2.2); ne = smooth(ne + (cs - .5) * .16, .40, .58) * (.42 + .58 * smooth(ne, .5, 1.0)); ne = blur(np.maximum(ne, smooth(do + (cs - .5) * .20, .30, .62) * .85), 1.4) * (.62 + .38 * cs)      # the earth crumbles back into the prints; the heel and the ball press deepest
    voie = np.exp(-((v - .5) / .27) ** 4); bv = np.clip(blur(vi, 7) - vi, 0, 1); bn = np.clip(blur(ne, 8) - ne, 0, 1); c = mix(rgb(50, 37, 27), rgb(30, 22, 17), b) * (1 + g_ * .06)[..., None]; c = mix(c, rgb(20, 15, 12), smooth(vi, .2, .8) * .72); c = mix(c, rgb(96, 72, 50), smooth(bv, .08, .35) * .45); c = mix(c, rgb(24, 17, 13), smooth(ne, .1, .9) * .84); c = mix(c, rgb(116, 88, 60), smooth(bn, .08, .32) * .62)
    al = np.clip(voie * (.42 + .30 * b) + smooth(vi, .15, .6) * voie * .5 + smooth(ne, .25, .7) + smooth(bn, .06, .25) * .8, 0, 1) * smooth(v, .02, .16) * (1 - smooth(v, .84, .98)); h = b * .0012 + g_ * .0001 - smooth(vi, 0, 1) * .0050 + bv * .0070 - smooth(ne, 0, 1) * .0065 + bn * .0100; save("empreintes_moulin", c, h, np.clip(.70 - smooth(ne, .3, .9) * .34 - smooth(vi, .3, 1) * .10, .2, .9), size=1.5, ao_k=.7, alpha=al)


@mat(1.6, "nouvelle matière : comptes des familles au charbon et à la chaux (découpe, posée une fois)", 2048, True)
def comptes_moulin():
    """What each family brought, in strokes: one stroke a sack, a bar every five, the family's sign above its column. Fingers dipped in whitewash on the bare wall; charcoal over a band of thin limewash brushed there first, or nobody could read it. Rubbed out and begun again. The last column has far too many."""
    n = 2048; s = 14980; k = 2; m = n * k; r = np.random.default_rng(s); B, N_ = Image.new("L", (m, m), 0), Image.new("L", (m, m), 0); db, dn = ImageDraw.Draw(B), ImageDraw.Draw(N_); q = m / 1.6
    def trait(d, P, e, val=255):
        P = [np.array(p, float) for p in P]; L = sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:])); nb = max(8, int(L / .0025)); t = np.linspace(0, 1, nb); cum = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]) / L; X, Y = np.interp(t, cum, [p[0] for p in P]), np.interp(t, cum, [p[1] for p in P]); w = np.cumsum(r.normal(0, 1, nb)) * .00022; w2 = np.cumsum(r.normal(0, 1, nb)) * .00022
        for i in range(nb):
            ee = e * (.75 + .35 * math.sin(t[i] * 3.1) + r.uniform(-.12, .12)); x, y = (X[i] + w[i] - w[0]) * q, (Y[i] + w2[i]) * q; d.ellipse([x - ee * q, y - ee * q, x + ee * q, y + ee * q], fill=int(val * (1 - .35 * t[i]) * r.uniform(.85, 1)))
    def signe(d, i, x, y, e):
        S_ = [[[(-.03, .03), (0, -.03), (.03, .03), (-.03, .03)]], [[(-.03, -.03), (.03, .03)], [(.03, -.03), (-.03, .03)]], [[(0, -.035), (0, .035)], [(-.03, -.012), (.03, -.012)], [(-.02, .015), (.02, .015)]], [[(.03 * math.cos(t), .03 * math.sin(t)) for t in np.linspace(0, 6.4, 20)], [(0, -.004), (0, .004)]], [[(-.035, .02), (-.017, -.02), (0, .02), (.017, -.02), (.035, .02)]], [[(-.03, 0), (0, -.035), (.03, 0), (0, .035), (-.03, 0)], [(-.03, 0), (.03, 0)]], [[(.034 * math.cos(t) * (1 - .1 * t), .034 * math.sin(t) * (1 - .1 * t)) for t in np.linspace(0, 9, 34)]]]
        for P in S_[i]:
            trait(d, [(x + a, y + b) for a, b in P], e)
    X = (.14, .36, .58, .80, 1.02, 1.24, 1.46); nb = (17, 9, 23, 14, 6, 11, 74)
    for j, (x, c) in enumerate(zip(X, nb)):
        d, e = (db, .0058) if j % 2 == 0 and j < 6 else (dn, .0036); y = .16; signe(d, j, x, y - .055, e * .85); y += .04
        if j == 6:
            d, e = dn, .0030
        for g in range(math.ceil(c / 5)):
            col = 0 if j < 6 else 0; k_ = min(5, c - g * 5); yy = y + g * .085; larg = .021
            for t in range(min(4, k_)):
                a = x - .042 + t * larg + r.normal(0, .0016); trait(d, [(a, yy + r.normal(0, .003)), (a + r.normal(0, .004), yy + .060 + r.normal(0, .004))], e)
            if k_ == 5:
                trait(d, [(x - .056, yy + .050 + r.normal(0, .004)), (x + .036, yy + .008 + r.normal(0, .004))], e)
    for x, y in ((.60, .74), (.60, .82), (.16, .55)):                          # rubbed out with the flat of the hand
        for _ in range(9):
            trait(db, [(x - .07 + r.normal(0, .01), y + r.normal(0, .02)), (x + .07 + r.normal(0, .01), y + r.normal(0, .02))], .006, 60)
    lait = np.zeros((n, n), np.float32); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n * 1.6; fx, fy = spectral(n, s + 5, 1.5, 90, 900, (1, .03)), spectral(n, s + 6, 1.8, 3, 60)          # limewash: a few downward strokes side by side, dry at their ends
    for j, (x, c) in enumerate(zip(X, nb)):
        if j % 2 or j == 6:
            y1 = .20 + math.ceil(c / 5) * .085 + .035
            for t in range(4):
                xc, ya, yb = x - .054 + t * .033 + r.normal(0, .004), .055 + r.uniform(-.02, .015), y1 + r.uniform(-.03, .045); q_ = np.abs(xx - xc - .0035 * fy) / .0262; bo = (1 - smooth(q_ + fx * .10, .80, 1.05)) * smooth(yy + fy * .004, ya, ya + .02) * (1 - smooth(yy + fx * .020 + fy * .006, yb - .07, yb)); lait = np.maximum(lait, bo * (.62 + .14 * r.random() - .10 * np.clip(fx, -1, 2)))
    b, g_ = champ(n, s + 1, 1.4, 20), champ(n, s + 2, 1.0, 90); red = lambda im: blur(np.asarray(im.resize((n, n), Image.BOX), np.float32) / 255, .7); bl, no = red(B), red(N_); us = .35 + .65 * smooth(b * .5 + g_ * .5, .30, .58); bl, no = bl * us, no * (.62 + .38 * us); lait = np.clip(lait, 0, 1) * (.70 + .30 * smooth(b * .4 + g_ * .6, .25, .60)); c = mix(rgb(206, 196, 172), rgb(24, 20, 17), np.clip(no * 1.15, 0, 1) * (bl < .2)); save("comptes_moulin", c, (bl * .0008 + lait * .00022 + no * .0002) * (.6 + .4 * g_), .92, size=1.6, ao_k=0, alpha=np.clip(np.maximum.reduce([bl * 1.1, no, lait * .86]), 0, 1), etaler=.10)


@mat(.12, "nouvelle matière : bois de bout d'un poteau scié (un disque par image, cœur au milieu)", 512)
def bois_bout():
    """Sawn end of an old post, one disc to the sheet: rings round a heart that is never in the middle, rays, a long drying split and shorter ones, the saw's slant, a dark rim, dust in all of it."""
    n = 512; u, v = grid(n); w1, w2 = spectral(n, 7711, 2.6, 1, 9) * .012, spectral(n, 7712, 2.4, 5, 40) * .0013; x, y = u - .462, v - .545; a = np.arctan2(y, x); d = np.hypot(x, y); bord = np.hypot(u - .5, v - .5); d = d + w1 + w2 + .010 * np.sin(a * 3 + 1.1) * smooth(d, .05, .3)
    rk = np.random.default_rng(7713); pas = np.cumsum(rk.uniform(.011, .029, 40)); i = np.searchsorted(pas, d); lo = np.concatenate([[0], pas])[np.clip(i, 0, 39)]; f = np.clip((d - lo) / np.maximum(pas[np.clip(i, 0, 39)] - lo, 1e-4), 0, 1); tard = smooth(f, .45, .93) * (1 - smooth(f, .95, 1.0)); an = rk.random(41).astype(np.float32)[np.clip(i, 0, 40)]
    g = champ(n, 7714, 2.0, 2); g2 = champ(n, 7715, 1.2, 40); ray = np.clip(1 - np.abs(((a / (2 * np.pi) * 150 + 3 * w1 * 40) % 1) - .5) * 5, 0, 1) * smooth(d, .05, .15) * smooth(g2, .45, .75)
    fe = np.zeros((n, n), np.float32)
    for a0, r0, r1, l in ((.62, .0, .50, .0115), (2.75, .0, .29, .0060), (4.35, .02, .21, .0045), (5.35, .30, .62, .0070), (3.55, .36, .62, .0060), (1.75, .33, .62, .0050)):      # splits: from the heart outwards, or from the rim inwards
        k = x * np.cos(a0) + y * np.sin(a0); e = -x * np.sin(a0) + y * np.cos(a0) + w1 * .9 + w2 * 1.6; m = np.clip((k - r0) / (r1 - r0), 0, 1); la = l * (np.sin(np.pi * np.clip(m ** .75, .02, 1)) ** .8 if r0 < .1 else m ** .7) * (k > r0) * (k < r1 + .1); fe = np.maximum(fe, (1 - smooth(np.abs(e), la * .45, la + .0012)) * smooth(la, .0004, .0022))
    scie = .5 + .5 * np.sin((u * .94 + v * .34 + w1 * .5) * 2 * np.pi * 46); scie = scie * smooth(champ(n, 7716, 2.0, 3), .35, .75); ecorce = smooth(bord + w1 * .6, .455, .484)
    c = mix(rgb(150, 138, 118), rgb(104, 88, 68), tard * (.55 + .45 * an)); c = mix(c, rgb(120, 104, 84), ray * .35); c = c * (.80 + .30 * g + .10 * (g2 - .5))[..., None]; c = mix(c, rgb(74, 60, 45), np.exp(-(d / .022) ** 2) * .75); c = mix(c, c * .78, scie * .22); c = mix(c, rgb(70, 58, 45), ecorce * .75); c = mix(c, rgb(26, 21, 16), np.clip(fe, 0, 1) * .93)
    save("bois_bout", c, tard * .00035 - fe * .0030 - ray * .00012 - scie * .00018 + g2 * .00012 - ecorce * .0006, .92 - tard * .06, size=.12, ao_k=.8)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
