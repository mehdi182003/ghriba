"""Sounds of the things the player sets moving: the oil mill, the yard pump, taps, the kettle, the boards torn off, the spring. Same rules as sons_teryel.py: all computed, nothing recorded. -> game/assets/audio/moulin/, maison/, source/

Three things make almost all of them. Friction: a surface sticks, loads like a spring and lets go; each slip strikes the wood or the iron. Water: every bubble rings at the note its size gives it (Minnaert). Stone: many small breaks under a heavy roll.
`python pipeline/sons_objets.py [name ...]`; `... controle` measures them -> media/sons/spectres_objets.webp
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sons_teryel as T
from sons_teryel import son, S, ecrire, courbe, coller, boucler, grains, norme, sat, bruit, SR, R, slow, bp, OUT, ROOT
from scipy.signal import fftconvolve

S.clear()


# ---------------------------------------------------------------- tools
def corps(F, D, G, seed=0, dur=None):
    """Answer of a piece of wood, iron or stone to one blow: notes F (Hz), how long they ring D (s), strength G."""
    r = R(seed); dur = dur or max(D) * 6; t = np.arange(int(dur * SR)) / SR; return sum(g * np.exp(-t / d) * np.sin(2 * np.pi * f * t + r.uniform(0, .6)) for f, d, g in zip(F, D, G))


def frotte(d, cadence, force, rep, seed, inegal=.25, mord=.0003):
    """Stick and slip. cadence: slips per second (curve), force (curve); rep: answer of the body. Slow it ticks, fast it sings."""
    n = int(d * SR); r = R(seed); c, f = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (cadence, force)); y = np.zeros(n); t = 0.0; charge = 1.0
    while t < n - 2:
        i = int(t); p = max(1 + inegal * r.normal(), .15) * (1 + .9 * (r.random() < inegal * .12)); y[i] += f[i] * charge * p ** .8 * r.lognormal(0, inegal); charge = .6 + .4 * p; t += SR / max(c[i], .5) * p
    m = max(int(mord * SR), 3); y = np.convolve(y, np.hanning(m + 2)[1:-1], "same"); return fftconvolve(y, rep)[:n]


def bulles(n, densite, seed, ray=(.0008, .004), monte=.6, env=None, mur=None):
    """Bubbles: radius in metres, note 3.26 / radius, higher as each one nears the surface. densite: per second, number or curve."""
    r = R(seed); y = np.zeros(n + SR); dn = np.broadcast_to(np.asarray(densite, float), (n,)); k = r.poisson(dn.mean() * n / SR); P = np.sort(r.choice(n, k, p=dn / dn.sum())); a = np.exp(r.uniform(np.log(ray[0]), np.log(ray[1]), k))
    for i, q in zip(P, a):
        f0 = 3.26 / q; dd = .13 / f0 ** .5 * .55 + 3.0 / f0; l = min(int(dd * 5 * SR), SR); t = np.arange(l) / SR; f = f0 * (1 + monte * r.uniform(0, 1) * t / dd * .4); y[i:i + l] += (q / ray[1]) ** 1.3 * r.lognormal(-.5, .6) * np.exp(-t / dd) * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t / .0008, 1)
    y = y[:n] * (1 if env is None else env); return y if mur is None else y + fftconvolve(y, mur)[:n]


BOIS = lambda s, k=1.0: corps([96 * k, 183 * k, 311 * k, 474 * k, 742 * k, 1180 * k, 1910 * k], [.050, .042, .030, .020, .012, .007, .004], [1, .9, .75, .6, .42, .30, .18], s)
PLANCHE = lambda s, k=1.0: corps([212 * k, 388 * k, 655 * k, 1015 * k, 1560 * k, 2480 * k, 3900 * k], [.040, .034, .024, .016, .010, .006, .003], [.8, 1, .8, .6, .5, .34, .2], s)
FER = lambda s, k=1.0: corps([420 * k, 988 * k, 1610 * k, 2470 * k, 3560 * k, 5230 * k, 7100 * k], [.16, .13, .10, .07, .05, .03, .02], [.5, .9, 1, .7, .55, .35, .2], s)
EMAIL = lambda s, k=1.0: corps([310 * k, 690 * k, 1240 * k, 2050 * k, 3300 * k, 4700 * k], [.09, .08, .06, .04, .025, .015], [.7, 1, .8, .5, .35, .2], s)


# ---------------------------------------------------------------- the mill
TOUR = 9.0                                                                       # one turn of the stone, in seconds, pushed by one person


def meule_(d, vit, seed, noyaux=1.0):
    """A ton of granite rolling on a stone bed covered with olive pits. vit: 0..1 curve."""
    n = int(d * SR); v = np.broadcast_to(np.asarray(vit, float), (n,)); ph = np.cumsum(v) / SR / TOUR; b = lambda k, s: .5 + .5 * np.interp((ph * k) % 1, np.linspace(0, 1, 65), (lambda q: np.r_[q, q[:1]])(np.convolve(np.tile(R(s).standard_normal(64), 3), np.hanning(7) / 3, "same")[64:128])); bosse = np.clip(b(1, seed), 0, 2) ** 1.5; roule = np.clip(b(5, seed + 1), 0, 2)
    g = bruit(n, seed + 2, 24, 95) * (.5 + .9 * bosse) + .55 * bruit(n, seed + 3, 90, 260) * roule * (.4 + .6 * slow(n, 18, seed + 4)); g = norme(g) * v ** .7
    pierre = fftconvolve(R(seed + 5).standard_normal(n) * (R(seed + 6).random(n) < 60 / SR) * roule * v, corps([148, 266, 421, 655, 1020], [.045, .035, .022, .013, .007], [1, .8, .6, .4, .25], seed))[:n]
    e = v * (.35 + .9 * bosse * roule); c = grains(n, 520 * e * noyaux + 1, seed + 7, (.0004, .0022), (700, 4200)) + 1.7 * grains(n, 70 * e * noyaux + .1, seed + 8, (.002, .007), (240, 1100)); gros = np.zeros(n); r = R(seed + 9)
    for i in r.choice(n, max(int(1.6 * d * noyaux), 0), p=e / e.sum()):               # a whole pit gives way
        q = grains(int(.05 * SR), courbe(int(.05 * SR), (0, 2600), (1, 100)), int(i) + 1, (.0006, .004), (420, 3000)) * r.uniform(.5, 1.6); m = min(len(q), n - i); gros[i:i + m] += q[:m]
    racle = bruit(n, seed + 10, 500, 2600) * e * (.3 + .7 * slow(n, 30, seed + 11)) * .05; return g * .55 + norme(pierre) * .16 + c * .10 + gros * .13 + racle


def axe_(d, vit, seed):
    """The oak axle in its iron collar, dry for years: it complains once or twice a turn."""
    n = int(d * SR); v = np.broadcast_to(np.asarray(vit, float), (n,)); ph = np.cumsum(v) / SR / TOUR * 2 * np.pi; k = np.clip(np.sin(ph + .4) * .7 + .5 * np.sin(2 * ph + 1.7), 0, 1.2); a = frotte(d, 9 + 62 * k * v + 10 * slow(n, 3, seed), k ** 1.3 * v, BOIS(seed, .92), seed + 1, .30); b = frotte(d, 190 + 240 * k * v, np.clip(k - .72, 0, 1) * v * slow(n, 5, seed + 2), PLANCHE(seed + 3, 1.2), seed + 4, .07, .0004); return norme(a) + .35 * norme(b)


@son("moulin", 1, .82)
def meule_boucle(_):
    """One whole turn and the melt."""
    d = TOUR + 1.5; return boucler(meule_(d, 1.0, 11), 1.5)


@son("moulin", 1, .80)
def axe_moulin_boucle(_):
    return boucler(axe_(TOUR + 1.0, 1.0, 21), 1.0)


@son("moulin", 1, .84)
def meule_demarre(_):
    """The push that does nothing, the crack of dried paste, then the ton that agrees to turn. Runs into meule_boucle."""
    d = 6.0; n = int(d * SR); v = courbe(n, (0, 0), (.26, 0), (.30, .16), (.38, .05), (.60, .55), (1, 1)); a = meule_(d, np.maximum(v, 1e-3), 31, 1.3); t = np.arange(n) / SR; eff = frotte(d, courbe(n, (0, 6), (.24, 34), (.30, 60), (.40, 12), (1, 40)), courbe(n, (0, 0), (.05, .5), (.25, 1), (.32, .4), (.6, .3), (1, .05)), BOIS(33), 34, .35); y = norme(a) + .55 * norme(eff); c = norme(grains(int(.35 * SR), courbe(int(.35 * SR), (0, 1800), (1, 20)), 36, (.0008, .006), (180, 2200))); i = int(1.62 * SR); y[i:i + len(c)] += c * .9; return y


@son("moulin", 1, .82)
def meule_arrete(_):
    d = 4.2; n = int(d * SR); v = courbe(n, (0, 1), (.62, .18), (.74, .03), (.80, 0), (1, 0)); y = norme(meule_(d, np.maximum(v, 1e-4), 41)) + .4 * norme(axe_(d, np.maximum(v, 1e-4), 43)) * v; k = norme(corps([41, 66, 121, 214], [.20, .15, .07, .04], [1, .8, .4, .2], 44)); i = int(.80 * n); y[i:i + len(k)] += k[:len(y) - i] * .55; return y


@son("moulin", 3, .82)
def pressoir_vis(i):
    """Olive-wood screw, a quarter turn under load; the mats drink and drip."""
    d = (2.6, 3.4, 2.0)[i]; n = int(d * SR); f = courbe(n, (0, 0), (.10, .8), (.55, 1), (.80, .7), (1, 0)); a = frotte(d, courbe(n, (0, 14), (.3, (46, 30, 64)[i]), (.7, (88, 64, 120)[i]), (1, 18)) * (1 + .3 * slow(n, 4, 50 + i)), f, BOIS(52 + i, 1.15), 55 + i, .22); b = frotte(d, courbe(n, (0, 240), (.6, 420), (1, 300)), np.clip(f - .72, 0, 1) * slow(n, 6, 58 + i), PLANCHE(59), 60 + i, .06); e = bulles(n, courbe(n, (0, 2), (.4, 30), (1, 60)), 61 + i, (.0012, .0045)); return norme(a) + .4 * norme(b) + .16 * norme(e)


@son("moulin", 1, .70)
def huile_boucle(_):
    """Thick oil running into a jar already half full."""
    n = int(9.5 * SR); jar = corps([172, 338, 540], [.06, .045, .03], [1, .6, .3], 71); y = bulles(n, 75 * (.6 + .8 * slow(n, 2, 72)), 73, (.0022, .0085), .35, mur=jar * .10) + .02 * bruit(n, 74, 300, 1500) * slow(n, 7, 75); return boucler(bp(y, 90, 3800), 1.5)


# ---------------------------------------------------------------- the yard and the house
def coup_pompe(seed, eau=1.0, huile=1.0, d=1.75):
    """Handle down, piston up, valve, water in the iron throat."""
    n = int(d * SR); r = R(seed); h = courbe(n, (0, 0), (.05, 1), (.42, .8), (.50, .1), (.58, .7), (.90, .4), (1, 0)); g = frotte(d, courbe(n, (0, 90), (.25, 210), (.45, 120), (.6, 170), (1, 70)) * (1 + 1.6 * (1 - huile)), h, FER(seed, .62), seed + 1, .16 if huile > .5 else .05, .0005) * (.22 if huile > .5 else 1.0); g = norme(g) * (.20 if huile > .5 else .95); y = g
    for t, a in ((.02, .30), (.47, .55), (.93 * d * .97, .22)):                      # play in the joints, then the leather valve
        q = norme(corps([128, 236, 505, 1130, 2210], [.05, .06, .05, .04, .02], [1, .8, .6, .35, .2], seed + int(t * 99))); i = int(t * (1 if t < 1 else 1) * SR); m = min(len(q), n - i); y[i:i + m] += q[:m] * a * r.uniform(.8, 1.2)
    asp = bruit(n, seed + 5, 180, 1400) * courbe(n, (0, 0), (.10, .9), (.40, 1), (.50, 0), (1, 0)); y += norme(fftconvolve(asp, corps([210, 420, 655], [.03, .02, .015], [1, .7, .4], 5))[:n]) * (.20 if eau else .34)
    if eau:
        e = courbe(n, (0, .05), (.22, .15), (.40, .9), (.62, 1), (.85, .45), (1, .10)) * eau; y += norme(bulles(n, 900 * e + 1, seed + 7, (.0006, .0055), .7, mur=corps([260, 530, 910], [.05, .04, .02], [1, .7, .4], 6) * .05) + .05 * bruit(n, seed + 8, 600, 5200) * e) * .62
    return y


@son("maison", 4, .82)
def pompe(i):
    return coup_pompe(100 + 11 * i, (.6, 1, 1, .85)[i], 1.0)


@son("maison", 2, .82)
def pompe_grippee(i):
    """Seized: the axle screams, nothing comes up."""
    return coup_pompe(160 + 11 * i, 0, 0, 1.5)


@son("maison", 1, .80)
def robinet_tousse(_):
    """The water has been cut for days: the pipe swallows, knocks, spits rust, then nothing."""
    d = 6.5; n = int(d * SR); r = R(201); y = np.zeros(n); t = .12; tuyau = corps([118, 241, 372, 520, 1180], [.09, .08, .06, .04, .02], [1, .9, .7, .5, .25], 202)
    while t < 4.9:
        l = r.uniform(.05, .34); m = int(l * SR); e = courbe(m, (0, 0), (.12, 1), (.6, .6), (1, 0)); q = bruit(m, int(t * 1000), 160, 3600, 1) * e * .7 + bulles(m, 260, int(t * 1000) + 1, (.0012, .007), env=e) * 2.2; i = int(t * SR); y[i:i + m] += q * r.uniform(.35, 1) * (1 - t / 7); t += l + r.exponential(.16) + (.5 if r.random() < .12 else .02)
    y = y + fftconvolve(y, tuyau)[:n] * .05; k = norme(tuyau); [y.__setitem__(slice(int(a * SR), int(a * SR) + len(k)), y[int(a * SR):int(a * SR) + len(k)] + k * g) for a, g in ((.05, .7), (1.32, .5), (2.05, .8), (2.19, .4), (4.7, .6))]; s = bruit(n, 209, 900, 5000) * courbe(n, (0, 0), (.70, .1), (.78, .5), (1, 0)) * .05; return y + s


@son("maison", 1, .62)
def robinet_boucle(_):
    """A thin stream on enamel."""
    n = int(8.0 * SR); y = bulles(n, 420 * (.7 + .6 * slow(n, 3, 211)), 212, (.0006, .0030), .8, mur=EMAIL(213) * .012) + .085 * bruit(n, 214, 1300, 9000, 1) * (.8 + .4 * slow(n, 9, 215)); return boucler(bp(y, 160, 11000), 1.0)


@son("maison", 1, .74)
def gaz_allume(_):
    """Match, the tap, and the ring that catches all at once."""
    d = 2.6; n = int(d * SR); a = grains(int(.42 * SR), courbe(int(.42 * SR), (0, 3000), (.3, 5200), (1, 300)), 221, (.0002, .0009), (2200, 9000)); f = bruit(n, 222, 300, 5200) * courbe(n, (0, 0), (.10, 0), (.16, .7), (.30, .22), (1, .16)); w = norme(bp(R(223).standard_normal(int(.30 * SR)), 60, 420) * courbe(int(.30 * SR), (0, 0), (.08, 1), (1, 0))); g = bruit(n, 224, 700, 3200) * courbe(n, (0, 0), (.44, 0), (.46, .5), (.52, .16), (1, .12)); y = norme(f) * .34 + norme(g) * .30; y[:len(a)] += norme(a) * .5; i = int(1.18 * SR); y[i:i + len(w)] += w * .9; return y


@son("maison", 1, .55)
def gaz_boucle(_):
    n = int(7.0 * SR); return boucler(bruit(n, 231, 260, 2600, 1) * (.88 + .12 * slow(n, 7, 232)) + .5 * bruit(n, 233, 70, 240) * slow(n, 11, 234), 1.0)


def bout_(n, seed, fort):
    """Boiling: big bubbles at the bottom, steam, and the lid that dances. fort: curve 0..1."""
    f = np.broadcast_to(np.asarray(fort, float), (n,)); cuve = EMAIL(seed, .55); y = norme(bulles(n, 170 * f + .1, seed + 1, (.0028, .012), .5, mur=cuve * .10)) * .8 + norme(bulles(n, 900 * f + .1, seed + 2, (.0010, .0035), .6)) * .30; y += bruit(n, seed + 3, 1800, 9000) * .012 * f ** 2 * (.7 + .6 * slow(n, 6, seed + 4)); d = n / SR; c = frotte(d, 6 + 13 * slow(n, 2.2, seed + 5) * f, np.clip(f - .55, 0, 1) * 2 * slow(n, 3, seed + 6), EMAIL(seed + 7, 1.7), seed + 8, .5, .0003); return y * f ** .6 + .26 * norme(c)


@son("maison", 1, .74)
def bouilloire_chauffe(_):
    """Twenty-four seconds from cold to boiling: the enamel ticks, the water sings, the song drops, and it boils. Runs into bouilloire_boucle."""
    d = 24.0; n = int(d * SR); tic = np.zeros(n); r = R(241); q = norme(EMAIL(242, 1.9))
    for t in np.sort(r.beta(1.4, 2.6, 46) * 20):
        i = int(t * SR) + 200; m = min(len(q), n - i); tic[i:i + m] += q[:m] * r.lognormal(-1.2, .7)
    ch = courbe(n, (0, 0), (.18, .10), (.55, .8), (.74, 1), (.86, .45), (1, .15)); lo = _balaye(bruit(n, 243), courbe(n, (0, 1500), (.55, 1050), (.80, 620), (1, 420)), 1.6); chant = lo * ch * (.75 + .5 * slow(n, 12, 244)); return norme(tic) * .22 + norme(chant) * .42 + bout_(n, 245, courbe(n, (0, 0), (.62, 0), (.80, .30), (.93, .95), (1, 1)))


def _balaye(x, f, q):
    """Band-pass whose centre moves."""
    n = len(x); F = np.stack([f, f * 2.1], 1); return T._resonne(x, F, np.stack([f / q, f / q * 1.6], 1), np.broadcast_to(np.array((1., .45)), F.shape).copy(), SR)


@son("maison", 1, .74)
def bouilloire_boucle(_):
    n = int(8.2 * SR); return boucler(bout_(n, 261, 1.0), 1.2)


@son("maison", 4, .86)
def planche_arrachee(i):
    """The axe under the board: the nails hold, scream out of the oak, and the wood splits."""
    d = (1.7, 1.3, 2.1, 1.5)[i]; n = int(d * SR); r = R(280 + i); a = (.52, .40, .60, .46)[i]; f = courbe(n, (0, 0), (.06, .5), (a * .9, 1), (a, .1), (1, 0)); clou = frotte(d, courbe(n, (0, 260), (a * .5, (620, 880, 540, 760)[i]), (a, (1250, 1500, 980, 1380)[i]), (1, 600)) * (1 + .22 * (slow(n, 14, 281 + i) - .5)), f * (.3 + .9 * slow(n, 8, 282 + i)), PLANCHE(283 + i, 1.35), 284 + i, .035, .0002); bois = frotte(d, courbe(n, (0, 20), (a, 120), (1, 12)), f, BOIS(285 + i, 1.3), 286 + i, .4); m = int(.32 * SR); cr = grains(m, courbe(m, (0, 5200), (.25, 1500), (1, 40)), 287 + i, (.0005, .007), (170, 3400)); y = norme(clou) * .55 + norme(bois) * .55; k = int(a * n); l = min(m, n - k); y[k:k + l] += norme(cr)[:l] * 1.15; p = norme(PLANCHE(288 + i, .8)); l = min(len(p), n - k); y[k:k + l] += p[:l] * .7; return sat(y, 1.5)


@son("maison", 2, .82)
def planche_tombe(i):
    """An oak board on tiles: one end, then the other, then it settles."""
    y = np.zeros(int(1.25 * SR)); r = R(300 + i); t, g = .01, 1.0
    for k in range(7):
        q = norme(corps(np.array([88, 176, 335, 610, 1090, 1900]) * r.uniform(.94, 1.07), [.10, .075, .05, .03, .014, .007], [1, .9, .8, .5, .4, .25], 301 + k)); m = min(len(q), len(y) - int(t * SR)); y[int(t * SR):int(t * SR) + m] += q[:m] * g; t += .19 * .66 ** k * r.uniform(.8, 1.2); g *= .56
    return y + grains(len(y), courbe(len(y), (0, 400), (.3, 60), (1, 1)), 309 + i, (.0004, .002), (1200, 6000)) * .10


# ---------------------------------------------------------------- the spring
@son("source", 1, .66)
def filet_eau_boucle(_):
    """One of the three stone spouts, into the basin."""
    n = int(10.5 * SR); return boucler(bulles(n, 520 * (.7 + .6 * slow(n, 2, 321)), 322, (.0008, .0062), .7, mur=corps([190, 410, 730], [.05, .035, .02], [1, .7, .4], 323) * .008) + .085 * bruit(n, 324, 600, 8000, 1) * (.7 + .6 * slow(n, 5, 325)), 1.5)


@son("source", 1, .60)
def bassin_boucle(_):
    """Basin overflowing into the washing place: slow, deep, almost breathing."""
    n = int(13.5 * SR); return boucler(bulles(n, 60 * (.4 + 1.2 * slow(n, .7, 331)), 332, (.0030, .014), .3) + .5 * bulles(n, 160, 333, (.0012, .004), .5), 2.0)


@son("source", 4, .74)
def pas_eau(i):
    """A bare foot in a hand's depth of water."""
    d = (.8, .7, .9, .75)[i]; n = int(d * SR); r = R(341 + i); e = courbe(n, (0, 0), (.04, 1), (.18, .5), (.45, .35), (1, 0)); y = norme(bruit(n, 342 + i, 350, 5200, 1) * courbe(n, (0, 0), (.03, 1), (.16, .16), (1, 0))) * .7 + norme(bulles(n, 1500 * e + 1, 343 + i, (.0009, .0075), .6)) * .8; k = norme(bp(R(344 + i).standard_normal(int(.08 * SR)), 60, 260) * np.hanning(int(.08 * SR))); y[:len(k)] += k * .6; return y


def controle():
    from PIL import Image, ImageDraw
    from scipy.signal import spectrogram
    im = []; mal = 0
    for k, (f, i, dossier, niveau) in S.items():
        import subprocess
        w = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(OUT, dossier, k + ".ogg"), "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True).stdout; x = np.frombuffer(w, np.int16) / 32768; e = np.abs(x).max(); rms = np.sqrt((x ** 2).mean()); fq, t, Z = spectrogram(x, SR, nperseg=1024, noverlap=640); c = (Z.mean(1) * fq).sum() / Z.mean(1).sum(); h = SR // 2; j = 20 * np.log10((np.sqrt((x[:h] ** 2).mean()) + 1e-6) / (np.sqrt((x[-h:] ** 2).mean()) + 1e-6)) if k.endswith("_boucle") else 0; saut = abs(x[0] - x[-1]) if k.endswith("_boucle") else 0; av = [n for n, b in (("sature", e > .995), ("faible", rms < .008), ("raccord", abs(j) > 4 or saut > .08)) if b]; mal += bool(av)
        print("%-22s %-7s %5.1f s  crete %5.1f dB  moyen %5.1f dB  centre %5.0f Hz  raccord %4.1f dB %.3f  %s" % (k, dossier, len(x) / SR, 20 * np.log10(e), 20 * np.log10(rms), c, j, saut, " ".join(av)))
        fl = np.geomspace(40, 16000, 200); D = 10 * np.log10(np.stack([np.interp(fl, fq, Z[:, q]) for q in np.linspace(0, len(t) - 1, 380).astype(int)], 1) + 1e-12); D = np.clip((D - D.max() + 75) / 75, 0, 1)[::-1]; g = Image.fromarray((np.stack([D ** .8, D ** 1.8, D ** 4], 2) * 255).astype(np.uint8)); ImageDraw.Draw(g).text((4, 3), "%s  %.1f s" % (k, len(x) / SR), fill=(255, 255, 255)); im.append(g)
    o = Image.new("RGB", (5 * 384, -(-len(im) // 5) * 204)); [o.paste(g, (i % 5 * 384, i // 5 * 204)) for i, g in enumerate(im)]; o.save(os.path.join(ROOT, "media/sons/spectres_objets.webp"), quality=80); print(len(im), "sons,", mal, "a revoir")


if __name__ == "__main__":
    if "controle" in sys.argv:
        controle()
    else:
        noms = [k for k in S if not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:])]
        with ProcessPoolExecutor(int(os.environ.get("FILS", "3"))) as ex:
            for k, d, c in ex.map(ecrire, noms):
                print("%-22s %.1f s" % (k, d), flush=True)
