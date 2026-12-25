"""Worn versions of the plain materials, for the corridor props. 1024 px each, made from noise only.

usage: textures_objets.py [name ...]   -> game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from noise import *
from make_textures import save, OUT

N = 1024
# metres covered by one repeat
TAILLE = dict(plastique_bleu_use=.5, plastique_gris_use=.5, bakelite=.4, fer_rouille=.5, cuir_use=.3, drap=.5, email_jauni=.5, laiton=.25, paille=.2, cuir_brut=.3, porte_sculptee=1.0)      # porte_sculptee is laid once over the whole door, not repeated


def scratches(n, seed, aniso=(1, .05), thr=2.1, beta=.45):
    """Two crossed families of fine scratches, 0..1."""
    a = np.clip(spectral(n, seed, beta, 30, None, aniso) - thr, 0, 1)
    b = np.clip(spectral(n, seed + 1, beta, 30, None, aniso[::-1]) - thr, 0, 1)
    return np.clip(a + b, 0, 1)


def plastic(name, base, faded, seed):
    """Polyethylene can: orange-peel skin, chalky fading, scuffs, limescale and dust."""
    n = N
    peel = spectral(n, seed, .8, 60, 400)
    fade = norm01(spectral(n, seed + 1, 3.0, 1)); dirt = norm01(spectral(n, seed + 2, 2.6, 1)); scr = scratches(n, seed + 3, thr=2.4)
    scuff = smooth(norm01(spectral(n, seed + 5, 2.4, 3, None, (1, .3))), .70, .95)
    c = mix(np.broadcast_to(base, (n, n, 3)), faded, np.clip(fade * .55 + scuff * .25, 0, 1))
    c = mix(c, faded * 1.25 + .03, scr * .45)
    c = mix(c, rgb(84, 74, 58), smooth(dirt, .45, 1.0) * .45)
    lime = smooth(norm01(spectral(n, seed + 6, 2.3, 3)), .78, .90) * .22
    c = mix(c, rgb(160, 154, 142), lime)
    c = c * (1 + peel[..., None] * .015)
    save(name, c, peel * .000030 - scr * .00010 - scuff * .00003, .30 + scuff * .16 + smooth(dirt, .4, 1) * .34 + lime * .4 + (1 - fade) * .05, size=TAILLE[name], ao_k=.4)


def plastique_bleu_use():
    plastic("plastique_bleu_use", rgb(28, 74, 128), rgb(74, 116, 150), 901)


def plastique_gris_use():
    plastic("plastique_gris_use", rgb(98, 95, 86), rgb(134, 128, 112), 921)


def bakelite():
    """Black phone: shine worn off by hands, hairlines, dust in the pores."""
    n = N
    wear = norm01(spectral(n, 941, 1.9, 2)); scr = scratches(n, 942, thr=1.9); pore = smooth(norm01(spectral(n, 944, .7, 40)), .74, .90)
    dust = smooth(norm01(spectral(n, 945, 1.6, 3)), .45, .95)
    c = mix(np.broadcast_to(rgb(20, 18, 17), (n, n, 3)), rgb(52, 44, 38), wear * .5)
    c = mix(c, rgb(96, 88, 76), np.clip(scr * .35 + pore * .20 + dust * .22, 0, 1))
    save("bakelite", c, -scr * .00006 - pore * .00005, .20 + wear * .20 + dust * .28 + scr * .15, size=TAILLE["bakelite"], ao_k=.3)


def fer_rouille():
    """Forged iron: dark scale, rust in the hollows, bright where hands and hinges rub."""
    n = N
    pit = spectral(n, 951, 1.3, 10); big = norm01(spectral(n, 952, 1.9, 2)); fine = norm01(spectral(n, 953, 1.0, 30))
    ham, _ = voronoi(n, 260, 954, 1, wobble=.004); ham = norm01(ham[..., 0])
    rust = smooth(big * .65 + norm01(pit) * .35 + (fine - .5) * .25, .44, .66)
    rub = smooth(norm01(spectral(n, 955, 1.6, 4)), .72, .9) * (1 - rust)
    c = mix(np.broadcast_to(rgb(58, 53, 49), (n, n, 3)), rgb(40, 34, 30), fine)
    rc = mix(rgb(112, 58, 30), rgb(62, 32, 20), norm01(pit)); rc = mix(rc, rgb(142, 84, 44), smooth(fine, .62, .9) * .5)
    c = mix(c, rc, rust * .85); c = mix(c, rgb(128, 122, 114), rub * .6)
    save("fer_rouille", c, ham * .0006 + pit * .00010 + rust * (fine - .5) * .0004, .52 + rust * .36 - rub * .18 + (fine - .5) * .08, np.clip(.85 * (1 - rust * .95), 0, 1), size=TAILLE["fer_rouille"], ao_k=.7)


def cuir_use():
    """Slipper leather: grain, creases, greasy dark patches, dry pale edges."""
    n = N
    d, _ = voronoi(n, 52000, 961, 2, wobble=.0006); g = smooth(d[..., 1] - d[..., 0], .0, .0022)
    crease = cracks(n, 70, 962, .0010, .012, .35); wear = norm01(spectral(n, 963, 2.6, 1)); fine = norm01(spectral(n, 964, 1.6, 6))
    c = mix(np.broadcast_to(rgb(92, 54, 30), (n, n, 3)), rgb(132, 86, 50), smooth(wear, .45, .9))
    c = mix(c, rgb(44, 26, 17), smooth(1 - wear, .55, .95) * .8)
    c = mix(c, rgb(30, 19, 13), np.clip((1 - g) * .22 + crease * .45, 0, 1)); c = mix(c, rgb(140, 112, 80), smooth(fine, .74, .95) * .20)
    save("cuir_use", c, g * .00010 - crease * .0003, .42 + .25 * wear + (1 - g) * .1, size=TAILLE["cuir_use"], ao_k=.5)


def cuir_brut():
    """Raw sole leather: pale tan gone grey-brown, polished by the foot, dark with sweat in patches."""
    n = N
    d, _ = voronoi(n, 30000, 966, 2, wobble=.0008); g = smooth(d[..., 1] - d[..., 0], .0, .0030); wear = norm01(spectral(n, 967, 2.4, 1)); fine = norm01(spectral(n, 968, 1.4, 8)); scr = scratches(n, 969, thr=1.9)
    c = mix(np.broadcast_to(rgb(146, 112, 76), (n, n, 3)), rgb(112, 82, 54), fine * .8); c = mix(c, rgb(62, 43, 29), smooth(wear, .42, .92) * .75); c = mix(c, rgb(164, 134, 98), scr * .35)
    c = mix(c, rgb(52, 38, 27), (1 - g) * .14)
    save("cuir_brut", c, g * .00005 - scr * .00008 + fine * .00006, .62 + fine * .14 - smooth(wear, .42, .92) * .20, size=TAILLE["cuir_brut"], ao_k=.4)


def drap():
    """Old linen sheet: plain weave with slubs, yellowed, damp rings."""
    n = N
    u, v = grid(n); w = 210
    slub = spectral(n, 971, .8, 4, None, (1, .03)) + spectral(n, 972, .8, 4, None, (.03, 1))
    a, b = (u * w + .25 * spectral(n, 973, 1.6, 2)) % 1, (v * w + .25 * spectral(n, 974, 1.6, 2)) % 1
    weave = np.where(((u * w).astype(int) + (v * w).astype(int)) % 2, np.sin(a * np.pi), np.sin(b * np.pi)).astype(np.float32)
    old = norm01(spectral(n, 975, 2.0, 3, 20)); fin_ = norm01(spectral(n, 977, 1.2, 12)); fld = norm01(spectral(n, 976, 2.4, 2)); ring = np.exp(-((fld - .70) / .006) ** 2)
    c = mix(np.broadcast_to(rgb(188, 179, 158), (n, n, 3)), rgb(166, 152, 123), smooth(old, .35, 1.0) * .55); c = mix(c, rgb(140, 118, 84), np.clip(ring * .16 + smooth(fld, .70, .95) * .12, 0, 1)); pts = np.zeros((n, n), np.float32); rg = np.random.default_rng(978)
    for _ in range(46):                                                        # specks of rust, from the damp of the cupboard
        x, y, q = rg.random(), rg.random(), rg.gamma(2.0, .0011); d = np.hypot((u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5); pts = np.maximum(pts, np.exp(-(d / q) ** 2) * rg.uniform(.25, .9))
    c = mix(c, rgb(128, 92, 56), pts * .7); h = np.zeros((n, n), np.float32)
    for q, p, l in ((u, .27, v), (v, .61, u)):                                 # creases of the folded sheet, never quite gone
        e = (q - p - .0016 * np.sin(l * 2 * np.pi * 2) + .5) % 1 - .5; h += np.exp(-(e / .0035) ** 2) * .00050 - np.exp(-((e - .008) / .006) ** 2) * .00022; c = c * (1 - .055 * np.exp(-((e - .004) / .0030) ** 2) * (.5 + fin_))[..., None]
    c = c * (.90 + .10 * weave + .030 * slub + .05 * (fin_ - .5))[..., None]
    save("drap", c, weave * .00010 + slub * .00008 + h, np.full((n, n), .90, np.float32), size=TAILLE["drap"], ao_k=.5)


def email_jauni():
    """White bakelite and enamel gone yellow, greasy around the fingers, crazed."""
    n = N
    old = norm01(spectral(n, 981, 2.0, 1)); dirt = norm01(spectral(n, 982, 2.6, 2)); crk = cracks(n, 60, 983, .0007, .008, .5); scr = scratches(n, 984, thr=2.3)
    c = mix(np.broadcast_to(rgb(190, 182, 160), (n, n, 3)), rgb(166, 144, 100), old); c = mix(c, rgb(86, 70, 48), np.clip(smooth(dirt, .5, .95) * .6 + crk * .6, 0, 1))
    save("email_jauni", c, -crk * .0001 - scr * .00005, .24 + smooth(dirt, .4, .9) * .35 + scr * .2, size=TAILLE["email_jauni"], ao_k=.3)


def laiton():
    """Tarnished brass: bulb caps, handles, meter seals."""
    n = N
    t = norm01(spectral(n, 991, 1.8, 2)); f = norm01(spectral(n, 992, 1.0, 20)); scr = scratches(n, 993, thr=1.8)
    c = mix(np.broadcast_to(rgb(150, 118, 66), (n, n, 3)), rgb(84, 66, 40), smooth(t, .1, .9) * .9); c = mix(c, rgb(60, 72, 54), smooth(t * .6 + f * .4, .70, .85) * .6); c = mix(c, rgb(186, 154, 98), scr * .5)
    save("laiton", c, f * .00004 - scr * .00005, .30 + .32 * t, np.clip(1 - smooth(t * .6 + f * .4, .66, .85) * .7, 0, 1), size=TAILLE["laiton"], ao_k=.3)


def paille():
    """Rush of a chair seat: twisted straw, polished in the middle, grey with dust."""
    n = N
    f = norm01(spectral(n, 811, 1.0, 24, None, (1, .03))); g = norm01(spectral(n, 812, 1.6, 6, None, (1, .12))); d = norm01(spectral(n, 813, 2.2, 1)); e = smooth(f, .30, .46)
    c = mix(np.broadcast_to(rgb(116, 88, 48), (n, n, 3)), rgb(172, 140, 86), f); c = mix(c, rgb(92, 78, 50), g * .55); c = mix(c, rgb(66, 50, 32), np.clip((1 - e) * .55 + smooth(d, .55, 1) * .40, 0, 1))
    save("paille", c, f * .00035 + g * .0002, .62 + (1 - f) * .2, size=TAILLE["paille"], ao_k=.8)


# ------------------------------------------------------------------ the carved door, shared with objets_couloir.py
PORTE = (.96, 1.80); PLANCHES = (0, .232, .487, .716, .96)


def _pl(x, w, e):
    t = np.clip((np.abs(x) - w + e / 2) / e, 0, 1); return 1 - t * t * (3 - 2 * t)


def rosace(u, v, r, n=6):
    """Compass-drawn flower in chip carving, 0..1."""
    R = np.sqrt(u * u + v * v); out = np.zeros(np.broadcast(u, v).shape, np.float32); k = r / math.sqrt(3)
    for i in range(n):
        a = i * 2 * math.pi / n + math.pi / 2; p, q = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)      # petal: lens between two arcs
        e = np.maximum(np.sqrt((p - r / 2) ** 2 + (q - k / 2) ** 2), np.sqrt((p - r / 2) ** 2 + (q + k / 2) ** 2)) - k; out = np.maximum(out, np.clip(-e / (r * .285), 0, 1))
        b = a + math.pi / n; p, q = u * math.cos(b) + v * math.sin(b) - r * .80, -u * math.sin(b) + v * math.cos(b); out = np.maximum(out, np.clip(1 - (np.abs(p) + np.abs(q) * 1.5) / (r * .16), 0, 1) * .8)
    for c in (1.09, 1.22):
        out = np.maximum(out, np.clip(1 - np.abs(R / r - c) / .035, 0, 1))
    m = max(12, round(r * 190)); dents = np.abs(((np.arctan2(v, u) * m / math.pi) % 1) - .5) * 2
    return np.maximum(out, np.clip(1 - np.abs(R / r - 1.155) / .035, 0, 1) * dents)


def sculpture(x, z):
    """Depth in metres carved into the face of the door, worn away by hands round the ring."""
    w = PORTE[0]; u = x - w / 2; g = np.maximum(.0090 * rosace(u, z - 1.340, .190), .0080 * rosace(u, z - .470, .160)); fr = _pl(u, .440, .004); tri = lambda p: np.abs(((x / p) % 1) - .5) * 2
    for sx in (-1, 1):
        for zc in (1.500, 1.170, .640, .335):
            g = np.maximum(g, .0045 * rosace(u - sx * .345, z - zc, .058))
    for zc in (.890, 1.000):                                                  # chevron bands
        a = z - zc; g = np.maximum(g, fr * .0055 * np.clip(1 - np.abs(a - (tri(.058) - .5) * .040) / .0085, 0, 1) * _pl(a, .038, .004)); g = np.maximum(g, fr * .0050 * np.clip(1 - np.abs(np.abs(a) - .043) / .0040, 0, 1))
    for zc, e, k in ((.945, .0065, .9), (.136, .0095, .8), (1.696, .0095, .8)):       # rows of lozenges
        g = np.maximum(g, fr * .0045 * np.clip(1 - (np.abs(z - zc) / e + tri(.030) * k), 0, 1))
    for zc in (.118, .154, 1.678, 1.714):
        g = np.maximum(g, fr * .0045 * np.clip(1 - np.abs(z - zc) / .0045, 0, 1))
    return g * (1 - .70 * np.exp(-((x - .85) / .09) ** 2 - ((z - .93) / .15) ** 2))


def porte_sculptee():
    """Face of the old door, laid once over 0.96 x 1.80 m: carving, grain, smoke in the hollows, hands on the edges."""
    n, k = N, 2; m = n * k; W, H = PORTE; x = np.broadcast_to(((np.arange(m) + .5) / m * W)[None], (m, m)).astype(np.float32); z = np.broadcast_to((H - (np.arange(m) + .5) / m * H)[:, None], (m, m)).astype(np.float32)
    g = sculpture(x, z); src = np.asarray(Image.open(os.path.join(OUT, "bois_vieux_albedo.webp")).convert("RGB"), np.float32) / 255; T = len(src); c = np.zeros((m, m, 3), np.float32); bord = np.full((m, m), 9., np.float32)
    for i, (a, b) in enumerate(zip(PLANCHES, PLANCHES[1:])):                       # every plank from another tree
        q = (x >= a) & (x < b); U = ((((3 * i + 1) % 4) + .03 + .94 * (x - a) / (b - a)) * .25 * T).astype(int) % T; V = ((z * (1 - 2 * (i % 2)) + .29 * i) * T).astype(int) % T; c[q] = (src[V, U] * (1.10, .92, 1.16, 1.0)[i])[q]; bord = np.where(q, np.minimum(x - a, b - x), bord)
    lum = c.mean(-1); fib = norm01(spectral(m, 821, 1.1, 30, None, (1, .025))); old = norm01(spectral(m, 822, 2.6, 1)); taches = norm01(spectral(m, 823, 1.9, 3))
    haut = np.asarray(Image.fromarray(g).resize((n // 4, n // 4), Image.BOX).resize((m, m), Image.BICUBIC)); arete = np.clip((haut - g) / .0022, 0, 1)               # proud next to a hollow: rubbed pale
    main = np.exp(-((x - .85) / .12) ** 2 - ((z - .93) / .22) ** 2) + .6 * np.exp(-(bord / .010) ** 2) * smooth(taches, .35, .7); bas = smooth(.34 - z + (taches - .5) * .25, 0, .30)
    c = c * 1.02 + (fib[..., None] - .5) * .04; c = mix(c, c.mean(-1, keepdims=True) * rgb(255, 238, 212) * 1.12, smooth(old, .3, .9) * .60); c = mix(c, rgb(122, 96, 68), arete * .42 + (main * .18).clip(0, .3))
    c = mix(c, rgb(16, 12, 9), np.clip(g / .009, 0, 1) * .62); c = mix(c, rgb(88, 74, 56), bas * .45); c = mix(c, rgb(20, 15, 11), np.exp(-(bord / .0035) ** 2) * .6)
    h = -g + lum * .0022 + fib * .00035; px, pz = W / m, H / m; nx, nz = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * pz)
    nx[:, [0, -1]] = 0; nz[[0, -1]] = 0; nn = np.stack([nx, nz, np.ones_like(nx)], -1); r = .74 + fib * .08 + np.clip(g / .004, 0, 1) * .12 - np.clip(main, 0, 1) * .26; ao = 1 - np.clip(g / .008, 0, 1) * .50 - np.exp(-(bord / .004) ** 2) * .35
    red = lambda a: a.reshape(n, k, n, k, -1).mean((1, 3)); nn = red(nn); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); p = os.path.join(OUT, "porte_sculptee")
    enr = lambda a, s, q: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p + s, quality=q, method=4)
    enr(red(c), "_albedo.webp", 90); enr(nn * .5 + .5, "_normal.webp", 94); enr(red(np.stack([ao, r, np.zeros_like(r)], -1)), "_orm.webp", 90); print("ok porte_sculptee", flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(globals()[k]) for k in (sys.argv[1:] or TAILLE)]:
            f.result()
