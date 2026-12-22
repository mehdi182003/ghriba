"""Builds the three rooms and every prop. Corridor runs along +Y, one unit = one metre."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import bl

R = random.Random(3)
UP, X, Y = (0, 0, 1), (1, 0, 0), (0, 1, 0)
H = 2.85                       # ceiling of the 80s part


def nrm(v):
    return Vector(v).normalized()


# ------------------------------------------------------------------ shared props
def frame(w, h, loc, rot, photo, mat="bois_verni", tilt=0.0):
    """Picture frame hanging against a wall; local +Z looks into the room."""
    b, M = .028, Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(tilt, 4, "Z")
    parts = [box((w + 2 * b, b, .022), (0, h / 2 + b / 2, .011), mat, bev=.005), box((w + 2 * b, b, .022), (0, -h / 2 - b / 2, .011), mat, bev=.005),
             box((b, h, .022), (w / 2 + b / 2, 0, .011), mat, bev=.005), box((b, h, .022), (-w / 2 - b / 2, 0, .011), mat, bev=.005)]
    pic = sheet(lambda u, v: ((u - .5) * w, (v - .5) * h, .008), 1, 1, photo, "photo")
    for o in parts + [pic]:
        o.data.transform(M)
    return parts + [pic]


def cable(a, b, sag=.05, r=.004, mat="noir", n=14, wob=.006):
    a, b = Vector(a), Vector(b)
    p = []
    for i in range(n + 1):
        t = i / n
        q = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        p.append(q + noise.noise_vector(q * 3) * wob * (0 < i < n))
    return tube(p, r, mat, 6, "cable")


def bulb(x, y, z, drop, mat="ampoule"):
    return [cable((x, y, z), (x + .01, y, z - drop), 0, .003), lathe(prof([(0, .02), (.022, .02), (.024, -.03), (.018, -.045), (0, -.045)], 4), "noir", 16, (x, y, z - drop)),
            lathe(prof([(0, -.118), (.018, -.112), (.030, -.088), (.024, -.062), (.013, -.045)], 6), mat, 20, (x, y, z - drop), name="ampoule"),
            lathe([(0, 0), (.045, 0), (.045, -.02), (.02, -.03), (0, -.03)], "email", 20, (x, y, z))]


def switch(loc, rot):
    m = [box((.08, .08, .012), mat="email", bev=.004), box((.022, .034, .012), (0, 0, .009), "email", (math.radians(8), 0, 0), .003)]
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
    for o in m:
        o.data.transform(M)
    return m


def grille(w, h, y_axis, loc):
    """Wrought-iron window grille with scrolls, in local XZ then turned."""
    o = []
    for i in range(6):
        x = -w / 2 + w * i / 5
        o.append(tube([(x, 0, -h / 2), (x, 0, h / 2)], .007, "fer", 6))
    for z in (-h / 2 + .06, 0, h / 2 - .06):
        o.append(box((w, .006, .022), (0, 0, z), "fer", bev=.001))
    for i in range(5):
        cx = -w / 2 + w * (i + .5) / 5
        for s in (1, -1):
            pts = [(cx + s * .035 * math.cos(t) * (1 - t / 9), 0, .19 * s + .05 * math.sin(t) * (1 - t / 9) + s * t * .008) for t in [k * .5 for k in range(15)]]
            o.append(tube(pts, .004, "fer", 5))
    for q in o:
        q.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(y_axis, 4, "Z"))
    return o


def jerrycan(loc, rot, mat="plastique_bleu"):
    o = [pillow((.26, .17, .38), (0, 0, .19), mat, puff=0, wob=.004, name="bidon")]
    o[0] = bevel(o[0], .02, 3, 30)
    for z in (.12, .2, .28):
        o.append(box((.268, .178, .010), (0, 0, z), mat, bev=.004))
    o += [tube(spline([(-.07, 0, .37), (-.06, 0, .43), (.03, 0, .43), (.05, 0, .37)], 5), .013, mat, 8), lathe([(.024, 0), (.024, .035), (0, .035)], "plastique_gris", 14, (.095, 0, .375))]
    for q in o:
        q.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z"))
    return o


def shoes(loc, rot, mat="cuir"):
    out = []
    for s in (-1, 1):
        def f(u, v, s=s):
            a = 2 * math.pi * u
            l = v * .26
            w = .042 * (math.sin(min(v * 1.02, 1) * math.pi) ** .45) * (1.12 - .25 * math.exp(-((v - .35) / .16) ** 2))
            top = .035 + .03 * math.exp(-((v - .12) / .22) ** 2) + .01 * v
            z = max(0, math.sin(a)) * top * (0 if v in (0, 1) else 1)
            return (math.cos(a) * w + s * (.055 + R.random() * 0), l - .13, z + .003)
        out.append(sheet(f, 20, 18, mat, "babouche"))
        out.append(box((.07, .24, .006), (s * .055, 0, .003), "noir", bev=.002))
    for q in out:
        q.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z"))
    return out


def oil_lamp(loc, rot=0, wicks=3, s=1.0):
    """Lmesbah: pedestal clay lamp with several spouts."""
    o = [lathe(prof([(0, 0), (.055, 0), (.058, .012), (.022, .035), (.018, .09), (.03, .105), (.055, .125), (.058, .135), (.050, .133), (.03, .118), (0, .114)], 4), "poterie", 32, uvwrap=1, wob=.002, name="mesbah")]
    for i in range(wicks):
        a = (i - (wicks - 1) / 2) * .8
        d = Vector((math.cos(a), math.sin(a), 0))
        o.append(tube([d * .045 + Vector((0, 0, .127)), d * .075 + Vector((0, 0, .130)), d * .092 + Vector((0, 0, .137))], [.016, .012, .007], "argile", 10))
        o.append(tube([d * .088 + Vector((0, 0, .136)), d * .097 + Vector((0, 0, .147))], .0025, "charbon", 5))
    for q in o:
        q.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(s, 4))
    return o


def candle(loc, h=.1, r=.014):
    p = [(0, 0), (r * 2.1, 0), (r * 1.9, .004), (r * 1.15, .012), (r, .03), (r * 1.02, h * .8), (r * .98, h), (r * .7, h - .004), (0, h - .006)]
    o = [lathe(p, "cire", 20, loc, wob=.0025, seed=loc[0] * 9, name="bougie")]
    for i in range(5):
        a, l = R.random() * 6.28, R.uniform(.25, .8) * h
        d = Vector((math.cos(a), math.sin(a), 0)) * r
        o.append(tube([Vector(loc) + d + Vector((0, 0, h)), Vector(loc) + d * 1.08 + Vector((0, 0, h - l * .5)), Vector(loc) + d * 1.1 + Vector((0, 0, h - l))], [.002, .003, .0045], "cire", 6))
    return o + [tube([Vector(loc) + Vector((0, 0, h - .008)), Vector(loc) + Vector((.002, 0, h + .008))], .0012, "charbon", 5)]


# ------------------------------------------------------------------ corridor
def couloir():
    room("couloir")
    o = []
    fl = sheet(lambda u, v: (-.97 + 1.94 * u, 11.05 * v, .006 * noise.noise(Vector((u * 2, v * 9, 0)))), 10, 60, "carreaux", "sol")
    o.append(boxuv(fl))
    ce = sheet(lambda u, v: (.97 - 1.94 * u, 11.05 * v, H + .012 * noise.noise(Vector((u * 2, v * 8, 3)))), 10, 60, "enduit", "plafond")
    o.append(boxuv(ce))
    o.append(slab((-.95, 0, 0), Y, UP, 11.05, H, .2, "mur_c", [(4.0, 0, 4.95, 2.1)], .3, .010, .9, name="mur_g", seed=1))
    o.append(slab((.95, 11.05, 0), (0, -1, 0), UP, 11.05, H, .3, "mur_c", [(3.85, 1.0, 4.85, 2.2)], .3, .010, .9, name="mur_d", seed=2))
    o.append(slab((.95, 0, 0), (-1, 0, 0), UP, 1.9, H, .2, "mur_c", [(.45, 0, 1.45, 2.12)], .3, .006, .9, name="mur_entree", seed=3))
    # skirting
    for x, spans in ((-.94, ((0, 4.0), (4.95, 11.0))), (.94, ((0, 11.0),))):
        for a, b in spans:
            o.append(box((.022, b - a, .10), (x, (a + b) / 2, .05), "bois_vieux", bev=.004))
    for y, l in ((0.02, .45), (.02, .45)):
        pass
    # front door: sheet steel, small glazed panes behind bars
    o += [box((1.0, .045, 2.12), (0, -.06, 1.06), "metal_peint", bev=.006), box((.09, .03, 2.0), (-.42, -.03, 1.05), "metal_peint"), box((.09, .03, 2.0), (.42, -.03, 1.05), "metal_peint")]
    for z in (.12, .95, 1.2, 2.02):
        o.append(box((.9, .03, .09), (0, -.03, z), "metal_peint"))
    o.append(box((.72, .02, .66), (0, -.036, .54), "metal_peint", bev=.012))
    o.append(box((.74, .008, .72), (0, -.034, 1.6), "verre", bev=0))
    for i in range(5):
        o.append(tube([(-.3 + .15 * i, -.018, 1.24), (-.3 + .15 * i, -.018, 1.98)], .008, "fer", 6))
    o += [box((.05, .02, .16), (.37, -.012, 1.05), "fer"), tube([(.37, 0, 1.08), (.37, .05, 1.08), (.27, .055, 1.075)], .009, "fer", 8), box((.12, .03, .05), (.33, -.008, 1.42), "fer")]
    # window: frame, shutters ajar, grille
    wy, wz = 6.7, 1.6
    for y in (wy - .48, wy + .48, wy):
        o.append(box((.05, .045, 1.2), (1.10, y, wz), "bois_vieux"))
    for z in (1.02, 2.18, 1.62):
        o.append(box((.05, 1.0, .045), (1.10, wy, z), "bois_vieux"))
    o.append(box((.36, 1.06, .035), (1.06, wy, .99), "granito", bev=.008))
    o += grille(1.0, 1.2, math.radians(90), (1.21, wy, wz))
    # salon door frame
    for y in (3.98, 4.97):
        o.append(box((.25, .07, 2.14), (-1.05, y, 1.07), "bois_verni", bev=.008))
    o.append(box((.25, 1.06, .08), (-1.05, 4.475, 2.13), "bois_verni", bev=.008))
    o.append(box((.24, .95, .03), (-1.06, 4.475, -.012), "pierre", bev=.006))
    # wiring
    o += bulb(0, 2.6, H, .42) + bulb(0, 8.4, H, .50, "ampoule_morte")
    o += [cable((0, 2.6, H - .01), (-.93, 2.7, H - .03), .02), cable((-.932, 2.7, H - .03), (-.932, 10.9, H - .05), .015, n=60, wob=.004), cable((0, 8.4, H - .01), (-.93, 8.4, H - .04), .03),
          cable((-.932, 3.6, H - .03), (-.932, 3.62, 1.22), 0, .004)]
    o += switch((-.945, 3.62, 1.2), math.radians(90)) + switch((.945, .75, 1.25), math.radians(-90))
    o += [box((.16, .3, .42), (.87, .38, 1.95), "plastique_gris", bev=.012), box((.01, .18, .12), (.785, .38, 2.03), "verre"), box((.012, .10, .05), (.785, .38, 1.85), "noir")]
    o += [cable((.93, .38, 2.15), (.93, .38, H), 0, .008), cable((.93, .44, 2.15), (.93, .43, H), 0, .006)]
    # console, phone, covered mirror
    cy = 2.75
    o += [box((.34, .95, .03), (.76, cy, .80), "bois_verni", bev=.006), box((.29, .88, .12), (.77, cy, .72), "bois_verni")]
    for dx, dy in ((.64, -.42), (.89, -.42), (.64, .42), (.89, .42)):
        o.append(tube([(dx, cy + dy, 0), (dx, cy + dy, .3), (dx, cy + dy, .7)], [.014, .02, .024], "bois_verni", 8))
    mir = [box((.05, .56, .86), (.90, cy, 1.52), "bois_verni", (0, math.radians(-3), 0), .012), box((.01, .46, .76), (.872, cy, 1.52), "miroir", (0, math.radians(-3), 0), 0)]
    o += mir
    def veil(u, v):                                  # a sheet thrown over the mirror: nobody should look into it
        e = abs(u * 2 - 1)
        n = noise.noise(Vector((u * 3, v * 1.2, 4)))
        fold = math.sin(u * 27 + 3.0 * n) * (.006 + .026 * v ** .7) + .016 * n * v + .010 * math.sin((v * 9 + e * 5)) * (1 - e) * (1 - v)
        return (.815 + .11 * max(0, (e - .72) / .28) ** 2.2 - fold - .018 * v + .035 * max(0, .05 - v) / .05,
                cy + (u - .5) * (.72 + .07 * v) + .012 * noise.noise(Vector((u * 3, v * 6, 1))), 1.985 - 1.06 * v - .13 * math.sin(u * 2.9 + .2) * v + .035 * math.sin(u * 13) * v - .05 * e * (1 - v))
    o.append(sheet(veil, 90, 60, "laine", "voile", .004, uv=(3.2, 4.2)))
    o.append(tube(spline([(.93, cy - .37, 1.90), (.815, cy - .3, 1.885), (.805, cy, 1.87), (.815, cy + .3, 1.885), (.93, cy + .37, 1.90)], 6), .005, "fil", 6))
    # rotary phone, handset off the hook
    ph = [pillow((.19, .2, .09), (.76, cy - .22, .86), "noir", puff=.35, wob=.001), lathe([(0, .012), (.05, .012), (.052, 0)], "email", 24, (.70, cy - .22, .885), (0, math.radians(-38), 0)),
          tube(spline([(.70, cy + .02, .835), (.72, cy + .07, .855), (.76, cy + .15, .855), (.78, cy + .20, .835)], 5), [.024, .024, .022, .018, .014, .012, .012, .012, .012, .012, .012, .014, .018, .022, .024, .024], "noir", 10)]
    hel = [Vector((.72 + .05 * math.sin(t * .35), cy - .1 + t * .012, .822)) + Vector((math.cos(t * 2.4) * .008, 0, math.sin(t * 2.4) * .008)) for t in range(0, 12)]
    o += ph + [tube(hel, .0022, "noir", 5)]
    # pictures, coat on its hook
    o += frame(.30, .40, (-.944, 2.0, 1.62), math.radians(90), "photo1", tilt=.02) + frame(.24, .30, (-.944, 2.62, 1.55), math.radians(90), "photo2", tilt=-.05) + frame(.34, .44, (-.944, 6.3, 1.6), math.radians(90), "photo3", tilt=.12)
    o += burnous((.93, 8.9, 1.92))
    o += jerrycan((.72, 4.55, 0), .3) + jerrycan((.70, 4.95, 0), -.2, "plastique_gris") + shoes((-.72, 5.3, 0), .5) + shoes((-.70, 3.6, 0), 2.6, "bois_vieux")
    o += chair((.35, 9.75, 0), 2.2, fallen=True)
    # rubble under the peeling wall, dead leaves
    for i in range(130):
        s = R.uniform(.004, .022) * (1 if R.random() < .9 else 1.7)
        side = R.choice((-1, 1))
        o.append(debris((side * (.90 - abs(R.gauss(0, .16))), R.uniform(5.3, 10.8), s * .25), s, "enduit" if R.random() < .6 else "peinture"))
    # end wall, much older than the rest: earth, thick, low door
    o.append(slab((-.95, 11.0, 0), X, UP, 1.9, H, .62, "chaux", [(.42, 0, 1.48, 1.86)], .12, .035, 1.6, .035, name="mur_vieux", seed=4))
    o += [box((1.5, .22, .20), (0, 11.10, 1.95), "bois_vieux", (0, .01, 0), .02, wob=.02), box((1.36, .66, .09), (0, 11.31, .015), "pierre", bev=.02, wob=.012)]
    for s in (-1, 1):
        o.append(box((.11, .15, 1.86), (s * .50, 11.12, .93), "bois_vieux", bev=.012, wob=.006))
    o += horseshoe((.0, 10.955, 2.32))
    return o


def debris(loc, s, mat):
    v = [Vector((math.cos(a) * s * R.uniform(.6, 1.2), math.sin(a) * s * R.uniform(.6, 1.2), 0)) for a in [k * 1.047 + R.random() * .5 for k in range(6)]]
    n = len(v)
    t = R.uniform(.12, .4) * s
    o = make("gravat", [p + Vector((0, 0, t)) for p in v] + [p * 1.05 for p in v], [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat)
    return place(o, loc, (R.uniform(-.25, .25), R.uniform(-.25, .25), R.random() * 6))


def horseshoe(loc):
    p = [(math.cos(a) * .055, 0, math.sin(a) * .065 + (-.02 if math.sin(a) < 0 else 0)) for a in [math.radians(d) for d in range(-60, 241, 20)]]
    return [tube(p, .010, "fer", 6, loc=loc, flat=.5)]


def burnous(loc):
    """Hooded wool cloak on a hook: reads as someone standing there."""
    x, y, z = loc
    def f(u, v):
        a = (u - .5) * math.pi * 1.15
        shoulder = .12 + .17 * min(1, v / .16) ** .6 + .05 * v
        fold = 1 + (.10 + .22 * v) * math.sin(u * 34 + 2 * noise.noise(Vector((u * 3, v * 2, 7)))) * min(1, v * 3)
        depth = (.06 + .13 * min(1, v / .2) + .06 * v) * fold
        zz = z - v * 1.42 - .035 * math.sin(u * 5) * v - .10 * abs(u - .5) * (1 - v) * 2
        return (x - math.cos(a) * depth, y + math.sin(a) * shoulder * (1 + .04 * math.sin(v * 7)), zz)
    def hood(u, v):
        a = (u - .5) * math.pi * 1.1
        r = .115 * math.sin(min(1, v * 1.25 + .08) * math.pi * .62) * (1 + .06 * math.sin(u * 17))
        return (x - .015 - math.cos(a) * r * 1.05 - .03 * v, y + math.sin(a) * r, z + .10 - v * .30)
    return [sheet(f, 110, 60, "laine", "burnous", .006, uv=(4.4, 5.6)), sheet(hood, 48, 26, "laine", "capuche", .006, uv=(1.4, 1.2)),
            tube([(x + .02, y, z + .06), (x - .06, y, z + .05), (x - .09, y, z + .09)], .008, "fer", 8), box((.02, .5, .08), (x + .005, y, z + .06), "bois_verni", bev=.006)]


def chair(loc, rot, fallen=False):
    o = [box((.40, .40, .025), (0, 0, .45), "bois_verni", bev=.008)]
    for a, b in ((-1, -1), (1, -1)):
        o.append(tube([(a * .17, b * .17, .44), (a * .19, b * .19, 0)], [.018, .013], "bois_verni", 8))
    for a in (-1, 1):
        o.append(tube(spline([(a * .19, .22, 0), (a * .175, .175, .44), (a * .175, .24, .92)], 5), .016, "bois_verni", 8))
    for z in (.62, .76, .88):
        o.append(box((.35, .014, .05), (0, .185 + (z - .44) * .13, z), "bois_verni", (math.radians(-8), 0, 0), .004))
    for a in (-1, 1):
        o.append(tube([(a * .18, -.18, .2), (a * .183, .2, .22)], .009, "bois_verni", 6))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z")
    if fallen:
        M = M @ Matrix.Translation((0, 0, .195)) @ Matrix.Rotation(math.radians(94), 4, "Y") @ Matrix.Translation((0, -.1, -.45))
    for q in o:
        q.data.transform(M)
    return o


# ------------------------------------------------------------------ salon
def salon():
    room("salon")
    x0, x1, y0, y1 = -5.35, -1.15, 3.0, 7.6
    o = []
    o.append(boxuv(sheet(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, 0), 20, 20, "granito", "sol")))
    o.append(boxuv(sheet(lambda u, v: (x1 + (x0 - x1) * u, y0 + (y1 - y0) * v, H), 20, 20, "enduit", "plafond")))
    o.append(slab((x1, y1, 0), (0, -1, 0), UP, y1 - y0, H, .02, "mur_s", [(y1 - 4.95, 0, y1 - 4.0, 2.1)], .3, 0, name="mur", seed=5))
    o.append(slab((x0, y0, 0), Y, UP, y1 - y0, H, .25, "mur_s", [(1.7, .95, 2.9, 2.15)], .3, .006, .9, name="mur", seed=6))
    o.append(slab((x1, y0, 0), (-1, 0, 0), UP, x1 - x0, H, .2, "mur_s", (), .3, .006, .9, name="mur", seed=7))
    o.append(slab((x0, y1, 0), X, UP, x1 - x0, H, .2, "mur_s", (), .3, .006, .9, name="mur", seed=8))
    # shuttered window: moonlight between slats
    for y in (4.72, 5.3, 5.88):
        o.append(box((.05, .05, 1.2), (x0 - .13, y, 1.55), "bois_vieux"))
    for z in (.97, 2.13):
        o.append(box((.05, 1.2, .05), (x0 - .13, 5.3, z), "bois_vieux"))
    for k in range(26):
        for y in (5.01, 5.59):
            if (k, y) in ((9, 5.01), (10, 5.01), (18, 5.59)):
                continue
            o.append(box((.055, .52, .006), (x0 - .13, y, 1.02 + k * .0425), "bois_vieux", (0, math.radians(38 + R.uniform(-6, 6)), 0), 0))
    # curtains
    def cur(side):
        def f(u, v):
            w = .42 * (1 - .28 * math.sin(v * math.pi) ** 2)
            return (x0 + .09 + .035 * math.sin(u * 40 + 1.5 * noise.noise(Vector((u * 4, v * 2, side)))) * (.6 + .4 * v), 5.3 + side * (.86 - u * w), 2.38 - 2.18 * v)
        return sheet(f, 90, 24, "velours", "rideau", .003, uv=(1.6, 4.4))
    o += [cur(-1), cur(1), tube([(x0 + .09, 4.3, 2.40), (x0 + .09, 6.3, 2.40)], .012, "cuivre", 10)]
    # benches around the walls
    def bench(cx, cy, l, rot, sd):
        q = [box((l, .72, .18), (0, 0, .09), "bois_verni", bev=.008)]
        q.append(pillow((l - .02, .74, .20), (0, 0, .27), "velours", puff=.18, wob=.012, seed=sd, sag=.035))
        n = int(l / .62)
        for i in range(n):
            if sd == 2 and i == 1:
                continue
            q.append(pillow((.58, .16, .44), (-l / 2 + (i + .5) * l / n, .27 + R.uniform(-.01, .01), .55), "velours", (math.radians(-12 + R.uniform(-5, 4)), R.uniform(-.06, .06), R.uniform(-.05, .05)), puff=.55, wob=.012, seed=sd + i))
        for w in q:
            w.data.transform(Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(rot, 4, "Z"))
        return q
    o += bench(-3.35, y1 - .40, 3.6, 0, 1) + bench(x0 + .40, 5.35, 2.7, math.radians(90), 2)
    # rug, low table, brass tray and tea
    o.append(sheet(lambda u, v: (-4.35 + 1.9 * u, 4.55 + 2.05 * v, .008 + .006 * noise.noise(Vector((u * 5, v * 6, 2))) + .05 * max(0, .06 - u) * (v > .7) * 8 * (v - .7)), 50, 60, "tapis", "tapis", .008, uv=(1, 1), rot=(0, 0, 0)))
    tx, ty = -3.4, 5.6
    o.append(lathe([(0, .27), (.40, .27), (.42, .28), (.42, .305), (.41, .315), (0, .315)], "bois_verni", 48, (tx, ty, 0)))
    for k in range(4):
        a = k * math.pi / 2 + .5
        o.append(tube([(tx + math.cos(a) * .28, ty + math.sin(a) * .28, .28), (tx + math.cos(a) * .31, ty + math.sin(a) * .31, 0)], [.022, .016], "bois_verni", 8))
    tz = .316
    o.append(lathe(prof([(0, .004), (.22, .004), (.27, .006), (.295, .022), (.30, .030), (.292, .026), (.268, .010), (.22, .008), (0, .008)], 3), "cuivre", 56, (tx, ty, tz)))
    pot = prof([(0, 0), (.05, 0), (.052, .008), (.045, .014), (.068, .05), (.070, .075), (.045, .115), (.036, .13), (.040, .134), (.02, .155), (.006, .165), (.010, .176), (0, .184)], 5)
    o += [lathe(pot, "argent", 32, (tx + .02, ty + .06, tz + .008)), tube(spline([(tx + .085, ty + .06, tz + .055), (tx + .125, ty + .06, tz + .075), (tx + .145, ty + .06, tz + .125), (tx + .165, ty + .06, tz + .135)], 5), [.013] * 5 + [.009] * 6 + [.006] * 5, "argent", 10),
          tube(spline([(tx - .02, ty + .06, tz + .125), (tx - .075, ty + .06, tz + .125), (tx - .085, ty + .06, tz + .07), (tx - .045, ty + .06, tz + .05)], 5), .0055, "argent", 8)]
    for a, up in ((.4, 1), (1.7, 1), (3.0, 1), (4.1, 0), (5.2, 1)):
        gx, gy = tx + math.cos(a) * .18, ty + math.sin(a) * .18
        g = prof([(0, .004), (.020, 0), (.021, .02), (.019, .035), (.027, .078), (.0255, .078), (.017, .035), (.017, .010), (0, .009)], 3)
        o.append(lathe(g, "verre", 20, (gx, gy, tz + (.008 if up else .034)), (0, 0 if up else math.radians(92), a)))
    # TV on its cabinet
    bx, by = -1.52, 6.55
    o += [box((.52, 1.05, .52), (bx, by, .28), "bois_verni", bev=.01), box((.02, .48, .40), (bx - .265, by - .255, .28), "bois_verni", bev=.008), box((.02, .48, .40), (bx - .265, by + .255, .28), "bois_verni", bev=.008)]
    for s in (-.05, .05):
        o.append(lathe([(0, .02), (.012, .018), (.010, 0)], "cuivre", 12, (bx - .275, by + s, .30), (0, math.radians(-90), 0)))
    o += [box((.42, .66, .50), (bx + .02, by, .80), "plastique_gris", bev=.02, seg=3), box((.03, .64, .48), (bx - .20, by, .80), "noir", bev=.014), box((.012, .10, .42), (bx - .218, by + .255, .80), "plastique_gris", bev=.004)]
    def scr(u, v):
        a, b = u * 2 - 1, v * 2 - 1
        k = 1 - .04 * (a * a + b * b)
        return (bx - .222 - .022 * (1 - .5 * (a * a + b * b)), by - .055 - a * .235 * k, .80 + b * .19 * k)
    o.append(sheet(scr, 16, 12, "ecran", "ecran"))
    for z in (.94, .88, .82):
        o.append(lathe([(0, .014), (.012, .013), (.013, 0)], "noir", 14, (bx - .224, by + .255, z), (0, math.radians(-90), 0)))
    o += [tube([(bx, by, 1.05), (bx - .1, by - .28, 1.52)], .0025, "argent", 5), tube([(bx, by, 1.05), (bx + .02, by + .24, 1.5)], .0025, "argent", 5), lathe([(0, .03), (.04, .02), (.05, 0)], "noir", 16, (bx, by, 1.05))]
    o.append(sheet(lambda u, v: (bx - .12 + .24 * u, by - .2 + .4 * v, 1.052 + .002 * math.sin(u * 30)), 10, 10, "laine", "napperon", .002))
    # sideboard with portraits
    sx, sy = -3.2, y0 + .24
    o += [box((1.5, .42, .86), (sx, sy, .47), "bois_verni", bev=.01), box((1.56, .46, .035), (sx, sy, .915), "bois_verni", bev=.01)]
    for i in range(3):
        o.append(box((.44, .02, .58), (sx - .48 + .48 * i, sy + .215, .38), "bois_verni", bev=.012))
        o.append(box((.44, .02, .14), (sx - .48 + .48 * i, sy + .215, .78), "bois_verni", bev=.01))
        o.append(lathe([(0, .02), (.012, .018), (.009, 0)], "cuivre", 12, (sx - .48 + .48 * i, sy + .225, .78), (math.radians(-90), 0, 0)))
    o += frame(.20, .27, (sx - .45, sy + .02, 1.09), math.radians(168), "photo2") + frame(.26, .34, (sx + .05, sy - .06, 1.13), math.radians(183), "photo1") + candle((sx + .42, sy + .03, .933), .09) + candle((sx + .50, sy - .03, .933), .05)
    o += [lathe(prof([(0, 0), (.05, 0), (.085, .07), (.075, .15), (.035, .20), (.045, .235), (.038, .232), (.028, .20), (0, .19)], 5), "poterie", 36, (sx - .15, sy + .05, .933), uvwrap=1)]
    o += frame(.55, .72, (sx, y0 + .008, 1.88), math.radians(180), "photo3", "bois_verni", .03)
    # stopped clock
    o += [lathe([(0, .03), (.15, .03), (.16, .02), (.16, 0)], "bois_verni", 40, (-4.6, y0 + .01, 1.95), (math.radians(-90), 0, 0)), lathe([(0, .032), (.135, .032)], "email", 40, (-4.6, y0 + .01, 1.95), (math.radians(-90), 0, 0)),
          box((.008, .003, .09), (-4.6 + .025, y0 + .045, 1.95 + .035), "noir", (0, .6, 0), 0), box((.006, .003, .12), (-4.6 - .03, y0 + .045, 1.95 + .045), "noir", (0, -.6, 0), 0)]
    o += chair((-1.9, 3.75, 0), .7)
    o += bulb(-3.3, 5.3, H, .35, "ampoule_morte") + switch((x1 - .003, 3.72, 1.2), math.radians(-90 + 180)) 
    return o


# ------------------------------------------------------------------ axxam
FZ = -.16                      # floor of the old house
EAVE, RIDGE = 2.45, 4.15
AX0, AX1, AY0, AY1 = -4.3, 3.2, 11.6, 18.5
AYM = (AY0 + AY1) / 2


def roof(y):
    t = 1 - abs(y - AYM) / (AYM - AY0)
    return EAVE + (RIDGE - EAVE) * t


def akufi(loc, w, h, rot=0, sd=0, lid=True):
    """Ikufan: person-high square storage jars in raw clay with raised relief."""
    p = prof([(.0, 0), (w * .40, 0), (w * .46, .05), (w * .50, h * .35), (w * .50, h * .72), (w * .43, h * .90), (w * .30, h * .97), (w * .31, h), (w * .27, h), (w * .26, h * .95), (0, h * .93)], 7)
    o = [lathe(p, "argile", 72, square=5, wob=.022, seed=sd, name="akufi")]
    def surf(a, z, off=.004):
        r = 0
        for (r0, z0), (r1, z1) in zip(p, p[1:]):
            if z0 <= z <= z1 and r1 > .2 * w:
                r = r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
                break
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** 5 + abs(s) ** 5) ** (-.2)
        q = Vector((c * r * k, s * r * k, z))
        q += noise.turbulence_vector(q * (2.2 / max(max(t[0] for t in p), .05) * .4) + Vector((sd, sd * 1.7, -sd)), 3, False) * .022
        return q + Vector((c, s, 0)) * off
    q = math.pi / 4
    for k in range(4):                               # each face: chevrons, lozenge, breasts and belt
        A = k * 2 * q
        def L(pts, r=.010, n=9):
            path = []
            for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
                path += [surf(A + a0 * q + (a1 - a0) * q * t / n, (z0 + (z1 - z0) * t / n) * h) for t in range(n)]
            path.append(surf(A + pts[-1][0] * q, pts[-1][1] * h))
            o.append(tube(path, r, "argile", 7, wob=.25))
        L([(-.95, .80), (0, .80), (.95, .80)], .013)
        L([(-.95, .30), (0, .30), (.95, .30)], .013)
        if (k + sd) % 2 < 1:
            L([(-.8, .33), (-.4, .52), (0, .33), (.4, .52), (.8, .33)]); L([(-.8, .40), (-.4, .59), (0, .40), (.4, .59), (.8, .40)])
        else:
            L([(0, .34), (.55, .55), (0, .76), (-.55, .55), (0, .34)]); L([(0, .44), (.28, .55), (0, .66), (-.28, .55), (0, .44)])
        for a in (-.45, .45):
            o.append(lathe(prof([(0, .035), (.022, .026), (.036, 0)], 4), "argile", 14, surf(A + a * q, .70 * h, 0), (0, math.radians(90), A)))
    if lid:
        o.append(lathe(prof([(0, .05), (.02, .05), (.024, .03), (w * .24, .022), (w * .30, .008), (w * .30, 0)], 3), "bois_vieux", 32, (0, 0, h), wob=.006, seed=sd))
    for t in o:
        t.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z"))
    return o


def jar(loc, s=1.0, rot=0.0, tip=0.0, broken=False):
    """Painted water jar with two handles."""
    p = prof([(0, 0), (.06, 0), (.065, .01), (.13, .12), (.165, .25), (.14, .36), (.07, .43), (.052, .50), (.062, .545), (.052, .545), (.042, .50), (.055, .43), (0, .40)], 6)
    o = [lathe(p, "poterie", 48, uvwrap=1, wob=.004, seed=s * 7)]
    for k in (-1, 1):
        o.append(tube(spline([(k * .05, 0, .49), (k * .13, 0, .50), (k * .175, 0, .40), (k * .150, 0, .31)], 6), .012, "argile", 9, flat=1.5))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(tip, 4, "Y") @ Matrix.Scale(s, 4)
    for t in o:
        t.data.transform(M)
    return o


def bowl(loc, r, h, mat="poterie", rot=(0, 0, 0)):
    p = prof([(0, 0), (r * .45, 0), (r * .5, h * .12), (r * .85, h * .6), (r, h), (r * .95, h), (r * .8, h * .62), (r * .45, h * .22), (0, h * .16)], 5)
    return [lathe(p, mat, 44, loc, rot, uvwrap=1 if mat == "poterie" else None, wob=.003, seed=loc[0])]


def rafter(a, b, r, sd):
    a, b = Vector(a), Vector(b)
    n = 16
    return tube([a.lerp(b, i / n) + noise.noise_vector(Vector((i * .35, sd, 0))) * r * .8 for i in range(n + 1)], [r * (1.05 - .2 * i / n + .08 * noise.noise(Vector((i, sd, 5)))) for i in range(n + 1)], "bois_vieux", 12, wob=.22)


def axxam():
    room("axxam")
    o = []
    # floors: living part, then the stable a step lower on the left
    hx, hy = 1.25, 14.7                              # hearth
    def fl(u, v):
        x, y = -2.1 + (AX1 + .1 + 2.1) * u, AY0 - .55 + (AY1 - AY0 + .6) * v
        d = math.hypot(x - hx, y - hy)
        z = FZ + .018 * noise.noise(Vector((x, y, 0))) + .012 * noise.noise(Vector((x * 3, y * 3, 4))) - .11 * max(0, 1 - (d / .33) ** 4) ** .8
        return (x, y, z)
    o.append(boxuv(sheet(fl, 110, 140, "terre_battue", "sol")))
    o.append(boxuv(sheet(lambda u, v: (AX0 - .1 + 2.25 * u, AY0 - .1 + (AY1 - AY0 + .2) * v, FZ - .5 + .03 * noise.noise(Vector((u * 5, v * 14, 0)))), 30, 80, "pierre", "sol_etable")))
    # walls
    o.append(slab((AX0, AY1, FZ - .55), X, UP, AX1 - AX0, EAVE - FZ + .75, .5, "chaux", (), .13, .05, 1.1, name="mur_fond", seed=11))
    o.append(slab((AX1, AY0, FZ - .55), (-1, 0, 0), UP, AX1 - AX0, EAVE - FZ + .75, .06, "chaux", [(AX1 - .53, 0, AX1 + .53, 1.86 - FZ + .55)], .13, .03, 1.1, name="mur_porte", seed=12))
    gh = RIDGE - FZ + .75
    topf = lambda u: roof(AY0 + u) - FZ + .75 + .1
    o.append(slab((AX1, AY1, FZ - .55), (0, -1, 0), UP, AY1 - AY0, gh, .5, "chaux", [(2.9, 2.75, 3.25, 3.25)], .13, .05, 1.1, top=lambda u: min(gh, roof(AY1 - u) - FZ + .75), name="pignon", seed=13))
    o.append(slab((AX0, AY0, FZ - .55), Y, UP, AY1 - AY0, gh, .5, "pierre", (), .13, .06, 1.5, top=lambda u: min(gh, roof(AY0 + u) - FZ + .75), name="pignon_etable", seed=14))
    # roof: reeds on rafters on three trunks
    for s, ya, yb in ((0, AY0 - .2, AYM), (1, AYM, AY1 + .2)):
        def rf(u, v, ya=ya, yb=yb):
            y = ya + (yb - ya) * v
            x = AX1 + .3 - (AX1 - AX0 + .6) * u
            return (x, y, roof(y) + .10 + .025 * noise.noise(Vector((x * 1.3, y * 1.3, 0))))
        sl = math.hypot(AYM - AY0 + .2, RIDGE - EAVE)
        o.append(sheet(rf, 60, 30, "roseaux", "toit", uv=(8.1 / .6, sl / .6)))
    for i in range(17):
        x = AX0 + .2 + i * .445
        for ya, sgn in ((AY0 - .1, 1), (AY1 + .1, -1)):
            o.append(rafter((x, ya, roof(ya) + .04), (x + R.uniform(-.04, .04), AYM + sgn * .06, RIDGE + .05), .042, i * 3 + sgn))
    o.append(rafter((AX0 - .2, AYM, RIDGE - .16), (AX1 + .2, AYM + .05, RIDGE - .14), .15, 40))
    for y in (AY0 + 1.75, AY1 - 1.75):
        o.append(rafter((AX0 - .2, y, roof(y) - .12), (AX1 + .2, y, roof(y) - .10), .10, 41 + y))
    # forked posts carrying the ridge
    for px in (-2.05, 1.9):
        base = FZ - (.5 if px < -2 else .02)
        pts = [Vector((px, AYM, base)).lerp(Vector((px + .05, AYM, RIDGE - .62)), i / 12) + noise.noise_vector(Vector((i * .4, px, 1))) * .035 for i in range(13)]
        o.append(tube(pts, [.15 - .003 * i for i in range(13)], "bois_vieux", 18, wob=.25))
        for s in (-1, 1):
            o.append(tube(spline([pts[-2], pts[-1] + Vector((0, s * .08, .12)), pts[-1] + Vector((0, s * .22, .44)), pts[-1] + Vector((0, s * .25, .66))], 5), [.115] * 6 + [.09] * 5 + [.07] * 5, "bois_vieux", 14, wob=.25))
        o.append(lathe(prof([(0, .06), (.17, .06), (.24, .03), (.26, 0)], 3), "pierre", 16, (px, AYM, base), wob=.03))
    # low partition with manger openings, jars standing on it, loft above the stable
    o.append(slab((-2.08, AY1, FZ - .55), (0, -1, 0), UP, AY1 - AY0 - 1.5, 1.35, .34, "chaux", [(.7, .62, 1.25, 1.02), (1.75, .62, 2.3, 1.02), (4.15, .62, 4.7, 1.02)], .11, .035, 1.7, .03, name="muret", seed=15))
    # the jars sit on the living side of the partition top
    for y, w, h, s in ((17.75, .62, 1.18, 1), (16.95, .66, 1.32, 2), (14.0, .60, 1.12, 3), (13.3, .56, .98, 4)):
        o += akufi((-2.25, y, FZ + .78), w, h, R.uniform(-.06, .06), s, lid=s != 3)
    for i in range(12):
        y = AY0 + .1 + i * (AY1 - AY0 - .2) / 11
        o.append(rafter((AX0 - .1, y, 2.0), (-1.92, y + R.uniform(-.03, .03), 2.02), .045, 60 + i))
    for i in range(8):
        o.append(box((.27, AY1 - AY0 - .1, .03), (AX0 + .18 + i * .29, (AY0 + AY1) / 2, 2.075 + R.uniform(0, .008)), "bois_vieux", (0, R.uniform(-.02, .02), R.uniform(-.004, .004)), .005))
    o += jar((-2.5, 12.5, 2.09), .95, 1) + jar((-2.45, 15.9, 2.09), 1.1, 2.2) + jar((-2.6, 16.4, 2.09), .8, .4)
    o += [pillow((.7, .45, .4), (-2.7, 13.4, 2.28), "laine", (0, 0, .5), .35, .03, 3), pillow((.6, .42, .34), (-2.8, 14.1, 2.25), "laine", (0, .1, 1.2), .35, .03, 5)]
    # ladder to the loft
    for s in (-.19, .19):
        o.append(rafter((-1.55, 12.35 + s, FZ), (-2.0, 12.35 + s, 2.45), .028, 80 + s * 10))
    for i in range(7):
        t = (i + .7) / 8
        o.append(rafter((-1.55 - .45 * t, 12.12, FZ + (2.45 - FZ) * t), (-1.55 - .45 * t, 12.58, FZ + (2.45 - FZ) * t + R.uniform(-.015, .015)), .017, 90 + i))
    # hearth: rim, three stones, ash, embers, logs, pot
    rim = [(hx + math.cos(a) * (.37 + .015 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0)))), hy + math.sin(a) * .37, FZ + .015) for a in [i * math.tau / 40 for i in range(41)]]
    o.append(tube(rim, .045, "argile", 10, cap=False, wob=.3))
    o.append(boxuv(sheet(lambda u, v: (hx + (u - .5) * .66, hy + (v - .5) * .66, FZ - .14 + .10 * math.exp(-(((u - .5) ** 2 + (v - .5) ** 2) / .06)) + .014 * noise.noise(Vector((u * 14, v * 14, 1)))), 40, 40, "cendre", "cendre")))
    for k in range(3):
        a = k * math.tau / 3 + .5
        o.append(lathe(prof([(0, .20), (.035, .195), (.055, .15), (.065, .05), (.075, 0)], 5), "argile", 18, (hx + math.cos(a) * .19, hy + math.sin(a) * .19, FZ - .08), wob=.012, seed=k))
    for k in range(5):
        a = k * 1.27 + .2
        d = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((hx, hy, FZ - .02))
        o.append(rafter(c + d * .05 + Vector((0, 0, .02)), c + d * R.uniform(.34, .52) + Vector((0, 0, .07)), R.uniform(.018, .030), 100 + k))
        o[-1].data.materials[0] = material("charbon") if k < 3 else o[-1].data.materials[0]
    for k in range(46):
        a, r = R.random() * 6.28, abs(R.gauss(0, .085))
        o.append(debris((hx + math.cos(a) * r, hy + math.sin(a) * r, FZ - .03 - r * .3), R.uniform(.010, .026), "braise" if R.random() < .75 else "charbon"))
        o[-1].data.transform(Matrix.Translation((0, 0, 0)))
    o.append(lathe(prof([(0, .14), (.09, .145), (.125, .19), (.14, .25), (.115, .30), (.10, .315), (.108, .33), (.098, .33), (.09, .31), (0, .30)], 5), "charbon", 40, (hx + .10, hy + .66, FZ - .14), wob=.004))
    # loom against the far wall, facing the door
    ly, lx0, lx1 = 17.35, -1.15, 1.15
    for x in (lx0, lx1):
        o.append(rafter((x, ly, FZ - .02), (x, ly + .02, 2.38), .055, 120 + x))
    o += [rafter((lx0 - .2, ly, FZ + .22), (lx1 + .2, ly, FZ + .22), .055, 122), rafter((lx0 - .22, ly, 2.12), (lx1 + .22, ly, 2.13), .058, 123), rafter((lx0 - .1, ly - .07, 1.30), (lx1 + .1, ly - .07, 1.31), .016, 124), rafter((lx0 - .05, ly + .05, 1.46), (lx1 + .05, ly + .05, 1.45), .018, 125)]
    zc = .66
    o.append(sheet(lambda u, v: (lx0 + .14 + (lx1 - lx0 - .28) * u, ly + .006 * noise.noise(Vector((u * 6, v * 3, 0))) - .012 * math.sin(v * 3), FZ + .26 + (zc - FZ - .26 + .025 * noise.noise(Vector((u * 9, 0, 3)))) * v), 40, 20, "tapis", "tissage", .007, uv=(1, .32)))
    nt = 168
    for i in range(nt):
        if R.random() < .05:
            continue
        x = lx0 + .15 + (lx1 - lx0 - .30) * i / (nt - 1)
        loose = R.random() < .05
        s = (-1) ** i
        cut = R.uniform(1.0, 1.9) if loose else 2.1
        path = [(x, ly, zc - .02), (x + R.uniform(-.002, .002), ly + s * .004, 1.0), (x, ly - .012 * s, 1.31), (x, ly + .01 * s, 1.46), (x, ly, cut)]
        if loose:
            path = [(x, ly, zc - .02), (x + .01, ly - .03, zc + .10), (x + .03, ly - .07, zc + .02), (x + .035, ly - .08, zc - R.uniform(.1, .3))]
        o.append(tube(path, .0016, "fil", 3, cap=False))
    for i in range(7):                               # wool hanks hanging from the top beam
        x = lx0 + .1 + R.random() * 2.1
        l = R.uniform(.2, .45)
        o.append(tube(spline([(x, ly - .06, 2.13), (x + .01, ly - .075, 2.13 - l * .5), (x, ly - .07, 2.13 - l)], 5), [.008, .012, .016, .02, .022, .024, .024, .024, .022, .018, .008], R.choice(["laine", "tapis", "laine"]), 9, wob=.4))
    # bench along the right wall and what stands on it
    o.append(slab((AX1 - .62, 18.2, FZ - .05), (0, -1, 0), UP, 3.2, .47, .75, "argile", (), .12, .025, 1.5, .03, name="banquette", seed=16))
    bz = FZ + .42
    o += jar((2.88, 17.8, bz), .9, .3) + jar((2.85, 17.25, bz), 1.05, 1.2) + bowl((2.85, 16.75, bz), .16, .10) + bowl((2.85, 16.75, bz + .035), .14, .09) + oil_lamp((2.80, 16.35, bz), math.pi, 3, 1.5) + jar((2.9, 15.75, bz), .7, 2.0)
    o += candle((2.72, 16.10, bz), .12) + candle((2.77, 16.02, bz), .07)
    # floor: millstone, wooden dish, jars, chest, sheepskin, basket
    o += [lathe(prof([(0, .07), (.05, .07), (.06, .10), (.20, .095), (.225, .07), (.225, 0)], 3), "pierre", 36, (2.45, 13.6, FZ + .09), wob=.006), lathe(prof([(0, .10), (.23, .10), (.26, .07), (.27, 0)], 3), "pierre", 36, (2.45, 13.6, FZ), wob=.01), tube([(2.60, 13.6, FZ + .18), (2.60, 13.6, FZ + .30)], .014, "bois_vieux", 8)]
    o += bowl((.45, 14.1, FZ + .01), .27, .10, "bois_vieux", (.0, .04, 0)) + jar((2.75, 12.3, FZ), 1.25, .8) + jar((2.35, 12.05, FZ), 1.0, 2.0) + jar((-.95, 15.6, FZ + .13), .85, .9, math.radians(97)) + bowl((1.85, 14.35, FZ + .01), .11, .07) + oil_lamp((.62, 14.75, FZ), 2.4, 1, 1.0)
    o += chest((2.75, 14.75, FZ), math.radians(90))
    def fleece(u, v):
        a, r = u * math.tau, v
        k = 1 + .16 * math.sin(a * 2 + .5) + .10 * math.sin(a * 4)
        x, y = math.cos(a) * r * .62 * k, math.sin(a) * r * .42 * k
        return (.15 + x, 13.3 + y, FZ + .02 + .045 * (1 - r ** 6) + .016 * noise.noise(Vector((x * 11, y * 11, 0))) + .006 * noise.noise(Vector((x * 34, y * 34, 0))))
    o.append(boxuv(sheet(fleece, 110, 34, "peau_mouton", "toison")))
    # strings of garlic, peppers and herbs under the beams
    for x, y, m, n, s in ((.9, 13.35, "ail", 22, .021), (1.15, 13.35, "piment", 46, .012), (-.6, 13.35, "piment", 40, .012), (2.4, 13.35, "ail", 18, .021)):
        zt = roof(13.35) - .2
        for i in range(n):
            z = zt - .15 - i * (.030 if m == "ail" else .014)
            a = i * 2.4
            if m == "ail":
                o.append(lathe(prof([(0, -s), (s, -.2 * s), (.5 * s, s), (.12 * s, 1.8 * s)], 3), m, 8, (x + math.cos(a) * .022, y + math.sin(a) * .022, z), (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)))
            else:
                d = Vector((math.cos(a), math.sin(a), 0))
                o.append(tube([Vector((x, y, z)), Vector((x, y, z)) + d * .03 + Vector((0, 0, -.005)), Vector((x, y, z)) + d * .055 + Vector((0, 0, -.045))], [.006, .009, .002], m, 5))
        o.append(tube([(x, y, zt + .1), (x, y, zt - .7)], .003, "fil", 4))
    # window slit bars, stones, straw heap in the stable
    o.append(boxuv(sheet(lambda u, v: (AX0 + .1 + 1.5 * u, 16.4 + 1.9 * v, FZ - .52 + .28 * math.sin(u * math.pi) ** .6 * math.sin(v * math.pi) ** .6 * (1 + .35 * noise.noise(Vector((u * 7, v * 7, 0)))) + .02 * noise.noise(Vector((u * 40, v * 40, 0)))), 60, 60, "peau_mouton", "paille")))
    for i in range(60):
        s = R.uniform(.008, .035)
        o.append(debris((R.uniform(-1.8, 3.0), R.choice((AY0 + .12, AY1 - .1, R.uniform(12, 18))) + R.uniform(-.05, .05), FZ + s * .3), s, "pierre" if R.random() < .5 else "chaux"))
    return o


def chest(loc, rot):
    """Carved dowry chest."""
    w, d, h = 1.15, .46, .48
    o = [box((w, d, h), (0, 0, .16 + h / 2), "bois_vieux", bev=.008), box((w + .06, d + .05, .045), (0, 0, .16 + h + .025), "bois_vieux", bev=.010)]
    for a in (-1, 1):
        for b in (-1, 1):
            o.append(box((.09, .07, .18), (a * (w / 2 - .05), b * (d / 2 - .04), .09), "bois_vieux", bev=.008))
    for i in range(3):
        cx = -w / 3 + i * w / 3
        o += rosette((cx, d / 2 + .002, .16 + h / 2), .15, "Y")
        o.append(box((.012, .02, h - .04), (cx + w / 6, d / 2, .16 + h / 2), "bois_vieux", bev=.003)) if i < 2 else None
    for q in o:
        q.data.transform(Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot, 4, "Z"))
    return o


def rosette(c, r, axis="Y", k=.005):
    """Chip-carved star rosette facing -Y or +Y."""
    o = []
    def P(a, q, off=.004):
        return Vector((c[0] + math.cos(a) * q, c[1] + (off if axis == "Y" else -off), c[2] + math.sin(a) * q))
    for q in (r, r * .82):
        o.append(tube([P(i * math.tau / 32, q) for i in range(33)], k, "bois_vieux", 6, cap=False))
    for j in range(6):
        a = j * math.tau / 6
        pts = [P(a - .52 * math.sin(t * math.pi) * (1 if t < 2 else 0) * .55, r * .80 * t) for t in [i / 8 for i in range(9)]]
        pt2 = [P(a + .52 * math.sin(t * math.pi) * .55, r * .80 * t) for t in [i / 8 for i in range(9)]]
        o += [tube(pts, k * .9, "bois_vieux", 6), tube(pt2, k * .9, "bois_vieux", 6)]
    return o


# ------------------------------------------------------------------ things that move or can be picked up
def dynamic():
    out = []
    room("dyn")
    # old door: origin on the hinge (left jamb), leaf along +X
    w, h = .96, 1.80
    o = []
    for i in range(4):
        o.append(box((w / 4 - .004, .05, h + R.uniform(-.012, .012)), (w * (i + .5) / 4, 0, h / 2), "bois_vieux", bev=.006, wob=.004))
    for z in (.24, .98, 1.60):
        o.append(box((w - .03, .035, .11), (w / 2, .04, z), "bois_vieux", bev=.008, wob=.005))
    o += rosette((w / 2, -.027, 1.34), .27, "-Y", .010) + rosette((w / 2, -.027, .50), .22, "-Y", .009)
    for z in (.92, 1.0):
        zz = [(.05 + (w - .1) * k / 16, -.028, z + (.045 if k % 2 else -.02)) for k in range(17)]
        o.append(tube(zz, .009, "bois_vieux", 6))
    for z in (.16, 1.68, .80, 1.06):
        o.append(box((w - .06, .022, .026), (w / 2, -.030, z), "bois_vieux", bev=.004))
    for z in (.24, .98, 1.60):
        for x in (.07, .19, .30, .42, .54, .66, .78, .89):
            o.append(lathe([(0, .012), (.007, .010), (.012, 0)], "fer", 8, (x, -.024, z), (math.radians(90), 0, 0)))
    ring = [(w - .11 + math.cos(a) * .045, -.050 + .004 * math.sin(a), .93 + math.sin(a) * .045) for a in [i * math.tau / 20 for i in range(21)]]
    o += [tube(ring, .007, "fer", 8, cap=False), lathe([(0, .03), (.012, .028), (.03, 0)], "fer", 14, (w - .11, -.026, .975), (math.radians(90), 0, 0)), box((.05, .008, .11), (w - .11, -.026, .80), "fer", bev=.003), box((.010, .004, .03), (w - .11, -.031, .80), "noir", bev=0)]
    out.append(join(o, "porte_ancienne"))
    # key
    k = [tube([(math.cos(a) * .018, math.sin(a) * .018, 0) for a in [i * math.tau / 16 for i in range(17)]], .004, "fer", 6, cap=False), tube([(.018, 0, 0), (.13, 0, 0)], .0045, "fer", 8), box((.022, .026, .005), (.115, .014, 0), "fer", bev=.001), box((.008, .034, .005), (.092, .012, 0), "fer", bev=.001)]
    out.append(join(k, "cle"))
    # bracelets: the pair of the tale, open cuffs with studs
    b = []
    for j, (dz, r0) in enumerate(((0, .034), (.017, .033))):
        pr = [(r0, -.007), (r0 + .0022, -.007), (r0 + .0034, 0), (r0 + .0022, .007), (r0, .007), (r0, -.007)]
        b.append(lathe(pr, "argent", 64, (0, 0, .008 + dz), (.12 * j, .06 * j, j * .8)))
        for i in range(16):
            a = i * math.tau / 16
            b.append(lathe([(0, .0022), (.0020, .0014), (.0028, 0)], "argent" if i % 4 else "piment", 8, ((r0 + .003) * math.cos(a), (r0 + .003) * math.sin(a), .008 + dz), (0, math.radians(90), a)))
    out.append(join(b, "bracelets"))
    # note
    out.append(join([sheet(lambda u, v: ((u - .5) * .148, (v - .5) * .21, .001 + .004 * math.sin(u * 5) * v + .006 * max(0, u - .8) * 5 * v), 14, 18, "papier", "lettre")], "lettre"))
    # salt line across the threshold
    sel = []
    for i in range(420):
        x = R.uniform(-.50, .50)
        s = R.uniform(.0015, .005)
        sel.append(debris((x, 10.86 + R.gauss(0, .018) + .012 * math.sin(x * 7), .002), s, "sel"))
    sel.append(sheet(lambda u, v: (-.5 + u, 10.86 + (v - .5) * .075 * (.7 + .5 * noise.noise(Vector((u * 14, 0, 0)))) + .012 * math.sin((-.5 + u) * 7), .001 + .010 * math.sin(v * math.pi) * (.6 + .6 * noise.noise(Vector((u * 30, v * 3, 0))))), 90, 8, "sel", "sel"))
    out.append(join(sel, "sel"))
    return out


# ------------------------------------------------------------------ assembly
def unwrap2(o):
    """Second UV set, unique, for the light map."""
    me = o.data
    l2 = me.uv_layers.new(name="LM")
    me.uv_layers.active = l2
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0012, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers["UVMap"].active_render = True


def clean(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bm.to_mesh(o.data); bm.free()


if __name__ == "__main__":
    reset()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build")
    os.makedirs(out, exist_ok=True)
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else ["couloir", "salon", "axxam"]
    for r in only:
        R.seed(3); random.seed(3)
        o = join(globals()[r](), "s_" + r)
        clean(o)
        unwrap2(o)
        print(r, len(o.data.polygons), "tris", len(o.data.materials), "mats", flush=True)
    dyn = dynamic()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "level_%s.blend" % "_".join(only) if len(only) < 3 else os.path.join(out, "level.blend")))
