"""The washroom, across the yard from the kitchen, prop by prop, for Unreal. One .glb per part, one picture per prop.

usage: objets_eau.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_eau.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see salle_eau/pieces.json.
Its door is already in the courtyard (cour/porte_salle_eau, hooked from the outside); the moon comes in through the glass louvres of the east wall.
"""
from rustique import *
import textures_cuisine, textures_cour, textures_chambre, textures_sous_sol, textures_eau
from textures_eau import PAPIERS_E
import formes
from objets_cuisine import coude, cotes, tour, tube, rideau
from maconnerie import gravat

formes.FIN = .0032

SIZE.update(TAILLE_M)
lieu("salle_eau")
SX0, SX1, SY0, SY1, SH = 4.76, 7.06, 1.55, 3.60, 2.85
PORTE_S = (5.60, 6.30, 2.03)                                   # opening to the courtyard: x0, x1, height
FEN_S = (1.78, 2.34, 1.78, 2.26)                               # louvres over the bath: y0, y1, z0, z1
EPS = .28                                                      # thickness of the wall towards the courtyard
SIPH = (5.93, 2.74)                                            # floor drain
S_O = Matrix(((0, 0, 1, SX0), (1, 0, 0, SY0), (0, 1, 0, 0), (0, 0, 0, 1)))        # wall shared with the kitchen: s = y - SY0
S_E = Matrix(((0, 0, -1, SX1), (-1, 0, 0, SY1), (0, 1, 0, 0), (0, 0, 0, 1)))      # wall of the louvres: s = SY1 - y
S_S = Matrix(((-1, 0, 0, SX1), (0, 0, 1, SY0), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the bath: s = SX1 - x
S_N = Matrix(((1, 0, 0, SX0), (0, 0, -1, SY1), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the door: s = x - SX0
S_P = Matrix(((1, 0, 0, SX0), (0, -1, 0, SY1), (0, 0, -1, SH), (0, 0, 0, 1)))     # ceiling: s = x - SX0, t = SY1 - y
ZONES = [(1.50, "ciment_use", 0.0, 1.2), (99, "eau_haut", 1.50, 2.0)]
SURFACES = ("eau_sol", "eau_plafond", "eau_mur_cuisine", "eau_mur_fenetre", "eau_mur_baignoire", "eau_mur_porte", "fenestron")
AUTOUR = {}                                                    # props that need another one in their picture


@decor
def piece(nom, q):
    """The real room round the prop, for the pictures."""
    J = carnet("salle_eau")
    for k in SURFACES + AUTOUR.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("salle_eau", (k,))
    for k in ("porte_salle_eau", "encadrement_salle_eau"):
        charger("cour", (k,))


# ------------------------------------------------------------------ walls, ceiling, floor
def tuiles(M, L, graine, trous=(), partis=(), casses=(), rangs=10, T=.15):
    """Celadon tiles set one by one up to 1.50 m, bottle green on the last row. trous: rectangles to cut out. partis, casses: cells (column, row) fallen or broken."""
    r = random.Random(graine); o = []
    for i in range(math.ceil(L / T - .02)):
        for j in range(rangs):
            X, Y = i * T, j * T; u1 = min(1, (L - X) / T); u0 = 0
            for a, b, c, d in trous:
                if Y + T > b + .004 and Y < d - .004 and X + u1 * T > a and X < c:
                    if X >= a - .003 and X + u1 * T <= c + .003:
                        u1 = 0
                    elif X < a:
                        u1 = (a - X) / T
                    else:
                        u0 = (c - X) / T
            if u1 - u0 < .05:
                continue
            bas = math.exp(-j / 1.6); fr = j == rangs - 1; w = min(1, max(0, .10 + .55 * bas + r.gauss(.12, .16))); cell = 12 + min(3, int(r.random() * 4)) if fr else min(11, int(w * 12)); t = r.choice((0, 2)) if fr else 0; inc = (r.uniform(-.0045, .0045), r.uniform(-.0045, .0045)); z = .0075 + r.uniform(-.0005, .0005); g = lambda p, c, dz=0, k=inc: o.append(carreau(p, c, t, z + dz, k, X, Y, T, "faience_eau", .0009, dessous=.0070))
            if (i, j) in partis:
                o.append(nappe("lit", lambda x, y: .0022 + .0016 * np.vectorize(lambda a, b: noise.noise(Vector((a * 45, b * 45, graine))))(x, y), np.linspace(X, X + T, 8), np.linspace(Y, Y + T, 8), "platre_casse"))
            elif (i, j) in casses:
                P_ = [(.40, 0), (.44, .22), (.60, .34), (.66, .55), (1, .70)]
                if r.random() < .5:
                    P_ = [(1 - y, x) for x, y in P_]; g([(0, 0), (1, 0)] + P_[:1] * 0 + [(1, .40), (.78, .44), (.66, .60), (.45, .66), (.30, 1), (0, 1)], 11)
                else:
                    g([(0, 0)] + P_ + [(1, 1), (0, 1)], 11)
                o.append(nappe("lit", lambda x, y: .0020 + 0 * x, np.linspace(X, X + T, 3), np.linspace(Y, Y + T, 3), "platre_casse"))
            else:
                g([(u0, 0), (u1, 0), (u1, 1), (u0, 1)], cell)
    return poser(o, M=M)


@objet((SX0 - .04, SY0 - .01, -.01), (SX0 + .03, SY1 + .01, SH + .01), (6.75, 2.75, 1.55), (SX0, 2.55, 1.35), (6.2, 3.1, 2.3), angle=70)
def eau_mur_cuisine():
    o = paroi("mur", S_O, SY1 - SY0, SH, ZONES, [breche(.92, 2.24, .20, .16, 301), breche(1.02, 1.10, .16, .11, 302)], (), .01, 41, du=.21, fissures=[fissure((.86, 2.38), (.40, 2.82), 301, .0032), fissure((1.10, 2.16), (1.72, 1.70), 302)])
    return [Piece("eau_mur_cuisine", o + tuiles(S_O, SY1 - SY0, 71, partis=((6, 7), (7, 7), (6, 6)), casses=((5, 7), (7, 6), (12, 1), (2, 8))), son="carrelage", note="mur mitoyen avec la cuisine ; la citerne descend le long")]


@objet((SX1 - .03, SY0 - .01, -.01), (SX1 + .21, SY1 + .01, SH + .01), (4.95, 2.9, 1.55), (SX1, 2.55, 1.35), (5.4, 3.1, 2.3), angle=70)
def eau_mur_fenetre():
    f = (SY1 - FEN_S[1], FEN_S[2], SY1 - FEN_S[0], FEN_S[3])
    o = paroi("mur", S_E, SY1 - SY0, SH, ZONES, [breche(.52, 2.52, .24, .15, 311)], [f], .20, 42, du=.77, fissures=[fissure((f[0] - .01, f[3]), (.74, 2.48), 311, .0034), fissure((f[2], f[1]), (2.02, 1.52), 312, .0028)])
    return [Piece("eau_mur_fenetre", o + tuiles(S_E, SY1 - SY0, 72, partis=((1, 1),), casses=((2, 1), (9, 8), (4, 3))), son="carrelage", note="mur est : le fenestron, au-dessus de la baignoire")]


@objet((SX0 - .01, SY0 - .21, -.01), (SX1 + .01, SY0 + .03, SH + .01), (5.7, 3.5, 1.60), (5.9, SY0, 1.30), (5.2, 3.2, 2.3), angle=74)
def eau_mur_baignoire():
    o = paroi("mur", S_S, SX1 - SX0, SH, ZONES, [breche(1.42, 2.46, .30, .20, 321), breche(.55, 1.92, .13, .11, 322)], (), .20, 43, du=1.17, fissures=[fissure((1.14, 2.40), (.68, 2.02), 321, .0034), fissure((1.70, 2.36), (2.16, 1.62), 322, .0030)])
    return [Piece("eau_mur_baignoire", o + tuiles(S_S, SX1 - SX0, 73, partis=((9, 8), (10, 8), (4, 6)), casses=((9, 7), (5, 6), (12, 4))), son="carrelage")]


@objet((SX0 - .01, SY1 - .03, -.01), (SX1 + .01, SY1 + EPS + .01, SH + .01), (5.75, 1.75, 1.60), (5.95, SY1, 1.35), (5.2, 2.1, 2.3), angle=74)
def eau_mur_porte():
    a, b, h = PORTE_S[0] - SX0, PORTE_S[1] - SX0, PORTE_S[2]
    o = paroi("mur", S_N, SX1 - SX0, SH, ZONES, [breche(1.86, 2.34, .22, .20, 331)], [(a, 0, b, h)], EPS, 44, du=.53, fissures=[fissure((a + .005, h + .004), (.52, 2.62), 331, .0034), fissure((1.72, 2.46), (1.40, 2.80), 332, .0026)])
    pr = ((0, 0), (.0015, .0042), (.006, .006), (.03, .006), (EPS, .006)); per = [(a, 0), (a, h * .5), (a, h), ((a + b) / 2, h), (b, h), (b, h * .5), (b, 0)]; m = len(per); V = [(x + (-e if x == a else e if x == b else 0), y + (e if y == h else 0), -d) for d, e in pr for x, y in per]
    q = make("tableau", V, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(pr) - 1) for k in range(m - 1)], "eau_haut", True); boxuv(q, 2.0)
    if sum(p.normal.dot(Vector(((a + b) / 2, h / 2, 0)) - Vector((p.center.x, p.center.y, 0))) for p in q.data.polygons) < 0:
        q.data.flip_normals()
    return [Piece("eau_mur_porte", o + poser([q], M=S_N) + tuiles(S_N, SX1 - SX0, 74, [(a - .012, 0, b + .012, h)], partis=((4, 0),), casses=((4, 1), (13, 7), (3, 0))), son="carrelage", note="ouverture de la porte de la cour comprise : dos de cour_mur_sud")]


@objet((SX0 - .01, SY0 - .01, SH - .09), (SX1 + .01, SY1 + .01, SH + .18), (5.1, 3.4, 1.0), (6.1, 2.4, SH), (5.6, 2.9, 1.2), angle=72)
def eau_plafond():
    """Plaster that gave way over the bath: the bars of the slab show; round it the paint hangs in curls."""
    o = paroi("plafond", S_P, SX1 - SX0, SY1 - SY0, [(9.0, "eau_plafond", 0.0, 2.0)], [breche(1.48, 1.42, .36, .27, 341), breche(.40, .52, .15, .12, 342)], (), .17, 45, onde=.006, fissures=[fissure((1.14, 1.32), (.52, .62), 341, .0036), fissure((1.80, 1.20), (2.24, .54), 342, .0030), fissure((1.40, 1.70), (1.18, 2.02), 343, .0028)])
    for a, b in (((1.16, 1.36), (1.80, 1.46)), ((1.38, 1.18), (1.46, 1.66)), ((1.62, 1.18), (1.68, 1.66))):
        o += poser([tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.0125 - .003 * math.sin(t * 5)) for t in np.linspace(0, 1, 12)], .0044, "fer_rouille", 7)], M=S_P)
    r = random.Random(346)
    for k in range(46):                                                        # curls of paint: held by one edge, rolled down
        s, t = (r.gauss(1.48, .42), r.gauss(1.42, .36)) if k < 30 else (r.gauss(.45, .22), r.gauss(.55, .22)); d1, d2 = math.hypot((s - 1.48) / .40, (t - 1.42) / .31), math.hypot((s - .40) / .19, (t - .52) / .16)
        if not (.05 < s < 2.22 and .05 < t < 1.98) or min(d1, d2) < 1:
            continue
        L, w, c = r.uniform(.022, .075), r.uniform(.018, .060), r.uniform(1.6, 4.2); n, m = 7, 4; bord = [r.uniform(.78, 1.12) for _ in range(m + 1)]; V = []; U = []
        for i in range(n + 1):
            for j in range(m + 1):
                q = i / n; a = c * q; R_ = L / c; ll = bord[j]; V.append((R_ * math.sin(a * ll), (j / m - .5) * w * (1 - .25 * q + .1 * math.sin(j * 2 + k)), .0006 + R_ * (1 - math.cos(a * ll)))); U.append(((s + V[-1][0]) / 2, (t + V[-1][1]) / 2))
        f = make("copeau", V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], "eau_plafond", True, U); mo = f.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0009, 0; apply(f); o += poser([f], M=S_P @ Tr(s, t, 0) @ Rz(r.uniform(0, 6.28)))
    return [Piece("eau_plafond", o, son="plâtre", note="la ferraille se voit au-dessus de la baignoire")]


def sol_eau(x, y):
    """Height of the floor: it falls towards the drain."""
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.hypot(x - SIPH[0], y - SIPH[1]); return -.016 * np.exp(-(d / .55) ** 1.4) - .003 * np.exp(-((x - 5.95) / .3) ** 2 - ((y - 3.5) / .25) ** 2) * 0 + .0009 * np.vectorize(lambda a, b: noise.noise(Vector((a * 2.3, b * 2.3, 8))))(x, y)


@objet((SX0 - .01, SY0 - .01, -.14), (SX1 + .01, SY1 + .01, .01), (5.3, 3.5, 1.65), (6.0, 2.6, 0), (5.4, 3.2, 2.2), angle=62)
def eau_sol():
    """Broken tiles bedded in cement, falling towards a cast grating in the middle."""
    R_ = .062; o = [nappe("sol", lambda x, y: sol_eau(x, y), lignes(SX0, SX1, .10, (SIPH[0] - .1, SIPH[0] + .1)), lignes(SY0, SY1, .10, (SIPH[1] - .1, SIPH[1] + .1)), "gres_casse")]
    z = float(sol_eau(*SIPH)); trous = [rond(q * math.cos(a), q * math.sin(a), .0052, 10) for q, n in ((.018, 5), (.038, 10)) for a in np.arange(n) * 2 * PI / n + q * 9]; g = plaque([rond(0, 0, .052, 40)] + trous, .0040, .0010, "fonte_grasse"); o += poser([g, tour(arrondi([(.0525, .0), (.0525, .0042), (.0640, .0046), (.0675, .0012), (.0675, -.004)], [0, .001, .001, .001, 0], 2), "laiton", 44), tour([(.052, -.0018), (0, -.0018)], "noir", 20)], (SIPH[0], SIPH[1], z + .0032))
    q = make("dessous", [(SX0, SY0, -.12), (SX0, SY1, -.12), (SX1, SY1, -.12), (SX1, SY0, -.12)], [(0, 1, 2, 3)], "platre_casse"); boxuv(q); o.append(q)
    return [Piece("eau_sol", o, son="carrelage", note="en pente vers la grille : l'eau doit y courir")]


@objet((SX1 - .02, FEN_S[0] - .02, FEN_S[2] - .02), (SX1 + .21, FEN_S[1] + .02, FEN_S[3] + .03), (5.65, 2.55, 1.75), (SX1, 2.06, 2.02), (5.9, 2.9, 2.4), angle=30, expo=.6)
def fenestron():
    """Glass louvres in galvanised clips, worked by a small lever. One blade is gone, another is cracked across."""
    y0, y1, z0, z1 = FEN_S; o = []; m = "zinc_galva"; x = SX1 + .105; ym, h = (y0 + y1) / 2, z1 - z0; P = []; r = random.Random(351)
    for y, s in ((y0 + .0095, 1), (y1 - .0095, -1)):                            # side channels
        o.append(box((.058, .0030, h - .012), (x, y - s * .006, (z0 + z1) / 2), m, bev=.0008)); o += [box((.0030, .014, h - .012), (x + k * .028, y, (z0 + z1) / 2), m, bev=.0008) for k in (-1, 1)]
    for z in (z0 + .0095, z1 - .0095):
        o += [box((.066, y1 - y0 - .012, .0030), (x, ym, z + (.0 if z > 2 else 0)), m, bev=.0008), box((.0030, y1 - y0 - .012, .020), (x + .032, ym, z), m, bev=.0008)]
    o.append(planche((SX1 + .012, ym, z0 - .001), (SX1 + .19, ym, z0 - .001), y1 - y0 + .0, .012, 5, (0, 0, 1), "ciment_use", 4, .02) if 0 else box((.188, y1 - y0 - .004, .010), (SX1 + .102, ym, z0 + .0035), "ciment_use", bev=.002))
    n = 5; pas = (h - .05) / n; inc = .62; b = .108
    for i in range(n):
        z = z0 + .036 + pas * (i + .5) - .004; G = Tr(x, ym, z) @ Ry(inc)
        for s in (-1, 1):                                                      # clip and its pin
            y = s * ((y1 - y0) / 2 - .020); o += poser([box((.0050, .014, b * .80), (.0045, y, 0), m, bev=.0008), box((.0016, .014, b * .80), (-.0036, y, 0), m, bev=.0005), box((.0095, .0016, b * .80), (.0006, y + s * .0070, 0), m, bev=.0004), tour([(0, 0), (.0040, 0), (.0040, .012), (0, .012)], "fer_rouille", 10, (0, y + s * .006, 0), (-s * PI / 2, 0, 0))], M=G)
        w = y1 - y0 - .044
        if i == 1:
            continue                                                           # gone: that is where the cold and the voices come in
        c = [(-w / 2, -b / 2), (w / 2, -b / 2), (w / 2, b / 2), (-w / 2, b / 2)]; L_ = [c]
        if i == 3:
            f = [(-.06, -b / 2), (-.040, -.022), (-.012, -.004), (.004, .024), (.040, b / 2)]; L_ = [[(-w / 2, -b / 2)] + [(a - .0004, q) for a, q in f] + [(-w / 2, b / 2)], [(w / 2, -b / 2), (w / 2, b / 2)] + [(a + .0004, q) for a, q in f[::-1]]]
        g = [plaque([q], .0050, .0008, "verre_martele") for q in L_]
        P.append(Piece("lame_fenestron_%d" % (i + 1), poser(g, M=G @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))), "ouvrant", (x, ym, z), (0, 1, 0), -34, masse=.3, son="verre", note="lame du fenestron ; toutes tournent ensemble" + (" ; fendue" if i == 3 else ""), contact=("fenestron",)))
    q = [box((.0030, .012, h - .09), (x - .034, y1 - .032, (z0 + z1) / 2 + .01), m, bev=.0006)] + [tour(arrondi([(0, 0), (.0045, 0), (.0045, .003), (0, .003)], .001, 1), "fer_rouille", 8, (x - .0355, y1 - .032, z0 + .036 + pas * (i + .5)), (0, -PI / 2, 0)) for i in range(n)]
    q += [tube(spline([(x - .036, y1 - .032, 2.00), (x - .056, y1 - .034, 1.992), (x - .082, y1 - .036, 1.965), (x - .098, y1 - .036, 1.930)], 5), [.0042] * 11 + [.0046, .0054, .0060, .0056, .0046], "bakelite", 8)]; o += q
    return [Piece("fenestron", o, son="métal", note="fenêtre à lames de verre ; il manque la deuxième lame")] + P


if __name__ == "__main__":
    principal()
