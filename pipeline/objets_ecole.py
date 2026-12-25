"""The village school of Ighil, shut since Monday 21 November 1988: building, covered playground, yard. One .glb per part, for Unreal. Folder ecole/.

usage: objets_ecole.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_ecole.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Own frame (metres, Z up): origin in the corner of the classroom, floor at z = 0. The blackboard is on the wall x = 0, the pupils look towards -X; the yard lies to the south (y < 0), the ravine to the north (y > 6.2).
"""
from rustique import *
from objets_cuisine import tour, tube, cotes, vitre, bequille
from objets_jardin import Feuillage
from objets_cour import maillons
import textures_ecole
from textures_ecole import TABLEAU, ARDOISES, PAPIERS_E, DESSUS, POCHOIR_E, PLACES, ELEVES
import formes

SIZE.update(TAILLE_M)
AVANT = set(ATELIER)
lieu("ecole")
formes.FIN = .0032
WOOD.update({"bois_pupitre"})
LX, LY, HE = 8.60, 6.20, 3.30                                  # classroom
EPN, EPS, EPO = .30, .30, .22                                  # thickness of the walls: north, south (yard), west (behind the board)
PORTE_CL = (.75, 1.65, 2.12)                                   # door to the yard: x0, x1, height
PORTE_R = (5.04, 5.90, 2.04)                                   # door of the store room, beside the board: y0, y1, height
FEN_N = [(.975, 2.525), (3.525, 5.075), (6.075, 7.625)]; ZN = (.95, 2.70)      # large windows over the ravine
FEN_S = [(2.95, 4.35), (5.75, 7.15)]; ZS = (1.40, 2.42)                        # high windows under the covered playground
RX, RY, RH = (-1.90, -EPO), (3.75, LY), 2.70                   # store room
ZP, ZCO = -.15, -.30                                           # levels: covered playground, yard
PRX, PRY = (-.22, 8.90), (-3.40, -EPS)                         # covered playground
CX, CY = (-4.0, 13.0), (-14.0, -EPS)                           # yard
GATE = (3.6, 6.4)                                              # opening of the gate in the south wall
HF = 4.15                                                      # top of the front, over the roof
M_TAB = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                       # wall of the board: s = y
M_FON = Matrix(((0, 0, -1, LX), (-1, 0, 0, LY), (0, 1, 0, 0), (0, 0, 0, 1)))                   # back wall: s = LY - y
M_SUD = Matrix(((-1, 0, 0, LX), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                     # yard side: s = LX - x
M_NOR = Matrix(((1, 0, 0, 0), (0, 0, -1, LY), (0, 1, 0, 0), (0, 0, 0, 1)))                     # ravine side: s = x
M_HAU = Matrix(((1, 0, 0, 0), (0, -1, 0, LY), (0, 0, -1, HE), (0, 0, 0, 1)))                   # ceiling: s = x, t = LY - y
F_SUD = Matrix(((1, 0, 0, PRX[0]), (0, 0, -1, -EPS), (0, 1, 0, ZP - .15), (0, 0, 0, 1)))       # outside face to the yard: s = x + .22, t = z + .30
ZON_E = [(1.40, "ecole_bas", 0.0, 2.0), (99, "ecole_haut", 1.40, 2.0)]
ZON_F = [(1.25, "facade_bleu", 0.0, 2.0), (99, "facade_chaux", 0.0, 2.0)]
SURF_E = ("ecole_sol", "ecole_plafond", "ecole_mur_tableau", "ecole_mur_fond", "ecole_mur_cour", "ecole_mur_nord")
SURF_C = ("cour_ecole_sol", "ecole_facade", "preau_sol", "preau_toit", "preau_poteaux")
BUDGET.update(ecole_sol=26000, cour_ecole_sol=13000, preau_toit=13000, mur_ecole_sud=11000, ecole_facade=14000, porte_classe=9500, bac_robinets=8000)
Rz_, Ry_ = lambda a: Matrix.Rotation(a, 4, "Z"), lambda a: Matrix.Rotation(a, 4, "Y")


@decor
def autour(nom, q):
    """The real room, or the yard, round the prop."""
    J = carnet("ecole"); dehors_ = q["cam"][1] < -.2
    for k in (SURF_C if dehors_ else SURF_E) + (("mur_ecole_ouest", "mur_ecole_est", "mur_ecole_sud") if dehors_ and q["cam"][1] < -3 else ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("ecole", (k,))


# ------------------------------------------------------------------ classroom: walls, ceiling, floor
def jambage(M, x0, x1, h, ep, mat, T=2.0, y0=0.0):
    """Reveal of an opening that reaches the floor (paroi only lines the others)."""
    pr = ((0, 0), (.0015, .0042), (.006, .006), (.03, .006), (ep, .006)); per = [(x0, y0), (x0, h * .5), (x0, h), ((x0 + x1) / 2, h), (x1, h), (x1, h * .5), (x1, y0)]; V = [(x + (-e if x == x0 else e if x == x1 else 0), y + (e if y == h else 0), -d) for d, e in pr for x, y in per]; m = len(per)
    q = make("tableau", V, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(pr) - 1) for k in range(m - 1)], mat, True); boxuv(q, T)
    if sum(p.normal.dot(Vector(((x0 + x1) / 2, h / 2, 0)) - Vector((p.center.x, p.center.y, 0))) for p in q.data.polygons) < 0:
        q.data.flip_normals()
    return poser([q], M=M)


def bas_mur(M, a, b, g, saute=()):
    return plinthe(M, a, b, "ecole_carreaux", .085, .009, .25, graine=g, saute=saute)


@objet((-.03, -.01, -.01), (.03, LY + .01, HE + .01), (5.6, 2.2, 1.55), (0, 3.1, 1.50), (4.4, .9, 2.6), angle=66)
def ecole_mur_tableau():
    o = paroi("mur", M_TAB, LY, HE, ZON_E, [breche(.42, 2.72, .24, .30, 701), breche(6.07, .52, .085, .24, 702), breche(4.72, 2.78, .16, .13, 703)], [(PORTE_R[0], 0, PORTE_R[1], PORTE_R[2])], .01, 71, du=.31, fissures=[fissure((PORTE_R[0] - .01, PORTE_R[2] + .02), (4.80, 2.68), 401, .0032), fissure((PORTE_R[1], PORTE_R[2] + .01), (6.05, 2.95), 402), fissure((.55, 2.46), (.78, .62), 403, .0030), fissure((4.62, 2.88), (3.70, 3.18), 404)])
    return [Piece("ecole_mur_tableau", o + bas_mur(M_TAB, 0, PORTE_R[0] - .006, 71, (3,)) + bas_mur(M_TAB, PORTE_R[1] + .006, LY, 72), son="plâtre", note="mur du tableau, face classe ; ouverture de la réserve comprise")]


@objet((LX - .03, -.01, -.01), (LX + .21, LY + .01, HE + .01), (3.0, 2.4, 1.55), (LX, 3.1, 1.50), (4.4, 4.9, 2.6), angle=66)
def ecole_mur_fond():
    o = paroi("mur", M_FON, LY, HE, ZON_E, [breche(1.12, 2.70, .42, .30, 711), breche(5.62, 2.22, .20, .30, 712), breche(3.05, .40, .26, .16, 713)], (), .20, 72, du=.87, fissures=[fissure((1.45, 2.48), (2.62, 1.66), 411, .0036), fissure((.86, 2.44), (.34, 1.10), 412, .0030), fissure((5.46, 1.94), (4.62, .70), 413, .0030), fissure((5.70, 2.52), (5.92, 3.20), 414), fissure((3.26, .54), (3.92, 1.32), 415)])
    return [Piece("ecole_mur_fond", o + bas_mur(M_FON, 0, LY, 73, (7, 8, 15)), son="plâtre", note="mur du fond, derrière les pupitres")]


@objet((-.01, -.16, -.01), (LX + .01, .03, HE + .01), (4.6, 5.6, 1.55), (4.3, 0, 1.50), (2.2, 4.4, 2.6), angle=74)
def ecole_mur_cour():
    s = lambda x: LX - x; d = (s(PORTE_CL[1]), 0, s(PORTE_CL[0]), PORTE_CL[2]); T = [d] + [(s(b), ZS[0], s(a), ZS[1]) for a, b in FEN_S]
    o = paroi("mur", M_SUD, LX, HE, ZON_E, [breche(3.55, 2.86, .30, .20, 721), breche(6.62, .62, .13, .20, 722), breche(.58, 1.02, .18, .26, 723)], T, .15, 73, du=1.43, fissures=[fissure((T[1][2] + .01, T[1][3]), (3.40, 2.72), 421, .0030), fissure((T[2][0] - .01, T[2][3]), (3.72, 2.76), 422, .0030), fissure((T[2][2] + .01, T[2][1]), (6.55, .80), 423, .0028), fissure((d[0], d[3] + .01), (6.30, 3.10), 424, .0032), fissure((T[1][0], T[1][1]), (.70, .95), 425)])
    return [Piece("ecole_mur_cour", o + bas_mur(M_SUD, 0, d[0] - .006, 74, (11,)) + bas_mur(M_SUD, d[2] + .006, LX, 75), son="plâtre", note="côté cour : porte et deux fenêtres hautes ; la face extérieure est ecole_facade")]


@objet((-.01, LY - .03, -.01), (LX + .01, LY + EPN + .01, HE + .01), (4.0, .7, 1.55), (4.3, LY, 1.50), (6.4, 1.8, 2.6), angle=74)
def ecole_mur_nord():
    T = [(a, ZN[0], b, ZN[1]) for a, b in FEN_N]
    o = paroi("mur", M_NOR, LX, HE, ZON_E, [breche(5.58, 2.36, .24, .34, 731), breche(.48, .60, .22, .30, 732), breche(3.00, .46, .16, .14, 733), breche(8.22, 2.72, .20, .26, 734)], T, EPN, 74, du=.59, fissures=[fissure((T[1][2] + .01, T[1][3]), (5.40, 2.52), 431, .0030), fissure((T[2][0] - .01, T[2][1]), (5.62, 2.00), 432, .0034), fissure((T[0][0] - .01, T[0][1]), (.56, .86), 433, .0030), fissure((T[0][2] + .01, T[0][3]), (3.02, 3.14), 434), fissure((T[2][2] + .01, T[2][3]), (8.06, 2.76), 435), fissure((3.10, .58), (3.40, .93), 436)])
    return [Piece("ecole_mur_nord", o + bas_mur(M_NOR, 0, LX, 76, (5, 21, 22)), son="plâtre", note="trois grandes fenêtres au-dessus du ravin")]


@objet((-.01, -.01, HE - .245), (LX + .01, LY + .01, HE + .19), (1.6, .8, 1.0), (5.4, 3.6, HE), (3.4, 1.6, 1.0), angle=70)
def ecole_plafond():
    """Slab that has leaked for a year: over the last row the plaster is down and the bars show."""
    B = [breche(6.95, 2.05, .78, .56, 741), breche(2.15, 4.85, .34, .26, 742), breche(4.40, .62, .22, .18, 743)]
    o = paroi("plafond", M_HAU, LX, LY, [(9.0, "cuisine_plafond", 0.0, 2.0)], B, (), .18, 75, onde=.007, fissures=[fissure((6.20, 2.25), (4.10, 3.05), 441, .0042), fissure((7.50, 2.45), (8.42, 3.62), 442, .0036), fissure((6.80, 1.42), (6.52, .12), 443, .0032), fissure((2.40, 4.66), (3.62, 3.60), 444, .0034), fissure((1.86, 4.98), (.60, 5.80), 445, .0030), fissure((4.56, .76), (5.60, 1.52), 446)])
    fer = lambda a, b, z, r=.0052, f=.004: o.extend(poser([tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + f * math.sin(t * PI)) for t in np.linspace(0, 1, 12)], r, "fer_rouille", 7)], M=M_HAU))
    for i in range(6):                                                         # rusted bars, one hangs into the room
        x = 6.42 + i * .19; (fer((x, 1.58), (x + .01, 2.52), -.0105) if i != 3 else None)
    fer((6.26, 1.86), (7.62, 1.90), -.0060); fer((6.30, 2.26), (7.58, 2.22), -.0062); o += poser([tube(spline([(6.99, 1.56, -.010), (6.995, 1.86, -.004), (7.01, 2.10, .030), (7.03, 2.27, .115), (7.02, 2.34, .235)], 6), .0052, "fer_rouille", 7)], M=M_HAU)
    fer((1.92, 4.80), (2.42, 4.86), -.0065); fer((2.12, 4.62), (2.16, 5.06), -.0105)
    return [Piece("ecole_plafond", o, son="plâtre", note="grand trou au-dessus du dernier rang, un fer pend à 24 cm ; les gravats sont dessous (gravats_classe)")]


@objet((-.01, -.01, -.13), (LX + .01, LY + .01, .012), (1.4, .9, 1.65), (4.6, 3.4, 0), (3.6, 1.2, 2.3), angle=66)
def ecole_sol():
    """Grey and ox-blood tiles, one by one; hollowed along the aisles, a few gone under the hole in the ceiling."""
    r = random.Random(781); o = []; T = .25; nx, ny = math.ceil(LX / T), math.ceil(LY / T); parti = {(27, 15), (28, 15), (28, 16), (6, 22)}; casse = {(26, 16): 1, (27, 17): 2, (12, 9): 1, (29, 14): 2, (4, 3): 2, (19, 21): 1, (15, 4): 2, (31, 18): 1}
    G = {p: [c for c in range(16) if (c % 4 + c // 4) % 2 == p] for p in (0, 1)}
    al = lambda x, y: max(math.exp(-((y - 1.945) / .30) ** 2) * (1.9 < x), math.exp(-((y - 4.195) / .30) ** 2) * (1.9 < x), math.exp(-((x - 2.15) / .40) ** 2), math.exp(-((x - 1.2) / .5) ** 2 - (y / .9) ** 2))
    for j in range(ny):
        for i in range(nx):
            X, Y = i * T, j * T; w, h = min(1, (LX - X) / T), min(1, (LY - Y) / T)
            if w < .05 or h < .05 or (i, j) in parti:
                continue
            u = al(X + T / 2, Y + T / 2); cell = r.choice(G[(i + j) % 2]); z = -.0008 + r.uniform(-.0006, .0004) - .0022 * u; inc = (r.uniform(-.0030, .0030), r.uniform(-.0030, .0030)); t = r.randrange(4); g = lambda p, *a: o.append(carreau(p, *a, X, Y, T, "ecole_carreaux", .0012)); c = casse.get((i, j))
            if c == 1:
                L = [(0, .34), (.22, .40), (.40, .36), (.58, .52), (.80, .47), (1, .60)]; g([(0, 0), (1, 0)] + L[::-1], cell, t, z - .0010, (.005, .006)); g(L + [(1, 1), (0, 1)], cell, t, z, (-.004, -.005))
            elif c == 2:
                L = [(.46, 0), (.50, .20), (.68, .32), (.75, .48), (1, .62)]; g([(0, 0)] + L + [(1, 1), (0, 1)], cell, t, z, inc); g([(.46, 0), (1, 0), (1, .62), (.75, .48), (.68, .32), (.50, .20)], cell, t, z - .0032, (.012, -.008))
            else:
                g([(0, 0), (w, 0), (w, h), (0, h)], cell, t, z, inc)
    trou = lambda x, y: sum((np.abs(x - (i + .5) * T) < T * .5) & (np.abs(y - (j + .5) * T) < T * .5) for i, j in parti)
    q = nappe("lit", lambda x, y: -.0075 - .0050 * np.vectorize(lambda a, b: max(0, noise.noise(Vector((a * 22, b * 22, 3)))))(x, y) - .008 * trou(x, y), sorted(set(lignes(0, LX, .5)) | set(np.linspace(27 * T, 29 * T, 25)) | set(np.linspace(6 * T, 7 * T, 13))), sorted(set(lignes(0, LY, .5)) | set(np.linspace(15 * T, 17 * T, 25)) | set(np.linspace(22 * T, 23 * T, 13))), "platre_casse"); o.append(q)
    q = make("dessous", [(0, 0, -.12), (0, LY, -.12), (LX, LY, -.12), (LX, 0, -.12)], [(0, 1, 2, 3)], "platre_casse"); boxuv(q); o.append(q)
    return [Piece("ecole_sol", o, son="carrelage", note="carreaux de 25 cm ; creusés dans les allées ; quatre manquent")]


# ------------------------------------------------------------------ store room: where one hides
def mur_r(nom, M, L, H, graine, trous=(), ep=.12, br=(), fi=()):
    return paroi(nom, M, L, H, [(99, "chaux", 0.0, SIZE["chaux"])], br, trous, ep, graine, onde=.006, fissures=fi)


@objet((RX[0] - .15, RY[0] - .15, -.10), (.012, RY[1] + .15, RH + .16), (-.50, 4.05, 1.55), (-1.5, 5.6, 1.1), (-.6, 5.4, 2.2), angle=80, expo=.5)
def reserve_ecole():
    """Store room behind the board: five faces, each its own file, bare limewash and a cement floor."""
    a, b = RX; c, d = RY; W, D = b - a, d - c; P = []
    T = (PORTE_R[0] - c, 0, PORTE_R[1] - c, PORTE_R[2]); Me = Matrix(((0, 0, -1, b), (-1, 0, 0, d), (0, 1, 0, 0), (0, 0, 0, 1))); s = lambda y: d - y; t = (s(PORTE_R[1]), 0, s(PORTE_R[0]), PORTE_R[2])
    e = mur_r("mur", Me, D, RH, 81, [t], .01, fi=[fissure((t[0], t[3] + .01), (.10, 2.60), 501)]); e += jambage(M_TAB, PORTE_R[0], PORTE_R[1], PORTE_R[2], EPO, "ecole_haut"); P.append(Piece("reserve_mur_classe", e, son="plâtre", note="face réserve du mur du tableau, tableau de la porte compris"))
    P.append(Piece("reserve_mur_ouest", mur_r("mur", Matrix(((0, 0, 1, a), (1, 0, 0, c), (0, 1, 0, 0), (0, 0, 0, 1))), D, RH, 82, br=[breche(1.70, .50, .22, .26, 751)], fi=[fissure((1.62, .74), (1.05, 2.30), 502)]), son="plâtre"))
    P.append(Piece("reserve_mur_nord", mur_r("mur", Matrix(((1, 0, 0, a), (0, 0, -1, d), (0, 1, 0, 0), (0, 0, 0, 1))), W, RH, 83, br=[breche(.60, 2.30, .20, .16, 752)]), son="plâtre"))
    P.append(Piece("reserve_mur_sud", mur_r("mur", Matrix(((-1, 0, 0, b), (0, 0, 1, c), (0, 1, 0, 0), (0, 0, 0, 1))), W, RH, 84, fi=[fissure((.30, .10), (.62, 1.90), 503)]), son="plâtre"))
    P.append(Piece("reserve_plafond", paroi("plafond", Matrix(((1, 0, 0, a), (0, -1, 0, d), (0, 0, -1, RH), (0, 0, 0, 1))), W, D, [(9, "cuisine_plafond", 0, 2.0)], (), (), .15, 85, onde=.006), son="plâtre"))
    q = paroi("sol", Matrix(((1, 0, 0, a), (0, 1, 0, c), (0, 0, 1, 0), (0, 0, 0, 1))), W, D, [(9, "ciment_use", 0, SIZE["ciment_use"])], (), (), .09, 86, onde=.0025, fissures=[fissure((.35, .4), (1.2, 1.9), 504)])
    seuil = solide(lambda x, y, z: rbox(x, y, z, (-EPO / 2, (PORTE_R[0] + PORTE_R[1]) / 2, -.016), (EPO / 2 + .004, (PORTE_R[1] - PORTE_R[0]) / 2 - .005, .018), .004) + .006 * np.exp(-((y - 5.5) / .16) ** 2) * (z > -.02) + .0010 * bruit(x, y, z, 24), (-EPO - .01, PORTE_R[0] - .004, -.040), (.010, PORTE_R[1] + .004, .008), .0045, "pierre", 1400, "seuil"); P.append(Piece("reserve_sol", q + [seuil], son="ciment", note="seuil de pierre compris")); return P


# ------------------------------------------------------------------ doors
def cadre_porte(w, h, prof, m, chambranle=True):
    """Fixed frame of a door: opening w x h, centred, foot at y = 0; Z towards the side the leaf opens to, wall face at z = 0."""
    e = .042; o = [box((e, h, prof), (s * (w - e) / 2, h / 2, -prof / 2 + .002), m, bev=.003, wob=.0005) for s in (-1, 1)] + [box((w - 2 * e + .001, e, prof), (0, h - e / 2, -prof / 2 + .002), m, bev=.003, wob=.0005)]
    o += [box((.013, h - e, prof - .046), (s * (w / 2 - e - .0060), (h - e) / 2, -prof / 2 - .0210), m, bev=.002) for s in (-1, 1)] + [box((w - 2 * e - .025, .013, prof - .046), (0, h - e - .0060, -prof / 2 - .0210), m, bev=.002)]
    if chambranle:
        o += [box((.062, h + .056, .014), (s * (w / 2 + .024), (h + .056) / 2, .0070), m, bev=.0035, wob=.0006) for s in (-1, 1)] + [box((w - .015, .062, .0135), (0, h + .025, .0068), m, bev=.0035, wob=.0006)]
    return o


def bris(a, b, graine, mat="verre_vitre", ep=.003, reste=.62):
    """What is left of a broken pane, a x b, in its groove: teeth round the edge."""
    r = random.Random(graine); I = Vector((r.uniform(-.25, .25) * a, r.uniform(-.25, .25) * b)); B = [(-a / 2, -b / 2), (r.uniform(-.1, .1) * a, -b / 2), (a / 2, -b / 2), (a / 2, r.uniform(-.2, .1) * b), (a / 2, b / 2), (r.uniform(-.1, .2) * a, b / 2), (-a / 2, b / 2), (-a / 2, r.uniform(-.1, .2) * b)]; o = []; n = len(B); t = [r.uniform(.10, reste) for _ in B]
    for k in range(n):
        if r.random() < .16:
            continue
        p, q = Vector(B[k]), Vector(B[(k + 1) % n]); u, v = p.lerp(I, t[k]), q.lerp(I, t[(k + 1) % n] * r.uniform(.5, 1)); m = p.lerp(q, .5).lerp(I, max(t[k], t[(k + 1) % n]) * r.uniform(.9, 1.35)); o.append(plaque([[tuple(x) for x in (p, q, v, m, u)]], ep, .0004, mat, "bris"))
    return o


def paumelles(x, H, z, m, haut=(.24, .5, .82)):
    return [tour(arrondi([(0, -.045), (.0075, -.043), (.0075, .043), (0, .045)], .002, 2), m, 12, (x, H * k, z), (PI / 2, 0, 0)) for k in haut]


@objet((PORTE_CL[0] - .08, -EPS - .03, -.17), (PORTE_CL[1] + .08, .07, 2.20), (3.2, 2.3, 1.45), (1.2, 0, 1.05), (2.8, 3.0, 2.2), haut=True, expo=.5)
def porte_classe():
    """Blue door with a glazed top: one pane left out of four, the paint worn to the wood by small hands, low down."""
    x0, x1, h = PORTE_CL; w = x1 - x0; m = "bois_bleu"; F_ = Matrix(((-1, 0, 0, (x0 + x1) / 2), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                     # X: -x, Y: up, Z: into the room
    s = solide(lambda x, y, z: rbox(x, y, z, ((x0 + x1) / 2, -EPS / 2 - .012, -.075), (w / 2 - .001, EPS / 2 + .012, .076), .006) + .010 * np.exp(-((x - 1.2) / .19) ** 2) * (z > -.05) + .0012 * bruit(x, y, z, 22), (x0 - .004, -EPS - .03, -.16), (x1 + .004, .006, .008), .0055, "pierre", 2200, "seuil")
    P = [Piece("dormant_porte_classe", poser(cadre_porte(w, h, .12, m), M=F_) + [s] + jambage(F_SUD, x0 - PRX[0], x1 - PRX[0], h + .30, .18, "facade_chaux", y0=.15), son="bois", note="dormant, chambranle, seuil et marche")]
    lw, lh, ep = w - .084 - .006, h - .042 - .012, .038; mo = .096; o = []; z0 = -ep - .004; zc = z0 + ep / 2; B = lambda cx, cy, a, b, e=ep, z=0, **k: o.append(box((a, b, e), (cx, cy, zc + z), m, bev=k.get("bev", .0025), wob=.0005))
    for q in (-1, 1):
        B(q * (lw - mo) / 2, lh / 2, mo, lh)
    iw = lw - 2 * mo; Y = [0, .20, .86, .99, lh - .11, lh]
    for a, b in ((0, .20), (.86, .99), (lh - .11, lh)):
        B(0, (a + b) / 2, iw + .001, b - a, ep - .0006)
    k = 5                                                                      # matchboarding below
    for i in range(k):
        o.append(box((iw / k - .0025, .665, .016), (-iw / 2 + iw * (i + .5) / k, .53, zc), m, bev=.0028, wob=.0004))
    ga, gb = iw, lh - .11 - .99; cy = .99 + gb / 2; B(0, cy, .028, gb, ep - .010, bev=.005); B(0, cy, iw, .028, ep - .0104, bev=.005); a, b = (iw - .028) / 2, (gb - .028) / 2
    for i, u in enumerate((-1, 1)):
        for j, v in enumerate((-1, 1)):
            c = (u * (a + .028) / 2, cy + v * (b + .028) / 2, zc); o += poser([vitre(a + .004, b + .004, "verre_vitre", .003)] if (i, j) == (0, 1) else bris(a + .004, b + .004, 30 + i * 2 + j, reste=.5), c)
            for z in (-1, 1):
                q = cadre(a, b, arrondi([(0, .0040), (0, .0130), (.009, .0040)], .001, 1), m); poser(q, M=Tr(*c) @ (Matrix.Identity(4) if z > 0 else Ry_(PI))); o += q
    o += poser(bequille("fer_rouille", -1), M=Tr(lw / 2 - .048, 1.02, zc + ep / 2)) + poser(bequille("fer_rouille", 1), M=Tr(lw / 2 - .048, 1.02, zc - ep / 2) @ Ry_(PI)); hx = -lw / 2 - .0015
    poser(o, (0, .010, 0)); o += paumelles(hx, lh, .0035, "fer_rouille"); poser(o, M=F_); ax = F_ @ Vector((hx, 1.04, .0035))
    P.append(Piece("porte_classe", o, "ouvrant", tuple(ax), (0, 0, 1), 104, masse=21, son="bois", note="s'ouvre vers la classe ; trois carreaux cassés sur quatre", montre=.25, contact=("dormant_porte_classe",))); return P


@objet((-EPO - .01, PORTE_R[0] - .08, -.01), (.06, PORTE_R[1] + .08, 2.12), (2.4, 4.0, 1.45), (0, 5.5, 1.05), (2.2, 4.8, 2.2), haut=True, expo=.5)
def porte_reserve():
    """Louvred door of the store room: from inside one sees the classroom in slices."""
    y0, y1, h = PORTE_R; w = y1 - y0; m = "bois_bleu"; F_ = Matrix(((0, 0, 1, 0), (1, 0, 0, (y0 + y1) / 2), (0, 1, 0, 0), (0, 0, 0, 1))); P = [Piece("dormant_porte_reserve", poser(cadre_porte(w, h, .11, m), M=F_), son="bois")]
    lw, lh, ep = w - .084 - .006, h - .042 - .012, .034; mo = .074; zc = -.004 - ep / 2; o = [box((mo, lh, ep), (s * (lw - mo) / 2, lh / 2, zc), m, bev=.0025, wob=.0006) for s in (-1, 1)]; iw = lw - 2 * mo
    for a, b in ((0, .14), (.92, 1.02), (lh - .09, lh)):
        o.append(box((iw + .001, b - a, ep - .0006), (0, (a + b) / 2, zc), m, bev=.0022, wob=.0005))
    r = random.Random(88)
    for a, b, n in ((.14, .92, 18), (1.02, lh - .09, 21)):
        for i in range(n):
            if (a > 1, i) in ((True, 13), (False, 4)):                          # two slats gone: the best places to look through
                continue
            t = r.gauss(0, .02) + (.35 if (a > 1, i) == (True, 12) else 0); o.append(box((iw + .010, .046, .0065), (0, a + (b - a) * (i + .5) / n, zc), m, (.92 + t, 0, r.gauss(0, .002)), .0016, 1))
    c = tour(arrondi([(0, 0), (.019, 0), (.019, .003), (.009, .006), (.009, .020), (.016, .028), (.018, .038), (.012, .046), (0, .047)], [0, .001, .001, .003, .003, .005, .006, .004, 0], 2), "porcelaine", 20); o += poser([c], M=Tr(lw / 2 - .038, .97, zc + ep / 2)); hx = -lw / 2 - .0015
    o += poser([box((.034, .010, .010), (0, 0, 0), "fer_rouille", bev=.003), tour(arrondi([(0, 0), (.009, .001), (.009, .006), (0, .008)], .002, 2), "fer_rouille", 12)], M=Tr(lw / 2 - .040, 1.10, zc - ep / 2 - .008))
    poser(o, (0, .010, 0)); o += paumelles(hx, lh, .0035, "fer_rouille"); poser(o, M=F_); ax = F_ @ Vector((hx, 1.0, .0035))
    P.append(Piece("porte_reserve", o, "ouvrant", tuple(ax), (0, 0, 1), -98, masse=11, son="bois", note="cachette : persiennes, deux lames manquent, on voit la classe de l'intérieur ; loquet côté réserve", montre=.3, contact=("dormant_porte_reserve",))); return P


# ------------------------------------------------------------------ windows
def croisee(nom, M, W, H, casse, etages=3, bar=True, gonfle=0.0, appui_=True):
    """Two casements, etages panes each. M: X along the wall, Y up, centred on the opening, Z into the room, z = 0 on the inner face. casse: {(leaf, storey): seed, or None when nothing is left}."""
    m = "bois_bleu"; r = random.Random(sum(map(ord, nom))); zd = -.105; pr = arrondi([(0, .026), (0, -.022), (.044, -.022), (.044, .026), (.030, .031), (.012, .031), (0, .026)], [0, .002, .001, .003, .003, .003, 0], 2)[::-1]
    o = poser(cadre(W - .092, H - .092, pr, m, "dormant"), (0, 0, zd))
    if appui_:
        o += [box((W + .05, .030, .165), (0, -H / 2 - .006, -.028), "granito_coule", bev=.005), box((W - .004, .034, .20), (0, -H / 2 + .0050, -.205), "granito_coule", (-.10, 0, 0), .004)]
    if bar:
        o += [tube([(-W / 2 + .06 + (W - .12) * i / 9, -H / 2 - .004, -.235), (-W / 2 + .06 + (W - .12) * i / 9 + r.gauss(0, .003), r.uniform(-.2, .2), -.235 + r.gauss(0, .003)), (-W / 2 + .06 + (W - .12) * i / 9, H / 2 + .004, -.235)], .0075, "fer_rouille", 8) for i in range(10)] + [box((W + .008, .030, .006), (0, H * k, -.2255), "fer_rouille", bev=.0012) for k in (-.32, .32)]
    P = [Piece(nom, poser(o, M=M), son="bois", note="dormant, appui" + (" et grille" if bar else ""))]; lw, lh = (W - .092) / 2 - .003, H - .098; g = .044; prf = arrondi([(-g, -.014), (-g, .006), (-.038, .012), (-.030, .013), (-.024, .018), (-.002, .018), (0, .014), (0, -.014), (-g, -.014)], [0, .001, .002, .002, .003, .002, .002, .001, 0], 2)
    for f, s in enumerate((-1, 1)):
        k = cadre(lw, lh, prf, m, "battant"); ih = lh - 2 * g; ph = (ih - (etages - 1) * .020) / etages
        for e in range(1, etages):
            k.append(box((lw - 2 * g + .002, .020, .020), (0, -ih / 2 + e * (ph + .020) - .010, .001), m, bev=.0035, wob=.0005))
        for e in range(etages):
            c = (0, -ih / 2 + ph / 2 + e * (ph + .020), -.004); d = casse.get((f, e), 0)
            if d == 0:
                k += poser([vitre(lw - 2 * g + .008, ph + .008, "verre_vitre", .003)], c)
            elif d:
                k += poser(bris(lw - 2 * g + .008, ph + .008, d), c)
        k += paumelles(s * (lw / 2 + .001), lh, .0205, "fer_rouille", (-.34, .34))
        if f == 0:                                                             # the bolt that locks both leaves
            k += [box((.034, lh, .010), (lw / 2 + .001, 0, .0225), m, bev=.003), tube([(lw / 2 - .001, -lh / 2 + .02, .0330), (lw / 2 - .001, lh / 2 - .02, .0330)], .0052, "fer_rouille", 8), box((.030, .058, .010), (lw / 2 - .001, -.08, .0330), "fer_rouille", bev=.002), tube(spline([(lw / 2, -.08, .037), (lw / 2 + .004, -.082, .053), (lw / 2 + .018, -.105, .060), (lw / 2 + .026, -.145, .059)], 5), [.0058] * 6 + [.0052] * 5 + [.0060] * 4 + [.0072], "fer_rouille", 10)] + [box((.028, .012, .010), (lw / 2 - .001, z * lh, .0320), "fer_rouille", bev=.002) for z in (-.44, -.24, .20, .44)]
        G = M @ Tr(s * (lw / 2 + .0015), 0, zd + .010); ax = M @ Vector((s * (lw + .0025), 0, zd + .0305)); up = (M.to_3x3() @ Vector((0, 1, 0))); sg = -1 if s < 0 else 1
        P.append(Piece(nom + ("_g" if f == 0 else "_d"), poser(k, M=G), "ouvrant", tuple(ax), tuple(up), sg * 95, masse=6, son="bois", note="battant, s'ouvre vers la classe", contact=(nom, nom + "_g", nom + "_d")))
    return P


def fen_n(i, casse):
    a, b = FEN_N[i]; return croisee("fenetre_ecole_%d" % (i + 1), Matrix(((1, 0, 0, (a + b) / 2), (0, 0, -1, LY), (0, 1, 0, (ZN[0] + ZN[1]) / 2), (0, 0, 0, 1))), b - a, ZN[1] - ZN[0], casse)


def lim_n(i):
    a, b = FEN_N[i]; return (a - .04, LY - .07, ZN[0] - .05), (b + .04, LY + EPN + .02, ZN[1] + .02)


@objet(*lim_n(0), (2.9, 3.9, 1.65), (1.75, LY, 1.82), (3.2, 4.4, 2.5), expo=.7)
def fenetre_ecole_1():
    return fen_n(0, {(1, 0): 11, (0, 2): None})


@objet(*lim_n(1), (3.2, 3.9, 1.65), (4.30, LY, 1.82), (5.4, 4.4, 2.5), expo=.7)
def fenetre_ecole_2():
    return fen_n(1, {(0, 0): None, (0, 1): 12, (1, 2): 13})


@objet(*lim_n(2), (5.6, 3.9, 1.65), (6.85, LY, 1.82), (5.4, 4.4, 2.5), expo=.7)
def fenetre_ecole_3():
    return fen_n(2, {(0, 0): 14, (0, 1): None, (0, 2): 15, (1, 1): 16})


@objet((FEN_S[0][0] - .04, -EPS - .03, ZS[0] - .05), (FEN_S[1][1] + .04, .07, ZS[1] + .02), (4.9, 3.6, 1.85), (5.05, 0, 1.90), (3.4, 3.0, 2.6), angle=62, expo=.6)
def fenetres_preau():
    P = []
    for i, ((a, b), c) in enumerate(zip(FEN_S, ({(1, 1): 21}, {(0, 0): 22, (0, 1): None}))):
        P += croisee("fenetre_preau_%d" % (i + 1), Matrix(((-1, 0, 0, (a + b) / 2), (0, 0, 1, 0), (0, 1, 0, (ZS[0] + ZS[1]) / 2), (0, 0, 0, 1))), b - a, ZS[1] - ZS[0], c, 2)
    return P


# ------------------------------------------------------------------ outside: front, gables, covered playground
def zc(x, y):
    """Ground of the yard: falls a little towards the gate, hollowed by the games and by the rain from the roof."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.vectorize(lambda a, c: noise.noise(Vector((a * .55, c * .55, 9.0))) * .030 + noise.noise(Vector((a * 2.3, c * 2.3, 2.0))) * .010)(x, y)
    return ZCO + .012 * (y + 3.4) + b - .035 * np.exp(-((y + 3.72) / .16) ** 2) * (x > PRX[0] - .3) * (x < PRX[1] + .3) - .05 * np.exp(-((x - 5.0) / 1.3) ** 2 - ((y + 8.6) / 1.6) ** 2)


@objet((PRX[0] - .03, -EPS - .06, -.32), (PRX[1] + .03, -EPS + .20, HF + .10), (3.2, -10.5, 1.6), (4.3, -.3, 1.85), (1.0, -8.5, 4.2), angle=56, expo=.6)
def ecole_facade():
    """The front: limewash over a blue dado, the name in blue paint above the roof of the playground, rust weeping from the coping."""
    s = lambda x: x - PRX[0]; z = .30; T = [(s(PORTE_CL[0]), .15 - .005, s(PORTE_CL[1]), PORTE_CL[2] + z)] + [(s(a), ZS[0] + z, s(b), ZS[1] + z) for a, b in FEN_S]
    o = paroi("mur", F_SUD, PRX[1] - PRX[0], HF + z, ZON_F, [breche(2.62, .62, .30, .24, 761), breche(5.30, 2.10, .22, .30, 762), breche(8.12, 3.92, .30, .22, 763), breche(8.30, .74, .20, .34, 764), breche(.42, 4.02, .26, .20, 765)], T, .15, 76, onde=.008, du=.41, fissures=[fissure((T[1][2] + .01, T[1][1]), (5.16, 1.86), 451, .0036), fissure((T[2][2] + .01, T[2][3]), (8.36, 3.80), 452, .0040), fissure((T[0][2] + .01, T[0][3]), (2.60, 4.30), 453, .0034), fissure((T[2][0] - .01, T[2][3]), (5.60, 4.32), 454, .0032), fissure((2.80, .80), (3.10, 1.66), 455)])
    c = [(PRX[0] - .03 + (PRX[1] - PRX[0] + .06) * i / 30, -EPS - .035 + .004 * noise.noise(Vector((i * .7, 1, 1)))) for i in range(31)] + [(PRX[1] + .03, -EPS + .19), (PRX[0] - .03, -EPS + .19)]; q = plaque([c], .070, .008, "beton_coffre"); q.data.transform(Tr(0, 0, HF + .035)); boxuv(q); o.append(q)
    x0, y0, w, h = POCHOIR_E["nom"]; L = 4.3; cx, cz_ = 4.34, 3.60; o.append(calque((x0 + 4, y0 + 4, w - 8, h - 8), L, L * h / w, lambda a, b: (cx + a, -EPS - .0135, cz_ + b), "pochoir_ecole", 2048, 30, 8))
    x0, y0, w, h = POCHOIR_E["tailles"]; o.append(calque((x0, y0, w, h), .3125, 1.5, lambda a, b: (2.16 + a, -EPS - .0125, ZP + 1.65 + b), "pochoir_ecole", 2048, 4, 14))
    return [Piece("ecole_facade", o, son="ciment", note="nom de l'école au-dessus du préau ; à droite de la porte, les tailles des enfants : une marque à 2,31 m porte le nom de Ghriba")]


@objet((PRX[0] - .06, -EPS - .02, 1.70), (PRX[1] + .06, LY + .32, HF + .02), (16.5, -9.5, 2.6), (8.9, 2.2, 3.0), (14.0, -7.0, 4.6), angle=40, expo=.6, fond=("ecole_facade",))
def pignons_ecole():
    """The two gables and the flat roof, seen over the wall of the yard."""
    L = LY + .30 + EPS; H = HF - 1.75; o = []
    for x, d, g in ((PRX[0], -1, 91), (PRX[1], 1, 92)):
        M = Matrix(((0, 0, d, x), (d, 0, 0, -EPS if d > 0 else LY + .30), (0, 1, 0, 1.75), (0, 0, 0, 1))); o += paroi("mur", M, L, H, [(99, "facade_chaux", .0, 2.0)], [breche(2.4 + g % 2, 1.5, .4, .3, 770 + g)], (), .14, g, onde=.008, pas=.36)
    q = make("toit", [(PRX[0] + .1, -EPS + .1, HF - .42), (PRX[1] - .1, -EPS + .1, HF - .42), (PRX[1] - .1, LY + .30, HF - .42), (PRX[0] + .1, LY + .30, HF - .42)], [(0, 1, 2, 3)], "beton_coffre"); boxuv(q); o.append(q)
    return [Piece("pignons_ecole", o, son="ciment", note="vus de la cour seulement")]


@objet((PRX[0] - .02, PRY[0] - .06, ZP - .32), (PRX[1] + .02, PRY[1] + .02, ZP + .03), (8.4, -5.6, 1.5), (5.4, -1.9, -.15), (2.2, -4.6, 2.2), angle=56, expo=.6)
def preau_sol():
    """Cement slab of the covered playground, cracked, with a hopscotch in chalk: over the last squares, where heaven should be, a child wrote 'the door'."""
    W, D = PRX[1] - PRX[0], PRY[1] - PRY[0]; M = Tr(PRX[0], PRY[0], ZP); o = paroi("dalle", M, W, D, [(9, "cour_dalle", 0, SIZE["cour_dalle"])], [breche(8.75, .28, .22, .16, 781, .022, 1.0), breche(.62, 1.30, .20, .14, 782)], (), .17, 93, onde=.004, fond="moellons", epais=.020, fissures=[fissure((8.55, .42), (6.30, 1.90), 461, .0040), fissure((.80, 1.38), (2.20, 2.95), 462, .0036), fissure((.60, 1.14), (1.10, .05), 463, .0034), fissure((4.10, .05), (4.62, 1.72), 464, .0036)], tranche="ciment_use")
    x0, y0, w, h = POCHOIR_E["marelle"]; k = 2.55 / h; o.append(calque((x0, y0, w, h), 2.55 * w / h, 2.55, lambda a, b: (6.55 + b, -1.95 - a, ZP + .0070), "pochoir_ecole", 2048, 8, 18))
    return [Piece("preau_sol", o, son="ciment", note="marelle à la craie comprise (découpée par l'alpha)")]


def pente(y):
    """Underside of the roof of the playground."""
    return 2.86 + (y + EPS) * .125


@objet((PRX[0] - .05, PRY[0] - .06, ZP - .04), (PRX[1] + .05, PRY[1] + .03, 2.90), (11.4, -7.8, 1.4), (4.6, -2.6, 1.35), (1.4, -6.0, 3.0), angle=48, expo=.6)
def preau_poteaux():
    """Five steel tubes on their feet, a beam, rafters let into the wall."""
    m = "tole_bleue"; o = []; y = PRY[0] + .16; X = [PRX[0] + .22 + (PRX[1] - PRX[0] - .44) * i / 4 for i in range(5)]; zt = pente(y) - .145
    for i, x in enumerate(X):
        o += [tube([(x, y, ZP + .004), (x, y, ZP + .5), (x + (.012 if i == 3 else 0), y - (.02 if i == 3 else 0), ZP + 1.0), (x, y, zt - .01)], .0375, m, 18), tour(arrondi([(0, 0), (.085, 0), (.085, .010), (.043, .012), (.041, .030), (.037, .034)], [0, .001, .002, .003, .002, 0], 2), "fer_rouille", 24, (x, y, ZP - .001)), box((.13, .13, .008), (x, y, zt - .006), "fer_rouille", bev=.0015)]
        for a in range(4):
            o += vis((x + .062 * math.cos(a * PI / 2 + .78), y + .062 * math.sin(a * PI / 2 + .78), ZP + .0095), (0, 0, 1), .0070, "fer_rouille", a)
    o += [box((PRX[1] - PRX[0] - .02, .055, .11), ((PRX[0] + PRX[1]) / 2, y, zt + .053), "fer_rouille", bev=.003)]
    for i in range(10):                                                        # rafters
        x = PRX[0] + .14 + (PRX[1] - PRX[0] - .28) * i / 9; a, b = Vector((x, PRY[0] - .02, pente(PRY[0] - .02) - .025)), Vector((x, PRY[1] + .02, pente(PRY[1] + .02) - .025)); q = rondin(tuple(a - Vector((0, 0, .002))), tuple(b), .036, .033, 40 + i, "bois_gris", 8, 12, .06, 1); o.append(q)
    for j in range(4):
        yy = PRY[0] + .10 + j * .93; o.append(box((PRX[1] - PRX[0], .055, .030), ((PRX[0] + PRX[1]) / 2, yy, pente(yy) + .024), "bois_gris", (math.atan(.125), 0, 0), .003))
    return [Piece("preau_poteaux", o, son="métal", note="poteaux, poutre, chevrons")]


def tole(x, l, y0, y1, graine, mat, dz=0.0, corne=0.0, use=None):
    """One corrugated sheet laid on the slope; corne: how much its lower corner has been bent up by the wind."""
    r = random.Random(graine); n = int(l / .076); m = n * 6; V, U = [], []; ny = 9; a0 = r.uniform(0, 1); inc = r.gauss(0, .004)
    for j in range(ny):
        for i in range(m + 1):
            u, v = i / m, j / (ny - 1); X = x + u * l; Y = y0 + (y1 - y0) * v; z = pente(Y) + .049 + dz + .0088 * math.sin(u * n * 2 * PI) + inc * u + .004 * noise.noise(Vector((u * 2 + graine, v * 3, 1))) + corne * max(0, u - .35) ** 2 * max(0, .6 - v) ** 2 * 4; V.append((X, Y, z)); U.append((X * 1.18 + a0, Y + a0 * 3))
    F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(ny - 1) for i in range(m)]; T = SIZE[mat]; o = maille("tole", V, F, [mat], [0] * len(F), [[(U[k][0] / T, U[k][1] / T) for k in f] for f in F]); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness, q.offset = .0011, 1; apply(o); return lisser(o, 50)


@objet((PRX[0] - .16, PRY[0] - .32, 2.35), (PRX[1] + .16, PRY[1] + .06, 3.18), (11.8, -8.6, 3.5), (4.6, -2.0, 2.66), (1.6, -7.2, 4.8), angle=44, expo=.6)
def preau_toit():
    """Corrugated sheets, two of them gone rusty, one torn off: the moon comes through onto the hopscotch."""
    o = []; L = PRX[1] - PRX[0] + .16; l = .875; n = 11
    for i in range(n):
        x = PRX[0] - .10 + i * (L - l + .02) / (n - 1)
        if i == 8:
            continue
        o.append(tole(x, l, PRY[0] - .22, PRY[1] + .02, 50 + i, "fer_rouille" if i in (2, 7) else "zinc_galva", .0012 * (i % 2) + .001, .55 if i == 9 else .0))
        for j in range(4):
            yy = PRY[0] + .10 + j * .93
            for k in (.10, .50, .88):
                if (i * 7 + j * 3 + int(k * 10)) % 9:
                    xx = x + round(k * l / .076 - .25) * .076 + .019; o += poser([tour(arrondi([(.0100, 0), (.0100, .0015), (.0045, .0030), (.0045, .0060), (0, .0070)], .0008, 1), "fer_rouille", 8)], (xx, yy, pente(yy) + .0592))
    q = make("bavette", [(PRX[0] - .06, PRY[1] - .10, pente(PRY[1] - .1) + .066), (PRX[1] + .06, PRY[1] - .10, pente(PRY[1] - .1) + .066), (PRX[1] + .06, PRY[1] - .004, pente(PRY[1]) + .100), (PRX[0] - .06, PRY[1] - .004, pente(PRY[1]) + .100), (PRX[1] + .06, PRY[1] - .004, pente(PRY[1]) + .20), (PRX[0] - .06, PRY[1] - .004, pente(PRY[1]) + .20)], [(0, 1, 2, 3), (3, 2, 4, 5)], "zinc_galva"); boxuv(q); o.append(q)
    return [Piece("preau_toit", o, son="métal", note="une tôle manque au-dessus de la marelle (x de 6,4 à 7,3) : le clair de lune passe ; le coin de la suivante est relevé, elle peut battre au vent")]


# ------------------------------------------------------------------ yard
@objet((CX[0] - .3, CY[0] - 4.2, -1.1), (CX[1] + .3, CY[1] + .02, .10), (11.0, -12.2, 2.2), (3.6, -6.2, -.3), (1.5, -12.0, 5.0), angle=62, expo=.6)
def cour_ecole_sol():
    """Beaten earth, stones, the gutter dug by the roof; the lane in front of the gate."""
    X = lignes(CX[0] - .3, CX[1] + .3, .10, (PRX[0] + .05, PRX[1] - .05)); Y = lignes(CY[0] - 4.2, CY[1], .10, (PRY[0] + .05,)); g = lambda x, y: not (PRX[0] + .05 < x < PRX[1] - .05 and y > PRY[0] + .05)
    return [Piece("cour_ecole_sol", [nappe("terre", zc, X, Y, "cour_terre", g, 16000)], son="terre", note="continue 4 m devant le portail")]


def chaperon(a, b, z, l, graine, mat="ciment_use"):
    """Rounded cement coping from a to b (plan points)."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); t = (b - a).normalized(); m = Vector((-t.y, t.x, 0)); L = (b - a).length; n = int(L / .16); pr = [(-l, -.05), (-l, .015), (-l * .6, .062), (0, .082), (l * .6, .062), (l, .015), (l, -.05)]; r = random.Random(graine); V = []
    for i in range(n + 1):
        h = .02 * noise.noise(Vector((i * .21, graine, 0))); k = .030 * max(0, noise.noise(Vector((i * .5, graine, 5))) - .25)
        for x, y in pr:
            V.append(tuple(a + t * L * i / n + m * (x * (1 - k * 4) + r.gauss(0, .002)) + Vector((0, 0, z + y * (1 - k * 6) + h + r.gauss(0, .002)))))
    k = len(pr); q = make("chaperon", V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)] + [tuple(range(k)), tuple(range(n * k, (n + 1) * k))[::-1]], mat, True)
    if q.data.polygons[2].normal.z < 0:
        q.data.flip_normals()
    boxuv(q); return lisser(q, 50)


def mur_cour_e(nom, M, L, graine, a, b, tris, trous=(), H=2.05):
    c = [(0, -.35), (L, -.35), (L, H), (0, H)]; return mur_nu(nom, M, c, .34, tris, "moellons_cour", .045, graine, .085)


@objet((CX[0] - .36, CY[0] - .3, -.90), (CX[0] + .12, CY[1] + .36, 2.0), (1.6, -9.6, 1.5), (-4.0, -6.6, .65), (-.6, -11, 3.4), angle=60, expo=.6)
def mur_ecole_ouest():
    M = Matrix(((0, 0, 1, CX[0]), (1, 0, 0, CY[0]), (0, 1, 0, -.30), (0, 0, 0, 1))); L = CY[1] - CY[0]; return [Piece("mur_ecole_ouest", mur_cour_e("mur", M, L, 101, 0, 0, 7000) + [chaperon((CX[0] - .16, CY[0] - .2), (CX[0] - .16, CY[1] + .3), 1.76, .21, 1)], son="pierre")]


@objet((CX[1] - .12, CY[0] - .3, -.90), (CX[1] + .36, CY[1] + .36, 2.0), (7.6, -9.6, 1.5), (13.0, -6.6, .65), (9.6, -11, 3.4), angle=60, expo=.6)
def mur_ecole_est():
    M = Matrix(((0, 0, -1, CX[1]), (-1, 0, 0, CY[1]), (0, 1, 0, -.30), (0, 0, 0, 1))); L = CY[1] - CY[0]; return [Piece("mur_ecole_est", mur_cour_e("mur", M, L, 102, 0, 0, 7000) + [chaperon((CX[1] + .16, CY[0] - .2), (CX[1] + .16, CY[1] + .3), 1.76, .21, 2)], son="pierre")]


@objet((CX[0] - .36, -.62, -.90), (CX[1] + .36, .06, 2.0), (10.8, -6.4, 1.4), (11.0, -.3, .65), (12.0, -5.0, 3.2), angle=48, expo=.6, fond=("ecole_facade", "mur_ecole_est"))
def mur_ecole_nord():
    """Two stubs that join the front to the side walls."""
    o = []
    for a, b, g in ((CX[0], PRX[0] + .02, 103), (PRX[1] - .02, CX[1], 104)):
        M = Matrix(((1, 0, 0, a), (0, 0, -1, -.32), (0, 1, 0, -.30), (0, 0, 0, 1))); o += mur_cour_e("mur", M, b - a, g, 0, 0, 2600) + [chaperon((a - .02, -.16), (b, -.16), 1.76, .21, g)]
    return [Piece("mur_ecole_nord", o, son="pierre")]


@objet((CX[0] - .36, CY[0] - .40, -.95), (CX[1] + .36, CY[0] + .14, 2.6), (5.0, -7.2, 1.5), (5.0, -14.0, .75), (2.6, -8.0, 3.4), angle=66, expo=.6, fond=("mur_ecole_est", "mur_ecole_ouest"))
def mur_ecole_sud():
    """Wall of the lane, with the two pillars of the gate."""
    o = []
    for a, b, g in ((CX[0], GATE[0] - .30, 105), (GATE[1] + .30, CX[1], 106)):
        M = Matrix(((-1, 0, 0, b), (0, 0, 1, CY[0]), (0, 1, 0, -.42), (0, 0, 0, 1))); o += mur_cour_e("mur", M, b - a, g, 0, 0, 4200) + [chaperon((a, CY[0] - .16), (b, CY[0] - .16), 1.64, .21, g)]
    for x, g in ((GATE[0] - .21, 7), (GATE[1] + .21, 8)):
        o.append(solide(lambda X, Y, Z, x=x, g=g: rbox(X, Y, Z, (x, CY[0] - .16, .70), (.20, .20, 1.45), .012) + .003 * bruit(X + g, Y, Z, 6) + .0010 * bruit(X, Y, Z + g, 40) + .03 * np.clip(bruit(X + g, Y, Z * .5, 6) - .34, 0, 1), (x - .23, CY[0] - .40, -.78), (x + .23, CY[0] + .08, 2.18), .020, "facade_chaux", 2200, "pilier"))
        o.append(solide(lambda X, Y, Z, x=x, g=g: np.maximum(rbox(X, Y, Z, (x, CY[0] - .16, 2.20), (.245, .245, .075), .012), (np.maximum(np.abs(X - x), np.abs(Y - CY[0] + .16)) * .35 + (Z - 2.30)) * .9) + .0016 * bruit(X + g, Y, Z, 20), (x - .27, CY[0] - .43, 2.10), (x + .27, CY[0] + .11, 2.32), .014, "ciment_use", 900, "chapeau"))
    return [Piece("mur_ecole_sud", o, son="pierre", note="piliers du portail compris")]


@objet((GATE[0] - .04, CY[0] - .36, -.52), (GATE[1] + .04, CY[0] + .46, 1.95), (6.6, -10.2, 1.4), (5.0, -14.1, .72), (3.4, -10.4, 3.0), angle=44, expo=.6, fond=("mur_ecole_sud",))
def portail_ecole():
    """Two leaves of blue tube and sheet; the left one no longer shuts, a chain hangs from the other."""
    m = "tole_bleue"; P = []; w = (GATE[1] - GATE[0]) / 2 - .015; h = 2.05; zb = -.36
    for s, n in ((-1, "g"), (1, "d")):
        o = []; B = lambda a, b, r=.021, mat=m: o.append(tube([(a[0], 0, a[1]), ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (b[0], 0, b[1])], r, mat, 12))
        B((.03, .02), (.03, h)); B((w - .03, .02), (w - .03, h - .10)); B((.03, .04), (w - .03, .04)); B((.03, .92), (w - .03, .92)); o.append(tube(spline([(.03, 0, h - .02), (w * .4, 0, h + .02), (w * .75, 0, h - .05), (w - .03, 0, h - .12)], 6), .021, m, 12))
        q = nappe("tole", lambda x, y: .004 * np.sin(x * 6 + s) * np.sin(y * 5) + .010 * np.exp(-((x - .7) / .12) ** 2 - ((y - .35) / .14) ** 2) * (s > 0), np.linspace(.04, w - .04, 15), np.linspace(.05, .91, 10), m); q.modifiers.new("s", "SOLIDIFY").thickness = .0016; apply(q); o += poser([lisser(q, 60)], M=Matrix(((1, 0, 0, 0), (0, 0, -1, -.002), (0, 1, 0, 0), (0, 0, 0, 1))))
        for i in range(1, 9):
            x = .03 + (w - .06) * i / 9; top = h - .02 + .03 * math.sin(x / w * 2.4) - .14 * (x / w) ** 3; o.append(tube([(x, 0, .92), (x, 0, top - .02), (x, 0, top + .075), (x, 0, top + .11)], [.0085, .0085, .0085, .0010], m, 8))
        for z in (.22, 1.72):                                                  # hinge pins, let into the pillars
            o += [tour(arrondi([(0, -.03), (.0155, -.028), (.0155, .028), (0, .03)], .003, 2), "fer_rouille", 14, (0, 0, z)), box((.030, .014, .030), (.014, 0, z), "fer_rouille", bev=.002)]
        fx = Vector((GATE[0] + .012 if s < 0 else GATE[1] - .012, CY[0] - .16, zb)); G = Tr(*fx) @ (Matrix.Identity(4) if s < 0 else Matrix.Diagonal((-1, 1, 1, 1)))
        if s > 0:                                                              # the chain, open, with its lock
            c = [(w - .035 + .030 * math.cos(a), -.030 * math.sin(a), 1.02) for a in np.linspace(-.3, 2.6, 9)] + [(w - .06, -.040, .99), (w - .062, -.042, .93), (w - .060, -.042, .84), (w - .064, -.041, .74)]; o += maillons([Vector(p) for p in spline(c, 4)], .0042, .030, "fer_rouille")
        poser(o, M=G)
        if s > 0:
            for q in o:
                q.data.flip_normals()
        if s < 0:                                                              # stands ajar: the player comes in through the gap
            poser(o, M=Tr(*fx) @ Rz_(math.radians(24)) @ Tr(*(-fx)))
        P.append(Piece("portail_ecole_" + n, o, "ouvrant", tuple(fx), (0, 0, 1), 62 if s < 0 else -88, masse=46, son="métal", note="s'ouvre vers la cour ; livré entrouvert de 24°" if s < 0 else "s'ouvre vers la cour ; une chaîne ouverte pend au montant", montre=0, contact=("mur_ecole_sud", "portail_ecole_g", "portail_ecole_d")))
    return P


MAT = (10.6, -6.4)


@objet((MAT[0] - .45, MAT[1] - .45, -.75), (MAT[0] + .45, MAT[1] + .45, 7.75), (4.6, -12.8, 1.7), (MAT[0], MAT[1], 3.4), (7.0, -10.5, 5.0), haut=True, angle=46, expo=.6)
def mat_drapeau():
    """Flagpole, no flag. The halyard still slaps the tube when the wind gets up."""
    x, y = MAT; z = float(zc(x, y)); o = [solide(lambda X, Y, Z: rbox(X, Y, Z, (x, y, z + .04), (.34, .34, .16), .016) + .004 * bruit(X, Y, Z, 7) + .0012 * bruit(X, Y, Z, 40) + .05 * np.clip(bruit(X, Y, Z, 5) - .30, 0, 1), (x - .38, y - .38, z - .14), (x + .38, y + .38, z + .23), .016, "ciment_use", 1800, "socle")]; b = z + .19
    o += [tube([(x, y, b), (x, y, b + 2.4), (x + .004, y, b + 2.41)], .038, "zinc_galva", 20), tour([(.0385, -.03), (.046, -.028), (.046, .028), (.031, .034)], "zinc_galva", 20, (x + .002, y, b + 2.41)), tube([(x + .003, y, b + 2.40), (x + .02, y, b + 5.0), (x + .05, y + .004, b + 7.18)], [.031, .030, .029], "zinc_galva", 18), tour(arrondi([(0, 0), (.036, 0), (.036, .008), (.020, .014), (.030, .034), (.030, .052), (.018, .072), (0, .076)], [0, .002, .002, .004, .010, .010, .010, 0], 3), "laiton", 22, (x + .05, y + .004, b + 7.175))]
    t = Vector((x + .049, y + .004, b + 7.08)); o += [box((.060, .012, .036), tuple(t + Vector((-.050, 0, 0))), "fer_rouille", bev=.003)] + poser([tour(arrondi([(0, -.005), (.021, -.005), (.0165, 0), (.021, .005), (0, .005)], .001, 1), "laiton", 18)], tuple(t + Vector((-.084, 0, 0))), M=None) if 0 else [box((.075, .012, .030), tuple(t + Vector((-.055, 0, 0))), "fer_rouille", bev=.003)]
    c = Vector((x - .038, y, b + 1.15)); o += [box((.014, .022, .150), tuple(c + Vector((-.010, 0, 0))), "fer_rouille", (0, 0, 0), .004), tube(spline([(c.x - .012, y, c.z - .09), (c.x - .030, y, c.z - .078), (c.x - .034, y, c.z), (c.x - .030, y, c.z + .078), (c.x - .012, y, c.z + .09)], 4), .006, "fer_rouille", 8)]; P = [Piece("mat_drapeau", o, son="métal", note="sans drapeau")]
    h = t + Vector((-.088, 0, -.006)); d = []                                    # halyard: two strands and the turns on the cleat
    for s, f in ((-1, .10), (1, .16)):
        A = Vector((h.x, h.y + s * .010, h.z)); D = Vector((c.x - .034, c.y + s * .012, c.z + .06)); d.append(tube([tuple(A.lerp(D, k) + Vector((-f * math.sin(k * PI) * .6, s * f * math.sin(k * PI) * .4, 0))) for k in np.linspace(0, 1, 40)], .0032, "corde_alfa", 6))
    d.append(tube(spline([(c.x - .042 - .004 * math.sin(i * 1.1), y + .020 * math.sin(i * 1.57), c.z + .066 * math.cos(i * .785 * 2)) for i in range(16)], 4), .0032, "corde_alfa", 6)); d.append(tube([(h.x + .011 * math.cos(a) * .3, h.y + .010 * math.cos(a), h.z + .010 * math.sin(a)) for a in np.linspace(0, PI, 8)], .0032, "corde_alfa", 6)); d.append(tube(spline([(c.x - .040, y, c.z - .06), (c.x - .055, y + .03, c.z - .28), (c.x - .040, y + .05, c.z - .55), (c.x - .02, y + .10, c.z - .75)], 6), .0032, "corde_alfa", 6))
    P.append(Piece("drisse", d, "libre", tuple(h), masse=.3, son="métal", note="corde du mât ; la faire battre contre le tube quand le vent se lève", contact=("mat_drapeau",))); return P


CLO = (.12, PRY[0] + .16)


@objet((CLO[0] - .30, CLO[1] - .40, 1.20), (CLO[0] + .35, CLO[1] + .06, 2.48), (1.5, -5.4, 1.65), (CLO[0], CLO[1] - .16, 1.98), (-.9, -5.2, 2.6), haut=True, angle=30, expo=.6, fond=("preau_poteaux",))
def cloche_ecole():
    """Bronze bell of the school on its bracket, first post on the left; the chain ends in a wooden pear at a child's height."""
    x, y = CLO[0] - .12 + .0, CLO[1]; x = PRX[0] + .22; zb = 2.18; o = [box((.10, .012, .16), (x, y - .043, zb), "fer_rouille", bev=.003), tube(spline([(x, y - .045, zb + .055), (x, y - .15, zb + .085), (x, y - .27, zb + .060)], 6), .010, "fer_rouille", 10), tube(spline([(x, y - .045, zb - .055), (x, y - .12, zb - .030), (x, y - .18, zb + .070)], 6), .008, "fer_rouille", 9)]
    for a in (-1, 1):
        o += [q for b in (-1, 1) for q in vis((x + a * .034, y - .050, zb + b * .062), (0, -1, 0), .006, "fer_rouille", a + b)]
    P = [Piece("cloche_ecole_potence", o, son="métal")]; p = Vector((x, y - .262, zb + .046)); e = .0045; ext = [(.012, 0), (.030, -.006), (.052, -.022), (.058, -.045), (.061, -.080), (.068, -.112), (.086, -.142), (.094, -.150)]
    c = tour(arrondi(ext + [(.088, -.1500), (.080, -.138), (.062, -.108), (.056, -.080), (.052, -.046), (.044, -.026), (.012, -.012)], .002, 2), "cuivre", 34, tuple(p + Vector((0, 0, -.026)))); q = [c] + [tour([(r_ + .0002, z), (r_ + .0016, z - .0014), (r_ + .0002, z - .003)], "cuivre", 34, tuple(p + Vector((0, 0, -.026)))) for r_, z in ((.0605, -.070), (.0640, -.092))]
    q += [tube([tuple(p + Vector((.013 * math.cos(a), 0, -.013 + .013 * math.sin(a)))) for a in np.linspace(-.6, PI + .6, 14)], .0042, "cuivre", 8), tube([tuple(p + Vector((0, 0, -.036))), tuple(p + Vector((.002, 0, -.10))), tuple(p + Vector((.004, 0, -.158)))], [.0034, .0034, .0040], "fer_rouille", 8), ellipse_boule(p + Vector((.004, 0, -.166)), .013, "fer_rouille")]
    K = [p + Vector((.004, 0, -.178 - .034 * i)) for i in range(18)]; q += maillons([Vector(a) for a in spline([tuple(k + Vector((.002 * math.sin(i), 0, 0))) for i, k in enumerate(K)], 3)], .0022, .020, "fer_rouille"); z = K[-1].z; q.append(tour(arrondi([(0, 0), (.006, -.002), (.010, -.020), (.017, -.050), (.014, -.072), (0, -.080)], [0, .002, .006, .014, .010, 0], 3), "bois_pupitre", 18, (K[-1].x, K[-1].y, z)))
    P.append(Piece("cloche_ecole", q, "ouvrant", tuple(p), (0, 1, 0), 24, masse=2.6, son="métal", note="cloche de la cour, oscille autour de son anneau ; elle sonne seule quand le tableau est complet (PROPOSITION)", montre=0, contact=("cloche_ecole_potence",))); return P


def ellipse_boule(c, r, mat):
    return tour(arrondi([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], r * .4, 2), mat, 14, tuple(c))


BAC = (-3.62, -8.3)


@objet((CX[0] - .06, BAC[1] - 1.30, -.75), (CX[0] + .90, BAC[1] + 1.30, .95), (-1.0, -10.7, 1.25), (-3.6, -8.3, .10), (-1.4, -7.0, 2.4), angle=40, expo=.6, fond=("mur_ecole_ouest",))
def bac_robinets():
    """Cement trough with four taps: the drinking place. One tap is missing, one never quite closed."""
    x, y = BAC; z = float(zc(x + .4, y)); L = 1.12
    f = lambda X, Y, Z: scut(np.minimum(rbox(X, Y, Z, (x, y, z + .42), (.30, L, .13), .022), np.minimum(rbox(X, Y, Z, (x, y - .72, z + .12), (.22, .11, .24), .012), rbox(X, Y, Z, (x, y + .72, z + .12), (.22, .11, .24), .012))), rbox(X, Y, Z, (x + .015, y, z + .50), (.225, L - .075, .115), .04), .012) + .003 * bruit(X, Y, Z, 7) + .0011 * bruit(X, Y, Z, 45) + .04 * np.clip(bruit(X, Y, Z, 5) - .34, 0, 1)
    o = [solide(f, (x - .34, y - L - .04, z - .16), (x + .34, y + L + .04, z + .58), .017, "ciment_use", 7000, "bac"), tube([(CX[0] + .055, y - 1.0, z + .86), (CX[0] + .060, y, z + .855), (CX[0] + .055, y + 1.02, z + .86), (CX[0] + .055, y + 1.06, z + .85), (CX[0] + .055, y + 1.07, z + .5), (CX[0] + .06, y + 1.07, z - .12)], .0135, "zinc_galva", 12)]
    for i, d in enumerate((-.75, -.25, .25, .75)):
        a = Vector((CX[0] + .058, y + d, z + .857)); o.append(tour(arrondi([(.0136, -.022), (.019, -.020), (.019, .020), (.0136, .022)], .002, 2), "zinc_galva", 14, tuple(a), (PI / 2, 0, 0)))
        if i == 2:
            o.append(tour(arrondi([(0, 0), (.0115, 0), (.0115, .018), (0, .020)], .002, 2), "zinc_galva", 12, tuple(a + Vector((.010, 0, 0))), (0, PI / 2, 0))); continue
        o += [tube(spline([tuple(a + Vector(v)) for v in ((.008, 0, 0), (.040, 0, .002), (.075, 0, -.002), (.092, 0, -.020), (.094, 0, -.042))], 5), [.0100] * 6 + [.0120] * 5 + [.0092] * 5 + [.0085] * 4 + [.0100], "laiton", 12), tour(arrondi([(.0125, 0), (.0125, .014), (.0080, .018), (.0050, .022), (.0050, .040), (0, .041)], .0015, 1), "laiton", 14, tuple(a + Vector((.052, 0, .006)))), box((.012, .058, .008), tuple(a + Vector((.052, 0, .047))), "laiton", (0, 0, .5 * i), .003)]
    return [Piece("bac_robinets", o, son="ciment", note="quatre robinets, un manque ; fixes")]


@objet((PRX[0] + .4, -.98, ZP - .01), (PRX[1] - .3, -.30, ZP + .48), (6.0, -3.0, 1.0), (5.0, -.6, .10), (3.6, -2.9, 2.0), angle=46, expo=.6, fond=("ecole_facade",))
def banc_preau():
    """Cement bench along the front, polished by twenty years of waiting."""
    o = []
    for i, x in enumerate((3.35, 4.55, 5.75, 6.95)):
        o.append(solide(lambda X, Y, Z, x=x: rbox(X, Y, Z, (x, -.62, ZP + .185), (.055, .15, .19), .010) + .003 * bruit(X, Y, Z, 8) + .001 * bruit(X, Y, Z, 45), (x - .08, -.80, ZP - .02), (x + .08, -.44, ZP + .40), .012, "ciment_use", 420, "pied"))
    o.append(solide(lambda X, Y, Z: rbox(X, Y, Z, (5.15, -.62, ZP + .405), (2.10, .185, .035), .010) + .006 * np.exp(-((Y + .62) / .11) ** 2) * (Z > ZP + .405) * (.6 + .4 * np.sin(X * 5.2)) + .0022 * bruit(X, Y, Z, 6) + .0008 * bruit(X, Y, Z, 45) + .03 * np.clip(bruit(X, Y, Z, 6) - .38, 0, 1), (3.03, -.82, ZP + .360), (7.27, -.42, ZP + .450), .0125, "ciment_use", 5200, "assise")); return [Piece("banc_preau", o, son="ciment")]


@objet((CX[0] - .1, CY[0] - 2.5, -.80), (CX[1] + .1, .0, .12), (3.4, -9.6, 1.3), (2.4, -4.4, -.2), "lune", angle=56, expo=.9, fond=("mur_ecole_ouest", "mur_ecole_est"))
def feuilles_cour_ecole():
    """Last autumn's leaves and this one's: against the walls, in the gutter, under the bench."""
    r = random.Random(91); f = Feuillage("feuilles_sol"); n = 0
    while n < 760:
        q = r.random()
        if q < .34:
            s = r.randrange(3); x, y = (CX[0] + .12 + abs(r.gauss(0, .32)), r.uniform(-13.5, -.8)) if s == 0 else (CX[1] - .12 - abs(r.gauss(0, .32)), r.uniform(-13.5, -.8)) if s == 1 else (r.uniform(CX[0], CX[1]), CY[0] + .12 + abs(r.gauss(0, .30)))
        elif q < .60:
            x, y = r.uniform(PRX[0], PRX[1]), -3.72 + r.gauss(0, .16)
        elif q < .74:
            x, y = r.uniform(PRX[0] + .1, PRX[1] - .1), -.36 - abs(r.gauss(0, .28))
        else:
            x, y = r.uniform(CX[0] + .2, CX[1] - .2), r.uniform(CY[0] - 2.2, -3.6)
        sous = PRX[0] < x < PRX[1] and y > PRY[0]; z = ZP + .003 if sous else float(zc(x, y)) + .004
        if abs(x - BAC[0]) < .35 and abs(y - BAC[1]) < 1.15 or math.hypot(x - MAT[0], y - MAT[1]) < .5:
            continue
        t = r.uniform(.05, .085); f.feuille(Tr(x, y, z + .006 + r.random() * .010) @ Rz_(r.uniform(0, 6.28)) @ Rx(r.uniform(-.02, .34)) @ Ry_(r.uniform(-.35, .35)) @ Tr(0, -t / 2, 0), r.choice((0, 0, 1, 1, 2, 3)), t, r.uniform(-.5, .3), r.uniform(-.1, .35)); n += 1
    return [Piece("feuilles_cour_ecole", [f.objet("feuilles")], son="feuilles", note="deux faces, découpé par l'alpha, sans ombre portée ni collision")]


def ze(x, y):
    """Ground outside the walls: the lane, the slope that climbs behind it, the ravine under the northern windows."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.vectorize(lambda a, c: noise.noise(Vector((a * .12, c * .12, 4.0))) * .9 + noise.noise(Vector((a * .5, c * .5, 7.0))) * .16)(x, y); s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); k = s((np.abs(y + 16.2) - 2.2) / 3)
    return np.where(y > -8, -1.1 - .62 * np.maximum(0, y - 7.0) * s((y - 5) / 8) + b * s((y - 7) / 4), float(ZCO) - .22 + b * k + .30 * np.maximum(0, -y - 19.5) * s((-y - 18.5) / 4)) + .035 * np.maximum(0, np.abs(x - 4.5) - 9.5) * (y < -8)


@objet((-34.1, -42.1, -30), (42.1, 34.1, 14), (4.0, -6.0, 9.5), (4.6, 24.0, -4.0), "lune", angle=70, expo=1.0, fond=("mur_ecole_nord",))
def terrain_ecole():
    """Slope over the lane, ravine behind: only seen over the walls and through the windows. The trees stand on it (semis)."""
    from semis import Semis
    X = lignes(-34, 42, 1.25, (CX[0] - .30, CX[1] + .30, PRX[0], PRX[1])); Y = lignes(-42, 34, 1.25, (CY[0] - 4.1, CY[0] - .3, -.2, LY + .28)); dedans_ = lambda x, y: CX[0] - .30 < x < CX[1] + .30 and CY[0] - 4.1 < y < -.2 or PRX[0] < x < PRX[1] and -.3 < y < LY + .28 or RX[0] - .1 < x < 0 and 3.6 < y < LY + .28
    o = nappe("terrain", ze, X, Y, "versant", lambda x, y: not dedans_(x, y)); s = Semis("ecole", "ecole", 31, lambda x, y: max(0, max(CX[0] - x, x - CX[1], CY[0] - 3 - y, y + 3.0))); z = lambda x, y: float(ze(x, y)) - .05; r = s.r
    s.pose("frene", -1.55, -11.35, float(zc(-1.55, -11.35)) - .04, 8.8, 9, 3); s.pose("zeen_c", 16.6, -8.2, z(16.6, -8.2), 12.5, 12, 3); s.pose("chene_vert_a", 9.4, -18.9, z(9.4, -18.9), 6.6, 12, 3); s.pose("frene", -8.4, -6.0, z(-8.4, -6.0), 9.2, 12, 3); s.pose("chene_vert_b", .2, -19.2, z(.2, -19.2), 5.1, 12, 3); s.pose("zeen_mort", -6.4, -16.4, z(-6.4, -16.4), 8.6, 12, 4)
    for m, x, y, h in (("zeen_b", 2.3, 12.6, 18.5), ("zeen_a", 10.6, 13.4, 20.0), ("zeen_c", -5.6, 10.2, 13.5), ("zeen_mort", 6.5, 10.6, 11.5), ("zeen_loin_a", 15.6, 15.5, 19.0), ("zeen_loin_b", -11.5, 13.8, 18.0)):
        s.pose(m, x, y, z(x, y), h, 999, 4)                                    # the first ones of the ravine stand higher than the roof: seen from the yard, and bark behind the bars
    P_ = [(p["origine"][0], p["origine"][1]) for p in s.P]
    for n, dom in ((26, "bas"), (30, "haut")):                                  # the wood in the ravine, the wood over the lane
        k = 0
        while n and k < 4000:
            k += 1; x, y = r.uniform(-30, 38), (r.uniform(12, 32) if dom == "bas" else r.uniform(-40, -21.5))
            if any(math.hypot(x - a, y - b) < 4.6 for a, b in P_):
                continue
            P_.append((x, y)); n -= 1; h = r.uniform(12, 18) if dom == "bas" else r.uniform(10, 16); s.pose(r.choice(("zeen_loin_a", "zeen_loin_b")), x, y, z(x, y), h, 999, 4)
    for i in range(30):
        x, y = (r.uniform(-32, 40), r.uniform(-21.5, -18.6)) if i < 18 else (r.uniform(-14, 22), r.uniform(8.6, 12.5)); s.buisson(x, y, z(x, y), r.uniform(.8, 1.9))
    s.ecrire(); return [Piece("terrain_ecole", [o], son="terre", note="hors de portée du joueur ; arbres dans arbres/poses.json, lieu ecole")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
