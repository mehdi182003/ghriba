"""The lane in front of the house and what is seen from it, for Unreal: ground, dry-stone walls, olive tree, electric pole, covered car, hills, snow on the ridge. Same rules as objets_facade.py, same folder (facade/).

usage: objets_rue.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_facade import *
from objets_jardin import Feuillage
from formes import tissu
import textures_facade as tf

AVANT = set(ATELIER)
lieu("facade")
formes.FIN = .006
WOOD.update({"ecorce_ancienne", "poteau_bois"})
MR, XR, YR, YT, YJ = -6.20, 11.50, 13.45, -.45, 2.90           # walls: far side of the lane, east of the yard lane, its end, bank of the lane, garden
XA0, XA1 = -13.2, 18.6                                         # ends of the lane
OL = (5.45, -5.32)                                             # olive tree
PO = (-1.95, -5.72)                                            # electric pole
AUTOUR_F.update({k: ("muret_rue_ouest", "muret_rue_est", "terrain_proche") for k in ("olivier", "poteau_rue", "voiture_bachee", "rue_sol", "cailloux_rue", "herbes_rue", "eboulis_rue", "barriere_rue", "muret_rue_ouest", "muret_rue_est", "flaques_rue")})
AUTOUR_F.update({k: ("mur_ruelle", "mur_talus", "terrain_proche") for k in ("mur_ruelle", "mur_talus")}, mur_jardin=("terrain_proche",))
AUTOUR_F.update({k: ("terrain_proche", "terrain_loin", "montagne_fond", "village_loin", "oliviers_versant", "muret_rue_ouest", "muret_rue_est", "olivier", "olivier_feuilles") for k in ("terrain_proche", "terrain_loin", "montagne_fond", "village_loin", "oliviers_versant")})


def bloc(t, g, plat=.6, tris=90):
    """Loose stone of bare rock, its drawing taken anywhere on the sheet."""
    q = gravat(t, g, "rocher", plat, tris); r = random.Random(g * 7 + 3); boxuv(q, SIZE["rocher"], (r.random(), r.random())); q["uv"] = 1; return q


def rampe(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def terrain(x, y):
    """Ground beyond the walls: the hill climbs to the north, falls to the south into the valley, and rises again on the other side."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.broadcast_arrays(x, y); x, y = b; s = MR - .1 - y; sud = np.interp(s, [0, .8, 6, 30, 95, 118, 190, 270, 340], [-1.25, -1.5, -2.5, -11.5, -36, -38, -14, 10, 18])
    route = -.46 + .012 * np.clip(x, -30, 30); w = rampe((x - 4) / 3); nord = (-.35 + .30 * np.maximum(0, y - 19.2)) * (1 - w) + (1.12 + .05 * np.maximum(0, x - XR) + .045 * np.maximum(0, y - 2) + .26 * np.maximum(0, y - YR) + .22 * (y > YR)) * w; nord = nord - .06 * np.maximum(0, -7 - x)
    lar = .02 + 1.8 * np.maximum(rampe((x - XA1 + .2) / 2), rampe((XA0 + .2 - x) / 2)); bas = np.where(x > 4, YT, YJ - .02); k = rampe((y - bas) / lar); z = np.where(s > 0, sud + route + .46, route * (1 - k) + nord * k)
    loin = rampe(np.maximum.reduce([s - 1, x - XA1, XA0 - x, y - 20]) / 25); return z + .10 * bz(b, .35, 51) + .045 * bz(b, 1.3, 53) + loin * (2.6 * bz(b, .022, 55) + .9 * bz(b, .07, 57)) + .012 * bz(b, 5, 59)


def dehors(x, y):
    """True where the ground beyond the walls shows: not in the lane, not under the house."""
    if XA0 < x < XA1 and MR - .02 < y < (YT if x > XR else YJ):
        return False
    if FXW - .02 < x < XR and y > YT and y < (YR if x > 3.6 else 18.9) and not (x > XR):
        return x < 3.6 and x < -4.7 and y > CY1
    return True


# ------------------------------------------------------------------ ground
@objet((XA0 - .1, MR - .2, -1.0), (XA1 + .1, YR + .2, .35), (-2.4, -5.2, 1.6), (3.2, -2.6, -.4), (-1.5, -1.6, 3.2), angle=62, expo=.5)
def rue_sol():
    """Lane of the village after three days of rain: ruts, stones, mud thrown against the walls."""
    X, Y = lignes(XA0, XA1, .112, [FXO + .05, FXE - .05, XR + .06]), lignes(MR - .12, YR + .10, .112, [FY + .05, FYS + .06, YT + .06])
    g = lambda x, y: y < FY + .05 or (x < FXO + .05 and y < (FYS + .06 if x > FXW else YJ + .08)) or (FXE - .05 < x < XR + .06)
    def garde(x, y):
        return g(x, y) and not (x > XR + .06 and y > YT + .06)
    return [Piece("rue_sol", [nappe("rue", sol, X, Y, "rue_terre", garde, 34000)], son="boue", note="rue, renfoncement devant le salon et ruelle jusqu'au portail de la cour")]


@objet((-5.6, -4.6, -.60), (9.6, .8, -.25), (.6, -4.9, 1.2), (2.35, -2.78, -.42), (3.8, -.9, 1.6), angle=34, expo=.5)
def flaques_rue():
    o = []
    for cx, cy, a, c, p in FLAQUES:
        z = niveau(cx, cy, p); n = 30; V = [(cx, cy, z)] + [(cx + 1.30 * a * math.cos(t) * k, cy + 1.30 * c * math.sin(t) * k, z) for k in (.5, 1) for t in np.arange(n) * 2 * PI / n]; F_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]; T = SIZE["eau_flaque"]; o.append(make("eau", V, F_, "eau_flaque", True, [(v[0] / T, v[1] / T) for v in V]))
    return [Piece("flaques_rue", o, son="eau", note="surface de l'eau, sans collision ; reflète la lune et le lampadaire")]


@objet((-26, -18, -9), (32, 29, 9), (-6.5, -2.2, 2.9), (10, -12, -1.5), "lune", angle=74, expo=.6)
def terrain_proche():
    X, Y = lignes(-24, 30, .60, [XA0, XA1, FXW - .02, XR, -4.7, 3.6]), lignes(-17, 27, .60, [MR - .02, YT, YJ, YR, CY1, 18.9]); f = lambda x, y: terrain(x, y); return [Piece("terrain_proche", [nappe("terrain", f, X, Y, "cour_terre", dehors, 9000)], son="terre", note="derrière les murets : le joueur n'y va pas")]


@objet((-210, -350, -60), (210, 150, 70), (-6.5, -2.2, 2.9), (22, -60, -4), "lune", angle=78, expo=.6)
def terrain_loin():
    e = lambda a, b, n, k: [a + (b - a) * (i / n) ** k for i in range(n + 1)]; X = sorted(set([round(-v, 3) for v in e(20, 200, 26, 1.5)] + [round(v, 3) for v in np.linspace(-20, 26, 16)] + [round(v, 3) for v in e(26, 200, 26, 1.5)])); Y = sorted(set([round(-v, 3) for v in e(13, 340, 62, 1.25)] + [round(v, 3) for v in np.linspace(-13, 23, 14)] + [round(v, 3) for v in e(23, 140, 22, 1.3)]))
    return [Piece("terrain_loin", [nappe("terrain", lambda x, y: terrain(x, y) - .30 * ((x > -23) & (x < 29) & (y > -16) & (y < 26)), X, Y, "versant", lambda x, y: not (-20 < x < 26 and -13 < y < 23), 12000)], son="", note="versant, vallée et colline d'en face ; décor, sans collision")]


@objet((-1500, -2100, -80), (1500, -380, 860), (-6.5, -2.2, 2.9), (120, -900, 190), "lune", angle=70, expo=.6)
def montagne_fond():
    """The ridge of the Djurdjura, 1 to 2 km off, reduced to what is seen from the lane."""
    h, _ = tf.relief_montagne(); n = h.shape[0]; X, Y = np.linspace(-1450, 1450, 190), np.linspace(-2050, -400, 90); u = lambda x: (x + 1450) / 2900; v = lambda y: (-400 - y) / 1650; from scipy.ndimage import map_coordinates
    f = lambda x, y: -60 + 900 * map_coordinates(h, [np.clip((1 - v(y)) * n, 0, n - 1), np.clip(u(x) * n, 0, n - 1)], order=1); o = nappe("montagne", f, X, Y, "montagne", None, 20000); lay = o.data.uv_layers.active
    for l in o.data.loops:
        p = o.data.vertices[l.vertex_index].co; lay.data[l.index].uv = (u(p.x), v(p.y))
    o["uv"] = 1; return [Piece("montagne_fond", [o], son="", note="décor lointain ; à noyer dans la brume, sans collision ni ombre")]


@objet((-120, -290, -45), (140, -110, 45), (-6.5, -2.2, 2.9), (18, -205, 2), "lune", angle=30, expo=.8)
def village_loin():
    """The next village, on the other side of the valley: a few houses, and five windows still lit."""
    r = random.Random(711); o = []; pris = []
    for i in range(60):
        x, y = 26 + r.gauss(0, 26), -203 + r.gauss(0, 13)
        if any(math.hypot(x - a, y - b) < 9.5 for a, b in pris) or len(pris) > 25:
            continue
        pris.append((x, y)); w, d, h = r.uniform(6, 10), r.uniform(5, 7), r.uniform(3.2, 6.2); z = float(terrain(x, y)); a = r.uniform(-.3, .3); G = Tr(x, y, z - 1.5) @ Rz(a); q = box((w, d, h + 1.5), (0, 0, (h + 1.5) / 2), "facade_chaux", bev=0); t = loft([[(s * (w / 2 + .3), -d / 2 - .4, h + 1.4), (s * (w / 2 + .3), 0, h + 1.5 + d * .24), (s * (w / 2 + .3), d / 2 + .4, h + 1.4)] for s in (-1, 1)], "tuile_canal", (True, True), 20)
        boxuv(q); boxuv(t); o += poser([q, t], M=G)
        for k in range(3):
            lit = len(pris) in (2, 5, 9, 14, 20) and k == 1; fx, fz = (k - 1) * w * .30, 1.5 + h * .55; o += poser([box((.9, .06, 1.1), (fx, d / 2 + .02, fz), "ampoule" if lit else "noir", bev=0)], M=G)
    return [Piece("village_loin", o, son="", note="décor ; cinq fenêtres éclairées (matière « ampoule »)")]


@objet((-200, -345, -60), (200, 140, 75), (-6.5, -2.2, 2.9), (14, -45, -4), "lune", angle=62, expo=.6)
def oliviers_versant():
    """Olive groves of the slopes: two crossed cards for each tree."""
    r = random.Random(721); V, F_, U = [], [], []; pris = []
    for i in range(2600):
        if len(pris) >= 520:
            break
        k = r.random(); x, y = r.uniform(-150, 160), (-r.uniform(17, 95) if k < .50 else -r.uniform(120, 300) if k < .85 else r.uniform(28, 110))
        if any(abs(x - a) < 5 and math.hypot(x - a, y - b) < 5 for a, b in pris) or (y > -230 and y < -180 and abs(x - 26) < 45) or (abs(x - 4) < 9 and -24 < y < 0):
            continue
        pris.append((x, y)); h = r.uniform(4.2, 6.8); z = float(terrain(x, y)) - .25; c = r.randrange(4); a0 = r.uniform(0, 3.14); mi = r.random() < .5
        for a in (a0, a0 + PI / 2):
            m = len(V); dx, dy = math.cos(a) * h * .52, math.sin(a) * h * .52
            for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                V.append((x + s * dx, y + s * dy, z + h * t)); uu = .5 + s * (.49 if not mi else -.49); U.append(((c % 2 + uu) / 2, 1 - (c // 2 + 1 - .005 - t * .985) / 2))
            F_.append((m, m + 1, m + 2, m + 3))
    return [Piece("oliviers_versant", [maille("arbres", V, F_, ["oliviers_loin"], [0] * len(F_), [[U[i] for i in f] for f in F_])], son="", note="décor ; cartes à deux faces, découpe par l'alpha")]


# ------------------------------------------------------------------ dry-stone walls
def murette(M, L, haut_, graine, tris, breches_=(), pas=.062, ep=.42, bosse=.040):
    """Dry wall in the frame M (x along, y up from its foot). haut_(s): height of the top. Stones laid on edge along the top."""
    r = random.Random(graine); n = max(4, int(L / .33)); S = np.linspace(0, L, n + 1); T = [haut_(s) * (1 + 0) + .035 * noise.noise(Vector((s * 2.2, graine, 0))) + .020 * r.uniform(-1, 1) for s in S]; c = [(0, 0), (L, 0)] + [(float(s), float(t)) for s, t in list(zip(S, T))[::-1]]
    o = mur_nu("mur", M, c, ep, tris, "pierre_seche", bosse, graine, pas); s = .05
    while s < L - .06:                                                         # coping
        t = r.uniform(.085, .165); h = float(np.interp(s, S, T))
        if r.random() < .93:
            q = bloc(t, graine * 100 + int(s * 50), .60, 90); o += poser([q], M=M @ Tr(s, h + t * .20, -r.uniform(.05, .30)) @ Rx(-PI / 2) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.25, .25)))
            if r.random() < .8:
                q = bloc(t * r.uniform(.8, 1.05), graine * 100 + 50000 + int(s * 50), .60, 70); o += poser([q], M=M @ Tr(s + r.uniform(-.06, .06), h + t * .15, -r.uniform(.28, .40)) @ Rx(-PI / 2) @ Rz(r.uniform(0, 6.28)))
        s += t * r.uniform(1.25, 1.75)
    return o


ZM = -.95
M_RUE_ = lambda x1: Matrix(((-1, 0, 0, x1), (0, 0, 1, MR), (0, 1, 0, ZM), (0, 0, 0, 1)))       # looks at the house: s = x1 - x


@objet((XA0 - .1, MR - .70, ZM - .1), (2.3, MR + .30, 1.05), (-2.6, -2.2, 1.45), (-3.6, MR, .05), (-1.0, -2.0, 2.5), angle=56, expo=.4, fond=("terrain_proche",))
def muret_rue_ouest():
    """Low wall between the lane and the drop; a stretch has slid down the hill, and somebody has gone through since."""
    x1 = 2.08; g = lambda x: -.40 + .012 * x - .03 - ZM; tr = lambda x: 1 - .74 * math.exp(-((x + 5.9) / .62) ** 4); return [Piece("muret_rue_ouest", murette(M_RUE_(x1), x1 - XA0, lambda s: g(x1 - s) + .90 * tr(x1 - s), 71, 17000), son="pierre", note="muret de pierre sèche ; éboulé à x = -5,9 : on peut l'enjamber")]


@objet((1.7, MR - .70, ZM - .1), (XA1 + .1, MR + .30, 1.25), (10.2, -2.4, 1.45), (8.6, MR, .10), (11.6, -2.0, 2.5), angle=56, expo=.4, fond=("terrain_proche",))
def muret_rue_est():
    x1 = XA1; g = lambda x: -.40 + .012 * x - .03 - ZM; return [Piece("muret_rue_est", murette(M_RUE_(x1), x1 - 1.90, lambda s: g(x1 - s) + .90 + .10 * math.exp(-((x1 - s - OL[0]) / .9) ** 2), 72, 17500), son="pierre", note="muret de pierre sèche, soulevé par les racines de l'olivier")]


@objet((7.0, YT - .5, ZM - .1), (XR + .65, YR + .6, 2.35), (8.3, 1.0, 1.5), (11.4, 6.2, .7), (8.6, .6, 2.8), angle=64, expo=.4, fond=("terrain_proche",))
def mur_ruelle():
    """Retaining wall along the lane to the gate, and the one that closes it."""
    A = Matrix(((0, 0, -1, XR), (-1, 0, 0, YR + .05), (0, 1, 0, ZM), (0, 0, 0, 1))); B_ = Matrix(((1, 0, 0, 7.25), (0, 0, -1, YR), (0, 1, 0, ZM), (0, 0, 0, 1))); LA = YR + .05 - YT
    o = murette(A, LA, lambda s: 1.22 + .045 * max(0, YR - s - 2) - ZM, 73, 17000, pas=.066) + murette(B_, XR + .02 - 7.25, lambda s: 1.80 - ZM, 74, 7000, pas=.066); return [Piece("mur_ruelle", o, son="pierre", note="mur de soutènement de la ruelle")]


@objet((XR - .15, YT - .30, ZM - .1), (XA1 + .15, YT + .70, 1.95), (12.6, -4.2, 1.5), (15.2, YT, .45), (11.8, -4.0, 2.6), angle=56, expo=.4, fond=("terrain_proche",))
def mur_talus():
    M = Matrix(((1, 0, 0, XR - .02), (0, 0, -1, YT), (0, 1, 0, ZM), (0, 0, 0, 1))); return [Piece("mur_talus", murette(M, XA1 - XR + .04, lambda s: 1.22 + .05 * s - .35 * rampe((s - 5.2) / 1.6) - ZM, 75, 13000), son="pierre", note="mur de soutènement, après la ruelle")]


@objet((XA0 - .22, YJ - .30, ZM - .1), (FXW + .10, YJ + .70, 1.45), (-7.0, -.7, 1.5), (-9.0, YJ, .15), (-6.2, -.9, 2.6), angle=58, expo=.4, fond=("terrain_proche",))
def mur_jardin():
    M = Matrix(((1, 0, 0, XA0), (0, 0, -1, YJ), (0, 1, 0, ZM), (0, 0, 0, 1))); return [Piece("mur_jardin", murette(M, FXW - .01 - XA0, lambda s: .82 + .10 * math.sin(s * .9) - ZM, 76, 13000), son="pierre", note="muret du jardin, contre le salon")]


@objet((XA0 - .8, MR - .3, -1.0), (-9.2, YJ + .2, 1.5), (-7.4, -1.8, 1.5), (-12.0, -1.9, .0), (-7.0, -.4, 2.8), angle=52, expo=.4)
def eboulis_rue():
    """The road to the village, cut: a rock slide has brought down the wall and an old telegraph pole with it."""
    r = random.Random(731); o = []; P = []
    for i in range(150):
        x, y = -12.0 + r.gauss(0, .75), r.uniform(MR + .25, YJ - .25); t = min(.44, max(.05, r.lognormvariate(-1.9, .62))); d = math.exp(-((x + 12.0) / .85) ** 2)
        if not (XA0 + t < x < -9.5) or t * 1.0 > min(y - MR - .1, YJ - .1 - y):
            continue
        P.append((t, x, y))
    P.sort(reverse=True); H = []
    for i, (t, x, y) in enumerate(P):                                          # big ones first, the others settle on them
        z = float(sol(x, y)); lit = [h + math.sqrt(max(0, (T + t * .7) ** 2 - (math.hypot(x - a, y - b)) ** 2)) * .72 for T, a, b, h in H if math.hypot(x - a, y - b) < T + t * .7]; zc = max([z + t * .28] + [v for v in lit if v < z + 1.05]); H.append((t * .85, x, y, zc)); q = bloc(t, 7300 + i, .7, 60 + int(260 * min(1, t / .35))); o += poser([q], M=Tr(x, y, zc) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.5, .5)))
    a, b = Vector((-10.35, -5.55, float(sol(-10.35, -5.55)) + .10)), Vector((-12.55, 1.75, .78)); o.append(rondin(a, b, .100, .078, 9, "poteau_bois", 26, 14, .15, 0)); return [Piece("eboulis_rue", o, son="pierre", note="ferme la rue côté village : on ne repart pas par là")]


@objet((15.4, MR - .1, -.95), (17.2, YT + .15, 1.45), (12.4, -4.6, 1.5), (16.3, -3.3, .30), (12.8, -1.6, 2.6), angle=52, expo=.4)
def barriere_rue():
    """Fence of poles across the lane, two strands of barbed wire, a rag on it."""
    r = random.Random(741); o = []; x = 16.3; Y = [MR + .28, -4.45, -2.75, YT - .28]
    for i, y in enumerate(Y):
        z = float(sol(x, y)); o.append(rondin((x + r.uniform(-.04, .04), y, z - .35), (x + r.uniform(-.09, .09), y + r.uniform(-.05, .05), z + 1.28), .062, .054, 20 + i, "bois_gris", 12, 10, .3, 1))
    for h in (.42, .88):
        for a, b in zip(Y, Y[1:]):
            za, zb = float(sol(x, a)) + h + r.uniform(-.05, .05), float(sol(x, b)) + h + r.uniform(-.05, .05); o.append(rondin((x - .10, a - .16, za), (x - .10, b + .16, zb), .040, .034, int(40 + a * 3 + h * 10), "bois_gris", 14, 8, .5, 1))
    for h in (.66, 1.14):                                                      # barbed wire
        for a, b in zip(Y, Y[1:]):
            za, zb = float(sol(x, a)) + h, float(sol(x, b)) + h; n = 12; o.append(tube([(x - .066 + .010 * math.sin(k * 2.1), a + (b - a) * k / n, za + (zb - za) * k / n - .05 * math.sin(PI * k / n)) for k in range(n + 1)], .0019, "fer_rouille", 5))
            for k in range(1, int((b - a) / .13)):
                s = k * .13 / (b - a); p = Vector((x - .066, a + (b - a) * s, za + (zb - za) * s - .05 * math.sin(PI * s))); d = Vector((r.uniform(-1, 1), .35, r.uniform(-1, 1))).normalized() * .016; o.append(tube([p - d, p + d], .0013, "fer_rouille", 4))
    y = -3.55; z = float(sol(x, y)) + 1.14 - .05; nu, nv = 9, 12; V = [(x - .066 + .014 * math.sin(v * .9 + u * 1.7) * min(1, v / 3), y + (u / nu - .5) * .20 * (1 - .25 * v / nv) + .012 * math.sin(v * .8), z + .004 - v / nv * (.34 + .05 * math.sin(u * 2.3))) for v in range(nv + 1) for u in range(nu + 1)]; T = SIZE["linceul"]; q = make("chiffon", V, [(v * (nu + 1) + u, v * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u) for v in range(nv) for u in range(nu)], "linceul", True, [(p[1] / T, p[2] / T) for p in V]); mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0016, 0; apply(q); o.append(lisser(q, 80))
    return [Piece("barriere_rue", o, son="bois", note="ferme la rue de l'autre côté")]


# ------------------------------------------------------------------ olive tree
@objet((2.0, -9.4, -1.6), (9.2, -1.6, 5.9), (1.6, -.6, 1.65), (5.2, -5.2, 1.75), (1.2, -2.4, 4.2), angle=58, expo=.4, haut=False)
def olivier():
    """Olive tree older than the house: a trunk of seven strands twisted round a hollow a child could sit in."""
    r = random.Random(77); zb = float(sol(*OL)) - .12; B = Vector((*OL, zb)); H = 1.95; seg = []; C = []
    for k in range(8):                                                         # strands
        a0 = k * 2 * PI / 8 + r.uniform(-.2, .2); P_ = []; tw = r.uniform(1.0, 1.5); e = r.uniform(.8, 1.25)
        for i in range(9):
            t = i / 8; a = a0 + tw * t; q = (.33 - .10 * t) * (1 + .10 * math.sin(t * 7 + k)) + .30 * e * math.exp(-t * 6.5); P_.append((B + Vector((math.cos(a) * q * 1.08, math.sin(a) * q * .92, H * t + (0 if i else -.05))), (.155 - .035 * t) * (1 + .15 * math.sin(k * 3 + t * 9)) * (.8 if i == 0 else 1)))
        seg += [(P_[i][0], P_[i + 1][0], P_[i][1], P_[i + 1][1]) for i in range(8)]
    def pousse(p, d, L, r0, r1, n, monte, tors):
        P, Rr = [Vector(p)], [r0]; d = Vector(d).normalized()
        for i in range(n):
            k = (i + 1) / n; d = (d + Vector((r.gauss(0, tors), r.gauss(0, tors), r.gauss(0, tors * .7) + monte * k))).normalized(); q = P[-1] + d * L / n
            if q.y > -2.6 or q.x < 2.8 or q.x > 8.4 or q.y < -8.6:
                d = (d + Vector((OL[0] - q.x, OL[1] - q.y, .4)) * .4).normalized(); q = P[-1] + d * L / n
            P.append(q); Rr.append(r0 + (r1 - r0) * k ** .8)
        return P, Rr
    tete = B + Vector((0, 0, H - .10)); M1, M2 = [], []
    for a, el, L, q in ((.35, .62, 1.65, .125), (1.55, .75, 1.35, .110), (2.75, .55, 1.75, .130), (3.95, .80, 1.45, .115), (5.20, .60, 1.60, .120), (4.6, 1.25, 1.5, .100)):
        d = (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)); P, Rr = pousse(tete + Vector((math.cos(a) * .16, math.sin(a) * .16, -.12)), d, L, q, q * .55, 7, .10, .16); M1.append((P, Rr))
    for P, Rr in M1:
        for k, sg in ((3, 1), (5, -1), (6, 1), (7, -1), (7, 1)):
            d = (P[k] - P[k - 1]).normalized(); c = Vector((-d.y, d.x, 0)).normalized() * sg; e = (d * .75 + c * r.uniform(.55, .95) + Vector((0, 0, r.uniform(-.10, .45)))).normalized(); q = Rr[k] * r.uniform(.55, .72); Q, Qr = pousse(P[k] - d * .02, e, r.uniform(.75, 1.25), q, max(.011, q * .30), 6, .06, .20); M2.append((Q, Qr))
    seg += [(P[i], P[i + 1], Rr[i], Rr[i + 1]) for P, Rr in M1 for i in range(len(P) - 1)] + [(Q[i], Q[i + 1], Qr[i], Qr[i + 1]) for Q, Qr in M2 for i in range(2)]
    for a in (.3, 1.35, 2.2, 3.4, 4.4, 5.5):                                   # roots
        e = Vector((math.cos(a), math.sin(a), 0)); L = r.uniform(.72, 1.05); m = Vector((-e.y, e.x, 0)) * r.uniform(-.2, .2); p1, p2 = B + e * L * .55 + m * .4, B + e * L + m; p1.z = float(sol(p1.x, p1.y)) + .02; p2.z = float(sol(p2.x, p2.y)) - .06; seg += [(B + e * .30 + Vector((0, 0, .34)), p1, .13, .085), (p1, p2, .085, .035)]
    A_ = np.array([[*a, *b, ra, rb] for a, b, ra, rb in seg], np.float32); cr = Vector((OL[0] - .06, OL[1] + .44, zb + .78))
    def tronc(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); s_ = x.shape; X = np.stack([x.ravel(), y.ravel(), z.ravel()], 1).astype(np.float32); d = np.full(len(X), 9.0, np.float32); k = .040
        for g in A_:
            a, b = g[:3], g[3:6]; m = np.linalg.norm(b - a) / 2 + .42; w = np.nonzero((np.abs(X - (a + b) / 2) < m).all(1))[0]
            if len(w) == 0:
                continue
            e = b - a; t = np.clip((X[w] - a) @ e / (e @ e), 0, 1); q = np.linalg.norm(X[w] - a - t[:, None] * e, axis=1) - (g[6] + (g[7] - g[6]) * t); h = np.clip(.5 + .5 * (d[w] - q) / k, 0, 1); d[w] = d[w] * (1 - h) + q * h - k * h * (1 - h)
        d = d.reshape(s_); cav = sunion(ellips(x, y, z, tuple(cr), (.115, .24, .34)), ellips(x, y, z, (OL[0], OL[1], zb + .72), (.19, .19, .46)), .05); d = np.maximum(d, -cav); a = np.arctan2(y - OL[1], x - OL[0]) - (z - zb) * .65; st = np.sin(a * 13 + 2 * np.sin(z * 3)) * np.clip(1.9 - (z - zb), 0, 1) ; return d + .0165 * st + .020 * bruit(x, y, z * .45, 7) + .0070 * bruit(x, y, z * .35, 24) + .0024 * bruit(x, y, z, 60)
    lo = np.minimum(A_[:, :3], A_[:, 3:6]).min(0) - .2; hi = np.maximum(A_[:, :3], A_[:, 3:6]).max(0) + .2; t_ = solide(tronc, lo, hi, .0235, "ecorce_ancienne", 24000, "tronc"); o = [t_]; bouts = []; me = t_.data; ce = np.array([p.center for p in me.polygons]); no_ = np.array([p.normal for p in me.polygons]); D = np.full((len(ce), len(A_)), 9.0); T = SIZE["ecorce_ancienne"]
    for j, g in enumerate(A_):                                                 # the grain follows the nearest limb
        e = g[3:6] - g[:3]; t = np.clip((ce - g[:3]) @ e / (e @ e), 0, 1); D[:, j] = np.linalg.norm(ce - g[:3] - t[:, None] * e, axis=1) - g[6]
    dr = (A_[:, 3:6] - A_[:, :3])[D.argmin(1)]; dr[ce[:, 2] < zb + H - .15] = (0, 0, 1); lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        a = int(np.argmax(np.abs(no_[p.index]))); ax = [k for k in range(3) if k != a]; ax = ax if abs(dr[p.index][ax[1]]) >= abs(dr[p.index][ax[0]]) else ax[::-1]
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; lay.data[l].uv = (c[ax[0]] / T, c[ax[1]] / T)
    t_["uv"] = 1
    for Q, Qr in M2:
        o.append(tube(spline(Q[1:], 2), [Qr[1] + (Qr[-1] - Qr[1]) * i / (2 * (len(Q) - 2)) for i in range(2 * (len(Q) - 2) + 1)], "ecorce_ancienne", 7, wob=.10))
        for k in range(1, 7):
            for _ in range(3 if k > 2 else 2):
                d = (Q[k] - Q[k - 1]).normalized(); a = r.uniform(0, 6.28); u = d.cross(Vector((0, 0, 1))).normalized(); w = d.cross(u); e = (d * .55 + (u * math.cos(a) + w * math.sin(a)) * .8 + Vector((0, 0, .15))).normalized(); q = min(Qr[k] * .7, r.uniform(.005, .008)); L = r.uniform(.30, .75); G, Gr = pousse(Q[k], e, L, q, q * .45, 5, -.22, .16); o.append(tube(G, Gr, "ecorce_ancienne", 4)); bouts.append(G)
        bouts.append(Q[2:])
    f = Feuillage("feuilles_olivier")
    for G in bouts:                                                            # sprigs all along the twigs, hanging at the ends
        n = len(G) - 1
        for j in range(r.choice((7, 8, 9, 10))):
            s = min(n - .001, n * r.uniform(.15, 1.0)); i = int(s); p = G[i].lerp(G[i + 1], s - i); d = (G[i + 1] - G[i]).normalized(); a = r.uniform(0, 6.28); y = (d * .5 + Vector((math.cos(a), math.sin(a), r.uniform(-.55, .45))) * .8).normalized(); z = Vector((r.gauss(0, .5), r.gauss(0, .5), 1)); x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; f.feuille(M, r.choice((0, 0, 1, 1, 2, 2, 3) if r.random() < .5 else (0, 1, 2)), r.uniform(.26, .46), r.uniform(.05, .35), r.uniform(-.2, .3), n=1 if j % 2 else 2)
    return [Piece("olivier", o, son="bois", note="creux dans le tronc, côté rue, à 80 cm du sol : où cacher un objet"), Piece("olivier_feuilles", [f.objet()], son="feuillage", note="à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha")]


# ------------------------------------------------------------------ electricity, telephone
@objet((-38.5, -6.45, -2.6), (41.5, .02, 7.5), (1.6, -1.2, 1.6), (-1.6, -5.0, 4.1), (1.5, -3.0, 5.2), haut=True, angle=50, expo=.5)
def poteau_rue():
    """Creosoted pole with its lamp over the lane; the wires go on to the next two; the telephone line has been cut and hangs to the ground."""
    o = []; r = random.Random(751); X, Y = PO; H = 6.75; z0 = float(sol(X, Y)); b = "poteau_bois"; noir, fe, po = "caoutchouc", "fer_rouille", "porcelaine"
    def mat_(x, y, z, n, s, g):
        o.append(rondin((x, y, z - .6), (x + .05, y - .03, z + H), .118, .086, g, b, n, s, .10, 0)); o.append(tour(arrondi([(.112, -.05), (.112, 0), (.0, .075)], .004, 1), "zinc_galva", 14, (x + .05, y - .03, z + H)))
    mat_(X, Y, z0, 30, 16, 5); mat_(-34, -5.9, -1.05, 8, 8, 6); mat_(37, -5.7, -.2, 8, 8, 7); T = [(X + .05, Y - .03, z0 + H), (-33.95, -5.93, -1.05 + H), (37.05, -5.73, -.2 + H)]
    def isolateur(p, n=14):
        p = Vector(p); return [tour(arrondi([(0, .10), (.020, .10), (.030, .085), (.022, .070), (.034, .055), (.026, .040), (.040, .022), (.040, .006), (.030, 0), (.012, .006), (0, .006)], [0, .006, .006, .004, .006, .004, .008, .006, .004, 0, 0], 2), po, n, p), tube([p + Vector((0, 0, .02)), p - Vector((0, 0, .055)), p - Vector((0, .02, .075)), p - Vector((0, .11, .075))][:2], .009, fe, 8)]
    Q = []
    for k, t in enumerate(T):                                                  # cross-arm along y, three insulators
        t = Vector(t); o.append(box((.075, 1.15, .085), t + Vector((.12 if k == 0 else .10, .10, -.42)), "bois_gris", bev=.006)); q = []
        for dy in (-.38, .16, .60):
            p = t + Vector((.12 if k == 0 else .10, dy, -.32)); o += isolateur(p, 16 if k == 0 else 8); q.append(p + Vector((0, 0, .055)))
        Q.append(q)
    for s in (-1, 1):                                                          # braces
        t = Vector(T[0]); o.append(tube([t + Vector((.075, 0, -.95)), t + Vector((.075, .10 + s * .36, -.45))], .008, fe, 6))
    def fil(a, c, fl, n=22, rr=.0042):
        a, c = Vector(a), Vector(c); return tube([a.lerp(c, i / n) - Vector((0, 0, 4 * fl * (i / n) * (1 - i / n))) for i in range(n + 1)], rr, noir, 5)
    for k in (0, 1):
        o.append(fil(Q[0][k], Q[1][k], .85)); o.append(fil(Q[0][k], Q[2][k], .95))
    o.append(fil(Q[0][2], Q[2][2], .95))
    # to the house: bracket with two insulators, tails going into a lead pipe
    fx, fz = .86, 2.60; hb = [Vector((fx + dx, FY - .235, fz + .07)) for dx in (-.13, .13)]; o += [tube(coude([(fx - .13, FY + .01, fz - .16), (fx - .13, FY - .235, fz - .16), (fx - .13, FY - .235, fz + .02)], .04, 5), .0095, fe, 8), tube(coude([(fx + .13, FY + .01, fz - .16), (fx + .13, FY - .235, fz - .16), (fx + .13, FY - .235, fz + .02)], .04, 5), .0095, fe, 8), box((.36, .012, .040), (fx, FY - .004, fz - .16), fe, bev=.002)]
    for k, p in enumerate(hb):
        o += isolateur(p - Vector((0, 0, .055)), 14); o.append(fil(Q[0][k], p, .34, 20)); o.append(tube(spline([p, p + Vector((.02 - .10 * k, .03, -.12)), Vector((fx + .02 + .012 * k, FY - .055, fz - .33)), Vector((fx + .02 + .012 * k, FY - .020, fz - .24)), Vector((fx + .02 + .012 * k, FY + .03, fz - .21))], 5), .0042, noir, 5))
    o.append(tour(arrondi([(.020, 0), (.024, .004), (.018, .030), (.014, .032)], .002, 1), "plomb" if "plomb" in SIZE else "zinc_galva", 12, (fx + .026, FY - .001, fz - .212), (PI / 2, 0, 0)))
    # lamp on its arm
    p0 = Vector((X + .055, Y + .08, z0 + 5.05)); L = Vector((X + .055, Y + 1.62, z0 + 5.42)); o.append(tube(spline([p0, p0 + Vector((0, .55, .42)), L + Vector((0, -.45, .10)), L + Vector((0, -.08, .02)), L + Vector((0, 0, -.10))], 6), .0165, fe, 10)); o += [tour(arrondi([(.099, -.016), (.104, -.014), (.104, .014), (.099, .016)], .001, 1), fe, 24, (X + .035, Y - .02, z0 + h)) for h in (5.05, 4.72)] + [tube([Vector((X + .055, Y + .08, z0 + 4.72)), p0 + Vector((0, .42, .31))], .0085, fe, 7)]
    c = L + Vector((0, 0, -.10)); o += [tour(arrondi([(0, .03), (.032, .03), (.038, .01), (.038, -.07), (.030, -.075)], .003, 2), po, 18, c), tour(arrondi([(.036, -.050), (.060, -.056), (.120, -.080), (.205, -.135), (.212, -.140), (.2125, -.145), (.206, -.143), (.118, -.0855), (.058, -.0605), (.034, -.056)], [0, .01, .02, .006, .001, .001, .006, .02, .01, 0], 3), "email_blanc", 40, c)]
    o.append(tube(spline([L + Vector((0, -.05, .02)), p0 + Vector((-.02, .50, .43)), p0 + Vector((-.03, .02, .06)), Vector((X + .02, Y + .10, z0 + 5.9)), Q[0][1] + Vector((-.02, 0, -.02))], 7), .0040, noir, 5)); am = lathe([(0, -.200), (.018, -.198), (.030, -.186), (.034, -.168), (.029, -.146), (.018, -.120), (.0145, -.074), (0, -.072)], "ampoule_poudree", 26, tuple(c))
    # telephone: small insulator lower down, wire cut
    t = Vector((X + .155, Y + .04, z0 + 4.15)); o += isolateur(t, 12); o.append(tube([t - Vector((0, 0, .05)), Vector((X + .03, Y, z0 + 4.08))], .008, fe, 6)); zz = z0 + 4.2; bas = [(X + .16, Y + .05, zz), (X + .24, Y + .16, zz - .45), (X + .20, Y + .22, zz - 1.7), (X + .27, Y + .20, zz - 3.0), (X + .33, Y + .34, None), (X + .62, Y + .62, None), (X + .52, Y + .98, None), (X + .86, Y + 1.10, None), (X + 1.02, Y + .86, None)]; bas = [(a, b_, c_ if c_ is not None else float(sol(a, b_)) + .006) for a, b_, c_ in bas]; S = [Vector(v) for v in spline(bas, 8)]
    for v in S:
        if v.z < z0 + .5:
            v.z = max(v.z, float(sol(v.x, v.y)) + .0035)
    tel = [tube(S, .0030, noir, 5)] + [tube([S[-1], S[-1] + Vector((.010 * math.cos(a), .010 * math.sin(a), .004 + .003 * a))], .0006, "laiton", 4) for a in (.3, 1.4, 2.4, 4)]
    return [Piece("poteau_rue", o, son="bois", note="poteau, lampadaire, fils jusqu'à la façade et aux deux poteaux suivants"), Piece("lampadaire_ampoule", poser([am]), "libre", masse=.05, son="verre", note="rendre la matière lumineuse quand la rue est éclairée ; grésille, puis s'éteint", contact=("poteau_rue",)), Piece("fil_telephone_coupe", tel, son="caoutchouc", note="ligne du téléphone du couloir, coupée net : s'il sonne quand même…")]


# ------------------------------------------------------------------ the car
VX, VY, VR = -8.15, -4.35, .055


@objet((-11.3, -6.15, -.85), (-5.1, -2.55, 1.35), (-4.2, -1.55, 1.45), (-8.0, -4.35, .10), (-3.4, -4.0, 2.7), angle=40, expo=.4)
def voiture_bachee():
    """The car of the son who left for France: a saloon of the seventies on four dead tyres, under a lorry sheet tied with rope. Nobody has lifted it for years."""
    r = random.Random(761); zg = float(np.mean([sol(VX + a, VY + b) for a in (-1.3, 1.3) for b in (-.66, .66)])); G = Tr(VX, VY, zg) @ Rz(VR); m = "email_blanc"
    def coque(x, y, z):                                                        # x: 1 = nose
        x, y, z = np.broadcast_arrays(x, y, z)
        flanc = .800 - .055 * np.clip((z - .52) / .4, 0, 1) - .030 * (np.abs(x) / 2.1) ** 4; haut_ = np.where(x > .62, .885 - .075 * np.clip((x - .62) / 1.5, 0, 1) ** 1.6, np.where(x < -1.32, .925 - .045 * np.clip((-1.32 - x) / .8, 0, 1), .92)); d = np.maximum.reduce([np.abs(y) - flanc, z - haut_, .235 - z, np.abs(x) - 2.10 + .05 * (y / .8) ** 2])
        d = np.where(d > -.10, d, d); cab = np.maximum.reduce([np.abs(y) - (.745 - .20 * np.clip((z - .90) / .50, 0, 1.2)), z - 1.415 + .055 * (np.clip(np.abs(x + .28) - .45, 0, 2)) ** 1.5 + .03 * (y / .6) ** 2, .80 - z, (x - .98 + 1.02 * np.clip(z - .88, 0, 1) * 1.35) * .62, (-x - 1.62 + .90 * np.clip(z - .90, 0, 1) * 1.25) * .68]); d = sunion(d, cab, .035)
        for a in (-1.28, 1.30):
            d = scut(d, np.maximum(np.hypot(x - a, z - .30) - .372, .50 - np.abs(y)), .010)
        return d - .012 + .0010 * bruit(x, y, z, 3)
    q = solide(coque, (-2.16, -.86, .18), (2.16, .86, 1.47), .034, m, 6000, "coque"); boxuv(q); o = [q, box((3.7, 1.18, .05), (0, 0, .255), "noir", bev=.01)]
    for a in (-1.28, 1.30):                                                    # wheels: tyres gone flat, rust on the rims
        o.append(tube([(a, -.55, .285), (a, .55, .285)], .030, "noir", 8))
        for s in (-1, 1):
            w = [tour(arrondi([(.165, -.060), (.185, -.076), (.255, -.082), (.286, -.066), (.292, -.030), (.292, .030), (.286, .066), (.255, .082), (.185, .076), (.165, .060)], [0, .006, .02, .012, .004, .004, .012, .02, .006, 0], 3), "caoutchouc", 44), tour(arrondi([(0, .030), (.050, .036), (.075, .020), (.120, .028), (.150, .050), (.168, .066), (.172, .062), (.160, -.05), (0, -.05)], [0, .01, .01, .01, .008, .003, .003, 0, 0], 3), "fer_rouille", 36), tour(arrondi([(0, .058), (.045, .054), (.062, .036)], .01, 3), "chrome", 26)] + [tour(arrondi([(0, .044), (.007, .044), (.0085, .030)], .002, 1), "fer_rouille", 6, (.098 * math.cos(t), .098 * math.sin(t), 0)) for t in np.arange(4) * PI / 2 + .4 + a]
            poser(w, M=Tr(a, s * .655, .262) @ Rz(0 if s > 0 else PI) @ Rx(-PI / 2) @ Rz(r.uniform(0, 6)))
            for v in w[0].data.vertices:                                       # flat: spread on the ground
                h = v.co.z
                if h < .062:
                    k = min(1, (.062 - h) / .075); v.co.z = .004 + max(0, h - .004) * .25 if h > .004 else .004; v.co.y += (.030 * k) * (1 if v.co.y > s * .655 else -1); v.co.x += .018 * k * (1 if v.co.x > a else -1)
            o += w
    for s in (-1, 1):                                                          # bumpers, over-riders, lamps, plate
        o.append(loft([[(s * (2.155 + .030 * c - .09 * abs(t) ** 3), .80 * t, .395 + .052 * d) for c, d in ((-.4, -1), (.6, -1), (1, -.55), (1.05, 0), (1, .55), (.6, 1), (-.4, 1))] for t in np.linspace(-1, 1, 15)], "chrome", (True, True), 40)); o += [solide(lambda x, y, z, s=s, t=t: rbox(x, y, z, (s * 2.190, t, .400), (.024, .022, .082), .014), (s * 2.19 - .04, t - .035, .30), (s * 2.19 + .04, t + .035, .50), .009, "chrome", 160) for t in (-.42, .42)]
        k = plaque([rrect(.460, .108, .006, 2)], .0014, .0003, "papiers_facade"); etiq(k, "plaque", Matrix.Identity(4), .460, .108); o += poser([k], M=Tr(s * 2.202, 0, .515 if s < 0 else .402) @ Rz(PI / 2 * s) @ Rx(PI / 2))
    for t in (-.60, .60):
        o += [box((.030, .22, .105), (-2.085, t, .660), "bakelite_rouge" if "bakelite_rouge" in SIZE else "noir", bev=.006), tour(arrondi([(0, .030), (.060, .024), (.082, .006), (.088, 0), (.088, -.02)], [0, .02, .004, .002, 0], 3), "verre_vitre", 26, (2.078, t, .640), (0, PI / 2, 0))]
    o.append(tube([(-2.0, -.42, .235), (-2.22, -.42, .225)], .021, "fer_rouille", 12)); poser(o, M=G)
    # the sheet
    L, W = 5.62, 3.44; nu, nv = 94, 58; T = SIZE["bache"]; V, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            x, y = (i / nu - .5) * L - .06, (j / nv - .5) * W; bord_ = max(0, abs(x) - 1.9) * .25 + max(0, abs(y) - .75) * .30; V.append((x + .05 * math.sin(y * 2), y, 1.475 - bord_ + .010 * math.sin(x * 5 + y * 3))); U.append((x / T, y / T))
    b = make("bache", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], "bache", True, U); col = solide(lambda x, y, z: coque(x, y, z) - .016, (-2.20, -.90, .16), (2.20, .90, 1.50), .050, "noir", 3200, "col"); pare = [box((.09, 1.62, .13), (s * 2.17, 0, .40), "noir", bev=.03) for s in (-1, 1)]; terre = box((9, 6, .1), (0, 0, -.046), "noir", bev=0)
    b = tissu(b, [col] + pare + [terre], lambda i: False, 46, masse=.9, pli=2.2, amorti=3.0, tris=9000, ep=.0030, auto=False, raide=28)
    for q in [col] + pare + [terre]:
        bpy.data.objects.remove(q)
    A = arbre(b); cd = []
    for x in (-1.45, .62):                                                     # ropes thrown over and tied to the axles
        P_ = []
        for t in np.linspace(-1.25, 1.25, 46):                                 # rays from outside towards the middle
            a = t * 1.45; d = Vector((0, math.sin(a), math.cos(a))); c = Vector((x + .02 * math.sin(t * 6), 0, .62)); h = A.ray_cast(c + d * 2.2, -d)[0]
            if h:
                P_.append(h + d * .006)
        P_ = [P_[0] + Vector((0, .10, -.12))] + P_ + [P_[-1] + Vector((0, -.10, -.12))]; cd.append(tube(P_, .0065, "corde_alfa", 7))
    oe = []; me = b.data; uv = np.array([l.uv for l in me.uv_layers.active.data]); vi = np.array([l.vertex_index for l in me.loops]); m_, w_ = L / 2 - .035, W / 2 - .035      # brass eyelets along the hem, some torn out
    for x, y in [(a, s * w_) for a in np.linspace(-m_, m_, 10) for s in (-1, 1)] + [(s * m_, a) for a in np.linspace(-w_, w_, 7)[1:-1] for s in (-1, 1)]:
        d = np.hypot(uv[:, 0] * T - x, uv[:, 1] * T - y); k = int(np.argmin(d))
        if d[k] < .05 and r.random() < .9:
            v = me.vertices[vi[k]]; e = tour(arrondi([(.0075, 0), (.0135, 0), (.0135, .0012), (.0105, .0030), (.0075, .0022)], [0, .0004, .0006, .001, .0004], 1), "laiton", 14); oe += poser([e, tour([(0, .0006), (.0076, .0006)], "noir", 12)], M=Tr(v.co + v.normal * .0022) @ Vector((0, 0, 1)).rotation_difference(v.normal).to_matrix().to_4x4())
    poser([b] + oe, M=G); poser(cd, M=G); return [Piece("voiture_bachee", o, masse=1100, son="tôle", note="berline des années 70, pneus à plat, jamais bâchée pour rien"), Piece("bache_voiture", [b] + oe, "libre", masse=9, son="toile", note="à simuler au vent, ou à soulever d'un coin", contact=("voiture_bachee", "cordes_bache")), Piece("cordes_bache", cd, son="", note="à cacher si on retire la bâche")]


# ------------------------------------------------------------------ stones, grass
@objet((XA0, MR - .1, -.95), (XA1, YR, .60), (-1.2, -5.0, 1.0), (1.6, -5.6, -.40), (.6, -3.4, 2.2), angle=42, expo=.5)
def cailloux_rue():
    r = random.Random(771); o = []
    for i in range(150):
        k = r.random()
        if k < .45:
            x, y = r.uniform(XA0 + 2.5, XA1 - .4), MR + .16 + abs(r.gauss(0, .22))
        elif k < .60:
            x, y = r.uniform(FXE + .15, XR - .2), r.uniform(.5, YR - .3); x = XR - .16 - abs(r.gauss(0, .2)) if r.random() < .6 else x
        elif k < .72:
            x, y = r.uniform(-6.6, -5.2), MR + .3 + abs(r.gauss(0, .5))        # from the breach
        else:
            x, y = r.uniform(-9.0, 15.0), r.uniform(-5.6, -1.7)
        t = min(.17, max(.022, r.lognormvariate(-3.0, .55))); t = t if k < .72 else min(t, .05)
        if math.hypot(x - OL[0], y - OL[1]) < .95 or math.hypot(x - PO[0], y - PO[1]) < .3 or (abs(x - VX) < 2.4 and abs(y - VY) < 1.0) or (1.9 < x < 4.7 and y > -1.0 and y < 0):
            continue
        q = bloc(t, 7700 + i, .6, 50 + int(300 * t)); q.data.transform(Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.3, .3))); lo = min(v.co.z for v in q.data.vertices); q.data.transform(Tr(x, y, float(sol(x, y)) - lo - t * .35)); poser([q]); o.append(q)
    return [Piece("cailloux_rue", o, son="pierre", note="pierres tombées des murets ; sans collision sous 5 cm")]


@objet((-25, -18, -9), (31, 28, 9), (-2.6, -3.6, 1.35), (.4, -6.4, .1), (-1.0, -2.0, 2.6), angle=52, expo=.5)
def herbes_rue():
    """Dead grass along the walls, on the bank, down the slope."""
    r = random.Random(781); V, F_, U = [], [], []
    def rang(x, y, a, l, h, b, pen, f):
        n = max(2, round(l / .16)); d, k = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); u0 = r.random(); m = len(V)
        for i in range(n + 1):
            p = Vector((x, y, 0)) + d * l * (i / n - .5) + k * .02 * math.sin(i * 1.7 + u0 * 9); z = float(f(p.x, p.y)) - .015
            for j, t in enumerate((0, 1)):
                e = p + k * pen * h * t; V.append((e.x, e.y, z + h * t)); U.append((u0 + l * i / n / .62, (.5 if b == 0 else 0) + .006 + .488 * t))
        F_.extend((m + i * 2, m + i * 2 + 2, m + i * 2 + 3, m + i * 2 + 1) for i in range(n))
    def touffe(x, y, a, f, k=1.0):
        for q in range(2):
            rang(x + r.uniform(-.05, .05), y + r.uniform(-.03, .03), a + r.uniform(-.3, .3) + q * .6, r.uniform(.26, .62), r.uniform(.13, .38) * k, r.choice((0, 0, 1)), r.uniform(-.35, .35), f)
    porte = lambda x: -1.15 < x < 1.15 or 2.0 < x < 4.6
    for _ in range(70):                                                        # foot of the front
        x = r.uniform(FXO + .1, FXE - .1)
        if not porte(x):
            touffe(x, FY - r.uniform(.05, .16), 0, sol, .8)
    for _ in range(150):
        x = r.uniform(XA0 + 2.6, XA1 - .3); touffe(x, MR + r.uniform(.14, .34), 0, sol)
    for _ in range(46):
        touffe(XR - r.uniform(.12, .30), r.uniform(.1, YR - .3), PI / 2, sol)
    for _ in range(26):
        touffe(r.uniform(FXW - 4.5, FXO - .9), FYS - r.uniform(.06, .16), 0, sol) if r.random() < .5 else touffe(FXE + r.uniform(.07, .16), r.uniform(.3, 8.2), PI / 2, sol, .8)
    n = 0
    while n < 620:                                                             # beyond the walls
        k = r.random(); x, y = (r.uniform(-14, 20), MR - .55 - abs(r.gauss(0, 3.0))) if k < .55 else (r.uniform(XR + .1, 21), r.uniform(YT + .2, 14)) if k < .75 else (r.uniform(-13, FXW - .2), r.uniform(YJ + .2, 9)) if k < .92 else (r.uniform(7.3, 14), YR + abs(r.gauss(0, 2.5)) + .2); n += 1
        if dehors(x, y):
            touffe(x, y, r.uniform(0, 3.14), terrain, 1.35)
    return [Piece("herbes_rue", [lisser(maille("herbes", V, F_, ["herbes_seches"], [0] * len(F_), [[U[i] for i in f] for f in F_]), 80)], son="", note="cartes à deux faces, sans collision ; vent")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
