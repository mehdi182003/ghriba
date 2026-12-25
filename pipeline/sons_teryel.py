"""Second set of sounds: Teryel's body and voice, the house at night, the cave, the hunt. All synthesised here, nothing recorded, nothing sampled. -> game/assets/audio/teryel/, maison/, chasse/ (*.ogg)

Sounds made by one thing in the room are mono and dry: Unreal places them and adds the room. Ambiences and music are stereo. Names ending in _boucle loop without a seam.
`python pipeline/sons_teryel.py [name ...]`; `... controle` measures every file and draws the spectrograms in media/sons/.
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
from scipy.signal import fftconvolve
from make_audio import SR, R, T, bp, slow, modes, hall, loop, pan
from gorge import gorge, hurle, pli

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); OUT = os.path.join(ROOT, "game/assets/audio"); S = {}


def son(dossier, n=1, niveau=.80):
    """Registers a recipe; n variants called with their seed."""
    def d(f):
        for i in range(n):
            S[f.__name__ + ("_%d" % (i + 1) if n > 1 else "")] = (f, i if n > 1 else None, dossier, niveau)
        return f
    return d


# ---------------------------------------------------------------- tools
@njit(cache=True)
def _resonne(x, F, B, A, sr):
    """Bank of two-pole resonators whose centre, width and gain change on every sample."""
    n, m = F.shape; y = np.zeros(n)
    for k in range(m):
        a = b = 0.0
        for i in range(n):
            r = np.exp(-np.pi * B[i, k] / sr); c = 2 * r * np.cos(2 * np.pi * F[i, k] / sr); g = (1 - r * r) * .5; v = g * x[i] + c * a - r * r * b; y[i] += A[i, k] * (v - b); b = a; a = v
    return y


@njit(cache=True)
def _glotte(f0, jit, shi, sub, oq, u, v, sr):
    """Air pushed through two folds: one pulse a cycle, uneven in time and in strength, every other one weaker when the voice breaks."""
    n = len(f0); y = np.zeros(n); i = 0.0; c = 0
    while i < n - 2:
        k = int(i); p = sr / max(f0[k], 8.0) * (1 + jit[k] * u[c % len(u)]); g = (1 + shi[k] * v[c % len(v)]) * (1 - sub[k] * (c % 2)); o = oq[k] * p; m = int(p) + 1
        for j in range(m):
            q = k + j
            if q >= n:
                break
            if j < o * .66:
                y[q] += g * np.sin(np.pi * j / (o * .66)) * .5
            elif j < o:
                y[q] -= g * np.sin(np.pi * .5 * (j - o * .66) / (o * .34)) * 1.0
            elif j < o * 1.10:
                y[q] -= g * (1 - (j - o) / (o * .10)) * .9
        i += p; c += 1
    return y


def courbe(n, *pts):
    """Curve through (share of the time, value), eased."""
    t = np.linspace(0, 1, n); x, y = zip(*pts); i = np.clip(np.searchsorted(x, t, side="right") - 1, 0, len(x) - 2); x, y = np.array(x, float), np.array(y, float); u = np.clip((t - x[i]) / (x[i + 1] - x[i]), 0, 1); u = u * u * (3 - 2 * u); return y[i] * (1 - u) + y[i + 1] * u


VOY = dict(a=(820, 1280, 2700, 3700, 4700), e=(560, 1880, 2650, 3700, 4700), i=(330, 2380, 3050, 3800, 4800), o=(500, 900, 2650, 3600, 4600), u=(360, 760, 2500, 3500, 4500), m=(270, 1050, 2150, 3300, 4300), h=(620, 1450, 2500, 3500, 4500))
LARG = np.array((90, 110, 170, 260, 330.))


def bouche(n, seq, taille=.86, large=1.0, pente=(1, .75, .50, .34, .22), tremble=.012, seed=0):
    """Throat and mouth moving through vowels [(share, vowel)]. taille < 1: a throat longer than a woman's."""
    F = np.stack([courbe(n, *[(t, VOY[v][k]) for t, v in seq]) * (1 + tremble * (slow(n, 7, seed + k) * 2 - 1)) for k in range(5)], 1) * taille; return F, np.broadcast_to(LARG * large, F.shape).copy(), np.broadcast_to(np.array(pente, float), F.shape).copy()


def bruit(n, seed, lo=None, hi=None, o=2):
    x = R(seed).standard_normal(n); return bp(x, lo, hi, o) if lo or hi else x


def voix(f0, force, seq, seed, souffle=.25, jit=.012, shi=.10, sub=0.0, oq=.62, taille=.86, large=1.0, rauque=0.0, tremble=.012):
    """One breath of voice. f0, force: curves; souffle: air heard round the folds; rauque: false folds beating under the note."""
    n = len(f0); r = R(seed); c = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).astype(float).copy(); g = _glotte(f0.astype(float), c(jit), c(shi), c(sub), c(oq), r.standard_normal(4096), r.standard_normal(4096), SR); g = bp(g, None, 5200, 1); a = bruit(n, seed + 1, 300, 9000, 1); a = a * (.45 + .55 * np.clip(bp(np.abs(g), None, 400, 1) * 3, 0, 1)) * souffle
    if np.any(np.asarray(rauque) > 0):
        k = c(rauque); ph = np.cumsum(38 + 26 * slow(n, 5, seed + 3)) / SR; m = .5 + .5 * np.sign(np.sin(2 * np.pi * ph)) * np.abs(np.sin(2 * np.pi * ph)) ** .4; m *= .55 + .45 * slow(n, 60, seed + 4); g = g * (1 - k + k * m * 1.6)
    F, B, P = bouche(n, seq, taille, large, seed=seed + 9, tremble=tremble); y = _resonne((g + a) * force, F, B, P, SR); return y + .10 * bp(a * force, 3500, 12000)


def coller(d, *L):
    """Puts sounds [(time, gain, sound)] on a tape d seconds long."""
    y = np.zeros(int(d * SR))
    for t, g, x in L:
        i = int(t * SR); m = min(len(x), len(y) - i)
        if m > 0:
            q = x[:m] * g; e = min(m // 4, 260); q[m - e:] *= np.linspace(1, 0, e); y[i:i + m] += q      # no click where a tail is cut
    return y


def sat(x, k=2.0):
    return np.tanh(x / (np.abs(x).max() + 1e-9) * k) / np.tanh(k)


def norme(x):
    return x / (np.abs(x).max() + 1e-9)


def grains(n, densite, seed, d=(.0008, .004), f=(900, 5200), env=None):
    """Crackle: thousands of tiny clicks, each with its own pitch. densite: per second, number or curve."""
    r = R(seed); y = np.zeros(n + 2000); dn = np.broadcast_to(np.asarray(densite, float), (n,)); k = r.poisson(dn.mean() * n / SR); p = r.choice(n, k, p=dn / dn.sum()) if dn.sum() > 0 else []
    for i in p:
        l = int(r.uniform(*d) * SR * 5) + 8; t = np.arange(l) / SR; y[i:i + l] += (np.exp(-t / r.uniform(*d)) * np.sin(2 * np.pi * r.uniform(*f) * t + r.uniform(0, 6)) * r.lognormal(-.6, .7))[:len(y) - i]
    return y[:n] * (1 if env is None else env)


def boucler(x, f=1.5):
    """End melted into the beginning at equal power; works on (n,) and (n, 2)."""
    k = int(f * SR); u = np.linspace(0, np.pi / 2, k); u = u if x.ndim == 1 else u[:, None]; y = x[:-k].copy(); y[:k] = y[:k] * np.sin(u) + x[-k:] * np.cos(u); return y


# ---------------------------------------------------------------- her breath
def inspire(n, seed, force=1.0, siffle=.25, taille=.72):
    """Air drawn in through a throat that is almost closed."""
    e = courbe(n, (0, 0), (.12, .45), (.55, 1), (.88, .55), (1, 0)) * force; F, B, P = bouche(n, [(0, "h"), (.6, "e"), (1, "i")], taille, 1.5, (.8, 1, .8, .55, .35), .02, seed); y = _resonne(bruit(n, seed, 250, 9500, 1) * e * (.75 + .5 * slow(n, 22, seed + 1)), F, B, P, SR); f = courbe(n, (0, 520), (.5, 760), (1, 980)) * (1 + .05 * slow(n, 9, seed + 2)); s = np.sin(2 * np.pi * np.cumsum(f) / SR + .8 * bp(R(seed + 3).standard_normal(n), None, 60)) * e ** 2 * slow(n, 14, seed + 4) * siffle * .10; return y + s


def expire(n, seed, force=1.0, rale=.5, taille=.72):
    """Air let out with the voice still caught in it."""
    e = courbe(n, (0, 0), (.08, .9), (.35, 1), (1, 0)) * force; F, B, P = bouche(n, [(0, "a"), (.5, "h"), (1, "o")], taille, 1.4, (1, .8, .5, .35, .2), .02, seed); y = _resonne(bruit(n, seed, 200, 7500, 1) * e, F, B, P, SR); v = voix(courbe(n, (0, 46), (.4, 33), (1, 21)), e * rale, [(0, "a"), (1, "o")], seed + 5, .05, .22, .6, .5, .30, taille, 1.2); return y + v * .9 + grains(n, 60 * e, seed + 6, (.001, .004), (350, 1500)) * .05 * rale


@son("teryel", 4)
def souffle(i):
    d1, d2, p = (1.15, 1.6, .12), (.9, 2.2, .3), (.7, 1.1, .05); a, b, c = (d1, d2, p, (1.5, 1.9, .4))[i]; return coller(a + b + c + .1, (0, .8, inspire(int(a * SR), 10 + i, 1, .3 + .2 * i)), (a + c, 1, expire(int(b * SR), 20 + i, 1, .35 + .2 * i)))


@son("teryel")
def souffle_proche_boucle(_):
    y = np.zeros(int(23.5 * SR)); t = 0.2; r = R(31)
    for k in range(6):
        a, b, c = r.uniform(1.0, 1.5), r.uniform(1.3, 2.0), r.uniform(.05, .5); y += coller(23.5, (t, .75, inspire(int(a * SR), 40 + k, 1, .4)), (t + a + c, 1, expire(int(b * SR), 50 + k, 1, r.uniform(.2, .8)))); t += a + b + c + r.uniform(.15, .55)
    return boucler(y[:int(23 * SR)], 1.0)


@son("teryel", 3)
def renifle(i):
    r = R(60 + i); L = []; t = .02
    for k in range((3, 5, 4)[i]):
        d = r.uniform(.10, .24) if k < (3, 5, 4)[i] - 1 else r.uniform(.5, .8); n = int(d * SR); e = courbe(n, (0, 0), (.15, 1), (.7, .75), (1, 0)); F, B, P = bouche(n, [(0, "m"), (1, "i")], .95, 1.7, (.5, .8, 1, .8, .6), .03, 70 + k + i * 9); L.append((t, r.uniform(.7, 1), _resonne(bruit(n, 80 + k + i * 9, 500, 11000, 1) * e * (.6 + .6 * slow(n, 40, k)), F, B, P, SR))); t += d + r.uniform(.05, .16)
    return coller(t + .1, *L)


@son("teryel", 4)
def rale(i):
    """Air let go over folds too heavy to close: every beat is heard on its own."""
    d = (2.9, 2.1, 3.8, 2.5)[i]; n = int(d * SR); p = pli(n, (0, 0), (.06, .42), (.4, .50), (.8, .30), (1, 0)); q = pli(n, (0, (.50, .62, .42, .55)[i]), (.45, (.34, .46, .30, .28)[i]), (1, .20)); v = (("a", "o", "u"), ("ae", "a", "o"), ("o", "u", "u"), ("a", "o", "m"))[i]
    y = gorge(n, p, q, pli(n, (0, .72), (.5, .56), (1, .66)), list(zip((0, .5, 1), v)), 100 + i, 26.0, 1.0, .04, .9, .5, .22, .40, 1.1, .6, .8); y = sat(y, 3.0); return y * courbe(n, (0, 0), (.03, 1), (.9, 1), (1, 0)) + .30 * norme(expire(n, 105 + i, .6, .2)) + .35 * inspire(n, 110 + i, .5, .1) * (i == 2)


@son("teryel", 3)
def grogne(i):
    """A warning, mouth almost shut, then the lips draw back."""
    d = (1.9, 2.8, 1.3)[i]; n = int(d * SR); p = pli(n, (0, 0), (.12, .50), (.55, .80), (.8, .60), (1, 0)); q = pli(n, (0, .55), (.45, (1.05, .92, 1.35)[i]), (.8, .75), (1, .45), casse=((.62, .6, .2),)); y = gorge(n, p, q, pli(n, (0, .70), (.6, .60), (1, .72)), [(0, "m"), (.35, "u"), (.65, "a"), (1, "o")], 130 + i, 25.0, 1.05, .035, .55, pli(n, (0, .7), (.5, .5), (1, .85)), pli(n, (0, .30), (.5, .48), (1, .26)), .34, .7, .5, 1.5); y = y + .6 * bp(y, 260, 900, 1); return sat(y, 2.4)


# ---------------------------------------------------------------- her voice
def happe(d, seed, force=1.0):
    """The gulp of air before a scream: big lungs filled through a throat that rattles."""
    n = int(d * SR); a = inspire(n, seed, force, .15, .66); b = gorge(n, pli(n, (0, 0), (.3, .30), (.8, .45), (1, 0)), pli(n, (0, .5), (1, 1.0)), .62, [(0, "u"), (1, "a")], seed + 7, 25.0, 1.0, .09, 1.2, .6, .25, .3, .8); return norme(a) + .35 * b


@son("teryel", 3, .90)
def cri_teryel(i):
    """1: she has seen you. 2: short, thrown in your face. 3: long, breaks three times, ends in the ribs."""
    if i == 0:
        return coller(3.35, (0, .34, happe(.55, 150)), (.50, 1, hurle(2.75, 301)))
    if i == 1:
        return coller(2.15, (0, .30, happe(.30, 151)), (.24, 1, hurle(1.85, 302, haut=3.1, voy=("e", "a", "ae", "ae", "a"), casse=((.30, .55, .16),), fin=.7, rauque=.55)))
    return coller(4.55, (0, .38, happe(.75, 152)), (.70, 1, hurle(3.75, 303, haut=2.2, longueur=26.0, casse=((.18, .60, .08), (.45, .50, .18), (.66, .58, .10)), fin=1.0, rauque=.6)))


@son("teryel", 2, .88)
def cri_brulee(i):
    """Three cries on one breath, higher and higher, then the air that comes back badly."""
    r = R(170 + i); L = [(0, 1, hurle(.95, 171 + i, 1, 3.4, 23.0, ("e", "ae", "ae", "a", "a"), ((.45, .6, .2),), .5, .35)), (.86, .95, hurle(.80, 181 + i, .95, 3.8, 23.0, ("a", "ae", "ae", "ae", "a"), ((.35, .5, .3),), .5, .35)), (1.60, 1, hurle(1.9, 191 + i, 1, 3.0, 24.0, ("ae", "ae", "a", "a", "o"), ((.20, .6, .12), (.48, .5, .25)), 1.0, .6)), (3.55, .45, norme(expire(int(1.3 * SR), 199 + i, 1, 1, .70)))]; return coller(5.0, *L)


@son("teryel")
def cri_loin(_):
    """From the other side of the valley: only what the cold air lets through, and the mountain that answers."""
    x = np.concatenate([hurle(3.4, 205, haut=2.4), np.zeros(int(2.4 * SR))]); x = bp(x, 170, 1900); L = [(0, 1, x)] + [(t, g, bp(x, 170, h)) for t, g, h in ((.62, .33, 1300), (1.17, .20, 1000), (1.75, .15, 800), (2.6, .07, 700))]; y = coller(8.5, *L); return hall(y, 3.2, .8, 6, 1400)[:int(8.5 * SR)]


@son("teryel", 3)
def rire(i):
    """Not a laugh: something that has heard people laugh."""
    r = R(210 + i); L = []; t = .05; h = (230, 195, 270)[i]
    for k in range((7, 5, 9)[i]):
        d = r.uniform(.09, .17); n = int(d * SR); q = k / 8; L.append((t, .9 - q * .5, voix(courbe(n, (0, h * (1.12 - q * .4)), (1, h * (.92 - q * .4))), courbe(n, (0, 0), (.2, 1), (1, 0)), [(0, "h"), (.3, ("a", "o", "e")[i]), (1, "h")], 220 + k + i * 20, .55, .03, .2, .25 + q * .4, .55, .90, 1.0, .25))); t += d + r.uniform(.05, .10) * (1 + q * 2.5)
    L.append((t + .1, .6, norme(inspire(int(.9 * SR), 260 + i, 1, .9)) * .5)); return coller(t + 1.2, *L)


@son("teryel", 3)
def pleure(i):
    """Sobs heard through a door."""
    r = R(270 + i); L = []; t = .05; h = (310, 270, 340)[i]
    for k in range(4):
        d = r.uniform(.45, .9); n = int(d * SR); L.append((t, r.uniform(.7, 1), voix(courbe(n, (0, h), (.25, h * 1.25), (1, h * .82)) * (1 + .03 * np.sin(2 * np.pi * 7.5 * np.arange(n) / SR)), courbe(n, (0, 0), (.15, 1), (.6, .7), (1, 0)), [(0, "i"), (.4, "e"), (1, "m")], 280 + k + i * 9, .5, .02, .15, .2, .6, .97, 1.0, .1))); t += d
        for j in range(r.integers(1, 4)):
            m = int(.11 * SR); L.append((t, .4, norme(inspire(m, 300 + j + k * 5 + i * 50, 1, 0)) * .5)); t += .16
    return bp(coller(t + .3, *L), 160, 5200)


@son("teryel")
def berceuse_boucle(_):
    """What she hums to the empty cradle: eight notes of her own, never quite in tune, the last one always missing."""
    N = [(0, 1.0), (3, .5), (1, 1.4), (0, .8), (-2, 1.6), (0, .9), (3, .5), (5, 1.2), (3, .8), (1, 1.8), (0, .9), (1, .5), (-2, 1.2), (-4, 2.2)]; y = np.zeros(int(23 * SR)); t = .3; r = R(320); base = 196.0
    for k, (s, d) in enumerate(N):
        n = int(d * 1.05 * SR); f = base * 2 ** ((s + r.normal(0, .16)) / 12); g = courbe(n, (0, f * .955), (.18, f * 1.008), (.8, f), (1, f * .97)) * (1 + .009 * np.sin(2 * np.pi * 4.8 * np.arange(n) / SR + k)); v = voix(g, courbe(n, (0, 0), (.14, .8), (.7, 1), (1, 0)), [(0, "m"), (.5, "m"), (1, "u" if k % 4 == 3 else "m")], 330 + k, .32, .012, .10, .10 + .25 * (k % 5 == 4), .66, .90, 1.0, .12); y += coller(23, (t, r.uniform(.8, 1), v)); t += d + (.55 if k in (4, 9) else .02)
        if k in (4, 9):
            y += coller(23, (t - .62, .22, norme(inspire(int(.55 * SR), 350 + k, 1, .3))))
    return boucler(y, 1.0)


@son("teryel")
def murmure_boucle(_):
    """Two mouths whispering at once, in no language: syllables with their breath and no voice."""
    d = 25.0; y = np.zeros((int(d * SR), 2)); r = R(360); V = list("aeiou")
    for c in range(3):
        t = r.uniform(0, .5)
        while t < d - 1.2:
            for k in range(r.integers(3, 9)):
                l = r.uniform(.09, .22); n = int(l * SR); e = courbe(n, (0, 0), (.25, 1), (.7, .8), (1, 0)); F, B, P = bouche(n, [(0, V[r.integers(5)]), (.5, V[r.integers(5)]), (1, V[r.integers(5)])], (.92, .84, 1.02)[c], 1.3, (.9, 1, .8, .5, .3), .03, int(t * 999) + c); x = _resonne(bruit(n, int(t * 1777) + c, 300, 9000, 1) * e, F, B, P, SR)
                if r.random() < .55:                                               # s, sh, kh, t
                    m = int(r.uniform(.03, .09) * SR); lo, hi = ((4500, 11000), (2200, 6500), (900, 2600))[r.integers(3)]; x[:min(m, n)] += (bruit(m, int(t * 3331) + c, lo, hi) * courbe(m, (0, 0), (.3, 1), (1, 0)))[:n] * .25
                y += pan(coller(d, (t, r.uniform(.4, 1), x)), (-.7, .6, .05)[c]); t += l * r.uniform(.8, 1.15)
                if t > d - 1.2:
                    break
            t += r.uniform(.3, 1.3)
    return boucler(y, 1.5)


# ---------------------------------------------------------------- her body
def craque_(seed, f=1.0, mou=.4):
    """One joint: a dry snap, the bone behind it, wet cartilage."""
    r = R(seed); n = int(.16 * SR); t = np.arange(n) / SR; x = bruit(n, seed, 1200 * f, 9000) * np.exp(-t / .0016) + .8 * modes(n, np.array([310, 640, 1130, 1950, 3100]) * f * r.uniform(.8, 1.2, 5), r.uniform(.004, .014, 5), r.uniform(.4, 1, 5), seed + 1); return x + mou * grains(n, 700 * np.exp(-t / .03), seed + 2, (.0008, .003), (400, 2600)) * .5


@son("teryel", 6)
def os_craque(i):
    r = R(400 + i); L = [(.01, 1, craque_(410 + i, r.uniform(.7, 1.2)))]; t = .03
    for k in range((0, 1, 2, 3, 5, 8)[i]):
        t += r.uniform(.03, .16); L.append((t, r.uniform(.3, .9), craque_(420 + i * 10 + k, r.uniform(.7, 1.5))))
    return coller(t + .3, *L)


@son("teryel")
def se_deplie(_):
    """Eight seconds in the corner of the ceiling: vertebrae, one after the other, then the shoulders, then the neck."""
    r = R(480); L = []; t = .3
    while t < 6.9:
        L.append((t, r.uniform(.25, 1), craque_(int(500 + t * 100), r.uniform(.55, 1.4), .7))); t += r.exponential(.16) + .035
    for t in (1.9, 4.2, 6.6):
        L += [(t + .02 * k, 1, craque_(700 + k + int(t * 10), .5 + .05 * k, 1)) for k in range(5)]
    n = int(8.4 * SR); f = bruit(n, 481, 160, 1300) * slow(n, 3, 482) ** 3 * .10; return coller(8.4, *L) + f * courbe(n, (0, 0), (.1, 1), (.8, 1), (1, 0)) + coller(8.4, (.5, .10, norme(rale(2))), (4.4, .16, norme(rale(0))))


def choc(d, seed, F, D, G, lo, hi, dur, mou=.0015):
    """A soft body meeting the floor: a very short burst of noise, and what it makes ring underneath. No pure tone, no gliding pitch: that would be a drum machine."""
    n = int(d * SR); t = np.arange(n) / SR; r = R(seed); e = bruit(n, seed, lo, hi) * np.exp(-t / dur) * (1 - np.exp(-t / mou)); x = bruit(n, seed + 1, None, 1400) * np.exp(-t / (dur * .8)); c = sum(g * np.exp(-t / k) * np.sin(2 * np.pi * f * r.uniform(.93, 1.07) * t) for f, k, g in zip(F, D, G)); return norme(e) * .55 + norme(fftconvolve(x, c)[:n])


def pied_(seed, sol, poids=1.0):
    """Bare foot: heel, then the ball of the foot, the skin that peels off, nails that click before the toes."""
    r = R(seed); n = int(.42 * SR); u = r.uniform(.055, .10); car = sol == "carreaux"
    if car:
        a = choc(.30, seed, (92, 148, 236, 410, 690), (.026, .022, .016, .010, .006), (1, .8, .6, .45, .3), 180, 1900, .009); b = choc(.25, seed + 3, (120, 210, 380, 720, 1150), (.020, .015, .011, .007, .004), (1, .8, .7, .5, .35), 350, 3200, .007); p = bruit(n, seed + 1, 900, 5200, 1) * courbe(n, (0, 0), (.30, 0), (.42, 1), (.58, .15), (1, 0)) * slow(n, 90, seed + 2) ** 2; ong, dg = [2900, 4100, 5600, 7300], .007
    else:
        a = choc(.34, seed, (62, 98, 150, 240), (.034, .028, .018, .010), (1, .8, .5, .3), 70, 800, .020, .004); b = choc(.28, seed + 3, (78, 130, 210, 340), (.026, .020, .012, .007), (1, .7, .5, .3), 100, 1300, .014, .003); p = grains(n, 1300 * courbe(n, (0, 1), (.2, .6), (.45, .9), (.7, .1), (1, 0)), seed + 1, (.0005, .0022), (900, 4800)) * .8; ong, dg = [1500, 2300, 3300], .003
    L = [(0, .9 * poids, a), (u, r.uniform(.40, .65) * poids, b), (0, (.10 if car else .16), norme(p))] + [(max(0, u - .016 + .007 * k + r.uniform(-.004, .004)), r.uniform(.05, .15) * (1 if car else .35), modes(int(.05 * SR), np.array(ong) * r.uniform(.9, 1.1), [dg] * len(ong), r.uniform(.3, 1, len(ong)), seed + k)) for k in range(4)]; return coller(.45, *L)


@son("teryel", 6)
def pas_nu_carreaux(i):
    return pied_(800 + i * 7, "carreaux")


@son("teryel", 6)
def pas_nu_terre(i):
    return pied_(860 + i * 7, "terre")


@son("teryel", 6)
def main_sol(i):
    """On all fours: the palm, then five nails."""
    r = R(900 + i); return coller(.4, (0, .8, choc(.3, 910 + i, (170, 290, 480, 860, 1500), (.016, .012, .009, .006, .004), (1, .8, .8, .6, .4), 400, 4200, .008)), *[(.008 + .009 * k + r.uniform(0, .006), r.uniform(.12, .30), modes(int(.07 * SR), np.array([2300, 3700, 5200, 6900]) * r.uniform(.85, 1.15), [.014, .010, .008, .005], r.uniform(.3, 1, 4), 920 + i * 8 + k)) for k in range(5)])


def griffes_(d, seed, bois=True, doigts=4, vitesse=1.0):
    """Nails dragged along: each one sticks and slips on its own, and the panel sings underneath."""
    n = int(d * SR); r = R(seed); y = np.zeros(n)
    for k in range(doigts):
        v = courbe(n, (0, 0), (.08, .8), (.5, 1), (.9, .7), (1, 0)) * (.6 + .6 * slow(n, 7, seed + k)); f = (85 + 60 * k) * vitesse * (.4 + v); ph = np.cumsum(f * (1 + .25 * bp(R(seed + 20 + k).standard_normal(n), None, 90) * 6)) / SR; dent = (ph % 1); e = np.exp(-dent * 7) * v; y += r.uniform(.6, 1) * bp(e * R(seed + 40 + k).standard_normal(n) + np.diff(dent, prepend=0) * -.35 * v, 900 if bois else 1700, 8500)
    if bois:
        t = np.arange(int(.25 * SR)) / SR; ir = sum(a * np.exp(-t / d_) * np.sin(2 * np.pi * f * t) for f, d_, a in ((142, .05, 1), (233, .04, .8), (391, .03, .7), (640, .02, .5), (1120, .012, .4))); y = y + fftconvolve(y, ir)[:n] * .035
    return y + grains(n, 260, seed + 60, (.0006, .002), (1500, 6500)) * .05 * np.abs(y).max()


@son("teryel", 3)
def griffes_bois(i):
    return griffes_((1.3, .7, 2.4)[i], 1000 + i * 100)


@son("teryel", 3)
def griffes_mur(i):
    return griffes_((1.6, .9, 2.8)[i], 1400 + i * 100, False, 5, .8)


@son("teryel")
def griffes_longues(_):
    """The whole length of the corridor, one finger."""
    n = int(7.5 * SR); y = griffes_(7.5, 1800, False, 1, 1.5) + .4 * griffes_(7.5, 1850, True, 1, .7); a = 1 + .5 * np.sin(np.arange(n) / SR * 2 * np.pi * .9); return y * a * courbe(n, (0, .35), (.6, .8), (.95, 1), (1, 0))


@son("teryel", 4)
def etoffe(i):
    """Heavy, dirty wool moving."""
    d = (.7, 1.0, .5, 1.3)[i]; n = int(d * SR); e = courbe(n, (0, 0), (.2, 1), (.45, .4), (.65, .8), (1, 0)); return bruit(n, 1900 + i, 180, 2300, 1) * e * (.5 + .7 * slow(n, 30, 1910 + i)) + grains(n, 400 * e, 1920 + i, (.0006, .002), (900, 4500)) * .12


@son("teryel")
def robe_traine_boucle(_):
    n = int(9.2 * SR); m = .35 + .65 * (.5 + .5 * np.sin(2 * np.pi * np.arange(n) / SR / 1.15)) ** 2; return boucler((bruit(n, 1930, 140, 1800, 1) * (.5 + .6 * slow(n, 24, 1931)) + bruit(n, 1932, 2500, 6000) * .10 * slow(n, 40, 1933) ** 2) * m + grains(n, 130, 1934, (.0006, .002), (900, 4200)) * .25, 1.15)


@son("teryel", 3)
def collier(i):
    """Teeth, cloves, coral and one finger bone knocking together."""
    r = R(1950 + i); return coller(.8, *[(abs(r.normal(.08, .10)) + .3 * r.random() ** 2, r.uniform(.2, 1), modes(int(.05 * SR), np.array([1900, 3300, 4700, 6400]) * r.uniform(.7, 1.4), [.007, .005, .004, .003], r.uniform(.3, 1, 4), 1960 + k + i * 20)) for k in range((7, 11, 16)[i])])


@son("teryel")
def rampe_plafond_boucle(_):
    """Hands and knees overhead, dust coming down."""
    r = R(1990); d = 10.6; L = []; t = .2
    while t < d - .6:
        L += [(t, r.uniform(.5, 1), bp(main_sol(int(r.integers(6))), 90, 2600)), (t + .10, .5, bp(etoffe(int(r.integers(4))), 150, 1400) * .3)]; t += r.uniform(.28, .75)
    return boucler(coller(d, *L) + grains(int(d * SR), 26, 1991, (.0008, .003), (2200, 7000)) * .10, .6)


@son("teryel")
def chute_plafond(_):
    n = int(1.6 * SR); t = np.arange(n) / SR; return coller(1.6, (0, .35, norme(etoffe(3))), (.42, 1, choc(1.1, 2000, (41, 66, 104, 170, 290), (.12, .09, .06, .03, .015), (1, .8, .6, .4, .25), 60, 1400, .035)), (.45, .8, norme(main_sol(2))), (.50, .7, norme(main_sol(4))), (.47, .6, norme(os_craque(4))), (.60, .35, norme(collier(2))))


@son("teryel")
def s_effondre(_):
    """The dress falls with nobody in it: the breath stops in the middle, wool, beads, then nothing at all."""
    n = int(3.0 * SR); a = inspire(int(.9 * SR), 2010, 1, .8); a = a[:int(.62 * SR)]; a[-60:] *= np.linspace(1, 0, 60); w = bruit(n, 2011, 90, 700, 1) * courbe(n, (0, 0), (.14, 0), (.24, 1), (.36, .2), (1, 0)); return coller(3.0, (0, .5, norme(a)), (.52, .8, norme(etoffe(1))), (.70, 1, norme(w)), (.86, .8, norme(etoffe(3))), (.98, .5, norme(collier(2))), (1.35, .15, norme(collier(0))))


@son("teryel", 2)
def mange(i):
    """Not looked at. Wet, patient, with a bone in it."""
    r = R(2030 + i); d = 4.6; L = []; t = .1
    while t < d - .5:
        n = int(r.uniform(.12, .28) * SR); e = courbe(n, (0, 0), (.3, 1), (1, 0)); f = courbe(n, (0, r.uniform(300, 600)), (1, r.uniform(700, 1500))); w = _resonne(bruit(n, int(t * 999) + i, 200, 5000) * e, np.stack([f, f * 2.3], 1), np.full((n, 2), 160.), np.full((n, 2), 1.), SR); L.append((t, r.uniform(.5, 1), w * .8 + grains(n, 900 * e, int(t * 777) + i, (.0008, .003), (500, 2600)) * .3))
        if r.random() < .22:
            L.append((t + .05, .35, craque_(int(t * 555) + i, 1.2, .8)))
        t += r.uniform(.16, .42)
    return coller(d, *L)


# ---------------------------------------------------------------- the house at night
@son("maison", 6)
def maison_craque(i):
    """Old beams that cool down."""
    r = R(2100 + i); d = 1.6; n = int(d * SR); L = []; t = .05
    for k in range((1, 2, 3, 6, 2, 9)[i]):
        m = int(.3 * SR); f = r.uniform(90, 260); L.append((t, r.uniform(.4, 1), modes(m, f * np.array([1, 2.1, 3.7, 5.9, 9.3]), [.06, .04, .02, .012, .006], [1, .7, .5, .35, .25], 2110 + k + i * 10) + .5 * bruit(m, 2120 + k + i * 10, 700, 5000) * np.exp(-np.arange(m) / SR / .003))); t += r.exponential(.10) + .02
    return hall(coller(d, *L), .5, .25, 7, 2200, False)[:int(1.9 * SR), 0] if False else coller(d, *L)


@son("maison", 4)
def goutte(i):
    """A drop in deep water, from high up."""
    n = int(.6 * SR); t = np.arange(n) / SR; f = (620, 880, 740, 1100)[i]; b = np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * (1 - np.exp(-t / .035)))) / SR) * np.exp(-t / .045) * (1 - np.exp(-t / .003)); return coller(.7, (0, .25, bruit(300, 2200 + i, 2000, 9000) * np.exp(-np.arange(300) / 60)), (.018, 1, b), (.075, .35, np.interp(np.arange(n) * 1.35, np.arange(n), b, right=0)))


@son("maison")
def cave_boucle(_):
    """Under the axxam: a room without walls that one can hear, water far off, air that comes from nowhere."""
    d = 34.0; n = int(d * SR); r = R(2300); y = np.zeros((n, 2))
    for c in range(2):
        x = bruit(n, 2301 + c, 28, 120, 1) * (.6 + .6 * slow(n, .25, 2303 + c)); F = np.stack([np.full(n, f) * (1 + .03 * slow(n, .3, 2310 + k + c)) for k, f in enumerate((61, 97, 143, 211))], 1); y[:, c] = norme(x) * .35 + norme(_resonne(bruit(n, 2320 + c, 40, 400), F, np.full((n, 4), 3.5), np.broadcast_to(np.array([1, .7, .4, .25]), (n, 4)).copy(), SR)) * .45
    L = [(r.uniform(.5, d - 4), r.uniform(.05, .22), norme(goutte(int(r.integers(4)))), r.uniform(-.8, .8)) for _ in range(13)]; g = sum(pan(coller(d, (t, a, x)), p) for t, a, x, p in L); h = np.stack([fftconvolve(g[:, c], R(2330 + c).standard_normal(int(3.4 * SR)) * np.exp(-np.arange(int(3.4 * SR)) / SR * 2.0))[:n] for c in range(2)], 1); return boucler(y + g * .6 + bp(h.T, 150, 3200).T * .010, 3.0)


@son("maison")
def vent_cheminee_boucle(_):
    """The wind finds the flue and plays it."""
    n = int(27 * SR); w = slow(n, .5, 2400) ** 1.6; f = 128 * (1 + .16 * w + .02 * slow(n, 4, 2401)); F = np.stack([f, f * 2.01, f * 3.02, f * 4.05], 1); x = bruit(n, 2402, 60, 2600, 1) * (.15 + w); return boucler(norme(_resonne(x, F, np.stack([4 + 14 * w, 7 + 20 * w, 14 + 30 * w, 30 + 40 * w], 1), np.broadcast_to(np.array([1, .8, .35, .18]), (n, 4)).copy(), SR)) + norme(bruit(n, 2403, 200, 1500, 1) * w) * .18, 2.5)


@son("maison", 2)
def chacal_loin(i):
    """Jackals on the other slope, one starts, the others answer."""
    r = R(2500 + i); y = np.zeros(int(9.5 * SR))
    for k in range((3, 5)[i]):
        t = r.uniform(0, 1.2) + k * .9; d = r.uniform(1.4, 2.6); n = int(d * SR); h = r.uniform(520, 900); f = courbe(n, (0, h * .6), (.18, h), (.55, h * 1.15), (.8, h * .95), (1, h * .6)) * (1 + .03 * np.sin(2 * np.pi * 6.5 * np.arange(n) / SR + k)); y += coller(9.5, (t, r.uniform(.4, 1), voix(f, courbe(n, (0, 0), (.1, .8), (.6, 1), (1, 0)), [(0, "u"), (.4, "o"), (1, "u")], 2510 + k + i * 10, .06, .008, .06, .05, .6, 1.25, .8)))
        for j in range(r.integers(0, 5)):
            m = int(.13 * SR); y += coller(9.5, (min(t + d + .18 * j, 9.2), .6, voix(courbe(m, (0, h), (1, h * .7)), courbe(m, (0, 0), (.2, 1), (1, 0)), [(0, "a"), (1, "o")], 2550 + j + k * 6 + i * 40, .15, .02, .1, .1, .6, 1.25)))
    return hall(bp(y, 350, 2400), 2.6, .9, 8, 1600)[:int(9.5 * SR)]


@son("maison", 2)
def chouette(i):
    """A tawny owl in the ash tree."""
    L = []
    for t, d, f in ((.1, .75, 690), (2.1, .16, 700), (2.45, 1.25, 715)) if i == 0 else ((.1, .22, 1150), (.42, .26, 1250)):
        n = int(d * SR); w = 1 + (.035 * np.sin(2 * np.pi * 13 * np.arange(n) / SR) * courbe(n, (0, 0), (.4, 1), (1, .4)) if d > 1 else 0); g = courbe(n, (0, f * .93), (.3, f), (1, f * .95)) * w; ph = 2 * np.pi * np.cumsum(g) / SR; L.append((t, 1, (np.sin(ph) + .13 * np.sin(2 * ph) + .05 * np.sin(3 * ph)) * courbe(n, (0, 0), (.18, 1), (.75, .8), (1, 0)) + bruit(n, 2600 + i, 500, 1400) * .02))
    return hall(coller(4.4, *L), 1.8, .5, 9, 2400)[:int(4.6 * SR)]


@son("maison")
def telephone_sonne(_):
    """The grey PTT set: a hammer between two gongs, a second and a half on, three and a half off; the line has been cut since the summer."""
    n = int(1.5 * SR); y = np.zeros(int(5.0 * SR)); k = 0
    for t in np.arange(0, 1.5, 1 / 50):
        f = np.array([1085, 2230, 2985, 4470, 6100]) if k % 2 else np.array([1290, 2610, 3560, 5180, 7000]); m = int(.9 * SR); y += coller(5.0, (t, R(2700 + k).uniform(.8, 1), modes(m, f, [.22, .15, .09, .05, .03], [1, .7, .55, .4, .25], 2701) + .3 * bruit(m, 2750 + k, 900, 6000) * np.exp(-np.arange(m) / SR / .002))); k += 1
    return y + .15 * fftconvolve(y, modes(2000, [420, 780, 1250], [.01, .008, .005], [1, .7, .5]))[:len(y)]


@son("maison")
def telephone_souffle_boucle(_):
    """In the receiver of a dead line: hum, crackle, and somebody."""
    d = 17.0; n = int(d * SR); t = np.arange(n) / SR; y = .05 * np.sin(2 * np.pi * 50 * t) + .03 * np.sin(2 * np.pi * 150 * t) + bruit(n, 2800) * .035 + grains(n, 9, 2801, (.0005, .002), (900, 3000)) * .30; u = 1.0; k = 0
    while u < d - 4:
        y += coller(d, (u, .30, norme(inspire(int(1.2 * SR), 2810 + k, 1, .2))), (u + 1.4, .42, norme(expire(int(1.7 * SR), 2820 + k, 1, .4)))); u += 3.6; k += 1
    return boucler(sat(bp(y, 320, 3100, 3), 1.6), 1.2)


@son("maison")
def radio_boucle(_):
    """The transistor between two stations: a lute that somebody is playing very far away, or long ago."""
    d = 26.0; n = int(d * SR); r = R(2900); y = np.zeros(n); G = [0, 1, 4, 5, 7, 8, 11, 12]; t = .4; p = 3
    while t < d - 1.5:                                                          # plucked strings, a hijaz walk
        p = int(np.clip(p + r.integers(-2, 3), 0, 7)); f = 146.8 * 2 ** (G[p] / 12) * 1.0; m = int(1.3 * SR); per = int(SR / f); b = R(int(t * 1000)).uniform(-1, 1, per); x = np.zeros(m); x[:per] = b
        x = _corde(x, per, .9965); y += coller(d, (t, r.uniform(.5, 1), x)); t += r.choice([.19, .19, .38, .38, .76])
    y = norme(y) * (.25 + .75 * slow(n, .4, 2901)); s = bruit(n, 2902) * (.16 + .30 * slow(n, .5, 2903) ** 2); q = np.sin(2 * np.pi * np.cumsum(900 + 1500 * slow(n, .25, 2904)) / SR) * .06 * slow(n, .6, 2905) ** 2; return boucler(sat(bp(y * .7 + s + q, 380, 3300, 3), 1.8), 2.0)


@njit(cache=True)
def _corde(x, p, g):
    for i in range(p + 1, len(x)):
        x[i] += g * .5 * (x[i - p] + x[i - p - 1])
    return x


@son("maison", 3)
def volet(i):
    """A shutter the wind has got hold of."""
    r = R(3000 + i); L = []; t = .05
    for k in range((1, 3, 2)[i]):
        m = int(.5 * SR); L.append((t, 1 - .28 * k, modes(m, np.array([118, 196, 310, 527, 890]) * r.uniform(.95, 1.05), [.09, .07, .05, .03, .015], [1, .9, .7, .5, .35], 3010 + k) + .6 * bruit(m, 3020 + k + i * 5, 200, 4200) * np.exp(-np.arange(m) / SR / .008))); t += r.uniform(.13, .32)
    return coller(t + .6, *L)


@son("maison")
def corde_puits_boucle(_):
    """The rope of the well turning with nobody there: the pulley needs oil."""
    n = int(12.6 * SR); t = np.arange(n) / SR; w = (.5 + .5 * np.sin(2 * np.pi * t / 2.1)) ** 1.5; f = 610 * (1 + .35 * w + .02 * slow(n, 12, 3100)); ph = np.cumsum(f) / SR; s = np.sign(np.sin(2 * np.pi * ph)) * w ** 3 * slow(n, 26, 3101); F = np.stack([np.full(n, q) for q in (830., 1540., 2700.)], 1); y = _resonne(s + bruit(n, 3102, 400, 5000) * .15 * w, F, np.full((n, 3), 90.), np.broadcast_to(np.array([1, .7, .4]), (n, 3)).copy(), SR); return boucler(norme(y) * .8 + bruit(n, 3103, 120, 900) * .05 * w + grains(n, 40 * w, 3104, (.001, .004), (300, 1400)) * .3, 2.1)


# ---------------------------------------------------------------- the hunt
def sub_(d, f0, f1, k=3.0):
    n = int(d * SR); f = f1 + (f0 - f1) * np.exp(-np.arange(n) / SR * k); return np.sin(2 * np.pi * np.cumsum(f) / SR)


@son("chasse", 4, .86)
def sursaut(i):
    """She is there. One blow, strings scraped the wrong way, the floor that goes."""
    d = (2.4, 1.8, 3.2, 2.0)[i]; n = int(d * SR); t = np.arange(n) / SR; r = R(3200 + i); y = np.zeros((n, 2)); hit = sub_(d, 170, 31, 9) * np.exp(-t / .42) * 1.0 + bruit(n, 3201 + i, 40, 2600) * np.exp(-t / .035) * .35
    for k in range(9):                                                           # cluster of bowed strings, all of them too close
        f = (415, 587, 330, 740)[i] * 2 ** (r.uniform(-1.5, 13) / 12) * (1 + .010 * np.sin(2 * np.pi * r.uniform(4, 8) * t + k)) * (1 + (.05 if i % 2 else -.04) * t / d); s = 2 * ((np.cumsum(f) / SR + r.random()) % 1) - 1; s = bp(s, 500, 6500, 1) * (.7 + .5 * slow(n, 28, 3210 + k)); y += pan(s * np.exp(-t / (.55 + .1 * k)) * (1 - np.exp(-t / .004)) * .085, r.uniform(-.9, .9))
    y += hit[:, None] * .75; v = hurle(min(d, 1.4), 3220 + i, haut=(2.9, 3.4, 2.5, 3.7)[i]) * .26; y[:len(v)] += v[:, None]; return sat(y, 1.7)


@son("chasse")
def reperee(_):
    """Her head turns towards you: everything that was sounding is sucked in."""
    n = int(3.0 * SR); t = np.arange(n) / SR; e = courbe(n, (0, 0), (.55, .5), (.80, 1), (.805, 0), (1, 0)); y = np.zeros((n, 2))
    for k in range(7):
        f = 220 * 2 ** ((k * 1.06 - 3) / 12) * (1 + .5 * (t / 3) ** 3); y += pan(bp(2 * ((np.cumsum(f) / SR + k * .13) % 1) - 1, 200, 5000, 1) * e * .10, np.sin(k * 2.2))
    y += (bruit(n, 3300, 300, 8000, 1) * e ** 2 * .10)[:, None]; b = coller(3.0, (2.42, .9, sub_(.55, 120, 38, 12) * np.exp(-np.arange(int(.55 * SR)) / SR / .14))); return y + b[:, None]


def bendir(d, f, seed, g=1.0):
    """Frame drum with its two gut snares buzzing under the skin."""
    n = int(d * SR); t = np.arange(n) / SR; x = modes(n, f * np.array([1, 1.59, 2.14, 2.65, 3.6]), [.22, .12, .09, .06, .04], [1, .55, .4, .25, .2], seed) * (1 - np.exp(-t / .0012)); return g * (x + .35 * np.tanh(6 * np.abs(modes(n, [f], [.2], [1], seed))) * bruit(n, seed + 1, 900, 4200) * np.exp(-t / .16) * .35 + .3 * bruit(n, seed + 2, 300, 5200) * np.exp(-t / .006))


@son("chasse", 1, .90)
def poursuite_boucle(_):
    """Chase: three bendirs in ten beats, like a wedding procession that has gone mad, a drone that climbs a quarter tone, breath on every other bar. 10 beats at 168 a minute, eight bars."""
    b = 60 / 168 / 2 * 2; mes = 10 * b / 1; N = 8; d = mes * N; y = np.zeros((int((d + 2.0) * SR), 2)); r = R(3400); D = d + 2.0; motif = [(0, 1.0, 0), (1.5, .45, 1), (2, .8, 0), (3, .5, 2), (4, .95, 0), (4.5, .4, 1), (5, .5, 2), (6, 1.0, 0), (7, .55, 1), (7.5, .55, 2), (8, .85, 0), (9, .6, 1), (9.5, .5, 2)]; F = (78, 131, 178); C = {(k, v): bendir(.9, F[k], 3410 + k * 10 + v) for k in range(3) for v in range(4)}
    for m in range(N + 1):
        for q, g, k in motif:
            t = m * mes + q * b + r.normal(0, .004)
            if 0 <= t < D - .05:
                i = int(t * SR); x = C[k, int(r.integers(4))] * g * r.uniform(.85, 1.05) * (1.12 if m % 4 == 3 else 1); l = min(len(x), len(y) - i); y[i:i + l] += pan(x[:l], (0, -.55, .6)[k])
    n = len(y); t = np.arange(n) / SR; u = (t % d) / d; dr = np.zeros((n, 2))
    for k, (f, p) in enumerate(((55, 0), (55 * 1.007, -.5), (82.4, .5), (116.5, -.8), (117.9, .8), (233.8, 0))):
        g = f * (1 + (.0 if k < 3 else .030) * np.sin(np.pi * u) ** 2); s = bp(2 * ((np.cumsum(g) / SR) % 1) - 1, None, 380 + 900 * (k > 3), 2); dr += pan(s * (.6 + .4 * np.sin(2 * np.pi * t / (mes / 2) + k)) * (.30 if k < 3 else .16), p)
    y = norme(y) * .95 + dr * .45
    for m in (1, 3, 5, 7):
        i = int((m * mes + 6 * b) * SR); x = norme(inspire(int(.9 * SR), 3450 + m, 1, .6)) * .16; y[i:i + len(x)] += pan(x, (-1) ** (m // 2) * .7)
    k = int(d * SR); e = y[k:k + int(1.5 * SR)] * np.linspace(1, 0, int(1.5 * SR))[:, None] * 0; return sat(y[:k] + np.pad(e, ((0, k - len(e)), (0, 0))), 1.5)


@son("chasse")
def cachette_boucle(_):
    """Hidden: your own heart, your own breath held behind your hand, and the house listening."""
    d = 19.2; n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n); m = int(.3 * SR); tt = np.arange(m) / SR; c1 = np.sin(2 * np.pi * (46 * tt + 5 * (1 - np.exp(-tt / .02)))) * np.exp(-tt / .065); c2 = np.sin(2 * np.pi * (58 * tt + 5 * (1 - np.exp(-tt / .015)))) * np.exp(-tt / .045); k = 0
    while k * .60 < d:
        y += coller(d, (k * .60 + .01, 1, c1), (k * .60 + .20, .6, c2)); k += 1
    for j, u in enumerate(np.arange(.6, d - 2.5, 3.2)):
        y += coller(d, (u, .10, norme(bp(inspire(int(.9 * SR), 3500 + j, 1, 0, 1.05), 500, 4000))), (u + 1.5, .08, norme(bp(expire(int(1.1 * SR), 3520 + j, 1, 0, 1.05), 400, 3500))))
    s = np.stack([y + .10 * norme(bruit(n, 3540 + c, 30, 95) * (.5 + slow(n, .4, 3550 + c))) + .02 * np.sin(2 * np.pi * (6120 + 7 * c) * t) * slow(n, .5, 3560) for c in range(2)], 1); return np.concatenate([s[int(1.2 * SR):], s[:int(1.2 * SR)]]) if False else boucler(s, 1.2)


@son("chasse")
def presence_boucle(_):
    """She is in the room and you have not seen her: almost nothing, two notes that beat against each other, a wet finger on a glass."""
    d = 33.0; n = int(d * SR); t = np.arange(n) / SR; y = np.zeros((n, 2))
    for k, (f, g, p) in enumerate(((36.7, 1, 0), (38.9, .8, .2), (73.1, .35, -.6), (77.9, .30, .6), (1174, .035, -.8), (1191, .032, .8), (1760, .016, .3), (2489, .010, -.3))):
        y += pan(np.sin(2 * np.pi * np.cumsum(f * (1 + .004 * (slow(n, .7, 3600 + k) - .5))) / SR) * g * (.35 + .65 * slow(n, .3, 3610 + k)), p)
    y += np.stack([bruit(n, 3620 + c, 60, 260, 1) * slow(n, .35, 3622 + c) ** 2 for c in range(2)], 1) * .25; return boucler(y, 3.0)


@son("chasse")
def disparait(_):
    """She was at the end of the corridor. The light goes and comes back."""
    n = int(4.2 * SR); t = np.arange(n) / SR; x = norme(bp(hurle(1.5, 3700, haut=2.3)[::-1], 200, 3800)) * .5; w = np.zeros((n, 2)); w[:len(x)] = x[:, None] * np.linspace(.1, 1, len(x))[:, None] ** 2; b = np.zeros(n); i = len(x); b[i:] = (sub_(4.2, 90, 27, 4) * np.exp(-t / .7))[:n - i]; f = norme(bruit(n, 3701, 150, 1400, 1)) * np.where(np.arange(n) > i, np.exp(-(t - i / SR) / .5), 0) * .14; return w + b[:, None] * .9 + np.stack([f, np.roll(f, 500)], 1)


# ---------------------------------------------------------------- files
def ecrire(k):
    f, i, dossier, niveau = S[k]; x = np.nan_to_num(np.asarray(f(i), float)); os.makedirs(os.path.join(OUT, dossier), exist_ok=True); lo = 18; n = len(x)
    from scipy.signal import butter, sosfiltfilt
    x = sosfiltfilt(butter(2, lo, "high", fs=SR, output="sos"), x, axis=0) if not k.endswith("_boucle") else x - x.mean(0); q = max(np.abs(x).max(), 1e-9); r = np.sqrt((x ** 2).mean()) / q
    if r < .035:                                                                 # a single click must not decide of the level
        l = np.quantile(np.abs(x), .9995); x = np.where(np.abs(x) > l, np.sign(x) * (l + (q - l) * np.tanh((np.abs(x) - l) / (q - l + 1e-9)) * .35), x)
    x = x / (np.abs(x).max() + 1e-9) * niveau
    if not k.endswith("_boucle"):
        e = int(.012 * SR); u = np.linspace(0, 1, e); u = u if x.ndim == 1 else u[:, None]; x[-e:] *= u[::-1]; d = int(.001 * SR); x[:d] *= u[:: max(1, e // d)][:d]
    w = os.path.join("/tmp", "ghriba_%s_%d.wav" % (k, os.getpid())); wavfile.write(w, SR, (x * 32767).astype(np.int16)); o = os.path.join(OUT, dossier, k + ".ogg"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "6", o], check=True); os.remove(w); return k, n / SR, x.ndim


def lire(k):
    """A delivered file, stereo, float."""
    p = next(os.path.join(OUT, d, k + ".ogg") for d in ("teryel", "maison", "chasse", "") if os.path.exists(os.path.join(OUT, d, k + ".ogg"))); w = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ar", str(SR), "-ac", "2", "-"], capture_output=True).stdout; return np.frombuffer(w, np.int16).reshape(-1, 2) / 32768


def placer(y, t, k, g=1.0, p=0.0, prof=0.0, sourd=None, coupe=None, vitesse=1.0):
    """Puts a sound in a mix: gain, side (-1 left, 1 right), prof: how much room round it, sourd: cut-off when a door is in between."""
    x = lire(k) if isinstance(k, str) else k; x = x[:int(coupe * SR)].copy() if coupe else x.copy()
    if vitesse != 1:
        q = np.arange(0, len(x) - 1, vitesse); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    e = min(len(x) // 3, int(.02 * SR)); x[-e:] *= np.linspace(1, 0, e)[:, None]
    if sourd:
        x = np.stack([bp(x[:, c], None, sourd) for c in (0, 1)], 1)
    x = x * np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.414 * g
    if prof:
        m = x.mean(1); h = hall(m, 1.1, 1, 77, 2600) - np.concatenate([m, np.zeros(int(1.1 * SR))])[:, None]; z = np.zeros((len(h), 2)); z[:len(x)] = x * (1 - prof * .6); x = z + h * prof * .5
    i = int(t * SR); m = min(len(x), len(y) - i)
    if m > 0:
        y[i:i + m] += x[:m]


def scene_cachette():
    """72 seconds in the wardrobe, to be heard with headphones: what the files give once they are put together. -> media/sons/scene_cachette.mp3"""
    y = np.zeros((74 * SR, 2)); r = R(9000); P = lambda *a, **k: placer(y, *a, **k)
    for t in range(0, 60, 24):
        P(t, "vent_cheminee_boucle", .10, -.3, sourd=900)
    for t in (0, 30):
        P(t, "presence_boucle", .20 if t else .14)
    for t in np.arange(0, 60, 18):
        P(t, "cachette_boucle", .34)
    P(1.5, "maison_craque_4", .30, -.6, .7); P(5.0, "chouette_1", .16, .7, .5, 1800); P(9.0, "maison_craque_6", .30, .5, .6); P(11.0, "porte_grince", .45, -.8, .8, 2600)
    t, k = 14.5, 0                                                               # bare feet, from the left, up to the slits
    while t < 27:
        u = (t - 14.5) / 12.5; P(t, "pas_nu_carreaux_%d" % (k % 6 + 1), .12 + .50 * u ** 1.6, -.85 + .85 * u, .7 - .45 * u, 1500 + 6000 * u, vitesse=r.uniform(.94, 1.06)); P(t + .18, "etoffe_%d" % (k % 4 + 1), .04 + .16 * u, -.85 + .85 * u, .4, 1800 + 3000 * u)
        if k % 3 == 1:
            P(t + .1, "collier_%d" % (k % 3 + 1), .03 + .13 * u, -.85 + .85 * u, .4)
        t += r.uniform(.86, 1.12) + (.5 if u > .8 else 0); k += 1
    P(28.6, "souffle_2", .42, .0, .15, 6000); P(32.6, "renifle_2", .50, .05, .1, 7000); P(35.4, "os_craque_5", .42, .0, .2); P(36.8, "souffle_4", .50, .1, .1, 6000); P(41.0, "griffes_bois_3", .34, .15, .1); P(44.4, "rire_2", .20, .1, .25, 3500)
    t, k = 48.0, 0                                                               # she goes away; she stops
    while t < 54:
        u = (t - 48) / 6; P(t, "pas_nu_carreaux_%d" % (k % 6 + 1), .5 - .34 * u, .1 + .8 * u, .3 + .4 * u, 6500 - 4500 * u); P(t + .2, "etoffe_%d" % (k % 4 + 1), .14 - .08 * u, .1 + .8 * u, .4, 3500); t += r.uniform(.86, 1.05); k += 1
    y[int(55.6 * SR):int(59.0 * SR)] *= np.linspace(1, .12, int(59.0 * SR) - int(55.6 * SR))[:, None]; y[int(59.0 * SR):] *= .12
    P(59.05, "sursaut_1", .95); P(59.25, "cri_teryel_1", .62, .0, .35, coupe=2.9); P(59.1, "porte_claque", .5); P(60.6, "poursuite_boucle", .62, coupe=12.6)
    for k, t in enumerate(np.arange(61.6, 71.5, .31)):
        P(t, "pas_nu_carreaux_%d" % (k % 6 + 1), .55, .25 * (-1) ** k, .35, vitesse=1.12)
    P(64.6, "cri_teryel_2", .40, -.6, .6); P(68.2, "grogne_1", .5, .4, .4); y[int(70.6 * SR):] *= np.linspace(1, 0, len(y) - int(70.6 * SR))[:, None] ** 1.5
    y = np.tanh(y * 1.15) / np.tanh(1.15) if np.abs(y).max() > 1 else y; y = y / np.abs(y).max() * .89; o = os.path.join(ROOT, "media/sons"); os.makedirs(o, exist_ok=True); w = "/tmp/ghriba_scene_%d.wav" % os.getpid(); wavfile.write(w, SR, (y * 32767).astype(np.int16)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-b:a", "192k", os.path.join(o, "scene_cachette.mp3")], check=True); os.remove(w); e = [20 * np.log10(np.sqrt((y[i:i + 2 * SR] ** 2).mean()) + 1e-9) for i in range(0, len(y) - SR, 2 * SR)]; print("niveau moyen toutes les 2 s :", " ".join("%.0f" % v for v in e))


def controle():
    """Level, true length, clipping, silence, seam of the loops, brightness; and the spectrograms, eight to a sheet."""
    from scipy.signal import spectrogram
    from PIL import Image, ImageDraw
    L, im = [], []
    for k, (f, i, dossier, niveau) in S.items():
        p = os.path.join(OUT, dossier, k + ".ogg"); w = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ar", str(SR), "-ac", "2", "-"], capture_output=True).stdout; r = SR; x = np.frombuffer(w, np.int16).reshape(-1, 2) / 32768; x = x[:, 0] if np.array_equal(x[:, 0], x[:, 1]) else x; m = x if x.ndim == 1 else x.mean(1); q = np.abs(x).max(); rms = np.sqrt((m ** 2).mean()); fq, t, Z = spectrogram(m, r, nperseg=1024, noverlap=640); c = (Z.mean(1) * fq).sum() / Z.mean(1).sum(); vide = (np.abs(m) < 1e-3).mean(); a = np.abs(np.diff(m)).max()
        cout = abs(m[0] - m[-1]) if k.endswith("_boucle") else 0; e = lambda s: np.sqrt((s ** 2).mean()); niv = abs(20 * np.log10((e(m[:r // 2]) + 1e-6) / (e(m[-r // 2:]) + 1e-6))) if k.endswith("_boucle") else 0; alerte = [n for n, b in (("sature", q > .995), ("faible", rms < .008), ("saut au raccord", cout > max(.02, 1.3 * a)), ("vide", vide > .75)) if b]; L.append((k, dossier, len(m) / r, x.ndim, 20 * np.log10(q + 1e-9), 20 * np.log10(rms + 1e-9), c, cout, niv, alerte)); print("%-26s %-7s %5.1f s %s  crete %5.1f  moyen %5.1f dB  centre %5.0f Hz  raccord %.3f / %.1f dB  %s" % (k, dossier, len(m) / r, "st" if x.ndim > 1 else "mo", L[-1][4], L[-1][5], c, cout, niv, " ".join(alerte)))
        fl = np.geomspace(40, 16000, 200); D = 10 * np.log10(np.stack([np.interp(fl, fq, Z[:, j]) for j in np.linspace(0, len(t) - 1, 380).astype(int)], 1) + 1e-12); D = np.clip((D - D.max() + 75) / 75, 0, 1)[::-1]; g = Image.fromarray((np.stack([D ** .8, D ** 1.8, D ** 4], 2) * 255).astype(np.uint8)); ImageDraw.Draw(g).text((4, 3), "%s  %.1f s" % (k, len(m) / r), fill=(255, 255, 255)); im.append(g)
    os.makedirs(os.path.join(ROOT, "media/sons"), exist_ok=True)
    for j in range(0, len(im), 32):
        q = im[j:j + 32]; o = Image.new("RGB", (4 * 384, -(-len(q) // 4) * 204)); [o.paste(g, (i % 4 * 384, i // 4 * 204)) for i, g in enumerate(q)]; o.save(os.path.join(ROOT, "media/sons/spectres_%d.webp" % (j // 32 + 1)), quality=80)
    print(len(L), "sons,", sum(1 for l in L if l[-1]), "a revoir"); return L


if __name__ == "__main__":
    if "controle" in sys.argv:
        controle()
    elif "scene" in sys.argv:
        scene_cachette()
    else:
        noms = [k for k in S if not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])]
        with ProcessPoolExecutor(int(os.environ.get("FILS", "4"))) as ex:
            for k, d, c in ex.map(ecrire, noms):
                print("%-26s %.1f s" % (k, d), flush=True)
