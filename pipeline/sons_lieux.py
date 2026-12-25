"""Sounds of the last two places: the Akfadou forest and the school. All computed, nothing recorded. -> game/assets/audio/foret/, ecole/
Same tools as sons_objets.py; the bell of the school is a small bronze bell with its real partials (hum, prime, tierce, quint, nominal), the bracelets are thin silver rings.
`python pipeline/sons_lieux.py [name ...]`; `... controle` measures them -> media/sons/spectres_lieux.webp
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sons_objets as O
from sons_objets import corps, frotte, bulles, BOIS, PLANCHE, FER
from sons_teryel import son, S, ecrire, courbe, coller, boucler, grains, norme, sat, bruit, inspire, expire, hall, SR, R, slow, bp
from scipy.signal import fftconvolve

S.clear()


def salle(x, d, wet, seed):
    """A room or a hill that answers, in one channel: the engine places the sound."""
    y = hall(x, d, wet, seed, st=False); return y if y.ndim == 1 else y[:, 0]


def rafales(n, seed, par=9.0):
    """Gusts: 0..1, one every par seconds or so, quick to come, slow to die."""
    r = R(seed); y = np.zeros(n); t = np.arange(n) / SR; k = r.uniform(0, 3)
    while k < n / SR:
        m, d = r.uniform(.8, 2.2), r.uniform(2.0, 4.5); g = r.uniform(.45, 1); y = np.maximum(y, g * np.where(t < k, np.exp(-((t - k) / m) ** 2), np.exp(-((t - k) / d) ** 2))); k += par * r.uniform(.6, 1.4)
    return y


def tintement(seed, f0=3150., force=1.0, d=1.1):
    """Two thin silver rings that touch: a cluster of close notes, beating."""
    r = R(seed); n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, a, q in zip((1, 1.594, 2.281, 2.756, 3.62, 4.41), (1, .8, .55, .42, .25, .16), (.42, .33, .24, .17, .11, .08)):
        for s in (1, 1 + r.uniform(.0015, .006)):
            y += a * r.uniform(.5, 1) * np.exp(-t / (q * r.uniform(.7, 1.2))) * np.sin(2 * np.pi * f0 * f * s * t + r.uniform(0, 6))
    k = int(.0012 * SR); y[:k] += r.standard_normal(k) * np.hanning(k) * 2.2; return y * force


# ---------------------------------------------------------------- the forest
@son("foret", 1, .62)
def vent_chenes_boucle(_):
    """Wind in tall oaks that kept their dry leaves: a low push, then the crackle of the leaves that arrives after it."""
    n = int(33 * SR); g = rafales(n, 11, 7.5); h = np.roll(g, int(.35 * SR)); y = np.zeros((n, 2))
    for c in range(2):
        y[:, c] = bruit(n, 12 + c, 60, 420) * (.10 + .9 * g ** 1.5) * .9 + bruit(n, 14 + c, 700, 3600, 1) * (.04 + .75 * h ** 1.8) * (.6 + .4 * slow(n, 9, 16 + c)) * .55 + grains(n, 40 + 1500 * h ** 2.4, 18 + c, (.0006, .003), (1500, 7500)) * .16
    return boucler(y, 3.0)


@son("foret", 3, .70)
def branche_craque(i):
    """A trunk that works in the cold, somewhere in the dark."""
    r = R(31 + i); L = [(.05, 1, norme(corps([88, 171, 290, 455, 830, 1500], [.09, .07, .05, .03, .015, .006], [1, .9, .8, .5, .3, .2], 32 + i)))]; t = .05
    for k in range((3, 5, 2)[i]):
        t += r.uniform(.05, .30); L.append((t, r.uniform(.25, .7), norme(BOIS(40 + k + i * 9, r.uniform(.8, 1.4)))))
    x = coller(1.6, *L); x += .25 * norme(frotte(1.6, courbe(int(1.6 * SR), (0, 24), (.5, 70), (1, 14)), courbe(int(1.6 * SR), (0, 0), (.2, 1), (.7, .4), (1, 0)), BOIS(50 + i, 1.1), 51 + i)); return salle(bp(x, 60, 5200), 2.6, .35, 60 + i)[:int(3.4 * SR)]


@son("foret", 1, .66)
def bracelets_vent_boucle(_):
    """The bracelets hung under the cliff. The gusts leave them silent for whole seconds: this is when one must listen."""
    d = 34.0; n = int(d * SR); g = rafales(n, 71, 8.5); y = np.zeros((n + 2 * SR, 2)); r = R(72); t = 0.0
    while t < d - .1:
        f = g[int(t * SR)]; t += r.exponential(1 / (.05 + 9.0 * f ** 2.2))
        if t < d - .1:
            k = int(t * SR); q = tintement(r.integers(1 << 30), r.choice((2350, 2790, 3150, 3580, 4120)) * r.uniform(.98, 1.02), r.lognormal(-1.0, .55) * (.25 + .9 * f)); p = r.uniform(.15, .85); y[k:k + len(q), 0] += q * np.sqrt(1 - p); y[k:k + len(q), 1] += q * np.sqrt(p)
    y = y[:n]; e = fftconvolve(y, (np.exp(-np.arange(int(1.3 * SR)) / SR / .30) * R(73).standard_normal(int(1.3 * SR)))[:, None] * .012, axes=0)[:n]; return boucler(y + e, 2.0)


@son("foret", 3, .72)
def bracelets_elle(i):
    """Teryel's own, behind the third door: she turns her wrist while she speaks. Always several at once, always heavier than those of the wind."""
    r = R(81 + i); L = []; t = .04
    for k in range((5, 8, 4)[i]):
        L.append((t, r.uniform(.5, 1), tintement(82 + k + 20 * i, r.choice((1480, 1720, 1960, 2240)), 1, 1.4))); t += r.uniform(.03, .16)
    y = coller(2.2, *L); return y + .35 * norme(bp(y, 300, 1800))


@son("foret", 1, .64)
def ruisseau_boucle(_):
    """Stream between sandstone blocks, under the footbridge."""
    n = int(16 * SR); y = np.stack([bulles(n, 330 * (.6 + .8 * slow(n, 2.2, 91 + c)), 93 + c, (.0010, .0085), .6) + .7 * bulles(n, 700, 95 + c, (.0007, .0024), .6) + .07 * bruit(n, 97 + c, 350, 5200, 1) * (.6 + .8 * slow(n, 3, 99 + c)) for c in range(2)], 1); return boucler(y, 2.0)


@son("foret", 1, .76)
def barriere(_):
    """The gate of the forest service: hinge without grease, then the arm that knocks its post."""
    d = 3.6; n = int(d * SR); a = frotte(d, courbe(n, (0, 18), (.35, 120), (.6, 210), (.85, 60), (1, 8)), courbe(n, (0, 0), (.1, .8), (.6, 1), (.86, .3), (.9, 0), (1, 0)), FER(101, .55), 102, .35); return coller(d + .6, (0, .8, norme(a)), (3.15, 1, norme(BOIS(103, .85))), (3.17, .5, norme(FER(104, .7))), (3.42, .3, norme(BOIS(105, .95))))


@son("foret", 1, .84)
def planche_eau(_):
    """The plank of the footbridge: the nail gives, the wood turns, the water takes it."""
    n = int(1.5 * SR); e = courbe(n, (0, 0), (.02, 1), (.2, .35), (1, 0)); eau = norme(bruit(n, 111, 160, 4200, 1) * courbe(n, (0, 0), (.015, 1), (.25, .22), (1, 0))) + .8 * norme(bulles(n, 900 * e + 1, 112, (.0015, .012), .5)); k = int(.16 * SR); eau[:k] += norme(bp(R(113).standard_normal(k), 45, 220)) * np.hanning(k) * 1.1
    return coller(3.2, (0, .9, norme(frotte(.5, courbe(int(.5 * SR), (0, 60), (1, 260)), courbe(int(.5 * SR), (0, .2), (.9, 1), (1, 0)), PLANCHE(114, .9), 115))), (.46, 1, norme(PLANCHE(116, .8))), (.62, .35, norme(PLANCHE(117, 1.2))), (1.22, 1, eau))


@son("foret", 2, .80)
def porte_pierre(i):
    """One of the three doors: wood against living rock, sand under the leaf; the hollow behind it answers, or does not."""
    d = (3.4, 2.8)[i]; n = int(d * SR); a = frotte(d, courbe(n, (0, 9), (.3, 46), (.7, 88), (1, 12)), courbe(n, (0, 0), (.1, 1), (.8, .8), (1, 0)), BOIS(121 + i, .8), 122 + i, .4); s = grains(n, 900 * courbe(n, (0, 0), (.15, 1), (.8, .8), (1, 0)) + 1, 124 + i, (.0005, .003), (500, 3600)); x = norme(a) + .28 * norme(s); return salle(x, (2.2, .5)[i], .5, 126 + i)[:int((d + 1.6) * SR)]


@son("foret", 5, .62)
def pas_feuilles(i):
    """A step in a hand's depth of oak leaves."""
    d = (.55, .60, .50, .58, .52)[i]; n = int(d * SR); r = R(131 + i); p, q = r.uniform(.10, .16), r.uniform(.42, .55); e = np.exp(-((np.arange(n) / n - p) / .07) ** 2) + .55 * np.exp(-((np.arange(n) / n - q) / .10) ** 2); y = norme(grains(n, 5200 * e + 1, 132 + i, (.0004, .0026), (900, 7800))) + .30 * norme(bruit(n, 133 + i, 900, 6500, 1) * e); k = int(.09 * SR); a = int((p - .05) * n); y[a:a + k] += .45 * norme(bp(R(134 + i).standard_normal(k), 50, 190)) * np.hanning(k); return y


# ---------------------------------------------------------------- the school
def cloche(f, seed, d=4.5, fele=0.0):
    """Bronze bell, partials of a real one. f: strike note. fele: hairline crack, the note breaks and dies sooner."""
    r = R(seed); n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, a, q in ((.5, .50, 1.7), (1, .9, 1.15), (1.19, .85, .95), (1.5, .35, .7), (2.0, 1.0, .62), (2.66, .5, .36), (3.01, .42, .28), (4.17, .32, .17), (5.43, .22, .11), (6.79, .15, .07)):
        q *= 1 - .55 * fele; b = r.uniform(.0008, .0028); y += a * np.exp(-t / q) * (np.sin(2 * np.pi * f * k * t) + .7 * np.sin(2 * np.pi * f * k * (1 + b) * t + r.uniform(0, 3)))
    if fele:
        y += fele * .5 * norme(bp(y * (1 + .8 * np.sign(np.sin(2 * np.pi * f * .5 * t))), 900, 6000)) * np.exp(-t / .25)
    k = int(.004 * SR); y[:k] += r.standard_normal(k) * np.hanning(k) * 2.5; return norme(y)


@son("ecole", 1, .86)
def cloche_cour(_):
    """The yard bell, that nobody rings: seven strokes, the rope creaks, the last one alone."""
    r = R(201); L = []; t = .15
    for k in range(7):
        L.append((t, (.75 if k % 2 else 1) * (1 if k < 6 else .55), cloche(742, 210 + k, 4.6, .35))); t += r.uniform(.40, .47) if k < 5 else 1.7
    x = coller(t + 4.2, *L); n = len(x); return salle(x + .05 * norme(frotte(n / SR, 7 + 26 * slow(n, 4, 220), courbe(n, (0, 1), (.4, 1), (.7, .2), (1, 0)), FER(221, .6), 222)), 1.6, .30, 223)[:n]


@son("ecole", 2, .72)
def cloche_maitre(i):
    """The brass bell of the desk: taken in the hand, or knocked over."""
    r = R(230 + i); L = []; t = .02
    for k in range((9, 4)[i]):
        L.append((t, r.uniform(.4, 1) * (1 - .06 * k), cloche(2210, 231 + k + i * 20, 1.5))); t += r.uniform(.07, .12) if i == 0 else r.uniform(.05, .28)
    return coller(t + 1.6, *L)


@son("ecole", 3, .60)
def craie(i):
    """Chalk on the board: dry strokes, a dot, once the squeal."""
    d = (2.4, 1.8, 2.8)[i]; n = int(d * SR); r = R(241 + i); e = np.zeros(n); t = .05
    while t < d - .3:
        l = r.uniform(.07, .32); a, b = int(t * SR), int((t + l) * SR); e[a:b] = np.hanning(b - a) ** .45 * r.uniform(.5, 1); t += l + r.uniform(.03, .16)
    y = bruit(n, 242 + i, 1400, 7200, 1) * e * (.55 + .45 * slow(n, 160, 243 + i)) + .5 * fftconvolve(bruit(n, 244 + i, 200, 1600) * e, PLANCHE(245, .7))[:n] * .02; q = np.maximum(np.diff(e, prepend=0), 0); c = fftconvolve((q > .004) * R(246 + i).random(n) * .10, PLANCHE(247, .8))[:n]; y = norme(y) + .5 * norme(c)
    if i == 2:
        k = int(.34 * SR); f = courbe(k, (0, 2850), (.4, 3120), (1, 2980)); z = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(k) * (.7 + .3 * slow(k, 90, 248)); y[int(1.3 * SR):int(1.3 * SR) + k] += .55 * z + .2 * np.sign(z) * np.abs(z) ** 2
    return y


@son("ecole", 2, .78)
def ardoise_posee(i):
    """A slate set down on the wooden ledge: the word goes back into the sentence."""
    a = corps([610, 1040, 1730, 2650, 3900], [.030, .024, .016, .010, .006], [.9, 1, .8, .5, .3], 251 + i); return coller(.9, (.02, 1, norme(a)), (.03, .6, norme(PLANCHE(252 + i, .8))), ((.085, .11)[i], .45, norme(a)), ((.14, .19)[i], .2, norme(PLANCHE(253 + i, 1.1))), (.24, .12, norme(bruit(int(.3 * SR), 254 + i, 1200, 5000) * np.hanning(int(.3 * SR)))))


@son("ecole", 2, .80)
def abattant(i):
    """Lid of a desk: it lifts with a dry hinge, or falls back."""
    if i == 0:
        d = 1.1; n = int(d * SR); return coller(1.5, (0, .8, norme(frotte(d, courbe(n, (0, 30), (.5, 150), (1, 60)), courbe(n, (0, 0), (.15, 1), (.8, .7), (1, 0)), FER(261, 1.15), 262, .3))), (.02, .5, norme(PLANCHE(263, .9))), (1.08, .35, norme(PLANCHE(264, .8))))
    return coller(1.0, (.02, 1, norme(PLANCHE(265, .75))), (.022, .8, norme(BOIS(266, 1.1))), (.10, .3, norme(PLANCHE(267, .8))), (.15, .12, norme(PLANCHE(268, .85))))


@son("ecole", 1, .52)
def drisse_boucle(_):
    """The rope of the flag pole that nobody lowered: it slaps the iron when the wind remembers."""
    d = 27.0; n = int(d * SR); g = rafales(n, 271, 6.5); r = R(272); L = []; t = .3
    while t < d - 2.6:
        f = g[int(t * SR)]; L.append((t, (.15 + .85 * f) * r.uniform(.5, 1), norme(corps(np.array([212, 498, 905, 1490, 2230]) * r.uniform(.995, 1.005), [.32, .24, .15, .09, .05], [.6, 1, .8, .45, .3], int(t * 1000))))); t += r.exponential(1 / (.25 + 3.2 * f)) + .12
    return boucler(coller(d, *L) + .12 * bruit(n, 273, 90, 700) * (.15 + g), 2.0)


@son("ecole", 1, .60)
def berrak_dort_boucle(_):
    """Bou Berrak asleep on the last desk: a chest the size of a barrel, wood that bends under it. When it stops, stop too."""
    d = 25.0; y = np.zeros(int(d * SR)); t = .3; k = 0
    while t < d - 5.6:
        a, b = 2.1 + .3 * (k % 2), 2.7; y += coller(d, (t, .55, norme(bp(inspire(int(a * SR), 281 + k, 1, .1, .52), 60, 2600))), (t + a + .25, 1, norme(bp(expire(int(b * SR), 291 + k, 1, .75, .50), 40, 2200))), (t + a * .8, .20, norme(frotte(.7, courbe(int(.7 * SR), (0, 18), (.5, 34), (1, 12)), courbe(int(.7 * SR), (0, 0), (.4, 1), (1, 0)), BOIS(301 + k, .7), 302 + k)))); t += a + b + 1.0; k += 1
    return boucler(y, 1.0)


@son("ecole", 3, .84)
def berrak_bouge(i):
    """He changes desks while nobody looks: a weight lifted off wood, a second of nothing, the same weight on nearer wood."""
    L = [(.0, .5, norme(frotte(.5, courbe(int(.5 * SR), (0, 40), (1, 14)), courbe(int(.5 * SR), (0, 1), (1, 0)), BOIS(311 + i, .75), 312 + i))), (.05, .35, norme(bruit(int(.5 * SR), 313 + i, 200, 2600, 1) * np.hanning(int(.5 * SR)))), (1.0 + .15 * i, 1, norme(corps([52, 96, 171, 262, 410, 720], [.14, .10, .07, .05, .03, .012], [1, .95, .8, .6, .35, .2], 314 + i)))]; t = 1.0 + .15 * i
    L += [(t + .03, .5, norme(BOIS(315 + i, .7))), (t + .07, .5, norme(frotte(.8, courbe(int(.8 * SR), (0, 60), (.3, 26), (1, 6)), courbe(int(.8 * SR), (0, 1), (.4, .5), (1, 0)), BOIS(316 + i, .72), 317 + i))), (t + .10, .25, norme(PLANCHE(318 + i, .9)))]; return coller(t + 1.4, *L)


@son("ecole", 1, .88)
def berrak_poids(_):
    """He has seen you breathe: the air goes out of the room, and out of you."""
    d = 5.2; n = int(d * SR); e = courbe(n, (0, 0), (.25, .5), (.62, 1), (.66, .9), (.85, .3), (1, 0)); t = np.arange(n) / SR; g = np.sin(2 * np.pi * np.cumsum(courbe(n, (0, 44), (.6, 31), (1, 26))) / SR) * e; b = bruit(n, 321, 30, 120) * e ** 1.5; s = coller(d, (.4, .9, norme(bp(expire(int(3.4 * SR), 322, 1, 1.0, .46), 40, 1700))), (3.0, .5, norme(inspire(int(.7 * SR), 323, 1, .9)))); w = coller(d, *[(1.0 + k * .37 + .05 * (k % 2), .25 + .11 * k, norme(BOIS(330 + k, .62))) for k in range(6)])
    return sat(norme(g) * .8 + norme(b) * .5 + s * .8 + w * .6, 1.6)


@son("ecole", 3, .74)
def verre_pas(i):
    """A shoe on broken panes."""
    d = (.6, .7, .55)[i]; n = int(d * SR); r = R(341 + i); e = np.exp(-((np.arange(n) / n - .16) / .06) ** 2) + .5 * np.exp(-((np.arange(n) / n - .45) / .09) ** 2); y = norme(grains(n, 900 * e + 1, 342 + i, (.0015, .010), (2400, 9800))) + .5 * norme(grains(n, 3200 * e + 1, 343 + i, (.0004, .0015), (3000, 12000))); [y.__iadd__(coller(d, (r.uniform(.05, .2), .8, norme(corps(np.array([2300, 3900, 5600, 7800]) * r.uniform(.8, 1.3), [.05, .035, .02, .012], [1, .8, .6, .4], 344 + i + k))))) for k in range(2)]; return y


@son("ecole", 1, .80)
def portail_ecole(_):
    """Sheet-iron gate dragged over gravel, its chain."""
    d = 4.0; n = int(d * SR); a = frotte(d, courbe(n, (0, 14), (.3, 74), (.6, 165), (.9, 40), (1, 10)), courbe(n, (0, 0), (.1, 1), (.75, .85), (1, 0)), FER(351, .5), 352, .4); s = grains(n, 1300 * courbe(n, (0, 0), (.1, 1), (.8, .9), (1, 0)) + 1, 353, (.0005, .004), (400, 4200)); r = R(354); ch = [(r.uniform(.1, 3.7), r.uniform(.1, .35), norme(FER(360 + k, r.uniform(1.0, 1.7)))) for k in range(16)]; tole = fftconvolve(a, corps([74, 131, 188, 305, 466], [.5, .42, .3, .2, .12], [1, .9, .7, .5, .3], 355))[:n]
    return coller(d + .8, (0, .8, norme(a)), (0, .45, norme(tole)), (0, .28, norme(s)), *ch)


def controle():
    """Same measures as the other sound file, on another sheet."""
    O.controle()


if __name__ == "__main__":
    if "controle" in sys.argv:
        import io, shutil
        a = os.path.join(O.ROOT, "media/sons/spectres_objets.webp"); g = open(a, "rb").read() if os.path.exists(a) else None; O.controle(); shutil.move(a, a.replace("objets", "lieux"))
        if g:
            open(a, "wb").write(g)
    else:
        noms = [k for k in S if not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])]
        with ProcessPoolExecutor(int(os.environ.get("FILS", "3"))) as ex:
            for k, d, c in ex.map(ecrire, noms):
                print("%-22s %.1f s" % (k, d), flush=True)
