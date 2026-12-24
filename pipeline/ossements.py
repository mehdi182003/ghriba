"""Human bones by distance fields, life size in metres. Skull: face towards -Y, Z up, origin under the middle of the skull base. Long bones: along Z from 0."""
import atelier, bl, textures_sous_sol
from textures_maison import TAILLE_M
from rustique import *
from formes import *

OS = "os_ancien"
TAILLE_M.update(crane_ancien=1.0, ossuaire_os=1.20); SIZE.update(TAILLE_M); atelier.SIZE.update(TAILLE_M)
def ouv(d, q, k): return scut(d, q, k)


def champ_crane(x, y, z, dents=0xBADDAF3, use=1.0):
    d = ellips(x, y, z, (0, .020, .080), (.0680, .0915, .0650)); d = sunion(d, ellips(x, y, z, (0, -.040, .080), (.049, .043, .050)), .022); d = sunion(d, ellips(x, y, z, (0, .062, .050), (.050, .046, .040)), .02); ax = np.abs(x)
    d = sunion(d, rbox(ax, y, z, (0, -.058, .019), (.036, .026, .036), .016), .016); d = sunion(d, capsule(ax, y, z, (.010, -.079, .061), (.046, -.066, .057), .0085, .0075), .010); d = ouv(d, ellips(ax, y, z, (.082, -.032, .066), (.020, .036, .032)), .014)
    d = sunion(d, capsule(ax, y, z, (.030, -.070, .024), (.056, -.048, .030), .0095, .0060), .010); d = np.minimum(d, sunion(capsule(ax, y, z, (.056, -.048, .030), (.0655, -.018, .033), .0056, .0042), capsule(ax, y, z, (.0655, -.018, .033), (.062, .012, .037), .0042, .0050), .006)); d = sunion(d, capsule(ax, y, z, (.053, .030, .022), (.050, .034, .004), .0085, .0055), .010)
    d = ouv(d, ellips(ax, y, z, (.0205, -.086, .0435), (.0180, .034, .0160)), .004); d = ouv(d, ellips(ax, y, z, (.0085, -.092, .0140), (.0088, .028, .0140)), .003); d = ouv(d, ellips(x, y, z, (0, -.094, .029), (.0070, .024, .0130)), .003); d = sunion(d, capsule(x, y, z, (0, -.081, .048), (0, -.0925, .036), .0052, .0032), .005); d = np.minimum(d, capsule(x, y, z, (0, -.080, .010), (0, -.078, .030), .0014))
    d = ouv(d, ellips(x, y, z, (0, .030, .010), (.0165, .0190, .022)), .004); d = ouv(d, ellips(x, y, z, (0, -.050, -.008), (.0200, .030, .012)), .006)
    t = np.arctan2(ax, -(y + .046)); r = np.hypot(ax / .0285, (y + .046) / .036); arc = np.maximum(np.abs(r - 1) * .030 - .0050, np.maximum(np.abs(z + .008) - .0085, y + .034)); d = sunion(d, arc, .006)
    for i in range(16):                                                      # upper teeth, some of them gone
        a = (i - 7.5) / 7.5 * 1.36; c = (.0285 * math.sin(a), -.046 - .036 * math.cos(a)); g = abs(i - 7.5) > 3.8
        d = np.minimum(d, rbox(x, y, z, (c[0], c[1] - .0010, -.0195 + .0006 * (i % 3)), (.0038 if g else .0030, .0040 if g else .0028, .0062), .0022)) if dents >> i & 1 else ouv(d, capsule(x, y, z, (c[0], c[1], -.021), (c[0], c[1], -.009), .0024), .001)
    s = np.abs(x + .004 * np.sin(z * 260)) ; d = d + .0009 * np.exp(-(s / .0011) ** 2) * (z > .10) * (y > -.02); s2 = np.abs(y + .012 + .004 * np.sin(x * 240)); return d + .0009 * np.exp(-(s2 / .0011) ** 2) * (z > .10) + use * (.0009 * bruit(x, y, z, 60) + .0005 * bruit(x, y, z, 190, 1))


def poly2(u, v, P):
    """Signed distance to a closed polygon, inside negative."""
    P = np.asarray(P, F); d = np.full(np.broadcast(u, v).shape, 1e9, F); s = np.ones_like(d)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; wu, wv = u - a[0], v - a[1]; t = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * t) ** 2 + (wv - e[1] * t) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wv > e[1] * wu; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


PIVOT = (0, .004, .030)                                                         # hinge of the jaw, in the frame of the skull
RAMUS = [(-.0170, .0290), (-.0125, .0285), (-.0100, .0185), (-.0055, .0150), (-.0010, .0170), (.0010, .0290), (.0065, .0300), (.0090, .0240), (.0072, .0050), (.0085, -.0150), (.0095, -.0330), (.0030, -.0440), (-.0120, -.0520), (-.0230, -.0420), (-.0205, -.0180), (-.0195, .0050)]


def mandibule(tris=1100, graine=0, pas=.0022):
    """Lower jaw, closed, in the frame of the skull: horseshoe body leaning inwards, flat rising branch with its two horns, chin, teeth."""
    dents = random.Random(graine + 5).getrandbits(16) | 0x0C30
    def f(x, y, z):
        ax = np.abs(x); h = np.clip((z + .064) / .030, 0, 1); t = np.clip(np.arctan2(ax, -(y + .030)), 0, 1.62); a, b = .0475 - .0085 * h * np.clip(t / 1.2, 0, 1), .0520 - .0010 * h; cx, cy = a * np.sin(t), -.030 - b * np.cos(t); arr = np.clip((y + .030) / .024, 0, 1); arc = np.where(y > -.030, np.abs(ax - a - .0010 * arr), np.hypot(ax - cx, y - cy)); zc = -.0480 + .0030 * np.clip(t - .6, 0, 1) + .0040 * arr; hh = .0158 - .0014 * np.clip(t, 0, 1)
        d = np.maximum((np.sqrt((arc / .0062) ** 2 + (np.abs((z - zc) / hh) ** 2.6)) - 1) * .0062, y + .004); d = sunion(d, ellips(x, y, z, (0, -.0835, -.0575), (.0150, .0060, .0075)), .007); d = sunion(d, ellips(ax, y, z, (.0125, -.0815, -.0605), (.0065, .0055, .0050)), .006)
        xr = .0465 + .0050 * np.clip((z + .040) / .070, 0, 1); br = poly2(y, z, RAMUS); q = np.maximum(br + .0014, np.abs(ax - xr) - .0018 - .0008 * np.clip(-br / .008, 0, 1)); d = sunion(d, q - .0008, .0055)
        d = sunion(d, ellips(ax, y, z, (.0525, .0040, .0300), (.0092, .0042, .0044)), .004); d = ouv(d, ellips(ax, y, z, (.0245, -.0755, -.0490), (.0030, .0035, .0018)), .0012); d = ouv(d, ellips(ax, y, z, (.0425, -.0030, -.0120), (.0030, .0034, .0040)), .0015)
        for i in range(14):                                                    # lower teeth; an empty socket where one is gone
            g = (i - 6.5) / 6.5 * 1.22; m = abs(i - 6.5) > 3.6; c = (.0385 * math.sin(g), -.034 - .0470 * math.cos(g)); u, w = (x - c[0]) * math.cos(g) + (y - c[1]) * math.sin(g) * (1 if True else 0), -(x - c[0]) * math.sin(g) + (y - c[1]) * math.cos(g)
            d = np.minimum(d, rbox(u, w, z, (0, 0, -.0315 + .0005 * (i % 3)), (.0042 if m else .0026, .0040 if m else .0026, .0062), .0019)) if dents >> i & 1 else ouv(d, capsule(x, y, z, (c[0], c[1], -.030), (c[0], c[1], -.040), .0023), .001)
        return d + .0006 * bruit(x, y, z, 70) + .0003 * bruit(x, y, z, 210, 1)
    o = solide(f, (-.066, -.098, -.070), (.066, .016, .038), pas, OS, tris, "mandibule"); boxuv(o, SIZE[OS] * 1.5); l = o.data.uv_layers.active.data; q = np.empty(len(l) * 2, np.float32); l.foreach_get("uv", q); q = q.reshape(-1, 2)[:, ::-1]                  # cracks along the jaw
    if tris > 5000:                                                            # the one in hand: smooth bone, from a plain part of the painted skulls
        vi = np.empty(len(l), np.int32); o.data.loops.foreach_get("vertex_index", vi); c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3)[vi]; ax = np.abs(c[:, 0]); s_ = np.where(c[:, 1] > -.030, .0475 * PI / 2 + c[:, 1] + .030, .0475 * np.arctan2(ax, -(c[:, 1] + .030))); q = np.stack([.777 + s_ * 1.35, .313 + (c[:, 2] + .066) * 1.25], 1).astype(np.float32)
    l.foreach_set("uv", q.ravel()); return o


def machoire(angle=0.0):
    """Swings the jaw round its hinge, open by that angle."""
    return Matrix.Translation(PIVOT) @ Matrix.Rotation(angle, 4, "X") @ Matrix.Translation([-q for q in PIVOT])


def long_os(genre="femur", tris=260, graine=0, casse=0.0):
    """femur .43, tibia .36, humerus .31, radius .23. casse: 0..1, share that is missing at the far end."""
    L, r = dict(femur=(.43, .0125), tibia=(.36, .0115), humerus=(.31, .0105), radius=(.235, .0062))[genre]; g = random.Random(graine); k = g.uniform(.94, 1.06); L *= k; gx = g.uniform(0, 9)
    def f(x, y, z):
        c = .010 * np.sin(np.clip(z / L, 0, 1) * PI) * (1.2 if genre == "femur" else .5); d = (np.hypot(x, y - c) - r * (1 + .35 * np.abs(z / L - .5) ** 1.5 * 2)) * .9; d = np.maximum(d, np.maximum(-z + .012, z - L + .012))
        if genre == "femur":
            d = sunion(d, ellips(x, y, z, (.0, 0, .016), (.036, .030, .022)), .022); d = ouv(d, ellips(x, y, z, (0, -.020, -.004), (.0085, .024, .014)), .006); d = sunion(d, capsule(x, y, z, (.004, 0, L - .040), (-.038, 0, L - .012), .0125, .0105), .012); d = np.minimum(d, ellips(x, y, z, (-.045, 0, L - .008), (.0228, .0228, .0228))); d = sunion(d, ellips(x, y, z, (.013, .003, L - .026), (.017, .016, .022)), .010)
        elif genre == "tibia":
            d = sunion(d, rbox(x, y, z, (0, 0, L - .018), (.034, .021, .014), .012), .024); d = sunion(d, ellips(x, y, z, (.006, 0, .014), (.021, .017, .016)), .014)
        elif genre == "humerus":
            d = sunion(d, ellips(x, y, z, (-.006, 0, L - .020), (.024, .021, .022)), .016); d = sunion(d, capsule(x, y, z, (-.024, 0, .012), (.024, 0, .012), .0095, .0105), .014)
        else:
            d = sunion(d, ellips(x, y, z, (0, 0, .010), (.014, .010, .012)), .010); d = sunion(d, cyl(x, y, z, (0, 0, L - .006), .0105, .005, .003), .006)
        if casse:
            d = np.maximum(d, z - L * (1 - casse) - .018 * bruit(x + gx, y, z * .3, 60)); d = np.maximum(d, -np.maximum(np.hypot(x, y - c) - r * .55, L * (1 - casse) - .10 - z))
        return d + .0010 * bruit(x + gx, y, z, 34)
    m = .052 if genre == "femur" else .040; o = solide(f, (-m - .018, -m + .010, -.022), (m, m - .008, L + .022), .0040 if tris < 500 else .0028, OS, tris, "os"); enrouler_os(o); return o


def enrouler_os(o):
    """V along the bone."""
    from rustique import enrouler
    s = SIZE[OS]; l = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); me = o.data
    for p in me.polygons:
        a = math.atan2(p.center.y, p.center.x)
        for i in p.loop_indices:
            v = me.vertices[me.loops[i].vertex_index].co; b = math.atan2(v.y, v.x); b += 2 * PI * round((a - b) / (2 * PI)); l.data[i].uv = (b * .020 / s, v.z / s)
    o["uv"] = 1


def bassin(tris=1500, graine=0):
    """Pelvis: two wings, the sacrum, the ring in front. Z up, front towards -Y."""
    def f(x, y, z):
        ax = np.abs(x); u = .80 * (ax - .088) + .60 * (y - .008); aile = np.maximum(ellips(ax, y, z, (.092, .012, .082), (.066, .066, .082)), np.abs(u - 1.6 * (z - .08) ** 2 - 1.2 * (y - .01) ** 2 + .004) - .0052); d = sunion(aile, capsule(ax, y, z, (.076, .004, .052), (.070, .040, .070), .013, .010), .02); d = sunion(d, ellips(x, y, z, (0, .058, .082), (.046, .018, .052)), .016); d = sunion(d, capsule(ax, y, z, (.080, .004, .036), (.018, -.056, .004), .0120, .0100), .012); d = sunion(d, capsule(ax, y, z, (.074, .020, .040), (.052, .006, -.036), .0140, .0110), .012); d = sunion(d, capsule(ax, y, z, (.052, .006, -.036), (.018, -.054, -.010), .0085, .0075), .010); d = ouv(d, ellips(ax, y, z, (.098, -.020, .026), (.024, .024, .024)), .004); return d + .0014 * bruit(x, y, z, 40)
    o = solide(f, (-.158, -.080, -.056), (.158, .084, .170), .0042, OS, tris, "bassin"); boxuv(o); return o


def vertebre(tris=130, graine=0):
    def f(x, y, z):
        d = np.maximum(np.hypot(x / 1.25, y) - .0150, np.abs(z) - .0105); d = sunion(d, capsule(np.abs(x), y, z, (.004, .024, 0), (.030, .030, .002), .0052, .0036), .005); return sunion(d, capsule(x, y, z, (0, .022, 0), (0, .050, -.010), .0058, .0036), .006)
    o = solide(f, (-.038, -.020, -.018), (.038, .058, .016), .0036, OS, tris, "vertebre"); boxuv(o); return o


def cote(i, seg=9, n=11, s=1):
    """Rib i (0..11) on the side s, from the spine to the front; body lying on its back is handled by the caller. Standing frame, Z up, front -Y."""
    k = math.sin((i + 1.6) / 13.5 * PI); w, p = .066 + .066 * k, .060 + .058 * k; l = 2.55 if i < 8 else 2.55 - (i - 7) * .38; pts = []
    for j in range(n):
        t = j / (n - 1) * l; pts.append((s * w * math.sin(t) ** .9 if 0 < t < PI else 0, .046 - p * (1 - math.cos(t)), -.105 * (t / PI) ** 1.2 - .004 * i))
    return tube(pts, [.0056 + .0016 * math.sin(PI * j / (n - 1)) for j in range(n)], OS, 6, flat=.62)


def omoplate(tris=320):
    """Shoulder blade: thin curved triangle, thick outer edge, spine and socket. Socket towards +X, tip down."""
    def f(x, y, z):
        c = 5.5 * (x * x + .35 * z * z) - .004; d = np.abs(y - c) - .0026 - .0035 * np.clip((x + z * .30 - .012) / .03, 0, 1); h = np.clip((z + .082) / .125, 0, 1); d = np.maximum(d, np.maximum(-(x + .040 * h ** .8 + .004), x - (.012 + .036 * h ** 1.3))); d = np.maximum(d, np.maximum(-z - .086, z - .050 + .35 * np.abs(x + .012))); d = sunion(d, capsule(x, y, z, (-.032, .008, .020), (.052, .024, .046), .0040, .0065), .008); d = sunion(d, ellips(x, y, z, (.050, .008, .026), (.0090, .0115, .0180)), .010); return sunion(d, capsule(x, y, z, (.034, .004, .044), (.054, -.022, .050), .0060, .0050), .006) + .0010 * bruit(x, y, z, 40)
    o = solide(f, (-.050, -.034, -.09), (.064, .040, .060), .0030, OS, tris, "omoplate"); boxuv(o); return o


def petit_os(l=.06, r=.0045, tris=44):
    """Hand and foot bone, along Z."""
    o = solide(lambda x, y, z: sunion(capsule(x, y, z, (0, 0, r), (0, 0, l - r), r * .62), np.minimum(ellips(x, y, z, (0, 0, r), (r * 1.3, r * 1.1, r * 1.2)), ellips(x, y, z, (0, 0, l - r), (r * 1.15, r * 1.1, r))), r), (-r * 2, -r * 2, -r), (r * 2, r * 2, l + r), r * .42, OS, tris, "petit"); enrouler_os(o); return o


# ------------------------------------------------------------------ skulls: one picture for all, read off the field itself
CC, OUVRE, RD = np.array((0, .008, .062), F), math.radians(108), .243
VARIANTE = (0b1011101111101101, 0b0110100111000110)                             # teeth that are left
CR = "crane_ancien"


def carte(d, v):
    """Directions from the middle of the skull -> texture coordinates. Front disc on the left, back disc on the right; variant 0 above, 1 below."""
    ar = d[:, 1] > 0; t = np.arccos(np.clip(np.where(ar, d[:, 1], -d[:, 1]), -1, 1)); q = np.hypot(d[:, 0], d[:, 2]) + 1e-9; r = t / OUVRE * RD
    return np.stack([np.where(ar, .75, .25) + r * d[:, 0] / q * np.where(ar, -1, 1), .75 - .5 * v + r * d[:, 2] / q], 1)


def _disque(a):
    from noise import rgb
    v, ar, n = a; g = lambda x, y, z: champ_crane(x, y, z, VARIANTE[v], 0.0); mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]; k = n // 2
    def dirs(k):
        X, Y = np.meshgrid((np.arange(k) + .5) / k * .5 - .25, .25 - (np.arange(k) + .5) / k * .5); r = np.hypot(X, Y); t = np.minimum(r / RD, 1.03) * OUVRE; q = r + 1e-9; s = np.sin(t); return r < RD * 1.02, np.stack([X / q * s * (-1 if ar else 1), np.cos(t) * (1 if ar else -1), Y / q * s], -1).astype(F)
    _, d = dirs(k // 4); d = d.reshape(-1, 3); R_ = np.full(len(d), .150, F)
    for _ in range(46):
        R_ -= np.clip(g(*(CC + d * R_[:, None]).T), -.004, .02) * .75
    from scipy.ndimage import zoom; R_ = zoom(R_.reshape(k // 4, -1), 4, order=1, grid_mode=True, mode="nearest"); m, d = dirs(k); R_, d = R_[m], d[m]
    if 1:
        if 1:
            for _ in range(7):
                R_ -= np.clip(g(*(CC + d * R_[:, None]).T), -.004, .02) * .75
            p = CC + d * R_[:, None]; nn = gradient(g, p, .0012); ao = np.ones(len(p), F)
            for h in (.004, .011, .026):
                ao *= np.clip(.25 + .75 * np.clip(g(*(p + nn * h).T) / h, 0, 1), 0, 1)
            x, y, z = p.T; W = lambda f, k=0: bruit(x + v * 3.1, y, z, f, k); a, b, c_ = W(9), W(26, 1), W(80, 2); fin = W(260); gr = W(700, 1)
            zig = .0030 * W(330, 1) + .0022 * W(700) + .0050 * W(38, 2); voute = np.clip((z - .085) / .015, 0, 1)
            cor = np.abs(y + .010 + zig); sag = np.where(y > -.010, np.abs(x + zig), 1); lam = np.where(y > .070, np.abs(np.abs(x) * .75 - (.112 - z) - .004 + zig), 1); sag = np.where((y > .075) & (z < .112), 1, sag); sq = np.where(np.abs(x) > .045, np.abs(np.hypot(y - .018, z - .055) - .040 + zig * .8) + .004 * (z < .055), 1); sut = np.minimum(np.minimum(np.where(voute > 0, cor, 1), np.where(z > .085, sag, 1)), np.minimum(lam, sq)); st = np.exp(-(sut / .00055) ** 2); halo = np.exp(-(sut / .0035) ** 2)
            fend = np.exp(-(np.abs(W(14, 2) + .25 * W(60)) / .007) ** 2) * np.clip((a - .22) * 5, 0, 1) * (z > .05); po = np.clip((W(560, 2) + .4 * W(230) - .62) * 4, 0, 1) * np.clip(.35 + 1.5 * b, 0, 1)
            dents = np.clip((-.0095 - z) / .003, 0, 1) * (y < -.05); cav = 1 - np.clip(ao, 0, 1)
            c = mix(rgb(184, 163, 122), rgb(134, 106, 70), np.clip(.5 + .55 * a, 0, 1)) * (.90 + .10 * b + .05 * c_ + .03 * gr)[:, None]; c = mix(c, rgb(203, 187, 150), np.clip((nn[:, 2] - .35) * 1.2 + .4 * b, 0, 1) * .45); c = mix(c, rgb(170, 146, 98), dents * .8); c = mix(c, rgb(60, 41, 25), np.clip(cav * 1.15 - .12 + .15 * c_, 0, 1) * .86); c = mix(c, rgb(92, 68, 42), np.clip(-.1 - z * 6 + .5 * b, 0, 1) * .6 * (1 - dents)); c = mix(c, rgb(78, 80, 54), np.clip(W(12, 1) * 2 - .75, 0, 1) * .5); c = mix(c, rgb(42, 28, 18), np.clip(st * .85 + halo * .22 + fend * .55 + po * .22, 0, 1)); c *= (.45 + .55 * ao)[:, None]
            C = np.zeros((k, k, 3), F); C[:] = rgb(150, 126, 90); H = np.zeros((k, k), F); Ro = np.full((k, k), .8, F); AO = np.ones((k, k), F); C[m] = np.clip(c, 0, 1); H[m] = -st * .0007 - fend * .0009 + .00022 * c_ + .00010 * fin + .00005 * gr - po * .0003; Ro[m] = np.clip(.72 + .12 * cav - .20 * dents + .06 * b, 0, 1); AO[m] = ao; return C, H, Ro, AO


def peindre_cranes(n=2048):
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    from textures_maison import save, TAILLE_M
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
        q = list(ex.map(_disque, [(0, 0, n), (0, 1, n), (1, 0, n), (1, 1, n)]))
    C, H, Ro, AO = (np.concatenate([np.concatenate([q[0][i], q[1][i]], 1), np.concatenate([q[2][i], q[3][i]], 1)], 0) for i in range(4))
    save(CR, C, H, Ro, size=.66, ao_k=.6); TAILLE_M[CR] = 1.0
    from PIL import Image; f = os.path.join(ROOT, "game/assets/textures/%s_orm.webp" % CR); o = np.asarray(Image.open(f).convert("RGB")).copy(); o[..., 0] = (o[..., 0] * AO).astype(np.uint8); Image.fromarray(o).save(f, quality=92)


# ------------------------------------------------------------------ stacked long bones seen from their ends: picture and relief share the same layout
MUR, COTE_M, NB = "ossuaire_os", 1.20, 25                                            # material, metres per repeat, bones across


def empilement():
    """Ends of long bones, packed like logs, repeating every COTE_M. Rows: x, y (metres), half sizes, turn, depth, kind (0 knuckles, 1 ball, 2 tibia, 3 broken shaft)."""
    r = random.Random(41); L = []; m = 28; dx, dy = COTE_M / NB, COTE_M / m
    for j in range(m):
        for i in range(NB):
            L.append(((i + .5 * (j % 2) + r.uniform(-.13, .13)) * dx, (j + .5 + r.uniform(-.12, .12)) * dy, r.uniform(.0285, .0335), r.uniform(.0205, .0250), r.gauss(0, .5), r.gauss(0, .008) - (.03 if r.random() < .05 else 0), r.choices((0, 1, 2, 3), (52, 20, 20, 8))[0], r.random()))
    return np.array(L)


def _relief(a):
    """Depth of the ends over one tile and which bone is on top."""
    n, L = a; H = np.full((n, n), -.075, F); Q = np.full((n, n), -1, np.int32); U = np.zeros((n, n, 2), F); px = COTE_M / n
    for k, (x, y, a_, b_, g, z, t, h) in enumerate(L):
        w = int(.046 / px); cx, cy = int(x / px), int(y / px); i, j = np.meshgrid(np.arange(cx - w, cx + w + 1), np.arange(cy - w, cy + w + 1)); X, Y = (i + .5) * px - x, (j + .5) * px - y; c, s = math.cos(g), math.sin(g); u, v = X * c + Y * s, -X * s + Y * c
        def bille(cu, cv, ru, rv, e): return e * np.sqrt(np.clip(1 - ((u - cu) / ru) ** 2 - ((v - cv) / rv) ** 2, 0, 1)) - .2 * (((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 >= 1)
        if t == 0: d = np.maximum(np.maximum(bille(-.0155, -.002, .0165, b_, .026), bille(.0155, .001, .0165, b_ * .94, .024)), bille(0, .005, .017, .014, .015))
        elif t == 1: d = np.maximum(bille(-.004, 0, .0235, .0235, .030), bille(.020, .004, .013, .015, .008)); d = d - .005 * np.exp(-((u + .008) ** 2 + (v - .003) ** 2) / .003 ** 2)
        elif t == 2: d = np.maximum(np.minimum(bille(0, 0, a_ * 1.05, b_, .04), .014 + .003 * np.cos(u * 130)), bille(0, 0, .006, .008, .018))
        else: q = np.hypot(u, v * 1.1); d = np.where(q < .0150, np.where(q < .0085, -.03, .010 + .004 * np.sin(np.arctan2(v, u) * 3 + h * 9)), -.2)
        d = d + z; i, j = i % n, j % n; m = d > H[j, i]; H[j[m], i[m]] = d[m]; Q[j[m], i[m]] = k; U[j[m], i[m]] = np.stack([u, v], -1)[m]
    return H, Q, U


def peindre_mur(n=2048):
    from noise import spectral, norm01, smooth, mix, rgb
    from scipy.ndimage import gaussian_filter, maximum_filter
    from textures_maison import save, TAILLE_M
    L = empilement(); H, Q, U = _relief((n, L)); trou = Q < 0; t = np.where(trou, .5, L[np.maximum(Q, 0), 7]).astype(F); k = n / 2048; M = gaussian_filter(maximum_filter(H, int(46 * k), mode="wrap"), 16 * k, mode="wrap"); fond = np.clip((M - H - .006) / .034, 0, 1); gy, gx = np.gradient(gaussian_filter(np.maximum(H, -.045), 1.5 * k, mode="wrap"), COTE_M / n); pente = 1 - 1 / np.sqrt(1 + gx ** 2 + gy ** 2); cav = np.clip(fond ** .8 * .9 + pente * .55, 0, 1)
    a, b, f = norm01(spectral(n, 9401, 2.0, 2)), norm01(spectral(n, 9402, 1.5, 12)), spectral(n, 9403, .8, 120); po = smooth(norm01(spectral(n, 9404, .7, 110, 420)), .72, .86); c = mix(rgb(182, 160, 118), rgb(128, 99, 63), np.clip(t * .9 + .35 * (a - .5), 0, 1)) * (.86 + .22 * b + .04 * f)[..., None]; c = mix(c, rgb(200, 184, 146), smooth(H, .010, .036) * .40); c = mix(c, rgb(80, 82, 54), smooth(a, .62, .9) * .35 * (t > .4)); c = mix(c, rgb(62, 42, 25), smooth(b, .60, .92) * .5); c = mix(c, rgb(40, 28, 18), po * .16); c = mix(c, rgb(40, 27, 16), np.clip(cav, 0, 1) * .93); c = mix(c, rgb(17, 12, 8), trou * 1.0)
    save(MUR, np.clip(c, 0, 1), np.maximum(H, -.045) * .55 + b * .0006 - po * .0003 + f * .00006, np.clip(.74 + .16 * cav, 0, 1), size=COTE_M, ao_k=1.0); TAILLE_M[MUR] = COTE_M


# ------------------------------------------------------------------ library of bones, laid by the hundred without weighing on Blender
_B, CACHE_OS = {}, os.path.join(ROOT, "build/ossements.npz")


def _lire(o):
    me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); v = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", v); n = np.empty(len(me.loops) * 3, F); me.corner_normals.foreach_get("vector", n); uv = np.zeros(len(me.loops) * 2, F)
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get("uv", uv)
    r = v.reshape(-1, 3), vi[t].reshape(-1, 3), n.reshape(-1, 3)[t].reshape(-1, 3, 3), uv.reshape(-1, 2)[t].reshape(-1, 3, 2); bpy.data.objects.remove(o); return r


def biblio():
    if _B:
        return _B
    if os.path.exists(CACHE_OS) and os.path.getmtime(CACHE_OS) > os.path.getmtime(os.path.abspath(__file__)):
        d = np.load(CACHE_OS)
        for k in d.files:
            a, i = k.rsplit("|", 1); _B.setdefault(a, [None] * 4)[int(i)] = d[k]
        return _B
    for v in (0, 1):
        for niv, tris in (("fin", 3000), ("moyen", 760), ("loin", 300)) + ((("main", 17000),) if v == 0 else ()):      # main: the one that is taken in hand
            fe = lambda x, y, z: champ_crane(x, y, z, VARIANTE[v], 0.0) if niv != "main" else sunion(ouv(champ_crane(x, y, z, VARIANTE[v], .35), ellips(np.abs(x), y, z, (.0600, .0195, .0270), (.0090, .0028, .0036)), .0015), capsule(np.abs(x), y, z, (.0190, -.0300, .0140), (.0205, -.0270, -.0120), .0046, .0020), .006); o = solide(fe, (-.082, -.115, -.034), (.082, .125, .160), .0013 if tris > 9000 else .0022 if tris > 1000 else .0030, CR, tris, "crane"); V, t, n, _ = _lire(o); d = V - CC; d /= np.linalg.norm(d, axis=1, keepdims=True); ar = d[t][:, :, 1].mean(1) > 0; q = np.empty((len(t), 3, 2), F)
            for k in (False, True):                                             # the whole triangle on one disc
                e = d[t[ar == k]].reshape(-1, 3).copy(); th = np.arccos(np.clip(e[:, 1] * (1 if k else -1), -1, 1)); h = np.hypot(e[:, 0], e[:, 2]) + 1e-9; r = th / OUVRE * RD; q[ar == k] = np.stack([(.75 if k else .25) + r * e[:, 0] / h * (-1 if k else 1), .75 - .5 * v + r * e[:, 2] / h], 1).reshape(-1, 3, 2)
            _B["crane%d_%s" % (v, niv)] = [V, t, n, q]
    for k, o in dict(mandibule=mandibule(1000), crane_mandibule=mandibule(8000, 0, .0012), femur=long_os("femur", 420), femur_loin=long_os("femur", 110, 3), tibia=long_os("tibia", 300), tibia_loin=long_os("tibia", 90, 3), humerus=long_os("humerus", 280), humerus_loin=long_os("humerus", 90, 3), femur_casse=long_os("femur", 260, 5, .38), tibia_casse=long_os("tibia", 220, 6, .5), radius=long_os("radius", 110), bassin=bassin(1300), vertebre=vertebre(130), omoplate=omoplate(), petit=petit_os()).items():
        _B[k] = list(_lire(o))
    for i in range(12):
        _B["cote%d" % i] = list(_lire(cote(i)))
    np.savez_compressed(CACHE_OS, **{"%s|%d" % (k, i): a for k, q in _B.items() for i, a in enumerate(q)}); return _B


class Amas:
    """Many bones in one mesh."""
    def __init__(s, nom="os"):
        s.nom, s.q, s.boites = nom, [], []

    def os(s, k, M, miroir=False, uv=None):
        M = np.array(M, F); V, t, n, q = biblio()[k]; m = (s.nom, k)
        if miroir:
            V, n, t = V * F(-1) * np.array((1, -1, -1), F), n * np.array((-1, 1, 1), F), t
        A_ = M[:3, :3]; N_ = np.linalg.inv(A_).T; v = V @ A_.T + M[:3, 3]; w = n @ N_.T; w /= np.linalg.norm(w, axis=-1, keepdims=True) + 1e-9
        if miroir:
            t, w, q = t[:, ::-1], w[:, ::-1], q[:, ::-1]
        if not k.startswith("crane"):
            q = q + np.array(random.Random(len(s.q) * 7 + 3).sample([i / 17 for i in range(17)], 2), F)
        s.q.append((v, t, w, q, 0 if k.startswith("crane") else 1)); return v

    def tris(s): return sum(len(q[1]) for q in s.q)

    def objet(s):
        if not s.q: return None
        V = np.concatenate([q[0] for q in s.q]); d = np.cumsum([0] + [len(q[0]) for q in s.q]); T = np.concatenate([q[1] + k for q, k in zip(s.q, d)]); N = np.concatenate([q[2] for q in s.q]); U = np.concatenate([q[3] for q in s.q]); K = np.concatenate([np.full(len(q[1]), q[4], np.int32) for q in s.q]); pr = [k for k in (0, 1) if (K == k).any()]
        me = bpy.data.meshes.new(s.nom); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new(s.nom, me); bpy.context.collection.objects.link(o)
        for k in pr: me.materials.append(material((CR, OS)[k]))
        me.polygons.foreach_set("material_index", np.searchsorted(pr, K).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(T)); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", U.astype(F).ravel()); o["mat"], o["room"] = me.materials[0].name, bl.ROOM; me.normals_split_custom_set(N.reshape(-1, 3).tolist()); o["uv"] = 1; return o


def aligne(a, b, tourne=0.0, k=1.0):
    """Matrix that lays a bone (Z axis, from 0) from a towards b."""
    a, b = Vector(a), Vector(b); return Matrix.Translation(a) @ (b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(tourne, 4, "Z") @ Matrix.Scale(k, 4)


if __name__ == "__main__":
    if "mur" not in sys.argv: peindre_cranes()
    peindre_mur(); print("ok ossuaire_os"); biblio(); print({k: len(q[1]) for k, q in biblio().items()})
