"""Generates every PBR texture of the game from scratch (no photo source).

usage: make_textures.py [name ...]   -> game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import sys, os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from noise import *

OUT = os.path.join(os.path.dirname(__file__), "../game/assets/textures")
N = 2048
MATS = {}


def mat(size):
    def deco(f):
        MATS[f.__name__] = (f, size)
        return f
    return deco


def save(name, albedo, h, rough, metal=None, size=2.0, ao_k=1.0, nk=1.0, alpha=None):
    p = os.path.join(OUT, name)
    a = np.clip(albedo, 0, 1)
    if alpha is not None:
        a = np.dstack([a, alpha])
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(p + "_albedo.webp", quality=90, method=4)
    n = normal_from_height(h, size, nk)
    Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(p + "_normal.webp", quality=93, method=4)
    ao = ao_from_height(h, size, ao_k)
    m = np.zeros_like(h) if metal is None else metal
    orm = np.stack([ao, np.clip(rough, 0.04, 1), m], -1)
    Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).save(p + "_orm.webp", quality=90, method=4)
    print("ok", name, flush=True)


# ---------------------------------------------------------------- floors
@mat(1.6)
def carreaux(n=N):
    """Encaustic cement tiles, 20 cm, eight-pointed star: original pattern."""
    g = 8
    u, v = grid(n)
    tu, tv = (u * g) % 1 * 2 - 1, (v * g) % 1 * 2 - 1
    ti, tj = (u * g).astype(int), (v * g).astype(int)
    rng = np.random.default_rng(5)
    rnd = rng.random((g, g, 4)).astype(np.float32)[tj, ti]
    wob = spectral(n, 1, 1.5, 20, 200) * 0.006
    x, y = np.abs(tu + wob), np.abs(tv + wob)
    sq, di = np.maximum(x, y), (x + y) / np.sqrt(2)
    star = np.minimum(sq, di)                       # two overlapping squares
    cream, ox, ink, ochre = rgb(176, 160, 130), rgb(104, 42, 34), rgb(42, 46, 50), rgb(158, 112, 58)
    c = np.broadcast_to(cream, (n, n, 3)).copy()
    aa = 0.02
    def put(mask, col):
        nonlocal c
        c = mix(c, col, mask)
    put(1 - smooth(star, .58, .58 + aa), ox)
    put(1 - smooth(star, .47, .47 + aa), cream)
    put(1 - smooth(star, .40, .40 + aa), ink)
    r = np.hypot(tu, tv)
    ang = np.arctan2(tv, tu)
    petal = r / (0.24 + 0.09 * np.cos(ang * 8))
    put(1 - smooth(petal, 1, 1.08), ochre)
    put(1 - smooth(r, .09, .11), cream)
    cx, cy = 1 - x, 1 - y                           # quarter motifs at corners
    cd = np.hypot(cx, cy)
    put(1 - smooth(cd, .50, .50 + aa), ink)
    put(1 - smooth(cd, .43, .43 + aa), cream)
    put(1 - smooth(np.minimum(np.maximum(cx, cy), (cx + cy) / np.sqrt(2)), .27, .29), ox)
    put(1 - smooth(cd, .12, .14), ochre)
    fade = norm01(spectral(n, 2, 2.2, 1))
    grain = spectral(n, 3, 0.6, 60)
    c = c * (0.86 + 0.24 * rnd[..., :1]) + (rnd[..., 1:] - .5) * 0.03
    c = mix(c, c.mean(-1, keepdims=True) * rgb(235, 222, 200) * 1.15, fade * 0.45)
    c = c * (1 + grain[..., None] * 0.035)
    edge = 1 - sq
    grout = 1 - smooth(edge, 0.008, 0.024)
    chipn = norm01(spectral(n, 4, 1.8, 10))
    chip = smooth(chipn - edge * 5.5, .52, .60)
    crk = np.zeros((n, n), np.float32)
    broken = (rnd[..., 3] > 0.80)
    cr = cracks(n, 60, 9, .0016, .010, .9)
    crk = cr * broken
    dirt = norm01(spectral(n, 6, 2.0, 2)) * .6 + norm01(blur(grout, 14)) * .5
    c = mix(c, rgb(120, 106, 86) * (0.8 + .3 * chipn[..., None]), chip)
    c = mix(c, rgb(34, 29, 24), np.clip(grout + crk, 0, 1) * .9)
    c = mix(c, rgb(52, 43, 33), np.clip(dirt - .38, 0, 1) * .85)
    tilt = ((tu * (rnd[..., 1] - .5) + tv * (rnd[..., 2] - .5)) * .0012 + rnd[..., 0] * .0007)
    h = tilt - grout * .0022 - chip * .0016 - crk * .0015 + grain * .00003
    wet = smooth(norm01(spectral(n, 8, 2.8, 1, 10)), .45, .8)
    rough = .50 - wet * .22 + dirt * .22 + grain * .02 + grout * .3 + chip * .35
    save("carreaux", c, h, rough, size=1.6, ao_k=.6)


@mat(1.6)
def granito(n=N):
    """Terrazzo slabs, 40 cm, the floor of half the houses in Algeria."""
    rng = np.random.default_rng(11)
    base = np.broadcast_to(rgb(138, 128, 112), (n, n, 3)).copy()
    pal = np.stack([rgb(196, 186, 168), rgb(92, 74, 60), rgb(150, 92, 66), rgb(60, 58, 56), rgb(170, 150, 120), rgb(212, 206, 194)])
    chips = np.zeros((n, n), np.float32)
    for cnt, thr, sd in ((9000, .0040, 1), (30000, .0020, 2)):
        d, i = voronoi(n, cnt, 20 + sd, 2, wobble=.0012)
        m = smooth(d[..., 1] - d[..., 0], thr * .25, thr * .4) * (rng.random(cnt)[i] > .55)
        col = pal[rng.integers(0, len(pal), cnt)][i] * (0.85 + .3 * rng.random(cnt)[i])[..., None]
        base = mix(base, col, m * .6)
        chips = np.maximum(chips, m)
    u, v = grid(n)
    e = np.minimum(np.abs((u * 4) % 1 - .5), np.abs((v * 4) % 1 - .5))
    e = np.minimum(.5 - np.abs((u * 4) % 1 - .5), .5 - np.abs((v * 4) % 1 - .5))
    grout = 1 - smooth(e, .003, .008)
    tint = rng.random((4, 4)).astype(np.float32)[(v * 4).astype(int), (u * 4).astype(int)]
    dirt = norm01(spectral(n, 12, 2.2, 1))
    base *= (.9 + .15 * tint)[..., None]
    base = mix(base, rgb(46, 38, 30), np.clip(dirt * 1.1 - .45, 0, 1) * .75)
    crk = cracks(n, 14, 15, .0008, .015, .45)
    base = mix(base, rgb(30, 26, 22), np.clip(grout * .85 + crk, 0, 1))
    scr = np.clip(spectral(n, 13, .4, 30, None, (1, .06)) - 2.2, 0, 1)
    h = -grout * .0015 - crk * .0008 + tint * .0004 - scr * .0001
    rough = .24 + dirt * .38 + grout * .4 + scr * .2
    save("granito", base, h, rough, size=1.6, ao_k=.5)


@mat(2.0)
def terre_battue(n=N):
    """Beaten earth floor polished by generations of feet."""
    big = spectral(n, 31, 2.6, 1, 14)
    fine = spectral(n, 32, 1.3, 14)
    d, i = voronoi(n, 900, 33, 1, wobble=.004)
    rng = np.random.default_rng(3)
    rad = rng.random(900)[i] ** 4 * .013
    peb = np.clip(1 - d[..., 0] / np.maximum(rad, 1e-5), 0, 1) * (rad > .003)
    pebh = np.sqrt(peb)
    crk = cracks(n, 160, 34, .0022, .012, .55)
    c = mix(rgb(74, 56, 40), rgb(116, 92, 66), norm01(big + fine * .5))
    c = c * (1 + fine[..., None] * .06)
    c = mix(c, (rgb(128, 116, 100) * (.7 + .5 * rng.random(900)[i])[..., None]), smooth(peb, .02, .2))
    c = mix(c, rgb(28, 21, 16), crk * .85)
    s, sh = straw(n, 900, 35, 14, 46)
    c = mix(c, rgb(158, 130, 78) * (.6 + .5 * sh[..., None]), s * .85)
    h = big * .0045 + fine * .00075 + pebh * .006 - crk * .004 + s * .0014
    rough = .93 - smooth(norm01(big), .5, 1) * .22 - s * .1
    save("terre_battue", c, h, rough, size=2.0, ao_k=1.0)


def straw(n, count, seed, l0, l1):
    """Scattered straw / fibres. Returns coverage and per-fibre shade."""
    rng = np.random.default_rng(seed)
    im = Image.new("F", (n, n), 0)
    sh = Image.new("F", (n, n), 0)
    di, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for _ in range(count):
        x, y, a, l = rng.random() * n, rng.random() * n, rng.random() * np.pi, rng.uniform(l0, l1)
        b = a + rng.normal(0, .25)
        s = float(rng.random())
        p = [(x, y), (x + np.cos(a) * l, y + np.sin(a) * l), (x + np.cos(a) * l + np.cos(b) * l, y + np.sin(a) * l + np.sin(b) * l)]
        w = int(rng.integers(2, 5))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                q = [(px + ox, py + oy) for px, py in p]
                if max(t[0] for t in q) < 0 or min(t[0] for t in q) > n or max(t[1] for t in q) < 0 or min(t[1] for t in q) > n:
                    continue
                di.line(q, fill=1.0, width=w)
                ds.line(q, fill=s, width=w)
    return blur(np.array(im), .8), np.array(sh)


# ---------------------------------------------------------------- walls
@mat(2.0)
def enduit(n=N):
    """Old limewash on plaster, damp and yellowed."""
    big = norm01(spectral(n, 41, 2.6, 1))
    trowel = spectral(n, 42, 2.0, 3, 60, (1, .5))
    fine = spectral(n, 43, .8, 60)
    c = mix(rgb(176, 166, 142), rgb(142, 126, 98), big)
    st = norm01(spectral(n, 44, 2.4, 1, 30))
    ring = np.exp(-((st - .62) / .018) ** 2) * .5 + smooth(st, .62, .75) * .35
    c = mix(c, rgb(98, 76, 46), ring * .75)
    mould = smooth(norm01(spectral(n, 45, 1.5, 6)) * .6 + norm01(spectral(n, 46, 2.6, 1, 8)) * .6, .74, .92)
    c = mix(c, rgb(42, 44, 36), mould * .7)
    crk = cracks(n, 22, 47, .0007, .02, .5)
    c = mix(c, rgb(50, 42, 33), crk * .85)
    c *= 1 + fine[..., None] * .025
    h = trowel * .0009 + fine * .00006 - crk * .002
    save("enduit", c, h, .88 - ring * .12 + fine * .02, size=2.0)


@mat(2.0)
def peinture(n=N):
    """Glossy green oil paint of the lower wall, brush marks and grime."""
    brush = spectral(n, 51, 1.4, 30, 500, (.07, 1))
    orange = spectral(n, 52, 1.6, 40, 260)
    big = norm01(spectral(n, 53, 2.5, 1))
    c = mix(rgb(58, 88, 74), rgb(74, 102, 84), big) * (1 + brush[..., None] * .025)
    run = norm01(spectral(n, 54, 1.8, 6, None, (1, .045)))
    c = mix(c, rgb(46, 40, 28), smooth(run, .55, .95) * .6)
    greasy = norm01(spectral(n, 55, 2.0, 2))
    c = mix(c, rgb(40, 42, 32), smooth(greasy, .5, .9) * .45)
    crk = cracks(n, 420, 56, .0009, .006, .35)
    c = mix(c, rgb(24, 26, 20), crk * .8)
    h = brush * .00006 + orange * .00006 - crk * .0004
    save("peinture", c, h, .27 + smooth(greasy, .3, .9) * .33 + smooth(run, .5, 1) * .15 + crk * .3, size=2.0)


@mat(2.0)
def platre_nu(n=N):
    """What is under the paint: sandy brown render."""
    sand = spectral(n, 61, .7, 90)
    mid = spectral(n, 62, 1.9, 6, 120)
    c = mix(rgb(128, 108, 82), rgb(92, 76, 58), norm01(mid)) * (1 + sand[..., None] * .07)
    d, _ = voronoi(n, 2600, 63, 1)
    pit = np.clip(1 - d[..., 0] / .003, 0, 1)
    crk = cracks(n, 70, 64, .0014, .015, .5)
    c = mix(c, rgb(44, 36, 28), np.clip(crk + pit * .6, 0, 1) * .8)
    h = mid * .0010 + sand * .0002 - pit * .0015 - crk * .003
    save("platre_nu", c, h, np.full((n, n), .95, np.float32), size=2.0)


def ecaille(n=N):
    """Peel field used by the wall shader. R: chip threshold, G: slow damp field, B: drips."""
    a = norm01(spectral(n, 71, 1.7, 3)) * .62 + norm01(spectral(n, 72, 2.6, 1, 8)) * .38
    d, i = voronoi(n, 700, 73, 2, wobble=.008)
    rng = np.random.default_rng(7)
    flakes = rng.random(700).astype(np.float32)[i]
    r = norm01(a * .8 + flakes * .2 * smooth(d[..., 1] - d[..., 0], 0, .006))
    g = norm01(spectral(n, 74, 2.8, 1, 10))
    b = norm01(spectral(n, 75, 1.7, 3, None, (1, .05)))
    Image.fromarray((np.stack([r, g, b], -1) * 255).astype(np.uint8)).save(os.path.join(OUT, "ecaille.webp"), quality=95)
    print("ok ecaille")


@mat(2.5)
def chaux(n=N):
    """Whitewash over earth and straw, smoothed by hand (axxam walls)."""
    hand = spectral(n, 81, 2.4, 3, 40)
    ridg = spectral(n, 82, 1.8, 10, 160, (1, .35))
    ridg = warp(ridg, hand * 26, np.roll(hand, 400, 0) * 26)
    fine = spectral(n, 83, .9, 60)
    s, sh = straw(n, 1500, 84, 10, 34)
    lost = norm01(norm01(spectral(n, 85, 2.0, 2)) + norm01(hand) * .25)
    bare = smooth(lost, .64, .70)
    c = mix(rgb(188, 176, 152), rgb(150, 134, 106), norm01(spectral(n, 86, 2.4, 1)))
    smoke = norm01(spectral(n, 87, 2.7, 1, 12))
    c = mix(c, rgb(74, 62, 48), smooth(smoke, .45, 1) * .55)
    earth = mix(rgb(112, 84, 58), rgb(82, 60, 42), norm01(ridg)) * (1 + fine[..., None] * .05)
    c = mix(c, earth, bare)
    c = mix(c, rgb(150, 122, 74) * (.55 + .5 * sh[..., None]), s * (.25 + .6 * bare))
    crk = cracks(n, 90, 88, .0016, .018, .5)
    c = mix(c, rgb(38, 29, 21), crk * .9)
    c *= 1 + fine[..., None] * .03
    h = hand * .0045 + ridg * .0011 + fine * .00016 - bare * .0022 - crk * .004 + s * .0009
    save("chaux", c, h, .93 - (1 - bare) * .06 + fine * .01, size=2.5, ao_k=.8)


@mat(2.0)
def pierre(n=N):
    """Schist and limestone rubble with earth mortar."""
    d, i = voronoi(n, 120, 91, 2, stretch=(1, 1.9), wobble=.006, jitter=.85)
    cnt = 121
    rng = np.random.default_rng(9)
    gap = d[..., 1] - d[..., 0]
    st = smooth(gap, .010, .040)
    rnd = rng.random((400, 3)).astype(np.float32)[i]
    fine = spectral(n, 92, 1.5, 12)
    strat = spectral(n, 93, 1.7, 6, 200, (.12, 1))
    c = mix(rgb(104, 98, 88), rgb(138, 122, 96), rnd[..., 0]) * (.75 + .45 * rnd[..., 1:2])
    c = c * (1 + fine[..., None] * .09 + strat[..., None] * .07)
    mort = mix(rgb(86, 68, 48), rgb(112, 90, 64), norm01(fine))
    c = mix(mort, c, st)
    c = mix(c, rgb(46, 50, 34), smooth(norm01(spectral(n, 94, 2, 3)), .62, .9) * .45)
    h = st * (.018 + rnd[..., 2] * .014) + np.sqrt(np.clip(gap, 0, .12)) * .03 + fine * .0016 * (.4 + st) + strat * .0012 * st
    save("pierre", c, h, .90 - st * .10, size=2.0, ao_k=.55, nk=.8)


# ---------------------------------------------------------------- wood
def wood_fields(n, seed, planks):
    """Grain along V. Returns ring pattern, fibre, plank id, plank edge."""
    u, v = grid(n)
    pid = (u * planks).astype(int) % planks
    rng = np.random.default_rng(seed)
    off = rng.random((planks, 3)).astype(np.float32)
    lo = spectral(n, seed, 2.6, 1, 10, (1, .16))
    sh = (off[pid, 0] * n).astype(int)
    yy = (np.mgrid[0:n, 0:n][0] + sh) % n
    lo = lo[yy, np.mgrid[0:n, 0:n][1]]
    ucoord = (u * planks) % 1
    knotx, knoty = off[pid, 1] * .6 + .2, off[pid, 2]
    dy = (v - knoty + .5) % 1 - .5
    kd = np.sqrt(((ucoord - knotx) / planks) ** 2 + (dy * .45) ** 2)
    k = np.exp(-(kd / .016) ** 2)
    ring = np.sin((ucoord * 28 / planks ** .5 + lo * 2.2 + k * 6 + off[pid, 0] * 9) * 2 * np.pi * .8)
    fibre = spectral(n, seed + 1, 1.0, 20, None, (1, .025))
    fibre = fibre[yy, np.mgrid[0:n, 0:n][1]]
    e = np.minimum(ucoord, 1 - ucoord) / planks
    return ring, fibre, off[pid], e, k


@mat(1.0)
def bois_vieux(n=N):
    """Chestnut beams and planks, dry, split, smoke-blackened."""
    ring, fib, off, e, k = wood_fields(n, 101, 4)
    c = mix(rgb(58, 41, 28), rgb(98, 73, 50), norm01(ring * .55 + fib * .55)) * (.78 + .4 * off[..., :1])
    split = np.clip(spectral(n, 103, 1.9, 5, 120, (1, .02)) - 1.75, 0, 1)
    split = smooth(split, 0, .35)
    gap = 1 - smooth(e, .0008, .003)
    c = mix(c, rgb(14, 10, 8), np.clip(split * .9 + gap, 0, 1))
    c = mix(c, rgb(26, 20, 16), k * .8)
    grey = norm01(spectral(n, 104, 2.2, 1))
    c = mix(c, c.mean(-1, keepdims=True) * rgb(255, 246, 232) * 1.05, grey * .5)
    d, i = voronoi(n, 420, 105, 1)
    worm = smooth(.0022 - d[..., 0], 0, .0006)
    c = mix(c, rgb(10, 8, 6), worm)
    h = ring * .00035 + fib * .00042 - split * .004 - gap * .004 - worm * .002
    save("bois_vieux", c, h, .80 + fib * .04 + split * .1, size=1.0, ao_k=.8)


@mat(1.0)
def bois_verni(n=N):
    """Dark varnished furniture wood."""
    ring, fib, off, e, k = wood_fields(n, 111, 1)
    c = mix(rgb(58, 27, 15), rgb(98, 50, 27), norm01(ring * .8 + fib * .35))
    wear = smooth(norm01(spectral(n, 112, 2, 2)), .66, .9)
    c = mix(c, rgb(120, 82, 52), wear * .4)
    scr = np.clip(spectral(n, 113, .6, 20, None, (.08, 1)) - 2.4, 0, 1)
    c = mix(c, rgb(138, 104, 72), scr)
    dust = norm01(spectral(n, 114, 1.6, 3))
    c = mix(c, rgb(120, 108, 92), dust * .16)
    save("bois_verni", c, fib * .00006 - scr * .0002, .26 + wear * .3 + dust * .22, size=1.0)


# ---------------------------------------------------------------- props
@mat(1.0)
def argile(n=N):
    """Hand-built, sun-dried clay (ikufan jars, hearth, benches)."""
    hand = spectral(n, 121, 2.2, 3, 30)
    wipe = spectral(n, 122, 1.6, 12, 260, (.18, 1))
    fine = spectral(n, 123, .9, 50)
    c = mix(rgb(148, 112, 80), rgb(112, 80, 56), norm01(hand + wipe * .5)) * (1 + fine[..., None] * .045)
    wash = smooth(norm01(spectral(n, 124, 2.2, 2) + wipe * .4), .38, .62)
    c = mix(c, rgb(178, 162, 134), wash * .6)
    crk = cracks(n, 60, 125, .0022, .02, .6)
    c = mix(c, rgb(46, 32, 24), crk * .9)
    soot = norm01(spectral(n, 126, 2.5, 1, 10))
    c = mix(c, rgb(48, 39, 32), smooth(soot, .55, 1) * .5)
    s, sh = straw(n, 260, 127, 16, 44)
    c = mix(c, rgb(150, 122, 76) * (.6 + .4 * sh[..., None]), s * .5)
    h = hand * .0016 + wipe * .0005 + fine * .00009 - crk * .0024 - s * .0006
    save("argile", c, h, .88 - wash * .06, size=1.0)


@mat(1.0)
def metal_peint(n=N):
    """Painted sheet steel, rust blooming through."""
    pit = spectral(n, 131, 1.5, 8)
    f = norm01(norm01(spectral(n, 132, 2.0, 2)) + norm01(pit) * .5)
    rust = smooth(f, .60, .66)
    paint = rgb(72, 62, 50) * (1 + spectral(n, 133, 1.4, 20)[..., None] * .03)
    rc = mix(rgb(96, 46, 22), rgb(48, 26, 18), norm01(pit))
    run = smooth(norm01(spectral(n, 134, 1.8, 6, None, (1, .04))), .55, 1) * .5
    c = mix(paint, rc, np.clip(rust + run * .7, 0, 1))
    h = -rust * .0005 + pit * .00012 * (rust + .15)
    save("metal_peint", c, h, .42 + rust * .42 + run * .2, (1 - rust) * .0, size=1.0)


@mat(.25)
def argent(n=1024):
    """Tarnished Kabyle silver."""
    a = norm01(spectral(n, 141, 2.6, 2))
    sc = spectral(n, 142, .8, 20)
    c = mix(rgb(196, 190, 178), rgb(58, 52, 46), smooth(a, .3, 1.1))
    save("argent", c, sc * .000012, .28 + a * .35, np.full((n, n), 1, np.float32), size=.25)


@mat(.5)
def cuivre(n=1024):
    """Chased brass tray: concentric original ornament is in the mesh UVs."""
    a = norm01(spectral(n, 151, 2.7, 2))
    c = mix(rgb(168, 122, 68), rgb(74, 50, 30), smooth(a, .25, 1.05))
    verd = smooth(norm01(spectral(n, 152, 1.6, 4)), .78, .95)
    c = mix(c, rgb(66, 110, 92), verd * .7)
    d, _ = voronoi(n, 900, 153, 1, jitter=.3)
    h = -smooth(.012 - d[..., 0], 0, .006) * .0004
    save("cuivre", c, h, .30 + a * .3 + verd * .4, 1 - verd * .8, size=.5)


@mat(.5)
def velours(n=N):
    """Worn 80s crushed velvet of the salon benches, big floral repeat."""
    u, v = grid(n)
    c = np.broadcast_to(rgb(92, 40, 26), (n, n, 3)).copy()
    def flower(cx, cy, r, k, col, rot=0):
        nonlocal c
        dx, dy = (u - cx + .5) % 1 - .5, (v - cy + .5) % 1 - .5
        rr, a = np.hypot(dx, dy), np.arctan2(dy, dx) + rot
        m = rr / (r * (.72 + .28 * np.cos(a * k)))
        c = mix(c, col, 1 - smooth(m, .94, 1.02))
    for cx, cy, s in ((.25, .25, 1), (.75, .75, 1), (.75, .25, .55), (.25, .75, .55)):
        flower(cx, cy, .20 * s, 6, rgb(150, 86, 40))
        flower(cx, cy, .15 * s, 6, rgb(70, 26, 20), .52)
        flower(cx, cy, .10 * s, 6, rgb(176, 122, 66))
        flower(cx, cy, .045 * s, 5, rgb(58, 24, 18))
    crush = spectral(n, 162, 1.8, 6, 200, (1, .5))
    pile = spectral(n, 163, .3, 200)
    worn = norm01(spectral(n, 164, 2.4, 1))
    c = c * (.82 + .28 * norm01(crush))[..., None] * (1 + pile[..., None] * .10)
    c = mix(c, rgb(112, 88, 66), smooth(worn, .5, 1) * .5)
    save("velours", c, crush * .0003 + pile * .00012, .90 - norm01(crush) * .08, size=.5)


@mat(.25)
def laine(n=1024):
    """Coarse natural wool cloth."""
    u, v = grid(n)
    w = 48
    a, b = (u * w) % 1, (v * w) % 1
    over = ((u * w).astype(int) + (v * w).astype(int)) % 2
    hh = np.where(over, np.sin(a * np.pi), np.sin(b * np.pi)).astype(np.float32)
    fuzz = spectral(n, 171, .5, 60)
    c = mix(rgb(120, 108, 88), rgb(164, 150, 124), norm01(hh + fuzz * .3))
    c = mix(c, rgb(78, 62, 44), norm01(spectral(n, 172, 2.2, 1)) * .5)
    save("laine", c, hh * .0007 + fuzz * .0001, np.full((n, n), .96, np.float32), size=.25)


@mat(.6)
def roseaux(n=N):
    """Reed ceiling laid over the joists, tied and smoked."""
    k = 26
    u, v = grid(n)
    rng = np.random.default_rng(18)
    u2 = u + spectral(n, 181, 2.8, 1, 6, (1, .4)) * .0022
    i = np.floor(u2 * k).astype(int) % k
    x = (u2 * k) % 1 * 2 - 1
    r = rng.random((k, 3)).astype(np.float32)
    prof = np.sqrt(np.clip(1 - x * x, 0, 1))
    node = np.abs((v * 2 + r[i, 0]) % 1 - .5)
    nd = np.exp(-(node / .008) ** 2)
    fib = spectral(n, 182, 1.0, 30, None, (1, .02))
    c = mix(rgb(88, 66, 38), rgb(146, 116, 70), r[i, 1]) * (1 + fib[..., None] * .06)
    c = mix(c, rgb(40, 29, 19), np.clip(nd * .8 + (1 - prof) * .9, 0, 1))
    smoke = norm01(spectral(n, 183, 2.4, 1))
    c = mix(c, rgb(24, 18, 14), .30 + .4 * smoke)
    save("roseaux", c, prof * .010 + nd * .0012 + fib * .0001, .62 + smoke * .2, size=.6, ao_k=.5, nk=.8)


# ---------------------------------------------------------------- unique images
def geo_band(w, h, rows, seed):
    """Original geometric vocabulary (lozenges, chevrons, combs) -> index map."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros((h, w), np.uint8)
    y0 = 0
    for kind, hh, p, col in rows:
        m = (yy >= y0) & (yy < y0 + hh)
        t = (yy - y0) / hh
        x = (xx / p) % 1
        tri = np.abs(x * 2 - 1)
        if kind == "fill":
            s = np.ones_like(m)
        elif kind == "zig":
            s = np.abs(t - (.15 + .7 * tri)) < .13
        elif kind == "teeth":
            s = t > tri
        elif kind == "loz":
            d = np.abs(x - .5) * 2 + np.abs(t - .5) * 2
            s = ((d < .95) & (d > .72)) | ((d < .52) & (d > .34)) | (d < .16)
        elif kind == "check":
            s = ((xx // (p / 2)) + ((yy - y0) // (hh / 3))) % 2 == 0
        elif kind == "comb":
            s = (t < .22) | ((xx % (p / 5) < p / 10) & (t < .85))
        elif kind == "x":
            s = (np.abs(tri - t) < .10) | (np.abs(tri - (1 - t)) < .10)
        out[m & s] = col
        y0 += hh
    return out


def frise(w=2048, h=768):
    """Painted wall band, red ochre and soot black, tiles horizontally. RGBA."""
    rows = [("fill", 14, 1, 1), (None, 10, 1, 0), ("teeth", 60, 64, 2), (None, 12, 1, 0), ("fill", 10, 1, 1),
            ("loz", 210, 256, 1), ("fill", 10, 1, 1), (None, 12, 1, 0), ("check", 48, 64, 2), (None, 12, 1, 0),
            ("fill", 10, 1, 1), ("x", 130, 128, 2), ("fill", 10, 1, 1), (None, 14, 1, 0), ("zig", 80, 128, 1),
            (None, 16, 1, 0), ("comb", 90, 128, 2)]
    idx = geo_band(w, h, rows, 1)
    n = w
    wx, wy = spectral(n, 201, 2.2, 6, 80)[:h] * 3.2, spectral(n, 202, 2.2, 6, 80)[:h] * 3.2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    red = map_coordinates((idx == 1).astype(np.float32), [np.clip(yy + wy, 0, h - 1), (xx + wx) % w], order=1)
    blk = map_coordinates((idx == 2).astype(np.float32), [np.clip(yy + wy, 0, h - 1), (xx + wx) % w], order=1)
    streak = norm01(spectral(n, 203, 1.4, 20, None, (.10, 1)))[:h]
    wear = norm01(spectral(n, 204, 1.7, 3))[:h]
    a = np.clip(red + blk, 0, 1) * smooth(streak * .5 + (1 - wear) * .9, .25, .62)
    c = mix(np.broadcast_to(rgb(112, 38, 24), (h, w, 3)), rgb(28, 23, 20), smooth(blk, .3, .7))
    c = c * (.8 + .35 * streak)[..., None]
    im = np.dstack([c, a * .94])
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "frise.webp"), quality=92)
    print("ok frise")


def tapis(w=1024, h=2048):
    """Hand-woven wool rug: used on the floor and, unfinished, on the loom."""
    unit = [("fill", 26, 1, 1), ("zig", 60, 128, 2), ("fill", 12, 1, 3), ("teeth", 44, 64, 1), ("fill", 22, 1, 2),
            ("loz", 190, 256, 3), ("fill", 22, 1, 2), ("check", 48, 64, 1), ("fill", 12, 1, 3), ("x", 76, 128, 1)]
    rows = unit * 4
    idx = geo_band(w, h, rows, 2)
    pal = np.stack([rgb(168, 150, 118), rgb(96, 30, 26), rgb(34, 29, 30), rgb(150, 98, 44)])
    n = h
    tx, ty = 170, 420
    yy, xx = np.mgrid[0:h, 0:w]
    qx = (np.floor(xx / w * tx) * w / tx + 2).astype(int) % w
    qy = (np.floor(yy / h * ty) * h / ty + 2).astype(int) % h
    c = pal[idx[qy, qx]]
    rng = np.random.default_rng(4)
    knot = rng.random((ty + 1, tx + 1)).astype(np.float32)[(yy / h * ty).astype(int), (xx / w * tx).astype(int)]
    row = rng.random(ty + 1).astype(np.float32)[(yy / h * ty).astype(int)]
    c = c * (.78 + .22 * knot + .16 * row)[..., None]
    fx, fy = (xx / w * tx) % 1, (yy / h * ty) % 1
    hh = (np.sin(fx * np.pi) * np.sin(fy * np.pi)).astype(np.float32)
    c *= (.55 + .5 * hh)[..., None]
    age = norm01(spectral(n, 212, 2.3, 1))[:, :w]
    c = mix(c, rgb(66, 50, 36), age * .5)
    p = os.path.join(OUT, "tapis")
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(p + "_albedo.webp", quality=90)
    hs = np.zeros((n, n), np.float32); hs[:, :w] = hh
    nm = normal_from_height(hs * .0012, 2.4)[:, :w]
    Image.fromarray(((nm * .5 + .5) * 255).astype(np.uint8)).save(p + "_normal.webp", quality=92)
    orm = np.stack([.6 + .4 * hh, np.full_like(hh, .96), np.zeros_like(hh)], -1)
    Image.fromarray((orm * 255).astype(np.uint8)).save(p + "_orm.webp", quality=88)
    print("ok tapis")


def main_henne(n=1024):
    """Hand print decal: henna gone brown, dragged downwards. RGBA."""
    u, v = grid(n)
    x, y = (u - .5) * 2, (v - .42) * 2
    def cap(ax, ay, bx, by, r0, r1):
        px, py, dx, dy = x - ax, y - ay, bx - ax, by - ay
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(px - dx * t, py - dy * t) - (r0 + (r1 - r0) * t)
    f = [cap(-.20, .0, -.33, -.50, .070, .055), cap(-.07, -.05, -.10, -.66, .073, .056), cap(.07, -.04, .11, -.62, .072, .055),
         cap(.20, .03, .32, -.42, .062, .048), cap(-.22, .28, -.52, .02, .080, .058)]
    palm = np.hypot((x) / .29, (y - .22) / .31) * .29 - .29
    d = np.minimum.reduce(f + [palm]) + spectral(n, 221, 1.8, 6) * .010
    ink = 1 - smooth(d, -.012, .012)
    tex = norm01(spectral(n, 222, 1.3, 10))
    skin = .45 + .55 * smooth(tex, .25, .6)
    hollow = 1 - .75 * np.exp(-((x / .13) ** 2 + ((y - .24) / .14) ** 2))
    a = ink * skin * hollow
    drag = np.zeros_like(a)
    cur = np.zeros(n, np.float32)
    rng = np.random.default_rng(8)
    dec = np.repeat(rng.uniform(.980, .9972, n // 8), 8).astype(np.float32)
    dec = blur(dec, 3)
    for j in range(n):
        cur = np.maximum(cur * dec, a[j])
        drag[j] = cur
    streak = norm01(spectral(n, 223, 1.2, 12, None, (1, .01)))
    a = np.maximum(a, drag * smooth(streak, .45, .8) * .8)
    fadeb = 1 - smooth(v, .8, .98)
    c = mix(np.broadcast_to(rgb(70, 18, 10), (n, n, 3)), rgb(34, 10, 8), tex)
    Image.fromarray((np.clip(np.dstack([c, a * fadeb * .95]), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "main_henne.webp"), quality=92)
    print("ok main_henne")


def flaque(n=1024):
    """Generic damp / soot stain decal, RGBA."""
    u, v = grid(n)
    r = np.hypot(u - .5, v - .5) * 2 + spectral(n, 231, 2.2, 2, 60) * .12
    a = 1 - smooth(r, .35, .85)
    edge = np.exp(-((r - .62) / .05) ** 2)
    c = np.broadcast_to(rgb(24, 18, 13), (n, n, 3))
    Image.fromarray((np.clip(np.dstack([c, np.clip(a * .75 + edge * .2, 0, 1)]), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "flaque.webp"), quality=90)
    print("ok flaque")


def poterie(n=N):
    """Burnished clay painted with the band motifs; wraps once around a pot."""
    from PIL import ImageOps
    a = np.asarray(Image.open(os.path.join(OUT, "argile_albedo.webp")).convert("RGB")).astype(np.float32) / 255
    a = a * rgb(250, 205, 170)
    fr = Image.open(os.path.join(OUT, "frise.webp"))
    band = np.asarray(fr.resize((n, 620))).astype(np.float32) / 255
    for y0 in (700,):
        al = band[..., 3:] * .9
        a[y0:y0 + 620] = a[y0:y0 + 620] * (1 - al) + band[..., :3] * al
    line = np.zeros((n, n), np.float32)
    for y in (300, 330, 640, 1380, 1420):
        line[y:y + 14] = 1
    line *= smooth(norm01(spectral(n, 241, 1.6, 6)), .15, .5)
    a = mix(a, rgb(30, 24, 20), blur(line, 2) * .9)
    soot = norm01(spectral(n, 242, 2.5, 1))
    a = mix(a, rgb(34, 27, 22), smooth(soot, .5, 1) * .7)
    hand, fine = spectral(n, 243, 2.0, 8, 200, (.2, 1)), spectral(n, 244, 1, 80)
    save("poterie", a, hand * .0003 + fine * .00003, .52 + soot * .3, size=1.0)


@mat(.25)
def peau(n=1024):
    """Old skin: crossed creases, pores, veins. Tinted by vertex colour."""
    d, _ = voronoi(n, 2600, 251, 2, wobble=.006)
    cell = np.clip((d[..., 1] - d[..., 0]) / .010, 0, 1)
    cre = np.abs(spectral(n, 252, 1.8, 8, 120, (.35, 1)))
    cre = np.clip(cre / .35, 0, 1)
    mott = norm01(spectral(n, 253, 2.2, 3))
    vein = np.clip(1 - np.abs(spectral(n, 254, 2.8, 3, 20)) / .10, 0, 1) * smooth(norm01(spectral(n, 255, 2, 2)), .4, .8)
    c = mix(rgb(196, 184, 166), rgb(150, 128, 112), mott) * (.80 + .20 * cell * cre)[..., None]
    c = mix(c, rgb(98, 100, 112), blur(vein, 2) * .45)
    h = cell * .00022 + cre * .0005 + blur(vein, 3) * .0004
    save("peau", c, h, .50 + .14 * mott - .06 * cell, size=.25)


def robe(n=N):
    """Teryel's dress: once white cotton, braid bands, earth and smoke eating it from the hem."""
    u, v = grid(n)
    weave = np.sin(u * n * np.pi / 2) * np.sin(v * n * np.pi / 2) * .5 + spectral(n, 261, .4, 100) * .3
    c = np.broadcast_to(rgb(128, 118, 100), (n, n, 3)).copy()
    c = mix(c, rgb(92, 80, 64), smooth(norm01(spectral(n, 266, 2.6, 1)), .35, .75))      # yellowed in large clouds
    pal = [rgb(98, 32, 27), rgb(122, 86, 40), rgb(40, 50, 64), rgb(46, 60, 46)]
    bands = np.zeros((n, n), np.float32)
    for y0, k, a, col in ((.30, 40, .006, 0), (.315, 40, .006, 1), (.60, 32, .008, 0), (.62, 32, .008, 2), (.64, 32, .008, 1), (.80, 28, .010, 0), (.825, 28, .010, 3), (.85, 28, .010, 1), (.875, 28, .010, 0)):
        tri = np.abs(((u * k) % 1) * 2 - 1)
        m = 1 - smooth(np.abs(v - y0 - (tri - .5) * a * 1.6), a * .35, a * .5)
        worn = smooth(norm01(spectral(n, 270 + col, 1.2, 12)), .30, .62)                # threads rubbed away
        c, bands = mix(c, pal[col], m * .88 * worn), np.maximum(bands, m * worn)
    stripe = ((v > .385) & (v < .455)).astype(np.float32)   # wool belt
    c = mix(c, np.stack(pal)[((v * 260).astype(int)) % 4] * .9, stripe)
    big, fine = norm01(spectral(n, 262, 2.3, 1)), norm01(spectral(n, 263, 1.5, 5))
    run = norm01(spectral(n, 264, 1.8, 6, None, (1, .06)))
    dirt = np.clip(smooth(v + (big - .5) * .9, .10, .95) * 1.1 + .22 + smooth(run, .50, .95) * .60 + smooth(fine, .55, 1) * .45, 0, 1)
    c = mix(c, rgb(46, 34, 24), dirt * .90)
    ring = np.exp(-((norm01(spectral(n, 267, 2.4, 2)) - .52) / .012) ** 2) * .5               # tide marks of dried damp
    c = mix(c, rgb(58, 42, 27), ring)
    old = smooth(np.hypot((u - .5) / .07, (v - .16) / .10) + (fine - .5) * 1.2, .5, 1.2)
    c = mix(rgb(40, 14, 9), c, .25 + .75 * old)               # what ran down her chin
    c *= (1 + weave * .05)[..., None]
    hole = norm01(spectral(n, 265, 1.7, 4))
    hem = smooth(v, .84, 1.0)
    rip = norm01(spectral(n, 268, 1.5, 5, None, (1, .10)))                                 # long vertical tears, thicker towards the hem
    low = smooth(v, .42, .62)                                                             # the bodice stays whole
    a = 1 - smooth(np.maximum(hole * .55 * low + hem * .66 * (.45 + run), rip * low * (.80 + .22 * smooth(v, .35, .95))), .62, .65)
    save("robe", c, weave * .00012 + bands * .0008 + fine * .0006, .93 - dirt * .12, size=2.0, alpha=a)


def cheveux(n=2048):
    """Eight hair cards side by side, from thick locks to a few loose strands. Neutral: the mesh carries the colour."""
    rng = np.random.default_rng(27); w8 = n // 8
    a, sh, bump = (np.zeros((n, n), np.float32) for _ in range(3))
    y = np.arange(n, dtype=np.float32) / n
    for c, cnt in enumerate((52, 44, 38, 34, 28, 22, 14, 5)):
        lock = rng.uniform(.2, .8, 5)
        for k in range(cnt):
            q = lock[k % 5]; x0 = rng.uniform(.10, .90)
            x = x0 + (q - x0) * .75 * y ** 1.3 + .035 * np.sin(y * rng.uniform(5, 14) + rng.random() * 6) * y + .012 * np.sin(y * rng.uniform(20, 50) + rng.random() * 6)
            end = rng.uniform(.72, 1.0) if rng.random() < .7 else rng.uniform(.35, .75)
            r = rng.uniform(1.1, 2.6) * np.clip((end - y) / .30, 0, 1) ** .7
            xp = c * w8 + np.clip(x, .04, .96) * w8; lum = rng.uniform(.35, 1.0)
            for o in range(-4, 5):
                i = np.round(xp).astype(int) + o; d = np.abs(i - xp); m = np.clip(r - d + .5, 0, 1) * (y < end)
                j = np.arange(n); on = m > a[j, i] * .999
                a[j, i] = np.maximum(a[j, i], m); sh[j[on], i[on]] = lum; bump[j[on], i[on]] = np.sqrt(np.clip(1 - (d / (r + .6)) ** 2, 0, 1))[on]
    col = np.repeat((sh * (.75 + .25 * bump))[..., None], 3, 2) ** .7
    col[a < .02] = col[a > .5].mean()
    save("cheveux", col, bump * .00006, .42 + .15 * (1 - sh), size=.12, alpha=a)


EXTRA = dict(robe=robe, cheveux=cheveux, poterie=poterie, ecaille=ecaille, frise=frise, tapis=tapis, main_henne=main_henne, flaque=flaque)


def run(name):
    (MATS[name][0] if name in MATS else EXTRA[name])()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(MATS) + [e for e in EXTRA if e != 'poterie']
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(run, n) for n in names]:
            f.result()
    if not sys.argv[1:]:
        poterie()                                   # composited from the clay and band textures
