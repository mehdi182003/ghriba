# Choix techniques

## Moteur : Godot 4.6, rendu Forward+

Unreal 5 a un plafond visuel plus haut (Lumen, Nanite, MetaHuman). Godot a été choisi pour cette maquette parce que tout le projet est fait de fichiers texte et de scripts : il se génère, se teste et s'exporte pour Windows sans ouvrir d'éditeur ni disposer d'un GPU. Les modèles (glTF), textures et sons sont standards et passeraient dans Unreal. Seuls les scripts et shaders seraient à refaire.

## Éclairage

Le réalisme vient surtout de là.

- **Lumière directe** en temps réel, avec ombres : lampe torche, feu, ampoule, lune, télévision, bougies.
- **Lumière indirecte** précalculée dans Cycles. Une image par pièce, et dans chaque canal (R, V, B) une source différente. Le shader multiplie chaque canal par l'intensité du moment, donc les rebonds vacillent avec le feu et disparaissent quand l'ampoule claque, pour le prix d'une seule lecture de texture.
- Même unité des deux côtés : puissance Cycles = 4π² × énergie Godot, avec atténuation en 1/d². `pipeline/lights.py` est la seule source de vérité.
- Brouillard volumétrique, SSAO, SSIL, SSR, tonemapping AgX, puis une passe finale de grain, vignette et aberration.

| Canal | Couloir | Salon | Axxam |
|---|---|---|---|
| R | ampoule | bougies | foyer |
| V | lune | lune | lune |
| B | télévision | télévision | lampe à huile |

**Après toute modification de `level.py`**, relancer `bake.py` pour la pièce touchée : le dépliage change et l'ancienne lumière ne correspond plus.

## Matières

- `surface.gdshader` : cas général.
- `mur.gdshader` : peinture à l'huile sous 1,35 m, chaux au-dessus, qui s'écaillent sur l'enduit nu près des sources d'humidité.
- `peau.gdshader` : peau, dents et yeux de Teryel. Les yeux renvoient la lampe comme ceux d'un animal.
- `tissu.gdshader` : robe, animée par un courant d'air.
- `cheveux.gdshader` : 7 200 mèches en rubans toujours tournés vers la caméra, éclairage de Kajiya-Kay. La direction du brin voyage dans la normale.

## Code du jeu

| Fichier | Rôle |
|---|---|
| `scripts/main.gd` | assemblage, touches |
| `scripts/monde.gd` | maison, lumières, feu, décalcomanies, collisions |
| `scripts/joueur.gd` | déplacement, caméra, lampe et son faux rebond |
| `scripts/teryel.gd` | la créature |
| `scripts/recit.gd` | l'histoire, sous forme d'états |
| `scripts/demo.gd` | captures, film, test automatique |

## Limites connues

- **Performances non mesurées sur un vrai GPU.** La maquette a été développée sur une machine sans carte graphique. Environ 850 000 triangles, aucune optimisation (ni niveaux de détail, ni occlusion).
- **Sons jamais écoutés** pendant le développement : synthétisés et réglés sur le papier. Volumes et timbres sont à juger à l'oreille.
- Les voix sont synthétiques, à remplacer par une comédienne.
- Teryel n'a pas de déplacement continu : elle apparaît, se rapproche entre deux clignotements, saisit.
- Pas de menu d'options, pas de sauvegarde.

## Passer sur Unreal Engine

Préparé, **mais jamais essayé dans Unreal** : la machine qui a fabriqué la maquette n'a pas de carte graphique.

| Élément | Fichier | Dans Unreal |
|---|---|---|
| Pièces, objets, Teryel (squelette et animations) | `game/assets/models/*.glb` | import glTF |
| Cheveux, 7 200 brins | `unreal/teryel_cheveux.abc` (`pipeline/unreal.py`) | plugins *Groom* et *Alembic Groom Importer*, puis lier le groom à la tête |
| Textures | `game/assets/textures/*.webp` | à convertir en PNG si l'import WebP est refusé ; `orm` = occlusion, rugosité, métal ; relief au format OpenGL (inverser le vert) |
| Sons | `game/assets/audio/` | à convertir en WAV si besoin |

À refaire : matériaux (peau, cheveux, tissu), éclairage (Lumen remplace les lumières précalculées), logique du jeu (`scripts/*.gd`).

## Suite proposée

1. Mesurer et régler les performances sur la machine cible.
2. Mixage sonore et vraies voix.
3. Cour extérieure sous la pluie, étable jouable, soupente.
4. Décider : rester sur Godot ou passer à Unreal avant de produire le jeu complet. La peau et les cheveux de Teryel perdent beaucoup entre Blender et Godot.
