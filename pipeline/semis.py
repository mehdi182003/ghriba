"""Where the trees of arbres/ stand: game/assets/models/arbres/poses.json, one list per place, read by Unreal to repeat the models (Hierarchical Instanced Static Mesh) and by vue_piece.py to show them.

A pose: modele, detail (plein: <modele> and <modele>_feuilles; leger: <modele>_leger), origine (metres) in the frame of the place, rotation (degrees round X, then Y, then Z, as in pieces.json), echelle, groupe (the function that wrote it).
"""
import fcntl, json, math, os, random
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from atelier import MODELES, ROOT, carnet, charger

HAUT = dict(olivier_a=5.0, olivier_b=5.85, chene_vert_a=6.85, chene_vert_b=4.9, frene=8.5, lentisque_a=1.75, lentisque_b=1.30, lentisque_c=2.45, zeen_a=21.5, zeen_b=17.5, zeen_c=11.5, zeen_mort=9.0, zeen_loin_a=19.5, zeen_loin_b=16.0, houx=3.3, fougere_a=1.02, fougere_b=.65)      # to the top of the leaves
PRES_ARBRE, PRES_BUISSON = 28.0, 12.0                          # metres from where the player walks; further they stay flat pictures (arbres_loin)
FICHIER = os.path.join(MODELES, "arbres", "poses.json")


def lire():
    return json.load(open(FICHIER, encoding="utf-8")) if os.path.exists(FICHIER) else dict(lieux={})


def fichiers(modele, detail):
    return [n for n in ((modele, modele + "_feuilles") if detail == "plein" else (modele + "_leger",)) if os.path.exists(os.path.join(MODELES, "arbres", n + ".glb"))]


def tris(n):
    b = open(os.path.join(MODELES, "arbres", n + ".glb"), "rb").read(); j = json.loads(b[20:20 + int.from_bytes(b[12:16], "little")]); return sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"])


class Semis:
    """proche(x, y): distance from there to the nearest spot the player can stand on."""
    def __init__(s, lieu, groupe, graine, proche):
        s.lieu, s.groupe, s.r, s.proche, s.P, s.B = lieu, groupe, random.Random(graine), proche, [], []

    def pose(s, modele, x, y, z, h, pres=4.5, penche=4.0):
        r = s.r; e = h / HAUT[modele]; s.P.append(dict(modele=modele, detail="plein" if s.proche(x, y) < pres else "leger", origine=[round(float(v), 3) for v in (x, y, z)], rotation=[round(v, 1) for v in (r.gauss(0, penche * .5), r.gauss(0, penche * .5), r.uniform(0, 360))], echelle=round(e, 3), groupe=s.groupe))

    def arbre(s, c, x, y, z, h):
        """c: 0 olive, 1 evergreen oak, 2 ash, as on the sheet arbres_loin."""
        m = ("olivier_a" if h < 5.3 else "olivier_b") if c == 0 else ("chene_vert_b" if h < 6.2 else "chene_vert_a") if c == 1 else "frene"; s.pose(m, x, y, z, h)

    def buisson(s, x, y, z, h, ecart=1.9):
        """One bush in the round stands for the few flat ones around it."""
        if any(abs(x - a) < ecart and abs(y - b) < ecart and math.hypot(x - a, y - b) < ecart * (.75 + .25 * q) for a, b, q in s.B):
            return
        h = h * 1.12; s.B.append((x, y, h)); s.pose("lentisque_b" if h < 1.05 else "lentisque_a" if h < 1.75 else "lentisque_c", x, y, z, max(.6, h), 3.0, 7.0)

    def ecrire(s):
        with open(os.path.join(ROOT, "build", "poses.lock") if os.path.isdir(os.path.join(ROOT, "build")) else FICHIER + ".lock", "w") as v:
            fcntl.flock(v, fcntl.LOCK_EX); J = lire(); L = [p for p in J["lieux"].get(s.lieu, []) if p["groupe"] != s.groupe] + s.P; J["lieux"][s.lieu] = L; J["hauteurs"] = HAUT
            with open(FICHIER + ".tmp", "w", encoding="utf-8") as f:
                f.write("{\n \"hauteurs\": %s,\n \"lieux\": {\n" % json.dumps(J["hauteurs"]) + ",\n".join("  %s: [\n   %s\n  ]" % (json.dumps(k), ",\n   ".join(json.dumps(p) for p in v)) for k, v in sorted(J["lieux"].items())) + "\n }\n}\n")
            os.replace(FICHIER + ".tmp", FICHIER)
        n = {}
        for p in s.P:
            n[p["modele"], p["detail"]] = n.get((p["modele"], p["detail"]), 0) + 1
        t = {k: sum(tris(f) for f in fichiers(*k)) * v for k, v in n.items()}; print("   %d triangles repetes" % sum(t.values()), end=""); print("   poses %s/%s :" % (s.lieu, s.groupe), len(s.P), {"%s %s" % k: v for k, v in sorted(n.items())}, flush=True)


def montrer(lieu, M=Matrix.Identity(4), garde=lambda p: True):
    """Repeats the models in the scene, sharing their meshes. M: where the frame of the place stands in the scene."""
    J = [p for p in lire()["lieux"].get(lieu, []) if garde(p)]; base = {}; sc = bpy.context.scene; out = []
    for p in J:
        k = (p["modele"], p["detail"])
        if k not in base:
            base[k] = charger("arbres", fichiers(*k))
            for o in base[k]:
                sc.collection.objects.unlink(o)
        W = M @ Matrix.Translation(Vector(p["origine"])) @ Euler([math.radians(v) for v in p["rotation"]], "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((p["echelle"],) * 3 + (1,))
        for o in base[k]:
            q = bpy.data.objects.new(o.name, o.data); q.matrix_world = W; sc.collection.objects.link(q); out.append(q)
    return out
