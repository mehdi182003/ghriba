"""Materials of the basement: rock cut with a pick, living rock, trampled floor, shroud, calcite, hand prints. Same conventions as textures_maison.py.

`python pipeline/textures_sous_sol.py [name ...]`
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from textures_maison import *
from textures_maison import mat as mat_
from scipy.spatial import cKDTree

NOMS = []


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


def champ_s(n, seed, b=2.0, lo=2, hi=None, st=(1, 1)):
    return norm01(spectral(n, seed, b, lo, hi, st))


def coups(n, seed, nb, pas, lon, taille):
    """Marks of a pick, in patches where the arm kept the same angle. Returns (height 0..1, crushed bottom of each stroke 0..1, random per patch)."""
    rg = np.random.default_rng(seed); pts = rg.random((nb, 2)); u, v = grid(n); w1, w2 = spectral(n, seed + 1, 2.4, 3) * .006, spectral(n, seed + 2, 2.4, 3) * .006; q = np.stack([((u + w1) % 1).ravel(), ((v + w2) % 1).ravel()], 1); _, i = cKDTree(pts, boxsize=(1, 1)).query(np.minimum(q, 1 - 1e-6), workers=2); i = i.reshape(n, n); d = (np.stack([u, v], -1) - pts[i] + .5) % 1 - .5
    th = (rg.normal(.9, .45, nb) * rg.choice((-1, 1), nb, p=(.3, .7)))[i]; a = (d[..., 0] * np.cos(th) + d[..., 1] * np.sin(th)) * taille; b = (-d[..., 0] * np.sin(th) + d[..., 1] * np.cos(th)) * taille; on = spectral(n, seed + 3, 2.0, 6, 60); t = a / pas + on * .045; k = np.floor(t); h1 = lambda x, y, s: np.modf(np.abs(np.sin(x * 127.1 + y * 311.7 + i * 74.7 + s) * 43758.5453))[0]; l = b / lon + h1(k, 0, 1.0); m = np.floor(l); f, g = t - k, l - m; force = h1(k, m, 5.0); larg = .30 + .16 * h1(k, m, 9.0); r = np.abs(f - .5) / larg; s = np.clip(np.minimum(g, 1 - g) * 5, 0, 1); creux = np.clip(1 - r, 0, 1) ** .8 * s * (.25 + .75 * force); return 1 - creux, smooth(creux, .55, .95), rg.random((nb, 3))[i]


def piques(n, seed, nb, lon, large, taille, champ_dir=2.6, devie=.30):
    """Strokes of a pick, one by one: each bites deep where the point lands, then slides out shallower. The arm keeps about the same slant from one stroke to the next (slow field), never the same spacing.
    lon, large: metres. Returns the depth 0..1 and the crushed white line at the bottom of the fresher ones."""
    r = np.random.default_rng(seed); k = n / taille; T = np.zeros((n, n), np.float32); B = np.zeros((n, n), np.float32); d = norm01(spectral(n, seed + 1, champ_dir, 1, 6)); ang = (d - .5) * 1.0 + .85; X = r.random((nb, 2)) * n
    for q in range(nb):
        x0, y0 = X[q]; a = float(ang[int(y0) % n, int(x0) % n]) + r.normal(0, devie * .5); L = lon * k * r.uniform(.45, 1.25); w = large * k * r.uniform(.6, 1.35); p = r.uniform(.45, 1.0) ** 1.3; e = int(L + 3 * w) + 2; courbe = r.normal(0, .10)
        xs = np.arange(int(x0) - e, int(x0) + e + 1); ys = np.arange(int(y0) - e, int(y0) + e + 1); GX, GY = np.meshgrid(xs - x0, ys - y0); u = (GX * math.cos(a) + GY * math.sin(a)) / L; v = (-GX * math.sin(a) + GY * math.cos(a)) / w - courbe * L / w * u * u
        long_ = np.clip((u + .5) / .10, 0, 1) * np.clip((.5 - u) / .75, 0, 1) ** .6; lar = np.clip(1 - np.abs(v) / (.55 + .45 * long_), 0, 1) * (1 + .25 * np.sign(v)); g = p * long_ * lar; iy, ix = np.ix_(ys % n, xs % n); T[iy, ix] = np.maximum(T[iy, ix], g); B[iy, ix] = np.maximum(B[iy, ix], (np.abs(v) < .22) * long_ * (r.random() < .35))
    return np.clip(T, 0, 1.2), blur(B, .8)


def eclats(n, seed, nb, taille, off=.30, pente=.75, creux=.45, plis=.010):
    """Flakes broken off by the pick: shallow scoops of all slopes that meet in sharp ridges. Tiles. nb: flakes on the sheet, taille: metres. Returns the height in metres for flakes as deep as a tenth of their width, and a number per flake."""
    from scipy.spatial import cKDTree
    m = n // 2; r = np.random.default_rng(seed); C = r.random((nb, 2)); G = r.uniform(-1, 1, (nb, 3)); l = 1 / math.sqrt(nb); u, v = np.meshgrid((np.arange(m) + .5) / m, (np.arange(m) + .5) / m); u = (u + spectral(m, seed + 1, 1.8, 3, 40) * plis * .35) % 1; v = (v + spectral(m, seed + 2, 1.8, 3, 40) * plis * .35) % 1
    P_ = np.stack([u.ravel(), v.ravel()], 1); P_ = np.clip(P_, 0, 1 - 1e-9); _, i = cKDTree(C, boxsize=1.0).query(P_, k=6, workers=2); d = P_[:, None] - C[i]; d = (d - np.round(d)) / l; h = off * G[i, 2] + pente * (d * G[i, :2]).sum(2) + creux * (d ** 2).sum(2); j = h.argmin(1); q = np.arange(len(j))
    H = h[q, j].reshape(m, m).astype(np.float32); I = r.random(nb)[i[q, j]].reshape(m, m).astype(np.float32); up = lambda z: np.repeat(np.repeat(z, 2, 0), 2, 1); return blur(up(H), 1.2) * taille * l * .10, blur(up(I), 1.0)


@mat(2.0, "roche taillée (escalier, silos, galerie, ossuaire)", 2048)
def roche_taillee():
    """Soft limestone opened with a pick a long time ago: strokes in patches, soot of lamps, damp, dust on every ledge."""
    n = 2048; h1, br = piques(n, 9001, 850, .165, .0185, 2.0, 2.6, .55); h2, _ = piques(n, 9011, 2600, .060, .0075, 2.0, 2.2, 1.6); r = np.random.default_rng(9012).random((60, 3)).astype(np.float32)[voronoi(n, 60, 9013, 1, wobble=.02)[1]]; a = norm01(spectral(n, 9021, 1.9, 2)); b = norm01(spectral(n, 9022, 1.6, 8)); g_ = spectral(n, 9023, .8, 90); gros = norm01(spectral(n, 9024, 2.6, 2, 14)); lit = norm01(spectral(n, 9025, 2.0, 2, 60, (.12, 1)))
    ecl = norm01(spectral(n, 9026, 2.3, 7, 70)); casse = smooth(gros * .6 + ecl * .4, .56, .70); e1, i1 = eclats(n, 9031, 300, 2.0); e2, i2 = eclats(n, 9035, 2600, 2.0); fr_ = smooth(norm01(spectral(n, 9039, 2.0, 2, 24)), .40, .62)
    h = -(h1 * .0042 * (.45 + .8 * r[..., 0]) + h2 * .0010) * (1 - fr_ * .85) + e1 * .85 + e2 * (.35 + .75 * fr_) + gros * .010 + b * .0010 + g_ * .00012; trou = smooth(norm01(spectral(n, 9027, 1.0, 40, 260)), .74, .84); h = h - trou * .0016; crq = cracks(n, 22, 9028, .0016, .02, .55); h = h - crq * .008
    c = mix(rgb(150, 135, 110), rgb(112, 101, 85), a) * (.80 + .22 * b + g_ * .045 + (r[..., 1] - .5) * .10)[..., None]; c = mix(c, rgb(158, 118, 72), smooth(lit, .66, .84) * .45); c = c * (.90 + .20 * i1 * .6 + .20 * i2 * .4)[..., None]; c = mix(c, rgb(186, 172, 146), br * .30 * (1 - fr_)); ar = smooth(norm01(h - blur(h, 5)), .60, .86); c = mix(c, rgb(176, 162, 136), ar * .34); c = mix(c, rgb(96, 88, 78), trou * .6 + crq * .8); bas = 1 - norm01(blur(h, 7)); c = mix(c, rgb(58, 47, 36), smooth(bas, .52, .86) * .55); eau = smooth(norm01(spectral(n, 9029, 2.4, 1)), .56, .74); c = c * (1 - .42 * eau)[..., None]; sui = smooth(norm01(spectral(n, 9030, 2.2, 1)), .55, .95); c = mix(c, rgb(30, 26, 23), sui * .42); c = mix(c, rgb(86, 92, 66), smooth(b, .72, .9) * eau * .35)
    releve("roche_taillee", h); save("roche_taillee", c, h, .93 - eau * .38 - br * .05, size=2.0, ao_k=.8)


@mat(2.5, "roche nue (garde-manger)", 2048)
def roche_caverne():
    """Rock nobody cut: runs of calcite, scalloped by water, wet and dark, white where it still drips."""
    n = 2048; u, v = grid(n); a = norm01(spectral(n, 9101, 2.3, 1)); b = norm01(spectral(n, 9102, 1.7, 7)); g_ = spectral(n, 9103, .9, 80); f = norm01(spectral(n, 9113, 1.5, 24)); W = spectral(n, 9105, 2.2, 2, 20)
    lit = v * 13 + W * .42 + spectral(n, 9114, 2.4, 1, 6) * .55; banc = np.modf(np.abs(lit))[0]; joint = np.exp(-(np.minimum(banc, 1 - banc) / .035) ** 2) * smooth(f * .6 + b * .4, .34, .60); teinte = np.random.default_rng(9115).random(64).astype(np.float32)[np.floor(np.abs(lit)).astype(int) % 64]                         # beds of the limestone, some washed hollow
    d, i = voronoi(n, 420, 9107, 2, wobble=.010); cup = 1 - np.exp(-(d[..., 0] / .026) ** 2); p, k = voronoi(n, 5200, 9116, 1, wobble=.004); fac = np.random.default_rng(9116).random((5200, 3)).astype(np.float32)[k]; piq = smooth(norm01(spectral(n, 9117, 1.0, 50, 300)), .70, .84)
    nappe_ = smooth(norm01(blur(spectral(n, 9106, 2.2, 2, None, (1, .20)), 5)) + (b - .5) * .55 + (f - .5) * .22, .66, .80); fil = blur(coulures(n, 9111, 34, 15, .42, 0), 1.6); cal = np.clip(np.maximum(nappe_, fil * 1.15), 0, 1); q = blur(cal, 5); rid = (np.sin((v * 120 + W * 1.1 + q * 1.4 + b * 3) * 2 * np.pi) * .5 + .5) ** 1.6      # calcite: sheets and runs, with their small growth steps
    h = blur(a, 5) * .050 + blur(b, 4) * .010 + blur(cup, 2) * .010 * (1 - q) + blur(fac[..., 0] - .5, 1.6) * .0062 * (1 - cal) - blur(joint, 1.2) * .0060 * (1 - cal) - blur(piq, 1.0) * .0011 * (1 - cal) + blur(f, 3) * .0042 * (1 - .6 * cal) + q * .0065 + rid * .0011 * cal + g_ * .00008; crq = cracks(n, 18, 9108, .0016, .03, .5); h = h - crq * .010 * (1 - cal)
    c = mix(rgb(124, 114, 98), rgb(84, 78, 70), b * .6 + teinte * .4) * (.80 + .20 * a + .14 * (fac[..., 1] - .5) + .10 * f + g_ * .035)[..., None]; c = mix(c, rgb(122, 100, 74), smooth(teinte * .5 + blur(f, 2) * .5, .58, .82) * .34 * (1 - cal)); c = mix(c, rgb(38, 34, 31), np.clip(joint * .7 + piq * .5 + crq * .85, 0, 1) * (1 - cal * .8)); noir = smooth(norm01(spectral(n, 9118, 1.9, 4)) + (f - .5) * .25, .66, .84); c = mix(c, rgb(42, 38, 36), noir * .55 * (1 - cal))
    c = mix(c, mix(rgb(186, 176, 154), rgb(152, 132, 102), norm01(blur(f, 2) * .5 + a * .5)) * (.84 + .16 * rid + g_ * .02)[..., None], cal * .72); c = mix(c, rgb(112, 80, 54), smooth(q, .10, .45) * (1 - smooth(q, .45, .8)) * .34); bas = 1 - norm01(blur(h, 9)); c = mix(c, rgb(34, 29, 24), smooth(bas, .55, .9) * .55); eau = np.clip(np.maximum(smooth(norm01(spectral(n, 9110, 2.2, 1, None, (1, .5))) + (f - .5) * .2, .40, .72), fil * .9), 0, 1); c = c * (1 - .36 * eau * (1 - .4 * cal))[..., None]
    releve("roche_caverne", h); save("roche_caverne", c, h, np.clip(.86 - eau * .56 + piq * .1 + g_ * .02, .12, 1), size=2.5, ao_k=.9)


@mat(2.0, "terre du sous-sol", 2048)
def sol_caverne():
    """Clay trodden hard, chips of rock, chaff fallen from the silos, splinters of bone, wet hollows."""
    n = 2048; a = norm01(spectral(n, 9201, 2.3, 1)); b = norm01(spectral(n, 9202, 1.7, 6)); g_ = spectral(n, 9203, .9, 90); c = mix(rgb(96, 78, 57), rgb(66, 54, 41), a) * (.84 + .26 * b + g_ * .05)[..., None]; h = blur(b, 8) * .010 + a * .008 + g_ * .00010
    for nb, sd, s0, s1, ht, p in ((900, 9204, .006, .012, .0075, .74), (5200, 9205, .0022, .0046, .0030, .62)):
        d, i = voronoi(n, nb, sd, 2, wobble=.0035); r = np.random.default_rng(sd).random((nb, 4)).astype(np.float32)[i]; e = 1 - smooth(d[..., 0], s0 * (.5 + r[..., 1]), s1 * (.5 + r[..., 1])); e = e * (r[..., 0] > p); c = mix(c, mix(rgb(112, 99, 79), rgb(76, 68, 57), r[..., 2]) * (.85 + .3 * b)[..., None], e * .92); h = h + blur(e, 1.6) * ht * (.5 + r[..., 3])
    os_ = brins(n, 9206, 150, .022, .0038, 2.0); c = mix(c, rgb(188, 170, 132), os_ * .85); h = h + blur(os_, 1.5) * .0024; pa = brins(n, 9207, 900, .020, .0013, 2.0); c = mix(c, rgb(138, 112, 66), pa * .6); h = h + pa * .0004; crq = cracks(n, 90, 9208, .0012, .012, .5) * smooth(a, .5, .8); h = h - crq * .004; c = mix(c, rgb(34, 27, 20), crq * .8); eau = smooth(1 - norm01(blur(h, 14)), .58, .92); c = c * (1 - .26 * eau)[..., None]; pol = smooth(norm01(spectral(n, 9209, 2.2, 2)), .5, .85)
    releve("sol_caverne", h); save("sol_caverne", c, h * (1 - eau * .5), .92 - eau * .66 - pol * .16 * (1 - eau), size=2.0, ao_k=.8)


@mat(.60, "linceul", 1024)
def linceul():
    """Hand-woven shroud: uneven threads, brown tide marks, earth, holes eaten by damp showing as dark spots."""
    n = 1024; u, v = grid(n); w1, w2 = spectral(n, 9301, 2.2, 3) * .0024, spectral(n, 9302, 2.2, 3) * .0024; k = 300; f = lambda t: np.sin(t * np.pi * k); ch, tr = f(u + w1), f(v + w2); dess = np.where(np.sign(np.sin((u + w1) * np.pi * k / 1)) * np.sign(np.sin((v + w2) * np.pi * k / 1)) > 0, np.abs(ch) ** .5, np.abs(tr) ** .5); fil = spectral(n, 9303, 1.0, 2, None, (.02, 1)) + spectral(n, 9304, 1.0, 2, None, (1, .02)); a = norm01(spectral(n, 9305, 2.1, 2)); b = norm01(spectral(n, 9306, 1.7, 9)); g_ = spectral(n, 9307, .8, 60)
    c = mix(rgb(182, 170, 144), rgb(146, 129, 101), a) * (.72 + .30 * dess + fil * .045 + g_ * .03)[..., None]
    for s, lo in ((9308, .66), (9309, .72)):
        t = norm01(spectral(n, s, 2.6, 1, 60)); tache = smooth(t, lo - .03, lo + .16); bord = smooth(t, lo - .02, lo + .02) * (1 - smooth(t, lo + .03, lo + .12)); c = mix(c, rgb(104, 72, 44), tache * .40 + bord * .22)
    pl = 0                                                                      # set creases: sharp ridges, soft valleys, dust in the hollows
    for sd, f0, e_, q in ((9311, 1, (1, .35), 1.0), (9312, 2, (.40, 1), .7), (9313, 4, (1, .5), .35)):
        z = spectral(n, sd, 3.0, f0, f0 * 8, e_); z = z / (np.abs(z).mean() * 2.2); pl = pl + q * np.exp(-(np.abs(z) / .10)) * (.10 + .90 * norm01(spectral(n, sd + 20, 2.0, 2)))
    pl = blur(pl, 1.6); cr = np.clip((blur(pl, 16) - pl) * 1.6 + .1, 0, 1); c = c * (1 + .16 * np.clip(pl - .3, -.5, 1))[..., None]; c = mix(c, rgb(66, 52, 37), cr * .30)
    c = mix(c, rgb(58, 45, 32), smooth(b, .58, .88) * .42); h = pl * .0036 + dess * .00022 + fil * .00005 + a * .0010; mo = smooth(norm01(spectral(n, 9310, 1.2, 20)), .76, .84); c = mix(c, rgb(34, 30, 24), mo * .75); save("linceul", c, h, .93 - 0 * a, size=.60, ao_k=.8)


@mat(.30, "os anciens", 1024)
def os_ancien():
    """Bone that lay in the earth: brown tide marks, flaking crust, fine long cracks (V along the bone), open pores."""
    n = 1024; a = norm01(spectral(n, 9351, 2.0, 2)); b = norm01(spectral(n, 9352, 1.6, 9)); g_ = spectral(n, 9353, .9, 70); fi = spectral(n, 9354, 1.2, 5, None, (1, .06)); fen = smooth(norm01(spectral(n, 9355, 2.2, 3, 60, (1, .04))), .80, .86); po = smooth(norm01(spectral(n, 9356, .8, 90, 380)), .84, .92)
    c = mix(rgb(176, 154, 114), rgb(130, 102, 66), a) * (.84 + .26 * b + g_ * .03 + fi * .03)[..., None]; e = norm01(spectral(n, 9357, 2.0, 4)); ec = smooth(e, .58, .62); c = mix(c, rgb(196, 178, 142), ec * .45); c = mix(c, rgb(70, 50, 32), smooth(b, .58, .88) * .6 + (smooth(e, .55, .58) - ec) * .5); c = mix(c, rgb(38, 27, 18), np.clip(fen * .8 + po * .30, 0, 1)); c = mix(c, rgb(84, 80, 56), smooth(norm01(spectral(n, 9358, 2.0, 2)), .66, .9) * .4)
    save("os_ancien", c, b * .0006 - fen * .0010 - po * .0005 + ec * .00025 + g_ * .00003, .82 - ec * .14, size=.30, ao_k=.9)


@mat(.16, "toile de chaussure", 1024)
def toile_rouge():
    """Red canvas of a child's shoe, washed out, muddy."""
    n = 1024; u, v = grid(n); k = 96; a, b = np.sin(u * np.pi * 2 * k), np.sin(v * np.pi * 2 * k); m = (np.sin(u * np.pi * k * 2) * np.sin(v * np.pi * k * 2)) > 0; d = np.where(m, np.abs(a), np.abs(b)) ** .6; t = norm01(spectral(n, 9521, 2.0, 2)); g_ = spectral(n, 9522, .9, 50); c = mix(rgb(142, 34, 28), rgb(112, 40, 32), t) * (.62 + .42 * d + g_ * .03)[..., None]; us = smooth(norm01(spectral(n, 9523, 1.7, 5)), .62, .85); c = mix(c, rgb(168, 112, 96), us * .45); c = mix(c, rgb(74, 56, 38), smooth(norm01(spectral(n, 9524, 1.9, 2)), .50, .80) * .62); save("toile_rouge", c, d * .00018 + g_ * .00001, .92, size=.16, ao_k=.6)


@mat(.20, "caoutchouc blanc sali", 1024)
def gomme_blanche():
    """White rubber gone yellow: scuffs, grime, fine cracks."""
    n = 1024; a = norm01(spectral(n, 9531, 2.0, 2)); b = norm01(spectral(n, 9532, 1.6, 8)); r = scratches(n, 9533); q = cracks(n, 70, 9534, .0010, .010, .5) * smooth(a, .45, .8); c = mix(rgb(186, 176, 150), rgb(150, 134, 102), a) * (.88 + .16 * b)[..., None]; c = mix(c, rgb(64, 52, 40), smooth(b, .52, .85) * .6 + q * .5 + r * .25); save("gomme_blanche", np.clip(c, 0, 1), -q * .0002 - r * .00005 + b * .0001, .62 + .2 * b, size=.20, ao_k=.6)


def _bord(nom, n, grains, fond, taille, h_, rough, k_=2.9, ombre=1.0):
    """Edge of a heap, cut out grain by grain: V = 0 inside the heap (dense) to 1 (last grains), U repeats round it."""
    from PIL import Image, ImageDraw
    k = 2; m = n * k; im = Image.new("RGBA", (m, m), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rg = np.random.default_rng(77); C = np.zeros((n, n), np.float32)
    for q in range(grains):
        v = (1 - (1 - rg.random()) ** (1 / k_)) * .98; v += .05 * math.sin(q) * v; x = rg.random() * m; y = (1 - v) * m; a = rg.uniform(0, 6.28); l, w, col = fond(rg); l *= m / taille; w *= m / taille
        P = [(math.cos(t) * l / 2 * (1 if abs(math.cos(t)) < .9 else 1.12), math.sin(t) * w / 2) for t in np.linspace(0, 6.28, 9)[:-1]] if w > l * .2 else [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)]; c_, s_ = math.cos(a), math.sin(a); R = [(p * c_ - t * s_, p * s_ + t * c_) for p, t in P]
        for ox in (-m, 0, m):
            if -l < x + ox < m + l:
                d.polygon([(x + ox + p, y + t) for p, t in R], fill=(*[int(z * (1 - .48 * ombre)) for z in col], 255)); d.polygon([(x + ox + p * .80 - .12 * w * ombre, y + t * .72 - .14 * w * ombre) for p, t in R], fill=(*col, 255))
    im = np.asarray(im.resize((n, n), Image.BOX), np.float32) / 255; al = im[..., 3]; c = im[..., :3]; moy = c[al > .5].mean(0); c = np.where((al > .02)[..., None], c, moy); lum = c.mean(2); save(nom, c, lum * al * h_, rough, size=taille, ao_k=.5, alpha=smooth(al, .25, .75))


@mat(.30, "bord des tas d'orge (découpé)", 1024, True)
def orge_moisie_bord():
    """Barley scattered round the heaps."""
    T = [(128, 92, 52), (152, 118, 72), (110, 78, 44), (62, 46, 31), (124, 120, 104)]
    _bord("orge_moisie_bord", 1024, 8200, lambda g: (g.uniform(.0066, .0090), g.uniform(.0026, .0034), T[g.choice(5, p=(.36, .26, .2, .12, .06))]), .30, .004, .84)


@mat(.20, "nouvelle matière : vannerie en spirale (colombins d'alfa cousus, V suit les colombins : 12 par carreau)", 1024)
def vannerie_spirale():
    """Coiled basket: bundles of esparto sewn side by side, every stitch its own straw, a band of dyed zigzags, stitches gone, mould in the hollows."""
    n = 1024; u, v = grid(n); w = spectral(n, 16801, 2.2, 3, 40); cv = (v + w * .0012) * 12; ci = np.floor(cv).astype(int); f = cv - ci; ci = ci % 12; r1 = np.random.default_rng(16802); R = r1.random((12, 40, 4)).astype(np.float32); s_ = (u + spectral(n, 16803, 1.6, 4, 60) * .0009) * 40 + .95 * (f - .5) + .5 * (ci % 2); si = np.floor(s_).astype(int); g = s_ - si; si = si % 40; r = R[ci, si]; large = .80 + .22 * r[..., 1]
    bomb = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); q = np.clip(1 - np.abs(2 * g - 1) / large, 0, 1); brin = smooth(q, .0, .26) * (r[..., 2] > .035); fib = spectral(n, 16804, .9, 50, None, (.18, 1)); ame = spectral(n, 16805, .9, 40, None, (1, .10))
    T = np.array([(176, 148, 98), (150, 122, 76), (194, 168, 116), (130, 104, 64), (162, 138, 96)], np.float32); k = np.minimum((r[..., 0] * 5).astype(int), 4); P = np.stack([np.asarray(rgb(*t), np.float32) for t in T]); c = P[k] * (.90 + .20 * r[..., 3])[..., None]
    z = np.abs(((si + 2 * ci) % 10) - 5); z2 = np.abs(((si - 2 * ci) % 10) - 5); haut_ = (ci >= 4) & (ci <= 8); rouge = haut_ & (ci != 6) & ((z < 1.5) | (z2 < 1.5)); noir = haut_ & (ci == 6) & (((si // 2) % 2) == 0); use = smooth(champ_s(n, 16806, 1.8, 6), .60, .92); c = mix(c, np.asarray(rgb(112, 44, 30)) * (.75 + .5 * r[..., 3])[..., None], (rouge * (.92 - .55 * use))); c = mix(c, np.asarray(rgb(50, 38, 31)) * (.8 + .5 * r[..., 3])[..., None], noir * (.92 - .50 * use))
    c = c * (1 + fib * .10)[..., None]; fond = mix(rgb(104, 84, 54), rgb(66, 52, 34), norm01(ame)); c = mix(fond, c, brin); c = c * (.40 + .60 * smooth(bomb, .05, .62))[..., None] * (.62 + .38 * smooth(q, 0, .4))[..., None]; m_ = smooth(champ_s(n, 16807, 2.0, 4), .60, .84); c = mix(c, c * .55 + np.asarray(rgb(58, 62, 48)) * .25, m_ * .75)
    save("vannerie_spirale", c, bomb * .0046 + brin * np.sqrt(np.clip(q, 0, 1)) * .0010 + fib * .00012 * brin + ame * .0002 * (1 - brin), .86 + m_ * .08, size=.20, ao_k=.8)


@mat(2.0, "nouvelle matière : cendre d'un grand foyer (non répétée, centrée sur le feu ; la couleur rejoint celle du sol de la caverne au bord)", 2048)
def cendre_foyer():
    """One hearth, seen whole: white where the last logs fell to dust, then grey, then trodden into the mud. Drifts, bare feet dragged through it, crumbs of charcoal."""
    n = 2048; u, v = grid(n); x, y = (u - .5) * 2, (.5 - v) * 2; a = np.arctan2(y, x); w1, w2, w3, g_ = champ_s(n, 16821, 2.4, 2) - .5, champ_s(n, 16822, 1.9, 8) - .5, champ_s(n, 16823, 1.5, 40) - .5, spectral(n, 16824, .9, 160); r = np.hypot(x, y) + w1 * .34 + w2 * .16 + w3 * .05
    blanc = 1 - smooth(r + w2 * .25, .10, .42); gris = 1 - smooth(r, .40, .74); bout = 1 - smooth(r, .55, .86); sol_ = mix(rgb(82, 68, 51), rgb(64, 53, 39), w2 + .5); c = mix(sol_, rgb(92, 84, 73), bout * (.55 + .5 * (w3 + .5))); c = mix(c, mix(rgb(112, 106, 97), rgb(88, 82, 74), w2 + .5), gris * .88); c = mix(c, mix(rgb(172, 167, 158), rgb(138, 132, 123), w3 + .5), blanc * .85)
    tr = np.zeros((n, n), np.float32); rg = np.random.default_rng(16825)
    for _ in range(26):                                                        # things dragged through: fingers, a log, a foot
        t0, r0, L, dr = rg.uniform(0, 6.28), rg.uniform(.30, .62), rg.uniform(.12, .34), rg.uniform(-.9, .9); px, py = r0 * math.cos(t0), r0 * math.sin(t0); an = t0 + math.pi / 2 + dr; e = rg.uniform(.006, .020); p, q = (x - px) * math.cos(an) + (y - py) * math.sin(an), -(x - px) * math.sin(an) + (y - py) * math.cos(an); tr = np.maximum(tr, np.exp(-((q + p * p * .9) / e) ** 2) * np.clip(1 - (p / L) ** 4, 0, 1))
    c = mix(c, rgb(74, 66, 56), tr * gris * .6); d, i = voronoi(n, 7000, 16826, 1, wobble=.0015); R = np.random.default_rng(16827).random((7000, 3)).astype(np.float32)[i]; pr = np.clip(1.15 - r * 1.25, 0, 1) * .34; t = .0007 + .0052 * R[..., 1] ** 5; ch = (R[..., 0] < pr) * (1 - smooth(d[..., 0], t * .6, t)); c = mix(c, rgb(24, 22, 21) * (1 + .5 * (R[..., 2:3] - .5)), ch * .94)
    os_ = (R[..., 0] > .991) * (1 - smooth(d[..., 0], .0016, .0030)) * (r < .8); c = mix(c, rgb(186, 172, 146), os_ * .85); c = c * (1 + g_ * .06)[..., None]; save("cendre_foyer", c, (w2 * .010 + w3 * .0045) * bout + g_ * .0003 - tr * .0055 * gris + ch * .0030 + os_ * .0016, .95 - ch * .15, size=2.0, ao_k=.9)


@mat(.40, "bord des cendres (découpé)", 1024, True)
def cendre_fine_bord():
    """Ash blown and trodden round the hearth: flakes, dust, crumbs of charcoal."""
    T = [(150, 144, 134), (172, 166, 155), (128, 121, 112), (34, 31, 29), (128, 115, 97)]
    def un(g):
        q = g.random(); l = g.uniform(.0007, .0024) if q < .93 else g.uniform(.0025, .0050) if q < .994 else g.uniform(.007, .013); return l, l * g.uniform(.5, .95), T[3 if l > .005 else g.choice(5, p=(.38, .22, .22, .05, .13))]
    _bord("cendre_fine_bord", 1024, 105000, un, .40, .0012, .97, 2.6, .35)


@mat(.62, "bout de tronc", 1024, True)
def bois_coupe():
    """End of a trunk used as a chopping block: rings off centre, drying cracks from the heart, hundreds of cuts, old dark stains."""
    n = 1024; u, v = grid(n); x, y = (u - .5) * .62, (v - .5) * .62; w = spectral(n, 9601, 2.4, 1, 12) * .0045 + spectral(n, 9602, 2.0, 5, 40) * .0009; q = np.hypot(x - .025, (y + .018) * 1.06) + w; a = np.arctan2(y + .018, x - .025); k = q / .0052 + .35 * np.sin(q * 70); f = k - np.floor(k); an = f ** 2.2; ray = norm01(spectral(n, 9603, .9, 30)); c = mix(rgb(120, 90, 58), rgb(66, 45, 28), an) * (.78 + .30 * ray)[..., None]; h = -an * .0004
    rg = np.random.default_rng(5); fe = np.zeros((n, n), np.float32)
    for i in range(9):
        a0, l, e = rg.uniform(-3.1, 3.1), rg.uniform(.10, .30), rg.uniform(.0012, .0034); d = np.abs((a - a0 + np.pi) % (2 * np.pi) - np.pi + .10 * np.sin(q * 38 + i)) * np.maximum(q, .01); fe = np.maximum(fe, (1 - smooth(d, e * .4, e)) * (q < l) * (q > .008))
    cu = np.zeros((n, n), np.float32)
    for i in range(190):
        cx, cy, t, l, e = *rg.normal(0, .085, 2), rg.normal(.7, .35), rg.uniform(.03, .10), rg.uniform(.0005, .0012); X, Y = (x - cx) * np.cos(t) + (y - cy) * np.sin(t), -(x - cx) * np.sin(t) + (y - cy) * np.cos(t); cu = np.maximum(cu, (1 - smooth(np.abs(Y), e * .5, e)) * (1 - smooth(np.abs(X), l * .42, l * .5)) * rg.uniform(.4, 1))
    c = mix(c, rgb(150, 122, 84), blur(cu, 2) * .35); c = mix(c, rgb(24, 16, 11), np.clip(cu * .75 + fe, 0, 1)); ta = smooth(norm01(spectral(n, 9604, 2.2, 2)) - q * 1.1, .30, .52); c = mix(c, rgb(38, 20, 14), ta * .72); c = mix(c, rgb(44, 34, 24), smooth(q, .20, .29) * .6); save("bois_coupe", c, h - fe * .006 - cu * .0016, .86 - ta * .22, size=.62, ao_k=1.0)


@mat(1.0, "eau noire", 1024)
def eau_noire():
    """Still water in the dark: almost black, dust and grease on the film, faint rings."""
    n = 1024; u, v = grid(n); a = norm01(spectral(n, 9501, 2.4, 1, 20)); wu, wv = spectral(n, 9505, 2.6, 1, 7) * .035, spectral(n, 9506, 2.6, 1, 7) * .035; pell = norm01(spectral(n, 9503, 1.9, 2)); ij = (((v + wv) % 1) * (n - 1)).astype(int), (((u + wu) % 1) * (n - 1)).astype(int); pell = pell[ij]; f = smooth(pell, .50, .72); trou = 1 - smooth(np.abs(pell - .56), .0, .035) * .0; grain = norm01(spectral(n, 9507, .5, 40)); f = f * (.35 + .65 * smooth(grain, .35, .75)) * trou; p = brins(n, 9502, 150, .016, .0011, 1.0); h = spectral(n, 9504, 2.6, 3, 24) * .00016
    for cx, cy, R, amp in ((.32, .36, .17, 1.0), (.71, .66, .24, .8), (.18, .80, .10, .9), (.80, .22, .07, 1.0)):           # drops from the roof
        q = np.hypot((u - cx + .5) % 1 - .5, (v - cy + .5) % 1 - .5); h = h + amp * .0011 * np.sin(q / R * 40) * np.exp(-((q / R - .62) / .30) ** 2); f = f * (1 - .85 * np.exp(-(q / R / .75) ** 4))
    c = mix(rgb(13, 12, 10), rgb(22, 19, 15), a); c = mix(c, rgb(108, 94, 72), np.clip(f * .80, 0, 1)); c = mix(c, rgb(150, 122, 72), p * .9); save("eau_noire", c, h + p * .0004 + f * .00006, .035 + f * .42 + p * .4, size=1.0, ao_k=0)


@mat(.40, "cheveux feutrés", 1024)
def cheveux_feutres():
    """Hair matted by the years, V along the locks: thousands of fine strands, clumps, grey ones, dust and bits of straw."""
    n = 1024; u, v = grid(n); W = spectral(n, 9511, 3.0, 1, 5, (1, .5)) * .004 + spectral(n, 9512, 2.4, 3, 14, (1, .4)) * .0016; rg = np.random.default_rng(3); prof = lambda k, sd: np.interp(((u + W * (1 + sd * .25)) % 1) * k, np.arange(k + 1), np.r_[(q := np.random.default_rng(sd).random(k)), q[:1]]).astype(np.float32)
    touffe, fin, fin2 = prof(26, 1), prof(330, 2), prof(720, 3); h = .55 * touffe + .30 * fin + .15 * fin2; x = norm01(h); a = norm01(spectral(n, 9513, 2.0, 2)); c = mix(rgb(15, 12, 10), rgb(62, 51, 41), smooth(x, .15, .9)); c = mix(c, rgb(128, 120, 108), smooth(fin2, .84, .95) * .60 * smooth(a, .3, .7)); c = mix(c, rgb(84, 71, 54), smooth(norm01(spectral(n, 9514, 1.8, 4)), .55, .9) * .35); pa = brins(n, 9515, 40, .022, .0012, .4); c = mix(c, rgb(120, 96, 56), pa * .8); save("cheveux_feutres", c, touffe * .0022 + fin * .0006 + fin2 * .0003 + pa * .0004, .58 + .25 * (1 - x), size=.40, ao_k=1.0)


@mat(1.0, "mèches de cheveux (découpées)", 1024)
def cheveux_meches():
    """Four loose locks side by side, cut out strand by strand, V along the lock."""
    n = 1024; A_ = np.zeros((n, n), np.float32); C = np.zeros((n, n, 3), np.float32); C[:] = rgb(34, 28, 23); H = np.zeros((n, n), np.float32); rg = np.random.default_rng(12); t = (np.arange(n) + .5) / n; y = np.arange(n)
    for col in range(4):
        cx = (col + .5) / 4 * n
        for k in range(190):
            x0 = rg.normal(0, .30); a, b = rg.uniform(-.06, .16), rg.uniform(.80, 1.08); f1, f2, p1, p2 = rg.uniform(1, 2.6), rg.uniform(3, 7), *rg.uniform(0, 6.28, 2); env = .55 + .45 * np.sin(np.pi * np.clip(t, 0, 1)) ** .7; x = cx + (np.clip(x0, -.62, .62) * env + .10 * np.sin(t * f1 * 2 * np.pi + p1) + .035 * np.sin(t * f2 * 2 * np.pi + p2)) * n / 8 * .92; ok = (t > a) & (t < b); w = rg.uniform(.8, 1.9); z = rg.random(); g = rg.random(); q = mix(rgb(24, 19, 15), rgb(78, 65, 52), np.float32(z)) if g > .16 else rgb(136, 128, 116) * np.float32(.6 + .5 * z)
            for d in range(-2, 3):
                xi = np.floor(x).astype(int) + d; e = np.clip(w - np.abs(xi + .5 - x), 0, 1) * ok; m = (xi >= 0) & (xi < n); yy, xx, e = y[m], xi[m], e[m]; plus = e > .25; A_[yy, xx] = np.maximum(A_[yy, xx], e); C[yy[plus], xx[plus]] = q * (.55 + .45 * e[plus])[:, None]; H[yy[plus], xx[plus]] = z * .0010 + e[plus] * .0004
    C, H = C[::-1], H[::-1]; A_ = A_[::-1]; save("cheveux_meches", C, H, np.full((n, n), .55, np.float32), size=.36, alpha=np.clip(A_ * 1.5, 0, 1))


@mat(.20, "orge moisie", 1024)
def orge_moisie():
    """Barley forgotten for years: brown grains, some black, some hollow, a grey felt of mould binding them."""
    n = 1024; c, h, i, al = epis(n, 9551, 11000, .20, ((rgb(138, 102, 60), .40), (rgb(164, 128, 80), .24), (rgb(104, 74, 44), .20), (rgb(56, 42, 30), .16))); c = np.where((i == 0)[..., None], rgb(36, 26, 17), c); a = norm01(spectral(n, 9571, 2.0, 1)); mo = smooth(norm01(spectral(n, 9572, 1.9, 2)) * .82 + norm01(spectral(n, 9573, 1.0, 40)) * .18, .54, .72); fil_ = norm01(spectral(n, 9574, .8, 80, 380))
    c = c * (.80 + .32 * a)[..., None]; gris = mix(rgb(118, 122, 108), rgb(158, 158, 146), fil_); c = mix(c, gris, mo * (.30 + .42 * smooth(h, .0012, .0042)) * (.55 + .6 * fil_)); c = mix(c, rgb(40, 36, 28), smooth(a, .62, .86) * .45); save("orge_moisie", c, h + mo * fil_ * .00025, .86 + mo * .08, size=.20, ao_k=1.0)


@mat(.50, "laine des ballots", 1024)
def laine_ballot():
    """Yarn wound round and round, V along the yarn: strands crossing at a small angle, some broken, dust, old brown stains."""
    n = 1024; u, v = grid(n); h = np.zeros((n, n), np.float32) - 1; T_ = np.zeros((n, n), np.float32); Q = np.zeros((n, n), np.float32)
    for k, (nb, pente, sd) in enumerate(((74, 1, 5), (74, -2, 6), (62, 3, 7), (58, -1, 8))):
        w = u * nb + pente * v + spectral(n, 9580 + k, 2.8, 1, 6) * .16; j = np.floor(w); f = w - j - .5; ha = lambda s: ((np.sin((j % nb) * 12.9898 + s) * 43758.5453) % 1).astype(np.float32); pres = (ha(sd) > (.05 + .18 * k)); tors = np.sin((v * nb * 2.2 + f * .9 + ha(sd + 2)) * 2 * np.pi); z = np.sqrt(np.clip(1 - (f / .46) ** 2, 0, 1)) + .10 * tors + .30 * k + .35 * ha(sd + 1) + .25 * spectral(n, 9590 + k, 2.4, 1, 4) * .4; z = np.where(pres & (np.abs(f) < .46), z, -1); m = z > h; h = np.where(m, z, h); T_ = np.where(m, ha(sd + 3) + .12 * tors, T_); Q = np.where(m, np.sqrt(np.clip(1 - (f / .47) ** 2, 0, 1)) * (.70 + .10 * k) + .10 * tors, Q)
    x = norm01(np.clip(h, -.2, 9)); fi = norm01(spectral(n, 9596, .8, 90)); a = norm01(spectral(n, 9597, 2.1, 1)); b = norm01(spectral(n, 9598, 1.7, 5)); c = mix(rgb(126, 108, 80), rgb(176, 160, 128), np.clip(T_ * .7 + .2 * fi, 0, 1)) * (.16 + 1.0 * np.clip(Q, 0, 1))[..., None]; c = mix(c, rgb(84, 62, 40), smooth(a, .52, .80) * .50); c = mix(c, rgb(58, 44, 31), smooth(b, .58, .85) * .50); save("laine_ballot", c, Q * .0026 + x * .0022 + fi * .0002, .96, size=.50, ao_k=1.0)


@mat(.80, "calcite (stalactites)", 1024)
def calcite():
    """Dripstone, V along the drip: smooth waxy lobes laid one over the other by the water, uneven growth bands, honey and iron where it seeped, tiny terraces in patches, a wet film that dries matt."""
    n = 1024; u, v = grid(n); a, b = norm01(spectral(n, 9401, 2.4, 1, 14, (1, .12))), norm01(spectral(n, 9403, 2.0, 3)); W = spectral(n, 9402, 2.8, 1, 9, (1, .7)); cote = norm01(spectral(n, 9405, 2.2, 5, 26, (1, .05))); R = np.random.default_rng(9406); NB = 23
    lob = norm01(spectral(n, 9413, 3.4, 5, 22, (1, .35))); t = (v + W * .022 + (np.abs(lob - .5) * 2) ** .7 * .036 + (cote - .5) * .006) * NB; e = R.uniform(-.34, .34, NB); k = np.floor(t).astype(int); f = t - k; dec = lambda q: e[q % NB]; f0, f1 = dec(k), 1 + dec(k + 1); f = np.where(f < f0, f - (-1 + dec(k - 1)), np.where(f > f1, f - f1, f - f0)); kk = np.where(t - k < f0, k - 1, np.where(t - k > f1, k + 1, k)); larg = 1 + dec(kk + 1) - dec(kk); s = np.clip(f / larg, 0, 1); teinte = R.random((NB, 2)).astype(np.float32)[kk % NB]
    lobe = np.sin(np.pi * np.clip(s, 0, 1) ** .62) ** .8; bord = np.exp(-((1 - s) / .10) ** 2) + np.exp(-(s / .06) ** 2) * .6; pz = smooth(norm01(spectral(n, 9407, 2.2, 2)), .52, .72); ter = (np.sin((v * 150 + W * 6 + (lob - .5) * 16 + (cote - .5) * 5 + spectral(n, 9408, 1.8, 6, 60) * .9) * 2 * np.pi) * .5 + .5) ** 1.6 * pz; g_ = spectral(n, 9404, 1.0, 90)
    c = mix(rgb(170, 158, 132), rgb(146, 124, 92), a); c = mix(c, rgb(182, 174, 154), (teinte[..., 0] > .68) * .5); c = mix(c, rgb(150, 116, 76), (teinte[..., 1] > .74) * .45); c = c * (.80 + .20 * lobe + .10 * (cote - .5) + g_ * .018)[..., None]; c = mix(c, rgb(112, 84, 54), np.clip(bord, 0, 1) * .34); c = c * (.90 + .14 * ter * pz + .10 * (1 - pz))[..., None]
    fer = smooth(norm01(spectral(n, 9409, 1.8, 7, None, (1, .035))), .70, .90); c = mix(c, rgb(136, 76, 38), fer * .55); film = smooth(b * .75 + norm01(spectral(n, 9410, 1.4, 16)) * .25, .56, .78); c = mix(c, rgb(74, 66, 54), film * .50); cri = smooth(norm01(spectral(n, 9411, .7, 160)), .80, .92) * (1 - film); c = mix(c, rgb(226, 220, 204), cri * .22)
    sec = smooth(norm01(spectral(n, 9412, 2.0, 2)), .58, .80); save("calcite", c, lobe * .0022 + cote * .0030 + ter * .00045 - np.clip(bord, 0, 1) * .0006 + a * .0016 + cri * .00006, np.clip(.17 + film * .20 + sec * .26 + cri * .08, 0, 1), size=.80, ao_k=.9)


@mat(1.6, "mains au henné (décalque)", 2048, pose=True)
def mains_roche():
    """Hands pressed on the rock with henna: the palms of the family, generation after generation, and one that is not from the family. 1.6 m square, cut out by alpha."""
    import mains
    from teryel import BONES
    from champ import _raster, F as F32
    n = 2048; rg = np.random.default_rng(94); R, f, uv, fs, J, wr, el = mains.source(); P, _, _, _ = mains.etirer(R, (J, wr, el), BONES); JT = {i: np.array(BONES["f%d0L" % i][0]) for i in range(4)}; dose = np.zeros((n, n), np.float32); long_ = np.zeros((n, n), np.float32)
    def main(X, w, j0, j3, centre, ang, k, miroir, cible, force):
        ax = (j0 + j3) / 2 - w; ax = ax / np.linalg.norm(ax); co = j0 - j3; co = co - ax * (co @ ax); co = co / np.linalg.norm(co); nz = np.cross(ax, co); q = X - w; x, y, z = q @ co * (-1 if miroir else 1), q @ ax, q @ nz; z = z if np.median(z[(y > .02) & (y < .07)]) * 1 > -9 else z; g = (y > -.012); c, s = np.cos(ang), np.sin(ang); u, v = centre[0] + (x * c - y * s) * k / 1.6, 1 - centre[1] - (x * s + y * c) * k / 1.6; ff = f[g[f].all(1)]; best = None
        for sg in (1, -1):                                                           # the palm is the side nearest the wall
            zz = z * sg; o = np.argsort(zz[ff].mean(1)); fo = ff[o]; t = np.concatenate([np.stack([u, v], 1)[fo[:, [0, 1, 2]]], np.stack([u, v], 1)[fo[:, [0, 2, 3]]]]); a = np.concatenate([zz[fo[:, [0, 1, 2]]], zz[fo[:, [0, 2, 3]]]])[..., None]; k_ = np.argsort(a.mean((1, 2))); im, hit = _raster(t[k_].astype(np.float64), a[k_].astype(F32), n); best = (im[..., 0], hit) if sg == (1 if cible else -1) else best
        im, hit = best; haut = blur(np.where(hit, im, 0), 24) / np.maximum(blur(hit.astype(np.float32), 24), 1e-3); return np.where(hit, smooth(im - haut, -.0055, .0005), 0) * force
    faites = []
    for i in range(400):
        c = rg.uniform(.10, .90, 2); k = rg.choice((.78, .92, 1.0, 1.06, .55)); 
        if len(faites) >= 15 or any(np.hypot(*(c - q[:2])) < .125 * (k + q[2]) for q in faites) or np.hypot(c[0] - .52, c[1] - .50) < .20:
            continue
        faites.append((*c, k)); dose = np.maximum(dose, main(R.astype(np.float64), wr, J[0][0], J[3][0], c, rg.normal(0, .30), k, rg.random() < .5, True, rg.uniform(.45, 1)))
    W = np.array(BONES["foreL"][1]); long_ = main(P.astype(np.float64), W, JT[0], JT[3], (.52, .36), .06, 1.05, False, True, 1.0); g1, g2 = norm01(spectral(n, 9501, 1.4, 14)), norm01(spectral(n, 9502, .9, 90)); coul = np.zeros((n, n), np.float32)
    mange = lambda m: np.clip(blur(m, 1.6) * 1.35 - smooth(g1 * .6 + g2 * .4, .50, .72) * .85, 0, 1); a, b = mange(dose), mange(long_); c = mix(np.broadcast_to(rgb(108, 46, 24), (n, n, 3)), rgb(66, 26, 15), g1); c = mix(c, rgb(26, 11, 9), np.clip(b * 3, 0, 1)); save("mains_roche", c, blur(np.maximum(a, b), 2) * .0002, np.full((n, n), .86, np.float32), size=1.6, ao_k=.2, alpha=np.clip(np.maximum(a, b), 0, 1) * .92)


if __name__ == "__main__":
    noms = sys.argv[1:] or NOMS
    with ProcessPoolExecutor(3) as ex:
        for f in [ex.submit(globals()[k]) for k in noms]:
            f.result()
