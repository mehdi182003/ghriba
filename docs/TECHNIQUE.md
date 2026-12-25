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

## Unreal : ce qui marche, ce qui a coûté

Relevé sur le PC de Mehdi (RTX 3050 portable 4 Go bridée à 20 W, 16 Go de RAM), Unreal 5.8.

- Un niveau par lieu, assemblés dans `/Game/Maison/Maison` et chargés à l'approche du joueur. Le brouillard et les réglages d'image viennent du couloir, une seule fois pour toute la maison.
- Tout mécanisme se remet en état d'après `BP_Couloir.Connait` : un lieu quitté puis repris est un lieu neuf.
- **Modes graphiques** (`reglages.py`), 25 décembre 2026. Jeu lancé seul, plein écran, vraie définition 1920×1080, médiane sur huit lieux : Bas 41 images par seconde, Moyen 31, Haut 13. Mémoire vidéo : 2,7, 3,2 et 3,6 Go. Le premier lancement se fait en Moyen, presque identique à Haut à l'œil ; la touche B refait le choix sur n'importe quel ordinateur. La carte est bridée à 20 W : le mode performance du portable (Fn+Q) n'a pas été essayé.
- **Définition dynamique** en Bas et en Moyen : Unreal dessine moins de points là où la carte peine (42 à 60 % en Moyen), pour tenir 32 ms par image. Sans elle : 24 images par seconde, avec une image semblable. Elle ne marche pas dans l'éditeur, qui garde un pourcentage fixe.
- **Écran agrandi par Windows (125 %)** : le jeu était dessiné en 1536×864 puis étiré, et paraissait bien plus rapide qu'il n'est. `bAllowHighDPIInGameMode=True` dans `DefaultEngine.ini` donne la vraie définition. Vérifier la ligne `resolution:` du journal avant de croire une mesure.
- **Lampes** (`lumieres.py`) : dans le couloir, la moitié du temps passé sur les lumières l'était pour des lampes d'autres pièces, cachées par les murs. Le jeu les éteint ; images comparées avec et sans dans 23 vues, sans différence visible.
- **Chargement des lieux** : Unreal n'y passe que quelques millisecondes par image. À 13 images par seconde, une pièce mettait plus de 5 secondes à venir et on se tenait dans le vide. `BP_Couloir.Voiler` met un écran noir et lève la limite jusqu'à ce que tout soit là.
- **Mode Max** : les réglages « cinématiques » d'Unreal (groupes à 4) et l'image à 100 % donnaient 2 images par seconde. Il garde les groupes à 3, avec une image à 85 %.
- **Fluidité par lieu**, éditeur, mode Haut, médianes en ms : couloir 52 à 78, salon 59, vieille maison 66, cuisine 66 à 83, cour 56 à 64, chambre 60 à 74, salle d'eau 66 à 76, sous-sol 77 à 82, moulin 44 à 73, source 50. Aucun lieu ne se détache : rien à alléger en priorité.
- **Mémoire vidéo** : 3,9 Go sur 4 dans l'éditeur pendant une partie. Il s'est figé une fois, mémoire pleine, après deux heures d'essais enchaînés : le rouvrir de temps en temps.
- **Matières grises dans le jeu lancé seul** : l'éditeur ajoute tout seul l'autorisation Nanite manquante, le jeu non. `controle.usages()` après chaque import ; 104 matières corrigées le 25 décembre 2026.
- **Réglages de navigation** : lus au démarrage de l'éditeur seulement. Les changer dans `DefaultEngine.ini` demande de le rouvrir.
- **Premier affichage de la maison entière** dans l'éditeur : un plantage de la carte graphique (`DEVICE_HUNG`, ombres virtuelles et Lumen en même temps), une fois. Le jeu lancé seul a démarré normalement.
- **Teryel coûtait 220 ms par image à elle seule** (290 contre 71, à 2 m, mode Haut dans l'éditeur) : 98 ms rien que pour son ombre, à cause des 320 000 triangles du corps. Corps passé en Nanite et ombre portée par une forme simplifiée : 5 ms. Les cheveux en bandes ne coûtent rien de mesurable ; les vraies mèches, montrées seulement à moins de 1,3 m, 5 à 9 ms.
- **Vraies mèches** : ne jamais démarrer avec `r.HairStrands.Strands` à 0, Unreal ne les fabrique alors plus du tout, même après retour à 1.
- **Lune du dehors** : 5 ms, et presque invisible de l'intérieur. `BP_Couloir.Lune` l'éteint quand le joueur est dans le couloir, le salon, la chambre ou la vieille maison. Les autres lumières coûtent chacune moins de 2 ms.
- **Navigation** : Unreal 5.8 ignore `CellSize` et lit `NavMeshResolutionParams`, 19 cm par défaut : trop grossier pour des portes de 80 cm. Réglé à 5 cm dans `DefaultEngine.ini`.
- **Changer de lieu** : c'est `BP_Couloir` qui fait le voyage (`Voyager`, `Arriver`), jamais l'étape elle-même : elle disparaît avec le lieu quitté, et le reste de ce qu'elle devait faire avec.
- **Une fenêtre de dialogue fige tous les scripts de l'éditeur** : ajouter deux fois le même niveau à la maison en ouvre une. Le script retire d'abord les anciens.
- **Lire une animation dont le squelette manque ferme l'éditeur** : contrôler le squelette avant, et l'enregistrer avec les maillages.
- Écrire un Blueprint par script : chercher un nœud par son nom coûte 0,1 à 0,4 s, le créer par sa fonction 1 ms. La table `DIRECT` de `build_joueur.py` évite la recherche (couloir : 123 s, puis 27 s).
- Essais automatiques, une minute chacun : `essai_couloir.start()` pour le couloir, `tale=True` pour l'histoire, `tale="feu"` pour la vieille maison, `tale=["cuisine", "cour"]` pour toutes les énigmes de ces lieux.

## Restes connus dans Unreal

- Teryel : mains un peu transparentes dans les gestes rapides (l'agrandissement TSR y contribue, sans tout expliquer) ; tache claire sur l'épaule sous la torche ; pas de Physics Asset, ni d'inertie des cheveux et des bijoux.
- La chaise du couloir est poussée par elle, pas renversée.
- Une porte enfoncée par elle n'est pas notée dans `Connait` : elle est réparée au rechargement.
- Aucun son n'a été écouté par une personne.
- Vu une fois sur une centaine de photos, dans le jeu lancé seul : le bas du mur du couloir côté cour tout noir. Sans doute une texture virtuelle arrivée trop tard. Pas revu depuis.
- Mode Haut : 13 images par seconde sur ce portable. À garder pour une meilleure carte.
- Reflet de la mariée, voix de Settut, sons de la meule et de la pompe : absents.

## Suite proposée

1. Mesurer et régler les performances sur la machine cible.
2. Mixage sonore et vraies voix.
3. Cour extérieure sous la pluie, étable jouable, soupente.
4. Décider : rester sur Godot ou passer à Unreal avant de produire le jeu complet. La peau et les cheveux de Teryel perdent beaucoup entre Blender et Godot.
