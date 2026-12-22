# GHRIBA — consignes pour Claude Code

Jeu d'horreur PC à la première personne (style Outlast / Resident Evil 7), inspiré des contes kabyles et du Maghreb. Priorité : **un rendu beau et réaliste**. Échanges, docs et messages de commit en français ; code et commentaires en anglais.

## Où on en est

- Une maquette jouable d'environ cinq minutes existe dans `game/` (Godot 4.6). Elle est finie et sert de **référence** : ambiance, plan des pièces, histoire, sons. Images dans `media/`.
- **Décision : le jeu passe sur Unreal Engine.** Le couloir est importé et éclairé avec Lumen dans `unreal/Ghriba/` (niveau `/Game/Couloir/Couloir`). En cours : le rendre jouable (session sur le PC) et y importer les 23 objets refaits sur Blender (`docs/OBJETS_COULOIR.md`). Teryel, le salon et l'axxam restent à faire. La maquette a été fabriquée sur une machine sans carte graphique ; la fluidité et les sons n'ont jamais été vérifiés.
- **But final : un jeu entier avec exploration et énigmes, façon Resident Evil 7**, pas seulement la maquette de cinq minutes. Le couloir sert à mettre la méthode au point.
- Lire `docs/CONCEPT.md` (histoire, tradition et inventions) et `docs/TECHNIQUE.md` (section « Passer sur Unreal Engine »).

## Passage à Unreal, dans l'ordre

1. Relever la carte graphique, la mémoire vidéo, la RAM et le disque libre du PC, et dire franchement si ça suffit.
2. Unreal **5.8 ou plus** : le serveur MCP d'Epic n'existe pas avant. Projet dans `unreal/Ghriba/`, plugins `ModelContextProtocol`, `AllToolsets`, `HairStrands` (Groom), `AlembicHairImporter`, `PythonScriptPlugin`. Vérifier ces noms dans le dossier `Engine/Plugins` installé.
3. Console de l'éditeur : `ModelContextProtocol.StartServer`, puis `ModelContextProtocol.GenerateClientConfig ClaudeCode`, puis relancer la session Claude.
4. Importer le couloir d'abord, l'éclairer avec Lumen, montrer le résultat. Ensuite Teryel, puis le salon et l'axxam, puis l'histoire.

## Session Blender : refaire les objets du couloir

Trois sessions travaillent en même temps. **La session cloud refait les 23 objets du couloir sur Blender ; la session GPU (section suivante) fait le reste de la maison ; la session Unreal, sur le PC de Mehdi, rend le jeu jouable et importe les objets.** Demande de Mehdi : tout modéliser sur Blender, en réaliste, pour que ça s'intègre parfaitement.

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

## Session GPU : le reste de la maison, avec Blender sur Google Colab

Session locale sur le PC de Mehdi, reliée à Colab par le serveur MCP officiel de Google (`colab` dans `.mcp.json`, version figée). Le PC n'a ni Blender ni carte graphique suffisante : Blender tourne sur Colab.

**À faire, dans cet ordre**
1. Connexion : `open_colab_browser_connection` ouvre un onglet Colab. Mehdi s'y connecte à son compte Google et choisit un GPU (Exécution > Modifier le type d'exécution). Vérifier avec `nvidia-smi`, puis avec un rendu Cycles qui utilise vraiment le GPU.
2. Salon : refaire `salon()` de `pipeline/level.py` en réaliste, objet par objet. Ambiance : `media/tele.png`.
3. Axxam : pareil avec `axxam()`. Ambiance : `media/axxam.png` et `media/metier.png`.
4. Petits objets de `dynamic()` : `cle`, `bracelets`, `lettre`, `sel` (`porte_ancienne` est à la session cloud).
5. Matières : donner de vraies textures à celles qui sont unies (`UNIS` dans `game/scripts/matieres.gd`), dans toute la maison. Faire sur le GPU les usures, saletés et ombres de contact.
6. Les autres lieux du jeu, seulement quand Mehdi aura validé leur plan.

**À ne pas toucher** : les 23 objets du couloir (session cloud), `unreal/`, Teryel, et les fichiers existants de la maquette (`pipeline/level.py`, `game/assets/models/*.glb`, textures existantes).

**Livrer** : scripts `pipeline/objets_salon.py` et `pipeline/objets_axxam.py` ; un `.glb` par objet dans `game/assets/models/salon/` et `game/assets/models/axxam/`, petits objets dans `game/assets/models/objets/` ; une image par objet dans `media/objets/`, regardée avant de dire que l'objet est bon. Les règles « Pour que l'import marche du premier coup » s'appliquent, dans le même repère que `level.py`, avec un fichier par mur, sol et plafond (Lumen l'exige). Au plus 60 000 triangles par objet et 400 000 par pièce. Une matière ajoutée ou refaite prend un nom nouveau, en 1024, ou 2048 pour les grandes surfaces. Tenir la liste des objets, avec leurs limites et leurs matériaux, dans `docs/OBJETS.md`.

**Colab** : la machine s'efface à la déconnexion, donc rapatrier après chaque objet. Le dépôt est privé : ne mettre dans le notebook ni jeton GitHub, ni mot de passe, ni information personnelle, et envoyer seulement les scripts et textures utiles. Demander à Mehdi avant de monter son Google Drive ou de télécharger des fichiers. Ne pas contourner les limites de la version gratuite ; un abonnement est une décision de Mehdi.

**Dossier partagé avec la session Unreal** : rester sur `main`, ajouter les fichiers un par un (jamais `git add -A` ni `git add .`), valider avec `git commit -- <fichiers>`, sans remise, changement de branche ni annulation des modifications des autres.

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
- Le visage de Teryel est validé : ne pas le refaire. Les cheveux et le corps ont été refaits après critique ; attendre l'avis sur la nouvelle version.
- Regarder chaque rendu avant de dire qu'il est bon.
- Travailler sur `main`, petits commits, pas de pull request sauf demande. `.uasset`, `.umap` et autres gros binaires par Git LFS ; ignorer `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- À faire relire par une personne qui parle kabyle : « Lli-yi tabburt, a yelli » et les tatouages.
