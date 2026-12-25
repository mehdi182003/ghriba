"""Materials of the clues that Unreal asked for: steam on the kitchen window and on the washroom mirror, wiped by a finger. Same conventions as textures_maison.py.

`python pipeline/textures_enigmes.py [name ...]`
"""
from textures_source import *
import arabe

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def brume(n, s, px):
    """Steam: how thick, and the beads that make it. px: pixels per metre."""
    a, b, f = champ(n, s, 2.0, 1, 5), champ(n, s + 1, 1.6, 5, 22), champ(n, s + 2, .6, 90); u, v = grid(n); d = .70 + .34 * (a - .5) + .30 * (b - .5) + .22 * (f - .5); r = np.random.default_rng(s + 3); h = np.zeros((n, n), np.float32)
    for k in range(2600):                                                      # beads, a few grown big
        R_ = min(.0021, r.gamma(1.5, .00034)) * px; semer(h, r.integers(n), r.integers(n), R_, .5)
    return d, h, f


def semer(h, cx, cy, R_, k):
    """One bead of radius R_ pixels, wrapped around the edges."""
    q = int(R_) + 2; n = len(h); y, x = np.mgrid[-q:q + 1, -q:q + 1]; z = np.sqrt(np.clip(1 - (x * x + y * y) / max(R_, .6) ** 2, 0, 1)) * k * min(1, R_ / 3.0); iy, ix = (cy + y) % n, (cx + x) % n; h[iy, ix] = np.maximum(h[iy, ix], z)


def essuyer(d, h, m, s, px, coule=26):
    """A finger went over it: clear glass, a rim of water pushed aside, drops that gathered under the strokes and ran."""
    n = len(d); r = np.random.default_rng(s); bord = np.clip(blur(m, .0016 * px) * 2, 0, 1) * (1 - smooth(m, .15, .55)); net = smooth(m, .30, .70); traine = np.zeros((n, n), np.float32); goutte = np.zeros((n, n), np.float32); bas = np.argwhere((m[:-3] > .6) & (m[3:] < .4))
    for y, x in bas[r.choice(len(bas), min(coule, len(bas)), replace=False)]:
        L = int(min(.24, r.gamma(1.5, .050)) * px); q = r.uniform(.0010, .0021) * px; X = np.cumsum(blur(r.normal(0, 1, (L + 1, 1)).astype(np.float32), 1)[:, 0]) * .16 if L else np.zeros(1)
        for t in range(L):
            yy = y + t
            if yy < n - 2:
                c = x + X[t]; w = q * (1 - .25 * t / L); i = np.arange(max(0, int(c - w - 1)), min(n, int(c + w + 2))); traine[yy, i] = np.maximum(traine[yy, i], np.clip(w + .5 - np.abs(i - c), 0, 1))
        if y + L < n - 6:
            semer(goutte, int(x + X[L - 1 if L else 0]) % n, y + L, q * 1.5, 1.0)
    clair = np.clip(net + blur(traine, .7) * .92, 0, 1); film = .05 + .22 * smooth(champ(n, s + 5, 1.3, 30, 200), .52, .85) + .10 * champ(n, s + 6, 1.6, 6); d = d * (1 - clair) + clair * film * (1 - .6 * blur(traine, .7)) + bord * .10 * (1 - clair); return d, np.maximum(np.maximum(h * (1 - clair), goutte), bord * .30 + traine * .12), goutte


def rendre_buee(nom, d, h, f, g, taille, bords=.0):
    al = np.clip(d, 0, .96) * .74; al = np.maximum(al, g * .30); n = len(al)
    if bords:                                                                  # clearer along the frame, where the glass is colder and the water runs
        u, v = grid(n); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); al = al * (.35 + .65 * smooth(e + (f - .5) * .02, 0, bords)); al[:3] = al[-3:] = 0; al[:, :3] = al[:, -3:] = 0
    C = mix(rgb(176, 182, 184), rgb(204, 208, 208), f) * (1 - .25 * np.clip(h, 0, 1))[..., None]; save(nom, C, h * .0009, np.where(h > .25, .08, .46 + .10 * f).astype(np.float32), size=taille, ao_k=0, etaler=.02, alpha=np.clip(al, 0, 1))


@mat(.40, "nouvelle matière : buée sur une vitre (alpha progressif : translucide ou Decal, à faire monter en fondu)", 1024)
def buee_vitre():
    d, h, f = brume(1024, 19100, 1024 / .40); rendre_buee("buee_vitre", d, h, f, np.zeros_like(h), .40)


def doigt(n, traits_, px, s, w=.0105):
    """Strokes of a wet finger: [(points in metres, y down)], the width gives a little."""
    im = Image.new("L", (n * 2, n * 2), 0); D_ = ImageDraw.Draw(im); r = np.random.default_rng(s)
    for T in traits_:
        P = np.array(spline_([(x, y, 0) for x, y in T]))[:, :2] if len(T) > 2 else np.array(T); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], max(2, int(L[-1] / .0006))); X, Y = np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1]); p1, p2 = r.uniform(0, 6.28, 2)
        q = w / 2 * (1 + .10 * np.sin(t * 90 + p1) + .07 * np.sin(t * 210 + p2)); X, Y = X + .0011 * np.sin(t * 130 + p2), Y + .0010 * np.sin(t * 95 + p1)
        for x, y, e in zip(X * px * 2, Y * px * 2, q * px * 2):
            D_.ellipse((x - e, y - e, x + e, y + e), fill=255)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def spline_(P, k=10):
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k):
            t = i / k; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]


@mat(1.0, "nouvelle matière : buée de la fenêtre de la cuisine, « regarde derrière le drap » écrit au doigt en arabe (dessin unique ; translucide ou Decal, en fondu)", 1024, True)
def buee_cuisine():
    n = 1024; l, H = VITRE; d, h, f = brume(n, 19200, n / l); W = Image.new("L", (int(l * 4000), int(H * 4000)), 0); y = 0
    K = 4000
    for t, yy, hh, x, k in (("شوفي", .145, .062, .235, 3), ("ورا", .275, .066, .285, 4), ("الإزار", .415, .070, .185, 5)):      # in a hurry, going down to the left
        arabe.poser(ImageDraw.Draw(W), t, x * K, yy * K, hh * K, gras=.0100 / (hh / 3.2), carre=False, tremble=.16, graine=k, tire=.3)
    m = np.asarray(W.resize((n, n), Image.LANCZOS), np.float32) / 255; d, h, g = essuyer(d, h, m, 19210, n / l, 30); rendre_buee("buee_cuisine", d, h, f, g, .44, .03)


VITRE, GLACE = (.400, .492), (.430, .600)                                      # lower pane of the kitchen window, mirror of the washroom: width, height


@mat(1.0, "nouvelle matière : buée du miroir de la salle d'eau, dessin au doigt : la baignoire, ce qui en sort, un bracelet coupé en deux (dessin unique ; translucide ou Decal, en fondu)", 1024, True)
def buee_miroir():
    n = 1024; l, H = GLACE; px = n / l; d, h, f = brume(n, 19300, px); A = np.linspace
    bain = [[(.085, .215), (.082, .235), (.098, .300), (.150, .325), (.250, .327), (.318, .305), (.345, .240), (.350, .208)], [(.068, .213), (.150, .209), (.250, .212), (.368, .204)], [(.125, .322), (.112, .350), (.098, .352)], [(.300, .318), (.315, .345), (.330, .346)]]
    cheveux = [[(.150, .318), (.147, .360), (.128, .392), (.150, .425), (.196, .432), (.222, .455)], [(.158, .320), (.160, .365), (.146, .395), (.166, .418), (.200, .424)]]
    brac = [[(.262 + .042 * math.cos(a), .470 + .042 * math.sin(a)) for a in A(1.75, 4.45, 12)], [(.282 + .042 * math.cos(a), .470 + .042 * math.sin(a)) for a in A(-1.35, 1.35, 12)]]; points = [[(.262 + .066 * math.cos(a), .470 + .066 * math.sin(a)), (.2625 + .067 * math.cos(a), .4705 + .067 * math.sin(a))] for a in (2.3, 3.1, 3.9)]
    m = doigt(n, [[(x * n / px / l, y / H * l * n / px / l) for x, y in T] for T in bain + cheveux + brac + points], px, 19311, .0100); d, h, g = essuyer(d, h, m, 19310, px, 22); rendre_buee("buee_miroir", d, h, f, g, .5, .025)


@mat(.05, "nouvelle matière : toron d'alfa (feuilles d'alfa entières, V le long du toron)", 1024)
def toron_alfa():
    """One strand of esparto rope: whole rolled leaves side by side, V along the strand; each its own straw, some split, some broken off short."""
    from scipy.ndimage import gaussian_filter
    n = 1024; u, v = grid(n); r = np.random.default_rng(19401); strie = lambda g, a, b: norm01(gaussian_filter(np.random.default_rng(g).normal(0, 1, (n, n)), (a, b), mode="wrap").astype(np.float32)); s1, s2, s3 = strie(19402, 90, 1.0), strie(19403, 160, 2.6), strie(19406, 40, 6)
    c = np.zeros((n, n, 3), np.float32) + rgb(34, 25, 16); h = np.zeros((n, n), np.float32); T = [(172, 146, 98), (150, 122, 78), (188, 164, 116), (126, 100, 62), (142, 128, 88), (104, 82, 52)]; pr = (.26, .24, .16, .14, .13, .07)
    for k in range(74):                                                        # leaves laid one over the other, nearly parallel, each tapering to its point
        x0, y0, L, la, pe = r.uniform(), r.uniform(), r.uniform(.55, .98), r.uniform(.016, .036), r.normal(0, .030); q = (v - y0) % 1; t = q / L; ax = x0 + pe * (t - .5) + .006 * np.sin(6.28 * (q * r.uniform(.6, 1.4) + r.uniform())); d = ((u - ax + .5) % 1 - .5); w = la * np.clip(1 - np.clip(t - .55, 0, 1) / .45, 0, 1) ** .7 * smooth(t, 0, .004); m = (t < 1) & (np.abs(d) < w); z = np.sqrt(np.clip(1 - (d / np.maximum(w, 1e-5)) ** 2, 0, 1)); hh = k / 74 * .55 + .45 * z + .05 * (s1 - .5); m &= hh > h - .06
        col = rgb(*T[r.choice(6, p=pr)]) * r.uniform(.86, 1.08); f = np.exp(-((d / np.maximum(w, 1e-5) - r.uniform(-.3, .3)) / .10) ** 2) * (r.random() < .5); c[m] = (col * (.50 + .52 * z ** .6 - .20 * f)[..., None])[m]; h[m] = (hh - .10 * f)[m]; omb = (t < 1) & (np.abs(d) >= w) & (np.abs(d) < w + .005); c[omb] *= .72
    a, b = champ(n, 19404, 2.0, 1, 5), champ(n, 19405, 1.6, 6, 24); c = c * (.66 + .62 * s1)[..., None] * (.78 + .40 * s2)[..., None] * (.88 + .22 * a)[..., None]; c = mix(c, rgb(66, 50, 34), smooth(b * .6 + s3 * .4, .56, .84) * .35); save("toron_alfa", c, h * .00075 + s1 * .00022 + s2 * .00010, np.clip(.86 - .20 * s2 * h + .06 * b, .3, .95), size=.05, ao_k=.9)


@mat(.20, "nouvelle matière : grain noyé (orge pourrie, trempée, peau de moisissure)", 1024)
def orge_noyee():
    """Barley under and at the edge of black water: swollen, brown-black, glued by a grey skin with colonies of mould."""
    n = 1024; from textures_sous_sol import epis
    c, h, i, al = epis(n, 19451, 9000, .20, ((rgb(74, 52, 30), .40), (rgb(94, 70, 42), .22), (rgb(52, 37, 23), .24), (rgb(30, 23, 16), .14))); c = np.where((i == 0)[..., None], rgb(15, 11, 8), c); a, b, f = champ(n, 19452, 2.0, 1), champ(n, 19453, 1.7, 5), champ(n, 19454, .9, 40); d, k = voronoi(n, 46, 19455, 2, wobble=.02); e = d[..., 0] * n ** 0
    peau = smooth(a * .7 + b * .3, .50, .74); col = np.clip(1 - e / .034, 0, 1) * smooth(b, .52, .80); c = c * (.72 + .5 * a)[..., None]; c = mix(c, rgb(70, 68, 56), peau * (.25 + .45 * f)); c = mix(c, mix(rgb(92, 104, 86), rgb(172, 172, 156), smooth(col, .25, .7)), smooth(col, .02, .30) * (.45 + .5 * f)); save("orge_noyee", c, h * (1 - .55 * peau) + col * .0012 + peau * .0004 * f, np.clip(.26 + .30 * peau * f + .42 * smooth(col, .05, .3) + .06 * b, .12, .95), size=.20, ao_k=1.0)


VOILE_L, VOILE_H, VOILE_AV = 1.90, 2.50, 1.16                                   # the bride's veil (mariee.voile): width, length, length in front of the crown


@mat(2.50, "nouvelle matière : voile porté par la mariée, mousseline trempée (posé une fois, U = largeur, V = longueur, bas de l'image = devant ; l'alpha est une transparence)", 2048, True)
def voile_noye():
    """The veil she wears: muslin that has been under water for thirty years. Whiter on the crown, brown and green towards the edge, the border still embroidered, threads gone, small tears."""
    from scipy.ndimage import gaussian_filter
    n = 2048; s = 19500; u, v = grid(n); X, Y = (u - .5) * VOILE_L, (1 - v) * VOILE_H - VOILE_AV; a, b, f, g_ = champ(n, s, 2.2, 1), champ(n, s + 1, 1.7, 7), spectral(n, s + 2, 1.0, 90), champ(n, s + 3, 1.5, 22); e = np.minimum(np.minimum(X + VOILE_L / 2, VOILE_L / 2 - X), np.minimum(Y + VOILE_AV, VOILE_H - VOILE_AV - Y)); ray = np.hypot(X, Y)
    r = np.random.default_rng(s + 4); ch, tr = (norm01(gaussian_filter(r.normal(0, 1, (n, n)), q, mode="wrap").astype(np.float32)) for q in ((30, .55), (.55, 30))); tis = .5 * ch + .5 * tr; c = mix(rgb(206, 200, 182), rgb(176, 168, 146), a * .6 + b * .4) * (.93 + .11 * tis)[..., None]; al = .40 + .20 * (tis - .5) + .10 * (b - .5) + .05 * f; h = tis * .00022
    ourlet = 1 - smooth(e, .009, .012); per = .092; m = np.where(np.minimum(X + VOILE_L / 2, VOILE_L / 2 - X) < np.minimum(Y + VOILE_AV, VOILE_H - VOILE_AV - Y), Y, X); z = (m / per) % 1 - .5; t = (e - .062) / .036; los = 1 - smooth(np.abs(z) * 2 + np.abs(t), .86, .94); vide = smooth(np.abs(z) * 2 + np.abs(t), .44, .52); fl = np.clip(los * vide + (1 - smooth(np.hypot(z / .15, t / .30), .8, 1.0)), 0, 1); r1 = np.maximum.reduce([np.exp(-((e - q) / .0022) ** 2) for q in (.020, .104, .111)]); zi = np.abs(((m / .023) % 1) - .5) * 2; zig = np.exp(-(((e - .122) - zi * .010) / .0022) ** 2)
    k = .165; gu, gv = (X / k + .5 * (np.floor(Y / k) % 2)) % 1 - .5, (Y / k) % 1 - .5; rr, th = np.hypot(gu, gv) * k, np.arctan2(gv, gu); sem = (1 - smooth(rr, .0110 * (.5 + .5 * np.abs(np.cos(th * 2.5))), .0128 * (.5 + .5 * np.abs(np.cos(th * 2.5))))) * (e > .15); br = np.clip(np.maximum.reduce([fl, r1, zig, sem * .55]), 0, 1) * smooth(champ(n, s + 5, 1.4, 14), .12, .32); fil_ = .5 + .5 * np.sin((X + Y) * 2 * np.pi * 150)
    al = np.maximum(al, np.maximum(ourlet * .90, br * .95)); c = mix(c, mix(rgb(190, 182, 158), rgb(146, 136, 110), fil_), br * .85); h = h + br * (.0007 + fil_ * .0002) + ourlet * .0005
    sale = smooth((ray - .55) / 1.15 + (a - .5) * .45 + (b - .5) * .20, .10, 1.0); au = sum(np.exp(-((sale - q) / .014) ** 2) * w for q, w in ((.34, .7), (.62, .5), (.80, .6))); c = mix(c, rgb(128, 112, 74), sale * .58); c = mix(c, rgb(70, 78, 42), smooth(sale + .3 * (g_ - .5), .74, 1.1) * .60); c = mix(c, rgb(98, 78, 48), np.clip(au, 0, 1) * .45); al = al + sale * .14 + au * .08
    tache = smooth(champ(n, s + 6, 1.7, 9) * .7 + g_ * .3, .66, .82); c = mix(c, rgb(104, 88, 60), tache * .35); us = champ(n, s + 7, 2.6, 6, 40) + .05 * (g_ - .5); q_ = np.quantile(us, .9965); us = us - q_ + .89; loin_ = smooth(np.abs(X), .30, .42); trou = smooth(us, .886, .894) * smooth(ray, .45, .8) * loin_; bord = np.exp(-((us - .872) / .016) ** 2) * smooth(ray, .45, .8) * loin_; c = mix(c, rgb(84, 70, 48), bord * .5); al = np.where(trou > .5, 0, np.clip(al, .30, 1)); al = np.minimum(al, 1 - trou)
    ax = VOILE_H / VOILE_L; save("voile_noye", c, h, np.clip(.34 + .16 * (1 - tis) + .16 * sale * g_ - br * .10, .12, .9), size=2.2, ao_k=.25, alpha=np.clip(al, 0, 1))


def relire(nom, canal="albedo"):
    """A map already painted, back in linear values."""
    from PIL import Image
    x = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game/assets/textures/%s_%s.webp" % (nom, canal))).convert("RGB"), np.float32) / 255; return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32) if canal == "albedo" else x


@mat(1.2, "nouvelle matière : robe de la mariée, robe de fête trempée (V = 0 à l'ourlet)", 1024)
def robe_noyee():
    """The feast dress, soaked: colours gone dark, mud and silt climbing from the hem in uneven rings, threads of weed."""
    n = 1024; s = 19550; u, v = grid(n); z = 1 - v; c = relire("robe_fete"); o = relire("robe_fete", "orm"); a, b, f = champ(n, s, 2.1, 1), champ(n, s + 1, 1.6, 8), spectral(n, s + 2, 1.0, 60); lum = c.mean(-1, keepdims=True); c = (lum * .30 + c * .70) * (.62 + .22 * a)[..., None]
    boue = smooth(.42 - z + (a - .5) * .30 + (b - .5) * .10, 0, .42) * smooth(z, -1, 0); au = sum(np.exp(-((boue - q) / .02) ** 2) for q in (.30, .58)); c = mix(c, rgb(58, 46, 30), boue * .72); c = mix(c, rgb(40, 46, 24), smooth(boue + .3 * (b - .5), .72, 1.05) * .55); c = mix(c, rgb(34, 26, 17), np.clip(au, 0, 1) * .5)
    save("robe_noyee", c, lum[..., 0] * .0006 + f * .00008 + boue * b * .0006, np.clip(.30 + .10 * b + .22 * boue * f + .05 * (1 - o[..., 1]), .12, .9), size=1.2, ao_k=.6)


@mat(.30, "nouvelle matière : peau de la mariée, livide et mouillée (vue seulement à travers le voile)", 1024)
def peau_noyee():
    """Skin long under water: grey-white, marbled with violet, wrinkled by the wet, silt in the creases."""
    n = 1024; s = 19580; a, b, f = champ(n, s, 2.2, 1), champ(n, s + 1, 1.7, 8), spectral(n, s + 2, .9, 90); w = spectral(n, s + 3, 2.2, 3, 12); ve = blur(np.exp(-(np.abs(w) / .16) ** 1.2) * smooth(champ(n, s + 4, 1.8, 3), .40, .85), 5) * .8 + blur(np.exp(-(np.abs(w) / .05) ** 1.2) * smooth(champ(n, s + 4, 1.8, 3), .55, .9), 2) * .5; rid = np.abs(spectral(n, s + 5, 1.5, 14, 80, (1, .45))); c = mix(rgb(150, 148, 138), rgb(116, 118, 112), a * .6 + b * .4); c = mix(c, rgb(74, 66, 84), ve * .55); c = mix(c, rgb(92, 82, 60), smooth(.12 - rid, 0, .12) * .45); c = c * (1 + .05 * f)[..., None]
    save("peau_noyee", c, np.clip(rid, 0, 1.2) * .00035 + f * .00003, np.clip(.26 + .12 * b + .06 * f, .1, .6), size=.30, ao_k=.5)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
    print("ok", *noms)
