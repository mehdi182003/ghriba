"""preview_teryel.py out.png view(face|corps|main|profil) [action] [frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from preview import add_light
out, view = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath="build/teryel.blend")
a = bpy.data.objects["squelette"]; s = bpy.context.scene
for t in a.animation_data.nla_tracks:
    t.mute = t.name != (sys.argv[3] if len(sys.argv) > 3 else "repos")            # rest pose by default: the preview hair does not follow
s.frame_set(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
if os.environ.get("NOHAIR"):
    bpy.data.objects["cheveux"].hide_render = True
C = dict(face=((.10, -.95, 1.80), (0, -.16, 1.79), 50), corps=((.9, -4.2, 1.35), (0, 0, 1.0), 72), main=((.85, -.95, .85), (.32, -.12, .66), 50), profil=((4.0, -1.6, 1.4), (0, 0, .98), 58), dos=((-1.6, 3.9, 1.5), (0, 0, .98), 58))[view]
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam
cam.location = C[0]; cam.rotation_euler = (Vector(C[1]) - Vector(C[0])).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = C[2]
add_light(dict(name="k", type="point", pos=(-1.3, -1.5, 2.3), color=(1, .9, .75), energy=1.6, radius=.06))
add_light(dict(name="r", type="point", pos=(1.3, .9, 2.0), color=(.5, .65, 1), energy=1.5, radius=.1))
s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 24, True
s.cycles.transparent_max_bounces = 24
s.render.resolution_x, s.render.resolution_y = (int(k) for k in os.environ.get("RES", "640x720").split("x"))
s.view_settings.view_transform = "AgX"; s.view_settings.exposure = 2.2
s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
