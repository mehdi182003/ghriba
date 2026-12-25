"""Materials of the trees that stand around the player and of the Akfadou forest. The sprigs are modelled leaf by leaf in Blender, then photographed straight on: colour with the shade the leaves cast on one another, cover, true normals.

`python pipeline/textures_foret.py [name ...]`
"""
import tempfile
from textures_vegetal import *
from textures_vegetal import _teinte
from textures_source import alea, assagir, coulures, releve, vert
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

    def photo(s, taille, m, ombre=.62, haut=0.0):
        """Seen from above, in a square of `taille` metres: colour, cover, normals, shade; the height as well when haut (metres shown as white) is given."""
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new("a"); V, Fc = np.concatenate(s.V), np.concatenate(s.F); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel().astype(np.float32)); me.loops.add(len(Fc) * 4); me.loops.foreach_set("vertex_index", Fc.ravel().astype(np.int32)); me.polygons.add(len(Fc)); me.polygons.foreach_set("loop_start", np.arange(len(Fc), dtype=np.int32) * 4); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fc), bool))
        for n, c in (("C", s.C), ("D", s.D)):
            c = np.concatenate(c); me.attributes.new(n, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(len(c))].ravel().astype(np.float32))
        ob = bpy.data.objects.new("a", me); sc.collection.objects.link(ob); q = bpy.data.materials.new("m"); q.use_nodes = True; T = q.node_tree; T.nodes.clear(); N = lambda k: T.nodes.new("ShaderNode" + k); a, b, ge, mi, ao, em, o = N("Attribute"), N("Attribute"), N("NewGeometry"), N("Mix"), N("AmbientOcclusion"), N("Emission"), N("OutputMaterial"); a.attribute_name, b.attribute_name = "C", "D"; mi.data_type = "RGBA"; ao.samples = 2; ao.inputs["Distance"].default_value = taille * .10; Lk = T.links.new; Lk(ge.outputs["Backfacing"], mi.inputs[0]); Lk(a.outputs[0], mi.inputs[6]); Lk(b.outputs[0], mi.inputs[7]); Lk(em.outputs[0], o.inputs[0]); me.materials.append(q)
        vm = N("VectorMath"); vm.operation = "MULTIPLY_ADD"; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5, .5, .5); Lk(ge.outputs["Normal"], vm.inputs[0]); cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = taille; co = bpy.data.objects.new("c", cd); co.location = (0, taille / 2, 5); sc.collection.objects.link(co); sc.camera = co
        sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = m; sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "16"; R_ = []; f = os.path.join(tempfile.mkdtemp(), "a.png")
        sx = N("SeparateXYZ"); ma = N("Math"); ma.operation = "DIVIDE"; ma.inputs[1].default_value = haut or 1; Lk(ge.outputs["Position"], sx.inputs[0]); Lk(sx.outputs[2], ma.inputs[0])
        for src in (mi.outputs[2], vm.outputs[0], ao.outputs["AO"]) + ((ma.outputs[0],) if haut else ()):
            Lk(src, em.inputs[0]); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = "Non-Color"; x = np.empty(m * m * 4, np.float32); im.pixels.foreach_get(x); bpy.data.images.remove(im); R_.append(x.reshape(m, m, 4)[::-1])
        c, n, a = R_[:3]; al = c[..., 3]; ao_ = a[..., 0]; return (np.clip(c[..., :3] * (1 - ombre + ombre * ao_)[..., None], 0, 1), al, n[..., :3] * 2 - 1, ao_) + ((R_[3][..., 0] * haut,) if haut else ())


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


def _ecorce(nom, n, size, seed, k, long, clair, fonce, fond, larg, prof, lichen, mousse, ecaille=2.4, casse=0.0, creux=.92, taches=0.0):
    """Furrowed bark, V along the trunk: long plates parted by furrows, cut across by short cracks, scaly on their backs; lichen on the backs, moss that starts in the hollows and closes over."""
    a, b, g_ = champ(n, seed + 1, 2.4, 2), champ(n, seed + 2, 1.7, 9), spectral(n, seed + 3, .9, 90); e = _sillons(n, seed, k, long, 1, .10); e2 = _sillons(n, seed + 20, k * ecaille, long * .55, 1, .16); e3 = _sillons(n, seed + 40, k * ecaille * 1.1, .45, 1, .20)
    va = champ(n, seed + 6, 1.9, 5, 60, (2, 1)); la = larg * (.35 + 1.5 * va * va + .3 * b); e = np.clip(e + (ec_ := champ(n, seed + 7, 1.4, 30, None, (2, 1)) - .5) * .34, 0, 1); cr = smooth(e, 0, la); dos = np.clip(e, 0, 1) ** .55 * smooth(e, la * .3, la + .25); f1 = (1 - smooth(e2 + ec_ * .25, .0, .42)) * smooth(champ(n, seed + 4, 1.8, 6), .12, .50); f2 = (1 - smooth(e3, .01, .15)) * smooth(champ(n, seed + 5, 1.7, 10), .42 - .22 * casse, .66 - .20 * casse); fib = spectral(n, seed + 8, 1.2, 30, 400, (12, 1)); ec = champ(n, seed + 9, 1.6, 22, None, (2.2, 1)); pl = blur(champ(n, seed + 10, 1.2, k * 1.2, k * 4, (long * .5, 1)), 1)
    h = cr * .40 + dos * .46 - f1 * .26 * dos - f2 * (.12 + .12 * casse) * dos + (pl - .5) * .24 * dos + (ec - .5) * .10 * cr + fib * .012 + (a - .5) * .10
    c = mix(rgb(*fonce), rgb(*clair), np.clip(dos * .60 + (pl - .5) * .75 + (a - .5) * .4 + (ec - .5) * .35, 0, 1)); c = mix(c, rgb(*fond), np.clip((1 - cr) * (creux if not taches else creux * (.45 + .85 * smooth(champ(n, seed + 31, 1.9, 4), .25, .75))) + f1 * dos * .62 + f2 * dos * (.40 + .30 * casse), 0, 1)); c = c * (1 + fib * .050 + g_ * .040)[..., None]
    if taches:                                                                 # plates of different ages, long wet runs: from the front a trunk is not striped
        ag = blur(champ(n, seed + 32, .8, k * .8, k * 3, (long * .8, 1)), 2); ru = champ(n, seed + 33, 1.7, 5, None, (3.2, 1)); c = c * (1 - taches * (.62 * smooth(ag, .46, .74) + .50 * smooth(ru, .48, .80) - .16))[..., None]
    c = mix(c, np.clip(c * np.array((1.12, .98, .84), np.float32), 0, 1), smooth(champ(n, seed + 11, 2.0, 5), .55, .85) * .6)
    li = smooth(champ(n, seed + 12, 1.8, 16) * .55 + champ(n, seed + 13, 2.2, 3) * .55, .80 - lichen * .18, .88 - lichen * .14) * smooth(dos, .3, .8) * min(1, lichen); tl = smooth(champ(n, seed + 14, 2.0, 4), .45, .55); c = mix(c, mix(rgb(142, 146, 128), rgb(146, 138, 98), tl) * (.82 + .32 * ec)[..., None], li * .60); c = mix(c, rgb(78, 84, 58), smooth(champ(n, seed + 15, 2.1, 3), .50, .82) * .28); m = np.zeros_like(a)
    if mousse:
        q = champ(n, seed + 16, 2.3, 2) * .80 + (1 - dos) * .24 + b * .16; m = smooth(q, 1.04 - mousse * .62, 1.20 - mousse * .62); v1, v2 = champ(n, seed + 17, 1.1, 60), spectral(n, seed + 18, .7, 170); c = mix(c, mix(rgb(40, 47, 22), rgb(92, 98, 46), np.clip(v1 * .75 + v2 * .12 + (b - .5) * .6, 0, 1)), m * .94); h = h * (1 - m * .60) + m * (.46 + .20 * b + .12 * v1 + .022 * v2)
    save(nom, c, h * prof, .90 - .06 * dos + .05 * m, size=size, ao_k=1.0)


@mat(1.30, "nouvelle matière : écorce de chêne zéen, avec sa mousse (V le long du tronc)", 2048)
def ecorce_zeen():
    _ecorce("ecorce_zeen", 2048, 1.30, 21401, 17, 4.2, (131, 121, 105), (86, 77, 64), (36, 29, 23), .80, .036, .9, .60, 2.1, 1.0, .72, .75)


@mat(.80, "nouvelle matière : écorce de chêne vert (V le long du tronc)", 1024)
def ecorce_chene_vert():
    _ecorce("ecorce_chene_vert", 1024, .80, 21451, 16, 3.6, (122, 113, 100), (70, 62, 53), (20, 16, 14), .85, .015, .6, .20, 1.9, .8, .78, .55)


@mat(.90, "nouvelle matière : écorce de frêne (V le long du tronc)", 1024)
def ecorce_frene():
    _ecorce("ecorce_frene", 1024, .90, 21501, 18, 3.4, (166, 157, 136), (112, 104, 88), (46, 40, 32), .72, .013, 1.0, .16, 2.0, .5, .75, .45)


# ------------------------------------------------------------------ the floor of the forest
MORTES = ([(118, 82, 50), (104, 72, 46), (132, 94, 58), (92, 66, 46), (110, 74, 42)], [(84, 68, 54), (72, 58, 48), (96, 80, 64)], [(140, 116, 58), (128, 104, 54)], [(98, 100, 50), (110, 106, 54)])      # russet, last year's, yellow, green


def feuille_zeen(q, p, M, l, c, d, sec=.3, tombe=.2, plie=.1, onde=.03, nu=40, nv=10, pet=.012):
    """One leaf of the zean oak: seven to eleven blunt teeth a side."""
    g = q.g; n = int(g.integers(7, 11)); ph, de = g.uniform(0, 1), g.uniform(.13, .22); forme = lambda t: np.clip(np.sin(PI * np.clip(t, 0, 1) ** 1.22), 0, 1) ** .72 * .5 * (1 - de * (1 - np.abs(np.sin(PI * (t * n + ph))) ** .8) * np.clip(t * 6, 0, 1)); q.limbe(p, M, l, l * g.uniform(.50, .62), forme, c, d, n, .62, plie, tombe, onde, sec=sec, bord=(.30, .20, .13), nu=nu, nv=nv, pet=pet)


@mat(.17, "nouvelle matière : feuilles mortes de chêne zéen, une par case (découpées par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def feuilles_sol():
    """Four fallen leaves, one a cell: russet, last year's, yellow, eaten by the grubs."""
    def cel(q, k):
        g = q.g; c = _ton(g, MORTES[(0, 1, 2, 0)[k]], .04); feuille_zeen(q, (0, .022, 0), repere((g.uniform(-.06, .06), 1, .02)), .135, c, c * 1.15, (.45, .75, .35, .60)[k], .06, .10, .035, 90, 24, .020)
    planche3d("feuilles_sol", [cel] * 4, .17, .78, 21601)


def _jonchee(graine, taille, nb, poids, plat, tailles=(.075, .140), brindilles=60, glands=14):
    """Fallen leaves over a square that joins with itself on every side, twigs and acorns among them."""
    q = Rameau(graine); g = q.g; T = taille; w = np.asarray(poids, float); w = w / w.sum()
    def tour(f, x, y, m):
        k = g.bit_generator.state
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                if -T / 2 - m < x + dx < T / 2 + m and -m < y + dy < T + m:
                    g.bit_generator.state = k; f(x + dx, y + dy)
        g.bit_generator.state = k; f0 = g.random(7)
    for i in range(nb):
        u = i / nb; x, y = g.uniform(-T / 2, T / 2), g.uniform(0, T); a = g.uniform(0, 6.28); cl = int(g.choice(4, p=w)); cl = 1 if u < .30 else cl; l = g.uniform(*tailles); inc = g.normal(0, .16 + .22 * u, 2) * plat; z = .004 + u * .030 * plat + g.uniform(0, .008) * plat; en = g.random() < .32; c = _ton(g, MORTES[cl], .10) * (.62 + .45 * u); sec, tb, pl, on = g.uniform(.15, .75), g.uniform(-.10, .30) * plat, g.uniform(-.15, .35) * plat, g.uniform(.01, .055) * plat
        def f(X, Y):
            M = repere((math.cos(a), math.sin(a), inc[0]), _n(np.array((inc[1], 0, -1. if en else 1.)))); feuille_zeen(q, (X, Y, z + (.012 if en else 0) * plat), M, l, c if not en else c * 1.18 + .02, c * 1.18 + .02 if not en else c, sec, tb, pl, on, 20, 8, .014)
        tour(f, x, y, .16)
    for i in range(brindilles):
        x, y, a = g.uniform(-T / 2, T / 2), g.uniform(0, T), g.uniform(0, 6.28); L, r = g.uniform(.05, .26), g.uniform(.0012, .0036); z = g.uniform(.014, .034) * plat + .003; c = _ton(g, [(92, 80, 66), (70, 58, 46), (120, 112, 98)])
        tour(lambda X, Y: q.tige(q.courbe((X, Y, z), (math.cos(a), math.sin(a), .03), L, 9, .16) * (1, 1, .6) + (0, 0, z * .4), r, r * .6, c, 7), x, y, .3)
    for i in range(glands):
        x, y, a = g.uniform(-T / 2, T / 2), g.uniform(0, T), g.uniform(0, 6.28); d = (math.cos(a), math.sin(a), .1); z = .012 + g.uniform(.008, .026) * plat; e = g.random() < .5; tour(lambda X, Y: (q.boule((X, Y, z), .0078, (.30, .18, .09), 1.7, d), e and q.boule(np.array((X, Y, z)) - np.array(d) * .008, .0088, (.32, .27, .20), .75, d)), x, y, .03)
    return q


def _au_sol(nom, q, taille, fond, hf, rough, haut, mou=0.0, m=2048):
    """The leaves over the earth they lie on. fond: colour of the earth, hf: its relief."""
    from scipy.ndimage import gaussian_filter
    c, al, no, ao, h = q.photo(taille, m, .72, haut); c, al, no, ao, h = (x[:, ::1] for x in (c, al, no, ao, h)); al = smooth(al, .3, .7); H = np.where(al > .5, h, 0) + hf * (1 - al); fl = gaussian_filter(1 - al, 5, mode="wrap"); C = mix(fond * (1 - .55 * gaussian_filter(al, 9, mode="wrap"))[..., None], c, al)
    if mou:                                                                   # mud that has come over them
        k = smooth(champ(m, 21711, 2.1, 3) + hf / max(1e-6, float(hf.max())) * .35, .62 - mou * .4, .78 - mou * .4) * .92; C = mix(C, fond * 1.05, k * (.55 + .45 * champ(m, 21712, 1.4, 40))); H = H * (1 - k * .7) + (hf + .004) * k * .7; no = no * (1 - k[..., None] * .8) + np.array((0, 0, 1.)) * k[..., None] * .8
    hb = gaussian_filter(H, .8, mode="wrap"); px = taille / m; gx, gy = (np.roll(hb, -1, 1) - np.roll(hb, 1, 1)) / (2 * px), -(np.roll(hb, -1, 0) - np.roll(hb, 1, 0)) / (2 * px); N1 = _n(np.stack([-gx * .55, -gy * .55, np.ones_like(gx)], -1)); N_ = _n(np.where(al[..., None] > .5, _n(no * (.85, .85, 1) + (0, 0, .15)), N1)); e = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); p = os.path.join(OUT, nom); occ = np.clip(.30 + .70 * ao * (1 - .45 * fl), 0, 1)
    Image.fromarray(e(C)).save(p + "_albedo.webp", quality=90, method=4); Image.fromarray(e(N_ * .5 + .5)).save(p + "_normal.webp", quality=91, method=4); Image.fromarray(e(np.stack([occ, rough(al), np.zeros_like(al)], -1))).save(p + "_orm.webp", quality=88, method=4); releve(nom, hb.astype(np.float32)); print("ok", nom, "couvert %.0f %%" % (100 * al.mean()), flush=True)


@mat(2.0, "nouvelle matière : sol de la forêt, feuilles mortes de chêne zéen", 2048)
def litiere_zeen():
    """Three falls of leaves one over the other, twigs, acorns, black earth in the few gaps."""
    n = 2048; s = 21700; a, b, f = champ(n, s, 2.2, 2), champ(n, s + 1, 1.6, 12), spectral(n, s + 2, .9, 60); fond = mix(rgb(50, 40, 30), rgb(30, 24, 18), a) * (.8 + .4 * b)[..., None]; _au_sol("litiere_zeen", _jonchee(21701, 2.0, 2300, (.62, .20, .13, .05), 1.0), 2.0, fond, b * .010 + f * .0006, lambda al: .84 - .14 * al, .075)


@mat(2.0, "nouvelle matière : sentier de la forêt, boue tassée et feuilles écrasées", 2048)
def sentier_foret():
    """Where people walked: dark earth beaten and wet, leaves pressed flat in it and half drowned in the mud, a few stones."""
    n = 2048; s = 21750; a, b, f = champ(n, s, 2.3, 2), champ(n, s + 1, 1.7, 9), spectral(n, s + 2, .9, 90); c = mix(rgb(84, 68, 50), rgb(54, 43, 32), a) * (.80 + .34 * b + f * .05)[..., None]; h = b * .010 + champ(n, s + 3, 1.6, 30, 160) * .0020 + f * .0002
    for nb, p, r0, k_ in ((420, .42, .016, 1), (5200, .38, .0050, 2)):
        d, i = voronoi(n, nb, s + 10 + k_, 1, wobble=.0016); r = alea(nb, 4, s + 20 + k_, i); R_ = r0 * (.5 + r[..., 1]); k = np.clip(1 - (d[..., 0] * 2.0 / R_) ** 2, 0, 1); q = (r[..., 0] < p) * smooth(k, .05, .30); c = mix(c, np.stack([rgb(136, 118, 90), rgb(112, 98, 78), rgb(150, 136, 108), rgb(96, 84, 68)])[(r[..., 2] * 3.999).astype(int)] * (.85 + .25 * r[..., 3])[..., None], q * .85); h = h + q * np.sqrt(k) * R_ * .45
    hu = smooth(champ(n, s + 35, 2.4, 2) + (.5 - b) * .5, .46, .74); c = c * (1 - .34 * hu)[..., None]; _au_sol("sentier_foret", _jonchee(21751, 2.0, 520, (.50, .40, .08, .02), .22, (.070, .125), 34, 6), 2.0, c, h, lambda al: np.clip(.86 - .10 * al - .42 * hu, .2, .95), .05, mou=.40)


@mat(2.5, "nouvelle matière : grès de l'Akfadou, moussu (rochers, falaise de la grotte)", 2048)
def gres_mousse():
    """Numidian sandstone: ochre grains, slanting beds, crusts and rings of iron, black where water runs, round lichens, and moss on every ledge."""
    n = 2048; s = 21800; T = 2.5; a, b, g_ = champ(n, s, 2.4, 1), champ(n, s + 1, 1.7, 7), spectral(n, s + 2, .8, 200); u, v = grid(n); on = spectral(n, s + 3, 2.0, 1, 7) * .030 + spectral(n, s + 4, 1.6, 6, 30) * .006; fv = (v + on) * 9; k = np.floor(fv) % 9; e = fv - np.floor(fv); rk = np.random.default_rng(s + 5).random((9, 3)).astype(np.float32)[k.astype(int)]; bancs = blur((rk[..., 0] - .5) * smooth(np.minimum(e, 1 - e), 0, .10), 2.0)
    inc = np.sin(2 * PI * ((u * np.where(rk[..., 1] > .5, 1, -1) * 3 + v * 34 + on * 9)) + spectral(n, s + 6, 1.8, 3, 30) * .9) * .5 + .5; joint = (1 - smooth(np.minimum(e, 1 - e), .0, .035 + .05 * b)) * smooth(champ(n, s + 7, 1.8, 4), .30, .60); al_, ia = voronoi(n, 1500, s + 8, 1, wobble=.004); ra = alea(1500, 3, s + 9, ia); alv = blur((ra[..., 0] > .55) * (1 - smooth(al_[..., 0], .002, .006 + .012 * ra[..., 1])), 1.6) * smooth(champ(n, s + 10, 2.0, 3), .52, .72); fis = cracks(n, 14, s + 11, .0012, .03, .55)
    nod = champ(n, s + 30, 1.9, 3, 60) ** 2; ecl = smooth(champ(n, s + 31, 2.0, 5, 90) + (rk[..., 1] - .5) * .2, .60, .66); h = bancs * .046 + b * .020 + nod * .030 - ecl * .012 + champ(n, s + 12, 1.5, 26, 220) * .0085 + blur(inc, 1.2) * .0022 * smooth(champ(n, s + 13, 1.9, 4), .3, .7) - joint * .016 - alv * .010 - fis * .008 + g_ * .00022; hb = blur(h, 30); creux = smooth(hb - blur(h, 3), .004, .018); c = mix(rgb(158, 130, 90), rgb(112, 96, 74), a * .6 + rk[..., 2] * .5) * (.78 + .36 * b + g_ * .085 + (inc - .5) * .14)[..., None]; c = mix(c, c * np.array((1.05, .98, .88), np.float32), ecl)
    fe = smooth(champ(n, s + 14, 2.1, 3) + (rk[..., 0] - .5) * .5, .58, .84); c = mix(c, rgb(126, 86, 56), fe * .42); gris = smooth(champ(n, s + 15, 2.2, 2), .30, .62) * (1 - .35 * ecl); c = mix(c, rgb(108, 104, 94), gris * .72); co = smooth(norm01(spectral(n, s + 16, 1.5, 5, 60, (9, 1))) * .62 + champ(n, s + 28, 2.1, 2) * .50, .60, .82); co = co * (.55 + .45 * champ(n, s + 29, 1.4, 40)); c = mix(c, rgb(34, 32, 28), np.clip(co * .66 + creux * .60 + joint * .55 + fis * .7 + alv * .5, 0, .92))
    dl, il = voronoi(n, 420, s + 17, 1, wobble=.010); rl = alea(420, 4, s + 18, il); Rl = .005 + .030 * rl[..., 1] ** 2; q = dl[..., 0] / Rl * (1 + .30 * (champ(n, s + 19, 1.3, 60) - .5)); lic = (rl[..., 0] > .30) * (1 - smooth(q, .86, 1.0)) * smooth(champ(n, s + 20, 1.9, 5), .34, .60) * (1 - co); cl = mix(rgb(158, 162, 142), rgb(136, 138, 104), rl[..., 2]) * (.80 + .20 * smooth(q, .2, .9) + .10 * champ(n, s + 21, 1.0, 120))[..., None]; c = mix(c, cl, lic * .86); h = h + lic * .0008
    ve = vert(n, s + 22, .40 + .25 * a); c = mix(c, rgb(70, 74, 46), ve * .46); res = smooth(np.roll(blur(h, 4), -14, 0) - np.roll(blur(h, 4), 14, 0), .001, .012); gm = champ(n, s + 23, 2.3, 2, 40); f = champ(n, s + 24, 1.0, 90); m = smooth(res * .13 + gm * .80 + b * .12 + (f - .5) * .16, .64, .78); mc = mix(mix(rgb(36, 42, 22), rgb(80, 84, 42), f), rgb(100, 94, 48), smooth(champ(n, s + 25, 1.8, 6), .56, .80) * .5); c = mix(c, mc, m * .95); h = h * (1 - m * .3) + blur(m, 3) * (.012 + .006 * champ(n, s + 26, 1.1, 60)) + m * f * .002
    hu = np.clip(co * .8 + smooth(champ(n, s + 27, 2.3, 2), .60, .85) * .5, 0, 1) * (1 - m); releve("gres_mousse", h); save("gres_mousse", c * (1 - .22 * hu)[..., None], assagir(h.astype(np.float32), T), np.clip(.88 - .46 * hu + .06 * m, .3, .96), size=T, ao_k=.95)


@mat(.80, "nouvelle matière : bois pourri, cœur des vieux troncs (V le long du fil)", 1024)
def bois_pourri():
    """Heart of an old oak eaten by brown rot: small cubes parting along and across the grain, white threads, rust powder in the cracks."""
    n = 1024; s = 21850; a, b, g_ = champ(n, s, 2.3, 2), champ(n, s + 1, 1.7, 9), spectral(n, s + 2, .9, 90); e1, e2 = _sillons(n, s + 3, 15, 3.2, 1, .14), _sillons(n, s + 23, 17, .40, 1, .20); w = .20 + .35 * a; cr = np.minimum(smooth(e1, 0, w), .10 + .90 * smooth(e2, 0, w * .9)); fib = spectral(n, s + 5, 1.2, 30, 340, (10, 1)); h = cr * .5 + (b - .5) * .35 + fib * .03 + (a - .5) * .3; c = mix(rgb(34, 22, 15), mix(rgb(112, 72, 44), rgb(84, 58, 40), b), np.clip(cr * .85 + (a - .5) * .4, 0, 1)) * (1 + fib * .07 + g_ * .04)[..., None]
    c = mix(c, rgb(140, 84, 44), (1 - cr) * smooth(champ(n, s + 6, 2.0, 5), .55, .75) * .5); my = smooth(champ(n, s + 7, 1.9, 5), .66, .78) * smooth(champ(n, s + 8, 1.0, 70), .40, .70); c = mix(c, rgb(176, 168, 148), my * .45); ve = vert(n, s + 9, .30 + .2 * a); c = mix(c, rgb(62, 66, 38), ve * .40); save("bois_pourri", c, h * .016, .92 - ve * .10, size=.80, ao_k=1.0)


# ------------------------------------------------------------------ undergrowth
@mat(.95, "nouvelle matière : frondes de fougère aigle rouillées (découpées par l'alpha, deux faces ; planche 2 x 2)", 2048, True)
def fougere_aigle():
    """Bracken in November: broad fronds cut three times over, bronze and rust, their tips curled, some still yellow at the heart, one broken."""
    pal = ([(126, 82, 44), (110, 70, 40), (140, 96, 50)], [(142, 112, 54), (128, 94, 48), (112, 98, 50)], [(100, 66, 42), (88, 58, 38), (116, 78, 46)], [(120, 78, 42), (92, 62, 40), (134, 100, 52)]); forme = lambda t: np.clip(np.sin(PI * np.clip(t * .93 + .07, 0, 1) ** .62), 0, 1) ** .7 * .5
    def cel(q, k):
        g = q.g; L = (.88, .84, .80, .72)[k]; P = q.courbe((0, .005, 0), (g.uniform(-.06, .06), 1, .06), L, 22, .035); P[:, 2] -= np.linspace(0, 1, 23) ** 2 * .10; q.tige(P, .0042, .0010, (.36, .22, .11), 8); np_ = 13
        for j in range(np_):
            t = .20 + .77 * (j / (np_ - 1)) ** .85; i = min(21, int(t * 22)); o = P[i] + (P[i + 1] - P[i]) * (t * 22 - i); T = _n(P[i + 1] - P[i]); W = .42 * (1 - t) ** .80 * min(1, .55 + 1.6 * (t - .14)) + .012
            for sg in (-1, 1):
                if g.random() < (.02, .04, .10, .24)[k]:
                    continue
                d = _n(np.cross(T, (0, 0, 1.)) * sg * g.uniform(.92, 1.05) + T * (.42 + .35 * t) + (0, 0, g.normal(0, .12))); l = W * g.uniform(.86, 1.08); Q = q.courbe(o, d, l, 14, .05); Q[:, 2] -= np.linspace(0, 1, 15) ** 2 * l * g.uniform(.05, .45); c0 = _ton(g, pal[k]); q.tige(Q, .0017 * (1 - .5 * t), .0005, c0 * .75, 5); n = max(3, int(l / .0145))
                for m in range(n):
                    u = (m + .5) / n; ii = min(13, int(u * 14)); p = Q[ii] + (Q[ii + 1] - Q[ii]) * (u * 14 - ii); tt = _n(Q[ii + 1] - Q[ii]); w = (.060 * (1 - u) ** .8 + .006) * min(1, l / .24 + .25)
                    for s2 in (-1, 1):
                        f = _n(np.cross(tt, (0, 0, 1.)) * s2 + tt * .38 + (0, 0, g.normal(-.10, .20))); q.limbe(p, repere(f, _n(np.array((0, 0, 1.)) + g.normal(0, .30, 3))), w * g.uniform(.85, 1.12), w * .30 + .0035, lambda t, w=w: forme(t) * (1 - .40 * (np.abs(((t * max(2, round(w / .0085))) % 1) - .5) * 2) ** 2 * (w > .014)), c0 * g.uniform(.80, 1.20), c0 * 1.15, 6, .5, g.uniform(-.30, .30), g.uniform(-.1, .7), .03, sec=g.uniform(0, .5), bord=(.24, .15, .09), nu=max(6, int(w * 420)), nv=4)
    planche3d("fougere_aigle", [cel] * 4, .95, .78, 21901, 2048)


@mat(.34, "nouvelle matière : rameaux de houx et ses baies (découpés par l'alpha, deux faces ; planche 2 x 2)", 1024, True)
def feuilles_houx():
    """Holly: thick waved leaves armed with spines, almost black green, their midrib pale; clusters of red berries on two of the four."""
    V, D = [(40, 56, 34), (48, 64, 38), (34, 48, 30), (56, 70, 40)], [(96, 112, 70), (88, 104, 66)]
    forme = lambda t: np.clip(np.sin(PI * np.clip(t, 0, 1) ** .92), 0, 1) ** .62 * .5 * (1 - .46 * np.clip(np.abs(np.sin(PI * t * 4.5)), 0, 1) ** .55 * np.clip(np.minimum(t, 1 - t) * 9, 0, 1) + .10)
    def cel(q, k):
        g = q.g
        def brin(p, d, L, r, n):
            P = q.courbe(p, d, L, 12, .08); q.tige(P, r, r * .5, (.26, .30, .18)); a = g.uniform(0, 6.28)
            for i in range(3, 13):
                a += 2.4; T = _n(P[i] - P[i - 1]); e = _n(T * .60 + np.cross(T, (0, 0, 1.)) * math.cos(a) + np.array((0, 0, 1.)) * (.2 + .4 * math.sin(a))); l = g.uniform(.052, .078); q.limbe(P[i] + e * .005, repere(e, _n(np.array((0, 0, 1.)) + g.normal(0, .35, 3))), l, l * g.uniform(.52, .64), forme, _ton(g, V), _ton(g, D), 6, .7, g.uniform(.05, .45), g.uniform(-.1, .35), .055, nu=54, nv=12, clair=1.9, pet=.007)
                if k in (0, 2) and g.random() < .55:
                    for _ in range(int(g.integers(2, 6))):
                        b = P[i] + g.normal(0, .009, 3) + (0, 0, .008); q.boule(b, g.uniform(.0036, .0046), (.52, .045, .035) if g.random() < .85 else (.46, .20, .06))
            for j in range(n):
                i = (3, 6, 8, 5)[j]; T = _n(P[i] - P[i - 1]); brin(P[i], T * .8 + np.cross(T, (0, 0, 1.)) * (1 if j % 2 else -1) * g.uniform(.6, .9) + (0, 0, .15), L * g.uniform(.48, .64), r * .7, 0)
        brin((0, -.015, 0), (g.uniform(-.1, .1), 1, 0), .25, .0030, 3)
    planche3d("feuilles_houx", [cel] * 4, .34, .44, 21951)


# ------------------------------------------------------------------ what the forest guard wrote
PAPIERS_G = {"panneau": (0, 0, 1340, 640), "couverture": (1500, 0, 480, 680), "page_1": (0, 660, 700, 1000), "page_2": (720, 660, 700, 1000), "dos": (1500, 700, 480, 680), "blanc": (1500, 1400, 480, 260)}


def g_panneau(w, h):
    """Board of the forest service, lettered by hand with a flat brush."""
    from imprimerie import Etiquette
    e = Etiquette(w, h, (52, 74, 50), 171, 2, 0); b = e.encre((206, 198, 168), .94); b.rect(26, 26, w - 26, h - 26, 8, 7); b.ar("غابة أكفادو", w / 2, 226, 112, .92, plume=50, tire=.8); b.fr("FORÊT DE L'AKFADOU", w / 2, 378, 66, gras=.17, etroit=.92); b.rect(150, 412, w - 150, 417); r = e.encre((168, 58, 40), .92, (0, 0)); r.ar("ممنوع إشعال النار", w * .71, 506, 54, .84); r.fr("FEU INTERDIT", w * .28, 502, 40, gras=.18); b.ar("مصلحة الغابات", w / 2, 590, 34, .72); return e.tirage(.9)


def g_couverture(w, h):
    from imprimerie import Etiquette
    e = Etiquette(w, h, (74, 66, 50), 172, 3, .6); k = e.encre((26, 24, 22), .9); k.rect(20, 20, w - 20, h - 20, 4, 3); k.ar("مصلحة الغابات", w / 2, 96, 38, .78); k.fr("SERVICE DES FORÊTS", w / 2, 136, 15, gras=.18); k.ar_dans("سجل الدوريات", w / 2, 258, 350, 50, gras=.86, plume=50); k.fr("CARNET DE TOURNÉES", w / 2, 316, 21, gras=.19); k.rect(70, 372, w - 70, 548, 3, 2); k.ar("القطاع", w - 90, 424, 22, .68, cote="droite"); k.fr("SECTEUR", 90, 420, 11, gras=.17, cote="gauche"); k.ar("السنة", w - 90, 502, 22, .68, cote="droite"); k.fr("ANNÉE", 90, 498, 11, gras=.17, cote="gauche")
    from imprimerie import griffonne
    p = e.encre((36, 40, 92), .92, (0, 0)); griffonne(p, "Akfadou", 168, 424, 14, 200, .13, graine=21); griffonne(p, "1989", 200, 502, 17, 200, .13, graine=22); return e.tirage(.9)


PAGES_G = ("""Lundi 6 nov. Ronde du haut. Brouillard. Rien à signaler.

Mardi 7. Cinq chaises pliantes dans la clairière, sous la falaise. Des chaises de veillée. Personne autour.

Mercredi 8. J'ai ramené les chaises au poste.

Jeudi 9. Les chaises sont revenues. Il y a aussi trois portes, là où il n'y avait que du rocher.""", """Vendredi 10. Ma mère m'a appelé derrière la porte du milieu. Elle est morte en 71.

Samedi 11. J'ai écouté aux trois portes. Trois voix. Deux ne font que parler. Derrière la troisième, quand elle parle, on entend tinter.

Une voix n'a pas de bras. Elle, si.

Je n'ouvrirai pas.""")


def g_page(w, h, i):
    """A ruled page, ballpoint, the last lines pressed hard."""
    from imprimerie import Etiquette, griffonne
    e = Etiquette(w, h, (206, 196, 164), 173 + i, 2, 0); l = e.encre((120, 140, 160), .55); [l.rect(0, 92 + k * 37.05, w, 93.4 + k * 37.05) for k in range(24)]; m = e.encre((170, 70, 60), .5, (0, 0)); m.rect(78, 0, 80, h); k = e.encre((32, 36, 88), .94, (0, 0)); y = 92.0
    for n, t in enumerate(PAGES_G[i].split("\n\n")):
        y += 37.05 * (1 + griffonne(k, t, 96, y, 12.5, w - 150, .135 if n < 2 or i == 0 else .19, 37.05 / 12.5, graine=30 + 7 * i + n))
    return e.tirage(.5)


@mat(1.0, "nouvelle matière : panneau de la forêt et carnet du garde (planche)", 2048, True)
def papiers_foret():
    """The painted board and the guard's log-book. Texts: docs/TEXTES.md."""
    n = 2048; P = PAPIERS_G; c = np.full((n, n, 3), (150 / 255, 140 / 255, 112 / 255), np.float32); a, b, f = champ(n, 17111, 2.0, 5), champ(n, 17112, 1.7, 14), spectral(n, 17113, .9, 80); u, v = grid(n); X, Y = u * n, v * n
    for k, im in dict(panneau=g_panneau(1340, 640), couverture=g_couverture(480, 680), page_1=g_page(700, 1000, 0), page_2=g_page(700, 1000, 1), dos=np.full((680, 480, 3), (74 / 255, 66 / 255, 50 / 255), np.float32), blanc=np.full((260, 480, 3), (200 / 255, 190 / 255, 158 / 255), np.float32)).items():
        x, y, w, h = P[k]; c[y:y + h, x:x + w] = im[:h, :w]
    def boite(k):
        x, y, w, h = P[k]; return ((X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)).astype(np.float32), np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y))
    m, d = boite("panneau"); veine = champ(n, 17114, 1.5, 26, None, (.06, 1)); bois = mix(rgb(112, 100, 84), rgb(64, 54, 44), veine); joint = np.zeros((n, n), np.float32)
    for q in (.335, .668):                                                      # three boards
        joint = np.maximum(joint, np.exp(-((Y - 640 * q - 2.5 * np.sin(X * .006)) / 2.6) ** 2))
    ec = m * smooth(champ(n, 17115, 1.6, 9) * .8 + .2 * champ(n, 17119, 1.4, 40) + .26 * np.exp(-((Y - 640 * .335) / 16) ** 2) * champ(n, 17120, 1.6, 12) + .26 * np.exp(-((Y - 640 * .668) / 16) ** 2) * champ(n, 17120, 1.6, 12) + .24 * np.exp(-np.clip(d, 0, 999) / 26) + .10 * (veine - .5), .665, .69); c = mix(c, bois, ec); c = mix(c, rgb(20, 17, 14), m * joint * .85); c = mix(c, rgb(66, 74, 38), m * smooth(champ(n, 17116, 2.0, 7) + .35 * (Y / 640 - .5), .66, .90) * .55); co = m * smooth(champ(n, 17117, 1.4, 30, None, (1, .05)), .66, .95); c = c * (1 - .30 * co)[..., None]
    pa = 1 - m; c = c * (1 + f * .02)[..., None]; c = mix(c, rgb(140, 118, 80), pa * (.06 + smooth(a, .5, .95) * .25)); c = mix(c, rgb(72, 60, 42), pa * smooth(b, .74, .95) * .35); au = np.exp(-((champ(n, 17118, 2.4, 3) - .56) / .012) ** 2); c = mix(c, rgb(118, 92, 58), pa * au * .4)
    for k in ("page_1", "page_2", "couverture", "dos"):                          # damp has come in from the edges
        w_, d = boite(k); c = mix(c, rgb(104, 84, 54), w_ * np.exp(-np.clip(d, 0, 999) / 16) * .45)
    save("papiers_foret", c, f * .00002 * pa - ec * .0009 - m * joint * .0030 + m * veine * .0003 * ec, .84 - .16 * m * (1 - ec), size=1.0, ao_k=.4)


if __name__ == "__main__":
    for k in sys.argv[1:] or NOMS:
        globals()[k](); print("fini", k, flush=True)
