"""Raised decoration of the ikufan, the tall jars of raw clay of a Kabyle house: strips of clay laid on by hand, pressed with the fingertips, and pellets.

Two jars of four faces, drawn once in design metres (2.24 round, 1.12 high) and used twice: by the texture, for the edges and the paint, and by the model, for the relief itself.
"""
import math
import numpy as np

TOUR, HAUT, FACE = 2.24, 1.12, .56
BAS, SOMMET = .300, .905                                      # the two cords that hold the decorated band
SEIN = (.130, .985)                                           # the pairs of breasts on the shoulder: across the face, up


def losange(x, z, a, b):
    return [(x, z - b), (x + a, z), (x, z + b), (x - a, z), (x, z - b)]


def motifs(f):
    """One face: strips (points, half width, height, colour 1 red 2 black) and pellets (x, z, radius). x from the middle of the face."""
    m = (BAS + SOMMET) / 2; L, P = [], []; s = lambda pts, w=.0125, h=.0125, c=1: L.append((pts, w, h, c))
    if f == 0:                                                                  # nested lozenges, the eye of the house
        s(losange(0, m, .215, .262)); s(losange(0, m, .130, .160), .0100, .0105, 2); s([(-.052, m), (.052, m)], .0085, .009, 2); s([(0, m - .064), (0, m + .064)], .0085, .009, 2)
        P += [(i * (.225 - .045 * k), m + j * (.262 - .052 * k * 1.0 - .012), .0105) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)] + [(i * .180, m + j * .250, .0105) for i in (-1, 1) for j in (-1, 1)]
    elif f == 1:                                                                # mountains, three ranges
        for k, c in ((0, 1), (1, 2), (2, 1)):
            s([(x, BAS + .055 + .165 * k + (.130 if i % 2 else 0)) for i, x in enumerate((-.236, -.118, 0, .118, .236))], .0125 if c == 1 else .0105, .0125, c)
        P += [(x, BAS + .055 + .165 * k + .035 + (0 if i % 2 else .055), .0100) for k in range(3) for i, x in enumerate((-.118, 0, .118)) if not (k == 2 and i % 2 == 1)]
    elif f == 2:                                                                # the snake, guardian of the house
        t = np.linspace(0, 1, 46); q = [(float(.140 * math.sin(a * 12.8 + .3) * (1 - .35 * a)), float(BAS + .045 + .440 * a)) for a in t]; s(q, .0165, .0165, 2); x, z = q[-1]; s([(x, z), (x - .012, z + .030)], .0150, .0165, 2); s(losange(x - .018, z + .058, .021, .032), .0110, .0150, 2); P += [(x - .018, z + .058, .0085)]
        P += [(sg * .205, BAS + .070 + .077 * k, .0110) for sg in (-1, 1) for k in range(7)]
    elif f == 3:                                                                # net of lozenges
        for r in (0, 1):
            for sg in (-1, 1):
                s([(x, m - .1375 + .275 * r + sg * (.1175 if i % 2 else 0)) for i, x in enumerate(np.linspace(-.237, .237, 7))], .0110, .0115, 1 if r == 0 else 2)
        P += [(x, m - .1375 + .275 * r, .0125) for r in (0, 1) for x in (-.158, 0, .158)]
    elif f == 4:                                                                # two lozenges, hatched like cloth
        for j, c in ((-1, 1), (1, 2)):
            z = m + j * .143; s(losange(0, z, .200, .130), .0125, .0125, c)
            for k in range(-2, 3):
                w = .200 * (1 - abs(k * .040) / .130) - .030; s([(-w, z + k * .040), (w, z + k * .040)], .0065, .0070, 1)
        P += [(sg * .205, m + d, .0115) for sg in (-1, 1) for d in (-.245, -.03, .03, .245)]
    elif f == 5:                                                                # the pair of fibulas and their chain
        for sg in (-1, 1):
            x = sg * .122; s([(x - .082, BAS + .175), (x + .082, BAS + .175), (x, BAS + .375), (x - .082, BAS + .175)], .0125, .0130, 1); s([(x - .030, BAS + .215), (x + .030, BAS + .215), (x, BAS + .290), (x - .030, BAS + .215)], .0075, .0080, 2)
            s([(x + .036 * math.cos(a), BAS + .425 + .036 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], .0100, .0110, 2); s([(x, BAS + .465), (x + sg * .010, BAS + .565)], .0085, .0090, 1); P += [(x + d, BAS + .150 - .022 * (d == 0), .0085) for d in (-.045, 0, .045)]
        P += [(float(a), float(BAS + .055 + .115 * (a / .122) ** 2), .0090) for a in np.linspace(-.108, .108, 9)]
    elif f == 6:                                                                # ears of barley
        for x, c in ((-.160, 1), (0, 2), (.160, 1)):
            s([(x, BAS + .045), (x, SOMMET - .060)], .0085, .0100, c)
            for k in range(8):
                z = BAS + .105 + .054 * k; s([(x - .052, z + .042), (x, z), (x + .052, z + .042)], .0078, .0092, c)
        P += [(x, BAS + .060 + .080 * k, .0085) for x in (-.080, .080) for k in range(7)]
    else:                                                                       # water running down
        for i, x in enumerate((-.186, -.062, .062, .186)):
            s([(x + (.036 if k % 2 else -.036), BAS + .050 + .063 * k) for k in range(9)], .0110, .0115, 1 if i % 2 == 0 else 2)
        P += [(x, BAS + .080 + .126 * k, .0090) for x in (-.124, 0, .124) for k in range(4)]
    return L, P


def seg(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1); return np.hypot(u - a[0] - dx * t, v - a[1] - dy * t), t


def tracer(n):
    """The whole drawing on n x n texels, two jars one above the other (first rows: the top). Returns height in metres, then masks 0..1: red, black, pellets, cords."""
    H, C = np.zeros((n, n), np.float32), np.zeros((4, n, n), np.float32); px = TOUR / n; r = np.random.default_rng(77); g = r.random((12, 12)).astype(np.float32)
    def tremble(x, y, k):                                                       # the hand is never quite straight
        return .0042 * np.sin(x * 23 + k * 1.7 + 2.1 * np.sin(y * 11 + k)) + .0020 * np.sin(y * 61 + x * 37 + k * 2.9)
    nf, nh = round(FACE / px), round(HAUT / px)
    for f in range(8):
        i0, j0 = (0 if f // 4 else nh), (f % 4) * nf; x, z = np.meshgrid((np.arange(nf) + .5) * px - FACE / 2, HAUT - (np.arange(nh) + .5) * px); X = x + tremble(z, x, f); Z = z + tremble(x, z, f + 9); h = np.zeros_like(x); c = np.zeros((4,) + x.shape); L, P = motifs(f)
        for q, (pts, w, he, col) in enumerate(L):
            d = np.full(x.shape, 9.); s = np.zeros_like(x); l = 0
            for a, b in zip(pts, pts[1:]):
                e, t = seg(X, Z, a, b); k = math.hypot(b[0] - a[0], b[1] - a[1]); m = e < d; d[m] = e[m]; s[m] = l + t[m] * k; l += k
            w_ = w * (1 + .13 * np.sin(s * 47 + q)); p = np.clip(1 - (d / w_) ** 2, 0, 1) ** .62 * he * (.86 + .14 * np.sin(s * 2 * math.pi / .021 + q)); h = np.maximum(h, p); c[col - 1] = np.maximum(c[col - 1], np.clip((w_ * .96 - d) / .0016, 0, 1))
        for q, (a, b, ra) in enumerate(P):
            d = np.hypot((X - a) * (1 + .10 * math.sin(q * 2.3)), Z - b); p = np.sqrt(np.clip(1 - (d / ra) ** 2, 0, 1)) * ra * .80 - .0030 * np.exp(-(d / (ra * .40)) ** 2); h = np.maximum(h, p); c[2] = np.maximum(c[2], np.clip((ra * .95 - d) / .0014, 0, 1))
        for q, zc in enumerate((BAS, SOMMET)):                                  # the cords: rolled clay pinched on the slant
            u = x + f * FACE; o = 2 * math.pi * u / TOUR; Zc = z + .0040 * np.sin(3 * o + zc * 9) + .0022 * np.sin(8 * o + zc * 31); d = np.abs(Zc - zc); p = np.clip(1 - (d / .0185) ** 2, 0, 1) ** .6 * .0165 * (.66 + .34 * np.abs(np.sin((u + (Zc - zc) * .75) * math.pi / .0350)) ** .7); h = np.maximum(h, p); c[3] = np.maximum(c[3], np.clip((.0175 - d) / .0016, 0, 1))
        for sg in (-1, 1):                                                      # ring of small dots round each breast
            for a in np.arange(9) * 2 * math.pi / 9:
                d = np.hypot(X - sg * SEIN[0] - .052 * math.cos(a), Z - SEIN[1] - .046 * math.sin(a)); h = np.maximum(h, -.0024 * np.exp(-(d / .0050) ** 2) + h)
        H[i0:i0 + nh, j0:j0 + nf] = h; C[:, i0:i0 + nh, j0:j0 + nf] = c
    return H, C


if __name__ == "__main__":
    import sys
    from PIL import Image
    H, C = tracer(1024); Image.fromarray((np.clip(H / .018, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1])
