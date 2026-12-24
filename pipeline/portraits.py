"""Family pictures: an itinerant photographer came to the courtyard. Real cloth on real bodies, taken in the finished set, then printed, handled and scratched.

usage: portraits.py [femme] [soeurs] [soeurs_b] [famille] [famille_b] [tirage] [--vite]    renders in build/portraits/, then textures portrait_*
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vue_piece import *
from drapes import tomber
from textures_maison import *
from textures_cuisine import champ
from PIL import Image, ImageDraw

D = os.path.join(ROOT, "build/portraits"); A = np.array; PI = math.pi; VITE = "--vite" in sys.argv; V_ = os.environ.get("V_", "9")


# ---------------------------------------------------------------- people
def corps(k=1.0, tete=0.0, penche=0.0, assise=False, large=1.0):
    """Capsules of a small woman, 1.58 m, eyes at 1.47. tete: turn of the head, radians. Returns capsules and the frame of the head."""
    c = []; add = lambda a, b, ra, rb: c.append((A(a) * k, A(b) * k, ra * k, rb * k)); d = -.40 if assise else 0; R = np.array(Rz(tete).to_3x3()) @ np.array(Rx(penche).to_3x3()); H = A((0, -.055, 1.47 + d)); cou = A((0, .035, 1.36 + d))
    h = lambda p: tuple(cou + R @ (H + A(p) - cou))
    add(h((0, .078, .012)), h((0, .092, .020)), .092, .092); add(h((0, .050, .045)), h((0, .050, .045)), .080, .080); add(h((0, -.024, -.004)), h((0, -.027, -.032)), .013, .017); add(h((0, .030, -.082)), h((0, .012, -.090)), .050, .040); add(h((0, .080, -.10)), (0, .040, 1.26 + d), .050, .056)
    l = large; add((-.150 * l, .035, 1.265 + d), (.150 * l, .035, 1.265 + d), .058, .058); add((0, .020, 1.18 + d), (0, .025, 1.00 + d), .125 * l, .118 * l); add((0, .030, .90 + d), (0, .030, .86 + d), .155 * l, .160 * l)
    for s in (-1, 1):
        main_ = (s * .02 + .02, -.185, 1.14 + d) if s > 0 else (-.07, -.170, 1.02 + d); add((s * .165 * l, .030, 1.25 + d), (s * .200 * l, -.005, .985 + d), .046, .050); add((s * .200 * l, -.005, .985 + d), main_, .050, .034)
        if assise:
            add((s * .09, .0, .50), (s * .12, -.40, .50), .085, .070); add((s * .12, -.40, .50), (s * .12, -.38, .08), .062, .055)
        else:
            add((s * .05, .020, .86), (s * .085, .010, .14), .135, .150); add((s * .085, .03, .82), (s * .095, .015, .06), .110, .085)
    T = np.eye(4); T[:3, :3] = R * k; T[:3, 3] = A(h((0, 0, 0))) * k; return c, T, d


def haik(k=1.0, assise=False, tete=0.0, penche=0.0, graine=0, oeil=1, large=1.0, ouvert=0.0):
    """White haik: a wide cloak with a hood, dropped on her, then pinched at the chest by one hand and pulled across the face, one eye left. oeil: the side of that eye."""
    p = os.path.join(D, "haik%s_%%s.npz" % V_ % "_".join(str(round(float(q), 3)) for q in (k, assise, tete, penche, graine, oeil, large, ouvert, VITE)))
    C, T, d = corps(k, tete, penche, assise, large)
    if os.path.exists(p):
        return np.load(p)["x"], T
    nu, nv = (150, 110) if VITE else (230, 160); u = np.linspace(-1, 1, nu); z = A([1.596, 1.588, 1.545, 1.45, 1.36, 1.27, 1.12, .85, .45, .150]); rx = A([.004, .046, .104, .120, .150, .255, .315, .345, .385, .420]); ry = A([.004, .056, .122, .135, .155, .215, .275, .310, .350, .385]); yc = A([.03, .03, .03, .03, .03, .02, .0, .0, .0, .0])
    if assise:
        z = A([1.600, 1.592, 1.545, 1.45, 1.36, 1.27, 1.12, .92, .74, .575]); ry = A([.004, .056, .122, .135, .155, .215, .33, .47, .57, .62]); yc = A([.03, .03, .03, .03, .03, .02, -.03, -.10, -.15, -.18])
    s = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff((rx + ry) / 2)))]; v = np.linspace(0, s[-1], nv); from scipy.interpolate import PchipInterpolator as Q
    z, rx, ry, yc = (Q(s, q)(v) for q in (z + d, rx, ry, yc)); f = smooth(z, 1.20 + d, 1.34 + d) * (1 - smooth(z, 1.515 + d, 1.548 + d)); am = PI * (1.04 - .30 * f)                       # opening of the hood
    a = u[:, None] * am[None]; r = np.random.default_rng(graine); ph = r.uniform(0, 2 * PI, 6); g = 1 + (.030 * np.sin(a * 9 + ph[0]) + .022 * np.sin(a * 15 + ph[1]) + .02 * np.sin(a * 5 + ph[2])) * smooth(v, .35, .8)[None]
    X = np.stack([np.sin(a) * rx * g, yc + np.cos(a) * ry * g, np.broadcast_to(z, a.shape)], 2) * k; X[..., :] = X; X[:nu // 2, :, 1] -= .012 * (np.abs(u[:nu // 2, None]) > .9) * k
    I = np.arange(nu * nv).reshape(nu, nv); zz = z * 1.0; j = lambda b, c: np.nonzero((zz >= b + d) & (zz <= c + d))[0]; tir = []; R = T[:3, :3] / k; O = T[:3, 3]; h = lambda p: O + R @ A(p) * k; s_ = oeil
    bord, autre = (I[-1], I[0]) if s_ > 0 else (I[0], I[-1])                       # bord: the edge on the side of the free eye
    q = j(1.572, 1.70); haut = I[:, q].ravel()                                                                                      # what rests on the crown stays there
    q = j(1.505, 1.572); m = len(q)
    for e, c in ((bord, 1), (autre, -1)):
        tir.append((e[q], np.stack([h((c * s_ * (-.014 + (.056 if c > 0 else .020) * t), .004 - .036 * t - (.004 if c < 0 else 0), .100 - .055 * t)) for t in np.linspace(0, 1, m)]), .0, .35))
    q = j(1.13, 1.19); tir.append((bord[q], np.c_[np.full(len(q), .010 * s_), np.full(len(q), -.232), zz[q] - d + d] * k, .25, .75)); tir.append((autre[q], np.c_[np.full(len(q), .030 * s_), np.full(len(q), -.246), zz[q]] * k, .30, .80))
    q = j(1.190, 1.500); m = len(q); hz = zz[q]; P = [A((.030 * s_, -.246, 1.190 + d)) * k, A((.034 * s_, -.170, 1.265 + d)) * k, h((s_ * .030, -.010, -.120)), h((s_ * (.026 - .03 * ouvert), -.036, -.060)), h((s_ * (.010 - .04 * ouvert), -.052, -.020)), h((s_ * (.002 - .05 * ouvert), -.034, .030))]; C_ = np.array([Q([0, .28, .55, .74, .87, 1], [p[c] for p in P])(np.linspace(0, 1, m)) for c in range(3)]).T
    tir.append((autre[q], C_[::-1] if hz[0] > hz[-1] else C_, .35, 1.00))      # drawn across the face from the hand up to the brow
    q = j(1.405, 1.505); m = len(q); tir.append((bord[q], np.stack([h((s_ * (.076 - .018 * t), .034 - .040 * t, .030 - .125 * t)) for t in np.linspace(0, 1, m)]), .45, 1.00))
    x = tomber(X, cones=C, tirer=tir, fixes=haut, duree=1.4 if VITE else 2.3, raide=2.0e-4, ep=.006 * k, soi=.0085 * k if not VITE else .010 * k, sous=12 if VITE else 24, g=9.81 if VITE else 7.0, graine=graine, sol=.026, frein=.996, bavard="haik"); np.savez(p, x=x); return x, T


def femme(x, y, rz=0.0, **o):
    """One of them, standing or sitting, in the set."""
    X, T = haik(**o); k = o.get("k", 1.0); nu, nv = X.shape[:2]; M = Tr(x, y, SOL) @ Rz(rz); q = make("haik", X.reshape(-1, 3).tolist(), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)], "photo_haik", True)
    m = q.modifiers.new("e", "SOLIDIFY"); m.thickness = .0016; m = q.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; q.data.transform(M); d = np.load(os.path.join(ROOT, "pipeline/base/humain_cc0.npz")); T_ = Matrix(T.tolist())
    v = d["tete_v"].copy(); from scipy.spatial import cKDTree
    ti = np.linalg.inv(T); loc = X.reshape(-1, 3) @ ti[:3, :3].T + ti[:3, 3]; loc = loc[np.linalg.norm(loc, axis=1) < .4]; e, i = cKDTree(loc).query(v); c0 = A((0, .06, -.03)); u = loc[i] - c0; u /= np.linalg.norm(u, axis=1)[:, None]; q_ = ((v - loc[i]) * u).sum(1) + .005; m_ = (e < .022) & (q_ > 0); v[m_] -= u[m_] * q_[m_][:, None]      # no cheekbone through the cloth
    b = make("tete", v.tolist(), [p for p in d["tete_f"].tolist() if v[p][:, 2].min() > -.165], "photo_peau", True); m = b.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; b.data.transform(M @ T_ @ Tr(0, -.0, 0))
    f = np.array([p for p in d["tete_f"] if v[p][:, 2].min() > .040 + 0 * v[p][0, 1]]); c = make("foulard", (v * [1.035, 1.02, 1.02] + [0, .0, .001]).tolist(), f.tolist(), "photo_foulard", True); c.data.transform(M @ T_)
    for s in (-1, 1):
        e = make("oeil", d["oeil_v"].tolist(), d["oeil_f"].tolist(), "photo_blanc", True); e.data.materials.append(material_simple("photo_iris", .012, .10))
        for p in e.data.polygons:
            c = Vector(p.center).normalized(); p.material_index = 1 if -c.y > math.cos(math.radians(24)) else 0
        e.data.transform(M @ T_ @ Tr(s * .0310, .0118, 0) @ Rz(o.get("regard", 0.0)))
    if not o.get("assise"):
        for s in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12); p = bpy.context.object; p.data.transform(M @ Tr(s * .080 * k, -.155 * k, .050 * k) @ Rz(s * .14) @ Matrix.Diagonal((.040 * k, .115 * k, .034 * k, 1))); p.data.materials.append(material_simple("photo_cuir", .03, .5)); p.data.shade_smooth()


def material_simple(nom, gris, rug):
    m = bpy.data.materials.get(nom)
    if not m:
        m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (gris, gris, gris, 1); b.inputs["Roughness"].default_value = rug
    return m


# ---------------------------------------------------------------- the courtyard, one morning, thirty years before
SOL, MUR = -.150, 11.08


def tissu(nom, gris, rug, trame=0.0):
    m = material_simple(nom, gris, rug); t = m.node_tree; b = t.nodes["Principled BSDF"]
    if "n" not in m:
        n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 6; r = t.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value, r.inputs[4].default_value = gris * .80, gris * 1.12; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs["Base Color"]); m["n"] = 1
        g = t.nodes.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 420; q = t.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value = .25; q.inputs["Distance"].default_value = .001; t.links.new(g.outputs[0], q.inputs["Height"]); t.links.new(q.outputs[0], b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value = .25
    return m


def toile(x0, x1, y, z1, z0, graine=3):
    """A blanket hung on a rope for a background, with its folds and its hem off the ground."""
    p = os.path.join(D, "toile2_%d_%d%s.npy" % (graine, round((x1 - x0) * 100), "v" if VITE else "")); nu, nv = (90, 70) if VITE else (180, 120); w = x1 - x0
    if not os.path.exists(p):
        r = np.random.default_rng(graine); u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv); L = w * 1.16; k = 9; pin = np.linspace(0, nu - 1, k + 1).round().astype(int); xs = np.interp(np.arange(nu), pin, np.linspace(0, w, k + 1) + np.r_[0, r.uniform(-.03, .03, k - 1), 0]); X = np.zeros((nu, nv, 3)); X[..., 0] = x0 + xs[:, None]; X[..., 1] = y + .05 * np.sin(np.arange(nu) / nu * k * 2 * PI)[:, None] * 1.0; X[..., 2] = (z1 - .030 * np.sin(u * PI))[:, None] - (z1 - z0) * v[None]
        R = np.stack([np.broadcast_to(u[:, None] * L, (nu, nv)), np.broadcast_to(-(z1 - z0) * v[None], (nu, nv))], 2); I = np.arange(nu * nv).reshape(nu, nv); np.save(p, tomber(X, R, fixes=I[pin, 0], duree=1.5 if VITE else 3.0, raide=1.0e-3, soi=.009, sous=14 if VITE else 24, g=9.81 if VITE else 6.0, graine=graine, bavard="toile"))
    X = np.load(p); q = make("toile", X.reshape(-1, 3).tolist(), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)], "photo_toile", True); m = q.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; tube([(x0 - .8, y, z1 + .02), ((x0 + x1) / 2, y, z1 - .02), (x1 + .8, y, z1 + .02)], .006, "ficelle" if os.path.exists(os.path.join(TEX, "ficelle_albedo.webp")) else "fil", 8)


def pieds(x, y, rz):
    """Two bare feet under the blanket. Nobody was standing there."""
    from teryel_v3 import BLEND3
    a = set(bpy.data.objects)
    with bpy.data.libraries.load(BLEND3) as (src, dst):
        dst.objects = [n for n in src.objects if "jambe" in n or "pied" in n]
    print("pieds :", [o.name for o in dst.objects])
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = None; o.modifiers.clear() if o.type == "MESH" else None; o.matrix_world = Tr(x, y, SOL) @ Rz(rz)


def cour_1930(sauf=()):
    import objets_cour
    charger("cour", [k for k in ("cour_sol", "cour_mur_axxam", "cour_mur_nord", "cour_mur_ouest", "toit_tuiles", "cour_trottoir") if k in carnet("cour") and k not in sauf])
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.80, .88, 1, 1); b.inputs[1].default_value = .55
    l = bpy.data.lights.new("soleil", "SUN"); l.energy, l.angle, l.color = 3.2, math.radians(9), (1, .96, .88); o = bpy.data.objects.new("soleil", l); o.rotation_euler = Vector((.62, .80, -.95)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    tissu("photo_haik", .74, .9); tissu("photo_toile", .22, .95); tissu("photo_peau", .36, .55); material_simple("photo_blanc", .62, .12); tissu("photo_foulard", .05, .9)


def tapis_sol(cx, cy, w, h, rz=0.0, mat="tapis_salon"):
    if not os.path.exists(os.path.join(TEX, mat + "_albedo.webp")):
        mat = "tapis"
    n = 24; r = np.random.default_rng(8); q = make("tapis", [((i / n - .5) * w, (j / n - .5) * h, .010 + .008 * math.sin(i * .8 + j * .5) * math.sin(j * .7)) for i in range(n + 1) for j in range(n + 1)], [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)], mat, True, [(i / n, j / n) for i in range(n + 1) for j in range(n + 1)]); q.data.transform(Tr(cx, cy, SOL + .012) @ Rz(rz))


def chaise(x, y, rz):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MODELES, "salon", "chaise_salon.glb")); f = carnet("salon")["chaise_salon"]
    for o in [q for q in bpy.data.objects if q not in a and q.type == "MESH"]:
        for i, m in enumerate(o.data.materials):
            k = m.name.lstrip("_").split(".")[0]; m.name = "_" + k; o.data.materials[i] = material(k)
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); v = np.array([p.co[:] for p in o.data.vertices]); c = (v.min(0) + v.max(0)) / 2; o.data.transform(Tr(x, y, SOL) @ Rz(rz) @ Tr(-c[0], -c[1], -v[:, 2].min()))


def viser(o, v, angle, w, h, flou=0.0):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(angle); q = bpy.data.objects.new("c", c); sc.collection.objects.link(q); sc.camera = q; q.location = o; q.rotation_euler = (Vector(v) - Vector(o)).to_track_quat("-Z", "Y").to_euler(); c.dof.use_dof = True; c.dof.focus_distance = (Vector(v) - Vector(o)).length; c.dof.aperture_fstop = 5.6 if not flou else flou; c.sensor_height = 100; c.lens = 50 / math.tan(math.radians(angle) / 2)
    sc.render.resolution_x, sc.render.resolution_y = w, h


def poser_scene(n):
    preparer(); room("vue"); cour_1930(); b = n.endswith("_b"); n = n.replace("_b", "")
    if n == "femme":                                                           # by the stone wall of the old house
        femme(2.55, 10.15, .10, tete=-.10, graine=1, oeil=1); viser((2.50, 6.75, 1.02), (2.55, 10.15, .66), 33, 900, 1200)
    if n == "soeurs":
        toile(1.62, 3.72, 10.72, 1.98, -.02, 3); tapis_sol(2.65, 9.95, 1.7, 1.0, .04); chaise(2.30, 10.20, PI if False else 0.0); femme(2.30, 10.12, .10, assise=True, graine=2, tete=.05, oeil=1); femme(2.98, 10.28, -.12, k=1.03, graine=3, oeil=-1, tete=(-.75 if b else -.05)); viser((2.65, 6.30, 1.08), (2.65, 10.2, .64), 31, 960, 1200)
    if n == "famille":
        toile(1.45, 4.15, 10.78, 2.02, .10, 5); tapis_sol(2.80, 9.95, 2.2, 1.1, -.03)
        if not b:
            femme(2.15, 10.12, .16, k=1.05, graine=4, oeil=1); pieds(3.86, 10.90, .06)
        femme(2.86, 10.22, 0.0, k=1.0, graine=5, oeil=-1, tete=.06); femme(3.38, 10.02, -.18, k=.66, graine=6, oeil=1, large=.92, tete=-.05); viser((2.78, 5.70, 1.10), (2.84, 10.1, .66), 32, 1000, 1200)
    if n == "tirage":                                                          # 21 November 1959
        femme(2.32, 10.05, .12, k=.98, graine=7, oeil=1); femme(2.98, 10.22, -.10, k=1.12, graine=8, oeil=-1, large=1.05, tete=.10); viser((2.62, 6.9, 1.05), (2.64, 10.1, .74), 33, 700, 1400)


def prise(n, spp=48):
    poser_scene(n); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 10 if VITE else spp; sc.cycles.use_denoising = True; sc.render.resolution_percentage = 60 if VITE else 100; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = .10; sc.render.filepath = os.path.join(D, n + ("_vite" if VITE else "") + ".png"); bpy.ops.render.render(write_still=True); print("prise", n, flush=True)


# ---------------------------------------------------------------- the prints
def epreuve(n, l, h, graine, gratte=(), pli=None, marge=.030, cadre=None):
    """Gelatin silver print, l x h metres, 1024 x 1024 once laid: slow film blind to red, soft lens, sepia, silver coming up in the shadows, damp, cracks; gratte: faces somebody scraped off, (x, y, radius) in the picture. Returns colour and relief."""
    N = 1024; p = os.path.join(D, n + ".png"); p = p if os.path.exists(p) else os.path.join(D, n + "_vite.png"); q = Image.open(p).convert("RGB")
    if cadre:
        a, b, c, d = cadre; q = q.crop((int(a * q.size[0]), int(b * q.size[1]), int(c * q.size[0]), int(d * q.size[1])))
    mx, my = int(N * marge / l), int(N * marge / h); g = np.asarray(q.resize((N - 2 * mx, N - 2 * my), Image.LANCZOS), np.float32) / 255; g = g @ np.array([.10, .36, .54], np.float32); u, v = grid(N); r = np.random.default_rng(graine)
    g = blur(g, .8) * .75 + blur(g, 2.6) * .25; g = g + .22 * np.clip(blur(np.clip(g - .72, 0, 1), 14), 0, 1) * 2; lo, hi = np.quantile(g, .015), np.quantile(g, .995); g = np.clip((g - lo) / (hi - lo), 0, 1); g = g ** 1.12; g = g * g * (3 - 2 * g) * .55 + g * .45
    P = np.zeros((N, N), np.float32); P[my:N - my, mx:N - mx] = g; ins = np.zeros((N, N), np.float32); ins[my:N - my, mx:N - mx] = 1; dist = np.minimum(np.minimum(u, 1 - u) * l - marge, np.minimum(v, 1 - v) * h - marge)                     # metres inside the picture
    a, b, c, f = champ(N, graine * 10 + 1, 2.0, 2), champ(N, graine * 10 + 2, 1.7, 7), champ(N, graine * 10 + 3, 1.2, 40), spectral(N, graine * 10 + 4, .35, 160)
    P = P * (1 - .34 * smooth(np.hypot((u - .5) * 1.1, v - .5), .34, .74)) + f * .017 * ins; pale = smooth(a + .35 * (1 - smooth(dist, 0, .03)), .55, 1.05); P = P * (1 - .42 * pale) + .42 * pale * (.42 + .5 * P)
    C = mix(rgb(33, 23, 17), rgb(120, 92, 64), smooth(P, 0, .52)); C = mix(C, rgb(214, 196, 158), smooth(P, .42, 1.0)); papier = mix(rgb(206, 190, 154), rgb(176, 152, 108), smooth(b * .7 + a * .3, .35, .85)); C = mix(papier, C, ins)
    argent = (1 - smooth(P, .04, .34)) * smooth(a * .8 + b * .2 + .45 * (1 - smooth(dist, 0, .045)), .66, 1.15) * ins; C = mix(C, rgb(126, 128, 132), argent * .42)                                    # silver mirror in the blacks
    au = smooth(np.abs(a - .60 + .04 * (c - .5)), .016, .002) * smooth(b, .35, .6); mou = smooth(a, .600, .66); C = mix(C, rgb(126, 92, 52), au * .42 + mou * .16); t = smooth(blur(champ(N, graine * 10 + 5, .75, 60), 1.0), .74, .82) * smooth(blur(b, 4), .50, .75); C = mix(C, rgb(112, 74, 40), t * .55)      # tide line, foxing
    H = -t * .00004 + (blur(f, 1.2)) * .000012; d_, i_ = voronoi(N, 170, graine * 10 + 6, 1, wobble=.02); d2, _ = voronoi(N, 1500, graine * 10 + 7, 1, wobble=.006); z = smooth(a * .75 + blur(b, 3) * .25 + .18 * (1 - smooth(dist, 0, .02)), .66, .82) * ins; fe = np.clip(smooth(np.gradient(i_.astype(np.float32))[0] ** 2 + np.gradient(i_.astype(np.float32))[1] ** 2, 0, .5), 0, 1); C = mix(C, papier * 1.04, np.clip(fe * z, 0, 1) * .75); H = H - fe * z * .00006                  # cracked gelatin
    rayures = np.clip(scratches(N, graine * 10 + 8, thr=2.35), 0, 1); C = mix(C, papier, rayures * .45 * ins)
    if pli is not None:                                                        # fold, whitened on the crest
        k, e = pli; o = np.abs((v - k - e * (u - .5) + .0012 * np.sin(u * 17 + graine) + .0006 * (b - .5)) * h) / .0010; m = np.exp(-o * o); C = mix(C, papier * 1.06, m * (.45 + .5 * c)); H = H + m * .00022
    if gratte:                                                                 # a needle, back and forth, until the paper shows
        S_ = 3; im = Image.new("L", (N * S_, N * S_), 0); dr = ImageDraw.Draw(im)
        for x, y, R in gratte:
            cx, cy = mx + x * (N - 2 * mx), my + y * (N - 2 * my); th = r.uniform(.5, .9); ax, ay = R / l * N, R / h * N
            for j in range(330):
                w = r.normal(0, .36, 2); w *= min(1, 1.05 / max(np.hypot(*w), 1e-6)); an = th + r.choice([0, 0, 0, .9, -1.1]) + r.normal(0, .16); L_ = r.gamma(3.2, .19) * 1.0; pts = [((cx + (w[0] + math.cos(an) * L_ * (s - .5) + .05 * math.sin(s * 5 + j)) * ax) * S_, (cy + (w[1] - math.sin(an) * L_ * (s - .5)) * ay) * S_) for s in np.linspace(0, 1, 7)]; dr.line(pts, fill=int(r.uniform(150, 255)), width=int(r.choice([1, 2, 2, 3, 3, 5])), joint="curve")
            for j in range(9):                                                 # slips of the hand
                an = th + r.normal(0, .25); L_ = r.uniform(1.6, 2.9); pts = [((cx + (r.normal(0, .012) + math.cos(an) * L_ * (s - .28)) * ax) * S_, (cy + (.1 * j - .45 - math.sin(an) * L_ * (s - .28)) * ay) * S_) for s in np.linspace(0, 1, 9)]; dr.line(pts, fill=170, width=2, joint="curve")
        e = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255; plein = smooth(blur(e, 3.0), .62, .86); e = np.clip(np.maximum(e, plein) * (.80 + .4 * c), 0, 1); C = mix(C, mix(rgb(222, 210, 180), rgb(190, 170, 130), c), e * ins); H = H - e * ins * .00009; bord = np.clip(blur(e, 1.2) - e, 0, 1); C = C * (1 - .35 * bord * ins)[..., None]
    dents = np.minimum(np.minimum(u * l, (1 - u) * l), np.minimum(v * h, (1 - v) * h)); C = C * (1 - .30 * (1 - smooth(dents, 0, .006)))[..., None]; return np.clip(C, 0, 1), H, argent


def ecrire(nom, taille, *a, **k):
    C, H, ar = epreuve(*a, **k); save(nom, C, H, np.clip(.42 - .20 * ar, .05, 1), size=taille, ao_k=0)


@mat(.40, "photo1 : la femme seule, visage gratté (cadre_1)", 1024, True)
def portrait_femme():
    ecrire("portrait_femme", .40, "femme", .30, .40, 71, gratte=[VISAGES["femme"][0]], marge=.012)


@mat(.40, "nouvelle matière : la même photo, intacte (buffet du salon)", 1024, True)
def portrait_femme_salon():
    ecrire("portrait_femme_salon", .40, "femme", .26, .34, 72, marge=.010)


@mat(.30, "photo2 : les deux sœurs (cadre_2)", 1024, True)
def portrait_soeurs():
    ecrire("portrait_soeurs", .30, "soeurs", .24, .30, 73, marge=.010, pli=(.70, .06))


@mat(.27, "nouvelle matière : les deux sœurs, une autre pose (buffet du salon)", 1024, True)
def portrait_soeurs_salon():
    ecrire("portrait_soeurs_salon", .27, "soeurs_b", .20, .27, 74, marge=.009)


@mat(.44, "photo3 : la famille, un visage gratté, deux pieds nus sous la toile (cadre_3)", 1024, True)
def portrait_famille():
    ecrire("portrait_famille", .44, "famille", .34, .44, 75, gratte=[VISAGES["famille"][0]], marge=.013)


@mat(.72, "nouvelle matière : la famille ; la femme grattée n'y est plus (grand cadre du salon)", 1024, True)
def portrait_famille_salon():
    ecrire("portrait_famille_salon", .72, "famille_b", .55, .72, 76, marge=.020)


VISAGES = dict(femme=[(.50, .165, .030)], famille=[(.20, .20, .024)])            # x, y in the picture, radius in metres on the print


def essai(o, sortie):
    """The cloth alone, from three sides."""
    global SOL
    preparer(); tissu("photo_haik", .74, .9); tissu("photo_foulard", .05, .9); tissu("photo_peau", .36, .55); material_simple("photo_blanc", .62, .12); z = SOL
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .30
    for i, a in enumerate((0, -.8, 2.6)):
        femme(i * 1.15, 0, a, **o)
    l = bpy.data.lights.new("s", "SUN"); l.energy, l.angle = 3, .1; q = bpy.data.objects.new("s", l); q.rotation_euler = Vector((.62, .80, -.95)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(q)
    viser((1.15, -5.6, .95), (1.15, 0, .68), 19, 1200, 640); sc = bpy.context.scene; sc.cycles.samples = 8; sc.render.engine = "CYCLES"; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"; sc.render.filepath = sortie; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    if "essai" in sys.argv:
        essai(eval("dict(%s)" % sys.argv[2]), sys.argv[3]); sys.exit()
    L = [a for a in sys.argv[1:] if not a.startswith("--")] or ["femme", "soeurs", "soeurs_b", "famille", "famille_b", "tirage"]
    for n in L:
        if "--tirer" not in sys.argv:
            prise(n)
