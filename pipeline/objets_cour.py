"""The courtyard behind the kitchen, prop by prop, for Unreal: walls, ground, roofs and gate. One .glb per part, one picture per prop.

usage: objets_cour.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_cour.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see cour/pieces.json.
West: outside of the corridor. South: outside of the kitchen and of the washroom. North: front of the old house, then the enclosure. East: enclosure and gate.
"""
from rustique import *
import textures_cour, textures_cuisine, textures_sous_sol, textures_vegetal, imprimes
import formes
import atelier, objets_cuisine, objets_axxam
from objets_cuisine import tour, tube, coude, PORTE_J, FEN, CLA
from objets_axxam import ais, toit

AVANT = set(ATELIER)
formes.FIN = .004
SIZE.update(TAILLE_M)
lieu("cour")
CX0, CX1, CY0, CY1, CZ = 1.27, 7.25, 3.90, 11.08, -.15         # inside faces of the four walls, level of the ground
CH = 2.86                                                      # underside of the roof slab
HC = 2.40                                                      # height of the enclosure over the ground: twelve courses
PORTAIL = (8.60, 10.20)                                        # opening for the gate, y0 to y1
XA = 3.70                                                      # corner of the old house
PUITS = (3.10, 8.30)                                           # well, centre
PORTE_S = (5.60, 6.30, 2.03)                                   # door of the washroom: x0, x1, height over the kitchen floor
M_O = Matrix(((0, 0, 1, CX0), (1, 0, 0, CY0), (0, 1, 0, CZ), (0, 0, 0, 1)))         # west: s = y - CY0
M_S = Matrix(((-1, 0, 0, CX1), (0, 0, 1, CY0), (0, 1, 0, CZ), (0, 0, 0, 1)))        # south: s = CX1 - x
M_E = Matrix(((0, 0, -1, CX1), (-1, 0, 0, CY1), (0, 1, 0, CZ), (0, 0, 0, 1)))       # east: s = CY1 - y
M_N = Matrix(((1, 0, 0, XA), (0, 0, -1, CY1), (0, 1, 0, CZ), (0, 0, 0, 1)))         # north: s = x - XA
M_A = Matrix(((1, 0, 0, CX0 - .02), (0, 0, -1, CY1 + .03), (0, 1, 0, CZ), (0, 0, 0, 1)))      # front of the old house: s = x - 1.25
ZC = [(1.25, "cour_crepi_bas", 0.0, 2.0), (99, "cour_crepi", 0.0, 2.0)]
SURFACES = ("cour_sol", "cour_trottoir", "cour_mur_ouest", "cour_mur_sud", "cour_mur_axxam", "cour_mur_nord", "cour_mur_est", "toit_terrasse")
FL = (4.95, 5.95, .62, .40)                                    # puddle: centre, half axes


@decor
def cour(nom, q):
    """The real yard round the prop, for the pictures."""
    J = carnet("cour")
    for k in SURFACES:
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("cour", (k,))
    if nom == "manivelle_puits":                                               # it lies in a drawer of the kitchen
        charger("cuisine", ("buffet_cuisine_tiroir_d",))


def bz(a, k, g):
    """Smooth noise in metres, for numbers or arrays."""
    return np.vectorize(lambda x, y: noise.noise(Vector((x * k + g, y * k, g * .7))))(*a)


def sol(x, y):
    """Height of the yard: hollow in the middle, earth banked up along the walls, the path from the gate to the kitchen worn down."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.broadcast_arrays(x, y)
    z = CZ + .022 * bz(b, .8, 3) + .010 * bz(b, 2.6, 7) + .0045 * bz(b, 8, 11); mur = np.minimum.reduce([CX1 - x, CY1 - y, x - CX0]); z = z + .055 * np.exp(-np.maximum(mur, 0) / .16) * (.7 + .6 * bz(b, 3, 5))
    a, c = np.array((7.2, 9.4)), np.array((2.2, 4.6)); d = c - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); e = np.hypot(x - a[0] - d[0] * t - .5 * np.sin(t * PI), y - a[1] - d[1] * t); z = z - .022 * np.exp(-(e / .34) ** 2)
    z = z - .062 * np.exp(-(((x - FL[0]) / FL[2]) ** 2 + ((y - FL[1]) / FL[3]) ** 2)); r = np.hypot(x - PUITS[0], y - PUITS[1]); return z + .030 * np.exp(-((r - .75) / .22) ** 2)


# ------------------------------------------------------------------ ground
@objet((CX0 - .06, CY0 + .60, -.36), (CX1 + .06, CY1 + .08, .02), (6.7, 5.2, 1.6), (3.4, 8.6, -.15), (2.2, 5.3, 2.6), angle=62)
def cour_sol():
    X, Y = lignes(CX0 - .05, CX1 + .05, .062), lignes(CY0 + .62, CY1 + .06, .062)
    o = [nappe("terre", sol, X, Y, "cour_terre", lambda x, y: math.hypot(x - PUITS[0], y - PUITS[1]) > .50, 10000)]; r = random.Random(5)
    for i in range(46):                                                        # stones proud of the ground, kicked aside from the path
        x, y = r.uniform(CX0 + .1, CX1 - .1), r.uniform(CY0 + 1.0, CY1 - .1); t = r.uniform(.012, .034) * (1.5 if r.random() < .15 else 1)
        if math.hypot(x - PUITS[0], y - PUITS[1]) < .80:
            continue
        o += poser([gravat(t, 900 + i, "moellons_cour", .5, 60)], M=Tr(x, y, float(sol(x, y)) + t * .15) @ Rz(r.uniform(0, 6)))
    return [Piece("cour_sol", o, son="terre", note="trou de 50 cm de rayon sous la margelle du puits")]


@objet((FL[0] - .95, FL[1] - .75, -.30), (FL[0] + .95, FL[1] + .75, -.10), (3.6, 4.9, .75), (FL[0], FL[1], -.18), (6.6, 6.6, 1.3), angle=40, fond=("cour_sol",))
def flaque():
    """Rain water left in the hollow: a still sheet, the bank cuts its outline."""
    from objets_facade import flaque_rive
    a = set(bpy.data.objects); A = arbre(charger("cour", ["cour_sol"])[0]); [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o not in a]]; q = flaque_rive(FL[0], FL[1], .30, .20, CZ - .036, A, 36, SIZE["eau_flaque"], .22)
    return [Piece("flaque", q, son="eau", note="plan d'eau immobile et sa rive de boue ; reflète le ciel ; à remplacer si possible par une matière d'eau")]


@objet((CX0 - .02, CY0 - .02, -.30), (CX1 + .02, CY0 + 1.12, 0), (1.9, 6.3, 1.2), (4.3, 4.35, -.06), (6.2, 6.4, 2.0), angle=60)
def cour_trottoir():
    """Cement walk along the house, poured in four goes: one slab has sunk, one has broken in two, the edge is eaten away."""
    r = random.Random(12); X = (CX0 + .004, 2.62, 4.12, 5.50, CX1 - .004); o = []; y0, y1 = CY0 + .003, CY0 + .95
    def bord(a, b, n, d, amp):
        out = []; e = 0
        for i in range(n + 1):
            e = e * .6 + r.uniform(-1, 1) * amp; out.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n + (e * max(0, math.sin(PI * i / n)) ** .3 if d else 0)))
        return out
    casse = [(3.30 + .10 * math.sin(k * 2.2) + .05 * math.sin(k * 5.1 + 1), y0 + (y1 - y0) * k) for k in np.linspace(0, 1, 15)]     # the crack across the second slab
    for i, (a, b) in enumerate(zip(X, X[1:])):
        a, b = a + .005, b - .005; av = bord((b, y1), (a, y1), 26, 1, .008)
        if i == 0:                                                             # corner knocked off
            av = [p for p in av if p[0] > a + .24] + [(a + .20, y1 - .055), (a + .125, y1 - .085), (a + .06, y1 - .160), (a, y1 - .215)]
        if i == 1:
            g = [p for p in av if p[0] < 3.30 - .06]; d = [p for p in av if p[0] > 3.30 + .06]; L = [([(a, y0)] + [(x - .004, y) for x, y in casse] + g, -.006, -.014), ([(b, y0)] + d + [(x + .004, y) for x, y in casse[::-1]], .012, .016)]
        else:
            L = [([(a, y0), (b, y0)] + av, (-.010, 0, 0, .006)[i], (.006, 0, -.012, .004)[i])]
        for P, tx, ty in L:
            c = Vector((sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P), 0)); q = plaque([P], .13, .010, "cour_dalle"); q.data.transform(Tr(c + Vector((0, 0, -.116 + (-.022 if i == 2 else 0)))) @ Rx(ty - .018) @ Ry(tx) @ Tr(-c)); o.append(q)
    for i in range(9):
        t = r.uniform(.012, .030); x = r.uniform(1.32, 1.62); y = y1 + r.uniform(-.05, .12); o += poser([gravat(t, 940 + i, "cour_dalle", .5, 70)], M=Tr(x, y, float(sol(x, y)) + t * .3) @ Rz(r.uniform(0, 6)))
    return [Piece("cour_trottoir", o, son="ciment", note="10 cm sous le sol de la cuisine")]


# ------------------------------------------------------------------ walls
def appui(x0, x1, z, M, prof=.105, dedans_=.035):
    """Cement sill outside a window, sloping, with its drip edge. M: frame of the wall."""
    L = x1 - x0 + .12; q = loft([[(x, p, h) for p, h in arrondi([(0, .0), (prof, -.012), (prof, -.045), (prof - .018, -.047), (0, -.050), (-dedans_, -.050), (-dedans_, .004), (0, 0)], [0, .006, .004, .002, 0, 0, 0, 0], 2)[:-1]] for x in np.linspace(-L / 2, L / 2, 7)], "ciment_use", (True, True), 30)
    boxuv(q); poser([q], M=M @ Tr((x0 + x1) / 2, z, 0) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); q.data.flip_normals(); return [q]      # this frame is a mirror: the faces have to be turned back


@objet((CX0 - .06, CY0 - .02, CZ - .02), (CX0 + .13, CY1 + .05, CH + .02), (5.9, 7.2, 1.35), (CX0, 7.4, 1.25), (4.4, 4.9, 2.9), angle=78)
def cour_mur_ouest():
    H = CH - CZ; z = -CZ; a, b = 6.20 - CY0, 7.20 - CY0
    o = paroi("mur", M_O, CY1 + .02 - CY0, H, ZC, [breche(1.02, .52, .36, .30, 201), breche(4.55, .40, .30, .22, 202), breche(6.35, 2.30, .34, .26, 203), breche(3.72, 2.62, .20, .12, 204)], [(a, 1.0 + z, b, 2.2 + z)], .04, 31, du=.0, onde=.006, fissures=[fissure((b + .02, 2.2 + z), (4.35, 2.95), 101, .0040), fissure((a - .01, 1.0 + z), (1.30, .62), 102, .0036), fissure((6.10, 2.10), (5.10, .55), 103, .0030), fissure((b, 1.02 + z), (4.30, .62), 104, .0032)])
    return [Piece("cour_mur_ouest", o + appui(a, b, 1.0 + z, M_O), son="ciment", note="face extérieure du mur droit du couloir, avec l'appui de sa fenêtre")]


@objet((CX0 - .05, CY0 - .06, CZ - .02), (CX1 + .02, CY0 + .13, CH + .02), (4.4, 9.4, 1.35), (4.3, CY0, 1.30), (6.2, 7.6, 2.9), angle=66, fond=("cour_sol",))
def cour_mur_sud():
    H = CH - CZ; z = -CZ; s = lambda x: CX1 - x; T = [(s(PORTE_J[1]), z, s(PORTE_J[0]), PORTE_J[2] + z), (s(FEN[1]), FEN[2] + z, s(FEN[0]), FEN[3] + z), (s(PORTE_S[1]), z, s(PORTE_S[0]), PORTE_S[2] + z), (s(CLA[1]), CLA[2] + z, s(CLA[0]), CLA[3] + z)]
    o = paroi("mur", M_S, s(CX0 - .02), H, ZC, [breche(.42, 1.45, .24, .34, 211), breche(2.55, .46, .34, .24, 212), breche(2.06, 2.66, .26, .15, 213), breche(4.62, 1.05, .13, .20, 214)], T, .04, 32, du=.35, onde=.006, fissures=[fissure((T[1][0] - .01, T[1][3]), (2.86, 2.90), 111, .0036), fissure((T[1][2], T[1][1]), (4.62, .50), 112, .0034), fissure((T[2][2], T[2][3]), (2.25, 2.72), 113, .0032), fissure((T[0][0], T[0][3]), (4.55, 2.80), 114, .0030)])
    return [Piece("cour_mur_sud", o + appui(T[1][0], T[1][2], T[1][1], M_S), son="ciment", note="face extérieure de la cuisine et de la salle d'eau")]


@objet((CX0 - .05, CY1 - .18, CZ - .06), (XA + .06, CY1 + .32, 2.50), (4.6, 7.2, 1.35), (2.5, CY1, 1.05), (4.3, 9.0, 2.7), angle=56, fond=("cour_sol",))
def cour_mur_axxam():
    """The front of the old house: rubble bedded in earth, bulging, leaning back; two flat stones left as steps for the roof."""
    L = XA + .02 - CX0 + .02; o = mur_nu("mur", M_A, [(0, -.04), (L, -.04), (L, 2.605), (0, 2.605)], .30, 11500, "moellons_cour", .050, 8, .030); r = random.Random(4)
    for x, z in ((2.55, .62), (2.95, 1.10), (2.62, 1.58)):
        a, b = .11, .055; o.append(solide(lambda X, Y, Z, x=x, z=z: rbox(X, Y, Z, (x, CY1 - .01, z), (a + .02 * np.sin(Y * 30), .13, b * .55), .016) + .012 * bruit(X + x, Y, Z, 9) + .003 * bruit(X, Y, Z, 40), (x - .2, CY1 - .20, z - .1), (x + .2, CY1 + .16, z + .1), .010, "pierre_meule", 420, "marche"))
    return [Piece("cour_mur_axxam", o, son="pierre", note="face extérieure du mur d'entrée de l'axxam ; trois pierres saillantes servent d'échelons")]


def cloture(nom, M, L, contour, graine, breches=()):
    return paroi(nom, M, L, HC, [(99, "cour_parpaing", 0.0, 2.0)], breches, (), .20, graine, .005, .30, contour=contour, tranche="cour_parpaing")


def mortier(M, x0, x1, graine, trous=()):
    """Bed of mortar on top of the wall, thrown with the trowel, and the broken bottles stuck in it. Returns (mortar, glass)."""
    r = random.Random(graine); m, v = [], []; n = int((x1 - x0) / .055); A = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; h = .036 + .014 * noise.noise(Vector((x * 5, graine, 0))) + .010 * noise.noise(Vector((x * 17, graine, 3))); e = lambda k: .012 * noise.noise(Vector((x * 9, k, graine)))
        A.append([(x, HC - .004, .008 + e(1)), (x, HC + h * .55, .004 + e(2)), (x, HC + h, -.045 + e(3)), (x, HC + h * 1.08, -.10 + e(4)), (x, HC + h, -.155 + e(5)), (x, HC + h * .5, -.204 + e(6)), (x, HC - .004, -.208 + e(7))])
    q = loft(A, "ciment_use", (True, True), 50); boxuv(q); m.append(q); x = x0 + .05
    while x < x1 - .05:                                                        # shards: a piece of bottle, curved, its edge up
        k = r.random(); R_ = r.uniform(.032, .042); w, h = r.uniform(.5, 1.3), r.uniform(.045, .105); mat = "verre_vert" if k < .52 else "verre_the" if k < .82 else "verre_vitre"; f = 5; B = []; haut_ = [h * r.uniform(.35, 1.0) for _ in range(f + 1)]; haut_[r.randrange(1, f)] = h * 1.15
        for i in range(f + 1):
            a = (i / f - .5) * w
            for z, ri in ((-.012, R_), (haut_[i], R_), (haut_[i], R_ - .0032), (-.012, R_ - .0032)):
                B.append((math.sin(a) * ri, z, math.cos(a) * ri - R_))
        g = make("tesson", B, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(f) for j in range(4)] + [(0, 3, 2, 1), tuple(f * 4 + j for j in range(4))], mat); boxuv(g)
        if sum((Vector(p.center) - Vector((0, h * .4, -.002))).dot(p.normal) * p.area for p in g.data.polygons) < 0:
            g.data.flip_normals()
        v += poser([lisser(g, 40)], M=M @ Tr(x, HC + .036, r.uniform(-.155, -.045)) @ Ry(r.uniform(0, 6.28)) @ Rx(r.uniform(-.30, .30))); x += r.uniform(.028, .085)
    return poser(m, M=M), v


@objet((XA - .03, CY1 - .03, CZ - .02), (CX1 + .22, CY1 + .23, HC + CZ + .20), (5.0, 7.4, 1.35), (5.4, CY1, 1.05), (3.9, 8.6, 2.7), angle=56, fond=("cour_sol", "cour_mur_axxam"))
def cour_mur_nord():
    L = CX1 + .20 - XA; c = [(0, 0), (L, 0), (L, HC), (2.203, HC), (2.197, 2.21), (1.803, 2.20), (1.797, HC), (0, HC)]; o = cloture("mur", M_N, L, c, 41); g = random.Random(6)
    a, v = mortier(M_N, 0.0, 1.79, 3); b, w = mortier(M_N, 2.21, L, 4)
    return [Piece("cour_mur_nord", o + a + b, son="ciment", note="parpaings nus ; il en manque un au dernier rang"), Piece("tessons_nord", v + w, son="verre", note="verre planté dans le mortier : blesse si on grimpe")]


@objet((CX1 - .16, CY0 - .02, CZ - .04), (CX1 + .30, CY1 + .22, HC + CZ + .41), (3.6, 6.6, 1.35), (CX1, 7.3, 1.10), (4.9, 5.2, 2.8), angle=74, fond=("cour_sol", "cour_mur_nord"))
def cour_mur_est():
    """Two stretches of bare blocks and the two posts of the gate."""
    s0, s1 = CY1 - PORTAIL[1], CY1 - PORTAIL[0]; L = CY1 - CY0; c1 = [(0, 0), (s0 - .20, 0), (s0 - .20, HC), (0, HC)]; c2 = [(s1 + .20, 0), (L, 0), (L, HC), (s1 + .20, HC)]
    o = cloture("mur", M_E, L, c1, 42) + cloture("mur", M_E, L, c2, 43); a, v = mortier(M_E, 0, s0 - .215, 7); b, w = mortier(M_E, s1 + .215, L, 8)
    for s in (s0 - .10, s1 + .10):                                             # posts, cast in planks, a worn pyramid on top
        q = solide(lambda x, y, z, s=s: rbox(x, y, z, (s, 1.31, -.10), (.112, 1.36, .152), .010) + .0030 * bruit(x, y, z, 5) + .0008 * bruit(x, y, z, 40) + .02 * np.maximum(0, .03 - np.abs(y - .5 - s * .2)) * np.maximum(0, np.sin(z * 60 + s)), (s - .13, -.06, -.27), (s + .13, 2.68, .07), .016, "beton_coffre", 1500, "poteau"); boxuv(q)
        k = [(-.135, .175), (-.145, .165), (-.145, .130), (-.115, .118)]; A = [[(s + x, z, y - .10) for x, y in rrect(2 * (.112 + e), 2 * (.152 + e), .012, 2)] for z, e in ((2.655, -.02), (2.660, .026), (2.700, .030), (2.712, .020), (2.790, -.095))]; t = loft(A, "beton_coffre", (True, True), 25); boxuv(t); o += poser([q, t], M=M_E)
    return [Piece("cour_mur_est", o + a + b, son="ciment", note="mur de clôture et poteaux du portail"), Piece("tessons_est", v + w, son="verre", note="verre planté dans le mortier")]


# ------------------------------------------------------------------ roofs
@objet((-1.30, -.40, CH - .03), (7.62, 11.12, 3.30), (5.6, 8.6, 1.3), (2.4, 5.0, 2.86), (5.0, 6.2, 1.8), angle=72, fond=("cour_sol", "cour_mur_ouest", "cour_mur_sud"))
def toit_terrasse():
    """Flat concrete roof of the new house, as far as the corridor: it overhangs the yard; the edge has burst where the bars rusted."""
    r = random.Random(9); o = []
    def rive(a, b, eclats, n):
        """Edge from a to b, wandering, with the spalled places (position, length)."""
        a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; m = Vector((-t.y, t.x)); P = []; e = 0
        S = sorted(set(list(np.linspace(0, L, n)) + [c + l * k for c, l in eclats for k in np.linspace(-.5, .5, 9)]))
        for s in S:
            e = e * .7 + r.uniform(-1, 1) * .0018; k = max([0] + [1 - (abs(s - c) / (l * .5)) ** 4 for c, l in eclats if abs(s - c) < l * .5]); P.append(tuple(a + t * s + m * (e * (0 < s < L) + k * .034 * r.uniform(.7, 1.15))))
        return P[:-1]
    x1, y1 = CX0 + .30, CY0 + .55; ec1, ec2 = [(1.5, .42), (4.1, .30), (5.35, .55)], [(1.1, .50), (3.6, .34), (5.6, .46)]
    C = rive((-1.25, -.35), (7.55, -.35), [], 40) + rive((7.55, -.35), (7.55, y1), [], 20) + rive((7.55, y1), (x1, y1), ec1, 60) + rive((x1, y1), (x1, CY1), ec2, 60) + rive((x1, CY1), (-1.25, CY1), [], 12) + rive((-1.25, CY1), (-1.25, -.35), [], 40)
    q = plaque([C], .16, .007, "beton_coffre"); q.data.transform(Tr(0, 0, CH + .08)); boxuv(q); o.append(q)
    for s, l in ec1:                                                           # rusted bars laid bare
        for z in (.045, .115):
            o.append(tube([(7.55 - s - l * .5, y1 - .020, CH + z), (7.55 - s, y1 - .012, CH + z - .003), (7.55 - s + l * .5, y1 - .020, CH + z)], .0052, "fer_rouille", 6))
    for s, l in ec2:
        for z in (.045, .115):
            o.append(tube([(x1 - .020, y1 + s - l * .5, CH + z), (x1 - .012, y1 + s, CH + z - .003), (x1 - .020, y1 + s + l * .5, CH + z)], .0052, "fer_rouille", 6))
    lip = [(-1.25, CY1), (-1.25, -.35), (7.55, -.35), (7.55, y1), (x1, y1), (x1, CY1)]                                                                    # low upstand of blocks round the roof, set back
    return [Piece("toit_terrasse", o, son="ciment", note="dalle au-dessus du couloir, de la cuisine et de la salle d'eau ; débord de 30 à 55 cm sur la cour")]


@objet((-1.2, -.3, CH + .10), (7.6, 11.1, 4.35), (5.3, 8.8, 1.2), (2.6, 4.6, 3.3), (4.0, 7.0, 2.2), angle=60, fond=("cour_mur_ouest", "cour_mur_sud"))
def fers_attente():
    """Stubs of columns with their bars left long, for the storey that was never built."""
    o = []; r = random.Random(21)
    for x, y in ((1.12, 10.70), (1.12, 7.40), (1.12, 3.95), (4.42, 3.95), (7.20, 3.95), (1.12, .10), (4.42, .10), (7.20, .10)):
        z = CH + .155; h = r.uniform(.10, .20); s = .115; q = solide(lambda X, Y, Z: rbox(X, Y, Z, (x, y, z + h / 2 - .02), (s, s, h / 2 + .02), .012) + .010 * bruit(X, Y, Z, 14) * np.clip((Z - z - h * .5) / (h * .5), 0, 1) + .002 * bruit(X, Y, Z, 45), (x - .15, y - .15, z - .05), (x + .15, y + .15, z + h + .03), .012, "beton_coffre", 420, "souche"); boxuv(q); o.append(q); H_ = r.uniform(.70, .98); B = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            l = H_ * r.uniform(.86, 1.06); dx, dy = r.uniform(-.05, .05), r.uniform(-.05, .05); P = [(x + a * .078, y + b * .078, z + h - .03), (x + a * .078 + dx * .2, y + b * .078 + dy * .2, z + l * .5), (x + a * .078 + dx, y + b * .078 + dy, z + l)]
            if r.random() < .3:                                                # one was bent over to be out of the way
                P[-1] = (P[1][0] + a * .10, P[1][1] + b * .10, z + l * .78); P.append((P[1][0] + a * .22, P[1][1] + b * .22, z + l * .70))
            o.append(tube(spline(P, 3), .0062, "fer_rouille", 5))
        for k in range(r.choice((1, 2, 3))):
            zz = z + h + .07 + k * .15 + r.uniform(-.02, .02); d = .086; ti = r.uniform(-.04, .04); o.append(tube([(x - d, y - d, zz), (x + d, y - d, zz + ti), (x + d, y + d, zz + ti * .5), (x - d, y + d, zz - ti), (x - d, y - d + .004, zz + .004)], .0034, "fer_rouille", 4))
    return [Piece("fers_attente", o, son="métal", note="fers en attente d'un étage jamais construit")]


@objet((-4.72, 10.70, 2.05), (3.80, 15.42, 4.85), (6.0, 7.4, 1.7), (2.3, 12.6, 3.1), (5.6, 9.6, 3.2), angle=36, expo=.5, fond=("cour_mur_axxam", "cour_mur_nord"))
def toit_tuiles():
    """Front slope of the old house: round tiles laid dry, held down by stones, some slipped; the ridge bedded in mortar."""
    r = random.Random(33); o = []; ya, yb = 10.86, 15.02; pente = lambda y: 2.45 + (y - 11.6) * math.tan(math.radians(25)) if y < 11.6 else toit(y); za = toit(11.6) - .7 * (toit(15.05) - toit(11.6)) / (15.05 - 11.6); g = (toit(15.05) - toit(11.6)) / 3.45; Z = lambda y: toit(11.6) + (y - 11.6) * g + .318
    L = math.hypot(yb - ya, Z(yb) - Z(ya)); ey, ez = (yb - ya) / L, (Z(yb) - Z(ya)) / L; P = lambda x, s, d: (x, ya + ey * s - ez * d, Z(ya) + ez * s + ey * d); pas, exp_ = .222, .335; x0, x1 = -4.62, 3.70; nx = int((x1 - x0) / pas); V, F_, uv = [], [], []; T = SIZE["tuile_canal"]
    def tuile(cx, s0, dos, a, dx, d, fin, rang):
        """A tapered half pipe .45 long. dos: laid as a cover."""
        n = 6 if fin else 4; k0 = len(V); du, dv = r.random(), r.random(); rang = rang and x0 + .2 < cx < x1 - .2
        for ep in (0, -.013):
            for s, R_, h in ((0, .094 if dos else .080, .012 if dos else .004), (.44, .078 if dos else .094, -.004)):
                for i in range(n + 1):
                    t = PI * i / n; rr = R_ + ep; u, w = math.cos(t) * rr, math.sin(t) * rr * (.86 if dos else -.62) + (.030 if dos else .052); x = cx + u + dx * (s / .44 - .5) * 2; V.append(P(x + a * 0, s0 + s, w + h + d - .05))
        m = n + 1
        for q, A in ((0, 0), (1, 2 * m))[:1 if rang else 2]:                   # under the higher rows nobody looks
            for i in range(n):
                f = (k0 + A + i, k0 + A + i + 1, k0 + A + m + i + 1, k0 + A + m + i); f = f[::-1] if (q == 0) == dos or rang and not dos else f; F_.append(f); uv.append([(((j - k0) % m) / n * .27 / T + du, (((j - k0 - A) // m) * .44) / T + dv) for j in f])
        for i in range(n):                                                     # the lower end, which shows
            f = (k0 + i, k0 + 2 * m + i, k0 + 2 * m + i + 1, k0 + i + 1); f = f[::-1] if dos else f; F_.append(f); uv.append([(((j - k0) % m) / n * .27 / T + du, (.02 if j - k0 >= m else 0) + dv) for j in f])
    for i in range(nx + 1):
        for j in range(int(L / exp_)):
            cx = x0 + .11 + i * pas; s = j * exp_; vu = cx > .4; tuile(cx, s + r.uniform(-.012, .012), False, 0, r.uniform(-.004, .004), 0, vu, j)
            if i < nx and not (vu and r.random() < .022):
                gl = r.choice((-.06, -.10)) if vu and r.random() < .05 else 0; tuile(cx + pas / 2 + r.uniform(-.005, .005), s + gl + r.uniform(-.018, .018), True, 0, r.uniform(-.010, .010), .012 + r.uniform(-.003, .005), vu, j)
    o.append(lisser(maille("tuiles", V, F_, ["tuile_canal"], [0] * len(F_), uv), 60))
    b = [P(x, s, -.075) for x, s in ((x0, -.02), (x1, -.02), (x1, L), (x0, L))]; o.append(make("voliges", b + [(x, y, z + .02) for x, y, z in b], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "bois_gris"))     # boards under the eaves
    for i in range(int((x1 - x0) / .46)):                                      # rafter ends over the wall
        x = x0 + .30 + i * .46
        if x > -.2:
            o.append(rondin(P(x, .03, -.125), P(x, .75, -.125), .040, .044, 50 + i, "bois_gris", 4, 7, .3, 1))
    q = [tour(arrondi([(.0, 0), (.108, 0), (.112, .02), (.100, .46), (.088, .46), (.0, .46)], .004, 1), "tuile_canal", 14) for _ in range(0)]
    for i in range(int((x1 - x0) / .38)):                                      # ridge tiles
        x = x0 + i * .38; V2 = []; vu = x > -1; n = 7
        for s, R_ in ((0, .118), (.44, .100)):
            for ep in (0, -.014):
                for k in range(n + 1):
                    t = PI * k / n; V2.append((x + s, 15.05 + math.cos(t) * (R_ + ep), Z(15.05) - .070 + math.sin(t) * (R_ + ep) + (.014 if s == 0 else 0)))
        m = n + 1; G = [(k, k + 1, 2 * m + k + 1, 2 * m + k) for k in range(n)] + [(m + k, 3 * m + k, 3 * m + k + 1, m + k + 1) for k in range(n)] + [(k, m + k, m + k + 1, k + 1) for k in range(n)] + [(2 * m + k, 2 * m + k + 1, 3 * m + k + 1, 3 * m + k) for k in range(n)]; t = make("faitiere", V2, G, "tuile_canal"); boxuv(t); c = Vector((x + .22, 15.05, Z(15.05) - .07))
        if sum((p.center - c).dot(p.normal) for p in list(t.data.polygons)[:n]) < 0:
            t.data.flip_normals()
        o.append(lisser(t, 50))
    for i in range(26):                                                        # stones holding the tiles down against the wind
        x, s = r.uniform(.6, 3.5), r.choice((.18, .18, 1.5, 2.9, 4.2)) + r.uniform(-.05, .05); t = r.uniform(.05, .085); o += poser([gravat(t, 700 + i, "moellons_cour", .5, 90)], M=Tr(P(x, s, .075 + t * .25)) @ Rz(r.uniform(0, 6)))
    return [Piece("toit_tuiles", o, son="terre cuite", note="pan avant du toit de l'axxam, au-dessus de axxam_toit_avant : cacher la peau unie « couverture » de ce fichier si elle dépasse")]


# ------------------------------------------------------------------ gate
def battant(w, h, sens):
    """One leaf of the gate in its own frame: X from the hinge to the middle, Y up, Z towards the yard."""
    m = "tole_bleue"; o = []; c = .036; B = lambda x0, y0, x1, y1, z=0, e=c, mat=m, bv=.0022: o.append(box((x1 - x0, y1 - y0, e), ((x0 + x1) / 2, (y0 + y1) / 2, z), mat, bev=bv, seg=2)); yt = 1.12
    B(0, 0, c, h); B(w - c, 0, w, h); B(c, 0, w - c, c); B(c, h - c, w - c, h); B(c, yt, w - c, yt + c); B(c, 1.56, w - c, 1.56 + c * .6, 0, .020)
    x0, x1, y0, y1 = c, w - c, c, yt; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; n = 9; V = []                      # sheet panel, dented, folded to a diamond point
    f = lambda x, y: .020 * max(0, 1 - max(abs(x - cx) / (cx - x0 - .02), abs(y - cy) / (cy - y0 - .02))) - .010 * math.exp(-(((x - cx * .7) / .10) ** 2 + ((y - .34) / .12) ** 2)) + .0016 * noise.noise(Vector((x * 6, y * 6, sens)))
    X, Y = lignes(x0 - .004, x1 + .004, .045), lignes(y0 - .004, y1 + .004, .045)
    for sg in (1, -1):
        q = make("tole", [(x, y, f(x, y) + sg * .0011) for y in Y for x in X], [(j * len(X) + i, j * len(X) + i + 1, (j + 1) * len(X) + i + 1, (j + 1) * len(X) + i)[::sg] for j in range(len(Y) - 1) for i in range(len(X) - 1)], m, True); boxuv(q); o.append(lisser(q, 25))
    nb = 6
    for i in range(1, nb):                                                     # bars, ending in spear heads above the top rail
        x = c + (w - 2 * c) * i / nb; o.append(tube([(x, yt + c - .003, 0), (x, h + .075, 0)], .0070, m, 8)); o.append(tour([(0, 0), (.0105, .002), (.0125, .010), (.0085, .018), (.0150, .040), (.0100, .072), (0, .115)], m, 8, (x, h + .070, 0), (-PI / 2, 0, 0)))
    for i in range(nb):                                                        # a scroll in each gap of the upper band
        x = c + (w - 2 * c) * (i + .5) / nb; s = 1 if i % 2 else -1; R_ = (w - 2 * c) / nb * .5 - .009; P = []
        for k in range(23):
            t = k / 22; a = 3.4 * PI * (1 - t); P.append((x + s * math.cos(a) * R_ * (.25 + .75 * t), 1.862 + math.sin(a) * R_ * (.25 + .75 * t), 0))
        Q = [(a_, 3.566 - b_, 0) for a_, b_, _ in P[::-1]]; o.append(tube(P + Q, .0042, m, 6, flat=1.6))
    for y in (.32, h - .30):                                                   # hinges: knuckles welded to the frame
        o.append(tour(arrondi([(0, 0), (.0135, 0), (.0135, .080), (0, .080)], .002, 1), "fer_rouille", 12, (-.0145, y, .006), (-PI / 2, 0, 0))); B(-.010, y + .012, .012, y + .068, .006, .008, "fer_rouille", .001)
    return o


def maillons(P, r, l, mat="fer_rouille"):
    """Chain along P: one link every l, turned a quarter each time."""
    o = []; P = [Vector(p) for p in P]; S = [0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + (b - a).length)
    n = int(S[-1] / l); at = lambda s: next((P[i].lerp(P[i + 1], (s - S[i]) / max(1e-9, S[i + 1] - S[i])) for i in range(len(P) - 1) if s <= S[i + 1] + 1e-9), P[-1])
    for i in range(n):
        a, b = at(i * l), at((i + 1) * l); c = (a + b) / 2; t = (b - a).normalized(); q = t.to_track_quat("X", "Z").to_matrix().to_4x4(); h, w = l * .5 + r * 1.6, l * .32; Q = [(math.copysign(max(0, h - w), math.cos(g)) + w * math.cos(g), w * math.sin(g), 0) for g in np.linspace(0, 2 * PI, 11)[:-1]]; A = []
        for k in range(10):
            d = (Vector(Q[(k + 1) % 10]) - Vector(Q[k - 1])).normalized(); nrm = Vector((d.y, -d.x, 0)); A.append([tuple(Vector(Q[k]) + nrm * math.cos(e) * r + Vector((0, 0, math.sin(e) * r))) for e in np.linspace(0, 2 * PI, 6)[:-1]])
        m = loft(A + [A[0]], mat, deg=70); m.data.transform(Matrix.Translation(c) @ q @ Rx((i % 2) * PI / 2 + .3 * math.sin(i * 2.1))); o.append(m)
    return o


@objet((CX1 - .30, PORTAIL[0] - .06, CZ - .02), (CX1 + .22, PORTAIL[1] + .06, 2.32), (4.75, 8.7, 1.35), (CX1 - .05, 9.4, 1.10), (5.2, 7.7, 2.5), angle=54, fond=("cour_sol", "cour_mur_est", "cour_mur_nord"))
def portail():
    """Two leaves of blue sheet steel, chained shut from the yard side: the way out one can see and not take."""
    w, h = .776, 2.02; y0, y1 = PORTAIL; xz = CX1 + .02; z0 = CZ + .075; P = []
    for nom, yh, s in (("g", y1 - .018, 1), ("d", y0 + .018, -1)):             # s = 1: X runs towards -y
        F_ = Matrix(((0, 0, -1, xz), (-s, 0, 0, yh), (0, 1, 0, z0), (0, 0, 0, 1))); o = battant(w, h, s)
        if s < 0:
            for q in o:
                q.data.flip_normals()
        poser(o, M=F_)
        P.append(Piece("portail_" + nom, o, "ouvrant", (xz - .006, yh + s * .0145, z0 + 1.0), (0, 0, 1), -s * 95, masse=46, son="métal", note="s'ouvre vers la cour, une fois la chaîne ôtée", contact=("gonds_portail", "chaine_portail", "cadenas_portail")))
    g = []
    for yh, s in ((y1 - .018, 1), (y0 + .018, -1)):
        for z in (.32, h - .30):
            g += [tour(arrondi([(0, 0), (.0135, 0), (.0135, .045), (0, .045)], .002, 1), "fer_rouille", 12, (xz - .006, yh + s * .0145, z0 + z - .047)), box((.012, .05, .040), (xz - .006, yh + s * .036, z0 + z - .025), "fer_rouille", bev=.0015)]
    P.append(Piece("gonds_portail", g, son="métal", note="scellés dans les poteaux"))
    zc, xm = z0 + 1.235, xz; ym = (y0 + y1) / 2; b = w - .036 - (w - .072) / 6; ya, yb = y1 - .018 - (b + .0) , y0 + .018 + b      # last bar of each leaf
    r = .034; lo = [(xm + .016, ya + .008, zc), (xm + .018, ym, zc - .012), (xm + .016, yb - .008, zc), (xm - .006, yb - .026, zc - .006), (xm - .026, yb - .012, zc - .012), (xm - .040, ym - .045, zc - .040), (xm - .046, ym, zc - .058), (xm - .040, ym + .045, zc - .040), (xm - .026, ya + .012, zc - .012), (xm - .006, ya + .026, zc - .006), (xm + .016, ya + .008, zc)]
    P.append(Piece("chaine_portail", maillons([tuple(p) for p in spline(lo, 6)] , .0040, .0265) + maillons([(xm - .044, ym - .01, zc - .070), (xm - .046, ym - .020, zc - .16), (xm - .044, ym - .018, zc - .26)], .0040, .0265), "libre", masse=1.4, son="métal", note="passe entre les deux derniers barreaux"))
    k = Tr(xm - .050, ym + .004, zc - .098) @ Ry(-PI / 2) @ Rz(.10); q = [solide(lambda x, y, z: rbox(x, y, z, (0, -.022, 0), (.0225, .0190, .0085), .004) + .0002 * bruit(x, y, z, 160), (-.026, -.044, -.012), (.026, 0, .012), .0011, "laiton", 900, "corps"), tube([(-.0135, -.004, 0), (-.0135, .016, 0)] + [(.0135 * math.cos(a), .016 + .0135 * math.sin(a), 0) for a in np.linspace(PI, 0, 9)[1:-1]] + [(.0135, .016, 0), (.0135, -.004, 0)], .0036, "chrome", 9), atelier.tour(arrondi([(.0072, .0), (.0072, .0008), (.0060, .0013), (.0056, .0009), (0, .0009)], .0003, 1), "laiton", 32, (0, -.0275, .0083)), box((.0013, .0066, .0006), (0, -.0275, .0093), "noir", bev=0), tour([(.0017, 0), (.0017, .0006), (0, .0006)], "noir", 12, (0, -.0255, .0090))] + [lettrage("AMANE", .0052, .0002, "noir_use", Tr(0, -.0135, .0088), .2), lettrage("أمان", .0105, .0002, "noir_use", Tr(.0005, -.0205, -.0088) @ Ry(PI), .8), lettrage("40", .0042, .0002, "noir_use", Tr(0, -.0345, -.0088) @ Ry(PI), .2)] + [tour(arrondi([(.0021, 0), (.0021, .0004), (0, .0007)], .0003, 1), "laiton", 14, (x, -.0375, .0083)) for x in (-.0185, .0185)]
    P.append(Piece("cadenas_portail", poser(q, M=k), "libre", masse=.18, son="métal", note="neuf, brillant : quelqu'un a fermé la grille depuis peu ; à retirer quand le joueur a la clé"))
    return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
