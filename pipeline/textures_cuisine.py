"""Materials of the kitchen: tiles, greasy paint, enamel, aluminium, formica, oilcloth, printed tins, calendar. Same conventions as textures_maison.py.

`python pipeline/textures_cuisine.py [name ...]`
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from textures_maison import *
from textures_maison import mat as mat_
from lettres import tracer, largeur, traits

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def champ(n, seed, b=2.0, lo=2, hi=None, st=(1, 1)):
    return norm01(spectral(n, seed, b, lo, hi, st))


# ------------------------------------------------------------------ tiles, drawn sixteen at a time: from the cleanest (0) to the most damaged (15)
def seize(n, seed, cote):
    """Cell id of a 4 x 4 sheet, position in the cell in metres from its centre, distance to its edge, age 0..1, random per cell."""
    u, v = grid(n); U, V = (u * 4) % 1, ((1 - v) * 4) % 1; ci = (np.floor(u * 4) + 4 * np.floor((1 - v) * 4)).astype(int); t = np.random.default_rng(seed).random((16, 5)).astype(np.float32)[ci]
    return ci, (U - .5) * cote, (V - .5) * cote, np.minimum(np.minimum(U, 1 - U), np.minimum(V, 1 - V)) * cote, (ci / 15).astype(np.float32), t


def emaille(nom, n, cote, seed, dessin=None, taille=None):
    """Glazed wall tile: pool of glaze thinner at the edge, crazing gone brown, chips showing the clay, grease."""
    ci, x, y, b, vieux, t = seize(n, seed, cote); S = cote * 4; big = champ(n, seed + 1, 2.4, 2); ond = spectral(n, seed + 2, 2.8, 6, 40); g_ = spectral(n, seed + 3, .8, 90)
    c = mix(rgb(206, 203, 190), rgb(190, 184, 162), big) * (.94 + .10 * t[..., :1]); c = mix(c, rgb(196, 176, 132), (vieux * .35 + t[..., 1] * .15) * big)
    if dessin is not None:
        q, col = dessin(x / cote, y / cote, ci); q = q * (1 - .55 * smooth(champ(n, seed + 4, 1.6, 10), .62, .85) * (.3 + vieux)); c = mix(c, col, q)
    tr = cracks(n, 1500, seed + 5, .0009, .003, .75) * smooth(vieux + (t[..., 2] - .5) * .6, .25, .7); c = mix(c, rgb(112, 84, 50), tr * .55)
    gr = smooth(champ(n, seed + 6, 2.0, 5) * .8 + vieux * .35, .62, 1.05); c = mix(c, rgb(146, 112, 58), gr * .50); cou = champ(n, seed + 7, 1.6, 10, None, (1, .04)); c = mix(c, rgb(110, 80, 42), smooth(cou, .74, .97) * gr * .7)
    ec = champ(n, seed + 8, 2.0, 14, 200); bord_ = np.exp(-b / (.0022 + .0045 * vieux)); ch = smooth(ec * .80 + bord_ * .34 * (.25 + vieux * (.5 + t[..., 3])), .985, 1.0); c = mix(c, mix(rgb(168, 112, 78), rgb(136, 88, 62), ec), ch); fis = cracks(n, 34, seed + 9, .0007, .010, .45) * smooth(vieux, .72, .86); c = mix(c, rgb(58, 42, 28), fis)
    h = -.0006 * np.exp(-b / .0016) + ond * .00005 + np.exp(-((b - .004) / .003) ** 2) * .00006 - ch * .0011 - fis * .0007 - tr * .00001; save(nom, c * (1 + g_ * .006)[..., None], h, .09 + gr * .28 + ch * .7 + tr * .10 + smooth(cou, .8, 1) * gr * .2 + fis * .3, size=S, ao_k=.5)


@mat(.60, "nouvelle matière : faïence blanche de 15 cm, seize carreaux", 2048)
def faience():
    emaille("faience", 2048, .15, 11000)


def frise(x, y, ci):
    """Border tile: a stepped lozenge between two bands, cobalt and ochre."""
    a, b = np.abs(x), np.abs(y); q = np.maximum(a, b * 1.0); los = a + b; e = lambda d, w: smooth(-d, -w, w)
    mar = np.floor((.36 - a * 1.0) * 14) / 14; m = e(np.abs(los - .40) - .035, .006) + e(los - .17, .006) + e(np.abs(np.abs(x) - .5) + b - .16, .006); ba = e(np.abs(b - .455) - .020, .005) + e(np.abs(b - .40) - .008, .005); dent = e(np.abs(((x * 8) % 1) - .5) * .125 + (.375 - b) * 1.0 * (b < .378) + 9 * (b >= .378) - .040, .005)
    bleu = np.clip(m * (los > .2) + ba + dent, 0, 1); oc = np.clip(e(los - .10, .006) + e(np.abs(np.abs(x) - .5) + b - .08, .006), 0, 1); k = np.clip(bleu + m * (los <= .2) + oc, 0, 1); col = np.where((oc > .5)[..., None], rgb(168, 104, 34), rgb(34, 58, 120)).astype(np.float32); return k, col


@mat(.60, "nouvelle matière : frise de faïence bleue et ocre, seize carreaux", 2048)
def faience_frise():
    emaille("faience_frise", 2048, .15, 11020, frise)


@mat(.80, "carreaux (sol de la cuisine), seize carreaux de 20 cm", 2048)
def carreau_ciment():
    """Encaustic cement tile, 20 cm: four of them close the ring of petals. Oxblood, slate and cream, worn through in the middle of the room."""
    n = 2048; ci, x, y, b, vieux, t = seize(n, 11040, .20); X, Y = np.abs(x) / .1, np.abs(y) / .1; w = spectral(n, 11041, 2.4, 12, 60) * .0045; X, Y = X + w, Y + w * .7; r0 = np.hypot(X, Y); r1 = np.hypot(1 - X, 1 - Y); e = lambda d, k=.016: smooth(-d, -k, k)
    an = np.arctan2(Y, X); pet = e(r0 - .30 - .26 * np.abs(np.cos(2 * an)) ** 1.6); coe = e(r0 - .17); co = e(r1 - .62) - e(r1 - .50); cq = e(r1 - .36); fl = e(np.hypot(1 - X, 1 - Y) - .14)
    cre, bor, ard = mix(rgb(170, 152, 118), rgb(150, 130, 98), champ(n, 11042, 2.2, 2)), rgb(104, 40, 30), rgb(56, 66, 74); c = mix(cre, bor, np.clip(pet - coe, 0, 1)); c = mix(c, ard, np.clip(co, 0, 1)); c = mix(c, bor, np.clip(cq - fl, 0, 1)); g_ = spectral(n, 11043, .9, 70)
    us = smooth(champ(n, 11044, 2.0, 4) * .7 + vieux * .55, .55, 1.05); c = mix(c, rgb(140, 126, 102), us * .55); c = c * (.86 + .20 * t[..., :1]) * (1 + g_ * .045)[..., None]; gr = smooth(champ(n, 11045, 2.1, 3) + vieux * .3, .60, 1.1); c = mix(c, rgb(50, 38, 27), gr * .55)
    coin = np.exp(-b / .010); c = mix(c, rgb(40, 31, 23), coin * (.35 + .4 * vieux)); pic = smooth(champ(n, 11046, 1.0, 60), .86, .94) * (.4 + vieux); ec = smooth(champ(n, 11047, 1.5, 16) * .7 + np.exp(-b / (.004 + .010 * vieux)) * .45, .84, .90); c = mix(c, rgb(122, 108, 86), np.clip(ec + pic * .5, 0, 1)); fis = cracks(n, 40, 11048, .0006, .012, .4) * smooth(vieux, .66, .8); c = mix(c, rgb(30, 23, 17), fis)
    save("carreau_ciment", c, -.0008 * np.exp(-b / .0011) + g_ * .00003 - pic * .0004 - ec * .0012 - fis * .0009 - us * .00025 * champ(n, 11049, 1.6, 10), .42 + us * .20 - gr * .10 + ec * .35 + pic * .2 + fis * .3 + coin * .1, size=.80, ao_k=.6)


# ------------------------------------------------------------------ walls and ceiling
@mat(2.0, "nouvelle matière : bas des murs de la cuisine, de 0 à 1,35 m", 2048)
def cuisine_bas():
    """Sky-blue oil paint over cream, wiped a thousand times: grease, drips, scrubbed patches, knocks from the chairs. V = height / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, 11101, 2.5, 1); br = spectral(n, 11102, 1.3, 40, 900, (.05, 1)); br2 = spectral(n, 11103, 1.6, 8, 120, (.10, 1)); por = spectral(n, 11104, 1.0, 90)
    c = mix(rgb(94, 132, 146), rgb(120, 150, 154), big) * (1 + br * .028 + br2 * .025)[..., None]; fro = smooth(champ(n, 11105, 2.0, 3) * np.exp(-((z - .95) / .45) ** 2) * 1.25, .55, .95); c = mix(c, rgb(150, 166, 158), fro * .45)
    gras = champ(n, 11106, 2.0, 2); ga = smooth(gras * (.45 + .55 * smooth(z, .3, 1.3)), .45, .85); c = mix(c, rgb(128, 108, 62), ga * .42); coul = champ(n, 11107, 1.7, 8, None, (1, .035)); c = mix(c, rgb(92, 70, 38), smooth(coul, .66, .97) * .55 * smooth(z, .15, .8))
    hum = smooth(.40 - z + (champ(n, 11108, 2.2, 2) - .5) * .42, 0, .42); nu, rim = ecailles(n, 11110, .09 + hum * .50 + .08 * smooth(big, .7, 1)); nu2, _ = ecailles(n, 11120, .10 + hum * .46); nu2 = nu2 * nu; cre = mix(rgb(178, 160, 118), rgb(152, 130, 90), big) * (1 + br2 * .04)[..., None]; plat = mix(rgb(152, 136, 110), rgb(116, 100, 78), champ(n, 11109, 1.9, 5)) * (1 + por * .05)[..., None]
    c = mix(c, cre, nu); c = mix(c, plat, nu2); c = mix(c, rgb(46, 56, 56), np.clip(blur(nu, 5) * (1 - nu) * .7, 0, 1) * .5); choc = np.clip(spectral(n, 11113, .5, 14, None, (.05, 1)) - 2.6, 0, 1) * np.exp(-((z - .84) / .07) ** 2); c = mix(c, rgb(170, 160, 134), np.clip(choc * 1.6, 0, 1) * .8)
    fis = cracks(n, 15, 11112, .00055, .02, .42); c = mix(c, rgb(36, 36, 32), fis); bas = smooth(.14 - z + (champ(n, 11114, 1.8, 6) - .5) * .10, 0, .14); c = mix(c, rgb(44, 36, 26), bas * .72); lig = smooth(z + br2 * .0009, 1.318, 1.3195) * (1 - smooth(z + br * .0006, 1.350, 1.3512)); c = mix(c, rgb(36, 60, 92), lig * (1 - nu) * (1 - .8 * smooth(champ(n, 11115, 1.4, 14), .74, .86)))
    h = br * .00005 + br2 * .00010 + por * .00002 * (1 + nu2 * 4) - nu * .00028 - nu2 * .00035 + rim * .00050 - fis * .0010 + smooth(coul, .7, 1) * .00006; save("cuisine_bas", c, h, .22 + ga * .16 + smooth(coul, .5, 1) * .10 + fro * .10 + champ(n, 11116, 1.4, 3) * .14 + nu * .32 + nu2 * .22 + bas * .3 + choc * .2, size=2.0, ao_k=.7)


@mat(2.0, "nouvelle matière : haut des murs de la cuisine, de 1,35 à 2,85 m", 2048)
def cuisine_haut():
    """Distemper browned by forty years of frying: sticky dust in the brush marks, drips, mould under the ceiling. V = (height - 1.35) / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, 11141, 2.6, 1); pin = spectral(n, 11144, 1.4, 50, 700, (1, .07)); por = spectral(n, 11143, .9, 90); tal = champ(n, 11142, 2.0, 4, 90, (1, .5)); c = mix(rgb(186, 170, 132), rgb(158, 134, 90), big) * (1 + pin * .024 + por * .018)[..., None]
    gr = smooth(champ(n, 11145, 2.2, 2) * .7 + z * .28, .45, 1.0); c = mix(c, rgb(120, 88, 46), gr * .50); cou = champ(n, 11146, 1.7, 9, None, (1, .03)); c = mix(c, rgb(84, 56, 28), smooth(cou, .68, .97) * .55 * (.4 + .6 * gr)); moi = smooth(champ(n, 11147, 1.2, 26) * .62 + smooth(z, .9, 1.55) * .42, .74, .92); c = mix(c, rgb(38, 38, 30), moi * .62)
    nu, rim = ecailles(n, 11150, .07 + .22 * smooth(tal, .7, 1) + .20 * smooth(z, 1.1, 1.6)); pl = mix(rgb(176, 160, 128), rgb(140, 122, 92), tal) * (1 + por * .05)[..., None]; c = mix(c, pl, nu); c = mix(c, rgb(70, 54, 34), np.clip(blur(nu, 5) * (1 - nu), 0, 1) * .35); fis = cracks(n, 14, 11148, .0005, .02, .42); c = mix(c, rgb(44, 34, 24), fis)
    save("cuisine_haut", c, pin * .00007 + por * .000035 - nu * .0005 + rim * .0008 - fis * .0010 + smooth(cou, .7, 1) * .00012, .76 - gr * .26 - smooth(cou, .7, 1) * .14 + nu * .12 + moi * .1, size=2.0, ao_k=.8)


@mat(2.0, "enduit (plafond de la cuisine)", 2048)
def cuisine_plafond():
    """Slab painted white once: shutter-board lines, brown rings of steam, black mould, blisters."""
    n = 2048; u, v = grid(n); a = champ(n, 11161, 2.4, 1); por = spectral(n, 11162, .9, 80); pl = (v * 12) % 1; jo = np.exp(-(np.minimum(pl, 1 - pl) * 2.0 / 12 / .0022) ** 2) * (.4 + .6 * champ(n, 11163, 1.6, 4)); ton = np.random.default_rng(4).random(12).astype(np.float32)[np.floor(v * 12).astype(int) % 12]
    c = mix(rgb(178, 166, 138), rgb(150, 132, 98), a) * (.94 + .08 * ton + por * .02)[..., None]; r = champ(n, 11164, 2.4, 2, 24); rr = r + (champ(n, 11168, 1.7, 10) - .5) * .05; an = (smooth(rr, .60, .705) * (1 - smooth(rr, .705, .712)) * .55 + smooth(rr, .705, .712) * .30 + smooth(rr, .76, .83) * (1 - smooth(rr, .83, .835)) * .45) * (.45 + .55 * champ(n, 11169, 1.8, 3)); c = mix(c, rgb(112, 76, 38), np.clip(an, 0, 1) * .62)
    moi = smooth(champ(n, 11165, 1.2, 30) * .62 + champ(n, 11166, 2.4, 1) * .5, .82, .98); c = mix(c, rgb(36, 36, 29), moi * .72); nu, rim = ecailles(n, 11170, .10 + .30 * smooth(r, .6, .85)); c = mix(c, mix(rgb(150, 142, 126), rgb(122, 112, 96), a) * (1 + por * .06)[..., None], nu); cl = np.clip(blur(smooth(champ(n, 11167, 1.8, 14), .80, .86), 6) * 1.6, 0, 1) * (1 - nu)
    save("cuisine_plafond", c, por * .00005 + jo * .0016 - nu * .0005 + rim * .0011 + cl * .0012, .86 - an * .12 + moi * .05, size=2.0, ao_k=.8)


# ------------------------------------------------------------------ enamel, metals
def email(nom, fond, vieux, seed, taille, eclat=.80, moucheture=None):
    """Vitreous enamel on steel: orange peel, yellowing, chips with their black ring and their bleeding rust, limescale, grease."""
    n = N; a = champ(n, seed, 2.4, 1); pe = spectral(n, seed + 1, 1.6, 20, 120); c = mix(np.broadcast_to(fond, (n, n, 3)), vieux, a * .75)
    if moucheture is not None:
        d, i = voronoi(n, 5200, seed + 2, 1, wobble=.002); r = np.random.default_rng(seed).random(5200).astype(np.float32)[i]; c = mix(c, moucheture, (1 - smooth(d[..., 0], .0010 + .0030 * r, .0016 + .0036 * r)) * (r > .35) * .85)
    d, i = voronoi(n, 90, seed + 3, 1, wobble=.010); r = np.random.default_rng(seed + 1).random(90).astype(np.float32)[i]; ray = np.where(r > eclat, (r - eclat) / (1 - eclat) * .020 + .006, 0) * (.4 / taille) ** .5; dn = d[..., 0] + spectral(n, seed + 4, 1.8, 14) * .0016
    ch = (1 - smooth(dn, ray * .80, ray * .86)) * (ray > 0); an = (1 - smooth(dn, ray * 1.05, ray * 1.25)) * (ray > 0); ro = blur(ch, 7); cou = blur(np.maximum.reduce([np.roll(ch, k, 0) * (1 - k / 90) for k in range(0, 90, 6)]), 2.2) * champ(n, seed + 5, 1.6, 20, None, (1, .2)); g = smooth(champ(n, seed + 6, 1.9, 3), .55, .95)
    c = mix(c, rgb(126, 98, 56), g * .34); c = mix(c, rgb(134, 74, 32), np.clip(cou * 1.2, 0, 1) * .75); c = mix(c, rgb(24, 21, 20), an * .9); rou = champ(n, seed + 7, 1.2, 30); c = mix(c, mix(rgb(96, 48, 26), rgb(48, 30, 22), rou), ch * .92); cal = smooth(champ(n, seed + 8, 1.7, 5), .80, .95) * .35; c = mix(c, rgb(206, 200, 186), cal); scr = scratches(n, seed + 9, thr=2.4); c = mix(c, vieux * .6, scr * .4)
    save(nom, c, pe * .000018 - an * .00016 - ch * (.00022 - rou * .00012) - scr * .00003 + cal * .00006, .11 + g * .30 + ch * .62 + an * .15 + cal * .4 + scr * .2 + cou * .3, ch * .25, size=taille, ao_k=.4)


@mat(.60, "email (cuisinière, réfrigérateur, bassines)")
def email_blanc():
    email("email_blanc", rgb(204, 200, 186), rgb(190, 176, 140), 11201, .60, .84)


@mat(.40, "email (casseroles bleues)")
def email_bleu():
    email("email_bleu", rgb(30, 58, 104), rgb(36, 62, 92), 11221, .40, .78, rgb(156, 168, 178))


@mat(.40, "email (théière et gobelets)")
def email_vert():
    email("email_vert", rgb(62, 92, 66), rgb(78, 92, 58), 11241, .40, .80)


@mat(.30, "nouvelle matière : aluminium des marmites")
def alu_cuisine():
    """Spun aluminium scrubbed with sand and ash: circular scratches run along U, dents, burnt fat baked brown."""
    n = N; f = spectral(n, 11261, .6, 30, None, (1, .015)); g_ = spectral(n, 11262, 1.0, 60); a = champ(n, 11263, 2.2, 2); den = blur(spectral(n, 11264, 2.6, 3, 14), 3); scr = scratches(n, 11265, thr=1.8); c = mix(rgb(160, 158, 152), rgb(118, 114, 106), a) * (1 + f * .05 + g_ * .03)[..., None]; br = smooth(champ(n, 11266, 1.9, 4), .60, .90); c = mix(c, rgb(66, 44, 24), br * .70); no = smooth(champ(n, 11267, 1.5, 14), .82, .92); c = mix(c, rgb(26, 21, 18), no * .7); c = mix(c, rgb(196, 194, 188), scr * .4)
    save("alu_cuisine", c, den * .00035 + f * .000012 - scr * .00003 + br * .00004 + no * .00008, .36 + a * .14 + br * .26 + no * .25 - scr * .06, .95 - br * .55 - no * .6, size=.30, ao_k=.4)


@mat(.40, "nouvelle matière : fonte des brûleurs et de la pompe")
def fonte_grasse():
    """Cast iron: sand-cast grain, burnt grease, orange rust in the corners."""
    n = N; g_ = spectral(n, 11281, 1.0, 40, 260); a = champ(n, 11282, 2.0, 3); r = smooth(a * .6 + champ(n, 11283, 1.2, 24) * .5, .62, .86); gr = smooth(champ(n, 11284, 1.8, 6), .55, .9); c = mix(rgb(44, 41, 39), rgb(28, 25, 23), gr) * (1 + g_ * .06)[..., None]; c = mix(c, mix(rgb(116, 60, 28), rgb(72, 38, 22), champ(n, 11285, 1.2, 40)), r * .80); cr = smooth(champ(n, 11286, 1.4, 20), .84, .93); c = mix(c, rgb(18, 14, 12), cr * .8)
    save("fonte_grasse", c, g_ * .000055 + cr * .0004 + r * .00008 * champ(n, 11287, 1.0, 60), .56 + r * .32 - gr * .16 - cr * .10, .75 * (1 - r) * (1 - cr), size=.40, ao_k=.6)


@mat(.50, "nouvelle matière : tôle galvanisée (seaux, bassines)")
def zinc_galva():
    """Galvanised sheet: spangle, white bloom, rust at the scratches."""
    n = N; d, i = voronoi(n, 2600, 11301, 2, wobble=.003); t = np.random.default_rng(3).random((2600, 2)).astype(np.float32)[i]; a = champ(n, 11302, 2.2, 2); st = spectral(n, 11303, 1.4, 20, 200, (1, .12)); c = (mix(rgb(122, 124, 124), rgb(150, 152, 150), t[..., 0]) * (1 + st * .02)[..., None]); bl = smooth(champ(n, 11304, 1.7, 6), .55, .9); c = mix(c, rgb(170, 168, 160), bl * .45); ro = smooth(champ(n, 11305, 1.5, 8) + a * .2, .86, 1.02); c = mix(c, mix(rgb(120, 64, 30), rgb(78, 42, 24), champ(n, 11306, 1.2, 40)), ro * .85); scr = scratches(n, 11307, thr=2.2); c = mix(c, rgb(80, 76, 70), scr * .35)
    save("zinc_galva", c, (t[..., 1] - .5) * .000012 + bl * .00002 - scr * .00004 + ro * .00005, .34 + t[..., 1] * .14 + bl * .26 + ro * .4, .9 - bl * .45 - ro * .85, size=.50, ao_k=.3)


@mat(.12, "email (fusibles, isolateurs)", 1024)
def porcelaine():
    """Electrical porcelain: thick white glaze, unglazed ring, brown burn marks, dust."""
    n = N; a = champ(n, 11321, 2.3, 1); p = spectral(n, 11322, 2.2, 10, 80); q = champ(n, 11323, 1.4, 12); br = smooth(champ(n, 11324, 2.0, 3), .74, .96); cr = cracks(n, 120, 11325, .0012, .008, .4); c = mix(rgb(208, 202, 186), rgb(188, 176, 148), a); c = mix(c, rgb(88, 54, 26), br * .65); c = mix(c, rgb(110, 92, 68), np.clip(cr * .6 + smooth(q, .6, 1) * .25, 0, 1)); save("porcelaine", c, p * .00001 - cr * .00003, .12 + smooth(q, .5, 1) * .35 + br * .25, size=.12, ao_k=.3)


@mat(1.0, "nouvelle matière : tube fluorescent (à rendre lumineux quand le courant revient)", 512, True)
def tube_neon():
    """Fluorescent tube, V along its length: phosphor white, black burnt ends, dust and flies' specks."""
    n = 512; u, v = grid(n); t = np.minimum(v, 1 - v); a = champ(n, 11331, 1.8, 3); c = mix(np.broadcast_to(rgb(206, 206, 196), (n, n, 3)), rgb(172, 164, 142), a * .6); c = mix(c, rgb(36, 32, 30), (1 - smooth(t + (a - .5) * .02, .012, .060)) * .85); g = np.clip(spectral(n, 11332, .5, 60) - 3.1, 0, 1); c = mix(c, rgb(40, 32, 24), g); save("tube_neon", c, a * .00001, .16 + a * .3, size=1.0, ao_k=.1)


def tole(nom, coul, fane, seed, part, taille=1.0, n=1024):
    """Sheet steel under oil paint: brush marks, second coat of red lead, rust eating out from the scratches, runs."""
    u, v = grid(n); a = champ(n, seed, 2.4, 1); br = spectral(n, seed + 1, 1.3, 30, 500, (1, .06)); c = mix(np.broadcast_to(coul, (n, n, 3)), fane, a * .8) * (1 + br * .035)[..., None]; nu, rim = ecailles(n, seed + 2, part + .16 * smooth(a, .7, 1), taille=taille); nu2, _ = ecailles(n, seed + 5, part * 1.6); nu2 = nu2 * nu; r1 = champ(n, seed + 8, 1.2, 40)
    c = mix(c, mix(rgb(126, 58, 36), rgb(104, 46, 30), a), nu); c = mix(c, mix(rgb(108, 56, 28), rgb(56, 32, 22), r1), np.clip(nu2 + smooth(nu * r1, .60, .85), 0, 1)); cou = blur(np.maximum.reduce([np.roll(nu2, k, 0) * (1 - k / 130) for k in range(0, 130, 8)]), 2.5) * (1 - nu) * champ(n, seed + 9, 1.6, 20, None, (1, .15)); c = mix(c, rgb(120, 66, 32), np.clip(cou * 1.2, 0, 1) * .6); scr = scratches(n, seed + 10, thr=2.2); c = mix(c, rgb(150, 138, 118), scr * .35); sa = champ(n, seed + 12, 1.7, 3); c = mix(c, rgb(72, 58, 42), smooth(sa, .5, 1) * .35)
    save(nom, c, br * .00004 - nu * .00016 + rim * .00035 + nu2 * (r1 - .5) * .0003 - scr * .00005, .36 + a * .14 + nu * .34 + smooth(sa, .5, 1) * .16 + scr * .1, np.clip(scr * .4, 0, 1) * (1 - nu), size=taille, ao_k=.5)


@mat(.60, "nouvelle matière : bouteille de gaz")
def tole_gaz():
    tole("tole_gaz", rgb(54, 78, 100), rgb(88, 106, 116), 11341, .16, .60)


@mat(1.0, "nouvelle matière : tôle peinte en vert (porte de la cour, portail)")
def tole_verte():
    tole("tole_verte", rgb(46, 78, 64), rgb(92, 116, 98), 11361, .15, 1.0)


@mat(.50, "nouvelle matière : carton")
def carton():
    """Corrugated board: ribs showing through, tide marks, crushed corners."""
    n = N; u, v = grid(n); a = champ(n, 11381, 2.2, 2); f = spectral(n, 11382, 1.0, 60, None, (1, .3)); r = np.sin(v * 80 * 2 * np.pi + spectral(n, 11383, 2.4, 3, 30) * .25); c = mix(rgb(150, 114, 72), rgb(118, 86, 52), a) * (1 + f * .035 + r * .02)[..., None]; t = champ(n, 11384, 2.5, 2); an = np.exp(-((t - .64) / .010) ** 2) * .8 + smooth(t, .64, .72) * .35; c = mix(c, rgb(74, 50, 30), an * .6); pl = cracks(n, 14, 11385, .003, .01, .5); c = mix(c, rgb(170, 140, 98), pl * .5)
    save("carton", c, r * .00010 + f * .00003 - pl * .0008, .88 - an * .1, size=.50, ao_k=.6)


# ------------------------------------------------------------------ formica, plastics, cloth
def formica(nom, fond, motif, seed):
    """Laminate: tiny printed linen, shine rubbed off, brown burns, cut marks, black grease in the scratches."""
    n = N; a = champ(n, seed, 2.3, 1); u, v = grid(n); k = 170; t = (np.sin(u * k * 2 * np.pi + spectral(n, seed + 1, 2.0, 8, 60) * 1.2) * .5 + .5) * champ(n, seed + 2, .6, 60, None, (1, .05)) + (np.sin(v * k * 2 * np.pi + spectral(n, seed + 3, 2.0, 8, 60) * 1.2) * .5 + .5) * champ(n, seed + 4, .6, 60, None, (.05, 1)); c = mix(np.broadcast_to(fond, (n, n, 3)), motif, smooth(t, .55, 1.0) * .55); c = mix(c, fond * rgb(224, 196, 140), a * .5)
    scr = scratches(n, seed + 5, thr=2.0); c = mix(c, rgb(70, 56, 40), scr * .40); d, i = voronoi(n, 34, seed + 6, 1, wobble=.008); r = np.random.default_rng(seed).random(34).astype(np.float32)[i]; br = smooth(-d[..., 0] - spectral(n, seed + 10, 1.8, 20) * .0008, -.012, -.007) * (r > .95); c = mix(c, rgb(72, 42, 20), br * .8); an = np.exp(-((d[..., 0] - .075) / .0035) ** 2) * (r < .16) * champ(n, seed + 7, 1.6, 5); c = mix(c, rgb(128, 92, 50), an * .6); g = smooth(champ(n, seed + 8, 1.9, 3), .5, .95); c = mix(c, rgb(104, 82, 50), g * .28)
    save(nom, c, spectral(n, seed + 9, 1.5, 30, 160) * .000010 - scr * .00005 - br * .00010, .20 + a * .10 + scr * .22 + g * .25 + br * .3, size=.50, ao_k=.3)


@mat(.50, "nouvelle matière : formica jaune (buffet, table)")
def formica_jaune():
    formica("formica_jaune", rgb(196, 168, 92), rgb(222, 206, 150), 11401)


@mat(.50, "nouvelle matière : formica crème (portes, chaises)")
def formica_creme():
    formica("formica_creme", rgb(198, 188, 160), rgb(224, 218, 200), 11421)


def plastique(nom, base, fane, seed):
    """Moulded plastic: orange peel, chalky fading, scuffs, limescale, grease."""
    n = N; pe = spectral(n, seed, .8, 60, 400); fa = champ(n, seed + 1, 3.0, 1); di = champ(n, seed + 2, 2.6, 1); scr = scratches(n, seed + 3, thr=2.3); sc = smooth(champ(n, seed + 5, 2.4, 3, None, (1, .3)), .70, .95); c = mix(np.broadcast_to(base, (n, n, 3)), fane, np.clip(fa * .55 + sc * .25, 0, 1)); c = mix(c, fane * 1.2 + .03, scr * .45); c = mix(c, rgb(84, 70, 48), smooth(di, .45, 1) * .42); li = smooth(champ(n, seed + 6, 2.3, 3), .78, .90) * .25; c = mix(c, rgb(166, 158, 142), li) * (1 + pe * .015)[..., None]
    save(nom, c, pe * .00003 - scr * .0001 - sc * .00003, .28 + sc * .16 + smooth(di, .4, 1) * .30 + li * .4, size=TAILLE_M[nom], ao_k=.4)


@mat(.40, "nouvelle matière : plastique rouge (bassine, passoire)")
def plastique_rouge():
    plastique("plastique_rouge", rgb(146, 30, 24), rgb(172, 82, 66), 11441)


@mat(.40, "nouvelle matière : plastique crème (radio, réfrigérateur)")
def plastique_creme():
    plastique("plastique_creme", rgb(196, 184, 152), rgb(206, 190, 146), 11461)


@mat(.40, "nouvelle matière : tuyau de gaz")
def tuyau_orange():
    plastique("tuyau_orange", rgb(170, 78, 30), rgb(150, 98, 62), 11471)


@mat(.40, "nouvelle matière : plastique vert (balai, pinces, jerrican)")
def plastique_vert():
    plastique("plastique_vert", rgb(34, 92, 62), rgb(92, 128, 98), 11481)


@mat(.20, "nouvelle matière : cotonnade à carreaux (rideau de la paillasse)", 1024)
def vichy_rouge():
    """Gingham washed to death: plain weave, faded red checks of 12 mm, splashes of grease."""
    n = N; u, v = grid(n); k = 190; wx, wy = spectral(n, 11501, 2.4, 3, 40) * .0012, spectral(n, 11502, 2.4, 3, 40) * .0012; X, Y = (u + wx) * k, (v + wy) * k; pa = (np.floor(X) + np.floor(Y)) % 2; fx, fy = X % 1, Y % 1; tx, ty = np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1)), np.sqrt(np.clip(1 - (2 * fy - 1) ** 2, 0, 1)); h = np.where(pa == 0, tx * (.6 + .4 * ty), ty * (.6 + .4 * tx)); g = 16
    rx, ry = (np.floor(X / (k / g)) % 2), (np.floor(Y / (k / g)) % 2); q = np.where(pa == 0, rx, ry); a = champ(n, 11503, 2.2, 1); ble = mix(rgb(186, 176, 152), rgb(170, 154, 120), a); rou = mix(rgb(136, 44, 34), rgb(158, 84, 66), a); c = mix(ble, rou, blur(q.astype(np.float32), .5)) * (.55 + .5 * h)[..., None]; g_ = smooth(champ(n, 11504, 1.9, 2), .6, .9); c = mix(c, rgb(92, 72, 40), g_ * .40); save("vichy_rouge", c, h * .00016, .90 - g_ * .2, size=.20, ao_k=.7)


@mat(1.24, "nouvelle matière : toile cirée de la table (posée une fois)", 2048, True)
def toile_ciree():
    """Oilcloth laid once on the table, 1.24 m square: sprigs of oranges between two lines, folds, knife cuts, a burn from the pan, rings of glasses."""
    n = 2048; u, v = grid(n); X, Y = (u - .5) * 1.24, (v - .5) * 1.24; a = champ(n, 11521, 2.4, 1); im = {k: Image.new("L", (n, n)) for k in "ofvl"}; D = {k: ImageDraw.Draw(i) for k, i in im.items()}; P = n / 1.24; r = np.random.default_rng(5); pas = .155
    for j in range(9):
        for i in range(9):
            cx, cy = (i - 4) * pas + (j % 2) * pas / 2, (j - 4) * pas; s = -1 if (i + j) % 2 else 1; q = lambda x, y: ((cx + s * x) * P + n / 2, (cy + y) * P + n / 2); el = lambda d, x, y, r_, f=255: d.ellipse((*[a_ - r_ * P for a_ in q(x, y)], *[a_ + r_ * P for a_ in q(x, y)]), fill=f)
            for x, y, an, l in ((-.030, .004, 200, .030), (.004, -.026, 280, .032), (.036, .010, 15, .028), (.006, .034, 95, .030), (-.020, -.020, 235, .026)):
                ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); pts = [(x + ca * l * t - sa * w, y + sa * l * t + ca * w) for t, w in ((-.5, 0), (-.25, .0052), (.05, .0064), (.32, .0040), (.5, 0), (.32, -.0040), (.05, -.0064), (-.25, -.0052))]; D["f"].polygon([q(*p) for p in pts], fill=255); D["l"].line([q(x - ca * l * .45, y - sa * l * .45), q(x + ca * l * .4, y + sa * l * .4)], fill=200, width=2)
            for x, y, r_ in ((-.008, .012, .0135), (.014, -.004, .0125)):
                el(D["o"], x, y, r_); el(D["l"], x - .004, y - .004, .0030, 150)
            for x, y in ((-.034, -.022), (.030, -.026), (-.028, .036)):
                [el(D["v"], x + .0052 * math.cos(t), y + .0052 * math.sin(t), .0036) for t in np.arange(5) * 1.2566]; el(D["o"], x, y, .0024)
    m = {k: blur(np.asarray(i, np.float32) / 255, 1.0) for k, i in im.items()}; c = mix(rgb(202, 190, 156), rgb(184, 166, 122), a); c = mix(c, rgb(70, 96, 58), m["f"]); c = mix(c, rgb(236, 230, 208), m["v"] * .9); c = mix(c, rgb(190, 96, 26), m["o"]); c = mix(c, rgb(222, 206, 164), m["l"] * .55); bx, by = np.abs(X), np.abs(Y); us = np.exp(-((X / .34) ** 2 + (Y / .26) ** 2) ** 1.5) * champ(n, 11522, 1.8, 6); c = mix(c, rgb(196, 184, 154), smooth(us, .35, .85) * .6)
    pli = np.exp(-(X / .0010) ** 2) + np.exp(-(Y / .0010) ** 2) + np.exp(-((bx - .31) / .0010) ** 2); c = mix(c, rgb(120, 100, 68), np.clip(pli * champ(n, 11523, 1.4, 8), 0, 1) * .45); t_ = np.zeros((n, n), np.float32)
    for x, y, r_ in ((.21, .10, .034), (.235, .125, .034), (-.18, -.12, .034), (-.26, .16, .041), (.05, -.21, .034)):
        d = np.hypot(X - x, Y - y); t_ = np.maximum(t_, np.exp(-((d - r_) / .0014) ** 2) * champ(n, 11524, 1.7, 4))
    c = mix(c, rgb(112, 68, 30), t_ * .75); d = np.hypot(X + .02, Y - .13); w = spectral(n, 11525, 2.2, 5) * .003; br = smooth(.092 - np.abs(d + w - .0) * 1.0, 0, .004) * smooth(d + w, .070, .082); c = mix(c, rgb(66, 40, 20), br * .8); cu = np.clip(spectral(n, 11526, .5, 20, None, (.04, 1)) - 2.6, 0, 1) * np.exp(-((X - .16) ** 2 + (Y + .14) ** 2) / .010); c = mix(c, rgb(66, 52, 36), np.clip(cu * 3, 0, 1)); sa = smooth(champ(n, 11527, 1.9, 3), .5, .95); c = mix(c, rgb(110, 88, 52), sa * .30)
    save("toile_ciree", c, spectral(n, 11528, 1.0, 120, 600) * .000014 + spectral(n, 11529, 2.4, 3, 20) * .0002 + pli * .0003 - np.clip(cu * 3, 0, 1) * .0004 - br * .0003, .20 + sa * .26 + smooth(us, .3, .9) * .16 + br * .4 + t_ * .2, size=1.24, ao_k=.3)


@mat(.80, "bois_verni (porte, fenêtre et étagères de la cuisine)")
def bois_creme():
    """Joinery under three coats of cream gloss: brush marks along the grain, drips, chips down to an older green, black hands round the knobs."""
    n = N; ring, pore, soie, e = veines(n, 11541, 14, 1.0); bo = mix(rgb(132, 104, 72), rgb(88, 64, 42), np.clip(ring * .6 + (e - .5) * .5, 0, 1)); big = champ(n, 11542, 2.4, 1); br = spectral(n, 11543, 1.2, 30, 400, (1, .05)); c = mix(rgb(190, 178, 146), rgb(172, 152, 108), big) * (1 + br * .025)[..., None]
    nu, rim = ecailles(n, 11544, .13, taille=.8); nu2, _ = ecailles(n, 11544, .09, taille=.8); vert = mix(rgb(78, 98, 82), rgb(62, 80, 68), big); c = mix(c, vert, nu); c = mix(c, bo, nu2); crq = cracks(n, 1000, 11547, .0008, .003, .5) * (1 - nu); sa = smooth(champ(n, 11548, 2.0, 2), .5, .95); cou = smooth(champ(n, 11549, 1.7, 9, None, (1, .04)), .74, .96)
    c = mix(c, rgb(64, 52, 36), np.clip(crq * .6 + cou * .35 + blur(nu, 4) * (1 - nu) * .5, 0, 1)); c = mix(c, rgb(96, 78, 48), sa * .42); save("bois_creme", c, br * .00004 + pore * -.00004 * (1 + nu2 * 4) - nu * .00016 - nu2 * .00020 + rim * .00035 - crq * .00012, .26 + sa * .22 + nu * .26 + nu2 * .22 + cou * .1, size=.80, ao_k=.6)


# ------------------------------------------------------------------ cement, bread
@mat(1.2, "nouvelle matière : ciment lissé (paillasse, lavoir, dalles)", 2048)
def ciment_use():
    """Trowelled cement: polished skin, sand where it wore off, cracks filled with dirt, damp clouds, limescale."""
    n = 2048; a = champ(n, 11601, 2.3, 1); tr = spectral(n, 11602, 1.7, 6, 90, (.25, 1)); g_ = spectral(n, 11603, .8, 90); us = smooth(champ(n, 11604, 1.9, 4), .52, .74); d, i = voronoi(n, 9000, 11605, 1, wobble=.002); r = np.random.default_rng(6).random((9000, 2)).astype(np.float32)[i]; ca = (r[..., 0] > .55) * (1 - smooth(d[..., 0], .0022, .0040)) * us; c = mix(rgb(128, 122, 110), rgb(98, 92, 82), a) * (1 + tr * .035 + g_ * .04)[..., None]; c = mix(c, rgb(118, 106, 88) * (1 + g_ * .09)[..., None], us * .65); c = mix(c, mix(rgb(150, 138, 116), rgb(84, 78, 72), r[..., 1]), ca * .9)
    hu = smooth(champ(n, 11606, 2.4, 2), .55, .85); c = c * (1 - .30 * hu)[..., None]; cal = smooth(champ(n, 11607, 1.6, 5), .78, .95); c = mix(c, rgb(176, 170, 156), cal * .45); f1 = cracks(n, 20, 11608, .0008, .02, .5); f2 = cracks(n, 300, 11609, .0006, .006, .4); c = mix(c, rgb(38, 33, 27), np.clip(f1 + f2 * .6, 0, 1))
    save("ciment_use", c, tr * .00018 + g_ * .00004 * (1 + us * 3) - us * .0010 + ca * .0008 - f1 * .0022 - f2 * .0005, .62 + us * .24 - hu * .16 + cal * .12, size=1.2, ao_k=.7)


@mat(.80, "granito (évier, appuis de fenêtre)", 2048)
def granito_coule():
    """Terrazzo cast in one piece, no joints: marble chips in grey cement, polish gone round the basin, stains of tea and rust, hairlines."""
    n = 2048; rng = np.random.default_rng(11641); base = np.broadcast_to(rgb(150, 142, 126), (n, n, 3)).copy() * (1 + spectral(n, 11642, .9, 60) * .03)[..., None]; pal = np.stack([rgb(186, 176, 156), rgb(104, 88, 74), rgb(148, 104, 82), rgb(78, 76, 74), rgb(164, 150, 126), rgb(202, 196, 182), rgb(112, 116, 108)]); chips = np.zeros((n, n), np.float32)
    for cnt, thr, k, sd in ((2600, .0040, .36, 1), (9000, .0024, .44, 2), (34000, .0013, .42, 3)):
        d, i = voronoi(n, cnt, 11643 + sd * 10, 2, wobble=.0012); e = smooth(d[..., 1] - d[..., 0], thr * .30, thr * .42) * (rng.random(cnt)[i] < k) * (chips < .5); col = pal[rng.integers(0, len(pal), cnt)][i] * (.84 + .26 * rng.random(cnt)[i])[..., None]; base = mix(base, col, e * .72); chips = np.maximum(chips, e)
    a = champ(n, 11681, 2.2, 1); g = smooth(champ(n, 11682, 1.9, 3), .5, .95); c = mix(base, base * rgb(206, 176, 128), a * .7); c = mix(c, rgb(66, 48, 30), g * .38); t = champ(n, 11683, 2.4, 2); an = np.exp(-((t - .70) / .012) ** 2) * .7 + smooth(t, .70, .78) * .3; c = mix(c, rgb(104, 58, 28), an * .45); f = cracks(n, 14, 11684, .0006, .02, .45); pic = smooth(champ(n, 11685, 1.0, 60), .90, .96) * (1 - chips); c = mix(c, rgb(38, 30, 23), np.clip(f + pic * .7, 0, 1))
    save("granito_coule", c, chips * .00004 - f * .0008 - pic * .0005, .20 + a * .12 + g * .30 + an * .1 + pic * .3 - chips * .03, size=.80, ao_k=.5)


@mat(1.0, "nouvelle matière : oignons (U autour, V de la racine au col)", 512, True)
def oignon():
    """Onion skins: fine nerves from root to neck, copper glaze, torn papery patches showing the pale layer."""
    n = 512; u, v = grid(n); a = champ(n, 11811, 1.8, 3); ne = np.abs(np.sin((u * 26 + .06 * spectral(n, 11812, 1.6, 4)) * 2 * np.pi)) ** 8; fi = spectral(n, 11813, 1.0, 60); c = mix(np.broadcast_to(rgb(150, 82, 34), (n, n, 3)), rgb(186, 124, 58), a); c = c * (1 + fi * .07)[..., None]; c = mix(c, rgb(98, 46, 20), ne * .45); d = smooth(champ(n, 11814, 1.9, 5), .74, .77); b = np.abs(champ(n, 11814, 1.9, 5) - .75) < .010; c = mix(c, rgb(192, 160, 104), d * .75); c = mix(c, rgb(86, 48, 24), b * .6); c = mix(c, rgb(70, 48, 30), smooth(.10 - v, 0, .08) * .8); save("oignon", c, ne * .0004 - d * .0003 + fi * .00004, .34 + a * .16 + d * .2, size=.1, ao_k=.3)


def peau_fruit(nom, c0, c1, graine, r0, grain, k=.0002, taille=.2, points=0.0):
    """Skin of a fruit or a shoot: two tones, pores, dry blemishes."""
    n = 512; a = champ(n, graine, 1.9, 3); f = spectral(n, graine + 1, .8, grain); c = mix(np.broadcast_to(c0, (n, n, 3)), c1, a) * (1 + f * .05)[..., None]; t = smooth(champ(n, graine + 2, 1.3, 12), .86, .95); c = mix(c, c * .45, t * (.35 + points)); save(nom, c, f * k, r0 + a * .14 + t * .2, size=taille, ao_k=.3)


@mat(.20, "nouvelle matière : pousse d'oignon", 512)
def pousse_verte():
    peau_fruit("pousse_verte", rgb(96, 122, 52), rgb(150, 156, 84), 11821, .42, 30)


@mat(.20, "nouvelle matière : olives noires", 512)
def olive_noire():
    peau_fruit("olive_noire", rgb(30, 20, 26), rgb(62, 40, 40), 11831, .24, 60)


@mat(.10, "nouvelle matière : citron desséché", 512)
def citron():
    peau_fruit("citron", rgb(178, 142, 44), rgb(140, 98, 34), 11841, .46, 40, .0005, .10, .3)


@mat(.10, "nouvelle matière : coquille d'œuf", 512)
def oeuf():
    peau_fruit("oeuf", rgb(186, 142, 108), rgb(200, 162, 130), 11851, .50, 80, .00004, .10)


@mat(.20, "nouvelle matière : semoule en grain", 1024)
def semoule_grain():
    """Coarse durum semolina: cream and straw grains, a few bran specks."""
    n = 1024; d, i = voronoi(n, 16000, 11871, 2); rng = np.random.default_rng(11872); h = 1 - np.clip(d[..., 0] / np.maximum(d[..., 1], 1e-5), 0, 1); t = rng.random(16000)[i]; c = mix(np.broadcast_to(rgb(206, 176, 112), (n, n, 3)), rgb(222, 200, 150), t); c = mix(c, rgb(132, 92, 48), (rng.random(16000)[i] < .035) * .8); c = c * (.55 + .45 * smooth(h, .0, .55))[..., None]; save("semoule_grain", c, h * .00035, .82 - h * .1, size=.20, ao_k=.7)


@mat(.30, "nouvelle matière : smen (beurre salé)", 512)
def smen():
    peau_fruit("smen", rgb(196, 166, 92), rgb(168, 128, 60), 11861, .34, 10, .0012, .30)


@mat(.24, "nouvelle matière : pain rassis")
def pain_rassis():
    """Flat semolina bread three weeks old: burnt blisters, flour, blue-green mould."""
    n = N; a = champ(n, 11621, 2.0, 2); g_ = spectral(n, 11622, .9, 70); b = smooth(champ(n, 11623, 1.8, 8), .55, .85); c = mix(rgb(176, 128, 70), rgb(140, 92, 46), a) * (1 + g_ * .06)[..., None]; c = mix(c, rgb(58, 34, 20), b * .75); c = mix(c, rgb(204, 186, 146), smooth(champ(n, 11624, 1.2, 20), .70, .9) * .5); mo = smooth(champ(n, 11625, 1.5, 7), .76, .88); c = mix(c, mix(rgb(86, 104, 84), rgb(176, 180, 164), champ(n, 11626, 1.2, 40)), mo * .85); save("pain_rassis", c, a * .0008 + b * .0007 + g_ * .00008 + mo * .0004, .82 + mo * .1, size=.24, ao_k=.8)


# ------------------------------------------------------------------ prints: tins and matches, calendar
BOITES = dict(cafe=(0, 0, 1024, 512), sucre=(1024, 0, 1024, 512), the=(0, 512, 1024, 512), huile=(1024, 512, 1024, 1024), sel=(0, 1024, 1024, 384), allumettes=(0, 1408, 640, 384), levure=(640, 1408, 384, 384), semoule=(1024, 1536, 1024, 512), couvercle=(0, 1792, 1024, 256))      # x, y, w, h in the 2048 sheet, y down


def branche(d, x, y, l, ang, coul, n=7, k=1.0, fruits=None):
    """Olive sprig in ink."""
    ca, sa = math.cos(ang), math.sin(ang); p = lambda t, w: (x + ca * l * t - sa * w, y + sa * l * t + ca * w); d.line([p(t, 10 * k * math.sin(t * 2.4)) for t in np.linspace(0, 1, 9)], fill=coul, width=max(2, int(4 * k)))
    for i in range(n):
        t = (i + .6) / n; s = 1 if i % 2 else -1; a2 = ang + s * .75; f = l * .26 * (1 - .35 * t); bx, by = p(t, 10 * k * math.sin(t * 2.4)); c2, s2 = math.cos(a2), math.sin(a2); d.polygon([(bx + c2 * f * q - s2 * w * f, by + s2 * f * q + c2 * w * f) for q, w in ((0, 0), (.3, .11), (.65, .10), (1, 0), (.65, -.10), (.3, -.11))], fill=coul)
        if fruits and i % 2 == 0:
            ox, oy = bx - s2 * 22 * k * s * -1, by + c2 * 22 * k * s * -1; d.ellipse((ox - 11 * k, oy - 15 * k, ox + 11 * k, oy + 15 * k), fill=fruits)


@mat(1.0, "nouvelle matière : boîtes en fer, bidon d'huile, allumettes (planche d'étiquettes)", 2048, True)
def boites_fer():
    """Lithographed tins of the seventies, invented labels: base colour, bands, lettering, then rust, dents and rubbed corners on top."""
    n = 2048; im = Image.new("RGB", (n, n), (120, 110, 90)); d = ImageDraw.Draw(im); R = lambda k: BOITES[k]
    def txt(t, x, y, h, col, gras=.14, et=.86, esp=.24):
        m = Image.new("L", (n, n)); tracer(m, t, x, y, h, gras, esp, True, et); im.paste(Image.new("RGB", (n, n), col), (0, 0), m)
    def cadre_(x, y, w, h, col, e=6):
        d.rectangle((x, y, x + w, y + h), outline=col, width=e)
    x, y, w, h = R("cafe"); d.rectangle((x, y, x + w, y + h), fill=(74, 26, 20)); [d.rectangle((x, y + a, x + w, y + b), fill=(196, 150, 72)) for a, b in ((18, 30), (42, 48), (h - 48, h - 42), (h - 30, h - 18))]
    for q in (256, 768):
        d.ellipse((x + q - 205, y + 90, x + q + 205, y + h - 90), fill=(206, 176, 116)); d.ellipse((x + q - 190, y + 102, x + q + 190, y + h - 102), outline=(74, 26, 20), width=5); txt("CAFÉ", x + q, y + 268, 92, (74, 26, 20)); txt("MOULU FIN", x + q, y + 330, 30, (74, 26, 20)); txt("250 G", x + q, y + 382, 24, (74, 26, 20))
    x, y, w, h = R("sucre"); d.rectangle((x, y, x + w, y + h), fill=(196, 186, 154)); [d.polygon([(x + i * 64, y), (x + i * 64 + 32, y + 44), (x + i * 64 + 64, y)], fill=(36, 62, 104)) for i in range(16)]; [d.polygon([(x + i * 64, y + h), (x + i * 64 + 32, y + h - 44), (x + i * 64 + 64, y + h)], fill=(36, 62, 104)) for i in range(16)]
    for q in (256, 768):
        txt("SUCRE", x + q, y + 280, 96, (36, 62, 104)); d.rectangle((x + q - 150, y + 318, x + q + 150, y + 324), fill=(150, 40, 30)); txt("EN MORCEAUX", x + q, y + 372, 30, (150, 40, 30))
    x, y, w, h = R("the"); d.rectangle((x, y, x + w, y + h), fill=(28, 66, 48)); [d.rectangle((x, y + a, x + w, y + b), fill=(188, 150, 70)) for a, b in ((22, 34), (h - 34, h - 22))]
    for q in (256, 768):
        cadre_(x + q - 200, y + 80, 400, h - 160, (188, 150, 70)); txt("THÉ VERT", x + q, y + 250, 66, (206, 184, 120)); branche(d, x + q - 110, y + 340, 220, 0, (188, 150, 70)); txt("FEUILLES ROULÉES", x + q, y + 402, 22, (206, 184, 120))
    x, y, w, h = R("huile"); d.rectangle((x, y, x + w, y + h), fill=(176, 142, 52)); d.rectangle((x, y + 20, x + w, y + 60), fill=(44, 62, 34)); d.rectangle((x, y + h - 60, x + w, y + h - 20), fill=(44, 62, 34))
    for q in (256, 768):
        d.rectangle((x + q - 212, y + 120, x + q + 212, y + h - 120), fill=(202, 182, 116)); cadre_(x + q - 212, y + 120, 424, h - 240, (44, 62, 34), 8); txt("HUILE", x + q, y + 300, 112, (44, 62, 34)); txt("D'OLIVE", x + q, y + 420, 82, (44, 62, 34)); branche(d, x + q - 150, y + 560, 300, -.10, (60, 82, 40), 9, 1.5, (44, 32, 44)); txt("MOULIN DU VILLAGE", x + q, y + 720, 34, (120, 40, 26)); txt("5 LITRES", x + q, y + 810, 46, (44, 62, 34)); txt("PREMIÈRE PRESSION", x + q, y + 868, 24, (44, 62, 34))
    x, y, w, h = R("sel"); d.rectangle((x, y, x + w, y + h), fill=(178, 172, 152)); d.rectangle((x, y + 130, x + w, y + 264), fill=(30, 74, 116)); [txt("SEL FIN", x + q, y + 236, 80, (206, 200, 180)) for q in (256, 768)]; [txt("1 KG", x + q, y + 330, 36, (30, 74, 116)) for q in (256, 768)]; [txt("DES CHOTTS", x + q, y + 92, 34, (30, 74, 116)) for q in (256, 768)]
    x, y, w, h = R("allumettes"); d.rectangle((x, y, x + w, y + h), fill=(172, 44, 28)); d.rectangle((x + 24, y + 24, x + w - 24, y + 236), fill=(204, 176, 98)); txt("ALLUMETTES", x + w / 2, y + 104, 50, (56, 24, 18)); txt("DE SÛRETÉ", x + w / 2, y + 152, 26, (56, 24, 18)); d.polygon([(x + 320 + a, y + 222 + b) for a, b in ((-16, 0), (-26, -22), (-8, -56), (2, -34), (14, -52), (24, -20), (14, 0))], fill=(172, 44, 28)); d.rectangle((x, y + 264, x + w, y + 374), fill=(46, 28, 24))
    x, y, w, h = R("levure"); d.rectangle((x, y, x + w, y + h), fill=(196, 178, 128)); cadre_(x + 20, y + 20, w - 40, h - 40, (150, 50, 32)); txt("LEVURE", x + w / 2, y + 180, 58, (150, 50, 32)); txt("11 G", x + w / 2, y + 260, 36, (60, 40, 30))
    x, y, w, h = R("semoule"); d.rectangle((x, y, x + w, y + h), fill=(186, 172, 136)); [d.rectangle((x, y + a, x + w, y + a + 14), fill=(120, 42, 28)) for a in (40, h - 54)]; txt("SEMOULE", x + w / 2, y + 230, 110, (120, 42, 28)); txt("DE BLÉ DUR - GROSSE", x + w / 2, y + 310, 40, (60, 60, 44)); txt("25 KG", x + w / 2, y + 410, 64, (60, 60, 44))
    x, y, w, h = R("couvercle"); d.rectangle((x, y, x + w, y + h), fill=(150, 146, 134))
    c = np.asarray(im, np.float32) / 255; c = c * .92; a = champ(n, 11701, 2.3, 2); c = mix(c, c * rgb(230, 204, 150), a * .8); g_ = spectral(n, 11702, 1.0, 100); sc = scratches(n, 11703, thr=2.0); nu, rim = ecailles(n, 11704, .10, taille=1.0); ro = champ(n, 11707, 1.2, 50); c = mix(c, rgb(140, 136, 128), np.clip(sc * .7, 0, 1) * .6); c = mix(c, mix(rgb(112, 58, 28), rgb(62, 36, 24), ro), nu * .9); gr = smooth(champ(n, 11708, 1.9, 5), .55, .95); c = mix(c, rgb(84, 62, 32), gr * .38)
    lab = np.zeros((n, n), np.float32); x, y, w, h = R("semoule"); lab[y:y + h, x:x + w] = 1; x, y, w, h = R("levure"); lab[y:y + h, x:x + w] = 1; x, y, w, h = R("allumettes"); lab[y:y + h, x:x + w] = 1                      # paper and sacking, not tin
    c = np.where((lab * nu > .3)[..., None], (np.asarray(im, np.float32) / 255 * rgb(210, 186, 140)), c); save("boites_fer", c, g_ * .00001 - sc * .00004 - nu * (1 - lab) * .00010, .30 + gr * .24 + nu * .3 + lab * .4, np.clip(sc * .5, 0, 1) * (1 - lab) * (1 - nu), size=1.0, ao_k=.3)


def main_levee(d, pts, w, col, r, amp):
    """Biro line: slightly shaky polyline."""
    P = [(x + r.normal(0, amp), y + r.normal(0, amp)) for x, y in pts]; d.line(P, fill=col, width=w, joint="curve")


@mat(.40, "nouvelle matière : calendrier de novembre 1989 (posé une fois)", 2048, True)
def calendrier_1989():
    """Page of November 1989, 27 x 40 cm in the left of the sheet. The week starts on Saturday, Friday is the day of rest, as in Algeria then. The evenings are crossed out until the 17th; the 21st is ringed."""
    n = 2048; k = n / .40; W, H = int(.27 * k), n; im = Image.new("RGB", (n, n), (196, 184, 152)); d = ImageDraw.Draw(im); noir, rouge, bleu, vert = (40, 36, 34), (150, 36, 26), (38, 52, 104), (56, 78, 44)
    def txt(t, x, y, h, col, gras=.14, et=.9, esp=.24, cen=True):
        m = Image.new("L", (n, n)); tracer(m, t, x, y, h, gras, esp, cen, et); im.paste(Image.new("RGB", (n, n), col), (0, 0), m)
    r = np.random.default_rng(8); d.rectangle((60, 70, W - 60, 830), fill=(206, 178, 116))                      # the picture: hills, terraces, an olive tree, two flat inks
    for j, (y0, a, col) in enumerate(((430, 90, (186, 146, 86)), (520, 70, (150, 122, 70)), (620, 60, (104, 100, 58)))):
        xs = np.linspace(60, W - 60, 60); d.polygon([(60, 830)] + [(x, y0 + a * math.sin(x * .0042 + j * 1.9) + a * .4 * math.sin(x * .011 + j)) for x in xs] + [(W - 60, 830)], fill=col)
    d.ellipse((W * .68, 150, W * .68 + 150, 300), fill=(190, 92, 44)); tx, ty = W * .33, 700; d.polygon([(tx - 34, ty + 60), (tx - 16, ty - 60), (tx - 60, ty - 190), (tx - 34, ty - 196), (tx + 2, ty - 100), (tx + 40, ty - 210), (tx + 62, ty - 200), (tx + 26, ty - 50), (tx + 42, ty + 60)], fill=(62, 42, 30))
    for _ in range(1000):
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()); x, y = tx + math.cos(a) * q * 210, ty - 270 + math.sin(a) * q * 125; an = r.uniform(0, 3.14); l = 20; d.polygon([(x - math.cos(an) * l, y - math.sin(an) * l), (x - math.sin(an) * 5, y + math.cos(an) * 5), (x + math.cos(an) * l, y + math.sin(an) * l), (x + math.sin(an) * 5, y - math.cos(an) * 5)], fill=[(70, 86, 50), (92, 104, 62), (52, 66, 42)][r.integers(3)])
    d.rectangle((60, 70, W - 60, 830), outline=vert, width=8); txt("NOVEMBRE", W * .40, 1000, 104, rouge, .16); txt("1989", W * .82, 1000, 104, noir, .16)
    X = lambda i: 60 + (W - 120) * (i + .5) / 7; Y = lambda j: 1235 + j * 128
    for i, t in enumerate(("SAM", "DIM", "LUN", "MAR", "MER", "JEU", "VEN")):
        txt(t, X(i), 1092, 34, rouge if i == 6 else noir)
    d.rectangle((60, 1112, W - 60, 1117), fill=noir); dim = lambda q: ((q + 3) % 7, (q + 3) // 7)                                      # the 1st was a Wednesday
    for q in range(1, 31):
        i, j = dim(q); txt(str(q), X(i), Y(j), 74, rouge if i == 6 or q == 1 else noir, .15)
    txt("1 : FÊTE NATIONALE", 66, 1890, 26, rouge, cen=False); txt("MOULIN À HUILE DU VILLAGE", W / 2, 1980, 40, vert)
    enc = Image.new("L", (n, n)); e = ImageDraw.Draw(enc)
    for q in range(1, 18):
        i, j = dim(q); x, y = X(i), Y(j) - 36; a = r.uniform(.85, 1.15); main_levee(e, [(x - 58 * a, y - 46), (x + r.normal(0, 4), y), (x + 56, y + 50 * a)], 8, 235, r, 2.5); main_levee(e, [(x + 54, y - 50 * a), (x, y + r.normal(0, 4)), (x - 56 * a, y + 48)], 8, 235, r, 2.5)
    i, j = dim(21); x, y = X(i), Y(j) - 36; [main_levee(e, [(x + (80 + 5 * t) * math.cos(t), y + (62 + 3 * t) * math.sin(t)) for t in np.linspace(p, p + 6.9, 40)], 9, 255, r, .8) for p in (.4, 1.5)]
    c = np.asarray(im, np.float32) / 255; c = c * (1 - .10 * champ(n, 11722, .8, 60) * (c.mean(2) < .55))[..., None]; m = np.asarray(enc, np.float32) / 255; c = mix(c, rgb(*bleu), m * (.72 + .25 * champ(n, 11723, 1.2, 40))); a = champ(n, 11721, 2.4, 1); c = mix(c, c * rgb(236, 208, 150), .35 + a * .6); ta = champ(n, 11724, 2.6, 2); an = np.exp(-((ta - .70) / .010) ** 2) * .7 + smooth(ta, .70, .78) * .25; c = mix(c, rgb(120, 78, 36), an * .55); g = np.clip(spectral(n, 11725, .6, 160) - 3.0, 0, 1); c = mix(c, rgb(70, 50, 30), g * .7)
    f = spectral(n, 11726, 1.2, 80); on = spectral(n, 11727, 2.8, 2, 14); save("calendrier_1989", c * (1 + f * .012)[..., None], f * .000012 + on * .00035 - m * .00006, .80 - an * .15, size=.40, ao_k=.3)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
