# GHRIBA — consignes pour Claude Code

Jeu d'horreur PC à la première personne (style Outlast / Resident Evil 7), inspiré des contes kabyles et du Maghreb. Priorité : **un rendu beau et réaliste**. Échanges, docs et messages de commit en français ; code et commentaires en anglais.

## Où on en est

- Une maquette jouable d'environ cinq minutes existe dans `game/` (Godot 4.6). Elle est finie et sert de **référence** : ambiance, plan des pièces, histoire, sons. Images dans `media/`.
- **Décision : le jeu passe sur Unreal Engine.** Au 25 décembre 2026, il se joue dans `unreal/Ghriba/` : les treize lieux livrés, les énigmes, Teryel qui chasse, la physique, la sauvegarde, quatre modes graphiques et un mode visite. Lancement : `unreal/Jouer.cmd`.
- **À faire côté Unreal** : écouter tous les sons (jamais écoutés), faire valider par Mehdi les lignes `PROPOSITION` de `enigmes.py`, corriger les restes notés dans `docs/TECHNIQUE.md`.
- **À faire côté Unreal, livré par la session cloud le 25 décembre 2026** : la section « Nouveautés à importer » ci-dessous, Teryel v4 en premier.
- **À faire côté cloud** : les lignes sans « fait » de `docs/RETOURS_UNREAL.md`. La voix de Settut et les trois voix de la forêt attendent de vraies personnes.
- La maquette a été fabriquée sur une machine sans carte graphique ; la fluidité et les sons n'ont jamais été vérifiés.
- L'histoire se passe en **novembre 1989**, choisi par Mehdi : aucun objet ni texte plus récent.
- **But final : un jeu entier avec exploration et énigmes, façon Resident Evil 7**, pas seulement la maquette de cinq minutes. Le couloir sert à mettre la méthode au point.
- Lire `docs/CONCEPT.md` (histoire, tradition et inventions), `docs/LIEUX.md` (plan des lieux, énigmes, raccords) et `docs/TECHNIQUE.md` (section « Passer sur Unreal Engine »).

## Pour la session Unreal (sur le PC)

Faire `git pull` d'abord, puis relancer `prepare_matieres.py`, `prepare_maison.py`, `matieres.py` et `build_maison.py` : les empreintes de fichiers reconnaissent ce qui a changé.

### Nouveautés à importer (25 décembre 2026)

**D'abord, trois ajouts dans tes scripts.** Sans les deux premiers, `prepare_maison.py` s'arrête (code 1). Essayés sur une copie : il passe. Les autres réglages n'ont pas été essayés.
- `prepare_maison.PLACES` : `moulin=("Moulin", (-128, -128, -50), (128, 128, 74))`, parce que son terrain est maintenant livré avec lui.
- `prepare_maison.SWAPS` : `mariee_loin=None, mariee_loin_voile=None, mariee_pres=None, mariee_pres_voile=None`. Mettre leur collision à « aucune », comme celle de `moulin_arbres`.
- `prepare_matieres` : `voile_noye` dans `FEUILLAGE` et `TRAME`, comme `voile_mariee` ; `robe_noyee` dans `TISSU` et `DEUX_FACES`. Feuillages : Specular 0,15, sinon des rameaux entiers brillent en blanc face à la lune.

0. **Arbres en vrai volume** (Mehdi avait vu des arbres plats). Les cartes proches ont été **retirées** de `arbres_versant`, `broussailles_versant` et `moulin_arbres` : tant que ce point n'est pas fait, les abords de la maison et du moulin sont vides. Description dans `docs/LIEUX.md`, « Les arbres en volume ».
   - `prepare_maison.PLACES` : `arbres=("Arbres", (-6, -6, -1), (6, 6, 10))`. Essayé hors ligne : il passe. Puis `meshes("arbres")` et `assign("arbres")`. **Ne pas** construire de niveau « arbres » ni l'ajouter à `AREAS`.
   - `prepare_matieres` : `feuilles_chene_vert`, `feuilles_frene`, `feuilles_lentisque`, `feuilles_zeen` dans `FEUILLAGE`. Écorces nouvelles : `ecorce_chene_vert`, `ecorce_frene`, `ecorce_zeen`.
   - Dans `build_maison.py`, cette fonction, appelée dans `build()` juste avant `if lieu == "dehors" or lieu in SKY`. Elle n'a pas été essayée dans l'éditeur ; seul le calcul des positions a été vérifié.

   ```python
   def arbres(lieu, spawn):
       """The trees in the round: a few models, repeated. Unreal groups identical meshes by itself."""
       from prepare_maison import ue as cm, quat
       J = json.load(open(os.path.join(ROOT, "game/assets/models/arbres/poses.json"), encoding="utf8"))["lieux"]; P_ = parts("arbres"); root = folder("arbres") + "/Mesh/"
       for i, p in enumerate(J.get(lieu, [])):
           for n in (p["modele"], p["modele"] + "_feuilles") if p["detail"] == "plein" else (p["modele"] + "_leger",):
               if n in P_ and EAL.does_asset_exist(root + n):       # bushes have no _feuilles
                   o = spawn(unreal.StaticMeshActor, "arbre_%03d_%s" % (i, n), V(*cm(p["origine"])), unreal.Quat(*quat(*p["rotation"])).rotator(), "Arbres", [lieu, "arbre"])
                   o.set_actor_scale3d(V(*[p["echelle"]] * 3)); c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset(root + n)); c.set_collision_profile_name("NoCollision")
   ```
1. **Teryel v4** (`teryel_v4.glb`, bracelets, cinq Grooms) : 2,35 m, large et lourde, 45 mouvements dont cinq passages de porte. **Échelle 1,0**, enlever l'élargissement par les os et le retournement des yeux, garder 1,2 pour les distances. Tout est dans `docs/TERYEL.md`, « Passer de la troisième à la quatrième » et « Les portes ».
2. **Voix refaite** : jouer les cris à hauteur 1,0, sans la seconde couche grave. Sons nouveaux dans `audio/moulin/`, `audio/source/` et `audio/maison/` (meule, pressoir, pompe, robinets, bouilloire, planches) : `docs/SONS.md`.
3. **Moulin** : `moulin_terrain`, `moulin_chemin`, `moulin_talus`, trois `moulin_olivier_*`, `moulin_arbres`, `moulin_herbes`. Retirer le sol de `prepare_terrain.py`. L'extérieur compte à part dans le budget : 167 000 triangles, en plus de la salle (422 000, dont 47 000 de tuiles).
4. **Source** : `mariee_loin` et `mariee_pres` avec leurs voiles, masquées au départ. Mode d'emploi du reflet dans `docs/LIEUX.md`.
5. **Matières nouvelles** : `salon_platre` (remplace `salon_haut`), `email_frigo`, `voile_noye`, `robe_noyee`, `peau_noyee`, `bois_bout` (dessus scié des poteaux du moulin). **Refaites sous le même nom**, parce que les UV et le rôle n'ont pas changé : `comptes_moulin`, `drap`, `bois_gris`.
6. **Forêt de l'Akfadou** (`foret/`) et **école d'Ighil** (`ecole/`) : deux lieux entiers, accordés par Mehdi le 25 décembre 2026, chacun dans son propre repère. Plan, énigmes et réglages dans `docs/LIEUX.md`. Ce qu'on y joue est une **proposition**, à valider avant de l'écrire dans `enigmes.py`.
   - `prepare_maison.PLACES` : `foret=("Foret", (-49, -89, -13), (49, 45, 18))`, `ecole=("Ecole", (-35, -43, -19), (43, 35, 8))`, et élargir `arbres` à `(-11.5, -11.5, -1.5), (11.5, 11.5, 24)`, à cause des grands chênes zéens.
   - La fonction `arbres()` du point 0 les plante aussi : `poses.json` a déjà les lieux `foret` (335 arbres et buissons) et `ecole` (87).
   - `prepare_matieres` : `feuilles_houx`, `fougere_aigle`, `feuilles_sol` dans `FEUILLAGE` ; `pochoir_ecole` découpé par l'alpha, sans ombre portée. Toutes les matières nouvelles sont dans `docs/OBJETS.md`.
   - `prepare_maison.SWAPS` : `carnet_garde_ouvert="carnet_garde", registre_ouvert="registre_appel", ardoise_ghriba="ardoise_vide", tableau_panneaux_complet="tableau_panneaux", bou_berrak_1=None, bou_berrak_2=None, bou_berrak_3=None`. Masquées au départ ; un seul Bou Berrak à la fois. Essayé hors ligne avec ces réglages : `prepare_maison.py` passe (code 0).
   - Triangles, sans les arbres répétés : forêt 550 000, dont 190 000 dans la salle ronde, qu'on ne voit jamais en même temps que le sentier ; école 375 000 dans la classe et 145 000 dehors, plus 33 000 pour Bou Berrak. Au-dessus des 400 000 habituels : faire deux niveaux de chacun si la carte peine.
   - Sons : `audio/foret/` et `audio/ecole/`, mode d'emploi dans `docs/SONS.md`.
7. **Claustra de la cuisine** déplacé sur le mur de la cour : relancer `lumieres.calcul()` après l'import.

| Quoi | Où | Mode d'emploi |
|---|---|---|
| Objets du couloir | `game/assets/models/couloir/` | `docs/OBJETS_COULOIR.md` |
| Salon, axxam, cuisine, cour, chambre, salle d'eau, façade et rue, sous-sol, cachettes, petits objets, moulin, source, forêt, école | `game/assets/models/<lieu>/` (1 234 pièces en tout) | `docs/OBJETS.md`, et `pieces.json` dans chaque dossier : origine, axe et course, masse, son |
| Montagnes, ciel, lune, versant | `game/assets/models/dehors/` | `docs/LIEUX.md`, « Le dehors » |
| Teryel | `game/assets/models/teryel_v4.glb`, bracelets et cheveux à part | `docs/TERYEL.md` : 45 mouvements ; la robe est déjà dans l'animation, ne pas ajouter Chaos Cloth |
| Sons | `game/assets/audio/{teryel,maison,chasse,moulin,source,foret,ecole}/` | `docs/SONS.md` |
| Textes arabes et français des objets | déjà dans les textures | `docs/TEXTES.md` : traductions |

**Ordre conseillé** : couloir, Teryel, salon, axxam ; puis cuisine et cour, chambre, salle d'eau, façade et dehors ; le sous-sol en dernier.

**Écrire un seul script d'import** qui lit les `pieces.json`, plutôt que poser les pièces à la main : la session cloud retouche encore des objets, il faut pouvoir tout relancer. Une pièce `rechange` en remplace une autre à un moment du jeu : ne pas poser les deux.

**À surveiller**
- Matières : 300, liste et réglages particuliers dans `docs/OBJETS.md`. Relief OpenGL (inverser le vert), `orm` en linéaire.
- Matières découpées par l'alpha (feuilles, dentelle, cheveux, grillage, toiles d'araignée) : Masked, deux faces ; Two Sided Foliage pour le feuillage. `coulures_facade`, `boue_rive`, `eau_repandue`, `pas_mouilles` et les buées ont un alpha progressif : translucide ou Decal, ne pas les seuiller.
- Verres et liquides (`verre_*`, `the`) : à faire dans Unreal, sans texture.
- Murs du couloir : `couloir_mur_g_ouvert` et `couloir_mur_d_ouvert` remplacent les murs pleins quand la chambre et la cuisine s'ouvrent. Raccords dans `docs/LIEUX.md`.
- Mémoire : chaque lieu approche 400 000 triangles et la carte n'a que 4 Go. Un niveau par lieu, chargé à l'approche (Level Streaming), textures en Virtual Texture Streaming, Nanite essayé sur les pièces lourdes et opaques.
- Mesurer la fluidité pièce par pièce et l'écrire dans `docs/TECHNIQUE.md`, avec le nom des pièces qui coûtent trop cher : la session cloud les allégera.

**Se parler** : un défaut de modèle, de matière ou de taille se signale dans `docs/RETOURS_UNREAL.md` (une ligne par défaut : pièce, problème, image si possible). La session cloud lit ce fichier et corrige dans Blender. Ne pas corriger un `.glb` à la main, il serait écrasé.

## Passage à Unreal, dans l'ordre

1. Relever la carte graphique, la mémoire vidéo, la RAM et le disque libre du PC, et dire franchement si ça suffit.
2. Unreal **5.8 ou plus** : le serveur MCP d'Epic n'existe pas avant. Projet dans `unreal/Ghriba/`, plugins `ModelContextProtocol`, `AllToolsets`, `HairStrands` (Groom), `AlembicHairImporter`, `PythonScriptPlugin`. Vérifier ces noms dans le dossier `Engine/Plugins` installé.
3. Console de l'éditeur : `ModelContextProtocol.StartServer`, puis `ModelContextProtocol.GenerateClientConfig ClaudeCode`, puis relancer la session Claude.
4. Importer le couloir d'abord, l'éclairer avec Lumen, montrer le résultat. Ensuite Teryel, puis le salon et l'axxam, puis l'histoire.

## Objets du couloir (livrés)

Deux sessions travaillent en même temps. **La session cloud modélise tout sur Blender (section suivante) ; la session Unreal, sur le PC de Mehdi, rend le jeu jouable, règle la physique et importe les objets.** Demande de Mehdi : tout modéliser sur Blender, en réaliste, pour que ça s'intègre parfaitement.

**Fait : les 23 objets sont livrés, puis retouchés le 24 décembre 2026.** Liste, limites, triangles et matières à ajouter dans Unreal : `docs/OBJETS_COULOIR.md`. Après l'import, regarder d'abord les matières et la porte ancienne. La consigne d'origine reste ci-dessous pour les retouches.

**À faire** : remodeler les 23 objets du tableau. Le code actuel est dans `pipeline/level.py` (`couloir()`, et `dynamic()` pour `porte_ancienne`), avec les outils de `pipeline/bl.py` ; l'ambiance visée est dans `media/couloir.png`. Commencer par ce qui fait le plus faux : `console_miroir_telephone` (téléphone sans détails, plis du voile trop réguliers, ficelle qui traverse le tissu), les deux bidons (des boîtes empilées), puis `burnous` et les babouches.

**À ne pas toucher** : `unreal/`, `pipeline/level.py`, `game/assets/models/couloir.glb` et les autres modèles existants (la maquette reste la référence), Teryel, et les murs, sol, plafond, plinthes, câbles et gravats, déjà faits dans Unreal. `unreal/Ghriba/` et `unreal/scripts/` peuvent manquer sur GitHub : c'est normal.

**Livrer**
- Script : `pipeline/objets_couloir.py`, qui régénère tout. Blender est un module Python : `pip install -r pipeline/requirements.txt` avec Python 3.13.
- Un fichier par objet : `game/assets/models/couloir/<nom>.glb`, avec exactement les noms du tableau.
- Une image par objet dans `media/objets/<nom>.png` (Cycles sur processeur). Regarder chaque image avant de dire que l'objet est bon.
- Commits en français sur `main`. Si la session ne peut pousser que sur sa propre branche, donner son nom à Mehdi.

**Pour que l'import marche du premier coup**
- Mètres, Z vers le haut dans Blender, export glTF standard (`export_yup=True`), sans image. Rotation et échelle appliquées, aucun parent.
- Sommets dans le repère du couloir (il avance vers +Y, x = 0 au milieu), pour que chaque objet tombe à sa place sans réglage. Exception : `porte_ancienne` a son origine sur la charnière, posée en (-0.48, 11.16, 0.06) ; son côté -Y donne sur le couloir.
- Rester dans les limites du tableau, à 2 cm près. Repères : murs en x = ±0.95, sol en z = 0, plafond en z = 2.85. Rien ne doit flotter ; la chaise actuelle s'enfonce de 3 cm dans le sol, la reposer dessus.
- Garder les noms de matériaux : ils désignent les textures. Un matériau en plus est permis s'il est fabriqué ici, avec `<nom>_{albedo,normal,orm}.webp` en 1024 dans `game/assets/textures/` ; le signaler à la fin.
- UV à l'échelle réelle (`boxuv` de `bl.py`). Une répétition de texture couvre 1 m pour le bois et le métal peint, 2 m pour `pierre`, 1,6 m pour `granito`, 0,27 m pour `laine`.
- Vraies arêtes biseautées, normales propres, pas de faces retournées. Au plus 60 000 triangles par objet et 400 000 en tout : la carte graphique n'a que 4 Go.
- `ampoule` et `ampoule_morte` ne contiennent que le verre ; culot, douille et fil vont dans `fil_ampoule` et `fil_ampoule_morte`.

Limites en mètres, axes de Blender (x y z) :

| Objet | Minimum | Maximum | Matériaux |
|---|---|---|---|
| `porte_entree` | -0.50 -0.08 0.00 | 0.50 0.06 2.12 | fer, metal_peint, verre |
| `compteur` | 0.78 0.23 1.74 | 0.95 0.53 2.85 | noir, plastique_gris, verre |
| `interrupteur_entree` | 0.93 0.71 1.21 | 0.95 0.79 1.29 | email |
| `interrupteur_salon` | -0.95 3.58 1.16 | -0.93 3.66 2.82 | email, noir |
| `cadre_1` | -0.94 1.82 1.39 | -0.92 2.18 1.85 | bois_verni, photo1 |
| `cadre_2` | -0.94 2.46 1.37 | -0.92 2.78 1.73 | bois_verni, photo2 |
| `cadre_3` | -0.94 6.07 1.33 | -0.92 6.53 1.87 | bois_verni, photo3 |
| `fil_ampoule` | -0.93 2.55 2.38 | 0.05 2.70 2.85 | email, noir |
| `ampoule` | -0.03 2.57 2.31 | 0.03 2.63 2.38 | ampoule |
| `fil_ampoule_morte` | -0.93 8.35 2.30 | 0.05 8.44 2.85 | email, noir |
| `ampoule_morte` | -0.03 8.37 2.23 | 0.03 8.43 2.30 | ampoule_morte |
| `console_miroir_telephone` | 0.59 2.28 0.00 | 0.96 3.22 1.99 | bois_verni, email, fil, laine, miroir, noir |
| `babouches_bois` | -0.84 3.45 0.00 | -0.56 3.75 0.07 | bois_vieux, noir |
| `babouches_cuir` | -0.86 5.15 0.00 | -0.58 5.45 0.07 | cuir, noir |
| `encadrement_salon` | -1.18 3.94 -0.03 | -0.92 5.01 2.17 | bois_verni, pierre |
| `bidon_bleu` | 0.57 4.43 0.00 | 0.87 4.67 0.45 | plastique_bleu, plastique_gris |
| `bidon_gris` | 0.55 4.84 0.00 | 0.85 5.06 0.45 | plastique_gris |
| `fenetre` | 0.88 6.17 0.97 | 1.24 7.23 2.20 | bois_vieux, fer, granito |
| `burnous` | 0.61 8.55 0.46 | 1.00 9.25 2.02 | bois_verni, fer, laine |
| `chaise` | -0.06 9.30 -0.03 | 0.87 10.07 0.43 | bois_verni |
| `fer_a_cheval` | -0.06 10.94 2.24 | 0.06 10.97 2.39 | fer |
| `encadrement_ancien` | -0.76 10.98 -0.04 | 0.76 11.65 2.07 | bois_vieux, pierre |
| `porte_ancienne` | 0.00 -0.06 0.00 | 0.96 0.06 1.80 | bois_vieux, fer, noir |

## Session cloud : les lieux du village

Demande de Mehdi, le 23 décembre 2026 : les meilleures textures, décors et monstre possibles, une vraie démonstration de savoir-faire, sans perdre de vue l'ambiance et le jeu visés. Donc des objets faits pour être vus de près, à la lampe torche, dans une maison sombre, et qui servent l'exploration et les énigmes. Niveau minimum : celui des objets du couloir (`media/objets/`). Tout se fait sur processeur ; la session GPU sur Google Colab est en pause.

**Fait** : salon, axxam, petits objets, sous-sol, cuisine et cour, chambre, salle d'eau, façade et rue, dehors, cachettes, moulin à huile et son terrain, source (*tala*), forêt de l'Akfadou, école, Teryel (quatrième version), sons, textes en arabe et en français, pièces demandées par les énigmes, puis revue de tout à la lampe torche.

| Lieu | Scripts |
|---|---|
| Moulin | `textures_moulin.py`, `objets_moulin.py`, `objets_olives.py`, `objets_terrain_moulin.py` |
| Arbres et buissons répétés dehors | `textures_foret.py`, `objets_arbres.py`, `semis.py` (où ils poussent), `vue_arbres.py` |
| Source | `textures_source.py`, `objets_source.py`, `objets_tala.py`, `mariee.py`, `objets_mariee.py` |
| Forêt de l'Akfadou | `textures_foret.py`, `objets_foret.py`, `objets_grotte.py`, `objets_sentier.py`, `semis.py` |
| École | `textures_ecole.py`, `objets_ecole.py`, `objets_classe.py`, `berrak.py` (Bou Berrak) |
| Sons de la forêt et de l'école | `sons_lieux.py` |
| Pièces des énigmes | `textures_enigmes.py`, `objets_enigmes.py` |
| Teryel v4 | `teryel_v4.py`, `carrure.py`, `passages.py`, `drape.py` avec `TERYEL=4` |

Plan, règles de jeu et raccords dans `docs/LIEUX.md`.

**À ne pas toucher** : `unreal/`, les 23 objets du couloir (sauf retouche demandée) et les fichiers existants de la maquette (`pipeline/level.py`, `game/assets/models/*.glb`, textures existantes).

**Livrer**
- Un script `pipeline/objets_<lieu>.py` par lieu, sur le modèle des autres, avec les outils de `atelier.py`, `formes.py`, `maconnerie.py` et `menuiserie.py`. Les ajouter à `pipeline/tout.sh`.
- Un `.glb` par objet dans `game/assets/models/<lieu>/`, et une image par objet dans `media/objets/`, regardée avant de dire que l'objet est bon.
- Les règles « Pour que l'import marche du premier coup » s'appliquent. La maison garde le repère de `level.py` ; un lieu éloigné a le sien, écrit dans `docs/LIEUX.md`.
- Un fichier par mur, sol et plafond : Lumen l'exige.
- Au plus 60 000 triangles par objet et 400 000 par pièce. Une matière ajoutée ou refaite prend un nom nouveau, en 1024, ou en 2048 pour les grandes surfaces.
- `docs/OBJETS.md`, écrit d'après les fichiers livrés comme `docs/OBJETS_COULOIR.md` : limites, triangles, matériaux, matières à ajouter dans Unreal.
- Teryel : garder le visage validé, le squelette et les noms des animations. Une version nouvelle se pose à côté de l'ancienne, sans l'écraser.
- Petits commits en français sur `main`, au fur et à mesure. Si la session ne peut pousser que sur sa propre branche, donner son nom à Mehdi.

**Préparer la physique** (Unreal la calcule, mais les objets doivent s'y prêter)
- Tout ce qui s'ouvre, se prend ou peut tomber est un fichier à part : portes de meuble, tiroirs, boutons de la télévision, coussins, verres, théière, jarres, couvercles.
- Origine sur la charnière ou la glissière pour ce qui s'ouvre, au centre de l'objet pour ce qui est libre. Le reste garde ses sommets dans le repère de la maison.
- Un meuble qui s'ouvre a un vrai intérieur, où cacher un objet.
- `docs/OBJETS.md` indique pour chacun : fixe, ouvrant ou libre ; où poser l'origine ; axe et course ; masse approximative ; matière (pour les sons de choc).
- Pas de maillage de collision dans les `.glb` : Unreal les fabrique.

## Google Colab (en pause)

Ne relancer que si Mehdi le demande. Lire d'abord `docs/OBJETS.md` pour ne pas refaire ce que la session cloud a livré.

- Le serveur `colab` de `.mcp.json` ouvre un onglet que Mehdi doit garder ouvert sans le recharger. Une réponse de plus de 1 Mo coupe la connexion : rapatrier les fichiers par morceaux de 600 Ko.
- Choisir un GPU L4 et vérifier avec `nvidia-smi` : Colab a parfois donné un A100, bien plus cher. Après un changement de carte, et à la fin du travail, libérer la machine (`runtime.unassign()`).
- Mesuré : une image de test en 5,7 s sur L4 (OptiX) contre 81 s sur processeur. Le retour des fichiers vers le PC n'a pas encore été réussi.
- La machine s'efface à la déconnexion. Le dépôt est privé : ne mettre dans le notebook ni jeton GitHub, ni mot de passe, ni information personnelle. Demander à Mehdi avant de monter son Google Drive ou d'engager une dépense.

## Ce qu'il faut savoir sur les fichiers

- `game/assets/models/*.glb` : géométrie, UV, squelette, animations. Les matériaux y sont vides : **leur nom** désigne le jeu de textures. `game/scripts/matieres.gd` donne les réglages, les matériaux unis (`UNIS`, couleurs linéaires) et la peau.
- Textures `<nom>_{albedo,normal,orm}.webp` : `orm` = occlusion, rugosité, métal, en linéaire. Relief au format OpenGL : inverser le vert pour Unreal.
- `game/assets/lights.json` : lumières en mètres, axes de Blender (Z vers le haut). Les intensités sont propres à la maquette, à régler à l'œil.
- Cheveux de Teryel : `game/assets/models/teryel_v4_cheveux*.abc` (trois Grooms pour l'ensemble, deux `_pres` pour les gros plans, voir `docs/TERYEL.md`). La largeur y est écrite en centimètres, comme Unreal la lit. `unreal/teryel_cheveux.abc` et `teryel_v2_cheveux*.abc` sont d'anciennes versions.
- Teryel, version à utiliser : `teryel_v4.glb` ; les précédentes restent pour la maquette et pour comparer. Un forum signale qu'Unreal 5.8 découpe parfois un glTF à plusieurs maillages en plusieurs Skeletal Mesh. À vérifier à l'import.
- `pipeline/` régénère tout depuis Python et Blender (`pipeline/tout.sh`).

## Reconstruire dans Unreal

Tout vient de scripts dans `unreal/scripts/` : ne rien poser à la main dans l'éditeur, les niveaux sont effacés puis refaits.

- **L'éditeur doit être en anglais** (`UnrealEditor.exe ... -culture=en`) : les noms des nœuds de Blueprint sont traduits.
- Hors ligne d'abord : `prepare_couloir.py` (murs de la maquette et 23 objets), `prepare_terrain.py` (sol autour du moulin), `prepare_matieres.py`, `prepare_maison.py`. Sortie dans `build/unreal/`.
- Dans l'éditeur : `build_couloir.py` (couloir, avec le joueur), `matieres.py` (matières de tous les lieux), `build_maison.py` (les autres lieux, un niveau chacun).
- `build_joueur.py` : joueur, interactions, sous-titres, sons, petite scène de la vieille porte. Les Blueprints sont écrits en texte dans ce fichier et refaits à chaque fois. Un avertissement ou un nœud débranché arrête la construction.
- `enigmes.py` : **tout le contenu des énigmes, en un tableau** (objets à prendre, conditions, textes, portes, trajets entre lieux). Sans Unreal : `python unreal/scripts/enigmes.py` le contrôle. Les lignes `PROPOSITION` attendent l'avis de Mehdi. Après un changement, relancer `build_maison.level(<lieu>)`.
- `build_enigmes.py` (une étape du tableau), `build_recit.py` (le feu de la vieille maison), `build_mecanismes.py` (moulin, pressoir, lampes de la source) ; les coups à la porte, l'apparition, la sauvegarde et la fin sont dans `build_joueur.corridor()`.
- Ce que le joueur sait ou porte est une seule liste, `BP_Couloir.Connait` : la sauvegarde ne garde qu'elle, et chaque lieu rechargé se remet en état d'après elle. Tout nouveau mécanisme doit faire pareil.
- `build_physique.py` (portes, tiroirs, objets qui tombent), `build_teryel.py` (import, matières, cheveux, mouvements).
- `build_traque.py` : la chasse (elle rôde, entend, poursuit, fouille les cachettes). Lieux et moments dans `enigmes.py` (`CACHETTES`, `HANTISES`). Teryel est posée une seule fois, dans le couloir, cachée ; les scènes l'appellent.
- `essai_couloir.py` joue le jeu tout seul dans l'éditeur, une minute par essai, et écrit `build/unreal/captures/jeu/essai.json` et des images. Essais : le couloir, l'histoire (`tale=True`), le feu (`"feu"`), la traque (`"traque"`), les énigmes d'un lieu (`["cuisine"]`), la visite (`"visite"`), les modes graphiques (`"image"`), la fluidité par lieu (`"mesure"`). À relancer après chaque changement.
- `lumieres.py` : quelles lampes se voient de quelle pièce, porte par porte, dans `lumieres.json`. Le jeu éteint les autres : rien ne change à l'image, et la carte respire. Après avoir ajouté ou déplacé une lampe, un mur ou une porte, rappeler `lumieres.calcul()` sur `/Game/Maison/Maison` jusqu'à ce qu'il réponde True (environ 4 minutes), puis `lumieres.poser()`.
- `reglages.py` : les quatre modes graphiques (Bas, Moyen, Haut, Max ; touche G en jeu, H pour les images par seconde), gardés dans leur propre sauvegarde. « Haut » reprend les valeurs de `DefaultEngine.ini` : changer les deux ensemble. Les essais se font toujours en « Haut ».
- Mode visite (V à l'écran titre) : tous les lieux ouverts, sans monstre ni sauvegarde ; T et R changent de lieu, V vole, L éclaire, P photographie. Ses arrêts viennent de `build_maison.CAMERAS` : relancer `build_joueur.player()` quand un lieu s'ajoute.
- `unreal/Jouer.cmd` lance le jeu en plein écran sans l'éditeur, qui doit être fermé.
- `controle.py` : après un import ou une matière nouvelle, `controle.usages()` donne aux matières l'autorisation Nanite. Sans elle, l'objet est normal dans l'éditeur et gris dans le jeu lancé seul.
- Ouvrir l'éditeur sur `/Game/Couloir/Couloir` : la maison entière au premier affichage a déjà fait planter la carte graphique.
- Niveau de départ : `/Game/Maison/Maison`, qui charge les autres. Ne jamais ajouter deux fois le même lieu : Unreal ouvre une fenêtre qui fige l'éditeur (voir `build_maison.opened`).
- `capture.py` : images de contrôle du couloir ; la commande est en tête du fichier.
- PC cible : RTX 3050 portable 4 Go, 16 Go de RAM. Carte bridée à 20 W. Sans ray tracing matériel, image agrandie par TSR : 31 images/s en 1080p en mode Moyen, 13 en Haut (chiffres et leçons dans `docs/TECHNIQUE.md`).

## Règles

- La seule matière première extérieure est l'anatomie de base de Teryel (Human Base Meshes de Blender, CC0). Tout le reste est fabriqué ici. Demander avant d'ajouter un asset extérieur, Megascans compris.
- Le visage de Teryel est validé : ne pas le refaire. Le reste a été refait dans `teryel_v4.glb`.
- Regarder chaque rendu avant de dire qu'il est bon.
- Le dossier du PC est partagé entre plusieurs sessions : ajouter les fichiers un par un (jamais `git add -A` ni `git add .`), valider avec `git commit -- <fichiers>`, sans remise, changement de branche ni annulation des modifications des autres.
- Travailler sur `main`, petits commits, pas de pull request sauf demande. `.uasset`, `.umap` et autres gros binaires par Git LFS ; ignorer `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- À faire relire par une personne qui parle kabyle : « Lli-yi tabburt, a yelli » et les tatouages, ainsi que tous les textes arabes (`docs/TEXTES.md`), dont « شوفي ورا الإزار » dans la buée.
