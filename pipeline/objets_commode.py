"""The chest of drawers and what stands on it, her sewing things, the key that hangs only in the mirror. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_commode.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_lit import *
from objets_salon import soleil, losange

lieu("chambre")
CW, CD, CH = 1.02, .460, .870                                  # width, depth, top of the marble
M_CO = Tr(-2.525, 8.283, -.0012) @ Rz(PI)                           # local front (-Y) looks at the wardrobe
COM = ("commode", "commode_tiroir_hg", "commode_tiroir_hd", "commode_tiroir_m", "commode_tiroir_b")
CZT = CH - .022                                                # underside of the marble
CZ = ((.6635, .1500), (.4120, .2280), (.1600, .2280))          # drawers: bottom, height


def tirant(l=.088, mat="laiton"):
    """Drop handle: two rosettes and a swan-neck bail. Lies in XY, face +Z, hanging towards -Y."""
    o = []
    for s in (-1, 1):
        o += poser([tour(arrondi([(.0125, 0), (.0122, .0014), (.0085, .0026), (.0062, .0026), (.0050, .0060), (.0030, .0095), (0, .0100)], [0, .0006, .0005, .0004, .001, .001, 0], 2), mat, 18)], (s * l / 2, 0, 0))
    P = [(-l / 2, 0, .0078), (-l / 2 - .004, -.010, .0092), (-l / 2 + .004, -.022, .0098), (-l * .28, -.0285, .0100), (0, -.0300, .0104), (l * .28, -.0285, .0100), (l / 2 - .004, -.022, .0098), (l / 2 + .004, -.010, .0092), (l / 2, 0, .0078)]; Q = spline(P, 4)
    o.append(tube(Q, [.0019 + .0017 * math.exp(-(p[0] / (l * .22)) ** 2) for p in Q], mat, 8)); o += poser([tour(arrondi([(0, -.0052), (.0050, -.0024), (.0050, .0024), (0, .0052)], .0014, 2), mat, 12)], M=Tr(0, -.0300, .0104) @ Ry(PI / 2)); return o


def tiroir_nu(w, h, d, mat="noyer_verni"):
    """Drawer of the living-room sideboard without its knob."""
    o = tiroir(w, h, d, mat); n = len(bouton(.0125, .026)); return o[:-n]


@objet((-2.525 - CW / 2 - .03, HY0 - .003, 0), (-2.525 + CW / 2 + .03, 8.283 + .03, CH + .125), (-3.55, 9.75, 1.42), (-2.50, 8.10, .47), (-3.6, 9.9, 2.2), angle=40, expo=.5)
def commode():
    """Walnut chest under a grey marble top: two small drawers over two deep ones, canted corners with a carved lozenge, turned feet."""
    m, b, W, D = "noyer_verni", "bois_blanc", CW - .034, CD; y0 = .020; o = []; P = []; zb = .118; zt = CZT
    o += poser([moulure(CW, D + .012, .022, arrondi([(.005, -.022), (.001, -.019), (0, -.012), (.0045, -.0085), (.0045, -.0055), (.009, 0)], [0, .002, .003, .001, .001, .003], 3), "marbre_gris", n=5)], (0, D / 2 - .004, CH)); o.append(box((CW - .02, .016, .098), (0, D - .012, CH + .0482), "marbre_gris", bev=.003, seg=2))
    for s in (-1, 1):
        C = [(0, .030), (.030, 0), (.052, 0), (.052, .062), (0, .062)]; C = [(s * (W / 2 - x), y0 - .004 + y) for x, y in C]; C = C if s < 0 else C[::-1]; o.append(loft([[(x, y, z) for x, y in C] for z in (zb - .012, zb + .02, .5, zt - .012, zt)], m, (True, True), deg=20)); u = Vector((-s * -1, -1, 0)).normalized()
        G = Tr(s * (W / 2 - .015), y0 - .004 + .015, 0) @ Rz(s * PI / 4); q = losange(.022, .070, .0065, m) + poser(losange(.022, .070, .0065, m), (0, .250, 0)) + poser(losange(.022, .070, .0065, m), (0, -.250, 0)); o += poser(q, M=G @ Tr(0, 0, .490) @ AXE_Y)
        for k in (-1, 1):                                                      # flutes between the lozenges
            for e in (-.0055, 0, .0055):
                o += poser([box((.0026, .150, .0024), (e, k * .125, .0004), m, bev=.0008)], M=G @ Tr(0, 0, .490) @ AXE_Y)
        o.append(box((.040, .040, zt - zb), (s * (W / 2 - .020), D - .020, (zt + zb) / 2), m, bev=.003))
        for z, h in ((zb + .035, .070), (zt - .028, .056)):
            o.append(planche(.020, D - .110, h, (s * (W / 2 - .016), D / 2 + .016, z), m))
        o += poser([panneau(D - .108, zt - zb - .122, .010, m, .030)], M=Tr(s * (W / 2 - .016), D / 2 + .016, (zt + zb) / 2 + .007) @ Rz(s * PI / 2) @ AXE_Y); o.append(planche(.004, D - .08, zt - zb - .03, (s * (W / 2 - .030), D / 2 + .010, (zt + zb) / 2), b, .0002, 0))
        for y, g in ((y0 + .030, 1), (D - .030, 0)):                           # turned feet
            o.append(tour(arrondi([(0, 0), (.0150, 0), (.0170, .006), (.0170, .016), (.0125, .022), (.0140, .030), (.0265, .060), (.0290, .078), (.0220, .094), (.0170, .098), (.0240, .104), (.0240, zb - .010), (0, zb - .010)], [0, .002, .003, .003, .003, .005, .012, .008, .004, .002, .002, 0, 0], 2), m, 22, (s * (W / 2 - .032), y, .0002)))
    wi = W - .104; o += [box((wi, .022, .0180), (0, y0 + .011, z), m, bev=.0018) for z in (CZ[0][0] - .0110, CZ[1][0] - .0110)] + [box((wi, .022, zt - CZ[0][0] - CZ[0][1] - .002), (0, y0 + .011, (zt + CZ[0][0] + CZ[0][1] + .002) / 2), m, bev=.0018), box((.022, .022, CZ[0][1] + .004), (0, y0 + .0112, CZ[0][0] + CZ[0][1] / 2), m, bev=.0018)]
    n = 30; C = [(-wi / 2, CZ[2][0] - .002), (-wi / 2, zb - .024)] + [(-wi / 2 + wi * i / n, zb - .024 + .026 * (abs(math.sin(PI * 2 * i / n)) ** .7) * (1 if i not in (0, n) else 0)) for i in range(1, n)] + [(wi / 2, zb - .024), (wi / 2, CZ[2][0] - .002)]; o += poser([plaque([C], .020, .002, m)], M=Tr(0, y0 + .012, 0) @ AXE_Y)            # scalloped apron
    o += poser(soleil(.0125, .005, m), M=Tr(0, y0 + .0018, zb + .021) @ AXE_Y)
    for z in (CZ[0][0], CZ[1][0], CZ[2][0]):                                   # runners and dust boards
        o.append(planche(W - .070, D - .050, .010, (0, D / 2 + .012, z - .0070), b, .0006, .0002))
    o += [planche(.014, D - .08, .050, (0, D / 2 + .02, CZ[0][0] + .024), b, .0006, .0002)] + [planche((W - .06) / 4 - .003, .007, zt - zb, ((i - 1.5) * (W - .06) / 4, D - .008, (zt + zb) / 2), b, .0008, .0004) for i in range(4)]
    P.append(Piece("commode", poser(o, M=M_CO), masse=62, son="bois creux", note="dessus de marbre gris ; quatre tiroirs qui s'ouvrent")); wh = (wi - .022) / 2 - .003
    for nom, x, w, (z, h), c, note in (("hg", -(wi + .022) / 4, wh, CZ[0], .30, "mercerie"), ("hd", (wi + .022) / 4, wh, CZ[0], .30, "petits papiers"), ("m", 0, wi - .004, CZ[1], .32, "bas, châles"), ("b", 0, wi - .004, CZ[2], .32, "coince : à ouvrir en deux temps")):
        q = tiroir_nu(w, h, D - .042, m); q = poser(q, (x, y0 - .010, z)); T_ = Tr(x, y0 - .0112, z + h / 2) @ AXE_Y
        q += poser(tirant(.074), M=T_ @ Tr(0, .010, 0)) if nom[0] == "h" else [k for s in (-1, 1) for k in poser(tirant(.088), M=T_ @ Tr(s * .255, .012, 0))] + poser(entree_cle(.040), M=T_ @ Tr(0, .030, 0))
        P.append(Piece("commode_tiroir_" + nom, poser(q, M=M_CO), "ouvrant", tuple(M_CO @ Vector((x, y0 - .010, z + h / 2))), (0, 1, 0), c, False, 1.2 if nom[0] == "h" else 3.0, "bois", note, montre=.55 if nom == "hg" else 0, contact=("commode",)))
    return P


def bobine(coul, r=.0125, h=.034):
    """Wooden reel of thread, axis +Z."""
    b = tour(arrondi([(0, 0), (r, 0), (r, .0040), (r * .55, .0085), (r * .55, h - .0085), (r, h - .0040), (r, h), (0, h)], [0, .001, .001, .001, .001, .001, .001, 0], 1), "bois_blanc", 16); n = 9; R_ = [(r * .5, .0075)] + [(r * .86 + (.0006 if i % 2 else 0), .0085 + (h - .017) * i / n) for i in range(n + 1)] + [(r * .5, h - .0075)]; return [b, tour(R_, coul, 16)]


@objet((-2.98, 7.98, .60), (-2.02, 8.62, .84), (-2.40, 8.78, 1.30), (-2.285, 8.325, .70), (-2.9, 9.0, 1.9), haut=False, angle=34, expo=.5, fond=COM)
def mercerie():
    """Sewing things in the left drawer: reels, scissors, a pincushion, a card of buttons."""
    r = random.Random(52); x0 = -(CW - .034 - .104 + .022) / 4; Y = .020 - .010 + .018 + .012; z = CZ[0][0] + .0110; o = []; L = lambda x, y, a=0, dz=0: M_CO @ Tr(x0 + x, Y + y, z + dz) @ Rz(a)
    for x, y, c, a in ((-.130, .150, "laine_rouge", .3), (-.158, .195, "coton_file", 1.4), (-.095, .190, "noir_use", .9)):          # standing or rolled over
        o += poser(bobine(c), M=L(x, y))
    o += poser(bobine("cordon"), M=L(-.045, .110, .5, .0126) @ Ry(PI / 2)) + poser(bobine("laine_rouge", .0110, .030), M=L(-.140, .085, 2.0, .0111) @ Ry(PI / 2))
    for s in (-1, 1):                                                          # scissors
        A = []; n = 9
        for i in range(n):
            t = i / (n - 1); x = .004 + .088 * t; w = .0052 * (1 - t) ** .7 + .0006; A.append([(x, s * .0008 - w * .15, s * .0009 - .0010), (x, s * .0008 + w * .85 * s, s * .0009 - .0006), (x, s * .0008 + w * .85 * s, s * .0009 + .0006), (x, s * .0008 - w * .15, s * .0009 + .0010)][::s])
        k = [loft(A, "acier_bleui", (True, True), deg=30)] + [tube(spline([(.006, s * .001, s * .0009), (-.012, -s * .004, s * .0007), (-.030, -s * .009, 0), (-.046, -s * .0045, 0), (-.060, -s * .0095, 0), (-.058, -s * .0200, 0), (-.042, -s * .0215, 0), (-.030, -s * .0120, 0)], 3), .0022, "acier_bleui", 7)]; o += poser(k, M=L(.055, .150, 2.3, .0045) @ Rz(s * .10))
    o += poser([tour([(0, -.0028), (.0030, -.0022), (.0030, .0022), (0, .0028)], "laiton", 10)], M=L(.055, .150, 0, .0045))
    q = tour(arrondi([(0, 0), (.022, .001), (.030, .012), (.026, .026), (.010, .031), (0, .0305)], [0, .006, .010, .010, .006, 0], 3), "velours_uni", 22)      # pincushion like a small pumpkin
    for v in q.data.vertices:
        a = math.atan2(v.co.y, v.co.x); e = math.hypot(v.co.x, v.co.y); k = 1 - .10 * abs(math.cos(a * 4)) ** 12 * min(1, e / .015); v.co.x *= k; v.co.y *= k
    o += poser([q], M=L(.120, .090))
    for i in range(9):
        a, e = r.uniform(0, 6.3), r.uniform(.004, .020); d = Vector((math.cos(a) * e * 26, math.sin(a) * e * 26, 1.1)).normalized(); p = Vector((math.cos(a) * e, math.sin(a) * e, .0305 - e * e * 18)); l = r.uniform(.008, .018); o += poser([tube([p - d * .004, p + d * l], .00042, "acier_bleui", 4), tour([(0, -.0014), (.0013, -.0007), (.0013, .0007), (0, .0014)], r.choice(("corail", "email_blanc", "email_bleu")), 7, tuple(p + d * l))], M=L(.120, .090))
    o += poser([box((.062, .085, .0012), (0, 0, .0006), "carton", bev=.0002)] + [tour(arrondi([(0, .0012), (.0058, .0012), (.0062, .0024), (.0048, .0032), (.0034, .0026), (0, .0026)], .0004, 1), "os_vieux", 14, ((i - 1) * .019, (j - 1.5) * .019, 0)) for i in range(3) for j in range(4) if (i, j) not in ((1, 2), (2, 0))], M=L(-.010, .215, .25))
    return [Piece("mercerie", o, "ouvrant", tuple(M_CO @ Vector((x0, .010, CZ[0][0] + .075))), (0, 1, 0), .30, False, .4, "bois", "solidaire de commode_tiroir_hg : même axe, même course", montre=.55, contact=("commode", "commode_tiroir_hg"))]


def dessus_co(x, y, a=0.0, dz=0.0):
    return M_CO @ Tr(x, y, CH + .0003 + dz) @ Rz(a)


@objet((-2.525 - CW / 2 - .02, 7.80, .62), (-2.525 + CW / 2 + .02, 8.33, CH + .01), (-3.10, 9.25, 1.35), (-2.52, 8.15, .84), (-3.4, 9.5, 2.0), angle=34, expo=.4, fond=COM)
def napperon():
    """Crochet runner on the marble, one end just over the edge."""
    T = SIZE["dentelle"]; W = .60; y1 = CD - .075; nu, nv = 28, 40; V, UV = [], []; L = y1 + .010 + .048; av = -.0125
    for j in range(nv):
        for i in range(nu):
            a, s = i / (nu - 1) - .5, j / (nv - 1) * L; x = a * W; ouv = .012 * math.sin(a * 21 + .8) ; t = s - (y1 - av)
            if t < 0:
                y, z = y1 - s, CH + .0012 + .0008 * max(0, noise.noise(Vector((x * 14, s * 14, 1))))
            else:
                q = min(1, t / .012); y, z = av - .0035 * math.sin(q * PI / 2) - max(0, t - .012) * .03 - max(0, ouv) * min(1, t / .08), CH + .0012 - max(0, t - .004)
            V.append((x + .028 * a * max(0, t), y, z)); UV.append((x / T + .5, -s / T + .3))
    o = make("napperon", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)[::-1] for j in range(nv - 1) for i in range(nu - 1)], "dentelle", True, UV); return [Piece("napperon", poser([o], M=M_CO), "fixe", son="tissu", note="dentelle au crochet : alpha, deux faces", contact=COM)]


@objet((-2.72, 7.82, CH - .004), (-2.24, 8.24, 1.24), (-3.02, 9.02, 1.42), (-2.49, 8.04, 1.00), (-3.4, 9.3, 2.0), angle=30, expo=.5, fond=COM + ("napperon",))
def broc_cuvette():
    """Enamelled ewer and basin for washing in the room; the water is still in it, grey."""
    m = "email_blanc"; P = []; e = .0016; ch = [(0, .004), (.085, .004), (.092, 0), (.098, .004), (.120, .030), (.155, .070), (.176, .084), (.194, .089), (.1955, .0905), (.194, .0922), (.175, .0865), (.153, .0725), (.118, .033), (.095, .0070), (0, .0065)]
    c = [tour(arrondi(ch, [0, .004, .003, .006, .02, .02, .01, .003, .001, .003, .01, .02, .02, .008, 0], 3), m, 56), tour(arrondi([(.1925, .0880), (.1965, .0888), (.1972, .0908), (.1960, .0928), (.1920, .0920)], .0008, 1), "email_bleu", 56)]; G = dessus_co(-.035, .235, .2, .0018); P.append(Piece("cuvette", poser(c, M=G), "libre", masse=.7, son="tôle", contact=("napperon",)))
    e_ = tour([(0, .0500), (.10, .0500), (.1355, .0500), (.1362, .0504)], "eau_flaque", 48); P.append(Piece("cuvette_eau", poser([e_], M=G), son="", note="eau : transparence, reflet, rides légères ; quelques cheveux dessus", contact=("cuvette", "broc")))
    pr = [(0, .003), (.050, .003), (.055, 0), (.060, .004), (.074, .040), (.082, .085), (.079, .135), (.058, .190), (.047, .220), (.046, .240), (.052, .262), (.058, .272), (.0595, .2735), (.0575, .2742), (.0505, .2635), (.0444, .240), (.0454, .220), (.056, .190), (.077, .135), (.080, .085), (.072, .040), (.057, .0065), (0, .0060)]
    j = [tour(arrondi(pr, [0, .003, .002, .004, .03, .03, .03, .02, .01, .01, .006, .002, .001, .002, .006, .01, .01, .02, .03, .03, .03, .006, 0], 2), m, 44), tour(arrondi([(.0565, .2715), (.0605, .2722), (.0612, .2738), (.0600, .2752), (.0565, .2745)], .0006, 1), "email_bleu", 44)]
    lay = j[0].data.uv_layers.active; s_ = SIZE.get(m, 1.0)                     # wrapped round, seam under the handle: the box projection showed the same rust on both sides
    for p in j[0].data.polygons:
        t0 = math.atan2(p.center.y, p.center.x)
        for l in p.loop_indices:
            v = j[0].data.vertices[j[0].data.loops[l].vertex_index].co
            if math.hypot(v.x, v.y) > .02 and abs(p.normal.z) < .92:
                t = math.atan2(v.y, v.x); t += 2 * PI * round((t0 - t) / (2 * PI)); lay.data[l].uv = (.37 + t * .070 / s_, .61 + v.z / s_)
    j[0]["uv"] = 1
    for q in j:                                                                # lip drawn out into a spout
        for v in q.data.vertices:
            z = v.co.z; k = float(smooth_(np.float64(z), .215, .272)); a = math.atan2(v.co.y, v.co.x); g = math.exp(-(a / .55) ** 2); v.co.x += .034 * k * g; v.co.y *= 1 - .30 * k * g; v.co.z += .020 * k * g - .004 * k * (1 - g)
    an = spline([(-.0535, 0, .262), (-.078, 0, .272), (-.106, 0, .252), (-.114, 0, .205), (-.106, 0, .155), (-.0795, 0, .120)], 5); j.append(tube(an, [.0068 if 2 < i < len(an) - 3 else .0080 for i in range(len(an))], m, 9, flat=.62)); j += [tour(arrondi([(0, 0), (.0040, .0004), (.0030, .0022), (0, .0026)], .0006, 1), m, 9, (-.0545, y, .2600), (0, -PI / 2, 0)) for y in ()]
    P.append(Piece("broc", poser(j, M=G @ Tr(.012, .010, .0072) @ Rz(-1.05)), "libre", masse=.9, son="tôle", note="dans la cuvette ; il manque de l'émail au bec", contact=("cuvette", "cuvette_eau"))); return P


# ------------------------------------------------------------------ jewels, bottles, comb, photograph
def fibule(k=1.0):
    """Kabyle fibula: triangular enamelled plate with coral, small pendants, open ring and long pin. Lies in XY, face +Z, ring at the top."""
    A = SIZE["argent_emaille"]; b, h = .052 * k, .062 * k; C = arrondi([(-b / 2, 0), (0, -h), (b / 2, 0), (b * .16, .012 * k), (-b * .16, .012 * k)], [.002, .003, .002, .002, .002], 3); o = [plaque([C[::-1] if sum(C[i - 1][0] * C[i][1] - C[i][0] * C[i - 1][1] for i in range(len(C))) < 0 else C], .0016, .0004, "argent_emaille")]; poser(o, (0, 0, .0030))
    cab = lambda x, y, r: [tour(arrondi([(r * 1.22, 0), (r * 1.20, .0014), (r * 1.04, .0016)], .0002, 1), "argent_use", 14, (x, y, .0036)), tour([(r * 1.05, 0), (r * .98, .0014), (r * .72, .0026), (r * .38, .0033), (0, .0035)], "corail", 14, (x, y, .0036))]
    for x, y, r in ((0, -.018 * k, .0062 * k), (-.0165 * k, -.0065 * k, .0034 * k), (.0165 * k, -.0065 * k, .0034 * k), (0, -.040 * k, .0036 * k)):
        o += cab(x, y, r)
    o.append(tube([(x * .97, y * .97, .0040) for x, y in C + C[:1]], .00075, "argent_use", 5, cap=False))
    for i, x in enumerate((-.017, -.0085, 0, .0085, .017)):                    # small pendants
        y = -h * (1 - abs(x * k) / (b / 2)) + .001; o += [tube([(x * k + .0016 * math.cos(a), y - .0018 + .0016 * math.sin(a), .0030) for a in np.linspace(0, 6.283, 9)], .0004, "argent_use", 4, cap=False), tour(arrondi([(0, 0), (.0022, .002), (.0028, .007), (.0010, .0105), (0, .0108)], .0008, 1), "argent_use", 8, (x * k, y - .0140, .0030), (-PI / 2, 0, 0))]
    t = np.linspace(-PI * .5 + .35, PI * 1.5 - .35, 30); o.append(tube([(.0125 * k * math.cos(a), .0225 * k + .0125 * k * math.sin(a), .0030) for a in t], .0014, "argent_use", 7)); o.append(tube([(0, .0355 * k, .0052), (.0010, .010, .0056), (.0030, -.030 * k, .0050), (.0042, -.082 * k, .0030)], [.0016, .0015, .0012, .0004], "argent_use", 7)); return o


@objet((-2.96, 7.82, CH - .004), (-2.70, 8.20, 1.09), (-2.92, 8.46, 1.30), (-2.845, 8.06, .895), (-3.4, 9.0, 1.7), angle=24, expo=.5, fond=COM + ("napperon",))
def coffret_bijoux():
    """Jewel box in cedar, open: the pair of fibulas with their chain, a coral necklace. Nobody took them."""
    w, d, h, e, m = .200, .135, .044, .008, "cedre"; G = dessus_co(.330, .205, -.22, .0004); o = []
    o += [planche(w, e, h, (0, s * (d - e) / 2, h / 2), m, .0010, .0002) for s in (-1, 1)] + [planche(e, d - 2 * e, h, (s * (w - e) / 2, 0, h / 2), m, .0010, .0002) for s in (-1, 1)] + [box((w - .012, d - .012, .004), (0, 0, .0025), m, bev=.0006), box((w - 2 * e - .0006, d - 2 * e - .0006, .0050), (0, 0, .0070), "velours_uni", bev=.0018, seg=2)]
    o += poser(soleil(.0165, .0034, m), M=Tr(0, -d / 2 + .0006, h / 2) @ AXE_Y) + [q for s in (-1, 1) for q in poser(losange(.030, .028, .0032, m), M=Tr(s * .062, -d / 2 + .0006, h / 2) @ AXE_Y)]; P = [Piece("coffret_bijoux", poser(o, M=G), "libre", masse=.6, son="bois", contact=("napperon",))]
    c = [planche(w + .006, d + .006, .010, (0, -(d + .002) / 2 + .0, .0062), m, .0025, .0002), box((w - .022, d - .022, .0030), (0, -d / 2, .0004), "velours_uni", bev=.0010)] + poser(losange(.110, .070, .0040, m), (0, -d / 2, .0110)) + [q for s in (-1, 1) for q in poser(losange(.030, .044, .0030, m), (s * .074, -d / 2, .0110))]
    H = G @ Tr(0, d / 2 + .002, h + .0012); P.append(Piece("coffret_bijoux_couvercle", poser(c, M=H), "ouvrant", tuple(H @ Vector((0, 0, 0))), tuple((H.to_3x3() @ Vector((1, 0, 0))).normalized()), -102, masse=.2, son="bois", montre=1, contact=("coffret_bijoux", "fibules")))
    b = poser(fibule(.86), M=Tr(-.034, .010, .0100) @ Rz(.35)) + poser(fibule(.86), M=Tr(.036, .016, .0104) @ Rz(-.30) ); ch = spline([(-.045, .030, .0125), (-.030, .044, .0120), (.000, .036, .0118), (.018, .046, .0120), (.046, .036, .0125)], 6); L_ = [Vector(p) for p in ch]; s = [0]
    for p, q in zip(L_, L_[1:]):
        s.append(s[-1] + (q - p).length)
    n = int(s[-1] / .0040)
    for i in range(n):                                                         # links, one flat, one upright
        t = (i + .5) / n * s[-1]; k = min(len(L_) - 2, int(np.searchsorted(s, t)) - 1); f = (t - s[k]) / max(1e-6, s[k + 1] - s[k]); p = L_[k].lerp(L_[k + 1], f); dv = (L_[k + 1] - L_[k]).normalized(); nz = Vector((0, 0, 1)) if i % 2 else dv.cross(Vector((0, 0, 1))).normalized(); lat = dv.cross(nz).normalized() if i % 2 else Vector((0, 0, 1)); b.append(tube([p + dv * .0029 * math.cos(a) + lat * .0017 * math.sin(a) for a in np.linspace(0, 2 * PI, 9)], .00052, "argent_use", 4, cap=False))
    P.append(Piece("fibules", poser(b, M=G), "libre", masse=.12, son="métal", note="paire de fibules et leur chaîne", contact=("coffret_bijoux",)))
    r = random.Random(4); q = []; R_ = [(.052 * math.cos(a) * (1 + .10 * math.sin(3 * a)), -.030 + .020 * math.sin(a) * (1 + .2 * math.cos(2 * a)), .0125) for a in np.linspace(0, 2 * PI, 47)[:-1]]
    for i, p in enumerate(R_):                                                 # necklace: coral, silver, every fifth bead a clove-dark one
        a = Vector(R_[(i + 1) % len(R_)]) - Vector(R_[i - 1]); l, e_ = (.0030, .0021) if i % 5 else (.0034, .0030); G2 = Matrix.Translation(Vector(p) + Vector((0, 0, r.uniform(-.0004, .0004)))) @ a.to_track_quat("Z", "Y").to_matrix().to_4x4(); q += poser([tour([(.0005, -l), (e_ * .8, -l * .7), (e_, 0), (e_ * .8, l * .7), (.0005, l)], "corail" if i % 5 else "argent_use", 8)], M=G2)
    P.append(Piece("collier_corail", poser(q, M=G), "libre", masse=.05, son="métal", contact=("coffret_bijoux", "fibules"))); return P


@objet((-2.36, 7.82, CH - .004), (-2.02, 8.24, 1.16), (-2.30, 8.98, 1.26), (-2.185, 8.04, .955), (-3.0, 9.3, 1.9), angle=23, expo=.5, fond=COM + ("napperon",))
def flacons():
    """Jasmine extract, orange-flower water, henna: what the room still smells of."""
    P = []; h = .168; r = .0310; pf = [(0, .003), (r * .7, .003), (r * .86, 0), (r, .005), (r, h * .60), (r * .55, h * .78), (.0115, h * .84), (.0110, h * .955), (.0140, h * .962), (.0140, h), (.0105, h)]; inn = [(.0088, h * .96), (.0088, h * .83), (r * .48, h * .765), (r - .0032, h * .59), (r - .0032, .010), (r * .6, .0065), (0, .0075)]        # long-necked bottle
    b = [tour(arrondi(pf + inn, [0, .001, .002, .004, .014, .014, .006, .001, .001, .001, .0008, .001, .005, .01, .01, .005, .003, 0], 2), "verre_the", 32), tour([(r - .0036, .0710), (r - .0042, .0702), (0, .0700)], "eau_flaque", 28)]
    b += [tour(arrondi([(0, h - .020), (.0082, h - .018), (.0086, h + .001), (.0084, h + .008), (0, h + .008)], .001, 1), "cire_use" if 0 else "ecorce_olivier", 16)]
    def etiquette(cle, r, z0, z1, a0, a1, n=12):
        V, U = [], []
        for j, z in enumerate((z0, z1)):
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n; V.append((r * math.sin(a), -r * math.cos(a), z)); U.append(papier(cle, i / n, j))
        return make("etiquette", V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], "papiers_chambre", True, U)
    b.append(etiquette("fleur", r + .0003, .024, .076, -1.02, 1.02)); P.append(Piece("eau_fleur_oranger", poser(b, M=dessus_co(-.390, .270, .25)), "libre", masse=.4, son="verre", contact=("napperon", "napperon")))
    w, d, h = .040, .022, .064; C = lambda k, z, c=.005: [(x, y, z) for x, y in rrect(w * k, d * k if k > .5 else d * k * 1.6, c, 3)]; q = loft([C(.90, 0), C(1, .002), C(1, h * .80), C(.90, h * .92), C(.42, h, .004)], "verre_the", (True, True), deg=36); g = [q, loft([[(x, y, z) for x, y in rrect(w * .82, d * .70, .003, 3)] for z in (.005, .026)], "huile" if 0 else "cire_use", (True, True), deg=36)]
    g += [tour(arrondi([(.0072, h - .001), (.0078, h + .001), (.0078, h + .007), (.0060, h + .009)], .001, 1), "laiton", 20), tour(arrondi([(.0055, h + .008), (.0068, h + .012), (.0132, h + .018), (.0140, h + .027), (.0090, h + .036), (0, h + .037)], [0, .002, .003, .004, .004, 0], 2), "verre_the", 8)]; et = feuille("jasmin", .027, .036, nu=1, nv=1); g += poser([et], M=Tr(0, -d / 2 - .0004, .028) @ AXE_Y)
    P.append(Piece("parfum_jasmin", poser(g, M=dessus_co(-.300, .205, -.30)), "libre", masse=.15, son="verre", note="bouchon à facettes", contact=("napperon",)))
    P.append(Piece("henne", poser([boite_carton("henne", .060, .082, .028, bords=((.02, .905, .98, .985), (.02, 0, .275, 1)))], M=dessus_co(-.420, .165, .55, .0410) @ Rx(PI / 2) @ Tr(0, 0, -.014)), "libre", masse=.1, son="carton"))
    s = [tour(arrondi([(0, .002), (.022, .002), (.026, 0), (.030, .003), (.044, .016), (.046, .0175), (.0445, .0185), (.028, .0060), (0, .0045)], [0, .001, .001, .003, .003, .0006, .003, .003, 0], 2), "porcelaine", 32), solide(lambda x, y, z: ellips(x, y, z, (0, 0, .006), (.026, .024, .0085)) + .0014 * bruit(x, y, z, 90), (-.030, -.028, .0), (.030, .028, .018), .0024, "semoule_grain", 260, "poudre")]; s[1].data.materials[0] = material("terre_four"); s[1]["mat"] = "terre_four"
    P.append(Piece("henne_coupelle", poser(s, M=dessus_co(-.335, .105, 0)), "libre", masse=.08, son="verre", note="reste de henné en poudre")); return P


@objet((-2.80, 8.05, .62), (-2.30, 8.36, .93), (-2.88, 8.68, 1.20), (-2.58, 8.24, .87), (-3.2, 9.2, 1.8), angle=25, expo=.5, fond=COM + ("napperon", "cuvette", "broc"))
def peigne():
    """Horn comb with hair in it. The hair is black, and far longer than any woman of the house ever had."""
    r = random.Random(61); w, h, e = .150, .046, .0042; o = [solide(lambda x, y, z: np.maximum(np.abs(z) - e / 2 * (1 - .35 * np.clip((y - .010) / .016, 0, 1) ** 2), np.maximum(np.sqrt((x / (w / 2)) ** 4 + ((y - .008) / .0165) ** 2) * .016 - .016, -(y + .002))) - .0004, (-w / 2 - .004, -.006, -.005), (w / 2 + .004, .030, .005), .0016, "os_vieux", 700, "dos")]; n = 34
    for i in range(n + 1):
        if i in (9, 10, 23): continue                                          # broken teeth
        x = (i / n - .5) * (w - .010); l = (.030 - .004 * (2 * i / n - 1) ** 2) * (1 if i not in (24, 11) else .5); k = .0030 if i in (0, n) else .00125; o.append(loft([[(x - k, .001, -.0014), (x + k, .001, -.0014), (x + k, .001, .0014), (x - k, .001, .0014)], [(x - k * .9, -l * .6, -.0011), (x + k * .9, -l * .6, -.0011), (x + k * .9, -l * .6, .0011), (x - k * .9, -l * .6, .0011)], [(x - k * .3, -l, -.0004), (x + k * .3, -l, -.0004), (x + k * .3, -l, .0004), (x - k * .3, -l, .0004)]], "os_vieux", (False, True), deg=50))
    G = dessus_co(.075, .045, .16, .0040); P = [Piece("peigne", poser(o, M=G), "libre", masse=.05, son="os", contact=("napperon",))]; c = []; I = M_CO.inverted()
    for k in range(20):                                                        # hairs: through the teeth, over the edge of the marble, hanging
        p0 = I @ (G @ Vector((r.uniform(-.055, .055), r.uniform(-.016, -.004), .0022))); x = p0.x; dx = r.uniform(-.05, .05); L = r.uniform(.10, .235); s1, s2 = r.uniform(.001, .006), r.uniform(0, 6)
        pt = [(x + r.uniform(-.02, .02), p0.y + .030, CH + .0030), (x, p0.y + .010, CH + .0060), tuple(p0), (x + dx * .3, p0.y * .45 - .002, CH + .0030), (x + dx * .6, -.008, CH + .0030), (x + dx * .72, -.0215, CH - .004)] + [(x + dx * (.75 + .25 * t) + s1 * math.sin(t * 5 + s2), -.0275 - .012 * t * abs(math.sin(k)), CH - .010 - L * t) for t in (.15, .4, .7, 1.0)]; c.append(tube(spline(pt, 3), .00042, "noir_use", 3))
    P.append(Piece("cheveux_peigne", poser(c, M=M_CO), son="", note="cheveux noirs, trop longs : tombent devant le tiroir", contact=COM + ("peigne", "napperon"))); return P


@objet((-2.86, 7.82, CH - .004), (-2.62, 8.02, 1.10), (-2.82, 8.55, 1.12), (-2.735, 7.88, .965), (-3.2, 8.9, 1.7), angle=20, expo=.5, fond=COM + ("napperon", "coffret_bijoux", "coffret_bijoux_couvercle"))
def photo_datee():
    """Small print leaning on the marble upstand: two veiled women. On the back a date, thirty years ago to the day."""
    w, h, e = .088, .126, .0005; f = lambda y: .0020 * math.sin((y / h + .5) * PI); n = 8; V, U, F_ = [], [], []
    for s, (u0, u1) in ((1, (0, .5)), (-1, (1.0, .5))):
        for j in range(n + 1):
            y = (j / n - .5) * h
            for i in (0, 1):
                V.append(((i - .5) * w, y, f(y) + s * e / 2)); U.append((u0 + (u1 - u0) * i, j / n))
        k = 0 if s > 0 else 2 * (n + 1); F_ += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2)[::s] for j in range(n)]
    o = make("tirage", V, F_, "tirage_date", True, U); return [Piece("photo_datee", poser([lisser(o, 40)], M=dessus_co(.212, .4060, .05, .0621) @ Rx(PI / 2 - .20)), "libre", masse=.01, son="papier", note="objet à trouver : à retourner, la date est au dos (21 nov. 1959)")]


@objet((-3.64, 7.79, 1.46), (-3.50, 7.86, 1.76), (-3.40, 8.42, 1.72), (-3.57, 7.82, 1.625), (-3.0, 8.9, 2.1), angle=22, expo=.5, fond=("chambre_mur_salon",))
def cle_moulin():
    """Key of the mill, big, plain, forged; an olive-wood tag with the sign of the wheel. It hangs on a nail that is bare when you look straight at it."""
    def f(x, y, z):
        r = np.hypot(x * 1.0, (y + .024) * .92); d = np.sqrt((r - .0205) ** 2 + z ** 2 * 1.3) - .0042; d = sunion(d, np.maximum(np.hypot(x, z) - .0052 - .0016 * np.exp(-((y + .054) / .003) ** 2) - .0012 * np.exp(-((y + .061) / .002) ** 2), np.maximum(y + .044, -(y + .182))), .002)
        p = np.maximum(np.maximum(np.abs(x - .0165) - .0165, np.abs(y + .164) - .0150), np.abs(z) - .0026); p = np.maximum(p, -np.maximum(np.abs(x - .0245) - .0040, np.abs(y + .164) - .0022)); p = np.maximum(p, -np.maximum(np.abs(x - .036) - .0070, np.abs(y + .1555) - .0021)); p = np.maximum(p, -np.maximum(np.abs(x - .0150) - .0018, np.abs(y + .1790) - .0052)); return sunion(d, p, .001) + .00035 * bruit(x, y, z, 190)
    o = [solide(f, (-.030, -.186, -.008), (.036, .004, .008), .0011, "fer_rouille", 2600, "cle")]; l = spline([(-.004, -.046, .003), (-.016, -.052, .006), (-.020, -.066, .008), (-.0195, -.078, .0085)], 4); o += [tube(l, .0011, "laine_rouge", 5), tube([(p[0] + .0035 * (1 + math.sin(i)), p[1] + .001, p[2] - .0015) for i, p in enumerate(l)], .0011, "laine_rouge", 5)]
    C = rrect(.030, .052, .010, 4); t = [plaque([C, [(.0024 * math.cos(a), .019 + .0024 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)[:-1]][::-1]], .0060, .0010, "ecorce_olivier" if 0 else "bois_vieux")]; t += [tube([(.0085 * math.cos(a), -.006 + .0085 * math.sin(a), .0031) for a in np.linspace(0, 2 * PI, 21)], .0006, "noir_use", 4, cap=False)] + [tube([(.0085 * math.cos(a), -.006 + .0085 * math.sin(a), .0031), (-.0085 * math.cos(a), -.006 - .0085 * math.sin(a), .0031)], .0005, "noir_use", 4) for a in (0, PI / 3, 2 * PI / 3)]; o += poser(t, (-.0190, -.0965, .0085), .10)
    G = N_SAL @ Tr(2.42, 1.7205, .0102) @ Rz(-.035) @ Tr(0, .0010, 0); return [Piece("cle_moulin", poser(o, M=G), "rechange", tuple(G @ Vector((0, 0, 0))), masse=.35, son="fer", note="clé du moulin, à prendre (devient libre une fois prise) ; n'existe d'abord que dans le miroir : le clou est nu quand on le regarde en face", contact=("chambre_mur_salon",))]


if __name__ == "__main__":
    principal()
