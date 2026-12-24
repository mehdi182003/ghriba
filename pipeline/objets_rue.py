"""The lane in front of the house and what is seen from it, for Unreal: ground, dry-stone walls, olive tree, electric pole, covered car, hills, snow on the ridge. Same rules as objets_facade.py, same folder (facade/).

usage: objets_rue.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_facade import *
from objets_jardin import Feuillage
from formes import tissu
import textures_vegetal

AVANT = set(ATELIER)
lieu("facade")
formes.FIN = .006
WOOD.update({"ecorce_ancienne", "poteau_bois", "bois_coupe"})
MR, XR, YR, YT, YJ = -6.20, 11.50, 13.45, -.45, 2.90           # walls: far side of the lane, east of the yard lane, its end, bank of the lane, garden
XA0, XA1 = -13.2, 18.6                                         # ends of the lane
OL = (5.45, -5.32)                                             # olive tree
PO = (-1.95, -5.72)                                            # electric pole
AUTOUR_F.update({k: ("muret_rue_ouest", "muret_rue_est", "terrain_proche") for k in ("olivier", "poteau_rue", "voiture_bachee", "rue_sol", "cailloux_rue", "herbes_rue", "eboulis_rue", "barriere_rue", "muret_rue_ouest", "muret_rue_est", "flaques_rue")})
AUTOUR_F.update({k: ("mur_ruelle", "mur_talus", "terrain_proche") for k in ("mur_ruelle", "mur_talus")}, mur_jardin=("terrain_proche",))
AUTOUR_F.update({k: ("muret_rue_ouest", "muret_rue_est", "mur_ruelle", "mur_talus", "mur_jardin", "terrain_proche") for k in ("plantes_rue", "lierre_rue")})


def bloc(t, g, plat=.6, tris=90):
    """Loose stone of bare rock: broken along a few planes, edges knocked off by the years, a chip or two gone. Its drawing is taken anywhere on the sheet."""
    r = random.Random(g); N_ = [Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * .8)).normalized() for _ in range(11)] + [Vector((r.gauss(0, .10), r.gauss(0, .10), s_)).normalized() for s_ in (1, -1)]; D = [r.uniform(.62, 1.0) for _ in range(11)] + [plat * r.uniform(.85, 1.1), plat]; ry = r.uniform(.62, .95); C = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.85, 1.05), r.uniform(.16, .34)) for _ in range(3)]; k = .050
    def f(x, y, z):
        X, Y, Z = x / t, y / (t * ry), z / t; e = np.stack([X * a.x + Y * a.y + Z * a.z - b for a, b in zip(N_, D)]); m = e.max(0); d = np.maximum(m + k * np.log(np.exp((e - m) / k).sum(0)), np.sqrt(X * X + Y * Y * 1.1 + Z * Z) - 1.12)            # never beyond the box it is cut in
        for c, q in C:
            d = np.maximum(d, q - np.sqrt((X - c.x) ** 2 + (Y - c.y) ** 2 + (Z - c.z) ** 2))
        return t * (.80 * d + .060 * bruit(x + g * t, y, z, 2.0 / t) + .022 * bruit(x, y + g * t, z, 6.5 / t))
    m = t * 1.45; q = solide(f, (-m, -m, -m), (m, m, m), t * (.125 if tris < 130 else .085), "rocher", tris, "bloc"); me = q.data
    from scipy.spatial import ConvexHull; me.calc_loop_triangles(); co = np.array([v.co for v in me.vertices]); ft = np.array([f.vertices for f in me.loop_triangles]); vol = abs(np.einsum("ij,ij->i", co[ft[:, 0]], np.cross(co[ft[:, 1]], co[ft[:, 2]])).sum()) / 6
    if len(me.vertices) - len(me.edges) + len(me.polygons) != 2 or vol < .83 * ConvexHull(co).volume:      # a chip went right through or left a thin blade: another stone
        bpy.data.objects.remove(q); return bloc(t, g + 1000, plat, tris)
    boxuv(q, SIZE["rocher"], (r.random(), r.random())); q["uv"] = 1; return q


def rampe(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def terrain(x, y):
    """Ground beyond the walls: the hill climbs to the north, falls to the south into the valley, and rises again on the other side."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.broadcast_arrays(x, y); x, y = b; s = MR - .1 - y; sud = np.interp(s, [0, .8, 6, 30, 95, 150, 260, 420], [-1.25, -1.5, -2.5, -11.5, -36, -58, -92, -140])
    route = -.46 + .012 * np.clip(x, -30, 30); w = rampe((x - 4) / 3); nord = (-.35 + .30 * np.maximum(0, y - 19.2)) * (1 - w) + (1.12 + .05 * np.clip(x - XR, 0, 14) + .045 * np.maximum(0, y - 2) + .26 * np.maximum(0, y - YR) + .22 * (y > YR)) * w; nord = nord - .06 * np.clip(-7 - x, 0, 40)
    lar = .02 + 1.8 * np.maximum(rampe((x - XA1 + .2) / 2), rampe((XA0 + .2 - x) / 2)) + .5 * np.maximum(0, np.maximum(x - XA1 - 2, XA0 - 2 - x)); bas = np.where(x > 4, YT, YJ - .02); k = rampe((y - bas) / lar); z = np.where(s > 0, sud + route + .46, route * (1 - k) + nord * k)
    loin = rampe(np.maximum.reduce([s - 1, x - XA1, XA0 - x, y - 20]) / 25); return z + .10 * bz(b, .35, 51) + .045 * bz(b, 1.3, 53) + loin * (2.6 * bz(b, .022, 55) + .9 * bz(b, .07, 57)) + .012 * bz(b, 5, 59)


def talus(o):
    """Where the ground is too steep to be painted from above, the drawing is laid from the side: no more streaks."""
    me = o.data; T = SIZE[o.data.materials[0].name.split(".")[0]]; uv = me.uv_layers.active.data
    for p in me.polygons:
        if p.normal.z < .62:
            k = 1 if abs(p.normal.x) > abs(p.normal.y) else 0
            for l in p.loop_indices:
                c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (c[k] / T, c.z / T + .37)
    return o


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
    return [Piece("rue_sol", [nappe("rue", sol, X, Y, "rue_terre", garde, 22000)], son="boue", note="rue, renfoncement devant le salon et ruelle jusqu'au portail de la cour")]


@objet((-5.6, -4.6, -.60), (9.6, .8, -.25), (.6, -4.9, 1.2), (2.35, -2.78, -.42), (3.8, -.9, 1.6), angle=34, expo=.5)
def flaques_rue():
    o = []; T = SIZE["eau_flaque"]
    for cx, cy, a, c, p in FLAQUES:                                            # the water stops where the mud comes out of it
        z = niveau(cx, cy, p); n = 72; t = np.arange(n) * 2 * PI / n; q = np.linspace(.05, 2.3, 120)[:, None]; h = sol(cx + a * np.cos(t)[None] * q, cy + c * np.sin(t)[None] * q); k = np.where((h > z + .002).any(0), (h > z + .002).argmax(0), 119); b = q[k, 0] + .03; b = np.minimum(b, .5 * (np.roll(b, 1) + np.roll(b, -1)) + .10)
        V = [(cx, cy, z)] + [(cx + a * math.cos(u) * e * m, cy + c * math.sin(u) * e * m, z) for m in (.55, 1) for u, e in zip(t, b)]; F_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]; o.append(make("eau", V, F_, "eau_flaque", True, [(x / T, y / T) for x, y, _ in V]))
    return [Piece("flaques_rue", o, son="eau", note="surface de l'eau, sans collision ; reflète la lune et le lampadaire")]


@objet((-26, -18, -9), (32, 29, 9), (-6.5, -2.2, 2.9), (10, -12, -1.5), "lune", angle=74, expo=.6)
def terrain_proche():
    X, Y = lignes(-24, 30, .60, [XA0, XA1, FXW - .02, XR, -4.7, 3.6]), lignes(-17, 27, .60, [MR - .02, YT, YJ, YR, CY1, 18.9]); f = lambda x, y: terrain(x, y); return [Piece("terrain_proche", [talus(nappe("terrain", f, X, Y, "versant", dehors, 9000))], son="terre", note="derrière les murets : le joueur n'y va pas")]


# ------------------------------------------------------------------ dry-stone walls
def murette(M, L, haut_, graine, tris, breches_=(), pas=.062, ep=.42, bosse=.040):
    """Dry wall in the frame M (x along, y up from its foot). haut_(s): height of the top. Stones laid on edge along the top."""
    r = random.Random(graine); n = max(4, int(L / .33)); S = np.linspace(0, L, n + 1); T = [haut_(s) * (1 + 0) + .035 * noise.noise(Vector((s * 2.2, graine, 0))) + .020 * r.uniform(-1, 1) for s in S]; c = [(0, 0), (L, 0)] + [(float(s), float(t)) for s, t in list(zip(S, T))[::-1]]
    o = mur_nu("mur", M, c, ep, tris, "pierre_seche", bosse, graine, pas); s = .05
    while s < L - .06:                                                         # coping
        t = r.uniform(.085, .165); h = float(np.interp(s, S, T))
        if r.random() < .93:
            q = bloc(t, graine * 100 + int(s * 50), .60, 110); o += poser([q], M=M @ Tr(s, h + t * .20, -r.uniform(.05, .30)) @ Rx(-PI / 2) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.25, .25)))
            if r.random() < .8:
                q = bloc(t * r.uniform(.8, 1.05), graine * 100 + 50000 + int(s * 50), .60, 80); o += poser([q], M=M @ Tr(s + r.uniform(-.06, .06), h + t * .15, -r.uniform(.28, .40)) @ Rx(-PI / 2) @ Rz(r.uniform(0, 6.28)))
        s += t * r.uniform(1.25, 1.75)
    return o


ZM = -.95
M_RUE_ = lambda x1: Matrix(((-1, 0, 0, x1), (0, 0, 1, MR), (0, 1, 0, ZM), (0, 0, 0, 1)))       # looks at the house: s = x1 - x


@objet((XA0 - .1, MR - .70, ZM - .1), (2.3, MR + .30, 1.05), (-2.6, -2.2, 1.45), (-3.6, MR, .05), (-1.0, -2.0, 2.5), angle=56, expo=.4, fond=("terrain_proche",))
def muret_rue_ouest():
    """Low wall between the lane and the drop; a stretch has slid down the hill, and somebody has gone through since."""
    x1 = 2.08; g = lambda x: -.40 + .012 * x - .03 - ZM; tr = lambda x: 1 - .74 * math.exp(-((x + 5.9) / .62) ** 4); return [Piece("muret_rue_ouest", murette(M_RUE_(x1), x1 - XA0, lambda s: g(x1 - s) + .90 * tr(x1 - s), 71, 7800), son="pierre", note="muret de pierre sèche ; éboulé à x = -5,9 : on peut l'enjamber")]


@objet((1.7, MR - .70, ZM - .1), (XA1 + .1, MR + .30, 1.25), (10.2, -2.4, 1.45), (8.6, MR, .10), (11.6, -2.0, 2.5), angle=56, expo=.4, fond=("terrain_proche",))
def muret_rue_est():
    x1 = XA1; g = lambda x: -.40 + .012 * x - .03 - ZM; return [Piece("muret_rue_est", murette(M_RUE_(x1), x1 - 1.90, lambda s: g(x1 - s) + .90 + .10 * math.exp(-((x1 - s - OL[0]) / .9) ** 2), 72, 8600), son="pierre", note="muret de pierre sèche, soulevé par les racines de l'olivier")]


@objet((7.0, YT - .5, ZM - .1), (XR + .65, YR + .6, 2.35), (8.3, 1.0, 1.5), (11.4, 6.2, .7), (8.6, .6, 2.8), angle=64, expo=.4, fond=("terrain_proche",))
def mur_ruelle():
    """Retaining wall along the lane to the gate, and the one that closes it."""
    A = Matrix(((0, 0, -1, XR), (-1, 0, 0, YR + .05), (0, 1, 0, ZM), (0, 0, 0, 1))); B_ = Matrix(((1, 0, 0, 7.25), (0, 0, -1, YR), (0, 1, 0, ZM), (0, 0, 0, 1))); LA = YR + .05 - YT
    o = murette(A, LA, lambda s: 1.22 + .045 * max(0, YR - s - 2) - ZM, 73, 6500, pas=.066) + murette(B_, XR + .02 - 7.25, lambda s: 1.80 - ZM, 74, 3000, pas=.066); return [Piece("mur_ruelle", o, son="pierre", note="mur de soutènement de la ruelle")]


@objet((XR - .15, YT - .30, ZM - .1), (XA1 + .15, YT + .70, 1.95), (12.6, -4.2, 1.5), (15.2, YT, .45), (11.8, -4.0, 2.6), angle=56, expo=.4, fond=("terrain_proche",))
def mur_talus():
    M = Matrix(((1, 0, 0, XR - .02), (0, 0, -1, YT), (0, 1, 0, ZM), (0, 0, 0, 1))); return [Piece("mur_talus", murette(M, XA1 - XR + .04, lambda s: 1.22 + .05 * s - .35 * rampe((s - 5.2) / 1.6) - ZM, 75, 5500), son="pierre", note="mur de soutènement, après la ruelle")]


@objet((XA0 - .22, YJ - .30, ZM - .1), (FXW + .10, YJ + .70, 1.45), (-7.0, -.7, 1.5), (-9.0, YJ, .15), (-6.2, -.9, 2.6), angle=58, expo=.4, fond=("terrain_proche",))
def mur_jardin():
    M = Matrix(((1, 0, 0, XA0), (0, 0, -1, YJ), (0, 1, 0, ZM), (0, 0, 0, 1))); return [Piece("mur_jardin", murette(M, FXW - .01 - XA0, lambda s: .82 + .10 * math.sin(s * .9) - ZM, 76, 6500), son="pierre", note="muret du jardin, contre le salon")]


def coulee(x, y):
    """Thickness of what came down from the bank to the north: a tongue across the lane, thick where it starts, spread and hollowed by the rain where it stops."""
    x, y = np.asarray(x, float), np.asarray(y, float); b = np.broadcast_arrays(x, y); x, y = b; s = np.clip((y - MR) / (YJ - MR), 0, 1); xc = -12.10 + .30 * np.sin(y * .8 + .6) + .20 * bz(b, .5, 91); w = 1.05 + .45 * (1 - s) + .30 * bz(b, .8, 92)
    h = (.36 + .72 * s ** 1.3) * np.exp(-np.abs((x - xc) / w) ** 2.3) * (1 + .38 * bz(b, 1.3, 93) + .16 * bz(b, 3.4, 94)) + .030 * bz(b, 7, 95) * np.exp(-((x - xc) / w) ** 2); return h - .035 * np.abs(np.sin((x - xc) * 4.2 + 2.2 * bz(b, .9, 96))) ** 6 * s


@objet((XA0 - .8, MR - .3, -1.0), (-9.2, YJ + .2, 1.5), (-7.4, -1.8, 1.5), (-12.0, -1.9, .0), (-7.0, -.4, 2.8), angle=52, expo=.4)
def eboulis_rue():
    """The road to the village, cut: the bank has slid across the lane with its blocks and its bushes, and brought down an old telegraph pole."""
    r = random.Random(731); o = []; P = []; h_ = lambda x, y: float(sol(x, y)) + max(0, float(coulee(x, y)) - .03)
    o.append(nappe("coulee", lambda x, y: sol(x, y) + coulee(x, y) - .03, lignes(XA0, -9.3, .11, []), lignes(MR - .02, YJ - .02, .11, []), "rue_terre", lambda x, y: float(coulee(x, y)) > .018, 3400))
    for i in range(230):
        y = r.uniform(MR + .10, YJ - .12); c = -12.10 + .30 * math.sin(y * .8 + .6); u = r.gauss(0, 1); x = c + u * (.62 if r.random() < .75 else 1.05); t = min(.42, max(.045, r.lognormvariate(-2.05 + .16 * abs(u), .66)))
        if not (XA0 + t < x < -9.45) or t * 1.02 > min(y - MR - .02, YJ - .02 - y):
            continue
        P.append((t, x, y))
    P.sort(reverse=True); H = []
    for i, (t, x, y) in enumerate(P):                                          # big ones first, sunk in the earth; the others lie between them
        if any(math.hypot(x - a, y - b) < (T + t) * (1.0 if t > .10 else .85) for T, a, b in H):
            continue
        k = min(1, max(0, ((x + 10.35) * -2.2 + (y + 5.55) * 7.3) / 58.13)); d = math.hypot(x + 10.35 + 2.2 * k, y + 5.55 - 7.3 * k)
        if d < t * .92 + .11 or (abs(k - .52) < .035 + t / 8 and d < t + .52):   # the pole and its cross-arm lie here
            continue
        H.append((t, x, y)); q = bloc(t, 7300 + i, .62, 60 + int(400 * min(1, t / .35))); a, b = h_(x + t * .7, y) - h_(x - t * .7, y), h_(x, y + t * .7) - h_(x, y - t * .7); pente = Vector((0, 0, 1)).rotation_difference(Vector((-a, -b, 1.4 * t)).normalized()).to_matrix().to_4x4(); o += poser([q], M=Tr(x, y, h_(x, y) + t * r.uniform(-.06, .30)) @ pente @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.28, .28)))
    pi = o; o = []; a, b = Vector((-10.35, -5.55, h_(-10.35, -5.55) + .085)), Vector((-12.55, 1.75, h_(-12.55, 1.75) + .16)); o.append(rondin(a, b, .100, .078, 9, "poteau_bois", 26, 14, .22, 0, (False, True))); t = (b - a).normalized(); u = t.cross(Vector((0, 0, 1))).normalized(); v = u.cross(t); w0 = Vector(a)
    for k in range(17):                                                        # snapped at the foot: long splinters, torn along the grain
        g, d = k * 2.399, .092 * math.sqrt((k + .5) / 17); q = w0 + (u * math.cos(g) + v * math.sin(g)) * d; l = r.uniform(.08, .30) * (1.35 - d / .13); n_ = (u * math.cos(g) + v * math.sin(g)); e = t.cross(n_); h = r.uniform(.018, .034); P_ = [q + t * .05 + n_ * h * .6, q + t * .05 - n_ * h * .6 + e * h, q + t * .05 - n_ * h * .6 - e * h, q - t * l + n_ * r.uniform(-.02, .03) + e * r.uniform(-.02, .02)]; c = sum(P_, Vector()) / 4
        F_ = [f if (P_[f[1]] - P_[f[0]]).cross(P_[f[2]] - P_[f[0]]).dot(sum((P_[i] for i in f), Vector()) / 3 - c) > 0 else f[::-1] for f in ((0, 1, 3), (1, 2, 3), (2, 0, 3))]; z_ = SIZE["bois_vieux"]; o.append(make("echarde", [tuple(i) for i in P_], F_, "bois_vieux", False, [((i - q).dot(e) / z_ + k * .13, (i - q).dot(t) / z_ + k * .37) for i in P_])); o[-1]["uv"] = 1
    g = math.radians(28); tr = (u * math.cos(g) + v * math.sin(g)).normalized(); up = tr.cross(t).normalized()
    if up.dot(Vector((1, 0, .55))) < 0:                                        # on the side one sees
        tr, up = -tr, -up
    c = a.lerp(b, .52) + up * .125; M = Matrix((tr, t, up)).transposed().to_4x4(); M.translation = c; q = box((1.15, .085, .075), (0, 0, 0), "bois_gris", bev=.006); po, fe = "porcelaine", "fer_rouille"; H_ = [q]
    for i, x in enumerate((-.50, -.06, .44)):                                  # cross-arm, two insulators left out of three, their wires snapped
        H_.append(tube([(x, .02, 0), (x, .075, 0), (x, .12 if i != 1 else .15, .012 * (i == 1))], .009, fe, 8))
        if i != 1:
            H_ += poser([tour(arrondi([(0, .10), (.020, .10), (.030, .085), (.022, .070), (.034, .055), (.026, .040), (.040, .022), (.040, .006), (.030, 0), (.012, .006), (0, .006)], [0, .006, .006, .004, .006, .004, .008, .006, .004, 0, 0], 2), po, 14)], M=Tr(x, .10, 0) @ Rx(-math.pi / 2))
    o += poser(H_, M=M)
    for i, (x, s_) in enumerate(((-.50, -1), (.44, 1))):
        p0 = M @ Vector((x, .155, 0)); L = [p0 + Vector((math.cos(k * .9 + i), math.sin(k * .9 + i), 0)) * .036 for k in range(4)]; q = L[-1]; cap = math.atan2(-.5 + i * .9, 1.0 if i else -.4)
        for k in range(30):                                                    # springs back in loose curls, then lies on the ground
            cap += .42 * math.sin(k * .55 + i) + (.55 if 12 < k < 20 else 0); q = q + Vector((math.cos(cap), math.sin(cap), 0)) * .075; sol_ = float(sol(q.x, q.y)) + .012; q.z = max(sol_ + .05 * abs(math.sin(k * .8)) * (k < 26), q.z - .055); L.append(q.copy())
        o.append(tube(L, .0042, "caoutchouc", 5))
    return [Piece("eboulis_rue", pi, son="pierre", note="ferme la rue côté village : on ne repart pas par là"), Piece("poteau_tombe", o, son="bois", note="poteau du téléphone arraché par l'éboulement : traverse, deux isolateurs sur trois, fils cassés", contact=("eboulis_rue",))]


@objet((15.1, MR - .1, -.95), (17.2, YT + .20, 1.45), (13.7, -4.9, 1.35), (16.3, -3.15, .40), (13.9, -1.9, 2.3), angle=52, expo=.4)
def barriere_rue():
    """The lane closed the way a field is: poles cut in the hedge, half their bark gone, bound to the posts with wire, thorn branches stuffed underneath; two strands of barbed wire, a rag on it."""
    from rustique import ligature, perche
    r = random.Random(741); o = []; x = 16.3; Y = [MR + .28, -4.45, -2.75, YT - .28]
    for i, y in enumerate(Y):
        z = float(sol(x, y)); a, b = Vector((x + r.uniform(-.04, .04), y, z - .35)), Vector((x + r.uniform(-.10, .10), y + r.uniform(-.06, .06), z + r.uniform(1.24, 1.40))); o += perche(a, b, .060, .047, 820 + i, coude=1.1, noeuds=4, moignons=1, pas=.09, seg=12)
        for h in (.36, .82):
            t = (z + h - a.z) / (b.z - a.z); c = a.lerp(b, t); o.append(ligature(c - Vector((.030, 0, 0)), b - a, (.088, .066), 3, .0021, "fer_rouille", 60 + i, .020, 7))
    for h in (.36, .82):
        for i, (a, b) in enumerate(zip(Y, Y[1:])):
            za, zb = float(sol(x, a)) + h + r.uniform(-.06, .06), float(sol(x, b)) + h + r.uniform(-.06, .06); s_ = 1 if (i + (h > .5)) % 2 else -1; pa, pb = Vector((x - .100, a - .24, za)), Vector((x - .096, b + .24, zb)); pa, pb = (pa, pb) if s_ > 0 else (pb, pa); o += perche(pa, pb, .043, .026, 840 + i * 2 + (h > .5), coude=1.5, noeuds=5, moignons=2, pas=.10, seg=10)
    def epine(p, d, L, e, n):                                                  # dry thorn branch: kinks at every bud, spines, two orders of twigs
        P = [p]; k = max(3, int(L / .10)); v = d.normalized()
        for _ in range(k):
            v = (v + Vector((r.gauss(0, .22), r.gauss(0, .22), r.gauss(0, .20) - .03))).normalized(); q = P[-1] + v * L / k; q.z = max(q.z, float(sol(q.x, q.y)) + e); P.append(q)
        o.append(tube(P, [e * (1 - .72 * i / k) for i in range(k + 1)], "ecorce_ancienne", 5 if e > .004 else 3))
        for i in range(1, k + 1):
            c = P[i]; t = (P[i] - P[i - 1]).normalized(); w = t.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
            if n and r.random() < .75:
                epine(c, t * .55 + w, L * r.uniform(.28, .48), e * .52, n - 1)
            elif r.random() < .8:
                o.append(tube([c, c + (w + t * .3) * r.uniform(.016, .030)], [.0014, .0002], "bois_gris", 3))
    for i in range(9):
        y = MR + .45 + (YT - MR - .9) * (i + r.uniform(.2, .8)) / 9; s_ = r.choice((-1, 1)); xb = x + r.uniform(-.34, -.16); epine(Vector((xb, y, float(sol(xb, y)) + r.uniform(.02, .16))), Vector((r.uniform(-.16, .20), s_, r.uniform(.05, .45))), r.uniform(.8, 1.2), .0085, 1)
    for h in (.60, 1.14):                                                      # barbed wire: two strands twisted, a barb of two turns every 13 cm
        for a, b in zip(Y, Y[1:]):
            za, zb = float(sol(x, a)) + h, float(sol(x, b)) + h; n = 12; o.append(tube([(x - .066 + .010 * math.sin(k * 2.1), a + (b - a) * k / n, za + (zb - za) * k / n - .05 * math.sin(PI * k / n)) for k in range(n + 1)], .0019, "fer_rouille", 4))
            for k in range(1, int((b - a) / .13)):
                s = k * .13 / (b - a); p = Vector((x - .066, a + (b - a) * s, za + (zb - za) * s - .05 * math.sin(PI * s))); d = Vector((r.uniform(-1, 1), .35, r.uniform(-1, 1))).normalized() * .016; o.append(tube([p - d, p + d], .0013, "fer_rouille", 3))
    y = -3.55; z = float(sol(x, y)) + 1.14 - .05; nu, nv = 9, 12; V = [(x - .066 + .014 * math.sin(v * .9 + u * 1.7) * min(1, v / 3), y + (u / nu - .5) * .20 * (1 - .25 * v / nv) + .012 * math.sin(v * .8), z + .004 - v / nv * (.34 + .05 * math.sin(u * 2.3))) for v in range(nv + 1) for u in range(nu + 1)]; T = SIZE["linceul"]; q = make("chiffon", V, [(v * (nu + 1) + u, v * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u + 1, (v + 1) * (nu + 1) + u) for v in range(nv) for u in range(nu)], "linceul", True, [(p[1] / T, p[2] / T) for p in V]); mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0016, 0; apply(q); o.append(lisser(q, 80))
    return [Piece("barriere_rue", o, son="bois", note="ferme la rue de l'autre côté")]


# ------------------------------------------------------------------ olive tree
@objet((1.3, -9.5, -1.6), (9.8, -1.9, 6.7), (1.6, -.6, 1.65), (5.2, -5.2, 1.75), (1.2, -2.4, 4.2), angle=58, expo=.4, haut=False)
def olivier():
    """Olive tree older than the house: a trunk of eight strands twisted round a hollow a child could sit in, a crown as wide as the lane."""
    from arbres import Arbre
    r = random.Random(77); zb = float(sol(*OL)) - .12; B = Vector((*OL, zb)); H = 1.95; brins_ = []; T_ = Arbre(1501); g = T_.g
    for k in range(8):                                                         # strands
        a0 = k * 2 * PI / 8 + r.uniform(-.2, .2); P_ = []; tw = r.uniform(1.0, 1.5); e = r.uniform(.8, 1.25)
        for i in range(13):
            t = i / 12; a = a0 + tw * t; q = (.35 - .12 * t + .10 * max(0, t - .8)) * (1 + .10 * math.sin(t * 7 + k)) + .34 * e * math.exp(-t * 6.5); P_.append((tuple(B + Vector((math.cos(a) * q * 1.08, math.sin(a) * q * .92, H * t + (0 if i else -.05)))), (.165 - .035 * t - .28 * max(0, t - .8)) * (1 + .15 * math.sin(k * 3 + t * 9)) * (.8 if i == 0 else 1)))
        brins_ += [(P_[i][0], P_[i + 1][0], P_[i][1], P_[i + 1][1]) for i in range(12)]
    for a in (.3, 1.35, 2.2, 3.4, 4.4, 5.5):                                   # roots
        e = Vector((math.cos(a), math.sin(a), 0)); L = r.uniform(.75, 1.20); m = Vector((-e.y, e.x, 0)) * r.uniform(-.2, .2); p1, p2 = B + e * L * .55 + m * .4, B + e * L + m; p1.z = float(sol(p1.x, p1.y)) + .02; p2.z = float(sol(p2.x, p2.y)) - .06; brins_ += [(tuple(B + e * .30 + Vector((0, 0, .36))), tuple(p1), .14, .085), (tuple(p1), tuple(p2), .085, .035)]
    x0, y0, zt = OL[0], OL[1], zb + H - .30; coeur = T_.noeud((x0, y0, zt - .1), -1, .17); c1 = T_.noeud((x0 + .01, y0, zt + .12), coeur, .17); n0 = len(T_.P)
    for i, (pts, r0, r1) in enumerate((([(5.95, -5.00, 2.35), (6.55, -4.62, 2.95), (7.35, -4.30, 3.30), (8.05, -4.05, 3.95)], .165, .045), ([(5.35, -4.78, 2.45), (5.10, -4.05, 3.05), (4.62, -3.45, 3.45), (4.30, -3.00, 4.05)], .150, .042), ([(4.88, -5.28, 2.30), (4.15, -5.02, 2.80), (3.30, -5.10, 3.05), (2.55, -4.80, 3.65)], .170, .045), ([(5.20, -5.92, 2.30), (4.72, -6.70, 2.72), (4.20, -7.50, 2.85), (3.70, -8.10, 3.35)], .155, .042), ([(5.85, -5.85, 2.25), (6.50, -6.55, 2.65), (7.05, -7.35, 2.80), (7.75, -7.85, 3.30)], .160, .042), ([(5.52, -5.42, 2.60), (5.30, -5.62, 3.40), (5.62, -5.86, 4.10), (5.42, -5.70, 4.85)], .150, .042))):
        T_.membre([(x0, y0, zt + .12)] + pts, r0, r1, c1, tors=.022)
    def interdit(p, m=0.0):
        x, y, z = p; return y > -2.35 - m or z < (2.45 if y > -6.05 else 1.55) + m or (x < 2.2 and y < -5.2 and z > 5.2) or math.hypot(x - PO[0], y - PO[1]) < .6
    pts = []; lobes = ((7.75, -4.35, 4.05, 1.30), (4.45, -3.45, 4.15, 1.20), (2.95, -4.95, 3.75, 1.25), (3.85, -7.85, 3.30, 1.35), (7.55, -7.65, 3.35, 1.35), (5.40, -5.75, 5.25, 1.50), (6.75, -5.55, 4.45, 1.10), (4.05, -5.95, 4.40, 1.10), (5.75, -7.45, 4.10, 1.20), (8.40, -6.05, 3.15, .95), (6.05, -3.75, 4.75, 1.00), (2.60, -6.40, 2.90, .85))
    while len(pts) < 3400:                                                     # the crown is a heap of rounded heads with sky between them, the outer ones hanging
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q); X, Y, Z, R_ = lobes[g.integers(len(lobes))]
        if l > 1 or g.random() > .30 + .70 * l:
            continue
        p = np.array((X, Y, Z)) + q * (R_, R_, R_ * .80); p[2] -= .10 * max(0, math.hypot(p[0] - 5.4, p[1] - 5.6 + 11.2) - 2.2) ** 2
        if not interdit(p, .05):
            pts.append(p)
    T_.coloniser(pts, pas=.10, di=1.2, dk=.155, monte=.05, inertie=.55, hasard=.24, interdit=interdit, tours=150, depuis=n0); T_.girth(.0042, 2.35); T_.adoucir(1, n0)
    cr = (OL[0] - .06, OL[1] + .44, zb + .78); cav = lambda x, y, z: sunion(ellips(x, y, z, cr, (.115, .24, .34)), ellips(x, y, z, (OL[0], OL[1], zb + .72), (.19, .19, .46)), .05)
    def relief(x, y, z, rr):
        """Cords twisted round the trunk, cracked bark; less and less on the limbs."""
        w = np.clip(1.9 - (z - zb), 0, 1); a = np.arctan2(y - OL[1], x - OL[0]) - (z - zb) * .65; k = np.clip(rr / .13, .06, 1); return k * (-.0185 * w * np.sin(a * 13 + 2 * np.sin(z * 3)) + .022 * bruit(x, y, z * .45, 7) + .0085 * bruit(x, y, z * .35, 24) + .0028 * bruit(x, y, z, 60))
    P_ = np.array(T_.P); noeuds = []
    for k in r.sample([i for i in range(n0, len(T_.P)) if T_.R[i] > .045], 22):
        d = T_.P[k] - T_.P[T_.pa[k]]; d = d / np.linalg.norm(d); u = np.cross(d, g.normal(0, 1, 3)); u = u / np.linalg.norm(u); noeuds.append((T_.P[k] + u * T_.R[k] * .95, min(.085, T_.R[k] * r.uniform(.4, .8))))
    bois = T_.bois("ecorce_ancienne", .014, .0135, 27000, relief, noeuds, brins_, creux=cav, fondu=.16); ram = T_.rameaux("ecorce_ancienne", .014, ((.018, 6), (.010, 4), (0, 3)), .16, 2.0); f = Feuillage("feuilles_olivier"); Bt = T_.bouts(); n = 0
    for b in Bt:                                                               # sprigs along the last hand of each twig, hanging where it is long
        ch = [b]
        while len(ch) < 6 and T_.pa[ch[-1]] >= 0:
            ch.append(T_.pa[ch[-1]])
        if r.random() < .06:
            continue
        for j in range(r.choice((3, 4, 4, 5))):
            q = r.choice(ch[:4]) if j else b; i = ch.index(q); p = Vector(T_.P[q]); d = Vector(T_.P[ch[max(0, i - 1)]] - T_.P[ch[min(len(ch) - 1, i + 1)]]).normalized(); a = r.uniform(0, 6.28); y = (d * (.9 if j == 0 else .5) + Vector((math.cos(a), math.sin(a), r.uniform(-.75, .35))) * (.45 if j == 0 else .8)).normalized(); z = Vector((r.gauss(0, .45), r.gauss(0, .45), 1)); x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; f.feuille(M, r.choice((0, 0, 1, 1, 2, 2, 3)), r.uniform(.24, .42), r.uniform(.05, .45), r.uniform(-.2, .3), n=1 if j else 2); n += 1
    print("olivier :", len(bois.data.polygons), len(ram.data.polygons), len(T_.P), "noeuds,", len(Bt), "bouts,", n, "brins")
    return [Piece("olivier", [bois], son="bois", note="creux dans le tronc, côté rue, à 80 cm du sol : où cacher un objet"), Piece("olivier_rameaux", [ram], son="bois", note="branches fines ; à faire bouger à peine au vent"), Piece("olivier_feuilles", [f.objet()], son="feuillage", note="à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha")]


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
    q = solide(coque, (-2.16, -.86, .18), (2.16, .86, 1.47), .034, m, 4200, "coque"); boxuv(q); o = [q, box((3.7, 1.18, .05), (0, 0, .255), "noir", bev=.01)]
    for a in (-1.28, 1.30):                                                    # wheels: tyres gone flat, rust on the rims
        o.append(tube([(a, -.55, .285), (a, .55, .285)], .030, "noir", 8))
        for s in (-1, 1):
            w = [tour(arrondi([(.165, -.060), (.185, -.076), (.255, -.082), (.286, -.066), (.292, -.030), (.292, .030), (.286, .066), (.255, .082), (.185, .076), (.165, .060)], [0, .006, .02, .012, .004, .004, .012, .02, .006, 0], 3), "caoutchouc", 28), tour(arrondi([(0, .030), (.050, .036), (.075, .020), (.120, .028), (.150, .050), (.168, .066), (.172, .062), (.160, -.05), (0, -.05)], [0, .01, .01, .01, .008, .003, .003, 0, 0], 3), "fer_rouille", 24), tour(arrondi([(0, .058), (.045, .054), (.062, .036)], .01, 1), "chrome", 18)] + [tour(arrondi([(0, .044), (.007, .044), (.0085, .030)], .002, 1), "fer_rouille", 6, (.098 * math.cos(t), .098 * math.sin(t), 0)) for t in np.arange(4) * PI / 2 + .4 + a]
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
    b = tissu(b, [col] + pare + [terre], lambda i: False, 46, masse=.9, pli=2.2, amorti=3.0, tris=6400, ep=.0030, auto=False, raide=28)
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
        q = bloc(t, 7700 + i, .6, 56 + int(820 * t)); q.data.transform(Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.3, .3))); lo = min(v.co.z for v in q.data.vertices); q.data.transform(Tr(x, y, float(sol(x, y)) - lo - t * .35)); poser([q]); o.append(q)
    return [Piece("cailloux_rue", o, son="pierre", note="pierres tombées des murets ; sans collision sous 5 cm")]


def murs_livres(*noms):
    """What the plants lean on, as delivered: something to throw rays at."""
    a = set(bpy.data.objects); B = [arbre(o) for o in charger("facade", noms)]
    for o in [o for o in bpy.data.objects if o not in a]:
        bpy.data.objects.remove(o)
    return B


class Fouillis(Feuillage):
    """Wild plants on crossed cards."""
    def plante(s, x, y, z, h, cellule, a, n=2, pen=0.0, large=1.0):
        for k in range(n):
            s.feuille(Tr(x, y, z) @ Rz(a + k * PI / n) @ Rx(PI / 2 - pen) @ Matrix.Diagonal((large, 1, 1, 1)), cellule, h, .10, .10, n=2 if h > .5 else 1)

    def au_loin(s, x, y, z, h, cellule, a, large=1.0, r=None):
        """Seen only from the house: one bent card turned towards it, never on edge and never in the shadow of a second one. a: angle that faces the house."""
        s.feuille(Tr(x, y, z) @ Rz(a + r.uniform(-.22, .22)) @ Rx(PI / 2) @ Matrix.Diagonal((large, 1, 1, 1)), cellule, h, .10, .10, n=2 if h > 1.2 else 1)

    def objet(s, nom="plantes"):
        """Normals lifted a little: leaves take the light from above, whatever the card does."""
        o = super().objet(nom); o.data.normals_split_custom_set([tuple((Vector(c.vector) + Vector((0, 0, .45))).normalized()) for c in o.data.corner_normals]); return o


HERBE, ORTIE, RONCE, FENOUIL = 0, 1, 2, 3


@objet((-25, -18, -9), (31, 28, 9), (-2.6, -3.6, 1.35), (.4, -6.4, .1), (-1.0, -2.0, 2.6), angle=52, expo=.5)
def plantes_rue():
    """What comes up when nobody lives there: grass down the middle of the lane, nettles where it is damp, brambles over the walls, dry fennel taller than a man on the slope."""
    r = random.Random(791); f = Fouillis("plantes_sauvages"); porte = lambda x: -1.5 < x < 1.35 or 1.9 < x < 4.75; a_ = lambda: r.uniform(0, 3.14)
    axe = np.array([tuple(v) for v in spline([(-13, -3.4, 0), (-6, -3.1, 0), (0, -3.5, 0), (5.2, -3.4, 0), (13, -3.1, 0), (19, -3.2, 0)], 12)])
    libre = lambda x, y: all(((x - cx) / (1.35 * a)) ** 2 + ((y - cy) / (1.35 * c)) ** 2 > 1 for cx, cy, a, c, p in FLAQUES) and not (abs(x - VX) < 2.35 and abs(y - VY) < .95)
    for _ in range(330):                                                       # between the ruts, short, trodden
        x = r.uniform(XA0 + 2.6, XA1 - .6); y = float(np.interp(x, axe[:, 0], axe[:, 1])) + r.gauss(0, .17); k = bruit(np.array([x * .6]), np.array([y]), np.array([3.0]), 1.0)[0]
        if libre(x, y) and k > -.12:
            f.plante(x, y, float(sol(x, y)) - .012, r.uniform(.10, .24), HERBE, a_(), 2)
    for _ in range(95):                                                        # foot of the front
        x = r.uniform(FXO + .1, FXE - .1)
        if not porte(x):
            q = r.random(); f.plante(x, FY - r.uniform(.05, .20), float(sol(x, FY - .1)) - .02, r.uniform(.20, .48) if q < .7 else r.uniform(.35, .72), HERBE if q < .7 else ORTIE, a_(), 2, .10)
    for _ in range(44):                                                        # set-back before the living room, garden wall
        x = r.uniform(FXW - 5.5, FXO - .5); y = FYS - r.uniform(.08, .30) if x > FXW else YJ - r.uniform(.10, .34); q = r.random(); f.plante(x, y, float(sol(x, y)) - .02, r.uniform(.28, .55) if q < .45 else r.uniform(.45, 1.0), HERBE if q < .45 else ORTIE, a_(), 2, .08)
    for _ in range(150):                                                       # low walls of the lane
        x = r.uniform(XA0 + 2.7, XA1 - .4); y = MR + r.uniform(.14, .42)
        if math.hypot(x - OL[0], y - OL[1]) > .95 and math.hypot(x - PO[0], y - PO[1]) > .3 and libre(x, y):
            q = r.random(); f.plante(x, y, float(sol(x, y)) - .02, r.uniform(.22, .55) if q < .62 else r.uniform(.42, .88), HERBE if q < .62 else ORTIE, a_(), 2, -.06)
    for _ in range(70):                                                        # yard lane
        y = r.uniform(.2, YR - .4); x = XR - r.uniform(.12, .34) if r.random() < .7 else FXE + r.uniform(.08, .20)
        if x > 9 or y < 8.2:
            q = r.random(); f.plante(x, y, float(sol(x, y)) - .02, r.uniform(.20, .50) if q < .6 else r.uniform(.40, .85), HERBE if q < .6 else ORTIE, a_(), 2)
    for _ in range(46):                                                        # round the car, through its wheels
        t = r.uniform(0, 6.28); x, y = VX + math.cos(t) * 2.42 * (1 + abs(r.gauss(0, .07))), VY + math.sin(t) * 1.02 * (1 + abs(r.gauss(0, .10)))
        if y > MR + .15:
            f.plante(x, y, float(sol(x, y)) - .02, r.uniform(.25, .70), r.choice((HERBE, HERBE, ORTIE)), a_(), 2)
    B_ = murs_livres("muret_rue_ouest", "muret_rue_est", "mur_talus", "mur_jardin", "mur_ruelle")
    def dessus(x, y):
        z = [q[0].z for b in B_ for q in [b.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)), 6)] if q[0]]; return max(z) if z else None
    def roncier(x, y, k, dy):                                                  # rooted behind the wall, its canes fall over it
        for _ in range(k):
            u, v = x + r.gauss(0, .55), y + r.gauss(0, .10); z = dessus(u, v); f.plante(u, v, (z if z is not None else float(terrain(u, v))) - r.uniform(.16, .30), r.uniform(.65, 1.15), RONCE, r.uniform(-.5, .5), 2, dy * r.uniform(-.1, .75), r.choice((-1, 1)))
    for x, k in ((-11.6, 7), (-6.6, 6), (-5.2, 5), (1.1, 6), (7.9, 6), (12.6, 8), (14.4, 6)):
        roncier(x, MR - .28, k, -1)
    for x, k in ((-10.4, 8), (-7.2, 7)):
        roncier(x, YJ + .30, k, 1)
    for x, k in ((13.4, 8), (16.6, 7)):
        roncier(x, YT + .32, k, 1)
    n = 0
    while n < 250:                                                             # slope, bank, garden: tall dry stalks against the mist
        k = r.random(); x, y = (r.uniform(-14, 20), MR - .60 - abs(r.gauss(0, 2.6))) if k < .56 else (r.uniform(XR + .5, 21), r.uniform(YT + .6, 14)) if k < .78 else (r.uniform(-13, FXW - .3), r.uniform(YJ + .6, 9))
        if dehors(x, y):
            n += 1; q = r.random(); c = FENOUIL if q < .50 else RONCE if q < .74 else HERBE; f.plante(x, y, float(terrain(x, y)) - .04, {FENOUIL: r.uniform(1.25, 2.35), RONCE: r.uniform(.8, 1.35), HERBE: r.uniform(.35, .75)}[c], c, a_(), 2)
    return [Piece("plantes_rue", [f.objet("plantes")], son="", note="orties, ronces, herbe, fenouil sec ; cartes à deux faces, découpe par l'alpha, sans collision ; vent")]


@objet((5.0, FY - .5, -.60), (XR + .8, YR + .2, 3.45), (9.2, -4.4, 1.6), (7.4, 0, 1.3), (6.6, -4.6, 2.6), angle=62, expo=.5)
def lierre_rue():
    """Ivy that has taken the corner of the house and hangs over the wall of the yard lane."""
    r = random.Random(797); f = Feuillage("lierre"); ti = []; Bf = murs_livres("facade_mur_rue", "facade_mur_est"); Br = murs_livres("mur_ruelle")
    def coin(s, h):                                                            # unrolled round the corner: s < 0 on the street, s > 0 on the side
        n = Vector((0, -1, 0)) if s < 0 else Vector((1, 0, 0)); p = Vector((FXE + s, FY, h)) if s < 0 else Vector((FXE, FY + s, h)); u = Vector((1, 0, 0)) if s < 0 else Vector((0, 1, 0)); q = [t[0] for b in Bf for t in [b.ray_cast(p + n * .5, -n, .9)] if t[0]]
        if not q:
            return None
        q = max(q, key=lambda v: (v - p) @ n); return None if (q - p) @ n < -.05 else (q, n, u)
    def talus(s, h):                                                           # wall of the lane, seen from the house
        p = Vector((XR, s, h)); q = Br[0].ray_cast(p - Vector((.8, 0, 0)), Vector((1, 0, 0)), 1.5)[0]; return None if q is None or abs(q.x - XR) > .25 else (q, Vector((-1, 0, 0)), Vector((0, -1, 0)))
    def grimpe(plan, s0, h0, a0, L, r0, monte, borne, dense=1.0, niv=0):
        s, h, a = s0, h0, a0; P = []; n = int(L / .10)
        for i in range(n):
            q = plan(s, h)
            if q is None or not borne(s, h):
                break
            p, nn, u = q; P.append(p + nn * .008); t = i / n
            for _ in range(2 if r.random() < .5 * dense else 1):
                if r.random() < dense * (.55 + .45 * min(1, i / 4)):
                    b = a + r.gauss(0, .75); y = u * math.sin(b) + Vector((0, 0, 1)) * math.cos(b); y = (y + nn * r.uniform(.02, .42)).normalized(); x = y.cross(nn).normalized(); z = x.cross(y).normalized(); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p + nn * r.uniform(.012, .060) - y * .04; f.feuille(M, r.choice((0, 0, 1, 2, 2, 3)) if t < .75 else r.choice((1, 3, 3)), r.uniform(.24, .42) * (1 - .30 * t), r.uniform(-.22, .05), r.uniform(-.06, .16), n=1 if r.random() < .5 else 2)
            if niv < 2 and i > 2 and r.random() < .16:
                grimpe(plan, s, h, a + r.choice((-1, 1)) * r.uniform(.5, 1.2), L * r.uniform(.28, .55), r0 * .6, monte, borne, dense, niv + 1)
            a += (monte - a) * .10 + r.gauss(0, .22); s += math.sin(a) * .10; h += math.cos(a) * .10
        if len(P) > 2 and niv < 2:
            P = P[::2] + ([P[-1]] if len(P) % 2 == 0 else []); ti.append(tube(P, [r0 * (1 - .75 * i / (len(P) - 1)) for i in range(len(P))], "ecorce_ancienne", 5 if niv == 0 else 4, wob=.25))
    toit = lambda s, h: h < 3.0 - .05 * abs(s) and s > -1.9 - .25 * math.sin(h * 3) and s < 2.6
    for s0, a0, L in ((-.10, -.20, 3.3), (-.32, -.42, 3.1), (.12, .12, 3.4), (.30, .45, 3.0), (-.04, .02, 3.6), (-.55, -.75, 2.3), (.60, .75, 2.4), (-.18, -.10, 3.2), (.05, .22, 3.4)):
        grimpe(coin, s0, float(sol(FXE + min(s0, 0) + .05, FY + max(s0, 0) - .05)) + .03, a0, L, .014, a0 * .35, toit, .92)
    bas = lambda s, h: h > float(sol(XR - .2, s)) + .06 and .3 < s < YR - .4
    for y0, k in ((1.6, 5), (2.6, 7), (3.3, 5), (6.9, 6), (7.8, 7), (8.5, 4), (11.3, 5), (12.1, 5)):                  # hanging from the top
        for _ in range(k):
            y = y0 + r.gauss(0, .38); q = Br[0].ray_cast(Vector((XR + .12, y, 4)), Vector((0, 0, -1)), 6)[0]
            if q:
                h = q.z - .12; grimpe(talus, y, h, PI + r.gauss(0, .35), r.uniform(.45, 1.5), .007, PI, bas, .95, 1)
                M = Tr(q.x + r.uniform(-.10, .10), q.y, q.z + .01) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.2, .4)); f.feuille(M, r.choice((0, 2)), r.uniform(.30, .45), .10, .10, n=2)
    return [Piece("lierre_rue", ti, son="bois", note="tiges du lierre, sans collision"), Piece("lierre_rue_feuilles", [f.objet("lierre")], son="feuillage", note="deux faces, découpe par l'alpha ; à peine bouger au vent")]


@objet((-25, -18, -9), (31, 28, 9), (-2.6, -3.6, 1.35), (.4, -6.4, .1), (-1.0, -2.0, 2.6), angle=52, expo=.5)
def herbes_rue():
    """Grass along the walls, on the bank, down the slope: tussocks, thick here, bare there."""
    r = random.Random(781); g = Fouillis("plantes_sauvages")
    def touffe(x, y, a, f, k=1.0):
        for q in range(3):
            u, v = x + r.gauss(0, .13) * abs(math.cos(a)) + r.gauss(0, .02), y + r.gauss(0, .13) * abs(math.sin(a)) + r.gauss(0, .02); g.plante(u, v, float(f(u, v)) - .016, r.uniform(.11, .36) * k * (1 if q else 1.25), HERBE, r.uniform(0, 3.14), 2, .10, r.uniform(.95, 1.5))
    porte = lambda x: -1.15 < x < 1.15 or 2.0 < x < 4.6
    for _ in range(70):                                                        # foot of the front
        x = r.uniform(FXO + .1, FXE - .1)
        if not porte(x):
            touffe(x, FY - r.uniform(.05, .16), 0, sol, .8)
    for _ in range(90):
        x = r.uniform(XA0 + 2.6, XA1 - .3); touffe(x, MR + r.uniform(.14, .34), 0, sol)
    for _ in range(46):
        touffe(XR - r.uniform(.12, .30), r.uniform(.1, YR - .3), PI / 2, sol)
    for _ in range(26):
        touffe(r.uniform(FXW - 4.5, FXO - .9), FYS - r.uniform(.06, .16), 0, sol) if r.random() < .5 else touffe(FXE + r.uniform(.07, .16), r.uniform(.3, 8.2), PI / 2, sol, .8)
    n = 0
    while n < 230:                                                             # beyond the walls
        k = r.random(); x, y = (r.uniform(-14, 20), MR - .55 - abs(r.gauss(0, 3.0))) if k < .55 else (r.uniform(XR + .1, 21), r.uniform(YT + .2, 14)) if k < .75 else (r.uniform(-13, FXW - .2), r.uniform(YJ + .2, 9)) if k < .92 else (r.uniform(7.3, 14), YR + abs(r.gauss(0, 2.5)) + .2); n += 1
        if dehors(x, y):
            touffe(x, y, r.uniform(0, 3.14), terrain, 1.35)
    return [Piece("herbes_rue", [g.objet("herbes")], son="", note="touffes d'herbe, cartes à deux faces, sans collision ; vent")]


# ------------------------------------------------------------------ what the years have put on the front
@objet((FXW - .2, FY - .2, -.60), (FXE + .2, 9.6, 3.10), (3.4, -5.6, 1.6), (2.6, 0, 1.3), (.8, -4.6, 2.8), angle=74, expo=.5)
def coulures_facade():
    """Veil of runs, damp, salt and cracks, two millimetres off the walls, cut where there is a door, a window or a hole."""
    T = SIZE["coulures_facade"]; V, F_, U = [], [], []; n0 = 0
    for noms, p0, u, L, dec in ((("facade_mur_rue",), (FXO, FY), (1, 0), FXE - FXO, 0.0), (("facade_mur_couloir",), (FXO, FYS), (0, -1), FYS - FY, 3.1), (("facade_mur_salon",), (FXW, FYS), (1, 0), FXO - FXW, 4.6), (("facade_mur_ouest",), (FXW, 9.5), (0, -1), 9.5 - FYS, 1.7), (("facade_mur_est",), (FXE, FY), (0, 1), 9.2 - FY, 6.3)):
        B = murs_livres(*noms)[0]; u = Vector((*u, 0)); n = Vector((u.y, -u.x, 0)); nx, nz, h0, h1 = max(4, int(L / .22)), 16, -.44, 2.985; G, M, UV = {}, {}, {}; fin = 8
        def mur(i, j):                                                         # i, j in eighths of a cell: the point of the veil there, or None over an opening
            if (i, j) not in M:
                s_, z = min(max(L * i / nx / fin, .004), L - .004), h0 + (h1 - h0) * j / nz / fin; p = Vector((*p0, 0)) + u * s_ + Vector((0, 0, z)); q, no, _, _ = B.ray_cast(p + n * .30, -n, .6)
                M[i, j] = q + n * .0024 if q is not None and abs((q - p) @ n) < .0135 and no @ n > .60 else None; UV[i, j] = ((dec + s_) / T, (z + .45) / T)
            return M[i, j]
        def coin(i, j):
            if (i, j) not in G:
                q = mur(i, j); G[i, j] = None
                if q is not None:
                    G[i, j] = len(V); V.append(tuple(q)); U.append(UV[i, j])
            return G[i, j]
        def limite(a, b):                                                      # where the wall ends between a, on it, and b, off it
            c = (a, b)
            if c not in G:
                p, q = Vector(a), Vector(b); g = None
                for _ in range(7):
                    m = (p + q) / 2; w = mur(m.x, m.y); p, q, g = (m, q, w) if w is not None else (p, m, g)
                if g is None:
                    G[c] = coin(*a)
                else:
                    G[c] = len(V); V.append(tuple(g)); U.append(UV[p.x, p.y])
            return G[c]
        def rogne(i, j):                                                       # a cell half over a hole: cut along the broken edge
            for T_ in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                f = []
                for a, b in zip(T_, T_[1:] + T_[:1]):
                    A, B_ = coin(*a), coin(*b)
                    if A is not None:
                        f.append(A)
                    if (A is None) != (B_ is None):
                        f.append(limite(a, b) if A is not None else limite(b, a))
                f = [q for q, w in zip(f, f[1:] + f[:1]) if q != w]
                if len(f) > 2 and len(set(f)) == len(f):
                    F_.append(tuple(f))
        def carreau(i, j, k):                                                  # finer where something interrupts the wall
            c = [coin(a, b) for a, b in ((i, j), (i + k, j), (i + k, j + k), (i, j + k))]; plat = all(q is not None for q in c)
            if plat and k > 1:                                                     # the wall must not swell through the veil
                A, B_, C_, D_ = (Vector(V[q]) for q in c)
                for a in range(0, k + 1, max(1, k // 4)):
                    for b in range(0, k + 1, max(1, k // 4)):
                        m = mur(i + a, j + b); f, g = a / k, b / k
                        if m is None or abs((m - (A * (1 - f) + B_ * f) * (1 - g) - (D_ * (1 - f) + C_ * f) * g) @ n) > .0021:
                            plat = False
            if plat:
                F_.append(tuple(c))
            elif k > 1:
                [carreau(i + a, j + b, k // 2) for a in (0, k // 2) for b in (0, k // 2)]
            else:
                rogne(i, j)
        [carreau(i * fin, j * fin, fin) for i in range(nx) for j in range(nz)]
    o = maille("voile", V, F_, ["coulures_facade"], [0] * len(F_), [[U[i] for i in f] for f in F_]); lisser(o, 60)
    return [Piece("coulures_facade", [o], son="", note="voile translucide (ou Decal) à 2 mm des murs ; sans collision ni ombre")]


@objet((-2.4, -3.9, -.90), (6.4, FY + .16, 3.0), (4.9, -5.2, 1.55), (1.6, -.8, 1.55), (5.6, -3.6, 2.6), angle=72, expo=.5, fond=("banc_pierre", "facade_mur_rue"))
def treille():
    """Vine as old as the couple, on a frame of poles over the bench and the door: in November it is all rope and claws, with a few red leaves and one bunch gone to raisins."""
    from arbres import Arbre; from rustique import perche
    r = random.Random(1937); o = []; yf, zw, zf = -2.18, 2.52, 2.30; X = (-1.62, 1.60, 5.05); zr = lambda y: zw + (zf - zw) * (y - FY) / (yf - FY)
    for k, x in enumerate(X):                                                  # forked posts, front beam, wall plate
        z0 = float(sol(x, yf)); p0 = Vector((x + r.uniform(-.09, .09), yf + r.uniform(-.06, .06), z0 - .40)); o += perche(p0, (x, yf, zf - .035), .068, .050, 60 + k, noeuds=7, moignons=4, bouts=(False, True)); s_ = -1 if k == 1 else 1
        for q in (-1, 1):                                                      # the fork that carries the beam, bound with wire
            a = Vector((x, yf, zf - .22)); o += perche(a, a + Vector((.02 * s_, .105 * q, .31)), .036, .026, 70 + k * 2 + q, noeuds=1, moignons=0, coude=.5, pas=.03, seg=12, bouts=(False, True))
        o.append(tube([(x + .060 * math.cos(g_ * 1.0) * (1 + .06 * math.sin(g_ * 3)), yf + .078 * math.sin(g_), zf - .085 + .0075 * g_ / 6.28 + .05 * math.cos(g_)) for g_ in np.linspace(0, 6.28 * 5, 90)], .0014, "fer_rouille", 4))
    o += perche((X[0] - .30, yf, zf), (1.95, yf - .02, zf + .01), .050, .041, 81, noeuds=9, moignons=5, coude=1.1); o += perche((X[2] + .42, yf + .02, zf), (1.30, yf + .095, zf + .005), .052, .040, 82, noeuds=9, moignons=5, coude=1.1)
    for k, x in enumerate(np.linspace(X[0] - .05, X[2] + .1, 8)):              # rafters: one end in the wall
        x = float(x) + r.uniform(-.09, .09); o += perche((x, FY + .05, zw + .085), (x + r.uniform(-.16, .16), yf - r.uniform(.18, .60), zf + .080), .036, .024, 90 + k, noeuds=5, moignons=3, coude=1.5, seg=12, pas=.055, bouts=(False, True))
    for y in (-.75, -1.25, -1.72):                                             # iron wire
        z = zr(y) + .125; o.append(tube([(x, y + .012 * math.sin(x * 3), z + .010 * math.sin(x * 5) - .012 * math.cos(x * 4.4)) for x in np.linspace(X[0] - .15, X[2] + .2, 34)], .0017, "fer_rouille", 4))
    A = Arbre(1937); g = A.g; x0, y0 = 1.66, FY - .20; z0 = float(sol(x0, y0))
    t = A.membre([(x0, y0, z0 - .15), (x0 + .05, y0 - .03, z0 + .35), (x0 - .06, y0 + .02, z0 + .95), (x0 + .05, y0 - .05, z0 + 1.6), (x0 - .02, y0 - .08, z0 + 2.25), (x0 + .02, y0 - .22, zw + .13)], .058, .040, pas=.07, tors=.020); n = len(A.P); h = lambda y: zr(y) + .15
    m1 = A.membre([tuple(A.P[t[-1]]), (1.05, -.70, h(-.7)), (.10, -.82, h(-.8) + .03), (-.80, -.70, h(-.7)), (-1.55, -.95, h(-.9))], .034, .014, t[-1], pas=.09, tors=.028); m2 = A.membre([tuple(A.P[t[-1]]), (2.30, -.78, h(-.8)), (3.25, -.70, h(-.7) + .03), (4.20, -.95, h(-.9)), (5.05, -.80, h(-.8))], .036, .014, t[-1], pas=.09, tors=.028)
    m3 = A.membre([tuple(A.P[t[-2]]), (1.75, -1.00, h(-1.0)), (1.50, -1.55, h(-1.5) + .02), (.70, -1.80, h(-1.8)), (-.30, -1.70, h(-1.7)), (-1.10, -1.95, h(-1.9))], .030, .011, t[-2], pas=.09, tors=.028); m4 = A.membre([tuple(A.P[m2[len(m2) // 4]]), (2.60, -1.30, h(-1.3)), (3.30, -1.75, h(-1.7) + .02), (4.30, -1.65, h(-1.6)), (5.20, -1.95, h(-1.9))], .026, .011, m2[len(m2) // 4], pas=.09, tors=.028)
    pts = [(g.uniform(-1.9, 5.5), y := g.uniform(-2.65, -.40), zr(y) + .14 + abs(g.normal(0, .10))) for _ in range(620)]; A.coloniser(pts, pas=.075, di=.75, dk=.16, monte=.0, inertie=.8, hasard=.22, tours=70, depuis=n); bas = [(k, r.uniform(.35, 1.05)) for k in r.sample([i for i in range(n, len(A.P)) if A.P[i][1] < -.55 and not (-.75 < A.P[i][0] < .95)], 34)]
    for k, L in bas:                                                           # canes hanging out of the frame
        q = k; p = np.array(A.P[k]); d = np.array((r.gauss(0, .5), r.gauss(-.1, .5), .1))
        for _ in range(int(L / .075)):
            d = d * .80 + np.array((r.gauss(0, .16), r.gauss(0, .16), -.30)); p = p + d / np.linalg.norm(d) * .075
            if p[2] < 1.98 or p[1] > FY - .05:
                break
            q = A.noeud(p, q)
    A.girth(.0030, 2.4); A.adoucir(1, n); re = lambda x, y, z, rr: np.clip(rr / .045, .1, 1) * (.0060 * bruit(x, y, z * .22, 30) + .0030 * bruit(x, y, z * .3, 75)); P_ = np.array(A.P); no_ = [(P_[i] + np.array((0, r.choice((-1, 1)) * A.R[i] * .8, 0)), A.R[i] * .9) for i in r.sample(range(4, n), 5)]; o2 = [A.bois("ecorce_ancienne", .0105, .0075, 7000, re, no_, fondu=.12, nom="vigne"), A.rameaux("ecorce_ancienne", .0105, ((.008, 5), (0, 3)), .45, 1.0)]
    f = Feuillage("feuilles_vigne"); E = [i for i in range(n, len(P_)) if A.R[i] < .008]
    for i in r.sample(E, min(len(E), 210)):                                    # the last leaves, on their stalks, tips down
        a = r.uniform(0, 6.28); y = Vector((math.cos(a) * .55, math.sin(a) * .55, -r.uniform(.35, 1.1))).normalized(); x = y.cross(Vector((r.gauss(0, .4), r.gauss(0, .4), 1))).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(P_[i]); f.feuille(M, r.choice((0, 0, 1, 2, 2)), r.uniform(.11, .19), r.uniform(-.1, .45), r.uniform(-.35, .5), n=2)
    for i in r.sample([i for i in E if P_[i][2] > 2.2], 5):                    # raisins
        for q in (0, PI / 2):
            M = Tr(P_[i]) @ Rz(q + .4) @ Rx(-PI / 2); f.feuille(M, 3, r.uniform(.17, .22), 0, 0, n=1)
    B_ = murs_livres("banc_pierre", "perron")
    for _ in range(150):                                                       # and those that have come down
        x, y = r.uniform(-1.9, 5.6), FY - .08 - abs(r.gauss(0, 1.15)); zs = max([float(sol(x, y))] + [q[0].z for b_ in B_ for q in [b_.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)), 4)] if q[0]]); f.feuille(Tr(x, y, zs + .008) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.12, .12)), r.choice((0, 1, 2, 2)), r.uniform(.11, .18), r.uniform(-.05, .05), r.uniform(.05, .30), n=1 if r.random() < .5 else 2)
    print("vigne :", len(A.P), "noeuds"); return [Piece("treille", o, son="bois", note="perches et fil de fer au-dessus du banc et de la porte ; hauteur libre 2,1 m"), Piece("vigne", o2, son="bois", note="cep et sarments, presque nus"), Piece("vigne_feuilles", [f.objet()], son="feuillage", note="dernières feuilles, grappes sèches, feuilles tombées ; deux faces, découpe par l'alpha ; vent")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
