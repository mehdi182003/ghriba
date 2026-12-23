"""The bed of Nna Tassadit and what stands round it. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_lit.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
from objets_chambre import *
from formes import tissu

lieu("chambre")
LX0, LX1, LY0, LY1 = -5.255, -3.315, 7.905, 9.145              # axes of the four posts: head at -x, one side against the wall
MZ0, MZ1 = .455, .625                                          # mattress: underside, top
MX0, MX1, MY0, MY1 = LX0 + .035, LX1 - .035, LY0 + .010, LY1 - .012
LITERIE = ("lit_fer", "sommier", "matelas", "drap_lit", "traversin", "oreiller", "couverture_lit")


def creux(x, y):
    """How far the bed sank under her: forty years on the side of the window, knees drawn up a little."""
    x, y = np.asarray(x, float), np.asarray(y, float); c = 8.60 + .05 * np.sin((x + 5.0) * 2.1)
    p = .030 * np.exp(-((x + 4.72) / .20) ** 2) + .052 * np.exp(-((x + 4.18) / .23) ** 2) + .020 * np.exp(-((x + 3.68) / .24) ** 2)
    return p * np.exp(-((y - c) / (.165 + .02 * np.sin(x * 3))) ** 2) + .010 * np.exp(-((y - 9.10) / .09) ** 2 - ((x + 4.25) / .40) ** 2)


def dessus(x, y):
    """Height of the mattress, with its rounded edges."""
    e = np.minimum(np.minimum(x - MX0, MX1 - x), np.minimum(y - MY0, MY1 - y)); r = .050
    return MZ1 - creux(x, y) - (r - np.sqrt(np.clip(r * r - np.clip(r - e, 0, r) ** 2, 0, None)))


# ------------------------------------------------------------------ bedstead
@objet((LX0 - .05, LY0 - .05, 0), (LX1 + .05, LY1 + .05, 1.42), (-2.25, 10.45, 1.45), (-4.15, 8.70, .62), (-3.0, 10.5, 2.2), angle=48, expo=.6)
def lit_fer():
    """Black lacquered iron with brass: bent rails, scrolls, cast rosettes, one knob that unscrews, coil springs one can see from under."""
    m = "fer_laque"; o = []; yc = (LY0 + LY1) / 2; W = LY1 - LY0; hw = W / 2; P = []
    def pommeau(k=1.0):
        return [tour(arrondi([(0, 0), (.0120 * k, 0), (.0135 * k, .004), (.0095 * k, .008), (.0100 * k, .012), (.0215 * k, .022), (.0250 * k, .036), (.0215 * k, .050), (.0100 * k, .059), (.0060 * k, .063), (0, .0645)], [0, .001, .002, .001, .002, .008, .010, .008, .004, .002, 0], 3), "laiton", 28)]
    def panneau_lit(x, hm, ha, d, nb):
        """One end of the bed. hm: posts, ha: top of the arch, d: which way it faces."""
        F_ = Matrix(((0, 0, 1, x), (1, 0, 0, yc), (0, 1, 0, 0), (0, 0, 0, 1))); q = []
        for s in (-1, 1):
            q += [tube([(s * hw, z, 0) for z in (.030, hm)], .0165, m, 18), tour(arrondi([(0, 0), (.020, 0), (.023, .006), (.020, .022), (.0165, .030), (0, .030)], [0, .003, .004, .004, .002, 0], 2), m, 18, (s * hw, .001, 0), (-PI / 2, 0, 0))]
            for z in (hm - .012, hm - .30, .33):                               # brass collars
                q.append(tour(arrondi([(.0160, -.010), (.0205, -.008), (.0188, 0), (.0205, .008), (.0160, .010)], .002, 2), "laiton", 20, (s * hw, z, 0), (-PI / 2, 0, 0)))
        arc = lambda t: (-hw + 2 * hw * t, hm - .30 + (ha - hm + .30) * (math.sin(PI * t) ** .62)); A_ = [arc(t) for t in np.linspace(0, 1, 34)]; q.append(tube([(*a, 0) for a in A_], .0125, m, 12)); zb, zt = .33, hm - .30
        q += [tube([(-hw, z, 0), (hw, z, 0)], .0110, m, 12) for z in (zb, zt)]; haut = lambda y: float(np.interp(y, [a[0] for a in A_], [a[1] for a in A_]))
        ys = np.linspace(-hw, hw, nb + 2)[1:-1]
        for i, y in enumerate(ys):
            centre = i == nb // 2 and nb % 2
            q.append(tube([(y, zb, 0), (y, zt if centre else haut(y), 0)], .0058, m, 8))
            for z in ((zb + zt) / 2,):
                q.append(tour(arrondi([(.0056, -.016), (.0100, -.009), (.0125, 0), (.0100, .009), (.0056, .016)], .003, 2), "laiton", 14, (y, z, 0), (-PI / 2, 0, 0)))
            q.append(tour(arrondi([(.0056, -.007), (.0092, -.005), (.0092, .005), (.0056, .007)], .001, 1), m, 12, (y, zt + .010, 0), (-PI / 2, 0, 0)))
        def volute(cx, cz, r0, sg, tours=1.55, bas=0.0, k=1):
            return [(cx + sg * r0 * (1 - .80 * t) * math.cos(bas + k * t * tours * 2 * PI), cz + r0 * (1 - .80 * t) * math.sin(bas + k * t * tours * 2 * PI), 0) for t in np.linspace(0, 1, 34)]
        zc = (zt + ha) / 2 - .01; rr = (ha - zt) * .30
        for s in (-1, 1):                                                      # scrolls each side of the medallion
            q.append(tube(volute(s * (.052 + rr), zc, rr, s, 1.5, PI, -1), [.0058] * 30 + [.0066, .0076, .0086, .0060], m, 8, flat=1.15)); b = tour(arrondi([(.0056, -.006), (.0088, -.004), (.0088, .004), (.0056, .006)], .001, 1), "laiton", 12, (s * .050, zc, 0), (0, PI / 2, 0)); q.append(b)
        me = tour(arrondi([(0, .010), (.012, .009), (.016, .004), (.026, .006), (.038, .004), (.044, .0), (.038, -.004), (0, -.005)], [0, .003, .002, .003, .002, .002, .001, 0], 2), "laiton", 40, (0, 0, 0))      # cast rosette, eight petals
        for v in me.data.vertices:
            a, rho = math.atan2(v.co.y, v.co.x), math.hypot(v.co.x, v.co.y)
            if rho > .018:
                f = 1 + .13 * math.cos(8 * a) * (rho - .018) / .026; v.co.x, v.co.y = v.co.x * f * .86, v.co.y * f * 1.18
        q += poser([me], M=Tr(0, zc, 0) @ (Matrix.Identity(4) if d > 0 else Ry(PI)))
        return poser(q, M=F_)
    o += panneau_lit(LX0, 1.24, 1.375, 1, 7); o += panneau_lit(LX1, .86, .985, 1, 7)
    for x, hm in ((LX0, 1.24), (LX1, .86)):
        for s in (-1, 1):
            q = poser(pommeau(), (x, yc + s * hw, hm - .004))
            if x == LX1 and s > 0:
                c = (x, yc + s * hw, hm - .004); q.append(tube([(x, yc + s * hw, hm - .030), (x, yc + s * hw, hm)], .0075, "laiton", 12)); o.append(tour([(.0092, 0), (.0130, 0), (.0130, .0010), (.0092, .0010)], "noir", 18, (x, yc + s * hw, hm - .0005))); P.append(Piece("pommeau_lit", q, "libre", (c[0], c[1], c[2] + .03), masse=.18, son="laiton", note="se dévisse : le montant du lit est creux", contact=("lit_fer",)))
            else:
                o += q
    for y in (LY0 + .004, LY1 - .004):                                         # side rails: angle iron, hooked on the posts
        s = 1 if y > yc else -1; o += [box((LX1 - LX0 - .030, .0040, .042), ((LX0 + LX1) / 2, y, .405), m, bev=.0010), box((LX1 - LX0 - .030, .032, .0040), ((LX0 + LX1) / 2, y - s * .016, .386), m, bev=.0010)]
        for x in (LX0 + .022, LX1 - .022):
            o.append(box((.030, .012, .062), (x, y, .402), m, bev=.003))
    o.insert(0, None); P.insert(0, Piece("lit_fer", o, masse=42, son="métal", note="on peut se cacher dessous : 36 cm sous les ressorts")); return P


@objet((LX0 - .01, LY0 - .01, .33), (LX1 + .01, LY1 + .01, .47), (-2.75, 9.75, .10), (-4.0, 8.6, .42), (-3.2, 9.9, .35), angle=52, expo=1.6, fond=("lit_fer", "pommeau_lit"))
def sommier():
    """Wire base: a net of long links held by small coil springs at both ends, sagging where she slept."""
    o = []; z0 = .4270; x0, x1 = LX0 + .11, LX1 - .11; ny = 15; ys = np.linspace(LY0 + .055, LY1 - .055, ny); f = lambda x, y: z0 - .028 * math.exp(-((y - 8.60) / .26) ** 2 - ((x + 4.2) / .55) ** 2); n = 22; dx = (x1 - x0) / n; r = random.Random(331)
    for x, s in ((LX0 + .030, 1), (LX1 - .030, -1)):
        o.append(box((.030, LY1 - LY0 - .040, .0040), (x, (LY0 + LY1) / 2, z0), "fer_rouille", bev=.0010))
    for i, y in enumerate(ys):
        for x, s in ((x0, -1), (x1, 1)):                                       # coil springs
            L = .074; o.append(tube([(x + s * L * t, y + .0068 * math.cos(t * 9 * 2 * PI), f(x, y) + (z0 - f(x, y)) * t + .0068 * math.sin(t * 9 * 2 * PI)) for t in np.linspace(0, 1, 82)], .0011, "fer_rouille", 4, cap=False))
        for k in range(n):                                                     # long links, each hooked on the next
            a, b = x0 + k * dx, x0 + (k + 1) * dx; y_ = y + (.018 if k % 2 else 0) - .009; o.append(tube([(a - .004, y, f(a, y) + .0012), (a + .012, y_ - .007 + .007 * (k % 2), f(a, y)), (b - .012, y_ + .007 * (k % 2), f(b, y)), (b + .004, y, f(b, y) - .0012)], .0011, "fer_rouille", 4, cap=False))
    for k in range(0, n + 1, 2):                                               # cross wires
        x = x0 + k * dx; o.append(tube([(x, y, f(x, y) - .0015) for y in np.linspace(ys[0], ys[-1], 12)], .0010, "fer_rouille", 4))
    return [Piece("sommier", o, son="métal", note="grince : un son pour qui s'assoit ou se cache dessous")]


# ------------------------------------------------------------------ mattress, linen, blanket
def nappe_uv(f, X, Y, mat, k=1.0, du=0.0, dv=0.0, tourne=False):
    """Height field with the true lengths of the cloth as UV."""
    T = SIZE[mat] / k; return nappe("nappe", f, X, Y, mat, uvs=(lambda x, y: ((y / T + dv, x / T + du) if tourne else (x / T + du, y / T + dv))))


@objet((MX0 - .02, MY0 - .02, .40), (MX1 + .02, MY1 + .02, .68), (-2.55, 10.25, 1.30), (-4.0, 8.75, .55), (-3.2, 10.3, 2.1), angle=46, expo=.5, fond=("lit_fer", "pommeau_lit", "sommier"))
def matelas():
    """Wool mattress in striped ticking, tufted, piped, with the hollow she left in it."""
    r = random.Random(341); cx, cy = (MX0 + MX1) / 2, (MY0 + MY1) / 2; hx, hy = (MX1 - MX0) / 2, (MY1 - MY0) / 2; TX = [MX0 + (i + .5) * 2 * hx / 7 for i in range(7)]; TY = [MY0 + (j + .5) * 2 * hy / 5 for j in range(5)]; C = [(x + r.uniform(-.012, .012), y + r.uniform(-.010, .010)) for x in TX for y in TY]
    n1, n2 = 74, 52; o = []
    def capiton(x, y):
        z = np.zeros_like(x)
        for a, b in C:
            d = np.hypot(x - a, y - b); z = z + .017 * np.exp(-(d / .030) ** 1.4) + .008 * np.exp(-(d / .085) ** 2)
        return z
    V, UV, G = [], [], []; T = SIZE["toile_matelas"]; rr = .040; pr = []                  # section of the edge: from the middle of the side, over the roll, to the flat
    U = np.linspace(-1, 1, n1); W = np.linspace(-1, 1, n2); XX, YY = np.meshgrid(U, W, indexing="ij"); sq = lambda t: np.sign(t) * (1 - (1 - np.abs(t)) ** 1.0); X, Y = cx + hx * sq(XX), cy + hy * sq(YY)
    for haut in (1, -1):
        e = np.minimum(hx - np.abs(X - cx), hy - np.abs(Y - cy)); bord = np.sqrt(np.clip(1 - (1 - np.clip(e / rr, 0, 1)) ** 2, 0, 1)); mi = (MZ0 + MZ1) / 2
        zt = MZ1 - creux(X, Y) - capiton(X, Y) + .004 * bruit(X, Y, 0 * X, 5); zb = MZ0 - .020 * np.exp(-((Y - 8.60) / .26) ** 2 - ((X + 4.2) / .55) ** 2) + capiton(X, Y) * .5; Z = mi + (zt - mi) * (.30 + .70 * bord) if haut > 0 else mi + (zb - mi) * (.30 + .70 * bord)
        ren = .012 * (1 - bord); q = make("face", np.c_[(X + np.sign(XX) * ren * (np.abs(XX) > .999)).ravel(), (Y + np.sign(YY) * ren * (np.abs(YY) > .999)).ravel(), Z.ravel()].tolist(), [tuple(k)[::haut] for i in range(n1 - 1) for j in range(n2 - 1) for k in ((i * n2 + j, (i + 1) * n2 + j, (i + 1) * n2 + j + 1, i * n2 + j + 1),)], "toile_matelas", True, np.c_[(Y.ravel() / T), (X.ravel() / T)].tolist()); o.append(q)
        if haut > 0: Ht = Z; Xb, Yb = X + np.sign(XX) * ren * (np.abs(XX) > .999), Y + np.sign(YY) * ren * (np.abs(YY) > .999)
        else: Hb = Z
    tour_ = [(i, 0) for i in range(n1 - 1)] + [(n1 - 1, j) for j in range(n2 - 1)] + [(i, n2 - 1) for i in range(n1 - 1, 0, -1)] + [(0, j) for j in range(n2 - 1, 0, -1)]; m = len(tour_); A_ = []; l = 0; uv = []; c_ = Vector((cx, cy, 0)); prec = None
    for k in range(m + 1):                                                     # the sides, bulging, quilted in two rows
        i, j = tour_[k % m]; p = Vector((Xb[i, j], Yb[i, j], 0)); l += (p - prec).length if prec else 0; prec = p; d = Vector((math.copysign(1, U[i]) if abs(U[i]) > .999 else 0, math.copysign(1, W[j]) if abs(W[j]) > .999 else 0, 0)).normalized()
        for t in np.linspace(0, 1, 6):
            z = Hb[i, j] + (Ht[i, j] - Hb[i, j]) * t; A_.append(tuple(p + d * (.010 * math.sin(PI * t) * (1 + .35 * math.sin(l * 42))) + Vector((0, 0, z)))); uv.append((l / T, z / T + .3))
    q = make("cote", A_, [(k * 6 + t, (k + 1) * 6 + t, (k + 1) * 6 + t + 1, k * 6 + t + 1) for k in range(m) for t in range(5)], "toile_matelas", True, uv)
    if sum(f.normal.dot(f.center - Vector((cx, cy, f.center.z))) for f in q.data.polygons) < 0:
        q.data.flip_normals()
    o.append(q)
    for H in (Ht, Hb):                                                         # piping round both faces
        o.append(passepoil([Vector((Xb[i, j], Yb[i, j], H[i, j])) for i, j in tour_], .0050, "toile_matelas", 1, 6))
    for a, b in C:                                                             # wool tufts pulled through
        z = MZ1 - float(creux(a, b)) - .021; o.append(tour(arrondi([(0, 0), (.0085, .001), (.0105, .004), (.0060, .0070), (0, .0076)], .002, 2), "fil", 10, (a, b, z)))
    return [Piece("matelas", o, masse=14, son="tissu", note="le creux de son corps y est resté")]


def drap_z(x, y):
    """Sheet lying on the mattress: small creases running to the hollow."""
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.arctan2(y - 8.60, (x + 4.2) * .45); d = np.hypot((x + 4.2) * .45, y - 8.60)
    pl = (np.abs(np.sin(a * 9 + bruit(x, y, 0 * x, 4) * 3)) ** 3) * np.exp(-((d - .26) / .10) ** 2) * .0085 + (np.abs(bruit(x * .5, y * 1.6, 0 * x, 15)) ** .8) * .0070 + .0025 * bruit(x, y, 0 * x, 34); return dessus(x, y) + .0065 + pl


@objet((MX0 - .04, MY0 - .04, .30), (MX1 + .04, MY1 + .10, .69), (-2.55, 10.25, 1.30), (-4.1, 8.75, .55), (-3.2, 10.3, 2.1), angle=46, expo=.3, fond=("lit_fer", "pommeau_lit", "sommier", "matelas"))
def drap_lit():
    """Bottom sheet, tucked in along the wall, pulled loose on the open side near the pillow; the hem hangs."""
    T = SIZE["drap_lave"]; nu, nv = 150, 104; x = np.linspace(MX0 + .004, MX1 - .004, nu); lt = MY1 - MY0; rc = .060; bord = MY1 + .036
    tombe = .13 + .055 * np.sin((x + 5.0) * 2.3 + .6) - .10 * np.exp(-((x + 3.55) / .16) ** 2)                        # how far it hangs on the open side
    V, UV = [], []; long_ = lt + .02
    for i, X in enumerate(x):
        tot = long_ + tombe[i]
        for v in np.linspace(0, 1, nv):
            s = v * tot; y = MY0 + .006 + s
            if y < bord - rc:
                Y, Z = y, float(drap_z(X, y))
            else:                                                              # over the roll of the edge, then down with soft folds
                a = min((y - bord + rc) / rc, PI / 2); reste = max(0, y - bord + rc - rc * PI / 2); z0 = float(drap_z(X, min(y, bord - rc))); pl = .5 + .5 * math.sin(X * 21 + 1.2 * math.sin(X * 6)); Y = bord - rc + rc * math.sin(a) + reste * .10 * pl + .014 * min(1, reste / .08) * pl; Z = z0 - rc * (1 - math.cos(a)) - reste * .985
            V.append((X, Y, Z)); UV.append((X / T, s / T))
    o = make("drap", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], "drap_lave", True, UV); m = o.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = .0016, 0; apply(o); return [Piece("drap_lit", [alleger(o, 17000)], masse=.9, son="tissu", note="empreinte du corps", contact=("matelas",))]


@objet((MX0 - .04, MY0 - .04, .55), (MX0 + .74, MY1 + .05, .96), (-3.75, 9.95, 1.30), (-5.0, 8.62, .70), (-3.9, 10.2, 2.0), angle=34, expo=.3, fond=("lit_fer", "pommeau_lit", "sommier", "matelas", "drap_lit"))
def oreillers():
    """Long bolster and a square pillow, dented by a head; two long white hairs are on it."""
    P = []; s = SIZE["drap_lave"]; w, h = 1.12, .24; nu, nv = 74, 18; V, F_, uv, b = housse_plate(w, h, nu, nv, s); V = [(x, y, z + .004 * noise.noise(Vector((x * 9, y * 9, 1)))) for x, y, z in V]; o, _ = gonfler(V, F_, uv, "drap_lave", .15, tris=5200, bord=b, volume=w * h * .15 * .50, pression=7, images=34, raide=11, pli=.03, lisse=1, name="traversin"); o = alleger(o, 5200)
    poser([o], M=Tr(MX0 + .125, (MY0 + MY1) / 2 + .01, .70) @ Rz(PI / 2)); support = nappe("s", lambda x, y: drap_z(x, y), np.linspace(MX0, MX0 + .75, 40), np.linspace(MY0, MY1, 60), "drap_lave"); deposer([o], [support]); reposer_ = o; P.append(Piece("traversin", [o], "libre", masse=1.2, son="tissu", contact=("drap_lit",)))
    w, h = .62, .60; n = .0150; V, F_, uv, b = housse_plate(w, h, round(w / n), round(h / n), s); V = [(x, y, z + .004 * noise.noise(Vector((x * 9 + 4, y * 9, 1)))) for x, y, z in V]; q, _ = gonfler(V, F_, uv, "drap_lave", .11, tris=6500, bord=b, volume=w * h * .15 * .27, pression=5, images=34, raide=11, pli=.03, lisse=1, name="oreiller")
    for v in q.data.vertices:                                                  # the dent of a head, only on top
        x, y, z = v.co
        if z > 0:
            d = math.hypot((x - .03) / .125, (y + .02) / .150); v.co.z = z * (1 - .55 * math.exp(-d * d)) + .005 * math.exp(-((d - 1.25) / .25) ** 2)
    for v in q.data.vertices:
        v.co.z *= .74
    q = alleger(q, 6500); poser([q], M=Tr(MX0 + .375, 8.615, .78) @ Ry(math.radians(17)) @ Rz(.07)); epouser(q, [support, o], .0015); T_ = arbre(q); H = []; r = random.Random(4)
    for k in range(4):                                                         # hairs
        x, y, a = MX0 + .34 + r.uniform(-.09, .12), 8.62 + r.uniform(-.12, .10), r.uniform(0, 6); C = []
        for t in range(26):
            a += r.gauss(0, .16) + .03; x += .011 * math.cos(a); y += .011 * math.sin(a); g = T_.ray_cast(Vector((x, y, 1.4)), Vector((0, 0, -1)))
            if not g[0]:
                break
            C.append(g[0] + Vector((0, 0, .0010)))
        if len(C) > 5:
            H.append(tube(C, .00035, "fil", 4, cap=False))
    bpy.data.objects.remove(support); P.append(Piece("oreiller", [q] + H, "libre", masse=.8, son="tissu", note="creux de la tête, quelques cheveux blancs très longs", montre=0, contact=("drap_lit", "traversin"))); return P


def epouser(o, sol, marge=.0015, pas=.05):
    """Lets a stuffed thing sink until its underside follows what it lies on, along x and y."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    deposer([o], sol, marge); A = [arbre(q) for q in sol]; W = np.array([v.co for v in o.data.vertices]); lo = W.min(0); n = np.ceil((W.max(0) - lo) / pas).astype(int) + 1; C = np.full((n[0], n[1]), np.nan)
    for p in W:
        h = [a.ray_cast(Vector(p) + Vector((0, 0, .0)), Vector((0, 0, -1)))[0] for a in A]; h = [q.z for q in h if q]
        if h:
            i, j = ((p[:2] - lo[:2]) / pas).astype(int); d = p[2] - max(h); C[i, j] = d if np.isnan(C[i, j]) else min(C[i, j], d)
    ok = ~np.isnan(C); C[~ok] = 0; w = gaussian_filter(ok.astype(float), .8); G = gaussian_filter(np.where(ok, C, 0), .8) / np.maximum(w, 1e-3); d = map_coordinates(G, ((W[:, :2] - lo[:2]) / pas - .5).T, order=1, mode="nearest"); m = .92
    for v, k in zip(o.data.vertices, d):
        v.co.z -= max(0, float(k)) * m
    deposer([o], sol, marge); return o


def tapis_de_laine(P3, nu, nv, UV, corps, tris, frames=42, tenu=lambda i, j: False):
    """Drops a woven blanket given by its folded starting shape."""
    o = make("couverture", P3, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], "couverture_laine", True, UV)
    o = tissu(o, corps, lambda k: tenu(k // nv, k % nv), frames, masse=1.1, pli=6.0, amorti=2.5, tris=tris, ep=.0065, auto=True, raide=34); return o


def corps_lit(forme=None, pas=.034):
    """What the blanket falls on: the bed under its sheet, and its side down to the floor. forme: extra height."""
    x = np.arange(MX0 - .02, MX1 + .03, pas); yb = MY1 + .054; y = np.concatenate([np.arange(MY0 - .02, MY1 - .06, pas), np.linspace(MY1 - .055, yb, 10), [yb + .002]]); rc = .075; f = lambda a, b: np.where(b > yb + .001, .05, dessus(np.clip(a, MX0 + .05, MX1 - .05), np.clip(b, MY0 + .05, MY1 - .05)) + .010 - (rc - np.sqrt(np.clip(rc * rc - np.clip(b - yb + rc, 0, rc) ** 2, 0, None))) + (forme(a, b) if forme else 0)); q = nappe("corps", f, x, y, "drap_lave"); return q


@objet((MX0 - .02, MY0 - .04, .12), (MX1 + .05, MY1 + .28, .92), (-2.35, 10.35, 1.45), (-4.0, 8.85, .55), (-3.2, 10.4, 2.2), angle=46, expo=.3, fond=("lit_fer", "pommeau_lit", "sommier", "matelas", "drap_lit", "traversin", "oreiller"))
def couverture_lit():
    """Woven blanket thrown back from the head: somebody pushed it away and got up."""
    L, W = 1.46, 1.66; nu, nv = 74, 84; a = np.linspace(0, L, nu); b = np.linspace(0, W, nv); T = SIZE["couverture_laine"]; V, UV = [], []; p0, p1 = np.array([.96, .05]), np.array([.66, 1.42]); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([d[1], -d[0]]); n = n if n[0] > 0 else -n; rc = .030
    for A in a:                                                                # a: from the foot towards the head, b: from the wall outwards
        for B in b:
            p = np.array([A, B]); q = float((p - p0) @ n) + .05 * math.sin(B * 5); h = 0.0
            if q > 0:                                                          # beyond the crease: rolls over and lies back
                t = q / rc
                if t < PI: p = p - n * q + n * rc * math.sin(t); h = rc * (1 - math.cos(t))
                else: p = p - n * q - n * (q - PI * rc); h = 2 * rc + .010 * math.sin(p[0] * 9 + p[1] * 6)
            x, y = MX1 - .010 - p[0], MY0 + .012 + p[1]; V.append((x, y, .700 + h + .008 * noise.noise(Vector((x * 5, y * 5, 2))))); UV.append((B / T + .1, A / T + .06))
    c = corps_lit(); o = tapis_de_laine(V, nu, nv, UV, [c], 15000, tenu=lambda i, j: (j == 0 and i < nu * .62) or i == 0 and j < nv * .72); bpy.data.objects.remove(c)
    return [Piece("couverture_lit", [o], masse=4, son="tissu", note="laine tissée, rejetée vers le pied ; tissu simulable", contact=("drap_lit", "matelas", "lit_fer"))]


if __name__ == "__main__":
    principal()
