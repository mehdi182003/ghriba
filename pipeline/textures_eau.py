"""Materials of the washroom: celadon tiles, mouldy paint, floor of broken tiles, enamel of the bath, copper of the water heater, newspaper of November 1989. Same conventions as textures_maison.py.

`python pipeline/textures_eau.py [name ...]`
"""
import math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from textures_cuisine import *
from textures_maison import mat as mat_, ecailles

NOMS = []; TEX_ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "assets", "textures")


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


# ------------------------------------------------------------------ tiles, walls, floor
@mat(.60, "nouvelle matière : faïence céladon de 15 cm, douze carreaux ; la dernière rangée est vert bouteille (frise)", 2048)
def faience_eau():
    """Celadon glaze, crazed; hard water has dried on it, black mould sits along the edges. Bottom row: bottle green, for the border."""
    n = 2048; ci, x, y, b, _, t = seize(n, 14000, .15); rang = ci // 4; fr = rang == 3; vieux = np.where(fr, (ci % 4) / 5, ci / 11).astype(np.float32)
    big, ond, g_ = champ(n, 14001, 2.4, 2), spectral(n, 14002, 2.8, 6, 40), spectral(n, 14003, .8, 90); mou = champ(n, 14004, 2.0, 8, 90)
    c = mix(rgb(148, 176, 156), rgb(122, 154, 138), np.clip(mou * .8 + (t[..., 0] - .5) * .5, 0, 1)); c = mix(c, rgb(178, 194, 172), np.exp(-b / .0020) * .7); v_ = mix(rgb(24, 58, 46), rgb(38, 78, 60), mou); v_ = mix(v_, rgb(92, 120, 96), np.exp(-b / .0016) * .6); c = np.where(fr[..., None], v_, c).astype(np.float32); c = mix(c, rgb(150, 150, 108), (vieux * .30 + t[..., 1] * .12) * big * ~fr)
    tr = cracks(n, 1700, 14005, .0009, .003, .75) * smooth(vieux + (t[..., 2] - .5) * .6, .15, .6); c = mix(c, rgb(74, 70, 46), tr * .55)
    cal = champ(n, 14006, 1.8, 5, None, (1, .10)); ca = smooth(cal * .8 + vieux * .30, .58, .95); c = mix(c, rgb(186, 186, 168), ca * .42); cou = coulures(n, 14007, 44, 1.5, .14, .25); ro = cou * (.35 + .65 * smooth(vieux, .1, .6)); c = mix(c, rgb(122, 72, 34), ro * .60)
    moi = smooth(champ(n, 14008, 1.3, 22) * .60 + np.exp(-b / .0045) * (.35 + .35 * vieux), .66, .92); c = mix(c, rgb(34, 38, 28), moi * .80)
    ec = champ(n, 14009, 2.0, 14, 200); bord_ = np.exp(-b / (.0022 + .0045 * vieux)); ch = smooth(ec * .80 + bord_ * .34 * (.25 + vieux * (.5 + t[..., 3])), .97, .985); c = mix(c, mix(rgb(176, 150, 120), rgb(140, 112, 84), ec), ch); fis = cracks(n, 34, 14010, .0007, .010, .45) * smooth(vieux, .66, .82); c = mix(c, rgb(40, 36, 26), fis)
    h = -.0006 * np.exp(-b / .0016) + ond * .00006 + np.exp(-((b - .004) / .003) ** 2) * .00006 - ch * .0011 - fis * .0007 - tr * .00001 + ca * .00003; save("faience_eau", c * (1 + g_ * .006)[..., None], h, .08 + ca * .34 + moi * .40 + ch * .7 + tr * .10 + ro * .3 + fis * .3, size=.60, ao_k=.5)


@mat(2.0, "nouvelle matière : haut des murs de la salle d'eau, de 1,50 à 2,85 m", 2048)
def eau_haut():
    """Cream gloss paint over lime, never dry: blisters, long rust runs, black mould coming down from the ceiling. V = (height - 1.50) / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big, b2 = champ(n, 14021, 2.5, 1), champ(n, 14022, 1.9, 5); por = spectral(n, 14023, .9, 90); br = spectral(n, 14024, 1.4, 40, 700, (.06, 1)); c = mix(rgb(182, 180, 154), rgb(148, 148, 118), big) * (1 + por * .02 + br * .022)[..., None]
    ha = smooth(z, -.15, 1.10); cou = coulures(n, 14025, 50, 2.0, .24); c = mix(c, rgb(118, 78, 40), cou * .68 * (.35 + .65 * ha)); fin = coulures(n, 14026, 150, .9, .10, 0); c = mix(c, rgb(86, 78, 56), fin * .45)
    nu, rim = ecailles(n, 14027, .06 + .30 * smooth(b2 * .5 + ha * .6, .55, 1.0) + .10 * smooth(.25 - z, 0, .25)); chaux = mix(rgb(176, 170, 146), rgb(132, 122, 94), b2) * (1 + por * .05)[..., None]; c = mix(c, chaux, nu); c = mix(c, rgb(60, 52, 36), np.clip(blur(nu, 5) * (1 - nu), 0, 1) * .45)
    col = champ(n, 14028, 1.1, 30); m1 = champ(n, 14029, 2.0, 3); moi = smooth(col * .55 + m1 * .32 + ha * .42, .80, 1.02); pts = smooth(champ(n, 14030, .7, 70), .70, .86) * smooth(m1 * .5 + ha * .7, .45, .95); moi = np.clip(moi + pts * .8, 0, 1); c = mix(c, mix(rgb(26, 30, 22), rgb(52, 62, 40), col), moi * .88)
    fis = cracks(n, 13, 14031, .0005, .02, .42); c = mix(c, rgb(40, 34, 26), fis); clo = smooth(champ(n, 14032, 2.0, 16, 60), .80, .90) * (1 - nu)
    save("eau_haut", c, br * .00006 + por * .00004 - nu * .0005 + rim * .0011 + clo * .0010 - fis * .0010 + moi * .00006, .34 + smooth(big, .5, 1) * .10 + nu * .46 + moi * .42 - smooth(cou, .7, 1) * .08, size=2.0, ao_k=.8)


@mat(2.0, "nouvelle matière : plafond de la salle d'eau", 2048)
def eau_plafond():
    """Whitewash peeling in plates, brown rings of old leaks, mould in constellations."""
    n = 2048; a, b, g = champ(n, 14041, 2.4, 1), champ(n, 14042, 1.8, 6), champ(n, 14043, 2.4, 2, 24); por = spectral(n, 14044, .9, 90); c = mix(rgb(178, 172, 148), rgb(140, 132, 104), a) * (1 + por * .035)[..., None]; rr = g + (b - .5) * .06
    for s, k in ((.52, .36), (.64, .50), (.74, .62)):                          # three floods, three rings
        c = mix(c, rgb(112, 78, 44), smooth(rr, s - .13, s) * (1 - smooth(rr, s, s + .012)) * k)
    c = mix(c, rgb(128, 104, 68), smooth(rr, .74, .90) * .55); nu, rim = ecailles(n, 14045, .10 + .34 * smooth(rr, .50, .86)); pl = mix(rgb(142, 132, 108), rgb(106, 96, 76), b) * (1 + por * .06)[..., None]; c = mix(c, pl, nu); c = mix(c, rgb(46, 38, 26), np.clip(blur(nu, 6) * (1 - nu), 0, 1) * .6)
    col = champ(n, 14046, 1.0, 34); moi = np.clip(smooth(col * .60 + champ(n, 14047, 2.0, 3) * .55, .74, .92) + smooth(champ(n, 14048, .7, 70), .74, .88) * .6 * smooth(champ(n, 14049, 2.0, 3), .4, .8), 0, 1); c = mix(c, mix(rgb(24, 27, 20), rgb(58, 64, 44), col), moi * .85); fis = cracks(n, 12, 14050, .0006, .02, .5); c = mix(c, rgb(38, 32, 24), fis)
    save("eau_plafond", c, por * .00004 - nu * .0007 + rim * .0015 - fis * .0012 + smooth(champ(n, 14051, 2.0, 12, 50), .78, .90) * .0011 * (1 - nu), .86 + nu * .06, size=2.0, ao_k=.9)


@mat(1.2, "nouvelle matière : sol en carreaux cassés, scellés au ciment", 2048)
def gres_casse():
    """Broken tiles bedded in cement, the poor man's mosaic of the fifties: cream, oxblood, black, bottle green, some mustard."""
    n = 2048; d, i = voronoi(n, 420, 14061, 2, jitter=.80); e = (d[..., 1] - d[..., 0]) * .5 * 1.2; r = np.random.default_rng(14062); q = r.random(420).astype(np.float32); teinte = r.random((420, 3)).astype(np.float32)
    P = np.stack([rgb(176, 160, 126), rgb(96, 38, 30), rgb(34, 33, 32), rgb(44, 70, 58), rgb(158, 116, 50), rgb(150, 156, 144)]); k = np.select([q < .50, q < .68, q < .80, q < .89, q < .95], [0, 1, 2, 3, 4], 5); base = P[k][i].astype(np.float32); base = base * .72 + base.mean(-1, keepdims=True) * .22; base = base * (.86 + .24 * teinte[i][..., :1]) * (1 + (teinte[i] - .5) * .06)
    ond = spectral(n, 14063, 2.2, 10, 60); w = .0021 + .0009 * np.clip(ond, -1, 1); j = 1 - smooth(e, w, w + .0011); a, b, g_ = champ(n, 14064, 2.2, 2), champ(n, 14065, 1.8, 7), spectral(n, 14066, .9, 90); us = smooth(b * .7 + a * .4, .55, .95); c = base * (1 + g_ * .02)[..., None]; c = mix(c, c * .55 + rgb(120, 110, 88) * .45, us * .50)
    cim = mix(rgb(104, 98, 84), rgb(58, 54, 44), a) * (1 + g_ * .06)[..., None]; c = mix(c, cim, j); c = mix(c, rgb(36, 34, 24), np.exp(-np.clip(e - w, 0, 1) / .0028) * .45 * (1 - j)); sal = smooth(a * .75 + b * .35, .52, .95); c = mix(c, rgb(52, 45, 31), sal * .66); vert = smooth(champ(n, 14067, 1.6, 9) * .7 + j * .30, .72, .95) * smooth(a, .35, .7); c = mix(c, rgb(50, 60, 34), vert * .55); ec = smooth(champ(n, 14068, 1.5, 18) * .8 + np.exp(-np.clip(e - w, 0, 1) / .002) * .25, .90, .96) * (1 - j); c = mix(c, rgb(140, 118, 90), ec)
    inc = (teinte[i][..., 1] - .5) * .0010; save("gres_casse", c, (1 - j) * (.0011 + inc) - ec * .0008 + g_ * .00003 + ond * .00005, .20 + us * .26 + j * .55 + sal * .16 + ec * .4 + vert * .1, size=1.2, ao_k=.7)


# ------------------------------------------------------------------ bath, basin, heater
@mat(1.0, "nouvelle matière : émail intérieur de la baignoire et du lavabo (posé une fois : U autour, 0 sous le robinet ; V de la bonde, 0, au bord, 1)", 2048, True)
def email_bain():
    """White enamel round a bath: a beard of rust under the tap, tide marks of black water, bottom scoured dull, chips at the rim."""
    n = 2048; u, v = grid(n); z = 1 - v; du = np.minimum(u, 1 - u); a, b = champ(n, 14081, 2.3, 4, None, (1, .3)), champ(n, 14082, 1.8, 14, None, (1, .25)); g_ = spectral(n, 14083, .9, 90); c = mix(rgb(202, 200, 186), rgb(176, 170, 146), a) * (1 + g_ * .008)[..., None]; cou = .5 + .5 * coulures(n, 14084, 54, 2.6, .22, .5); w = (champ(n, 14085, 2.0, 3) - .5)
    for s, k, e in ((.700, .75, .006), (.655, .45, .004), (.610, .40, .005), (.520, .30, .004), (.430, .28, .004)):                    # tide marks
        l = z - s - w * .010; m = np.exp(-np.abs(l) / e) * (.4 + .6 * b) + smooth(-l, 0, .001) * np.exp(np.minimum(l, 0) / .05) * .30; c = mix(c, rgb(58, 48, 32), np.clip(m, 0, 1) * k)
    sous = smooth(.70 + w * .01 - z, 0, .004); c = mix(c, rgb(126, 112, 80), sous * (.22 + .30 * a)); c = mix(c, rgb(70, 60, 40), sous * smooth(cou, .55, .95) * .45)
    ro = np.exp(-(du / (.018 + .030 * (1 - z) + .012 * w)) ** 2) * smooth(z, .02, .5) * smooth(.965 - z, 0, .03) * (.55 + .45 * smooth(cou, .3, .8)); c = mix(c, rgb(146, 88, 38), np.clip(ro, 0, 1) * .85); c = mix(c, rgb(86, 44, 20), np.exp(-(du / .010) ** 2) * smooth(.93 - z, 0, .05) * .7); bon = np.exp(-(z / .055) ** 2); c = mix(c, rgb(78, 48, 26), bon * .75)
    fro = smooth(.30 - z + w * .15, 0, .22); ec = champ(n, 14086, 2.0, 30, 400, (1, .22)); ch = smooth(ec + np.exp(-np.abs(z - .985) / .012) * .22 + np.exp(-(du / .05) ** 2) * .06, .985, .995) * smooth(champ(n, 14089, 2.0, 5, 40, (1, .22)), .50, .62); au = np.clip(blur(ch, 9) * 2.0, 0, 1) * (1 - ch); c = mix(c, rgb(140, 84, 38), au * .7); c = mix(c, mix(rgb(40, 32, 28), rgb(88, 46, 24), b), ch); tr = cracks(n, 420, 14087, .0006, .004, .5); c = mix(c, rgb(110, 94, 62), tr * .30 * (1 - fro))
    save("email_bain", c, spectral(n, 14088, 2.6, 6, 40) * .00006 - ch * .0010 + g_ * .000008, .10 + fro * .34 + sous * .14 + np.clip(ro, 0, 1) * .22 + ch * .6 + bon * .2, size=1.5, ao_k=.4)


@mat(.80, "nouvelle matière : fonte peinte en vert d'eau, écaillée (extérieur de la baignoire)", 1024)
def fonte_bain():
    n = 1024; a, b = champ(n, 14101, 2.3, 2), champ(n, 14102, 1.8, 7); g_ = spectral(n, 14103, 1.0, 60); br = spectral(n, 14104, 1.4, 30, 300, (1, .10)); c = mix(rgb(98, 124, 112), rgb(74, 98, 88), a) * (1 + br * .03)[..., None]; cou = coulures(n, 14105, 40, 3.0, .16); c = mix(c, rgb(116, 66, 30), cou * .66); d, i = voronoi(n, 1500, 14106, 2, wobble=.002); r = np.random.default_rng(14106).random(1500).astype(np.float32)[i]; q = blur(((champ(n, 14107, 2.0, 4) * .78 + r * .22) > .66).astype(np.float32), .9); nu = smooth(q, .42, .58); ro = mix(rgb(52, 36, 28), rgb(110, 58, 28), b) * (1 + g_ * .08)[..., None]; c = mix(c, ro, nu); c = mix(c, rgb(98, 54, 26), np.clip(blur(nu, 5) * (1 - nu), 0, 1) * .8); sal = smooth(b, .6, .95); c = mix(c, rgb(46, 42, 32), sal * .35)
    save("fonte_bain", c, g_ * .00010 + br * .00004 - nu * .00035 + nu * g_ * .0001, .34 + nu * .50 + sal * .2 + smooth(cou, .6, 1) * .2, nu * .25, size=.80, ao_k=.7)


@mat(.80, "nouvelle matière : cuivre du chauffe-bain", 1024)
def cuivre_bain():
    """Copper sheet gone brown with steam; verdigris where water sat, bright where hands and rags pass."""
    n = 1024; a, b = champ(n, 14121, 2.3, 2), champ(n, 14122, 1.7, 7); g_ = spectral(n, 14123, .8, 70); bo = spectral(n, 14124, 2.4, 5, 20); c = mix(rgb(128, 72, 46), rgb(74, 42, 30), a) * (1 + g_ * .03)[..., None]; vif = smooth(champ(n, 14125, 2.1, 3), .66, .9); c = mix(c, rgb(196, 122, 84), vif * .65); cou = coulures(n, 14126, 46, 4.0, .22, .8); t = smooth(cou * .80 + (b - .5) * .7 * (cou > .05), .16, .62); c = mix(c, mix(rgb(70, 118, 98), rgb(112, 148, 124), b), t * .85); no = smooth(b * (1 - a) * 2, .5, .95); c = mix(c, rgb(34, 24, 20), no * .5); ray = np.clip(spectral(n, 14127, .5, 20, None, (1, .04)) - 2.3, 0, 1); c = mix(c, rgb(200, 134, 98), ray * .5)
    save("cuivre_bain", c, bo * .00025 + g_ * .00001 + t * .00010 * (1 + g_) - ray * .00005, .30 + a * .12 - vif * .10 + t * .48 + no * .2, 1 - t * .85 - no * .2, size=.80, ao_k=.5)


@mat(.72, "nouvelle matière : grès émaillé du cabinet à la turque (posé une fois, vu de dessus)", 1024, True)
def gres_turc():
    """Glazed stoneware tray seen from above, 72 cm: scale and rust from the hole towards the flush, dull where feet stand."""
    n = 1024; u, v = grid(n); x, y = (u - .5) * .72, (.5 - v) * .72; a, b = champ(n, 14141, 2.2, 2), champ(n, 14142, 1.8, 6); g_ = spectral(n, 14143, .9, 70); c = mix(rgb(196, 192, 176), rgb(166, 158, 132), a) * (1 + g_ * .01)[..., None]; r = np.hypot(x, y + .17); w = (b - .5) * .07; tr = np.exp(-(np.maximum(0, np.abs(x) - .05 + w) / .035) ** 2) * smooth(y, -.20, -.10) * smooth(.33 - y, 0, .05); c = mix(c, rgb(156, 116, 60), np.clip(tr * (.35 + .8 * b), 0, 1) * .75); c = mix(c, rgb(92, 62, 32), smooth(.135 - r + w, 0, .07) * .85); pi = np.exp(-(np.maximum(0, np.abs(np.abs(x) - .155) - .045) / .02) ** 2 - (np.maximum(0, np.abs(y - .02) - .11) / .02) ** 2); c = mix(c, rgb(112, 106, 90), pi * .45); bo = np.minimum(.36 - np.abs(x), .36 - np.abs(y)); c = mix(c, rgb(66, 60, 42), np.exp(-bo / .016) * (.4 + .5 * b)); ch = smooth(champ(n, 14144, 2.0, 10, 160) + np.exp(-bo / .02) * .10, .93, .95); c = mix(c, rgb(122, 102, 78), ch); fis = cracks(n, 9, 14145, .0009, .02, .55); c = mix(c, rgb(44, 36, 26), fis)
    save("gres_turc", c, spectral(n, 14146, 2.4, 6, 30) * .00008 - ch * .0009 - fis * .0008, .14 + np.clip(tr, 0, 1) * .35 + pi * .30 + ch * .6 + np.exp(-bo / .016) * .4, size=.72, ao_k=.5)


@mat(.40, "nouvelle matière : verre martelé (lames du fenestron)", 1024)
def verre_martele():
    """Cathedral glass, hammered on one side, soap and dust on it. Alpha is not used: make it translucent in the engine."""
    n = 1024; d, i = voronoi(n, 900, 14161, 2, jitter=.8); m = 1 - np.clip(d[..., 0] / .028, 0, 1) ** 2; a, b = champ(n, 14162, 2.2, 2), champ(n, 14163, 1.7, 9, None, (1, .15)); c = mix(rgb(150, 164, 152), rgb(118, 130, 112), a); sa = smooth(b * .7 + a * .4, .52, .95); c = mix(c, rgb(150, 142, 118), sa * .6); save("verre_martele", c, m * .0009, .10 + sa * .55, size=.40, ao_k=.4)


# ------------------------------------------------------------------ cloth, paper
@mat(2.0, "nouvelle matière : rideau de douche en toile plastifiée (V = hauteur depuis l'ourlet), deux faces", 2048)
def toile_bain():
    """Oilcloth curtain of the sixties: fish in faded blue between lines of waves; mould climbing from the hem, yellowed folds."""
    n = 2048; k = 2; s = n * k; im = Image.new("L", (s, s), 0); d = ImageDraw.Draw(im); im2 = Image.new("L", (s, s), 0); d2 = ImageDraw.Draw(im2); pas = s // 8
    def poisson(cx, cy, e, sens):
        P = lambda x, y: (cx + sens * x * e, cy + y * e); co = [P(.50 * math.cos(t), .20 * math.sin(t) * (1 + .15 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 40)]; d.polygon(co, fill=255); d.polygon([P(-.42, 0), P(-.72, -.20), P(-.63, 0), P(-.72, .20)], fill=255); d.polygon([P(-.10, -.17), P(.05, -.33), P(.20, -.17)], fill=255); d.polygon([P(-.02, .17), P(.03, .29), P(.14, .16)], fill=255)
        x, y = P(.33, -.045); r = .036 * e; d.ellipse((x - r, y - r, x + r, y + r), fill=0); d.line([P(.20 + .035 * math.cos(t), .17 * math.sin(t)) for t in np.linspace(-1.3, 1.3, 12)], fill=0, width=int(.018 * e))
        for i in range(3):                                                     # scales left bare
            for j in (-1, 0, 1):
                d.line([P(.07 - i * .13 + .04 * math.cos(t), j * .085 + .040 * math.sin(t)) for t in np.linspace(-1.4, 1.4, 9)], fill=0, width=int(.014 * e))
    for j in range(8):
        for i in range(-1, 9):
            cx, cy = (i + .5 * (j % 2) + .25) * pas, (j + .42) * pas; poisson(cx, cy, pas * .52, 1 if j % 2 else -1)
        for q, (y, w) in enumerate(((j + .80, .020), (j + .87, .010))):        # two waves under each row
            d2.line([(x, (y + .035 * math.sin(x / pas * 4 * math.pi + q * 1.2)) * pas) for x in range(-20, s + 20, 12)], fill=255, width=int(w * pas), joint="curve")
    enc, on = (np.asarray(q.resize((n, n), Image.LANCZOS), np.float32) / 255 for q in (im, im2)); u, v = grid(n); z = (1 - v) * 2.0; a, b = champ(n, 14181, 2.3, 1), champ(n, 14182, 1.8, 6); g_ = spectral(n, 14183, .8, 90); pli = champ(n, 14184, 1.6, 8, None, (1, .03)); c = mix(rgb(190, 184, 160), rgb(164, 152, 118), a) * (1 + g_ * .008)[..., None]; pa = (.55 + .40 * b) * (1 - .35 * smooth(pli, .6, .9)); c = mix(c, rgb(58, 92, 112), enc * pa); c = mix(c, rgb(76, 122, 112), on * pa); c = mix(c, rgb(140, 112, 66), smooth(pli, .62, .95) * .40)
    bas = smooth(.42 - z + (b - .5) * .45, 0, .40); col = champ(n, 14185, 1.1, 30); moi = np.clip(smooth(col * .7 + bas * .55, .66, .92) + smooth(champ(n, 14186, .7, 70), .74, .88) * bas, 0, 1); c = mix(c, mix(rgb(30, 32, 22), rgb(66, 60, 38), col), moi * .85); c = mix(c, rgb(116, 72, 34), bas * .30); sa = champ(n, 14187, 2.0, 3, None, (1, .25)); c = mix(c, rgb(196, 192, 176), smooth(sa, .62, .9) * .25)
    save("toile_bain", c, g_ * .00001 + enc * .00002 + (pli - .5) * .0004 + spectral(n, 14188, 2.0, 8, 60) * .0001, .26 + smooth(sa, .5, .9) * .22 + moi * .40, size=2.0, ao_k=.3)


@mat(.10, "nouvelle matière : résine rose (dentier)", 512)
def resine_rose():
    n = 512; a, b = champ(n, 14211, 2.2, 3), champ(n, 14212, 1.8, 12); f = np.clip(spectral(n, 14213, .8, 30, None, (1, .3)) - 1.6, 0, 1); c = mix(rgb(168, 88, 84), rgb(140, 66, 64), a); c = mix(c, rgb(120, 34, 38), f * .6); c = mix(c, rgb(150, 116, 84), smooth(b, .6, .9) * .4); save("resine_rose", c, spectral(n, 14214, 2.2, 8, 60) * .00004, .22 + b * .12, size=.10, ao_k=.4)


@mat(.20, "nouvelle matière : cheveux noirs mouillés, en mèches (V le long de la mèche)", 512)
def cheveux_mouilles():
    n = 512; f, g = champ(n, 14215, 1.0, 40, None, (.03, 1)), champ(n, 14216, 1.6, 8, None, (.05, 1)); f2, g2 = champ(n, 14217, 1.0, 40, None, (1, .03)), champ(n, 14218, 2.0, 3); k = f * .5 + f2 * .5; c = mix(rgb(20, 16, 15), rgb(54, 42, 36), smooth(k, .45, .85)); c = mix(c, rgb(92, 76, 62), smooth(k * .7 + g * .3, .70, .92) * .5); c = mix(c, rgb(70, 64, 46), smooth(g2, .7, .95) * .25); save("cheveux_mouilles", c, (k - .5) * .0005, .20 + g2 * .20, size=.20, ao_k=.8)


@mat(None, "nouvelle matière : mèches noires trempées (découpe alpha), d'après cheveux_meches", 1024)
def cheveux_trempes():
    from PIL import Image
    d = lambda k: os.path.join(TEX_, "cheveux_meches_%s.webp" % k); a = Image.open(d("albedo")); c = np.asarray(a.convert("RGB"), float) / 255; g = c.mean(2, keepdims=True); c = np.clip((c * .35 + g * .65) * np.array((.40, .36, .34)), 0, 1); im = Image.fromarray((c * 255).astype("uint8")); im.putalpha(a.split()[-1]) if a.mode == "RGBA" else None; im.save(os.path.join(TEX_, "cheveux_trempes_albedo.webp"), quality=92, method=6, exact=True)
    Image.open(d("normal")).save(os.path.join(TEX_, "cheveux_trempes_normal.webp"), quality=92, method=6); o = np.asarray(Image.open(d("orm")).convert("RGB")).copy(); o[..., 1] = (o[..., 1] * .45).astype("uint8"); Image.fromarray(o).save(os.path.join(TEX_, "cheveux_trempes_orm.webp"), quality=92, method=6)


@mat(.10, "nouvelle matière : crêpe noir du gant de gommage", 512)
def crepe_noir():
    n = 512; u, v = grid(n); w = spectral(n, 14201, 1.6, 10, 60, (1, .3)); a = champ(n, 14202, 2.0, 3); f = np.sin(u * 2 * np.pi * 40 + w * 1.6) * .5 + .5; g = np.sin(v * 2 * np.pi * 64 + w) * .5 + .5; c = mix(rgb(44, 40, 38), rgb(24, 22, 22), f * g) * (1 + (a - .5) * .25)[..., None]; c = mix(c, rgb(132, 126, 110), smooth(champ(n, 14203, 1.2, 20), .70, .9) * .35); save("crepe_noir", c, f * .00045 + g * .00012, .88, size=.10, ao_k=1.0)


BASE = {"é": ("e", 1), "É": ("E", 1), "è": ("e", -1), "È": ("E", -1), "à": ("a", -1), "À": ("A", -1), "ê": ("e", 0), "Ê": ("E", 0), "î": ("i", 0), "ô": ("o", 0), "û": ("u", 0), "ç": ("c", 2), "’": ("'", None), "œ": ("oe", None)}


def texte(d, x, y, t, k, col, a="mm", g=0):
    """The built-in font has no accents: they are drawn by hand over the plain letters. Returns the width."""
    f = ImageFont.load_default(k); nu = "".join(BASE.get(c, (c,))[0] for c in t); d.text((x, y), nu, font=f, anchor=a, fill=col, stroke_width=g, stroke_fill=col); l = d.textlength(nu, font=f); x0 = x - (l / 2 if a[0] == "m" else l if a[0] == "r" else 0); ym = y if a[1] == "m" else y + k * .55; p = ""
    for c in t:
        b, sens = BASE.get(c, (c, None))
        if sens is not None:
            cx = x0 + d.textlength(p, font=f) + d.textlength(b, font=f) / 2; h = k * (.44 if b.isupper() else .34); e = max(1, int(k * .075) + g); q = k * .11
            if sens == 2:
                d.line([(cx, ym + k * .30), (cx + q * .5, ym + k * .38), (cx - q * .3, ym + k * .44)], fill=col, width=e)
            else:
                d.line([(cx - q, ym - h - q * .8), (cx, ym - h - q * 2.0), (cx + q, ym - h - q * .8)] if sens == 0 else [(cx - q * .6 * sens, ym - h - q * .3), (cx + q * .9 * sens, ym - h - q * 1.7)], fill=col, width=e, joint="curve")
        p += b
    return l


def colonne(d, x, y, w, h, corps, col, r, texte_=None, inter=1.32):
    """A justified column of small print. Without a text, words drawn from the ordinary vocabulary of a local page."""
    f = ImageFont.load_default(corps); M = "la commune les travaux de réfection route hier matin par le comité population eau courant depuis plusieurs semaines nos lecteurs signalent que chute neige les services ont repris marché prix huile olive récolte cette année bonne sera selon paysans village école maîtres rentrée transport car ligne supprimée jeudi vendredi attente devant bureau nouvelle poste téléphone panne source captage conduite des habitants demandent réponse à leur lettre restée sans suite match résultat terrain pluie remis dimanche".split()
    L = texte_.split() if texte_ else None; i = 0; yy = y
    while yy + corps < y + h:
        m, l = [], 0
        while True:
            if L is not None and i >= len(L):
                break
            q = L[i] if L is not None else r.choice(M); lq = d.textlength("".join(BASE.get(c, (c,))[0] for c in q), font=f)
            if l + lq + len(m) * corps * .26 > w:
                break
            m.append((q, lq)); l += lq; i += 1
        if not m:
            break
        fin = L is not None and i >= len(L) or L is None and r.random() < .08; e = corps * .28 if fin or len(m) < 2 else (w - l) / (len(m) - 1); xx = x
        for q, lq in m[:max(2, int(len(m) * r.random())) if fin and L is None else None]:
            texte(d, xx, yy, q, corps, col, "la"); xx += lq + e
        yy += corps * inter
    return yy


# ------------------------------------------------------------------ marks and labels
@mat(.60, "nouvelle matière : griffures sur la porte, côté intérieur (découpées par l'alpha, posées une fois)", 1024, True)
def griffures():
    """Finger marks dug through the paint, always five by five, deeper and lower as they go; the last ones are dark."""
    n = 1024; r = random.Random(14241); k = 2; im, br = Image.new("L", (n * k, n * k), 0), Image.new("L", (n * k, n * k), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(br)
    for t in range(9):
        cx, cy, l, an = r.uniform(.24, .72), .10 + t * .070 + r.uniform(-.02, .02), r.uniform(.16, .30), r.uniform(-.22, .22)
        for i in range(5):
            if i == 0 and r.random() < .5:
                continue
            x, y, L = cx + (i - 2) * .042 + r.uniform(-.004, .004), cy + abs(i - 2.4) * .016, l * (.72 + .28 * math.sin((i + .8) / 5.2 * math.pi)); P = [((x + math.sin(an) * q * L + .004 * math.sin(q * 7 + t + i) + .0015 * r.uniform(-1, 1)) * n * k, (y + q * L) * n * k) for q in np.linspace(0, 1, 26)]
            for a in range(25):
                s = a / 25; w = (4 + 9 * math.sin(math.pi * min(1, s * 1.5 + .1))) * (.7 + .08 * t); d.line((P[a], P[a + 1]), fill=int(255 * min(1, .45 + .08 * t) * (1 - .75 * s ** 3)), width=max(2, int(w)))
                if t > 4 and s > .1:
                    e.line((P[a], P[a + 1]), fill=int(200 * (t - 4) / 4 * (1 - s)), width=max(2, int(w * 1.4)))
    g, sa = (np.asarray(q.resize((n, n), Image.LANCZOS), np.float32) / 255 for q in (im, br)); f = champ(n, 14242, 1.4, 20, None, (1, .15)); al = np.clip(g * 1.3 * (.55 + .75 * f), 0, 1); al = smooth(al, .22, .50); bo = rgb(158, 128, 88); c = mix(np.broadcast_to(bo, (n, n, 3)).astype(np.float32), rgb(104, 78, 50), f); c = mix(c, rgb(50, 18, 12), np.clip(blur(sa, 2) * 1.2, 0, 1) * .85); save("griffures", c, -blur(al, 1) * .0012, .85, size=.60, ao_k=.6, alpha=np.clip(np.maximum(al, blur(sa, 2) * .8), 0, 1))


PAPIERS_E = {"lessive": (0, 0, 460, 640), "lessive_cote": (460, 0, 160, 640), "javel": (640, 0, 420, 420), "dentifrice": (1080, 0, 720, 200), "poudre": (1080, 220, 400, 400), "ghassoul": (1500, 220, 400, 400), "savon": (640, 440, 420, 220), "kraft": (0, 680, 400, 400), "allumettes": (420, 700, 300, 200)}


@mat(.36, "nouvelle matière : bois mouillé de la salle d'eau (tabouret, caillebotis)", 1024)
def bois_mouille():
    """Pine that never dries: brown, swollen grain standing up, black where water stays, a grey film of soap where it is scrubbed."""
    n = 1024; ring, pore, soie, e = veines(n, 15871, 10, 1.0, .12); f = spectral(n, 15875, 1.0, 50, None, (1, .02)); a = champ(n, 15876, 2.2, 2); b = champ(n, 15877, 1.6, 7); noir = smooth(a * .62 + b * .38, .56, .78); sav = smooth(champ(n, 15878, 2.0, 2) * .6 + b * .4, .58, .80) * (1 - noir)
    c = mix(rgb(120, 91, 62), rgb(68, 46, 30), np.clip(ring * .85 + (e - .5) * .35, 0, 1)) * (.92 + .16 * soie + f * .05)[..., None]; c = mix(c, rgb(44, 32, 23), pore * .7); c = mix(c, rgb(31, 26, 21), noir * (.62 + .25 * ring)); c = mix(c, rgb(176, 166, 146), sav * (.22 + .24 * (1 - ring)))
    fe = smooth(spectral(n, 15880, .8, 8, None, (1, .018)), 2.05, 2.5); c = mix(c, rgb(20, 15, 11), fe * .9)
    h = ring * .00030 + f * .00004 - pore * .00010 - fe * .0009 + b * .00018; save("bois_mouille", c, h, .62 - noir * .22 + sav * .20 + ring * .04, size=.36, ao_k=.5)


def brins_(A_, C, H, rg, x, ok, w, z, c):
    """One hair drawn from top to bottom. x: column for each row (it may wrap); w: half width in pixels; z: height rank."""
    n = A_.shape[0]; y = np.arange(n)
    for d in range(-4, 5):
        xi = np.floor(x).astype(int) + d; q = np.abs(xi + .5 - x) / np.maximum(w, .3); e = np.clip((1.25 - q) * np.maximum(w, .3), 0, 1) * ok; h = (z + .5 * np.sqrt(np.clip(1 - q * q, 0, 1)) * np.clip(w / 2, .3, 1.4)) * (e > .3); m = (xi >= 0) & (xi < A_.shape[1])
        yy, xx, e, h = y[m], xi[m], e[m], h[m]; sur = h > H[yy, xx]; yy, xx, h, e2 = yy[sur], xx[sur], h[sur], e[sur]; H[yy, xx] = h; C[yy, xx] = c; A_[yy, xx] = np.maximum(A_[yy, xx], e2)


def noir_mouille(rg):
    g = rg.random(); c = mix(rgb(7, 6, 6), rgb(27, 20, 17), np.float32(rg.random() ** 1.4)); return c if g > .05 else mix(rgb(44, 33, 26), rgb(74, 66, 58), np.float32(rg.random()))


@mat(.05, "nouvelle matière : cheveux noirs trempés, serrés (V le long de la mèche, une image pour 36 cm)", 1024)
def cheveux_noyes():
    n = 1024; A_, C, H = np.zeros((n, 3 * n), np.float32), np.zeros((n, 3 * n, 3), np.float32), np.zeros((n, 3 * n), np.float32); rg = np.random.default_rng(14230); t = np.arange(n) / n * 2 * np.pi
    gx = np.arange(n) / n * 2 * np.pi; relief = .5 + .28 * np.sin(gx * 5 + 1) + .22 * np.sin(gx * 11 + 2) + .12 * np.sin(gx * 23)          # locks inside the lock
    for k in range(1500):
        x0 = rg.uniform(0, n); g = relief[int(x0)]; a = rg.normal(0, 1, 4) * (13, 7, 3.5, 1.8); p = rg.uniform(0, 6.28, 4); x = x0 + sum(a[i] * np.sin(t * (i + 1) + p[i]) for i in range(4)) + 8 * np.sin(t + gx[int(x0)] * 2); c = noir_mouille(rg); w = np.full(n, rg.uniform(1.1, 2.6)); z = g * 2.2 + rg.random() * 1.6
        for d in (0, n, 2 * n):
            brins_(A_, C, H, rg, x + d, np.ones(n, bool), w, z, c)
    C, H = C[:, n:2 * n], H[:, n:2 * n]; C[H <= 0] = rgb(5, 4, 4); f = champ(n, 14231, 1.4, 6, None, (1, .2)); xx = (np.arange(n)[None] + 14 * np.sin(t[:, None] + 1) + 6 * np.sin(2 * t[:, None] + 2)) / n * 2 * np.pi; gros = np.zeros((n, n), np.float32)
    for fq, am, ph in ((13, .30, 0), (21, .30, 2), (34, .24, 4), (55, .16, 1)):   # bundles of a millimetre or two, the ones seen from a step away
        gros += am * np.abs(np.sin(xx * fq / 2 + ph + .8 * np.sin(t[:, None] * 2 + ph * 3)))
    creux = 1 - smooth(gros, .18, .62); save("cheveux_noyes", C * ((.55 + .45 * norm01(H)) * (1 - .55 * creux))[..., None], H * .000045 + gros * .00042, .27 + .16 * f + .22 * creux + .10 * (1 - norm01(H)), size=.05, ao_k=.9)


@mat(.05, "nouvelle matière : fines mèches trempées, brin par brin (découpe alpha, quatre mèches côte à côte, pointes en haut)", 1024)
def cheveux_noyes_brins():
    n = 1024; A_, C, H = np.zeros((n, n), np.float32), np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); rg = np.random.default_rng(14240); t = 1 - np.arange(n) / n                 # t: 0 at the root, 1 at the tip (row 0)
    for col, (nb_, gr) in enumerate(((120, 4), (70, 5), (30, 6), (11, 5))):
        cx = (col + .5) * n / 4; G = [(rg.uniform(-.80, .80), rg.uniform(.80, 1.0), rg.uniform(0, 6.28, 3), rg.uniform(.05, .16)) for _ in range(gr)]
        for k in range(nb_):
            c0, bout, ph, am = G[k % gr]; o0 = rg.normal(0, .15 if col < 2 else .10); ouvre = np.sin(np.pi * np.clip(t * .9 + .12, 0, 1)) ** .6; colle = np.clip((bout - t) / .35, 0, 1) ** .7; p = rg.uniform(0, 6.28, 2)
            x = c0 * (.80 + .20 * ouvre) + am * np.sin(t * 5.2 + ph[0]) + .5 * am * np.sin(t * 13 + ph[1]) + o0 * colle * (.8 + .5 * np.sin(t * 7 + p[0])) + .022 * np.sin(t * 24 + p[1])
            if rg.random() < .10:                                              # a hair that leaves its lock
                x = x + rg.choice((-1, 1)) * .35 * np.clip((t - rg.uniform(.2, .7)) * 1.8, 0, 1) ** 1.5
            a = -.02 if rg.random() < .8 else rg.uniform(0, .4); b = bout * (1 if rg.random() < .6 else rg.uniform(.7, 1)); w = rg.uniform(.8, 1.7) * np.clip((b - t) * 14, .35, 1); brins_(A_, C, H, rg, cx + np.clip(x, -1.02, 1.02) * n / 8 * .93, (t > a) & (t < b), w, 1 + rg.random() * 2, noir_mouille(rg))
    C[A_ <= .02] = rgb(14, 11, 10); save("cheveux_noyes_brins", C, H * .000055, np.full((n, n), .27, np.float32), size=.05, ao_k=0, alpha=np.clip(A_ * 1.6, 0, 1))


@mat(.80, "nouvelle matière : eau répandue sur le carrelage, à poser en décalque (alpha progressif)", 1024)
def eau_repandue():
    """Thin film with a rounded edge, drops around. It runs from the bottom of the picture to the middle of the top."""
    n = 1024; u, v = grid(n); y = 1 - v; a, b, f = champ(n, 14250, 2.0, 2, 7), champ(n, 14251, 2.0, 6, 16), champ(n, 14252, 1.2, 40); ax = .5 + .05 * np.sin(y * 7 + 1); w = np.interp(y, [0, .10, .25, .45, .65, .85, .93, 1], [.10, .20, .27, .20, .15, .14, .09, 0]); d = np.abs(u - ax) - w - (a - .5) * .30 - (b - .5) * .09
    d = np.maximum(d, .03 - np.minimum(y, 1 - y) + (b - .5) * .03); al = 1 - smooth(d, -.004, .003); h = np.sqrt(np.clip(-d, 0, .022) / .022) * .0010; r = np.random.default_rng(14253)
    for _ in range(90):
        cx, cy, R_ = r.uniform(.08, .92), r.uniform(.06, .94), min(.016, r.gamma(1.6, .0026)); q = np.hypot(u - cx, (y - cy) * r.uniform(.8, 1.2)) - R_; al = np.maximum(al, 1 - smooth(q, -.0015, .001)); h = np.maximum(h, np.sqrt(np.clip(-q, 0, R_) / R_) * min(.0010, R_ * .10))
    al[:6] = al[-6:] = 0; al[:, :6] = al[:, -6:] = 0; C = mix(rgb(58, 56, 46), rgb(38, 34, 28), smooth(-d, .02, .16)); save("eau_repandue", C, h, .045 + .03 * f, size=.80, ao_k=0, alpha=np.clip(al * (.40 + .16 * smooth(-d, .01, .14)), 0, 1))


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
