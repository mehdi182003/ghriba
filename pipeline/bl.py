"""Small modelling library on top of bpy. Units: metres, Z up."""
import os, math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "game/assets/textures")
# metres covered by one repeat of each tiling texture
SIZE = dict(carreaux=1.6, granito=1.6, terre_battue=2.0, enduit=2.0, peinture=2.0, platre_nu=2.0, chaux=2.5, pierre=2.0,
            bois_vieux=1.0, bois_verni=1.0, argile=1.0, metal_peint=1.0, argent=.25, poterie=1.0, tapis=1.0, peau=.25, robe=1.0, cheveux=1.0, cuivre=.5, velours=.5, laine=.25, roseaux=.6)
WOOD = {"bois_vieux", "bois_verni"}
ROOM = "couloir"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def room(name):
    global ROOM
    ROOM = name


def image(name, data=False):
    p = os.path.join(TEX, name + ".webp")
    im = bpy.data.images.load(p, check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


FLAT = dict(  # materials without a texture set: base colour, roughness, metallic, emission
    noir=((.012, .011, .010), .55, 0), verre=((.02, .025, .022), .06, 0), plastique_bleu=((.02, .09, .26), .38, 0),
    plastique_gris=((.10, .095, .085), .42, 0), email=((.62, .60, .54), .22, 0), cire=((.62, .50, .32), .45, 0),
    fer=((.09, .075, .065), .62, .85), cendre=((.17, .16, .15), 1, 0), braise=((.05, .02, .01), .9, 0), sel=((.80, .79, .76), .85, 0),
    papier=((.55, .46, .31), .85, 0), ail=((.55, .50, .42), .7, 0), piment=((.20, .02, .012), .4, 0), ampoule=((.7, .66, .55), .15, 0), ampoule_morte=((.16, .15, .13), .10, 0),
    miroir=((.5, .5, .48), .08, 1), ecran=((.012, .014, .013), .12, 0), cuir=((.05, .03, .02), .5, 0), peau_mouton=((.42, .36, .27), 1, 0),
    fil=((.50, .44, .33), .95, 0), charbon=((.016, .014, .013), .95, 0))


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    if name in FLAT:
        c, r, me = FLAT[name]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = r, me
        return m

    def tex(n, data=False):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image(n, data)
        return t
    if name.startswith("mur"):                      # two-tone wall: paint below, limewash above
        geo, sep, step, mixn = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMix"))
        step.operation, step.inputs[1].default_value, mixn.data_type = "GREATER_THAN", 1.35, "RGBA"
        L(geo.outputs["Position"], sep.inputs[0]); L(sep.outputs[2], step.inputs[0]); L(step.outputs[0], mixn.inputs["Factor"])
        L(tex("peinture_albedo").outputs[0], mixn.inputs[6]); L(tex("enduit_albedo").outputs[0], mixn.inputs[7])
        L(mixn.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .6
        return m
    if name.startswith("photo"):
        L(tex(name).outputs[0], b.inputs["Base Color"])
        return m
    L(tex(name + "_albedo").outputs[0], b.inputs["Base Color"])
    orm, sp, nm = tex(name + "_orm", True), nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
    L(orm.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs["Roughness"]); L(sp.outputs[2], b.inputs["Metallic"])
    L(tex(name + "_normal", True).outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
    return m


def make(name, verts, faces, mat, smooth=False, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(material(mat))
    o["mat"], o["room"] = mat, ROOM
    if uvs is not None:
        lay = me.uv_layers.new(name="UVMap")
        for lp in me.loops:
            lay.data[lp.index].uv = uvs[lp.vertex_index]
        o["uv"] = 1
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def apply(o):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    return o


def bevel(o, w, seg=2, angle=35):
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = w, seg, "ANGLE", math.radians(angle)
    m.harden_normals = False
    apply(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    w = o.modifiers.new("w", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    return apply(o)


def boxuv(o, size=None, offset=None):
    """World-scale box projection. Wood gets its grain along the longest axis."""
    mat = o["mat"]
    s = size or SIZE.get(mat.split(":")[0], 1.0)
    me = o.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ext = co.max(0) - co.min(0)
    off = offset if offset is not None else (random.random(), random.random()) if mat in WOOD else (0, 0)
    lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    long = int(np.argmax(ext))
    for p in me.polygons:
        n = p.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        ax = [i for i in range(3) if i != a]        # (u axis, v axis)
        if mat in WOOD and long in ax and ax[1] != long:
            ax.reverse()
        sg = 1 if n[a] > 0 else -1
        for li in p.loop_indices:
            c = co[me.loops[li].vertex_index]
            lay.data[li].uv = (c[ax[0]] * sg / s + off[0], c[ax[1]] / s + off[1])
    o["uv"] = 1
    return o


def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """Bakes the transform into the mesh, after UVs were made in local space."""
    if not o.get("uv"):
        boxuv(o)
    m = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    if scale:
        m = m @ Matrix.Diagonal((*((scale,) * 3 if isinstance(scale, (int, float)) else scale), 1))
    o.data.transform(m)
    o.data.update()
    return o


def box(size, loc=(0, 0, 0), mat="noir", rot=(0, 0, 0), bev=.004, seg=2, name="box", wob=0.0):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = make(name, v, f, mat)
    if wob:
        subdivide(o, max(.05, max(size) / 14))
        lumpy(o, wob, 3.0)
    if bev:
        bevel(o, min(bev, min(size) * .45), seg)
    return place(o, loc, rot)


def subdivide(o, step):
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(8):
        e = [e for e in bm.edges if e.calc_length() > step * 1.5]
        if not e:
            break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bm.to_mesh(o.data); bm.free()
    return o


def lumpy(o, amp, freq, seed=0.0, octaves=3, along=None):
    me = o.data
    for v in me.vertices:
        p = v.co * freq + Vector((seed, seed * 1.7, -seed))
        d = noise.noise_vector(p) if octaves == 1 else noise.turbulence_vector(p, octaves, False)
        if along is not None:
            v.co += Vector(along) * d.x * amp
        else:
            v.co += d * amp
    me.update()
    return o


def slab(origin, udir, vdir, w, h, t, mat, holes=(), step=.25, bump=0.0, bfreq=1.2, round_=0.0, top=None, name="mur", seed=0.0):
    """Wall with rectangular holes [(u0, v0, u1, v1)]. The visible face looks along udir x vdir; thickness goes behind."""
    O, U, V = Vector(origin), Vector(udir), Vector(vdir)
    N_ = U.cross(V)
    def brk(total, cuts):
        b = sorted({0.0, total, *cuts})
        out = []
        for a, c in zip(b, b[1:]):
            k = max(1, round((c - a) / step))
            out += [a + (c - a) * i / k for i in range(k)]
        return out + [total]
    us, vs = brk(w, [c for q in holes for c in (q[0], q[2])]), brk(h, [c for q in holes for c in (q[1], q[3])])
    def solid(i, j):
        if not (0 <= i < len(us) - 1 and 0 <= j < len(vs) - 1):
            return False
        a, b = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
        return not any(q[0] < a < q[2] and q[1] < b < q[3] for q in holes)
    idx, verts, faces = {}, [], []
    kd = max(1, round(t / max(step, .12))) if holes or bump else 1
    def vid(i, j, k):
        key = (i, j, k)
        if key not in idx:
            z = vs[j]
            if top:
                z = z * top(us[i]) / h
            idx[key] = len(verts)
            verts.append(O + U * us[i] + V * z - N_ * (t * k / kd))
        return idx[key]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            if not solid(i, j):
                continue
            faces.append((vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0)))
            faces.append((vid(i, j, kd), vid(i, j + 1, kd), vid(i + 1, j + 1, kd), vid(i + 1, j, kd)))
            for (di, dj, a, b) in ((-1, 0, (i, j + 1), (i, j)), (1, 0, (i + 1, j), (i + 1, j + 1)), (0, -1, (i, j), (i + 1, j)), (0, 1, (i + 1, j + 1), (i, j + 1))):
                if not solid(i + di, j + dj):
                    for k in range(kd):
                        faces.append((vid(*a, k), vid(*a, k + 1), vid(*b, k + 1), vid(*b, k)))
    o = make(name, verts, faces, mat)
    if round_:
        bevel(o, round_, 3, 60)
    if bump:
        lumpy(o, bump, bfreq, seed)
    if bump or round_:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    boxuv(o, offset=(seed * .37, seed * .11))
    return o


def lathe(profile, mat, seg=48, loc=(0, 0, 0), rot=(0, 0, 0), name="tour", square=None, wob=0.0, seed=0.0, uvwrap=None, close=True, scale=None):
    """Revolves [(r, z)]. square: superellipse exponent for hand-built square jars."""
    verts, faces, uvs = [], [], []
    ln = [0]
    for a, b in zip(profile, profile[1:]):
        ln.append(ln[-1] + math.dist(a, b))
    size = SIZE.get(mat, 1.0)
    rm = max(p[0] for p in profile)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        k = 1.0 if not square else (abs(c) ** square + abs(s) ** square) ** (-1 / square)
        for (r, z), l in zip(profile, ln):
            verts.append((r * c * k, r * s * k, z))
            uvs.append((uvwrap * i / seg, l / ln[-1]) if uvwrap else (round(2 * math.pi * rm / size + .5) * i / seg, l / size))
    m = len(profile)
    for i in range(seg):
        for j in range(m - 1):
            a, b = i * m + j, (i + 1) * m + j
            faces.append((a, b, b + 1, a + 1))
    o = make(name, verts, faces, mat, True, uvs)
    if wob:
        lumpy(o, wob, 2.2 / max(rm, .05) * .4, seed)      # seam verts share a position, so stay welded
    return place(o, loc, rot, scale)


def spline(pts, n):
    """Catmull-Rom through pts, n samples per span."""
    p = [Vector(q) if len(q) == 3 else Vector((*q, 0)) for q in pts]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-1]]


def prof(pts, n=6):
    return [(max(q.x, 0), q.y) for q in spline(pts, n)]


def tube(path, r, mat, seg=8, name="tube", loc=(0, 0, 0), rot=(0, 0, 0), wob=0.0, cap=True, flat=1.0):
    """Sweeps a circle along path. r: number or list."""
    path = [Vector(p) for p in path]
    n = len(path)
    rs = [r] * n if isinstance(r, (int, float)) else r
    verts, uvs, faces = [], [], []
    t0 = (path[1] - path[0]).normalized()
    up = Vector((0, 0, 1)) if abs(t0.z) < .9 else Vector((1, 0, 0))
    x = t0.cross(up).normalized()
    size, l = SIZE.get(mat, 1.0), 0
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        x = (x - t * x.dot(t)).normalized()
        y = t.cross(x)
        if i:
            l += (p - path[i - 1]).length
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            w = 1 + (wob * noise.noise(Vector((k % seg * 1.3, l * 3, rs[i] * 50))) if wob else 0)
            verts.append(p + (x * math.cos(a) + y * math.sin(a) * flat) * rs[i] * w)
            uvs.append((k / seg * max(1, round(6.28 * max(rs) / size)) if mat not in WOOD else k / seg * 6.28 * max(rs) / size, l / size))
    m = seg + 1
    for i in range(n - 1):
        for k in range(seg):
            a = i * m + k
            faces.append((a, a + 1, a + m + 1, a + m))
    if cap:
        faces.append(tuple(range(seg - 1, -1, -1)))
        faces.append(tuple((n - 1) * m + k for k in range(seg)))
    o = make(name, verts, faces, mat, True, uvs)
    return place(o, loc, rot)


def sheet(fn, nu, nv, mat, name="drap", thick=0.0, loc=(0, 0, 0), rot=(0, 0, 0), uv=(1, 1)):
    """Parametric surface fn(u, v) -> xyz, u and v in 0..1."""
    verts = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    uvs = [(i / nu * uv[0], j / nv * uv[1]) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = make(name, verts, faces, mat, True, uvs)
    if thick:
        m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = thick; m.offset = 0
        apply(o)
    return place(o, loc, rot)


def pillow(size, loc, mat, rot=(0, 0, 0), puff=.5, wob=.012, seed=0.0, name="coussin", sag=0.0):
    """Stuffed box: cushions, mattresses, sacks."""
    x, y, z = (s / 2 for s in size)
    o = box(size, mat=mat, bev=0, name=name)
    subdivide(o, max(size) / 22)
    for v in o.data.vertices:
        a, b = v.co.x / x, v.co.y / y
        e = max(0, 1 - abs(a) ** 6) ** .4 * max(0, 1 - abs(b) ** 6) ** .4
        v.co.z *= (1 - puff) + puff * e * 1.25
        v.co.x *= 1 - .05 * (1 - abs(b) ** 3) * 0 - .04 * abs(v.co.z / z)
        v.co.z -= sag * e * (.6 + .4 * noise.noise(Vector((a * 2 + seed, b * 2, 0))))
    lumpy(o, wob, 5, seed)
    m = o.modifiers.new("s", "SUBSURF"); m.levels = 1
    apply(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return place(o, loc, rot)


def drape(size, res, loc, mat, colliders, frames=45, pin=None, name="drap", thick=.004, seed=0, stiff=8):
    """Real cloth simulation: a sheet falling on colliders."""
    w, h = size
    o = sheet(lambda u, v: ((u - .5) * w, (v - .5) * h, noise.noise(Vector((u * 4 + seed, v * 4, 0))) * .02), res, int(res * h / w), mat, name, uv=(w / SIZE.get(mat, 1), h / SIZE.get(mat, 1)))
    o.data.transform(Matrix.Translation(Vector(loc)))
    c = o.modifiers.new("cloth", "CLOTH")
    s = c.settings
    s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.bending_stiffness, s.air_damping = 6, .35, stiff, stiff, .35, 1.5
    c.collision_settings.distance_min = .008
    c.collision_settings.use_self_collision = True
    c.collision_settings.self_distance_min = .006
    if pin:
        g = o.vertex_groups.new(name="pin")
        g.add([v.index for v in o.data.vertices if pin(v.co)], 1, "REPLACE")
        s.vertex_group_mass = "pin"
    tmp = []
    for q in colliders:
        q.modifiers.new("c", "COLLISION")
        q.collision.thickness_outer = .008
        q.collision.cloth_friction = 12
    sc = bpy.context.scene
    c.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    apply(o)
    for q in colliders:
        q.modifiers.clear()
    sc.frame_set(1)
    m = o.modifiers.new("s", "SUBSURF"); m.levels = 1
    if thick:
        m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = thick
    apply(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def join(objs, name):
    objs = [o for o in objs if o]
    for o in objs:                                   # joining needs matching UV layer names
        if o.data.uv_layers:
            o.data.uv_layers[0].name = "UVMap"
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    r, m = objs[0]["room"], objs[0]["mat"]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    o["room"], o["mat"], o["uv"] = r, m, 1
    return o
