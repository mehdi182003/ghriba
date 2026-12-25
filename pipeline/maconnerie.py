"""Walls, ceilings and floors: one mesh each, plaster that has come off in places, real masonry behind."""
from menuiserie import *
from mathutils.geometry import delaunay_2d_cdt


def dedans(p, poly):
    x, y = p; r = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            r = not r
    return r


def dist_poly(p, poly):
    q = np.array(poly); a, b = q, np.roll(q, -1, 0); ab = b - a; t = np.clip(((np.array(p) - a) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1); return float(np.hypot(*(a + ab * t[:, None] - np.array(p)).T).min())


def breche(cx, cy, rx, ry, graine, pas=.022, angles=1.0):
    """Ragged outline of a piece of plaster that fell: a few long breaks, each broken again at every scale, bays where a second flake followed the first. Counter-clockwise."""
    r = random.Random(graine); m = r.randint(8, 11); A = sorted((i + r.uniform(-.32, .32)) * 2 * PI / m for i in range(m)); S = [(cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)) for a in A for k in (r.uniform(.72, 1.08),)]
    for i in range(m):                                                         # no spike: a corner far outside its neighbours is brought back
        a, b, c = Vector(S[i - 1]), Vector(S[i]), Vector(S[(i + 1) % m]); S[i] = tuple(b.lerp((a + c) / 2, .45 * max(0, (a - b).normalized().dot((c - b).normalized()) + .55)))
    def casse(a, b, k, n):
        l = (b - a).length
        if l < pas * .62 or n > 9:
            return [a]
        t = (b - a) / l; w = Vector((-t.y, t.x)); c = a.lerp(b, r.uniform(.34, .66)) + w * l * max(-.27, min(.27, r.gauss(0, k))); return casse(a, c, k * .93, n + 1) + casse(c, b, k * .93, n + 1)
    def croise(P):
        n = len(P); s_ = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return any(s_(P[i], P[(i + 1) % n], P[j]) * s_(P[i], P[(i + 1) % n], P[(j + 1) % n]) <= 0 and s_(P[j], P[(j + 1) % n], P[i]) * s_(P[j], P[(j + 1) % n], P[(i + 1) % n]) <= 0 for i in range(n) for j in range(i + 2, n if i else n - 1))
    k = .135 * angles
    for essai in range(40):
        P = [tuple(q) for i in range(m) for q in casse(Vector(S[i]), Vector(S[(i + 1) % m]), k, 0)]
        if not croise(P):
            break
        k *= .94
    for _ in range(3):                                                         # plaster does not keep a needle
        Q = [Vector(p) for p in P]; P = [tuple(Q[i].lerp((Q[i - 1] + Q[(i + 1) % len(Q)]) / 2, .6) if (Q[i - 1] - Q[i]).normalized().dot((Q[(i + 1) % len(Q)] - Q[i]).normalized()) > .10 else Q[i]) for i in range(len(Q))]
    return P


def fissure(a, b, graine, w=.0024, pas=.026, courbe=.10):
    """A crack from a (wide end) to b (hairline): list of (point, half width)."""
    r = random.Random(graine); a, b = Vector(a), Vector(b); L = (b - a).length; n = max(4, int(L / pas)); t = (b - a) / L; m = Vector((-t.y, t.x)); d, e, out, c = 0, 0, [], r.uniform(-1, 1) * courbe
    for i in range(n + 1):
        k = i / n; e = e * .55 + r.gauss(0, 1) * pas * .16; d = d * .96 + e + r.uniform(-1, 1) * pas * .13; out.append((a.lerp(b, k) + m * (d * min(1, k * 6) * (1 if i < n else .3) + c * L * math.sin(PI * k) * .5) + t * r.uniform(-.3, .3) * pas * (0 < i < n), max(.00015, w * .5 * (1 - k) ** .7 * r.uniform(.6, 1.25))))
    return out


def retrait(P, d):
    """Moves a counter-clockwise outline inwards. d: one distance per point."""
    n = len(P); out = []
    for i in range(n):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); t = (c - a).normalized(); out.append(tuple(b + Vector((-t.y, t.x)) * d[i]))
    return out


def maille(nom, V, F, mats, idx, uv):
    """Mesh with several materials and one UV per corner; loose vertices dropped."""
    me = bpy.data.meshes.new(nom); util = sorted({i for f in F for i in f}); ren = {k: i for i, k in enumerate(util)}; me.from_pydata([V[i] for i in util], [], [[ren[i] for i in f] for f in F]); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    for m in mats:
        me.materials.append(material(m))
    lay = me.uv_layers.new(name="UVMap")
    for p, k, t in zip(me.polygons, idx, uv):
        p.material_index = k; p.use_smooth = True
        for li, q in zip(p.loop_indices, t):
            lay.data[li].uv = q
    o["mat"], o["room"], o["uv"] = mats[0], "", 1; return o


def paroi(nom, M, L, H, zones, breches=(), trous=(), ep=.2, graine=1, onde=.0035, pas=.24, fond="brique_creuse", du=0.0, epais=.016, fissures=(), contour=None, tranche="platre_casse"):
    """Plastered wall. Local frame: X along, Y up, Z into the room. zones: [(top, material, base of its texture, metres per repeat)] from the floor up.
    breches: outlines where the plaster is gone. trous: rectangles (x0, y0, x1, y1) cut right through. Returns the parts, in house space."""
    rnd = random.Random(graine); V, E = [], []; bruit_ = lambda x, y: noise.noise(Vector((x * 1.1 + graine * 3.7, y * 1.1, graine))) * onde + noise.noise(Vector((x * 3.3, y * 3.3 + graine, 4.0))) * onde * .35
    def ligne(P, ferme=True):
        k = len(V); V.extend(P); n = len(P); E.extend((k + i, k + (i + 1) % n) for i in range(n if ferme else n - 1))
    def coupe(a, b):
        n = max(1, int(math.dist(a, b) / pas)); return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    def rect(x0, y0, x1, y1):
        c = ((x0, y0), (x1, y0), (x1, y1), (x0, y1)); return [p for i in range(4) for p in coupe(c[i], c[(i + 1) % 4])]
    sols = [t for t in trous if t[1] <= 1e-6]; murs = [t for t in trous if t[1] > 1e-6]; tour_ = [p for i in range(len(contour)) for p in coupe(contour[i], contour[(i + 1) % len(contour)])] if contour else rect(0, 0, L, H); ligne(tour_)
    for t in trous:
        ligne(rect(*t))
    for b in breches:
        ligne(list(b))
    fentes = []                                                                 # cracks: two lips on the surface, one line at the bottom
    for f in fissures:
        pr_ = [(math.dist(p, f[0][0]), p, b) for b in breches for p in b]      # it starts right at the broken edge, and never runs into another one
        if pr_ and min(pr_)[0] < .22:
            _, p, b = min(pr_, key=lambda t: t[0]); c = Vector((sum(q[0] for q in b) / len(b), sum(q[1] for q in b) / len(b))); p = Vector(p); de = p + (p - c).normalized() * .0035 - f[0][0]; f = [(q + de * max(0, 1 - i / (len(f) * .6)) ** 1.5, w) for i, (q, w) in enumerate(f)]
        k = next((i for i, (q, w) in enumerate(f) if any(dedans(q, b) or dist_poly(q, b) < .003 for b in breches)), len(f)); f = f[:k] if k > 4 else f
        g_, d_ = [], []
        for i, (q, w) in enumerate(f):
            t = (f[min(i + 1, len(f) - 1)][0] - f[max(i - 1, 0)][0]).normalized(); m = Vector((-t.y, t.x)); g_.append(tuple(q + m * w)); d_.append(tuple(q - m * w))
        fentes.append((g_, [tuple(q) for q, _ in f], d_)); ligne(d_ + g_[::-1])
    for z in zones[:-1]:
        ligne(coupe((0, z[0]), (L, z[0])) + [(L, z[0])], False)
    contours = [rect(*t) for t in trous] + [list(b) for b in breches]
    for i in range(1, int(L / pas)):
        for j in range(1, int(H / pas)):
            p = (i * pas + rnd.uniform(-.3, .3) * pas, j * pas + rnd.uniform(-.3, .3) * pas)
            if (not contour or (dedans(p, tour_) and dist_poly(p, tour_) > .04)) and all(math.dist(p, q) > .030 for g_ in fentes for q in g_[1]) and p[0] < L - .03 and p[1] < H - .03 and all(dist_poly(p, c) > .05 for c in contours) and all(abs(p[1] - z[0]) > .04 for z in zones):
                V.append(p)
    Vo, _, Fo, *_ = delaunay_2d_cdt([Vector(p) for p in V], E, [], 0, 1e-5); Vo = [tuple(v) for v in Vo]; F_, idx, uv = [], [], []
    mats = [z[1] for z in zones]
    def zone(y):
        return next((i for i, z in enumerate(zones) if y < z[0]), len(zones) - 1)
    def tex(p, k):
        s = zones[k][3]; b = zones[k][2]; return ((p[0] + du * (k + 1)) / s, (p[1] - b) / s)
    for f in Fo:
        c = (sum(Vo[i][0] for i in f) / 3, sum(Vo[i][1] for i in f) / 3)
        if (contour and not dedans(c, tour_)) or any(t[0] < c[0] < t[2] and t[1] < c[1] < t[3] for t in trous) or any(dedans(c, b) for b in breches) or any(dedans(c, d_ + g_[::-1]) for g_, _, d_ in fentes):
            continue
        a, b, d = (Vo[i] for i in f); f = list(f) if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0 else list(f)[::-1]; k = zone(c[1]); F_.append(f); idx.append(k); uv.append([tex(Vo[i], k) for i in f])
    def bord(p):
        return min(1, max(0, dist_poly(p, tour_) if contour else min(p[0], L - p[0], p[1], H - p[1])) / .12) * min([1] + [dist_poly(p, c) / .10 for c in contours[:len(trous)]])
    pb = {(round(p[0], 5), round(p[1], 5)) for b in breches for p in b}
    P3 = [(x, y, bruit_(x, y) * bord((x, y)) + (.0010 + .0022 * (hash((round(x * 97), round(y * 89))) % 100) / 100 if (round(x, 5), round(y, 5)) in pb else 0)) for x, y in Vo]
    o = [maille(nom, P3, F_, mats, idx, uv)]
    z0 = {(round(a, 5), round(b, 5)): c for (a, b), (_, _, c) in zip(Vo, P3)}
    for g, b in enumerate(breches):                                            # broken edge, then the masonry behind
        n = len(b); r = random.Random(graine * 31 + g); w = [r.uniform(.4, 1.5) for _ in range(n)]; w = [(w[i - 1] + 2 * w[i] + w[(i + 1) % n]) / 4 for i in range(n)]; h0 = [z0.get((round(p[0], 5), round(p[1], 5)), 0) for p in b]
        A = [(*p, h) for p, h in zip(b, h0)]; B = [(*p, h - .0035) for p, h in zip(retrait(b, [.0016 * k for k in w]), h0)]; C = [(*p, -epais * .62) for p in retrait(b, [.0065 * k for k in w])]; D = [(*p, -epais - .015) for p in retrait(b, [.0085 * k + .002 for k in w])]
        q = make("bord", A + B + C + D, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], tranche, True); boxuv(q); o.append(q)
        if fond:
            o.append(brique_nue(b, epais, graine + g) if fond == "brique_creuse" else moellons_nus(b, epais, fond))
    for g_, c_, d_ in fentes:
        n = len(c_); hz = lambda p: z0.get((round(p[0], 5), round(p[1], 5)), 0); W = [(*p, hz(p)) for p in g_] + [(*p, hz(p) - .0050 - .0015 * math.sin(i * 2.1)) for i, p in enumerate(c_)] + [(*p, hz(p)) for p in d_]
        q = make("fente", W, [f for i in range(n - 1) for f in ((i, i + 1, n + i + 1, n + i)[::-1], (n + i, n + i + 1, 2 * n + i + 1, 2 * n + i)[::-1])], tranche); boxuv(q)
        if sum(f.normal.z for f in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(q)
    for t in murs:                                                             # reveals with a soft arris
        c = rect(*t)[::-1]; n = len(c); prof_ = (0, .0015, .006, min(.03, ep * .4), ep * .5, ep); av = (0, .0042, .0060, .0060, .0062, .0060); W, G = [], []; X = [Vector((p[0], p[1])) for p in c]
        cx, cy = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2; k = len(zones) - 1
        for d, a in zip(prof_, av):
            for p in c:                                                        # the rounded arris bites a little into the opening
                sx, sy = (p[0] - cx) / ((t[2] - t[0]) / 2), (p[1] - cy) / ((t[3] - t[1]) / 2); W.append((p[0] - math.copysign(a, sx) * (abs(sx) > .999), p[1] - math.copysign(a, sy) * (abs(sy) > .999), -d))
        m = len(prof_); G = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)]; q = make("tableau", W, G, zones[k][1], True); boxuv(q, zones[k][3]); o.append(q)
        if sum(f.normal.dot(Vector((cx, cy, 0)) - Vector((f.center.x, f.center.y, 0))) for f in q.data.polygons) < 0:
            q.data.flip_normals()
    if ep > .05:                                                               # back and edges, so that no light leaks through
        n = len(tour_); W, G = [tuple(p) for p in tour_], []; E2 = [(i, (i + 1) % n) for i in range(n)]
        for t in murs + sols:
            k = len(W); W += [(t[0], t[1]), (t[2], t[1]), (t[2], t[3]), (t[0], t[3])]; E2 += [(k + i, k + (i + 1) % 4) for i in range(4)]
        W2, _, T2, *_ = delaunay_2d_cdt([Vector(p) for p in W], E2, [], 0, 1e-5)
        for f in T2:
            c = (sum(W2[i][0] for i in f) / 3, sum(W2[i][1] for i in f) / 3)
            if (not contour or dedans(c, tour_)) and not any(t[0] < c[0] < t[2] and t[1] < c[1] < t[3] for t in murs + sols):
                a, b, d = (W2[i] for i in f); G.append(tuple(f)[::-1] if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0 else tuple(f))
        V2 = [(q[0], q[1], -ep) for q in W2]; k = len(V2); co = contour or [(0, 0), (L, 0), (L, H), (0, H)]; m = len(co); V2 += [(*q, 0) for q in co] + [(*q, -ep) for q in co]; G += [(k + i, k + m + i, k + m + (i + 1) % m, k + (i + 1) % m) for i in range(m)]
        q = make("dos", V2, G, tranche); boxuv(q); o.append(q)
    return poser(o, M=M)


def brique_nue(b, epais, graine, pas=.0165):
    """The bricks seen through a hole in the plaster, in step with the drawing of brique_creuse."""
    P = np.array(b); x0, y0 = P.min(0) - .02; x1, y1 = P.max(0) + .02; nx, ny = int((x1 - x0) / pas) + 1, int((y1 - y0) / pas) + 1; r = np.random.default_rng(graine); inc = r.uniform(-1, 1, (64, 64, 3)); V, F, UV = [], [], []; T = .84
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * pas, y0 + j * pas; v = (y / T % 1) * 4; k = int(v) % 4; u = (x / T % 1) * 3 + (k % 2) * .5; q = int(u); fu, fv = u % 1, v % 1; d = min(min(fu, 1 - fu) * .28, min(fv, 1 - fv) * .21); c = inc[(k + 4 * int(y // T)) % 64, (q + 3 * int(x // T)) % 64]
            V.append((x, y, -epais - .0030 - .0085 * (1 - min(1, max(0, (d - .003) / .009))) + c[0] * .0022 + (fu - .5) * c[1] * .003 + (fv - .5) * c[2] * .003 + .0012 * noise.noise(Vector((x * 30, y * 30, graine)))))
    proche = lambda p: dedans(p, b) or dist_poly(p, b) < .022
    for j in range(ny):
        for i in range(nx):
            if proche((x0 + (i + .5) * pas, y0 + (j + .5) * pas)):
                a = j * (nx + 1) + i; f = (a, a + 1, a + nx + 2, a + nx + 1); F.append(f); UV.append([(V[k][0] / T, V[k][1] / T) for k in f])
    return maille("briques", V, F, ["brique_creuse"], [0] * len(F), UV)


def plinthe(M, x0, x1, mat="granito_salon", h=.075, ep=.009, long=.40, graine=1, saute=()):
    """Skirting of cut terrazzo tiles, in the frame of paroi()."""
    o = []; r = random.Random(graine); x = x0; i = 0
    while x < x1 - .01:
        l = min(long, x1 - x)
        if i not in saute and l > .02:
            a, z = r.uniform(-.0012, .0012), r.uniform(0, .0006); q = box((l - .0022, h, ep), (x + l / 2, h / 2 + a * .5, ep / 2 - .001 + z), mat, (0, 0, a * 2), .0016, 1); c = r.choice((0, 1, 2, 3, 4, 5, 6)); me = q.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
            for p in me.polygons:
                for li in p.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co; s = (v.x - x) / long; t = (v.y / long + .12) if abs(p.normal.y) < .8 else (h + v.z) / long + .12; lay.data[li].uv = ((c % 4 + .02 + min(max(s, 0), 1) * .96) / 4, (c // 4 + min(max(t, .02), .98)) / 4)
            q["uv"] = 1; o.append(q)
        x += l; i += 1
    return poser(o, M=M)


def carreau(poly, cell, tour_, z, incl, X, Y, T=.40, mat="granito_salon", ch=.0016, dessous=0.0):
    """One floor tile (or a piece of one). poly: outline in tile units 0..1, counter-clockwise. cell: which of the sixteen drawings. incl: slopes."""
    n = len(poly); cx, cy = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n; h = lambda x, y: z + (x - .5) * T * incl[0] + (y - .5) * T * incl[1]; k = ch / T
    ins = []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n]); u, w = (b - a).normalized(), (c - b).normalized(); m = Vector((-u.y - w.y, u.x + w.x)); m = m / max(.35, m.length_squared / 2); ins.append(tuple(b + m * k))
    V = [(X + x * T, Y + y * T, h(x, y)) for x, y in ins] + [(X + x * T, Y + y * T, h(x, y) - ch) for x, y in poly]; F = [tuple(range(n))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    if dessous:
        V += [(X + x * T, Y + y * T, h(x, y) - dessous) for x, y in poly]; F += [(n + i, 2 * n + i, 2 * n + (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [tuple(range(2 * n, 3 * n))[::-1]]
    Q = list(ins) + list(poly) + (list(poly) if dessous else []); c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[tour_ % 4]
    def uv(p):
        x, y = p[0] - .5, p[1] - .5; return ((cell % 4 + .5 + (x * c - y * s) * .999) / 4, (cell // 4 + .5 + (x * s + y * c) * .999) / 4)
    idx = [0] * (n + 1) + ([1] * (n + 1) if dessous else []); o = maille("carreau", V, F, [mat] + (["platre_casse"] if dessous else []), idx, [[uv(Q[i]) for i in f] if m == 0 else [(V[i][0] / .5 + V[i][1] / .5, V[i][2] / .5) if len(f) == 4 and f != F[-1] else (V[i][0] / .5, V[i][1] / .5) for i in f] for f, m in zip(F, idx)])
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def gravat(taille, graine, mat="platre_casse", plat=.45, tris=160):
    """A lump of fallen plaster: broken faces, one flat side."""
    r = random.Random(graine); N_ = [Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * .7)).normalized() for _ in range(9)] + [Vector((0, 0, 1)), Vector((0, 0, -1))]; D = [r.uniform(.55, 1.0) for _ in range(9)] + [plat, plat]; T = (taille, taille * r.uniform(.6, .95), taille)
    def f(x, y, z):
        d = None
        for a, b in zip(N_, D):
            e = x / T[0] * a.x + y / T[1] * a.y + z / T[2] * a.z - b; d = e if d is None else np.maximum(d, e)
        return d * taille * .8 + .06 * taille * bruit(x + graine * taille, y, z, 2.2 / taille)
    m = taille * 1.5; return solide(f, (-m, -m, -m), (m, m, m), taille * .16, mat, tris, "gravat")


# ------------------------------------------------------------------ stone and earth, modelled from the heights drawn with the textures
_RELIEFS = {}


def relief(nom, x, y):
    """Height in metres of a texture at (x, y) metres, the drawing repeating every SIZE[nom]."""
    if nom not in _RELIEFS:
        p = os.path.join(ROOT, "build", "relief_%s.npy" % nom)
        if not os.path.exists(p):
            import textures_maison; getattr(textures_maison, nom)()
        _RELIEFS[nom] = np.load(p)
    h = _RELIEFS[nom]; n = h.shape[0]; s = SIZE[nom]; u, v = np.asarray(x) / s % 1 * n - .5, (1 - np.asarray(y) / s % 1) * n - .5; i, j = np.floor(v).astype(int), np.floor(u).astype(int); a, b = v - i, u - j; g = lambda k, l: h[k % n, l % n]
    return (g(i, j) * (1 - b) + g(i, j + 1) * b) * (1 - a) + (g(i + 1, j) * (1 - b) + g(i + 1, j + 1) * b) * a


def moellons_nus(b, epais, mat="moellons", pas=.024):
    """The rubble seen through a hole in the plaster."""
    P = np.array(b); (x0, y0), (x1, y1) = P.min(0) - .03, P.max(0) + .03; X, Y = np.arange(x0, x1 + pas, pas), np.arange(y0, y1 + pas, pas); gx, gy = np.meshgrid(X, Y); Z = relief(mat, gx, gy) - .013 - epais; n = len(X); V = np.stack([gx, gy, Z], -1).reshape(-1, 3); T = SIZE[mat]; F, UV = [], []
    for j in range(len(Y) - 1):
        for i in range(n - 1):
            c = ((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2)
            if dedans(c, b) or dist_poly(c, b) < pas * 1.3:
                a = j * n + i; f = (a, a + 1, a + n + 1, a + n); F.append(f); UV.append([(V[k][0] / T, V[k][1] / T) for k in f])
    o = maille("moellons", V.tolist(), F, [mat], [0] * len(F), UV); s = (x1 - x0) * (y1 - y0); return affiner(o, int(s * 950)) if s > .8 else o


def pan(x0, x1, y0, y1, graine, bord="gauche", pas=.045):
    """Outline of a whole stretch of wall that never got plastered: one ragged upright edge, the others straight. Counter-clockwise."""
    r = random.Random(graine); n = int((y1 - y0) / pas); d, L = 0, []
    for i in range(n + 1):
        d = d * .82 + r.uniform(-1, 1) * .030; L.append((d + .05 * math.sin(i * pas * 2.3 + graine), y0 + (y1 - y0) * i / n))
    g = [(x0 + a, y) for a, y in L] if bord == "gauche" else [(x0, y) for _, y in L]; h = [(x1 + a, y) for a, y in L] if bord == "droite" else [(x1, y) for _, y in L]; m = max(3, int((x1 - x0) / .15)); t = lambda y, a, b: [(a + (b - a) * i / m, y) for i in range(1, m)]
    return h + t(y1, h[-1][0], g[-1][0]) + g[::-1] + t(y0, g[0][0], h[0][0])


def mur_nu(nom, M, contour, ep, tris, mat="moellons", bosse=.035, graine=1, pas=.035, trous=()):
    """Bare rubble wall, bulging with age. Local frame as paroi: X along, Y up, Z into the room."""
    P = np.array(contour); (x0, y0), (x1, y1) = P.min(0), P.max(0); T = SIZE[mat]; X, Y = lignes(x0, x1, pas, [v for t in trous for v in (t[0], t[2])]), lignes(y0, y1, pas, [v for t in trous for v in (t[1], t[3])])
    f = lambda x, y: relief(mat, x, y) - .015 + np.vectorize(lambda a, b: noise.noise(Vector((a * .8 + graine, b * .8, graine))) * bosse + noise.noise(Vector((a * 2.4, b * 2.4 + graine, 3))) * bosse * .35)(x, y)
    g = lambda x, y: (dedans((x, y), contour) or dist_poly((x, y), contour) < pas) and not any(t[0] < x < t[2] and t[1] < y < t[3] for t in trous)
    o = [nappe(nom, f, X, Y, mat, g, tris)]; n = len(contour); V = [(*q, -.10) for q in contour] + [(*q, -ep) for q in contour]; q = make("dos", V, [tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat); boxuv(q); o.append(q); return poser(o, M=M)


def nappe(nom, f, X, Y, mat, garde=None, tris=None, uvs=None):
    """Height field z = f(x, y) (arrays) over the lines X and Y. garde(x, y): keeps a cell or not. Thinned without losing its shading."""
    X, Y = np.asarray(X, float), np.asarray(Y, float); gx, gy = np.meshgrid(X, Y); Z = f(gx, gy); n = len(X); V = np.stack([gx, gy, Z], -1).reshape(-1, 3); T = uvs or SIZE.get(mat, 1.0); F = []; UV = []
    for j in range(len(Y) - 1):
        for i in range(n - 1):
            if garde and not garde((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2):
                continue
            a = j * n + i; q = (a, a + 1, a + n + 1, a + n); F.append(q); UV.append([(V[k][0] / T, V[k][1] / T) for k in q])
    o = maille(nom, V.tolist(), F, [mat], [0] * len(F), UV); return affiner(o, tris) if tris else o


def deplier(o, u, v, mat, tours=80):
    """Lays a whole rock face flat without a single seam (as rigid as possible): starts from its picture along u and v, then lets every triangle go back to its true shape. For faces seen from one side, holes and overhangs included."""
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import splu
    me = o.data; me.calc_loop_triangles(); t = np.array([q.vertices[:] for q in me.loop_triangles]); P = np.array([c.co[:] for c in me.vertices], float); n = len(P); U = np.stack([P @ np.asarray(u, float), P @ np.asarray(v, float)], 1); a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; l = np.maximum(np.linalg.norm(b - a, axis=1), 1e-6); e = (b - a) / l[:, None]; N = np.cross(b - a, c - a); A = np.maximum(np.linalg.norm(N, axis=1), 1e-10); f = np.cross(N / A[:, None], e)
    X = np.zeros((len(t), 3, 2)); X[:, 1, 0] = l; X[:, 2, 0] = np.einsum("ij,ij->i", c - a, e); X[:, 2, 1] = np.einsum("ij,ij->i", c - a, f); I, J, W, D = [], [], [], []
    for i in range(3):                                                          # edge i, j facing corner k
        j, k = (i + 1) % 3, (i + 2) % 3; p, q = X[:, i] - X[:, k], X[:, j] - X[:, k]; w = np.clip((p * q).sum(1) / A, .02, 12) / 2; I.append(t[:, i]); J.append(t[:, j]); W.append(w); D.append(X[:, i] - X[:, j])
    I, J, W, D = np.concatenate(I), np.concatenate(J), np.concatenate(W), np.concatenate(D); k = np.tile(np.arange(len(t)), 3); L = coo_matrix((np.concatenate([W, W, -W, -W]), (np.concatenate([I, J, I, J]), np.concatenate([I, J, J, I]))), shape=(n, n)).tocsc(); r = 1e-4; S = splu((L + diags(np.full(n, r))).tocsc()); U0 = U.copy()
    for _ in range(tours):
        M = np.zeros((len(t), 2, 2)); np.add.at(M, k, W[:, None, None] * (U[I] - U[J])[:, :, None] * D[:, None, :]); th = np.arctan2(M[:, 1, 0] - M[:, 0, 1], M[:, 0, 0] + M[:, 1, 1]); co, si = np.cos(th)[k], np.sin(th)[k]; R = np.stack([co * D[:, 0] - si * D[:, 1], si * D[:, 0] + co * D[:, 1]], 1) * W[:, None]; B = r * U0; np.add.at(B, I, R); np.add.at(B, J, -R); U = S.solve(B)
    uv = U[t]; e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; g = (e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / A; q = np.quantile(g, (.02, .5, .98)); print("   deplie %-20s surface de texture par rapport a la vraie : %.2f, %.2f, %.2f (2 %%, moitie, 98 %%) ; retournes %.2f %%" % (o.name, *q, 100 * A[g < 0].sum() / A.sum()), flush=True)
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); lay = me.uv_layers.active or me.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", (U[vi] / SIZE.get(mat, 1.0)).astype(np.float32).ravel()); o["uv"] = 1; return o


def affiner(o, tris):
    """Thins a dense mesh, then gives it back the shading of the dense one."""
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n <= tris:
        return o
    src = o.copy(); src.data = o.data.copy(); bpy.context.scene.collection.objects.link(src); m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; m.use_collapse_triangulate = True; apply(o)
    m = o.modifiers.new("n", "DATA_TRANSFER"); m.object = src; m.use_loop_data = True; m.data_types_loops = {"CUSTOM_NORMAL"}; m.loop_mapping = "POLYINTERP_NEAREST"; apply(o); bpy.data.objects.remove(src); return o


def lignes(a, b, pas, passe=()):
    """Regular lines from a to b, going exactly through the values of passe."""
    P = sorted({a, b, *passe}); out = []
    for u, v in zip(P, P[1:]):
        n = max(1, round((v - u) / pas)); out += [u + (v - u) * i / n for i in range(n)]
    return out + [b]
