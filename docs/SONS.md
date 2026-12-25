# Sons de Teryel, de la maison et de la chasse

138 fichiers dans `game/assets/audio/` (`teryel/`, `maison/`, `chasse/`, `moulin/`, `source/`), en plus des 35 sons de la maquette. Tout est calculé, rien n'est enregistré : Teryel, la maison et la chasse par `pipeline/sons_teryel.py`, les mécanismes et l'eau par `pipeline/sons_objets.py`.

**Voix refaite le 25 décembre 2026** (`cri_*`, `grogne_*`, `rale_*`, `souffle*`, `rire_*`, `se_deplie`, `sursaut_*`, `disparait`) : elle vient maintenant d'un corps de 2,35 m. Les cordes vocales sont simulées (deux plis de chair inégaux poussés par les poumons), avec un conduit de 24 cm, de fausses cordes plus lourdes et la cage thoracique. **Les jouer à hauteur normale (1.0)** et retirer la seconde couche grave ajoutée pour la capture. Les cris vont de 60 à 400 Hz environ, contre 370 à 750 avant. Aucun enregistrement, aucun échantillon.

**Ils n'ont pas été écoutés par la session qui les a faits**, seulement mesurés : niveau, saturation, silence, raccord des boucles, spectres dans `media/sons/`. À écouter au casque avant de les garder. `media/sons/scene_cachette.mp3` donne une idée de l'ensemble : 74 secondes dans l'armoire.

## Dans Unreal

- Convertir en WAV si l'import refuse l'OGG.
- Sons en **mono** : un objet les émet. Les placer sur lui avec atténuation, et laisser Unreal ajouter la pièce (réverbération) et les murs (occlusion : filtrer l'aigu quand une porte est fermée).
- Sons en **stéréo** : ambiances et musique, joués sans position.
- Les noms finissant par `_boucle` se répètent sans coupure.
- Les fichiers numérotés sont des variantes : en tirer une au hasard, jamais deux fois la même de suite, avec ±6 % de hauteur et ±2 dB.

## Corps et voix de Teryel (`teryel/`, mono sauf indication)

| Fichiers | Quand | Portée |
|---|---|---|
| `pas_nu_carreaux_1..6`, `pas_nu_terre_1..6` | à chaque contact du pied, selon le sol | 14 m |
| `main_sol_1..6` | contact de la main dans `quatre_pattes` et `descend_plafond` | 12 m |
| `etoffe_1..4`, `collier_1..3` | un pas sur deux ; tout geste brusque | 6 m |
| `robe_traine_boucle` | `traine`, `traque` | 8 m |
| `souffle_1..4`, `souffle_proche_boucle` | en permanence à moins de 3 m ; c'est ce qu'on entend depuis une cachette | 4 m |
| `renifle_1..3` | `renifle`, et devant la cachette | 5 m |
| `rale_1..4` | `attente`, `traque`, toutes les 8 à 20 s | 15 m |
| `grogne_1..3` | elle a entendu quelque chose (`ecoute`, `cherche`) | 18 m |
| `cri_teryel_1..3` | elle t'a vu (`cri`, `jaillit`) ; pas plus d'une fois par minute | toute la maison |
| `cri_brulee_1..2` | `brulee` (sel, feu) | toute la maison |
| `cri_loin` (stéréo) | dehors, la nuit, depuis l'autre versant | sans position |
| `rire_1..3` | après avoir perdu ta trace, rarement | 20 m |
| `pleure_1..3` | derrière une porte fermée, pour t'attirer | 12 m |
| `berceuse_boucle` | `berce`, `tissage` | 15 m |
| `murmure_boucle` (stéréo) | derrière la porte ancienne, l'oreille collée | sans position |
| `os_craque_1..6` | `demi_tour`, `ecoute`, début de `jaillit` ; 6 est le plus long | 10 m |
| `se_deplie` | `se_deplie` (8,4 s) | 15 m |
| `griffes_bois_1..3` | `griffe`, `ouvre_armoire` | 15 m |
| `griffes_mur_1..3`, `griffes_longues` | `traque` le long du couloir | 18 m |
| `rampe_plafond_boucle`, `chute_plafond` | au-dessus du joueur, puis `descend_plafond` | 12 m |
| `s_effondre` | `s_effondre` : le souffle s'arrête au milieu | 12 m |
| `mange_1..2` | `mange` | 10 m |

## Maison (`maison/`)

`maison_craque_1..6` (une toutes les 20 à 60 s, loin du joueur), `volet_1..3`, `goutte_1..4`, `corde_puits_boucle`, `vent_cheminee_boucle`, `radio_boucle`, `telephone_sonne`, `telephone_souffle_boucle` (dans le combiné, ligne coupée) sont en mono. `cave_boucle` (sous-sol), `chacal_loin_1..2` et `chouette_1..2` (dehors) sont en stéréo.

### Mécanismes et eau (ajoutés le 25 décembre 2026, mono)

| Fichiers | Quand | Portée |
|---|---|---|
| `pompe_grippee_1..2` | la pompe avant l'huile : l'axe hurle, rien ne monte | 15 m |
| `pompe_1..4` | un coup de levier (1,8 s) une fois huilée ; l'eau arrive à 0,7 s | 15 m |
| `robinet_tousse` | on ouvre un robinet pendant la coupure d'eau (6,5 s) | 10 m |
| `robinet_boucle` | le filet d'eau dans l'émail | 6 m |
| `gaz_allume`, `gaz_boucle` | allumette puis brûleur (prend à 1,2 s) ; la flamme | 6 m |
| `bouilloire_chauffe` | 24 s : l'émail claque, l'eau chante, se tait un peu, puis bout ; enchaîner sur `bouilloire_boucle` | 8 m |
| `planche_arrachee_1..4`, `planche_tombe_1..2` | la hachette sous une planche clouée ; la rupture tombe à 0,9 s, 0,5 s, 1,25 s et 0,7 s | 25 m, elle entend |

## Moulin (`moulin/`, mono)

| Fichiers | Quand | Portée |
|---|---|---|
| `meule_demarre` | on pousse le bras (6 s) : rien, un craquement à 1,6 s, puis la pierre part ; enchaîner sur `meule_boucle` | 25 m |
| `meule_boucle` | un tour en 9 s ; suivre la vitesse réelle avec la hauteur, de 0,6 à 1,2 | 25 m |
| `axe_moulin_boucle` | en même temps, sur l'axe : il se plaint une fois par tour | 20 m |
| `meule_arrete` | elle s'arrête et retombe dans son creux (à 3,4 s) | 25 m |
| `pressoir_vis_1..3` | un quart de tour de vis | 15 m |
| `huile_boucle` | l'huile dans la jarre | 5 m |

## Source (`source/`, mono)

`filet_eau_boucle` (un par goulotte, décalés de quelques secondes et de ±8 % de hauteur), `bassin_boucle` (le débordement vers le lavoir), `pas_eau_1..4` (pieds nus dans une main d'eau : la mariée, ou le joueur).

## Forêt (`foret/`)

| Fichiers | Quand | Portée |
|---|---|---|
| `vent_chenes_boucle` (stéréo) | ambiance de toute la forêt : la rafale, puis les feuilles sèches un tiers de seconde après | partout |
| `branche_craque_1..3` | un tronc qui travaille, loin ; au hasard, toutes les 40 s à 2 min | 60 m |
| `ruisseau_boucle` (stéréo) | sous la passerelle | 25 m |
| `barriere` | on pousse la barrière ; le bras tape son poteau à 3,2 s | 30 m |
| `planche_eau` | la planche cède sous le pied, l'eau la prend à 1,2 s | 30 m |
| `pas_feuilles_1..5` | un pas dans les feuilles | 12 m, elle entend |
| `bracelets_vent_boucle` (stéréo) | les bracelets pendus à la falaise. **Entre les rafales ils se taisent plusieurs secondes : c'est là qu'il faut écouter les portes** | 20 m |
| `bracelets_elle_1..3` | les siens, derrière la porte de droite, pendant qu'elle parle : plus graves, plusieurs à la fois | 8 m |
| `porte_pierre_1..2` | une des trois portes s'ouvre ; la 1 pour un vide derrière, la 2 quand il n'y a que de la terre | 25 m |

Les voix des trois portes ne sont pas faites : il faut de vraies personnes, comme pour Settut. En attendant, `voix_porte` et `voix_ghriba` de la maquette conviennent.

## École (`ecole/`, mono)

| Fichiers | Quand | Portée |
|---|---|---|
| `portail_ecole` | le portail de tôle traîné sur le gravier | 40 m |
| `drisse_boucle` | la corde du mât qui tape le fer, plus ou moins fort avec le vent | 40 m |
| `verre_pas_1..3` | on marche sur les vitres cassées ; il entend | 15 m |
| `abattant_1`, `abattant_2` | un pupitre qu'on ouvre, qu'on laisse retomber | 10 m |
| `ardoise_posee_1..2` | une ardoise posée à sa place sous le tableau | 8 m |
| `craie_1..3` | la craie sur le tableau ou sur l'ardoise ; la 3 crisse à 1,3 s. **À jouer aussi sans personne au tableau** | 12 m |
| `cloche_maitre_1..2` | la clochette du bureau : agitée, renversée | 25 m |
| `cloche_cour` | la cloche de la cour sonne seule, sept coups, le dernier après un silence | 150 m |
| `berrak_dort_boucle` | il dort sur le dernier pupitre. **S'il s'arrête de respirer, s'arrêter aussi** | 12 m |
| `berrak_bouge_1..3` | il change de pupitre pendant que la lampe est tournée ; il se pose à 1,0, 1,15 et 1,3 s | 20 m |
| `berrak_poids` | il a senti le joueur respirer : 5,2 s, le plus fort à 3,2 s, puis noir | sans distance |

## Chasse (`chasse/`, stéréo)

| Fichier | Quand |
|---|---|
| `presence_boucle` | elle est dans la pièce et tu ne l'as pas vue ; volume selon la distance |
| `cachette_boucle` | tu es caché : ton cœur, ton souffle retenu ; couper le reste à -12 dB |
| `reperee` | elle tourne la tête vers toi (3 s, tout est aspiré) |
| `sursaut_1..4` | apparition. Trois ou quatre dans tout le jeu, pas plus : au-delà, ils ne font plus peur |
| `poursuite_boucle` | course : bendirs à dix temps, 168 à la minute |
| `disparait` | `recule_noir` : le cri à l'envers, puis le sol qui s'en va |

Le silence compte autant : couper toutes les ambiances 1 à 2 secondes avant un `sursaut` ou la fin de `s_effondre`.

Refaire : `python pipeline/sons_teryel.py` , `python pipeline/sons_objets.py` et `python pipeline/sons_lieux.py` ; mesurer : `... controle` ; remonter la scène : `... scene`.
