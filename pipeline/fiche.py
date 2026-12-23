"""docs/OBJETS.md, written from the delivered files themselves (glb headers and pieces.json), so it cannot drift from them.

usage: fiche.py
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures_maison import TAILLE_M, REMPLACE_M
from textures_objets import TAILLE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIEUX = (("salon", "Salon", "repère de la maison, comme `couloir.glb` : le salon va de x = -5,35 à -1,15, de y = 3,0 à 7,6, plafond à 2,85 m"),
         ("axxam", "Axxam", "repère de la maison : x de -4,3 à 3,2, y de 11,6 à 18,5, sol à z = -0,16"),
         ("objets", "Petits objets", "chacun autour de sa propre origine : le jeu les pose et les met en main"),
         ("sous_sol", "Sous-sol", "repère de la maison, sous l'étable de l'axxam"))
VITRES = {"verre_the": "verre à thé, légèrement vert", "verre_vitre": "vitre ancienne", "verre_lampe": "verre de lampe"}


def entete(p):
    with open(p, "rb") as f:
        k = struct.unpack("<5I", f.read(20))[3]; j = json.loads(f.read(k))
    lo, hi, t, m = [9e9] * 3, [-9e9] * 3, 0, set()
    for g in j["meshes"]:
        for q in g["primitives"]:
            a = j["accessors"][q["attributes"]["POSITION"]]; b, c = a["min"], a["max"]; b, c = (b[0], -c[2], b[1]), (c[0], -b[2], c[1])      # glTF is Y up
            lo = [min(x, y) for x, y in zip(lo, b)]; hi = [max(x, y) for x, y in zip(hi, c)]; t += j["accessors"][q["indices"]]["count"] // 3; m.add(j["materials"][q["material"]]["name"])
    return lo, hi, t, sorted(m)


def nb(x, d=2):
    return ("%.*f" % (d, x + 0.0)).replace("-0.00", "0.00") if d == 2 else "%.*f" % (d, x + 0.0)


def mouvement(v):
    if v["genre"] != "ouvrant":
        return "—"
    a = v["axe"]; ax = {(1, 0, 0): "x", (0, 1, 0): "y", (0, 0, 1): "z"}.get(tuple(abs(round(c)) for c in a)) if max(abs(c) for c in a) > .999 else None
    ax = ("-" if min(a) < -.5 else "+") + ax if ax else "(%s)" % " ".join("%.2f" % c for c in a)
    return "tourne autour de %s, de 0 à %g°" % (ax, v["course"]) if v["unite"] == "degres" else "glisse le long de %s, de 0 à %g cm" % (ax, round(v["course"] * 100, 1))


def main():
    tout, corps, sols = set(), [], {}
    for l, titre, repere in LIEUX:
        d = os.path.join(ROOT, "game/assets/models", l); p = os.path.join(d, "pieces.json")
        if not os.path.exists(p):
            continue
        J = json.load(open(p, encoding="utf-8")); H = {k: entete(os.path.join(d, k + ".glb")) for k in J}; tot = sum(h[2] for h in H.values()); par = {}
        for k, v in J.items():
            par.setdefault(v["objet"], []).append(k)
        corps += ["## %s" % titre, "", "`game/assets/models/%s/` : %d fichiers, %s triangles. Limites et origines en mètres, axes de Blender, %s." % (l, len(J), format(tot, ",").replace(",", " "), repere), ""]
        corps += ["| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |", "|---|---|---|---|---|---|---|---|---|---|"]; notes = []
        for ob in par:
            for k in sorted(par[ob], key=lambda n: (J[n]["genre"] != "fixe", n)):
                v = J[k]; lo, hi, t, m = H[k]; o = v["origine"]; tout |= set(m); a = [x + y for x, y in zip(lo, o)]; b = [x + y for x, y in zip(hi, o)]
                corps.append("| `%s` | %s | %s | %s | %s | %d | %s | %s | %s | %s |" % (k, v["genre"], "0 0 0" if not any(o) else " ".join(nb(x, 3) for x in o), " ".join(nb(x) for x in a), " ".join(nb(x) for x in b), t, mouvement(v), "—" if not v["masse"] else ("%g kg" % v["masse"]).replace(".", ","), v["son"], ", ".join(m)))
                if v["note"]:
                    notes.append("- `%s` : %s." % (k, v["note"].rstrip(".")))
        corps += [""] + (["Notes :", ""] + notes + [""] if notes else [])
    neuf = [m for m in TAILLE_M if m in tout]; vieux = sorted(m for m in tout if m in TAILLE); unis = sorted(m for m in tout if m not in TAILLE_M and m not in TAILLE and m not in VITRES and not os.path.exists(os.path.join(ROOT, "game/assets/textures", m + "_albedo.webp")) and not m.startswith("photo"))
    t = ["# Objets de la maison", "", "Écrit par `python pipeline/fiche.py`, d'après les fichiers livrés. Images dans `media/objets/`. Le couloir a sa propre fiche : `docs/OBJETS_COULOIR.md`.", "", "**Rien n'a encore été essayé dans Unreal.**", "",
         "## Importer", "", "- Un `.glb` = une pièce, sans image : le nom du matériau désigne la texture. Mètres, Y vers le haut dans le fichier, standard glTF.", "- Poser chaque pièce à l'origine indiquée, sans rotation ni échelle. Origine `0 0 0` : les sommets sont déjà dans le repère de la maison.",
         "- Unreal est en centimètres et main gauche : une position (x y z) de Blender devient (100x, -100y, 100z), et l'angle d'une rotation autour de z change de signe.", "- **fixe** : ne bouge pas. **ouvrant** : origine sur la charnière ou la glissière ; l'axe et la course sont dans les axes de Blender, 0 = fermé, tel que livré. **libre** : peut se prendre ou tomber ; origine au centre.",
         "- Pas de maillage de collision dans les fichiers. Masses approximatives. Tout est aussi dans `pieces.json`, à côté des modèles.", "",
         "## Matières à ajouter dans Unreal", "", "Fichiers `game/assets/textures/<nom>_{albedo,normal,orm}.webp`, relief OpenGL (inverser le vert). Les UV sont à l'échelle : une répétition = une unité d'UV. L'usure est déjà peinte.", "", "| Matière | Remplace dans la maquette | Taille | Une répétition couvre |", "|---|---|---|---|"]
    for m in neuf:
        r, pose, n = REMPLACE_M[m]; t.append("| `%s` | %s | %d | %s |" % (m, r, n, "posée une fois, UV de 0 à 1" if pose else ("%g m" % TAILLE_M[m]).replace(".", ",")))
    t += ["", "Matières du couloir réutilisées : %s." % ", ".join("`%s`" % m for m in vieux), "", "Matières transparentes, à faire dans Unreal : %s." % ", ".join("`%s` (%s)" % (m, VITRES[m]) for m in sorted(tout & set(VITRES))) if tout & set(VITRES) else "", "", "Matières unies, sans texture : %s." % ", ".join("`%s`" % m for m in unis), ""]
    if "ecran" in tout:
        t += ["`ecran` garde des UV de 0 à 1 : le jeu y affiche la neige.", ""]
    with open(os.path.join(ROOT, "docs/OBJETS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(t + corps).rstrip() + "\n")
    print("docs/OBJETS.md :", sum(1 for c in corps if c.startswith("| `")), "pieces ;", len(neuf), "matieres nouvelles ; unies :", " ".join(unis))


if __name__ == "__main__":
    main()
