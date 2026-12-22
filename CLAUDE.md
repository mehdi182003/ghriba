# GHRIBA — consignes pour Claude Code

Jeu d'horreur PC à la première personne (style Outlast / Resident Evil 7), inspiré des contes kabyles et du Maghreb. Priorité : **un rendu beau et réaliste**. Échanges, docs et messages de commit en français ; code et commentaires en anglais.

## Où on en est

- Une maquette jouable d'environ cinq minutes existe dans `game/` (Godot 4.6). Elle est finie et sert de **référence** : ambiance, plan des pièces, histoire, sons. Images dans `media/`.
- **Décision : le jeu passe sur Unreal Engine.** Rien n'a encore été fait ni essayé dans Unreal. La maquette a été fabriquée sur une machine sans carte graphique ; la fluidité et les sons n'ont jamais été vérifiés.
- Lire `docs/CONCEPT.md` (histoire, tradition et inventions) et `docs/TECHNIQUE.md` (section « Passer sur Unreal Engine »).

## Passage à Unreal, dans l'ordre

1. Relever la carte graphique, la mémoire vidéo, la RAM et le disque libre du PC, et dire franchement si ça suffit.
2. Unreal **5.8 ou plus** : le serveur MCP d'Epic n'existe pas avant. Projet dans `unreal/Ghriba/`, plugins `ModelContextProtocol`, `AllToolsets`, `HairStrands` (Groom), `AlembicHairImporter`, `PythonScriptPlugin`. Vérifier ces noms dans le dossier `Engine/Plugins` installé.
3. Console de l'éditeur : `ModelContextProtocol.StartServer`, puis `ModelContextProtocol.GenerateClientConfig ClaudeCode`, puis relancer la session Claude.
4. Importer le couloir d'abord, l'éclairer avec Lumen, montrer le résultat. Ensuite Teryel, puis le salon et l'axxam, puis l'histoire.

## Ce qu'il faut savoir sur les fichiers

- `game/assets/models/*.glb` : géométrie, UV, squelette, animations. Les matériaux y sont vides : **leur nom** désigne le jeu de textures. `game/scripts/matieres.gd` donne les réglages, les matériaux unis (`UNIS`, couleurs linéaires) et la peau.
- Textures `<nom>_{albedo,normal,orm}.webp` : `orm` = occlusion, rugosité, métal, en linéaire. Relief au format OpenGL : inverser le vert pour Unreal.
- `game/assets/lights.json` : lumières en mètres, axes de Blender (Z vers le haut). Les intensités sont propres à la maquette, à régler à l'œil.
- `unreal/teryel_cheveux.abc` : 7 200 brins. Vérifier l'échelle et l'épaisseur après l'import : sans attribut `groom_width`, Unreal peut prendre 1 cm par cheveu.
- Teryel : un forum signale qu'Unreal 5.8 découpe parfois un glTF à plusieurs maillages en plusieurs Skeletal Mesh. À vérifier à l'import.
- `pipeline/` régénère tout depuis Python et Blender (`pipeline/tout.sh`).

## Règles

- La seule matière première extérieure est l'anatomie de base de Teryel (Human Base Meshes de Blender, CC0). Tout le reste est fabriqué ici. Demander avant d'ajouter un asset extérieur, Megascans compris.
- Le visage de Teryel est validé : ne pas le refaire. Les cheveux et le corps ont été refaits après critique ; attendre l'avis sur la nouvelle version.
- Regarder chaque rendu avant de dire qu'il est bon.
- Travailler sur `main`, petits commits, pas de pull request sauf demande. `.uasset`, `.umap` et autres gros binaires par Git LFS ; ignorer `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- À faire relire par une personne qui parle kabyle : « Lli-yi tabburt, a yelli » et les tatouages.
