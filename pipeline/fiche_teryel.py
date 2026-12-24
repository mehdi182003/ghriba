"""docs/TERYEL.md: the third Teryel, written from teryel_v3.glb and from the movements themselves.

usage: fiche_teryel.py
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mouvements

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD = os.path.join(ROOT, "game/assets/models")
SONS = {"attente": "rale, souffle", "marche": "pas_nu, etoffe, collier", "ecoute": "grogne, os_craque", "traque": "griffes_mur, rale", "course": "pas_nu, poursuite_boucle", "quatre_pattes": "main_sol, rampe_plafond_boucle", "recule": "pas_nu, rale", "demi_tour": "os_craque_6",
        "renifle": "renifle", "cherche": "grogne, souffle", "colle_oreille": "souffle, griffes_bois", "passe_cachette": "cachette_boucle, renifle, os_craque", "sous_lit": "main_sol, griffes_mur_2, souffle", "ouvre_armoire": "griffes_bois, cri_teryel", "main_porte": "souffle", "saisie": "cri_teryel",
        "jaillit": "sursaut, cri_teryel", "griffe": "griffes_bois", "tue": "souffle_proche_boucle, puis silence", "brulee": "cri_brulee", "cri": "cri_teryel", "bloquee": "souffle, grogne", "se_deplie": "se_deplie", "descend_plafond": "chute_plafond, os_craque_6", "recule_noir": "disparait", "s_effondre": "s_effondre",
        "tissage": "berceuse_boucle", "tissage_vu": "silence, puis os_craque", "mange": "mange", "berce": "berceuse_boucle", "tinte": "bracelets de la maquette", "imite": "voix de la grand-mère", "traine": "robe_traine_boucle"}


def lire(n):
    with open(os.path.join(MOD, n), "rb") as f:
        k = struct.unpack("<5I", f.read(20))[3]; j = json.loads(f.read(k))
    T = {}
    for g in j["meshes"]:
        for q in g["primitives"]:
            m = j["materials"][q["material"]]["name"]; T[m] = T.get(m, 0) + j["accessors"][q["indices"]]["count"] // 3
    return j, T


fr = lambda x, d=1: ("%.*f" % (d, x)).replace(".", ","); mille = lambda n: format(n, ",").replace(",", " ")


def main():
    from PIL import Image
    j, T = lire("teryel_v3.glb"); b, Tb = lire("teryel_v3_bracelets.glb"); os_ = [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]; e = [k for k in os_ if k.startswith("e_")]; an = {a["name"] for a in j["animations"]}
    t = ["# Teryel, troisième version", "", "Écrit par `python pipeline/fiche_teryel.py`, d'après le fichier livré. **Rien n'a été essayé dans Unreal.** Films et images des scènes : `media/scenes/`.", "",
         "Le visage validé, les 52 os d'origine et les noms `attente`, `marche`, `saisie`, `tissage` n'ont pas changé. Ce qui est nouveau : des jambes et des bras entiers sous la robe, %d mouvements, et une robe qui bouge vraiment." % len(an), "",
         "## Fichiers", "", "| Fichier | Contenu |", "|---|---|", "| `game/assets/models/teryel_v3.glb` | corps, robe, fouta, collier : %s triangles, %d os, %d animations à %d images/s |" % (mille(sum(T.values())), len(os_), len(an), mouvements.IPS if hasattr(mouvements, "IPS") else 30),
         "| `game/assets/models/teryel_v3_bracelets.glb` | bracelets volés, sur le même squelette : %s triangles. À montrer ou cacher selon l'histoire |" % mille(sum(Tb.values())), "| `teryel_v2_cheveux*.abc` | cheveux (Groom), inchangés |", "",
         "| Matière | Triangles | Texture |", "|---|---|---|"]
    for m, n in {**T, **Tb}.items():
        p = os.path.join(ROOT, "game/assets/textures", m + "_albedo.webp"); t.append("| `%s` | %s | %s |" % (m, mille(n), "%d px" % Image.open(p).size[0] if os.path.exists(p) else "matière commune, voir `docs/OBJETS.md`"))
    t += ["", "## La robe", "", "- Chaque mouvement a été calculé avec un vrai tissu (gravité, plis, chocs contre le corps, le sol et les meubles). Le résultat est porté par %d os supplémentaires, dont le nom commence par `e_` : %d pour la robe et la fouta, %d par manche." % (len(e), sum(k.startswith("e_jupe") for k in e), sum(k.startswith("e_mancheL") for k in e)),
          "- Dans Unreal, **ne pas ajouter Chaos Cloth par-dessus** : la robe est déjà dans l'animation, sans coût de calcul.", "- Les os `e_` n'obéissent qu'à l'animation. En cas de mélange de deux animations (Blend), 0,15 à 0,25 s suffisent ; au-delà la robe paraît molle.", "- Pour un geste ajouté dans Unreal (regard vers le joueur, main posée par IK), ne toucher que la tête, le cou et les bras.", "",
          "## Les cheveux", "", "Ils sont simulés par le Groom d'Unreal, pas par l'animation. Pour retrouver ce que montrent les films :", "", "- attacher les trois Grooms à l'os `head` ; épaisseur 0,08 mm à la racine, 0,03 mm à la pointe ;", "- activer la simulation, gravité normale, amortissement assez fort (cheveux gras et lourds), collision avec un Physics Asset : tête, cou, buste, épaules, bras ;", "- la première seconde après une apparition, réinitialiser la simulation (`Reset Simulation`), sinon ils traversent la pièce.", "",
          "## Les mouvements", "", "- La racine (`root`) avance avec le corps : activer **Root Motion**. Elle regarde vers -Y dans Blender ; « avance » est la distance parcourue pendant le mouvement.", "- « Boucle » : le début et la fin se raccordent.", "- Les distances aux objets sont dans la description : les respecter, sinon les mains passent à travers.", "",
          "| Nom | Durée | Avance | Vitesse | Ce qu'elle fait | Sons (`docs/SONS.md`) |", "|---|---|---|---|---|---|"]
    for c, v in mouvements.CLIPS.items():
        if c not in an:
            print("ABSENT DU FICHIER :", c); continue
        a = mouvements.jouer(c); d = a.P["root"][-1] - a.P["root"][0]; s = (a.n - 1) / 30; R = a.G["root"][-1] @ a.G["root"][0].T; ang = round(float(np.degrees(np.arctan2(R[1, 0], R[0, 0])))); l = float(-d[1])
        t.append("| `%s`%s | %s s | %s | %s | %s | %s |" % (c, " (boucle)" if v["boucle"] else "", fr(s), (fr(l, 2) + " m" if abs(l) > .02 else "tourne de %d°" % abs(ang) if abs(ang) > 5 else "—"), fr(abs(l) / s, 2) + " m/s" if abs(l) > .02 and v["boucle"] else "—", v["note"], SONS.get(c, "—")))
    t += ["", "## Scènes prêtes", "", "Réglées et filmées dans `pipeline/scenes_teryel.py` : positions, œil du joueur, lumières et sons y sont écrits. Repère de la maison, en mètres.", "",
          "| Scène | Mouvement | Racine de Teryel | À prévoir dans Unreal |", "|---|---|---|---|",
          "| Caché dans le placard du couloir | `passe_cachette` | (-0,125 ; 9,35) | `cachettes/placard_lattes`, portes fermées. Elle s'arrête devant la fente à 7,3 s, repart à 9,5 s. Si le joueur bouge ou souffle à ce moment, enchaîner sur `ouvre_armoire` |",
          "| Elle disparaît à reculons | `recule_noir` | à 2,8 m du joueur | lampe torche seule ; éteindre la torche 0,3 s à la fin, la rallumer sur un couloir vide |",
          "| Il ne reste que la robe | `s_effondre` | à 2,2 m du joueur | à **0,42 s**, cacher toutes les matières sauf `teryel_robe`, `teryel_fouta` et les bijoux, et cacher les cheveux |",
          "| Au plafond | `descend_plafond` | à 1,1 m du joueur | plafond à 2,85 m ; un craquement au-dessus fait lever la torche |",
          "| Caché sous le lit | `sous_lit` | (-4,22 ; 9,72) | lit de la chambre ; le joueur est à plat ventre en (-4,18 ; 8,46), l'œil à 13 cm du sol. La main part à 4,9 s |", "",
          "Pour qu'elles gardent leur force : une seule fois chacune dans le jeu, jamais deux de suite, et une à deux secondes de silence juste avant.", "",
          "## À vérifier à l'import", "", "- qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh ;", "- que les %d os sont tous là (limite par défaut de 256 par section : ça passe) ;" % len(os_), "- la fluidité : %s triangles, c'est beaucoup pour 4 Go. Activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail ;" % mille(sum(T.values())),
          "- la peau : Subsurface Profile pour `teryel_tete`, `teryel_main`, `teryel_pied`, `teryel_jambe`, `teryel_bras` ;", "- la robe et la fouta : Masked et Two Sided.", ""]
    with open(os.path.join(ROOT, "docs/TERYEL.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(t))
    print("docs/TERYEL.md :", len(an), "animations,", len(os_), "os,", sum(T.values()), "triangles")


if __name__ == "__main__":
    main()
