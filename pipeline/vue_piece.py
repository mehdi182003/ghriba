"""Whole rooms, put back together from the delivered files and lit as in the story.

usage: vue_piece.py <salon|axxam|sous_sol> <picture> --cam=x,y,z --cible=x,y,z [--angle=70] [--torche] [--expo=0] [--res=1280x720] [--spp=32] [--jour] [--sauf=a,b] [--avec=a,b] [--ouvert] [--pose=trappe:1,...] [--plus=lieu/objet,...]
--torche: the player's lamp, held a little below and to the right of the eye. --jour: flat light, to check shapes.
"""
import importlib, sys
from atelier import *

ECRAN = {"salon": True}


def spot(nom, loc, cible, col, watts, angle, rayon, doux=.5):
    l = bpy.data.lights.new(nom, "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = watts, col, math.radians(angle), doux, rayon
    o = bpy.data.objects.new(nom, l); o.location = loc; o.rotation_euler = (Vector(cible) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o


def point(nom, loc, col, watts, rayon):
    l = bpy.data.lights.new(nom, "POINT"); l.energy, l.color, l.shadow_soft_size = watts, col, rayon; o = bpy.data.objects.new(nom, l); o.location = loc; bpy.context.scene.collection.objects.link(o); return o


def neige():
    """Snow on the screen of the television."""
    m = material("ecran"); t = m.node_tree; b = t.nodes["Principled BSDF"]; r = np.random.default_rng(2); g = r.random((240, 320)) ** 1.6; g *= .55 + .45 * np.sin(np.arange(240) / 240 * 9)[:, None] ** 2
    i = bpy.data.images.new("neige", 320, 240); i.pixels = np.dstack([g * .85, g * .95, g, np.ones_like(g)]).astype(np.float32).ravel(); n = t.nodes.new("ShaderNodeTexImage"); n.image = i; n.interpolation = "Closest"; t.links.new(n.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.2


def lumieres(l):
    for q in json.load(open(os.path.join(ROOT, "game/assets/lights.json"))):
        if q["room"] != l:
            continue
        if q["type"] == "spot":
            spot(q["name"], q["pos"], q["target"], q["color"], q["energy"] * (22 if "lune" in q["name"] else 5), q["angle"] * 2, q["radius"])
        else:
            point(q["name"], q["pos"], q["color"], q["energy"] * 9, q["radius"])


def flammes(l, seul=None):
    """Basement: the small oil lamps and the candles are lit, the embers glow."""
    J = carnet(l)
    for k, v in J.items():
        if seul and v["objet"] != seul:
            continue
        x, y, z = v["origine"]
        if k.startswith("lampe_"):
            point(k, (x, y, z + .085), (1, .56, .22), 5.0, .012)
        elif k.startswith("bougie_"):
            point(k, (x, y, z + .075), (1, .60, .26), 1.6, .006)
    if "braises_ogresse" in J and not seul:
        point("braises", (-3.95, 25.35, -10.02), (1, .30, .06), 9.0, .10)


def main():
    noms = [a for a in sys.argv[1:] if not a.startswith("--")]; opt = {a[2:].split("=")[0]: a.split("=")[1] if "=" in a else True for a in sys.argv[1:] if a.startswith("--")}; v3 = lambda k: Vector(tuple(float(x) for x in opt[k].split(",")))
    l, img = noms; importlib.import_module("objets_" + l); preparer(); room("vue"); sauf = str(opt.get("sauf", "")).split(","); pose = dict(q.split(":") for q in str(opt.get("pose", "")).split(",") if q); [charger(l, [k], float(t)) for k, t in pose.items()]; charger(l, [k for k, v in carnet(l).items() if k not in sauf and k not in pose and (v["genre"] != "rechange" or k in str(opt.get("avec", "")).split(","))], "ouvert" in opt); sc = bpy.context.scene; cam, c = v3("cam"), v3("cible"); d = (c - cam).normalized(); s = d.cross(Vector((0, 0, 1))).normalized()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.25, .36, .60, 1); b.inputs[1].default_value = .02 if "jour" not in opt else .15
    if l == "salon":
        neige(); q = make("noir", [(-1.10, 3.8, -.1), (-1.10, 5.1, -.1), (-1.10, 5.1, 2.3), (-1.10, 3.8, 2.3)], [(0, 1, 2, 3)], "noir")
        oc_ = os.path.join(MODELES, "couloir/encadrement_salon.glb"); a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=oc_)
        for o in [x for x in bpy.data.objects if x not in a and x.type == "MESH"]:
            for i, m in enumerate(o.data.materials):
                k = m.name.lstrip("_").split(".")[0]; m.name = "_" + k; o.data.materials[i] = material(k)
    for q in [q for q in str(opt.get("plus", "")).split(",") if q]:                 # props of a neighbouring place
        l2, ob = q.split("/"); importlib.import_module("objets_" + l2); charger(l2, [k for k, v in carnet(l2).items() if v["objet"] == ob], True)
        if l2 == "sous_sol":
            flammes(l2, ob)
    lumieres(l)
    if l == "sous_sol":
        flammes(l)
    if "jour" in opt:
        point("jour", cam + Vector((0, 0, .5)), (1, .95, .88), 160, .5); point("jour2", (cam + c) / 2 + Vector((0, 0, .6)), (1, .95, .88), 60, .5)
    if "torche" in opt:
        spot("torche", cam + s * .16 - Vector((0, 0, .18)), c, (1, .80, .55), 620, 50, .02, .9); spot("halo", cam + s * .16 - Vector((0, 0, .18)), c, (1, .80, .55), 60, 95, .02, 1)
    cd = bpy.data.cameras.new("c"); cd.clip_start = .02; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.camera = co; cd.sensor_fit = "HORIZONTAL"; cd.angle = math.radians(float(opt.get("angle", 72)))
    rendre(img, tuple(int(x) for x in opt.get("res", "1280x720").split("x")), int(opt.get("spp", 32)), float(opt.get("expo", .3)))


if __name__ == "__main__":
    main()
