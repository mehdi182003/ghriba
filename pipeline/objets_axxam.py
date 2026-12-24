"""The old house (axxam), prop by prop, for Unreal. One .glb per part, one picture per prop.

usage: objets_axxam.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_axxam.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see axxam/pieces.json.
"""
from rustique import *
from textures_maison import sculpture_coffre, COFFRE

lieu("axxam")
AX0, AX1, AY0, AY1 = -4.3, 3.2, 11.6, 18.5; AYM = (AY0 + AY1) / 2
FZ, EAVE, RIDGE = -.16, 2.45, 4.15                           # floor of the living part, roof
SZ = FZ - .5                                                 # floor of the stable
HX, HY = 1.25, 14.7                                          # hearth
XL, XB, YM = -2.08, -2.46, 13.10                             # low wall: living face, stable face, near end
TX, TY, TT = -3.45, 17.30, .40                               # trapdoor of the basement: centre, half opening
Z0 = FZ - .06                                                # bottom of the walls
toit = lambda y: EAVE + (RIDGE - EAVE) * (1 - abs(y - AYM) / (AYM - AY0))
ENDUIT = [(1.84 - Z0, "axxam_mur", FZ - Z0, 2.0), (99, "axxam_haut", .35, 2.0)]
SURFACES = ("axxam_sol", "axxam_sol_etable", "axxam_mur_fond", "axxam_mur_porte", "axxam_pignon", "axxam_pignon_etable", "axxam_muret", "axxam_toit_avant", "axxam_toit_arriere")


@decor
def piece(nom, q):
    """The real room round the prop, for the pictures."""
    for k in SURFACES + {"axxam_soupente": ("axxam_charpente", "poteau_etable"), "jarres_banquette": ("axxam_banquette",), "bols": ("axxam_banquette",), "jarres_soupente": ("axxam_soupente", "axxam_charpente"), "bougies_axxam": ("axxam_banquette",), "lampe_huile_1": ("axxam_banquette",), "lampe_huile_2": ("foyer",), "outils_tissage": ("metier",), "sacs_laine": ("axxam_soupente", "axxam_charpente"), "marmite": ("foyer",)}.get(nom, ()):
        if k != nom:
            charger("axxam", (k,))


# ------------------------------------------------------------------ walls
def mur_long(M, L, H, nu, graine, breches, fissures, trous=(), ep=.45):
    """Limewashed wall whose far end, behind the stable, stayed in bare rubble."""
    return paroi("mur", M, L, H, ENDUIT, [nu] + breches, trous, ep, graine, onde=.016, pas=.16, fond="moellons", epais=.028, fissures=fissures, tranche="argile_ikufan")


@objet((AX0, AY1 - .10, SZ - .10), (AX1, AY1 + .50, EAVE + .20), (-.6, 13.2, 1.5), (-.2, 18.5, 1.1), (-1.2, 14.2, 2.3), angle=62)
def axxam_mur_fond():
    M = Matrix(((1, 0, 0, AX0), (0, 0, -1, AY1), (0, 1, 0, SZ - .06), (0, 0, 0, 1))); L, H = AX1 - AX0, EAVE + .16 - (SZ - .06); d = Z0 - (SZ - .06); global ENDUIT; E_ = ENDUIT; ENDUIT = [(a + d, m, b + d, t) for a, m, b, t in E_]
    o = mur_long(M, L, H, pan(.015, 1.78, .015, H - .015, 3, "droite"), 21, [breche(5.95, 2.72, .34, .22, 61), breche(6.85, .92, .24, .20, 62), breche(2.75, 2.62, .24, .20, 63), breche(4.40, .80, .22, .13, 64)], [fissure((5.70, 2.55), (4.70, 1.50), 71, .0040), fissure((6.20, 2.50), (7.05, 1.62), 72, .0034), fissure((6.72, 1.10), (6.20, 1.95), 73), fissure((2.90, 2.44), (3.42, 1.30), 74, .0036)]); ENDUIT = E_
    return [Piece("axxam_mur_fond", o, son="terre", note="chaux peinte côté maison, pierres nues derrière l'étable")]


@objet((AX0, AY0 - .10, SZ - .10), (AX1, AY0 + .10, EAVE + .20), (.6, 16.6, 1.5), (-.3, 11.6, 1.0), (1.4, 15.6, 2.3), angle=66)
def axxam_mur_porte():
    M = Matrix(((-1, 0, 0, AX1), (0, 0, 1, AY0), (0, 1, 0, SZ - .06), (0, 0, 0, 1))); L, H = AX1 - AX0, EAVE + .16 - (SZ - .06); d = Z0 - (SZ - .06); global ENDUIT; E_ = ENDUIT; ENDUIT = [(a + d, m, b + d, t) for a, m, b, t in E_]
    o = mur_long(M, L, H, pan(5.42, L - .015, .015, H - .015, 5), 22, [breche(.82, 2.62, .28, .20, 65), breche(1.30, .98, .26, .17, 66), breche(4.35, 1.95, .22, .26, 67)], [fissure((1.02, 2.50), (1.90, 1.75), 75, .0036), fissure((3.74, 2.50), (4.22, 2.92), 76, .0036), fissure((4.30, 1.70), (4.62, .85), 77), fissure((2.66, 2.52), (2.25, 2.95), 78, .0030)], [(AX1 - .53, 0, AX1 + .53, 1.86 - SZ + .06)], .06); ENDUIT = E_
    return [Piece("axxam_mur_porte", o, son="terre", note="ouverture de la porte ancienne ; l'encadrement est dans les objets du couloir")]


FEN = (2.90, 2.20 - (Z0 - FZ), 3.25, 2.70 - (Z0 - FZ))       # slit of the gable, in the frame of the wall


@objet((AX1 - .10, AY0, Z0 - .02), (AX1 + .50, AY1, RIDGE + .20), (-.9, 14.6, 1.5), (3.2, 15.2, 1.6), (-.4, 13.4, 2.6), angle=74)
def axxam_pignon():
    M = Matrix(((0, 0, -1, AX1), (-1, 0, 0, AY1), (0, 1, 0, Z0), (0, 0, 0, 1))); L = AY1 - AY0; e, r = EAVE + .13 - Z0, RIDGE + .13 - Z0; o = paroi("mur", M, L, r, ENDUIT, [breche(1.15, 2.35, .34, .26, 81), breche(4.72, 2.72, .40, .28, 82), breche(5.95, 1.02, .26, .24, 83), breche(.62, .74, .18, .15, 84)], [FEN], .5, 23, onde=.016, pas=.16, fond="moellons", epais=.028, contour=[(0, 0), (L, 0), (L, e), (L / 2, r), (0, e)], tranche="argile_ikufan",
              fissures=[fissure((3.26, 2.24), (3.62, 1.10), 85, .0042), fissure((2.89, 2.78), (2.30, 3.36), 86, .0036), fissure((1.42, 2.20), (2.35, 1.30), 87, .0036), fissure((4.50, 2.50), (4.20, 1.62), 88, .0030), fissure((5.80, 1.24), (5.35, 2.05), 89)])
    y0, y1, zb, zh = AY1 - FEN[2], AY1 - FEN[0], Z0 + FEN[1], Z0 + FEN[3]; o.append(ais((AX1 + .02, y0 - .16, zh + .028), (AX1 + .02, y1 + .17, zh + .030), .16, .050, 4)); o.append(rondin((AX1 + .20, (y0 + y1) / 2, zb - .02), (AX1 + .20, (y0 + y1) / 2 + .01, zh + .02), .014, .013, 6, n=6, seg=8, noeuds=0))
    return [Piece("axxam_pignon", o, son="terre", note="fente d'aération : le rayon de lune entre par là")]


@objet((AX0 - .50, AY0, SZ - .10), (AX0 + .12, AY1, RIDGE + .20), (-1.0, 12.6, 1.0), (-4.3, 15.6, .9), (-2.6, 12.4, 1.8), angle=62, expo=.6)
def axxam_pignon_etable():
    M = Matrix(((0, 0, 1, AX0), (1, 0, 0, AY0), (0, 1, 0, SZ - .06), (0, 0, 0, 1))); L = AY1 - AY0; b = SZ - .06; e, r = EAVE + .08 - b, RIDGE + .08 - b
    return [Piece("axxam_pignon_etable", mur_nu("mur", M, [(0, 0), (L, 0), (L, e), (L / 2, r), (0, e)], .5, 12500, graine=7), son="pierre", note="pierres sèches")]


# ------------------------------------------------------------------ floors
def terre(x, y):
    """Beaten earth: worn hollow between the door, the hearth and the loom, a soft cove along the walls, the hearth pit."""
    n = np.vectorize(lambda a, b: .016 * noise.noise(Vector((a, b, 0))) + .009 * noise.noise(Vector((a * 3, b * 3, 4))) + .004 * noise.noise(Vector((a * 9, b * 9, 7))))(x, y); d = np.hypot(x - HX, y - HY); z = FZ + n - .105 * np.maximum(0, 1 - (d / .335) ** 4) ** .8
    t = np.clip((y - 11.6) / 5.2, 0, 1); z = z - .014 * np.exp(-((x - .55 * np.sin(t * 2.6)) / .38) ** 2) * (y < 17.2); m = np.minimum(np.minimum(AX1 - x, AY1 - y), np.where(np.abs(x) > .75, y - AY0, 9)); q = np.clip((-1.790 - x) / .055, 0, 1) * np.clip((YM + .05 - y) / .05, 0, 1); return z + .030 * np.exp(-np.clip(m, 0, 9) / .05) * (1 - q) - .034 * q * q * (3 - 2 * q)      # the earth stops against the kerb stones


@objet((XL - .06, AY0 - .60, FZ - .20), (AX1 + .04, AY1 + .04, FZ + .10), (-1.5, 11.9, 1.75), (1.0, 15.0, -.16), (.3, 12.6, 2.2), angle=60)
def axxam_sol():
    X, Y = lignes(XL - .03, AX1 + .03, .055, (-1.95, -1.86, -1.79, -.62, .62)), lignes(AY0 - .55, AY1 + .03, .055, (AY0 - .02, YM + .02)); o = [nappe("sol", terre, X, Y, "axxam_sol", lambda x, y: (y > AY0 - .02 or abs(x) < .62) and (x > -1.95 or y > YM + .02), 11000)]
    return [Piece("axxam_sol", o, son="terre", note="creux du foyer compris")]


def pave(x, y):
    n = np.vectorize(lambda a, b: noise.noise(Vector((a * 1.2, b * 1.2, 2))) * .022)(x, y); c = -2.76 + .03 * np.sin(y * 1.7); return SZ - .016 + relief("pave_etable", x, y) + n - .045 * np.exp(-((x - c) / .085) ** 2)


@objet((AX0 - .04, AY0 - .04, SZ - .20), (XL + .04, AY1 + .04, SZ + .10), (-2.95, 12.0, .95), (-3.35, 15.0, -.66), (-3.6, 12.2, 1.5), angle=58, expo=.6)
def axxam_sol_etable():
    t = TT + .045; X, Y = lignes(AX0 - .03, XL + .02, .030, (XB + .05, TX - t, TX + t)), lignes(AY0 - .03, AY1 + .03, .030, (YM, TY - t, TY + t)); o = [nappe("pave", pave, X, Y, "pave_etable", lambda x, y: (y < YM + .1 or x < XB + .05) and not (abs(x - TX) < t and abs(y - TY) < t), 14500)]
    return [Piece("axxam_sol_etable", o, son="pierre", note="rigole au milieu ; trou de %.2f m pour la trappe du sous-sol, centre (%.2f, %.2f)" % (2 * t, TX, TY))]


def taille(c, h, graine, r=.020, mat="pierre_meule", tris=500, creux=0.0):
    """Hewn stone: a box knocked about, worn in the middle."""
    c, h = np.array(c, float), np.array(h, float)
    g_ = random.Random(graine * 7 + 1); coins = []
    for q in range(7 if mat == "pierre_marche" else 0):                         # corners and edges knocked off with the hammer
        s = np.array([g_.choice((-1, 1)) for _ in range(3)], float); n = s * np.array([g_.uniform(.15, 1), g_.uniform(.15, 1), g_.uniform(.10, .8)]); n /= np.linalg.norm(n); coins.append((n, float(np.dot(n, s * h)) - g_.uniform(.014, .040)))
    def f(x, y, z):
        d = rbox(x, y, z, c, h, r)
        for n, l in coins:
            d = sinter(d, (x - c[0]) * n[0] + (y - c[1]) * n[1] + (z - c[2]) * n[2] - l, .006)
        d = d + .010 * bruit(x + graine, y, z, 5) + .005 * bruit(x, y + graine, z, 13, 1) + .0025 * bruit(x, y, z + graine, 34, 2); return d if not creux else np.maximum(d, z - (c[2] + h[2] - creux * np.exp(-((x - c[0]) / (h[0] * .9)) ** 2 - ((y - c[1]) / (h[1] * .55)) ** 2)))
    return solide(f, c - h - .02, c + h + .02, max(.008, float(h.min()) / 8), mat, tris, "pierre")


@objet((-2.72, AY0, SZ - .06), (-1.76, YM + .06, FZ + .06), (-3.75, 11.85, .55), (-2.2, 12.5, -.38), (-3.6, 12.9, 1.3), expo=.5)
def marche_etable():
    """Kerb of the living floor and the step down to the animals."""
    o, y, k = [], AY0 + .01, 0; m = "pierre_marche"; H_ = (0, .010, -.006, .006, -.010, .004)
    while y < YM - .02:
        l = min((.34, .27, .41, .25, .36, .3)[k % 6], YM + .04 - y); l = l if YM + .04 - y - l > .12 else YM + .04 - y; o.append(taille((-1.945 + .012 * (-1) ** k, y + l / 2, FZ - .113 + H_[k % 6] / 2), (.150, l / 2 - .005, .125 + H_[k % 6] / 2), k + 1, .016 + .006 * (k % 3), m, 500, .010)); y += l; k += 1
    y, k = AY0 + .02, 9
    while y < YM - .02:
        l = min((.29, .38, .24, .35, .31, .4)[k % 6], YM + .03 - y); l = l if YM + .03 - y - l > .12 else YM + .03 - y; o.append(taille((-1.955, y + l / 2, FZ - .372), (.150, l / 2 - .006, .138), k + 1, .022, m, 320)); y += l; k += 1
    o += [taille((-2.335, 12.18, SZ + .115), (.215, .275, .135), 31, .024, m, 1100, .024), taille((-2.315, 12.70, SZ + .108), (.200, .225, .128), 32, .028, m, 860, .018)]
    c = solide(lambda x, y, z: np.maximum(rbox(x, y, z, (-1.905, (AY0 + YM) / 2 + .02, (FZ + SZ) / 2 - .03), (.150, (YM - AY0) / 2 + .10, (FZ - SZ) / 2 - .010), .02) + .012 * bruit(x, y, z, 7) + .005 * bruit(x, y, z, 21, 1), np.maximum(AY0 - .015 - y, y - YM - .055)), (-2.10, AY0 - .06, SZ - .06), (-1.72, YM + .12, FZ + .01), .022, "argile_ikufan", 900, "terre"); uv_dominant(c, lambda a, x, y, z, n: ((y if a != 1 else x) / .8, (z if a != 2 else x) / .8)); o.append(c)      # earth packed behind and between them
    return [Piece("marche_etable", o, son="pierre", note="deux marches de 25 cm entre la maison et l'étable")]


# ------------------------------------------------------------------ low wall with the mangers, clay bench
def uv_dominant(o, regle):
    """UV by the dominant axis of each face. regle(axis, x, y, z, normal) -> (u, v) in metres / texture size."""
    me = o.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            lay.data[li].uv = regle(a, *me.vertices[me.loops[li].vertex_index].co, n)
    o["uv"] = 1; return o


MANGEOIRES = ((17.525, .275), (16.475, .275), (14.075, .275))
HM = FZ + .80


@objet((XB - .06, YM - .04, SZ - .10), (XL + .06, AY1 + .02, HM + .04), (.10, 13.5, 1.15), (-2.15, 15.7, .1), (.2, 12.6, 2.0), angle=58)
def axxam_muret():
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); w = .012 * bruit(x, y, z, 1.7) + .006 * bruit(x, y, z, 5.5, 1) + .0025 * bruit(x, y, z, 15, 2); d = rbox(x, y, z, ((XL + XB) / 2, (YM + AY1 + .3) / 2, (SZ - .3 + HM) / 2), ((XL - XB) / 2, (AY1 + .3 - YM) / 2, (HM - SZ + .3) / 2), .055)
        for yc, h in MANGEOIRES:
            d = scut(d, rbox(x, y, z, (XL - .10, yc, FZ + .27), (.5, h, .20), .06), .030)                                     # opening
        return np.maximum(np.maximum(d + w, SZ - .06 - z), y - AY1 - .005)
    o = solide(f, (XB - .03, YM - .03, SZ - .05), (XL + .03, AY1 + .01, HM + .03), .0190, "axxam_mur", 9500, "muret"); me = o.data; me.materials.append(material("moellons"))
    def regle(a, x, y, z, n):
        v = (z - FZ) / 2; return (y / 2, v) if a == 0 else (x / 2, v) if a == 1 else (y / 2, (HM - FZ + (XL - x)) / 2 if z > HM - .1 else (z - FZ + XL - x) / 2)
    uv_dominant(o, regle); lay = me.uv_layers.active
    for p in me.polygons:
        if p.center.x < XB + .055 and p.normal.x < -.70 or p.center.z < FZ - .05:
            p.material_index = 1
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co; lay.data[li].uv = (c.y / 2, c.z / 2)
    P = [o]
    for k, (yc, h) in enumerate(MANGEOIRES):                                       # a worn ash sill in each manger
        P.append(ais((XL - .055, yc - h - .05, FZ + .062), (XL - .055, yc + h + .05, FZ + .064), .095, .036, 50 + k))
    return [Piece("axxam_muret", P, son="terre", note="trois mangeoires : on voit l'étable au travers")]


# ------------------------------------------------------------------ rough carpentry
def ais(a, b, w, ep, graine, mat="bois_fume", n=8, gauchi=.4):
    """Sawn board with its wane: wandering edges, cupped, split ends. UV: V along the grain."""
    a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)); x = t.cross(up).normalized(); z = x.cross(t); r = random.Random(graine * 13 + 5); s = SIZE[mat]; N_ = lambda k, q: noise.noise(Vector((k * L * 1.3, graine * 1.9, q))); V, C = [], []; du, dv = r.random(), r.random(); ch = min(.004, ep * .16)
    for i in range(n + 1):
        k = i / n; l, d = -w / 2 + w * .045 * N_(k, 1) * 2, w / 2 + w * .045 * N_(k, 2) * 2; h = ep / 2 * (1 + .14 * N_(k, 3)); c = a.lerp(b, k) + z * (ep * .35 * N_(k, 5)); g = gauchi * ep * N_(k, 6); m = (l + d) / 2
        for u, v in ((l, -h + ch), (l + ch, -h), (d - ch, -h), (d, -h + ch), (d, h - ch), (d - ch, h), (m, h - ep * .06), (l + ch, h), (l, h - ch)):
            V.append(tuple(c + x * u + z * (v + g * u / (w / 2)) + t * (r.uniform(-1, 1) * .006 if i in (0, n) else 0)))
    m = 9; per = [0]
    for j in range(m):
        per.append(per[-1] + (Vector(V[(j + 1) % m]) - Vector(V[j])).length)
    F_, uv = [], []
    for i in range(n):
        for j in range(m):
            q = (i + 1) * m; F_.append((i * m + j, i * m + (j + 1) % m, q + (j + 1) % m, q + j)); uv.append([(per[j] / s + du, i / n * L / s + dv), (per[j + 1] / s + du, i / n * L / s + dv), (per[j + 1] / s + du, (i + 1) / n * L / s + dv), (per[j] / s + du, (i + 1) / n * L / s + dv)])
    for e in (0, n * m):
        F_.append(tuple(range(e, e + m))[::-1 if e == 0 else 1]); uv.append([((Vector(V[q]) - a).dot(x) / s + du, (Vector(V[q]) - a).dot(z) / s * .5 + dv) for q in F_[-1]])
    o = maille("ais", V, F_, [mat], [0] * len(F_), uv); c = (a + b) / 2
    if sum((p.center - c).dot(p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return lisser(o, 38)


@objet((AX0 - .25, AY0 - .25, EAVE - .30), (AX1 + .35, AY1 + .25, RIDGE + .15), (.4, 12.3, .5), (-.6, 15.6, 3.5), (1.9, 13.4, 1.0), angle=78, expo=.7)
def axxam_charpente():
    """Ridge, two purlins and thirty-four rafters, as they came out of the forest."""
    o = []
    for i in range(17):
        x = AX0 + .2 + i * .445
        for ya, s in ((AY0 - .1, 1), (AY1 + .1, -1)):
            o.append(rondin((x + R.uniform(-.03, .03), ya, toit(ya) + .040), (x + R.uniform(-.05, .05), AYM + s * .03, RIDGE + .035), .046, .036, i * 3 + s, n=9, seg=8, coude=.55, noeuds=1))
    o.append(rondin((AX0 - .2, AYM, RIDGE - .155), (AX1 + .2, AYM + .03, RIDGE - .145), .150, .135, 40, n=26, seg=14, coude=.18, noeuds=5))
    for k, y in enumerate((AY0 + 1.75, AY1 - 1.75)):
        o.append(rondin((AX0 - .2, y, toit(y) - .110), (AX1 + .2, y, toit(y) - .100), .102, .092, 47 + k, n=24, seg=12, coude=.24, noeuds=4))
    return [Piece("axxam_charpente", o, son="bois")]


def uv_fut(o, cx, cy):
    """Wraps wood round an upright trunk: grain along Z."""
    me = o.data; s = SIZE[o["mat"]]; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        ref = math.atan2(p.center.y - cy, p.center.x - cx)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; a = math.atan2(v.y - cy, v.x - cx); a += 2 * PI * round((ref - a) / (2 * PI)); lay.data[li].uv = (a * .15 / s, v.z / s)
    o["uv"] = 1; return o


def poteau(px, base, graine):
    """Forked ash trunk carrying the ridge, standing on a flat stone."""
    zf = RIDGE - .60; rnd = random.Random(graine); K = [(rnd.uniform(.5, 2.9), rnd.uniform(0, 6.28), rnd.uniform(.05, .075)) for _ in range(4)]
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); t = np.clip((z - base) / (zf - base), 0, 1); cx, cy = px + .030 * np.sin(t * 4.1 + graine) * t * (1 - t) * 3, AYM + .035 * np.sin(t * 3.3 + graine * 2) * (1 - t) * t * 3; X, Y = x - cx, y - cy; a = np.arctan2(Y, X); r = .150 - .030 * t + .022 * np.exp(-(z - base) / .10) + .006 * np.sin(a * 3 + z * 1.3 + graine) + .0035 * np.sin(a * 7 - z * 2.1)
        d = np.maximum(np.sqrt(X * X + Y * Y) - r, np.abs(z - (base + zf) / 2) - (zf - base) / 2)
        for zk, ak, rk in K:
            zk = zk + base; d = sunion(d, ellips(X, Y, z, (math.cos(ak) * .125, math.sin(ak) * .125, zk), (rk * .75, rk * .75, rk)), .05)
        for s in (-1, 1):
            d = sunion(d, capsule(x, y, z, (px, AYM, zf - .06), (px + .01 * s, AYM + s * .262, RIDGE - .185), .112, .082), .075)
        d = np.maximum(d, z - (toit(AYM + .24) - .045)); return d + .0045 * bruit(x, y, z * .35, 9) + .0022 * bruit(x, y, z * .25, 27, 1)
    o = solide(f, (px - .24, AYM - .40, base), (px + .24, AYM + .40, RIDGE - .02), .0165, "bois_fume", 5200, "poteau"); uv_fut(o, px, AYM); c = box((.17, .15, .135), (px, AYM, RIDGE - .355), "bois_fume", (.04, .02, .1), .008, 2); return [o, c]


@objet((-2.36, AYM - .42, SZ - .10), (-1.70, AYM + .42, RIDGE), (.6, 12.6, 1.2), (-2.05, 15.05, 1.9), (1.2, 13.4, 2.6), haut=True, angle=52, expo=.5)
def poteau_etable():
    return [Piece("poteau_etable", poteau(-2.05, SZ + .02, 3) + [taille((-2.05, AYM, SZ - .005), (.24, .25, .045), 41, tris=400)], son="bois", note="engagé dans le muret")]


@objet((1.60, AYM - .42, FZ - .10), (2.22, AYM + .42, RIDGE), (-.4, 12.5, 1.2), (1.9, 15.05, 1.9), (.4, 12.9, 2.6), haut=True, angle=52, expo=.5)
def poteau_foyer():
    return [Piece("poteau_foyer", poteau(1.9, FZ + .02, 8) + [taille((1.9, AYM, FZ - .005), (.25, .24, .045), 42, tris=400)], son="bois")]


@objet((AX0 - .20, AY0, 1.90), (-1.80, AY1, 2.18), (.3, 12.2, 1.0), (-2.9, 15.2, 2.05), (.5, 13.4, 1.4), angle=62, expo=.6)
def axxam_soupente():
    """Loft over the stable: round joists, boards laid loose, gaps between them."""
    o = []; r = random.Random(12)
    for i in range(12):
        y = AY0 + .1 + i * (AY1 - AY0 - .2) / 11; o.append(rondin((AX0 - .1, y, 2.005), (-1.92 + r.uniform(-.05, .05), y + r.uniform(-.03, .03), 2.012), .046, .041, 60 + i, n=9, seg=8, coude=.35, noeuds=1))
    x = AX0 + .02; k = 0
    while x < -2.06:
        w = r.uniform(.19, .30); w = min(w, -2.02 - x); y = AY0 + .03; c = [y] + sorted(AY0 + .1 + j * (AY1 - AY0 - .2) / 11 for j in r.sample((4, 5, 6, 7), 1)) + [AY1 - .03]
        for a, b in zip(c, c[1:]):
            o.append(ais((x + w / 2 + r.uniform(-.006, .006), a + .004, 2.075 + r.uniform(-.002, .006)), (x + w / 2 + r.uniform(-.006, .006), b - .004, 2.075 + r.uniform(-.002, .006)), w - r.uniform(.006, .018), .030, 200 + k, n=10)); k += 1
        x += w
    return [Piece("axxam_soupente", o, son="bois", note="grenier au-dessus de l'étable ; porte un adulte accroupi")]


@objet((-2.14, 12.06, FZ), (-1.46, 12.64, 2.50), (.55, 13.55, 1.1), (-1.8, 12.35, 1.1), (.9, 12.5, 2.4), haut=True)
def echelle_axxam():
    o = []; A, B = Vector((-1.55, 0, FZ + .004)), Vector((-2.00, 0, 2.45)); z = lambda t: A.lerp(B, t)
    for s in (-.19, .19):
        o.append(rondin(A + Vector((0, 12.35 + s * 1.10, 0)), B + Vector((0, 12.35 + s * .92, 0)), .030, .024, 80 + int(s * 100), n=14, seg=9, coude=.35, noeuds=3))
    for i in range(7):
        t = (i + .7) / 8; c = z(t); e = .19 * (1.10 - .18 * t); dz = R.uniform(-.015, .015); o.append(rondin(c + Vector((.030, 12.35 - e - .055, dz)), c + Vector((.030, 12.35 + e + .055, dz + R.uniform(-.012, .012))), .0175, .0160, 90 + i, n=6, seg=8, coude=.35, noeuds=1))
        for s in (-1, 1):
            o.append(ligature(c + Vector((.014, 12.35 + s * e, dz)), (0, .55 * s, 1), (.036, .044), 3, .0042, graine=i * 2 + s, seg=8))
    return [Piece("echelle_axxam", o, "libre", masse=9, son="bois", note="appuyée à la soupente : se grimpe, peut se déplacer")]


# ------------------------------------------------------------------ roof
def versant(ya, yb, graine, trou):
    """One slope: reeds seen from below, a hole where they fell and the round tiles show, broken ends hanging."""
    L = math.hypot(yb - ya, toit(ya) - toit(yb)); x0, x1 = AX0 - .28, AX1 + .30; n = lambda x, y: np.vectorize(lambda a, b: .020 * noise.noise(Vector((a * 1.3, b * 1.3, graine))) + .008 * noise.noise(Vector((a * 4, b * 4, graine))))(x, y); P = lambda x, s, d=0.0: (x, ya + (yb - ya) * s / L, toit(ya) + (toit(yb) - toit(ya)) * s / L + .100 + d); o = []
    X, S = lignes(x0, x1, .13), lignes(0, L, .10); T = SIZE["roseaux_fumes"]; V, F_, uv, idx = [], [], [], {}; r = random.Random(graine); tx, ts, rx, rs = trou; H = {}
    for j in range(int(rs * 2 / .019) + 2):                                          # ragged ends, reed by reed
        s = ts - rs + j * .019; q = 1 - ((s - ts) / rs) ** 2; H[j] = (s, tx - rx * math.sqrt(max(0, q)) + r.uniform(-.09, .09), tx + rx * math.sqrt(max(0, q)) + r.uniform(-.09, .09))
    V2 = [(a, b) for b in S for a in X if not (abs(a - tx) < rx + .14 and abs(b - ts) < rs + .06)]; ring = [(h[1], h[0] + e) for h in H.values() for e in (.001, .018)] + [(h[2], h[0] + e) for h in list(H.values())[::-1] for e in (.018, .001)]; k = len(V2); m = len(ring)
    W, _, Fo, *_ = delaunay_2d_cdt([Vector(p) for p in V2 + ring], [(k + i, k + (i + 1) % m) for i in range(m)], [], 0, 1e-5); W = [tuple(p) for p in W]; Z = n(np.array([p[0] for p in W]), np.array([p[1] for p in W])); V3 = [P(p[0], p[1], z) for p, z in zip(W, Z)]
    for f in Fo:
        c = (sum(W[i][0] for i in f) / 3, sum(W[i][1] for i in f) / 3)
        if not dedans(c, ring):
            F_.append(tuple(f)); uv.append([(W[i][0] / T, W[i][1] / T) for i in f])
    q = maille("roseaux", V3, F_, ["roseaux_fumes"], [0] * len(F_), uv)
    if sum(p.normal.z for p in q.data.polygons) > 0:
        q.data.flip_normals()
    o.append(q)
    for s, a, b in H.values():                                                    # broken reeds: short stubs, a few long ones hanging
        for x, sx in ((a, 1), (b, -1)):
            if r.random() < .42:
                l = r.uniform(.03, .10); p = [P(x - sx * .05, s + .010, -.002), P(x + sx * l, s + .010, -.004 - l * .10)]
                if r.random() < .30:
                    l2 = r.uniform(.12, .34); p.append((p[1][0] + sx * l2 * .45, p[1][1] + r.uniform(-.03, .03), p[1][2] - l2))
                o.append(tube(p, [.0085, .0080, .0062][:len(p)], "roseaux_fumes", 6))
    nx = int((x1 - x0) / .19)                                                     # the tiles above: full rows only over the hole, a plain skin elsewhere
    for i in range(int((tx - rx - .25 - x0) / .19), int((tx + rx + .25 - x0) / .19) + 1):
        for j in range(int((ts - rs - .2) / .34), int((ts + rs + .2) / .34) + 1):
            dos = i % 2; cx = x0 + .095 + i * .19; V, G = [], []
            for a in (0, 1):
                s = j * .34 - .05 + a * .42
                for u in range(9):
                    g = PI * u / 8; rr = .095 - .012 * a; V.append(P(cx + math.cos(g) * rr * 1.08, s + r.uniform(-.004, .004), .085 + (math.sin(g) * rr * .62 if dos else -math.sin(g) * rr * .55 + .050) + .012 * (1 - a)))
            t = make("tuile", V, [(u, u + 1, 10 + u, 9 + u) for u in range(8)], "terre_cuite"); m_ = t.modifiers.new("s", "SOLIDIFY"); m_.thickness = .012; m_.offset = 0; apply(t); o.append(lisser(t, 50))
    X, S = lignes(x0, x1, .8), lignes(0, L, .6); o.append(make("couverture", [P(a, b, .215) for b in S for a in X], [(j * len(X) + i, j * len(X) + i + 1, (j + 1) * len(X) + i + 1, (j + 1) * len(X) + i) for j in range(len(S) - 1) for i in range(len(X) - 1)], "terre_cuite"))
    if o[-1].data.polygons[0].normal.z < 0:
        o[-1].data.flip_normals()
    e = [P(a, b, d) for a, b in ((x0, 0), (x1, 0), (x1, L), (x0, L)) for d in (-.01, .215)]; o.append(make("rive", e, [(0, 2, 3, 1), (2, 4, 5, 3), (6, 0, 1, 7)], "terre_cuite")); return o


@objet((AX0 - .32, AY0 - .24, EAVE - .02), (AX1 + .36, AYM + .02, RIDGE + .36), (-.7, 15.6, .3), (-.2, 12.9, 3.0), (.8, 14.4, .8), angle=70, expo=.9)
def axxam_toit_avant():
    return [Piece("axxam_toit_avant", versant(AY0 - .2, AYM, 5, (1.62, 1.55, .30, .24)), son="roseaux", note="roseaux tombés : on voit le dessous des tuiles")]


@objet((AX0 - .32, AYM - .02, EAVE - .02), (AX1 + .36, AY1 + .24, RIDGE + .36), (.6, 14.6, .3), (-.8, 17.2, 3.0), (-.6, 15.4, .8), angle=70, expo=.9)
def axxam_toit_arriere():
    return [Piece("axxam_toit_arriere", versant(AY1 + .2, AYM, 9, (-1.35, 1.95, .42, .30)), son="roseaux")]


# ------------------------------------------------------------------ ikufan: person-high grain jars of raw clay
def seg2(u, v, a, b):
    """Distance in the plane to the segment a b."""
    dx, dy = b[0] - a[0], b[1] - a[1]; t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(u - a[0] - dx * t, v - a[1] - dy * t)


def akufi(k, y, w, h, rot, quart, jeu, couvercle):
    """Coil-built and smoothed by hand; hollow, with a bung hole at the foot, on the side of the house. quart, jeu: which face of which drawing (akufi.py) looks at the room."""
    import akufi as dessin
    T_ = dessin.TOUR; zp = [0, .03, .10, .33, .70, .885, .955, .975, 1.0]; rp = [.300, .325, .390, .490, .500, .435, .315, .300, .325]; zb = .115 * h; rb = .030; NU, NV = 336, 206
    a = np.linspace(-PI, PI, 7201); r_ = (np.abs(np.cos(a)) ** 4.6 + np.abs(np.sin(a)) ** 4.6) ** (-1 / 4.6); l = np.r_[0, np.cumsum(np.hypot(np.diff(r_ * np.cos(a)), np.diff(r_ * np.sin(a))))]; S = np.linspace(0, 1, NU + 1); A = np.interp(S * l[-1], l, a); C_, S_ = np.cos(A), np.sin(A); C_[[0, -1]], S_[[0, -1]] = -1, 0
    t = np.interp(np.linspace(0, 1, NV), [0, .06, .94, 1], [0, .045, .945, 1]); R_ = np.interp(t, zp, rp); R_ = np.convolve(np.pad(R_, 4, mode="edge"), np.ones(9) / 9, "valid") * w; e = np.interp(t, [0, .06, .80, .95, 1], [2.6, 4.6, 4.6, 2.1, 2.0])
    ray = lambda q: q[:, None] * (np.abs(C_)[None] ** e[:, None] + np.abs(S_)[None] ** e[:, None]) ** (-1 / e[:, None]); r = ray(R_); x, y_, z = r * C_, r * S_, np.repeat((t * h)[:, None], NU + 1, 1)
    b = .011 * bruit(x + k, y_, z, 2.6) + .0045 * bruit(x, y_ + k, z, 7.5, 1) + .0012 * bruit(x, y_, z + k, 24, 2); U = S[None] * T_ + dessin.FACE / 2 + quart * dessin.FACE; V_ = np.repeat((t * dessin.HAUT)[:, None], NU + 1, 1); d = relief("ikufan_releves", U + 0 * V_, V_ + jeu * dessin.HAUT) * 1.0
    p = (U + dessin.FACE / 2) % dessin.FACE - dessin.FACE / 2; p = (U % dessin.FACE) - dessin.FACE / 2
    for su in (-1, 1):                                                          # the breasts, on the shoulder
        g = np.hypot(p - su * dessin.SEIN[0], V_ - dessin.SEIN[1]); d = d + .036 * np.exp(-(g / .027) ** 2) + .006 * np.exp(-(g / .010) ** 2)
    r = r + (d - b) * np.clip(np.minimum(t / .03, 1), 0, 1)[:, None]; r[:, -1] = r[:, 0]; X = np.stack([r * C_, r * S_, z + (.004 * bruit(x, y_, 0 * z, 8)) * (t[:, None] > .97)], -1); X[:, -1] = X[:, 0]
    ri = np.maximum(ray(R_) - .036, .12 * w) - b * .8; ri[:, -1] = ri[:, 0]; I_ = np.stack([ri * C_, ri * S_, np.maximum(X[..., 2], .045)], -1); I_[:, -1] = I_[:, 0]
    m_ = (C_[None] > .5) & (np.hypot(X[..., 1], X[..., 2] - zb) < rb * 1.02); trou = np.zeros((NV - 1, NU), bool); trou[:] = m_[:-1, :-1] & m_[1:, :-1] & m_[:-1, 1:] & m_[1:, 1:]; bord = np.zeros((NV, NU + 1), bool)
    for i, j in np.argwhere(trou):
        bord[i:i + 2, j:j + 2] = True
    dedans = bord.copy(); ii, jj = np.nonzero(bord)
    for i, j in zip(ii, jj):                                                    # the rim of the hole is a true circle, a little chewed
        if not trou[max(i - 1, 0):i + 1, max(j - 1, 0):j + 1].all():
            a_ = math.atan2(X[i, j, 2] - zb, X[i, j, 1]); q = rb * (1 + .05 * math.sin(a_ * 5 + k)); X[i, j, 1:] = q * math.cos(a_), zb + q * math.sin(a_); I_[i, j, 1:] = q * .96 * math.cos(a_), zb + q * .96 * math.sin(a_)
    n = NU + 1; q4 = lambda i, j: (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); pleins = [(i, j) for i in range(NV - 1) for j in range(NU) if not trou[i, j]]
    ext = make("akufi", X.reshape(-1, 3), [q4(i, j) for i, j in pleins], "ikufan_releves", True, np.stack([(U + 0 * V_) / T_, (V_ + jeu * dessin.HAUT) / T_], -1).reshape(-1, 2).tolist())
    N_ = NV * n; milieu = (X[-1] + I_[-1]) / 2 + np.array((0, 0, .007)); W = list(I_.reshape(-1, 3)) + list(X.reshape(-1, 3)) + list(milieu) + [np.array((0, 0, 0.)), np.array((0, 0, .045))]; UV = [(S[j % n] * 2.4 + k * .37, float(I_[j // n, j % n, 2]) / .8) for j in range(N_)] * 2 + [(S[j] * 2.4 + k * .37, h / .8 + .03) for j in range(n)] + [(.5, -.3), (.5, -.2)]; M_ = 2 * N_
    F_ = [q4(i, j)[::-1] for i, j in pleins if I_[i + 1, j, 2] > .0451] + [f for j in range(NU) for f in ((N_ + (NV - 1) * n + j, N_ + (NV - 1) * n + j + 1, M_ + j + 1, M_ + j), (M_ + j, M_ + j + 1, (NV - 1) * n + j + 1, (NV - 1) * n + j))]; bas = max(i for i in range(NV) if I_[i, 0, 2] <= .0451)
    F_ += [(M_ + n, N_ + j + 1, N_ + j) for j in range(NU)] + [(M_ + n + 1, bas * n + j, bas * n + j + 1) for j in range(NU)]
    for i, j in np.argwhere(trou):
        for (a_, b_), (c, e_) in (((i, j), (i, j + 1)), ((i, j + 1), (i + 1, j + 1)), ((i + 1, j + 1), (i + 1, j)), ((i + 1, j), (i, j))):
            u, v = (i - 1, j) if a_ == c == i else (i + 1, j) if a_ == c else (i, j + 1) if b_ == e_ == j + 1 else (i, j - 1)
            if not trou[u, v]:
                F_.append((N_ + a_ * n + b_, N_ + c * n + e_, c * n + e_, a_ * n + b_))
    inte = make("dedans", W, F_, "argile_ikufan", True, UV); bm = bmesh.new(); bm.from_mesh(inte.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(inte.data); bm.free()
    bpy.ops.object.select_all(action="DESELECT"); inte.select_set(True); ext.select_set(True); bpy.context.view_layer.objects.active = ext; bpy.ops.object.join(); souder(ext, 2e-6); lisser(ext, 60); amincir(ext, .22); amincir(ext, 10900 / sum(len(p.vertices) - 2 for p in ext.data.polygons)); o = [ext]
    P = Matrix.Translation((-2.27, y, HM - .012)) @ Matrix.Rotation(rot, 4, "Z"); out = [Piece("akufi_%d" % k, poser(o, M=P), masse=140, son="terre", note="creux, vide : on peut y cacher un objet" + ("" if couvercle else " ; ouvert, son couvercle a disparu"))]
    g = arrondi([(0, .062), (.012, .062), (.0215, .055), (.0200, .030), (.0270, 0), (.0245, -.040), (0, -.040)], [0, .004, .006, .008, .003, .003, 0], 2); b = tour(g, "bois_fume", 16); M = P @ Matrix.Translation((w * .425, 0, zb)) @ Ry(PI / 2); lin = tube([(math.cos(a) * (.0265 + .002 * math.sin(a * 5)), math.sin(a) * .0265, .003 + .003 * math.sin(a * 3)) for a in np.linspace(0, 2 * PI, 15)], .0055, "jute", 6, cap=False)
    out.append(Piece("akufi_%d_bonde" % k, poser([b, lin], M=M), "libre", masse=.08, son="bois", note="bonde du trou de vidange : tirée, le grain coule"))
    if couvercle:
        r = .345 * w
        def c(x, y_, z):
            x, y_, z = np.broadcast_arrays(x, y_, z); q = np.hypot(x, y_ * 1.02); d = np.maximum(q - r - .006 * bruit(x, y_, 0 * z + k, 9), np.abs(z - .013) - .012 - .0016 * bruit(x + k, y_, z, 14)); d = np.maximum(d, .010 - np.sqrt((np.maximum(q - r + .008, 0)) ** 2 + 0) * 0 - .02)
            for g_ in (-.31, .36):
                d = scut(d, np.maximum(np.abs(x - g_ * r - .003 * np.sin(y_ * 20)) - .0014, -(z - .012) - .02), .0020)
            t_ = rbox(x, y_, z, (0, 0, .034), (r * .80, .021, .0125), .006); return np.minimum(d, t_ + .0010 * bruit(x, y_, z, 30))
        q = solide(c, (-r - .01, -r - .01, 0), (r + .01, r + .01, .048), .0062, "cedre", 1100, "couvercle"); boxuv(q); out.append(Piece("akufi_%d_couvercle" % k, poser([q], M=P @ Matrix.Translation((.006, -.004, h + .0035)) @ Rz(.5 + k)), "libre", masse=1.6, son="bois", note="se soulève de 7 cm puis glisse de côté"))
    return out


@objet((-2.64, 17.42, HM - .06), (-1.90, 18.10, 1.90), (-.45, 16.55, 1.25), (-2.27, 17.70, 1.15), (-.7, 17.9, 2.0), haut=True, angle=44, fond=("akufi_2",))
def akufi_1():
    return akufi(1, 17.75, .62, 1.12, .05, 2, 0, True)


@objet((-2.66, 16.59, HM - .06), (-1.88, 17.32, 1.95), (-.35, 15.75, 1.25), (-2.27, 16.95, 1.18), (-.6, 17.3, 2.0), haut=True, angle=44)
def akufi_2():
    return akufi(2, 16.95, .66, 1.215, -.04, 3, 1, True)


@objet((-2.64, 13.66, HM - .06), (-1.92, 14.34, 1.86), (-.45, 12.85, 1.35), (-2.27, 14.00, 1.10), (-.5, 14.4, 2.1), haut=True, angle=46)
def akufi_3():
    return akufi(3, 14.0, .60, 1.12, .03, 2, 1, False)


@objet((-2.60, 12.98, HM - .06), (-1.94, 13.62, 1.72), (-.75, 12.10, 1.35), (-2.27, 13.30, 1.08), (-.5, 13.4, 2.1), haut=True, angle=46)
def akufi_4():
    return akufi(4, 13.3, .56, .925, -.05, 0, 0, True)


# ------------------------------------------------------------------ clay bench with two niches
@objet((2.54, 15.32, FZ - .10), (3.24, 18.24, FZ + .46), (1.0, 15.7, .95), (2.8, 16.8, .05), (1.3, 17.3, 1.6), angle=56)
def axxam_banquette():
    y0, y1 = 15.37, 18.20
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); d = rbox(x, y, z, (2.92, (y0 + y1) / 2, FZ + .16), (.335, (y1 - y0) / 2, .26), .045)
        for yc in (16.18, 17.42):
            a = np.maximum(np.abs(y - yc) - .20, (FZ + .045) - z); v = np.maximum(a, np.where(z > FZ + .18, np.hypot(y - yc, z - FZ - .18) - .20, a) if True else a); d = scut(d, np.maximum(np.maximum(np.where(z > FZ + .13, np.hypot((y - yc) / 1.0, (z - FZ - .13) * 1.15) - .20, np.abs(y - yc) - .20), FZ + .045 - z), x - 3.02), .022)
        d = d + .010 * bruit(x, y, z, 2.2) + .0050 * bruit(x, y, z, 7, 1) + .0018 * bruit(x, y, z, 22, 2); return np.maximum(np.maximum(d, x - AX1 - .02), FZ - .05 - z)
    o = solide(f, (2.56, y0 - .02, FZ - .05), (AX1 + .02, y1 + .02, FZ + .44), .0170, "argile_ikufan", 6500, "banquette"); uv_dominant(o, lambda a, x, y, z, n: ((y if a != 1 else x) / .8, (z if a != 2 else z + 3.2 - x) / .8)); return [Piece("axxam_banquette", [o], son="terre", note="deux niches ouvertes sous l'assise, 40 cm de profondeur : cachettes")]


# ------------------------------------------------------------------ hearth
def cendres(x, y):
    d = np.hypot(x - HX, y - HY); return FZ - .100 + .070 * np.exp(-(d / .17) ** 2) + np.vectorize(lambda a, b: .014 * noise.noise(Vector((a * 9, b * 9, 1))) + .007 * noise.noise(Vector((a * 26, b * 26, 1))) + .003 * noise.noise(Vector((a * 70, b * 70, 1))))(x, y) + .03 * np.clip((d - .25) / .10, 0, 1)


@objet((HX - .60, HY - .60, FZ - .20), (HX + .60, HY + .60, FZ + .18), (.42, 13.75, .55), (HX, HY, -.12), (.55, 15.4, 1.0), expo=.1)
def foyer():
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); X, Y = x - HX, y - HY; a = np.arctan2(Y, X); q = np.hypot(X, Y); r = .372 + .010 * np.sin(a * 2 + 1) + .006 * np.sin(a * 5); d = np.sqrt((q - r) ** 2 + ((z - FZ - .004) * .92) ** 2) - (.046 + .006 * np.sin(a * 3 + 2)); d = scut(d, np.maximum(np.abs(a - 2.2 - .05 * np.sin(z * 50)) * .37 - .0035, FZ - z), .003)
        for k in range(3):
            g = k * 2 * PI / 3 + .5; cx, cy = math.cos(g) * .195, math.sin(g) * .195; b = capsule(X, Y, z, (cx * 1.12, cy * 1.12, FZ - .09), (cx * .93, cy * .93, FZ + .085), .060, .040); d = np.minimum(d, b)
        return d + .0050 * bruit(x, y, z, 11) + .0022 * bruit(x, y, z, 31, 1)
    o = [solide(f, (HX - .45, HY - .45, FZ - .15), (HX + .45, HY + .45, FZ + .14), .0085, "argile_ikufan", 6500, "bord")]; X = np.linspace(HX - .345, HX + .345, 44); boxuv(o[0]); me = o[0].data; me.materials.append(material("charbon_bois"))
    for p in me.polygons:                                                       # the inner side is burnt black
        d = math.hypot(p.center.x - HX, p.center.y - HY); p.material_index = 1 if d < .355 and p.normal.x * (HX - p.center.x) + p.normal.y * (HY - p.center.y) > .25 * d and d > .28 or d < .20 and p.center.z < FZ + .02 else 0
    o.append(nappe("cendres", cendres, X, X + HY - HX, "cendre_fine", lambda x, y: math.hypot(x - HX, y - HY) < .355))
    r = random.Random(5); co = lambda q, a: (HX + math.cos(a) * q, HY + math.sin(a) * q); z_ = lambda x, y: float(cendres(np.array([[x]]), np.array([[y]]))[0, 0]); B, L = [], []
    for k in range(5):
        a = k * 1.27 + .2; d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((HX, HY, FZ + .012)); l = r.uniform(.36, .54); q = rondin(c + d * .045, c + d * l + Vector((0, 0, .055 if l > .42 else .005)), .030, .024, 100 + k, n=11, seg=10, coude=.55, noeuds=2); me = q.data; me.materials.append(material("charbon_bois")); lay = me.uv_layers.active
        for p in me.polygons:
            if math.hypot(p.center.x - HX, p.center.y - HY) < l * (.52 + .10 * math.sin(p.center.z * 90 + k)):
                p.material_index = 1
                for li in p.loop_indices:
                    u = lay.data[li].uv; lay.data[li].uv = (u[0] * 3.3, u[1] * 3.3)
        L.append(q)
    for k in range(64):
        a, q = r.random() * 6.28, abs(r.gauss(0, .075)); x, y = co(q, a); t = r.uniform(.011, .027); B.extend(poser([gravat(t, 300 + k, "braise_vive" if r.random() < .74 else "charbon_bois", r.uniform(.55, .85), 44)], (x, y, z_(x, y) + t * r.uniform(.05, .55)), r.random() * 6))
    for k in range(20):
        x, y = co(r.uniform(.12, .30), r.random() * 6.28); t = r.uniform(.006, .014); B.extend(poser([gravat(t, 400 + k, "charbon_bois", .6, 30)], (x, y, z_(x, y) + t * .2), r.random() * 6))
    return [Piece("foyer", o, son="terre", note="trois supports d'argile (inyen) pour la marmite"), Piece("foyer_buches", L, son="bois"), Piece("foyer_braises", B, son="gravier", note="matière lumineuse : braise_vive, à faire palpiter")]


# ------------------------------------------------------------------ pottery
def poterie(pr, ray, tex, H, k=1.0, z0=-.26, z1=1.0, seg=38, seed=1.0, wob=.006, n=2):
    """Hand-built pot: profile, worn lip, painted decoration wrapped round it."""
    c = lathe(arrondi(pr, ray, n), tex, seg, name="pot", wob=wob, seed=seed)
    for v in c.data.vertices:                                                  # not quite round, not quite straight
        a = math.atan2(v.co.y, v.co.x); q = 1 + .014 * math.sin(a * 2 + seed * 3) + .006 * math.sin(a * 3 + seed); v.co.x *= q; v.co.y *= q; v.co.x += .018 * v.co.z * math.sin(seed * 5)
        d = math.hypot(math.atan2(math.sin(a - seed * 2), math.cos(a - seed * 2)) * .05, v.co.z - H); v.co.z -= .010 * H * 2 * math.exp(-(d / .012) ** 2)
    c.data.update(); return enrouler(c, z0 * H, z1 * H, k)


def anse(P, r, tex, H, z0=-.26, z1=1.0, k=1.0, plat=1.45):
    """Pulled handle, thicker where it is pressed on."""
    S = spline(P, 5); n = len(S); a = tube(S[::1], [r * (1 + .55 * (abs(2 * i / (n - 1) - 1)) ** 6) for i in range(n)], tex, 9, flat=plat); return enrouler(a, z0 * H, z1 * H, k)


def amphore(s, tex="poterie_jarre", seed=1.0):
    """Water jar with two handles, as carried on the back from the spring."""
    H = .545; pr = [(0, .006), (.050, .006), (.056, 0), (.066, .004), (.128, .115), (.163, .245), (.142, .352), (.074, .430), (.0530, .485), (.0535, .515), (.0640, .543), (.0615, .546), (.0560, .543), (.0440, .512), (.0430, .485), (.062, .430), (.130, .350), (.150, .245), (.115, .115), (.050, .018), (0, .016)]; ra = [0, .002, .003, .006, .06, .07, .05, .03, .02, .02, .002, .002, .004, .02, .02, .03, .05, .07, .06, .02, 0]
    o = [poterie(pr, ra, tex, H, seed=seed)] + [anse([(q * .050, 0, .490), (q * .100, 0, .512), (q * .158, 0, .470), (q * .176, 0, .395), (q * .150, 0, .318)], .0125, tex, H) for q in (-1, 1)]; return poser(o, M=Matrix.Scale(s, 4))


def cruche(s, tex="poterie_kabyle", seed=2.0):
    """Round jug with one handle and a pinched lip."""
    H = .430; pr = [(0, .006), (.052, .006), (.058, 0), (.068, .004), (.140, .090), (.158, .185), (.120, .285), (.062, .340), (.054, .372), (.068, .428), (.0655, .431), (.060, .428), (.044, .372), (.052, .340), (.108, .283), (.146, .185), (.128, .092), (.050, .018), (0, .016)]; ra = [0, .002, .003, .006, .06, .07, .05, .02, .02, .002, .002, .003, .02, .02, .05, .07, .06, .02, 0]
    c = poterie(pr, ra, tex, H, seed=seed)
    for v in c.data.vertices:
        t = max(0, (v.co.z - .37) / .06); a = math.atan2(v.co.y, v.co.x); v.co.y *= 1 - .16 * t * math.cos(a) ** 2; v.co.x += .016 * t * math.exp(-(a / .5) ** 2); v.co.z += .010 * t * math.exp(-(a / .45) ** 2)
    c.data.update(); return poser([c, anse([(-.055, 0, .392), (-.110, 0, .405), (-.158, 0, .345), (-.160, 0, .275), (-.138, 0, .235)], .0125, tex, H)], M=Matrix.Scale(s, 4))


def pansue(s, tex="terre_cuite", seed=3.0):
    """Wide-mouthed oil or fat jar, plain clay, two lugs."""
    H = .480; pr = [(0, .006), (.080, .006), (.088, 0), (.098, .005), (.160, .120), (.185, .250), (.160, .370), (.112, .425), (.106, .445), (.122, .478), (.119, .482), (.112, .478), (.094, .445), (.100, .422), (.148, .366), (.172, .250), (.148, .122), (.080, .020), (0, .018)]; ra = [0, .002, .003, .006, .07, .08, .05, .02, .01, .002, .002, .003, .02, .02, .05, .08, .07, .02, 0]
    o = [poterie(pr, ra, tex, H, 3.0 if tex == "terre_cuite" else 1.0, -.1, .95 if tex == "terre_cuite" else 1.0, seed=seed)] + [anse([(q * .118, 0, .415), (q * .168, 0, .432), (q * .196, 0, .385), (q * .176, 0, .330)], .0135, tex, H) for q in (-1, 1)]; return poser(o, M=Matrix.Scale(s, 4))


def ecuelle(r, h, tex="poterie_kabyle", seed=1.0, seg=40):
    """Bowl, painted inside."""
    pr = [(0, .0050), (r * .40, .0050), (r * .44, 0), (r * .50, .003), (r * .86, h * .58), (r, h - .001), (r * .985, h + .0015), (r * .955, h - .001), (r * .81, h * .60), (r * .44, h * .16 + .004), (0, h * .13 + .004)]; o = lathe(arrondi(pr, [0, .001, .002, .004, r * .3, .001, .0015, .002, r * .3, r * .2, 0], 2), tex, seg, name="bol", wob=.003, seed=seed); me = o.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:                                                      # U round, V from the rim to the middle
        ref = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; q = math.hypot(v.x, v.y); a = math.atan2(v.y, v.x) if q > 1e-5 else ref; a += 2 * PI * round((ref - a) / (2 * PI)); lay.data[li].uv = ((a / PI, .10 + .85 * min(1, q / r)) if tex.startswith("poterie") else ((v.x + .5 * v.z) / SIZE[tex] + .31, v.y / SIZE[tex] + .1) if tex == "cedre" else (a * r * .5 / SIZE[tex], q / SIZE[tex]))      # wood: sawn from one plank, straight grain
    o["uv"] = 1; return [o]


TERRE = dict(son="terre cuite", note="creuse ; peut se briser")
BZ = FZ + .425                                               # top of the bench
sol = lambda x, y: float(terre(np.array([[x]]), np.array([[y]]))[0, 0])


@objet((-2.90, 12.28, 2.06), (-2.22, 16.60, 2.75), (-.9, 14.7, 2.35), (-2.5, 16.05, 2.28), (-1.0, 15.9, 3.1), angle=38, expo=.6)
def jarres_soupente():
    z = 2.0945; return [Piece("jarre_1", poser(cruche(1.12, seed=1.3), (-2.50, 12.50, z), 1), "libre", masse=3.2, **TERRE), Piece("jarre_2", poser(amphore(1.08, seed=2.1), (-2.45, 15.90, z), 2.2), "libre", masse=5.0, **TERRE), Piece("jarre_3", poser(pansue(.80, seed=.7), (-2.62, 16.40, z), .4), "libre", masse=3.6, **TERRE)]


@objet((2.64, 15.58, BZ - .02), (3.12, 18.00, BZ + .62), (1.45, 16.15, .85), (2.88, 17.0, .50), (1.5, 17.7, 1.5), angle=46)
def jarres_banquette():
    z = BZ + .004; return [Piece("jarre_4", poser(cruche(1.05, "poterie_kabyle", 4.4), (2.88, 17.80, z), .3), "libre", masse=2.8, **TERRE), Piece("jarre_5", poser(amphore(1.03, seed=5.2), (2.85, 17.25, z), 1.2), "libre", masse=4.6, **TERRE), Piece("jarre_6", poser(pansue(.72, seed=6.1), (2.90, 15.75, z), 2.0), "libre", masse=2.9, **TERRE)]


@objet((2.10, 11.80, FZ - .03), (3.05, 12.62, FZ + .72), (1.25, 13.25, .85), (2.58, 12.20, .14), (1.2, 12.3, 1.6), angle=44)
def jarres_sol():
    return [Piece("jarre_7", poser(amphore(1.25, seed=7.7), (2.75, 12.32, sol(2.75, 12.32) + .002), .8), "libre", masse=7.5, **TERRE), Piece("jarre_8", poser(pansue(1.12, "poterie_jarre", 8.3), (2.33, 12.05, sol(2.33, 12.05) + .002), 2.0), "libre", masse=6.8, **TERRE)]


@objet((-1.30, 15.10, FZ - .03), (-.10, 15.95, FZ + .34), (-.30, 14.45, .55), (-.80, 15.52, -.08), (-1.5, 14.9, .9), angle=36)
def jarre_renversee():
    """Knocked over, the barley ran out: someone, or something, went by."""
    r = random.Random(9); s = .86; o = poser(cruche(s, "poterie_kabyle", 9.9), M=Matrix.Translation((-1.10, 15.62, FZ + .0)) @ Rz(-.35) @ Ry(math.radians(98))); z = min(v.co.z for q in o for v in q.data.vertices); o = poser(o, (0, 0, sol(-.95, 15.6) + .001 - z)); lev = [v.co for v in o[0].data.vertices]; G = []; bx, by = -1.10 + .43 * s * math.cos(-.35), 15.62 + .43 * s * math.sin(-.35); V, F_ = [], []
    def grain(p, d, l, e):                                                     # one grain: a small spindle
        d = d.normalized(); x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); y = d.cross(x); k = len(V); V.extend([p - d * l, p + d * l] + [p + x * math.cos(a) * e + y * math.sin(a) * e for a in (0, 2.09, 4.19)]); F_.extend([(k, k + 2 + (i + 1) % 3, k + 2 + i) for i in range(3)] + [(k + 1, k + 2 + i, k + 2 + (i + 1) % 3) for i in range(3)])
    tas = lambda x, y: .050 * math.exp(-(((x - bx - .075) * .90 + (y - by) * -.3) / .088) ** 2 - (((y - by) + .3 * (x - bx - .075)) / .070) ** 2) * (1 + .30 * noise.noise(Vector((x * 26, y * 26, 4)))); k = 0
    while k < 1320:                                                            # a few grains on the heap, the others thick along its edge, thinner and thinner away from it
        x, y = bx + .075 + r.uniform(-.36, .40), by + r.uniform(-.34, .32); h_ = tas(x, y); d = math.sqrt(max(0, math.log(.050 / max(h_, 1e-30)))) - 1.70
        if k < 330 and h_ < .0040 or k >= 330 and (d < -.30 or r.random() > math.exp(-max(0, d) / .34) * (.55 + .9 * noise.noise(Vector((x * 19, y * 19, 8))) + (d < .15) * .4)):
            continue
        grain(Vector((x, y, sol(x, y) + h_ + .0010 + .0016 * r.random())), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .35))), r.uniform(.0030, .0042), r.uniform(.0013, .0018)); k += 1
    g = make("grains", V, F_, "grain_orge", True); boxuv(g); X = np.linspace(bx - .16, bx + .36, 46); Y = np.linspace(by - .24, by + .22, 42); n = nappe("tas", np.vectorize(lambda x, y: sol(x, y) + tas(x, y) - .0030), X, Y, "grain_orge", lambda x, y: tas(x, y) > .0022, 1500)
    return [Piece("jarre_9", o, "libre", masse=2.4, **TERRE), Piece("grain_repandu", [g, n], son="gravier", note="orge répandue : crisse sous les pas")]


@objet((.14, 13.80, FZ - .03), (.76, 14.40, FZ + .14), (-.10, 13.30, .42), (.45, 14.1, -.08), (.0, 14.7, .8))
def plat_bois():
    """Great ash-wood dish for rolling couscous, split and stapled."""
    o = ecuelle(.272, .096, "cedre", 2.0, 52); z = sol(.45, 14.1) + .003
    for k, a in enumerate((.34, .42, .50)):                                       # wire staples across the split
        o.append(tube([(math.cos(1.1) * .272 * q * 1.02 - math.sin(1.1) * d, math.sin(1.1) * .272 * q * 1.02 + math.cos(1.1) * d, h_) for q, d, h_ in ((a + .32, -.014, .046 + k * .013), (a + .325, -.014, .0535 + k * .013), (a + .325, .014, .0535 + k * .013), (a + .32, .014, .046 + k * .013))], .0011, "fer_rouille", 5))
    c1, s1 = math.cos(1.1), math.sin(1.1); f = lambda q, d, up: (c1 * .272 * q - s1 * d, s1 * .272 * q + c1 * d, .096 * (.16 + .84 * max(0, (q - .44) / .56) ** 1.55) + .0042 + up); C = [(q, .0045 * noise.noise(Vector((q * 26, 0, 3))), .0012 * min(1, (q - .30) * 9) * (1 - .3 * noise.noise(Vector((q * 60, 0, 1))))) for q in np.linspace(.32, .955, 26)]      # the split itself, from the rim inwards
    V = [f(q, d + e * w, .0012) for q, d, w in C for e in (-1, 1)]; from mathutils.bvhtree import BVHTree as B_; t_ = arbre(o[0]); V = [(a, b, (t_.ray_cast(Vector((a, b, .2)), Vector((0, 0, -1)))[0] or Vector((0, 0, h_))).z + .0003) for a, b, h_ in V]; o.append(make("fente", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(C) - 1)], "noir"))
    return [Piece("plat_bois", poser(o, M=Matrix.Translation((.45, 14.1, z + .004)) @ Rx(.02) @ Rz(.7)), "libre", masse=1.9, son="bois", note="plat à rouler le couscous")]


@objet((1.70, 14.20, FZ - .03), (3.04, 16.95, BZ + .14), (2.05, 16.25, .72), (2.85, 16.75, .32), (2.1, 17.2, 1.1), angle=26)
def bols():
    z = BZ + .004; return [Piece("bol_1", poser(ecuelle(.160, .098, seed=1), (2.85, 16.75, z)), "libre", masse=.9, **TERRE), Piece("bol_2", poser(ecuelle(.140, .088, seed=2), M=Matrix.Translation((2.853, 16.752, z + .0400)) @ Rx(.05)), "libre", masse=.7, **TERRE), Piece("bol_3", poser(ecuelle(.112, .068, "terre_cuite", 3), (1.85, 14.35, sol(1.85, 14.35) + .003)), "libre", masse=.5, **TERRE)]


def mesbah(becs):
    """Oil lamp on a tall foot: saucer, pedestal, cup with pinched spouts. Local origin on the ground."""
    B = [(i - (becs - 1) / 2) * .85 for i in range(becs)]
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); q = np.hypot(x, y); r = np.interp(z, [0, .006, .014, .030, .050, .090, .108, .126, .137], [.052, .057, .050, .026, .0165, .0180, .032, .050, .053]).astype(F); d = np.maximum((q - r) * .80, np.maximum(-z, z - .1370))
        for a in B:
            c, s = math.cos(a), math.sin(a); d = sunion(d, capsule(x, y, z, (c * .040, s * .040, .123), (c * .090, s * .090, .1330), .0150, .0085), .010)
        d = scut(d, np.maximum(q - np.interp(z, [.112, .126, .145], [.006, .043, .050]).astype(F), .112 - z), .003)
        for a in B:
            c, s = math.cos(a), math.sin(a); d = scut(d, capsule(x, y, z, (c * .030, s * .030, .1330), (c * .100, s * .100, .1420), .0088, .0052), .002)
        return d + .0006 * bruit(x, y, z, 60)
    o = [solide(f, (-.062, -.10, 0), (.105, .10, .140), .0022, "poterie_kabyle", 3600, "mesbah")]; enrouler(o[0], -.02, .185); o.append(tour([(0, .1185), (.024, .1183), (.034, .1190)], "the", 24))
    for i, a in enumerate(B):
        c, s = math.cos(a), math.sin(a); o.append(tube([(c * .040, s * .040, .1195), (c * .070, s * .070, .1290), (c * .0905, s * .0905, .1345), (c * .0975, s * .0975, .1410), (c * .0985, s * .0985, .1465)], [.0026, .0026, .0025, .0022, .0014], "meche", 6))
    return o


@objet((2.58, 16.15, BZ - .02), (2.98, 16.55, BZ + .26), (2.10, 15.95, .62), (2.80, 16.35, .37), (2.2, 16.8, .95), expo=.2)
def lampe_huile_1():
    return [Piece("lampe_huile_1", poser(mesbah(3), M=Matrix.Translation((2.80, 16.35, BZ + .004)) @ Rz(PI) @ Matrix.Scale(1.45, 4)), "libre", masse=.8, son="terre cuite", note="trois becs ; flammes au bout des mèches")]


@objet((.44, 14.58, FZ - .02), (.74, 14.90, FZ + .18), (.20, 14.20, .20), (.62, 14.75, -.09), (.2, 15.1, .4), expo=.2)
def lampe_huile_2():
    return [Piece("lampe_huile_2", poser(mesbah(1), M=Matrix.Translation((.62, 14.75, sol(.62, 14.75) + .002)) @ Rz(2.4)), "libre", masse=.35, son="terre cuite", note="un seul bec, éteinte : le joueur peut la prendre et l'allumer au foyer")]


@objet((2.66, 15.94, BZ - .02), (2.84, 16.18, BZ + .16), (2.35, 15.78, .52), (2.745, 16.06, .32), (2.4, 16.35, .75), angle=18, expo=.1)
def bougies_axxam():
    return [Piece("bougie_axxam_1", poser(bougie(.115, .0140, 21), (2.72, 16.10, BZ + .003)), "libre", masse=.06, son="cire"), Piece("bougie_axxam_2", poser(bougie(.066, .0140, 22), (2.77, 16.02, BZ + .003)), "libre", masse=.04, son="cire")]


@objet((HX - .12, HY + .46, FZ - .03), (HX + .32, HY + .86, FZ + .26), (.62, 14.85, .38), (HX + .10, HY + .66, -.05), (.7, 15.7, .8), expo=.5)
def marmite():
    """Round-bottomed cooking pot, black with years of fire, and its lid."""
    pr = [(0, .000), (.050, .003), (.105, .030), (.138, .085), (.128, .145), (.104, .172), (.103, .180), (.116, .192), (.113, .195), (.106, .193), (.092, .180), (.093, .171), (.117, .142), (.126, .086), (.096, .038), (.045, .013), (0, .010)]; c = poterie(pr, [0, .02, .04, .04, .03, .008, .004, .002, .002, .003, .008, .008, .03, .04, .04, .02, 0], "charbon_bois", .195, 3.0, 0, 1.0, 34, 3.3, .004, 1); o = [c]; lay = c.data.uv_layers.active
    for p in c.data.polygons:                                                  # the texture ran into streaks at the middle of the bottom
        if math.hypot(p.center.x, p.center.y) < .098 and abs(p.normal.z) > .55:
            for l in p.loop_indices:
                v = c.data.vertices[c.data.loops[l].vertex_index].co; lay.data[l].uv = (.31 + v.x / .195, .17 + v.y / .195)
    for q in (-1, 1):
        o.append(anse([(q * .121, -.030, .140), (q * .150, -.022, .152), (q * .158, 0, .155), (q * .150, .022, .152), (q * .121, .030, .140)], .0085, "charbon_bois", .195, 0, 1.0, 3.0, 1.2))
    l = lathe(arrondi([(.0985, .1885), (.1000, .1930), (.0800, .2090), (.0300, .2210), (.0160, .2240), (.0150, .2330), (.0220, .2430), (.0140, .2510), (0, .2520)], [.001, .003, .02, .02, .004, .005, .005, .004, 0], 1), "terre_cuite", 34, name="couvercle", wob=.003); l2 = lathe([(0, .2130), (.0300, .2110), (.0780, .2010), (.0930, .1890), (.0985, .1885)], "terre_cuite", 40); L = [l, l2]
    z = sol(HX + .10, HY + .66) - .002; M = Matrix.Translation((HX + .10, HY + .66, z)) @ Rz(.9); return [Piece("marmite", poser(o, M=M), "libre", masse=2.6, **TERRE), Piece("marmite_couvercle", poser(L, M=M), "libre", masse=.6, **TERRE)]


# ------------------------------------------------------------------ hand mill
MX, MY = 2.45, 13.60


@objet((MX - .32, MY - .32, FZ - .03), (MX + .32, MY + .32, FZ + .36), (1.65, 12.85, .55), (MX, MY, -.03), (1.8, 14.3, 1.0))
def meule():
    z = sol(MX, MY) - .004; q = lambda x, y: np.hypot(x - MX, y - MY)
    def bas(x, y, z_):
        x, y, z_ = np.broadcast_arrays(x, y, z_); a = np.arctan2(y - MY, x - MX); r = .262 + .0035 * np.sin(a * 2 + 1) + .0018 * np.sin(a * 7) - .012 * np.exp(-((a - 1.9) / .16) ** 2) * np.clip((z_ - z - .040) / .04, 0, 1) - .009 * np.exp(-((a + .75) / .12) ** 2); d = np.maximum(q(x, y) - r, np.abs(z_ - z - .045) - .045 - .012 * (1 - np.clip(q(x, y) / .23, 0, 1))); return -sunion(-d, -(q(x, y) - r + .004), .018) * .0 + d + .0022 * bruit(x, y, z_, 13) + .0015 * bruit(x, y, z_, 40, 1)
    zt = z + .0985
    def haut(x, y, z_):
        x, y, z_ = np.broadcast_arrays(x, y, z_); a = np.arctan2(y - MY, x - MX); Q = q(x, y); r = .226 + .0025 * np.sin(a * 2 + 2) + .0012 * np.sin(a * 6) - .010 * np.exp(-((a + 1.35) / .14) ** 2) * np.clip((z_ - zt - .045) / .03, 0, 1); t = zt + .098 - .016 * np.clip((Q - .05) / .17, 0, 1); d = sinter(Q - r, np.maximum(zt + .010 * (1 - np.clip(Q / .22, 0, 1)) - z_, z_ - t), .014); d = scut(d, Q - .031 - .030 * np.clip((z_ - zt - .062) / .035, 0, 1), .006); hx, hy = MX + .165, MY; d = scut(d, np.maximum(np.hypot(x - hx, y - hy) - .0165, zt + .035 - z_), .003); return d + .0018 * bruit(x, y, z_, 14) + .0013 * bruit(x, y, z_, 44, 1)
    A = [solide(bas, (MX - .29, MY - .29, z), (MX + .29, MY + .29, z + .11), .0075, "pierre_meule", 3000, "gisante"), tour(arrondi([(.0100, z + .08), (.0100, zt + .060), (.0070, zt + .070), (0, zt + .071)], .003, 2), "fer_rouille", 12, (MX, MY, 0))]
    B = [solide(haut, (MX - .24, MY - .24, zt), (MX + .24, MY + .24, zt + .105), .0062, "pierre_meule", 3700, "tournante"), box((.060, .016, .010), (MX, MY, zt + .0545), "fer_rouille", bev=.002)]; h = rondin((MX + .165, MY, zt + .036), (MX + .168, MY + .004, zt + .232), .0150, .0135, 6, "cedre", n=8, seg=12, coude=.12, noeuds=0); B.append(h); r = random.Random(4); fa = []
    for v in B[1].data.vertices:
        pass
    X = np.linspace(-.42, .42, 100)                                               # flour fallen all round
    f = np.vectorize(lambda x, y: sol(x, y) + .0300 * math.exp(-((math.hypot(x - MX, y - MY) - .272) / (.040 + .018 * noise.noise(Vector((x * 5, y * 5, 8))))) ** 2) * max(0, .50 + .85 * noise.noise(Vector((x * 6, y * 6, 3))) + .45 * noise.noise(Vector((x * 19, y * 19, 5))) + .22 * noise.noise(Vector((x * 47, y * 47, 9)))) - .0080); fa = nappe("farine", f, X + MX, X + MY, "farine", lambda x, y: float(f(x, y)) > sol(x, y) - .0066 and x < 3.1 and math.hypot(x - MX, y - MY) > .225, 2600)
    return [Piece("meule_dormante", A, masse=28, son="pierre"), Piece("meule_tournante", B, "ouvrant", (MX, MY, zt), (0, 0, 1), 360, masse=22, son="pierre", note="se tourne à la main par la poignée ; tours illimités", contact=("meule_dormante",)), Piece("meule_farine", [fa], son="terre", note="farine tombée")]


# ------------------------------------------------------------------ carved dowry chest
KM = Matrix.Translation((2.75, 14.75, 0)) @ Rz(-PI / 2)      # viewer's right -> -Y, back -> +X


@objet((2.46, 14.12, FZ - .02), (3.04, 15.38, FZ + .72), (1.15, 13.75, .85), (2.72, 14.75, .16), (1.5, 15.5, 1.5), angle=42, expo=.4)
def coffre():
    """Cedar chest carved with compass roses, iron lock; a small till inside, the lid lifts."""
    W, D, H = 1.15, .46, .48; z0 = sol(2.75, 14.75) + .003; zb = z0 + .16; m = "cedre"; cw, ch = COFFRE; o = []
    X, Z = np.linspace(-cw / 2, cw / 2, 226), np.linspace(0, ch, 88); gx, gz = np.meshgrid(X, Z); g = sculpture_coffre(gx, gz); n = len(X); V = np.stack([gx, -D / 2 + .004 + g, gz + zb + .040], -1).reshape(-1, 3); F_ = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n - 1)]; uv = [[((V[k][0]) / cw + .5, (V[k][2] - zb - .040) / ch) for k in f] for f in F_]
    o.append(affiner(maille("face", V.tolist(), F_, ["coffre_sculpte"], [0] * len(F_), uv), 10500)); y = lambda k: -D / 2 + k
    o += [box((W - .09, .012, H - .04), (0, y(.0195), zb + H / 2), m, bev=0), box((W - .089, .034, .040), (0, y(.018), zb + .020), m, bev=.003), box((W - .089, .034, .040), (0, y(.018), zb + H - .020), m, bev=.003)]
    for s in (-1, 1):
        o += [box((.045, .042, H + .16), (s * (W / 2 - .0225), y(.021), z0 + (H + .16) / 2), m, bev=.005), box((.045, .042, H + .16), (s * (W / 2 - .0225), D / 2 - .021, z0 + (H + .16) / 2), m, bev=.005)]
        for k in range(3):
            h = (H - .006) / 3; o.append(box((.020, D - .080, h - .002), (s * (W / 2 - .016), 0, zb + h * (k + .5)), m, bev=.002))
        for k in range(4):                                                       # forged nails
            o.append(tour(arrondi([(.0072, 0), (.0064, .0022), (0, .0040)], .001, 2), "fer_rouille", 9, (s * (W / 2 - .0225), y(-.0002), zb + .05 + k * .127), (PI / 2, 0, 0)))
    for k in range(3):
        h = (H - .006) / 3; o.append(box((W - .085, .020, h - .002), (0, D / 2 - .016, zb + h * (k + .5)), m, bev=.002))
    for k in range(4):
        w = (D - .06) / 4; o.append(box((W - .06, w - .002, .018), (0, -D / 2 + .03 + w * (k + .5), zb + .030), m, bev=.0015))
    o += [box((.012, D - .080, .13), (-W / 2 + .235, 0, zb + H - .080), m, bev=.0015), box((.200, D - .080, .010), (-W / 2 + .129, 0, zb + H - .140), m, bev=.001)]      # till
    ecu = [(.040 * math.cos(a) * (1 - .25 * math.sin(a) ** 2), .052 * math.sin(a)) for a in np.linspace(0, 2 * PI, 30, endpoint=False)]; e = plaque([ecu, rond(0, .006, .0055, 12)], .0028, .0007, "fer_rouille", "entree"); M = Matrix(((1, 0, 0, 0), (0, 0, -1, y(-.0004)), (0, 1, 0, zb + H - .066), (0, 0, 0, 1))); o += poser([e], M=M); o.append(box((.012, .001, .022), (0, y(.0006), zb + H - .066), "noir", bev=0))
    zc = zb + H + .003; L = []; r = random.Random(3)                             # lid: three boards, a moulded edge, two iron straps
    for k in range(3):
        w = (D + .040) / 3; L.append(ais((-W / 2 - .025, -D / 2 - .022 + w * (k + .5), zc + .0135), (W / 2 + .025, -D / 2 - .022 + w * (k + .5), zc + .0135 + r.uniform(-.0008, .0008)), w - .002, .025, 70 + k, m, 8, .06))
    L += [box((W + .056, .020, .040), (0, -D / 2 - .0345, zc + .009), m, bev=.005), box((.022, D + .036, .040), (-W / 2 - .0375, -.004, zc + .009), m, bev=.005), box((.022, D + .036, .040), (W / 2 + .0375, -.004, zc + .009), m, bev=.005)]
    ax_ = (0, D / 2 + .012, zc + .004)
    for s in (-1, 1):
        L += [box((.030, D * .70, .0030), (s * .36, D / 2 - D * .35 + .006, zc + .0278), "fer_rouille", bev=.0010), tour(arrondi([(0, -.018), (.0075, -.017), (.0075, .017), (0, .018)], .002, 2), "fer_rouille", 12, (s * .36, D / 2 + .020, zc + .016), (0, PI / 2, 0))] + [tour(arrondi([(.0060, 0), (.0050, .0022), (0, .0034)], .001, 2), "fer_rouille", 8, (s * .36, D / 2 - q, zc + .0290)) for q in (.04, .15, .27)]
        o.append(box((.030, .0030, .110), (s * .36, D / 2 + .0055 - .010 + .0050, zb + H - .060), "fer_rouille", bev=.0010))
    O = KM @ Vector((0, D / 2 + .020, zc + .016)); return [Piece("coffre", poser(o, M=KM), masse=34, son="bois", note="vide, vrai fond, petite case à gauche : cachette"), Piece("coffre_couvercle", poser(L, M=KM), "ouvrant", tuple(O), tuple(KM.to_3x3() @ Vector((1, 0, 0))), -100, masse=9, son="bois", note="grince", montre=0.0, contact=("coffre",))]


# ------------------------------------------------------------------ upright loom, half-finished cloth
LY, LX, ZR = 17.35, 1.15, 2.052                              # plane of the warp, half width, rod that holds the warp
nappe_y = lambda z: LY - .066 * (ZR - z) / (ZR - .08)


def echeveau(x, l, mat, graine, brins_=9):
    """Skein of hand-spun wool thrown over the beam."""
    r = random.Random(graine); o = []
    for k in range(brins_):
        a, b, ll = r.uniform(-.017, .017), r.uniform(-.010, .010), l * r.uniform(.92, 1.03); P = []
        for i in range(15):
            t = i / 14; c = math.cos(2 * PI * t); d = math.sin(2 * PI * t); q = (1 - c) / 2; P.append((x + a * (1 + .5 * math.sin(q * 6 + k)) + b * d + .012 * math.sin(q * 3 + graine), LY + d * (.074 * (1 - q) ** .35 + .010 + .006 * math.sin(k * 2.1)) * (1 if q > .02 else 1), 2.132 + .066 + .003 * k * .3 - ll * q ** 1.25 - .004 * abs(d)))
        o.append(tube(P, .0038, mat, 4, cap=False))
    return o


@objet((-1.46, LY - .16, FZ - .06), (1.46, LY + .16, 2.46), (.75, 13.35, 1.30), (0, LY, 1.16), (-1.5, 14.6, 2.3), angle=54, expo=.5)
def metier():
    """Two posts, two beams lashed with esparto, the cloth rolled at the bottom, sticks that part the threads."""
    o = [rondin((s * LX, LY, FZ - .03), (s * LX, LY + .02, 2.40), .058, .048, 120 + s, n=18, seg=12, coude=.22, noeuds=3) for s in (-1, 1)]
    o += [rondin((-LX - .22, LY - .010, .062), (LX + .22, LY - .010, .062), .056, .053, 122, n=16, seg=12, coude=.06, noeuds=2), rondin((-LX - .24, LY, 2.128), (LX + .24, LY, 2.134), .060, .054, 123, n=16, seg=12, coude=.12, noeuds=3), rondin((-LX - .12, LY - .118, 1.305), (LX + .12, LY - .112, 1.312), .0165, .0150, 124, n=12, seg=9, coude=.5, noeuds=1), rondin((-LX - .05, nappe_y(1.46), 1.458), (LX + .05, nappe_y(1.46), 1.452), .0185, .0165, 125, n=12, seg=9, coude=.25, noeuds=1), rondin((-LX + .06, LY, ZR), (LX - .06, LY, ZR), .0085, .0080, 126, n=10, seg=8, coude=.2, noeuds=0)]
    for s in (-1, 1):
        for z, r_ in ((.062, .058), (2.130, .060)):
            for q in (-1, 1):
                a = Vector((s * LX, LY, z)); o.append(ligature(a, (0, q * .75, 1), (.064, .078), 4, .0050, graine=int(z * 9) + q + s * 3, seg=8))
        o += [tube([(s * (LX + .03), LY - .060, 1.32), (s * (LX - .055), LY - .118, 1.330), (s * (LX - .06), LY - .137, 1.306), (s * (LX - .055), LY - .112, 1.285), (s * (LX + .03), LY - .060, 1.30)], .0040, "corde_alfa", 5), ligature((s * LX, LY, 1.312), (0, 0, 1), .054, 3, .0042, graine=s + 9, seg=8)]
    n = 30                                                                      # cord lacing the rod to the beam
    o.append(tube([(-LX + .10 + (2 * LX - .20) * i / (n * 6), LY + math.sin(2 * PI * i / 6) * (.066 if math.cos(2 * PI * i / 6) > -.4 else .030), 2.092 + math.cos(2 * PI * i / 6) * (.102 if math.cos(2 * PI * i / 6) > 0 else .053)) for i in range(n * 6 + 1)], .0026, "corde_alfa", 4))
    V, F_, uv = [], [], []; m, q = 30, 8                                         # finished cloth, rolled on the lower beam
    for i in range(q + 1):
        x = -.99 + 1.98 * i / q
        for j in range(m + 1):
            a = 2 * PI * j / m; r = .0665 + .0035 * j / m + .0018 * noise.noise(Vector((x * 5, math.cos(a), math.sin(a)))); V.append((x, LY - .010 + math.cos(a + PI) * r, .062 + math.sin(a + PI) * r))
    for i in range(q):
        for j in range(m):
            f = (i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j); F_.append(f); uv.append([(i / q, 1 - j / m * .74), (i / q, 1 - (j + 1) / m * .74), ((i + 1) / q, 1 - (j + 1) / m * .74), ((i + 1) / q, 1 - j / m * .74)])
    r = maille("rouleau", V, F_, ["tissage_axxam"], [0] * len(F_), uv)
    if sum((p.center - Vector((p.center.x, LY - .010, .062))).dot(p.normal) for p in r.data.polygons) < 0:
        r.data.flip_normals()
    o.append(r); return [Piece("metier", o, son="bois", note="bâti seul ; l'ouvrage est dans metier_tissage"), tissage_en_cours(), Piece("echeveaux", sum((echeveau(x, l, m_, g) for x, l, m_, g in ((-.93, .36, "laine_filee", 1), (-.80, .27, "laine_rouge", 2), (.52, .42, "laine_filee", 3), (.88, .30, "laine_rouge", 5), (1.0, .38, "laine_filee", 6))), []), son="tissu", note="peuvent balancer")]


def tissage_en_cours():
    r = random.Random(14); o = []; haut = lambda u: .655 + .020 * math.sin(u * 5.1 + 1) + .028 * (u > .58) * (1 if u < .80 else .35) + .003 * math.sin(u * 60); n = 169; L = LX - .15
    def f(u, v):
        x = (-.985 + 1.97 * u) * (1 - .030 * v * v); z = .085 + (haut(u) - .085) * v; return (x, nappe_y(z) - .003 + .010 * noise.noise(Vector((u * 5, v * 2.4, 1))) * math.sin(v * 2.6) - .0035 * math.sin(v * 9) * v, z)
    o.append(sheet(f, 46, 13, "tissage_axxam", "toile", .0055, uv=(1, .985))); o[-1]["uv"] = 1
    for i in range(n):                                                          # warp: the odd threads pass behind the stick, the even ones in front
        if r.random() < .045:
            continue
        u = (i + .5) / n; x0 = (-.985 + 1.97 * u) * .972; x1 = (-LX + .10) + (2 * LX - .20) * u; s = -1 if i % 2 else 1; z0 = haut(u) - .012; X = lambda z: x0 + (x1 - x0) * (z - z0) / (ZR - z0); dx = lambda: r.uniform(-.0018, .0018)
        if r.random() < .05:                                                    # broken, hanging
            l = r.uniform(.12, .42); P = [(x0, nappe_y(z0), z0), (x0 + dx() * 3, nappe_y(z0) - .012, z0 + .035), (x0 + dx() * 8, nappe_y(z0) - .034, z0 + .020), (x0 + dx() * 9, nappe_y(z0) - .040, z0 - l * .5), (x0 + dx() * 12, nappe_y(z0) - .037, z0 - l)]
        else:
            P = [(x0, nappe_y(z0), z0), (X(1.10) + dx(), nappe_y(1.10) - (.018 if s > 0 else 0), 1.10), (X(1.455), nappe_y(1.455) - s * .0195, 1.455), (X(1.62), nappe_y(1.62) - s * .004, 1.62), (x1, LY - .0095 * s, ZR + .001)]
        o.append(tube(P, .00165, "laine_filee", 3, cap=False))
        if i % 2 == 0:                                                          # heddle loop tied to the stick in front
            o.append(tube([(X(1.27), nappe_y(1.27) - .012, 1.268), (X(1.27) + .002, LY - .098, 1.292), (X(1.27), LY - .1325, 1.306), (X(1.27) - .002, LY - .112, 1.327)], .0014, "corde_alfa", 3, cap=False))
    for k in range(9):                                                          # ends of weft left hanging in front
        u = r.uniform(.05, .95); z = haut(u) - r.uniform(.01, .10); x = (-.985 + 1.97 * u) * .98; l = r.uniform(.05, .16); y = nappe_y(z) - .009; o.append(tube(spline([(x, y + .004, z), (x + .006, y - .006, z - .008), (x + .012, y - .004, z - l * .5), (x + r.uniform(-.02, .03), y - .002, z - l)], 3), .0021, r.choice(("laine_rouge", "laine_filee")), 4))
    return Piece("metier_tissage", o, son="tissu", note="fils cassés, travail interrompu ; quatre fils peuvent vibrer")


@objet((.20, 16.62, FZ - .03), (1.02, 17.10, FZ + .12), (.52, 15.98, .44), (.62, 16.83, -.13), (.1, 16.7, .8), angle=43, expo=.3)
def outils_tissage():
    """Iron weaving comb and two balls of wool, dropped at the foot of the loom."""
    dents = []; c = [(-.030, 0), (-.034, .012), (-.012, .060), (-.0105, .150), (-.014, .172), (-.008, .180), (.008, .180), (.014, .172), (.0105, .150), (.012, .060), (.034, .012), (.030, 0)]; o = [plaque([c], .0052, .0014, "fer_rouille", "manche")]
    for k in range(8):
        x = -.029 + k * .0083; dents.append(tube([(x, .006, .0026), (x * 1.06, -.030, .0010), (x * 1.10, -.062, -.0040)], [.0024, .0021, .0010], "fer_rouille", 5))
    o += dents; z = sol(.80, 16.86); P = [Piece("peigne_tisser", poser(o, M=Matrix.Translation((.80, 16.86, z + .0075)) @ Rz(1.1) @ Rx(.03)), "libre", masse=.45, son="métal", note="peigne de fer : tasse la trame ; objet à prendre")]
    for k, (x, y, r_, m) in enumerate(((.46, 16.90, .043, "laine_rouge"), (.34, 16.74, .036, "laine_filee"))):
        rnd = random.Random(k + 3); W = []; q = [tour([(0, -r_ * .90), (r_ * .62, -r_ * .66), (r_ * .90, 0), (r_ * .62, r_ * .66), (0, r_ * .90)], m, 12)]; ax = Vector((0, 0, 1)); N_ = 13
        for t in range(N_ * 14 + 1):                                            # wound ball: the axis turns slowly
            a = 2 * PI * t / 14; g = t / (N_ * 14); e = Vector((math.sin(g * 11) * math.cos(g * 4.1), math.sin(g * 11) * math.sin(g * 4.1), math.cos(g * 11))); u_ = e.orthogonal().normalized(); v_ = e.cross(u_); W.append((u_ * math.cos(a) + v_ * math.sin(a)) * r_ * (.955 + .05 * g) + e * r_ * .10 * math.sin(a * .5 + t))
        q.append(tube(W, .0033, m, 4)); z = sol(x, y); f = spline([(x + r_ * .9, y, z + r_ * .6), (x + r_ * 1.5, y - .03, z + .006), (x + .13, y + .02, z + .004), (x + .19, y - .05, z + .004), (x + .27, y - .01, z + .004)], 4); q = poser(q, (x, y, z + r_ * .97)); q.append(tube([(a, b, max(c_, sol(a, b) + .0025)) for a, b, c_ in f], .0026, m, 4)); P.append(Piece("pelote_%d" % (k + 1), q, "libre", masse=.12, son="tissu"))
    return P


# ------------------------------------------------------------------ soft things
@objet((-.60, 12.76, FZ - .03), (.92, 13.84, FZ + .14), (-.55, 12.10, .75), (.15, 13.3, -.10), (-.5, 13.9, 1.1), expo=.1)
def toison():
    """Sheepskin by the fire, legs still on it, flattened where someone sits: a dense underwool in three cut-out sheets, and two thousand real locks lying over one another."""
    from textures_maison import PEAU, contour_peau
    from textures_tissus import MECHES
    cx, cy, lx, ly, K = PEAU; V, F_, uv, mi = [], [], [], []; nx, ny = 32, 22; X, Y = np.linspace(cx - lx, cx + lx, nx + 1), np.linspace(cy - ly, cy + ly, ny + 1); q = contour_peau(*np.meshgrid(X, Y)); m = 2048 // 3 / 2048; assis = lambda x, y: math.exp(-((x - cx - .06) / .22) ** 2 - ((y - cy) / .16) ** 2)
    for k in (0, 2, 4):
        t = k / (K - 1); b = len(V)
        for j, y in enumerate(Y):
            for i, x in enumerate(X):
                bo = max(0, min(1, (1.06 - q[j, i]) / .22)) ** .6; V.append((x, y, sol(x, y) + .0012 + (.004 + .004 * noise.noise(Vector((x * 9, y * 9, 1)))) * bo + t * (.024 - .013 * assis(x, y)) * (.30 + .70 * bo)))
        for j in range(ny):
            for i in range(nx):
                if min(q[j, i], q[j, i + 1], q[j + 1, i], q[j + 1, i + 1]) < 1.03:
                    f = (b + j * (nx + 1) + i, b + j * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i); F_.append(f); mi.append(0); uv.append([((k % 3 + (c - b) % (nx + 1) / nx) * m, (k // 3 + (c - b) // (nx + 1) / ny) * m) for c in f])
    from scipy.spatial import cKDTree
    r = random.Random(31); g = np.random.default_rng(31); C = g.uniform((cx - lx, cy - ly), (cx + lx, cy + ly), (30000, 2)); C = C[contour_peau(C[:, 0], C[:, 1]) < .985]; pris = []; T_ = {}; pas = .0122                                                                        # evenly spread roots
    for p in C:
        c = (int(p[0] / pas), int(p[1] / pas))
        if all(np.hypot(*(p - o)) >= pas for i in (-1, 0, 1) for j in (-1, 0, 1) for o in T_.get((c[0] + i, c[1] + j), ())):
            T_.setdefault(c, []).append(p); pris.append(p)
    pris.sort(key=lambda p: r.random()); N_ = 4
    for p in pris:                                                             # tufts: a cut-out card that rises, bends and lies on the others
        x, y = float(p[0]), float(p[1]); e = assis(x, y); bo = float(contour_peau(x, y)); fx, fy = (x - cx) * .55 + .10, (y - cy) * 1.7; l = math.hypot(fx, fy) + .03; a = math.atan2(fy / l, fx / l) + 1.3 * noise.noise(Vector((x * 7, y * 7, 2))) + r.gauss(0, .42); d = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-d.y, d.x, 0)); L = r.uniform(.040, .058) * (1 - .2 * e); h = r.uniform(.016, .027) * (1 - .62 * e) * (1 if bo < .8 else 1 - 1.8 * (bo - .8)); w = r.uniform(.019, .026)
        col = r.randrange(MECHES); b = len(V); inc = r.gauss(0, .32); tour_ = r.gauss(0, .5)
        for i in range(N_):
            t = i / (N_ - 1); av = L * (.08 + .92 * t ** 1.15) - .010; c = Vector((x, y, 0)) + d * av + n * tour_ * .012 * t * t; z = h * (.25, .92, .96, .42)[i]; n2 = (n + d * -tour_ * t * .5).normalized()
            for sx in (-1, 1):
                q_ = c + n2 * sx * w * (1, 1.05, 1.0, .85)[i]; V.append((q_.x, q_.y, sol(q_.x, q_.y) + .003 + z + sx * inc * w * .5 * min(1, t * 2)))
        for i in range(N_ - 1):
            k = b + i * 2; F_.append((k, k + 1, k + 3, k + 2)); mi.append(1); u0, u1 = (col + .01) / MECHES, (col + .99) / MECHES; v0, v1 = i / (N_ - 1), (i + 1) / (N_ - 1); uv.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    return [Piece("toison", [lisser(maille("toison", V, F_, ["toison_poil", "toison_meche"], mi, uv), 180)], "libre", masse=2.2, son="tissu", note="peau de mouton : on peut la soulever")]


def chapelet(x, y, mat, n, graine, lon):
    """Garlic plait or string of peppers, hung round the purlin."""
    r = random.Random(graine); zc = toit(y) - .105; zt = zc - .108; o = [tube([(x + .004 * math.sin(a), y + math.sin(a) * .112, zc + math.cos(a) * .112) for a in np.linspace(PI, 3 * PI, 17)], .0036, "corde_alfa", 5), tube([(x + .004 * math.sin(i), y + .004 * math.cos(i * 1.7), zt - lon * i / 10) for i in range(11)], [.0036] * 11 if mat == "piment_sec" else [.0115] * 11, "corde_alfa", 8)]
    for i in range(n):
        z = zt - .10 - (lon - .10) * i / n; a = i * 2.4 + r.uniform(-.3, .3)
        if mat == "ail_tresse":
            s = r.uniform(.0240, .0300); m = 6; ph = r.random() * 6; V, F_, uv = [], [], []; Zs = ((-.60, .16), (-.70, .42), (-.60, .74), (-.28, .97), (.10, .98), (.46, .74), (.80, .42), (1.15, .20), (1.85, .13)); seg = 18
            for a_, (zz, rr) in enumerate(Zs):
                for q in range(seg + 1):                                        # six cloves swelling under the skin, deep furrows between them
                    t = 2 * PI * (q % seg) / seg; g = abs(math.sin(t * m / 2)) ** .55; e = max(0, 1 - abs(zz - .02) / .95); k_ = 1 - .30 * (1 - g) * e + .05 * math.sin(t + ph) * e; V.append((math.cos(t) * rr * k_ * s, math.sin(t) * rr * k_ * s, zz * s + .04 * s * g * (a_ < 2)))
            for a_ in range(len(Zs) - 1):
                for q in range(seg):
                    w = seg + 1; f = (a_ * w + q, a_ * w + q + 1, (a_ + 1) * w + q + 1, (a_ + 1) * w + q); F_.append(f); uv.append([(ph + (c_ % w) / seg * 1.6, ph + (c_ // w) / len(Zs) * .6) for c_ in f])
            F_.append(tuple(range(seg))[::-1]); uv.append([(.5 + .1 * math.cos(q), .5 + .1 * math.sin(q)) for q in range(seg)]); b = souder(maille("ail", V, F_, [mat], [0] * len(F_), uv)); o += poser([lisser(b, 70)], M=Matrix.Translation((x + math.cos(a) * .024, y + math.sin(a) * .024, z)) @ Rz(a) @ Ry(r.uniform(-2.0, -1.25)))
        else:
            d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, z)); l = r.uniform(.045, .070); w = d.cross(Vector((0, 0, 1))) * r.uniform(-.012, .012); e = r.uniform(.0070, .0092); o += [tube([p, p + d * .012 + Vector((0, 0, .003)), p + d * .022 + Vector((0, 0, -.004))], [.0018, .0016, .0026], "corde_alfa", 4), tube([p + d * .020 + Vector((0, 0, -.003)), p + d * .027 + Vector((0, 0, -.010)), p + d * .036 + w * .5 + Vector((0, 0, -l * .45)), p + d * .038 + w + Vector((0, 0, -l * .85)), p + d * .030 + w * 1.6 + Vector((0, 0, -l * 1.10))], [e * .55, e, e * .92, e * .55, .0010], mat, 6, flat=r.uniform(.60, .85), wob=.25)]
    return o


@objet((-.72, 13.18, 2.20), (2.52, 13.52, 3.36), (.55, 12.05, 1.75), (1.02, 13.35, 2.80), (-.2, 12.2, 2.2), haut=True, angle=34, expo=.7)
def chapelets():
    return [Piece("ail_1", chapelet(.90, 13.35, "ail_tresse", 18, 1, .74), "libre", masse=.9, son="végétal", note="pend à la panne ; se décroche"), Piece("piments_1", chapelet(1.15, 13.35, "piment_sec", 46, 2, .72), "libre", masse=.3, son="végétal"), Piece("piments_2", chapelet(-.60, 13.35, "piment_sec", 40, 3, .64), "libre", masse=.3, son="végétal"), Piece("ail_2", chapelet(2.40, 13.35, "ail_tresse", 14, 4, .62), "libre", masse=.8, son="végétal")]


def sac(L, l, h, graine):
    """Sack of wool lying on its side, neck gathered and tied. Local: neck towards +X, resting on z = 0."""
    a0 = L * .40
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); zc = z - h * .47; t = np.clip((x + L * .46) / (L * .80), 0, 1); r = np.sin(np.clip(t, .02, 1) ** .55 * PI * .5) * (1 - np.clip((t - .55) / .45, 0, 1) ** 1.7 * .80); r = np.maximum(r, .17) + np.clip((x - a0) / (L * .10), 0, 1.4) ** 1.2 * .22; a = np.arctan2(zc / h, y / l); q = np.sqrt((y / l) ** 2 + (zc / h) ** 2) * 2; k = np.clip((t - .45) / .5, 0, 1)
        r = r * (1 + (.03 + .10 * k) * np.sin(a * 11 + graine + x * 6) * k + .05 * np.sin(a * 5 + x * 9 + graine)); d = (q - r) * min(l, h) * .43; d = np.maximum(d, np.maximum(x - L * .50 - .012 * np.sin(a * 5 + graine), -x - L * .465)); d = d + .010 * bruit(x + graine, y, z, 7) + .0045 * bruit(x, y + graine, z, 19, 1); return sinter(d, -z, .030)
    o = solide(f, (-L * .52, -l * .62, 0), (L * .56, l * .62, h * 1.12), .0085, "jute", 2600, "sac"); boxuv(o); return [o, ligature((a0 - .002, 0, h * .47), (1, 0, 0), (l * .098, h * .098), 4, .0045, graine=graine, seg=10)]


@objet((-3.20, 13.02, 2.07), (-2.32, 14.46, 2.56), (-1.0, 13.0, 2.75), (-2.75, 13.75, 2.25), (-1.2, 14.6, 3.1), angle=32, expo=.8)
def sacs_laine():
    return [Piece("sac_laine_1", poser(sac(.72, .45, .38, 1), (-2.72, 13.40, 2.0965), .5), "libre", masse=9, son="tissu", note="laine brute : étouffe les pas"), Piece("sac_laine_2", poser(sac(.62, .42, .33, 4), (-2.80, 14.08, 2.0965), 1.9), "libre", masse=7, son="tissu")]


# ------------------------------------------------------------------ straw over the trapdoor of the basement
def brindilles(n, tirer, haut, graine, lon=(.10, .30), leve=.10, trou=0):
    """Loose straw: bent three-sided strips, 6 to 12 triangles each."""
    r = random.Random(graine); V, F_, uv = [], [], []
    for _ in range(n):
        x, y = tirer(r); a = r.random() * 2 * PI; l = r.uniform(*lon); e = r.uniform(.0014, .0024); m = 2 if l > .17 else 1; d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); b = r.gauss(0, .06) * l; P = []
        for i in range(m + 1):
            t = i / m - .5; p = Vector((x, y, 0)) + d * l * t + w * b * (1 - 4 * t * t); p.x, p.y = min(XB - .02, max(AX0 + .02, p.x)), min(AY1 - .02, p.y); P.append(Vector((p.x, p.y, haut(p.x, p.y) + e + r.random() * .004)))
        if trou and any(max(abs(p.x - TX), abs(p.y - TY)) < trou for p in [A_.lerp(B_, t / 6) for A_, B_ in zip(P, P[1:]) for t in range(7)]):
            continue                                                            # would hang in the air once the trapdoor is open
        if r.random() < leve:
            P[-1].z += l * r.uniform(.15, .5)
        k = len(V); u0, v0 = r.random(), r.random()
        for p in P:
            for g in (0, 2.09, 4.19):
                V.append(p + w * math.cos(g + a) * e + Vector((0, 0, math.sin(g + a) * e)))
        for i in range(m):
            for j in range(3):
                q = (j + 1) % 3; F_.append((k + i * 3 + j, k + i * 3 + q, k + i * 3 + 3 + q, k + i * 3 + 3 + j)); uv.append([(u0 + j * .02, v0 + i * .15), (u0 + (j + 1) * .02, v0 + i * .15), (u0 + (j + 1) * .02, v0 + i * .15 + .15), (u0 + j * .02, v0 + i * .15 + .15)])
    o = maille("brins", [tuple(v) for v in V], F_, ["paille"], [0] * len(F_), uv); return o


def tas_paille(nom, haut, n, graine, box_, note, genre="fixe", trou=0):
    x0, x1, y0, y1 = box_; f = lambda x, y: SZ + haut(x, y) - .040 * math.exp(-haut(x, y) / .022); X, Y = np.linspace(x0, x1, int((x1 - x0) / .036) + 1), np.linspace(y0, y1, int((y1 - y0) / .036) + 1)
    def tirer(r):
        while True:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if haut(x, y) > .012 or r.random() < .10:
                return x, y
    g = nappe("tas", np.vectorize(f), X, Y, "paille_litiere", lambda x, y: haut(x, y) > .0004, 3400); X2, Y2 = X[::3], Y[::3]; voiles = []
    for k in range(3):                                                         # sheets of cut-out straw, each turned its own way
        z = lambda x, y, k=k: f(x, y) + (.007 + .009 * k) * min(1, .25 + haut(x, y) / .06) + .006 * noise.noise(Vector((x * 7, y * 7, k * 5.0))); v = nappe("voile", np.vectorize(z), X2, Y2, "paille_brins", lambda x, y, k=k: haut(x, y) > (.0004, .012, .03)[k]); a = .9 + k * 2.1; c, s_ = math.cos(a), math.sin(a)
        for l in v.data.uv_layers.active.data:
            u, w = l.uv; l.uv = (u * c - w * s_ + k * .37, u * s_ + w * c)
        voiles.append(v)
    return Piece(nom, [g, *voiles, brindilles(n, tirer, lambda x, y: SZ + max(.014, haut(x, y)), graine, trou=trou)], genre, masse=12, son="paille", note=note)


def bosse_paille(x, y):
    d = math.hypot((x + 3.44) / .80, (y - 17.33) / 1.00) * (1 + .22 * noise.noise(Vector((x * 2.2, y * 2.2, 7))) + .07 * noise.noise(Vector((x * 8, y * 8, 7))))
    return 0 if d >= 1 else (.30 * (1 - d * d) ** 1.15 * (1 + .45 * noise.noise(Vector((x * 3.4, y * 3.4, 0)))) + .020 * noise.noise(Vector((x * 16, y * 16, 2))) * min(1, 6 * (1 - d))) * min(1, (x - AX0) / .03) + .0005


@objet((-4.36, 16.26, SZ - .06), (-2.50, 18.46, SZ + .46), (-3.05, 15.0, .45), (-3.45, 17.35, -.50), (-3.9, 15.2, 1.2), angle=46, expo=.5, fond=("trappe", "trappe_cadre"))
def paille_etable():
    return [tas_paille("paille_etable", bosse_paille, 1050, 3, (-4.28, -2.64, 16.36, 18.34), "cache entièrement la trappe du sous-sol ; à remplacer par paille_ecartee une fois poussée")]


def bosse_ecartee(x, y):
    d = math.hypot(max(0, abs(x - TX) - .47), max(0, abs(y - TY) - .47)) * (1 + .35 * noise.noise(Vector((x * 2.6, y * 2.6, 9)))); k = math.sin(min(1, d / .47) * PI) ** 1.15 if d < .47 else 0; k *= 1.25 if y < TY - .3 or x < TX - .3 else .55; lim = min(1, (x - AX0) / .05, (XB - .02 - x) / .10, (AY1 - y) / .05); return max(0, .165 * k * max(0, lim) * (1 + .5 * noise.noise(Vector((x * 4, y * 4, 5)))) + .016 * noise.noise(Vector((x * 16, y * 16, 6))) * min(1, k * 3))


@objet((-4.40, 16.10, SZ - .06), (-2.36, 18.52, SZ + .46), (-3.05, 15.0, .55), (-3.45, 17.25, -.55), (-3.9, 15.2, 1.2), angle=46, expo=.5, fond=("trappe", "trappe_cadre"))
def paille_ecartee():
    return [tas_paille("paille_ecartee", bosse_ecartee, 1240, 4, (-4.28, -2.50, 16.30, 18.44), "la même paille, écartée : cachée au début, prend la place de paille_etable quand le joueur dégage la trappe", "rechange", TT + .004)]


# ------------------------------------------------------------------ trapdoor
@objet((-3.98, 16.78, SZ - .20), (-2.92, 17.88, SZ + .12), (-3.05, 16.05, .35), (-3.45, 17.30, -.62), (-3.9, 16.2, .9), angle=44, expo=.5)
def trappe():
    """Oak frame set in the cobbles, four thick boards on strap hinges, a ring worn bright."""
    zt = SZ + .026; t = TT; w = .105; o = []; c = t + w / 2 + .004
    for s in (-1, 1):
        o += [solide(lambda x, y, z, s=s: rbox(x, y, z, (TX, TY + s * c, zt - .060), (t + w + .002, w / 2, .060), .010) + .0045 * bruit(x * .3, y, z, 22) + .0020 * bruit(x * .3, y, z, 60, 1), (TX - t - w - .01, TY + s * c - w / 2 - .01, zt - .125), (TX + t + w + .01, TY + s * c + w / 2 + .01, zt + .006), .0095, "bois_fume", 650, "cadre"),
              solide(lambda x, y, z, s=s: rbox(x, y, z, (TX + s * c, TY, zt - .062), (w / 2, t + .002, .058), .010) + .0045 * bruit(x, y * .3, z, 22) + .0020 * bruit(x, y * .3, z, 60, 1), (TX + s * c - w / 2 - .01, TY - t - .005, zt - .125), (TX + s * c + w / 2 + .01, TY + t + .005, zt + .006), .0095, "bois_fume", 550, "cadre")]
        o.append(ais((TX + s * (t - .012), TY - t + .01, zt - .066), (TX + s * (t - .012), TY + t - .01, zt - .066), .028, .034, 90 + s, n=4))
    for q in o[:]:
        if not q.get("uv"):
            boxuv(q)
    d = []; n = 4; l = 2 * (t - .009) / n; r = random.Random(2)
    for k in range(n):
        x = TX - t + .009 + l * (k + .5); d.append(ais((x, TY - t + .010 + r.uniform(0, .006), zt - .022), (x, TY + t - .012, zt - .022), l - .005, .040, 95 + k, n=8, gauchi=.12))
    for y in (-.245, .235):
        d.append(ais((TX - t + .050, TY + y, zt - .060), (TX + t - .050, TY + y, zt - .060), .085, .030, 101 + int(y * 10), n=5, gauchi=.1))
    ay, az = TY + t - .002, zt + .013
    for s in (-1, 1):                                                          # strap hinges
        x = TX + s * .235; d += [plaque([[(-.017, 0), (.017, 0), (.014, .30), (.022, .335), (0, .375), (-.022, .335), (-.014, .30)]], .0045, .0010, "fer_rouille", "penture")]; poser(d[-1:], M=Matrix.Translation((x, ay - .004, zt + .0005)) @ Rz(PI)); d.append(tour(arrondi([(0, -.0165), (.0095, -.0155), (.0095, .0155), (0, .0165)], .002, 2), "fer_rouille", 12, (x, ay, az), (0, PI / 2, 0)))
        for k in range(4):
            d.append(tour(arrondi([(.0075, 0), (.0064, .0030), (0, .0046)], .0012, 2), "fer_rouille", 9, (x + .002 * (-1) ** k, ay - .055 - .080 * k, zt + .0046)))
        o += [tour(arrondi([(0, .0170), (.0090, .0178), (.0090, .0290), (0, .0300)], .002, 2), "fer_rouille", 12, (x + e, ay, az), (0, PI / 2, 0)) for e in (0, -.0470)] + [box((.026, .075, .0040), (x + e, ay + .046, zt + .0040), "fer_rouille", bev=.001) for e in (.0235, -.0235)]
    for y in (-.245, .235):
        for k in range(8):
            d.append(tour(arrondi([(.0070, 0), (.0060, .0025), (0, .0040)], .0012, 2), "fer_rouille", 8, (TX - t + .075 + k * .0935 + r.uniform(-.008, .008), TY + y + r.uniform(-.012, .012), zt - .0025)))
    ry = TY - .285; R0 = .046; d += [tour(arrondi([(.0290, 0), (.0280, .0030), (.0120, .0050), (0, .0052)], .0015, 2), "fer_rouille", 20, (TX, ry, zt - .001)), tube([(TX - .010, ry, zt - .002), (TX - .010, ry, zt + .012), (TX, ry, zt + .0185), (TX + .010, ry, zt + .012), (TX + .010, ry, zt - .002)], .0040, "fer_rouille", 7), tube([(TX + math.sin(a) * R0, ry - .008 - R0 * (1 - math.cos(a)) + .0135, zt + .0110 - .0025 * (1 - math.cos(a))) for a in np.linspace(0, 2 * PI, 33)], .0052, "fer_rouille", 9, cap=False)]
    return [Piece("trappe_cadre", o, son="bois", note="scellé dans le pavé, au-dessus de l'escalier du sous-sol"), Piece("trappe", d, "ouvrant", (TX, ay, az), (1, 0, 0), -102, masse=24, son="bois", note="se lève par l'anneau et retombe contre le mur du fond ; cachée sous la paille", contact=("trappe_cadre",))]


# ------------------------------------------------------------------ rubble
@objet((-2.05, 11.62, FZ - .03), (3.18, 18.48, FZ + .10), (2.0, 14.9, 1.0), (2.9, 13.0, -.16), (2.0, 13.2, 1.4), angle=40, expo=.4)
def gravats_axxam():
    """Earth plaster and small stones fallen under the holes of the walls, trodden to the corners."""
    r = random.Random(17); o = []; Z = ((2.55, 11.72, .20, 13), (1.90, 11.75, .16, 7), (-1.15, 11.75, .16, 7), (3.08, 13.90, .16, 7), (3.08, 12.62, .22, 10), (1.65, 18.36, .22, 10), (2.55, 18.36, .16, 6), (-1.55, 18.34, .18, 7))
    for k, (x, y, e, n) in enumerate(Z):
        for i in range(n):
            a, b = min(3.14, max(-1.98, x + r.gauss(0, e))), min(18.44, max(11.66, y + r.gauss(0, e * .32))); t = r.uniform(.010, .036) * (1 if i else 1.5); m = "argile_ikufan" if r.random() < .62 else "pierre_meule"; o += poser([gravat(t, 700 + k * 20 + i, m, r.uniform(.40, .75), 40 if t < .03 else 80)], (a, b, sol(a, b) + t * .18), r.random() * 6)
    for i in range(26):
        a, b = r.uniform(-1.9, 3.0), r.uniform(11.8, 18.2)
        if abs(a) > .6 and math.hypot(a - HX, b - HY) > .6:
            t = r.uniform(.006, .014); o += poser([gravat(t, 900 + i, "pierre_meule", .6, 28)], (a, b, sol(a, b) + t * .15), r.random() * 6)
    return [Piece("gravats_axxam", o, son="gravier", note="crisse sous les pas ; rien sur le passage")]


if __name__ == "__main__":
    principal()
