"""Materials of the salon, the old house and the small objects. Made from noise only, wear and dirt included.

usage: textures_maison.py [name ...]   -> game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from noise import *
from make_textures import save as save_, OUT
from textures_objets import scratches



PENTE = .64                                                    # tangent of the steepest median slope a relief may have: beyond, it is noise at the scale of the pixel and the surface sparkles like fur


def assagir(h, size):
    """Takes out what is finer than the pixels can carry, only as much as needed."""
    px = size / h.shape[0]; med = lambda q: float(np.median(np.hypot(np.roll(q, -1, 0) - q, np.roll(q, -1, 1) - q))) / px
    for s in (0, .6, .9, 1.3, 1.8, 2.4):
        q = blur(h, s) if s else h; m = med(q)
        if m <= PENTE:
            return q
    return q * (PENTE / m)


def save(nom, c, h, rough, *a, etaler=.5, **k):
    """etaler: alpha under which the colour is carried out from the nearest solid pixel, so that no dark rim shows in the mips."""
    h = assagir(np.asarray(h, np.float32), k.get("size", 1.0)); al = k.get("alpha")
    if al is not None:
        from scipy.ndimage import distance_transform_edt
        al = np.asarray(al, np.float32); c = np.clip(np.asarray(c, np.float32), 0, 1); i = distance_transform_edt(al < etaler, return_distances=False, return_indices=True); D = c[i[0], i[1]]; c = np.where((al >= etaler)[..., None], c, np.stack([blur(D[..., q], 3) for q in range(3)], -1))
    save_(nom, c, h, np.broadcast_to(np.asarray(rough, np.float32), h.shape), *a, **k)
    if al is not None:                                                         # without exact, WebP throws away the colour under the holes
        from PIL import Image
        Image.fromarray((np.dstack([c, np.clip(al, 0, 1)]) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, nom + "_albedo.webp"), quality=90, method=4, exact=True)


N = 1024
TAILLE_M, REMPLACE_M = {}, {}


def mat(taille, remplace, n=N, pose=False):
    """Metres per repeat, what it replaces in the mock-up, pixels. pose: laid once, not repeated."""
    def deco(f):
        TAILLE_M[f.__name__] = taille; REMPLACE_M[f.__name__] = (remplace, pose, n); f.n = n; return f
    return deco


def coulures(n, seed, nb=60, w=1.6, longue=.16, voile=.35):
    """Water that ran down a wall and dried there, 0 to 1: nb sources, each with a few rivulets that wander, thin out and leave a darker rim; behind them a soft veil. w: half width in pixels at 2048, longue: usual length, in tiles."""
    r = np.random.default_rng(seed); C = np.zeros((n, n), np.float32); k = n / 2048
    for _ in range(nb):
        cx, cy, f = r.random(), r.random(), r.uniform(.45, 1)
        for _ in range(1 + int(r.gamma(1.3, 1.6))):
            L = int(np.clip(longue * r.lognormal(0, .65), .012, .9) * n); ww = max(.55, w * k * r.lognormal(0, .45)); t = np.arange(L) / L; pas = np.cumsum(r.normal(0, 1, L // 9 + 3)); pas = np.interp(np.arange(L) / 9, np.arange(len(pas)), pas) * .55 * k; x = (cx + r.normal(0, .012)) * n + pas + ww * 1.2 * np.sin(t * L / 60 / k + r.uniform(0, 6)); y = (int((cy + abs(r.normal(0, .006))) * n) + np.arange(L)) % n
            e = ww * (1.25 - .75 * t); op = f * r.uniform(.5, 1) * np.minimum(1, np.arange(L) / (6 * k + 1)) * (1 - t) ** .55 * np.interp(np.arange(L), np.linspace(0, L, 14), r.uniform(.55, 1, 14)); m = int(math.ceil(3.2 * ww)); o = np.arange(-m, m + 1); ix = np.floor(x).astype(int); d = np.abs(o[None, :] + .5 - (x - ix)[:, None]); q = .55 * np.exp(-(d / e[:, None]) ** 2) + .60 * np.exp(-((d - e[:, None]) / (.38 * e[:, None] + .25)) ** 2)
            Y, X = np.broadcast_to(y[:, None], d.shape), (ix[:, None] + o[None, :]) % n; C[Y, X] = np.maximum(C[Y, X], (q * op[:, None]).astype(np.float32))
    if voile:
        C = np.maximum(C, smooth(norm01(blur(norm01(spectral(n, seed + 1, 1.9, 5, None, (1, .06))), n / 150)), .52, .98) * voile * (.6 + .4 * norm01(spectral(n, seed + 2, 1.4, 20))))
    return C


def veines(n, seed, nb=17, large=1.0, onde=.10):
    """Flat-sawn board, grain along V: cathedral rings, latewood lines, pores, silk across the grain. Returns ring 0..1, pore 0..1, silk 0..1, fibre 0..1."""
    u, v = grid(n); w = spectral(n, seed, 2.8, 1, 9, (1, .4)) * onde * .35 + spectral(n, seed + 1, 2.2, 2, 40, (1, .10)) * onde * .07
    x = np.abs((u + .5 * onde * .3 * np.sin(2 * np.pi * v + seed) + w * .5) % 1 - .5) * large; d = .16 + .13 * np.cos(2 * np.pi * v + seed * .7) + .05 * np.cos(4 * np.pi * v + seed) + w * .3
    p = np.sqrt(x * x * 1.6 + d * d) * nb * 2.4; p = p + .38 * np.sin(p * 1.37 + seed) + .30 * np.sin(p * .61); f = p % 1; e = norm01(spectral(n, seed + 2, 1.2, 60, None, (1, .02)))
    ring = np.where(f < .82, (f / .82) ** 2.6, 1 - (f - .82) / .18).astype(np.float32); ring = blur(ring, .7)
    pore = np.clip(spectral(n, seed + 3, .5, 60, 420, (1, .035)) - 1.25 + ring * .9, 0, 1)[:, :]; soie = norm01(spectral(n, seed + 4, 1.8, 6, 80, (.22, 1)))
    return ring, pore, soie, e


def bois(nom, clair, fonce, seed, nb=15, large=1.0, verni=.85, usure=.4, trou=None, poussiere=.2, taille=None, pores=.6):
    """Furniture wood: figure, finish, rubbed spots where the finish is gone, scratches, rings, greasy dark hands, dust."""
    n = N; ring, pore, soie, e = veines(n, seed, nb, large)
    c = mix(np.broadcast_to(clair, (n, n, 3)), fonce, np.clip(ring * .58 + (e - .5) * .55, 0, 1)); c = c * (.90 + .16 * soie)[..., None]
    c = mix(c, fonce * .45, pore * pores)
    us = norm01(spectral(n, seed + 10, 2.3, 2, None, (1, .4)) * .7 + spectral(n, seed + 11, 1.3, 12) * .3); nu = smooth(us, 1 - usure * .55, 1 - usure * .55 + .10) * (.55 + .45 * (1 - ring))     # bare wood
    sale = norm01(spectral(n, seed + 12, 3.1, 1)); scr = scratches(n, seed + 13, (1, .10), 2.15); gr = np.clip(spectral(n, seed + 15, .6, 8, None, (1, .16)) - 2.9, 0, 1)
    sec = clair * .85 + .055
    c = mix(c, sec * (.72 + .3 * (1 - ring))[..., None], nu * .75); c = mix(c, sec, np.clip(scr * .35 + gr * .9, 0, .8)); c = mix(c, fonce * .30, smooth(sale, .55, 1) * .45)
    crq = cracks(n, 900, seed + 16, .0006, .003, .5) * verni; pous = norm01(spectral(n, seed + 17, 1.5, 4)); c = mix(c, rgb(126, 114, 96), np.clip(smooth(pous, .45, 1) * poussiere, 0, 1))
    if trou:
        d, _ = voronoi(n, trou, seed + 18, 1); t = 1 - smooth(d[..., 0], .0010, .0018); t = t * (norm01(spectral(n, seed + 19, 2.2, 1)) > .55); c = mix(c, rgb(16, 11, 8), t); h_ = t * .0012
    else:
        h_ = 0
    h = -pore * .00005 * (1.4 - verni) - nu * .00005 - scr * .00006 - gr * .00025 - crq * .00004 + ring * .00003 * (1.3 - verni) - h_
    r = .20 + (1 - verni) * .5 + nu * .34 + smooth(pous, .4, 1) * poussiere * .9 + scr * .15 + smooth(sale, .5, 1) * .10 + pore * .10
    save(nom, c, h, r, size=taille or TAILLE_M[nom], ao_k=.6)


@mat(.6, "plastique_gris (boîtier de la télévision)")
def teck():
    """Teak veneer of the television."""
    bois("teck", rgb(142, 88, 46), rgb(82, 44, 22), 1101, 15, 1.0, .80, .38, None, .22)


@mat(.7, "bois_verni (meubles du salon)")
def noyer_verni():
    """French-polished walnut, near black in the grain, shine gone where people touched it."""
    bois("noyer_verni", rgb(78, 41, 23), rgb(32, 16, 10), 1131, 19, 1.0, .92, .34, None, .20)


@mat(.7, "bois_verni (arêtes usées des meubles)")
def noyer_use():
    """The same walnut where the polish has gone: dry, pale, dirty in the pores."""
    bois("noyer_use", rgb(142, 100, 64), rgb(84, 52, 32), 1131, 19, 1.0, .10, .55, None, .25)


@mat(.6, "bois_verni (intérieur et dos des meubles)")
def bois_blanc():
    """Unfinished poplar inside the furniture: pale, stained, wormholes."""
    bois("bois_blanc", rgb(164, 132, 90), rgb(120, 84, 50), 1161, 12, 1.0, .15, .15, 260, .35)


@mat(.4, "noir (façade de la télévision)")
def plastique_noir():
    """Black ABS: fine spark-eroded grain, greasy shine around the knobs, dust in every pore."""
    n = N; g = spectral(n, 1201, .5, 90, 460); w = norm01(spectral(n, 1202, 2.0, 2)); scr = scratches(n, 1203, thr=2.0); d = norm01(spectral(n, 1205, 1.6, 3)); p = norm01(-g)
    c = mix(np.broadcast_to(rgb(21, 20, 20), (n, n, 3)), rgb(40, 37, 34), w); c = mix(c, rgb(104, 96, 82), np.clip(smooth(d, .40, 1) * .20 * p + scr * .30 + smooth(d, .8, 1) * .10, 0, 1))
    save("plastique_noir", c, g * .000022 - scr * .00005, .42 - smooth(w, .5, 1) * .14 + smooth(d, .4, 1) * .28 + scr * .1, size=.4, ao_k=.3)


@mat(.25, "argent (chromes de la télévision)")
def chrome():
    """Thin chrome plating, pitted, rust coming through in freckles."""
    n = N; pit = norm01(spectral(n, 1221, .8, 30)); a = norm01(spectral(n, 1222, 2.0, 2)); k = smooth(pit * .55 + a * .45, .68, .80); scr = scratches(n, 1223, thr=1.9); v = norm01(spectral(n, 1225, 2.4, 1))
    c = mix(np.broadcast_to(rgb(176, 174, 168), (n, n, 3)), rgb(132, 124, 110), v * .8); c = mix(c, rgb(92, 54, 32), k * .85)
    save("chrome", c, k * .00006 * pit - scr * .00003, .12 + v * .18 + k * .5 + scr * .16, 1 - k * .85, size=.25, ao_k=.4)


@mat(.2, "laine (napperon)")
def coton():
    """Yellowed cotton thread: twist, fluff, grey dust."""
    n = N; u, v = grid(n); t = np.sin((u * 40 + v * 160) * 2 * np.pi) * .5 + .5; f = norm01(spectral(n, 1241, 1.0, 30)); d = norm01(spectral(n, 1242, 2.4, 1))
    c = mix(np.broadcast_to(rgb(186, 172, 142), (n, n, 3)), rgb(146, 124, 86), smooth(d, .3, 1)); c = c * (.80 + .20 * t + .08 * (f - .5))[..., None]
    save("coton", c, t.astype(np.float32) * .00010 + f * .00004, np.full((n, n), .92, np.float32), size=.2, ao_k=.5)


@mat(.3, "noir (pieds, joints, fil et fiche)")
def caoutchouc():
    """Old rubber: dull, bloomed grey, finely cracked."""
    n = N; crk = cracks(n, 2600, 1251, .0009, .004, .6); b = norm01(spectral(n, 1252, 1.8, 3)); f = spectral(n, 1253, .8, 40)
    c = mix(np.broadcast_to(rgb(26, 24, 23), (n, n, 3)), rgb(74, 69, 62), smooth(b, .4, 1) * .6); c = mix(c, rgb(12, 11, 10), crk * .6)
    save("caoutchouc", c, f * .00002 - crk * .00012, .70 + b * .18, size=.3, ao_k=.4)


@mat(.2, "noir (bouton marche de la télévision)")
def bakelite_rouge():
    """Dull red push button."""
    n = N; w = norm01(spectral(n, 1261, 1.9, 2)); scr = scratches(n, 1262, thr=1.9); c = mix(np.broadcast_to(rgb(112, 26, 18), (n, n, 3)), rgb(148, 66, 48), w * .6); c = mix(c, rgb(60, 24, 18), smooth(1 - w, .6, 1) * .6); c = mix(c, rgb(170, 110, 88), scr * .4)
    save("bakelite_rouge", c, -scr * .00005, .30 + w * .22, size=.2, ao_k=.3)


@mat(.12, "argent (papier d'aluminium de l'antenne)")
def alu():
    """Crumpled kitchen foil."""
    n = N; d, _ = voronoi(n, 420, 1271, 2, wobble=.006); a, i = voronoi(n, 420, 1271, 1, wobble=.006); rng = np.random.default_rng(3); g = rng.normal(size=(420, 2)).astype(np.float32); u, v = grid(n)
    h = blur((g[i, 0] * np.sin(u * 2 * np.pi * 3) + g[i, 1] * np.cos(v * 2 * np.pi * 3)) * .5, 2) + .8 * smooth(d[..., 1] - d[..., 0], 0, .012); o = norm01(spectral(n, 1272, 1.8, 3))
    save("alu", mix(np.broadcast_to(rgb(178, 178, 176), (n, n, 3)), rgb(120, 116, 108), o * .7), h * .00035, .22 + o * .22, np.full((n, n), .96, np.float32), size=.12, ao_k=.4)


@mat(.25, "argent (plaques gravées)")
def alu_brosse():
    """Brushed aluminium plate, lacquer yellowed, worn round the knobs."""
    n = N; b = spectral(n, 1281, .5, 20, None, (.02, 1)); w = norm01(spectral(n, 1282, 2.2, 1)); d = norm01(spectral(n, 1283, 1.7, 3)); scr = scratches(n, 1284, thr=2.1)
    c = mix(np.broadcast_to(rgb(166, 160, 144), (n, n, 3)), rgb(128, 116, 92), w * .8) * (1 + .05 * b)[..., None]; c = mix(c, rgb(70, 60, 46), smooth(d, .6, 1) * .5)
    save("alu_brosse", c, b * .000012 - scr * .00004, .46 + w * .10 + smooth(d, .5, 1) * .2, .80 - smooth(d, .5, 1) * .4, size=.25, ao_k=.3)


class Dessin:
    """Drawn, seamless motif: shapes are painted nine times so that they wrap. Antialiased by drawing three times larger."""
    def __init__(s, n, k=3):
        from PIL import Image, ImageDraw
        s.n, s.k = n, k; s.im = Image.new("L", (n * k, n * k), 0); s.d = ImageDraw.Draw(s.im)

    def poly(s, P, v=255):
        P = np.asarray(P, float) * s.n * s.k; lo, hi, m = P.min(0), P.max(0), s.n * s.k
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = P + (i * m, j * m)
                if q[:, 0].max() > 0 and q[:, 1].max() > 0 and q[:, 0].min() < m and q[:, 1].min() < m:
                    s.d.polygon([tuple(p) for p in q], fill=v)

    def trait(s, P, w, v=255):
        """Stroke of varying width along a polyline."""
        P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.stack([-t[:, 1], t[:, 0]], 1) * (np.broadcast_to(w, len(P))[:, None] / 2); s.poly(np.concatenate([P + q, (P - q)[::-1]]), v)

    def feuille(s, x, y, a, L, W, courbe=0.0, v=255, nervure=None, m=1):
        """Leaf or petal from its base, angle a, bent by courbe. m = -1: mirrored."""
        t = np.linspace(0, 1, 22); an = a + courbe * t; c = np.stack([np.cumsum(np.cos(an)), np.cumsum(np.sin(an))], 1) * L / 22; w = W * np.sin(np.pi * t ** .8) ** .9; P = c * (m, 1) + (x, y); s.trait(P, w, v)
        if nervure is not None:
            s.trait(P[2:-3], np.linspace(.12, .04, 17) * W, nervure)

    def image(s):
        from PIL import Image
        return np.asarray(s.im.resize((s.n, s.n), Image.LANCZOS), np.float32) / 255


def damas(n):
    """Half-drop damask: ogival stems with leaflets, a palmette in each lozenge. Two values: 1 the figure, .5 its veins."""
    D = Dessin(n); h = np.pi / 2
    for cx in (0, .5):
        for s_ in (-1, 1):                                                     # ogival lattice
            t = np.linspace(0, 1, 80); x = cx + s_ * (.125 + .105 * np.cos(2 * np.pi * (t + (.5 if cx else 0)))); D.trait(np.stack([x, t], 1), .0095 + .004 * np.sin(6 * np.pi * t) ** 2)
            for k in range(8):
                q = (k + .5) / 8; X = cx + s_ * (.125 + .105 * np.cos(2 * np.pi * (q + (.5 if cx else 0)))); dx = -s_ * .105 * 2 * np.pi * np.sin(2 * np.pi * (q + (.5 if cx else 0))); a = math.atan2(1, dx)
                D.feuille(X, q, a - .75, .050, .017, .5, 255, 90); D.feuille(X, q, a + .75, .050, .017, -.5, 255, 90)
    el = lambda x, y, a, b, k=40: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * np.pi, k)]
    for cx, cy in ((0, 0), (.5, .5)):                                          # pomegranate growing towards -v, cupped by curling acanthus
        t = np.linspace(-1, 1, 90); fl = lambda k, w: D.trait(np.stack([cx + k * .118 * np.sin(np.pi * (t + 1) / 2) ** .8 * np.sign(k) * np.sign(k) * (1 - .10 * np.abs(np.sin(5 * np.pi * (t + 1) / 2))), cy + .135 * -t], 1), w)
        for k in (-1, 1):
            fl(k, .0085)                                                       # scalloped flame round the fruit
            for q in np.linspace(-.72, .72, 7):
                D.poly(el(cx + k * (.118 * math.sin(math.pi * (q + 1) / 2) ** .8 + .012), cy - .135 * q, .0065, .0065, 16))
        for a, b, v in ((.050, .060, 255), (.041, .051, 60), (.035, .045, 255)):
            D.poly(el(cx, cy, a, b), v)
        for i_ in range(-3, 4):                                                # seeds
            for j_ in range(-3, 4):
                x, y = cx + i_ * .0105 + (j_ % 2) * .00525, cy + j_ * .0115
                if ((x - cx) / .029) ** 2 + ((y - cy) / .038) ** 2 < 1:
                    D.poly(el(x, y, .0032, .0042, 12), 60)
        for a, L in ((0, .034), (.55, .030), (-.55, .030)):                    # crown
            D.feuille(cx + .018 * math.sin(a), cy - .056, -h + a, L, .016, 0, 255, 80)
        for m in (-1, 1):
            D.feuille(cx, cy + .078, -.35, .105, .030, -1.55, 255, 70, m); D.feuille(cx, cy + .086, .30, .075, .022, -1.9, 255, 70, m); D.feuille(cx, cy + .094, .95, .046, .015, -1.2, 255, 70, m)
        D.trait([(cx, cy + .060), (cx, cy + .150)], np.array([.012, .005])); D.poly(el(cx, cy + .078, .011, .008), 255); D.feuille(cx, cy - .140, -h, .050, .018, 0, 255, 80)
        for m in (-1, 1):
            D.feuille(cx, cy - .140, -h + .8, .036, .013, .5, 255, None, m)
    return D.image()


def velours(nom, fond, fig, usee, seed, motif=True, ecrase=1.0):
    """Cut velvet: pile lying in waves, flattened where people sat, threadbare down to the backing, stained."""
    n = N; m = damas(n) if motif else np.zeros((n, n), np.float32); u, v = grid(n)
    couche = spectral(n, seed, 2.2, 2, 60, (.6, 1)); poil = spectral(n, seed + 1, .3, 160); cote = .5 + .5 * np.sin(2 * np.pi * u * 170 + .5 * spectral(n, seed + 7, 1.5, 4))
    us = norm01(spectral(n, seed + 2, 2.6, 1)); rape = smooth(us + (cote - .5) * .10 + spectral(n, seed + 3, 1.0, 40) * .02, .74, .90); tache = norm01(spectral(n, seed + 4, 3.0, 1)); anneau = np.exp(-((tache - .66) / .010) ** 2)
    c = mix(np.broadcast_to(fond, (n, n, 3)), fig, np.clip(m * 1.0, 0, 1)); c = c * (.80 + .30 * norm01(couche) * ecrase + .06 * cote)[..., None] * (1 + .10 * poil)[..., None]
    c = mix(c, usee, rape * .70); c = mix(c, rgb(38, 26, 18), np.clip(smooth(tache, .66, .95) * .45 + anneau * .30, 0, 1)); p = norm01(spectral(n, seed + 5, .9, 30)); c = mix(c, rgb(132, 120, 102), smooth(p, .80, .97) * .35)
    h = m * .00040 * (1 - rape) + norm01(couche) * .00016 + poil * .00005 + cote * .00006 * (.4 + rape) - rape * .0003
    save(nom, c, h, .86 - norm01(couche) * .10 + rape * .05, size=TAILLE_M[nom], ao_k=.5)


@mat(.5, "velours (banquettes, coussins)")
def velours_damas():
    """Burgundy and old-gold damask of the benches."""
    velours("velours_damas", rgb(68, 17, 17), rgb(118, 79, 40), rgb(98, 72, 55), 1301)


@mat(.5, "velours (rideaux)")
def velours_uni():
    """Plain curtain velvet, faded in stripes by the sun."""
    velours("velours_uni", rgb(66, 18, 18), rgb(66, 18, 18), rgb(104, 62, 48), 1321, False, 1.3)


@mat(.06, "laine (passepoil, cordons, franges)")
def cordon():
    """Twisted gold cord, tarnished."""
    n = N; u, v = grid(n); k = ((u * 3 + v * 6) % 1); b = np.sin(k * np.pi); f = norm01(spectral(n, 1341, 1.0, 30)); d = norm01(spectral(n, 1342, 2.0, 1)); fil = .5 + .5 * np.sin((u * 3 - v * 6) * 2 * np.pi * 7)
    c = mix(np.broadcast_to(rgb(70, 46, 20), (n, n, 3)), rgb(162, 122, 62), (b ** .7 * (.75 + .25 * fil)).astype(np.float32)); c = mix(c, rgb(64, 50, 34), smooth(d, .45, 1) * .5) * (.9 + .2 * f)[..., None]
    save("cordon", c, (b ** .6).astype(np.float32) * .0009 + fil.astype(np.float32) * .00005, .74 + .1 * f, size=.06, ao_k=.5)


def ecrire(nom, albedo, normal, orm):
    from PIL import Image
    for k, a, q in (("albedo", albedo, 90), ("normal", normal * .5 + .5, 93), ("orm", orm, 90)):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, nom + "_%s.webp" % k), quality=q, method=4)
    print("ok", nom, flush=True)


@mat(1.0, "tapis (tapis du salon)", 2048, True)
def tapis_salon():
    """Flat-woven Kabyle-style rug, 1.90 x 2.05 m, drawn stitch by stitch; original pattern. Worn along the path from the door, tea stains."""
    W, H_, n = 476, 512, 2048; j, i = np.mgrid[0:H_, 0:W]; x, y = np.abs(i - (W - 1) / 2), j - (H_ - 1) / 2; X = i - (W - 1) / 2
    ecru, rouge, noir, ocre, bleu = 0, 1, 2, 3, 4; g = np.full((H_, W), rouge); b = np.minimum((W - 1) / 2 - x, (H_ - 1) / 2 - np.abs(y)).astype(int)
    cote = ((W - 1) / 2 - x) < ((H_ - 1) / 2 - np.abs(y)); t = np.where(cote, np.abs(y), x).astype(int)                                       # position along the border, symmetric
    g[b < 60] = noir; g[(b >= 6) & (b < 9)] = ocre; k = b - 10; d = np.abs(t % 16 - 8); g[(k >= 0) & (k < 14)] = ecru; g[(k >= 0) & (k < 14) & (d * 1.6 < 13 - k)] = rouge; g[(k >= 14) & (k < 17)] = noir
    k = b - 27; m = (k >= 0) & (k < 26); g[m] = bleu; l = np.abs((t + 13) % 26 - 13) + np.abs(k - 13); g[m & (l < 13)] = ecru; g[m & (l < 10)] = rouge; g[m & (l < 6)] = noir; g[m & (l < 3)] = ocre
    g[(b >= 53) & (b < 56)] = ocre; k = b - 56; g[(k >= 0) & (k < 8)] = np.where((t[(k >= 0) & (k < 8)] // 4 + k[(k >= 0) & (k < 8)] // 4) % 2, ecru, noir)
    champ = b >= 64
    for cy in (-126, 0, 126):                                                  # three hooked medallions
        ay = np.abs(y - cy); L = x * .56 + ay
        for r, c in ((60, noir), (57, ecru), (52, noir), (49, bleu if cy else ocre), (40, noir), (38, rouge), (27, ecru), (24, noir), (21, ocre if cy else bleu), (12, noir), (10, ecru), (5, rouge)):
            g[champ & (L < r)] = c
        q = (x * .56 - ay + 200); g[champ & (L >= 40) & (L < 49) & (np.floor(q / 5) % 2 == 0)] = ecru                                           # comb between two lines
        cr = champ & (L >= 60) & (L < 70) & (np.floor((q + 2) / 9) % 2 == 0); g[cr] = noir; g[champ & (L >= 66) & (L < 70) & (np.floor((q + 6.5) / 9) % 2 == 0) & (np.floor((q + 2) / 9) % 2 == 1) & (np.floor((q + 2) % 9) > 5)] = noir     # hooks
        u_ = champ & (L >= 27) & (L < 38) & (np.abs((q % 10) - 5) < 1.6); g[u_] = ecru
    for cy in (-63, 63):                                            # fillers: small lozenges, crosses, combs
        for cx in (60, 118, 152):
            l = np.abs(x - cx) * .8 + np.abs(y - cy); z = champ & (l < 17)
            if cx == 118:
                dx, dy = np.abs(x - cx), np.abs(y - cy); g[champ & (((dx < 3) & (dy < 14)) | ((dy < 3) & (dx < 14)) | ((np.abs(dy - 11) < 2) & (dx < 7)) | ((np.abs(dx - 11) < 2) & (dy < 7)))] = ecru
            else:
                g[z] = ocre; g[z & (l < 13)] = noir; g[z & (l < 9)] = ecru; g[z & (l < 4)] = rouge
    pal = np.stack([rgb(158, 140, 106), rgb(98, 26, 22), rgb(30, 25, 25), rgb(146, 94, 40), rgb(32, 44, 62)]); rng = np.random.default_rng(1401)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); u, v = xx / n, yy / n; we = spectral(n, 1402, 2.6, 2) * .0016; px, py = np.clip((u + we) * W, 0, W - 1), np.clip((v + spectral(n, 1403, 2.6, 2) * .0014) * H_, 0, H_ - 1); a, c_ = px.astype(int), py.astype(int)
    c = pal[g[c_, a]]; lame = rng.normal(size=(H_, 9)).astype(np.float32); laine = lame[c_, np.minimum(8, (u * 9).astype(int))]; maille = rng.random((H_, W)).astype(np.float32)[c_, a]                                            # each weft from its own dye bath
    c = c * (.86 + .07 * laine + .22 * maille)[..., None]; fx, fy = px % 1, py % 1; cote_ = np.sin(((fy + .25 * np.where(a % 2, 1, -1) * 0) % 1) * np.pi) ** .6; gr = np.sin(((fx) % 1) * np.pi) ** .5; h = (cote_ * (.55 + .45 * gr)).astype(np.float32); c = c * (.50 + .56 * h)[..., None]
    pas = np.exp(-((u - .80 + .28 * v) / .15) ** 2) * .55 + np.exp(-(((u - .5) / .30) ** 2 + ((v - .22) / .13) ** 2)) * .5 + np.exp(-(((u - .16) / .11) ** 2 + ((v - .5) / .3) ** 2)) * .45      # where people walk and put their feet
    us = smooth(pas + spectral(n, 1404, 2.0, 3) * .10 + spectral(n, 1405, 1.0, 40) * .04, .42, .82); trame = .5 + .5 * np.cos(px * 2 * np.pi); c = mix(c, c * .55 + rgb(122, 108, 84) * .55, us * .6); c = mix(c, rgb(150, 136, 108), smooth(us, .72, 1) * trame * .65)       # warp showing
    for x0, y0, r0, f in ((.62, .40, .052, .7), (.405, .665, .035, .5), (.25, .84, .085, .85)):
        r = np.hypot((u - x0) * 1.0, (v - y0) * 1.08) / r0 + spectral(n, int(1410 + 100 * x0), 2.2, 3, 60) * .13; c = mix(c, rgb(38, 23, 15), (smooth(1 - r, -.05, .35) * .50 + np.exp(-((r - .93) / .07) ** 2) * .45) * f)
    sale = norm01(spectral(n, 1406, 2.8, 1)); c = mix(c, rgb(46, 37, 28), smooth(sale, .3, 1) * .45); pous = norm01(spectral(n, 1407, 1.0, 20)); c = mix(c, rgb(120, 110, 94), smooth(pous, .72, .95) * .18)
    N_ = normal_from_height((h * .0011 * (1 - .6 * us)).astype(np.float32), 1.97); ecrire("tapis_salon", c, N_, np.stack([.45 + .55 * h, np.full_like(h, .95), 0 * h], -1))


def etoile(x, y, k, saut, R):
    """Distance to the strapwork of a star polygon {k / saut} inscribed in radius R."""
    rho = R * math.cos(math.pi * saut / k); d = np.full(x.shape, 9., np.float32)
    for i in range(k):
        a = 2 * math.pi * (i + .5 * (saut % 2)) / k; d = np.minimum(d, np.abs(x * math.cos(a) + y * math.sin(a) - rho))
    return d


@mat(.30, "cuivre (plateau à thé)", N, True)
def cuivre_grave():
    """Chased tray, one sixth of the disc: U turns round (6 repeats), V runs from the centre to the rim, 30 cm."""
    n = N; u, v = grid(n); v = 1 - v; r = v * .300 + 1e-5; th = (u - .5) * math.pi / 3; x, y = r * np.cos(th), r * np.sin(th); mm = .001; tr = lambda d, w=.55: 1 - smooth(np.abs(d), w * mm * .5, w * mm * .5 + .45 * mm); cr = np.zeros((n, n), np.float32); mat_ = np.zeros((n, n), np.float32)
    def add(d, w=.6, m=None):
        nonlocal cr; t = tr(d, w); cr = np.maximum(cr, t if m is None else t * m)
    ann = lambda a, b: ((r > a) & (r < b)).astype(np.float32)
    for q in (.0105, .0120, .0880, .0900, .0925, .1240, .1262, .1700, .1722, .1745, .2120, .2142, .2230):
        add(r - q, .7)
    add(etoile(x, y, 12, 5, .088), .9, ann(.012, .088)); add(etoile(x, y, 12, 4, .088), .6, ann(.012, .088)); d5 = etoile(x, y, 12, 5, .088); mat_ = np.maximum(mat_, ann(.030, .088) * (d5 > 2.2 * mm))                                  # central star
    k = 24; a = np.arctan2(y, x)
    for s_ in (0, .5):                                                         # two interlaced waves of arches
        q = (a / (2 * math.pi / k) + s_) % 1 - .5; add((r - .108) - .0125 * np.cos(q * 2 * np.pi), .8, ann(.0925, .124)); add((r - .108) - .0095 * np.cos(q * 2 * np.pi), .45, ann(.0925, .124))
    q = (a / (2 * math.pi / k)) % 1 - .5; lx, ly = q * 2 * np.pi / k * r, r - .108; add(np.hypot(lx, ly) - .0028, .6); add(np.hypot(lx, ly) - .0008, 1.2)
    k = 12; q = (a / (2 * math.pi / k)) % 1 - .5; lx, ly = q * 2 * np.pi / k * r, r - .1475                                                     # palmettes in cartouches
    e = (np.abs(lx / .0330) ** 2.4 + np.abs(ly / .0190) ** 2.4) ** (1 / 2.4); add((e - 1) * .019, .8, ann(.1262, .170)); add((e - .90) * .019, .45, ann(.1262, .170)); mat_ = np.maximum(mat_, ann(.1275, .1690) * (e > 1.08))
    for ang, L_, w_ in ((0, .015, .0042), (.75, .0145, .0040), (-.75, .0145, .0040), (1.45, .0165, .0038), (-1.45, .0165, .0038), (2.3, .0095, .0030), (-2.3, .0095, .0030)):
        p, t = lx * math.sin(ang) + (ly + .002) * math.cos(ang), lx * math.cos(ang) - (ly + .002) * math.sin(ang); z = np.clip(p / L_, 0, 1); f_ = np.abs(t) - w_ * np.sin(np.pi * z ** .85) * .9; add(np.where((p > 0) & (p < L_), f_, 9), .6); add(np.where((p > .15 * L_) & (p < .8 * L_), t, 9), .4)
    k = 36; q = (a / (2 * math.pi / k)) % 1; tri = np.abs(q - .5) * 2; add(((r - .1745) / .0375 - tri) * .016, .8, ann(.1745, .212)); add(((r - .1745) / .0375 - tri - .22) * .016, .45, ann(.1745, .212)); add(((r - .1745) / .0375 - tri + .22) * .016, .45, ann(.1745, .212)); mat_ = np.maximum(mat_, ann(.1750, .2115) * (((r - .1745) / .0375 - tri) < -.30))      # chevrons
    k = 96; q = (a / (2 * math.pi / k)) % 1 - .5; add(np.hypot(q * 2 * np.pi / k * r, r - .2186) - .0022, .6); add(((r - .240) + .0065 * np.sin(a * 60)) , .6, ann(.226, .255)); add(((r - .240) - .0065 * np.sin(a * 60)), .6, ann(.226, .255))
    dv, _ = voronoi(n, 9000, 1431, 1, jitter=.6); po = (1 - smooth(dv[..., 0], .0022, .0040)) * mat_                                                                                    # punched ground
    usage = norm01(spectral(n, 1432, 2.2, 1)); fine = norm01(spectral(n, 1433, 1.2, 8)); scr = scratches(n, 1434, (1, .3), 2.0); ter = smooth(usage * .6 + fine * .4, .35, .85)
    c = mix(np.broadcast_to(rgb(176, 124, 66), (n, n, 3)), rgb(92, 60, 34), ter); c = mix(c, rgb(26, 19, 13), np.clip(cr * .85 + po * .65, 0, 1)); vert = smooth(norm01(spectral(n, 1435, 1.6, 5)), .82, .95) * (.35 + cr * .65); c = mix(c, rgb(62, 98, 80), vert * .55); c = mix(c, rgb(206, 160, 96), scr * .35)
    h = -cr * .00042 - po * .00020 - scr * .00002 + spectral(n, 1436, 1.4, 6, 40) * .00003; dy = .300 / n; dx = (r * math.pi / 3 / n + 1e-6); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * dx), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dy); lim = smooth(r, .002, .012); N_ = np.stack([-gx * lim, gy * lim, np.ones_like(h)], -1); N_ /= np.linalg.norm(N_, axis=-1, keepdims=True)
    ecrire("cuivre_grave", c, N_.astype(np.float32), np.stack([np.clip(1 - cr * .5 - po * .3, 0, 1), np.clip(.24 + ter * .26 + cr * .3 + vert * .3 + scr * .1, 0, 1), np.clip(1 - cr * .45 - vert * .7, 0, 1)], -1))


@mat(.25, "argent (théière)")
def argent_use():
    """Silver plate: black in the hollows, rubbed bright, brass showing where it is worn through."""
    n = N; a = norm01(spectral(n, 1441, 2.2, 2)); f = norm01(spectral(n, 1442, 1.1, 14)); scr = scratches(n, 1443, thr=1.8); br = smooth(norm01(spectral(n, 1445, 2.0, 2)) * .7 + f * .3, .72, .84); pt = smooth(norm01(spectral(n, 1446, .8, 40)), .80, .95)
    c = mix(np.broadcast_to(rgb(184, 178, 164), (n, n, 3)), rgb(74, 66, 58), smooth(a * .75 + f * .25, .35, .95) * .85); c = mix(c, rgb(150, 116, 66), br * .8); c = mix(c, rgb(26, 23, 21), pt * .55); c = mix(c, rgb(206, 202, 192), scr * .35)
    save("argent_use", c, -pt * .00006 - scr * .00003 + spectral(n, 1447, 1.6, 6, 30) * .00002, .20 + a * .22 + pt * .3 + scr * .12, np.clip(1 - pt * .5, 0, 1), size=.25, ao_k=.4)


@mat(.10, "argent (frise de la théière)")
def argent_grave():
    """Chased silver frieze: scrolling stem with leaves, punched ground, between two rows of beads. V across the frieze."""
    n = N; D = Dessin(n); t = np.linspace(0, 1, 160); D.trait(np.stack([t, .5 + .17 * np.sin(2 * np.pi * t * 2)], 1), .022)
    for i in range(4):
        x0 = .125 + .25 * i; s_ = 1 if i % 2 == 0 else -1; b = np.linspace(0, 4.3, 70); q = .125 * np.exp(-b * .34); D.trait(np.stack([x0 + q * np.cos(b * 1 + 2.6) * -1, .5 - s_ * (.045 + q * np.sin(b + 2.6) - .05)], 1), np.linspace(.020, .010, 70)); D.poly([(x0 + .030 * math.cos(a), .5 + s_ * .02 + .030 * math.sin(a)) for a in np.linspace(0, 6.28, 20)])
        for dx, a, L in ((-.07, -1.9, .11), (.07, -1.2, .11), (0, -1.57, .13)):
            D.feuille(x0 + dx, .5 + .17 * math.sin(4 * math.pi * (x0 + dx)) - s_ * .012, a if s_ < 0 else -a, L, .045, .4 * (1 if dx > 0 else -1) * s_, 255, 60)
    m = D.image(); u, v = grid(n); perle = np.zeros((n, n), np.float32)
    for y0 in (.055, .945):
        q = np.hypot(((u * 20) % 1 - .5) / 20, v - y0) / .021; perle = np.maximum(perle, np.sqrt(np.clip(1 - q * q, 0, 1)))
    li = (np.exp(-((v - .115) / .010) ** 2) + np.exp(-((v - .885) / .010) ** 2)); dv, _ = voronoi(n, 2600, 1451, 1, jitter=.5); po = (1 - smooth(dv[..., 0], .0035, .0065)) * (1 - m) * ((v > .13) & (v < .87)); rel = np.clip(blur(m, 5) * 1.0, 0, 1)
    a = norm01(spectral(n, 1452, 2.0, 2)); cre = np.clip(1 - m - perle - li, 0, 1); c = mix(np.broadcast_to(rgb(178, 172, 158), (n, n, 3)), rgb(92, 82, 70), a * .6); c = mix(c, rgb(30, 26, 23), np.clip(cre * .72 + po * .3, 0, 1))
    save("argent_grave", c, rel * .0006 + perle * .0009 + li * .0004 - po * .0002, .24 + cre * .30 + a * .12, 1 - cre * .4, size=.10, ao_k=.5)


@mat(.2, "poterie (incrustations de la table)")
def os_vieux():
    """Old bone: ivory gone yellow, brown pores along the grain, hairline cracks."""
    n = N; po = np.clip(spectral(n, 1461, .7, 50, 400, (1, .10)) - 1.5, 0, 1); a = norm01(spectral(n, 1462, 2.4, 1)); f = norm01(spectral(n, 1463, 1.2, 20, None, (1, .2))); crk = cracks(n, 60, 1464, .0010, .010, .6)
    c = mix(np.broadcast_to(rgb(178, 160, 122), (n, n, 3)), rgb(126, 98, 62), smooth(a, .25, 1) * .9); c = c * (.92 + .12 * f)[..., None]; c = mix(c, rgb(58, 38, 24), np.clip(po * .8 + crk * .8, 0, 1))
    save("os_vieux", c, -po * .00012 - crk * .0002 + f * .00004, .42 + a * .22 + po * .2, size=.2, ao_k=.5)


@mat(.05, "aucune (feuilles de menthe au fond des verres)")
def feuille_the():
    """Boiled mint gone brown."""
    n = 256; u, v = grid(n); f = norm01(spectral(n, 1471, 1.6, 4)); ner = np.exp(-((v - .5) / .03) ** 2) + .5 * np.exp(-((((u * 6 + np.abs(v - .5) * 5) % 1) - .5) / .07) ** 2); c = mix(np.broadcast_to(rgb(46, 42, 18), (n, n, 3)), rgb(24, 18, 10), f); c = mix(c, rgb(78, 68, 34), np.clip(ner, 0, 1) * .5)
    save("feuille_the", c, ner.astype(np.float32) * .0002 + f * .0001, .35 + .3 * f, size=.05)


def peindre_poterie(nom, bandes, seed, base=rgb(150, 92, 56), engobe=(.34, .93), taille=.6):
    """Hand-painted Kabyle-style pottery (original motifs): cream slip on the upper part, red ochre bands, fine black hatching. Laid once round the pot, V from foot to lip."""
    n = N; u, v = grid(n); v = 1 - v; tr = spectral(n, seed, 2.2, 6, 90); u = (u + tr * .0014) % 1; v = v + spectral(n, seed + 1, 2.2, 6, 90) * .0014; cr, ro, no = (np.zeros((n, n), np.float32) for _ in range(3))
    cr = smooth(v, engobe[0], engobe[0] + .004) * (1 - smooth(v, engobe[1], engobe[1] + .004)); aa = .0016; L = lambda d, w: 1 - smooth(np.abs(d), w / 2, w / 2 + aa)
    y = engobe[0] + .004
    for genre, h, k in bandes:
        t = (v - y) / h; m = ((t >= 0) & (t < 1)).astype(np.float32); x = (u * k) % 1; tri = np.abs(x * 2 - 1); ex, ey = 1 / k, h; pente = 1 / math.hypot(2 / ex, 1 / ey)
        if genre == "rouge":
            ro = np.maximum(ro, m)
        elif genre == "lignes":
            for q in (.15, .5, .85):
                no = np.maximum(no, L((t - q) * h, .0032) * m)
        elif genre == "dents":
            no = np.maximum(no, (t < tri).astype(np.float32) * m)
        elif genre == "quadrille":                                             # triangles filled with cross-hatching
            q = np.minimum(L(((u * k * 9) % 1 - .5) * ex / 9, .0022) + L(((t * 6 + u * k * 6) % 1 - .5) * h / 6, .0022) + L(((t * 6 - u * k * 6) % 1 - .5) * h / 6, .0022), 1); no = np.maximum(no, np.maximum(L((t - tri) * pente, .0048), q * (t < tri)) * m); ro = np.maximum(ro, ((t > tri + .22)).astype(np.float32) * m)
        elif genre == "losanges":
            d = np.abs(x - .5) * 2 + np.abs(t - .5) * 2; e = pente
            for r0, w in ((.97, .0050), (.80, .0028)):
                no = np.maximum(no, L((d - r0) * e, w) * m)
            ro = np.maximum(ro, (d < .66) * m); no = np.maximum(no, L((d - .66) * e, .0036) * m); cr2 = (d < .30) * m; ro = ro * (1 - cr2); no = np.maximum(no, L((d - .30) * e, .0036) * m); no = np.maximum(no, (d < .10) * m)
            c = np.minimum(np.hypot((x if False else (x + .5) % 1 - .5) * ex, (t - .5) * h), 9); no = np.maximum(no, (1 - smooth(np.abs(c - .012), .0012, .0028)) * m); no = np.maximum(no, (1 - smooth(c, .003, .0045)) * m)
        elif genre == "chevrons":
            for q in (-.30, 0, .30):
                no = np.maximum(no, L((t - .2 - .6 * tri - q * .5) * pente * 1.3, .0040) * m)
        elif genre == "peigne":
            no = np.maximum(no, np.maximum((t < .16), (np.abs(((u * k * 5) % 1) - .5) < .16) & (t < .86)).astype(np.float32) * m)
        elif genre == "damier":
            no = np.maximum(no, ((np.floor(u * k * 4) + np.floor(t * 3)) % 2 == 0).astype(np.float32) * m)
        y += h
    main = norm01(spectral(n, seed + 2, 1.5, 10, None, (.10, 1))); us = norm01(spectral(n, seed + 3, 1.8, 3)); ec = smooth(norm01(spectral(n, seed + 4, 1.5, 6)), .86, .90); grain = spectral(n, seed + 5, .8, 60); feu = norm01(spectral(n, seed + 6, 2.8, 1)); gr = np.clip(spectral(n, seed + 9, .5, 140) - 2.6, 0, 1)
    terre = mix(np.broadcast_to(base, (n, n, 3)), base * .62, main * .6); c = mix(terre, mix(rgb(186, 164, 124), rgb(160, 132, 92), main), cr * (1 - .35 * smooth(us, .55, .9))); eff = (1 - .75 * smooth(us, .66, .90)) * (.72 + .28 * main)
    c = mix(c, rgb(112, 40, 24) * 1.0, ro * eff); c = mix(c, rgb(30, 23, 19), no * eff); c = mix(c, base * .9, ec * .9); c = mix(c, rgb(34, 26, 21), smooth(feu, .60, 1) * .62); c = mix(c, rgb(210, 196, 166), gr * .4); c = c * (1 + .035 * grain)[..., None]
    crq = cracks(n, 420, seed + 7, .0009, .004, .35); c = mix(c, rgb(44, 32, 24), crq * .45); h = main * .00025 + grain * .00003 + cr * .00006 - ec * .0005 - crq * .0002 + (ro + no) * .00003
    save(nom, c, h, .46 + main * .12 + smooth(us, .5, .9) * .22 + ec * .2 - ro * eff * .06, size=taille, ao_k=.6)


@mat(.6, "poterie (vase, jarres et bols peints)", N, True)
def poterie_kabyle():
    peindre_poterie("poterie_kabyle", [("rouge", .018, 1), ("lignes", .026, 1), ("quadrille", .085, 12), ("lignes", .026, 1), ("losanges", .150, 9), ("lignes", .026, 1), ("damier", .030, 18), ("rouge", .022, 1), ("chevrons", .085, 16), ("lignes", .026, 1), ("dents", .035, 40), ("rouge", .030, 1)], 1501)


@mat(.15, "cire (bougies)")
def cire_use():
    """Tallow candle: yellowed, dusty, soot and drips."""
    n = N; a = norm01(spectral(n, 1521, 2.4, 1)); f = norm01(spectral(n, 1522, 1.2, 10)); s_ = smooth(norm01(spectral(n, 1523, 1.7, 4)), .70, .95); gr = np.clip(spectral(n, 1524, .5, 120) - 2.6, 0, 1)
    c = mix(np.broadcast_to(rgb(202, 180, 136), (n, n, 3)), rgb(176, 142, 90), a * .8); c = mix(c, rgb(92, 76, 56), s_ * .45 + gr * .6); save("cire_use", c, f * .00006 - gr * .0001, .34 + a * .14 + s_ * .3, size=.15, ao_k=.3)


@mat(.2, "noir (aiguilles de l'horloge)")
def acier_bleui():
    """Blued steel, spotted with rust."""
    n = N; p = norm01(spectral(n, 1531, .9, 30)); a = norm01(spectral(n, 1532, 1.8, 3)); r = smooth(p * .5 + a * .5, .66, .80); c = mix(np.broadcast_to(rgb(28, 34, 52), (n, n, 3)), rgb(46, 42, 46), a); c = mix(c, rgb(110, 60, 32), r * .9)
    save("acier_bleui", c, r * p * .00008, .30 + a * .12 + r * .45, 1 - r * .9, size=.2, ao_k=.4)


# ------------------------------------------------------------------ big surfaces of the salon. Height above the floor = V, so damp and grime stay where they belong
def ecailles(n, seed, part, bord=.0022, taille=2.0):
    """Flaked paint: returns (bare 0..1, lifted rim 0..1) with sharp, angular outlines. part: map 0..1 of how likely the coat is to be gone."""
    d, i = voronoi(n, 5200, seed, 2, wobble=.0016); r = np.random.default_rng(seed).random(5200).astype(np.float32)[i]; m = norm01(spectral(n, seed + 1, 2.1, 3) * .75 + spectral(n, seed + 2, 1.1, 40) * .25)
    q = blur(((m * .8 + r * .2) > 1 - part).astype(np.float32), .9); nu = smooth(q, .42, .58); k = bord * n / taille; rim = np.clip(blur(nu, k) * (1 - nu) * 2.2, 0, 1); return nu, rim


@mat(2.0, "mur_s (bas des murs du salon, de 0 à 1,35 m)", 2048)
def salon_bas():
    """Green oil paint over an older blue one: brush marks, greasy hands, scuffs, rising damp and salt along the floor. V = height / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = norm01(spectral(n, 2001, 2.5, 1)); br = spectral(n, 2002, 1.3, 40, 900, (.05, 1)); br2 = spectral(n, 2003, 1.6, 8, 120, (.10, 1)); por = spectral(n, 2004, 1.0, 90)
    c = mix(rgb(50, 82, 66), rgb(68, 98, 78), big) * (1 + br * .035 + br2 * .03)[..., None]
    gras = norm01(spectral(n, 2005, 2.0, 2)) * np.exp(-((z - 1.02) / .26) ** 2); c = mix(c, rgb(34, 40, 30), smooth(gras, .40, .85) * .6)
    coul = coulures(n, 2006, 46, 1.7, .18); c = mix(c, rgb(44, 38, 26), coul * .58 * smooth(z, .1, .8))
    hum = smooth(.62 - z + (norm01(spectral(n, 2007, 2.2, 2)) - .5) * .55, 0, .55)                                     # rising damp
    nu, rim = ecailles(n, 2010, .13 + hum * .62 + .10 * smooth(big, .7, 1)); nu2, _ = ecailles(n, 2020, .10 + hum * .52)                # nu: green gone; nu2: blue gone too
    bleu = mix(rgb(92, 116, 126), rgb(74, 98, 110), big) * (1 + br2 * .05)[..., None]; pl = norm01(spectral(n, 2008, 1.9, 5)); plat = mix(rgb(150, 132, 104), rgb(112, 96, 74), pl) * (1 + por * .05)[..., None]; nu2 = nu2 * nu
    c = mix(c, bleu, nu); c = mix(c, plat, nu2); bordn = np.clip(blur(nu, 1.4) - nu, 0, 1) * 2; c = mix(c, rgb(24, 30, 24), np.clip(blur(nu, 5) * (1 - nu) * .7, 0, 1) * .5); c = mix(c, rgb(150, 160, 140), np.clip(bordn * 1.4, 0, 1) * .35)
    sel = smooth(norm01(spectral(n, 2009, 1.0, 24)), .62, .92) * smooth(hum, .35, .9) * nu2; c = mix(c, rgb(206, 200, 186), sel * .75)
    crq = cracks(n, 900, 2011, .0006, .004, .30); fis = cracks(n, 16, 2012, .00055, .02, .42); c = mix(c, rgb(26, 28, 22), np.clip(crq * .6 * (1 - nu) + fis, 0, 1))
    eraf = np.clip(spectral(n, 2013, .5, 14, None, (.05, 1)) - 2.7, 0, 1) * np.exp(-((z - .80) / .16) ** 2); c = mix(c, rgb(120, 128, 108), np.clip(eraf * 1.6, 0, 1) * .7)
    bas = smooth(.16 - z + (norm01(spectral(n, 2014, 1.8, 6)) - .5) * .12, 0, .16); c = mix(c, rgb(40, 33, 24), bas * .70)                                 # mop line
    lig = smooth(z + br2 * .0009, 1.318, 1.3195) * (1 - smooth(z + br * .0006, 1.3500, 1.3512)); usl = 1 - .8 * smooth(norm01(spectral(n, 2015, 1.4, 14)), .74, .86); c = mix(c, rgb(62, 32, 22) * 1.0, lig * usl * (1 - nu))     # dark red border line
    pou = norm01(spectral(n, 2016, 1.4, 3)); c = c * (1 + por * .018)[..., None]
    h = br * .00005 + br2 * .00010 + por * .00002 * (1 + nu2 * 4) - nu * .00028 - nu2 * .00035 + rim * .00055 - crq * .00018 * (1 - nu) - fis * .0010 + sel * .0003 + lig * usl * (1 - nu) * .00008
    r = .26 + smooth(gras, .3, .9) * .18 + smooth(coul, .5, 1) * .18 + pou * .14 + nu * .32 + nu2 * .22 + crq * .2 + bas * .3 + eraf * .2; save("salon_bas", c, h, r, size=2.0, ao_k=.7)


@mat(2.0, "mur_s (haut des murs du salon, de 1,35 à 2,85 m)", 2048)
def salon_haut():
    """Distemper on plaster: smoke-yellowed, tide marks running down from the ceiling, mould, flakes, hairline cracks. V = (height - 1.35) / 2 m."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = norm01(spectral(n, 2041, 2.6, 1)); tal = spectral(n, 2042, 2.0, 4, 90, (1, .5)); por = spectral(n, 2043, .9, 90); pin = spectral(n, 2044, 1.4, 50, 700, (1, .07))
    c = mix(rgb(178, 164, 134), rgb(150, 132, 100), big) * (1 + pin * .022 + por * .016)[..., None]
    fum = smooth(z + (big - .5) * .5, .9, 1.55); c = mix(c, rgb(104, 84, 56), fum * .38)
    tac = norm01(spectral(n, 2045, 2.6, 1, 22, (1, .55))) * .55 + smooth(z, .2, 1.5) * .45; an = np.exp(-((tac - .66) / .010) ** 2) * .8 + np.exp(-((tac - .74) / .007) ** 2) * .5 + smooth(tac, .66, .70) * .42; c = mix(c, rgb(98, 70, 38), np.clip(an, 0, 1) * .55)
    coul = coulures(n, 2046, 40, 1.6, .22); c = mix(c, rgb(84, 64, 40), coul * smooth(z, .1, 1.4) * .55)
    moi = smooth(norm01(spectral(n, 2047, 1.3, 10)) * .55 + norm01(spectral(n, 2048, 2.6, 1, 8)) * .45 + smooth(z, 1.0, 1.5) * .16, .72, .86); pts = smooth(norm01(spectral(n, 2049, .8, 70)), .60, .80); c = mix(c, rgb(38, 40, 33), moi * (.35 + .55 * pts))
    nu, rim = ecailles(n, 2050, .10 + .30 * smooth(tac, .60, .78)); gris = mix(rgb(140, 128, 110), rgb(112, 100, 84), big) * (1 + por * .06)[..., None]; c = mix(c, gris, nu); c = mix(c, rgb(66, 54, 38), np.clip(blur(nu, 4) * (1 - nu), 0, 1) * .45)
    crq = cracks(n, 520, 2051, .0005, .006, .22); fis = cracks(n, 12, 2052, .00060, .022, .50); c = mix(c, rgb(44, 36, 27), np.clip(crq * .5 + fis * .95, 0, 1)); bas = np.exp(-(z / .035) ** 2); c = mix(c, rgb(92, 76, 54), bas * .35)
    h = tal * .00055 + pin * .00003 + por * .00003 * (1 + nu * 2) - nu * .00045 + rim * .0008 - crq * .0002 - fis * .0014; save("salon_haut", c, h, .86 - np.clip(an, 0, 1) * .10 + nu * .06 - moi * .08, size=2.0, ao_k=.7)


@mat(2.0, "haut des murs du salon, de 1,35 à 2,85 m (remplace salon_haut)", 2048)
def salon_platre():
    """Plaster floated flat, then three coats of distemper: grain of sand, the arcs of the float, brush lines, rubbed-off chalk. What repeats every two metres stays faint; damp only under the ceiling. V = (height - 1.35) / 2 m."""
    n = 2048; s = 2060; u, v = grid(n); z = (1 - v) * 2.0; a, b = norm01(spectral(n, s, 2.8, 1, 5)), norm01(spectral(n, s + 1, 1.6, 5, 60)); gr = spectral(n, s + 2, .7, 160); gr2 = spectral(n, s + 3, .5, 380); br = spectral(n, s + 4, 1.2, 60, 700, (1, .05)); br2 = spectral(n, s + 5, 1.2, 60, 700, (.05, 1)); cx = smooth(norm01(spectral(n, s + 6, 2.0, 3, 14)), .42, .58); pin = br * cx + br2 * (1 - cx)      # the brush crossed its own lines
    r = np.random.default_rng(s + 7); ar = np.zeros((n, n), np.float32)                                   # edge of the float: long shallow arcs, one side of the line higher than the other
    for _ in range(46):
        x0, y0, R_, t0, dt = r.random(), r.random(), r.uniform(.16, .42), r.uniform(0, 6.283), r.uniform(.5, 1.1); du, dv = (u - x0 + .5) % 1 - .5, (v - y0 + .5) % 1 - .5; q = np.hypot(du, dv) - R_ / 2; t = (np.arctan2(dv, du) - t0) % 6.2832; w = smooth(t, 0, .25) * (1 - smooth(t, dt, dt + .35)); ar += w * r.uniform(.4, 1) * np.exp(-np.abs(q) / .0045) * (q > 0) * np.clip(1 - np.abs(du) * 2.0, 0, 1)
    c = mix(rgb(182, 169, 140), rgb(166, 150, 118), a * .7 + b * .3) * (1 + pin * .016 + gr * .014 + gr2 * .010)[..., None]; cr = smooth(norm01(spectral(n, s + 8, 1.5, 8, 500, (1, .6))) + pin * .02, .50, .86); c = mix(c, rgb(194, 184, 158), cr * .26); gt = blur(np.clip(gr, 0, 3), 1.2); c = c * (1 - np.clip(-gr, 0, 2) * .022)[..., None]
    fum = smooth(z + (a - .5) * .30 + (b - .5) * .10, .95, 1.62); c = mix(c, rgb(112, 92, 64), fum * .34); xw = np.arange(n) / n * 6.2832; q = np.random.default_rng(s + 9); wav = 1.24 + sum(np.sin(j * xw + q.uniform(0, 6.283)) * q.uniform(.4, 1) * .13 / j ** .8 for j in range(1, 9)); dz = z - wav[None, :] + (norm01(spectral(n, s + 13, 2.2, 3, 60, (1, .5))) - .5) * .34 + spectral(n, s + 14, 1.6, 30, 300) * .008                                           # damp come down from the slab: one ragged front, a brown line where it stopped
    hum = smooth(dz, -.01, .22) * .8 + smooth(dz, -.004, .012) * .2; li = np.exp(-np.clip(np.abs(dz - .004) / .009, 0, 6) ** 1.2) * smooth(a * .5 + b * .5, .35, .65); c = mix(c, rgb(124, 100, 66), hum * .36); c = mix(c, rgb(98, 70, 40), li * .22); coul = coulures(n, s + 10, 26, 1.3, .16); c = mix(c, rgb(92, 72, 46), coul * smooth(z, .55, 1.4) * .34)
    pts = smooth(norm01(spectral(n, s + 11, .8, 90)), .60, .80); moi = smooth(norm01(spectral(n, s + 12, 1.5, 8)) * .7 + smooth(z, 1.0, 1.5) * .30, .76, .92); c = mix(c, rgb(46, 47, 39), moi * (.18 + .62 * pts))
    nu, rim = ecailles(n, s + 20, .10 + .20 * smooth(dz, -.10, .12), .0016); c = mix(c, rgb(146, 136, 118) * (1 + gr * .05)[..., None], nu * .9); c = mix(c, rgb(92, 78, 56), np.clip(blur(nu, 3) * (1 - nu), 0, 1) * .30); crq = cracks(n, 420, s + 15, .00035, .006, .26); c = mix(c, rgb(66, 54, 40), crq * .42); eg = scratches(n, s + 16, thr=2.5); c = mix(c, rgb(120, 104, 78), eg * .25)
    h = gt * .00016 + gr2 * .00003 + pin * .00006 + b * .00060 + a * .0012 + ar * .00042 - nu * .00030 + rim * .00030 - crq * .00016 - eg * .00006; save("salon_platre", c, h, .90 - hum * .10 + nu * .04 - moi * .05, size=2.0, ao_k=.6)


@mat(2.0, "enduit (plafond du salon)", 2048)
def salon_plafond():
    """Whitewash browned by the stove: soft trowel waves, tide rings, soot, coats curling off."""
    n = 2048; big = norm01(spectral(n, 2061, 2.6, 1)); tal = spectral(n, 2062, 2.1, 3, 60); por = spectral(n, 2063, .9, 90); c = mix(rgb(170, 160, 136), rgb(136, 120, 92), big) * (1 + por * .018)[..., None]
    tac = norm01(spectral(n, 2064, 2.7, 1, 16)); an = sum(np.exp(-((tac - a) / w) ** 2) * k for a, w, k in ((.60, .008, .8), (.67, .006, .5), (.75, .006, .7), (.84, .008, .5))) + smooth(tac, .60, .66) * .30 + smooth(tac, .75, .8) * .2; c = mix(c, rgb(96, 68, 36), np.clip(an, 0, 1) * .60)
    sui = smooth(norm01(spectral(n, 2065, 2.2, 1)), .55, 1); c = mix(c, rgb(52, 44, 34), sui * .40); moi = smooth(norm01(spectral(n, 2066, 1.4, 8)) * .6 + tac * .4, .66, .80) * smooth(norm01(spectral(n, 2067, .8, 70)), .5, .8); c = mix(c, rgb(38, 40, 33), moi * .75)
    nu, rim = ecailles(n, 2070, .08 + .40 * smooth(tac, .55, .8)); c = mix(c, mix(rgb(150, 138, 118), rgb(118, 104, 84), big), nu); c = mix(c, rgb(66, 54, 38), np.clip(blur(nu, 4) * (1 - nu), 0, 1) * .45); crq = cracks(n, 420, 2071, .0005, .006, .3); fis = cracks(n, 10, 2072, .0007, .022, .6); c = mix(c, rgb(44, 36, 27), np.clip(crq * .5 + fis, 0, 1))
    h = tal * .0008 + por * .00003 - nu * .0004 + rim * .0010 - crq * .0002 - fis * .0015; save("salon_plafond", c, h, .88 - np.clip(an, 0, 1) * .10 + nu * .05, size=2.0, ao_k=.7)


@mat(1.6, "granito (sol du salon)", 2048)
def granito_salon():
    """Sixteen different 40 cm terrazzo tiles, from the cleanest (bottom left) to the most worn and stained: the floor picks them tile by tile."""
    n = 2048; rng = np.random.default_rng(2081); u, v = grid(n); base = np.broadcast_to(rgb(132, 122, 106), (n, n, 3)).copy() * (1 + spectral(n, 2082, .9, 60) * .03)[..., None]; pal = np.stack([rgb(188, 178, 160), rgb(86, 68, 55), rgb(142, 84, 60), rgb(54, 52, 50), rgb(162, 142, 112), rgb(204, 198, 186), rgb(108, 112, 104)]); chips = np.zeros((n, n), np.float32)
    for cnt, thr, k, sd in ((4200, .0036, .34, 1), (14000, .0022, .42, 2), (52000, .0012, .40, 3)):
        d, i = voronoi(n, cnt, 2083 + sd * 10, 2, wobble=.0010); e = smooth(d[..., 1] - d[..., 0], thr * .30, thr * .42) * (rng.random(cnt)[i] < k) * (chips < .5); col = pal[rng.integers(0, len(pal), cnt)][i] * (.82 + .32 * rng.random(cnt)[i])[..., None]; base = mix(base, col, e * .88); chips = np.maximum(chips, e)
    U, V = (u * 4) % 1, ((1 - v) * 4) % 1; ci = (np.floor(u * 4) + 4 * np.floor((1 - v) * 4)).astype(int); vieux = (ci / 15).astype(np.float32); ton = rng.random((16, 3)).astype(np.float32)[ci]; c = base * (.88 + .16 * ton[..., :1]) * (1 + (ton - .5) * .05); b = np.minimum(np.minimum(U, 1 - U), np.minimum(V, 1 - V)) * .4      # metres to the edge
    sale = norm01(spectral(n, 2084, 1.9, 5)); coin = np.exp(-b / .022); c = mix(c, rgb(52, 42, 31), np.clip((sale * .9 - .55 + vieux * .55) * .9 + coin * (.25 + .5 * vieux) * (.4 + sale), 0, .82))
    tac = norm01(spectral(n, 2085, 2.4, 3, 30)); an = (np.exp(-((tac - .62) / .012) ** 2) * .8 + smooth(tac, .62, .67) * .35) * smooth(vieux, .45, .8); c = mix(c, rgb(58, 36, 20), an * .55)
    scr = scratches(n, 2086, (1, .06), 2.2) + scratches(n, 2087, (.06, 1), 2.35); c = mix(c, rgb(176, 168, 150), np.clip(scr, 0, 1) * .30); fis = cracks(n, 34, 2088, .0005, .012, .30) * smooth(vieux, .5, .7); pic = smooth(norm01(spectral(n, 2089, 1.0, 50)), .88, .95) * (1 - chips) * (.3 + vieux); c = mix(c, rgb(40, 33, 26), np.clip(fis + pic * .8, 0, 1))
    ec, _ = ecailles(n, 2090, .05 + .12 * vieux, taille=1.6); ec = ec * smooth(coin + (sale - .5) * .3, .45, .62); c = mix(c, rgb(118, 106, 88), ec * .85); jo = 1 - smooth(b + (sale - .5) * .0004, .0012, .0022); c = mix(c, rgb(40, 33, 25), jo * .9)
    h = -jo * .0014 - fis * .0009 - pic * .0006 - ec * .0014 - scr * .00005 + chips * .00004; r = .17 + sale * .16 + vieux * .22 + coin * .12 + np.clip(scr, 0, 1) * .15 + ec * .45 + jo * .55 + pic * .3 - chips * .03 - an * .05; save("granito_salon", c, h, r, size=1.6, ao_k=.6)


@mat(.5, "nouvelle matière : plâtre cassé et gravats", 1024)
def platre_casse():
    """Broken plaster: chalky skin, sand and lime inside, pebbles, straw-coloured dust."""
    n = N; a = norm01(spectral(n, 2101, 1.6, 4)); g_ = spectral(n, 2102, .7, 60); d, i = voronoi(n, 2600, 2103, 2, wobble=.004); s_ = (np.random.default_rng(3).random(2600)[i] > .72) * smooth(d[..., 1] - d[..., 0], .002, .005); c = mix(rgb(166, 152, 128), rgb(122, 106, 82), a) * (1 + g_ * .07)[..., None]; c = mix(c, rgb(104, 92, 78) * 1.0, s_ * .7); c = mix(c, rgb(196, 188, 170), smooth(norm01(spectral(n, 2104, 1.8, 6)), .62, .85) * .6)
    save("platre_casse", c, a * .0022 + g_ * .00025 + s_ * .0012, .93 - s_ * .1, size=.5, ao_k=.9)


@mat(.84, "nouvelle matière : briques creuses sous le plâtre", 1024)
def brique_creuse():
    """Hollow red bricks, grooved faces, squeezed-out mortar, soot. Courses of 21 cm, bricks of 28 cm."""
    n = N; u, v = grid(n); w = spectral(n, 2111, 2.0, 4, 60) * .0016; y = ((1 - v + w) % 1) * 4; k = np.floor(y).astype(int) % 4; fy = y % 1; x = ((u + spectral(n, 2112, 2.0, 4, 60) * .0016) % 1) * 3 + (k % 2) * .5; j = np.floor(x).astype(int) % 3; fx = x % 1; b = np.minimum(np.minimum(fx, 1 - fx) * .28, np.minimum(fy, 1 - fy) * .21); jo = 1 - smooth(b + spectral(n, 2113, 1.6, 10) * .0014, .0055, .0085)
    t = np.random.default_rng(8).random((4, 3)).astype(np.float32)[k, j]; a = norm01(spectral(n, 2114, 1.8, 4)); g_ = spectral(n, 2115, .8, 60); str_ = .5 + .5 * np.cos(fy * .21 / .0105 * 2 * np.pi); str_ = smooth(str_, .2, .8); c = mix(rgb(142, 78, 54), rgb(104, 56, 42), t) * (.85 + .25 * a + g_ * .05)[..., None] * (.80 + .20 * str_)[..., None]
    mo = mix(rgb(138, 126, 108), rgb(96, 86, 70), a) * (1 + g_ * .08)[..., None]; bav = smooth(norm01(spectral(n, 2116, 1.8, 7)) * .7 + norm01(spectral(n, 2118, 1.1, 40)) * .3, .52, .62); voile = norm01(spectral(n, 2119, 1.9, 3)); c = mix(c, mo * 1.05, .22 + .30 * voile); c = mix(c, mo, np.maximum(jo, bav * .92)); c = mix(c, rgb(34, 27, 21), smooth(norm01(spectral(n, 2117, 2.2, 1)), .55, 1) * .55)
    h = str_ * .0016 * (1 - jo) * (1 - bav) - jo * .0050 + bav * .0022 + a * .0008 + g_ * .0002; save("brique_creuse", c, h, .90 - t * .06, size=.84, ao_k=.9)


@mat(.8, "bois_vieux (volets du salon)")
def bois_peint():
    """Shutter wood: faded blue-grey paint in thin coats, gone on the edges and along the grain, grey weathered wood under it."""
    n = N; ring, pore, soie, e = veines(n, 2121, 14, 1.0); bo = mix(rgb(126, 108, 88), rgb(84, 68, 52), np.clip(ring * .6 + (e - .5) * .5, 0, 1)); bo = mix(bo, rgb(40, 32, 25), pore * .7); big = norm01(spectral(n, 2122, 2.4, 1)); br = spectral(n, 2123, 1.2, 30, 400, (1, .05))
    m = norm01(spectral(n, 2124, 1.6, 4, None, (1, .22)) * .7 + spectral(n, 2125, 1.0, 40, None, (1, .12)) * .3); q = blur((m > .52 - .10 * big + ring * .06).astype(np.float32), .8); pe = smooth(q, .4, .6); rim = np.clip(blur(1 - pe, 2.2) * pe * 2, 0, 1); c = mix(rgb(74, 104, 116), rgb(104, 128, 132), big) * (1 + br * .035)[..., None]; crq = cracks(n, 1300, 2126, .0010, .003, .55) * pe
    c = mix(bo, c, pe); c = mix(c, rgb(36, 34, 30), np.clip(crq * .6 + blur(pe, 3) * (1 - pe) * .5, 0, 1)); sale = smooth(norm01(spectral(n, 2127, 2.0, 2)), .5, .95); c = mix(c, rgb(48, 42, 33), sale * .45)
    save("bois_peint", c, pe * .00022 + rim * .0003 + br * .00003 * pe - crq * .0002 - pore * .00015 * (1 - pe) + ring * .0001 * (1 - pe), .48 + (1 - pe) * .36 + sale * .12, size=.8, ao_k=.6)


# ------------------------------------------------------------------ the old house. Heights are kept in build/ so that the masonry can be modelled from the same drawing
def fil(n, seed, NR, noeuds, nf, longue=.60, large=.10, ondul=.085):
    """Grain of weathered softwood, V along the fibres: NR year rings across the tile, knots (x, y, radius, in tiles) the grain flows round, nf drying splits that follow it. Returns ridge 0..1, fibres, coarse fibres, knots 0..1, rings of the knots, distance to them, splits 0..1, their lips."""
    u, v = grid(n); R = np.random.default_rng(seed); w = (champ_(n, seed + 1, 2.6, 1, 6) - .5) * ondul + (champ_(n, seed + 2, 2.2, 2, 30, (1, .10)) - .5) * .020; px = u + w; kn = np.zeros((n, n), np.float32); dk = np.full((n, n), 9., np.float32); ph = px * NR
    for x, y, r in noeuds:     # knots: in tiles
        dx, dy = (px - x + .5) % 1 - .5, (v - y + .5) % 1 - .5; e = np.exp(-(dx / (r * 3.4)) ** 2 - (dy / (r * 6.5)) ** 2); ph = ph - dx * NR * e * .86; d = np.hypot(dx, dy * .80) / r * (1 + .10 * (champ_(n, seed + 3, 2, 12) - .5)); dk = np.minimum(dk, d); kn = np.maximum(kn, smooth(1.12 - d, 0, .16))
    t = ph; k = np.floor(t).astype(int); f = t - k; k = k % NR; rr = R.random((NR, 4)).astype(np.float32)[k]; cr = .50 + .34 * rr[..., 0]; hi = np.where(f < cr, f / cr, np.clip((1 - f) / (1 - cr), 0, 1)); hi = hi ** (1.3 + 1.2 * rr[..., 1])      # slow climb of the spring wood, sharp fall after the winter wood
    fib0 = spectral(n, seed + 10, 1.4, 20, 200); ck = .5 + .5 * np.cos(np.clip(dk, 0, 2) ** .8 * 26 + fib0 * 1.2); hi = hi * (1 - kn) + kn * (.42 + .22 * ck); fib = spectral(n, seed + 4, .9, 60, None, (1, .012)); fib2 = spectral(n, seed + 5, 1.0, 14, 200, (1, .02))
    fe, lv = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    gx = np.clip(np.hypot(*(np.minimum(np.abs(np.roll(ph, -1, k_) - ph), np.abs(np.abs(np.roll(ph, -1, k_) - ph) - NR)) for k_ in (0, 1))), .012, .5); gx = blur(gx, 2)      # grain lines per pixel
    for _ in range(nf):                                                        # splits along the grain
        p0, y0, L, l = R.random() * NR, R.random(), float(np.clip(R.lognormal(-1.9, .6), .05, longue)), float(R.lognormal(large, .45)); dy = (v - y0 + .5) % 1 - .5; ta = np.clip(1 - (dy / (L / 2)) ** 2, 0, 1); dp = ((ph + .22 * np.sin(v * 2 * np.pi * 3 + p0) + .10 * np.sin(v * 2 * np.pi * 11 + 2 * p0) - p0 + NR / 2) % NR - NR / 2) / gx; e = np.abs(dp) / (l * ta * (1 + .35 * np.sin(v * 2 * np.pi * 47 + p0)) + .02); fe = np.maximum(fe, (1 - smooth(e, .45, 1.5)) * smooth(ta, 0, .15)); lv = np.maximum(lv, np.exp(-(dp / (l * 3.0 + 1)) ** 2) * ta)
    return hi, fib, fib2, kn, ck, dk, fe * (1 - kn * .6), lv


def champ_(n, seed, b=2.0, lo=2, hi=None, st=(1, 1)):
    return norm01(spectral(n, seed, b, lo, hi, st))


def releve(nom, h):
    d = os.path.join(os.path.dirname(OUT.rstrip("/")), "..", "..", "build"); os.makedirs(d, exist_ok=True); np.save(os.path.join(d, "relief_%s.npy" % nom), h.astype(np.float32))


def pierres(n, nb, seed, joint, etire=(1, 1), ondul=.010, taille=2.0, arrondi_=.010):
    """Rubble: returns (stone 0..1, distance to the joint in metres, stone id, random per stone). Smooth edges, rounded corners, uneven joints."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); pts = rng.random((nb, 2)) * np.array(etire); u, v = grid(n); w = lambda k: spectral(n, seed + k, 4.2, 4, 26) * ondul + spectral(n, seed + k + 9, 3.6, 16, 90) * ondul * .22
    q = np.stack([((u + w(1)) % 1).ravel() * etire[0], ((v + w(2)) % 1).ravel() * etire[1]], 1); q = np.minimum(q, np.array(etire) - 1e-6); d, i = cKDTree(pts, boxsize=etire).query(q, k=2, workers=2); d = d.reshape(n, n, 2).astype(np.float32); i = i.reshape(n, n, 2)[..., 0]
    e = np.minimum(d[..., 1] - d[..., 0], .20) * taille * .5; e = blur(e, n * arrondi_ / taille) - .3 * arrondi_ + spectral(n, seed + 4, 2.6, 6, 60) * joint * .22; return smooth(e, joint * .55, joint * 1.25), e, i, np.random.default_rng(seed + 5).random((nb, 4)).astype(np.float32)


@mat(2.0, "pierre (mur de l'étable, pierres sous l'enduit)", 2048)
def moellons():
    """Schist and limestone rubble bedded in earth, smoked and greasy where the animals rubbed."""
    n = 2048; st, e, i, r = pierres(n, 175, 3001, .009, (1, 1.75), .0042); a = norm01(spectral(n, 3002, 1.7, 6)); g_ = spectral(n, 3003, .9, 80); lit = spectral(n, 3004, 1.7, 8, 200, (.16, 1.0)); t = r[i]
    u, v = grid(n); inc = ((u * 9.7 + t[..., 1] * 7) % 1 - .5) * 0; dome = 1 - np.exp(-np.clip(e, 0, None) / .018); facet = norm01(spectral(n, 3005, 2.2, 6, 60)); h = st * (.010 + .022 * t[..., 0]) * dome + st * (facet - .5) * .010 + st * (lit * .0002 + norm01(spectral(n, 3009, 1.9, 30, 300)) * .0016) + g_ * .0003 + inc
    pal = np.stack([rgb(128, 116, 98), rgb(104, 98, 88), rgb(142, 124, 96), rgb(96, 82, 68), rgb(118, 110, 100)]); c = pal[(t[..., 2] * 4.999).astype(int)] * (.78 + .34 * a + g_ * .05 + lit * .03)[..., None]; c = mix(c, rgb(150, 142, 122), smooth(norm01(spectral(n, 3006, 1.5, 12)), .72, .86) * .4)
    te = mix(rgb(118, 92, 62), rgb(86, 66, 45), a) * (1 + g_ * .07)[..., None]; mo = 1 - st; c = mix(c, te, mo); bave = smooth(norm01(spectral(n, 3007, 2.9, 3, 60)) - np.clip(e, 0, .06) * 11, .50, .60); c = mix(c, te * 1.08, bave * .85); h = h * (1 - bave * .55) + bave * .010
    sui = smooth(norm01(spectral(n, 3008, 2.3, 1)), .45, 1); c = mix(c, rgb(30, 25, 21), sui * .50 + mo * (1 - bave) * .18); releve("moellons", h); save("moellons", c, h, .90 - sui * .22 + mo * .06, size=2.0, ao_k=.8)


@mat(1.6, "pierre (sol de l'étable et du sous-sol)", 2048)
def pave_etable():
    """Rounded cobbles worn by hooves, packed dung and earth between them, damp."""
    n = 2048; st, e, i, r = pierres(n, 210, 3021, .009, (1, 1), .0045, 1.6, .014); a = norm01(spectral(n, 3022, 1.7, 5)); g_ = spectral(n, 3023, .9, 80); t = r[i]; dome = 1 - np.exp(-np.clip(e, 0, None) / .020); h = st * dome * (.018 + .010 * t[..., 0]) + g_ * .0002 + st * spectral(n, 3024, 2.0, 8, 90) * .0012
    pal = np.stack([rgb(112, 104, 92), rgb(92, 86, 78), rgb(122, 106, 84), rgb(80, 72, 62)]); c = pal[(t[..., 2] * 3.999).astype(int)] * (.75 + .35 * a + g_ * .04)[..., None]; bo = np.maximum(1 - st, smooth(norm01(spectral(n, 3025, 2.8, 2, 60)) + (1 - dome) * .55, .80, .92)); te = mix(rgb(66, 50, 34), rgb(44, 33, 23), a) * (1 + g_ * .08)[..., None]; c = mix(c, te, bo); h = h * (1 - bo * .5) + bo * (.006 + .003 * a)
    pa = brins(n, 3026, 900, .030, .0016, 1.6) * (.35 + .65 * bo); c = mix(c, rgb(140, 112, 64), pa * .8); eau = smooth(norm01(spectral(n, 3028, 2.4, 2)), .60, .75) * bo; c = c * (1 - .35 * eau)[..., None]
    releve("pave_etable", h); save("pave_etable", c, h + pa * .0009, .62 + bo * .28 - eau * .50 - (1 - bo) * dome * .10, size=1.6, ao_k=.8)


@mat(2.0, "terre_battue (sol de l'axxam)", 2048)
def axxam_sol():
    """Beaten earth mixed with straw and dung, polished by hand with a pebble: burnished clouds, cracks, embedded gravel, ash trodden in."""
    n = 2048; a = norm01(spectral(n, 3041, 2.4, 1)); b = norm01(spectral(n, 3042, 1.7, 6)); g_ = spectral(n, 3043, .9, 90); c = mix(rgb(112, 82, 54), rgb(80, 58, 39), a) * (.88 + .22 * b + g_ * .04)[..., None]; pol = smooth(norm01(spectral(n, 3044, 2.0, 3)), .45, .80); c = mix(c, rgb(62, 46, 33), pol * .35)
    d, i = voronoi(n, 1500, 3045, 2, wobble=.003); r = np.random.default_rng(9).random((1500, 2)).astype(np.float32)[i]; ca = (r[..., 0] > .80) * (1 - smooth(d[..., 0] * 2.0, .0045, .0085 + .008 * r[..., 1])); c = mix(c, mix(rgb(136, 122, 100), rgb(92, 84, 74), r[..., 1]), ca * .9)
    pa = brins(n, 3046, 2600, .028, .0014, 2.0); c = mix(c, rgb(158, 126, 74), pa * .75); crq = cracks(n, 130, 3050, .0010, .010, .55); fin = cracks(n, 1100, 3051, .0008, .005, .35); c = mix(c, rgb(38, 28, 20), np.clip(crq + fin * .5, 0, 1) * .9)
    ce = smooth(norm01(spectral(n, 3052, 1.9, 2)), .68, .95); c = mix(c, rgb(116, 106, 92), ce * .32); h = blur(b, 9) * .0060 + blur(b, 3) * .0008 + g_ * .000060 * (1 - pol * .7) + blur(ca, 1.5) * .0022 + pa * .0005 - crq * .0030 - fin * .0010; save("axxam_sol", c, h, .86 - pol * .30 - ca * .1 + ce * .08, size=2.0, ao_k=.8)


def epis(n, seed, nb, taille, tons, lon=.0082, large=.0032, haut=.0036):
    """Barley poured in a heap, seen from above: every grain a spindle with its crease, its ribs and its broken awn, the highest laid last. tons: [(colour, share)]. Returns colour, height in metres, grain id, random per grain."""
    r = np.random.default_rng(seed); Z = np.full((n, n), -1., np.float32); C = np.zeros((n, n, 3), np.float32); I = np.zeros((n, n), np.int32); k = n / taille; pal = np.array([q[0] for q in tons], np.float32); p = np.array([q[1] for q in tons], float); T = pal[r.choice(len(tons), nb, p=p / p.sum())]; al = r.random((nb, 6)).astype(np.float32); al = al[np.argsort(al[:, 5])]
    for g in range(nb):
        l, w = lon * k / 2 * (.84 + .32 * al[g, 0]), large * k / 2 * (.84 + .30 * al[g, 1]); a = al[g, 2] * 6.2832; x, y = r.random(2) * n; m = int(l * 1.25) + 2; ox, oy = int(x), int(y); Y, X = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32); X -= x - ox; Y -= y - oy; s, t = (X * math.cos(a) + Y * math.sin(a)) / l, (Y * math.cos(a) - X * math.sin(a)) / w
        t = t + .16 * (al[g, 3] - .5) * (1 - s * s); lw = np.clip(1 - np.abs(s) ** 2.3, 0, 1) ** .72 * (1 - .16 * s); lw = np.where((s > .82) & (s < 1.16), np.maximum(lw, .075 * (1.16 - s) / .34 + .03), lw); e = t / np.maximum(lw, 1e-3); dd = np.abs(e) < 1
        if not dd.any():
            continue
        dome = np.sqrt(np.clip(1 - e * e, 0, 1)); cr = np.exp(-(t / .10) ** 2) * (np.abs(s) < .80) * (al[g, 4] > .42); z = al[g, 5] * haut + s * (r.random() - .5) * .0016 + large * .42 * dome * lw - cr * .00040 + .00005 * np.cos(e * 15); cote = .5 + .5 * np.cos(e * 15 + al[g, 0] * 6)
        ix, iy = (np.arange(-m, m + 1) + ox) % n, (np.arange(-m, m + 1) + oy) % n; G = np.ix_(iy, ix); w_ = dd; f = (.70 + .30 * dome) * (1 - .34 * cr) * (.94 + .10 * cote) * (1 - .30 * smooth(np.abs(s), .72, 1.0)) * (.86 + .28 * al[g, 1]); c = T[g] * f[..., None]
        q = Z[G]; q[w_] = z[w_]; Z[G] = q; q = C[G]; q[w_] = c[w_]; C[G] = q; q = I[G]; q[w_] = g + 1; I[G] = q
    Z = np.maximum(Z, 0); pr = smooth(Z, .0002, .0036); return C * (.36 + .64 * pr)[..., None], Z, I, al


def brins(n, seed, nb, lon, large, taille):
    """Chopped straw scattered flat: nb pieces, about lon metres long and large wide. 0..1."""
    from PIL import Image, ImageDraw
    r = np.random.default_rng(seed); k = 2 * n / taille; im = Image.new("L", (2 * n, 2 * n)); d = ImageDraw.Draw(im)
    for x, y, a, l, w, t in zip(r.random(nb) * 2 * n, r.random(nb) * 2 * n, r.random(nb) * 6.28, r.gamma(4, .25, nb) * lon * k, r.uniform(.6, 1.4, nb) * large * k, r.uniform(120, 255, nb)):
        c, s_ = math.cos(a) * l / 2, math.sin(a) * l / 2; b = r.uniform(-.15, .15) * l
        for ox in (-2 * n, 0, 2 * n):
            for oy in (-2 * n, 0, 2 * n):
                if -l < x + ox < 2 * n + l and -l < y + oy < 2 * n + l:
                    d.line([(x + ox - c, y + oy - s_), (x + ox - s_ * b / l, y + oy + c * b / l), (x + ox + c, y + oy + s_)], fill=int(t), width=max(1, round(w)), joint="curve")
    return np.asarray(im.resize((n, n), Image.BOX), np.float32) / 255


def frise_kabyle(n, x, z, seed):
    """Wall painting, original motifs: x and z in metres, period 2 m. Returns red, black."""
    ro, no = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); w1, w2 = spectral(n, seed, 2.2, 5, 70) * .0032, spectral(n, seed + 1, 2.2, 5, 70) * .0032; x = x + w1; z = z + w2; L = lambda d, w: 1 - smooth(np.abs(d), w * .5, w * .5 + .0016); m = lambda a, b: ((z >= a) & (z < b)).astype(np.float32); y = 1.04
    for h, genre, p in ((.018, "r", 0), (.055, "dents", .0625), (.014, "r", 0), (.150, "croix", .125), (.014, "r", 0), (.040, "damier", .05), (.014, "n", 0), (.215, "losanges", .25), (.014, "n", 0), (.040, "damier", .05), (.014, "r", 0), (.095, "zig", .125), (.018, "r", 0), (.050, "peigne", .025)):
        t = (z - y) / h; k = m(y, y + h)
        if genre == "r": ro = np.maximum(ro, k)
        elif genre == "n": no = np.maximum(no, k)
        else:
            q = (x / p) % 1; tri = np.abs(q * 2 - 1); s = 1 / math.hypot(2 / p, 1 / h)
            if genre == "dents": no = np.maximum(no, k * (t < tri * .92))
            elif genre == "croix": no = np.maximum(no, k * np.maximum(L((t - tri) * s, .009), L((1 - t - tri) * s, .009))); ro = np.maximum(ro, k * (np.abs(q - .5) * 2 + np.abs(t - .5) * 2 < .30)); ro = np.maximum(ro, k * (tri + np.abs(t - .5) * 0 > 2) )
            elif genre == "damier": no = np.maximum(no, k * ((np.floor(x / (p / 2)) + np.floor(t * 2)) % 2 == 0))
            elif genre == "losanges":
                d = np.abs(q - .5) * 2 + np.abs(t - .5) * 2; ro = np.maximum(ro, k * np.maximum(L((d - .90) * s, .013), (d < .58).astype(np.float32) * (d > .34))); no = np.maximum(no, k * np.maximum(L((d - .72) * s, .006), (d < .15).astype(np.float32))); e = np.abs(((q + .5) % 1) - .5) * 2 + np.abs(t - .5) * 2; no = np.maximum(no, k * L((e - .22) * s, .006)); ro = np.maximum(ro, k * (e < .10))
                for a in (.28, .72): no = np.maximum(no, k * (np.hypot((((q + .5) % 1) - .5) * p, (t - a) * h) < .0065))
            elif genre == "zig":
                for o_ in (-.24, 0, .24): (ro if o_ == 0 else no)[...] = np.maximum(ro if o_ == 0 else no, k * L((t - .22 - .56 * tri - o_) * s, .012 if o_ == 0 else .006))
            elif genre == "peigne": no = np.maximum(no, k * np.maximum(t < .18, (np.abs(q - .5) < .17) & (t < .55 + .35 * ((x / p) % 5 // 1 == 2))))
        y += h
    return blur(ro.astype(np.float32), .8), blur(no.astype(np.float32), .8)


def chaux(n, seed, z=None):
    """Limewash over clay and chopped straw. z (metres above the floor) adds the grease line, the smoke and the splashes."""
    a = norm01(spectral(n, seed, 2.5, 1)); main = spectral(n, seed + 1, 3.4, 5, 40, (1, .7)); br = spectral(n, seed + 2, 1.3, 50, 700, (.10, 1)); por = spectral(n, seed + 3, .9, 90); c = mix(rgb(176, 160, 128), rgb(146, 126, 92), a) * (1 + br * .02 + por * .02)[..., None]
    pa = brins(n, seed + 4, 5200, .026, .0014, 2.0); nu, rim = ecailles(n, seed + 7, .17 if z is None else .15 + .30 * smooth(.45 - z, 0, .5) + .05 * smooth(z, 1.2, 2)); te = mix(rgb(126, 94, 62), rgb(92, 68, 45), a) * (1 + por * .07)[..., None]; te = mix(te, rgb(160, 130, 80), pa * .8)
    return a, main, br, por, c, pa, nu, rim, te


@mat(2.0, "chaux et frise (murs de l'axxam, de z = -0,16 à 1,84 m)", 2048)
def axxam_mur():
    """Limewashed earth wall with its painted band, greasy at shoulder height, coming off near the ground. V = (z + 0,16) / 2 m."""
    n = 2048; u, v = grid(n); zf = (1 - v) * 2.0; a, main, br, por, c, pa, nu, rim, te = chaux(n, 3061, zf); ro, no = frise_kabyle(n, u * 2.0, zf - .16, 3081); us = norm01(spectral(n, 3082, 1.6, 5)); st = norm01(spectral(n, 3083, 1.3, 20, None, (.12, 1))); ef = (1 - .85 * smooth(us, .60, .84)) * (.55 + .45 * st)
    c = mix(c, rgb(118, 46, 28), ro * ef); c = mix(c, rgb(34, 28, 24), no * ef); gr = norm01(spectral(n, 3084, 2.0, 2)); ga = np.exp(-((zf - .95) / .38) ** 2) * smooth(gr, .35, .9); c = mix(c, rgb(74, 56, 38), ga * .5); c = mix(c, te, nu)
    bas = smooth(.30 - zf + (gr - .5) * .25, 0, .30); c = mix(c, rgb(78, 58, 40), bas * .65); sui = smooth(norm01(spectral(n, 3085, 2.2, 1)) * .6 + zf * .22, .55, 1.0); c = mix(c, rgb(40, 33, 27), sui * .42); c = mix(c, rgb(50, 38, 27), np.clip(blur(nu, 5) * (1 - nu), 0, 1) * .5)
    crq = cracks(n, 26, 3086, .0008, .02, .55); fin = cracks(n, 700, 3087, .0006, .005, .3) * (1 - nu); c = mix(c, rgb(36, 28, 21), np.clip(crq + fin * .5, 0, 1) * .9); h = main * .0026 + br * .000028 * (1 - nu) + por * .000035 * (1 + nu * 4) + pa * nu * .0005 - nu * .0016 + rim * .0012 - crq * .0030 - fin * .0003; save("axxam_mur", c, h, .88 - ga * .28 - sui * .10 + nu * .06, size=2.0, ao_k=.8)


@mat(2.0, "chaux (murs de l'axxam, au-dessus de 1,84 m)", 2048)
def axxam_haut():
    """The same limewash under the roof: brown and black with a century of smoke, drips of tar."""
    n = 2048; a, main, br, por, c, pa, nu, rim, te = chaux(n, 3101); f = norm01(spectral(n, 3111, 2.3, 1)); c = mix(c, rgb(78, 58, 38), .35 + .35 * f); go = coulures(n, 3112, 84, 2.6, .26, .45); c = mix(c, rgb(26, 20, 16), go * .78); c = mix(c, te * .75, nu); su = smooth(norm01(spectral(n, 3113, 1.7, 3)), .40, .90); c = mix(c, rgb(24, 20, 17), su * .60); crq = cracks(n, 22, 3114, .0009, .02, .5); c = mix(c, rgb(20, 16, 13), crq * .9)
    h = main * .0026 + por * .000035 * (1 + nu * 4) - nu * .0016 + rim * .0012 - crq * .0030 + smooth(go, .35, .9) * .0006; save("axxam_haut", c, h, .84 - go * .42 + nu * .08, size=2.0, ao_k=.8)


@mat(.8, "roseaux (sous-face du toit)")
def roseaux_fumes():
    """Split reeds side by side along U, nodes, ties of esparto, thick soot."""
    n = N; u, v = grid(n); nb = 42; y = (v + spectral(n, 3121, 2.4, 2, 14, (1, .3)) * .0009) * nb; k = np.floor(y).astype(int) % nb; t = np.random.default_rng(12).random((nb, 6)).astype(np.float32)[k]; f = y % 1; rond_ = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)); fi = spectral(n, 3122, 1.1, 60, None, (1, .02)); x = (u + t[..., 0]) % 1; no = np.exp(-((np.abs((x * 3) % 1 - .5) - 0) / .012) ** 2)
    c = mix(rgb(142, 108, 62), rgb(98, 70, 40), t[..., 1]) * (.8 + .22 * rond_ + fi * .05)[..., None]; c = mix(c, rgb(60, 40, 24), no * .7); sui = smooth(norm01(spectral(n, 3123, 2.4, 1)), .15, .95); c = mix(c, rgb(30, 22, 17), .18 + sui * .52 + .16 * t[..., 3]); jo = 1 - smooth(rond_, .25, .62); c = c * (1 - .88 * jo)[..., None]
    li = np.exp(-(((u * 2) % 1 - .5) / .011) ** 2); li = smooth(li + spectral(n, 3124, 1.0, 40) * .1, .35, .6) * (.4 + .6 * ((np.sin(y * np.pi)) ** 2)); c = mix(c, rgb(84, 66, 40) * .7, li); h = rond_ * .0075 * (.8 + .4 * t[..., 2]) + no * .0010 + fi * .00012 + li * .0030; save("roseaux_fumes", c, h, .72 - sui * .22 + jo * .2, size=.8, ao_k=.9)


@mat(1.0, "bois_vieux (poutres, poteaux, soupente, métier)")
def bois_fume():
    """Ash trunks dressed with an adze a hundred years ago: deep checks along the grain, tool facets, tar and soot, hand-polished ridges."""
    n = N; ring, pore, soie, e = veines(n, 3141, 11, 1.0, .16); ha = norm01(spectral(n, 3142, 2.3, 5, 40, (1, .55))); fe = np.clip(1 - np.abs(spectral(n, 3143, 1.9, 7, 160, (1, .030))) / .11, 0, 1) * smooth(norm01(spectral(n, 3144, 2.0, 2, None, (1, .2))), .40, .56); fe = blur(fe, .7); c = mix(rgb(112, 80, 50), rgb(70, 48, 30), np.clip(ring * .55 + (e - .5) * .6, 0, 1)) * (.82 + .3 * ha)[..., None]
    sui = norm01(spectral(n, 3145, 2.6, 1, None, (1, .20)) * .7 + spectral(n, 3148, 1.5, 14, None, (1, .04)) * .3); c = mix(c, rgb(32, 24, 19), smooth(sui, .20, .95) * .66); c = mix(c, rgb(18, 13, 10), np.clip(fe * .9 + pore * .4, 0, 1)); lu = smooth(ha, .62, .95) * smooth(norm01(spectral(n, 3146, 2.2, 1)), .4, .8); c = mix(c, rgb(136, 98, 60), lu * .35)
    d, _ = voronoi(n, 90, 3147, 1); t = (1 - smooth(d[..., 0], .0012, .0022)) * .9; c = mix(c, rgb(14, 10, 8), t); h = ha * .0042 + ring * .00020 - fe * .0045 - pore * .00025 - t * .0015; save("bois_fume", c, h, .66 + fe * .2 - lu * .24 - smooth(sui, .5, 1) * .12, size=1.0, ao_k=.8)


@mat(.7, "bois_vieux (coffre, trappe, plats)")
def cedre():
    """Old cedar, waxed by hands, dark in the hollows."""
    bois("cedre", rgb(128, 78, 44), rgb(74, 42, 24), 3161, 16, 1.0, .45, .42, 240, .30, .7)


@mat(.8, "argile (jarres à grain, foyer, banquette)")
def argile_ikufan():
    """Raw clay, chopped straw and dung smoothed by hand: finger strokes, drying cracks, straw prints, rubbed pale edges."""
    n = N; a = norm01(spectral(n, 3181, 2.3, 1)); doigt = spectral(n, 3182, 3.0, 8, 46, (1, .45)); g_ = spectral(n, 3183, .9, 70); c = mix(rgb(150, 121, 88), rgb(114, 88, 62), a) * (1 + doigt * .025 + g_ * .04)[..., None]; pa = brins(n, 3184, 900, .022, .0014, .8); emp = smooth(norm01(spectral(n, 3187, 1.5, 12)), .3, .8)
    c = mix(c, mix(rgb(176, 144, 90), rgb(84, 60, 40), emp), pa * .75); crq = cracks(n, 46, 3188, .0022, .02, .60); fin = cracks(n, 520, 3189, .0014, .008, .45); c = mix(c, rgb(52, 37, 25), np.clip(crq + fin * .6, 0, 1) * .9); sal = smooth(norm01(spectral(n, 3190, 2.0, 2)), .50, .95); c = mix(c, rgb(62, 46, 33), sal * .5); us = smooth(norm01(spectral(n, 3191, 1.8, 4)), .72, .90); c = mix(c, rgb(180, 150, 112), us * .30)
    save("argile_ikufan", c, doigt * .0006 + g_ * .00005 + norm01(spectral(n, 3192, 2.4, 24, 160)) * .0006 + a * .0012 + pa * (.0008 - emp * .0016) - crq * .0030 - fin * .0010, .90 - sal * .16, size=.8, ao_k=.9)


@mat(2.24, "nouvelle matière : jarres à grain, décor en relief blanchi au kaolin et peint", 2048, pose=True)
def ikufan_releves():
    """The four tall jars: clay strips and pellets on a ground of white kaolin, red ochre and smoke black on the strips, rubbed to the clay where hands and shoulders pass; bare clay above and below."""
    import akufi
    n = 2048; T = akufi.TOUR; H, (rou, noi, pas_, cor) = akufi.tracer(n); u, v = grid(n); y = (1 - (np.arange(n) + .5) / n)[:, None] * T % akufi.HAUT + 0 * u; a = norm01(spectral(n, 6401, 2.3, 2)); doigt = spectral(n, 6402, 2.6, 6, 70, (.30, 1)); g_ = spectral(n, 6403, .9, 150); fin_ = norm01(spectral(n, 6404, 1.5, 20)); gros = norm01(spectral(n, 6405, 2.0, 4))
    c = mix(rgb(166, 136, 100), rgb(126, 99, 70), a) * (1 + doigt * .035 + g_ * .045 + (fin_ - .5) * .16)[..., None]; pa = brins(n, 6406, 5200, .020, .0013, T); emp = smooth(fin_, .3, .8); c = mix(c, mix(rgb(186, 152, 94), rgb(88, 62, 41), emp), pa * .70); crq = cracks(n, 300, 6407, .0011, .010, .50); fin = cracks(n, 3600, 6408, .0006, .004, .45)
    bord = smooth(y + .006 * spectral(n, 6409, 1.6, 6, 80), akufi.BAS - .004, akufi.BAS + .010) * (1 - smooth(y + .006 * spectral(n, 6410, 1.6, 6, 80), akufi.SOMMET - .010, akufi.SOMMET + .004)); r = blur(H, 5.0); creux = np.clip((r - H) / .0035, 0, 1)                                       # kaolin stays in the corners along the strips
    use = smooth(gros * .55 + fin_ * .45 - creux * .35 + .10 * np.clip(np.abs(y - .60) / .3, 0, 1) - .10, .46, .60); badi = norm01(spectral(n, 6411, 1.7, 30, 500, (1, .06))); blanc = bord * (1 - use) * (.72 + .28 * badi) * (1 - pa * .5); c = mix(c, rgb(214, 202, 178) * (.93 + .10 * a[..., None]), np.clip(blanc, 0, 1) * .93)
    crete = np.clip(H / .0125, 0, 1); frot = smooth(fin_ * .5 + gros * .3 + crete * .38, .66, .86)                                                             # tops of the strips rubbed bare
    c = mix(c, mix(rgb(142, 58, 34), rgb(112, 42, 26), fin_), rou * (1 - frot * .75) * .94); c = mix(c, mix(rgb(52, 38, 30), rgb(34, 26, 22), fin_), noi * (1 - frot * .70) * .92); c = mix(c, mix(rgb(222, 208, 180), rgb(182, 148, 108), smooth(fin_, .5, .7)), pas_ * .85); c = mix(c, mix(rgb(142, 58, 34), rgb(156, 116, 78), frot), cor * .80)
    c = mix(c, rgb(54, 38, 26), np.clip(crq + fin * .55, 0, 1) * .88); c = mix(c, rgb(70, 50, 34), creux * .30); terre_ = smooth(.20 - y + .06 * (gros - .5) + .03 * (fin_ - .5), 0, .16); c = mix(c, rgb(84, 60, 41), terre_ * .55); fum = smooth(y - .93 + .10 * (gros - .5), 0, .22); c = mix(c, rgb(58, 44, 33), fum * .55); c = mix(c, rgb(66, 48, 34), smooth(norm01(spectral(n, 6412, 2.0, 3)), .62, .95) * .35)
    bas = blur(H, 4.0); releve("ikufan_releves", bas); h = H - .72 * bas + doigt * .0011 + g_ * .00006 + a * .0010 + (fin_ - .5) * .0009 + pa * (.0009 - emp * .0018) - crq * .0030 - fin * .0010 + blanc * .00025; save("ikufan_releves", c, h, .90 - .10 * blanc - .12 * frot * crete - .10 * fum, size=T, ao_k=.8)


COFFRE = (1.06, .400)                                        # carved front of the chest, in metres


def _bosse(x, w):
    return np.clip(1 - np.abs(x) / w, 0, 1)


def sculpture_coffre(x, z):
    """Depth in metres carved into the front of the chest: three compass roses in arched frames, bands of teeth and lozenges. x from the middle, z from the bottom."""
    from textures_objets import rosace
    H_ = COFFRE[1]; zc = H_ / 2; g = np.zeros(np.broadcast(x, z).shape, np.float32)
    for c, r_ in ((-.345, .112), (0, .122), (.345, .112)):
        u, w = x - c, z - zc; g = np.maximum(g, .0085 * rosace(u, w, r_)); q = np.maximum(np.abs(u) - .148, np.abs(w) - .152); g = np.maximum(g, .0050 * _bosse(q, .0040))
        for sx in (-1, 1):
            for sz in (-1, 1):
                g = np.maximum(g, .0055 * rosace(u - sx * .122, w - sz * .126, .021)); 
    for c in (-.1725, .1725):                                                 # upright bands between the panels
        u = x - c; t = np.abs(((z / .030) % 1) - .5) * 2; i = np.abs(z - zc) < .150; g = np.maximum(g, i * .0050 * np.clip(1 - np.abs(np.abs(u) - .012 * t) / .0036, 0, 1)); g = np.maximum(g, i * .0040 * _bosse(np.abs(u) - .0205, .0028))
    for zb in (.022, H_ - .022):
        t = np.abs(((x / .026) % 1) - .5) * 2; g = np.maximum(g, .0055 * np.clip(1 - (np.abs(z - zb) / .011 + t * .85), 0, 1)); g = np.maximum(g, .0045 * _bosse(np.abs(z - zb) - .0150, .0028))
    return g * (np.abs(x) < COFFRE[0] / 2 - .006)


@mat(1.0, "bois_vieux (face sculptée du coffre)", 2048, True)
def coffre_sculpte():
    """Cedar front of the chest: tool marks in the cuts, wax and soot in the hollows, red ochre left at the bottom of the roses."""
    n = 2048; u, v = grid(n); x, z = (u - .5) * COFFRE[0], (1 - v) * COFFRE[1]; g = sculpture_coffre(x, z); ring, pore, soie, e = veines(n, 3301, 9, .8, .08); ring, pore, soie, e = (np.rot90(q) for q in (ring, pore, soie, e)); c = mix(rgb(126, 77, 43), rgb(78, 45, 26), np.clip(ring * .5 + (e - .5) * .5, 0, 1)) * (.86 + .2 * soie)[..., None]; k = g / .0085
    us = smooth(norm01(spectral(n, 3302, 1.9, 2)), .40, .85) * (1 - smooth(k, .02, .2)); c = mix(c, rgb(156, 104, 64), us * .45); fond = smooth(k, .03, .15) * .55 + smooth(k, .3, .9) * .45; c = mix(c, rgb(38, 24, 16), fond * .55); oc = smooth(norm01(spectral(n, 3303, 1.6, 4)), .35, .6) * smooth(k, .45, .8); c = mix(c, rgb(110, 36, 22), oc * .55); c = mix(c, rgb(30, 20, 14), pore * .5)
    d, _ = voronoi(n, 160, 3304, 1); t = 1 - smooth(d[..., 0], .0010, .0018); c = mix(c, rgb(16, 11, 8), t); fe = np.rot90(np.clip(1 - np.abs(spectral(n, 3305, 1.9, 5, 120, (1, .02))) / .05, 0, 1) * smooth(norm01(spectral(n, 3306, 2.0, 2, None, (1, .2))), .62, .74)); c = mix(c, rgb(22, 14, 10), fe * .9); po = smooth(norm01(spectral(n, 3307, 1.6, 3)), .4, .95); c = mix(c, rgb(122, 108, 88), po * .22 * (.4 + fond))
    save("coffre_sculpte", c, -g * .35 - pore * .0001 + ring * .0001 - fe * .0014 - t * .0010 + np.rot90(spectral(n, 3308, 1.6, 30, 300, (1, .15))) * .00012 * fond, .46 + fond * .24 - us * .12 + po * .12, size=1.0, ao_k=.6)


@mat(.5, "cendre")
def cendre_fine():
    """Wood ash: soft drifts, crumbs of charcoal, unburnt splinters."""
    n = N; a = norm01(spectral(n, 3321, 2.4, 2)); g_ = spectral(n, 3322, .9, 60); d, i = voronoi(n, 2600, 3323, 1, wobble=.004); r = np.random.default_rng(2).random((2600, 2)).astype(np.float32)[i]; ch = (r[..., 0] > .86) * (1 - smooth(d[..., 0] * .5, .0016, .0034 + .0022 * r[..., 1])); c = mix(rgb(156, 150, 140), rgb(108, 102, 94), a) * (1 + g_ * .05)[..., None]; c = mix(c, rgb(26, 24, 23), ch * .92); f = smooth(norm01(spectral(n, 3324, 1.8, 4)), .6, .9); c = mix(c, rgb(196, 190, 180), f * .5)
    save("cendre_fine", c, a * .004 + g_ * .0004 + ch * .0016, .97 - ch * .15, size=.5, ao_k=.9)


@mat(.3, "charbon (bûches brûlées, marmite)")
def charbon_bois():
    """Charred wood: square cracks, silver sheen, ash on the ridges."""
    n = N; d, i = voronoi(n, 260, 3341, 2, (1.0, 1.7), .010); e = d[..., 1] - d[..., 0]; jo = 1 - smooth(e, .006, .022); r = np.random.default_rng(4).random(260).astype(np.float32)[i]; fi = spectral(n, 3342, 1.3, 30, None, (1, .06)); c = mix(rgb(30, 28, 27), rgb(48, 45, 43), r) * (1 + fi * .10)[..., None]; c = mix(c, rgb(9, 8, 8), jo * .9); ce = smooth(norm01(spectral(n, 3343, 1.7, 4)), .62, .90) * (1 - jo); c = mix(c, rgb(150, 143, 134), ce * .65)
    save("charbon_bois", c, (1 - jo) * .0022 + r * .0008 + fi * .00012, .52 + ce * .4 + jo * .3 - r * .12, size=.3, ao_k=1.0)


@mat(.12, "braise (lumière propre : multiplier l'albédo)")
def braise_vive():
    """Glowing embers under a skin of ash. The albedo is also the emission map."""
    n = N; d, i = voronoi(n, 90, 3361, 2, wobble=.02); e = d[..., 1] - d[..., 0]; a = norm01(spectral(n, 3362, 1.9, 3)); ch = np.clip(1 - smooth(e, .0, .075) * .75 - a * .45 + .20, 0, 1); c = mix(np.broadcast_to(rgb(26, 18, 16), (n, n, 3)), rgb(178, 34, 6), smooth(ch, .22, .60)); c = mix(c, rgb(255, 118, 22), smooth(ch, .52, .85)); c = mix(c, rgb(255, 214, 120), smooth(ch, .84, 1.0)); ce = smooth(a, .62, .85); c = mix(c, rgb(120, 104, 94), ce * .55 * (1 - smooth(ch, .4, .7)))
    save("braise_vive", c, smooth(e, 0, .06) * .0012 + a * .0008, .92 - ch * .1, size=.12, ao_k=.5)


@mat(.06, "fil (cordes d'alfa, liens)")
def corde_alfa():
    """Two-strand esparto rope, V along the rope."""
    n = N; u, v = grid(n); f = ((u * 2 + v * 4) % 1); t = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)); y = spectral(n, 3381, 1.1, 40, None, (.35, 1)); y = warp(y, v * 0 + spectral(n, 3382, 2.2, 3) * 6, v * 0); a = norm01(spectral(n, 3383, 1.8, 3)); c = mix(rgb(144, 122, 84), rgb(94, 76, 50), a) * (.45 + .6 * t + y * .08)[..., None]
    save("corde_alfa", c, t * .0022 + y * .00020, .88, size=.06, ao_k=1.0)


@mat(.5, "peau_mouton (paille de l'étable)")
def paille_litiere():
    """Matted litter: broken straw in every direction, dark damp underneath."""
    n = N; b = [brins(n, 3401 + k, q, l, w, .5) for k, (q, l, w) in enumerate(((1500, .055, .0034), (1300, .065, .0036), (900, .075, .0040), (420, .080, .0042)))]; c = np.broadcast_to(rgb(58, 42, 25), (n, n, 3)).copy(); h = np.zeros((n, n), np.float32); a = norm01(spectral(n, 3405, 2.0, 2))
    for k, q in enumerate(b):
        c = mix(c, mix(rgb(136, 106, 58), rgb(170, 140, 88), q) * (.52 + .16 * k), smooth(q, .25, .5)); h = np.maximum(h, smooth(q, .2, .7) * .0012 * (k + 1))
    c = c * (.72 + .36 * a)[..., None]; c = mix(c, rgb(50, 36, 22), smooth(norm01(spectral(n, 3406, 2.2, 2)), .55, .95) * .5); save("paille_litiere", c, h, .80, size=.5, ao_k=1.0)


@mat(.4, "peau_mouton (toison)")
def toison_brute():
    """Raw fleece: locks curling every way, yellow grease, bits of straw."""
    n = N; fx, fy = spectral(n, 3421, 2.6, 3, 24) * 26, spectral(n, 3422, 2.6, 3, 24) * 26; y = warp(spectral(n, 3423, 1.2, 40, 330, (.18, 1)), fx, fy); y2 = warp(spectral(n, 3424, 1.2, 40, 330, (1, .18)), fy, fx); m = smooth(norm01(spectral(n, 3425, 2.4, 6, 40)), .42, .58); f = y * m + y2 * (1 - m); lo = norm01(spectral(n, 3426, 1.8, 8, 60)); a = norm01(spectral(n, 3427, 2.0, 2))
    c = mix(rgb(196, 178, 142), rgb(146, 122, 84), a) * (.66 + .42 * lo + f * .07)[..., None]; pa = brins(n, 3428, 60, .030, .0012, .4); c = mix(c, rgb(150, 120, 66), pa * .8); c = mix(c, rgb(84, 66, 44), smooth(a, .7, 1) * .4); save("toison_brute", c, lo * .0060 + f * .00045 + pa * .001, .95, size=.4, ao_k=.9)


PEAU = (.15, 13.30, .74, .50, 9)                              # centre, half size and number of layers of the sheepskin


def contour_peau(x, y):
    """0 at the middle of the sheepskin, 1 on its edge."""
    u, v = (np.asarray(x) - PEAU[0]) / .58, (np.asarray(y) - PEAU[1]) / .385; a = np.arctan2(v, u); return np.hypot(u, v) / (1 + .15 * np.sin(a * 2 + .5) + .10 * np.sin(a * 4) + .035 * np.sin(a * 9 + 1) + .02 * np.sin(a * 17))


@mat(1.48, "peau_mouton (laine, découpée par l'alpha, deux faces)", 2048, True)
def toison_poil():
    """Nine slices through the fleece, from the skin to the tips of the locks: 3 across, 3 up. Stacked sheets give the depth of real wool."""
    from scipy.spatial import cKDTree
    from champ import noise as br, cells
    mix = lambda a, b, k: np.asarray(a, np.float32) * (1 - np.asarray(k)[:, None]) + np.asarray(b, np.float32) * np.asarray(k)[:, None]
    n = 2048; m = n // 3; cx, cy, lx, ly, K = PEAU; A_ = np.zeros((n, n, 4), np.float32); Hh = np.zeros((n, n), np.float32); rg = np.random.default_rng(8); C = rg.uniform((cx - .8, cy - .56), (cx + .8, cy + .56), (4200, 2)); C = C[np.argsort(rg.random(len(C)))]; G = rg.uniform(.62, 1, len(C)); TO = rg.random(len(C))
    y, x = np.meshgrid((np.arange(m) + .5) / m * 2 * ly + cy - ly, (np.arange(m) + .5) / m * 2 * lx + cx - lx, indexing="ij"); q = contour_peau(x, y); fx, fy = (x - cx) * .7 + .10 * np.sign(x - cx) * np.abs(y - cy), (y - cy) * 1.5; l = np.hypot(fx, fy) + .05; fx, fy = fx / l, fy / l
    assis = np.exp(-((x - cx - .06) / .22) ** 2 - ((y - cy) / .16) ** 2)
    for k in range(K):
        t = k / (K - 1); P = np.stack([x - fx * t * .020, y - fy * t * .020, x * 0], -1).reshape(-1, 3).astype(np.float32); w = np.stack([br(P, 60, 3, 3), br(P, 60, 4, 3)], 1) * .0075; P2 = P[:, :2] + w; d, i = cKDTree(C).query(P2, k=2, workers=4); h = np.clip((d[:, 1] - d[:, 0]) / .0125, 0, 1) ** .7 * G[i[:, 0]]                           # height of the lock over each point
        tw = np.sin((P2 - C[i[:, 0]]) @ np.array([.8, .6]) * 520 + TO[i[:, 0]] * 40 + t * 3.2); f = br(P + np.c_[w * .5, w[:, 0] * 0].astype(np.float32), (420, 420, 1), 5, 2); g = br(P, 1500, 6, 1)
        r = q.ravel() + br(P, 34, 7, 3) * .035; dense = h * 1.10 + .16 * tw + .20 * f + .10 * g; a = dense + .50 * (1 - t) ** 2 - t * (.92 + .30 * assis.ravel()) - np.clip((r - .90) / .10, 0, 2) * (.25 + t * .9) + (.55 if k == 0 else .06); a = np.clip(a / .10 + .5, 0, 1) * (r < 1.03 - .02 * t)
        ton = TO[i[:, 0]]; c = mix(rgb(158, 134, 98), rgb(214, 196, 158), np.clip(.20 + .8 * t + .22 * tw + .20 * f, 0, 1)); c = mix(c, rgb(120, 96, 64), (ton > .80) * .45 + .30 * np.clip(br(P, 5, 8, 3) + .1, 0, 1)); c = c * (.40 + .60 * np.clip(t * 1.3 + .15 + .2 * h, 0, 1))[:, None]; c = mix(c, rgb(66, 52, 38), .55 * assis.ravel() * np.clip(.4 + br(P, 22, 9, 3), 0, 1))
        u, v = k % 3 * m, k // 3 * m; A_[v:v + m, u:u + m, :3] = c.reshape(m, m, 3); A_[v:v + m, u:u + m, 3] = a.reshape(m, m); Hh[v:v + m, u:u + m] = (h * .010 + tw * .0010 + f * .0012).reshape(m, m)
    A_ = A_[::-1]; Hh = Hh[::-1]; save("toison_poil", A_[..., :3], Hh, np.full((n, n), .88, np.float32), size=1.48 * 3, alpha=A_[..., 3])


TISSAGE = (2.02, .56)


@mat(.5, "paille (brins, découpés par l'alpha, deux faces)", 1024)
def paille_brins():
    """Loose straw only, holes between the stalks: sheets of it laid over the heap give it depth."""
    n = N; b = [brins(n, 3451 + k, q, l, w, .5) for k, (q, l, w) in enumerate(((260, .070, .0036), (240, .085, .0040), (170, .095, .0044)))]; c = np.broadcast_to(rgb(92, 68, 38), (n, n, 3)).copy(); h = np.zeros((n, n), np.float32); al = np.zeros((n, n), np.float32); a = norm01(spectral(n, 3455, 2.0, 2)); f = norm01(spectral(n, 3456, 1.0, 60))
    for k, q in enumerate(b):
        c = mix(c, mix(rgb(142, 110, 60), rgb(182, 152, 98), q) * (.74 + .13 * k), smooth(q, .25, .5)); h = np.maximum(h, smooth(q, .2, .7) * .0010 * (k + 1)); al = np.maximum(al, smooth(q, .22, .34))
    c = c * (.76 + .22 * a + .14 * f)[..., None]; save("paille_brins", c, h, .72, size=.5, ao_k=.6, alpha=al)


@mat(1.0, "tapis (tissage sur le métier)", 2048, True)
def tissage_axxam():
    """Cloth on the loom, drawn stitch by stitch: bands of lozenges, combs and teeth, the last band unfinished. Original pattern."""
    W, H_, n = 540, 210, 2048; j, i = np.mgrid[0:H_, 0:W]; x = i - (W - 1) / 2; ecru, rouge, noir, ocre = 0, 1, 2, 3; g = np.full((H_, W), noir); y = 0
    for h, genre, p in ((7, "uni", rouge), (2, "uni", ecru), (13, "dents", 18), (2, "uni", ecru), (5, "uni", rouge), (34, "losanges", 45), (5, "uni", rouge), (2, "uni", ecru), (11, "chevrons", 20), (2, "uni", ecru), (9, "uni", noir), (12, "damier", 6), (9, "uni", noir), (2, "uni", ecru), (26, "croix", 36), (2, "uni", ecru), (6, "uni", rouge), (13, "dents", 18), (3, "uni", ecru), (40, "losanges", 54), (5, "uni", rouge)):
        m = (j >= y) & (j < y + h); t = j - y; d = np.abs((x + 1000 * p) % p - p / 2) if genre != "uni" else 0; k = d / (p / 2) if genre != "uni" else 0
        if genre == "uni": g[m] = p
        elif genre == "dents": g[m] = rouge; g[m & (d * 2 * h / p > t)] = ecru; g[m & (d * 2 * h / p > t + 4)] = noir
        elif genre == "chevrons": q = (t + np.floor(d * 1.0)) % 11; g[m] = noir; g[m & (q < 3)] = ecru; g[m & (q >= 5) & (q < 8)] = rouge
        elif genre == "damier": g[m] = np.where(((i // 6) + (t // 3)) % 2 == 0, ecru, rouge)[m]
        else:
            r_ = k + np.abs(t - (h - 1) / 2) / (h / 2)
            if genre == "losanges":
                g[m] = noir; g[m & (r_ < .98)] = ecru; g[m & (r_ < .88)] = rouge; g[m & (r_ < .62)] = ecru; g[m & (r_ < .54)] = noir; g[m & (r_ < .30)] = ocre; g[m & (r_ < .14)] = noir; e = (1 - k) + np.abs(t - (h - 1) / 2) / (h / 2); g[m & (e < .40)] = rouge; g[m & (e < .22)] = ecru
            else: g[m] = rouge; g[m & (np.abs(k - t / h) < .13)] = ecru; g[m & (np.abs(1 - k - t / h) < .13)] = ecru; g[m & (r_ < .34)] = noir; g[m & (r_ < .16)] = ocre
        y += h
    if y < H_: g[y:] = noir
    u, v = grid(n); w = spectral(n, 3441, 2.0, 3, 40); X, Y = u * W + w * .25, (1 - v) * H_ + spectral(n, 3442, 2.0, 3, 40, (1, .3)) * .35; a, b = np.clip(np.floor(X).astype(int), 0, W - 1), np.clip(np.floor(Y).astype(int), 0, H_ - 1); id_ = g[b, a]; r = np.random.default_rng(6); lot = r.random((H_, 1)).repeat(W, 1).astype(np.float32); lot = lot[b, a]; pt = r.random((H_, W)).astype(np.float32)[b, a]
    pal = np.stack([rgb(182, 162, 124), rgb(108, 32, 24), rgb(34, 27, 25), rgb(168, 112, 44)]); c = pal[id_] * (.80 + .22 * lot + .16 * pt)[..., None]; fx, fy = X % 1, Y % 1; co = np.sqrt(np.clip(1 - (fy * 2 - 1) ** 2, 0, 1)) * (.45 + .55 * np.sqrt(np.clip(1 - (((fx + (b % 2) * .5) % 1) * 2 - 1) ** 2, 0, 1))); fib = spectral(n, 3443, 1.0, 120); c = c * (.50 + .55 * co + fib * .05)[..., None]
    po = smooth(norm01(spectral(n, 3444, 1.9, 2)), .45, .95); c = mix(c, rgb(104, 90, 70), po * .28); save("tissage_axxam", c, co * .0011 + fib * .00006, .92, size=1.0, ao_k=.7)


def laine_(nom, a_, b_, seed):
    n = N; u, v = grid(n); f = (u * 3 + v * 5) % 1; t = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)); y = warp(spectral(n, seed, 1.1, 40, None, (.4, 1)), v * 0 + spectral(n, seed + 1, 2.2, 3) * 7, v * 0); a = norm01(spectral(n, seed + 2, 1.8, 3)); save(nom, mix(a_, b_, a) * (.52 + .5 * t + y * .07)[..., None], t * .0014 + y * .00018, .95, size=.05, ao_k=.8)


@mat(.05, "fil, laine (chaîne, écheveaux écrus)")
def laine_filee():
    """Hand-spun wool, natural."""
    laine_("laine_filee", rgb(190, 172, 136), rgb(142, 122, 88), 3461)


@mat(.05, "laine (écheveaux rouges)")
def laine_rouge():
    """Hand-spun wool, madder red, uneven dye."""
    laine_("laine_rouge", rgb(122, 36, 26), rgb(72, 22, 18), 3471)


@mat(.10, "ail")
def ail_tresse():
    """Garlic skin: papery, ribbed, violet streaks, dust. V from root to stem."""
    n = N; u, v = grid(n); c_ = spectral(n, 3482, 2.2, 5, 60, (1, .05)); a = norm01(spectral(n, 3483, 2.0, 2)); vi = smooth(norm01(spectral(n, 3484, 2.0, 4, 60, (1, .05))), .52, .88); c = mix(rgb(166, 148, 118), rgb(124, 104, 78), a) * (1 + c_ * .05)[..., None]; c = mix(c, rgb(104, 62, 72), vi * .45); de = smooth(norm01(spectral(n, 3485, 1.4, 8)), .70, .82); c = mix(c, rgb(118, 94, 64), de * .6); save("ail_tresse", c, c_ * .00018 + de * .0002, .58 + de * .25, size=.10, ao_k=.6)


@mat(.10, "piment")
def piment_sec():
    """Dried pepper: dark, leathery, wrinkled lengthwise, still glossy."""
    n = N; r_ = spectral(n, 3491, 1.7, 5, 120, (1, .14)); a = norm01(spectral(n, 3492, 2.0, 2)); c = mix(rgb(104, 20, 14), rgb(48, 11, 9), a) * (1 + r_ * .12)[..., None]; t = smooth(norm01(spectral(n, 3493, 1.5, 10)), .75, .9); c = mix(c, rgb(120, 78, 44), t * .35); save("piment_sec", c, r_ * .0006, .34 + a * .16 + t * .2, size=.10, ao_k=.7)


@mat(1.0, "nouvelle matière : pierre taillée des marches de l'étable", 1024)
def pierre_marche():
    """Blue-grey limestone dressed with a point: slanting strokes, chipped edges, a polish where feet and hooves pass, dung and mud ground into the lows."""
    n = 1024; u, v = grid(n); a = champ_(n, 3551, 2.2, 2); b = champ_(n, 3552, 1.8, 9); g_ = spectral(n, 3553, .9, 90); w = spectral(n, 3554, 2.4, 3, 40) * .010; q = ((u * .82 + v * .57) + w) * 46; ligne = np.floor(q); f = q % 1; r = np.random.default_rng(3555).random(257).astype(np.float32); long_ = ((v * .82 - u * .57) * 9 + r[ligne.astype(int) % 257] * 7); coup = np.random.default_rng(3556).random((257, 64)).astype(np.float32)[ligne.astype(int) % 257, np.floor(long_).astype(int) % 64]; fl = long_ % 1
    trait = np.exp(-((f - .5) / .20) ** 2) * smooth(fl, .02, .12) * (1 - smooth(fl, .70, .96)) * (coup > .30) * (.45 + .55 * coup); ecl = smooth(champ_(n, 3557, 2.3, 5, 40), .60, .74); us = smooth(a * .6 + b * .4, .50, .68); veine = np.clip(1 - np.abs(spectral(n, 3558, 2.4, 1, 14)) / .035, 0, 1) * smooth(champ_(n, 3559, 2.2, 2), .55, .7)
    c = mix(rgb(132, 128, 118), rgb(98, 97, 94), a) * (1 + g_ * .05 + (b - .5) * .16)[..., None]; c = mix(c, rgb(150, 128, 98), smooth(champ_(n, 3560, 2.0, 3), .60, .85) * .45); c = mix(c, rgb(186, 178, 162), veine * .55); c = mix(c, rgb(162, 155, 140), trait * (1 - us) * .35); boue = smooth(champ_(n, 3561, 1.9, 4) * .7 + (1 - us) * .12 + trait * .10 + ecl * .12, .56, .78); c = mix(c, rgb(70, 52, 36), boue * .72)
    h = -trait * .0008 * (1 - .75 * us) - ecl * .0012 + (b - .5) * .0014 + g_ * .00005 + a * .0022; save("pierre_marche", c, h, .80 - .30 * us * (1 - boue) + boue * .10, size=1.0, ao_k=.8)


@mat(.6, "pierre (meule, trépied du foyer)")
def pierre_meule():
    """Hard sandstone pecked with a point, polished where it ground, flour in the pits."""
    n = N; d, i = voronoi(n, 5200, 3501, 2, wobble=.004); pi = 1 - smooth(d[..., 0], .0018, .0062); r = np.random.default_rng(7).random(5200).astype(np.float32)[i]; pi = pi * (r > .45); a = norm01(spectral(n, 3502, 1.9, 3)); g_ = spectral(n, 3503, .8, 90); c = mix(rgb(128, 120, 108), rgb(92, 86, 78), a) * (1 + g_ * .08)[..., None]; c = mix(c, rgb(166, 154, 130), pi * .45); c = mix(c, rgb(54, 46, 38), smooth(norm01(spectral(n, 3504, 2.0, 2)), .6, .95) * .5); save("pierre_meule", c, a * .0022 - pi * .0016 + g_ * .0002, .84 - (1 - pi) * .10, size=.6, ao_k=.8)


@mat(.6, "poterie (grandes jarres à eau)", N, True)
def poterie_jarre():
    """Second decoration for the big water jars: tall ladders and nets under the shoulder."""
    peindre_poterie("poterie_jarre", [("rouge", .024, 1), ("lignes", .020, 1), ("chevrons", .100, 11), ("rouge", .016, 1), ("quadrille", .120, 9), ("lignes", .022, 1), ("damier", .026, 16), ("losanges", .130, 7), ("lignes", .022, 1), ("rouge", .026, 1)], 1551, rgb(158, 100, 62), (.40, .95))


@mat(.5, "poterie (marmite, jarres simples)")
def terre_cuite():
    """Undecorated cooking ware: burnished red clay, fire clouds, soot baked on, greasy drips."""
    n = N; a = norm01(spectral(n, 3521, 2.2, 1)); b = spectral(n, 3522, 1.6, 12, 160, (.18, 1)); g_ = spectral(n, 3523, .8, 80); c = mix(rgb(134, 86, 58), rgb(98, 62, 44), a) * (1 + b * .05 + g_ * .03)[..., None]; su = smooth(norm01(spectral(n, 3524, 2.0, 2)), .42, .80); c = mix(c, rgb(28, 23, 20), su * .75); gr = np.clip(spectral(n, 3525, .5, 140) - 2.6, 0, 1); c = mix(c, rgb(196, 180, 150), gr * .35); ec = smooth(norm01(spectral(n, 3526, 1.5, 7)), .88, .92); c = mix(c, rgb(160, 104, 66), ec * .8)
    save("terre_cuite", c, blur(b, 1.2) * .00012 + g_ * .00002 - blur(ec, 1.2) * .0005, .56 + su * .22 + ec * .2, size=.5, ao_k=.6)


@mat(.10, "laine (sacs, liens de chiffon)")
def jute():
    """Coarse sacking: thick uneven yarn, open weave, dust."""
    n = N; u, v = grid(n); k = 44; wx, wy = spectral(n, 3541, 2.2, 4, 60) * .16, spectral(n, 3542, 2.2, 4, 60) * .16; X, Y = u * k + wx, v * k + wy; a, b = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X % 1, Y % 1; r = np.random.default_rng(8); gx, gy = r.uniform(.72, 1.05, k).astype(np.float32)[a % k], r.uniform(.72, 1.05, k).astype(np.float32)[b % k]
    tx, ty = np.sqrt(np.clip(1 - ((fx - .5) * 2 / gx) ** 2, 0, 1)), np.sqrt(np.clip(1 - ((fy - .5) * 2 / gy) ** 2, 0, 1)); pa = (a + b) % 2; hx = tx * (.55 + .45 * np.where(pa == 0, 1, -1) * np.sin(np.pi * fy)); hy = ty * (.55 + .45 * np.where(pa == 1, 1, -1) * np.sin(np.pi * fx)); h = np.maximum(hx, hy); f = spectral(n, 3543, 1.1, 60); s_ = norm01(spectral(n, 3544, 2.0, 2)); c = mix(rgb(150, 122, 82), rgb(104, 82, 54), s_) * (.30 + .75 * h + f * .06)[..., None]; save("jute", c, h * .0013 + f * .00006, .94, size=.10, ao_k=.9)


@mat(.05, "paille (grain répandu, silos)")
def grain_orge():
    """Heap of barley seen close: every grain with its crease, its ribs and its broken awn."""
    n = N; c, h, i, al = epis(n, 3551, 900, .05, ((rgb(196, 158, 100), .42), (rgb(176, 134, 78), .34), (rgb(208, 178, 124), .16), (rgb(142, 100, 56), .08))); c = np.where((i == 0)[..., None], rgb(52, 36, 20), c); g_ = spectral(n, 3561, 1.0, 60); c = c * (1 + g_ * .05)[..., None]; c = mix(c, rgb(188, 170, 136), smooth(champ_(n, 3562, 1.7, 4), .60, .92) * .22); save("grain_orge", c, h + g_ * .00003, .70, size=.05, ao_k=1.0)


@mat(.4, "sel (farine)")
def farine():
    """Coarse flour trodden into the dust."""
    n = N; a = norm01(spectral(n, 3561, 2.0, 3)); g_ = spectral(n, 3562, .9, 70); so = brins(n, 3563, 260, .006, .0016, .4); c = mix(rgb(196, 184, 160), rgb(150, 134, 108), a) * (1 + g_ * .04)[..., None]; c = mix(c, rgb(128, 90, 48), so * .7); save("farine", c, a * .0016 + g_ * .0003, .97, size=.4, ao_k=.6)


# ------------------------------------------------------------------ small objects held in the hand
def poser_plan(nom, c, h, rough, metal, lx, ly, ao_k=1.0, nk=1.0):
    """Same as save for a picture laid once on lx x ly metres: the pixels are not square."""
    from PIL import Image
    ny, nx = h.shape; dx = np.gradient(h, axis=1) / (lx / nx) * nk; dy = np.gradient(h, axis=0) / (ly / ny) * nk; v = np.stack([-dx, dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    ao = 1 - np.clip(sum(np.clip(gaussian_filter(h, (r * ny / ly, r * nx / lx)) - h, 0, None) / r for r in (.0004, .0015, .005)) * ao_k, 0, .8); p = os.path.join(OUT, nom); f = lambda x: np.broadcast_to(np.asarray(x, np.float32), h.shape)
    for a, s, q in ((c, "albedo", 92), (v * .5 + .5, "normal", 94), (np.stack([ao, np.clip(f(rough), .04, 1), f(metal)], -1), "orm", 91)):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p + "_%s.webp" % s, quality=q, method=4)
    print("ok", nom, flush=True)


LX, LY = .148, .210                                            # the sheet: a page of a school exercise book


def encre_lettre():
    """The handwritten letter: how much ink, how deep the pen went. Read from the text of the game."""
    import re
    from PIL import Image, ImageDraw
    from ecriture import ecrire
    t = re.search(r'LETTRE := "(.*?)"', open(os.path.join(os.path.dirname(OUT), "../scripts/textes.gd"), encoding="utf-8").read(), re.S).group(1); S, B, _ = ecrire(t, 117, vides=(1, 0, 1, 0, 0, 1, 0, 1)); k = 40; W, H = int(148 * k), int(210 * k); X0, Y0 = 26.2, 28.0
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); rng = np.random.default_rng(12)
    for s in S:
        e = np.clip(1 - np.abs(np.convolve(rng.normal(0, 1, len(s) + 8), np.ones(9) / 9, "valid")) * .40, .50, 1)                    # the ball skips a little
        for a, b, q in zip(s[:-1], s[1:], e):
            w = k * .37 * (.62 + .45 * (a[2] + b[2]) / 2); v = int(255 * min(1, (.55 + .5 * a[2]) * (.72 + .28 * q))); P = [((X0 + p[0]) * k, (Y0 - p[1]) * k) for p in (a, b)]; d.line(P, fill=v, width=max(2, int(w)))
            x, y = P[1]; d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=v)
    return np.asarray(im.resize((2048, 2048), Image.LANCZOS), np.float32) / 255, {b[0]: (X0 + b[1], Y0 - b[2], b[3]) for b in B}


def papier_ecolier(n, seed, miroir):
    """Page of a school exercise book, 8 mm squares and 2 mm lines, folded in four, kept for years. Millimetre grids, colour, height."""
    u, v = grid(n); x, y = u * 148, v * 210; xm = 148 - x if miroir else x; a = norm01(spectral(n, 5101, 2.4, 1)); b = norm01(spectral(n, 5102, 1.4, 6)); a, b = (a[:, ::-1], b[:, ::-1]) if miroir else (a, b); fib = spectral(n, seed, .9, 60, 700, (1, .35)) + spectral(n, seed + 1, .9, 60, 700, (.35, 1))
    c = np.broadcast_to(rgb(214, 200, 166), (n, n, 3)) * (1 + .020 * fib + .05 * (b - .5))[..., None]; c = mix(c, rgb(184, 156, 108), smooth(a, .45, 1) * .45)
    bord = np.minimum(np.minimum(x, 148 - x), np.minimum(y, 210 - y)) + 3 * (b - .5); c = mix(c, rgb(150, 112, 66), np.exp(-np.clip(bord, 0, None) / 5.5) * .55)                      # browned edges
    def trait(p, w):
        return np.clip(1.1 - np.abs(p) / w, 0, 1)
    yy = y - 4.0; use = .55 + .45 * b; f = lambda q, m: (q + m / 2) % m - m / 2; g = np.where(xm > 0, 1, 0); c = mix(c, rgb(120, 122, 170), trait(f(yy, 2.0), .10) * .30 * use * (y > 19) * g); c = mix(c, rgb(116, 104, 160), np.maximum(trait(f(yy, 8.0), .13) * (y > 19), trait(f(xm - 24.0, 8.0), .11) * (xm > 23.9)) * .48 * use); c = mix(c, rgb(178, 62, 76), trait(xm - 24.0, .17) * .55 * use)
    w1, w2 = .5 * spectral(n, seed + 3, 2.0, 2, 40), .5 * spectral(n, seed + 4, 2.0, 2, 40); px, py = np.abs(x - 74 + w1), np.abs(y - 105 + w2); pli = np.maximum(np.exp(-(px / .35) ** 1.2), np.exp(-(py / .35) ** 1.2)); ombre = np.maximum(np.exp(-px / 3.0), np.exp(-py / 3.0)); fr = norm01(spectral(n, seed + 5, .9, 30, 500))
    c = mix(c, rgb(140, 108, 70), ombre * .22 * (.5 + b)); c = mix(c, rgb(232, 222, 196), pli * smooth(fr, .35, .7) * .75); c = mix(c, rgb(104, 78, 50), pli * (1 - smooth(fr, .2, .5)) * .5)
    froisse = cracks(n, 34, seed + 6, .0010, .030, .55) * .7 + cracks(n, 90, seed + 7, .0006, .020, .35) * .5; froisse = blur(froisse.astype(np.float32), 1.6); c = mix(c, rgb(150, 122, 82), froisse * .22)
    return x, y, xm, a, b, fib, pli, froisse, c


def pouce(x, y, cx, cy, ang, n, graine):
    """Thumb print: ridges looping round the core."""
    X, Y = (x - cx) * math.cos(ang) + (y - cy) * math.sin(ang), -(x - cx) * math.sin(ang) + (y - cy) * math.cos(ang); m = np.exp(-np.clip((X / 8.2) ** 2 + (Y / 11.5) ** 2, 0, 9) ** 3); r = np.hypot(X * 1.15, np.where(Y > 0, Y * .8, Y * .42)) + .55 * spectral(n, graine, 2.2, 3, 60); rid = smooth(np.sin(r * 2 * np.pi / .62), -.35, .55); tache = norm01(spectral(n, graine + 1, 1.3, 8)); return m * (.25 + .75 * rid) * smooth(tache, .18, .62)


@mat(.148, "papier (lettre, recto)", 2048, True)
def lettre_recto():
    """The letter of Nna Tassadit: ballpoint on squared paper, a thumb dipped in henna for a seal, one tear."""
    n = 2048; x, y, xm, a, b, fib, pli, fr, c = papier_ecolier(n, 5110, False); e, B = encre_lettre(); q = B["vivante."]; lx, ly = q[0] + q[2] * .55, q[1] - 1.0; d = np.hypot(x - lx, (y - ly) * 1.08) + .35 * spectral(n, 5120, 2.0, 2, 40); larme = 1 - smooth(d, 4.6, 5.4)
    flou = blur(e, 16) * 1.5; ei = e * (1 - larme * .62) + np.clip(flou, 0, 1) * larme * .45; c = mix(c, rgb(150, 126, 90), larme * .16 + np.exp(-((d - 5.2) / .30) ** 2) * .34)          # drop: washed ink, brown ring
    enc = mix(np.broadcast_to(rgb(28, 36, 104), (n, n, 3)), rgb(58, 52, 122), norm01(spectral(n, 5121, 1.4, 20))); c = c * (1 - np.clip(ei, 0, 1)[..., None]) + enc * np.clip(ei, 0, 1)[..., None]
    g = pouce(x, y, 116.0, 160.0, -.35, n, 5130); c = mix(c, rgb(132, 58, 22), g * .72); gr = 1 - smooth(np.hypot(x - 46, (y - 178) * 1.2) + 1.8 * spectral(n, 5140, 1.8, 3, 60), 6, 10.5); c = c * (1 - gr[..., None] * np.array([.10, .15, .24], np.float32))
    h = fib * .000006 - blur(e, 1.1) * .000050 - pli * .00012 + fr * .000040 + larme * spectral(n, 5141, 2.0, 6, 80) * .000022
    poser_plan("lettre_recto", c, h.astype(np.float32), .80 + .06 * b - np.clip(ei, 0, 1) * .22 - gr * .18, 0, LX, LY, .35)


@mat(.148, "papier (lettre, verso)", 2048, True)
def lettre_verso():
    """Back of the letter: the pen stands out, the ink shows through a little."""
    n = 2048; x, y, xm, a, b, fib, pli, fr, c = papier_ecolier(n, 5150, True); e, B = encre_lettre(); e = e[:, ::-1]; c = mix(c, rgb(92, 92, 136), blur(e, 2.0) * .20); q = B["vivante."]; d = np.hypot(148 - x - q[0] - q[2] * .55, (y - q[1] + 1.0) * 1.08) + .35 * spectral(n, 5120, 2.0, 2, 40)[:, ::-1]; larme = 1 - smooth(d, 4.6, 5.4); c = mix(c, rgb(120, 104, 110), larme * .22)
    sale = pouce(x, y, 118, 150, .5, n, 5160) + pouce(x, y, 30, 60, -.6, n, 5162); c = mix(c, rgb(104, 82, 56), np.clip(sale, 0, 1) * .16); gr = 1 - smooth(np.hypot(102 - x, (y - 178) * 1.2) + 1.8 * spectral(n, 5140, 1.8, 3, 60)[:, ::-1], 6, 10.5); c = c * (1 - gr[..., None] * np.array([.08, .12, .20], np.float32))
    h = fib * .000006 + blur(e, 1.3) * .000040 + pli * .00010 - fr * .000040; poser_plan("lettre_verso", c, h.astype(np.float32), .84 + .06 * b - gr * .15, 0, LX, LY, .35)


BRX, BRY = .0581, .0180                                         # two motifs of the bracelet, height of the band


@mat(.0581, "argent (bracelets, face émaillée)")
def argent_emaille():
    """Kabyle enamelled silver, original pattern: soldered wires hold cells of blue, green and yellow round the place of each coral. U: two motifs, V: height of the band."""
    from PIL import Image, ImageDraw
    n = 1024; k = 3; m = n * k; sx, sy = m / 58.1, m / 18.0; calque = lambda: Image.new("L", (m, m), 0); fil, bleu, vert, jaune, grain_ = [calque() for _ in range(5)]
    def poly(im, P, v=255):
        d = ImageDraw.Draw(im)
        for o in (-58.1, 0, 58.1):
            d.polygon([((x + o) * sx, (y + 9) * sy) for x, y in P], fill=v)
    def trait(P, w=.42, im=fil):
        P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); q = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2; poly(im, [tuple(z) for z in np.concatenate([P + q, (P - q)[::-1]])])
    cercle = lambda cx, cy, r, s=60: [(cx + r * math.cos(z), cy + r * math.sin(z)) for z in np.linspace(0, 2 * np.pi, s)]
    def cellule(P, im, bord=.20):
        P = np.asarray(P, float); c_ = P.mean(0); dd = P - c_; r_ = np.linalg.norm(dd, axis=1, keepdims=True); poly(im, [tuple(z) for z in c_ + dd * np.maximum(0, 1 - bord / np.maximum(r_, 1e-6))]); trait(np.vstack([P, P[:1]]))
    for i in range(2):
        cx = 58.1 * (i + .5) / 2; bo = cx + 58.1 / 4
        for j in range(12):                                                    # petals round the coral
            a0, a1 = [2 * np.pi * (j + z) / 12 for z in (.06, .94)]; am = (a0 + a1) / 2; t = np.linspace(a0, a1, 8); P = [(cx + 4.75 * math.cos(z), 4.75 * math.sin(z)) for z in t] + [(cx + 6.55 * math.cos(z), 6.55 * math.sin(z)) for z in np.linspace(a1, a0, 8)]; cellule(P, (bleu, jaune, vert)[j % 3])
        for s in (-1, 1):                                                      # corners: triangles against the border
            for q in (-1, 1):
                cellule([(cx + s * 4.6, q * 6.6), (cx + s * 10.6, q * 6.6), (cx + s * 7.8, q * 2.9)], (vert, bleu)[(q > 0) ^ (i == 1)]); poly(grain_, cercle(cx + s * 11.6, q * 5.4, .50)); poly(grain_, cercle(cx + s * 7.55, q * 1.35, .42))
        for s in (-1, 1):                                                      # column between two motifs: stacked lozenges
            cellule([(bo, s * 6.5), (bo + 1.9, s * 4.1), (bo, s * 1.9), (bo - 1.9, s * 4.1)], jaune)
        cellule([(bo - 3.9, 0), (bo - 1.95, 1.75), (bo, 0), (bo - 1.95, -1.75)], bleu); cellule([(bo + 3.9, 0), (bo + 1.95, 1.75), (bo, 0), (bo + 1.95, -1.75)], bleu)
        for s in (-1, 1):
            t = np.linspace(-1, 1, 30); trait([(bo + s * (5.0 - .9 * z * z), z * 6.3) for z in t], .36)
    for y0 in (-6.95, 6.95):
        trait([(z, y0) for z in np.linspace(-1, 59.1, 40)], .40)
    f, b, v, j, g = [np.asarray(q.resize((n, n), Image.LANCZOS), np.float32) / 255 for q in (fil, bleu, vert, jaune, grain_)]; em = np.clip(b + v + j - f, 0, 1); vx, vy = grid(n)
    fan = lambda s, be, lo, hi=None: spectral(n, s, be, lo, hi, (1, .31))                                                                # keeps the grain round: 58 mm across, 18 mm high
    a, q = norm01(fan(5201, 2.0, 2)), norm01(fan(5202, 1.2, 14)); ecl = smooth(norm01(fan(5203, 1.7, 5)), .74, .80) * em; em2 = np.clip(em - ecl, 0, 1); ray = scratches(n, 5204, (1, .3), 2.0)
    arg = mix(np.broadcast_to(rgb(186, 180, 166), (n, n, 3)), rgb(98, 88, 76), a * .6); prof = np.clip(1 - f - g, 0, 1); bord = np.clip(blur(f + g, 5) * 2.0, 0, 1) * prof; arg = mix(arg, rgb(30, 26, 22), np.clip(bord * .85 + (q > .72) * .25 * prof, 0, 1)); arg = mix(arg, rgb(208, 204, 194), ray * .4)
    ce = np.clip(blur(em, 7) * 1.2 - .2, 0, 1); nua = .75 + .5 * q; cou = (b[..., None] * rgb(16, 34, 104) + v[..., None] * rgb(14, 84, 52) + j[..., None] * rgb(196, 138, 26)) / np.maximum(b + v + j, 1e-3)[..., None]; cou = cou * (nua * (.72 + .5 * ce))[..., None]; bul = (fan(5205, .8, 50, 160) > 3.3) * em2; cou = mix(cou, rgb(28, 22, 20), bul * .7)
    c = arg * (1 - em2)[..., None] + cou * em2[..., None]; c = mix(c, rgb(52, 44, 38), ecl * .75); dome = np.sqrt(np.clip(f, 0, 1)); h = dome * .00034 + np.sqrt(np.clip(blur(g, 1), 0, 1)) * .00042 + em2 * (.00010 + .00007 * (1 - ce)) - ecl * (.00006 + .00006 * q) - ray * .00001 + a * .00003 - bul * .00004
    poser_plan("argent_emaille", c, blur(h.astype(np.float32), .8), np.where(em2 > .5, .13 + .12 * q + bul * .3, .24 + .24 * a + bord * .3 + ecl * .3 + ray * .1), (1 - em2) * (1 - bord * .5) * (1 - ecl * .4), BRX, BRY, .5)


@mat(.03, "piment (perles des bracelets)", 512)
def corail():
    """Polished Mediterranean coral: orange red, pale growth lines, tiny holes, matt where the skin has rubbed it."""
    n = 512; a = norm01(spectral(n, 5301, 2.0, 1)); q = norm01(spectral(n, 5302, 1.2, 10)); u, v = grid(n); li = norm01(spectral(n, 5303, 1.4, 6, None, (.16, 1))); po = (voronoi(n, 520, 5304, 1)[0][..., 0] < .0048) * (norm01(spectral(n, 5305, 1.6, 3)) > .5); po = blur(po.astype(np.float32), .8); cr = cracks(n, 40, 5306, .0016, .02, .45)
    c = mix(np.broadcast_to(rgb(176, 40, 24), (n, n, 3)), rgb(118, 20, 16), a * .8); c = mix(c, rgb(214, 96, 66), smooth(li, .62, .95) * .45); c = mix(c, rgb(52, 12, 10), np.clip(po + cr * .8, 0, 1) * .85); save("corail", c * (.9 + .2 * q)[..., None], -po * .00016 - cr * .00008 + q * .00001, .20 + .16 * a + po * .4 + cr * .2, size=.03, ao_k=.5)


@mat(.12, "sel (ligne de sel du seuil)")
def gros_sel():
    """Grey coarse salt: cubes and broken faces packed together, a little dirt from the floor."""
    n = N; d, i = voronoi(n, 3400, 5401, 2, wobble=.004); r = np.random.default_rng(5402).random((int(i.max()) + 2, 4)).astype(np.float32); ii = i if i.ndim == 2 else i[..., 0]; u, v = grid(n); g = np.clip((d[..., 1] - d[..., 0]) / .007, 0, 1); pente_ = (r[ii, 0] - .5) * d[..., 0] * 26 + r[ii, 1] * .6
    a = norm01(spectral(n, 5403, 2.2, 1)); q = norm01(spectral(n, 5404, 1.0, 40)); c = mix(np.broadcast_to(rgb(214, 212, 206), (n, n, 3)), rgb(196, 193, 186), r[ii, 2] * .6); c = mix(c, rgb(120, 108, 92), (1 - smooth(g, 0, .55)) * .12); c = mix(c, rgb(150, 128, 100), smooth(a, .6, 1) * .30); c = c * (.94 + .12 * q)[..., None]
    save("gros_sel", c, (smooth(g, 0, .8) * .0016 + pente_ * .0010 * smooth(g, 0, .5)).astype(np.float32), .30 + .35 * r[ii, 3] + .15 * a, size=.12, ao_k=.7)


# ------------------------------------------------------------------ the last plain colours of the mock-up (UNIS), as real materials
def poussiere(n, seed, bas=.45, haut_=1.0):
    return smooth(norm01(spectral(n, seed, 1.6, 3) + .35 * spectral(n, seed + 1, .9, 60)), bas, haut_)


@mat(.25, "noir (bakélite, fils et petites pièces noires)", 1024)
def noir_use():
    """Black bakelite and old rubber: brown in the light, greasy, dust in the scratches."""
    n = N; a = norm01(spectral(n, 6101, 2.2, 2)); q = norm01(spectral(n, 6102, 1.1, 30)); scr = scratches(n, 6103, thr=2.0); pous = poussiere(n, 6104, .50); po = np.clip(spectral(n, 6106, .4, 120, 420) - 2.4, 0, 1)
    c = mix(np.broadcast_to(rgb(22, 19, 18), (n, n, 3)), rgb(44, 34, 28), a * .7); c = mix(c, rgb(104, 94, 80), np.clip(pous * .28 + scr * .30, 0, 1)); save("noir_use", c, -scr * .00004 - po * .00005 + q * .00001, .30 + .20 * a + pous * .40 + scr * .15, size=.25, ao_k=.4)


@mat(.12, "fil (coton : cordons, voile, ficelles)", 512)
def coton_file():
    """Greyed cotton yarn: twisted strands with stray fibres."""
    n = 512; u, v = grid(n); k = 26; w = spectral(n, 6111, 2.0, 3, 40) * .12; f = ((v + u * .5) * k + w) % 1; b = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); fi = spectral(n, 6112, .8, 40, None, (1, .2)); a = norm01(spectral(n, 6113, 2.0, 2)); c = mix(rgb(120, 106, 82), rgb(160, 146, 118), b * .8 + .1) * (1 + .06 * fi)[..., None]; c = mix(c, rgb(92, 76, 54), smooth(a, .5, 1) * .5); save("coton_file", c, b * .0004 + fi * .00003, .92, size=.12, ao_k=.7)


@mat(1.0, "miroir (tain piqué)", 1024)
def miroir_pique():
    """Old mirror: silvering eaten from the edges and in spots, brown bloom, wiped dust. Laid once or repeated."""
    n = N; a = norm01(spectral(n, 6121, 1.7, 3)); q = norm01(spectral(n, 6122, 1.0, 40)); u, v = grid(n); bord = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); tain = np.clip(smooth(a * .8 + q * .2, .80, .90) + smooth(.045 + .05 * (a - .5) * 2 - bord, 0, .03), 0, 1); halo = np.clip(blur(tain, 7) * 1.4 - tain, 0, 1); pt = np.clip(spectral(n, 6123, .7, 50, 260) - 3.0, 0, 1); t = np.clip(tain + pt, 0, 1); pous = poussiere(n, 6124, .45); ess = norm01(spectral(n, 6126, 1.6, 3, None, (.10, 1)))
    c = mix(np.broadcast_to(rgb(196, 194, 184), (n, n, 3)), rgb(120, 92, 58), halo * .7); c = mix(c, rgb(30, 24, 19), t * .92); c = mix(c, rgb(120, 112, 98), pous * .22 * ess); save("miroir_pique", c, -t * .00001, .05 + t * .35 + pous * ess * .30 + halo * .12, 1 - t * .9, size=1.0, ao_k=.1)


@mat(1.0, "verre (vitres sales)", 1024)
def vitre_sale():
    """Dirt on a window pane, to be used as roughness and tint over clear glass: runs, finger marks, dust in the corners."""
    n = N; u, v = grid(n); bord = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); a = norm01(spectral(n, 6131, 1.9, 2)); coul = norm01(spectral(n, 6132, 1.3, 4, None, (1, .06))); g = np.clip(spectral(n, 6133, .6, 30, 200) - 2.0, 0, 1); d = np.clip(.18 + .35 * a + .38 * smooth(coul, .55, 1) + .7 * smooth(.09 - bord, 0, .09) + g * .5, 0, 1); c = mix(np.broadcast_to(rgb(196, 200, 194), (n, n, 3)), rgb(122, 112, 92), d); save("vitre_sale", c, g * .00004, .05 + d * .55, size=1.0, ao_k=.1)


@mat(.12, "ampoule (verre poussiéreux)", 512)
def ampoule_poudree():
    """Bulb glass: grease and dust baked by the heat, darker towards the top (V)."""
    n = 512; a = norm01(spectral(n, 6141, 1.8, 3)); q = norm01(spectral(n, 6142, 1.0, 30)); d = np.clip(.15 + .7 * a * a + .10 * q, 0, 1); c = mix(np.broadcast_to(rgb(206, 200, 186), (n, n, 3)), rgb(118, 100, 74), d); save("ampoule_poudree", c, q * .00001, .10 + d * .45, size=.12, ao_k=.1)


@mat(.06, "dorure (filet des verres à thé)", 512)
def dorure_usee():
    """Gilding fired on glass, rubbed away in places."""
    n = 512; a = norm01(spectral(n, 6151, 1.6, 4)); scr = scratches(n, 6152, thr=1.9); u_ = np.clip(smooth(a, .62, .80) + scr * .5, 0, 1); c = mix(np.broadcast_to(rgb(204, 160, 84), (n, n, 3)), rgb(120, 104, 74), u_ * .85); save("dorure_usee", c, -u_ * .00001, .24 + .34 * u_, 1 - u_ * .7, size=.06, ao_k=.1)


@mat(.04, "mèche (bougies, lampes à huile)", 256)
def meche_brulee():
    """Burnt cotton wick: charcoal braid, ash at the tip."""
    n = 256; u, v = grid(n); f = ((v * 3 + u) * 6) % 1; b = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); a = norm01(spectral(n, 6161, 1.6, 4)); c = mix(rgb(16, 13, 12), rgb(44, 38, 34), b * a); save("meche_brulee", mix(c, rgb(120, 112, 104), smooth(a, .72, 1) * .7), b * .0003, .95, size=.04, ao_k=.6)


if __name__ == "__main__":
    noms = sys.argv[1:] or list(TAILLE_M)
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
