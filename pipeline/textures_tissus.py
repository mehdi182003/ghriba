"""Cloths of the review: wool and silk of the burnous, and the rest of what hangs in the house.

usage: textures_tissus.py [names]    writes game/assets/textures/<name>_{albedo,normal,orm}.webp
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures_maison import *
from textures_cuisine import champ


def armure(n, seed, gx, gy, irr=.35, torsion=5):
    """Plain weave, thread by thread: height 0..1, tone of each thread, twist. gx, gy: threads across the tile."""
    r = np.random.default_rng(seed); u, v = grid(n); w1, w2 = spectral(n, seed + 1, 2.0, 2, 24, (1, .25)) * irr * .5, spectral(n, seed + 2, 2.0, 2, 24, (.25, 1)) * irr * .5; X, Y = (u * gx + w1) % gx, (v * gy + w2) % gy; i, j = X.astype(int) % gx, Y.astype(int) % gy; fx, fy = X % 1 - .5, Y % 1 - .5
    ex, ey = r.normal(0, 1, gx).astype(np.float32), r.normal(0, 1, gy).astype(np.float32); grosx = 1 + .16 * ex[i] + .22 * spectral(n, seed + 3, 1.4, 6, 90, (.05, 1)); grosy = 1 + .16 * ey[j] + .22 * spectral(n, seed + 4, 1.4, 6, 90, (1, .05)); q = ((i + j) % 2 == 0)
    c = lambda f, g: np.sqrt(np.clip(1 - (f / (.52 * np.clip(g, .6, 1.5))) ** 2, 0, 1)); on = np.cos(np.pi * fy), np.cos(np.pi * fx); hx = c(fx, grosx) * (.55 + .45 * np.where(q, on[0], -.35 * on[0])); hy = c(fy, grosy) * (.55 + .45 * np.where(q, -.35 * on[1], on[1])); des = hx > hy
    h = np.maximum(hx, hy); ton = np.where(des, ex[i], ey[j]); tw = np.where(des, np.sin((fx + fy * 1.0) * np.pi * torsion), np.sin((fy - fx * 1.0) * np.pi * torsion)); return h, ton, tw


@mat(.80, "nouvelle matière : laine blanche foulée des burnous", 2048)
def laine_burnous():
    """Undyed wool woven at home and trodden in soapy water: threads half felted together, fluff, faint silk stripes, yellowed, a little dirt, moth nibbles."""
    n = 2048; u, v = grid(n); h, ton, tw = armure(n, 13901, 380, 380); a, b, c = champ(n, 13902, 2.3, 1), champ(n, 13903, 2.0, 3), champ(n, 13904, 1.3, 40); f1, f2 = spectral(n, 13905, .55, 120, None, (1, .35)), spectral(n, 13906, .55, 120, None, (.35, 1)); fe = smooth(b * .6 + c * .4, .34, .72)
    ray = sum(np.exp(-(((v - y) % 1 + .5) % 1 - .5) ** 2 / (2 * s * s)) for y, s in ((.12, .0022), (.128, .0010), (.62, .0022), (.628, .0010))); C = mix(rgb(198, 184, 154), rgb(176, 156, 118), smooth(a, .3, .85)); C = C * (1 + ton * .035 * (1 - .5 * fe) + tw * .035 * (1 - fe) + (f1 + f2) * .020 + (h - .6) * .22 * (1 - .55 * fe))[..., None]; C = mix(C, rgb(216, 206, 180), np.clip(ray, 0, 1) * .35)
    sale = smooth(champ(n, 13907, 1.9, 2), .58, .90); C = mix(C, rgb(120, 98, 68), sale * .26); t = blur(b, 2); C = mix(C, rgb(140, 112, 72), np.exp(-((t - .63) / .007) ** 2) * .22); d, i = voronoi(n, 420, 13908, 1, wobble=.004); r = np.random.default_rng(13909).random((420, 2)).astype(np.float32)[i]; mi = (r[..., 0] > .90) * (1 - smooth(d[..., 0], .0012, .0045)); C = mix(C, rgb(70, 56, 40), mi * .75)
    H = h * .00042 * (1 - .60 * fe) + (f1 + f2) * .00007 + tw * .00003 * (1 - fe) - mi * .0008 + blur(c, 1.5) * .00018; save("laine_burnous", C, H, np.clip(.93 + .04 * fe - .10 * np.clip(ray, 0, 1), 0, 1), size=.80, ao_k=.6)


@mat(.10, "nouvelle matière : soie tressée (ganses, glands et brandebourgs des burnous)", 512)
def soie_burnous():
    """Floss silk, ivory gone yellow: fine strands, dirt between them."""
    n = 512; u, v = grid(n); p = np.sin((u * 26 + v * 9) * 2 * np.pi); f = spectral(n, 13921, .9, 10, None, (1, .12)); a = champ(n, 13922, 2.0, 2); C = mix(rgb(206, 190, 150), rgb(170, 146, 98), a) * (1 + p * .10 + f * .05)[..., None]; C = mix(C, rgb(92, 72, 46), smooth(-p, .55, 1) * .35); save("soie_burnous", C, p * .00010 + f * .00004, .52 + .12 * a, size=.10, ao_k=.6)


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if not a.startswith("-")] or ["laine_burnous", "soie_burnous"]
    for k in noms:
        globals()[k](); print(k, flush=True)
