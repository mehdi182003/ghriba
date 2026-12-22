"""Periodic noise toolbox: every field tiles seamlessly."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree


def norm01(a):
    lo, hi = np.percentile(a, 0.5), np.percentile(a, 99.5)
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).astype(np.float32)


def spectral(n, seed, beta=2.0, lo=1, hi=None, stretch=(1.0, 1.0)):
    """Filtered white noise, mean 0 / std 1. lo, hi in cycles per tile.

    stretch=(1, .05) gives streaks running along V, (.05, 1) along U."""
    rng = np.random.default_rng(seed)
    f = np.fft.rfft2(rng.standard_normal((n, n)).astype(np.float32))
    fy = np.fft.fftfreq(n, 1 / n)[:, None] * stretch[0]
    fx = np.fft.rfftfreq(n, 1 / n)[None, :] * stretch[1]
    r = np.sqrt(fx * fx + fy * fy)
    amp = np.where(r > 0, np.maximum(r, 1e-6) ** (-beta / 2), 0)
    amp *= 1 / (1 + (lo / np.maximum(r, 1e-6)) ** 8)
    if hi:
        amp *= np.exp(-((r / hi) ** 2))
    a = np.fft.irfft2(f * amp, s=(n, n))
    return ((a - a.mean()) / (a.std() + 1e-9)).astype(np.float32)


def grid(n):
    c = (np.arange(n) + 0.5) / n
    u, v = np.meshgrid(c, c)
    return u.astype(np.float32), v.astype(np.float32)


def warp(a, dx, dy):
    """Displace a periodic image, offsets in pixels."""
    n = a.shape[0]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    return map_coordinates(a, [yy + dy, xx + dx], order=1, mode="grid-wrap")


def voronoi(n, count, seed, k=2, stretch=(1, 1), wobble=0.0, jitter=None):
    """Returns distances (n,n,k) in tile units and the nearest cell id."""
    rng = np.random.default_rng(seed)
    if jitter is None:
        pts = rng.random((count, 2))
    else:
        g = int(round(np.sqrt(count)))
        i, j = np.meshgrid(np.arange(g), np.arange(g))
        pts = np.stack([i.ravel(), j.ravel()], 1) + 0.5
        pts = ((pts + (rng.random(pts.shape) - 0.5) * jitter) / g) % 1
    u, v = grid(n)
    if wobble:
        u = u + spectral(n, seed + 1, 2.4, 4) * wobble
        v = v + spectral(n, seed + 2, 2.4, 4) * wobble
    q = np.stack([(u % 1).ravel() * stretch[0], (v % 1).ravel() * stretch[1]], 1)
    q = np.minimum(q, np.array(stretch) - 1e-6)
    t = cKDTree(pts * np.array(stretch), boxsize=stretch)
    d, i = t.query(q, k=k, workers=2)
    return d.reshape(n, n, k).astype(np.float32), i.reshape(n, n, k)[..., 0]


def cracks(n, count, seed, width=0.0012, wobble=0.012, keep=0.5):
    """Thin branching cracks, 0..1, broken up so they fade in and out."""
    d, _ = voronoi(n, count, seed, 2, wobble=wobble)
    c = np.clip(1 - (d[..., 1] - d[..., 0]) / width, 0, 1)
    m = smooth(norm01(spectral(n, seed + 7, 2.5, 1, 12)), 1 - keep, 1 - keep + 0.15)
    return c * m


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


def blur(a, s):
    return gaussian_filter(a, s, mode="wrap")


def mix(a, b, t):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    if t.ndim == 2 and (a.ndim == 3 or b.ndim == 3 or a.ndim == 1 or b.ndim == 1):
        t = t[..., None]
    return a * (1 - t) + b * t


def rgb(*c):
    return np.array(c, np.float32) / 255


def normal_from_height(h, size, strength=1.0):
    """h in metres, size = tile size in metres. OpenGL (+Y up) convention."""
    n = h.shape[1]
    px = size / n
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * strength
    v = np.stack([-dx, dy, np.ones_like(h)], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def ao_from_height(h, size, k=1.0):
    n = h.shape[1]
    out = np.zeros_like(h)
    for r in (0.002, 0.008, 0.025):
        s = r * n / size
        out += np.clip((blur(h, s) - h) / r, 0, None)
    return np.clip(1 - out * k, 0.15, 1)
