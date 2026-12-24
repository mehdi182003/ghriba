"""The bed of Nna Tassadit and what stands round it. Same rules as objets_chambre.py, same folder (chambre/).

usage: objets_lit.py [name ...] [--image] [--res=1000x750] [--spp=24]
"""
import atelier
from objets_chambre import *
from formes import tissu

from objets_salon import tiroir
from textures_chambre import PAPIERS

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
    o = []; z0 = .4270; x0, x1 = LX0 + .11, LX1 - .11; ny = 15; ys = np.linspace(LY0 + .055, LY1 - .055, ny); f = lambda x, y: z0 - .028 * math.exp(-((y - 8.60) / .26) ** 2 - ((x + 4.2) / .55) ** 2); n = 18; dx = (x1 - x0) / n; r = random.Random(331)
    for x, s in ((LX0 + .030, 1), (LX1 - .030, -1)):
        o.append(box((.030, LY1 - LY0 - .040, .0040), (x, (LY0 + LY1) / 2, z0), "fer_rouille", bev=.0010))
    for i, y in enumerate(ys):
        for x, s in ((x0, -1), (x1, 1)):                                       # coil springs
            L = .074; o.append(tube([(x + s * L * t, y + .0068 * math.cos(t * 9 * 2 * PI), f(x, y) + (z0 - f(x, y)) * t + .0068 * math.sin(t * 9 * 2 * PI)) for t in np.linspace(0, 1, 40)], .0011, "fer_rouille", 3, cap=False))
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
    n1, n2 = 62, 44; o = []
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
        o.append(passepoil([Vector((Xb[i, j], Yb[i, j], H[i, j])) for i, j in tour_], .0050, "toile_matelas", 2, 5))
    o[0], o[1] = alleger(o[0], 4200), alleger(o[1], 1200)
    for a, b in C:                                                             # wool tufts pulled through
        z = MZ1 - float(creux(a, b)) - .021; o.append(tour([(0, 0), (.0088, .001), (.0105, .004), (.0066, .0068), (0, .0076)], "fil", 8, (a, b, z)))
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
    o = make("drap", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], "drap_lave", True, UV); m = o.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = .0016, 0; apply(o); return [Piece("drap_lit", [alleger(o, 12500)], masse=.9, son="tissu", note="empreinte du corps", contact=("matelas",))]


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
    c = corps_lit(); o = tapis_de_laine(V, nu, nv, UV, [c], 8500, tenu=lambda i, j: (j == 0 and i < nu * .62) or i == 0 and j < nv * .72); bpy.data.objects.remove(c)
    return [Piece("couverture_lit", [o], masse=4, son="tissu", note="laine tissée, rejetée vers le pied ; tissu simulable", contact=("drap_lit", "matelas", "lit_fer"))]


@objet((MX0 - .04, MY0 - .04, .08), (MX1 + .05, MY1 + .30, 1.22), (-2.35, 10.35, 1.45), (-4.1, 8.75, .62), (-3.2, 10.4, 2.2), angle=48, expo=.3, fond=("lit_fer", "pommeau_lit", "sommier", "matelas", "drap_lit", "traversin"))
def forme_couverte():
    """What the mirror shows: the blanket drawn up over somebody who lies there, face covered, knees up, too long for the bed."""
    def forme(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); c = 8.60; g = lambda x0, y0, a, b, h, p=2.0: h * np.exp(-(np.abs((x - x0) / a) ** p) - np.abs((y - y0) / b) ** p)
        z = np.maximum.reduce([g(-4.93, c, .115, .100, .33, 2.6), g(-4.60, c, .20, .215, .235, 2.8), g(-4.28, c, .24, .185, .225, 2.8), g(-3.94, c - .085, .125, .070, .43, 2.0), g(-3.90, c + .080, .125, .070, .39, 2.0), g(-3.56, c - .07, .10, .055, .20, 2.4), g(-3.55, c + .09, .10, .055, .18, 2.4), g(-3.74, c, .19, .11, .17, 2.4), g(-4.35, c + .245, .30, .050, .13, 2.6)])
        return z + creux(x, y) * .6
    L, W = 1.92, 1.72; nu, nv = 92, 82; T = SIZE["couverture_laine"]; V, UV = [], []
    for A in np.linspace(0, L, nu):
        for B in np.linspace(0, W, nv):
            x, y = MX1 - .012 - A * (MX1 - MX0 - .03) / L, MY0 + .012 + B * .985; z = .74 + .46 * math.exp(-((x + 3.95) / .34) ** 2 - ((y - 8.60) / .34) ** 2) + .36 * math.exp(-((x + 4.72) / .36) ** 2 - ((y - 8.60) / .36) ** 2); V.append((x, y, z)); UV.append((B / T + .1, A / T + .06))
    c = corps_lit(forme, .026); o = tapis_de_laine(V, nu, nv, UV, [c], 11500, 40, tenu=lambda i, j: (i == 0 or i == nu - 1) and j < nv * .72 or j == 0); bpy.data.objects.remove(c)
    return [Piece("forme_couverte", [o], "rechange", (0, 0, 0), son="tissu", note="sans oreiller (retirer la pièce « oreiller » du reflet) ; visible seulement dans le miroir de l'armoire : y remplace couverture_lit. Quelqu'un est couché, visage couvert")]


# ------------------------------------------------------------------ bedside table and what lies on it
TN = (-4.935, 9.445, .640)                                     # front edge, middle, top of the bedside table
M_TN = Matrix(((0, -1, 0, TN[0]), (1, 0, 0, TN[1]), (0, 0, 1, 0), (0, 0, 0, 1)))        # X: +y, Y: towards the wall, Z up


@objet((-5.33, 9.24, 0), (-4.86, 9.65, .66), (-3.75, 10.25, 1.10), (-5.10, 9.44, .34), (-4.1, 9.3, 1.9), haut=True, expo=.5)
def table_nuit():
    """Bedside table in walnut: grey marble top, one drawer, one door with its key gone."""
    m, b, W, D, H_ = "noyer_verni", "bois_blanc", .360, .335, TN[2]; o = []; zt = H_ - .020; zb = .105; y0 = .018
    o += poser([moulure(W + .018, D + .012, .010, arrondi([(.004, -.020), (0, -.016), (0, -.005), (.005, 0)], [0, .003, .004, 0], 3), "marbre_gris", n=4)], (0, D / 2 + .004, H_))
    for s in (-1, 1):                                                          # tapering legs carried up as posts, panelled sides
        for y in (y0 + .018, D - .018):
            x = s * (W / 2 - .018); o.append(box((.036, .036, zt - zb), (x, y, (zt + zb) / 2), m, bev=.003)); q = box((.036, .036, zb + .01), (x, y, (zb + .01) / 2), m, bev=.003)
            for v in q.data.vertices:
                k = .60 + .40 * min(1, v.co.z / zb); v.co.x, v.co.y = x + (v.co.x - x) * k, y + (v.co.y - y) * k
            o.append(q)
        for z, h in ((zb + .025, .050), (zt - .020, .040)):
            o.append(planche(.018, D - .080, h, (s * (W / 2 - .014), D / 2 + .008, z), m))
        o += poser([panneau(D - .086, zt - zb - .100, .009, m, .022)], M=Tr(s * (W / 2 - .014), D / 2 + .008, (zt + zb) / 2 + .003) @ Rz(s * PI / 2) @ AXE_Y); o.append(planche(.0030, D - .07, zt - zb - .04, (s * (W / 2 - .0260), D / 2 + .008, (zt + zb) / 2), b, .0002, 0))
    zd = zt - .128; o += [planche(W - .040, D - .030, .012, (0, D / 2 + .006, zb + .006), b), planche(W - .040, D - .040, .008, (0, D / 2 + .010, zd - .008), b, .0006, .0002), box((W - .072, .018, .020), (0, y0 + .010, zd - .012), m, bev=.0018), box((W - .072, .018, .014), (0, y0 + .010, zt - .007), m, bev=.0015), box((W - .072, .018, .026), (0, y0 + .010, zb + .001), m, bev=.002), planche(W - .040, .005, zt - zb, (0, D - .006, (zt + zb) / 2), b, .0004, .0003), planche(W - .055, D - .11, .010, (0, D / 2 + .040, .285), b, .0006, .0002)]
    P = [Piece("table_nuit", poser(o, M=M_TN), masse=13, son="bois creux", note="un tiroir, une niche fermée avec étagère")]; w = W - .072 - .004; h = zd - .022 - (zb + .014) - .004; zc = (zd - .022 + zb + .014) / 2; d = poser(porte_meuble(w, h, m, .042, .016), M=Tr(0, y0 + .0175, zc) @ AXE_Y); hx, hy = -w / 2 - .0010, y0 - .0030
    for z in (zc - h / 2 + .055, zc + h / 2 - .055):
        fx, mo = charniere_fiche(.042, .0036); P[0].objs += poser(fx, M=M_TN @ Tr(hx, hy, z)); d += poser(mo, (hx, hy, z)); d.append(box((.0070, .0022, .013), (hx + .0040, y0 + .0004, z), "laiton", bev=.0004))
    d += poser(entree_cle(.032), M=Tr(w / 2 - .021, y0 + .0015, zc + .01) @ AXE_Y) + poser(bouton(.0100, .021), M=Tr(w / 2 - .021, y0 + .0015, zc + .060) @ AXE_Y); P.append(Piece("table_nuit_porte", poser(d, M=M_TN), "ouvrant", tuple(M_TN @ Vector((hx, hy, zc))), (0, 0, 1), -105, masse=1.1, son="bois", montre=0, contact=("table_nuit",)))
    w = W - .072 - .004; h = zt - .016 - zd; P.append(Piece("table_nuit_tiroir", poser(poser(tiroir(w, h, D - .050, m), (0, y0 - .012, zd)), M=M_TN), "ouvrant", tuple(M_TN @ Vector((0, y0 - .012, zd + h / 2))), (1, 0, 0), .21, False, 1.0, "bois", "tiroir", montre=.35, contact=("table_nuit",)))
    return P


def papier(cle, u, v):
    """Point (u, v) of a printed paper, 0..1 with v up, in the sheet papiers_chambre."""
    x, y, w, h = PAPIERS[cle]; return ((x + u * w) / 2048, 1 - (y + (1 - v) * h) / 2048)


def feuille(cle, w, h, mat="papiers_chambre", nu=2, nv=2, f=None):
    """Flat print lying in XY, centred, face up. f: height."""
    V, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv; x, y = (a - .5) * w, (b - .5) * h; V.append((x, y, f(x, y) if f else 0)); U.append(papier(cle, a, b))
    return make("feuille", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], mat, True, U)


def boite_carton(cle, w, h, e, fond="kraft", bords=None):
    """Folding carton: the print wraps over the front and the back; the edges are plain, or carry a part of the print. bords: (u0, v0, u1, v1) for the long edges, the ends. Lies in XY, face up, base at z = 0."""
    o = []
    for k, (M, a, b, c) in enumerate(((Tr(0, 0, e), w, h, cle), (Ry(PI), w, h, cle), (Tr(0, -h / 2, e / 2) @ Rx(PI / 2), w, e, fond), (Tr(0, h / 2, e / 2) @ Rx(-PI / 2), w, e, fond), (Tr(w / 2, 0, e / 2) @ Ry(PI / 2), e, h, fond), (Tr(-w / 2, 0, e / 2) @ Ry(-PI / 2), e, h, fond))):
        f = [feuille(c, a, b, nu=1, nv=1)]
        if k > 1 and bords:
            u0, v0, u1, v1 = bords[k > 3]; f = [make("bord", [(-a / 2, -b / 2, 0), (a / 2, -b / 2, 0), (a / 2, b / 2, 0), (-a / 2, b / 2, 0)], [(0, 1, 2, 3)], "papiers_chambre", True, [papier(cle, *q) for q in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])]
        o += poser(f, M=M)
    q = join(o, "boite"); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(q.data); bm.free(); q["uv"] = 1; return lisser(q, 30)


def sur_table(x, y, rz=0.0):
    return M_TN @ Tr(x, y, TN[2] + .0004) @ Rz(rz)


@objet((-5.24, 9.27, .62), (-4.90, 9.64, .82), (-4.32, 9.92, .98), (-5.07, 9.50, .70), (-4.4, 9.2, 1.7), haut=False, angle=26, expo=.5, fond=("table_nuit", "table_nuit_porte", "table_nuit_tiroir"))
def reveil():
    """Wind-up alarm clock on three feet, two bells and a hammer. It stopped at a quarter past three; both hands can be turned."""
    G = sur_table(.075, .125, .16) @ Tr(0, 0, .0526) @ Rx(-.10) @ AXE_Y; R_ = .047; o = []; c = "chrome"                      # local: X right, Y up, Z towards the sleeper
    o.append(tour(arrondi([(0, -.0240), (.030, -.0240), (.044, -.0180), (R_, -.0100), (R_, .0110), (R_ + .0022, .0135), (R_ + .0022, .0165), (R_ - .0020, .0180), (.0432, .0150), (.0432, .0075)], [0, .004, .006, .003, .001, .001, .001, .001, .0005, 0], 3), "email_vert", 56))
    o.append(tour([(R_ + .0024, .0134), (R_ + .0032, .0150), (R_ + .0024, .0168), (R_ - .0018, .0184), (.0430, .0152)], c, 56)); x, y, w, h = PAPIERS["cadran"]; n = 48; V = [(0, 0, .0085)] + [(.0436 * math.cos(2 * PI * i / n), .0436 * math.sin(2 * PI * i / n), .0085) for i in range(n)]; o.append(make("cadran", V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], "papiers_chambre", False, [papier("cadran", .5 + p[0] / .0436 * .466, .5 + p[1] / .0436 * .466) for p in V]))
    for s in (-1, 1):                                                          # bells, posts, feet
        a = PI / 2 - s * .52; d = Vector((math.cos(a), math.sin(a), 0)); B_ = Matrix.Translation(d * (R_ + .0050)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); o += poser([tour(arrondi([(0, .0165), (.0040, .0165), (.0075, .0140), (.0170, .0100), (.0225, .0010), (.0228, 0), (.0218, .0002), (.0160, .0085), (.0060, .0125), (0, .0130)], [0, .001, .002, .006, .001, .0003, .001, .006, .002, 0], 3), c, 30), tour(arrondi([(.0024, -.007), (.0024, .0160), (.0044, .0165), (.0044, .0190), (.0020, .0205), (0, .0205)], .0006, 1), c, 12)], M=B_)
        a = -PI / 2 + s * .62; d = Vector((math.cos(a), math.sin(a), 0)); B_ = Matrix.Translation(d * (R_ - .001) + Vector((0, 0, .004))) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); o += poser([tour(arrondi([(.0044, 0), (.0030, .004), (.0026, .0110), (.0046, .0145), (.0040, .0180), (0, .0186)], .0014, 2), c, 14)], M=B_)
    o += [tube([(0, R_ - .002, -.004), (0, R_ + .0120, -.004)], .0012, c, 7), tour(arrondi([(0, -.0052), (.0038, -.0050), (.0038, .0050), (0, .0052)], .0012, 1), c, 14, (0, R_ + .0150, -.004), (0, PI / 2, 0)), tube(spline([(-.0215, R_ + .0160, 0), (-.018, R_ + .0290, 0), (0, R_ + .0355, 0), (.018, R_ + .0290, 0), (.0215, R_ + .0160, 0)], 6), .0017, c, 7)]
    o += [tube([(0, -.030, -.020), (0, -.0470, -.0390)], .0022, c, 8)]           # back leg, winding keys
    for x, y, k in ((-.016, .008, 1.0), (.016, .008, 1.0), (0, -.016, .7)):
        if k < 1:                                                              # hand setting: a small knurled knob
            m_ = atelier.tour(arrondi([(.0024, -.0236), (.0024, -.0290), (.0056, -.0292), (.0056, -.0335), (0, -.0335)], .0004, 1), "laiton", 48, (x, y, 0))
            for v in m_.data.vertices:
                if v.co.z < -.0291 and math.hypot(v.co.x - x, v.co.y - y) > .0045:
                    q = 1 + .07 * math.cos(math.atan2(v.co.y - y, v.co.x - x) * 16); v.co.x, v.co.y = x + (v.co.x - x) * q, y + (v.co.y - y) * q
            o.append(m_); continue
        a_ = [(.0030 + .0062 * (1 - math.cos(t)) * .5 + .0030 * math.sin(t / 2), .0052 * math.sin(t) * (.72 + .28 * (1 - math.cos(t)) / 2)) for t in np.linspace(.35, 2 * PI - .35, 22)]      # winding key: two pierced wings on a stem
        ail = plaque([a_, [(.0092 + .0017 * math.cos(t), .0019 * math.sin(t)) for t in np.linspace(0, 2 * PI, 13)[:-1]]], .0011, .0003, "laiton"); d_ = ail.copy(); d_.data = ail.data.copy(); bpy.context.scene.collection.objects.link(d_); d_.data.transform(Rz(PI)); o += poser([ail, d_, box((.0074, .0044, .0013), (0, 0, 0), "laiton", bev=.0004)], M=Tr(x, y, -.0318) @ Rz(.5 if x < 0 else -.9) @ Rx(PI / 2 - .25)) + [tour(arrondi([(.0036, -.0236), (.0036, -.0246), (.0022, -.0254), (.0022, -.0322), (0, -.0322)], .0004, 1), "laiton", 16, (x, y, 0))]
    P = [Piece("reveil", poser(o, M=G), "libre", masse=.32, son="métal", note="arrêté à 3 h 15 ; remontoir et sonnerie", contact=("table_nuit",))]
    for n, (l, w, z, a) in {"heures": (.0225, .0042, .0100, 3.25 * 30), "minutes": (.0345, .0030, .0112, 15 * 6)}.items():
        q = plaque([[(-w * .22, -.007), (w * .22, -.007), (w * .30, 0), (w * .5, l * .55), (0, l), (-w * .5, l * .55), (-w * .30, 0)]], .0006, .0001, "noir_use"); t = [q, tour([(0, .0008), (.0024, .0007), (.0024, -.0005)], "laiton", 12)]; P.append(Piece("reveil_aiguille_" + n, poser(poser(t, M=Tr(0, 0, z) @ Rz(-math.radians(a))), M=G), "ouvrant", tuple(G @ Vector((0, 0, z))), tuple((G.to_3x3() @ Vector((0, 0, 1))).normalized()), 360, masse=.001, son="métal", note="tourne autour du centre du cadran ; aiguille livrée à 3 h 15", contact=("reveil", "reveil_aiguille_heures", "reveil_aiguille_minutes")))
    P.append(Piece("reveil_vitre", poser([tour([(.0436, .0148), (.030, .0168), (.015, .0178), (0, .0181), (0, .0172), (.015, .0169), (.030, .0159), (.0436, .0139)], "verre_vitre", 36)], M=G), "libre", masse=.01, son="verre", note="solidaire du réveil ; à enlever si on règle l'heure", contact=("reveil",))); return P


@objet((-5.27, 9.25, .62), (-4.92, 9.64, .83), (-4.40, 9.98, .98), (-5.07, 9.45, .68), (-4.4, 9.1, 1.7), haut=False, angle=28, expo=.5, fond=("table_nuit", "table_nuit_porte", "table_nuit_tiroir", "reveil", "reveil_aiguille_heures", "reveil_aiguille_minutes"))
def objets_nuit():
    """Her glasses, folded; a glass of water with a skin of dust; the medicine; a candle drowned in its saucer."""
    P = []; z0 = TN[2] + .0004; r = random.Random(371)
    G = sur_table(-.085, .085, .42); a = "laiton"; o = []                       # spectacles: wire rims, arms folded, one hinge mended with thread
    for s in (-1, 1):
        rim = [(s * .0345 + .0215 * math.copysign(abs(math.cos(t)) ** .85, math.cos(t)), 0, .0185 + .0175 * math.copysign(abs(math.sin(t)) ** .85, math.sin(t))) for t in np.linspace(0, 2 * PI, 29)]; o.append(tube(rim, .0010, a, 6, cap=False)); q = plaque([[(p[0], p[2]) for p in rim[:-1]]], .0016, .0003, "verre_vitre"); q.data.transform(Rx(PI / 2)); o.append(q); o += [tube([(s * .0560, 0, .024), (s * .0640, .001, .0245), (s * .0655, .004, .0243)], .0012, a, 6), box((.004, .003, .005), (s * .0650, .0045, .0243), a, bev=.0006)]
        br = spline([(s * .0648, .0060 + .002 * (s > 0), .0243), (s * .030, .0095 + .003 * (s > 0), .0235), (-s * .030, .0100 + .003 * (s > 0), .0215), (-s * .050, .0100 + .003 * (s > 0), .0130), (-s * .058, .0095 + .003 * (s > 0), .0050)], 6); o.append(tube(br, [.0009] * (len(br) - 9) + [.0019] * 9, a, 6))
    o += [tube(spline([(-.0135, 0, .023), (-.006, .0005, .0270), (.006, .0005, .0270), (.0135, 0, .023)], 5), .0011, a, 6)]; o += [tour([(0, -.0022), (.0022, -.0020), (.0024, .0020), (0, .0022)], "fil", 8, (.0650, .0045, .0243))]; P.append(Piece("lunettes", poser(o, M=G @ Tr(0, 0, -.0000) @ Rx(-.0) ), "libre", masse=.03, son="métal", note="branches repliées, une charnière réparée au fil", contact=("table_nuit",)))
    G = sur_table(.128, .255); h = .098; ex = arrondi([(0, .0004), (.0240, .0004), (.0262, .003), (.0300, .060), (.0322, h - .0006), (.0316, h)], [0, .001, .003, .02, .0004, 0], 3); inn = arrondi([(.0310, h), (.0306, h - .001), (.0284, .058), (.0246, .0120), (.0200, .0095), (0, .0090)], [0, .0003, .02, .004, .003, 0], 2); g = tour(ex + inn, "verre_the", 32)
    for v in g.data.vertices:                                                  # flutes at the foot
        q, t = math.hypot(v.co.x, v.co.y), math.atan2(v.co.y, v.co.x)
        if q > .0235 and v.co.z < .058 and v.co.z > .002:
            k = 1 - .022 * abs(math.sin(5 * t)) * (1 - v.co.z / .058); v.co.x, v.co.y = v.co.x * k, v.co.y * k
    P.append(Piece("verre_eau", poser([g], M=G), "libre", masse=.17, son="verre", contact=("table_nuit",))); P.append(Piece("verre_eau_niveau", poser([tour([(.0300, .0600), (.0296, .0594), (0, .0592)], "eau_flaque", 28), ], M=G), "libre", masse=.02, son="eau", note="surface de l'eau, voilée de poussière ; solidaire du verre", contact=("verre_eau",)))
    q = boite_carton("serenol", .098, .046, .020, bords=((0, .575, 1, 1), (0, 0, .19, 1))); P.append(Piece("boite_serenol", poser([q], M=sur_table(-.075, .235, -.25)), "libre", masse=.03, son="carton", contact=("table_nuit",))); q = boite_carton("coraline", .080, .0375, .030, bords=((0, 0, 1, 1), (.02, .16, .262, .84))); P.append(Piece("boite_coraline", poser([q], M=sur_table(-.070, .232, .30) @ Tr(0, 0, .0206)), "libre", masse=.05, son="carton", note="gouttes pour le coeur ; posée sur l'autre boîte", contact=("boite_serenol",)))
    q = feuille("ordonnance", .105, .138, nu=5, nv=12, f=lambda x, y: .0008 + .009 * max(0, abs(y + .005) - .004) / .06 * (.6 if y > 0 else 1) + .001 * math.sin(x * 40)); mo = q.modifiers.new("s", "SOLIDIFY"); mo.thickness, mo.offset = .0002, 1; apply(q); lay = q.data.uv_layers.active; (x0, y0, w0, h0), (x1, y1, w1, h1) = PAPIERS["ordonnance"], PAPIERS["ordonnance_dos"]
    for l in [l for p in q.data.polygons if p.normal.z < 0 for l in p.loop_indices]:                                        # blank back, the ink shows through
        u, v = lay.data[l].uv; u, v = (u * 2048 - x0) / w0, ((1 - v) * 2048 - y0) / h0; lay.data[l].uv = ((x1 + (1 - u) * w1) / 2048, 1 - (y1 + v * h1) / 2048)
    lisser(q, 60); P.append(Piece("ordonnance", poser([q], M=sur_table(-.020, .165, 1.35)), "libre", masse=.003, son="papier", note="datée du 12 novembre 1989 ; écriture illisible", contact=("table_nuit", "boite_serenol", "lunettes", "reveil")))
    return P


# ------------------------------------------------------------------ on the floor
def pantoufle(cote, use=1.0):
    """House slipper: red velvet upper over a felt sole, trodden heel. Toe towards +Y, about 25 cm."""
    L = .250
    def plan(y):
        t = (y + L / 2) / L; return .0345 + .0125 * np.sin(np.clip(t, 0, 1) * PI) * (.55 + .75 * np.clip(t, 0, 1)), cote * .006 * np.sin(np.clip(t, 0, 1) * PI)
    def semelle(x, y, z):
        w, dx = plan(y); u = (x - dx) / w; e = np.sqrt(u * u + np.abs(2 * y / L) ** 3.4) - 1; return np.maximum(e * w * .8, np.abs(z - .0055) - .0055) - .0010
    def dessus_(x, y, z):
        w, dx = plan(y); u = (x - dx) / w; t = (y + L / 2) / L; h = .030 + .026 * np.exp(-((t - .60) / .24) ** 2) - .012 * smooth_(t, .80, 1.0); h = .017 + (h - .017) * smooth_(t, .28, .60)
        e = np.sqrt(np.abs(u) ** 2.3 + np.abs(2 * y / L) ** 3.4 + (np.clip(z - .008, 0, None) / h) ** 2.4) - 1; coque = np.maximum(np.abs(e * .030) - .0021, .0085 - z)
        ouv = np.sqrt(((x - dx) / (.0285)) ** 2 + ((y + .030) / .070) ** 2) - 1                                         # opening for the foot
        return scut(coque, np.maximum(ouv * .024, .0135 - z), .003) + .0006 * bruit(x, y, z, 60)
    o = [solide(semelle, (-.055, -L / 2 - .004, -.002), (.055, L / 2 + .004, .016), .0022, "laine_ballot", 500, "semelle"), solide(dessus_, (-.058, -L / 2 - .006, .004), (.058, L / 2 + .006, .072), .0020, "velours_uni", 2100, "dessus")]
    n = 30; ga = []
    for i in range(n + 1):                                                     # cord round the opening
        a = 2 * PI * i / n; y = -.030 + .070 * math.sin(a); w, dx = plan(np.float64(y)); x = float(dx) + .0285 * math.cos(a); b = arbre_(o[1]); g = b.ray_cast(Vector((x * 1.05, y - (.004 if y < -.05 else 0), .12)), Vector((0, 0, -1))); ga.append((x * 1.03, y, (g[0].z if g[0] else .020) + .0004))
    ga[-1] = ga[0]; Z = [p[2] for p in ga[:-1]]; Z = [min(sorted(Z[(i + k) % n] for k in (-2, -1, 0, 1, 2))[2], .062) for i in range(n)]; ga = [(p[0], p[1], Z[i % n]) for i, p in enumerate(ga)]; o.append(tube(ga, .0019, "cordon", 6, cap=False)); return o


def smooth_(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


arbre_ = arbre


@objet((-4.50, 9.30, 0), (-4.02, 9.72, .09), (-3.72, 10.25, .62), (-4.26, 9.50, .03), (-3.6, 9.4, 1.6), angle=30, expo=.4)
def pantoufles():
    """Side by side at the bed, toes to the room: ready for somebody who was going to get up."""
    P = []
    for s, n, a, x, y in ((-1, "g", .05, -4.315, 9.47), (1, "d", -.09, -4.200, 9.485)):
        P.append(Piece("pantoufle_" + n, poser(pantoufle(-s), (x, y, float(sol_ch(x, y)) + .0006), a), "libre", masse=.12, son="tissu", note="bout vers la chambre" + (" ; dans le miroir, elles sont tournées vers le lit" if s < 0 else "")))
    return P


def sol_ch(x, y):
    """Height of the cement floor (same formula as chambre_sol, whose mesh is coarser: a hair under it)."""
    x, y = np.asarray(x, float), np.asarray(y, float); return -.0010 + .00084 * np.vectorize(lambda a, b: noise.noise(Vector((a * 1.7, b * 1.7, 5))))(x, y) - .0035 * np.exp(-((x + 4.2) / .55) ** 2 - ((y - 9.5) / .28) ** 2) - .0025 * np.exp(-((x + 1.5) / .30) ** 2 - ((y - 9.45) / .30) ** 2)


def lanieres(w, h, e, xs):
    """Two leather straps round a case lying in XY (thickness e), buckled in front (-Y)."""
    o = []; T = SIZE["cuir_use"]; l = .024
    for x in xs:
        P_ = [(-h / 2 - .003, .012), (-h / 2 - .0036, e * .5), (-h / 2 - .003, e - .012), (-h / 2 + .012, e + .0030), (0, e + .0034), (h / 2 - .012, e + .0030), (h / 2 + .003, e - .012), (h / 2 + .0036, e * .5), (h / 2 + .003, .012), (h / 2 - .012, -.0010), (0, -.0010), (-h / 2 + .012, -.0010)]; C = arrondi(P_ + [P_[0]], .008, 2); A = []
        for i, p in enumerate(C):
            a, b = Vector(C[max(i - 1, 0)]), Vector(C[min(i + 1, len(C) - 1)]); t = (b - a).normalized(); n = Vector((-t.y, t.x)); A.append([(x + sx * l / 2, p[0] + n.x * k, p[1] + n.y * k) for sx, k in ((-1, .0012), (-1, -.0012), (1, -.0012), (1, .0012))])
        o.append(loft(A, "cuir_use", deg=40)); y, z = -h / 2 - .0052, e * .56
        o += [tube([(x - .017, y - .001, z - .013), (x + .017, y - .001, z - .013), (x + .017, y - .001, z + .013), (x - .017, y - .001, z + .013), (x - .017, y - .001, z - .013)], .0019, "laiton", 6, cap=False), tube([(x, y - .001, z + .013), (x, y - .0032, z - .012)], .0014, "laiton", 6), box((l + .004, .0050, .009), (x, y - .0004, z - .030), "cuir_use", bev=.0014)]
    return o


@objet((-3.98, 8.06, 0), (-3.36, 8.98, .24), (-3.05, 9.72, .34), (-3.70, 8.55, .10), (-3.1, 9.9, .5), angle=36, expo=1.6, fond=("lit_fer", "sommier"))
def valise():
    """Cardboard suitcase brought back from France in the fifties, pushed under the foot of the bed. The lid opens; papers lined it once."""
    w, h, e = .620, .400, .190; G = Tr(-3.665, 8.52, .0012) @ Rz(PI / 2 + .10); m = "carton_valise"; zc = .118; ep = .0038; P = []       # X: length, Y: depth, -Y: front
    def coque(z0, z1, haut):
        """Open tray with rounded corners; haut: a lid, closed on top."""
        r = .018; f = [(0, 0), (.0035, .0) , (.010, .0)]; A = []; bas, ouv = (z1, z0) if haut else (z0, z1); d = -1 if haut else 1
        for k, (ins, z) in enumerate([(.012, bas), (.004, bas + d * .0035), (0, bas + d * .012), (0, ouv), (ep, ouv), (ep, bas + d * .013), (.013, bas + d * ep), ]):
            A.append([(x, y, z) for x, y in rrect(w - 2 * ins, h - 2 * ins, max(.004, r - ins * .5), 4)])
        q = loft(A[:4], m, (True, False), deg=30, name="tole"); i = loft(A[3:], "papiers_chambre", (False, True), deg=30, name="doublure")
        for d_ in i.data.uv_layers[0].data:                                    # lined with brown paper
            d_.uv = papier("kraft", .1 + .8 * (d_.uv[0] * .7 % 1), .1 + .8 * (d_.uv[1] * .7 % 1))
        if (sum((Vector(p.center) - Vector((0, 0, (z0 + z1) / 2))).dot(p.normal) * p.area for p in i.data.polygons)) > 0:
            i.data.flip_normals()
        o = [q, i]
        for sx in (-1, 1):                                                     # riveted corners
            for sy in (-1, 1):
                c = Vector((sx * (w / 2 - r), sy * (h / 2 - r), 0)); n = 7; V, U = [], []
                for a in np.linspace(0, PI / 2, n):
                    dv = Vector((sx * math.cos(a), sy * math.sin(a), 0))
                    for rr, z in ((r + .0010, bas + d * .046), (r + .0012, bas + d * .012), (r - .0030, bas + d * .0028), (r - .014, bas - d * .0010)):
                        V.append(tuple(c + dv * max(.001, rr) + Vector((0, 0, z)))); U.append((a * .1, z))
                q = make("coin", V, [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1)[::(-1 if sx * sy * d > 0 else 1)] for i in range(n - 1) for j in range(3)], "fer_rouille", True); boxuv(q); o.append(q)
        return o
    b = coque(0, zc, False); c = coque(zc + .0008, e, True); hz, hy = zc, h / 2 + .0035
    for x in (-.20, .20):
        b += [tour(arrondi([(0, -.028), (.0042, -.027), (.0042, .027), (0, .028)], .001, 1), "fer_rouille", 10, (x, hy + .002, hz), (0, PI / 2, 0)), box((.048, .0016, .026), (x, h / 2 + .0008, hz - .016), "fer_rouille", bev=.0005)]; c.append(box((.048, .0016, .026), (x, h / 2 + .0008, hz + .016), "fer_rouille", bev=.0005))
    for x in (-.175, .175):                                                    # snap locks
        b += [box((.046, .0060, .030), (x, -h / 2 - .0030, zc - .022), "laiton", bev=.0016), box((.012, .0050, .010), (x + .008, -h / 2 - .0075, zc - .022), "laiton", bev=.0014)]; c += [box((.026, .0050, .028), (x, -h / 2 - .0036, zc + .0165), "laiton", bev=.0014)]
    po = spline([(-.072, -h / 2 - .004, zc - .030), (-.066, -h / 2 - .022, zc - .030), (-.040, -h / 2 - .032, zc - .030), (0, -h / 2 - .034, zc - .030), (.040, -h / 2 - .032, zc - .030), (.066, -h / 2 - .022, zc - .030), (.072, -h / 2 - .004, zc - .030)], 4); b.append(tube(po, [.0050 + .0040 * math.sin(PI * i / (len(po) - 1)) for i in range(len(po))], "cuir_use", 9))
    b += [box((.024, .005, .030), (s * .072, -h / 2 - .0020, zc - .030), "laiton", bev=.0012) for s in (-1, 1)]; ax = G @ Vector((0, hy + .002, hz)); a = (G.to_3x3() @ Vector((1, 0, 0))).normalized()
    P = [Piece("valise", poser(b, M=G), "libre", masse=3.2, son="carton", note="vide ou à remplir : 58 × 36 × 17 cm ; glissée sous le pied du lit"), Piece("valise_couvercle", poser(c, M=G), "ouvrant", tuple(ax), tuple(a), -98, masse=.9, son="carton", note="solidaire de la valise ; à ouvrir une fois la valise tirée de sous le lit", contact=("valise", "valise_sangles", "sommier", "lit_fer", "matelas", "drap_lit"))]
    P.append(Piece("valise_sangles", poser(lanieres(w, h, e, (-.105, .105)), M=G), "libre", masse=.2, son="cuir", note="à retirer pour ouvrir la valise", contact=("valise", "valise_couvercle"))); return P


@objet((-4.86, 9.24, -.01), (-3.30, 10.18, .03), (-2.65, 8.95, 1.25), (-4.05, 9.72, 0), (-3.0, 9.0, 1.9), angle=44, expo=.4, fond=("lit_fer", "sommier"))
def descente_lit():
    """Flat-woven rug, worn through where her feet landed, one corner turned up, knotted fringe."""
    W, D = 1.36, .74; G = Tr(-4.06, 9.735, 0) @ Rz(.055); nu, nv = 58, 32; V, UV = [], []; r = random.Random(391)
    def h(x, y):
        c = max(0, ((x - W * .5 + .17) + (y - D * .5 + .15)) / .16); on = .0042 * max(0, noise.noise(Vector((x * 3.2, y * 2.2, 3)))) + .010 * math.exp(-((x + .20 + y * .25) / .030) ** 2) * max(0, 1 - abs(y + .05) / .30); return .0052 + on + .030 * min(c, 1.4) ** 2 * .55, .055 * min(c, 1.4) ** 2 * .6
    for j in range(nv):
        for i in range(nu):
            x, y = (i / (nu - 1) - .5) * W, (j / (nv - 1) - .5) * D; z, rec = h(x, y); V.append((x - rec * .7, y - rec * .7, z))
    o = make("tapis", V, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], "tapis_brun", True, [(x / SIZE["tapis_brun"], y / SIZE["tapis_brun"] + .5) for x, y, _ in V]); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .0048, -1; apply(o); fr = [lisser(o, 70)]
    for s in (-1, 1):                                                          # fringe
        for k in range(58):
            y = (k / 57 - .5) * (D - .012); z, rec = h(s * W / 2, y); a = Vector((s * W / 2 - rec * .7, y - rec * .7, z - .0022)); l = r.uniform(.034, .058); d = Vector((s, r.uniform(-.45, .45), 0)).normalized(); e = a + d * l; fr.append(tube([a, a + d * l * .35 + Vector((0, 0, -.0004)), Vector((e.x, e.y + r.uniform(-.006, .006), max(.0014, z * .3)))], [.0021, .0016, .0011], "coton_file", 4))
    poser(fr, M=G)
    for q in fr:                                                               # follows the hollow of the floor
        for v in q.data.vertices:
            v.co.z += float(sol_ch(v.co.x, v.co.y))
    return [Piece("descente_lit", fr, "libre", masse=1.6, son="tissu", note="un coin retourné")]


if __name__ == "__main__":
    principal()
