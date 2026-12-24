"""Per-texel fields: rasterise a mesh into its UV map, then evaluate noise, creases and paint on the real surface."""
import os
import numpy as np
from numba import njit, prange
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

F = np.float32


@njit(cache=True)
def _raster(uv, at, n):
    k = at.shape[2]
    img = np.zeros((n, n, k), np.float32); hit = np.zeros((n, n), np.bool_)
    for t in range(uv.shape[0]):
        x0, y0, x1, y1, x2, y2 = uv[t, 0, 0] * n - .5, uv[t, 0, 1] * n - .5, uv[t, 1, 0] * n - .5, uv[t, 1, 1] * n - .5, uv[t, 2, 0] * n - .5, uv[t, 2, 1] * n - .5
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-12:
            continue
        e = -1e-3
        for j in range(max(0, int(np.floor(min(y0, y1, y2)))), min(n - 1, int(np.ceil(max(y0, y1, y2)))) + 1):
            for i in range(max(0, int(np.floor(min(x0, x1, x2)))), min(n - 1, int(np.ceil(max(x0, x1, x2)))) + 1):
                a = ((y1 - y2) * (i - x2) + (x2 - x1) * (j - y2)) / d
                b = ((y2 - y0) * (i - x2) + (x0 - x2) * (j - y2)) / d
                c = 1 - a - b
                if a >= e and b >= e and c >= e:
                    hit[j, i] = True
                    for q in range(k):
                        img[j, i, q] = a * at[t, 0, q] + b * at[t, 1, q] + c * at[t, 2, q]
    return img, hit


def raster(uv, faces, attrs, n):
    """uv: per corner (F, 4, 2); attrs: per vertex (V, K). Row 0 is v = 0."""
    at = attrs[faces]
    tri = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]).astype(np.float64)
    return _raster(tri, np.concatenate([at[:, [0, 1, 2]], at[:, [0, 2, 3]]]).astype(F), n)


@njit(cache=True, inline="always")
def _h(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 1440662683 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1103515245) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return ((h ^ (h >> 15)) & 0xffffff) / 16777215.0


@njit(parallel=True, cache=True)
def _noise(p, f, s, octv):
    out = np.zeros(p.shape[0], np.float32)
    for q in prange(p.shape[0]):
        a, tot, r, fr = 1.0, 0.0, 0.0, 1.0
        for o in range(octv):
            x, y, z = p[q, 0] * f[0] * fr, p[q, 1] * f[1] * fr, p[q, 2] * f[2] * fr
            i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
            x -= i; y -= j; z -= k
            x = x * x * x * (x * (x * 6 - 15) + 10); y = y * y * y * (y * (y * 6 - 15) + 10); z = z * z * z * (z * (z * 6 - 15) + 10)
            v = 0.0
            for c in range(8):
                u, w, t = c & 1, (c >> 1) & 1, c >> 2
                v += (x if u else 1 - x) * (y if w else 1 - y) * (z if t else 1 - z) * _h(i + u, j + w, k + t, s + o * 17)
            r += a * (v * 2 - 1); tot += a; a *= .5; fr *= 2.03
        out[q] = r / tot * 1.6
    return out


def noise(p, f, s=0, octv=1):
    """Smooth value noise, roughly in [-1, 1]. f: frequency per metre, scalar or per axis."""
    return _noise(p, np.broadcast_to(np.asarray(f, np.float64), 3).copy(), s, octv)


@njit(parallel=True, cache=True)
def _cells(p, f, s):
    out = np.zeros((p.shape[0], 3), np.float32)
    for q in prange(p.shape[0]):
        x, y, z = p[q, 0] * f[0], p[q, 1] * f[1], p[q, 2] * f[2]
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        a, b, idn = 9.0, 9.0, 0.0
        for u in range(-1, 2):
            for v in range(-1, 2):
                for w in range(-1, 2):
                    I, J, K = i + u, j + v, k + w
                    d = (I + _h(I, J, K, s) - x) ** 2 + (J + _h(I, J, K, s + 1) - y) ** 2 + (K + _h(I, J, K, s + 2) - z) ** 2
                    if d < a:
                        a, b, idn = d, a, _h(I, J, K, s + 3)
                    elif d < b:
                        b = d
        out[q, 0], out[q, 1], out[q, 2] = np.sqrt(a), np.sqrt(b), idn
    return out


@njit(parallel=True, cache=True)
def _facettes(p, f, s, off, pente, creux):
    out = np.zeros(p.shape[0], np.float32)
    for q in prange(p.shape[0]):
        x, y, z = p[q, 0] * f[0], p[q, 1] * f[1], p[q, 2] * f[2]
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); b = 99.0
        for u in range(-1, 2):
            for v in range(-1, 2):
                for w in range(-1, 2):
                    I, J, K = i + u, j + v, k + w
                    dx, dy, dz = x - I - _h(I, J, K, s), y - J - _h(I, J, K, s + 1), z - K - _h(I, J, K, s + 2)
                    h = off * (2 * _h(I, J, K, s + 3) - 1) + pente * ((2 * _h(I, J, K, s + 4) - 1) * dx + (2 * _h(I, J, K, s + 5) - 1) * dy + (2 * _h(I, J, K, s + 6) - 1) * dz) + creux * (dx * dx + dy * dy + dz * dz)
                    if h < b:
                        b = h
        out[q] = b
    return out


def facettes(p, f, s=0, off=.25, pente=.55, creux=.60):
    """Hewn stone: shallow scoops, each with its own slope and depth, meeting in straight sharp ridges (in cells)."""
    return _facettes(p, np.broadcast_to(np.asarray(f, np.float64), 3).copy(), s, off, pente, creux)


def cells(p, f, s=0):
    """Worley: distance to the nearest and second feature (in cells), and a random id."""
    r = _cells(p, np.broadcast_to(np.asarray(f, np.float64), 3).copy(), s)
    return r[:, 0], r[:, 1], r[:, 2]


@njit(parallel=True, cache=True)
def _path(p, l):
    out = np.empty((p.shape[0], 3), np.float32); m = l.shape[0] - 1
    for q in prange(p.shape[0]):
        best, bt, bs = 1e9, 0.0, 0.0
        for i in range(m):
            dx, dy = l[i + 1, 0] - l[i, 0], l[i + 1, 1] - l[i, 1]
            ex, ey = p[q, 0] - l[i, 0], p[q, 1] - l[i, 1]
            t = min(1.0, max(0.0, (ex * dx + ey * dy) / (dx * dx + dy * dy)))
            fx, fy = ex - t * dx, ey - t * dy
            d = fx * fx + fy * fy
            if d < best:
                best, bt, bs = d, (i + t) / m, dx * ey - dy * ex
        out[q, 0], out[q, 1], out[q, 2] = np.sqrt(best), bt, np.sign(bs)
    return out


def path(p2, pts):
    """Distance to a polyline in a plane, position along it (0 to 1), and side."""
    r = _path(p2.astype(F), np.asarray(pts, np.float64))
    return r[:, 0], r[:, 1], r[:, 2]


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(F)


def creases(u, period, sharp=.26, seed=0):
    """Parallel folds along u: narrow valleys, rounded ridges, each line with its own strength."""
    t = u / period; i = np.floor(t + .5); d = np.abs(t - i) * 2
    k = np.random.default_rng(seed).uniform(.35, 1, 4096).astype(F)[(i.astype(np.int64) + 2048) % 4096]
    return (-np.exp(-(d / sharp) ** 2) * k + .22 * np.sin(np.clip(d, 0, 1) * np.pi / 2) ** 2).astype(F)


def mix(c, m, k):
    m = np.clip(m, 0, 1)[:, None].astype(F)
    c *= 1 - m; c += np.asarray(k, F) * m


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


class Peau:
    """Texture canvas of one body part. `rest` holds undeformed positions, `pos` the sculpted ones."""
    def __init__(self, uv, faces, rest, pos, n, extra=None):
        at = np.hstack([rest, pos] + ([extra] if extra is not None else []))
        img, self.hit = raster(uv, faces, at, n)
        self.n, self.idx = n, np.nonzero(self.hit.ravel())[0]
        self.pos_img = img[..., 3:6]
        flat = img.reshape(-1, at.shape[1])[self.idx]
        self.rest, self.extra = np.ascontiguousarray(flat[:, :3]), flat[:, 6:]
        self.near = distance_transform_edt(~self.hit, return_distances=False, return_indices=True)

    def full(self, a):
        """Texels back to an image, padded outside the islands so that mipmaps do not bleed."""
        a = a.reshape(len(self.idx), -1)
        im = np.zeros((self.n * self.n, a.shape[1]), F); im[self.idx] = a
        return im.reshape(self.n, self.n, -1)[self.near[0], self.near[1]]

    def normal(self, h, k=1.0):
        """Tangent-space normal of a height in metres, using the true size of each texel."""
        P = self.pos_img[self.near[0], self.near[1]]
        H = self.full(h)[..., 0]
        def grad(ax):
            dp = np.linalg.norm(np.roll(P, -1, ax) - np.roll(P, 1, ax), axis=2)
            dh = np.roll(H, -1, ax) - np.roll(H, 1, ax)
            med = np.median(dp[self.hit][::97])
            ok = (dp > med * .15) & (dp < med * 8)     # not across an island border
            return np.where(ok, dh / np.maximum(dp, 1e-9), 0) * k
        x, y = -grad(1), -grad(0)
        l = np.sqrt(x * x + y * y + 1)
        o = np.stack([x / l, y / l, 1 / l], -1)
        return o[self.near[0], self.near[1]]

    def cavity(self, h, mm):
        """Height against its own blur: dark in the creases, light on the ridges."""
        H = self.full(h)[..., 0]
        P = self.pos_img
        px = np.median(np.linalg.norm(np.roll(P, -1, 1) - P, axis=2)[self.hit][::97])
        return (H - gaussian_filter(H, mm * 1e-3 / px)).ravel()[self.idx]


def write(path, a, q=92, size=None):
    im = Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8))
    if size and size != im.size[0]:
        im = im.resize((size, size), Image.LANCZOS)
    im.save(path, quality=q, method=4)
