"""Inside the school of Ighil: desks, blackboard, teacher's desk, register, slates, stove, cupboard, smocks, and what sits under the cloth. Folder ecole/, frame of objets_ecole.py.

usage: objets_classe.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_sous_sol import basket, coudre                     # first: this module fills the list of props with its own
from objets_ecole import *

lieu("ecole")
AVANT = set(ATELIER)
BUDGET.update(pupitres=60000, tabliers=22000, chaussure_ecole=6000, chaise_maitre=7500, portemanteaux=6000, estrade=5200, gravats_classe=8000, cartables=10500, bou_berrak_1=33000, bou_berrak_2=33000, bou_berrak_3=33000, livres_ecole=14000)
COLS, RANGS = (.82, 3.07, 5.32), (2.75, 4.25, 5.75)            # desks: middle in y, front edge in x; two aisles of 0.86 m, the player walks there
ANG = math.atan2(.055, .36)                                    # slope of the lids
SURF_T = ("tableau_cadre", "tableau_panneaux", "estrade")
PUP = tuple("pupitre_%d" % k for k in range(1, 10)) + ("abattant_2d", "abattant_6g", "abattant_7g", "abattant_8d")


def uv_cell(q, cell, w, h, mat_n=2048, axe=(0, 1), marge=5, tour_=0):
    """Maps the faces of q that look along +Z onto a cell of a sheet; the part is centred on its own origin."""
    X, Y, W_, H_ = cell; lay = q.data.uv_layers.active or q.data.uv_layers.new(name="UVMap")
    for f in q.data.polygons:
        for k in f.loop_indices:
            p = q.data.vertices[q.data.loops[k].vertex_index].co; a, b = min(1, max(0, p[axe[0]] / w + .5)), min(1, max(0, p[axe[1]] / h + .5)); a, b = (a, b) if not tour_ else (1 - a, 1 - b); lay.data[k].uv = ((X + marge + a * (W_ - 2 * marge)) / mat_n, 1 - (Y + marge + (1 - b) * (H_ - 2 * marge)) / mat_n)
    q["uv"] = 1; return q


def feuille_p(cel, w, h, mat="papiers_ecole", f=None, nu=10, nv=6, src=PAPIERS_E, dos=False):
    """Print w x h lying in XY, centred, face up (down if dos), bent by z = f(x, y)."""
    X, Y, W_, H_ = src[cel]; V, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv; x, y = (a - .5) * w, (b - .5) * h; V.append((x, y, f(x, y) if f else 0)); q = 1 - a if dos else a; U.append(((X + 4 + q * (W_ - 8)) / 2048, 1 - (Y + 4 + (1 - b) * (H_ - 8)) / 2048))
    o = make("feuille", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)[::-1 if dos else 1] for j in range(nv) for i in range(nu)], mat, True, U); o["uv"] = 1; return lisser(o, 60)


def bloc_pages(w, h, e, mat="papiers_ecole"):
    """Edges of a block of paper, base at z = 0."""
    q = box((w, h, e), (0, 0, e / 2), mat, bev=.0005, seg=1); X, Y, W_, H_ = PAPIERS_E["blanc"]; lay = q.data.uv_layers.active or q.data.uv_layers.new(name="UVMap")
    for g in q.data.polygons:
        for k in g.loop_indices:
            p = q.data.vertices[q.data.loops[k].vertex_index].co; t = abs(g.normal.z) > .5; lay.data[k].uv = ((X + 10 + (p.x if t else p.x + p.y) * 340 % 200) / 2048, 1 - (Y + 20 + (p.y + h) * 500 * t + (0 if t else p.z / e * 90)) / 2048)
    q["uv"] = 1; return q


# ------------------------------------------------------------------ desks
def profil_y(P, y0, y1, mat, deg=30):
    """Moulding of section P (x, z) from y0 to y1, closed at both ends."""
    n = len(P); ny = max(1, int((y1 - y0) / .30)); V = [(x, y0 + (y1 - y0) * j / ny, z) for j in range(ny + 1) for x, z in P]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(ny) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(ny * n, (ny + 1) * n))]; q = make("profil", V, F, mat); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); boxuv(q); return lisser(q, deg)


def abattant(cell, usure=0):
    """Lid in its own frame: hinge line along Y at the origin, board towards +X (the pupil), top printed with ink and names."""
    w, d, e = .570, .372, .018; m = "bois_pupitre"; q = box((d, w, e), (d / 2, 0, -e / 2), m, bev=.0028, seg=3); t = make("dessus", [(.004, -w / 2 + .004, .00025), (d - .004, -w / 2 + .004, .00025), (d - .004, w / 2 - .004, .00025), (.004, w / 2 - .004, .00025)], [(0, 1, 2, 3)], "dessus_pupitre"); X, Y, W_, H_ = DESSUS[cell]
    P = [(1, 0), (0, 0), (0, 1), (1, 1)]; lay = t.data.uv_layers.active or t.data.uv_layers.new(name="UVMap")
    for k in t.data.polygons[0].loop_indices:                                  # the pupil, at +X and looking towards -X, reads it upright: his right hand is at +Y
        p = t.data.vertices[t.data.loops[k].vertex_index].co; a, b = p.y / w + .5, 1 - p.x / d; lay.data[k].uv = ((X + 6 + a * (W_ - 12)) / 2048, 1 - (Y + 6 + (1 - b) * (H_ - 12)) / 2048)
    t["uv"] = 1; o = [q, t, box((.020, w - .004, .010), (d - .011, 0, .0045), m, bev=.003)]
    for s in (-1, 1):
        o += [tour([(0, -.024), (.0042, -.024), (.0042, .024), (0, .024)], "fer_rouille", 9, (-.001, s * .20, -.002), (PI / 2, 0, 0)), box((.034, .044, .0014), (.018, s * .20, .0005), "fer_rouille", bev=.0004)]
    return o


def pupitre(graine, encre=(1, 1)):
    """Two-seat desk without its lids: front edge at x = 0, pupils sit at x = .80 and look towards -X; middle in y = 0, floor at z = 0."""
    m = "bois_pupitre"; r = random.Random(graine); o = []; L = 1.20; B = lambda c, s, rot=(0, 0, 0), bev=.004: o.append(box(s, c, m, rot, bev, 3, wob=.0008))
    for y in (-L / 2 + .030, 0, L / 2 - .030):
        w = .042; B((.470, y, .026), (.940, w + .006, .052), bev=.010); B((.075, y, .345), (.062, w, .600)); B((.400, y, .335), (.062, w, .580)) if y else None; B((.790, y, .220), (.090, w, .350)); B((.925, y, .400), (.040, w, .720), (0, .07, 0), .007); B((.235, y, .612), (.380, w - .004, .070)); B((.800, y, .415), (.260, w - .004, .046))
        B((.600, y, .120), (.340, w - .008, .040))
    zt = .738                                                                  # flat strip with the pen groove
    g = [(-.012, zt - .020), (.118, zt - .020), (.118, zt), (.098, zt), (.094, zt - .0065), (.082, zt - .0080), (.074, zt - .0060), (.071, zt), (-.006, zt), (-.012, zt - .006)]; o.append(profil_y(g, -L / 2, L / 2, m))
    a = ANG; X = lambda x: zt - (x - .118) * math.tan(a)
    B((.030, 0, .655), (.018, L - .012, .150)); B((.485, 0, X(.485) - .070), (.018, L - .012, .100))                           # locker: front, back, bottom, ends
    B((.258, 0, .580), (.450, L - .080, .010), bev=.001)
    for y in (-L / 2 + .009, 0, L / 2 - .009):
        n = [(.040, .584), (.476, .584), (.476, X(.476) - .024), (.118, zt - .024), (.040, zt - .022)]; q = make("joue", [(x, y + s * .008, z) for s in (-1, 1) for x, z in n], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], m); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); boxuv(q); o.append(q)
    s = profil_y(arrondi([(.665, .438), (.935, .438), (.935, .464), (.80, .455), (.672, .462), (.665, .456)], [0, .002, .004, .05, .006, .004], 3), -L / 2 + .005, L / 2 - .005, m, 40); o.append(s)
    B((.955, 0, .690), (.020, L - .010, .110), (0, .07, 0), .008); B((.944, 0, .560), (.018, L - .010, .050), (0, .07, 0), .006); B((.105, 0, .130), (.055, L - .050, .022), (0, -.25, 0), .006)      # back rest, foot rest
    for i, s_ in enumerate((-1, 1)):                                            # inkwells
        y = s_ * .30 + (.16 if s_ < 0 else -.16) * 0; x = .032; o.append(tour([(.0235, 0), (.0235, .0010), (.0165, .0014), (.0165, -.004)], "laiton", 20, (x, y, zt)))
        if encre[i]:
            o += [tour(arrondi([(.0225, .0018), (.0225, .0044), (.0120, .0040), (.0108, .0010), (.0108, -.018), (0, -.018)], [0, .001, .002, .001, .003, 0], 2), "porcelaine", 22, (x, y, zt)), tour([(0, 0), (.0110, 0)], "noir_use", 14, (x, y, zt - .012))]
        else:
            o.append(tour([(.0165, 0), (.0165, -.020)], "noir", 14, (x, y, zt)))
    return o


def pose_pupitre(k):
    """Where desk k (1..9, from the door side of the front row) stands. Pushed about; the ninth lies on its side under the hole in the ceiling."""
    l, c = divmod(k - 1, 3); r = random.Random(k * 7 + 3); dx, dy, a = {1: (0, 0, .03), 2: (.02, .02, -.05), 3: (-.03, .03, .10), 4: (.04, -.03, -.04), 5: (0, .02, .06), 6: (.05, -.02, -.12), 7: (0, 0, 0), 8: (.03, 0, .05), 9: (.10, -.06, .22)}[k]
    M = Tr(RANGS[l] + dx, COLS[c] + dy, .0) @ Rz_(a); return M if k != 9 else Tr(RANGS[l] + .42, 5.12, .600 - .002) @ Rz_(.24) @ Rx(-PI / 2) @ Tr(-.47, 0, 0)


LIBRES_A = {(2, 1): 1, (6, 0): 3, (7, 0): 5, (8, 1): 0}        # lids that open: (desk, side) -> drawing
POSE_A = lambda k, s: pose_pupitre(k) @ Tr(.121, (s * 2 - 1) * .2925, .7375) @ Ry_(ANG)


@objet((2.55, .03, -.02), (7.55, 6.18, 1.26), (8.2, .55, 1.75), (4.5, 3.4, .35), (6.8, 1.6, 2.6), angle=66)
def pupitres():
    """Nine two-seat desks in beech, as they were left in the middle of a lesson. The seventh, door side, back row, left place, was never written on."""
    P = []; tous = tuple("abattant_%d%s" % (k, "gd"[s]) for k, s in LIBRES_A)
    for k in range(1, 10):
        o = pupitre(k, (k % 4 != 1, k % 5 != 2)); M = pose_pupitre(k); poser(o, M=M)
        for s in (0, 1):
            if (k, s) not in LIBRES_A and (k, s) != (9, 1):
                o += poser(abattant((k * 3 + s * 2) % 5), M=POSE_A(k, s))
        P.append(Piece("pupitre_%d" % k, o, masse=31, son="bois", note={7: "place de gauche : celle qui n'a pas de nom sur le plan de classe ; bois propre, cinq griffures", 9: "renversé sur le côté, sous le trou du plafond ; un abattant arraché"}.get(k, ""), contact=tous + ("abattant_arrache",)))
    for (k, s), c in LIBRES_A.items():
        M = POSE_A(k, s); P.append(Piece("abattant_%d%s" % (k, "gd"[s]), poser(abattant(c), M=M), "ouvrant", tuple(M @ Vector((-.001, 0, -.002))), tuple(M.to_3x3() @ Vector((0, 1, 0))), -78, masse=1.6, son="bois", note="se soulève ; casier vide dessous" + (" ; ne s'ouvre que lorsque le tableau est complet (PROPOSITION)" if k == 7 else ""), contact=("pupitre_%d" % k,)))
    P.append(Piece("abattant_arrache", poser(abattant(2), M=Tr(5.74, 4.32, .0215) @ Rz_(1.9) @ Rx(.0)), "libre", masse=1.6, son="bois", contact=("ecole_sol",))); return P


# ------------------------------------------------------------------ blackboard, platform
BT = dict(fr=(.99, 2.69), ar=(2.71, 4.41)); ZT = (.98, 2.18)


def panneaux(mat):
    o = []
    for k, (a, b) in BT.items():
        X, Y, W_, H_ = TABLEAU[k]; n = 6; V, U = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n, j / n; V.append((.0195 + .0016 * math.sin(u * 5 + v * 3), a + (b - a) * u, ZT[0] + (ZT[1] - ZT[0]) * v)); U.append(((X + 3 + u * (W_ - 6)) / 2048, 1 - (Y + 3 + (1 - v) * (H_ - 6)) / 2048))
        q = make("panneau", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat, True, U); q["uv"] = 1; o.append(q)
    return o


@objet((-.01, .90, .83), (.16, 4.52, 2.27), (3.3, 2.7, 1.55), (0, 2.7, 1.55), (2.6, 1.0, 2.3), angle=60)
def tableau_noir():
    """The last lesson: Arabic on the right, French on the left, the same four words wiped off by a hand with long fingers."""
    m = "bois_pupitre"; o = []; z0, z1 = ZT; a, b = BT["fr"][0], BT["ar"][1]; e = .055
    o += [box((.032, b - a + 2 * e, e), (.017, (a + b) / 2, z1 + e / 2 - .003), m, bev=.005, wob=.0006), box((.032, b - a + 2 * e, e), (.017, (a + b) / 2, z0 - e / 2 + .003), m, bev=.005, wob=.0006)] + [box((.0315, e, z1 - z0 + .002), (.017, y, (z0 + z1) / 2), m, bev=.005, wob=.0006) for y in (a - e / 2 + .003, b + e / 2 - .003)] + [box((.026, .032, z1 - z0), (.0155, (BT["fr"][1] + BT["ar"][0]) / 2, (z0 + z1) / 2), m, bev=.004)]
    zl = z0 - .058; o += [box((.115, b - a + .06, .016), (.0575, (a + b) / 2, zl), m, bev=.004, wob=.0006), box((.012, b - a + .06, .020), (.110, (a + b) / 2, zl + .012), m, bev=.003)]
    for y in np.linspace(a + .15, b - .15, 5):
        o.append(tube(spline([(.004, y, zl - .070), (.030, y, zl - .055), (.070, y, zl - .020), (.080, y, zl - .008)], 4), .006, "fer_rouille", 8))
    P = [Piece("tableau_cadre", o, son="bois"), Piece("tableau_panneaux", panneaux("tableau_efface"), son="bois", note="quatre mots effacés, dans les deux langues")]
    for i in range(4):                                                         # four little chocks: the slates stand there, word after word
        y = BT["ar"][1] - .30 - i * .42 - (.16 if i == 3 else 0) * 0; P.append(Piece("place_ardoise_%d" % (i + 1), [box((.010, .040, .010), (.088, y + s * .085, zl + .0129), m, bev=.002) for s in (-1, 1)], origine=(.034, y, zl + .0082), son="bois", note="place de la %s ardoise, de droite à gauche comme on lit l'arabe ; l'origine est le milieu du bord bas, l'ardoise penche de 14° vers le mur" % ("première", "deuxième", "troisième", "quatrième")[i], contact=("tableau_cadre",)))
    return P


@objet((-.01, .90, .83), (.16, 4.52, 2.27), (3.3, 2.7, 1.55), (0, 2.7, 1.55), (2.6, 1.0, 2.3), angle=60, fond=("tableau_cadre",))
def tableau_complet():
    return [Piece("tableau_panneaux_complet", panneaux("tableau_complet"), "rechange", son="bois", note="remplace tableau_panneaux quand les quatre ardoises sont en place : les mots sont revenus, écrits par une autre main")]


@objet((-.01, .90, -.01), (1.62, 4.50, .20), (3.6, 5.2, 1.4), (.8, 2.7, .09), (3.0, 2.0, 2.2), angle=48)
def estrade():
    """Platform of pine boards; one is loose at the end, near the door of the store room."""
    m = "bois_vieux"; o = []; x0, x1, y0, y1, h = .012, 1.58, .94, 4.46, .180; n = 11; w = (x1 - x0) / n; r = random.Random(12)
    for i in range(n):
        o.append(box((w - .004, y1 - y0 + r.uniform(-.006, .006), .024), (x0 + w * (i + .5), (y0 + y1) / 2, h - .012 + (0 if i != 6 else .003)), m, (r.gauss(0, .0008), r.gauss(0, .002), 0), .0030, 2, wob=.0012))
        for y in (y0 + .05, (y0 + y1) / 2 - .4, (y0 + y1) / 2 + .5, y1 - .05):
            o += [tour([(0, .0008), (.0042, .0004), (.0046, -.001)], "fer_rouille", 8, (x0 + w * (i + .5) + s * w * .28, y + r.gauss(0, .004), h + (0 if i != 6 else .003))) for s in (-1, 1)]
    o += [box((.022, y1 - y0 - .02, h - .024), (x1 - .024, (y0 + y1) / 2, (h - .024) / 2), m, bev=.003, wob=.001)] + [box((x1 - x0 - .05, .022, h - .024), ((x0 + x1) / 2 - .012, y, (h - .024) / 2), m, bev=.003, wob=.001) for y in (y0 + .02, y1 - .02)]
    return [Piece("estrade", o, son="bois", note="18 cm de haut ; sonne creux")]


# ------------------------------------------------------------------ teacher's desk
MX, MY, MW, MD, MH = 1.98, 5.10, 1.30, .62, .760               # teacher's desk: middle, width along y, depth along x, height


@objet((MX - MD / 2 - .04, MY - MW / 2 - .02, -.005), (MX + MD / 2 + .02, MY + MW / 2 + .02, MH + .01), (.35, 3.75, 1.45), (1.95, 5.10, .42), (.7, 4.2, 2.2), angle=46)
def bureau_maitre():
    """Oak table with two drawers, one of them still locked."""
    m = "noyer_use"; x0, x1, y0, y1 = MX - MD / 2, MX + MD / 2, MY - MW / 2, MY + MW / 2; o = [box((MD, MW, .028), (MX, MY, MH - .014), m, bev=.006, seg=3, wob=.0008)]
    for x in (x0 + .045, x1 - .045):
        for y in (y0 + .045, y1 - .045):
            o.append(loft([[(x + a, y + b, z) for a, b in rrect(k, k, .006, 3)] for k, z in ((.034, .0), (.036, .06), (.050, .52), (.052, .56), (.056, .58), (.056, MH - .028))], m, (True, True), deg=32))
    o += [box((.020, MW - .14, .52), (x1 - .045, MY, MH - .028 - .26), m, bev=.003, wob=.0008), box((.020, MW - .14, .022), (x0 + .045, MY, MH - .039), m, bev=.002), box((.020, MW - .14, .022), (x0 + .045, MY, MH - .171), m, bev=.002), box((.020, .040, .112), (x0 + .045, MY, MH - .105), m, bev=.002)] + [box((MD - .14, .020, .145), (MX, y, MH - .100), m, bev=.003) for y in (y0 + .045, y1 - .045)]
    o += [box((MD - .10, .028, .012), (MX, MY + s * .28 + t, MH - .168), "bois_blanc", bev=.001) for s in (-1, 1) for t in (-.25, .25)]
    from objets_salon import tiroir
    P = [Piece("bureau_maitre", o, son="bois")]; T_ = lambda s: Tr(x0 + .035, MY + s * .2935, MH - .1580) @ Rz_(-PI / 2)
    d = tiroir(.538, .108, .46, "noyer_use"); d += poser([tour([(0, 0), (.008, 0), (.008, .002), (0, .002)], "laiton", 14)], M=Tr(.10, .001, .08) @ Rx(PI / 2)); P[0].objs += poser(d, M=T_(1)); q = poser(tiroir(.538, .108, .46, "noyer_use"), M=T_(-1)); P.append(Piece("bureau_maitre_tiroir", q, "ouvrant", tuple(T_(-1) @ Vector((0, 0, .054))), (-1, 0, 0), .34, False, 2.4, "bois", "coulisse de 34 cm ; plan_classe et craies dedans", montre=0, contact=("bureau_maitre", "plan_classe", "craies_tiroir"))); return P


@objet((MX - .35, MY - .70, MH - .01), (MX + .35, MY + .70, MH + .24), (1.25, 4.35, 1.28), (2.0, 5.1, .78), (1.1, 4.4, 1.9), angle=40, fond=("bureau_maitre",))
def affaires_maitre():
    """Register, hand bell, inkstand, chalk, the exercise books that were never given back."""
    P = []; z = MH + .0002; w, h, e = .215, .305, .017
    def cahier(cv, dos, w, h, e):
        return [feuille_p(cv, w, h, f=lambda x, y: e + .0010 + .0010 * math.sin(x * 9 + 1)), feuille_p(cv, w, h, f=lambda x, y: e - .0002, dos=True), feuille_p(dos, w, h, dos=True), feuille_p(dos, w, h, f=lambda x, y: .0012), *poser([bloc_pages(w - .006, h - .006, e - .0016)], (0, 0, .0013))]
    G = Tr(MX - .06, MY - .02, z) @ Rz_(-PI / 2 + .10); o = cahier("couverture", "couverture", w, h, e); o.append(profil_y([(-.0014, 0), (.004, 0), (.004, .0008), (.0002, .0014), (.0002, e), (.004, e + .0008), (.004, e + .0016), (-.0014, e + .0010)], -h / 2, h / 2, "toile_rouge")); poser([o[-1]], (w / 2, 0, 0), M=Tr(w / 2, 0, 0) @ Matrix.Diagonal((-1, 1, 1, 1))); o[-1].data.flip_normals(); P.append(Piece("registre_appel", poser(o, M=G), "libre", masse=.7, son="papier", note="à lire : registre_ouvert ; reliure à droite, comme un livre arabe", contact=("bureau_maitre",)))
    pg = lambda s: (lambda x, y: .0030 + .0105 * (1 - math.exp(-abs(x - s * -w / 2) * 34)) * (1 - 1.6 * abs(x + s * w / 2)))
    o = poser([feuille_p("registre_g", w, h, f=pg(-1), nu=16)], (-w / 2, 0, 0)) + poser([feuille_p("registre_d", w, h, f=pg(1), nu=16)], (w / 2, 0, 0)) + poser([feuille_p("couverture", w + .006, h + .008, dos=True)], (-w / 2 - .002, 0, 0)) + poser([feuille_p("couverture", w + .006, h + .008, dos=True)], (w / 2 + .002, 0, 0)) + poser([feuille_p("couverture", w + .006, h + .008, f=lambda x, y: .0014)], (-w / 2 - .002, 0, 0)) + poser([feuille_p("couverture", w + .006, h + .008, f=lambda x, y: .0014)], (w / 2 + .002, 0, 0))
    X, Y, W_, H_ = PAPIERS_E["blanc"]
    for s in (-1, 1):                                                          # edges of the pages
        f = lambda a: .0030 + .0105 * (1 - math.exp(-abs(a) * 34)) * (1 - 1.6 * abs(a))
        for A, B in (((0, -h / 2), (s * w, -h / 2)), ((s * w, -h / 2), (s * w, h / 2)), ((s * w, h / 2), (0, h / 2))):
            n = 10; V, U = [], []
            for i in range(n + 1):
                a, b = A[0] + (B[0] - A[0]) * i / n, A[1] + (B[1] - A[1]) * i / n; V += [(a, b, .0012), (a, b, f(a))]; U += [((X + 10 + i * 20) / 2048, 1 - (Y + 120) / 2048), ((X + 10 + i * 20) / 2048, 1 - (Y + 20) / 2048)]
            q = make("tranche", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::s] for i in range(n)], "papiers_ecole", True, U); q["uv"] = 1; o.append(q)
    P.append(Piece("registre_ouvert", poser(o, M=Tr(MX - .06, MY, z) @ Rz_(-PI / 2 + .04)), "rechange", masse=.7, son="papier", note="remplace registre_appel quand on le lit : dix-sept élèves avec un nom, et une ligne avec seulement « Ghriba »", contact=("bureau_maitre", "registre_appel", "cloche_maitre", "encrier_maitre")))
    c = Tr(MX + .16, MY - .40, z); q = [tour(arrondi([(0, .052), (.012, .052), (.022, .046), (.026, .030), (.030, .012), (.039, .001), (.0375, 0), (.028, .010), (.024, .028), (.020, .042), (0, .047)], .0015, 2), "laiton", 30), tour(arrondi([(0, .050), (.0085, .051), (.0085, .056), (.0060, .060), (.0095, .080), (.0125, .105), (.0110, .128), (.0050, .138), (0, .139)], [0, .001, .001, .002, .010, .012, .010, .004, 0], 3), "bois_pupitre", 20), tube([(0, 0, .046), (.003, 0, .026), (.005, 0, .016)], .0016, "fer_rouille", 6), ellipse_boule(Vector((.005, 0, .013)), .0062, "fer_rouille")]; P.append(Piece("cloche_maitre", poser(q, M=c), "libre", masse=.35, son="métal", note="clochette du maître", contact=("bureau_maitre",)))
    q = [solide(lambda x, y, zz: scut(rbox(x, y, zz, (0, 0, .011), (.052, .085, .011), .005), np.minimum(np.hypot(x - .010, y + .045) - .0205, np.hypot(x - .010, y - .045) - .0205) + 9 * (zz < .008), .001) + 9e-9, (-.055, -.088, -.001), (.055, .088, .024), .0026, "bois_huile", 900, "socle")]
    for s, t in ((-1, "noir_use"), (1, "resine_rose")):
        q += [tour(arrondi([(0, .008), (.019, .008), (.019, .030), (.013, .034), (.013, .040), (.0105, .040), (.0105, .033), (.0165, .028), (.0165, .012), (0, .012)], .0012, 2), "verre_vert" if s < 0 else "verre_the", 24, (.010, s * .045, 0)), tour([(0, .012), (.0160, .012), (.0160, .022), (0, .022)], t if s < 0 else "toile_rouge", 18, (.010, s * .045, 0))]
    q.append(tube([(-.038, -.07, .0262), (-.036, .05, .0262), (-.0355, .075, .0258)], [.0036, .0036, .0010], "bois_verni", 8)); P.append(Piece("encrier_maitre", poser(q, M=Tr(MX + .20, MY + .10, z) @ Rz_(.12)), "libre", masse=.5, son="verre", note="encre noire et encre rouge, séchées", contact=("bureau_maitre",)))
    q = []; r = random.Random(17); zz = 0                                       # sixteen exercise books and one apart
    for i in range(9):
        e_ = .0042; w_, h_ = .165, .211; q += poser([feuille_p("cahier", w_, h_, f=lambda x, y: e_, nu=2, nv=2), feuille_p("cahier_dos", w_, h_, dos=True, nu=2, nv=2), bloc_pages(w_ - .003, h_ - .003, e_ - .0004)], M=Tr(r.gauss(0, .004), r.gauss(0, .004), zz) @ Rz_(r.gauss(0, .05))); zz += e_ + .0004
    P.append(Piece("cahiers_maitre", poser(q, M=Tr(MX + .02, MY + .44, z) @ Rz_(-PI / 2 - .12)), "libre", masse=.9, son="papier", note="cahiers corrigés, jamais rendus", contact=("bureau_maitre",))); return P


@objet((MX - .38, MY - .60, .58), (MX + .10, MY - .01, .72), (1.40, 4.30, 1.15), (1.85, 4.80, .66), (1.3, 4.5, 1.6), angle=34, fond=("bureau_maitre_tiroir",))
def tiroir_maitre():
    """In the drawer: the seating plan, a box of chalk."""
    x0 = MX - MD / 2 + .035; yb = MY - .2935; zf = MH - .158 + .0178; P = [Piece("plan_classe", poser([feuille_p("plan", .290, .208, f=lambda x, y: .0012 + .0035 * (1 - math.cos(x * 9)) * .5 + .0016 * abs(math.sin(y * 8))), feuille_p("blanc", .290, .208, f=lambda x, y: .0009 + .0035 * (1 - math.cos(x * 9)) * .5 + .0016 * abs(math.sin(y * 8)), dos=True)], M=Tr(x0 + .200, yb - .08, zf) @ Rz_(-PI / 2 + .07)), "libre", masse=.01, son="papier", note="plan de la classe : une place est barrée, au fond à gauche", contact=("bureau_maitre_tiroir",))]
    o = [box((.062, .098, .0012), (0, 0, .0006), "carton", bev=.0003)] + [box((.0012, .098, .024), (s * .0304, 0, .012), "carton", bev=.0003) for s in (-1, 1)] + [box((.062, .0012, .024), (0, s * .0484, .012), "carton", bev=.0003) for s in (-1, 1)]; r = random.Random(4)
    for i in range(7):
        a = r.uniform(.045, .085); o.append(tour(arrondi([(0, 0), (.0046, 0), (.0050, a), (0, a)], .0008, 1), "gros_sel", 10, (-.022 + (i % 4) * .0115, -a / 2 + r.uniform(-.004, .004), .0065 + (i // 4) * .0100), (-PI / 2, 0, 0)))
    P.append(Piece("craies_tiroir", poser(o, M=Tr(x0 + .19, yb + .15, zf) @ Rz_(.2)), "libre", masse=.08, son="papier", note="boîte de craies ; une craie suffit pour écrire sur l'ardoise vide", contact=("bureau_maitre_tiroir",))); return P


@objet((.70, 4.62, -.005), (1.72, 5.80, .99), (2.9, 3.9, 1.35), (1.2, 5.2, .45), (2.4, 3.8, 2.1), haut=True, angle=40)
def chaise_maitre():
    from objets_couloir import chaise_droite
    return [Piece("chaise_maitre", poser(chaise_droite(), M=Tr(1.36, 5.04, 0) @ Rz_(PI / 2 + .16)), "libre", masse=4.5, son="bois", note="repoussée, comme si le maître venait de se lever")]


# ------------------------------------------------------------------ slates
AW_, AH_ = .240, .160


def ardoise(cel, eponge=False):
    """School slate in its beech frame: stands in XY, centred, written side +Z."""
    m = "bois_pupitre"; b = .020; e = .0085; q = make("ardoise", [(-AW_ / 2, -AH_ / 2, .0014), (AW_ / 2, -AH_ / 2, .0014), (AW_ / 2, AH_ / 2, .0014), (-AW_ / 2, AH_ / 2, .0014)], [(0, 1, 2, 3)], "ardoises_ecole"); uv_cell(q, ARDOISES[cel], AW_, AH_); v = make("dos", [(-AW_ / 2, -AH_ / 2, -.0014), (AW_ / 2, -AH_ / 2, -.0014), (AW_ / 2, AH_ / 2, -.0014), (-AW_ / 2, AH_ / 2, -.0014)], [(3, 2, 1, 0)], "ardoises_ecole"); uv_cell(v, ARDOISES["efface" if cel != "efface" else "vide"], AW_, AH_, tour_=1)
    o = [q, v] + [box((AW_ + b * 2 - .004, b, e), (0, s * (AH_ / 2 + b / 2 - .003), 0), m, bev=.0024, seg=3) for s in (-1, 1)] + [box((b, AH_ - .006, e - .0004), (s * (AW_ / 2 + b / 2 - .003), 0, 0), m, bev=.0024, seg=3) for s in (-1, 1)] + [tour([(.0040, -e / 2 - .0002), (.0052, -e / 2 + .0006), (.0052, e / 2 - .0006), (.0040, e / 2 + .0002)], "laiton", 10, (AW_ / 2 + .007, AH_ / 2 + .007, 0))]
    if eponge:
        p = Vector((AW_ / 2 + .007, AH_ / 2 + .007, 0)); o += [tube(spline([tuple(p), tuple(p + Vector((.012, -.010, .003))), tuple(p + Vector((.030, -.060, 0))), tuple(p + Vector((.020, -.110, .002)))], 5), .0008, "coton_file", 5), solide(lambda x, y, z: ellips(x, y, z, (p.x + .018, p.y - .124, .006), (.020, .016, .010)) + .0035 * bruit(x, y, z, 60) + .002 * bruit(x, y, z, 160), (p.x - .008, p.y - .146, -.006), (p.x + .044, p.y - .100, .020), .0022, "toison_brute", 420, "eponge")]
    return o


PLAT = lambda x, y, z, a: Tr(x, y, z + .0045) @ Rz_(a)
SUR = lambda k, s, a, dx=0, dy=0: POSE_A(k, s) @ Tr(.186 + dx, dy, .0052) @ Rz_(PI / 2 + a)


@objet((-1.86, -1.2, -.05), (7.5, 6.05, 1.3), (3.72, 5.22, 1.36), (2.95, 5.36, .74), (4.4, 4.7, 2.1), angle=52, fond=PUP)
def ardoises():
    """The slates, where the children dropped them. Three carry the words that are missing from the board."""
    P = []
    for n, cel, M, ep, note, ct in (("porte", "porte", POSE_A(6, 0) @ Ry_(-ANG) @ Tr(.150, .02, -.1465) @ Rz_(PI / 2 + .10), 0, "premier mot : « la porte » ; dans le casier du pupitre 6", ("pupitre_6",)),
            ("pere", "pere", Tr(-1.62, 5.35, 1.0215) @ Rz_(-PI / 2 + .1), 0, "deuxième mot : « mon père » ; dans la réserve, sur l'étagère", ("reserve_rayons",)),
            ("bracelets", "bracelets", PLAT(6.34, -.62, ZP + .4385, PI + .25), 1, "troisième mot : « tes bracelets » ; dehors, sur le banc du préau", ("banc_preau",)),
            ("vide", "vide", SUR(7, 0, -.07, .012, .02), 0, "jamais servie ; posée sur la place sans nom, elle cache les cinq griffures ; le joueur y écrit le quatrième mot", ("pupitre_7",)),
            ("dessin", "dessin", SUR(4, 0, .12), 1, "dessin d'enfant : quatre élèves en rang, et une femme plus haute que le toit, trois bracelets au bras", ("pupitre_4",)),
            ("compte", "compte", SUR(6, 1, -.10), 0, "18 - 1 = 17", ("pupitre_6",)),
            ("lettres", "lettres", SUR(1, 0, .06), 0, "", ("pupitre_1",)), ("maison", "maison", SUR(3, 0, -.16, .01), 1, "", ("pupitre_3",)), ("ligne", "ligne", SUR(4, 1, .05), 0, "", ("pupitre_4",)), ("soleil", "soleil", PLAT(3.86, 2.16, 0, .7), 0, "tombée dans l'allée", ("ecole_sol",)), ("efface", "efface", SUR(3, 1, -.05), 1, "un mot mal effacé : « ma mère »", ("pupitre_3",))):
        P.append(Piece("ardoise_" + n, poser(ardoise(cel, ep), M=M), "libre", tuple(M @ Vector((0, 0, 0))), masse=.35, son="pierre", note=note, contact=ct + tuple("abattant_%d%s" % (k, "gd"[s]) for k, s in LIBRES_A), rot=None))
    P.append(Piece("ardoise_ghriba", poser(ardoise("ghriba"), M=SUR(7, 0, -.07, .012, .02)), "rechange", tuple(SUR(7, 0, -.07, .012, .02) @ Vector((0, 0, 0))), masse=.35, son="pierre", note="remplace ardoise_vide quand le joueur a écrit le nom", contact=("pupitre_7", "ardoise_vide"))); return P


# ------------------------------------------------------------------ store room: shelves and lumber
@objet((RX[0] - .01, 4.55, -.005), (RX[1] + .01, LY + .01, 2.35), (-.45, 4.05, 1.50), (-1.45, 5.7, 1.0), (-.7, 4.6, 2.2), angle=62, expo=.5, fond=("reserve_mur_ouest", "reserve_mur_nord", "reserve_mur_classe", "reserve_sol"))
def reserve_rayons():
    """Shelves along the west wall, rolled maps in the corner, a broom, a folded bench. Between them and the door, just room enough for one."""
    m = "bois_gris"; o = []; x0 = RX[0] + .008; r = random.Random(21)
    for z in (.46, 1.00, 1.54, 2.06):
        o.append(box((.34, 1.30, .024), (x0 + .175, 5.52, z), m, (0, 0, 0), .003, 2, wob=.0016))
    for y in (4.885, 6.155):
        for x in (x0 + .025, x0 + .325):
            o.append(box((.040, .040, 2.14), (x, y, 1.07), m, bev=.004, wob=.001))
    P = [Piece("reserve_rayons", o, son="bois")]; q = []
    for i, (x, y, l, a, b) in enumerate(((-.42, 6.05, 1.62, .04, -.02), (-.55, 6.08, 1.45, -.05, .02), (-.70, 6.02, 1.70, .06, .05))):      # rolled maps
        R_ = .034 + .004 * i; G = Tr(x, y, .004) @ Rx(b) @ Ry_(a); q += poser([tube([(0, 0, .03), (0, 0, l * .5), (0, 0, l - .03)], R_, "carton" if i != 1 else "coton", 22), tour(arrondi([(0, 0), (.011, 0), (.011, l), (0, l)], .002, 1), "bois_huile", 12), tour([(R_ * .72, l - .0298), (R_ * .98, l - .0290), (R_ * .5, l - .0285)], "carton", 20)] + [tube([((R_ + .0012) * math.cos(t), (R_ + .0012) * math.sin(t), l * k + .004 * math.sin(t)) for t in np.linspace(0, 2 * PI, 19)], .0016, "corde_alfa", 5, cap=False) for k in (.25, .72)], M=G)
    P.append(Piece("cartes_roulees", q, "libre", masse=3, son="papier", contact=("reserve_mur_nord", "reserve_sol")))
    q = [tube([(-1.02, 6.02, .20), (-1.03, 6.06, .9), (-1.04, 6.13, 1.48)], .0125, "bois_gris", 12)]; b = Vector((-1.02, 6.01, .20))     # broom
    for i in range(130):
        t, u = r.uniform(-1, 1), r.uniform(-1, 1); q.append(tube([tuple(b + Vector((t * .012, u * .010, .03))), tuple(b + Vector((t * .055, u * .020 - .004, -.07))), tuple(b + Vector((t * .092 + r.gauss(0, .006), u * .028 - .010 + r.gauss(0, .004), -.186 + r.uniform(0, .02))))], [.0016, .0013, .0007], "alfa_tresse", 3))
    q += [tube([tuple(b + Vector((.034 * math.cos(t), .018 * math.sin(t), -.01 + .004 * k))) for t in np.linspace(0, 2 * PI, 17)], .0026, "corde_alfa", 5, cap=False) for k in range(4)]; P.append(Piece("balai_ecole", q, "libre", masse=.7, son="bois", contact=("reserve_mur_nord", "reserve_sol", "cartes_roulees")))
    q = []                                                                      # what is left on the shelves
    for i, (y, z, n) in enumerate(((5.05, .472, 9), (5.62, .472, 6), (4.98, 1.552, 7), (5.85, 1.552, 11))):
        zz = z
        for k in range(n):
            e_ = r.choice((.006, .009, .014)); q += [box((.165, .211, e_), (x0 + .17 + r.gauss(0, .006), y + r.gauss(0, .006), zz + e_ / 2), r.choice(("carton", "carton", "toile_rouge", "cuir_use", "papiers_ecole")) if e_ > .006 else "carton", (0, 0, r.gauss(0, .06)), .0010, 1)]; zz += e_ + .0003
    q += [tour(arrondi([(0, 0), (.045, 0), (.047, .11), (.030, .125), (.030, .15), (0, .15)], [0, .003, .004, .006, .002, 0], 2), "verre_vert", 26, (x0 + .15, 5.33, 2.072)), tour(arrondi([(0, 0), (.040, 0), (.040, .10), (0, .10)], [0, .002, .002, 0], 1), "carton", 24, (x0 + .16, 5.52, 2.072)), box((.22, .30, .16), (x0 + .16, 5.90, 2.152), "carton", (0, 0, .08), .003)]
    P.append(Piece("reserve_fournitures", q, son="papier", note="cahiers, bouteille d'encre, boîtes", contact=("reserve_rayons",))); return P


# ------------------------------------------------------------------ stove, cupboard, clock, lamps, prints
PO = (8.02, 5.52)


@objet((PO[0] - .34, PO[1] - .40, -.005), (PO[0] + .34, LY + .02, 3.06), (6.0, 3.9, 1.5), (8.0, 5.6, 1.0), (6.2, 4.4, 2.4), haut=True, angle=62)
def poele_ecole():
    """Cast-iron column stove, stone cold; the pipe goes out through the northern wall."""
    m = "fonte_grasse"; x, y = PO; o = [box((.62, .62, .010), (x, y, .005), "tole_noire", bev=.002)]; pr = [(0, .165), (.150, .165), (.178, .178), (.186, .200), (.172, .222), (.166, .240), (.160, .440), (.166, .452), (.172, .464), (.166, .476), (.158, .490), (.146, .800), (.152, .812), (.166, .824), (.170, .840), (.158, .852), (.100, .868), (0, .872)]
    o.append(tour(arrondi(pr, [0, .010, .008, .008, .006, .004, .004, .003, .004, .003, .006, .004, .004, .004, .006, .008, .01, 0], 3), m, 44, (x, y, 0)))
    for i in range(16):                                                        # cast ribs
        a = 2 * PI * i / 16
        if abs(math.sin(a / 2 - PI * .625 + PI * .625 * 0)) < 0:
            continue
        for z0, z1, r0, r1 in ((.252, .432, .1645, .1595), (.500, .790, .1575, .1465)):
            if not (z0 < .4 and abs((a - 3.93 + PI) % (2 * PI) - PI) < .75):
                o.append(tube([(x + math.cos(a) * (r0 + (r1 - r0) * t), y + math.sin(a) * (r0 + (r1 - r0) * t), z0 + (z1 - z0) * t) for t in (0, .05, .95, 1)], [.002, .0055, .0055, .002], m, 7))
    for i in range(3):
        a = 2.36 + i * 2 * PI / 3; o.append(tube(spline([(x + math.cos(a) * .13, y + math.sin(a) * .13, .185), (x + math.cos(a) * .20, y + math.sin(a) * .20, .140), (x + math.cos(a) * .19, y + math.sin(a) * .19, .060), (x + math.cos(a) * .225, y + math.sin(a) * .225, .013)], 5), [.026] * 4 + [.020] * 6 + [.017] * 4 + [.022] * 2, m, 10))
    F = Tr(x, y, 0) @ Rz_(3.93) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                        # door side, towards the room: X across, Y up, Z out
    P = []; d = [plaque([rrect(.150, .150, .018, 5)], .012, .003, m), plaque([rrect(.112, .112, .012, 5)], .010, .003, m)]; poser([d[0]], (0, .345, .1655)); poser([d[1]], (0, .345, .1735))
    for i in range(4):
        d += poser([box((.080, .010, .004), (0, .315 + i * .020, .1775), "noir", bev=.001)])
    d += poser([tour(arrondi([(0, -.022), (.007, -.020), (.007, .020), (0, .022)], .002, 1), m, 12, (0, 0, 0), (PI / 2, 0, 0))], (-.082, .390, .166)) + poser([tour(arrondi([(0, -.022), (.007, -.020), (.007, .020), (0, .022)], .002, 1), m, 12, (0, 0, 0), (PI / 2, 0, 0))], (-.082, .300, .166)) + [tube(spline([(.060, .345, .180), (.075, .345, .196), (.092, .345, .200), (.092, .345, .188)], 4), .0052, "chrome", 8)]; ax = F @ Vector((-.082, .345, .166)); poser(d, M=F)
    o += poser([box((.176, .176, .020), (0, .345, .1500), m, bev=.004), box((.150, .045, .055), (0, .205, .180), m, bev=.006), box((.050, .012, .016), (0, .205, .214), m, bev=.004)], M=F)
    r = .062; zc_ = 2.86; o += [tour(arrondi([(r + .022, .862), (r + .022, .872), (r + .004, .880), (r + .004, .910), (r + .001, .910)], .002, 2), m, 30, (x, y, 0))]
    for a, b, k in ((.872, 1.52, 0), (1.49, 2.14, .0010), (2.11, zc_ - .10, 0)):
        o += [tour([(r + k + .0022, a), (r + k + .0022, a + .028), (r + k, a + .032), (r + k, b)], "tole_noire", 30, (x, y, 0)), box((.006, .003, b - a - .04), (x - r - k - .0006, y, (a + b) / 2 + .016), "tole_noire", bev=.0008)]
    c = [Vector((x, y + .10 * (1 - math.cos(t)), zc_ - .10 + .10 * math.sin(t))) for t in np.linspace(0, PI / 2, 5)]; o.append(tube([tuple(p) for p in c], [r + .0025 + .0012 * (i % 2) for i in range(5)], "tole_noire", 26, cap=False)); o += [tube([(x, y + .098, zc_), (x, y + .3, zc_), (x, LY + .004, zc_)], r, "tole_noire", 26), tour(arrondi([(r + .001, 0), (r + .040, 0), (r + .040, .003), (r + .006, .010), (r + .001, .010)], .001, 1), "tole_noire", 30, (x, LY - .001, zc_), (PI / 2, 0, 0))]
    P = [Piece("poele_ecole", o, son="métal", note="froid ; tuyau vers le mur nord"), Piece("poele_ecole_porte", d, "ouvrant", tuple(ax), (0, 0, 1), -110, masse=2.2, son="métal", note="on peut cacher ou trouver quelque chose dans le foyer", montre=0, contact=("poele_ecole",))]; return P


AR = (LX - .012, 4.52, 1.00, .40, 1.92)                        # cupboard: back plane x, middle y, width, depth, height


@objet((AR[0] - AR[3] - .05, AR[1] - AR[2] / 2 - .04, -.005), (LX + .005, AR[1] + AR[2] / 2 + .04, AR[4] + .05), (6.2, 3.4, 1.5), (8.4, 4.5, .98), (6.4, 3.2, 2.4), haut=True, angle=50)
def armoire_ecole():
    """Glazed cupboard of the school: scales, tin measures, forty books and a gap where one is missing."""
    m = "noyer_use"; xb, yc, W, D, H = AR; x0 = xb - D; t = .022; o = [box((D, t, H - .06), (xb - D / 2, yc + s * (W / 2 - t / 2), H / 2 + .03), m, bev=.003, wob=.0008) for s in (-1, 1)] + [box((.008, W - .03, H - .10), (xb - .005, yc, H / 2 + .03), "bois_blanc", bev=.0008)]
    Z = (.085, .52, .90, 1.24, 1.57); o += [box((D - .014 - (.014 if 0 < i else 0), W - 2 * t - .001, .018), (xb - D / 2 - .001 + (.007 if 0 < i else 0), yc, z), "bois_blanc", bev=.0015, wob=.0008) for i, z in enumerate(Z)]
    o += [box((D + .040, W + .050, .030), (xb - D / 2 - .012, yc, H + .012), m, bev=.007, seg=3, wob=.0008), box((D + .016, W + .020, .022), (xb - D / 2 - .004, yc, H - .012), m, bev=.005), box((.020, W - .06, .070), (x0 + .020, yc, .040), m, bev=.003)] + [box((.045, .045, .080), (x, yc + s * (W / 2 - .024), .040), m, bev=.004) for x in (x0 + .024, xb - .026) for s in (-1, 1)]
    P = [Piece("armoire_ecole", o, son="bois")]; lw, lh = W / 2 - .003, H - .125; z0 = .088
    for s, n in ((-1, "g"), (1, "d")):
        d = []; e = .020; mo = .050; c = lw / 2; B = lambda a, b, u, v, th=e, zz=0: d.append(box((a, b, th), (u, v, zz), m, bev=.003, wob=.0004))
        for q in (-1, 1):
            B(mo, lh, c + q * (lw - mo) / 2, lh / 2)
        for v in (mo / 2, lh - mo / 2, .60):
            B(lw - 2 * mo + .001, mo, c, v, e - .0005)
        d.append(box((lw - 2 * mo + .006, .60 - mo * 1.5 + .006, .008), (c, (mo + .60 - mo / 2) / 2, 0), m, bev=.001)); gh = lh - mo - .60 - mo / 2; gc = (.60 + mo / 2 + lh - mo) / 2; gw = lw - 2 * mo; d += poser([vitre(gw + .006, gh + .006, "verre_vitre", .003)] if s < 0 else bris(gw + .006, gh + .006, 77, reste=.45), (c, gc, 0))
        d += poser(entree_cle(.030), M=Tr(lw - .020, .70, e / 2)) if s < 0 else []
        G = Matrix(((0, 0, -1, x0 - .0105), (s * -1, 0, 0, yc + s * W / 2), (0, 1, 0, z0), (0, 0, 0, 1)))               # local X from the hinge towards the middle
        poser(d, M=G)
        if G.determinant() < 0:
            for q in d:
                q.data.flip_normals()
        ax = (x0 + .001, yc + s * W / 2, z0 + lh / 2); P.append(Piece("armoire_ecole_porte_" + n, d, "ouvrant", ax, (0, 0, 1), -s * -112, masse=5, son="bois", note="vitrée" + (" ; vitre cassée" if s > 0 else ""), montre=.0, contact=("armoire_ecole", "armoire_ecole_porte_g", "armoire_ecole_porte_d")))
    return P


@objet((AR[0] - AR[3], AR[1] - AR[2] / 2, .08), (LX, AR[1] + AR[2] / 2, 1.92), (6.6, 3.6, 1.5), (8.4, 4.5, 1.15), (6.6, 3.2, 2.0), angle=40, fond=("armoire_ecole", "armoire_ecole_porte_g", "armoire_ecole_porte_d"))
def livres_ecole():
    """Readers with cloth spines, a pair of scales, tin measures from the litre to the centilitre, an abacus."""
    r = random.Random(33); o = []; xb, yc = AR[0] - .012, AR[1]; Z = (.094, .529, .909, 1.249, 1.579); y0 = yc - .47
    def rang(z, ya, yb, ht, saute=()):
        y = ya; i = 0
        while y < yb:
            e = r.uniform(.014, .032); h = ht * r.uniform(.84, 1); d = h * .70; i += 1
            if i in saute:
                y += .03; continue
            m = r.choice(("toile_rouge", "cuir_use", "carton", "tole_verte", "cuir_harnais", "carton", "carton", "cuir_use")); a = r.choice((0, 0, 0, .06, -.03)); G = Tr(xb - .055 - d / 2 - r.uniform(0, .02), y + e / 2, z + abs(math.sin(a)) * e * .5) @ Rx(a)
            o.extend(poser([box((d, e, h), (0, 0, h / 2), m, bev=.0016, seg=2), box((d - .004, e - .005, .0014), (.003, 0, h + .0001), "gros_sel", bev=0)], M=G)); y += e + .0012 + abs(a) * h * .5
    rang(Z[4], y0, yc + .40, .24, (9, 10)); rang(Z[3], y0, yc - .02, .21); rang(Z[1], yc - .10, yc + .42, .26, (6,)); P = [Piece("livres_ecole", o, son="papier", note="manuels ; un vide dans la rangée du haut", contact=("armoire_ecole",))]
    b = [box((.12, .30, .035), (0, 0, .0175), "bois_huile", bev=.004), tour(arrondi([(0, .035), (.020, .035), (.014, .045), (.010, .120), (.014, .150), (0, .152)], .003, 2), "fonte_grasse", 16), box((.012, .27, .018), (0, 0, .150), "fonte_grasse", bev=.004)]
    for s in (-1, 1):
        b += [tour(arrondi([(.006, .158), (.055, .168), (.060, .176), (.0585, .177), (.053, .171), (0, .162)], .001, 1), "laiton", 26, (0, s * .125, 0)), tube([(0, s * .125, .150), (0, s * .125, .160)], .005, "laiton", 8)]
    for i, w in enumerate((.016, .013, .010, .008)):
        b.append(tour(arrondi([(0, 0), (w, 0), (w, w * 1.7), (w * .4, w * 1.8), (w * .4, w * 2.1), (w * .7, w * 2.5), (0, w * 2.8)], .001, 1), "laiton", 16, (.045, -.09 + i * .035, .035)))
    P.append(Piece("balance_ecole", poser(b, M=Tr(xb - .17, yc + .26, Z[3])), "libre", masse=3.1, son="métal", note="balance de Roberval et ses poids de laiton", contact=("armoire_ecole", "livres_ecole"))); e = []; y = y0 + .05
    for w in (.043, .034, .027, .020, .015, .011):
        h = w * 4; e += poser([tour(arrondi([(0, 0), (w, 0), (w, h), (w * 1.05, h + .002), (w * .95, h), (w * .95, .003), (0, .003)], .0010, 1), "zinc_galva", 24), tour([(w + .0002, h * .75), (w + .0016, h * .76), (w + .0002, h * .78)], "zinc_galva", 24), tube(spline([(0, w, h * .85), (0, w * 1.65, h * .78), (0, w * 1.65, h * .35), (0, w, h * .22)], 4), w * .10, "zinc_galva", 7)], M=Tr(xb - .16, y + w, Z[2]) @ Rz_(-.5)); y += w * 3.0
    P.append(Piece("mesures_ecole", e, "libre", masse=1.2, son="métal", note="mesures en étain, du litre au centilitre", contact=("armoire_ecole",))); a = [box((.022, .30, .022), (0, 0, z), "bois_pupitre", bev=.003) for z in (.011, .249)] + [box((.022, .022, .26), (0, s * .139, .130), "bois_pupitre", bev=.003) for s in (-1, 1)]
    for k in range(8):
        z = .040 + k * .0260; a.append(tube([(0, -.13, z), (0, .13, z)], .0016, "fer_rouille", 6)); n = r.randrange(2, 9)
        for i in range(10):
            yy = (-.118 + i * .0145) if i < n else (.118 - (9 - i) * .0145); a.append(tour(arrondi([(.0018, -.0066), (.0085, -.004), (.0085, .004), (.0018, .0066)], .003, 1), ("toile_rouge", "bois_blanc")[i > 4], 10, (0, yy, z), (PI / 2, 0, 0)))
    P.append(Piece("boulier_ecole", poser(a, M=Tr(xb - .16, yc - .27, Z[1]) @ Rz_(.12) @ Ry_(.0)), "libre", masse=.9, son="bois", contact=("armoire_ecole", "livres_ecole"))); return P


@objet((-.01, 2.40, 2.48), (.09, 3.00, 3.06), (1.9, 2.2, 2.0), (0, 2.70, 2.78), (1.6, 1.9, 2.6), angle=22, expo=.5)
def horloge_ecole():
    """Round clock over the board. It lost its glass, and stopped at six minutes past eleven like the one in the living room."""
    M = M_TAB @ Tr(2.70, 2.775, .0008); R_ = .17; o = [tour(arrondi([(0, 0), (R_, 0), (R_ + .018, .010), (R_ + .020, .034), (R_ + .010, .048), (R_ - .004, .050), (R_ - .010, .040), (R_ - .010, .030)], [0, .004, .006, .008, .005, .003, .002, 0], 3), "bakelite", 56), tour([(0, .0300), (R_ - .0095, .0300)], "email_jauni", 48)]
    for i in range(60):
        a = PI / 2 - i * PI / 30; l = .018 if i % 5 == 0 else .008; o.append(box((l, .0036 if i % 5 == 0 else .0016, .0008), ((R_ - .024 - l / 2) * math.cos(a), (R_ - .024 - l / 2) * math.sin(a), .0304), "noir", (0, 0, a), 0))
    for i in range(1, 13):
        a = PI / 2 - i * PI / 6; o += poser([q for q in ([texte(str(i), .026, .0008, "noir", Matrix.Identity(4))] if not isinstance(texte, type(None)) else [])], (.112 * math.cos(a), .112 * math.sin(a), .0304))
    for mn, l, w in ((6, .118, .0046), (0, .078, .0066)):
        a = PI / 2 - (mn / 60 * 2 * PI if mn else (11 + 6 / 60) / 12 * 2 * PI); o += poser([plaque([[(-.022, -w * .5), (l * .75, -w * .55), (l, 0), (l * .75, w * .55), (-.022, w * .5)]], .0011, .0003, "noir")], M=Tr(0, 0, .0330 + (.0016 if mn else 0)) @ Rz_(a))
    o += [tour(arrondi([(0, .0365), (.0062, .0365), (.0062, .0320), (.004, .0305)], .001, 1)[::-1], "laiton", 14)]; return [Piece("horloge_ecole", poser(o, M=M), son="métal", note="arrêtée à 11 h 06")]


@objet((2.55, 2.75, 2.20), (6.45, 3.45, HE + .005), (1.6, .9, 1.7), (4.4, 3.1, 2.75), (3.2, 1.2, 1.6), angle=54, expo=.7)
def lampes_ecole():
    """Two enamel reflectors on their flex; the second hangs askew."""
    P = []
    for i, (x, y, pen) in enumerate(((2.95, 3.10, 0), (6.05, 3.10, .30))):
        o = []; zt = HE - .001; o += [tour(arrondi([(0, 0), (.045, 0), (.045, -.012), (.018, -.034), (.006, -.036), (0, -.036)], [0, .002, .003, .008, .002, 0], 2)[::-1], "bakelite", 24, (x, y, zt))]; zl = 2.52; c = [Vector((x, y, zt - .034)), Vector((x + .010 * pen, y, 3.0)), Vector((x, y, zl + .10))]; o.append(tube([tuple(p) for p in spline(c, 6)], .0034, "coton_file", 7)); q = []
        q += [tour(arrondi([(0, .105), (.010, .105), (.018, .096), (.024, .080), (.024, .040), (.032, .030)], .003, 2)[::-1], "bakelite", 24), tour(arrondi([(.030, .040), (.050, .030), (.110, -.018), (.170, -.052), (.182, -.060), (.182, -.066), (.176, -.066), (.166, -.056), (.108, -.022), (.048, .026), (.030, .034)], [0, .006, .02, .01, .002, .001, .001, .004, .02, .006, 0], 3)[::-1], "email_vert" if 0 else "email_blanc", 56), tour(arrondi([(.013, .032), (.013, .010), (.024, -.012), (.029, -.036), (.022, -.058), (0, -.066)], [0, .004, .010, .012, .014, 0], 3)[::-1], "ampoule_poudree", 24)]
        for t in q:
            if sum(f.normal.dot(f.center - Vector((0, 0, f.center.z))) * f.area for f in t.data.polygons) < 0:
                t.data.flip_normals()
        o += poser(q, M=Tr(x, y, zl) @ Tr(0, 0, .10) @ Ry_(pen) @ Tr(0, 0, -.10)); P.append(Piece("lampe_ecole_%d" % (i + 1), o, "libre", (x, y, zt), masse=1.1, son="métal", note="pend au plafond ; l'ampoule ne marche plus", contact=("ecole_plafond",)))
    return P


@objet((.0, -.01, .95), (LX, .06, 2.62), (4.6, 4.4, 1.7), (4.4, 0, 1.75), (3.0, 3.4, 2.4), angle=84, expo=.4)
def affiches_ecole():
    """Wall map on its rods, the twenty-eight letters, the timetable."""
    P = []; xc, zb, zh = 5.05, 1.20, 2.48; w = 1.24; h = zh - zb; f = lambda u, v: .016 + .010 * math.sin(u * 3.1 + .6) * (1 - v) + .006 * math.sin(u * 7 + v * 4) * (1 - v) + .004 * v; V, U = [], []; nu, nv = 26, 24
    for k in (0, 1):
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; V.append((xc + (.5 - u) * w, f(u, v) + (.0012 if k == 0 else 0), zb + v * h)); U.append((.002 + (u if k == 0 else 1 - u) * .996, .002 + v * .996))
    n = nu + 1; m = n * (nv + 1); q = make("carte", V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(nu)] + [(m + j * n + i, m + (j + 1) * n + i, m + (j + 1) * n + i + 1, m + j * n + i + 1) for j in range(nv) for i in range(nu)], "carte_algerie", True, U); q["uv"] = 1
    o = [lisser(q, 60)] + [tour(arrondi([(0, -w / 2 - .035), (.008, -w / 2 - .034), (.013, -w / 2 - .022), (.0115, -w / 2 - .010), (.0115, w / 2 + .010), (.013, w / 2 + .022), (.008, w / 2 + .034), (0, w / 2 + .035)], .003, 2), "bois_huile", 14, (xc, y, z), (0, PI / 2, 0)) for z, y in ((zh, .020), (zb, .024))] + [tube([(xc - .40, .018, zh + .010), (xc, .012, zh + .100), (xc + .40, .018, zh + .010)], .0018, "corde_alfa", 6), tube([(xc, .001, zh + .095), (xc, .022, zh + .099), (xc, .024, zh + .106)], .0030, "fer_rouille", 7)]
    P.append(Piece("carte_murale", o, "libre", (xc, .012, zh + .100), masse=1.4, son="papier", note="carte de l'Algérie ; l'encre est partie à un endroit, à force d'un doigt posé dessus", contact=("ecole_mur_cour",)))
    M = lambda x, z: Matrix(((-1, 0, 0, x), (0, 0, 1, .0012), (0, 1, 0, z), (0, 0, 0, 1))); coin = lambda w, h: (lambda x, y: .0035 + .0016 * math.sin(x * 7) * math.cos(y * 6) + .022 * max(0, (x / w + .5) - .82) * max(0, .5 - y / h - .72) * 12)
    for nom, cel, x, z, w in (("alphabet_mural", "alphabet", 2.32, 1.88, 1.06), ("horaire_mural", "horaire", 7.86, 1.72, .46)):
        W_, H_ = PAPIERS_E[cel][2:]; h = w * H_ / W_; g = coin(w, h); o = [feuille_p(cel, w, h, f=g, nu=18, nv=14), feuille_p("blanc", w, h, f=lambda a, b: g(a, b) - .0006, nu=18, nv=14, dos=True)] + [tour([(0, .0022), (.0042, .0014), (.0046, 0)][::-1], "laiton", 10, (sx * (w / 2 - .012), sy * (h / 2 - .012), g(sx * (w / 2 - .012), sy * (h / 2 - .012)))) for sx, sy in ((-1, 1), (1, 1), (-1, -1))]; P.append(Piece(nom, poser(o, M=M(x, z)), son="papier", contact=("ecole_mur_cour",)))
    return P


@objet((-.01, .10, .95), (.10, .90, 2.10), (1.7, 1.1, 1.5), (0, .52, 1.52), (1.5, 1.4, 2.2), angle=36, expo=.4)
def outils_tableau():
    """Wooden ruler, set square and compass, on three nails beside the board."""
    m = "bois_pupitre"; o = []; G = lambda y, z, a: Matrix(((0, 0, 1, .006), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1))) @ Rz_(a); clou = lambda y, z: o.append(tube([(-.004, y, z), (.020, y, z), (.026, y, z + .004)], .0022, "fer_rouille", 7))
    q = [box((.044, 1.0, .009), (0, -.46, 0), m, bev=.0015)] + [box((.012 if k % 10 == 0 else .007, .0014, .0004), (.021 - (.006 if k % 10 == 0 else .0035), .03 - .0098 * k, .0046), "noir", bev=0) for k in range(100)]; o += poser(q, M=G(.20, 1.98, .012)); clou(.20, 1.995)
    T = [(-.02, .02), (-.02, -.50), (.30, -.50)]; I = [(.035, -.14), (.035, -.445), (.223, -.445)]; o += poser([plaque([arrondi(T + T[:1], .006, 3)[:-1], I], .009, .0015, m)], M=G(.36, 1.94, -.03)); clou(.345, 1.955)
    for s in (-1, 1):
        o += poser([box((.022, .50, .014), (0, -.25, .008 * s), m, bev=.003)], M=G(.76, 1.86, s * .10) @ Tr(0, 0, .010))
    o += poser([tour(arrondi([(0, -.020), (.014, -.018), (.014, .018), (0, .020)], .003, 2), "laiton", 16)], M=G(.76, 1.86, 0) @ Tr(0, 0, .012)) + poser([tour(arrondi([(0, 0), (.0055, 0), (.0055, .055), (0, .055)], .001, 1), "gros_sel", 9, (0, 0, 0), (PI / 2, 0, 0)), box((.018, .030, .018), (0, .012, 0), "laiton", bev=.003)], M=G(.76, 1.86, .10) @ Tr(0, -.51, .018)) + poser([tour([(0, -.060), (.0030, -.030), (.0030, 0), (0, 0)], "fer_rouille", 9, (0, 0, 0), (-PI / 2, 0, 0))], M=G(.76, 1.86, -.10) @ Tr(0, -.50, .002) @ Matrix.Diagonal((1, 1, 1, 1))); clou(.76, 1.89)
    return [Piece("outils_tableau", o, son="bois", contact=("ecole_mur_tableau",))]


# ------------------------------------------------------------------ pegs, smocks, satchels
PAT = (.62, 3.86, 1.18)                                        # rail of pegs on the back wall: y0, y1, height
CROCHET = lambda i: PAT[0] + .10 + (PAT[1] - PAT[0] - .20) * i / 17


@objet((LX - .20, PAT[0] - .02, .05), (LX + .005, PAT[1] + .02, 1.35), (6.6, 2.2, 1.35), (LX, 2.2, .85), (6.4, 1.0, 2.2), angle=72)
def portemanteaux():
    """Eighteen pegs at a child's height for seventeen names; the last one is worn the brightest."""
    m = "bois_bleu"; y0, y1, z = PAT; o = [box((.020, y1 - y0, .11), (LX - .0105, (y0 + y1) / 2, z), m, bev=.003, wob=.0008)]
    for i in range(18):
        y = CROCHET(i); n = "laiton" if i == 17 else "fer_laque"; X = LX - .0205; o += [tour(arrondi([(0, 0), (.015, 0), (.015, .0022), (.008, .0040), (0, .0040)], .0008, 1), n, 14, (X, y, z), (0, -PI / 2, 0)), tube(spline([(X, y, z), (X - .022, y, z - .014), (X - .046, y, z - .010), (X - .058, y, z + .012)], 4), .0042, n, 7), ellipse_boule(Vector((X - .0585, y, z + .016)), .0070, n)]
    return [Piece("portemanteaux", o, son="bois", note="dix-huit patères ; origine du crochet n à y = 0,72 + 0,179 (n - 1)")]


@objet((LX - .26, PAT[0] - .05, .20), (LX + .002, PAT[1] + .14, 1.26), (6.7, 1.3, 1.25), (LX, 2.2, .80), (6.4, 1.0, 2.0), angle=66, fond=("portemanteaux",))
def tabliers():
    """Smocks left on the pegs, pink for the girls, blue for the boys; on the last peg a small red wool coat, dry and without dust."""
    from objets_armoire import robe_pendue
    P = []; noms = []
    for i, L, mat, g in ((0, .66, "tablier_bleu", 3), (3, .60, "tablier_rose", 5), (5, .70, "tablier_bleu", 9), (8, .62, "tablier_rose", 12), (11, .68, "tablier_bleu", 14), (14, .58, "tablier_rose", 17), (17, .66, "laine_rouge", 23)):
        y = CROCHET(i); z = PAT[2]; e = .72 if i != 17 else .78; q = robe_pendue(L / e, mat, g, .36 / e if i != 17 else .42 / e, 1.0, .1 * g, False); G = Tr(LX - .078, y, z + .062 * e - .002) @ Rz_(PI / 2 + random.Random(g).uniform(-.12, .12)) @ Matrix.Diagonal((e, e * .82, e, 1)); poser(q, M=G)
        for o in q:                                                             # pressed against the wall and against the rail
            for v in o.data.vertices:
                lim = LX - .024 if v.co.z > z - .058 else LX - .006
                if v.co.x > lim - .02:
                    v.co.x = lim - .02 * math.exp(-(v.co.x - lim + .02) / .02)
            o.data.update()
        V = [v.co.copy() for o in q[:1] for v in o.data.vertices]
        for k in range(4 if i != 17 else 5):                                    # buttons down the front
            zb = z - .085 - k * .085; b = min((v for v in V if abs(v.y - y) < .022 and abs(v.z - zb) < .030), key=lambda v: v.x, default=None)
            if b is not None:
                q.append(tour(arrondi([(0, -.0012), (.0062 if i != 17 else .0085, -.0010), (.0062 if i != 17 else .0085, .0010), (.0030, .0012), (0, .0008)], .0006, 1), "corne" if i == 17 and "corne" in SIZE else "porcelaine", 12, (b.x - .0016, y, zb), (0, -PI / 2, 0)))
        q.append(tube(spline([(LX - .078, y - .024, z - .010), (LX - .070, y - .010, z - .002), (LX - .066, y, z + .001), (LX - .070, y + .010, z - .002), (LX - .078, y + .024, z - .010)], 3), .0022, "coton_file", 5)); n = "tablier_%d" % (i + 1) if i != 17 else "manteau_rouge"; noms.append(n)
        P.append(Piece(n, q, "libre", (LX - .066, y, z + .001), masse=.3 if i != 17 else .8, son="tissu", note="" if i != 17 else "patère de la dix-huitième : manteau de laine rouge d'enfant, le seul sans poussière"))
    for p in P:
        p.contact = ("portemanteaux", "ecole_mur_fond") + tuple(noms)
    return P


def cartable(graine):
    """Leather satchel, flap and two buckles, standing on its base; X width, front -Y."""
    m = "cuir_use" if graine % 2 else "cuir_harnais"; w, h, d = .34, .255, .085; f = lambda x, y, z: rbox(x, y, z, (0, .006 * np.cos(x * 9), h / 2), (w / 2, d / 2 - .010 * np.clip((z - .10) / .15, 0, 1), h / 2), .016) + .004 * bruit(x + graine, y, z, 9) + .0010 * bruit(x, y, z + graine, 40) + .010 * np.exp(-((z - .16) / .05) ** 2) * np.cos(x * 7) ** 2
    o = [solide(f, (-w / 2 - .02, -d / 2 - .02, -.012), (w / 2 + .02, d / 2 + .02, h + .015), .0075, m, 2600, "sac")]; V = []; n, k = 14, 9; cx = [(d / 2 - .006, h - .010), (.02, h + .012), (-.02, h + .013), (-d / 2 + .000, h + .002), (-d / 2 - .010, h - .035), (-d / 2 - .016, h * .62), (-d / 2 - .017, h * .42)]; S = spline([(a, b, 0) for a, b in cx], 3)
    for j, p in enumerate(S):
        for i in range(n + 1):
            x = (i / n - .5) * (w - .010); t = max(0, j / (len(S) - 1) - .8) * 5; V.append((x * (1 - .10 * t * t), p.x - .003 * noise.noise(Vector((x * 9, j * .3, graine))), p.y - .012 * t * math.cos(x / w * PI) * 1 + .002 * noise.noise(Vector((x * 7, j * .4, graine + 5)))))
    q = make("rabat", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(S) - 1) for i in range(n)], m, True); q.modifiers.new("s", "SOLIDIFY").thickness = .0032; apply(q); boxuv(q); o.append(lisser(q, 50))
    for s in (-1, 1):
        o += [box((.024, .0030, .105), (s * .095, -d / 2 - .0225, h * .40), "cuir_harnais", (.02, 0, 0), .0008), tube([(s * .095 - .015, -d / 2 - .0255, h * .33), (s * .095 + .015, -d / 2 - .0255, h * .33), (s * .095 + .015, -d / 2 - .0245, h * .33 + .022), (s * .095 - .015, -d / 2 - .0245, h * .33 + .022), (s * .095 - .015, -d / 2 - .0255, h * .33)], .0016, "laiton", 6)]
    o.append(tube(spline([(-.055, .002, h + .012), (-.050, 0, h + .030), (0, -.004, h + .040), (.050, 0, h + .030), (.055, .002, h + .012)], 5), .0062, "cuir_harnais", 8, flat=1.5)); return o


@objet((2.2, .03, -.01), (8.62, 5.9, .90), (4.72, 1.80, .78), (5.42, 2.25, .15), (4.5, 2.3, 1.7), angle=36, fond=PUP)
def cartables():
    """Three satchels: nobody went back for them."""
    P = []
    for i, (x, y, a, t) in enumerate(((2.46, .30, .4, 0), (5.42, 2.25, 3.05, 0), (8.20, 1.42, -1.62, 1))):
        G = Tr(x, y, .0015) @ Rz_(a) if not t else Tr(x, y, .0015 + .055) @ Rz_(a) @ Rx(-PI / 2 + .06) @ Tr(0, 0, -.12); P.append(Piece("cartable_%d" % (i + 1), poser(cartable(i + 1), M=G), "libre", masse=1.6, son="cuir", note="debout" if not t else "couché", contact=("ecole_sol",)))
    return P


# ------------------------------------------------------------------ on the floor
@objet((5.6, 3.0, -.02), (8.45, 5.6, .30), (8.1, 2.5, 1.35), (6.9, 4.15, .05), (7.9, 3.0, 2.0), angle=48, fond=PUP)
def gravats_classe():
    """Plaster and bits of brick under the hole in the ceiling, the dust they threw."""
    r = random.Random(61); o = []; c = Vector((6.98, 4.12)); o.append(nappe("poussiere", lambda x, y: .0004 + .020 * np.exp(-((x - c.x) / .30) ** 2 - ((y - c.y) / .24) ** 2) * (.6 + .4 * np.vectorize(lambda a, b: noise.noise(Vector((a * 9, b * 9, 2))))(x, y)) + .0028 * np.vectorize(lambda a, b: max(0, noise.noise(Vector((a * 5, b * 5, 7)))))(x, y), np.linspace(c.x - .56, c.x + .56, 76), np.linspace(c.y - .48, c.y + .48, 66), "platre_casse", lambda x, y: ((x - c.x) / .44) ** 2 + ((y - c.y) / .36) ** 2 + .75 * noise.noise(Vector((x * 6, y * 6, 1))) + .60 * noise.noise(Vector((x * 19, y * 19, 4))) + .35 * noise.noise(Vector((x * 52, y * 52, 9))) < 1))
    for i in range(74):
        a, d = r.uniform(0, 6.28), abs(r.gauss(0, .42)); x, y = c.x + math.cos(a) * d * 1.15, c.y + math.sin(a) * d; t = min(.075, r.uniform(.010, .030) * (1.9 if d < .35 and r.random() < .3 else 1)); q = gravat(t, 300 + i, "brique_creuse" if i % 9 == 4 else "platre_casse", r.uniform(.35, .6), 60 if t < .02 else 130); z = .0004 + .020 * math.exp(-((x - c.x) / .30) ** 2 - ((y - c.y) / .24) ** 2); o += poser([q], M=Tr(x, y, z + t * .33) @ Rz_(r.uniform(0, 6)) @ Rx(r.uniform(-.3, .3)))
    for i in range(4):                                                         # big slabs with the paint still on
        a = r.uniform(0, 6.28); q = plaque([[(math.cos(b) * r.uniform(.07, .13), math.sin(b) * r.uniform(.06, .11)) for b in np.linspace(0, 5.5, 8)]], .014, .002, "platre_casse"); o += poser([q], M=Tr(c.x + math.cos(a) * .26, c.y + math.sin(a) * .22, .030) @ Rz_(a) @ Rx(r.uniform(-.25, .25)) @ Ry_(r.uniform(-.2, .2)))
    return [Piece("gravats_classe", o, son="plâtre", note="on marche dessus : bruit (Bou Berrak entend)", contact=("ecole_sol",))]


@objet((.4, .1, -.01), (8.55, 6.18, .06), (4.9, 4.6, 1.2), (4.0, 5.7, .02), (4.6, 4.7, 1.9), angle=56, expo=.5)
def debris_fenetres():
    """Under the broken windows: glass, leaves blown in, pages."""
    r = random.Random(71); f = Feuillage("feuilles_sol"); v = []; p = []
    for i in range(96):
        a, b = FEN_N[r.randrange(3)] if i < 70 else FEN_S[r.randrange(2)]; x = r.uniform(a - .3, b + .3); y = LY - .12 - abs(r.gauss(0, .42)) if i < 70 else .14 + abs(r.gauss(0, .3)); t = r.uniform(.05, .085)
        if math.hypot(x - PO[0], y - PO[1]) > .4 and not (MX - .45 < x < MX + .45 and y > 4.3):
            f.feuille(Tr(x, y, .005 + r.random() * .008) @ Rz_(r.uniform(0, 6.28)) @ Rx(r.uniform(0, .32)) @ Tr(0, -t / 2, 0), r.choice((0, 0, 1, 1, 2, 3)), t, r.uniform(-.5, .3), r.uniform(-.1, .35))
    for i in range(46):
        a, b = FEN_N[(1, 2, 0, 1, 2)[i % 5]]; x, y = r.uniform(a, b), LY - .08 - abs(r.gauss(0, .26)); n = r.choice((3, 4, 4, 5)); t = r.uniform(.010, .042); a0 = r.uniform(0, 6)
        if MX - .5 < x < MX + .5 and y > 4.3:
            continue
        v += poser([plaque([[(math.cos(a0 + k * 6.28 / n) * t * r.uniform(.45, 1), math.sin(a0 + k * 6.28 / n) * t * r.uniform(.45, 1)) for k in range(n)]], .003, .0003, "verre_vitre")], M=Tr(x, y, .0022) @ Rz_(a0))
    for i, (x, y, a) in enumerate(((3.52, 5.86, .3), (4.62, 4.02, 1.9), (2.35, 2.32, 2.6), (6.92, 2.05, .9), (5.35, .32, -.4))):
        g = lambda X, Y, i=i: .0012 + .010 * max(0, math.sin(X * 11 + i)) * max(0, Y + .05) * 6; c = "cahier" if i % 2 else "blanc"; p += poser([feuille_p(c, .165, .211, f=g), feuille_p("cahier_dos" if i % 2 else "blanc", .165, .211, f=lambda X, Y: g(X, Y) - .0008, dos=True)], M=Tr(x, y, .0004) @ Rz_(a))
    return [Piece("feuilles_classe", [f.objet("feuilles")], son="feuilles", note="deux faces, découpé par l'alpha, sans ombre portée ni collision", contact=("ecole_sol",)), Piece("verre_casse_classe", v, son="verre", note="on marche dessus : bruit", contact=("ecole_sol",)), Piece("pages_classe", p, son="papier", contact=("ecole_sol",))]


# ------------------------------------------------------------------ what she left
@objet((RANGS[2] - .05, COLS[0] - .62, .55), (RANGS[2] + .60, COLS[0] + .02, 1.05), (6.40, .52, 1.22), (6.085, .665, .60), (6.5, 1.3, 1.7), angle=24, expo=.5, fond=("pupitre_7",))
def bracelet_ecole():
    """Child's bracelet, worn thin: the one missing from the wall of the cave."""
    M = POSE_A(7, 0) @ Ry_(-ANG) @ Tr(.215, .14, -.1515); R_ = .0245; P = [(R_ * math.cos(a), R_ * .92 * math.sin(a), 0) for a in np.linspace(.22, 2 * PI - .22, 44)]; rr = [.0022 + .0009 * math.sin(PI * i / 43) for i in range(44)]; o = [tube(P, rr, "argent_grave", 10, flat=1.25)] + [ellipse_boule(Vector(p), .0036, "argent_use") for p in (P[0], P[-1])]
    return [Piece("bracelet_ecole", poser(o, M=M @ Tr(0, 0, .0030)), "libre", masse=.02, son="métal", note="bracelet d'enfant, dans le casier de la place sans nom : à pendre à la cheville vide de la grotte (foret/mur_bracelets)", contact=("pupitre_7", "ardoise_vide", "abattant_7g"))]


@objet((8.05, 3.30, -.01), (8.55, 3.90, .16), (7.35, 3.1, .75), (8.32, 3.60, .05), (7.3, 3.7, 1.3), angle=24, expo=.5, fond=("portemanteaux",))
def chaussure_ecole():
    """The left shoe. The right one is in the cave under the old house."""
    q = basket(coudre); poser(q, M=Tr(8.34, 3.62, .001) @ Rz_(-1.35) @ Matrix.Diagonal((-1, 1, 1, 1)))
    for o in q:
        o.data.flip_normals()
    return [Piece("chaussure_ecole", q, "libre", masse=.16, son="caoutchouc", note="pied gauche, sous la patère de la dix-huitième ; la droite est au sous-sol (sous_sol/chaussure_enfant)", contact=("ecole_sol",))]


# ------------------------------------------------------------------ the weight under the blanket
BB = {1: 8, 2: 5, 3: 2}                                        # attitude -> desk he squats on: back, middle, front of the middle row


def bou_berrak(pose, tris=16000):
    """Bou Berrak on his desk: the fallen blanket, a dark tunic, swollen flesh of a sleeper; the eyes are only hollows."""
    import berrak as B
    from drapes import drape
    B.corps.pose = pose; x = B.tombee(pose); o = [drape("couverture", x, "couverture_berrak", SIZE["couverture_berrak"], tris, .0055)]
    f = lambda x, y, z: B.corps(x, y, z) - .004 + .010 * bruit(x, y * 1.4, z * .8, 7) + .0030 * bruit(x * 1.5, y * 1.5, z, 26); c = solide(f, (-.40, -.62, .70), (.80, .62, 1.95), .016, "tunique_berrak", 4600, "tunique"); boxuv(c); o.append(lisser(c, 80)); chair = []
    for nom, P, F_, creux in B.chair(pose):
        g = np.unique(np.concatenate([np.asarray(q) for q in F_])); inv = np.zeros(len(P), int); inv[g] = np.arange(len(g)); q = make(nom, P[g].tolist(), [inv[i].tolist() for i in F_], "peau_berrak", True)
        if creux is not None:
            q.data.materials.append(bpy.data.materials.get("noir_use") or material("noir_use"))
            for p, i in zip(q.data.polygons, F_):
                p.material_index = 1 if creux[i].min() > .55 else 0
        boxuv(q); q["uv"] = 1; alleger(q, 9000 if nom == "tete" else 800 if nom == "paupiere" else 1500 if nom[:4] == "main" else 500); lisser(q, 80); chair.append(q)
    return o + chair


def _vue_bb(k):
    M = pose_pupitre(BB[k]); return M


def _berrak(k, note):
    return [Piece("bou_berrak_%d" % k, poser(bou_berrak(k), M=_vue_bb(k)), "rechange", masse=140, son="tissu", note=note, contact=tuple("pupitre_%d" % i for i in BB.values()) + tuple("abattant_%d%s" % (i, "gd"[s]) for i, s in LIBRES_A))]


@objet((5.0, 2.0, -.005), (7.4, 4.4, 2.3), (3.75, 2.55, 1.55), (5.9, 3.1, 1.25), (4.2, 1.6, 2.4), haut=True, angle=44, fond=PUP)
def bou_berrak_1():
    return _berrak(1, "assis sur le pupitre du fond, tête basse : il dort. Première position, masquée au départ")


@objet((3.5, 2.0, -.005), (5.9, 4.4, 2.3), (2.25, 2.55, 1.55), (4.4, 3.1, 1.25), (2.7, 1.6, 2.4), haut=True, angle=44, fond=PUP)
def bou_berrak_2():
    return _berrak(2, "deuxième position : un rang plus près, la tête relevée ; les yeux sont fermés")


@objet((1.6, 2.0, -.005), (4.4, 4.4, 2.3), (.80, 2.35, 1.55), (2.85, 3.1, 1.25), (1.2, 1.5, 2.4), haut=True, angle=46, fond=PUP)
def bou_berrak_3():
    return _berrak(3, "dernière position : au premier rang, une main tendue, la bouche ouverte. S'il touche le joueur, noir et voix de Settut, puis retour devant la porte")


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
