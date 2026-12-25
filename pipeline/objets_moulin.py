"""The village oil mill, prop by prop, for Unreal: building, mill stones, press, vats. Goes with objets_olives.py (jars, bins, harness, Settut's corner, small things).

usage: objets_moulin.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_moulin.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
A place of its own: metres, Z up, origin at the inner corner between the wall of the door and the west gable, floor at z = 0. Unreal puts it down where the road leads.
Parts that open or can be taken are exported around their own origin, see moulin/pieces.json.
"""
from objets_rue import *
from objets_axxam import taille, poterie, anse, amphore, cruche, pansue, ecuelle, sac, seg2
from mathutils.geometry import tessellate_polygon
import importlib, textures_moulin

AVANT = set(ATELIER)
formes.FIN = .004
SIZE.update(TAILLE_M)
WOOD.update({"bois_huile"})
lieu("moulin")
BUDGET.update(moulin_charpente=12000, facade_moulin_porte=17500, meule_moulin=14500, moulin_mur_fond=12500, sacs_moulin=10000, muret_moulin=9800, coin_settut=15000, jarres_huile=12500, vis_moulin=14000, bacs_moulin=8500, moulin_aire=8000, scourtins_pressoir=9000)      # the whole place under 400 000
MX, MY, EP = 9.6, 5.8, .60                                     # inside of the room, thickness of the walls
FM, FAITE, EAVE_M = MY / 2, 4.50, 2.75                         # ridge line, its height, height of the walls
ZM = -.08                                                      # foot of the walls
BX, BY = 4.15, 2.90                                            # axis of the mill
RB, RP = 1.16, 2.35                                            # basin, length of the arm
PORTE_M = (1.10, 2.50, 2.15)                                   # door: x0, x1, height
FENTE_F = ((3.05, 3.23, 1.72, 2.22), (7.30, 7.48, 1.72, 2.22)) # slits of the back wall: x0, x1, z0, z1
FEN_E = (1.10, 1.58, 1.62, 2.16)                               # small window of the east gable: y0, y1, z0, z1
TROU_AV, TROU_AR = (7.80, 3.06, .62, .48), (2.35, 1.92, .26, .22)     # holes of the roof: x, distance up the slope, half sizes
PX, PY = 8.55, 2.90                                            # press
toit_m = lambda y: EAVE_M + (FAITE - EAVE_M) * (1 - abs(y - FM) / FM)
K_P = Matrix(((-1, 0, 0, MX), (0, 0, 1, 0), (0, 1, 0, ZM), (0, 0, 0, 1)))        # inside faces: wall of the door, s = MX - x
K_F = Matrix(((1, 0, 0, 0), (0, 0, -1, MY), (0, 1, 0, ZM), (0, 0, 0, 1)))        # back wall, s = x
K_O = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, ZM), (0, 0, 0, 1)))          # west gable, s = y
K_E = Matrix(((0, 0, -1, MX), (-1, 0, 0, MY), (0, 1, 0, ZM), (0, 0, 0, 1)))      # east gable, s = MY - y
ENDUIT_M = [(1.90, "moulin_mur", 0.0, 2.0), (99, "moulin_haut", 0.0, 2.0)]
MURS_M = ("moulin_sol", "moulin_mur_porte", "moulin_mur_fond", "moulin_pignon_ouest", "moulin_pignon_est", "moulin_toit_avant", "moulin_toit_arriere", "moulin_charpente")
DEHORS_M = ("moulin_aire", "facade_moulin_porte", "facade_moulin_ouest", "facade_moulin_est", "facade_moulin_fond", "moulin_tuiles")
AUTOUR_M = {}


@decor
def moulin(nom, q):
    """The real mill round the prop, for the pictures."""
    J = carnet("moulin")
    x, y, _ = q["cam"]
    for k in (MURS_M if -.3 < x < MX + .3 and -.3 < y < MY + .3 else DEHORS_M) + AUTOUR_M.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("moulin", (k,))


def sol_m(x, y):
    """Floor: a lane worn round the basin, softer ground where the press drips, swept towards the door."""
    x, y = np.asarray(x, float), np.asarray(y, float); r_ = np.hypot(x - BX, y - BY); n1 = np.vectorize(lambda a, b: noise.noise(Vector((a * .9, b * .9, 3.1))) * .014 + noise.noise(Vector((a * 3.1, b * 3.1, 7.7))) * .006)(x, y)
    return n1 - .052 * np.exp(-((r_ - 1.98) / .40) ** 2) - .022 * np.exp(-((x - 7.85) / .5) ** 2 - ((y - 1.7) / .7) ** 2) - .020 * np.exp(-((x - 1.8) / .5) ** 2 - ((y + .1) / .9) ** 2)


@objet((-.05, -.70, -.25), (MX + .05, MY + .05, .10), (.7, .9, 1.75), (4.6, 3.3, -.1), (2.2, 1.0, 2.3), angle=68)
def moulin_sol():
    X, Y = lignes(-.03, MX + .03, .055, (PORTE_M[0] - .03, PORTE_M[1] + .03)), lignes(-.62, MY + .03, .055, (-.02,)); o = [nappe("sol", sol_m, X, Y, "moulin_sol", lambda x, y: y > -.02 or PORTE_M[0] - .03 < x < PORTE_M[1] + .03, 10500)]
    return [Piece("moulin_sol", o, son="terre", note="piste creusée autour du bassin comprise ; seuil de la porte compris")]


def contour_pignon(h0=.10):
    """Outline of a gable in the frame of its wall."""
    e = lambda y: toit_m(y) + h0 - ZM; return [(0, 0), (MY, 0), (MY, e(MY)), (FM, e(FM)), (0, e(0))]


def mur_m(M, L, graine, br, fi, trous=(), contour=None):
    """Plastered wall; its lower material is an image twice as wide as high (4 m by 2 m)."""
    H = (max(p[1] for p in contour) if contour else EAVE_M + .12 - ZM); o = paroi("mur", M, L, H, ENDUIT_M, br, trous, .34, graine, onde=.018, pas=.17, fond="moellons", epais=.030, fissures=fi, contour=contour, tranche="argile_ikufan"); me = o[0].data; uv = me.uv_layers.active.data; k = [m.name.split(".")[0] for m in me.materials].index("moulin_mur")
    for q in me.polygons:
        if q.material_index == k:
            for l in q.loop_indices:
                uv[l].uv.x *= .5
    return o


@objet((-.05, -.50, ZM - .05), (MX + .05, .16, EAVE_M + .30), (5.4, 4.9, 1.6), (4.6, 0, 1.25), (6.3, 4.2, 2.4), angle=80)
def moulin_mur_porte():
    a, b, h = PORTE_M; s = lambda x: MX - x
    o = mur_m(K_P, MX, 301, [breche(s(3.35), 2.05, .46, .26, 311), breche(s(6.05), 1.12, .34, .22, 312), breche(s(8.75), 1.95, .30, .38, 313), breche(s(.52), .62, .26, .30, 314)], [fissure((s(2.62), 2.30), (s(3.02), 2.12), 321, .0036), fissure((s(3.80), 1.95), (s(4.75), 1.10), 322, .0034), fissure((s(6.40), 1.28), (s(7.30), 2.20), 323, .0030), fissure((s(1.0), 2.32), (s(.35), 2.75), 324, .0036)], [(s(b), 0, s(a), h - ZM)])
    c = [(a - .008, ZM), (a - .008, h + .008), (b + .008, h + .008), (b + .008, ZM)]; P = []                       # the thickness of the wall in the doorway: earth smoothed by hand, from this face to the stones of the front
    for (xa, za), (xb, zb) in zip(c, c[1:]):
        n = max(2, int(math.hypot(xb - xa, zb - za) / .09)); P += [(xa + (xb - xa) * k / n, za + (zb - za) * k / n, k == 0) for k in range(n)]
    P.append((*c[-1], False)); mx, mz = (a + b) / 2, h / 2; Y = (.004, -.012, -.05, -.09, -.13, -.17, -.21); V = []; T = SIZE["argile_ikufan"]; s_ = np.concatenate([[0], np.cumsum([math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(P, P[1:])])])
    for x, z, _ in P:
        nx, nz = (1 if x < a + .01 else -1 if x > b - .01 else 0), (-1 if z > h else 0)
        for j, y in enumerate(Y):
            e = (.0045 * noise.noise(Vector((x * 5, y * 9, z * 5))) + .0016 * noise.noise(Vector((x * 21, y * 30, z * 21)))) * (0 < j < 6) + (.007 if j == 0 else 0); V.append((x - nx * e if j == 0 else x + nx * e, y, z - nz * e if j == 0 else z + nz * e))
    m = len(Y); G = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(P) - 1) for j in range(m - 1)]; q = maille("embrasure", V, G, ["argile_ikufan"], [0] * len(G), [[(s_[k // m] / T, Y[k % m] / T) for k in f] for f in G])
    if sum((p.center.x - mx) * p.normal.x + (p.center.z - mz) * p.normal.z for p in q.data.polygons) > 0:
        q.data.flip_normals()
    o.append(lisser(q, 50))
    return [Piece("moulin_mur_porte", o, son="terre", note="face intérieure ; les battants et leur cadre sont dans porte_moulin")]


@objet((-.05, MY - .16, ZM - .05), (MX + .05, MY + .50, EAVE_M + .30), (4.6, .8, 1.6), (4.8, MY, 1.25), (3.2, 1.4, 2.4), angle=84)
def moulin_mur_fond():
    o = mur_m(K_F, MX, 302, [breche(1.30, 2.05, .30, .24, 331), breche(4.60, .86, .52, .30, 332), breche(5.75, 2.20, .36, .22, 333), breche(8.55, 1.45, .40, .46, 334)], [fissure((4.95, 1.10), (5.60, 2.05), 341, .0040), fissure((3.10, 1.74), (2.75, 1.05), 342, .0030), fissure((8.20, 1.80), (7.75, 2.60), 343, .0036), fissure((1.60, 2.10), (2.60, 2.62), 344, .0026)], [(x0, z0 - ZM, x1, z1 - ZM) for x0, x1, z0, z1 in FENTE_F])
    return [Piece("moulin_mur_fond", o, son="terre", note="deux fentes d'aération, traversantes")]


@objet((-.50, -.05, ZM - .05), (.16, MY + .05, FAITE + .30), (5.6, 2.2, 1.7), (0, 2.9, 1.7), (4.6, 1.0, 2.6), angle=62)
def moulin_pignon_ouest():
    o = mur_m(K_O, MY, 303, [breche(1.35, 2.35, .34, .30, 351), breche(4.55, 2.55, .40, .26, 352), breche(2.90, 3.60, .30, .34, 353)], [fissure((3.05, 3.35), (3.30, 1.60), 361, .0044), fissure((1.60, 2.15), (2.15, 1.35), 362, .0030)], contour=contour_pignon())
    return [Piece("moulin_pignon_ouest", o, son="terre")]


@objet((MX - .16, -.05, ZM - .05), (MX + .50, MY + .05, FAITE + .30), (4.4, 3.4, 1.7), (MX, 2.9, 1.7), (5.2, 4.6, 2.6), angle=62)
def moulin_pignon_est():
    y0, y1, z0, z1 = FEN_E; o = mur_m(K_E, MY, 304, [breche(MY - 4.75, 1.15, .36, .34, 371), breche(MY - 2.2, 3.10, .42, .28, 372), breche(MY - .55, 1.0, .24, .26, 373)], [fissure((MY - 2.0, 2.90), (MY - 1.60, 2.20), 381, .0036), fissure((MY - 4.4, 1.45), (MY - 3.6, 2.45), 382, .0034)], [(MY - y1, z0 - ZM, MY - y0, z1 - ZM)], contour_pignon())
    return [Piece("moulin_pignon_est", o, son="terre", note="petite fenêtre sans vitre, au-dessus du pressoir")]


# ------------------------------------------------------------------ roof
@objet((-.65, -.90, 1.9), (MX + .65, MY + .90, FAITE + .30), (1.0, 1.1, .9), (5.4, 3.2, 3.5), (2.6, 1.4, 1.2), angle=82, expo=.7)
def moulin_charpente():
    """Three tie beams with their king posts, ridge, purlins and forty-odd rafters, all as the forest gave them; one rafter broken under the hole."""
    o = []; r = random.Random(41)
    for i in range(23):
        x = .10 + i * .427
        for ya, s in ((-.76, 1), (MY + .76, -1)):
            a, b = (x + r.uniform(-.03, .03), ya, toit_m(ya) + .045), (x + r.uniform(-.05, .05), FM + s * .03, FAITE + .040)
            if s == 1 and abs(x - TROU_AV[0]) < .22:                            # snapped: the lower half hangs, the upper stub stayed nailed
                A, B = Vector(a), Vector(b); o.append(rondin(A, A.lerp(B, .57), .046, .040, 900 + i, n=5, seg=8, coude=.5, noeuds=1)); o.append(rondin(B, A.lerp(B, .86) + Vector((.02, 0, -.05)), .038, .036, 930 + i, n=4, seg=8, coude=.5, noeuds=0)); continue
            o.append(rondin(a, b, .046, .036, i * 3 + s + 200, n=9, seg=8, coude=.55, noeuds=1))
    o.append(rondin((-.58, FM, FAITE - .150), (MX + .58, FM + .03, FAITE - .140), .150, .130, 240, n=30, seg=14, coude=.16, noeuds=6))
    for k, y in enumerate((FM / 2, MY - FM / 2)):
        o.append(rondin((-.58, y, toit_m(y) - .105), (MX + .58, y, toit_m(y) - .100), .100, .090, 247 + k, n=26, seg=12, coude=.22, noeuds=4))
    for k, x in enumerate((1.72, BX, 7.18)):                                    # tie beams, king posts wedged under the ridge
        o.append(rondin((x, -.20, 2.62), (x + r.uniform(-.03, .03), MY + .20, 2.63), .140, .125, 260 + k, n=18, seg=14, coude=.16, noeuds=4)); o.append(rondin((x, FM, 2.72), (x + .01, FM + .01, FAITE - .26), .085, .075, 270 + k, n=7, seg=12, coude=.12, noeuds=2))
        for s in (-1, 1):
            o.append(rondin((x, FM + s * .92, 2.72), (x + .01, FM + s * .06, 3.62), .052, .046, 280 + k * 2 + s, n=5, seg=9, coude=.2, noeuds=1))
        o += [ligature((x, FM, z), (0, 0, 1), .088, 5, .009, graine=290 + k) for z in (2.86, FAITE - .42)]
    return [Piece("moulin_charpente", o, son="bois", note="la poutre du milieu porte le haut de l'axe de la meule")]


def versant_m(ya, yb, graine, trou):
    """One slope, seen from below: reeds on the rafters, a ragged hole open to the sky, broken ends hanging, the earth that bedded the tiles showing in the thickness."""
    L = math.hypot(yb - ya, toit_m(ya) - toit_m(yb)); x0, x1 = -.70, MX + .70; n_ = np.vectorize(lambda a, b: .020 * noise.noise(Vector((a * 1.3, b * 1.3, graine))) + .008 * noise.noise(Vector((a * 4, b * 4, graine)))); P = lambda x, s, d=0.0: (x, ya + (yb - ya) * s / L, toit_m(ya) + (toit_m(yb) - toit_m(ya)) * s / L + .100 + d); o = []; X, S = lignes(x0, x1, .13), lignes(0, L, .10); T = SIZE["roseaux_fumes"]; F_, uv, H = [], [], {}; r = random.Random(graine); tx, ts, rx, rs = trou
    for j in range(int(rs * 2 / .019) + 2):
        s = ts - rs + j * .019; q = max(0, 1 - ((s - ts) / rs) ** 2) ** .5; H[j] = (s, tx - rx * q + r.uniform(-.10, .10) - .10 * math.sin(s * 9), tx + rx * q + r.uniform(-.10, .10) + .08 * math.sin(s * 7 + 1))
    V2 = [(a, b) for b in S for a in X if not (abs(a - tx) < rx + .24 and abs(b - ts) < rs + .06)]; ring = [(h[1], h[0] + e) for h in H.values() for e in (.001, .018)] + [(h[2], h[0] + e) for h in list(H.values())[::-1] for e in (.018, .001)]; k, m = len(V2), len(ring)
    W, _, Fo, *_ = delaunay_2d_cdt([Vector(p) for p in V2 + ring], [(k + i, k + (i + 1) % m) for i in range(m)], [], 0, 1e-5); W = [tuple(p) for p in W]; Z = n_(np.array([p[0] for p in W]), np.array([p[1] for p in W])); V3 = [P(p[0], p[1], z) for p, z in zip(W, Z)]
    for f in Fo:
        if not dedans((sum(W[i][0] for i in f) / 3, sum(W[i][1] for i in f) / 3), ring):
            F_.append(tuple(f)); uv.append([(W[i][0] / T, W[i][1] / T) for i in f])
    q = maille("roseaux", V3, F_, ["roseaux_fumes"], [0] * len(F_), uv)
    if sum(p.normal.z for p in q.data.polygons) > 0:
        q.data.flip_normals()
    o.append(q); c = (tx, ts); N_ = 64; an = np.linspace(0, 2 * PI, N_ + 1)[:-1]; ray = lambda a, e: (tx + (rx + e + .05 * math.sin(3 * a + graine) + .03 * math.sin(7 * a)) * math.cos(a), ts + (rs + e + .04 * math.sin(4 * a)) * math.sin(a))      # bed of earth and straw, crumbling
    A = [[P(*ray(a, e + .014 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, d * 30)))), d) for a in an] for e, d in ((.13, .012), (.075, .030), (.050, .060), (.075, .085), (.16, .100))]; b = loft(A, "argile_ikufan", (False, False), 60); cw = Vector(P(tx, ts, .05))
    if sum((cw - p.center).dot(p.normal) for p in b.data.polygons) < 0:
        b.data.flip_normals()
    o.append(b)
    for s, a, b_ in H.values():                                                 # stubs, and long broken ones hanging
        for x, sx in ((a, 1), (b_, -1)):
            if r.random() < .46:
                l = r.uniform(.03, .13); p = [P(x - sx * .05, s + .010, -.002), P(x + sx * l, s + .010, -.004 - l * .10)]
                if r.random() < .34:
                    l2 = r.uniform(.12, .46); p.append((p[1][0] + sx * l2 * .40, p[1][1] + r.uniform(-.03, .03), p[1][2] - l2))
                o.append(tube(p, [.0085, .0080, .0062][:len(p)], "roseaux_fumes", 6))
    return o


@objet((-.80, -.95, 1.9), (MX + .80, FM + .05, FAITE + .32), (6.4, 4.8, .7), (7.7, 1.5, 3.4), (5.6, 3.8, 1.0), angle=62, expo=.9, fond=("moulin_charpente",))
def moulin_toit_avant():
    return [Piece("moulin_toit_avant", versant_m(-.80, FM, 45, TROU_AV), son="roseaux", note="côté porte ; le grand trou laisse passer la lune, qui tombe sur la meule")]


@objet((-.80, FM - .05, 1.9), (MX + .80, MY + .95, FAITE + .32), (4.2, 1.0, .7), (2.6, 4.4, 3.4), (4.6, 2.0, 1.0), angle=62, expo=.9, fond=("moulin_charpente",))
def moulin_toit_arriere():
    return [Piece("moulin_toit_arriere", versant_m(MY + .80, FM, 46, TROU_AR), son="roseaux", note="côté montagne")]


@objet((-1.05, -1.10, 1.9), (MX + 1.05, MY + 1.10, FAITE + .65), (1.2, -6.6, 5.4), (5.4, 1.2, 3.1), (-1.6, -4.6, 7.0), angle=64, expo=.4)
def moulin_tuiles():
    """Both slopes in round tiles laid dry on the earth: bleached, slipped, some gone, stones along the eaves, the ridge bedded in mortar."""
    r = random.Random(47); o = []; T = SIZE["tuile_canal"]; pas, exp_ = .222, .335; x0, x1 = -.76, MX + .76
    for cote, (ya, trou, fin) in enumerate(((-.86, TROU_AV, True), (MY + .86, TROU_AR, False))):
        yb = FM; Z = lambda y: toit_m(y) + .265; L = math.hypot(yb - ya, Z(yb) - Z(ya)); ey, ez = (yb - ya) / L, (Z(yb) - Z(ya)) / L; sy = 1 if yb > ya else -1; P = lambda x, s, d: (x, ya + ey * s - sy * ez * d, Z(ya) + ez * s + abs(ey) * d); V, F_, uv = [], [], []; nx = int((x1 - x0) / pas); ts = trou[1] + math.hypot(.06, .06 * ez / abs(ey))
        def tuile(cx, s0, dos, dx, d, rang):
            n = 4 if fin and dos else 3; k0 = len(V); du, dv = r.random(), r.random(); m = n + 1; vu = rang == 0 or not x0 + .2 < cx < x1 - .2 or abs(cx - trou[0]) < trou[2] + .4 and abs(s0 + .2 - ts) < trou[3] + .5
            for ep in (0, -.013):
                for s, R_, h in ((0, .094 if dos else .080, .012 if dos else .004), (.44, .078 if dos else .094, -.004)):
                    for i in range(m):
                        t = PI * i / n; rr = R_ + ep; V.append(P(cx + math.cos(t) * rr + dx * (s / .44 - .5) * 2, s0 + s, math.sin(t) * rr * (.86 if dos else -.62) + (.030 if dos else .052) + h + d - .05))
            for q, A in ((0, 0), (1, 2 * m))[:2 if vu else 1]:
                for i in range(n):
                    f = (k0 + A + i, k0 + A + i + 1, k0 + A + m + i + 1, k0 + A + m + i); f = f if ((q == 0) == dos or not vu) != (sy > 0) else f[::-1]; F_.append(f); uv.append([(((j - k0) % m) / n * .27 / T + du, (((j - k0 - A) // m) * .44) / T + dv) for j in f])
            for b in (0, m) if vu else (0,):
                for i in range(n):
                    f = (k0 + b + i, k0 + b + 2 * m + i, k0 + b + 2 * m + i + 1, k0 + b + i + 1); f = f if (dos == (sy > 0)) != (b == 0) else f[::-1]; F_.append(f); uv.append([(((j - k0) % m) / n * .27 / T + du, (.02 if j - k0 >= 2 * m else 0) + dv) for j in f])
        for i in range(nx + 1):
            for j in range(int(L / exp_) + 1):
                cx = x0 + .11 + i * pas; s = j * exp_; h = lambda x, e: ((x - trou[0]) / (trou[2] + e)) ** 2 + ((s + .20 - ts) / (trou[3] + e)) ** 2 < 1
                if s + .44 > L + .12:
                    continue
                if not h(cx, .03):
                    tuile(cx, s + r.uniform(-.012, .012), False, r.uniform(-.004, .004), 0, j)
                if i < nx and not h(cx + pas / 2, .10) and r.random() > .018:
                    gl = r.choice((-.06, -.12)) if r.random() < .05 or h(cx + pas / 2, .40) and r.random() < .4 else 0; tuile(cx + pas / 2 + r.uniform(-.005, .005), s + gl + r.uniform(-.018, .018), True, r.uniform(-.010, .010) * (3 if gl else 1), .012 + r.uniform(-.003, .005), j)
        o.append(lisser(maille("tuiles", V, F_, ["tuile_canal"], [0] * len(F_), uv), 60))
        for i in range(15 if fin else 0):                                       # stones along the eaves against the wind
            x, s = r.uniform(x0 + .2, x1 - .2), r.choice((.18, .18, .20, 1.5)) + r.uniform(-.05, .05); t = r.uniform(.05, .085)
            if ((x - trou[0]) / .8) ** 2 + ((s - ts) / .7) ** 2 > 1:
                o += poser([gravat(t, 1700 + i, "moellons_cour", .5, 90)], M=Tr(P(x, s, .075 + t * .25)) @ Rz(r.uniform(0, 6)))
    for i in range(int((x1 - x0) / .38)):                                       # ridge
        x = x0 + i * .38; n = 6; m = n + 1; V2 = []; zc = FAITE + .195; dz = r.uniform(-.006, .008)
        for s, R_ in ((0, .118), (.44, .100)):
            for ep in (0, -.014):
                for k in range(m):
                    t = PI * k / n; V2.append((x + s, FM + math.cos(t) * (R_ + ep), zc + dz + math.sin(t) * (R_ + ep) + (.014 if s == 0 else 0)))
        G = [(k, k + 1, 2 * m + k + 1, 2 * m + k) for k in range(n)] + [(k, m + k, m + k + 1, k + 1) for k in range(n)]; t = make("faitiere", V2, G, "tuile_canal"); boxuv(t)
        if t.data.polygons[n // 2].normal.z < 0:
            t.data.flip_normals()
        o.append(lisser(t, 50))
    for s in (-1, 1):                                                           # mortar under the ridge, verges
        q = nappe("mortier", lambda a, b: np.vectorize(lambda u, w: .012 * noise.noise(Vector((u * 9, w * 30, s))))(a, b), lignes(x0, x1 - .05, .16), (0, .05, .10), "mortier_ridge" if False else "cour_terre"); q.data.transform(Matrix(((1, 0, 0, 0), (0, 0, s, FM + s * .115), (0, 1, 0, FAITE + .135), (0, 0, 0, 1))))
        if sum(p.normal.y * s for p in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(q)
    for x, sx in ((x0 + .05, -1), (x1 - .05, 1)):                               # open ends of the roof: a line of cut reeds, the earth of the bed crumbling above them, back under the tiles
        for ya in (-.82, MY + .82):
            n = int(math.hypot(FM - ya, FAITE - toit_m(ya)) / .036); V, G, U = [], [], []
            for k in range(n):
                t0, t1 = k / n, (k + .86) / n; l = r.uniform(-.03, .055) * (1 if r.random() < .9 else 2)
                for t in (t0, t1):
                    y = ya + (FM - ya) * t; z = toit_m(y) + .100; V += [(x - sx * .06, y, z), (x + sx * l, y, z - .002), (x + sx * l, y, z + .016), (x - sx * .06, y, z + .018)]
                b = k * 8; G += [(b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3)]
            q = make("cannes", V, G, "roseaux_fumes"); boxuv(q); c = Vector((x - sx * .06, 0, 0))
            if sum(p.normal.x * sx for p in q.data.polygons) < 0:
                q.data.flip_normals()
            o.append(q); m = max(8, n // 4); W = [(x - sx * (.02 + .03 * abs(noise.noise(Vector((k * .7, d * 40, ya))))) , ya + (FM - ya) * k / m, toit_m(ya + (FM - ya) * k / m) + d + .012 * noise.noise(Vector((k * .9, d * 9, 3)))) for d in (.112, .165, .225) for k in range(m + 1)]; q = make("terre", W, [(a * (m + 1) + k, a * (m + 1) + k + 1, (a + 1) * (m + 1) + k + 1, (a + 1) * (m + 1) + k) for a in (0, 1) for k in range(m)], "argile_ikufan", True); boxuv(q)
            if sum(p.normal.x * sx for p in q.data.polygons) < 0:
                q.data.flip_normals()
            o.append(q)
    for ya, sy in ((-.80, -1), (MY + .80, 1)):                                  # eaves: the last reeds, the earth behind them
        for d, h in ((.012, .108), (-.006, .126)):
            o.append(tube([(x0 + (x1 - x0) * k / 30, ya + sy * d + .010 * noise.noise(Vector((k * .8, h * 50, 1))), toit_m(ya) + h + .008 * noise.noise(Vector((k * .7, h * 50, 5)))) for k in range(31)], .0105, "roseaux_fumes", 6))
        m = 70; W = [(x0 + (x1 - x0) * k / m, ya - sy * (.02 + .035 * abs(noise.noise(Vector((k * .8, d * 30, 7))))), toit_m(ya) + d + .014 * noise.noise(Vector((k * .8, d * 9, 11)))) for d in (.10, .150, .215) for k in range(m + 1)]; q = make("terre", W, [(a * (m + 1) + k, a * (m + 1) + k + 1, (a + 1) * (m + 1) + k + 1, (a + 1) * (m + 1) + k) for a in (0, 1) for k in range(m)], "argile_ikufan", True); boxuv(q)
        if sum(p.normal.y * sy for p in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(q)
    return [Piece("moulin_tuiles", o, son="terre cuite", note="peau extérieure du toit, au-dessus des roseaux")]


# ------------------------------------------------------------------ outside
def sol_a(x, y):
    """Yard in front of the mill: level at the door, ruts of the sacks being dragged, falling away towards the road."""
    x, y = np.asarray(x, float), np.asarray(y, float); n1 = np.vectorize(lambda a, b: noise.noise(Vector((a * .5, b * .5, 9.3))) * .070 + noise.noise(Vector((a * 1.9, b * 1.9, 2.2))) * .022 + noise.noise(Vector((a * 5.5, b * 5.5, 4.2))) * .006)(x, y); d = np.clip((-y - .9) / 5, 0, 1.4); pr = np.exp(-((x - 1.8) / .8) ** 2) * np.exp(-((y + .75) / .7) ** 2)
    return n1 * (1 - .85 * pr) - .030 * pr - .010 - .30 * d ** 1.6 + .10 * np.clip((x - 7.5) / 3, 0, 1) * np.clip(-y / 3, 0, 1)


@objet((-1.7, -7.1, -1.0), (MX + 1.7, -.10, .6), (6.6, -7.6, 1.9), (3.6, -2.2, -.1), (1.6, -5.2, 3.2), angle=60, expo=.4)
def moulin_aire():
    X, Y = lignes(-1.6, MX + 1.6, .11), lignes(-7.0, -.30, .11); return [Piece("moulin_aire", [nappe("aire", sol_a, X, Y, "moulin_aire", None, 9500)], son="terre", note="devant la porte ; moulin_terrain le continue de tous les côtés")]


def jambage(x, s, graine):
    """Dressed stones of a door jamb, long and short in turn. s: which way the opening lies."""
    r = random.Random(graine); o = []; z = ZM - .02; i = 0
    while z < PORTE_M[2] - .02:
        h = min(r.uniform(.20, .34), PORTE_M[2] - z); l = (.30 if i % 2 else .19) + r.uniform(-.02, .03); h = PORTE_M[2] - z if PORTE_M[2] - z - h < .12 else h; o.append(taille((x - s * (l - .035), -EP + .045 + r.uniform(-.012, .012), z + h / 2), (l, .125, h / 2 - .006), graine * 31 + i, .018, "pierre_marche", 420)); z += h; i += 1
    return o


def facade_m(M, contour, graine, tris, trous=()):
    """Outside skin of a wall. Its flat back is taken away: the back of the inside wall stands there, with the same openings."""
    o = mur_nu("facade", M, contour, .24, tris, "moellons_cour", .030, graine, .042, trous); b = bmesh.new(); b.from_mesh(o[1].data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[0]], context="FACES"); b.to_mesh(o[1].data); b.free(); return o


@objet((-.80, -1.1, -.5), (MX + .80, .06, 3.2), (3.4, -5.6, 1.55), (3.9, -.6, 1.35), (.6, -4.2, 3.0), angle=62, expo=.4)
def facade_moulin_porte():
    """Front: rubble bleached by the sun, a door framed in dressed stone under an oak lintel, wide enough for a loaded mule; the ring where it was tied."""
    a, b, h = PORTE_M; M = Matrix(((1, 0, 0, 0), (0, 0, -1, -EP), (0, 1, 0, -.35), (0, 0, 0, 1))); H = toit_m(-EP) + .13 + .35; o = facade_m(M, [(-EP, 0), (MX + EP, 0), (MX + EP, H), (-EP, H)], 61, 12500, [(a, 0, b, h + .35)])
    for x, s in ((a, 1), (b, -1)):
        o += jambage(x, s, 62 + (s > 0))
    o.append(rondin((a - .38, -EP + .06, h + .115), (b + .40, -EP + .07, h + .105), .120, .110, 63, "bois_gris", 9, 12, .20, 3)); o.append(rondin((a - .36, -EP + .30, h + .115), (b + .38, -EP + .29, h + .110), .118, .112, 64, "bois_fume", 7, 11, .20, 2)); o.append(rondin((a - .34, -.12, h + .115), (b + .36, -.13, h + .110), .116, .112, 65, "bois_fume", 7, 11, .20, 2))
    for x, s in ((a, 1), (b, -1)):                                              # sides of the opening behind the dressed stones
        q = nappe("ebrasement", lambda u, w: np.vectorize(lambda p, t: .012 * noise.noise(Vector((p * 5, t * 5, s))))(u, w), lignes(0, .30, .06), lignes(ZM, h + .02, .09), "argile_ikufan"); q.data.transform(Matrix(((0, 0, s, x - s * .012), (1, 0, 0, -.46), (0, 1, 0, 0), (0, 0, 0, 1))))
        if sum(p.normal.x * s for p in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(q)
    o.append(taille((a / 2 + b / 2, -.52, -.075), (.80, .20, .075), 66, .022, "pierre_marche", 900, .028)); ann = [(3.10 + .055 * math.sin(t), -EP - .046 - .012 * (1 - math.cos(t)), 1.20 - .055 + .055 * math.cos(t)) for t in np.linspace(0, 2 * PI, 19)]; o.append(tube(ann, .0075, "fer_rouille", 7)); o.append(tube(spline([(3.075, -EP + .06, 1.215), (3.08, -EP - .040, 1.210), (3.10, -EP - .062, 1.202), (3.12, -EP - .040, 1.210), (3.125, -EP + .06, 1.215)], 4), .0085, "fer_rouille", 7))
    return [Piece("facade_moulin_porte", o, son="pierre", note="anneau pour attacher le mulet, à droite de la porte")]


@objet((-1.0, -1.0, -.5), (-.25, MY + 1.0, FAITE + .6), (-4.4, .4, 1.7), (-.6, 2.7, 2.0), (-3.6, -2.4, 3.4), angle=66, expo=.4)
def facade_moulin_ouest():
    M = Matrix(((0, 0, -1, -EP), (-1, 0, 0, MY + EP), (0, 1, 0, -.35), (0, 0, 0, 1))); L = MY + 2 * EP; z = lambda y: toit_m(y) + .13 + .35; return [Piece("facade_moulin_ouest", facade_m(M, [(0, 0), (L, 0), (L, z(-EP)), (L / 2, z(FM)), (0, z(-EP))], 71, 7500), son="pierre")]


@objet((MX + .25, -1.0, -.5), (MX + 1.0, MY + 1.0, FAITE + .6), (MX + 4.4, .4, 1.7), (MX + .6, 2.7, 2.0), (MX + 3.6, -2.4, 3.4), angle=66, expo=.4)
def facade_moulin_est():
    M = Matrix(((0, 0, 1, MX + EP), (1, 0, 0, -EP), (0, 1, 0, -.35), (0, 0, 0, 1))); L = MY + 2 * EP; z = lambda y: toit_m(y) + .13 + .35; y0, y1, z0, z1 = FEN_E; o = facade_m(M, [(0, 0), (L, 0), (L, z(-EP)), (L / 2, z(FM)), (0, z(-EP))], 72, 7500, [(y0 + EP, z0 + .35, y1 + EP, z1 + .35)])
    o.append(ais((MX + EP - .02, y0 - .16, z1 + .035), (MX + EP - .02, y1 + .16, z1 + .035), .20, .07, 73, "bois_gris")); o.append(taille((MX + EP - .06, (y0 + y1) / 2, z0 - .04), (.13, .34, .04), 74, .014, "pierre_marche", 420))
    for y, s in ((y0, 1), (y1, -1)):
        o.append(taille((MX + EP - .10, y - s * .055, (z0 + z1) / 2), (.13, .062, (z1 - z0) / 2 - .004), 75 + s, .014, "pierre_marche", 420))
    return [Piece("facade_moulin_est", o, son="pierre")]


@objet((-1.0, MY + .25, -.5), (MX + 1.0, MY + 1.0, 3.2), (3.2, MY + 5.4, 1.7), (4.6, MY + .6, 1.3), (1.0, MY + 4.2, 3.4), angle=66, expo=.4)
def facade_moulin_fond():
    M = Matrix(((-1, 0, 0, MX + EP), (0, 0, 1, MY + EP), (0, 1, 0, -.35), (0, 0, 0, 1))); L = MX + 2 * EP; H = toit_m(-EP) + .48; s = lambda x: MX + EP - x; return [Piece("facade_moulin_fond", facade_m(M, [(0, 0), (L, 0), (L, H), (0, H)], 73, 6500, [(s(x1), z0 + .35, s(x0), z1 + .35) for x0, x1, z0, z1 in FENTE_F]), son="pierre")]


def vantail(w, h, sens, graine):
    """One leaf of the big door, in its own frame: X from the hinge, Y up, face towards +Z (outside), 38 mm thick. Three old planks on ledges, forged nails, straps."""
    r = random.Random(graine); o = []; k = 3; L_ = w / k
    for i in range(k):
        o.append(ais((L_ * (i + .5), .012 + r.uniform(0, .012), 0), (L_ * (i + .5) + r.uniform(-.004, .004), h - r.uniform(.004, .016), 0), L_ - .004, .036, graine * 10 + i, "bois_gris", 12, .30))
    for z in (.26, h / 2, h - .26):
        o.append(ais((.02, z, -.034), (w - .02, z + r.uniform(-.01, .01), -.034), .13, .030, graine * 10 + 5 + int(z * 9), "bois_gris", 8, .2))
        for i in range(k):
            for dx, dz in ((-.055, .032), (.055, -.032)):
                x = L_ * (i + .5) + dx; o.append(tour([(0, .0055), (.005, .0048), (.0085, .0015), (.0088, 0)], "fer_rouille", 8, (x, z + dz, .017)))
    for z in (.26, h - .26):                                                    # strap hinge: a tapering bar with a split tip, on the outside
        P_ = [(-.012, -.026), (.42, -.014), (.50, -.030), (.545, -.022), (.500, 0), (.545, .022), (.50, .030), (.42, .014), (-.012, .026)]; q = plaque([P_[::1]], .0045, .0010, "fer_rouille"); q.data.transform(Tr(0, z, .021)); o.append(q); o.append(tour(arrondi([(0, -.032), (.013, -.032), (.013, .032), (0, .032)], .002, 1), "fer_rouille", 12, (-.012, z, .021), (-PI / 2, 0, 0)))
        for x in (.05, .20, .36):
            o.append(tour([(0, .0075), (.006, .0065), (.0095, .002), (.0098, 0)], "fer_rouille", 8, (x, z, .024)))
    return o


@objet((.95, -.62, -.12), (2.65, .10, 2.30), (3.0, -2.9, 1.5), (1.8, -.45, 1.05), (.4, -2.4, 2.4), angle=48, expo=.4, haut=True, fond=("facade_moulin_porte",))
def porte_moulin():
    """Two leaves of old planks opening inwards; the lock takes the big key of the bedroom mirror."""
    a, b, h = PORTE_M; w = (b - a) / 2 - .012; y = -.40; hh = h - .055; o = []
    for x, s in ((a, 1), (b, -1)):                                              # frame: two posts and pins in the masonry
        o.append(ais((x + s * .002, y - .052, -.03), (x + s * .002, y - .052, h - .01), .085, .060, 81 + s, "bois_gris", 10, .1))
        for z in (.26, hh - .26):
            o.append(tour(arrondi([(0, -.050), (.0095, -.050), (.0095, .034), (0, .038)], .003, 1), "fer_rouille", 10, (x + s * .012 - s * .012, y - .021, z)))
    g = poser(vantail(w, hh, 1, 83), M=Matrix(((1, 0, 0, a + .012), (0, 0, -1, y), (0, 1, 0, .012), (0, 0, 0, 1)))); d = vantail(w, hh, -1, 84)
    for q in d:                                                                 # mirrored leaf
        q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals()
    d = poser(d, M=Matrix(((1, 0, 0, b - .012), (0, 0, -1, y), (0, 1, 0, .012), (0, 0, 0, 1)))); zs = 1.05; xs = a + .012 + w - .085
    pl = plaque([rrect(.11, .19, .012, 3), [(.0055 * math.cos(t), .018 + .0055 * math.sin(t)) for t in np.linspace(-1.0, PI + 1.0, 14)] + [(-.0042, -.016), (.0042, -.016)]], .003, .0008, "fer_rouille"); pl.data.transform(Matrix(((1, 0, 0, xs), (0, 0, -1, y - .0195), (0, 1, 0, zs), (0, 0, 0, 1)))); g.append(pl); g.append(box((.022, .004, .05), (xs, y - .0185, zs), "noir", bev=0)); g.append(box((.13, .055, .21), (xs - .004, y + .050, zs), "fer_rouille", bev=.004))
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.append(tour([(0, .006), (.005, .005), (.0078, .0015), (.008, 0)], "fer_rouille", 8, (xs + sx * .043, y - .022, zs + sz * .083), (PI / 2, 0, 0)))
    P_ = spline([(xs - .03, y - .018, zs + .30), (xs - .03, y - .062, zs + .285), (xs - .03, y - .070, zs + .235), (xs - .03, y - .062, zs + .185), (xs - .03, y - .018, zs + .17)], 5); g.append(tube(P_, .0085, "fer_rouille", 8)); d.append(box((.05, .040, .12), (b - .012 - w + .035, y + .058, zs), "fer_rouille", bev=.004))
    return [Piece("cadre_porte_moulin", o, son="bois"), Piece("porte_moulin_g", g, "ouvrant", (a + .012, y - .021, .012), (0, 0, 1), 96, masse=34, son="bois", note="s'ouvre vers l'intérieur ; serrure pour cle_moulin (chambre)", contact=("cadre_porte_moulin", "porte_moulin_d")), Piece("porte_moulin_d", d, "ouvrant", (b - .012, y - .021, .012), (0, 0, -1), 96, masse=33, son="bois", note="s'ouvre vers l'intérieur, après l'autre", contact=("cadre_porte_moulin", "porte_moulin_g"))]


# ------------------------------------------------------------------ the mill
TH0 = -.62                                                     # where the arm stopped
RM, EM, ZB = .62, .34, .445                                    # runner stone: radius, thickness; bed of the basin
K_A = Tr(BX, BY, 0) @ Rz(TH0)                                  # frame of the arm: X outwards
VX, VZ = 6.72, 2.26                                            # the hanging screw: x, lowest point


def tourner(f, R_, n, mat, planes=(), T=None):
    """Turned solid with a radius or a height that depends on the angle. R_: list of rows, f(row, a) -> (r, z). planes: rows mapped flat (seen from above), the others unrolled."""
    T = T or SIZE[mat]; V, uv, F_ = [], [], []; m = n + 1; L = 0; A = [[f(q, 2 * PI * (i % n) / n) for i in range(m)] for q in R_]; lon = [0]
    for a, b in zip(A, A[1:]):
        lon.append(lon[-1] + float(np.median([math.hypot(b[i][0] - a[i][0], b[i][1] - a[i][1]) for i in range(0, n, 5)])))
    V = [(r * math.cos(2 * PI * (i % n) / n), r * math.sin(2 * PI * (i % n) / n), z) for row in A for i, (r, z) in enumerate(row)]; rm = max(p[0] for row in A for p in row); tours = max(1, round(2 * PI * rm / T))
    for j in range(len(R_) - 1):
        pl = j in planes
        for i in range(n):
            q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i); F_.append(q); uv.append([(V[k][0] / T, V[k][1] / T) if pl else ((k % m) / n * tours, lon[k // m] / T) for k in q])
    return maille("tour", V, F_, [mat], [0] * len(F_), uv)


def sans_plis(o):
    """Removes the flat faces left where rings close on themselves."""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=2e-5); b.to_mesh(o.data); b.free(); return o


def voussoir(S_, a0, a1, graine, na=9, arr=.012, mat="pierre_moulin", usure=1.0):
    """Curved dressed block swept from angle a0 to a1. S_: open section (r, z), outer or top face first to last; its ends dive into the wall. Arrises rounded, corners knocked off."""
    r = random.Random(graine); T = SIZE[mat]; S_ = [Vector(q) for q in S_]; c = sum(S_, Vector((0, 0))) / len(S_); L = [0]
    for a, b in zip(S_, S_[1:]):
        L.append(L[-1] + (b - a).length)
    rm = max(q.x for q in S_); da = arr / rm; A = [(a0, .55), (a0 + da * .30, .80), (a0 + da, 1.0)]; A += [(a0 + da + (a1 - a0 - 2 * da) * k / na, 1.0) for k in range(1, na)] + [(a1 - da, 1.0), (a1 - da * .30, .80), (a1, .55)]; V, F_, uv = [], [], []; m = len(S_); N = []
    for k in range(m):
        t = (S_[min(k + 1, m - 1)] - S_[max(k - 1, 0)]).normalized(); q = Vector((t.y, -t.x)); N.append(q if q.dot(S_[k] - c) > 0 else -q)
    du, dv, inc = r.random(), r.random(), r.uniform(-.006, .006); coin = [(r.uniform(.012, .034) if r.random() < .45 else 0) * usure for _ in range(4)]; ds = r.uniform(-.004, .006)
    for i, (a, f) in enumerate(A):
        for k in range(m):
            q = S_[k]; P = Vector((q.x * math.cos(a), q.x * math.sin(a), q.y)); g = noise.noise(P * 3.1 + Vector((graine, 0, 0))) * .0055 + noise.noise(P * 10) * .0028 + noise.noise(P * 31) * .0013; bord = min(k, m - 1 - k) / (m - 1); e = -arr * (1 - f) * 1.25 + g + ds + inc * (i / len(A) - .5)
            for z, (ia, ik) in enumerate(((0, 1), (0, m - 2), (len(A) - 1, 1), (len(A) - 1, m - 2))):
                d = math.hypot((a - A[ia][0]) * rm, L[k] - L[ik]); e -= coin[z] * math.exp(-(d / .045) ** 2)
            w = q + N[k] * e; V.append((w.x * math.cos(a), w.x * math.sin(a), w.y))
    k = m // 2; e = Vector(V[k + 1]) - Vector(V[k]); q = (Vector(V[5 * m + k]) - Vector(V[4 * m + k])).cross(Vector(V[5 * m + k + 1]) - Vector(V[4 * m + k])); g = math.atan2(V[4 * m + k][1], V[4 * m + k][0]); sens = 1 if q.dot(Vector((N[k].x * math.cos(g), N[k].x * math.sin(g), N[k].y))) > 0 else -1      # +1: the shell already looks outwards, no flip to come
    for i in range(len(A) - 1):
        for k in range(m - 1):
            q = (i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1); F_.append(q); uv.append([(A[t // m][0] * rm / T + du, L[t % m] / T + dv) for t in q])
    for i, sg in ((0, -1), (len(A) - 1, 1)):                                    # ends, each facet turned outwards even where the section folds back
        q = [Vector((math.hypot(V[i * m + k][0], V[i * m + k][1]), V[i * m + k][2], 0)) for k in range(m)]
        for t in tessellate_polygon([q]):
            w = (q[t[1]] - q[t[0]]).cross(q[t[2]] - q[t[0]]).z
            if abs(w) > 1e-9:
                t = t if w * sg * sens < 0 else t[::-1]; F_.append(tuple(i * m + k for k in t)); uv.append([(q[k].x / T + dv, q[k].y / T + du) for k in t])
    o = maille("bloc", V, F_, [mat], [0] * len(F_), uv); p = o.data.polygons[len(F_) // 2]; q = p.center; d = Vector((math.cos((a0 + a1) / 2) * c.x, math.sin((a0 + a1) / 2) * c.x, c.y))
    if (q - d).dot(p.normal) < 0:
        o.data.flip_normals()
    return lisser(o, 50)


def assise(n, z0, z1, R_, graine, fruit=.0, a0=0.0, na=5, mat="pierre_moulin"):
    """Ring of dressed blocks standing one beside the other, outer faces only."""
    r = random.Random(graine); J = [a0 + 2 * PI * (k + r.uniform(-.13, .13)) / n for k in range(n)]; J.append(J[0] + 2 * PI); w = .0032 / R_; h = z1 - z0
    return [voussoir([(R_ - .060, z1 - .004), (R_ - .012, z1 - .004), (R_ - .002, z1 - .016), (R_ + fruit * .3, z1 - h * .35), (R_ + fruit * .7, z1 - h * .7), (R_ + fruit, z0 + .016), (R_ + fruit - .010, z0 + .004), (R_ - .060, z0 + .004)], a + w, b - w, graine * 50 + k, na, mat=mat) for k, (a, b) in enumerate(zip(J, J[1:]))]


@objet((BX - 1.35, BY - 1.35, -.15), (BX + 1.45, BY + 1.35, .75), (5.9, .9, 1.75), (4.25, 2.8, .32), (5.0, .6, 2.6), angle=52)
def bassin_moulin():
    """Basin: a bed of slabs hollowed by the runner, a rim of nine curved stones on two courses, joints packed black with paste, one stone cut into a spout towards the press."""
    js = [.52 + 2 * PI * k / 4 for k in range(4)]; o = []
    def f(q, a):
        r, z = q; c, s_ = math.cos(a), math.sin(a); d = min(abs((a - t + PI) % (2 * PI) - PI) for t in js); return (r, z - .020 * math.exp(-((r - .60) / .20) ** 4) + .006 * noise.noise(Vector((r * c * 3, r * s_ * 3, 5))) + .0026 * noise.noise(Vector((r * c * 11, r * s_ * 11, 9))) - .010 * math.exp(-(d * max(r, .2) / .010) ** 2) * (r > .16))
    o.append(tourner(f, [(.0, .505), (.10, .505), (.135, .495), (.155, .452)] + [(r, ZB) for r in np.linspace(.20, .99, 17)], 112, "pierre_moulin", range(0, 20)))
    o.append(tourner(lambda q, a: (q[0], q[1] - .125 * (abs((a + PI) % (2 * PI) - PI) < .145 and q[1] > .5)), [(.998, .44), (1.008, .54), (1.028, .580), (1.12, .580), (1.143, .55), (1.143, .30), (1.150, .05), (1.156, -.12)], 96, "pate_olive", (2,)))      # paste packed in the joints
    r = random.Random(4); n = 9; J = [.112 + (2 * PI - .224) * (k + (r.uniform(-.10, .10) if 0 < k < n else 0)) / n for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(J, J[1:])):                                  # rim
        dz = r.uniform(-.006, .006); o.append(voussoir([(.945, .425), (.962, .455), (.978, .505), (.992, .565), (1.008, .592 + dz), (1.035, .608 + dz), (1.075, .612 + dz), (1.115, .606 + dz), (1.142, .588 + dz), (1.156, .555), (1.160, .49), (1.160, .42), (1.160, .350), (1.150, .334), (1.10, .334)], a + .003, b - .003, 40 + k, 10))
    o += assise(11, .104, .334, 1.160, 5, .008, .20); o += assise(12, -.13, .100, 1.168, 6, .012, .05)
    def bec(x, y, z):
        d = rbox(x, y, z, (1.115, 0, .435), (.185, .119 - .10 * np.clip(x - 1.17, 0, .2), .098 - .20 * np.clip(x - 1.17, 0, .2)), .020); d = scut(d, np.sqrt(y ** 2 + ((z - .545 + (x - .95) * .11) * 1.05) ** 2) - .074, .016); return d + .006 * bruit(x, y, z, 6) + .0024 * bruit(x, y, z, 20, 1)
    o.append(solide(bec, (.90, -.14, .31), (1.33, .14, .56), .0110, "pierre_moulin", 1500, "bec")); return [Piece("bassin_moulin", [sans_plis(q) for q in poser(o, (BX, BY, 0))], son="pierre", note="bec de sortie tourné vers le pressoir")]


@objet((BX - 1.05, BY - 1.05, .38), (BX + 1.05, BY + 1.05, .64), (5.2, 1.6, 1.35), (4.35, 2.75, .44), (5.0, .8, 2.2), angle=42, fond=("bassin_moulin",))
def pate_bassin():
    """What the last turn left: dried paste pushed into a double ridge, thin where the stone rolled, a fresher furrow over it."""
    n, m = 132, 26; V, uv, F_ = [], [], []; T = SIZE["pate_olive"]
    for j in range(m + 1):
        for i in range(n):
            a = 2 * PI * i / n; b = noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 4))); r0, r1 = .175 + .015 * b, .972 - .035 * abs(noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, 1)))); t = j / m; r = r0 + (r1 - r0) * t; h = .030 * math.exp(-((r - .335 - .02 * b) / .055) ** 2) + .046 * math.exp(-((r - .885 - .02 * b) / .060) ** 2) + .012; h *= .75 + .55 * noise.noise(Vector((r * 5 * math.cos(a), r * 5 * math.sin(a), 8))) + .35 * b; h += .004 * noise.noise(Vector((r * 24 * math.cos(a), r * 24 * math.sin(a), 2))); e = min(1, t * 9, (1 - t) * 7); V.append((r * math.cos(a), r * math.sin(a), ZB - .017 - .006 * (1 - e) + max(.0015, h) * e))
    for j in range(m):
        for i in range(n):
            q = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1]; F_.append(q); uv.append([(V[k][0] / T, V[k][1] / T) for k in q])
    return [Piece("pate_bassin", poser([maille("pate", V, F_, ["pate_olive"], [0] * len(F_), uv)], (BX, BY, 0)), son="terre", note="pâte d'olive sèche ; à remplacer par une pâte mouillée quand la meule a tourné")]


def meule_debout():
    """Runner stone about its own axis X, centre at 0: worn slightly round, chips along both edges, square eye lined with iron."""
    n = 120; r = random.Random(9); P_ = [(-EM / 2, q) for q in np.linspace(.085, RM - .055, 11)] + [(-EM / 2 + .004, RM - .032), (-EM / 2 + .014, RM - .013), (-EM / 2 + .034, RM - .002)] + [(x, RM + .004 * (1 - (x / .14) ** 2)) for x in (-.09, -.05, 0, .05, .09)]; P_ += [(-x, q) for x, q in P_[:14][::-1]]; m = n + 1; V, F_, uv, idx = [], [], [], []; ec = [(r.uniform(0, 6.28), r.choice((-1, 1)), r.uniform(.03, .10), r.uniform(.010, .030)) for _ in range(26)]
    for j, (x, q) in enumerate(P_):
        for i in range(m):
            a = 2 * PI * (i % n) / n; c, s_ = math.cos(a), math.sin(a); k = 1.0
            if j in (0, len(P_) - 1):                                                    # the eye is square
                k = min(1 / max(abs(c), abs(s_), .001), 1.30) * .80
            e = .0035 * noise.noise(Vector((x * 4, q * c * 5, q * s_ * 5))) + .0015 * noise.noise(Vector((x * 15, q * c * 17, q * s_ * 17))); dx = 0; dq = 0
            for a0, cote, w, p in ec:
                d = abs((a - a0 + PI) % (2 * PI) - PI) * RM
                if d < w * 2 and q > RM - .09 and x * cote > .05:
                    f_ = math.exp(-(d / w) ** 2 * 2) * p; b = math.exp(-((RM - q) / .035) ** 2); dq -= f_ * b * (abs(x) > .10); dx -= cote * f_ * .8 * b
            V.append((x + dx + (e if q < RM - .06 else 0) * (1 if x > 0 else -1), (q * k + dq + (e if q > RM - .06 else 0)) * c, (q * k + dq + (e if q > RM - .06 else 0)) * s_))
    Tf, Tp = SIZE["meule_flanc"], SIZE["pierre_moulin"]
    for j in range(len(P_) - 1):
        flanc = j < 11 or j > 20
        for i in range(n):
            q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i); F_.append(q); idx.append(0 if flanc else 1); uv.append([(.5 + V[k][1] / Tf * (1 if j < 12 else -1), .5 + V[k][2] / Tf) if flanc else ((k % m) / n * 4, .1 + V[k][0] / Tp) for k in q])
    o = maille("meule", V, F_, ["meule_flanc", "pierre_moulin"], idx, uv)
    if sum((p.center - Vector((0, p.center.y, p.center.z)) * .0).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    out = [o]
    for s in (-1, 1):                                                           # iron plates of the eye, with their lead
        c = plaque([rrect(.215, .215, .02, 3), [(-.058, -.058), (.058, -.058), (.058, .058), (-.058, .058)][::-1]], .008, .002, "fer_rouille"); c.data.transform(Matrix(((0, 0, s, s * (EM / 2 + .002)), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); out.append(c)
        for y in (-1, 1):
            for z in (-1, 1):
                out.append(tour([(0, .008), (.007, .0065), (.0115, .002), (.012, 0)], "fer_rouille", 8, (s * (EM / 2 + .006), y * .088, z * .088), (0, s * PI / 2, 0)))
    for i, (y, z, a, b) in enumerate(((0, .056, .112, .014), (0, -.056, .112, .014), (.056, 0, .014, .112), (-.056, 0, .014, .112))):      # wooden lining
        out.append(box((EM - .02, a, b), (0, y, z), "bois_huile", bev=.002))
    return out


@objet((BX - 2.7, BY - 2.7, .10), (BX + 2.7, BY + 2.7, 2.60), (6.9, .5, 1.75), (4.65, 2.6, 1.20), (5.8, .3, 2.7), angle=56, fond=("bassin_moulin", "pate_bassin"))
def meule_moulin():
    """The runner stone, its post, the arm the mule pulled, the scraper that brings the paste back, and a rope wound round the post that has nothing to do there."""
    zc = ZB - .012 + RM; xs = .60; M = K_A @ Tr(xs, 0, zc); p = []; r = random.Random(31)
    n = 26; A = []                                                              # post: hewn to eight sides, waisted where the rope runs
    for i in range(n + 1):
        z = .470 + (2.500 - .470) * i / n; q = .098 * (1 - .06 * i / n) * (1 - .08 * math.exp(-((z - 2.14) / .22) ** 4)); q = .052 if i == 0 else .060 if i == n else q; A.append([(q * k * math.cos(a) + .004 * noise.noise(Vector((z * 2, 1, 0))), q * k * math.sin(a) + .004 * noise.noise(Vector((z * 2, 9, 0))), z) for a in [2 * PI * j / 24 for j in range(24)] for k in [(math.cos(PI / 8) / math.cos((a + PI / 8) % (PI / 4) - PI / 8)) * (1 + .025 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 3))))]])
    f = loft(A, "bois_huile", (True, True), 30, False); d = f.data.uv_layers.active.data; T = SIZE["bois_huile"]
    for q in f.data.polygons:                                                   # grain upright
        for l in q.loop_indices:
            v = f.data.vertices[f.data.loops[l].vertex_index].co; a = math.atan2(v.y, v.x); ref = math.atan2(q.center.y, q.center.x); a += 2 * PI * round((ref - a) / (2 * PI)); d[l].uv = (a * .098 / T, v.z / T) if abs(q.normal.z) < .8 else (v.x / T, v.y / T)
    p.append(f)
    for z in (.60, 1.80, 2.44):
        p.append(tour(arrondi([(.1015, -.016), (.106, -.016), (.106, .016), (.1015, .016)], .002, 1), "fer_rouille", 24, (0, 0, z)))
    br = rondin((-.36, 0, zc), (RP, 0, zc + .01), .054, .046, 32, "bois_huile", 22, 14, .22, 3); p.append(br)      # arm
    for x in (xs - EM / 2 - .035, xs + EM / 2 + .035):                          # washers and pegs that hold the stone
        p.append(tour(arrondi([(.045, -.012), (.115, -.012), (.115, .012), (.045, .012)], .004, 1), "bois_huile", 22, (x, 0, zc), (0, PI / 2, 0))); p.append(rondin((x + (.026 if x > xs else -.026), .02, zc - .115), (x + (.028 if x > xs else -.028), -.015, zc + .12), .012, .010, int(x * 100), "bois_huile", 3, 7, .1, 0))
    for s in (-1, 1):
        p.append(ais((-.14, s * .075, zc + .055), (.14, s * .070, zc + .062), .045, .028, 33 + s, "bois_huile", 4, .1))      # wedges in the mortise
    p.append(ligature((.17, 0, zc), (1, 0, 0), (.060, .060), 4, .008, graine=34)); p.append(ligature((RP - .16, 0, zc + .01), (1, 0, 0), .050, 6, .008, graine=35))
    ha = [(RP - .16 + .0, .0, zc - .055), (RP - .16, .0, zc - .10), (RP - .13, 0, zc - .135), (RP - .10, 0, zc - .105)]; p.append(tube(spline(ha, 5), .0075, "fer_rouille", 7))
    pal = rondin((RP - .13, -.33, zc - .155), (RP - .125, .33, zc - .150), .026, .024, 36, "bois_huile", 9, 10, .25, 1); p.append(pal)      # swingletree, one trace still tied
    for y in (-.31, .31):
        p.append(ligature((RP - .128, y, zc - .152), (0, 1, 0), .025, 3, .005, "cuir_harnais", 37))
    P_ = [(RP - .12, .31, zc - .175), (RP - .10, .345, zc - .40), (RP - .12, .33, zc - .62), (RP - .06, .37, zc - .80), (RP - .10, .30, zc - .90)]; p.append(tube(spline(P_, 5), .010, "cuir_harnais", 6, flat=2.2))
    a0 = PI * .80; c, s_ = math.cos(a0), math.sin(a0); p.append(rondin((.05 * c, .05 * s_, .88), (.60 * c, .60 * s_, .585), .024, .020, 38, "bois_huile", 7, 9, .3, 1)); pa = ais((.36 * c + .10 * s_, .36 * s_ - .10 * c, .560), (.84 * c - .16 * s_, .84 * s_ + .16 * c, .560), .185, .026, 39, "bois_huile", 7, .3); p.append(pa)      # scraper
    q = p[-1]; ce = Vector((.60 * c - .03 * s_, .60 * s_ + .03 * c, .560)); ax = Vector((.48 * c - .26 * s_, .48 * s_ + .26 * c, 0)).normalized(); q.data.transform(Tr(ce) @ Matrix.Rotation(PI / 2 - .25, 4, ax) @ Tr(-ce))
    n = 13; R_ = .098; P_ = []                                                  # the rope: turns laid side by side, a second layer started
    for i in range(n * 14 + 1):
        a = -2 * PI * i / 14; k = i / 14; c2 = k if k < 9 else 18 - k; q = R_ * .93 + .011 + (0 if k < 9 else .018); P_.append((q * math.cos(a), q * math.sin(a), 2.020 + c2 * .0205 + .002 * math.sin(i * 1.7)))
    p.append(tube(P_, .0098, "corde_alfa", 6)); poser(p, M=K_A); e = poser(meule_debout(), M=M)
    return [Piece("moulin_axe", p, "ouvrant", (BX, BY, 0), (0, 0, 1), -360, masse=95, son="bois", note="tourne dans les deux sens, sans limite ; course négative = sens des aiguilles vu de dessus = la corde se déroule et la vis descend. Le collier de cuir est resté attaché", contact=("moulin_meule", "bassin_moulin", "pate_bassin", "moulin_charpente")),
            Piece("moulin_meule", e, "ouvrant", tuple(M.translation), (math.cos(TH0), math.sin(TH0), 0), 360, masse=950, son="pierre", note="enfant de moulin_axe ; roule autour de la flèche : 0,97 tour par tour de piste (0,60 m de l'axe, rayon 0,62 m)", contact=("moulin_axe", "bassin_moulin", "pate_bassin"))]


# ------------------------------------------------------------------ the press
def filet(R_, pas, h, z0, z1, mat, n=22, k=7, dedans_=False):
    """Wooden screw cut by hand: rounded V thread, slightly uneven. dedans_: the nut."""
    V, F_, uv = [], [], []; nz = int((z1 - z0) / pas * k); m = n + 1; T = SIZE[mat]
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        for i in range(m):
            a = 2 * PI * i / n; t = ((z / pas - i / n) % 1); d = abs(t * 2 - 1); d = d * d * (3 - 2 * d); f = min(1, (z - z0) / pas * 1.2, (z1 - z) / pas * 1.2) if not dedans_ else 1; q = R_ - h * (1 - d) * f - h * (1 - f) + .0012 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, z * 9))) * (i < n); q = R_ - h * (1 - d) * f - h * (1 - f) + .0012 * noise.noise(Vector((math.cos(2 * PI * (i % n) / n) * 3, math.sin(2 * PI * (i % n) / n) * 3, z * 9))); V.append((q * math.cos(a), q * math.sin(a), z)); uv.append((i / n * 2 * PI * R_ / T, z / T))
    F_ = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)[::-1 if dedans_ else 1] for j in range(nz) for i in range(n)]; return maille("filet", V, F_, [mat], [0] * len(F_), [[uv[q] for q in f] for f in F_])


def vis_bois():
    """The screw as it stands in the press: point down at 0, bored head, then a metre of thread. Olive wood, dia 15 cm."""
    o = [filet(.0750, .046, .0165, .375, 1.40, "bois_huile")]; A = [(0, 0), (.030, .000), (.036, .006), (.038, .030), (.095, .046), (.112, .058), (.118, .075), (.118, .300), (.110, .318), (.092, .330), (.0735, .345), (.0640, .372), (.0600, .380)]
    def f(x, y, z):
        q = np.sqrt(x * x + y * y); d = np.full(np.broadcast(x, y, z).shape, -1.0, np.float32); pr = np.interp(z, [a[1] for a in A[1:]], [a[0] for a in A[1:]]); d = np.maximum(q - pr, np.maximum(-z, z - .378)) * .75; d = np.maximum(d, -np.maximum(np.sqrt((z - .150) ** 2 + y ** 2) - .031, -1)); d = np.maximum(d, -np.maximum(np.sqrt((z - .235) ** 2 + x ** 2) - .031, -1)); return d + .0016 * bruit(x, y, z, 14)
    t = solide(f, (-.13, -.13, -.01), (.13, .13, .39), .0062, "bois_huile", 5200, "tete"); T = SIZE["bois_huile"]; d = t.data.uv_layers.active.data if t.data.uv_layers.active else t.data.uv_layers.new(name="UVMap").data
    for q in t.data.polygons:
        c = q.center; ref = math.atan2(c.y, c.x); plat = abs(q.normal.z) > .75
        for l in q.loop_indices:
            v = t.data.vertices[t.data.loops[l].vertex_index].co; a = math.atan2(v.y, v.x); a += 2 * PI * round((ref - a) / (2 * PI)); d[l].uv = (v.x / T + .3, v.y / T * .3) if plat else (a * .118 / T, v.z / T)
    t["uv"] = 1; o.append(t); o.append(tour([(0, 1.402), (.052, 1.400), (.058, 1.392)], "bois_coupe", 20))
    for z in (.085, .290):
        o.append(tour(arrondi([(.1175, -.013), (.1215, -.013), (.1215, .013), (.1175, .013)], .0015, 1), "fer_rouille", 30, (0, 0, z)))
    return o


@objet((BX, FM - .35, 2.0), (VX + .35, FM + .35, FAITE + .15), (4.6, 1.2, 1.5), (VX, FM, 3.20), (5.2, 3.9, 2.2), angle=40, haut=True, expo=.8, fond=("moulin_charpente",))
def vis_moulin():
    """The missing screw of the press, hung head up under the ridge by somebody who did not want oil to be made. Its rope runs over a wooden pulley and down to the post of the mill."""
    v = vis_bois(); L = 1.40; poser(v, M=Tr(VX, FM, VZ + L) @ Rx(PI)); zp = FAITE - .43; r = random.Random(5); o = []; k = VZ + L       # turned over: its point is up, the thread down
    co = [ligature((VX, FM, k - .345), (0, 0, 1), .068, 4, .0098, graine=51)]
    for s in (-1, 1):
        co.append(tube(spline([(VX + s * .076, FM, k - .335), (VX + s * .124, FM + .01, k - .22), (VX + s * .110, FM, k - .06), (VX + s * .040, FM, k + .03), (VX + .004 * s, FM, k + .075)], 5), .0098, "corde_alfa", 7))
    co.append(tube([(VX, FM, k + .06), (VX, FM, zp - .02)], .0098, "corde_alfa", 7)); a = Vector((BX + .110 * math.sin(.4), BY + .10, 2.16)); b = Vector((VX - .135, FM, zp + .01)); P_ = [a.lerp(b, t) - Vector((0, 0, .06 * math.sin(PI * t))) for t in np.linspace(0, 1, 12)]; co.append(tube([tuple(q) for q in P_] + [(VX - .067 + .072 * math.cos(t), FM, zp + .072 * math.sin(t)) for t in np.linspace(2.35, 0, 8)], .0098, "corde_alfa", 7))
    cx = VX - .067; rou = tour(arrondi([(.010, -.020), (.080, -.020), (.080, -.013), (.063, -.004), (.063, .004), (.080, .013), (.080, .020), (.010, .020)], .002, 1), "bois_huile", 28, (cx, FM, zp), (PI / 2, 0, 0)); o.append(rou)
    for s in (-1, 1):
        o.append(box((.034, .008, .30), (cx, FM + s * .030, zp + .055), "fer_rouille", bev=.0015))
    o.append(box((.034, .068, .008), (cx, FM, zp + .205), "fer_rouille", bev=.0015)); o.append(tube([(cx, FM - .045, zp), (cx, FM + .045, zp)], .008, "fer_rouille", 10)); o += [ligature((cx, FM, FAITE - .148), (1, 0, 0), (.150, .150), 3, .0105, graine=52)]; o.append(tube(spline([(cx, FM, zp + .200), (cx + .03, FM - .02, zp + .24), (cx, FM - .10, FAITE - .20), (cx, FM - .150, FAITE - .15)], 5), .0105, "corde_alfa", 7))
    return [Piece("vis_moulin", v, "libre", (VX, FM, VZ + L), masse=24, son="bois", rot=(180, 0, 0), note="vis du pressoir, pendue la tête en haut. Sa place une fois trouvée : origine à (%.2f, %.2f, 1.12), rotation 0, dans le pressoir ; elle descend de 4,6 cm par tour" % (PX, PY)), Piece("corde_vis", co, son="corde", note="à refaire en câble dans Unreal : elle suit la vis quand l'axe tourne"), Piece("poulie_moulin", o, son="bois")]


@objet((7.80, 1.75, -.12), (9.30, 4.05, 2.85), (5.7, 1.2, 1.7), (8.5, 2.9, 1.12), (6.4, .8, 2.6), angle=50, haut=True, fond=("bacs_moulin", "scourtins_bas", "scourtin_cheveux", "scourtins_haut"))
def pressoir():
    """Two oak posts, a nut beam as thick as a man, tapped by hand; the round stone table with its gutter; the ram board and its blocks waiting for a screw that is not there."""
    o = []; p2 = lambda a, b, w, e, g, m="bois_huile": ais(a, b, w, e, g, m, 14, .05)
    for s in (-1, 1):
        y = PY + s * .80; o.append(p2((PX, y, -.10), (PX + .006, y + s * .008, 2.74), .27, .235, 90 + s)); o.append(taille((PX, y, .06), (.24, .21, .09), 92 + s, .02, "pierre_moulin", 380))
    def ecrou(x, y, z):
        d = rbox(x, y, z, (0, 0, 0), (.185, 1.12, .205), .018); d = d + .006 * bruit(x, y, z, 5) + .0028 * bruit(x, y, z, 16, 1); d = np.maximum(d, -(np.sqrt(x * x + y * y) - .0715)); d = np.maximum(d, (np.abs(x) + np.abs(z)) * .7071 - .262)
        return d
    e = solide(ecrou, (-.20, -1.14, -.22), (.20, 1.14, .22), .0165, "bois_huile", 5200, "ecrou"); T = SIZE["bois_huile"]; uv = (e.data.uv_layers.active or e.data.uv_layers.new(name="UVMap")).data
    for q in e.data.polygons:                                                   # grain along the beam
        n = q.normal
        for l in q.loop_indices:
            v = e.data.vertices[e.data.loops[l].vertex_index].co; uv[l].uv = ((v.x if abs(n.z) > abs(n.x) else v.z) / T + .4, v.y / T) if abs(n.y) < .8 else (v.x / T, v.z / T * .3)
    e["uv"] = 1; o.append(poser([e], (PX, PY, 1.955))[0]); fi = filet(.0785, .046, .0165, -.200, .200, "bois_huile", dedans_=True); o.append(poser([fi], (PX, PY, 1.955))[0])
    for s in (-1, 1):                                                           # tenons, keys and iron bands of the nut beam
        for x in (-.095, .095):
            o.append(ais((PX + x, PY + s * 1.0, 1.70), (PX + x, PY + s * 1.0, 2.22), .055, .030, 95 + s + int(x * 50), "bois_huile", 5, .1))
        o.append(cadre_fer(PX, PY + s * .30, 1.955, .192, .212)); o.append(p2((PX, PY + s * .80, 2.58), (PX, PY + s * .80, 2.60), .1, .1, 97) if False else None)
    o.append(p2((PX, PY - 1.06, 2.60), (PX + .01, PY + 1.06, 2.62), .22, .15, 98)); o.append(p2((PX - .02, PY - 1.0, .20), (PX - .02, PY + 1.0, .20), .24, .20, 99))
    tb = tourner(lambda q, a: (q[0] * (1 + .010 * math.sin(a * 3 + 1) + .006 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, q[1] * 6)))), q[1] - (.050 * math.exp(-((((a - PI + PI) % (2 * PI)) - PI) / .10) ** 4) if .40 < q[0] < .53 and q[1] > .40 else 0) + .0025 * noise.noise(Vector((q[0] * math.cos(a) * 9, q[0] * math.sin(a) * 9, 1)))), [(0, .500), (.10, .500), (.20, .500), (.30, .499), (.355, .497), (.372, .487), (.385, .462), (.410, .455), (.435, .462), (.448, .488), (.465, .499), (.500, .499), (.522, .490), (.533, .468), (.535, .43), (.530, .36), (.515, .325), (.44, .31)], 96, "pierre_moulin", list(range(0, 5)) + [7, 9, 10]); o.append(poser([tb], (PX, PY, 0))[0])
    o.append(taille((PX - .60, PY, .425), (.115, .070, .035), 100, .016, "pierre_moulin", 420, .030)); o.append(poser([tourner(lambda q, a: q, [(.44, .34), (.448, .30), (.452, -.08)], 40, "pate_olive")], (PX, PY, 0))[0]); o += poser(assise(7, .162, .335, .462, 7, .004, .3, 5) + assise(8, -.10, .158, .470, 8, .010, 0, 5), (PX, PY, 0))
    m = [p2((PX, PY - .70, 1.060), (PX, PY + .70, 1.062), .30, .115, 101)]; m.append(tour(arrondi([(.040, 1.128), (.040, 1.118), (.085, 1.114), (.092, 1.124), (.088, 1.132), (.044, 1.134)], .003, 1), "fer_rouille", 26, (PX, PY, 0)))      # ram
    m += [p2((PX + x, PY - .27, .950), (PX + x, PY + .27, .952), .11, .100, 102 + i) for i, x in enumerate((-.13, .13))]; m.append(poser([tourner(lambda q, a: (q[0] * (1 + .012 * math.sin(2 * a)), q[1] + .002 * noise.noise(Vector((q[0] * math.cos(a) * 9, q[0] * math.sin(a) * 9, 3)))), [(0, .898), (.16, .898), (.300, .897), (.318, .890), (.322, .872), (.318, .846), (.30, .840), (0.01, .840)], 44, "bois_huile", (0, 1, 2, 5, 6))], (PX, PY, 0))[0])
    return [Piece("pressoir", o, son="bois", note="le trou de la traverse attend la vis (vis_moulin)"), Piece("mouton_pressoir", m, "ouvrant", (PX, PY, 1.0), (0, 0, -1), .14, False, masse=40, son="bois", note="descend avec la vis et écrase la pile de scourtins", contact=("scourtins_haut", "pressoir"))]


def cadre_fer(x, y, z, a, h):
    """Iron band round a beam that runs along Y."""
    c = math.sqrt(2) * .262; P_ = [(a, -(c - a)), (a, c - a), (c - h, h), (-(c - h), h), (-a, c - a), (-a, -(c - a)), (-(c - h), -h), (c - h, -h)]; A = [[(x + p * k, y + d, z + q * k) for p, q in P_] for k, d in ((1.0, -.019), (1.028, -.017), (1.028, .017), (1.0, .019))]; return loft(A, "fer_rouille", (False, False), 25)


def affaisse(a, q, g):
    """How much a mat of the pile sinks at angle a: shared by the neighbours, so that the layers follow each other."""
    return .016 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, g * .22))) * min(1, q / .25)


def natte(z, R_, ep, graine, mat="scourtin", haut_=True, bas_=False, n=40, jeu=.012):
    """One press mat lying at height z: limp edge, crushed, a lip of paste squeezed out in places."""
    r = random.Random(graine); dx, dy, rot = r.uniform(-jeu, jeu), r.uniform(-jeu, jeu), r.uniform(0, 6.28); T = SIZE[mat]; V, F_, uv, idx = [], [], [], []; rows = ([(.043, ep), (.12, ep), (.20, ep * 1.02), (.27, ep)] if haut_ else [(.27, ep)]) + [(.310, ep * .96), (.323, ep * .78), (.328, ep * .5), (.323, ep * .22), (.310, .002)] + ([(.20, 0), (.043, 0)] if bas_ else []); m = n
    for q, h in rows:
        for i in range(m):
            a = 2 * PI * i / m; w = noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, graine * 1.3))); k = R_ / .325 * (1 + (.030 * w + .010 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, graine)))) * (q > .25)); V.append((dx + q * k * math.cos(a), dy + q * k * math.sin(a), z + h - .006 * abs(w) * (q > .3) + affaisse(a, q, graine)))
    ne = next(j for j, (q, h) in enumerate(rows) if q > .30)
    for j in range(len(rows) - 1):
        for i in range(m):
            q = (j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m); F_.append(q); bord = ne <= j < ne + 4; idx.append(int(bord))
            if bord:
                uv.append([(((i + (k % m != i)) / m) * 9, .10 + (k // m - ne) * .012 / .24) for k in q])
            else:
                c, s_ = math.cos(rot), math.sin(rot); uv.append([(.5 + ((V[k][0] - dx) * c - (V[k][1] - dy) * s_) / T * .325 / R_ * .97, .5 + ((V[k][0] - dx) * s_ + (V[k][1] - dy) * c) / T * .325 / R_ * .97) for k in q])
    o = maille("natte", V, F_, [mat, "tresse_huile" if mat == "scourtin" else "cheveux_feutres"], idx, uv)
    if o.data.polygons[(0 if haut_ else 1) * m].normal.z < -.5:
        o.data.flip_normals()
    return o


def boudin(z, R_, graine):
    """Paste squeezed out between two mats: lumps and gaps."""
    n = 46; V, F_ = [], []
    for i in range(n):
        a = 2 * PI * i / n; w = max(.0, noise.noise(Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, graine * 2.1))) + .35); e = .004 + .013 * w; q = R_ - .010 + .016 * w
        for k in range(5):
            t = PI * k / 4 - PI / 2; V.append(((q + e * .9 * math.cos(t)) * math.cos(a), (q + e * .9 * math.cos(t)) * math.sin(a), z + e * .55 * math.sin(t) + affaisse(a, .3, graine - 29.5)))
    F_ = [(i * 5 + k, ((i + 1) % n) * 5 + k, ((i + 1) % n) * 5 + k + 1, i * 5 + k + 1) for i in range(n) for k in range(4)]; o = make("boudin", V, F_, "pate_olive", True); boxuv(o); return o


@objet((8.10, 2.45, .45), (9.00, 3.35, .90), (7.35, 1.95, 1.05), (8.55, 2.90, .68), (7.6, 1.5, 1.6), angle=30, fond=("pressoir",))
def scourtins_pressoir():
    """The last load, never pressed: thirteen mats of esparto full of paste, and one that is not esparto."""
    z = .500; bas_, haut_, cheveu = [], [], []; r = random.Random(7)
    for i in range(12):
        ep = r.uniform(.0225, .0275); cible = cheveu if i == 7 else bas_ if i < 7 else haut_; cible.append(natte(z, .322 + r.uniform(-.006, .008), ep, 110 + i, "scourtin_cheveux" if i == 7 else "scourtin", i in (6, 7, 11), i in (7, 8), jeu=.014))
        if i < 11:
            (cheveu if i == 7 else cible).append(boudin(z + ep + .001, .322, 140 + i))
        z += ep + .0035
    poser(bas_ + haut_ + cheveu, (PX, PY, 0)); print("   pile jusqu'a %.3f" % z); M = [Piece("scourtins_bas", bas_, son="corde", note="sept scourtins pleins de pâte"), Piece("scourtin_cheveux", cheveu, "libre", masse=1.6, son="corde", note="tressé en cheveux de femmes ; on ne le voit qu'en défaisant la pile"), Piece("scourtins_haut", haut_, son="corde", note="descend et s'écrase avec mouton_pressoir")]; return M


@objet((7.10, 2.20, -.50), (8.25, 4.45, .55), (5.9, 1.9, 1.75), (7.65, 3.30, .15), (6.3, 4.9, 2.2), angle=36)
def bacs_moulin():
    """Two settling tanks joined by a notch: the oil floats, the black water stays below and leaves by a plug."""
    def f(x, y, z):
        d = rbox(x, y, z, (7.66, 3.32, .10), (.39, .92, .28), .028) + .007 * bruit(x, y, z, 6) + .003 * bruit(x, y, z, 19, 1)
        for y0, y1, zb in ((2.52, 3.24, -.26), (3.38, 4.12, -.26)):
            d = scut(d, rbox(x, y, z, (7.66, (y0 + y1) / 2, zb + .40), (.275, (y1 - y0) / 2, .40), .05), .018)
        d = scut(d, rbox(x, y, z, (7.74, 3.31, .36), (.055, .12, .085), .02), .012); return scut(d, rbox(x, y, z, (8.02, 2.90, .40), (.14, .055, .045), .02), .014)
    o = [solide(f, (7.24, 2.36, -.20), (8.08, 4.28, .42), .0165, "pierre_moulin", 9000, "bacs")]
    def g(x, y, z):                                                             # the pits go down into the ground: inside faces only
        return None
    for y0, y1 in ((2.52, 3.24), (3.38, 4.12)):
        a = [(7.392, y0 + .006), (7.928, y0 + .006), (7.928, y1 - .006), (7.392, y1 - .006)]; V = [(x, y, z) for z in (-.17, -.262) for x, y in a]; q = make("fond", V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], "pierre_moulin"); boxuv(q); c = Vector((7.66, (y0 + y1) / 2, -.1))
        if sum((c - p.center).dot(p.normal) for p in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(q)
    o.append(rondin((7.30, 3.95, .03), (7.13, 3.97, .025), .026, .022, 120, "bois_huile", 4, 10, .1, 0)); o.append(ligature((7.24, 3.958, .028), (1, 0, 0), .025, 3, .006, "jute", 121))
    def nap(y0, y1, z, mat, nom):
        X, Y = lignes(7.375, 7.945, .05), lignes(y0 - .012, y1 + .012, .05); return nappe(nom, lambda x, y: np.zeros_like(x) + z, X, Y, mat)
    P_ = [Piece("bacs_moulin", o, son="pierre", note="cavités comprises : ne pas laisser le sol les boucher"), Piece("huile_bac_1", [nap(2.52, 3.24, .045, "huile_rance", "h1")], son="huile", note="vieille huile"), Piece("huile_bac_2", [nap(3.38, 4.12, .085, "huile_rance", "h2")], son="huile")]
    return P_


def coulee_bec(mat, r_, z1, graine):
    """What runs from the table into the first tank: a sheet over the lip, a rope of liquid that thins and wavers."""
    P_ = [(PX - .43, PY, .468), (PX - .52, PY, .463), (PX - .62, PY + .002, .455), (PX - .705, PY, .440), (PX - .735, PY - .002, .400), (PX - .748, PY + .003, .30), (PX - .752, PY - .002, z1 - .01)]; S_ = spline(P_, 6); n = len(S_); R_ = [r_ * (1.6 - .9 * min(1, i / (n * .55))) for i in range(n)]; a = tube(S_, R_, mat, 9, flat=1.0); an = tourner(lambda q, t: (q[0] * (1 + .03 * math.sin(3 * t + graine)), q[1]), [(.360, .470), (.385, .468), (.41, .4675), (.436, .468)], 60, mat, (0, 1, 2)); return [a, poser([an], (PX, PY, 0))[0]]


@objet((7.35, 2.40, -.05), (9.05, 3.40, .55), (6.6, 1.9, 1.15), (7.95, 2.92, .28), (6.9, 1.4, 1.7), angle=32, fond=("pressoir", "bacs_moulin", "scourtins_bas", "scourtin_cheveux", "scourtins_haut", "mouton_pressoir"))
def jus_moulin():
    """First comes the water of the fruit, dark red."""
    X, Y = lignes(7.375, 7.945, .05), lignes(2.508, 3.252, .05); return [Piece("jus_moulin", coulee_bec("jus_olive", .013, .105, 1) + [nappe("jus", lambda x, y: .100 + .004 * np.exp(-((x - 7.80) ** 2 + (y - PY) ** 2) / .004), X, Y, "jus_olive")], son="eau", note="masqué au départ ; paraît quand on presse. Faire défiler la matière le long du filet")]


@objet((7.35, 2.40, -.05), (9.05, 3.40, .55), (6.6, 1.9, 1.15), (7.95, 2.92, .28), (6.9, 1.4, 1.7), angle=32, fond=("pressoir", "bacs_moulin", "scourtins_bas", "scourtin_cheveux", "scourtins_haut", "mouton_pressoir"))
def huile_moulin():
    """Then the oil."""
    X, Y = lignes(7.375, 7.945, .05), lignes(2.508, 3.252, .05); return [Piece("huile_moulin", coulee_bec("huile_neuve", .0085, .145, 2) + [nappe("huile", lambda x, y: .140 + .003 * np.exp(-((x - 7.80) ** 2 + (y - PY) ** 2) / .004), X, Y, "huile_neuve")], son="huile", note="masquée au départ ; remplace jus_moulin. On y remplit la jarre à huile des lampes")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
