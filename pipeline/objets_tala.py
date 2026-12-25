"""Water, plants, lamps and everything the women left at the spring (tala). Goes with objets_source.py, same place, same frame.

usage: objets_tala.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_tala.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_source import *
from objets_olives import touche, bord_doux, orienter, leger
from mathutils.bvhtree import BVHTree
from objets_jardin import Feuillage
from objets_rue import Fouillis, HERBE, ORTIE, RONCE, FENOUIL
from objets_axxam import amphore, cruche, ecuelle, poterie
from objets_cour import maillons
from objets_petits import bracelet
from rustique import bougie
from drapes import garder, drape as drape_, longueurs
from formes import tissu
from objets_petits import souder

import textures_chambre, textures_cuisine, textures_cour, textures_sous_sol, textures_objets

AVANT = set(ATELIER)
SIZE.update(TAILLE_M)
BUDGET.update(cruches_source=11500, bague_source=9000, timbale_source=4400, lessive_source=5200, bassine_source=7400)
lieu("source")
B2, B3, B4, B5 = (-.66, 1.36, 1.92, 2.98), (-.70, .70, -1.28, -.50), (-3.33, -1.07, -4.28, -2.72), (1.67, 3.65, -5.90, -5.50)      # inside of the basins


def surfaces(*noms):
    """Delivered pieces of the spring as surfaces to lay things on."""
    o = charger("source", noms); t = [arbre(q) for q in o]
    for q in o:
        bpy.data.objects.remove(q)
    return t


# ------------------------------------------------------------------ water
def nappe_eau(k, b, chutes=(), tris=900, pas=.034, garde=None, pli=.0010):
    """Sheet of basin k: rings where a spout falls, a shiver elsewhere."""
    z = EAU[k - 1]
    def f(x, y):
        h = z + pli * vn(x, y, 2.6, k) + .0005 * vn(x, y, 8, k)
        for cx, cy, a in chutes:
            q = np.hypot(x - cx, y - cy); h = h + a * np.cos(q * 62) * np.exp(-q * 4.5) + a * 1.6 * np.exp(-(q / .030) ** 2)
        return h
    return nappe("eau", f, lignes(b[0], b[1], pas), lignes(b[2], b[3], pas), "eau_source", garde, tris)


def filet(P_, r0, graine, tris=0, r1=.45):
    """Thread of water that leaves a spout: flat on the stone, round in the air, thinner and wavering as it falls."""
    S_ = spline([tuple(p) for p in P_], 5); n = len(S_); r = random.Random(graine); return tube(S_, [r0 * (1 - (1 - r1) * min(1, i / (n * .6))) * (1 + .10 * math.sin(i * 1.9 + graine)) for i in range(n)], "filet_source", 9, wob=.10)


JETS = {1: ((.02, 2.43), (.02, 2.335)), 2: ((.70, 2.43), (.70, 2.330))}


@objet((-3.6, -7.0, -.65), (3.8, 5.0, 1.0), (-.6, .4, 1.7), (.35, 2.9, .55), (1.4, 1.2, 2.5), angle=56, fond=("source_voute",))
def eaux_source():
    """Five sheets, one for each basin: what the place is played with is what they reflect."""
    c = (OEX, 3.95); oval = lambda x, y: math.hypot((x - c[0]) / KO[0], y - c[1]) < 1.10 or (y > c[1] and abs(x - OEX) < 1.40)
    P = [Piece("eau_source_1", [nappe_eau(1, (-1.05, 1.75, 2.80, 4.95), (), 700, .06, oval, .0014)], son="eau", note="nappe à part, translucide ; à la fin elle descend de 40 cm et découvre le passage"),
         Piece("eau_source_2", [nappe_eau(2, B2, [(x, y - .012, .0022) for _, (x, y) in JETS.values()], 2600, .024)], son="eau"),
         Piece("eau_source_3", [nappe_eau(3, B3, ((0, -.90, .0018),), 1700, .024)], son="eau"),
         Piece("eau_source_4", [nappe_eau(4, B4, (), 900, .06, None, .0013)], son="eau", note="le voile flotte dessus"),
         Piece("eau_source_5", [nappe_eau(5, B5, ((2.60, -5.665, .0016),), 1300, .028)], son="eau")]
    f = lambda x, y: plan_s(x, y) + .008 - .055 + .018 + .0012 * vn(x, y, 9, 40); g = lambda x, y: float(gouttiere(np.array([[x]]), np.array([[y]]))[0, 0]) < .080 and pave(x, y); P.append(Piece("eau_rigoles", [nappe("filet", f, lignes(-2.0, 2.9, .030), lignes(-5.30, 1.90, .040), "eau_source", g, 2200)], son="eau", note="ce qui court dans les deux rigoles"))
    P.append(Piece("flaque_abreuvoir", [nappe("flaque", lambda x, y: ZT - .042 + 0 * x, lignes(1.35, 3.6, .05), lignes(-6.95, -6.04, .05), "eau_flaque", lambda x, y: float(boue_s(np.array([[x]]), np.array([[y]]))[0, 0]) < ZT - .026, 900)], son="eau", note="flaque devant l'abreuvoir")); return P


@objet((-.25, -5.75, -.25), (2.75, 2.85, .95), (-.55, 1.0, 1.15), (.36, 2.40, .60), (1.2, 1.0, 1.9), angle=36, fond=("bassin_becs", "eau_source_2"))
def filets_source():
    """What runs. In the game a thread stops when its basin has gone dark."""
    P = []
    for k, ((x, y0), (_, y1)) in JETS.items():
        P.append(Piece("filet_bec_%d" % k, [filet([(x, 2.80, .836), (x, 2.60, .832), (x, y0 + .015, .826), (x, y0 - .030, .806), (x + .003, y0 - .062, .735), (x - .002, y1 - .008, .56), (x, y1 - .012, EAU[1] - .01)], .0155, k)], son="eau", note="filet du bec %d ; à masquer quand le bassin 2 s'éteint. Faire défiler la matière le long du filet" % k))
    P.append(Piece("filet_pilier", [filet([(0, -.60, .660), (0, -.74, .655), (0, -.775, .645), (.002, -.815, .600), (-.002, -.862, .50), (0, -.898, EAU[2] - .01)], .0105, 3)], son="eau", note="filet du bassin 3"))
    P.append(Piece("filet_abreuvoir", [filet([(2.60, -5.24, -.020), (2.60, -5.50, -.030), (2.60, -5.572, -.040), (2.602, -5.612, -.075), (2.60, -5.655, EAU[4] - .01)], .0140, 4)], son="eau", note="filet du bassin 5")); return P


# ------------------------------------------------------------------ nine places for a lamp
PLACES = ((-3.70, .98, NZ + .018), (-3.70, 2.62, NZ + .018), (3.70, .98, NZ + .018), (3.70, 2.62, NZ + .018), (1.58, 3.22, 1.02), (3.70, -1.62, .472), (-2.15, -4.72, 1.334), (-3.40, -2.65, .40), (3.30, -5.23, .010))
OU = ("niche de gauche, devant", "niche de gauche, au fond", "niche de droite, devant", "niche de droite, au fond", "margelle du bassin de l'œil", "banc de droite", "pierre en saillie du mur écran", "coin du lavoir", "bord du parvis, au-dessus de l'abreuvoir")


def fondre(o, tris):
    for _ in range(4):
        n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if n > tris * 1.1:
            o.data.normals_split_custom_set([(0, 0, 0)] * len(o.data.loops)); souder(o, 1e-6); m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; apply(o); lisser(o, 60)
    return o


@objet((-3.95, -5.45, -.05), (3.95, 3.45, 1.55), (1.0, 2.3, 1.50), (1.58, 3.22, 1.03), (.6, 1.8, 2.2), angle=24, fond=("bassin_oeil", "bassin_becs"))
def places_lampe():
    """Nine flat stones on which lamps have stood for a hundred years: black in the middle, wax down the sides."""
    T = surfaces("bassin_oeil", "source_murs", "murs_parvis", "mur_ecran", "lavoir_source", "bords_parvis", "source_sol"); P = []; r = random.Random(81)
    for i, (x, y, z) in enumerate(PLACES):
        h = touche(T, (x, y, z + .10), (0, 0, -1)); z = h.z if h else z; w, l = r.uniform(.058, .072), r.uniform(.052, .066); a = r.uniform(-.5, .5); o = poser([dresse((0, 0, .008), (w, l, .011), 810 + i, 260, .006, 3, mat="pierre_marche", pas=.005)], M=Tr(x, y, z) @ Rz(a))
        t = r.uniform(.006, .016); b = poser(bougie(t, r.uniform(.010, .014), 82 + i), M=Tr(x + r.uniform(-.018, .018), y + r.uniform(-.015, .015), z + .0185) @ Rz(r.uniform(0, 6))); [fondre(q, 380) for q in b]; n = 22; s = [(0, 0, 0)] + [(q * w * 1.0 * k * math.cos(2 * PI * j / n), q * l * 1.0 * k * math.sin(2 * PI * j / n), 0) for q in (.55, .92) for j in range(n) for k in (1 + .10 * math.sin(3 * 2 * PI * j / n + i),)]
        q = make("suie", s, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + j, 1 + n + j, 1 + n + (j + 1) % n, 1 + (j + 1) % n) for j in range(n)], "suie", True); A = arbre(o[0])
        for v in q.data.vertices:
            g = A.ray_cast(Vector((x + v.co.x * .8, y + v.co.y * .8, z + .10)), Vector((0, 0, -1)))[0]; v.co = Vector((x + v.co.x * .8, y + v.co.y * .8, (g.z if g else z + .018) + .0006))
        boxuv(q, .5, (r.random(), r.random())); q["uv"] = 1; P.append(Piece("place_lampe_%d" % (i + 1), o + [q] + b, origine=(x, y, z + .019), son="pierre", note="place de lampe : %s. Une lampe posée ici se reflète dans certains bassins seulement" % OU[i]))
    return P


# ------------------------------------------------------------------ what grows
def coussin(T, p, n, t, g, mat="mousse_source"):
    """Cushion of moss moulded on whatever is under it."""
    r = random.Random(g); n = Vector(n).normalized(); u = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); w = n.cross(u); m = 14; V, F_ = [], []; ph = [r.uniform(0, 6.28) for _ in range(3)]; k1 = r.uniform(.45, 1.0); vide = 0
    for i, q in enumerate((0, .38, .72, 1.0)):
        for j in range(m if i else 1):
            a = 2 * PI * j / m; R_ = t * q * (1 + .34 * math.sin(2 * a + ph[0]) + .24 * math.sin(3 * a + ph[1]) + .15 * math.sin(5 * a + ph[2])); c = Vector(p) + u * math.cos(a) * R_ + w * math.sin(a) * R_ * k1; h = touche(T, c + n * .10, -n)
            if h is None or (h - c).length > .09 + t * .3:
                h = c - n * .02; vide += 1
            V.append(h + n * (t * .15 * (1 - q * q) ** .8 * (1 + .55 * noise.noise(Vector((a * 2, q * 5, g)))) - (.006 if i == 3 else 0)))
    if vide > 2:
        return None
    F_ = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + (i - 1) * m + j, 1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i - 1) * m + (j + 1) % m) for i in (1, 2) for j in range(m)]; o = make("mousse", V, F_, mat, True); boxuv(o, .40, (r.random(), r.random())); o["uv"] = 1; return lisser(o, 180)


def tenir(T, p, d, h=1.2):
    """Point and normal of the surface met from p along d."""
    b = [q for q in (t.ray_cast(Vector(p), Vector(d).normalized(), h) for t in T) if q[0] is not None]
    if not b:
        return None
    q = min(b, key=lambda s: s[3]); n = q[1]; return q[0], (n if n.dot(Vector(d)) < 0 else -n)


@objet((-4.6, -6.4, -.6), (4.6, 5.2, 3.7), (-.9, 1.6, 1.55), (.5, 3.9, 1.25), (1.6, 1.4, 2.4), angle=50, fond=("bassin_oeil", "bassin_becs", "source_voute"))
def verdure_source():
    """All that drinks here: maidenhair in every wet joint, moss in cushions, cress in the slow water."""
    r = random.Random(85); T = surfaces("roche_oeil", "bassin_oeil", "bassin_becs", "bassin_cruches", "source_facade", "source_murs", "lavoir_source", "abreuvoir_source", "bords_parvis"); f = Feuillage("capillaire"); M_ = []; Z = Vector((0, 0, 1))
    def touffe(p, n, t, k=4):
        """Tuft that comes out of a joint and hangs."""
        n = Vector(n).normalized(); u = Z.cross(n); u = u.normalized() if u.length > .1 else Vector((1, 0, 0))
        for j in range(k):
            a = (j - (k - 1) / 2) * .55 + r.gauss(0, .18); d = (n * r.uniform(.45, .95) + u * math.sin(a) + Z * (r.uniform(-.55, .30))).normalized(); x = d.cross(n + Z * .4); x = x.normalized() if x.length > .1 else u; z = x.cross(d).normalized(); Q = Matrix((x, d, z)).transposed().to_4x4(); Q.translation = Vector(p) - n * .01; f.feuille(Q, r.randrange(4), t * r.uniform(.75, 1.15), r.uniform(.25, .75), r.uniform(.05, .18), n=2)
    for _ in range(120):                                                       # the rock: along the cleft, round the eye, under the ledges
        k = r.random(); x, z = (OEX + r.gauss(.03, .10), r.uniform(1.35, 2.85)) if k < .30 else ((lambda a: (OEX + .72 * math.cos(a), OEZ + .52 * math.sin(a)))(r.uniform(-.2, 3.4)) if k < .52 else (r.uniform(-3.2, 3.2), r.uniform(.25, 2.8))); q = tenir(T[:1], (x, 2.6, z), (0, 1, 0), 2.4)
        if q and (k < .52 or noise.noise(Vector((x * .9, z * 1.3, 4))) > .02):
            touffe(q[0], q[1], r.uniform(.13, .27), r.choice((3, 4, 5)))
    for a in np.linspace(PI - .1, 2 * PI + .1, 15):                            # joints of the first basin
        c = Vector((OEX + 1.31 * KO[0] * math.cos(a + r.gauss(0, .05)) * 1.3, 3.95 + 1.31 * 1.3 * math.sin(a), r.choice((.335, .725)) + r.gauss(0, .01))); d = Vector((OEX, 3.95, c.z)) - c; q = tenir(T[1:2], c, d, 1.0)
        if q and r.random() < .62:
            touffe(q[0], q[1], r.uniform(.09, .17), 3)
    for x, y, z, d in ((-.13, -.95, .60, (0, 1, 0)), (.15, -.95, .57, (0, 1, 0)), (.02, -.95, .53, (0, 1, 0)), (-.30, -.95, .42, (0, 1, 0)), (.02, 2.2, .70, (0, 1, 0)), (.12, 2.2, .73, (0, 1, 0)), (.62, 2.2, .71, (0, 1, 0)), (.80, 2.2, .74, (0, 1, 0)), (.36, 2.2, .48, (0, 1, 0)), (2.45, -5.4, -.12, (0, 1, 0)), (2.76, -5.45, -.15, (0, 1, 0))):
        q = tenir(T, (x, y, z), d, 1.2)
        if q:
            touffe(q[0], q[1], r.uniform(.11, .19), 4)
    for s in (-1, 1):                                                          # foot of the side walls and inner corners of the front
        for _ in range(9):
            y = r.uniform(.3, 4.0); q = tenir(T[5:6], (s * 2.9, y, r.uniform(.05, .45)), (s, 0, 0), 1.2)
            if q:
                touffe(q[0], q[1], r.uniform(.08, .17), 3)
    J = [(lambda a, R_: (Vector((OEX + KO[0] * R_ * math.cos(a), 3.95 + R_ * math.sin(a), 1.25)), Vector((0, 0, -1))))(r.uniform(PI, 2 * PI), r.uniform(1.03, 1.30)) for _ in range(22)] + [(Vector((r.uniform(-.78, 1.48), r.choice((1.80, 1.93)), .75)), Vector((0, 0, -1))) for _ in range(7)] + [(Vector((r.uniform(-.8, .8), r.choice((-1.40, -1.27)), .75)), Vector((0, 0, -1))) for _ in range(4)] + [(Vector((r.uniform(-3.4, -1.0), r.choice((-2.57, -2.72)), .7)), Vector((0, 0, -1))) for _ in range(6)] + [(Vector((r.uniform(1.6, 3.7), r.choice((-5.46, -5.98)), .3)), Vector((0, 0, -1))) for _ in range(6)] + [(Vector((s * 2.6, r.uniform(.2, 3.6), r.uniform(.02, .35))), Vector((s, 0, 0))) for s in (-1, 1) for _ in range(6)] + [(Vector((r.uniform(1, 3.9), -5.6, r.uniform(-.45, -.05))), Vector((0, 1, 0))) for _ in range(7)]
    for i, (p, d) in enumerate(J):
        q = tenir(T, p, d, 1.9)
        if q:
            M_.append(coussin(T, q[0], q[1] if abs(d.z) < .5 else (0, 0, 1), r.uniform(.045, .115), 860 + i))
    c = Feuillage("cresson")
    def rond(x, y, z, t):
        Q = Tr(x, y, z + r.uniform(.003, .012)) @ Rz(r.uniform(0, 6.28)) @ Rx(r.gauss(0, .04)); k = len(c.V); a = r.randrange(4); cx, cy = a % 2, a // 2; n = 3
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n, j / n; c.V.append(tuple(Q @ Vector(((u - .5) * t, (v - .5) * t, .016 * math.sin(PI * u) * math.sin(PI * v) * r.uniform(.5, 1.4))))); c.U.append(((cx + .01 + u * .98) / 2, 1 - (cy + 1 - .01 - v * .98) / 2))
        c.F += [(k + j * (n + 1) + i, k + j * (n + 1) + i + 1, k + (j + 1) * (n + 1) + i + 1, k + (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    for x, y, t in [(r.uniform(3.0, 3.55), r.uniform(-5.84, -5.58), r.uniform(.20, .32)) for _ in range(8)] + [(r.uniform(1.75, 2.1), r.uniform(-5.84, -5.60), r.uniform(.16, .26)) for _ in range(3)]:
        rond(x, y, EAU[4], t)
    for x, y, t in ((1.18, 2.02, .24), (1.24, 2.20, .20), (1.05, 2.0, .16)):
        rond(x, y, EAU[1], t)
    for x, y, t in ((-3.18, -4.0, .30), (-3.2, -3.72, .24), (-3.0, -4.15, .22), (-1.22, -4.12, .22)):
        rond(x, y, EAU[3], t)
    for x, y, t in ((-.56, -1.17, .18), (.58, -.66, .17)):
        rond(x, y, EAU[2], t)
    for t in np.linspace(.15, .95, 9):                                         # the gutter
        a = RIG[0]; k = min(3, int(t * 4)); u = t * 4 - k; x, y = (a[k][j] * (1 - u) + a[k + 1][j] * u for j in (0, 1)); rond(x + r.gauss(0, .02), y, float(sol_s(np.array([[x]]), np.array([[y]]))[0, 0]) + .022, r.uniform(.12, .20))
    return [Piece("capillaires", [f.objet("capillaires")], son="feuillage", note="fougères des joints mouillés ; deux faces, découpe par l'alpha"), Piece("mousses_source", [q for q in M_ if q], son="mousse", note="coussins de mousse moulés sur la pierre"), Piece("cresson_source", [c.objet("cresson")], son="feuillage", note="à plat sur l'eau ; deux faces")]


def bois_tala():
    """The trees round the spring, in the round (semis.py): evergreen oaks over the rock, olives and ashes on the terraces. None where the moon comes from, over the left shoulder of whoever comes down."""
    from semis import Semis
    z = lambda x, y: float(ter_s(np.array([[x]]), np.array([[y]]))[0, 0]); marche = lambda x, y: math.hypot(max(abs(x) - 4, 0), max(-9 - y, 0, y - 1)); S_ = Semis("source", "bois_tala", 88, marche); r = random.Random(89); T = [(1, -8.2, 8.4, 6.6), (1, -13.5, 6.0, 7.2), (1, -4.9, 10.2, 5.4), (1, 9.6, 9.0, 5.6), (1, 16.5, 7.4, 7.0), (0, -10.8, 2.2, 4.8), (0, -16.8, .4, 5.8), (2, -8.8, -2.6, 8.0), (0, 12.6, 3.2, 5.6), (0, 17.6, -1.8, 5.0), (0, 14.2, -9.8, 5.9), (0, 20.4, -8.0, 5.2), (2, 10.6, -13.2, 8.8), (0, 16.4, -17.6, 5.6), (1, 5.4, -19.5, 5.2)]
    for c, x, y, h in T:
        S_.arbre(c, x, y, z(x, y) - .06, h)
    n = 0
    while n < 400 and len(S_.B) < 34:
        n += 1; x, y = r.uniform(-19, 22), r.uniform(-21, 10.5)
        if bati_s(x, y) or math.hypot(max(abs(x) - 5.2, 0), max(-9.5 - y, 0, y - 6.5)) < 1.2 or (x > 4 and abs(y - float(betes(x))) < 1.9) or any(math.hypot(x - a, y - b) < 1.3 for _, a, b, _ in T) or (x < -4 and y < -4 and x + y * .5 > -16):
            continue
        S_.buisson(x, y, z(x, y) - .05, r.uniform(.6, 2.0), 2.2)
    S_.ecrire()


@objet((-19, -23, -9), (23, 8, 11), (.2, -4.4, 1.6), (5.2, -7.6, .5), (0, -3, 3.6), angle=62, expo=.45, fond=("source_terrain",))
def plantes_tala():
    """The bank: oleander where the water goes, canes, brambles over the walls, dry fennel and grass on the slope."""
    bois_tala(); r = random.Random(87); a_ = lambda: r.uniform(0, 3.14); z = lambda x, y: float(ter_s(np.array([[x]]), np.array([[y]]))[0, 0]); f = Fouillis("plantes_sauvages"); l = Fouillis("laurier_rose"); hors = lambda x, y: not bati_s(x, y) and not (x > 4 and abs(y - float(betes(x))) < 1.15)
    def laurier(x, y, h, n):
        for i in range(n):
            a, q = r.uniform(0, 6.28), r.uniform(0, .34) * h; u, v = x + q * math.cos(a), y + q * math.sin(a); l.plante(u, v, z(u, v) - .05, h * r.uniform(.55, 1.05), r.choice((0, 0, 0, 3, 3, 3, 1, 2)), a + PI / 2, 1, r.uniform(.0, .40), r.uniform(.8, 1.1))
    for x, y, h, n in ((5.1, -4.55, 1.5, 17), (6.4, -4.4, 1.8, 20), (7.9, -5.0, 1.6, 16), (9.6, -5.3, 1.7, 14), (5.4, -8.45, 1.5, 16), (7.0, -8.6, 1.9, 19), (8.9, -9.1, 1.6, 14), (3.6, -8.75, 1.3, 14), (-1.9, -8.4, 1.5, 15), (11.5, -6.0, 1.7, 12), (11.8, -9.6, 1.6, 12)):
        laurier(x, y, h, n)
    n = 0
    while n < 560:                                                             # the near bank, seen from the paving
        k = r.random(); x, y = (r.uniform(-9, 9), r.uniform(-13.5, -6.5)) if k < .62 else ((r.uniform(-9.5, -4.2), r.uniform(-4.9, 2.6)) if k < .82 else (r.uniform(4.2, 10.5), r.uniform(-5, 2.6)))
        if hors(x, y):
            n += 1; q = r.random(); b = noise.noise(Vector((x * .35, y * .35, 2))); c = HERBE if q < .52 + b * .4 else RONCE if q < .74 else FENOUIL if q < .92 else ORTIE; f.plante(x, y, z(x, y) - .04, {HERBE: r.uniform(.30, .75), RONCE: r.uniform(.6, 1.25), FENOUIL: r.uniform(1.0, 2.1), ORTIE: r.uniform(.5, 1.0)}[c], c, a_(), 2, .08)
    n = 0
    while n < 260:
        x, y = r.uniform(-18, 21), r.uniform(-22, 7)
        if hors(x, y) and (y < -13 or abs(x) > 9):
            n += 1; q = r.random(); c = FENOUIL if q < .45 else RONCE if q < .72 else HERBE; f.plante(x, y, z(x, y) - .05, {FENOUIL: r.uniform(1.3, 2.4), RONCE: r.uniform(.9, 1.6), HERBE: r.uniform(.5, .9)}[c], c, a_(), 2)
    for _ in range(46):                                                        # brambles and grass that hang over the low walls
        k = r.random(); x, y, t, a = (-4.12, r.uniform(-4.5, -.8), 1.60, PI / 2) if k < .34 else (r.uniform(-1.0, 4.6), -7.78, float(.36 + .10 * 2), 0) if k < .72 else (4.12, r.uniform(-4.9, -.9), .84, -PI / 2); f.plante(x, y, t - .10, r.uniform(.30, .72), RONCE if r.random() < .55 else HERBE, a + r.gauss(0, .3), 2, .5)
    for _ in range(64):                                                        # the edge of the roof, the ledges of the rock
        x = r.uniform(-4.0, 4.0); y = r.uniform(-.12, .5) if r.random() < .7 else r.uniform(.5, 3.6); q = r.random(); f.plante(x, y, float(toit_s(x, y)) - .03, r.uniform(.18, .55) if q < .75 else r.uniform(.7, 1.3), HERBE if q < .75 else FENOUIL if q < .9 else RONCE, a_(), 2, .15)
    for _ in range(40):                                                        # between the slabs of the paving, against the walls
        k = r.random(); x, y = (r.uniform(-3.4, -3.86), r.uniform(-2.3, -.6)) if k < .25 else (r.uniform(3.4, 3.86), r.uniform(-5.0, -.7)) if k < .6 else (r.uniform(-.9, .9), r.uniform(-7.5, -7.35)) if k < .8 else (r.uniform(-3.3, -1), r.uniform(-4.62, -4.72)); f.plante(x, y, float(sol_s(np.array([[x]]), np.array([[y]]))[0, 0]) - .012, r.uniform(.10, .30), HERBE if r.random() < .7 else ORTIE, a_(), 2, .10)
    t = []; g = Feuillage("plantes_sauvages"); V, F_, U = [], [], []
    for cx, cy, k in ((6.3, -9.6, 20), (8.4, -4.1, 15), (-.6, -9.0, 15)):      # canes
        for i in range(k):
            x, y = cx + r.gauss(0, .42), cy + r.gauss(0, .30); h = r.uniform(2.2, 3.5); a = r.uniform(0, 6.28); p = r.uniform(.10, .50); z0 = z(x, y) - .05; C = [(x + math.cos(a) * p * s ** 2.2, y + math.sin(a) * p * s ** 2.2, z0 + h * s) for s in np.linspace(0, 1, 5)]; sec = r.random() < .35; t.append(tube(C, [.0135 * (1 - .70 * i / 4) for i in range(5)], "paille" if sec else "pousse_verte", 4))
            for s in np.linspace(.22, .99, 13):
                q = Vector(C[0]).lerp(Vector(C[-1]), 0); q = Vector((x + math.cos(a) * p * s ** 2.2, y + math.sin(a) * p * s ** 2.2, z0 + h * s)); b = r.uniform(0, 6.28); L = r.uniform(.42, .80); w = r.uniform(.020, .034); d = Vector((math.cos(b), math.sin(b), 0)); e = Vector((-d.y, d.x, 0)); k0 = len(V); V += [tuple(q + d * L * u_ + Vector((0, 0, L * (.55 * u_ - .85 * u_ ** 2.2))) + e * w * s_ * (1 - u_) ** .6) for u_ in (0, .4, .75, 1) for s_ in (-1, 1)]; F_ += [(k0 + 2 * j, k0 + 2 * j + 1, k0 + 2 * j + 3, k0 + 2 * j + 2) for j in range(3)]; U += [int(sec)] * 3
    b = maille("feuilles", V, F_, ["pousse_verte", "paille"], U, [[(V[j][0] * 3, V[j][2] * 3) for j in q] for q in F_]); bmx = bmesh.new(); bmx.from_mesh(b.data); d = bmesh.ops.duplicate(bmx, geom=bmx.faces[:])["geom"]; bmesh.ops.reverse_faces(bmx, faces=[q for q in d if isinstance(q, bmesh.types.BMFace)]); bmx.to_mesh(b.data); bmx.free(); lisser(b, 180)
    return [Piece("laurier_rose", [l.objet("lauriers")], son="feuillage", note="deux faces, découpe par l'alpha ; vent"), Piece("plantes_tala", [f.objet("plantes")], son="feuillage", note="herbe, ronces, fenouil sec, orties ; deux faces, découpe par l'alpha ; vent"), Piece("roseaux_tala", t + [b], son="feuillage", note="cannes ; vent")]


# ------------------------------------------------------------------ the wild fig tree and its rags
def figuier_tala():
    """Grown out of the rock beside the front: it leans over the paving, one limb hangs down behind the bench."""
    from arbres import Arbre
    T = surfaces("source_massif"); zr = touche(T, (4.80, .25, 9), (0, 0, -1)).z; A = Arbre(1926)
    t = A.membre([(4.95, .55, zr - .35), (4.82, .22, zr + .10), (4.62, -.14, zr + .55), (4.44, -.46, zr + .92)], .175, .130, pas=.09, tors=.012); n = len(t)
    def m(p, pts, r0, r1):
        return A.membre([tuple(A.P[p])] + pts, r0, r1, p, pas=.10, tors=.014)
    m(t[-1], [(4.05, -.74, 5.72), (3.42, -.86, 6.30), (2.62, -1.32, 6.82)], .092, .010); m(t[-1], [(4.02, -1.02, 5.24), (3.46, -1.66, 5.30), (2.92, -2.44, 5.02), (2.46, -3.16, 4.62)], .098, .010); m(t[-2], [(4.78, -.98, 5.02), (4.72, -1.62, 4.62), (4.46, -2.06, 3.86), (4.20, -2.38, 3.06), (4.02, -2.72, 2.42), (3.84, -2.98, 2.02)], .076, .007); m(t[-3], [(5.36, -.52, 5.36), (5.98, -1.02, 5.96), (6.72, -1.22, 6.24)], .080, .010)
    non = lambda p, m=0.0: p[2] < 1.72 or (p[0] < 3.55 and p[2] < 3.75) or (p[1] > -.62 and abs(p[0]) < 4.2 and p[2] < 3.85) or (p[0] < 4.3 and p[2] < 3.0 and p[1] > -1.4)
    pts = []; g = A.g
    while len(pts) < 860:
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q)
        if .25 < l < .95 + .10 * math.sin(4 * math.atan2(q[1], q[0])) and q[2] > -.62 and g.random() < .25 + .75 * l:
            p = np.array((3.95, -1.35, 5.75)) + q * (2.75, 2.25, 1.55)
            if not non(p):
                pts.append(p)
    while len(pts) < 980:
        p = np.array((4.05, -2.40, 2.95)) + g.normal(0, 1, 3) * (.34, .46, .50)
        if not non(p):
            pts.append(p)
    for e, k in (((2.5, -1.4, 6.9), 24), ((2.3, -3.4, 4.6), 24), ((3.8, -3.05, 2.15), 16), ((6.9, -1.3, 6.3), 20)):
        pts += [p for p in np.array(e) + g.normal(0, 1, (k, 3)) * (.34, .34, .24) if not non(p)]
    A.coloniser(pts, pas=.105, di=1.15, dk=.17, monte=.07, inertie=.70, hasard=.16, interdit=non, tours=150, depuis=n); A.girth(.0058, 2.30); A.adoucir(2, n); rac = []; q = random.Random(4)
    for x0, x1, z1, rr in ((4.70, 4.42, 2.0, .080), (4.90, 5.25, 1.2, .095), (4.60, 4.28, 3.1, .055), (5.05, 5.75, 2.3, .070)):       # roots that grip the rock down to the wet
        P_ = []; k = 13
        for i in range(k):
            u = i / (k - 1); x = x0 + (x1 - x0) * u ** .8 + .10 * math.sin(u * 8 + x1 * 5); z = zr - .02 + (z1 - zr) * u; h = touche(T, (x, -3, z), (0, 1, 0)); P_.append((x, (h.y if h else .3) + rr * .25 * (1 - u), z))
        rac += [(P_[i], P_[i + 1], rr * (1 - .70 * i / k), rr * (1 - .70 * (i + 1) / k)) for i in range(k - 1)]
    return A, rac


@objet((-3.6, -7.2, -.8), (8.2, 2.2, 8.4), (-.6, -5.6, 1.6), (3.9, -1.6, 3.9), (.5, -5.0, 5.0), angle=56, fond=("source_massif", "murs_parvis", "source_toit"))
def figuier_source():
    """The wild fig above the fountain. Under it women tied a strip of what they wore, one for each wish."""
    A, rac = figuier_tala(); r = random.Random(89); mat = "ecorce_vieux_figuier"
    def relief_(x, y, z, rr):
        k = np.clip(rr / .16, .05, 1.2); pli = bruit(x * .8 + 3, y * .8, z * 3.4, 6.5, 3); return k * (.017 * bruit(x, y, z * .8, 5) + .009 * bruit(x, y, z, 12, 1)) + np.clip(rr / .08, .1, 1) * (.0035 * bruit(x, y, z, 30, 2) - .0060 * np.clip(1 - np.abs(pli) * 5.5, 0, 1) ** 2)
    bois = A.bois(mat, .0165, .0135, 13000, relief_, (), rac); ram = A.rameaux(mat, .0165, ((.022, 5), (.012, 4), (0, 3)), .20); feu = Feuillage("feuilles_figue"); Z = Vector((0, 0, 1)); B = A.bouts(); n = 0
    for b in B:
        if r.random() < .42:
            continue
        ch = [b]
        while len(ch) < 4 and A.pa[ch[-1]] >= 0:
            ch.append(A.pa[ch[-1]])
        a0 = r.uniform(0, 6.28); vieux = r.random()
        for j in range(r.choice((2, 3, 3, 4, 5, 6))):
            q = ch[min(j // 2, len(ch) - 1)]; p = Vector(A.P[q]); d = Vector(A.P[ch[0]] - A.P[ch[min(2, len(ch) - 1)]]).normalized(); a = a0 + j * 2.4; u = d.cross(Z if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u); cote = u * math.cos(a) + w * math.sin(a); fane = min(1, max(0, vieux * .7 + r.gauss(.12, .22))); e = (cote * (1 - .45 * fane) + d * .35 * (1 - fane) + Vector((0, 0, -.25 - .95 * fane))).normalized(); x = e.cross(Z * (1 - .5 * fane) + cote * .5 + Vector((r.gauss(0, .25), r.gauss(0, .25), 0))).normalized(); z = x.cross(e); M = Matrix((x, e, z)).transposed().to_4x4(); M.translation = p + cote * A.R[q] * .7
            feu.feuille(M, 0 if fane < .34 else 1 if fane < .60 else 2 if fane < .86 else 3, r.choice((.16, .20, .24, .27)) * r.uniform(.92, 1.08), .05 + .30 * fane + r.uniform(-.05, .15), r.uniform(.06, .20) + .30 * fane * r.random(), n=1 if r.random() < .55 else 2); n += 1
    chute = Feuillage("feuilles_figue"); T = surfaces("source_sol", "lavoir_source", "bassin_cruches", "source_terrasse", "murs_parvis", "source_toit", "eau_source_4", "eau_source_3", "eau_source_5")
    for _ in range(92):                                                        # November: the rest of them are on the ground and on the water
        x, y = (r.gauss(2.6, 1.2), r.gauss(-2.6, 1.3)) if r.random() < .74 else (r.uniform(-3.3, 3.8), r.uniform(-7, .6)); h = tenir(T, (x, y, 3.0 if y < -.6 else 1.0), (0, 0, -1), 5)
        if h and h[1].z > .55 and math.hypot(x + .46, y + 3.05) > .36:             # none under the basin
            zn = (h[1] + Vector((r.gauss(0, .10), r.gauss(0, .10), 0))).normalized(); u = zn.cross(Vector((math.cos(_ * 2.4), math.sin(_ * 2.4), 0))).normalized(); w = zn.cross(u); M = Matrix((u, w, zn)).transposed().to_4x4(); M.translation = h[0] + zn * .006; chute.feuille(M, r.choice((2, 3, 3, 3, 1)), r.uniform(.15, .25), r.uniform(-.10, .02), r.uniform(-.02, .10), n=2)
    print("figuier :", len(bois.data.polygons), len(ram.data.polygons), len(B), "bouts,", n, "feuilles"); return [Piece("figuier_source", [bois], son="bois", note="figuier sauvage pris dans le rocher ; une branche descend derrière le banc"), Piece("figuier_source_rameaux", [ram], son="bois", note="branches fines ; vent"), Piece("figuier_source_feuilles", [feu.objet()], son="feuillage", note="deux faces, découpe par l'alpha ; vent"), Piece("feuilles_source", [chute.objet()], son="feuillage", note="feuilles tombées, sur les dalles et sur l'eau ; sans collision")]


def chiffon(p, L, w, mat, g, double=True, d=None, rb=.008):
    """Strip of cloth tied round a twig at p: the knot, and one or two tails that hang and turn."""
    r = random.Random(g); o = []; T = SIZE[mat]; q0, q1 = r.random(), r.random(); p = Vector(p)
    for k in range(2 if double else 1):
        l = L * (1 if k == 0 else r.uniform(.35, .8)); n = 7; m = 4; a0 = r.uniform(0, 6.28); tw = r.uniform(-1.6, 1.6); e = Vector((math.cos(a0), math.sin(a0), 0)); V, UV = [], []; ph = r.uniform(0, 6)
        for i in range(n + 1):
            t = i / n; c = p + e * (.012 + .030 * math.sin(min(1, t * 3) * PI / 2) + .02 * math.sin(t * 5 + ph)) + Vector((0, 0, .004 - l * t + .012 * math.exp(-t * 9))); a = a0 + PI / 2 + tw * t; u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); W = w * (.22 + .78 * float(smooth_(np.float64(t), .0, .30)))
            for j in range(m + 1):
                s_ = j / m - .5; bas = (r.uniform(-.018, .012) if i == n else 0); V.append(tuple(c + u * s_ * W + v * (.010 * math.sin(s_ * 7 + ph + t * 3) * (.4 + t)) + Vector((0, 0, bas)))); UV.append((q0 + s_ * w / T, q1 - l * t / T))
        s = make("queue", V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], mat, True, UV); mo = s.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0014, 0; apply(s); s["uv"] = 1; o.append(lisser(s, 70))
    d = Vector((1, 0, .2) if d is None else tuple(float(q) for q in d)).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u); l = min(.020, w * .55); tr = [p + (u * math.cos(a) + v * math.sin(a)) * (rb + .0016) + d * (l * a / 15.7 - l / 2) for a in np.linspace(0, 15.7, 19)]; o.append(tube(tr, .0036, mat, 4, flat=1.0))
    b = solide(lambda x, y, z: (np.sqrt((x / 1.0) ** 2 + (y / .8) ** 2 + (z / .85) ** 2) - .0085 - .0022 * np.sin(x * 520 + z * 340) - .0018 * np.sin(y * 610 - z * 260)) * .8, (-.014, -.014, -.014), (.014, .014, .014), .0032, mat, 60, "noeud"); boxuv(b, T); b["uv"] = 1; o += poser([b], M=Tr(*(p - Vector((0, 0, rb + .006))))); return o


@objet((2.2, -4.6, 1.2), (5.6, -.8, 4.4), (2.6, -3.9, 1.65), (3.95, -2.75, 2.15), (2.2, -3.2, 3.0), angle=34, fond=("murs_parvis", "figuier_source", "figuier_source_rameaux", "figuier_source_feuilles"))
def chiffons_source():
    """Threads and strips torn from a veil, a dress, a headscarf. The last one is of the bride's veil."""
    A, _ = figuier_tala(); r = random.Random(91); C_ = [i for i in range(len(A.P)) if A.P[i][2] < 3.35 and A.R[i] < .020 and A.P[i][0] > 3.4]; r.shuffle(C_); pris = []; D_ = []; o = []
    for i in C_:
        if len(pris) >= 25:
            break
        if all(np.linalg.norm(A.P[i] - q) > .085 for q in pris):
            pris.append(A.P[i]); D_.append((A.P[i] - A.P[A.pa[i]], float(A.R[i])))
    M_ = ("fouta_rayee", "robe_fleurie", "toile_rouge", "coton", "linceul", "vichy_rouge", "amendil", "laine_rouge", "coton_file", "fouta_rayee", "linceul", "toile_rouge")
    bas = min(range(len(pris)), key=lambda i: abs(pris[i][2] - 2.05) + .3 * abs(pris[i][1] + 2.9))
    for i, p in enumerate(pris):
        if i != bas:
            o += chiffon(p, r.uniform(.14, .42), r.uniform(.016, .040), M_[i % len(M_)], 910 + i, r.random() < .7, *D_[i])
    v = chiffon(pris[bas], .46, .055, "voile_mariee", 990, True, *D_[bas]); return [Piece("chiffons_source", o, son="tissu", note="chiffons votifs noués aux branches ; vent"), Piece("chiffon_voile", v, son="tissu", montre=1, note="à regarder : bande déchirée du voile de la mariée ; même étoffe que voile_source, et le nœud est frais")]


# ------------------------------------------------------------------ ivy
@objet((-7.2, -1.6, -.2), (7.2, 3.6, 5.6), (-.9, -4.3, 1.6), (-2.7, -.5, 2.8), (-.4, -3.6, 4.0), angle=56, fond=("source_tympan", "source_facade", "source_massif", "source_toit"))
def lierre_tala():
    """Ivy that comes over the drip course in curtains and has taken the rock on both sides."""
    r = random.Random(93); f = Feuillage("lierre"); ti = []; T = surfaces("source_tympan", "source_facade", "source_massif"); Z = Vector((0, 0, 1))
    def liane(p, a, L, r0, niv=0, dense=.9):
        """Wanders over whatever stands behind, seen from the front. a: heading, 0 up."""
        x, z = p; P = []; n = int(L / .11)
        for i in range(n):
            h = tenir(T, (x, -2.6, z), (0, 1, 0), 6.5)
            if h is None or z < .15 or z > 4.9:
                break
            if P and (h[0] - P[-1]).length > .42:
                break
            q, nn = h; nn = (nn + Vector((0, -.8, 0))).normalized(); P.append(q + nn * .010); t = i / n; u = Vector((1, 0, 0))
            for _ in range(2 if r.random() < .45 else 1):
                if r.random() < dense:
                    b = a + r.gauss(0, .75); y = u * math.sin(b) + Z * math.cos(b); y = (y + nn * r.uniform(.05, .50)).normalized(); xx = y.cross(nn).normalized(); zz = xx.cross(y).normalized(); M = Matrix((xx, y, zz)).transposed().to_4x4(); M.translation = q + nn * r.uniform(.015, .070) - y * .04; f.feuille(M, r.choice((0, 0, 1, 2, 2, 3)) if t < .75 else r.choice((1, 3, 3)), r.uniform(.20, .36) * (1 - .30 * t), r.uniform(-.22, .05), r.uniform(-.06, .16), n=1 if r.random() < .6 else 2)
            if niv < 2 and i > 2 and r.random() < .15:
                liane((x, z), a + r.choice((-1, 1)) * r.uniform(.5, 1.1), L * r.uniform(.25, .5), r0 * .6, niv + 1, dense)
            a += r.gauss(0, .20); a += ((PI if abs(a) > PI / 2 else 0) * (1 if a > 0 else -1) - a) * .08; x += math.sin(a) * .11; z += math.cos(a) * .11
        if len(P) > 2 and niv < 2:
            P = P[::2] + ([P[-1]] if len(P) % 2 == 0 else []); ti.append(tube(P, [r0 * (1 - .7 * i / (len(P) - 1)) for i in range(len(P))], "ecorce_ancienne", 4, wob=.25))
    for x0, k, L in ((-3.7, 7, 1.7), (-2.75, 5, 1.0), (-1.35, 3, .50), (3.45, 6, 1.5), (2.3, 3, .55)):                     # curtains
        for _ in range(k):
            x = x0 + r.gauss(0, .28); liane((x, HF - .03), PI + r.gauss(0, .22), L * r.uniform(.45, 1.15), .006, 1)
            h = tenir(T, (x, -2.6, HF + .03), (0, 1, 0), 4)
            if h:
                for j in range(3):
                    M = Tr(x + r.uniform(-.12, .12), h[0].y + r.uniform(-.03, .12), HF + .075) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.1, .5)); f.feuille(M, r.choice((0, 2)), r.uniform(.24, .38), .10, .10, n=2)
    for x0, z0, a, L in ((-4.5, 1.7, .1, 3.0), (-4.9, 1.9, -.3, 2.6), (-5.4, 2.0, .2, 2.4), (-4.4, 2.2, .5, 2.0), (4.5, 1.0, -.1, 2.6), (4.9, 1.1, .3, 2.8), (5.5, 1.1, -.2, 2.2), (4.35, 1.4, 0, 2.0)):
        liane((x0, z0), a, L, .013)
    return [Piece("lierre_tala", ti, son="bois", note="tiges du lierre, sans collision"), Piece("lierre_tala_feuilles", [f.objet("lierre")], son="feuillage", note="deux faces, découpe par l'alpha ; vent")]


# ------------------------------------------------------------------ what was left
def drap_tombe(nom, lo, w, h, mat, col, pin=lambda i: False, n=64, frisson=.05, serre=1.0, graine=1, tris=2600, frames=46, ep=.0018, M=None, uv0=(0, 0), pli=.35):
    """Cloth let fall from its place onto what is there. col: objects it meets. serre: how far it is bunched up at the start."""
    T = SIZE[mat]; m = max(8, int(n * h / w)); V, UV = [], []; r = np.random.default_rng(graine); ph = r.uniform(0, 6.28, 6)
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = (i / n - .5) * w, (j / m - .5) * h; k = frisson * (math.sin(u * 17 + ph[0] + 2 * math.sin(v * 6 + ph[1])) + .7 * math.sin(v * 21 + ph[2] + 2 * math.sin(u * 7 + ph[3])) + .4 * math.sin((u + v) * 33 + ph[4])); V.append((u * serre, v * serre, k)); UV.append(((u + w / 2) / T + uv0[0], (v + h / 2) / T + uv0[1]))
    o = make(nom, V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat, True, UV); o.data.transform(M or Tr(*lo)); o.data.update(); o = tissu(o, col, pin, frames, .22, pli, 2.0, tris, ep); o["uv"] = 1; return o


def tas_mouille(nom, c, R, col, tris, graine=9):
    """Wet dress dropped in loose pleats: they collapse on each other. c: middle of the heap at the start, R: its radius."""
    r = np.random.default_rng(graine); ph = r.uniform(0, 6.28, 6); n, m = 108, 30; T = SIZE["robe_fleurie"]; V, UV = [], []; l = np.cumsum(np.r_[0, np.full(n, .0174)])
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = i / n, j / m - .5; a = 2 * PI * 6 * u + .9 * math.sin(v * 5 + ph[0]) + .5 * math.sin(v * 11 + ph[1]); x = (u - .5) * 1.75 * R + .010 * math.sin(v * 9 + ph[2]); y = v * 2 * R * math.sqrt(max(.10, 1 - (x / (R * 1.02)) ** 2)) * .98; h = (.062 + .020 * math.sin(u * 9 + ph[3]) + .014 * math.sin(v * 8 + ph[4])) * (1 - .45 * min(1, math.hypot(x, y) / R) ** 2); z = h * math.sin(a); q = 1.1 * (1 - math.hypot(x, y) / R) + .4
            V.append((c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q), c[2] + z)); UV.append((l[i] / T, v * 2 * R / T))
    o = make(nom, V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], "robe_fleurie", True, UV); o = tissu(o, col, lambda i: False, 46, .45, .004, 3.0, tris, .0026, True, 8, 4); o["uv"] = 1; return o


def plan_eau(k, b):
    z = EAU[k - 1] - .004; return make("plan", [(b[0], b[2], z), (b[1], b[2], z), (b[1], b[3], z), (b[0], b[3], z)], [(0, 1, 2, 3)], "eau_source")


@objet((-3.55, -4.55, -.15), (-.75, -2.45, .62), (-.75, -2.1, 1.45), (-2.1, -3.42, .28), (-1.2, -2.2, 2.1), angle=40, fond=("lavoir_source", "eau_source_4", "mur_ecran"))
def voile_source():
    """The bride's veil, spread on the water of the washing basin; one corner is caught on the rim. A strip is missing."""
    L = charger("source", ("lavoir_source",)); n = 110; W = 1.40; r = np.random.default_rng(7); V, UV = [], []; c = Vector((-2.10, -3.42, 0)); ph = r.uniform(0, 6.28, 8)
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = (i / n - .5) * W, (j / n - .5) * W; u, v = u + .25, v - .22; q = math.hypot(u, v); a = math.atan2(v, u) + 1.9 * math.exp(-(q / .34) ** 2) + .5; k = q * (.80 - .30 * math.exp(-(q / .30) ** 2)) * (1 + .05 * math.sin(3 * a + ph[0]) + .04 * math.sin(5 * a + ph[1])); z = .40 + .030 * math.sin(a * 9 + q * 16 + ph[2]) * min(1, q * 4) + .022 * math.sin(a * 17 - q * 23 + ph[3]) * min(1, q * 3) + .012 * noise.noise(Vector((u * 14, v * 14, 3))); V.append((c.x - .12 + k * math.cos(a), c.y + .16 + k * math.sin(a), z)); UV.append((i / n, j / n))
    dec = lambda t: .930 + .016 * noise.noise(Vector((t * 9, 1, 0))) + .010 * noise.noise(Vector((t * 31, 2, 0)))      # the strip that is missing
    F_ = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n) if not (i / n > dec(j / n) and .30 + .02 * math.sin(i) < j / n)]; o = make("voile", V, F_, "voile_mariee", True, UV); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[q for q in b.verts if not q.link_faces], context="VERTS"); b.to_mesh(o.data); b.free()
    f = lambda x, y: EAU[3] - .012 + .034 * vn(x, y, 3.1, 51) + .014 * vn(x, y, 8, 52) - .055 * smooth_(np.hypot(x - c.x, y - c.y), .42, .74); e = nappe("fond", f, lignes(-3.40, -1.0, .05), lignes(-4.35, -2.65, .05), "eau_source"); v = tissu(o, L + [e], lambda i: False, 60, .10, .015, 3.0, 9500, 0, True, 6, 3); v["uv"] = 1; bord_doux(v, 3); [bpy.data.objects.remove(q) for q in L + [e]]
    return [Piece("voile_source", [v], "libre", masse=.15, son="tissu mouillé", montre=1, note="objet à trouver : le voile de la mariée ; une main au henné y est imprimée, il en manque une bande")]


@objet((-3.6, -4.95, -.02), (-.05, -2.3, .72), (.45, -1.75, 1.55), (-1.25, -3.45, .22), (-.2, -1.7, 2.2), angle=54, fond=("lavoir_source", "eau_source_4", "source_sol", "voile_source"))
def lessive_source():
    """The washing somebody left half done: linen on the slab, paddle, soap, enamel basin."""
    L = charger("source", ("lavoir_source",)); P = []; e = plan_eau(4, (-3.33, -1.07, -4.28, -2.72)); e.data.transform(Tr(0, 0, -.05)); l = drap_tombe("linge", (0, 0, 0), .92, .74, "fouta_rayee", L + [e], n=58, frisson=.030, serre=.72, graine=3, tris=2600, frames=46, ep=.0030, M=Tr(-2.80, -4.18, .58) @ Rz(.35)); P.append(Piece("linge_source", [l], son="tissu mouillé", note="fouta laissée sur la dalle, un pan dans l'eau")); A = [arbre(q) for q in L]
    def bat(x, y, z):
        w = np.interp(y, [-.20, -.19, -.05, .02, .06, .19, .205], [.020, .0165, .0150, .022, .074, .082, .078]); d = np.maximum(np.abs(x) - w, np.abs(y) - .203); d = np.sqrt(np.maximum(d + .006, 0) ** 2 + np.maximum(np.abs(z) - np.interp(y, [-.2, 0, .06, .2], [.0135, .0135, .0105, .0090]) + .006, 0) ** 2) - .006; return d + .0012 * bruit(x, y, z, 22) + .0005 * bruit(x * 4, y, z * 4, 60, 1)
    b = solide(bat, (-.10, -.22, -.03), (.10, .22, .03), .0042, "bois_mouille", 900, "battoir"); boxuv(b); q = touche(A, (-1.36, -4.36, .9), (0, 0, -1)); P.append(Piece("battoir_source", poser([b], M=Tr(q.x, q.y, q.z + .016) @ Rx(-.27) @ Rz(1.9)), "libre", masse=.45, son="bois", note="battoir à linge"))
    s = solide(lambda x, y, z: rbox(x, y, z, (0, 0, 0), (.036 - .010 * np.abs(y) / .03, .026, .017), .010) + .0022 * bruit(x, y, z, 26) + .003 * np.exp(-(x / .012) ** 2) * (z > 0), (-.04, -.03, -.02), (.04, .03, .02), .0038, "cire_use", 420, "savon"); boxuv(s); q = touche(A, (-1.62, -4.24, .9), (0, 0, -1)); P.append(Piece("savon_source", poser([s], M=Tr(q.x, q.y, q.z + .014) @ Rx(-.27) @ Rz(.5)), "libre", masse=.12, son="savon", note="morceau de savon de Marseille, fondu d'un côté"))
    [bpy.data.objects.remove(o) for o in L + [e]]; return P


@objet((-.80, -3.40, -.05), (-.12, -2.70, .30), (.05, -2.30, .85), (-.46, -3.05, .07), (-.9, -2.2, 1.6), angle=34, fond=("source_sol", "lavoir_source"))
def bassine_source():
    """Enamel basin with a wet dress left in it."""
    P = []
    gx, gy = np.meshgrid(np.linspace(-.17, .17, 60), np.linspace(-.17, .17, 60)); gx, gy = (q[np.hypot(gx, gy) < .168] for q in (gx, gy)); zb = float(np.max(sol_s(gx - .46, gy - 3.05))) + .001; R_, H_ = .235, .125; bas = tour(arrondi([(0, .004), (.150, .004), (.156, 0), (.166, .002), (R_ - .010, H_ - .012), (R_ + .010, H_ - .002), (R_ + .014, H_ + .001), (R_ + .010, H_ + .004), (R_ - .013, H_ - .008), (.163, .0065), (.152, .0085), (0, .0085)], [0, .002, .003, .005, .006, .002, .002, .002, .006, .008, .003, 0], 2), "email_blanc", 40, (0, 0, 0)); ann = tube([((R_ + .011) * math.cos(a), (R_ + .011) * math.sin(a), H_ + .001) for a in np.linspace(0, 2 * PI, 41)], .0032, "email_bleu", 5); M = Tr(-.46, -3.05, zb) @ Rz(.8) @ Rx(.012); poser([bas, ann], M=M)
    c = tour([(0, -.10), (.42, -.10), (.42, H_), (R_ - .013, H_ - .008), (.163, .0085), (.152, .0105), (0, .0105)], "noir", 40, (0, 0, 0)); poser([c], M=M); l2 = tas_mouille("linge", (-.46, -3.05, zb + .112), .150, [c], 3000); bpy.data.objects.remove(c); P.append(Piece("bassine_source", [bas, ann], son="métal émaillé", note="cuvette émaillée")); P.append(Piece("bassine_linge", [l2], son="tissu mouillé", note="robe mouillée en tas dans la cuvette")); return P


def savate(s, g):
    """Plastic slipper, one wide moulded band. s: 1 right, -1 left. Heel at y = 0."""
    cx = lambda y: s * .010 * np.sin(np.clip(y / .245, 0, 1) * PI * .9); w = lambda y: np.interp(y, [0, .012, .035, .07, .11, .155, .19, .222, .240, .247], [.010, .023, .0305, .0315, .0315, .0405, .0430, .0350, .0200, .006]); ht = lambda y: np.interp(y, [0, .06, .12, .17, .247], [.026, .025, .018, .015, .017]); w0 = w; w = lambda y: (w0(np.asarray(y) - .006) + w0(y) + w0(np.asarray(y) + .006)) / 3
    def sem(x, y, z):
        q = np.abs(x - cx(y)); d = np.maximum((q - w(y)) * .8, np.maximum(-y, y - .247)); t = ht(y) - .0035 * (1 - np.clip(q / np.maximum(w(y), .004), 0, 1) ** 4); r_ = .004; return np.sqrt(np.maximum(d + r_, 0) ** 2 + np.maximum(np.maximum(z - t, -z) + r_, 0) ** 2) - r_ + .0006 * np.maximum(0, np.sin(x * 900) * np.sin(y * 900)) * (z > t - .004)
    a = solide(sem, (-.06, -.004, -.002), (.06, .252, .032), .0030, "plastique_bleu_use", 1300, "semelle"); boxuv(a); V, F_, UV = [], [], []; n, m = 20, 6
    for j in range(m + 1):
        y = .118 + .078 * j / m
        for i in range(n + 1):
            t = PI * i / n; W = float(w(y)) + .003; k = 1 - .30 * abs(j / m - .5) ** 2; hh = .050 - .012 * j / m; x = float(cx(y)) - W * math.cos(t) * (1.0 if .15 < t < PI - .15 else .97); V.append((x, y + (.010 * math.sin(t) if j == m else -.012 * math.sin(t) if j == 0 else 0), .010 + hh * math.sin(t) ** .62 * k)); UV.append((i * .010 / .3, j * .013 / .3))
    b = make("bride", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if not (j in (2, 3) and i in (4, 7, 10, 12, 15))], "plastique_bleu_use", True, UV); mo = b.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0028, 1; apply(b); b["uv"] = 1; return [a, lisser(b, 40)]


@objet((-1.0, -4.3, -.04), (-.1, -3.3, .12), (.15, -3.0, .70), (-.55, -3.80, .03), (.0, -3.2, 1.2), angle=26, fond=("lavoir_source", "source_sol", "bassine_source", "bassine_linge"))
def savates_source():
    """A woman's plastic slippers, side by side at the edge of the washing basin, as one leaves them before stepping in."""
    o = []
    for s, x, a in ((1, .058, .10), (-1, -.060, -.05)):
        y = -3.86 + x; x = -.60 + .02 * s; o += poser(savate(s, 1), M=Tr(x, y, z_s(x - .02, y) + .004) @ Rz(PI / 2 + a) @ Tr(0, -.12, 0))
    return [Piece("savates_source", o, "libre", masse=.25, son="plastique", note="savates de femme, laissées bien rangées au bord du lavoir")]


@objet((-2.0, -4.0, -.05), (.4, 2.95, .1), (-1.5, 1.7, 1.5), (-1.45, -.7, 0), (-1.6, -.4, 2.0), angle=60, fond=("source_sol", "lavoir_source", "bassin_oeil", "bassin_becs"))
def pas_source():
    """Wet bare feet, from the washing basin to the basin of the eye. None comes back."""
    T = surfaces("source_sol"); V, F_, U = [], [], []; C = [Vector(tuple(p)) for p in spline([(-.66, -3.35, 0), (-.95, -2.35, 0), (-1.45, -1.25, 0), (-1.60, -.10, 0), (-1.42, 1.0, 0), (-1.18, 1.95, 0), (-1.05, 2.62, 0)], 10)]; S = [0]
    for a, b in zip(C, C[1:]):
        S.append(S[-1] + (b - a).length)
    s, k, r = .10, 0, random.Random(95)
    while s < S[-1]:
        i = max(1, next(j for j in range(len(S)) if S[j] >= s)); p = C[i - 1].lerp(C[i], (s - S[i - 1]) / (S[i] - S[i - 1])); d = (C[i] - C[i - 1]).normalized(); g = k % 2; e = Vector((d.y, -d.x, 0)); p = p + e * (.065 if g else -.065); a = r.gauss(0, .05) + (-.08 if g else .08); d = Rz(a).to_3x3() @ d; e = Vector((d.y, -d.x, 0)); b0 = len(V); nx, ny = 3, 5
        for v in range(ny + 1):
            for u in range(nx + 1):
                q = p + e * (u / nx - .5) * .24 + d * (v / ny - .5) * .34; h = touche(T, (q.x, q.y, .5), (0, 0, -1)); V.append((q.x, q.y, (h.z if h else 0) + .0028)); U.append(((.745 if g else .245) + (u / nx - .5) * .24, .495 + (v / ny - .5) * .34))
        F_ += [(b0 + v * (nx + 1) + u, b0 + v * (nx + 1) + u + 1, b0 + (v + 1) * (nx + 1) + u + 1, b0 + (v + 1) * (nx + 1) + u) for v in range(ny) for u in range(nx)]; s += r.uniform(.40, .52); k += 1
    o = maille("pas", V, F_, ["pas_mouilles"], [0] * len(F_), [[U[i] for i in q] for q in F_]); return [Piece("pas_source", [lisser(o, 180)], note="traces de pieds nus mouillés, du lavoir au bassin de l'œil ; décalque sans collision, qui peut sécher")]


def tranche(O, p, n, garde=1):
    """Cuts pots along a plane and closes the break. garde 1 keeps the side of n."""
    out = []
    for o in O:
        b = bmesh.new(); b.from_mesh(o.data); g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=Vector(n) * -garde, clear_outer=True, dist=1e-6)["geom_cut"]; e = [q for q in g if isinstance(q, bmesh.types.BMEdge)]
        if not b.faces:
            b.free(); continue
        if e:
            u = b.loops.layers.uv.active; f = [q for q in bmesh.ops.triangle_fill(b, use_beauty=True, edges=e, normal=Vector(n) * -garde)["geom"] if isinstance(q, bmesh.types.BMFace)]
            for q in f:
                for l in q.loops:
                    l[u].uv = (l.vert.co.x * 1.3 + l.vert.co.z, l.vert.co.y * 1.3)
        q = o.copy(); q.data = o.data.copy(); b.to_mesh(q.data); b.free(); bpy.context.scene.collection.objects.link(q); q["uv"] = 1; out.append(lisser(q, 40))
    return out


def au_sol(O, x, y, T, M, enfonce=.002):
    """Lays rigid things on the ground at x, y with the attitude M."""
    if not O:
        return []
    poser(O, M=M); z = min(v.co.z for o in O for v in o.data.vertices); h = touche(T, (x, y, 1.0), (0, 0, -1)); return poser(O, M=Tr(x, y, (h.z if h else 0) - z - enfonce))


@objet((-3.95, -4.2, -.05), (3.95, 2.75, 1.05), (1.35, -.55, 1.35), (.95, -1.75, .10), (1.9, -1.0, 2.2), angle=40, fond=("source_sol", "bassin_cruches", "eau_source_3", "murs_parvis"))
def cruches_source():
    """One jar was put under the spout, and it has been running over ever since. Two wait on the bench. One is in pieces."""
    P = []; T = surfaces("source_sol", "murs_parvis", "bassin_becs"); a = amphore(1, seed=4.0); h = touche(T, (.02, 2.30, .6), (0, 0, -1)); P.append(Piece("cruche_bec", poser(a, M=Tr(.02, 2.335, (h.z if h else .06) + .002) @ Rz(.5)), "libre", masse=3.2, son="terre cuite", note="cruche oubliée sous le bec 1 : pleine, elle déborde"))
    for k, (x, y, f, g, m) in enumerate(((3.66, -3.42, amphore, 5.0, .9), (3.72, -3.86, cruche, 6.0, 2.2))):
        h = touche(T, (x, y, 1.0), (0, 0, -1)); P.append(Piece("cruche_banc_%d" % (k + 1), poser(f(1, seed=g), M=Tr(x, y, (h.z if h else .47) + .001) @ Rz(m)), "libre", masse=2.4, son="terre cuite", note="cruche posée sur le banc"))
    c = cruche(1, seed=9.0); n1, n2 = Vector((.30, .20, 1)).normalized(), Vector((-.55, .35, .75)).normalized(); bas = tranche(c, (0, 0, .235), n1, -1); haut_ = tranche(c, (0, 0, .235), n1, 1); s1 = tranche(haut_, (.01, 0, .29), n2, 1); s2 = tranche(haut_, (.01, 0, .29), n2, -1); e1 = tranche(tranche(s2, (0, .01, .28), (0, 1, .2), 1), (.0, 0, 0), (1, .15, 0), 1); e2 = tranche(tranche(s2, (0, .01, .28), (0, 1, .2), 1), (.0, 0, 0), (1, .15, 0), -1); e3 = tranche(s2, (0, .01, .28), (0, 1, .2), -1)
    for q in c + haut_ + s2:
        bpy.data.objects.remove(q)
    o = au_sol(bas, .92, -1.72, T, Rz(.6) @ Rx(1.42)); o += au_sol(s1, 1.32, -1.92, T, Rz(2.2) @ Ry(1.75)); o += au_sol(e1, 1.06, -2.10, T, Rz(1.0) @ Rx(-1.5)); o += au_sol(e2, .70, -2.02, T, Rz(-.8) @ Rx(-1.2)); o += au_sol(e3, 1.42, -1.58, T, Rz(.3) @ Rx(1.75)); r = random.Random(97)
    for i in range(9):
        x, y = 1.05 + r.gauss(0, .22), -1.85 + r.gauss(0, .16); w = r.uniform(.010, .026); pt = [(w * r.uniform(.6, 1) * math.cos(a), w * r.uniform(.6, 1) * math.sin(a)) for a in np.linspace(0, 5.2, 5)]; q = make("tesson", [(px, py, z_) for z_ in (0, .0065) for px, py in pt], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i_, (i_ + 1) % 5, 5 + (i_ + 1) % 5, 5 + i_) for i_ in range(5)], "terre_cuite" if i % 3 else "poterie_kabyle"); boxuv(q); q["uv"] = 1; o += au_sol([q], x, y, T, Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.1, .1)), 0)
    P.append(Piece("cruche_cassee", o, son="terre cuite", note="cruche tombée, en morceaux")); return P


@objet((-2.4, 2.9, -.05), (-1.3, 3.95, .32), (-1.55, 2.45, .95), (-1.90, 3.42, .08), (-1.2, 2.2, 1.6), angle=30, fond=("source_sol", "roche_oeil", "bassin_oeil", "capillaires"))
def offrande_source():
    """What a bride brings a few days before her wedding: semolina, eggs, candles, and a little pot full of beans."""
    T = surfaces("source_sol"); x0, y0 = -1.90, 3.42; z = z_s(x0, y0); o = [dresse((x0, y0, z + .022), (.255, .180, .034), 960, 700, .012, 5, mat="pierre_marche")]; A = [arbre(o[0])]; zt = lambda x, y: touche(A, (x, y, .5), (0, 0, -1), Vector((x, y, z + .056))).z; P = [Piece("offrande_pierre", o, son="pierre", note="pierre plate devant l'œil")]; r = random.Random(98)
    e = ecuelle(.088, .046, "poterie_kabyle", 7.0, 32); ex, ey = x0 - .095, y0 + .035; fr = lambda x, y: .034 + .016 * np.exp(-((x / .045) ** 2 + (y / .045) ** 2)) + .0012 * bruit(x, y, 0 * x, 60)
    s = nappe("semoule", fr, lignes(-.076, .076, .0085), lignes(-.076, .076, .0085), "semoule_grain", lambda x, y: math.hypot(x, y) < .074, 300); q = [e, s] if not isinstance(e, list) else e + [s]; poser(q, M=Tr(ex, ey, zt(ex, ey) + .001) @ Rx(.02)); P.append(Piece("offrande_ecuelle", q, son="terre cuite", note="semoule de l'offrande"))
    oe = []
    for x, y, a in ((x0 + .030, y0 + .085, .4), (x0 + .072, y0 + .118, 2.0), (x0 + .076, y0 + .060, 4.1)):
        c = tour([(0, -.0270), (.0085, -.0252), (.0160, -.0185), (.0205, -.0080), (.0208, .0010), (.0185, .0110), (.0130, .0210), (.0065, .0268), (0, .0285)], "oeuf", 16); lisser(c, 80); oe += poser([c], M=Tr(x, y, zt(x, y) + .0202) @ Rz(a) @ Ry(PI / 2 - .10))
    P.append(Piece("offrande_oeufs", oe, "libre", masse=.18, son="œuf", note="trois œufs")); b = []
    for i, (x, y, h) in enumerate(((x0 - .190, y0 - .095, .040), (x0 - .140, y0 - .130, .021), (x0 + .175, y0 + .105, .030))):
        q = poser(bougie(h, .0115, 970 + i), M=Tr(x, y, zt(x, y) + .0005) @ Rz(i * 2.1)); b += [fondre(k, 520) for k in q]
    P.append(Piece("offrande_bougies", b, son="cire", note="bouts de bougies ; éteintes depuis longtemps, sauf une encore tiède"))
    px, py = x0 + .125, y0 - .055; pr = [(0, .004), (.028, .004), (.032, 0), (.037, .003), (.056, .036), (.060, .062), (.050, .088), (.043, .098), (.050, .112), (.0485, .1145), (.0455, .112), (.038, .098), (.044, .088), (.0535, .062), (.050, .037), (.030, .010), (0, .009)]; pot = poterie(pr, [0, .001, .002, .003, .02, .02, .01, .004, .001, .001, .001, .004, .01, .02, .02, .008, 0], "poterie_kabyle", .114, 1.0, seg=30, seed=12.0, wob=.0015); pot = pot if isinstance(pot, list) else [pot]; f = []
    for i in range(34):
        q = i / 34; R_ = .036 * math.sqrt(q); a = i * 2.4; c = tour([(0, -.0044), (.0052, -.0036), (.0085, -.0014), (.0088, .0012), (.0062, .0036), (0, .0046)], "feves", 9); c.data.transform(Matrix.Diagonal((1.12, .78, 1, 1))); lisser(c, 80); f += poser([c], M=Tr(R_ * math.cos(a), R_ * math.sin(a), .1015 + .010 * (1 - q) + r.uniform(-.002, .002)) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.7, .7)))
    M = Tr(px, py, zt(px, py) + .0005) @ Rz(1.2); P.append(Piece("pot_feves", poser(pot + f, M=M), "libre", masse=.55, son="terre cuite", montre=1, note="objet à trouver : petit pot plein de fèves, l'offrande de la mariée")); return P


@objet((-.7, -1.4, -.08), (1.4, 3.9, .16), (.14, -1.20, .62), (.305, -1.02, -.03), (.55, -.70, 1.3), angle=8, fond=("bassin_cruches",))
def bague_source():
    """At the bottom of the basin of the jars, among the gravel; and in the basin of the eye, the other half of the bracelet."""
    T = surfaces("bassin_cruches", "bassin_oeil"); n, m = 44, 7; V, F_, UV = [], [], []
    for i in range(n):
        a = 2 * PI * i / n; ch = math.exp(-((a - PI / 2) / .55) ** 2); w = .0024 + .0030 * ch; e = .0011 + .0007 * ch
        for j in range(m):
            b = 2 * PI * j / m; q = .0089 + e * math.cos(b) * (1 if math.cos(b) > 0 else .35); V.append((q * math.cos(a), q * math.sin(a), w * math.sin(b) * (1 + .06 * math.sin(a * 22) * (1 - ch)))); UV.append((a * .009 / .25, b * .002 / .25))
    o = [lisser(make("anneau", V, [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)], "argent_grave", True, UV), 60)]; c = tour([(.0040, 0), (.0041, .0010), (.0036, .0024), (.0022, .0034), (0, .0038)], "corail", 14); k = tour(arrondi([(.0050, -.0004), (.0050, .0012), (.0042, .0018), (.0040, .0008)], .0003, 1), "argent_grave", 18); o += poser([lisser(c, 80), lisser(k, 50)], M=Tr(0, .0101, 0) @ Rx(-PI / 2))
    G = [lathe([(.0007, -.0001), (.0006, .0004), (0, .0006)], "argent_grave", 5, (math.cos(z) * .0060, math.sin(z) * .0046, 0)) for z in [2 * PI * j / 14 for j in range(14)]]; o += poser(G, M=Tr(0, .0099, 0) @ Rx(-PI / 2)); p = touche(T, (.30, -1.02, .30), (0, 0, -1)); P = [Piece("bague_source", au_sol(o, .30, -1.02, T, Rz(.7) @ Rx(1.15), .0012), "libre", masse=.006, son="argent", montre=1, note="objet à trouver au fond du bassin des cruches : bague d'argent, un corail")]
    b = bracelet(1); d = tranche(b, (0, 0, 0), (0, 1, 0), 1); [bpy.data.objects.remove(q) for q in b]; P.append(Piece("bracelet_moitie", au_sol(d, .98, 3.42, T, Rz(.4) @ Rx(.35), .002), "libre", masse=.031, son="argent", montre=1, note="objet à trouver au fond du bassin de l'œil : la seconde moitié du bracelet ; visible quand l'eau a baissé")); return P


@objet((-.10, -1.62, .30), (.62, -.50, 1.0), (.98, -2.15, 1.10), (.26, -1.12, .56), (1.0, -1.9, 1.8), angle=36, fond=("source_facade", "bassin_cruches", "eau_source_3", "filet_pilier"))
def timbale_source():
    """Tin cup on its chain, for whoever passes."""
    T = surfaces("bassin_cruches", "source_facade"); h = touche(T, (.31, -2, .82), (0, 1, 0), Vector((.31, -.54, .82))); q = touche(T, (.30, -1.36, .9), (0, 0, -1)); o = [tube([(h.x + .016 * math.cos(a), h.y - .020 + .012 * math.cos(a) * 0, h.z - .012 + .016 * math.sin(a)) for a in np.linspace(0, 2 * PI, 17)], .0028, "fer_rouille", 6), tube([(h.x, h.y + .03, h.z + .004), (h.x, h.y - .018, h.z + .004), (h.x, h.y - .026, h.z - .002)], .0045, "fer_rouille", 6)]; z = q.z
    cup = tour(arrondi([(0, .002), (.030, .002), (.032, 0), (.034, .002), (.0390, .072), (.0410, .074), (.0405, .0760), (.0385, .0752), (.0370, .071), (.0322, .004), (0, .0036)], [0, .001, .001, .002, .001, .0008, .0006, .0008, .001, .002, 0], 1), "zinc_galva", 26); an = tube([(.0365, 0, .062), (.056, 0, .064), (.064, 0, .050), (.060, 0, .030), (.050, 0, .018), (.0345, 0, .016)], .0028, "zinc_galva", 5, flat=.5); M = Tr(q.x + .01, q.y - .005, z + .0405) @ Rz(2.2) @ Ry(PI / 2 - .05); poser([cup, an], M=M)
    ch = spline([(h.x, h.y - .024, h.z - .028), (.335, -.72, .575), (.345, -.93, .475), (.335, -1.12, .45), (.32, -1.255, .455), (.312, -1.305, z + .008), (.306, -1.345, z + .012)], 8); o += maillons([tuple(p) for p in ch], .0016, .0165); return [Piece("timbale_source", [cup, an], "libre", masse=.08, son="métal", note="timbale en fer-blanc"), Piece("timbale_chaine", o, son="chaîne", note="chaîne scellée dans le pilier")]


@objet((-.75, -.75, 2.45), (.75, -.40, 3.25), (.2, -4.4, 1.6), (0, -.5, 2.85), (-1.4, -3.4, 3.2), angle=24, fond=("source_tympan", "source_facade"))
def interdit_source():
    """Municipal stencil on the lime, gone over twice."""
    T = surfaces("source_tympan"); W, H = 1.02, .51; n, m = 22, 11; V, U, ok = [], [], {}
    for j in range(m + 1):
        for i in range(n + 1):
            x, z = .01 + (i / n - .5) * W, 2.845 + (j / m - .5) * H; h = tenir(T, (x, -1.2, z), (0, 1, 0), 1.2); y = h[0].y if h else 9; ok[len(V)] = h is not None and y < -.44; V.append((x, y - .0022, z)); U.append((i / n, .5 + .5 * j / m))
    F_ = [q for j in range(m) for i in range(n) for q in [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)] if all(ok[k] for k in q)]; o = maille("pochoir", V, F_, ["pochoir_source"], [0] * len(F_), [[U[i] for i in q] for q in F_]); return [Piece("interdit_source", [lisser(o, 180)], note="« Interdit de laver dans les bassins à boire. La commune. » Décalque, sans collision")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
