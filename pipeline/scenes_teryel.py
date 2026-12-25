"""The strong scenes, seen through the eyes of the player: Teryel (teryel_v3) in the finished rooms, with her simulated dress and hair, and the sounds.

usage: scenes_teryel.py <scene> image t0,t1,.. [--res=960x540] [--spp=24]          media/scenes/<scene>_<n>.png
       scenes_teryel.py <scene> video [--ips=12] [--res=640x360] [--spp=10] [--part=0/2]   frames in build/scenes/<scene>/, then `montage`
       scenes_teryel.py <scene> montage                                            media/scenes/<scene>.mp4, with its sound
With TERYEL=4 in the environment, the fourth version. Scenes: porte, passage, recule, effondre, plafond, dessous, jaillit.
"""
import sys, os, math, subprocess, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vue_piece import *
import teryel_v3
if os.environ.get("TERYEL") == "4":
    import teryel_v4, carrure                                                    # the fourth one, brought to her true size in the scene
from teryel_v3 import Clip, Marionnette, BLEND3, IPS

SORTIES = os.path.join(ROOT, "media/scenes"); A = np.array
def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- places
def fond(col, f):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = f


def nappe_lumiere(nom, loc, vers, col, watts, sx, sy):
    l = bpy.data.lights.new(nom, "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = watts, col, "RECTANGLE", sx, sy; o = bpy.data.objects.new(nom, l); o.location = loc; o.rotation_euler = (Vector(vers) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_glossy = False; bpy.context.scene.collection.objects.link(o); return o


def couloir(porte=1.35, placard=(0, 0), sauf=(), ciel=5):
    """Shell of the mock-up, the 23 props redone, the slatted cupboard. porte: how far the old door is open (radians)."""
    import objets_cachettes
    a = set(bpy.data.objects); objets_cachettes.importer("couloir.glb", lambda c: True)
    for o in [o for o in bpy.data.objects if o not in a and o.type == "MESH"]:
        noms = [m.name.lstrip("_").split(".")[0] for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data); garde = lambda f: noms[f.material_index] in ("carreaux", "enduit", "mur_c", "peinture", "chaux") or noms[f.material_index] == "bois_vieux" and f.calc_center_median().z < .11 and abs(f.calc_center_median().x) > .91; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not garde(f)], context="FACES"); bm.to_mesh(o.data); bm.free()
    for f in sorted(os.listdir(os.path.join(MODELES, "couloir"))):
        n = f[:-4]
        if f.endswith(".glb") and n not in sauf:
            b = set(bpy.data.objects); du_couloir(n)
            if n == "porte_ancienne":
                for o in [o for o in bpy.data.objects if o not in b and o.type == "MESH"]:
                    o.data.transform(Matrix.Translation((-.48, 11.16, .06)) @ Matrix.Rotation(porte, 4, "Z") @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
    objets_cachettes.charger("cachettes", ["placard_lattes", "placard_crochet"]); objets_cachettes.charger("cachettes", ["placard_porte_g"], placard[0]); objets_cachettes.charger("cachettes", ["placard_porte_d"], placard[1])
    q = make("noir_axxam", [(-1.6, 13.2, -.1), (1.6, 13.2, -.1), (1.6, 13.2, 2.9), (-1.6, 13.2, 2.9)], [(0, 1, 2, 3)], "noir"); q = make("noir_salon", [(-1.30, 3.8, -.1), (-1.30, 5.1, -.1), (-1.30, 5.1, 2.3), (-1.30, 3.8, 2.3)], [(0, 1, 2, 3)], "noir")
    fond((.10, .16, .30), .012); spot("lune", (5.4, 5.35, 5.0), (.95, 6.62, 1.62), (.52, .68, 1), 2600, 26, .06); nappe_lumiere("ciel", (1.5, 6.7, 1.75), (0, 6.7, 1.1), (.45, .60, 1), ciel, 1.0, 1.1)


def chambre_():
    import objets_chambre
    charger("chambre", [k for k, v in carnet("chambre").items() if v["genre"] != "rechange"]); fond((.25, .36, .60), .02); lumieres("chambre"); chambre({})


# ---------------------------------------------------------------- scenes: place, movement, where she stands, camera (t, her head) -> (eye, target), field, exposure
class Scene:
    clip, yaw, pos, angle, expo, f, foyer = "", 0.0, (0, 0, 0), 74, 1.2, 0, None
    def decor(s):
        couloir()
    def camera(s, t, D):
        return (0, 0, 1.6), (0, 5, 1.4)
    def chaque(s, t, M):
        pass
    son = ()


class Passage(Scene):
    """You are in the cupboard."""
    clip, pos, angle, expo, f = "passe_cachette", (.425 - .55, 9.35, 0), 82, 1.9, 2.8
    def decor(s):
        couloir(1.5, ciel=9); spot("foyer", (-.10, 12.7, .55), (-.05, 9.0, 1.2), (1, .50, .17), 420, 80, .10, .8); nappe_lumiere("reste", (-.90, 7.0, 2.6), (.2, 7.8, 1.2), (.55, .68, 1), 2.2, .5, .5); spot("dedans", (.655, 7.890, 1.545), (.33, 7.834, 1.480), (.62, .74, 1), .36, 13, .008, 1); nappe_lumiere("plafond_placard", (.72, 7.86, 1.74), (.44, 7.86, .9), (.50, .65, 1), .032, .3, .8)
    def camera(s, t, D):
        """Leaning towards the gap while the corridor is empty, then shrinking back."""
        r = .0045 * math.sin(t * 1.55) + .0022 * math.sin(t * 9.5) * ss(t, 5.5, 7.5); h = D["tete"]; peur = ss(t, 4.6, 6.6) * (1 - ss(t, 10.4, 12.0)); saute = math.exp(-((t - 9.70) / .16) ** 2); o = A((.560 + .085 * peur + .02 * saute, 7.862 + .010 * math.sin(t * .8) + .052 * peur, 1.500 + r - .03 * peur)); k = ss(t, .8, 4.5) * (1 - ss(t, 11.2, 12.6)); c = A((-.95, 7.93, 1.42)) * (1 - k) + (h + A((0, 0, .015))) * k; m = .62 * abs(c[0] - o[0]); c[1] = np.clip(c[1], o[1] - m, o[1] + m); return o, c
    foyer = staticmethod(lambda t, D, o: float(np.linalg.norm(D["tete"] - o)))
    def chaque(s, t, M):                                                       # what little light the cupboard gives back, on the eye only
        bpy.data.lights["dedans"].energy = .36 * ss(t, 6.6, 7.6) * (1 - ss(t, 9.4, 9.7)) + 1e-6
    son = (("presence_boucle", 0, .20, 0, 0, None), ("cachette_boucle", 0, .40, 0, 0, None), ("maison_craque_4", .3, .3, .6, .6, 3000), ("souffle_2", 4.4, .30, .3, .2, 4500), ("renifle_2", 7.6, .62, 0, .1, 8000), ("os_craque_4", 6.15, .40, 0, .2, 6000), ("maison_craque_6", 9.45, .55, -.8, .6, 4000), ("os_craque_2", 9.62, .55, 0, .1, 8000), ("rale_1", 10.4, .28, -.4, .4, 3500))
    pas = (.2, 5.2, 10.3, 13.0)


class Recule(Scene):
    """She goes back into the dark without turning her back to you."""
    clip, pos, angle, expo = "recule_noir", (-.10, 6.35, 0), 60, .75
    def decor(s):
        couloir(.05, ciel=2.2, sauf=("chaise",))
    def camera(s, t, D):
        return A((.10 + .01 * math.sin(t * 1.1), 3.55, 1.60 + .008 * math.sin(t * 1.7))), A((-.08, 7.2, 1.30))
    torche = 150
    son = (("presence_boucle", 0, .30, 0, 0, None), ("rale_3", .4, .5, 0, .4, 5000), ("etoffe_2", 1.2, .25, 0, .5, 4000), ("os_craque_3", 2.3, .5, .1, .5, 6000), ("disparait", 2.9, .55, 0, 0, None))
    pas = (.5, 4.4, 9, 9)


class Effondre(Scene):
    """The dress falls with nobody in it."""
    clip, pos, angle, expo = "s_effondre", (-.08, 5.75, 0), 60, .75
    def decor(s):
        couloir(.05, ciel=2.2, sauf=("chaise",))
    def camera(s, t, D):
        return A((.10, 3.55, 1.60 + .006 * math.sin(t * 1.7))), A((-.05, 6.0, 1.12 - .25 * ss(t, .6, 1.6)))
    torche = 150
    def chaque(s, t, M):
        for o, *_ in M.pieces:
            o.hide_render = t >= .42 and o.name.split(".")[0].split("_f")[0] not in ("robe", "fouta", "ceinture", "collier")
        M.cheveux.hide_render = t >= .42
    son = (("presence_boucle", 0, .30, 0, 0, None), ("s_effondre", -.12, .95, 0, .3, None))
    pas = (9, 9, 9, 9)


class Plafond(Scene):
    """The hair first."""
    clip, pos, angle, expo, yaw = "descend_plafond", (0, 5.55, 0), 66, .75, 0
    def decor(s):
        couloir(.05, ciel=2.2, sauf=("chaise",))
    def camera(s, t, D):
        """Something creaks overhead; the torch climbs, finds the hair, then the face comes down to yours."""
        if not hasattr(s, "v"):
            s.v = A((0, 6.4, 1.35))
        k = ss(t, .9, 2.2); but = A((0, 6.4, 1.35)) * (1 - k) + (D["tete"] + A((0, .02, -.06 + .10 * ss(t, 3, 4)))) * k; r = ss(t, 2.3, 2.7); return A((.03, 4.30 - .22 * r, 1.60 - .07 * r + .006 * math.sin(t * 1.7) + .004 * math.sin(t * 11) * r)), but
    torche = 52
    son = (("presence_boucle", 0, .28, 0, 0, None), ("maison_craque_6", .2, .4, .2, .6, 3000), ("os_craque_6", 1.0, .5, 0, .4, 6000), ("rale_3", 2.8, .6, 0, .2, 7000), ("os_craque_4", 4.6, .5, 0, .2, None), ("souffle_4", 5.0, .5, 0, .1, None))
    pas = (9, 9, 9, 9)


class Dessous(Scene):
    """Under the bed."""
    clip, pos, angle, expo, f = "sous_lit", (-4.22, 9.72, 0), 80, 1.7, 3.2
    def decor(s):
        chambre_(); nappe_lumiere("sous", (-3.2, 10.2, 1.7), (-4.2, 9.3, .1), (.55, .70, 1), 34, .8, .5); spot("oeil_sous", (-3.98, 8.34, .27), (-4.2, 9.15, .17), (.62, .76, 1), 7, 34, .02, 1)
    def camera(s, t, D):
        """Flat on your stomach, breathing in the dust; you crawl back when the hand comes."""
        r = ss(t, 4.95, 5.15); return A((-4.18 + .004 * math.sin(t * 1.3), 8.46 - .13 * r, .135 + .004 * math.sin(t * 1.9) + .006 * math.sin(t * 13) * r)), A((-4.20, 9.35, .17)) * (1 - ss(t, 1.8, 3.0)) + (D["tete"] + A((0, 0, .01))) * ss(t, 1.8, 3.0)
    foyer = staticmethod(lambda t, D, o: float(np.linalg.norm(D["tete"] - o)))
    son = (("presence_boucle", 0, .2, 0, 0, None), ("cachette_boucle", 0, .4, 0, 0, None), ("souffle_1", 2.6, .5, 0, .2, None), ("main_sol_2", .95, .6, .2, .2, None), ("main_sol_4", 1.4, .6, -.2, .2, None), ("griffes_mur_2", 5.0, .7, 0, .1, None))
    pas = (9, 9, 9, 9)


class Porte(Scene):
    """You are in the bedroom, on the far side of the bed, and she wants in."""
    clip, yaw, pos, angle, expo, f, torche = "passe_porte_lent", -90, (.25, 9.45, 0), 62, 1.5, 0, 260
    def decor(s):
        P = carnet("chambre"); charger("chambre", [k for k, v in P.items() if v["genre"] != "rechange" and k != "porte_chambre" and "planche" not in k]); charger("chambre", ["porte_chambre"], 1.0); fond((.25, .36, .60), .02); lumieres("chambre"); chambre({})
        make("sol_couloir", [(-1.0, 8.2, .0), (1.0, 8.2, .0), (1.0, 10.7, .0), (-1.0, 10.7, .0)], [(0, 1, 2, 3)], "granito"); make("mur_couloir", [(.95, 7.8, 0), (.95, 11.2, 0), (.95, 11.2, 2.85), (.95, 7.8, 2.85)], [(0, 3, 2, 1)], "chaux"); nappe_lumiere("lune_couloir", (.2, 7.4, 2.1), (-.2, 9.6, 1.4), (.50, .66, 1), 22, .8, .8)
    def camera(s, t, D):
        w = .55 * ss(t, 5.6, 8.6); o = A((-3.45 + .010 * math.sin(t * 1.7), 8.75 + .012 * math.sin(t * 1.1), 1.42 + .008 * math.sin(t * 2.6))); v = A((-1.2, 9.42, 1.50)); h = D["tete"]; h = o + (h - o) * (np.linalg.norm(v - o) / np.linalg.norm(h - o))
        return tuple(o), tuple(v * (1 - w) + h * w)                              # frozen in place, then the eyes cannot leave her face
    son = (("presence_boucle", 0, .26, 0, 0, None), ("griffes_bois_1", .42, .34, -.2, .5, 6000), ("griffes_bois_3", .92, .30, -.2, .5, 6000), ("maison_craque_4", 1.7, .5, 0, .5, 4500), ("rale_2", 2.7, .42, 0, .4, 6500), ("os_craque_2", 3.35, .35, -.1, .3, 7000), ("renifle_1", 3.9, .45, 0, .3, 7000),
           ("os_craque_4", 5.0, .60, 0, .2, None), ("etoffe_1", 5.7, .40, 0, .3, None), ("etoffe_3", 6.3, .40, 0, .3, None), ("griffes_mur_2", 5.75, .35, .4, .3, None), ("os_craque_1", 7.22, .60, 0, .2, None), ("os_craque_3", 7.64, .65, 0, .2, None), ("os_craque_6", 8.08, .70, 0, .15, None), ("grogne_2", 8.5, .85, 0, .15, None))
    pas = (9, 9, 9, 9)


SCENES = dict(porte=Porte, passage=Passage, recule=Recule, effondre=Effondre, plafond=Plafond, dessous=Dessous)


# ---------------------------------------------------------------- filming
def installer(s, res, spp):
    preparer(); room("vue"); s.decor(); a = set(bpy.data.objects)
    with bpy.data.libraries.load(teryel_v3.BLEND3) as (src, dst):
        dst.objects = [n for n in src.objects]
    for o in dst.objects:
        if o and o.type in ("MESH", "CURVES"):
            bpy.context.scene.collection.objects.link(o)
    M = Marionnette(False); W = Matrix.Translation(s.pos) @ Matrix.Rotation(math.radians(s.yaw), 4, "Z") @ Matrix.Scale(carrure.GRANDEUR if "carrure" in globals() else 1, 4)
    for o in [q[0] for q in M.pieces] + [M.cheveux]:
        o.matrix_world = W
    sc = bpy.context.scene; cd = bpy.data.cameras.new("oeil"); cd.clip_start = .02; cd.sensor_fit = "HORIZONTAL"; cd.angle = math.radians(s.angle); co = bpy.data.objects.new("oeil", cd); sc.collection.objects.link(co); sc.camera = co
    if s.f:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = s.f
    L = [spot("torche", (0, 0, 0), (0, 1, 0), (1, .82, .60), s.torche, 40, .012, .55), spot("halo", (0, 0, 0), (0, 1, 0), (1, .82, .60), s.torche * .10, 88, .012, 1)] if getattr(s, "torche", 0) else []
    sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 6, 3, 2; sc.cycles.transparent_max_bounces = 32; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = s.expo; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("FILS", "4")); sc.render.image_settings.file_format = "PNG"; return M, W, co, L


def filmer(nom, temps, res, spp, chemin):
    s = SCENES[nom](); c = Clip(s.clip, True); M, W, co, L = installer(s, res, spp); Wn = np.array(W); from acteur import SQ
    for k, t in temps:
        p = chemin(k)
        if os.path.exists(p) and "--refaire" not in sys.argv:
            continue
        i = min(int(round(t * IPS)), c.n - 1); D = c.os_(i); M.poser(D, c.ch[i]); s.chaque(t, M); h = c.a.P["head"][i] + c.a.G["head"][i] @ A((0, -.07, .06)); d = dict(tete=Wn[:3, :3] @ h + Wn[:3, 3]); o, v = s.camera(t, d); o, v = Vector(o), Vector(v); co.location = o; co.rotation_euler = (v - o).to_track_quat("-Z", "Y").to_euler()
        if s.f:
            co.data.dof.focus_distance = s.foyer(t, d, A(o))
        r = (v - o).normalized().cross(Vector((0, 0, 1))).normalized()
        for l in L:
            l.location = o + r * .17 - Vector((0, 0, .20)); w = v + r * .02 * math.sin(t * 1.9) + Vector((0, 0, .015 * math.sin(t * 2.3))); l.rotation_euler = (w - l.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True); print("image", k, "t = %.2f" % t, flush=True)


def montage(nom, ips):
    """Pictures and sound into one film."""
    import sons_teryel as B
    s = SCENES[nom](); d = os.path.join(ROOT, "build/scenes", nom); n = len([f for f in os.listdir(d) if f.endswith(".png")]); T = n / ips; y = np.zeros((int((T + .5) * B.SR), 2)); k = 0; a, b, e, f = s.pas
    for q, t, g, p, prof, sourd in s.son:
        x = B.lire(q); x = np.concatenate([x] * int(np.ceil(T * B.SR / len(x))))[:len(y)] if q.endswith("_boucle") else x; t0 = max(t, 0); B.placer(y, t0, x[int((t0 - t) * B.SR):], g, p, prof, sourd)
    for t0, t1, u0, u1 in ((a, min(b, T), 0, 1), (e, min(f, T), 1, 0)):                 # bare feet
        t = t0
        while t < t1 - .1:
            u = u0 + (u1 - u0) * (t - t0) / max(t1 - t0, .1); B.placer(y, t, "pas_nu_carreaux_%d" % (k % 6 + 1), .12 + .45 * u, (.7 if u1 else -.7) * (1 - u), .5 - .3 * u, 2500 + 5000 * u); B.placer(y, t + .15, "etoffe_%d" % (k % 4 + 1), .05 + .10 * u, 0, .4, 3000); t += .78; k += 1
    y = y / max(np.abs(y).max(), 1e-6) * .85; y[-int(.4 * B.SR):] *= np.linspace(1, 0, int(.4 * B.SR))[:, None]; w = os.path.join(d, "son.wav"); B.wavfile.write(w, B.SR, (y * 32767).astype(np.int16)); os.makedirs(SORTIES, exist_ok=True); o = os.path.join(SORTIES, nom + ".mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(ips), "-i", os.path.join(d, "%04d.png"), "-i", w, "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", o], check=True); print(o, "%.1f s" % T)


if __name__ == "__main__":
    q = [a for a in sys.argv[1:] if not a.startswith("--")]; op = {a[2:].split("=")[0]: a.split("=")[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}; nom, quoi = q[0], q[1]; ips = int(op.get("ips", 12))
    if quoi == "image":
        o = os.environ.get("SORTIE", SORTIES); os.makedirs(o, exist_ok=True); sys.argv.append("--refaire"); filmer(nom, [(j + 1, float(t)) for j, t in enumerate(q[2].split(","))], tuple(int(x) for x in op.get("res", "960x540").split("x")), int(op.get("spp", 24)), lambda k: os.path.join(o, "%s_%d.png" % (nom, k)))
    elif quoi == "video":
        import mouvements
        d = os.path.join(ROOT, "build/scenes", nom); os.makedirs(d, exist_ok=True); n = int(mouvements.jouer(SCENES[nom].clip).n / IPS * ips); a, b = (int(x) for x in op.get("part", "0/1").split("/")); filmer(nom, [(j, j / ips) for j in range(a, n, b)], tuple(int(x) for x in op.get("res", "640x360").split("x")), int(op.get("spp", 10)), lambda k: os.path.join(d, "%04d.png" % k))
    else:
        montage(nom, ips)
