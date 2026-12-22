"""Worn versions of the plain materials, for the corridor props. 1024 px each, made from noise only.

usage: textures_objets.py [name ...]   -> game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from noise import *
from make_textures import save

N = 1024
# metres covered by one repeat
TAILLE = dict(plastique_bleu_use=.5, plastique_gris_use=.5, bakelite=.4, fer_rouille=.5, cuir_use=.3, drap=.5, email_jauni=.5, laiton=.25)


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


def drap():
    """Old linen sheet: plain weave with slubs, yellowed, damp rings."""
    n = N
    u, v = grid(n); w = 210
    slub = spectral(n, 971, .8, 4, None, (1, .03)) + spectral(n, 972, .8, 4, None, (.03, 1))
    a, b = (u * w + .25 * spectral(n, 973, 1.6, 2)) % 1, (v * w + .25 * spectral(n, 974, 1.6, 2)) % 1
    weave = np.where(((u * w).astype(int) + (v * w).astype(int)) % 2, np.sin(a * np.pi), np.sin(b * np.pi)).astype(np.float32)
    old = norm01(spectral(n, 975, 3.2, 1)); fld = norm01(spectral(n, 976, 3.0, 1)); ring = np.exp(-((fld - .62) / .008) ** 2) + .5 * np.exp(-((fld - .74) / .006) ** 2)
    c = mix(np.broadcast_to(rgb(178, 168, 146), (n, n, 3)), rgb(150, 134, 104), smooth(old, .30, 1.0))
    c = mix(c, rgb(118, 96, 64), np.clip(ring * .40 + smooth(fld, .62, .95) * .28, 0, 1))
    c = c * (.93 + .07 * weave + .020 * slub)[..., None]
    save("drap", c, weave * .00006 + slub * .00004, np.full((n, n), .90, np.float32), size=TAILLE["drap"], ao_k=.4)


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
    c = mix(np.broadcast_to(rgb(176, 138, 74), (n, n, 3)), rgb(112, 84, 46), smooth(t, .1, 1.0) * .8); c = mix(c, rgb(60, 72, 54), smooth(t * .6 + f * .4, .70, .85) * .6); c = mix(c, rgb(206, 172, 108), scr * .5)
    save("laiton", c, f * .00004 - scr * .00005, .30 + .32 * t, np.clip(1 - smooth(t * .6 + f * .4, .66, .85) * .7, 0, 1), size=TAILLE["laiton"], ao_k=.3)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(globals()[k]) for k in (sys.argv[1:] or TAILLE)]:
            f.result()
