"""Materials of the village school, shut on Monday 21 November 1988 in the middle of a lesson: walls, floor, blackboard, register, map, slates, smocks. Texts: docs/TEXTES.md.

`python pipeline/textures_ecole.py [name ...]`
"""
from textures_cuisine import *
from textures_cuisine import mat as _mat
from imprimerie import Etiquette, griffonne
from lettres import largeur as lettres_l
import arabe, random

NOMS = []; PI = math.pi


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


# ------------------------------------------------------------------ walls and floor
@mat(2.0, "nouvelle matière : bas des murs de l'école, de 0 à 1,40 m", 2048)
def ecole_bas():
    """Green oil paint, a darker line on top: rubbed by coats, knocked by desks, scratched with a nail, dry leaves' dust at the foot. V = height / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, 18101, 2.5, 1); br = spectral(n, 18102, 1.3, 40, 900, (.05, 1)); br2 = spectral(n, 18103, 1.6, 8, 120, (.10, 1)); por = spectral(n, 18104, 1.0, 90)
    c = mix(rgb(102, 116, 94), rgb(122, 132, 106), big) * (1 + br * .028 + br2 * .026)[..., None]; fro = smooth(champ(n, 18105, 2.0, 3) * np.exp(-((z - .95) / .30) ** 2) * 1.25, .52, .95); c = mix(c, rgb(142, 152, 124), fro * .5); hum = smooth(.62 - z + (champ(n, 18106, 2.2, 2) - .5) * .62, 0, .62)
    nu, rim = ecailles(n, 18107, .08 + hum * .56); nu2, _ = ecailles(n, 18108, .10 + hum * .46); nu2 = nu2 * nu; cre = mix(rgb(178, 164, 126), rgb(150, 132, 96), big) * (1 + br2 * .04)[..., None]; plat = mix(rgb(156, 142, 118), rgb(112, 98, 78), champ(n, 18109, 1.9, 5)) * (1 + por * .05)[..., None]; c = mix(c, cre, nu); c = mix(c, plat, nu2); c = mix(c, rgb(46, 54, 44), np.clip(blur(nu, 5) * (1 - nu) * .7, 0, 1) * .5)
    choc = np.clip(spectral(n, 18110, .5, 14, None, (.05, 1)) - 2.2, 0, 1) * np.exp(-((z - .72) / .05) ** 2); c = mix(c, rgb(174, 164, 138), np.clip(choc * 1.8, 0, 1) * .85)
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); r = random.Random(18111); K = n / 2.0                    # what children scratch in paint while they wait
    for k in range(26):
        x, y = r.uniform(.05, 1.9), r.uniform(.45, 1.15); t = r.uniform(.03, .07); q = lambda P, w=2: d.line([((x + a * t) * K, n - (y + b * t) * K) for a, b in P], fill=255, width=w, joint="curve"); s = r.randrange(6)
        if s == 0:
            [q([(i * .25, 0), (i * .25 + .04, 1)]) for i in range(4)]; q([(-.15, .2), (.95, .8)])                         # tally
        elif s == 1:
            q([(0, 0), (0, .7), (.4, 1.1), (.8, .7), (.8, 0), (0, 0)]); q([(.3, 0), (.3, .4), (.5, .4), (.5, 0)])             # house
        elif s == 2:
            q([(math.cos(a) * .3, 1 + math.sin(a) * .3) for a in np.linspace(0, 6.3, 14)]); q([(0, .7), (0, 0), (-.3, -.6)]); q([(0, 0), (.3, -.6)]); q([(-.4, .4), (.4, .4)])
        elif s == 3:
            arabe.poser(d, r.choice(("سمير", "كهينة", "رابح", "يوسف")), x * K, n - y * K, t * .8 * K, gras=.16, carre=False, tremble=.10, graine=k)
        elif s == 4:
            q([(math.cos(a) * .5, math.sin(a) * .5) for a in np.linspace(0, 6.3, 18)]); q([(-.7, 0), (.7, 0)]); q([(0, -.7), (0, .7)])
        else:
            q([(0, 0), (.9, .15), (.2, .5), (1.1, .7)])
    gr = np.asarray(im, np.float32) / 255 * (1 - nu); c = mix(c, rgb(186, 176, 146), gr * .75)
    fis = cracks(n, 14, 18112, .00055, .02, .42); c = mix(c, rgb(34, 36, 30), fis); bas = smooth(.16 - z + (champ(n, 18113, 1.8, 6) - .5) * .12, 0, .16); c = mix(c, rgb(58, 46, 32), bas * .7); po = smooth(champ(n, 18114, 1.8, 3), .45, .95); c = mix(c, rgb(140, 132, 108), po * .22)
    lig = smooth(z + br2 * .0009, 1.352, 1.3535) * (1 - smooth(z + br * .0006, 1.392, 1.3932)); c = mix(c, rgb(44, 66, 48), lig * (1 - nu) * (1 - .8 * smooth(champ(n, 18115, 1.4, 14), .72, .86)))
    save("ecole_bas", c, br * .00005 + br2 * .00010 + por * .00002 * (1 + nu2 * 4) - nu * .00028 - nu2 * .00035 + rim * .00055 - gr * .00022 - fis * .0010, .30 + po * .26 + fro * .10 + nu * .30 + nu2 * .2 + bas * .3 + choc * .2, size=2.0, ao_k=.7)


@mat(2.0, "nouvelle matière : haut des murs de l'école, de 1,40 à 3,30 m", 2048)
def ecole_haut():
    """White distemper gone yellow; the roof has been leaking for a year: tide lines, black mould, long dirty runs, plaster showing. V = (height - 1.40) / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, 18141, 2.6, 1); pin = spectral(n, 18142, 1.4, 50, 700, (1, .07)); por = spectral(n, 18143, .9, 90); tal = champ(n, 18144, 2.0, 4, 90, (1, .5)); c = mix(rgb(198, 188, 160), rgb(174, 158, 122), big) * (1 + pin * .024 + por * .018)[..., None]
    nap = champ(n, 18145, 2.3, 2) + (champ(n, 18146, 1.7, 9) - .5) * .06; eau = smooth(z, .55, 1.75) * .62 + nap * .52; an = smooth(eau, .60, .72) * .35 + smooth(eau, .72, .728) * (1 - smooth(eau, .728, .76)) * .55 + smooth(eau, .84, .846) * (1 - smooth(eau, .846, .88)) * .5; c = mix(c, rgb(126, 92, 50), np.clip(an, 0, 1) * .62)
    cou = coulures(n, 18147, 55, 1.8, .34); c = mix(c, rgb(86, 68, 42), cou * .55 * smooth(eau, .45, .8)); moi = smooth(champ(n, 18148, 1.2, 24) * .60 + smooth(z, 1.0, 1.75) * .46, .74, .92); c = mix(c, rgb(38, 40, 32), moi * .66)
    nu, rim = ecailles(n, 18149, .06 + .26 * smooth(tal, .7, 1) + .30 * smooth(eau, .72, 1.0)); pl = mix(rgb(178, 166, 138), rgb(136, 120, 94), tal) * (1 + por * .05)[..., None]; c = mix(c, pl, nu); c = mix(c, rgb(74, 62, 42), np.clip(blur(nu, 5) * (1 - nu), 0, 1) * .4); fis = cracks(n, 14, 18150, .0006, .02, .42); c = mix(c, rgb(46, 38, 28), fis); c = c * (1 - .10 * np.exp(-z / .05))[..., None]
    save("ecole_haut", c, pin * .00007 + por * .000035 - nu * .0005 + rim * .0009 - fis * .0010 + smooth(cou, .7, 1) * .00010, .84 - smooth(cou, .7, 1) * .10 + nu * .06, size=2.0, ao_k=.8)


@mat(1.0, "nouvelle matière : carreaux de ciment de l'école, seize carreaux de 25 cm", 2048)
def ecole_carreaux():
    """Plain cement tiles, grey and ox-blood, laid as a chequerboard; the feet of twenty children have eaten the colour, chalk and dust fill the pits."""
    n = 2048; ci, x, y, b, vieux, t = seize(n, 18160, .25); p = ((ci % 4) + (ci // 4)) % 2; g_ = spectral(n, 18161, .9, 70); a = champ(n, 18162, 2.2, 2); gris = mix(rgb(132, 128, 114), rgb(108, 104, 92), a); bor = mix(rgb(98, 60, 50), rgb(78, 50, 42), a); c = np.where(p[..., None] > .5, bor, gris) * (.86 + .22 * t[..., :1]) * (1 + g_ * .05)[..., None]
    us = smooth(champ(n, 18163, 2.0, 3) * .7 + t[..., 1] * .4, .52, 1.0); c = mix(c, rgb(138, 122, 100), us * .52); gran = smooth(spectral(n, 18164, .4, 160), 1.6, 2.4); c = mix(c, rgb(162, 154, 136), gran * .30 * us); coin = np.exp(-b / .008); c = mix(c, rgb(46, 38, 30), coin * .55)
    ec = smooth(champ(n, 18165, 1.5, 14) * .7 + np.exp(-b / .010) * .42, .80, .88); c = mix(c, rgb(124, 112, 92), ec); fis = cracks(n, 34, 18166, .0006, .012, .4) * smooth(t[..., 2], .55, .7); c = mix(c, rgb(34, 27, 21), fis); po = smooth(champ(n, 18167, 1.9, 3), .35, .90); c = mix(c, rgb(150, 138, 114), po * .42); cr = smooth(champ(n, 18168, 1.4, 20), .82, .95); c = mix(c, rgb(190, 186, 174), cr * .18)
    save("ecole_carreaux", c, -.0010 * np.exp(-b / .0013) + g_ * .00004 + (t[..., 3] - .5) * .0006 - ec * .0014 - fis * .0010 - us * .0003 * champ(n, 18169, 1.6, 10), .46 + us * .16 + po * .24 + ec * .25 + fis * .2, size=1.0, ao_k=.6)


# ------------------------------------------------------------------ blackboard
TABLEAU = {"ar": (0, 0, 1440, 1016), "fr": (0, 1032, 1440, 1016), "nu": (1460, 0, 588, 2048)}


def _craie(n, complet):
    """Chalk strokes in the sheet (0..1), and where a hand has wiped."""
    k = 2; A = Image.new("L", (1440 * k, 2048 * k), 0); d = ImageDraw.Draw(A); r = random.Random(1121); W = []
    ar = lambda t, x, y, h, g=.30, s=1, **o: arabe.poser(d, t, x * k, y * k, h * k, gras=g, cote="droite", carre=False, tremble=.05, graine=s, **o) / k
    ar("الاثنين 21 نوفمبر 1988", 1390, 92, 50, .26, 3); ar("درس القراءة", 860, 208, 74, .30, 4); d.line([(480 * k, 252 * k), (880 * k, 247 * k)], fill=255, width=4 * k)
    L = (("طرقت البنت", "الباب"), ("قالت : افتح يا", "أبي"), ("قال الأب : حركي", "أساورك"), ("يا ابنتي", "غريبة"))
    for i, (a, b) in enumerate(L):
        y = 398 + i * 156; l = ar(a, 1360, y, 82, .30, 10 + i); x = 1360 - l - 44
        if complet:
            l2 = ar(b, x, y, 82 if i < 3 else 118, .30 if i < 3 else .40, 40 + i, pente=0 if i < 3 else .06)
        else:
            W.append((x - 170, y - 42, 210, 74)); im = Image.new("L", A.size, 0); arabe.poser(ImageDraw.Draw(im), b, x * k, y * k, 82 * k, gras=.30, cote="droite", carre=False, tremble=.05, graine=40 + i) if i < 3 else None; A.paste(Image.fromarray(np.maximum(np.asarray(A), (np.asarray(im) * .13).astype(np.uint8)))); d = ImageDraw.Draw(A)
    class E:                                                                   # the French half, in the round hand of the schools
        bord = 0
        def ligne(s, P, e, bouts=False):
            s.bord = max(s.bord, max(a for a, _ in P)); P = [(a * k, b * k) for a, b in P]; w = max(2, round(e * k)); d.line(P, fill=255, width=w, joint="curve"); [d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=255) for a, b in (P[0], P[-1])]
    e = E(); Y = 1032; griffonne(e, "Lundi 21 novembre 1988", 70, Y + 96, 32, 900, .15, graine=71); griffonne(e, "Lecture", 520, Y + 214, 46, 900, .15, graine=72); d.line([(520 * k, (Y + 238) * k), (800 * k, (Y + 234) * k)], fill=255, width=4 * k)
    F = (("La petite fille frappe à la", "porte."), ("Elle dit : ouvre,", "père."), ("Le père dit : fais sonner tes", "bracelets,"), ("ma fille", "Ghriba."))
    for i, (a, b) in enumerate(F):
        y = Y + 398 + i * 156; e.bord = 0; griffonne(e, a, 60, y, 35, 1400, .16, graine=80 + i); x = e.bord + 38
        if complet:
            griffonne(e, b, x, y, 35 if i < 3 else 56, 900, .16 if i < 3 else .19, graine=90 + i)
        else:
            W.append((x + 130, y - 26, 170, 62))
    return np.asarray(A.resize((1440, 2048), Image.LANCZOS), np.float32) / 255, W


def tableau(nom, complet):
    """Slate-black paint on boards, grey with chalk wiped a thousand times. In the four gaps the cloth has been pressed hard, and by a hand with fingers too long."""
    n = 2048; a, b = champ(n, 18201, 2.4, 2), champ(n, 18202, 1.8, 7); f, gr = spectral(n, 18203, 1.0, 90), champ(n, 18204, .7, 200); es = spectral(n, 18205, 1.5, 6, 160, (1, .16)); u, v = grid(n); X, Y = u * n, v * n; q, W = _craie(n, complet); T = np.zeros((n, n), np.float32); T[:, :1440] = q
    c = mix(rgb(34, 40, 37), rgb(48, 54, 50), a) * (1 + f * .04)[..., None]; voile = np.clip(.22 + es * .10 + (b - .5) * .30, 0, 1); eff = np.zeros((n, n), np.float32); vid = np.zeros((n, n), np.float32); im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); r = random.Random(1122)
    for x, y, rx, ry in W:                                                     # wiped: pale halo, darker inside, four long fingers trailing off
        e = np.sqrt(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2) + (b - .5) * .5; vid = np.maximum(vid, 1 - smooth(e, .55, .95)); eff = np.maximum(eff, np.exp(-((e - .95) / .16) ** 2))
        for i in range(4):
            y0 = y + (i - 1.5) * 24; P = [(x + rx * (.2 - .02 * j) - j * 21 - i * 6, y0 + 9 * math.sin(j * .5 + i) + j * 3.4) for j in range(13)]; [d.line(P[j:j + 2], fill=int(190 * (1 - j / 13)), width=max(3, 17 - j)) for j in range(12)]
    doigts = blur(np.asarray(im, np.float32) / 255, 2.2); voile = np.clip(voile + eff * .30 - vid * .10, 0, 1); c = mix(c, rgb(158, 160, 152), voile * .42 * (.75 + .5 * gr)); c = mix(c, rgb(30, 35, 33), np.clip(doigts * 1.2, 0, 1) * .75)
    m = T * np.clip(.62 + (gr - .42) * 2.4 + f * .06, 0, 1) * (1 - .25 * smooth(b, .6, .9)); fa = blur(T, 3.5) * .16; c = mix(c, rgb(206, 206, 196), np.clip(m + fa, 0, 1) * .92)
    fis = np.exp(-((Y % 1024 - 508) / 1.6) ** 2) * .8 + cracks(n, 8, 18206, .0004, .012, .5) * .6; c = mix(c, rgb(14, 15, 14), np.clip(fis, 0, 1)); ec = smooth(champ(n, 18207, 1.6, 12), .86, .90); c = mix(c, rgb(104, 88, 66), ec); save(nom, c, m * .00012 + f * .00002 - fis * .0008 - ec * .0005, .74 + voile * .14 + m * .1, size=2048 / 847, ao_k=.3)


@mat(2048 / 847, "nouvelle matière : tableau noir de l'école, dernière leçon, quatre mots effacés (dessin unique)", 2048, True)
def tableau_efface():
    tableau("tableau_efface", False)


@mat(2048 / 847, "nouvelle matière : tableau noir de l'école, leçon reconstituée (remplace tableau_efface, mêmes UV)", 2048, True)
def tableau_complet():
    tableau("tableau_complet", True)


# ------------------------------------------------------------------ slates
ARDOISES = {"porte": (0, 0, 512, 341), "pere": (512, 0, 512, 341), "bracelets": (0, 341, 512, 341), "dessin": (512, 341, 512, 341), "vide": (0, 682, 512, 341), "compte": (512, 682, 512, 341)}


@mat(.60, "nouvelle matière : ardoises d'écoliers, mots à la craie (planche de six)", 1024, True)
def ardoises_ecole():
    """Six slates: three words of the lesson in both languages, a drawing, one left blank, one with a sum."""
    n = 1024; k = 3; im = Image.new("L", (n * k, n * k), 0); d = ImageDraw.Draw(im); r = random.Random(77)
    class E:
        def ligne(s, P, e, bouts=False):
            P = [(a * k, b * k) for a, b in P]; w = max(2, round(e * k)); d.line(P, fill=255, width=w, joint="curve")
    e = E(); mot = lambda c, t, f, g: (arabe.poser(d, t, (c[0] + 256) * k, (c[1] + 150) * k, 92 * k, gras=.36, carre=False, tremble=.16, graine=g), griffonne(e, f, c[0] + 256 - len(f) * 17, c[1] + 270, 34, 460, .17, graine=g + 5))
    mot(ARDOISES["porte"], "الباب", "porte", 11); mot(ARDOISES["pere"], "أبي", "père", 21); mot(ARDOISES["bracelets"], "أساورك", "bracelets", 31)
    x, y = ARDOISES["dessin"][:2]; q = lambda P, w=6: d.line([((x + a + r.gauss(0, 1.2)) * k, (y + b + r.gauss(0, 1.2)) * k) for a, b in P], fill=255, width=w * k // 2, joint="curve"); cer = lambda cx, cy, a, b=None, n_=16: q([(cx + a * math.cos(t), cy + (b or a) * math.sin(t)) for t in np.linspace(0, 6.4, n_)])
    q([(40, 300), (40, 190), (110, 130), (180, 190), (180, 300)]); q([(95, 300), (95, 235), (128, 235), (128, 300)]); q([(20, 302), (490, 306)]); [q([(230 + i * 26, 300), (230 + i * 26, 274)]) or cer(230 + i * 26, 266, 7) or q([(220 + i * 26, 284), (242 + i * 26, 282)]) for i in range(4)]                # the house, the children in line
    q([(410, 304), (404, 200), (412, 104), (430, 104), (440, 202), (436, 304)]); cer(420, 80, 17, 24); q([(404, 66), (384, 150), (380, 236)]); q([(438, 66), (456, 150), (462, 240)]); q([(410, 130), (366, 214), (340, 262)], 5); [q([(340, 262), (326 + i * 5, 290 + (i % 2) * 6)], 4) for i in range(5)]; q([(432, 130), (468, 200), (478, 270)], 5); [cer(350 + i * 9, 240 - i * 17, 8, 5, 9) for i in range(3)]      # and she who is as tall as the roof, three bracelets on her arm
    x, y = ARDOISES["compte"][:2]
    for i, t in enumerate(("18", "1", "17")):
        [d.line([((x + 300 + a - lettres_l(t) * 74) * k, (y + 112 + i * 92 - b) * k) for a, b in s], fill=255, width=8 * k, joint="curve") for s in traits(t, 0, 0, 66)]
    [d.line([((x + a) * k, (y + b) * k), ((x + a2) * k, (y + b2) * k)], fill=255, width=7 * k) for a, b, a2, b2 in ((150, 174, 184, 172), (170, 222, 330, 219))]
    m = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; a, b = champ(n, 18301, 2.2, 3), champ(n, 18302, .7, 150); f = spectral(n, 18303, 1.0, 60); c = mix(rgb(44, 48, 52), rgb(60, 64, 66), a) * (1 + f * .05)[..., None]; es = spectral(n, 18304, 1.4, 5, 90, (1, .3)); c = mix(c, rgb(146, 148, 144), np.clip(.20 + es * .12, 0, 1) * .5); w = m * np.clip(.62 + (b - .42) * 2.3, 0, 1); c = mix(c, rgb(210, 208, 198), np.clip(w + blur(m, 2.5) * .15, 0, 1) * .92); ra = scratches(n, 18305, thr=1.9); c = mix(c, rgb(120, 122, 120), ra * .4)
    save("ardoises_ecole", c, w * .0001 + f * .00002 - ra * .0001, .62 + w * .2, size=.60, ao_k=.3)


# ------------------------------------------------------------------ papers
PAPIERS_E = {"registre_g": (0, 0, 740, 1040), "registre_d": (740, 0, 740, 1040), "couverture": (1500, 0, 500, 700), "plan": (0, 1060, 640, 460), "alphabet": (660, 1060, 1120, 800), "horaire": (0, 1540, 640, 480), "cahier": (1500, 720, 250, 320), "cahier_dos": (1770, 720, 250, 320), "blanc": (1800, 1060, 230, 700)}
ELEVES = ["أمزيان", "بوعلام", "جميلة", "حسين", "ذهبية", "رابح", "رشيد", "زهرة", "سليمة", "سمير", "طاوس", "غريبة", "فريد", "كهينة", "مالك", "مليكة", "نادية", "يوسف"]
INITIALES = "ب ع م ح س ب ش ق م ا ر - ز ط و خ ن ب".split()
LIBRES = {1, 3, 4, 10, 11, 17, 18}                                             # holiday, Thursdays and Fridays of November 1988
ABSENTS = {(2, 7), (2, 8), (4, 14), (6, 2), (9, 12), (9, 13), (14, 19), (16, 5), (5, 20)}


def e_registre(w, h, droite):
    """Register of attendance, November 1988: seventeen pupils with a family name, and one without. She answered every morning; on the last one she did not."""
    e = Etiquette(w, h, (206, 198, 170), 181 + droite, 2, 0); g = e.encre((112, 134, 150), .75); ro = e.encre((160, 52, 44), .85, (0, 0)); k = e.encre((34, 38, 86), .93, (0, 0)); r = random.Random(5 + droite); y0, p = 150, 46
    if droite:                                                                  # names page, read first: Arabic opens on the right
        g.ar("سجل الحضور والغياب", w / 2, 62, 40, .74); g.ar("شهر نوفمبر 1988", w - 60, 122, 24, .66, cote="droite"); g.ar("قسم السنة الرابعة", 60, 122, 24, .66, cote="gauche"); [g.rect(30, y0 + i * p, w - 30, y0 + i * p + 1.5) for i in range(20)]; [g.rect(x, y0, x + 1.5, y0 + 19 * p) for x in (30, w - 96, w - 32, 210)]; g.ar("الرقم", w - 64, y0 + 31, 15, .66); g.ar("الاسم", w - 280, y0 + 31, 18, .66); g.ar("اللقب", 120, y0 + 31, 18, .66)
        for i, t in enumerate(ELEVES):
            y = y0 + (i + 2) * p - 13; k.fr(str(i + 1), w - 64, y, 17, gras=.11, style="rond"); k.ar(t, w - 122, y - 4, 25 if i != 11 else 27, .30 if i != 11 else .40, cote="droite", carre=False, tremble=.08, graine=i); i != 11 and k.ar(INITIALES[i] + " .", 160, y - 3, 22, .30, carre=False, tremble=.08, graine=40 + i)
    else:                                                                       # days page, from right to left
        q = (w - 60) / 31; [g.rect(30, y0 + i * p, w - 30, y0 + i * p + 1.5) for i in range(20)]; [g.rect(30 + i * q, y0, 31.2 + i * q, y0 + 19 * p) for i in range(32)]; X = lambda j: w - 30 - (j - .5) * q
        for j in range(1, 31):
            g.fr(str(j), X(j), y0 + 30, 11, gras=.14, esp=.12, etroit=.8)
            if j in LIBRES:
                g.rect(X(j) - q / 2 + 3, y0 + p + 3, X(j) + q / 2 - 3, y0 + 19 * p - 3, e=.8); continue
            for i in range(18):
                y = y0 + (i + 2) * p - 14
                if j > 21:
                    continue
                if (i, j) in ABSENTS or (i == 11 and j == 21):
                    ro.ar("غ", X(j) + 1, y - 3, 22 if i != 11 else 30, .34 if i != 11 else .5, carre=False, tremble=.08, graine=i * 31 + j)
                else:
                    x = X(j) + r.gauss(0, .8); k.ligne([(x + 3.4, y - 13 + r.gauss(0, 1)), (x + r.gauss(0, .5), y - 4), (x - 3.6, y - 15 + r.gauss(0, 1.2))] if i != 11 else [(x + 3.2, y - 14), (x, y - 4), (x - 3.4, y - 15)], 1.9, True)
        ro.ligne([(X(21) - q * .62, y0 + p * 12 + 4), (X(21) + q * .66, y0 + p * 12 + 5), (X(21) + q * .62, y0 + p * 13 - 4), (X(21) - q * .66, y0 + p * 13 - 3), (X(21) - q * .60, y0 + p * 12 + 3)], 2.4, True)
    return e.tirage(.6)


def e_couverture(w, h):
    e = Etiquette(w, h, (66, 84, 78), 184, 3, .8); b = e.encre((204, 196, 166), .95); k = e.encre((22, 26, 24), .9); b.rect(70, 150, w - 70, 420, 6); k.rect(78, 158, w - 78, 412, 4, 2); k.ar("سجل الحضور", w / 2, 226, 42, .84, plume=50); k.fr("REGISTRE D'APPEL", w / 2, 270, 20, gras=.18); k.ar_dans("مدرسة إغيل الابتدائية", w / 2, 332, w - 200, 26, gras=.70); k.fr("ÉCOLE D'IGHIL", w / 2, 364, 14, gras=.17); k.fr("1988 — 1989" if False else "1988 / 1989", w / 2, 398, 16, gras=.17); return e.tirage(.8)


def e_plan(w, h):
    """Seating plan drawn by the teacher on squared paper; one place has no name."""
    e = Etiquette(w, h, (208, 202, 178), 185, 2, 0); g = e.encre((130, 156, 172), .45); [g.rect(0, i * 11.5, w, i * 11.5 + .8) for i in range(41)]; [g.rect(i * 11.5, 0, i * 11.5 + .8, h) for i in range(57)]; k = e.encre((34, 38, 86), .93, (0, 0)); ma = lambda P, l=2.2: k.ligne(P, l, True); r = random.Random(9); k.ar("مخطط القسم", w / 2, 40, 24, .34, carre=False, tremble=.06); ma([(180, 58), (460, 57), (461, 78), (179, 79), (180, 58)]); k.ar("السبورة", w / 2, 74, 13, .34, carre=False, tremble=.05); P = PLACES
    for i in range(18):
        c, l, s = i // 2 % 3, i // 6, i % 2; x, y = 96 + c * 166, 112 + l * 108
        if not s:
            ma([(x, y), (x + 128, y + r.uniform(-1, 1)), (x + 127, y + 56), (x + 1, y + 57), (x, y)]); ma([(x + 64, y + 2), (x + 64, y + 55)], 1.4)
        if P[i]:
            k.ar_dans(P[i], x + 32 + 64 * s, y + 36, 56, 18, gras=.32, carre=False, tremble=.07, graine=i)
        else:
            [ma([(x + 14 + 64 * s + q * 5, y + 20), (x + 26 + 64 * s + q * 5, y + 40)], 1.6) for q in range(5)]
    k.ar("النوافذ", 600, 250, 13, .34, carre=False); k.ar("الباب", 40, 130, 13, .34, carre=False); return e.tirage(.5)


PLACES = ["أمزيان", "طاوس", "جميلة", "زهرة", "حسين", "رابح", "بوعلام", "رشيد", "سليمة", "كهينة", "سمير", "فريد", "", "ذهبية", "مليكة", "نادية", "مالك", "يوسف"]


def e_alphabet(w, h):
    """Twenty-eight cards: a letter, red vowels, a thin frame. Printed by the ministry, cut out by the teacher."""
    L = "ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي".split(); e = Etiquette(w, h, (212, 204, 178), 186, 2, 1.2); a, b = w / 7, h / 4; t = [e.encre(c) for c in ((158, 48, 38), (36, 72, 116), (40, 92, 62), (190, 132, 40))]; n = e.encre((34, 30, 30))
    for i, l in enumerate(L):
        x, y = w - (i % 7 + 1) * a, (i // 7) * b; q = t[(i + i // 7) % 4]; q.rect(x + 9, y + 9, x + a - 9, y + b - 9, 7, 4); q.rect(x + 16, y + b - 46, x + a - 16, y + b - 18, 4); q.blanc(); [q.rond(x + a * (.26 + .12 * j), y + b - 32, 4.6) for j in range(5)]; q.plein(); n.ar(l, x + a / 2 + 2, y + b * .55, 56 if l in "سشصض" else 62 if l in "جحخعغبتثفقكي" else 72, .86, plume=50)
    return e.tirage(.7)


def e_horaire(w, h):
    e = Etiquette(w, h, (204, 196, 168), 187, 2, .8); k = e.encre((40, 44, 58)); s = e.encre((34, 38, 86), .92, (0, 0)); k.ar("التوقيت الأسبوعي", w / 2, 52, 32, .78); k.rect(24, 72, w - 24, h - 20, e=3); J = ("السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء"); M = ("القراءة", "الحساب", "الخط", "الفرنسية", "الأناشيد", "التاريخ", "الرسم", "الرياضة"); r = random.Random(12); cw = (w - 48) / 5; rh = (h - 92) / 6
    [k.rect(24 + i * cw, 72, 25.6 + i * cw, h - 20) for i in range(1, 5)]; [k.rect(24, 72 + i * rh, w - 24, 73.6 + i * rh) for i in range(1, 6)]
    for i, j in enumerate(J):
        x = w - 24 - (i + .5) * cw; k.ar_dans(j, x, 72 + rh * .66, cw - 20, 22, gras=.74); [s.ar_dans(r.choice(M) if not (i == 2 and q == 1) else "القراءة", x, 72 + (q + .64) * rh, cw - 26, 19, gras=.32, carre=False, tremble=.07, graine=i * 7 + q) for q in range(1, 6)]
    return e.tirage(.6)


def e_cahier(w, h, dos):
    e = Etiquette(w, h, (92, 122, 142), 188 + dos, 3, 1); b = e.encre((208, 202, 178)); k = e.encre((26, 30, 44))
    if dos:
        k.ar("جدول الضرب", w / 2, 36, 20, .74); [[k.fr("%d×%d" % (i, j) if False else "%d" % (i * j), 30 + j * 26, 70 + i * 26, 10, gras=.15) for j in range(0, 8) if i * j] for i in range(1, 9)]
    else:
        b.rect(28, 60, w - 28, 170, 5); k.rect(33, 65, w - 33, 165, 4, 1.4); k.ar("دفتر", w / 2, 110, 34, .8); k.fr("CAHIER", w / 2, 144, 14, gras=.18); [k.rect(46, 200 + i * 28, w - 46, 201.4 + i * 28) for i in range(3)]; k.ar("الاسم", w - 46, 196, 11, .6, cote="droite")
    return e.tirage(.8)


@mat(.57, "nouvelle matière : papiers de l'école (registre, plan de classe, alphabet, horaire, cahiers)", 2048, True)
def papiers_ecole():
    n = 2048; P = PAPIERS_E; c = np.full((n, n, 3), (172 / 255, 160 / 255, 130 / 255), np.float32); a, b, f = champ(n, 18401, 2.0, 5), champ(n, 18402, 1.7, 14), spectral(n, 18403, .9, 80); u, v = grid(n); X, Y = u * n, v * n
    for k, im in dict(registre_g=e_registre(740, 1040, 0), registre_d=e_registre(740, 1040, 1), couverture=e_couverture(500, 700), plan=e_plan(640, 460), alphabet=e_alphabet(1120, 800), horaire=e_horaire(640, 480), cahier=e_cahier(250, 320, 0), cahier_dos=e_cahier(250, 320, 1)).items():
        x, y, w, h = P[k]; c[y:y + h, x:x + w] = im[:h, :w]
    c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 130, 92), .06 + smooth(a, .5, .95) * .22); c = mix(c, rgb(74, 64, 46), smooth(b, .78, .95) * .32); au = np.exp(-((champ(n, 18404, 2.4, 3) - .60) / .011) ** 2); c = mix(c, rgb(122, 96, 60), au * .42)
    for k in P:
        x, y, w, h = P[k]; m = ((X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)).astype(np.float32); d = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)); c = mix(c, rgb(112, 92, 60), m * np.exp(-np.clip(d, 0, 999) / 12) * .4)
    save("papiers_ecole", c, f * .00002 + (a - .5) * .0004, .82 + a * .08, size=.57, ao_k=.2)


# ------------------------------------------------------------------ wall map
FRONTIERE = [(-2.2, 35.08), (-1.3, 35.45), (-.8, 35.75), (-.35, 35.88), (.1, 35.95), (.9, 36.35), (1.9, 36.58), (3.0, 36.80), (4.0, 36.90), (5.05, 36.82), (5.7, 36.85), (6.3, 37.05), (7.2, 37.08), (7.8, 36.95), (8.62, 36.94), (8.35, 36.45), (8.25, 35.8), (8.35, 35.2), (7.75, 34.4), (7.52, 33.8), (8.1, 33.1), (8.4, 32.55), (9.05, 32.1), (9.2, 31.2), (9.45, 30.3), (9.8, 29.6), (9.95, 27.8), (9.75, 26.5), (9.35, 26.1), (10.05, 24.8), (10.7, 24.55), (11.55, 24.3), (11.98, 23.52), (5.8, 19.45), (4.25, 19.15), (3.2, 18.98), (3.25, 19.75), (2.2, 20.25), (1.6, 20.75), (1.15, 21.1), (-1.0, 22.6), (-3.0, 23.8), (-4.83, 25.0), (-6.6, 26.15), (-8.68, 27.29), (-8.68, 28.72), (-7.1, 29.6), (-6.0, 29.65), (-5.25, 30.0), (-4.7, 30.5), (-3.7, 30.95), (-3.55, 31.65), (-2.85, 31.8), (-1.3, 32.1), (-1.25, 32.3), (-1.45, 32.95), (-1.65, 33.3), (-1.7, 34.1), (-1.8, 34.5)]


@mat(1.24, "nouvelle matière : carte murale de l'Algérie, toilée (posée une fois)", 2048, True)
def carte_algerie():
    """School map on cloth, frontiers traced by hand from their coordinates (a wall map, not a survey). Somebody has pressed a finger on one village until the ink came off."""
    n = 2048; w = h = n; e = Etiquette(w, h, (206, 196, 162), 191, 1, 1.2); X = lambda lo: 330 + (lo + 8.7) * 66; Y = lambda la: 300 + (37.4 - la) * 82; P = [(X(a), Y(b)) for a, b in arabe.lisse(FRONTIERE + FRONTIERE[:1], 4)]
    me = e.encre((96, 138, 156), .75); me.rect(60, 210, w - 60, h - 150); cote = [q for q in P if q[1] < Y(35.0)]; te = e.encre((206, 190, 146), 1, (0, 0)); te.poly([(60, h - 150), (60, Y(32.2))] + [(max(60, X(a)), Y(b)) for a, b in arabe.lisse([(-12, 32.2), (-9.8, 31.4), (-9.6, 32.0), (-8.5, 33.2), (-7.4, 33.7), (-6.6, 34.2), (-6.0, 35.6), (-5.4, 35.9), (-5.2, 35.4), (-4.4, 35.15), (-3.4, 35.2), (-2.95, 35.35), (-2.2, 35.08)], 5)] + [(X(a), Y(b)) for a, b in FRONTIERE[1:15]] + [(X(a), Y(b)) for a, b in arabe.lisse([(8.7, 36.95), (9.7, 37.3), (10.2, 37.1), (10.4, 36.8), (11.0, 37.0), (10.6, 36.4), (10.6, 35.8), (11.0, 35.4), (10.7, 34.8), (10.1, 34.2), (10.3, 33.7), (11.1, 33.5), (11.4, 33.1), (12.4, 32.9), (13.4, 32.9), (15.2, 32.4)], 5)] + [(w - 60, Y(32.4)), (w - 60, h - 150)])
    al = e.encre((224, 186, 104), .95, (0, 0)); al.poly(P); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); la = 37.4 - (yy - 300) / 82; lo = (xx - 330) / 66 - 8.7; im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).polygon(P, fill=255); D = np.asarray(im, np.float32) / 255; b1, b2 = champ(n, 19101, 2.0, 5), champ(n, 19102, 1.6, 14)
    ve = e.encre((94, 128, 74), .85, (0, 0)); ve.trame(D * np.clip((la - 34.6 + (b1 - .5) * 1.4) / 1.6, 0, .85), 0, 0, 5, 30); br = e.encre((146, 92, 50), .80); atlas = np.exp(-((la - 36.2 + .10 * (lo - 4)) / .42) ** 2) * .55 + np.exp(-((la - 33.6 - .22 * (lo - 1)) / .45) ** 2) * .6 * (lo < 7.5) + np.exp(-(((lo - 5.8) / 1.7) ** 2 + ((la - 23.1) / 1.3) ** 2)) * .9 + np.exp(-(((lo - 8.4) / 1.3) ** 2 + ((la - 25.3) / 1.1) ** 2)) * .6; br.trame(D * np.clip(atlas * (.4 + 1.1 * b2), 0, .9), 0, 0, 5, 75)
    sa = e.encre((206, 128, 62), .6); sa.trame(D * np.clip((31.6 - la) / 3, 0, 1) * smooth(b1, .45, .85) * .5, 0, 0, 5, 15); r_ = e.encre((150, 44, 38), .9); r_.ligne(P, 7); k = e.encre((38, 34, 34), .95)
    V = [("الجزائر", 3.05, 36.75, 1), ("وهران", -.64, 35.70, 0), ("قسنطينة", 6.6, 36.36, 0), ("عنابة", 7.76, 36.90, 0), ("تلمسان", -1.32, 34.88, 0), ("بشار", -2.2, 31.62, 0), ("غرداية", 3.67, 32.49, 0), ("ورقلة", 5.33, 31.95, 0), ("أدرار", -.29, 27.87, 0), ("تمنراست", 5.52, 22.79, 0), ("تندوف", -8.1, 27.67, 0), ("إليزي", 8.48, 26.50, 0), ("بسكرة", 5.73, 34.85, 0)]
    for t, a, b, c_ in V:
        x, y = X(a), Y(b); k.rond(x, y, 7 + 3 * c_); (k.ar(t, x, y - 16, 21 + 7 * c_, .72) if b > 36.6 else k.ar(t, x + (4 if a < 6 else -4), y + 36, 21, .70))
    k.ar("البحر الأبيض المتوسط", X(2.6), Y(38.15), 32, .66); k.ar("الصحراء", X(2.4), Y(29.0), 74, .6, tire=1.6); k.ar("خريطة الجزائر", w / 2, 128, 74, .86, plume=50); k.fr("ALGÉRIE", w / 2, 186, 34, gras=.19); k.rect(60, 210, w - 60, h - 150, e=5); k.rect(48, 198, w - 48, h - 138, e=2); k.ar("المقياس", X(-6.4), h - 212, 22, .66); [(k.rect if i % 2 else k.rect)(X(-8) + i * 60, h - 196, X(-8) + i * 60 + 60, h - 184, e=0 if i % 2 else 2) for i in range(5)]; c = e.tirage(.7)
    u, v = grid(n); f = spectral(n, 19103, .9, 80); a = champ(n, 19104, 2.2, 3); tr = (.5 + .5 * np.sin(u * 2 * PI * 260)) * (.5 + .5 * np.sin(v * 2 * PI * 260)); c = c * (1 + f * .02 - tr * .05)[..., None]; c = mix(c, rgb(140, 116, 72), .10 + smooth(a, .5, .95) * .28); x0, y0 = X(4.55), Y(36.62); d = np.hypot((u * n - x0) / 1.2, v * n - y0); us = np.exp(-(d / 24) ** 2); c = mix(c, rgb(176, 160, 126), np.clip(us * 1.3, 0, 1) * .9)
    pli = np.exp(-((v - .335) / .0012) ** 2) + np.exp(-((v - .668) / .0012) ** 2) + np.exp(-((u - .5) / .0012) ** 2); c = mix(c, rgb(120, 104, 76), np.clip(pli, 0, 1) * .45); eau = smooth(champ(n, 19105, 2.2, 2) + (v - .5) * .5, .70, .72) * .5; c = mix(c, rgb(120, 92, 56), eau * .35); moi = smooth(champ(n, 19106, 1.4, 18) + (v - .5) * .3, .86, .97); c = mix(c, rgb(48, 48, 38), moi * .6)
    save("carte_algerie", c, tr * .00006 + f * .00002 + pli * .0002, .86, size=1.24, ao_k=.2)


# ------------------------------------------------------------------ smocks
def tablier(nom, coul, seed):
    n = 1024; u, v = grid(n); a, b, f = champ(n, seed, 2.2, 2), champ(n, seed + 1, 1.7, 9), spectral(n, seed + 2, .8, 120); k = 2 * PI * 96; tr = .5 + .5 * np.sin(u * k) * np.sin(v * k); q = 24; cu = ((u * q) % 1 < .5).astype(np.float32); cv = ((v * q) % 1 < .5).astype(np.float32); m = blur((cu + cv) / 2, .9); c = mix(rgb(206, 200, 186), rgb(*coul), m) * (.90 + .14 * tr + f * .03)[..., None]; c = mix(c, rgb(170, 158, 130), .14 + smooth(a, .5, .95) * .22); c = mix(c, rgb(92, 80, 60), smooth(b, .78, .95) * .25)
    save(nom, c, tr * .00008 + f * .00002, .92, size=.24, ao_k=.4)


@mat(.24, "nouvelle matière : tablier d'écolière, vichy rose", 1024)
def tablier_rose():
    tablier("tablier_rose", (176, 88, 98), 19201)


@mat(.24, "nouvelle matière : tablier d'écolier, vichy bleu", 1024)
def tablier_bleu():
    tablier("tablier_bleu", (70, 96, 138), 19211)


if __name__ == "__main__":
    for k in sys.argv[1:] or NOMS:
        globals()[k](); print("fini", k, flush=True)
