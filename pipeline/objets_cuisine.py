"""The kitchen, refitted in the seventies, prop by prop, for Unreal. One .glb per part, one picture per prop.

usage: objets_cuisine.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_cuisine.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see cuisine/pieces.json.
The room lies to the right of the corridor, behind a new door in its right wall (y 1.06 to 1.94), and opens onto the courtyard.
"""
from rustique import *
import textures_cuisine
from textures_cuisine import BOITES
import formes

formes.FIN = .0032
tour_, tube_ = tour, tube

SIZE.update(TAILLE_M)
lieu("cuisine")
KX0, KX1, KY0, KY1, KH = 1.26, 4.56, .0, 3.60, 2.85
PORTE_C = (1.06, 1.94, 2.08)                                   # opening from the corridor: y0, y1, height
PORTE_J = (1.55, 2.35, 2.08)                                   # opening to the courtyard: x0, x1, height
FEN = (2.95, 3.95, 1.18, 2.18)                                 # window over the sink: x0, x1, z0, z1
CLA = (4.055, 4.455, 2.12, 2.72)                               # pierced blocks in the corner of the cooker, onto the courtyard: x0, x1, z0, z1 (the washroom, added later, blocks the other wall)
EPM = .28                                                      # thickness of the wall towards the courtyard
XT, YT, ZT = 2.50, 3.02, .86                                   # tiled worktop: left end, front edge, top
M_COU = Matrix(((0, 0, 1, KX0), (1, 0, 0, KY0), (0, 1, 0, 0), (0, 0, 0, 1)))        # wall of the corridor: s = y - KY0
M_DRO = Matrix(((0, 0, -1, KX1), (-1, 0, 0, KY1), (0, 1, 0, 0), (0, 0, 0, 1)))      # wall of the cooker: s = KY1 - y
M_RUE = Matrix(((-1, 0, 0, KX1), (0, 0, 1, KY0), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the street: s = KX1 - x
M_JAR = Matrix(((1, 0, 0, KX0), (0, 0, -1, KY1), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the courtyard: s = x - KX0
M_PLA = Matrix(((1, 0, 0, KX0), (0, -1, 0, KY1), (0, 0, -1, KH), (0, 0, 0, 1)))     # ceiling: s = x - KX0, t = KY1 - y
ZONES = [(1.35, "cuisine_bas", 0.0, 2.0), (99, "cuisine_haut", 1.35, 2.0)]
SURFACES = ("cuisine_sol", "cuisine_plafond", "cuisine_mur_couloir", "cuisine_mur_droit", "cuisine_mur_rue", "cuisine_mur_cour", "faience_cuisine", "claustra")


def cotes(r, e):
    """Fewest sides for a round of radius r whose flats stray less than e from the circle."""
    return max(6, math.ceil(PI / math.sqrt(2 * e / max(r, 1e-4))))


def tour(profile, mat, seg=48, *a, **k):
    """Turned part, with no more sides than its size calls for: this room holds hundreds of them."""
    return tour_(profile, mat, min(seg, cotes(max(p[0] for p in profile), .0002)), *a, **k)


def tube(path, r, mat, seg=8, *a, **k):
    return tube_(path, r, mat, min(seg, max(5, cotes(r if isinstance(r, (int, float)) else max(r), .0005))), *a, **k)


AUTOUR = {}                                                    # props that need another one in their picture


@decor
def piece(nom, q):
    """The real room round the prop, for the pictures."""
    J = carnet("cuisine")
    for k in SURFACES + ("fenetre_cuisine", "battant_cuisine_g", "battant_cuisine_d", "encadrement_cuisine", "porte_cuisine", "dormant_porte_cour", "porte_cour", "verrou_cour_haut", "verrou_cour_bas") + AUTOUR.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("cuisine", (k,))


# ------------------------------------------------------------------ walls, ceiling, floor
@objet((KX0 - .03, KY0 - .01, -.01), (KX0 + .03, KY1 + .01, KH + .01), (4.25, 1.1, 1.55), (KX0, 1.9, 1.40), (3.6, 3.0, 2.3), angle=66)
def cuisine_mur_couloir():
    o = paroi("mur", M_COU, KY1 - KY0, KH, ZONES, [breche(2.30, 2.42, .22, .17, 61), breche(3.22, .52, .15, .20, 62)], [(PORTE_C[0], 0, PORTE_C[1], PORTE_C[2])], .01, 21, du=.21, fissures=[fissure((1.96, 2.11), (2.12, 2.30), 51, .0028), fissure((1.04, 2.12), (.52, 2.62), 52, .0030), fissure((3.16, .70), (3.02, 1.52), 53), fissure((2.44, 2.32), (3.10, 1.80), 54, .0026)])
    return [Piece("cuisine_mur_couloir", o + plinthe(M_COU, 0, 1.00, "carreau_ciment", .085, .009, .20, graine=21) + plinthe(M_COU, 2.00, KY1 - KY0, "carreau_ciment", .085, .009, .20, graine=22, saute=(2,)), son="plâtre", note="face côté cuisine du mur droit du couloir ; percer ce mur de y = 1,06 à 1,94, sur 2,08 m de haut")]


@objet((KX1 - .03, KY0 - .01, -.01), (KX1 + .21, KY1 + .01, KH + .01), (1.6, 1.3, 1.55), (KX1, 1.9, 1.40), (2.2, .6, 2.3), angle=66)
def cuisine_mur_droit():
    o = paroi("mur", M_DRO, KY1 - KY0, KH, ZONES, [breche(2.75, 2.48, .28, .20, 71), breche(3.30, .55, .14, .22, 72)], (), .20, 22, du=.77, fissures=[fissure((1.12, 2.50), (1.95, 2.80), 61, .0026), fissure((.98, 2.46), (.42, 1.92), 62), fissure((2.60, 2.36), (2.05, 1.62), 63, .0032), fissure((3.26, .78), (3.02, 1.34), 64)])
    return [Piece("cuisine_mur_droit", o + plinthe(M_DRO, .58, KY1 - KY0, "carreau_ciment", .085, .009, .20, graine=23, saute=(6,)), son="plâtre", note="plein : la salle d'eau est derrière")]


@objet((KX0 - .01, KY0 - .21, -.01), (KX1 + .01, KY0 + .03, KH + .01), (2.6, 3.3, 1.55), (2.9, KY0, 1.40), (1.9, 2.9, 2.3), angle=66)
def cuisine_mur_rue():
    o = paroi("mur", M_RUE, KX1 - KX0, KH, ZONES, [breche(.42, 2.30, .20, .28, 81), breche(2.95, 1.62, .15, .12, 82), breche(1.95, .38, .20, .14, 83)], (), .20, 23, du=1.17, fissures=[fissure((.60, 2.14), (1.42, 1.52), 71, .0030), fissure((.32, 2.52), (.12, 2.80), 72), fissure((2.90, 1.76), (2.62, 2.70), 73, .0028), fissure((2.12, .44), (2.72, .98), 74)])
    return [Piece("cuisine_mur_rue", o + plinthe(M_RUE, 0, KX1 - KX0, "carreau_ciment", .085, .009, .20, graine=24, saute=(4,)), son="plâtre")]


@objet((KX0 - .01, KY1 - .03, -.01), (KX1 + .01, KY1 + EPM + .01, KH + .01), (2.8, .3, 1.55), (2.9, KY1, 1.35), (1.7, .8, 2.3), angle=66)
def cuisine_mur_cour():
    a, f, c = [x - KX0 for x in PORTE_J[:2]], [x - KX0 for x in FEN[:2]], [x - KX0 for x in CLA[:2]]
    o = paroi("mur", M_JAR, KX1 - KX0, KH, ZONES, [breche(1.38, 2.36, .17, .13, 91), breche(1.36, .40, .10, .16, 92)], [(a[0], 0, a[1], PORTE_J[2]), (f[0], FEN[2], f[1], FEN[3]), (c[0], CLA[2], c[1], CLA[3])], EPM, 24, du=.53, fissures=[fissure((1.12, 2.11), (1.26, 2.28), 81, .0026), fissure((1.50, 2.44), (1.95, 2.76), 82, .0024), fissure((1.67, 2.21), (1.52, 2.30), 83, .0022), fissure((2.72, 2.19), (2.79, 2.42), 84, .0026)])
    j = []                                                                     # reveal of the doorway (paroi only lines the openings that do not reach the floor)
    x0, x1, h = a[0], a[1], PORTE_J[2]; pr = ((0, 0), (.0015, .0042), (.006, .006), (.03, .006), (EPM, .006)); per = [(x0, 0), (x0, h * .5), (x0, h), ((x0 + x1) / 2, h), (x1, h), (x1, h * .5), (x1, 0)]; V = [(x + (-e if x == x0 else e if x == x1 else 0), y + (e if y == h else 0), -d) for d, e in pr for x, y in per]; m = len(per)
    q = make("tableau", V, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(pr) - 1) for k in range(m - 1)], "cuisine_haut", True); boxuv(q, 2.0)
    if sum(p.normal.dot(Vector(((x0 + x1) / 2, h / 2, 0)) - Vector((p.center.x, p.center.y, 0))) for p in q.data.polygons) < 0:
        q.data.flip_normals()
    j += poser([q], M=M_JAR)
    return [Piece("cuisine_mur_cour", o + j + plinthe(M_JAR, 0, a[0] - .006, "carreau_ciment", .085, .009, .20, graine=25) + plinthe(M_JAR, a[1] + .006, XT - KX0, "carreau_ciment", .085, .009, .20, graine=26), son="plâtre", note="ouvertures de la porte de la cour, de la fenêtre et du claustra comprises")]


@objet((KX0 - .01, KY0 - .01, KH - .02), (KX1 + .01, KY1 + .01, KH + .18), (1.7, .5, 1.0), (3.2, 2.1, KH), (2.4, .9, 1.1), angle=66)
def cuisine_plafond():
    o = paroi("plafond", M_PLA, KX1 - KX0, KY1 - KY0, [(9.0, "cuisine_plafond", 0.0, 2.0)], [breche(2.62, .92, .30, .24, 101), breche(.52, 2.72, .16, .20, 102)], (), .17, 25, onde=.005, fissures=[fissure((2.34, 1.02), (1.52, 1.86), 91, .0036), fissure((2.86, 1.12), (3.16, 1.96), 92, .0028), fissure((.66, 2.56), (1.34, 2.02), 93, .0026), fissure((2.60, .70), (2.42, .12), 94, .0026)])
    for a, b in (((2.38, .90), (2.86, .98)), ((2.58, .74), (2.64, 1.12))):         # bars of the slab, rusted, in the big hole over the cooker
        o += poser([tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.0128 - .003 * math.sin(t * 5)) for t in np.linspace(0, 1, 12)], .0042, "fer_rouille", 7)], M=M_PLA)
    return [Piece("cuisine_plafond", o, son="plâtre", note="trou au-dessus de la cuisinière, ferraille visible")]


@objet((KX0 - .01, KY0 - .01, -.13), (KX1 + .01, KY1 + .01, .01), (1.5, .4, 1.65), (3.0, 1.9, 0), (2.0, .6, 2.1), angle=60)
def cuisine_sol():
    """Cement tiles, one by one, worn along the way from door to door and in front of the sink. Two of them came off by the cooker."""
    r = random.Random(181); o = []; T = .20; nx, ny = 17, 18; parti = {(13, 8), (12, 8)}; casse = {(5, 9): 1, (11, 6): 2, (14, 8): 2, (8, 12): 1, (3, 15): 2}
    def passage(x, y):
        c = [(1.3, 1.5), (1.9, 2.0), (1.95, 3.6)]; d = min((Vector((x, y)) - (Vector(a) + (Vector(b) - Vector(a)) * min(1, max(0, (Vector((x, y)) - Vector(a)).dot(Vector(b) - Vector(a)) / (Vector(b) - Vector(a)).length_squared)))).length for a, b in zip(c, c[1:])); return max(math.exp(-(d / .45) ** 2), math.exp(-((x - 3.3) / .7) ** 2 - ((y - 2.75) / .30) ** 2))
    for j in range(ny):
        for i in range(nx):
            X, Y = KX0 + i * T, KY0 + j * T; w, h = min(1, (KX1 - X) / T), min(1, (KY1 - Y) / T)
            if w < .05 or h < .05 or (i, j) in parti:
                continue
            us = passage(X + w * T / 2, Y + h * T / 2) * .60 + r.random() * .40; cell = min(15, max(0, int(us * 15.9))); cell = cell - (cell > 12 and (i, j) not in casse) * 3; z = -.0007 + r.uniform(-.0005, .0004); inc = (r.uniform(-.0030, .0030), r.uniform(-.0030, .0030)); t = r.randrange(4); P = [(0, 0), (w, 0), (w, h), (0, h)]; c = casse.get((i, j)); g = lambda p, *a: o.append(carreau(p, *a, X, Y, T, "carreau_ciment", .0010))
            if c == 1:
                L = [(0, .30), (.20, .38), (.37, .34), (.55, .49), (.76, .45), (1, .58)]; g([(0, 0), (1, 0)] + L[::-1], 13, t, z - .0008, (.004, .005)); g(L + [(1, 1), (0, 1)], 13, t, z, (-.004, -.004))
            elif c == 2:
                L = [(.48, 0), (.52, .20), (.68, .30), (.74, .47), (1, .60)]; g([(0, 0)] + L + [(1, 1), (0, 1)], 14, t, z, inc); g([(.48, 0), (1, 0), (1, .60), (.74, .47), (.68, .30), (.52, .20)], 14, t, z - .0026, (.010, -.007))
            else:
                g(P, cell, t, z, inc)
    q = nappe("lit", lambda x, y: -.0060 - .0050 * np.vectorize(lambda a, b: max(0, noise.noise(Vector((a * 22, b * 22, 3)))))(x, y) - .006 * (np.abs(x - (KX0 + 13 * T)) < T) * (np.abs(y - (KY0 + 8.5 * T)) < T * .5), lignes(KX0, KX1, .10, (KX0 + 12 * T, KX0 + 14 * T)) if 0 else sorted(set(lignes(KX0, KX1, .30)) | set(np.linspace(KX0 + 12 * T, KX0 + 14 * T, 21))), sorted(set(lignes(KY0, KY1, .30)) | set(np.linspace(KY0 + 8 * T, KY0 + 9 * T, 11))), "platre_casse"); o.append(q)
    q = make("dessous", [(KX0, KY0, -.12), (KX0, KY1, -.12), (KX1, KY1, -.12), (KX1, KY0, -.12)], [(0, 1, 2, 3)], "platre_casse"); boxuv(q); o.append(q)
    return [Piece("cuisine_sol", o, son="carrelage", note="deux carreaux manquent devant la cuisinière : ils sont à côté (carreaux_partis)")]


def mural(M, cases, graine, T=.15, z=.0075, x0=0.0, y0=0.0):
    """Wall tiles set one by one in the frame of a wall. cases: [(column, row, material, 'white', 'broken' or 'gone')]."""
    r = random.Random(graine); o = []
    for i, j, m, etat, *coupe in cases:
        X, Y = x0 + i * T, y0 + j * T; t = 0 if m == "faience_frise" else r.randrange(4); inc = (r.uniform(-.0045, .0045), r.uniform(-.0045, .0045)); d = z + r.uniform(-.0005, .0005); g = lambda p, c, dz=0, k=inc: o.append(carreau(p, c, t, d + dz, k, X, Y, T, m, .0009, dessous=.0070))
        if etat == "gone":
            q = nappe("lit", lambda x, y: .0022 + .0016 * np.vectorize(lambda a, b: noise.noise(Vector((a * 45, b * 45, graine))))(x, y), np.linspace(X, X + T, 8), np.linspace(Y, Y + T, 8), "platre_casse"); o.append(q)
        elif etat == "broken":
            L = [(.40, 0), (.44, .22), (.60, .34), (.66, .55), (1, .70)]; g([(0, 0)] + L + [(1, 1), (0, 1)], r.randrange(12, 16)); o.append(nappe("lit", lambda x, y: .0020 + 0 * x, np.linspace(X + T * .35, X + T, 3), np.linspace(Y, Y + T * .75, 3), "platre_casse"))
        else:
            c = r.choice((0, 1, 2, 3, 4, 5, 6, 7, 5, 6, 8, 9, 10, 11)) if etat == "white" else r.randrange(10, 16); u0, u1, v0, v1 = coupe[0] if coupe else (0, 1, 0, 1); g([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], c)
    return poser(o, M=M)


@objet((XT - .02, 1.93, .70), (KX1 + .01, KY1 + .01, 1.50), (2.75, 1.55, 1.50), (3.95, 3.35, 1.08), (2.5, 2.6, 1.9), angle=60)
def faience_cuisine():
    """White tiles and one blue band behind the worktop and the cooker. Some have come away: the mortar shows."""
    T = .15; F_ = "faience"; o = []; n = round((KX1 - XT) / T); r = random.Random(5); x0 = KX1 - n * T - KX0; C = []
    f0, f1 = FEN[0] - KX0 - .012, FEN[1] - KX0 + .012
    for i in range(n):
        for j in range(4):
            a, b = x0 + i * T, x0 + (i + 1) * T
            if j >= 2 and b > f0 + .004 and a < f1 - .004:                       # the window
                if a < f0 - .012:
                    C.append((i, j, "faience_frise" if j == 3 else F_, "white", (0, (f0 - a) / T, 0, 1)))
                continue
            C.append((i, j, "faience_frise" if j == 3 else F_, "gone" if (i, j) in ((12, 2),) else "broken" if (i, j) in ((1, 1), (12, 3)) else "old" if r.random() < .25 else "white"))
    o += mural(M_JAR, C, 31, x0=x0, y0=ZT); m = 11; C = []
    for i in range(m):
        for j in range(-1, 4):
            if j < 0 and i < 4:                                                   # hidden by the worktop
                continue
            C.append((i, j, "faience_frise" if j == 3 else F_, "gone" if (i, j) in ((6, 1), (7, 1), (7, 0), (10, 2)) else "broken" if (i, j) in ((6, 2), (8, 0), (3, 2)) else "old" if r.random() < (.55 if 3 < i < 9 else .25) else "white"))
    o += mural(M_DRO, C, 32, x0=0, y0=ZT)
    for M, a, b, y in ((M_JAR, x0, f0 - .0, ZT + 4 * T), (M_JAR, f1, KX1 - KX0, ZT + 4 * T), (M_DRO, 0, m * T, ZT + 4 * T)):      # grey joint, seen between the tiles
        o += poser([box((b - a, .60 if M is not M_DRO else .75, .0016), ((a + b) / 2, y - (.30 if M is not M_DRO else .375), .0010), "platre_casse", bev=0)], M=M)
    o += poser([box((f1 - f0, .30, .0016), ((f0 + f1) / 2, ZT + .15, .0010), "platre_casse", bev=0)], M=M_JAR)
    return [Piece("faience_cuisine", o, son="carrelage", note="carreaux de 15 cm posés un par un ; quatre sont tombés près de la cuisinière")]


@objet((CLA[0] - .01, KY1 + .08, CLA[2] - .01), (CLA[1] + .01, KY1 + .22, CLA[3] + .01), (3.75, 2.15, 1.95), (4.255, KY1, 2.42), (3.2, 2.3, 2.4), angle=30)
def claustra():
    """Six pierced cement blocks: air for the cooker, and a pattern of light on the floor when the moon is up."""
    o = []; T = .1985; k = Tr(0, 0, 0)
    def petale(a, s=1.0):
        c, q = math.cos(a), math.sin(a); return [(c * u - q * w, q * u + c * w) for u, w in [(.014 + .098 * t, s * .0300 * math.sin(math.pi * t ** 1.25) ** .8) for t in np.linspace(0, 1, 9)] + [(.014 + .098 * t, -s * .0300 * math.sin(math.pi * t ** 1.25) ** .8) for t in np.linspace(1, 0, 9)[1:-1]]]
    for i in range(2):
        for j in range(3):
            h = T / 2 - .0012; C = [[(-h, -h), (h, -h), (h, h), (-h, h)]] + [petale(math.pi / 4 + a * math.pi / 2) for a in range(4)]
            b = plaque(C, .052, .0030, "ciment_use"); q = R.uniform(-.006, .006); b.data.transform(Tr(CLA[0] + .100 + i * .200, KY1 + .150 + q, CLA[2] + .100 + j * .200) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Rz(R.uniform(-.006, .006))); o.append(b)
    return [Piece("claustra", o, son="ciment", note="donne sur la cour : on en voit la lueur et on entend la nuit par ces trous")]


# ------------------------------------------------------------------ doors and window
def bequille(mat="laiton", sens=1):
    """Lever handle on its long plate, lying in XY, face +Z; the lever points towards +X * sens. Keyhole under it."""
    P = [(x, y) for x, y in rrect(.042, .215, .0205, 7)]; t = [(.0030 * math.cos(a), -.062 + .0030 * math.sin(a)) for a in np.linspace(-.9, PI + .9, 14)] + [(-.0022, -.0765), (.0022, -.0765)]
    o = [plaque([P, t], .0026, .0009, mat), box((.010, .026, .0006), (0, -.068, -.0009), "noir", bev=0)]; poser(o, (0, 0, .0013))
    for y in (-.096, .096):
        o += vis((0, y, .0026), (0, 0, 1), .0030, mat, R.uniform(0, 3))
    o.append(tour(arrondi([(.0125, .002), (.0125, .006), (.0088, .010), (.0082, .030), (0, .030)], [0, .001, .002, .001, 0], 2), mat, 18, (0, .040, 0)))
    c = spline([(0, .040, .024), (0, .040, .040), (sens * .010, .040, .049), (sens * .034, .0405, .0505), (sens * .070, .0395, .0505), (sens * .098, .0365, .0500), (sens * .112, .0325, .0485)], 5); rr = [.0072 + .0014 * math.sin(PI * min(1, i / (len(c) - 1))) - .0016 * max(0, (i / (len(c) - 1) - .8) * 5) for i in range(len(c))]; o.append(tube(c, rr, mat, 12, flat=1.25))
    return o


def vitre(w, h, mat, ep=.004):
    return box((w, h, ep), (0, 0, 0), mat, bev=.0006, seg=1)


@objet((.92, 1.00, -.03), (1.29, 2.00, 2.15), (2.35, 2.45, 1.45), (1.20, 1.50, 1.05), haut=True, expo=.4)
def encadrement_cuisine():
    """Lining through the thick wall, architraves on both sides, worn stone threshold. Its edges hide the cut made in the corridor wall."""
    m = "bois_creme"; o = []; y0, y1, h = PORTE_C; ep = .026; xa, xb = .944, 1.268; cy = (y0 + y1) / 2
    for y, s in ((y0 + ep / 2, 1), (y1 - ep / 2, -1)):
        o += [box((xb - xa, ep, h), ((xa + xb) / 2, y, h / 2), m, bev=.0025, wob=.0005), box((.040, .012, h - ep), (1.198, y + s * (ep / 2 + .006), (h - ep) / 2), m, bev=.003)]
    o += [box((xb - xa, y1 - y0 - 2 * ep, ep), ((xa + xb) / 2, cy, h - ep / 2), m, bev=.0025, wob=.0005), box((.040, y1 - y0 - 2 * ep - .024, .012), (1.198, cy, h - ep - .006), m, bev=.003)]
    pr = arrondi([(0, -.006), (0, .0110), (.0050, .0150), (.0130, .0150), (.0170, .0115), (.0400, .0145), (.0460, .0200), (.0560, .0215), (.0600, .0170), (.0600, -.006)], .0022, 3); w, hh = y1 - y0 - .012, h - .006
    for x, d in ((.9495, -1), (1.2625, 1)):
        q = cadre(w, hh, pr, m, "chambranle")
        for k in q[1:]:
            for v in k.data.vertices:
                v.co.y = max(v.co.y, -hh / 2)
        bpy.data.objects.remove(q[0]); o += poser(q[1:], M=Matrix(((0, 0, d, x), (d, 0, 0, cy), (0, 1, 0, hh / 2), (0, 0, 0, 1))))
        for s in (-1, 1):
            o.append(box((.030, .070, .140), (x + d * .012, cy + s * (w / 2 + .031), .070), m, bev=.004, seg=3))
    for z in (.26, 1.05, 1.82):                                                 # fixed halves of the hinges
        fx, _ = charniere_fiche(.080, .0060, "laiton"); o += poser(fx, (1.2660, y1 - ep + .0010, z)); o.append(box((.030, .0022, .078), (1.2470, y1 - ep - .0004, z), "laiton", bev=.0006))
    o += [box((.026, .0025, .170), (1.236, y0 + ep + .0008, 1.02), "laiton", bev=.0008), box((.013, .0010, .030), (1.236, y0 + ep + .0024, 1.052), "noir", bev=0), box((.013, .0010, .022), (1.236, y0 + ep + .0024, .985), "noir", bev=0)] + vis((1.236, y0 + ep + .002, 1.090), (0, 1, 0), .0028) + vis((1.236, y0 + ep + .002, .950), (0, 1, 0), .0028)
    us = lambda x, y, z: .0075 * np.exp(-((y - cy) / .20) ** 2) * bosse(x - 1.105, .13, .06)
    o.append(solide(lambda x, y, z: rbox(x, y, z + us(x, y, z), (1.106, cy, -.0130), (.152, .4395, .0200), .006) + .0010 * bruit(x, y, z, 24), (.944, 1.055, -.036), (1.268, 1.945, .010), .0042, "pierre", 3000, "seuil"))
    return [Piece("encadrement_cuisine", o, son="bois", note="cache les bords du trou à percer dans le mur du couloir : y de 1,06 à 1,94, 2,08 m de haut")]


@objet((1.15, 1.06, -.01), (1.34, 1.95, 2.10), (2.75, .72, 1.45), (1.24, 1.48, 1.06), (2.9, 1.9, 2.0), haut=True, expo=.6)
def porte_cuisine():
    """Panelled door, hammered glass above: a light or a figure on the other side shows as a blur. One pane is cracked."""
    m = "bois_creme"; o = []; y0, y1, h = PORTE_C; w = y1 - y0 - .052 - .006; H_ = h - .026 - .013; F_ = Matrix(((0, 0, 1, 1.2210), (1, 0, 0, (y0 + y1) / 2), (0, 1, 0, .009 + H_ / 2), (0, 0, 0, 1)))      # X: +y, Y: up, Z: into the kitchen; the back is at z = 0
    ep = .038; mo = .098
    for s in (-1, 1):
        o.append(box((mo, H_, ep), (s * (w - mo) / 2, 0, ep / 2), m, bev=.0024, wob=.0006))
    zs = [-H_ / 2, -H_ / 2 + .19, -.17, -.05, H_ / 2 - .105, H_ / 2]; tr = ((zs[0], zs[1]), (zs[2], zs[3]), (zs[4], zs[5]))
    for a, b in tr:
        o.append(box((w - 2 * mo + .0006, b - a, ep - .0004), (0, (a + b) / 2, ep / 2), m, bev=.0018, wob=.0004))
    iw = w - 2 * mo; g0, g1 = zs[3], zs[4]; p0, p1 = zs[1], zs[2]; mm = .070; o.append(box((mm, p1 - p0, ep - .0006), (0, (p0 + p1) / 2, ep / 2), m, bev=.0018))
    pr = [(a, z) for a, z in arrondi([(.0006, ep - .0004), (-.0030, ep + .0004), (-.0100, ep - .0060), (-.0125, ep - .0060), (-.0125, ep - .0160)], [0, .001, .003, .001, 0], 3)][::-1]
    for s in (-1, 1):                                                           # lower panels, moulded on both faces
        c, l, hp = s * (iw + mm) / 4, (iw - mm) / 2, p1 - p0
        for f in (Matrix.Identity(4), Tr(0, 0, ep) @ Ry(PI)):
            q = cadre(l, hp, pr, m); poser(q, M=Tr(c, (p0 + p1) / 2, 0) @ f if f == Matrix.Identity(4) else Tr(c, (p0 + p1) / 2, 0) @ f); o += q; k = panneau(l - .022, hp - .022, .009, m, .030); poser([k], M=Tr(c, (p0 + p1) / 2, 0) @ f @ Tr(0, 0, ep - .0165)); o.append(k)
    gh = g1 - g0; o += [box((.026, gh, ep - .008), (0, (g0 + g1) / 2, ep / 2), m, bev=.004), box((iw, .026, ep - .0082), (0, g0 + gh * .5, ep / 2), m, bev=.004)]; gx, gy = (iw - .026) / 2, (gh - .026) / 2
    for i, s in enumerate((-1, 1)):
        for j, t in enumerate((-1, 1)):
            cx, cy = s * (gx + .026) / 2, (g0 + g1) / 2 + t * (gy + .026) / 2
            for f in (Matrix.Identity(4), Tr(0, 0, ep) @ Ry(PI)):
                b = cadre(gx - .012, gy - .012, arrondi([(0, ep / 2 + .003), (0, ep / 2 + .009), (.006, ep / 2 + .0145), (.007, ep / 2 + .003)], .002, 2), m); poser(b, M=Tr(cx, cy, 0) @ f); o += b
            if (i, j) != (1, 0):
                o += poser([vitre(gx, gy, "verre_martele")], (cx, cy, ep / 2))
            else:                                                              # cracked from the corner, one piece gone
                a, b = gx / 2, gy / 2; I = (.02, -.03); B = [(-a, -b), (.03, -b), (a, -b), (a, .06), (a, b), (-.05, b), (-a, b), (-a, .02)]
                for k in range(8):
                    if k == 1:
                        continue
                    T_ = [Vector(I), Vector(B[k]), Vector(B[(k + 1) % 8])]; g_ = sum(T_, Vector((0, 0))) / 3; o += poser([plaque([[tuple(g_ + (v - g_) * .994) for v in T_]], .004, .0005, "verre_martele")], M=Tr(cx, cy, ep / 2) @ Rx(R.uniform(-.004, .004)))
    for f, s in ((Tr(-w / 2 + .050, .046, ep), 1), (Tr(-w / 2 + .050, .046, 0) @ Ry(PI), -1)):
        o += poser(bequille("laiton", s), M=f)
    o += [box((.0030, .180, .024), (-w / 2 - .0004, .030, ep / 2), "laiton", bev=.0008), box((.010, .026, .012), (-w / 2 - .0020, .058, ep / 2), "laiton", bev=.003)]
    poser(o, M=F_); q = []; hx, hy = 1.2660, y1 - .0260 + .0010
    for z in (.26, 1.05, 1.82):
        _, mv = charniere_fiche(.080, .0060, "laiton"); q += poser(mv, (hx, hy, z)); q.append(box((.026, .0020, .0245), (1.2500, hy - .0045, z), "laiton", bev=.0006))
    return [Piece("porte_cuisine", o + q, "ouvrant", (hx, hy, 1.04), (0, 0, 1), 100, masse=19, son="bois", note="vitre martelée : une silhouette se devine derrière ; un éclat manque en bas", montre=.35, contact=("encadrement_cuisine",))]


@objet((PORTE_J[0] - .05, KY1 - .01, -.05), (PORTE_J[1] + .05, KY1 + EPM + .06, 2.13), (2.55, 2.05, 1.40), (1.95, 3.80, 1.05), haut=True, expo=.5)
def porte_cour():
    """Sheet-steel door to the courtyard: folded panels, barred glass, a big bolt on the kitchen side."""
    x0, x1, h = PORTE_J; m = "tole_verte"; o = []; yf = KY1 + .235; cx = (x0 + x1) / 2; w = x1 - x0; F_ = Matrix(((1, 0, 0, cx), (0, 0, -1, yf), (0, 1, 0, 0), (0, 0, 0, 1)))      # X: +x, Y: up, Z: into the kitchen
    for s in (-1, 1):                                                           # angle-iron frame
        o += [box((.034, h, .005), (s * (w / 2 - .017), h / 2, .0025), m, bev=.0012), box((.005, h, .040), (s * (w / 2 - .0025), h / 2, .020), m, bev=.0012)]
    o += [box((w, .034, .005), (0, h - .017, .0025), m, bev=.0012), box((w, .005, .040), (0, h - .0025, .020), m, bev=.0012)]
    us = lambda x, y, z: .006 * np.exp(-((x - cx) / .20) ** 2)
    fx = poser(o, M=F_); fx.append(solide(lambda x, y, z: rbox(x, y, z + us(x, y, z), (cx, KY1 + EPM / 2 + .010, -.018), (w / 2 - .001, EPM / 2 + .008, .022), .005) + .0010 * bruit(x, y, z, 26), (x0, KY1, -.042), (x1, KY1 + EPM + .022, .008), .0045, "ciment_use", 2200, "seuil"))
    P = [Piece("dormant_porte_cour", fx, son="métal", note="cornière et seuil")]
    lw, lh = w - .018, h - .016; o = []; z0 = .008; ep = .034; B = lambda a, b, c, d, mat=m, z=ep / 2, e=ep, bv=.0022: o.append(box((c - a, d - b, e), ((a + c) / 2, (b + d) / 2, z), mat, bev=bv, seg=2))
    a, b = -lw / 2, lw / 2; v0, v1 = 1.16, lh - .10
    B(a, z0, a + .060, lh); B(b - .060, z0, b, lh); B(a + .060, z0, b - .060, z0 + .10); B(a + .060, lh - .060 - .02, b - .060, lh); B(a + .060, 1.02, b - .060, v0 - .02)
    for y0, y1 in ((z0 + .10, .55), (.55, 1.02)):                              # folded sheet panels: a pressed diamond point
        l, k = (lw - .12) / 2, (y1 - y0) / 2; c = (y0 + y1) / 2; V = [(-l, c - k, .012), (l, c - k, .012), (l, c + k, .012), (-l, c + k, .012), (-l + .030, c - k + .030, .012), (l - .030, c - k + .030, .012), (l - .030, c + k - .030, .012), (-l + .030, c + k - .030, .012), (0, c, .034)]
        for sg, zz in ((1, 0), (-1, ep)):
            q = make("panneau", [(x, y, zz + sg * z) for x, y, z in V], [f if sg > 0 else f[::-1] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8))], m); boxuv(q); o.append(q)
    gx, gy = lw - .12, lh - .080 - (v0 - .02); gc = (lh - .080 + v0 - .02) / 2; o += poser([vitre(gx, gy, "verre_martele")], (0, gc, .010))
    for i in range(1, 5):
        x = -gx / 2 + gx * i / 5; o.append(tube([(x, gc - gy / 2 - .004, .024), (x, gc + gy / 2 + .004, .024)], .0062, m, 8))
    for y in (gc - gy * .18, gc + gy * .18):
        o.append(box((gx + .006, .016, .005), (0, y, .024), m, bev=.0012))
    o += poser(bequille("fer_rouille", -1), M=Tr(b - .032, 1.045, ep)); o += poser(bequille("fer_rouille", 1), M=Tr(b - .032, 1.045, 0) @ Ry(PI))
    for y in (.62, 1.72):                                                      # keepers of the bolts
        for dx in (-.075, -.020):
            o.append(solide(lambda x, yy, z, y=y, dx=dx: scut(rbox(x, yy, z, (b + dx, y, ep + .009), (.0085, .020, .0115), .003), cyl(x, yy, z, (b + dx, y, ep + .0105), .0075, .03, .001, 0), .001), (b + dx - .012, y - .024, ep - .004), (b + dx + .012, y + .024, ep + .024), .0020, "fer_rouille", 260, "guide"))
    poser(o, M=F_ @ Tr(0, 0, .0060)); hx, hy = x0 + .010, yf - .0060 - ep / 2
    for z in (.30, 1.05, 1.80):
        o.append(tour(arrondi([(0, -.050), (.0085, -.048), (.0085, .048), (0, .050)], .002, 2), "fer_rouille", 12, (hx - .001, yf + .0085, z)))
    P.append(Piece("porte_cour", o, "ouvrant", (hx - .001, yf + .0085, 1.04), (0, 0, 1), 105, masse=34, son="métal", note="s'ouvre vers la cour ; se bloque avec les deux verrous", montre=0, contact=("dormant_porte_cour",)))
    for y, n in ((.62, "bas"), (1.72, "haut")):                                 # sliding bolts, drawn
        c = F_ @ Vector((b - .062, y, ep + .0165)); q = [tour(arrondi([(0, 0), (.0062, .002), (.0062, .128), (.0040, .132), (0, .132)], .0012, 1), "fer_rouille", 12, (-.066, 0, 0), (0, PI / 2, 0)), tube(spline([(-.030, 0, .004), (-.030, 0, .016), (-.030, -.014, .022), (-.030, -.040, .022)], 4), [.0048] * 9 + [.0056] * 4, "fer_rouille", 9), tour(arrondi([(0, 0), (.0080, .004), (.0080, .010), (0, .014)], .004, 2), "fer_rouille", 12, (-.030, -.038, .022), (PI / 2, 0, 0))]
        P.append(Piece("verrou_cour_" + n, poser(q, M=Matrix.Translation(c) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))), "ouvrant", tuple(c), (1, 0, 0), .034, False, .3, "métal", "coulisse de 34 mm vers la droite pour verrouiller ; solidaire de la porte", contact=("porte_cour", "dormant_porte_cour")))
    return P


@objet((FEN[0] - .03, KY1 - .05, FEN[2] - .05), (FEN[1] + .03, KY1 + EPM + .02, FEN[3] + .02), (2.95, 1.95, 1.72), (3.45, 3.70, 1.66), expo=.7)
def fenetre_cuisine():
    """Two casements over the sink, panes grey with grease, forged grille outside, terrazzo sill."""
    m = "bois_creme"; x0, x1, z0, z1 = FEN; cx = (x0 + x1) / 2; zb = z0 + .016; W, H_ = x1 - x0, z1 - zb; o = [box((W - .002, .190, .022), (cx, KY1 + .072, z0 + .0060), "granito_coule", bev=.004), box((W + .01, .040, .026), (cx, KY1 - .012, z0 - .0040), "granito_coule", bev=.006)]
    F_ = Matrix(((1, 0, 0, cx), (0, 0, -1, KY1 + .170), (0, 1, 0, (zb + z1) / 2), (0, 0, 0, 1))); pr = arrondi([(0, .026), (0, -.022), (.044, -.022), (.044, .026), (.030, .031), (.012, .031), (0, .026)], [0, .002, .001, .003, .003, .003, 0], 2)[::-1]; o += poser(cadre(W - .092, H_ - .092, pr, m, "dormant"), M=F_)
    o += poser(grille_forgee(W - .02, H_ - .01, 7, 4), M=F_ @ Tr(0, 0, -.090) @ Ry(PI)); P = [Piece("fenetre_cuisine", o, son="bois", note="dormant, appui et grille")]; lw, lh = (W - .092) / 2 - .003, H_ - .092 - .006; prf = arrondi([(-.044, -.014), (-.044, .006), (-.038, .012), (-.030, .013), (-.024, .018), (-.002, .018), (0, .014), (0, -.014), (-.044, -.014)], [0, .001, .002, .002, .003, .002, .002, .001, 0], 2)
    for s, n in ((-1, "g"), (1, "d")):
        G = F_ @ Tr(s * (lw / 2 + .0015), 0, .010); k = cadre(lw, lh, prf, m, "battant") + [box((lw - .086, .020, .018), (0, lh * .12, .001), m, bev=.0035, wob=.0005)]; ga, gb = (lh * .12 - .010 + lh / 2 - .044), (lh / 2 - .044 - lh * .12 - .010)
        k += poser([vitre(lw - .080, ga + .006, "verre_vitre", .003)], (0, -lh / 2 + .044 + ga / 2, -.004)) + (poser([vitre(lw - .080, gb + .006, "verre_vitre", .003)], (0, lh / 2 - .044 - gb / 2, -.004)) if n == "g" else [])
        if n == "d":                                                           # the upper pane is gone: a piece of cardboard nailed over it
            a, b = lw / 2 - .036, gb / 2 + .008; q = nappe("carton", lambda x, y: .0205 + .003 * np.sin(x * 14 + 1) * np.cos(y * 9) + .010 * np.clip((x - a * .5) / a * 2, 0, 1) * np.clip((y - b * .3) / b * 1.4, 0, 1), np.linspace(-a, a, 14), np.linspace(-b, b, 14), "carton"); mo_ = q.modifiers.new("s", "SOLIDIFY"); mo_.thickness = .003; mo_.offset = -1; apply(q); poser([lisser(q, 60)], (0, lh / 2 - .044 - gb / 2, 0)); k.append(q)
            for x, y in ((-a + .012, -b + .012), (a - .014, -b + .014), (-a + .014, b - .012), (0, b - .010), (0, -b + .010)):
                k.append(tour(arrondi([(.0042, 0), (.0040, .0010), (0, .0022)], .0008, 1), "fer_rouille", 9, (x, lh / 2 - .044 - gb / 2 + y, .0205)))
        for z in (-.36, .36):
            k += poser([tour(arrondi([(0, -.032), (.0058, -.030), (.0058, .030), (0, .032)], .002, 2), "fer_rouille", 12, (0, 0, 0), (PI / 2, 0, 0))], (s * (lw / 2 + .0010), z, .0205))
        if n == "g":
            k += [box((.034, lh, .010), (lw / 2 + .0010, 0, .0225), m, bev=.003), tube([(lw / 2 - .001, -lh / 2 + .02, .0330), (lw / 2 - .001, lh / 2 - .02, .0330)], .0052, "fer_rouille", 8), box((.030, .058, .010), (lw / 2 - .001, -.06, .0330), "fer_rouille", bev=.002), tube(spline([(lw / 2, -.06, .037), (lw / 2 + .004, -.062, .053), (lw / 2 + .018, -.085, .060), (lw / 2 + .026, -.125, .059)], 5), [.0058] * 6 + [.0052] * 5 + [.0060] * 4 + [.0072], "fer_rouille", 10)]
            for z in (-.40, -.22, .18, .40):
                k.append(box((.028, .012, .010), (lw / 2 - .001, z, .0320), "fer_rouille", bev=.002))
        ax = F_ @ Vector((s * (lw + .0025), 0, .0305)); P.append(Piece("battant_cuisine_" + n, poser(k, M=G), "ouvrant", tuple(ax), (0, 0, 1), -92 if s < 0 else 92, masse=4, son="bois", note="s'ouvre vers la cuisine" + (" ; un carton remplace la vitre du haut" if n == "d" else " ; la buée peut s'y déposer (vitre à part : matériau verre_vitre)"), contact=("fenetre_cuisine", "battant_cuisine_g", "battant_cuisine_d")))
    return P


# ------------------------------------------------------------------ worktop, sink, tap
def coude(P, r, n=5):
    """Pipe path through P with bends of radius r."""
    P = [Vector(p) for p in P]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (a - b), (c - b); q = min(r, u.length * .49, w.length * .49); s, e = b + u.normalized() * q, b + w.normalized() * q; out += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, n + 1)]
    return out + [P[-1]]


def rideau(x0, x1, z0, z1, y, plis, amp, graine, mat, large=None, nu=None, nv=14, ep=.0012, axe="x", bas=.004):
    """Gathered curtain on a wire. The folds are tight at the top, wander and open towards the hem. large: true width of the cloth."""
    r = random.Random(graine); ph = [r.uniform(0, 6.28) for _ in range(6)]; L = large or (x1 - x0) * 1.7; nu = nu or plis * 8; T = SIZE[mat]; H_ = z1 - z0; V, UV, G = [], [], []; k = [r.uniform(.55, 1.2) for _ in range(plis + 2)]
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu; t = u + (.012 * math.sin(2 * u * 6.28 + ph[5]) + .022 * v * math.sin(3 * u * 6.28 + ph[0])) * (1 - abs(2 * u - 1) ** 6); g = t * plis; a = amp * (.38 + .62 * min(1, v * 1.6)) * k[int(min(plis, max(0, g + .5)))]; yy = a * math.sin(g * 2 * PI + ph[1] + v * .5 * math.sin(u * 9 + ph[2])) + .010 * v * math.sin(u * 5 + ph[3]); xx = x0 + (x1 - x0) * t + .35 * a * math.sin(g * 4 * PI + 2 * ph[1]) * v; zz = z1 - v * H_ + bas * math.sin(u * 7 + ph[4]) * v
            V.append((xx, y + yy, zz) if axe == "x" else (y + yy, xx, zz)); UV.append((u * L / T, (1 - v) * H_ / T))
    m = nu + 1; G = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(nv) for i in range(nu)]; o = make("rideau", V, G, mat, True, UV); mo = o.modifiers.new("s", "SOLIDIFY"); mo.thickness, mo.offset = ep, 0; apply(o); return lisser(o, 80)


EV = (3.06, 3.84, 3.02, 3.545)                                 # the terrazzo sink: x0, x1, y0, y1


@objet((XT - .02, YT - .03, 0), (KX1 + .01, KY1 + .01, 1.17), (2.35, 1.55, 1.50), (3.45, 3.35, .62), (2.2, 2.3, 2.1), expo=.5)
def paillasse():
    """Tiled concrete worktop on low plastered walls, terrazzo sink cast in one piece, brass tap on an iron pipe."""
    T = .15; o = []; e = .070; zb = ZT - e; x0, x1, y0, y1 = EV; r = random.Random(41)
    for a, b, c, d in ((XT, x0, YT, KY1 - .010), (x1, KX1 - .010, YT, KY1 - .010), (x0, x1, y1, KY1 - .010)):
        o.append(box((b - a, d - c, e - .008), ((a + b) / 2, (c + d) / 2, zb + (e - .008) / 2), "ciment_use", bev=.003))
    M = Matrix(((1, 0, 0, 0), (0, -1, 0, KY1 - .010), (0, 0, 1, 0), (0, 0, 0, 1))); M = Tr(KX1 - .010, KY1 - .010, ZT - .0080) @ Rz(PI); C = []                                    # top: rows from the wall, columns from the corner
    for i in range(14):
        for j in range(4):
            a, b = KX1 - .010 - (i + 1) * T, KX1 - .010 - i * T; u1 = min(1, (b - XT) / T); v1 = min(1, (KY1 - .010 - j * T - YT) / T); c, d = KY1 - .010 - (j + 1) * T, KY1 - .010 - j * T
            if u1 < .04 or v1 < .05:
                continue
            u0 = 0; v0 = 0
            if d > y0 + .002 and c < y1 - .002 and b > x0 + .002 and a < x1 - .002:              # round the sink
                if a < x0 - .004 and b > x0:
                    u0 = (b - x0) / T
                elif b > x1 + .004 and a < x1:
                    u1 = (b - x1) / T
                elif d > y1 + .004:
                    v1 = (d - y1) / T
                else:
                    continue
            C.append((i, j, "faience", "broken" if (i, j) in ((13, 2),) and u1 == 1 else "old" if r.random() < .45 else "white", (u0, u1, v0, v1)))
    o += mural(M, C, 42, z=.0078); F_ = Matrix(((1, 0, 0, XT), (0, 0, -1, YT + .0005), (0, 1, 0, zb), (0, 0, 0, 1))); C = []         # nosing
    for i in range(14):
        a, b = XT + i * T, XT + (i + 1) * T; u0, u1 = 0, min(1, (KX1 - .010 - a) / T)
        if a < x0 < b:
            u1 = (x0 - a) / T
        elif a < x1 < b:
            u0 = (x1 - a) / T
        elif a >= x0 and b <= x1:
            continue
        if u1 - u0 > .03 and i != 1:
            C.append((i, 0, "faience", "old" if r.random() < .5 else "white", (u0, u1, 0, (e - .001) / T)))
    o += mural(F_, C, 43); o += mural(Matrix(((0, 0, -1, XT + .0005), (-1, 0, 0, KY1 - .010), (0, 1, 0, zb), (0, 0, 0, 1))), [(i, 0, "faience", "white", (0, min(1, .57 / T - i), 0, (e - .001) / T)) for i in range(4)], 44)
    for x, w in ((XT + .045, .080), (3.030, .055), (3.870, .055)):               # low walls
        q = box((w, KY1 - .012 - YT - .045, zb), (x, (YT + .045 + KY1 - .012) / 2, zb / 2), "cuisine_bas", bev=.006, wob=.003); boxuv(q, 2.0, (.31 * x, 0)); o.append(q)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; zt = ZT + .016
    def evier(x, y, z):                                                         # basin on the left, ribbed drainer on the right
        d = rbox(x, y, z, (cx, cy, zt - .085), ((x1 - x0) / 2 - .001, (y1 - y0) / 2 - .001, .085), .012); bx = cx - .110; b = rbox(x, y, z, (bx, cy + .010, zt - .020 + .060), (.235, .190, .195 - .010), .050); d = scut(d, b, .012); pe = np.clip((x - (cx + .16)) / .20, 0, 1)
        dr = rbox(x, y, z, (cx + .245, cy + .010, zt + .026 - 0 * pe), (.112, .190, .034), .010) + .0030 * np.cos((y - cy) / .0230 * 2 * PI) * 1.0; d = scut(d, dr, .006); d = scut(d, rbox(x, y, z, (cx + .125, cy + .010, zt + .012), (.05, .13, .017), .010), .010); d = scut(d, cyl(x, y, z, (bx, cy + .06, zt - .15), .021, .06, .002), .004); return d + .0006 * bruit(x, y, z, 22)
    ev = solide(evier, (x0, y0, zt - .172), (x1, y1, zt + .002), .0060, "granito_coule", 6500, "evier"); o.append(ev); bx = cx - .110; zf = zt - .145
    o += poser([plaque([rond(0, 0, .024, 28)] + [rond(.011 * math.cos(a), .011 * math.sin(a), .0040, 10) for a in np.arange(5) * 2 * PI / 5], .0030, .0008, "laiton")], (bx, cy + .06, zf + .0005)); o.append(tour(arrondi([(.0240, -.030), (.0240, 0), (.0200, .002), (.0200, -.030)], .001, 1), "laiton", 24, (bx, cy + .06, zf - .003)))
    S_ = coude([(bx, cy + .06, zf - .020), (bx, cy + .06, .56), (bx + .10, cy + .06, .56), (bx + .10, cy + .06, .640), (bx + .10, KY1 + .01, .640)], .045, 6); o.append(tube(S_, .0200, "plastique_gris_use", 14))
    for a, ax in (((bx, cy + .06, .660), 2), ((bx + .10, cy + .16, .640), 1)):
        o.append(tour(arrondi([(.0205, -.016), (.0265, -.014), (.0265, .014), (.0205, .016)], .003, 2), "plastique_gris_use", 18, a, (0, 0, 0) if ax == 2 else (PI / 2, 0, 0)))
    # water: iron pipe up the wall behind the drainer, wall tap under the window sill
    tx, tz = 3.36, 1.085; o.append(tube(coude([(3.92, KY1 - .034, .02), (3.92, KY1 - .034, tz), (tx, KY1 - .034, tz)], .030, 6), .0105, "zinc_galva", 12)); o.append(tour(arrondi([(.0105, -.018), (.0155, -.016), (.0155, .016), (.0105, .018)], .002, 2), "zinc_galva", 16, (3.60, KY1 - .034, tz), (0, PI / 2, 0)))
    for x, z, ax in ((3.92, .98, 0), (3.74, tz, 1), (3.47, tz, 1)):
        q = [box((.030, .0016, .012), (0, .0120, 0), "fer_rouille", bev=.0005), tube([(-.0125, .012, 0), (-.0125, 0, 0), (-.0088, -.0088, 0), (0, -.0125, 0), (.0088, -.0088, 0), (.0125, 0, 0), (.0125, .012, 0)], .0016, "fer_rouille", 6), box((.008, .022, .010), (0, .022, 0), "fer_rouille", bev=.001)]; o += poser(q, M=Tr(x, KY1 - .034, z) @ (Ry(PI / 2) if ax else Matrix.Identity(4)))
    G = Tr(tx, KY1 - .034, tz); q = [tour(arrondi([(.0150, 0), (.0205, .003), (.0205, .012), (.0130, .018), (.0130, .046), (.0170, .049), (.0170, .058), (.0130, .061), (.0118, .096), (.0135, .100), (.0135, .112), (0, .112)], .0025, 2), "laiton", 20, (0, 0, 0), (PI / 2, 0, 0)), tour(arrondi([(.0130, 0), (.0145, .010), (.0150, .030), (.0175, .032), (.0175, .042), (.0110, .046), (.0075, .050), (.0075, .062), (0, .062)], .002, 2), "laiton", 18, (0, -.054, .004)), tube(spline([(0, -.106, .001), (0, -.128, -.002), (0, -.142, -.016), (0, -.146, -.040), (0, -.146, -.058)], 5), [.0112] * 16 + [.0112, .0114, .0118, .0118, .0118], "laiton", 16), tour(arrondi([(.0118, 0), (.0135, 0), (.0135, .010), (.0118, .010)], .001, 1), "laiton", 18, (0, -.146, -.060)), box((.017, .001, .017), (0, -.146, -.0555), "noir", (PI / 2, 0, 0), 0)]
    o += poser(q, M=G); P = [Piece("paillasse", o, son="ciment", note="évier en granito, plomberie et support du robinet")]; c = (tx, KY1 - .034 - .054, tz + .066)
    q = [tour(arrondi([(.0085, -.004), (.0110, -.002), (.0110, .010), (.0060, .014), (0, .014)], .002, 2), "laiton", 16)]
    for a in range(4):
        q.append(tube([(.006 * math.cos(a * PI / 2 + .3), .006 * math.sin(a * PI / 2 + .3), .005), (.024 * math.cos(a * PI / 2 + .3), .024 * math.sin(a * PI / 2 + .3), .0065)], [.0042, .0036], "laiton", 9)); q.append(tour(arrondi([(0, -.0070), (.0062, -.004), (.0062, .004), (0, .0070)], .003, 2), "laiton", 12, (.026 * math.cos(a * PI / 2 + .3), .026 * math.sin(a * PI / 2 + .3), .0066)))
    P.append(Piece("robinet_evier", poser(q, c), "ouvrant", c, (0, 0, 1), 270, masse=.1, son="métal", note="croisillon du robinet ; rien ne coule tant que la pompe de la cour n'est pas réamorcée", contact=("paillasse",)))
    return P


@objet((XT + .05, YT - .03, .02), (3.98, YT + .10, .80), (2.55, 1.75, .95), (3.20, 3.05, .42), (2.3, 2.2, 1.7), angle=42, expo=.5, fond=("paillasse", "robinet_evier"))
def rideaux_paillasse():
    """Gingham curtains on a wire hide what is under the worktop. Big enough to crouch behind."""
    y = YT + .036; z = .745; o = [tube([(XT + .085, y, z), ((XT + 3.0) / 2, y, z - .004), (3.002, y, z)], .0016, "fer_rouille", 6), tube([(3.058, y, z), (3.45, y, z - .006), (3.842, y, z)], .0016, "fer_rouille", 6)]
    for x in (XT + .088, 2.999, 3.061, 3.839):
        o.append(tube([(x + .004 * math.cos(a), y - .004 + .004 * math.sin(a), z) for a in np.linspace(0, 5.2, 9)], .0010, "fer_rouille", 5))
    P = [Piece("tringles_paillasse", o, son="métal", note="fils de fer tendus sous la paillasse")]
    for n, a, b, k, g, L in (("g", XT + .10, 2.76, 5, 3, .62), ("c", 3.075, 3.435, 6, 5, .60), ("d", 3.425, 3.83, 7, 8, .66)):
        q = rideau(a, b, .060, z + .010, y, k, .021, g, "vichy_rouge", L, nv=9); hem = []
        P.append(Piece("rideau_paillasse_" + n, [q], "ouvrant", ((a if n != "d" else b), y, z), (1, 0, 0), (-.10 if n == "g" else -.18 if n == "c" else .18), False, .15, "tissu", "glisse sur le fil ; à simuler comme un tissu fixé en haut", contact=("tringles_paillasse", "rideau_paillasse_c", "rideau_paillasse_d", "paillasse")))
    return P


# ------------------------------------------------------------------ gas cooker
CUI = Tr(3.962, 2.715, 0) @ Rz(-PI / 2)                        # viewer's right -> -y, depth -> +x


def bouton_gaz(r=.019, mat="bakelite"):
    """Cooker knob, axis +Z: skirt, ribbed grip with its white line."""
    o = [tour(arrondi([(r, 0), (r, .004), (r * .80, .009), (r * .66, .012), (r * .62, .024), (0, .026)], .0015, 2), mat, 28), box((r * .46, r * 1.72, .013), (0, 0, .0185), mat, bev=.0035, seg=2), box((.0018, r * .62, .0008), (0, r * .50, .0252), "email_jauni", bev=0)]; return o


@objet((3.90, 2.40, 0), (4.58, 3.01, 1.45), (2.60, 1.75, 1.35), (4.18, 2.72, .62), (2.55, 3.0, 1.9), expo=.5)
def cuisiniere():
    """Enamelled gas cooker of the seventies: four burners, oven with a small window, pan drawer. Grease has run down its side."""
    m = "email_blanc"; o = []; W, D, H_ = .560, .565, .850; ep = .012; ch = "chrome"
    for s in (-1, 1):
        o.append(box((ep, D - .02, H_ - .062), (s * (W - ep) / 2, D / 2 + .012, .030 + (H_ - .062) / 2 + .004), m, bev=.005, seg=3))
        for y in (.055, D - .045):
            o.append(tour(arrondi([(0, 0), (.0150, 0), (.0150, .010), (.0110, .014), (.0090, .036), (0, .036)], .002, 2), "bakelite", 16, (s * (W / 2 - .030), y, 0)))
    o += [box((W - 2 * ep, .008, H_ - .09), (0, D - .006, .036 + (H_ - .09) / 2), "tole_gaz", bev=.002), box((W - 2 * ep + .002, D - .03, .006), (0, D / 2 + .010, .040), "fer_rouille", bev=.001)]
    xs, ys = (-.135, .135), (.165, .415); zt = H_ - .012                       # pressed hob
    def table_(x, y, z):
        w = np.minimum.reduce([np.sqrt((x - a) ** 2 + (y - b) ** 2) for a in xs for b in ys]); h = zt - .010 * (1 - step(np.maximum(np.abs(x) - (W / 2 - .040), np.abs(y - .290) - (D / 2 - .035)), -.012, .010)) - .0035 * (1 - step(w, .066, .082)); return np.maximum(np.abs(z - h) - .0022, rect2(x, y - (D / 2 + .004), (W / 2, D / 2 + .000), .016))
    o.append(solide(table_, (-W / 2, 0, zt - .024), (W / 2, D + .006, zt + .006), .0042, m, 4000, "table")); o.append(moulure(W, D + .004, .016, [(0, -.040), (0, -.006), (.0020, -.0022), (.0040, -.0022)], m, (False, False))); o[-1].data.transform(Tr(0, D / 2 + .004, zt))
    for i, (x, y) in enumerate((a, b) for a in xs for b in ys):                # burners
        k = (1.18, .86, .86, 1.0)[i]; z = zt - .014; o.append(tour(arrondi([(.050 * k, 0), (.050 * k, .003), (.036 * k, .005), (.034 * k, .016), (.036 * k, .018), (.036 * k, .021), (.020 * k, .021)], .001, 1), "alu_cuisine", 30, (x, y, z)))
        q = tour(arrondi([(.030 * k, .021), (.041 * k, .023), (.041 * k, .027), (.036 * k, .0325), (.012 * k, .0350), (0, .0345)], .002, 2), "fonte_grasse", 36, (x, y, z)); o.append(q)
        for t in range(18):
            a = t * 2 * PI / 18; o.append(box((.0060, .0022, .0035), (x + .0362 * k * math.cos(a), y + .0362 * k * math.sin(a), z + .0190), "noir", (0, 0, a), 0))
    zc0, zc1 = .748, H_ - .046; o.append(box((W - .004, .024, zc1 - zc0 + .030), (0, .010, (zc0 + zc1) / 2 + .008), m, bev=.006, seg=3)); o.append(box((W - .05, .0016, .0030), (0, -.0024, zc0 + .010), ch, bev=0))
    for i in range(5):                                                         # printed marks round each knob
        x = -.200 + .100 * i
        for a in (-1.2, -.6, 0):
            o.append(box((.0014, .0006, .0050), (x + .027 * math.sin(a * 1.2 + .7), -.0021, .806 + .027 * math.cos(a * 1.2 + .7)), "bakelite", (0, a * 1.2 + .7, 0), 0))
    dz0, dz1 = .252, .738; g = "email_bleu"; iw, id_ = W - .076, D - .10; zi0, zi1 = dz0 + .045, dz1 - .040   # oven, open at the front
    o += [box((iw, .004, zi1 - zi0), (0, .055 + id_, (zi0 + zi1) / 2), g, bev=0), box((.004, id_, zi1 - zi0), (-iw / 2, .055 + id_ / 2, (zi0 + zi1) / 2), g, bev=0), box((.004, id_, zi1 - zi0), (iw / 2, .055 + id_ / 2, (zi0 + zi1) / 2), g, bev=0), box((iw, id_, .004), (0, .055 + id_ / 2, zi0), g, bev=0), box((iw, id_, .004), (0, .055 + id_ / 2, zi1), g, bev=0)]
    for z in (zi0 + .10, zi0 + .20, zi0 + .30):
        for s in (-1, 1):
            o.append(tube([(s * (iw / 2 - .006), .065, z), (s * (iw / 2 - .006), .05 + id_, z)], .0032, ch, 7))
    for a, b, c, d in ((-W / 2 + .010, -iw / 2 + .002, dz0, dz1), (iw / 2 - .002, W / 2 - .010, dz0, dz1), (-iw / 2, iw / 2, dz0, zi0), (-iw / 2, iw / 2, zi1, dz1 + .012), (-W / 2 + .010, W / 2 - .010, .218, dz0)):      # face of the carcass
        o.append(box((b - a, .010, d - c), ((a + b) / 2, .0530, (c + d) / 2), m, bev=.0015, seg=1))
    o += [box((.0030, .046, .120), (s * (iw / 2 + .012), .034, .32), ch, bev=.0008) for s in (-1, 1)]
    c = [(0, -.012), (0, .012), (.012, .018)]; L = moulure(W - .010, .46, .020, [(.0, -.006), (0, .004), (.004, .008), (.030, .008), (.034, .004), (.060, .004)], m); o += poser([L], M=Tr(0, D - .002, H_ + .236) @ Rx(-math.radians(4)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))      # lid, standing up against the tiles
    for s in (-1, 1):
        o.append(box((.040, .020, .034), (s * .20, D - .004, H_ + .006), ch, bev=.004))
    o += [tube(coude([(.20, D + .004, .70), (.20, D + .022, .70), (.20, D + .022, .62)], .012, 4), .0068, "laiton", 10)]
    P = [Piece("cuisiniere", poser(o, M=CUI), masse=46, son="tôle émaillée", note="four et tiroir vides : on peut y cacher un objet")]
    # oven door
    q = [moulure(W - .014, dz1 - dz0 - .006, .014, [(.004, -.034), (0, -.031), (0, -.004), (.003, -.0012), (.007, 0)], m, (False, False))]; w, h = W - .028, dz1 - dz0 - .020; fw, fh = .300, .170; fz = .045
    def cadre_plein(z, mat, sg):
        V = [(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)]; r_ = [(x, y + fz, z) for x, y in rrect(fw, fh, .018, 5)]; W2, _, T2, *_ = delaunay_2d_cdt([Vector(p[:2]) for p in V + r_], [(i, (i + 1) % 4) for i in range(4)] + [(4 + i, 4 + (i + 1) % len(r_)) for i in range(len(r_))], [], 0, 1e-6)
        F2 = [f for f in T2 if not (abs(sum(W2[i][0] for i in f) / 3) < fw / 2 and abs(sum(W2[i][1] for i in f) / 3 - fz) < fh / 2 and dedans((sum(W2[i][0] for i in f) / 3, sum(W2[i][1] for i in f) / 3), [p[:2] for p in r_]))]; k = make("face", [(*p, z) for p in W2], [tuple(f) if (W2[f[1]] - W2[f[0]]).cross(W2[f[2]] - W2[f[0]]) * sg > 0 else tuple(f)[::-1] for f in F2], mat); boxuv(k); return k
    q += [cadre_plein(0, m, 1), cadre_plein(-.034, g, -1)]; tr = loft([[(x, y + fz, z) for x, y in rrect(fw, fh, .018, 5)] for z in (0, -.034)], g); 
    if sum(p.normal.dot(Vector((0, fz, -.017)) - p.center) for p in tr.data.polygons) < 0:
        tr.data.flip_normals()
    q.append(tr); q += poser([vitre(fw - .002, fh - .002, "verre_lampe", .004)], (0, fz, -.008)); q += poser(cadre(fw - .010, fh - .010, arrondi([(0, 0), (0, .0035), (.010, .0035), (.012, 0)], .001, 1), ch), (0, fz, 0))
    q += [tube(coude([(-.18, .200, 0), (-.18, .200, .038), (.18, .200, .038), (.18, .200, 0)], .012, 5), .0070, ch, 12)] + [tour(arrondi([(.0120, 0), (.0120, .003), (.0080, .006)], .001, 1), ch, 18, (s * .18, .200, 0)) for s in (-1, 1)]
    poser(q, M=CUI @ Tr(0, .0130, (dz0 + dz1) / 2) @ AXE_Y); a = CUI @ Vector((0, .030, dz0 + .010)); P.append(Piece("cuisiniere_four", q, "ouvrant", tuple(a), (0, -1, 0), 84, masse=5, son="tôle émaillée", note="porte du four, bascule vers l'avant", montre=0, contact=("cuisiniere",)))
    # pan drawer
    q = [moulure(W - .014, .172, .012, [(.004, -.022), (0, -.018), (0, -.004), (.003, -.0012), (.007, 0)], m)]; poser(q, M=Tr(0, .0130, .132) @ AXE_Y); q += [box((W - .060, .006, .110), (0, .450, .110), "fer_rouille", bev=.001), box((W - .060, .43, .004), (0, .236, .057), "fer_rouille", bev=.001)] + [box((.004, .43, .110), (s * (W / 2 - .030), .236, .110), "fer_rouille", bev=.001) for s in (-1, 1)] + [tube(coude([(-.10, .013, .150), (-.10, -.020, .150), (.10, -.020, .150), (.10, .013, .150)], .010, 5), .0060, ch, 10)]
    P.append(Piece("cuisiniere_tiroir", poser(q, M=CUI), "ouvrant", tuple(CUI @ Vector((0, 0, .132))), (-1, 0, 0), .36, False, 2.5, "tôle", "tiroir à casseroles", contact=("cuisiniere",)))
    for i in range(5):
        c = CUI @ Vector((-.200 + .100 * i, -.0022, .806)); P.append(Piece("cuisiniere_bouton_%d" % (i + 1), poser(bouton_gaz(), M=Matrix.Translation(c) @ Rz(-PI / 2) @ AXE_Y @ Rz((0, 0, -.9, 0, 0)[i])), "ouvrant", tuple(c), (-1, 0, 0), -90, masse=.04, son="plastique", note=("grand feu", "petit feu", "petit feu (resté ouvert)", "feu moyen", "four")[i], contact=("cuisiniere",)))
    for i, x in enumerate(xs):                                                 # cast grids, one for two burners
        z = zt + .0190; f = "fonte_grasse"; w, d = .118, .245; q = [tube(coude([(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w, -d + .001, 0)], .018, 4), .0052, f, 8), tube([(-w, 0, 0), (w, 0, 0)], .0046, f, 8)]
        for yb in (-.125, .125):
            for a in range(4):
                t = a * PI / 2; c_, s_ = math.cos(t), math.sin(t); L_ = w if a % 2 == 0 else .120; q.append(tube([(c_ * L_, yb + s_ * L_, 0), (c_ * L_ * .7, yb + s_ * L_ * .7, .0035), (c_ * .030, yb + s_ * .030, .0035)], [.0046, .0050, .0040], f, 8))
        for sx in (-1, 1):
            for sy in (-1, 1):
                q.append(tube([(sx * (w - .006), sy * (d - .006), 0), (sx * w, sy * d, -.0165)], .0050, f, 8))
        P.append(Piece("cuisiniere_grille_%s" % "gd"[i], poser(q, M=CUI @ Tr(x, .290, z)), "libre", masse=1.1, son="fonte"))
    return P


# ------------------------------------------------------------------ refrigerator
FRI = Tr(3.930, .365, 0) @ Rz(-PI / 2)


@objet((3.84, .03, 0), (4.57, .67, 1.36), (2.45, 1.35, 1.40), (4.15, .36, .70), (2.9, 1.9, 2.1), haut=True, expo=.5)
def refrigerateur():
    """Round-shouldered refrigerator of the sixties, enamel gone cream, chrome latch. Off for three days: what it holds is in contenu_frigo."""
    m = "email_frigo"; W, D, H_ = .560, .500, 1.300; c = "plastique_creme"; z0 = .075; iw, id_, zi0, zi1 = .232, .205, .270, 1.225; dy = .060                   # the carcass starts behind the door
    f = lambda x, y, z: np.maximum(scut(rbox(x, y, z, (0, dy + D / 2 + .02, (z0 + H_) / 2), (W / 2, D / 2 + .02, (H_ - z0) / 2), .050), rbox(x, y, z, (0, dy + .170, (zi0 + zi1) / 2), (iw, .270, (zi1 - zi0) / 2), .030), .004), dy - y)
    o = [solide(f, (-W / 2, dy, z0), (W / 2, dy + D, H_), .0080, m, 4600, "caisse")]; me = o[0].data; me.materials.append(material(c))
    for p in me.polygons:                                                      # moulded liner inside
        q = p.center
        if abs(q.x) < iw + .004 and zi0 - .004 < q.z < zi1 + .004 and q.y < dy + .444 and q.y > dy + .003:
            p.material_index = 1
    for s in (-1, 1):
        for y in (dy + .06, dy + D - .08):
            o.append(tour(arrondi([(0, 0), (.0190, 0), (.0190, .012), (.0100, .018), (.0100, z0 + .01), (0, z0 + .01)], .002, 2), "bakelite", 16, (s * (W / 2 - .055), y, 0)))
    o.append(box((W - .07, .012, .060), (0, dy + .030, .105 - .030 + .010), "bakelite", bev=.003))
    for i in range(9):
        o.append(box((W - .13, .005, .0030), (0, dy + .0225, .062 + i * .0058), "bakelite", bev=0))
    fz = 1.055; al = "alu_brosse"; o += [box((2 * iw - .012, .300, .0022), (0, dy + .215, fz), al, bev=.0005), box((.0022, .300, .150), (-iw + .020, dy + .215, fz + .075), al, bev=.0005), box((.0022, .300, .150), (iw - .020, dy + .215, fz + .075), al, bev=.0005), box((2 * iw - .04, .0022, .150), (0, dy + .364, fz + .075), al, bev=.0005)]
    o.append(solide(lambda x, y, z: np.maximum(ellips(x, y, z, (.02, dy + .22, fz + .150), (.215, .15, .050)), z - fz - .150) + .010 * bruit(x, y, z, 24), (-.20, dy + .07, fz + .08), (.21, dy + .36, fz + .152), .0080, "gros_sel", 900, "givre"))
    for z in (.47, .66, .86):                                                  # rests of the racks
        for s in (-1, 1):
            o.append(box((.010, .330, .008), (s * (iw - .004), dy + .220, z - .006), c, bev=.002))
    o += [box((.050, .024, .040), (-iw + .024, dy + .150, 1.012), c, bev=.004), tour(arrondi([(0, 0), (.0120, 0), (.0120, .008), (0, .008)], .002, 2), "bakelite", 18, (-iw + .050, dy + .150, 1.012), (0, PI / 2, 0))]      # thermostat
    hx = W / 2 - .006; hy = dy - .012
    for z in (.24, 1.19):
        o.append(box((.052, .030, .014), (W / 2 - .028, dy + .006, z - .016 if z < 1 else z + .016), "chrome", bev=.004))
    P = [Piece("refrigerateur", poser(o, M=FRI), masse=52, son="tôle émaillée", note="intérieur complet, trois clayettes ; débranché (pas de courant)")]
    q = []; zd0, zd1 = z0 + .035, H_ - .004; zc, hh = (zd0 + zd1) / 2, (zd1 - zd0) / 2                                         # door, gently bowed
    g = lambda x, y, z: scut(np.maximum(rbox(x, y - .016 * ((x / .28) ** 2 + .5 * ((z - zc) / hh) ** 2), z, (0, .022, zc), (W / 2, .034, hh), .024), y - (dy - .004)), rbox(x, y, z, (0, dy + .010, zc + .01), (iw - .012, .040, hh - .085), .026), .004)
    q.append(solide(g, (-W / 2, -.014, zd0), (W / 2, dy, zd1), .0068, m, 4200, "porte")); me = q[0].data; me.materials.append(material(c))
    for p in me.polygons:
        if p.center.y > dy - .040 and p.normal.y > -.2 and abs(p.center.x) < iw + .010 and abs(p.center.z - zc - .01) < hh - .062:
            p.material_index = 1
    j = [(x, dy - .0050, z + zc) for x, z in rrect(W - .034, 2 * hh - .034, .018, 5)]; q.append(tube(j + j[:1], .0062, "caoutchouc", 8, cap=False))
    for z, h in ((.395, .070), (.760, .050), (.985, .035)):                    # door shelves
        q.append(box((2 * iw - .040, .0900, .0040), (0, dy + .012, z), c, bev=.001)); q += [tube(coude([(-iw + .022, dy - .02, z + h), (-iw + .022, dy + .055, z + h), (iw - .022, dy + .055, z + h), (iw - .022, dy - .02, z + h)], .010, 4), .0032, "chrome", 8)] + [box((.0040, .080, h + .004), (s * (iw - .022), dy + .014, z + h / 2), c, bev=.001) for s in (-1, 1)]
    hxp = -W / 2 + .052                                                        # latch: chrome lever in its cup, on the left
    q.append(solide(lambda x, y, z: scut(rbox(x, y, z, (hxp, -.0150, .830), (.0250, .0110, .095), .010), rbox(x, y, z, (hxp + .006, -.030, .830), (.0150, .0160, .070), .008), .003), (hxp - .026, -.028, .73), (hxp + .026, -.002, .93), .0026, "chrome", 1100, "poignee"))
    q += [tube(spline([(hxp + .002, -.018, .765), (hxp, -.034, .785), (hxp, -.038, .830), (hxp, -.036, .885), (hxp + .001, -.026, .905)], 6), [.0052 + .0020 * math.sin(PI * i / 24) for i in range(25)], "chrome", 12, flat=1.6)]
    q += [lettrage("جرجرة", .0400, .0012, "chrome", Tr(.115, -.0085, 1.136) @ AXE_Y, .60, .150), lettrage("DJURDJURA", .0110, .0012, "chrome", Tr(.115, -.0085, 1.082) @ AXE_Y, .18, .144)]; q.append(box((.150, .0022, .0026), (.115, -.0085, 1.098), "chrome", bev=.0006))
    for z in (.24, 1.19):
        q.append(tour(arrondi([(0, -.014), (.0075, -.013), (.0075, .013), (0, .014)], .002, 2), "chrome", 14, (hx, hy, z)))
    a = FRI @ Vector((hx, hy, .7)); P.append(Piece("refrigerateur_porte", poser(q, M=FRI), "ouvrant", tuple(a), (0, 0, 1), 92, masse=11, son="tôle émaillée", note="joint collé : bruit de ventouse à l'ouverture", montre=.75, contact=("refrigerateur",)))
    q = [box((2 * iw - .046, .0035, .140), (0, dy + .062, fz + .074), al, bev=.001), box((.10, .010, .012), (0, dy + .056, fz + .120), "bakelite", bev=.003)]; a = FRI @ Vector((0, dy + .062, fz + .146)); P.append(Piece("refrigerateur_volet", poser(q, M=FRI), "ouvrant", tuple(a), (0, -1, 0), -85, masse=.3, son="aluminium", note="volet du compartiment à glace, se relève quand la porte est ouverte", contact=("refrigerateur", "refrigerateur_porte")))
    for k, z in enumerate((.47, .66, .86)):
        w, d = 2 * iw - .010, .330; q = [tube(coude([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, d, 0), (-w / 2, d, 0), (-w / 2, .001, 0)], .012, 4), .0030, "chrome", 7), tube([(-w / 2, d * .5, -.0030), (w / 2, d * .5, -.0030)], .0022, "chrome", 6)]
        q += [tube([(-w / 2 + w * (i + 1) / 16, 0, .0010), (-w / 2 + w * (i + 1) / 16, d, .0010)], .0016, "chrome", 5) for i in range(15)]; P.append(Piece("refrigerateur_clayette_%d" % (k + 1), poser(q, M=FRI @ Tr(0, dy + .055, z + .0012)), "libre", masse=.5, son="fil d'acier", contact=("refrigerateur",)))
    return P


# ------------------------------------------------------------------ formica sideboard
BUFF = Tr(2.350, .436, 0) @ Rz(PI)


def poignee_alu(l):
    """Extruded aluminium grip, lying in XY along X, axis +Z out."""
    return [loft([[(x, y, z) for y, z in arrondi([(-.007, 0), (-.007, .010), (.000, .017), (.009, .019), (.009, .016), (.002, .013), (.002, 0), (-.007, 0)], .002, 2)[:-1]] for x in (-l / 2, l / 2)], "alu_brosse", (True, True))]


@objet((1.68, .00, 0), (3.02, .47, 1.88), (2.05, 2.75, 1.50), (2.35, .25, .92), (3.4, 2.4, 2.1), haut=True, expo=.5)
def buffet_formica():
    """Two-storey formica sideboard: drawers, doors on a real inside, sliding glass above, an open shelf between the two."""
    j, k, b = "formica_jaune", "formica_creme", "bois_blanc"; W, D, HB, DH = 1.300, .420, .880, .280; o = []; e = .018; al = "alu_brosse"
    pn = lambda w, d, h, loc, m: o.append(box((w, d, h), loc, m, bev=.0012, seg=1))
    for s in (-1, 1):                                                          # lower carcass
        pn(e, D - .022, HB - .10, (s * (W - e) / 2, D / 2 + .011, .10 + (HB - .10) / 2 - .012), k)
        for y in (.055, D - .045):
            o.append(tour(arrondi([(.0095, 0), (.0165, .012), (.0210, .105)], [0, 0, 0], 1), "noyer_verni", 16, (s * (W / 2 - .060), y, 0))); o.append(tour(arrondi([(0, 0), (.0110, 0), (.0110, .010), (0, .010)], .002, 1), al, 14, (s * (W / 2 - .060), y, 0)))
    pn(W - 2 * e, D - .030, e, (0, D / 2 + .012, .112), b); pn(W - 2 * e, D - .030, .010, (0, D / 2 + .014, .672), b); pn(e, D - .034, .560, (0, D / 2 + .014, .392), b); pn(e, D - .034, .160, (0, D / 2 + .014, .760), b); pn(W - 2 * e, D - .09, .014, (0, D / 2 + .040, .385), b); pn(W - .02, .0045, HB - .13, (0, D - .004, .485), b)
    o.append(moulure(W + .012, D + .010, .004, [(.0015, -.024), (0, -.022), (0, -.002), (.0015, 0)], k, n=2)); o[-1].data.transform(Tr(0, D / 2, HB)); o += [box((W + .013, .0024, .018), (0, -.0058, HB - .012), al, bev=.0006)]
    z1, z2, zt = HB, 1.225, 1.850                                              # upper part
    for s in (-1, 1):
        pn(e, DH, zt - z1 - .002, (s * (W - e) / 2, D - DH / 2, (z1 + zt) / 2), k); o.append(box((.0024, .0022, zt - z1 - .004), (s * (W - e) / 2, D - DH - .0006, (z1 + zt) / 2), al, bev=0))
    pn(W - 2 * e, DH - .004, e, (0, D - DH / 2, z2), b); pn(W + .008, DH + .008, .020, (0, D - DH / 2, zt), k); pn(W - .02, .0045, zt - z1 - .02, (0, D - .004, (z1 + zt) / 2), "formica_creme"); pn(W - 2 * e, DH - .060, .010, (0, D - DH / 2 + .026, 1.530), b)
    for z in (z2 + .0115, zt - .0125):                                         # rails of the glass doors
        for y in (.006, .017, .028):
            o.append(box((W - 2 * e, .0020, .008), (0, D - DH + y, z), al, bev=0))
    P = [Piece("buffet_cuisine", poser(o, M=BUFF), masse=44, son="bois creux", note="deux placards, deux tiroirs, vitrine : vaisselle à part (vaisselle_buffet)")]; hw = (W - .014) / 2 - .002
    for s, n in ((-1, "g"), (1, "d")):
        x = s * (hw / 2 + .002); q = [moulure(hw, .558, .003, [(.001, -.018), (0, -.017), (0, -.001), (.001, 0)], j if n == "g" else j, n=2)] + poser(poignee_alu(.110), M=Tr(-s * (hw / 2 - .030), .205, 0) @ Rz(PI / 2 * s)); poser(q, M=Tr(x, .0030, .390) @ AXE_Y); hx = s * (W / 2 - .008); q2 = []
        for z in (.18, .60):
            q2.append(box((.034, .012, .040), (s * (hw - .020), .0265, z), al, bev=.002))
        P.append(Piece("buffet_cuisine_porte_" + n, poser(q + q2, M=BUFF), "ouvrant", tuple(BUFF @ Vector((s * (W / 2 - .0075), .0215, .39))), (0, 0, 1), 95 * s, masse=2.8, son="bois", contact=("buffet_cuisine",), montre=0 if n == "g" else .6))
        w, h, d = hw, .166, D - .060; q = [moulure(w, h, .003, [(.001, -.018), (0, -.017), (0, -.001), (.001, 0)], k, n=2)] + poser(poignee_alu(.110), (0, .010, 0)); poser(q, M=Tr(x, .0030, .7640) @ AXE_Y); iw, zb = w - .050, .694
        q += [planche(.010, d, .110, (x + t * iw / 2, .021 + d / 2, zb + .055), b) for t in (-1, 1)] + [planche(iw, .010, .110, (x, .021 + d, zb + .055), b), planche(iw, d, .005, (x, .021 + d / 2, zb + .006), b), planche(iw, .010, .110, (x, .0265, zb + .055), b)]
        if n == "g":                                                           # cutlery partitions
            q += [planche(.006, d - .02, .050, (x + t, .021 + d / 2, zb + .033), b) for t in (-.14, .02)]
        P.append(Piece("buffet_cuisine_tiroir_" + n, poser(q, M=BUFF), "ouvrant", tuple(BUFF @ Vector((x, 0, .764))), (0, 1, 0), .28, False, 1.6, "bois", "tiroir à couverts" if n == "g" else "tiroir à tout : la manivelle du puits y est rangée (objet à part)", contact=("buffet_cuisine",), montre=.0 if n == "d" else .75))
        gw = (W - 2 * e) / 2 + .020; zv0, zv1 = z2 + .0110, zt - .0120; y = D - DH + (.0115 if n == "g" else .0225); xv = s * ((W - 2 * e) / 2 - gw / 2 - .001); q = [vitre(gw, zv1 - zv0, "verre_vitre", .0040)]; poser(q, M=Tr(xv, y, (zv0 + zv1) / 2) @ AXE_Y); q.append(tour(arrondi([(.0110, -.0016), (.0110, .0002), (.0080, .0002), (.0070, -.0010), (0, -.0010)], .0004, 1), al, 20, (s * (gw - .040), y - .0022, 1.53), (PI / 2, 0, 0)))
        P.append(Piece("buffet_cuisine_vitre_" + n, poser(q, M=BUFF), "ouvrant", tuple(BUFF @ Vector((xv, y, 1.53))), (s, 0, 0), .56, False, 1.4, "verre", "vitre coulissante", contact=("buffet_cuisine",), montre=.45 if n == "g" else 0))
    return P


# ------------------------------------------------------------------ table, chairs, stool
TAB = (2.955, 1.60)                                            # centre of the table; long side along y
TW, TL, TH = .680, 1.080, .755


@objet((TAB[0] - TW / 2 - .02, TAB[1] - TL / 2 - .02, 0), (TAB[0] + TW / 2 + .02, TAB[1] + TL / 2 + .02, .76), (1.75, .55, 1.25), (3.02, 1.62, .45), (2.2, 2.6, 1.9), expo=.5)
def table_cuisine():
    """Formica table on splayed steel legs, one drawer for the bread knife; the oilcloth is apart."""
    o = []; j, al = "formica_jaune", "alu_brosse"; t = [moulure(TW, TL, .020, [(.0015, -.024), (0, -.022), (0, -.002), (.0015, 0)], j, n=4)]; o += poser(t, (0, 0, TH)); o.append(moulure(TW + .002, TL + .002, .021, [(0, -.020), (-.0008, -.016), (-.0008, -.008), (0, -.004)], al, (False, False), n=4)); o[-1].data.transform(Tr(0, 0, TH))
    for s in (-1, 1):
        o.append(box((.018, TL - .16, .075), (s * (TW / 2 - .055), 0, TH - .062), "formica_creme", bev=.002))
    o.append(box((TW - .13, .018, .075), (0, TL / 2 - .075, TH - .062), "formica_creme", bev=.002)); o += [box((TW - .13, .018, .010), (0, -TL / 2 + .075, TH - .030), "formica_creme", bev=.001), box((TW - .13, .018, .008), (0, -TL / 2 + .075, TH - .0965), "formica_creme", bev=.001)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = (sx * (TW / 2 - .075), sy * (TL / 2 - .095), TH - .026), (sx * (TW / 2 - .030), sy * (TL / 2 - .045), .012); o.append(tube([a, tuple(a[i] + (b[i] - a[i]) * .5 for i in range(3)), b], [.0150, .0135, .0105], "chrome", 16)); o.append(tour(arrondi([(0, 0), (.0135, 0), (.0135, .016), (.0110, .022)], .002, 2), "caoutchouc", 16, (b[0] + sx * .0004, b[1] + sy * .0004, 0)))
            o.append(box((.060, .060, .003), (a[0], a[1], TH - .026), "fer_rouille", bev=.001))
    P = [Piece("table_cuisine", poser(o, (*TAB, 0)), masse=17, son="bois creux")]
    y0 = -TL / 2 + .062; w = TW - .150; q = [box((w, .016, .058), (0, y0 + .006, TH - .0640), "formica_creme", bev=.002)] + poser(poignee_alu(.090), M=Tr(0, y0 - .002, TH - .062) @ AXE_Y); q += [planche(.009, .30, .046, (s * (w / 2 - .012), y0 + .164, TH - .066), "bois_blanc") for s in (-1, 1)] + [planche(w - .02, .009, .046, (0, y0 + .314, TH - .066), "bois_blanc"), planche(w - .03, .30, .004, (0, y0 + .164, TH - .0875), "bois_blanc")]
    P.append(Piece("table_cuisine_tiroir", poser(q, (*TAB, 0)), "ouvrant", (TAB[0], TAB[1] + y0, TH - .064), (0, -1, 0), .22, False, .9, "bois", "petit tiroir de la table", contact=("table_cuisine",), montre=.5)); return P


@objet((TAB[0] - .47, TAB[1] - .67, .60), (TAB[0] + .47, TAB[1] + .67, .77), (1.95, .55, 1.45), (3.02, 1.62, .72), (2.2, 2.6, 1.9), expo=.4, fond=("table_cuisine",))
def nappe_ciree():
    """Oilcloth: stiff folds at the corners, edge curling, the marks of a whole life on it."""
    a, b, ov = TW / 2 + .004, TL / 2 + .004, .080; N1, N2 = 46, 62; X, Y = np.linspace(-a - ov, a + ov, N1), np.linspace(-b - .010, b + ov, N2); V, UV = [], []; r = .014
    for y in Y:
        for x in X:
            dx, dy = max(0, abs(x) - a + r), max(0, abs(y) - b + r); d = math.hypot(dx, dy); sx, sy = math.copysign(1, x), math.copysign(1, y); q = min(1, d / (r * PI / 2)); ang = q * PI / 2; h = r * math.sin(ang) if d else 0; dz = r * (1 - math.cos(ang)) + max(0, d - r * PI / 2); ux, uy = (dx / d, dy / d) if d else (0, 0)
            an = math.atan2(dy, dx); on = .016 * min(1, max(0, d - .02) / .06) * (math.sin(an * 6) if dx > 0 and dy > 0 else .35 * math.sin((y if dx > 0 else x) * 13 + 2 * (dx > 0)) + .2 * math.sin((y if dx > 0 else x) * 31)); ev = .10 * max(0, d - .02) + on
            V.append((sx * (min(abs(x), a - r) + ux * (h + ev)), sy * (min(abs(y), b - r) + uy * (h + ev)), TH + .0018 - dz + .0008 * noise.noise(Vector((x * 9, y * 9, 0))) * (d == 0))); UV.append((y / 1.24 + .5, x / 1.24 + .5))
    o = make("nappe", V, [(j * N1 + i, j * N1 + i + 1, (j + 1) * N1 + i + 1, (j + 1) * N1 + i) for j in range(N2 - 1) for i in range(N1 - 1)], "toile_ciree", True, UV); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .0011, -1; apply(o); alleger(o, 6000)
    return [Piece("nappe_ciree", poser([lisser(o, 70)], (*TAB, 0)), masse=.5, son="toile cirée", note="posée sur la table ; dessin unique, taches comprises")]


def chaise_formica():
    """Kitchen chair: bent chromed tube, formica seat and back. Front towards -Y, origin on the floor."""
    o = []; ch, f, r = "chrome", "formica_jaune", .0100
    for s in (-1, 1):
        x = s * .175; o.append(tube(coude([(x + s * .022, -.190, .010), (x, -.170, .445), (x, .140, .445), (x, .175, .455), (x * .98, .235, .850), (x * .30, .240, .858)], .045, 6), r, ch, 13)); o.append(tube(coude([(x + s * .018, .235, .010), (x, .130, .432)], .01, 1), r, ch, 13))
        for y in (-.1905, .2355):
            o.append(tour(arrondi([(0, 0), (.0130, 0), (.0130, .014), (.0105, .022)], .002, 2), "caoutchouc", 14, (x + s * (.022 if y < 0 else .018), y, 0)))
    o += [tube([(-.053, .240, .858), (.053, .240, .858)], r, ch, 13), tube([(-.176, -.1735, .30), (.176, -.1735, .30)], .0070, ch, 10), tube([(-.172, .188, .22), (.172, .188, .22)], .0070, ch, 10), tube([(-.175, .10, .437), (.175, .10, .437)], .0080, ch, 10), tube([(-.175, -.13, .437), (.175, -.13, .437)], .0080, ch, 10)]
    a = moulure(.390, .385, .045, [(.004, -.014), (0, -.011), (0, -.003), (.003, 0)], f, n=6)
    for v in a.data.vertices:
        d = max(0, -v.co.y - .10); v.co.z -= .9 * d * d + .35 * max(0, .16 - math.hypot(v.co.x, v.co.y + .0)) ** 2 * 0
    a.data.transform(Tr(0, -.012, .472)); o.append(a); b = moulure(.370, .150, .040, [(.003, -.006), (0, -.004), (0, .004), (.003, .006)], f, n=6)
    for v in b.data.vertices:
        v.co.z -= .75 * v.co.x ** 2
    b.data.transform(Tr(0, .2060, .745) @ Rx(-math.radians(8.5)) @ AXE_Y); o.append(b)
    for s in (-1, 1):
        for z in (.700, .790):
            o += vis((s * .160, .1880 + (z - .745) * .15, z), (0, -1, 0), .0045, ch)
    return o


@objet((2.05, 1.15, 0), (4.05, 2.35, .90), (1.70, .60, 1.15), (2.55, 1.62, .45), (2.0, 2.6, 1.9), expo=.5, fond=("table_cuisine", "table_cuisine_tiroir", "nappe_ciree"))
def chaises_cuisine():
    """Two chairs: one pushed back as if somebody had just got up, the other under the table."""
    return [Piece("chaise_cuisine_1", poser(chaise_formica(), M=Tr(2.370, 1.480, 0) @ Rz(PI / 2 + .42)), "libre", masse=4.2, son="métal", note="reculée, tournée vers la porte"), Piece("chaise_cuisine_2", poser(chaise_formica(), M=Tr(3.435, 1.760, 0) @ Rz(-PI / 2 - .08)), "libre", masse=4.2, son="métal")]


# ------------------------------------------------------------------ electricity
mur_c = lambda y, z, d=0.0: M_COU @ Tr(y - KY0, z, d)          # frame on the wall of the corridor: X towards +y, Y up, Z into the room
mur_d = lambda y, z, d=0.0: M_DRO @ Tr(KY1 - y, z, d)          # wall of the cooker: X towards -y
mur_r = lambda x, z, d=0.0: M_RUE @ Tr(KX1 - x, z, d)          # wall of the street: X towards -x


def porte_fusible():
    """Lid of a porcelain cut-out: grip, brass blades, lead wire. Lies in XY, blades towards -Z."""
    f = lambda x, y, z: sunion(rbox(x, y, z, (0, 0, .009), (.0165, .0290, .0090), .0040), scut(rbox(x, y, z, (0, 0, .024), (.0075, .0190, .0125), .0050), cyl(x, y, z, (0, 0, .024), .0050, .02, .001, 0), .002), .004)
    o = [solide(f, (-.018, -.030, 0), (.018, .030, .038), .0013, "porcelaine", 900, "couvercle")]
    for s in (-1, 1):
        o.append(box((.0080, .0022, .0110), (0, s * .0200, -.0048), "laiton", bev=.0005)); o += vis((0, s * .0225, .0178), (0, 0, 1), .0028, "laiton", s * .7)[:1]
    o.append(tube([(0, -.0200, -.0015), (.0020, -.0070, -.0030), (-.0015, .0080, -.0028), (0, .0200, -.0015)], .0005, "alu", 5)); return o


@objet((KX0 - .02, .16, 1.17), (KX0 + .20, .72, KH + .01), (KX0 + 1.02, .92, 1.60), (KX0, .43, 1.60), (KX0 + 1.2, .2, 2.2), haut=True, angle=46, expo=.5)
def tableau_fusibles():
    """Fuse board: varnished wood on porcelain feet, knife switch, three cut-outs of which one is empty, cloth-covered wires, pilot light."""
    W, H_ = .400, .520; y0, zc = .430, 1.690; M = mur_c(y0, zc, .026); o = [moulure(W, H_, .004, [(0, -.020), (0, -.004), (.004, 0)], "noyer_verni", n=2)]; o += [tour(arrondi([(.0100, -.026), (.0130, -.022), (.0100, -.0195), (0, -.0195)], .001, 1), "porcelaine", 14, (sx * .175, sy * .235, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o += vis((sx * .175, sy * .235, 0), (0, 0, 1), .0045, "laiton", sx * .5 + sy)
    # knife switch on its porcelain base
    yk = .140; o.append(box((.092, .150, .016), (0, yk, .008), "porcelaine", bev=.004, seg=3))
    for s in (-1, 1):
        x = s * .022
        for y, h in ((yk - .048, .016), (yk + .046, .018)):                    # jaws
            o += [box((.0016, .016, h), (x + t * .0032, y, .016 + h / 2), "cuivre", bev=.0004) for t in (-1, 1)] + [box((.016, .022, .0030), (x, y, .0172), "cuivre", bev=.0006)] + vis((x, y + (.017 if y > yk else -.017), .0165), (0, 0, 1), .0038, "laiton", y * 90)
    fy = -.075; P = []
    for i in (-1, 0, 1):                                                       # bases of the cut-outs
        x = i * .108; o.append(solide(lambda a, b, c, x=x: scut(rbox(a, b, c, (x, fy, .009), (.0240, .0400, .0090), .0040), rbox(a, b, c, (x, fy, .020), (.0172, .0297, .0080), .003), .001), (x - .025, fy - .042, 0), (x + .025, fy + .042, .019), .0016, "porcelaine", 700, "socle"))
        for s in (-1, 1):
            o += [box((.0028, .0065, .0070), (x + t * .0068, fy + s * .0200, .0145), "laiton", bev=.0005) for t in (-1, 1)]; o += vis((x, fy + s * .0350, .0180), (0, 0, 1), .0030, "laiton", i + s)
    zz = -.205; o.append(tour(arrondi([(.0150, 0), (.0150, .010), (.0110, .014), (.0110, .018)], .002, 2), "bakelite", 20, (0, zz, 0))); o.append(tour(arrondi([(.0100, .016), (.0100, .022), (.0060, .029), (0, .031)], .003, 3), "email_vert", 18, (0, zz, 0)))                                          # pilot light
    o += poser([box((.070, .016, .0010), (0, 0, 0), "email_jauni", bev=.0003), lettrage("220 V", .0074, .0002, "bakelite", Tr(0, 0, .0006))], (.120, zz, .0008)); o += poser([box((.070, .016, .0010), (0, 0, 0), "email_jauni", bev=.0003), lettrage("المطبخ", .0062, .0002, "bakelite", Tr(.017, .0006, .0006), .66, .030), lettrage("CUISINE", .0044, .0002, "bakelite", Tr(-.017, 0, .0006), .17, .031)], (.108, fy + .060, .0008)) + poser([box((.070, .016, .0010), (0, 0, 0), "email_jauni", bev=.0003), lettrage("المضخة", .0062, .0002, "bakelite", Tr(.017, .0006, .0006), .66, .030), lettrage("POMPE", .0044, .0002, "bakelite", Tr(-.017, 0, .0006), .17, .031)], (-.108, fy + .060, .0008)) + poser([box((.070, .016, .0010), (0, 0, 0), "email_jauni", bev=.0003), lettrage("الغرف", .0062, .0002, "bakelite", Tr(.017, .0006, .0006), .66, .030), lettrage("CHAMBRES", .0044, .0002, "bakelite", Tr(-.017, 0, .0006), .17, .031)], (0, fy + .060, .0008))
    w = lambda *p: o.append(tube(coude(p, .010, 4), .0030, "caoutchouc", 7))
    for s in (-1, 1):
        w((s * .022, yk + .063, .018), (s * .022, yk + .090, .006), (s * .022, H_ / 2 + .020, .006), (s * .012, H_ / 2 + .10, -.012), (s * .006, KH - zc - .02, -.018)); w((s * .022, yk - .066, .018), (s * .022, .055, .005), (s * .022, .046, .005), (.16 if s > 0 else -.088, .046, .005))
    for i in (-1, 0, 1):
        w((i * .108, fy + .035, .018), (i * .108, fy + .052 - .010 * abs(i), .0055), (i * .108 + .020, .010, .0055), (.16 if i == 1 else i * .108 + .02, .046, .0055)); w((i * .108, fy - .035, .018), (i * .108, fy - .060, .0055), (i * .108, -.17, .0055), (i * .050, -.245, .0055), (i * .024, -.285, -.010), (i * .0046, -.325, -.0165 + .004 * (i == 0)), (i * .0046, -.372, -.0165 + .004 * (i == 0)))
    o.append(tube([(0, -.340, -.0155), (0, -.430, -.0155), (.001, -.452, -.022), (.002, -.462, -.040)], .0115, "fer_rouille", 14)); o += poser([tour(arrondi([(.0100, -.0010), (.0132, -.0010), (.0132, .007), (.0100, .007)], .001, 1), "laiton", 16)], M=Tr(0, -.340, -.0155) @ Rx(-PI / 2))                      # steel tube: the three wires go down into the wall
    o.append(solide(lambda a, b, c: np.sqrt((a - .001) ** 2 * .8 + (b + .458) ** 2 + ((c + .027) * 2.6) ** 2) - .030 - .004 * bruit(a, b, c, 60), (-.045, -.505, -.030), (.047, -.412, -.012), .0030, "platre_casse", 700, "rebouchage")); o += poser([box((.036, .010, .0016), (0, 0, 0), "fer_rouille", bev=.0004)], (0, -.392, -.0036)) + vis((.0145, -.392, -.0028), (0, 0, 1), .0032, "laiton", .4)
    for z in (.36, .62, .90):                                                  # cleats of the riser
        o += poser([box((.050, .016, .014), (0, 0, .004), "porcelaine", bev=.004)], (0, z, -.020))
    P.append(Piece("tableau_fusibles", poser(o, M=M), masse=3, son="bois", note="le fusible « cuisine » manque : c'est celui à retrouver ; voyant éteint sous les fusibles"))
    q = []
    for s in (-1, 1):
        q += [box((.0026, .118, .012), (s * .022, .050, .0070), "cuivre", bev=.0006)]
    q += [box((.064, .012, .012), (0, .108, .0090), "bakelite", bev=.003), tour(arrondi([(.0060, 0), (.0070, .012), (.0100, .030), (.0090, .046), (0, .050)], .003, 3), "bakelite", 18, (0, .108, .013))]
    c = M @ Vector((0, yk - .048, .0250)); P.append(Piece("disjoncteur", poser(q, M=M @ Tr(0, yk - .048, .0250) @ Rx(math.radians(62))), "ouvrant", tuple(c), (0, 1, 0), -62, masse=.2, son="métal", note="interrupteur à couteau, ouvert ; il se ferme une fois le fusible remis", contact=("tableau_fusibles",)))
    for i, n in ((-1, "pompe"), (0, "chambres")):
        P.append(Piece("fusible_" + n, poser(porte_fusible(), M=M @ Tr(i * .108, fy, .0132)), "libre", masse=.06, son="porcelaine", contact=("tableau_fusibles",)))
    return P


@objet((KX0 - .01, .88, 1.30), (3.60, 1.88, KH + .01), (2.05, 1.05, 1.95), (2.95, 1.82, 2.76), (3.2, .9, 1.9), angle=40, expo=.6)
def neon_cuisine():
    """Fluorescent batten on two rods. It flickers when the power comes back."""
    x0, y, z = 2.90, 1.80, KH - .055; L = 1.24; o = [loft([[(x, y + a, z + b) for a, b in arrondi([(-.030, -.020), (-.034, .014), (-.024, .020), (.024, .020), (.034, .014), (.030, -.020), (-.030, -.020)], .004, 2)[:-1]] for x in (x0 - L / 2, x0 + L / 2)], "email_blanc", (True, True))]
    for s in (-1, 1):
        x = x0 + s * .45; o += [tube([(x, y, z + .02), (x, y, KH)], .0045, "email_blanc", 8), tour(arrondi([(.0200, 0), (.0200, -.004), (.0080, -.010)], .002, 2), "email_blanc", 18, (x, y, KH))]
        o.append(solide(lambda a, b, c, s=s: np.maximum(rbox(a, b, c, (x0 + s * (L / 2 - .012), y, z - .034), (.0110, .0190, .0300), .0050), 0 * a - 1), (x0 + s * (L / 2 - .012) - .012, y - .02, z - .066), (x0 + s * (L / 2 - .012) + .012, y + .02, z - .002), .0022, "plastique_creme", 500, "douille"))
    o.append(tour(arrondi([(0, 0), (.0100, 0), (.0100, .032), (0, .032)], .002, 2), "plastique_creme", 16, (x0 - .40, y + .012, z - .050))); w = [Vector((x0 - .30, y, KH - .008)), Vector((1.80, 1.62, KH - .012)), Vector((1.275, .98, KH - .016))]; o += torsade(sum([[a.lerp(b, t) for t in np.linspace(0, 1, 16, False)] for a, b in zip(w, w[1:])], []) + [w[-1]], .0018, .066, "coton_file", 5)
    o += torsade([Vector((1.268, .98 - .08 * t, KH - .016 - (KH - 1.33) * t)) + Vector((0, .004 * math.sin(t * 9), 0)) for t in np.linspace(0, 1, 40)], .0018, .066, "coton_file", 5)
    for t in (.3, .75):
        for a, b in zip(w, w[1:]):
            p = a.lerp(b, t); o.append(tour(arrondi([(.0075, 0), (.0075, -.006), (.0050, -.009), (.0075, -.013), (0, -.016)], .0015, 2), "porcelaine", 12, (p.x, p.y, KH)))
    for t in (.15, .45, .80):
        o += poser([box((.022, .010, .010), (0, 0, .004), "porcelaine", bev=.003)], M=mur_c(.98 - .08 * t, KH - .016 - (KH - 1.33) * t))
    n = 24; V, UV, G = [], [], []; tl = L - .050
    for i, (r_, x) in enumerate(((.0150, -tl / 2), (.0190, -tl / 2 + .004), (.0190, tl / 2 - .004), (.0150, tl / 2))):
        for k in range(n + 1):
            a = 2 * PI * k / n; V.append((x, r_ * math.cos(a), r_ * math.sin(a))); UV.append((k / n * .12, (x + tl / 2) / tl))
    G = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(3) for k in range(n)]; q = lisser(make("tube", V, G, "tube_neon", True, UV), 40)
    if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) for p in q.data.polygons) < 0:
        q.data.flip_normals()
    c = (x0, y, z - .046); bouts = [tour(arrondi([(.0195, 0), (.0195, .014), (.0150, .017), (0, .017)], .002, 2), "alu_brosse", 24, (s * (tl / 2 - .010), 0, 0), (0, s * PI / 2, 0)) for s in (-1, 1)]
    return [Piece("neon_cuisine", o, masse=2, son="tôle", note="réglette et fil jusqu'à l'interrupteur"), Piece("neon_cuisine_tube", poser([q] + bouts, c), "libre", c, masse=.2, son="verre", note="matière tube_neon : la rendre lumineuse quand le courant revient ; lumière froide, 1,2 m de long", contact=("neon_cuisine",))]


@objet((KX0 - .01, .84, 1.16), (KX0 + .03, .96, 1.36), (1.78, .62, 1.38), (KX0, .90, 1.25), expo=.5)
def interrupteur_cuisine():
    """Switch and round bakelite socket on one oak block."""
    M = mur_c(.900, 1.250); f = lambda x, y, z: np.maximum(scut(rbox(x, y, z, (0, 0, .003), (.040, .040, .0095), .0045), rbox(x, y, z, (0, 0, .015), (.0135, .0205, .0085), .002), .0010), -z); o = [solide(f, (-.041, -.041, 0), (.041, .041, .013), .0010, "email_jauni", 1800, "plaque"), box((.0275, .0415, .001), (0, 0, .0066), "noir", bev=0)] + vis((0, .0300, .0122), (0, 0, 1), .0028, "laiton", .5) + vis((0, -.0300, .0122), (0, 0, 1), .0028, "laiton", 1.9)
    q = [box((.0250, .0390, .0105), (0, 0, .0100), "email_jauni", (math.radians(8), 0, 0), .0022, 3)]; c = M @ Vector((0, 0, .0070))
    return [Piece("interrupteur_cuisine", poser(o, M=M), son="plastique"), Piece("interrupteur_cuisine_touche", poser(q, M=M), "ouvrant", tuple(c), (0, 1, 0), -16, masse=.01, son="plastique", note="allume le néon quand le courant est là", contact=("interrupteur_cuisine",))]


# ------------------------------------------------------------------ gas
def corps_gaz(m="tole_gaz"):
    """Steel shell of the thirteen-kilo butane bottle, its guard and its valve, standing at the origin."""
    o = [tour(arrondi([(0, .030), (.060, .030), (.120, .040), (.1500, .085), (.1500, .300), (.1460, .380), (.110, .445), (.050, .474), (.030, .478), (.030, .492), (0, .492)], [0, .01, .03, .03, .02, .03, .04, .01, .004, .002, 0], 4), m, 40), tour(arrondi([(.1150, .004), (.1190, .004), (.1240, .055), (.1200, .055), (.1150, .004)], .001, 1), m, 36), tube([(.1505 * math.cos(a), .1505 * math.sin(a), .200) for a in np.linspace(0, 2 * PI, 41)], .0030, m, 6, cap=False)]
    for a0, a1 in ((-1.0, 1.0), (PI - 1.0, PI + 1.0)):                         # guard round the valve, two handholes
        n = 16; r_ = .092; V = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; V += [(r_ * math.cos(a), r_ * math.sin(a), .452), (r_ * math.cos(a), r_ * math.sin(a), .590)]
        q = make("collerette", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, True); boxuv(q); k = q.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = .0035, 0; apply(q); o += [lisser(q, 40), tube([(r_ * math.cos(a), r_ * math.sin(a), .590) for a in np.linspace(a0, a1, n + 1)], .0055, m, 8)]
    from imprimes import POCHOIRS
    o.append(calque(POCHOIRS["butane"], .240, .131, lambda x, z: (.1508 * math.cos(-PI / 2 - .35 + x / .150), .1508 * math.sin(-PI / 2 - .35 + x / .150), .268 + z)))      # stencilled
    o += [tour(arrondi([(.0170, .488), (.0170, .512), (.0120, .516), (.0120, .540), (0, .540)], .002, 2), "laiton", 18), tube([(0, 0, .520), (0, -.034, .520)], .0095, "laiton", 14)]
    return o


@objet((2.60, 2.50, 0), (4.60, 3.59, .78), (2.75, 2.15, .85), (2.90, 3.32, .33), (2.3, 2.2, 1.3), angle=34, expo=.7, fond=("paillasse",))
def bouteille_gaz():
    """Thirteen-kilo butane bottle, its regulator, the orange hose that runs behind the sink to the cooker. Empty: it has to be changed."""
    x, y = 2.845, 3.330; o = corps_gaz()
    B = Tr(x, y, 0); P = [Piece("bouteille_gaz", poser(o, M=B), "libre", (x, y, 0), masse=14, son="métal creux", note="vide ; la pleine est dans la cour (bouteille_gaz_pleine)")]
    v = [tour(arrondi([(.0180, 0), (.0215, .003), (.0215, .010), (.0180, .013), (0, .013)], .002, 2), "bakelite", 20)]
    for i in range(10):
        a = i * 2 * PI / 10; v.append(box((.004, .005, .010), (.0215 * math.cos(a), .0215 * math.sin(a), .0065), "bakelite", (0, 0, a), .001, 1))
    P.append(Piece("bouteille_gaz_robinet", poser(v, M=B @ Tr(0, 0, .5402)), "ouvrant", (x, y, .546), (0, 0, 1), 300, masse=.05, son="plastique", note="se visse et se dévisse ; solidaire de la bouteille", contact=("bouteille_gaz", "detendeur_gaz")))
    d = [tour(arrondi([(.0130, 0), (.0160, .002), (.0160, .016), (.0100, .020)], .002, 1), "laiton", 6, (0, -.030, .520), (PI / 2, 0, 0)), tour(arrondi([(0, -.0140), (.0300, -.0130), (.0330, -.006), (.0330, .002), (.0220, .0120), (.0100, .0150), (0, .0150)], .003, 2), "alu_cuisine", 28, (0, -.078, .520)), tube([(0, -.108, .520), (0, -.128, .520)], .0070, "laiton", 12)]
    h = [Vector(p) for p in ((0, -.112, .520), (.02, -.150, .515), (.075, -.165, .455), (.135, -.110, .380), (.140, .030, .330), (.125, .195, .310))]; H2 = [p + Vector((x, y, 0)) for p in h] + [Vector(p) for p in ((3.040, 3.555, .315), (3.45, 3.560, .290), (3.90, 3.556, .300), (4.30, 3.500, .330), (4.520, 3.300, .400), (4.5605, 3.05, .520), (4.5495, 2.80, .600), (4.5490, 2.62, .600), (4.5490, 2.520, .600))]
    H2[-3:] = [Vector((4.552, 2.76, .585)), Vector((4.551, 2.60, .590)), Vector((4.549, 2.515, .612))]; q = tube(spline(H2, 7), .0085, "tuyau_orange", 10, wob=.02)
    q2 = [tour(arrondi([(.0095, -.006), (.0112, -.005), (.0112, .005), (.0095, .006)], .001, 1), "chrome", 16, (x, y - .118, .520), (PI / 2, 0, 0)), box((.010, .006, .010), (x + .013, y - .118, .520), "chrome", bev=.001)]
    P.append(Piece("detendeur_gaz", poser(d, M=B) + [q] + q2, son="métal", note="détendeur et tuyau jusqu'à la cuisinière ; à rebrancher sur la bouteille pleine", contact=("bouteille_gaz",))); return P



# ------------------------------------------------------------------ the way in, from the corridor
@objet((.92, -.02, -.02), (1.28, 11.08, 2.89), (-.70, 3.35, 1.55), (1.0, 1.45, 1.10), (-.5, 2.4, 2.4), angle=66, expo=.4)
def raccord_couloir():
    """Right wall of the corridor with the kitchen door cut out of it: same plaster, same bumps, same UVs as in couloir.glb; and its skirting, in two lengths."""
    L, H = 11.05, 2.85; y0, y1, h = PORTE_C; m = slab((.95, L, 0), (0, -1, 0), (0, 0, 1), L, H, .3, "mur_c", [(3.85, 1.0, 4.85, 2.2), (L - y1, 0, L - y0, h)], .3, .010, .9, name="mur_d", seed=2)
    p = [box((.022, b - a, .10), (.94, (a + b) / 2, .05), "bois_vieux", bev=.004) for a, b in ((0, y0 - .095), (y1 + .095, 11.0))]
    return [Piece("couloir_mur_d_ouvert", [m], "rechange", (0, 0, 0), son="plâtre", note="remplace le mur droit du couloir : même mur, percé pour la porte de la cuisine (y 1,06 à 1,94, hauteur 2,08)"),
            Piece("couloir_plinthe_d_ouverte", p, "rechange", (0, 0, 0), son="bois", note="remplace la plinthe droite du couloir, coupée de chaque côté de la porte")]


if __name__ == "__main__":
    principal()
