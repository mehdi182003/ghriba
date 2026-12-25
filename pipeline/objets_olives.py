"""Everything that is carried, hung or left lying in the oil mill and its yard. Goes with objets_moulin.py, same place, same frame.

usage: objets_olives.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_olives.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_moulin import *
from mathutils.bvhtree import BVHTree
from objets_jardin import olives, panier, appuye
from objets_axxam import mesbah, TERRE

AVANT = set(ATELIER)
lieu("moulin")
z_m = lambda x, y: float(sol_m(np.array([[x]]), np.array([[y]]))[0, 0])
z_a = lambda x, y: float(sol_a(np.array([[x]]), np.array([[y]]))[0, 0])
CASES = (1.80, 3.10, 4.40, 5.78)                               # partitions of the olive bins along the west gable
XC, HC = .93, .66                                              # their front, their height


def grain(nom, x, y):
    """Relief of one of the mill's own materials, in metres."""
    if not os.path.exists(os.path.join(ROOT, "build", "relief_%s.npy" % nom)):
        getattr(textures_moulin, nom)()
    return relief(nom, x, y)


def livre(*noms):
    """Delivered pieces of the mill as one surface to lay things on."""
    o = charger("moulin", noms); t = [arbre(q) for q in o]
    for q in o:
        bpy.data.objects.remove(q)
    return t


def touche(T, p, d, sinon=None):
    """First point met from p along d, or sinon."""
    b = [h for h in (t.ray_cast(Vector(p), Vector(d)) for t in T) if h[0] is not None]
    return min(b, key=lambda h: h[3])[0] if b else sinon


def bord_doux(o, fois=6):
    """Rounds the stair-stepped border of a cut-out sheet: border points slide towards their two neighbours."""
    b = bmesh.new(); b.from_mesh(o.data); L = {v.index: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in b.verts if v.is_boundary}; b.verts.ensure_lookup_table()
    for _ in range(fois):
        n = {i: (b.verts[i].co * .4 + sum((q.co for q in W), Vector()) / len(W) * .6) for i, W in L.items() if W}
        for i, c in n.items():
            b.verts[i].co = c
    b.to_mesh(o.data); b.free(); return o


def orienter(o):
    """All faces outwards."""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o


def leger(O, part, seuil=60):
    """Lighter versions of small loose stones."""
    for q in O:
        if sum(len(f.vertices) - 2 for f in q.data.polygons) > seuil:
            amincir(q, part)
    return O


# ------------------------------------------------------------------ what the floor and the wall say
@objet((BX - 2.6, BY - 2.6, -.12), (BX + 2.6, BY + 2.6, .08), (1.2, .5, 1.7), (3.6, 1.0, -.05), (2.4, .3, 2.4), angle=46, fond=("bassin_moulin", "moulin_axe", "moulin_meule"))
def empreintes_piste():
    """The lane tells it: hooves always one way, then naked feet over them, the other way."""
    T = livre("moulin_sol"); n, m = 120, 7; V, F_, uv = [], [], []; R0, R1 = 2.53, 1.43
    for j in range(m + 1):
        r_ = R0 + (R1 - R0) * j / m
        for i in range(n + 1):
            a = 2 * PI * i / n; x, y = BX + r_ * math.cos(a), BY + r_ * math.sin(a); h = touche(T, (x, y, .5), (0, 0, -1)); V.append((x, y, (h.z if h else z_m(x, y)) + .0035))
    for j in range(m):
        for i in range(n):
            q = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i); F_.append(q); uv.append([((k % (n + 1)) / n * 6, (k // (n + 1)) / m) for k in q])
    o = lisser(maille("traces", V, F_, ["empreintes_moulin"], [0] * len(F_), uv), 180)
    return [Piece("empreintes_piste", [o], son="", note="à poser en décalque dans Unreal ; sabots dans un sens, pieds nus dans l'autre")]


@objet((-.05, 1.85, .60), (.12, 3.60, 2.45), (2.7, 2.2, 1.6), (0, 2.75, 1.50), (2.4, 3.6, 2.2), angle=48, fond=("cases_moulin", "olives_case_1", "olives_case_2"))
def comptes_murs():
    """The tally of the harvest on the plaster, a column for each family. The last one never stops."""
    T = livre("moulin_pignon_ouest"); n = 20; V, F_, uv = [], [], []; y0, z0, c = 1.92, .80, 1.6
    for j in range(n + 1):
        for i in range(n + 1):
            y, z = y0 + c * i / n, z0 + c * j / n; h = touche(T, (.40, y, z), (-1, 0, 0)); V.append(((h.x if h else .02) + .0030, y, z)); uv.append((i / n, j / n))
    F_ = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    return [Piece("comptes_murs", [lisser(maille("comptes", V, F_, ["comptes_moulin"], [0] * len(F_), [[uv[k] for k in f] for f in F_]), 180)], son="", note="à poser en décalque dans Unreal")]


# ------------------------------------------------------------------ olive bins
SIGNES = ([[(-.03, .03), (0, -.03), (.03, .03), (-.03, .03)]], [[(0, -.035), (0, .035)], [(-.03, -.012), (.03, -.012)], [(-.02, .015), (.02, .015)]], [[(.034 * math.cos(t) * (1 - .1 * t), .034 * math.sin(t) * (1 - .1 * t)) for t in np.linspace(0, 9, 30)]])


def champ_bois(L, w, ep, graine, mat="bois_gris", n=10):
    """Board on edge along Y: X is its thickness, Z its width, its middle at the origin."""
    q = ais((-L / 2, 0, 0), (L / 2, 0, 0), w, ep, graine, mat, n, .25); q.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return q


@objet((-.05, 1.65, -.10), (1.12, MY + .05, .95), (3.0, 2.0, 1.75), (.35, 3.75, .35), (2.6, 3.1, 2.4), angle=60)
def cases_moulin():
    """Three bins of old planks slipped between posts, the sign of each family burnt into the front."""
    o = []; r = random.Random(12)
    for i, y in enumerate(CASES):
        for x in (.055, XC):
            if i == 3 and x < .1:
                continue
            z = z_m(x, y); q = rondin((x, y - (.05 if i == 3 else 0), z - .05), (x + r.uniform(-.01, .01), y - (.05 if i == 3 else 0) + r.uniform(-.01, .01), z + HC + r.uniform(.04, .13)), .052, .047, 210 + i * 7 + int(x * 9), "bois_gris", 10, 20, .25, 2, coupe="bois_bout"); o.append(q)
        if i < 3:                                                               # partitions
            for k in range(3):
                q = ais((.05, y + .045 * (-1) ** k * .3, 0), (XC - .02, y + .045 * (-1) ** k * .3, 0), .205, .030, 230 + i * 5 + k, "bois_gris", 7, .3); z = .10 + k * .212; q.data.transform(Tr(0, y, z) @ Rx(PI / 2) @ Tr(0, -y, 0)); o.append(q)
    for i, (a, b) in enumerate(zip(CASES, CASES[1:])):                          # fronts
        L = b - a - .03
        for k in range(3 if i < 2 else 1):
            q = champ_bois(L, .207, .032, 250 + i * 5 + k); q.data.transform(Tr(XC + .012 * (-1) ** k * .4, (a + b) / 2 - (.02 if i == 2 else 0), .105 + k * .213 + r.uniform(-.003, .003)) @ Rx(r.uniform(-.008, .008))); o.append(q)
        if i == 2:                                                              # the two others of the third bin were taken down and lean inside the partition
            for k in range(2):
                q = champ_bois(L - .06, .207, .032, 270 + k); q.data.transform(Tr(.075 + k * .036, (a + b) / 2 - .02, .175 + k * .01) @ Ry(.10 + k * .05)); o.append(q)
        T_ = [BVHTree.FromPolygons([v.co.copy() for v in q.data.vertices], [tuple(f.vertices) for f in q.data.polygons]) for q in o[-3:]]; pose = lambda p: max([h[0].x for t in T_ for h in [t.ray_cast(Vector((XC + .2, p.y, p.z)), Vector((-1, 0, 0)), .5)] if h[0]] or [XC + .016]); c = Vector((XC + .024, (a + b) / 2 + (-.18, .05, -.22)[i], (.318, .318, .105)[i])); k = (1.65, 1.65, 1.5)[i]
        for P in SIGNES[i]:                                                     # burnt in with a hot iron
            S_ = [c + Vector((0, x * k, -y * k)) for x, y in P]; S_ = [a.lerp(b, t) for a, b in zip(S_, S_[1:]) for t in ((0, .25, .5, .75) if len(P) < 8 else (0,))] + [S_[-1]]; S_ = [Vector((pose(p), p.y, p.z)) for p in S_]; q = tube([tuple(p) for p in S_], .0052 if len(P) < 8 else .0042, "charbon_bois", 5); o.append(q)
            for v in q.data.vertices:
                v.co.x = pose(v.co) + (v.co.x - min(S_, key=lambda p: (p - v.co).length).x) * .16 + .0004
    return [Piece("cases_moulin", o, son="bois", note="une case par famille ; la troisième a perdu deux planches")]


def tas_olives(i, haut_, graine, nb, moisi=0.0):
    """Heap of olives in bin i: a surface with the relief of the fruit, whole olives on it where it is seen from close."""
    a, b = CASES[i] + .055, CASES[i + 1] - .055; x1 = XC - .030; r = random.Random(graine)
    def f(x, y):
        h = haut_(x, y) + np.vectorize(lambda u, v: .022 * noise.noise(Vector((u * 3.3, v * 3.3, graine))))(x, y); return np.maximum(h + grain("olives_tas", x, y) * .9, z_m(.4, 3.5) + .004)
    o = nappe("tas", f, lignes(.025, x1, .013), lignes(a, b, .013), "olives_tas", None, 1500); P = []; n = 0
    while len(P) < nb and n < 9000:
        n += 1; x, y = r.uniform(.10, x1 - .015), r.uniform(a + .02, b - .02)
        if r.random() < .25 + .75 * (x / x1) ** 2 and all((x - p.x) ** 2 + (y - p.y) ** 2 > .017 ** 2 for p in P):
            P.append(Vector((x, y, float(f(np.array([[x]]), np.array([[y]]))[0, 0]) + .0035)))
    return [o] + olives(P, graine, .98)


@objet((-.02, 1.80, -.08), (.98, 4.45, .85), (1.95, 2.0, 1.35), (.55, 3.0, .35), (1.7, 3.4, 1.9), angle=48, fond=("cases_moulin",))
def olives_cases():
    """The harvest of 1989, brought here when nobody comes any more: one bin full to the brim, the other nearly eaten down."""
    p1 = lambda x, y: .545 + .10 * (1 - x) - .30 * np.maximum(0, (y - 2.45)) ** 1.5 + .02; p2 = lambda x, y: .06 + .27 * np.exp(-((x - .10) / .50) ** 2 - ((y - 4.05) / .55) ** 2)
    return [Piece("olives_case_1", tas_olives(0, p1, 3, 54), son="", note="récolte de cet automne : fraîche, luisante"), Piece("olives_case_2", tas_olives(1, p2, 4, 38), son="", note="le tas a été entamé à la main")]


# ------------------------------------------------------------------ where Settut sleeps
def drape(f, X, Y, mat, ep=.004, tris=None, garde=None):
    """Cloth lying on a height field, with a thickness at its border."""
    q = nappe("drap", f, X, Y, mat, garde, tris); m = q.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = ep, 1; apply(q); return q


@objet((-.02, 4.40, -.08), (1.05, MY + .02, 1.55), (1.95, 4.05, 1.25), (.48, 5.12, .18), (1.75, 4.6, 1.7), angle=46, fond=("cases_moulin",))
def coin_settut():
    """A bed for somebody small in the third bin: a mat, a fleece worn by one body, a bundle for the head, and what the hands were doing before we came in."""
    r = random.Random(77); y0, y1 = 4.47, 5.70; g = lambda x, y: sol_m(x, y); bz_ = lambda x, y, f, k: np.vectorize(lambda a, b: noise.noise(Vector((a * f, b * f, k))))(x, y); P = []
    corps = lambda x, y: np.exp(-(((x - .50) / .20) ** 2 + ((y - 4.98) / .34) ** 2) ** 1.4)      # the hollow left by her
    bord = lambda x, y: ((x - .50) / .34) ** 2 + ((y - 4.99) / .50) ** 2 + .16 * noise.noise(Vector((x * 5, y * 5, 3)))
    na = drape(lambda x, y: g(x, y) + .008 + .006 * bz_(x, y, 4, 1), lignes(.12, .86, .09), lignes(y0 + .02, y1 - .06, .09), "alfa_tresse", .006); P.append(Piece("natte_settut", [na], son="vannerie"))
    ha = lambda x, y: float(g(np.array([[x]]), np.array([[y]]))[0, 0]) + .020 + float(.024 - .014 * corps(x, y)) * max(0, min(1, (1.02 - bord(x, y)) / .25)) ** .5 + .007 * noise.noise(Vector((x * 24, y * 24, 4)))
    pe = nappe("peau", np.vectorize(ha), lignes(.12, .88, .030), lignes(4.46, 5.54, .030), "toison_brute", lambda x, y: bord(x, y) < .93, 1000); V, F_, uv, vus = [], [], [], []; from textures_tissus import MECHES; n = 0
    while len(vus) < 1250 and n < 40000:                                         # locks: cut-out cards that rise, bend and lie on one another
        n += 1; x, y = r.uniform(.12, .88), r.uniform(4.46, 5.54); q = bord(x, y)
        if q > .97 or any((x - a) ** 2 + (y - b) ** 2 < .0132 ** 2 for a, b in vus):
            continue
        vus.append((x, y)); e = float(corps(x, y)); a = math.atan2((y - 4.99) * 1.2 + .06, (x - .50) * 1.6) + 1.2 * noise.noise(Vector((x * 6, y * 6, 2))) + r.gauss(0, .45); d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)); L = r.uniform(.040, .058); w = r.uniform(.018, .025); h = r.uniform(.014, .025) * (1 - .65 * e); col = r.randrange(MECHES); b = len(V); inc = r.gauss(0, .3); tr = r.gauss(0, .6)
        for i in range(4):
            u = i / 3; c = Vector((x, y, 0)) + d * (L * u - .012) + t * tr * .014 * u * u
            for sx in (-1, 1):
                k = c + t * sx * w * (1, 1.05, 1.0, .85)[i]; V.append((k.x, k.y, max(ha(k.x, k.y) if bord(k.x, k.y) < 1.05 else -9, float(g(np.array([[k.x]]), np.array([[k.y]]))[0, 0]) + .012) + h * (.1, .9, .8, .15)[i] + sx * inc * w * .5 * u))
        for i in range(3):
            k = b + i * 2; F_.append((k, k + 1, k + 3, k + 2)); u0, u1 = (col + .01) / MECHES, (col + .99) / MECHES; uv.append([(u0, i / 3), (u1, i / 3), (u1, (i + 1) / 3), (u0, (i + 1) / 3)])
    P.append(Piece("peau_settut", [pe, lisser(maille("meches", V, F_, ["toison_meche"], [0] * len(F_), uv), 180)], "libre", masse=2, son="tissu", note="peau de mouton creusée par un corps de la taille d'un enfant"))
    def bal(x, y, z):                                                           # bundle knotted in a cloth
        x, y, z = np.broadcast_arrays(x, y, z); a = np.arctan2(y, x); q = np.hypot(x, y); d = ellips(x, y, z, (0, 0, .078), (.150, .195, .094)); pl = np.clip((z - .06) / .10, 0, 1); d = d + .013 * np.sin(a * 9 + 3 * np.sin(a * 2)) * pl + .006 * np.sin(a * 5 + z * 40) - .004; d = sunion(d, ellips(x, y, z, (.012, 0, .168), (.036, .031, .024)), .034)
        for a0, l, h in ((.4, .120, .150), (2.2, .085, .215), (3.7, .130, .140), (5.2, .095, .190)):
            c, s_ = math.cos(a0), math.sin(a0); u = x * c + y * s_; v = -x * s_ + y * c; t = np.clip(u / l, 0, 1); d = sunion(d, np.maximum(np.maximum(np.abs(v) - .006 - .040 * t, np.abs(z - .170 - (h - .170) * t ** 1.4 - .020 * np.sin(v * 70) * t) - .0045), np.maximum(-u, u - l)) * .8, .012)
        return sinter(d + .0080 * bruit(x, y, z, 11) + .0026 * bruit(x, y, z, 30, 1), -z, .012)
    b = solide(bal, (-.18, -.21, -.004), (.18, .21, .29), .0068, "fouta_rayee", 1700, "baluchon"); boxuv(b); P.append(Piece("baluchon_settut", poser([b], (.42, 5.555, z_m(.42, 5.55) + .012), .5), "libre", masse=3, son="tissu", note="tient lieu d'oreiller ; noué à quatre coins"))
    a, h = Vector((.80, 5.52, z_m(.80, 5.52) + .004)), Vector((.60, 5.70, 1.02)); ca = rondin(a, h, .0125, .0150, 301, "bois_huile", 13, 9, .9, 5); d = (h - a).normalized(); cr = [h - d * .02, h + d * .045, h + d * .085 + Vector((.030, -.02, .004)), h + d * .085 + Vector((.080, -.05, -.020)), h + d * .045 + Vector((.105, -.065, -.030))]; P.append(Piece("canne_settut", [ca, tube(spline(cr, 5), [.0150, .0155, .0160, .0155, .0145, .0125, .011][0], "bois_huile", 9)], "libre", masse=.5, son="bois", note="la canne qu'on entend cogner"))
    # kettle, glass
    T = [(0, .004), (.052, .004), (.058, .001), (.066, .010), (.072, .045), (.062, .085), (.040, .104), (.038, .108), (.041, .110), (.0405, .1115), (.030, .117), (.010, .124), (.006, .130), (.0085, .138), (.0055, .143), (0, .144)]; th = [tour(arrondi(T, .003, 2), "email_bleu", 26), tube(spline([(.058, 0, .040), (.086, 0, .062), (.098, 0, .092), (.112, 0, .101)], 4), [.0125, .0118, .0110, .0100, .0092, .0086, .0080, .0076, .0074, .0072, .0070, .0070, .0070][:13], "email_bleu", 9), tube(spline([(-.050, 0, .094), (-.078, 0, .108), (-.096, 0, .080), (-.090, 0, .045), (-.066, 0, .028)], 4), .0045, "email_bleu", 7, flat=1.5)]
    x, y = .800, 4.612; P.append(Piece("theiere_settut", poser(th, (x, y, z_m(x, y) + .014), 2.6), "libre", masse=.5, son="métal", note="encore tiède ?")); v = tour([(0, .0035), (.018, .0035), (.0205, 0), (.0225, .001), (.0265, .072), (.0256, .0725), (.0215, .006), (0, .0065)], "versant", 20); P.append(Piece("verre_settut", poser([v, tour([(0, .024), (.0228, .024)], "the", 18)], (.738, 4.516, z_m(.738, 4.516) + .014)), "libre", masse=.08, son="verre"))
    # candle ends stuck on the front board
    C = []
    for i, (yb, hb) in enumerate(((4.88, .050), (5.08, .024))):
        q = bougie(hb, .0140, 330 + i, 5, .5); boxuv(q[0]); q[0]["uv"] = 1; amincir(q[0], 700 / 5600); C += poser(q, (XC + .004, yb, .2075))
    P.append(Piece("bougies_settut", C, son="cire", note="collées sur la planche ; mèches au sommet"))
    pl = plaque([[(-.052, -.071), (.018, -.064), (.061, -.078), (.074, .010), (.052, .022), (.020, .104), (-.004, .092), (-.031, .040), (-.066, .031)]], .0030, .0004, "miroir_pique"); P.append(Piece("miroir_settut", poser([pl], M=Tr(.070, 5.02, .358) @ Rz(.10) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Rx(-.20)), "libre", masse=.1, son="verre", note="éclat de miroir calé dans la planche, tourné vers la porte : elle voit entrer sans bouger"))
    # what she weaves
    an = natte(.0, .150, .017, 350, "scourtin_cheveux", True, True, 34, 0.0); M = Tr(.56, 4.80, z_m(.56, 4.80) + .040) @ Rx(.03) @ Ry(-.05); H = []
    for i in range(12):                                                         # loose hair waiting at the edge
        a = 1.1 + r.gauss(0, .20); L = r.uniform(.12, .27); Q = [Vector((.135 * math.cos(a), .135 * math.sin(a), .012))]; e = a + r.uniform(-.3, .3)
        for k in range(5):
            e += r.gauss(0, .30); Q.append(Q[-1] + Vector((math.cos(e), math.sin(e), 0)) * L / 5 + Vector((0, 0, -.0012)))
        H.append(tube(spline([tuple(q) for q in Q], 2), [.0030 * (1 - .75 * k / 10) for k in range(11)], "cheveux_feutres", 4, flat=1.8))
    P.append(Piece("ouvrage_settut", poser([an] + H, M=M), "libre", masse=.3, son="", note="un scourtin commencé, en cheveux : le même travail que celui du pressoir")); return P


# ------------------------------------------------------------------ jars, fire
def jarre_huile(H, R_, tex, seed, seg=34, plein=.0):
    """Oil jar as high as a child: narrow foot, broad shoulder, thick lip, two lugs; the potter's joints still show as faint waves."""
    e = .017; pr = [(0, .008), (R_ * .42, .008), (R_ * .45, 0), (R_ * .50, .008), (R_ * .78, H * .24), (R_, H * .56), (R_ * .93, H * .74), (R_ * .62, H * .885), (R_ * .50, H * .925), (R_ * .50, H * .955), (R_ * .61, H * .985), (R_ * .60, H), (R_ * .54, H * .995), (R_ * .44, H * .950), (R_ * .44, H * .92), (R_ * .56, H * .872), (R_ * .93 - e, H * .72), (R_ - e, H * .55), (R_ * .74, H * .25), (R_ * .3, .030), (0, .028)]
    ra = [0, .002, .004, .008, .16, .15, .10, .04, .02, .012, .008, .008, .008, .02, .02, .04, .1, .15, .16, .02, 0]; o = [poterie(pr, ra, tex, H, 2.0, -.05, 1.0, seg, seed, .008, 1)]
    for v in o[0].data.vertices:
        z = v.co.z / H; q = 1 + .006 * math.sin(z * 34 + seed) * (.12 < z < .84); v.co.x *= q; v.co.y *= q
    for q in (-1, 1):
        o.append(anse([(q * R_ * .52, 0, H * .905), (q * R_ * .80, 0, H * .925), (q * R_ * 1.04, 0, H * .865), (q * R_ * 1.02, 0, H * .78), (q * R_ * .90, 0, H * .70)], .0165, tex, H, -.05, 1.0, 2.0))
    if plein:
        r_ = np.interp(plein, [.25, .55, .72, .87], [.74, 1, .93, .56]) * R_ - e; o.append(tour([(0, H * plein), (r_, H * plein)], "huile_rance", 24))
    return o


def casser(o, c, t, graine):
    """Knocks a hole with broken edges into a pot, and gives back the piece that fell."""
    k = gravat(t, graine, "terre_cuite", .9, 120); boxuv(k); k.data.transform(Tr(c)); souder(o, 2e-5); q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q)
    for x, op in ((o, "DIFFERENCE"), (q, "INTERSECT")):
        b = x.modifiers.new("b", "BOOLEAN"); b.object = k; b.operation = op; b.solver = "EXACT"; b.use_hole_tolerant = True; apply(x)
    bpy.data.objects.remove(k); return q


@objet((5.40, 4.72, -.45), (8.30, MY + .06, 1.36), (5.4, 3.6, 1.65), (6.85, 5.4, .50), (7.6, 3.7, 2.4), angle=50)
def jarres_huile():
    """Four oil jars along the cool wall. One is sunk to the shoulder in the floor, one is stopped with a board and a stone, one gave way long ago and its oil went into the ground."""
    P = []; L = ((5.86, 5.36, 1.06, .335, "terre_cuite", 1.0, .62), (6.60, 5.40, .98, .320, "poterie_jarre", 2.2, 0), (7.86, 5.38, 1.02, .325, "terre_cuite", 3.1, 0), (7.22, 5.44, .92, .300, "poterie_jarre", 4.6, .80))
    for i, (x, y, H, R_, tex, sd, pl) in enumerate(L):
        z = z_m(x, y) - (.40 if i == 3 else .022); o = jarre_huile(H, R_, tex, sd, 30, pl); M = Tr(x, y, z) @ Rz((.3, 1.2, 2.2, .7)[i]) @ Rx((.012, -.015, .030, 0)[i])
        if i == 2:
            ec = casser(o[0], Vector((-.20, .235, H * .50)), .190, 71); print('   jarre', len(o[0].data.polygons), len(ec.data.polygons)); W = [ec.data.vertices[k].co for k in range(len(ec.data.vertices))]
            if W:
                c = sum(W, Vector()) / len(W); ec.data.transform(Tr(-c)); n = Vector((c.x, c.y, 0)).normalized(); K = n.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4(); ec.data.transform(K); b = min(v.co.z for v in ec.data.vertices); ec.data.transform(Tr(7.56, 5.04, z_m(7.56, 5.04) - b - .004) @ Rz(1.1)); P.append(Piece("tesson_jarre", [ec], "libre", masse=1.4, **TERRE))
        P.append(Piece("jarre_huile_%d" % (i + 1), poser(o, M=M), masse=48, son="terre cuite", note=("pleine aux deux tiers", "bouchée d'une planche et d'une pierre", "éventrée : la terre a bu l'huile", "enterrée jusqu'à l'épaule, pour garder l'huile au frais")[i]))
    x, y, H, R_ = L[1][:4]; z = z_m(x, y) - .022 + H; d = tour(arrondi([(0, .004), (.205, .004), (.210, .009), (.209, .026), (.203, .030), (0, .030)], .003, 1), "bois_huile", 24); boxuv(d); d["uv"] = 1; P.append(Piece("couvercle_jarre", poser([d] + poser([bloc(.075, 73, .6, 110)], (.02, -.01, .062)), (x, y, z - .003), .4), "libre", masse=3, son="bois"))
    fl = lambda a, b: sol_m(a, b) + .0045 - .030 * np.clip(np.vectorize(lambda u, v: ((u - 7.72) / .30) ** 2 + ((v - 5.10) / .33) ** 2 + .45 * noise.noise(Vector((u * 5, v * 5, 2))) + .16 * noise.noise(Vector((u * 14, v * 14, 5))))(a, b) - .85, 0, 1); q = nappe("tache", fl, lignes(7.34, 8.12, .030), lignes(4.70, 5.50, .030), "huile_rance", lambda a, b: float(fl(np.array([[a]]), np.array([[b]]))[0, 0]) > z_m(a, b) - .012); P.append(Piece("tache_huile", [q], son="", note="terre grasse sous la jarre éventrée")); return P


XF, YF = 8.98, 5.18


@objet((8.35, 4.52, -.12), (MX + .04, MY + .04, 1.15), (7.25, 3.95, 1.70), (8.98, 5.15, .42), (7.6, 5.3, 2.2), angle=38)
def foyer_moulin():
    """Where the water was heated to wash the paste: a horseshoe of stones and clay, a copper cauldron black outside and green inside, the poker left in the ash."""
    a0 = math.atan2(-.62, -.78); zf = z_m(XF, YF)
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); X, Y = x - XF, y - YF; q = np.hypot(X, Y); a = np.arctan2(Y, X); r_ = .425 + .012 * np.sin(a * 3 + 1); d = np.sqrt(np.maximum(np.abs(q - r_) - .062, 0) ** 2 + np.maximum(np.abs(z - zf - .19) - .205, 0) ** 2) - .040; da = np.abs((a - a0 + PI) % (2 * PI) - PI) * .43; d = scut(d, np.maximum(da - .165 - .02 * np.sin(z * 14), z - zf - .315), .03); e = np.cos(a * 8 + 1.7 * np.sin(z * 9)) * np.cos((z - zf) * 24); d = d - .010 * e * (q > .43)
        for k in range(3):                                                      # three knobs that carry the pot
            b = a0 + PI / 3 + k * PI * 2 / 3; d = sunion(d, ellips(X, Y, z, (.40 * math.cos(b), .40 * math.sin(b), zf + .430), (.058, .058, .040)), .02)
        return d + .0090 * bruit(x, y, z, 7) + .0036 * bruit(x, y, z, 22, 1)
    fo = solide(f, (XF - .56, YF - .56, zf - .06), (XF + .56, YF + .56, zf + .50), .0165, "argile_ikufan", 2300, "foyer"); boxuv(fo); me = fo.data; me.materials.append(material("charbon_bois"))
    for p in me.polygons:
        d = math.hypot(p.center.x - XF, p.center.y - YF); p.material_index = 1 if d < .405 and (p.normal.x * (XF - p.center.x) + p.normal.y * (YF - p.center.y)) > .15 * d else 0
    P = [Piece("foyer_moulin", [fo], son="pierre")]; ux, uy = math.cos(a0), math.sin(a0)
    def ce(x, y):                                                               # ash: a mound inside, a tongue out of the mouth that thins into the floor
        X_, Y_ = x - XF, y - YF; u = X_ * ux + Y_ * uy; v = -X_ * uy + Y_ * ux; q = np.hypot(X_, Y_); n1 = np.vectorize(lambda a, b: noise.noise(Vector((a * 9, b * 9, 1))) + .5 * noise.noise(Vector((a * 21, b * 21, 6))))(x, y); m = np.maximum(.40 - q, np.minimum(.17 + .035 * n1 - np.abs(v), .64 + .06 * n1 - u) * (u > 0)); return zf + np.clip(m * .55, -.03, .058) + .010 * n1 * np.clip(m * 14, 0, 1) + .030 * np.exp(-q ** 2 / .05) - .004
    X, Y = lignes(XF - .66, XF + .40, .032), lignes(YF - .58, YF + .40, .032); o = [nappe("cendre", ce, X, Y, "cendre_fine", lambda x, y: float(ce(np.array([[x]]), np.array([[y]]))[0, 0]) > z_m(x, y) - .022 and (math.hypot(x - XF, y - YF) < .39 or (x - XF) * ux + (y - YF) * uy > 0), 900)]
    for i, (a, l) in enumerate(((a0 + .10, .52), (a0 - .22, .44), (a0 + 2.6, .22))):
        c, s_ = math.cos(a), math.sin(a); q = rondin((XF + .02 * c, YF + .02 * s_, zf + .115), (XF + l * c, YF + l * s_, zf + .095 + .01 * i), .032, .027, 360 + i, "charbon_bois" if i == 2 else "bois_gris", 7, 9, .5, 1); me = q.data
        if i < 2:
            me.materials.append(material("charbon_bois"))
            for p in me.polygons:
                p.material_index = int(math.hypot(p.center.x - XF, p.center.y - YF) < l * .62)
        o.append(q)
    P.append(Piece("foyer_moulin_cendre", o, son="bois", note="on l'a rallumé il y a peu : braise_vive à poser au centre si l'histoire le demande"))
    R_ = .385; pr = [(0, 0), (.10, .004), (.24, .045), (.345, .140), (.380, .260), (.372, .350), (.378, .385), (.400, .394), (.402, .400), (.396, .404), (.374, .398), (.365, .350), (.373, .260), (.338, .143), (.235, .051), (.10, .011), (0, .007)]; c = lathe(arrondi(pr, [0, .1, .1, .1, .1, .04, .02, .004, .002, .004, .01, .04, .1, .1, .1, .1, 0], 2), "cuivre", 40, name="chaudron", wob=.004, seed=2.0); boxuv(c); c["uv"] = 1; c.data.materials.append(material("charbon_bois"))
    for p in c.data.polygons:                                                   # soot up to the shoulder, outside only
        q = math.hypot(p.center.x, p.center.y); dehors_ = p.normal.x * p.center.x + p.normal.y * p.center.y - .3 * p.normal.z > .02 * q; p.material_index = int(dehors_ and p.center.z < .215)
    ch = [c, tour([(0, .150), (.341, .150)], "eau_noire", 30)]
    for s in (-1, 1):
        y = s * .392; ch.append(plaque([rrect(.085, .070, .014, 2)], .0055, .0010, "cuivre")); ch[-1].data.transform(Tr(0, y + s * .004, .330) @ Rx(PI / 2)); ch.append(tube(spline([(-.055, y + s * .004, .335), (-.060, y + s * .030, .325), (-.052, y + s * .040, .262), (0, y + s * .042, .236), (.052, y + s * .040, .262), (.060, y + s * .030, .325), (.055, y + s * .004, .335)], 3), .0078, "fer_rouille", 8))
        for x in (-.028, .028):
            ch.append(tour([(0, .0055), (.004, .0045), (.0075, .001), (.0076, 0)], "cuivre", 8, (x, y + s * .007, .350), (-s * PI / 2, 0, 0)))
    P.append(Piece("chaudron_moulin", poser(ch, (XF, YF, zf + .292), .9), "libre", masse=14, son="métal", note="eau noire et froide au fond"))
    a, b = Vector((XF - .30, YF - .24, zf + .10)), Vector((XF - .80 + .22, YF - .10, zf + .02)); a, b = Vector((8.40, 4.72, z_m(8.40, 4.72) + .010)), Vector((8.86, 5.02, zf + .115)); P.append(Piece("tisonnier_moulin", [tube([tuple(a), tuple(a.lerp(b, .5) + Vector((0, 0, .004))), tuple(b)], .0068, "fer_rouille", 7), tube([tuple(a + Vector((.024 * math.cos(t), 0, .024 + .024 * math.sin(t)))) for t in np.linspace(-1.57, 3.6, 12)], .0060, "fer_rouille", 6)], "libre", masse=1.1, son="métal")); return P


# ------------------------------------------------------------------ bench, measures, steelyard
XE0, XE1, ZE = 5.35, 7.00, .80


def mesure(R_, H, graine):
    """Tin measure: rolled lip, two beads, a soldered strap."""
    c = tour(arrondi([(0, .003), (R_ * .97, .003), (R_ * .985, 0), (R_, .002), (R_, H * .16), (R_ + .003, H * .19), (R_, H * .22), (R_, H * .80), (R_ + .003, H * .83), (R_, H * .86), (R_ + .001, H - .004), (R_ + .004, H - .002), (R_ + .001, H + .001), (R_ - .002, H - .004), (R_ - .002, .006), (0, .006)], .0012, 1), "zinc_galva", 20); g = random.Random(graine); a0 = g.uniform(0, 6)
    for v in c.data.vertices:                                                   # dented
        a = math.atan2(v.co.y, v.co.x); q = 1 - .045 * math.exp(-((a - a0 + PI) % (2 * PI) - PI) ** 2 / .09 - ((v.co.z / H - .55) / .22) ** 2) + .012 * math.sin(2 * a + a0); v.co.x *= q; v.co.y *= q
    h = tube(spline([(R_ - .001, 0, H * .84), (R_ + H * .20, 0, H * .86), (R_ + H * .30, 0, H * .62), (R_ + H * .20, 0, H * .34), (R_ - .001, 0, H * .26)], 4), .0030, "zinc_galva", 6, flat=3.0); return [c, h]


@objet((XE0 - .08, -.02, -.10), (XE1 + .08, .62, 1.22), (5.35, 2.0, 1.60), (6.18, .24, .78), (7.0, 1.9, 2.1), angle=40)
def etabli_moulin():
    """Bench along the wall of the door: tin measures from the biggest to the half litre, funnel, ladle, the little lamp, a brush of esparto for the last drop."""
    o = []; b = lambda *q: ais(*q)
    for i, (y, w) in enumerate(((.145, .205), (.358, .200))):
        o.append(ais((XE0, y, ZE - .022), (XE1, y + .006, ZE - .020), w, .042, 380 + i, "bois_huile", 12, .25))
    for x in (XE0 + .14, XE1 - .16):
        for y, s in ((.075, -1), (.42, 1)):
            z = z_m(x, y); o.append(rondin((x + (.03 if x > 6 else -.03), y + s * .018, z - .02), (x, y, ZE - .042), .034, .031, int(x * 70 + y * 9), "bois_huile", 6, 10, .3, 1))
        o.append(ais((x, .05, ZE - .075), (x, .45, ZE - .075), .070, .045, 390 + int(x), "bois_huile", 4, .1)); o.append(rondin((x + .02, .06, .20), (x + .018, .43, .205), .017, .016, 395 + int(x), "bois_huile", 4, 8, .2, 0))
    P = [Piece("etabli_moulin", o, son="bois")]; z = ZE + .0015
    for i, (x, y, R_, H, a) in enumerate(((5.56, .20, .088, .235, 2.5), (5.79, .25, .066, .170, 3.5), (5.97, .22, .050, .128, 1.1), (6.12, .30, .038, .098, 4.2))):
        P.append(Piece("mesure_%d" % (i + 1), poser(mesure(R_, H, i + 1), (x, y, z), a), "libre", masse=(.6, .35, .2, .12)[i], son="métal", note=("cinq litres", "deux litres", "un litre", "demi-litre")[i]))
    e = tour(arrondi([(.0105, .000), (.0125, .000), (.0150, .070), (.096, .155), (.098, .172), (.101, .174), (.098, .177), (.094, .172), (.092, .157), (.0130, .072), (.0105, .002)], .002, 1), "zinc_galva", 28); K = Tr(6.36, .245, z + .0975) @ Rz(2.2) @ Rx(-PI / 2 + math.atan2(.0860, .160)) @ Tr(0, 0, -.172); e.data.transform(K); e.data.transform(Tr(0, 0, z - min(v.co.z for v in e.data.vertices))); P.append(Piece("entonnoir_moulin", [e], "libre", masse=.3, son="métal"))
    lo = [solide(lambda x, y, d: sunion(scut(ellips(x, y, d, (0, 0, .024), (.046, .041, .026)), ellips(x, y, d, (0, 0, .040), (.040, .035, .031)), .002), capsule(x, y, d, (.036, 0, .030), (.235, 0, .050), .0085, .0070), .010) + .0008 * bruit(x, y, d, 40), (-.05, -.045, -.004), (.245, .045, .062), .0036, "bois_huile", 700, "louche")]; P.append(Piece("louche_moulin", poser(lo, (6.52, .15, z), .35), "libre", masse=.12, son="bois", note="pour prendre l'huile sur l'eau"))
    la = mesbah(1); amincir_ = la[0]; boxuv(amincir_) if not amincir_.data.uv_layers.active else None; amincir_["uv"] = 1; la[0] = amincir(amincir_, .42); P.append(Piece("lampe_moulin", poser(la, (6.83, .22, z), 2.0), "libre", masse=.35, son="terre cuite", note="à remplir d'huile neuve : la première des lampes de la source"))
    r = random.Random(8); br = []; 
    for i in range(22):                                                         # brush
        a = r.uniform(0, 6.28); q = .011 * math.sqrt(r.random()); d = r.uniform(.012, .040); br.append(tube([(0, q * math.cos(a), q * math.sin(a)), (.05, q * math.cos(a) * 1.1, q * math.sin(a) * 1.1), (.125 + r.uniform(-.012, .012), d * math.cos(a), d * math.sin(a) * .5)], .0017, "corde_alfa", 4))
    br.append(ligature((.022, 0, 0), (1, 0, 0), .0125, 4, .0030, graine=9)); P.append(Piece("balayette_alfa", poser(br, (6.08, .11, z + .014), .25), "libre", masse=.05, son="végétal")); return P


@objet((6.75, .55, 1.25), (7.82, 1.20, 2.90), (5.85, 2.3, 1.70), (7.32, .88, 2.10), (6.0, 1.9, 2.0), angle=32, expo=.9, haut=True, fond=("moulin_charpente",))
def romaine():
    """Steelyard on the tie beam: notched arm, sliding pear of iron, two hooks. With no load the arm has fallen on the side of the weight."""
    f = "fer_rouille"; x, y, zt = 7.18, .88, 2.47; o = [ligature((x, y, 2.62), (0, 1, 0), (.150, .150), 3, .0095, graine=61)]; o.append(tube(spline([(x, y, 2.470), (x + .004, y, 2.40), (x - .003, y, 2.30), (x, y, 2.235)], 3), .0090, "corde_alfa", 7)); o.append(tube(spline([(x, y, 2.235), (x + .030, y, 2.215), (x + .034, y, 2.175), (x, y, 2.150), (x - .030, y, 2.170), (x - .022, y, 2.195)], 5), .0062, f, 8)); c = Vector((x, y, 2.135)); th = -.34; b = []; X = Vector((math.cos(th), 0, math.sin(th)))
    b.append(tube([(-.120, 0, 0), (-.03, 0, 0), (0, 0, 0), (.05, 0, 0), (.30, 0, 0), (.62, 0, 0)], [.0095, .0120, .0130, .0090, .0078, .0066], f, 4)); b.append(tour([(0, -.010), (.009, -.008), (.0125, 0), (.009, .008), (0, .010)], f, 10, (.628, 0, 0), (0, PI / 2, 0)))
    for i in range(28):
        b.append(box((.0022, .0085, .0022), (.075 + i * .0185, 0, .0066 - i * .00005), "noir", bev=0))
    for q in b:
        q.data.transform(Tr(c) @ Ry(-th) @ Tr(0, 0, 0))
    b.append(tube([tuple(c + Vector((0, .014 * math.cos(t), .010 + .016 * math.sin(t)))) for t in np.linspace(0, 6.283, 15)], .0040, f, 6)); g = c + X * -.112; cro = [g + Vector(q) for q in ((0, 0, .012), (.012, 0, .002), (.004, 0, -.016), (0, 0, -.05), (.004, 0, -.12), (.034, 0, -.155), (.030, 0, -.200), (-.006, 0, -.212), (-.034, 0, -.185), (-.030, 0, -.160))]; b.append(tube(spline([tuple(q) for q in cro], 4), .0062, f, 8)); p = c + X * .47; b.append(tube([tuple(p + Vector((0, .013 * math.cos(t), -.010 + .021 * math.sin(t)))) for t in np.linspace(0, 6.283, 15)], .0036, f, 6)); b.append(tour(arrondi([(0, -.175), (.024, -.172), (.043, -.135), (.040, -.100), (.018, -.060), (.0095, -.046), (.0095, -.032), (0, -.028)], .010, 2), f, 22, tuple(p)))
    return [Piece("romaine_attache", o, son="corde"), Piece("romaine", b, "ouvrant", tuple(c), (0, 1, 0), 14, masse=4, son="métal", note="balance ; bat autour de son anneau", contact=("romaine_attache",))]


# ------------------------------------------------------------------ sacks and baskets
def sac_debout(l, p, h, graine, ouvert=True):
    """Full sack standing up: slumped at the foot, sides pulled by the load, rolled rim or tied neck. Rests on z = 0."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); t = z / h; a = np.arctan2(y / p, x / l); k = np.interp(t, [0, .10, .35, .75, 1.0, 1.2], [.90, 1.05, 1.04, .90, .84, .84] if ouvert else [.90, 1.06, 1.05, .80, .16, .34]).astype(np.float32); s4 = (np.abs(x / l) ** 2.6 + np.abs(y / p) ** 2.6) ** (1 / 2.6); d = (s4 - k * (1 + (.030 if ouvert else .10 * np.clip(t - .55, 0, 1)) * np.sin(a * 9 + graine + z * 9) * np.clip(t * 2 - .6, 0, 1))) * min(l, p) * .85; d = np.maximum(d, z - h * (1.0 if ouvert else 1.14) - .012 * np.sin(a * 3 + graine)); d = d + .017 * bruit(x + graine, y, z * .7, 6) + .0085 * bruit(x, y + graine, z * .6, 15, 1) + .0022 * bruit(x, y, z + graine, 38)
        if ouvert:
            d = scut(d, np.maximum((s4 - k * .87) * min(l, p) * .85, h * .91 - z), .006)
        return sinter(d, -z, .035)
    o = [solide(f, (-l * 1.18, -p * 1.18, 0), (l * 1.18, p * 1.18, h * 1.18), .0110, "jute", 1300, "sac")]; boxuv(o[0])
    if ouvert:
        n = 44; R_ = [((abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6) ** (-1 / 2.6)) * .845 for a in np.linspace(0, 2 * PI, n + 1)]; q = [(l * k * math.cos(a) * (1 + .03 * math.sin(a * 9 + graine + h * 9)), p * k * math.sin(a) * (1 + .03 * math.sin(a * 9 + graine + h * 9)), h - .004 - .012 * math.sin(a * 3 + graine) * -1 + .010 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, graine)))) for a, k in zip(np.linspace(0, 2 * PI, n + 1), R_)]; o.append(tube(q, .0135, "jute", 7))
    else:
        o.append(ligature((0, 0, h * 1.0), (0, 0, 1), (l * .165, p * .165), 4, .0050, graine=graine))
    return o


@objet((7.55, .02, -.10), (MX + .02, 1.42, .92), (6.7, 2.0, 1.65), (8.62, .62, .30), (7.1, .6, 2.2), angle=42)
def sacs_moulin():
    """Three sacks of olives and two baskets by the scales. One bears the sign of the third family, the one that has no more living."""
    r = random.Random(91); P = []; x, y = 8.22, .42; z = z_m(x, y) - .004; h = .60; L_, W_ = .235, .200; o = sac_debout(L_, W_, h, 1); dome = lambda u, v: h * .915 + .030 * np.maximum(0, 1 - (u / L_) ** 2 - (v / W_) ** 2) + grain("olives_tas", u + 3, v + 3) * .8; X = lignes(-L_ * .84, L_ * .84, .014); Y = lignes(-W_ * .84, W_ * .84, .014); o.append(nappe("olives", dome, X, Y, "olives_tas", lambda u, v: abs(u / L_) ** 2.6 + abs(v / W_) ** 2.6 < .80 ** 2.6, 420)); pl = []
    for _ in range(900):
        u, v = r.uniform(-.19, .19), r.uniform(-.16, .16)
        if len(pl) < 34 and (u / L_) ** 2 + (v / W_) ** 2 < .58 and all((u - q.x) ** 2 + (v - q.y) ** 2 > .017 ** 2 for q in pl):
            pl.append(Vector((u, v, float(dome(np.array([[u]]), np.array([[v]]))[0, 0]) + .004)))
    P.append(Piece("sac_olives_1", poser(o + olives(pl, 6), (x, y, z), .25), masse=42, son="tissu", note="ouvert, plein"))
    x, y = 8.80, .36; o = sac_debout(.225, .190, .62, 2, False)
    for Q in SIGNES[2]:                                                         # its sign, in charcoal
        T = [arbre(o[0])]; S_ = []
        for a, b in Q:
            q = touche(T, (.6, a * 2.6, .36 - b * 2.6), (-1, 0, 0))
            if q:
                S_.append(tuple(q + Vector((.0012, 0, 0))))
        o.append(tube(S_, .0034, "charbon_bois", 5))
    P.append(Piece("sac_olives_2", poser(o, (x, y, z_m(x, y) - .004), 2.3), masse=45, son="tissu", note="noué ; marqué du signe de la troisième famille, tourné vers la salle")); P.append(Piece("sac_olives_3", poser(sac(.74, .44, .32, 7), (9.18, .98, z_m(9.18, .98) - .003), 1.75), masse=30, son="tissu", note="couché contre le pignon"))
    x, y = 7.86, 1.02; k = panier(.150, .205, .27, 5); P.append(Piece("panier_moulin_1", poser(k, (x, y, z_m(x, y) - .002), .7), "libre", masse=1, son="vannerie", note="vide")); k = panier(.140, .192, .25, 6); k[0].data.materials[0] = material("tresse_huile"); P.append(Piece("panier_moulin_2", poser(k, M=Tr(8.42, 1.10, z_m(8.42, 1.10) + .183) @ Rz(.5) @ Ry(PI / 2 - .15) @ Tr(0, 0, -.06)), "libre", masse=1, son="vannerie", note="renversé")); return P


# ------------------------------------------------------------------ harness
@objet((-.08, .10, .55), (.42, 1.62, 1.95), (1.75, 1.85, 1.55), (.06, .86, 1.24), (1.6, .5, 2.1), angle=44)
def harnais_moulin():
    """On three pegs: the padded collar with its wooden hames, the traces, and two leather blindfolds for walking in circles. The second is far too small for a mule."""
    T = livre("moulin_pignon_ouest"); mur = lambda y, z: (touche(T, (.40, y, z), (-1, 0, 0), Vector((.02, y, z)))).x; o = []; L = []
    for i, (y, z) in enumerate(((.44, 1.72), (.98, 1.66), (1.34, 1.60))):
        x = mur(y, z); o.append(rondin((x - .06, y, z - .012), (x + .155, y + .004, z + .022), .0165, .0150, 400 + i, "bois_huile", 5, 9, .3, 1))
    y, z = .44, 1.72; x = mur(y, z - .3) + .075; n = 44; Q = []                  # collar, hung by its top
    for i in range(n + 1):
        t = 2 * PI * i / n; w = .185 * math.sin(t) * (1 - .20 * math.cos(t)); h = -.265 + .285 * math.cos(t); Q.append((x + .012 * math.cos(t * 2), y + w, z + h))
    cu = tube(Q, [.050 + .014 * (1 - math.cos(2 * PI * i / n)) / 2 for i in range(n + 1)], "cuir_harnais", 11)
    for v in cu.data.vertices:
        v.co += Vector((.7, 1, .8)) * .006 * noise.noise(v.co * 14)
    c = [cu]
    for s in (-1, 1):                                                           # hames
        A = [(x + .058, y + s * .026, z + .095), (x + .064, y + s * .105, z + .030), (x + .066, y + s * .205, z - .150), (x + .066, y + s * .205, z - .310), (x + .062, y + s * .115, z - .490), (x + .058, y + s * .045, z - .555)]; c.append(tube(spline(A, 4), .0165, "bois_huile", 8, flat=1.5)); c.append(tour([(0, .012), (.012, .009), (.016, 0), (.012, -.009), (0, -.012)], "fer_rouille", 9, A[0])); an = Vector((x + .086, y + s * .212, z - .225)); c.append(tube([tuple(an + Vector((.006 * math.sin(t), .024 * math.cos(t), .024 * math.sin(t) - .02))) for t in np.linspace(0, 6.283, 15)], .0042, "fer_rouille", 6))
        tr = [an + Vector((.002, 0, -.044)), an + Vector((.012, s * .012, -.20)), an + Vector((.004, s * .004, -.42)), an + Vector((-.030, s * .020, -.62)), an + Vector((-.026, s * .050, -.72))]; c.append(tube(spline([tuple(q) for q in tr], 4), .0065, "cuir_harnais", 6, flat=2.6))
    c.append(ligature((x + .060, y, z + .062), (0, 1, 0), (.024, .030), 3, .0055, "cuir_harnais", 41)); c.append(ligature((x + .056, y, z - .540), (0, 1, 0), (.026, .030), 3, .0055, "cuir_harnais", 42)); L.append(Piece("collier_mulet", c, "libre", masse=5, son="cuir", note="collier rembourré, attelles de bois"))
    for i, (k, y, z) in enumerate(((1.0, .98, 1.66), (.52, 1.34, 1.60))):       # blindfolds: a wide strip of leather thrown over its peg, thongs at both ends
        x0 = mur(y, z - .12) + .010; zp = z + .020; b = []; w = .072 * k; nv = 8
        C = spline([(x0 + .012, 0, -.235 * k), (x0 + .010, 0, -.12 * k), (x0 + .022, 0, -.030), (x0 + .045, 0, .0045), (x0 + .072, 0, -.028), (x0 + .078, 0, -.14 * k), (x0 + .066, 0, -.27 * k), (x0 + .078, 0, -.335 * k)], 5); n = len(C) - 1; V = []
        for a, c in enumerate(C):
            t = a / n; e = w * (1 - .62 * max(0, (abs(2 * t - 1) - .80) / .20) ** 1.6); T_ = (Vector(C[min(a + 1, n)]) - Vector(C[max(a - 1, 0)])).normalized(); N_ = Vector((-T_.z, 0, T_.x))
            for q in range(nv + 1):
                u = 2 * q / nv - 1; g = (.010 * u * u - .004) * k * (1 if t > .5 else .3) + .006 * k * noise.noise(Vector((u * 1.6, t * 5, i * 7))); V.append(Vector((c[0], y + u * e + .010 * k * math.sin(t * 5 + i), zp + c[2])) - N_ * g)
        q = make("bandeau", V, [(a * (nv + 1) + c, a * (nv + 1) + c + 1, (a + 1) * (nv + 1) + c + 1, (a + 1) * (nv + 1) + c) for a in range(n) for c in range(nv)], "cuir_harnais", True); uvl = q.data.uv_layers.new(name="UVMap").data; L_ = .64 * k
        for f in q.data.polygons:
            for l in f.loop_indices:
                v = q.data.loops[l].vertex_index; uvl[l].uv = ((v % (nv + 1)) / nv * 2 * w / .40, (v // (nv + 1)) / n * L_ / .40)
        q["uv"] = 1; g = q.modifiers.new("e", "SOLIDIFY"); g.thickness, g.offset = .0050, 0; apply(q); b.append(lisser(q, 50))
        for c in (1, nv - 1):                                                   # stitched along both borders
            for a in range(2, n - 1, 1):
                p, p2 = V[a * (nv + 1) + c], V[(a + 1) * (nv + 1) + c]; ex = Vector((.0030 if a / n > .55 else -.0030, 0, .003 if .4 < a / n < .55 else 0)); b.append(tube([tuple(p.lerp(p2, .15) + ex), tuple(p.lerp(p2, .75) + ex)], .0011, "corde_alfa", 3)); boxuv(b[-1])
        for a, s_, lg in ((0, -1, .17), (n, 1, .24)):
            m = V[a * (nv + 1) + nv // 2]; Q = [m + Vector((0, 0, .02 * k)), m + Vector((.002, .004, -.02 * k)), m + Vector((.004 * s_, .012 * k, -lg * .5 * k)), m + Vector((.010 * max(s_, 0), -.010 * k, -lg * k))]; b.append(tube(spline([tuple(q) for q in Q], 4), .0050 * (.5 + .5 * k), "cuir_harnais", 6, flat=2.4)); b.append(ligature(tuple(m + Vector((0, .001, -.012 * k))), (0, 0, 1), (.0105 * (.5 + .5 * k), .013 * (.5 + .5 * k)), 3, .0026, "cuir_harnais", 44 + a))
        L.append(Piece("bandeau_mulet_%d" % (i + 1), b, "libre", masse=.4 * k, son="cuir", note=("bandeau du mulet, pour qu'il tourne sans vertige", "le même, trop petit pour un mulet")[i]))
    return [Piece("chevilles_harnais", o, son="bois")] + L


# ------------------------------------------------------------------ what fell from the roof
@objet((7.02, .95, -.10), (8.45, 2.36, .30), (6.3, .6, 1.35), (7.75, 1.62, .02), (6.9, 2.3, 1.8), angle=34)
def debris_toit():
    """Under the hole: tiles, reeds and crumbs of the bed, washed by eleven winters."""
    r = random.Random(15); o = []; T = SIZE["tuile_canal"]
    for i in range(9):
        x, y = 7.76 + r.gauss(0, .26), 1.60 + r.gauss(0, .22); x, y = min(max(x, 7.24), 8.24), min(max(y, 1.16), 2.02); L = r.choice((.42, .24, .17, .13)); n, m = 9, 4; R_ = .090; V = []; ph = r.uniform(.6, 1.0) * PI; j0 = r.random()
        for a in range(m + 1):
            for b in range(n + 1):
                t = PI / 2 + ph * (b / n - .5); s_ = -L / 2 + L * a / m; s_ += ((.050 * noise.noise(Vector((b * .55, i * 3.1, a))) + .016 * noise.noise(Vector((b * 1.7, i * 5.1, a)))) * (a in (0, m)) if L < .4 else 0); V.append((s_, math.cos(t) * R_, math.sin(t) * R_ * .9))
        q = maille("tuile", V, [(a * (n + 1) + b, a * (n + 1) + b + 1, (a + 1) * (n + 1) + b + 1, (a + 1) * (n + 1) + b) for a in range(m) for b in range(n)], ["tuile_canal"], [0] * (m * n), [[((k % (n + 1)) / n * .27 / T + j0, V[k][0] / T + j0) for k in (a * (n + 1) + b, a * (n + 1) + b + 1, (a + 1) * (n + 1) + b + 1, (a + 1) * (n + 1) + b)] for a in range(m) for b in range(n)]); g = q.modifiers.new("e", "SOLIDIFY"); g.thickness, g.offset = .012, 0; apply(q); lisser(q, 45); envers = r.random() < .4; q.data.transform(Rz(r.uniform(0, 6.28)) @ Rx((PI if envers else 0) + r.gauss(0, .14)) @ Ry(r.gauss(0, .07))); zb = min(v.co.z for v in q.data.vertices); q.data.transform(Tr(x, y, z_m(x, y) - zb - .007)); o.append(q)
    for i in range(16):
        x, y = 7.74 + r.gauss(0, .24), 1.62 + r.gauss(0, .20); a = r.gauss(1.4, .7); L = r.uniform(.12, .46); c, s_ = math.cos(a) * L / 2, math.sin(a) * L / 2; h = r.uniform(.008, .035); o.append(tube([(x - c, y - s_, z_m(x - c, y - s_) + .008), (x, y, z_m(x, y) + h), (x + c, y + s_, z_m(x + c, y + s_) + r.uniform(.007, .06))], .0065, "roseaux_fumes", 5))
    for i in range(26):
        x, y = 7.74 + r.gauss(0, .26), 1.60 + r.gauss(0, .22); t = r.uniform(.012, .045); o += poser([gravat(t, 1800 + i, "argile_ikufan", .6, 34)], (x, y, z_m(x, y) + t * .2), r.random() * 6)
    return [Piece("debris_toit", o, son="gravats", note="sous le trou du toit : la lune y tombe")]


# ------------------------------------------------------------------ the yard
@objet((5.9, -4.95, -.65), (9.6, -1.35, .95), (4.7, -5.4, 1.65), (7.75, -3.0, .10), (4.2, -2.6, 2.6), angle=44, fond=("facade_moulin_porte", "moulin_aire"))
def tas_grignons():
    """Heap of pressed stones and skins, kept for the fire: slumped, crusted by rain, dug into on one side."""
    cx, cy = 7.75, -3.05
    def f(x, y):
        n1 = np.vectorize(lambda a, b: noise.noise(Vector((a * 1.1, b * 1.1, 4))) * .26 + noise.noise(Vector((a * 3.2, b * 3.2, 8))) * .07)(x, y); q = np.hypot((x - cx) / 1.38, (y - cy) / 1.20) - n1 * .55; h = .86 * np.clip(1 - np.sqrt(q * q + .012), 0, 1) ** 1.05 + .06 * np.clip(1.10 - q, 0, .1) / .1 - .05; e = np.exp(-(((x - cx + .85) / .42) ** 2 + ((y - cy + .75) / .48) ** 2) ** 2); h = h - e * np.clip(h, 0, 1) * .80; return sol_a(x, y) + np.where(q < 1.10, h + .030 * n1 + grain("grignons", x, y) * 1.6, -.05)
    o = nappe("tas", f, lignes(cx - 1.65, cx + 1.65, .030), lignes(cy - 1.55, cy + 1.55, .030), "grignons", lambda x, y: float(f(np.array([[x]]), np.array([[y]]))[0, 0]) > z_a(x, y) - .035, 2600); r = random.Random(17); o = [o]
    for i in range(15):                                                         # broken cakes as they came out of the mats
        a, q = r.uniform(3.2, 6.0), r.uniform(.45, 1.28); x, y = cx + 1.38 * q * math.cos(a), cy + 1.20 * q * math.sin(a); t = r.uniform(.05, .15); o += poser([gravat(t, 1900 + i, "grignons", .32, 70)], M=Tr(x, y, max(float(f(np.array([[x]]), np.array([[y]]))[0, 0]), z_a(x, y)) + t * .10) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.35, .35)))
    return [Piece("tas_grignons", o, son="gravier", note="on y a pris il y a peu : le foyer a servi")]


@objet((4.45, -2.05, -.30), (6.35, -.40, 1.45), (4.0, -4.2, 1.55), (5.45, -.9, .55), (3.0, -2.6, 2.6), angle=34, haut=False, fond=("facade_moulin_porte", "moulin_aire"))
def vieille_meule():
    """The stone that served before: worn thin, cracked from eye to rim, stood against the wall. Its broken quarter lies in front."""
    k = .91; r = random.Random(3); q = meule_debout(); o = [q[0]]
    for x in q[1:]:
        bpy.data.objects.remove(x)
    me = o[0].data
    for v in me.vertices:
        v.co.x *= .62; a = math.atan2(v.co.z, v.co.y); e = math.hypot(v.co.y, v.co.z) / RM; f = 1 - .05 * e * max(0, noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 5)))); v.co.y *= f; v.co.z *= f
    me.calc_loop_triangles(); amincir(o[0], .50); r2 = random.Random(8); n = 9; Lg = []                                       # a piece of the rim, broken along an uneven line that stays clear of the eye
    A, B = Vector((.745, .55)), Vector((-.125, -.95)); nn = Vector((-(B - A).y, (B - A).x)).normalized(); nn = nn if nn.dot(A + B) < 0 else -nn
    for i in range(n + 1):
        t = i / n; w = r2.uniform(-.035, .035) + .10 * math.sin(t * PI); p_ = A.lerp(B, t) + nn * w; Lg.append((p_, r2.uniform(-.030, .030)))
    T_ = [(x, *(p_ + nn * (dv if x > 0 else -dv))) for x in (-.4, .4) for p_, dv in Lg]; ex = [(x, *q) for x in (-.4, .4) for q in ((.45, -1.45), (1.45, -1.0), (1.5, .60))]; ia = list(range(n + 1)) + [2 * n + 2, 2 * n + 3, 2 * n + 4]; ib = list(range(n + 1, 2 * n + 2)) + [2 * n + 5, 2 * n + 6, 2 * n + 7]; k_ = len(ia)
    coin = make("coin", T_ + ex, [tuple(reversed(ia)), tuple(ib)] + [(ia[q], ia[(q + 1) % k_], ib[(q + 1) % k_], ib[q]) for q in range(k_)], "pierre_moulin"); orienter(coin); boxuv(coin); m = o[0].copy(); m.data = me.copy(); bpy.context.scene.collection.objects.link(m)
    for x, op in ((o[0], "DIFFERENCE"), (m, "INTERSECT")):
        b = x.modifiers.new("b", "BOOLEAN"); b.object = coin; b.operation = op; b.solver = "EXACT"; b.use_hole_tolerant = True; apply(x)
    bpy.data.objects.remove(coin); x, y = 5.50, -EP - .20; R1 = RM * k; M = Tr(x, y, z_a(x, y - .05) + R1 * .985) @ Rx(-.13) @ Rz(PI / 2) @ Rx(1.25) @ Matrix.Scale(k, 4); P = [Piece("vieille_meule", poser(o, M=M), masse=480, son="pierre", note="appuyée contre le mur ; la première meule du village")]; c = sum((v.co for v in m.data.vertices), Vector()) / max(1, len(m.data.vertices)); m.data.transform(Tr(4.98, -1.52, 0) @ Rz(.8) @ Rx(.05) @ Ry(PI / 2 + .04) @ Matrix.Scale(k, 4) @ Tr(-c)); zb = min(v.co.z for v in m.data.vertices); m.data.transform(Tr(0, 0, z_a(4.98, -1.52) - zb - .035)); P.append(Piece("vieille_meule_eclat", [m], masse=60, son="pierre")); return P


@objet((4.30, -3.30, -.45), (5.72, -2.55, .45), (3.3, -5.2, 1.55), (5.02, -2.9, .02), (6.1, -4.2, 2.4), angle=30, fond=("facade_moulin_porte", "moulin_aire"))
def abreuvoir():
    """Trough cut in one stone, cracked at one end: it holds two fingers of rain. The rope of the ring does not reach it."""
    X0, Y0 = 5.02, -2.92; zs = z_a(X0, Y0)
    def f(x, y, z):
        X, Y, Z = x - X0, y - Y0, z - zs; d = rbox(X, Y, Z, (0, 0, .13), (.60, .235, .20), .035) + .010 * bruit(x, y, z, 5) + .0045 * bruit(x, y, z, 17, 1); d = scut(d, rbox(X, Y, Z, (0, 0, .30), (.50, .145, .165), .06) + .004 * bruit(x, y, z, 9, 2), .02); return scut(d, np.maximum(np.abs(X - .53 - .03 * np.sin(Z * 30) - .10 * Y) - .0045, .02 - Z), .004)
    o = solide(f, (X0 - .66, Y0 - .28, zs - .12), (X0 + .66, Y0 + .28, zs + .38), .0165, "pierre_moulin", 2300, "auge"); return [Piece("abreuvoir", [o], son="pierre"), Piece("eau_abreuvoir", [nappe("eau", lambda x, y: np.zeros_like(x) + zs + .185, lignes(X0 - .51, X0 + .515, .13), lignes(Y0 - .16, Y0 + .16, .08), "eau_mare")], son="eau", note="deux doigts d'eau de pluie")]


@objet((-1.9, -7.35, -1.1), (MX + 1.9, -5.30, .75), (3.0, -2.6, 1.6), (7.0, -6.4, .0), (4.2, -4.0, 3.0), angle=60, fond=("moulin_aire",))
def muret_moulin():
    """Dry wall that holds the yard on the side of the slope, open where the road comes in, fallen in one place."""
    o = []
    for x0, L, g, b in ((-1.60, 2.60, 21, 9), (2.90, 8.10, 22, 5.6)):
        h = lambda s, b=b: .62 + .10 * math.sin(s * 1.3 + 1) - .34 * math.exp(-((s - b) / .55) ** 2) + .36; o += murette(Matrix(((-1, 0, 0, x0 + L), (0, 0, 1, -6.42), (0, 1, 0, -.90), (0, 0, 0, 1))), L, h, g, 1300 if L < 3 else 3400, pas=.075, ep=.40, bosse=.045)
    r = random.Random(6)
    for i in range(9):
        t = r.uniform(.08, .16); x, y = 11.0 - 5.6 + r.gauss(0, .35), -6.0 + r.uniform(.0, .55); o += poser([bloc(t, 900 + i, .6, 80)], M=Tr(x, y, z_a(x, y) + t * .28) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.3, .3)))
    leger(o[2:], .55); return [Piece("muret_moulin", o, son="pierre")]


# ------------------------------------------------------------------ the mule
OS_M = "os_ancien"


def dents(d, x, a, z, y, lo, hi):
    """Six cheek teeth in a row, grooved between each other; `a` is |y|."""
    t = np.abs((x + .010) / .0275 % 1 - .5) * .0275; c = (lo + hi) / 2; q = rbox(x, a, z, (.0725, y, c), (.0825, .0105, (hi - lo) / 2), .003); return sunion(d, np.maximum(q, .0016 - t) + .0022 * np.exp(-(np.abs((x + .010) / .0275 % 1 - .25) / .10) ** 2), .003)


def crane_mulet():
    """Long skull of a mule without its jaw. X towards the muzzle, Z up; .55 long. Profile first, then eye rings, cheek arches, nose notch and teeth."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); a = np.abs(y); xs = (-.215, -.19, -.12, -.05, 0, .05, .12, .20, .245, .30, .345)
        h = np.interp(x, xs, (.018, .050, .064, .070, .066, .055, .037, .012, -.030, -.050, -.062)); b = np.interp(x, xs, (.004, -.028, -.034, -.032, -.062, -.068, -.069, -.066, -.070, -.076, -.084)); w = np.interp(x, xs, (.018, .044, .050, .050, .058, .056, .043, .030, .026, .031, .022)); c, m = (h + b) / 2, (h - b) / 2
        d = np.maximum((((a / w) ** 2.4 + (np.abs(z - c) / m) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(w, m) * .8, np.maximum(-.212 - x, x - .342))
        d = scut(d, ellips(x, a, z, (-.070, .070, .014), (.046, .032, .030)), .010); d = scut(d, ellips(x, a, z, (.004, .074, .030), (.030, .040, .028)), .006)      # temple, eye
        ring = np.hypot(np.hypot((x - .004) / 1.08, z - .030) - .034, a - .062 + .25 * (z - .03)) - .0075; d = sunion(d, ring, .009)
        d = sunion(d, capsule(x, a, z, (.150, .038, -.026), (.030, .066, -.012), .0060, .0110), .012); d = sunion(d, capsule(x, a, z, (.030, .066, -.012), (-.050, .083, -.006), .0100, .0085), .008); d = sunion(d, capsule(x, a, z, (-.050, .083, -.006), (-.122, .062, .000), .0085, .0110), .010)
        d = sunion(d, capsule(x, a, z, (-.196, 0, .052), (-.190, .034, .034), .0110, .0080), .012); d = sunion(d, ellips(x, a, z, (-.210, .017, -.008), (.019, .012, .018)), .006); d = sunion(d, capsule(x, a, z, (-.172, .036, -.018), (-.178, .038, -.064), .0080, .0050), .010); d = sunion(d, ellips(x, a, z, (-.128, .054, -.018), (.018, .014, .016)), .008)
        d = scut(d, capsule(x, a, z, (.205, .010, -.026), (.300, .012, -.040), .0145, .0150), .006); d = sunion(d, capsule(x, a, z, (.12, .009, .030), (.262, .003, -.004), .0100, .0050), .008)
        d = scut(d, capsule(x, y, z, (.02, 0, -.092), (.20, 0, -.090), .024, .016), .010); d = scut(d, capsule(x, a, z, (.105, .062, -.022), (.120, .052, -.022), .0045, .0045), .003)
        d = dents(d, x, a, z, .0375, -.092, -.058)
        for yy, xx in ((.0055, .344), (.0165, .338), (.0255, .325)):
            d = sunion(d, capsule(x, a, z, (xx - .010, yy, -.070), (xx + .004, yy, -.102), .0066, .0056), .0025)
        return d + .0011 * bruit(x, y, z, 30) + .0005 * bruit(x, y, z, 90, 1)
    o = solide(f, (-.235, -.105, -.115), (.36, .105, .085), .0046, OS_M, 2600, "crane"); boxuv(o); return o


def machoire_mulet():
    """Its jaw, in the same frame, closed."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); a = np.abs(y); r = np.maximum(np.hypot((x + .078) / .042, (z + .082) / .074) - 1, -1) * .042; yr = .062 - .10 * np.clip(-.05 - z, 0, .1) - .02 * np.clip(x + .08, 0, .1); d = np.maximum(np.abs(a - yr) - .0045 - .0035 * np.exp(-(r / .008) ** 2), r)
        d = sunion(d, capsule(x, a, z, (-.108, .058, -.018), (-.108, .084, -.018), .0085, .0085), .010); d = sunion(d, capsule(x, a, z, (-.070, .064, -.030), (-.078, .066, .024), .0085, .0050), .010)
        k = np.clip((x + .06) / .21, 0, 1); body = np.maximum(np.maximum(np.abs(a - (.053 - .021 * k)) - .0098, np.abs(z + .128 - .006 * k) - (.030 - .013 * k)), np.maximum(-.075 - x, x - .165)); d = sunion(d, body, .014)
        d = sunion(d, capsule(x, a, z, (.150, .031, -.122), (.235, .013, -.114), .0135, .0125), .014); d = sunion(d, capsule(x, a, z, (.235, .012, -.114), (.315, .014, -.108), .0125, .0130), .012); d = dents(d, x, a, z, .0335, -.122, -.0945)
        for yy, xx in ((.0050, .342), (.0150, .336), (.0230, .324)):
            d = sunion(d, capsule(x, a, z, (xx - .018, yy * .9, -.112), (xx, yy, -.1035), .0062, .0054), .0025)
        return d + .0010 * bruit(x, y, z, 30)
    o = solide(f, (-.140, -.105, -.172), (.36, .105, .045), .0046, OS_M, 1700, "machoire"); boxuv(o); return o


def os_long(a, b, r0, r1, graine, plat=1.0):
    """Leg bone between two points: heads at both ends."""
    a, b = Vector(a), Vector(b); L = (b - a).length; f = lambda x, y, z: sunion(sunion(capsule(x, y, z, (0, 0, r0), (0, 0, L - r1), min(r0, r1) * .62, min(r0, r1) * .60), ellips(x, y, z, (0, 0, r0 * .7), (r0 * 1.25, r0 * .95, r0 * .85)), r0 * .8), ellips(x, y, z, (0, 0, L - r1 * .7), (r1 * 1.30, r1 * .95, r1 * .80)), r1 * .8) + .0016 * bruit(x + graine, y, z, 26); m = max(r0, r1) * 1.45; o = solide(f, (-m, -m, -.01), (m, m, L + .01), max(r0, r1) * .30, OS_M, 150, "os")
    from ossements import enrouler_os; enrouler_os(o); q = (b - a).to_track_quat("Z", "X").to_matrix().to_4x4(); q.translation = a; o.data.transform(q); return o


@objet((1.95, -2.75, -.30), (4.65, -.60, 1.32), (2.7, -4.7, 1.75), (3.15, -1.60, .12), (4.9, -3.4, 2.6), angle=38, fond=("facade_moulin_porte", "moulin_aire", "abreuvoir"))
def mulet():
    """The mule of the mill, tied to its ring with the trough a neck's length too far. It has been bones for ten years, and the prints in the lane are fresh."""
    from ossements import enrouler_os; r = random.Random(58); o = []; C = lambda x, y, h=0.0: Vector((x, y, z_a(x, y) + h))
    # it lies on its left side, back to the wall, head towards the trough: +X is forward, -Y is where the legs are
    dos = spline([tuple(C(2.12, -1.10, .10)), tuple(C(2.42, -1.02, .125)), tuple(C(2.75, -1.00, .14)), tuple(C(3.08, -1.06, .135)), tuple(C(3.36, -1.20, .10))], 5); cou = spline([dos[-1], tuple(C(3.55, -1.36, .075)), tuple(C(3.70, -1.55, .060)), tuple(C(3.80, -1.76, .060))], 4)
    def vert(p, d, k, ep, lon=1.0):                                                      # vertebra: body, spine towards the back of the beast, two wings
        d = Vector(d).normalized(); h = (Vector((0, 1, 0)) - d * d.y).normalized(); w = h.cross(d); lg = .0165 * k * lon; f = lambda x, y, z: sunion(sunion(np.maximum(np.hypot(x / 1.1, y) - .021 * k * (1 - .22 * np.cos(np.clip(z / lg, -1, 1) * 1.57)), np.abs(z) - lg), capsule(x, y, z, (0, .018 * k, 0), (0, (.028 + ep) * k, -.012 * k), .0065 * k, .0050 * k), .006), np.maximum(np.maximum(np.abs(y + .004) - .0048 * k, np.abs(z + .25 * np.abs(x)) - lg * .80 + .35 * np.abs(x)), np.abs(x) - .036 * k), .012); q = solide(f, (-.06 * k, -.026 * k, -.008 - .0165 * k * lon), (.06 * k, (.040 + ep) * k, .008 + .0165 * k * lon), .0080 * k, OS_M, 74 if lon == 1 else 190, "vert"); boxuv(q); M = Matrix((w, h, d)).transposed().to_4x4(); M.translation = p; q.data.transform(M @ Rz(r.gauss(0, .06))); return q
    def dorsale(p, d, ep, aile, pente):                                         # back and loins: a flat blade standing on the body, two wings
        d = Vector(d).normalized(); h = (Vector((0, 1, 0)) - d * d.y).normalized(); w = h.cross(d); f = lambda x, y, z: sunion(sunion(np.maximum(np.hypot(x / 1.1, y) - .0195 * (1 - .20 * np.cos(np.clip(z / .020, -1, 1) * 1.57)), np.abs(z) - .020), np.maximum(np.maximum(np.abs(x) - .0052 - .003 * np.clip((y - ep + .012) / .012, 0, 1), np.abs(z + pente * y) - .0125 + .05 * np.clip(y - .03, 0, .06)), np.maximum(-y, y - ep)), .007), np.maximum(np.maximum(np.abs(y - .006) - .0050, np.abs(z + .10 * np.abs(x)) - .0110), np.abs(x) - aile), .006)
        q = solide(f, (-aile - .01, -.026, -.05), (aile + .01, ep + .008, .05), .0068, OS_M, 118, "vert"); boxuv(q); M = Matrix((w, h, d)).transposed().to_4x4(); M.translation = p; q.data.transform(M @ Rz(r.gauss(0, .05)) @ Ry(r.gauss(0, .04))); return q
    n = len(dos); ld = [0]
    for a, b in zip(dos, dos[1:]):
        ld.append(ld[-1] + math.dist(a, b))
    NV, NC = 25, 18; sur = lambda t: Vector([np.interp(t * ld[-1], ld, [q[k] for q in dos]) for k in range(3)])      # six loins, then eighteen that carry a rib
    for i in range(NV):
        t = (i + .5) / NV; reins = i < NV - NC; o.append(dorsale(sur(t), sur(min(t + .02, 1)) - sur(max(t - .02, 0)), .062 if reins else .060 + .085 * math.exp(-((t - .84) / .11) ** 2), .088 if reins else .036, 0 if reins else .30))
    lc = [0]
    for a, b in zip(cou, cou[1:]):
        lc.append(lc[-1] + math.dist(a, b))
    for i in range(7):                                                          # seven long ones to the skull
        q = [Vector([np.interp((i + .5 + e) / 7 * lc[-1], lc, [c[k] for c in cou]) for k in range(3)]) for e in (-.3, 0, .3)]; o.append(vert(q[1], q[2] - q[0], 1.62, -.013, lc[-1] / 7 * .44 / (.0165 * 1.62)))
    de = lambda *v: (lambda x: np.interp(x, (-.40, 0, .15, .40, .70, 1), v)); LARGE, FOND, TOUR, RECUL = de(.10, .19, .235, .262, .225, .125), de(.44, .30, .46, .58, .58, .42), de(1.8, 1.95, 2.2, 2.5, 2.6, 2.7), de(.16, .20, .17, .11, .055, .015)      # the cage from the last rib (0) to the first (1): half width, depth, how far it turns, how far it slopes back
    def cote(Q, k=1.0):                                                         # a real rib: a flat band with a head, not a rod
        V, F_ = [], []; m = len(Q)
        for a in range(m):
            u = a / (m - 1); T_ = (Q[min(a + 1, m - 1)] - Q[max(a - 1, 0)]).normalized(); A_ = (Vector((1, 0, 0)) - T_ * T_.x).normalized(); N_ = T_.cross(A_); w, h = k * np.interp(u, (0, .08, .3, .6, .92, 1), (.0110, .0078, .0112, .0130, .0125, .0098)), k * np.interp(u, (0, .08, .3, 1), (.0100, .0068, .0062, .0050)); V += [tuple(Q[a] + A_ * w * math.cos(g_ * PI / 3) + N_ * h * math.sin(g_ * PI / 3)) for g_ in range(6)]
        F_ = [(a * 6 + g_, a * 6 + (g_ + 1) % 6, a * 6 + 6 + (g_ + 1) % 6, a * 6 + 6 + g_) for a in range(m - 1) for g_ in range(6)] + [tuple(range(5, -1, -1)), tuple(range(m * 6 - 6, m * 6))]; q = make("cote", V, F_, OS_M, True); boxuv(q); return q
    for i in range(NC):                                                         # one side stands in the air, the other was crushed on the ground
        c = i / (NC - 1); p = sur((NV - NC + i + .5) / NV); W_, D_, T_, B_ = (float(f(c)) for f in (LARGE, FOND, TOUR, RECUL))
        for s_ in (1, -1):
            if (i, s_) in ((4, 1), (10, 1), (15, 1)):                           # fallen in front of the belly
                a = C(2.44 + i * .045, -1.74 - .012 * i, .012); g_ = r.uniform(-.5, .3); o.append(cote([a + Vector((x * math.cos(g_) - y * math.sin(g_), x * math.sin(g_) + y * math.cos(g_), z)) for x, y, z in ((0, 0, .004), (.06, -.035, .006), (.14, -.062, .010), (.23, -.066, .010), (.31, -.045, .006), (.36, -.018, .001))])); continue
            fin = .52 if (i, s_) == (7, 1) else 1; w = W_ * (1 + r.gauss(0, .025)); b = B_ + r.gauss(0, .009); Q = []      # one is broken half-way
            for k in range(10):
                u = fin * k / 9; a = u * T_; q_ = Vector((p.x - b * u ** 1.15, p.y - D_ * (1.0 if s_ > 0 else 1.10) * (1 - math.cos(a)) / (1 - math.cos(T_)), p.z + s_ * w * math.sin(a) ** .85 * (1 if s_ > 0 else .16))); q_.z = max(q_.z, z_a(q_.x, q_.y) + .006); Q.append(q_)
            o.append(cote(Q, .92 + .12 * math.sin(c * PI)))
    ba = lambda x, y, z: sunion(sunion(np.maximum(ellips(x, y, z, (.02, 0, .10), (.055, .13, .13)), np.abs(x + .5 * (z - .1) ** 2 * 3 - .9 * y * y) - .0085), capsule(x, np.abs(y), z, (.02, .05, .02), (-.16, .045, -.03), .020, .016), .03), capsule(x, np.abs(y), z, (-.02, .05, .0), (-.06, .0, -.075), .014, .012), .02) + .0018 * bruit(x, y, z, 20)
    q = solide(ba, (-.20, -.15, -.11), (.10, .15, .25), .0120, OS_M, 620, "bassin"); boxuv(q); q.data.transform(Tr(*C(2.22, -1.16, .135)) @ Rx(-PI / 2 + .12) @ Rz(.0)); o.append(q)
    sc = lambda x, y, z: sunion(np.maximum(np.maximum(np.abs(y - .8 * x * x) - .0060, np.abs(x) - .022 - .24 * np.clip(z, 0, 1)), np.maximum(-z, z - .33)), capsule(x, y, z, (0, .010, .03), (.005, .016, .30), .0065, .0060), .008) + .0012 * bruit(x, y, z, 24)
    for a, rz in (((3.06, -1.14, .335), .5),):
        q = solide(sc, (-.12, -.03, -.01), (.12, .06, .34), .0090, OS_M, 320, "omoplate"); boxuv(q); q.data.transform(Tr(*C(*a[:2], a[2])) @ Rz(rz) @ Rx(-PI / 2 - .10) @ Rz(PI) @ Tr(0, 0, -.30)); o.append(q)
    J = (([(2.26, -1.27, .235), (2.63, -1.60, .200), (2.30, -1.93, .070), (2.52, -2.22, .035), (2.60, -2.34, .030)], (.034, .030, .024, .018)), ([(2.20, -1.32, .05), (2.46, -1.72, .035), (2.14, -2.06, .030), (2.24, -2.40, .028), (2.30, -2.52, .026)], (.034, .030, .024, .018)), ([(3.21, -1.41, .350), (3.03, -1.71, .215), (3.26, -2.04, .070), (3.16, -2.36, .034), (3.20, -2.48, .030)], (.031, .027, .021, .017)), ([(3.24, -1.44, .04), (3.32, -1.80, .030), (3.52, -2.10, .030), (3.50, -2.41, .028), (3.52, -2.53, .026)], (.031, .027, .021, .017)))
    for i, (Q, R_) in enumerate(J):
        Q = [C(*q) for q in Q]
        for k in range(4):
            o.append(os_long(Q[k], Q[k + 1], R_[k], R_[min(k + 1, 3)] , i * 5 + k))
        d = (Q[4] - Q[3]).normalized(); h = d.cross(Vector((0, 0, 1))).normalized(); q = loft([[(x * w, y * w * .9 + dy, z) for x, y in rrect(1, 1, .45, 3)] for z, w, dy in ((0, .056, 0), (.012, .066, .002), (.052, .092, .012), (.056, .088, .012))], "corne" if "corne" in SIZE else "charbon_bois", (True, True), 40); M = Matrix((h, d.cross(h), d)).transposed().to_4x4(); M.translation = Q[4] - d * .008; q.data.transform(M); zb = min(v.co.z for v in q.data.vertices); q.data.transform(Tr(0, 0, max(0, z_a(Q[4].x, Q[4].y) - zb - .012))); o.append(q)      # hoof
    c = C(3.96, -1.94, .088); K = Tr(*c) @ Rz(-.98) @ Rx(-PI / 2 + .20) @ Ry(.05); cr = crane_mulet(); cr.data.transform(K); ma = machoire_mulet(); ma.data.transform(K @ Tr(-.108, .006, -.018) @ Ry(.17) @ Tr(.108, 0, .018)); o += [cr, ma]
    P = [Piece("mulet_os", o, son="os", note="mort attaché, l'abreuvoir à une encolure de trop. Les sabots dans la piste, eux, sont frais")]
    # dried hide over the flank and the croup, torn between the ribs
    x0_, x1_ = sur((NV - NC + .5) / NV).x, sur((NV - .5) / NV).x; yd_ = lambda x: np.interp(x, [q[0] for q in dos], [q[1] for q in dos]); zd_ = lambda x: np.interp(x, [q[0] for q in dos], [q[2] for q in dos])
    def pe(x, y):                                                               # stretched over the ribs, sunk between them
        c = (x - x0_) / (x1_ - x0_)
        for _ in range(3):
            u = np.clip((yd_(x) - y) / FOND(c), 0, 1); a = np.arccos(np.clip(1 - u * (1 - np.cos(TOUR(c))), -1, 1)); c = (x + RECUL(c) * (a / TOUR(c)) ** 1.15 - x0_) / (x1_ - x0_)
        z = zd_(x) + LARGE(c) * np.sin(a) ** .85 + .013 - .022 * (.5 + .5 * np.cos((c * (NC - 1) + .5) * 2 * PI)) * np.clip(u * 4, 0, 1) * (c > -.02); return np.maximum(z, sol_a(x, y) + .02)
    trou = lambda x, y: noise.noise(Vector((x * 4.2, y * 3.0, 7))) + .45 * noise.noise(Vector((x * 11, y * 9, 2)))
    garde = lambda x, y: -.60 < y - float(yd_(x)) < .05 and trou(x, y) < (.16 if x < 2.62 else -.02 if x < 2.86 else -9) - .22 * abs(noise.noise(Vector((x * 34, y * 26, 5)))) and x > 2.14 + .10 * noise.noise(Vector((y * 6, 1, 1)))
    q = nappe("peau", lambda x, y: pe(x, y) + .010 * np.vectorize(lambda a, b: noise.noise(Vector((a * 7, b * 7, 3))))(x, y), lignes(2.10, 3.00, .0125), lignes(-1.75, -.92, .0125), "peau_mulet", garde); bord_doux(q, 2); g = q.modifiers.new("e", "SOLIDIFY"); g.thickness, g.offset = .0045, 0; apply(q); amincir_ = affiner(q, 3600)
    def guetre(a, b, r0, r1, k):                                                # what the dogs left: the hide dried round the shanks, split and torn at the top
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u_ = d.orthogonal().normalized(); v_ = d.cross(u_); V, F_ = [], []; m = 9
        for i in range(7):
            for g_ in range(m):
                t = i / 6; h = t + (1 - t) ** 3 * .22 * noise.noise(Vector((math.cos(g_ * 2 * PI / m) * 1.6, math.sin(g_ * 2 * PI / m) * 1.6, k))); rr = (r0 * (1 - t) + r1 * t) * 1.12 + .0045 + .0035 * noise.noise(Vector((g_ * 1.7, i * .9, k * 3))) + .006 * (1 - t) ** 4; q_ = a + (b - a) * h + (u_ * math.cos(g_ * 2 * PI / m) + v_ * math.sin(g_ * 2 * PI / m)) * rr; q_.z = max(q_.z, z_a(q_.x, q_.y) + .003); V.append(tuple(q_))
        F_ = [(i * m + g_, i * m + (g_ + 1) % m, i * m + m + (g_ + 1) % m, i * m + m + g_) for i in range(6) for g_ in range(m)]; q = make("guetre", V, F_, "peau_mulet", True); g = q.modifiers.new("e", "SOLIDIFY"); g.thickness, g.offset = .0025, 1; apply(q); boxuv(q); return q
    G = [guetre(C(*J[i][0][2]) * .85 + C(*J[i][0][3]) * .15, C(*J[i][0][3]) * .9 + C(*J[i][0][4]) * .1, J[i][1][2], J[i][1][3], i + 3) for i in (0, 1, 3)]
    P.append(Piece("mulet_peau", [lisser(amincir_, 60)] + G, son="cuir", note="peau sèche ; masque « peau_mulet »"))
    # halter and rope
    H = [K @ Vector(q) for q in ((.115, 0, .046), (.110, .060, .010), (.100, .062, -.050), (.085, 0, -.105), (.100, -.062, -.050), (.110, -.060, .010), (.115, 0, .046))]; li = [tube(spline([tuple(q) for q in H], 3), .0085, "cuir_harnais", 6, flat=2.0)]; H2 = [K @ Vector(q) for q in ((.110, -.066, .000), (.02, -.098, .010), (-.12, -.098, .010), (-.190, -.040, .070), (-.195, .0, .078), (-.190, .040, .070), (-.12, .098, .010), (.02, .098, .010), (.110, .066, .000))]; li.append(tube(spline([tuple(q) for q in H2], 3), .0080, "cuir_harnais", 6, flat=2.0)); d = K @ Vector((.092, -.004, -.108)); an = Vector((3.10, -EP - .060, 1.095))
    R_ = [an + Vector((0, .012, .030)), an + Vector((.004, -.012, .008)), an + Vector((.004, -.020, -.10)), an + Vector((.03, -.05, -.62)), C(3.30, -.80, .05), C(3.62, -.92, .012), C(4.05, -1.10, .012), C(4.33, -1.45, .012), C(4.30, -1.80, .030), d + Vector((.03, .06, .03)), d]; li.append(tube(spline([tuple(q) for q in R_], 6), .0100, "corde_alfa", 7)); li.append(ligature(tuple(an + Vector((.004, -.020, -.030))), (0, 0, 1), .0125, 5, .0085, graine=66)); P.append(Piece("mulet_licol", li, son="corde", note="de l'anneau de la façade au licol")); return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
