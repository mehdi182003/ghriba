"""Looks at every delivered object from its own camera and from its two sides, as Unreal would: one-sided. Lists the materials whose first surface met is seen from behind.

usage: controle_faces.py module [name ...]      module: bain, tala, moulin ... (objets_<module>.py)
"""
import importlib
import random
import sys

module, noms = sys.argv[1], sys.argv[2:]; sys.argv = ["x"]
t = importlib.import_module("objets_" + module)
import atelier
from atelier import *
from mathutils.bvhtree import BVHTree


def controle(nom, q, places, n=900):
    bpy.ops.wm.read_factory_settings(use_empty=True); J = carnet(q["lieu"]) if "lieu" in q else carnet(atelier.LIEU); P = [k for k, v in J.items() if v["objet"] == nom] or ([nom] if not J else []); O = charger(q.get("lieu", atelier.LIEU), P, True); V, F_, M_ = [], [], []
    for o in O:
        b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            F_.append([b + i for i in p.vertices]); M_.append(o.data.materials[p.material_index].name.split(".")[0])
    if not F_:
        return
    T = BVHTree.FromPolygons(V, F_); c = Vector(q["cam"]); r = random.Random(3); lo = Vector([min(v[i] for v in V) for i in range(3)]); hi = Vector([max(v[i] for v in V) for i in range(3)]); vu, dos = {}, {}
    b0 = Vector(q["cible"]); e = c - b0
    for a in (0, 1.1, -1.1):                                                   # from its camera, then from the two sides
        c = b0 + Vector((e.x * math.cos(a) - e.y * math.sin(a), e.x * math.sin(a) + e.y * math.cos(a), e.z))
        for k in range(n):
            f = F_[r.randrange(len(F_))]; w = sum((V[i] for i in f), Vector()) / len(f); d = (w - c); l = d.length
            if l < 1e-4:
                continue
            s, d = c, d / l
            for _ in range(12):                                                    # what is cut out or clear lets the look through
                h = T.ray_cast(s, d)
                if h[0] is None:
                    break
                m = M_[h[2]]
                if m in atelier.DECOUPES or m in atelier.EAUX or m.startswith("verre"):
                    s = h[0] + d * 1e-4; continue
                vu[m] = vu.get(m, 0) + 1
                if h[1].dot(d) > .02:
                    dos[m] = dos.get(m, 0) + 1
                break
    mal = ["%s %d/%d" % (m, dos[m], vu[m]) for m in dos if dos[m] > max(3, .03 * vu[m])]
    if mal:
        print("ENVERS", nom, "|", ", ".join(mal), flush=True)


for nom, q in atelier.ATELIER.items():
    if nom not in getattr(t, "AVANT", ()) and (not noms or nom in noms):
        try:
            controle(nom, q, None)
        except Exception as e:
            print("??", nom, type(e).__name__, str(e)[:90], flush=True)
print("vu", module, flush=True)
