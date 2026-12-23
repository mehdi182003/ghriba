"""What Teryel wears besides cloth: woollen belt with its tassels, a necklace of teeth, coral, cloves and finger bones, and her bracelets of plaited hair.

She never had silver of her own: nothing here rings. The two silver bracelets are Ghriba's, separate meshes the game shows once she has stolen them.
One sheet for everything, teryel_parure: eight columns (red, ochre, black and undyed wool, hair, bone, tooth, coral), V along the length.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from atelier import *
from robe_v2 import normales, CACHE as ROBE
from etoffe import Grille, Solveur
from champ import noise as br, cells, ss, mix as peindre, srgb

COL = dict(rouge=0, ocre=1, noir=2, ecru=3, cheveu=4, os=5, dent=6, corail=7); LV = .20                       # metres of cord covered by V 0..1
SIZE["teryel_parure"] = LV
MAT = "teryel_parure"


def planche(n=1024):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); w = n // 8; k = (x // w).astype(int); u = (x % w + .5) / w; v = (n - 1 - y + .5) / n; P = lambda fu, fv, s, o=1: br(np.stack([np.cos(u * 2 * np.pi) * fu, np.sin(u * 2 * np.pi) * fu, v * fv + k * 7.3], -1).reshape(-1, 3).astype(np.float32), 1, s, o).reshape(n, n)
    c = np.zeros((n * n, 3), np.float32); h = np.zeros((n, n), np.float32); r = np.full((n, n), .85, np.float32); K = k.ravel(); A_ = lambda m: m.ravel().astype(np.float32); g1, g2 = P(1.2, 7, 1, 3), P(3, 40, 2, 3)
    tv = (u * 2 + v * 26) % 1; brin = np.sqrt(np.clip(1 - (2 * tv - 1) ** 2, 0, 1)); fib = P(9, 60, 3, 2)                                                       # two-ply wool: twist and fibres
    for i, t in ((0, (.120, .017, .013)), (1, (.170, .085, .024)), (2, (.016, .013, .013)), (3, (.250, .205, .140))):
        m = K == i; q = np.tile(np.array(t, np.float32), (m.sum(), 1)) * (.55 + .5 * A_(brin)[m] + .18 * A_(fib)[m])[:, None]; peindre(q, ss(A_(g1)[m] + .4 * A_(g2)[m], -.1, .8) * .65, (.034, .024, .017)); c[m] = q
    m = k < 4; h[m] = (brin * .0007 + fib * .00012)[m]
    tr = (v * 22 + np.abs(u * 2 - 1) * .9) % 1; meche = np.sqrt(np.clip(1 - (2 * tr - 1) ** 2, 0, 1)); fil = br(np.stack([u * 34 + v * 60, v * 5 + np.abs(u - .5) * 3, k * 1.0], -1).reshape(-1, 3), 1, 5, 2).reshape(n, n); m = K == 4          # plaited hair, greasy
    q = np.tile(np.array((.030, .024, .021), np.float32), (m.sum(), 1)); peindre(q, ss(A_(fil)[m], .25, .8) * .7, (.20, .18, .155)); q *= (.45 + .6 * A_(meche)[m])[:, None]; c[m] = q; m = k == 4; h[m] = (meche * .0006 + fil * .00015)[m]; r[m] = .48
    m = K == 5; q = np.tile(np.array((.42, .335, .215), np.float32), (m.sum(), 1)); peindre(q, ss(A_(g1)[m] + .5 * A_(g2)[m], -.2, .9) * .7, (.20, .125, .065)); peindre(q, ss(np.abs(A_(P(4, 16, 6, 2))[m]), .0, .07) * -1 + 1, (.10, .060, .032)); f1, _, _ = cells(np.stack([u * 14, v * 90, k * 1.0], -1).reshape(-1, 3).astype(np.float32), 1, 7); peindre(q, (1 - ss(f1[m], .10, .24)) * .8, (.07, .043, .026)); c[m] = q; m = k == 5; h[m] = (g2 * .0002)[m]; r[m] = .55
    m = K == 6; t = A_(v)[m]; q = np.tile(np.array((.50, .40, .235), np.float32), (m.sum(), 1)); peindre(q, 1 - ss(t, .40, .56), (.34, .235, .125)); peindre(q, np.exp(-((t - .50) / .05) ** 2) * .85, (.085, .046, .024)); peindre(q, ss(A_(g2)[m] + A_(g1)[m] * .5, .1, .8) * .6, (.16, .085, .040)); peindre(q, ss(t, .93, 1) * .7, (.12, .07, .04)); c[m] = q; m = k == 6; h[m] = (g2 * .0001)[m]; r[m] = np.where(v > .5, .28, .6)[m]
    m = K == 7; q = np.tile(np.array((.33, .040, .022), np.float32), (m.sum(), 1)); peindre(q, ss(A_(g1)[m], -.2, .8) * .6, (.17, .022, .016)); f1, _, _ = cells(np.stack([u * 9, v * 60, k * 1.0], -1).reshape(-1, 3).astype(np.float32), 1, 9); peindre(q, (1 - ss(f1[m], .08, .2)) * .8, (.05, .012, .009)); c[m] = q; r[k == 7] = .34
    peindre(c, ss(A_(P(1.5, 12, 11, 4)), .25, .8) * .45 * (K != 4), (.030, .020, .014)); from make_textures import normal_from_height, ao_from_height; from PIL import Image
    im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); p = os.path.join(TEX, MAT); im(srgb(c).reshape(n, n, 3)).save(p + "_albedo.webp", quality=92, method=4); im(normal_from_height(h, LV, 1.0) * .5 + .5).save(p + "_normal.webp", quality=93, method=4); im(np.stack([ao_from_height(h, LV, 1.0), r, r * 0], -1)).save(p + "_orm.webp", quality=90, method=4); print("ok", MAT)


def colonne(o, nom, tours=1, v0=0.0, libre=None):
    """Moves the UVs of a part into one column of the sheet. tube() gives U in metres round the section; here U is brought back to 0..1."""
    l = o.data.uv_layers.active.data; uv = np.empty(len(l) * 2, np.float32); l.foreach_get("uv", uv); uv = uv.reshape(-1, 2); u, v = (uv[:, 0], uv[:, 1]) if libre is None else libre(uv); a, b = u.min(), u.max(); u = (u - a) / max(b - a, 1e-9); uv = np.stack([(COL[nom] + .02 + .96 * u) / 8, v + v0], 1); l.foreach_set("uv", uv.astype(np.float32).ravel()); return o


def brin(path, r, nom, seg=7, v0=0.0, cap=True):
    """Cord along a dense path: section wrapped once in its column, V along the length."""
    p = np.array([tuple(q) for q in path], float); n = len(p); r = np.broadcast_to(np.asarray(r, float), (n,)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / LV + v0; V, F_, uv = [], [], []; T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; x = np.cross(T[0], [.3, .2, 1]); x /= np.linalg.norm(x)
    for i in range(n):
        x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x) + 1e-12; y = np.cross(T[i], x)
        for j in range(seg):
            a = 2 * math.pi * j / seg; V.append(tuple(p[i] + (x * math.cos(a) + y * math.sin(a)) * r[i]))
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg; F_.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j)); uv.append([((COL[nom] + .03 + .94 * q / seg) / 8, s[m]) for q, m in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))])
    if cap:
        for e, m in ((range(seg)[::-1], 0), (range((n - 1) * seg, n * seg), n - 1)):
            F_.append(tuple(e)); uv.append([((COL[nom] + .5) / 8, s[m])] * seg)
    return maille_(V, F_, uv)


def maille_(V, F_, uv):
    from maconnerie import maille
    o = maille("parure", V, F_, [MAT], [0] * len(F_), uv); o["mat"] = MAT; return lisser(o, 70)


# ---------------------------------------------------------------- belt
def ceinture(G, z0=1.066):
    """Six turns of cord drawn tight over the gathers, a knot on her left hip and long ends with tassels."""
    from robe_v2 import TAILLE
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    rg = np.random.default_rng(6); th = np.linspace(-np.pi, np.pi, 200, endpoint=False); d = np.c_[np.sin(th), -np.cos(th)]; out = []
    def rayon(z, e):
        r = np.full(200, .36)
        for _ in range(140):
            r = r - .7 * np.clip(G(np.c_[d[:, 0] * r, .03 + d[:, 1] * r, z]) - e, -.01, .02)
        return gaussian_filter1d(maximum_filter1d(r, 11, mode="wrap"), 4, mode="wrap")
    noms = ("rouge", "noir", "rouge", "ocre", "rouge", "ecru"); th0 = .62; pts_noeud = []
    for i, nom in enumerate(noms):
        z = z0 - .0205 + .0082 * i + .0030 * np.sin(th * 2 + i * 1.7) + .0022 * np.sin(th * 5 + i * 2.9) + .010 * np.exp(-((th - th0) / .16) ** 2) * (2.5 - i) / 3.2; ray = rayon(z, .0042); p = np.c_[d[:, 0] * ray, .03 + d[:, 1] * ray, z]; k = int(np.argmin(np.abs(th - th0))); p = np.roll(p, -k, 0); p = np.vstack([p, p[:1]]); out.append(brin(p[::2] if len(p) % 2 else p, .0040, nom, 7, rg.random(), False)); pts_noeud.append(p[0])
    c = np.mean(pts_noeud, 0); n = np.array([math.sin(th0), -math.cos(th0), 0]); t = np.array([math.cos(th0), math.sin(th0), 0]); up = np.array([0, 0, 1.0]); c = c + n * .006
    for a, nom, k in ((0.5, "rouge", 1.0), (-.5, "noir", .9), (1.57, "ocre", .8)):                                                                          # the knot: three fat loops
        q = np.linspace(0, 2 * np.pi, 22); ax = t * math.cos(a) + up * math.sin(a); ay = -t * math.sin(a) + up * math.cos(a); out.append(brin([c + ax * .015 * k * math.cos(u) + ay * .0085 * k * math.sin(u) + n * (.004 + .005 * math.cos(2 * u + a)) for u in q], .0045, nom, 7, rg.random(), False))
    for i, (nom, L, da) in enumerate((("rouge", .33, -.10), ("noir", .27, .06), ("ocre", .39, .17), ("rouge", .22, .26))):                                      # the ends hang on the fouta
        S = tomber(c + n * .008 + t * da * .05, L, da, G, rg); out.append(brin(S, .0040, nom, 7, rg.random(), False)); out += gland(S[-1], S[-1] - S[-4], ("rouge", "ocre", "noir", "rouge")[i], rg, G)
    return out


def tomber(p, L, da, G, rg, n=26):
    """A cord let go from p: falls by itself on the cloth."""
    s = np.linspace(0, L, n); x = p + np.c_[s * (.30 * math.cos(.6) + da * .5), s * -.45, -s * .8]; E = np.c_[np.arange(n - 1), np.arange(1, n)]; B = np.c_[np.arange(n - 2), np.arange(2, n)]; e = L / (n - 1); w = np.ones(n); w[:2] = 0; S = Solveur(x, np.vstack([E, B]), np.r_[np.full(n - 1, e), np.full(n - 2, 2 * e)], np.r_[np.full(n - 1, 1e-8), np.full(n - 2, 4e-3)], w=w)
    for i in range(2200):
        S.pas(1 / 700, G, .0050, .5, frein=.997)
    return S.x


def gland(p, d, nom, rg, G=None, r=.0085, L=.050):
    """Tassel: bound head and a skirt of loose yarns."""
    d = d / np.linalg.norm(d); d = d * .3 + np.array([0, 0, -1.0]) * .7; d /= np.linalg.norm(d); a = np.cross(d, [1, .2, .1]); a /= np.linalg.norm(a); b = np.cross(d, a); out = [brin([p + d * t * .018 for t in np.linspace(-.1, 1, 6)], [r * .45, r * .85, r, r * .92, r * .72, r * .55], nom, 9, rg.random()), brin([p + d * .0165 + (a * math.cos(u) + b * math.sin(u)) * r * .62 + d * u * .0004 for u in np.linspace(0, 4 * math.pi, 26)], .0011, "ecru" if nom != "ecru" else "rouge", 4, 0, False)]
    for i in range(16):
        u = i * 2.4; q = math.sqrt((i + .5) / 16); l = L * rg.uniform(.75, 1.05); s = np.linspace(0, 1, 5); w = (a * math.cos(u) + b * math.sin(u)); x = np.array([p + d * (.015 + l * t) + w * r * q * (.55 + .75 * t) + rg.normal(0, .0012, 3) * t for t in s])
        if G is not None:
            for _ in range(3):
                g = G(x); gr = np.stack([G(x + e) - G(x - e) for e in np.eye(3) * .003], 1); gr /= np.linalg.norm(gr, axis=1, keepdims=True) + 1e-9; x += gr * np.maximum(.0022 - g, 0)[:, None]
        out.append(brin(x, [.0016, .0018, .0018, .0016, .0009], nom, 4, rg.random(), False))
    return out


# ---------------------------------------------------------------- necklace
def dent_(genre):
    """Human tooth, local: root up +Z, biting edge down; about 20 mm. V 0 at the root tip, 1 at the edge."""
    def f(x, y, z):
        t = np.clip((z + .009) / .020, 0, 1); 
        if genre == "molaire":
            r = np.interp(z, [-.0092, -.0075, -.003, .001, .004, .010], [.0040, .0050, .0050, .0040, .0036, .0010]); a = np.sqrt((x / 1.05) ** 2 + (y / .95) ** 2) - r; f_ = np.maximum(a, -.0082 - z + .0011 * np.cos(x * 900) * np.cos(y * 900)); d1 = np.sqrt((x - .0024 - z * .10) ** 2 + (y * .8) ** 2) - np.interp(z, [0, .011], [.0024, .0007]); d2 = np.sqrt((x + .0024 + z * .10) ** 2 + (y * .8) ** 2) - np.interp(z, [0, .011], [.0024, .0007]); rac = np.maximum(np.minimum(d1, d2), z - .0112); return np.minimum(np.maximum(f_, z - .0016), np.maximum(rac, -z - .002))
        if genre == "canine":
            r = np.interp(z, [-.0100, -.0075, -.003, .000, .012], [.0004, .0024, .0037, .0030, .0009]); return np.maximum(np.maximum(np.sqrt(x * x + (y * .9) ** 2) - r, z - .0128), -z - .0100)
        rx = np.interp(z, [-.0092, -.008, -.003, .0005, .010], [.0040, .0042, .0036, .0026, .0008]); ry = np.interp(z, [-.0092, -.006, -.002, .0005, .010], [.0007, .0016, .0032, .0028, .0008]); return np.maximum(np.maximum((np.sqrt((x / rx) ** 2 + (y / ry) ** 2) - 1) * np.minimum(rx, ry) * .8, z - .0108), -z - .0090)
    o = solide(f, (-.0065, -.0065, -.0105), (.0065, .0065, .0135), .00055, MAT, 260, "dent"); v = np.array([q.co for q in o.data.vertices]); l = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        for i in p.loop_indices:
            q = v[o.data.loops[i].vertex_index]; l.data[i].uv = ((COL["dent"] + .5 + .42 * q[0] / .0065) / 8, 1 - np.clip((q[2] + .0098) / .0235, .01, .99))
    o["mat"] = MAT; return o


def phalange():
    """Finger bone, local: along Z, 34 mm, wide base, waist, two knuckles at the tip."""
    s = np.linspace(-1, 1, 11); V, F_, uv = [], [], []; n = 10
    for i, t in enumerate(s):
        rx = .0036 + .0032 * max(0, -t) ** 3 + .0022 * max(0, t) ** 4 - (.0030 if abs(t) == 1 else 0); ry = .0030 + .0026 * max(0, -t) ** 3 + .0012 * max(0, t) ** 4 - (.0024 if abs(t) == 1 else 0)
        for j in range(n):
            a = 2 * math.pi * j / n; V.append((math.cos(a) * rx * (1 + .25 * max(0, t) ** 3 * abs(math.cos(a))), math.sin(a) * ry + .0012 * (1 - t * t), t * .017))
    for i in range(len(s) - 1):
        for j in range(n):
            k = (j + 1) % n; F_.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); uv.append([((COL["os"] + .04 + .92 * q / n) / 8, m * .034 / 10 / LV) for q, m in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))])
    F_ += [tuple(range(n))[::-1], tuple(range((len(s) - 1) * n, len(s) * n))]; uv += [[((COL["os"] + .5) / 8, 0)] * n, [((COL["os"] + .5) / 8, .17)] * n]; return maille_(V, F_, uv)


def collier(G, L=.80):
    """A thread let fall round the neck, then what hangs from it."""
    n = 170; a = np.linspace(-np.pi, np.pi, n, endpoint=False); x = np.c_[np.sin(a) * .098, -.045 - np.cos(a) * .118 , 1.690 - .02 * np.cos(a)]; e = L / n; i = np.arange(n); E = np.c_[i, (i + 1) % n]; B = np.c_[i, (i + 3) % n]; S = Solveur(x, np.vstack([E, B]), np.r_[np.full(n, e), np.full(n, 3 * e)], np.r_[np.full(n, 1e-9), np.full(n, 3e-3)])
    for k in range(3200):
        S.pas(1 / 800, G, .0040, .16, frein=.9965)
    x = S.x; x = x - (np.roll(x, 1, 0) + np.roll(x, -1, 0) - 2 * x) * 0; bas = int(np.argmin(x[:, 2])); x = np.roll(x, n // 2 - bas, 0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([x, x[:1]]), axis=0), axis=1))]; lp = np.vstack([x, x[:1]]); out = [brin(lp, .0010, "noir", 5, 0, False)]; m = s[n // 2]; rg = np.random.default_rng(12)
    def lieu_(t):
        p = np.array([np.interp(t, s, lp[:, k]) for k in range(3)]); q = np.array([np.interp(t + .004, s, lp[:, k]) for k in range(3)]); g = np.array([(G((p + d)[None]) - G((p - d)[None]))[0] for d in np.eye(3) * .006]); g /= np.linalg.norm(g) + 1e-9; t_ = q - p; t_ -= g * (t_ @ g); t_ /= np.linalg.norm(t_); b = np.cross(g, t_); b = b if b[2] > 0 else -b; return p, t_, b, g
    def pend(o, t, h, rz=0.0, decal=.0015, k=1.0):                                                                                                       # hangs head up from the thread, lying on the cloth
        p, t_, b, g = lieu_(t); M = Matrix([[*(np.cross(b, g)), 0], [*g, 0], [*b, 0], [0, 0, 0, 1]]).transposed(); c = p - b * h + g * decal; q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.data.transform(Matrix.Translation(Vector(c)) @ M @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rg.normal(0, .16), 4, "Y") @ Matrix.Scale(k, 4)); q["mat"] = MAT; q["room"] = o["room"]; q["uv"] = 1; return q
    modeles = {g: dent_(g) for g in ("molaire", "canine", "incisive")}; ph = phalange(); suite = ["os", "molaire", "corail", "canine", "clou", "incisive", "corail", "clou", "molaire", "canine", "corail", "clou", "incisive", "clou", "corail", "molaire", "clou", "clou", "corail", "canine", "clou", "clou", "corail"]; t = 0.0
    for sens in (1, -1):
        t = .006 if sens > 0 else .012
        for j, g in enumerate(suite if sens > 0 else suite[1:] + ["clou"]):
            if g == "corail":
                l = rg.uniform(.009, .014); q = [lieu_(m + sens * (t + l * u)) for u in np.linspace(0, 1, 5)]; out.append(brin([k[0] + k[3] * .001 for k in q], np.array([.0024, .0032, .0030, .0033, .0025]) * rg.uniform(.9, 1.15), "corail", 8, rg.random())); t += l + .0015
            elif g == "clou":
                p, t_, b, gn = lieu_(m + sens * (t + .003)); d = -b + t_ * rg.normal(0, .3) + gn * .15; d /= np.linalg.norm(d); out.append(brin([p + gn * .001 + d * .012 * u for u in (-.1, .3, .62, .72, .86, 1.0)], [.0008, .0010, .0014, .0026, .0024, .0008], "noir", 6, rg.random())); t += .0052
            elif g == "os":
                out.append(pend(ph, m, .017, 0, .0035)); t += .010
            else:
                out.append(pend(modeles[g], m + sens * (t + .0042), .0065, rg.uniform(-.6, .6), .0030, rg.uniform(.92, 1.1))); t += .0098
    for i, dt in enumerate((.115, -.120)):
        out.append(pend(ph, m + dt, .015, .5 + i, .0035, .86))
    for o in [*modeles.values(), ph]:
        bpy.data.objects.remove(o)
    return out


# ---------------------------------------------------------------- wrists
def anneau(P, a, b, t, e):
    """Closed curve round a limb (points P) at the fraction t of the segment a-b."""
    ax = (b - a) / np.linalg.norm(b - a); c = a + (b - a) * t; k = np.abs((P - c) @ ax) < .006; q = P[k] - c; q = q - (q @ ax)[:, None] * ax; u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(ax, u); th = np.arctan2(q @ w, q @ u); r = np.linalg.norm(q, axis=1); T = np.linspace(-np.pi, np.pi, 48, endpoint=False); R = np.array([r[np.abs((th - s + np.pi) % (2 * np.pi) - np.pi) < .30].max() for s in T]); from scipy.ndimage import gaussian_filter1d
    R = gaussian_filter1d(R, 1.2, mode="wrap") + e; return c, ax, u, w, T, R


def tresse_poignet(P, a, b, t, graine):
    """Bracelet plaited from hair, a red thread through it, knotted, one small bone caught in the knot."""
    c, ax, u, w, T, R = anneau(P, a, b, t, .0024); rg = np.random.default_rng(graine); n = 132; th = np.linspace(-np.pi, np.pi, n); r = np.interp(th, np.r_[T, np.pi], np.r_[R, R[0]]); inc = .10 * np.sin(th + graine); out = []
    for k in range(3):
        g = th * 9 + k * 2 * np.pi / 3; lat = np.sin(g) * .0031; rad = np.sin(2 * g) * .0013; out.append(brin([c + (u * math.cos(s) + w * math.sin(s)) * (q + d_) + ax * (l_ + .010 * i_) for s, q, d_, l_, i_ in zip(th, r, rad, lat, inc)], .0021, "cheveu" if k else "rouge", 6, rg.random(), False))
    s = graine * 1.3; q = np.interp((s + np.pi) % (2 * np.pi) - np.pi, np.r_[T, np.pi], np.r_[R, R[0]]); p = c + (u * math.cos(s) + w * math.sin(s)) * (q + .002); nn = u * math.cos(s) + w * math.sin(s); out.append(brin([p + nn * .0015 + ax * z for z in np.linspace(-.005, .005, 5)], [.002, .0042, .0046, .0042, .002], "cheveu", 7, .3))
    for k in range(7):                                                               # loose ends of the plait
        d = np.array([0, 0, -1.0]) * .8 + nn * rg.uniform(.05, .35) + np.cross(ax, nn) * rg.normal(0, .3); l = rg.uniform(.02, .045); out.append(brin([p + nn * .003 + d * l * v + rg.normal(0, .001, 3) * v for v in np.linspace(0, 1, 5)], [.0011, .0010, .0009, .0007, .0003], "cheveu" if k % 3 else "rouge", 4, rg.random(), False))
    return out


def grille_vetue(corps_G, x, T, lo=(-.42, -.34, .55), hi=(.42, .36, 1.76), h=.005):
    """Distance grid of what the jewels rest on: body and clothes."""
    N = normales(x.astype(np.float64), T); g = Grille.maillage([(x, N, .0008)], lo, hi, h); D = g.D; ax = [np.arange(D.shape[k]) * h + lo[k] for k in range(3)]; Q = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3); from scipy.ndimage import gaussian_filter; return Grille(gaussian_filter(np.minimum(D, corps_G(Q).reshape(D.shape)), .6), lo, h)


if __name__ == "__main__":
    planche()
