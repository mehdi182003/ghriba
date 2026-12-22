"""Teryel, the ogress: head (visage.py) and arms (mains.py) dressed, haired, rigged and animated.

She faces -Y in Blender (+Z in Godot). Feet of the dress at z = 0, about 2.05 m tall with her stoop.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from mathutils.bvhtree import BVHTree
import visage, mains, corps
from champ import ss

V3 = lambda *a: np.array(a, np.float32)
YEUX = V3(0, -.205, 1.851)           # between her eyes: origin of visage.py
rng = np.random.default_rng(12)

# rest skeleton: name -> (head, tail, parent)
BONES = dict(
    root=((0, 0, 0), (0, 0, .3), None), hips=((0, .03, .98), (0, .055, 1.17), "root"), spine=((0, .055, 1.17), (0, .090, 1.40), "hips"),
    chest=((0, .090, 1.40), (0, .0, 1.635), "spine"), neck=((0, .0, 1.635), (0, -.110, 1.775), "chest"), head=((0, -.110, 1.775), (0, -.150, 1.97), "neck"),
    jaw=((0, -.147, 1.821), (0, -.215, 1.745), "head"), oeilL=((.0323, -.205, 1.851), (.0323, -.235, 1.851), "head"), oeilR=((-.0323, -.205, 1.851), (-.0323, -.235, 1.851), "head"), levre=((0, -.147, 1.821), (0, -.225, 1.790), "head"))
ARM = {}
for s, n in ((1, "L"), (-1, "R")):
    sh, el, wr = V3(s * .166, .005, 1.572), V3(s * .300, .045, 1.175), V3(s * .335, -.135, .795)
    BONES["clav" + n] = ((s * .03, .0, 1.615), tuple(sh), "chest")
    BONES["thigh" + n] = ((s * .085, .040, .96), (s * .095, -.020, .53), "hips"); BONES["shin" + n] = ((s * .095, -.020, .53), (s * .100, .035, .085), "thigh" + n)
    BONES["foot" + n] = ((s * .100, .035, .085), (s * .120, -.110, .022), "shin" + n)
    BONES["arm" + n] = (tuple(sh), tuple(el), "clav" + n)
    BONES["fore" + n] = (tuple(el), tuple(wr), "arm" + n)
    pal = wr + V3(-s * .012, -.035, -.105)
    BONES["hand" + n] = (tuple(wr), tuple(pal), "fore" + n)
    ARM[n] = (sh, el, wr, pal)
    for i in range(4):                               # long fingers, one joint too many
        ox = (i - 1.5) * .023
        a = pal + V3(s * .004, ox * 1.15 + .004, .012 - abs(i - 1.2) * .006)
        L = (.052, .060, .056, .043)[i]
        b = a + V3(-s * .008, -.010 + ox * .35, -L)
        c = b + V3(-s * .016, -.012 + ox * .15, -L * .80)
        d = c + V3(-s * .022, -.006, -L * .72)
        for k, (p, q) in enumerate(((a, b), (b, c), (c, d))):
            BONES["f%d%d%s" % (i, k, n)] = (tuple(p), tuple(q), "hand" + n if k == 0 else "f%d%d%s" % (i, k - 1, n))
    a = wr + V3(-s * .004, -.036, -.030)
    b = a + V3(-s * .020, -.040, -.040); c = b + V3(-s * .012, -.020, -.048)
    BONES["t0" + n] = (tuple(a), tuple(b), "hand" + n); BONES["t1" + n] = (tuple(b), tuple(c), "t0" + n)


# ---------------------------------------------------------------- body parts
def capsule(P, a, b, r0, r1=None):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    r1 = r0 if r1 is None else r1
    d = b - a
    t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)


def grid_mesh(name, v, f, uv, mat):
    """uv is per face corner."""
    o = make(name, v, np.asarray(f).tolist(), mat, True)
    o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel()); o["uv"] = 1
    return o


def setcol(o, col):
    at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.hstack([col, np.ones((len(col), 1), np.float32)]).astype(np.float32).ravel())


def tete():
    """Head with the weights of its bones."""
    R, P, f, uv, fs = visage.tete()
    o = grid_mesh("tete", P + YEUX, f, uv, "peau_tete")
    jaw, lip = visage.machoire(R, f, fs), visage.levre(R, f, fs)
    low = np.maximum(ss(R[:, 1], .015, .07), ss(-R[:, 2], .122, .135))
    nk = ss(-R[:, 2], .070, .150) * low * (1 - jaw); ch = ss(-R[:, 2], .165, .215) * low
    lip = lip * (1 - jaw)
    W = np.stack([(1 - nk) * (1 - jaw) * (1 - lip), nk * (1 - ch), nk * ch, jaw * (1 - nk), lip * (1 - nk) * (1 - jaw)], 1)
    return o, ["head", "neck", "chest", "jaw", "levre"], W / W.sum(1, keepdims=True)


def yeux():
    v, f, u = visage.geo_oeil()
    return [(grid_mesh("globe" + n, v + visage.EYE * V3(s, 1, 1) + YEUX, f, u[np.array(f)], "oeil"), "oeil" + n) for s, n in ((1, "L"), (-1, "R"))]


def bouche():
    out = {}
    for v, f, col, low, kind in visage.dents():
        o = make(kind, v + YEUX, f, kind, True); setcol(o, col); o["uv"] = 1
        m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; apply(o)
        out.setdefault((kind, "jaw" if low else "head"), []).append(o)
    return [(join(q, k + b), b) for (k, b), q in out.items()]


def arm(n):
    s = 1 if n == "L" else -1
    _, _, wr, _ = ARM[n]; el = ARM[n][1]
    B = lambda k: (np.array(BONES[k + n][0], np.float32), np.array(BONES[k + n][1], np.float32))
    _, P, f, uv, names, W = mains.bras(BONES)
    if s < 0:
        P = P * V3(-1, 1, 1); f = f[:, ::-1]; uv = uv[:, ::-1]
    o = grid_mesh("bras" + n, P, f, uv, "peau_main")
    # long horn nails growing from under the skin
    nails = []
    tree = BVHTree.FromPolygons(P.tolist(), f.tolist())
    for k in ["f%d2" % i for i in range(4)] + ["t1"]:
        a, b = B(k); d = (b - a) / np.linalg.norm(b - a); dors = V3(s, 0, .0) if k[0] == "f" else V3(s * .75, -.65, .1)
        dors = dors - d * (dors @ d); dors /= np.linalg.norm(dors); side = np.cross(d, dors)
        L = float(rng.uniform(.020, .030)); wd = .0050 if k == "t1" else .0043; vs = []
        nu, nv = 8, 14
        for j in range(nv + 1):
            t = j / nv; c = b + d * (-.0095 + (L + .0095) * t)
            h = tree.ray_cast(Vector(c + dors * .03), Vector(-dors), .03)
            top = (np.array(h[0]) - c) @ dors if h[0] is not None and t < .42 else None
            lift = top + .0002 if top is not None else last - .0004 - .0012 * max(0, t - .5)
            last = lift
            ww = wd * (1 - .80 * max(0, (t - .55) / .45) ** 1.6)
            for i in range(nu + 1):
                q = (i / nu - .5) * 2
                vs.append(c + side * q * ww + dors * (lift - .0017 * q * q * (1 - .4 * t)) + d * rng.normal(0, .0002))
        fc = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        o2 = make("ongle", vs, fc, "corne", True); o2["uv"] = 1
        m = o2.modifiers.new("e", "SOLIDIFY"); m.thickness = .0006; m.offset = -s; apply(o2)
        co = np.array([q.co for q in o2.data.vertices], np.float32); z = ((co - b) @ d + .0095) / (L + .0095)
        col = np.ones((len(co), 3), np.float32) * V3(.060, .034, .022)
        visage.mix(col, ss(z, .35, .8), (.150, .105, .060)); visage.mix(col, ss(np.abs(visage.noise(co, (900, 900, 120), 7)), .3, .8) * .6, (.03, .018, .013)); visage.mix(col, ss(z, .85, 1) * .7, (.035, .022, .016))
        setcol(o2, col); nails.append((o2, k + n))
    # silver bangles: the sound she steals
    br = []
    ax = Vector(wr - el).normalized()
    q = Vector((0, 0, 1)).rotation_difference(ax)
    for k, t in enumerate((.80, .86, .915)):
        c = Vector(el + (wr - el) * t)
        ring = lathe([(.0300, -.006), (.0325, -.006), (.0338, 0), (.0325, .006), (.0300, .006), (.0300, -.006)], "argent", 40, (0, 0, 0), (.16 * (-1) ** k, .10, 0))
        ring.data.transform(Matrix.Translation(c) @ q.to_matrix().to_4x4())
        br.append(ring)
    return o, [m + n for m in names], W, nails, br


# ---------------------------------------------------------------- dress, legs, hair
def robe_():
    import robe
    d = np.load(robe.CACHE)
    o = grid_mesh("robe", d["v"], d["f"], d["uv"], "robe")
    m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; m.boundary_smooth = "ALL"; o = apply(o)
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    bs = ["hips", "spine", "chest"] + [b + n for b in ("arm", "fore", "thigh", "shin") for n in "LR"]
    D = np.stack([np.maximum(capsule(v, *BONES[b][:2], 0.0), .02) for b in bs], 1)
    sl = ss(np.abs(v[:, 0]), .150, .212) * (v[:, 2] > .93)
    for j, b in enumerate(bs):
        if b[:-1] in ("arm", "fore"):
            D[:, j] = np.where(v[:, 0] * (1 if b[-1] == "L" else -1) > 0, D[:, j] / (sl + 1e-3), 9)
        else:
            D[:, j] /= 1.001 - sl * .999 if j < 3 else 1
        if b[:-1] in ("thigh", "shin"):
            D[:, j] += .22 * ss(v[:, 2], .80, 1.02) + .04
    return o, bs, (D.min(1, keepdims=True) / D) ** 2.6


def peau_nue():
    out = []
    for name, (v, f, col, bs, W) in (("jambes", corps.jambes(BONES)), ("poitrine", corps.poitrine(BONES))):
        o = make(name, v, f.tolist(), "peau", True); setcol(o, col); boxuv(o); out.append((o, bs, W))
    return out


def apercu_cheveux():
    """Strands as a Blender curves object: preview only, the engine has its own mesh."""
    d = np.load(os.path.join(ROOT, "build/cheveux.npz")); p, w, c = d["p"], d["w"], d["c"]
    h = bpy.data.hair_curves.new("cheveux"); h.add_curves([p.shape[1]] * p.shape[0]); h.points.foreach_set("position", p.ravel())
    h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", w.ravel() * .5)
    h.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones(c.shape[:2] + (1,), np.float32)], 2).ravel())
    o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("cheveux"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .38
    t = nt.nodes.new("ShaderNodeAttribute"); t.attribute_name = "Col"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); h.materials.append(m)


# ---------------------------------------------------------------- rig
def skin(o, bones, arma, power=4.0, rigid=None, W=None):
    """Weights from the distance to bone segments, or given."""
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    if rigid:
        o.vertex_groups.new(name=rigid).add(range(len(v)), 1.0, "REPLACE")
    else:
        if W is None:
            d = np.stack([np.maximum(capsule(v, *BONES[b][:2], 0.0), 2e-3) for b in bones], 1)
            W = (d.min(1, keepdims=True) / d) ** power
        w = np.array(W, np.float32)
        k = np.argsort(-w, 1)[:, 4:]
        np.put_along_axis(w, k, 0, 1)
        w /= w.sum(1, keepdims=True)
        for j, b in enumerate(bones):
            g = o.vertex_groups.new(name=b)
            q = np.round(w[:, j], 3)
            for val in np.unique(q[q > .004]):
                g.add(np.nonzero(q == val)[0].tolist(), float(val), "REPLACE")
    o.modifiers.new("arm", "ARMATURE").object = arma
    o.parent = arma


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
        return {"chest": [(AX, 1.6 * b)], "spine": [(AX, 1.0 * b), (AY, .8 * math.sin(p * tau))], "neck": [(AX, -1.5 * b), (AY, 7)], "head": [(AY, 13 + tw), (AX, 5)], "jaw": [(AX, 4 + 1.5 * b + abs(tw) * .35)], "clavL": [(AY, -1.5 * b)], "clavR": [(AY, 1.5 * b)]}
    def idle(p, t):
        return mixr(base(t, p), fingers(9, 2, p * tau * 3 / 2.1, 6)), (0, 0, 0)
    def weave(p, t):
        k = math.sin(p * tau * 2)
        return mixr(base(t, p), {"armL": [(AX, -58 + 5 * k), (AY, -6)], "foreL": [(AX, -46 - 6 * k)], "armR": [(AX, -64 - 5 * k), (AY, 6)], "foreR": [(AX, -38 + 8 * k)], "handL": [(AX, 18 * k)], "handR": [(AX, -18 * k)]},
                    fingers(20, 3, p * tau * 6 / 2.1, 9)), (0, 0, 0)
    def walk(p, t):
        k = math.sin(p * tau)
        c = abs(math.cos(p * tau))
        return mixr({"hips": [(AZ, 7 * k), (AY, 3.5 * k)], "spine": [(AX, 7), (AZ, -6 * k)], "chest": [(AX, 6), (AY, -4 * k)], "neck": [(AX, -8)], "head": [(AY, 15 - 6 * k), (AX, -4)], "jaw": [(AX, 9 + 2 * c)], "levre": [(AX, -2)],
                     "armL": [(AX, 14 * k)], "armR": [(AX, -14 * k)], "foreL": [(AX, -10 - 6 * k)], "foreR": [(AX, -10 + 6 * k)]}, fingers(10, 2, p * tau / 2.1, 4)), (0, .018 * c, 0)
    def reach(p, t):
        e = 1 - (1 - min(1, p * 1.5)) ** 3
        sh = math.sin(p * 70) * 2.2 * e
        return mixr({"spine": [(AX, 14 * e)], "chest": [(AX, 12 * e), (AY, sh)], "neck": [(AX, -14 * e)], "head": [(AX, -14 * e + sh), (AY, 24 * e + sh * 2)], "jaw": [(AX, 31 * e + sh * 1.5)], "levre": [(AX, -7.5 * e)], "armL": [(AX, -84 * e), (AZ, 9 * e)], "armR": [(AX, -76 * e), (AZ, -9 * e)],
                     "foreL": [(AX, 6 * e + sh)], "foreR": [(AX, 2 * e - sh)], "handL": [(AX, -20 * e)], "handR": [(AX, -20 * e)]}, fingers(9 - 24 * e, 9 * e, t, 4)), (0, 0, 0)
    action(arma, "attente", 180, idle); action(arma, "tissage", 150, weave); action(arma, "marche", 48, walk); action(arma, "saisie", 30, reach, 1)


FLAT.update(corne=((1, 1, 1), .38, 0), dent=((1, 1, 1), .30, 0), gencive=((1, 1, 1), .22, 0))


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


def matieres():
    material("robe")
    for n in ("robe",):
        m = bpy.data.materials[n]; nt = m.node_tree
        t = next(q for q in nt.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name)
        nt.links.new(t.outputs[1], nt.nodes["Principled BSDF"].inputs["Alpha"])
    for n in ("corne", "dent", "gencive", "peau"):
        vcol(material(n))
    for n in ("peau_tete", "peau_main"):
        b = material(n).node_tree.nodes["Principled BSDF"]
        b.inputs["Subsurface Weight"].default_value = .2; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = .004
    m = bpy.data.materials.new("oeil"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image("oeil_albedo")
    b = m.node_tree.nodes["Principled BSDF"]; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .05


if __name__ == "__main__":
    if "peindre" in sys.argv:
        k = 2048 if "vite" in sys.argv else 4096
        reset(); visage.peindre(k); visage.oeil(); mains.peindre_main(k, BONES)
    reset(); room("teryel");     matieres(); arma = rig(); parts = []
    h, bs, W = tete(); skin(h, bs, arma, W=W); parts.append(h)
    for o, b in yeux() + bouche():
        skin(o, None, arma, rigid=b); parts.append(o)
    for n in "LR":
        a, bs, W, nails, br = arm(n); skin(a, bs, arma, W=W); parts.append(a)
        for o, b in nails:
            skin(o, None, arma, rigid=b); parts.append(o)
        b = join(br, "bracelets" + n); skin(b, None, arma, rigid="fore" + n); parts.append(b)
    for o, bs, W in [robe_()] + peau_nue():
        skin(o, bs, arma, W=W); parts.append(o)
    anims(arma)
    print({p.name: len(p.data.polygons) for p in parts}, sum(len(p.data.polygons) for p in parts))
    apercu_cheveux()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "build/teryel.blend"))
