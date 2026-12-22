"""Hair strands as Alembic curves, for the Unreal groom importer. Everything else goes through the .glb files."""
import os, sys
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = np.load(os.path.join(ROOT, "build/cheveux.npz")); p, w = d["p"], d["w"]
    h = bpy.data.hair_curves.new("cheveux"); h.add_curves([p.shape[1]] * p.shape[0]); h.points.foreach_set("position", p.ravel())
    h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", w.ravel() * .5)
    o = bpy.data.objects.new("cheveux", h); bpy.context.scene.collection.objects.link(o)
    out = os.path.join(ROOT, "unreal/teryel_cheveux.abc")
    # Unreal works in centimetres
    bpy.ops.wm.alembic_export(filepath=out, start=1, end=1, global_scale=100.0)
    # read it back: a file that opens empty is worse than none
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.alembic_import(filepath=out)
    for o in bpy.context.scene.objects:
        if o.type in ("CURVES", "CURVE"):
            c = o.data; n = len(c.curves) if o.type == "CURVES" else len(c.splines)
            q = np.empty(len(c.points) * 3, np.float32) if o.type == "CURVES" else None
            if q is not None:
                c.points.foreach_get("position", q); q = q.reshape(-1, 3)
                r = c.attributes.get("radius"); rv = np.empty(len(q), np.float32); r and r.data.foreach_get("value", rv)
                print("relu", o.type, n, "brins", len(q), "points", q.min(0), q.max(0), "rayon", rv.min() if r else None, rv.max() if r else None, "echelle", o.matrix_world.to_scale())
            else:
                print("relu", o.type, n, "brins")
    print("abc", os.path.getsize(out) // 1024, "Ko")


main()
