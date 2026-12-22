"""Teryel, the ogress: sculpted with signed distance fields, dressed, haired, rigged and animated.

She faces -Y in Blender (+Z in Godot). Feet of the dress at z = 0, about 2.05 m tall with her stoop.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
from noise import spectral

V3 = lambda *a: np.array(a, np.float32)
HEAD = V3(0, -.165, 1.845)           # head centre
rng = np.random.default_rng(12)

# rest skeleton: name -> (head, tail, parent)
BONES = dict(
    root=((0, 0, 0), (0, 0, .3), None), hips=((0, .03, 1.02), (0, .05, 1.20), "root"), spine=((0, .05, 1.20), (0, .045, 1.45), "hips"),
    chest=((0, .045, 1.45), (0, -.03, 1.66), "spine"), neck=((0, -.03, 1.66), (0, -.115, 1.775), "chest"), head=((0, -.115, 1.775), (0, -.165, 1.97), "neck"))
ARM = {}
for s, n in ((1, "L"), (-1, "R")):
    sh, el, wr = V3(s * .185, .0, 1.59), V3(s * .305, .035, 1.175), V3(s * .335, -.135, .795)
    BONES["clav" + n] = ((s * .03, .0, 1.62), tuple(sh), "chest")
    BONES["arm" + n] = (tuple(sh), tuple(el), "clav" + n)
    BONES["fore" + n] = (tuple(el), tuple(wr), "arm" + n)
    pal = wr + V3(-s * .012, -.035, -.105)
    BONES["hand" + n] = (tuple(wr), tuple(pal), "fore" + n)
    ARM[n] = (sh, el, wr, pal)
    for i in range(4):                               # long fingers, one joint too many
        ox = (i - 1.5) * .023
        a = pal + V3(s * .004, ox * 1.15 + .004, .012 - abs(i - 1.2) * .006)
        L = (.062, .072, .068, .052)[i]
        b = a + V3(-s * .008, -.010 + ox * .35, -L)
        c = b + V3(-s * .016, -.012 + ox * .15, -L * .80)
        d = c + V3(-s * .022, -.006, -L * .72)
        for k, (p, q) in enumerate(((a, b), (b, c), (c, d))):
            BONES["f%d%d%s" % (i, k, n)] = (tuple(p), tuple(q), "hand" + n if k == 0 else "f%d%d%s" % (i, k - 1, n))
    a = wr + V3(-s * .004, -.036, -.030)
    b = a + V3(-s * .020, -.040, -.040); c = b + V3(-s * .012, -.020, -.048)
    BONES["t0" + n] = (tuple(a), tuple(b), "hand" + n); BONES["t1" + n] = (tuple(b), tuple(c), "t0" + n)


# ---------------------------------------------------------------- distance fields
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def capsule(P, a, b, r0, r1=None):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    r1 = r0 if r1 is None else r1
    d = b - a
    t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)


def ell(P, c, r):
    q = (P - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k = np.linalg.norm(q, axis=-1)
    return (k - 1) * min(r)


def mesh_sdf(f, lo, hi, step, name, mat):
    ax = [np.arange(a, b, step, dtype=np.float32) for a, b in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v, fc, _, _ = marching_cubes(f(P), 0, spacing=(step,) * 3)
    v += np.array(lo)
    return v.astype(np.float32), fc[:, ::-1]


VOL = None


def n3(P, freq, seed=0):
    """Smooth 3D noise sampled from a wrapped random volume, in [-1, 1]."""
    global VOL
    if VOL is None:
        VOL = np.random.default_rng(1).uniform(-1, 1, (48, 48, 48)).astype(np.float32)
    q = (P * freq + seed * 7.31).reshape(-1, 3).T
    return map_coordinates(VOL, q, order=3 if q.shape[1] < 3e6 else 1, mode="grid-wrap").reshape(P.shape[:-1]) * 1.3


def lip(t):
    x, z = math.cos(t), math.sin(t)
    return V3(.0245 * x, -.092 + .012 * abs(x) ** 2 + .010 * max(0, -z), -.094 + .039 * z)


def head_sdf(W):
    P = W - HEAD
    X = P.copy(); X[..., 0] = np.abs(P[..., 0])       # symmetric parts
    d = ell(P, (0, .018, .055), (.074, .094, .084))
    d = smin(d, ell(P, (0, -.030, -.010), (.056, .062, .088)), .03)
    d = smin(d, capsule(X, (.054, .008, -.040), (.024, -.052, -.150), .014, .012), .022)
    d = smin(d, ell(P, (0, -.056, -.152), (.028, .022, .020)), .020)
    d = smin(d, capsule(X, (.044, -.066, -.018), (.064, .002, .002), .0125, .011), .014)       # cheekbone
    d = smin(d, capsule(X, (.006, -.088, .026), (.052, -.066, .034), .0095, .010), .014)       # brow
    d = smax(d, -ell(X, (.031, -.100, .006), (.0215, .034, .0175)), .012)                      # socket
    d = smax(d, -ell(X, (.068, -.050, -.062), (.018, .034, .034)), .022)                       # sunken cheek
    d = smax(d, -ell(X, (.074, -.030, .050), (.014, .036, .030)), .020)                        # temple
    nose = smin(capsule(P, (0, -.086, .020), (0, -.112, -.022), .0065, .0085), ell(P, (0, -.114, -.028), (.0095, .012, .011)), .010)
    nose = smin(nose, ell(X, (.0095, -.100, -.031), (.0065, .009, .0065)), .006)
    d = smin(d, nose, .010)
    d = smax(d, -ell(X, (.0055, -.108, -.040), (.0035, .006, .0055)), .003)
    lid = ell(X, (.031, -.0665, .006), (.0170, .0165, .0165))
    d = smin(d, smax(lid, -ell(X, (.031, -.088, .004), (.0165, .020, .0085)), .003), .006)     # eyelids
    d = smin(d, ell(P, (0, -.052, -.094), (.036, .036, .054)), .016)                           # muzzle under the skin
    lp = [lip(t * math.tau / 14) for t in range(15)]
    m = np.minimum.reduce([capsule(P, a, b, .0050) for a, b in zip(lp, lp[1:])])
    d = smin(d, m, .009)                                                                       # thin lips stretched open
    d = smax(d, -ell(P, (0, -.075, -.094), (.0235, .060, .0375)), .004)
    neck = smin(capsule(P, (0, .035, -.050), (0, .150, -.200), .040, .044), capsule(X, (.030, .012, -.060), (.018, .070, -.200), .010, .011), .012)
    neck = smin(neck, capsule(P, (0, -.030, -.110), (0, .070, -.200), .018, .016), .018)
    d = smin(d, neck, .022)
    ear = np.maximum(ell(X, (.077, .022, -.004), (.008, .019, .032)), -ell(X, (.084, .018, -.002), (.006, .011, .022)))
    return smin(d, ear, .006)


def head():
    lo, hi = HEAD + V3(-.10, -.14, -.21), HEAD + V3(.10, .19, .155)
    v, f = mesh_sdf(head_sdf, lo, hi, .0016, "tete", "peau")
    P = v - HEAD
    X = np.abs(P[:, 0])
    # wrinkles follow the eyes, the mouth and the brow
    e = np.hypot(X - .031, P[:, 2] - .006); mo = np.hypot(P[:, 0] / .7, P[:, 2] + .094)
    wob = n3(v, 60, 1) * .8
    w = np.sin(e * 1500 + wob * 5) * np.exp(-((e - .031) / .012) ** 2) * .55
    w += np.sin(np.arctan2(P[:, 2] + .094, P[:, 0]) * 34 + wob * 3) * np.exp(-((mo - .056) / .016) ** 2) * .8
    w += np.sin(P[:, 2] * 760 + wob * 5) * np.exp(-((P[:, 2] - .070) / .026) ** 2) * .8
    w += n3(v * V3(1, 1, .45), 170, 3) * .55 + n3(v, 60, 4) * .8
    w *= (P[:, 1] < .06)
    nm = normals(v, f)
    v = v + nm * (w * .00085)[:, None]
    col = np.ones((len(v), 3), np.float32)
    inside = (ell(P, (0, -.072, -.094), (.0235, .060, .0375)) < .0022) & (P[:, 1] > -.088)
    sock = np.exp(-(e / .024) ** 2) * (P[:, 1] < -.03)
    lips = np.exp(-(np.clip(np.minimum.reduce([capsule(P, lip(t * math.tau / 14), lip((t + 1) * math.tau / 14), .005) for t in range(14)]), 0, 1) / .006) ** 2) * (P[:, 1] < -.03)
    run = np.exp(-(P[:, 0] / .022) ** 2) * (P[:, 2] < -.125) * np.clip(1 + n3(v * V3(1, 1, .15), 200, 5) * .8, 0, 1)
    tint(col, sock * .88, (.10, .055, .05)); tint(col, lips * .75, (.17, .05, .04)); tint(col, run * .85, (.16, .035, .025))
    col[inside] = (.045, .012, .010)
    tint(col, np.clip(n3(v, 18, 6) * .5 + .1, 0, .5), (.42, .36, .34))
    col *= (1 - .40 * np.clip(-w, 0, 1))[:, None]
    return build("tete", v, f, "peau", col)


def tint(col, m, c):
    col[:] = col * (1 - m[:, None]) + np.array(c, np.float32) * m[:, None]


def normals(v, f):
    n = np.zeros_like(v)
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def build(name, v, f, mat, col=None):
    o = make(name, v, f.tolist(), mat, True)
    if col is not None:
        setcol(o, col)
    return o


def setcol(o, col):
    at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.hstack([col, np.ones((len(col), 1), np.float32)]).astype(np.float32).ravel())


def arm(n):
    s = 1 if n == "L" else -1
    sh, el, wr, pal = ARM[n]
    B = lambda k: (np.array(BONES[k + n][0], np.float32), np.array(BONES[k + n][1], np.float32))
    def f(P):
        d = capsule(P, el + (sh - el) * .45, el, .032, .026)
        d = smin(d, ell(P, el + V3(0, .010, 0), (.027, .030, .032)), .02)
        mid = el + (wr - el) * .30
        d = smin(d, smin(capsule(P, el, mid, .025, .029), capsule(P, mid, wr, .029, .0185), .02), .015)
        d = smin(d, ell(P, wr + V3(s * .010, .010, .004), (.012, .012, .014)), .010)            # wrist bone
        d = smin(d, capsule(P, wr, pal, .017, .016), .012)
        for i in range(4):
            a, b = B("f%d0" % i)
            d = smin(d, capsule(P, wr + (a - wr) * .15, a, .0105, .0108), .011)                  # metacarpals under thin skin
            d = smin(d, ell(P, a + V3(s * .003, 0, 0), (.0120, .0115, .0125)), .005)
            for k, (r0, r1) in enumerate(((.0088, .0082), (.0080, .0072), (.0070, .0050))):
                a, b = B("f%d%d" % (i, k))
                d = smin(d, capsule(P, a, b, r0, r1), .003)
                d = smin(d, ell(P, b, (.0098 - k * .0012,) * 3), .004) if k < 2 else d
        a, b = B("t0"); c, e = B("t1")
        d = smin(d, capsule(P, wr + V3(0, -.010, -.012), a, .014, .013), .012)
        d = smin(d, smin(capsule(P, a, b, .0115, .0095), capsule(P, c, e, .0092, .0062), .004), .006)
        return d
    pts = np.array([BONES[k][j] for k in BONES if k.endswith(n) and not k.startswith("clav") for j in (0, 1)])
    v, fc = mesh_sdf(f, np.minimum(pts, 9).min(0) - .05, pts.max(0) * [1, 1, 1] + V3(.05, .05, -.12), .0021, "bras", "peau")
    nm = normals(v, fc)
    w = n3(v * V3(1, 1, .5), 150, 8) * .5 + n3(v, 45, 9) * .8 + np.sin(v[:, 2] * 900 + n3(v, 50, 2) * 4) * .35 * (v[:, 2] < wr[2])
    ten = np.zeros(len(v), np.float32)
    v = v + nm * (w * .0008)[:, None]
    col = np.ones((len(v), 3), np.float32)
    tint(col, np.clip(n3(v, 16, 6) * .5 + .12, 0, .5), (.42, .36, .34))
    # fingers dipped in henna so often that they turned black
    dip = np.clip((wr[2] - .105 - v[:, 2] + n3(v, 70, 3) * .018) / .05, 0, 1)
    tint(col, dip * .93, (.075, .030, .020))
    o = build("bras" + n, v, fc, "peau", col)
    nails = []
    for i in range(4):
        a, b = B("f%d2" % i)
        d = (b - a) / np.linalg.norm(b - a)
        o2 = tube([b - d * .012 + V3(s * .0035, 0, 0), b + d * .004 + V3(s * .0030, 0, 0), b + d * .020 + V3(-s * .001, 0, 0)], [.0048, .0042, .0012], "corne", 8, flat=1.0)
        nails.append(o2)
    a, b = B("t1"); d = (b - a) / np.linalg.norm(b - a)
    nails.append(tube([b - d * .010, b + d * .004, b + d * .016], [.0052, .0046, .0014], "corne", 8))
    # silver bangles: the sound she steals
    br = []
    ax = Vector(wr - el).normalized()
    q = Vector((0, 0, 1)).rotation_difference(ax)
    for k, t in enumerate((.80, .86, .915)):
        c = Vector(el + (wr - el) * t)
        ring = lathe([(.0300, -.006), (.0325, -.006), (.0338, 0), (.0325, .006), (.0300, .006), (.0300, -.006)], "argent", 40, (0, 0, 0), (.16 * (-1) ** k, .10, 0))
        ring.data.transform(Matrix.Translation(c) @ q.to_matrix().to_4x4())
        br.append(ring)
    return o, nails, br


def eyes_teeth():
    out = []
    for s in (-1, 1):
        c = HEAD + V3(s * .031, -.0665, .006)
        def f(u, v, c=c, s=s):                        # pole aimed forward, at the player
            a, b = u * math.tau, v * math.pi
            return (c[0] + math.sin(b) * math.cos(a) * .0135, c[1] - math.cos(b) * .0135, c[2] + math.sin(b) * math.sin(a) * .0135)
        o = sheet(f, 28, 24, "oeil", "oeil", uv=(1, 1))
        col = np.array([(.055, .05, .05) if q.uv is None else (1, 1, 1) for q in []]) if False else None
        co = np.array([v.co for v in o.data.vertices], np.float32) - c
        ang = np.degrees(np.arccos(np.clip(-co[:, 1] / .0135, -1, 1)))
        k = np.ones((len(co), 3), np.float32) * V3(.62, .58, .50)
        tint(k, np.clip((ang - 34) / 40, 0, 1), (.36, .12, .09))
        tint(k, (ang < 27).astype(np.float32), (.46, .50, .50))
        tint(k, ((ang > 23) & (ang < 28)).astype(np.float32) * .6, (.12, .13, .13))
        tint(k, (ang < 6).astype(np.float32), (.015, .012, .012))
        setcol(o, k)
        out.append(o)
    for up in (1, -1):
        n = 11 if up > 0 else 9
        for i in range(n):
            if (up, i) in ((1, 3), (-1, 6), (1, 9)):
                continue
            a = (i / (n - 1) - .5) * 2.35
            r = rng.uniform(.85, 1.2)
            base = HEAD + V3(math.sin(a) * .0225, -.052 - math.cos(a) * .026, -.094 + up * (.0385 - .010 * abs(math.sin(a)) ** 2))
            tip = base + V3(rng.normal(0, .0015), rng.normal(-.001, .0015), -up * .0145 * r)
            w = rng.uniform(.0030, .0042)
            o = tube([base + V3(0, 0, up * .004), base, (base + tip) / 2, tip], [w, w * 1.05, w, w * rng.uniform(.25, .7)], "dent", 9, flat=.7, wob=.3)
            z = np.array([v.co.z for v in o.data.vertices], np.float32)
            t = np.clip(np.abs(z - tip[2]) / .0145, 0, 1)
            k = np.ones((len(z), 3), np.float32) * V3(.50, .40, .24)
            tint(k, t ** 1.5 * .8, (.13, .06, .035))
            setcol(o, k)
            out.append(o)
    t = lathe(prof([(0, .016), (.010, .013), (.0155, 0), (.010, -.010), (0, -.012)], 4), "peau", 20, tuple(HEAD + V3(0, -.066, -.122)), (math.radians(70), 0, 0), wob=.002, scale=(1, 1.9, .6))
    setcol(t, np.ones((len(t.data.vertices), 3), np.float32) * V3(.16, .045, .04))
    return out + [t]


# ---------------------------------------------------------------- dress
BODY = prof([(.43, 0), (.36, .25), (.268, .70), (.205, .98), (.168, 1.13), (.185, 1.26), (.205, 1.42), (.20, 1.54), (.135, 1.635), (.078, 1.70), (.066, 1.735)], 8)


def spine_y(z):
    return float(np.interp(z, [0, 1.0, 1.25, 1.45, 1.62, 1.74], [0, .02, .05, .042, .0, -.065]))


def dress():
    zs, rs = [q[1] for q in BODY], [q[0] for q in BODY]
    def f(u, v):
        a = (u - .5) * math.tau                       # u = .5 is the front
        z = 1.735 * (1 - v)
        r = float(np.interp(z, zs, rs))
        n = noise.noise(Vector((math.sin(a) * 1.4, math.cos(a) * 1.4, z * .8)))
        low = max(0, 1 - z / 1.12)
        fold = math.sin(a * 15 + n * 5) * (.004 + .040 * low ** 1.1) + math.sin(a * 31 + n * 7) * (.003 + .012 * low)
        up = min(1, max(0, (z - 1.14) / .2)) * min(1, max(0, (1.70 - z) / .15))
        fold += up * (.010 * math.sin(z * 46 + math.sin(a * 2 + n * 3) * 3.0) + .008 * math.sin(a * 18 + n * 6))
        w = r + fold
        flat = .74 + .24 * low
        sx = 1.0 + .10 * math.exp(-((z - 1.52) / .09) ** 2)
        return (math.sin(a) * w * sx, -math.cos(a) * w * flat + spine_y(z), z + .03 * noise.noise(Vector((a * 2, 0, 5))) * low - .02 * math.exp(-((z - 1.7) / .03) ** 2) * math.cos(a))
    parts = [sheet(f, 300, 170, "robe", "robe", uv=(1, 1))]
    for o in parts:                                   # texture v runs from collar to hem
        for d in o.data.uv_layers[0].data:
            d.uv = (d.uv.x, 1 - d.uv.y)
    for n, s in (("L", 1), ("R", -1)):
        sh, el, wr, _ = ARM[n]
        path = [V3(s * .10, .0, 1.635), sh + V3(s * .0, 0, .015), sh + (el - sh) * .5, el, el + (wr - el) * .38]
        pts = spline([tuple(p) for p in path], 12)
        m = len(pts)
        def g(u, v):
            i = min(int(v * (m - 1)), m - 2); t = v * (m - 1) - i
            c = pts[i].lerp(pts[i + 1], t); d = (pts[i + 1] - pts[i]).normalized()
            x = d.cross(Vector((0, 1, 0))).normalized(); y = d.cross(x)
            a = u * math.tau
            nn = noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, v * 5 + s)))
            r = (.060 + .055 * v ** 1.7) * min(1, .25 + v / .10) + math.sin(a * 9 + nn * 5) * (.004 + .016 * v ** 2) + .006 * math.sin(v * 38 + math.sin(a) * 2.5) * (1 - v * .6)
            hang = max(0, -(x * math.cos(a) + y * math.sin(a)).z) * .06 * v ** 2
            return tuple(c + (x * math.cos(a) + y * math.sin(a)) * r - Vector((0, 0, hang + .03 * v ** 3 * nn)))
        o = sheet(g, 90, 80, "robe", "manche")
        for d in o.data.uv_layers[0].data:
            d.uv = (d.uv.x * .35 + .05, .98 - d.uv.y * .30 if d.uv.y < 1 else .68)
        parts.append(o)
    return parts


# ---------------------------------------------------------------- hair
def hair():
    out = []
    sk = [(HEAD + V3(0, .018, .055), V3(.080, .100, .090)), (HEAD + V3(0, -.030, -.020), V3(.066, .074, .095)), (V3(0, .02, 1.52), V3(.225, .150, .135))]
    N = 380
    for i in range(N):
        z = 1 - (i + .5) / N * 1.02
        a = i * 2.39996 + rng.normal(0, .15)
        q = math.sqrt(max(0, 1 - z * z))
        d = V3(math.sin(a) * q, -math.cos(a) * q, z)
        if d[1] < -.72 and z < .55:                   # hairline
            continue
        az = math.degrees(math.atan2(d[0], -d[1]))        # a slit over one eye and the mouth
        if -34 < az < 40 and rng.random() < .93 or abs(az) < 75 and rng.random() < .30:
            continue
        p = sk[0][0] + d * sk[0][1] * 1.0
        side = np.sign(d[0]) or 1.0
        front = max(0, -d[1])
        vel = V3(d[0] * .42 + side * .22 * front, d[1] * .42 - .06 * front, d[2] * .2)
        L = rng.uniform(.45, .86) * (.62 if front > .3 else 1)
        ns, st = 28, L / 27
        path = [p]
        ph = rng.random() * 6
        for k in range(ns - 1):
            vel = vel * .82 + V3(0, 0, -.40) + V3(math.sin(ph + k * .5), math.cos(ph + k * .4), 0) * .030
            p = p + vel / np.linalg.norm(vel) * st
            for c, r in sk:
                e = (p - c) / (r * (1.0 + .10 * (i % 5) / 5))
                l = np.linalg.norm(e)
                if l < 1:
                    p = c + e / max(l, 1e-4) * r * (1.0 + .10 * (i % 5) / 5)
            path.append(p)
        path = np.array(path)
        w = rng.uniform(.022, .044) * (.8 if front > .4 else 1)
        vs, uv = [], []
        for k in range(ns):
            t = path[min(k + 1, ns - 1)] - path[max(k - 1, 0)]; t /= np.linalg.norm(t)
            c = sk[0][0] if path[k][2] > 1.72 else V3(0, 0, path[k][2])
            o = path[k] - c; o /= np.linalg.norm(o) + 1e-6
            x = np.cross(t, o); x /= np.linalg.norm(x) + 1e-6
            ww = w * (1 - .45 * k / ns)
            for j, h in ((-1, 0), (0, .006), (1, 0)):
                vs.append(path[k] + x * j * ww / 2 + o * h)
                uv.append(((j + 1) / 2 * .5 + (i % 2) * .5 * 0 + .25 * (i % 3) / 1.0 if False else (j + 1) / 2, 1 - k / (ns - 1) * .98))
        f = [(k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3) for k in range(ns - 1) for j in (0, 1)]
        out.append(make("meche", vs, f, "cheveux", True, uv))
    cap = lathe(prof([(0, 1.0), (.55, .84), (.93, .38), (1.0, 0), (.95, -.35)], 6), "crane", 40, (0, 0, 0))
    me = cap.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -.66 and v.co.z < .62 or v.co.y < -.1 and v.co.z < .0], context="VERTS"); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Translation(Vector(sk[0][0])) @ Matrix.Diagonal((.0775, .0975, .0875, 1)))
    return out + [cap]


# ---------------------------------------------------------------- rig
def skin(o, bones, arma, power=4.0, rigid=None):
    """Weights from the distance to bone segments."""
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    if rigid:
        o.vertex_groups.new(name=rigid).add(range(len(v)), 1.0, "REPLACE")
    else:
        d = np.stack([np.maximum(capsule(v, *BONES[b][:2], 0.0), 2e-3) for b in bones], 1)
        w = (d.min(1, keepdims=True) / d) ** power
        k = np.argsort(-w, 1)[:, 4:]
        np.put_along_axis(w, k, 0, 1)
        w /= w.sum(1, keepdims=True)
        for j, b in enumerate(bones):
            g = o.vertex_groups.new(name=b)
            q = np.round(w[:, j], 2)
            for val in np.unique(q[q > 0.005]):
                g.add(np.nonzero(q == val)[0].tolist(), float(val), "REPLACE")
    o.modifiers.new("arm", "ARMATURE").object = arma
    o.parent = arma


def decimate(o, ratio):
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = ratio
    return apply(o)


def rig():
    a = bpy.data.armatures.new("squelette"); o = bpy.data.objects.new("squelette", a)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (h, t, p) in BONES.items():
        b = a.edit_bones.new(n); b.head, b.tail = h, t; b.roll = 0
        if p:
            b.parent = a.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in o.pose.bones:
        b.rotation_mode = "QUATERNION"
    return o


def pose(arma, rot):
    """rot: bone -> (axis xyz in world space, degrees) list, applied about the bone head."""
    for b in arma.pose.bones:
        q = Matrix.Identity(3)
        for ax, deg in rot.get(b.name, []):
            q = Matrix.Rotation(math.radians(deg), 3, Vector(ax)) @ q
        r = b.bone.matrix_local.to_3x3()
        b.rotation_quaternion = (r.inverted() @ q @ r).to_quaternion()


def action(arma, name, length, fn, step=3):
    act = bpy.data.actions.new(name)
    arma.animation_data_create().action = act
    act.use_fake_user = True
    for fr in range(0, length + 1, step):
        r, loc = fn(fr / length, fr / 30)
        pose(arma, r)
        arma.pose.bones["root"].location = loc
        for b in arma.pose.bones:
            b.keyframe_insert("rotation_quaternion", frame=fr)
        arma.pose.bones["root"].keyframe_insert("location", frame=fr)
    tr = arma.animation_data.nla_tracks.new(); tr.name = name
    tr.strips.new(name, 0, act)
    arma.animation_data.action = None


AX, AY, AZ = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def fingers(curl, spread=0.0, t=0.0, amp=0.0):
    r = {}
    for n, s in (("L", 1), ("R", -1)):
        for i in range(4):
            c = curl + amp * math.sin(t * 2.1 + i * 1.3 + s)
            for k in range(3):
                r["f%d%d%s" % (i, k, n)] = [(AY, s * c * (.6, 1, .8)[k])] + ([(AX, (i - 1.5) * spread)] if k == 0 else [])
        r["t0" + n] = [(AX, -curl * .4)]
    return r


def mixr(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, []) + v
    return out


def anims(arma):
    tau = math.tau
    def base(t, p):
        b = math.sin(p * tau * 2)
        tw = math.exp(-((p - .62) / .018) ** 2) * 16 - math.exp(-((p - .66) / .02) ** 2) * 10        # the neck cracks
        return {"chest": [(AX, 1.6 * b)], "spine": [(AX, 1.0 * b), (AY, .8 * math.sin(p * tau))], "neck": [(AX, -1.5 * b), (AY, 7)], "head": [(AY, 13 + tw), (AX, 5)], "clavL": [(AY, -1.5 * b)], "clavR": [(AY, 1.5 * b)]}
    def idle(p, t):
        return mixr(base(t, p), fingers(9, 2, p * tau * 3 / 2.1, 6)), (0, 0, 0)
    def weave(p, t):
        k = math.sin(p * tau * 2)
        return mixr(base(t, p), {"armL": [(AX, -58 + 5 * k), (AY, -6)], "foreL": [(AX, -46 - 6 * k)], "armR": [(AX, -64 - 5 * k), (AY, 6)], "foreR": [(AX, -38 + 8 * k)], "handL": [(AX, 18 * k)], "handR": [(AX, -18 * k)]},
                    fingers(20, 3, p * tau * 6 / 2.1, 9)), (0, 0, 0)
    def walk(p, t):
        k = math.sin(p * tau)
        c = abs(math.cos(p * tau))
        return mixr({"hips": [(AZ, 7 * k), (AY, 3.5 * k)], "spine": [(AX, 7), (AZ, -6 * k)], "chest": [(AX, 6), (AY, -4 * k)], "neck": [(AX, -8)], "head": [(AY, 15 - 6 * k), (AX, -4)],
                     "armL": [(AX, 14 * k)], "armR": [(AX, -14 * k)], "foreL": [(AX, -10 - 6 * k)], "foreR": [(AX, -10 + 6 * k)]}, fingers(10, 2, p * tau / 2.1, 4)), (0, .018 * c, 0)
    def reach(p, t):
        e = 1 - (1 - min(1, p * 1.5)) ** 3
        sh = math.sin(p * 70) * 2.2 * e
        return mixr({"spine": [(AX, 14 * e)], "chest": [(AX, 12 * e), (AY, sh)], "neck": [(AX, -14 * e)], "head": [(AX, -14 * e + sh), (AY, 24 * e + sh * 2)], "armL": [(AX, -84 * e), (AZ, 9 * e)], "armR": [(AX, -76 * e), (AZ, -9 * e)],
                     "foreL": [(AX, 6 * e + sh)], "foreR": [(AX, 2 * e - sh)], "handL": [(AX, -20 * e)], "handR": [(AX, -20 * e)]}, fingers(9 - 24 * e, 9 * e, t, 4)), (0, 0, 0)
    action(arma, "attente", 180, idle); action(arma, "tissage", 150, weave); action(arma, "marche", 48, walk); action(arma, "saisie", 30, reach, 1)


FLAT.update(corne=((.055, .035, .025), .45, 0), oeil=((1, 1, 1), .08, 0), dent=((1, 1, 1), .35, 0), crane=((.012, .009, .008), .7, 0))


def vcol(m):
    """Multiply the material by the vertex colour, for Blender previews."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; i = b.inputs["Base Color"]
    a, x = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    a.layer_name, x.data_type, x.blend_type, x.inputs["Factor"].default_value = "Col", "RGBA", "MULTIPLY", 1
    if i.links:
        nt.links.new(i.links[0].from_socket, x.inputs[6])
    else:
        x.inputs[6].default_value = i.default_value
    nt.links.new(a.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], i)


if __name__ == "__main__":
    reset(); room("teryel")
    material("robe"); material("cheveux")
    for n in ("robe", "cheveux"):
        m = bpy.data.materials[n]; nt = m.node_tree
        t = next(q for q in nt.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name)
        nt.links.new(t.outputs[1], nt.nodes["Principled BSDF"].inputs["Alpha"])
    for n in ("peau", "oeil", "dent"):
        vcol(material(n))
    arma = rig()
    parts = []
    h = decimate(head(), .30); boxuv(h); skin(h, ["head", "neck", "chest"], arma, 5); parts.append(h)
    e = join(eyes_teeth(), "yeux"); skin(e, None, arma, rigid="head"); parts.append(e)
    for n in "LR":
        a, nails, br = arm(n)
        a = decimate(a, .45); boxuv(a)
        bs = [b for b in BONES if b.endswith(n) and not b.startswith("clav")]
        skin(a, bs, arma, 6); parts.append(a)
        nl = join(nails, "ongles" + n); skin(nl, [b for b in bs if b[0] in "ft" and b[:-1] not in ("fore",)], arma, 8); parts.append(nl)
        b = join(br, "bracelets" + n); skin(b, None, arma, rigid="fore" + n); parts.append(b)
    dr = dress()
    skin(dr[0], ["root", "hips", "spine", "chest", "neck"], arma, 3); dr[0].name = "robe"; parts.append(dr[0])
    for n, o in zip("LR", dr[1:]):
        skin(o, ["chest", "clav" + n, "arm" + n, "fore" + n], arma, 5); o.name = "manche" + n; parts.append(o)
    hr = join(hair(), "cheveux"); skin(hr, ["head", "neck", "chest", "spine"], arma, 3); parts.append(hr)
    anims(arma)
    for p in parts:
        print(p.name, len(p.data.polygons))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "build/teryel.blend"))
