"""Blender files -> GLB for Godot (geometry, UVs, skin, clips; materials are matched by name in the engine)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lights import LIGHTS
OUT = "game/assets/models/"


def bare():
    for m in bpy.data.materials:
        m.node_tree.nodes.clear()
        b, o = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
        m.node_tree.links.new(b.outputs[0], o.inputs[0])


def glb(name, objs, **k):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT + name + ".glb", use_selection=True, export_image_format="NONE", export_apply=False, export_yup=True,
                              export_vertex_color="NAME", export_vertex_color_name="Col", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, **k)
    print("glb", name, os.path.getsize(OUT + name + ".glb") // 1024, "KB")


what = sys.argv[1:] or ["level", "teryel"]
if "level" in what:
    bpy.ops.wm.open_mainfile(filepath="build/level.blend"); bare()
    for r in ("couloir", "salon", "axxam"):
        glb(r, [bpy.data.objects["s_" + r]], export_animations=False)
    for n in ("porte_ancienne", "cle", "bracelets", "lettre", "sel"):
        glb(n, [bpy.data.objects[n]], export_animations=False)
if "teryel" in what:
    bpy.ops.wm.open_mainfile(filepath="build/teryel.blend"); bare()
    for o in bpy.data.objects:                       # join by body so the engine gets one skin
        o.hide_set(False)
    glb("teryel", [o for o in bpy.data.objects if o.type in ("MESH", "ARMATURE")], export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_skins=True, export_def_bones=False)
json.dump(LIGHTS, open("game/assets/lights.json", "w"), indent=1)
