"""Fixtures and small things of the washroom: bath, water heater, squat toilet, basin, covered mirror, hair. Same rules as objets_eau.py, same folder (salle_eau/).

usage: objets_bain.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_eau import *
from objets_couloir import torsade, verre_ampoule
import objets_eau as piece_eau

lieu("salle_eau")
TU = .0085                                                     # the tiles stand this far from the walls
BX, BY = 6.265, 1.935                                          # middle of the bath; the tap end is on the left (-x)
HX, HY = 4.985, 1.775                                          # water heater
WX, WY, WZ = 5.135, 3.225, .118                                # squat tray: middle, underside
LY, LZ = 2.95, .832                                            # basin: middle along the wall, height of its rim
RY, RZ_ = 2.338, 1.98                                          # rail of the curtain
EAU_Z = .440                                                   # black water in the bath
piece_eau.AUTOUR.update({k: ("baignoire", "eau_baignoire") for k in ("chauffe_bain", "rideau_bain", "rideau_bain_ouvert", "cheveux_bonde", "caillebotis", "tabouret_bain", "gravats_eau")})
piece_eau.AUTOUR.update({k: ("lavabo", "robinet_lavabo", "miroir_eau", "tablette_lavabo") for k in ("journal_miroir", "tablette", "lavabo")})
piece_eau.AUTOUR.update({k: ("cabinet_turc", "chasse_eau", "tirette_chasse") for k in ("chasse", "ibrik")})
piece_eau.AUTOUR.update(plomberie=("baignoire", "chauffe_bain", "chasse_eau", "cabinet_turc"), eau_baignoire=("baignoire",), cheveux_bonde=("baignoire", "eau_baignoire", "rideau_bain", "cheveux_eau"))


def anneau(cx, at, ah, b, z, e, n):
    """Ring of a basin: long-nosed oval, squarer when e grows. Point 0 is on the tap side (-x)."""
    P = []
    for i in range(n + 1):
        a = 2 * PI * i / n; c, s = math.cos(a), math.sin(a); u, w = abs(c) ** (2 / e), abs(s) ** (2 / e); P.append((cx - at * u if c > 0 else cx + ah * u, -b * w if s > 0 else b * w, z))
    return P


def cuve(N, mat, n=72, fin=4, uv=None, retourner=False):
    """Skin through rings [(cx, at, ah, b, z, e, v)], smoothed between them. uv(i, j, p, v): given, or U once around and V = v."""
    N = np.array(N, float); t = np.concatenate([[0], np.cumsum(np.maximum(1e-4, np.linalg.norm(np.diff(N[:, 1:5], axis=0), axis=1)))]);
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(t, N); T = sorted({float(v) for a, b in zip(t, t[1:]) for v in np.linspace(a, b, fin if b - a > .02 else 2)}); V, U = [], []
    q = anneau(*f(t[len(t) * 3 // 4])[:6], n); lt = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])]); lt = lt / lt[-1]        # true distance round the rim, the same for every ring
    for k in T:
        cx, at, ah, b, z, e, v = f(k); R_ = anneau(cx, at, ah, b, z, e, n)
        for j, p in enumerate(R_):
            V.append(p); U.append(uv(lt[j], p) if uv else (lt[j], v))
    m = n + 1; F_ = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)[::-1 if retourner else 1] for i in range(len(T) - 1) for j in range(n)]; o = make("cuve", V, F_, mat, True, U); return o


# niveaux: from the waste to the inner edge of the rim
BAIN = [(-.50, .024, .024, .024, .126, 2.0, .0), (-.30, .17, .24, .080, .131, 2.2, .08), (0, .44, .30, .130, .137, 2.6, .16), (0, .555, .400, .182, .147, 2.8, .24), (0, .612, .468, .224, .172, 3.0, .30), (0, .648, .528, .252, .222, 3.0, .38), (0, .668, .588, .272, .320, 3.0, .53), (0, .682, .642, .285, .440, 3.0, .70), (0, .697, .690, .297, .560, 3.0, .90), (0, .705, .705, .305, .585, 3.0, .955)]


@objet((BX - .78, BY - .38, -.012), (BX + .78, BY + .38, .62), (5.35, 3.30, 1.45), (6.22, 1.95, .34), (5.5, 2.9, 2.2), angle=48, expo=.5)
def baignoire():
    """Cast iron bath on four claws, enamel eaten by hard water: tide marks, a beard of rust under the tap."""
    o = [cuve(BAIN + [(0, .705 + a, .705 + a, .305 + a, z, 3.0, v) for a, z, v in ((.006, .5915, .965), (.018, .5970, .975), (.032, .5950, .985), (.043, .5870, .992), (.047, .5770, .996), (.043, .5670, .998), (.034, .5610, 1.0))], "email_bain", 80, 4)]
    T = SIZE["fonte_bain"]; ext = [(0, .30, .22, .10, .112, 2.6, 0), (0, .47, .33, .150, .114, 2.7, 0), (0, .575, .420, .202, .128, 2.9, 0), (0, .632, .488, .244, .158, 3.0, 0), (0, .666, .548, .270, .215, 3.0, 0), (0, .684, .606, .288, .320, 3.0, 0), (0, .698, .660, .301, .440, 3.0, 0), (0, .714, .708, .314, .545, 3.0, 0), (0, .739, .739, .339, .5615, 3.0, 0)]
    o.append(cuve(ext, "fonte_bain", 80, 3, lambda t, p: (t * 4, p[2] / T), True)); q = make("fond", [p for p in anneau(0, .30, .22, .10, .112, 2.6, 40)[:-1]], [tuple(range(40))], "fonte_bain"); boxuv(q); o.append(q)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                          # lion paws, cast
        x0, y0 = (-.50 if sx < 0 else .37), sy * .195
        def f(x, y, z, x0=x0, y0=y0, sx=sx, sy=sy):
            u, w = (x - x0) * sx, (y - y0) * sy; d = capsule(u, w, z, Vector((0, .0, .170)), Vector((.030, .045, .105)), .034, .028); d = sunion(d, capsule(u, w, z, Vector((.030, .045, .105)), Vector((.012, .030, .035)), .025, .020), .02); d = sunion(d, ellips(u, w, z, (.026, .046, .021), (.030, .034, .020)), .012)
            for a in (-.55, 0, .55):
                c, s = math.cos(.95 + a), math.sin(.95 + a); d = sunion(d, ellips(u, w, z, (.026 + c * .030, .046 + s * .030, .0125), (.0135, .0135, .0125)), .005)
            d = sunion(d, rbox(u, w, z, (-.004, -.004, .178), (.045, .035, .012), .010), .015); return d + .0010 * bruit(x, y, z, 60)
        o.append(solide(f, (x0 - .085, y0 - .095, 0), (x0 + .085, y0 + .095, .200), .0062, "fonte_bain", 1000, "patte"))
    z = .500; xw = -.6905; o += poser([tour(arrondi([(.0270, 0), (.0270, .003), (.0200, .0065), (0, .0070)], .002, 2), "laiton", 26)] + [tour([(.0032, .0071), (0, .0071)], "noir", 8, (.0125 * math.cos(a), .0125 * math.sin(a), 0)) for a in np.arange(5) * 2 * PI / 5], M=Tr(xw, 0, z) @ Ry(PI / 2 - .06))
    o += poser([tour(arrondi([(.0240, -.02), (.0240, 0), (.0320, .0015), (.0300, .0035), (.0215, .0020), (.0200, -.02)], .001, 1), "laiton", 26)] + [box((.040, .0030, .0040), (0, 0, -.004), "laiton", (0, 0, a), 0) for a in (0, PI / 2)] + [tour([(.0205, -.012), (0, -.012)], "noir", 16)], (-.50, 0, .1262))
    return [Piece("baignoire", poser(o, M=Tr(BX, BY, 0)), masse=95, son="fonte", note="la bonde est du côté du robinet ; se vide quand on tire la chaîne")]


def nappe_eau(z, nom, marge=.0025):
    """Flat water: it follows the enamel at that height."""
    N = np.array(BAIN); f = lambda c: float(np.interp(z, N[:, 4], N[:, c])); n = 64; R_ = [anneau(f(0) * k, (f(1) + marge) * k + 0, (f(2) + marge) * k, (f(3) + marge) * k, z + (.0012 if k == 1 else 0), 3.0, n)[:-1] for k in (1, .985, .75, .45)]; V = [p for r_ in R_ for p in r_] + [(0, 0, z)]; F_ = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(3) for j in range(n)] + [(3 * n + j, 4 * n, 3 * n + (j + 1) % n) for j in range(n)]; o = make(nom, V, F_, "eau_noire", True, [(p[0] * .9 + .5, p[1] * .9 + .5) for p in V])
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return poser([o], M=Tr(BX, BY, 0))


@objet((BX - .72, BY - .32, .10), (BX + .72, BY + .32, .62), (5.40, 2.75, 1.25), (5.95, 1.93, .44), (5.4, 2.9, 2.2), angle=44, expo=.5, fond=("baignoire",))
def eau_baignoire():
    """Black water, and the plug on its chain."""
    xw = BX - .6905; r = random.Random(401); P = [Piece("eau_baignoire", nappe_eau(EAU_Z, "eau"), masse=None, son="eau", note="translucide presque noire ; descend quand la bonde s'ouvre : baisser la pièce et la remplacer par eau_baignoire_basse sous z = 0,30"), Piece("eau_baignoire_basse", nappe_eau(.200, "eau"), "rechange", son="eau", note="le fond qui reste, une fois la bonde bouchée par les cheveux")]
    q = [tour(arrondi([(0, -.014), (.0180, -.014), (.0215, .006), (.0245, .008), (.0245, .013), (.0060, .016), (0, .016)], [0, .002, .002, .002, .003, .001, 0], 2), "caoutchouc", 24, (BX - .50, BY, .128)), tube([(BX - .50 + .006 * math.cos(a), BY, .150 + .006 * math.sin(a)) for a in np.linspace(0, 2 * PI, 13)], .0012, "laiton", 5, cap=False)]
    C = spline([(BX - .50, BY, .157), (BX - .53, BY + .012, .22), (BX - .60, BY + .016, .34), (BX - .655, BY + .010, .43), (xw + .016, BY + .004, .474), (xw + .012, BY, .488)], 14); d = 0; L = [Vector(C[0])]
    for a in C[1:]:
        if (Vector(a) - L[-1]).length > .0068:
            L.append(Vector(a))
    q += [tour([(0, -.0024), (.0021, -.0012), (.0021, .0012), (0, .0024)], "laiton", 6, tuple(p)) for p in L] + [tube(L, .0007, "laiton", 4)]
    P.append(Piece("bouchon_bain", q, "libre", masse=.08, son="caoutchouc", note="bouchon et sa chaînette, accrochée au trop-plein : à tirer pour vider la baignoire", contact=("baignoire",))); return P


# ------------------------------------------------------------------ water heater
@objet((HX - .235, HY - .235, -.004), (HX + .72, HY + .30, SH + .004), (6.05, 3.25, 1.50), (5.12, 1.80, .92), (5.9, 2.6, 2.3), haut=True, angle=52, expo=.5)
def chauffe_bain():
    """Wood-fired copper geyser of the thirties: firebox under, copper drum, flue through the ceiling; brass mixer over the end of the bath and a hand shower."""
    M_ = Tr(HX, HY, 0) @ Rz(math.radians(148)); o = []; f = "fonte_grasse"; rb = .166
    def foyer(x, y, z):
        d = cyl(x, y, z, (0, 0, .245), .178, .175, .006); d = scut(d, cyl(x, y, z, (0, 0, .255), .158, .150, .004), .003); d = scut(d, rbox(x, y, z, (0, -.17, .250), (.078, .060, .062), .008), .003); cadre_ = np.maximum(rbox(x, y, z, (0, -.160, .250), (.098, .026, .082), .010), -rbox(x, y, z, (0, -.17, .250), (.078, .060, .062), .008)); d = sunion(d, cadre_, .003)
        for k in (.092, .402):
            d = sunion(d, cyl(x, y, z, (0, 0, k), .186, .008, .003), .004)
        return d + .0004 * bruit(x, y, z, 50)
    o.append(solide(foyer, (-.20, -.20, .078), (.20, .20, .425), .0078, f, 5200, "foyer"))
    for a in (.6, 2.7, 4.8):
        o += poser([tour(arrondi([(.014, 0), (.018, .004), (.013, .020), (.016, .060), (.024, .084), (0, .084)], .003, 2), f, 12)], (.140 * math.cos(a), .140 * math.sin(a), 0))
    o.append(tour(arrondi([(.156, .4150), (rb + .004, .4150), (rb + .004, .448), (rb, .452), (rb, 1.470), (rb + .005, 1.474), (rb + .005, 1.500), (rb - .002, 1.506), (.140, 1.548), (.082, 1.590), (.062, 1.606), (.060, 1.640)], [0, .003, .003, .002, .002, .003, .003, .003, .03, .03, .006, 0], 3), "cuivre_bain", 56)); o += [tour(arrondi([(rb, z - .011), (rb + .0032, z - .010), (rb + .0045, z), (rb + .0032, z + .010), (rb, z + .011)], .002, 2), "laiton", 56) for z in (.700, 1.220)]
    o += poser([box((.0300, .0018, 1.010), (0, -rb - .0004, .962), "cuivre_bain", bev=.0004)] + [tour(arrondi([(.0042, 0), (.0036, .0018), (0, .0026)], .001, 1), "cuivre_bain", 7, (0, -rb - .0010, .480 + i * .0405), (PI / 2, 0, 0)) for i in range(25)], M=Rz(-1.15))
    pl = [plaque([[(.074 * math.cos(a), .034 * math.sin(a)) for a in np.linspace(0, 2 * PI, 37)[:-1]]], .0024, .0008, "laiton")] + cadre_ovale(.068, .029) + [lettrage("البركان", .0200, .0008, "laiton", Tr(0, .0050, .0016), largeur=.092, plume=50), lettrage("EL BORKANE", .0058, .0008, "laiton", Tr(0, -.0190, .0016), .20)]
    for q in pl:                                                               # bent round the drum
        for v in q.data.vertices:
            a = v.co.x / rb; R_ = rb + .0016 + v.co.z; v.co = (R_ * math.sin(a), -R_ * math.cos(a), 1.335 + v.co.y)
    o += pl; th = [tour(arrondi([(.030, 0), (.030, .012), (.026, .014), (.026, .010), (0, .010)], [0, .002, .001, .001, 0], 2), "laiton", 26), tour([(.0258, .0104), (0, .0104)], "email_jauni", 24), box((.0016, .030, .0006), (.004, .003, .0114), "noir", (0, 0, -.7), 0)] + [box((.0010, .0040, .0004), (.021 * math.sin(a), .021 * math.cos(a), .0107), "noir", (0, 0, -a), 0) for a in np.linspace(-2.2, 2.2, 11)]
    o += poser(th, M=Tr(0, -rb - .001, 1.105) @ Rx(PI / 2)); P = []
    for z0, z1 in ((1.625, 2.14), (2.10, SH - .001)):                          # flue
        o.append(tour([(.0565 + (z0 < 2) * .0025, z0), (.0565 + (z0 < 2) * .0025, z1)], "tole_noire", 30))
    o += [tour(arrondi([(.0590, z - .012), (.0625, z - .010), (.0625, z + .010), (.0590, z + .012)], .002, 1), "tole_noire", 30) for z in (1.64, 2.14)] + [tour(arrondi([(.0575, SH - .020), (.0640, SH - .018), (.104, SH - .004), (.104, SH + .001)], .003, 2), "tole_noire", 34)]
    ash = nappe("cendre", lambda x, y: .1085 + .016 * np.exp(-((x + .02) / .08) ** 2 - ((y - .02) / .07) ** 2) + .003 * np.vectorize(lambda a, b: noise.noise(Vector((a * 30, b * 30, 2))))(x, y), np.linspace(-.15, .15, 22), np.linspace(-.15, .15, 22), "cendre_fine", lambda x, y: math.hypot(x, y) < .152); o.append(ash); r = random.Random(411)
    for i in range(5):
        a = r.uniform(0, 6.28); q = gravat(r.uniform(.016, .026), 411 + i, "charbon_bois", .6, 90); o += poser([q], M=Tr(.07 * math.cos(a), .06 * math.sin(a), .128) @ Rz(a))
    poser(o, M=M_)
    por = plaque([rrect(.166, .134, .014, 3)], .0110, .0025, f); por.data.transform(Tr(0, -.1925, .250) @ Rx(PI / 2)); q = [por] + [box((.110, .0050, .0060), (0, -.2000, .250 + k * .026), f, bev=.0015) for k in (-1, 0, 1)] + [box((.030, .0070, .014), (.092, -.1920, .250 + k * .042), f, bev=.002) for k in (-1, 1)] + [tour([(0, -.012), (.0065, -.012), (.0065, .012), (0, .012)], f, 10, (.104, -.1925, .250 + k * .042)) for k in (-1, 1)] + [tube(spline([(-.068, -.198, .250), (-.070, -.215, .252), (-.072, -.224, .240), (-.073, -.226, .215)], 4), [.0045] * 9 + [.0050, .0058, .0062, .0050], f, 8)]
    P.append(Piece("chauffe_bain_porte", poser(q, M=M_), "ouvrant", tuple(M_ @ Vector((.104, -.1925, .250))), (0, 0, 1), 112, masse=1.3, son="fonte", note="foyer à bois ; vrai intérieur, cendre froide : cachette", montre=.55, contact=("chauffe_bain",)))
    # brass work: from the drum to the end of the bath
    g = "laiton"; xe, ye, ze = BX - .800, BY, .800; a = Vector((HX, HY, 0)); u = (Vector((xe, ye, 0)) - a).normalized(); s0 = a + u * (rb - .004); o.append(tube(coude([(s0.x, s0.y, ze), (xe, ye, ze), (xe, ye, ze + .012)], .02, 4)[:-1] + [Vector((xe, ye, ze))], .0115, g, 14)); o += poser([tour(arrondi([(.024, 0), (.024, .004), (.017, .012), (.0115, .014)], .002, 2), g, 20)], M=Tr(s0 + Vector((0, 0, ze))) @ u.to_track_quat("Z", "Y").to_matrix().to_4x4())
    o.append(tour(arrondi([(0, ze - .052), (.0135, ze - .050), (.0200, ze - .034), (.0200, ze + .034), (.0135, ze + .050), (.0110, ze + .054), (.0110, ze + .074), (0, ze + .074)], [0, .003, .006, .006, .003, .001, .002, 0], 2), g, 24, (xe, ye, 0)))
    o.append(tube(spline([(xe + .012, ye, ze - .010), (xe + .050, ye, ze - .004), (xe + .110, ye, ze - .008), (xe + .150, ye, ze - .032), (xe + .160, ye, ze - .070)], 6), [.0125] * 19 + [.0130, .0140, .0150, .0150, .0140, .0140], g, 16)); o += poser([tour([(.0118, .0), (0, .0)], "noir", 14)], M=Tr(xe + .1600, ye, ze - .0700) @ Rx(PI)); o += poser([tour(arrondi([(.0105, 0), (.0150, .001), (.0150, .012), (.0105, .013)], .002, 1), g, 6)], M=Tr(xe - .035, ye - .006, ze) @ Ry(PI / 2))
    for s in (-1, 1):                                                          # hot and cold, crossed handles
        q = [tour(arrondi([(.0125, .016), (.0145, .022), (.0145, .040), (.0090, .046), (.0090, .060), (0, .060)], .002, 2), g, 16), tour(arrondi([(.0090, .058), (.0120, .060), (.0120, .072), (0, .076)], .002, 2), g, 14), tour([(.0085, .0768), (0, .0772)], "email_blanc", 12)] + [tube([(0, 0, .066), (.026 * math.cos(a), .026 * math.sin(a), .067)], [.0048, .0042], g, 8) for a in np.arange(4) * PI / 2 + .4] + [tour(arrondi([(0, -.0062), (.0058, -.003), (.0058, .003), (0, .0062)], .002, 1), g, 8, (.028 * math.cos(a), .028 * math.sin(a), .067)) for a in np.arange(4) * PI / 2 + .4]
        G = Tr(xe, ye, ze) @ Rx(-s * PI / 2); P.append(Piece("robinet_bain_" + ("chaud" if s < 0 else "froid"), poser(q[1:], M=G), "ouvrant", tuple(G @ Vector((0, 0, .066))), tuple(G.to_3x3() @ Vector((0, 0, 1))), 220, masse=.1, son="métal", note="croisillon ; l'eau vient quand la pompe de la cour tourne", contact=("chauffe_bain",))); o += poser(q[:1], M=G)
    xs, zs = 5.62, 1.42; yb = SY0 + TU; o += poser([tour(arrondi([(.021, 0), (.021, .004), (.012, .010), (.009, .030), (.012, .036), (0, .036)], .002, 2), g, 18)], M=Tr(xs, yb, zs) @ Rx(-PI / 2)); o += [tube([(xs + k * .014, yb + .030, zs), (xs + k * .020, yb + .046, zs + .004), (xs + k * .020, yb + .052, zs + .016)], .0040, g, 8) for k in (-1, 1)]
    H = [Vector((xs, yb + .046, zs - .085)), Vector((xs, yb + .046, zs + .010)), Vector((xs, yb + .056, zs + .070)), Vector((xs, yb + .084, zs + .105))]; o.append(tube(spline(H, 5), [.0085, .0100, .0110, .0115, .0115, .0112, .0108, .0100, .0098, .0098, .0100, .0102, .0105, .0110, .0115, .0125], "os_vieux", 12)); d = (H[3] - H[2]).normalized(); n_ = Vector((0, .82, -.57)).normalized()
    o += poser([tour(arrondi([(.010, -.020), (.016, -.014), (.036, -.002), (.0385, .004), (.0385, .010), (.0350, .012), (0, .0135)], [0, .004, .004, .002, .002, .002, 0], 2), g, 28)] + [tour([(.0014, .0142), (0, .0142)], "noir", 6, (q * math.cos(t), q * math.sin(t), 0)) for q, m in ((.008, 5), (.017, 9), (.026, 14)) for t in np.arange(m) * 2 * PI / m], M=Tr(H[3] + d * .012) @ n_.to_track_quat("Z", "Y").to_matrix().to_4x4())
    fl = spline([(xe, ye, ze + .072), (xe - .004, ye - .010, ze + .105), (xe - .03, ye - .10, ze + .06), (xe + .01, yb + .11, ze - .10), (xe + .09, yb + .075, ze - .13), (xs - .02, yb + .055, ze + .06), (xs - .006, yb + .047, zs - .20), (xs, yb + .046, zs - .085)], 14); o.append(tube(fl, [.0068 + .0006 * (i % 2) for i in range(len(fl))], "caoutchouc", 9))
    P.insert(0, Piece("chauffe_bain", o, masse=48, son="cuivre", note="chauffe-bain à bois, tuyau au plafond, mitigeur et douchette ; allumé, il fait monter la buée")); return P


def cadre_ovale(a, b):
    return [tube([(a * math.cos(t), b * math.sin(t), .0014) for t in np.linspace(0, 2 * PI, 41)], .0011, "laiton", 6, cap=False)]


# ------------------------------------------------------------------ squat toilet and its cistern
def zinc(P, r=.0105, rc=.030):
    return tube(coude(P, rc, 6), r, "zinc_galva", 12)


def collier(loc, vers, axe):
    """Pipe clip: ring round the pipe and its stud to the wall. vers: towards the wall; axe: along the pipe."""
    x = Vector(vers).normalized(); z = Vector(axe).normalized(); y = z.cross(x); G = Matrix((x, y, z)).transposed().to_4x4(); G.translation = Vector(loc); q = [tour(arrondi([(.0108, -.007), (.0128, -.006), (.0128, .006), (.0108, .007)], .001, 1), "fer_rouille", 14), box((.022, .0080, .0100), (.0215, 0, 0), "fer_rouille", bev=.001)]; return poser(q, M=G)


@objet((SX0, WY - .40, -.012), (WX + .40, SY1 + .002, .25), (6.15, 2.45, 1.45), (5.13, 3.22, .12), (5.9, 2.9, 2.2), angle=36, expo=.5)
def cabinet_turc():
    """Squat tray in glazed stoneware on a tiled step."""
    h = .360; e = .034; o = []
    def f(x, y, z):
        d = rbox(x, y, z, (0, 0, e / 2), (h, h, e / 2), .008); d = sunion(d, np.minimum(capsule(x, y, z, Vector((0, .262, e + .010)), Vector((0, -.17, e - .012)), .052, .068), ellips(x, y, z, (0, -.17, e - .004), (.125, .135, .040))), .006); d = np.maximum(d, z - e); c = rbox(x, y, z, (0, 0, e + .020), (.305, .305, .032), .022); d = scut(d, c, .010); can = np.minimum(capsule(x, y, z, Vector((0, .270, e + .016)), Vector((0, -.17, e - .006)), .044, .058), ellips(x, y, z, (0, -.17, e + .004), (.115, .125, .034))); d = scut(d, can, .012)
        for s in (-1, 1):
            p = rbox(x, y, z, (s * .160, .020, e - .010), (.050, .125, .014), .008) ; d = sunion(d, p + .0016 * np.cos(y / .0150 * 2 * PI) * step(z, e - .004, e + .002), .004)
        d = scut(d, cyl(x, y, z, (0, -.17, 0), .056, .08, .004), .010); return d + .0003 * bruit(x, y, z, 30)
    t = solide(f, (-h, -h, -.054), (h, h, e + .012), .0056, "gres_turc", 9500, "bac"); lay = t.data.uv_layers.active or t.data.uv_layers.new(name="UVMap")
    for l in t.data.loops:
        v = t.data.vertices[l.vertex_index].co; lay.data[l.index].uv = (min(.995, max(.005, v.x / .72 + .5)), min(.995, max(.005, v.y / .72 + .5)))
    t["uv"] = 1; o.append(t); pu = tour([(.056, .012), (.052, -.075), (.050, -.118)], "gres_turc", 26, (0, -.17, 0)); lv = pu.data.uv_layers.active
    for l in pu.data.loops:
        v = pu.data.vertices[l.vertex_index].co; lv.data[l.index].uv = (.5 + v.x * .5, .27 + (v.y + .17 + v.z) * .3)
    pu["uv"] = 1; pu.data.flip_normals() if sum(p.normal.dot(Vector((p.center.x, p.center.y + .17, 0))) for p in pu.data.polygons) > 0 else None; o += [pu, tour([(.0505, -.085), (0, -.085)], "noir", 20, (0, -.17, 0))]
    poser(o, M=Tr(WX, WY, WZ) @ Rz(PI / 2)); xd, yb_ = WX + .372, WY - .372
    for a, b in (((SX0 + .008 + xd) / 2, 0), ):                                 # the step: only its two open sides are seen
        o += [box((xd - SX0 - .008, .040, WZ - .001), (a, yb_ + .028, (WZ - .001) / 2), "ciment_use", bev=.002), box((.040, SY1 - .008 - yb_, WZ - .001), (xd - .028, (SY1 - .008 + yb_) / 2, (WZ - .001) / 2), "ciment_use", bev=.002)]
    r = random.Random(421); T = .15
    for G, L in ((Matrix(((1, 0, 0, SX0 + .008), (0, 0, -1, yb_ + .0085), (0, 1, 0, 0), (0, 0, 0, 1))), xd - SX0 - .008), (Matrix(((0, 0, 1, xd - .0085), (1, 0, 0, yb_), (0, 1, 0, 0), (0, 0, 0, 1))), SY1 - .008 - yb_)):
        q = []
        for i in range(math.ceil(L / T)):
            u1 = min(1, (L - i * T) / T)
            if u1 > .05:
                q.append(carreau([(0, .02), (u1, .02), (u1, (WZ - .0005) / T), (0, (WZ - .0005) / T)], 12 + r.randrange(4), 0, .0078, (r.uniform(-.004, .004), r.uniform(-.004, .004)), i * T, 0, T, "faience_eau", .0009, dessous=.0070))
        o += poser(q, M=G)
    return [Piece("cabinet_turc", o, masse=60, son="carrelage", note="grès émaillé sur une marche carrelée")]


CHZ = 1.985                                                    # underside of the cistern


@objet((SX0, WY - .30, .10), (SX0 + .30, SY1 + .002, 2.45), (6.05, 2.55, 1.60), (4.85, 3.24, 1.62), (5.9, 2.7, 2.3), haut=True, angle=40, expo=.5, fond=("cabinet_turc",))
def chasse():
    """Cast iron cistern high on the wall, chain and china pull."""
    xw = SX0 + TU; cx = xw + .095; o = []; m = "email_blanc"
    D0, D1, L0, L1 = .150, .178, .345, .400; pr = [(0, -.012), (.004, -.005), (.013, 0)]; N_ = [(D0 - .026, L0 - .026, 0), (D0 - .008, L0 - .008, .004), (D0, L0, .013), (D1, L1, .222), (D1 + .006, L1 + .006, .226), (D1 + .010, L1 + .010, .230), (D1 + .010, L1 + .010, .246), (D1 + .004, L1 + .004, .2495)]
    o.append(loft([[(cx + (d - .178) / 2 + x, WY + y, CHZ + z) for x, y in rrect(d, l, .022, 4)] for d, l, z in N_], m, (True, True), 34)); inc = math.atan2(D1 - D0, .209); xf = lambda z: cx - .089 + D0 + (D1 - D0) * (z - .013) / .209
    G = lambda z: Tr(xf(z) - .0006, WY, CHZ + z) @ Ry(inc) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); o += [lettrage("الشلال", .040, .0030, "email_bleu", G(.1515), .86, plume=50), lettrage("ECH-CHELLAL", .0160, .0026, "email_bleu", G(.0905), .21), lettrage("9 L", .0150, .0020, m, G(.046), .21), poser([tube([(a * .148, b * .052, 0) for a, b in rrect(2, 2, .25, 4)] + [(.148, .052 * .75, 0)], .0022, m, 6)], M=G(.120))[0]]; lid = [(rrect(.190 - 2 * i, .424 - 2 * i, .018, 4), z) for i, z in ((0, .2475), (0, .254), (.004, .258), (.02, .262), (.03, .266), (.032, .268))]; o += poser([loft([[(x, y, z) for x, y in q] for q, z in lid], m, (True, True), 34)], (cx, WY, CHZ))
    for s in (-1, 1):                                                          # brackets, scrolled
        y = WY + s * .150; q = tube(spline([(xw + .004, y, CHZ - .150), (xw + .012, y, CHZ - .120), (xw + .060, y, CHZ - .055), (xw + .120, y, CHZ - .022), (xw + .150, y, CHZ - .030), (xw + .150, y, CHZ - .052), (xw + .132, y, CHZ - .050)], 5), .0062, "fer_rouille", 8); o += [q, box((.006, .024, .175), (xw + .003, y, CHZ - .082), "fer_rouille", bev=.001), box((.165, .024, .005), (xw + .084, y, CHZ - .0030), "fer_rouille", bev=.001)]
    yl = WY - .165; o += [tour(arrondi([(.013, CHZ + .262), (.013, CHZ + .290), (.009, CHZ + .296), (0, CHZ + .296)], .002, 2), "fonte_grasse", 14, (cx, WY - .02, 0)), box((.010, .200, .013), (cx, WY - .085, CHZ + .288), "fonte_grasse", (.10, 0, 0), .002), box((.012, .020, .020), (cx, WY + .012, CHZ + .286), "fonte_grasse", bev=.003)]
    yb_ = WY + .0; o += [tour(arrondi([(0, CHZ + .004), (.026, CHZ + .004), (.026, CHZ - .020), (.018, CHZ - .026), (.018, CHZ - .034)], .003, 2), "laiton", 18, (cx, yb_, 0)), tube(coude([(cx, yb_, CHZ - .03), (cx, yb_, CHZ - .20), (xw + .030, yb_, CHZ - .28), (xw + .030, yb_, WZ + .085), (xw + .072, yb_, WZ + .055)], .05, 6), .0150, "zinc_galva", 14)]
    for z in (1.40, .62):
        q = collier((0, 0, 0), (-1, 0, 0), (0, 0, 1)); [p.data.transform(Matrix.Diagonal((1.42, 1.42, 1, 1))) for p in q]; o += poser(q, (xw + .030, yb_, z))
    P = [Piece("chasse_eau", o, masse=17, son="fonte", note="chasse d'eau haute, en fonte émaillée ; tuyau jusqu'au bac")]; zt = CHZ + .270; zb = 1.255; c = []; xk = cx
    n = int((zt - zb) / .0125)
    for i in range(n):                                                         # chain: links turned one way then the other
        z = zt - i * .0125; a = (i % 2) * PI / 2 + .3; c.append(tube([(xk + .0032 * math.cos(t) * math.cos(a) * 1.0, yl + .0032 * math.cos(t) * math.sin(a), z + .0085 * math.sin(t)) for t in np.linspace(0, 2 * PI, 9)], .0010, "fer_rouille", 4, cap=False))
    c += [tour(arrondi([(0, 0), (.0040, -.002), (.0060, -.012), (.0125, -.030), (.0165, -.056), (.0140, -.080), (.0070, -.092), (0, -.094)], [0, .001, .003, .006, .006, .006, .003, 0], 3), "porcelaine", 20, (xk, yl, zb - .004)), tour(arrondi([(.0050, .004), (.0068, 0), (.0062, -.010), (.0050, -.012)], .001, 1), "laiton", 12, (xk, yl, zb - .004))]
    P.append(Piece("tirette_chasse", c, "ouvrant", (xk, yl, zt), (0, 0, -1), .055, False, .15, "métal", "chaîne et poignée de porcelaine ; se balance ; bruit fort, attire ce qui écoute", contact=("chasse_eau",))); return P


@objet((5.20, 3.30, WZ + .01), (5.52, 3.60, .56), (5.95, 2.65, .95), (5.33, 3.48, .30), (5.8, 2.7, 1.9), angle=24, expo=.5, fond=("cabinet_turc",))
def ibrik():
    """Tin ewer for washing, dented, soldered."""
    x, y, z = 5.375, 3.455, WZ + .0395; m = "zinc_galva"; o = [tour(arrondi([(0, .004), (.070, .004), (.074, 0), (.077, .004), (.078, .012), (.074, .100), (.060, .150), (.047, .172), (.047, .196), (.052, .204), (.0505, .2055), (.0455, .197), (.0455, .172), (.058, .149), (.072, .100), (.075, .014), (0, .012)], [0, .001, .002, .002, .003, .02, .02, .008, .004, .001, .001, .003, .008, .02, .02, .003, 0], 2), m, 34)]
    for v in o[0].data.vertices:                                               # dents
        d = math.exp(-((v.co.x - .06) / .03) ** 2 - ((v.co.y + .045) / .03) ** 2 - ((v.co.z - .075) / .03) ** 2); v.co.x -= .010 * d; v.co.y += .008 * d
    o += [tour(arrondi([(.0755, .058), (.0785, .060), (.0785, .064), (.0750, .066)], .001, 1), m, 34), tube(spline([(-.068, 0, .050), (-.092, 0, .070), (-.108, 0, .115), (-.124, 0, .170), (-.140, 0, .196)], 6), [.0150 - .0075 * min(1, i / 16) for i in range(25)], m, 12, cap=False), tube(spline([(.044, 0, .188), (.066, 0, .206), (.098, 0, .196), (.112, 0, .150), (.104, 0, .100), (.076, 0, .072)], 5), .0042, m, 8, flat=1.6)]; q = [tour(arrondi([(.0465, .200), (.0530, .206), (.0510, .210), (.030, .222), (.008, .228), (.0070, .236), (.0110, .242), (.0070, .250), (0, .251)], [0, .001, .002, .01, .003, .002, .003, .002, 0], 2), m, 30)]
    G = Tr(x, y, z) @ Rz(.8); return [Piece("ibrik", poser(o, M=G), "libre", masse=.35, son="tôle", note="broc de fer-blanc", contact=("cabinet_turc",)), Piece("ibrik_couvercle", poser(q, M=G), "libre", masse=.06, son="tôle", contact=("ibrik",))]


# ------------------------------------------------------------------ basin, mirror, shelf
LAVE = [(0, .022, .022, .022, -.142, 2.0, .0), (0, .060, .060, .075, -.139, 2.1, .10), (0, .100, .100, .135, -.126, 2.2, .22), (0, .122, .122, .168, -.095, 2.3, .40), (0, .132, .132, .182, -.050, 2.4, .68), (0, .138, .138, .190, -.016, 2.4, .90), (0, .144, .144, .197, -.006, 2.5, .955)]


@objet((6.62, LY - .29, .30), (SX1 - .004, LY + .29, 1.12), (5.45, 2.55, 1.42), (6.88, 2.95, .72), (5.6, 3.0, 2.2), angle=30, expo=.5)
def lavabo():
    """Small basin on two cast brackets, one brass tap, lead-grey trap; the crack was mended with cement."""
    xb = SX1 - TU; cx = xb - .226; w = .226 - .002; G = Tr(cx, LY, LZ) @ Rz(PI); o = [cuve(LAVE + [(0, .152, .150, .204, -.0035, 3.0, .965), (0, w - .012, .168, .240, -.0035, 8.0, .97), (0, w - .006, .174, .246, .0000, 9.0, .975), (0, w, .180, .252, -.0030, 9.0, .98), (0, w, .181, .253, -.0100, 9.0, .97), (0, w, .178, .250, -.0600, 9.0, .93), (0, w, .150, .222, -.1150, 6.0, .85), (0, w, .110, .170, -.1500, 4.0, .80), (0, .10, .06, .09, -.1650, 3.0, .76)], "email_bain", 72, 4)]
    q = make("fond", anneau(0, .10, .06, .09, -.1650, 3.0, 36)[:-1], [tuple(range(36))], "email_bain", False, [(.5 + p[0], .80 + p[1] * .3) for p in anneau(0, .10, .06, .09, -.1650, 3.0, 36)[:-1]]); o.append(q)
    if q.data.polygons[0].normal.z > 0:
        q.data.flip_normals()
    o += poser([box((.018, .500, .070), (-.215, 0, .034), "email_blanc", bev=.007, seg=3), tour(arrondi([(.0215, -.02), (.0215, 0), (.0290, .0015), (.0275, .0035), (.0195, .0015), (.0180, -.02)], .001, 1), "laiton", 24, (0, 0, -.142))] + [box((.036, .0028, .0036), (0, 0, -.1455), "laiton", (0, 0, a), 0) for a in (.4, .4 + PI / 2)] + [tour([(.0185, -.156), (0, -.156)], "noir", 14)])
    for s in (-1, 1):                                                          # brackets
        y = s * .165; o += [box((.008, .034, .230), (-.2195, y, -.225), "fonte_grasse", bev=.002), tube(spline([(-.216, y, -.320), (-.190, y, -.250), (-.110, y, -.190), (-.010, y, -.168), (.060, y, -.166)], 5), .0085, "fonte_grasse", 8), box((.270, .022, .008), (-.085, y, -.164), "fonte_grasse", bev=.002)] + vis((-.2155, y, -.150), (1, 0, 0), .0055, "fer_rouille", .5) + vis((-.2155, y, -.305), (1, 0, 0), .0055, "fer_rouille", 1.2)
    o += [tube(coude([(0, 0, -.160), (0, 0, -.300), (-.055, 0, -.300), (-.055, 0, -.215), (-.110, 0, -.215), (-.110, 0, -.262), (-.224, 0, -.262)], .026, 6), .0165, "plastique_gris_use", 14)] + [tour(arrondi([(.0170, -.013), (.0225, -.011), (.0225, .011), (.0170, .013)], .002, 2), "plastique_gris_use", 16, a, (0, b, 0)) for a, b in (((0, 0, -.200), 0), ((-.055, 0, -.262), 0), ((-.150, 0, -.262), PI / 2))] + [tour(arrondi([(.0170, 0), (.036, .001), (.034, .006), (.0170, .008)], .001, 1), "laiton", 20, (-.2255, 0, -.262), (0, PI / 2, 0))]
    b = (-.186, 0, -.003); o += poser([tour(arrondi([(.024, 0), (.024, .004), (.0165, .010), (.0145, .050), (.0185, .054), (.0185, .066), (.0125, .070), (.0110, .084), (0, .084)], .002, 2), "laiton", 22), tube(spline([(.006, 0, .036), (.040, 0, .058), (.085, 0, .066), (.118, 0, .054), (.126, 0, .026)], 6), [.0120] * 18 + [.0120, .0125, .0130, .0130, .0125, .0125, .0125], "laiton", 14), tour([(.0108, 0), (0, 0)], "noir", 12, (.1262, 0, .0262), (PI, .12, 0))], b)
    P = [Piece("lavabo", poser(o, M=G), masse=16, son="céramique")]; q = [tour(arrondi([(.0100, 0), (.0130, .002), (.0130, .012), (0, .016)], .002, 2), "laiton", 14)]
    for a in np.arange(4) * PI / 2 + .25:
        q += [tube([(0, 0, .007), (.027 * math.cos(a), .027 * math.sin(a), .009)], [.0048, .0042], "laiton", 8), tour(arrondi([(0, -.0062), (.0058, -.003), (.0058, .003), (0, .0062)], .002, 1), "laiton", 8, (.029 * math.cos(a), .029 * math.sin(a), .009))]
    K = G @ Tr(b) @ Tr(0, 0, .080); P.append(Piece("robinet_lavabo", poser(q, M=K), "ouvrant", tuple(K.translation), (0, 0, 1), 270, masse=.1, son="métal", note="grippé ; crache noir, puis clair", contact=("lavabo",))); return P


MIR = (2.735, 3.165, 1.265, 1.865)                             # mirror over the basin: y0, y1, z0, z1


def etiquette(o, cle, M, w, h, papiers=None, taille=2048, dos="u"):
    """Prints a cell of the sheet of labels on o, seen along the local axes of M (x right, y up). dos: how the back is turned to stay readable, u or v; coin: the back is left plain."""
    x, y, a, b = (papiers or PAPIERS_E)[cle]; I = M.inverted(); lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap")
    n = I.to_3x3(); arr = [(n @ p.normal).z < -.25 for p in o.data.polygons for _ in range(p.loop_total)]
    for l, d in zip(o.data.loops, arr):
        p = I @ o.data.vertices[l.vertex_index].co; p.x, p.y = -p.x if d and dos == "u" else p.x, -p.y if d and dos == "v" else p.y
        if d and dos == "coin":
            p.x, p.y, p.z = -.455 * w + .07 * p.x, .455 * h + .07 * p.y, 0
        u, v = min(.99, max(.01, (p.x + p.z * .22) / w + .5)), min(.99, max(.01, (p.y + p.z * .13) / h + .5)); lay.data[l.index].uv = ((x + u * a) / taille, 1 - (y + (1 - v) * b) / taille)
    o["uv"] = 1; return o


def feuille_journal(w, h, page, f, nu=26, nv=36, ep=.0003):
    """A folded sheet, w x h, z = f(x, y) or a full transform of the points. page: 1 front, 0 back."""
    V, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; V.append(tuple(f((u - .5) * w, (v - .5) * h))); U.append(((u * .996 + .002 + page) / 2, v * .690 + .002))
    m = nu + 1; o = make("journal", V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nv) for i in range(nu)], "journal_1989", True, U); mo = o.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = ep, 0; apply(o); lay = o.data.uv_layers.active
    for p in o.data.polygons[nu * nv:2 * nu * nv]:                            # the other side carries the other page, the right way round
        for l in p.loop_indices:
            x, y = lay.data[l].uv; lay.data[l].uv = ((1 - (x * 2 - page) + 1 - page) / 2, y)
    return lisser(o, 80)


@objet((SX1 - .14, MIR[0] - .03, MIR[2] - .06), (SX1 - .002, MIR[1] + .03, MIR[3] + .05), (5.70, 2.78, 1.52), (SX1, 2.95, 1.56), (5.5, 2.7, 2.1), haut=True, angle=30, expo=.5)
def journal_miroir():
    """The mirror over the basin, covered in haste with a newspaper and brown tape. One corner has come away."""
    y0, y1, z0, z1 = MIR; w, h = y1 - y0, z1 - z0; G = Matrix(((0, 0, -1, SX1 - TU), (-1, 0, 0, (y0 + y1) / 2), (0, 1, 0, (z0 + z1) / 2), (0, 0, 0, 1))); g = plaque([rrect(w, h, .006, 2)], .0050, .0016, "miroir_pique"); g.data.transform(Tr(0, 0, .0035)); lay = g.data.uv_layers.active
    for l in g.data.loops:
        v = g.data.vertices[l.vertex_index].co; lay.data[l.index].uv = (v.x / .62 + .5, v.y / .62 + .5)
    g["uv"] = 1; o = [g]
    for a in (-.13, .13):
        for s in (-1, 1):
            o += [box((.022, .013, .0016), (a, s * (h / 2 - .002), .0070), "chrome", bev=.0004), box((.022, .0016, .0080), (a, s * (h / 2 + .0040), .0035), "chrome", bev=.0004)]
    P = [Piece("miroir_eau", poser(o, M=G), masse=2.1, son="verre", note="miroir du lavabo, piqué ; à ne montrer que si le journal est arraché")]
    R_ = .052; n = Vector((-.62, -.785)).normalized(); c0 = Vector((-.205, -.285)) - n * .150; r = random.Random(441)
    def f(x, y):
        z = .0092 + .0022 * noise.noise(Vector((x * 9, y * 9, 1))) + .0016 * abs(noise.noise(Vector((x * 26, y * 20, 4)))) + .0020 * math.exp(-(y / .012) ** 2) + .005 * math.exp(-((x - .05) / .10) ** 2 - ((y + .05) / .16) ** 2); q = (Vector((x, y)) - c0).dot(n)
        if q > 0:
            a = q / R_; t = min(a, 2.15); d = R_ * math.sin(t) + max(0, a - 2.15) * R_ * math.cos(2.15); zz = R_ * (1 - math.cos(t)) + max(0, a - 2.15) * R_ * math.sin(2.15); x, y, z = x + n.x * (d - q), y + n.y * (d - q), z + zz * .92
        return x, y, z
    j = [feuille_journal(.415, .577, 1, f)]
    for x, y, a, l in ((-.200, .283, .72, .080), (.198, .280, -.80, .075), (.203, -.268, .75, .078), (.01, .290, 1.52, .062)):   # brown tape, its corners lifting
        n_ = 7; V, U = [], []; tw = .024; X, Y, W_, H_ = PAPIERS_E["kraft"]
        for i in range(n_ + 1):
            for k in (-1, 1):
                p = Vector((x + (i / n_ - .5) * l * math.cos(a) - k * tw / 2 * math.sin(a), y + (i / n_ - .5) * l * math.sin(a) + k * tw / 2 * math.cos(a))); dedans = abs(p.x) < .2075 and abs(p.y) < .2885; z = max(f(p.x, p.y)[2] + .0006, .0096) if dedans else (.0082 if abs(p.x) < w / 2 and abs(p.y) < h / 2 else .0030); V.append((p.x, p.y, z + .0030 * (i in (0, n_)) * r.random())); U.append(((X + (i / n_) * W_ * .3) / 2048, 1 - (Y + (k + 1.2) * 40) / 2048))
        q = make("scotch", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::1] for i in range(n_)], "papiers_eau", True, U)
        if sum(p.normal.z for p in q.data.polygons) < 0:
            q.data.flip_normals()
        mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0003, 1; apply(q); j.append(q)
    P.append(Piece("journal_miroir", poser(j, M=G), "libre", masse=.05, son="papier", note="journal du 15 novembre 1989, posé pour le deuil : à arracher ; le bruit s'entend de loin", contact=("miroir_eau",))); return P


TAB = (LY, 1.135)                                              # glass shelf: middle, top


@objet((SX1 - .17, LY - .24, TAB[1] - .06), (SX1 - .002, LY + .24, TAB[1] + .17), (6.05, 2.66, 1.42), (6.98, 2.95, 1.16), (5.7, 2.6, 2.1), angle=26, expo=.5)
def tablette():
    """Glass shelf and what an old woman keeps on it: her teeth in a glass, a brush, a tube squeezed flat, a tin of powder."""
    xb = SX1 - TU; zt = TAB[1]; xm = xb - .070; q = plaque([rrect(.115, .420, .010, 3)], .0060, .0012, "verre_vitre"); q.data.transform(Tr(xb - .0640, LY, zt - .003)); o = [q]
    for s in (-1, 1):
        y = LY + s * .150; o += [tour(arrondi([(.017, 0), (.017, .003), (.008, .008), (.0065, .014)], .002, 2), "chrome", 18, (xb, y, zt - .010), (0, -PI / 2, 0)), tube([(xb - .012, y, zt - .0105), (xb - .108, y, zt - .0105), (xb - .122, y, zt - .008), (xb - .1235, y, zt + .006)], .0040, "chrome", 9)]
    P = [Piece("tablette_lavabo", o, masse=.6, son="verre")]; y = LY + .115; x = xb - .062
    v = [tour(arrondi([(0, .0005), (.026, .0005), (.029, .002), (.0335, .088), (.0345, .090), (.0322, .090), (.0275, .007), (0, .006)], [0, .001, .002, .001, .001, .001, .003, 0], 2), "verre_vitre", 32, (x, y, zt))]; P.append(Piece("verre_dentier", v, "libre", masse=.16, son="verre", contact=("tablette_lavabo",)))
    P.append(Piece("eau_dentier", [tour([(.0310, .0605), (0, .0600)], "eau_flaque", 26, (x, y, zt))], "libre", masse=.08, son="eau", note="solidaire du verre ; eau trouble", contact=("verre_dentier",)))
    d = []; A = lambda t, k=1.0: (.0195 * k * math.cos(t), .0250 * k * math.sin(t) - .006)
    def gen(x, y, z):
        a = np.arctan2(y + .006, x); e = np.hypot(x / .0195, (y + .006) / .0250); r_ = (e - 1) * .021; h = np.hypot(np.maximum(0, np.abs(r_) - .0014), np.maximum(0, np.abs(z - .004) - .0030)) - .0026; h = np.maximum(h, -(y + .007)); pal = np.maximum(np.maximum((e - 1.0) * .021, np.abs(z - .0062 - .005 * (1 - np.clip(e, 0, 1) ** 2)) - .0011), -(y + .007)); return sunion(h, pal, .002)
    d.append(solide(gen, (-.027, -.010, -.004), (.027, .026, .016), .0014, "resine_rose", 1100, "gencive"))
    for i in range(14):
        t = PI * (i + .5) / 14; c = abs(i - 6.5); w = .0062 if c < 1 else .0050 if c < 3 else .0056; h = .0085 if c < 2 else .0074; a = A(t, 1.02); q = box((.0040 + .0022 * (c > 3), w * .94, h), (0, 0, 0), "os_vieux", bev=.0014, seg=2); q.data.transform(Tr(a[0], a[1], -.0030) @ Rz(math.atan2(math.sin(t) * .0195, math.cos(t) * .0250))); d.append(q)
    G = Tr(x + .003, y + .002, zt + .0300) @ Rz(2.3) @ Rx(1.02) @ Ry(.22); P.append(Piece("dentier", poser(d, M=G), "libre", masse=.02, son="os", note="dans le verre ; il manque une dent d'un regard à l'autre (à scripter)", contact=("verre_dentier", "eau_dentier")))
    # toothbrush, tube, powder
    b = [tube(spline([(0, 0, 0), (.05, 0, .0012), (.10, 0, .0004), (.135, 0, .0010), (.165, 0, .0016)], 5), [.0030, .0042, .0046, .0046, .0044, .0044, .0042, .0040, .0036, .0032, .0028, .0026, .0026, .0028, .0034, .0040, .0044, .0044, .0044, .0042, .0036], "plastique_vert", 10, flat=1.0)]; rr = random.Random(451)
    for i in range(9):
        for k in (-1, 0, 1):
            a = rr.uniform(-.35, .35) + k * .30; b.append(box((.0024, .0022, .0095), (.139 + i * .0031, k * .0023 + .0040 * math.sin(a), .0085), "coton_file", (a, rr.uniform(-.25, .25), 0), 0))
    P.append(Piece("brosse_dents", poser(b, M=Tr(xb - .098, LY - .190, zt + .0046) @ Rz(1.42)), "libre", masse=.012, son="plastique", contact=("tablette_lavabo",)))
    L_ = [(0, .0105, .0105), (.004, .0165, .0115), (.020, .0172, .0100), (.055, .0180, .0062), (.090, .0186, .0030), (.118, .0190, .0014), (.128, .0190, .0012)]; R_ = [[(u, w * math.cos(t), max(-.9 * hh, hh * math.sin(t)) + .0016 * math.sin(u * 90) * (hh < .008)) for t in np.linspace(0, 2 * PI, 25)[:-1]] for u, w, hh in L_]; tb = loft(R_, "papiers_eau", (True, True), 40); etiquette(tb, "dentifrice", Tr(.064, 0, 0), .128, .040, dos="v"); q = [tb, box((.007, .039, .0045), (.1295, 0, .0005), "alu", bev=.001), tour(arrondi([(0, -.016), (.0068, -.016), (.0080, -.001), (.0052, 0), (.0052, .004)], .001, 1), "email_blanc", 12, (-.002, 0, .0), (0, PI / 2, 0))]; P.append(Piece("dentifrice", poser(q, M=Tr(xb - .046, LY - .165, zt + .0098) @ Rz(1.72)), "libre", masse=.05, son="tôle", contact=("tablette_lavabo",)))
    bo = [tour(arrondi([(0, 0), (.034, 0), (.036, .002), (.036, .020), (.0372, .020), (.0372, .030), (.034, .032), (0, .0325)], [0, .001, .001, 0, 0, .002, .003, 0], 2), "papiers_eau", 36)]; etiquette(bo[0], "poudre", Matrix.Identity(4), .078, .078, dos="coin"); P.append(Piece("poudre_riz", poser(bo, (xb - .060, LY + .018, zt), .5), "libre", masse=.09, son="tôle", contact=("tablette_lavabo",))); return P


# ------------------------------------------------------------------ curtain and hair
def tringle_():
    y = RY; z = RZ_; x0 = 5.455; g = "zinc_galva"; o = [tube(coude([(SX1 - TU - .001, y, z), (x0, y, z), (x0, SY0 + TU + .001, z)], .10, 7), .0095, g, 12)]; o += [tour(arrondi([(.028, 0), (.028, .003), (.014, .008), (.0110, .014)], .002, 2), g, 18, (SX1 - TU, y, z), (0, -PI / 2, 0)), tour(arrondi([(.028, 0), (.028, .003), (.014, .008), (.0110, .014)], .002, 2), g, 18, (x0, SY0 + TU, z), (-PI / 2, 0, 0)), tube([(x0 + .10, y, z + .008), (x0 + .10, y, SH - .003)], .0045, g, 8), tour(arrondi([(.022, -.004), (.022, 0), (.006, .004)], .001, 1), g, 14, (x0 + .10, y, SH - .003), (PI, 0, 0)), tour(arrondi([(.0100, -.008), (.0135, -.006), (.0135, .006), (.0100, .008)], .002, 1), g, 14, (x0 + .10, y, z), (0, PI / 2, 0))]; return o


def pan_rideau(x0, x1, plis, amp, graine, rappel=0):
    r = random.Random(graine); q = rideau(x0, x1, .150, RZ_ - .034, RY, plis, amp, graine, "toile_bain", 1.32, plis * 9, 20, .0010, bas=.010); V = q.data.vertices; o = [q]
    for v in V:                                                                # it clings to the outside of the bath below the rim
        z = v.co.z; k = max(0, min(1, (.66 - z) / .10)); v.co.y = max(v.co.y, BY + .352 + .010) if z < .68 else v.co.y
        v.co.x = min(v.co.x, SX1 - TU - .003)
    n = 12; tops = sorted((v.co.copy() for v in V if v.co.z > RZ_ - .045), key=lambda p: p.x)
    for i in range(n):
        p = tops[int((i + .4) / n * len(tops))]; a = r.uniform(-.35, .35); o.append(tube([(p.x + .0190 * math.sin(t) * math.sin(a), RY + .0190 * math.sin(t) * math.cos(a), RZ_ - .0105 + .0215 * math.cos(t)) for t in np.linspace(0, 2 * PI, 17)], .0016, "laiton", 5, cap=False)); o.append(tour(arrondi([(.0050, -.0016), (.0085, -.0012), (.0085, .0012), (.0050, .0016)], .0006, 1), "laiton", 12, (p.x, p.y, RZ_ - .0440 + .003), (PI / 2, 0, 0)))
    return o


@objet((5.42, SY0 - .002, .13), (SX1, RY + .10, SH + .002), (5.05, 3.35, 1.50), (6.25, 2.30, 1.05), (5.4, 3.1, 2.3), haut=False, angle=62, expo=.5)
def rideau_bain():
    """Oilcloth curtain printed with fish, drawn across the far half of the bath. The moon comes from behind it."""
    return [Piece("tringle_bain", tringle_(), son="métal"), Piece("rideau_bain", pan_rideau(6.02, 7.035, 8, .034, 21), "ouvrant", (7.035, RY, RZ_), (1, 0, 0), .60, False, .9, "tissu", "tiré sur la moitié de la baignoire ; à simuler comme un tissu tenu par ses anneaux, ou à échanger avec rideau_bain_ouvert ; laisse passer la lumière : une ombre peut s'y dessiner", contact=("tringle_bain", "baignoire", "rideau_bain"))]


@objet((6.60, RY - .12, .13), (SX1, RY + .13, 2.05), (5.35, 3.30, 1.45), (6.75, 2.32, 1.05), (5.4, 3.1, 2.3), haut=True, angle=44, expo=.5, fond=("tringle_bain",))
def rideau_bain_ouvert():
    return [Piece("rideau_bain_ouvert", pan_rideau(6.70, 7.030, 8, .062, 22), "rechange", masse=.9, son="tissu", note="rideau_bain, une fois tiré")]


def trous_grille():
    """Middles of the holes of the floor grating (see eau_sol)."""
    return [(piece_eau.SIPH[0] + q * math.cos(a), piece_eau.SIPH[1] + q * math.sin(a)) for q, n in ((.018, 5), (.038, 10)) for a in np.arange(n) * 2 * PI / n + q * 9]


def sol_cheveux(lo, hi, h=.004):
    """Heights of the floor and of its grating on a grid."""
    X, Y = np.arange(lo[0], hi[0] + h, h), np.arange(lo[1], hi[1] + h, h); gx, gy = np.meshgrid(X, Y, indexing="ij"); Z = np.asarray(piece_eau.sol_eau(gx, gy), float); d = np.hypot(gx - piece_eau.SIPH[0], gy - piece_eau.SIPH[1]); z0 = float(piece_eau.sol_eau(*piece_eau.SIPH)) + .0032; Z = np.where(d < .0675, np.maximum(Z, z0 + np.where(d < .052, .0040, .0046) * np.clip((.0675 - d) / .004, 0, 1)), Z); return Z, np.array(lo[:2], float), h


@objet((5.50, 1.86, -.05), (6.30, 2.95, .64), (5.05, 3.30, 1.12), (5.90, 2.42, .26), (5.3, 3.0, 2.2), angle=42, expo=.6)
def cheveux_bonde():
    """Wet black hair. It comes up from the waste of the bath, slides over the rim in separate hanks, trails over the tiles and goes down the grating."""
    from meches import Chevelure, champ_distance, tomber, lisse_, fin, lire, sol_
    r = random.Random(1989); B_ = charger("salle_eau", ("baignoire",)); lo, hi = (5.52, 1.86, .09), (6.28, 2.44, .64); D, od, hd = champ_distance(B_, lo, hi); [bpy.data.objects.remove(o) for o in B_]; S_, os_, hs = sol_cheveux((5.40, 2.05), (6.45, 3.00)); T = trous_grille(); zs = lambda x, y: float(sol_(S_, os_, hs, x, y)); gx, gy = piece_eau.SIPH
    def bord(x, a, z):
        """Point on the outline of the bath: a outside the inner edge of the rim, at that height."""
        return (x, BY + (.305 + a) * (1 - min(.98, abs(x - BX) / (.705 + a)) ** 3) ** (1 / 3), z)
    # hanks: x on the rim, spread, number of locks, thickness, where they reach the floor, swirl round the drain, bow of the path
    CLANS = [(5.845, .019, 17, .95, (5.830, 2.335), 1.5, .07), (5.896, .014, 12, .88, (5.905, 2.350), .9, -.05), (5.785, .013, 9, .80, (5.760, 2.325), 2.2, .12), (5.951, .011, 7, .72, (5.990, 2.340), -1.2, -.10), (5.722, .008, 5, .62, (5.690, 2.315), 2.6, .16), (5.995, .004, 2, .50, (6.030, 2.33), -1.6, -.12)]; C, RR, CL, SORTE = [], [], [], []
    for c, (xr, et, nb_, ep, (xf, yf), tour_, arc) in enumerate(CLANS):
        ph = [r.uniform(0, 6.28) for _ in range(4)]
        for k in range(nb_):
            u = ((k * .618034 + c * .37) % 1 * 2 - 1) * 1.7 + r.gauss(0, .12); x0 = xr + et * u; la = (k * 5 % 3) * .0034 * ep * (1 - .25 * abs(u)); bi = r.gauss(0, .011) + .006 * math.sin(c * 2.1); sorte = 0 if k < nb_ * .42 else r.choice((0, 1, 1, 2, 2)); ici = c; xf, yf = CLANS[c][4]; Q = [(BX - .50 + r.gauss(0, .006), BY + r.gauss(0, .006), .136), (BX - .47 + r.gauss(0, .02), BY + .06 + r.gauss(0, .02), .20), (x0 * .6 + 5.80 * .4, 2.085 + r.gauss(0, .012), .31), (x0 - .01, bord(x0, -.055, 0)[1], .420), bord(x0 - bi * 1.3, -.018 - la, .500), bord(x0 - bi, -.007 - la, .570), bord(x0 - bi * .75, .005 - la * .7, .5975 + la * .7), bord(x0 - bi * .5, .020, .6005 + la), bord(x0 - bi * .22, .036 + la * .7, .5985 + la * .7), bord(x0 + .003, .0495 + la, .5830), bord(x0 + .003, .0512 + la, .5650)]; yl = Q[-1][1] + .001
            if sorte == 2:                                                     # stops short: a point that drips
                zb = r.uniform(.10, .42); ici = 50 + len(C) if r.random() < .5 else c; dl = (xr - x0) * r.uniform(.2, .9) + r.gauss(0, .012); Q += [(x0 + .003 + dl * q ** 1.3, yl, .56 - (.56 - zb) * q) for q in (.33, .66, 1)]
            else:
                if r.random() < .16:                                           # goes over to the next hank
                    ici = max(0, min(len(CLANS) - 1, c + r.choice((-1, 1, 2)))); xf, yf = CLANS[ici][4]
                xa, ya = xf + (x0 - xr) * 1.7 + r.gauss(0, .012), yl + (yf - 2.29) + r.gauss(0, .012); pi_ = CLANS[c][0] + (CLANS[c][4][0] - CLANS[c][0]) * .55; Q += [((x0 + (xa - x0) * q ** 2) * (1 - se) + (pi_ + (x0 - xr) * .28) * se, yl + (ya - yl) * q ** 3, .565 * (1 - q) + .012 * q) for q in (.2, .4, .6, .8, 1) for se in [math.exp(-((q - .62 - .10 * math.sin(c * 1.9)) / .26) ** 2) * (.85 if ici == c else .3)]]; bout = 1.0 if sorte == 0 else r.uniform(.42, .84); h = r.choice(T); L_ = math.hypot(gx - xa, gy - ya); ex, ey = (gx - xa) / L_, (gy - ya) / L_; am = r.uniform(.5, 1.25); va = [r.gauss(0, 1) for _ in range(3)]; n = 26
                for i in range(1, n + 1):
                    t = i / n * bout; l = arc * am * math.sin(PI * t ** .8) + (.030 * math.sin(t * 9 + ph[0] + va[0] * .35) + .016 * math.sin(t * 17 + ph[1] + va[1] * .5)) * min(1, t * 5) * min(1, (1 - t) * 4) + .012 * va[2] * math.sin(PI * t); a = tour_ * max(0, (t - .45) / .55) ** 2; px, py = xa + ex * L_ * t - ey * l - gx, ya + ey * L_ * t + ex * l - gy; f = max(0, (t - .8) / .2); px, py = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a); px, py = gx + px * (1 - f) + (h[0] - gx) * f, gy + py * (1 - f) + (h[1] - gy) * f; Q.append((px, py, zs(px, py) + .006 + .010 * r.random()))
                if sorte == 0:
                    Q += [(h[0], h[1], zs(*h) - .004), (h[0] + r.gauss(0, .002), h[1] + r.gauss(0, .002), zs(*h) - .030)]
                else:                                                          # a free end curls up on the tiles
                    x1, y1, x2, y2 = *Q[-2][:2], *Q[-1][:2]; a = math.atan2(y2 - y1, x2 - x1); g = r.choice((-1, 1)); px, py = x2, y2
                    for i in range(r.randint(4, 11)):
                        a += g * (.18 + .07 * i); px += .012 * math.cos(a); py += .012 * math.sin(a); Q.append((px, py, zs(px, py) + .006))
            P, t = fin(np.array(Q, float), .0115); C.append(P); CL.append(ici); SORTE.append(sorte); RR.append(ep * r.choice((r.uniform(.0018, .0030), r.uniform(.0026, .0048))))
    deb = np.concatenate([[0], np.cumsum([len(p) for p in C])]); P = np.concatenate(C); W = np.ones(len(P)); R = np.concatenate([np.full(len(p), q) for p, q in zip(C, RR)])
    for a, b, s in zip(deb, deb[1:], SORTE):
        W[a:a + 2] = 0; W[a:b][P[a:b, 2] > .572] = 0                            # the water glues it to the rim
        if s == 0:
            W[b - 4:b] = 0
    import time as tm; t0 = tm.time(); P = tomber(P, deb, R, W, np.array(CL), D, od, hd, S_, os_, hs, 220, 26, .016, EAU_Z)
    def normale(Q):
        N, pr = np.zeros((len(Q), 3)), np.zeros(len(Q))
        for i, q in enumerate(Q):
            s, a, b, c = lire(D, od, hd, *q); z = q[2] - zs(q[0], q[1]); k, m = max(0, 1 - max(0, s) / .016), max(0, 1 - max(0, z) / .016); N[i] = np.array((a, b, c)) * k + np.array((0, 0, 1)) * m; pr[i] = max(k, m)
        return N, pr
    print("mèches posées : %.0f s" % (tm.time() - t0), len(C), "|", len(P), "points", flush=True); G = Chevelure(normale, 7); LIGNES = []
    for a, b, rr, s in zip(deb, deb[1:], RR, SORTE):
        q = P[a:b]; k = np.clip((.07 - q[:, 2]) / .04, 0, 1)[:, None] * (np.hypot(q[:, 0] - gx, q[:, 1] - gy) > .05)[:, None]; k = lisse_(k * 1.0, 3); q = lisse_(q, 2) * (1 - k) + lisse_(q, 9) * k; q, t = fin(q, .006); n = len(q); u = t / t[-1]; eau = np.clip((q[:, 2] - .30) / .10, 0, 1) if s == 9 else 1; e = rr * np.interp(u, [0, .1, .5, .85, 1], [.7, 1, 1, .85 if s == 0 else .55, .45 if s == 0 else .06]) * (1 + .18 * np.sin(t * 23 + a)); k = q[:, 2] > .43
        i0 = max(0, int(np.argmax(k)) - 14); G.boucle(q[:i0 + 2], e[:i0 + 2], 2, .0016); et_ = lisse_(np.clip((.045 - q[:, 2]) / .03, 0, 1) * np.clip((np.hypot(q[:, 0] - gx, q[:, 1] - gy) - .045) / .05, 0, 1), 4); G.boucle(q[i0:], e[i0:], 7 if rr > .0030 else 5 if rr > .0022 else 4, etale=et_[i0:]); LIGNES.append((CL[len(LIGNES)], s, q[i0:]))
    gouttes = [q for a, b, s, q in zip(deb, deb[1:], SORTE, [P[b - 1] for b in deb[1:]]) if s == 2 and q[2] > .05]
    # fine hairs between the locks: a veil on the way down, a film on the tiles
    def dehors(Q):
        Q = Q.copy()
        for i, q in enumerate(Q):
            for _ in range(3):
                d_, a, b, c = lire(D, od, hd, *q)
                if d_ < .0012:
                    q += np.array((a, b, c)) * (.0012 - d_)
            q[2] = max(q[2], zs(q[0], q[1]) + .0011)
        return lisse_(Q, 1)
    for c in sorted(set(CL)):
        G_ = [q for k, s, q in LIGNES if k == c and s != 2]
        for k in range(int(len(G_) * 3.4) if len(G_) > 1 else 0):
            a, b = r.sample(G_, 2); u0 = r.choice((0, 0, r.uniform(.05, .6))); G.voile(a, b, r.uniform(.006, .013), dehors, (u0, min(1, u0 + r.uniform(.22, .62))))
    # hairs alone: glued to the enamel by the water, lying in curls on the tiles
    def pose(x, y, z):
        for _ in range(3):
            s, a, b, c = lire(D, od, hd, x, y, z); k = .0007 - s; x, y, z = x + a * k, y + b * k, z + c * k
        return x, y, z
    for k in range(46):
        x, z, a, L = r.gauss(5.85, .085), .602, -PI / 2, []; y = bord(x, .020, 0)[1]; f1, f2, p1, p2 = r.uniform(.4, 1.3), r.uniform(1, 3), r.uniform(0, 6.28), r.uniform(0, 6.28); z = .565; lon = r.uniform(.10, .42); s = 0
        while s < lon and z > .16:
            a = -PI / 2 + f1 * math.sin(s * 22 + p1) + .5 * math.sin(s * 9 * f2 + p2); s += .006; x += .006 * math.cos(a); z += .006 * math.sin(a); y = bord(x, .075, 0)[1]
            for _ in range(14):                                                # back towards the wall of the bath
                dd = lire(D, od, hd, x, y, z)[0]; y -= max(-.01, min(.02, dd - .0007))
            L.append((x, y, z))
        p, t = fin(lisse_(np.array(L), 3), .005); (G.cheveu(p, r.uniform(.00022, .00040)) if k % 3 else G.ruban(p, r.uniform(.006, .011), col=r.choice((2, 3, 3))))
    for k in range(64):
        t0 = r.random(); a0 = r.uniform(0, 6.28); d = abs(r.gauss(0, .07)); x, y = 5.86 + (gx - 5.86) * t0 + d * math.cos(a0), 2.36 + (gy - 2.36) * t0 + d * math.sin(a0) * .7; a, cb, L = r.uniform(0, 6.28), r.gauss(0, 9), []; dc = r.gauss(0, 60)
        for i in range(r.randint(16, 52)):
            L.append((x, y, zs(x, y) + .0010)); cb += dc * .005 + r.gauss(0, 1.6); cb = max(-42, min(42, cb)); a += cb * .005; x += .005 * math.cos(a); y += .005 * math.sin(a)
        if min(q[1] for q in L) > 2.20:
            p = lisse_(np.array(L), 2); (G.cheveu(p, r.uniform(.00022, .00042)) if k % 4 else G.ruban(p, r.uniform(.007, .012), col=r.choice((2, 3))))
    o, o2 = G.objet("bord", lambda c: c[2] > .10), G.objet("sol", lambda c: c[2] <= .10); f = nappe("film", lambda x, y: sol_eau_film(x, y), lignes(5.52, 6.24, .06), lignes(2.17, 2.82, .06), "eau_repandue", uvs=1.0)
    for l in f.data.uv_layers.active.data:                                     # the film runs from the bath to the grating
        x, y = l.uv; l.uv = ((x - 5.48) / .80, (y - 2.14) / .72)
    f = [lisser(f, 180)] + [tour(arrondi([(0, -.0062), (.0022, -.0052), (.0027, -.0032), (.0016, -.0006), (0, .0010)], [0, .001, .001, .001, 0], 2), "eau_source", 10, tuple(q)) for q in gouttes]
    return [Piece("cheveux_bonde", [o], son="mou", note="cheveux : sortent de la bonde de la baignoire et passent le bord ; à cacher au premier passage, avec cheveux_grille et eau_cheveux, si on veut qu'ils soient venus ensuite"), Piece("cheveux_grille", [o2], son="mou", note="la suite de cheveux_bonde, sur le carrelage, jusque dans la grille"), Piece("eau_cheveux", f, son="eau", note="eau qui a coulé avec les cheveux, et gouttes au bout des mèches ; décalque translucide, sans collision")]


def sol_eau_film(x, y):
    return piece_eau.sol_eau(x, y) + .0016


@objet((BX - .71, BY - .30, EAU_Z - .06), (BX + .71, BY + .30, EAU_Z + .02), (5.42, 2.85, 1.32), (6.02, 1.95, .43), (5.5, 2.9, 2.2), angle=40, expo=.6, fond=("baignoire", "eau_baignoire", "cheveux_bonde"))
def cheveux_eau():
    """The same hair spread on the black water, all round one point, as if a head were just below."""
    from meches import Chevelure, lisse_, fin
    r = random.Random(77); N_ = np.array(BAIN); f = lambda c: float(np.interp(.30, N_[:, 4], N_[:, c])); at, ah, b = f(1) - .012, f(2) - .012, f(3) - .012; cx, cy = 6.075 - BX, 1.900 - BY; dedans = lambda x, y: (abs(x) / (at if x < 0 else ah)) ** 3 + (abs(y) / b) ** 3
    G = Chevelure(lambda Q: (np.tile(np.array((0, 0, 1.0)), (len(Q), 1)), np.ones(len(Q))), 5); n1, n2, n3 = 30, 120, 44
    for k in range(n1 + n2 + n3):
        a = 2 * PI * (k * .618034) + r.gauss(0, .12); R0 = r.uniform(.002, .022); x, y = cx + R0 * math.cos(a), cy + R0 * math.sin(a) * .9; lon = r.uniform(.20, .52) if k < n1 + n2 else r.uniform(.25, .62); L, s = [], 0; g = r.gauss(.5, .5)
        while s < lon:
            q = noise.noise(Vector((x * 5.5, y * 5.5, 3))) * 2.4 + noise.noise(Vector((x * 13, y * 13, 9 + k * .02))) * 1.1; u = Vector((x - cx, y - cy)); vers = math.atan2(u.y, u.x) + g * min(1, s * 5); dx, dy = math.cos(vers + q * min(1, s * 6)), math.sin(vers + q * min(1, s * 6)); dx -= .55 * min(1, s * 4) * (1 if x > -.55 else 0); e = dedans(x, y)
            if e > .55:                                                        # turned along the enamel
                gxn, gyn = 3 * abs(x) ** 2 * (1 if x > 0 else -1) / (at if x < 0 else ah) ** 3, 3 * abs(y) ** 2 * (1 if y > 0 else -1) / b ** 3; l = math.hypot(gxn, gyn) + 1e-9; gxn, gyn = gxn / l, gyn / l; k_ = max(0, dx * gxn + dy * gyn) * min(1.25, (e - .55) / .30); dx -= gxn * k_; dy -= gyn * k_
            l = math.hypot(dx, dy) + 1e-9; x += .006 * dx / l; y += .006 * dy / l; s += .006; L.append((BX + x, BY + y, 0))
        P = lisse_(np.array(L), 6); t = np.arange(len(P)) * .006; P[:, 2] = EAU_Z + .0016 - .024 * np.clip(1 - t / .030, 0, 1) ** 1.6 + .0022 * (k % 5) / 5 + .0007 * np.sin(t * 30 + k); u = t / t[-1]
        if k < n1:
            G.boucle(P, r.uniform(.0028, .0050) * np.interp(u, [0, .15, .6, 1], [1, 1, .7, .05]), 4, .0011, coeur=.45)
        elif k < n1 + n2:
            G.ruban(P, r.uniform(.012, .030) * np.interp(u, [0, .2, 1], [.25, .8, 1]), col=r.choice((0, 0, 1, 1, 2)), tol=.0012)
        else:
            G.cheveu(P, r.uniform(.00022, .0004), .0010)
    return [Piece("cheveux_eau", [G.objet("nappe")], son="mou", note="flotte sur l'eau noire, autour d'un point où rien ne se voit ; descend avec eau_baignoire, jusqu'à z = 0,20 au plus")]


# ------------------------------------------------------------------ small things
@objet((5.16, 2.20, -.004), (5.60, 2.64, .46), (6.02, 3.10, .95), (5.38, 2.43, .25), (5.9, 2.9, 1.9), angle=28, expo=.6)
def tabouret_bain():
    """Low stool, copper bowl, black soap in its jar, washing clay, crape glove: the bath of the old days."""
    x, y = 5.375, 2.425; m = "bois_mouille"; r = random.Random(471); o = [solide(lambda a, b, c: np.maximum(np.hypot(a, b) - .142 + .004 * bruit(a, b, 0 * c, 9), np.abs(c - .272) - .015 + .006 * np.exp(-(a * a + b * b) / .008) * (c > .272)) - .003 + .0005 * bruit(a, b, c, 22), (-.155, -.155, .248), (.155, .155, .296), .0050, m, 2600, "assise")]
    for a in (.5, 2.6, 4.7):
        c, s = math.cos(a), math.sin(a); o.append(rondin((.150 * c, .150 * s, .004), (.090 * c, .090 * s, .262), .015, .013, int(a * 10), m, 9, 9, .3, 0)); dz = -min(v.co.z for v in o[-1].data.vertices); o[-1].data.transform(Tr(0, 0, dz))
    P = [Piece("tabouret_bain", poser(o, (x, y, float(piece_eau.sol_eau(x, y)) + .0004)), "libre", masse=1.8, son="bois")]; zt = float(piece_eau.sol_eau(x, y)) + max(v.co.z for v in o[0].data.vertices) * 0 + .2865
    t = [tour(arrondi([(0, .0015), (.030, .0015), (.050, .010), (.072, .036), (.080, .056), (.083, .057), (.0825, .0590), (.0780, .0580), (.070, .037), (.048, .0125), (.029, .0040), (0, .0040)], [0, .004, .012, .02, .002, .001, .001, .002, .02, .012, .004, 0], 3), "cuivre_grave", 44)]; lay = t[0].data.uv_layers.active                       # engraved in the round, like the tray
    for p in t[0].data.polygons:
        t0 = math.atan2(p.center.y, p.center.x)
        for l in p.loop_indices:
            v = t[0].data.vertices[t[0].data.loops[l].vertex_index].co; r_ = math.hypot(v.x, v.y); a = math.atan2(v.y, v.x) if r_ > 1e-5 else t0; a += 2 * PI * round((t0 - a) / (2 * PI)); lay.data[l].uv = (6 * a / (2 * PI), min(.985, (r_ + .62 * v.z) / .120))
    t[0]["uv"] = 1; P.append(Piece("tassa_cuivre", poser(t, (x - .045, y + .030, zt)), "libre", masse=.32, son="cuivre", note="bol à verser l'eau", contact=("tabouret_bain",)))
    s = solide(lambda a, b, c: rbox(a, b, c, (0, 0, .0175), (.031, .022, .015), .008) + .0012 * bruit(a, b, c, 60) + .0025 * np.exp(-(a / .022) ** 2 - (b / .014) ** 2) * (c > .02), (-.038, -.028, .001), (.038, .028, .036), .0030, "papiers_eau", 700, "savon"); etiquette(s, "savon", Matrix.Identity(4), .10, .075); P.append(Piece("savon_bain", poser([s], (x + .062, y + .058, zt - .0006), .7), "libre", masse=.09, son="mou", note="entamé, sec, un cheveu dessus", contact=("tabouret_bain",)))
    b = [(rrect(.084, .044, .004, 2), 0), (rrect(.086, .046, .005, 2), .004), (rrect(.086, .046, .005, 2), .070), (rrect(.080, .034, .004, 2), .088), (rrect(.080, .008, .003, 2), .100), (rrect(.080, .004, .0015, 2), .112)]; q = loft([[(u, v + .004 * math.sin(z * 60), z) for u, v in p] for p, z in b], "papiers_eau", (True, True), 40); etiquette(q, "ghassoul", Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, .050), (0, 0, 0, 1))), .092, .112); P.append(Piece("ghassoul", poser([q], (x + .030, y - .070, zt - .0002), .95 + PI / 2), "libre", masse=.2, son="papier", note="terre à laver les cheveux", contact=("tabouret_bain",))); return P


def au_fil(o, long_, k):
    """Texture laid with the grain along the board (0: along X, 1: along Y), every board cut from another place."""
    me = o.data; T = SIZE[me.materials[0].name.split(".")[0]]; uv = (me.uv_layers.active or me.uv_layers.new(name="UVMap")).data; r = random.Random(k); du, dv = r.random(), r.random(); w = 1 - long_
    for p in me.polygons:
        n = [abs(c) for c in p.normal]; bout = n[long_] > .7
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (c[w] / T + du, c.z / T + dv) if bout else ((c.z if n[w] > n[2] else c[w]) / T + du, c[long_] / T + dv)
    o["uv"] = 1; return o


@objet((6.16, 2.40, -.03), (6.86, 2.86, .13), (5.55, 3.45, 1.15), (6.50, 2.64, .03), (5.6, 3.2, 2.2), angle=28, expo=.6)
def caillebotis():
    """Duckboard, swollen and black at the ends, and the wooden clogs left on it, side by side, facing the bath."""
    cx, cy = 6.50, 2.625; r = random.Random(481); o = []; W, D = .62, .40; base = min(float(piece_eau.sol_eau(cx + a, cy + b)) for a in (-.3, 0, .3) for b in (-.17, .17)) + .0010
    for s in (-1, 0, 1):
        o.append(au_fil(planche(.040, D - .02, .022, (cx + s * .245, cy, base + .0125), "bois_mouille", .003, .002), 1, 60 + s))
    for i in range(8):
        y = cy - D / 2 + .024 + i * (D - .048) / 7; w = r.uniform(.034, .039); o.append(au_fil(planche(W + r.uniform(-.012, .008), w, .0135, (cx + r.uniform(-.004, .004), y, base + .0305), "bois_mouille", .0030, .0022, (r.uniform(-.02, .02), 0, r.uniform(-.008, .008))), 0, 70 + i)); o += [tour(arrondi([(.0034, 0), (.0028, .0010), (0, .0014)], .0005, 1), "fer_rouille", 7, (cx + s * .245 + r.uniform(-.006, .006), y, base + .0372)) for s in (-1, 0, 1)]
    P = [Piece("caillebotis", o, "libre", masse=3.2, son="bois")]; zt = base + .0378
    for n, s in (("g", -1), ("d", 1)):
        def f(x, y, z, s=s):
            t = np.clip((y + .115) / .230, 0, 1); w = .0400 - .0105 * np.exp(-((t - .42) / .16) ** 2) - .012 * np.clip((t - .84) / .16, 0, 1) ** 2 - .008 * np.clip((.12 - t) / .12, 0, 1) ** 2; mid = s * .006 * np.sin(t * 3.1); d = np.maximum(np.abs(x - mid) - w, np.abs(y) - .115); d = np.where((np.abs(x - mid) > w - .02) & (np.abs(y) > .095), np.hypot(np.maximum(0, np.abs(x - mid) - w + .02), np.maximum(0, np.abs(y) - .095)) - .02, d); haut = .040 + .004 * np.cos(t * 6); bas = np.where((t > .36) & (t < .60), .022, 0); d = np.maximum(d, z - haut + .0028 * np.exp(-((x - mid) / .025) ** 2 - ((t - .15) / .12) ** 2) + .0024 * np.exp(-((x - mid) / .03) ** 2 - ((t - .78) / .12) ** 2)); return np.maximum(d, bas - z) - .0010 + .0005 * bruit(x, y, z, 50)
        c = [solide(f, (-.052, -.120, -.002), (.052, .120, .048), .0050, "bois_vieux", 1500, "sabot")]; V, U = [], []; nb = 14
        for i in range(nb + 1):                                                # strap: a piece of old tyre, nailed
            a = PI * i / nb
            for k in range(4):
                y = .018 + (k / 3 - .5) * .044 + .006 * math.sin(a) * 1; V.append((s * .004 + (.0415 - .002 * abs(k - 1.5)) * math.cos(a), y, .030 + .044 * math.sin(a) ** .8 + .0015 * k)); U.append((i * .0095 / .3, k * .015 / .3))
        q = make("bride", V, [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(nb) for k in range(3)], "caoutchouc", True, U); mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0030, 0; apply(q); lisser(q, 50); c.append(q); c += [tour(arrondi([(.0040, 0), (.0030, .0014), (0, .0018)], .0006, 1), "laiton", 8, (s * .004 + e * .0430, .008 + k * .020, .0335), (0, e * PI / 2, 0)) for e in (-1, 1) for k in (0, 1)]
        P.append(Piece("sabot_bain_" + n, poser(c, M=Tr(cx + .06 + s * .056, cy + .012 * s, zt + .0008) @ Rz(PI + s * .05)), "libre", masse=.3, son="bois", note="claquettes de bois (qabqab) : le claquement qu'on entend derrière la porte", contact=("caillebotis",)))
    return P


ETB = (6.455, 6.985, 1.655)                                    # shelf on the wall of the door: x0, x1, top


@objet((6.40, SY1 - .21, 1.03), (7.04, SY1 + .002, 1.95), (6.02, 2.40, 1.62), (6.72, 3.55, 1.50), (6.0, 2.3, 2.3), haut=True, angle=38, expo=.5)
def etagere_bain():
    """Blue plank on two irons: washing powder, bleach; under it a rail and a striped fouta gone stiff."""
    x0, x1, zt = ETB; yb = SY1 - .001; o = [planche(x1 - x0, .150, .020, ((x0 + x1) / 2, yb - .080, zt - .010), "bois_bleu", .003, .0015)]
    for x in (x0 + .07, x1 - .07):
        o += [box((.020, .004, .130), (x, yb - .003, zt - .085), "fer_rouille", bev=.001), box((.020, .120, .004), (x, yb - .063, zt - .0220), "fer_rouille", bev=.001), tube([(x, yb - .006, zt - .135), (x, yb - .050, zt - .090), (x, yb - .112, zt - .026)], .0042, "fer_rouille", 7)]
    zr = 1.435; o += [tube([(x0 + .02, yb - .066, zr), (x1 - .02, yb - .066, zr)], .0070, "zinc_galva", 10)] + [q for x in (x0 + .030, x1 - .030) for q in (tube([(x, yb - .010, zr), (x, yb - .066, zr)], .0060, "zinc_galva", 9), tour(arrondi([(.019, 0), (.019, .003), (.009, .007)], .002, 1), "zinc_galva", 14, (x, yb - TU, zr), (PI / 2, 0, 0)))]
    P = [Piece("etagere_bain", o, masse=2.0, son="bois")]; b = loft([[(u, v, z) for u, v in rrect(.150 - 2 * i, .062 - 2 * i, .0025, 1)] for i, z in ((.0008, 0), (0, .0012), (0, .2050), (.0008, .2065))], "papiers_eau", (True, True), 34); G = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, .103), (0, 0, 0, 1))); etiquette(b, "lessive", G, .150, .2065); lay = b.data.uv_layers.active; X, Y, a, h = PAPIERS_E["lessive_cote"]
    for p in b.data.polygons:
        if abs(p.normal.x) > .7:
            for l in p.loop_indices:
                v = b.data.vertices[b.data.loops[l].vertex_index].co; lay.data[l].uv = ((X + (v.y / .062 + .5) * a * .96 + 3) / 2048, 1 - (Y + (1 - v.z / .2065) * h * .98 + 5) / 2048)
    P.append(Piece("lessive_neigeol", poser([b], (x0 + .115, yb - .085, zt), .12), "libre", masse=.5, son="carton", contact=("etagere_bain",)))
    j = [tour(arrondi([(0, .003), (.032, .003), (.038, 0), (.042, .003), (.0430, .010), (.0430, .165), (.036, .188), (.018, .206), (.0155, .214), (.0155, .226), (0, .226)], [0, .002, .002, .002, .003, .012, .012, .006, .002, .001, 0], 3), "plastique_vert", 34), tour(arrondi([(.0150, .218), (.0185, .219), (.0185, .240), (.0165, .243), (0, .243)], .001, 1), "bakelite_rouge", 18), tube(spline([(.040, 0, .150), (.058, 0, .166), (.056, 0, .196), (.030, 0, .204), (.012, 0, .208)], 5), .0068, "plastique_vert", 9)]; e = []
    n = 16
    V = [(.0434 * math.sin(a), -.0434 * math.cos(a), z) for z in (.040, .130) for a in np.linspace(-1.35, 1.35, n + 1)]; q = make("etiq", V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], "papiers_eau", True, [((PAPIERS_E["javel"][0] + (i % (n + 1)) / n * 418 + 1) / 2048, 1 - (PAPIERS_E["javel"][1] + (1 - i // (n + 1)) * 418 + 1) / 2048) for i in range(2 * n + 2)]); j.append(q); P.append(Piece("javel_clairval", poser(j, (x0 + .300, yb - .082, zt), .2), "libre", masse=.9, son="plastique", contact=("etagere_bain",)))
    # fouta folded over the rail
    w, L1, L2, T = .335, .37, .33, SIZE["fouta_rayee"]; nu, nr = 26, 44; V, U = [], []; xc = (x0 + x1) / 2 - .075; e = .0115
    for s_ in np.linspace(-L1, L2, nr):
        for i in range(nu):
            x = (i / (nu - 1) - .5) * w; q = min(1, max(-1, s_ / (e * 1.6))); f = min(1, max(0, abs(s_) - .03) / .14); pl = f * (.0065 * (1 + math.sin(x * 70 + 1.2 + s_ * 3)) + .004 * (1 + math.sin(x * 131 + s_ * 7))); z = zr - e * .7 * (1 - math.cos(q * PI / 2)) * 1.0 + e * .85 - max(0, abs(s_) - e * 1.6); yy = yb - .066 - (e * math.sin(q * PI / 2) + (pl if s_ > 0 else -min(pl, .012))) * -1 * -1; V.append((xc + x * (1 - .06 * f) + .010 * math.sin(s_ * 9) * f, yy, z)); U.append((x / T + .3, s_ / T + .2))
    q = make("fouta", V, [(j_ * nu + i, j_ * nu + i + 1, (j_ + 1) * nu + i + 1, (j_ + 1) * nu + i) for j_ in range(nr - 1) for i in range(nu - 1)], "fouta_rayee", True, U); mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0028, 0; apply(q); P.append(Piece("fouta_bain", [lisser(q, 80)], "libre", masse=.3, son="tissu", note="encore humide au bout de trois jours", contact=("etagere_bain",))); return P


@objet((6.33, 3.12, -.03), (7.05, 3.60, 1.42), (5.45, 2.35, 1.15), (6.70, 3.40, .55), (5.7, 2.6, 2.2), haut=True, angle=40, expo=.6)
def seau_raclette():
    """Zinc bucket, floor cloth dried on its rim, rubber squeegee in the corner."""
    x, y = 6.490, 3.412; z0 = float(piece_eau.sol_eau(x, y)); m = "zinc_galva"; o = [tour(arrondi([(0, .010), (.090, .010), (.092, 0), (.096, 0), (.098, .012), (.132, .232), (.137, .236), (.1375, .242), (.1320, .244), (.128, .234), (.0935, .016), (0, .014)], [0, .002, .001, .001, .003, .003, .002, .002, .002, .002, .004, 0], 2), m, 44)] + [tour(arrondi([(.108 + k, .075 + k * 6.4), (.111 + k, .078 + k * 6.4), (.1115 + k, .083 + k * 6.4), (.109 + k, .087 + k * 6.4)], .001, 1), m, 44) for k in (0, .0145)]
    for s in (-1, 1):
        o += [box((.020, .003, .026), (s * .1345, 0, .216), m, bev=.0006, rot=(0, 0, PI / 2)), tube([(s * .1365, .007 * math.cos(t), .216 + .007 * math.sin(t)) for t in np.linspace(0, 2 * PI, 11)], .0020, "fer_rouille", 5, cap=False)]
    t = .30; P = [Piece("seau_bain", poser(o, M=Tr(x, y, z0) @ Rz(2.18)), "libre", masse=1.1, son="tôle")]; an = [tube([(-.139 * math.cos(a), -.142 * math.sin(a) * math.sin(1.45), .142 * math.sin(a) * math.cos(1.45) * -1 + .212) for a in np.linspace(0, PI, 23)], .0026, "fer_rouille", 6)]; P.append(Piece("seau_bain_anse", poser(an, M=Tr(x, y, z0) @ Rz(2.18)), "ouvrant", (x, y, z0 + .216), (math.cos(2.18), math.sin(2.18), 0), -80, masse=.05, son="métal", contact=("seau_bain",)))
    nu, nv = 30, 26; V, U = [], []; rs = lambda z: .098 + (.132 - .098) * (z - .012) / .220                                # floor cloth: over the rim, half in, half out
    for j in range(nv + 1):
        s = (j / nv - .42) * .34
        for i in range(nu + 1):
            a = -2.50 + (i / nu - .5) * 1.60; f = min(1, max(0, abs(s) - .02) / .08); pl = .0055 * (1 + math.sin(a * 13 + 1 + s * 5)) * f + .0035 * (1 + math.sin(a * 25 + s * 11)) * f
            if s < 0:
                z = .2475 + s; rr = max(.02, (rs(max(.02, z)) - .0065 - pl))
            else:
                z = .2475 - max(0, s - .012); rr = rs(max(.02, z)) + .0105 + pl
            z = z + .0045 * math.cos(min(1, abs(s) / .02) * PI / 2); V.append((rr * math.cos(a), rr * math.sin(a), max(z, .020))); U.append((i / nu * .22 / SIZE["linceul"], s / SIZE["linceul"]))
    q = make("serpilliere", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], "linceul", True, U); mo = q.modifiers.new("e", "SOLIDIFY"); mo.thickness, mo.offset = .0030, 0; apply(q); P.append(Piece("serpilliere", poser([lisser(q, 80)], (x, y, z0)), "libre", masse=.25, son="tissu", contact=("seau_bain",)))
    r_ = [box((.360, .034, .030), (0, 0, .050), "bois_mouille", bev=.004), box((.352, .0055, .045), (0, 0, .0232), "caoutchouc", bev=.001), rondin((0, 0, .058), (0, .0, 1.330), .0125, .0115, 5, "bois_mouille", 16, 10, .10, 0)]; dy = .205; an_ = math.asin(dy / 1.33); G = Tr(6.965, SY1 - TU - .020 - dy, float(piece_eau.sol_eau(6.965, 3.36)) + .0010) @ Rz(.0) @ Rx(-an_); G = Tr(SX1 - TU - .190, SY1 - TU - .0150 - dy, float(piece_eau.sol_eau(6.86, 3.36)) + .0012) @ Rx(-an_); P.append(Piece("raclette", poser(r_, M=G), "libre", masse=.7, son="bois", contact=("seau_bain", "serpilliere"))); return P


# ------------------------------------------------------------------ pipes, lamp, marks, rubble
@objet((SX0, SY0, .10), (SX1, SY1, SH + .02), (6.70, 3.42, 1.70), (5.25, 1.90, 1.95), (6.0, 2.8, 2.2), angle=72, expo=.5)
def plomberie():
    """Galvanised pipes from the tank on the roof: heater, cistern, low tap, basin. Joints weeping rust and tow."""
    e = .030 + TU; xw, ys, xe, yn = SX0 + e, SY0 + e, SX1 - e, SY1 - e; zh = 2.44; o = []; xh, yh = 4.985, HY
    o.append(zinc([(xw, 2.42, SH + .001), (xw, 2.42, zh), (xw, yn - .0, zh), (4.915, yn, zh) if 0 else (xw, yn, zh), (xw, yn, .505)])); o.append(zinc([(xw, 2.42, zh), (xw, ys, zh), (xw, ys, 1.62), (xe, ys, 1.62), (xe, 2.652, 1.62), (xe, 2.652, LZ + .115), (xe, LY - .02, LZ + .115), (xe, LY - .02, LZ + .03)]))
    o.append(zinc([(xw, HY + .05, zh), (xw + .06, HY + .05, zh), (xw + .06, HY + .05, 1.70), (HX - .06, HY + .03, 1.640) if 0 else (xw + .06, HY + .05, 1.53)], .0095)); o.append(zinc([(xw, WY + .10, zh), (xw, WY + .10, CHZ + .20)], .0095) if 0 else zinc([(xw, WY + .24, zh), (xw, WY + .24, CHZ + .10), (xw + .055, WY + .24, CHZ + .10), (xw + .055, WY + .205, CHZ + .10)], .0095, .02))
    m = [(xw, 2.42, zh, 0), (xw, HY + .05, zh, 1), (xw, WY + .24, zh, 1), (xw, ys, 2.02, 0), (5.90, ys, 1.62, 2), (xe, 2.30, 1.62, 1), (xw, yn, 1.30, 0), (xw, 2.95, zh, 1)]
    for x, y, z, ax in m:                                                      # sleeves and tees, with a beard of tow
        o.append(tour(arrondi([(.0108, -.020), (.0158, -.017), (.0158, .017), (.0108, .020)], .002, 2), "zinc_galva", 12, (x, y, z), ((0, 0, 0), (PI / 2, 0, 0), (0, PI / 2, 0))[ax])); o.append(tour(arrondi([(.0106, -.024), (.0118, -.022), (.0112, -.017)], .001, 1), "corde_alfa", 10, (x, y, z), ((0, 0, 0), (PI / 2, 0, 0), (0, PI / 2, 0))[ax]))
    for a in ((xw, 2.70, zh, (-1, 0, 0), (0, 1, 0)), (xw, 3.30, zh, (-1, 0, 0), (0, 1, 0)), (xw, 2.05, zh, (-1, 0, 0), (0, 1, 0)), (xw, yn, 1.95, (-1, 0, 0), (0, 0, 1)), (xw, yn, .75, (-1, 0, 0), (0, 0, 1)), (5.30, ys, 1.62, (0, -1, 0), (1, 0, 0)), (6.30, ys, 1.62, (0, -1, 0), (1, 0, 0)), (6.90, ys, 1.62, (0, -1, 0), (1, 0, 0)), (xe, 1.90, 1.62, (1, 0, 0), (0, 1, 0)), (xe, 2.652, 1.20, (1, 0, 0), (0, 0, 1))):
        o += collier(a[:3], a[3], a[4])
    q = [tour(arrondi([(.0150, 0), (.0195, .003), (.0195, .012), (.0120, .018), (.0120, .044), (.0160, .047), (.0160, .056), (.0110, .060), (0, .060)], .002, 2), "laiton", 18, (0, 0, 0), (PI / 2, 0, 0)), tube(spline([(0, -.050, 0), (0, -.080, 0), (0, -.098, -.012), (0, -.102, -.034), (0, -.102, -.048)], 5), .0100, "laiton", 14), tour(arrondi([(.0100, 0), (.0100, .024), (.0060, .028), (.0060, .040), (0, .040)], .002, 2), "laiton", 14, (0, -.036, .006))]; G = Tr(xw, yn, .500) @ Rz(.62); o += [tour(arrondi([(.0108, -.024), (.0160, -.020), (.0160, .016), (0, .018)], .002, 2), "laiton", 14, (xw, yn, .500))] + poser(q, M=G)
    cl = [box((.052, .010, .0055), (0, 0, 0), "laiton", bev=.002)]; K = G @ Tr(0, -.036, .0480); P = [Piece("plomberie", o, son="métal", note="alimente le chauffe-bain, la chasse, le robinet bas et le lavabo ; vibre et cogne quand l'eau revient"), Piece("robinet_bas", poser(cl, M=K), "ouvrant", tuple(K.translation), (0, 0, 1), 90, masse=.05, son="métal", contact=("plomberie",))]; return P


@objet((5.80, SY1 - .16, 2.18), (6.12, SY1 + .002, SH + .002), (5.70, 3.40, 2.20), (5.955, SY1 - .02, 2.365), (5.2, 2.9, 2.2), haut=False, angle=32, expo=.4)
def hublot():
    """Bulkhead lamp over the door: china base, ribbed glass, wire cage; flies inside."""
    x, z = 5.95, 2.345; G = Matrix(((1, 0, 0, x), (0, 0, -1, SY1 - .002), (0, 1, 0, z), (0, 0, 0, 1))); o = [tour(arrondi([(.078, 0), (.081, .004), (.081, .020), (.074, .028), (.062, .031), (.062, .024), (0, .024)], [0, .002, .003, .004, .002, .001, 0], 3), "porcelaine", 44), tour(arrondi([(0, .024), (.020, .024), (.020, .034), (.014, .038), (0, .038)], .002, 2), "bakelite", 18)]
    o += [tube([(.080 * math.cos(a) * math.cos(t), .080 * math.sin(a) * math.cos(t), .026 + .086 * math.sin(t)) for t in np.linspace(.12, PI - .12, 29)], .0018, "fer_rouille", 7) for a in np.arange(3) * PI / 3 + .2] + [tube([(R_ * math.cos(t), R_ * math.sin(t), h) for t in np.linspace(0, 2 * PI, 49)], .0018, "fer_rouille", 7, cap=False) for R_, h in ((.0795, .034), (.057, .087))]
    o += poser([box((.012, .026, .012), (0, .084, .008), "porcelaine", bev=.003)]); fl = [(0, .095, .004), (.001, .20, .0045), (-.002, .35, .0040), (0, .5025, .0045)]; o.append(tube(spline(fl, 8), .0034, "caoutchouc", 8)); o += [q for h in (.18, .33, .46) for q in (tube([(-.0052, h, 0), (-.0040, h, .0072), (.0040, h, .0072), (.0052, h, 0)], .0010, "fer_rouille", 5),)]
    b = [lathe(p, "ampoule_poudree", 28) for p in ([(0, .098), (.012, .096), (.022, .088), (.0245, .078), (.021, .064), (.014, .050), (.0125, .046)],)] + [tour(arrondi([(.0128, .034), (.0132, .036), (.0132, .047), (.0122, .048)], [0, .0005, .0005, 0], 2), "laiton", 20)]; r = random.Random(491); gl = [tour(arrondi([(.058, .029), (.060, .034), (.060, .052), (.052, .080), (.030, .098), (0, .103)], [0, .002, .01, .015, .02, 0], 4), "verre_martele", 40)]
    for i in range(6):
        a = r.uniform(-1.2, -2.0); q = r.uniform(.036, .052); o += [tour([(0, -.0030), (.0012, -.0010), (.0010, .0014), (0, .0030)], "noir", 6, (q * math.cos(a), q * math.sin(a), .0262 + .004 * r.random()), (r.uniform(0, 3), r.uniform(0, 3), 0))]
    return [Piece("hublot", poser(o, M=G), son="céramique"), Piece("hublot_ampoule", poser(b, M=G), "libre", masse=.03, son="verre", note="matière à rendre lumineuse quand le courant revient", contact=("hublot",)), Piece("hublot_verre", poser(gl, M=G), "libre", masse=.2, son="verre", contact=("hublot", "hublot_ampoule"))]


@objet((5.60, 3.80, .70), (6.30, 3.88, 1.42), (5.30, 2.30, 1.35), (5.95, 3.86, 1.05), (5.5, 2.4, 2.1), haut=False, angle=24, expo=.6)
def griffures_porte():
    """Marks of nails on the inside of the door. The hook is on the outside."""
    from objets_cour import CY0
    y = CY0 - .004 - .006 - .024 - .0006; w = .555; x = (PORTE_S[0] + PORTE_S[1]) / 2; z0, z1 = .78, 1.38; q = make("griffures", [(x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, z1), (x - w / 2, y, z1)], [(0, 1, 2, 3)], "griffures", False, [(.04, 0), (.965, 0), (.965, 1), (.04, 1)])
    if q.data.polygons[0].normal.y > 0:
        q.data.flip_normals()
    return [Piece("griffures_porte", [q], "ouvrant", (PORTE_S[0] + .058 - .008, CY0 - .004 - .006 + .004, .045), (0, 0, 1), 105, masse=.01, son="", note="calque alpha, solidaire de cour/porte_salle_eau, côté intérieur ; même pivot, même course")]


@objet((SX0, SY0, -.03), (SX1, SY1, .75), (6.45, 3.45, 1.45), (5.45, 2.35, .05), (6.0, 3.0, 2.2), angle=48, expo=.6)
def gravats_eau():
    """Plaster and tiles come down: under the hole of the ceiling and at the foot of the bare wall."""
    r = random.Random(501); o = []; zs = lambda x, y: float(piece_eau.sol_eau(x, y))
    for i in range(34):
        if i < 14:
            x, y = r.gauss(5.56, .07), r.gauss(2.46, .16)                          # beside the hair, never in it
            if not (5.42 < x < 5.63 and 2.28 < y < 2.86) or math.hypot(x - 5.375, y - 2.425) < .20:
                continue
        else:
            x, y = SX0 + .055 + abs(r.gauss(0, .15)), r.gauss(2.56, .14)
            if y > WY - .40 or y < 2.10 or x > 5.18:
                continue
        t = r.uniform(.006, .028) if r.random() < .75 else r.uniform(.03, .045); q = gravat(t, 510 + i, r.choice(("platre_casse", "platre_casse", "eau_plafond")), .5, 90); q.data.transform(Rz(r.uniform(0, 6.28))); q.data.transform(Tr(x, y, zs(x, y) - min(v.co.z for v in q.data.vertices) - .001)); poser([q]); o.append(q)
    for i in range(11):                                                        # shards of tile, face up or down
        x, y = SX0 + .10 + abs(r.gauss(.06, .12)), r.gauss(2.58, .12)
        if y > WY - .43 or y < 2.10 or x > 5.12:
            continue
        n = r.choice((3, 4, 4, 5)); T = r.uniform(.05, .15); A = sorted(r.uniform(0, 6.28) for _ in range(n)); 
        if min((b - a) % 6.28 for a, b in zip(A, A[1:] + A[:1])) < .5:
            continue
        p = [(.5 + .42 * math.cos(a), .5 + .42 * math.sin(a)) for a in A]; q = carreau(p, r.randrange(6, 12), r.randrange(4), 0, (0, 0), -T / 2, -T / 2, T, "faience_eau", .0009, dessous=.0068); q.data.transform(Rx(r.uniform(-.10, .10) + (PI if r.random() < .25 else 0)) @ Ry(r.uniform(-.10, .10))); q.data.transform(Tr(x, y, zs(x, y) - min(v.co.z for v in q.data.vertices) + .0004)); q["uv"] = 1; o.append(q)
    return [Piece("gravats_eau", o, son="gravier")]


@objet((SX0, SY0, 1.05), (SX1, SY1, SH), (5.9, 3.45, 1.5), (5.3, 1.75, 2.55), (6.0, 2.9, 2.0), angle=70, expo=.6, fond=("chauffe_bain",))
def toiles_eau():
    """Cobwebs, in the corners the steam no longer reaches."""
    o = []
    def toile_(c, a, b, creux_, n=7):
        c, a, b, g = (Vector(v) for v in (c, a, b, creux_)); V, U = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n, j / n; V.append(tuple(c + (a - c) * u + (b - c) * v + g * (u * v) ** .8 * (1.2 - .3 * (u + v)) + g * .10 * noise.noise(Vector((u * 5, v * 5, c.x))))); U.append((u, 1 - v))
        return make("toile", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n) if i + j < 2 * n - 4], "toile_araignee", True, U)
    h = SH - .005; e = .006
    o += [toile_((SX1 - e, SY0 + e, h), (SX1 - .55, SY0 + .02, h), (SX1 - .02, SY0 + .03, h - .50), (-.05, .15, -.02)), toile_((SX0 + e, SY0 + e, h), (SX0 + .16, SY0 + .02, h - .01), (SX0 + .02, SY0 + .03, h - .42), (.05, .08, -.02)), toile_((SX1 - e, SY1 - e, h), (SX1 - .50, SY1 - .02, h), (SX1 - .02, SY1 - .45, h - .01), (-.03, -.03, -.14)), toile_((SX1 - TU - e, SY1 - TU - e, 1.45), (SX1 - .02, SY1 - .26, 1.46), (SX1 - .02, SY1 - .02, 1.10), (-.09, -.03, 0))]
    return [Piece("toiles_eau", o, son="", note="alpha, deux faces, sans collision")]


if __name__ == "__main__":
    principal()
