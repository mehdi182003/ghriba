"""The wardrobe with the covered mirror and what it holds; the chest of drawers and what stands on it. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_armoire.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_lit import *
from objets_salon import soleil, losange

lieu("chambre")
AX, AY = -4.10, 10.300                                         # wardrobe: middle, front of the side doors
AW, AD, AH = 1.46, .535, 2.02                                  # width, depth, height under the pediment
M_AR = Tr(AX, AY, -.0012)                                           # X right, Y towards the wall, Z up
CB = .300                                                      # half width of the middle bay
AV = .028                                                      # how far it stands out
Z0, ZD, ZT = .105, .335, 1.895                                 # carcass: underside, bottom of the doors, top of the doors
ARM = ("armoire", "armoire_porte_g", "armoire_porte_c", "armoire_porte_d", "armoire_tiroir", "armoire_double_fond", "glace_armoire")
FOND_B = ("lit_fer", "sommier", "matelas", "drap_lit", "traversin", "oreiller", "couverture_lit")


def corniche(w, d, av, prof_, mat):
    """Moulding run round the front and the sides, stepping out with the middle bay. prof_: [(out, z)]. Open at the back."""
    P = [(-w / 2, d), (-w / 2, 0), (-CB - .012, 0), (-CB - .012, -av), (CB + .012, -av), (CB + .012, 0), (w / 2, 0), (w / 2, d)]; n = len(P); N = []
    for i, p in enumerate(P):                                                  # mitred offset directions
        a = Vector(P[i]) - Vector(P[i - 1]) if i else None; b = Vector(P[i + 1]) - Vector(P[i]) if i < n - 1 else None; f = lambda t: Vector((t.y, -t.x)).normalized(); na, nb = f(a) if a else None, f(b) if b else None
        if na is None or nb is None:
            N.append(na or nb)
        else:
            m = (na + nb).normalized(); N.append(m / m.dot(na))
    q = []; T = SIZE[mat]
    for i in range(n - 1):                                                     # one run per side, so that the grain follows it
        V, U = [], []; a, b = Vector(P[i]), Vector(P[i + 1]); l = (b - a).length; s = 0; pr = None
        for e, z in prof_:
            s += math.dist(pr, (e, z)) if pr else 0; pr = (e, z)
            for k, (p, m) in enumerate(((a, N[i]), (b, N[i + 1]))):
                v = p + m * e; V.append((v.x, v.y, z)); U.append((s / T + i * .13, k * l / T))
        k = len(prof_); o = make("corniche", V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(k - 1)], mat, True, U); d_ = N[i] + N[i + 1]
        if sum(f.normal.dot(Vector((d_.x, d_.y, .2))) * f.area for f in o.data.polygons) < 0:
            o.data.flip_normals()
        q.append(lisser(o, 32))
    return q


def porte_glace(w, h, m, ep):
    """Middle door: moulded frame with an arched head, holding a bevelled mirror. Lies in XY, face +Z, back at z = 0. Returns (door, mirror)."""
    mo = .056; iw, ih = w - 2 * mo, h - 2 * mo; fl = .070; n = 22; arc = [(-iw / 2 + iw * i / n, ih / 2 - fl + fl * math.sin(PI * i / n) ** .8) for i in range(n + 1)]; trou = [(-iw / 2, -ih / 2), (iw / 2, -ih / 2)] + arc[::-1]
    o = [plaque([rrect(w, h, .003, 2), trou], ep, .0016, m)]; poser(o, (0, 0, ep / 2)); C = [Vector((x, y, 0)) for x, y in trou]; c = Vector((0, 0, 0)); A = []
    for e, z in ((-.0004, ep - .001), (-.003, ep + .0062), (-.008, ep + .0085), (-.0125, ep + .0060), (-.0150, ep + .0015), (-.0205, ep - .0020), (-.0225, ep - .0085)):        # moulding round the glass
        A.append([(p.x - math.copysign(min(abs(p.x), -e), p.x) if abs(p.x) > iw / 2 - .03 or p.y > -ih / 2 + .001 else p.x, 0, 0) for p in C])
    k = len(C); N = []
    for i in range(k):
        a, b = (C[i] - C[i - 1]).normalized(), (C[(i + 1) % k] - C[i]).normalized(); na, nb = Vector((-a.y, a.x, 0)), Vector((-b.y, b.x, 0)); q = (na + nb).normalized(); N.append(q / max(.45, q.dot(na)))
    A = [[tuple(C[i] + N[i] * -e + Vector((0, 0, z))) for i in range(k)] for e, z in ((.0010, ep - .001), (-.0025, ep + .0062), (-.0075, ep + .0085), (-.0120, ep + .0060), (-.0145, ep + .0015), (-.0200, ep - .0020), (-.0220, ep - .0085))]
    f = loft(A, m, deg=28); o.append(f); zg = ep - .0085; B = [[tuple(C[i] + N[i] * e + Vector((0, 0, z))) for i in range(k)] for e, z in ((.0195, zg - .0022), (.0390, zg + .0004))]; T = SIZE["glace_armoire"]
    g = make("glace", [p for a in B for p in a], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k, 2 * k))], "glace_armoire", False, [(p[0] / T + .5, p[1] / T + .5) for a in B for p in a])
    if sum(p.normal.z * p.area for p in g.data.polygons) < 0:
        g.data.flip_normals()
    o.append(box((iw + .02, ih + .02, .004), (0, 0, .004), "bois_blanc", bev=0)); return o, [g]


@objet((AX - AW / 2 - .06, AY - .11, 0), (AX + AW / 2 + .06, HY1 + .005, 2.36), (-2.75, 8.05, 1.35), (-4.06, 10.45, 1.13), (-3.0, 8.4, 2.3), haut=True, expo=.6, angle=52)
def armoire():
    """Three-door wardrobe in figured walnut, bought for a wedding: mirror in the middle, carved suns on the sides, one drawer, a floor board that lifts."""
    m, b = "noyer_verni", "bois_blanc"; o = []; W, D, H_ = AW, AD, AH; P = []; y0 = .020; hs = (ZT - ZD)
    for s in (-1, 1):                                                          # sides, corner posts, inner uprights
        x = s * (W / 2 - .020); o.append(box((.040, .044, H_ - Z0), (x, y0 + .022, (H_ + Z0) / 2), m, bev=.004)); o.append(box((.034, .040, H_ - Z0), (s * (W / 2 - .017), D - .020, (H_ + Z0) / 2), m, bev=.003))
        for z, h in ((Z0 + .060, .120), (1.10, .080), (H_ - .050, .100)):
            o.append(planche(.022, D - .100, h, (s * (W / 2 - .016), D / 2 + .012, z), m))
        for a, c in ((Z0 + .120, 1.06), (1.14, H_ - .100)):
            o += poser([panneau(D - .104, c - a + .004, .010, m, .030)], M=Tr(s * (W / 2 - .016), D / 2 + .012, (a + c) / 2) @ Rz(s * PI / 2) @ AXE_Y)
        o.append(planche(.0040, D - .070, H_ - Z0 - .05, (s * (W / 2 - .034), D / 2 + .012, (H_ + Z0) / 2), b, .0002, 0)); x = s * (CB + .015); o.append(box((.034, .040 + AV, ZT - Z0 + .06), (x, y0 + .020 - AV / 2, (ZT + Z0 + .06) / 2), m, bev=.004))
        for k in (-1, 0, 1):                                                   # flutes, capital, base of the uprights
            o.append(box((.0036, .0026, .92), (x + k * .0085, y0 - AV - .0004, 1.12), m, bev=.0010))
        o += poser(losange(.026, .050, .009, m), M=Tr(x, y0 - AV - .0016, 1.66) @ AXE_Y) + poser(losange(.026, .050, .009, m), M=Tr(x, y0 - AV - .0016, .565) @ AXE_Y)
        o.append(planche(.016, D - .055, ZT - Z0 - .02, (s * (CB + .015), D / 2 + .020, (ZT + Z0) / 2), b, .0008, .0004) if s < 0 else planche(.016, .10, ZT - Z0 - .02, (s * (CB + .015), D - .065, (ZT + Z0) / 2), b, .0008, .0004))
        for y, ay in ((y0 + .030, 1), (D - .045, -1)):                         # bracket feet
            C = [(0, 0), (.030, 0), (.034, .030), (.052, .060), (.105, .082), (.118, Z0), (0, Z0)]; q = plaque([[(p[0], p[1]) for p in C]], .024, .003, m); poser([q], M=Matrix(((-s, 0, 0, s * W / 2), (0, 0, (1 if s < 0 else -1) * -1.0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) if 0 else Tr(s * W / 2, y0 + .012 if ay > 0 else D - .014, 0) @ (Rx(PI / 2) if s < 0 else Rz(PI) @ Rx(PI / 2))); o.append(q)
    zp = Z0 + .008; o += [box((2 * CB + .060, .034, .040), (0, y0 - AV + .018, Z0 + .020), m, bev=.003)] + [box((W / 2 - CB - .060, .034, .190), (s * (W / 2 + CB) / 2, y0 + .018, ZD - .095 - .004), m, bev=.003) for s in (-1, 1)] + [box((W / 2 - CB - .060, .034, .040), (s * (W / 2 + CB) / 2, y0 + .018, Z0 + .020), m, bev=.003) for s in (-1, 1)]
    o += [planche(W - .080, D - .060, .014, (0, D / 2 + .014, Z0 + .012), b), box((2 * CB - .004, .034, .018), (0, y0 - AV + .018, ZD - .013), m, bev=.0018), planche(W / 2 - CB - .055, D - .062, .014, (-(W / 2 + CB) / 2 + .006, D / 2 + .016, ZD - .012), b), box((2 * CB - .004, .034, .030), (0, y0 - AV + .018, ZT + .015), m, bev=.002)] + [box((W / 2 - CB - .060, .034, .030), (s * (W / 2 + CB) / 2, y0 + .018, ZT + .015), m, bev=.002) for s in (-1, 1)]
    o += [planche(.018, D - .062, .024, (x, D / 2 + .016, ZD - .032), b, .0006, .0002) for x in (-CB + .010, CB - .012, W / 2 - .050)]              # ledgers of the lifting floor
    o.append(planche(W - .060, D - .040, .014, (0, D / 2 + .012, H_ - .012), b))                                                                  # roof
    for i in range(7):                                                         # back boards
        o.append(planche((W - .050) / 7 - .003, .007, H_ - Z0 - .020, ((i - 3) * (W - .050) / 7, D - .010, (H_ + Z0) / 2), b, .0008, .0006))
    pr = arrondi([(0, ZT + .028), (.004, ZT + .030), (.006, ZT + .040), (.016, ZT + .052), (.018, ZT + .066), (.034, ZT + .078), (.050, ZT + .100), (.054, ZT + .112), (.054, ZT + .125), (.040, ZT + .1262), (0, ZT + .1262)], [0, .001, .003, .003, .002, .008, .004, .003, .002, 0, 0], 3); o += poser(corniche(W, D, AV, pr, m), (0, y0, 0)); o.append(box((W + .06, D - .02, .003), (0, D / 2 + .012, ZT + .1240), "noyer_use", bev=0))
    ba = arrondi([(0, ZD + .002), (.008, ZD - .002), (.010, ZD - .010), (.003, ZD - .017), (0, ZD - .018)], [0, .002, .003, .002, 0], 2); o += poser(corniche(W, .04, AV, ba, m), (0, y0, 0))
    zf = ZT + .124; n = 40; hp = .200; f = lambda t: .046 + (hp - .046) * (math.sin(PI * t) ** 1.7) + .018 * math.sin(3 * PI * t) ** 2 * (1 - abs(2 * t - 1)); L = CB + .10; C = [(-L + 2 * L * i / n, f(i / n)) for i in range(n + 1)] + [(L, 0), (-L, 0)]; q = plaque([C[::-1]], .024, .003, m); o += poser([q], M=Tr(0, y0 - AV + .004, zf) @ AXE_Y)       # pediment
    o += poser(soleil(.062, .010, m), M=Tr(0, y0 - AV - .008, zf + .098) @ AXE_Y); r_ = [(-L + 2 * L * i / n, f(i / n) - .003) for i in range(n + 1)]; o.append(tube([(x, y0 - AV - .008, zf + z) for x, z in r_], .0065, m, 8, flat=1.3))
    for s in (-1, 1):                                                          # scrolls beside the sun
        o.append(tube([(s * (.092 + .078 * t + .020 * (1 - .75 * t) * math.cos(1.2 + t * 8.5)), y0 - AV - .010, zf + .060 - .018 * t + .024 * (1 - .75 * t) * math.sin(1.2 + t * 8.5)) for t in np.linspace(0, 1, 34)], [.0052] * 28 + [.0060, .0070, .0078, .0082, .0070, .0044], m, 7, flat=1.2))
    o += [tube([(CB + .025, D * .54, 1.780), (W / 2 - .036, D * .54, 1.780)], .0125, "laiton", 14), tube([(-CB - .005, D * .54, 1.780), (CB + .040, D * .54, 1.780)], .0125, "laiton", 14)]
    for z in (.62, .92, 1.22, 1.52):                                           # shelves of the left side
        o += [planche(W / 2 - CB - .055, D - .075, .013, (-(W / 2 + CB) / 2 + .006, D / 2 + .022, z), b, .0010, .0005), planche(.012, D - .09, .022, (-W / 2 + .043, D / 2 + .02, z - .018), b, .0006, .0002), planche(.012, D - .09, .022, (-CB - .029, D / 2 + .02, z - .018), b, .0006, .0002)]
    P.append(Piece("armoire", o, masse=96, son="bois creux", note="penderie à droite et au milieu, étagères à gauche, tiroir en bas ; un plancher se soulève sous les robes"))
    ep = .022
    for n, c, w, yf, g in (("g", -(W / 2 + CB) / 2 - .0040, W / 2 - CB - .072 + .0, y0, -1), ("d", (W / 2 + CB) / 2 + .0040 - .0080, W / 2 - CB - .072, y0, 1), ("c", 0, 2 * CB - .004 - .0, y0 - AV, -1)):
        c = {"g": -(W / 2 - .040 + CB + .032) / 2, "d": (W / 2 - .040 + CB + .032) / 2, "c": 0}[n]; w = {"c": 2 * (CB - .002) - .004}.get(n, W / 2 - .040 - CB - .032 - .004); z0, z1 = ZD + .003, ZT - .003; h, zc = z1 - z0, (z0 + z1) / 2; T_ = Tr(c, yf + ep - .001, zc) @ AXE_Y; hx, hy = c + g * (w / 2 + .0012), yf - .0040
        if n == "c":
            d, gl = porte_glace(w, h, m, ep); poser(d, M=T_); poser(gl, M=T_)
        else:
            d = []; mo = .058
            for s in (-1, 1):
                d.append(box((mo, h, ep), (s * (w - mo) / 2, 0, ep / 2), m, bev=.0018, wob=.0004))
            zs = [-h / 2, -h / 2 + .075, -.300, -.235, h / 2 - .075, h / 2]
            for a, e in ((zs[0], zs[1]), (zs[2], zs[3]), (zs[4], zs[5])):
                d.append(box((w - 2 * mo + .0004, e - a, ep - .0004), (0, (a + e) / 2, ep / 2), m, bev=.0012, wob=.0003))
            for a, e in ((zs[1], zs[2]), (zs[3], zs[4])):
                q = cadre(w - 2 * mo, e - a, [(x, z) for x, z in arrondi([(.0006, ep - .0004), (-.0020, ep + .0034), (-.0080, ep + .0034), (-.0105, ep - .0015), (-.0135, ep - .0020), (-.0165, ep - .0080), (-.0165, ep - .013)], [0, .0012, .002, .0015, .001, .003, 0], 2)][::-1], m); d += poser(q, (0, (a + e) / 2, 0)); k = panneau(w - 2 * mo - .026, e - a - .026, .010, m, .020); d += poser([k], (0, (a + e) / 2, ep - .013))
            d += poser(soleil(.052, .0075, m), M=Tr(0, .34, ep - .0052)) + poser(losange(.058, .170, .013, m), M=Tr(0, .02, ep - .0052)) + poser(losange(.052, .096, .012, m), M=Tr(0, (zs[1] + zs[2]) / 2, ep - .0052)); poser(d, M=T_)
        for z in (zc - h / 2 + .16, zc, zc + h / 2 - .16):
            fx, mv = charniere_fiche(.066, .0048); P[0].objs += poser(fx, (hx, hy, z)); d += poser(mv, (hx, hy, z)); d.append(box((.0080, .0024, .020), (hx - g * .0048, yf + .0002, z), "laiton", bev=.0005))
        kx = c - g * (w / 2 - .029); d += poser(entree_cle(.050), M=Tr(kx, yf - .0012, 1.06) @ AXE_Y); con = ("armoire", "armoire_tiroir", "armoire_porte_c", "glace_armoire")
        if n == "c":
            k = [tour(arrondi([(0, -.004), (.0028, -.004), (.0028, .020), (.0044, .022), (.0044, .025), (0, .026)], .0008, 1), "laiton", 10)]; t = np.linspace(0, 2 * PI, 25); k.append(tube([(.0092 * math.cos(a), 0, .0350 + .0100 * math.sin(a)) for a in t], .0019, "laiton", 7, cap=False)); d += poser(k, M=Tr(kx, yf - .0020, 1.0635) @ AXE_Y)
        cr = {"g": -105, "c": -100, "d": 105}[n]; axe = tuple(M_AR @ Vector((hx, hy, zc)))
        P.append(Piece("armoire_porte_" + n, poser(d, M=M_AR), "ouvrant", axe, (0, 0, 1), cr, masse=(16 if n == "c" else 7), son="bois", note={"c": "porte à glace, clé sur la serrure", "g": "devant les étagères", "d": "devant la penderie"}[n], montre=0, contact=con))
        if n == "c":
            P.append(Piece("glace_armoire", poser(gl, M=M_AR), "ouvrant", axe, (0, 0, 1), cr, masse=4, son="verre", note="solidaire de armoire_porte_c ; pièce à part pour y brancher le vrai reflet (Planar Reflection ou seconde pièce)", contact=con))
    P[0].objs = [q for q in P[0].objs]; poser(P[0].objs, M=M_AR); w, h = 2 * CB - .008, ZD - .024 - (Z0 + .042)
    P.append(Piece("armoire_tiroir", poser(poser(tiroir(w, h, D - .040 + AV, m), (0, y0 - AV - .006, Z0 + .044)) + poser(bouton(.0125, .026), M=Tr(-.17, y0 - AV - .005, Z0 + .044 + h / 2) @ AXE_Y) + poser(bouton(.0125, .026), M=Tr(.17, y0 - AV - .005, Z0 + .044 + h / 2) @ AXE_Y), M=M_AR), "ouvrant", tuple(M_AR @ Vector((0, y0 - AV - .006, Z0 + .044 + h / 2))), (0, -1, 0), .36, False, 4, "bois", "grand tiroir du bas", montre=0, contact=("armoire",)))
    x0, x1 = -CB + .001, W / 2 - .040; q = [planche(x1 - x0 - .004, D - .070, .013, ((x0 + x1) / 2, D / 2 + .018, ZD - .0125), b, .0010, .0003), tour([(.0090, 0), (.0120, .0004), (.0120, -.0060), (.0090, -.0060)], "noir", 16, (x1 - .06, D - .10, ZD - .0050))]
    P.append(Piece("armoire_double_fond", poser(q, M=M_AR), "ouvrant", tuple(M_AR @ Vector(((x0 + x1) / 2, D - .022, ZD - .012))), (1, 0, 0), -62, masse=2.4, son="bois", note="plancher de la penderie : se soulève par le trou du fond, 19 cm de cache dessous à droite du tiroir", contact=("armoire", "armoire_tiroir"))); return P


# ------------------------------------------------------------------ the sheet over the mirror
def corps_armoire():
    """Plain volumes of the wardrobe for the cloth to fall on: bays, cornice, pediment, key."""
    f = lambda t: .046 + .154 * (math.sin(PI * t) ** 1.7) + .018 * math.sin(3 * PI * t) ** 2 * (1 - abs(2 * t - 1)); L = CB + .10; C = [(-L, 0), (L, 0)] + [(L - 2 * L * i / 24, f(1 - i / 24)) for i in range(25)]; zf = ZT + .124
    o = [box((AW, AD - .02, zf - .10), (0, AD / 2 + .01, (zf + .10) / 2), "noir", bev=0), box((2 * CB + .02, .08, zf - .10), (0, .020 - AV + .040, (zf + .10) / 2), "noir", bev=0), box((AW + .108, AD + .03, .030), (0, AD / 2 - .020, zf - .015), "noir", bev=.004), box((2 * CB + .13, .12, .030), (0, .020 - AV - .054 + .060, zf - .015), "noir", bev=.004)]
    o += poser([plaque([C], .046, .008, "noir")], M=Tr(0, .004, zf - .002) @ AXE_Y) + [tour([(0, -.02), (.016, -.012), (.018, 0), (.010, .016), (0, .018)], "noir", 12, (.265, -.030, 1.055))]
    return poser(o, M=M_AR)


def toile(nom, P, mat, uv, trous=()):
    """Grid of points (rows of columns) to a cloth mesh; returns (object, columns)."""
    nv, nu = len(P), len(P[0]); return make(nom, [tuple(q) for l in P for q in l], [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], mat, True, [uv(j, i) for j in range(nv) for i in range(nu)]), nu


@objet((AX - .74, AY - .34, .10), (AX + .74, AY + .42, 2.34), (-2.75, 8.05, 1.35), (-4.06, 10.40, 1.13), (-3.0, 8.4, 2.3), haut=True, expo=.4, angle=52, fond=ARM)
def drap_glace():
    """Bed sheet thrown over the top of the wardrobe so that the mirror sees nothing. In a house of mourning the mirrors are covered; this one was covered long before."""
    W, T = 1.20, SIZE["drap_lave"]; c = corps_armoire(); pas = .0205; nv, nu = int(2.06 / pas), int(W / pas); zf = ZT + .124; L = CB + .10; P = [[None] * nu for _ in range(nv)]; f = lambda t: .046 + .154 * (math.sin(PI * t) ** 1.7) + .018 * math.sin(3 * PI * t) ** 2 * (1 - abs(2 * t - 1)); crete = []
    for i in range(nu):                                                        # laid over the pediment as somebody lays a sheet: flat, each thread following the wood
        x = (i / (nu - 1) - .5) * W + .015; X = abs(x) / L; H = zf + .014 + (f((x + L) / (2 * L)) if X < 1 else .046 * max(0, 1 - (X - 1) / .16)); prof = arrondi([(.33, zf + .012), (.075, zf + .013), (.040, H), (-.028, H + .002), (-.098, zf + .012), (-.106, zf - .03), (-.106, .05)], .02, 3); S = np.r_[0, np.cumsum([math.dist(prof[k], prof[k + 1]) for k in range(len(prof) - 1)])]; pr = np.array(prof); crete.append(S[int(np.argmax(pr[:, 1] + (pr[:, 0] < .0) * 1e-4))])
        ourlet = .235 + .022 * math.sin(x * 3.1 + .6) + .012 * math.sin(x * 9); s0 = S[int(np.argmin(np.abs(pr[:, 1] - (zf - .05))))] + (zf - .05 - ourlet) - (nv - 1) * pas; crete[-1] -= s0       # level hem: the spare length lies behind the pediment
        for j in range(nv):
            s = max(0, s0 + j * pas); y, z = np.interp(s, S, pr[:, 0]), np.interp(s, S, pr[:, 1]); t = min(1, max(0, (s - .62) / 1.0)); ond = t * (.016 * (1 + math.sin(x * 24 + 1.3 * math.sin(s * 1.6))) + .012 * (1 + math.sin(x * 41 + 2 + s * .8))) + .016 * t * abs(noise.noise(Vector((x * 3, s * 1.5, 4)))); P[j][i] = M_AR @ Vector((x * (1 - .05 * t), y - ond, z + .030 * t * noise.noise(Vector((x * 2, 1, 7)))))
    o, k = toile("drap", P, "drap_lave", lambda j, i: (i * pas / T + .1, -j * pas / T)); o = tissu(o, c, lambda q: q // k * pas < crete[q % k] + .012, 40, masse=.40, pli=.45, amorti=2.4, tris=6000, ep=.0016, auto=False, raide=22)
    for q in c:
        bpy.data.objects.remove(q)
    return [Piece("drap_glace", [o], "libre", masse=1.0, son="tissu", note="voile la glace ; à tirer (fait place à drap_tombe) ; tant qu'il est là, les trois portes restent fermées", contact=ARM)]


@objet((AX - .95, AY - 1.25, -.01), (AX + .95, AY - .02, .55), (-2.90, 8.05, 1.35), (-4.08, 9.88, .16), (-3.0, 8.4, 2.3), haut=True, expo=.4, angle=46, fond=ARM)
def drap_tombe():
    """The same sheet on the floor, once somebody has pulled it."""
    W, T = 1.12, SIZE["drap_lave"]; pas = .0230; nv, nu = int(2.45 / pas), int(W / pas); P = []; sol_ = box((5, 3, .1), (AX, AY - .9, -.050), "noir", bev=0)
    for j in range(nv):                                                        # hangs bunched, leaning out, then let go
        s = j * pas; P.append([])
        for i in range(nu):
            x = (i / (nu - 1) - .5) * W; P[-1].append(M_AR @ Vector((x * (.52 + .22 * math.sin(s * 2.4 + 1)) + .13 * math.sin(s * 3.1), -.44 - .16 * math.sin(s * 1.7) - .07 * math.sin(s * 6.0 + 1 + x * 2) + .085 * math.sin(x * 19 + s * 1.5) + .040 * math.sin(x * 37 + s * 4) + .09 * noise.noise(Vector((x * 4, s * 3, 9))), .03 + (nv - 1 - j) * pas * .80 + .10 * noise.noise(Vector((x * 3, s * 2, 4))) + .10)))
    bat = box((AW + .1, .3, 2.4), (AX, AY + .10, 1.2), "noir", bev=0); o, k = toile("drap", P, "drap_lave", lambda j, i: (i * pas / T + .1, -j * pas / T)); o = tissu(o, [sol_, bat], lambda q: False, 62, masse=.45, pli=.35, amorti=1.2, tris=7500, ep=.0016, auto=True, raide=20)
    for q in (sol_, bat):
        bpy.data.objects.remove(q)
    return [Piece("drap_tombe", [o], "rechange", masse=1.0, son="tissu", note="drap_glace une fois tiré, en tas devant l'armoire")]


@objet((AX - .30, AY - .06, .80), (AX + .30, AY + .02, 1.62), (-3.55, 8.95, 1.40), (AX, AY, 1.20), (-3.0, 8.6, 2.2), angle=34, expo=.8, fond=("armoire", "armoire_porte_g", "armoire_porte_d", "armoire_tiroir", "armoire_porte_c", "glace_armoire"))
def mains_glace():
    """Prints of two hands on the mirror, made from the inside."""
    e = .260; y = .020 - AV - .0128 - .0008; V = [M_AR @ Vector(p) for p in ((-e * .92, y, 1.20 - e), (e * .92, y, 1.20 - e), (e * .92, y, 1.20 + e), (-e * .92, y, 1.20 + e))]
    return [Piece("mains_glace", [make("mains", V, [(0, 1, 2, 3)], "mains_glace", False, [(.04, 0), (.96, 0), (.96, 1), (.04, 1)])], "rechange", note="buée de deux mains sur la glace, côté reflet ; à montrer après la chute du drap ; solidaire de armoire_porte_c", contact=ARM)]


# ------------------------------------------------------------------ what hangs in it
def cintre(l=.335):
    """Wooden coat hanger in the XZ plane, hook centred above the origin (rod at z = 0)."""
    A = []; n = 10
    for i in range(n + 1):
        t = i / n * 2 - 1; z = -.075 - .055 * abs(t) ** 1.6; h = .013 - .003 * abs(t); w = .0062 + .0035 * abs(t); A.append([(t * l / 2, w * math.cos(a), z + h * math.sin(a)) for a in np.linspace(0, 2 * PI, 9)[:-1]])
    return [loft(A, "bois_vieux", (True, True), deg=50), tube(spline([(0, 0, -.066), (0, 0, -.036), (.010, 0, -.022), (.017, 0, -.003), (.010, 0, .0150), (-.004, 0, .0168), (-.0155, 0, .008), (-.0165, 0, -.004)], 2), .0017, "fer_rouille", 5)]


def robe_pendue(L, mat, graine, manche=.46, ampleur=1.0, pose=0.0, gal=True):
    """Dress on its hanger, squeezed among others: XZ plane is the plane of the hanger, Y its thickness. Folds deepen towards the hem."""
    r = random.Random(graine); T = SIZE[mat]; nt, nh = 58, 16; V, U = [], []; f1, f2, f3 = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)
    for j in range(nh + 1):
        q = j / nh; h = q ** 1.15 * L; ep_ = min(1, h / .10); a = (.060 + .140 * math.sin(ep_ * PI / 2) ** .8) if h < .10 else .200 + .030 * ampleur * smooth_(np.float64(h), .35, L) - .012 * math.exp(-((h - .42) / .12) ** 2); b = .010 + .024 * ep_ + .030 * ampleur * float(smooth_(np.float64(h), .15, L)); k = float(smooth_(np.float64(h), .22, .85))
        for i in range(nt):
            t = 2 * PI * i / nt; pli = k * (.36 * math.sin(t * 9 + f1 + .9 * math.sin(h * 3 + f2)) + .22 * math.sin(t * 16 + f3 + h * 1.7)); x = math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * a * (1 + .10 * pli); y = math.sin(t) * b * (1 + pli) + .012 * k * math.sin(h * 3.1 + f1) + .010 * noise.noise(Vector((x * 6, h * 4, graine))) * ep_
            z = -.062 - .052 * (abs(x) / .20) ** 1.5 * (1 if h < .10 else .6 * max(0, 1 - (h - .10) / .25)) - h - (.030 * max(0, 1 - (x / .062) ** 2) if j < 2 and math.sin(t) < 0 else 0) + .010 * k * math.sin(t * 3 + f2); V.append((x * .84, y, z)); U.append((i / nt * 1.5 / T, (L - h) / T + pose))
    F_ = [(j * nt + i, (j + 1) * nt + i, (j + 1) * nt + (i + 1) % nt, j * nt + (i + 1) % nt) for j in range(nh) for i in range(nt)]; from maconnerie import maille
    o = maille("robe", V, F_, [mat], [0] * len(F_), [[(U[q][0] + (1.5 / T if q % nt == 0 and k % nt == nt - 1 else 0), U[q][1]) for q in f] for k, f in enumerate(F_)])
    if sum((p.center - Vector((0, 0, p.center.z))).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .0018, -1; apply(o); D = [lisser(o, 80)]
    if gal:                                                                    # braid at the neck
        c = [(V[i][0], V[i][1], V[i][2] + .001) for i in range(nt)]; D.append(tube(c + [c[0]], .0030, "laine_rouge", 5, cap=False))
    for sx in (-1, 1):                                                         # sleeves
        if not manche: continue
        S = []; nn = 18; w = r.uniform(-.010, .010)
        for j in range(8):
            q = j / 7; h = q * manche; a, b = .021 + .026 * q ** .7, .014 + .024 * q ** .8; e = Vector((sx * (.156 + .022 * min(1, q * 5) + .004 * q), w + .010 * math.sin(q * 4 + f1), -.118 - h))
            S.append([tuple(e + Vector((math.cos(t) * a * (1 + .12 * q * math.sin(t * 5 + f2)), math.sin(t) * b * (1 + .42 * min(1, q * 2) * math.sin(t * 6 + f3 + q * 2)), -sx * math.cos(t) * .022 * max(0, 1 - q * 4)))) for t in np.linspace(0, 2 * PI, nn + 1)[:-1]])
        q_ = loft(S, mat, deg=80); lay = q_.data.uv_layers.active.data
        for p in q_.data.polygons:                                             # braid of the hem at the cuff, plain cloth above
            Q = [q_.data.vertices[v].co for v in p.vertices]; an = [math.atan2((v.y - w) * 1.6, sx * (v.x - sx * .178)) / (2 * PI) for v in Q]; an = [a + 1 if max(an) - min(an) > .5 and a < 0 else a for a in an]
            for li, v, a in zip(p.loop_indices, Q, an):
                lay[li].uv = (a * .28 / T, (v.z + .118 + manche) / T + pose)
        m = q_.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .0018, -1; apply(q_); D.append(q_)
        if gal:
            b_ = S[-1]; D.append(tube(list(b_) + [b_[0]], .0036, "laine_rouge", 5, cap=False))
    return D


@objet((AX - .30, AY - .06, .45), (AX + AW / 2 - .03, AY + AD, 1.86), (-3.72, 8.60, 1.42), (-3.92, 10.55, 1.12), (-3.25, 8.7, 1.9), angle=46, expo=.7, fond=("armoire", "armoire_tiroir", "armoire_double_fond"))
def robes_armoire():
    """Her dresses: two for the feasts, two for the house, one of velvet, and an empty hanger that still moves."""
    P = []; y = AY + AD * .54; z = 1.780 + .0125 - .0004
    for n, x, rz, L, m, g, q in (("robe_fete_1", -.215, .10, 1.15, "robe_fete", 3, "robe de fête à galons"), ("robe_maison", -.105, -.06, 1.12, "robe_fleurie", 5, "robe de tous les jours"), ("robe_fete_2", .075, .05, 1.17, "robe_fete", 8, "robe de fête, plus usée"), ("robe_velours", .200, -.09, 1.20, "velours_uni", 11, "velours, à peine portée"), ("robe_maison_2", .330, .07, 1.10, "robe_fleurie", 14, "robe de tous les jours")):
        G = Tr(AX + x, y, z - .0155) @ Rz(PI / 2 + rz); P.append(Piece(n, poser(cintre() + robe_pendue(L, m, g, .46 if g != 11 else .54, 1.0, 0.0 if m != "robe_fleurie" else .17 * g, m != "velours_uni"), M=G), "libre", tuple(G @ Vector((0, 0, 0))), masse=.8, son="tissu", note=q + " ; glisse et se balance sur la tringle", contact=("armoire",) + tuple("robe_fete_1 robe_maison robe_fete_2 robe_velours robe_maison_2 cintre_vide".split())))
    G = Tr(AX + .520, y, z - .0155) @ Rz(PI / 2 - .35) @ Ry(.10); P.append(Piece("cintre_vide", poser(cintre(), M=G), "libre", tuple(G @ Vector((0, 0, 0))), masse=.15, son="bois", note="cintre vide : manque une robe ; peut encore se balancer quand on ouvre", contact=("armoire",))); return P


def plie(w, d, h, n, mat, graine=0, du=0.0, dv=0.0, tourne=False):
    """Folded cloth: n turns seen from the front (-Y), soft corners, resting on z = 0."""
    r = random.Random(graine); T = SIZE[mat]; m = 9; pro = []; e = h / n; U = [0.0]
    for k in range(n):                                                         # bulging folds in front
        g = r.uniform(-.004, .004)
        for i in range(6):
            a = -PI / 2 + PI * i / 5; pro.append((-d / 2 + g + e * .55 * (1 - math.cos(a)) - .002, e * (k + .5) + e * .49 * math.sin(a)))
    pro += [(-d * .2, h * 1.02), (d * .15, h * 1.01), (d / 2 - .012, h * .97), (d / 2 - .002, h * .6), (d / 2 - .003, h * .2), (d / 2 - .014, 0), (0, 0)]; A = []; s = [0]
    for a, b in zip(pro, pro[1:]):
        s.append(s[-1] + math.dist(a, b))
    for i in range(m + 1):
        t = i / m * 2 - 1; c = 1 - .10 * abs(t) ** 6; A.append([(t * w / 2, y * (1 - .02 * abs(t) ** 4) + .003 * noise.noise(Vector((t * 2, z * 40, graine))), max(0, z * c + (.0035 * noise.noise(Vector((t * 2.5, y * 9, graine + 3))) if z > e * .6 else 0))) for y, z in pro])
    o = loft(A, mat, (True, True), deg=60); k = len(pro); uv = o.data.uv_layers[0].data
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            i, j = divmod(vi, k) if vi < k * (m + 1) else (0, 0); bout = len(p.vertices) > 4; X = o.data.vertices[vi].co; a, b = (X.y, X.z * 3) if bout else (X.x, s[j] if not (j == 0 and any(v % k == k - 1 for v in p.vertices)) else s[-1] + d / 2); uv[li].uv = (((b, a) if tourne else (a, b))[0] / T + du, ((b, a) if tourne else (a, b))[1] / T + dv)
    return o


@objet((AX - AW / 2 + .03, AY - .02, ZD - .02), (AX - CB, AY + AD, 1.86), (-3.95, 8.70, 1.50), (-4.60, 10.52, 1.08), (-3.4, 8.7, 1.95), angle=36, expo=.7, fond=("armoire", "armoire_tiroir"))
def linge_armoire():
    """The shelves: sheets of the trousseau, hip cloths, towels, a blanket, soap put between the linen for the smell."""
    P = []; X = AX - (AW / 2 + CB) / 2 + .006; Y = AY + AD / 2 - .005; w = AW / 2 - CB - .085; r = random.Random(77); et = [(ZD - .005, [("couverture_laine", .150, 3, .36, .3, .62), ("couverture_laine", .095, 2, .35, .1, .30)]), (.6265, [("drap_lave", .040, 3, .34, .1, .2), ("drap_lave", .038, 3, .35, .5, .7), ("drap", .042, 3, .34, .2, .1), ("drap_lave", .036, 3, .33, .8, .4), ("drap", .030, 2, .33, .3, .5)]), (.9265, [("fouta_rayee", .034, 2, .34, .0, .10), ("fouta_rayee", .030, 2, .35, .3, .55), ("amendil", .022, 2, .30, .22, .015), ("vichy_rouge", .026, 2, .32, .1, .3)]), (1.2265, [("tissage_axxam", .060, 2, .35, .1, .2), ("drap_lave", .034, 3, .33, .1, .9)]), (1.5265, [("jute", .050, 2, .30, .0, .0)])]
    for n, (z0, L) in enumerate(et):
        o = []; z = z0 + .0004
        for k, (m, h, t, d, du, dv) in enumerate(L):
            q = plie(w * r.uniform(.86, .97), d, h, t, m, 10 * n + k, du, dv, m == "tissage_axxam"); o += poser([q], (X + r.uniform(-.008, .008), Y - .02 + r.uniform(-.012, .012), z), r.uniform(-.035, .035)); z += h * .985
        P.append(Piece("pile_linge_%d" % (n + 1), o, "libre", masse=1.5, son="tissu", note=("couvertures de laine", "draps du trousseau", "foutas, foulard, torchons", "tenture tissée et drap", "vieux sac de jute")[n], contact=("armoire", "savons_armoire")))
    s = []; z0 = 1.2268 + .094 * .985
    for k, (x, y, a) in enumerate(((-.075, -.10, .3), (.045, -.125, -.2), (-.005, -.02, 1.2))):                                                  # cubes of olive-oil soap
        q = box((.062, .062, .056), (0, 0, .028), "cire_use", bev=.006, seg=3, wob=.0012); s += poser([q, box((.030, .0010, .012), (0, -.0308, .028), "bois_vieux", bev=.0004)], (X + x, Y + y, z0 + .0045), a)
    P.append(Piece("savons_armoire", s, "libre", masse=.7, son="mou", note="savon à l'huile d'olive, mis entre les draps", contact=("pile_linge_4",))); return P


@objet((AX - .20, AY + .015, Z0), (AX + .72, AY + AD, .335), (-3.62, 10.02, .90), (-3.62, 10.55, .13), (-3.5, 9.5, 1.7), angle=40, expo=.8, fond=("armoire", "armoire_tiroir"))
def cachette():
    """Under the lifting board: the notebook in which she drew, since she could not write, wrapped in a scarf, and a biscuit tin of banknotes that are no longer worth anything."""
    P = []; w, h, n = .170, .220, 1; T = SIZE["cahier_nna"]; Z = Z0 + .012 + .0072; o = []; z = 0.0
    def feuille_(z, e, c, bombe=0.0, r=.004):
        """One flat sheet with the cell c = (u0, v0, u1, v1) on top."""
        nx = 6; V, U, F_ = [], [], []
        for s in (1, 0):
            for j in (0, 1):
                for i in range(nx + 1):
                    a = i / nx; V.append(((a - .5) * w, (j - .5) * h, z + e * s + bombe * math.sin(PI * a) ** 2)); U.append((c[0] + (c[2] - c[0]) * (a if s else 1 - a), c[1] + (c[3] - c[1]) * j))
        k = nx + 1; F_ = [(i, i + 1, k + i + 1, k + i) for i in range(nx)] + [(2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1) for i in range(nx)] + [(2 * k + i, 2 * k + i + 1, i + 1, i) for i in range(nx)] + [(k + i, k + i + 1, 3 * k + i + 1, 3 * k + i) for i in range(nx)] + [(nx, 2 * k + nx, 3 * k + nx, k + nx), (0, k, 3 * k, 2 * k)]; return make("feuille", V, F_, "cahier_nna", False, U)
    c1, p1, p2 = (.02, .515, .48, .985), (.02, .02, .48, .48), (.52, .02, .98, .48); dos = (.52, .515, .98, .985)
    o = [feuille_(0, .0004, dos), feuille_(.0005, .0040, p2, .0006), feuille_(.0047, .0004, c1, .0012)]; o.append(tube([(-w / 2 - .0002, y, .0027) for y in np.linspace(-h / 2, h / 2, 6)], .0026, "corail", 8, flat=1.0)); G = Tr(AX + .485, AY + .205, Z + .0245) @ Rz(.22)
    P.append(Piece("cahier_nna", poser(o, M=G), "libre", masse=.12, son="papier", montre=0, note="objet à trouver : cahier fermé ; à lire avec cahier_nna_ouvert"))
    nu, nv = 34, 30; V, UV = [], []; T2 = SIZE["amendil"]                      # the scarf it was wrapped in, opened out
    for j in range(nv):
        for i in range(nu):
            a, b = i / (nu - 1), j / (nv - 1); x, y = (a - .5) * .34, (b - .5) * .30; bo = max(abs(a - .5), abs(b - .5)) * 2; z = .0165 + .012 * noise.noise(Vector((x * 11, y * 11, 6))) + .007 * noise.noise(Vector((x * 25, y * 25, 2))) + .010 * smooth_(np.float64(bo), .72, .9) - .016 * float(smooth_(np.float64(bo), .90, 1.0)); z = .0195 + (z - .0195) * float(smooth_(np.float64(max(abs(x) / .115, abs(y) / .135)), .85, 1.15)); V.append((x + .010 * math.sin(y * 20), y + .010 * math.sin(x * 17), max(.0024, z))); UV.append((a * .55 + .2, b * .42 + .02))
    s = make("foulard", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], "amendil", True, UV); m = s.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = .0012, 0; apply(s); P.append(Piece("foulard_cachette", poser([lisser(s, 80)], M=Tr(AX + .492, AY + .205, Z + .0006) @ Rz(.16)), "libre", masse=.08, son="tissu", contact=("armoire", "cahier_nna")))
    bt = [tour(arrondi([(0, 0), (.072, 0), (.075, .003), (.075, .070), (.0735, .070), (.0735, .0035), (0, .0035)], [0, .002, .001, 0, 0, .001, 0], 2), "boites_fer", 40)]; cv = [tour(arrondi([(0, .0735), (.066, .0735), (.070, .0765), (.0762, .0760), (.0765, .058), (.0758, .058), (.0754, .0745), (.0700, .0750), (.066, .0722), (0, .0722)], [0, .002, .002, .001, 0, 0, .001, .002, .002, 0], 2), "boites_fer", 40)]
    G = Tr(AX + .600, AY + .430, Z) @ Rz(.8); P.append(Piece("boite_billets", poser(bt, M=G), "libre", masse=.2, son="tôle", contact=("armoire",))); P.append(Piece("boite_billets_couvercle", poser(cv, M=G), "ouvrant", tuple(G @ Vector((0, 0, .058))), (0, 0, 1), .16, False, .05, "tôle", "se soulève", contact=("boite_billets",))); return P


@objet((AX + .22, AY + .02, Z0), (AX + .72, AY + AD, .20), (-3.61, 10.33, .74), (-3.612, 10.52, .13), (-3.5, 9.5, 1.7), angle=40, expo=.8, fond=("armoire", "armoire_tiroir"))
def cahier_ouvert():
    """The notebook open in the middle: on the left the one behind the loom, on the right the mill that has to be turned the wrong way."""
    w, h = .170, .220; Z = Z0 + .012 + .0072; o = []; n = 14; p1, p2, c1, dos = (.02, .02, .48, .48), (.52, .02, .98, .48), (.02, .515, .48, .985), (.52, .515, .98, .985)
    zf = lambda a: .0008 + .0052 * (1 - math.exp(-a * 9)) * (1 - .55 * a) + .0010 * math.sin(a * 5)          # a: 0 at the fold, 1 at the edge
    for s, c, cv in ((-1, p1, dos), (1, p2, c1)):
        V, U, F_ = [], [], []
        for k in range(n + 1):                                                 # page block: top, edges, cover under it
            a = k / n; x = s * a * w; u = c[0] + (c[2] - c[0]) * (a if s > 0 else 1 - a)
            for j in (0, 1):
                y = (j - .5) * h; V += [(x, y, .0012 + zf(a)), (x, y, .0008)]; U += [(u, c[1] + (c[3] - c[1]) * j), (u, c[1] + (c[3] - c[1]) * j * .98 + .002)]
        for k in range(n):
            b = 4 * k; F_ += [(b, b + 4, b + 6, b + 2)[::s], (b, b + 1, b + 5, b + 4)[::s], (b + 2, b + 6, b + 7, b + 3)[::s]]
        b = 4 * n; F_.append((b, b + 1, b + 3, b + 2)[::s]); o.append(make("page", V, F_, "cahier_nna", True, U)); lisser(o[-1], 40); W = w + .0025; q = [(cv[0], cv[1]), (cv[2], cv[1]), (cv[2], cv[3]), (cv[0], cv[3])]
        for z, d in ((.0007, 1), (.0002, -1)):
            x0, x1 = (0, W) if s > 0 else (-W, 0); o.append(make("couv", [(x0, -h / 2 - .002, z), (x1, -h / 2 - .002, z), (x1, h / 2 + .002, z), (x0, h / 2 + .002, z)], [(0, 1, 2, 3)[::d]], "cahier_nna", False, [(cv[0] + (.02 + .06 * (e % 2)), cv[1] + .02 + .04 * (e // 2)) for e in range(4)] if d > 0 else q))
    G = Tr(AX + .485, AY + .215, Z + .0290) @ Rz(.10); return [Piece("cahier_ouvert", poser(o, M=G), "rechange", masse=.12, son="papier", note="cahier_nna ouvert, à montrer au joueur quand il le lit : deux dessins")]


if __name__ == "__main__":
    principal()
