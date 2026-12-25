"""Stands in each place at eye height, looks all round, and lists the surfaces met from behind: in Unreal they would be holes.

usage: controle_lieu.py <place> [x,y,z ...]      without points: those of POSTES. Prints: piece, material, share of what is seen (per ten thousand), a point where it shows.
"""
import sys
from atelier import *
import atelier

POSTES = {"salon": "-3.4,5.0,1.6 -2.0,3.8,1.6 -4.6,3.6,1.0 -4.4,6.9,1.6 -2.4,6.2,1.0", "axxam": "-.3,13.0,1.4 1.6,12.6,1.5 1.5,16.4,1.4 -2.6,16.0,1.6 -1.0,17.4,.7 .3,14.8,2.0", "cuisine": "2.9,1.8,1.6 1.8,.9,1.6 3.9,2.8,1.6 1.9,2.9,.8 3.9,.8,1.0", "cour": "3.3,6.2,1.5 6.4,5.0,1.5 2.0,9.8,1.5 6.4,9.8,1.5 4.4,7.8,.8 2.0,4.6,1.5",
          "chambre": "-3.0,9.2,1.6 -1.8,8.4,1.6 -4.6,8.4,1.4 -4.6,10.2,1.4 -2.0,10.2,.7", "salle_eau": "5.3,3.1,1.6 6.5,3.1,1.6 5.9,2.9,.8 6.6,2.6,1.4", "facade": "0,-1.8,1.4 -4.5,-3.0,1.4 4.5,-3.0,1.4 9.5,-3.2,1.4 -10.0,-3.4,1.4 8.6,3.5,1.4 8.6,9.0,1.4", "moulin": "2.4,2.0,1.6 5.0,1.4,1.6 6.0,4.6,1.6 9.2,2.0,1.6 9.6,4.4,1.0 1.0,4.4,1.6 1.5,-3.0,1.6 8.0,-4.0,1.6",
          "source": "0,-1.5,1.4 -1.2,-3.4,1.4 1.4,-4.6,1.4 0,-7.0,1.4 2.4,-8.6,1.0 0,-2.4,.8", "sous_sol": ".45,24.62,-3.5 -3.9,24.4,-2.75 2.45,32.35,-5.05 -2.25,30.0,-8.7 4.6,28.4,-4.4 1.2,21.5,-1.6 -2.2,26.5,-8.9"}


def poser_lieu(l):
    """The place as the player finds it: nothing that only comes later."""
    J = carnet(l); P = [k for k, v in J.items() if v["genre"] != "rechange"]; O = charger(l, P, True); return O


def doubles(o, memo={}):
    """Faces of an object laid back to back on another one: seen from either side they are right."""
    if o.name not in memo:
        vu = {}
        for p in o.data.polygons:
            vu.setdefault(tuple(sorted(tuple(round(x, 4) for x in o.data.vertices[i].co) for i in p.vertices)), []).append(p.index)
        memo[o.name] = {i for k in vu.values() if len(k) > 1 for i in k}
    return memo[o.name]


def controle_lieu(l, points, pas=1.6):
    preparer(); poser_lieu(l); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; N, tot = {}, 0; clair = set(atelier.DECOUPES) | set(atelier.EAUX)
    for q in points:
        c = Vector(q)
        for i in range(int(180 / pas)):
            t = math.radians(-89 + i * pas); m = max(4, int(360 / pas * math.cos(t)))
            for k in range(m):
                a = 2 * PI * (k + (i % 2) * .5) / m; d = Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))); s = c
                for _ in range(14):
                    ok, p, n, f, o, _m = sc.ray_cast(dg, s, d)
                    if not ok:
                        break
                    me = o.data; mt = me.materials[me.polygons[f].material_index].name.split(".")[0].lstrip("_") if len(me.materials) else ""
                    if mt in clair or mt.startswith("verre"):
                        s = p + d * 2e-4; continue
                    tot += 1
                    if n.dot(d) > .01 and f not in doubles(o):
                        z = N.setdefault((o.name.split(".")[0], mt), [0, None]); z[0] += 1; z[1] = z[1] or "vu de %s en (%.2f, %.2f, %.2f)" % (",".join("%g" % x for x in q), *p)
                    break
    for (a, b), (n, ou) in sorted(N.items(), key=lambda z: -z[1][0])[:40]:
        print("DOS %-26s %-22s %6.1f  %s" % (a, b, 1e4 * n / max(tot, 1), ou), flush=True)
    print("vu %s : %d regards, %.2f %% de dos" % (l, tot, 100 * sum(z[0] for z in N.values()) / max(tot, 1)), flush=True)


if __name__ == "__main__":
    l = sys.argv[1]; pts = sys.argv[2:] or POSTES[l].split(); controle_lieu(l, [tuple(float(x) for x in p.split(",")) for p in pts])
