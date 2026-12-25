"""Teryel's throat, simulated: two uneven folds of flesh blown apart by the lungs, a second pair of heavier ones above them, a pipe of flesh as long as a big animal's, and the chest that carries the low part.

Nothing is drawn from a formula of a voice: the folds are masses and springs (Steinecke and Herzel's two-mass model, left and right not alike), so that the breaks, the octave drops and the roughness come by themselves when she forces.
Units inside the folds: cm, g, ms.
"""
import numpy as np
from numba import njit
from make_audio import SR, R, bp, slow

TUBE = {                                                                       # cross-section from the throat to the lips, cm²; the length is given apart
    "a": (.9, .7, .8, 1.0, 1.0, 1.3, 2.2, 3.6, 5.4, 7.0, 8.2, 9.0), "ae": (.9, .9, 1.4, 1.9, 1.9, 2.0, 2.6, 3.8, 5.2, 7.2, 9.0, 11.0), "o": (1.0, .9, 1.0, 1.1, 1.3, 1.9, 3.4, 5.6, 7.4, 6.6, 4.0, 2.4),
    "u": (1.0, 1.1, 1.6, 2.2, 1.8, 1.2, 1.5, 3.4, 6.2, 6.4, 2.6, .8), "e": (1.0, 1.4, 2.6, 3.6, 3.4, 2.6, 2.0, 2.0, 2.8, 4.0, 5.2, 6.4), "m": (1.0, 1.2, 1.6, 2.0, 2.0, 2.2, 2.6, 3.0, 3.2, 2.4, .9, .28)}


@njit(cache=True)
def _plis(Ps, Q, As, ouvre, eta, sr, sur):
    """Glottal area (cm²) for a lung pressure Ps, a tension Q, an asymmetry As (1 = both sides alike) and a rest opening."""
    n = len(Ps); y = np.zeros(n); m1, m2, k1, k2, kc, r0, d1, l = .125, .025, .08, .008, .025, .02, .25, 1.4; h = 1000.0 / sr / sur; x1l = x2l = x1r = x2r = .01; v1l = v2l = v1r = v2r = 0.0
    for i in range(n):
        ql = Q[i]; qr = Q[i] * As[i]; p = Ps[i]; a0 = ouvre[i]; s = 0.0
        for _ in range(sur):
            a1 = a0 + l * (x1l + x1r); a2 = a0 + l * (x2l + x2r); am = min(a1, a2)
            P1 = 0.0
            if a1 > 0:
                P1 = p if am <= 0 else p * (1 - (am / a1) ** 2)
            c1 = 3 * k1 * a1 / (2 * l) if a1 < 0 else 0.0; c2 = 3 * k2 * a2 / (2 * l) if a2 < 0 else 0.0; b = 1 + eta[i]
            f1 = P1 * l * d1
            A1l = (f1 - r0 * v1l * b - k1 * ql * x1l - c1 * ql - kc * ql * (x1l - x2l)) * ql / m1; A2l = (-r0 * v2l * b - k2 * ql * x2l - c2 * ql - kc * ql * (x2l - x1l)) * ql / m2
            A1r = (f1 - r0 * v1r * b - k1 * qr * x1r - c1 * qr - kc * qr * (x1r - x2r)) * qr / m1; A2r = (-r0 * v2r * b - k2 * qr * x2r - c2 * qr - kc * qr * (x2r - x1r)) * qr / m2
            v1l += h * A1l; v2l += h * A2l; v1r += h * A1r; v2r += h * A2r; x1l += h * v1l; x2l += h * v2l; x1r += h * v1r; x2r += h * v2r; s += max(am, 0.0)
        y[i] = s / sur
    return y


@njit(cache=True)
def _tube(u, A, perte, rg, levre):
    """Waves running up and down a pipe whose shape changes; u: air pushed in at the bottom. Returns what leaves the lips and what shakes the bottom of the pipe."""
    n, m = A.shape; f = np.zeros(m + 1); b = np.zeros(m + 1); s = np.zeros(n); g = np.zeros(n); lp = 0.0
    for i in range(n):
        for _ in range(2):
            fn = np.empty(m + 1); bn = np.empty(m + 1); fn[0] = b[0] * rg + u[i]; bn[m] = 0.0
            for k in range(m - 1):
                r = (A[i, k] - A[i, k + 1]) / (A[i, k] + A[i, k + 1]); w = r * (f[k] - b[k + 1]); fn[k + 1] = (f[k] + w) * perte; bn[k] = (b[k + 1] + w) * perte
            lp += levre * (f[m - 1] - lp); bn[m - 1] = -lp * .92; o = f[m - 1] - bn[m - 1]
            for k in range(m):
                f[k] = fn[k]; b[k] = bn[k]
        s[i] = o; g[i] = b[0]
    return s, g


def forme(n, seq, longueur=21.0, large=1.0, seed=0, tremble=.05, serre=1.0):
    """The pipe through time. seq: [(share, name of TUBE)]; longueur in cm; serre < 1: the ring of flesh just above the folds closes, as in every real scream, and the voice gets its edge."""
    m = int(round(longueur / (35000 / SR / 2))) ; t = np.linspace(0, 1, n); x = np.array([s[0] for s in seq], float); C = np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(TUBE[s[1]])), TUBE[s[1]]) for s in seq]); i = np.clip(np.searchsorted(x, t, side="right") - 1, 0, max(len(x) - 2, 0)); j = np.minimum(i + 1, len(x) - 1); v = np.clip((t - x[i]) / np.maximum(x[j] - x[i], 1e-6), 0, 1); v = (v * v * (3 - 2 * v))[:, None]; A = C[i] * (1 - v) + C[j] * v
    q = np.stack([slow(n, 5, seed + k) for k in range(4)], 1) * 2 - 1; A = A * (1 + tremble * np.repeat(q, -(-m // 4), 1)[:, :m]); A[:, m // 2:] *= large; k = max(int(m * .13), 2); A[:, :k] *= serre; return A


def gorge(n, pression, tension, asym, seq, seed, longueur=21.0, large=1.0, ouvre=.05, souffle=.30, faux=0.0, grave=.35, poitrine=.55, humide=.4, serre=.6, mord=1.0):
    """One breath. pression 0..1 (lungs), tension: 1 = 110 Hz folds, asym: 1 = healthy; faux: share of the heavy false folds, grave: their tension; poitrine: what the ribs radiate; humide: spit on the folds."""
    c = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).astype(float).copy(); r = R(seed); p, q, a = c(pression), c(tension), c(asym); muscle = 1 + .055 * (slow(n, 4, seed + 8) * 2 - 1) + .060 * (slow(n, 13, seed) * 2 - 1) + .045 * (slow(n, 41, seed + 1) * 2 - 1); poumon = 1 + .10 * (slow(n, 6, seed + 2) * 2 - 1) + .07 * (slow(n, 23, seed + 3) * 2 - 1); Ps = .034 * p * poumon
    g = _plis(Ps, np.maximum(q * muscle, .05), a * (1 + .09 * (slow(n, 9, seed + 4) * 2 - 1)), c(ouvre), c(0.0), SR, 3)
    if np.any(np.asarray(faux) > 0):
        k = c(faux); h = _plis(Ps * .8, c(grave) * (1 + .16 * (slow(n, 9, seed + 5) * 2 - 1)), c(.74), c(.03), c(.2), SR, 2); h = np.minimum(h / (np.quantile(h[h > 0], .9) if (h > 0).any() else 1), 1.4); g = g * (1 - k + k * h)
    v = np.sqrt(np.maximum(Ps, 0) * 2 / .00113); u = v * g; u = u / (np.quantile(np.abs(u), .995) + 1e-9)
    t = r.standard_normal(n); t = bp(bp(t, 350, 4200, 1), None, 9000, 1); t = t / t.std(); turb = t * .055 * (.30 * np.sqrt(np.maximum(p, 0)) * .5 + .7 * np.maximum(u, 0) ** 1.5) * c(souffle) * .30                                                      # the hiss is born where the air is squeezed, in time with the folds
    if humide:                                                                                                                                             # strings of spit that stick and let go when the folds open
        o = np.nonzero((g[1:] > 0) & (g[:-1] <= 0))[0]; z = np.zeros(n)
        for i in o[r.random(len(o)) < .35]:
            m = min(int(r.uniform(.0006, .0035) * SR) + 4, n - i); z[i:i + m] += r.standard_normal(m) * np.exp(-np.arange(m) / m * 4) * r.lognormal(-1, .6)
        z = bp(z, 500, 5200, 1)
        turb = turb + z * humide * .030 * p
    d = np.diff(u, prepend=u[0]); d = bp(d + mord * 2.2 * np.diff(d, prepend=0), None, 6500, 1); src = d + turb; A = forme(n, seq, longueur, large, seed + 6, serre=serre); s, bas = _tube(src, A, .9975, .86, .62)
    s = s / (np.quantile(np.abs(s), .999) + 1e-9); co = bp(u, 45, 420, 2); co = co / (np.quantile(np.abs(co), .999) + 1e-9); os_ = sum(w * bp(co, f * .70, f * 1.42, 1) for f, w in ((78, .7), (112, .9), (163, .9), (238, .7)))
    return s * (.25 + .75 * np.sqrt(np.clip(p, 0, 1))) + poitrine * os_ * p


def hauteur(y, t0=0.0, d=.09, bas=40, haut=900):
    """Lowest strong repetition of a piece, Hz, and how regular it is (1 = a machine)."""
    x = y[int(t0 * SR):int((t0 + d) * SR)]; x = x - x.mean(); f = np.fft.rfft(x, 4 * len(x)); a = np.fft.irfft(np.abs(f) ** 2)[:len(x)]; a = a / (a[0] + 1e-12) / (1 - np.arange(len(x)) / len(x) + 1e-3); i, j = int(SR / haut), min(int(SR / bas), len(x) // 2); k = i + a[i:j].argmax(); return SR / k, a[k]


def pli(n, *pts, seed=0, casse=()):
    """Curve through (share, value), with sudden breaks: casse = [(share, factor, share it lasts)]: the folds let go, then catch again."""
    t = np.linspace(0, 1, n); y = np.interp(t, *zip(*pts)); k = int(.05 * SR); y = np.convolve(np.pad(y, k, mode="edge"), np.hanning(2 * k + 1) / k, "same")[k:-k]
    for a, f, d in casse:
        u = np.clip((t - a) / (.022 * SR / n), 0, 1); v = np.clip((t - a) / d, 0, 1); y = y * (1 + (f - 1) * u * u * (3 - 2 * u) * (1 - v ** 1.6) ** 1.2)             # falls at once, climbs back like a muscle
    return y


def hurle(d, seed, force=1.0, haut=2.6, longueur=24.0, voy=("o", "a", "ae", "a", "o"), casse=((.22, .62, .05), (.55, .55, .10)), fin=.8, rauque=.45, asym=(.86, .72, .60, .80), poitrine=.42):
    """A scream of something two metres thirty-five tall. It starts in the ribs, climbs until the folds tear, falls an octave, catches again, and dies in the throat.
    haut: tension at the top (2.6: about 300 Hz); casse: where the voice breaks; fin: how much of the end is only throat."""
    n = int(d * SR); p = pli(n, (0, 0), (.02, .75), (.10, .9), (.30, 1), (.62, .95), (.80, .62), (.93, .34 * fin), (1, 0), seed=seed) * force
    q = pli(n, (0, .75), (.06, 1.25), (.16, haut), (.40, haut * 1.10), (.62, haut * .88), (.78, haut * .52), (.9, .55), (1, .34), casse=casse)
    a = pli(n, (0, asym[0]), (.25, asym[1]), (.6, asym[2]), (1, asym[3])); f = pli(n, (0, .75), (.12, rauque * .6), (.45, rauque), (.70, rauque * 1.35), (.85, .85), (1, .95)); f = np.clip(f, 0, 1)
    seq = [(x, v) for x, v in zip((0, .13, .42, .70, 1), voy)]
    y = gorge(n, p, q, a, seq, seed, longueur, 1.15, .045, .55, f, pli(n, (0, .62), (.3, .95), (.7, .70), (1, .30)), poitrine, .5, .38, 1.6)
    b = gorge(n, np.roll(p, int(.018 * SR)) * .8, pli(n, (0, .5), (.3, .85), (.7, .62), (1, .22)), .70, [(0, "u"), (.3, "o"), (.7, "a"), (1, "u")], seed + 50, longueur * 1.25, 1.0, .03, .25, .55, .30, poitrine, .3)      # the second voice under the first: the false folds, an octave and more below
    y = y + .38 * b; y = y + .7 * bp(y, 430, 1050, 1); e = np.sqrt(np.convolve(y ** 2, np.hanning(int(.06 * SR)) / (.03 * SR), "same")); g = (e / e.max() + .06) ** -.45; y = y * g / g.min()          # the ear and the microphone both give way: loud stays loud
    y = np.tanh(y / np.quantile(np.abs(y), .97) * 1.15); return bp(y, 38, 12500, 1) * np.clip(p * 3.2, 0, 1) ** .8
