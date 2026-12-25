"""Impact, creak and sliding sounds for the physics, computed from scratch: no sample is used. Runs with a normal Python (numpy, scipy).

Writes build/unreal/sons/*.wav (mono, 44.1 kHz, 16 bits) and mesures.json. build_physique.py imports them.
usage: python unreal/scripts/sons_chocs.py [name...] [--planche]      --planche also draws build/unreal/sons/planche.png (spectrograms)
Nobody has listened to them when they are made: the script only measures level, clipping, silence, brightness, ring time and loop joins.
"""
import json, os, sys, zlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, lfilter

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "build/unreal/sons"))
SR = 44100
rng = None                                                  # one generator per sound, seeded by its name: the same file every time


# ------------------------------------------------------------------ tools
def L(s):
    return int(s * SR)


def noise(n):
    return rng.standard_normal(n)


def band(x, lo, hi, order=2):
    if lo:
        x = sosfilt(butter(order, lo, "high", fs=SR, output="sos"), x)
    return sosfilt(butter(order, hi, "low", fs=SR, output="sos"), x) if hi else x


def ring(exc, modes):
    """Object struck by exc. modes: (frequency, ring time to -60 dB in seconds, gain)."""
    y = np.zeros(len(exc))
    for f, t60, g in modes:
        if f < SR * .45:
            r = 10 ** (-3 / (t60 * SR)); w = 2 * np.pi * f / SR
            y += g * lfilter([np.sin(w)], [1, -2 * r * np.cos(w), r * r], exc)
    return y


def pulse(n, ms, at=0, rough=.3):
    """Contact between two bodies: short and sharp when hard, long and round when soft."""
    k = max(4, int(ms * SR / 1000)); p = np.sin(np.pi * np.arange(k) / k) ** 2 * (1 + rough * noise(k)); y = np.zeros(n); e = min(n, at + k); y[at:e] += p[:e - at] / np.sqrt(k); return y


def decay(n, t60, attack=.001):
    t = np.arange(n) / SR; return (1 - np.exp(-t / attack)) * 10 ** (-3 * t / t60)


def grains(n, count, spread, size, lo, hi, late=1.5):
    """Many tiny knocks, crowded at the start: sand, seeds, crumpled paper, gravel."""
    y = np.zeros(n)
    for _ in range(count):
        a = int(spread * SR * rng.random() ** late); k = int(size * SR * rng.uniform(.4, 1.6)); e = min(n, a + k)
        if e - a > 8:
            y[a:e] += noise(e - a) * np.hanning(2 * k)[k:k + e - a] * rng.uniform(.2, 1) ** 2
    return band(y, lo, hi)


def spread(f0, ratios, t0, slope, jitter=.03, tilt=.7):
    """Modes at f0 * ratios, the high ones shorter and weaker."""
    return [(f0 * r * rng.uniform(1 - jitter, 1 + jitter), t0 * r ** -slope * rng.uniform(.8, 1.2), r ** -tilt * rng.uniform(.6, 1.2)) for r in ratios]


def one(y):
    return y / np.abs(y).max()


# ------------------------------------------------------------------ impacts. hard: 0 gentle, 1 strong. A strong knock is brighter, longer and has more body.
def bois(h):
    n = L(.45 + .15 * h); f = rng.uniform(210, 330) * (1 - .3 * h)
    y = one(ring(pulse(n, 1.6 - .9 * h) + .25 * h * pulse(n, .5, L(.004)), spread(f, (1, 1.58, 2.24, 2.92, 3.9, 5.2, 6.8), .20 + .06 * h, .7, tilt=.75 - .25 * h)))
    return y + .35 * h * np.sin(2 * np.pi * 88 * np.arange(n) / SR) * decay(n, .16, .003) + .10 * band(noise(n), 900, 5000) * decay(n, .03)


def bois_creux(h):
    n = L(.6 + .1 * h); f = rng.uniform(150, 215) * (1 - .2 * h)
    return one(ring(pulse(n, 1.9 - .9 * h), [(f * .62, .26, 1.1), (f * 1.33, .20, .7)] + spread(f * 1.9, (1, 1.45, 2.1, 2.8, 3.9, 5.5), .13, .5, tilt=.8 - .25 * h))) + .08 * band(noise(n), 700, 4500) * decay(n, .04)


def metal(h):
    n = L(1.0 + .5 * h); f = rng.uniform(560, 900) * (1 - .25 * h)
    y = one(ring(pulse(n, .55 - .3 * h), spread(f, (1, 1.47, 2.09, 2.76, 3.7, 5.40, 7.1, 8.93), .55 + .45 * h, .45, tilt=.35 - .2 * h)))
    return y + .25 * one(ring(pulse(n, .4, L(rng.uniform(.02, .045))), spread(f * 1.9, (1, 1.9, 3.1), .2, .4))) + .12 * band(noise(n), 2500, 11000) * decay(n, .02)


def tole(h):
    n = L(.75 + .35 * h); fs = 170 * 34 ** rng.random(34)
    y = one(ring(pulse(n, .9 - .5 * h), [(f, rng.uniform(.16, .5) * (f / 170) ** -.18 * (1 + .4 * h), rng.uniform(.3, 1) * (f / 170) ** (-.35 + .15 * h)) for f in fs]))
    return np.tanh(y * (1.2 + 1.6 * h)) + .06 * band(noise(n), 3000, 12000) * decay(n, .09)


def argent(h):
    n = L(.7 + .4 * h); y = np.zeros(n); t = 0
    for i in range(4 + int(4 * h)):
        y += .8 ** i * one(ring(pulse(n, .18, L(t)), spread(rng.uniform(2300, 4300), (1, 1.52, 2.4, 3.3), .30, .5, tilt=.2))); t += rng.uniform(.018, .06)
    return y


def verre(h):
    n = L(.8 + .4 * h); f = rng.uniform(1500, 2300) * (1 - .15 * h)
    return one(ring(pulse(n, .30 - .12 * h), spread(f, (1, 1.71, 2.32, 3.4, 4.25, 5.6), .50 + .25 * h, .6, tilt=.45))) + .25 * one(ring(pulse(n, .8), [(f * .24, .05, 1)]))


def porcelaine(h):
    n = L(.42 + .12 * h); f = rng.uniform(1050, 1750) * (1 - .15 * h)
    return one(ring(pulse(n, .35 - .15 * h), spread(f, (1, 1.62, 2.45, 3.5, 5.1), .20 + .07 * h, .5, tilt=.4))) + .35 * one(ring(pulse(n, 1.0), [(f * .33, .06, 1)]))


def terre_cuite(h):
    n = L(.45 + .12 * h); f = rng.uniform(420, 640) * (1 - .2 * h)
    return one(ring(pulse(n, .9 - .4 * h), spread(f, (1, 1.55, 2.3, 3.1, 4.4), .17 + .05 * h, .6, tilt=.6 - .2 * h) + [(f * .45, .14, .7)])) + .10 * grains(n, 14, .10, .003, 900, 6000)


def pierre(h):
    n = L(.4 + .25 * h); y = one(ring(pulse(n, 1.4 - .6 * h), [(rng.uniform(95, 140), .11, 1.3), (rng.uniform(260, 420), .06, .8), (rng.uniform(900, 1500), .035, .7), (rng.uniform(2300, 3300), .025, .5)]))
    return y + (.16 + .12 * h) * grains(n, 22 + int(20 * h), .16 + .1 * h, .004, 600, 7000)


def terre(h):
    n = L(.4); return one(ring(pulse(n, 4.5, rough=.1), [(rng.uniform(62, 92), .13, 1.2), (rng.uniform(140, 200), .07, .6)])) + .5 * grains(n, 60, .16, .004, 250, 3500)


def tissu(h):
    n = L(.38); return band(noise(n), 60, 520) * decay(n, .20, .010) + .22 * band(noise(n), 900, 5200) * decay(n, .26, .018) * (1 + .5 * np.sin(np.linspace(0, 9, n)))


def papier(h):
    n = L(.42); return grains(n, 90, .30, .0028, 1300, 11000, 1.2) + .35 * band(noise(n), 250, 1600) * decay(n, .07, .003)


def plastique(h):
    n = L(.38 + .08 * h); f = rng.uniform(330, 520) * (1 - .2 * h)
    return one(ring(pulse(n, .9 - .4 * h), spread(f, (1, 1.8, 2.7, 4.1, 5.9), .085 + .03 * h, .35, tilt=.35))) + .10 * band(noise(n), 1500, 7000) * decay(n, .035)


def cuir(h):
    n = L(.32); return one(ring(pulse(n, 3.0), [(rng.uniform(110, 160), .09, 1), (rng.uniform(300, 420), .05, .5)])) + .55 * band(noise(n), 350, 2600) * decay(n, .075, .002)


def os_(h):
    n = L(.32); f = rng.uniform(780, 1250); e = pulse(n, .45) + .5 * pulse(n, .4, L(rng.uniform(.018, .04)))
    return one(ring(e, spread(f, (1, 1.7, 2.65, 3.9), .055, .3, tilt=.4))) + .3 * one(ring(e, [(f * .35, .05, 1)]))


def vegetal(h):
    n = L(.5); return grains(n, 130, .36, .004, 1600, 9000, 1.1) + .30 * band(noise(n), 120, 700) * decay(n, .12, .006)


def grain(h):
    n = L(.6); return one(grains(n, 420, .45, .0016, 1100, 9500, 2.0)) + .55 * one(ring(pulse(n, 5), [(rng.uniform(90, 130), .12, 1)]))


def eau(h):
    n = L(.7); t = np.arange(n) / SR; y = .35 * band(noise(n), 500, 6500) * decay(n, .30, .006)
    for _ in range(9):
        a = L(rng.uniform(.0, .28)); k = n - a; f = rng.uniform(420, 1300); y[a:] += rng.uniform(.2, 1) * np.sin(2 * np.pi * f * (t[:k] + .9 * t[:k] ** 2)) * decay(k, rng.uniform(.05, .13), .002)
    return y


SHARP = dict(bois=bois, bois_creux=bois_creux, metal=metal, tole=tole, argent=argent, verre=verre, porcelaine=porcelaine, terre_cuite=terre_cuite, pierre=pierre, plastique=plastique)     # gentle and strong versions
SOFT = dict(terre=terre, tissu=tissu, papier=papier, cuir=cuir, os=os_, vegetal=vegetal, grain=grain, eau=eau)                                                             # the volume is enough
FAMILIES = list(SHARP) + list(SOFT)


# ------------------------------------------------------------------ loops, computed on a circle so that the end meets the beginning
def cband(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * (1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))


def cring(exc, modes):
    n = len(exc); i = np.zeros(n); i[0] = 1; return one(np.fft.irfft(np.fft.rfft(exc) * np.fft.rfft(ring(i, modes)), n))


def slow(n, cycles, lo, hi):
    """Random curve that comes back to its start, at most this many turns per loop."""
    s = sum(rng.standard_normal() / np.sqrt(k) * np.sin(2 * np.pi * k * np.arange(n) / n + rng.uniform(0, 7)) for k in range(1, cycles + 1)); s = (s - s.min()) / (s.max() - s.min()); return lo + (hi - lo) * s


def stick_slip(n, lo, hi, cycles, modes, rough=.25):
    """A hinge that sticks and lets go: a train of tiny knocks whose rate wanders, through the body of the door."""
    r = slow(n, cycles, lo, hi); ph = np.cumsum(r) / SR; ph *= round(ph[-1]) / ph[-1]; hit = np.flatnonzero(np.diff(np.floor(ph)) > 0); e = np.zeros(n); j = int(rough * SR / hi / 2)
    e[(hit + rng.integers(-j, j + 1, len(hit))) % n] = rng.uniform(.4, 1, len(hit)); return cring(e, modes)


def grince_bois():
    n = L(4.2); return one(stick_slip(n, 34, 118, 5, spread(310, (1, 1.62, 2.4, 3.3, 4.7, 6.4), .05, .5, tilt=.3)) * slow(n, 7, .15, 1) ** 1.5) + .03 * cband(noise(n), 200, 2500)


def grince_metal():
    n = L(4.0); return one(stick_slip(n, 150, 390, 4, spread(1050, (1, 1.37, 1.9, 2.75, 3.6), .10, .4, tilt=.25), .12) * slow(n, 6, .1, 1) ** 1.6) + .03 * cband(noise(n), 500, 5000)


def ticks(n, per_second, low):
    return (rng.random(n) < per_second / SR) * rng.uniform(low, 1, n)


def rub(n, lo, hi, cycles, low, level):
    y = cband(noise(n), lo, hi) * slow(n, cycles, low, 1); return y / y.std() * level


def glisse_bois():
    n = L(3.2); return rub(n, 160, 1500, 14, .45, .16) + .5 * cring(ticks(n, 16, .3), spread(240, (1, 1.7, 2.6, 3.9), .07, .5)) + rub(n, 40, 130, 9, .4, .10)


def glisse_metal():
    n = L(3.0); return rub(n, 700, 5200, 16, .4, .12) + .45 * cring(ticks(n, 24, .2), spread(1300, (1, 1.5, 2.3, 3.7), .16, .4))


def glisse_pierre():
    n = L(3.6); return rub(n, 38, 330, 12, .5, .22) + .55 * cring(ticks(n, 90, .1) ** 2, [(410, .03, 1), (1150, .02, .8), (2700, .012, .6)]) + rub(n, 1000, 6000, 12, .4, .02)


def glisse_tissu():
    n = L(2.8); return rub(n, 700, 6500, 10, .35, .16) + .20 * cring(ticks(n, 11, .3), spread(2100, (1, 1.6, 2.5), .06, .4))


# ------------------------------------------------------------------ latches, small knobs, the hand
def loquet():
    n = L(.42); return one(ring(.6 * pulse(n, .3) + pulse(n, .45, L(rng.uniform(.045, .075))), spread(1250, (1, 1.55, 2.3, 3.6), .06, .3, tilt=.3))) + .35 * np.pad(bois(0.), (0, n))[:n]


def declic():
    n = L(.16); return one(ring(pulse(n, .2) + .6 * pulse(n, .2, L(.012)), spread(1900, (1, 1.8, 2.9), .02, .3, tilt=.2))) + .5 * one(ring(pulse(n, .8), [(320, .03, 1)]))


def prise():
    n = L(.26); return band(noise(n), 300, 3800) * decay(n, .13, .012) + .5 * band(noise(n), 70, 320) * decay(n, .10, .006)


# ------------------------------------------------------------------ Teryel against the doors, and what her steps bring down
def craque():
    """A board that splits: a few sharp snaps, closer and closer, in the body of the door, then splinters."""
    n = L(.95); y = np.zeros(n); t = .0
    for i in range(int(rng.integers(5, 8))):
        k = pulse(n, rng.uniform(.15, .5), L(t)); y += rng.uniform(.45, 1) * one(ring(k, spread(rng.uniform(420, 900), (1, 1.63, 2.5, 3.7, 5.3, 7.4), .045, .4, tilt=.15)) + .8 * band(k, 1800, 9000)); t += rng.uniform(.012, .085) * (1.25 - .15 * i)
    return y + .30 * np.sin(2 * np.pi * rng.uniform(70, 95) * np.arange(n) / SR) * decay(n, .18, .004) + .26 * grains(n, 70, .6, .0026, 1200, 9000, 1.3)


def coup():
    """A heavy shoulder against a shut door: the panel booms, the latch and the hinges jump after it."""
    n = L(1.0); f = rng.uniform(62, 80)
    y = one(ring(pulse(n, 7.0, rough=.1), [(f, .42, 1.2), (f * 1.9, .28, 1.1), (f * 3.1, .20, 1.2), (f * 5.2, .13, 1.1), (f * 8.3, .09, .9), (f * 13, .05, .6)])) 
    for a in (.030, .062, .118):
        y += .16 * one(ring(pulse(n, .35, L(a * rng.uniform(.8, 1.25))), spread(rng.uniform(900, 1500), (1, 1.6, 2.5, 3.9), .07, .3, tilt=.3)))
    return y + .34 * band(noise(n), 250, 2600) * decay(n, .09, .002)


def gravats():
    """Dust and grit coming down from the ceiling."""
    n = L(1.5); return grains(n, 95, 1.1, .0022, 1500, 10000, 1.6) + .5 * grains(n, 30, .05, .0022, 1500, 10000) + .06 * band(noise(n), 1200, 5000) * decay(n, .9, .06)


LOOPS = dict(grince_bois=grince_bois, grince_metal=grince_metal, glisse_bois=glisse_bois, glisse_metal=glisse_metal, glisse_pierre=glisse_pierre, glisse_tissu=glisse_tissu)
ONCE = dict(loquet=(loquet, 2), declic=(declic, 2), prise=(prise, 3), craque=(craque, 3), coup=(coup, 3), gravats=(gravats, 2))


def catalogue():
    """name -> (function, peak in dB)"""
    c = {}
    for f, fn in SHARP.items():
        for i in (1, 2, 3):
            c["choc_%s_%d" % (f, i)] = (lambda fn=fn: fn(0.), -8); c["choc_%s_fort_%d" % (f, i)] = (lambda fn=fn: fn(1.), -2)
    for f, fn in SOFT.items():
        for i in (1, 2, 3):
            c["choc_%s_%d" % (f, i)] = (lambda fn=fn: fn(.5), -4)
    c.update({n + "_boucle": (fn, -5) for n, fn in LOOPS.items()}); c.update({"%s_%d" % (n, i + 1): (fn, -6) for n, (fn, k) in ONCE.items() for i in range(k)}); c.update({n: (c[n][0], -2) for n in c if n.startswith(("craque", "coup"))})
    return c


def make(name, fn, peak):
    global rng
    rng = np.random.default_rng(zlib.crc32(name.encode())); y = np.asarray(fn(), float); loop = name.endswith("_boucle")
    if loop:
        y = y - y.mean()
    else:                                                   # no rumble, cut once it is 58 dB down, no click at the end
        y = band(y, 28, None, 1); e = np.maximum.accumulate(np.abs(y)[::-1])[::-1]; y = y[:max(L(.08), int((e > e.max() * 10 ** (-58 / 20)).sum()))]; k = L(.012); y[-k:] *= np.linspace(1, 0, k) ** 2
    return one(y) * 10 ** (peak / 20)


def measure(name, y):
    a, loop = np.abs(y), name.endswith("_boucle"); e = np.cumsum(y[::-1] ** 2)[::-1]; d = 10 * np.log10(e / e[0] + 1e-12); s = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / SR)
    return dict(duree=round(len(y) / SR, 3), crete_db=round(20 * np.log10(a.max()), 1), moyen_db=round(10 * np.log10((y ** 2).mean()), 1), satures=int((a > .999).sum()), attaque_ms=round(1000 * int(np.argmax(a > a.max() * .1)) / SR, 1), centre_hz=int((s * f).sum() / s.sum()),
                chute_30db_ms=None if loop else round(1000 * float(np.argmax(d < -30)) / SR), raccord=round(float(abs(y[0] - y[-1]) / (np.abs(np.diff(y)).max() + 1e-9)), 2) if loop else None)


def main(args):
    os.makedirs(OUT, exist_ok=True); cat = catalogue(); f = os.path.join(OUT, "mesures.json"); M = json.load(open(f)) if os.path.exists(f) else {}; want = [a for a in args if not a.startswith("--")]
    for n, (fn, peak) in cat.items():
        if want and not any(w in n for w in want):
            continue
        y = make(n, fn, peak); M[n] = m = measure(n, y); wavfile.write(os.path.join(OUT, n + ".wav"), SR, np.round(y * 32767).astype(np.int16)); loop = m["raccord"] is not None
        bad = [t for t, c in (("CLIPPED", m["satures"]), ("LATE", not loop and m["attaque_ms"] > 30), ("THIN", m["moyen_db"] < -45), ("BAD JOIN", loop and m["raccord"] > 1)) if c]
        print("%-26s %5.2f s  peak %5.1f  mean %5.1f dB  centre %5d Hz  %s %s" % (n, m["duree"], m["crete_db"], m["moyen_db"], m["centre_hz"], "join %.2f" % m["raccord"] if loop else "-30 dB in %d ms" % m["chute_30db_ms"], " ".join(bad)))
    M = {k: v for k, v in M.items() if k in cat}; json.dump(M, open(f, "w"), indent=1)
    if "--planche" in args:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        names = [n for n in cat if n.endswith(("_1", "_boucle"))]; k = 7; fig, ax = plt.subplots(-(-len(names) // k), k, figsize=(21, 2.6 * -(-len(names) // k))); [a.axis("off") for a in ax.flat]
        for a, n in zip(ax.flat, names):
            y = wavfile.read(os.path.join(OUT, n + ".wav"))[1] / 32767; a.specgram(np.pad(y, (0, 600)) + 1e-9, NFFT=512, Fs=SR, noverlap=384, vmin=-150, vmax=-40, cmap="magma"); a.set_ylim(0, 12000); a.set_title("%s %.2f s" % (n, len(y) / SR), fontsize=9)
        fig.tight_layout(); fig.savefig(os.path.join(OUT, "planche.png"), dpi=60)
    return M


if __name__ == "__main__":
    main(sys.argv[1:])
