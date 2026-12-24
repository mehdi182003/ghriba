"""Sculpting tools for the props: solids blended as distance fields, then meshed; soft-edged profiles. Units: metres, Z up."""
import math
import bpy, bmesh
import numpy as np
from skimage.measure import marching_cubes
from mathutils import Matrix, Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from bl import make, boxuv, apply, place, SIZE, lathe, tube as tube_bl, box

AUTOUR_DU_FIL = ("corde", "laine", "fil", "coton", "cordon", "cheveux", "jute", "paille", "meche", "tuyau", "piment", "pousse", "radio", "moulin", "roseaux", "bois", "ecorce", "teck", "alfa")      # made to go once round what they cover


def tube(path, r, mat, *a, **k):
    """Tube of bl.py; on thin wire the material keeps its real size round the wire, instead of a whole sheet of rust squeezed on 11 mm, which looked like wood."""
    o = tube_bl(path, r, mat, *a, **k); T = SIZE.get(mat, 1.0); c = 2 * math.pi * (r if isinstance(r, (int, float)) else max(r))
    if c < .5 * T and not mat.startswith(AUTOUR_DU_FIL) and "corde" not in mat:
        d = o.data.uv_layers.active.data; uv = np.empty(len(d) * 2, np.float32); d.foreach_get("uv", uv); uv = uv.reshape(-1, 2); p = path[len(path) // 2]; g = math.sin(p[0] * 91.7 + p[1] * 37.3 + p[2] * 53.9) * 43758.5; uv[:, 0] = uv[:, 0] * c / T + g % 1; uv[:, 1] += g * 7.3 % 1; d.foreach_set("uv", uv.ravel())
    return o


F = np.float32
SUIVI = False
TRACES = []                          # where the followed vertices of the last cloth ended


# ------------------------------------------------------------------ distance fields: f(x, y, z) -> signed distance, negative inside
def rbox(x, y, z, c, h, r):
    """Rounded box: centre, half sizes, corner radius."""
    qx, qy, qz = np.abs(x - c[0]) - (h[0] - r), np.abs(y - c[1]) - (h[1] - r), np.abs(z - c[2]) - (h[2] - r)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r


def rect2(a, b, h, r):
    qa, qb = np.abs(a) - (h[0] - r), np.abs(b) - (h[1] - r)
    return np.sqrt(np.maximum(qa, 0) ** 2 + np.maximum(qb, 0) ** 2) + np.minimum(np.maximum(qa, qb), 0) - r


def cyl(x, y, z, c, r, h, e=.002, axis=2):
    """Cylinder with rounded rims: centre, radius, half height, rim radius."""
    p = [x - c[0], y - c[1], z - c[2]]; w = p.pop(axis)
    a, b = np.sqrt(p[0] ** 2 + p[1] ** 2) - (r - e), np.abs(w) - (h - e)
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - e


def capsule(x, y, z, a, b, ra, rb=None):
    a, b = np.asarray(a, F), np.asarray(b, F); d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1)
    return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (ra + ((rb if rb is not None else ra) - ra) * t)


def ellips(x, y, z, c, r):
    k = np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)
    return (k - 1) * min(r)


def sunion(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def scut(a, b, k):
    """a minus b, with a rounded lip."""
    return -sunion(-a, b, k)


def sinter(a, b, k):
    return -sunion(-a, -b, k)


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def bosse(x, w, e):
    """Soft plateau |x| < w with shoulders of width e."""
    return 1 - step(np.abs(x), w - e / 2, w + e / 2)


_G = [np.random.default_rng(k).random((16, 16, 16)).astype(F) for k in range(4)]


def bruit(x, y, z, f, k=0):
    """Smooth value noise, about -1..1."""
    p = [np.asarray(v, F) * f + 40.5 for v in np.broadcast_arrays(x, y, z)]
    i = [np.floor(v).astype(np.int32) for v in p]; t = [v - j for v, j in zip(p, i)]; t = [v * v * (3 - 2 * v) for v in t]
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                out = out + _G[k][(i[0] + a) % 16, (i[1] + b) % 16, (i[2] + c) % 16] * (t[0] if a else 1 - t[0]) * (t[1] if b else 1 - t[1]) * (t[2] if c else 1 - t[2])
    return out * 2 - 1


def gradient(f, p, e):
    g = np.stack([f(*(p + d).T) - f(*(p - d).T) for d in np.eye(3, dtype=F) * e], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def solide(f, lo, hi, pas, mat, tris, name="solide", eps=None):
    """Meshes f = 0 inside the box lo..hi, thins it to about `tris` triangles, takes the shading from the field itself."""
    lo, hi = np.asarray(lo, F) - 2 * pas, np.asarray(hi, F) + 2 * pas
    ax = [np.arange(lo[i], hi[i] + pas, pas, dtype=F) for i in range(3)]
    vol = np.concatenate([np.broadcast_to(f(b[:, None, None], ax[1][None, :, None], ax[2][None, None, :]), (len(b), len(ax[1]), len(ax[2]))).astype(F)
                          for b in np.array_split(ax[0], max(1, len(ax[0]) // 32))])
    v, t, _, _ = marching_cubes(vol, 0.0, spacing=(pas,) * 3, gradient_direction="descent")
    v = (v + lo).astype(F); eps = eps or pas * .6
    _, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(v), len(v))), directed=False); lt = lab[t[:, 0]]      # drop bubbles and crumbs
    vo = np.bincount(lt, np.einsum("ij,ij->i", v[t[:, 0]] - v.mean(0), np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])), lab.max() + 1); t = t[(vo > vo.max() * .002)[lt]]; ut, t = np.unique(t, return_inverse=True); t = t.reshape(-1, 3); v = v[ut]
    for _ in range(2):
        v = v - gradient(f, v, eps) * f(*v.T)[:, None] * .9
    o = make(name, v, t.tolist(), mat, True)
    if len(t) > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / len(t); apply(o)
    return ombrer(o, f, eps)


def ombrer(o, f, eps, pos=None, seuil=.45):
    """Custom normals = gradient of the field: no faceting, even on a light mesh."""
    me = o.data
    p = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    g = gradient(f, pos(p) if pos else p, eps); n = np.empty(len(me.polygons) * 3, F); me.polygons.foreach_get("normal", n); n = np.repeat(n.reshape(-1, 3), 3, 0)      # triangles only
    k = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", k); c = g[k]; dur = np.einsum("ij,ij->i", c, n) < seuil      # real edges stay sharp
    c[dur] = n[dur]; me.normals_split_custom_set(c.tolist())
    return o


# ------------------------------------------------------------------ profiles
FIN = 0.0                            # corners sharper than this get a single facet: set by the rooms that hold many small things


def arrondi(pts, r, n=3):
    """Rounds the corners of an open polyline [(a, b)]. r: one radius, or one per point."""
    n0 = n
    P = [np.array(p, float) for p in pts]; out = [tuple(P[0])]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        q = min(r[i] if hasattr(r, "__len__") else r, lu * .49, lw * .49)
        if q < 1e-6:
            out.append(tuple(b)); continue
        s, e = b + u / lu * q, b + w / lw * q; n = 1 if q < FIN else min(n0, 2) if q < 4 * FIN else n0
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e) for t in np.linspace(0, 1, n + 1)]
    return out + [tuple(P[-1])]


def lisser(o, deg=35):
    """Smooth shading, except across edges sharper than deg."""
    me = o.data; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    bm = bmesh.new(); bm.from_mesh(me); a = math.radians(deg)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > a)
    bm.to_mesh(me); bm.free(); return o


def cadre(w, h, profil, mat, name="cadre"):
    """Mitred frame in the XY plane around an opening w x h. profil: [(distance outwards, height)], from the opening to the outside."""
    out = []; s_ = SIZE.get(mat, 1.0)
    ln = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(profil, profil[1:])])]) / s_; m = len(profil)
    for k, (l, d) in enumerate(((w, h), (h, w), (w, h), (h, w))):
        V = [(s * (l / 2 + a), -d / 2 - a, z) for s in (-1, 1) for a, z in profil]; of = k * .37 + .11
        o = make(name, V, [(j, j + 1, m + j + 1, m + j) for j in range(m - 1)], mat, True, [(of * 2.3 + ln[j % m], v[0] / s_ + of) for j, v in enumerate(V)])
        lisser(o, 40); o.data.transform(Matrix.Rotation(k * math.pi / 2, 4, "Z")); out.append(o)
    return out


def poser(objs, loc=(0, 0, 0), rz=0.0, M=None):
    M = M or (Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rz, 4, "Z"))
    for o in objs:
        if not o.get("uv"):
            boxuv(o)
        o.data.transform(M); o.data.update()
    return objs


def texte(s, taille, ep, mat, M):
    """Raised lettering from Blender's own font, lying in XY, centred."""
    c = bpy.data.curves.new("t", "FONT"); c.body, c.size, c.extrude, c.align_x, c.align_y, c.resolution_u = s, taille, ep, "CENTER", "CENTER", 2
    t = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    o = make("texte", [v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat); boxuv(o); o.data.transform(M); return o


def lettrage(s, h, ep, mat, M, gras=None, largeur=None, **o):
    """Raised lettering in our own letters (arabe.py, lettres.py), lying in XY, centred on the middle of its capitals. h: height of the alif or of the capitals; largeur: longest line allowed."""
    from PIL import Image, ImageDraw
    from skimage import measure
    import numpy as np, arabe
    from imprimerie import Encre, Etiquette
    ar = any("\u0600" <= c <= "\u06ff" for c in s); q = 46 if len(s) > 3 else 64; e = Etiquette(len(s) * q * 1.5 + 4 * q, q * 3, k=2); k = e.encre((0, 0, 0)); X, Y = e.w / 2, q * 2
    (k.ar if ar else k.fr)(s, X, Y, q, gras or (.70 if ar else .17), **o); u = h / q; L = k.long * u; u *= min(1, largeur / L) if largeur else 1
    m = np.pad(np.asarray(k.im, np.float32) / 255, 2); C = [c for c in (measure.approximate_polygon(c, (.55 if ar else .4) * (1 if h > .012 else 1.7 if h > .007 else 2.6 if h > .0045 else 4.2))[:-1] for c in measure.find_contours(m, .5)) if len(c) > 2]; P = [[(((b - 2) / 2 - X) * u, -((a - 2) / 2 - Y + q / 2) * u) for a, b in c] for c in C]
    c = bpy.data.curves.new("l", "CURVE"); c.dimensions, c.fill_mode, c.extrude = "2D", "FRONT", ep
    for p in P:
        sp = c.splines.new("POLY"); sp.points.add(len(p) - 1); sp.use_cyclic_u = True
        for z, (x, y) in zip(sp.points, p):
            z.co = (x, y, 0, 1)
    t = bpy.data.objects.new("l", c); bpy.context.scene.collection.objects.link(t); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces if abs(f.normal.z) > .9) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); r = make("texte", [v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons], mat); boxuv(r); r.data.transform(M); return r


def calque(region, l, h, f, mat="pochoirs", n=1024, nu=20, nv=10):
    """Print laid on a curved thing: grid of l x h metres, f(x, z) -> point just above the surface, UVs on the region (x, y, w, h) of an n pixel sheet, cut out by the alpha."""
    x0, y0, w, k = region; V, UV = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv; V.append(f((a - .5) * l, (b - .5) * h)); UV.append(((x0 + a * w) / n, 1 - (y0 + (1 - b) * k) / n))
    return make("calque", V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], mat, True, UV)


def plaque(contours, ep, biseau, mat, name="plaque"):
    """Flat plate cut out of closed outlines (holes included), bevelled on both faces; lies in XY, centred on z = 0."""
    c = bpy.data.curves.new("p", "CURVE"); c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = "2D", "BOTH", ep / 2 - biseau, biseau, 2, -biseau
    for q in contours:
        sp = c.splines.new("POLY"); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, q):
            p.co = (x, y, 0, 1)
    t = bpy.data.objects.new("p", c); bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    o = make(name, [v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    boxuv(o); return lisser(o, 32)


def rond(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def vis(loc, d, r=.004, mat="laiton", a=.4):
    """Domed slotted screw head; d = axis pointing out."""
    q = Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o = [lathe(arrondi([(r, 0), (r * .8, r * .38), (0, r * .45)], r * .2, 2), mat, 12, name="vis"), box((r * 1.7, r * .3, r * .2), (0, 0, r * .42), "noir", (0, 0, a), 0)]
    return poser(o, M=Matrix.Translation(Vector(loc)) @ q)


# ------------------------------------------------------------------ cloth
def tissu(o, colliders, pin, frames=50, masse=.35, pli=.6, amorti=2.0, tris=11000, ep=.0025, auto=True, raide=18, frein=5, suivre=()):
    """Lets a sheet fall (its current shape is its true size), then thins it and gives it a thickness."""
    g = o.vertex_groups.new(name="pin"); g.add([v.index for v in o.data.vertices if pin(v.index)], 1, "REPLACE")
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings
    s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness, s.air_damping, s.vertex_group_mass = 7, masse, raide, raide, raide / 3, pli, amorti, "pin"
    s.tension_damping = s.compression_damping = s.shear_damping = frein; s.bending_damping = .5
    k = c.collision_settings; k.distance_min, k.collision_quality, k.use_self_collision, k.self_distance_min = .005, 3, auto, .005
    for q in colliders:
        q.modifiers.new("c", "COLLISION"); q.collision.thickness_outer, q.collision.cloth_friction = .005, 14
    sc = bpy.context.scene; c.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if SUIVI and f % 8 == 0:
            z = np.array([v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]); print("  image %d : z %.3f .. %.3f, x %.3f .. %.3f, bas moyen %.3f" % (f, z[:, 2].min(), z[:, 2].max(), z[:, 0].min(), z[:, 0].max(), z[-100:, 2].mean()), flush=True)
    apply(o); sc.frame_set(1); o.vertex_groups.clear(); TRACES[:] = [[tuple(o.data.vertices[i].co) for i in q] for q in suivre]
    for q in colliders:
        q.modifiers.clear()
    m = o.modifiers.new("l", "SMOOTH"); m.factor, m.iterations = .35, 2
    m = o.modifiers.new("s", "SUBSURF"); m.levels = 1; apply(o)
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; apply(o)
    if ep:
        m = o.modifiers.new("e", "SOLIDIFY"); m.thickness, m.offset = ep, 0; apply(o)
    return lisser(o, 80)


def ceinture(pts, marge, n=90):
    """Convex outline of 2D points, pushed outwards: the way a string goes round something."""
    from scipy.spatial import ConvexHull
    q = pts[ConvexHull(pts).vertices]; c = q.mean(0); a = np.concatenate([q, q[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    t = np.linspace(0, l[-1], n, endpoint=False); r = np.stack([np.interp(t, l, a[:, i]) for i in (0, 1)], 1); d = r - c
    return r + d / np.linalg.norm(d, axis=1, keepdims=True) * marge
