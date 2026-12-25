"""Whole rooms, put back together from the delivered files and lit as in the story.

usage: vue_piece.py <salon|axxam|sous_sol|cuisine|cour|chambre|salle_eau|facade|moulin|source|foret|ecole> <picture> --cam=x,y,z --cible=x,y,z [--angle=70] [--torche] [--expo=0] [--res=1280x720] [--spp=32] [--jour] [--sauf=a,b] [--avec=a,b] [--ouvert] [--pose=trappe:1,...] [--plus=lieu/objet,...]
--torche: the player's lamp, held a little below and to the right of the eye. --jour: flat light, to check shapes.
"""
import importlib, sys
from atelier import *
from semis import montrer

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


LUNE = Vector((-4.45, 1.27, -3.38)).normalized()               # the moon of the corridor window: the same for the kitchen and the courtyard


def cuisine(opt):
    """The glow of the courtyard through the window and the pierced blocks; the neon tube when the power is back (--courant); lamp and burner (--lampe)."""
    for nom, watts, large, ou, vers in (("ciel", 9, 1.6, (3.45, 4.7, 2.3), (3.3, 2.6, 1.0)), ("ciel_claustra", 5, .5, (4.255, 4.25, 2.75), (4.0, 2.4, 1.2))):
        l = bpy.data.lights.new(nom, "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = watts, (.45, .60, 1), "RECTANGLE", large, large; o = bpy.data.objects.new(nom, l); o.location = ou; o.rotation_euler = (Vector(vers) - Vector(ou)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_transmission = o.visible_glossy = False; bpy.context.scene.collection.objects.link(o)
    if "courant" in opt:
        l = bpy.data.lights.new("neon", "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = 80, (.90, 1, .92), "RECTANGLE", 1.10, .05; o = bpy.data.objects.new("neon", l); o.location = (2.90, 1.80, 2.735); o.visible_camera = False; bpy.context.scene.collection.objects.link(o)
    J = carnet("cuisine")
    if "lampe" in opt and "lampe_petrole" in J:
        x, y, z = J["lampe_petrole"]["origine"]; point("lampe", (x, y, z + .090), (1, .58, .24), 30, .010)


def du_couloir(nom):
    """A prop of the corridor, already in the frame of the house."""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MODELES, "couloir", nom + ".glb"))
    for o in [x for x in bpy.data.objects if x not in a and x.type == "MESH"]:
        for i, m in enumerate(o.data.materials):
            k = m.name.lstrip("_").split(".")[0]; m.name = "_" + k; o.data.materials[i] = material(k)


def coques_voisines():
    """What stands behind the openings of the courtyard: the dark shells of the kitchen and of the washroom, with their windows and doors."""
    for l, obj in (("cuisine", ("cuisine_mur_couloir", "cuisine_mur_cour", "cuisine_mur_droit", "cuisine_mur_rue", "cuisine_plafond", "cuisine_sol", "fenetre_cuisine", "claustra", "porte_cour")), ("salle_eau", ("eau_mur_baignoire", "eau_mur_cuisine", "eau_mur_fenetre", "eau_mur_porte", "eau_plafond", "eau_sol"))):
        importlib.import_module("objets_" + {"salle_eau": "bain"}.get(l, l)); charger(l, [k for k, v in carnet(l).items() if v["objet"] in obj and v["genre"] != "rechange"])


def cour(opt):
    """Moon over the east wall, a dark blue sky; the lamp over the kitchen door when the power is back (--courant)."""
    du_couloir("fenetre")
    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = 1.5, (.58, .72, 1), math.radians(.6); o = bpy.data.objects.new("lune", l); o.rotation_euler = LUNE.to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    w = bpy.context.scene.world.node_tree; b = w.nodes["Background"]; g, m, x, c = (w.nodes.new("ShaderNode" + k) for k in ("TexGradient", "Mapping", "TexCoord", "ValToRGB")); w.links.new(x.outputs["Generated"], m.inputs[0]); m.inputs["Rotation"].default_value = (0, math.pi / 2, 0); w.links.new(m.outputs[0], g.inputs[0]); w.links.new(g.outputs[0], c.inputs[0]); w.links.new(c.outputs[0], b.inputs[0]); e = c.color_ramp.elements; e[0].color, e[1].color = (.16, .24, .42, 1), (.05, .09, .22, 1); e[1].position = .7; b.inputs[1].default_value = .16
    J = carnet("dehors"); charger("dehors", [k for k in J if k not in opt.get("sauf", "").split(",")]); montrer("dehors")
    if "courant" in opt:
        point("applique", (1.95, 3.985, 2.42), (1, .72, .38), 120, .045)


def facade(opt):
    """The lane by night: the moon of the courtyard grazing the front, the snow on the ridge, five windows across the valley; the street lamp when the power is back (--courant)."""
    du_couloir("porte_entree"); importlib.import_module("objets_cour"); J = carnet("cour"); charger("cour", [k for k in ("toit_terrasse", "cour_mur_est", "portail_g", "portail_d", "gonds_portail", "toit_tuiles", "cour_mur_axxam", "figuier", "figuier_rameaux", "figuier_feuilles") if k in J]); cour({}); sc = bpy.context.scene; sc.world.node_tree.nodes["Background"].inputs[1].default_value = .30
    for l in bpy.data.lights:
        if l.name.startswith("lune"):
            l.energy = .45 if "courant" in opt else 1.2
    def luit(m, f):
        t = m.node_tree; e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, .62, .25, 1); e.inputs[1].default_value = f; t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    for m in bpy.data.materials:
        k = m.name.lstrip("_").split(".")[0]
        if k == "ampoule":
            luit(m, 5)
        if k == "ampoule_poudree" and "courant" in opt:
            luit(m, 60)
    if "courant" in opt:
        f = carnet("facade")["lampadaire_ampoule"]["origine"]; spot("lampadaire", Vector(f) - Vector((0, 0, .12)), Vector(f) - Vector((0, 0, 5)), (1, .70, .36), 900, 150, .05, .6)


def chambre(opt):
    """Moon low in the west, as in the living room: bars of light through the shutters, across the bed and the wardrobe; the opaline lamp when the power is back (--courant)."""
    c = Vector((-5.35, 9.83, 1.60)); d = Vector((4.25, 1.3, -3.65)).normalized(); spot("lune", c - d * 7, c, (.55, .70, 1), 16000, 14, .05); l = bpy.data.lights.new("ciel", "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = 7, (.45, .60, 1), "RECTANGLE", 1.4, 1.4
    o = bpy.data.objects.new("ciel", l); o.location = (-5.95, 9.83, 1.7); o.rotation_euler = Vector((1, 0, -.15)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_transmission = o.visible_glossy = False; bpy.context.scene.collection.objects.link(o)
    if "courant" in opt:
        point("plafonnier", (-3.25, 9.325, 2.20), (1, .72, .40), 42, .03)


def salle_eau(opt):
    """The moon through the glass louvres, behind the curtain; the bulkhead lamp when the power is back (--courant); the fire of the heater (--feu)."""
    c = Vector((7.10, 2.06, 2.03)); spot("lune", c - LUNE * 7, c, (.55, .70, 1), 15000, 9, .05); l = bpy.data.lights.new("ciel", "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = 5, (.45, .60, 1), "RECTANGLE", .7, .6; o = bpy.data.objects.new("ciel", l); o.location = (7.45, 2.06, 2.1); o.rotation_euler = Vector((-1, 0, -.15)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_transmission = o.visible_glossy = False; bpy.context.scene.collection.objects.link(o)
    if "courant" in opt:
        point("hublot", (5.95, 3.46, 2.345), (1, .74, .44), 26, .05)
    if "feu" in opt:
        point("feu", (5.02, 1.82, .22), (1, .42, .12), 6, .04)


LUNE_M = Vector((-3.16, .79, -2.80)).normalized()             # moon of the mill: through the hole of the roof, onto the runner stone


def moulin(opt):
    """The moon falls through the roof onto the stone; a little of the sky comes in with it. --bougies: Settut's candle ends are lit. --feu: the hearth."""
    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = float(opt.get("lune", 3.0)), (.58, .72, 1), math.radians(.6); o = bpy.data.objects.new("lune", l); o.rotation_euler = LUNE_M.to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    if "dehors" in opt:
        montrer("moulin"); a = set(bpy.data.objects); charger("dehors", [k for k in ("ciel_nuit", "fond_montagnes") if k in carnet("dehors")])
        for o in set(bpy.data.objects) - a:
            o.location = Vector((4.5, -6, -1.0))
    if "bougies" in opt:
        for y, z in ((4.88, .275), (5.08, .249)):
            point("bougie", (.934, y, z), (1, .60, .26), 1.6, .006)
    if "feu" in opt:
        point("feu", (8.98, 5.18, .20), (1, .36, .08), 14, .08)


LUNE_S = Vector((2.05, 3.60, -2.50)).normalized()              # moon of the spring: over the left shoulder of whoever comes down, through the left arch


def source(opt):
    """The moon on the front of the fountain and on the paving; under the vault, only what the water sends back. --lampes=1,2,..: lamps lit on those places. --dehors: sky and mountains."""
    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = float(opt.get("lune", 1.6)), (.58, .72, 1), math.radians(.6); o = bpy.data.objects.new("lune", l); o.rotation_euler = LUNE_S.to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    if "dehors" in opt:
        a = set(bpy.data.objects); charger("dehors", [k for k in ("ciel_nuit", "fond_montagnes") if k in carnet("dehors")])
        for o in set(bpy.data.objects) - a:
            o.visible_shadow = False; o.location = Vector((4.5, -6, -1.0)); o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, math.radians(float(opt.get("horizon", 40)))) if o.parent is None else o.rotation_euler
    montrer("source"); J = carnet("source")
    for k in [k for k in str(opt.get("lampes", "")).split(",") if k]:
        p = J["place_lampe_" + k]["origine"]; q = Vector((p[0], p[1], p[2] + .055)); point("lampe_" + k, q, (1, .58, .24), 20, .008); f = make("flamme", *flamme(q), "noir"); f.data.materials.clear(); m = bpy.data.materials.get("_flamme_vive") or bpy.data.materials.new("_flamme_vive"); m.use_nodes = True; t = m.node_tree; e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, .52, .16, 1); e.inputs[1].default_value = 26; t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); f.data.materials.append(m)


def brume(opt):
    """Mist laid over the picture by distance (--brume=metres)."""
    sc = bpy.context.scene; sc.world.mist_settings.start, sc.world.mist_settings.depth, sc.world.mist_settings.falloff = 3, float(opt["brume"]), "LINEAR"; bpy.context.view_layer.use_pass_mist = True; g = bpy.data.node_groups.new("brume", "CompositorNodeTree"); sc.compositing_node_group = g; g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); a, m, s, p = (g.nodes.new(k) for k in ("CompositorNodeRLayers", "ShaderNodeMix", "NodeGroupOutput", "ShaderNodeMath")); m.data_type = "RGBA"
    p.operation = "POWER"; p.inputs[1].default_value = .75; g.links.new(a.outputs["Mist"], p.inputs[0]); g.links.new(p.outputs[0], m.inputs[0]); g.links.new(a.outputs["Image"], m.inputs[6]); m.inputs[7].default_value = (.030, .042, .066, 1); g.links.new(m.outputs[2], s.inputs[0])


LUNE_F = Vector((-.46, .62, -.63)).normalized()                 # moon of the wood: behind the player's right shoulder when he reaches the clearing


def foret(opt):
    """A misty night under the oaks, the moon through the bare part of the crowns. --brume=metres: how far one sees."""
    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = float(opt.get("lune", 1.8)), (.58, .72, 1), math.radians(.8); o = bpy.data.objects.new("lune", l); o.rotation_euler = LUNE_F.to_track_quat("-Z", "Y").to_euler(); sc = bpy.context.scene; sc.collection.objects.link(o); montrer("foret"); sc.world.node_tree.nodes["Background"].inputs[1].default_value = float(opt.get("ciel", .10))
    J = carnet("foret")
    for k, v in J.items():
        if k.startswith("lampe_porte") and "lampes" in opt:
            x, y, z = v["origine"]; point(k, (x, y, z + .085), (1, .56, .22), 5.0, .012)
    if "brume" in opt:                                                          # mist laid over the picture by distance: no noise, unlike a real volume
        brume(opt)


LUNE_E = Vector((-.25, .35, -.90)).normalized()                 # moon of the school: high over the yard, through the missing sheet onto the hopscotch; the classroom only gets the sky


def ecole(opt):
    """Moon on the front and on the yard; in the classroom, the grey of the sky in the windows over the ravine."""
    l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = float(opt.get("lune", 1.4)), (.58, .72, 1), math.radians(.6); o = bpy.data.objects.new("lune", l); o.rotation_euler = LUNE_E.to_track_quat("-Z", "Y").to_euler(); sc = bpy.context.scene; sc.collection.objects.link(o); montrer("ecole"); sc.world.node_tree.nodes["Background"].inputs[1].default_value = float(opt.get("ciel", .09))
    if "brume" in opt:
        brume(opt)


def flamme(q):
    """Small tear of light, seen in the water as well."""
    P = [(0, -.012), (.0035, -.008), (.0046, -.001), (.0036, .008), (.0018, .016), (0, .024)]; n = 8; V = [(q.x + r * math.cos(2 * math.pi * i / n), q.y + r * math.sin(2 * math.pi * i / n), q.z + z) for r, z in P for i in range(n)]; return V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]


def main():
    noms = [a for a in sys.argv[1:] if not a.startswith("--")]; opt = {a[2:].split("=")[0]: a.split("=")[1] if "=" in a else True for a in sys.argv[1:] if a.startswith("--")}; v3 = lambda k: Vector(tuple(float(x) for x in opt[k].split(",")))
    l, img = noms; importlib.import_module("objets_" + {"salle_eau": "bain", "facade": "rue", "moulin": "olives", "source": "tala", "foret": "sentier"}.get(l, l)); preparer(); room("vue"); sauf = str(opt.get("sauf", "")).split(","); pose = dict(q.split(":") for q in str(opt.get("pose", "")).split(",") if q); [charger(l, [k], float(t)) for k, t in pose.items()]; charger(l, [k for k, v in carnet(l).items() if k not in sauf and k not in pose and (v["genre"] != "rechange" or k in str(opt.get("avec", "")).split(","))], "ouvert" in opt); sc = bpy.context.scene; cam, c = v3("cam"), v3("cible"); d = (c - cam).normalized(); s = d.cross(Vector((0, 0, 1))).normalized()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.25, .36, .60, 1); b.inputs[1].default_value = .02 if "jour" not in opt else .15
    if l == "salon":
        neige(); q = make("noir", [(-1.10, 3.8, -.1), (-1.10, 5.1, -.1), (-1.10, 5.1, 2.3), (-1.10, 3.8, 2.3)], [(0, 1, 2, 3)], "noir")
        du_couloir("encadrement_salon")
    for q in [q for q in str(opt.get("plus", "")).split(",") if q]:                 # props of a neighbouring place
        l2, ob = q.split("/"); importlib.import_module("objets_" + l2); charger(l2, [k for k, v in carnet(l2).items() if v["objet"] == ob], True)
        if l2 == "sous_sol":
            flammes(l2, ob)
    lumieres(l)
    if l == "sous_sol":
        flammes(l)
    if l == "cuisine":
        cuisine(opt)
    if l == "cour":
        coques_voisines(); cour(opt)
    if l == "chambre":
        chambre(opt)
    if l == "salle_eau":
        salle_eau(opt)
    if l == "facade":
        facade(opt)
    if l == "moulin":
        moulin(opt)
    if l == "source":
        source(opt)
    if l == "foret":
        foret(opt)
    if l == "ecole":
        ecole(opt)
    if "jour" in opt:
        point("jour", cam + Vector((0, 0, .5)), (1, .95, .88), 160, .5); point("jour2", (cam + c) / 2 + Vector((0, 0, .6)), (1, .95, .88), 60, .5)
    if "torche" in opt:
        spot("torche", cam + s * .16 - Vector((0, 0, .18)), c, (1, .80, .55), 620, 50, .02, .9); spot("halo", cam + s * .16 - Vector((0, 0, .18)), c, (1, .80, .55), 60, 95, .02, 1)
    cd = bpy.data.cameras.new("c"); cd.clip_start = .02; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.camera = co; cd.sensor_fit = "HORIZONTAL"; cd.angle = math.radians(float(opt.get("angle", 72)))
    rendre(img, tuple(int(x) for x in opt.get("res", "1280x720").split("x")), int(opt.get("spp", 32)), float(opt.get("expo", .3)))


if __name__ == "__main__":
    main()
