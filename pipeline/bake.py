"""Bakes the indirect light of one light group in one room: bake.py <room> <group> [res] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from lights import LIGHTS
from preview import add_light

rm, group = sys.argv[1], int(sys.argv[2])
res, spp = int(sys.argv[3]) if len(sys.argv) > 3 else 1024, int(sys.argv[4]) if len(sys.argv) > 4 else 64
NEAR = dict(couloir=("couloir", "salon"), salon=("salon", "couloir"), axxam=("axxam",))
bpy.ops.wm.open_mainfile(filepath="build/level.blend")
sc = bpy.context.scene
o = bpy.data.objects["s_" + rm]
for q in list(bpy.data.objects):                     # neighbours stay: they block and bounce light
    if q.type == "MESH" and q.name in ("cle", "bracelets", "lettre", "sel") or (rm == "axxam") != (q.name in ("s_axxam", "porte_ancienne")) and q.name != "porte_ancienne":
        bpy.data.objects.remove(q)
p = bpy.data.objects["porte_ancienne"]; p.location = (-.48, 11.16, .06)
n = sum(add_light(l) is not None for l in LIGHTS if l["group"] == group and l["room"] in NEAR[rm])
for l in bpy.data.lights:
    l.color = (1, 1, 1)
img = bpy.data.images.new("lm", res, res, float_buffer=True)
for m in o.data.materials:
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
    m.node_tree.nodes.active = t
o.data.uv_layers.active = o.data.uv_layers["LM"]
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
sc.render.engine, sc.cycles.samples, sc.cycles.max_bounces, sc.cycles.diffuse_bounces = "CYCLES", spp, 6, 6
sc.cycles.use_adaptive_sampling = False
sc.cycles.sample_clamp_indirect = 4
sc.render.bake.margin = 6
sc.render.bake.use_pass_direct, sc.render.bake.use_pass_indirect, sc.render.bake.use_pass_color = False, True, False
bpy.ops.object.bake(type="DIFFUSE")
a = np.empty(res * res * 4, np.float32); img.pixels.foreach_get(a)
np.save("build/lm_%s_%d.npy" % (rm, group), a.reshape(res, res, 4)[::-1, :, :3])
print("baked", rm, group, n, "lights, mean", a.reshape(-1, 4)[:, :3].mean(0))
