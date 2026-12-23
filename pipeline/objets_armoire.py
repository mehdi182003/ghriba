"""The wardrobe with the covered mirror and what it holds; the chest of drawers and what stands on it. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_armoire.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_lit import *
from objets_salon import soleil, losange

lieu("chambre")
AX, AY = -4.10, 10.300                                         # wardrobe: middle, front of the side doors
AW, AD, AH = 1.46, .535, 2.02                                  # width, depth, height under the pediment
M_AR = Tr(AX, AY, 0)                                           # X right, Y towards the wall, Z up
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
        o += poser(losange(.026, .046, .006, m), M=Tr(x, y0 - AV - .0016, 1.66) @ AXE_Y) + poser(losange(.026, .046, .006, m), M=Tr(x, y0 - AV - .0016, .565) @ AXE_Y)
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
            d += poser(soleil(.052, .0075, m), M=Tr(0, .34, ep - .0052)) + poser(losange(.050, .150, .007, m), M=Tr(0, .02, ep - .0052)) + poser(losange(.040, .070, .006, m), M=Tr(0, (zs[1] + zs[2]) / 2, ep - .0052)); poser(d, M=T_)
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
    P.append(Piece("armoire_double_fond", poser(q, M=M_AR), "ouvrant", tuple(M_AR @ Vector(((x0 + x1) / 2, D - .022, ZD - .012))), (1, 0, 0), 62, masse=2.4, son="bois", note="plancher de la penderie : se soulève par le trou du fond, 19 cm de cache dessous à droite du tiroir", contact=("armoire", "armoire_tiroir"))); return P


if __name__ == "__main__":
    principal()
