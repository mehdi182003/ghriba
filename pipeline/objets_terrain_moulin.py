"""The hill round the oil mill: a terrace cut in the slope, the bank behind it, the road of the sacks, olive trees, then the slope down to where the country is painted. Folder moulin/, frame of the mill.

usage: objets_terrain_moulin.py [name ...] [--image] [--res=1000x750] [--spp=24]
The relief is the one of the house (paysage.sol), taken sixty metres east of it, so that the painted mountains (dehors/fond_montagnes) go on from it.
"""
from objets_moulin import *
from objets_rue import Fouillis, HERBE, FENOUIL, RONCE, murette, talus
from objets_jardin import Feuillage
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import paysage
from semis import Semis, PRES_ARBRE, PRES_BUISSON

AVANT = set(ATELIER)
lieu("moulin")
BUDGET.update(moulin_terrain=15000, moulin_talus=16000, moulin_chemin=9000)
DX, DY = 60.0, 10.0                                            # where the mill stands on the relief of the house
AIRE = (-1.6, 11.2, -7.0, -.30)                                # what moulin_aire already covers
ROUTE = [(1.95, -6.2), (1.95, -7.2), (1.55, -9.2), (.1, -11.8), (-3.2, -14.2), (-8.5, -16.2), (-15, -17.6), (-23, -18.4), (-32, -20.6), (-42, -25.5), (-52, -32), (-60, -41), (-66, -52)]
OLIVIERS = ((-7.4, -5.2, 2201, 1.0), (9.6, -11.6, 2202, .86), (17.6, -4.6, 2203, .94))      # x, y, seed, size
rampe = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
_T = {}


def _bruit(x, y, e, g):
    return bruit(np.asarray(x, float).ravel(), np.asarray(y, float).ravel(), np.full(np.size(x), g), 1 / e).reshape(np.shape(x))


def brut(x, y):
    """The terrace joined to the hill, without the road."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if "ref" not in _T:
        _T["ref"] = float(paysage.sol(4.8 + DX, 2.5 + DY)) + .55
    d = np.hypot(np.maximum(np.maximum(-3.4 - x, x - 13.0), 0), np.maximum(np.maximum(-7.1 - y, y - 8.6), 0)); k = rampe(d / 11.0)
    plat = np.where(y < -.25, sol_a(x, np.minimum(y, -.25)), .02 + .05 * _bruit(x, y, 3.1, 4.4) + .02 * _bruit(x, y, .9, 7.7)); nat = paysage.sol((x + DX).ravel(), (y + DY).ravel()).reshape(x.shape) - _T["ref"]
    z = plat * (1 - k) + nat * k + (.30 * _bruit(x, y, 7.0, 1.3) + .11 * _bruit(x, y, 2.2, 2.9)) * rampe(d / 5) + 1.25 * rampe((y - 8.75 + .75 * np.exp(-((x - 9.7) / 1.0) ** 4)) / (.22 + 2.0 * np.exp(-((x - 9.7) / 1.0) ** 4))) * rampe((x + 5.5) / 1.6) * rampe((15.5 - x) / 1.6) * (1 - rampe((y - 10) / 16))
    return z - .55 * rampe((-7.05 - y) / .9) * (1 - rampe((-9 - y) / 9)) * (1 - np.exp(-((x - 1.95) / 1.5) ** 4))


def route():
    """Points of the road and their height: it takes the slope as gently as it can."""
    if "route" not in _T:
        P = np.array([tuple(p)[:2] for p in spline([(x, y, 0) for x, y in ROUTE], 24)]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, L[-1], .25); P = np.stack([np.interp(s, L, P[:, k]) for k in (0, 1)], 1); z = brut(P[:, 0], P[:, 1]); q = gaussian_filter1d(z, 18, mode="nearest"); k = rampe((s - 1.0) / 7); _T["route"] = P, z * (1 - k) + q * k, cKDTree(P), s
    return _T["route"]


def ter(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = brut(x, y); P, zr, T, s = route(); d, i = T.query(np.stack([x.ravel(), y.ravel()], 1)); d, zr = d.reshape(x.shape), zr[i].reshape(x.shape); w = 1 - rampe((d - 1.35) / 2.4); w = w * (y < -6.9); return z * (1 - w) + (zr - .15 * (1 - rampe((d - 1.05) / .45))) * w


t1 = lambda x, y: float(ter(np.array([[x]]), np.array([[y]]))[0, 0])


def bati(x, y):
    """Under the mill itself."""
    return -.45 < x < MX + .45 and -.20 < y < MY + .45


def loin_route(x, y):
    return float(route()[2].query((x, y))[0])


@objet((-130, -130, -60), (130, 130, 72), (-3.4, -12.6, 1.5), (4.8, -2.0, 1.4), "lune", angle=66, expo=.8, fond=("moulin_aire", "muret_moulin"))
def moulin_terrain():
    e = lambda a, b, n, k: [round(a + (b - a) * (i / n) ** k, 3) for i in range(1, n + 1)]; X = sorted(set([-v for v in e(12, 126, 30, 1.6)] + list(np.round(np.linspace(-12, 20, 74), 3)) + e(20, 126, 28, 1.6) + [AIRE[0], AIRE[1]])); Y = sorted(set([-v for v in e(21, 128, 30, 1.5)] + list(np.round(np.linspace(-21, 13, 80), 3)) + e(13, 126, 28, 1.6) + [AIRE[2], 8.72, 8.98]))
    def f(x, y):
        m = np.minimum(np.minimum(x - AIRE[0], AIRE[1] - x), np.minimum(y - AIRE[2], AIRE[3] - y)); return ter(x, y) - .10 * rampe(m / .45) - .004
    garde = lambda x, y: not bati(x, y) and not (AIRE[0] + .7 < x < AIRE[1] - .7 and AIRE[2] + .7 < y < AIRE[3]) and math.hypot(x - 4.8, y) < 124
    return [Piece("moulin_terrain", [talus(nappe("terrain", f, X, Y, "versant", garde, 15000))], son="terre", note="tout le tour du moulin jusqu'à 124 m ; remplace le sol fabriqué par prepare_terrain.py ; le joueur peut marcher sur les 30 premiers mètres")]


@objet((-69, -55, -30), (4.5, -6.4, 2), (3.4, -5.2, 1.6), (-1.4, -13.2, -1.2), "lune", angle=62, expo=.8, fond=("moulin_aire", "muret_moulin", "moulin_terrain"))
def moulin_chemin():
    """The road of the sacks: two ruts, a hump of grass between them, its edges lost in the slope."""
    P, zr, T, s = route(); k = [i for i in range(len(P)) if P[i][1] < -6.55][0]; I = list(range(k, len(P) - 1)); n = 26; V, UV, F_ = [], [], []; r = random.Random(3)
    for a, i in enumerate(I):
        t = P[min(i + 2, len(P) - 1)] - P[max(i - 2, 0)]; t = t / np.linalg.norm(t); m = np.array((-t[1], t[0])); la = 1.85 + .30 * noise.noise(Vector((s[i] * .35, 1.7, 0))) + .12 * noise.noise(Vector((s[i] * 1.4, 4.1, 0)))
        for j in range(n + 1):
            u = j / n * 2 - 1; x, y = P[i] + m * u * la * (1 + .05 * noise.noise(Vector((s[i] * 1.1, u * 3, 8)))); b = abs(u) * la; orn = sum(math.exp(-((u * la - c) / .17) ** 2) for c in (-.62, .62)); z = zr[i] + .022 * noise.noise(Vector((x * 1.7, y * 1.7, 3))) + .010 * noise.noise(Vector((x * 6, y * 6, 5))) - .070 * orn + .020 * math.exp(-(u * la / .3) ** 2)
            q = float(rampe((abs(u) - .62) / .30)); z = z * (1 - q) + q * (t1(x, y) + .020 + .075 * noise.noise(Vector((x * 2.6, y * 2.6, 6))) + .030 * noise.noise(Vector((x * 8, y * 8, 2))) - .09 * max(0, abs(u) - .86) / .14)      # the edge comes and goes in the grass
            V.append((x, y, z)); UV.append((x / 2.0, y / 2.0))
    m_ = n + 1; F_ = [(a * m_ + j, (a + 1) * m_ + j, (a + 1) * m_ + j + 1, a * m_ + j + 1) for a in range(len(I) - 1) for j in range(n)]; o = make("chemin", V, F_, "moulin_aire", True, UV)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    alleger(o, 9000); return [Piece("moulin_chemin", [o], son="terre", note="posé sur moulin_terrain ; de l'aire au bas de la pente ; il disparaît vers le village")]


@objet((-5.5, 7.1, -.6), (15.5, 10.4, 2.6), (13.2, 6.9, 1.7), (6.0, 9.0, .8), "lune", angle=62, expo=.8, fond=("moulin_terrain", "facade_moulin_fond"))
def moulin_talus():
    """Dry wall that holds the cut behind the mill; it has bellied, and one length of it has come down."""
    o = []; zb = -.25
    for x0, L, g in ((-4.6, 9.1, 31), (4.5, 10.0, 32)):
        h = lambda s, x0=x0, L=L: .25 + (1.30 + .10 * math.sin((x0 + s) * .8)) * rampe((x0 + s + 5.0) / 2.2) * rampe((15.0 - x0 - s) / 2.2) * (1 - .66 * math.exp(-((x0 + s - 9.7) / .85) ** 4)); o += murette(Matrix(((-1, 0, 0, x0 + L), (0, 0, 1, 8.72), (0, 1, 0, zb), (0, 0, 0, 1))), L, lambda s, h=h, L=L: float(h(L - s)), g, 4300, pas=.075, ep=.36, bosse=.05)
    r = random.Random(33)
    for i in range(24):
        t = r.uniform(.09, .24); x, y = 9.7 + r.gauss(0, .55), 8.35 - abs(r.gauss(0, .45)); o += poser([bloc(t, 970 + i, .6, 90)], M=Tr(x, y, t1(x, y) + t * .22) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.4, .4)))
    return [Piece("moulin_talus", o, son="pierre", note="soutient la pente derrière le moulin, éboulé à un endroit")]


def houppe(o, lobes):
    """Leaves of a crown face outwards and are lit like the rounded head they belong to: no sheet flashes white on its own."""
    me = o.data; feuille, faces = (4, 1) if len(me.vertices) == 4 * len(me.polygons) else (9, 4); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); C = V.reshape(-1, feuille, 3).mean(1); L = np.array(lobes, float); d = np.linalg.norm(C[:, None] - L[None, :, :3], axis=2) / L[None, :, 3]; p = np.exp(-3 * d); p /= p.sum(1, keepdims=True); m = L[:, :3].mean(0) - (0, 0, .6); R = C - (p @ L[:, :3]) * .6 - m * .4; R /= np.linalg.norm(R, axis=1, keepdims=True)
    N = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", N); G = N.reshape(-1, faces, 3).mean(1); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); mal = np.repeat((G * R).sum(1) < 0, faces); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in np.nonzero(mal)[0]]); bm.to_mesh(me); bm.free(); me.update()
    c = np.array([k.vector for k in me.corner_normals], float); v = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", v); c = c * .5 + R[v // feuille] * .8; me.normals_split_custom_set((c / np.linalg.norm(c, axis=1, keepdims=True)).tolist()); return o


def olivier_seul(nom, X, Y, graine, k):
    """An old olive tree of the grove: six strands round a hollow, five limbs, a crown in rounded heads. k: size."""
    from arbres import Arbre
    r = random.Random(graine); T_ = Arbre(graine); g = T_.g; zb = t1(X, Y) - .12; B = Vector((X, Y, zb)); H = 1.65 * k; brins_ = []; tw0 = r.choice((-1, 1)) * r.uniform(.9, 1.5)
    for q_ in range(6):
        a0 = q_ * PI / 3 + r.uniform(-.25, .25); P_ = []; e = r.uniform(.8, 1.3)
        for i in range(12):
            t = i / 11; a = a0 + tw0 * t; q = k * ((.29 - .10 * t + .10 * max(0, t - .8)) * (1 + .10 * math.sin(t * 7 + q_)) + .32 * e * math.exp(-t * 6.5)); P_.append((tuple(B + Vector((math.cos(a) * q * 1.06, math.sin(a) * q * .92, H * t + (0 if i else -.10)))), k * (.150 - .030 * t - .26 * max(0, t - .8)) * (1 + .15 * math.sin(q_ * 3 + t * 9))))
        brins_ += [(P_[i][0], P_[i + 1][0], P_[i][1], P_[i + 1][1]) for i in range(11)]
    for j in range(5):
        a = j * 1.26 + r.uniform(-.3, .3); e = Vector((math.cos(a), math.sin(a), 0)); L = k * r.uniform(.7, 1.2); p1, p2 = B + e * L * .55, B + e * L; p1.z, p2.z = t1(p1.x, p1.y) + .02, t1(p2.x, p2.y) - .08; brins_ += [(tuple(B + e * .28 * k + Vector((0, 0, .34 * k))), tuple(p1), .13 * k, .08 * k), (tuple(p1), tuple(p2), .08 * k, .034)]
    zt = zb + H - .25 * k; coeur = T_.noeud((X, Y, zt - .1), -1, .16 * k); c1 = T_.noeud((X + .01, Y, zt + .12), coeur, .16 * k); n0 = len(T_.P); lobes = []; a0 = r.uniform(0, 6.28)
    for j in range(5):
        a = a0 + j * 1.2566 + r.uniform(-.28, .28); L = k * r.uniform(2.0, 2.9); h = k * r.uniform(1.2, 2.1) if j else k * 2.7; L = L if j else .5 * k; f = lambda t, up, da=0: (X + math.cos(a + da) * L * t, Y + math.sin(a + da) * L * t, zt + h * up); d_ = r.uniform(-.3, .3)
        T_.membre([(X, Y, zt + .12), f(.24, .28, d_), f(.55, .52, -d_), f(.80, .76, d_ * .5), f(1.0, 1.0)], .15 * k, .042, c1, tors=.024); lobes += [(*f(1.0, 1.02), k * r.uniform(1.05, 1.35)), (*f(.62, .98, .35), k * r.uniform(.85, 1.10))]
    lobes += [(X + r.uniform(-.5, .5), Y + r.uniform(-.5, .5), zt + 2.2 * k, 1.35 * k)]; interdit = lambda p, m=0.0: p[2] < zb + 1.45 * k + m or (bati(p[0], p[1]) and p[2] < 5) or (p[1] < -6.6 and loin_route(p[0], p[1]) < 1.3 and p[2] < t1(p[0], p[1]) + 2.4); pts = []
    while len(pts) < 2300:
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q); x, y, z, R_ = lobes[g.integers(len(lobes))]
        if l > 1 or g.random() > .30 + .70 * l:
            continue
        p = np.array((x, y, z)) + q * (R_, R_, R_ * .80); p[2] -= .10 * max(0, math.hypot(p[0] - X, p[1] - Y) - 2.0 * k) ** 2
        if not interdit(p, .05):
            pts.append(p)
    T_.coloniser(pts, pas=.11, di=1.2, dk=.17, monte=.05, inertie=.55, hasard=.24, interdit=interdit, tours=150, depuis=n0); T_.girth(.0044, 2.35); T_.adoucir(1, n0); c_ = r.uniform(0, 6.28); cr = (X + math.cos(c_) * .36 * k, Y + math.sin(c_) * .36 * k, zb + .70 * k); cav = lambda x, y, z: sunion(ellips(x, y, z, cr, (.20 * k, .20 * k, .30 * k)), ellips(x, y, z, (X, Y, zb + .66 * k), (.16 * k, .16 * k, .42 * k)), .05)
    def relief_(x, y, z, rr):
        w = np.clip(1.8 - (z - zb), 0, 1); a = np.arctan2(y - Y, x - X) - (z - zb) * .65; q = np.clip(rr / .13, .06, 1); return q * (-.017 * w * np.sin(a * 11 + 2 * np.sin(z * 3)) + .022 * bruit(x, y, z * .45, 7) + .0085 * bruit(x, y, z * .35, 24) + .0028 * bruit(x, y, z, 60))
    noeuds = []
    for i in r.sample([i for i in range(n0, len(T_.P)) if T_.R[i] > .045], 12):
        d = T_.P[i] - T_.P[T_.pa[i]]; d = d / np.linalg.norm(d); u = np.cross(d, g.normal(0, 1, 3)); u = u / np.linalg.norm(u); noeuds.append((T_.P[i] + u * T_.R[i] * .95, min(.08, T_.R[i] * r.uniform(.4, .8))))
    bois = T_.bois("ecorce_ancienne", .016, .0170, 11000, relief_, noeuds, brins_, creux=cav, fondu=.16); ram = T_.rameaux("ecorce_ancienne", .016, ((.018, 5), (.010, 4), (0, 3)), .20, 2.0); f = Feuillage("feuilles_olivier"); Bt = T_.bouts(); n = 0
    for b in Bt:
        ch = [b]
        while len(ch) < 6 and T_.pa[ch[-1]] >= 0:
            ch.append(T_.pa[ch[-1]])
        for j in range(r.choice((2, 3, 3, 4))):
            q = r.choice(ch[:4]) if j else b; i = ch.index(q); p = Vector(T_.P[q]); d = Vector(T_.P[ch[max(0, i - 1)]] - T_.P[ch[min(len(ch) - 1, i + 1)]]).normalized(); a = r.uniform(0, 6.28); y = (d * (.9 if j == 0 else .5) + Vector((math.cos(a), math.sin(a), r.uniform(-.75, .35))) * (.45 if j == 0 else .8)).normalized(); z = Vector((r.gauss(0, .45), r.gauss(0, .45), 1)); x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; f.feuille(M, r.choice((0, 0, 1, 1, 2, 2, 3)), r.uniform(.30, .52), r.uniform(.05, .45), r.uniform(-.2, .3), n=1); n += 1
    print(nom, len(bois.data.polygons), len(ram.data.polygons), len(T_.P), "noeuds,", len(Bt), "bouts,", n, "brins")
    return [Piece(nom, [bois], son="bois", note="vieil olivier creux"), Piece(nom + "_rameaux", [ram], son="bois", note="branches fines"), Piece(nom + "_feuilles", [houppe(f.objet(), lobes)], son="feuillage", note="deux faces, découpe par l'alpha ; à faire trembler au vent")]


def _olivier(i):
    x, y, g, k = OLIVIERS[i]; n = "moulin_olivier_%d" % (i + 1); z = -1.0
    def f():
        return olivier_seul(n, x, y, g, k)
    f.__name__ = n; f.__doc__ = "Old olive tree of the grove."; a = math.atan2(y + 6, x - 4); BUDGET[n] = 60000
    objet((x - 5, y - 5, z - 4), (x + 5, y + 5, z + 8), (x - math.cos(a) * 7.5, y - math.sin(a) * 7.5, 1.6), (x, y, 1.9), "lune", angle=58, expo=.8, haut=False, fond=("moulin_terrain", "moulin_aire", "moulin_chemin"))(f)


for i in range(3):
    _olivier(i)


def marche(x, y):
    """How far from where the player walks: the yard and the first thirty metres of the road."""
    P = route()[0]; return min(math.hypot(max(AIRE[0] - x, 0, x - AIRE[1]), max(AIRE[2] - y, 0, y - .5)), float(np.hypot(*(P[:120] - (x, y)).T).min()))


def _libre(x, y, m=0.0):
    return not bati(x, y) and not (AIRE[0] - m < x < AIRE[1] + m and AIRE[2] - m < y < 9.4 + m)


@objet((-126, -126, -60), (126, 126, 80), (3.0, -5.6, 1.6), (-7, -16, .2), "lune", angle=74, expo=.8, haut=False, fond=("moulin_terrain", "moulin_aire", "moulin_chemin", "muret_moulin"))
def moulin_arbres():
    """The grove and the scrub of the slope: in the round near the yard and the road (semis.py), on cards turned towards the yard further away; boulders."""
    r = random.Random(2250); f, rien = Fouillis("arbres_loin"), Fouillis("arbres_loin"); S_ = Semis("moulin", "moulin_arbres", 2251, marche); T = (5.6, 7.4, 8.6, 2.4); pris = [(x, y, 3.2 * k) for x, y, _, k in OLIVIERS]; n = [0] * 4; B = lambda x, y, g, e: float(_bruit(np.array([x]), np.array([y]), e, g)[0]); essais = 0
    while sum(n) < 620 and essais < 40000:                                       # trees
        essais += 1; d = 15 + 100 * r.random() ** .8; a = r.uniform(-PI, PI); x, y = 4.8 - math.sin(a) * d, -4 - math.cos(a) * d; c = r.choices((0, 1, 2, 3), (62, 14, 5, 30))[0]; rr = T[c] * .34
        if not _libre(x, y, 5 if c < 3 else 1.5) or loin_route(x, y) < (3.2 if c < 3 else 2.6) or any(math.hypot(x - p, y - t) < (rr + q) * .9 for p, t, q in pris) or B(x, y, 4.0, 22) < -.30:
            continue
        pris.append((x, y, rr)); n[c] += 1; h = T[c] * r.uniform(.72, 1.12); pres = marche(x, y) < (PRES_ARBRE if c < 3 else PRES_BUISSON); pres and (S_.arbre(c, x, y, t1(x, y), h) if c < 3 else S_.buisson(x, y, t1(x, y) - .05, h * .8)); (rien if pres else f).au_loin(x, y, t1(x, y) - .03 * h, h, c, -a + r.uniform(-.2, .2), r.choice((-1, 1)), r)
    m = 0
    for _ in range(30000):                                                      # thickets
        d = 11 + 80 * r.random() ** 1.3; a = r.uniform(-PI, PI); x, y = 4.8 - math.sin(a) * d, -4 - math.cos(a) * d
        if m >= 900:
            break
        if _libre(x, y, 1.2) and loin_route(x, y) > 2.2 and B(x, y, 9.0, 11) > .06 + .10 * r.random():
            m += 1; h = r.uniform(.5, 1.4); pres = marche(x, y) < PRES_BUISSON; pres and S_.buisson(x, y, t1(x, y) - .05, h); (rien if pres else f).au_loin(x, y, t1(x, y) - .10 * h, h, 3, -a + r.uniform(-.25, .25), r.choice((-1, 1)) * r.uniform(.9, 1.5), r)
    o = [f.objet("arbres")]; P = []; k = 0
    while k < 70:
        d = 9 + 60 * r.random() ** 1.1; a = r.uniform(-PI, PI); x, y = 4.8 - math.sin(a) * d, -4 - math.cos(a) * d; t = min(1.3, max(.14, r.lognormvariate(-1.0, .6)))
        if not _libre(x, y, .6) or loin_route(x, y) < 1.7 + t or (x < -11 and -16 < y < 3) or any(math.hypot(x - p, y - q) < 7 or (abs((x - 4.8) * (q + 3) - (y + 3) * (p - 4.8)) / math.hypot(p - 4.8, q + 3) < 2.5 and (x - 4.8) * (p - 4.8) + (y + 3) * (q + 3) > 0) for p, q, _, _ in OLIVIERS) or any(math.hypot(x - p, y - q) < (t + w) * .7 for p, q, w in P):
            continue
        P.append((x, y, t)); o += poser([bloc(t, 9400 + k, .62, 60 + int(110 * min(1, t)))], M=Tr(x, y, t1(x, y) - t * .08) @ Rz(r.uniform(0, 6.28)) @ Rx(r.uniform(-.35, .35))); k += 1
    S_.ecrire(); print("arbres", n, "buissons", m); return [Piece("moulin_arbres", o, son="", note="décor ; cartes à deux faces, découpe par l'alpha, et rochers ; ombre portée utile, sans collision")]


@objet((-48, -55, -30), (57, 50, 25), (3.2, -5.4, 1.6), (-1, -11, -.8), "lune", angle=64, expo=.8, haut=False, fond=("moulin_terrain", "moulin_aire", "moulin_chemin", "muret_moulin"))
def moulin_herbes():
    """Burnt grass: along the edges of the yard, between the ruts, at the foot of the walls, then in tussocks down the slope."""
    r = random.Random(2260); g = Fouillis("plantes_sauvages"); B = lambda x, y, k, e: float(_bruit(np.array([x]), np.array([y]), e, k)[0]); a_ = lambda: r.uniform(0, 3.14); n = 0
    pose = lambda x, y, h, c=HERBE, q=2, la=1.2: g.plante(x, y, t1(x, y) - .02, h, c, a_(), q, .06, la)
    for _ in range(520):                                                       # the joint between the beaten ground and the slope
        c = r.randrange(4); u = r.random(); e = r.gauss(.10, .22); x, y = ((AIRE[0] - e, -7 + 6.8 * u), (AIRE[1] + e, -7 + 6.8 * u), (-1.6 + 12.8 * u, AIRE[2] - e), (-1.6 + 12.8 * u, AIRE[2] - e))[c]
        if not 1.0 < x < 2.9 and B(x, y, 5.0, 1.1) > -.25:
            pose(x, y, r.uniform(.14, .50))
    P, zr, T, s = route()
    for _ in range(330):                                                       # hump of the road
        i = int(len(P) * r.random() ** 1.6 * .62); x, y = P[i] + np.array((r.gauss(0, .16), r.gauss(0, .16)))
        if y < -7.6 and B(x, y, 7.0, 1.7) > -.15:
            g.plante(x, y, float(zr[i]) - .01, r.uniform(.08, .22), HERBE, a_(), 2, .06, 1.2)
    N = np.gradient(P, axis=0); N = np.stack([-N[:, 1], N[:, 0]], 1) / np.linalg.norm(N, axis=1)[:, None]
    for _ in range(1500):                                                      # both edges of the road: short, uneven, eating into it
        i = int(len(P) * r.random() ** 1.5 * .55); x, y = P[i] + N[i] * r.choice((-1, 1)) * r.gauss(1.62, .24)
        if y < -7.0 and _libre(x, y, .1) and B(x, y, 7.0, 1.7) > -.35:
            pose(x, y, r.uniform(.07, .26) if r.random() < .8 else r.uniform(.26, .5), HERBE, 1, r.uniform(1.0, 1.6))
    for _ in range(260):                                                       # foot of the walls of the mill and of the cut
        u = r.random(); x, y = r.choice(((-.75 - abs(r.gauss(0, .12)), MY * u), (MX + .75 + abs(r.gauss(0, .12)), MY * u), (MX * u, MY + .75 + abs(r.gauss(0, .15))), (-4 + 18 * u, 8.5 - abs(r.gauss(0, .15)))))
        pose(x, y, r.uniform(.16, .55))
    for _ in range(60000):
        d = 7 + 42 * r.random() ** 1.3; a = r.uniform(-PI, PI); x, y = 4.8 - math.sin(a) * d, -3 - math.cos(a) * d; u = r.random()
        if n >= 2600:
            break
        if _libre(x, y, .3) and loin_route(x, y) > 1.45 and B(x, y, 17.0, 3.3) > -.30 + .35 * r.random():
            n += 1; pose(x, y, r.uniform(.22, .62) if u < .94 else r.uniform(.8, 1.35), HERBE if u < .94 else FENOUIL, 2 if d < 20 else 1, r.uniform(1.0, 1.7))
    return [Piece("moulin_herbes", [g.objet("herbes")], son="", note="décor ; touffes d'herbe sèche et fenouil, cartes à deux faces ; ni collision ni Lumen")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
