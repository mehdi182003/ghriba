# GHRIBA — consignes pour Claude Code

Jeu d'horreur PC à la première personne (style Outlast / Resident Evil 7), inspiré des contes kabyles et du Maghreb. Priorité : **un rendu beau et réaliste**. Échanges, docs et messages de commit en français ; code et commentaires en anglais.

## Où on en est

- Une maquette jouable d'environ cinq minutes existe dans `game/` (Godot 4.6). Elle est finie et sert de **référence** : ambiance, plan des pièces, histoire, sons. Images dans `media/`.
- **Décision : le jeu passe sur Unreal Engine.** Le couloir est importé et éclairé avec Lumen dans `unreal/Ghriba/` (niveau `/Game/Couloir/Couloir`). En cours : le rendre jouable (session sur le PC) et y importer les 23 objets refaits sur Blender (`docs/OBJETS_COULOIR.md`). Le salon, l'axxam, les petits objets et Teryel sont à la session cloud (voir « Session cloud »). La maquette a été fabriquée sur une machine sans carte graphique ; la fluidité et les sons n'ont jamais été vérifiés.
- **But final : un jeu entier avec exploration et énigmes, façon Resident Evil 7**, pas seulement la maquette de cinq minutes. Le couloir sert à mettre la méthode au point.
- Lire `docs/CONCEPT.md` (histoire, tradition et inventions) et `docs/TECHNIQUE.md` (section « Passer sur Unreal Engine »).

## Passage à Unreal, dans l'ordre

1. Relever la carte graphique, la mémoire vidéo, la RAM et le disque libre du PC, et dire franchement si ça suffit.
2. Unreal **5.8 ou plus** : le serveur MCP d'Epic n'existe pas avant. Projet dans `unreal/Ghriba/`, plugins `ModelContextProtocol`, `AllToolsets`, `HairStrands` (Groom), `AlembicHairImporter`, `PythonScriptPlugin`. Vérifier ces noms dans le dossier `Engine/Plugins` installé.
3. Console de l'éditeur : `ModelContextProtocol.StartServer`, puis `ModelContextProtocol.GenerateClientConfig ClaudeCode`, puis relancer la session Claude.
4. Importer le couloir d'abord, l'éclairer avec Lumen, montrer le résultat. Ensuite Teryel, puis le salon et l'axxam, puis l'histoire.

## Objets du couloir (livrés)

Deux sessions travaillent en même temps. **La session cloud modélise tout sur Blender (section suivante) ; la session Unreal, sur le PC de Mehdi, rend le jeu jouable, règle la physique et importe les objets.** Demande de Mehdi : tout modéliser sur Blender, en réaliste, pour que ça s'intègre parfaitement.

**Fait : les 23 objets sont livrés.** Liste, limites, triangles et matières à ajouter dans Unreal : `docs/OBJETS_COULOIR.md`. Rien n'a encore été essayé dans Unreal ; après l'import, regarder d'abord les matières et la porte ancienne. La consigne d'origine reste ci-dessous pour les retouches.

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

## Session cloud : le reste de la maison, puis Teryel

**C'est le travail en cours.** La session GPU sur Google Colab est en pause (connexion instable) : la session cloud reprend toute sa mission, sur processeur, comme pour le couloir.

Demande de Mehdi, le 23 décembre 2026 : les meilleures textures, décors et monstre possibles, une vraie démonstration de savoir-faire, sans perdre de vue l'ambiance et le jeu visés. Donc des objets faits pour être vus de près, à la lampe torche, dans une maison sombre, et qui servent l'exploration et les énigmes. Niveau minimum : celui des objets du couloir (`media/objets/`).

**À faire, dans cet ordre**
1. Salon : refaire `salon()` de `pipeline/level.py`, objet par objet, en commençant par la télévision et son meuble. Ambiance : `media/tele.png`. La télévision s'allume débranchée : sa prise doit se voir, hors du mur. Garder le matériau `ecran` sur l'écran, avec des UV de 0 à 1 : le jeu y affiche une image.
2. Axxam : pareil avec `axxam()`. Ambiance : `media/axxam.png` et `media/metier.png`.
3. Petits objets de `dynamic()` : `cle`, `bracelets`, `lettre`, `sel`. Le joueur les tient en main : c'est là que le détail compte le plus.
4. Matières : de vraies textures pour celles qui sont encore unies (`UNIS` dans `game/scripts/matieres.gd`) et pour les grandes surfaces des deux pièces (sols, murs, plafonds, toit), avec usures, saletés et ombres de contact.
5. Teryel : la rendre plus détaillée et plus effrayante (corps, peau, mains, cheveux, robe). **Les traits de son visage sont validés : ne pas les changer** ; affiner sa peau est permis. Garder le squelette et les noms des animations. Montrer à Mehdi des images avant et après.
6. Sous-sol, demandé par Mehdi le 23 décembre 2026 : une caverne façon catacombe sous l'axxam. On y descend par une trappe cachée sous la paille de l'étable (la prévoir dès le sol de l'étable) : escalier taillé dans la roche, silos à grain, galeries basses, niches et ossements, garde-manger de Teryel au fond. Plan dans `docs/LIEUX.md`, script `pipeline/objets_sous_sol.py`, fichiers dans `game/assets/models/sous_sol/`, mêmes règles que les autres pièces. Ce lieu-là est accordé, pas besoin d'attendre.
7. Autres lieux du jeu : proposer un plan dans `docs/LIEUX.md` (lieux, énigmes, objets à trouver, d'après `docs/CONCEPT.md`) et attendre l'accord de Mehdi avant de modéliser.

**À ne pas toucher** : `unreal/`, les 23 objets du couloir (sauf retouche demandée) et les fichiers existants de la maquette (`pipeline/level.py`, `game/assets/models/*.glb`, textures existantes).

**Livrer**
- Scripts `pipeline/objets_salon.py`, `pipeline/objets_axxam.py` et `pipeline/objets_petits.py`, sur le modèle de `objets_couloir.py`, avec les outils de `formes.py` et `textures_objets.py`. Les ajouter à `pipeline/tout.sh`.
- Un `.glb` par objet dans `game/assets/models/salon/`, `axxam/` ou `objets/`, et une image par objet dans `media/objets/`, regardée avant de dire que l'objet est bon.
- Les règles « Pour que l'import marche du premier coup » s'appliquent, dans le même repère que `level.py`. Il n'y a pas de tableau de limites : relever celles de chaque objet dans `level.py` et les garder à 2 cm près, sauf petit ajout comme un fil ou une prise.
- Un fichier par mur, sol et plafond : Lumen l'exige.
- Au plus 60 000 triangles par objet et 400 000 par pièce. Une matière ajoutée ou refaite prend un nom nouveau, en 1024, ou en 2048 pour les grandes surfaces.
- `docs/OBJETS.md`, écrit d'après les fichiers livrés comme `docs/OBJETS_COULOIR.md` : limites, triangles, matériaux, matières à ajouter dans Unreal.
- Teryel à côté de l'ancienne, sans l'écraser : `game/assets/models/teryel_v2.glb`, cheveux dans `game/assets/models/teryel_v2_cheveux.abc`, textures sous des noms nouveaux.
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
- `unreal/teryel_cheveux.abc` : 7 200 brins. Vérifier l'échelle et l'épaisseur après l'import : sans attribut `groom_width`, Unreal peut prendre 1 cm par cheveu.
- Teryel : un forum signale qu'Unreal 5.8 découpe parfois un glTF à plusieurs maillages en plusieurs Skeletal Mesh. À vérifier à l'import.
- `pipeline/` régénère tout depuis Python et Blender (`pipeline/tout.sh`).

## Reconstruire le couloir dans Unreal

- `python unreal/scripts/prepare_couloir.py` : découpe le `.glb` en objets (Lumen l'exige) et convertit les textures, dans `build/unreal/`.
- `unreal/scripts/build_couloir.py` (dans l'éditeur) : textures, matières, modèles, niveau. **Le niveau est effacé puis refait** : reporter dans le script toute retouche faite à la main.
- `unreal/scripts/capture.py` : images de contrôle dans `build/unreal/captures/` ; la commande est en tête du fichier.
- PC cible : RTX 3050 portable 4 Go, 16 Go de RAM. Rendu à 60 % agrandi par TSR, sans ray tracing matériel : 35 images/s en 1080p, mesurées avec la carte bridée à 20 W.

## Règles

- La seule matière première extérieure est l'anatomie de base de Teryel (Human Base Meshes de Blender, CC0). Tout le reste est fabriqué ici. Demander avant d'ajouter un asset extérieur, Megascans compris.
- Le visage de Teryel est validé : ne pas le refaire. Mehdi demande d'améliorer encore le reste (voir « Session cloud »).
- Regarder chaque rendu avant de dire qu'il est bon.
- Le dossier du PC est partagé entre plusieurs sessions : ajouter les fichiers un par un (jamais `git add -A` ni `git add .`), valider avec `git commit -- <fichiers>`, sans remise, changement de branche ni annulation des modifications des autres.
- Travailler sur `main`, petits commits, pas de pull request sauf demande. `.uasset`, `.umap` et autres gros binaires par Git LFS ; ignorer `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- À faire relire par une personne qui parle kabyle : « Lli-yi tabburt, a yelli » et les tatouages.
