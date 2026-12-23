# Où reprendre (session cloud, 23 décembre 2026)

Note de travail, à effacer une fois la chambre finie.

## Fini

- **Cuisine et cour** : modèles, images par objet, fiche, plan et énigme. Reste à regarder : les vues `media/lieux/cour_nuit.png` et `cour_lampe.png`, et les images refaites de `flaque`, `chaine_chien`, `herbes_cour`, `raccord_couloir`, `chaises_cuisine`, `pain_table`, `couvert_table`. Reste à rendre : `cour_puits`, `cuisine`, `cuisine_buffet`, avec `pipeline/vue_piece.py`.

## En cours : chambre de Nna Tassadit

Limites : x de -5,35 à -1,15 ; y de 7,80 à 10,85. Porte dans le mur gauche du couloir, y de 9,02 à 9,88. Fichiers dans `game/assets/models/chambre/`.

| Script | Fait |
|---|---|
| `textures_chambre.py` | toutes les matières, y compris certaines pas encore utilisées : `amendil`, `toile_araignee`, `cahier_nna`, `tirage_date`, `mains_glace` |
| `objets_chambre.py` | murs, sol, plafond, mur du couloir percé, porte et ses deux planches clouées, fenêtre et persiennes, rideaux de dentelle |
| `objets_lit.py` | lit, sommier, matelas, drap, oreillers, couverture, table de nuit, réveil, petits objets, pantoufles, valise, tapis |
| `objets_armoire.py` | armoire à glace seulement |

**À corriger d'abord**
- `armoire` : la reconstruire. Le script a changé après le dernier `.glb` (soleils sculptés moins enfoncés, matière `glace_armoire`).
- `couverture_lit` : la reconstruire (allégée dans le script). `forme_couverte` n'a jamais été construite.
- `reveil` et `objets_nuit` : regarder l'image après correction (réveil qui flottait, verre d'eau opaque).
- `DECOUPES` dans `atelier.py` : y ajouter `dentelle`, `toile_araignee` et `mains_glace`.

**Reste à modéliser**
- Armoire : drap qui couvre la glace (et sa version tombée), mains sur la glace, robes, piles de linge, cahier sous le plancher.
- Commode à dessus de marbre (mur du salon, x de -3,05 à -2,00) et ce qu'elle porte : flacons, coffret, bijoux, photo datée.
- Poêle et son tuyau (vers x -1,55 ; y 8,20), chaise et vêtements derrière la porte, foulard sur le lit, plafonnier, interrupteur, toiles d'araignée, gravats, sel au seuil.
- Clé du moulin sur un clou au-dessus de la commode, visible seulement dans le miroir.

**Ensuite** : images finales, passage du joueur, 400 000 triangles au plus pour la pièce, `docs/LIEUX.md`, `fiche.py` puis `docs/OBJETS.md`, `tout.sh`.

## Après

Salle d'eau (x de 4,76 à 7,05 ; y de 1,55 à 3,62, porte déjà faite sur la cour) et façade, avec un extérieur minimal derrière le portail.
