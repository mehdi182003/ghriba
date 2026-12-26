"""What the player's hands and clothes look like, outside Unreal: called by prepare_joueuse.py, writes build/unreal/joueuse/tex/<name>_{albedo,normal,orm}.png.

The hands are painted on their own unfolded skin. Wool, ribs, denim and leather are small patterns that repeat, at their real size: SIZE says how many metres one image covers.
The relief is already turned for Unreal (green down).
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import mains
from champ import F, Peau, cells, mix, noise, srgb, ss
from prepare_joueuse import OUT, hand

SIZE = dict(joueuse_main=1.0, joueuse_maille=.096, joueuse_cotes=.096, joueuse_jean=.100, joueuse_cuir=.200)
A = lambda *a: np.array(a, F)


def save(name, col, nor, occ, ro, met=None):
    d = os.path.join(OUT, "tex"); os.makedirs(d, exist_ok=True); nor = nor.copy(); nor[..., 1] *= -1; nor /= np.linalg.norm(nor, axis=-1, keepdims=True)
    for k, a in dict(albedo=srgb(np.clip(col, .002, 1)), normal=nor * .5 + .5, orm=np.stack([np.clip(occ, 0, 1), np.clip(ro, .04, 1), np.zeros_like(occ) if met is None else met], -1)).items():
        Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(d, "%s_%s.png" % (name, k)), compress_level=3)
    print("  texture", name, col.shape[0], flush=True)


# ------------------------------------------------------------------ skin
def peau(C, n=2048):
    """A young hand that has been out in the cold: even skin, red knuckles and finger ends, paler palm, clean short nails."""
    h = hand(C); c = Peau(h["uv"], h["f"], h["R"].astype(F), h["P"].astype(F), n, np.c_[h["nail"], h["cat"]].astype(F)); r = c.rest; nail = c.extra[:, 0]; J, wr, el = C.main[4:]; _, fine, k = mains.relief_main(r, (J, wr, el)); near, fing, side = k["near"], k["fing"].astype(F), k["side"]
    n1, n2, n3 = noise(r, 30, 501, 4), noise(r, 95, 502, 4), noise(r, 380, 503, 3); back = ss(side, -.35, .35); ong = ss(nail, .42, .62); skin = 1 - ong; bout = np.zeros(len(r), F); lune = np.zeros(len(r), F); bord = np.zeros(len(r), F)
    for i in list(range(4)) + ["t"]:
        a, b = np.array(J[i][2], float), np.array(J[i][3], float); d = (b - a) / np.linalg.norm(b - a); dist = np.linalg.norm(r - (a + b) / 2, axis=1); m = dist < .020; t = (r[m] - a) @ d / np.linalg.norm(b - a); bout[m] = np.maximum(bout[m], ss(t, .35, 1.0)); o = m & (ong > .5)
        if o.any():
            q = (r[o] - a) @ d; lo, hi = np.quantile(q, .01), np.quantile(q, .99); s = (q - lo) / (hi - lo); lune[o] = 1 - ss(s + .06 * np.abs(n2[o]), .10, .24); bord[o] = ss(s, .86, .93)
    col = np.broadcast_to(A(.470, .262, .172), (len(r), 3)).copy(); mix(col, 1 - back, (.560, .330, .240)); mix(col, ss(n1, -.4, .6) * .30, (.400, .205, .128)); mix(col, ss(n2, -.1, .7) * .22, (.560, .300, .215)); mix(col, ss(n3, .1, .8) * .10, (.360, .180, .115))
    art = np.exp(-(near / .0095) ** 2) * back * np.maximum(fing, .55); mix(col, art * .42, (.470, .170, .115)); mix(col, bout * .38 * (.5 + .5 * back), (.560, .205, .160)); mix(col, (1 - back) * ss(n2 + n1, -.2, .7) * .30, (.590, .270, .205))
    v = k["vein"] * back * (1 - fing); mix(col, v * .26, (.300, .215, .190)); creux = np.exp(-(near / .0042) ** 2) * fing * (1 - back); mix(col, creux * .30, (.440, .170, .115))
    # relief: the lines of the skin, the folds of the joints, very fine cells, the plate of the nail in its groove
    haut = fine * .000115 * skin * (.55 + .45 * back) + n3 * .000010 * skin; f1, f2, _ = cells(r, (1500, 1500, 1250), 3); haut = haut - np.exp(-((f2 - f1) / .22) ** 2) * .0000095 * skin; f1, f2, _ = cells(r, 700, 7); haut = haut - np.exp(-((f2 - f1) / .16) ** 2) * .000012 * skin * back
    g = ss(nail, .20, .50) * (1 - ss(nail, .55, .85)); haut = haut + ong * .00022 - g * .00012 + v * .00020 + noise(r, (900, 900, 160), 511, 2) * .000004 * ong
    cav, cav2 = c.cavity(haut * 1e3, .35), c.cavity(haut * 1e3, 1.3); mix(col, np.clip(-cav * 9, 0, 1) * .42 * skin, (.270, .110, .070)); mix(col, np.clip(-cav2 * 5, 0, 1) * .22 * skin, (.300, .130, .085)); mix(col, np.clip(cav * 8 - .1, 0, 1) * .12 * skin, (.640, .400, .290))
    mix(col, ong * .92, (.560, .285, .225)); mix(col, lune * ong * .45, (.660, .450, .385)); mix(col, bord * ong * .75, (.680, .560, .450)); mix(col, g * .45, (.380, .150, .105)); f1, _, i = cells(r, 230, 531); mix(col, (i > .965) * (1 - ss(f1, .10, .22)) * skin * .45, (.250, .115, .065))        # a few beauty spots
    ro = .52 + .05 * n2 + .05 * n3 - .05 * (1 - back) - .06 * art; ro = ro * skin + ong * (.30 + .04 * n3); occ = np.clip(1 - np.clip(-cav2 * 5, 0, .5) - g * .25, 0, 1); save("joueuse_main", c.full(col), Peau.normal(c, haut, 1.0), c.full(occ)[..., 0], c.full(ro)[..., 0])


# ------------------------------------------------------------------ cloth: every place of one image, wrapped at the edges
def wrapped(n, period, seed, octv=3, f=(1, 1)):
    """Noise that repeats with the image: walked on two circles."""
    y, x = np.mgrid[0:n, 0:n] / n * 2 * np.pi; r = period / (2 * np.pi); a = noise(np.stack([np.cos(x) * r * f[0], np.sin(x) * r * f[0], np.cos(y) * r * f[1]], -1).reshape(-1, 3).astype(F), 1.0, seed, octv); b = noise(np.stack([np.sin(y) * r * f[1], np.cos(x + 1) * r * f[0], np.cos(y + 2) * r * f[1]], -1).reshape(-1, 3).astype(F), 1.0, seed + 9, octv); return ((a + b) * .7).reshape(n, n)


def relief(h, size, k=1.0):
    n = h.shape[0]; dx, dy = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / (2 * size / n) * k for a in (1, 0)]; return np.stack([-dx, -dy, np.ones_like(h)], -1) / np.sqrt(1 + dx * dx + dy * dy)[..., None]


def stitches(n, cols, rows, size, seed):
    """Stocking stitch: columns of little V, each row caught in the one below. Height in metres, place along the yarn, number of the stitch."""
    y, x = np.mgrid[0:n, 0:n].astype(F) / n; w = wrapped(n, 7, seed) * .10; x, y = x * cols + w, y * rows + wrapped(n, 6, seed + 1) * .10; h = np.full((n, n), -9.0, F); al, who = np.zeros((n, n), F), np.zeros((n, n), np.int32); cx, cy = np.floor(x), np.floor(y); a = np.radians(24.0); ratio = (size / rows) / (size / cols)
    for dj in (-1, 0, 1):
        for side in (-1, 1):
            u, v = (x - cx - .5) - side * .245, (y - cy - .5 - dj) * ratio; s, t = v * np.cos(a) + u * side * np.sin(a), u * side * np.cos(a) - v * np.sin(a); L, W = 1.02 * ratio, .205; e = 1 - (np.abs(s) / L) ** 2.2 - (t / W) ** 2; z = np.sqrt(np.clip(e, 0, 1)) * .75 - .42 * (s / L) - (e <= 0) * 9; m = z > h; h = np.where(m, z, h); al = np.where(m, s * 3.4 + t * 5.0, al)
            who = np.where(m, (cx.astype(np.int32) % cols) * 977 + ((cy.astype(np.int32) + dj) % rows) * 53 + (side > 0) * 7, who)
    ply = np.sin(al * 2 * np.pi * .95); h = np.maximum(h, -.75); return h, ply, who


def laine(n=1024):
    """Thick wool spun by hand: heathered, with loose fibres, a little pilled."""
    for name, cols, rows in (("joueuse_maille", 20, 26), ("joueuse_cotes", 20, 26)):
        size = SIZE[name]; h, ply, who = stitches(n, cols, rows, size, 601 if name[-1] == "e" else 640); mm = size / cols * .36; y, x = np.mgrid[0:n, 0:n] / n; rib = 0 * x + 1
        if name == "joueuse_cotes":                                             # two columns out, two in: on the inside the stitch shows its bumps
            p = (x * cols / 4) % 1; rib = ss(np.abs(p - .25), .30, .19) + ss(np.abs(p - 1.25), .30, .19); bump = np.sin(y * rows * 2 * np.pi) * .5 + .5; h = h * (.35 + .65 * rib) + (1 - rib) * (bump * .45 - .8)
        rg = np.random.default_rng(3); t = rg.normal(0, 1, 30000)[who % 30000]; fz = wrapped(n, 120, 611, 3); fz2 = wrapped(n, 34, 621, 3); H = h * mm + ply * .000075 * (h > -.5) + fz * .000060 + (rib - 1) * .0011 * (name[-1] == "s"); H = gaussian_filter(H, .8, mode="wrap")
        col = np.broadcast_to(A(.205, .034, .036), (n, n, 3)).copy(); c = col.reshape(-1, 3); q = lambda a: np.clip(a, 0, 1).reshape(-1); mix(c, q(.5 + .22 * t), (.150, .022, .027)); mix(c, q(ss(fz2, .05, .9) * .55), (.300, .066, .060)); mix(c, q(ss(ply + fz, .2, 1.5) * .22), (.300, .075, .068)); mix(c, q(ss(fz, .75, 1.3) * .22), (.380, .150, .125))
        dark = np.clip((gaussian_filter(H, 9, mode="wrap") - H) / mm * 1.5 + .12, 0, 1); mix(c, q(dark * .75), (.035, .005, .007)); save(name, c.reshape(n, n, 3), relief(H, size, .85), 1 - dark * .75, .86 + .06 * fz)


def jean(n=1024):
    """Three-and-one twill: blue over white, uneven yarns."""
    size = SIZE["joueuse_jean"]; k = 128; y, x = np.mgrid[0:n, 0:n].astype(F) / n * k; x, y = x + wrapped(n, 9, 701) * .25, y + wrapped(n, 9, 702) * .25; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - i - .5, y - j - .5; over = (i + j) % 4 != 0; rg = np.random.default_rng(5); warp = gaussian_filter(rg.normal(0, 1, (n, k)), (60, .0), mode="wrap"); warp = warp / warp.std(); weft = rg.normal(0, 1, (k,)); ph = ((i + j) % 4 - 2) / 1.5
    H = np.where(over, np.sqrt(np.clip(1 - (fx / .56) ** 2, 0, 1)) * (1 - .30 * np.clip(np.abs(ph + fy * .66), 0, 1) ** 2), np.sqrt(np.clip(1 - (fy / .56) ** 2, 0, 1)) * .55); fz = wrapped(n, 150, 711, 3); sl = warp[np.arange(n)[:, None], i % k]
    H = gaussian_filter(H * .00020 + fz * .000030, .6, mode="wrap"); col = np.broadcast_to(A(.058, .090, .172), (n, n, 3)).copy(); c = col.reshape(-1, 3); q = lambda a: np.clip(a, 0, 1).reshape(-1); mix(c, q(.35 + .28 * sl), (.105, .155, .262)); mix(c, q(ss(fz + .3 * sl, .3, 1.2) * .5), (.210, .275, .390)); mix(c, q(~over * (.62 + .10 * weft[j % k])), (.330, .370, .420)); dark = np.clip((gaussian_filter(H, 3, mode="wrap") - H) / .00012, 0, 1); mix(c, q(dark * .55), (.020, .032, .070))
    save("joueuse_jean", c.reshape(n, n, 3), relief(H, size, .9), 1 - dark * .45, .82 + .05 * fz)


def cuir(n=1024):
    """Brown boot leather, waxed long ago: grain, creases, scuffs."""
    size = SIZE["joueuse_cuir"]; from skimage.feature import peak_local_max                       # grain: cells that repeat with the image
    from scipy.spatial import cKDTree
    rg = np.random.default_rng(8); p = rg.random((9000, 2)); P = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); y, x = np.mgrid[0:n, 0:n] / n; w = wrapped(n, 40, 801) * .004; d, _ = cKDTree(P).query(np.stack([(x + w).ravel(), (y - w).ravel()], 1), 2); e = np.exp(-((d[:, 1] - d[:, 0]) * n / 1.6) ** 2).reshape(n, n); pl = np.exp(-(wrapped(n, 5, 811, 2, (1, 2.2)) / .055) ** 2) * ss(wrapped(n, 3, 815, 2), -.1, .5); fz, big = wrapped(n, 60, 821, 4), wrapped(n, 6, 825, 4)
    H = gaussian_filter(-e * .00007 - pl * .00022 + fz * .00003, .7, mode="wrap"); col = np.broadcast_to(A(.115, .052, .026), (n, n, 3)).copy(); c = col.reshape(-1, 3); q = lambda a: np.clip(a, 0, 1).reshape(-1); mix(c, q(ss(big, -.4, .6) * .6), (.070, .030, .016)); mix(c, q(ss(fz + big, .5, 1.3) * .6), (.240, .130, .072)); mix(c, q(e * .55), (.030, .013, .008)); mix(c, q(pl * .6), (.045, .020, .012)); save("joueuse_cuir", c.reshape(n, n, 3), relief(H, size, 1.0), 1 - pl * .4 - e * .2, .50 + .10 * fz + .10 * big + .12 * pl)


def write(C):
    laine(); jean(); cuir(); peau(C)
