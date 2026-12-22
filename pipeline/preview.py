"""Quick Cycles look at the level: preview.py out.png px py pz tx ty tz [lens] [flash]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lights import LIGHTS, W


def add_light(l, energy=None, white=False):
    d = bpy.data.lights.new(l["name"], "SPOT" if l["type"] == "spot" else "POINT")
    d.energy = W * (energy if energy is not None else l["energy"])
    d.color = (1, 1, 1) if white else l["color"]
    d.shadow_soft_size = l["radius"]
    o = bpy.data.objects.new(l["name"], d)
    bpy.context.scene.collection.objects.link(o)
    o.location = l["pos"]
    if l["type"] == "spot":
        d.spot_size, d.spot_blend = math.radians(2 * l["angle"]), .25
        o.rotation_euler = (Vector(l["target"]) - Vector(l["pos"])).to_track_quat("-Z", "Y").to_euler()
    return o


if __name__ == "__main__":
    a = sys.argv
    bpy.ops.wm.open_mainfile(filepath="build/level.blend")
    for n in ("porte_ancienne", "cle", "bracelets", "lettre"):
        bpy.data.objects[n].hide_render = n != "porte_ancienne"
    p = bpy.data.objects["porte_ancienne"]; p.location = (-.48, 11.16, .06); p.rotation_euler.z = math.radians(float(os.environ.get("DOOR", 0)))
    for l in LIGHTS:
        add_light(l)
    c = [float(x) for x in a[2:8]]
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s = bpy.context.scene; s.collection.objects.link(cam)
    cam.location = c[:3]; cam.rotation_euler = (Vector(c[3:]) - Vector(c[:3])).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = float(a[8]) if len(a) > 8 else 20
    if len(a) > 9:
        add_light(dict(name="f", type="spot", pos=(c[0] + .1, c[1], c[2] - .1), target=c[3:], color=(1, .95, .85), energy=float(a[9]), radius=.02, angle=28))
    s.camera = cam; s.render.engine = "CYCLES"; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.render.resolution_x, s.render.resolution_y = 960, 540
    s.view_settings.view_transform = "AgX"; s.view_settings.exposure = float(os.environ.get("EXP", 1.5))
    s.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
