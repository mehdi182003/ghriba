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
    E, R_, N_, O = 0, 1, 2, 3; tisse("couverture_laine", 13201, 400, 1.2, ((46, "uni", E), (3, "uni", N_), (4, "uni", E), (30, "uni", R_), (2, "uni", E), (10, "dents", 20), (2, "uni", E), (30, "uni", R_), (4, "uni", E), (3, "uni", N_), (52, "semis", 40), (3, "uni", N_), (8, "damier", 8), (3, "uni", N_), (6, "uni", E), (16, "uni", R_), (3, "uni", O), (40, "losanges", 50), (3, "uni", O), (16, "uni", R_), (6, "uni", E), (3, "uni", N_), (8, "damier", 8), (3, "uni", N_), (96, "uni", E)), (rgb(184, 166, 130), rgb(116, 38, 28), rgb(38, 31, 27), rgb(158, 108, 42)))


@mat(.80, "nouvelle matière : tapis tissé, fond brun (descente de lit)", 1024)
def tapis_brun():
    """Bedside rug: brown-black wool, rows of big lozenges in red and grey, trodden thin."""
    E, R_, N_, O = 0, 1, 2, 3; tisse("tapis_brun", 13221, 200, .80, ((6, "uni", N_), (4, "uni", R_), (46, "losanges", 50), (4, "uni", R_), (3, "uni", N_), (12, "dents", 10), (3, "uni", N_), (26, "semis", 20), (3, "uni", N_), (4, "uni", R_), (46, "losanges", 40), (4, "uni", R_), (3, "uni", N_), (12, "dents", 10), (3, "uni", N_), (21, "uni", R_)), (rgb(128, 116, 96), rgb(92, 38, 30), rgb(44, 34, 28), rgb(112, 78, 40)), 1024, .55)


def tisse(nom, seed, G, taille, bandes, couleurs, n=2048, use=.40):
    """Weft-faced cloth, G stitches across the tile: bands (height, kind, colour or period)."""
    j, i = np.mgrid[0:G, 0:G]; g = np.zeros((G, G), int); y = 0; ecru, rouge, noir, ocre = 0, 1, 2, 3; tri = lambda p: np.abs((i % p) - p / 2)
    for h, genre, p in bandes:
        m = (j >= y) & (j < y + h); t = j - y
        if genre == "uni": g[m] = p
        elif genre == "dents": g[m] = np.where(tri(p) * 2 * h / p > t, noir, ecru)[m]
        elif genre == "damier": g[m] = np.where(((i // 4) + (t // 4)) % 2 == 0, noir, ecru)[m]
        elif genre == "semis":
            q = np.abs((i + (t // 26) * (p // 2)) % p - p / 2) + np.abs(t % 26 - 13); g[m] = np.where(q < 3, rouge, np.where((q > 5) & (q < 8), noir, ecru))[m]
        elif genre == "losanges":
            q = tri(p) / (p / 2) + np.abs(t - h / 2) / (h / 2); g[m] = np.where(q < .28, ocre, np.where(q < .52, noir, np.where(q < .70, ecru, np.where(q < 1, rouge, noir))))[m]
        y += h
    u, v = grid(n); wx, wy = spectral(n, seed + 0, 2.4, 3, 30) * .0010, spectral(n, seed + 1, 2.4, 3, 30) * .0010; X, Y = (u + wx) * G, (v + wy) * G; I, J = np.floor(X).astype(int) % G, np.floor(Y).astype(int) % G; fx, fy = X % 1, Y % 1; k = g[J, I]
    h = np.sqrt(np.clip(1 - (2 * fy - 1) ** 2, 0, 1)) * (.55 + .45 * np.abs(np.sin((X + (J % 2) * .5) * np.pi))); fil = spectral(n, seed + 2, 1.0, 120, None, (.12, 1)); poil = brins(n, seed + 3, 5200, .012, .0006, .8); rl = np.random.default_rng(seed + 4).random((G, 4)).astype(np.float32); ton = .86 + .24 * rl[J, k]; a, b = champ(n, seed + 5, 2.2, 2), champ(n, seed + 6, 1.8, 6)
    P_ = np.stack(couleurs).reshape(4, 3); c = P_[k] * (ton * (.62 + .48 * h + fil * .05))[..., None]; c = mix(c, c * .5 + rgb(150, 126, 90) * .5, smooth(a, .4, .9) * use); c = mix(c, rgb(92, 68, 42), smooth(b, .70, .92) * .40); c = mix(c, rgb(196, 182, 152), np.clip(poil, 0, 1) * .30)
    save(nom, c, h * .0011 + fil * .00012 + np.clip(poil, 0, 1) * .0004, .95, size=taille, ao_k=.8)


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
    c = c * (1 + sat * .06 + f * .05)[..., None]; c = mix(c, rgb(92, 84, 72), smooth(a, .55, .95) * .20); c = (c * .70 + (c @ np.array([.3, .59, .11], np.float32))[..., None] * np.array([1.08, 1.0, .88], np.float32) * .30) * .80; save("amendil", c, sat * .00004 + f * .00003, .52 + a * .12, size=1.0, ao_k=.3)


@mat(.50, "nouvelle matière : carton gaufré (valise)", 1024)
def carton_valise():
    """Vulcanised cardboard embossed like leather, ox-blood brown, corners scuffed to the grey pulp."""
    n = 1024; d, i = voronoi(n, 5200, 13091, 2, wobble=.003); gr = np.clip((d[..., 1] - d[..., 0]) / .0052, 0, 1); a, b = champ(n, 13092, 2.3, 1), champ(n, 13093, 1.7, 5); f = spectral(n, 13094, 1.0, 60); c = mix(rgb(72, 44, 28), rgb(50, 30, 20), a) * (.70 + .34 * gr + f * .04)[..., None]; us = smooth(b + gr * .10, .68, .92); c = mix(c, rgb(116, 92, 68), us * .45); ta = smooth(champ(n, 13095, 2.2, 2), .60, .66) * .3; c = mix(c, rgb(44, 26, 18), ta); ray = np.clip(spectral(n, 13096, .6, 20, None, (.06, 1)) - 2.6, 0, 1); c = mix(c, rgb(166, 140, 108), ray * .7)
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
            d.line([(q * math.cos(a) * s + math.sin(q * 9 + a * 5) * s * .003, q * math.sin(a) * s) for q in np.linspace(0, l, 14)], fill=255, width=max(3, s // 420))
        for _ in range(26):                                                    # later threads, thrown across the old web
            a, b = r.uniform(0, 1.57), r.uniform(0, 1.57); q1, q2 = r.uniform(.1, .85), r.uniform(.1, .85); x1, y1 = pt(a, q1); x2, y2 = pt(b, q2); m = r.uniform(0, .05) * s; d.line([(x1 + (x2 - x1) * h, y1 + (y2 - y1) * h + m * 4 * h * (1 - h)) for h in np.linspace(0, 1, 12)], fill=r.randint(120, 230), width=max(2, s // 620))
        for t in range(30):
            q0 = .05 + t * .030 * (1 + t * .004)
            for k in range(len(A_) - 1):
                if r.random() < .10 + t * .012:
                    continue
                q1, q2 = q0 * r.uniform(.97, 1.03), q0 * r.uniform(.97, 1.03)
                if q1 > L[k] or q2 > L[k + 1]:
                    continue
                x1, y1 = pt(A_[k], q1); x2, y2 = pt(A_[k + 1], q2); c = .82; mx, my = (x1 + x2) / 2 * (.94 if r.random() < .8 else 1.06), (y1 + y2) / 2 * .94; d.line([((1 - h) ** 2 * x1 + 2 * h * (1 - h) * mx + h * h * x2, (1 - h) ** 2 * y1 + 2 * h * (1 - h) * my + h * h * y2) for h in np.linspace(0, 1, 9)], fill=r.randint(150, 255), width=max(2, s // r.choice((420, 560, 700))))
    w = dessin(n, f, 3); po = champ(n, 13142, 1.4, 14); fibre = .55 + .9 * champ(n, 13144, 1.0, 60); cot = (blur(w, 2.5) * smooth(po, .35, .75) * 3.0 + blur(w, 8) * smooth(champ(n, 13143, 1.7, 5), .48, .82) * 3.0) * fibre; al = np.clip(np.maximum(w * 1.9, cot), 0, 1); c = mix(rgb(158, 150, 136), rgb(108, 98, 84), po); save("toile_araignee", c, al * .0004, .95, size=1.0, ao_k=.1, alpha=al)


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
        T([(.468, .372), (.50, .371), (.532, .373)], .005, .0010)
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
                d.line([((x + q[0] * .078) * m * 2, (.40 + k * .13 - x * .05) * n * 2 + q[1] * .075 * n * 2) for q in main_levee(tr, r, .007)], fill=255, width=7, joint="curve")
            x += .105 if ch not in ". " else .055
    e = np.asarray(im.resize((m, n), Image.LANCZOS), np.float32) / 255; C[:, m:] = mix(C[:, m:], rgb(74, 70, 72), e * (.60 + .4 * b[:, m:])); C = C * (1 + f * .015)[..., None]; C = mix(C, rgb(128, 92, 50), smooth(b, .72, .80) * .28); pli = np.exp(-((grid(n)[1] - .62 - .006 * np.sin(grid(n)[0] * 9)) / .0016) ** 2); C = mix(C, rgb(214, 206, 184), pli * .6); save("tirage_date", C, -pli * .0002 + f * .00001, .34 + a * .1 + (grid(n)[0] > .5) * .4, size=.18, ao_k=.1)


GLACE = (.480, 1.436)                                          # visible part of the wardrobe mirror, laid in the middle of the sheet


@mat(1.5, "nouvelle matière : glace de l'armoire (posée une fois, au milieu)", 2048, True)
def glace_armoire():
    """Mirror covered for years: the silvering went at the edges and under the arch, brown lace round the spots, one long clear run in the middle. Dust did not get to it."""
    n = 2048; u, v = grid(n); x, y = (u - .5) * 1.5, (.5 - v) * 1.5; a, q = champ(n, 13401, 1.8, 4), champ(n, 13402, 1.0, 60); w, h = GLACE; top = h / 2 - .070 + .070 * np.clip(np.cos(np.clip(x / w, -.5, .5) * np.pi), 0, 1) ** .8; bord = np.minimum(np.minimum(w / 2 - np.abs(x), y + h / 2), top - y)
    e = .010 + .058 * smooth(a, .42, .86) + .030 * smooth(-y - .45, 0, .25); tain = smooth(e - bord + (q - .5) * .020, -.004, .006); d, i = voronoi(n, 900, 13403, 1, wobble=.004); r = np.random.default_rng(13404).random((900, 2)).astype(np.float32)[i]; pt = (r[..., 0] > .86 - .22 * smooth(a, .45, .8)) * (1 - smooth(d[..., 0], .0004 + .0030 * r[..., 1] ** 3, .0012 + .0046 * r[..., 1] ** 3)); t = np.clip(np.maximum(tain, pt), 0, 1); halo = np.clip(blur(t, 9) * 2.0 - t, 0, 1); cou = smooth(champ(n, 13405, 1.6, 9, None, (1, .03)), .74, .95) * smooth(champ(n, 13406, 2.0, 2), .45, .75); ray = np.clip(spectral(n, 13407, .5, 20, None, (.05, 1)) - 3.0, 0, 1)
    c = mix(np.broadcast_to(rgb(188, 187, 178), (n, n, 3)), rgb(128, 98, 62), halo * .75); c = mix(c, rgb(36, 28, 21), t * .92); c = mix(c, rgb(150, 140, 120), cou * .25); save("glace_armoire", c, -t * .00001, .035 + t * .42 + halo * .10 + cou * .16 + ray * .10, 1 - t * .92, size=1.5, ao_k=.05)


@mat(.52, "nouvelle matière : mains sur la glace (découpées par l'alpha, posées une fois)", 1024, True)
def mains_glace():
    """Two hands pressed on the mirror from the other side, wet, fingers too long; one slid down."""
    import mains
    from teryel import BONES
    from champ import _raster, F as F32
    n = 1024; R, f, uv, fs, J, wr, el = mains.source(); P, _, _, _ = mains.etirer(R, (J, wr, el), BONES); JT = {i: np.array(BONES["f%d0L" % i][0]) for i in range(4)}; T_ = np.zeros((n, n), np.float32); X, w = np.asarray(P), np.array(BONES["handL"][0]) if "handL" in BONES else np.asarray(wr)
    ax = (JT[0] + JT[3]) / 2 - w; ax = ax / np.linalg.norm(ax); co = JT[0] - JT[3]; co = co - ax * (co @ ax); co = co / np.linalg.norm(co); nz = np.cross(ax, co)
    def main(cx, cy, ang, miroir, force, glisse=0.0):
        q = X - w; x, y, z = q @ co * (-1 if miroir else 1), q @ ax, q @ nz; g = y > -.012; c, s = np.cos(ang), np.sin(ang); k = 1.0; U, V = cx + (x * c - y * s) * k / .52, 1 - cy - (x * s + y * c) * k / .52; ff = f[g[f].all(1)]; best = None
        for sg in (1, -1):
            zz = z * sg; o = np.argsort(zz[ff].mean(1)); fo = ff[o]; t = np.concatenate([np.stack([U, V], 1)[fo[:, [0, 1, 2]]], np.stack([U, V], 1)[fo[:, [0, 2, 3]]]]); a = np.concatenate([zz[fo[:, [0, 1, 2]]], zz[fo[:, [0, 2, 3]]]])[..., None]; k_ = np.argsort(a.mean((1, 2))); im, hit = _raster(t[k_].astype(np.float64), a[k_].astype(F32), n); best = (im[..., 0], hit) if sg == 1 else best
        im, hit = best; haut = blur(np.where(hit, im, 0), 14) / np.maximum(blur(hit.astype(np.float32), 14), 1e-3); m = np.where(hit, smooth(im - haut, -.0060, .0005), 0) * force
        if glisse:                                                             # smear downwards
            tr = m.copy(); p = int(glisse / .52 * n)
            for j in range(4, p, 4):
                tr = np.maximum(tr, np.roll(m, j, 0) * (.55 * (1 - j / p)) * (.4 + .6 * champ(n, 13411, 1.2, 40, None, (1, .05))))
            m = tr
        return m
    T_ = np.maximum(main(.27, .40, .16, False, 1.0), main(.73, .46, -.20, True, .9, .11)); g = champ(n, 13412, 1.0, 50); li = spectral(n, 13413, .6, 90); al = np.clip(blur(T_, 1.2) * (.45 + .55 * smooth(g, .25, .65)) * (1 + .10 * li), 0, 1) * .80; c = mix(rgb(148, 142, 128), rgb(112, 104, 90), g); save("mains_glace", c, al * .00010, .62, size=.52, ao_k=0, alpha=al)


def galons(nom, seed, taille, fond, lignes, brins=(520, 520), n=1024, fane=.35, clair=rgb(168, 150, 120)):
    """Plain cotton with braid sewn on it. lignes: (height in metres from the bottom, kind, colour, half width); kinds: zigzag, uni, points."""
    u, v = grid(n); x, y = u * taille, (1 - v) * taille; r = np.random.default_rng(seed); a, b = champ(n, seed + 1, 1.8, 3), champ(n, seed + 2, 1.1, 40); c = np.broadcast_to(np.asarray(fond, np.float32), (n, n, 3)).copy(); h = np.zeros((n, n), np.float32); tr = np.sin(x / taille * brins[0] * np.pi) ** 2; ch = np.sin(y / taille * brins[1] * np.pi) ** 2; h += (.5 * tr + .5 * ch) * .00012; c = c * (.86 + .20 * (tr * .5 + ch * .5))[..., None]
    c = mix(c, c * .62, smooth(b, .55, .95) * .35)
    for z, genre, coul, w in lignes:
        dy = y - z + .0010 * np.sin(x * 2 * np.pi / taille * 3 + z * 40) + .0006 * (champ(n, seed + 3, 1.3, 20, None, (1, .1)) - .5)
        if genre == "zigzag":
            p = taille / round(taille / (w * 5.2)); t = np.abs(((x / p) % 1) * 2 - 1) * 2 - 1; q = np.sin(np.clip(t * 1.25, -1, 1) * np.pi / 2) * w * 1.15; m = smooth(w * .78 - np.abs(dy - q), 0, taille / n * 1.4); bombe = np.clip(1 - (np.abs(dy - q) / (w * .80)) ** 2, 0, 1); stries = .5 + .5 * np.sin((x + (dy - q) * .7) / .0011 * np.pi)
        elif genre == "points":
            p = taille / round(taille / (w * 4)); q = np.hypot(((x / p) % 1 - .5) * p, dy); m = smooth(w - q, 0, taille / n * 1.4); bombe = np.clip(1 - (q / w) ** 2, 0, 1); stries = np.ones_like(x)
        else:
            m = smooth(w - np.abs(dy), 0, taille / n * 1.4); bombe = np.clip(1 - (np.abs(dy) / w) ** 4, 0, 1); stries = .5 + .5 * np.sin(x / .0014 * np.pi)
        om = blur(m, 3) * (1 - m); c = mix(c, c * .55, om * .7); c = mix(c, np.asarray(coul, np.float32) * (.72 + .40 * stries * bombe)[..., None], m); h = h + m * (.0005 * bombe + .00018 * stries)
    c = mix(c, clair, fane * (.25 + .75 * smooth(a, .3, .9)) * .55); c = mix(c, c * .58, smooth(champ(n, seed + 5, 2.0, 2), .62, .95) * .45); save(nom, c, h, .86 + .06 * b, size=taille, ao_k=.8, nk=1.0)


@mat(1.2, "nouvelle matière : robe de fête kabyle (galons en bas, uni en haut)", 1024)
def robe_fete():
    """The dress of her feast days: ochre cotton, rows of ric-rac in red, black and green on the skirt. The braid is in the lower half of the picture."""
    R, N_, V_, J = rgb(134, 24, 22), rgb(24, 20, 20), rgb(34, 82, 54), rgb(214, 150, 36); L = [(.022, "uni", N_, .007)]
    for k, z in enumerate((.060, .160, .285, .435)):
        L += [(z, "zigzag", R, .0062), (z + .022, "zigzag", N_, .0050), (z + .042, "zigzag", V_ if k % 2 else R, .0050)] + ([(z + .063, "points", J, .0042)] if k < 3 else [])
    galons("robe_fete", 13501, 1.2, rgb(178, 112, 34), L)


@mat(.80, "nouvelle matière : fouta rayée (tissu de hanches kabyle)", 1024)
def fouta_rayee():
    """Striped hip cloth, worn over the dress and folded away: red, black and yellow bands woven in."""
    R, N_, J, B = rgb(126, 26, 22), rgb(26, 21, 20), rgb(196, 134, 34), rgb(186, 170, 138); L, z, r = [], .012, np.random.default_rng(5)
    for k in range(8):
        L += [(z + .010, "uni", N_, .010), (z + .0265, "uni", J, .0050), (z + .0390, "uni", N_, .0045), (z + .0560, "uni", B, .0022), (z + .0620, "uni", N_, .0016), (z + .0790, "uni", J, .0020)]; z += .10
    galons("fouta_rayee", 13521, .80, R, L, (360, 640), fane=.25)


@mat(.60, "nouvelle matière : émail brun (poêle à mazout)", 1024)
def email_brun():
    from textures_cuisine import email
    email("email_brun", rgb(74, 44, 28), rgb(58, 34, 22), 13601, .60, .86, rgb(92, 60, 40))


@mat(.50, "nouvelle matière : tôle noire (tuyau de poêle)", 1024)
def tole_noire():
    """Blued stovepipe: heat tints in rings, soot, rust breaking through in freckles and runs."""
    n = N; a, b, q = champ(n, 13701, 2.2, 2), champ(n, 13702, 1.5, 12), spectral(n, 13703, .8, 60); an = champ(n, 13704, 2.0, 3, None, (.08, 1)); r = smooth(champ(n, 13705, 1.6, 10), .66, .84) * smooth(a, .35, .8); co = smooth(champ(n, 13706, 1.5, 14, None, (1, .06)), .78, .95) * .6; ro = np.clip(r + co * .6, 0, 1)
    c = mix(rgb(40, 41, 45), rgb(58, 54, 52), a) * (1 + q * .05)[..., None]; c = mix(c, rgb(66, 58, 74), smooth(an, .55, .8) * .35); c = mix(c, rgb(24, 22, 21), smooth(b, .6, .9) * .5); c = mix(c, mix(rgb(104, 54, 28), rgb(64, 36, 24), b), ro * .9); save("tole_noire", c, ro * .00012 + q * .00002, .42 + a * .14 + ro * .36, 1 - ro * .85, size=.50, ao_k=.4)


PAPIERS = {"cadran": (0, 0, 640, 640), "serenol": (660, 0, 640, 300), "coraline": (660, 320, 640, 300), "jasmin": (1320, 0, 360, 480), "fleur": (1320, 500, 500, 400), "avion": (0, 660, 900, 600), "avion_dos": (920, 920, 900, 600), "henne": (0, 1280, 520, 700), "ordonnance": (540, 1540, 380, 500), "kraft": (1000, 1560, 1000, 460), "or": (1700, 0, 340, 480)}      # x, y, w, h in the 2048 px sheet, y down


@mat(1.0, "nouvelle matière : papiers, étiquettes et cadran (planche)", 2048, True)
def papiers_chambre():
    """Sheet of small printed things: dial of the alarm clock, medicine boxes, labels, airmail envelopes, henna packet, prescription. Every brand is invented."""
    n = 2048; from PIL import ImageFont; F = lambda k: ImageFont.load_default(k); im = Image.new("RGB", (n, n), (176, 156, 118)); d = ImageDraw.Draw(im); r = random.Random(13301); BASE = {"é": ("e", 1), "É": ("E", 1), "î": ("i", 0), "à": ("a", -1)}
    def T(x, y, t, k, col, a="mm", g=0):
        """The built-in font has no accents: they are drawn by hand over the plain letters."""
        nu = "".join(BASE.get(c, (c,))[0] for c in t); f = F(k); d.text((x, y), nu, font=f, anchor=a, fill=col, stroke_width=g, stroke_fill=col); l = d.textlength(nu, font=f); x0 = x - (l / 2 if a[0] == "m" else l if a[0] == "r" else 0)
        for i, c in enumerate(t):
            if c in BASE:
                b, sens = BASE[c]; cx_ = x0 + d.textlength(nu[:i], font=f) + d.textlength(b, font=f) / 2; h = k * (.44 if b.isupper() else .34); e = max(2, int(k * .075) + g); q = k * .11
                d.line([(cx_ - q, y - h - q * .8), (cx_, y - h - q * 2.0), (cx_ + q, y - h - q * .8)] if sens == 0 else [(cx_ - q * .6 * sens, y - h - q * .3), (cx_ + q * .9 * sens, y - h - q * 1.7)], fill=col, width=e, joint="curve")
    x, y, w, h = PAPIERS["cadran"]; cx, cy = x + w / 2, y + h / 2; d.rectangle((x, y, x + w, y + h), fill=(196, 184, 152)); d.ellipse((cx - 300, cy - 300, cx + 300, cy + 300), fill=(208, 197, 166)); nr, lum = (30, 27, 24), (150, 164, 112)
    for i in range(60):
        a = i * math.pi / 30; r0 = 262 if i % 5 else 246; d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + 280 * math.sin(a), cy - 280 * math.cos(a)), fill=nr, width=4 if i % 5 else 11)
    for i in range(1, 13):
        a = i * math.pi / 6; T(cx + 200 * math.sin(a), cy - 200 * math.cos(a), str(i), 66, nr, g=1); q = 292; d.ellipse((cx + q * math.sin(a) - 7, cy - q * math.cos(a) - 7, cx + q * math.sin(a) + 7, cy - q * math.cos(a) + 7), fill=lum)
    d.ellipse((cx - 283, cy - 283, cx + 283, cy + 283), outline=nr, width=3); T(cx, cy - 92, "AZUR", 34, nr); T(cx, cy + 92, "2 RUBIS", 20, nr)
    x, y, w, h = PAPIERS["serenol"]; d.rectangle((x, y, x + w, y + h), fill=(212, 204, 184)); d.rectangle((x, y, x + 150, y + h), fill=(46, 88, 108)); d.rectangle((x + 150, y + h - 46, x + w, y + h), fill=(46, 88, 108)); T(x + 390, y + 96, "SÉRÉNOL", 82, (30, 56, 72), g=2); T(x + 390, y + 168, "comprimés sécables", 32, (60, 60, 58)); T(x + 390, y + 214, "boîte de 30", 26, (60, 60, 58)); d.ellipse((x + 40, y + 114, x + 112, y + 186), outline=(212, 204, 184), width=7); d.line((x + 40, y + 150, x + 112, y + 150), fill=(212, 204, 184), width=7)
    x, y, w, h = PAPIERS["coraline"]; d.rectangle((x, y, x + w, y + h), fill=(208, 194, 162)); d.rectangle((x, y + 40, x + w, y + 66), fill=(142, 48, 38)); d.rectangle((x, y + h - 66, x + w, y + h - 40), fill=(142, 48, 38)); T(x + w / 2, y + 126, "CORALINE", 84, (112, 34, 28), g=2); T(x + w / 2, y + 194, "gouttes pour le coeur", 32, (70, 52, 42))
    x, y, w, h = PAPIERS["jasmin"]; d.rectangle((x, y, x + w, y + h), fill=(34, 48, 40)); d.rectangle((x + 16, y + 16, x + w - 16, y + h - 16), outline=(186, 152, 78), width=5); T(x + w / 2, y + 296, "Jasmin", 78, (196, 164, 92)); T(x + w / 2, y + 366, "de nuit", 48, (196, 164, 92)); T(x + w / 2, y + 426, "EXTRAIT", 24, (196, 164, 92))
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2; px, py = x + w / 2 + 56 * math.cos(a), y + 142 + 56 * math.sin(a); d.ellipse((px - 34, py - 34, px + 34, py + 34), fill=(206, 198, 170), outline=(34, 48, 40), width=4)
    d.ellipse((x + w / 2 - 18, y + 124, x + w / 2 + 18, y + 160), fill=(186, 152, 78))
    x, y, w, h = PAPIERS["fleur"]; d.rectangle((x, y, x + w, y + h), fill=(204, 188, 150)); d.rounded_rectangle((x + 14, y + 14, x + w - 14, y + h - 14), 24, outline=(48, 82, 62), width=6); T(x + w / 2, y + 92, "EAU DE", 40, (48, 82, 62)); T(x + w / 2, y + 160, "FLEUR", 84, (168, 92, 34), g=2); T(x + w / 2, y + 240, "D'ORANGER", 62, (168, 92, 34), g=1); T(x + w / 2, y + 324, "distillée à la main", 30, (60, 56, 48))
    x, y, w, h = PAPIERS["avion"]; d.rectangle((x, y, x + w, y + h), fill=(196, 194, 180))
    for q in ("avion", "avion_dos"):                                           # striped edge of an airmail envelope
        x, y, w, h = PAPIERS[q]; d.rectangle((x, y, x + w, y + h), fill=(196, 194, 180)); L = [(x + k, y, 1, 0) for k in range(0, w, 44)] + [(x + k, y + h - 20, 1, 0) for k in range(0, w, 44)]
        for i, (a, b, _, _) in enumerate(L):
            d.polygon([(a, b), (min(a + 22, x + w), b), (min(a + 12, x + w), b + 20), (max(a - 10, x), b + 20)], fill=((52, 74, 122), (148, 48, 42))[i % 2])
        for i, k in enumerate(range(20, h - 20, 44)):
            for a in (x, x + w - 20):
                d.polygon([(a, y + k + 10), (a + 20, y + k), (a + 20, y + k + 22), (a, y + k + 32)], fill=((52, 74, 122), (148, 48, 42))[i % 2])
    x, y, w, h = PAPIERS["avion"]; encre = (42, 46, 84); T(x + 150, y + 80, "PAR AVION", 36, (52, 74, 122), g=1); d.rectangle((x + w - 190, y + 46, x + w - 60, y + 210), fill=(168, 120, 92)); d.rectangle((x + w - 180, y + 56, x + w - 70, y + 200), fill=(96, 118, 104)); d.polygon([(x + w - 176, y + 196), (x + w - 130, y + 104), (x + w - 74, y + 196)], fill=(192, 176, 136)); T(x + w - 125, y + 82, "1,40", 24, (214, 204, 176))
    for q in (62, 74):
        d.ellipse((x + w - 262 - q, y + 150 - q, x + w - 262 + q, y + 150 + q), outline=(48, 44, 44), width=4)
    for k in range(4):
        d.line([(x + w - 190 + t * 6, y + 118 + k * 20 + 6 * math.sin(t * .5)) for t in range(24)], fill=(48, 44, 44), width=4)
    def cursive(x0, y0, l, k):                                                 # an address nobody can read any more: loops, no words
        p = []; t = 0; mots = []
        while t < l:
            m = r.uniform(60, 150); hs = [r.choice((.5, .5, .5, 1.2, -.7)) for _ in range(int(m / 13))]; mots.append([(x0 + t + i * 13 + dx, y0 - k * q) for i, z in enumerate(hs) for dx, q in ((0, 0), (5, z * 1.0), (9, z * .5), (12, 0))]); t += m + 26
        for q in mots:
            d.line(q, fill=encre, width=5, joint="curve")
    for i, l in enumerate((420, 360, 440, 300)):
        cursive(x + 250, y + 300 + i * 72, l, 30)
    x, y, w, h = PAPIERS["avion_dos"]; d.line([(x + 20, y + 20), (x + w / 2, y + h * .56), (x + w - 20, y + 20)], fill=(150, 146, 130), width=5); d.line([(x + 24, y + 26), (x + w / 2, y + h * .57), (x + w - 24, y + 26)], fill=(216, 212, 198), width=3); cursive(x + 210, y + 470, 440, 24)
    x, y, w, h = PAPIERS["henne"]; d.rectangle((x, y, x + w, y + h), fill=(166, 144, 96)); d.rectangle((x + 22, y + 22, x + w - 22, y + h - 22), outline=(70, 84, 46), width=8); T(x + w / 2, y + 150, "HENNÉ", 120, (76, 92, 44), g=3); T(x + w / 2, y + 560, "feuilles pilées", 44, (104, 60, 30)); T(x + w / 2, y + 624, "100 g", 40, (104, 60, 30)); px, py = x + w / 2, y + 380
    d.ellipse((px - 66, py - 40, px + 66, py + 96), fill=(118, 58, 28))        # an open hand
    for a, l in ((-.42, 116), (-.14, 138), (.12, 136), (.38, 116), (1.12, 104)):
        qx, qy = px + 34 * math.sin(a) * 1.4, py + 10; d.line((qx, qy, qx + l * math.sin(a), qy - l * math.cos(a)), fill=(118, 58, 28), width=30); d.ellipse((qx + l * math.sin(a) - 15, qy - l * math.cos(a) - 15, qx + l * math.sin(a) + 15, qy - l * math.cos(a) + 15), fill=(118, 58, 28))
    x, y, w, h = PAPIERS["ordonnance"]; d.rectangle((x, y, x + w, y + h), fill=(208, 202, 184)); T(x + 26, y + 40, "DISPENSAIRE", 26, (40, 50, 80), "lm", 1); T(x + 26, y + 70, "médecine générale", 17, (40, 50, 80), "lm"); d.line((x + 20, y + 94, x + w - 20, y + 94), fill=(40, 50, 80), width=2); T(x + w - 24, y + 122, "le 12/11/89", 20, encre, "rm")
    for i, l in enumerate((150, 230, 190, 60, 210, 150)):
        cursive(x + 40, y + 190 + i * 42, l, 16)
    d.ellipse((x + 210, y + 400, x + 330, y + 470), outline=(86, 62, 118), width=4); x, y, w, h = PAPIERS["kraft"]; d.rectangle((x, y, x + w, y + h), fill=(150, 118, 76)); x, y, w, h = PAPIERS["or"]; d.rectangle((x, y, x + w, y + h), fill=(150, 116, 52))
    c = np.asarray(im, np.float32) / 255
    a, b, f = champ(n, 13302, 2.0, 5), champ(n, 13303, 1.7, 14), spectral(n, 13304, .9, 80); c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(150, 118, 70), .16 + smooth(a, .5, .95) * .25); c = mix(c, rgb(84, 62, 38), smooth(b, .74, .92) * .30); save("papiers_chambre", c, f * .00002, .62 + a * .15, size=1.0, ao_k=.1)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
