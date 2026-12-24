# Sons de Teryel, de la maison et de la chasse

106 fichiers dans `game/assets/audio/` (`teryel/`, `maison/`, `chasse/`), en plus des 35 sons de la maquette. Tout est calculé par `pipeline/sons_teryel.py` : cordes vocales, gorge, souffle, os, ongles, peau nue sur le carrelage. Aucun enregistrement, aucun échantillon.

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

Refaire : `python pipeline/sons_teryel.py` ; mesurer : `... controle` ; remonter la scène : `... scene`.
