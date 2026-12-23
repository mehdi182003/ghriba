"""Round timber, ropes, wrapped pottery, candles: what the rooms of the house have in common."""
from maconnerie import *

WOOD.update({"bois_fume", "cedre", "corde_alfa", "laine_filee", "laine_rouge"})


def bougie(h, r, graine, coulures=7):
    """Half-burnt candle standing in its own wax: crater, runs frozen on the side, charred wick."""
    rnd = random.Random(graine); C = [(rnd.uniform(0, 6.28), rnd.uniform(.25, .95), rnd.uniform(.0022, .0036)) for _ in range(coulures)]; pen = (rnd.uniform(-.06, .06), rnd.uniform(-.06, .06))
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); X, Y = x - pen[0] * z, y - pen[1] * z; q = np.sqrt(X * X + Y * Y); a = np.arctan2(Y, X); hr = h - .0045 * (.5 + .5 * np.cos(a - C[0][0])); d = np.maximum(q - r * (1 + .03 * np.sin(a * 3 + z * 60) - .05 * z / h), z - hr); d = -sunion(-d, np.sqrt(q * q + ((z - hr - .0035) * 1.15) ** 2) - r * .80, .0018)
        fl = r * (1.55 + .35 * np.sin(a * 2 + graine) + .18 * np.sin(a * 5)); d = sunion(d, np.maximum(np.sqrt((np.maximum(q - fl + .003, 0)) ** 2 + (z * 1.0) ** 2) - .0034, -z), .007)
        for t, l, e in C:
            cx, cy = math.cos(t) * r * 1.02, math.sin(t) * r * 1.02; zb = h * (1 - l) + .003; k = capsule(X, Y, z, (cx * .96, cy * .96, h - .005), (cx, cy, zb), e * .55, e); d = sunion(d, k, .0030)
        return np.maximum(d, -z)
    m = r * 2.4; o = [solide(f, (-m, -m, 0), (m, m, h + .002), .00075, "cire_use", 3200, "bougie")]; hx, hy = pen[0] * h, pen[1] * h
    o.append(tube([(hx, hy, h - .010), (hx + .0004, hy, h + .001), (hx + .0016, hy + .0005, h + .0060), (hx + .0040, hy + .0012, h + .0085)], [.0011, .0011, .0010, .0007], "meche", 6)); return o


def enrouler(o, z0, z1, k=1.0, dv=0.0):
    """Wraps a painted-pot texture once round: U by the angle, V by the height."""
    me = o.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        ref = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; a = math.atan2(v.y, v.x) if math.hypot(v.x, v.y) > 1e-5 else ref; a += 2 * PI * round((ref - a) / (2 * PI)); lay.data[li].uv = (a / (2 * PI) * k + .5, min(.999, max(.001, (v.z - z0) / (z1 - z0) + dv)))
    o["uv"] = 1; return o


def rondin(a, b, r0, r1=None, graine=1, mat="bois_fume", n=14, seg=10, coude=.6, noeuds=2, bouts=(True, True)):
    """A trunk as it grew: bends, taper, knots, sawn or axed ends. UV: V along the grain."""
    r1 = r1 if r1 is not None else r0 * .82; a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; x = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); y = t.cross(x); rnd = random.Random(graine * 7 + 1); K = [(rnd.uniform(.08, .92), rnd.uniform(0, 6.28), rnd.uniform(.10, .26)) for _ in range(noeuds)]; s = SIZE[mat]; V, F_, UV = [], [], []; du, dv = rnd.random(), rnd.random(); c0 = 2 * PI * r0 / s
    for i in range(n + 1):
        k = i / n; w = noise.noise_vector(Vector((k * L * .75, graine * 1.7, .3))) * r0 * coude + noise.noise_vector(Vector((k * L * 2.6, graine * 2.3, 5))) * r0 * coude * .22; w -= t * w.dot(t); c = a.lerp(b, k) + w * min(1, k * 5, (1 - k) * 5 + .15)
        for j in range(seg + 1):
            g = 2 * PI * (j % seg) / seg; r = (r0 + (r1 - r0) * k) * (1 + .10 * noise.noise(Vector((math.cos(g) * 1.1, math.sin(g) * 1.1 + graine, k * L * 1.4))) + .04 * noise.noise(Vector((math.cos(g) * 3, math.sin(g) * 3 + graine, k * L * 5))))
            for kt, kg, kh in K:
                d = ((k - kt) * L / (r0 * 1.5)) ** 2 + ((g - kg + PI) % (2 * PI) - PI) ** 2 / .30; r += r0 * kh * math.exp(-d)
            V.append(tuple(c + (x * math.cos(g) + y * math.sin(g)) * r)); UV.append((j / seg * c0 + du, k * L / s + dv))
    m = seg + 1; F_ = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(seg)]; uv = [[UV[k] for k in f] for f in F_]
    for e, bout in enumerate(bouts):
        if bout:
            base = 0 if e == 0 else n * m; c = sum((Vector(V[base + j]) for j in range(seg)), Vector()) / seg; k = len(V); V.append(tuple(c + t * (r0 * .04) * (1 if e else -1)))
            for j in range(seg):
                f = (base + (j + 1) % seg, base + j, k) if e == 0 else (base + j, base + (j + 1) % seg, k); F_.append(f); uv.append([((Vector(V[q]) - c).dot(x) / s * .6 + du, (Vector(V[q]) - c).dot(y) / s * .12 + dv) for q in f])
    o = maille("rondin", V, F_, [mat], [0] * len(F_), uv)
    if sum((p.center - (a + b) / 2).dot(p.normal) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return lisser(souder(o), 55)


def ligature(c, axe, R_, tours=4, r=.006, mat="corde_alfa", graine=1, croise=0.0, seg=9):
    """Turns of rope round a post at c, along axe. R_: radius, or (rx, ry) for an oval. croise: tilts the turns."""
    t = Vector(axe).normalized(); x = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); y = t.cross(x); rx, ry = R_ if isinstance(R_, tuple) else (R_, R_); rnd = random.Random(graine); n = int(tours * seg); P = []
    for i in range(n + 1):
        g = 2 * PI * i / seg; P.append(Vector(c) + (x * math.cos(g) * (rx + r * .8) + y * math.sin(g) * (ry + r * .8)) + t * ((i / n - .5) * tours * r * 1.9 + croise * math.sin(g) + rnd.uniform(-.1, .1) * r))
    q = P[-1]; P += [q + (P[-1] - P[-2]).normalized() * .02 - Vector((0, 0, .010)), q + (P[-1] - P[-2]).normalized() * .025 - Vector((0, 0, .05))]; return tube(P, r, mat, 5)
