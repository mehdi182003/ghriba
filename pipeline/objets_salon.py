"""The living room of the 80s house, prop by prop, for Unreal. One .glb per part, one picture per prop.

usage: objets_salon.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_salon.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see salon/pieces.json.
"""
from rustique import *
from drapes import tomber, garder, drape, longueurs, laisses

lieu("salon")
X0, X1, Y0, Y1, H = -5.35, -1.15, 3.0, 7.6, 2.85


PIECE = ("salon_sol", "salon_plafond", "salon_mur_fenetre", "salon_mur_couloir", "salon_mur_entree", "salon_mur_fond")


@decor
def piece(nom, q):
    """The real room round the prop, for the pictures."""
    for k in PIECE + (() if nom in ("fenetre_salon", "salon_mur_fenetre") else ("fenetre_salon", "volet_salon_g", "volet_salon_d")) + (() if nom in ("salon_sol", "tapis") else ("carreau_descelle",)):
        if k != nom:
            charger("salon", (k,))


# ------------------------------------------------------------------ television and its cabinet, against the wall of the corridor
TV = Tr(-1.745, 6.55, .545) @ Rz(-PI / 2)                    # viewer's right -> -Y, depth -> +X
MEUBLE = Tr(-1.792, 6.55, 0) @ Rz(-PI / 2)
XE, ZC = .062, .254                                          # centre of the screen, centre of the casing


def masque(x, y, z):
    """Moulded front: funnel around the tube, control panel, loudspeaker recess."""
    x, y, z = np.broadcast_arrays(x, y, z); w = z - ZC
    d = rbox(x, y, w, (0, .023, 0), (.3165, .011, .2275), .003); t = np.clip((y - .010) / .022, 0, 1); t = t * t * (3 - 2 * t)
    e = rect2(x - XE, w, (1, 1), 0) * 0; hw, hh, r = .2535 - .0135 * t, .2100 - .0150 * t, .046 + .010 * t
    a, b = np.abs(x - XE) - (hw - r), np.abs(w) - (hh - r); e = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
    d = sunion(d, np.maximum(np.abs(e - .0030) - .0022, np.abs(y - .012) - .0022) - .0008, .0025)                     # raised lip round the tube
    d = scut(d, e, .004)
    d = scut(d, rbox(x, y, w, (-.2555, .010, -.1130), (.0505, .013, .1010), .005), .0022)                             # loudspeaker
    d = scut(d, rbox(x, y, w, (-.2555, .010, .1010), (.0505, .0040, .1065), .005), .0018)                             # controls
    return d


def capot(x, y, z):
    """Pressed back shell, tapering to the neck of the tube, louvred."""
    x, y, z = np.broadcast_arrays(x, y, z); w = z - ZC; t = np.clip((y - .240) / .175, 0, 1); k = t * t * (3 - 2 * t); hw, hh, r = .309 - .125 * k, .220 - .085 * k, .030
    a, b = np.abs(x) - (hw - r), np.abs(w + .02 * k) - (hh - r); e = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
    d = sinter(e * .88, np.abs(y - .333) - .093, .014)
    f = np.maximum(np.maximum(np.abs((x + 1) % .016 - .008) - .0026, np.abs(w - .035) - .062), np.abs(x) - .160); d = scut(d, np.maximum(f, -(e + .006)), .0016)          # vertical slots on the slope
    g = np.maximum(np.maximum(np.abs((y + 1) % .012 - .006) - .0022, np.abs(np.abs(x) - .11) - .050), np.abs(y - .300) - .030); return scut(d, np.maximum(np.maximum(g, -(e + .006)), -w), .0014)


def bouton_tv(r, h, cran):
    """Fluted knob with a chromed cap and a pointer, axis +Z."""
    p = arrondi([(r, .0008), (r, .0042), (r * .80, .0060), (r * .76, h - .0015), (r * .62, h), (0, h)], [0, .0012, .0010, .0014, .0010, 0], 1); o = tour(p, "plastique_noir", 48)
    for v in o.data.vertices:
        q, a = math.hypot(v.co.x, v.co.y), math.atan2(v.co.y, v.co.x)
        if v.co.z > .0052 and q > r * .60:
            k = 1 - .045 * (.5 + .5 * math.cos(a * 16)); v.co.x *= k; v.co.y *= k
    o.data.update(); c = tour(arrondi([(r * .60, h - .0004), (r * .60, h + .0010), (r * .48, h + .0006), (0, h + .0006)], .0004, 2), "chrome", 40)
    return poser([lisser(o, 50), c, box((r * .10, r * .50, .0008), (0, r * .36, h + .0009), "email_jauni", bev=.0002)], rz=-cran)


def antenne_tige(a, b, sections=5, r=.0034, courbe=0.0):
    """Telescopic rod: nested chrome tubes, ball at the tip."""
    a, b = Vector(a), Vector(b); d = b - a; o = []; n = d.normalized(); s = n.cross(Vector((0, 1, .2))).normalized(); at = lambda t: a + d * t + s * courbe * max(0, t - .55) ** 2 * 4
    for i in range(sections):
        q = r * (1 - .15 * i); t0, t1 = i / sections, (i + 1) / sections; o.append(tube([at(t0 + (t1 - t0) * k / 4 - (.004 if k == 0 else 0)) for k in range(5)], q, "chrome", 7)); o.append(tube([at(t1 - .006), at(t1)], q * 1.10, "chrome", 7))
    o.append(tour(arrondi([(0, -.0042), (.0042, 0), (0, .0042)], .0034, 5), "chrome", 14, at(1))); return o, at


def crochet(X, r0, ep=.00085):
    """Crocheted doily: rounds of cotton and shells between them. X: flat (x, y) -> drooping surface point."""
    o = []; add = lambda P, r=ep, c=False: o.append(tube([X(*p) for p in P], r, "coton", 3, cap=not c))
    cer = lambda q, m, f=0.0, k=0: [(q * (1 + f * math.cos(k * a)) * math.cos(a), q * (1 + f * math.cos(k * a)) * math.sin(a)) for a in np.linspace(0, 2 * PI, m + 1)]
    for q in (.006, .009, .030, .0325, .062, .0645, .100, .1025):
        add(cer(q, 16 if q < .02 else 48), ep * 1.15, True)
    for q0, q1, n in ((.009, .030, 24), (.0645, .100, 48)):                    # bars
        for i in range(n):
            a = 2 * PI * i / n; add([(q * math.cos(a), q * math.sin(a)) for q in np.linspace(q0, q1, 7 if q0 > .05 else 2)])
    for i in range(16):                                                        # shells of the middle round
        a = 2 * PI * i / 16; w = PI / 16
        for k in np.linspace(-1, 1, 7):
            add([((.0325 + .0295 * t) * math.cos(a + k * w * .92 * t), (.0325 + .0295 * t) * math.sin(a + k * w * .92 * t)) for t in np.linspace(0, 1, 3)])
    for i in range(24):                                                        # pineapple border: arcs, bars and picots
        a = 2 * PI * i / 24; w = PI / 24
        for q0, h in ((.1025, .020), (.1025, .030), (.1025, .0385)):
            add([((q0 + h * math.sin(PI * t) ** .75) * math.cos(a + (2 * t - 1) * w * (.55 + 14 * h)), (q0 + h * math.sin(PI * t) ** .75) * math.sin(a + (2 * t - 1) * w * (.55 + 14 * h))) for t in np.linspace(0, 1, 9)], ep * 1.1)
        for k in np.linspace(-.8, .8, 7):
            add([((.1025 + h) * math.cos(a + k * w * (.6 + 12 * h)), (.1025 + h) * math.sin(a + k * w * (.6 + 12 * h))) for h in np.linspace(0, .0385 * math.sqrt(1 - .55 * k * k) - .002, 3)])
        for k in (-.5, 0, .5):
            c = .1025 + .0385 * math.sin(PI * (.5 + k * .5)) ** .75 + .0015; b = a + k * w; add([(c * math.cos(b) + .0024 * math.cos(t), c * math.sin(b) + .0024 * math.sin(t)) for t in np.linspace(0, 2 * PI, 6)], ep * .9, True)
    return o


@objet((-1.78, 6.02, .54), (-1.28, 7.08, 1.55), (-2.86, 6.02, 1.16), (-1.55, 6.55, .93), (-2.75, 7.35, 1.75), fond=("meuble_tele", "meuble_tele_porte_g", "meuble_tele_porte_d"))
def television():
    m = "teck"; P = []
    prof_ = arrondi([(.014, .034), (.014, .003), (.011, 0), (.003, 0), (0, .003), (0, .243), (.003, .246), (.014, .246), (.014, .232)], [0, .001, .002, .002, .002, .002, .001, .001, 0], 2)
    c = [loft([[(x, y, z + ZC) for x, z in rrect(.660 - 2 * d, .484 - 2 * d, .034 - d, 7)] for d, y in prof_], m)]
    c.append(loft([[(x, y, z + ZC) for x, z in rrect(.632 - 2 * d, .456 - 2 * d, .020 - d, 7)] for d, y in arrondi([(-.0006, .0125), (-.0006, .0100), (.0024, .0092), (.0040, .0115), (.0040, .0150)], .0010, 2)], "chrome"))      # bright line between wood and plastic
    c.append(solide(masque, (-.3165, .008, ZC - .2275), (.3165, .035, ZC + .2275), .0011, "plastique_noir", 9200, "facade")); c.append(solide(capot, (-.311, .238, .02), (.311, .428, .485), .0019, "plastique_noir", 4600, "capot"))
    V, U, F_ = [], [], []; n, nr = 28, 12                                      # picture tube: rings of the outline, bulging
    for i in range(nr + 1):
        s = i / nr
        for x, z in rrect(.4900, .4000, .060, 6):
            x, z = x * s, z * s; V.append((x + XE, .0300 - .0220 * (1 - .5 * ((x / .245) ** 2 + (z / .200) ** 2)), z + ZC)); U.append((min(1, max(0, x / .480 + .5)), min(1, max(0, z / .390 + .5))))
    for i in range(nr):
        F_ += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    e = make("ecran", V, F_, "ecran", True, U); bm = bmesh.new(); bm.from_mesh(e.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(e.data); bm.free()
    if sum(p.normal.y * p.area for p in e.data.polygons) > 0:
        e.data.flip_normals()
    c.append(e)
    c.append(loft([[(x + XE, y, z + ZC) for x, z in rrect(.4806 + 2 * d, .3906 + 2 * d, .057 + d, 7)] for d, y in arrondi([(.0010, .0230), (-.0022, .0205), (-.0030, .0262)], .0008, 2)], "caoutchouc"))      # gasket
    for i in range(16):                                                        # louvres of the loudspeaker over black cloth
        c.append(box((.0990, .0034, .0058), (-.2555, .0165, ZC - .2065 + .0125 * i), "plastique_noir", (-.35, 0, 0), .0008))
    c.append(box((.100, .001, .201), (-.2555, .0225, ZC - .113), "noir", bev=0))
    c += poser([plaque([[(a, b) for a, b in rrect(.094, .202, .004, 3)]], .0012, .0003, "alu_brosse")], M=Tr(-.2555, .0136, ZC + .101) @ AXE_Y)
    K = [(.945 - .545, .0215, .024, .7, "canaux"), (.880 - .545, .0128, .017, -.5, "volume"), (.843 - .545, .0128, .017, 1.1, "lumiere")]; face = .0128
    for z, r, h, cran, nom in K:                                               # printed marks round each knob
        if nom == "canaux":
            for i in range(1, 13):
                a = PI / 2 - i * PI / 6; c.append(lettrage(str(i), .0048, .00012, "noir", Tr(-.2555 + .0315 * math.cos(a), face, z + .0305 * math.sin(a)) @ AXE_Y))
        else:
            for i in range(9):
                a = -PI / 4 + i * 1.5 * PI / 8; c += poser([box((.0006 + .0004 * (i % 4 == 0), .0026 + .0012 * (i % 4 == 0), .0002), (0, .0168, 0), "noir", bev=0)], M=Tr(-.2555, face, z) @ AXE_Y @ Rz(a - PI / 2))
        t = dict(volume="الصوت", lumiere="الإضاءة").get(nom)
        if t:
            c += [lettrage(t, .0048, .00012, "noir", Tr(-.2255, face, z - .0125) @ AXE_Y, .66), lettrage(dict(volume="SON", lumiere="LUM")[nom], .0030, .00012, "noir", Tr(-.2830, face, z - .0125) @ AXE_Y, .17)]
        P.append(Piece("television_bouton_" + nom, poser(bouton_tv(r, h, cran), M=TV @ Tr(-.2555, face, z) @ AXE_Y), "ouvrant", tuple(TV @ Vector((-.2555, face, z))), (-1, 0, 0), 330 if nom == "canaux" else 270, masse=.02, son="plastique", note="se tourne ; 12 crans de 30 degres" if nom == "canaux" else "se tourne"))
    z = .802 - .545; c += poser([plaque([rrect(.030, .016, .003, 3), rrect(.0246, .0106, .0015, 3)], .0016, .0004, "plastique_noir")], M=Tr(-.2555, face - .0006, z) @ AXE_Y); c += [lettrage("تشغيل", .0050, .00012, "noir", Tr(-.2440, face, z + .0128) @ AXE_Y, .66), lettrage("MARCHE", .0030, .00012, "noir", Tr(-.2700, face, z + .0128) @ AXE_Y, .17)]
    P.append(Piece("television_marche", poser([box((.0240, .0100, .0100), (0, 0, .0020), "bakelite_rouge", bev=.0012, seg=3)], M=TV @ Tr(-.2555, face, z) @ AXE_Y), "ouvrant", tuple(TV @ Vector((-.2555, face, z))), (1, 0, 0), .004, False, .005, "plastique", "bouton marche-arret : s'enfonce de 4 mm", contact=("television",)))
    c += poser([plaque([rrect(.058, .0125, .002, 3)], .0014, .0004, "alu_brosse")], M=Tr(XE + .200, .0112, ZC - .2200) @ AXE_Y); c += [lettrage("تافات", .0068, .0003, "noir", Tr(XE + .2145, .0104, ZC - .2196) @ AXE_Y, .74), lettrage("TAFAT 56", .0050, .0003, "noir", Tr(XE + .1870, .0104, ZC - .2200) @ AXE_Y, .19, .026)]
    for x in (-.27, .27):
        for y in (.035, .215):
            c.append(tour(arrondi([(0, 0), (.013, 0), (.015, .0125), (0, .0125)], .002, 2), "caoutchouc", 20, (x, y, 0)))
    for x, zz in ((-.29, .10), (.29, .10), (-.29, .42), (.29, .42), (0, .455)):
        c += vis((x * .985, .2466, zz), (0, 1, 0), .0038, "fer_rouille")
    P.insert(0, Piece("television", poser(c, M=TV), masse=22, son="bois creux et verre", note="posee sur son meuble ; l'ecran garde la matiere `ecran`, UV de 0 a 1"))

    top = ZC + .242; e_ = .0014                                                # doily: flat on top, falling over the front edge
    def X(x, y, yc=.095, r=.012):
        d = -(y + yc) + .0; x = x * 1.02
        if d < -r:
            p = (x, -d, top + e_)
        elif d < r * .57:
            t = (d + r) / (r * 1.57) * PI / 2; p = (x, r - r * math.sin(t) - e_ * math.sin(t), top - r + r * math.cos(t) + e_ * math.cos(t))
        else:
            p = (x, -e_ - .0012 * (1 + math.sin(x * 60)) * min(1, (d - r * .57) * 60), top - r - (d - r * .57))
        return Vector((p[0] + .02, p[1], p[2]))
    P.append(Piece("television_napperon", poser(crochet(X, .14), M=TV), masse=.03, son="tissu", note="coton au crochet, pose sur la television"))

    a = [tour(arrondi([(0, 0), (.046, 0), (.048, .006), (.040, .018), (.022, .027), (.012, .030), (0, .030)], [0, .002, .003, .006, .006, .002, 0], 3), "plastique_noir", 48)]
    a += poser([plaque([rond(0, 0, .010, 20)], .001, .0003, "chrome")], (0, 0, .0302))
    bout = None
    for s, b, k in ((-1, (-.27, .035, .41), .10), (1, (.235, .02, .435), .03)):
        a.append(tour(arrondi([(0, -.0070), (.0070, 0), (0, .0070)], .0050, 5), "chrome", 18, (s * .011, 0, .0325))); t_, at = antenne_tige((s * .011, 0, .0325), b, 5, courbe=k); a += t_; bout = at if s < 0 else bout
    def papier(u, v):                                                          # kitchen foil crushed round one tip
        c = bout(.86 + .17 * v); t = (bout(1) - bout(.9)).normalized(); e1 = t.cross(Vector((0, 0, 1))).normalized(); e2 = t.cross(e1); g = u * 6.6; q = .0070 + .0060 * noise.noise(Vector((math.cos(g) * 1.6, math.sin(g) * 1.6, v * 5))) + .0045 * abs(2 * v - 1) ** 2 + .0022 * u + .0022 * noise.noise(Vector((math.cos(g) * 5, math.sin(g) * 5, v * 14)))
        return c + (e1 * math.cos(g) + e2 * math.sin(g)) * max(q, .0040)
    a.append(lisser(sheet(papier, 30, 14, "alu", "alu", .0004, uv=(.5, .6)), 18))
    fil = [(.030, .030, .008), (.05, .075, .004), (.035, .125, -.0005), (.01, .150, -.012), (.005, .158, -.05), (.004, .215, -.17)]; q = spline(fil, 8); a += [tube([p + Vector((s * .0032, 0, 0)) for p in q], .0011, "plastique_noir", 6) for s in (-1, 1)]; a.append(sheet(lambda u, v: q[int(round(v * (len(q) - 1)))] + Vector(((u - .5) * .0064, 0, 0)), 1, len(q) - 1, "plastique_noir", "ruban", .0006))
    P.append(Piece("television_antenne", poser(a, M=TV @ Tr(.030, .115, top + .0030)), "libre", tuple(TV @ Vector((.030, .115, top + .0030))), masse=.35, son="metal leger", note="antenne interieure, posee sur le napperon"))
    return P


@objet((-1.80, 6.02, .02), (-1.20, 7.08, .545), (-3.15, 5.72, 1.02), (-1.62, 6.53, .28), (-2.75, 7.35, 1.65))
def meuble_tele():
    """Low two-door cabinet; behind the doors, a shelf and room to hide something."""
    m, b, W, D, Z = "noyer_verni", "bois_blanc", 1.05, .53, .545; o = []; y0 = .0215; q = W / 2 - .012
    for s in (-1, 1):
        o.append(planche(.019, D - y0 - .012, Z - .022 - .052, (s * (q - .0095), (D + y0) / 2 - .003, .052 + (Z - .074) / 2), m)); o.append(planche(.0016, D - y0 - .030, Z - .100, (s * (q - .0200), (D + y0) / 2, .052 + (Z - .074) / 2), b, .0002, 0))
    t = arrondi([(.010, -.024), (.010, -.020), (.0035, -.0165), (.0060, -.0130), (.0005, -.0075), (.0012, -.0015), (.0065, 0)], [0, .0015, .0015, .0012, .003, .003, 0], 3); o.append(poser([moulure(W, D + .004, .004, t, m, n=3)], (0, D / 2, Z))[0])
    o.append(planche(W - .062, D - y0 - .016, .018, (0, (D + y0) / 2 - .001, .061), b)); o.append(planche(W - .064, D - .13, .015, (0, D / 2 + .046, .292), b, .0012)); o.append(planche(W - .062, .012, .040, (0, y0 + .008, Z - .044), m, .001))
    dos = planche(W - .058, .004, Z - .10, (0, D - .016, .052 + (Z - .074) / 2), b, .0006, 0); o.append(dos)
    o.append(poser([tour(arrondi([(.021, -.0004), (.021, .0010), (.0165, .0010), (.0165, -.0004)], .0003, 1), "caoutchouc", 28), tour([(.0166, .0006), (0, .0006)], "noir", 28)], M=Tr(.33, D - .018, .40) @ AXE_Y)[0])                      # hole for the wires
    for s in (-1, 1):
        for y, l in ((.125, .30), (D - .06, .05)):
            o.append(planche(.012, l, .014, (s * (q - .027), y + l / 2 - .02 if l > .1 else y, .277), b, .001, 0))           # cleats of the shelf
    g = arrondi([(-.001, 0), (.0070, 0), (.0070, .013), (.0035, .018), (.0050, .022), (0, .026), (-.012, .026)], [0, .001, .003, .001, .002, .002, 0], 3)
    socle = [box((W - .012, .020, .036), (0, y0 + .012, .046), m, bev=.003), box((.020, D - y0 - .02, .036), (-q + .010, (D + y0) / 2, .046), m, bev=.003), box((.020, D - y0 - .02, .036), (q - .010, (D + y0) / 2, .046), m, bev=.003)]; o += socle
    for x in (-1, 1):
        for y in (y0 + .034, D - .040):
            o += poser([tour(arrondi([(0, 0), (.0135, 0), (.0170, .004), (.0215, .016), (.0195, .024), (.0125, .029), (.0170, .034), (0, .034)], [0, .002, .004, .006, .004, .002, .001, 0], 3), m, 32)], (x * (q - .030), y, 0))
    P = [Piece("meuble_tele", poser(o, M=MEUBLE), masse=24, son="bois creux", note="interieur vide, une etagere : de quoi cacher un objet")]
    pw, ph = W / 2 - .0125, Z - .024 - .0695; zc = .0665 + ph / 2
    for s, n in ((-1, "g"), (1, "d")):
        d = poser(porte_meuble(pw - .001, ph, m), M=Tr(s * pw / 2, y0 - .0018, zc) @ AXE_Y); dos_ = planche(pw - .10, .0016, ph - .10, (s * pw / 2, y0 - .0006, zc), b, .0002, 0); hx = s * (pw + .0012); f = [dos_]
        for z in (zc - ph / 2 + .070, zc + ph / 2 - .070):
            fx, mo = charniere_fiche(.050, .0040); P[0].objs += poser(fx, M=MEUBLE @ Tr(hx + s * .0030, y0 - .0010, z)); f += poser(mo, (hx + s * .0030, y0 - .0010, z)); f.append(box((.0036, .0024, .015), (hx + s * .0000, y0 - .0030, z), "laiton", bev=.0004))
        kx = s * .026; f += poser(bouton(.0115, .025), M=Tr(kx, y0 - .0218, zc + .055) @ AXE_Y)
        if s > 0:
            f += poser([box((.012, .0060, ph - .004), (0, 0, 0), m, bev=.0022, seg=3)], (-.0010, y0 - .0254, zc)); f += poser(entree_cle(.036), M=Tr(kx, y0 - .0218, zc - .012) @ AXE_Y)      # cover strip, lock
        P.append(Piece("meuble_tele_porte_" + n, poser(d + f, M=MEUBLE), "ouvrant", tuple(MEUBLE @ Vector((hx + s * .0030, y0 - .0010, zc))), (0, 0, 1), -s * -105 if s < 0 else 105, masse=2.2, son="bois", note="porte a serrure, la derniere fermee" if s > 0 else "s'ouvre apres celle de droite", montre=.45 if s > 0 else .12, contact=() if s > 0 else ("meuble_tele_porte_d",)))
    for p in P:
        user(p.objs)
    return P


@objet((-1.80, 5.45, 0), (-1.15, 6.50, .75), (-2.35, 5.05, .62), (-1.42, 5.72, .10), (-2.45, 6.15, .95), angle=38, fond=("meuble_tele", "meuble_tele_porte_g", "meuble_tele_porte_d", "television"))
def television_fil():
    """The mains lead, the plug lying on the tiles, the dead socket it was pulled from."""
    r = .0033; a = [(-1.322, 6.34, .70), (-1.285, 6.31, .69), (-1.225, 6.27, .60), (-1.200, 6.24, .40), (-1.195, 6.20, .16), (-1.205, 6.14, .025), (-1.235, 6.02, .0036), (-1.300, 5.90, .0036), (-1.265, 5.74, .0036), (-1.180, 5.66, .0036), (-1.205, 5.56, .0036), (-1.330, 5.545, .0036), (-1.400, 5.64, .0036), (-1.370, 5.77, .0105), (-1.440, 5.83, .0036), (-1.530, 5.77, .0036), (-1.560, 5.70, .0080)]
    o = [tube([Vector((p.x, p.y, max(p.z, r + .0002))) for p in spline(a, 9)], r, "caoutchouc", 7)]
    corps = arrondi([(0, 0), (.0168, 0), (.0190, .0035), (.0190, .0110), (.0165, .0150), (.0150, .0270), (.0110, .0350), (.0062, .0385), (.0058, .0520), (.0036, .0525)], [0, .002, .002, .002, .003, .006, .004, .002, .001, 0], 3)      # face of the plug at z = 0, lead at the top
    f = [tour(corps, "email_jauni", 30)]
    for i in range(6):
        f.append(tour(arrondi([(.0056, .040 + i * .0020), (.0066, .0405 + i * .0020), (.0066, .0412 + i * .0020), (.0056, .0417 + i * .0020)], .0003, 1), "email_jauni", 12))
    for s in (-1, 1):
        f.append(tour(arrondi([(.0024, 0), (.0024, -.0165), (.0012, -.0190), (0, -.0190)], [0, .001, .0008, 0], 3), "laiton", 16, (s * .0095, 0, 0))); f.append(tour(arrondi([(.0040, .0002), (.0040, -.0006), (.0024, -.0006)], .0002, 1), "laiton", 16, (s * .0095, 0, 0)))
    f += vis((0, .0168, .0128), (0, .96, .28), .0030, "laiton"); d = Vector((-1.560, 5.70, .0080)) - Vector((-1.530, 5.77, .0036)); an = math.atan2(d.y, d.x)
    o += poser(f, M=Tr(-1.5785, 5.6545, .0191) @ Rz(an + .02) @ Ry(-PI / 2 - .235) @ Rz(.9))
    P = [Piece("television_fil", o, masse=.25, son="plastique", note="debranchee : la fiche est par terre, broches vers la porte")]
    M = mur(-1.1505, 5.80, .30, 1); s = [tour(arrondi([(.0365, 0), (.0375, .0040), (.0350, .0130), (.0290, .0170), (.0240, .0170), (.0215, .0150), (.0205, .0070), (0, .0070)], [0, .002, .004, .003, .001, .001, .001, 0], 3), "email_jauni", 40)]
    for k in (-1, 1):
        s.append(tour(arrondi([(.0046, .0070), (.0040, .0080), (.0029, .0080), (.0027, .0060)], .0004, 2), "email_jauni", 20, (k * .0095, 0, 0))); s.append(tour([(.0029, .0074), (0, .0074)], "noir", 16, (k * .0095, 0, 0)))
    s += vis((0, 0, .0070), (0, 0, 1), .0032, "laiton")
    s = poser(s, M=M @ Rz(.10)); s.append(box((.0075, .013, .245), (-1.1540, 5.802, .1420), "bois_verni", bev=.0018)); s.append(box((.0025, .0085, .245), (-1.1585, 5.802, .1420), "bois_verni", bev=.0010))
    for z in (.05, .22):
        s += vis((-1.1598, 5.802, z), (-1, 0, 0), .0016, "fer_rouille")[:1]
    P.append(Piece("prise_murale", s, son="plastique", note="prise vide, a 30 cm du sol"))
    return P


# ------------------------------------------------------------------ benches along two walls, loose cushions
def matelas(L, D, ep, assises, graine):
    """Long wool mattress in its velvet cover: pressed where people have always sat. Lies on z = 0, centred."""
    m = "velours_damas"; p = .027; nx, ny, nz = round(L / p), round(D / p), max(3, round(ep / p)); s = SIZE[m]; V, idx, F_, uv = [], {}, [], []
    def vid(i, j, k):
        if (i, j, k) not in idx:
            idx[i, j, k] = len(V); V.append(((i / nx - .5) * L, (j / ny - .5) * D, k / nz * ep))
        return idx[i, j, k]
    def face(q, c):
        F_.append([vid(*a) for a in q]); uv.append([(u / s, v / s) for u, v in c])
    X_, Y_, Z_ = lambda i: i / nx * L, lambda j: j / ny * D, lambda k: k / nz * ep
    for i in range(nx):
        for j in range(ny):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; face([(a, b, nz) for a, b in q], [(X_(a), Y_(b)) for a, b in q]); face([(a, b, 0) for a, b in q[::-1]], [(X_(a), Y_(b)) for a, b in q[::-1]])
        for k in range(nz):
            q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]; face([(a, 0, b) for a, b in q], [(X_(a), Z_(b) + .13) for a, b in q]); face([(a, ny, b) for a, b in q[::-1]], [(X_(a), Z_(b) + .3) for a, b in q[::-1]])
    for j in range(ny):
        for k in range(nz):
            q = [(j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1)]; face([(nx, a, b) for a, b in q], [(Y_(a), Z_(b) + .13) for a, b in q]); face([(0, a, b) for a, b in q[::-1]], [(Y_(a), Z_(b) + .3) for a, b in q[::-1]])
    b = [[(i, 0, k) for i in range(nx)] + [(nx, j, k) for j in range(ny)] + [(i, ny, k) for i in range(nx, 0, -1)] + [(0, j, k) for j in range(ny, 0, -1)] for k in (nz, 0)]; n = len(b[0])
    o, P = gonfler(V, F_, uv, m, ep + .034, images=40, pression=2.2, tris=0, bord=[idx[q] for q in b[0] + b[1]], raide=9, pli=.04); z0 = min(v.co.z for v in o.data.vertices); c = [passepoil(P[:n], .0048), passepoil(P[n:], .0048)]
    def f(p):
        x, y, z = p; z -= z0; d = 0; r_ = 0
        for i, (cx, cy, h) in enumerate(assises):                                                # hollows, with the cover puckered round them
            q = math.hypot((x - cx) / .25, (y - cy) / .22); g = math.exp(-q ** 2.6); an = math.atan2(y - cy, x - cx); d += h * g; r_ += .0060 * math.exp(-((q - 1.10) / .34) ** 2) * math.sin(an * 11 + 4 * noise.noise(Vector((an, i, graine)))) * h / .03
        t = min(1, max(0, z / (ep * .9))); lib = min(1, max(0, (z - .02) / .05)); z = z - (d - r_ - .006 * noise.noise(Vector((x * 2.2, y * 3, graine))) - .0022 * noise.noise(Vector((x * 9, y * 14, graine)))) * t * t * lib
        y = y - .006 * d / .03 * t * (1 if y > 0 else -1) * 0; return Vector((x, y, .004 * math.log1p(math.exp(min(60, (z - .012) / .004))) if z < .05 else z - .012))
    reposer([o] + c, f); return [alleger(o, 10500 if L > 3 else 8500)] + c


def losange(w, h, ep, mat):
    """Applied lozenge with a stepped edge and a pyramid in the middle, face +Z."""
    o = []
    for k, (a, z0, z1) in enumerate(((1, 0, ep * .45), (.80, ep * .45, ep * .45), (.72, ep * .45, ep))):
        if k == 1:
            continue
        R0 = [(w / 2 * a, 0), (0, h / 2 * a), (-w / 2 * a, 0), (0, -h / 2 * a)]; b = .92 if k == 0 else .0001; o.append(loft([[(x, y, z0) for x, y in R0], [(x * (1 if k == 0 else .98), y * (1 if k == 0 else .98), z0 + (z1 - z0) * (.6 if k == 0 else .12)) for x, y in R0], [(x * b, y * b, z1) for x, y in R0]], mat, (False, True), 10, name="losange"))
    return o


def banquette(nom, L, M, coussins, graine):
    D = .68; h = .185; m = "noyer_verni"; o = [box((L, .026, .040), (0, -D / 2 + .016, h - .020), m, bev=.004), box((L, .024, .032), (0, -D / 2 + .016, .046), m, bev=.003), planche(L - .02, D - .03, .014, (0, .012, h - .009), "bois_blanc", .001, 0), planche(L - .03, .018, h - .04, (0, D / 2 - .012, h / 2 + .015), "bois_blanc", .001, 0)]; n = round(L / .60)
    for s in (-1, 1):                                                          # ends: rails and a plain panel
        x = s * (L / 2 - .012); o += [box((.024, D - .03, .040), (x, 0, h - .020), m, bev=.004), box((.024, D - .03, .032), (x, 0, .046), m, bev=.003), box((.010, D - .06, .085), (x - s * .006, 0, .104), m, bev=.001), box((.024, .030, .086), (x, -D / 2 + .034, .104), m, bev=.002)]
    for i in range(n + 1):
        x = (i / n - .5) * (L - .044); o.append(box((.044, .030, .086), (x, -D / 2 + .016, .104), m, bev=.0025))
        for y in (-D / 2 + .045, D / 2 - .05):
            o += poser([tour(arrondi([(0, 0), (.0150, 0), (.0190, .005), (.0225, .016), (.0200, .024), (.0135, .028), (.0190, .034), (0, .034)], [0, .001, .005, .006, .004, .001, .001, 0], 1), m, 12)], (max(-L / 2 + .045, min(L / 2 - .045, x)), y, 0))
        if i < n:
            w = (L - .044) / n - .044; X = x + (L - .044) / n / 2; o += poser([panneau(w - .001, .0855, .012, m, .020)] + poser(losange(.105, .050, .010, m), (0, 0, .0100)) + [q for t in (-1, 1) for q in poser(losange(.050, .026, .006, m), (t * .115, 0, .0100))], M=Tr(X, -D / 2 + .014, .1045) @ AXE_Y)
    user(o); mt = poser(matelas(L - .01, .715, .165, [(x, -.09, .030 + .020 * ((i * 7 + graine) % 3) / 2) for i, (x, _, _, _) in enumerate(coussins)], graine), (0, .012, h + .0004)); P = [Piece(nom, poser(o, M=M), masse=round(14 * L), son="bois plein", note="bati de bois sous le matelas")]
    P.append(Piece(nom + "_matelas", mt, masse=round(6 * L), son="tissu", note="matelas de laine ; lourd, ne bouge pas"))
    for i, (x, tz, tx, ry) in enumerate(coussins):
        c, k = coussin(.565, .445, .150, "velours_damas", graine * 10 + i, 3400); q = [c, k]; g = graine * 3.1 + i; creux = Vector((.06 * math.sin(g * 2), .05, 0))
        def tasse(p, g=g, creux=creux):
            a, b = p.x / .28, p.y / .22; z = p.z * (1 + .16 * max(0, -b) - .10 * max(0, b)) ; f = math.exp(-((p.x - creux.x) ** 2 + (p.y - creux.y) ** 2) / .012); z -= (.020 * f) * (1 if z > 0 else 0); y = p.y - .012 * max(0, b) ** 2 * (1 - .8 * a * a) * (1.2 + math.sin(g))
            y = -.186 + .012 * math.log1p(math.exp(min(60, (y + .186) / .012))); return Vector((p.x * (1 + .02 * max(0, -b)), y, z + .012 * math.sin(a * 1.4 + g) * b))
        reposer(q, tasse); poser(q, M=Tr(x, .245, .62) @ Rz(tz) @ Rx(PI / 2 + tx) @ Rz(ry)); y1 = max(v.co.y for w in q for v in w.data.vertices); poser(q, (0, .372 - y1, 0)); deposer(q, mt[:1])
        P.append(Piece("%s_coussin_%d" % (nom, i + 1), poser(q, M=M), "libre", masse=1.6, son="tissu", note="coussin de laine"))
    for w in mt:
        w.data.transform(M)
    return P


@objet((-5.17, 6.82, 0), (-1.53, 7.60, .84), (-1.75, 4.35, 1.45), (-3.35, 7.2, .42), (-4.7, 4.9, 2.1), res=None)
def banquette_fond():
    return banquette("banquette_fond", 3.58, Tr(-3.35, Y1 - .40, 0), [(-1.42, .05, -.20, .04), (-.70, -.07, -.28, -.05), (.03, .03, -.16, .02), (.74, .10, -.30, .10), (1.44, -.04, -.22, -.03)], 1)


@objet((-5.35, 3.98, 0), (-4.57, 6.72, .84), (-2.70, 4.15, 1.35), (-4.95, 5.35, .40), (-3.2, 6.6, 2.1))
def banquette_fenetre():
    return banquette("banquette_fenetre", 2.68, Tr(X0 + .40, 5.35, 0) @ Rz(PI / 2), [(-.96, -.06, -.24, -.06), (.30, .05, -.18, .03), (.98, -.10, -.32, .12)], 2)


# ------------------------------------------------------------------ rug, tea table, tray, teapot, glasses
TX, TY, TZ = -3.4, 5.6, .315                                 # centre and height of the table


def tapis_z(x, y):
    """Height of the rug's underside: it has crept into ripples, one corner has curled."""
    u, v = (x + 4.35) / 1.9, (y - 4.55) / 2.05; pli = .0085 * math.exp(-((u - .80 - .16 * (v - .5) + .02 * math.sin(v * 9)) / .022) ** 2) * max(0, math.sin(min(1, max(0, (v - .05) / .62)) * PI)) + .0060 * math.exp(-((u - .88 - .10 * (v - .4)) / .018) ** 2) * max(0, math.sin(min(1, max(0, (v - .18) / .5)) * PI))
    return .0008 + pli + .0016 * max(0, noise.noise(Vector((u * 5, v * 6, 2))))


@objet((-4.35, 4.55, 0), (-2.45, 6.60, .08), (-1.55, 3.55, 1.75), (-3.40, 5.50, 0), (-4.6, 4.2, 1.9), angle=52)
def tapis():
    ep, nu, nv = .0065, 84, 90; coin, d0, r = Vector((-4.35, 6.60)), .150, .034; w = Vector((1, -1)).normalized()      # curled corner: rolled round an axis across the diagonal
    def f(x, y, h):
        z = tapis_z(x, y) + h; q = d0 - (Vector((x, y)) - coin).dot(w)
        if q <= 0:
            return Vector((x, y, z))
        t = min(q / r, 2.9); reste = max(0, q - 2.9 * r); X = Vector((x, y)) + w * q; k = -r * math.sin(t) - reste * math.cos(2.9); e = h * 1.0; return Vector((X.x + w.x * (k + e * math.sin(t)), X.y + w.y * (k + e * math.sin(t)), tapis_z(X.x, X.y) + r * (1 - math.cos(t)) + reste * math.sin(2.9) + e * math.cos(t)))
    def bord(a):                                                               # the edges are never quite straight
        return .006 * noise.noise(Vector((a * 3, 1.3, 0))) + .003 * noise.noise(Vector((a * 11, 4.1, 0)))
    V, U, F_ = [], [], []
    for c, h in ((0, ep), (1, 0)):
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v = i / nu, j / nv; x, y = -4.343 + 1.886 * u, 4.590 + 1.970 * v; x += bord(v * 2) * (2 * u - 1); y += bord(u * 2 + 5) * (2 * v - 1); b = (min(u, 1 - u) < 1e-6) or (min(v, 1 - v) < 1e-6); V.append(f(x, y, h * (.55 if b and h else 1) + (.0016 if b and not h else 0))); U.append((u, v))
    m = (nu + 1) * (nv + 1); at = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)); F_ += [q, tuple(a + m for a in q[::-1])]
    for i in range(nu):
        F_ += [(at(i + 1, 0), at(i, 0), at(i, 0) + m, at(i + 1, 0) + m), (at(i, nv), at(i + 1, nv), at(i + 1, nv) + m, at(i, nv) + m)]
    for j in range(nv):
        F_ += [(at(0, j), at(0, j + 1), at(0, j + 1) + m, at(0, j) + m), (at(nu, j + 1), at(nu, j), at(nu, j) + m, at(nu, j + 1) + m)]
    k = make("tapis", V, F_, "tapis_salon", True, U); o = [alleger(k, 9000)]; rnd = random.Random(12)
    for b in (0, 1):                                                           # knotted fringe
        for i in range(62):
            u = (i + .5 + rnd.uniform(-.15, .15)) / 62; x, y = -4.343 + 1.886 * u, 4.590 + 1.970 * b + bord(u * 2 + 5) * (2 * b - 1)
            if (b and u < .16) or rnd.random() < .05:
                if not b or rnd.random() < .5:
                    continue
            s = 1 if b else -1; dx, L = rnd.uniform(-.010, .010), rnd.uniform(.026, .046); p = lambda t, e=0, h=0: f(x + dx * t * t + e * t, y + s * L * t, .0030 * (1 - t) + .0012 + h)
            o.append(tube([p(-.05), p(.12), p(.22), p(.32)], [.0022, .0026, .0036, .0020], "coton", 4))
            for e in (-1, 1):
                o.append(tube([p(.28, e * .004), p(.65, e * .006 + rnd.uniform(-.003, .003)), p(1, e * .009 + rnd.uniform(-.005, .005))], [.0022, .0018, .0008], "coton", 3))
    return [Piece("tapis", o, masse=6, son="tissu", note="tapis de laine ; un coin s'est enroulé")]


def arche(w, h, n=26):
    """Panel outline with a horseshoe arch cut from the floor up."""
    a, zc, r = w * .27, h * .50, w * .315; t0 = math.acos(min(1, a / r)); P = [(-w / 2, 0), (-a, 0)] + [(-r * math.cos(t), zc + r * math.sin(t) * 1.12) for t in np.linspace(-t0, PI + t0, n)] + [(a, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]; return P


@objet((-3.82, 5.18, 0), (-2.98, 6.02, .315), (-2.45, 4.45, .95), None, (-3.9, 4.3, 1.5))
def table_basse():
    m = "noyer_verni"; o = [moulure(.84, .84, .42, [(d, z) for d, z in arrondi([(.030, .271), (.012, .271), (.004, .278), (.0085, .285), (.0005, .292), (.0005, .306), (.006, .315)], [0, .002, .003, .003, .004, .004, 0], 2)], m, n=18)]
    R0, h = .290, .2712; w = 2 * R0 * math.tan(PI / 8)
    for k in range(8):
        a = k * PI / 4 + .20; M = Rz(a) @ Tr(0, -R0, 0) @ Rx(PI / 2); o += poser([plaque([arche(w - .012, h - .0006)], .014, .0016, m)], M=M @ Tr(0, 0, 0)); g = [q for q in arche(w - .012, h) if q[1] > .02][0:26]
        o += poser([tube([(x * 1.10, .5 * h + (y - .5 * h) * 1.08, .0075) for x, y in g], .0028, m, 6)] + [q for t in (-1, 1) for q in poser(losange(.026, .026, .004, m), (t * .087, h - .030, .0066))] + poser(losange(.034, .020, .004, m), (0, h - .016, .0066)), M=M); o += poser([box((.022, .022, h - .001), (0, 0, h / 2), m, bev=.003)], M=Rz(a + PI / 8) @ Tr(0, -R0 / math.cos(PI / 8), 0))
    for r, e in ((.408, .0012), (.352, .0012)):                                # brass lines and bone lozenges let into the top
        o.append(tour([(r + e, .3149), (r + e, .3153), (r - e, .3153), (r - e, .3149)], "laiton", 72))
    V, F_ = [], []
    for i in range(48):
        a, d = i * PI / 24, PI / 24 * .43; q = [(.380 * math.cos(a - d), .380 * math.sin(a - d)), (.398 * math.cos(a), .398 * math.sin(a)), (.380 * math.cos(a + d), .380 * math.sin(a + d)), (.362 * math.cos(a), .362 * math.sin(a))][::-1]
        if i in (7, 8, 31):                                                    # lost pieces
            continue
        j = len(V); V += [(x, y, .3149) for x, y in q] + [(x * 1.0, y, .3154) for x, y in q]; F_ += [(j + 4, j + 5, j + 6, j + 7)[::-1] if False else (j + 7, j + 6, j + 5, j + 4)] + [(j + a_, j + (a_ + 1) % 4, j + 4 + (a_ + 1) % 4, j + 4 + a_)[::-1] for a_ in range(4)]
    inc = make("os", V, F_, "os_vieux"); bm = bmesh.new(); bm.from_mesh(inc.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(inc.data); bm.free(); o.append(inc); user(o)
    return [Piece("table_basse", poser(o, (TX, TY, .0075), .15), "libre", (TX, TY, .16), masse=11, son="bois plein", note="posée sur le tapis ; incrustations d'os")]


def disque_polaire(prof_, k, mat, seg=108, rmax=.300):
    """Turned plate whose texture is one k-th of a disc: U round, V from the centre."""
    V, U, F_ = [], [], []; m = len(prof_)
    for i in range(seg + 1):
        a = 2 * PI * i / seg; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof_]; U += [(k * i / seg, min(r / rmax, .999)) for r, z in prof_]
    for i in range(seg):
        F_ += [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for j in range(m - 1)]
    o = make("disque", V, F_, mat, True, U); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bm.to_mesh(o.data); bm.free(); return o


PLATEAU = TZ + .0078                                         # top of the table with the rug under it


@objet((-3.70, 5.30, .31), (-3.10, 5.90, .37), (-2.78, 5.00, .92), (-3.40, 5.60, .325), (-3.95, 6.35, 1.25), fond=("table_basse",))
def plateau():
    ss_ = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
    dessus = arrondi([(0, .0030)] + [(q, .0030) for q in (.003, .007, .012, .02, .032, .050, .072, .092, .115)] + [(.140, .0030), (.222, .0032), (.258, .0045), (.284, .0150), (.2925, .0235), (.2985, .0290)], [0] * 11 + [.02, .02, .02, .008, 0], 3); bord_ = [(.3000, .0302), (.2996, .0316), (.2975, .0316), (.2960, .0300)]
    a = disque_polaire(dessus, 6, "cuivre_grave", 120); d = arrondi([(0, .0004), (.02, .0004), (.1, .0004), (.222, .0004), (.260, .0022), (.2865, .0130), (.2950, .0215), (.3000, .0290), (.3000, .0302)], [0, 0, 0, .02, .02, .02, .008, .001, 0], 2); b = disque_polaire(d, 6, "cuivre_grave", 120)
    for q, s in ((a, 1), (b, -1)):
        if sum(p.normal.z * p.area for p in q.data.polygons) * s < 0:
            q.data.flip_normals()
    fest = lambda t: 1 - .0135 * (1 - abs(math.sin(t * 10)) ** .8)              # twenty festoons, hammered over a stake
    for q in (a, b):
        for v in q.data.vertices:
            r = math.hypot(v.co.x, v.co.y); k = ss_((r - .262) / .034)
            if k > 0:
                f = 1 + (fest(math.atan2(v.co.y, v.co.x)) - 1) * k; v.co.x, v.co.y, v.co.z = v.co.x * f, v.co.y * f, v.co.z - .0016 * k * (1 - f) / .0135
    ang = np.linspace(0, 2 * PI, 121); t = tube([(.2988 * fest(x) * math.cos(x), .2988 * fest(x) * math.sin(x), .0300 - .0016 * (1 - fest(x)) / .0135) for x in ang], .0021, "laiton", 5, cap=False)
    for q in (a, b):                                                           # beaten by hand: slightly out of true
        for v in q.data.vertices:
            v.co.z += .0006 * noise.noise(Vector((v.co.x * 22, v.co.y * 22, 5))) * min(1, math.hypot(v.co.x, v.co.y) / .03) * (math.hypot(v.co.x, v.co.y) < .28)
    return [Piece("plateau", poser([a, b, t], (TX, TY, PLATEAU), .6), "libre", masse=1.9, son="cuivre", note="plateau de cuivre gravé")]


TH = Tr(TX + .02, TY + .06, PLATEAU + .0036) @ Rz(-.55)
RT = arrondi([(0, .0), (.046, .0), (.050, .004), (.046, .009), (.036, .014), (.047, .024), (.066, .044), (.071, .066), (.064, .088), (.046, .108), (.0385, .117), (.0375, .124)], [0, .002, .003, .004, .006, .012, .02, .02, .02, .012, .006, 0], 5)


def corps_theiere(x, y, z):
    x, y, z = np.broadcast_arrays(x, y, z); R_, Z_ = np.array([p[0] for p in RT[1:]]), np.array([p[1] for p in RT[1:]]); o_ = np.argsort(Z_); r = np.sqrt(x * x + y * y); a = np.arctan2(y, x)
    ray = np.interp(z, Z_[o_], R_[o_]); g = step(z, .018, .034) * (1 - step(z, .060, .080)); ray = ray + g * (.0016 * np.abs(np.cos(a * 11)) - .0004)                                                      # gadroons on the belly
    d = np.maximum((r - ray) * .80, np.maximum(-z, z - .1235)); d = np.maximum(d, -np.maximum(np.maximum((r - ray + .0022) * .8, .0165 - z), z - .2) if True else d)
    bec = np.minimum(np.minimum(capsule(x, y, z, (.050, 0, .046), (.085, 0, .058), .0165, .0125), capsule(x, y, z, (.085, 0, .058), (.107, 0, .088), .0125, .0088)), np.minimum(capsule(x, y, z, (.107, 0, .088), (.121, 0, .121), .0088, .0066), capsule(x, y, z, (.121, 0, .121), (.140, 0, .134), .0066, .0050)))
    bec = sunion(bec, capsule(x, y, z, (.133, 0, .1300), (.144, 0, .1355), .0056, .0046), .004); bec = np.maximum(bec, -(np.sqrt((x - .1465) ** 2 + y * y + (z - .1370) ** 2) - .0048)); bec = np.maximum(bec, -(r - ray + .0015)); d = sunion(d, bec, .0075)
    att = np.minimum(capsule(x, y, z, (-.036, 0, .112), (-.052, 0, .117), .0062, .0052), capsule(x, y, z, (-.066, 0, .052), (-.080, 0, .050), .0066, .0050)); att = np.maximum(att, -(r - ray + .0015)); return sunion(d, att, .006)


@objet((-3.50, 5.55, .315), (-3.20, 5.80, .515), (-3.02, 5.18, .66), None, (-3.6, 5.05, .85), expo=1.0, fond=("plateau", "table_basse"))
def theiere():
    m = "argent_use"; o = [solide(corps_theiere, (-.084, -.074, 0), (.150, .074, .125), .00105, m, 9500, "corps")]
    o.append(tour(arrondi([(.0372, .1200), (.0402, .1212), (.0402, .1236), (.0385, .1246), (.0350, .1244), (.0344, .1215)], .0006, 2), m, 64))
    def bande(z0, z1, k, e=.0005):                                             # chased frieze round the shoulder
        n, q = 60, 6; Z_ = np.linspace(z0, z1, q); R_ = np.interp(Z_, *zip(*sorted((b, a) for a, b in RT[1:]))) + e; V, U = [], []
        for i in range(n + 1):
            a = 2 * PI * i / n; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in zip(R_, Z_)]; U += [(k * i / n, j / (q - 1)) for j in range(q)]
        b = make("frise", V, [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(n) for j in range(q - 1)], "argent_grave", True, U); return b
    o.append(bande(.0790, .1005, 9)); an = spline([(-.050, 0, .1165), (-.080, 0, .1230), (-.104, 0, .1120), (-.108, 0, .086), (-.100, 0, .064), (-.078, 0, .0505)], 7); k = len(an)
    o.append(tube(an, [.0046 + .0014 * math.sin(PI * i / (k - 1)) for i in range(k)], m, 12, flat=.8)); o += [tour(arrondi([(.0074, -.0035), (.0084, 0), (.0074, .0035)], .003, 4), "os_vieux", 20, (0, 0, 0)) for _ in ()]
    for i in (9, 24):                                                          # bone insulators on the handle
        q = (an[i + 1] - an[i - 1]).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(); o += poser([tour(arrondi([(0, -.0045), (.0074, -.0045), (.0086, 0), (.0074, .0045), (0, .0045)], [0, .0015, .004, .0015, 0], 3), "os_vieux", 24)], M=Tr(an[i]) @ q)
    o += poser([tour(arrondi([(0, -.0085), (.0026, -.0085), (.0026, .0085), (0, .0085)], .0006, 2), m, 14)], M=Tr(-.0415, 0, .1262) @ Rx(PI / 2)); P = [Piece("theiere", poser(o, M=TH), "libre", masse=.75, son="metal creux", note="vide ; le couvercle s'ouvre")]
    c = [tour(arrondi([(.0338, .1205), (.0338, .1252), (.0400, .1254), (.0408, .1268), (.0380, .1290), (.0300, .1400), (.0180, .1500), (.0090, .1545), (.0055, .1575), (.0050, .1605), (.0085, .1640), (.0095, .1690), (.0060, .1750), (.0025, .1785), (.0032, .1815), (0, .1840)], [0, .0005, .0008, .0006, .002, .006, .005, .003, .002, .002, .003, .003, .003, .001, .001, 0], 2), m, 44), tour([(.0325, .1210), (.0325, .1262), (.0260, .1385), (0, .1500)], m, 24)]
    for v in c[0].data.vertices:                                               # melon ribs on the lid
        r, a = math.hypot(v.co.x, v.co.y), math.atan2(v.co.y, v.co.x)
        if .010 < r < .0385 and v.co.z > .129:
            q = 1 + .022 * (abs(math.cos(a * 11)) - .4) * min(1, (.0385 - r) / .004); v.co.x *= q; v.co.y *= q
    c[0].data.update(); lisser(c[0], 50); c.append(box((.010, .0085, .0018), (-.0385, 0, .1276), m, bev=.0005))
    P.append(Piece("theiere_couvercle", poser(c, M=TH), "ouvrant", tuple(TH @ Vector((-.0415, 0, .1262))), tuple(TH.to_3x3() @ Vector((0, -1, 0))), 95, masse=.12, son="metal leger", note="charnière côté anse", montre=0, contact=("theiere",)))
    return P


def verre_the(teinte, etat, graine):
    """Waisted tea glass, 78 mm, gilt frieze half worn away. Origin under its centre."""
    h = .0780; ext = arrondi([(0, .0012), (.0150, .0012), (.0170, 0), (.0195, .0008), (.0205, .0060), (.0196, .0200), (.0186, .0340), (.0215, .0540), (.0262, .0772), (.0258, h)], [0, .001, .001, .002, .004, .01, .02, .02, .0006, 0], 3)
    inte = arrondi([(.0252, h), (.0248, .0770), (.0202, .0540), (.0172, .0340), (.0178, .0200), (.0172, .0110), (.0110, .0090), (0, .0085)], [0, .0004, .02, .02, .01, .004, .003, 0], 2); P = ext + inte; o = [tour(P, "verre_the", 30)]
    R_ = lambda z: float(np.interp(z, *zip(*sorted((b, a) for a, b in ext[7:]))))
    def trait(pts, w):
        V, F_ = [], []; q = [Vector(p) for p in pts]
        for i, p in enumerate(q):
            d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x)) * w / 2
            for s in (1, -1):
                a, z = p.x + n.x * s, p.y + n.y * s; r = R_(z) + .00010; V.append((r * math.cos(a / .024), r * math.sin(a / .024), z))
        for i in range(len(q) - 1):
            F_.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        t = make("dorure", V, F_, "dorure", True); return t
    dor = []; rnd = random.Random(graine); per = 2 * PI * .024
    for z, w in ((.0738, .0011), (.0600, .0006), (.0470, .0006)):
        for k in range(10):
            if rnd.random() > .16:
                dor.append(trait([(per * (k + i / 3) / 10, z) for i in range(4)], w))
    for k in range(10):
        c = per * (k + .5) / 10
        if rnd.random() < .85:
            dor.append(trait([(c + s, .0600 - .0100 * (1 - abs(s) / .0070) ** .6) for s in np.linspace(-.0070, .0070, 7)], .0007))
        if rnd.random() < .8:
            dor += [trait([(c + .0016 * math.cos(t), .0665 + .0022 * math.sin(t)) for t in np.linspace(0, 2 * PI, 12)], .0008), trait([(c, .0600), (c, .0645)], .0006)]
        for s in (-1, 1):
            if rnd.random() < .75:
                dor.append(trait([(c + s * .0010, .0625), (c + s * .0032, .0650), (c + s * .0038, .0685)], .0009))
    for d in dor:
        if sum((p.center.x * p.normal.x + p.center.y * p.normal.y) for p in d.data.polygons) < 0:
            d.data.flip_normals()
    o += dor
    if etat:                                                                   # what was left in it
        ri = float(np.interp(etat, *zip(*sorted((b, a) for a, b in inte)))) - .0002; ri0 = lambda z: float(np.interp(z, *zip(*sorted((b, a) for a, b in inte)))) - .0002
        o.append(tour([(0, .0088), (.0108, .0093), (ri0(.0125), .0125), (ri, etat - .0004), (ri - .0010, etat - .0012), (0, etat - .0014)], "the", 28))
        for i in range(5):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(.002, ri * .75); o.append(sheet(lambda u, v, a=a, r=r: (r * math.cos(a) + (u - .5) * .007 * math.cos(a * 3) - (v - .5) * .003 * math.sin(u * PI) * math.sin(a * 3), r * math.sin(a) + (u - .5) * .007 * math.sin(a * 3) + (v - .5) * .003 * math.sin(u * PI) * math.cos(a * 3), etat - .0008 + .0008 * math.sin(u * PI)), 6, 2, "feuille_the", "feuille", .0001, uv=(.14, .06)))
    return o


VERRES = ((.40, None, 0), (1.70, .030, 0), (3.00, .0135, 0), (4.10, None, 1), (5.20, .022, 0))


@objet((-3.62, 5.38, .315), (-3.18, 5.82, .42), (-3.14, 5.16, .56), (-3.40, 5.55, .345), (-3.75, 5.10, .72), expo=1.1, fond=("plateau", "table_basse", "theiere", "theiere_couvercle"))
def verres():
    P = []
    for i, (a, the, couche) in enumerate(VERRES):
        g = verre_the(None, the, i + 3); x, y = TX + math.cos(a) * .185, TY + math.sin(a) * .185
        M = Tr(x, y, PLATEAU + .0040) @ Rz(a * 2.3) if not couche else Tr(x, y, PLATEAU + .0040 + .0262) @ Rz(a + .4) @ Ry(PI / 2 - .073) @ Tr(0, 0, -.045)
        poser(g, M=M); z = min(v.co.z for q in g for v in q.data.vertices); poser(g, (0, 0, PLATEAU + .0040 - z)) if couche else None
        P.append(Piece("verre_%d" % (i + 1), g, "libre", masse=.09, son="verre", note="renversé" if couche else ("reste de thé séché" if the else "vide")))
    return P


# ------------------------------------------------------------------ sideboard and what stands on it
BUF = Tr(-3.2, 3.475, 0) @ Rz(PI)                            # viewer's right -> -X, depth -> -Y
BH = .9325


def soleil(r, ep, mat, n=16):
    """Carved sunburst: long pyramids round a turned boss, in a ring. Face +Z."""
    o = [tour(arrondi([(r * .24, 0), (r * .24, ep * .5), (r * .15, ep), (r * .10, ep * .8), (0, ep * 1.3)], ep * .3, 2), mat, 20), tour(arrondi([(r * 1.06, 0), (r * 1.05, ep * .6), (r * .99, ep * .7), (r * .96, 0)], ep * .2, 2), mat, 44)]
    V, F_ = [], []
    for i in range(n):
        a = 2 * PI * i / n; w = PI / n * .82; k = len(V); c, s_ = math.cos, math.sin; V += [(r * .27 * c(a), r * .27 * s_(a), 0), (r * .66 * c(a - w), r * .66 * s_(a - w), 0), (r * .93 * c(a), r * .93 * s_(a), 0), (r * .66 * c(a + w), r * .66 * s_(a + w), 0), (r * .63 * c(a), r * .63 * s_(a), ep)]
        F_ += [(k + j, k + (j + 1) % 4, k + 4) for j in range(4)]
    q = make("rayons", V, F_, mat); boxuv(q); return o + [q]


def tiroir(w, h, d, mat="noyer_verni", dedans="bois_blanc"):
    """Drawer: moulded front, dovetailed sides, thin bottom, brass knob. Front face at y = 0, body behind it, bottom at z = 0."""
    ep = .018; o = [moulure(w, h, .0015, [(d_, z) for d_, z in arrondi([(.0010, 0), (0, .002), (0, ep - .006), (.0055, ep), (.012, ep)], [0, .001, .002, .001, 0], 2)], mat, n=1)]; poser(o, M=Tr(0, ep, h / 2) @ AXE_Y)
    bw, bh, z0 = w - .016, h - .030, .008
    for s in (-1, 1):
        o.append(planche(.009, d - ep, bh, (s * (bw / 2 - .0045), ep + (d - ep) / 2, z0 + bh / 2), dedans, .0010, .0002))
        for k in range(4):                                                     # dovetails showing on the sides
            z = z0 + bh * (k + .5) / 4; q = make("queue", [(s * (bw / 2 + .0001), ep + .0002, z - .0055), (s * (bw / 2 + .0001), ep + .0085, z - .0085), (s * (bw / 2 + .0001), ep + .0085, z + .0085), (s * (bw / 2 + .0001), ep + .0002, z + .0055)], [(0, 1, 2, 3)[::s]], mat); boxuv(q); o.append(q)
    o += [planche(bw - .0184, .009, bh - .012, (0, d - .0050, z0 + (bh - .012) / 2 + .008), dedans, .0010, .0002), planche(bw - .0184, d - ep - .010, .005, (0, ep + (d - ep) / 2 - .005, z0 + .0070), dedans, .0004, 0)]
    return o + poser(bouton(.0125, .026), M=Tr(0, .0008, h / 2) @ AXE_Y)


@objet((-3.98, 3.01, .02), (-2.42, 3.50, .94), (-1.95, 5.25, 1.30), (-3.2, 3.30, .50), (-3.9, 5.4, 1.9))
def buffet():
    """Three doors, three drawers, all of them real."""
    m, b, W, D = "noyer_verni", "bois_blanc", 1.50, .435; y0 = .021; o = []; zt, zb = BH - .034, .092; xs = [-W / 2 + .0225, -W / 6 - .000, W / 6 + .000, W / 2 - .0225]
    t = arrondi([(.022, -.034), (.022, -.030), (.010, -.024), (.012, -.0195), (.0015, -.012), (.0010, -.0040), (.0070, 0)], [0, .002, .003, .0015, .004, .003, 0], 3); o += poser([moulure(1.56, .468, .005, t, m, n=3)], (0, D / 2 + .006, BH))
    for s in (-1, 1):                                                          # posts, panelled ends
        x = s * (W / 2 - .0225); o.append(box((.045, .045, zt - .045), (x, y0 + .0225, .045 + (zt - .045) / 2), m, bev=.003)); o.append(box((.045, .040, zt - .045), (x, D - .022, .045 + (zt - .045) / 2), m, bev=.003))
        for z, h in ((zb - .004, .055), (zt - .030, .060)):
            o.append(planche(.020, D - .10, h, (s * (W / 2 - .012), (D + y0) / 2, z), m))
        o += poser([panneau(D - .118, zt - zb - .078, .010, m, .024)], M=Tr(s * (W / 2 - .013), (D + y0) / 2 + .001, (zt + zb) / 2 - .003) @ Rz(s * PI / 2) @ AXE_Y); o.append(planche(.0030, D - .10, zt - zb - .05, (s * (W / 2 - .0265), (D + y0) / 2, (zt + zb) / 2), b, .0002, 0))
        for k in (-1, 0, 1):                                                   # flutes of the posts
            o.append(box((.0040, .0022, .46), (x + k * .011, y0 + .0004, .40), "noyer_use" if k == 0 else m, bev=.0010))
        o += poser(losange(.034, .060, .006, m), M=Tr(x, y0, .775) @ AXE_Y)
        for y in (y0 + .0225, D - .024):
            o += poser([tour(arrondi([(0, 0), (.0140, 0), (.0180, .006), (.0235, .020), (.0205, .033), (.0135, .038), (.0200, .044), (0, .046)], [0, .002, .005, .007, .005, .002, .001, 0], 2), m, 18)], (x, y, 0))
    o.append(planche(W - .05, D - y0 - .02, .016, (0, (D + y0) / 2, zb - .008), b)); o.append(box((W - .088, .020, .034), (0, y0 + .011, zb - .017), m, bev=.0025)); o.append(box((W - .088, .020, .022), (0, y0 + .011, .7040), m, bev=.0020)); o.append(box((W - .088, .020, .018), (0, y0 + .011, zt - .009), m, bev=.0015)); o.append(planche(W - .05, D - y0 - .05, .009, (0, (D + y0) / 2 + .010, .7010), b, .0008, .0002))
    for x in xs[1:3]:
        o.append(box((.030, .020, zt - zb), (x, y0 + .011, (zt + zb) / 2), m, bev=.0020)); o.append(planche(.014, D - y0 - .05, zt - zb, (x, (D + y0) / 2 + .010, (zt + zb) / 2), b, .0008, .0003))
    for i in range(3):
        a, c = xs[i] + (.0225 if i == 0 else .015), xs[i + 1] - (.0225 if i == 2 else .015); o.append(planche(c - a + (.010), D - .15, .012, ((a + c) / 2, D / 2 + .050, .385), b, .0008, .0003))
    for i in range(6):
        o.append(planche(W / 6 - .012, .0055, zt - zb + .02, ((i - 2.5) * (W - .07) / 6, D - .0060, (zt + zb) / 2), b, .0006, .0004))
    P = [Piece("buffet", poser(user_(o), M=BUF), masse=48, son="bois creux", note="trois placards avec étagère, trois tiroirs : tout est vide, de quoi cacher des objets")]
    for i, n in enumerate(("g", "c", "d")):
        a, c = xs[i] + (.0225 if i == 0 else .015) + .0020, xs[i + 1] - (.0225 if i == 2 else .015) - .0020; w, x = c - a, (a + c) / 2; z0, z1 = zb + .0020, .6910; h, zc = z1 - z0, (z0 + z1) / 2; g = -1 if i < 2 else 1       # hinge side
        d = poser(porte_meuble(w, h, m, .050, .018), M=Tr(x, y0 + .0195, zc) @ AXE_Y); f = poser(soleil(.072, .0075, m), M=Tr(x, y0 + .0050, zc) @ AXE_Y); hx = x + g * (w / 2 + .0010); hy = y0 - .0030
        f.append(planche(w - .09, .0016, h - .09, (x, y0 + .0200, zc), b, .0002, 0))
        for z in (zc - h / 2 + .085, zc + h / 2 - .085):
            fx, mo = charniere_fiche(.050, .0040); P[0].objs += poser(fx, M=BUF @ Tr(hx, hy, z)); f += poser(mo, (hx, hy, z)); f.append(box((.0070, .0022, .015), (hx - g * .0040, y0 + .0004, z), "laiton", bev=.0004)); P[0].objs += poser([box((.0050, .0026, .013), (hx + g * .0022, y0 - .0006, z + k * .0165), "laiton", bev=.0004) for k in (-1, 1)], M=BUF)
        kx = x - g * (w / 2 - .025); f += poser(bouton(.0115, .024), M=Tr(kx, y0 + .0015, zc + .050) @ AXE_Y) + poser(entree_cle(.036), M=Tr(kx, y0 + .0015, zc - .020) @ AXE_Y)
        P.append(Piece("buffet_porte_" + n, poser(user_(d + f), M=BUF), "ouvrant", tuple(BUF @ Vector((hx, hy, zc))), (0, 0, 1), -100 if g < 0 else 100, masse=2.6, son="bois", note="porte à serrure", montre=(0, 0, .55)[i]))
        z0, h = .7170, zt - .0200 - .7170; P.append(Piece("buffet_tiroir_" + n, poser(user_(poser(tiroir(w, h, D - .055, m), (x, y0 - .0140, z0))), M=BUF), "ouvrant", tuple(BUF @ Vector((x, y0 - .0140, z0 + h / 2))), (0, 1, 0), .30, False, 1.8, "bois", "tiroir", montre=(0, .45, 0)[i]))
    return P


def user_(o):
    user(o); return o


def sur_mur_entree(x, z, y=Y0):
    """Frame of something hung on the wall of the entrance side: X to the viewer's right, Y up, Z into the room."""
    return Matrix(((-1, 0, 0, x), (0, 0, 1, y), (0, 1, 0, z), (0, 0, 0, 1)))


def portrait(w, h, photo, k=1.0, or_=True):
    """Moulded frame, gilt slip, picture, backing board. Lies in XY, face +Z, back at z = 0."""
    p = arrondi([(-.004, .0075), (-.003, .0105), (.004 * k, .0125), (.007 * k, .0180 * k), (.0175 * k, .0220 * k), (.0250 * k, .0190 * k), (.0265 * k, .0130), (.0280 * k, .0110), (.0280 * k, .0004)], .0022, 2); o = cadre(w, h, p, "noyer_verni") + [box((w + .050 * k, h + .050 * k, .003), (0, 0, .0016), "bois_blanc", bev=.0005)]
    if or_:
        o += cadre(w - .0075, h - .0075, arrondi([(-.0045, .0072), (-.0030, .0092), (.0010, .0096), (.0030, .0080)], .0010, 2), "laiton")
    o.append(sheet(lambda u, v: ((u - .5) * w, (v - .5) * h, .0070), 1, 1, photo, "photo")); return o


def chevalet(h, k):
    """Folding strut behind a standing frame."""
    return [planche(.045, .0030, h * .72, (0, .0, h * .36), "bois_blanc", .0006, 0)] + poser([cyl_(.0022, .048, (-.024, 0, h * .72), "laiton", (1, 0, 0), 10)])


def cadre_pose(nom, w, h, photo, x, y, rz, penche=.16):
    """Portrait standing on the sideboard, leaning on its strut."""
    H_ = h / 2 + .028; o = poser(portrait(w, h, photo), M=Rx(-penche) @ Tr(0, 0, H_) @ AXE_Y); st = chevalet(h, 1); L = h * .72; zt = (h * .80) * math.cos(penche); yt = (h * .80) * math.sin(penche) + .003; a = math.acos(min(1, zt / L)) if L > zt else .32
    poser(st, M=Tr(0, yt + L * math.sin(a), 0) @ Rx(a)); d = min(v.co.z for q in o + st for v in q.data.vertices); poser(o + st, (0, 0, -d)); return Piece(nom, poser(o + st, M=Tr(x, y, BH + .0006) @ Rz(rz)), "libre", masse=.6, son="bois", note="portrait posé, avec son pied")


@objet((-3.80, 3.02, .93), (-2.98, 3.50, 1.36), (-3.02, 4.35, 1.34), (-3.40, 3.27, 1.10), (-3.9, 4.3, 1.65), fond=("buffet", "buffet_tiroir_g", "buffet_tiroir_c", "buffet_tiroir_d", "buffet_porte_g", "buffet_porte_c", "buffet_porte_d"))
def cadres_buffet():
    return [cadre_pose("cadre_buffet_1", .20, .27, "portrait_soeurs_salon", -3.65, 3.33, math.radians(168)), cadre_pose("cadre_buffet_2", .26, .34, "portrait_femme_salon", -3.15, 3.27, math.radians(183))]


@objet((-3.54, 3.00, 1.46), (-2.86, 3.06, 2.33), (-2.55, 4.55, 1.72), None, (-3.9, 4.6, 2.3), haut=True)
def cadre_mur():
    """The big portrait over the sideboard, a little crooked."""
    w, h, tilt = .55, .72, .03; o = portrait(w, h, "portrait_famille_salon", 1.55); top = h / 2 + .043; T = Rz(tilt) @ Tr(0, 0, .010) @ Rx(.022); poser(o, M=T); n = Vector((-math.sin(tilt) * (top + .03), top + .034, .006))
    for s in (-1, 1):
        o.append(tube([T @ Vector((s * w * .30, top - .050, .0)), T @ Vector((s * w * .10, top - .006, -.0005)), n + Vector((s * .002, .001, 0))], .0009, "fer_rouille", 5))
    o += poser([cyl_(.0050, .0018, (0, 0, .012), "fer_rouille", (0, 0, 1), 12), cyl_(.0017, .018, (0, 0, -.004), "fer_rouille", (0, 0, 1), 8)], tuple(n - Vector((0, 0, .004)))); z = min(v.co.z for q in o for v in q.data.vertices); poser(o, (0, 0, .0012 - z)) if z < 0 else None
    return [Piece("cadre_mur", poser(o, M=sur_mur_entree(-3.2, 1.88)), "libre", masse=3.2, son="bois et verre", note="accroché à un clou ; peut tomber")]


@objet((-2.84, 3.17, .93), (-2.62, 3.32, 1.05), (-2.44, 3.78, 1.13), (-2.735, 3.235, .975), (-2.95, 3.75, 1.35), angle=24, fond=("buffet", "buffet_tiroir_g", "buffet_tiroir_c", "buffet_tiroir_d", "buffet_porte_g", "buffet_porte_c", "buffet_porte_d"))
def bougies():
    """One stuck in its wax on the sideboard, one in a brass chamberstick."""
    a = poser(bougie(.090, .0125, 5), (-2.78, 3.27, BH)); c = [tour(arrondi([(0, 0), (.034, 0), (.0365, .0015), (.0420, .0075), (.0435, .0082), (.0428, .0094), (.0405, .0086), (.0350, .0030), (.0100, .0026), (.0085, .0060), (.0100, .0085), (.0160, .0100), (.0165, .0230), (.0180, .0245), (.0170, .0252), (.0150, .0245), (.0148, .0120), (0, .0115)], [0, .001, .003, .001, .0006, .001, .002, .002, .002, .002, .001, .001, .001, .0006, .0004, .001, .001, 0], 2), "laiton", 40)]
    an = [(.040, 0, .0080), (.052, 0, .0125), (.062, 0, .0190), (.0605, 0, .0275), (.0510, 0, .0290), (.0445, 0, .0215), (.0420, 0, .0110)]; c.append(tube(spline(an, 5), .0019, "laiton", 7, flat=.6)); c += poser(bougie(.040, .0122, 8, 5, .05), (0, 0, .0118))
    return [Piece("bougie_1", a, "libre", masse=.05, son="mou", note="collée dans sa cire ; flamme en (-2.775, 3.268, 1.035)"), Piece("bougie_2", poser(c, (-2.70, 3.21, BH + .0004), .8), "libre", masse=.18, son="métal léger", note="bougeoir de laiton ; flamme au bout de la mèche")]


@objet((-3.44, 3.20, .93), (-3.26, 3.38, 1.17), (-3.00, 3.95, 1.22), None, (-3.7, 3.95, 1.45), fond=("buffet", "buffet_tiroir_g", "buffet_tiroir_c", "buffet_tiroir_d", "buffet_porte_g", "buffet_porte_c", "buffet_porte_d"))
def vase():
    """Hand-built water pot with two ears; a chip out of the lip."""
    pr = arrondi([(0, .0030), (.0420, .0030), (.0460, 0), (.0520, .0030), (.0640, .025), (.0820, .070), (.0830, .100), (.0720, .145), (.0480, .180), (.0370, .198), (.0370, .210), (.0480, .2340), (.0465, .2360), (.0435, .2340), (.0320, .211), (.0315, .198), (.0420, .180), (.0660, .145), (.0760, .100), (.0560, .025), (0, .012)], [0, .001, .002, .003, .02, .02, .02, .02, .01, .004, .006, .001, .001, .003, .005, .006, .01, .02, .03, .02, 0], 3)
    c = lathe(pr, "poterie_kabyle", 48, name="vase", wob=.0022, seed=3)
    for v in c.data.vertices:                                                  # the chip
        d = math.hypot(v.co.x - .034, v.co.y - .034); v.co.z -= .009 * math.exp(-(d / .008) ** 2) * (v.co.z > .222)
    enrouler(c, -.075, .252); o = [c]
    for s in (-1, 1):
        a = tube(spline([(s * .0370, 0, .200), (s * .0560, 0, .206), (s * .0740, 0, .188), (s * .0760, 0, .164), (s * .0640, 0, .150)], 6), [.0074] * 6 + [.0062] * 13 + [.0074] * 6, "poterie_kabyle", 10, flat=1.35); o.append(enrouler(a, -.075, .252))
    return [Piece("vase", poser(o, (-3.35, 3.29, BH + .0004), .4), "libre", masse=1.1, son="terre cuite", note="creux ; peut se briser")]


@objet((-4.76, 3.00, 1.79), (-4.44, 3.07, 2.11), (-4.15, 3.95, 1.98), None, (-5.0, 4.0, 2.35))
def horloge():
    """Round wall clock, stopped at six minutes past eleven. The glass opens and the hands turn."""
    M = sur_mur_entree(-4.6, 1.95); f = .0265; o = [tour(arrondi([(.150, 0), (.1590, .003), (.1600, .012), (.1540, .020), (.1555, .026), (.1460, .034), (.1400, .034), (.1385, f)], [0, .003, .005, .003, .003, .004, .002, 0], 3), "noyer_verni", 52), tour([(.1385, f), (0, f)], "email_jauni", 52)]
    for r, e in ((.1325, .0005), (.1240, .0005)):
        o.append(tour([(r + e, f), (r + e, f + .0002), (r - e, f + .0002), (r - e, f)], "noir", 52))
    rom = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for i, t in enumerate(rom):
        a = -i * PI / 6; o.append(texte(t, .0250, .0001, "noir", Rz(a) @ Tr(0, .1075, f + .0001)))
    o += [w for i in range(60) for w in poser([box((.0026 if i % 5 == 0 else .0009, .0080, .0002), (0, .1283, f + .0001), "noir", bev=0)], M=Rz(-i * PI / 30))]
    o += [lettrage("الجزائر", .0130, .0001, "noir", Tr(0, .0560, f + .0001), .72, plume=50), lettrage("ALGER", .0046, .0001, "noir", Tr(0, .0390, f + .0001), .17)]
    for s in (-1, 1):
        o += poser([tour(arrondi([(.0062, 0), (.0062, .0010), (.0040, .0014), (.0034, 0)], .0004, 1), "laiton", 20), box((.0036, .0036, .0004), (0, 0, .0002), "noir", bev=0)], (s * .045, -.040, f))
    o.append(tour([(.0026, f - .001), (.0026, f + .0115), (.0014, f + .0125), (0, f + .0125)], "laiton", 14)); P = [Piece("horloge", poser(o, M=M), masse=2.8, son="bois creux", note="arrêtée à 11 h 06")]
    def aig(L, w, z, trou):                                                    # pear hands of blued steel
        q = [(-w * .32, -.022), (-w * .5, -.010), (-w * .9, 0), (-w * .30, w * 1.2), (-w * .22, L * .55), (-w * 1.05, L * .72), (-w * .12, L * .90), (0, L)]; q += [(-x, y) for x, y in q[-2::-1]]; return poser([plaque([q, rond(0, 0, trou, 14)], .0008, .0002, "acier_bleui"), tour(arrondi([(.0052, 0), (.0052, .0008), (.0030, .0012), (.0029, 0)], .0003, 1), "acier_bleui", 16)], (0, 0, z))
    h_, mn = 11 + 6 / 60, 6; ax = tuple(M @ Vector((0, 0, f + .005))); v = (0, -1, 0)      # clockwise for the player
    P.append(Piece("horloge_aiguille_heures", poser(aig(.078, .0095, f + .0035, .0030), M=M @ Rz(-h_ * PI / 6)), "ouvrant", ax, v, 360, masse=.01, son="métal léger", note="tourne dans le sens des aiguilles autour de l'axe", contact=("horloge",)))
    P.append(Piece("horloge_aiguille_minutes", poser(aig(.112, .0075, f + .0068, .0030), M=M @ Rz(-mn * PI / 30)), "ouvrant", ax, v, 360, masse=.01, son="métal léger", note="un tour par heure", contact=("horloge",)))
    g = [tour(arrondi([(.1375, .0346), (.1455, .0346), (.1470, .0375), (.1440, .0425), (.1370, .0440), (.1340, .0410), (.1340, .0370), (.1375, .0346)], .0014, 2), "laiton", 64)]; R = .1350; bombe = lambda q, z: (q, z + .0100 * (1 - (q / R) ** 2))
    g.append(tour([bombe(q, .0400) for q in np.linspace(R, 0, 8)] + [bombe(q, .0384) for q in np.linspace(0, R, 8)], "verre_vitre", 40)); hx = -.1490
    g += poser(vis((0, 0, 0), (0, 0, 1), .003, "laiton")[:1], (.1440, 0, .0425)); fx, mo = charniere_fiche(.030, .0030); g += poser(mo, M=Tr(hx, 0, .0390) @ Rx(-PI / 2)); P[0].objs += poser(fx, M=M @ Tr(hx, 0, .0390) @ Rx(-PI / 2)); P[0].objs += poser([box((.010, .030, .0050), (hx - .001, 0, .0335), "laiton", bev=.0008)], M=M)
    P.append(Piece("horloge_verre", poser(g[:1] + g[1:], M=M), "ouvrant", tuple(M @ Vector((hx, 0, .0390))), (0, 0, 1), -110, masse=.4, son="verre", note="lunette de laiton vitrée, charnière à gauche", contact=("horloge",)))
    return P


@objet((-2.24, 3.42, 0), (-1.56, 4.09, .94), (-3.35, 4.65, 1.25), (-1.9, 3.75, .45), (-3.0, 3.5, 1.9), haut=True)
def chaise_salon():
    """The same village chair as in the corridor, still standing."""
    o = poser(chaise_droite(), (-1.9, 3.75, 0), .7); z = min(v.co.z for q in o for v in q.data.vertices); return [Piece("chaise_salon", poser(o, (0, 0, .0004 - z)), "libre", masse=3.4, son="bois", note="chaise de paille")]


# ------------------------------------------------------------------ the room itself: one file per surface, as Lumen wants
ZONES = [(1.35, "salon_bas", 0.0, 2.0), (H, "salon_platre", 1.35, 2.0)]
M_FEN = Matrix(((0, 0, 1, X0), (1, 0, 0, Y0), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the window: s = y - Y0
M_COU = Matrix(((0, 0, -1, X1), (-1, 0, 0, Y1), (0, 1, 0, 0), (0, 0, 0, 1)))     # wall of the corridor: s = Y1 - y
M_ENT = Matrix(((-1, 0, 0, X1), (0, 0, 1, Y0), (0, 1, 0, 0), (0, 0, 0, 1)))      # wall of the sideboard: s = X1 - x
M_FON = Matrix(((1, 0, 0, X0), (0, 0, -1, Y1), (0, 1, 0, 0), (0, 0, 0, 1)))      # wall of the long bench: s = x - X0
M_PLA = Matrix(((1, 0, 0, X0), (0, -1, 0, Y1), (0, 0, -1, H), (0, 0, 0, 1)))     # ceiling: s = x - X0, t = Y1 - y
CREUX = (-4.55, 3.40)                                                          # corner of the loose tile


@objet((X0 - .26, Y0 - .01, -.01), (X0 + .02, Y1 + .01, H + .01), (-1.75, 4.35, 1.55), (X0, 5.35, 1.45), (-2.2, 6.6, 2.2), angle=62)
def salon_mur_fenetre():
    o = paroi("mur", M_FEN, Y1 - Y0, H, ZONES, [breche(3.55, 1.92, .30, .24, 11), breche(1.36, 2.38, .16, .13, 14), breche(.35, .30, .15, .17, 17)], [(1.7, .925, 2.9, 2.15)], .25, 6, du=.37, fissures=[fissure((2.905, 2.156), (3.36, 2.58), 1, .0034), fissure((1.695, .918), (1.20, .42), 2, .0030), fissure((3.72, 1.66), (4.18, .98), 3), fissure((3.40, 2.18), (3.02, 2.74), 4), fissure((.50, .46), (.98, .92), 5, .0018)])
    return [Piece("salon_mur_fenetre", o + plinthe(M_FEN, 0, Y1 - Y0, graine=6, saute=(1,)), masse=None, son="plâtre", note="ouverture de la fenêtre comprise")]


@objet((X1 - .02, Y0 - .01, -.01), (X1 + .03, Y1 + .01, H + .01), (-4.7, 4.6, 1.55), (X1, 5.2, 1.40), (-4.2, 6.6, 2.3), angle=62)
def salon_mur_couloir():
    o = paroi("mur", M_COU, Y1 - Y0, H, ZONES, [breche(2.02, 2.36, .26, .20, 21), breche(4.22, .48, .17, .22, 22), breche(3.82, 2.44, .13, .10, 24)], [(2.65, 0, 3.6, 2.1)], .02, 5, du=.11, fissures=[fissure((2.63, 2.16), (2.30, 2.32), 11, .0026), fissure((3.63, 2.13), (3.80, 2.32), 12, .0026), fissure((1.78, 2.27), (.85, 1.62), 13, .0030), fissure((4.10, .72), (3.88, 1.52), 14), fissure((3.90, 2.36), (4.44, 1.72), 15)])
    return [Piece("salon_mur_couloir", o + plinthe(M_COU, 0, 2.62, graine=5) + plinthe(M_COU, 3.63, Y1 - Y0, graine=15, saute=(1,)), son="plâtre", note="passage vers le couloir ; l'encadrement est dans les objets du couloir")]


@objet((X0 - .01, Y0 - .21, -.01), (X1 + .01, Y0 + .02, H + .01), (-3.0, 7.0, 1.55), (-3.25, Y0, 1.40), (-4.6, 6.6, 2.3), angle=62)
def salon_mur_entree():
    o = paroi("mur", M_ENT, X1 - X0, H, ZONES, [breche(.62, 2.22, .30, .25, 31), breche(3.02, 2.55, .14, .11, 33), breche(3.30, .52, .20, .24, 35)], (), .2, 7, du=.83, fissures=[fissure((.80, 1.98), (1.36, 1.10), 21, .0032), fissure((.40, 2.06), (.10, 1.20), 22), fissure((2.92, 2.44), (2.50, 1.30), 23, .0026), fissure((3.36, .78), (3.86, 1.62), 24, .0028)])
    return [Piece("salon_mur_entree", o + plinthe(M_ENT, 0, X1 - X0, graine=7, saute=(8,)), son="plâtre")]


@objet((X0 - .01, Y1 - .02, -.01), (X1 + .01, Y1 + .21, H + .01), (-3.2, 3.5, 1.55), (-3.25, Y1, 1.40), (-1.9, 4.2, 2.3), angle=62)
def salon_mur_fond():
    o = paroi("mur", M_FON, X1 - X0, H, ZONES, [breche(1.55, 1.98, .56, .36, 41), breche(3.35, 2.45, .24, .17, 43), breche(2.70, 1.22, .13, .10, 45)], (), .2, 8, du=1.31, fissures=[fissure((2.12, 2.02), (3.10, 2.38), 31, .0034), fissure((1.10, 1.70), (.52, .92), 32, .0030), fissure((1.30, 2.34), (.92, 2.80), 33, .0026), fissure((3.50, 2.28), (3.92, 1.36), 34, .0026)])
    return [Piece("salon_mur_fond", o + plinthe(M_FON, 0, X1 - X0, graine=8), son="plâtre", note="grande brèche dans le plâtre, briques visibles")]


@objet((X0 - .01, Y0 - .01, H - .02), (X1 + .01, Y1 + .01, H + .16), (-4.6, 3.5, 1.0), (-2.5, 5.4, H), (-3.6, 4.2, 1.1), angle=66)
def salon_plafond():
    o = paroi("plafond", M_PLA, X1 - X0, Y1 - Y0, [(9.0, "salon_plafond", 0.0, 2.0)], [breche(3.40, 2.35, .40, .34, 51), breche(.40, 1.05, .22, .26, 53), breche(1.75, 4.10, .13, .10, 55)], (), .15, 9, onde=.006, fissures=[fissure((3.02, 2.52), (1.90, 3.92), 41, .0040), fissure((3.72, 2.12), (4.12, 1.30), 42, .0030), fissure((3.20, 2.02), (.66, 1.18), 43, .0036), fissure((.42, 1.34), (.90, 2.60), 44, .0024)])
    for a, b in (((3.05, 2.30), (3.78, 2.42)),):                                 # a rusted bar of the slab shows in the big hole
        o += poser([tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.0130 - .004 * math.sin(t * 5)) for t in np.linspace(0, 1, 14)], .0042, "fer_rouille", 7)], M=M_PLA)
    return [Piece("salon_plafond", o, son="plâtre", note="trou au-dessus du passage, ferraille visible")]


@objet((X0 - .01, Y0 - .01, -.17), (X1 + .01, Y1 + .01, .01), (-1.6, 3.4, 1.65), (-3.2, 5.3, 0), (-2.0, 4.0, 1.9), angle=60)
def salon_sol():
    """Every terrazzo tile on its own: they do not quite line up. One of them is loose, over a hidden hole."""
    r = random.Random(81); o = []; T = .40; nx, ny = 11, 12; casse = {(6, 3): 1, (9, 6): 2, (3, 9): 1, (8, 1): 2}
    for j in range(ny):
        for i in range(nx):
            X, Y = X0 + i * T, Y0 + j * T; w, h = min(1, (X1 - X) / T), min(1, (Y1 - Y) / T); cx, cy = X + w * T / 2, Y + h * T / 2
            if w < .02 or h < .02 or (abs(X - CREUX[0]) < .01 and abs(Y - CREUX[1]) < .01):
                continue
            mur_ = min(cx - X0, X1 - cx, cy - Y0, Y1 - cy); us = min(1, max(0, .95 - mur_ / 1.1)) * .55 + r.random() * .45; cell = min(15, max(0, int(us * 15.9))); z = -.0007 + r.uniform(-.0006, .0004); inc = (r.uniform(-.0022, .0022), r.uniform(-.0022, .0022)); t = r.randrange(4); P = [(0, 0), (w, 0), (w, h), (0, h)]
            if casse.get((i, j)) == 1:                                         # split across
                L = [(0, .34), (.17, .39), (.31, .35), (.52, .47), (.70, .44), (.83, .56), (1, .60)]; o += [carreau([(0, 0), (1, 0)] + L[::-1], 13, t, z - .0008, (.003, .004), X, Y), carreau(L + [(1, 1), (0, 1)], 13, t, z, (-.003, -.003), X, Y)]
            elif casse.get((i, j)) == 2:                                       # corner gone in three pieces
                L = [(.52, 0), (.55, .16), (.66, .24), (.71, .40), (.86, .46), (1, .57)]; k = [(.71, .40), (.80, .22), (.86, 0)]
                o += [carreau([(0, 0)] + L + [(1, 1), (0, 1)], 14, t, z, inc, X, Y), carreau([(.52, 0), (.86, 0), (.80, .22), (.71, .40), (.66, .24), (.55, .16)], 14, t, z - .0022, (.006, -.004), X, Y), carreau([(.86, 0), (1, 0), (1, .57), (.86, .46), (.71, .40), (.80, .22)], 14, t, z - .0034, (-.009, .006), X, Y)]
            else:
                o.append(carreau(P, cell, t, z, inc, X, Y))
    a, b, e = CREUX[0], CREUX[1], .022; x0, y0, x1, y1 = a + e, b + e, a + T - e, b + T - e; zf = -.024                                  # ledge, then the hole dug in the sand of the slab
    V = [(a, b, -.0015), (a + T, b, -.0015), (a + T, b + T, -.0015), (a, b + T, -.0015), (a, b, zf), (a + T, b, zf), (a + T, b + T, zf), (a, b + T, zf)]; F = [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4)[::-1] for k in range(4)]; q = make("feuillure", V, F, "platre_casse"); boxuv(q); o.append(q)
    n = 10; W = []; pr = ((zf, 0), (zf - .004, .003), (-.050, .006), (-.095, .012), (-.128, .030), (-.140, .060)); per = [(x0 + (x1 - x0) * t, y0) for t in np.linspace(0, 1, n, False)] + [(x1, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, n, False)] + [(x1 - (x1 - x0) * t, y1) for t in np.linspace(0, 1, n, False)] + [(x0, y1 - (y1 - y0) * t) for t in np.linspace(0, 1, n, False)]; m = len(per); ox, oy = (x0 + x1) / 2, (y0 + y1) / 2
    for z, d in pr:
        for x, y in per:
            k = 1 - d / .178; g = .006 * noise.noise(Vector((x * 14, y * 14, z * 20))) * (z < zf - .001); W.append((ox + (x - ox) * k + g, oy + (y - oy) * k + g * .7, z + g * .5 * (z < -.1)))
    W.append((ox, oy, -.143)); G = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i)[::-1] for j in range(len(pr) - 1) for i in range(m)] + [((len(pr) - 1) * m + (i + 1) % m, (len(pr) - 1) * m + i, len(W) - 1)[::-1] for i in range(m)]
    q = make("cache", W, G, "platre_casse", True); boxuv(q)
    if sum(f.normal.dot(Vector((ox, oy, -.02)) - f.center) for f in q.data.polygons) < 0:
        q.data.flip_normals()
    o.append(q); L_ = [(a, b), (a + T, b), (a + T, b + T), (a, b + T)]; S = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; q = make("lit", [(*p, zf) for p in L_ + S], [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], "platre_casse"); boxuv(q); o.append(q)
    R_ = [(X0, Y0, X1, b), (X0, b + T, X1, Y1), (X0, b, a, b + T), (a + T, b, X1, b + T)]; q = make("chape", [(x, y, -.0060) for r_ in R_ for x, y in ((r_[0], r_[1]), (r_[2], r_[1]), (r_[2], r_[3]), (r_[0], r_[3]))], [tuple(range(k * 4, k * 4 + 4)) for k in range(4)], "platre_casse"); boxuv(q); o.append(q)
    q = make("dessous", [(X0, Y0, -.16), (X0, Y1, -.16), (X1, Y1, -.16), (X1, Y0, -.16)], [(0, 1, 2, 3)], "platre_casse"); boxuv(q); o.append(q)
    return [Piece("salon_sol", o, son="carrelage", note="cavité de 35 x 35 x 12 cm sous le carreau descellé, en (-4.35, 3.60)")]


@objet((-4.56, 3.35, -.025), (-4.08, 3.81, .03), (-3.72, 3.15, .62), (-4.35, 3.60, -.02), (-4.9, 3.2, .8), angle=40)
def carreau_descelle():
    """The loose tile over the hidden hole: it lifts out."""
    q = carreau([(.006, .006), (.994, .006), (.994, .952), (.968, .994), (.006, .994)], 12, 1, 0, (0, 0), CREUX[0], CREUX[1], dessous=.021); poser([q], M=Tr(0, 0, -.0005) @ Tr(CREUX[0], CREUX[1] + .2, 0) @ Ry(-.012) @ Tr(-CREUX[0], -CREUX[1] - .2, 0)); a, b, T = *CREUX, .40
    mo = [gravat(r_, k, tris=60) for k, r_ in ((3, .012), (5, .009), (8, .007), (9, .010))]; r = random.Random(4)
    for g, (x, y) in zip(mo, ((a + T + .022, b + .10), (a + T + .040, b + .16), (a + .11, b - .025), (a + T + .016, b + .33))):
        poser([g], (x, y, -min(v.co.z for v in g.data.vertices) - .0008), r.uniform(0, 6))
    return [Piece("carreau_descelle", [q], "libre", masse=6.5, son="pierre", note="se soulève : cavité dessous, pour cacher un objet"), Piece("carreau_descelle_miettes", mo, son="gravier", note="mortier émietté autour du carreau : indice visuel")]


@objet((-2.75, 4.55, 0), (-1.25, 6.00, .10), (-1.45, 4.05, .85), (-1.98, 5.25, 0), (-2.8, 4.2, 1.2), angle=46)
def gravats_salon():
    """What fell from the ceiling, in the way between the door and the television."""
    r = random.Random(61); o = []; pris = []
    for k in range(46):
        t = .060 * (1 - k / 46) ** 2.2 + .0055; d = r.gauss(0, .16 + .16 * k / 46); a = r.uniform(0, 6.28); x, y = -1.95 + d * math.cos(a) * 1.1, 5.25 + d * math.sin(a)
        if any(math.hypot(x - u, y - v) < (t + w) * .9 for u, v, w in pris):
            continue
        pris.append((x, y, t)); g = gravat(t, 70 + k, plat=.22 if k < 9 else .4, tris=190 if k < 6 else 90 if k < 16 else 36); poser([g], M=Rx(r.uniform(-.10, .10)) @ Ry(r.uniform(-.1, .1))); poser([g], (x, y, -min(v.co.z for v in g.data.vertices) - .0012), r.uniform(0, 6)); o.append(g)
    return [Piece("gravats_salon", o, masse=1.5, son="gravier", note="crisse sous les pas ; posé à plat, sans gêner la marche")]


# ------------------------------------------------------------------ window, curtains, dead bulb, switch
XV = -5.480                                                  # plane of the shutters


@objet((X0 - .20, 4.67, .92), (X0 + .03, 5.93, 2.16), (-3.75, 4.55, 1.62), (X0, 5.30, 1.53), (-3.4, 6.5, 2.1), angle=46, expo=.6)
def fenetre_salon():
    """Louvred shutters in their frame, some slats gone: that is where the moonlight comes in."""
    m = "bois_peint"; r = random.Random(12); y0, y1, z0, z1 = 4.706, 5.894, .957, 2.144; cy, cz = (y0 + y1) / 2, (z0 + z1) / 2; F_ = Matrix(((0, 0, 1, XV), (1, 0, 0, cy), (0, 1, 0, cz), (0, 0, 0, 1)))        # X: +y, Y: up, Z: into the room
    pr = arrondi([(0, .026), (0, -.0135), (.040, -.0135), (.040, .026), (.028, .030), (.012, .030), (0, .026)], [0, .002, .001, .003, .003, .003, 0], 2)[::-1]; o = poser(cadre(y1 - y0 - .080, z1 - z0 - .080, pr, m, "dormant"), M=F_)
    o.append(box((.165, 1.246, .032), (X0 - .060, 5.30, .9405), "granito", bev=.005)); o[-1].data.transform(Tr(0, 0, 0)); lw, lh = (y1 - y0 - .080) / 2 - .003, z1 - z0 - .080 - .008; P = [Piece("fenetre_salon", o, son="bois", note="dormant et appui")]
    for s, n in ((-1, "g"), (1, "d")):                                           # seen from the room: the left leaf is on the side of -y... g: small y
        yc = cy + s * (lw / 2 + .0015); f = []; mo, tr_ = .050, .062; G = F_ @ Tr(yc - cy, 0, 0)
        for k in (-1, 1):
            f.append(box((mo, lh, .028), (k * (lw - mo) / 2, 0, 0), m, bev=.0030, wob=.0004))
        for z, h in ((-(lh - tr_) / 2, tr_), (0, .055), ((lh - tr_) / 2, tr_)):
            f.append(box((lw - 2 * mo + .002, h, .026), (0, z, 0), m, bev=.0025, wob=.0004))
        nb = 11; h2 = (lh / 2 - tr_ - .0275)
        for e in (-1, 1):
            for k in range(nb):
                z = e * .0275 + e * (k + .5) * h2 / nb; ident = (n, e, k)
                if ident in (("g", -1, 1), ("g", -1, 2), ("d", 1, 1)):
                    continue
                q = box((lw - 2 * mo + .012, .050, .0065), (0, 0, 0), m, bev=.0022, seg=1); w = r.uniform(-.05, .05); L = Tr(0, z, 0) @ Rx(math.radians(-52) + w)
                if ident == ("d", 1, 2):                                       # hangs from one end
                    L = Tr(-(lw - 2 * mo) / 2, z, .004) @ Rz(-.115) @ Tr((lw - 2 * mo) / 2, 0, 0) @ Rx(math.radians(-66))
                if ident == ("g", 1, 6):                                       # split lengthways
                    L = L @ Rz(.020)
                f += poser([q], M=L)
        for k in (-1, 1):                                                      # hinges on the outside
            fx, mv = charniere_fiche(.075, .0055, "fer_rouille"); T_ = Tr(s * (lw / 2 + .0030), k * lh * .36, -.0200) @ Rx(-PI / 2); f += poser(mv, M=T_); P[0].objs += poser(fx, M=G @ T_); f.append(box((.060, .022, .0024), (s * (lw / 2 - .030), k * lh * .36, -.0152), "fer_rouille", bev=.0006))
        if n == "d":                                                           # bolt rod with its handle, cover strip
            x = -lw / 2 + .020; f.append(box((.026, lh, .010), (-lw / 2 - .0010, 0, .0190), m, bev=.0030, wob=.0003)); f.append(tube([(x + .016, -lh / 2 + .015, .0215), (x + .016, lh / 2 - .015, .0215)], .0052, "fer_rouille", 9))
            for z in (-.42, -.16, .16, .42):
                f.append(box((.022, .016, .0040), (x + .016, z, .0260), "fer_rouille", bev=.0010)); f.append(box((.0060, .016, .0130), (x + .0265, z, .0205), "fer_rouille", bev=.0010))
            f += poser([tour(arrondi([(.0100, 0), (.0100, .007), (.0070, .012), (0, .012)], .002, 2), "fer_rouille", 16)], (x + .016, 0, .0230)); f.append(tube(spline([(x + .016, 0, .0330), (x + .030, -.010, .0360), (x + .050, -.040, .0370), (x + .054, -.085, .0360)], 5), [.0052] * 8 + [.0060] * 5 + [.0070] * 3, "fer_rouille", 9))
        ax = F_ @ Vector((yc - cy + s * (lw / 2 + .0030), 0, -.0200)); P.append(Piece("volet_salon_" + n, poser(f, M=G), "ouvrant", tuple(ax), (0, 0, 1), 95 * -s, masse=6, son="bois", note="s'ouvre vers dehors ; lames manquantes d'origine", contact=("volet_salon_g", "volet_salon_d")))
    return P


@objet((X0 + .01, 4.22, 2.33), (X0 + .13, 6.38, 2.46), (-4.35, 4.35, 2.05), (X0 + .08, 4.85, 2.38), (-3.6, 4.2, 2.0), haut=True, angle=40)
def tringle():
    """Brass curtain rod on three brackets."""
    x, z = X0 + .090, 2.400; o = [tube([(x, 4.29, z), (x, 5.0, z - .0012), (x, 5.3, z - .0025), (x, 5.6, z - .0012), (x, 6.31, z)], .0115, "laiton", 16)]
    for s, y in ((-1, 4.29), (1, 6.31)):
        o += poser([tour(arrondi([(.0115, -.004), (.0150, 0), (.0150, .005), (.0085, .010), (.0120, .016), (.0205, .030), (.0190, .042), (.0080, .055), (.0050, .058), (0, .062)], [0, .001, .001, .002, .004, .008, .008, .003, .001, 0], 2), "laiton", 20)], M=Tr(x, y, z) @ Rx(-s * PI / 2))
    for y in (4.36, 5.3, 6.24):
        o += poser([tour(arrondi([(.0260, 0), (.0260, .003), (.0180, .007), (.0075, .009), (.0065, .050), (0, .052)], [0, .001, .003, .003, .002, 0], 2), "laiton", 20)], M=Tr(X0 + .0010, y, z - .016) @ Ry(PI / 2)); o.append(tube([(x + .0145 * math.cos(t), y, z + .0145 * math.sin(t)) for t in np.linspace(-PI * 1.02, .1, 11)], .0036, "laiton", 7, flat=1.0)); o += vis((X0 + .0035, y + .018, z - .016), (1, 0, 0), .0026, "fer_rouille")[:1] + vis((X0 + .0035, y - .018, z - .016), (1, 0, 0), .0026, "fer_rouille")[:1]
    return [Piece("tringle", o, masse=1.6, son="métal")]


def chute_rideau(ya, yb, x0, zt, larg, haut_, graine, defaits=(), np_=8, v=1):
    """Heavy velvet on its hooks: gathered at the top, folds that open, meet and split on the way down."""
    nu, nv = 200, 150; r = np.random.default_rng(graine); u = np.linspace(0, 1, nu); t = np.linspace(0, 1, nv); acc = np.round(np.linspace(0, 1, np_ + 1) * (nu - 1)).astype(int); s = np.linspace(0, 1, np_ + 1); s[1:-1] += r.uniform(-.030, .030, np_ - 1); Y = np.interp(np.arange(nu), acc, ya + (yb - ya) * s); lg = np.diff(np.interp(acc, np.arange(nu), u * larg))
    A_ = np.array([math.sqrt(max((l / d) ** 2 - 1, 0)) * d * .46 for l, d in zip(lg, np.diff(ya + (yb - ya) * s))]); X = np.zeros((nu, nv, 3)); k = np.clip(np.searchsorted(acc, np.arange(nu), "right") - 1, 0, np_ - 1); f = (np.arange(nu) - acc[k]) / (acc[k + 1] - acc[k]); X[..., 0] = (x0 + .004 + A_[k] * np.sin(PI * f) ** .8 * np.where(k % 2, -.62, 1))[:, None]; X[..., 1] = Y[:, None] + .004 * np.sin(t * 7 + graine)[None]; X[..., 2] = zt - haut_ * t[None]
    R = np.stack([np.broadcast_to(u[:, None] * larg, (nu, nv)), np.broadcast_to(-haut_ * t[None], (nu, nv))], 2); I = np.arange(nu * nv).reshape(nu, nv); T_ = np.concatenate([I[max(0, c - 1): c + 2, :2].ravel() for q, c in enumerate(acc) if q not in defaits]); C = [((X0 - 60, (ya + yb) / 2, -1), (X0 - 60, (ya + yb) / 2, 4), 60, 60)]
    return tomber(X, R, cones=C, fixes=T_, duree=2.6, raide=1.1e-4, ep=.005, soi=.0085, sous=20, g=7.5, laisse=laisses(np.dstack([R, np.zeros((nu, nv))]), T_, 1.012), graine=graine, bavard="rideau")


def rideau(cote, graine, defaits=()):
    """Velvet gathered on nine rings, let fall for real. cote -1: small y. defaits: rings that came undone."""
    ya, yb = (4.445, 4.900) if cote < 0 else (5.700, 6.155); x0, zt, larg, haut_, np_ = X0 + .090, 2.355, 1.16, 1.500, 8; k = dict(ya=ya, yb=yb, x0=x0, zt=zt, larg=larg, haut_=haut_, graine=graine, defaits=defaits, v=1); x = garder("rideau", chute_rideau, **k); nu, nv = x.shape[:2]; m = SIZE["velours_uni"]
    U, V = np.meshgrid(np.linspace(0, larg, nu), np.linspace(0, haut_, nv), indexing="ij"); out = [drape("rideau", x, "velours_uni", m, 9000, .0030, (U, V))]; acc = np.round(np.linspace(0, 1, np_ + 1) * (nu - 1)).astype(int)
    ou = x[3:-3, nv - 1]; out.append(tube([tuple(q) for q in ou[::2]], .0032, "velours_uni", 5, flat=.6))                                            # rolled hem
    for q, c in enumerate(acc):                                                # rings on the rod, hooks into the velvet
        p = Vector(x[c, 0]); y = p.y if q not in defaits else yb - .010 * (np_ - q); R_ = .0185; ring = [(x0 + R_ * math.sin(t), y + .003 * math.sin(t + q), 2.400 + .0115 - R_ - .0010 + R_ * math.cos(t)) for t in np.linspace(0, 2 * PI, 19)]; out.append(tube(ring, .0021, "laiton", 7)); zb = 2.400 + .0115 - 2 * R_ - .0010
        if q not in defaits:
            out.append(tube(spline([(x0, y, zb + .002), (x0 + .003, y, zb - .010), (x0 + (p.x - x0) * .8, y, zb - .020), (p.x, y, zt - .012)], 3), .0011, "laiton", 5))
        else:
            out.append(tube(spline([(x0, y, zb + .002), (x0 + .003, y, zb - .008), (x0 + .005, y + .002, zb - .020), (x0 + .001, y + .004, zb - .027), (x0 - .004, y + .003, zb - .022)], 3), .0011, "laiton", 5))      # empty hook, bent
    return out


@objet((X0 + .005, 4.38, .82), (X0 + .19, 4.96, 2.43), (-3.75, 4.25, 1.70), (X0 + .06, 4.75, 1.62), (-3.3, 5.6, 2.2), angle=50, fond=("tringle",))
def rideau_salon_g():
    return [Piece("rideau_salon_g", rideau(-1, 3), masse=1.4, son="tissu", note="peut recevoir une simulation de tissu : tenu par le haut")]


@objet((X0 + .005, 5.64, .74), (X0 + .19, 6.22, 2.43), (-3.75, 6.30, 1.70), (X0 + .06, 5.90, 1.62), (-3.3, 4.9, 2.2), angle=50, fond=("tringle",))
def rideau_salon_d():
    """Its two last rings came undone: the corner hangs."""
    return [Piece("rideau_salon_d", rideau(1, 8, (7, 8)), masse=1.4, son="tissu", note="deux anneaux défaits, le coin pend")]


@objet((-3.36, 3.68, 2.44), (X1 + .01, 5.36, H + .01), (-2.55, 4.05, 1.85), (-2.75, 4.90, 2.74), (-2.0, 3.9, 2.0), haut=True, angle=48, expo=.8)
def fil_ampoule_salon():
    """Ceiling rose, twisted flex, empty-looking lamp holder; the feed runs along the ceiling to the switch by the door."""
    o = poser([q for q in suspension(5.3, .35, 5.35, 0) if min(v.co.x for v in q.data.vertices) > -.06], (-3.3, 0, 0)); a, b = Vector((-3.262, 5.272, H - .010)), Vector((X1 - .012, 3.72, H - .014)); L = [a.lerp(b, i / 90) + Vector((0, 0, -.013 * abs(math.sin(PI * 8 * i / 90)) * (1 + .5 * math.sin(i * .21)))) for i in range(91)]; o += torsade(L, pas=.050, n=4)
    for k in range(1, 9):
        p = a.lerp(b, k / 8 if k < 8 else .985); o.append(tour(arrondi([(.0085, 0), (.0085, -.006), (.0055, -.009), (.0055, -.012), (.0085, -.015), (.0085, -.020), (0, -.021)], .0018, 1), "email_jauni", 14, (p.x + .005, p.y + .007, H + .001)))
    return [Piece("fil_ampoule_salon", o, son="porcelaine")]


@objet((-3.34, 5.26, 2.36), (-3.26, 5.34, 2.46), (-3.12, 5.02, 2.40), None, (-2.9, 4.6, 2.3), expo=.8, fond=("fil_ampoule_salon",))
def ampoule_salon():
    return [Piece("ampoule_salon", poser(verre_ampoule(5.3, H - .35, "ampoule_morte"), (-3.3, 0, 0)), "libre", masse=.03, son="verre", note="grillée ; se dévisse, peut se briser")]


@objet((X1 - .045, 3.67, 1.15), (X1 + .01, 3.77, H + .01), (-1.62, 3.30, 1.02), (X1, 3.72, 1.60), (-2.1, 3.4, 1.5), haut=True, angle=46)
def interrupteur_du_salon():
    """Round porcelain switch, its cable going up to the ceiling."""
    o = [tour(arrondi([(.0400, 0), (.0400, .006), (.0370, .010), (.0350, .010), (.0330, .0165), (.0230, .0215), (.0100, .0225), (0, .0225)], .0022, 2), "email_jauni", 40), tour(arrondi([(.0075, .0220), (.0075, .0265), (.0058, .0275), (0, .0275)], .0008, 2), "laiton", 20)]
    for s in (-1, 1):
        o += vis((s * .0205, 0, .0218), (s * .3, 0, 1), .0026, "laiton", s)
    L = [(.0018 * math.sin(i * .8), .038 + (H - .012 - 1.2 - .038) * i / 36, .0040 + .0012 * math.sin(i * 1.7)) for i in range(37)]; o += torsade(L, pas=.045, n=4)
    for i in range(5):
        y = .13 + i * .33; o.append(tube([(-.0085, y, .0010), (-.0046, y, .0060), (-.002, y, .0095), (.002, y, .0095), (.0046, y, .0060), (.0070, y, .0010)], .0011, "fer_rouille", 5))
    M = Matrix(((0, 0, -1, X1), (-1, 0, 0, 3.72), (0, 1, 0, 1.2), (0, 0, 0, 1))); l_ = tube(spline([(0, 0, .024), (0, .005, .0290), (0, .0125, .0335)], 4), [.0026, .0026, .0028, .0030, .0033, .0036, .0039, .0040, .0032], "email_jauni", 10); boxuv(l_, .2)
    return [Piece("interrupteur_du_salon", poser(o, M=M), son="porcelaine"), Piece("interrupteur_du_salon_levier", poser([l_], M=M), "ouvrant", tuple(M @ Vector((0, 0, .0240))), (0, 1, 0), -50, masse=.01, son="porcelaine", note="bascule ; l'ampoule est grillée", contact=("interrupteur_du_salon",))]


if __name__ == "__main__":
    principal()
