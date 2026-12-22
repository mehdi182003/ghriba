"""Every sound of the game, synthesised from noise and resonators. -> game/assets/audio/*.ogg"""
import os, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/audio")
S = {}


def snd(f):
    S[f.__name__] = f
    return f


def R(seed):
    return np.random.default_rng(seed)


def T(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    if lo and hi:
        s = butter(order, [lo, min(hi, SR * .49)], "band", fs=SR, output="sos")
    elif hi:
        s = butter(order, hi, "low", fs=SR, output="sos")
    else:
        s = butter(order, lo, "high", fs=SR, output="sos")
    return sosfilt(s, x)


def slow(n, hz, seed, lo=0.0, hi=1.0):
    """Smooth random control curve."""
    k = max(4, int(n / SR * hz) + 4)
    p = R(seed).random(k)
    x = np.linspace(0, k - 3.001, n)
    i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return lo + (hi - lo) * (p[i] * (1 - f) + p[i + 1] * f)


def modes(n, fs, ds, amps, seed=0, exc=None):
    t = np.arange(n) / SR
    r = R(seed)
    y = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + r.random() * 6.28) for f, d, a in zip(fs, ds, amps))
    return y if exc is None else fftconvolve(exc, y)[:n]


def hall(x, d=1.2, wet=.3, seed=5, damp=3500, st=True):
    n = int(d * SR)
    t = np.arange(n) / SR
    outs = []
    for c in range(2 if st else 1):
        ir = R(seed + c).standard_normal(n) * np.exp(-t * 6.9 / d)
        ir = bp(ir, 90, damp)
        ir /= np.sqrt((ir ** 2).sum())
        w = fftconvolve(np.concatenate([x, np.zeros(n)]), ir)[:len(x) + n]
        outs.append(np.concatenate([x, np.zeros(n)]) + w * wet)
    return np.stack(outs, 1)


def loop(x, f=2.0):
    """Cross-fades the tail over the head so the file repeats without a click."""
    k = int(f * SR)
    w = np.sqrt(np.linspace(0, 1, k))
    w = w[:, None] if x.ndim == 2 else w
    y = x[:-k].copy()
    y[:k] = y[:k] * w + x[-k:] * w[::-1]
    return y


def pan(x, a):
    return np.stack([x * np.cos((a + 1) * np.pi / 4), x * np.sin((a + 1) * np.pi / 4)], 1)


@snd
def pluie_boucle():
    n = 16 * SR
    y = np.stack([bp(R(i).standard_normal(n), 500, 7000) * .10 + bp(R(i + 5).standard_normal(n), 120, 600) * .10 for i in (1, 2)], 1)
    y *= slow(n, .5, 3, .7, 1.0)[:, None]
    r = R(4)
    for _ in range(900):                             # drops on the sill and the tin gutter
        i = r.integers(0, n - 4000); f = r.uniform(900, 4200)
        y[i:i + 3000] += pan(modes(3000, [f, f * 1.7], [.006, .003], [1, .5], i), r.uniform(-1, 1)) * r.random() ** 3 * .16
    return loop(y), .5


@snd
def vent_boucle():
    n = 20 * SR
    o = []
    for c in (0, 1):
        x = R(11 + c).standard_normal(n)
        y = bp(x, 60, 300) * slow(n, .35, 13 + c, .2, 1)
        for f, s in ((420, 14), (690, 15), (1040, 16)):  # whistle under the door
            y += bp(x, f * .97, f * 1.03) * slow(n, .4, s + c, 0, 1) ** 3 * 1.6
        o.append(y)
    return loop(np.stack(o, 1)), .55


@snd
def nappe_boucle():
    n = 32 * SR
    t = np.arange(n) / SR
    o = []
    for c in (0, 1):
        y = np.zeros(n)
        for k, f in enumerate((36.7, 37.1, 55.2, 73.6, 77.9, 110.7, 116.4)):
            y += np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * .07 * (k + 1) * t + c)) * slow(n, .12, 20 + k + c * 9, 0, 1) ** 2 / (1 + k * .55)
        y += bp(R(30 + c).standard_normal(n), 180, 420) * slow(n, .1, 40 + c, 0, 1) ** 3 * .5
        o.append(y)
    return loop(np.stack(o, 1), 4), .6


@snd
def tension_boucle():
    n = 14 * SR
    t = np.arange(n) / SR
    o = []
    for c in (0, 1):
        y = np.zeros(n)
        for k in range(16):                          # a cluster of badly bowed strings
            f = 420 * 2 ** (k * .52 / 12 + c * .01) * (1 + .004 * slow(n, 5, 50 + k + c * 20, -1, 1))
            y += np.sin(2 * np.pi * np.cumsum(f) / SR + k) * slow(n, 2.2, 70 + k + c * 20, 0, 1) ** 2
        o.append(np.tanh(y * .3) + bp(R(90 + c).standard_normal(n), 2000, 5000) * .04)
    return loop(np.stack(o, 1)), .4


@snd
def feu_boucle():
    n = 14 * SR
    r = R(101)
    y = bp(r.standard_normal(n), 40, 260) * slow(n, 6, 102, .3, 1) * .6 + bp(r.standard_normal(n), 700, 4000) * .02
    for _ in range(420):
        i = r.integers(0, n - 3000); f = r.uniform(900, 5200)
        y[i:i + 2500] += modes(2500, [f, f * 1.4], [.0016, .0008], [1, .7], i) * r.random() ** 4 * 2.2
    return loop(y), .6


@snd
def neige_boucle():
    n = 6 * SR
    t = np.arange(n) / SR
    y = bp(R(111).standard_normal(n), 900, 9000) * .5 + .10 * np.sin(2 * np.pi * 15625 * t) * 0 + .16 * np.sign(np.sin(2 * np.pi * 50 * t)) * .3
    return loop(bp(y, 200, 8000), .5), .4


@snd
def tonalite_boucle():
    t = T(4)
    return bp(np.tanh(np.sin(2 * np.pi * 425 * t) * ((t % .5) < .25) * 2), 350, 2800), .25


@snd
def bourdon_ampoule_boucle():
    t = T(6)
    y = sum(np.sin(2 * np.pi * 100 * k * t + k) / k for k in range(1, 9)) * (1 + .1 * slow(len(t), 9, 3))
    return loop(y, .5), .25


def step(seed, tile):
    r = R(seed); n = int(.30 * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for off, a in ((0, 1), (.055 + r.random() * .02, .55)):
        i = int(off * SR); m = n - i
        e = np.exp(-t[:m] / (.010 if tile else .022))
        x = bp(r.standard_normal(m), 90, 900 if tile else 420) * e
        if tile:
            x += bp(r.standard_normal(m), 1500, 5000) * np.exp(-t[:m] / .006) * .35
        else:
            x += bp(r.standard_normal(m), 1200, 6000) * np.exp(-t[:m] / .045) * (r.random(m) > .96) * 1.5
        y[i:] += x * a
    y += np.sin(2 * np.pi * (72 if tile else 58) * t) * np.exp(-t / .03) * .10
    return hall(y, .5 if tile else .3, .5 if tile else .2, seed), .55


for _i in range(1, 6):
    S[f"pas_carreaux_{_i}"] = lambda i=_i: step(200 + i, True)
    S[f"pas_terre_{_i}"] = lambda i=_i: step(300 + i, False)


def knock(times, seed=1):
    n = int((max(times) + 1.0) * SR)
    y = np.zeros(n)
    r = R(seed)
    for k, t0 in enumerate(times):
        i = int(t0 * SR); m = n - i
        a = r.uniform(.85, 1.1)
        fs = np.array([78, 121, 168, 236, 344, 512]) * r.uniform(.985, 1.015)
        x = modes(m, fs, [.10, .085, .06, .04, .025, .012], [1, .8, .7, .5, .35, .3], seed + k)
        x += bp(r.standard_normal(m), 300, 2600) * np.exp(-np.arange(m) / SR / .004) * 1.1
        y[i:] += x * a
    return hall(np.tanh(y * .8), 1.6, .55, 7, 1800), .95


S["frappe"] = lambda: knock((0, .85, 1.75))
S["frappe_forte"] = lambda: knock((0, .28, .55, .80, 1.02, 1.2, 1.37), 9)


@snd
def bracelets():
    r = R(131); n = int(2.0 * SR); y = np.zeros(n)
    for b in range(3):
        for _ in range(11):
            i = int((b * .42 + abs(r.normal(0, .07)) + r.random() * .06) * SR)
            f = r.choice([2310, 2740, 3380, 4120]) * r.uniform(.99, 1.01)
            m = n - i
            y[i:] += modes(m, [f, f * 1.51, f * 2.32, f * 3.1], [.16, .10, .06, .03], [1, .7, .5, .3], i) * r.uniform(.15, 1) * .3
    return hall(y, 1.8, .35, 8, 9000), .6


@snd
def porte_grince():
    n = int(3.4 * SR); t = np.arange(n) / SR
    f = 95 + 70 * slow(n, 2.2, 141) + 60 * np.sin(np.pi * t / 3.4)
    ph = np.cumsum(f) / SR
    pulses = np.diff(np.floor(ph), prepend=0) * (1 + .7 * slow(n, 40, 142, -1, 1))
    y = sum(lfilter([1], [1, -2 * np.exp(-np.pi * w / SR) * np.cos(2 * np.pi * q / SR), np.exp(-2 * np.pi * w / SR)], pulses) * a for q, w, a in ((640, 60, 1), (1130, 90, .8), (1820, 120, .6), (2750, 200, .4)))
    y *= np.sin(np.pi * np.clip(t / 3.4, 0, 1)) ** .5 * slow(n, 3, 143, .15, 1)
    return hall(y / np.abs(y).max(), 1.3, .4, 9), .55


@snd
def porte_claque():
    n = int(1.2 * SR); r = R(151); t = np.arange(n) / SR
    y = modes(n, [48, 71, 103, 159, 232, 405], [.22, .18, .12, .07, .05, .02], [1.4, 1.2, 1, .8, .5, .4], 2) + bp(r.standard_normal(n), 80, 3000) * np.exp(-t / .018) * 2.5
    i = int(.07 * SR); y[i:] += bp(r.standard_normal(n - i), 1500, 6000) * np.exp(-t[:n - i] / .02) * .5
    return hall(np.tanh(y), 2.2, .6, 10, 2500), 1.0


@snd
def ampoule_claque():
    n = int(.8 * SR); r = R(161); t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 2500, 12000) * np.exp(-t / .006) * 1.6
    for _ in range(26):
        i = r.integers(0, int(.35 * SR)); f = r.uniform(3500, 9500)
        y[i:] += modes(n - i, [f, f * 1.37], [.03, .015], [1, .6], i) * r.random() ** 2 * .3
    return hall(y, .9, .3, 11, 9000), .7


@snd
def coeur_boucle():
    n = int(1.0 * SR); t = np.arange(n) / SR
    y = sum(np.where(t > o, np.sin(2 * np.pi * (52 - 18 * np.clip(t - o, 0, .2) / .2) * (t - o)) * np.exp(-np.clip(t - o, 0, 9) / .055), 0) * a for o, a in ((.02, 1), (.27, .7)))
    return y, .8


@snd
def metier_boucle():
    """The weaving comb beating the weft, with nobody at the loom."""
    n = int(4.8 * SR); y = np.zeros(n); r = R(171)
    for t0, a in ((.1, 1), (.42, .8), (.74, .9), (2.5, 1), (2.83, .85), (3.14, .95)):
        i = int(t0 * SR); m = min(n - i, int(.4 * SR)); t = np.arange(m) / SR
        y[i:i + m] += (modes(m, [138, 260, 415, 690], [.04, .03, .02, .012], [1, .8, .6, .4], i) + bp(r.standard_normal(m), 2000, 7000) * np.exp(-t / .012) * .6 + bp(r.standard_normal(m), 900, 3000) * np.exp(-t / .05) * .12) * a
    return hall(y, .5, .4, 12)[:n], .6


FORM = dict(a=(780, 1250, 2550), e=(430, 1950, 2600), i=(300, 2250, 2950), o=(470, 900, 2450), u=(330, 800, 2300), n=(260, 1150, 2300), l=(360, 1200, 2700))


def voice(seq, seed, f0=128.0, breath=.9, growl=.35):
    """Formant voice, half whisper. seq: (phoneme, seconds, relative pitch)."""
    n = int(sum(s[1] for s in seq) * SR)
    F = np.zeros((3, n)); P = np.zeros(n); A = np.zeros(n); i = 0
    for ph, d, p in seq:
        m = int(d * SR); m = min(m, n - i)
        F[:, i:i + m] = np.array(FORM.get(ph, (500, 1500, 2500)))[:, None]; P[i:i + m] = p; A[i:i + m] = 0 if ph == "_" else .55 if ph in "nl" else 1
        i += m
    k = np.hanning(int(.09 * SR)); k /= k.sum()
    sm = lambda x: np.convolve(np.pad(x, len(k), "edge"), k, "same")[len(k):-len(k)]
    F, P, A = np.stack([sm(f) for f in F]), sm(P), sm(A)
    r = R(seed)
    pitch = f0 * P * (1 + .03 * slow(n, 7, seed, -1, 1) + growl * .10 * np.sign(np.sin(2 * np.pi * 31 * np.arange(n) / SR)))
    ph = np.cumsum(pitch) / SR % 1
    src = (np.where(ph < .6, np.sin(np.pi * ph / .6) ** 2, 0) - .3) * (1 - breath * .55) + r.standard_normal(n) * .30 * breath
    src = np.diff(src, prepend=0) * 2 + src * .2
    y = np.zeros(n); B = 256
    for f, bw, g in zip(F, (90, 120, 170), (1, .65, .35)):
        z = np.zeros(2)
        for j in range(0, n, B):
            q, rr = f[j], np.exp(-np.pi * bw / SR)
            a = [1, -2 * rr * np.cos(2 * np.pi * q / SR), rr * rr]
            o, z = lfilter([1 - rr], a, src[j:j + B], zi=z)
            y[j:j + B] += o * g
    y *= A
    return y / (np.abs(y).max() + 1e-9)


@snd
def voix_porte():
    """'Lli-yi tabburt, a yelli' : open the door, my daughter."""
    s = [("l", .10, 1), ("i", .22, 1.05), ("i", .16, 1.1), ("_", .10, 1), ("a", .20, 1.12), ("_", .06, 1), ("u", .30, 1.02), ("_", .55, 1), ("a", .34, 1.06), ("_", .03, 1), ("e", .20, 1.15), ("l", .16, 1.05), ("i", .75, .90)]
    a, b = voice(s, 3, 172, .85, .1), voice(s, 4, 86, 1.0, .9)          # her mother's voice, and what is under it
    return hall(bp(a * .75 + b * .45, 120, 3600), 2.2, .55, 13, 2600), .75


@snd
def voix_ghriba():
    s = [("_", .02, 1), ("i", .20, 1), ("i", .10, 1), ("a", .85, .86), ("_", .3, 1)]
    return hall(bp(voice(s, 5, 96, 1.1, .8), 100, 5000), 1.8, .5, 14, 3000), .8


@snd
def souffle_boucle():
    n = 8 * SR; t = np.arange(n) / SR
    x = R(181).standard_normal(n)
    e = np.clip(np.sin(2 * np.pi * t / 4), 0, 1) ** 1.5; f = np.clip(-np.sin(2 * np.pi * t / 4 + .5), 0, 1) ** 2
    y = bp(x, 380, 900) * e + bp(x, 700, 2200) * f * .7 + bp(x, 60, 120) * e * np.sign(np.sin(2 * np.pi * 27 * t)) * .8
    return y, .5


@snd
def cri():
    n = int(2.6 * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(5):
        f = (430 + 120 * k) * (1 + .6 * np.exp(-t * 2.5)) * (1 + .05 * slow(n, 24, 190 + k, -1, 1)) * (1 + .04 * np.sin(2 * np.pi * (37 + k * 9) * t))
        y += np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3
    y = bp(y, 700, 1500) * 1.3 + bp(y, 2300, 4200) + bp(R(199).standard_normal(n), 900, 7000) * .8
    y = np.tanh(y * 2.4) * np.minimum(1, t / .012) * np.exp(-t / 1.0)
    y += np.sin(2 * np.pi * (60 * np.exp(-t * 2) + 28) * t) * np.exp(-t / .7) * 1.6
    return hall(np.tanh(y), 2.4, .5, 15, 6000), 1.0


@snd
def impact():
    n = int(3.5 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t * 7)) / SR) * np.exp(-t / .9) * 1.4 + bp(R(201).standard_normal(n), 40, 400) * np.exp(-t / .12)
    y += modes(n, [311, 329, 467, 494], [1.2, 1.3, .9, .8], [.10, .10, .08, .08], 3)
    return hall(np.tanh(y), 3.0, .6, 16, 1500), .95


@snd
def papier():
    n = int(.7 * SR); r = R(211); t = np.arange(n) / SR
    return bp(r.standard_normal(n), 1800, 9000) * slow(n, 38, 212, 0, 1) ** 4 * np.sin(np.pi * t / .7) * 1.0, .45


@snd
def cle():
    n = int(.9 * SR); r = R(221); y = np.zeros(n)
    for t0 in (.02, .09, .2, .23, .41):
        i = int(t0 * SR); f = r.uniform(2100, 3900)
        y[i:] += modes(n - i, [f, f * 1.62, f * 2.4], [.05, .035, .02], [1, .7, .4], i) * r.uniform(.3, 1)
    return hall(y, .5, .2, 17, 8000), .5


@snd
def serrure():
    n = int(.9 * SR); r = R(231); y = np.zeros(n); t = np.arange(n) / SR
    for t0, a in ((.05, .5), (.38, 1.0)):
        i = int(t0 * SR); m = n - i
        y[i:] += (modes(m, [310, 720, 1430], [.03, .02, .012], [1, .8, .5], i) + bp(r.standard_normal(m), 900, 5000) * np.exp(-t[:m] / .008)) * a
    return hall(y, .8, .3, 18), .8


@snd
def tonnerre():
    n = int(7 * SR); t = np.arange(n) / SR
    y = bp(R(241).standard_normal(n), 25, 160) * np.minimum(1, t / .3) * np.exp(-t / 2.1) * slow(n, 3, 242, .3, 1)
    return hall(y / np.abs(y).max(), 3, .5, 19, 900), .7


def run(k):
    y, g = S[k]()
    y = y / (np.abs(y).max() + 1e-9) * g
    w = f"/tmp/ghriba_{k}.wav"
    wavfile.write(w, SR, (y * 32000).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "5", os.path.join(OUT, k + ".ogg")], check=True)
    os.remove(w)
    return k


if __name__ == "__main__":
    ks = sys.argv[1:] or list(S)
    [print(run(k), end=" ", flush=True) for k in ks]
