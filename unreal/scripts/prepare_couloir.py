"""Corridor: Godot assets -> files Unreal can import well. Runs with a normal Python (numpy, scipy, Pillow).

- couloir.glb (mock-up) is one 11 m mesh. Lumen needs walls, floor and ceiling as separate meshes, so it is
  split here by connected parts, with each pivot at the foot of its piece. Its props are left out:
- the 23 props come from models/couloir/, one file each, already in the frame of the corridor.
- .webp textures become .png.

Output goes to build/unreal/ (ignored by Git). usage: python unreal/scripts/prepare_couloir.py
"""
import glob, json, os, struct, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODELS, TEX = os.path.join(ROOT, "game/assets/models"), os.path.join(ROOT, "game/assets/textures")
OUT = os.path.join(ROOT, "build/unreal")
SHELL = {"carreaux", "enduit", "mur_c", "chaux"}            # floor, ceiling, walls: always on their own
CLEAR = {"ampoule", "ampoule_morte", "verre"}               # must not shadow the lamp inside: on their own too
SETS = ["carreaux", "enduit", "peinture", "platre_nu", "chaux", "bois_vieux", "bois_verni", "metal_peint", "granito", "pierre", "laine"]
SINGLE = ["ecaille", "photo1", "photo2", "photo3", "main_henne", "flaque"]
NAMES = {"-002_metal_peint": "porte_entree", "0039_noir": "compteur", "0075_email": "interrupteur_entree", "0200_bois_verni": "cadre_1", "0261_noir": "fil_ampoule", "0262_bois_verni": "cadre_2",
         "0272_laine": "console_miroir_telephone", "0360_bois_vieux": "babouches_bois", "0362_email": "interrupteur_salon", "0448_bois_verni": "encadrement_salon", "0455_plastique_bleu": "bidon_bleu",
         "0495_plastique_gris": "bidon_gris", "0530_cuir": "babouches_cuir", "0630_bois_verni": "cadre_3", "0670_bois_vieux": "fenetre", "0840_noir": "fil_ampoule_morte", "0890_laine": "burnous",
         "0976_bois_verni": "chaise", "1096_fer": "fer_a_cheval", "1116_bois_vieux": "encadrement_ancien"}     # distance along the corridor in cm + main material
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    """-> list of (material, pos, normal, uv, tris), node transforms applied."""
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j, b = json.loads(d[20:20 + n]), d[28 + n:]

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]
        assert "byteStride" not in v or v["byteStride"] == k * np.dtype(DT[a["componentType"]]).itemsize
        return np.frombuffer(b, DT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    out = []
    for nd in j["nodes"]:
        if "mesh" not in nd:
            continue
        assert "rotation" not in nd and "scale" not in nd and "matrix" not in nd, "unexpected node transform in " + path
        t = np.array(nd.get("translation", (0, 0, 0)), np.float32)
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            at = p["attributes"]
            out.append((j["materials"][p["material"]]["name"], acc(at["POSITION"]) + t, acc(at["NORMAL"]), acc(at["TEXCOORD_0"]), acc(p["indices"]).reshape(-1, 3).astype(np.int64)))
    return out


def parts(mat, p, n, uv, f):
    """Split one primitive into its connected parts (vertices welded by position)."""
    _, w = np.unique(np.round(p, 5), axis=0, return_inverse=True); w = w.ravel()
    a, k = np.concatenate([w[f[:, 0]], w[f[:, 1]]]), np.concatenate([w[f[:, 1]], w[f[:, 2]]])
    c, lab = connected_components(coo_matrix((np.ones(len(a)), (a, k)), (w.max() + 1,) * 2), directed=False)
    fl = lab[w[f[:, 0]]]
    for i in np.unique(fl):
        g = f[fl == i]; u, inv = np.unique(g, return_inverse=True)
        yield dict(mat=mat, p=p[u], n=n[u], uv=uv[u], f=inv.reshape(-1, 3), lo=p[u].min(0), hi=p[u].max(0))


def write_glb(path, name, pieces, pivot):
    """One mesh, one primitive per material."""
    j = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=[])], materials=[], accessors=[], bufferViews=[])
    blob = bytearray()

    def put(x, typ, ct, target):
        j["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=x.nbytes, target=target)); blob.extend(x.tobytes()); blob.extend(b"\0" * (-len(blob) % 4))
        a = dict(bufferView=len(j["bufferViews"]) - 1, componentType=ct, count=len(x), type=typ)
        if typ == "VEC3":
            a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        j["accessors"].append(a); return len(j["accessors"]) - 1

    for m in sorted({q["mat"] for q in pieces}):
        qs, off, fs = [q for q in pieces if q["mat"] == m], 0, []
        for q in qs:
            fs.append(q["f"] + off); off += len(q["p"])
        P, Nn, U = (np.concatenate([q[k] for q in qs]).astype(np.float32) for k in ("p", "n", "uv"))
        j["materials"].append(dict(name=m, pbrMetallicRoughness={}))
        j["meshes"][0]["primitives"].append(dict(material=len(j["materials"]) - 1, attributes=dict(
            POSITION=put(P - pivot, "VEC3", 5126, 34962), NORMAL=put(Nn, "VEC3", 5126, 34962), TEXCOORD_0=put(U, "VEC2", 5126, 34962)),
            indices=put(np.concatenate(fs).astype(np.uint32).reshape(-1), "SCALAR", 5125, 34963)))
    j["buffers"] = [dict(byteLength=len(blob))]
    h = json.dumps(j).encode(); h += b" " * (-len(h) % 4)
    with open(path, "wb") as o:
        o.write(struct.pack("<III", 0x46546C67, 2, 28 + len(h) + len(blob)) + struct.pack("<II", len(h), 0x4E4F534A) + h + struct.pack("<II", len(blob), 0x004E4942) + blob)


def group(ps):
    """Corridor parts -> named meshes."""
    g, small = {}, []
    for q in ps:
        size, c = (q["hi"] - q["lo"]).max(), (q["hi"] + q["lo"]) / 2
        if q["mat"] in ("enduit", "peinture") and size < .12 and q["hi"][1] < .08:
            g.setdefault("gravats", []).append(q)
        elif q["mat"] in SHELL and size > 1:
            n = {"carreaux": "sol", "enduit": "plafond", "chaux": "mur_vieux"}.get(q["mat"]) or ("mur_entree" if q["hi"][0] - q["lo"][0] > 1 else "mur_gauche" if c[0] < 0 else "mur_droit")
            g.setdefault(n, []).append(q)
        elif q["mat"] in CLEAR:
            g.setdefault(q["mat"], []).append(q)
        elif size > 2.5:
            g.setdefault("plinthes" if q["mat"] == "bois_vieux" else "cables", []).append(q)
        else:
            small.append(q)
    # whatever touches belongs to the same prop
    lo, hi = np.array([q["lo"] for q in small]) - .006, np.array([q["hi"] for q in small]) + .006
    hit = np.all((lo[:, None] <= hi[None]) & (lo[None] <= hi[:, None]), axis=2)
    _, lab = connected_components(coo_matrix(hit), directed=False)
    for i in np.unique(lab):
        qs = [small[k] for k in np.flatnonzero(lab == i)]
        tri = {}
        for q in qs:
            tri[q["mat"]] = tri.get(q["mat"], 0) + len(q["f"])
        z = -np.mean([(q["lo"][2] + q["hi"][2]) / 2 for q in qs])
        k = "%04d_%s" % (round(z * 100), max(tri, key=tri.get))
        n = "fenetre" if min(q["lo"][0] for q in qs) > 1.1 else NAMES.get(k, "objet_" + k)      # scrolls of the window grille
        g.setdefault(n, []).extend(qs)
    return g


LIBRES = ("chaise", "bidon_bleu", "bidon_gris")                 # knocked about by the player and by Teryel: turned around their own middle


def export(src, split, man):
    prims = read_glb(os.path.join(MODELS, src + ".glb"))
    ps = [q for pr in prims for q in parts(*pr)]
    g = group(ps) if split else {os.path.basename(src): ps}
    for n, qs in sorted(g.items()):
        lo, hi = np.min([q["lo"] for q in qs], 0), np.max([q["hi"] for q in qs], 0)
        pv = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2], np.float32) if split else (lo + hi).astype(np.float32) / 2 if n in LIBRES else np.zeros(3, np.float32)
        write_glb(os.path.join(OUT, "mesh", n + ".glb"), n, qs, pv)
        man[n] = dict(pivot=pv.tolist(), lo=lo.tolist(), hi=hi.tolist(), tris=int(sum(len(q["f"]) for q in qs)), mats=sorted({q["mat"] for q in qs}))
    a, b = sum(len(f) for *_, f in prims), sum(man[n]["tris"] for n in g)
    assert a == b, "triangles lost: %d -> %d" % (a, b)
    print("%s: %d triangles -> %d meshes" % (src, a, len(g)))


def png(n):
    s, o = os.path.join(TEX, n + ".webp"), os.path.join(OUT, "tex", n + ".png")
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s):
        with Image.open(s) as i:
            i.save(o, compress_level=1)
    with Image.open(o) as i:
        return "%s %dx%d %s" % (n, *i.size, i.mode)


if __name__ == "__main__":
    for d in ("mesh", "tex"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    man, shell = {}, {"sol", "plafond", "mur_gauche", "mur_droit", "mur_entree", "mur_vieux", "plinthes", "cables", "gravats"}
    export("couloir", True, man)
    for n in set(man) - shell:                                                # props of the mock-up, replaced
        os.remove(os.path.join(OUT, "mesh", n + ".glb")); del man[n]
    assert set(man) == shell, "shell: %s" % sorted(set(man) ^ shell)
    props = sorted(glob.glob(os.path.join(MODELS, "couloir", "*.glb")))
    assert len(props) == 23, "%d props" % len(props)
    for f in props:
        export("couloir/" + os.path.basename(f)[:-4], False, man)
    json.dump(man, open(os.path.join(OUT, "couloir.json"), "w"), indent=1)
    for n, m in man.items():
        print("  %-28s %6d tri  %s" % (n, m["tris"], " ".join(m["mats"])))
    with ThreadPoolExecutor(4) as ex:
        print("\n".join(ex.map(png, [s + "_" + k for s in SETS for k in ("albedo", "normal", "orm")] + SINGLE)))
