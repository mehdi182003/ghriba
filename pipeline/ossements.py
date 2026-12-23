"""Human bones by distance fields, life size in metres. Skull: face towards -Y, Z up, origin under the middle of the skull base. Long bones: along Z from 0."""
from rustique import *
from formes import *

OS = "os_ancien"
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


def crane(tris=2600, graine=0, dents=None, troue=False):
    """troue: hole of a blow in the vault, so that the hollow shows."""
    rg = random.Random(graine); dents = rg.getrandbits(16) | (0x3C0 if rg.random() < .5 else 0) if dents is None else dents; k = (rg.uniform(.94, 1.05), rg.uniform(.95, 1.04), rg.uniform(.94, 1.05)); gx = rg.uniform(0, 9)
    def f(x, y, z):
        d = champ_crane(x / k[0], y / k[1], z / k[2], dents) + .0012 * bruit(x + gx, y, z, 22)
        if troue:
            d = np.maximum(d, -(ellips(x, y, z, (0, .018, .083), (.063, .083, .059)))); d = np.maximum(d, -(np.sqrt((x - .034) ** 2 + (y + .004) ** 2 + (z - .140) ** 2) - .026 - .010 * bruit(x, y, z, 50)))
        return d
    o = solide(f, (-.082, -.115, -.034), (.082, .125, .160), .0024 if tris > 1500 else .0034, OS, tris, "crane"); boxuv(o); return o


def mandibule(tris=1100, graine=0):
    dents = random.Random(graine + 5).getrandbits(16)
    def f(x, y, z):
        ax = np.abs(x); d = capsule(ax, y, z, (.053, .004, .030), (.047, -.004, -.016), .0050, .0068); d = np.minimum(d, capsule(ax, y, z, (.050, -.022, .024), (.047, -.006, -.010), .0036, .0060)); t = np.clip(np.arctan2(ax, -(y + .030)), 0, 1.75); a, b = .046, .052; cx, cy = a * np.sin(t), -.030 - b * np.cos(t); arc = np.hypot(ax - cx, y - cy); d = sunion(d, np.maximum(np.sqrt((arc / .0068) ** 2 + ((z + .020) / .0130) ** 2) * .0068 - .0068, y - .004), .008); d = sunion(d, ellips(x, y, z, (0, -.082, -.030), (.014, .007, .008)), .008)
        for i in range(14):
            g = (i - 6.5) / 6.5 * 1.25; c = (.0385 * math.sin(g), -.034 - .046 * math.cos(g)); d = np.minimum(d, rbox(x, y, z, (c[0], c[1], -.0035), (.0030, .0030, .0065), .0020)) if dents >> i & 1 else d
        return d + .0007 * bruit(x, y, z, 70)
    o = solide(f, (-.066, -.098, -.044), (.066, .016, .040), .0024, OS, tris, "mandibule"); boxuv(o); return o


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
    return tube(pts, [.0050 + .0014 * math.sin(PI * j / (n - 1)) for j in range(n)], OS, 6, flat=.62)
