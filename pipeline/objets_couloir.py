"""The 23 props of the corridor, remodelled for Unreal. One .glb and one picture per prop.

usage: objets_couloir.py [name ...] [--image] [--res=1200x900] [--spp=96]
Vertices are in corridor space (metres, Z up, corridor along +Y), except porte_ancienne, whose origin is its hinge.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from formes import *
from textures_objets import TAILLE


def tour(*a, **k):
    """Turned part with a box projection: no streaks on flat faces."""
    o = lathe(*a, **k); boxuv(o); return o


SIZE.update(TAILLE); SIZE["laine"] = .27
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

    o = [solide(tout, (-.135, -.095, 0), (.135, .095, .43), .0016, mat, 24000, "bidon")]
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
def contour(t, L, w):
    """Half width of the sole along the foot, t from heel (0) to toe (1): waisted, with a pointed toe."""
    t = np.clip(t, 0, 1)
    talon, plante = np.sqrt(np.clip(1 - ((t - .17) / .175) ** 2, 0, 1)) * .72, np.sqrt(np.clip(1 - ((t - .60) / .45) ** 2, 0, 1))
    pointe = np.clip((1 - t) / .30, 0, 1) ** .72
    return w * np.where(t < .17, talon, np.where(t < .60, .72 + .28 * step(t, .17, .60) - .06 * np.exp(-((t - .33) / .09) ** 2), np.minimum(plante * 0 + 1, pointe)))


def babouche(cote, use=0.0):
    """One belgha: leather upper pulled over a flat sole, heel trodden down, pointed toe slightly curled. Toe towards +Y, origin under its middle."""
    L = .262
    def coord(x, y):
        t = (y + L / 2) / L
        return t, x - cote * .010 * np.sin(np.clip(t, 0, 1) * PI) + cote * .004        # feet are not symmetrical

    def leve(t):
        return .010 * step(t, .80, 1.0) ** 1.5                                         # curl of the toe

    def semelle(x, y, z):
        t, u = coord(x, y); w = contour(t, L, .0435)
        d2 = np.maximum(np.abs(u) - w, np.maximum(-t, t - 1) * L) * .8
        zz = z - leve(t) - .0042
        q = np.maximum(np.abs(zz) - .0034, -1)
        return np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(q, 0) ** 2) + np.minimum(np.maximum(d2, q), 0) - .0008

    def dessus(x, y, z):
        t, u = coord(x, y); w = contour(t, L, .0415)
        h = .014 * step(t, .02, .12) + .038 * step(t, .28, .58) * (1 - .30 * step(t, .60, 1.0)) - .030 * step(t, .66, 1.0)     # height of the instep
        h = h * (1 - .10 * use * bruit(x, y, z * 0, 45)) - .004 * use * np.exp(-((t - .70) / .03) ** 2) - .003 * use * np.exp(-((t - .765) / .02) ** 2)      # creases of the vamp
        zz = (z - leve(t) - .007) / np.maximum(h, .004); r = np.sqrt((u / np.maximum(w, .002)) ** 2 + np.maximum(zz, 0) ** 2.0)
        pleine = (r - 1) * np.minimum(np.maximum(w, .002), np.maximum(h, .004)) * .85
        coque = np.maximum(np.abs(pleine + .0013) - .0013, -(z - leve(t) - .0065))
        ouv = np.maximum((t - (.545 - .34 * np.minimum(np.abs(u) / .040, 1) ** 2.6)) * L, .012 - z)      # throat of the slipper, a curve open towards the heel
        return scut(coque, np.minimum(ouv, (t - .075) * L), .0015)

    def talon(x, y, z):                                                                    # heel piece folded flat under the foot
        t, u = coord(x, y); w = contour(t, L, .0400)
        zz = z - .0125 - .0035 * np.sin(t * 21 + 1) * .4 - .0018 * bruit(x, y, 0 * z, 60, 1) - .012 * step(np.abs(u) / np.maximum(w, .002), .72, 1.0) * step(t, .10, .42)
        return np.maximum(np.maximum(np.abs(zz) - .0014, np.abs(u) - w), np.maximum(.012 - t * L, (t - .47) * L)) * .8

    lo, hi = (-.056, -L / 2 - .004, 0), (.056, L / 2 + .004, .068)
    o = [solide(lambda x, y, z: np.minimum(dessus(x, y, z), talon(x, y, z)), lo, hi, .0010, "cuir_use", 9000, "dessus"), solide(semelle, lo, hi, .0010, "noir", 2200, "semelle")]
    pts = []                                                                               # welt stitched round the sole
    for a in np.linspace(0, 1, 60):
        t = .005 + .99 * a; pts.append((t, float(contour(np.float64(t), L, .0425))))
    tour_ = [(w, t) for t, w in pts] + [(-w, t) for t, w in pts[::-1]]
    P = [(w - cote * .004 + cote * .010 * math.sin(t * PI), t * L - L / 2, .0085 + .010 * float(step(np.float64(t), .80, 1.0)) ** 1.5) for w, t in tour_]
    o.append(tube(P + [P[0]], .0013, "cuir_use", 6, cap=False))
    return o


@objet((-.86, 5.15, 0), (-.58, 5.45, .07), (.02, 4.72, .62))
def babouches_cuir():
    a = poser(babouche(1, .6), (.050, .012, 0), -.10); b = poser(babouche(-1, 1.0), (-.052, -.006, 0), .16)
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
    k += poser([plaque([rond(0, 0, .0445, 72)] + [rond(a, b, .0068, 22) for a, b in trous], .0026, .0008, "bakelite", "roue")], (0, 0, .0030))
    k.append(tour(arrondi([(.0205, .0040), (.0205, .0060), (0, .0060)], [0, .0012, 0], 3), "bakelite", 48, name="moyeu"))
    k.append(tour(arrondi([(.0165, .0060), (.0165, .0068), (0, .0068)], [0, .0003, 0], 2), "email_jauni", 32, name="etiquette"))
    for (a, b), c in zip(trous, "1234567890"):
        k.append(texte(c, .0082, .0003, "noir", Matrix.Translation((a, b, .0008))))
    k.append(texte("PTT", .0060, .0002, "noir", Matrix.Translation((0, 0, .0070))))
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


def voile(cy, zt):
    """The sheet thrown over the mirror, so that nobody looks in. Pinned along its top edge, gathered by the string."""
    nu, nv, larg, haut = 120, 76, 1.02, 1.10; V, U = [], []; ytop, zl = 1.946, 1.800      # the folds are part of its true shape: cloth to spare, gathered by the string
    for j in range(nv + 1):
        for i in range(nu + 1):
            s, l = (i / nu - .5) * larg, j / nv * haut
            y = s * (.545 / .70) if abs(s) < .35 else math.copysign(.2725 + (abs(s) - .35), s)
            ph = 2 * PI * (s * 11.5 + 1.1 * noise.noise(Vector((s * 4.5, 2.2, l * .35)))); bas = min(1, max(0, l - .20) / .55)
            A = .010 + .040 * bas ** .8 * (.65 + .55 * noise.noise(Vector((s * 6, 9.1, 0))))
            pli = A * (.5 + .5 * math.sin(ph)); y += .30 * A * math.cos(ph) * bas
            V.append((.938 - l, cy + y, ytop + .004) if l < .075 else (.851 - pli, cy + y, ytop + .004 - (l - .075) - .012 * math.sin(s * 5 + 1) * bas))
            U.append((s * 1.45 / .5, -l / .5))
    f = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]
    v = make("drap", V, f, "drap", True, U)
    col = [box((.050, .570, .870), (.912, cy, 1.510), "noir", bev=0), box((.2, 2, 3), (1.049, cy, 1.5), "noir", bev=0), box((.36, .96, .10), (.765, cy, zt - .050), "noir", bev=0), box((.20, .20, .10), (.72, cy - .235, zt + .05), "noir", bev=0)]
    v = tissu(v, col, lambda k: k // (nu + 1) <= 4 and abs((k % (nu + 1)) / nu - .5) * larg < .352, 20, pli=.25, tris=10500, auto=False)
    for c in col:
        bpy.data.objects.remove(c)
    return v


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
    v = voile(cy, zt); o.append(v)
    # string tied round sheet and mirror: it follows the outline, it never crosses the cloth
    P_ = np.array([q.co for q in v.data.vertices]); z = 1.800; coupe = P_[np.abs(P_[:, 2] - z) < .02][:, :2]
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


# height, centre of the ring (x), half width (y), half depth (x), half opening in front (rad), fold depth
ANNEAUX = [(1.992, .872, .012, .012, .15, 0), (1.965, .862, .040, .045, .55, 0), (1.915, .842, .074, .078, .84, .001), (1.850, .828, .094, .096, .92, .002), (1.780, .822, .100, .100, .86, .003), (1.715, .822, .092, .090, .55, .004), (1.665, .826, .088, .082, .12, .006),
           (1.625, .826, .135, .086, .07, .006), (1.580, .824, .198, .092, .035, .006), (1.520, .818, .238, .100, .025, .008), (1.400, .810, .254, .108, .035, .015), (1.150, .800, .262, .114, .16, .025), (.850, .794, .272, .118, .30, .032), (.535, .790, .290, .122, .42, .037)]


def anneau(z):
    T = np.array(ANNEAUX)[::-1]
    return [float(np.interp(z, T[:, 0], T[:, i])) for i in range(1, 6)]


def burnous_tissu():
    cy = 8.9; nu, nv = 150, 96; V, U = [], []; T = np.array(ANNEAUX)
    prof_ = spline([(r[2], r[0]) for r in ANNEAUX], 12); l = np.r_[0, np.cumsum([(b - a).length for a, b in zip(prof_, prof_[1:])])]; zs = np.interp(np.linspace(0, l[-1], nv + 1), l, [p.y for p in prof_])
    for j, z in enumerate(zs):
        xc, a, b, g, A = anneau(z); L = []; bas = min(1, max(0, (1.60 - z) / .5))
        for i in range(nu + 1):
            u = i / nu * 2 - 1; th = u * (PI - g); q = 2.4                         # flattened against the wall: superellipse
            c, s = math.cos(th), math.sin(th); k = (abs(c) ** q + abs(s) ** q) ** (-1 / q)
            ph = 2 * PI * (u * 9.5 + .9 * noise.noise(Vector((u * 5, 3.1, z * .8)))); w = .65 + .7 * noise.noise(Vector((u * 7, 1.7, 0)))
            d = A * w * math.sin(ph) + .004 * noise.noise(Vector((u * 6, z * 6, 9))) * bas
            x, y = xc + (b + d) * c * k, (a + d * .8) * s * k
            y += .004 * math.sin(z * 7) * bas; z_ = z - .030 * bas ** 3 * math.sin(u * 4 + .6) - .012 * noise.noise(Vector((u * 3, 0, 4))) * bas
            L.append(Vector((min(x, .930), cy + y, z_)))
        ln = np.r_[0, np.cumsum([(p - r).length for r, p in zip(L, L[1:])])]
        V += L; U += [((x - ln[-1] / 2) / .27, -float(np.interp(z, zs[::-1], np.linspace(l[-1], 0, nv + 1))) / .27) for x in ln]
    f = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]
    o = make("burnous", V, f, "laine", True, U)
    # stiff wool keeps the shape of whoever wore it: invisible form under hood and shoulders
    M, n = [], 28; hz = np.linspace(1.960, 1.300, 26)
    for z in hz:
        xc, a, b, *_ = anneau(z); M += [(min(xc + max(b - .010, .003) * math.cos(t), .925), cy + max(a - .010, .003) * math.sin(t), z - .004) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
    F_ = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(hz) - 1) for i in range(n)] + [tuple(range(n)), tuple((len(hz) - 1) * n + i for i in range(n))[::-1]]
    col = [make("forme", M, F_, "noir"), box((.2, 2, 3), (1.049, cy, 1.4), "noir", bev=0)]
    bord = [[j * (nu + 1) + i for j in range(nv + 1)] for i in (0, nu)]
    o = tissu(o, col, lambda k: k // (nu + 1) <= 3 or (k % (nu + 1) in (0, 1, nu - 1, nu) and 1.415 < V[k].z < 1.560), 26, masse=.7, pli=3.0, amorti=3, tris=13500, ep=.0045, auto=False, raide=30, suivre=bord)
    for c in col:
        bpy.data.objects.remove(c)
    return o


@objet((.61, 8.55, .46), (1.00, 9.25, 2.02), (-.80, 7.75, 1.50), (.80, 8.9, 1.24), haut=True)
def burnous():
    cy = 8.9; x = .950; o = [box((.022, .50, .078), (x - .011, cy, 1.978), "bois_verni", bev=.006)]
    o += poser(cadre(.440, .022, arrondi([(0, 0), (.0015, .002), (.004, .002), (.0055, 0)], .001, 2), "bois_verni"), M=Matrix.Translation((x - .0215, cy, 1.978)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    for d in (-.18, 0, .18):
        o += patere(cy + d, x - .022, 1.972)
    t = burnous_tissu(); g, d = TRACES; o.append(t)
    for b in (g, d):                                                      # braid sewn along both edges, hood included
        p = [Vector(q) + Vector((-.0015, 0, 0)) for q in b[2:]]; o.append(tube([p[k] for k in range(0, len(p), 2)] + [p[-1]], .0042, "laine", 6, flat=.7))
    for z in np.linspace(1.545, 1.425, 7):                                 # chest closed by a row of braids
        a, b = min(g, key=lambda q: abs(q[2] - z)), min(d, key=lambda q: abs(q[2] - z)); a, b = Vector(a), Vector(b); m = (a + b) / 2 + Vector((-.008, 0, 0)); e = (b - a).normalized() * .020
        o.append(tube(spline([a - e + Vector((.004, 0, 0)), a + Vector((-.006, 0, 0)), m, b + Vector((-.006, 0, 0)), b + e + Vector((.004, 0, 0))], 4), .0034, "fil", 6))
    tip = Vector((.862, cy - .012, 1.985)); o.append(tube(spline([tip, tip + Vector((-.030, -.018, .004)), tip + Vector((-.048, -.034, -.035)), tip + Vector((-.050, -.038, -.085))], 6), .0026, "fil", 6))      # tassel of the hood
    c = tip + Vector((-.050, -.038, -.085)); o.append(tour(arrondi([(0, -.012), (.0085, -.008), (.0085, .006), (0, .010)], .005, 3), "fil", 12, c))
    for i in range(26):
        a = i * 2.4; r = .0085 * math.sqrt((i + .5) / 26); q = c + Vector((math.cos(a) * r * .8, math.sin(a) * r * .8, -.008))
        o.append(tube([q, q + Vector((math.cos(a) * r * .5, math.sin(a) * r * .5, -.025)), q + Vector((math.cos(a) * r * .7, math.sin(a) * r * .7, -.052 - .008 * R.random()))], .0013, "fil", 4))
    return o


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
    return tableau(.30, .40, 2.0, 1.62, "photo1", .02)


@objet((-.94, 2.46, 1.37), (-.92, 2.78, 1.73), (.30, 2.25, 1.60), haut=True)
def cadre_2():
    return tableau(.24, .30, 2.62, 1.55, "photo2", -.05)


@objet((-.94, 6.07, 1.33), (-.92, 6.53, 1.87), (.30, 5.85, 1.66), haut=True)
def cadre_3():
    return tableau(.34, .44, 6.3, 1.6, "photo3", .12)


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
    p = spline([(0, -.1180), (.0105, -.1158), (.0205, -.1095), (.0275, -.0985), (.0295, -.0870), (.0268, -.0750), (.0200, -.0630), (.0150, -.0535), (.0135, -.0452)], 5)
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


@objet((-.95, 3.58, 1.16), (-.93, 3.66, 2.82), (.0, 2.9, 1.9), haut=True)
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
    o += [texte("kWh", .0100, .0002, "noir", Matrix.Translation((.036, ym + .038, zf + .0007))), texte("220 V   15 A   50 Hz", .0062, .0002, "noir", Matrix.Translation((0, ym + .022, zf + .0007)))]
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
        bad.append("%d parties retournees" % len(env))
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
    o = join(OBJETS[nom]["f"](), nom); i = controle(nom, o)
    os.makedirs(GLB, exist_ok=True); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, nom + ".glb"), use_selection=True, export_image_format="NONE", export_yup=True, export_animations=False, export_apply=False, export_vertex_color="NONE", export_extras=False)
    if img:
        os.makedirs(IMG, exist_ok=True); image(nom, o, res, spp)
    return i


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if a.startswith("--")]; noms = [a for a in sys.argv[1:] if not a.startswith("--")] or list(OBJETS)
    opt = dict(a[2:].split("=") for a in arg if "=" in a); res = tuple(int(x) for x in opt.get("res", "1200x900").split("x"))
    if "cam" in opt:                                  # --cam=x,y,z --cible=x,y,z --angle=20 : close look at the delivered file
        v3 = lambda k: tuple(float(x) for x in opt[k].split(",")); revoir(noms[0], res, int(opt.get("spp", 48)), dict(cam=v3("cam"), cible=v3("cible"), angle=float(opt.get("angle", 25)), haut=False)); sys.exit()
    bilan = {n: fabriquer(n, "--image" in arg, res, int(opt.get("spp", 96))) for n in noms}
    print("total", sum(b["tris"] for b in bilan.values()), "tri ;", "tout est conforme" if all(b["ok"] for b in bilan.values()) else "A CORRIGER : " + " ".join(n for n, b in bilan.items() if not b["ok"]))
