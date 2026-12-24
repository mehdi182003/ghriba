"""The pool of the cave, laid once from above over its rectangle (3.4 x 3 m): bank of silt with its tide lines and bare footprints, and the water.

usage: textures_mare.py    (reads the terrain of objets_sous_sol.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures_maison import *
from textures_cuisine import champ

NOMS = ("vase_mare", "eau_mare"); N_ = 2048
PAS = ((-1.62, 26.02, -.86, 1), (-1.36, 25.60, -.92, -1), (-.985, 25.30, -.72, -1), (-.870, 25.415, -.80, 1))          # bare feet: x, y, heading, side; they come to the edge


def terrain():
    """World coordinates of the pixels, signed distance to the water's edge (> 0 on the bank), depth, both in metres."""
    from scipy.ndimage import zoom, distance_transform_edt, map_coordinates
    import objets_sous_sol as o
    X, Y, H, g, w, mur, eau = o.terrain_mare(); x0, x1, y0, y1 = o.RECT; u, v = grid(N_); x, y = x0 + u * (x1 - x0), y1 - v * (y1 - y0); i, j = (x - x0) / (x1 - x0) * (X.shape[0] - 1), (y - y0) / (y1 - y0) * (X.shape[1] - 1); z = lambda q: map_coordinates(q.astype(np.float32), [i, j], order=1).astype(np.float32); W = z(w); p = (x1 - x0) / N_
    d = (distance_transform_edt(W <= 0) - distance_transform_edt(W > 0)).astype(np.float32) * p; return x.astype(np.float32), y.astype(np.float32), blur(d, 3), eau - z(np.maximum(H, H * 0 - 99))


def pied(x, y, px, py, cap, cote, k=1.0):
    """Sole of a bare foot, long and thin: 1 where it pressed."""
    dx, dy = x - px, y - py; a, b = dx * math.cos(cap) + dy * math.sin(cap), -dx * math.sin(cap) + dy * math.cos(cap); a, b = a / k, b / k * cote; s = np.full(x.shape, 9.0, np.float32)      # a forward, b outwards
    for ca, cb, ra, rb in ((-.095, .000, .034, .028), (-.045, .009, .055, .023), (.010, .009, .052, .029), (.055, .002, .036, .041), (.108, -.026, .019, .013), (.120, -.003, .015, .0085), (.113, .013, .014, .0078), (.102, .026, .013, .0072), (.088, .037, .012, .0068)):
        s = np.minimum(s, (np.hypot((a - ca) / ra, (b - cb) / rb) - 1) * min(ra, rb))
    return s * k


@mat(3.4, "nouvelle matière : vase autour de la mare, posée d'en haut sur 3,4 x 3 m", N_, True)
def vase_mare():
    """Silt left by floods: black and shining by the water, tide lines of scum, cracked where it dried, then the clay of the cave. Four prints of bare feet come to the edge; none go back."""
    from PIL import Image
    n = N_; x, y, d, prof = terrain(); im = lambda k: np.asarray(Image.open(os.path.join(OUT, "sol_caverne_%s.webp" % k)).convert("RGB"), np.float32) / 255; S = im("albedo"); ii, jj = ((1 - (y / 2.0) % 1) * (S.shape[0] - 1)).astype(int), (((x / 2.0) % 1) * (S.shape[1] - 1)).astype(int); base = S[ii, jj] ** 1.0; rug = im("orm")[ii, jj][..., 1]
    a, b, c_, f = champ(n, 14501, 2.2, 2), champ(n, 14502, 1.9, 8), champ(n, 14503, 1.3, 60), spectral(n, 14504, 1.0, 120); e = d + (a - .5) * .16 + (b - .5) * .05; limon = 1 - smooth(e, .30, .52); mou = 1 - smooth(e, .02, .26); C = mix(base, mix(rgb(92, 77, 56), rgb(72, 58, 41), a) * (1 + f * .03)[..., None], limon * .92)
    H = f * .00012 + (1 - limon) * ((S[ii, jj].mean(-1) - S.mean()) * .010) + spectral(n, 14505, 2.4, 6, 60) * .0009 * limon; dv, iv = voronoi(n, 2400, 14506, 2, wobble=.0016); fe = (1 - smooth(dv[..., 1] - dv[..., 0], .0004, .0013)) * smooth(e, .17, .27) * (1 - smooth(e, .40, .50)) * smooth(b, .30, .55); C = mix(C, rgb(38, 29, 20), fe * .85); H = H - fe * .0045; C = C * (1 + .10 * smooth(e, .17, .27) * (1 - smooth(e, .40, .50)))[..., None]
    for q, l, k in ((.028, .0045, .85), (.085, .0040, .55), (.150, .0055, .70), (.255, .0050, .50)):                                                  # each flood left its line
        t = np.exp(-((d + (b - .5) * .030 + (a - .5) * .05 - q) / l) ** 2) * smooth(c_ * .6 + b * .5, .34, .62); C = mix(C, rgb(142, 128, 98), t * k * .62); H = H + t * .0010
    br = brins(n, 14507, 260, .010, .00045, .9) * np.exp(-((e - .11) / .075) ** 2); br = np.clip(br, 0, 1); C = mix(C, rgb(124, 100, 62), br * .8); H = H + br * .0012
    noir = 1 - smooth(e, -.02, .10); C = C * (1 - .52 * mou - .10 * noir)[..., None]; brill = mou * .60 + noir * .10; R = rug * (1 - limon) + .86 * limon; R = R - brill * (.72 + .22 * (c_ - .5)); eau_ = np.zeros((n, n), np.float32)
    for px, py, cap, s in PAS:                                                 # weight on the ball and the toes; mud squeezed up round them, water seeping in
        q = pied(x, y, px, py, cap, s, 1.06) + (c_ - .5) * .0026; m = 1 - smooth(q, -.0045, .0010); bo = np.exp(-((q - .0050) / .0035) ** 2); H = H - m * .0125 + bo * .0042; C = C * (1 - .40 * m + .03 * bo)[..., None]; eau_ = np.maximum(eau_, (1 - smooth(q + (b - .5) * .012, -.018, -.010)) * (1 - smooth(d, .10, .34)))
    R = R * (1 - eau_) + .05 * eau_; C = C * (1 - .45 * eau_)[..., None]; H = blur(H, .6)
    save("vase_mare", C, H * 1.0, np.clip(R, .05, 1), size=3.4, ao_k=1.2)


@mat(3.4, "nouvelle matière : eau de la mare, posée d'en haut sur 3,4 x 3 m", N_, True)
def eau_mare():
    """Black water that never moves: silt showing through at the edge, dust and rafts of lime gathered along the bank, one drop falling now and then."""
    n = N_; x, y, d, prof = terrain(); i = np.maximum(-d, 0); a, b, c_ = champ(n, 14511, 2.4, 2), champ(n, 14512, 2.0, 7), champ(n, 14513, 1.0, 50); C = mix(rgb(34, 27, 18), rgb(15, 13, 10), smooth(i + (a - .5) * .06, .0, .12)); C = mix(C, rgb(5, 5, 5), smooth(i + (a - .5) * .10, .10, .34))
    po = smooth(b * .55 + a * .30 + .55 * (1 - smooth(i, 0, .16)), .74, 1.05) * (.35 + .65 * smooth(c_, .35, .7)); C = mix(C, rgb(96, 84, 62), po * .42); dv, iv = voronoi(n, 1700, 14514, 1, wobble=.004); r = np.random.default_rng(14515).random((1700, 3)).astype(np.float32)[iv]; raf = (1 - smooth(dv[..., 0], .0016 + .0055 * r[..., 1], .0022 + .0058 * r[..., 1])) * (r[..., 0] < .05 + .30 * (1 - smooth(i, .02, .20)) * smooth(a, .45, .7)); C = mix(C, rgb(150, 140, 116) * (.8 + .3 * r[..., 2])[..., None], raf * .72); br = np.clip(brins(n, 14516, 90, .010, .00045, .9), 0, 1) * (1 - smooth(i, .0, .22)); C = mix(C, rgb(122, 98, 60), br * .85)
    H = spectral(n, 14517, 3.0, 1, 6) * .00035
    for px, py, R_, am in ((-.12, 24.75, .20, 1.0),):                          # under the tip of a stalactite
        q = np.hypot(x - px, y - py); H = H + am * .0012 * np.sin(q / R_ * 34) * np.exp(-((q / R_ - .55) / .34) ** 2)
    save("eau_mare", C, H + raf * .0006 + br * .0004, np.clip(.028 + po * .20 + raf * .7 + br * .5, 0, 1), size=3.4, ao_k=0)


if __name__ == "__main__":
    for k in sys.argv[1:] or NOMS:
        globals()[k](); print(k, flush=True)
