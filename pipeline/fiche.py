"""docs/OBJETS.md, written from the delivered files themselves (glb headers and pieces.json), so it cannot drift from them.

usage: fiche.py
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textures_sous_sol, textures_cuisine, textures_cour, textures_chambre, textures_eau, textures_facade, textures_vegetal, textures_tissus, textures_mare, imprimes, textures_moulin, textures_source, textures_enigmes, textures_foret, textures_ecole                      # they register their materials
from textures_maison import TAILLE_M, REMPLACE_M
from textures_objets import TAILLE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIEUX = (("salon", "Salon", "repère de la maison, comme `couloir.glb` : le salon va de x = -5,35 à -1,15, de y = 3,0 à 7,6, plafond à 2,85 m"),
         ("axxam", "Axxam", "repère de la maison : x de -4,3 à 3,2, y de 11,6 à 18,5, sol à z = -0,16"),
         ("cuisine", "Cuisine", "repère de la maison, à droite du couloir : x de 1,26 à 4,56, y de 0 à 3,60, sol à z = 0, plafond à 2,85 m"),
         ("cachettes", "Cachettes", "repère de la maison : placard à lattes du couloir, contre le mur de droite, juste après la fenêtre"),
         ("cour", "Cour", "repère de la maison : x de 1,27 à 7,25, y de 3,90 à 11,08, sol vers z = -0,15 ; à ciel ouvert"),
         ("chambre", "Chambre de Nna Tassadit", "repère de la maison, à gauche du couloir : x de -5,35 à -1,15, y de 7,80 à 10,85, sol à z = 0, plafond à 2,85 m"),
         ("salle_eau", "Salle d'eau", "repère de la maison, au fond de la cour à droite : x de 4,76 à 7,05, y de 1,55 à 3,60, sol à z = 0 en pente vers la grille, plafond à 2,80 m"),
         ("facade", "Façade et rue", "repère de la maison : façade en y = -0,24, rue de x = -13,2 à 18,6 et de y = -6,2 à -0,24, vers z = -0,40 ; ruelle du portail à droite, jusqu'à y = 13,4"),
         ("dehors", "Dehors", "repère de la maison ; commun à la rue, à la cour et aux fenêtres : pente, arbres, montagnes, ciel"),
         ("objets", "Petits objets", "chacun autour de sa propre origine : le jeu les pose et les met en main"),
         ("sous_sol", "Sous-sol", "repère de la maison, sous l'étable de l'axxam"),
         ("moulin", "Moulin à huile", "**repère propre au moulin** : salle de x = 0 à 9,6 et de y = 0 à 5,8, sol à z = 0, faîte à 4,50 m ; aire devant la porte jusqu'à y = -6 ; terrain jusqu'à 124 m autour"),
         ("arbres", "Arbres et buissons", "chacun autour de son pied. **À répéter, pas à poser une fois** : les places sont dans `arbres/poses.json`, le mode d'emploi dans `docs/LIEUX.md`, « Les arbres en volume »"),
         ("source", "La source (*tala*)", "**repère propre à la source** : parvis à z = 0, origine au milieu, au pied des arcs ; voûte de y = 0 à 4,2, parvis de y = 0 à -5, roche derrière"),
         ("foret", "La forêt de l'Akfadou", "**repère propre à la forêt** : origine au pied de la porte du milieu, clairière à z = 0, falaise vers +y ; le sentier arrive de y = -62. Les grands arbres répétés sont dans `arbres/poses.json`, lieu `foret`"),
         ("ecole", "L'école d'Ighil", "**repère propre à l'école** : classe de x = 0 à 8,6 et de y = 0 à 6,2, sol à z = 0, tableau en x = 0 ; réserve de x = -1,90 à -0,22 ; cour vers -y. Les arbres sont dans `arbres/poses.json`, lieu `ecole`"))
ZONES = (("escalier, silos et galerie", lambda y, z: y < 28.9 and z > -5.9 or y < 19.5), ("ossuaire", lambda y, z: y >= 28.9 and z > -5.9), ("descente et garde-manger", lambda y, z: z <= -5.9))
AUSSI = (("noir", "noir_use"), ("fil", "coton_file"), ("miroir", "miroir_pique"), ("verre", "vitre_sale"), ("ampoule", "ampoule_poudree"), ("ampoule_morte", "ampoule_poudree"), ("dorure", "dorure_usee"), ("meche", "meche_brulee"))
SPECIAL = {"feuilles_sol": "découpée par l'alpha (Masked), deux faces, sans collision", "sentier_foret": "bande qui suit le sentier : V va le long du chemin, U en travers ; ne pas décaler",
           "papiers_foret": "planche : panneau et carnet du garde", "papiers_ecole": "planche : registre, plan de la classe, alphabet, horaire, cahiers", "carte_algerie": "un seul dessin, celui de la carte murale",
           "pochoir_ecole": "découpée par l'alpha (Masked) : nom de l'école, marelle et toise, posés à 1 mm du support ; sans ombre portée, ou en Decal", "tableau_efface": "un seul dessin : les trois panneaux du tableau, quatre mots effacés", "tableau_complet": "même tableau, mêmes UV, les quatre mots revenus : peut se fondre dans `tableau_efface`",
           "ardoises_ecole": "planche de onze ardoises écrites ; les lignes de la craie sont dans l'albedo et la rugosité", "ecole_bas": "peinture verte du bas des murs : V est la hauteur, ne pas décaler", "ecole_haut": "enduit du haut des murs : V est la hauteur, ne pas décaler",
           "peau_berrak": "un peu de Subsurface aide ; pas de reflet franc", "couverture_berrak": "laine tissée, deux faces : cocher Two Sided", "tablier_rose": "coton léger, deux faces", "tablier_bleu": "coton léger, deux faces", "salon_platre": "V est la hauteur : (z - 1,35) / 2, l'humidité est peinte sous le plafond ; ne pas décaler", "moulin_mur": "V est la hauteur (0 à 1,9 m) ; image deux fois plus large que haute, 4 m sur 2 m", "chaux_source": "V est la hauteur (0 à 2 m) ; image deux fois plus large que haute, 4 m sur 2 m", "empreintes_moulin": "découpée par l'alpha (Masked), deux faces ; mieux en Decal", "comptes_moulin": "découpée par l'alpha (Masked), deux faces ; mieux en Decal", "meule_flanc": "disque posé une fois, centre au milieu de l'image", "scourtin": "disque posé une fois, **opaque** : la tresse est découpée dans le modèle", "scourtin_cheveux": "même chose que `scourtin`, opaque", "huile_neuve": "liquide : rugosité presque nulle, faire défiler V le long du filet", "huile_rance": "liquide épais : rugosité faible, reflets nets", "jus_olive": "liquide : comme `huile_neuve`", "peau_mulet": "cuir sec : tissu fin par endroits, cocher Two Sided", "toron_alfa": "V suit le toron : ne pas projeter autrement", "tresse_huile": "V suit la tranche du scourtin", "capillaire": "découpée par l'alpha (Masked), deux faces ; un peu de Subsurface (Two Sided Foliage)", "cresson": "découpée par l'alpha (Masked), deux faces, à plat sur l'eau", "laurier_rose": "découpée par l'alpha (Masked), deux faces ; Two Sided Foliage", "pas_mouilles": "alpha progressif : translucide ou Decal, avec une rugosité basse ; peut sécher en fondu", "pochoir_source": "peinture au pochoir, découpée par l'alpha ; mieux en Decal", "filet_source": "translucide. **Les stries suivent U, alors que l'eau tombe le long de V** : tourner les UV d'un quart de tour dans la matière, puis faire défiler. Laissé ainsi exprès, puisque c'est déjà compensé", "voile_mariee": "l'alpha est une transparence : Translucent, ou Masked tramé ; deux faces", "voile_noye": "l'alpha est une transparence : Translucent, ou Masked tramé ; deux faces, sans collision, ombre légère", "robe_noyee": "tissu trempé : rugosité basse déjà peinte ; cocher Two Sided", "peau_noyee": "peau mouillée : Subsurface Profile ; ne se voit qu'à travers le voile", "cheveux_noyes": "cheveux trempés : rugosité basse, V le long de la mèche", "cheveux_noyes_brins": "découpée par l'alpha (Masked), deux faces ; rugosité basse", "eau_repandue": "alpha progressif : translucide ou Decal, ne pas seuiller", "orge_noyee": "grain sous l'eau de `eau_silo`", "buee_vitre": "alpha progressif : translucide ou Decal, opacité à faire monter en fondu", "buee_cuisine": "comme `buee_vitre`, posée une fois ; le texte doit se lire de l'intérieur", "buee_miroir": "comme `buee_vitre`, posée une fois", "mousse_source": "un peu de Subsurface aide", "fond_source": "sous l'eau : la nappe `eau_source_N` passe au-dessus",
           "toison_meche": "découpée par l'alpha (Masked), deux faces : les mèches bouclées du bord et du dessus de la peau de mouton", "vase_mare": "dessin unique, posé sur la mare du sous-sol : ne pas répéter", "eau_mare": "surface de la mare : à remplacer si possible par une matière d'eau (Single Layer Water), en gardant l'albedo pour l'écume", "pochoirs": "encre et peinture au pochoir, découpées par l'alpha (Masked), posées à 1 mm du support ; le relief du support doit se voir au travers, donc mieux en Decal si possible", "boue_rive": "bande de boue mouillée au bord des flaques, à 3 mm du sol : translucide ou Decal, alpha progressif ; se raccorde de gauche à droite", "coulures_facade": "voile translucide ou Decal : l'alpha est progressif, ne pas le seuiller ; se raccorde de gauche à droite", "feuilles_vigne": "découpée par l'alpha (Masked), modèle Two Sided Foliage : un peu de lumière passe au travers", "plantes_sauvages": "découpée par l'alpha (Masked), modèle Two Sided Foliage", "lierre": "découpée par l'alpha (Masked), deux faces", "arbres_loin": "découpée par l'alpha (Masked), modèle Two Sided Foliage : à contre-jour, un peu de lune doit traverser, sinon les arbres sont noirs ; ombre déjà peinte dans le feuillage", "griffures": "transparente par l'alpha, posée à 1 mm de la porte ; peut devenir un Decal", "cheveux_trempes": "découpée par l'alpha (Masked), deux faces ; rugosité basse, ils sont mouillés", "toile_bain": "deux faces ; laisse passer la lumière : une ombre peut s'y dessiner", "feuilles_olivier": "découpée par l'alpha (Masked), deux faces ; dessous des feuilles argenté ; vent par les sommets ; Specular 0,15, sinon des rameaux entiers brillent en blanc à contre-jour (de même pour les autres feuillages)", 
           "facade_bleu": "V est la hauteur au-dessus du pied du mur : ne pas décaler, la limite du bleu est peinte à 1,10 m", "ecorce_ancienne": "V suit le tronc et les branches", "papiers_facade": "planche : plaques, enveloppes, affiche ; la nommer dans les réglages sans compression forte",
           "dentelle": "découpée par l'alpha (Masked), deux faces ; laisse passer un peu de lumière", "toile_araignee": "alpha (Translucent ou Masked), deux faces, sans collision", "mains_glace": "alpha (Translucent), à faire apparaître en fondu sur la glace", "glace_armoire": "miroir : métal 1 et rugosité presque nulle au milieu, tain mort sur les bords ; voir docs/LIEUX.md pour le reflet", "eau_flaque": "eau : transparence, reflet, rides légères", "drap_lave": "deux faces ; laisse passer un peu de lumière", "robe_fete": "deux faces", "amendil": "deux faces", "grillage_poule": "découpée par l'alpha (Masked), deux faces", "herbes_seches": "découpée par l'alpha (Masked), deux faces ; vent léger possible", "plumes_poule": "découpée par l'alpha (Masked), deux faces",
           "empreintes_boue": "empreintes de pieds nus : découpée par l'alpha, posée à 2 mm du sol ; mieux en Decal", "raquette": "peau de cactus : un peu de Subsurface aide", "four_dome": "dessin unique, déroulé depuis le sommet du four", "robe_fleurie": "tissu fin : cocher Two Sided", "drap_lave": "tissu fin : cocher Two Sided ; laisse deviner une lumière placée derrière",
           "mur_c": "matière du mur du couloir, déjà faite dans Unreal (bas peint, haut enduit) : à réutiliser telle quelle sur `couloir_mur_d_ouvert`", "toison_poil": "découpée par l'alpha de l'albedo (Masked), deux faces : neuf feuilles empilées font l'épaisseur de la toison", "paille_brins": "découpée par l'alpha (Masked), deux faces", "orge_moisie_bord": "découpée par l'alpha (Masked) : grains épars autour des tas", "cendre_fine_bord": "découpée par l'alpha (Masked) : cendre éparse autour du foyer", "cheveux_meches": "découpée par l'alpha (Masked), deux faces : mèches du nid",
           "mains_roche": "empreintes au henné : transparente par l'alpha, posée à 1 cm devant la roche ; peut devenir un Decal", "linceul": "tissu à une seule épaisseur par endroits : cocher Two Sided", "tissage_axxam": "chiffons du nid à une seule épaisseur : cocher Two Sided", "jute": "chiffons du nid à une seule épaisseur : cocher Two Sided",
           "roche_taillee": "les UV sont propres, mais une projection sur trois axes (World Aligned Texture) efface les derniers raccords", "roche_caverne": "même conseil que `roche_taillee`", "sol_caverne": "même conseil que `roche_taillee`",
           "eau_noire": "surface d'eau immobile ; à remplacer si possible par une matière d'eau (Single Layer Water)", "braise_vive": "à rendre lumineuse : l'albedo sert de couleur d'émission", "crane_ancien": "un seul dessin pour tous les crânes, UV de 0 à 1, sans répétition", "cire_use": "gagne beaucoup avec Subsurface"}
VITRES = {"verre_martele": "verre martelé des portes : laisse passer la lumière, pas la vue", "verre_vert": "verre à bouteille vert", "verre_the": "verre à thé, légèrement vert", "verre_vitre": "vitre ancienne", "verre_lampe": "verre de lampe", "the": "liquide sombre : thé dans les verres, huile dans les lampes"}


def entete(p):
    with open(p, "rb") as f:
        k = struct.unpack("<5I", f.read(20))[3]; j = json.loads(f.read(k))
    lo, hi, t, m = [9e9] * 3, [-9e9] * 3, 0, set()
    for g in j["meshes"]:
        for q in g["primitives"]:
            a = j["accessors"][q["attributes"]["POSITION"]]; b, c = a["min"], a["max"]; b, c = (b[0], -c[2], b[1]), (c[0], -b[2], c[1])      # glTF is Y up
            lo = [min(x, y) for x, y in zip(lo, b)]; hi = [max(x, y) for x, y in zip(hi, c)]; t += j["accessors"][q["indices"]]["count"] // 3; m.add(j["materials"][q["material"]]["name"])
    return lo, hi, t, sorted(m)


def couvre(dossiers):
    """How many metres one repeat of each material really covers, measured on the delivered files: {material: metres}."""
    import glob
    import numpy as np
    D = {}; T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    for f in [f for d in dossiers for f in glob.glob(os.path.join(ROOT, "game/assets/models", d, "*.glb"))]:
        b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]
        def lire(i):
            a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a["type"]]; return np.frombuffer(B, T[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
        for m in g["meshes"]:
            for p in m["primitives"]:
                q = g["materials"][p["material"]]["name"]
                if q in TAILLE_M and not REMPLACE_M[q][1] and "TEXCOORD_0" in p["attributes"]:
                    V, U, F = lire(p["attributes"]["POSITION"]).astype(float), lire(p["attributes"]["TEXCOORD_0"]).astype(float), lire(p["indices"]).reshape(-1, 3).astype(int); s = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum(); e, h = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]; d = D.setdefault(q, [0, 0]); d[0] += s; d[1] += np.abs(e[:, 0] * h[:, 1] - e[:, 1] * h[:, 0]).sum()
    return {k: (a / max(u, 1e-12)) ** .5 for k, (a, u) in D.items()}


def nb(x, d=2):
    return ("%.*f" % (d, x + 0.0)).replace("-0.00", "0.00") if d == 2 else "%.*f" % (d, x + 0.0)


def mouvement(v):
    if v["genre"] != "ouvrant":
        return "—"
    a = v["axe"]; ax = {(1, 0, 0): "x", (0, 1, 0): "y", (0, 0, 1): "z"}.get(tuple(abs(round(c)) for c in a)) if max(abs(c) for c in a) > .999 else None
    ax = ("-" if min(a) < -.5 else "+") + ax if ax else "(%s)" % " ".join("%.2f" % c for c in a)
    return "tourne autour de %s, de 0 à %g°" % (ax, v["course"]) if v["unite"] == "degres" else "glisse le long de %s, de 0 à %g cm" % (ax, round(v["course"] * 100, 1))


def teryel():
    """Section on the second Teryel, counts read from the file."""
    d = os.path.join(ROOT, "game/assets/models"); f = lambda n: json.loads((lambda b: b[20:20 + struct.unpack("<5I", b[:20])[3]])(open(os.path.join(d, n), "rb").read())); a, b = f("teryel_v2.glb"), f("teryel_v2_bracelets.glb"); tri = lambda j: [(j["materials"][p["material"]]["name"], j["accessors"][p["indices"]]["count"] // 3) for g in j["meshes"] for p in g["primitives"]]
    from PIL import Image
    t = ["## Teryel, deuxième version", "", "L'ancienne (`teryel.glb`) reste en place. Même squelette (%d os), même pose de repos, mêmes animations : %s. Les traits du visage n'ont pas changé. Images : `media/teryel/`." % (len(a["skins"][0]["joints"]), ", ".join("`%s`" % q["name"] for q in a["animations"])), "",
         "| Fichier | Contenu |", "|---|---|", "| `teryel_v2.glb` | corps, robe, fouta, bijoux de cou : %s triangles |" % format(sum(q[1] for q in tri(a)), ",").replace(",", " "), "| `teryel_v2_bracelets.glb` | bracelets d'argent volés, sur le même squelette : **à montrer seulement après le vol**, car avant rien ne doit tinter sur elle ; %s triangles |" % format(sum(q[1] for q in tri(b)), ",").replace(",", " "),
         "| `teryel_v2_cheveux.abc` | cheveux noirs (Groom) |", "| `teryel_v2_cheveux_gris.abc` | cheveux gris (Groom) |", "| `teryel_v2_cheveux_laine.abc` | brins de laine rouge mêlés aux tresses (Groom) |", "", "| Matière | Triangles | Texture |", "|---|---|---|"]
    for m, n in tri(a):
        p = os.path.join(ROOT, "game/assets/textures", m + "_albedo.webp"); t.append("| `%s` | %d | %s |" % (m, n, "%d px, UV de 0 à 1" % Image.open(p).size[0] if os.path.exists(p) else "voir le tableau des matières"))
    return t + ["", "- Peau : modèle Subsurface Profile conseillé pour `teryel_tete`, `teryel_main` et `teryel_pied`. La rugosité est dans l'ORM.", "- `teryel_robe` et `teryel_fouta` : découpées par l'alpha de l'albedo (Masked), deux faces ; les déchirures sont dans l'alpha.",
                "- Cheveux : trois Grooms, une matière Hair par couleur, tous attachés à l'os de la tête. Les fichiers n'ont pas d'attribut `groom_width` : régler l'épaisseur dans l'asset (racine 0,08 mm, pointe 0,03 mm), sinon Unreal peut prendre 1 cm par cheveu.", "- Vérifier à l'import qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh.", "- 278 000 triangles, c'est beaucoup pour 4 Go : activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail.", ""]


def main():
    tout, corps, sols = set(), [], {}
    for l, titre, repere in LIEUX:
        d = os.path.join(ROOT, "game/assets/models", l); p = os.path.join(d, "pieces.json")
        if not os.path.exists(p):
            continue
        J = json.load(open(p, encoding="utf-8")); H = {k: entete(os.path.join(d, k + ".glb")) for k in J}; tot = sum(h[2] for h in H.values()); par = {}
        for k, v in J.items():
            par.setdefault(v["objet"], []).append(k)
        dehors = sum(H[k][2] for k in J if J[k]["genre"] == "rechange"); tot -= dehors; plus = " (sans les pièces de rechange : %d)" % dehors if dehors else ""
        if l == "sous_sol":
            Z = {n: 0 for n, _ in ZONES}
            for k, v in J.items():
                lo, hi, t, _ = H[k]; y, z = [(lo[q] + hi[q]) / 2 + v["origine"][q] for q in (1, 2)]; Z[next(n for n, f in ZONES if f(y, z))] += t
            plus += ", soit " + " ; ".join("%s %s" % (n, format(t, ",").replace(",", " ")) for n, t in Z.items())
        corps += ["## %s" % titre, "", "`game/assets/models/%s/` : %d fichiers, %s triangles%s. Limites et origines en mètres, axes de Blender, %s." % (l, len(J), format(tot, ",").replace(",", " "), plus, repere), ""]
        corps += ["| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |", "|---|---|---|---|---|---|---|---|---|---|"]; notes = []
        for ob in par:
            for k in sorted(par[ob], key=lambda n: (J[n]["genre"] != "fixe", n)):
                v = J[k]; lo, hi, t, m = H[k]; o = v["origine"]; tout |= set(m); a = [x + y for x, y in zip(lo, o)]; b = [x + y for x, y in zip(hi, o)]
                corps.append("| `%s` | %s | %s | %s | %s | %d | %s | %s | %s | %s |" % (k, v["genre"], ("0 0 0" if not any(o) else " ".join(nb(x, 3) for x in o)) + (", tournée de (%s)°" % " ".join("%g" % round(x, 2) for x in v["rotation"]) if v.get("rotation") else ""), " ".join(nb(x) for x in a), " ".join(nb(x) for x in b), t, mouvement(v), "—" if not v["masse"] else ("%g kg" % v["masse"]).replace(".", ","), v["son"], ", ".join(m)))
                if v["note"]:
                    notes.append("- `%s` : %s." % (k, v["note"].rstrip(".")))
        corps += [""] + (["Notes :", ""] + notes + [""] if notes else [])
    neuf = [m for m in TAILLE_M if m in tout]; vieux = sorted(m for m in tout if m in TAILLE); unis = sorted(m for m in tout if m not in TAILLE_M and m not in TAILLE and m not in VITRES and not os.path.exists(os.path.join(ROOT, "game/assets/textures", m + "_albedo.webp")) and not m.startswith("photo"))
    t = ["# Objets de la maison", "", "Écrit par `python pipeline/fiche.py`, d'après les fichiers livrés. Images dans `media/objets/`. Le couloir a sa propre fiche : `docs/OBJETS_COULOIR.md`.", "", "**Rien n'a encore été essayé dans Unreal.**", "",
         "## Importer", "", "- Un `.glb` = une pièce, sans image : le nom du matériau désigne la texture. Mètres, Y vers le haut dans le fichier, standard glTF.", "- Poser chaque pièce à l'origine indiquée, sans échelle, et sans rotation sauf si la colonne Origine en donne une (angles autour de x, y puis z, axes de Blender). Origine `0 0 0` : les sommets sont déjà dans le repère de la maison.",
         "- Unreal est en centimètres et main gauche : une position (x y z) de Blender devient (100x, -100y, 100z), et l'angle d'une rotation autour de z change de signe.", "- **fixe** : ne bouge pas. **ouvrant** : origine sur la charnière ou la glissière ; l'axe et la course sont dans les axes de Blender, 0 = fermé, tel que livré. **libre** : peut se prendre ou tomber ; origine au centre, sauf pour ce qui pend (au point d'accroche). **rechange** : remplace une autre pièce à un moment du jeu, ne pas poser les deux.",
         "- Pas de maillage de collision dans les fichiers. Masses approximatives. Tout est aussi dans `pieces.json`, à côté des modèles.", "",
         "## Matières à ajouter dans Unreal", "", "Fichiers `game/assets/textures/<nom>_{albedo,normal,orm}.webp`, relief OpenGL (inverser le vert). Les UV sont à l'échelle : une répétition = une unité d'UV. L'usure est déjà peinte.", "", "| Matière | Remplace dans la maquette | Taille | Une répétition couvre |", "|---|---|---|---|"]
    reel = couvre([l for l, _, _ in LIEUX]); dit = lambda m: (lambda d, r: d if r is None or .8 < r / d < 1.25 else float("%.2g" % r))(TAILLE_M[m] or 1, reel.get(m))
    for m in neuf:
        r, pose, n = REMPLACE_M[m]; t.append("| `%s` | %s | %d | %s |" % (m, r, n, "posée une fois, UV de 0 à 1" if pose else ("%g m" % dit(m)).replace(".", ",")))
    t += ["", "Matières du couloir réutilisées : %s." % ", ".join("`%s`" % m for m in vieux), "", "Matières transparentes, à faire dans Unreal : %s." % ", ".join("`%s` (%s)" % (m, VITRES[m]) for m in sorted(tout & set(VITRES))) if tout & set(VITRES) else "", "", "Matières unies, sans texture : %s." % ", ".join("`%s`" % m for m in unis), ""]
    t += ["Réglages particuliers :", ""] + ["- `%s` : %s." % (m, SPECIAL[m]) for m in SPECIAL if m in tout] + [""]
    t += ["Vraies textures pour les matières unies du couloir. Les fichiers du couloir ne changent pas : il suffit de donner à la matière de gauche les textures de droite.", "", "| Nom dans le `.glb` | Textures à lui donner |", "|---|---|"] + ["| `%s` | `%s` |" % q for q in AUSSI] + [""]
    if "ecran" in tout:
        t += ["`ecran` garde des UV de 0 à 1 : le jeu y affiche la neige.", ""]
    corps += teryel() + ["**La version à utiliser est la quatrième (`teryel_v4.glb`, 45 mouvements, 2,35 m, robe simulée). Voir `docs/TERYEL.md`.**", ""]
    with open(os.path.join(ROOT, "docs/OBJETS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(t + corps).rstrip() + "\n")
    print("docs/OBJETS.md :", sum(1 for c in corps if c.startswith("| `")), "pieces ;", len(neuf), "matieres nouvelles ; unies :", " ".join(unis))


if __name__ == "__main__":
    main()
