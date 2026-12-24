# Teryel, troisième version

Écrit par `python pipeline/fiche_teryel.py`, d'après le fichier livré. **Rien n'a été essayé dans Unreal.** Films et images des scènes : `media/scenes/`.

Le visage validé, les 52 os d'origine et les noms `attente`, `marche`, `saisie`, `tissage` n'ont pas changé. Ce qui est nouveau : des jambes et des bras entiers sous la robe, 40 mouvements, et une robe qui bouge vraiment.

## Fichiers

| Fichier | Contenu |
|---|---|
| `game/assets/models/teryel_v3.glb` | corps, robe, fouta, collier : 320 779 triangles, 192 os, 40 animations à 30 images/s |
| `game/assets/models/teryel_v3_bracelets.glb` | bracelets volés, sur le même squelette : 14 000 triangles. À montrer ou cacher selon l'histoire |
| `teryel_v2_cheveux*.abc` | cheveux (Groom), inchangés |

| Matière | Triangles | Texture |
|---|---|---|
| `teryel_bouche` | 12 000 | 1024 px |
| `teryel_tete` | 80 000 | 4096 px |
| `oeil` | 7 680 | 1024 px |
| `teryel_main` | 43 000 | 4096 px |
| `teryel_ongles` | 7 520 | 1024 px |
| `teryel_parure` | 58 580 | 1024 px |
| `teryel_bras` | 18 000 | 2048 px |
| `teryel_jambe` | 34 000 | 2048 px |
| `teryel_robe` | 46 000 | 4096 px |
| `teryel_fouta` | 13 999 | 2048 px |
| `argent_emaille` | 166 | 1024 px |
| `argent_use` | 13 382 | 1024 px |
| `corail` | 452 | 512 px |

## La robe

- Chaque mouvement a été calculé avec un vrai tissu (gravité, plis, chocs contre le corps, le sol et les meubles). Le résultat est porté par 140 os supplémentaires, dont le nom commence par `e_` : 80 pour la robe et la fouta, 30 par manche.
- Dans Unreal, **ne pas ajouter Chaos Cloth par-dessus** : la robe est déjà dans l'animation, sans coût de calcul.
- Les os `e_` n'obéissent qu'à l'animation. En cas de mélange de deux animations (Blend), 0,15 à 0,25 s suffisent ; au-delà la robe paraît molle.
- Pour un geste ajouté dans Unreal (regard vers le joueur, main posée par IK), ne toucher que la tête, le cou et les bras.

## Les cheveux

Ils sont simulés par le Groom d'Unreal, pas par l'animation. Pour retrouver ce que montrent les films :

- attacher les trois Grooms à l'os `head` ; épaisseur 0,08 mm à la racine, 0,03 mm à la pointe ;
- activer la simulation, gravité normale, amortissement assez fort (cheveux gras et lourds), collision avec un Physics Asset : tête, cou, buste, épaules, bras ;
- la première seconde après une apparition, réinitialiser la simulation (`Reset Simulation`), sinon ils traversent la pièce.

## Les mouvements

- La racine (`root`) avance avec le corps : activer **Root Motion**. Elle regarde vers -Y dans Blender ; « avance » est la distance parcourue pendant le mouvement.
- « Boucle » : le début et la fin se raccordent.
- Les distances aux objets sont dans la description : les respecter, sinon les mains passent à travers.

| Nom | Durée | Avance | Vitesse | Ce qu'elle fait | Sons (`docs/SONS.md`) |
|---|---|---|---|---|---|
| `attente` (boucle) | 8,0 s | — | — | Debout, elle respire. Le cou craque, la tête se remet d'aplomb par à-coups. Les doigts ne s'arrêtent jamais. | rale, souffle |
| `marche` (boucle) | 2,2 s | 1,21 m | 0,55 m/s | Marche lourde : la jambe gauche traîne, le corps tombe dessus à chaque pas, la tête reste fixe. 0,55 m/s. | pas_nu, etoffe, collier |
| `ecoute` (boucle) | 7,0 s | — | — | Elle écoute : plus rien ne bouge, sauf la tête, par à-coups d'oiseau. La main droite reste en l'air. | grogne, os_craque |
| `traque` (boucle) | 2,8 s | 1,26 m | 0,45 m/s | À l'affût : pliée en deux, elle pose la pointe du pied d'abord, sans bruit. Les mains tâtent l'air devant elle, la tête flotte à hauteur constante. 0,45 m/s. | griffes_mur, rale |
| `course` (boucle) | 0,8 s | 2,72 m | 3,40 m/s | Elle court : grandes foulées, buste jeté en avant, mains en râteau qui griffent l'air. 3,4 m/s. | pas_nu, poursuite_boucle |
| `quatre_pattes` (boucle) | 1,0 s | 1,31 m | 1,35 m/s | À quatre pattes, coudes et genoux écartés comme une araignée, le visage droit devant. Sert aussi au mur et au plafond en tournant l'acteur. 1,35 m/s. | main_sol, rampe_plafond_boucle |
| `recule` (boucle) | 2,6 s | -1,09 m | 0,42 m/s | Elle s'éloigne à reculons sans quitter le joueur des yeux, les mains tendues qui restent en arrière du mouvement. 0,42 m/s. | pas_nu, rale |
| `tourne_gauche` | 1,7 s | tourne de 90° | — | Quart de tour à sa gauche : la tête d'abord, le corps suit. | — |
| `tourne_droite` | 1,7 s | tourne de 90° | — | Quart de tour à sa droite. | — |
| `demi_tour` | 3,0 s | tourne de 180° | — | Demi-tour : la tête part seule jusqu'à regarder dans le dos, elle vous a vu, puis le corps se dévisse en trois pas. | os_craque_6 |
| `arret_course` | 2,2 s | 1,62 m | — | Elle s'arrête net au bout de sa course : trois appuis qui dérapent, le buste part en avant, les bras passent devant, puis elle se redresse et cherche. | — |
| `renifle` | 5,0 s | — | — | Elle a senti quelque chose : elle s'avance, le nez levé, trois reniflements courts, la tête suit l'odeur, deux autres, puis elle se fige. | renifle |
| `cherche` (boucle) | 9,0 s | — | — | Elle fouille du regard et des mains : le buste balaie la pièce, une main tâte dans le vide, elle se baisse, se relève, regarde derrière elle. | grogne, souffle |
| `colle_oreille` | 7,0 s | — | — | Contre une porte (placer la racine à 62 cm du bois) : les deux mains se posent à plat, sans bruit, puis l'oreille. Elle écoute de l'autre côté. Un ongle glisse. | souffle, griffes_bois |
| `frappe` | 4,8 s | — | — | Trois coups à la porte (racine à 62 cm du bois), lents, puis elle penche la tête et attend. | — |
| `passe_cachette` | 13,0 s | 5,80 m | — | Elle longe la cachette du joueur, à 62 cm sur sa gauche. Les ongles raclent le bois latte après latte. Arrivée devant, elle s'arrête. La tête tourne, l'œil vient se coller à la fente. Elle renifle. Rien ne bouge. Un bruit ailleurs : la tête claque de l'autre côté, elle part. | cachette_boucle, renifle, os_craque |
| `sous_lit` | 9,0 s | — | — | Elle s'agenouille devant le lit (bord à 55 cm de la racine), pose les mains, puis la joue au sol, et regarde dessous. Le bras part d'un coup, fouille, griffe le carrelage. Elle se retire d'un bloc. | main_sol, griffes_mur_2, souffle |
| `ouvre_armoire` | 3,8 s | — | — | Elle agrippe les deux battants (racine à 60 cm), attend une seconde de trop, puis les arrache et plonge la tête à l'intérieur en criant. | griffes_bois, cri_teryel |
| `passe_porte_basse` | 5,4 s | 2,15 m | — | Une porte plus basse qu'elle (linteau à 1,80 m, à 1 m devant la racine) : la main prend le linteau, la tête passe dessous, le dos se déplie de l'autre côté. | — |
| `main_porte` | 9,0 s | — | — | Derrière une porte entrouverte (bord du battant à 22 cm à sa droite, dans le plan de la racine) : les doigts passent un par un, puis la moitié du visage, penchée. Elle regarde. Le visage se retire, les doigts en dernier. | souffle |
| `saisie` | 1,5 s | — | — | Elle saisit le joueur (visage à 85 cm devant la racine, à 1,58 m) : un recul bref, puis tout part en avant, les deux mains au visage, la mâchoire se décroche. | cri_teryel |
| `jaillit` | 1,9 s | 2,45 m | — | Tapie dans le noir, elle se détend d'un coup : 2,4 m en moins d'une seconde, puis un temps de déséquilibre. | sursaut, cri_teryel |
| `griffe` | 1,8 s | — | — | Coup de griffes de la main droite : elle s'arme derrière l'épaule, tout le buste se dévisse, la main traverse et l'entraîne. | griffes_bois |
| `tue` | 7,0 s | — | — | La fin (visage du joueur à 62 cm devant la racine, à 1,60 m) : elle le prend à deux mains, l'approche, le regarde d'un œil puis de l'autre, comme un oiseau. La mâchoire descend, trop bas. Elle s'arrête. Puis elle mord. | souffle_proche_boucle, puis silence |
| `brulee` | 3,6 s | -1,10 m | — | La lumière ou le feu l'atteint : un bras devant les yeux, l'autre main repousse, elle se tord et recule de trois pas, puis guette sous son bras. | cri_brulee |
| `cri` | 4,6 s | — | — | Le cri : elle avale l'air, le dos se creuse, les épaules montent ; puis la tête part en avant et la mâchoire se décroche. Tout tremble. Elle retombe. | cri_teryel |
| `bloquee` | 7,0 s | — | — | La ligne de sel (à 45 cm devant la racine) : le pied s'arrête en l'air, se retire. Les mains suivent un mur que personne ne voit. Elle se penche au-dessus, crie sans bruit, recule. | souffle, grogne |
| `se_deplie` | 8,5 s | — | — | Un tas de linge dans un coin. Il respire. Une vertèbre craque, puis une autre : il se déplie jusqu'à deux mètres, la tête en dernier, et la tête se lève. | se_deplie |
| `descend_plafond` | 8,0 s | — | — | Du plafond (racine au sol, sous elle, plafond à 2,85 m, crochets des pieds dans l'ombre) : les cheveux descendent d'abord, puis la tête à l'envers, jusqu'aux yeux du joueur. Elle s'arrête. Les bras se déplient et pendent. La tête tourne d'un quart. | chute_plafond, os_craque_6 |
| `recule_noir` | 6,0 s | -1,95 m | — | Elle disparaît : toujours face au joueur, elle rentre dans le noir à reculons. Le corps d'abord, puis le visage ; la main levée reste la dernière, et les doigts se ferment un par un. | disparait |
| `s_effondre` | 3,0 s | — | — | Elle se vide : à 0,45 s le corps n'est plus là (cacher les matières de peau, garder robe et fouta), la robe tombe seule et s'étale au sol. | s_effondre |
| `tissage` (boucle) | 6,3 s | — | — | Debout derrière la chaîne du métier (fils à 42 cm devant la racine) : une main passe la laine, l'autre tasse d'un coup sec. Le corps suit la cadence. | berceuse_boucle |
| `tissage_vu` | 9,0 s | — | — | Assise au métier, dos au joueur. Les mains s'arrêtent. Le silence. La tête tourne par crans, plus loin que le cou ne le permet, jusqu'à le regarder. Elle sourit. | silence, puis os_craque |
| `mange` (boucle) | 6,0 s | — | — | Accroupie dans le garde-manger, elle mange. On ne voit pas quoi. La nuque arrache, les mâchoires travaillent, puis elle s'arrête pour écouter. | mange |
| `berce` (boucle) | 6,4 s | — | — | Elle berce un paquet de laine comme un nourrisson, la joue contre lui. Le balancement est un peu trop lent. | berceuse_boucle |
| `tinte` | 7,5 s | — | — | Les bracelets volés : elle lève le poignet gauche à l'oreille, le secoue, écoute l'effet, tête penchée. Encore une fois, plus doucement. Elle attend qu'on lui ouvre. | bracelets de la maquette |
| `imite` (boucle) | 8,0 s | — | — | Elle parle avec la voix de la grand-mère : la bouche articule, un peu en retard et trop grand, le reste du corps est mort. La tête cherche l'intonation. | voix de la grand-mère |
| `traine` (boucle) | 2,8 s | 0,90 m | 0,32 m/s | Elle traîne quelque chose de lourd derrière elle, de la main droite (prise à 45 cm du sol, 75 cm derrière la racine). Elle tire, ça résiste, ça vient. 0,32 m/s. | robe_traine_boucle |
| `assise` (boucle) | 7,0 s | — | — | Assise au bord d'un lit ou d'un banc (assise à 45 cm du sol), effondrée, le visage caché par les cheveux, les mains ouvertes sur les genoux. Elle se balance à peine. | — |
| `assise_leve` | 5,0 s | — | — | Suite d'« assise » : le balancement s'arrête, la tête se lève d'un coup, trop haut, les cheveux glissent. Elle se met debout sans s'aider des mains. | — |

## Scènes prêtes

Réglées et filmées dans `pipeline/scenes_teryel.py` : positions, œil du joueur, lumières et sons y sont écrits. Repère de la maison, en mètres.

| Scène | Mouvement | Racine de Teryel | À prévoir dans Unreal |
|---|---|---|---|
| Caché dans le placard du couloir | `passe_cachette` | (-0,125 ; 9,35) | `cachettes/placard_lattes`, portes fermées. Elle s'arrête devant la fente à 7,3 s, repart à 9,5 s. Si le joueur bouge ou souffle à ce moment, enchaîner sur `ouvre_armoire` |
| Elle disparaît à reculons | `recule_noir` | à 2,8 m du joueur | lampe torche seule ; éteindre la torche 0,3 s à la fin, la rallumer sur un couloir vide |
| Il ne reste que la robe | `s_effondre` | à 2,2 m du joueur | à **0,42 s**, cacher toutes les matières sauf `teryel_robe`, `teryel_fouta` et les bijoux, et cacher les cheveux |
| Au plafond | `descend_plafond` | à 1,1 m du joueur | plafond à 2,85 m ; un craquement au-dessus fait lever la torche |
| Caché sous le lit | `sous_lit` | (-4,22 ; 9,72) | lit de la chambre ; le joueur est à plat ventre en (-4,18 ; 8,46), l'œil à 13 cm du sol. La main part à 4,9 s |

Pour qu'elles gardent leur force : une seule fois chacune dans le jeu, jamais deux de suite, et une à deux secondes de silence juste avant.

## À vérifier à l'import

- qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh ;
- que les 192 os sont tous là (limite par défaut de 256 par section : ça passe) ;
- la fluidité : 320 779 triangles, c'est beaucoup pour 4 Go. Activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail ;
- la peau : Subsurface Profile pour `teryel_tete`, `teryel_main`, `teryel_pied`, `teryel_jambe`, `teryel_bras` ;
- la robe et la fouta : Masked et Two Sided.
