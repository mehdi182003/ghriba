"""Whole house: delivered sheets and models -> build/unreal/maison.json, the only thing build_maison.py reads. Runs with a normal Python (numpy, Pillow).

For every part: place, file and fingerprint, transform in Unreal axes, kind, axis and travel, mass, sound, triangles, bounds, slots,
and what the editor must do with it (Nanite, collision, shadows, distance field).
usage: python unreal/scripts/prepare_maison.py [-v]        exits with 1 if a sheet and its model disagree
"""
import hashlib, json, math, os, struct, sys
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODELS, TEX, OUT = (os.path.join(ROOT, d) for d in ("game/assets/models", "game/assets/textures", "build/unreal/maison.json"))
# place -> Unreal folder, bounds of the place in metres (Blender axes) with its margin: a part outside them has a wrong origin
PLACES = dict(salon=("Salon", (-5.7, 2.7, -.3), (-1.0, 7.9, 3.1)), axxam=("Axxam", (-5, 10.9, -.9), (3.9, 19.1, 4.6)), cuisine=("Cuisine", (.8, -.4, -.4), (4.9, 11.2, 3.1)), cour=("Cour", (-6, -1.5, -6), (12, 20, 9)),
              chambre=("Chambre", (-5.8, -.1, -.3), (-.8, 11.2, 3.1)), salle_eau=("SalleEau", (4.4, 1.2, -.4), (7.6, 4.0, 3.3)), facade=("Facade", (-40, -28, -7), (40, 28, 9)), dehors=("Dehors", (-900, -900, -200), (900, 900, 900)),
              cachettes=("Cachettes", (.3, 7.1, -.1), (1.0, 8.6, 2.2)), objets=("Objets", (-4, 5, -.3), (1.2, 17.4, .6)), sous_sol=("SousSol", (-8, 16, -12), (8, 37, .2)), moulin=("Moulin", (-6, -12, -4), (18, 12, 8)), source=("Source", (-26, -26, -14), (26, 26, 14)))
LIMIT = 400000                                              # triangles per place agreed with the modelling session (the basement counts as three)
# a "rechange" part takes over from this one. None: appears on its own. "couloir/...": belongs to the corridor level
SWAPS = dict(cadenas_tombe="cadenas_portail", chaine_portail_cassee="chaine_portail", bracelet_cheveux="cheveux_bonde", buee_cuisine_g=None, buee_cuisine_d=None, buee_miroir_eau=None, paille_ecartee="paille_etable", couloir_mur_d_ouvert="couloir/mur_droit", couloir_plinthe_d_ouverte="couloir/plinthes", couloir_mur_g_ouvert="couloir/mur_gauche", couloir_plinthe_g_ouverte="couloir/plinthes",
             cahier_ouvert="cahier_nna", cle_moulin=None, drap_tombe="drap_glace", forme_couverte="couverture_lit", mains_glace=None, eau_baignoire_basse="eau_baignoire", rideau_bain_ouvert="rideau_bain")
GLASS = {"verre", "verre_vitre", "verre_the", "verre_vert", "verre_lampe", "verre_martele", "the", "ampoule", "ampoule_morte", "ampoule_poudree"}      # no shadow: the lamps and the moon go through
WATER = {"eau_noire", "eau_mare", "eau_flaque", "eau_source", "eau_repandue", "filet_source"}
FADING = {"coulures_facade", "boue_rive", "mains_glace", "toile_araignee", "griffures", "empreintes_boue", "empreintes_moulin", "comptes_moulin", "mains_roche", "pochoirs", "pochoir_source", "pas_mouilles", "buee_cuisine", "buee_miroir", "buee_vitre"}      # veils laid on another part: no shadow either
CLOTH = {"velours_uni", "dentelle", "drap_lave", "robe_fleurie", "robe_fete", "amendil", "linceul", "toile_bain", "vichy_rouge", "coton", "drap", "jute", "tissage_axxam", "couverture_laine", "toile_matelas"}
LITTER = ("gravats", "miettes", "eclats", "tache", "empreinte", "coulure", "toile_araignee", "feuille", "herbe", "lierre", "ortie", "ronce", "plume", "cailloux", "grain_repandu", "farine", "paille", "flaque", "rideau", "poussiere", "sel", "cheveux_bonde", "cheveux_grille")
RULES = 3                                                   # raise it to import everything again after a change of rules
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def ue(v):                                                  # Blender metres -> Unreal centimetres
    return [round(v[0] * 100, 4), round(-v[1] * 100, 4), round(v[2] * 100, 4)]


def quat(rx, ry, rz):
    """Euler angles of Blender (x, then y, then z, degrees) -> (x, y, z, w) in Unreal axes: the y axis is mirrored."""
    def mul(a, b):
        return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])
    q = (0, 0, 0, 1)
    for k, d in enumerate((rx, ry, rz)):
        h = math.radians(d) / 2; e = [0, 0, 0, math.cos(h)]; e[k] = math.sin(h); q = mul(e, q)
    return [round(c, 6) for c in (-q[0], q[1], -q[2], q[3])]


def turn(q, v):
    x, y, z, w = q; t = np.cross((x, y, z), v) * 2; return np.asarray(v) + w * t + np.cross((x, y, z), t)


def header(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return b, json.loads(b[20:20 + n]), 28 + n


def geometry(path):
    """slots in file order, triangles, bounds (Blender axes, own origin), share of the edges with a triangle on one side only."""
    b, j, at = header(path); mats, pos, tri, k = [], [], [], 0
    assert sum("mesh" in n for n in j["nodes"]) == 1, "one mesh expected: " + path
    assert not any(set(n) & {"rotation", "scale", "matrix", "translation"} for n in j["nodes"]), "node transform in " + path

    def read(i, c):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(b, DT[a["componentType"]], a["count"] * c, at + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for p in j["meshes"][0]["primitives"]:
        m = j["materials"][p["material"]]["name"]; mats += [m] if m not in mats else []
        v = read(p["attributes"]["POSITION"], 3); pos.append(v); tri.append(read(p["indices"], 1).reshape(-1, 3).astype(np.int64) + k); k += len(v)
    p, t = np.concatenate(pos), np.concatenate(tri); _, w = np.unique(np.round(p, 5), axis=0, return_inverse=True); f = w.ravel()[t]
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1); _, side = np.unique(e[:, 0] * (w.max() + 1) + e[:, 1], return_counts=True)
    lo, hi = p.min(0), p.max(0); i = mats.index("meche_brulee") if "meche_brulee" in mats else -1; wicks = []
    if i >= 0:                                              # where a flame would stand: the tip of each wick
        a = sum(map(len, pos[:i])); _, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (w.max() + 1,) * 2), directed=False); v = pos[i]; lab = lab[w.ravel()[a:a + len(v)]]
        for k in np.unique(lab):
            c = v[lab == k]; c = c[c[:, 1] > c[:, 1].max() - .0015].mean(0); c = [round(float(c[0]) * 100, 2), round(float(c[2]) * 100, 2), round(float(c[1]) * 100, 2)]
            if all(math.dist(c, o) > 1.2 for o in wicks):
                wicks.append(c)
    return dict(meches=wicks, mats=mats, tris=len(t), lo=[float(lo[0]), float(-hi[2]), float(lo[1])], hi=[float(hi[0]), float(-lo[2]), float(hi[1])], open=round(float((side == 1).mean()), 3))


def collision(n, p, g, solid):
    """aucune: walk through. exact: the mesh itself (never moves). boite / convexe:<hulls>: simple shapes, for what moves or is small."""
    size = [b - a for a, b in zip(g["lo"], g["hi"])]; big = max(size)
    if p["lieu"] == "dehors" or not solid or any(w in n for w in LITTER) and p["genre"] == "fixe" or p["genre"] == "fixe" and size[2] < .05 and "sol" not in n and "trottoir" not in n and "dalle" not in n:
        return "aucune"
    if p["genre"] in ("fixe", "rechange"):
        return "exact" if big > .5 else "convexe:1"
    if "tiroir" in n:
        return "convexe:6"
    if p["genre"] == "ouvrant" and big > .3 and min(size) < .15:
        return "boite"                                      # doors, shutters, lids
    return "convexe:1" if big < .35 else "convexe:4" if big < .7 else "convexe:8"


def main():
    old = json.load(open(OUT, encoding="utf8"))["pieces"] if os.path.exists(OUT) else {}
    cut, pieces, bad, note = {}, {}, [], []

    def alpha(m):                                           # does the texture cut the material out?
        if m not in cut:
            f = os.path.join(TEX, m + "_albedo.webp"); cut[m] = os.path.exists(f) and Image.open(f).mode == "RGBA"
        return cut[m]
    for l, (folder, low, high) in PLACES.items():
        d = os.path.join(MODELS, l)
        if not os.path.exists(os.path.join(d, "pieces.json")):
            note.append("%s: not delivered yet" % l); continue
        J = json.load(open(os.path.join(d, "pieces.json"), encoding="utf8")); files = {f[:-4] for f in os.listdir(d) if f.endswith(".glb") and not f.startswith("tmp_")}
        t = os.path.join(ROOT, "build", "unreal", "terrain", l); own = json.load(open(os.path.join(t, "pieces.json"), encoding="utf8")) if os.path.exists(os.path.join(t, "pieces.json")) else {}; J.update(own); files |= set(own)      # ground made by prepare_terrain.py
        note += ["%s/%s: model without a sheet, not placed" % (l, n) for n in sorted(files - set(J))]; bad += ["%s/%s: sheet without a model" % (l, n) for n in sorted(set(J) - files)]
        for n in sorted(files & set(J)):
            s, src, key = J[n], os.path.join(t if n in own else d, n + ".glb"), l + "/" + n; h = hashlib.sha1(open(src, "rb").read()).hexdigest()[:16]
            g = old[key]["geo"] if key in old and old[key]["empreinte"] == h and "meches" in old[key]["geo"] else geometry(src)
            q = quat(*s.get("rotation", (0, 0, 0))); p = dict(nom=n, lieu=l, dossier=folder, fichier=os.path.relpath(src, ROOT).replace("\\", "/"), empreinte=h, objet=s["objet"], genre=s["genre"], pos=ue(s["origine"]), quat=q, masse=s["masse"], son=s["son"], note=s["note"], geo=g)
            # ---- movement, in the local axes of the part: Unreal turns the other way round because y is mirrored
            if s["genre"] == "ouvrant":
                a = np.array([s["axe"][0], -s["axe"][1], s["axe"][2]], float); a /= np.linalg.norm(a); a = turn([-q[0], -q[1], -q[2], q[3]], a)
                p.update(axe=[round(float(c), 5) + 0. for c in a], glisse=s["unite"] == "metres", course=round(s["course"] * 100, 3) if s["unite"] == "metres" else -s["course"])
            elif s["genre"] == "libre":
                p["suspendu"] = g["lo"][2] + g["hi"][2] < -.10      # origin at the hook, not at the centre
            elif s["genre"] == "rechange":
                if n not in SWAPS:
                    bad.append("%s/%s: which part does it replace? add it to SWAPS" % (l, n))
                p["remplace"] = SWAPS.get(n)
                if p["remplace"] and "/" not in p["remplace"] and p["remplace"] not in J:
                    bad.append("%s/%s: replaces %s, which does not exist" % (l, n, p["remplace"]))
            # ---- bounds, twice: what the import must give (centimetres, own origin) and where the part stands in the house (metres)
            p["lo"], p["hi"] = [g["lo"][0] * 100, -g["hi"][1] * 100, g["lo"][2] * 100], [g["hi"][0] * 100, -g["lo"][1] * 100, g["hi"][2] * 100]
            box = np.array([turn(q, [(p["lo"], p["hi"])[i >> k & 1][k] for k in range(3)]) for i in range(8)]) + p["pos"]
            w = p["monde"] = [[round(float(c), 2) for c in box.min(0)], [round(float(c), 2) for c in box.max(0)]]
            if n not in own and any(a < b * 100 - 1 or c > e * 100 + 1 for a, c, b, e in ((w[0][0], w[1][0], low[0], high[0]), (-w[1][1], -w[0][1], low[1], high[1]), (w[0][2], w[1][2], low[2], high[2]))):
                bad.append("%s/%s: stands outside its place, %s to %s cm" % (l, n, *w))
            if g["tris"] > 60000:
                note.append("%s/%s: %d triangles" % (l, n, g["tris"]))
            # ---- what the editor does with it
            thin = [m for m in g["mats"] if alpha(m) or m in GLASS | WATER | FADING]; solid = [m for m in g["mats"] if m not in thin and m != "ecran"]
            p.update(nanite=not thin and g["tris"] >= 1000 and l != "dehors" and n != "metier_tissage", collision=collision(n, p, g, solid), sans_ombre=[m for m in g["mats"] if m in GLASS | WATER | FADING],
                     deux_faces=bool(g["open"] > .02 or set(g["mats"]) & CLOTH), decor=l == "dehors" and n != "versant")
            if s["genre"] in ("libre", "ouvrant") and not s["masse"]:
                note.append("%s/%s: no mass" % (l, n))
            pieces[key] = p
    print("%-10s %6s %9s   %s" % ("place", "parts", "triangles", "fixe ouvrant libre rechange | nanite | exact boite convexe aucune"))
    for l in PLACES:
        P = [p for p in pieces.values() if p["lieu"] == l]
        if not P:
            continue
        t = sum(p["geo"]["tris"] for p in P if p["genre"] != "rechange"); k = lambda f: sum(map(f, P))
        print("%-10s %6d %9d   %s | %d | %s" % (l, len(P), t, " ".join("%d" % k(lambda p: p["genre"] == g) for g in ("fixe", "ouvrant", "libre", "rechange")), k(lambda p: p["nanite"]), " ".join("%d" % k(lambda p: p["collision"].startswith(c)) for c in ("exact", "boite", "convexe", "aucune"))))
        if t > LIMIT * (3 if l == "sous_sol" else 1):
            note.append("%s: %d triangles, over the limit" % (l, t))
    mats = sorted({m for p in pieces.values() for m in p["geo"]["mats"]}); lack = [m for m in mats if not os.path.exists(os.path.join(TEX, m + "_albedo.webp"))]
    print("%d parts, %d materials. Without texture (to be made in Unreal): %s" % (len(pieces), len(mats), " ".join(lack)))
    print("swaps: " + ", ".join("%s -> %s" % (n, p["remplace"]) for n, p in pieces.items() if p["genre"] == "rechange"))
    if "-v" in sys.argv:
        for n, p in pieces.items():
            print("  %-9s %-30s %-8s %6d %-10s %s%s open %.2f  %s" % (p["lieu"], n, p["genre"], p["geo"]["tris"], p["collision"], "N" if p["nanite"] else "-", "2" if p["deux_faces"] else "-", p["geo"]["open"], " ".join(p["geo"]["mats"])))
    print("\n".join(["note: " + x for x in note] + ["WRONG: " + x for x in bad]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT + ".tmp", "w", encoding="utf8") as f:
        json.dump(dict(regles=RULES, lieux={l: v[0] for l, v in PLACES.items()}, matieres=mats, pieces=pieces), f, indent=1, ensure_ascii=False)
    os.replace(OUT + ".tmp", OUT); return bool(bad)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); sys.exit(main())
