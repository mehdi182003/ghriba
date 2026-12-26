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
- **Modes graphiques** (`reglages.py`), 26 décembre 2026. Jeu lancé seul, plein écran, 1920×1080, sur ce portable : Mini 50 à 70 images par seconde, Bas 36 à 43, Moyen 29 à 39. Mémoire vidéo : 1,8 à 2,0 Go en Mini, 2,0 à 2,5 Go en Moyen (3,1 Go avant l'allègement). Haut (13 images par seconde la veille) et Max sont pour de meilleures cartes. La carte est bridée à 20 W : le mode performance du portable (Fn+Q) n'a pas été essayé.
- **Mini** : sans Lumen, une image dessinée à 62 % puis agrandie. Moins de lumière renvoyée par les murs, donc des ombres plus dures, mais la même ambiance. C'est le mode des ordinateurs faibles.
- **Choix au premier lancement** : au bout de 8 secondes sur l'écran titre, le jeu essaie les modes, mesure et garde le meilleur qui tient ; la touche B recommence. Sur ce portable, il choisit Moyen. Contrôlé aussi : un ancien fichier de réglages à quatre modes est repris sans être mal lu.
- **Corps de la joueuse** : environ 1 ms par image, ombre comprise. Les bras et la torche sont dessinés à part (« première personne », échelle 0,30) : ils n'entrent jamais dans un mur.
- **Définition dynamique** en Bas et en Moyen : Unreal dessine moins de points là où la carte peine (42 à 60 % en Moyen), pour tenir 32 ms par image. Sans elle : 24 images par seconde, avec une image semblable. Elle ne marche pas dans l'éditeur, qui garde un pourcentage fixe.
- **Écran agrandi par Windows (125 %)** : le jeu était dessiné en 1536×864 puis étiré, et paraissait bien plus rapide qu'il n'est. `bAllowHighDPIInGameMode=True` dans `DefaultEngine.ini` donne la vraie définition. Vérifier la ligne `resolution:` du journal avant de croire une mesure.
- **Lampes** (`lumieres.py`) : dans le couloir, la moitié du temps passé sur les lumières l'était pour des lampes d'autres pièces, cachées par les murs. Le jeu les éteint ; images comparées avec et sans dans 23 vues, sans différence visible.
- **Chargement des lieux** : Unreal n'y passe que quelques millisecondes par image. À 13 images par seconde, une pièce mettait plus de 5 secondes à venir et on se tenait dans le vide. `BP_Couloir.Voiler` met un écran noir et lève la limite jusqu'à ce que tout soit là.
- **Mode Max** : les réglages « cinématiques » d'Unreal (groupes à 4) et l'image à 100 % donnaient 2 images par seconde. Il garde les groupes à 3, avec une image à 85 %.
- **Fluidité par lieu**, éditeur, mode Haut, médianes en ms : couloir 52 à 78, salon 59, vieille maison 66, cuisine 66 à 83, cour 56 à 64, chambre 60 à 74, salle d'eau 66 à 76, sous-sol 77 à 82, moulin 44 à 73, source 50. Aucun lieu ne se détache : rien à alléger en priorité.
- **Forêt et école**, même mesure le 26 décembre 2026 : forêt 80 à 107 ms, sa grotte 55 à 70, école 82 à 102. Le reste de la maison était ce jour-là 10 à 30 % plus lent que la veille, sans doute à cause de la mémoire vidéo pleine : ne comparer que des mesures d'une même séance. En forêt, l'éclairage indirect de Lumen prend 70 des 105 ms ; dix de ses réglages essayés un par un (`COUTS` dans `essai_couloir.py`, essai `"mesure foret"`), aucun ne gagne plus de 10 %. Compter quelques images à 230 ms dans les secondes qui suivent l'arrivée.
- **Jeu lancé seul, 39 arrêts de la visite**, mode Moyen, 26 décembre 2026 : 25 à 34 ms par image partout, forêt et école comprises, sauf juste après l'arrivée, le temps que le lieu se charge (deux mesures à 45 et 64 ms). Le premier lancement après de gros changements reste noir plus d'une minute : Unreal prépare les effets. Le suivant est normal.
- **Mémoire vidéo dans l'éditeur** : 3,9 à 4,2 Go sur 4 pendant une partie. Il s'est figé une fois après deux heures d'essais, et la carte graphique a planté une autre fois (`DMA_PageFault`) pendant la visite, après une dizaine d'essais de suite : rouvrir l'éditeur entre deux séries. Le même parcours dans le jeu lancé seul reste à 2,5 Go au plus et ne plante pas.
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
- **Brume épaisse** (forêt, 26 décembre 2026) : dans la portée du brouillard volumétrique, 60 m ici, Unreal ne tient aucun compte de la couleur donnée au brouillard ; il ne montre que ce qui l'éclaire, et la nuit il reste noir. Lui donner une lueur propre, égale à ce qu'il absorbe (`build_maison.glow`), puis recapter le ciel : les troncs se découpent alors dans la brume et le sol reçoit un peu de jour bleu.
- **Changer de brume d'un lieu à l'autre** : `BP_Couloir.Embrumer`, selon l'endroit où se tient le joueur. Il n'y a toujours qu'un seul brouillard dans tout le jeu.
- **Lampe qui imite le ciel derrière une fenêtre** : la poser juste derrière la vitre, dans la pièce. Dehors, elle fait une tache claire sur la façade.
- **Import d'un grand morceau de roche** : environ dix secondes, parce que sa forme pour Lumen est recalculée à chaque réglage. Une forêt et une école : un quart d'heure.
- **Le Python d'Unreal n'a ni numpy ni PIL ni scipy** : un script de l'éditeur ne peut pas importer un script de préparation.
- **S'accroupir** : Unreal l'interdit par défaut (`can_crouch` dans les réglages de navigation du personnage). `Crouch()` ne fait alors rien, sans avertir : la touche C était morte jusqu'au 26 décembre 2026.
- **Accroupi, le joueur fait 80 cm** (yeux à 70 cm) : les étais de la galerie basse ne laissent que 86 à 90 cm. Debout, il monte des marches de 26 cm ; celles du sous-sol en font 24.
- **Aller partout à pied** : `atteinte.py` propage la capsule du joueur depuis l'entrée et dit quelles étapes de `enigmes.py` restent trop loin. Il a trouvé en une heure ce que les essais, qui téléportent le joueur, cachaient depuis trois jours : la trappe d'où l'on ne remontait pas, les poutres trop basses. À relancer après tout changement de décor. Au moulin et à la source, contrôlés le 26 décembre 2026, tout s'atteint ; à la source, le joueur arrivait 2 cm dans un mur.
- **Un objet caché reste un objet** : une étape qui en retire un lui ôte l'image et la collision, mais la recherche de ce qu'on regarde le trouvait encore par son centre. On attrapait le bouchon de la baignoire après l'avoir enlevé, invisible, et la main restait prise. `Recenser` (`build_physique.py`) écarte maintenant ce qui n'a plus de collision.
- **Un sol peut manquer en jeu et être là dans l'éditeur** : la zone de chargement de la rue s'arrêtait avant le portail de la cour. En sortant par là, le joueur tombait dans le vide ; les essais ne le voyaient que si la rue avait eu le temps de se décharger. Un lieu peut maintenant avoir plusieurs zones (`AREAS` dans `build_maison.py`), qui doivent se chevaucher de 2 m, et `atteinte.sols()` contrôle chaque sol où l'on peut marcher.
- **Une décision prise avant la première mesure est fausse** : Teryel lancée juste devant une porte fermée passait au travers, parce que « rien ne barre » valait vrai avant le premier regard. Garder un drapeau « déjà regardé » (`Sonde`).
- **Un personnage qui marche flotte à 2 cm du sol** : sa capsule garde toujours ce jeu. Descendre le corps d'autant (`build_teryel.FLOAT`), sinon les pieds ne touchent pas et le crâne dépasse d'autant sous un linteau.
- **Un point gardé dans une variable ne suit pas un lieu décalé** : la source est chargée à 400 m de la maison ; Unreal déplace ses objets, pas les positions qu'ils ont en mémoire. Les écrire par rapport à l'objet lui-même.
- **Tissu mouillé** : livré avec une transparence, il se lit mieux opaque. En trame, le voile de la mariée devenait une moustiquaire.
- Essais automatiques, une minute chacun : `essai_couloir.start()` pour le couloir, `tale=True` pour l'histoire, `tale="feu"` pour la vieille maison, `tale=["cuisine", "cour"]` pour toutes les énigmes de ces lieux.

## Fabriquer le jeu en `.exe`

`python unreal/scripts/construire.py essai` fabrique une version de contrôle avec journal ; `final zip` fabrique la version à donner et son `.zip`. L'éditeur doit être fermé. Relevé le 26 décembre 2026 :

- Une dizaine de minutes la première fois. `-skipcook` réutilise ce qui est déjà préparé, pour passer de `essai` à `final`.
- **Unreal cherche un éditeur propre au projet** (`GhribaEditor.target` introuvable) dès qu'un plugin absent par défaut est activé, ici `HairStrands`. `-unrealexe` lui montre celui d'Unreal.
- `Ghriba.uproject` réserve à l'éditeur le serveur MCP, Python et l'import Alembic : rien de tout cela ne part dans le jeu. `/Game/Essais` non plus.
- **GitHub refuse un fichier de plus de 2 Go** ; le premier paquet en faisait 2,5. Les deux tiers sont des textures : compression « RDO » activée dans `DefaultEngine.ini`. Le débruiteur du path tracer (`NNEDenoiser`), jamais utilisé, prenait 140 Mo : désactivé.
- **DirectX 11** : le paquet contient aussi ses effets. Avec `-dx11`, sans Nanite ni Lumen, le jeu prend 0,8 Go de mémoire vidéo au lieu de 2,3, à 31 à 35 images par seconde en Moyen. C'est la solution pour les vieux ordinateurs : le `.zip` contient un lanceur `Ghriba (ancien PC).cmd`.
- **Le `.exe` final est plus rapide que le jeu lancé par l'éditeur** : 30 à 100 images par seconde en Moyen selon le lieu, compteur du jeu, 39 arrêts de la visite, 2,2 Go de mémoire vidéo. Le `.zip` pèse 1,78 Go.
- **Publier** : `gh release create v0.1 build/exe/Ghriba_v0.1_Windows.zip`. Les réglages et la partie du joueur sont dans `%LOCALAPPDATA%\Ghriba\Saved`.
- Dans le `.exe`, un objet de niveau n'a plus le nom donné dans l'éditeur : le mode visite affiche celui du modèle.
- La version `essai` ouvre un port pour les outils de mesure d'Unreal : le pare-feu de Windows pose alors une question. Refuser ne gêne pas le jeu.
- La version `essai` note une erreur `GameFeatureData` au démarrage : ce réglage ne sert qu'à l'éditeur. Sans effet.

## Restes connus dans Unreal

- Teryel : mains un peu transparentes dans les gestes rapides (l'agrandissement TSR y contribue, sans tout expliquer) ; tache claire sur l'épaule sous la torche ; pas de Physics Asset, ni d'inertie des cheveux et des bijoux.
- La chaise du couloir est poussée par elle, pas renversée.
- Une porte enfoncée par elle n'est pas notée dans `Connait` : elle est réparée au rechargement.
- Aucun son n'a été écouté par une personne.
- Vu une fois sur une centaine de photos, dans le jeu lancé seul : le bas du mur du couloir côté cour tout noir. Sans doute une texture virtuelle arrivée trop tard. Pas revu depuis.
- Mode Haut : 13 images par seconde sur ce portable. À garder pour une meilleure carte.
- La mariée de la source vient en personne, dans le dos ; son reflet dans l'eau n'est pas fait. Voix de Settut et trois voix de la forêt : absentes.

## Suite proposée

1. Mesurer et régler les performances sur la machine cible.
2. Mixage sonore et vraies voix.
3. Cour extérieure sous la pluie, étable jouable, soupente.
4. Décider : rester sur Godot ou passer à Unreal avant de produire le jeu complet. La peau et les cheveux de Teryel perdent beaucoup entre Blender et Godot.
