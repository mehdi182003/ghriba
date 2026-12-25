"""The cave of the ogress in the forest: the wall that closes it, three doors torn from three houses, what is behind each, the low way in, the room where somebody has laid the table. Folder foret/, frame of objets_foret.py.

usage: objets_grotte.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_grotte.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_foret import *
from objets_foret import _S
from objets_axxam import mesbah, ecuelle
from objets_facade import chaise_pliante
from objets_olives import drape
from objets_petits import importer
from rustique import rondin, ligature, perche

SIZE.update(T_FORET)
AVANT = set(ATELIER)
lieu("foret")
WOOD.update({"bois_bleu", "bois_vieux", "bois_gris"})
BUDGET.update(grotte_mur=21000, grotte_galerie=26000, porte_fond=36000, chaussures_seuils=17000)
PORTES = (-2.05, 0.0, 2.05)                                    # middle of the three doors
PL, PH = .86, 1.80                                             # a leaf
YP = .10                                                       # plane of the leaves, a hand behind the face of the wall
VUE_G = dict(angle=50, expo=.6)
M_MUR = Matrix(((1, 0, 0, 0), (0, 0, -1, -.02), (0, 1, 0, -.10), (0, 0, 0, 1)))      # face of the wall, looks at -y: s = x, height above -.10
arche = lambda x: BOUCHE[1] - BOUCHE[2] * x * x


@decor
def bois(nom, q):
    """The real ground and rock round the prop, for the pictures."""
    J = carnet("foret"); y = q["cible"][1]
    for k in ("foret_terrain", "falaise_milieu", "grotte_seuil", "grotte_mur") if q["cam"][1] < .3 and y > -12 else ("grotte_galerie", "grotte_sol") if q["cam"][1] > .3 else ("foret_terrain", "foret_sentier"):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("foret", (k,))


# ------------------------------------------------------------------ the wall
@objet((-4.0, -.45, -.25), (4.0, .75, 3.1), (-.9, -5.4, 1.6), (0, 0, 1.25), (-3.4, -4.2, 3.4), fond=("falaise_milieu", "foret_terrain"), angle=66, expo=.7)
def grotte_mur():
    """The mouth walled up without mortar, round three door frames: big stones below, small ones wedged under the roof, mud pushed into the last gaps."""
    X = np.linspace(-3.62, 3.62, 40); c = [(-3.62, -.05), (3.62, -.05)] + [(float(x), float(arche(x)) + .34) for x in X[::-1]]; trous = [(p - .555, -.2, p + .555, 2.03) for p in PORTES]; o = mur_nu("mur", M_MUR, c, .40, 14500, "pierre_seche", .055, 71, .050, trous); r = random.Random(72); b = bmesh.new(); b.from_mesh(o[1].data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 8], context="FACES"); b.to_mesh(o[1].data); b.free()      # no back: the holes must stay holes
    for i, p in enumerate(PORTES):
        for s in (-1, 1):                                                      # jambs, long and short
            a, b = sorted((p + s * .49, p + s * .655)); z = -.08; k = 0
            while z < 1.88:
                h = min(r.uniform(.15, .30), 1.90 - z); h = 1.90 - z if 1.90 - z - h < .10 else h; q = r.uniform(.0, .09); u, v = (a - q * (s < 0), b + q * (s > 0)) if k % 2 else (a, b); o.append(dresse(((u + v) / 2, .155 + r.uniform(-.02, .02), z + h / 2), ((v - u) / 2, .215, h / 2 - .005), 7200 + i * 60 + k * 2 + (s > 0), 260, .026, 5, mat="pierre_marche", gros=1.7)); z += h; k += 1
        if i == 1:
            o.append(dresse((p, .16, 1.995), (.70, .22, .085), 7300, 700, .022, 7, mat="pierre_marche", gros=1.6))
        else:
            o += [rondin((p - .74 - .03 * i, y, 1.985 + dz), (p + .76, y + .015, 1.975 + dz), .078, .068, 730 + i * 3 + k, "ecorce_zeen", 16, 10) for k, (y, dz) in enumerate(((.02, 0), (.19, .012)))]
    for i in range(46):                                                        # wedges and stones fallen at the foot
        t = r.uniform(.05, .15); x = r.uniform(-3.2, 3.2)
        if min(abs(x - p) for p in PORTES) < .62 + t:
            continue
        q = bloc(t, 7400 + i, .55, 60); q.data.materials[0] = material("gres_mousse"); boxuv(q, SIZE["gres_mousse"], (r.random(), r.random())); y = -.10 - abs(r.gauss(0, .16)); o += poser([q], M=Tr(x, y, .015 + t * .2) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.4, .4)))
    return [Piece("grotte_mur", o, son="pierre", note="trois ouvertures de 0,98 m sur 1,90 m, à x = -2,05, 0 et 2,05")]


def seuil_z(x, y):
    return .012 + .012 * vn(x, y, 1.3, 61) + .005 * vn(x, y, 5, 62) - .022 * sum(np.exp(-((x - p) / .30) ** 2) for p in PORTES) * np.exp(-((y + .15) / .45) ** 2)


@objet((-3.5, -1.2, -.12), (3.5, .56, .10), (-.8, -2.8, 1.5), (0, -.2, 0), (-1.8, -2.4, 2.2), fond=("grotte_mur", "falaise_milieu"), **VUE_G)
def grotte_seuil():
    """The ground before the doors, trodden bare; more in front of one than of the others."""
    bord = lambda x, y: rampe(np.minimum(np.minimum((3.4 - np.abs(x)) / .5, (y + 1.1) / .5), 1)); return [Piece("grotte_seuil", [nappe("seuil", lambda x, y: seuil_z(x, y) + .008 - .085 * (1 - bord(x, y)), lignes(-3.42, 3.42, .055), lignes(-1.12, .55, .055), "sol_caverne", None, 2600)], son="terre")]


# ------------------------------------------------------------------ the doors
def cadre_porte(p, mat, l, g, tete=None):
    """Frame ripped out of a wall with a bar: two posts and a head, holdfasts bent, the plaster of the house still on it."""
    r = random.Random(g); o = [planche(l, .085, 1.90, (p + s * (.435 + l / 2), YP + .012, .95), mat, .004, .0022, (0, .004 * s, 0)) for s in (-1, 1)] + [planche(.98, .085, l, (p, YP + .012, 1.865 + l / 2 - .02), mat, .004, .0022, (0, r.uniform(-.006, .006), 0))]
    for s in (-1, 1):
        for z in (.32, 1.05, 1.62):
            x = p + s * (.435 + l); a = r.uniform(-.5, .5); o.append(tube([(x - s * .012, YP - .032, z), (x + s * .030, YP - .042, z + .004), (x + s * .055, YP - .060 - .03 * abs(a), z + .02 * a)], .0052, "fer_rouille", 6, flat=.45))
    for k in range(9):                                                          # plaster that came with it
        s = r.choice((-1, 1)); t = r.uniform(.018, .044); o += poser([gravat(t, g * 7 + k, "platre_casse", .45, 60)], M=Tr(p + s * (.435 + l + .004), YP - .028 + r.uniform(-.01, .02), r.uniform(.2, 1.8)) @ Ry(PI / 2 * s) @ Rz(r.uniform(0, 6)))
    return o


def rosace(u, v, R_, n=6):
    """Compass rosette, as cut on Kabyle doors and chests: petals inside a ring. Negative in the groove."""
    q = np.hypot(u, v); d = np.abs(q - R_) - .0042
    for k in range(n):
        a = 2 * PI * k / n; e = np.abs(np.hypot(u - R_ * math.cos(a), v - R_ * math.sin(a)) - R_) - .0032; d = np.minimum(d, np.maximum(e, q - R_))
    return np.minimum(d, np.abs(q - R_ * 1.22) - .0030)


def ferrure(z, l, mat="fer_rouille", y=-.004, x0=.0):
    """Strap hinge on the front of a leaf, its end flattened like a leaf, square nails."""
    n = 12; V = []; F_ = []
    for i in range(n + 1):
        t = i / n; w = .019 - .006 * t + (.016 * math.exp(-((t - .90) / .07) ** 2)) - (.014 if i == n else 0); V += [(x0 + l * t, y, z - w), (x0 + l * t, y - .0045, z - w + .002), (x0 + l * t, y - .0045, z + w - .002), (x0 + l * t, y, z + w)]
    F_ = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(n) for j in range(3)] + [(n * 4, n * 4 + 3, n * 4 + 2, n * 4 + 1)]; q = make("penture", V, F_, mat)
    if sum(p.normal.y for p in q.data.polygons) > 0:
        q.data.flip_normals()
    boxuv(q); return [q] + poser([clou((x0 + l * t, y - .0045, z)) for t in (.10, .38, .66, .90)], M=Matrix.Identity(4)) + [tube([(x0 - .008, y - .006, z - .042), (x0 - .008, y - .006, z + .042)], .0085, mat, 10)]


def clou(p, r=.0062, mat="fer_rouille"):
    """Head of a forged nail, on a face that looks at -y."""
    q = lathe([(r, 0), (r * .92, r * .30), (r * .45, r * .62), (0, r * .70)], mat, 7); return poser([q], M=Tr(*p) @ Rx(PI / 2))[0]


def vantail_dit(nom, p, o, note, masse, son="bois"):
    """o: the leaf in its own frame, hinge at the origin, front towards -y."""
    return Piece(nom, poser(o, M=Tr(p - PL / 2, YP - .022, .022)), "ouvrant", (p - PL / 2 - .004, YP - .030, .022), (0, 0, 1), -108, masse=masse, son=son, note=note, montre=0.0, contact=("cadre_" + nom,))


@objet((-2.75, -.35, -.05), (-1.35, .45, 2.1), (-2.75, -2.7, 1.45), (-2.05, .05, .98), (-3.6, -2.2, 2.5), haut=True, angle=42, expo=.6)
def porte_voix_1():
    """From an axxam: two thick boards cut with an adze, held by battens, rosettes and chevrons cut with a knife and rubbed by hands. A wooden latch, a hole for the cord."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); u = x - PL / 2; d = rbox(x, y, z, (PL / 2, .022, PH / 2), (PL / 2 - .002, .022, PH / 2 - .002), .006); d = np.maximum(d, -(np.maximum(np.abs(u - .021 - .004 * np.sin(z * 4)) - .0022, y - .012)))      # the joint of the boards
        b = np.minimum.reduce([rbox(x, y, z, (PL / 2, -.010, h), (PL / 2 - .025, .016, .050), .006) for h in (.20, .90, 1.60)]); d = np.minimum(d, b); m = np.minimum(rosace(np.abs(u) - .200, z - 1.265, .118), rosace(np.abs(u) - .200, z - .545, .118)); m = np.minimum(m, rosace(u, z - 1.265, .040, 6)); m = np.minimum(m, rosace(u, z - .545, .040, 6))
        for h in (1.07, 1.46, .36, .735):                                       # chevrons
            m = np.minimum(m, np.maximum(np.abs(np.abs(((x / .058) % 1) - .5) * .058 - (z - h + .016) * .9) - .0030, np.abs(z - h) - .017)); m = np.minimum(m, np.abs(np.abs(z - h) - .024) - .0022)
        m = np.maximum(m, np.abs(u) - PL / 2 + .035); g = np.maximum(m, y + -.0068); d = scut(d, g, .0016)
        for h in (.20, .90, 1.60):                                              # teeth along the battens
            d = np.maximum(d, -np.maximum(np.maximum(np.abs(((x / .036) % 1) - .5) * .036 + (z - h - .050) * .8 - .0045, h + .030 - z), y + .012))
        return d + .0016 * bruit(x, y * 3, z * .16, 34) + .0014 * bruit(x, y, z, 7, 1)
    o = [solide(f, (-.002, -.030, -.002), (PL + .002, .048, PH + .002), .0070, "bois_vieux", 15000, "vantail")]; boxuv(o[0]); r = random.Random(5)
    for h in (.20, .90, 1.60):
        o += [clou((x + r.uniform(-.006, .006), -.0262, h + r.uniform(-.012, .012)), .0085) for x in (.075, .30, .56, .785)]
    o += [planche(.030, .020, .30, (PL - .085, -.036, .99), "bois_vieux", .004, .001, (0, .02, 0)), planche(.17, .018, .026, (PL - .075, -.052, 1.02), "bois_fume", .005, .001, (0, -.10, 0))]; c = [(PL - .16, .0, 1.12), (PL - .16, -.012, 1.112), (PL - .163, -.016, 1.06), (PL - .158, -.017, .96), (PL - .165, -.018, .90)]; o.append(tube(c, .0034, "corde_alfa", 6)); return [vantail_dit("porte_voix_1", PORTES[0], o, "porte d'un axxam ; derrière, un mur de terre", 34)]


@objet((-2.75, -.35, -.05), (-1.35, .45, 2.15), (-2.75, -2.7, 1.45), (-2.05, .05, .98), (-3.6, -2.2, 2.5), haut=True, angle=42, expo=.6, fond=("porte_voix_1",))
def cadre_voix_1():
    return [Piece("cadre_porte_voix_1", cadre_porte(PORTES[0], "bois_vieux", .060, 81), son="bois")]


def heurtoir():
    """Knocker: a small brass hand holding a ball, cuff at the top, hinge above. Origin at the hinge, hangs along -z, stands out along -y."""
    def f(x, y, z):
        d = ellips(x, y, z, (0, -.022, -.052), (.0165, .0085, .021)); d = sunion(d, np.maximum(np.hypot(x, (y + .020) * 1.15) - .0135, np.abs(z + .026) - .010), .006); d = sunion(d, np.maximum(np.hypot(x, (y + .019) * 1.1) - .0165, np.abs(z + .017) - .0035), .002)
        for k, (a, l) in enumerate(((-.0125, .036), (-.0042, .042), (.0042, .041), (.0120, .034))):
            d = sunion(d, sunion(capsule(x, y, z, (a, -.024, -.066), (a * .95, -.031, -.066 - l * .52), .0048, .0044), capsule(x, y, z, (a * .95, -.031, -.066 - l * .52), (a * .55, -.018, -.066 - l), .0044, .0036), .002), .0022)
        d = sunion(d, sunion(capsule(x, y, z, (.0165, -.020, -.048), (.0215, -.026, -.066), .0050, .0044), capsule(x, y, z, (.0215, -.026, -.066), (.0130, -.024, -.086), .0044, .0036), .002), .003); return np.minimum(d, ellips(x, y, z, (0, -.0165, -.092), (.0165, .0135, .0155)))
    o = [solide(f, (-.026, -.048, -.120), (.030, .002, -.008), .0016, "laiton", 2600, "main")]; boxuv(o[0]); o.append(tour(arrondi([(0, 0), (.020, 0), (.0205, .003), (.013, .0065), (.0105, .0125), (0, .0135)], .001, 2), "laiton", 20)); poser([o[-1]], M=Rx(PI / 2)); o.append(tube([(-.016, -.0155, -.002), (.016, -.0155, -.002)], .0042, "laiton", 8)); b = tour(arrondi([(0, 0), (.0135, 0), (.0120, .005), (0, .0065)], .001, 1), "laiton", 16); o += poser([b], M=Tr(0, 0, -.092) @ Rx(PI / 2)); return o


@objet((-.70, -.35, -.05), (.70, .45, 2.1), (.62, -2.7, 1.45), (0, .05, .98), (-1.3, -2.2, 2.5), haut=True, angle=42, expo=.6)
def porte_voix_2():
    """From a house of the fifties: blue boards, a brass hand to knock with, strap hinges. Many coats of blue; bare wood where the hand pushed."""
    r = random.Random(9); o = []; W = (.150, .138, .146, .140, .143, .143); x = 0
    for i, w in enumerate(W):
        o.append(planche(w - .0026, .026, PH - .004 * (i % 2), (x + w / 2, .016, PH / 2), "bois_bleu", .0034, .0016, (0, r.uniform(-.0012, .0012), 0))); x += w
    o += [planche(PL - .05, .022, .115, (PL / 2, .040, h), "bois_bleu", .003, .0015) for h in (.22, 1.55)]; d = Vector((PL - .16, 0, 1.55 - .22 - .115)); o.append(planche(d.length, .022, .105, (PL / 2, .040, .885), "bois_bleu", .003, .0015, (0, -math.atan2(d.z, d.x), 0)))
    for h in (.22, 1.55):
        o += ferrure(h, .60)
    o += poser(heurtoir(), M=Tr(PL / 2 + .015, .002, 1.42)); o += poser([box((.075, .003, .150), (0, 0, 0), "fer_rouille", bev=.0012), box((.010, .004, .024), (0, -.001, -.035), "noir", bev=.0004)], M=Tr(PL - .075, .001, .93)); o.append(tube([(PL - .075, -.002, .97), (PL - .075, -.040, .97), (PL - .080, -.046, .968), (PL - .175, -.047, .958)], [.0085, .0080, .0085, .0066], "fer_rouille", 10)); return [vantail_dit("porte_voix_2", PORTES[1], o, "porte de maison, un heurtoir en forme de main ; derrière, un miroir couvert", 27)]


@objet((-.70, -.35, -.05), (.70, .45, 2.1), (.62, -2.7, 1.45), (0, .05, .98), (-1.3, -2.2, 2.5), haut=True, angle=42, expo=.6, fond=("porte_voix_2",))
def cadre_voix_2():
    return [Piece("cadre_porte_voix_2", cadre_porte(PORTES[1], "bois_bleu", .052, 83), son="bois")]


@objet((1.35, -.35, -.05), (2.75, .45, 2.1), (2.55, -2.7, 1.45), (2.05, .05, .98), (.7, -2.2, 2.5), haut=True, angle=42, expo=.6)
def porte_voix_3():
    """From one of the new houses: sheet iron pressed in diamonds, painted green, a little barred window blinded with black cloth. Bent at the bottom where somebody kicked it."""
    fz, fy = 1.46, .150
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); u = np.abs(x - PL / 2); r = np.maximum(u - PL / 2 + .055, np.maximum(.055 - z, z - PH + .055)); creux = np.zeros(np.shape(x))
        for h0, h1 in ((.10, .60), (.68, 1.18)):                                 # two pressed panels, four faces rising to a ridge
            a, b = (u - .0) / .335, np.abs(z - (h0 + h1) / 2) / ((h1 - h0) / 2); t = np.maximum(a, b); creux = np.where(t < 1, -.004 + .024 * np.clip(1 - t, 0, 1) ** .9 * 1.0, creux); los = np.abs(a) + np.abs(b); creux = np.where(los < .52, creux - .010 * np.clip((.52 - los) / .08, 0, 1), creux)
        coup = .020 * np.exp(-((x - .56) / .13) ** 2 - ((z - .30) / .11) ** 2) + .010 * np.exp(-((x - .25) / .08) ** 2 - ((z - .20) / .06) ** 2); face = .004 - creux + coup; d = np.maximum(np.maximum(face - y, y - face - .0125) * .75, r - .012); cadre_ = np.maximum(-r, np.maximum(u - PL / 2, np.maximum(-z, z - PH))); d = np.minimum(d, sinter(cadre_, np.abs(y - .018) - .018, .004)); w = np.maximum(np.abs(u) - fy, np.abs(z - fz) - .165); d = np.maximum(d, -np.maximum(w, -.05)); return np.minimum(d, np.maximum(np.maximum(np.abs(w - .010) - .014, np.abs(y - .010) - .013), z - PH)) + .0006 * bruit(x, y, z, 9)
    o = [solide(f, (-.002, -.034, -.002), (PL + .002, .038, PH + .002), .0062, "tole_verte", 12000, "vantail")]; boxuv(o[0]); X0 = PL / 2
    for k in range(4):                                                          # bars, a twist in the middle
        x = X0 - .105 + .070 * k; P = [(x + .0 * math.sin(t * 9), .010, fz - .168 + .336 * t) for t in np.linspace(0, 1, 9)]; o.append(tube(P, .0062, "fer_rouille", 4))
    o.append(tube([(X0 - .16, .010, fz), (X0 + .16, .010, fz)], .0055, "fer_rouille", 4)); s = nappe("toile", lambda x, y: .0042 * np.sin(x * 60 + 2 * np.sin(y * 9)) * (.4 + .6 * (1 - (y - fz + .18) / .36)), lignes(X0 - .172, X0 + .172, .012), lignes(fz - .185, fz + .185, .024), "crepe_noir"); poser([s], M=Matrix(((1, 0, 0, 0), (0, 0, -1, .030), (0, 1, 0, 0), (0, 0, 0, 1)))); o.append(s)
    o += [tube([(-.006, -.004, h - .055), (-.006, -.004, h + .055)], .0100, "tole_verte", 10) for h in (.25, .92, 1.58)]; o += poser([box((.052, .010, .185), (0, 0, 0), "alu", bev=.004, seg=3), box((.008, .012, .020), (0, -.001, -.050), "noir", bev=.001)], M=Tr(PL - .036, -.004, .99)); o.append(tube([(PL - .036, -.006, 1.03), (PL - .036, -.048, 1.03), (PL - .046, -.056, 1.03), (PL - .150, -.056, 1.026)], [.0095, .0085, .0095, .0080], "alu", 10)); return [vantail_dit("porte_voix_3", PORTES[2], o, "porte de tôle des maisons neuves ; derrière, le passage", 31, "tôle")]


@objet((1.35, -.35, -.05), (2.75, .45, 2.1), (2.55, -2.7, 1.45), (2.05, .05, .98), (.7, -2.2, 2.5), haut=True, angle=42, expo=.6, fond=("porte_voix_3",))
def cadre_voix_3():
    return [Piece("cadre_porte_voix_3", cadre_porte(PORTES[2], "tole_verte", .048, 85), son="tôle")]


# ------------------------------------------------------------------ hair and silver
def tresse(P, r, mat="cheveux_feutres", pas=.062, graine=1, seg=4, tours=6, bout=.12):
    """Braid of hair along the points P: three strands crossing over, a few hairs that escaped, a loose brush at its end. r: radius of a strand."""
    g = random.Random(graine); C = [Vector(p) for p in P]; L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(C, C[1:])]; n = max(6, int(L[-1] / pas * tours)); at = lambda s: next((C[i].lerp(C[i + 1], (s - L[i]) / max(1e-6, L[i + 1] - L[i])) for i in range(len(C) - 1) if s <= L[i + 1] + 1e-9), C[-1]); ph = g.uniform(0, 6); o = []; T = (C[-1] - C[0]).normalized(); x = T.cross(Vector((g.uniform(-1, 1), g.uniform(-1, 1), .1))).normalized(); y = T.cross(x)
    for k in range(3):
        Q = []; R_ = []
        for i in range(n + 1):
            s = L[-1] * i / n; a = 2 * PI * s / pas + k * 2 * PI / 3 + ph; e = r * (1.0 - .25 * i / n); Q.append(at(s) + x * math.cos(a) * e * 1.25 + y * math.sin(2 * a) * e * .62); R_.append(e * .86)
        q = Q[-1]
        for j in range(1, 4):                                                  # the brush
            Q.append(q + T * bout * j / 3 + (x * math.cos(k * 2.1) + y * math.sin(k * 2.1)) * r * .8 * j + Vector((0, 0, -.004 * j))); R_.append(r * (.70, .48, .10)[j - 1])
        o.append(tube(Q, R_, mat, seg, cap=False))
    for k in range(max(3, int(L[-1] * 22))):
        s = g.uniform(.05, .98) * L[-1]; a = g.uniform(0, 6.28); d = x * math.cos(a) + y * math.sin(a); l = g.uniform(.02, .07); p0 = at(s); o.append(tube([p0 + d * r, p0 + d * (r + l * .5) + T * l * .5, p0 + d * (r + l * .7) + T * l], [.0009, .0007, .0002], mat, 3, cap=False))
    s_ = at(L[-1]); o.append(tube([s_ + (x * math.cos(a) + y * math.sin(a)) * r * 1.9 + T * (a * .0009) for a in np.linspace(0, 6.28 * 3, 22)], .0016, "laine_rouge", 4)); return o


def jonc(k, n=20):
    """The bracelets of the story, light enough to be hung by the dozen: same enamel, hinge, eight corals. Axis Z."""
    r = random.Random(400 + k); R0 = r.uniform(.029, .036); h = r.uniform(.0062, .0105); P = [(0, -h), (.0026, -h), (.0036, -h * .72), (.0030, 0), (.0036, h * .72), (.0026, h), (0, h)]; V, F_, UV, ix = [], [], [], []; m = len(P); ov = r.uniform(0, .0016); ph = r.uniform(0, 6)
    for i in range(n + 1):
        a = 2 * PI * i / n
        for e, z in P:
            q = R0 + ov * math.cos(2 * a + ph) + e; V.append((math.cos(a) * q, math.sin(a) * q, z))
    for i in range(n):
        for j in range(m - 1):
            q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1); F_.append(q); e = 2 <= j <= 3; ix.append(0 if e else 1); UV.append([((t // m) / n * 4, .5 + V[t][2] / (2 * h)) if e else ((t // m) / n * .85, (t % m) * .02) for t in q])
        q = (i * m + m - 1, (i + 1) * m + m - 1, (i + 1) * m, i * m); F_.append(q); ix.append(1); UV.append([((t // m) / n * .85, (t % m) * .01) for t in q])
    o = [lisser(maille("jonc", V, F_, ["argent_emaille", "argent_use"], ix, UV), 50)]
    for i in range(6):
        a = 2 * PI * (i + .5) / 6; q = R0 + .0030; c = lathe([(.0040, 0), (.0034, .0020), (0, .0032)], "corail" if (i + k) % 5 else "argent_use", 6); o += poser([c], M=Tr(math.cos(a) * q, math.sin(a) * q, 0) @ Rz(a) @ Ry(PI / 2))
    return o


def pendu(k, p, a=0.0, penche=0.0):
    """A bracelet hanging from the point p by its inner edge."""
    return poser(jonc(k), M=Tr(*p) @ Rz(a) @ Rx(PI / 2 + penche) @ Tr(0, -.0335, 0))


# ------------------------------------------------------------------ behind the doors
@objet((-2.95, .10, -.15), (-1.15, 1.35, 2.35), (-2.05, -1.3, 1.45), (-2.05, .8, 1.05), (-2.6, -1.2, 1.9), haut=True, angle=52, expo=.5)
def voix_terre():
    """Behind the first door there is only the hill: packed earth, roots that came through, a braid and its bracelet, the hollow a forehead made."""
    p = PORTES[0]
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); b = np.maximum(np.maximum(np.abs(x - p) - .80, np.abs(z - 1.08) - 1.18), np.maximum(.40 - y, y - 1.25)); v = sunion(np.sqrt(((x - p) / .60) ** 2 + ((z - 1.0) / 1.10) ** 2 + ((y - .30) / .46) ** 2) * .5 - .5, np.maximum(np.maximum(np.abs(x - p) - .54, np.abs(z - .92) - .99), y - .50), .05); v = v + .030 * bruit(x, y, z, 3.5) + .014 * bruit(x, y, z, 9, 1) + .005 * bruit(x, y, z, 26, 2); d = scut(b, v, .03)
        return d + .018 * np.exp(-((x - p - .06) / .085) ** 2 - ((z - 1.50) / .10) ** 2 - ((y - .74) / .14) ** 2)
    o = [solide(f, (p - .80, .40, -.10), (p + .80, 1.25, 2.26), .026, "rue_terre", 5200, "terre")]; b = bmesh.new(); b.from_mesh(o[0].data); bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.y > 1.20 or abs(v.co.x - p) > .775 or v.co.z > 2.23 or v.co.z < -.07 for v in q.verts)], context="FACES"); b.to_mesh(o[0].data); b.free(); deplier(o[0], (1, 0, 0), (0, 0, 1), "rue_terre"); T = arbre(o[0]); r = random.Random(91)
    for i in range(34):                                                        # roots
        a = Vector((p + r.uniform(-.44, .44), .30, r.uniform(.5, 1.95))); h = T.ray_cast(a, Vector((0, 1, 0)))[0]
        if not h:
            continue
        P = [h + Vector((0, .05, .01)), h]; d = Vector((r.gauss(0, .3), -r.uniform(.3, .9), -.2)); q = h.copy(); l = r.uniform(.10, .60); m = 9
        for j in range(m):
            d = (d + Vector((r.gauss(0, .28), r.gauss(.05, .22), -.26))).normalized(); q = q + d * l / m; q.y = max(q.y, .20); P.append(q.copy())
        e = r.uniform(.002, .008) if i > 5 else r.uniform(.011, .020); R_ = [e * (1.15 - .95 * j / (len(P) - 1)) for j in range(len(P))]; o.append(tube(P, R_, "ecorce_frene", 5 if e < .009 else 8, cap=False))
        for j in range(r.randrange(1, 5)):
            s = r.randrange(3, len(P) - 1); w = P[s]; dd = Vector((r.gauss(0, 1), -abs(r.gauss(0, .6)), -.7)).normalized(); o.append(tube([w, w + dd * .03, w + dd * .06 + Vector((0, 0, -.03)), w + dd * .07 + Vector((r.gauss(0, .01), 0, -.09))], [R_[s] * .5, R_[s] * .38, .0009, .0004], "ecorce_frene", 4, cap=False))
    h = T.ray_cast(Vector((p + .13, .3, 1.86)), Vector((0, 1, 0)))[0]; c = Vector((h.x, h.y - .07, 1.36)); tr = tresse([h + Vector((0, .04, .02)), h + Vector((0, -.045, -.01)), h + Vector((.002, -.068, -.08)), c], .0095, graine=4); br = pendu(3, c + Vector((0, 0, -.004)), .5); return [Piece("voix_terre", o, son="terre", note="rien que la colline ; un creux à la hauteur d'un front"), Piece("voix_terre_tresse", tr + br, "libre", h, masse=.09, son="argent", note="le bracelet qui tintait derrière la porte de gauche ; pend à une tresse")]


@objet((-1.0, .30, -.15), (1.0, 1.85, 2.4), (.05, -1.5, 1.45), (0, 1.0, 1.0), (.7, -1.4, 1.8), haut=True, angle=50, expo=.5)
def voix_miroir():
    """Behind the second door, a hole in the rock just deep enough for a tall mirror."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); b = np.maximum(np.maximum(np.abs(x) - .95, np.abs(z - 1.08) - 1.18), np.maximum(.40 - y, y - 1.75)); q = np.clip((y - .4) / 1.1, 0, 1); v = rbox(x, y, z, (.02, .85, .98), (.60 + .02 * np.sin(z * 3), .66, 1.04 - .06 * q), .16); v = v + .050 * bruit(x, y, z, 2.6) + .024 * bruit(x, y, z, 6.5, 1) + .008 * bruit(x, y, z, 18, 2); return scut(b, v, .03)
    o = solide(f, (-.95, .40, -.10), (.95, 1.75, 2.26), .030, "roche_caverne", 5200, "niche"); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.y > 1.71 or abs(v.co.x) > .92 or v.co.z > 2.23 or v.co.z < -.07 for v in q.verts)], context="FACES"); b.to_mesh(o.data); b.free(); boxuv(o); return [Piece("voix_niche", [o], son="pierre")]


MIR = Tr(.0, 1.02, .015) @ Rz(.10) @ Rx(-.115)                   # the mirror leans back against the rock, turned a little. Own frame: x across, z up, glass towards -y


@objet((-.55, .55, -.05), (.55, 1.55, 2.0), (.10, -1.1, 1.45), (0, 1.1, .95), (.6, -1.2, 1.8), haut=True, angle=46, expo=.5, fond=("voix_niche",))
def miroir_grotte():
    """Mirror of a bride's wardrobe: walnut frame, its silver going. The sheet over it has slipped off one corner."""
    W, H = .62, 1.62; q = maille("glace", [(-W / 2 + .05, -.012, .055), (W / 2 - .05, -.012, .055), (W / 2 - .05, -.012, H - .055), (-W / 2 + .05, -.012, H - .055)], [(0, 1, 2, 3)], ["miroir_pique"], [0], [[(.1, .02), (.62, .02), (.62, .98), (.1, .98)]]); q["uv"] = 1; o = [q]
    o += [planche(.060, .034, H, (s * (W / 2 - .030), 0, H / 2), "noyer_use", .006, .0008) for s in (-1, 1)] + [planche(W - .12, .034, .060, (0, 0, z), "noyer_use", .006, .0008) for z in (.030, H - .030)] + [planche(W - .06, .008, H - .06, (0, .014, H / 2), "bois_blanc", .001)]
    o.append(lisser(plaque([[(-.30, 0), (.30, 0), (.27, .045), (.16, .060), (.09, .105), (0, .125), (-.09, .105), (-.16, .060), (-.27, .045)]], .022, .004, "noyer_use"), 40)); poser([o[-1]], M=Tr(0, .011, H - .004) @ Rx(PI / 2)); g = Tr(.0, .0, 0)
    n, m = 78, 96; w, h = 1.16, 1.42; T = SIZE["drap_lave"]; V, UV, haut_ = [], [], set(); a = .46; zt = H + .125 + .014; col = [box((W + .012, .046, H + .02), (0, 0, H / 2), "noir", bev=.006), box((.56, .040, .22), (0, .004, H + .03), "noir", bev=.006), box((2.4, 2.4, .05), (0, 0, -.026), "noir", bev=0)]
    for j in range(m + 1):                                                      # a sheet thrown askew over the top; what is above the edge goes behind
        for i in range(n + 1):
            u, v = (i / n - .5) * w, (j / m - .5) * h; x = -.10 + (u * math.cos(a) - v * math.sin(a)) * .90; z = H - .30 + u * math.sin(a) + v * math.cos(a); k = .020 * math.sin(x * 34 + 1.2 * math.sin(z * 5)) + .012 * math.sin(x * 61 + z * 9); d_ = z - zt; f = -.036 - abs(k) - .012
            if d_ > .085:
                q = (x, .040 + abs(k), zt - (d_ - .085))
            elif d_ > 0:
                q = (x, f + (d_ / .085) * (.040 - f), zt + .012 + .3 * abs(k)); haut_.add(len(V))
            else:
                q = (x, f, z)
            V.append(q); UV.append(((u + w) / T, (v + h) / T))
    d = make("drap", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], "drap_lave", True, UV); d = tissu(d, col, lambda i: i in haut_ and abs(V[i][0]) < .24, 44, .30, .30, 2.4, 6500, .0018, True, 20); d["uv"] = 1; [bpy.data.objects.remove(q) for q in col]; return [Piece("miroir_grotte", poser(o, M=MIR), son="bois", note="miroir_pique : matière miroir, comme les autres ; ne reflète pas le joueur mais ce qui est derrière lui"), Piece("miroir_grotte_drap", poser([d], M=MIR), son="tissu", note="glissé d'un côté : on voit déjà un coin de la glace")]


# ------------------------------------------------------------------ the way in, the room
AXE = [(2.05, .20, .0), (2.05, 1.5, .0), (2.30, 3.0, -.02), (2.95, 4.6, -.10), (2.95, 6.3, -.22), (2.0, 7.9, -.30), (.75, 9.2, -.32)]
LARG = [.60, .58, .50, .44, .47, .52, .62]                     # half width along it
VOUTE = [2.02, 1.98, 1.72, 1.32, 1.36, 1.70, 1.95]             # height: one has to stoop in the middle
SALLE = (-.35, 11.15, 2.45, 2.15, 2.25, -.32)                   # centre, radii, height, floor
FOND = (-.35, 13.30)                                           # the last door


def fil_g(x, y):
    """Nearest point of the passage: distance across, half width, height, floor."""
    if "g" not in _S:
        P = np.array([tuple(p) for p in spline(AXE, 24)]); t = np.linspace(0, len(AXE) - 1, len(P)); _S["g"] = P, np.interp(t, range(len(AXE)), LARG), np.interp(t, range(len(AXE)), VOUTE), cKDTree(P[:, :2])
    P, l, h, T = _S["g"]; x, y = np.broadcast_arrays(x, y); d, i = T.query(np.stack([x.ravel(), y.ravel()], 1)); return d.reshape(x.shape), l[i].reshape(x.shape), h[i].reshape(x.shape), P[i, 2].reshape(x.shape)


def sol_g(x, y):
    d, l, h, z0 = fil_g(x, y); k = rampe((np.asarray(y) - 8.3) / 1.2); return z0 * (1 - k) + SALLE[5] * k + .030 * vn(x, y, .9, 65) + .014 * vn(x, y, 2.6, 66) + .005 * vn(x, y, 8, 67) - .030 * np.exp(-(d / .22) ** 2) * (1 - k) - .05 * np.exp(-(((np.asarray(x) - SALLE[0]) / 1.1) ** 2 + ((np.asarray(y) - 10.9) / 1.0) ** 2))


@objet((-3.4, .30, -.80), (4.2, 14.2, 2.7), (2.05, .75, 1.35), (2.45, 3.4, .75), (2.3, .7, 1.5), angle=70, expo=.6)
def grotte_galerie():
    """Dug by nobody: the rock is polished at the height of a shoulder on both sides. It lowers until one stoops, turns, and opens on a round room; at the far end, a door frame let into the rock."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); d, l, h, z0 = fil_g(x, y) if x.ndim < 3 else [q[..., None] for q in fil_g(x[..., 0], y[..., 0])]; t = np.clip((z - z0) / h, -.3, 2); w = l * (1.0 + .10 * np.sin(np.clip(t, 0, 1) * PI) - .42 * np.clip(t - .45, 0, 1) ** 1.6); a = np.maximum((d - w) * .8, z - z0 - h * (1 - .22 * np.clip(d / l, 0, 1.4) ** 2.2)); cx, cy, rx, ry, H, zs = SALLE; s = (np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + (np.maximum(0, z - zs - .35) / (H - .35)) ** 2) - 1) * 1.9
        v = sunion(a, s, .30); v = sunion(v, np.maximum(np.maximum(np.abs(x - FOND[0]) - .72, z - zs - 2.02), np.maximum(12.4 - y, y - FOND[1] - .30)), .04); u = np.exp(-((z - z0 - 1.15) / .40) ** 2) * (y < 8.5); v = v + (1 - .6 * u) * (.085 * bruit(x, y, z, 1.35) + .045 * bruit(x, y, z, 3.4, 1) + .016 * bruit(x, y, z, 9, 2)) * np.clip((y - .55) / .8, .15, 1) * (1 - .8 * np.exp(-((x - FOND[0]) / 1.0) ** 4) * smooth_(y, 12.6, 13.0)); return np.maximum(-v, np.maximum.reduce([-3.35 - x, x - 4.15, .42 - y, y - 14.1, -.75 - z, z - 2.65]))
    o = solide(f, (-3.35, .42, -.75), (4.15, 14.1, 2.65), .062, "roche_caverne", 30000, "galerie"); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.x < -3.30 or v.co.x > 4.10 or v.co.y < .47 or v.co.y > 14.05 or v.co.z < -.70 or v.co.z > 2.60 for v in q.verts)], context="FACES")
    zs = {}; C = [q.calc_center_median() for q in b.faces]; z = sol_g(np.array([c.x for c in C]), np.array([c.y for c in C])); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i, c in enumerate(C) if c.z < z[i] - .16], context="FACES"); b.to_mesh(o.data); b.free(); boxuv(o); return [Piece("grotte_galerie", [o], son="pierre", note="passage de 9 m derrière la porte de droite, salle ronde de 4,9 m sur 4,3 m ; on s'y baisse au milieu (1,32 m)")]


@objet((-3.4, .30, -.80), (4.2, 13.8, .2), (2.1, .9, 1.4), (2.4, 3.2, 0), (2.3, .7, 1.5), angle=64, expo=.6, fond=("grotte_galerie",))
def grotte_sol():
    d_ = lambda x, y: float(fil_g(np.array([x]), np.array([y]))[0][0]) < .95 or ((x - SALLE[0]) / (SALLE[2] + .30)) ** 2 + ((y - SALLE[1]) / (SALLE[3] + .30)) ** 2 < 1 or abs(x - FOND[0]) < .85 and 12.6 < y < 13.62; return [Piece("grotte_sol", [nappe("sol", sol_g, lignes(-3.1, 4.0, .065), lignes(.42, 13.62, .065), "sol_caverne", d_, 9000)], son="terre")]


# ------------------------------------------------------------------ the round room
ZS = SALLE[5]
sol1 = lambda x, y: float(sol_g(np.array([[x]]), np.array([[y]]))[0, 0])
VUE_S = dict(angle=62, expo=.5, fond=("grotte_galerie", "grotte_sol"))


def livrees(*noms):
    """Delivered pieces as one ray-casting tree; they leave the scene at once."""
    O = [cles(o) for o in charger("foret", noms)]; q = join(O, "tmp"); T = arbre(q); bpy.data.objects.remove(q); return T


def cles(o):
    """Marks an imported mesh as one of ours."""
    o["mat"], o["room"], o["uv"] = o.data.materials[0].name.lstrip("_").split(".")[0], "foret", 1; return o


def tout_importer(chemin):
    a = set(bpy.data.objects); importer(chemin); return [cles(o) for o in bpy.data.objects if o not in a and o.type == "MESH"]


@objet((-1.25, 12.85, -.45), (.55, 13.80, 1.95), (.35, 11.1, 1.15), (FOND[0], 13.2, .75), (1.1, 11.0, 1.5), haut=True, angle=64, expo=.5, fond=("grotte_galerie", "grotte_sol"))
def porte_fond():
    """The old door of the corridor, frame and all, seen from the side one knocks from."""
    R_ = Tr(FOND[0], 12.98 + 11.65, ZS) @ Rz(PI); c = poser(tout_importer("couloir/encadrement_ancien.glb"), M=R_); o = poser(tout_importer("couloir/porte_ancienne.glb"), M=R_ @ Tr(-.48, 11.16, .06)); g = R_ @ Vector((-.48, 11.16, .06))
    return [Piece("encadrement_fond", c, son="pierre"), Piece("porte_fond", o, "ouvrant", tuple(g), (0, 0, 1), 95, masse=38, son="bois", note="la même que porte_ancienne du couloir, vue de l'autre côté : cette fois, c'est le joueur qui frappe")]


@objet((.40, 10.45, -.45), (1.65, 11.75, .20), (-.35, 10.1, .75), (1.0, 11.1, -.2), (-.3, 11.6, 1.1), angle=42, expo=.5, fond=("grotte_galerie", "grotte_sol"))
def foyer_grotte():
    """Three stones and a fire that somebody keeps: ash of many nights, embers, a pot."""
    X, Y = 1.02, 11.10; r = random.Random(95); z = lambda x, y: sol1(x, y) + .055 * math.exp(-(((x - X) ** 2 + (y - Y) ** 2) / .085)) + .004 * noise.noise(Vector((x * 30, y * 30, 2))); f = np.vectorize(z); o = [nappe("cendre", lambda x, y: f(x, y) + .006 - .03 * rampe((np.hypot(x - X, y - Y) - .30) / .16), lignes(X - .46, X + .46, .034), lignes(Y - .46, Y + .46, .034), "cendre_fine", lambda x, y: math.hypot(x - X, y - Y) < .45)]
    for k in range(9):
        a = k * .698 + r.uniform(-.12, .12); t = r.uniform(.075, .125); q = bloc(t, 9500 + k, .7, 160); q.data.materials[0] = material("gres_mousse" if k % 3 else "charbon_bois"); boxuv(q, None, (r.random(), r.random())); o += poser([q], M=Tr(X + math.cos(a) * .37, Y + math.sin(a) * .37, z(X + math.cos(a) * .37, Y + math.sin(a) * .37) + t * .32) @ Rz(r.uniform(0, 6)))
    B, L = [], []
    for k in range(4):
        a = k * 1.5 + .4; d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((X, Y, z(X, Y) + .022)); l = r.uniform(.30, .50); q = rondin(c + d * .04, c + d * l + Vector((0, 0, .05)), .027, .020, 960 + k, "ecorce_zeen", 9, 8); q.data.materials.append(material("charbon_bois"))
        for pl in q.data.polygons:
            if math.hypot(pl.center.x - X, pl.center.y - Y) < l * .55:
                pl.material_index = 1
        L.append(q)
    for k in range(70):
        a, q = r.random() * 6.28, abs(r.gauss(0, .085)); x, y = X + math.cos(a) * q, Y + math.sin(a) * q; t = r.uniform(.011, .028); B += poser([gravat(t, 9600 + k, "braise_vive" if r.random() < .7 else "charbon_bois", r.uniform(.55, .85), 44)], (x, y, z(x, y) + t * r.uniform(.05, .5)), r.random() * 6)
    return [Piece("foyer_grotte", o, son="cendre"), Piece("foyer_grotte_buches", L, son="bois"), Piece("foyer_grotte_braises", B, son="gravier", note="braise_vive : matière lumineuse, à faire palpiter ; seule lumière de la salle avec la lampe de la table")]


TX, TY = -.72, 10.98


def rond_nappe(f, cx, cy, R_, nr, na, mat):
    """Height field on a disc, its rim perfectly round. f(x, y) on arrays, in the frame of the centre."""
    q, a = np.meshgrid(np.linspace(0, 1, nr + 1)[1:] ** .9 * R_, np.linspace(0, 2 * PI, na, endpoint=False), indexing="ij"); x, y = np.r_[0, (q * np.cos(a)).ravel()], np.r_[0, (q * np.sin(a)).ravel()]; z = f(x, y); T = SIZE[mat]; F_ = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]
    o = maille("rond", [(float(u) + cx, float(v) + cy, float(w)) for u, v, w in zip(x, y, z)], F_, [mat], [0] * len(F_), [[(x[k] / T + .3, y[k] / T + .3) for k in f_] for f_ in F_]); o["uv"] = 1; return lisser(o, 80)


def cuillere(g):
    """Wooden spoon, long handle, lying on its back. Along +y."""
    r = random.Random(g)
    def f(x, y, z):
        b = ellips(x, y, z, (0, .030, .009), (.021, .031, .012)); b = scut(b, ellips(x, y, z, (0, .030, .0175), (.0185, .028, .0125)), .0015); return sunion(b, capsule(x, y, z, (0, .055, .010), (.004, .185, .013), .0046, .0062), .006)
    q = solide(f, (-.026, -.004, -.004), (.026, .196, .024), .0021, "bois_vieux", 520, "cuillere"); boxuv(q, None, (r.random(), r.random())); return [q]


@objet((-1.68, 10.30, -.42), (.25, 11.70, .30), (.35, 9.75, .85), (TX, TY, -.05), (.7, 10.6, 1.2), angle=36, expo=.5, fond=("grotte_galerie", "grotte_sol"))
def table_grotte():
    """A low table laid for two. One bowl has been used many times, the other never."""
    z0 = max(sol1(TX + a, TY + b) for a in (-.2, .2) for b in (-.2, .2)); r = random.Random(44); M = Tr(TX, TY, z0 + .002) @ Rz(.4); H = .262
    o = [tour(arrondi([(0, H - .026), (.355, H - .026), (.372, H - .018), (.374, H + .006), (.366, H + .012), (.352, H + .004), (.344, H), (0, H)], .003, 2), "bois_vieux", 56)]; boxuv(o[0])
    for k in range(3):
        a = k * 2 * PI / 3 + .3; d = Vector((math.cos(a), math.sin(a), 0)); o.append(rondin(d * .20 + Vector((0, 0, H - .015)), d * .285 + Vector((0, 0, -.004)), .024, .018, 97 + k, "bois_vieux", 7, 10, .25, 0))
    t = Piece("table_grotte", poser(o, M=M), "libre", masse=6.5, son="bois"); zt = z0 + .002 + H; h = Vector((TX, TY, zt)); pl = ecuelle(.195, .070, "cedre", 5.0, 44); g = rond_nappe(lambda x, y: .050 + .034 * np.exp(-((x ** 2 + y ** 2) / .012)) - .020 * np.exp(-((x ** 2 + y ** 2) / .0011)) + .0012 * np.vectorize(lambda a, b: noise.noise(Vector((a * 160, b * 160, 1))))(x, y) - .030 * rampe(((x - .085) * .8 + (y - .05) * .6) / .05), 0, 0, .1665, 16, 56, "semoule_grain"); P = [t, Piece("plat_grotte", poser(pl + [g], M=Tr(h.x, h.y, zt + .002)), "libre", masse=2.1, son="bois", note="couscous encore tiède ; la part du bord est entamée d'un côté")]
    for k, (a, tex) in enumerate(((3.5, "poterie_kabyle"), (.35, "terre_cuite"))):
        c = h + Vector((math.cos(a) * .275, math.sin(a) * .275, .002)); P.append(Piece("bol_grotte_%d" % (k + 1), poser(ecuelle(.066, .048, tex, 6 + k, 30), tuple(c)), "libre", masse=.22, son="terre cuite", note=("ébréché par l'usage", "neuf : il attend quelqu'un")[k])); b = a + (.52 if k else -.55); c = h + Vector((math.cos(b) * .262, math.sin(b) * .262, .0010)); P.append(Piece("cuillere_grotte_%d" % (k + 1), poser(cuillere(50 + k), M=Tr(*c) @ Rz(b + PI / 2 + .5) @ Tr(0, -.09, 0)), "libre", masse=.03, son="bois"))
    for k, a in enumerate((3.5, .35)):                                          # mats of plaited esparto
        cx, cy = TX + math.cos(a) * .66, TY + math.sin(a) * .66; q = rond_nappe(lambda x, y: np.vectorize(sol1)(x + cx, y + cy) + .016 + .0035 * np.cos(np.hypot(x, y) * 2 * PI / .036) - .008 * rampe((np.hypot(x, y) - .27) / .02) - .010 * (1 - k) * np.exp(-((x ** 2 + y ** 2) / .02)), cx, cy, .292, 30, 40, "alfa_tresse"); m_ = q.modifiers.new("e", "SOLIDIFY"); m_.thickness, m_.offset = .010, -1; apply(q); P.append(Piece("natte_grotte_%d" % (k + 1), [q], son="paille", note=("creusée par qui s'y assoit", "neuve")[k]))
    lp = h + Vector((math.cos(2.0) * .285, math.sin(2.0) * .285, .001)); P.append(Piece("lampe_table", poser(mesbah(1), M=Tr(*lp) @ Rz(2.0)), "libre", masse=.35, son="terre cuite", note="allumée")); return P


def brin_bracelets(P0, l, n, g, d=Vector((0, 0, -1)), noeud=None):
    """One braid with n bracelets tied along it, hung from P0 (list of points before the free length)."""
    r = random.Random(g); a = Vector(P0[-1]); P = [Vector(p) for p in P0]; m = 6
    for i in range(1, m + 1):
        P.append(a + d * (l * i / m) + Vector((r.gauss(0, .004), r.gauss(0, .004), 0)))
    o = tresse(P, r.uniform(.0062, .0082), graine=g, seg=3, tours=5); f = r.uniform(0, 6.28)
    for i in range(n):
        t = (i + .75 + r.uniform(-.15, .15)) / n; c = a + d * (l * t); b = f + i * 2.2; e = Vector((math.cos(b), math.sin(b), 0)) * .012; o += pendu(g * 7 + i, c + e, r.uniform(0, 6.28), r.uniform(-.30, .30)); o.append(tube([c + Vector((math.cos(k) * .0125, math.sin(k) * .0125, .0006 * k)) for k in np.linspace(0, 6.28 * 2, 13)], .0015, "laine_rouge", 3, cap=False))
    return o


@objet((-3.3, 9.6, -.4), (-1.2, 12.9, 1.9), (.55, 10.9, 1.0), (-2.6, 11.3, .85), (.9, 11.9, 1.4), **VUE_S)
def mur_bracelets():
    """One peg, one braid for every woman who opened. The peg in the middle has just been cut."""
    T = livrees("grotte_galerie"); r = random.Random(63); C = Vector((SALLE[0], SALLE[1], ZS + 1.62)); P = []; ch = []; n = 11
    for k in range(n):
        a = PI + (k - (n - 1) / 2) * .155 + r.uniform(-.02, .02); v = 1 if k % 2 else 0; o_ = Vector((C.x, C.y, C.z - .17 * v + r.uniform(-.03, .03))); h, nn, _, _ = T.ray_cast(o_, Vector((math.cos(a), math.sin(a), 0)))
        if not h:
            continue
        d = (Vector((-math.cos(a), -math.sin(a), 0)) + Vector((0, 0, .22))).normalized(); b = h + d * .115; vide_ = k == n // 2; ch.append(rondin(h - d * .05, b, .0125, .0105, 640 + k, "bois_coupe" if vide_ else "bois_vieux", 5, 8, .3, 0))
        if vide_:
            continue
        for j in range(1 + (k % 3 == 0)):
            t = b - d * (.018 + .034 * j); ax = Vector((-d.y, d.x, 0)).normalized(); tour_ = [t + (ax * math.cos(q) + Vector((0, 0, 1)) * math.sin(q)) * .0190 for q in np.linspace(PI, 0, 5)]; l = r.uniform(.45, .90); o = brin_bracelets(tour_, l, max(4, int(l / .115)), 1000 + k * 10 + j); P.append(Piece("tresse_mur_%d" % (len(P) + 1), o, "libre", tuple(t), masse=.32, son="argent", note="suspendue par son origine ; tinte quand on la frôle"))
    return [Piece("chevilles_mur", ch, son="bois", note="celle du milieu est vide, fraîchement taillée")] + P


# ------------------------------------------------------------------ before the doors
@objet((-3.3, -5.6, -.12), (3.3, -2.4, 1.1), (-1.5, -7.6, 1.6), (0, -3.6, .35), "lune", angle=58, expo=.9)
def chaises_clairiere():
    """Five folding chairs of the wake, in an arc before the doors, as for people who listen. The one in the middle is turned to the wood."""
    P = []
    for i, (x, y) in enumerate(((-2.45, -3.25), (-1.28, -3.92), (.02, -4.15), (1.30, -3.86), (2.52, -3.20))):
        a = math.atan2(-(0 - x) * .6, .3 - y) + (.06, -.05, PI + .10, .03, -.08)[i]; M = Tr(x, y, max(t1(x + u, y + v) for u in (-.2, .2) for v in (-.2, .2)) + .001) @ Vector((0, 0, 1)).rotation_difference(normale(x, y, .25)).to_matrix().to_4x4() @ Rz(a); P.append(Piece("chaise_foret_%d" % (i + 1), poser(chaise_pliante(True), M=M), "libre", masse=3.4, son="métal et bois", note="les mêmes que devant la maison" + (" ; tournée vers le bois" if i == 2 else "")))
    return P


@objet((-2.9, -.95, -.05), (2.6, -.25, .2), (-.6, -2.2, 1.35), (0, -.5, .0), (-1.6, -1.8, 2.0), angle=70, expo=.5, fond=("grotte_seuil", "grotte_mur", "falaise_milieu"))
def chaussures_seuils():
    """A pair at every door, toes to the wood of the door, as one leaves them before going in."""
    from objets_lit import pantoufle
    from objets_tala import savate
    P = []; z = lambda x, y: float(seuil_z(np.array([x]), np.array([y]))[0]) + .011
    b = tout_importer("couloir/babouches_cuir.glb"); c = np.concatenate([np.array([v.co for v in q.data.vertices]) for q in b]); lo, hi = c.min(0), c.max(0); m = (lo + hi) / 2; x, y = PORTES[0] + .03, -.52; P.append(Piece("babouches_seuil", poser(b, M=Tr(x, y, z(x, y)) @ Rz(-1.0) @ Tr(-m[0], -m[1], -lo[2])), "libre", masse=.7, son="cuir", note="des babouches d'homme"))
    o = []
    for s, dx, a in ((-1, -.062, .06), (1, .058, -.07)):
        x, y = PORTES[1] + dx, -.50; o += poser(pantoufle(-s), (x, y, z(x, y)), a)
    P.append(Piece("pantoufles_seuil", o, "libre", masse=.24, son="tissu", note="les pantoufles rouges de Nna Tassadit")); o = []
    for s, dx, a in ((1, .055, -.10), (-1, -.060, .16)):
        x, y = PORTES[2] + dx, -.60; o += poser(savate(s, 1), M=Tr(x, y, z(x, y)) @ Rz(a) @ Matrix.Scale(.70, 4))
    P.append(Piece("savates_seuil", o, "libre", masse=.13, son="plastique", note="des savates d'enfant, mouillées")); return P


LAMPES = tuple((p - .66 if p < 1 else p + .66, -.44) for p in PORTES)


@objet((-3.1, -.85, -.12), (3.1, -.05, .42), (-.5, -2.4, 1.2), (0, -.4, .1), (-1.6, -1.8, 2.0), angle=70, expo=.5, fond=("grotte_seuil", "grotte_mur", "falaise_milieu"))
def lampes_portes():
    """An oil lamp on a flat stone beside each door."""
    P = []; S_ = []
    for i, (x, y) in enumerate(LAMPES):
        q = bloc(.17, 8800 + i, .34, 190); q.data.materials[0] = material("gres_mousse"); boxuv(q, None, (.3 * i, .2)); poser([q], M=Tr(x, y, .045) @ Rz(i * 2.0)); h = arbre(q).ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))[0]; S_.append(q); P.append(Piece("lampe_porte_%d" % (i + 1), poser(mesbah(1), M=Tr(x, y, h.z - .002) @ Rz((-1.9, -1.2, -1.4)[i]) @ Matrix.Scale(1.25, 4)), "libre", (x, y, round(h.z, 4)), masse=.6, son="terre cuite", note="lampe à huile, une par porte"))
    return [Piece("pierres_lampes", S_, son="pierre")] + P


@objet((-3.6, -2.2, 1.2), (3.6, .2, 4.0), (-.5, -4.6, 1.5), (0, -.8, 2.4), (-2.6, -4.2, 2.6), angle=72, expo=.7, fond=("grotte_mur", "falaise_milieu", "falaise_haut", "foret_terrain"))
def bracelets_pendus():
    """Braids and bracelets hung from the overhang, at the height of a face. The wind makes them talk; one of them does not wait for the wind."""
    T = livrees("falaise_milieu"); P = []; r = random.Random(64)
    for i, (x, y, bas) in enumerate(((-3.05, -.95, 1.52), (-1.22, -.62, 1.74), (-.86, -.86, 1.62), (.92, -.70, 1.70), (1.18, -.98, 1.58), (3.02, -.80, 1.55), (-.10, -1.42, 1.98))):
        h = T.ray_cast(Vector((x, y, 1.6)), Vector((0, 0, 1)))[0]
        if not h or h.z > 4.6:
            print("   pas de roche au-dessus de", x, y); continue
        o = brin_bracelets([h + Vector((0, 0, .06)), h - Vector((0, 0, .03))], h.z - .03 - bas, 3 + i % 3, 1500 + i); P.append(Piece("bracelets_pendus_%d" % (i + 1), o, "libre", tuple(h), masse=.35, son="argent", note="suspendus par leur origine ; le vent les fait tinter"))
    return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
