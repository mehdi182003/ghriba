"""The burnous of the house: a wide cape of white wool with its hood, let fall for real from a hook against a wall, closed on the chest by rows of silk braid.

Local frame: X along the wall, -Y into the room, Z up; the hook is above (0, 0), the wall at y = mur.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from formes import *
from mathutils import Vector, Matrix
from bl import *
from drapes import tomber, garder, drape, longueurs, laisses
from textures_objets import TAILLE
from textures_tissus import TAILLE_M

SIZE.update({k: TAILLE_M[k] for k in ("laine_burnous", "soie_burnous")})

A = np.array; PI = math.pi


def tour(*a, **k):
    o = lathe(*a, **k); me = o.data; c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if sum((p.center - c).dot(p.normal) * p.area for p in me.polygons) < 0:
        me.flip_normals()
    boxuv(o); return o


def chute(zc=1.985, bas=.480, debout=0.0, mur=.080, graine=1, tourne=0.0, epaules=1.0, long_=2.2, v=3):
    """zc: height of the hook. debout: 0 the hood hangs empty from its point, 1 it stands as on a head. Returns the grid, first index along the hem, second from the point of the hood down."""
    from scipy.interpolate import PchipInterpolator as Q
    nu, nv = 250, 170; H = zc - bas; t = A([0, .010, .045, .11, .19, .275, .345, .42, .56, .84, H]); u = np.linspace(-1, 1, nu)
    rx = A([.004, .020, .062, .098, .108, .092, .122, .212, .262, .285, .310]) * (1 + 0 * t); ry = A([.004, .022, .060, .085, .096, .084, .080, .088, .100, .112, .125]); rx[7:] *= epaules; e = A([0, 0, 0, 0, .01, .03, .08, .16, .27, .38, .46])          # half width, half depth, extra cloth in the folds
    s = np.r_[0, np.cumsum(np.hypot(np.diff(t), np.diff((rx + ry) / 2)))]; q = np.linspace(0, s[-1], nv); h, rx, ry, e = (Q(s, k)(q) for k in (t, rx, ry, e)); r = np.random.default_rng(graine); ph = r.uniform(0, 2 * PI, 6)
    ouv = np.clip(np.minimum((h - .055) / .06, (.315 - h) / .07), 0, 1); ouv = ouv * ouv * (3 - 2 * ouv); am = PI * (1.012 - .27 * ouv); a = u[:, None] * am[None]
    n = 12; pl = np.sin(a * n + ph[0] + .9 * np.sin(a * 2 + ph[1]) + .6 * np.sin(h * 3 + ph[2])[None]) + .35 * np.sin(a * 23 + ph[3]); amp = e * .115; k = 2.3; c, s_ = np.cos(a), np.sin(a); f = (np.abs(c) ** k + np.abs(s_) ** k) ** (-1 / k)
    d = amp[None] * pl; X = np.stack([s_ * f * (rx[None] + d), -.012 * np.clip(h / .1, 0, 1)[None] + c * f * (ry[None] + d * .8), np.broadcast_to(zc - h, a.shape)], 2); X[..., 1] -= np.clip(h / .4, 0, 1)[None] * .015; X[..., 1] = np.minimum(X[..., 1], mur - .010); X[: nu // 2, :, 1] -= .006 * (np.abs(u[: nu // 2, None]) > .93)
    if tourne:                                                                  # the point of the hood leans aside
        X[..., 0] += tourne * np.clip(1 - h / .12, 0, 1)[None] ** 2
    C = [((0, mur + 60, bas - 2), (0, mur + 60, zc + 2), 60, 60)]; z = lambda y: zc - y
    if debout:
        C += [((0, -.012, z(.105)), (0, -.016, z(.150)), .074, .080), ((0, .006, z(.20)), (0, .010, z(.29)), .066, .046), ((-.135, .010, z(.395)), (.135, .010, z(.395)), .046, .046), ((-.15, .010, z(.42)), (-.17, .012, z(.80)), .042, .034), ((.15, .010, z(.42)), (.17, .012, z(.80)), .042, .034)]
    else:
        C += [((0, .012, z(.085)), (0, .014, z(.20)), .040, .056), ((0, .018, z(.20)), (0, .018, z(.33)), .056, .038), ((-.125, .018, z(.425)), (.125, .018, z(.405)), .040, .040), ((-.14, .020, z(.43)), (-.195, .026, z(.80)), .038, .026), ((.14, .020, z(.42)), (.195, .026, z(.80)), .038, .026)] + [((s_ * .195, .026, z(.80)), (s_ * .215, .030, bas - .1), .026, .030) for s_ in (-1, 1)]
    I = np.arange(nu * nv).reshape(nu, nv); j = lambda b, c: np.nonzero((h >= b) & (h <= c))[0]; tir = []; haut = I[:, j(0, .011)].ravel(); g, dr = I[0], I[-1]; q = j(.375, .520); m = len(q); w = np.linspace(0, 1, m); y0 = -.094 if debout else -.066
    for b, s2 in ((g, -1), (dr, 1)):                                           # chest sewn together over a hand's breadth
        tir.append((b[q], np.c_[np.full(m, s2 * .0035), y0 - .040 * w, z(.350 + .150 * w)], .10, .70))
    q = j(.105, .265); m = len(q); w = np.linspace(0, 1, m)
    for b, s2 in ((g, -1), (dr, 1)):                                           # the hood kept open
        l = (.052 if debout else .040) * np.sin(PI * (.12 + .80 * w)) + .006; tir.append((b[q], np.c_[s2 * l + (.006 if not debout else 0), (-.096 if debout else -.070) - .018 * w + .02 * np.sin(PI * w) * (0 if debout else 1), z(.085 + .195 * w)], .05, .60))
    return tomber(X, cones=C, tirer=tir, fixes=haut, duree=long_, raide=6e-5, ep=.006, soi=.0085, sous=20, g=6.5, laisse=laisses(X, haut), graine=graine, frein=.995, mu=.6, bavard="burnous")


def ganse(P, mat, a=.0040, b=.0026, pas=.016, n=6, cote=None):
    """Two-strand cord sewn along a line: a flat section that turns on itself."""
    P = [Vector(p) for p in P]; l = np.r_[0, np.cumsum([(q - p).length for p, q in zip(P, P[1:])])]; m = max(2, int(l[-1] / (pas / 5))); Q = [Vector([float(np.interp(s, l, [p[c] for p in P])) for c in range(3)]) for s in np.linspace(0, l[-1], m)]; V, U = [], []; ref = Vector((0, 0, 1)); T = SIZE[mat]
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, m - 1)] - Q[max(i - 1, 0)]).normalized(); x = t.cross(ref if abs(t.z) < .95 else Vector((1, 0, 0))).normalized(); y = t.cross(x); w = i * 2 * PI / 10
        for k in range(n):
            c = 2 * PI * k / n; e, f = a * math.cos(c), b * math.sin(c); V.append(tuple(p + x * (e * math.cos(w) - f * math.sin(w)) + y * (e * math.sin(w) + f * math.cos(w)))); U.append((k / n * 2 * PI * a / T, l[-1] * i / (m - 1) / T))
    return make("ganse", V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))], mat, True, U)


def gland(p, mat, long_=.060, r=.0085, graine=0, n=34):
    """Silk tassel hanging from p: knot, tight neck, threads."""
    q = random.Random(graine); p = Vector(p); o = [tour(arrondi([(0, 0), (r * .55, -.001), (r * .95, -.006), (r * .90, -.012), (r * .55, -.0155), (r * .62, -.0170), (r * .62, -.0195), (0, -.0200)], .0012, 2), mat, 14, tuple(p))]
    for i in range(n):
        a = i * 2.4; k = r * .80 * math.sqrt((i + .5) / n); l = long_ * q.uniform(.80, 1.0); b = p + Vector((math.cos(a) * k * .7, math.sin(a) * k * .7, -.018)); e = q.uniform(.7, 1.6)
        o.append(tube([b, b + Vector((math.cos(a) * k * .5, math.sin(a) * k * .5, -l * .4)), b + Vector((math.cos(a) * k * e, math.sin(a) * k * e, -l * .75)), b + Vector((math.cos(a) * k * e + q.uniform(-.002, .002), math.sin(a) * k * e, -l))], .00085, mat, 4))
    return o


def burnous(tris=11800, laine="laine_burnous", soie="soie_burnous", **k):
    """Everything in the local frame: the wool, the cords of the edges, the braid of the chest, the tassels."""
    x = garder("burnous", chute, **k); zc = k.get("zc", 1.985); nu, nv = x.shape[:2]; o = [drape("burnous", x, laine, SIZE[laine], tris, .0042)]; G, D_ = x[0], x[-1]; H = zc - x[:, :, 2].mean(0)
    for b, s in ((G, 1), (D_, -1)):                                            # cords
        d = x[2] - x[0] if b is G else x[-3] - x[-1]; d = d / np.linalg.norm(d, axis=1)[:, None]; p = b - d * .0015; o.append(ganse(p[4:-2:2].tolist(), soie, pas=.024, n=5))
    i0 = [int(np.argmin(np.abs(b[:, 2] - (zc - .352)) + 9 * (np.abs(H - .40) > .12))) for b in (G, D_)]; i1 = [int(np.argmin(np.abs(b[:, 2] - (zc - .498)) + 9 * (np.abs(H - .45) > .14))) for b in (G, D_)]; nb = 13; r = random.Random(3)
    for m in range(nb):                                                        # chest: thirteen flat braids, close together, each ending in a small knot
        w = m / (nb - 1); a, b = (c[int(round(i0[q] + (i1[q] - i0[q]) * w))] for q, c in enumerate((G, D_))); la = .020 - .007 * abs(w - .5) * 2 + r.uniform(-.0012, .0012); jj = [int(round(i0[q] + (i1[q] - i0[q]) * w)) for q in (0, 1)]; n_ = 3
        ga = x[: 1 + int(la / .009) + 1, jj[0]]; dr = x[-(2 + int(la / .009)):, jj[1]][::-1]; av = A([0, -.0046, 0]); pts = [q + av for q in ga[::-1]] + [(a + b) / 2 + A([0, -.0062, 0])] + [q + av for q in dr]; o.append(ganse([tuple(q) for q in pts], soie, .0033, .0017, .018, 6))
        for q in (pts[0], pts[-1]):
            o.append(tour(arrondi([(0, -.0030), (.0032, -.0010), (.0032, .0010), (0, .0030)], .0014, 1), soie, 7, tuple(q)))
    p = Vector(((G[i1[0]] + D_[i1[1]]) / 2).tolist()) + Vector((0, -.008, -.004)); o += gland(p, soie, .072, .0088, 5); return o, x
