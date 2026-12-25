"""Round timber, ropes, wrapped pottery, candles: what the rooms of the house have in common."""
from maconnerie import *

WOOD.update({"bois_fume", "cedre", "corde_alfa", "laine_filee", "laine_rouge"})


def bougie(h, r, graine, coulures=7, flaque=1.0):
    """Half-burnt candle standing in its own wax: lip eaten on the draughty side, thin runs that wander, swell and freeze in a drop, others over them, a puddle in lobes, charred wick."""
    rnd = random.Random(graine); pen = (rnd.uniform(-.05, .05), rnd.uniform(-.05, .05)); vent = rnd.uniform(0, 6.28); C = []
    for k in range(coulures * 2):                                             # runs: most of them on the side of the draught
        a = vent + rnd.gauss(0, .95) if k % 3 else rnd.uniform(0, 6.28); long = rnd.choice([rnd.uniform(.12, .4), rnd.uniform(.35, .8), 1.06 if flaque > .5 else .9]); e = rnd.uniform(.0011, .0021) * (r / .0125) ** .5; n = 9; p = [(a, h - .0008 - rnd.uniform(0, .003))]
        for i in range(1, n):
            p.append((p[-1][0] + rnd.gauss(0, .07), h - (h * long) * (i / (n - 1)) ** 1.05))
        C.append((p, e, long))
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); X, Y = x - pen[0] * z, y - pen[1] * z; q = np.sqrt(X * X + Y * Y); a = np.arctan2(Y, X); hr = h - .0058 * (.5 + .5 * np.cos(a - vent)) ** 2 - .0010 * np.sin(a * 3 + graine) - .0006 * np.sin(a * 7 + 2 * graine)
        d = np.maximum(q - r * (1 + .018 * np.sin(a * 2 + z * 40) + .012 * np.sin(z * 160 + a) - .06 * np.clip(z / h, 0, 1) ** 3), z - hr); d = scut(d, np.sqrt((q * .92) ** 2 + ((z - h - .0010) * 1.5) ** 2) - r * .82, .0016)                          # bowl of clear wax round the wick
        fl = r * (1 + flaque * (.62 + .30 * np.sin(a * 2 + graine) + .22 * np.sin(a * 3 + 2.1 * graine) + .10 * np.sin(a * 7 + graine))); d = sunion(d, np.sqrt(np.maximum(q - fl + .0022, 0) ** 2 + z * z) - .0024 - .0016 * np.clip(1 - q / fl, 0, 1), .0040)
        for p, e, long in C:
            for (a0, z0), (a1, z1), t in zip(p, p[1:], np.linspace(0, 1, len(p) - 1)):
                rr = r * (1.0 + .02 * t); g = e * (.62 + .30 * t + (.75 if t == 1 and long < 1 else 0)); k = capsule(X, Y, z, (math.cos(a0) * rr, math.sin(a0) * rr, max(z0, .0015)), (math.cos(a1) * rr, math.sin(a1) * rr, max(z1, .0015)), e * (.62 + .30 * max(t - .13, 0)), g); d = sunion(d, k, .0011)
            if long > 1:                                                       # it reached the table and spread
                a1 = p[-1][0]; d = sunion(d, np.sqrt(np.maximum(np.hypot(X - math.cos(a1) * r * 1.45, Y - math.sin(a1) * r * 1.45) - r * .42, 0) ** 2 + z * z) - .0024, .0020)
        return np.maximum(d, -z)
    m = r * 2.6; o = [lisser(solide(f, (-m, -m, 0), (m, m, h + .002), .00055, "cire_use", 5600, "bougie"), 42)]; hx, hy = pen[0] * h, pen[1] * h; w = rnd.uniform(0, 6.28)
    o.append(tube(spline([(hx, hy, h - .008), (hx + .0002, hy, h - .001), (hx + .0008 * math.cos(w), hy + .0008 * math.sin(w), h + .0040), (hx + .0026 * math.cos(w), hy + .0026 * math.sin(w), h + .0072), (hx + .0048 * math.cos(w), hy + .0048 * math.sin(w), h + .0074)], 4), .00095, "meche", 7)); return o


def enrouler(o, z0, z1, k=1.0, dv=0.0):
    """Wraps a painted-pot texture once round: U by the angle, V by the height."""
    me = o.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        ref = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; a = math.atan2(v.y, v.x) if math.hypot(v.x, v.y) > 1e-5 else ref; a += 2 * PI * round((ref - a) / (2 * PI)); lay.data[li].uv = (a / (2 * PI) * k + .5, min(.999, max(.001, (v.z - z0) / (z1 - z0) + dv)))
    o["uv"] = 1; return o


def perche(a, b, r0, r1=None, graine=1, ecorce="ecorce_ancienne", nu="bois_gris", coude=1.6, noeuds=5, moignons=3, pas=.045, seg=18, pele=.17, bouts=(True, True)):
    """A branch cut with an axe and put up as it was: crooked, knotty, bark gone in long strips, stubs of side branches, ends hewn at a slant. V along the grain."""
    from maconnerie import maille
    r1 = r1 if r1 is not None else r0 * .8; a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; x = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); y = t.cross(x); g = random.Random(graine * 13 + 5); n = max(6, int(L / pas)); s1, s2, sc = SIZE[ecorce], SIZE[nu], SIZE["bois_coupe"]; du, dv = g.random(), g.random(); K = [(g.uniform(.06, .94) * L, g.uniform(0, 6.28), g.uniform(.12, .34), g.uniform(.6, 1.3)) for _ in range(noeuds)]; V, E_, R_ = [], [], []; N_ = lambda *q: noise.noise(Vector(q)); rm = (r0 + r1) / 2
    axe = lambda k: a.lerp(b, k) + (lambda w: (w - t * w.dot(t)) * min(1, k * 6 + .1, (1 - k) * 6 + .1))((noise.noise_vector(Vector((k * L * .55, graine * 1.7, .3))) * 1.3 + noise.noise_vector(Vector((k * L * 1.9, graine * 2.3, 5))) * .45 + noise.noise_vector(Vector((k * L * 5.5, graine, 9))) * .10) * rm * coude)
    C = [axe(i / n) for i in range(n + 1)]; T = [(C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized() for i in range(n + 1)]; bi = [(g.uniform(-.45, .45), g.uniform(-.45, .45)) for _ in range(2)]
    def rayon(k, th):
        l = k * L; c, s_ = math.cos(th), math.sin(th); r = (r0 + (r1 - r0) * k) * (1 + .13 * N_(c * .9, s_ * .9 + graine, l * 1.1) + .07 * N_(c * 1.8, s_ * 1.8 + graine * 3, l * 3.1)); bump = 0
        for kl, kg, kh, kw in K:
            bump += kh * math.exp(-((l - kl) / (r0 * 1.25 * kw)) ** 2 - ((th - kg + PI) % (2 * PI) - PI) ** 2 / .38)
        q = N_(c * 1.5 + 7, s_ * 1.5 + graine, l * .9) + .45 * N_(c * 4, s_ * 4 + graine, l * 3.5) + .35 * bump; p = min(1.0, max(0.0, (q - (.42 - pele)) / .10)); return r * (1 + bump) + (.0032 * (1 - p) + .0022 * (1 - p) * N_(c * 6, s_ * 6 + graine, l * 7)) * min(1, r0 / .03), p
    for i in range(n + 1):
        k = i / n; xx = (x - T[i] * x.dot(T[i])).normalized(); yy = T[i].cross(xx)
        for j in range(seg):
            th = 2 * PI * j / seg; r, p = rayon(k, th); d = xx * math.cos(th) + yy * math.sin(th); q = C[i] + d * r
            for e, (u, v) in ((0, bi[0]), (n, bi[1])):
                if i == e:
                    q += T[i] * (d.dot(xx) * u + d.dot(yy) * v) * r
            V.append(tuple(q)); R_.append(r); E_.append(p)
    F_, uv, idx = [], [], []; c1, c2 = max(1, round(2 * PI * rm / s1 * 1.0)) if 2 * PI * rm > s1 * .6 else 2 * PI * rm / s1, 2 * PI * rm / s2
    for i in range(n):
        for j in range(seg):
            j2 = (j + 1) % seg; f = (i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j); m = sum(E_[q] for q in f) > 2; F_.append(f); idx.append(int(m)); cc, ss_ = (c2, s2) if m else (c1, s1); uv.append([(u / seg * cc + du, v / n * L / ss_ + dv) for u, v in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))])
    for e, bout in enumerate(bouts):
        if bout:
            base = 0 if e == 0 else n * seg; c = sum((Vector(V[base + j]) for j in range(seg)), Vector()) / seg; k = len(V); V.append(tuple(c + T[0 if e == 0 else n] * (r0 * .05) * (1 if e else -1))); R = max((Vector(V[base + j]) - c).length for j in range(seg))
            for j in range(seg):
                f = (base + (j + 1) % seg, base + j, k) if e == 0 else (base + j, base + (j + 1) % seg, k); F_.append(f); idx.append(2); uv.append([(.5 + (Vector(V[q]) - c).dot(x) / R * .36, .5 + (Vector(V[q]) - c).dot(y) / R * .36) if q != k else (.5, .5) for q in f])
    o = maille("perche", V, F_, [ecorce, nu, "bois_coupe"], idx, uv); out = [o]
    for _ in range(moignons):                                                  # what is left of the side branches
        k = g.uniform(.10, .90); th = g.uniform(0, 6.28); i = int(k * n); d = (x * math.cos(th) + y * math.sin(th)); r = R_[i * seg]; l = r * g.uniform(1.1, 2.4); q = C[i] + d * r * .35; rr = r * g.uniform(.24, .42); out.append(perche(q, q + (d + t * g.uniform(.25, .9)).normalized() * (l + r * .65), rr * 1.3, rr, graine * 31 + _, ecorce, nu, .3, 0, 0, max(.012, l / 5), 9, pele, (False, True))[0])
    return out


def rondin(a, b, r0, r1=None, graine=1, mat="bois_fume", n=14, seg=10, coude=.6, noeuds=2, bouts=(True, True), coupe=None):
    """A trunk as it grew: bends, taper, knots, sawn or axed ends. UV: V along the grain. coupe: material of a sawn upper end, one disc to the sheet, its edge knocked off."""
    r1 = r1 if r1 is not None else r0 * .82; a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; x = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); y = t.cross(x); rnd = random.Random(graine * 7 + 1); K = [(rnd.uniform(.08, .92), rnd.uniform(0, 6.28), rnd.uniform(.10, .26)) for _ in range(noeuds)]; s = SIZE[mat]; V, F_, UV = [], [], []; du, dv = rnd.random(), rnd.random(); c0 = 2 * PI * r0 / s
    for i in range(n + 1):
        k = i / n; w = noise.noise_vector(Vector((k * L * .75, graine * 1.7, .3))) * r0 * coude + noise.noise_vector(Vector((k * L * 2.6, graine * 2.3, 5))) * r0 * coude * .22; w -= t * w.dot(t); c = a.lerp(b, k) + w * min(1, k * 5, (1 - k) * 5 + .15)
        for j in range(seg + 1):
            g = 2 * PI * (j % seg) / seg; r = (r0 + (r1 - r0) * k) * (1 + .10 * noise.noise(Vector((math.cos(g) * 1.1, math.sin(g) * 1.1 + graine, k * L * 1.4))) + .04 * noise.noise(Vector((math.cos(g) * 3, math.sin(g) * 3 + graine, k * L * 5))))
            for kt, kg, kh in K:
                d = ((k - kt) * L / (r0 * 1.5)) ** 2 + ((g - kg + PI) % (2 * PI) - PI) ** 2 / .30; r += r0 * kh * math.exp(-d)
            V.append(tuple(c + (x * math.cos(g) + y * math.sin(g)) * r)); UV.append((j / seg * c0 + du, k * L / s + dv))
    m = seg + 1; F_ = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(seg)]; uv = [[UV[k] for k in f] for f in F_]
    IM = []
    if coupe:
        bouts = (bouts[0], False); base = n * m; c = sum((Vector(V[base + j]) for j in range(seg)), Vector()) / seg; R = max((Vector(V[base + j]) - c).length for j in range(seg)); pr = base; IM = [0] * len(F_); an = rnd.random() * 6.28; ca, sa = math.cos(an) * .475 / R, math.sin(an) * .475 / R
        def disc(q):
            d = Vector(q) - c; return (.5 + d.dot(x) * ca - d.dot(y) * sa, .5 + d.dot(x) * sa + d.dot(y) * ca)
        for k_, (ret, mont, im) in enumerate(((.035, .045, 0), (.13, .085, 0), (.55, .100, 1))):                      # worn edge, then the sawn face
            k = len(V); us = [1 + .5 * noise.noise(Vector((math.cos(2 * PI * j / seg) * 1.7, math.sin(2 * PI * j / seg) * 1.7, graine + k_))) * (k_ < 2) for j in range(seg)]; V += [tuple(c + (Vector(V[base + j % seg]) - c) * (1 - ret * us[j % seg]) + t * r1 * mont) for j in range(seg + 1)]
            for j in range(seg):
                F_.append((pr + j, pr + j + 1, k + j + 1, k + j)); IM.append(im); hv = [UV[base][1] + (k_ + e) * r1 * .06 / s for e in (0, 0, 1, 1)]; uv.append([disc(V[q]) for q in F_[-1]] if im else [(UV[base + jj][0], h) for jj, h in zip((j, j + 1, j + 1, j), hv)])
            pr = k
        k = len(V); V.append(tuple(c + t * r1 * .095))
        for j in range(seg):
            F_.append((pr + j, pr + j + 1, k)); IM.append(1); uv.append([disc(V[q]) for q in F_[-1]])
    for e, bout in enumerate(bouts):
        if bout:
            base = 0 if e == 0 else n * m; c = sum((Vector(V[base + j]) for j in range(seg)), Vector()) / seg; k = len(V); V.append(tuple(c + t * (r0 * .04) * (1 if e else -1)))
            for j in range(seg):
                f = (base + (j + 1) % seg, base + j, k) if e == 0 else (base + j, base + (j + 1) % seg, k); F_.append(f); uv.append([((Vector(V[q]) - c).dot(x) / s * .6 + du, (Vector(V[q]) - c).dot(y) / s * .12 + dv) for q in f])
    o = maille("rondin", V, F_, [mat] + ([coupe] if coupe else []), IM + [0] * (len(F_) - len(IM)), uv)
    if sum((p.center - (a + b) / 2).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return lisser(souder(o), 55)


def ligature(c, axe, R_, tours=4, r=.006, mat="corde_alfa", graine=1, croise=0.0, seg=9):
    """Turns of rope round a post at c, along axe. R_: radius, or (rx, ry) for an oval. croise: tilts the turns."""
    t = Vector(axe).normalized(); x = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); y = t.cross(x); rx, ry = R_ if isinstance(R_, tuple) else (R_, R_); rnd = random.Random(graine); n = int(tours * seg); P = []
    for i in range(n + 1):
        g = 2 * PI * i / seg; P.append(Vector(c) + (x * math.cos(g) * (rx + r * .8) + y * math.sin(g) * (ry + r * .8)) + t * ((i / n - .5) * tours * r * 1.9 + croise * math.sin(g) + rnd.uniform(-.1, .1) * r))
    q = P[-1]; P += [q + (P[-1] - P[-2]).normalized() * .02 - Vector((0, 0, .010)), q + (P[-1] - P[-2]).normalized() * .025 - Vector((0, 0, .05))]; return tube(P, r, mat, 5)
