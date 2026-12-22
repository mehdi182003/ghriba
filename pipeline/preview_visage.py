"""preview_visage.py out.png [view: face|trois|profil|bouche] [jaw degrees] [clay]: the head alone, in Cycles."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from visage import *
out, view, jaw = sys.argv[1], (sys.argv + ["face"])[2] if len(sys.argv) > 2 else "face", float(sys.argv[3]) if len(sys.argv) > 3 else 0
clay = "clay" in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene


def rot(v, w, jaw=jaw):
    a = math.radians(jaw); c, d = math.cos(a), math.sin(a); q = v - HINGE
    r = np.stack([q[:, 0], q[:, 1] * c - q[:, 2] * d, q[:, 1] * d + q[:, 2] * c], 1) + HINGE
    return v + (r - v) * w[:, None]


def obj(name, v, f, uv=None, col=None, tex=None, rough=.5, sub=0, sss=.0):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [list(map(int, q)) for q in f])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); s.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; me.materials.append(m)
    b.inputs["Roughness"].default_value = rough
    def im(n, data):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + n + ".webp", check_existing=True)
        if data: t.image.colorspace_settings.name = "Non-Color"
        return t.outputs[0]
    if clay:
        b.inputs["Base Color"].default_value = (.35, .33, .31, 1)
    elif tex:
        nt.links.new(im(tex + "_albedo", False), b.inputs["Base Color"])
        if tex != "oeil":
            q = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(im(tex + "_orm", True), q.inputs[0]); nt.links.new(q.outputs[1], b.inputs["Roughness"])
    elif col is not None:
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.hstack([col, np.ones((len(col), 1))]).astype(np.float32).ravel())
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs[0], b.inputs["Base Color"])
    if tex and tex != "oeil" and not clay:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(im(tex + "_normal", True), nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if sss and not clay:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = .004
    if sub:
        o.modifiers.new("s", "SUBSURF").render_levels = sub
    return o


R, P, f, uv, fs = tete()
w = machoire(R, f, fs)
l = levre(R, f, fs)
obj("tete", rot(P, w) + rot(P, l, -jaw * .24) - P, f, uv, tex="peau_tete", sss=.25)
v, fc, u = geo_oeil()
for k in (-1, 1):
    obj("oeil", v + EYE * A(k, 1, 1), fc, u[np.array(fc)], tex="oeil", rough=.05)
for v, fc, col, low, kind in dents():
    obj(kind, rot(v, np.full(len(v), float(low), np.float32)), fc, col=col, rough=.22, sub=1)
C = dict(face=((.05, -.62, .0), (0, .0, -.025), 70), trois=((.40, -.50, .03), (0, .02, -.03), 70), profil=((.72, -.02, -.02), (0, .04, -.03), 70), bouche=((.03, -.34, -.06), (0, 0, -.06), 85), oeil=((.10, -.25, .02), (.03, 0, 0), 85))[view]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_start = .01
cam.location = C[0]; cam.rotation_euler = (Vector(C[1]) - Vector(C[0])).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = C[2]
for p, e, c, z in (((-.55, -.75, .50), 9, (1, .90, .76), .10), ((.7, .35, .35), 9, (.45, .62, 1), .2), ((.6, -.6, -.3), 1.0, (1, .7, .45), .4)):
    l = bpy.data.lights.new("l", "AREA"); l.energy, l.color, l.size = e, c, z; o = bpy.data.objects.new("l", l); o.location = p
    o.rotation_euler = (Vector((0, 0, -.03)) - o.location).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 24, True
s.render.resolution_x, s.render.resolution_y = 720, 800
s.view_settings.view_transform = "AgX"; s.view_settings.exposure = .3
s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
