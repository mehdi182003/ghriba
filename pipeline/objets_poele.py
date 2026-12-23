"""Stove, chair and clothes, lamp, cobwebs, salt, rubble, letters: the rest of Nna Tassadit's bedroom. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_poele.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_lit import *
from objets_couloir import torsade, verre_ampoule, chaise_droite
from maconnerie import gravat
import objets_salon as sal

lieu("chambre")
PX, PY = -1.52, 8.145                                          # stove: middle of the body
M_PO = Tr(PX, PY, -.0012) @ Rz(PI + .0)                             # local front (-Y) looks into the room


@objet((PX - .36, HY0, 0), (PX + .30, PY + .27, HH + .005), (-2.72, 9.75, 1.45), (-1.55, 8.05, .72), (-2.9, 9.6, 2.2), haut=True, angle=58, expo=.5)
def poele():
    """Oil stove in brown enamel, as in half the houses of the country: fuel tank behind, mica window, cast top, pipe through the ceiling. Cold since November."""
    m = "email_brun"; W, D, zb, zt = .440, .330, .095, .700; o = []; P = []; e = .0012
    def boite_(w, d, z0, z1, r, mat, n=5):                                     # pressed steel body, rolled edges
        L = [(rrect(w - 2 * i, d - 2 * i, max(.004, r - i), n), z) for i, z in ((.010, z0), (.002, z0 + .003), (0, z0 + .010), (0, z1 - .012), (.0025, z1 - .004), (.010, z1))]; return loft([[(x, y, z) for x, y in q] for q, z in L], mat, (True, True), deg=34)
    o.append(boite_(W, D, zb, zt, .040, m)); o.append(boite_(W - .05, .110, zb + .04, zt - .13, .022, m)); poser([o[-1]], (0, D / 2 + .052, 0))                                       # body, tank
    o += [box((W - .09, .012, .028), (0, D / 2 + .010, z), "fonte_grasse", bev=.002) for z in (.24, .50)] + poser([tour(arrondi([(0, 0), (.030, 0), (.030, .004), (.024, .006), (.024, .020), (.0265, .022), (.0265, .030), (0, .032)], [0, .001, .001, .001, .001, .001, .003, 0], 2), "laiton", 26)], (-.12, D / 2 + .052, zt - .1300))
    o.append(loft([[(x, y, z) for x, y in rrect(W + .030 - 2 * i, D + .030 - 2 * i, .046, 5)] for i, z in ((.006, zt - .001), (0, zt + .003), (0, zt + .016), (.004, zt + .021), (.014, zt + .022))], "fonte_grasse", (True, True), deg=34))                                         # cast top
    o += [tour(arrondi([(.080, 0), (.080, .0040), (.074, .0055), (.066, .0040), (.040, .0046), (.030, .0030), (0, .0034)], [0, .001, .001, .001, .001, .001, 0], 2), "fonte_grasse", 36, (-.085, -.045, zt + .0215)), tour(arrondi([(0, .0030), (.012, .0030), (.012, .007), (.008, .009), (0, .009)], .001, 1), "fonte_grasse", 14, (-.085, -.045, zt + .0215)), box((.030, .008, .007), (-.085, -.045, zt + .031), "fonte_grasse", bev=.002)]
    for i in range(9):                                                         # louvres
        for s in (-1, 1):
            G = Tr(s * (W / 2 + .0002), (i - 4) * .026, .60) @ Rz(s * PI / 2); q = tube([(0, 0, -.045), (0, -.0032, -.038), (0, -.0042, 0), (0, -.0032, .038), (0, 0, .045)], [.0010, .0050, .0060, .0050, .0010], m, 7); o += poser([q, box((.0050, .0016, .082), (.0068, -.0002, 0), "noir", bev=0)], M=G)
    zw, hw, ww = .505, .165, .230; fr = [(x, z) for x, z in arrondi([(.0100, 0), (.0100, .0040), (.0060, .0085), (0, .0085), (-.0030, .0050), (-.0030, -.0060)], [0, .002, .003, .002, .001, 0], 2)]
    f0 = -D / 2; A = lambda off, y: [(x, y, z) for x, z in [(p[0], zw + p[1]) for p in rrect(ww + 2 * off, hw + 2 * off, .022 + off, 5)]]; cad = loft([A(a, f0 - z) for a, z in fr], "chrome", deg=34); o.append(cad)
    o.append(plaque_mica(ww - .004, hw - .004, f0 - .0012, zw)); o += [box((.0070, .0024, hw + .004), (s * ww / 6, f0 - .0048, zw), "chrome", bev=.0008) for s in (-1, 1)]
    o += [box((W - .070, .0030, .0040), (0, f0 - .0010, z), "chrome", bev=.0010) for z in (.385, .372)] + poser(entree_cle(.030, "chrome"), M=Tr(0, f0 - .0004, .665) @ AXE_Y)
    for s in (-1, 1):                                                          # splayed feet
        for y in (-D / 2 + .05, D / 2 - .05):
            o.append(tube([(s * (W / 2 - .060), y, zb + .012), (s * (W / 2 - .046), y, .045), (s * (W / 2 - .034), y, .004)], [.016, .013, .010], "fonte_grasse", 10)); o.append(tour(arrondi([(0, 0), (.017, 0), (.017, .004), (.011, .007), (0, .007)], .001, 1), "fonte_grasse", 14, (s * (W / 2 - .034), y, .0002)))
    o += poser([tour(arrondi([(0, 0), (.027, 0), (.027, .004), (.020, .006), (.020, .018), (.017, .021), (0, .021)], [0, .001, .001, .001, .002, .002, 0], 2), "bakelite", 24), box((.0070, .036, .010), (0, 0, .024), "bakelite", bev=.003)] + [box((.0012, .0050, .0008), (.0235 * math.cos(a), .0235 * math.sin(a), .0042), "email_blanc", (0, 0, a - PI / 2), 0) for a in np.linspace(.4, 5.0, 7)], M=Tr(.110, f0 - .0002, .250) @ AXE_Y @ Rz(.7))
    o += poser([q for q in rivets_plaque()], M=Tr(-.085, f0 - .0004, .250) @ AXE_Y); yt = .055; r = .058                                                                          # maker's plate; pipe
    def tuyau(z0, z1, r_, mou=True):
        n = 3; pr = [(r_ + .0026, z0), (r_ + .0026, z0 + .030), (r_, z0 + .034)] + [(r_, z0 + .04 + (z1 - z0 - .05) * k / n) for k in range(n + 1)] + [(r_, z1)] if mou else [(r_, z0), (r_, z1)]; q = tour(pr, "acier_bleui" if 0 else "tole_noire", 32); c = box((.0075, .0028, z1 - z0 - .044), (0, r_ + .0006, (z0 + .040 + z1) / 2), "tole_noire", bev=.0008); return [q, c]
    G = lambda a: Tr(.085, yt, 0) @ Rz(a); T = []
    T += poser([tour(arrondi([(r + .030, zt + .0215), (r + .030, zt + .026), (r + .006, zt + .030), (r + .0045, zt + .048), (r + .0015, zt + .048)], [0, .001, .003, .001, 0], 2), "fonte_grasse", 32)], M=G(0)) + poser(tuyau(zt + .030, 1.460, r), M=G(.4)) + poser(tuyau(1.425, 2.170, r - .0008), M=G(1.3) @ Ry(.0)) + poser(tuyau(2.135, HH + .004, r), M=G(-.5))
    T += poser([tour(arrondi([(r + .0022, HH - .014), (r + .012, HH - .010), (r + .050, HH - .003), (r + .056, HH + .001)], [0, .003, .004, 0], 2), "tole_noire", 32)], M=G(0)); k = G(2.2); T += poser([tube([(0, r - .004, 0), (0, r + .040, 0)], .0024, "fer_rouille", 7), tube([(0, r + .038, .004), (0, r + .040, -.050)], .0030, "fer_rouille", 7), tour(arrondi([(0, 0), (.009, 0), (.009, .003), (0, .003)], .0006, 1), "fer_rouille", 12, (0, r + .0030, 0), (-PI / 2, 0, 0))], M=k @ Tr(0, 0, 1.18))      # damper
    a = np.linspace(-.05, 2 * PI - .25, 40); col = 1.98; T += poser([loft([[((r + d) * math.cos(t), (r + d) * math.sin(t), col + h) for d, h in ((.0022, -.011), (.0044, -.011), (.0044, .011), (.0022, .011))] for t in a], "fer_rouille", (True, True), deg=30), tube([(0, r + .004, col), (0, .197, col)], .0040, "fer_rouille", 7), tour([(0, 0), (.017, 0), (.017, .003), (0, .003)], "fer_rouille", 14, (0, .197, col), (PI / 2, 0, 0))], M=G(0))     # clamp to the wall
    P = [Piece("poele", poser(o, M=M_PO), masse=38, son="tôle", note="poêle à mazout, froid"), Piece("poele_tuyau", poser(T, M=M_PO), masse=6, son="tôle", note="traverse le plafond ; un bruit peut y descendre", contact=("poele", "chambre_plafond", "chambre_mur_salon"))]; return P


def plaque_mica(w, h, y, z):
    """Cracked, smoked window of the stove."""
    q = plaque([rrect(w, h, .020, 5)], .0016, .0002, "noir_use"); return poser([q], M=Tr(0, y, z) @ AXE_Y)[0]


def rivets_plaque():
    return [plaque([rrect(.080, .026, .004, 3)], .0010, .0002, "laiton")] + [box((l, .0016, .0004), (0, y, .0007), "noir", bev=0) for l, y in ((.052, .0050), (.034, .0002), (.044, -.0050))] + [tour([(.0020, .0004), (.0016, .0013), (0, .0016)], "laiton", 8, (s * .035, 0, 0)) for s in (-1, 1)]


# ------------------------------------------------------------------ chair, clothes, stick
CHA = Tr(-2.62, 10.42, 0) @ Rz(.42)                            # chair near the wall of the axxam


@objet((-3.05, 10.02, 0), (-2.20, 10.84, 1.02), (-3.75, 8.90, 1.35), (-2.62, 10.45, .48), (-3.2, 9.2, 2.2), angle=36, expo=.5)
def chaise_chambre():
    """Rush chair by the wall; the striped cloth she took off that evening is still over its back."""
    o = poser(chaise_droite(), M=CHA); z = min(v.co.z for q in o for v in q.data.vertices); poser(o, (0, 0, -.0014 - z)); P = [Piece("chaise_chambre", o, "libre", masse=3.4, son="bois", note="chaise de paille")]
    I = CHA.inverted(); D3 = I.to_3x3(); T_ = [arbre(q) for q in o]; T = SIZE["fouta_rayee"]
    def rayon(a, d):                                                           # nearest hit on the chair, chair axes; None when nothing within 1.2 m
        a, d = CHA @ Vector(a), (CHA.to_3x3() @ Vector(d)).normalized(); h = [t.ray_cast(a, d, 1.2) for t in T_]; h = [q for q in h if q[0] is not None]; return I @ min(h, key=lambda q: q[3])[0] if h else None
    W, nu, L1, L2 = .262, 24, .335, .265; V, UV = [], []; X_ = [(i / (nu - 1) - .5) * W for i in range(nu)]; prof = []
    for x in X_:                                                               # envelope of the ladder back, in front and behind, along each thread
        ht = max((rayon((x, y, 1.3), (0, 0, -1)) or Vector((0, 0, 0))).z for y in np.linspace(.10, .30, 41)); ze = np.linspace(ht - L1, ht - .012, 30); q = [(z, rayon((x, -.30, z), (0, 1, 0)), rayon((x, .60, z), (0, -1, 0))) for z in ze]; av = [(z, a.y) for z, a, _ in q if a and a.y > .05]; ar = [(z, b.y) for z, _, b in q if b and b.y > .05]; k = np.polyfit([a[0] for a in av], [a[1] for a in av], 1)[0]
        prof.append((ht, k, min(y - k * z for z, y in av), max(y - k * z for z, y in ar)))
    prof = np.array(prof); prof = np.stack([np.convolve(np.pad(prof[:, c], 2, "edge"), np.ones(5) / 5, "valid") for c in range(4)], 1); prof[:, 2] -= .0075; prof[:, 3] += .0075; prof[:, 0] += .0070; nr = 46; S = np.linspace(-L1, L2, nr)
    for s_ in S:                                                               # s_ < 0: front, 0: over the rail, > 0: behind
        for i, x in enumerate(X_):
            ht, k, a, b = prof[i]; e = (b - a) / 2; m = (a + b) / 2; q = min(1, max(-1, s_ / (e * 1.5))); z = ht - e * .6 * (1 - math.cos(q * PI / 2)) - max(0, abs(s_) - e * 1.5); f = min(1, max(0, abs(s_) - .05) / .16); g = f * (.0065 * (1 + math.sin(x * 62 + 1.2 + s_ * 3)) + .004 * (1 + math.sin(x * 118 + s_ * 7))); y = m + k * z + e * math.sin(q * PI / 2) + (g if s_ > 0 else -g); V.append(tuple(CHA @ Vector((x * (1 + .05 * f) + .012 * s_ * (1 if s_ > 0 else -1) * math.sin(s_ * 9), y, z)))); UV.append((x / T + .3, s_ / T + .2))
    f = make("fouta", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nr - 1) for i in range(nu - 1)], "fouta_rayee", True, UV); m = f.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = .0040, 0; apply(f); f = lisser(f, 80)
    P.append(Piece("fouta_chaise", [f], "libre", masse=.4, son="tissu", note="fouta posée sur le dossier", contact=("chaise_chambre",))); return P


@objet((-2.36, 10.42, 0), (-1.38, HY1 + .012, 1.95), (-2.95, 8.70, 1.45), (-1.86, 10.75, 1.12), (-2.9, 9.0, 2.2), haut=True, angle=52, expo=.5)
def patere():
    """Coat rack: her husband's white woollen burnous, hood up, a basket bag, and her stick."""
    xm, zr = -1.88, 1.720; N = Matrix(((1, 0, 0, xm), (0, 0, -1, HY1 - .0008), (0, 1, 0, zr), (0, 0, 0, 1))); o = poser([plaque([rrect(.86, .105, .012, 4)], .020, .003, "noyer_use")], M=N @ Tr(0, 0, .0105)); H = []                                          # N: x right, y up, z out of the wall
    for x in (-.33, -.11, .11, .33):
        q = [tour(arrondi([(0, 0), (.019, 0), (.019, .003), (.012, .005), (0, .005)], .001, 1), "fer_laque", 18), tube(spline([(0, -.006, .004), (0, -.022, .018), (0, -.030, .040), (0, -.018, .060), (0, .004, .066)], 4), .0048, "fer_laque", 8), tube(spline([(0, .008, .004), (0, .022, .026), (0, .046, .050), (0, .068, .066)], 4), .0050, "fer_laque", 8), tour(arrondi([(0, -.009), (.0088, -.004), (.0088, .004), (0, .009)], .003, 2), "porcelaine", 14, (0, .070, .068), (-.7, 0, 0)), tour(arrondi([(0, -.007), (.0066, -.003), (.0066, .003), (0, .007)], .002, 2), "porcelaine", 12, (0, .006, .0665), (-1.3, 0, 0))]; o += poser(q, M=N @ Tr(x, 0, .0205))
    o += [q for s in (-1, 1) for q in poser(vis((s * .22, 0, .0207), (0, 0, 1), .0040, "fer_rouille", s), M=N)]; P = [Piece("patere", o, son="bois", masse=2)]
    G = N @ Tr(-.11, .046, .070); T = SIZE["laine"]; nt, nh, L = 76, 30, 1.36; V, U = [], []                                                                              # burnous: hung by the neck, deep folds, widening
    for j in range(nh + 1):
        h = (j / nh) ** 1.1 * L; k = float(smooth_(np.float64(h), .02, .95)); a = .045 + .105 * float(smooth_(np.float64(h), 0, .22)) + .115 * k; b = .030 + .022 * float(smooth_(np.float64(h), 0, .2)) + .034 * k
        for i in range(nt):
            t = 2 * PI * i / nt; pl = (.10 + .30 * k) * math.sin(t * 8 + .7 + .5 * math.sin(h * 2.2)) + .20 * k * math.sin(t * 13 + h * 1.9) + .06 * noise.noise(Vector((t * 2, h * 5, 4))); x = math.cos(t) * a * (1 + .13 * pl) + .020 * math.sin(h * 2.0) * k; y = math.sin(t) * b * (1 + pl); zmur = -.070 - .046 + .012; V.append((x, -h - .022 * (1 - k) * (x / .1) ** 2 + .016 * k * math.sin(t * 3 + 1), max(zmur + .004 + .002 * math.sin(i), y - .012 + .0))); U.append((i / nt * 2.0 / T, -h / T))
    from maconnerie import maille
    F_ = [(j * nt + i, (j + 1) * nt + i, (j + 1) * nt + (i + 1) % nt, j * nt + (i + 1) % nt) for j in range(nh) for i in range(nt)]; bu = maille("burnous", V, F_, ["laine"], [0] * len(F_), [[(U[q][0] + (2.0 / T if q % nt == 0 and m_ % nt == nt - 1 else 0), U[q][1]) for q in f] for m_, f in enumerate(F_)])
    if sum((p.center - Vector((0, p.center.y, -.02))).dot(p.normal) for p in bu.data.polygons) < 0:
        bu.data.flip_normals()
    m = bu.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .0040, -1; apply(bu); lisser(bu, 80)
    def capuche(x, y, z):                                                      # the hood, standing up as if somebody were in it: open to the room, black inside
        d = np.sqrt((x / .098) ** 2 + ((y + .035) / (.150 + .03 * np.clip(y / .1, 0, 1))) ** 2 + ((z - .010) / .082) ** 2) - 1; d = d * .085; d = sunion(d, np.sqrt((x / .030) ** 2 + ((y - .105) / .060) ** 2 + ((z + .020) / .030) ** 2) * .030 - .030, .040); creux_ = np.sqrt((x / .070) ** 2 + ((y + .055) / .110) ** 2 + ((z - .092) / .080) ** 2) - 1
        p = .0045 * np.sin(x * 60 + y * 30 + 4 * bruit(x, y, z, 9)) + .006 * bruit(x, y, z, 14); return np.maximum(scut(d + p, creux_ * .075, .010), -(z + .096))
    ho = solide(capuche, (-.13, -.22, -.10), (.13, .19, .12), .0050, "laine", 2600, "capuche"); boxuv(ho); vide = tour([(1, .0150), (.8, .0060), (.45, .0012), (0, 0)], "suie", 26); vide.data.transform(Tr(0, -.054, .0400) @ Matrix.Diagonal((.066, .104, 1, 1))); gl = [tube([(0, .148, -.020), (.004, .165, -.010), (.010, .150, .006), (.014, .110, .016)], .0030, "laine_filee", 6)] + [tube([(.014 + .004 * math.cos(q), .112, .016 + .004 * math.sin(q)), (.014 + .010 * math.cos(q), .070, .020 + .008 * math.sin(q))], [.0022, .0012], "laine_filee", 4) for q in np.linspace(0, 5.5, 9)]
    ga = [tube([(-.006 + .004 * math.sin(h * 30), -.12 - h, .062 + .034 * min(1, h * 2)) for h in np.linspace(0, .14, 9)], .0032, "laine_filee", 6)]; P.append(Piece("burnous", poser([bu, ho, vide] + ga, M=G), "libre", tuple(G @ Vector((0, 0, 0))), masse=2.2, son="tissu", note="burnous de laine blanche, capuche dressée ; de loin, on croit voir quelqu'un debout ; l'intérieur de la capuche est noir", contact=("patere", "chambre_mur_axxam")))
    c = spline([(.300, -1.690, .060), (.302, -1.20, .048), (.304, -.62, .036), (.306, -.20, .026), (.300, -.120, .030), (.270, -.078, .036), (.232, -.092, .040), (.218, -.130, .042)], 7); r_ = random.Random(8); R_ = [.0098 + .0030 * i / len(c) + .0006 * noise.noise(Vector((i * .5, 1, 1))) for i in range(len(c))]; q = tube(c, R_, "ecorce_olivier" if 0 else "bois_vieux", 10); cp = poser([tour(arrondi([(0, 0), (.0115, 0), (.0128, .003), (.0112, .030), (.0090, .032)], [0, .002, .002, .001, 0], 2), "caoutchouc", 14)], M=Tr(.300, -1.7125, .0605) @ Rx(-PI / 2))
    P.append(Piece("canne_nna", poser([q] + cp, M=N), "libre", masse=.4, son="bois", note="canne d'olivier ; on l'entendait la nuit dans le couloir", contact=("patere", "chambre_mur_axxam", "burnous", "chambre_sol"))); return P


# ------------------------------------------------------------------ lamp, switch, wire
POT, RP = (LX1, LY1), .0168                                   # post at the foot of the bed, open side
LXY = (-3.25, 9.325)


@objet((LXY[0] - .22, LXY[1] - .22, 2.00), (HX1 + .003, LXY[1] + .22, HH + .003), (-4.15, 8.45, 1.55), (-3.22, 9.33, 2.32), (-4.3, 8.6, 1.4), haut=False, angle=34, expo=.8)
def plafonnier_chambre():
    """Opaline shade with a goffered edge, on its cloth-covered flex; bulb burnt out."""
    x0, y0 = LXY; zs = 2.300; o = [tour(arrondi([(0, HH), (.052, HH), (.050, HH - .010), (.034, HH - .024), (.012, HH - .034), (.006, HH - .042), (0, HH - .042)], [0, .001, .004, .008, .004, .001, 0], 2), "porcelaine", 32)]; o += torsade([(.0010 * math.sin(i * .9), .0010 * math.cos(i * .7), HH - .040 - (HH - .040 - zs - .070) * i / 24) for i in range(25)], pas=.022, n=4)
    o += [tour(arrondi([(0, zs + .078), (.010, zs + .076), (.015, zs + .060), (.0215, zs + .050), (.0215, zs - .006), (.0180, zs - .008), (0, zs - .008)], [0, .003, .004, .003, .001, .001, 0], 2), "laiton", 28), tour(arrondi([(.0216, zs + .030), (.040, zs + .026), (.0405, zs + .022), (.0216, zs + .022)], .0010, 1), "laiton", 28)]
    n, pr = 80, arrondi([(.0225, zs + .0240), (.045, zs + .0235), (.090, zs + .006), (.140, zs - .030), (.172, zs - .070), (.190, zs - .092)], [0, .010, .03, .03, .02, 0], 2); A = []; dos = [(r - .0030 * (1 if k else 0), z - .0032) for k, (r, z) in enumerate(pr)][::-1]
    for k, (r, z) in enumerate(pr + dos):                                      # shade: flutes that open towards the edge
        q = float(smooth_(np.float64(r), .110, .190)); A.append([((r + .010 * q * math.cos(16 * t)) * math.cos(t), (r + .010 * q * math.cos(16 * t)) * math.sin(t), z + .0095 * q * math.sin(16 * t)) for t in np.linspace(0, 2 * PI, n + 1)[:-1]])
    ab = loft(A, "porcelaine", deg=50); P = [Piece("plafonnier_chambre", poser(o, (x0, y0, 0)), "fixe", masse=.4, son="porcelaine", note="le fil peut se balancer"), Piece("abat_jour_chambre", poser([ab], (x0, y0, 0)), "libre", (x0, y0, HH), masse=.8, son="verre", note="opaline ; se balance avec le fil", contact=("plafonnier_chambre", "ampoule_chambre"))]
    b = verre_ampoule(0, 0, "ampoule_morte"); zz = max(v.co.z for q in b for v in q.data.vertices); P.append(Piece("ampoule_chambre", poser(b, (x0, y0, zs - .0040 - zz)), "libre", masse=.03, son="verre", note="grillée", contact=("plafonnier_chambre",)))
    f = [(x, y0 + .0015 * math.sin(x * 9), HH - .0055 - .0012 * abs(math.sin(x * 7))) for x in np.linspace(x0 + .050, HX1 - .006, 40)]; w = torsade(f, pas=.045, n=3)
    for k in range(6):                                                         # staples on the ceiling
        x = x0 + .15 + k * .34; w.append(tube([(x, y0 - .0075, HH), (x, y0 - .0050, HH - .0085), (x, y0, HH - .0110), (x, y0 + .0050, HH - .0085), (x, y0 + .0075, HH)], .0011, "fer_rouille", 5))
    P.append(Piece("fil_plafond_chambre", w, son="métal", contact=("plafonnier_chambre", "chambre_plafond"))); return P


@objet((HX1 - .045, 8.80, 1.15), (HX1 + .01, 9.345, HH + .01), (-1.75, 8.55, 1.42), (HX1, 8.86, 1.24), (-2.1, 8.6, 1.9), haut=True, angle=26, expo=.4)
def interrupteur_chambre():
    """Same porcelain switch as in the living room; its flex goes up, then along the top of the wall to the ceiling line of the lamp."""
    S = sal.interrupteur_du_salon(); Q = Matrix(((0, 0, -1, sal.X1), (-1, 0, 0, 3.72), (0, 1, 0, 1.2), (0, 0, 0, 1))).inverted(); N = Matrix(((0, 0, -1, HX1), (-1, 0, 0, 8.860), (0, 1, 0, 1.2), (0, 0, 0, 1))); P = []
    for p, nom in zip(S, ("interrupteur_chambre", "interrupteur_chambre_levier")):
        garde = p.objs
        if nom == "interrupteur_chambre":                                      # the flex is made again for this wall
            garde = []
            for q in p.objs:
                if max((Q @ v.co).y for v in q.data.vertices) > .055: bpy.data.objects.remove(q)
                else: garde.append(q)
            poser(garde, M=N @ Q); hz = HH - 1.2 - .012; L = [(.0018 * math.sin(i * .8), .038 + (hz - .050 - .038) * i / 30, .0040 + .0012 * math.sin(i * 1.7)) for i in range(31)] + [tuple(v) for v in spline([(0, hz - .040, .0042), (-.008, hz - .012, .0044), (-.040, hz, .0044)], 4)] + [(-.040 - (LXY[1] - 8.860 - .040) * i / 10, hz + .0008 * math.sin(i * 2), .0044) for i in range(1, 11)]
            garde += poser(torsade(L, pas=.045, n=3), M=N)
            for y in (.16, .58, 1.00, 1.42):
                garde += poser([tube([(-.0085, y, .0010), (-.0046, y, .0060), (-.002, y, .0095), (.002, y, .0095), (.0046, y, .0060), (.0070, y, .0010)], .0011, "fer_rouille", 5)], M=N)
            P.append(Piece(nom, garde, son="porcelaine", contact=("fil_plafond_chambre", "chambre_mur_couloir")))
        else:
            P.append(Piece(nom, poser(garde, M=N @ Q), "ouvrant", tuple(N @ Vector((0, 0, .0240))), (0, 1, 0), -50, masse=.01, son="porcelaine", note="bascule ; l'ampoule est grillée", contact=("interrupteur_chambre",)))
    return P


# ------------------------------------------------------------------ what time has left
@objet((HX0, HY0, 1.6), (HX1, HY1, HH + .003), (-3.4, 9.2, 1.60), (HX0 + .1, HY1 - .1, HH - .25), (-3.6, 9.0, 1.9), haut=False, angle=40, expo=.9)
def toiles_araignee():
    """Cobwebs in the upper corners and on the wardrobe, heavy with dust."""
    P = []; o = []; T = 1.0
    def toile_(c, a, b, creux_, n=7):
        """Web hung in the corner c between the ends a and b of two edges; sags along creux_."""
        c, a, b, g = (Vector(v) for v in (c, a, b, creux_)); V, U = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n, j / n; V.append(tuple(c + (a - c) * u + (b - c) * v + g * (u * v) ** .8 * (1.2 - .3 * (u + v)) + g * .10 * noise.noise(Vector((u * 5, v * 5, c.x))))); U.append((u, 1 - v))
        F_ = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n) if i + j < 2 * n - 4]; q = make("toile", V, F_, "toile_araignee", True, U); return q
    h = HH - .004; e = .006
    o += [toile_((HX0 + e, HY1 - e, h), (HX0 + .62, HY1 - .02, h - .02), (HX0 + e, HY1 - e, h - .60), (.10, -.16, .02)), toile_((HX0 + e, HY1 - e, h - .05), (HX0 + e, HY1 - .55, h - .03), (HX0 + .03, HY1 - .03, h - .52), (.16, -.06, .0)), toile_((HX0 + e, HY0 + e, h), (HX0 + .55, HY0 + .02, h), (HX0 + .02, HY0 + .50, h), (.02, .02, -.17)), toile_((HX1 - e, HY1 - e, h), (HX1 - .60, HY1 - .02, h), (HX1 - .02, HY1 - .03, h - .50), (-.06, -.15, -.02)), toile_((-3.375, HY1 - e, 2.02), (-3.10, HY1 - e, 2.05), (-3.375, HY1 - .03, 1.62), (.02, -.05, 0)), toile_((HX1 - e, HY0 + e, h), (HX1 - .02, HY0 + .46, h - .01), (HX1 - .50, HY0 + .02, h), (-.02, .03, -.14))]
    return [Piece("toiles_araignee", o, son="", note="alpha, deux faces, sans collision")]


@objet((HX1 - .30, 9.00, -.004), (HX1 + .02, 9.90, .03), (-2.05, 9.85, .85), (HX1 - .13, 9.42, 0), (-2.3, 9.3, 1.8), angle=34, expo=.4)
def sel_seuil():
    """Salt along the threshold, on the inside: it is there to keep something in. A foot has dragged through it."""
    r = random.Random(31); xm = HX1 - .115; g = lambda y: xm + .012 * np.sin(y * 6) + .004 * bruit(y, 0 * y, 0 * y + 3, 9); lar = lambda y: .021 + .009 * bruit(y, 0 * y, 0 * y + 1, 13) + .006 * bruit(y, 0 * y, 0 * y + 2, 46); tr = lambda y: 1 - .94 * np.exp(-((y - 9.60) / .055) ** 4)
    def tas(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); q = (x - g(y)) / np.maximum(lar(y), 1e-3); q = q * (1 + .3 * bruit(x, y, 0 * x + 7, 75)); b = .0085 * (1 + .34 * bruit(y, 0 * y, 0 * y + 4, 11)) * np.exp(-1.9 * np.abs(q) ** 1.45) * np.clip(np.minimum(y - 9.03, 9.87 - y) / .04, 0, 1) * tr(y); tn = .0019 * smooth_(bruit(x, y, 0 * x + 5, 38) + .55 * bruit(x, y, 0 * x + 6, 90), -.35, .30) * np.exp(-((y - 9.60 - (x - xm) * .25) / .05) ** 2) * np.clip((xm + .02 - x) / .03, 0, 1) * np.clip((x - xm + .17) / .05, 0, 1); b = np.maximum(b, tn); return b + .0013 * bruit(x, y, 0 * x, 200, 1) * np.clip(b / .003, 0, 1) - .0013 + sol_ch(x, y)
    X = np.linspace(xm - .18, xm + .05, 56); Y = np.linspace(9.02, 9.88, 210); o = [nappe("tas", tas, X, Y, "gros_sel", lambda x, y: float(tas(x, y) - sol_ch(x, y)) > -.00125, 5200)]; from maconnerie import maille; V, F_, U = [], [], []
    for i in range(620):                                                       # loose crystals
        y = r.uniform(9.04, 9.86); x = float(g(np.float64(y))) + r.gauss(0, .016 if r.random() < .75 else .045) if r.random() < .8 else xm - r.uniform(0, .17); y = 9.60 + r.gauss(0, .07) + (x - xm) * .25 if x < xm - .06 else y; x = min(xm + .055, max(xm - .18, x)); y = min(9.875, max(9.025, y)); t = r.uniform(.0014, .0030); z = max(float(sol_ch(x, y)), float(tas(x, y))); M = Matrix.Translation((x, y, z + t * .25)) @ Rz(r.random() * 6.3) @ Rx(r.gauss(0, .5)); k = len(V); u, v = r.random(), r.random()
        V += [tuple(M @ Vector((a * t / 2 * r.uniform(.8, 1.1), b * t / 2 * r.uniform(.8, 1.1), c * t / 2))) for a, b, c in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]; f = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; F_ += [tuple(k + q for q in a) for a in f]; U += [[(u, v), (u + .003, v), (u + .003, v + .003), (u, v + .003)]] * 5
    o.append(maille("grains", V, F_, ["gros_sel"], [0] * len(F_), U)); return [Piece("sel_seuil", o, son="gravier", note="ligne de sel posée côté chambre : elle enferme au lieu de protéger ; déjà rompue par une trace de pied", contact=("chambre_sol",))]


@objet((HX0, HY0, -.004), (HX1, HY1, .09), (-4.2, 9.55, 1.05), (-4.95, 8.0, 0) if 0 else (-1.75, 8.00, .02), (-3.0, 9.4, 1.9), angle=34, expo=.4)
def gravats_chambre():
    """Plaster fallen under the breaches of the walls."""
    r = random.Random(43); o = []; pris = []
    for x0, y0, e, n in ((-1.95, 7.90, .10, 15), (-3.12, 7.93, .07, 7), (-1.95, 10.72, .11, 9), (HX0 + .10, 10.45, .07, 6)):
        for k in range(n):
            t = .040 * (1 - k / n) ** 1.8 + .0055; x, y = x0 + r.gauss(0, e), y0 + abs(r.gauss(0, e * .7)) * (1 if y0 < 9 else -1); x, y = min(HX1 - .05, max(HX0 + .05, x)), min(HY1 - .055, max(HY0 + .055, y))
            if any(math.hypot(x - u, y - v) < (t + w) * .9 for u, v, w in pris): continue
            pris.append((x, y, t)); g = gravat(t, 170 + len(pris), plat=.24 if k < 3 else .4, tris=150 if k < 2 else 70 if k < 5 else 30); poser([g], M=Rx(r.uniform(-.1, .1)) @ Ry(r.uniform(-.1, .1))); poser([g], (x, y, -min(v.co.z for v in g.data.vertices) - .0010 + float(sol_ch(x, y))), r.uniform(0, 6)); o.append(g)
    return [Piece("gravats_chambre", o, masse=.8, son="gravier", note="crisse sous les pas")]


# ------------------------------------------------------------------ headscarf on the bedpost, letters
@objet((LX1 - .16, LY1 - .16, .36), (LX1 + .24, LY1 + .24, .90), (-2.50, 9.95, 1.10), (LX1 + .02, LY1 + .02, .69), (-2.6, 9.6, 2.0), angle=26, expo=.5, fond=("lit_fer", "pommeau_lit", "sommier", "matelas", "drap_lit", "couverture_lit"))
def foulard_lit():
    """Her fringed headscarf, tied round the post at the foot of the bed."""
    x0, y0 = POT; T = SIZE["amendil"]; o = []; z0 = .795; r = random.Random(14); q = []
    n = 26; A = []                                                             # wrap: a twisted band round the post
    for i in range(n + 1):
        t = i / n * 2 * PI * 1.04 - .5; R_ = RP + .010; z = z0 + .010 * math.sin(t); A.append([((R_ + .0085 * math.cos(a) + .0022 * math.sin(a * 5 + t * 3)) * math.cos(t), (R_ + .0085 * math.cos(a) + .0022 * math.sin(a * 5 + t * 3)) * math.sin(t), z + .021 * math.sin(a) * (1 + .15 * math.sin(a * 4 + t * 2))) for a in np.linspace(0, 2 * PI, 15)[:-1]])
    o.append(loft(A, "amendil", (True, True), deg=70)); d = Vector((.97, .24, 0)).normalized(); lat = Vector((-d.y, d.x, 0))
    k = solide(lambda x, y, z: ellips(x, y, z, (0, 0, 0), (.021, .019, .023)) + .0030 * np.sin(np.arctan2(z, x) * 4 + y * 90) + .0016 * bruit(x, y, z, 60), (-.030, -.028, -.032), (.030, .028, .032), .0030, "amendil", 420, "noeud"); boxuv(k); o += poser([k], tuple(d * (RP + .020) + Vector((0, 0, z0 - .002))))
    for s, L, w0 in ((-1, .245, .105), (1, .310, .130)):                       # two ends, pleated at the knot, opening like fans
        nu, nv = 22, 20; V, U = [], []
        for j in range(nv):
            q_ = j / (nv - 1); w = .016 + w0 * q_ ** .8
            for i in range(nu):
                a = i / (nu - 1) - .5; pli = (.013 * q_ ** .7 + .004) * math.sin(a * 21 + s) ; p = d * (RP + .024 + .010 * math.sin(q_ * 2.6) + pli) + lat * (s * (.010 + .034 * q_) + a * w) + Vector((0, 0, z0 - .010 - q_ * L - .050 * q_ * (.5 - abs(a)) * 1.6)); V.append(tuple(p)); U.append((.02 + (a + .5) * .34 + (.45 if s > 0 else 0), .02 + (1 - q_) * .30))
        b = make("pan", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], "amendil", True, U); m = b.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = .0011, 0; apply(b); o.append(lisser(b, 80)); bas = [Vector(V[(nv - 1) * nu + i]) for i in range(nu)]
        for i in range(nu - 1):                                                # knotted fringe
            for f in (.25, .75):
                p = bas[i].lerp(bas[i + 1], f); e = p + Vector((r.gauss(0, .003), r.gauss(0, .003), -r.uniform(.030, .042))); o.append(tube([p + Vector((0, 0, .002)), (p + e) / 2 + Vector((r.gauss(0, .0015), r.gauss(0, .0015), 0)), e], .0009, r.choice(("laine_rouge", "cordon", "noir_use")), 3))
    return [Piece("foulard_lit", poser(o, (x0, y0, 0)), "libre", masse=.12, son="tissu", note="foulard noir à franges, noué au montant", contact=("lit_fer", "pommeau_lit", "couverture_lit", "drap_lit"))]


@objet((-3.98, 8.06, 0), (-3.36, 8.98, .20), (-3.05, 8.55, .95), (-3.665, 8.52, .02), (-3.1, 9.0, 1.4), angle=26, expo=1.4)
def lettres_valise():
    """Nine airmail letters from the husband who left to work in France, tied with red wool; the last was never opened."""
    G = Tr(-3.700, 8.62, .0078) @ Rz(PI / 2 + .42); o = []; r = random.Random(6); w, h = .150, .100; z = 0
    for k in range(9):
        e = r.uniform(.0018, .0036); M = Tr(r.uniform(-.003, .003), r.uniform(-.0025, .0025), z) @ Rz(r.gauss(0, .025)); a = feuille("avion", w, h, nu=4, nv=3, f=lambda x, y: .0006 * math.sin(x * 30 + k) + .0003); b = feuille("avion_dos", w, h, nu=1, nv=1); c = [make("tr", [(sx * w / 2, sy * h / 2, zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for zz in (0, e)], [(2 * i, 2 * ((i + 1) % 4), 2 * ((i + 1) % 4) + 1, 2 * i + 1) for i in range(4)], "papiers_chambre", False, [papier("kraft", .3 + .05 * (i // 2), .4 + .2 * (i % 2)) for i in range(8)])]
        o += poser(poser([a], (0, 0, e)) + poser([b], M=Rx(PI)) + c, M=M); z += e + .0005
    z += .0008; fl = [[(-.018 + .003 * math.sin(t * 7), s * (h / 2 + .0040), t * z) for t in (.0, .5, 1)] for s in (-1, 1)]; o += [tube(spline([(-.016, -h / 2 - .0036, -.0004), (-.015, -h / 2 - .0040, z * .5), (-.016, -h / 2 - .0020, z + .0005), (-.014, 0, z + .0010), (-.016, h / 2 + .0020, z + .0005), (-.015, h / 2 + .0040, z * .5), (-.016, h / 2 + .0036, -.0004)], 3), .0012, "laine_rouge", 5), tube(spline([(-w / 2 - .0036, .004, -.0004), (-w / 2 - .0040, .005, z * .5), (-w / 2 - .002, .004, z + .0008), (-.014, .003, z + .0022), (w / 2 + .002, .004, z + .0008), (w / 2 + .0040, .005, z * .5), (w / 2 + .0036, .004, -.0004)], 3), .0012, "laine_rouge", 5)]
    for s in (-1, 1):
        o += [tube(spline([(-.014, .003, z + .0028), (-.014 + s * .016, .014, z + .0050), (-.014 + s * .030, .008, z + .0030), (-.014 + s * .016, .001, z + .0034), (-.014, .003, z + .0036)], 4), .0011, "laine_rouge", 5), tube(spline([(-.014, .003, z + .0030), (-.014 + s * .012, -.012, z + .0024), (-.014 + s * .010, -.030, z + .0016)], 4), .0011, "laine_rouge", 5)]
    return [Piece("lettres_valise", poser(o, M=G), "libre", masse=.1, son="papier", note="dans la valise ; paquet de lettres de France", contact=("valise", "valise_couvercle", "valise_sangles"))]


if __name__ == "__main__":
    principal()
