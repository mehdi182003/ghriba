"""Materials of Nna Tassadit's bedroom: rose walls printed with a roller, red waxed cement, ticking, crochet lace, headscarf, cobwebs, her notebook. Same conventions as textures_maison.py.

`python pipeline/textures_chambre.py [name ...]`
"""
import math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from textures_cuisine import *
from textures_maison import mat as mat_, brins, ecailles, veines

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def dessin(n, f, k=3):
    """Black and white drawing, k times too large, brought back to n. f(draw, scale)."""
    im = Image.new("L", (n * k, n * k), 0); f(ImageDraw.Draw(im), n * k); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


# ------------------------------------------------------------------ walls, floor
def rouleau(n, nb):
    """Pattern of a rubber roller: a sprig, half dropped, nb times across."""
    k = 4; m = n // nb; im = Image.new("L", (m * k, m * k), 0); d = ImageDraw.Draw(im); s = m * k
    def brin(cx, cy, e):
        P = lambda x, y: ((cx + x * e) * s, (cy - y * e) * s); W = lambda w: max(1, int(w * e * s))
        def tige(p):
            d.line([P(*q) for q in p], fill=255, width=W(.020), joint="curve")
        tige([(.0, -.20), (.012, -.08), (-.006, .04), (0, .10)])
        for sg in (-1, 1):                                                     # two leaves, two buds
            d.polygon([P(sg * x, y) for x, y in ((.0, -.12), (.07, -.11), (.135, -.03), (.150, .055), (.085, .015), (.03, -.05))], fill=255); tige([(0, -.02), (sg * .05, .05), (sg * .088, .105)]); x, y = P(sg * .097, .128); r = .026 * e * s; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        for a in (-1.05, -.52, 0, .52, 1.05):                                  # the flower: five petals round a heart left bare
            x, y = math.sin(a) * .070, .125 + math.cos(a) * .070; t = 26; c, q = math.cos(a), math.sin(a); d.polygon([P(x + .024 * math.cos(b) * c + .050 * math.sin(b) * q, y - .024 * math.cos(b) * q + .050 * math.sin(b) * c) for b in np.linspace(0, 2 * math.pi, t)], fill=255)
        x, y = P(0, .108); r = .022 * e * s; d.ellipse((x - r, y - r, x + r, y + r), fill=0)
    for cx, cy in ((.25, .30), (.75, .80)):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                brin(cx + dx, cy + dy, 1.05)
    for cx, cy in ((.75, .27), (.25, .77)):                                    # dots between
        for a in range(3):
            x, y = (cx + .045 * math.sin(a * 2.094)) * s, (cy - .045 * math.cos(a * 2.094)) * s; r = .0115 * s; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return np.tile(np.asarray(im.resize((m, m), Image.LANCZOS), np.float32) / 255, (nb, nb))


@mat(2.0, "nouvelle matière : haut des murs de la chambre, à partir de 1 m (motif au rouleau)", 2048)
def chambre_haut():
    """Dusty rose distemper printed with a roller in silver grey: skips, overlaps, brown runs, bloom of damp."""
    n = 2048; big, b2 = champ(n, 13001, 2.5, 1), champ(n, 13002, 1.9, 5); por = spectral(n, 13003, .9, 90); br = spectral(n, 13004, 1.4, 40, 700, (1, .08)); c = mix(rgb(150, 106, 94), rgb(116, 82, 72), big) * (1 + por * .025 + br * .025)[..., None]
    pas = np.roll(rouleau(n, 8), 40, 1); u, v = grid(n); ban = np.random.default_rng(13005).random(16).astype(np.float32)[np.floor(u * 16).astype(int) % 16]; enc = np.clip(.50 + .55 * (b2 - .5) * 2 + (ban - .5) * .45 + spectral(n, 13006, .8, 60) * .14, .03, 1); mo = np.clip(blur(pas, .8), 0, 1) * enc; c = mix(c, rgb(196, 172, 152), mo * .72)
    su = smooth(champ(n, 13012, 2.1, 2) * .75 + .45 * smooth(1 - v, .2, 1), .50, 1.05); c = mix(c, rgb(72, 50, 38), su * .55); coul = champ(n, 13007, 1.7, 8, None, (1, .03)); ha = smooth(1 - v, .05, .85); c = mix(c, rgb(70, 42, 30), smooth(coul, .60, .97) * .62 * ha); r = champ(n, 13008, 2.4, 2, 24); rr = r + (champ(n, 13009, 1.7, 10) - .5) * .05; an = smooth(rr, .70, .805) * (1 - smooth(rr, .805, .818)) * (.35 + .65 * champ(n, 13013, 1.8, 3)); c = mix(c, rgb(92, 60, 42), an * .50); sel = smooth(rr, .82, .92); c = mix(c, rgb(158, 140, 122), sel * .30); moi = smooth(champ(n, 13014, 1.2, 26) * .62 + ha * .30, .74, .92); c = mix(c, rgb(40, 34, 28), moi * .55)
    nu, rim = ecailles(n, 13010, .045 + .20 * smooth(r, .70, .9)); pl = mix(rgb(186, 172, 146), rgb(150, 134, 108), b2) * (1 + por * .05)[..., None]; c = mix(c, pl, nu); fis = cracks(n, 13, 13011, .0005, .02, .42); c = mix(c, rgb(52, 34, 28), fis)
    save("chambre_haut", c, br * .00004 + por * .00004 + mo * .00005 - nu * .0005 + rim * .0008 - fis * .0010, .88 - mo * .22 + nu * .06, size=2.0, ao_k=.7)


@mat(2.0, "nouvelle matière : bas des murs de la chambre, de 0 à 1 m (V = hauteur)", 2048)
def chambre_bas():
    """Dado in wine-red gloss paint under a cream line: scuffs, wax splashed from the floor, older green in the chips."""
    n = 2048; u, v = grid(n); z = (1 - v) * 2.0; big = champ(n, 13021, 2.5, 1); br = spectral(n, 13022, 1.3, 40, 900, (.05, 1)); br2 = spectral(n, 13023, 1.6, 8, 120, (.10, 1)); por = spectral(n, 13024, 1.0, 90); c = mix(rgb(80, 37, 34), rgb(100, 54, 46), big) * (1 + br * .03 + br2 * .03)[..., None]
    fro = smooth(champ(n, 13025, 2.0, 3) * np.exp(-((z - .62) / .30) ** 2) * 1.25, .55, .95); c = mix(c, rgb(136, 88, 76), fro * .40); po = smooth(champ(n, 13026, 2.2, 2) * .8 + .25 * smooth(1.05 - z, 0, 1), .55, .95); c = mix(c, rgb(122, 100, 84), po * .28); hum = smooth(.30 - z + (champ(n, 13027, 2.2, 2) - .5) * .36, 0, .34)
    nu, rim = ecailles(n, 13028, .05 + hum * .46); nu2, _ = ecailles(n, 13029, .06 + hum * .40); nu2 = nu2 * nu; vert = mix(rgb(112, 124, 100), rgb(88, 100, 82), big); plat = mix(rgb(158, 142, 116), rgb(118, 102, 80), champ(n, 13030, 1.9, 5)) * (1 + por * .05)[..., None]; c = mix(c, vert, nu); c = mix(c, plat, nu2); c = mix(c, rgb(36, 20, 18), np.clip(blur(nu, 5) * (1 - nu) * .7, 0, 1) * .5)
    lig = smooth(z + br2 * .0009, .972, .9735) * (1 - smooth(z + br * .0006, .992, .9932)); c = mix(c, rgb(196, 176, 134), lig * (1 - nu) * (1 - .8 * smooth(champ(n, 13031, 1.4, 14), .74, .86))); fis = cracks(n, 13, 13032, .00055, .02, .42); c = mix(c, rgb(30, 18, 16), fis); bas = smooth(.12 - z + (champ(n, 13033, 1.8, 6) - .5) * .09, 0, .12); c = mix(c, rgb(46, 26, 20), bas * .7)
    save("chambre_bas", c, br * .00005 + br2 * .00010 + por * .00002 - nu * .00028 - nu2 * .00035 + rim * .00050 - fis * .0010, .26 + po * .22 + fro * .12 + nu * .34 + nu2 * .2 + bas * .2, size=2.0, ao_k=.7)


@mat(2.4, "nouvelle matière : ciment teinté rouge, ciré (sol de la chambre)", 2048)
def ciment_rouge():
    """Cement tinted with red ochre, trowelled, waxed every Friday for thirty years: grey where the feet went, a map of cracks, dust."""
    n = 2048; a, b, g = champ(n, 13041, 2.4, 1), champ(n, 13042, 1.8, 6), champ(n, 13043, 2.6, 2); por = spectral(n, 13044, .9, 120); tr = spectral(n, 13045, 1.5, 12, 160, (1, .5)); c = mix(rgb(88, 43, 33), rgb(64, 33, 27), a) * (1 + tr * .05 + por * .02)[..., None]; us = smooth(g + (b - .5) * .25, .60, .86); c = mix(c, mix(rgb(108, 82, 68), rgb(100, 88, 78), b), us * .66); ci = smooth(b, .58, .72) * (1 - us); c = mix(c, rgb(66, 24, 18), ci * .38)
    f1 = cracks(n, 14, 13046, .0009, .016, .5); f2 = cracks(n, 420, 13047, .00035, .003, .5) * smooth(champ(n, 13048, 2.0, 3), .55, .8); c = mix(c, rgb(34, 18, 14), np.clip(f1 + f2 * .7, 0, 1)); d, i = voronoi(n, 900, 13049, 1); r = np.random.default_rng(13050).random((900, 2)).astype(np.float32)[i]; ec = (r[..., 0] > .86) * (1 - smooth(d[..., 0], .0015, .0030 + .0050 * r[..., 1])); c = mix(c, rgb(122, 110, 96), ec * .6); po = smooth(champ(n, 13051, 1.6, 4), .50, .90); c = mix(c, rgb(134, 114, 98), po * .20)
    ray = np.clip(spectral(n, 13052, .6, 30, None, (.05, 1)) - 2.7, 0, 1); c = mix(c, rgb(112, 84, 70), ray * .5); save("ciment_rouge", c, tr * .00028 + por * .00004 - f1 * .0020 - f2 * .0007 - ec * .0009, .20 + us * .34 + po * .22 + ec * .4 + (1 - ci) * .06 + ray * .2, size=2.4, ao_k=.8)


# ------------------------------------------------------------------ cloth
@mat(.60, "nouvelle matière : toile à matelas rayée", 1024)
def toile_matelas():
    """Ticking: cream drill with blue and rust stripes, yellowed, ringed by old damp."""
    n = 1024; u, v = grid(n); w = spectral(n, 13061, 2.2, 3, 40) * .0016; x = (u + w) % 1; k = 256; ser = np.sin((u * k + v * k) * 2 * np.pi); a, b = champ(n, 13062, 2.3, 1), champ(n, 13063, 2.1, 2); f = spectral(n, 13064, 1.1, 60, None, (1, .15)); c = mix(rgb(184, 170, 138), rgb(164, 144, 104), a) * (1 + ser * .035 + f * .02)[..., None]
    for x0, l, col in ((.125, .034, rgb(58, 70, 92)), (.090, .006, rgb(58, 70, 92)), (.166, .006, rgb(58, 70, 92)), (.375, .012, rgb(126, 62, 42)), (.352, .004, rgb(126, 62, 42)), (.400, .004, rgb(126, 62, 42))):
        for d in (0, .5):
            e = np.abs((x - x0 - d + .5) % 1 - .5); c = mix(c, col * (1 + ser * .10)[..., None], smooth(l - e, -.0008, .0008) * (.80 - .25 * b))
    t = blur(b, 2); an = np.exp(-((t - .66) / .008) ** 2) * .9 + smooth(t, .60, .80) * .35; c = mix(c, rgb(122, 92, 48), an * .50); save("toile_matelas", c, ser * .00006 + f * .00003, .92, size=.60, ao_k=.4)


@mat(1.2, "nouvelle matière : couverture de laine tissée, bandes rouges et noires", 2048)
def couverture_laine():
    """Heavy blanket woven on the loom of the axxam: undyed wool, madder bands, thin black rows of teeth and lozenges, stitch by stitch. An invented pattern, repeated every 1.2 m."""
    n = 2048; G = 400; j, i = np.mgrid[0:G, 0:G]; g = np.zeros((G, G), int); y = 0; ecru, rouge, noir, ocre = 0, 1, 2, 3; tri = lambda p: np.abs((i % p) - p / 2)
    for h, genre, p in ((46, "uni", ecru), (3, "uni", noir), (4, "uni", ecru), (30, "uni", rouge), (2, "uni", ecru), (10, "dents", 20), (2, "uni", ecru), (30, "uni", rouge), (4, "uni", ecru), (3, "uni", noir), (52, "semis", 40), (3, "uni", noir), (8, "damier", 8), (3, "uni", noir), (6, "uni", ecru), (16, "uni", rouge), (3, "uni", ocre), (40, "losanges", 50), (3, "uni", ocre), (16, "uni", rouge), (6, "uni", ecru), (3, "uni", noir), (8, "damier", 8), (3, "uni", noir), (96, "uni", ecru)):
        m = (j >= y) & (j < y + h); t = j - y
        if genre == "uni": g[m] = p
        elif genre == "dents": g[m] = np.where(tri(p) * 2 * h / p > t, noir, ecru)[m]
        elif genre == "damier": g[m] = np.where(((i // 4) + (t // 4)) % 2 == 0, noir, ecru)[m]
        elif genre == "semis":
            q = np.abs((i + (t // 26) * (p // 2)) % p - p / 2) + np.abs(t % 26 - 13); g[m] = np.where(q < 3, rouge, np.where((q > 5) & (q < 8), noir, ecru))[m]
        elif genre == "losanges":
            q = tri(p) / (p / 2) + np.abs(t - h / 2) / (h / 2); g[m] = np.where(q < .28, ocre, np.where(q < .52, noir, np.where(q < .70, ecru, np.where(q < 1, rouge, noir))))[m]
        y += h
    u, v = grid(n); wx, wy = spectral(n, 13201, 2.4, 3, 30) * .0010, spectral(n, 13202, 2.4, 3, 30) * .0010; X, Y = (u + wx) * G, (v + wy) * G; I, J = np.floor(X).astype(int) % G, np.floor(Y).astype(int) % G; fx, fy = X % 1, Y % 1; k = g[J, I]
    h = np.sqrt(np.clip(1 - (2 * fy - 1) ** 2, 0, 1)) * (.55 + .45 * np.abs(np.sin((X + (J % 2) * .5) * np.pi))); fil = spectral(n, 13203, 1.0, 120, None, (.12, 1)); poil = brins(n, 13204, 5200, .012, .0006, .8); rl = np.random.default_rng(13205).random((G, 4)).astype(np.float32); ton = .86 + .24 * rl[J, k]; a, b = champ(n, 13206, 2.2, 2), champ(n, 13207, 1.8, 6)
    P_ = np.stack([rgb(184, 166, 130), rgb(116, 38, 28), rgb(38, 31, 27), rgb(158, 108, 42)]).reshape(4, 3); c = P_[k] * (ton * (.62 + .48 * h + fil * .05))[..., None]; c = mix(c, c * .5 + rgb(150, 126, 90) * .5, smooth(a, .4, .9) * .40); c = mix(c, rgb(92, 68, 42), smooth(b, .70, .92) * .40); c = mix(c, rgb(196, 182, 152), np.clip(poil, 0, 1) * .30)
    save("couverture_laine", c, h * .0011 + fil * .00012 + np.clip(poil, 0, 1) * .0004, .95, size=1.2, ao_k=.8)


@mat(.60, "nouvelle matière : rideau au crochet (découpé par l'alpha, deux faces)", 1024, True)
def dentelle():
    """Filet crochet: a net of 9 mm squares, some of them filled to draw flowers and lozenges. Cotton gone the colour of tea."""
    n = 1024; k = 64; q = n // k; u, v = grid(n); X, Y = u * k, v * k; i, j = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X % 1, Y % 1; P = 32; a, b = i % P, j % P; M = np.zeros((P, P), bool); y, x = np.mgrid[0:P, 0:P]
    for cx, cy in ((7.5, 7.5), (23.5, 23.5)):                                  # flowers of eight petals
        dx, dy = np.abs(x - cx), np.abs(y - cy); s, t = np.maximum(dx, dy), np.minimum(dx, dy); M |= (s < 1); M |= (s > 1.4) & (s < 6.2) & (np.abs(s - 2 * t) < 1.6) & (t > .4); M |= (dx + dy > 6.4) & (dx + dy < 7.6) & (np.abs(dx - dy) < 1.2)
    for cx, cy in ((23.5, 7.5), (7.5, 23.5)):                                  # lozenges in lozenges
        d = np.abs(x - cx) + np.abs(y - cy); M |= d < 2.2; M |= (d > 3.6) & (d < 5.6); M |= (d > 7.4) & (d < 8.6)
    pl = M[b, a]; fil = spectral(n, 13071, 1.0, 80); e = .13 + .025 * fil; cor = np.maximum(np.maximum(e - np.minimum(fx, 1 - fx), e - np.minimum(fy, 1 - fy)), .25 - np.hypot(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))); br = np.abs(np.sin(fx * np.pi * 3)); bar = np.where(pl, .32 - np.abs((fx * 3) % 1 - .5) * .74 + .02, -1); h = np.maximum(cor, bar); al = smooth(h, -.01, .04); tr = smooth(blur(champ(n, 13072, 1.8, 7), 2), .895, .90); al = al * (1 - tr)
    g, m = champ(n, 13073, 2.2, 1), champ(n, 13074, 2.0, 3); c = mix(rgb(196, 182, 150), rgb(166, 144, 104), g) * (.62 + .55 * np.clip(h * 3.5, 0, 1) + fil * .04)[..., None]; c = mix(c, rgb(128, 104, 66), smooth(m, .55, .9) * .4); save("dentelle", c, np.clip(h, 0, .3) * .0022 + fil * .00005, .92, size=.60, ao_k=.5, alpha=al)


@mat(1.0, "nouvelle matière : foulard kabyle noir à fleurs et bandes (posé une fois)", 1024, True)
def amendil():
    """Headscarf: black rayon, borders in yellow, orange, red and green, roses in the corners. An invented design."""
    n = 1024; u, v = grid(n); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); s = np.where(np.minimum(u, 1 - u) < np.minimum(v, 1 - v), v, u); sat = np.sin((u + v) * 2 * np.pi * 300); f = spectral(n, 13081, 1.1, 60); a = champ(n, 13082, 2.2, 2); c = np.broadcast_to(rgb(20, 18, 20), (n, n, 3)).astype(np.float32); J, O, R, V_ = rgb(196, 146, 40), rgb(178, 88, 32), rgb(140, 34, 30), rgb(48, 92, 58)
    for lo, hi, col in ((.030, .042, J), (.046, .062, R), (.066, .074, V_), (.126, .134, V_), (.138, .150, O), (.154, .160, J)):
        c = np.where(((e > lo) & (e < hi))[..., None], col, c)
    z = (s * 28) % 1; t = (e - .078) / .044; dent = (t > 0) & (t < 1); c = np.where((dent & (np.abs(z - .5) * 2 < 1 - np.abs(t - .5) * 2))[..., None], np.where(((np.floor(s * 28) % 2) == 0)[..., None], O, J), c); c = np.where((dent & (np.abs(z - .5) * 2 < .45 - np.abs(t - .5) * 2))[..., None], R, c)
    for cx, cy, R_ in ((.27, .27, .070), (.73, .27, .070), (.27, .73, .070), (.73, .73, .070), (.5, .5, .095), (.5, .26, .035), (.5, .74, .035), (.26, .5, .035), (.74, .5, .035)):      # roses
        dx, dy = u - cx, v - cy; r, w = np.hypot(dx, dy) / R_, np.arctan2(dy, dx); c = np.where(((r < 1.55) & (np.abs(np.sin(w * 2 + .8)) > .80 + .18 * np.abs(r - 1.25) / .3) & (r > .9))[..., None], V_, c); p = .86 + .14 * np.cos(w * 5); c = np.where((r < p)[..., None], R, c); sp = np.sin(np.log(np.maximum(r, .05)) * 7 + w * 2); c = np.where(((r < p) & (sp > .45))[..., None], O, c); c = np.where((r < .20)[..., None], J, c)
    c = c * (1 + sat * .06 + f * .05)[..., None]; c = mix(c, rgb(92, 84, 72), smooth(a, .55, .95) * .20); save("amendil", c, sat * .00004 + f * .00003, .52 + a * .12, size=1.0, ao_k=.3)


@mat(.50, "nouvelle matière : carton gaufré (valise)", 1024)
def carton_valise():
    """Vulcanised cardboard embossed like leather, ox-blood brown, corners scuffed to the grey pulp."""
    n = 1024; d, i = voronoi(n, 5200, 13091, 2, wobble=.003); gr = np.clip((d[..., 1] - d[..., 0]) / .0052, 0, 1); a, b = champ(n, 13092, 2.3, 1), champ(n, 13093, 1.7, 5); f = spectral(n, 13094, 1.0, 60); c = mix(rgb(96, 58, 34), rgb(70, 40, 24), a) * (.70 + .34 * gr + f * .04)[..., None]; us = smooth(b + gr * .10, .68, .92); c = mix(c, rgb(146, 116, 84), us * .55); ta = smooth(champ(n, 13095, 2.2, 2), .60, .66) * .3; c = mix(c, rgb(44, 26, 18), ta); ray = np.clip(spectral(n, 13096, .6, 20, None, (.06, 1)) - 2.6, 0, 1); c = mix(c, rgb(166, 140, 108), ray * .7)
    save("carton_valise", c, gr * .00035 - us * .0001 - ray * .0002, .52 + us * .25 + ray * .2, size=.50, ao_k=.8)


@mat(1.0, "nouvelle matière : marbre gris (dessus de commode)", 1024)
def marbre_gris():
    """Grey veined marble: cloudy ground, dark and white veins, rings left by glasses."""
    n = 1024; a, b = champ(n, 13101, 2.4, 1), champ(n, 13102, 1.9, 4); c = mix(rgb(168, 166, 160), rgb(130, 130, 128), a * .7 + b * .3)
    for s, col, k, w in ((13103, rgb(74, 76, 80), .75, .040), (13104, rgb(84, 80, 78), .55, .022), (13105, rgb(206, 204, 196), .6, .030)):
        q = spectral(n, s, 2.1, 1, 40, (1, .55)); ve = np.exp(-(np.abs(q) / w) ** .9) * smooth(champ(n, s + 10, 2.2, 2), .30, .70); c = mix(c, col, ve * k)
    u, v = grid(n); an = np.zeros((n, n), np.float32)
    for cx, cy, r in ((.31, .42, .034), (.36, .47, .034), (.74, .63, .040)):
        an = np.maximum(an, np.exp(-((np.hypot(u - cx, v - cy) - r) / .0016) ** 2) * (.4 + .6 * champ(n, 13120, 1.6, 6)))
    c = mix(c, rgb(112, 88, 58), an * .55); g = smooth(champ(n, 13121, 2.0, 2), .55, .95); c = mix(c, rgb(140, 126, 100), g * .25); save("marbre_gris", c, spectral(n, 13122, 1.0, 60) * .00001 - an * .00002, .16 + g * .16 + an * .2, size=1.0, ao_k=.2)


@mat(.80, "nouvelle matière : fer laqué noir (lit)", 1024)
def fer_laque():
    tole("fer_laque", rgb(17, 16, 16), rgb(36, 32, 29), 13131, .20, .80)


# ------------------------------------------------------------------ cobweb, notebook, photograph
@mat(.60, "nouvelle matière : toile d'araignée d'angle (découpée par l'alpha, deux faces, posée une fois)", 1024, True)
def toile_araignee():
    """Old web in a corner (top left): spokes, sagging threads, dust hanging from them, holes."""
    n = 1024; r = random.Random(13141); A_ = sorted(r.uniform(.02, 1.55) for _ in range(11)); L = [r.uniform(.72, .97) for _ in A_]; A_[0], A_[-1] = .015, 1.555
    def f(d, s):
        pt = lambda a, q: (q * math.cos(a) * s, q * math.sin(a) * s)
        for a, l in zip(A_, L):
            d.line([(q * math.cos(a) * s + math.sin(q * 9 + a * 5) * s * .003, q * math.sin(a) * s) for q in np.linspace(0, l, 14)], fill=200, width=max(2, s // 900))
        for t in range(30):
            q0 = .05 + t * .030 * (1 + t * .004)
            for k in range(len(A_) - 1):
                if r.random() < .10 + t * .012:
                    continue
                q1, q2 = q0 * r.uniform(.97, 1.03), q0 * r.uniform(.97, 1.03)
                if q1 > L[k] or q2 > L[k + 1]:
                    continue
                x1, y1 = pt(A_[k], q1); x2, y2 = pt(A_[k + 1], q2); c = .82; mx, my = (x1 + x2) / 2 * (.94 if r.random() < .8 else 1.06), (y1 + y2) / 2 * .94; d.line([((1 - h) ** 2 * x1 + 2 * h * (1 - h) * mx + h * h * x2, (1 - h) ** 2 * y1 + 2 * h * (1 - h) * my + h * h * y2) for h in np.linspace(0, 1, 9)], fill=r.randint(120, 220), width=max(2, s // 1000))
    w = dessin(n, f, 3); po = champ(n, 13142, 1.4, 14); cot = blur(w, 2.5) * smooth(po, .50, .85) * 2.4 + blur(w, 9) * smooth(champ(n, 13143, 1.7, 5), .62, .92) * 2.2; al = np.clip(np.maximum(w * 1.7, cot), 0, 1); c = mix(rgb(158, 150, 136), rgb(108, 98, 84), po); save("toile_araignee", c, al * .0004, .95, size=1.0, ao_k=.1, alpha=al)


def main_levee(P, r, k=.0022):
    """A line drawn by an old hand: it trembles."""
    P = [np.array(p, float) for p in P]; out = []; dx = dy = 0
    for a, b in zip(P, P[1:]):
        m = max(2, int(np.hypot(*(b - a)) / .010))
        for i in range(m):
            dx = dx * .75 + r.gauss(0, k * .5); dy = dy * .75 + r.gauss(0, k * .5); q = a + (b - a) * i / m; out.append((q[0] + dx, q[1] + dy))
    return out + [tuple(P[-1])]


@mat(.50, "nouvelle matière : cahier de Nna Tassadit (planche : couverture, dos, deux pages dessinées)", 2048, True)
def cahier_nna():
    """School notebook of 32 pages. She could not write: she drew. Top left the cover, top right the back, below two pages: the one behind the loom, the mill that has to be turned the wrong way."""
    n = 2048; m = n // 2; r = random.Random(13151); C = np.zeros((n, n, 3), np.float32); a, b, f = champ(n, 13152, 2.2, 2), champ(n, 13153, 1.7, 8), spectral(n, 13154, 1.0, 80); u, v = grid(n)
    couv = mix(rgb(62, 92, 96), rgb(82, 108, 104), a) * (1 + f * .04)[..., None]; pap = mix(rgb(204, 190, 156), rgb(182, 160, 118), a) * (1 + f * .015)[..., None]; y, x = np.mgrid[0:m, 0:m].astype(np.float32) / m; lg = np.zeros((m, m), np.float32)
    for i in range(1, 26):                                                     # ruled as in the schools: lines and margin
        lg = np.maximum(lg, np.exp(-((y - i * .0375) / .0011) ** 2) * .55)
    lg = np.maximum(lg, np.exp(-((x - .16) / .0016) ** 2) * .0)
    def enc(g):
        def go(d, s):
            T = lambda P, w=.0052, k=.0022: d.line([(p[0] * s, p[1] * s) for p in main_levee(P, r, k)], fill=255, width=int(w * s), joint="curve")
            g(T)
        return dessin(m, go, 2)
    cer = lambda cx, cy, R_, n_=40, e=1.0, t0=0.0, t1=2 * math.pi: [(cx + R_ * math.cos(t), cy + R_ * e * math.sin(t)) for t in np.linspace(t0, t1, n_)]
    def metier(T):
        for X in (.16, .84):
            T([(X, .10), (X, .90)], .011)
        T([(.10, .15), (.90, .15)], .011); T([(.10, .82), (.90, .82)], .011)
        for i in range(27):                                                    # the threads: she is behind them
            X = .19 + i * .0238; T([(X, .155), (X + r.uniform(-.004, .004), .655)], .0028, .0010)
        for j in range(7):
            T([(.18, .665 + j * .021), (.82, .665 + j * .021)], .006)
        for i in range(8):
            X = .215 + i * .080; T([(X, .81), (X + .04, .67), (X + .08, .81)], .004)
        T(cer(.50, .33, .072, 40, 1.25), .0085); T([(.45, .40), (.40, .47), (.385, .65)], .0085); T([(.55, .40), (.60, .47), (.615, .65)], .0085)
        for X in (.472, .528):
            for q in (.004, .009, .013):
                T(cer(X, .315, q, 14), .006, .001)
        T([(.462, .365), (.50, .374), (.538, .365)], .005)
        for sg in (-1, 1):                                                     # arms that go round the frame, fingers too long
            X = lambda q: .5 + sg * q; T([(X(.10), .46), (X(.24), .40), (X(.375), .47)], .0085)
            for k in range(5):
                T([(X(.375), .47), (X(.400 + .012 * k), .52 + .010 * k), (X(.372 - .018 * k + .02), .60 + .028 * (2 - abs(k - 2)))], .0052)
        for i in range(60):                                                    # hair
            t = r.uniform(3.5, 5.9); x0, y0 = .5 + .072 * math.cos(t), .33 + .09 * math.sin(t); T([(x0, y0), (x0 + (x0 - .5) * .8, y0 + .02), (x0 + (x0 - .5) * 1.1 + r.uniform(-.02, .02), y0 + r.uniform(.08, .20))], .0030)
    def moulin(T):
        T(cer(.47, .40, .23, 80), .010); T(cer(.47, .40, .205, 80), .005); T(cer(.47, .40, .030, 24), .009)
        for k in range(8):
            t = k * math.pi / 4 + .2; T([(.47 + .032 * math.cos(t), .40 + .032 * math.sin(t)), (.47 + .20 * math.cos(t), .40 + .20 * math.sin(t))], .005)
        t0, t1 = -.35, -2.75; T(cer(.47, .40, .300, 50, 1, t0, t1), .012); x, y = .47 + .300 * math.cos(t1), .40 + .300 * math.sin(t1); T([(x + .055, y - .035), (x, y), (x + .012, y - .064)], .012)      # the way it must go
        T(cer(.47, .40, .355, 50, 1, .5, 2.6), .006); x, y = .47 + .355 * math.cos(2.6), .40 + .355 * math.sin(2.6); T([(x - .01, y + .055), (x, y), (x + .05, y + .02)], .006)
        for d in (-.05, 0, .05):                                               # the other way, struck out
            T([(.40 + d, .705), (.52 + d, .795)], .010)
        T([(.19, .90), (.23, .845), (.27, .90), (.31, .845), (.35, .90), (.39, .845), (.43, .90), (.47, .845), (.51, .90), (.55, .845), (.59, .90), (.63, .845), (.67, .90), (.71, .845), (.75, .90)], .006); T([(.17, .915), (.77, .915)], .005)
        T(cer(.83, .20, .040, 30), .006); T(cer(.83, .20, .024, 24), .004)
    g1, g2 = enc(metier), enc(moulin); im = Image.new("L", (m, m), 0); d = ImageDraw.Draw(im); d.rounded_rectangle((m * .20, m * .16, m * .80, m * .36), 18, outline=255, width=6)
    for k in (.23, .28, .33):
        d.line((m * .26, m * k, m * .74, m * k), fill=150, width=3)
    et = np.asarray(im, np.float32) / 255; dans = ((x > .20) & (x < .80) & (y > .16) & (y < .36)).astype(np.float32); t = couv[:m, :m]; t = mix(t, rgb(196, 182, 148), dans * .9); t = mix(t, rgb(36, 40, 44), et * .8); F = __import__("PIL.ImageFont", fromlist=["x"]).load_default(74); im = Image.new("L", (m, m), 0); ImageDraw.Draw(im).text((m // 2, int(m * .56)), "CAHIER", font=F, anchor="mm", fill=255, stroke_width=1, stroke_fill=255); t = mix(t, rgb(24, 34, 38), np.asarray(im, np.float32) / 255 * .85); us = smooth(np.maximum(np.abs(x - .5), np.abs(y - .5)) + (b[:m, :m] - .5) * .06, .455, .50); t = mix(t, rgb(170, 160, 136), us * .7); C[:m, :m] = t
    t = couv[:m, m:]; im = Image.new("L", (m, m), 0); d = ImageDraw.Draw(im); d.rectangle((m * .12, m * .10, m * .88, m * .90), outline=255, width=4); q = __import__("PIL.ImageFont", fromlist=["x"]).load_default(25)
    for i in range(12):                                                        # multiplication tables, as on every notebook then
        cx, cy = i % 3, i // 3
        for j in range(1, 11):
            d.text((m * (.16 + cx * .245), m * (.125 + cy * .193 + j * .0162)), "%d x %d = %d" % (i + 1, j, (i + 1) * j), font=__import__("PIL.ImageFont", fromlist=["x"]).load_default(17), fill=235)
    t = mix(t, rgb(26, 36, 40), np.asarray(im, np.float32) / 255 * .75); C[:m, m:] = mix(t, rgb(170, 160, 136), us * .7)
    for q, g in ((0, g1), (1, g2)):
        t = pap[m:, q * m:(q + 1) * m]; t = mix(t, rgb(118, 128, 158), lg * .7); t = mix(t, rgb(150, 70, 66), np.exp(-((x - (.88 if q == 0 else .12)) / .0014) ** 2) * .5); t = mix(t, rgb(40, 28, 24), np.clip(g, 0, 1) * (.72 + .28 * b[:m, :m])); do = b[m:, q * m:(q + 1) * m]; t = mix(t, rgb(136, 98, 52), smooth(do, .74, .84) * .35 + smooth(np.maximum(np.abs(x - .5), np.abs(y - .5)), .42, .5) * .35); C[m:, q * m:(q + 1) * m] = t
    save("cahier_nna", C, f * .00003, .80, size=.50, ao_k=.2)


CHIFFRES = {"0": [[(.5, 0), (.12, .3), (.15, .8), (.5, 1), (.85, .75), (.85, .25), (.5, 0)]], "1": [[(.2, .28), (.55, 0), (.5, 1)]], "2": [[(.12, .22), (.45, 0), (.85, .2), (.7, .5), (.1, 1), (.9, .97)]], "5": [[(.85, .0), (.3, .04), (.2, .45), (.6, .4), (.88, .68), (.6, .98), (.12, .9)]], "9": [[(.82, .22), (.45, 0), (.15, .25), (.4, .5), (.8, .3), (.82, .15), (.72, .65), (.4, 1)]],
            "n": [[(.15, .45), (.2, 1)], [(.18, .6), (.5, .42), (.75, .55), (.8, 1)]], "o": [[(.5, .45), (.2, .7), (.5, 1), (.8, .72), (.5, .45)]], "v": [[(.12, .45), (.45, 1), (.85, .42)]], ".": [[(.4, .96), (.5, 1), (.5, .95)]], " ": []}


@mat(.18, "nouvelle matière : photographie datée (planche : image et dos)", 1024, True)
def tirage_date():
    """Small print with a deckle edge. Left half the picture, cut from the family portraits; right half the back, with a date in pencil."""
    n = 1024; m = n // 2; C = np.zeros((n, n, 3), np.float32); a, b, f = champ(n, 13171, 2.2, 1), champ(n, 13172, 1.7, 6), spectral(n, 13173, 1.0, 80); r = random.Random(13174); ph = Image.open(os.path.join(ROOT, "game/assets/textures/photo2.webp")).convert("L"); w, h = ph.size; ph = ph.crop((int(w * .06), int(h * .04), int(w * .94), int(h * .96))).resize((m - 72, n - 72), Image.LANCZOS); g = np.asarray(ph, np.float32) / 255
    bl = mix(rgb(206, 196, 170), rgb(184, 168, 132), a); C[:] = bl; t = mix(rgb(34, 28, 24), rgb(196, 184, 156), np.clip((g - g.min()) / (g.max() - g.min()), 0, 1) ** 1.1); C[36:n - 36, 36:m - 36] = t
    im = Image.new("L", (m * 2, n * 2), 0); d = ImageDraw.Draw(im); x = 0
    for k, txt in enumerate(("21 nov.", "1959")):
        x = .18
        for ch in txt:
            for tr in CHIFFRES[ch]:
                d.line([((x + q[0] * .078) * m * 2, (.40 + k * .13 - x * .05) * n * 2 + q[1] * .075 * n * 2) for q in main_levee(tr, r, .035)], fill=255, width=7, joint="curve")
            x += .105 if ch not in ". " else .055
    e = np.asarray(im.resize((m, n), Image.LANCZOS), np.float32) / 255; C[:, m:] = mix(C[:, m:], rgb(74, 70, 72), e * (.60 + .4 * b[:, m:])); C = C * (1 + f * .015)[..., None]; C = mix(C, rgb(128, 92, 50), smooth(b, .72, .80) * .28); pli = np.exp(-((grid(n)[1] - .62 - .006 * np.sin(grid(n)[0] * 9)) / .0016) ** 2); C = mix(C, rgb(214, 206, 184), pli * .6); save("tirage_date", C, -pli * .0002 + f * .00001, .34 + a * .1 + (grid(n)[0] > .5) * .4, size=.18, ao_k=.1)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
