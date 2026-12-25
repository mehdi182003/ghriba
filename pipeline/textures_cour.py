"""Materials of the courtyard: roughcast, bare blocks, trodden earth, fig bark and leaves, prickly pear, tiles, weathered wood, washing. Same conventions as textures_maison.py.

`python pipeline/textures_cour.py [name ...]`
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from textures_cuisine import *
from textures_maison import mat as mat_, brins, ecailles, veines, fil

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


# ------------------------------------------------------------------ walls
def crepi(nom, seed, bas):
    """Roughcast thrown with a broom, limewashed long ago: sharp grains, runs under the roof, black algae. bas: V is the height over the ground, mud and moss climb from it."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, seed, 2.5, 1); g1 = spectral(n, seed + 1, .7, 60, 500); d, i = voronoi(n, 26000, seed + 2, 1, wobble=.0012); r = np.random.default_rng(seed).random((26000, 2)).astype(np.float32)[i]; grain = (r[..., 0] > .25) * np.sqrt(np.clip(1 - (d[..., 0] / (.0022 + .0014 * r[..., 1])) ** 2, 0, 1)); blot = champ(n, seed + 3, 1.6, 14, 120)
    d1, i1 = voronoi(n, 15000, seed + 12, 1, wobble=.0012); q = np.random.default_rng(seed + 12).random((15000, 3)).astype(np.float32)[i1]; to = d1[..., 0] / (.0040 + .0052 * q[..., 1]) + (blot - .5) * .7; motte = blur((q[..., 0] > .22) * np.sqrt(np.clip(1 - to ** 2, 0, 1)) * (.45 + .55 * q[..., 2]), 1.3); grain = blur(grain, .8); sable = spectral(n, seed + 13, .5, 180); creux = 1 - smooth(motte * .8 + grain * .45, .05, .62)      # clots off the broom, big and small; what the light does not reach
    c = mix(rgb(156, 146, 126), rgb(134, 124, 106), big) * (1 + g1 * .05)[..., None]; c = c * (.83 + .08 * grain + .16 * motte + .06 * blot + .035 * sable)[..., None]; c = mix(c, rgb(112, 104, 90), (q[..., 2] > .82) * smooth(motte, .3, .7) * .5); la = smooth(champ(n, seed + 4, 2.3, 2) + .05 * grain + .20 * motte, .42, .82); c = mix(c, mix(rgb(196, 178, 138), rgb(186, 180, 162), big) * (.78 + .10 * grain + .16 * motte + .03 * sable)[..., None], la * .55)          # what is left of the limewash, on the tips
    cou = norm01(blur(champ(n, seed + 5, 1.9, 4, None, (1, .05)), 9)); al = smooth(cou + (blot - .5) * .30 + (motte - .3) * .10, .46, .90) * smooth(champ(n, seed + 6, 2.2, 1), .25, .65); c = mix(c, rgb(66, 60, 48), al * (.10 + .66 * creux)); c = mix(c, rgb(74, 66, 52), creux * .30); li = smooth(champ(n, seed + 7, 1.6, 10), .80, .90); c = mix(c, mix(rgb(150, 128, 62), rgb(108, 116, 92), champ(n, seed + 8, 2, 4)), li * .50)
    nu, rim = ecailles(n, seed + 10, .13 + (.24 * smooth(.9 - z, 0, .9) if bas else 0)); nu, rim = blur(nu, 1.0), blur(rim, .8); ci = mix(rgb(118, 112, 102), rgb(94, 88, 80), blot) * (1 + g1 * .08)[..., None]; c = mix(c, ci, nu); br = smooth(champ(n, seed + 11, 2.2, 2), .72, .80) * nu; c = mix(c, rgb(150, 84, 56) * (.85 + .2 * blot)[..., None], br * .8); h = np.maximum(motte * .0056, grain * .0016 + motte * .0030) + sable * .00016 + blot * .0010 + g1 * .00012 - nu * .0030 + rim * .0004
    f = cracks(n, 12, seed + 20, .0009, .02, .5); c = mix(c, rgb(44, 38, 32), f * .9); h = h - f * .0025; ro = .90 - la * .04
    if bas:
        w = (champ(n, seed + 21, 2.1, 2) - .5); bo = smooth(.42 + w * .5 - z, 0, .42); c = mix(c, rgb(112, 86, 58) * (.8 + .3 * grain)[..., None], bo * .62); m = smooth(.70 + w * .9 - z, 0, .55) * smooth(champ(n, seed + 22, 1.6, 8), .42, .72); c = mix(c, mix(rgb(62, 74, 36), rgb(40, 48, 28), blot), m * .78); s = smooth(champ(n, seed + 23, 1.2, 18), .70, .92) * smooth(.95 + w * .5 - z, .05, .5) * (1 - m); c = mix(c, rgb(198, 194, 182), s * .45); h = h * (1 - bo * .4) + m * .0008 + s * .0003; ro = ro - bo * .05
    save(nom, c, h, ro, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : crépi des murs de la cour, plus de 1,25 m au-dessus du sol", 2048)
def cour_crepi():
    crepi("cour_crepi", 12001, False)


@mat(2.0, "nouvelle matière : crépi des murs de la cour, de 0 à 1,25 m (V = hauteur)", 2048)
def cour_crepi_bas():
    crepi("cour_crepi_bas", 12001, True)                                      # same drawing as above: no seam where they meet


@mat(2.0, "nouvelle matière : parpaings nus (mur de clôture)", 2048)
def cour_parpaing():
    """Hollow blocks laid without care: 40 x 20 cm, mortar squeezed out of the joints and never struck, whitewash started and abandoned."""
    n = 2048; u, v = grid(n); g1 = spectral(n, 12081, .8, 80); w = spectral(n, 12082, 2.6, 6, 40) * .0022; y = (1 - v) * 2.0 + w; ra = np.floor(y / .20).astype(int); x = (u * 2.0 + spectral(n, 12083, 2.6, 6, 40) * .0022 + (ra % 2) * .20) % 2.0; co = np.floor(x / .40).astype(int); t = np.random.default_rng(12084).random((11, 6, 4)).astype(np.float32)[ra % 10, co % 5]
    bx = np.minimum(x % .40, .40 - x % .40); by = np.minimum(y % .20, .20 - y % .20); b = np.minimum(bx, by); jo = 1 - smooth(b, .0050, .0078); d, i = voronoi(n, 60000, 12085, 1); r = np.random.default_rng(12086).random(60000).astype(np.float32)[i]; po = (r > .72) * (1 - smooth(d[..., 0], .0006, .0013)); a = champ(n, 12087, 2.0, 3)
    c = mix(rgb(126, 122, 114), rgb(104, 100, 94), t[..., 0]) * (.90 + .16 * a + g1 * .06)[..., None]; c = mix(c, rgb(52, 48, 44), po * .75); ba = smooth(champ(n, 12088, 1.9, 8, 90) - np.clip(b, 0, .05) * 14, .42, .54); mo = np.maximum(jo, ba); c = mix(c, mix(rgb(140, 134, 122), rgb(116, 110, 98), a) * (1 + g1 * .08)[..., None], mo)
    ch = smooth(champ(n, 12089, 2.4, 1) + .10 * a, .60, .74) * (1 - po * .8); c = mix(c, rgb(188, 184, 170) * (.92 + g1 * .05)[..., None], ch * .70); cou = smooth(norm01(blur(champ(n, 12090, 1.9, 4, None, (1, .05)), 8)) + (a - .5) * .3, .58, .92); c = mix(c, rgb(60, 54, 44), cou * (.30 + .4 * po + .15 * g1)); li = smooth(champ(n, 12091, 1.6, 9), .80, .90); c = mix(c, rgb(136, 120, 62), li * .45); ec = smooth(champ(n, 12092, 2.0, 12, 160) * .75 + np.exp(-b / .010) * .3 * t[..., 1], .80, .84) * (1 - jo); c = mix(c, rgb(96, 90, 82) * (1 + g1 * .12)[..., None], ec)
    h = -jo * .0060 * (1 - ba) + ba * .0045 + t[..., 2] * .0035 + g1 * .00025 - po * .0016 - ec * .0060 + a * .0006; save("cour_parpaing", c, h, .92 - ch * .03, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : mur de pierres, dehors (façade de l'axxam)", 2048)
def moellons_cour():
    """The front of the old house: limestone and schist bleached by the sun, earth joints washed hollow by the rain, lichen."""
    n = 2048; st, e, i, r = pierres(n, 150, 12101, .010, (1, 1.6), .0046); a = champ(n, 12102, 1.7, 6); g_ = spectral(n, 12103, .9, 80); lit = spectral(n, 12104, 1.7, 8, 200, (.16, 1.0)); t = r[i]; dome = 1 - np.exp(-np.clip(e, 0, None) / .016); facet = champ(n, 12105, 2.2, 6, 60); h = st * (.016 + .026 * t[..., 0]) * dome + st * (facet - .5) * .012 + st * (lit * .0003 + champ(n, 12106, 1.9, 30, 300) * .0018) + g_ * .0003
    pal = np.stack([rgb(156, 146, 126), rgb(124, 118, 108), rgb(170, 152, 120), rgb(112, 98, 82), rgb(140, 134, 122)]); c = pal[(t[..., 2] * 4.999).astype(int)] * (.76 + .34 * a + g_ * .05 + lit * .04)[..., None]; te = mix(rgb(138, 112, 80), rgb(100, 80, 57), a) * (1 + g_ * .08)[..., None]; mo = 1 - st; c = mix(c, te, mo); ba = smooth(champ(n, 12107, 2.9, 3, 60) - np.clip(e, 0, .06) * 12, .56, .66); c = mix(c, te * 1.06, ba * .8); h = h * (1 - ba * .45) + ba * .008
    li = smooth(champ(n, 12108, 1.6, 10) + (t[..., 3] - .5) * .25, .70, .82) * st; c = mix(c, mix(rgb(176, 172, 150), rgb(158, 130, 58), smooth(champ(n, 12109, 2, 5), .5, .62)), li * .65); no = np.maximum(smooth(champ(n, 12110, 2.1, 5), .62, .92) * .8, coulures(n, 12127, 60, 2.2, .16, 0) * st); c = mix(c, rgb(58, 54, 46), no * .45); m = smooth(champ(n, 12111, 1.7, 8), .70, .86) * mo; c = mix(c, rgb(66, 74, 38), m * .7); releve("moellons_cour", h); save("moellons_cour", c, h, .92 - li * .02, size=2.0, ao_k=.8)


@mat(1.5, "nouvelle matière : béton coffré (dalle du toit, poteaux, margelle)", 2048)
def beton_coffre():
    """Concrete as it came out of the planks: board grain, a ridge at each joint, blowholes, laitance, rust weeping from the bars, black algae."""
    n = 2048; u, v = grid(n); w = spectral(n, 12115, 2.6, 4, 30) * .0010; y = v * 1.5 + w; b = np.floor(y / .125).astype(int); f = y % .125; t = np.random.default_rng(12116).random((13, 3)).astype(np.float32)[b % 12]; fi = spectral(n, 12117, 1.2, 10, None, (.012, 1)); g_ = spectral(n, 12118, .8, 90); a = champ(n, 12119, 2.2, 2); j = np.exp(-(np.minimum(f, .125 - f) / .0016) ** 2); d, i = voronoi(n, 5200, 12120, 1); r = np.random.default_rng(12125).random((5200, 2)).astype(np.float32)[i]; bu = (r[..., 0] > .84) * (1 - smooth(d[..., 0] * 1.0, .0010 + .0022 * r[..., 1], .0016 + .0028 * r[..., 1]))
    c = mix(rgb(142, 138, 128), rgb(112, 108, 100), t[..., 0] * .6 + a * .4) * (1 + fi * .05 + g_ * .04)[..., None]; c = mix(c, rgb(166, 162, 150), j * .35); c = mix(c, rgb(66, 61, 55), bu * .6); la = smooth(champ(n, 12126, 1.9, 5), .62, .85); c = mix(c, rgb(170, 164, 148), la * .35); al = coulures(n, 12127, 60, 2.2, .16, .5) * smooth(champ(n, 12128, 2.2, 1), .3, .7); c = mix(c, rgb(56, 52, 43), al * .65); ro = coulures(n, 12129, 26, 2.0, .10, 0); c = mix(c, rgb(122, 74, 40), ro * .5); cr = cracks(n, 14, 12114, .0010, .02, .5); c = mix(c, rgb(40, 35, 30), cr * .85)
    save("beton_coffre", c, fi * .00035 + j * .0012 + (t[..., 1] - .5) * .0016 + g_ * .00008 - bu * .0022 - cr * .0024, .86 - la * .06, size=1.5, ao_k=.7)


@mat(.5, "nouvelle matière : parpaing brut (blocs posés dans la cour)", 1024)
def bloc_ciment():
    """Pressed concrete block: gravel and coarse sand barely glued together, holes between the grains, a skin of cement where the mould rubbed, rain marks."""
    n = 1024; a, b = champ(n, 12141, 2.0, 2), champ(n, 12142, 1.6, 9); g_ = spectral(n, 12143, .6, 120); d, i = voronoi(n, 7200, 12144, 2, wobble=.0016); t = np.random.default_rng(12144).random((7200, 4)).astype(np.float32)[i]; e = d[..., 1] - d[..., 0]; ro = blur(np.clip(e / .0042, 0, 1) ** .6, .8); d2, i2 = voronoi(n, 1500, 12145, 1, wobble=.0022); t2 = np.random.default_rng(12145).random((1500, 3)).astype(np.float32)[i2]; gros = blur((t2[..., 0] > .55) * np.sqrt(np.clip(1 - (d2[..., 0] / (.0060 + .0055 * t2[..., 1])) ** 2, 0, 1)), 1.0)
    peau = smooth(a * .55 + b * .45 + .06 * g_, .42, .66); vide = blur(((t[..., 0] > .92) & (gros < .2)).astype(np.float32) * (1 - peau * .85), 1.0); h = np.maximum(ro * (.0012 + .0010 * t[..., 1]), gros * .0032) * (1 - .62 * peau) - vide * .0026 + peau * .0014 + g_ * .00010 + b * .0010
    c = mix(rgb(132, 129, 121), rgb(104, 101, 95), t[..., 2] * .75 + a * .25) * (.86 + .16 * ro + g_ * .035)[..., None]; c = mix(c, mix(rgb(150, 138, 118), rgb(92, 88, 84), t2[..., 2]), gros * (1 - peau) * .75); c = mix(c, rgb(142, 139, 131) * (1 + g_ * .03)[..., None], peau * .6); c = mix(c, rgb(46, 42, 38), np.clip(vide * 1.1, 0, 1) * .55); c = mix(c, rgb(78, 72, 60), smooth(champ(n, 12146, 2.1, 3), .60, .9) * .42); c = mix(c, rgb(112, 104, 72), smooth(champ(n, 12147, 1.6, 12), .82, .92) * .4)
    save("bloc_ciment", c, h, .93 - peau * .04, size=.5, ao_k=1.0)


# ------------------------------------------------------------------ ground
@mat(2.0, "nouvelle matière : terre de la cour", 2048)
def cour_terre():
    """Trodden yard: clay packed smooth on the paths, gravel washed out by the rain, bits of leaf and straw, a few cracks."""
    n = 2048; a, b, g_ = champ(n, 12121, 2.4, 1), champ(n, 12122, 1.7, 6), spectral(n, 12123, .9, 90); c = mix(rgb(124, 100, 74), rgb(92, 74, 55), a) * (.84 + .26 * b + g_ * .06)[..., None]; tas = smooth(champ(n, 12124, 2.1, 2), .40, .70); c = mix(c, rgb(136, 112, 82), tas * .35); h = blur(b, 10) * .0080 * (1 - tas * .6) + blur(b, 2.5) * .0012 + g_ * .00012 * (1.4 - tas)
    for nb, p, r0, s in ((900, .55, .0085, 1), (5000, .50, .0040, 2), (26000, .42, .0018, 3)):                        # stones of three sizes, buried to various depths
        d, i = voronoi(n, nb, 12130 + s * 7, 1, wobble=.0016); r = np.random.default_rng(12150 + s).random((nb, 4)).astype(np.float32)[i]; R_ = r0 * (.5 + r[..., 1]) ; k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < p * (1.15 - tas * .7)) * smooth(k, .05, .30); col = np.stack([rgb(142, 132, 116), rgb(112, 102, 90), rgb(156, 142, 116), rgb(120, 88, 66)])[(r[..., 2] * 3.999).astype(int)] * (.85 + .25 * r[..., 3])[..., None]; c = mix(c, col * (1 + g_ * .05)[..., None], q * .92); h = h + q * np.sqrt(k) * R_ * .55
    pa = brins(n, 12160, 700, .030, .0013, 2.0); c = mix(c, rgb(150, 122, 74), pa * .7); br = brins(n, 12161, 420, .050, .0022, 2.0); c = mix(c, rgb(64, 50, 38), br * .8); f = cracks(n, 120, 12162, .0010, .010, .5) * tas; c = mix(c, rgb(50, 38, 27), f * .85); hu = smooth(champ(n, 12163, 2.5, 1), .62, .86); c = c * (1 - .34 * hu)[..., None]
    save("cour_terre", c, h + pa * .0006 + br * .0012 - f * .0028, .92 - hu * .26 - tas * .06, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : dalle de ciment du trottoir", 2048)
def cour_dalle():
    """Cement walk poured by hand: broom lines, gravel showing where feet and rain wore it, moss in the cracks, rust under the gas bottle."""
    n = 2048; a, g_ = champ(n, 12181, 2.4, 1), spectral(n, 12182, .8, 90); ba = spectral(n, 12183, 1.3, 50, 600, (.04, 1)); us = smooth(champ(n, 12184, 2.0, 3), .48, .72); d, i = voronoi(n, 12000, 12185, 1, wobble=.0018); r = np.random.default_rng(12186).random((12000, 3)).astype(np.float32)[i]; k = np.clip(1 - (d[..., 0] / (.0040 + .0030 * r[..., 1])) ** 2, 0, 1); ca = (r[..., 0] > .35) * smooth(k, .05, .35) * us
    c = mix(rgb(138, 132, 120), rgb(108, 102, 92), a) * (1 + ba * .04 + g_ * .05)[..., None]; c = mix(c, rgb(120, 108, 90) * (1 + g_ * .09)[..., None], us * .55); c = mix(c, np.stack([rgb(150, 140, 122), rgb(98, 92, 84), rgb(140, 112, 88)])[(r[..., 2] * 2.999).astype(int)], ca * .85); hu = smooth(champ(n, 12187, 2.4, 2), .52, .84); c = c * (1 - .32 * hu)[..., None]; f1, f2 = cracks(n, 14, 12188, .0012, .02, .55), cracks(n, 260, 12189, .0006, .006, .4); m = np.clip(blur(f1, 9) * 5, 0, 1) * smooth(champ(n, 12190, 1.6, 10), .35, .65); c = mix(c, rgb(34, 30, 25), np.clip(f1 + f2 * .6, 0, 1)); c = mix(c, rgb(58, 70, 34), m * .8); t = smooth(champ(n, 12191, 2.2, 3), .74, .88); c = mix(c, rgb(112, 76, 48), t * .3)
    save("cour_dalle", c, ba * .00035 * (1 - us) + g_ * .00008 - us * .0022 + ca * np.sqrt(k) * .0026 - f1 * .0040 - f2 * .0006 + m * .0020 + a * .002, .82 + us * .08 - hu * .26, size=2.0, ao_k=.8)


# ------------------------------------------------------------------ plants
@mat(.50, "nouvelle matière : écorce d'olivier (bois de chauffage)", 1024)
def ecorce_olivier():
    """Deeply furrowed bark, plates and grey lichen."""
    n = 1024; d, i = voronoi(n, 420, 12221, 2, wobble=.010); e = d[..., 1] - d[..., 0]; r = np.random.default_rng(12222).random((420, 2)).astype(np.float32)[i]; s = spectral(n, 12223, 1.5, 6, 200, (1, .12)); g_ = spectral(n, 12224, 1.0, 60); p = smooth(e + s * .0030, .002, .014); c = mix(rgb(52, 42, 33), mix(rgb(118, 104, 86), rgb(88, 76, 62), r[..., 0]), p) * (1 + s * .10 + g_ * .06)[..., None]; li = smooth(champ(n, 12225, 1.7, 8), .74, .86) * p; c = mix(c, rgb(146, 146, 120), li * .6); save("ecorce_olivier", c, p * (.004 + .003 * r[..., 1]) + s * .0010 + g_ * .0002, .92, size=.50, ao_k=.9)


FEUILLES = [(0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]        # cells of the sheet: column, row from the top, width


@mat(.50, "nouvelle matière : raquette de figuier de Barbarie", 1024)
def raquette():
    """Prickly pear pad: waxy grey-green, areoles in a diamond lattice with their tufts, corky scars at the base."""
    n = 1024; u, v = grid(n); a, g_ = champ(n, 12321, 2.2, 2), spectral(n, 12322, 1.0, 60); p = 14; x, y = u * p, v * p; k = np.floor(x + y), np.floor(x - y); fx, fy = (x + y) % 1 - .5, (x - y) % 1 - .5; r = np.hypot(fx, fy) / p * .5 * .7071; ar = 1 - smooth(r, .0022, .0036); bos = np.exp(-(r / .009) ** 2); c = mix(rgb(106, 118, 84), rgb(76, 90, 66), a) * (1 + g_ * .03)[..., None]; ci = smooth(champ(n, 12323, 2.0, 4), .45, .9); c = mix(c, rgb(136, 150, 122), ci * .35); c = mix(c, rgb(70, 52, 34), ar * .85); c = mix(c, rgb(180, 160, 110), (1 - smooth(r, .0008, .0016)) * .8); li = smooth(champ(n, 12324, 2.1, 5), .76, .86); c = mix(c, rgb(142, 122, 86) * (1 + g_ * .10)[..., None], li * .8); t = smooth(champ(n, 12325, 1.6, 10), .86, .93); c = mix(c, rgb(56, 46, 32), t * .7)
    save("raquette", c, bos * .0016 + ar * .0006 + li * (.0004 + g_ * .0002) - t * .0006, .46 + ci * .12 + li * .35 + ar * .2, size=.50, ao_k=.5)


# ------------------------------------------------------------------ roof, metal, wood
@mat(.60, "nouvelle matière : tuile canal", 1024)
def tuile_canal():
    """Hand-made round tile: finger drags along it, lime nodules, grey and yellow lichen, moss at the overlap."""
    n = 1024; a, g_ = champ(n, 12341, 2.2, 2), spectral(n, 12342, .9, 60); tr = spectral(n, 12343, 1.4, 20, 300, (1, .04)); c = mix(rgb(150, 104, 80), rgb(112, 80, 64), a) * (1 + tr * .05 + g_ * .05)[..., None]; pat = smooth(champ(n, 12344, 2.0, 3), .40, .80); c = mix(c, rgb(104, 88, 72), pat * .55); li = smooth(champ(n, 12345, 1.6, 7) + g_ * .03, .54, .68); c = mix(c, mix(rgb(158, 156, 136), rgb(166, 136, 62), smooth(champ(n, 12346, 1.8, 5), .45, .6)), li * .75); no = smooth(champ(n, 12349, 2.0, 3), .45, .80); c = mix(c, rgb(66, 56, 47), no * .62); mo = smooth(champ(n, 12347, 1.8, 6), .70, .84); c = mix(c, rgb(56, 64, 34), mo * .8); f = smooth(champ(n, 12348, 1.1, 60), .90, .96); c = mix(c, rgb(190, 176, 150), f * .6)
    save("tuile_canal", c, tr * .0003 + g_ * .00012 + li * .0006 + mo * .0016 - f * .0005, .84 + li * .06, size=.60, ao_k=.7)


@mat(1.0, "nouvelle matière : tôle peinte en bleu (portail)", 1024)
def tole_bleue():
    tole("tole_bleue", rgb(44, 78, 108), rgb(96, 122, 132), 12361, .24, 1.0)


@mat(.80, "nouvelle matière : bois grisé par la pluie", 1024)
def bois_gris():
    """Softwood left outside for years: the soft spring wood is washed out into dark grooves, the winter grain stands up silver; knots the grain flows round, drying splits that follow it, rust under old nails."""
    n = 1024; hi, fib, fib2, kn, ck, dk, fe, lv = fil(n, 12381, 74, ((.21, .30, .021), (.68, .74, .028), (.86, .16, .012)), 52); us = champ(n, 12387, 2.0, 2, None, (1, .35)); a = champ(n, 12388, 2.2, 2)
    c = mix(rgb(92, 85, 75), rgb(166, 161, 150), np.clip(hi * .80 + .10 + fib * .11, 0, 1)); c = mix(c, c * np.array([1.02, .86, .68], np.float32), smooth(1 - hi, .45, .95)[..., None].repeat(3, -1).mean(-1) * .38 * (.3 + a)); c = c * (.80 + .34 * us + fib2 * .045)[..., None]; c = mix(c, rgb(132, 106, 78), smooth(a, .62, .88) * .40)
    # knots: weathered like the rest, sunk at the rim, split from the heart, the wood round them darkened by the resin
    uu, vv = grid(n); g_ = champ(n, 12391, 1.6, 10); g2 = champ(n, 12392, 1.1, 60); etoile = np.zeros((n, n), np.float32); rk = np.random.default_rng(12393)
    for x, y, q in ((.21, .30, .021), (.68, .74, .028), (.86, .16, .012)):
        ici = np.hypot((uu - x + .5) % 1 - .5, (vv - y + .5) % 1 - .5) < .07; k = np.argmin(np.where(ici, dk, 99)); x, y = uu.flat[k], vv.flat[k]; dx, dy = (uu - x + .5) % 1 - .5 + .006 * (g_ - g_.flat[k]), ((vv - y + .5) % 1 - .5) * .80 + .006 * (g_.T - g_.T.flat[k]); d = np.hypot(dx, dy) / q
        for a0 in rk.uniform(0, 2 * np.pi, 4):
            l = np.abs(dx * np.sin(a0) - dy * np.cos(a0)) / q; av = dx * np.cos(a0) + dy * np.sin(a0) > 0; etoile = np.maximum(etoile, (1 - smooth(l, .02, .03 + .11 * np.clip(1.05 - d, 0, 1))) * av * smooth(1.05 - d, 0, .2))
    noeud = np.clip(kn * (.40 + .45 * g_ + .15 * g2), 0, 1); c = mix(c, c * np.array([.72, .64, .55], np.float32), np.exp(-np.clip(dk - 1, 0, 9) / .55) * (.35 + .5 * g_)); c = mix(c, mix(rgb(78, 67, 55), rgb(134, 122, 106), np.clip(ck * .8 + fib * .12 + .1, 0, 1)), noeud); c = mix(c, rgb(44, 37, 30), smooth(np.exp(-((dk - 1.10 - .10 * (g2 - .5)) / .09) ** 2), .25, .95) * (.25 + .75 * smooth(g_, .35, .7)) * .75); c = mix(c, rgb(30, 25, 20), etoile * .9); fe = np.maximum(fe, etoile * .8); c = mix(c, rgb(60, 52, 44), lv * .30); c = mix(c, rgb(26, 21, 17), fe * .92); al = smooth(champ(n, 12389, 1.9, 4), .66, .90) * (1 - hi * .5); c = mix(c, rgb(86, 94, 62), al * .42)
    cl = smooth(champ(n, 12390, 1.5, 7, None, (1, .16)), .80, .95); c = mix(c, rgb(98, 58, 34), cl * .35); save("bois_gris", c, hi * .00095 + fib * .00016 + fib2 * .00012 - fe * .0032 + lv * .0002 + kn * .0005, .90 - kn * .10, size=.80, ao_k=.9)


@mat(.24, "nouvelle matière : alfa tressé (paniers)", 1024)
def alfa_tresse():
    """Plaited esparto: broad strands over and under, on the slant, frayed and dusty."""
    n = 1024; u, v = grid(n); w = spectral(n, 12401, 2.4, 3, 30) * .05; p = 10; x, y = (u + v) * p + w, (u - v) * p + w; ix, iy = np.floor(x), np.floor(y); fx, fy = x % 1, y % 1; des = (ix + iy) % 2 == 0; tr = np.where(des, fx, fy); lo = np.where(des, fy, fx); h = np.sqrt(np.clip(1 - (tr * 2 - 1) ** 2, 0, 1)) * (.55 + .45 * np.sin(np.pi * lo)); br = .5 + .5 * np.sin(tr * 2 * np.pi * 5 + np.where(des, ix, iy) * 2.1); t = np.random.default_rng(12402).random((64, 64)).astype(np.float32)[(ix.astype(int) % 64), (iy.astype(int) % 64)]; f = spectral(n, 12403, 1.0, 80); c = mix(rgb(148, 120, 72), rgb(186, 158, 104), t) * (.44 + .50 * h + .10 * br + f * .06)[..., None]; s = champ(n, 12404, 2.2, 2); c = mix(c, rgb(84, 62, 38), smooth(s, .5, .95) * .5); save("alfa_tresse", c, h * .0022 + br * .0003 * h, .86, size=.24, ao_k=.9)


@mat(.10, "nouvelle matière : grillage à poules (découpé par l'alpha, deux faces)", 1024)
def grillage_poule():
    """Hexagonal netting, 2 x 4 meshes over 10 x 10 cm: twisted pairs on the short sides, zinc gone to rust."""
    n = 1024; u, v = grid(n); X, Y = u * .10, v * .10; w, h = .025, .050; al = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32)
    def seg(ax, ay, bx, by, r, tors=0.0):
        nonlocal al, H
        px, py = X - ax, Y - ay; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); t = np.clip((px * dx + py * dy) / L ** 2, 0, 1); q = (px * dy - py * dx) / L; e = np.hypot(px - dx * t, py - dy * t)
        if tors:
            k = np.sin(t * L / .0055 * 2 * np.pi) * .00055; e = np.where((t > 0) & (t < 1), np.minimum(np.abs(q - k), np.abs(q + k)), e)
        al = np.maximum(al, smooth(-e, -r - .00008, -r + .00008)); H = np.maximum(H, np.sqrt(np.clip(1 - (e / r) ** 2, 0, 1)) * r)
    r = .00055; a, b = .0085, .0165
    for i in range(-1, 6):
        for j in range(-1, 4):
            x0, y0 = i * w, j * h
            for k in (0, 1):
                x, y = x0 + k * w / 2, y0 + k * h / 2; seg(x, y - a / 1, x, y + a / 1, r, 1); seg(x, y + a, x + w / 2, y + h / 2 - a, r); seg(x, y + a, x - w / 2, y + h / 2 - a, r)
    ro = champ(n, 12421, 1.6, 6); c = mix(rgb(132, 130, 124), rgb(96, 58, 34), smooth(ro, .35, .65)); save("grillage_poule", c * (.6 + .4 * H / r)[..., None], H, .62, smooth(-ro, -.5, -.35) * .7, size=.10, ao_k=.2, alpha=al)


# ------------------------------------------------------------------ oven, washing
@mat(1.0, "nouvelle matière : terre du four à pain", 1024)
def terre_four():
    """Clay and chopped straw baked a thousand times: heat cracks, pale ash rubbed in, soot licking upwards."""
    n = 1024; a, b, g_ = champ(n, 12441, 2.3, 1), champ(n, 12442, 1.7, 6), spectral(n, 12443, .9, 60); c = mix(rgb(158, 112, 74), rgb(124, 86, 58), a) * (.86 + .22 * b + g_ * .05)[..., None]; pa = brins(n, 12444, 900, .026, .0014, 1.0); c = mix(c, rgb(176, 142, 92), pa * .6); f1, f2 = cracks(n, 60, 12445, .0022, .010, .6), cracks(n, 600, 12446, .0011, .005, .4); c = mix(c, rgb(48, 34, 25), np.clip(f1 + f2 * .6, 0, 1)); ce = smooth(champ(n, 12447, 1.9, 3), .60, .9); c = mix(c, rgb(166, 156, 140), ce * .4); save("terre_four", c, blur(b, 5) * .0050 + g_ * .0002 + pa * .0005 - f1 * .0036 - f2 * .0012, .93, size=1.0, ao_k=.9)


@mat(2.0, "nouvelle matière : dôme du four à pain (vu de dessus, posé une fois)", 2048, True)
def four_dome():
    """The whole dome unrolled from its top: distance to the centre = length along the clay. The mouth is on the left; its smoke has licked the clay for years."""
    n = 2048; a, b, g_ = champ(n, 12501, 2.3, 1), champ(n, 12502, 1.7, 10), spectral(n, 12503, .9, 110); c = mix(rgb(150, 112, 78), rgb(118, 86, 61), a) * (.86 + .22 * b + g_ * .05)[..., None]; pa = brins(n, 12504, 3200, .026, .0014, 2.0); c = mix(c, rgb(168, 138, 92), pa * .6); f1, f2 = cracks(n, 110, 12505, .0024, .012, .6), cracks(n, 1900, 12506, .0011, .005, .4); c = mix(c, rgb(48, 34, 25), np.clip(f1 + f2 * .6, 0, 1)); ce = smooth(champ(n, 12507, 1.9, 5), .60, .9); c = mix(c, rgb(164, 154, 138), ce * .35)
    u, v = grid(n); x, y = (u - .5) * 2.0, (.5 - v) * 2.0; s = -x; w1, w2, st = champ(n, 12508, 2.4, 3) - .5, champ(n, 12511, 1.8, 9) - .5, champ(n, 12509, 1.6, 16, None, (.12, 1)); yy = y + w1 * .10 * smooth(.62 - s, 0, .4) + w2 * .03; r = np.where(s > .72, np.abs(yy), np.hypot(yy, .72 - s)) - .165      # distance to the arch of the mouth
    pan = np.exp(-(yy / (.115 + .30 * np.clip(.56 - s, 0, 1))) ** 2) * np.exp(-np.clip(.54 - s, 0, 2) / .19) * smooth(.66 - s, 0, .12); fum = 1.5 * np.exp(-np.clip(r, 0, 2) / .034) + 1.25 * pan; fum = fum * (.62 + .50 * st + .55 * (w2 + .5) + (b - .5) * .30 + g_ * .05)                     # smoke: thick on the lip, thinning as it climbs
    k = 1 - np.exp(-(np.clip(fum, 0, 9) * 1.25) ** 1.5); roussi = 1 - np.exp(-2.2 * np.exp(-np.clip(r, 0, 2) / .11) - 1.6 * pan ** .6); c = c * mix(np.ones(3, np.float32), np.array((.70, .60, .52), np.float32), roussi * (.7 + .5 * (w2 + .5))); c = mix(c, rgb(30, 25, 22) * (1 + g_ * .1)[..., None], np.clip(k, 0, 1) * .94)
    pl = smooth(champ(n, 12510, 2.0, 5), .68, .74) * smooth(np.hypot(x, y), .3, .8) * (1 - k); c = mix(c, rgb(128, 98, 68) * (.9 + .2 * b)[..., None], pl * .5); save("four_dome", c, blur(b, 5) * .0050 + g_ * .0002 + pa * .0005 - f1 * .0036 - f2 * .0012 - pl * .0022, .93, size=2.0, ao_k=.9)


@mat(.50, "nouvelle matière : herbes sèches (découpées par l'alpha, deux faces ; 50 x 25 cm)", 1024, True)
def herbes_seches():
    """A row of dead grass, roots at the bottom: long bent blades, a few seed heads, some green left low down. Lower half of the sheet: the same, thinner."""
    n = 1024; k = 3; r = np.random.default_rng(12531); C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32)
    for bande, nb in ((0, 210), (1, 95)):
        im = Image.new("RGB", (n * k, n * k // 2), (120, 98, 58)); al = Image.new("L", im.size, 0); d, m = ImageDraw.Draw(im), ImageDraw.Draw(al); H = n * k // 2
        for _ in range(nb):
            x0 = r.random() * n * k; h = H * min(.97, r.gamma(7, .085)); pe = r.normal(0, .22); co = r.normal(0, .30); w = r.uniform(5.0, 13.0); t0 = r.random(); base = np.array([(150, 124, 74), (174, 150, 96), (124, 100, 58), (104, 104, 56)][r.integers(4)]) * r.uniform(.75, 1.1); P = [(x0 + (pe * t + co * t * t) * h, H - h * (t - .18 * abs(co) * t ** 3)) for t in np.linspace(0, 1, 12)]
            for ox in (-n * k, 0, n * k):
                g = [(x + ox - w * .5 * (1 - i / 11.5) ** .7, y) for i, (x, y) in enumerate(P)] + [(x + ox + w * .5 * (1 - i / 11.5) ** .7, y) for i, (x, y) in list(enumerate(P))[::-1]]; d.polygon(g, fill=tuple(int(q) for q in base)); m.polygon(g, fill=255); d.line([(x + ox + w * .12, y) for x, y in P[:10]], fill=tuple(int(q * .72) for q in base), width=2)
                if t0 < .16:
                    for j in range(14):
                        q = P[11 - j // 3]; a = r.uniform(-.8, .8); e = (q[0] + ox + math.sin(a) * 16, q[1] - 6 + (j % 3) * 8 - math.cos(a) * 14); d.line([(q[0] + ox, q[1] + (j % 3) * 8), e], fill=tuple(int(q_ * .9) for q_ in base), width=6); m.line([(q[0] + ox, q[1] + (j % 3) * 8), e], fill=255, width=6)
        C[bande * n // 2:(bande + 1) * n // 2] = np.asarray(im.resize((n, n // 2), Image.BOX), np.float32) / 255; A_[bande * n // 2:(bande + 1) * n // 2] = np.asarray(al.resize((n, n // 2), Image.BOX), np.float32) / 255
    u, v = grid(n); z = 1 - (v * 2 % 1); C = C ** 2.2 * (.85 + .5 * smooth(z, 0, .4))[..., None]; C = mix(C, rgb(76, 82, 40), (1 - smooth(z, 0, .22)) * .35); save("herbes_seches", C, A_ * .0008, .85, size=.50, ao_k=.3, alpha=smooth(A_, .25, .6))


@mat(.60, "nouvelle matière : suie", 1024)
def suie():
    """Greasy soot, flaking to ash where it burnt off."""
    n = 1024; a, g_ = champ(n, 12461, 2.1, 2), spectral(n, 12462, 1.0, 60); nu, rim = ecailles(n, 12463, .16, taille=.6); c = mix(rgb(24, 20, 18), rgb(44, 36, 30), a) * (1 + g_ * .10)[..., None]; c = mix(c, rgb(134, 118, 100), nu * .55); save("suie", c, g_ * .0003 - nu * .0006 + rim * .0008, .90 - a * .12, size=.60, ao_k=.8)


@mat(.60, "nouvelle matière : cotonnade fleurie (robe sur le fil)", 1024)
def robe_fleurie():
    """House dress cotton: small dark-red flowers and leaves scattered on faded saffron, plain weave, washed thin."""
    n = 1024; im = Image.new("RGB", (n, n), (188, 140, 66)); d = ImageDraw.Draw(im); r = np.random.default_rng(12481); pts = []
    for _ in range(3000):
        p = r.random(2) * n
        if all(min(abs(p[0] - q[0]), n - abs(p[0] - q[0])) ** 2 + min(abs(p[1] - q[1]), n - abs(p[1] - q[1])) ** 2 > 86 ** 2 for q in pts):
            pts.append(p)
    for x, y in pts:
        t = r.random() * 6.3; k = r.uniform(.8, 1.15); co = [(132, 34, 28), (150, 58, 34), (110, 26, 40)][r.integers(3)]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                X, Y = x + ox, y + oy
                if -80 < X < n + 80 and -80 < Y < n + 80:
                    for s in (0, 2.3, 4.1):
                        a = t + s + .5; d.polygon([(X + math.cos(a) * 16 * k + math.cos(a + o) * l * k, Y + math.sin(a) * 16 * k + math.sin(a + o) * l * k) for o, l in ((0, 26), (.5, 13), (3.1, 3), (-.5, 13))], fill=(74, 92, 52))
                    for q in range(5):
                        a = t + q * 1.2566; d.ellipse((X + math.cos(a) * 12 * k - 10 * k, Y + math.sin(a) * 12 * k - 10 * k, X + math.cos(a) * 12 * k + 10 * k, Y + math.sin(a) * 12 * k + 10 * k), fill=co)
                    d.ellipse((X - 6 * k, Y - 6 * k, X + 6 * k, Y + 6 * k), fill=(214, 190, 120))
    c = blur3(np.asarray(im, np.float32) / 255, .8) ** 1.15 * .92; u, v = grid(n); tx = np.sin(u * 2 * np.pi * 340) * np.sin(v * 2 * np.pi * 340); a, g_ = champ(n, 12482, 2.3, 1), spectral(n, 12483, 1.0, 80); c = mix(c, rgb(196, 176, 134), .16 + a * .22) * (1 + tx * .05 + g_ * .03)[..., None]; s = smooth(champ(n, 12484, 2.2, 2), .62, .92); c = mix(c, rgb(120, 96, 62), s * .35); save("robe_fleurie", c, tx * .00006 + g_ * .00005, .90, size=.60, ao_k=.3)


@mat(1.0, "nouvelle matière : drap lavé, resté dehors (linge sur le fil)", 1024)
def drap_lave():
    """Old cotton sheet, washed a thousand times, then left out for weeks: rain tide lines, grey dust, a few specks of mould."""
    n = 1024; u, v = grid(n); tx = np.sin(u * 2 * np.pi * 360) * np.sin(v * 2 * np.pi * 360); f = spectral(n, 12541, 1.2, 60, None, (1, .2)) + spectral(n, 12542, 1.2, 60, None, (.2, 1)); a, b = champ(n, 12543, 2.5, 1), champ(n, 12544, 2.2, 2); c = mix(rgb(206, 201, 188), rgb(186, 178, 160), a) * (1 + tx * .02 + f * .012)[..., None]
    t = blur(b, 2); an = np.exp(-((t - .60) / .007) ** 2) * .9 + np.exp(-((t - .70) / .005) ** 2) * .6 + smooth(t, .58, .75) * .25; c = mix(c, rgb(150, 132, 100), an * .32); p = blur(champ(n, 12545, 1.5, 6), 1); c = mix(c, rgb(140, 134, 122), smooth(p, .55, .95) * .25); d, i = voronoi(n, 2600, 12546, 1); r = np.random.default_rng(12547).random((2600, 2)).astype(np.float32)[i]; mo = (r[..., 0] > .55) * (1 - smooth(d[..., 0], .0010, .0040 * r[..., 1] + .0012)) * smooth(champ(n, 12548, 2.0, 3), .62, .82); c = mix(c, rgb(66, 64, 56), mo * .65)
    save("drap_lave", c, tx * .00005 + f * .00003, .90, size=1.0, ao_k=.3)


@mat(.24, "nouvelle matière : plumes de poule (découpées par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def plumes_poule():
    """Four feathers, one per quarter: russet barred with black, cream, speckled, brown-black. Quill at the bottom, down near it, vane split in places."""
    n = 1024; m = n // 2; C = np.zeros((n, n, 3), np.float32); A_ = np.zeros((n, n), np.float32); H = np.zeros((n, n), np.float32)
    for k, (cx, cy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        y, x = np.mgrid[0:m, 0:m].astype(np.float32); x = (x + .5) / m - .5; y = 1 - (y + .5) / m; ax = .035 * np.sin(y * 2.4 + k) - .035 * math.sin(k + .1); x = x - ax; s = np.sign(x) + (x == 0); a = np.abs(x); t = np.clip((y - .10) / .87, 0, 1); w = (.130, .165, .120, .145)[k] * np.clip(np.sin(np.pi * np.clip(t * .80 + .13, 0, 1)), 0, 1) ** .55 * np.sqrt(np.clip((1 - t) / .16, 0, 1)) * np.clip(t / .05, 0, 1) * np.where(s > 0, 1.0, .80)
        b = y - a * (.95 + .35 * t); f = spectral(m, 12601 + k, 1.6, 2, 30); L_ = 1024; bi = np.random.default_rng(12610 + k); v1 = np.interp(b.ravel() * 220 % 512, np.arange(512), blur(bi.random((1, 512)).astype(np.float32), .8)[0]).reshape(m, m)      # one value per barb
        fe = np.interp((b.ravel() * 16 + (s.ravel() > 0) * 7.3 + k * 3) % 24, np.arange(24), bi.random(24)).reshape(m, m); fente = smooth(fe, .78, .90) * smooth(a / np.maximum(w, 1e-4), .25, 1.0); lame = smooth(w * (.90 + .16 * v1) - a, 0, .006) * (1 - fente * .95) * (y > .10); duvet = smooth(.30 - y, 0, .14) * (y > .10); lame = lame * (1 - duvet * (v1 < .52)); ra = (a < .0085 * (1.15 - t) + .0015) * (y > .012) * (y < .955)
        base, bar = ((rgb(134, 80, 44), rgb(46, 31, 24)), (rgb(214, 202, 178), rgb(176, 156, 122)), (rgb(168, 140, 104), rgb(58, 42, 32)), (rgb(62, 44, 34), rgb(28, 24, 26)))[k]; q = (np.sin(b * 62 + f * .5) if k == 0 else np.sin(b * 95 + f * 1.4) * (blur(f, 2) > -.5) if k == 2 else f * .8); c = mix(np.broadcast_to(base, (m, m, 3)), bar, smooth(q, .10, .55) * (.90, .45, .80, .75)[k]); c = c * (.84 + .30 * v1)[..., None]; c = mix(c, rgb(186, 176, 160), duvet * .75); c = mix(c, rgb(206, 190, 156) if k != 3 else rgb(96, 78, 62), ra * .92)
        ox, oy = cx * m, cy * m; C[oy:oy + m, ox:ox + m] = c; A_[oy:oy + m, ox:ox + m] = np.maximum(lame, ra); H[oy:oy + m, ox:ox + m] = ra * .0010 + v1 * .00022 * lame
    g = A_[..., None]; C = np.where(g > .02, C, blur3(C * g, 10) / np.maximum(blur(A_, 10), .02)[..., None])
    save("plumes_poule", C, H, .62, size=.24, ao_k=.4, alpha=A_)


@mat(.80, "nouvelle matière : bois peint en bleu, écaillé (porte de la salle d'eau)", 1024)
def bois_bleu():
    """Outdoor boards under blue gloss paint that comes off in curls: chalked by the sun, grey wood where it is gone."""
    n = 1024; ring, pore, soie, e = veines(n, 12651, 9); ring = ring ** 2.2; lo = champ(n, 12652, 1.5, 6, None, (1, .03)); bo = mix(rgb(148, 139, 124), rgb(86, 78, 67), np.clip(ring * .45 + (lo - .5) * .9 + .18, 0, 1)); g_ = spectral(n, 12653, 1.0, 40, None, (1, .012)); big, b2 = champ(n, 12654, 2.4, 1), champ(n, 12655, 1.6, 7)
    pe = mix(rgb(58, 104, 126), rgb(92, 134, 146), big) * (1 + g_ * .03 + (b2 - .5) * .10)[..., None]; nu, rim = ecailles(n, 12656, .26, taille=.7); nu2, _ = ecailles(n, 12657, .10, taille=.35); nu = np.maximum(nu, nu2); crq = cracks(n, 1500, 12658, .0007, .0026, .5) * (1 - nu); c = mix(pe, rgb(140, 160, 160), smooth(b2, .55, .95) * .35); c = mix(c, bo, nu); c = mix(c, rgb(40, 48, 50), np.clip(crq * .7 + blur(nu, 3) * (1 - nu) * .45, 0, 1)); s = champ(n, 12659, 2.0, 3); c = mix(c, rgb(92, 78, 58), smooth(s, .55, .95) * .35)
    save("bois_bleu", c, ring * .0005 * (.3 + nu) + g_ * .0002 * (.3 + nu) - nu * .00030 + rim * .00065 - crq * .00018, .52 + nu * .36 + smooth(s, .5, .9) * .15, size=.80, ao_k=.7)


@mat(.34, "nouvelle matière : empreintes de pieds nus dans la boue (découpées par l'alpha ; gauche et droite)", 1024, True)
def empreintes_boue():
    """Bare feet, long and narrow, toes too long: left foot in the left half, right foot in the right half, toes up."""
    n = 1024; C = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32); y, x = np.mgrid[0:n, 0:n].astype(np.float32); y = 1 - (y + .5) / n; x = (x + .5) / n; f = champ(n, 12671, 1.7, 9); g = champ(n, 12672, 1.3, 40)
    def el(a, b, cx, cy, rx, ry, an=0.0):
        c, s = math.cos(an), math.sin(an); u, v = (a - cx) * c + (b - cy) * s, -(a - cx) * s + (b - cy) * c; return (1 - np.hypot(u / rx, v / ry)) * min(rx, ry)
    for sg, c0 in ((1, .25), (-1, .75)):                                       # x runs from the outer edge to the big toe
        a = (x - c0) * sg; d = el(a, y, -.004, .155, .070, .105); d = np.maximum(d, el(a, y, -.034, .37, .052, .26, .05)); d = np.maximum(d, el(a, y, .002, .585, .098, .120, -.25)); d = np.maximum(d, el(a, y, -.014, .47, .066, .17, -.12)); d = blur(np.maximum(d, -.05), 9) + .004
        for cx, cy, r, l, an in ((.066, .770, .031, .105, -.04), (.024, .790, .0205, .112, .02), (-.014, .765, .0190, .102, .08), (-.049, .722, .0180, .090, .14), (-.081, .670, .0175, .072, .22)):
            d = np.maximum(d, el(a, y, cx, cy, r, l, an)); d = np.maximum(d, el(a, y, cx + math.sin(-an) * l * .72, cy + l * .72, r * 1.25, r * 1.6, an))
        dans = np.abs(x - c0) < .245; k = smooth(d + (f - .5) * .016, 0, .004) * (1 - smooth(g, .80, .86) * smooth(.020 - d, 0, .02)) * dans; al = np.maximum(al, k); bourr = np.exp(-(np.clip(d, 0, 1) / .010) ** 2) * k; C = np.where(dans[..., None], mix(mix(rgb(62, 49, 37), rgb(38, 30, 23), f), rgb(88, 72, 55), bourr * .5 + smooth(g, .6, .9) * .25), C); H = bourr if sg == 1 else np.maximum(H, bourr)
    gt = smooth(champ(n, 12673, 1.0, 30), .90, .915) * (1 - blur(al, 40)) * .0; save("empreintes_boue", C, H * .0016 + f * .0006 * al + g * .0003, .42 + g * .25, size=.34, ao_k=.4, alpha=np.maximum(al, gt))


@mat(1.6, "nouvelle matière : eau de pluie dans la boue (flaque)", 1024)
def eau_flaque():
    """Rain water settled in a hollow: brown, clear enough to guess the mud, a skin of dust gathered in a few places, no wind."""
    n = 1024; a, b, f = champ(n, 12701, 2.4, 1), champ(n, 12702, 2.0, 5), spectral(n, 12703, .6, 60); c = mix(rgb(30, 23, 16), rgb(46, 35, 24), a * .6 + b * .4); po = smooth(champ(n, 12704, 2.5, 2), .66, .92) * (.55 + .45 * smooth(f, -.5, 1)); br = brins(n, 12705, 46, .014, .0011, .5); c = mix(c, rgb(104, 86, 62), po * .30); c = mix(c, rgb(126, 98, 58), np.clip(br, 0, 1) * .85)
    save("eau_flaque", c, spectral(n, 12706, 2.8, 2, 12) * .00010 + br * .0004, .045 + po * .16 + br * .4, size=1.6, ao_k=0)


@mat(.90, "nouvelle matière : boue mouillée au bord des flaques (bande découpée, V de l'eau vers la terre)", 1024, True)
def boue_rive():
    """The bank of a puddle: tongues of mud reach into the water, a line of scum and chaff, prints of small stones, then it dries in patches. V 0 over the water to 1 on dry ground, U runs along the bank."""
    n = 1024; u, v = grid(n); v = 1 - v; st = (1, .36); a, b, d, e = champ(n, 12751, 2.4, 2, 9, st), champ(n, 12752, 1.9, 6, None, st), champ(n, 12753, 1.5, 26, None, st), champ(n, 12754, 1.0, 80, None, st); w = (a - .5) * .20 + (b - .5) * .16 + (d - .5) * .05
    s = v + np.clip(w, -.10, .10) * (1 - smooth(v, .19, .30)); eau = smooth(s, .100, .128); q = v + (a - .5) * .55 + (b - .5) * .50 + (d - .5) * .30; sec = smooth(q, .34, .80); al = eau * (1 - smooth(q + (e - .5) * .22, .52, .90)); al = al * (1 - smooth(v, .88, .985)) * (1 - .55 * smooth(q, .30, .60))
    m_ = champ(n, 12758, 3.0, 3, 14, st); H = m_ * .0016 + d * .0006 * smooth(q, .42, .70) + smooth(s, .09, .20) * .0014; c = mix(rgb(36, 28, 20), rgb(52, 41, 30), b * .6 + d * .4); c = c * (.86 + .22 * d + .08 * (e - .5))[..., None]; c = mix(c, rgb(82, 63, 44), sec * .85); lie = np.exp(-((s - .150 - (b - .5) * .03) / .010) ** 2) * smooth(d, .40, .62); lie2 = np.exp(-((q - .40) / .014) ** 2) * smooth(e, .45, .6) * .6; c = mix(c, rgb(128, 108, 78), np.clip(lie * .55 + lie2 * .35, 0, 1))
    dv, iv = voronoi(n, 900, 12755, 2, wobble=.003); r = np.random.default_rng(12756).random((900, 3)).astype(np.float32)[iv]; g = (1 - smooth(dv[..., 0], .0035 + .005 * r[..., 1], .0050 + .006 * r[..., 1])) * (r[..., 0] < .16) * smooth(s, .13, .18); c = mix(c, mix(rgb(70, 60, 48), rgb(146, 132, 110), r[..., 2]), g * .85); H = H + g * .0028; br = np.clip(brins(n, 12757, 70, .020, .0011, .7), 0, 1) * smooth(s, .10, .15); c = mix(c, rgb(140, 112, 66), br * .8)
    save("boue_rive", c, H + br * .0008, np.clip(.16 + .16 * smooth(b, .4, .7) + .58 * smooth(q, .24, .52) + .10 * (d - .5) * sec + g * .22 + br * .3 + lie * .4, .12, .92), size=.90, ao_k=.6, alpha=np.clip(al, 0, 1), etaler=.02)


def blur3(c, s):
    return np.stack([blur(c[..., i].astype(np.float32), s) for i in range(3)], -1)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
