"""Materials of the basement: rock cut with a pick, living rock, trampled floor, shroud, calcite, hand prints. Same conventions as textures_maison.py.

`python pipeline/textures_sous_sol.py [name ...]`
"""
import sys, os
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


def coups(n, seed, nb, pas, lon, taille):
    """Marks of a pick, in patches where the arm kept the same angle. Returns (height 0..1, crushed bottom of each stroke 0..1, random per patch)."""
    rg = np.random.default_rng(seed); pts = rg.random((nb, 2)); u, v = grid(n); w1, w2 = spectral(n, seed + 1, 2.4, 3) * .006, spectral(n, seed + 2, 2.4, 3) * .006; q = np.stack([((u + w1) % 1).ravel(), ((v + w2) % 1).ravel()], 1); _, i = cKDTree(pts, boxsize=(1, 1)).query(np.minimum(q, 1 - 1e-6), workers=2); i = i.reshape(n, n); d = (np.stack([u, v], -1) - pts[i] + .5) % 1 - .5
    th = (rg.normal(.9, .45, nb) * rg.choice((-1, 1), nb, p=(.3, .7)))[i]; a = (d[..., 0] * np.cos(th) + d[..., 1] * np.sin(th)) * taille; b = (-d[..., 0] * np.sin(th) + d[..., 1] * np.cos(th)) * taille; on = spectral(n, seed + 3, 2.0, 6, 60); t = a / pas + on * .045; k = np.floor(t); h1 = lambda x, y, s: np.modf(np.abs(np.sin(x * 127.1 + y * 311.7 + i * 74.7 + s) * 43758.5453))[0]; l = b / lon + h1(k, 0, 1.0); m = np.floor(l); f, g = t - k, l - m; force = h1(k, m, 5.0); larg = .30 + .16 * h1(k, m, 9.0); r = np.abs(f - .5) / larg; s = np.clip(np.minimum(g, 1 - g) * 5, 0, 1); creux = np.clip(1 - r, 0, 1) ** .8 * s * (.25 + .75 * force); return 1 - creux, smooth(creux, .55, .95), rg.random((nb, 3))[i]


@mat(2.0, "roche taillée (escalier, silos, galerie, ossuaire)", 2048)
def roche_taillee():
    """Soft limestone opened with a pick a long time ago: strokes in patches, soot of lamps, damp, dust on every ledge."""
    n = 2048; h1, br, r = coups(n, 9001, 60, .038, .13, 2.0); h2, _, _ = coups(n, 9011, 150, .013, .05, 2.0); a = norm01(spectral(n, 9021, 1.9, 2)); b = norm01(spectral(n, 9022, 1.6, 8)); g_ = spectral(n, 9023, .8, 90); gros = norm01(spectral(n, 9024, 2.6, 2, 14)); lit = norm01(spectral(n, 9025, 2.0, 2, 60, (.12, 1)))
    ecl = norm01(spectral(n, 9026, 2.3, 7, 70)); casse = smooth(gros * .6 + ecl * .4, .56, .70); h = (h1 * .0125 * (.55 + .7 * r[..., 0]) + h2 * .0022) * (1 - casse * .85) + gros * .030 + casse * (ecl * .016 - .006) + b * .0022 + g_ * .00010; trou = smooth(norm01(spectral(n, 9027, 1.0, 40, 260)), .74, .84); h = h - trou * .0016; crq = cracks(n, 22, 9028, .0016, .02, .55); h = h - crq * .008
    c = mix(rgb(150, 135, 110), rgb(112, 101, 85), a) * (.80 + .22 * b + g_ * .045 + (r[..., 1] - .5) * .10)[..., None]; c = mix(c, rgb(158, 118, 72), smooth(lit, .66, .84) * .45); c = mix(c, rgb(186, 172, 146), br * .38 * (1 - casse)); c = mix(c, rgb(96, 88, 78), trou * .6 + crq * .8); bas = 1 - norm01(blur(h, 7)); c = mix(c, rgb(58, 47, 36), smooth(bas, .52, .86) * .55); eau = smooth(norm01(spectral(n, 9029, 2.4, 1)), .56, .74); c = c * (1 - .42 * eau)[..., None]; sui = smooth(norm01(spectral(n, 9030, 2.2, 1)), .55, .95); c = mix(c, rgb(30, 26, 23), sui * .42); c = mix(c, rgb(86, 92, 66), smooth(b, .72, .9) * eau * .35)
    releve("roche_taillee", h); save("roche_taillee", c, h, .93 - eau * .38 - br * .05, size=2.0, ao_k=.8)


@mat(2.5, "roche nue (garde-manger)", 2048)
def roche_caverne():
    """Rock nobody cut: runs of calcite, scalloped by water, wet and dark, white where it still drips."""
    n = 2048; u, v = grid(n); a = norm01(spectral(n, 9101, 2.3, 1)); b = norm01(spectral(n, 9102, 1.7, 7)); g_ = spectral(n, 9103, .9, 80); lame = spectral(n, 9104, 2.4, 2, 40, (1, .10)); W = spectral(n, 9105, 2.2, 2, 20); rid = (np.sin((v * 34 + W * 1.5 + lame * .35) * 2 * np.pi) * .5 + .5) ** 1.5; coul = smooth(norm01(spectral(n, 9106, 2.2, 2, 24, (1, .28))), .46, .72)
    d, i = voronoi(n, 420, 9107, 2, wobble=.010); cup = 1 - np.exp(-(d[..., 0] / .026) ** 2); h = a * .050 + b * .010 + cup * .010 * (1 - coul) + lame * .0022 * coul + rid * .0024 * coul + coul * .010 + g_ * .00006; crq = cracks(n, 14, 9108, .0020, .03, .5); h = h - crq * .012 * (1 - coul)
    c = mix(rgb(104, 95, 82), rgb(70, 65, 59), b) * (.86 + .22 * a + g_ * .03)[..., None]; c = mix(c, mix(rgb(178, 162, 132), rgb(146, 118, 82), norm01(lame)), coul * .78); c = mix(c, rgb(120, 70, 40), smooth(norm01(spectral(n, 9109, 2.0, 2, None, (1, .2))), .68, .9) * .45); bas = 1 - norm01(blur(h, 9)); c = mix(c, rgb(30, 27, 24), smooth(bas, .55, .9) * .6 + crq * .6); eau = smooth(norm01(spectral(n, 9110, 2.2, 1, None, (1, .4))), .30, .62); c = c * (1 - .38 * eau)[..., None]
    releve("roche_caverne", h); save("roche_caverne", c, h, .80 - eau * .52 + g_ * .02, size=2.5, ao_k=.8)


@mat(2.0, "terre du sous-sol", 2048)
def sol_caverne():
    """Clay trodden hard, chips of rock, chaff fallen from the silos, splinters of bone, wet hollows."""
    n = 2048; a = norm01(spectral(n, 9201, 2.3, 1)); b = norm01(spectral(n, 9202, 1.7, 6)); g_ = spectral(n, 9203, .9, 90); c = mix(rgb(96, 78, 57), rgb(66, 54, 41), a) * (.84 + .26 * b + g_ * .05)[..., None]; h = blur(b, 8) * .010 + a * .008 + g_ * .00010
    for nb, sd, s0, s1, ht, p in ((900, 9204, .006, .012, .0075, .74), (5200, 9205, .0022, .0046, .0030, .62)):
        d, i = voronoi(n, nb, sd, 2, wobble=.0035); r = np.random.default_rng(sd).random((nb, 4)).astype(np.float32)[i]; e = 1 - smooth(d[..., 0], s0 * (.5 + r[..., 1]), s1 * (.5 + r[..., 1])); e = e * (r[..., 0] > p); c = mix(c, mix(rgb(112, 99, 79), rgb(76, 68, 57), r[..., 2]) * (.85 + .3 * b)[..., None], e * .92); h = h + blur(e, 1.6) * ht * (.5 + r[..., 3])
    os_ = brins(n, 9206, 150, .022, .0038, 2.0); c = mix(c, rgb(188, 170, 132), os_ * .85); h = h + blur(os_, 1.5) * .0024; pa = brins(n, 9207, 900, .020, .0013, 2.0); c = mix(c, rgb(138, 112, 66), pa * .6); h = h + pa * .0004; crq = cracks(n, 90, 9208, .0012, .012, .5) * smooth(a, .5, .8); h = h - crq * .004; c = mix(c, rgb(34, 27, 20), crq * .8); eau = smooth(1 - norm01(blur(h, 14)), .62, .82); c = c * (1 - .45 * eau)[..., None]; pol = smooth(norm01(spectral(n, 9209, 2.2, 2)), .5, .85)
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


@mat(1.0, "eau noire", 1024)
def eau_noire():
    """Still water in the dark: almost black, dust and grease on the film, faint rings."""
    n = 1024; a = norm01(spectral(n, 9501, 2.4, 1, 20)); p = brins(n, 9502, 260, .012, .0012, 1.0); f = smooth(norm01(spectral(n, 9503, 1.4, 4)), .66, .9); c = mix(rgb(14, 13, 11), rgb(24, 21, 16), a); c = mix(c, rgb(70, 60, 46), np.clip(p * .5 + f * .22, 0, 1)); save("eau_noire", c, spectral(n, 9504, 2.6, 3, 24) * .00016 + p * .00008, .045 + f * .30 + p * .3, size=1.0, ao_k=0)


@mat(.50, "cheveux feutrés", 1024)
def cheveux_feutres():
    """Hair matted by the years, V along the locks: dark strands crossing, grey ones, dust, bits of straw."""
    n = 1024; u, v = grid(n); W = spectral(n, 9511, 2.6, 1, 10) * .035 + spectral(n, 9512, 2.2, 3, 30) * .010; h = 0; g_ = np.zeros((n, n), np.float32)
    for i, (k, q) in enumerate(((9, 1.0), (31, .6), (96, .35))):
        t = (u + W * (1 + .4 * i)) * k; j = np.floor(t); fr = np.abs(t - j - .5) * 2; al = (np.sin(j * 12.9898 + i) * 43758.5453) % 1; h = h + q * (np.sqrt(np.clip(1 - fr ** 2, 0, 1)) * (.55 + .45 * al)); g_ = g_ + (al - .5) * q
    fi = spectral(n, 9513, 1.0, 40, None, (1, .04)); h = h + fi * .12; hn = norm01(h); c = mix(rgb(20, 16, 13), rgb(70, 60, 50), np.clip(hn * .8 + g_ * .35, 0, 1)); c = mix(c, rgb(132, 124, 112), smooth(norm01(fi + g_), .74, .92) * .5); c = mix(c, rgb(92, 78, 58), smooth(norm01(spectral(n, 9514, 1.8, 4)), .6, .9) * .4); pa = brins(n, 9515, 60, .022, .0012, .5); c = mix(c, rgb(128, 102, 60), pa * .8); save("cheveux_feutres", c, hn * .0030 + pa * .0004, .60 + .2 * (1 - hn), size=.50, ao_k=1.0)


@mat(.80, "calcite (stalactites)", 1024)
def calcite():
    """Dripstone, V along the drip: ripples, milky and ochre bands, a wet film."""
    n = 1024; u, v = grid(n); a = norm01(spectral(n, 9401, 2.2, 2, None, (1, .15))); W = spectral(n, 9402, 2.6, 1, 8, (1, .5)); rid = (np.sin((v * 30 + W * .55) * 2 * np.pi) * .5 + .5) ** 1.4; b = norm01(spectral(n, 9403, 1.7, 8)); g_ = spectral(n, 9404, .9, 70); c = mix(rgb(182, 168, 140), rgb(138, 110, 76), a) * (.86 + .06 * rid + .16 * b + g_ * .03)[..., None]; c = mix(c, rgb(66, 58, 48), smooth(b, .60, .9) * .55); c = mix(c, rgb(112, 62, 34), smooth(a, .74, .92) * .5); h = rid * .0009 + b * .0024 + a * .0020 + g_ * .00004; save("calcite", c, h, .34 + b * .22 - rid * .05, size=.80, ao_k=.9)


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
