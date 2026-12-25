"""The street side of the house, prop by prop, for Unreal: limewashed front, steps, letter box, bench, chairs of the wake, flat roof. Goes with objets_rue.py (lane, walls, olive tree, hills).

usage: objets_facade.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_facade.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see facade/pieces.json.
The front door is the one of the corridor (couloir/porte_entree); its outside stands in the recess of the wall.
"""
from objets_cour import *
from textures_facade import PAPIERS_F
import importlib, textures_facade, textures_eau
from maconnerie import gravat

AVANT = set(ATELIER)
formes.FIN = .004
SIZE.update(TAILLE_M)
lieu("facade")
WOOD.update({"bois_gris", "poteau_bois"})
FY, FXO, FYS, FXW, FXE = -.24, -1.27, 2.76, -5.64, 7.47        # planes of the outside faces: street, corridor, set-back of the living room, west, east
FZ = -.45                                                      # foot of the walls, under the ground
FH = CH - FZ
PORTE_E = (-.52, .52, 2.14)                                    # recess of the front door: x0, x1, height
FEN_SAL, FEN_CH = (4.706, 5.894, .957, 2.144), (9.36, 10.30, .98, 2.12)      # windows of the west side: y0, y1, z0, z1
F_S = Matrix(((1, 0, 0, FXO), (0, 0, -1, FY), (0, 1, 0, FZ), (0, 0, 0, 1)))       # street: s = x - FXO
F_C = Matrix(((0, 0, -1, FXO), (-1, 0, 0, FYS), (0, 1, 0, FZ), (0, 0, 0, 1)))     # side of the corridor, looks west: s = FYS - y
F_L = Matrix(((1, 0, 0, FXW), (0, 0, -1, FYS), (0, 1, 0, FZ), (0, 0, 0, 1)))      # living room, looks at the street: s = x - FXW
F_W = Matrix(((0, 0, -1, FXW), (-1, 0, 0, CY1), (0, 1, 0, FZ), (0, 0, 0, 1)))     # west: s = CY1 - y
F_E = Matrix(((0, 0, 1, FXE), (1, 0, 0, FY), (0, 1, 0, FZ), (0, 0, 0, 1)))        # east, washroom: s = y - FY
ZF = [(1.25, "facade_bleu", 0.0, 2.0), (99, "facade_chaux", 0.0, 2.0)]
SURF_F = ("facade_mur_rue", "facade_mur_couloir", "facade_mur_salon", "facade_mur_ouest", "facade_mur_est", "facade_toit", "rue_sol", "perron")
AUTOUR_F = {}


@decor
def rue(nom, q):
    """The real street round the prop, for the pictures."""
    J = carnet("facade")
    for k in SURF_F + AUTOUR_F.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("facade", (k,))
    charger("couloir", ("porte_entree",)); charger("cour", ("toit_terrasse",))
    if nom in ("facade_mur_ouest", "facade_toit", "facade_pignon"):            # its two windows
        importlib.import_module("objets_salon"); importlib.import_module("objets_chambre")
        for l, k in (("salon", "fenetre_salon"), ("chambre", "fenetre_chambre")):
            charger(l, [a for a, v in carnet(l).items() if v["objet"] == k])
    if nom in ("chemin_ruelle", "mur_ruelle"):
        charger("cour", ("cour_mur_est", "portail_g", "portail_d", "gonds_portail"))


def sol(x, y):
    """Height of the lane: falls to the west, climbs along the yard to the gate, two ruts, hollows that keep the rain, earth banked up against the walls."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.broadcast_arrays(x, y); x, y = b
    k = np.clip((y - .2) / 8, 0, 1); est = np.clip((x - 6.9) / .6, 0, 1); z = -.40 + .012 * x + .145 * k * k * (3 - 2 * k) * est - .030 * np.clip((-3.2 - y) / 3, 0, 1)
    z = z + .026 * bz(b, .7, 23) + .012 * bz(b, 2.3, 27) + .0055 * bz(b, 7, 31)
    P = ((-13, -3.4), (-6, -3.1), (0, -3.5), (5.2, -3.4), (13, -3.1), (19, -3.2)), ((4.2, -3.3), (7.2, -2.6), (9.0, -.6), (9.5, 2.5), (9.4, 6.5), (9.0, 8.6), (7.4, 9.4))
    for i, Q in enumerate(P):                                                  # ruts, 1.35 m apart
        Q = np.array([tuple(v) for v in spline([(a, c, 0) for a, c in Q], 6)])[:, :2]; d = np.full(x.shape, 9e9); sg = np.zeros(x.shape)
        for a, c in zip(Q, Q[1:]):
            e = c - a; L = e @ e; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / L, 0, 1); px, py = x - a[0] - e[0] * t, y - a[1] - e[1] * t; q = np.hypot(px, py); m = q < d; d = np.where(m, q, d)
        f = .055 if i == 0 else .042; w = .5 + .5 * np.clip(bz(b, .35, 41 + i) * 2 + .5, 0, 1); z = z - f * w * np.exp(-((d - .675) / .13) ** 2) + .016 * np.exp(-((d - .47) / .10) ** 2) * w + .014 * np.exp(-((d - .90) / .10) ** 2) * w
    for i, (cx, cy, a, c, p) in enumerate(FLAQUES):                            # smooth bowls with a wandering edge
        q = np.hypot((x - cx) / a, (y - cy) / c) + .16 * bz(b, 1.6, 71 + i) + .06 * bz(b, 6, 81 + i); w = 1 - np.clip((q - .85) / .85, 0, 1); w = w * w * (3 - 2 * w); z = z * (1 - w) + (niveau(cx, cy, p) + p * (np.clip(q, 0, 2) ** 2 - .72)) * w + .004 * bz(b, 7, 91) * w
    mur = np.minimum.reduce([np.where((x > FXO - .4) & (x < FXE + .4), np.abs(y - FY), 9), np.where((y > FY - .3) & (y < FYS + .1), np.abs(x - FXO), 9), np.where(x < FXO + .2, np.abs(y - FYS), 9), np.where(y > FY - .3, np.abs(x - FXE), 9), np.abs(y + 6.2)]); porte = np.exp(-(x / 1.5) ** 4) * (y < 0)
    return z + .060 * np.exp(-mur / .17) * (.7 + .6 * bz(b, 3, 15)) * (1 - porte)


FLAQUES = ((2.45, -2.80, 1.15, .40, .042), (-4.2, -3.55, .85, .34, .040), (8.75, -.35, .42, .80, .042), (-1.55, -2.50, .60, .26, .034))      # middle, half axes, depth


def flaque_rive(cx, cy, a, c, z, A, n, T, large=.25):
    """A sheet of water and its bank. A: the ground as delivered. The water is cut where the mud really comes out of it; a band of wet mud follows that line, laid on the ground, and hides the cut."""
    g = lambda x, y: (A.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)), 6)[0] or Vector((x, y, z + .01))).z
    t = np.arange(n) * 2 * PI / n; R = []
    for u in t:
        d = (a * math.cos(u), c * math.sin(u)); e = .10
        while e < 2.4 and g(cx + d[0] * e, cy + d[1] * e) < z + .001: e += .012
        R.append(e)
    R = np.minimum(R, .5 * (np.roll(R, 1) + np.roll(R, -1)) + .09)
    for _ in range(3): R = .5 * R + .25 * (np.roll(R, 1) + np.roll(R, -1))
    P = np.stack([cx + a * np.cos(t) * R, cy + c * np.sin(t) * R], 1); Q = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = np.stack([Q[:, 1], -Q[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]
    for _ in range(3): N = N + np.roll(N, 1, 0) + np.roll(N, -1, 0); N /= np.linalg.norm(N, axis=1)[:, None]
    W = P + N * .035; eau = make("eau", [(cx, cy, z)] + [(x, y, z) for x, y in W], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], "eau_flaque", True, [(x / T, y / T) for x, y in [(cx, cy), *W]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]); L *= max(1, round(L[-1] / .90)) / L[-1]; rows = ((-.075, 0), (0, .23), (.085, .50), (large - .02, 1)); V, F_, U = [], [], []
    for l, v in rows:
        for i in range(n + 1):
            x, y = P[i % n] + N[i % n] * l * (1 if l < 0 else .82 + .36 * noise.noise(Vector((i % n * .35, cx, l)))); V.append((x, y, max(z, *[g(x + dx, y + dy) for dx, dy in ((0, 0), (.03, 0), (-.03, 0), (0, .03), (0, -.03))]) + (.003 if l < 0 else .006 if l < .1 else .002))); U.append((L[i], v))
    m = n + 1; F_ = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(3) for i in range(n)]; return [eau, make("rive", V, F_, "boue_rive", True, U)]


def niveau(cx, cy, p):
    """Level of the water of a puddle: a little under the ground round it."""
    return -.40 + .012 * cx + (.004 if cy > -.4 else 0) - .030 * max(0, (-3.2 - cy) / 3) - .030


def coin(o, M, *S):
    """Takes the hidden edge of the wall away at an outer corner: it would lie in the face of the next wall."""
    I = M.inverted()
    for q in o:
        if q.name.startswith("dos"):
            bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(all(abs((I @ v.co).x - s) < 1e-4 for v in f.verts) for s in S)], context="FACES"); bm.to_mesh(q.data); bm.free()
    return o


# ------------------------------------------------------------------ walls
@objet((FXO - .04, FY - .06, FZ - .02), (FXE + .04, FY + .22, CH + .02), (1.9, -6.0, 1.25), (2.3, 0, 1.10), (-.8, -4.6, 2.7), angle=74, fond=("rue_sol",))
def facade_mur_rue():
    """The front: one coat of limewash a year until nobody was left to do it. The dado is blue against flies and the evil eye."""
    L = FXE - FXO; s = lambda x: x - FXO; z = -FZ; T = (s(PORTE_E[0]), z - .005, s(PORTE_E[1]), PORTE_E[2] + z)
    o = paroi("mur", F_S, L, FH, ZF, [breche(s(3.35), .52, .40, .24, 601), breche(s(6.75), 2.72, .30, .26, 602), breche(s(1.42), 2.92, .24, .15, 603), breche(s(5.05), 1.62, .17, .13, 604), breche(s(-1.02), .60, .13, .22, 605)], [T], .16, 61, onde=.008, du=.0,
              fissures=[fissure((T[2] + .01, T[3]), (s(1.32), 2.86), 301, .0040), fissure((T[0] - .01, T[3]), (s(-.98), 3.16), 302, .0036), fissure((s(3.55), .74), (s(4.62), 2.55), 303, .0036), fissure((s(6.62), 2.50), (s(5.75), .95), 304, .0034), fissure((s(5.12), 1.72), (s(4.98), 3.10), 305, .0028)])
    r = random.Random(77)
    for x, z0, z1 in ((-.512, .0, 2.13), (.512, .0, 2.13), (None, 0, 0)):      # mortar round the frame of the door, pushed in with the thumb: no daylight through
        P = [(x, FY + .166 + r.uniform(-.004, .004), z0 + (z1 - z0) * k / 13) for k in range(14)] if x else [(-.52 + 1.04 * k / 7, FY + .166 + r.uniform(-.004, .004), 2.128) for k in range(8)]; o.append(tube(P, [.0215 + r.uniform(-.0025, .0025) for _ in P], "ciment_use", 8))
    return [Piece("facade_mur_rue", coin(o, F_S, 0, L), son="ciment", note="face extérieure du couloir, de la cuisine et de la salle d'eau, côté rue ; la porte d'entrée (couloir/porte_entree) est au fond du renfoncement")]


@objet((FXO - .06, FY - .02, FZ - .02), (FXO + .16, FYS + .04, CH + .02), (-4.6, -.9, 1.25), (FXO, 1.2, 1.05), (-3.6, -2.2, 2.6), angle=62, fond=("rue_sol",))
def facade_mur_couloir():
    o = paroi("mur", F_C, FYS - FY, FH, ZF, [breche(1.05, .55, .22, .30, 611), breche(2.12, 2.42, .20, .16, 612)], (), .14, 62, onde=.008, du=.83, fissures=[fissure((1.12, .80), (1.72, 2.35), 311, .0034), fissure((2.20, 2.55), (2.72, 3.16), 312, .0030)]); return [Piece("facade_mur_couloir", coin(o, F_C, FYS - FY), son="ciment", note="face extérieure du mur gauche du couloir")]


@objet((FXW - .04, FYS - .06, FZ - .02), (FXO + .02, FYS + .16, CH + .02), (-3.2, -3.0, 1.25), (-3.4, FYS, 1.05), (-2.2, -2.4, 2.7), angle=62, fond=("rue_sol",))
def facade_mur_salon():
    o = paroi("mur", F_L, FXO - FXW, FH, ZF, [breche(.62, 2.74, .34, .24, 621), breche(2.86, 1.42, .15, .20, 622), breche(3.72, .42, .28, .20, 623)], (), .14, 63, onde=.008, du=.37, fissures=[fissure((.86, 2.60), (2.02, 1.10), 321, .0040), fissure((2.95, 1.64), (3.42, 3.05), 322, .0030)]); return [Piece("facade_mur_salon", coin(o, F_L, 0), son="ciment", note="mur du salon, en retrait de la rue")]


@objet((FXW - .20, FYS - .02, FZ - .02), (FXW + .18, CY1 + .04, CH + .02), (-11.2, 4.6, 1.5), (FXW, 6.7, 1.10), (-9.5, 3.4, 2.9), angle=60, fond=("rue_sol",))
def facade_mur_ouest():
    s = lambda y: CY1 - y; z = -FZ; T = [(s(b), c + z, s(a), d + z) for a, b, c, d in (FEN_CH, FEN_SAL)]
    o = paroi("mur", F_W, CY1 - FYS, FH, ZF, [breche(3.20, .62, .36, .24, 631), breche(4.35, 2.66, .26, .22, 632), breche(7.55, 1.62, .16, .24, 633), breche(.40, 1.72, .16, .22, 634)], T, .13, 64, onde=.008, du=.61,
              fissures=[fissure((T[0][2] + .01, T[0][1]), (2.95, .80), 331, .0036), fissure((T[1][0] - .01, T[1][3]), (4.52, 2.60), 332, .0034), fissure((T[1][2], T[1][1]), (7.10, .55), 333, .0034), fissure((T[0][0], T[0][3]), (.32, 3.10), 334, .0030)])
    coin(o, F_W, CY1 - FYS)
    for a, b, c, d in T:
        o += appui(a, c, b, F_W)
    return [Piece("facade_mur_ouest", o, son="ciment", note="côté du soleil couchant : fenêtres du salon et de la chambre")]


@objet((FXE - .24, FY - .02, FZ - .02), (FXE + .20, CY0 + .06, CH + .02), (11.2, -1.4, 1.3), (FXE, 1.9, 1.15), (10.4, -2.0, 2.8), angle=56, fond=("rue_sol",))
def facade_mur_est():
    """Side of the washroom, with its louvres high up; the last hand's breadth over the enclosure is closed with blocks."""
    s = lambda y: y - FY; z = -FZ; y0, y1, z0, z1 = 1.78, 2.34, 1.78, 2.26; t = (s(y0), z0 + z, s(y1), z1 + z)
    o = paroi("mur", F_E, CY0 - FY, FH, ZF, [breche(1.05, .58, .30, .22, 641), breche(3.42, 2.58, .26, .30, 642)], [t], .205, 65, onde=.008, du=1.13, fissures=[fissure((t[2] + .01, t[1]), (3.25, 1.10), 341, .0034), fissure((t[0] - .01, t[3]), (1.22, 3.10), 342, .0030)]); coin(o, F_E, 0); o += appui(t[0], t[2], t[1], F_E)
    q = box((FXE - .01 - CX1 + .02, .06, .66), ((CX1 + FXE - .03) / 2, CY0 - .031, 2.53), "cour_parpaing", bev=.004); boxuv(q); return [Piece("facade_mur_est", o + [q], son="ciment", note="mur de la salle d'eau, le long de la ruelle du portail")]


@objet((FXW - .20, FYS - .20, CH - .02), (FXO + .06, CY1 + .06, 3.05), (-2.6, -3.4, .9), (-3.6, 2.7, 2.90), (-2.4, -2.2, 1.6), angle=46, fond=("facade_mur_ouest",))
def facade_toit():
    """The roof slab over the living room and the bedroom, the same pour as the rest: the drip edge gone where the bars rusted."""
    r = random.Random(29); o = []; x0, x1, y0, y1 = FXW - .14, -1.25, FYS - .14, CY1; ec1, ec2 = [(.95, .46), (2.65, .34)], [(2.1, .40), (5.0, .55), (7.3, .32)]
    def rive(a, b, ecl, n):
        a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; m = Vector((-t.y, t.x)); P = []; e = 0
        for s in sorted(set(list(np.linspace(0, L, n)) + [c + l * k for c, l in ecl for k in np.linspace(-.5, .5, 9)])):
            e = e * .7 + r.uniform(-1, 1) * .0018; k = max([0] + [1 - (abs(s - c) / (l * .5)) ** 4 for c, l in ecl if abs(s - c) < l * .5]); P.append(tuple(a + t * s + m * (e * (0 < s < L) + k * .034 * r.uniform(.7, 1.15))))
        return P[:-1]
    C = rive((x0, y0), (x1, y0), ec1, 60) + rive((x1, y0), (x1, y1), [], 12) + rive((x1, y1), (x0, y1), [], 40) + rive((x0, y1), (x0, y0), [(y1 - y0 - c, l) for c, l in ec2], 80); q = plaque([C], .16, .007, "beton_coffre"); q.data.transform(Tr(0, 0, CH + .08)); boxuv(q); o.append(q)
    for s, l in ec1:
        o += [tube([(x0 + s - l * .5, y0 + .020, CH + z), (x0 + s, y0 + .012, CH + z - .003), (x0 + s + l * .5, y0 + .020, CH + z)], .0052, "fer_rouille", 6) for z in (.045, .115)]
    for s, l in ec2:
        o += [tube([(x0 + .020, y0 + s - l * .5, CH + z), (x0 + .012, y0 + s, CH + z - .003), (x0 + .020, y0 + s + l * .5, CH + z)], .0052, "fer_rouille", 6) for z in (.045, .115)]
    return [Piece("facade_toit", o, son="ciment", note="dalle au-dessus du salon et de la chambre ; continue cour/toit_terrasse")]


@objet((-4.85, CY1 - .06, -.75), (-4.25, 19.0, 4.62), (-12.5, 9.5, 1.9), (-4.6, 14.9, 1.75), (-10.5, 9.0, 4.5), angle=52)
def facade_pignon():
    """West gable of the old house, over the flat roof: bare rubble, a slit for the smoke."""
    M = Matrix(((0, 0, -1, -4.60), (-1, 0, 0, 18.95), (0, 1, 0, -.72), (0, 0, 0, 1))); z = .72; c = [(0, 0), (18.95 - CY1 + .01, 0), (18.95 - CY1 + .01, 2.36 + z), (18.95 - 15.05, 4.52 + z), (0, 2.36 + z)]; t = (3.80, 2.62 + z, 3.98, 3.10 + z)
    return [Piece("facade_pignon", mur_nu("mur", M, c, .24, 9000, "moellons_cour", .060, 18, .070, trous=[t]) + [box((.02, .24, .54), (-4.42, 18.95 - 3.89, 2.86), "noir", bev=0)], son="pierre", note="pignon ouest de l'axxam")]


# ------------------------------------------------------------------ the door step
def sdf_dalle(cx, cy, cz, a, b, c, use, g, r=.012):
    """Block of cement or stone, its top worn hollow in the middle, its arris chipped."""
    return lambda x, y, z: rbox(x, y, z, (cx, cy, cz), (a, b, c), r) + use * np.exp(-((x - cx) / (a * .55)) ** 2) * np.exp(-((y - cy + b * .25) / (b * .8)) ** 2) * (z > cz) + .0022 * bruit(x + g, y, z, 5) + .0007 * bruit(x, y + g, z, 45) + .020 * np.clip(bruit(x + g, y, z * .4, 7) - .30, 0, 1)


@objet((-1.10, -1.62, -.56), (1.10, -.02, .09), (1.75, -3.1, 1.15), (0, -.85, -.15), (-1.3, -2.6, 2.1), angle=36)
def perron():
    """Two steps of cement and a threshold of terrazzo, hollowed by three generations; an iron to scrape the mud off."""
    o = [solide(sdf_dalle(0, -.66, -.29, .86, .44, .262, .013, 1), (-.90, -1.13, -.58), (.90, -.20, 0), .0155, "ciment_use", 3800, "palier"), solide(sdf_dalle(0, -1.27, -.385, 1.02, .19, .172, .010, 2), (-1.06, -1.50, -.58), (1.06, -1.05, -.19), .0155, "ciment_use", 2600, "marche")]
    s = solide(sdf_dalle(0, -.175, -.030, .515, .115, .025, .006, 3, .006), (-.54, -.32, -.07), (.54, -.03, .01), .0085, "granito", 1500, "seuil"); o.append(s)
    x, y = .70, -.93; o += [box((.008, .030, .115), (x + k * .095, y, .030), "fer_rouille", bev=.002) for k in (-1, 1)] + [box((.200, .005, .042), (x, y, .058), "fer_rouille", bev=.0015)]
    return [Piece("perron", o, son="ciment", note="deux marches et seuil ; décrottoir")]


# ------------------------------------------------------------------ on the wall
def etiq(o, cle, M, w, h):
    """Prints a cell of papiers_facade on o, seen along the local axes of M (x right, y up)."""
    x, y, a, b = PAPIERS_F[cle]; I = M.inverted(); lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops:
        p = I @ o.data.vertices[l.vertex_index].co; u, v = min(.995, max(.005, p.x / w + .5)), min(.995, max(.005, p.y / h + .5)); lay.data[l.index].uv = ((x + u * a) / 2048, 1 - (y + (1 - v) * b) / 2048)
    o["uv"] = 1; return o


def papier(cle, w, f, dos=None, nu=14, ep=.0004):
    """A sheet, width w, height after its cell, bent by z = f(x, y). dos: cell of the back."""
    c = PAPIERS_F[cle]; h = w * c[3] / c[2]; nv = max(4, round(nu * h / w)); V, F_, U = [], [], []; n = nu + 1; m = (nu + 1) * (nv + 1)
    for k, cel in ((0, c), (1, PAPIERS_F[dos or cle])):
        for j in range(nv + 1):
            for i in range(n):
                u, v = i / nu, j / nv; x, y = (u - .5) * w, (v - .5) * h; V.append((x, y, f(x, y) + (ep if k == 0 else 0))); q = u if k == 0 else 1 - u; U.append(((cel[0] + 4 + q * (cel[2] - 8)) / 2048, 1 - (cel[1] + 4 + (1 - v) * (cel[3] - 8)) / 2048))
    for k in (0, 1):
        for j in range(nv):
            for i in range(nu):
                a = k * m + j * n + i; q = (a, a + 1, a + n + 1, a + n); F_.append(q if k == 0 else q[::-1])
    for A in ([(i, i + 1) for i in range(nu)], [(nu + j * n, nu + (j + 1) * n) for j in range(nv)], [(nv * n + i + 1, nv * n + i) for i in range(nu)], [((j + 1) * n, j * n) for j in range(nv)]):
        F_ += [(a, m + a, m + b, b) for a, b in A]
    o = make("papier", V, F_, "papiers_facade", True, U); return lisser(o, 60), h


@objet((-1.02, FY - .06, 1.60), (-.64, FY + .02, 1.98), (-.62, -1.65, 1.70), (-.83, FY, 1.79), (.3, -1.8, 2.5), haut=False, angle=16, expo=.5)
def numero_maison():
    """Enamelled number plate, domed, chipped by stones; one screw is newer than the other."""
    w, h = .160, .120; o = []; V, F_ = [], []; n = 12
    q = nappe("plaque", lambda x, y: .0085 * (1 - (x / (w / 2)) ** 4) * (1 - (y / (h / 2)) ** 4), np.linspace(-w / 2, w / 2, n + 1), np.linspace(-h / 2, h / 2, n + 1), "papiers_facade"); G = F_S @ Tr(-.83 - FXO, 1.79 - FZ, .0040) @ Rz(.025); etiq(q, "numero", Matrix.Identity(4), w, h); o.append(q); o += [plaque([rrect(w, h, .004, 2)], .0012, .0002, "tole_noire" if "tole_noire" in SIZE else "fer_rouille")]
    for x in (-.066, .066):
        o += [tour(arrondi([(.0045, 0), (.0042, .0016), (0, .0024)], .001, 1), "fer_rouille" if x < 0 else "laiton", 10, (x, 0, .0040)), box((.0070, .0010, .0008), (x, 0, .0064), "noir", (0, 0, .7 if x < 0 else 1.9), 0)]
    return [Piece("numero_maison", poser(o, M=G), masse=.15, son="métal", note="le 17")]


@objet((1.54, FY - .06, 1.18), (1.96, FY + .02, 1.72), (1.72, -1.75, 1.50), (1.75, FY, 1.44), (.9, -2.0, 2.4), haut=True, angle=20, expo=.5)
def avis_mur():
    """Notice of the town hall, pasted crooked, one corner coming off: the water, and the cattle not to be let out at night."""
    def f(x, y):
        d = max(0, (x + y * .7) - .115); return .0012 + .0010 * noise.noise(Vector((x * 22, y * 22, 5))) + .0009 * abs(noise.noise(Vector((x * 60, y * 40, 2)))) + min(.045, 5.2 * d * d + .15 * d)
    q, h = papier("avis", .300, f, "facture", 22); lay = q.data.uv_layers.active; me = q.data; k = len(me.vertices) // 2; dos = PAPIERS_F["avis"]
    for p in me.polygons:                                                      # bare paper at the back
        if min(p.vertices) >= k:
            for l in p.loop_indices:
                w_ = me.vertices[me.loops[l].vertex_index].co; lay.data[l].uv = ((1700 + w_.x * 1500) / 2048, 1 - (660 + w_.y * 1200) / 2048)
    return [Piece("avis_mur", poser([q], M=F_S @ Tr(1.75 - FXO, 1.44 - FZ, .004) @ Rz(-.035)), son="papier", note="affiche de la mairie : eau coupée, bétail à rentrer la nuit")]


BL = (1.13, 1.12)                                              # letter box: middle, underside


@objet((.90, FY - .22, 1.04), (1.42, FY + .01, 1.54), (.72, -1.55, 1.52), (1.14, FY - .06, 1.27), (.1, -1.7, 2.3), haut=False, angle=26, expo=.5)
def boite_lettres():
    """Home-made letter box of blue sheet iron: flap, lock, a name on a card. Three weeks of post inside; one letter still in the slot."""
    x0, z0 = BL; w, h, p = .280, .345, .110; e = .0016; m = "tole_bleue"; G = Tr(x0, FY - .006, z0) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # X right, Y up, Z out of the wall
    o = [box((w, h, e), (0, h / 2, e / 2), m, bev=.0004)] + [box((e, h, p), (s * (w - e) / 2, h / 2, p / 2), m, bev=.0004) for s in (-1, 1)] + [box((w, e, p), (0, e / 2, p / 2), m, bev=.0004)]
    o += [loft([[(x, h - .001, -.002), (x, h - .001 - .028, p + .022), (x, h - .001 - .034, p + .022), (x, h - .006, p + .020), (x, h + .008, -.002)][:0] or [(x, h + .012, 0), (x, h - .006, p + .024), (x, h - .018, p + .024), (x, h - .018, p + .0226), (x, h - .0075, p + .0226), (x, h + .0105, 0)] for x in (-w / 2 - .012, w / 2 + .012)], m, (True, True), 20)]
    o += [box((.016, .012, .0016), (s * (w / 2 - .010), .012, p - .0025), m, bev=.0003) for s in (-1, 1)] + [tour(arrondi([(.006, 0), (.0055, .002), (0, .003)], .001, 1), "fer_rouille", 9, (x, y, e)) for x in (-.09, .09) for y in (.05, .29)]
    P = [Piece("boite_lettres", poser(o, M=G), masse=1.6, son="tôle", note="vrai intérieur, 28 x 34 x 11 cm : où cacher une lettre ou une clé")]
    dw, dh = w - .006, h - .0235; c = [rrect(dw, dh, .004, 2), [(a, b + dh / 2 - .062) for a, b in rrect(.200, .020, .003, 2)][::-1]]; d = [plaque(c, .0016, .0003, m)]; d[0].data.transform(Tr(0, dh / 2 + .004, p + .0012)); yf = dh + .004 - .062
    d += [box((.222, .0016, .012), (0, yf + .0165, p + .0070), m, (.5, 0, 0), .0004), box((.222, .034, .0014), (0, yf + .0165 - .017 * math.cos(1.0), p + .0078 + .017 * math.sin(1.0)), m, (-1.0, 0, 0), .0004), box((dw, .010, .003), (0, .010, p + .0030), m, bev=.0008)]
    k = plaque([rrect(.128, .047, .002, 2)], .0010, .0002, "papiers_facade"); k.data.transform(Tr(-.020, .170, p + .0026)); etiq(k, "boite", Tr(-.020, .170, 0), .128, .047); d.append(k); d += [tour(arrondi([(.0110, 0), (.0105, .0030), (.0085, .0040), (0, .0040)], .0006, 1), "laiton", 18, (.108, .130, p + .0018)), box((.0016, .0070, .0006), (.108, .130, p + .0059), "noir", bev=0)] + [box((.004, .030, .0045), (.108, .130, p - .0030), "fer_rouille", bev=.0006)]
    d += [tour([(0, -.018), (.0035, -.018), (.0035, .018), (0, .018)], "fer_rouille", 8, (-dw / 2 - .0005, y, p + .0040), (PI / 2, 0, 0)) for y in (.055, .270)]; H_ = G @ Tr(-dw / 2 - .0005, 0, p + .0040)
    P.append(Piece("boite_lettres_porte", poser(d, M=G), "ouvrant", tuple(H_.translation), (0, 0, 1), -112, masse=.4, son="tôle", note="fermée à clé ; ou à forcer avec la pelle", montre=0, contact=("boite_lettres", "lettre_fente")))
    r = random.Random(661); z = .0040
    for i, (cle, dos, l) in enumerate((("facture", "facture_dos", .110), ("avion", "avion_dos", .160), ("carte", "carte_dos", .140), ("avion", "avion_dos", .160))):      # leaning in a heap
        f = lambda x, y, i=i: .0030 * math.sin(x * 14 + i) + .0022 * math.sin(y * 17 + i * 2); q, hh = papier(cle, l, f, dos, 10); a = (.02, -.10, .06, .13)[i]; q.data.transform(Tr((-.055, .035, .020, -.030)[i], hh / 2 * math.cos(a) + .5 * l * abs(math.sin(a)) + .0035, .020 + i * .0135) @ Rx(-.055) @ Rz(a)); P.append(Piece("lettre_boite_%d" % (i + 1), poser([q], M=G), "libre", masse=.012, son="papier", note=("facture d'électricité, dernier rappel", "lettre par avion, timbrée le 24 octobre 1989", "carte postale de Marseille", "seconde lettre par avion")[i], contact=("boite_lettres", "boite_lettres_porte") + tuple("lettre_boite_%d" % j for j in range(1, 5))))
    q, hh = papier("avion", .160, lambda x, y: .0016 * math.sin(x * 20), "avion_dos", 8); q.data.transform(Tr(.012, yf + .002, p + .012) @ Rz(PI / 2 * 0) @ Rx(-1.36) @ Tr(0, 0, 0)); P.append(Piece("lettre_fente", poser([q], M=G), "libre", masse=.012, son="papier", note="lettre restée dans la fente ; tombe quand la porte s'ouvre", contact=("boite_lettres", "boite_lettres_porte"))); return P


# ------------------------------------------------------------------ seats
@objet((2.10, FY - .62, -.62), (4.55, FY + .02, .22), (1.4, -3.0, 1.05), (3.25, -.42, -.15), (1.3, -3.2, 2.0), angle=40, expo=.4)
def banc_pierre():
    """The bench of the old men: a slab of schist on two piles of stones, shiny where they sat; a coffee glass was left on it."""
    zt = .055; o = []; r = random.Random(671); xs = (2.58, 4.06)
    for x in xs:
        gs = float(sol(x, -.45)); zb = gs - (zt - .075 - gs) / 3.3 * .72
        for i in range(4):                                                     # dry courses
            for j in range(2):
                h = (zt - .075 - zb) / 4; a, b = r.uniform(.105, .135), r.uniform(.095, .115); cx, cy, cz = x + (j - .5) * .19 * (1 if i % 2 else 0) + r.uniform(-.015, .015), FY - .235 + (j - .5) * .20 * (0 if i % 2 else 1), zb + h * (i + .5); a = a if i % 2 else a * 1.45; b = b * (1.55 if i % 2 else 1); g = i * 7 + j * 3 + x
                o.append(solide(lambda X, Y, Z, cx=cx, cy=cy, cz=cz, a=a, b=b, h=h, g=g: rbox(X, Y, Z, (cx, cy, cz), (a, b, h / 2 - .003), .022) + .014 * bruit(X + g, Y, Z, 8) + .003 * bruit(X, Y + g, Z, 34), (cx - a - .02, cy - b - .02, cz - h / 2 - .01), (cx + a + .02, min(FY - .001, cy + b + .02), cz + h / 2 + .012), .0135, "pierre_meule", 260, "pierre")); boxuv(o[-1])
    q = solide(lambda x, y, z: rbox(x, y, z, (3.32, FY - .235, zt - .036), (1.06 + .05 * np.sin(y * 9), .215 + .022 * np.sin(x * 3.1) + .010 * np.sin(x * 11), .034), .012) + .006 * bruit(x, y, z * .3, 6) + .0022 * bruit(x, y, z * 5, 16) + .006 * np.exp(-((np.abs(x - 3.32) - .45) / .22) ** 2 - ((y - FY + .24) / .13) ** 2) * (z > zt - .03), (2.16, FY - .50, zt - .085), (4.48, FY - .001, zt + .012), .0145, "pierre_meule", 5200, "dalle"); boxuv(q); o.append(q)
    P = [Piece("banc_pierre", o, son="pierre", note="banc des vieux, contre la façade")]; b = arbre(q); gx, gy = 2.86, FY - .20; z = b.ray_cast(Vector((gx, gy, 1)), Vector((0, 0, -1)))[0].z + .0006
    v = [tour(arrondi([(0, .0004), (.0215, .0004), (.0235, .002), (.0290, .074), (.0296, .0755), (.0280, .0755), (.0222, .006), (0, .0050)], [0, .001, .002, .001, .0006, .0006, .003, 0], 2), "verre_vitre", 26, (gx, gy, z)), tour([(.0226, .0100), (.0214, .0060), (0, .0056)], "noir", 20, (gx, gy, z))]; P.append(Piece("verre_cafe", v, "libre", masse=.11, son="verre", note="café de la veillée, séché au fond", contact=("banc_pierre",))); return P


def chaise_pliante(ouverte=True):
    """Folding chair hired for weddings and wakes: painted tube, five slats for the seat, two for the back. Returns the parts, feet on z = 0, the back towards -y."""
    m, b = "metal_peint", "bois_verni"; o = []; L = .205; l = .184; A = [(.200, 0), (-.100, .455), (-.195, .815)] if ouverte else [(0, .004), (.004, .47), (-.030, .845)]; B = [(-.230, 0), (.180, .425)] if ouverte else [(.028, .012), (.030, .600)]      # (y, z) of the two frames
    T = lambda P, x: [(x, y, z) for y, z in P]
    top = [(-L, *A[-1])]; o.append(tube(coude(T(A, -L) + [(L, *A[-1])] + T(A, L)[::-1][1:], .045, 4), .0105, m, 9)); o.append(tube(coude(T(B, -l) + [(l, *B[-1])] + T(B, l)[::-1][1:], .030, 4), .0095, m, 9))
    at = lambda P, t: tuple(P[0][k] + (P[1][k] - P[0][k]) * t for k in (0, 1)); y, z = at(A, .16); o.append(tube([(-L, y, z), (L, y, z)], .0070, m, 9)); y, z = at(B, .14); o.append(tube([(-l, y, z), (l, y, z)], .0070, m, 9))
    if ouverte:
        t = .52; ya, za = at(A, t); o += [tube([(s * (l - .004), ya, za), (s * (L + .012), ya, za)], .0045, "fer_rouille", 8) for s in (-1, 1)]
    for s in (-1, 1):                                                          # rubber shoes
        for P, x in ((A, L), (B, l)):
            y, z = P[0]; d = (Vector((0, P[1][0] - y, P[1][1] - z))).normalized(); o.append(tube([Vector((s * x, y, z + .0145)) - d * .012, Vector((s * x, y, z + .0145)) + d * .022], .0145, "caoutchouc", 10)); boxuv(o[-1])
    r = random.Random(3)
    if ouverte:                                                                # seat: rails and slats, tilted a little
        zs = lambda y: .452 + (y - .02) * .05; o += [tube([(s * .160, -.150, zs(-.150) - .008), (s * .160, .205, zs(.205) - .008)], .0065, m, 8) for s in (-1, 1)]
        for i in range(5):
            y = -.135 + i * .078; o.append(planche(.372, .058, .0125, (0, y, zs(y) + .0050), b, .0040, .0006, (.05, 0, 0))); o += [tour(arrondi([(.0045, 0), (.004, .0012), (0, .0016)], .0005, 1), "fer_rouille", 7, (s * .160, y, zs(y) + .0108)) for s in (-1, 1)]
    else:
        for i in range(5):
            z = .165 + i * .078; o.append(planche(.372, .0125, .058, (0, .046, z), b, .0040, .0006))
        o += [tube([(s * .160, .036, .135), (s * .160, .036, .510)], .0065, m, 8) for s in (-1, 1)]
    (ya, za), (yb, zb) = A[1], A[2]; inc = math.atan2(yb - ya, zb - za)
    for t in (.38, .80):
        o.append(planche(.420, .0125, .058, (0, ya + (yb - ya) * t + .0145, za + (zb - za) * t), b, .0040, .0006, (-inc, 0, 0)))
    return o


@objet((-5.60, .30, -.62), (-1.95, FYS + .01, 1.15), (-3.0, -2.6, 1.45), (-3.75, 1.9, .10), (-1.8, -1.9, 2.3), angle=52, expo=.4)
def chaises_veillee():
    """The chairs of the wake: folded against the wall, one fallen, and one, open, that somebody turned to face the corner."""
    P = []; r = random.Random(681); z = lambda x, y: float(sol(x, y))
    def pose(n, o, M, note):
        c = arbre(join(o, "c")) if 0 else None; P.append(Piece("chaise_pliante_%d" % n, poser(o, M=M), "libre", masse=3.4, son="métal et bois", note=note, contact=tuple("chaise_pliante_%d" % k for k in range(1, 7))))
    for i in range(4):                                                         # leaning, one on the other
        a = .20 + .012 * i; y = FYS - .26 - i * .078; x = -3.05 + (0, .05, -.03, .16)[i]; M = Tr(x, y, max(z(x - .2, y), z(x + .2, y)) + .003) @ Rz((.0, .02, -.03, .05)[i]) @ Rx(-a); pose(i + 1, chaise_pliante(False), M, "pliée, appuyée contre le mur du salon")
    x, y = -4.98, 2.02; o = chaise_pliante(True); a = .72; n = Vector((-(z(x + .2, y) - z(x - .2, y)) / .4, -(z(x, y + .2) - z(x, y - .2)) / .4, 1)).normalized(); q = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4(); pose(5, o, Tr(x, y, z(x, y) + .004) @ q @ Rz(a), "ouverte, tournée vers le coin du mur")
    x, y = -2.55, .92; o = chaise_pliante(True); M = Tr(x, y, 0) @ Rz(2.1) @ Rx(-PI / 2 - .235) @ Rz(0); poser(o, M=M); lo = min(v.co.z - z(v.co.x, v.co.y) for q_ in o for v in q_.data.vertices); poser(o, M=Tr(0, 0, -lo + .001)); P.append(Piece("chaise_pliante_6", o, "libre", masse=3.4, son="métal et bois", note="renversée")); return P


@objet((-2.10, -.10, -.62), (-1.22, .78, CH + .06), (-3.9, -1.9, 1.35), (-1.60, .32, .95), (-3.3, -2.4, 2.6), haut=True, angle=44, expo=.4)
def descente_pluie():
    """Zinc down pipe from the roof into an oil drum: the water of the days without water. The last length has come off its collar."""
    x, y = FXO - .075, .32; g = "zinc_galva"; o = [tube([(x, y, CH + .02), (x, y, 1.62)], .042, g, 20), tour(arrondi([(.0425, -.03), (.0470, -.03), (.0470, .03), (.0425, .03)], .002, 1), g, 24, (x, y, 1.64))] + [tour(arrondi([(.0425, -.018), (.0455, -.014), (.0455, .014), (.0425, .018)], .002, 1), g, 24, (x, y, z)) for z in (2.62, 2.12)]
    for z in (2.40, 1.78):
        o += [tour(arrondi([(.0425, -.010), (.0450, -.009), (.0450, .009), (.0425, .010)], .0008, 1), "fer_rouille", 24, (x, y, z)), box((.036, .005, .016), (x + .058, y, z), "fer_rouille", bev=.001)] + vis((FXO - .001, y, z), (-1, 0, 0), .006, "fer_rouille", .4)
    o += [tube(coude([(x, y, 1.60), (x - .010, y - .015, .98), (x - .20, y + .02, .62)], .10, 7), .0435, g, 20)]
    fx, fy = FXO - .345, .36; zf = max(float(sol(fx + a, fy + b)) for a in (-.2, .2) for b in (-.2, .2)) - .012; R_, H_ = .286, .870; pr = [(0, .012), (R_ - .012, .012), (R_ - .008, 0), (R_ + .004, 0), (R_ + .004, .012), (R_, .018)]
    for k, z_ in ((.30, (.09, .14, .19, .24)), (.58, (.37, .42, .47, .52))):
        pr += [(R_, z) for z in z_] + [(R_, k - .022), (R_ + .010, k - .008), (R_ + .010, k + .008), (R_, k + .022)]
    pr += [(R_, H_ - .010), (R_ + .005, H_ - .006), (R_ + .005, H_ + .004), (R_ - .004, H_ + .004), (R_ - .004, H_ - .02)] + [(R_ - .004, z) for z in (.58, .52, .47, .42, .37, .30, .24, .19, .14, .09, .05)] + [(0, .05)]; f = [tour(arrondi(pr, [0] + [.003] * (len(pr) - 2) + [0], 1), "tole_bleue", 56, (fx, fy, zf))]
    for v in f[0].data.vertices:                                               # knocked in
        d = v.co - Vector((fx - .26, fy - .14, zf + .46)); v.co += Vector((.040, .022, 0)) * math.exp(-(d.length / .13) ** 2); d = v.co - Vector((fx - .05, fy - .28, zf + .18)); v.co += Vector((.004, .028, 0)) * math.exp(-(d.length / .10) ** 2)
    return [Piece("descente_pluie", o, son="tôle", note="descente d'eau du toit"), Piece("fut_eau", f, "libre", masse=160, son="tôle", note="bidon de 200 litres, plein d'eau de pluie : trop lourd pour bouger ; vide, 15 kg", contact=("descente_pluie",)), Piece("fut_eau_eau", [tour([(R_ - .0045, zf + .765), (0, zf + .765)], "eau_noire", 40, (fx, fy, 0))], son="eau", note="surface de l'eau, sans collision")]


@objet((-1.24, -.98, -.60), (-.80, FY + .02, .62), (-.35, -2.55, .85), (-1.03, -.60, .02), (.4, -2.4, 1.9), haut=True, angle=24, expo=.4)
def pots_fleurs():
    """Oil tins turned into flower pots, one on each side of nobody's way: basil dead on its stalks."""
    r = random.Random(691); P = []
    for n, (x, y, w, h, m, a) in enumerate(((-1.04, -.47, .190, .275, "tole_bleue", .10), (-1.06, -.82, .165, .215, "fer_rouille", -.32))):
        z0 = float(sol(x, y)) - .004; e = .0014; A = [rrect(w - 2 * i, w - 2 * i, .018, 3) for i in (0, .0010, 0, .0010, 0, .0025)]; zs = [0, h * .30, h * .33, h * .63, h * .66, h]; q = [loft([[(u, v, z) for u, v in c] for c, z in zip(A, zs)] + [[(u, v, z) for u, v in rrect(w - 2 * k, w - 2 * k, .016, 3)] for z, k in ((h + .001, .0045), (h - .004, .0055), (h - .035, .0045))], m, (True, False), 30)]
        q += [nappe("terre", lambda X, Y: h - .030 + .010 * bz((X, Y), 14, 5 + n) + .012 * np.exp(-(X * X + Y * Y) / .003), np.linspace(-w / 2 + .004, w / 2 - .004, 10), np.linspace(-w / 2 + .004, w / 2 - .004, 10), "cour_terre")]; V, F_, U = [], [], []
        for i in range(9):                                                     # woody stalks
            t = r.uniform(0, 6.28); d = Vector((math.cos(t) * .45, math.sin(t) * .45, 1)).normalized(); p = Vector((r.gauss(0, .018), r.gauss(0, .018), h - .030)); L = r.uniform(.12, .26); C = [p, p + d * L * .5 + Vector((0, 0, .01)), p + d * L + Vector((d.x, d.y, 0)) * .05]; q.append(tube(spline(C, 3), [.0026, .0024, .0022, .0020, .0018, .0015, .0012], "bois_gris", 5))
            for k in range(5):
                s = r.uniform(.35, 1); b = p + d * L * s; t2 = r.uniform(0, 6.28); u = Vector((math.cos(t2), math.sin(t2), r.uniform(.2, .9))).normalized(); q.append(tube([b, b + u * r.uniform(.02, .06)], [.0013, .0006], "bois_gris", 4))
        for i in range(12):
            t = r.uniform(0, 6.28); p = Vector((r.uniform(-.05, .05), r.uniform(-.05, .05), h - .034)); d = Vector((math.cos(t), math.sin(t), 0)); l, hh = r.uniform(.05, .10), r.uniform(.07, .15); u0 = r.random(); k = len(V); lean = d.cross(Vector((0, 0, 1))) * r.uniform(-.4, .4) * hh
            for j in (0, 1):
                for s in (-1, 1):
                    V.append(tuple(p + d * l * s + Vector((0, 0, hh * j)) + lean * j)); U.append((u0 + s * l / .62, .5 + .006 + .488 * j))
            F_.append((k, k + 1, k + 3, k + 2))
        q.append(maille("tiges", V, F_, ["herbes_seches"], [0] * len(F_), [[U[i] for i in f] for f in F_])); P.append(Piece("pot_fleurs_%d" % (n + 1), poser(q, M=Tr(x, y, z0) @ Rz(a)), "libre", masse=5.5 if n == 0 else 3.5, son="tôle", note="basilic mort ; bidon d'huile" + (" : on y cache la clé de secours, sous le fond" if n == 0 else "")))
    return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
