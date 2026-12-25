"""The 23 props of the corridor, remodelled for Unreal. One .glb and one picture per prop.

usage: objets_couloir.py [name ...] [--image] [--res=1200x900] [--spp=96]
       objets_couloir.py --fiche      lists the delivered files in docs/OBJETS_COULOIR.md
Vertices are in corridor space (metres, Z up, corridor along +Y), except porte_ancienne, whose origin is its hinge.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from formes import *
from textures_objets import TAILLE, PORTE, PLANCHES, sculpture


def tour(*a, **k):
    """Turned part with a box projection: no streaks on flat faces. Always right side out, whichever way the profile runs."""
    o = lathe(*a, **k); me = o.data; c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if sum((p.center - c).dot(p.normal) * p.area for p in me.polygons) < 0:
        me.flip_normals()
    boxuv(o); return o


import textures_tissus
from textures_maison import TAILLE_M
SIZE.update(TAILLE); SIZE["laine"] = .27; SIZE.update({k: TAILLE_M[k] for k in ("laine_burnous", "soie_burnous")})
GLB, IMG = os.path.join(ROOT, "game/assets/models/couloir"), os.path.join(ROOT, "media/objets")
OBJETS = {}
R = random.Random(1)
PI = math.pi


def objet(lo, hi, cam, cible=None, lampe=None, haut=False):
    """Limits asked for (2 cm of slack), camera, target and key light of the picture."""
    def deco(f):
        OBJETS[f.__name__] = dict(f=f, lo=lo, hi=hi, cam=cam, cible=cible or tuple((a + b) / 2 for a, b in zip(lo, hi)), lampe=lampe, haut=haut); return f
    return deco


# ------------------------------------------------------------------ water cans
def bidon(mat, style):
    """Twenty-litre can, 26 x 17 x 38 cm plus handle; origin under its centre. style 0: ribbed, 1: cross-stamped."""
    def corps(x, y, z):
        cote = bosse(x, .085, .02) * bosse(z - .19, .125, .02); creux = .0045 * cote                    # sunken panel
        if style == 0:
            creux = creux - cote * .0050 * sum(bosse(z - c, .012, .014) for c in (.105, .162, .219, .276))
        else:
            croix = np.maximum(bosse(x * .78 + (z - .19) * .62, .010, .012), bosse(x * .78 - (z - .19) * .62, .010, .012))
            creux = creux - cote * .0060 * np.maximum(croix, bosse(np.sqrt(x * x + (z - .19) ** 2), .026, .012))
        ventre = .0045 * np.exp(-((z - .13) / .10) ** 2) * bosse(x, .09, .08) + .0016 * bruit(x, y, z, 9)   # swollen by years of water
        d = rbox(x / (1 + .010 * np.exp(-((z - .14) / .12) ** 2)), y * (.083 / (.083 - creux + ventre)), z, (0, 0, .1825), (.127, .083, .1825), .024)
        return np.maximum(d, -z)

    def tout(x, y, z):
        d = corps(x, y, z)
        if style == 0:                                                       # one moulded grip with a finger slot
            g = scut(rbox(x, y, z, (-.030, 0, .372), (.076, .0165, .056), .015), rect2(x + .030, z - .387, (.048, .0165), .0160), .009)
            d = sunion(d, g, .016)
        else:                                                                # three bars, like army cans
            for s in (-1, 0, 1):
                u = s * .050
                b = np.minimum(capsule(x, y, z, (-.085, u, .408), (.030, u, .408), .0105), np.minimum(capsule(x, y, z, (-.085, u, .408), (-.094, u, .355), .0115), capsule(x, y, z, (.030, u, .408), (.039, u, .355), .0115)))
                d = sunion(d, b, .010)
        d = sunion(d, cyl(x, y, z, (.092, 0, .372), .0270, .014, .003), .010)                # collar of the neck
        return sunion(d, np.maximum(np.abs(y) - .0011, d - .0010), .0012)                    # parting line of the mould

    o = [solide(tout, (-.135, -.095, 0), (.135, .095, .43), .0016, mat, 19000, "bidon")]
    cap = tour(arrondi([(.0205, -.002), (.0215, 0), (.0215, .024), (.0185, .027), (0, .0265)], [0, .001, .003, .003, 0], 3), mat, 96, (.092, 0, .388), name="bouchon")
    for v in cap.data.vertices:                                              # knurled skirt
        a, r = math.atan2(v.co.y, v.co.x - .092), math.hypot(v.co.x - .092, v.co.y)
        if r > .0195 and v.co.z < .411:
            k = 1 + .035 * max(0, math.cos(a * 24)); v.co.x, v.co.y = .092 + (v.co.x - .092) * k, v.co.y * k
    o.append(cap)
    o.append(tube([(.092 + .0245 * math.cos(a), .0245 * math.sin(a), .3895) for a in np.linspace(0, 2 * PI, 33)], .0022, mat, 6, cap=False))
    o.append(tube(spline([(.068, .004, .390), (.052, .010, .396), (.046, .012, .384), (.050, .010, .372)], 5), .0024, mat, 6, flat=.5))      # strap of the cap
    return o


@objet((.57, 4.43, 0), (.87, 4.67, .45), (.10, 3.62, .66))
def bidon_bleu():
    return poser(bidon("plastique_bleu_use", 0), (.72, 4.55, 0), .3)


@objet((.55, 4.84, 0), (.85, 5.06, .45), (.00, 4.10, .66))
def bidon_gris():
    return poser(bidon("plastique_gris_use", 1), (.70, 4.95, 0), -.2)


# ------------------------------------------------------------------ slippers
class Babouche:
    """One right belgha, cut and sewn the way it is made: sole, one-piece vamp, back quarter trodden flat, bound edges. Toe towards +Y."""
    L = .264
    # along the foot, from heel (0) to toe (1): inner edge, outer edge of the sole, height of the instep above it
    T = (.14, .26, .40, .52, .62, .70, .78, .86, .93, .98, 1.0)
    INT = (-.0310, -.0296, -.0302, -.0345, -.0388, -.0394, -.0350, -.0258, -.0150, -.0066, -.0036)
    EXT = (.0310, .0312, .0340, .0378, .0400, .0386, .0328, .0230, .0118, .0030, .0000)
    HT = ((.30, .030), (.42, .0415), (.52, .0455), (.60, .0425), (.70, .0345), (.80, .0250), (.89, .0170), (.95, .0115), (.985, .0070), (1.0, .0030))
    ES, ZI = .0052, .0068                                                       # sole thickness, top of the insole

    def __init__(s, use, graine):
        from scipy.interpolate import PchipInterpolator as Pc
        s.use, s.k = use, graine; s.fi, s.fe, s.fh = Pc(s.T, s.INT), Pc(s.T, s.EXT), Pc(*zip(*s.HT))

    def bords(s, t):
        """Inner and outer edge at t; the heel is half an ellipse."""
        t = np.asarray(t, float); r = np.sqrt(np.clip(1 - ((.14 - np.minimum(t, .14)) / .14) ** 2, 0, 1)); q = np.clip(t, .14, 1); return s.fi(q) * r, s.fe(q) * r

    def leve(s, t):
        return .0165 * np.clip((np.asarray(t, float) - .74) / .26, 0, 1) ** 1.9                    # curl of the toe

    def y(s, t):
        return (np.asarray(t, float) - .5) * s.L

    def trace(s, n, retrait=0.0, bout=1.0):
        """Outline of the sole, both edges at the same n stations from heel to toe, moved inwards by `retrait`."""
        t = (.5 - .5 * np.cos(np.linspace(0, PI, n))) * bout; a, b = s.bords(t); g, d = np.stack([a, s.y(t)], 1), np.stack([b, s.y(t)], 1); P = np.concatenate([d, g[::-1][1:-1]]); m = len(P)
        e = np.roll(P, -1, 0) - np.roll(P, 1, 0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); P = P - np.stack([e[:, 1], -e[:, 0]], 1) * retrait
        return P[:n], np.concatenate([P[:1], P[n:][::-1], P[n - 1:n]]), t

    def plaque(s, retrait, z0, z1, mat, bis, n=44, ondule=0.0):
        """A layer of leather cut to the outline, edges rounded, bent with the toe."""
        V, F_ = [], []; R_ = [(bis, z0), (0, z0 + bis), (0, z1 - bis), (bis, z1)]; k = 2 * n - 2
        for r, z in R_:
            d, g, t = s.trace(n, retrait + r); P = np.concatenate([d, g[::-1][1:-1]]); tt = np.concatenate([t, t[::-1][1:-1]])
            V += [(x, y, z + float(s.leve(q)) + ondule * noise.noise(Vector((x * 40, y * 30, s.k)))) for (x, y), q in zip(P, tt)]
        for a in range(3):
            F_ += [(a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i) for i in range(k)]
        for a, sens in ((0, -1), (3, 1)):
            for i in range(n - 1):
                q = [a * k + i, a * k + i + 1] + ([a * k + (k - i - 1) % k] if i + 1 < n - 1 else []) + ([a * k + (k - i) % k] if i else []); F_.append(tuple(q[::sens]))
        o = make("semelle", V, F_, mat); boxuv(o); return lisser(o, 40)

    # ---- vamp: a: across, -1 inner edge .. 1 outer edge, over the instep; v: 0 mouth .. 1 toe
    def gorge(s, a):
        return .355 + .180 * np.cos(a * PI / 2) ** .85

    def empeigne(s, a, v, ep=0.0):
        """Point of the vamp; ep lifts it off the surface."""
        t = s.gorge(a) + (1 - s.gorge(a)) * v; g, d = s.bords(t); g, d = g + .0022, d - .0022; d = np.maximum(d, g + .0002); c, w = (g + d) / 2, (d - g) / 2; h = s.fh(np.clip(t, .30, 1)); n = 2.25; th = a * PI / 2
        S, C = np.sin(th), np.cos(th); X = np.sign(S) * np.abs(S) ** (2 / n); Z = np.abs(C) ** (2 / n)
        u = s.use; pli = 0                                                         # creases where the toes bend, deeper towards the inside
        for tc, p, l in ((.605, .8, .0125), (.655, 1.0, .0110), (.708, .9, .0120), (.757, .5, .0100)):
            q = (t - tc - .030 * (a - .10) ** 2 - .010 * np.sin(a * 5 + tc * 40 + s.k)) / l * .62; pli = pli + p * (np.exp(-q * q) - .55 * np.exp(-(q - 1.7) ** 2))
        pli = pli * np.clip(1.15 - np.abs(a + .08) ** 2.2 * 1.6, 0, 1)
        mou = bruit(a * .9 + s.k, v * 2.2, 0 * v + s.k * .7, 1.7); fin = bruit(a * 2 + s.k, v * 6, 0 * v, 2.6, 1)
        off = -.0027 * u * pli + (.0024 * u * mou + .0005 * fin) * np.clip(1.2 - v, 0, 1) - .0062 * u * np.exp(-((t - .57) / .09) ** 2 - ((a + .25) / .42) ** 2)      # and the instep has sunk
        off = off * np.clip((1 - v) / .12, 0, 1) + ep; levre = .0016 * np.exp(-(v / .05) ** 2)       # the lip opens a little
        x = c + X * (w + (off + levre) * .9) + .0018 * np.sign(S) * np.sin(2 * np.abs(th)) * np.minimum(1, w / .02); z = s.ES - .0004 + s.leve(t) + Z * np.maximum(h + off + levre, .0006)
        return np.stack([x, s.y(t) - .0025 * np.exp(-(v / .10) ** 2) * Z * .4, z], -1)

    # ---- back quarter, folded inwards under the heel of whoever wore it. a: 0 inner side .. 1 outer side round the heel; v: 0 sole .. 1 free edge
    def quartier(s, a, v, ep=0.0):
        n = 200; tm = .50; ang = np.linspace(-1, 1, 2 * n + 1); t = tm * (1 - np.cos(np.abs(ang) * PI / 2)); g, d = s.bords(t); X = np.where(ang < 0, g, d); Y = s.y(t); l = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; l /= l[-1]
        bx, by = np.interp(a, l, X), np.interp(a, l, Y); e = 1e-3; tx, ty = np.interp(a + e, l, X) - np.interp(a - e, l, X), np.interp(a + e, l, Y) - np.interp(a - e, l, Y); m = np.maximum(np.hypot(tx, ty), 1e-9); nx, ny = -ty / m, tx / m      # inwards
        u = a * 2 - 1; cote = np.abs(u) ** 2.6; bas = np.abs(u) ** 6                 # the sides stand, the back lies flat
        fx = np.sin(u * PI / 2) * (.0245 + .004 * cote) + .0010 + .0015 * np.sin(a * 9 + s.k); fy = s.y(.235 + .205 * np.abs(u) ** 3.0 + .010 * np.sin(a * 7 + s.k * 2) * (1 - cote))                             # free edge
        q = np.clip(v / .30, 0, 1); w = np.clip((v - .30) / .70, 0, 1); H = .0075 + .0085 * cote + .0012 * np.sin(a * 23 + s.k) * (1 - cote)
        rx, ry = bx + nx * (.0021 + .0030 * bas + .0058 * (1 - np.cos(q * PI)) / 2 * (1 - .55 * bas) - .0012 * np.sin(q * PI)), by + ny * (.0021 + .0030 * bas + .0058 * (1 - np.cos(q * PI)) / 2 * (1 - .55 * bas) - .0012 * np.sin(q * PI)); rz = s.ES - .0004 + H * np.sin(q * PI * .56) / math.sin(PI * .5) * 1.0
        h0 = s.ES - .0004 + H * math.sin(PI * .56); m2 = np.clip((np.abs(u) - .52) / .30, 0, 1); m2 = m2 * m2 * (3 - 2 * m2); re = .0021 + .0030 * bas + .0058 * (1 - .55 * bas) + .0022      # at the sides the leather still stands: one plain band
        fx, fy = fx + (bx + nx * re - fx) * m2, fy + (by + ny * re - fy) * m2; z1 = (s.ZI + .0010) * (1 - m2) + (h0 - .0012) * m2; f = w * w * (3 - 2 * w) * .35 + w * .65; r0 = h0
        ride = (.0011 * np.sin(a * 41 + 3 * np.sin(a * 9 + s.k)) + .0008 * bruit(a * 5 + s.k, v * 2, 0 * v, 2.2)) * np.sin(np.clip(w, 0, 1) * PI) ** .7 * (1 - m2)              # puckers fanning from the heel
        x, y = np.where(v < .30, rx, rx + (fx - rx) * f), np.where(v < .30, ry, ry + (fy - ry) * f); z = np.where(v < .30, rz, z1 + (r0 - z1) * np.exp(-(w / .22) ** 1.5) + np.maximum(ride, -.0006))
        return np.stack([x, y, z + ep], -1)

    def nappe(s, f, nu, nv, a0, a1, mat, ep, vs=None, taille=.3, plat=None):
        """Grid of leather from a surface f(a, v), given its thickness inwards."""
        A = np.linspace(a0, a1, nu + 1); W = np.linspace(0, 1, nv + 1) if vs is None else np.asarray(vs); P = np.stack([f(np.full(len(W), a), W) for a in A])
        du = np.concatenate([np.zeros((1, len(W))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); du = du - du[nu // 2]; dv = np.concatenate([np.zeros((nu + 1, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
        m = len(W); F_ = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(nu) for j in range(m - 1)]
        o = make("cuir", P.reshape(-1, 3), F_, mat, True, [(p / taille + s.k * .13, q / taille + s.k * .29) for p, q in zip(du.ravel(), dv.ravel())])
        if plat is not None:                                                       # lying flat from row `plat` on: seen from above, the turned-up rim unrolled outwards
            Q = P[:, :, :2].copy(); n = P[:, plat, :2] - P[:, 0, :2]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
            for j_ in range(plat):
                Q[:, j_] = P[:, plat, :2] - n * (dv[:, plat] - dv[:, j_])[:, None]
            Q = Q.reshape(-1, 2) / taille + s.k * .31; lay = o.data.uv_layers.active
            for lp in o.data.loops:
                lay.data[lp.index].uv = Q[lp.vertex_index]
        md = o.modifiers.new("s", "SOLIDIFY"); md.thickness, md.offset, md.use_even_offset = ep, -1, False; apply(o); o["uv"] = 1; return lisser(o, 65)

    def points(s, f, n, pas, l=.0030, r=.00048, h=.0002):
        """Saddle stitch along a curve f(u): short waxed threads, each diving at both ends."""
        P = f(np.linspace(0, 1, n)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = []
        at = lambda q: np.array([np.interp(q, d, P[:, i]) for i in range(3)])
        for i in range(int(d[-1] / pas)):
            c = (i + .5) * pas; a, m, b = at(c - l / 2), at(c), at(c + l / 2); o.append((a, m, b))
        V, F_ = [], []
        for a, m, b in o:
            t = (b - a) / max(np.linalg.norm(b - a), 1e-9); k = len(V); up = m - (a + b) / 2; up = np.array((0, 0, 1.)) if np.linalg.norm(up) < 1e-5 else up / np.linalg.norm(up); up = up - t * (up @ t); up /= max(np.linalg.norm(up), 1e-9); c = np.cross(t, up)
            V += [a] + [m + (up * math.cos(g) + c * math.sin(g)) * r for g in (0, PI / 2, PI, 3 * PI / 2)] + [b]
            F_ += [(k, k + 1 + (j + 1) % 4, k + 1 + j) for j in range(4)] + [(k + 5, k + 1 + j, k + 1 + (j + 1) % 4) for j in range(4)]
        q = make("couture", V, F_, "paille", True); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); boxuv(q); return q

    def faire(s):
        o = [s.plaque(0, 0, s.ES, "cuir_brut", .0011, ondule=0), s.plaque(.0034, s.ES - .0004, s.ZI, "cuir_brut", .0006, 40)]
        vs = np.r_[0, .012, .03, .055, np.linspace(.09, .16, 3), np.linspace(.185, .66, 27), np.linspace(.70, .90, 5), .935, .965, .985, 1]; o.append(s.nappe(s.empeigne, 44, 0, -1, 1, "cuir_use", .0019, vs))
        o.append(s.nappe(s.quartier, 44, 0, 0, 1, "cuir_use", .0016, np.r_[0, .07, .14, .20, .25, .30, .36, .43, .52, .63, .75, .87, .96, 1], plat=5))
        A = np.linspace(-.985, .985, 46); o.append(tube([Vector(p) for p in s.empeigne(A, 0 * A, -.0008)], .00145, "cuir_use", 7, wob=.00016))                                # bound edges
        B = np.linspace(.02, .98, 40); o.append(tube([Vector(p) for p in s.quartier(B, 0 * B + 1, -.0008)], .00125, "cuir_use", 6))
        for v in (.030, .052):
            o.append(s.points(lambda u, v=v: s.empeigne(u * 1.84 - .92, 0 * u + v, .0002), 200, .0043))
        for k in (0, 1):                                                         # welt stitches on the lip of the sole
            t0 = np.linspace(.012, .965, 220); q = s.trace(220, .0011)[k]; tt = s.trace(220)[2]; o.append(s.points(lambda u, q=q: np.stack([np.interp(u, np.linspace(0, 1, 220), q[:, 0]), np.interp(u, np.linspace(0, 1, 220), q[:, 1]), s.ES + .0002 + s.leve(np.interp(u, np.linspace(0, 1, 220), tt))], -1), 400, .0056, .0036, .00052))
        return o


def gauche(objs):
    """Mirrors a right shoe."""
    for q in objs:
        if not q.get("uv"):
            boxuv(q)
        q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals()
    return objs


@objet((-.86, 5.15, 0), (-.58, 5.45, .07), (-.93, 4.97, .36), (-.725, 5.305, .015))
def babouches_cuir():
    a = poser(Babouche(.80, 1.0).faire(), (.050, .010, 0), -.10); b = poser(gauche(Babouche(1.0, 4.0).faire()), (-.052, -.006, 0), .13)
    return poser(a + b, (-.72, 5.3, 0), .5)


def qabqab(cote):
    """Hammam clog: one block of wood on two carved heels, leather strap nailed across the instep. Toe towards +Y."""
    L = .245
    def bois(x, y, z):
        t = (y + L / 2) / L; u = x + cote * .004 * np.sin(np.clip(t, 0, 1) * PI)
        w = .040 * np.clip(1 - (np.abs(2 * t - 1.0)) ** 5.5, 0, 1) ** .5 * (1 - .14 * np.exp(-((t - .40) / .14) ** 2))
        plan = np.maximum(np.abs(u) - w, (np.abs(2 * t - 1) - 1) * L / 2)
        haut = .040 + .0035 * np.cos((t - .5) * 5.0) * -1 - .0022 * np.exp(-((t - .20) / .10) ** 2 - (u / .022) ** 2) - .0018 * np.exp(-((t - .74) / .11) ** 2 - (u / .026) ** 2)     # hollowed by the foot
        dalle = np.maximum(np.maximum(plan, z - haut), .0225 + .004 * np.cos((t - .5) * 5.0) - z)
        pieds = 1e3
        for c in (.21, .76):
            pieds = np.minimum(pieds, np.maximum(np.maximum(np.abs(t - c) * L - .0135 - .28 * np.maximum(z - .006, 0), np.abs(u) - w * .93), np.maximum(-z, z - .034)))
        d = sunion(dalle, pieds, .008) + .0004 * bruit(x * 3, y * .5, z * 3, 90)
        return d + .0016 * np.maximum(0, 1 - np.abs(z - haut + .009) / .0016) * 0
    o = [solide(bois, (-.045, -L / 2, 0), (.045, L / 2, .048), .0011, "bois_vieux", 7000, "socque")]
    n, m, V, U = 22, 6, [], []
    for i in range(n + 1):
        a = PI * i / n; x = -math.cos(a) * (.0425 - .001 * math.sin(a)); z = .030 + .037 * math.sin(a) ** .62
        for j in range(m + 1):
            q = j / m - .5; V.append((x - cote * .004, .036 + q * (.046 - .010 * math.sin(a)) + .004 * math.cos(a) * cote, z - .004 * (2 * q) ** 2 * math.sin(a))); U.append((i / n * .13 / .3, q * .046 / .3))
    s = make("bride", V, [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)], "cuir_use", True, U)
    k = s.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = .0030, 0; apply(s); bevel(s, .0008, 2, 50); s["uv"] = 1; o.append(s)
    for sx in (-1, 1):
        for y in (.022, .036, .050):
            o += vis((sx * .0438 - cote * .004, y + sx * -.004 * cote, .033), (sx, 0, 0), .0032, "fer_rouille", y * 90)[:1]
    return o


@objet((-.84, 3.45, 0), (-.56, 3.75, .07), (.02, 3.02, .62))
def babouches_bois():
    a = poser(qabqab(1), (.052, .006, 0), .06); b = poser(qabqab(-1), (-.054, -.010, 0), -.13)
    return poser(a + b, (-.70, 3.6, 0), 2.6)


# ------------------------------------------------------------------ console, telephone, covered mirror
def pied_tourne(h, mat="bois_verni"):
    """Turned table leg, square block on top. Origin at the floor."""
    p = [(0, 0), (.013, 0), (.0165, .010), (.0165, .020), (.0115, .032), (.0125, .10), (.0190, .34), (.0215, .44), (.0205, .475), (.0135, .490), (.0215, .500), (.0215, .508), (.0140, .518), (.0185, .532), (.0220, .548), (0, .548)]
    return [lathe(arrondi([(r, z / .55 * (h - .16)) for r, z in p], [0, .003, .004, .004, .006, .1, .1, .02, .006, .004, .003, .003, .004, .008, .001, 0], 2), mat, 18, name="pied"), box((.044, .044, .165), (0, 0, h - .0825), mat, bev=.0025)]


def console(cy):
    xa, xb, L = .595, .930, .930; cx, W = (xa + xb) / 2, xb - xa; o = []; m = "bois_verni"; e = .020
    haut = [(0, 0), (e - .010, 0), (e - .003, -.0025), (e, -.009), (e - .003, -.014), (e - .009, -.017), (e - .009, -.022), (0, -.022)]
    o += poser(cadre(W - 2 * e, L - 2 * e, arrondi(haut, .003, 3), m) + [box((W - 2 * e + .001, L - 2 * e + .001, .0218), (0, 0, -.0110), m, bev=0)], (cx, cy, .815))
    for sx in (-1, 1):
        for sy in (-1, 1):
            o += poser(pied_tourne(.793), (cx + sx * (W / 2 - .042), cy + sy * (L / 2 - .050), 0))
    zc, hc = .793 - .050, .100
    for sy in (-1, 1):
        o.append(box((W - .125, .018, hc), (cx, cy + sy * (L / 2 - .046), zc), m, bev=.002))
    o.append(box((.018, L - .14, hc), (cx + W / 2 - .040, cy, zc), m, bev=.002))
    xf = cx - W / 2 + .038                                                    # front rail, with a drawer
    for sy in (-1, 1):
        o.append(box((.018, .205, hc), (xf, cy + sy * .2935, zc), m, bev=.002))
    o += [box((.018, .39, .012), (xf, cy, zc + .044), m, bev=.0015), box((.018, .39, .012), (xf, cy, zc - .044), m, bev=.0015), box((.012, .384, .073), (xf - .001, cy + .001, zc), m, (0, 0, .006), .003)]
    o += poser(cadre(.352, .042, arrondi([(0, 0), (.001, .003), (.005, .004), (.008, .001), (.009, 0)], .0015, 2), m), M=Matrix.Translation((xf - .0085, cy + .001, zc)) @ Matrix.Rotation(.006, 4, "Z") @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    o.append(tour(arrondi([(.0115, 0), (.0115, .002), (.0045, .005), (.0045, .012), (.0115, .018), (.0125, .023), (.009, .027), (0, .028)], [0, .001, .002, .003, .004, .003, .004, 0], 3), "laiton", 24, (xf - .008, cy, zc), (0, -PI / 2, 0), "bouton"))
    o.append(cyl_(.0032, .002, (xf - .0085, cy, zc + .026), "noir"))
    for sy in (-1, 1):                                                        # stretchers
        o.append(tube([(cx - W / 2 + .045, cy + sy * (L / 2 - .050), .155), (cx, cy + sy * (L / 2 - .050), .155), (cx + W / 2 - .045, cy + sy * (L / 2 - .050), .155)], [.0085, .0115, .0085], m, 12))
    o.append(tube([(cx, cy - L / 2 + .055, .155), (cx, cy, .155), (cx, cy + L / 2 - .055, .155)], [.0085, .013, .0085], m, 12))
    return o


def cyl_(r, h, loc, mat, axe=(-1, 0, 0), seg=16, e=.0004):
    q = Vector(axe).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return poser([tour(arrondi([(r, 0), (r, h), (0, h)], [0, e, 0], 2), mat, seg)], M=Matrix.Translation(Vector(loc)) @ q)[0]


def telephone():
    """French-pattern dial telephone, handset lifted. Front towards -Y, origin under its centre."""
    pente, z0 = math.radians(17.5), .046
    n = (0, -math.sin(pente), math.cos(pente))                                # normal of the dial face
    def plan(y, z):
        return (y + .100) * n[1] + (z - z0) * n[2]

    def corps(x, y, z):
        w = 1 + .9 * np.maximum(z, 0)                                         # sides lean inwards
        d = sinter(rbox(x * w, y, z, (0, 0, .044), (.0960, .1000, .0440), .014), plan(y, z), .010)
        for s in (-1, 1):                                                     # cradle: two pairs of horns
            f = rbox(x, y, z, (s * .060, .062, .082), (.0085, .034, .0235), .007)
            f = scut(f, np.sqrt((y - .062) ** 2 + (z - .108) ** 2) - .0195, .004); d = sunion(d, f, .010)
        d = scut(d, np.maximum(np.sqrt(x ** 2 + ((y - yc) / n[2]) ** 2) - .0500, -(plan(y, z) + .0032)), .0016)      # well of the dial
        d = scut(d, rbox(x, y, z, (0, .062, .092), (.030, .019, .006), .004), .003)
        return np.maximum(d, .004 - z)
    yc = -.030; zc = z0 + (yc + .100) * math.tan(pente)
    o = [solide(corps, (-.098, -.102, 0), (.098, .102, .108), .0011, "bakelite", 8000, "telephone")]
    o.append(box((.172, .180, .006), (0, 0, .0035), "noir", bev=.0015))
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(cyl_(.008, .003, (sx * .074, sy * .078, .003), "noir", (0, 0, -1)))
        o.append(cyl_(.0048, .0105, (sx * .016, .062, .084), "email_jauni", (0, 0, 1), 16, .0015))
    # dial: numbered plate, wheel with ten finger holes, label, finger stop
    M = Matrix.Translation((0, yc, zc)) @ Matrix.Rotation(pente, 4, "X"); k = []
    k.append(tour(arrondi([(.0490, -.0045), (.0490, .0006), (.0, .0006)], [0, .0006, 0], 2), "email_jauni", 64, name="plaque"))
    trous = [(math.cos(a) * .0345, math.sin(a) * .0345) for a in [math.radians(62 + 29.5 * i) for i in range(10)]]
    k += poser([plaque([rond(0, 0, .0445, 60)] + [rond(a, b, .0068, 17) for a, b in trous], .0026, .0008, "bakelite", "roue")], (0, 0, .0030))
    k.append(tour(arrondi([(.0205, .0040), (.0205, .0060), (0, .0060)], [0, .0012, 0], 3), "bakelite", 48, name="moyeu"))
    k.append(tour(arrondi([(.0165, .0060), (.0165, .0068), (0, .0068)], [0, .0003, 0], 2), "email_jauni", 32, name="etiquette"))
    for (a, b), c in zip(trous, "1234567890"):
        k.append(lettrage(c, .0060, .0003, "noir", Matrix.Translation((a, b, .0008)), .19))
    k += [lettrage("البريد والمواصلات", .0034, .0002, "noir", Matrix.Translation((0, .0050, .0070)), .66, .0262), lettrage("P.T.T.", .0042, .0002, "noir", Matrix.Translation((0, -.0030, .0070)), .18), lettrage("024 17", .0024, .0002, "noir", Matrix.Translation((0, -.0100, .0070)))]
    k.append(tube(spline([(.0485, -.004, .0005), (.0480, -.004, .0065), (.0400, -.0045, .0078), (.0325, -.0050, .0066)], 5), [.0022] * 10 + [.0019] * 5 + [.0014], "laiton", 8))
    poser(k, M=M)
    return o + k


def combine():
    """Handset lying on its two cups. Long axis X, origin on the table."""
    def f(x, y, z):
        d = 1e3
        pts = [(-.080, 0, .034), (-.062, 0, .0455), (-.032, 0, .0520), (0, 0, .0540), (.032, 0, .0520), (.062, 0, .0455), (.080, 0, .034)]
        for a, b in zip(pts, pts[1:]):
            d = np.minimum(d, capsule(x, y * .86, z, a, b, .0118))
        d = sunion(d, d + .0005, .004)
        for s in (-1, 1):
            u, v = (x - s * .082) * math.cos(.20 * s) + (z - .014) * math.sin(.20 * s), -(x - s * .082) * math.sin(.20 * s) + (z - .014) * math.cos(.20 * s)
            c = sunion(cyl(u, y, v, (0, 0, .000), .0285, .0085, .004), cyl(u, y, v, (0, 0, .012), .0215, .011, .007), .008)
            d = sunion(d, scut(c, np.abs(np.sqrt(u * u + y * y) - .0290) + np.abs(v - .0065) - .0012, .0006), .010)
        return d
    return poser([solide(f, (-.118, -.032, -.006), (.118, .032, .070), .0011, "bakelite", 5500, "combine")], (0, 0, .0010))


VOILE = dict(nu=208, nv=146, larg=1.62, ls=.228, bas=.900, v=3)      # sheet over the mirror: points, width, cloth above the string, below it


def plis(L, C, lmin, lmax, r, plats=0.0):
    """Pleats that take a length L of cloth into a length C: for each point of the cloth, where it stands along C and how far it bulges out. plats: share of the stretches left flat between the bunches."""
    W = []
    while sum(W) < L:
        W.append(r.uniform(lmin, lmax))
    W = np.array(W) * L / sum(W); k = C / L * (1 + .35 * np.array([r.uniform(-1, 1) for _ in W])); k *= C / (k * W).sum(); lisse_ = np.array([r.random() < plats for _ in W])
    if lisse_.any() and not lisse_.all() and .985 * W[lisse_].sum() + .22 * W[~lisse_].sum() < C:
        k[lisse_] = .985; k[~lisse_] *= (C - .985 * W[lisse_].sum()) / (k * W)[~lisse_].sum()
    S_, A, O = [0.0], [0.0], [0.0]; q = np.linspace(0, 1, 41)[1:]
    for w, e in zip(W, k):
        c = w * e; a, b = 0.0, w; f = r.uniform(-.10, .10)
        for _ in range(30):                                                    # how high a bulge uses up the cloth
            h = (a + b) / 2; x = c * (q + f * np.sin(2 * PI * q)); y = h * np.sin(PI * q) ** 2; l = np.hypot(np.diff(np.r_[0, x]), np.diff(np.r_[0, y])).sum(); a, b = (h, b) if l < w else (a, h)
        S_ += list(S_[-1] + np.cumsum(np.hypot(np.diff(np.r_[0, x]), np.diff(np.r_[0, y])))); A += list(A[-1] + x); O += list(y)
    return np.array(S_) / S_[-1], np.array(A), np.array(O)


def chute_voile(nu, nv, larg, ls, bas, graine=5, v=1):
    """The sheet over the mirror (y counted from its middle): nailed along the top, gathered by the string, its corners flopping over it, the rest falling in deep folds."""
    from drapes import tomber, laisses
    from etoffe import Grille
    r = random.Random(graine); s = np.linspace(-larg / 2, larg / 2, nu); js = round(ls / (ls + bas) * (nv - 1)); pente = .050 * s / (larg / 2); l = np.where(np.arange(nv)[None] <= js, np.arange(nv)[None] / js * ls, ls + (np.arange(nv)[None] - js) / (nv - 1 - js) * (bas + pente[:, None])); xa, ya, zs, zt = .8775, .2895, 1.800, 1.9610
    def contour(c, o, evase=0.0):
        """Round the frame: c from the middle of the front, o outwards."""
        d = ya + evase; f = np.abs(c) - (d - .012); sg = np.sign(c); a = np.clip(f / .012, 0, PI / 2); y = np.where(f < 0, c, sg * (d - .012 + .012 * np.sin(a))); x = np.where(f < 0, xa, xa + .012 * (1 - np.cos(a)) + np.clip(f - .012 * PI / 2, 0, None)); nx = np.where(f < 0, -1.0, -np.cos(a)); ny = np.where(f < 0, 0.0, sg * np.sin(a)); return np.stack([np.minimum(x + nx * o, .944), y + ny * o], -1)
    def section(devant, lmin, lmax, evase, cote=(.05, .10), plats=0.0):
        """Cloth to spare in front, the rest bunched on the sides."""
        T_, C_, O_ = [], [], []; dm = ya + evase; bords = [(-larg / 2, -devant, -dm - .052, -dm), (-devant, devant, -dm, dm), (devant, larg / 2, dm, dm + .052)]
        for (a, b, c, d), (m, n) in zip(bords, (cote, (lmin, lmax), cote)):
            t, p, o = plis(b - a, d - c, m, n, r, plats if a == -devant else 0); T_.append(a + t * (b - a)); C_.append(c + p); O_.append(o)
        T_, C_, O_ = (np.concatenate(q) for q in (T_, C_, O_)); return contour(np.interp(s, T_, C_), np.interp(s, T_, O_), evase)
    lien = section(.46, .028, .105, 0.0, plats=.42); pied = section(.58, .16, .34, .070, (.14, .22)); X = np.zeros((nu, nv, 3)); q = np.abs(s); so = np.sign(s); haut = np.stack([np.full(nu, .905), np.where(q < .284, s, so * (.284 + (q - .284) * .45)), zt + np.clip(q - .284, 0, None) * .86], -1)
    for j in range(nv):
        if j <= js:
            lj = j / js * ls; k = min(1, max(0, (lj - .050) / (ls - .050))); base = haut.copy(); base[:, 0] = .944 - min(lj, .058); X[:, j] = base * (1 - k) + np.concatenate([lien, np.full((nu, 1), zs)], 1) * k; X[:, j, 0] -= .010 * math.sin(PI * k)
        else:
            d = l[:, j] - ls; k = np.clip(d / .34, 0, 1); k = k * k * (3 - 2 * k); X[:, j, :2] = lien * (1 - k)[:, None] + pied * k[:, None]; X[:, j, 2] = zs - d
    I = np.arange(nu * nv).reshape(nu, nv); jt = int(.056 / ls * js); T_ = np.concatenate([I[q < .272][:, :jt + 1].ravel(), I[:, js - 1:js + 2].ravel()]); Rp = np.dstack([np.broadcast_to(s[:, None], (nu, nv)), -np.broadcast_to(l, (nu, nv))]); X[:, js - 1, 2] += .006; X[:, js + 1, 2] -= .001
    h = .007; lo = np.array((.46, -.50, .76)); n = [int(w / h) for w in (.56, 1.0, 1.42)]; x, y, z = np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing="ij")
    def boite(c, d, e):
        a = [np.abs(w - c[i]) - d[i] / 2 + e for i, w in enumerate((x, y, z))]; return np.sqrt(sum(np.maximum(w, 0) ** 2 for w in a)) + np.minimum(np.maximum(np.maximum(a[0], a[1]), a[2]), 0) - e
    D = np.minimum(np.minimum(boite((.9145, 0, 1.5145), (.067, .568, .882), .010), .949 - x), np.minimum(z - .816, boite((.715, -.235, .86), (.22, .21, .12), .02)))
    Y = np.dstack([Rp, np.zeros((nu, nv))]); i0, j0 = int(np.argmin(np.abs(s - .60))), int(np.argmin(np.abs(l[-1] - (ls + .56)))); croc = I[i0 - 2:i0 + 3, j0 - 2:j0 + 3].ravel(); P0 = np.array((.915, .312, 1.405)); dx = np.stack([np.zeros(25), np.repeat(np.arange(-2, 3), 5) * .0045, -np.tile(np.arange(-2, 3), 5) * .0045], -1)      # one side was lifted once, and stayed caught on the frame
    vent = lambda t: (-5.5 * math.exp(-((t - .75) / .30) ** 2), 1.6 * math.sin(t * 7) * math.exp(-((t - .9) / .45) ** 2), 0)
    return tomber(X, Rp, grille=Grille(D, lo, h), fixes=T_, tirer=[(croc, P0 + dx, .1, .9)], vent=vent, duree=2.8, raide=7e-4, ep=.0035, soi=.0070, sous=16, mu=.5, laisse=laisses(Y, T_, 1.03), graine=graine, bavard="voile")


def voile(cy, zt):
    """The sheet thrown over the mirror, so that nobody looks in. Returns it with the line of its string."""
    from drapes import garder
    x = garder("voile", chute_voile, **VOILE); nu, nv = x.shape[:2]; js = round(VOILE["ls"] / (VOILE["ls"] + VOILE["bas"]) * (nv - 1)); lien = x[:, js].copy(); x = x + np.array((0, cy, 0)); lien[:, 1] += cy
    y = x.copy(); y[1:-1] = y[1:-1] * .5 + (x[2:] + x[:-2]) * .25; x = y.copy(); x[:, 1:-1] = y[:, 1:-1] * .5 + (y[:, 2:] + y[:, :-2]) * .25
    du, dv = np.gradient(x, axis=0), np.gradient(x, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; n = n if n[nu // 2, nv // 2, 0] < 0 else -n; fin_, bas = x[:, -1], np.array((0, 0, -1.0)); ourlet = [fin_ - n[:, -1] * a + bas * b for a, b in ((.0014, .0014), (.0030, .0006), (.0032, -.006), (.0030, -.014))]; x = np.concatenate([x, np.stack(ourlet, 1)], 1); m = x.shape[1]      # the hem, turned in and up
    s = np.linspace(-.5, .5, nu) * VOILE["larg"]; l = np.r_[np.linspace(0, VOILE["ls"] + VOILE["bas"], nv), VOILE["ls"] + VOILE["bas"] + np.array((.002, .004, .010, .018))]; v = make("drap", x.reshape(-1, 3).tolist(), [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(nu - 1) for j in range(m - 1)], "drap", True, [(a / .5 + .37, -b / .5 + .13) for a in s for b in l])
    c = sum((p.normal.x * p.area for p in v.data.polygons))
    if c > 0:
        v.data.flip_normals()
    q_ = v.modifiers.new("s", "SUBSURF"); q_.levels = 1; apply(v); envers = v.copy(); envers.data = v.data.copy(); bpy.context.scene.collection.objects.link(envers); me = envers.data; nn = [q.normal.copy() for q in me.vertices]
    for q, d in zip(me.vertices, nn):
        q.co -= d * .0020
    me.flip_normals()
    for o, tris in ((envers, 4600), (v, 16800)):
        q_ = o.modifiers.new("d", "DECIMATE"); q_.ratio = tris / sum(len(p.vertices) - 2 for p in o.data.polygons); apply(o)
    return lisser(join([v, envers], "drap"), 80), lien


@objet((.59, 2.28, 0), (.96, 3.22, 1.99), (-.86, 1.62, 1.42), (.78, 2.72, .98), haut=True)
def console_miroir_telephone():
    cy = 2.75; o = console(cy); zt = .815
    tel = poser(telephone(), (.708, cy - .235, zt), -PI / 2 - .10); Mc = Matrix.Translation((.700, cy + .175, zt)) @ Matrix.Rotation(PI / 2 + .22, 4, "Z")
    comb = poser(combine(), M=Mc); o += tel + comb
    # coiled cord from the left of the telephone to the mouthpiece, lying on the table
    a = Vector((.690, cy - .140, zt + .016)); b = Mc @ Vector((-.108, 0, .018))
    axe = spline([a, (.662, cy - .112, zt + .009), (.632, cy - .070, zt + .0085), (.640, cy - .012, zt + .0085), (.690, cy + .004, zt + .0085), (.722, cy + .030, zt + .0085), b], 60); H_ = []
    for i, p in enumerate(axe):
        t = (axe[min(i + 1, len(axe) - 1)] - axe[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1))).normalized(); w = u.cross(t); q = i / (len(axe) - 1); r = .0062 * min(1, 14 * min(q, 1 - q)); g = i * 2 * PI / 7.5
        H_.append(p + (u * math.cos(g) + w * math.sin(g)) * r)
    o.append(tube(H_, .0015, "noir", 5))
    o.append(tube(spline([(.806, cy - .245, zt + .010), (.86, cy - .29, zt + .006), (.925, cy - .345, zt + .006), (.9405, cy - .352, zt - .012), (.9415, cy - .355, .60), (.9415, cy - .345, .32)], 8), .0026, "noir", 6))
    o += [box((.020, .052, .052), (.941, cy - .345, .300), "email_jauni", bev=.004)] + vis((.9305, cy - .345, .300), (-1, 0, 0), .0030)
    # mirror, moulded frame, hung a little forward
    prf = arrondi([(0, .004), (.003, .010), (.012, .012), (.018, .020), (.034, .026), (.046, .022), (.050, .012), (.050, -.012)], .0035, 3)
    M = Matrix.Translation((.918, cy, 1.515)) @ Matrix.Rotation(math.radians(-1.6), 4, "Y") @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    o += poser(cadre(.46, .76, prf, "bois_verni") + [box((.462, .762, .003), (0, 0, .003), "miroir", bev=0), box((.55, .85, .008), (0, 0, -.009), "bois_verni", bev=.001)], M=M)
    v, lien = voile(cy, zt); o.append(v)
    # string tied round sheet and mirror: it follows the outline, it never crosses the cloth
    z = 1.800; coupe = lien[:, :2]
    tour_ = ceinture(np.concatenate([coupe, [[.944, cy - .286], [.944, cy + .286]]]), .0018, 120); tour_[:, 0] = np.minimum(tour_[:, 0], .9465)
    B = [Vector((x, y, z + .010 * math.sin((y - cy) * 9) - .012 * (x < .90))) for x, y in tour_]
    for i in range(3):
        B = [(B[k - 1] + B[k] * 2 + B[(k + 1) % len(B)]) / 4 for k in range(len(B))]
    o.append(tube(B + [B[0]], .0021, "fil", 7, cap=False))
    nd = min(B, key=lambda p: p.x + abs(p.y - cy - .06) * .5)
    o += [tour(arrondi([(0, -.006), (.0055, -.004), (.0055, .004), (0, .006)], .003, 3), "fil", 10, nd + Vector((-.003, 0, 0)))]
    for s, l in ((-1, .085), (1, .060)):
        o.append(tube(spline([nd + Vector((-.004, 0, 0)), nd + Vector((-.008, s * .012, -.008)), nd + Vector((-.007, s * .018, -l * .5)), nd + Vector((-.006, s * .014, -l))], 5), .0019, "fil", 6))
    return o


# ------------------------------------------------------------------ hooded cloak
def patere(y, x, z, mat="fer_rouille"):
    """Forged coat hook: plate, long curled arm, short lower arm."""
    o = [box((.004, .026, .075), (x - .002, y, z), mat, bev=.0015)] + vis((x - .004, y, z + .027), (-1, 0, 0), .0036, mat) + vis((x - .004, y, z - .027), (-1, 0, 0), .0036, mat, 1.2)
    o.append(tube(spline([(x - .003, y, z + .005), (x - .030, y, z + .000), (x - .060, y, z + .008), (x - .072, y, z + .034)], 7), [.0062] * 8 + [.0056] * 7 + [.0050] * 6 + [.0046], mat, 10, flat=.8))
    o.append(tour(arrondi([(0, -.0078), (.0078, 0), (0, .0078)], .0060, 5), mat, 14, (x - .0725, y, z + .038)))
    o.append(tube(spline([(x - .003, y, z - .010), (x - .020, y, z - .026), (x - .036, y, z - .024), (x - .042, y, z - .010)], 6), [.0055] * 7 + [.0048] * 6 + [.0042] * 6, mat, 10, flat=.8))
    return o


@objet((.61, 8.55, .46), (1.00, 9.25, 2.02), (-.80, 7.75, 1.50), (.80, 8.9, 1.24), haut=True)
def burnous():
    """Old white burnous, hung by the point of its hood on the middle hook: the wool really falls (burnous.py), and the empty hood still faces the corridor."""
    from burnous import burnous as cape
    cy = 8.9; x = .950; o = [box((.022, .50, .078), (x - .011, cy, 1.978), "bois_verni", bev=.006)]
    o += poser(cadre(.440, .022, arrondi([(0, 0), (.0015, .002), (.004, .002), (.0055, 0)], .001, 2), "bois_verni"), M=Matrix.Translation((x - .0215, cy, 1.978)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    for d in (-.18, 0, .18):
        o += patere(cy + d, x - .022, 1.972)
    c, _ = cape(zc=1.996, bas=.568, mur=.082, graine=1, v=3); M = Matrix(((0, 1, 0, x - .083), (-1, 0, 0, cy), (0, 0, 1, 0), (0, 0, 0, 1))); return o + poser(c, M=M)


# ------------------------------------------------------------------ on the walls
def mur(x, y, z, cote):
    """Local frame of something fixed to a wall: X to the right, Y up, Z into the room. cote: -1 left wall, 1 right wall."""
    return Matrix.Translation((x, y, z)) @ (Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) if cote < 0 else Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def tableau(w, h, y, z, photo, tilt, penche=.018):
    """Family portrait: moulded frame hanging from a nail, leaning a little away from the wall."""
    p = arrondi([(-.005, .0075), (-.004, .0110), (.003, .0125), (.007, .0180), (.0175, .0225), (.0250, .0195), (.0265, .0130), (.0280, .0110), (.0280, -.0040)], .0022, 3)
    o = cadre(w, h, p, "bois_verni") + [box((w + .050, h + .050, .003), (0, 0, -.0025), "bois_verni", bev=.0005)]
    o.append(sheet(lambda u, v: ((u - .5) * w, (v - .5) * h, .0070), 1, 1, photo, "photo"))
    T = Matrix.Rotation(tilt, 4, "Z") @ Matrix.Translation((0, 0, .005)) @ Matrix.Rotation(penche, 4, "X"); poser(o, M=T)
    top = h / 2 + .028; n = Vector((-math.sin(tilt) * (top + .016), top + .016, .004))
    for s in (-1, 1):
        o.append(tube([T @ Vector((s * w * .30, top - .020, -.002)), n + Vector((s * .002, .001, 0))], .0008, "fer_rouille", 5))
    o += poser([cyl_(.0036, .0015, (0, 0, .0085), "fer_rouille", (0, 0, 1), 12), cyl_(.0013, .013, (0, 0, -.004), "fer_rouille", (0, 0, 1), 8)], tuple(n - Vector((0, 0, .004))))
    return poser(o, M=mur(-.9475, y, z, -1))


@objet((-.94, 1.82, 1.39), (-.92, 2.18, 1.85), (.30, 1.62, 1.66), haut=True)
def cadre_1():
    return tableau(.30, .40, 2.0, 1.62, "portrait_femme", .02)


@objet((-.94, 2.46, 1.37), (-.92, 2.78, 1.73), (.30, 2.25, 1.60), haut=True)
def cadre_2():
    return tableau(.24, .30, 2.62, 1.55, "portrait_soeurs", -.05)


@objet((-.94, 6.07, 1.33), (-.92, 6.53, 1.87), (.30, 5.85, 1.66), haut=True)
def cadre_3():
    return tableau(.34, .44, 6.3, 1.6, "portrait_famille", .12)


def torsade(path, r=.0021, pas=.022, mat="noir", n=7):
    """Two strands of old cloth-covered flex, twisted. path: dense polyline."""
    p = [Vector(q) for q in path]; l = np.r_[0, np.cumsum([(b - a).length for a, b in zip(p, p[1:])])]; m = max(8, int(l[-1] / pas * n)); out = []
    q = [Vector([np.interp(t, l, [k[i] for k in p]) for i in range(3)]) for t in np.linspace(0, l[-1], m)]
    for s in (0, PI):
        h = []
        for i, c in enumerate(q):
            t = (q[min(i + 1, m - 1)] - q[max(i - 1, 0)]).normalized(); u = t.cross(Vector((.3, 1, .2))).normalized(); w = t.cross(u); g = i * 2 * PI / n + s
            h.append(c + (u * math.cos(g) + w * math.sin(g)) * r * .95)
        out.append(tube(h, r, mat, 5))
    return out


def suspension(y, chute, mur_y, amp):
    """Ceiling rose, twisted flex, bakelite lamp holder; the feed runs to the left wall on porcelain cleats."""
    H = 2.85; zb = H - chute; o = [tour(arrondi([(.0440, 0), (.0440, -.006), (.0360, -.017), (.0140, -.026), (.0100, -.033), (.0060, -.034), (.0060, 0)], .003, 3), "email_jauni", 40, (0, y, H))]
    for s in (-1, 1):
        o += vis((s * .031, y, H - .0185), (s * .35, 0, -1), .0030)
    v = [Vector((.0035 * math.sin(i * .5) * math.sin(PI * i / 24), y + .003 * math.sin(i * .37) * math.sin(PI * i / 24), H - .032 - (chute - .032 - .024) * i / 24)) for i in range(25)]; o += torsade(v)
    o.append(tour(arrondi([(.0045, .034), (.0075, .032), (.0090, .020), (.0185, .012), (.0205, .004), (.0205, -.010), (.0225, -.012), (.0225, -.018), (.0205, -.020), (.0195, -.043), (.0170, -.043), (.0165, -.028), (0, -.028)], .0018, 2), "bakelite", 36, (0, y, zb)))
    o.append(tour(arrondi([(.0168, -.030), (.0168, -.040), (.0142, -.0455), (0, -.0455)], .002, 2), "laiton", 28, (0, y, zb)))
    a, b = Vector((-.040, y, H - .010)), Vector((-.930, mur_y, H - .016)); L = []
    for i in range(41):
        t = i / 40; L.append(a.lerp(b, t) + Vector((0, .006 * math.sin(t * 5), -amp * abs(math.sin(PI * t * 3)))))
    o += torsade(L, pas=.030, n=6)
    for t in (1 / 3, 2 / 3, .985):
        p = a.lerp(b, t) + Vector((0, .006 * math.sin(t * 5), 0)); o.append(tour(arrondi([(.0085, 0), (.0085, -.006), (.0055, -.009), (.0055, -.012), (.0085, -.015), (.0085, -.020), (0, -.021)], .0018, 2), "email_jauni", 16, (p.x, p.y + .0085, H))); o += vis((p.x, p.y + .0085, H - .021), (0, 0, -1), .0022, "fer_rouille")[:1]
    return o


def verre_ampoule(y, zb, mat):
    p = spline([(0, -.1180), (.0050, -.1175), (.0105, -.1159), (.0205, -.1095), (.0275, -.0985), (.0295, -.0870), (.0268, -.0750), (.0200, -.0630), (.0150, -.0535), (.0135, -.0452)], 5)
    return [lathe([(max(q.x, 0), q.y) for q in p], mat, 40, (0, y, zb), name="ampoule")]


@objet((-.93, 2.55, 2.38), (.05, 2.70, 2.85), (.42, 1.70, 2.12), (-.36, 2.62, 2.62), (.3, 1.6, 2.2))
def fil_ampoule():
    return suspension(2.6, .42, 2.70, .010)


@objet((-.03, 2.57, 2.31), (.03, 2.63, 2.38), (.10, 2.28, 2.30))
def ampoule():
    return verre_ampoule(2.6, 2.43, "ampoule")


@objet((-.93, 8.35, 2.30), (.05, 8.44, 2.85), (.42, 7.50, 2.08), (-.36, 8.4, 2.58), (.3, 7.4, 2.2))
def fil_ampoule_morte():
    return suspension(8.4, .50, 8.415, .016)


@objet((-.03, 8.37, 2.23), (.03, 8.43, 2.30), (.10, 8.08, 2.22))
def ampoule_morte():
    return verre_ampoule(8.4, 2.35, "ampoule_morte")


@objet((.93, .71, 1.21), (.95, .79, 1.29), (.58, .62, 1.30))
def interrupteur_entree():
    def f(x, y, z):                                                        # moulded plate with a well for the rocker
        d = rbox(x, y, z, (0, 0, .003), (.040, .040, .0085), .0045); return np.maximum(scut(d, rbox(x, y, z, (0, 0, .014), (.0135, .0205, .0085), .002), .0010), -z)
    o = [solide(f, (-.041, -.041, 0), (.041, .041, .012), .0008, "email_jauni", 2600, "plaque"), box((.0250, .0390, .0105), (0, 0, .0092), "email_jauni", (math.radians(8), 0, 0), .0022, 3)]
    o += [box((.0275, .0415, .001), (0, 0, .0058), "noir", bev=0)] + vis((0, .0300, .0112), (0, 0, 1), .0028, "laiton", .5) + vis((0, -.0300, .0112), (0, 0, 1), .0028, "laiton", 1.9)
    return poser(o, M=mur(.9495, .75, 1.25, 1) @ Matrix.Rotation(.02, 4, "Z"))


@objet((-.95, 3.58, 1.16), (-.93, 3.66, 2.82), (-.56, 3.22, .98), (-.94, 3.62, 1.66), (-.1, 2.9, 1.5), haut=True)
def interrupteur_salon():
    o = [tour(arrondi([(.0400, 0), (.0400, .006), (.0370, .010), (.0350, .010), (.0330, .0165), (.0230, .0215), (.0100, .0225), (0, .0225)], .0022, 3), "email_jauni", 48),
         tour(arrondi([(.0075, .0220), (.0075, .0265), (.0058, .0275), (0, .0275)], .0008, 2), "laiton", 20), tube(spline([(0, 0, .024), (0, .005, .0290), (0, .0125, .0335)], 4), [.0026, .0026, .0028, .0030, .0033, .0036, .0039, .0040, .0032], "email_jauni", 12)]
    for s in (-1, 1):
        o += vis((s * .0205, 0, .0218), (s * .3, 0, 1), .0026, "laiton", s)
    L = [(.0015 * math.sin(i * .9), .038 + (1.62 - .038) * i / 40, .0042 + .0010 * math.sin(i * 1.7)) for i in range(41)]; o.append(tube(L, .0040, "noir", 8))
    for i in range(6):                                                     # clips
        y = .12 + i * .285; o.append(tube([(-.0085, y, .0010), (-.0046, y, .0050), (-.002, y, .0088), (.002, y, .0088), (.0046, y, .0050), (.0060, y, .0012)], .0011, "fer_rouille", 5)); o += vis((-.0092, y, .0005), (0, 0, 1), .0024, "fer_rouille")[:1]
    return poser(o, M=mur(-.9495, 3.62, 1.2, -1))


@objet((.78, .23, 1.74), (.95, .53, 2.85), (-.35, -.20 + .30, 1.95), (.90, .38, 2.12), haut=True)
def compteur():
    """Electricity meter and its circuit breaker on a board, cables going up into the ceiling."""
    o = [box((.290, .412, .016), (0, 0, .008), "bois_verni", bev=.004)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o += vis((sx * .130, sy * .191, .016), (0, 0, 1), .0036, "fer_rouille", sx + sy * .7)
    ym = .075
    def boite(x, y, z):                                                     # pressed cover with a window, on a black base
        d = rbox(x * (1 + .35 * np.maximum(z - .02, 0)), (y - ym) * (1 + .30 * np.maximum(z - .02, 0)), z, (0, 0, .072), (.0880, .1040, .0560), .020)
        d = scut(d, np.maximum(rect2(x, y - ym - .026, (.0560, .0330), .008), .1130 - z), .0030)
        d = sunion(d, np.maximum(np.abs(rect2(x, y - ym - .026, (.0660, .0430), .013)) - .0022, np.abs(z - .1275) - .0020), .003)
        return d
    o += [solide(boite, (-.090, ym - .106, .014), (.090, ym + .106, .132), .0016, "plastique_gris_use", 7000, "capot"), box((.188, .220, .026), (0, ym, .028), "bakelite", bev=.006, seg=3)]
    zf = .1134; o.append(box((.111, .065, .001), (0, ym + .026, zf), "email_jauni", bev=0))
    o.append(box((.064, .0165, .002), (-.012, ym + .038, zf + .001), "noir", bev=.0004))
    for i, c in enumerate("024173"):
        o += [box((.0088, .0135, .0012), (-.0385 + i * .0106, ym + .038, zf + .0022), "bakelite" if i < 5 else "cuir_use", bev=.0003), texte(c, .0125, .0002, "email_jauni", Matrix.Translation((-.0385 + i * .0106, ym + .038, zf + .0030)))]
    o += [lettrage("KWH", .0062, .0002, "noir", Matrix.Translation((.036, ym + .038, zf + .0007)), .17), lettrage("220 V  15 A  50 HZ", .0040, .0002, "noir", Matrix.Translation((-.020, ym + .0215, zf + .0007)), .16), lettrage("عداد كهربائي", .0056, .0002, "noir", Matrix.Translation((.034, ym + .0215, zf + .0007)), .66, .034), lettrage("كهروغاز", .0074, .0002, "email_bleu" if 0 else "noir", Matrix.Translation((-.026, ym + .0525, zf + .0007)), .78), lettrage("KAHROGAZ", .0042, .0002, "noir", Matrix.Translation((.024, ym + .0520, zf + .0007)), .20)]
    o += [box((.070, .0075, .001), (0, ym + .008, zf + .0006), "noir", bev=0), tour(arrondi([(.034, -.0006), (.034, .0006), (0, .0006)], .0003, 1), "laiton", 48, (0, ym + .008, zf - .0310), (PI / 2, 0, 0))]
    o += [box((.150, .030, .050), (0, ym - .118, .042), "bakelite", bev=.005, seg=3)]
    for s in (-1, 1):
        o += vis((s * .058, ym - .118, .067), (0, 0, 1), .0046, "laiton", s * .8); o.append(tour(arrondi([(0, -.0030), (.0062, -.0024), (.0062, .0024), (0, .0030)], .0014, 2), "fer_rouille", 14, (s * .066, ym - .139, .070), (.3, .2, 0)))       # lead seals
        o.append(tube(spline([(s * .058, ym - .118, .071), (s * .064, ym - .127, .075), (s * .066, ym - .139, .072)], 4), .0006, "laiton", 4))
    yd = -.142
    def disj(x, y, z):
        d = rbox(x, y - yd, z, (0, 0, .044), (.0560, .0480, .0300), .007); d = scut(d, np.maximum(rect2(x - .012, y - yd, (.0200, .0290), .004), .0660 - z), .002)
        return scut(d, np.maximum(np.abs(np.abs(x + .032) - .008) - .0012, .0720 - z) + 0 * y, .0008)
    o += [solide(disj, (-.058, yd - .050, .012), (.058, yd + .050, .076), .0013, "bakelite", 3600, "disjoncteur"), box((.030, .024, .018), (.012, yd + .010, .072), "bakelite", (math.radians(-16), 0, 0), .003, 3), box((.030, .010, .001), (.012, yd - .021, .0668), "email_jauni", bev=0)]
    o.append(texte("0", .0085, .0002, "email_jauni", Matrix.Translation((-.032, yd + .032, .0742))))
    for x, r, dy in ((-.030, .0072, .0), (.006, .0072, .0), (.052, .0056, .0)):                    # feeds going up, strapped to the wall
        top = 2.85 - 1.95; L = spline([(x, ym + .100, .030), (x * 1.02, ym + .135, .030), (x * 1.05, .245, .020), (x, .300, .0085), (x + .004, .55, .0085), (x - .003, .75, .0090), (x, top, .0085)], 6); o.append(tube(L, r, "noir", 10))
    for y in (.33, .60, .83):
        o.append(box((.116, .014, .0016), (.010, y, .0168), "fer_rouille", bev=.0004)); o += vis((-.044, y, .0168), (0, 0, 1), .003, "fer_rouille") + vis((.066, y, .0168), (0, 0, 1), .003, "fer_rouille", 1.1)
        o += [box((.0016, .014, .0170), (-.0475, y, .0085), "fer_rouille", bev=0), box((.0016, .014, .0170), (.0675, y, .0085), "fer_rouille", bev=0)]
    o.append(tube(spline([(-.040, ym - .132, .040), (-.052, -.090, .044), (-.042, -.104, .040)], 5), .0045, "noir", 8)); o.append(tube(spline([(.020, ym - .132, .040), (.030, -.088, .046), (.024, -.104, .040)], 5), .0045, "noir", 8))
    return poser(o, M=mur(.9495, .38, 1.95, 1))


@objet((-.06, 10.94, 2.24), (.06, 10.97, 2.39), (.16, 10.45, 2.16), haut=True)
def fer_a_cheval():
    """Worn horseshoe, points up, fullered groove, seven holes and three square nails."""
    def ligne(a):                                                          # centre line, a from -1 to 1
        t = a * 2.36; return .0445 * math.sin(t) * (1 - .10 * abs(a) ** 6), -.0530 * math.cos(t) + .016 * abs(a) ** 3
    P = np.array([ligne(a) for a in np.linspace(-1, 1, 72)], F); w = np.array([.0118 - .0030 * abs(a) ** 2 for a in np.linspace(-1, 1, 72)], F); trous = [ligne(a) for a in (-.72, -.52, -.32, .32, .46, .60, .74)]
    def f(x, y, z):
        d, larg = np.full(np.broadcast(x, y, z).shape, 9, F), 0
        for (a, b), (c, e), r in zip(P, P[1:], w):
            ex, ey = c - a, e - b; t = np.clip(((x - a) * ex + (y - b) * ey) / (ex * ex + ey * ey), 0, 1); q = np.sqrt((x - a - t * ex) ** 2 + (y - b - t * ey) ** 2); d = np.minimum(d, q - r); larg = d
        plat = np.abs(z - .0045) - .0042 + .0005 * bruit(x, y, z, 70); s = sinter(d, plat, .0022)
        s = scut(s, np.maximum(np.abs(d + .0062) - .0015, .0068 - z), .0010)
        for a, b in trous:
            s = scut(s, np.maximum(np.maximum(np.abs(x - a), np.abs(y - b)) - .0021, -np.abs(z)), .0006)
        return s
    o = [solide(f, (-.062, -.070, 0), (.062, .052, .010), .0008, "fer_rouille", 6000, "fer")]
    for i in (1, 3, 5):
        a, b = trous[i]; o.append(box((.0062, .0062, .0035), (a, b, .0098), "fer_rouille", (.15, .1, i), .0010))
    return poser(o, M=Matrix.Translation((.0, 10.9685, 2.317)) @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(.05, 4, "Z"))


# ------------------------------------------------------------------ ironwork
def volute(c, r, tours, sens, dep, n=44, k=.16):
    """Spiral of the smith, from the outside in. c: centre, dep: starting angle; in the XY plane."""
    return [(c[0] + r * (1 - (1 - k) * t) * math.cos(dep + sens * tours * 2 * PI * t), c[1] + r * (1 - (1 - k) * t) * math.sin(dep + sens * tours * 2 * PI * t), 0) for t in np.linspace(0, 1, n)]


def esse(cx, cy, h, l, s=1):
    """S-scroll: a spiral curled one way at the top, the other way at the bottom, one sweeping stroke between them."""
    r = l * .5; q = h / 2 - r; a = volute((cx, cy + q), r, 1.2, s, 0 if s > 0 else PI, 22)[::-1]; b = volute((cx, cy - q), r, 1.2, s, PI if s > 0 else 0, 22); p0, p1, t = Vector(a[-1]), Vector(b[0]), Vector((0, -2.6 * q, 0)); m = []
    for u in np.linspace(0, 1, 10)[1:-1]:
        m.append(p0 * (2 * u ** 3 - 3 * u * u + 1) + t * (u ** 3 - 2 * u * u + u) + p1 * (3 * u * u - 2 * u ** 3) + t * (u ** 3 - u * u))
    return a + [tuple(v) for v in m] + b


def grille_forgee(w, h, nb, etages, r=.0068, plat=.018):
    """Window grille in XY: bars through flat rails, scrolls between them, collars at the crossings."""
    o = []; ys = np.linspace(-h / 2 + .055, h / 2 - .055, etages)
    for x in np.linspace(-w / 2, w / 2, nb):
        o.append(tube([(x, -h / 2, 0), (x, 0, 0), (x, h / 2, 0)], r, "fer_rouille", 8))
    for y in ys:
        o.append(box((w, plat, .006), (0, y, 0), "fer_rouille", bev=.0012, seg=1))
        for x in np.linspace(-w / 2, w / 2, nb):
            o.append(tour(arrondi([(r * 1.7, -.011), (r * 1.7, .011), (0, .011)], .002, 2), "fer_rouille", 8, (x, y, 0), (PI / 2, 0, 0)))
    pas = w / (nb - 1)
    for i in range(nb - 1):
        x = -w / 2 + pas * (i + .5)
        for a, b in zip(ys, ys[1:]):
            o.append(tube(esse(x, (a + b) / 2, (b - a) - .040, pas * .62, 1 if i % 2 else -1), .0036, "fer_rouille", 5))
    return o


def charniere(z, x, y, sx=1):
    return [tour(arrondi([(0, -.052), (.0085, -.050), (.0085, .050), (0, .052)], .003, 2), "fer_rouille", 14, (x, y, z)), box((.045, .004, .085), (x + sx * .026, y - .004, z), "fer_rouille", bev=.001)]


@objet((-.50, -.08, 0), (.50, .06, 2.12), (.55, 2.75, 1.45), (0, 0, 1.06), (-.8, 1.9, 2.3), haut=True)
def porte_entree():
    """Sheet-steel street door of the eighties: angle-iron frame, pressed panels, barred pane, two bolts."""
    m = "metal_peint"; o = []
    for s in (-1, 1):                                                       # fixed frame
        o += [box((.045, .070, 2.115), (s * .4775, -.040, 1.0575), m, bev=.003), box((.022, .010, 2.07), (s * .448, -.012, 1.035), m, bev=.002)]
    o += [box((.910, .070, .045), (0, -.040, 2.0925), m, bev=.003), box((.885, .010, .022), (0, -.012, 2.060), m, bev=.002)]
    yf = -.022                                                              # leaf, dented by a lifetime of kicks
    F0 = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # XY of the face -> wall plane, looking down the corridor
    trou = (-.285, 1.270, .285, 1.950)
    def tole(x, z):
        c = .0032 * noise.noise(Vector((x * 3.1, z * 3.1, 2))) + .0011 * noise.noise(Vector((x * 9, z * 9, 7))) - .0060 * math.exp(-((x - .13) / .07) ** 2 - ((z - .21) / .05) ** 2) - .0045 * math.exp(-((x + .21) / .05) ** 2 - ((z - .36) / .07) ** 2)
        return yf + c * min(1, min(abs(abs(x) - .436), abs(z - .008), abs(2.05 - z)) / .05)
    nx, nz = 32, 74; xs, zs = np.linspace(-.436, .436, nx + 1), np.linspace(.008, 2.050, nz + 1); V = [(x, tole(x, z), z) for z in zs for x in xs]
    f = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx) if not (trou[0] < (xs[i] + xs[i + 1]) / 2 < trou[2] and trou[1] < (zs[j] + zs[j + 1]) / 2 < trou[3])]
    ye = -.0600; nx, nz = 30, 68; xs, zs = np.linspace(-.436, .436, nx + 1), np.linspace(.008, 2.050, nz + 1); xs[np.abs(xs - trou[0]).argmin()], zs[np.abs(zs - trou[1]).argmin()], xs[np.abs(xs - trou[2]).argmin()], zs[np.abs(zs - trou[3]).argmin()] = trou
    bosse = lambda x, z: ye - .0030 * noise.noise(Vector((x * 2.7, z * 2.7, 11))) * min(1, min(abs(abs(x) - .436), abs(z - .008), abs(2.05 - z)) / .05) + .0070 * math.exp(-((x + .10) / .06) ** 2 - ((z - .13) / .05) ** 2)
    W_ = [(x, bosse(x, z), z) for z in zs for x in xs]; h = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx) if not (trou[0] < (xs[i] + xs[i + 1]) / 2 < trou[2] and trou[1] < (zs[j] + zs[j + 1]) / 2 < trou[3])]
    o += [make("tole", V, f, m, True), make("tole_dehors", W_, h, m, True)]                                         # both skins, the street side dented too
    for (x0, x1), z0, z1 in (((-.436, .436), .006, .014), ((-.436, -.428), .006, 2.05), ((.428, .436), .006, 2.05), ((-.436, .436), 2.042, 2.050)):
        o.append(box((x1 - x0, .038, z1 - z0), ((x0 + x1) / 2, -.041, (z0 + z1) / 2), m, bev=.0015))
    pr = arrondi([(0, 0), (.003, .0060), (.010, .0095), (.018, .0095), (.024, .0050), (.034, .0040), (.038, -.004)], .0025, 3)
    for w, h, z in ((.640, .300, .235), (.640, .400, .680)):                   # pressed panels with a diamond point
        o += poser(cadre(w, h, pr, m), M=Matrix.Translation((0, yf, z)) @ F0)
        q = arrondi([(-.090, .0190), (-.050, .0130), (-.018, .0035), (-.012, .0)], .004, 3)[::1]
        o += poser(cadre(w, h, q, m) + [box((w - .18 + .001, h - .18 + .001, .002), (0, 0, .0180), m, bev=0)], M=Matrix.Translation((0, yf, z)) @ F0)
    W, H_ = trou[2] - trou[0], trou[3] - trou[1]; zc = (trou[1] + trou[3]) / 2
    o += poser(cadre(W, H_, [(0, -.030)] + pr, m), M=Matrix.Translation((0, yf, zc)) @ F0); o.append(box((W + .02, .005, H_ + .02), (0, yf - .026, zc), "verre", bev=0))
    o += poser(grille_forgee(W - .030, H_, 5, 3, .0062, .016), M=Matrix.Translation((0, yf - .006, zc)) @ F0)
    # handle side is on the right when looking at the door from the corridor (-x)
    xh = -.392; o.append(box((.046, .0050, .230), (xh, yf + .0020, 1.045), "laiton", bev=.0015, seg=3)); o += vis((xh, yf + .0045, 1.146), (0, 1, 0), .0036) + vis((xh, yf + .0045, .944), (0, 1, 0), .0036, a=1.4)
    o += [tour(arrondi([(.0125, 0), (.0125, .006), (.0090, .010), (.0080, .040), (0, .041)], .0025, 3), "laiton", 20, (xh, yf + .004, 1.085), (-PI / 2, 0, 0)), tube(spline([(xh, .026, 1.085), (xh + .012, .031, 1.086), (xh + .055, .032, 1.084), (xh + .100, .031, 1.080), (xh + .118, .030, 1.083)], 5), [.0085] * 6 + [.0078] * 9 + [.0088] * 5 + [.0070], "laiton", 12, flat=.8)]
    o += [tour(arrondi([(.0085, 0), (.0085, .0022), (0, .0022)], .0006, 2), "laiton", 18, (xh, yf + .0045, 1.000), (-PI / 2, 0, 0)), box((.0030, .0006, .0110), (xh, yf + .0070, .997), "noir", bev=0), cyl_(.0026, .0005, (xh, yf + .0067, 1.0035), "noir", (0, 1, 0), 10)]
    for z, ouvert in ((1.985, 0), (.075, 1)):                                    # shoot bolts
        o += [box((.150, .004, .044), (-.352, yf + .0025, z), "fer_rouille", bev=.001), tube([(-.452 + .03 * ouvert, yf + .013, z), (-.36, yf + .013, z), (-.290 + .03 * ouvert, yf + .013, z)], .0068, "fer_rouille", 10), tube([(-.322 + .03 * ouvert, yf + .013, z), (-.322 + .03 * ouvert, yf + .030, z - .004), (-.322 + .03 * ouvert, yf + .036, z - .022)], [.0050, .0050, .0062], "fer_rouille", 8)]
        for x in (-.402, -.302):
            o.append(tube([(x, yf + .003, z - .012), (x, yf + .014, z - .0105), (x, yf + .0215, z), (x, yf + .014, z + .0105), (x, yf + .003, z + .012)], .0032, "fer_rouille", 6))
    for z in (.32, 1.10, 1.86):
        o += charniere(z, .452, .002, -1)
    o += [box((.250, .0040, .062), (.02, yf + .0070, .985), "laiton", bev=.001), box((.210, .0030, .034), (.02, yf + .0100, .984), "laiton", (math.radians(4), 0, 0), .001)] + vis((-.095, yf + .009, .985), (0, 1, 0), .003) + vis((.135, yf + .009, .985), (0, 1, 0), .003)
    o.append(box((.996, .115, .012), (0, -.020, .003), "fer_rouille", bev=.003))
    # street side
    F1 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # XY of the face -> seen from the lane
    for w, h, z in ((.640, .300, .235), (.640, .400, .680)):
        o += poser(cadre(w, h, pr, m) + cadre(w, h, arrondi([(-.090, .0170), (-.050, .0120), (-.018, .0035), (-.012, .0)], .004, 2), m) + [box((w - .179, h - .179, .002), (0, 0, .0160), m, bev=0)], M=Matrix.Translation((0, ye, z)) @ F1)
    o += poser(cadre(W, H_, [(0, -.014)] + pr, m), M=Matrix.Translation((0, ye, zc)) @ F1)
    o += [box((.860, .030, .004), (0, ye - .013, .060), m, (math.radians(24), 0, 0), .001), box((.860, .004, .034), (0, ye - .002, .080), m, bev=.001)]      # drip board
    o += [box((.250, .0040, .062), (.02, ye - .0020, .985), "laiton", bev=.001), box((.210, .0030, .038), (.02, ye - .0052, .988), "laiton", (math.radians(-5), 0, 0), .001)] + vis((-.095, ye - .004, .985), (0, -1, 0), .003) + vis((.135, ye - .004, .985), (0, -1, 0), .003)       # letter flap
    o += [box((.046, .0050, .230), (xh, ye - .0020, 1.045), "laiton", bev=.0015, seg=3), tour(arrondi([(.0085, 0), (.0085, .0022), (0, .0022)], .0006, 2), "laiton", 18, (xh, ye - .0045, 1.000), (PI / 2, 0, 0)), box((.0030, .0006, .0110), (xh, ye - .0070, .997), "noir", bev=0)] + vis((xh, ye - .0045, 1.146), (0, -1, 0), .0036) + vis((xh, ye - .0045, .944), (0, -1, 0), .0036, a=.9)
    o += [tour(arrondi([(.0130, 0), (.0130, .004), (.0065, .007), (.0060, .016), (.0150, .022), (.0190, .0275), (.0150, .0335), (0, .0355)], .003, 3), "laiton", 20, (xh, ye - .004, 1.085), (PI / 2, 0, 0))]                                  # fixed knob: it opens with the key only
    def main(x, y, z):                                                          # knocker: a small cast hand, the hand that keeps the evil eye away, closed on a ball
        q = capsule(x, y, z - .15 * y * y / .06, (0, .030, 0), (0, -.002, .001), .0100, .0165); q = np.maximum(q, np.abs(z - .004) - .0085)
        for i, (a_, l) in enumerate(((-.0125, .031), (-.0042, .037), (.0042, .037), (.0125, .031))):
            q = sunion(q, capsule(x, y, z, (a_ * .92, -.010, .002), (a_ * .55, -.010 - l * .72, .012), .0047, .0042), .0022); q = sunion(q, capsule(x, y, z, (a_ * .55, -.010 - l * .72, .012), (a_ * .40, -.010 - l * .95, .004), .0042, .0034), .0014)
        q = sunion(q, capsule(x, y, z, (.0150, .004, .002), (.0215, -.016, .007), .0050, .0040), .003); q = sunion(q, capsule(x, y, z, (.0215, -.016, .007), (.0120, -.031, .008), .0040, .0034), .002)
        q = np.minimum(q, np.sqrt(x * x + (y + .040) ** 2 + (z - .001) ** 2) - .0125); q = sunion(q, np.maximum(np.hypot(y - .034, z - .003) - .0075, np.abs(x) - .0155), .002)
        for k, y0 in enumerate((.0225, .0262)):                                 # its two bracelets
            q = np.minimum(q, np.sqrt((np.hypot(x, (z - .003) * 1.25) - .0118) ** 2 + (y - y0) ** 2) - .0017)
        return q
    k_ = solide(main, (-.026, -.056, -.014), (.027, .044, .022), .00125, "laiton", 1500, "heurtoir"); o += poser([k_, tour(arrondi([(.0165, 0), (.0165, .0025), (.0110, .0045), (0, .0050)], .001, 2), "laiton", 18, (0, .034, -.018)), tour(arrondi([(.0095, 0), (.0095, .0040), (0, .0055)], .001, 2), "laiton", 14, (0, -.040, -.018)), tube([(-.0200, .034, .003), (.0200, .034, .003)], .0028, "laiton", 8)] + [tube([(s * .0190, .034, .003), (s * .0190, .034, -.018)], .0032, "laiton", 8) for s in (-1, 1)], M=Matrix.Translation((.005, ye - .0145, 1.180)) @ F1)
    return o


# ------------------------------------------------------------------ window
@objet((.88, 6.17, .97), (1.24, 7.23, 2.20), (-.72, 5.72, 1.72), (1.05, 6.7, 1.56))
def fenetre():
    """Two glazed casements that lost their panes, moulded and flaking, behind a forged grille; terrazzo sill."""
    cy, z0, z1 = 6.7, 1.007, 2.193; o = []; m = "bois_vieux"; xm = 1.105
    def profil(y, z):
        return 0
    o.append(solide(lambda x, y, z: np.maximum(rbox(x, y, z, (1.060, cy, .9900), (.178, .528, .0175), .007), -(np.abs(x - .8960) - .0022) - np.maximum(0, z - .9760) * 9) + .0006 * bruit(x, y, z, 30), (.882, 6.17, .970), (1.24, 7.23, 1.010), .0030, "granito", 3000, "appui"))
    ho, wo = z1 - z0, 1.0
    dorm = arrondi([(0, .026), (0, -.022), (.044, -.022), (.044, .026), (.030, .031), (.012, .031), (0, .026)], [0, .002, .001, .003, .003, .003, 0], 2)[::-1]
    M = Matrix.Translation((xm, cy, (z0 + z1) / 2)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); g = cadre(wo - .088, ho - .088, dorm, m, "dormant")
    lw, lh = (wo - .088) / 2 - .003, ho - .088 - .006
    prf = arrondi([(-.044, -.014), (-.044, .006), (-.038, .012), (-.030, .013), (-.024, .018), (-.002, .018), (0, .014), (0, -.014), (-.044, -.014)], [0, .001, .002, .002, .003, .002, .002, .001, 0], 2)
    for s in (-1, 1):
        k = cadre(lw, lh, prf, m, "battant")
        for z in (-lh / 6, lh / 6):                                          # glazing bars
            k += [box((lw - .086, .020, .018), (0, z, .001), m, bev=.0035, seg=2, wob=.0006)]
        ang = Matrix.Rotation(-s * math.radians(2.2 if s > 0 else 0), 4, "Y")
        poser(k, M=Matrix.Translation((s * (lw / 2 + .0015), 0, .008)) @ Matrix.Translation((s * lw / 2, 0, 0)) @ ang @ Matrix.Translation((-s * lw / 2, 0, 0))); g += k
        for z in (-.40, .40):
            g += [tour(arrondi([(0, -.032), (.0062, -.030), (.0062, .030), (0, .032)], .002, 2), "fer_rouille", 12, (s * (lw + .002), z, .029), (PI / 2, 0, 0))]
    g += [box((.034, ho - .12, .010), (0, 0, .031), m, bev=.003)]
    g += [tube([(0, -lh / 2 + .02, .0415), (0, 0, .0415), (0, lh / 2 - .02, .0415)], .0052, "fer_rouille", 8), box((.030, .058, .012), (0, -.06, .042), "fer_rouille", bev=.002), tube(spline([(0, -.06, .046), (.004, -.062, .062), (.020, -.085, .070), (.028, -.125, .069)], 5), [.0058] * 6 + [.0052] * 5 + [.0060] * 4 + [.0072], "fer_rouille", 10)]
    for z in (-.44, -.24, .18, .44):
        g += [box((.028, .012, .012), (0, z, .0405), "fer_rouille", bev=.002)]
    o += poser(g, M=M)
    # small triangles of glass left in the putty
    for y, z, a, b, c in ((6.258, 1.108, (0, 0), (.085, 0), (0, .11)), (7.140, 2.080, (0, 0), (-.06, 0), (0, -.09)), (6.655, 1.108, (0, 0), (-.05, 0), (0, .045)), (6.745, 1.108, (0, 0), (.10, 0), (0, .035))):
        P = [(xm - .006, y + p[0], z + p[1]) for p in (a, b, c)]; Q = [(p[0] + .0025, p[1], p[2]) for p in P]; f = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        n = (Vector(P[1]) - Vector(P[0])).cross(Vector(P[2]) - Vector(P[0])); o.append(make("eclat", P + Q, f if n.x < 0 else [q[::-1] for q in f], "verre"))
    return o + poser(grille_forgee(.985, ho, 7, 4), M=Matrix.Translation((1.212, cy, (z0 + z1) / 2)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


# ------------------------------------------------------------------ door frames
@objet((-1.18, 3.94, -.03), (-.92, 5.01, 2.17), (.55, 3.05, 1.45), haut=True)
def encadrement_salon():
    """Varnished lining and moulded architrave of the living-room doorway; the leaf is gone, hinges and strike remain."""
    m = "bois_verni"; o = []; y0, y1, h = 4.0, 4.95, 2.1; ep = .026; xa, xb = -1.172, -.944
    for y, s in ((y0 + ep / 2, 1), (y1 - ep / 2, -1)):
        o += [box((xb - xa, ep, h), ((xa + xb) / 2, y, h / 2), m, bev=.0025), box((.040, .012, h - ep), (-1.085, y + s * (ep / 2 + .006), (h - ep) / 2), m, bev=.003)]
    o += [box((xb - xa, y1 - y0 - 2 * ep, ep), ((xa + xb) / 2, (y0 + y1) / 2, h - ep / 2), m, bev=.0025), box((.040, y1 - y0 - 2 * ep - .024, .012), (-1.085, (y0 + y1) / 2, h - ep - .006), m, bev=.003)]
    pr = arrondi([(0, -.004), (0, .0110), (.0050, .0150), (.0130, .0150), (.0170, .0115), (.0400, .0145), (.0460, .0200), (.0560, .0215), (.0600, .0170), (.0600, -.004)], .0022, 3)
    w, hh = y1 - y0 - .012, h - .006; q = cadre(w, hh, pr, m, "chambranle")
    for k in q[1:]:                                                          # no bottom rail; the uprights stand on the floor
        for v in k.data.vertices:
            v.co.y = max(v.co.y, -hh / 2)
    bpy.data.objects.remove(q[0]); o += poser(q[1:], M=mur(-.9495, (y0 + y1) / 2, hh / 2, -1))
    for s in (-1, 1):                                                        # plinth blocks
        o.append(box((.030, .070, .140), (-.9350, (y0 + y1) / 2 + s * (w / 2 + .031), .070), m, bev=.004, seg=3))
    for z in (.28, 1.05, 1.82):
        o += [box((.036, .0030, .090), (-.975, y0 + ep + .0010, z), "laiton", bev=.0008), tour(arrondi([(0, -.049), (.0055, -.046), (.0055, .046), (0, .049)], .0025, 3), "laiton", 14, (-.954, y0 + ep + .0040, z))]
        for d in (-.030, 0, .030):
            o += vis((-.978, y0 + ep + .0025, z + d), (0, 1, 0), .0030, "laiton", d * 40)
    o += [box((.026, .0025, .150), (-.985, y1 - ep - .0008, 1.02), "laiton", bev=.0008), box((.013, .0010, .030), (-.985, y1 - ep - .0024, 1.045), "noir", bev=0), box((.013, .0010, .022), (-.985, y1 - ep - .0024, .990), "noir", bev=0)] + vis((-.985, y1 - ep - .002, 1.083), (0, -1, 0), .0028) + vis((-.985, y1 - ep - .002, .957), (0, -1, 0), .0028)
    usure = lambda x, y, z: .0070 * np.exp(-((y - 4.47) / .20) ** 2) * bosse(x + 1.055, .085, .05)
    o.append(solide(lambda x, y, z: rbox(x, y, z + usure(x, y, z), (-1.058, 4.475, -.0140), (.115, .4740, .0210), .006) + .0010 * bruit(x, y, z, 24), (-1.18, 3.99, -.036), (-.938, 4.96, .010), .0032, "pierre", 3500, "seuil"))
    return o


def equarri(x, y, z, c, h, axe, k=0, fentes=(), r=.012):
    """Hand-hewn timber: adze facets, waney edges, drying cracks along the grain. axe: 0 along X, 2 along Z."""
    p = [x - c[0], y - c[1], z - c[2]]; l = p[axe]; a, b = [p[i] for i in range(3) if i != axe]; ha, hb = [h[i] for i in range(3) if i != axe]
    tors = .004 * np.sin(l * 2.3 + k); a, b = a + tors, b - tors * .6
    fa = np.abs(((l * 7.5 + .8 * bruit(l, a * 0, b * 0 + k, 3.1) + .35 * np.sign(b)) % 1) - .5) ** 2 * .020; fb = np.abs(((l * 6.6 + .9 * bruit(l, a * 0, b * 0 + k + 3, 2.7) + .4 * np.sign(a)) % 1) - .5) ** 2 * .020
    qa, qb = np.abs(a) - (ha - fb * .8 - r), np.abs(b) - (hb - fa * .8 - r)
    d = np.sqrt(np.maximum(qa, 0) ** 2 + np.maximum(qb, 0) ** 2) + np.minimum(np.maximum(qa, qb), 0) - r + .0011 * bruit(p[0], p[1], p[2], 21, 1)
    d = np.maximum(d, np.abs(l) - h[axe] + .002 * bruit(a, b, l * 0, 40))
    for face, pos, l0, l1, larg in fentes:                                    # (0/1: across a or b, offset, from, to, width)
        t = (a if face == 0 else b) - pos - .006 * np.sin(l * 9 + pos * 50) - .0025 * np.sin(l * 31); m_ = np.clip((l - l0) * (l1 - l) * 4 / (l1 - l0) ** 2, 0, 1)
        d = scut(d, np.maximum(np.abs(t) - larg * np.sqrt(m_) * .5 + (1 - np.sign(m_)) * .01, -(d + .016)), .0015)
    return d


@objet((-.76, 10.98, -.04), (.76, 11.65, 2.07), (-.62, 8.55, 1.35), (0, 11.1, 1.02), (.75, 9.0, 2.3), haut=True)
def encadrement_ancien():
    """The old doorway: hewn lintel carved with chevrons, two posts, a threshold hollowed by feet."""
    def lint(x, y, z):
        d = equarri(x, y, z, (0, 11.088, 1.964), (.752, .118, .100), 0, 1, ((1, .035, -.62, .10, .007), (1, -.048, .05, .66, .005), (0, .02, -.70, -.30, .006)))
        v = (z - 1.964) + 0; u = x                                              # carving on the corridor face
        zz = np.abs(((u / .062) % 1) - .5) * 2 * .034 - .017; g = 9
        for off in (-.036, .0, .036):
            g = np.minimum(g, np.abs(v - off - zz) * .62 - .0032)
        g = np.where(np.abs(np.abs(u) - .0) < .115, 9, np.where(np.abs(u) > .66, 9, g))
        for r_ in (.028, .052, .074):
            g = np.minimum(g, np.abs(np.sqrt(u * u + v * v) - r_) - .0030)
        th = np.arctan2(v, u); R_ = np.sqrt(u * u + v * v); g = np.minimum(g, np.where(R_ < .050, np.abs(np.sin(th * 3)) * R_ * .33 - .0030, 9)); g = np.minimum(g, np.abs(np.abs(u) - .108) - .0032)
        return scut(d, np.maximum(g, -(d + .0065)), .0012)
    o = [solide(lint, (-.756, 10.962, 1.854), (.756, 11.212, 2.074), .0040, "bois_vieux", 14000, "linteau")]
    for s in (-1, 1):
        o.append(solide(lambda x, y, z, s=s: equarri(x, y, z, (s * .502, 11.083, .934), (.056, .041, .936), 2, 5 + s, ((0, .010 * s, -.55, .30, .006), (1, -.012, -.1, .8, .005))), (s * .502 - .064, 11.034, -.004), (s * .502 + .064, 11.138, 1.874), .0042, "bois_vieux", 4600, "montant"))
        o += [cyl_(.0095, .012, (s * .502, 11.047, z), "bois_vieux", (0, -1, 0), 10, .003) for z in (.31, 1.62)]
    creux = lambda x, y: .020 * np.exp(-((x - .03) / .26) ** 2) * (1 - .25 * np.exp(-((y - 11.02) / .05) ** 2)) + .004 * bruit(x, y, 0 * x, 11)
    o.append(solide(lambda x, y, z: rbox(x, y, z + creux(x, y), (0, 11.315, .0120), (.682, .328, .0460), .016) + .0022 * bruit(x, y, z, 34, 2), (-.690, 10.982, -.044), (.690, 11.650, .066), .0050, "pierre", 4600, "seuil"))
    return o


# ------------------------------------------------------------------ the old door
@objet((0, -.06, 0), (.96, .06, 1.80), (.02, -2.35, 1.25), (.48, 0, .90), (-1.1, -1.5, 2.0), haut=True)
def porte_ancienne():
    """Carved door of the old house. Four hewn planks, compass rosettes, chevrons, forged nails; its face is on the -Y side."""
    w, h = PORTE; pl = PLANCHES

    def bois(x, y, z, grave=True):
        d = 1e3
        for i in range(4):
            a, b = pl[i], pl[i + 1]; c, l = (a + b) / 2, (b - a) / 2; q = .0022 + .0014 * bruit(z, 0 * z, 0 * z + i, 2.3) + .0009 * bruit(z, 0 * z, 0 * z + i, 9)      # uneven joints
            bas, ht = .004 + .010 * R_P[i], h - .003 - .012 * R_P[i + 4]; ga = .0028 * np.sin((x - c) / l * 1.4) ** 2 * (1 if i % 2 else -1)       # cupped boards
            qx, qy, qz = np.abs(x - c) - (l - q - .004), np.abs(y + .0005 + ga) - (.0245 - .004), np.abs(z - (bas + ht) / 2) - ((ht - bas) / 2 - .004)
            d = np.minimum(d, np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - .004)
        d = d + .0008 * bruit(x * 4, y, z * .7, 14) + .0007 * bruit(x, y, z, 26, 2)
        if grave:
            d = np.where(y < 0, d + sculpture(x, z) * .92, d)
        for x0, z0, z1, l in ((.115, .02, .62, .0045), (.352, 1.02, 1.79, .0050), (.610, .01, .40, .0040), (.830, 1.25, 1.79, .0045)):      # cracks from the ends
            t = np.abs(x - x0 - .005 * np.sin(z * 11) - .002 * np.sin(z * 37)); m_ = np.clip((z - z0) / .12, 0, 1) * np.clip((z1 - z) / .12, 0, 1); d = scut(d, np.maximum(t - l * m_ * .5 + (m_ <= 0) * .01, -(d + .012)), .0010)
        return d
    R_P = [random.random() for _ in range(8)]
    o = [solide(bois, (0, -.030, 0), (w, .030, h), .0030, "bois_vieux", 40000, "vantail")]
    # the face wears its own texture, where the carving is drawn finer than any mesh: shade the mesh as if it were flat there
    nu = lambda x, y, z: bois(x, y, z, False); recul = lambda p: p - np.stack([0 * p[:, 0], np.where(p[:, 1] < -.008, sculpture(p[:, 0], p[:, 2]) * .92, 0), 0 * p[:, 0]], 1).astype(F)
    v = ombrer(o[0], nu, .0018, recul, -.1); boxuv(v); me = v.data; me.materials.append(material("porte_sculptee")); lay = me.uv_layers.active
    for p in me.polygons:
        if p.center.y < -.012 and p.normal.y < -.25:
            p.material_index = 1
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co; lay.data[li].uv = (c.x / w, c.z / h)
    for i, z in enumerate((.240, .960, 1.590)):                                 # battens behind
        o.append(solide(lambda x, yy, zz, z=z, i=i: equarri(x, yy, zz, (w / 2, .0390, z), (w / 2 - .020, .0165, .052), 0, i, r=.006), (.014, .018, z - .058), (w - .014, .060, z + .058), .0040, "bois_vieux", 1500, "traverse"))
        for x in (.058, .172, .292, .428, .546, .660, .776, .900):
            q = R.uniform(-.006, .006); o += [tour(arrondi([(.0125, 0), (.0118, .0030), (.0070, .0068), (0, .0082)], .0020, 2), "fer_rouille", 9, (x + q, -.0235, z + q), (PI / 2, 0, q * 200))]
            o.append(box((.0100, .0045, .0085), (x + q, .0560, z + q), "fer_rouille", (0, q * 60, 0), .0015, 1))
    # ring on its boss, lock plate with a keyhole
    xr, zr = w - .110, .975
    ro = [(math.cos(a) * .0520 * (1 - .10 * math.sin(a)), math.sin(a) * .0520 - .0520) for a in np.linspace(0, 2 * PI, 41)]
    o.append(tour(arrondi([(.0360, 0), (.0360, .0030), (.0290, .0060), (.0270, .0050), (.0230, .0110), (.0120, .0155), (0, .0160)], .0025, 3), "fer_rouille", 28, (xr, -.0230, zr), (PI / 2, 0, 0)))
    o += [tube([(xr - .009, -.034, zr), (xr - .009, -.045, zr + .001), (xr, -.0500, zr + .001), (xr + .009, -.045, zr + .001), (xr + .009, -.034, zr)], .0042, "fer_rouille", 8), tube([(xr + a, -.0445 + .014 * min(0, 0), zr + .002 + b) for a, b in ro], [.0050 + .0022 * max(0, -math.sin(a)) for a in np.linspace(0, 2 * PI, 41)], "fer_rouille", 10, cap=False)]
    trou = rond(xr, 0, .0052, 16); cle = [(xr - .0024, -.0042), (xr - .0040, -.0230), (xr + .0040, -.0230), (xr + .0024, -.0042)]
    haut_ = [(xr + .0052 * math.cos(a), .0052 * math.sin(a)) for a in np.linspace(math.radians(-62), math.radians(242), 16)]
    ecu = [(xr + .034 * math.cos(a) * (1 - .28 * math.sin(a) ** 2), .062 * math.sin(a)) for a in np.linspace(0, 2 * PI, 36, endpoint=False)]
    o += poser([plaque([ecu, haut_ + [cle[1], cle[2]]], .0036, .0009, "fer_rouille", "entree")], M=Matrix.Translation((0, -.0262, .800)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); o.append(box((.020, .001, .040), (xr, -.0250, .790), "noir", bev=0))
    for sx, dz in ((0, .050), (0, -.050)):
        o += vis((xr + sx, -.0278, .800 + dz), (0, -1, 0), .0040, "fer_rouille", dz * 30)[:1]
    for z in (.300, 1.530):                                                      # strap hinges on the back
        o += [box((.300, .0045, .034), (.155, .0575 - .0010, z + .0), "fer_rouille", (0, 0, 0), .0012), tour(arrondi([(0, -.036), (.0110, -.034), (.0110, .034), (0, .036)], .003, 2), "fer_rouille", 14, (.006, .050, z))]
    return o


# ------------------------------------------------------------------ overturned chair
def chaise_droite():
    """Village chair: turned posts, ladder back, rush seat. Upright, front towards -Y, origin on the floor."""
    m = "bois_verni"; o = []; av, ar, zs = (.200, -.190), (.170, .175), .430
    tr = lambda h, r: [(0, r * .72), (.012, r * .80), (h * .20, r * .95), (h * .30, r * 1.02), (h * .315, r * .82), (h * .33, r * 1.06), (h * .345, r * .82), (h * .36, r * 1.0), (h * .80, r), (h * .96, r * .96), (h, r * .72)]
    for s in (-1, 1):
        P = spline([(z, q, 0) for z, q in tr(.452, .0185)], 3); o.append(tube([(s * (av[0] + .006 * (1 - p.x / .45)), av[1] - .004 * (1 - p.x / .45), p.x) for p in P], [p.y for p in P], m, 14))
        D = spline([(s * (ar[0] + .010), ar[1] + .055, 0), (s * ar[0], ar[1], .400), (s * (ar[0] + .004), ar[1] + .012, .560), (s * (ar[0] + .012), ar[1] + .075, .890)], 12); o.append(tube(D, [.0150 + .0035 * min(1, i / 10) - .0045 * max(0, (i - 28) / 8) for i in range(len(D))], m, 14))
        o.append(tour(arrondi([(.0105, -.004), (.0075, .004), (.0150, .013), (.0135, .024), (0, .029)], .004, 4), m, 16, (s * (ar[0] + .012), ar[1] + .076, .892), (-.20, 0, 0)))
    for z, y, h in ((.610, .032, .050), (.720, .055, .052), (.832, .083, .060)):       # curved slats
        L = 14; V = []; hw = ar[0] + .008
        for i in range(L + 1):
            t = i / L * 2 - 1; yb = ar[1] + y - .020 + .024 * (1 - t * t); bom = .010 * (1 - t * t)
            V += [(t * hw, yb - .0050, z - h / 2), (t * hw, yb + .0050, z - h / 2), (t * hw, yb + .0050 + .012, z + h / 2 + bom), (t * hw, yb - .0050 + .012, z + h / 2 + bom)]
        f = [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for i in range(L) for k in range(4)] + [(0, 1, 2, 3), (L * 4 + 3, L * 4 + 2, L * 4 + 1, L * 4)]
        q = make("barreau", V, [t[::-1] for t in f], m); o.append(bevel(q, .0028, 2, 40)); boxuv(q)
    for z, r in ((.150, .0095), (.290, .0095)):                                # rungs
        for s in (-1, 1):
            o.append(tube([(s * (av[0] + .003), av[1], z), (s * .190, -.005, z + .003), (s * (ar[0] + .006), ar[1] + .030 * (1 - z / .43), z + .006)], [r * .8, r * 1.2, r * .8], m, 10))
        o.append(tube([(-av[0], av[1], z + .030), (0, av[1], z + .030), (av[0], av[1], z + .030)], [r * .8, r * 1.25, r * .8], m, 10))
    o.append(tube([(-ar[0], ar[1] + .02, .200), (0, ar[1] + .02, .200), (ar[0], ar[1] + .02, .200)], [.0078, .0115, .0078], m, 10))
    # rush seat: strands run from each rail to the diagonals
    co = [Vector((-av[0], av[1], zs)), Vector((av[0], av[1], zs)), Vector((ar[0], ar[1], zs)), Vector((-ar[0], ar[1], zs))]; ce = Vector((0, -.004, zs - .012)); nb = 25
    for k in range(4):
        a, b = co[k], co[(k + 1) % 4]; e = (b - a); dehors = Vector((e.y, -e.x, 0)).normalized(); o.append(tube([a, b], .0085, m, 8))
        for i in range(nb):
            t = (i + .5) / nb; p = a.lerp(b, t); s = 1 - abs(2 * t - 1); fin = (a if t < .5 else b).lerp(ce, s) + Vector((0, 0, .008 + .0012 * math.sin(i * 2.1 + k))); r = (e.length / nb) * .56
            bord = dehors * .0125; c = Vector((0, 0, 1)); mi = p.lerp(fin, .45) + c * (.0085 - .006 * s * .5); mi.z = max(mi.z, fin.z) if s > .2 else mi.z
            o.append(tube([p - dehors * .012 - c * .0125, p + bord * .55 - c * .0120, p + bord - c * .001, p + bord * .5 + c * .0110, mi, fin], [r * .9, r, r, r, r * .95, r * .9], "paille", 5))
    return o


@objet((-.06, 9.30, 0), (.87, 10.07, .43), (-.78, 8.35, 1.10))
def chaise():
    """Thrown on its side. It rests on the facet of its own convex hull, so it neither floats nor sinks."""
    from scipy.spatial import ConvexHull
    o = chaise_droite(); M0 = Matrix.Rotation(math.radians(96), 4, "Y"); poser(o, M=M0)
    P = np.concatenate([np.array([v.co for v in q.data.vertices]) for q in o]); hu = ConvexHull(P); cm = P.mean(0); best = None
    for n, s in zip(hu.equations, hu.simplices):                                # downward facet under the centre of mass
        if n[2] > -.6:
            continue
        g = cm - (n[:3] @ cm + n[3]) * n[:3]; t = P[s]; u = np.linalg.lstsq(np.stack([t[1] - t[0], t[2] - t[0]], 1), g - t[0], rcond=None)[0]
        if u[0] >= -.01 and u[1] >= -.01 and u.sum() <= 1.01 and (best is None or n[2] < best[0]):
            best = (n[2], n[:3].copy())
    M1 = Vector(best[1]).rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4(); poser(o, M=Matrix.Rotation(2.2, 4, "Z") @ M1)
    P = np.concatenate([np.array([v.co for v in q.data.vertices]) for q in o]); lo, hi = P.min(0), P.max(0)
    return poser(o, (.405 - (lo[0] + hi[0]) / 2, 9.685 - (lo[1] + hi[1]) / 2, -lo[2]))


# ------------------------------------------------------------------ checks, export, picture
def controle(nom, o):
    """Limits, triangle count, normals, closed parts turned the right way out."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q = OBJETS[nom]; me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles)

    def lire(coll, attr, n, ty):
        a = np.empty(len(coll) * 3, ty); coll.foreach_get(attr, a); return a.reshape(-1, 3)
    p, t, tl, cn = lire(me.vertices, "co", 3, F), lire(me.loop_triangles, "vertices", 3, np.int32), lire(me.loop_triangles, "loops", 3, np.int32), lire(me.corner_normals, "vector", 3, F)
    g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); ar = np.linalg.norm(g, axis=1); lo, hi = p.min(0), p.max(0); bad = []
    for i, c in enumerate("xyz"):
        if lo[i] < q["lo"][i] - .0201:
            bad.append("%s min %.3f < %.3f" % (c, lo[i], q["lo"][i]))
        if hi[i] > q["hi"][i] + .0201:
            bad.append("%s max %.3f > %.3f" % (c, hi[i], q["hi"][i]))
    inv = float(ar[np.einsum("ij,ij->i", g, cn[tl].mean(1)) < 0].sum() / ar.sum())
    if inv > .002:
        bad.append("%.1f %% des faces contre leur normale" % (inv * 100))
    _, w = np.unique(np.round(p, 5), axis=0, return_inverse=True); w = w.ravel()[t]; k = w.max() + 1
    _, lab = connected_components(coo_matrix((np.ones(len(w) * 2), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (k, k)), directed=False); lab = lab[w[:, 0]]
    e = np.sort(np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]), 1)
    _, first, cnt = np.unique(e[:, 0].astype(np.int64) * k + e[:, 1], return_index=True, return_counts=True)
    ouvert = set(np.unique(np.tile(lab, 3)[first][cnt != 2]).tolist()); vol = np.bincount(lab, np.einsum("ij,ij->i", p[t[:, 0]] - p.mean(0), g) / 6)
    env = [i for i, x in enumerate(vol) if x < -1e-9 and i not in ouvert]
    if env:
        bad.append("parties retournees : " + ", ".join("%s vers %s" % (me.materials[me.loop_triangles[int(np.argmax(lab == i))].material_index].name, np.round(p[t[lab == i]].reshape(-1, 3).mean(0), 3).tolist()) for i in env[:4]))
    uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)[tl]; e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; plat = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) < 1e-10
    mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", mi)
    for i, m in enumerate(me.materials):                                       # plain colours need no UV
        q_ = mi == i
        if m.name not in FLAT and q_.any() and ar[q_ & plat & (ar > 1e-7)].sum() > .10 * ar[q_].sum():
            bad.append("%s sans UV" % m.name)
    if nt > 60000:
        bad.append("%d triangles" % nt)
    if not np.isfinite(p).all():
        bad.append("nan")
    mats = sorted({m.name for m in me.materials})
    print("%-26s %6d tri  lo %s hi %s  %s" % (nom, nt, np.round(lo, 3).tolist(), np.round(hi, 3).tolist(), " ".join(mats)))
    print("   " + ("PROBLEME : " + " ; ".join(bad) if bad else "conforme"), flush=True)
    return dict(tris=nt, mats=mats, ok=not bad)


def image(nom, o, res, spp, vue=None):
    """Picture of the prop where it stands: plain walls, tiled floor, one warm lamp."""
    q = dict(OBJETS[nom], **(vue or {})); sc = bpy.context.scene; room("decor"); random.seed(1)
    if q["haut"]:
        res = res[::-1]
    if nom != "porte_ancienne":
        if q["cam"][0] > -.94:
            slab((-.95, 0, 0), (0, 1, 0), (0, 0, 1), 11, 2.85, .2, "enduit", [(4.0, 0, 4.95, 2.1)], 1)
        slab((.95, 11, 0), (0, -1, 0), (0, 0, 1), 11, 2.85, .3, "enduit", [(3.8, 1.0, 4.8, 2.2)], 1)
        slab((-.97, 0, 0), (1, 0, 0), (0, 1, 0), 1.94, 11.8, .1, "carreaux", step=1); slab((.97, 0, 2.85), (-1, 0, 0), (0, 1, 0), 1.94, 11, .1, "enduit", step=1)
        if nom in ("encadrement_ancien", "fer_a_cheval"):
            slab((-.95, 11.0, 0), (1, 0, 0), (0, 0, 1), 1.9, 2.85, .62, "chaux", [(.42, 0, 1.48, 1.86)], .3)
        if nom == "porte_entree":
            slab((.95, 0, 0), (-1, 0, 0), (0, 0, 1), 1.9, 2.85, .2, "enduit", [(.45, 0, 1.45, 2.12)], .5)
    c, cam = Vector(q["cible"]), Vector(q["cam"]); d = c - cam; L = d.length; d.normalize(); s = d.cross(Vector((0, 0, 1))).normalized()

    def aire(loc, e, col, size):
        l = bpy.data.lights.new("l", "AREA"); l.energy, l.color, l.size = e, col, size; b = bpy.data.objects.new("l", l); b.location = loc
        b.rotation_euler = (c - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(b)
    key = Vector(q["lampe"]) if q["lampe"] else cam - s * L * .55 + Vector((0, 0, L * .55))
    if nom != "porte_ancienne":
        key.x = max(-.85, min(.85, key.x)); key.z = min(key.z, 2.7)
    k = (key - c).length
    aire(key, 17 * k * k, (1, .80, .58), .16 * k); aire(cam + s * L * .5 + Vector((0, 0, .1)), 2.6 * L * L, (.62, .76, 1), .5 * L)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.10, .12, .16, 1); b.inputs[1].default_value = .35
    cd = bpy.data.cameras.new("c"); cd.clip_start = .01; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.camera = co
    p = np.array([v.co for v in o.data.vertices])[::7]; r = np.array(co.rotation_euler.to_matrix().inverted()) @ (p - np.array(cam)).T        # frame the prop
    cd.sensor_fit = "HORIZONTAL"; cd.angle = 2 * math.atan(max(np.abs(r[0] / r[2]).max(), np.abs(r[1] / r[2]).max() * res[0] / res[1]) * 1.12)
    if "angle" in q:
        cd.angle = math.radians(q["angle"])
    sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .3
    if os.environ.get("FILS"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["FILS"])
    sc.render.filepath = os.path.join(os.environ.get("SORTIE", IMG), nom + ".png"); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)


def revoir(nom, res, spp, vue):
    """Reads the delivered file back and looks at it closely."""
    reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, nom + ".glb")); o = [x for x in bpy.context.scene.objects if x.type == "MESH"][0]
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for i, m in enumerate(o.data.materials):
        n = m.name; m.name = "_" + n; o.data.materials[i] = material(n)
    image(nom, o, res, spp, vue)


def fabriquer(nom, img, res, spp):
    reset(); room("couloir"); random.seed(nom); R.seed(nom)
    pieces = OBJETS[nom]["f"]()
    for p in pieces:
        if not p.get("uv") and not p.data.uv_layers:
            boxuv(p)
    o = join(pieces, nom); i = controle(nom, o)
    os.makedirs(GLB, exist_ok=True); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, nom + ".glb"), use_selection=True, export_image_format="NONE", export_yup=True, export_animations=False, export_apply=False, export_vertex_color="NONE", export_extras=False)
    if img:
        os.makedirs(IMG, exist_ok=True); image(nom, o, res, spp)
    return i


REMPLACE = dict(plastique_bleu_use="plastique_bleu", plastique_gris_use="plastique_gris", bakelite="noir (téléphone, douilles, compteur)", fer_rouille="fer", cuir_use="cuir", cuir_brut="noir (semelles des babouches)", drap="laine (voile du miroir)", email_jauni="email",
                laiton="fer (poignées, vis, culots)", paille="bois_verni (assise de la chaise)", porte_sculptee="bois_vieux (face sculptée de la porte ancienne)", laine_burnous="laine (burnous)", soie_burnous="laine (ganse et glands du burnous)",
                portrait_femme="photo1 (cadre_1)", portrait_soeurs="photo2 (cadre_2)", portrait_famille="photo3 (cadre_3)")


def fiche():
    """docs/OBJETS_COULOIR.md, written from the headers of the delivered files."""
    import json, struct
    L, tot, vus = [], 0, set()
    for n in OBJETS:
        with open(os.path.join(GLB, n + ".glb"), "rb") as f:
            k = struct.unpack("<5I", f.read(20))[3]; j = json.loads(f.read(k))
        P = [p for m in j["meshes"] for p in m["primitives"]]; A = j["accessors"]; t = sum(A[p["indices"]]["count"] // 3 for p in P); tot += t
        lo = [min(A[p["attributes"]["POSITION"]]["min"][i] for p in P) for i in range(3)]; hi = [max(A[p["attributes"]["POSITION"]]["max"][i] for p in P) for i in range(3)]
        m = sorted({j["materials"][p["material"]]["name"] for p in P}); vus |= set(m); v = lambda *a: " ".join("%.2f" % (round(q, 2) + 0.0) for q in a)      # glTF is Y up
        L.append("| `%s` | %s | %s | %d | %s |" % (n, v(lo[0], -hi[2], lo[1]), v(hi[0], -lo[2], hi[1]), t, ", ".join(m)))
    from textures_maison import REMPLACE_M
    noms = {**{k: v[0] for k, v in REMPLACE_M.items()}, **REMPLACE}                # sheets of the house used here too
    T = ["| `%s` | %s | %s |" % (k, noms[k], "posée une fois sur toute la porte (UV de 0 à 1)" if k == "porte_sculptee" else "posée une fois sur la photo (UV de 0 à 1)" if k.startswith("portrait_") else ("%g m" % SIZE[k]).replace(".", ",")) for k in noms if k in vus]
    with open(os.path.join(ROOT, "docs/OBJETS_COULOIR.md"), "w", encoding="utf-8") as f:
        f.write("# Objets du couloir\n\nÉcrit par `python pipeline/objets_couloir.py --fiche`, d'après les fichiers de `game/assets/models/couloir/`. Images dans `media/objets/`.\n\n"
                "Sommets dans le repère du couloir (mètres, Z vers le haut) : importer chaque objet à l'origine, sans rotation ni échelle. Exception : `porte_ancienne`, à poser en (-0.48, 11.16, 0.06), sa charnière.\n\n"
                "## Matières à ajouter dans Unreal\n\nTextures en 1024 (`_albedo`, `_normal`, `_orm`), relief OpenGL. Les UV sont déjà à l'échelle : une répétition = une unité d'UV. Elles s'ajoutent à `SETS` dans `unreal/scripts/build_couloir.py`. L'usure est déjà peinte : partir sans salissure supplémentaire.\n\n| Matière | Remplace | Une répétition couvre |\n|---|---|---|\n"
                + "\n".join(T) + "\n\nMatières unies encore utilisées (sans texture) : " + ", ".join("`%s`" % m for m in sorted(vus & set(FLAT))) + ".\n\n## Les 23 objets\n\n| Objet | Minimum | Maximum | Triangles | Matériaux |\n|---|---|---|---|---|\n" + "\n".join(L) + "\n\nTotal : %d triangles.\n" % tot)
    print("docs/OBJETS_COULOIR.md", tot, "tri")


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if a.startswith("--")]; noms = [a for a in sys.argv[1:] if not a.startswith("--")] or list(OBJETS)
    opt = dict(a[2:].split("=") for a in arg if "=" in a); res = tuple(int(x) for x in opt.get("res", "1200x900").split("x"))
    if "--fiche" in arg:
        fiche(); sys.exit()
    if "cam" in opt:                                  # --cam=x,y,z --cible=x,y,z --angle=20 : close look at the delivered file
        v3 = lambda k: tuple(float(x) for x in opt[k].split(",")); revoir(noms[0], res, int(opt.get("spp", 48)), dict(cam=v3("cam"), cible=v3("cible"), angle=float(opt.get("angle", 25)), haut=False)); sys.exit()
    bilan = {n: fabriquer(n, "--image" in arg, res, int(opt.get("spp", 96))) for n in noms}
    print("total", sum(b["tris"] for b in bilan.values()), "tri ;", "tout est conforme" if all(b["ok"] for b in bilan.values()) else "A CORRIGER : " + " ".join(n for n, b in bilan.items() if not b["ok"]))
