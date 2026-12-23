"""Paints one object as a whole, by position in space: wear on its real edges, dirt in its real hollows, no seam and no repeat.

atlas(o)                      unique UVs
cuire(o, nom, n, peindre)     writes game/assets/textures/<nom>_{albedo,normal,orm}.webp and gives the object the material <nom>
peindre(P, N) receives the texels as arrays (points and normals, metres) and returns a dict: c colour, r roughness, m metal, ao, n normal.
"""
from atelier import *
from numba import njit
from scipy.ndimage import distance_transform_edt
from PIL import Image
from make_textures import OUT


def atlas(o, angle=62, marge=.004):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=marge, area_weight=0.0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    o["uv"] = 1; return o


@njit(cache=True)
def _trame(uv, tri, n, T, B):
    for k in range(len(tri)):
        a, b, c = uv[k, 0] * n - .5, uv[k, 1] * n - .5, uv[k, 2] * n - .5; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-12:
            continue
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]) - .8)), int(np.ceil(max(a[0], b[0], c[0]) + .8)); y0, y1 = int(np.floor(min(a[1], b[1], c[1]) - .8)), int(np.ceil(max(a[1], b[1], c[1]) + .8))
        for y in range(max(0, y0), min(n - 1, y1) + 1):
            for x in range(max(0, x0), min(n - 1, x1) + 1):
                w1 = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d; w0 = 1 - w1 - w2; m = min(w0, w1, w2)
                if m > -1e-6 or (m > -.35 and T[y, x] < 0):                       # half a pixel over the edge, unless the texel is taken
                    T[y, x] = k; s = max(w0, 0) + max(w1, 0) + max(w2, 0); B[y, x, 0], B[y, x, 1], B[y, x, 2] = max(w0, 0) / s, max(w1, 0) / s, max(w2, 0) / s


def texels(o, n):
    """Mask, positions and normals of the texels covered by the object (row 0 at the bottom)."""
    me = o.data; me.calc_loop_triangles(); k = len(me.loop_triangles); L = np.empty(k * 3, np.int32); me.loop_triangles.foreach_get("loops", L); L = L.reshape(-1, 3); W = np.empty(k * 3, np.int32); me.loop_triangles.foreach_get("vertices", W); W = W.reshape(-1, 3)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(np.float64); p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3)
    nn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3); T = np.full((n, n), -1, np.int32); B = np.zeros((n, n, 3), np.float32); _trame(uv[L], W, n, T, B)
    m = T >= 0; t, b = T[m], B[m][..., None]; P = (p[W[t]] * b).sum(1); N_ = (nn[L[t]] * b).sum(1); N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9); return m, P.astype(np.float32), N_.astype(np.float32)


def relief3(h, P, N_, e):
    """Normal N bent by the height h(x, y, z) in metres, measured over the distance e."""
    g = np.stack([h(*(P + d).T) - h(*(P - d).T) for d in np.eye(3, dtype=np.float32) * e], 1) / (2 * e); g = g - N_ * np.einsum("ij,ij->i", g, N_)[:, None]; q = N_ - g; return q / np.linalg.norm(q, axis=1, keepdims=True)


def creux(f, P, N_, pas):
    """Ambient occlusion from the distance field f: 1 open, 0 buried."""
    a = 0; s = 0
    for i, d in enumerate(pas):
        w = .7 ** i; a = a + w * np.clip(f(*(P + N_ * d).T) / d, 0, 1); s += w
    return a / s


def arete(f, P, N_, e):
    """Curvature from the distance field: positive on ridges, negative in hollows, in units of 1/e."""
    return sum(f(*(P + d).T) + f(*(P - d).T) - 2 * f(*P.T) for d in np.eye(3, dtype=np.float32) * e) / e


def boucher(a, m):
    """Spreads the colours past the borders of the islands, so that no seam shows from afar."""
    i = distance_transform_edt(~m, return_distances=False, return_indices=True); return a[i[0], i[1]]


def tangente(o, m, Nn, n):
    """Object-space normals -> tangent space, by Blender itself (same tangents as the game engines)."""
    im = bpy.data.images.new("_no", n, n, float_buffer=True, is_data=True); b = np.ones((n, n, 4), np.float32); q = np.zeros((n, n, 3), np.float32); q[..., 2] = 1; q[m] = Nn; b[..., :3] = boucher(q, m) * .5 + .5; im.pixels.foreach_set(b.ravel()); im.update()
    ma = bpy.data.materials.new("_cuit"); ma.use_nodes = True; T = ma.node_tree; bs = T.nodes["Principled BSDF"]; t = T.nodes.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Closest"; nm = T.nodes.new("ShaderNodeNormalMap"); nm.space = "OBJECT"; T.links.new(t.outputs[0], nm.inputs["Color"]); T.links.new(nm.outputs[0], bs.inputs["Normal"])
    out = bpy.data.images.new("_nt", n, n, float_buffer=True, is_data=True); t2 = T.nodes.new("ShaderNodeTexImage"); t2.image = out; T.nodes.active = t2; t2.select = True; vieux = list(o.data.materials); o.data.materials.clear(); o.data.materials.append(ma)
    ix = np.empty(len(o.data.polygons), np.int32); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.render.bake.margin = 0; sc.render.bake.use_clear = True; bpy.ops.object.select_all(action="DESELECT"); o.hide_render = False; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z", margin=0); r = np.empty(n * n * 4, np.float32); out.pixels.foreach_get(r); r = r.reshape(n, n, 4)
    o.data.materials.clear()
    for v in vieux:
        o.data.materials.append(v)
    ok = (r[..., 3] > .5) & (r[..., 2] > .02); bpy.data.images.remove(im); bpy.data.images.remove(out); bpy.data.materials.remove(ma); return boucher(r[..., :3], ok) if ok.any() else None


def cuire(o, nom, n, peindre):
    """Whole object, one material. Call once its UVs are laid by atlas()."""
    m, P, N_ = texels(o, n); q = peindre(P, N_); k = len(P); plein = lambda v, d: np.broadcast_to(np.asarray(v if v is not None else d, np.float32), (k,))
    c = np.zeros((n, n, 3), np.float32); c[m] = np.clip(q["c"], 0, 1); orm = np.zeros((n, n, 3), np.float32); orm[m] = np.clip(np.stack([plein(q.get("ao"), 1), np.clip(plein(q.get("r"), .5), .04, 1), plein(q.get("m"), 0)], 1), 0, 1); c, orm = boucher(c, m), boucher(orm, m)
    nt = tangente(o, m, q["n"], n); p = os.path.join(OUT, nom)
    for a, s, ql in ((c, "albedo", 91), (nt, "normal", 94), (orm, "orm", 91)):
        Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(p + "_%s.webp" % s, quality=ql, method=4)
    if nom in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[nom])
    o.data.materials.clear(); o.data.materials.append(material(nom)); print("   %s : %d %% de la planche utilisee" % (nom, 100 * m.mean()), flush=True); return o
