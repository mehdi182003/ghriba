"""What stands along the way up through the Akfadou wood: gate and board of the forest service, stream, footbridge, fallen oak, roots, sandstone, the hollow oak where the guard hid, dead leaves. Folder foret/, frame of objets_foret.py.

usage: objets_sentier.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_sentier.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_foret import *
from objets_foret import _S
from objets_cour import maillons
from rustique import rondin, ligature, perche
from textures_foret import PAPIERS_G

SIZE.update(T_FORET)
AVANT = set(ATELIER)
lieu("foret")
WOOD.update({"bois_vieux", "bois_gris", "bois_pourri"})
BUDGET.update(chene_creux=21000, foret_ruisseau=20000, tronc_couche=17000, feuilles_mortes_foret=14000)
CREUX = (.3, -20.8, -2.02)                                     # hollow oak: axis, level of the mulch inside
Z3 = Vector((0, 0, 1))


@decor
def bois_s(nom, q):
    """The real ground round the prop, for the pictures."""
    for k in ("foret_terrain", "foret_sentier"):
        if k not in q["fond"]:
            charger("foret", (k,))


def pas(y):
    """The path where it passes y: point, direction, left-hand side (uphill), seen by somebody who climbs."""
    P, _, _ = sentier(); i = int(np.argmin(np.abs(P[:, 1] - y))); t = P[i + 1] - P[i - 1]; t = Vector((t[0], t[1], 0)).normalized(); return Vector(P[i]), t, Vector((-t.y, t.x, 0))


def tz(p):
    return float(t1(p.x, p.y))


def racine(P, r0, r1, mat="ecorce_zeen", seg=7, graine=1, enfonce=.35):
    """A root that follows the ground: P plan points, half buried, fading at its end."""
    n = len(P); V, F_, U = [], [], []; T = SIZE[mat]; r_ = random.Random(graine); s = 0; dv = r_.random(); k_ = max(.35, 2 * PI * r0 / T)
    for i, p in enumerate(P):
        k = i / (n - 1); r = (r0 + (r1 - r0) * k ** .8) * (1 + .18 * noise.noise(Vector((i * .7, graine, 0)))) * (1 if i < n - 1 else .25); q = Vector((p[0], p[1], tz(Vector(p[:2] + (0,))) + r * (.75 - 2.3 * enfonce * (.5 + .9 * k) + .55 * noise.noise(Vector((i * .55, graine * 3.1, 4)))))); a, b = Vector(P[max(0, i - 1)][:2] + (0,)), Vector(P[min(n - 1, i + 1)][:2] + (0,)); t = (b - a).normalized(); m = Vector((-t.y, t.x, 0)); s += (Vector(P[i][:2]) - Vector(P[max(0, i - 1)][:2])).length
        for j in range(seg + 1):
            g = 2 * PI * (j % seg) / seg; w = r * (1 + .12 * noise.noise(Vector((math.cos(g) * 1.3 + i * .4, math.sin(g) * 1.3, graine)))); V.append(tuple(q + m * math.cos(g) * w * 1.12 + Z3 * math.sin(g) * w)); U.append((j / seg * k_, s / T + dv))
    m = seg + 1; F_ = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)[::-1] for i in range(n - 1) for j in range(seg)]; o = maille("racine", V, F_, [mat], [0] * len(F_), [[U[q] for q in f] for f in F_])
    if sum((Vector(p.center) - Vector((*P[min(n - 1, int(p.index / seg))][:2], p.center.z))).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    o["uv"] = 1; return lisser(souder(o), 60)


def gres(t, g, plat=.7, tris=420, mat="gres_mousse"):
    q = bloc(t, g, plat, tris); q.data.materials[0] = material(mat); q["mat"] = mat; r = random.Random(g + 5); boxuv(q, SIZE[mat], (r.random(), r.random())); q["uv"] = 1; return q


# ------------------------------------------------------------------ gate and board
@objet((-9.3, -58.6, -6.9), (-3.6, -55.2, -3.4), (-5.9, -61.0, -3.9), (-6.3, -56.8, -4.9), "lune", angle=55, expo=.9)
def barriere_foret():
    """A peeled trunk that swings on an iron pin, weighted with a stone; the chain hangs open."""
    P, t, m = pas(-56.9); o = []; a, b = P + m * 1.75, P - m * 1.65; r = random.Random(71)
    for k, (p, h) in enumerate(((a, 1.22), (b, 1.00))):
        z = tz(p); o.append(rondin((p.x, p.y, z - .25), (p.x + .02, p.y - .03 * k, z + h), .105, .092, 7110 + k, "ecorce_zeen", 14, 12, .3, 1, (False, True), "bois_coupe")); o += [poser([gres(.13 + .04 * j, 7120 + k * 5 + j, .6, 130)], M=Tr(p.x + math.cos(j * 2.2 + k) * .20, p.y + math.sin(j * 2.2 + k) * .20, z - .01) @ Rz(j * 1.7))[0] for j in range(3)]
    za = tz(a) + 1.08; zb = tz(b) + 1.00; g = Vector((a.x, a.y, za + .27)); e = (Vector((b.x, b.y, zb + .150)) - g); L = e.length; e.normalize()
    q = [rondin(g - e * .95, g + e * (L + .42), .078, .058, 7131, "bois_gris", 26, 12, .5, 3), tour([(0, .112), (.020, .110), (.022, .104), (.014, .100)], "fer_rouille", 12, tuple(g))]; q.append(tour(arrondi([(.0148, -.10), (.040, -.10), (.040, -.088), (.021, -.084), (.021, .084), (.040, .088), (.040, .100), (.0148, .100)], .002, 2), "fer_rouille", 16, tuple(g)))
    st = gres(.24, 7140, .8, 420); q += poser([st], M=Tr(*(g - e * .80 - Z3 * .27))); q.append(ligature(g - e * .80 - Z3 * .13, e, (.09, .235), 3, .011, "fer_rouille", 3)); c = g + e * (L - .10)
    o += [tube([tuple(b + Z3 * (zb - b.z + .02) + m * .02 + t * d) for d in (-.125, -.11, 0, .11, .125)], .013, "fer_rouille", 8), *[tube([tuple(b + Z3 * (zb - b.z + .02 + h) + m * .02 + t * s * .125) for h in (0, .10, .20)], .012, "fer_rouille", 8) for s in (-1,)]]; ch = []; k0 = c + t * -.085; pend = [k0 + Z3 * .05, k0 - Z3 * .10 - t * .012, k0 - Z3 * .34 - t * .03, k0 - Z3 * .50 - t * .02]; ch = maillons(pend, .0036, .030)
    return [Piece("barriere_poteaux", o, son="bois"), Piece("barriere_foret", q + ch, "ouvrant", tuple(g), (0, 0, 1), 95, masse=34, son="bois", note="tourne sur sa broche ; à livrer entrouverte de 40° : quelqu'un est passé")]


@objet((-10.2, -60.6, -6.3), (-7.4, -59.0, -3.0), (-7.3, -62.6, -3.9), (-8.75, -59.6, -4.4), "lune", angle=42, expo=1.0)
def panneau_foret():
    """Board of the forest service, three planks on two peeled posts; it has started to lean."""
    P, t, m = pas(-59.6); c = P + m * 2.05; w, h = 1.30, .62; a = math.atan2(-m.y, -m.x) + PI; z = min(tz(c + m * .5), tz(c - m * .5)); M = Tr(c.x, c.y, z) @ Rz(PI + .0 - .22) @ Rx(-.045) @ Matrix.Rotation(.035, 4, "Y"); o = []; X, Y, W_, H_ = PAPIERS_G["panneau"]; r = random.Random(17)
    for i in range(3):                                                         # face towards -y before turning
        y1, y0 = 1.72 - i * .2067, 1.72 - (i + 1) * .2067 + .004; V0 = [1 - (Y + H_ * (i + k) / 3) / 2048 for k in (0, 1)]; q = planche(w, .024, y1 - y0, (0, -.012 - .0025 * (i % 2), (y0 + y1) / 2), "bois_gris", .003, .0015); boxuv(q, None, (r.random(), r.random())); q.data.materials.append(material("papiers_foret")); lay = q.data.uv_layers.active.data
        for p in q.data.polygons:
            if p.normal.y < -.8:
                p.material_index = 1
                for l in p.loop_indices:
                    v = q.data.vertices[q.data.loops[l].vertex_index].co; lay[l].uv = ((X + 3 + (W_ - 6) * (v.x / w + .5)) / 2048, V0[1] + (V0[0] - V0[1]) * (v.z - y0) / (y1 - y0))
        q["uv"] = 1; o.append(q); [o.extend(w if isinstance(w, list) else [w]) for w in (vis((s * .52, -.0245 - .0025 * (i % 2), (y0 + y1) / 2 + dz), (0, -1, 0), .006, "fer_rouille", s) for s in (-1, 1) for dz in (-.05, .05))]
    p_ = [rondin((s * .52, .045, -.35), (s * .52, .045, 1.80), .050, .043, 7160 + s, "bois_gris", 16, 10, .25, 2, (False, True)) for s in (-1, 1)]; poser(o + p_, M=M @ Rz(PI)); return [Piece("panneau_foret", o + p_, son="bois", note="texte dans docs/TEXTES.md")]


# ------------------------------------------------------------------ water
def eau_z(x):
    """Level of the stream: the lowest ground across its line, never going up again downstream."""
    if "eau" not in _S:
        X = np.arange(-24, 24.01, .25); O = np.linspace(-1.2, 1.2, 13); G = np.array([ter(np.full(13, u), bed(np.full(13, u)) + O).min() for u in X]); G = gaussian_filter1d(np.minimum.accumulate(G), 5, mode="nearest"); _S["eau"] = X, G
    X, G = _S["eau"]; return np.interp(x, X, G) + .085


@objet((-22, -48.5, -8.6), (18, -35.5, -3.2), (.4, -44.9, -3.5), (3.6, -41.6, -5.7), "lune", angle=70, expo=1.0)
def foret_ruisseau():
    """The stream: a thread of black water over sand, among stones it has rounded."""
    N, m = np.arange(-21, 17.01, .16), np.linspace(-1.7, 1.7, 27); gx = np.repeat(N[:, None], len(m), 1); gy = bed(gx) + m[None]; sol = ter(gx, gy); ze = eau_z(gx); f = lambda Z, mat, garde, T, lisse=80: (lambda F_: maille(mat, [(float(a), float(b), float(c)) for a, b, c in zip(gx.ravel(), gy.ravel(), Z.ravel())], F_, [mat], [0] * len(F_), [[(float(gx.ravel()[k]) / T, float(gy.ravel()[k]) / T) for k in q] for q in F_]))([(i * len(m) + j, (i + 1) * len(m) + j, (i + 1) * len(m) + j + 1, i * len(m) + j + 1) for i in range(len(N) - 1) for j in range(len(m) - 1) if garde[i:i + 2, j:j + 2].any()])
    fond = sol + .018 + .012 * vn(gx, gy, 5, 41) - .05 * rampe((sol - ze - .02) / .10); F1 = f(fond, "fond_source", sol < ze + .10, 1.0); F1["uv"] = 1; w = ze + .006 * vn(gx, gy, 3.1, 42) + .003 * vn(gx, gy, 9, 43); E = f(w, "eau_source", sol < ze + .015, 1.6); E["uv"] = 1; [lisser(q, 80) for q in (F1, E)]; r = random.Random(410); S_ = []; affiner(F1, 2600); affiner(E, 2600); n = 0
    for k in range(400):
        x = r.uniform(-20, 16); t = min(.46, .085 * math.exp(abs(r.gauss(0, .85)))) * (1 if abs(x - 3) < 7 else 1.3); d = r.gauss(0, .55); y = float(bed(x)) + d; p = Vector((x, y))
        if abs(d) > 1.5 or any((p - q).length < (t + u) * .92 for q, u in S_) or (abs(x - 3.4) > 7 and t < .12):
            continue
        S_.append((p, t)); n += 1
        if n > 92:
            break
    o = []
    for k, (p, t) in enumerate(S_):
        q = gres(t, 4100 + k, r.uniform(.45, .75), 70 if t < .14 else 130 if t < .26 else 240); g = float(t1(p.x, p.y)); o += poser([q], M=Tr(p.x, p.y, g + t * r.uniform(.10, .34)) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.25, .25)))
    return [Piece("ruisseau_fond", [F1], son="gravier"), Piece("ruisseau_eau", [E], son="eau", note="translucide, comme les bassins de la source ; faire glisser l'image vers +x"), Piece("ruisseau_pierres", o, son="pierre")]


@objet((.4, -46.0, -6.4), (5.9, -37.6, -2.8), (.6, -46.6, -3.3), (3.3, -41.7, -4.6), "lune", angle=62, expo=1.0, fond=("ruisseau_fond", "ruisseau_eau", "ruisseau_pierres"))
def passerelle():
    """Two felled trunks and boards nailed across; one board is gone, another hangs by its nail."""
    A, _, _ = pas(-44.85); B, _, _ = pas(-39.15); A.z, B.z = tz(A), tz(B); d = B - A; L = d.length; t = d.normalized(); m = Vector((-t.y, t.x, 0)).normalized(); up = t.cross(m); up = up if up.z > 0 else -up; r = random.Random(33); o = [rondin(A - t * .35 + m * s * .33 + up * .05, B + t * .35 + m * s * .33 + up * .05, .165 - .01 * s, .140, 3300 + s, "ecorce_zeen", 34, 14, .5, 4) for s in (-1, 1)]; pl = []; lib = []; n = int((L + .1) / .235); P = []
    J = [arbre(q) for q in o]; W3 = lambda c, k: next((h[0] for h in [J[k].ray_cast(c + up * 1.0, -up)] if h[0] is not None), c)
    for i in range(n):
        s = (i + .5) / n * L; w = r.uniform(.165, .215); l = r.uniform(1.02, 1.22); c0 = A + t * s; z_ = [max((W3(c0 + m * sg * (.33 + e) + t * u, k_) - c0).dot(up) for e in (-.05, 0, .05) for u in (-w / 2, 0, w / 2)) for k_, sg in enumerate((-1, 1))]; pt = (z_[1] - z_[0]) / .66; c = c0 + up * ((z_[0] + z_[1]) / 2 + .015) + m * r.uniform(-.05, .05); R = Matrix((m, t, up)).transposed().to_4x4() @ Matrix.Rotation(-math.atan(pt), 4, "Y") @ Rz(r.uniform(-.035, .035)) @ Rx(r.uniform(-.018, .018)); mat = "bois_gris"
        if i == int(n * .44):                                                   # nothing there but its nails
            continue
        q = planche(l, w, r.uniform(.030, .038), (0, 0, 0), mat, .004, .003); boxuv(q, None, (r.random(), r.random()))
        if i == int(n * .44) + 1:                                               # hangs from one end
            lib += poser([q], M=Tr(*(c + m * .10 - up * .22 + t * .03)) @ R @ Matrix.Rotation(.52, 4, "Y") @ Rz(.12)); continue
        poser([q], M=Tr(*c) @ R); pl.append(q); [pl.extend(w if isinstance(w, list) else [w]) for w in (vis(c + m * sg * (.33 + r.uniform(-.02, .02)) + up * (.0180 + sg * .33 * pt) + t * r.uniform(-.05, .05), up, .0055, "fer_rouille", r.random()) for sg in (-1, 1))]
    g = []; H = []
    for i, k in enumerate((.02, .36, .70, 1.0)):                               # handrail, downstream side
        p = A + t * L * k - m * .60; p0 = p + up * (-.10 if 0 < i < 3 else -.02); p0.z = p0.z if 0 < i < 3 else tz(p) - .2; h = p + Z3 * (1.02 + .02 * (i % 2)) - m * .02; g += perche(p0, h, .036, .030, 3340 + i, "ecorce_zeen", "bois_gris", .5, 2, 1, .09, 9, .2); H.append(h - Z3 * .10)
        if 0 < i < 3:
            g.append(ligature(p + up * .05 + m * .06, m, (.17, .12), 2, .008, "corde_alfa", i))
    for i in range(3):
        a, b = H[i] + m * .055, H[i + 1] + m * .055; e = (b - a).normalized(); g += perche(a - e * .25, b + e * .22, .034, .026, 3350 + i, "ecorce_zeen", "bois_gris", 1.1, 3, 2, .08, 9, .25)
    g += [ligature(h + m * .025, Z3 * .6 + t * .8, (.062, .045), 4, .0055, "corde_alfa", 5 + i, .015) for i, h in enumerate(H)]
    st = []
    for i, (q, s) in enumerate(((A, -1), (B, 1))):                             # stones that hold the ends and make a step
        for j in range(5):
            p = q + t * s * (.40 + .16 * (j % 2)) + m * (j - 2) * .30; x = gres(r.uniform(.17, .24), 3360 + i * 7 + j, .5, 190); st += poser([x], M=Tr(p.x, p.y, tz(p) + .0) @ Rz(r.uniform(0, 6)))
    return [Piece("passerelle", o + pl, son="bois", note="collision : une rampe simple de 1,1 m de large"), Piece("passerelle_garde_corps", g, son="bois"), Piece("passerelle_planche", lib, "libre", masse=5, son="bois", note="tombe dans le ruisseau au premier passage"), Piece("passerelle_pierres", st, son="pierre")]


# ------------------------------------------------------------------ what the forest guard left in the hollow oak
VUE_C = dict(angle=40, expo=.7, fond=("chene_creux", "chene_creux_sol", "foret_sentier"))
SOLC = lambda x, y: CREUX[2] + .02 + .030 * float(vn(np.array([[x]]), np.array([[y]]), 2.3, 51)[0, 0]) + .012 * float(vn(np.array([[x]]), np.array([[y]]), 7, 52)[0, 0]) + .10 * float(rampe((math.hypot(x - CREUX[0], y - CREUX[1]) - .42) / .3))


@objet((.30, -21.45, -2.1), (.72, -21.0, -1.5), (-.02, -20.75, -1.45), (.50, -21.22, -1.83), (.1, -20.7, -1.0), **VUE_C)
def lanterne_garde():
    """Storm lantern: tank, burner, globe behind two crossed wires, hood, the two tubes that bring the air down."""
    x, y = .50, -21.20; M = Tr(x, y, SOLC(x, y) + .006) @ Rx(.05) @ Rz(.6); V = "zinc_galva"; o = []; vb = lambda r_, z, r=.0016, mat="fer_rouille", n=20: tube([(r_ * math.cos(g), r_ * math.sin(g), z) for g in np.linspace(0, 2 * PI, n + 1)], r, mat, 5, cap=False)
    o.append(tour(arrondi([(0, .004), (.066, .004), (.072, 0), (.074, .004), (.074, .040), (.070, .050), (.040, .057), (.026, .060), (.026, .066), (0, .066)], .003, 2), V, 32)); o.append(tour(arrondi([(.024, .062), (.031, .066), (.031, .074), (.026, .078), (.024, .088), (.017, .098), (.008, .100), (.008, .095), (0, .095)], .0016, 2), "laiton", 24)); o.append(tour(arrondi([(0, .058), (.010, .058), (.0105, .066), (.009, .069), (0, .069)], .001, 2), "laiton", 14, (.050, -.012, -.006)))
    o.append(tour(arrondi([(.030, .082), (.044, .084), (.046, .088), (.034, .091), (.030, .088)], .001, 2), V, 28)); o.append(tour(arrondi([(.033, .186), (.040, .188), (.043, .196), (.040, .206), (.030, .212), (.028, .224), (.036, .230), (.037, .236), (.022, .246), (0, .250)], .002, 2), V, 28))
    for s in (-1, 1):                                                          # air tubes
        o.append(tube([tuple(p) for p in spline([(s * .062, 0, .040), (s * .070, 0, .060), (s * .074, 0, .110), (s * .073, 0, .170), (s * .064, 0, .206), (s * .034, 0, .222)], 4)], .0058, V, 9)); o.append(tube([(s * .0735, 0, .190), (s * .083, 0, .190)], .0032, "fer_rouille", 7))
    o += [vb(.047, .128), vb(.045, .160)]; o += [tube([tuple(p) for p in spline([(math.cos(a) * .040, math.sin(a) * .040, .090), (math.cos(a) * .050, math.sin(a) * .050, .128), (math.cos(a) * .046, math.sin(a) * .046, .160), (math.cos(a) * .038, math.sin(a) * .038, .190)], 4)], .0016, "fer_rouille", 5) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]
    anse = tube([tuple(p) for p in spline([(.082, 0, .190), (.100, -.030, .176), (.104, -.080, .150), (.060, -.128, .128), (0, -.142, .120), (-.060, -.128, .128), (-.104, -.080, .150), (-.100, -.030, .176), (-.082, 0, .190)], 4)], .0021, "fer_rouille", 6); o.append(anse); o.append(tube([(.031, 0, .070), (.052, .004, .070)], .0012, "laiton", 5)); o.append(tour([(0, -.002), (.007, -.002), (.0078, 0), (.007, .002), (0, .002)], "laiton", 14)); poser([o[-1]], M=Tr(.053, .004, .070) @ Matrix.Rotation(PI / 2, 4, "Y")); o.append(box((.012, .0022, .010), (0, 0, .103), "meche_brulee", (0, 0, 0), .0006))
    for q in o:
        if q["mat"] == V:
            boxuv(q, .34, (.37, .11)); q["uv"] = 1
    v = tour(arrondi([(.032, .090), (.040, .104), (.0435, .125), (.041, .150), (.034, .178), (.032, .190), (.0308, .190), (.0328, .178), (.0398, .150), (.0422, .125), (.0388, .104), (.0308, .090)], .002, 2), "verre_lampe", 32); return [Piece("lanterne_garde", poser(o + [v], M=M), "libre", masse=.9, son="métal", note="éteinte, vide ; verre_lampe comme les autres lampes")]


@objet((.55, -21.25, -1.75), (1.02, -20.55, -.35), (-.25, -20.95, -.95), (.80, -20.88, -1.12), (.0, -20.7, -.3), **VUE_C)
def besace_garde():
    """Canvas satchel hung on a nail driven in the rotten wood; the flap is buckled, the bag looks full."""
    A = livrees("chene_creux"); h = A.ray_cast(Vector((CREUX[0], -20.86, -.60)), Vector((1, .0, 0)))[0]; nl = h + Vector((-.045, 0, .012)); o = [tube([tuple(h + Vector((.03, 0, -.008))), tuple(nl)], .0035, "fer_rouille", 6), tour([(0, -.001), (.008, -.001), (.008, .001), (0, .001)], "fer_rouille", 10)]; poser([o[1]], M=Tr(*nl) @ Matrix.Rotation(PI / 2, 4, "Y")); clou = o; w, d, H = .155, .046, .115; zc = -1.24
    lm = min(A.ray_cast(Vector((CREUX[0], -20.86 + u, zc + e)), Vector((1, 0, 0)))[0].x for u in (-.13, 0, .13) for e in (-.10, 0, .10)); M = Tr(lm - d - .012, -20.86, zc) @ Rz(-PI / 2) @ Matrix.Rotation(.05, 4, "Y")      # its face looks at -x: local -y
    corps = lambda x, y, z: (lambda g: rbox(x, y + .006 * np.sin(x * 23 + 1) * g, z + .012 * np.cos(x * 9), (0, 0, 0), (w, d * (.80 + .22 * g), H), .030) + .0035 * bruit(x, y, z, 14) + .0018 * bruit(x, y, z, 34))(np.clip(.6 - z / H * .5, 0, 1.2))
    sac = solide(corps, (-.20, -.085, -.155), (.20, .085, .150), .0062, "bache", 2600, "sac"); boxuv(sac, .45, (.2, .3)); sac["uv"] = 1
    rabat = solide(lambda x, y, z: np.maximum(np.abs(corps(x, y, z) - .0045) - .0026, np.maximum(-(z - (-.020 + .012 * np.cos(x * 20))), np.maximum(y - .030, np.abs(x) - w + .006))), (-.20, -.095, -.06), (.20, .085, .150), .0046, "bache", 2400, "rabat"); boxuv(rabat, .45, (.6, .1)); rabat["uv"] = 1; G = arbre(rabat); G2 = arbre(sac); f = lambda x, z: min([q[0].y for q in (G.ray_cast(Vector((x, -.3, z)), Vector((0, 1, 0))), G2.ray_cast(Vector((x, -.3, z)), Vector((0, 1, 0)))) if q[0] is not None] or [-.05]); piq = []; cu = []
    def ruban(P, l, mat="cuir_use", ep=.0022, N_=None):
        """Flat strap: P points, l width, N_ its outward normal at each point."""
        V, F_, n = [], [], len(P)
        for i, p in enumerate(P):
            t = (Vector(P[min(n - 1, i + 1)]) - Vector(P[max(0, i - 1)])).normalized(); nn = Vector(N_[i] if N_ else (0, -1, 0)); s = t.cross(nn).normalized(); nn = s.cross(t); V += [tuple(Vector(p) + s * a * l / 2 + nn * b * ep / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(n - 1):
            F_ += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
        q = make("ruban", V, F_ + [(3, 2, 1, 0), tuple(4 * n - 4 + j for j in range(4))], mat); m_ = bmesh.new(); m_.from_mesh(q.data); bmesh.ops.recalc_face_normals(m_, faces=m_.faces); m_.to_mesh(q.data); m_.free(); boxuv(q); return lisser(q, 40)
    for s in (-1, 1):                                                          # two straps and their buckles
        Z = np.linspace(.085, -.080, 14); cu.append(ruban([(s * .085, f(s * .085, z) - .0022, z) for z in Z], .021)); z = -.030; y = f(s * .085, z) - .0060; cu.append(tube([(s * .085 + a, y - .0005, z + b) for a, b in ((-.014, -.011), (.014, -.011), (.014, .011), (-.014, .011), (-.014, -.011))], .0015, "laiton", 5, cap=False)); cu.append(tube([(s * .085, y - .001, z + .011), (s * .085, y - .002, z - .010)], .0011, "laiton", 5)); cu.append(ruban([(s * .085 - .012, y + .0006, -.048), (s * .085 + .012, y + .0006, -.048)], .008))
    piq.append(passepoil([Vector((x, f(x, -.012 + .012 * math.cos(x * 20)) - .0004, -.012 + .012 * math.cos(x * 20))) for x in np.linspace(-.140, .140, 40)], .0009, "cordon", 1, 4)); o = poser([sac, rabat] + cu + piq, M=M); a, b = M @ Vector((-w - .001, .0, .085)), M @ Vector((w + .001, .0, .085)); n0 = nl + Vector((.012, 0, .005)); Q = [tuple(a - Vector((0, 0, .07))), tuple(a), tuple(a.lerp(n0, .5) + Vector((-.012, 0, 0))), tuple(n0 + Vector((0, .010 * (1 if a.y > b.y else -1), 0))), tuple(n0 + Vector((0, -.010 * (1 if a.y > b.y else -1), 0))), tuple(b.lerp(n0, .5) + Vector((-.012, 0, 0))), tuple(b), tuple(b - Vector((0, 0, .07)))]; P = [tuple(p) for p in spline(Q, 5)]; N_ = [(lambda c: (0, c.y - nl.y, c.z + .9) if abs(c.y - nl.y) > .02 else (0, (c.y - nl.y) * 20, 1))(Vector(p)) for p in P]; o.append(ruban(P, .024, "cuir_use", .0025, N_)); return [Piece("besace_garde", clou + o, son="toile", note="tient le carnet au départ si on préfère ; ne s'ouvre pas")]


def feuillet(cel, x0, x1, y0, y1, z, mat="papiers_foret", n=12, m=2, dos=False):
    """Sheet z = z(a), a from x0 to x1, printed with a cell of papiers_foret."""
    X, Y, W_, H_ = PAPIERS_G[cel]; V, U = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            a, b = i / n, j / m; V.append((x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z(a))); q = 1 - a if dos else a; U.append(((X + 4 + q * (W_ - 8)) / 2048, 1 - (Y + 4 + (1 - b) * (H_ - 8)) / 2048))
    F_ = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)[::-1 if dos else 1] for j in range(m) for i in range(n)]; o = make("feuillet", V, F_, mat, True, U); o["uv"] = 1; return lisser(o, 60)


@objet((.02, -20.62, -2.1), (.62, -20.2, -1.8), (.02, -20.95, -1.45), (.34, -20.42, -1.95), (.1, -20.8, -1.0), **VUE_C)
def carnet_garde():
    """The guard's log-book, face up on the mulch, a pencil in it."""
    w, h, e = .148, .210, .012; o = [feuillet("couverture", 0, w, 0, h, lambda a: e + .0012 * math.sin(a * 2.6)), feuillet("dos", 0, w, 0, h, lambda a: .0004, dos=True)]; bl = PAPIERS_G["blanc"]; q = box((w - .006, h - .006, e - .002), (w / 2 - .001, h / 2, e / 2 + .0002), "papiers_foret", (0, 0, 0), .0006)
    lay = q.data.uv_layers.active or q.data.uv_layers.new(name="UVMap")
    for g in q.data.polygons:
        for k in g.loop_indices:
            p = q.data.vertices[q.data.loops[k].vertex_index].co; lay.data[k].uv = ((bl[0] + 20 + (p.x if abs(g.normal.z) > .5 else p.x + p.y) / (w + h) * 420) / 2048, 1 - (bl[1] + 20 + (p.y / h if abs(g.normal.z) > .5 else p.z / e) * 200) / 2048)
    q["uv"] = 1; d = PAPIERS_G["dos"]; V = [(-.0010 - .0030 * math.sin(PI * k / 6), y, e * k / 6 + .0004) for y in (0, h) for k in range(7)]; r_ = make("dos", V, [(k, k + 1, k + 8, k + 7) for k in range(6)], "papiers_foret", True, [((d[0] + 10 + 60 * (i % 7) / 6) / 2048, 1 - (d[1] + 20 + 600 * (i // 7)) / 2048) for i in range(14)]); r_["uv"] = 1
    if sum(p.normal.x for p in r_.data.polygons) > 0:
        r_.data.flip_normals()
    cr = tube([(w * .30, h + .022, e * .72), (w * .30, h - .10, e * .72)], .0034, "bois_vieux", 6); x, y = .22, -20.52; z = max(SOLC(x + a, y + b) for a in (0, .1, .2) for b in (0, .1, .2)); G = Tr(x, y, z - .004) @ Rz(-.55) @ Rx(.02); return [Piece("carnet_garde", poser(o + [q, lisser(r_, 60), cr], M=G), "libre", masse=.16, son="papier", note="à lire : carnet_garde_ouvert")]


@objet((-.06, -20.72, -2.1), (.66, -20.1, -1.8), (.20, -20.98, -1.52), (.30, -20.42, -1.97), (.1, -20.8, -1.0), **VUE_C)
def carnet_garde_ouvert():
    """Open at the last two pages he wrote."""
    w, h = .150, .210; z = lambda a: .0016 + .0075 * (1 - math.exp(-a * 9)) * (1 - .45 * a); o = [feuillet("page_1", -w, 0, 0, h, lambda a: z(1 - a)), feuillet("page_2", 0, w, 0, h, z), feuillet("dos", -w - .002, 0, -.002, h + .002, lambda a: .0004), feuillet("dos", 0, w + .002, -.002, h + .002, lambda a: .0004)]
    o += [feuillet("dos", -w - .002, 0, -.002, h + .002, lambda a: 0, dos=True), feuillet("couverture", 0, w + .002, -.002, h + .002, lambda a: 0, dos=True)]; bl = PAPIERS_G["blanc"]
    for s in (-1, 1):                                                          # edges of the pages
        for (xa, ya), (xb, yb) in (((0, 0), (s * w, 0)), ((s * w, 0), (s * w, h)), ((s * w, h), (0, h))):
            n = 10; V = []; U = []
            for i in range(n + 1):
                a, b = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n; k = abs(a) / w; V += [(a, b, .0005), (a, b, z(k))]; U += [((bl[0] + 20 + i * 40) / 2048, 1 - (bl[1] + 240) / 2048), ((bl[0] + 20 + i * 40) / 2048, 1 - (bl[1] + 40) / 2048)]
            q = make("tranche", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::s] for i in range(n)], "papiers_foret", True, U); q["uv"] = 1; o.append(q)
    x, y = .30, -20.52; zz = max(SOLC(x + a, y + b) for a in (-.15, 0, .15) for b in (0, .1, .2)); return [Piece("carnet_garde_ouvert", poser(o, M=Tr(x, y, zz - .002) @ Rz(-.25)), "rechange", masse=.16, son="papier", note="à montrer quand le joueur lit le carnet ; texte dans docs/TEXTES.md")]


# ------------------------------------------------------------------ fallen giant
@objet((-3.2, -37.6, -5.4), (9.4, -29.6, 1.2), (5.9, -38.7, -2.3), (3.4, -33.6, -2.6), "lune", angle=68, expo=1.0, fond=("foret_sentier",))
def tronc_couche():
    """An oak that came down with its roots across the path: one has to go under it on hands and knees."""
    P, t, m = pas(-33.7); Rr = .50; c = P + Z3 * (.95 + Rr); u = (m + Z3 * .075).normalized(); a, b = c - u * 3.55, c + u * 5.5; r = random.Random(337); seg, n = 26, 62; T = SIZE["ecorce_zeen"]; x = u.cross(Z3).normalized(); y = x.cross(u); y = y if y.z > 0 else -y; V, U = [], []; reps = 2
    ray = lambda k, g: (Rr + .06 * math.exp(-k * 9) + .30 * math.exp(-k * 26) * (.55 + .45 * math.cos(g * 6 + 1))) * (1 - .24 * k) * (1 + .055 * noise.noise(Vector((math.cos(g) * .9, math.sin(g) * .9, k * 5))) + .030 * noise.noise(Vector((math.cos(g) * 3.4, math.sin(g) * 3.4, k * 9))) + .022 * noise.noise(Vector((math.cos(g) * 9, math.sin(g) * 9, k * 7))))
    for i in range(n + 1):
        k = i / n; q = a.lerp(b, k) + y * .05 * math.sin(k * 5) + x * .07 * noise.noise(Vector((k * 3, 1, 1)))
        for j in range(seg + 1):
            g = 2 * PI * (j % seg) / seg; rr = ray(k, g); bout = max(0, k - .93) / .07; rr *= 1 - .10 * bout; V.append(tuple(q + (x * math.cos(g) + y * math.sin(g)) * rr + u * (bout * .42 * noise.noise(Vector((math.cos(g) * 4, math.sin(g) * 4, 7)))))); U.append((j / seg * reps + .13, (b - a).length * k / T))
    M_ = seg + 1; F_ = [(i * M_ + j, i * M_ + j + 1, (i + 1) * M_ + j + 1, (i + 1) * M_ + j) for i in range(n) for j in range(seg)]; tr = maille("tronc", V, F_, ["ecorce_zeen"], [0] * len(F_), [[U[k] for k in f] for f in F_])
    if sum((Vector(p.center) - (a + (b - a) * ((Vector(p.center) - a).dot(b - a) / (b - a).length_squared))).dot(p.normal) for p in tr.data.polygons) < 0:
        tr.data.flip_normals()
    tr["uv"] = 1; lisser(souder(tr), 70); o = [tr]; e = b                         # splintered end
    for i in range(46):
        g, q = r.random() * 6.28, math.sqrt(r.random()) * .36; p = e + (x * math.cos(g) + y * math.sin(g)) * q; l = r.uniform(.10, .42) * (1.25 - q); s = rondin(p - u * .30, p + u * l + (x * r.gauss(0, .02) + y * r.gauss(0, .02)), r.uniform(.028, .058), .006, 3400 + i, "bois_pourri", 4, 6, .2, 0); o.append(s)
    rac = [];                                                                  # the plate of earth and roots
    D = Matrix((x, y, u)).transposed().to_4x4(); q = solide(lambda X, Y, Z: (np.sqrt((X / 1.50) ** 2 + (Y / 1.56) ** 2 + ((Z + .34) / .36) ** 2) - 1) * .30 + .17 * bruit(X, Y, Z, 1.5) + .10 * bruit(X, Y + 5, Z, 3.8) + .045 * bruit(X, Y, Z + 3, 9), (-1.95, -1.95, -1.0), (1.95, 1.95, .55), .068, "sentier_foret", 3400, "motte"); boxuv(q, .9); q["uv"] = 1; terre = poser([q], M=Tr(*a) @ D)
    def tordue(g, l, r0, monte, chute, seg_, n_=11):
        """One torn root: leaves the collar, runs over the face of the clod, then into the air."""
        d = x * math.cos(g) + y * math.sin(g); tg = -x * math.sin(g) + y * math.cos(g); Q = []; w = r.gauss(0, .10)
        for k in range(n_ + 1):
            f = k / n_; p = a + d * (.20 + l * f) + u * (monte * math.exp(-f * 3.2) + .05 - .16 * f + .05 * math.sin(f * 9 + g)) + tg * (w * math.sin(f * 4) + .07 * math.sin(f * 11 + g * 5)) * l * .6 - Z3 * chute * f ** 3; s = float(t1(p.x, p.y)); p.z = max(p.z, s - .08); Q.append(tuple(p))
        S = [tuple(p) for p in spline(Q, 2)]; return tube(S, [r0 * (1 - .86 * (j / (len(S) - 1)) ** .9) for j in range(len(S))], "ecorce_zeen", seg_)
    for i in range(11):
        rac.append(tordue(i / 11 * 6.283 + r.uniform(-.2, .2), r.uniform(1.5, 2.25), r.uniform(.13, .20), .42, r.uniform(-.1, .25), 8))
    for i in range(34):
        rac.append(tordue(r.random() * 6.283, r.uniform(1.25, 2.1), r.uniform(.022, .060), r.uniform(-.05, .30), r.uniform(.1, .7), 5, 8))
    st = [];
    for i in range(16):
        g, q = r.random() * 6.28, r.uniform(.3, 1.25); p = a + (x * math.cos(g) + y * math.sin(g)) * q - u * r.uniform(.28, .42); st += poser([gres(r.uniform(.06, .19), 3480 + i, .7, 80)], M=Tr(*p) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(0, 6)))
    X_, Y_ = np.meshgrid(np.linspace(-.80, .80, 13), np.linspace(.06, .90, 62)); bm = []    # moss along its back
    Vm, Um = [], []
    for j in range(62):
        for i in range(13):
            k, g = float(Y_[j, i]), PI / 2 + float(X_[j, i]); q = a.lerp(b, k) + y * .05 * math.sin(k * 5) + x * .07 * noise.noise(Vector((k * 3, 1, 1))); w = noise.noise(Vector((float(X_[j, i]) * 1.7, k * 7, 9))) + .5 * noise.noise(Vector((float(X_[j, i]) * 5, k * 22, 3))); ep = .034 * min(1, max(-1, (w + .16 - abs(float(X_[j, i])) ** 2 * .75) * 4)); Vm.append(tuple(q + (x * math.cos(g) + y * math.sin(g)) * (ray(k, g) + ep))); Um.append((float(X_[j, i]) * Rr / .4, k * 9.05 / .4))
    Fm = [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) for j in range(61) for i in range(12)]; mo = maille("mousse", Vm, Fm, ["mousse_source"], [0] * len(Fm), [[Um[k] for k in f] for f in Fm])
    if sum(p.normal.z for p in mo.data.polygons) < 0:
        mo.data.flip_normals()
    mo["uv"] = 1; lisser(mo, 80); return [Piece("tronc_couche", o + [mo], son="bois", note="0,95 m sous le tronc : on passe accroupi"), Piece("tronc_couche_racines", terre + rac + st, son="terre")]


# ------------------------------------------------------------------ the hollow oak
R_IN = lambda z: .64 - .11 * rampe((np.asarray(z) - 1.7) / 1.4)
FENTE = PI + .10                                               # where it opens: towards the path


def chene_ext(th, z):
    """Outer radius of the old oak: buttresses at the foot, swollen above, burrs."""
    k = np.exp(-np.clip(z + .15, 0, 9) / .62); lob = .5 + .5 * np.cos(th * 7 + .9 * np.sin(th * 2 + .7) + .4); lob = lob ** 1.6; return .93 + .06 * np.sin(z * 1.1 + 1) - .035 * z + k * (.16 + .62 * lob) + .055 * np.cos(th * 3 + z * .8) + .035 * np.cos(th * 7 + 1.3 + z * .35) * rampe(z / 1.0)


@objet((-2.2, -23.4, -3.7), (2.9, -18.2, 4.6), (-4.0, -23.9, -.15), (.1, -20.8, -.55), "lune", angle=66, expo=1.0, fond=("foret_sentier",))
def chene_creux():
    """Five hundred years, dead at the top, open at the foot: a body fits in, standing. Two were enough to wear the threshold smooth."""
    X0, Y0, Z0_ = CREUX; ca, sa = math.cos(FENTE), math.sin(FENTE); dents = lambda th: 4.55 + .62 * np.sin(th * 2 + 1.1) + .42 * np.sin(th * 5 + .3) + .30 * np.sin(th * 9 + 2) + .16 * np.sin(th * 17)
    LOUPES = [(.9, 1.35, .30), (2.1, 2.5, .24), (-.9, 1.9, .34), (4.55, 2.9, .22), (.15, 3.1, .26), (2.55, .95, .20)]
    def corps(x, y, z):
        th = np.arctan2(y, x); q = np.hypot(x, y); d = (q - chene_ext(th, z)) * .80 + .040 * bruit(x, y, z * .35, 3.2) + .016 * bruit(x, y, z * .22, 11)
        for a, h, t in LOUPES:
            c = float(chene_ext(np.array(a), np.array(h))) * .93; d = sunion(d, ellips(x, y, z, (math.cos(a) * c, math.sin(a) * c, h), (t, t, t * .85)), .16)
        d = np.maximum(d, (z - dents(th)) * .55); ri = R_IN(z) + .045 * bruit(x, y, z * .5, 2.6) + .018 * bruit(x, y, z * .35, 8); d = scut(d, (q - ri) * .9, .03); s, v = x * ca + y * sa, -x * sa + y * ca; la = .36 * np.clip(1 - np.clip((z - .55) / 1.55, 0, 1) ** 1.7, .001, 1) ** .62 * (1 + .10 * np.sin(z * 4.1)) + .035 * np.sin(z * 7 + 1); e = np.maximum(np.abs(v + .05 * np.sin(z * 2.2)) - la, np.maximum(-s, z - 2.08)); return scut(d, e, .09)
    H = 5.75; o = solide(corps, (-2.05, -2.05, -1.45), (2.05, 2.05, H), .052, "ecorce_zeen", 14500, "chene"); boxuv(o, SIZE["bois_pourri"], (.2, .4)); o.data.materials.append(material("bois_pourri")); me = o.data; lay = me.uv_layers.active.data; T = SIZE["ecorce_zeen"]; reps = 5
    for p in me.polygons:
        c = p.center; q = math.hypot(c.x, c.y); th = math.atan2(c.y, c.x); s, v = c.x * ca + c.y * sa, -c.x * sa + c.y * ca; ext = float(chene_ext(np.array(th), np.array(c.z))); rad = (p.normal.x * c.x + p.normal.y * c.y) / max(q, 1e-6)
        if q < float(R_IN(c.z)) + .12 and rad < .5 or (s > 0 and abs(v) < .52 and c.z < 2.2 and q < ext - .09) or (c.z > 3.4 and q < ext - .13 and rad < .75):
            p.material_index = 1; continue
        for l in p.loop_indices:
            w = me.vertices[me.loops[l].vertex_index].co; a = math.atan2(w.y, w.x); a += 2 * PI * round((th - a) / (2 * PI)); lay[l].uv = (a / (2 * PI) * reps, w.z / T)
    o["uv"] = 1; r = random.Random(500); O = [o]
    for i, (a, h, l, m_) in enumerate(((.5, 3.5, 1.35, .7), (3.9, 3.75, .95, .9), (-1.3, 4.1, 1.7, 1.1))):              # what is left of the great limbs
        d = Vector((math.cos(a), math.sin(a), 0)); c = float(chene_ext(np.array(a), np.array(h))); p = d * (c - .30) + Z3 * h; O.append(rondin(p, p + d * l + Z3 * l * m_, .27, .17, 5010 + i, "ecorce_zeen", 14, 14, .9, 3)); e = p + d * l + Z3 * l * m_; f = (e - p).normalized()
        for k in range(12):
            q = Vector((r.gauss(0, .07), r.gauss(0, .07), r.gauss(0, .07))); O.append(rondin(e + q - f * .12, e + q + f * r.uniform(.05, .34), .034, .004, 5020 + i * 20 + k, "bois_pourri", 3, 5, .2, 0))
    poser(O, M=Tr(X0, Y0, Z0_)); sol = nappe("sol", lambda x, y: np.maximum(Z0_ + .02 + .030 * vn(x, y, 2.3, 51) + .012 * vn(x, y, 7, 52) + .10 * rampe((np.hypot(x - X0, y - Y0) - .42) / .3), -9), lignes(X0 - 1.45, X0 + .80, .075), lignes(Y0 - .82, Y0 + .82, .075), "litiere_zeen", lambda x, y: math.hypot(x - X0, y - Y0) < .80 or (x < X0 and abs(y - Y0 - .02) < .42))
    for v in sol.data.vertices:                                                  # the threshold slopes down to the ground outside
        g = max(0, X0 - v.co.x - .62) / .7
        if g > 0:
            v.co.z = v.co.z * (1 - min(1, g)) + (float(t1(v.co.x, v.co.y)) - .02) * min(1, g)
    sol["uv"] = 1; f = Feuillage("lierre"); ti = []; A = arbre(O[0])                       # ivy climbing on the side of the hill
    for k in range(7):
        a = r.uniform(-1.9, 1.1); z = Z0_ - .35; Q = []
        for j in range(15):
            a += r.gauss(0, .10); z += r.uniform(.17, .29); h = A.ray_cast(Vector((X0 + math.cos(a) * 3, Y0 + math.sin(a) * 3, z)), Vector((-math.cos(a), -math.sin(a), 0)))
            if h[0] is None or z > Z0_ + 3.9:
                break
            if (h[0] - Vector((X0, Y0, h[0].z))).length < .7:
                break
            Q.append(h[0] + h[1] * .012); N_ = h[1]; b = 0
            for _ in range(2 if j else 0):
                t = r.uniform(.24, .36); X = N_.cross(Z3).normalized(); yv = (Z3 * r.uniform(-.2, .9) + X * r.uniform(-1, 1)).normalized(); zv = (N_ + yv * .12).normalized(); xv = yv.cross(zv).normalized(); zv = xv.cross(yv); f.feuille(Matrix((( xv.x, yv.x, zv.x, Q[-1].x + N_.x * .03), (xv.y, yv.y, zv.y, Q[-1].y + N_.y * .03), (xv.z, yv.z, zv.z, Q[-1].z + N_.z * .03), (0, 0, 0, 1))), r.randrange(4), t, .10, .10)
        if len(Q) > 3:
            ti.append(tube([tuple(q) for q in Q], [.013 * (1 - .7 * i / len(Q)) for i in range(len(Q))], "ecorce_ancienne", 5))
    return [Piece("chene_creux", O + ti, son="bois", note="cachette : entrée de 0,72 m tournée vers le sentier, creux de 1,25 m"), Piece("chene_creux_sol", [sol], son="feuilles"), Piece("chene_creux_lierre", [f.objet("lierre")], son="feuillage", note="deux faces, découpé par l'alpha")]


@objet((-10.2, -64, -6.8), (8.6, -7.8, 1.2), (-5.4, -17.6, .3), (-3.4, -14.4, -.5), "lune", angle=60, expo=1.0, fond=("foret_sentier",))
def racines_sentier():
    """Roots of the great oaks, bare where they cross the path; feet have worn their backs."""
    J = json.load(open(os.path.join(ROOT, "game/assets/models/arbres/poses.json"), encoding="utf8"))["lieux"]["foret"]; r = random.Random(88); o = []; P, T, _ = sentier(); n = 0
    for p in J:
        x, y, z = p["origine"]
        if p["modele"] not in ("zeen_a", "zeen_b", "zeen_c") or not -62 < y < -8.5:
            continue
        d, i = T.query((x, y))
        if d > 5.2:
            continue
        b = math.atan2(P[i][1] - y, P[i][0] - x)
        for k in range(3 if d < 4 else 2):
            a = b + (k - 1) * .42 + r.uniform(-.15, .15); l = d + r.uniform(.3, 1.7); m = max(8, int(l / .24)); q = Vector((x, y)); s0 = .35 if p["modele"] != "zeen_a" else .7; Q = []
            q += Vector((math.cos(a), math.sin(a))) * s0
            for j in range(m):
                Q.append((q.x, q.y)); a += r.gauss(0, .16) + .10 * math.sin(j * .9 + n); q += Vector((math.cos(a), math.sin(a))) * (l - s0) / m
            if any(abs(w[1] - float(bed(w[0]))) < 1.6 for w in Q):
                continue
            o.append(racine(Q, r.uniform(.055, .105) * (1.3 if p["modele"] == "zeen_a" else 1), .012, graine=880 + n)); n += 1
            if len(Q) > 12:                                                    # a side root
                w = Q[len(Q) // 2]; a2 = math.atan2(Q[-1][1] - w[1], Q[-1][0] - w[0]) + r.choice((-1, 1)) * .7; o.append(racine([(w[0] + math.cos(a2 + .12 * math.sin(e)) * .2 * e, w[1] + math.sin(a2 + .12 * math.sin(e)) * .2 * e) for e in range(8)], .040, .008, graine=980 + n, seg=5))
    print("   %d racines" % len(o)); return [Piece("racines_sentier", o, son="bois", note="font trébucher : ralentir un peu le joueur s'il court")]


@objet((-14.5, -46, -8), (14.5, .4, 4.0), (-3.2, -10.6, 1.65), (6.4, -5.2, .3), "lune", angle=70, expo=.9, fond=("falaise_milieu", "falaise_droite"))
def rochers_foret():
    """Blocks that came down from the cliff and rolled: they close the clearing on both sides."""
    r = random.Random(61); o = []; L = [(-7.4, -3.2, 1.05), (-8.0, -5.6, .80), (-7.0, -7.9, .62), (-6.4, -1.9, .55), (7.3, -2.9, 1.15), (7.9, -5.3, .72), (7.4, -7.7, .90), (6.2, -1.8, .50), (5.4, -9.9, .48), (-5.0, -10.2, .55), (-6.1, -20.2, .70), (-6.6, -26.4, .85), (6.7, -35.4, .60), (-1.8, -25.2, .42), (1.2, -31.6, .50), (-9.3, -9.0, .95), (9.6, -9.9, .7)]
    for k, (x, y, t) in enumerate(L):
        q = gres(t, 6100 + k, r.uniform(.62, .85), 620 if t > .7 else 380); o += poser([q], M=Tr(x, y, float(t1(x, y)) + t * .18) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.2, .2)))
        for j in range(3):
            a, u = r.random() * 6.28, r.uniform(.08, .22); X, Y = x + math.cos(a) * t * 1.12, y + math.sin(a) * t * 1.12
            o += poser([gres(u, 6200 + k * 4 + j, .65, 90)], M=Tr(X, Y, float(t1(X, Y)) + u * .2) @ Rz(r.uniform(0, 6.28)))
    return [Piece("rochers_foret", o, son="pierre")]


@objet((-14, -67, -7.5), (13.5, 1.2, 4.2), (-.8, -9.3, 1.2), (.2, -6.2, -.1), "lune", angle=55, expo=1.0, fond=("foret_sentier",))
def feuilles_mortes_foret():
    """Oak leaves that lie on top of the others, curled: along the path, on the footbridge, blown against the wall."""
    r = random.Random(77); f = Feuillage("feuilles_sol"); P, _, s = sentier(); n = 0; ponts = livrees("passerelle"); k = 0
    while n < 1560 and k < 9000:
        k += 1; q = r.random()
        if q < .62:
            i = r.randrange(len(P)); x, y = P[i][0] + r.gauss(0, 1.15), P[i][1] + r.gauss(0, .3)
        elif q < .90:
            a, u = r.random() * 6.28, math.sqrt(r.random()); x, y = CLAIR[0] + math.cos(a) * u * 6.0, CLAIR[1] + math.sin(a) * u * 5.2
        else:
            x, y = r.uniform(-3.3, 3.3), -.62 - abs(r.gauss(0, .28))
        if y > -.62 or abs(y - float(bed(x))) < 1.3 and not .9 < x < 5.6:
            continue
        N_ = normale(x, y, .1); z = float(t1(x, y))
        if abs(y - float(bed(x))) < 2.9:
            h = ponts.ray_cast(Vector((x, y, -2)), Vector((0, 0, -1)))
            if h[0] is not None and h[1].z > .8 and h[0].z > z - .02:
                z, N_ = h[0].z - .004, h[1]
            elif abs(y - float(bed(x))) < 1.6:
                continue
        a = r.random() * 6.28; X = Vector((math.cos(a), math.sin(a), 0)); X = (X - N_ * X.dot(N_)).normalized(); Y = N_.cross(X); t = r.uniform(.085, .145); M = Matrix(((X.x, Y.x, N_.x, x), (X.y, Y.y, N_.y, y), (X.z, Y.z, N_.z, z + .011 + r.random() * .012), (0, 0, 0, 1))) @ Rx(r.uniform(-.02, .30)) @ Matrix.Rotation(r.uniform(-.35, .35), 4, "Y") @ Tr(0, -t / 2, 0); f.feuille(M, r.choice((0, 0, 1, 1, 2, 3)), t, r.uniform(-.5, .3), r.uniform(-.1, .35)); n += 1
    return [Piece("feuilles_mortes_foret", [f.objet("feuilles")], son="feuilles", note="deux faces, découpé par l'alpha, sans ombre portée ni collision")]


def livrees(*noms):
    """Delivered pieces as one ray-casting tree; they leave the scene at once."""
    O = charger("foret", noms)
    for o in O:
        o["mat"], o["room"], o["uv"] = o.data.materials[0].name.lstrip("_").split(".")[0], "foret", 1
    q = join(O, "tmp"); T = arbre(q); bpy.data.objects.remove(q); return T


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
