"""docs/TERYEL.md: the fourth Teryel, written from teryel_v4.glb and from the movements themselves.

usage: fiche_teryel.py
"""
import json, os, re, struct, sys
os.environ["TERYEL"] = "4"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mouvements, passages

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD = os.path.join(ROOT, "game/assets/models")
SONS = {"attente": "rale, souffle", "marche": "pas_nu, etoffe, collier", "ecoute": "grogne, os_craque", "traque": "griffes_mur, rale", "course": "pas_nu, poursuite_boucle", "quatre_pattes": "main_sol, rampe_plafond_boucle", "recule": "pas_nu, rale", "demi_tour": "os_craque_6",
        "renifle": "renifle", "cherche": "grogne, souffle", "colle_oreille": "souffle, griffes_bois", "passe_cachette": "cachette_boucle, renifle, os_craque", "sous_lit": "main_sol, griffes_mur_2, souffle", "ouvre_armoire": "griffes_bois, cri_teryel", "main_porte": "souffle", "saisie": "cri_teryel",
        "jaillit": "sursaut, cri_teryel", "griffe": "griffes_bois", "tue": "souffle_proche_boucle, puis silence", "brulee": "cri_brulee", "cri": "cri_teryel", "bloquee": "souffle, grogne", "se_deplie": "se_deplie", "descend_plafond": "chute_plafond, os_craque_6", "recule_noir": "disparait", "s_effondre": "s_effondre",
        "tissage": "berceuse_boucle", "tissage_vu": "silence, puis os_craque", "mange": "mange", "berce": "berceuse_boucle", "tinte": "bracelets de la maquette", "imite": "voix de la grand-mère", "traine": "robe_traine_boucle",
        "passe_porte_lent": "griffes_bois, souffle, os_craque", "passe_porte_chasse": "griffes_bois, os_craque, poursuite_boucle", "passe_porte_ancienne": "griffes_bois, souffle, os_craque, etoffe", "passe_ancienne_chasse": "griffes_bois, os_craque", "plie_porte": "griffes_bois, renifle, souffle, main_sol"}
G = 1.2                                                                          # the file is written 1.2 times the size the movements are told in


def lire(n):
    with open(os.path.join(MOD, n), "rb") as f:
        k = struct.unpack("<5I", f.read(20))[3]; j = json.loads(f.read(k))
    T = {}
    for g in j["meshes"]:
        for q in g["primitives"]:
            m = j["materials"][q["material"]]["name"]; T[m] = T.get(m, 0) + j["accessors"][q["indices"]]["count"] // 3
    return j, T


def grandir(note):
    """The distances told in a movement, at her real size."""
    def f(m):
        v = float(m[1].replace(",", ".")) * G; u = m[2]
        return ("%.2f m" % (v / 100) if v >= 100 else "%d cm" % round(v)).replace(".", ",") if u == "cm" else ("%.2f %s" % (v, u)).replace(".", ",")
    return re.sub(r"(\d+(?:,\d+)?) (cm|m/s|m)\b", f, note)


fr = lambda x, d=1: ("%.*f" % (d, x)).replace(".", ","); mille = lambda n: format(n, ",").replace(",", " ")


def main():
    from PIL import Image
    j, T = lire("teryel_v4.glb"); b, Tb = lire("teryel_v4_bracelets.glb"); os_ = [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]; e = [k for k in os_ if k.startswith("e_")]; an = {a["name"] for a in j["animations"]}
    t = ["# Teryel, quatrième version", "", "Écrit par `python pipeline/fiche_teryel.py`, d'après le fichier livré. **Rien n'a été essayé dans Unreal.** Images : `media/teryel/`. Dans `media/scenes/`, `porte.mp4` la montre telle qu'elle est ; les autres films montrent encore la troisième version : les gestes et les places sont les mêmes, pas la carrure.", "",
         "Demande de Mehdi : plus grande, plus imposante, jamais élégante. Elle mesure **2,35 m**, épaules et dos larges, nuque épaisse, bras et doigts longs, mains fortes. Le visage validé, les 52 os d'origine et les noms des mouvements n'ont pas changé. La robe a été recalculée sur ce corps pour les %d mouvements." % len(an), "",
         "## Passer de la troisième à la quatrième", "",
         "- **L'échelle est déjà dans le fichier : mettre l'acteur, les cheveux et les bijoux à 1,0.** Les 1,2 de `build_teryel.S` ne servent plus à agrandir le corps.",
         "- **Garder 1,2 pour les distances réglées sur la troisième** (`CATCH`, `STAND`, places des cachettes, vitesses) : la quatrième fait les mêmes gestes, 1,2 fois plus grands. Les distances de cette fiche sont déjà à la bonne taille.",
         "- **Enlever l'élargissement par les os** (épaules, bras, mains) et le retournement des yeux à l'import : c'est fait dans le modèle.",
         "- Les pieds, les mains et les ongles s'arrêtent au sol dans le fichier. Le recalage au sol fait à l'import devrait devenir inutile : comparer avant de l'enlever.", "",
         "## Fichiers", "", "| Fichier | Contenu |", "|---|---|", "| `game/assets/models/teryel_v4.glb` | corps, robe, fouta, collier : %s triangles, %d os, %d animations à 30 images/s |" % (mille(sum(T.values())), len(os_), len(an)),
         "| `game/assets/models/teryel_v4_bracelets.glb` | bracelets volés, sur le même squelette : %s triangles. À montrer ou cacher selon l'histoire |" % mille(sum(Tb.values())),
         "| `teryel_v4_cheveux.abc`, `_gris.abc`, `_laine.abc` | cheveux (Groom) pour l'ensemble : mèches larges et grasses, belles à partir d'un mètre |", "| `teryel_v4_cheveux_pres.abc`, `teryel_v4_cheveux_pres_gris.abc` | cheveux pour les gros plans (capture, `tue`, `passe_cachette`) : mèches fines, écartées du visage. Remplacent les deux premiers à moins d'un mètre ; `_laine` reste |", "",
         "| Matière | Triangles | Texture |", "|---|---|---|"]
    for m, n in {**T, **Tb}.items():
        p = os.path.join(ROOT, "game/assets/textures", m + "_albedo.webp"); t.append("| `%s` | %s | %s |" % (m, mille(n), "%d px" % Image.open(p).size[0] if os.path.exists(p) else "matière commune, voir `docs/OBJETS.md`"))
    t += ["", "## La robe", "", "- Chaque mouvement a été calculé avec un vrai tissu (gravité, plis, chocs contre le corps, le sol, les meubles et les encadrements). Le résultat est porté par %d os supplémentaires, dont le nom commence par `e_` : %d pour la robe et la fouta, %d par manche." % (len(e), sum(k.startswith("e_jupe") for k in e), sum(k.startswith("e_mancheL") for k in e)),
          "- Dans Unreal, **ne pas ajouter Chaos Cloth par-dessus** : la robe est déjà dans l'animation, sans coût de calcul.", "- Les os `e_` n'obéissent qu'à l'animation. En cas de mélange de deux animations (Blend), 0,15 à 0,25 s suffisent ; au-delà la robe paraît molle.", "- Pour un geste ajouté dans Unreal (regard vers le joueur, main posée par IK), ne toucher que la tête, le cou et les bras.",
          "- Textures de la robe et de la fouta : dans les fichiers du dépôt, la couleur est déjà étendue sous les trous, aucun pixel noir. Si un liseré revient, chercher du côté de la conversion ou des mipmaps.", "",
          "## Les cheveux", "", "Ils sont simulés par le Groom d'Unreal, pas par l'animation. Pour retrouver ce que montrent les images :", "", "- attacher les Grooms à l'os `head`, échelle 1,0 ; la largeur des brins est écrite dans les `.abc` en centimètres, comme Unreal la lit ;", "- la couleur n'est pas dans les fichiers (l'export de Blender ne sait pas écrire cet attribut) : une matière par fichier, noir sale, gris et laine ;",
          "- activer la simulation, gravité normale, amortissement assez fort (cheveux gras et lourds), collision avec un Physics Asset : tête, cou, buste, épaules, bras ;", "- la première seconde après une apparition, réinitialiser la simulation (`Reset Simulation`), sinon ils traversent la pièce ;", "- changer de jeu de cheveux sur une coupe ou dans le noir, jamais à vue.", "",
          "## Les portes", "", "Elle est plus haute que toutes les portes de la maison. Placer la racine en face du milieu de l'ouverture, à la distance indiquée du mur, et laisser faire le Root Motion.", "",
          "| Porte | Pour rôder | En poursuite |", "|---|---|---|",
          "| Chambre, salon (linteau 2,04 à 2,06 m) | `passe_porte_lent`, à 1,20 m | `passe_porte_chasse`, à 1,38 m |", "| Vieille maison (linteau 1,87 m, mur de 68 cm) | `passe_porte_ancienne`, à 1,20 m | `passe_ancienne_chasse`, à 1,38 m |", "| Cuisine, salle d'eau : elle n'entre pas | `plie_porte`, à 1,20 m | `plie_porte` |", "",
          "Une à deux portes lentes par partie, pas plus : c'est une scène, pas un déplacement. `passe_porte_basse` reste pour les ouvertures de 2,16 m.", "",
          "## Les mouvements", "", "- La racine (`root`) avance avec le corps : activer **Root Motion**. Elle regarde vers -Y dans Blender ; « avance » est la distance parcourue pendant le mouvement.", "- « Boucle » : le début et la fin se raccordent.", "- Les distances aux objets sont dans la description, à sa taille réelle : les respecter, sinon les mains passent à travers.", "",
          "| Nom | Durée | Avance | Vitesse | Ce qu'elle fait | Sons (`docs/SONS.md`) |", "|---|---|---|---|---|---|"]
    for c, v in mouvements.CLIPS.items():
        if c not in an:
            print("ABSENT DU FICHIER :", c); continue
        a = mouvements.jouer(c); d = (a.P["root"][-1] - a.P["root"][0]) * G; s = (a.n - 1) / 30; R = a.G["root"][-1] @ a.G["root"][0].T; ang = round(float(np.degrees(np.arctan2(R[1, 0], R[0, 0])))); l = float(-d[1]); n = v["note"] if c in PORTES else grandir(v["note"])
        t.append("| `%s`%s | %s s | %s | %s | %s | %s |" % (c, " (boucle)" if v["boucle"] else "", fr(s, 2), (fr(l, 2) + " m" if abs(l) > .02 else "tourne de %d°" % abs(ang) if abs(ang) > 5 else "—"), fr(abs(l) / s, 2) + " m/s" if abs(l) > .02 and v["boucle"] else "—", n, SONS.get(c, "—")))
    dep = -float(mouvements.jouer("passe_cachette").P["root"][0][1]) * G
    t += ["", "## Scènes prêtes", "", "Réglées et filmées dans `pipeline/scenes_teryel.py` avec la troisième version : positions, œil du joueur, lumières et sons y sont écrits. Repère de la maison, en mètres. Avec la quatrième, reculer la racine de 20 % depuis le point que ses mains touchent, comme le fait déjà `build_traque.py`.", "",
          "| Scène | Mouvement | Racine de Teryel (troisième version) | À prévoir dans Unreal |", "|---|---|---|---|",
          "| Caché dans le placard du couloir | `passe_cachette` | (-0,125 ; 9,35) | `cachettes/placard_lattes`, portes fermées. **Le mouvement commence %s m derrière la racine annoncée** : elle arrive, s'arrête devant la fente à 7,3 s, repart à 9,5 s. Si le joueur bouge ou souffle à ce moment, enchaîner sur `ouvre_armoire` |" % fr(abs(dep), 2),
          "| Elle disparaît à reculons | `recule_noir` | à 2,8 m du joueur | lampe torche seule ; éteindre la torche 0,3 s à la fin, la rallumer sur un couloir vide |",
          "| Il ne reste que la robe | `s_effondre` | à 2,2 m du joueur | à **0,42 s**, cacher toutes les matières sauf `teryel_robe`, `teryel_fouta` et les bijoux, et cacher les cheveux |",
          "| Au plafond | `descend_plafond` | à 1,1 m du joueur | plafond de la maison à 2,85 m : garder l'acteur 32 cm plus bas (`DROP`), les pieds disparaissent dans le plafond ; un craquement au-dessus fait lever la torche |",
          "| Caché sous le lit | `sous_lit` | (-4,22 ; 9,72) | lit de la chambre ; le joueur est à plat ventre en (-4,18 ; 8,46), l'œil à 13 cm du sol. La main part à 4,9 s |", "",
          "Pour qu'elles gardent leur force : une seule fois chacune dans le jeu, jamais deux de suite, et une à deux secondes de silence juste avant.", "",
          "## À vérifier à l'import", "", "- qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh ;", "- que les %d os sont tous là (limite par défaut de 256 par section : ça passe) ;" % len(os_), "- la fluidité : %s triangles, comme la troisième. Activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail ;" % mille(sum(T.values())),
          "- la peau : Subsurface Profile pour `teryel_tete`, `teryel_main`, `teryel_pied`, `teryel_jambe`, `teryel_bras` ;", "- la robe et la fouta : Masked et Two Sided.", ""]
    with open(os.path.join(ROOT, "docs/TERYEL.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(t))
    print("docs/TERYEL.md :", len(an), "animations,", len(os_), "os,", sum(T.values()), "triangles ; passe_cachette part a", dep)


PORTES = ("passe_porte_lent", "passe_porte_chasse", "passe_porte_ancienne", "passe_ancienne_chasse", "plie_porte")

if __name__ == "__main__":
    main()
