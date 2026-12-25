"""Materials of the trees that stand around the player and of the Akfadou forest. The sprigs are modelled leaf by leaf in Blender, then photographed straight on: colour with the shade the leaves cast on one another, cover, true normals.

`python pipeline/textures_foret.py [name ...]`
"""
import tempfile
from textures_vegetal import *
from textures_vegetal import _teinte
import textures_vegetal as _tv
from make_textures import OUT

NOMS = []
PI = math.pi


def mat(*a, **k):
    d = mat_(*a, **k)
    def deco(f):
        NOMS.append(f.__name__); return d(f)
    return deco


_n = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def repere(d, haut=(0, 0, 1.)):
    """Frame whose Y runs along d and whose Z looks as much upwards as it can."""
    d = _n(np.asarray(d, float)); x = np.cross(d, np.asarray(haut, float)); x = _n(x) if np.linalg.norm(x) > 1e-3 else np.array((1., 0, 0)); return np.stack([x, d, np.cross(x, d)], 1)


class Rameau:
    """Sprig laid in the XY plane, its foot at the origin, growing towards +Y, seen from +Z."""
    def __init__(s, graine):
        s.g = np.random.default_rng(graine); s.V, s.F, s.C, s.D, s.n = [], [], [], [], 0

    def nappe(s, P, C, D):
        """Grid of points (a, b, 3) with a colour for each side."""
        a, b = P.shape[:2]; k = s.n; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); q = (k + i * b + j).ravel(); s.V.append(P.reshape(-1, 3)); s.C.append(np.clip(np.broadcast_to(C, P.shape), 0, 1).reshape(-1, 3)); s.D.append(np.clip(np.broadcast_to(D, P.shape), 0, 1).reshape(-1, 3)); s.F.append(np.stack([q, q + 1, q + b + 1, q + b], 1)); s.n += a * b

    def tige(s, P, r0, r1, col, cotes=8):
        P = np.asarray(P, float); T = _n(np.gradient(P, axis=0)); n = len(P); X = _n(np.cross(T, (.13, .05, 1.))); Y = np.cross(T, X); a = np.linspace(0, 2 * PI, cotes + 1); r = (r0 + (r1 - r0) * np.linspace(0, 1, n))[:, None, None]; Q = P[:, None] + r * (X[:, None] * np.cos(a)[None, :, None] + Y[:, None] * np.sin(a)[None, :, None]); c = np.asarray(col, float) * s.g.uniform(.86, 1.12, (n, 1, 1)); s.nappe(Q, c, c)

    def boule(s, p, r, col, etire=1.0, d=(0, 0, 1.)):
        M = repere(d); u, v = np.meshgrid(np.linspace(0, PI, 11), np.linspace(0, 2 * PI, 17), indexing="ij"); Q = np.stack([np.sin(u) * np.cos(v), np.cos(u) * etire, np.sin(u) * np.sin(v)], -1) * r; s.nappe(np.asarray(p) + Q @ M.T, np.asarray(col, float) * (1 + .10 * np.sin(v * 3)[..., None]), col)

    def limbe(s, p, M, L, l, forme, dessus, dessous, nerv=8, angle=.55, plie=.25, tombe=.25, onde=.03, bord=None, sec=0.0, nu=30, nv=12, clair=1.32, pet=0.0):
        """One leaf: p foot, M frame (Y along the leaf, Z its face). forme(t): half width in shares of l. nerv: pairs of side veins. sec 0..1: how far it has dried from the rim. bord: colour of the dry rim."""
        g = s.g; t = np.linspace(0, 1, nu + 1)[:, None]; b = np.linspace(-1, 1, nv + 1)[None, :]; w = np.clip(forme(t), 0.004, None) * l; x = b * w * (1 + .10 * g.normal() * b); y = t * L * np.ones_like(b); f = g.uniform(0, 6.28, 5); z = np.abs(x) * plie - tombe * L * t ** 2 + onde * L * np.sin(t * 9 + f[0]) * b ** 2 + onde * .6 * L * np.sin(t * 17 + b * 3 + f[1]) * np.abs(b); x = x + L * .06 * math.sin(f[2]) * t ** 2
        P = np.stack([x, y, z], -1); k = (t * nerv - np.abs(x) / L * nerv * angle * 1.5) % 1; v = np.clip(1 - np.abs(k - .5) / .17, 0, 1) * (np.abs(b) < .93) * .55; v = np.maximum(v, np.clip(1 - np.abs(b) * w / (.030 * l + .0004), 0, 1)); e = np.abs(b); br = .5 + .25 * np.sin(t * 13 + f[3]) * np.cos(b * 4 + f[4]) + .25 * np.sin(t * 31 + b * 9 + f[1])
        c = np.asarray(dessus, float) * (.90 + .20 * br)[..., None]; c = c * (1 - .16 * (1 - v) * np.exp(-((k - .5) / .30) ** 2))[..., None]; c = c + (np.asarray(dessus, float) * clair + .045 - c) * v[..., None]; d = np.asarray(dessous, float) * (.94 + .12 * br)[..., None]; d = d + (np.asarray(dessous, float) * 1.14 - d) * v[..., None]
        if sec > 0:
            m = np.clip((np.maximum(e ** 3, t ** 4) * .8 + br * .5 - (1.25 - 1.2 * sec)) / .22, 0, 1)[..., None]; q = np.asarray(bord if bord is not None else (.36, .22, .12), float); c = c + (q * (.8 + .4 * br[..., None]) - c) * m; d = d + (q * 1.12 - d) * m
        s.nappe(np.asarray(p) + P @ M.T, c, d)
        if pet:                                                                # stalk
            a = np.asarray(p) - M[:, 1] * pet + M[:, 2] * pet * .15; s.tige(np.stack([a, (a + np.asarray(p)) / 2 - M[:, 2] * pet * .1, np.asarray(p), np.asarray(p) + M[:, 1] * L * .06]), .0011, .0008, np.asarray(dessus) * 1.15, 6)

    def courbe(s, p, d, L, n=14, souple=.10, monte=0.0):
        P = [np.asarray(p, float)]; d = _n(np.asarray(d, float))
        for _ in range(n):
            d = _n(d + s.g.normal(0, souple, 3) * (1, 1, .5) + np.array((0, monte, 0))); P.append(P[-1] + d * L / n)
        return np.array(P)

    def photo(s, taille, m, ombre=.62):
        """Seen from above, in a square of `taille` metres: colour, cover, normals, shade."""
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new("a"); V, Fc = np.concatenate(s.V), np.concatenate(s.F); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel().astype(np.float32)); me.loops.add(len(Fc) * 4); me.loops.foreach_set("vertex_index", Fc.ravel().astype(np.int32)); me.polygons.add(len(Fc)); me.polygons.foreach_set("loop_start", np.arange(len(Fc), dtype=np.int32) * 4); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fc), bool))
        for n, c in (("C", s.C), ("D", s.D)):
            c = np.concatenate(c); me.attributes.new(n, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(len(c))].ravel().astype(np.float32))
        ob = bpy.data.objects.new("a", me); sc.collection.objects.link(ob); q = bpy.data.materials.new("m"); q.use_nodes = True; T = q.node_tree; T.nodes.clear(); N = lambda k: T.nodes.new("ShaderNode" + k); a, b, ge, mi, ao, em, o = N("Attribute"), N("Attribute"), N("NewGeometry"), N("Mix"), N("AmbientOcclusion"), N("Emission"), N("OutputMaterial"); a.attribute_name, b.attribute_name = "C", "D"; mi.data_type = "RGBA"; ao.samples = 2; ao.inputs["Distance"].default_value = taille * .10; Lk = T.links.new; Lk(ge.outputs["Backfacing"], mi.inputs[0]); Lk(a.outputs[0], mi.inputs[6]); Lk(b.outputs[0], mi.inputs[7]); Lk(em.outputs[0], o.inputs[0]); me.materials.append(q)
        vm = N("VectorMath"); vm.operation = "MULTIPLY_ADD"; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5, .5, .5); Lk(ge.outputs["Normal"], vm.inputs[0]); cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = taille; co = bpy.data.objects.new("c", cd); co.location = (0, taille / 2, 5); sc.collection.objects.link(co); sc.camera = co
        sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = m; sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"; R_ = []; f = os.path.join(tempfile.mkdtemp(), "a.png")
        for src in (mi.outputs[2], vm.outputs[0], ao.outputs["AO"]):
            Lk(src, em.inputs[0]); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = "Non-Color"; x = np.empty(m * m * 4, np.float32); im.pixels.foreach_get(x); bpy.data.images.remove(im); R_.append(x.reshape(m, m, 4)[::-1])
        c, n, a = R_; al = c[..., 3]; ao_ = a[..., 0]; return np.clip(c[..., :3] * (1 - ombre + ombre * ao_)[..., None], 0, 1), al, n[..., :3] * 2 - 1, ao_


def planche3d(nom, cellules, taille, rough, graine, sortie=1024, m=1024, relief=.85):
    """Four sprigs on a 2 x 2 sheet."""
    n = 2 * m; C, A_, N_, O = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32), np.zeros((n, n, 3), np.float32), np.ones((n, n), np.float32)
    for k, f in enumerate(cellules):
        q = Rameau(graine + k); f(q, k); c, al, no, ao = q.photo(taille, m); al = al.copy(); al[:3] = 0; al[:, :5] = 0; al[:, -5:] = 0; X, Y = (k % 2) * m, (k // 2) * m; from scipy.ndimage import distance_transform_edt; i = distance_transform_edt(al < .5, return_distances=False, return_indices=True); W = np.s_[Y:Y + m, X:X + m]; C[W], A_[W], N_[W], O[W] = etale(c, al), al, no[i[0], i[1]], ao[i[0], i[1]]
    N_ = N_ * (relief, relief, 1) + (0, 0, .15); N_ = _n(N_); e = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((sortie, sortie), Image.LANCZOS)) if sortie != n else (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); p = os.path.join(OUT, nom)
    Image.fromarray(np.dstack([e(C), e(smooth(A_, .15, .75))])).save(p + "_albedo.webp", quality=90, method=4, exact=True); Image.fromarray(e(N_ * .5 + .5)).save(p + "_normal.webp", quality=92, method=4); Image.fromarray(e(np.stack([O * .8 + .2, np.full_like(O, rough) - .10 * (O - .5), np.zeros_like(O)], -1))).save(p + "_orm.webp", quality=88, method=4); print("ok", nom, "couverture %.0f %%" % (100 * A_.mean()), flush=True)


def _ton(g, pal, e=.10):
    i = g.integers(len(pal)); j = g.integers(len(pal)); return np.clip((np.asarray(pal[i], float) + (np.asarray(pal[j], float) - pal[i]) * g.random() * .6) / 255 * (1 + g.normal(0, e)), 0, 1)


# ------------------------------------------------------------------ evergreen oak
@mat(.40, "nouvelle matière : rameaux de chêne vert (découpés par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def feuilles_chene_vert():
    """Holly-like leaves, dark and leathery above, grey felt below, in tufts at the ends of the twigs; a few acorns."""
    V, D = [(50, 57, 36), (60, 67, 42), (42, 49, 32), (74, 77, 48)], [(134, 136, 112), (122, 126, 102)]
    forme = lambda t: (np.sin(PI * np.clip(t, 0, 1) ** .80) ** .75) * .5 * (1 + .055 * np.abs((t * 9) % 1 - .5) * 4 - .055)
    def branche(q, p, d, L, r, niv):
        g = q.g; P = q.courbe(p, d, L, 12, .10); q.tige(P, r, r * .5, (.30, .26, .21)); a = g.uniform(0, 6.28)
        for i in range(3, 13):
            for _ in range(1 if i < 9 else 2):
                a += 2.4; T = _n(P[i] - P[i - 1]); n = np.cross(T, (0, 0, 1.)); e = _n(T * g.uniform(.45, .95) + n * math.cos(a) * 1.0 + np.array((0, 0, 1.)) * (.25 + .45 * math.sin(a))); l = g.uniform(.036, .062) * (1.1 - .25 * (i > 10)); sec = g.random() < .07; q.limbe(P[i] + e * .006, repere(e, _n(np.array((0, 0, 1.)) + g.normal(0, .38, 3))), l, l * g.uniform(.44, .58), forme, _ton(g, [(104, 78, 48), (92, 70, 46)] if sec else V), _ton(g, D), 7, .7, g.uniform(-.35, -.05), g.uniform(.05, .35), .015, sec=.3 * sec, nu=36, nv=8, pet=.007)
        if niv:
            for k in range(niv):
                i = 2 + int(k * 8 / niv) + int(g.integers(2)); T = _n(P[i] - P[i - 1]); sg = 1 if k % 2 else -1; branche(q, P[i], T * .8 + np.cross(T, (0, 0, 1.)) * sg * g.uniform(.6, .9) + (0, 0, g.uniform(-.1, .35)), L * g.uniform(.46, .62), r * .6, 0)
        return P
    def cel(q, k):
        g = q.g; P = branche(q, (0, -.02, 0), (g.uniform(-.12, .12), 1, .05), (.31, .28, .32, .26)[k], .0030, (6, 7, 5, 6)[k])
        for _ in range((0, 3, 0, 1)[k]):                                       # acorns
            i = int(g.integers(6, 11)); p = P[i] + np.array((g.normal(0, .02), .01, .022)); d = _n(np.array((g.normal(0, .5), -.6, .5))); q.boule(p, .0062, (.40, .27, .13), 1.65, d); q.boule(p - d * .006, .0072, (.36, .33, .26), .75, d)
    planche3d("feuilles_chene_vert", [cel] * 4, .40, .52, 21001)


# ------------------------------------------------------------------ ash
@mat(.47, "nouvelle matière : rameaux de frêne en novembre (découpés par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def feuilles_frene():
    """Narrow-leaved ash turning yellow and purple: leaves of nine to thirteen leaflets, facing pairs, some fallen, bunches of dry keys, black buds."""
    V, D = [(150, 134, 48), (128, 122, 46), (106, 112, 46), (162, 118, 44), (120, 76, 48)], [(168, 158, 92), (150, 146, 88)]; forme = lambda t: np.sin(PI * np.clip(t, 0, 1) ** .72) ** .95 * .5
    def palme(q, p, d, L, teinte, trous=.10):
        g = q.g; d = _n(d); P = q.courbe(p, d, L, 12, .05); P[:, 2] -= np.linspace(0, 1, 13) ** 2 * L * .18; q.tige(P, .0012, .0006, teinte * .9, 6); n = int(g.integers(4, 7))
        for j in range(n + 1):
            t = .24 + .72 * j / n; i = min(11, int(t * 12)); T = _n(P[i + 1] - P[i]); o = P[i] + (P[i + 1] - P[i]) * (t * 12 - i)
            for sg in ((-1, 1) if j < n else (0,)):
                if g.random() < trous:
                    continue
                e = _n(T * (.62 if sg else 1) + np.cross(T, (0, 0, 1.)) * sg * .95 + (0, 0, g.normal(0, .22))); l = L * .34 * (1 - .35 * abs(t - .55)) * g.uniform(.85, 1.1); q.limbe(o, repere(e, _n(np.array((0, 0, 1.)) + g.normal(0, .30, 3))), l, l * g.uniform(.24, .31), forme, teinte * g.uniform(.88, 1.12), _ton(g, D), 9, .8, g.uniform(.05, .40), g.uniform(.05, .45), .02, sec=g.uniform(.05, .55), bord=(.42, .26, .13), nu=22, nv=8)
    def cel(q, k):
        g = q.g; P = q.courbe((0, -.02, 0), (g.uniform(-.1, .1), 1, 0), .36, 14, .05); q.tige(P, .0042, .0026, (.42, .40, .33)); q.boule(P[-1], .0045, (.06, .055, .05), 1.5, (0, 1, 0))
        for j, i in enumerate((4, 7, 10, 13)):
            T = _n(P[i] - P[i - 1])
            for sg in (-1, 1):
                q.boule(P[i] + np.cross(T, (0, 0, 1.)) * sg * .004, .0028, (.07, .06, .05), 1.3, (sg, 1, 0))
                if g.random() > (.12, .30, .22, .62)[k]:
                    palme(q, P[i], T * g.uniform(.35, .75) + np.cross(T, (0, 0, 1.)) * sg + (0, 0, g.uniform(-.3, .5)), g.uniform(.17, .23), _ton(g, V), (.06, .14, .10, .30)[k])
        if k in (1, 3):                                                        # keys
            for _ in range(16):
                p = P[int(g.integers(9, 13))]; d = _n(np.array((g.normal(0, .5), -.5, g.normal(.3, .3)))); a = q.courbe(p, d, .04, 5, .1); q.tige(a, .0005, .0005, (.40, .32, .20), 5); l = g.uniform(.030, .038); q.limbe(a[-1], repere(d, _n(g.normal(0, 1, 3) + (0, 0, 1))), l, l * .24, lambda t: np.clip(np.sin(PI * t ** 1.3), 0, 1) ** .6 * .5, (.52, .39, .22), (.52, .40, .24), 1, nu=12, nv=6)
    planche3d("feuilles_frene", [cel] * 4, .47, .72, 21101)


# ------------------------------------------------------------------ lentisk
@mat(.385, "nouvelle matière : rameaux de lentisque et ses baies (découpés par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def feuilles_lentisque():
    """Mastic bush: small leathery leaflets in even pairs on a winged stalk, deep green, some gone wine red in the cold; red and black berries."""
    V, D = [(62, 73, 42), (74, 83, 47), (53, 63, 37), (86, 88, 52)], [(112, 124, 82), (124, 130, 90)]; Rg = [(84, 48, 34), (98, 66, 40), (74, 42, 34)]; forme = lambda t: np.sin(PI * np.clip(t, 0, 1) ** .85) ** .70 * .5
    def cel(q, k):
        g = q.g
        def brin(p, d, L, r, n):
            P = q.courbe(p, d, L, 12, .07); q.tige(P, r, r * .5, (.36, .24, .18)); a = g.uniform(0, 6.28)
            for i in range(2, 13):
                a += 2.4; T = _n(P[i] - P[i - 1]); e = _n(T * .55 + np.cross(T, (0, 0, 1.)) * math.cos(a) + np.array((0, 0, 1.)) * (.2 + .4 * math.sin(a))); l = g.uniform(.052, .082); Q = q.courbe(P[i], e, l, 6, .05); rouge = g.random() < (.04, .13, .07, .22)[k]; c = _ton(g, Rg if rouge else V); q.tige(Q, .0011, .0008, c * .95, 5); m = int(g.integers(3, 6))
                for j in range(m):
                    o = Q[1] + (Q[-1] - Q[1]) * (j + .4) / (m - .4); t_ = _n(Q[-1] - Q[0])
                    for sg in (-1, 1):
                        f = _n(t_ * (.45 + .3 * j / m) + np.cross(t_, (0, 0, 1.)) * sg + (0, 0, g.normal(.05, .20))); w = l * .42 * g.uniform(.85, 1.1); q.limbe(o, repere(f, _n(np.array((0, 0, 1.)) + g.normal(0, .25, 3))), w, w * .42, forme, c * g.uniform(.90, 1.10), _ton(g, D), 5, .7, g.uniform(-.2, .2), .1, .01, nu=14, nv=6, clair=1.14)
                if n and i in (3, 5, 7, 9)[:n]:
                    sg = 1 if i % 4 == 1 else -1; brin(P[i], T * .8 + np.cross(T, (0, 0, 1.)) * sg * g.uniform(.5, .9) + (0, 0, .15), L * g.uniform(.48, .66), r * .7, 0)
                if g.random() < (.18, .10, .30, .05)[k]:
                    for _ in range(9):
                        q.boule(P[i] + g.normal(0, .0065, 3) + (0, 0, .008), g.uniform(.0018, .0026), (.45, .07, .05) if g.random() < .7 else (.08, .06, .07))
        brin((0, -.015, 0), (g.uniform(-.1, .1), 1, 0), .27, .0026, 4)
    planche3d("feuilles_lentisque", [cel] * 4, .385, .50, 21201)


# ------------------------------------------------------------------ zean oak
@mat(.58, "nouvelle matière : rameaux de chêne zéen en novembre (découpés par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def feuilles_zeen():
    """Large leaves with eight to twelve blunt teeth a side, gathered at the ends of the twigs; in November some are still green, most yellow or russet, and they stay on dead."""
    pal = ([(92, 100, 44), (112, 112, 48), (78, 90, 42)], [(132, 114, 54), (116, 106, 52), (138, 106, 56)], [(120, 82, 48), (104, 70, 44), (134, 96, 58)], [(98, 70, 48), (86, 62, 44), (112, 80, 54)]); D = [(150, 140, 96), (142, 124, 84)]
    def cel(q, k):
        g = q.g
        def brin(p, d, L, r, bouts):
            P = q.courbe(p, d, L, 12, .08); q.tige(P, r, r * .55, (.36, .32, .26)); a = g.uniform(0, 6.28)
            for i in [4, 6, 7, 8, 9, 10, 10, 11, 11, 12, 12, 12, 12, 12]:
                a += 2.4; T = _n(P[i] - P[i - 1]); e = _n(T * g.uniform(.25, .85) + np.cross(T, (0, 0, 1.)) * math.cos(a) * 1.05 + np.array((0, 0, 1.)) * (.12 + .42 * math.sin(a))); l = g.uniform(.090, .145); n = int(g.integers(7, 11)); ph = g.uniform(0, 1); de = g.uniform(.13, .22)
                forme = lambda t, n=n, ph=ph, de=de: np.clip(np.sin(PI * np.clip(t, 0, 1) ** 1.22), 0, 1) ** .72 * .5 * (1 - de * (1 - np.abs(np.sin(PI * (t * n + ph))) ** .8) * np.clip(t * 6, 0, 1))
                u = g.random(); c = _ton(g, pal[k] if u < .72 else pal[min(3, k + 1)] if u < .9 else pal[max(0, k - 1)]); q.limbe(P[i] + e * .010, repere(e, _n(np.array((0, 0, 1.)) + g.normal(0, .42, 3))), l, l * g.uniform(.50, .62), forme, c, _ton(g, D) if k < 3 else c * 1.12, n, .62, g.uniform(.0, .35), g.uniform(.05, .50) * (1 + .5 * (k > 1)), .028 * (1 + k * .5), sec=g.uniform(0, .30) + .13 * k, bord=(.38, .24, .14), nu=64, nv=14, pet=.012)
            for i in range(bouts):
                j = 2 + int(i * 7 / max(1, bouts)); T = _n(P[j] - P[j - 1]); sg = 1 if i % 2 else -1; brin(P[j], T * .85 + np.cross(T, (0, 0, 1.)) * sg * g.uniform(.65, .95) + (0, 0, g.uniform(-.1, .3)), L * g.uniform(.45, .60), r * .62, 0)
        brin((0, -.03, 0), (g.uniform(-.1, .1), 1, 0), (.44, .42, .45, .40)[k], .0046, (3, 4, 3, 3)[k])
    planche3d("feuilles_zeen", [cel] * 4, .58, .70, 21301, 2048)


# ------------------------------------------------------------------ bark
def _sillons(n, seed, k, long, large, onde=.0):
    """Furrows that part and join again along V: the zero lines of a drawn-out noise. k: about how many across; long: how much longer than wide the plates are. Returns the distance to the furrow, in shares of a plate."""
    q = spectral(n, seed, .6, k * .55, k * 1.25, (long, 1)); q = q + spectral(n, seed + 1, 1.6, k * 2, k * 9, (long * .45, 1)) * onde; gx, gy = np.roll(q, -1, 1) - np.roll(q, 1, 1), np.roll(q, -1, 0) - np.roll(q, 1, 0); g = np.sqrt(blur((gx * gx + gy * gy) / 4, n / k * .10)) + 1e-6; return np.clip(np.abs(q) / g / (n / k * .25), 0, 1)


def _ecorce(nom, n, size, seed, k, long, clair, fonce, fond, larg, prof, lichen, mousse, ecaille=2.4):
    """Furrowed bark, V along the trunk: long plates parted by furrows, cut across by short cracks, scaly on their backs; lichen on the backs, moss that starts in the hollows and closes over."""
    a, b, g_ = champ(n, seed + 1, 2.4, 2), champ(n, seed + 2, 1.7, 9), spectral(n, seed + 3, .9, 90); e = _sillons(n, seed, k, long, 1, .10); e2 = _sillons(n, seed + 20, k * ecaille, long * .55, 1, .16); e3 = _sillons(n, seed + 40, k * ecaille * 1.1, .45, 1, .20)
    va = champ(n, seed + 6, 1.9, 5, 60, (2, 1)); la = larg * (.35 + 1.5 * va * va + .3 * b); e = np.clip(e + (ec_ := champ(n, seed + 7, 1.4, 30, None, (2, 1)) - .5) * .34, 0, 1); cr = smooth(e, 0, la); dos = np.clip(e, 0, 1) ** .55 * smooth(e, la * .3, la + .25); f1 = (1 - smooth(e2 + ec_ * .25, .0, .42)) * smooth(champ(n, seed + 4, 1.8, 6), .12, .50); f2 = (1 - smooth(e3, .01, .15)) * smooth(champ(n, seed + 5, 1.7, 10), .42, .66); fib = spectral(n, seed + 8, 1.2, 30, 400, (12, 1)); ec = champ(n, seed + 9, 1.6, 22, None, (2.2, 1)); pl = blur(champ(n, seed + 10, 1.2, k * 1.2, k * 4, (long * .5, 1)), 1)
    h = cr * .40 + dos * .46 - f1 * .26 * dos - f2 * .12 * dos + (pl - .5) * .24 * dos + (ec - .5) * .10 * cr + fib * .012 + (a - .5) * .10
    c = mix(rgb(*fonce), rgb(*clair), np.clip(dos * .60 + (pl - .5) * .75 + (a - .5) * .4 + (ec - .5) * .35, 0, 1)); c = mix(c, rgb(*fond), np.clip((1 - cr) * .92 + f1 * dos * .62 + f2 * dos * .40, 0, 1)); c = c * (1 + fib * .050 + g_ * .040)[..., None]; c = mix(c, np.clip(c * np.array((1.12, .98, .84), np.float32), 0, 1), smooth(champ(n, seed + 11, 2.0, 5), .55, .85) * .6)
    li = smooth(champ(n, seed + 12, 1.8, 16) * .55 + champ(n, seed + 13, 2.2, 3) * .55, .80 - lichen * .18, .88 - lichen * .14) * smooth(dos, .3, .8) * min(1, lichen); tl = smooth(champ(n, seed + 14, 2.0, 4), .45, .55); c = mix(c, mix(rgb(142, 146, 128), rgb(146, 138, 98), tl) * (.82 + .32 * ec)[..., None], li * .60); c = mix(c, rgb(78, 84, 58), smooth(champ(n, seed + 15, 2.1, 3), .50, .82) * .28); m = np.zeros_like(a)
    if mousse:
        q = champ(n, seed + 16, 2.3, 2) * .80 + (1 - dos) * .24 + b * .16; m = smooth(q, 1.04 - mousse * .62, 1.20 - mousse * .62); v1, v2 = champ(n, seed + 17, 1.1, 60), spectral(n, seed + 18, .7, 170); c = mix(c, mix(rgb(40, 47, 22), rgb(92, 98, 46), np.clip(v1 * .75 + v2 * .12 + (b - .5) * .6, 0, 1)), m * .94); h = h * (1 - m * .60) + m * (.46 + .20 * b + .12 * v1 + .022 * v2)
    save(nom, c, h * prof, .90 - .06 * dos + .05 * m, size=size, ao_k=1.0)


@mat(1.30, "nouvelle matière : écorce de chêne zéen, avec sa mousse (V le long du tronc)", 2048)
def ecorce_zeen():
    _ecorce("ecorce_zeen", 2048, 1.30, 21401, 17, 4.2, (150, 138, 118), (92, 81, 66), (24, 19, 15), .95, .036, .9, .56, 2.1)


@mat(.80, "nouvelle matière : écorce de chêne vert (V le long du tronc)", 1024)
def ecorce_chene_vert():
    _ecorce("ecorce_chene_vert", 1024, .80, 21451, 16, 3.6, (122, 113, 100), (70, 62, 53), (20, 16, 14), .90, .015, .6, .20, 1.9)


@mat(.90, "nouvelle matière : écorce de frêne (V le long du tronc)", 1024)
def ecorce_frene():
    _ecorce("ecorce_frene", 1024, .90, 21501, 18, 3.4, (166, 157, 136), (112, 104, 88), (46, 40, 32), .72, .013, 1.0, .16, 2.0)


if __name__ == "__main__":
    for k in sys.argv[1:] or NOMS:
        globals()[k](); print("fini", k, flush=True)
