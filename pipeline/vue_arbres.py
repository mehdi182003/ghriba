"""The trees of arbres/ side by side: near model on the left, light one on the right, a 1.75 m post between them.

usage: vue_arbres.py <tree> [...] [--res=1000x750] [--spp=24] [--jour]        writes media/objets/<tree>.png (SORTIE= to change)
"""
import sys
from atelier import *

if __name__ == "__main__":
    opt = dict((a[2:].split("=") + ["1"])[:2] for a in sys.argv[1:] if a.startswith("--")); res = tuple(int(v) for v in opt.get("res", "1000x750").split("x"))
    for n in [a for a in sys.argv[1:] if not a.startswith("--")]:
        preparer(); sc = bpy.context.scene; room("decor"); A = charger("arbres", [k for k in (n, n + "_feuilles") if k in carnet("arbres")]); B = charger("arbres", (n + "_leger",)); C = np.concatenate([np.array([v.co for v in o.data.vertices])[::5] for o in A]); R_ = max(np.abs(C[:, 0]).max(), np.abs(C[:, 1]).max()); H = C[:, 2].max(); e = R_ * 1.02
        for o in A:
            o.data.transform(Tr(-e, 0, 0))
        for o in B:
            o.data.transform(Tr(e, 0, 0))
        g = make("sol", [(-90, -40, 0), (90, -40, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], "versant"); boxuv(g); make("repere", [(x, y - R_ * .3, z) for z in (0, 1.75) for x, y in ((-.2, -.05), (.2, -.05), (.2, .05), (-.2, .05))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "bois_gris")
        l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = (3.4, (1, .96, .9), .05) if "jour" in opt else (3.2, (.72, .82, 1), math.radians(.6)); o = bpy.data.objects.new("lune", l); o.rotation_euler = Vector((-.62, .52, -.58)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.35, .45, .60, 1) if "jour" in opt else (.10, .12, .16, 1); b.inputs[1].default_value = .8 if "jour" in opt else .35
        cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); d = max((e + R_) / math.tan(math.radians(25)), H * 1.25 / math.tan(math.radians(25 * res[1] / res[0]))) * .92; co.location = (0, -d, 1.65); co.rotation_euler = (Vector((0, 0, H * .48)) - co.location).to_track_quat("-Z", "Y").to_euler(); cd.angle = math.radians(50); sc.camera = co; rendre(n, res, int(opt.get("spp", 24)), .9 if "jour" not in opt else 1.0)
