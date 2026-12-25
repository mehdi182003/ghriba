# Teryel, quatrième version

Écrit par `python pipeline/fiche_teryel.py`, d'après le fichier livré. **Rien n'a été essayé dans Unreal.** Images : `media/teryel/`. Dans `media/scenes/`, `porte.mp4` la montre telle qu'elle est ; les autres films montrent encore la troisième version : les gestes et les places sont les mêmes, pas la carrure.

Demande de Mehdi : plus grande, plus imposante, jamais élégante. Elle mesure **2,35 m**, épaules et dos larges, nuque épaisse, bras et doigts longs, mains fortes. Le visage validé, les 52 os d'origine et les noms des mouvements n'ont pas changé. La robe a été recalculée sur ce corps pour les 45 mouvements.

## Passer de la troisième à la quatrième

- **L'échelle est déjà dans le fichier : mettre l'acteur, les cheveux et les bijoux à 1,0.** Les 1,2 de `build_teryel.S` ne servent plus à agrandir le corps.
- **Garder 1,2 pour les distances réglées sur la troisième** (`CATCH`, `STAND`, places des cachettes, vitesses) : la quatrième fait les mêmes gestes, 1,2 fois plus grands. Les distances de cette fiche sont déjà à la bonne taille.
- **Enlever l'élargissement par les os** (épaules, bras, mains) et le retournement des yeux à l'import : c'est fait dans le modèle.
- Les pieds, les mains et les ongles s'arrêtent au sol dans le fichier. Le recalage au sol fait à l'import devrait devenir inutile : comparer avant de l'enlever.

## Fichiers

| Fichier | Contenu |
|---|---|
| `game/assets/models/teryel_v4.glb` | corps, robe, fouta, collier : 320 779 triangles, 192 os, 45 animations à 30 images/s |
| `game/assets/models/teryel_v4_bracelets.glb` | bracelets volés, sur le même squelette : 14 000 triangles. À montrer ou cacher selon l'histoire |
| `teryel_v4_cheveux.abc`, `_gris.abc`, `_laine.abc` | cheveux (Groom) pour l'ensemble : mèches larges et grasses, belles à partir d'un mètre |
| `teryel_v4_cheveux_pres.abc`, `teryel_v4_cheveux_pres_gris.abc` | cheveux pour les gros plans (capture, `tue`, `passe_cachette`) : mèches fines, écartées du visage. Remplacent les deux premiers à moins d'un mètre ; `_laine` reste |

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

- Chaque mouvement a été calculé avec un vrai tissu (gravité, plis, chocs contre le corps, le sol, les meubles et les encadrements). Le résultat est porté par 140 os supplémentaires, dont le nom commence par `e_` : 80 pour la robe et la fouta, 30 par manche.
- Dans Unreal, **ne pas ajouter Chaos Cloth par-dessus** : la robe est déjà dans l'animation, sans coût de calcul.
- Les os `e_` n'obéissent qu'à l'animation. En cas de mélange de deux animations (Blend), 0,15 à 0,25 s suffisent ; au-delà la robe paraît molle.
- Pour un geste ajouté dans Unreal (regard vers le joueur, main posée par IK), ne toucher que la tête, le cou et les bras.
- Textures de la robe et de la fouta : dans les fichiers du dépôt, la couleur est déjà étendue sous les trous, aucun pixel noir. Si un liseré revient, chercher du côté de la conversion ou des mipmaps.

## Les cheveux

Ils sont simulés par le Groom d'Unreal, pas par l'animation. Pour retrouver ce que montrent les images :

- attacher les Grooms à l'os `head`, échelle 1,0 ; la largeur des brins est écrite dans les `.abc` en centimètres, comme Unreal la lit ;
- la couleur n'est pas dans les fichiers (l'export de Blender ne sait pas écrire cet attribut) : une matière par fichier, noir sale, gris et laine ;
- activer la simulation, gravité normale, amortissement assez fort (cheveux gras et lourds), collision avec un Physics Asset : tête, cou, buste, épaules, bras ;
- la première seconde après une apparition, réinitialiser la simulation (`Reset Simulation`), sinon ils traversent la pièce ;
- changer de jeu de cheveux sur une coupe ou dans le noir, jamais à vue.

## Les portes

Elle est plus haute que toutes les portes de la maison. Placer la racine en face du milieu de l'ouverture, à la distance indiquée du mur, et laisser faire le Root Motion.

| Porte | Pour rôder | En poursuite |
|---|---|---|
| Chambre, salon (linteau 2,04 à 2,06 m) | `passe_porte_lent`, à 1,20 m | `passe_porte_chasse`, à 1,38 m |
| Vieille maison (linteau 1,87 m, mur de 68 cm) | `passe_porte_ancienne`, à 1,20 m | `passe_ancienne_chasse`, à 1,38 m |
| Cuisine, salle d'eau : elle n'entre pas | `plie_porte`, à 1,20 m | `plie_porte` |

Une à deux portes lentes par partie, pas plus : c'est une scène, pas un déplacement. `passe_porte_basse` reste pour les ouvertures de 2,16 m.

## Les mouvements

- La racine (`root`) avance avec le corps : activer **Root Motion**. Elle regarde vers -Y dans Blender ; « avance » est la distance parcourue pendant le mouvement.
- « Boucle » : le début et la fin se raccordent.
- Les distances aux objets sont dans la description, à sa taille réelle : les respecter, sinon les mains passent à travers.

| Nom | Durée | Avance | Vitesse | Ce qu'elle fait | Sons (`docs/SONS.md`) |
|---|---|---|---|---|---|
| `attente` (boucle) | 8,00 s | — | — | Debout, elle respire. Le cou craque, la tête se remet d'aplomb par à-coups. Les doigts ne s'arrêtent jamais. | rale, souffle |
| `marche` (boucle) | 2,20 s | 1,45 m | 0,66 m/s | Marche lourde : la jambe gauche traîne, le corps tombe dessus à chaque pas, la tête reste fixe. 0,66 m/s. | pas_nu, etoffe, collier |
| `ecoute` (boucle) | 7,00 s | — | — | Elle écoute : plus rien ne bouge, sauf la tête, par à-coups d'oiseau. La main droite reste en l'air. | grogne, os_craque |
| `traque` (boucle) | 2,80 s | 1,51 m | 0,54 m/s | À l'affût : pliée en deux, elle pose la pointe du pied d'abord, sans bruit. Les mains tâtent l'air devant elle, la tête flotte à hauteur constante. 0,54 m/s. | griffes_mur, rale |
| `course` (boucle) | 0,80 s | 3,26 m | 4,08 m/s | Elle court : grandes foulées, buste jeté en avant, mains en râteau qui griffent l'air. 4,08 m/s. | pas_nu, poursuite_boucle |
| `quatre_pattes` (boucle) | 0,97 s | 1,57 m | 1,62 m/s | À quatre pattes, coudes et genoux écartés comme une araignée, le visage droit devant. Sert aussi au mur et au plafond en tournant l'acteur. 1,62 m/s. | main_sol, rampe_plafond_boucle |
| `recule` (boucle) | 2,60 s | -1,31 m | 0,50 m/s | Elle s'éloigne à reculons sans quitter le joueur des yeux, les mains tendues qui restent en arrière du mouvement. 0,50 m/s. | pas_nu, rale |
| `tourne_gauche` | 1,70 s | tourne de 90° | — | Quart de tour à sa gauche : la tête d'abord, le corps suit. | — |
| `tourne_droite` | 1,70 s | tourne de 90° | — | Quart de tour à sa droite. | — |
| `demi_tour` | 3,00 s | tourne de 180° | — | Demi-tour : la tête part seule jusqu'à regarder dans le dos, elle vous a vu, puis le corps se dévisse en trois pas. | os_craque_6 |
| `arret_course` | 2,20 s | 1,94 m | — | Elle s'arrête net au bout de sa course : trois appuis qui dérapent, le buste part en avant, les bras passent devant, puis elle se redresse et cherche. | — |
| `renifle` | 5,00 s | — | — | Elle a senti quelque chose : elle s'avance, le nez levé, trois reniflements courts, la tête suit l'odeur, deux autres, puis elle se fige. | renifle |
| `cherche` (boucle) | 9,00 s | — | — | Elle fouille du regard et des mains : le buste balaie la pièce, une main tâte dans le vide, elle se baisse, se relève, regarde derrière elle. | grogne, souffle |
| `colle_oreille` | 7,00 s | — | — | Contre une porte (placer la racine à 74 cm du bois) : les deux mains se posent à plat, sans bruit, puis l'oreille. Elle écoute de l'autre côté. Un ongle glisse. | souffle, griffes_bois |
| `frappe` | 4,80 s | — | — | Trois coups à la porte (racine à 74 cm du bois), lents, puis elle penche la tête et attend. | — |
| `passe_cachette` | 13,00 s | 6,96 m | — | Elle longe la cachette du joueur, à 74 cm sur sa gauche. Les ongles raclent le bois latte après latte. Arrivée devant, elle s'arrête. La tête tourne, l'œil vient se coller à la fente. Elle renifle. Rien ne bouge. Un bruit ailleurs : la tête claque de l'autre côté, elle part. | cachette_boucle, renifle, os_craque |
| `sous_lit` | 9,00 s | — | — | Elle s'agenouille devant le lit (bord à 66 cm de la racine), pose les mains, puis la joue au sol, et regarde dessous. Le bras part d'un coup, fouille, griffe le carrelage. Elle se retire d'un bloc. | main_sol, griffes_mur_2, souffle |
| `ouvre_armoire` | 3,80 s | — | — | Elle agrippe les deux battants (racine à 72 cm), attend une seconde de trop, puis les arrache et plonge la tête à l'intérieur en criant. | griffes_bois, cri_teryel |
| `passe_porte_basse` | 5,40 s | 2,58 m | — | Une porte plus basse qu'elle (linteau à 2,16 m, à 1,20 m devant la racine) : la main prend le linteau, la tête passe dessous, le dos se déplie de l'autre côté. | — |
| `main_porte` | 9,00 s | — | — | Derrière une porte entrouverte (bord du battant à 26 cm à sa droite, dans le plan de la racine) : les doigts passent un par un, puis la moitié du visage, penchée. Elle regarde. Le visage se retire, les doigts en dernier. | souffle |
| `saisie` | 1,50 s | — | — | Elle saisit le joueur (visage à 1,02 m devant la racine, à 1,90 m) : un recul bref, puis tout part en avant, les deux mains au visage, la mâchoire se décroche. | cri_teryel |
| `jaillit` | 1,90 s | 2,94 m | — | Tapie dans le noir, elle se détend d'un coup : 2,88 m en moins d'une seconde, puis un temps de déséquilibre. | sursaut, cri_teryel |
| `griffe` | 1,80 s | — | — | Coup de griffes de la main droite : elle s'arme derrière l'épaule, tout le buste se dévisse, la main traverse et l'entraîne. | griffes_bois |
| `tue` | 7,00 s | — | — | La fin (visage du joueur à 74 cm devant la racine, à 1,92 m) : elle le prend à deux mains, l'approche, le regarde d'un œil puis de l'autre, comme un oiseau. La mâchoire descend, trop bas. Elle s'arrête. Puis elle mord. | souffle_proche_boucle, puis silence |
| `brulee` | 3,60 s | -1,32 m | — | La lumière ou le feu l'atteint : un bras devant les yeux, l'autre main repousse, elle se tord et recule de trois pas, puis guette sous son bras. | cri_brulee |
| `cri` | 4,60 s | — | — | Le cri : elle avale l'air, le dos se creuse, les épaules montent ; puis la tête part en avant et la mâchoire se décroche. Tout tremble. Elle retombe. | cri_teryel |
| `bloquee` | 7,00 s | — | — | La ligne de sel (à 54 cm devant la racine) : le pied s'arrête en l'air, se retire. Les mains suivent un mur que personne ne voit. Elle se penche au-dessus, crie sans bruit, recule. | souffle, grogne |
| `se_deplie` | 8,50 s | — | — | Un tas de linge dans un coin. Il respire. Une vertèbre craque, puis une autre : il se déplie jusqu'à deux mètres, la tête en dernier, et la tête se lève. | se_deplie |
| `descend_plafond` | 8,00 s | — | — | Du plafond (racine au sol, sous elle, plafond à 3,42 m, crochets des pieds dans l'ombre) : les cheveux descendent d'abord, puis la tête à l'envers, jusqu'aux yeux du joueur. Elle s'arrête. Les bras se déplient et pendent. La tête tourne d'un quart. | chute_plafond, os_craque_6 |
| `recule_noir` | 6,00 s | -2,34 m | — | Elle disparaît : toujours face au joueur, elle rentre dans le noir à reculons. Le corps d'abord, puis le visage ; la main levée reste la dernière, et les doigts se ferment un par un. | disparait |
| `s_effondre` | 3,00 s | — | — | Elle se vide : à 0,45 s le corps n'est plus là (cacher les matières de peau, garder robe et fouta), la robe tombe seule et s'étale au sol. | s_effondre |
| `tissage` (boucle) | 6,27 s | — | — | Debout derrière la chaîne du métier (fils à 50 cm devant la racine) : une main passe la laine, l'autre tasse d'un coup sec. Le corps suit la cadence. | berceuse_boucle |
| `tissage_vu` | 9,00 s | — | — | Assise au métier, dos au joueur. Les mains s'arrêtent. Le silence. La tête tourne par crans, plus loin que le cou ne le permet, jusqu'à le regarder. Elle sourit. | silence, puis os_craque |
| `mange` (boucle) | 6,00 s | — | — | Accroupie dans le garde-manger, elle mange. On ne voit pas quoi. La nuque arrache, les mâchoires travaillent, puis elle s'arrête pour écouter. | mange |
| `berce` (boucle) | 6,40 s | — | — | Elle berce un paquet de laine comme un nourrisson, la joue contre lui. Le balancement est un peu trop lent. | berceuse_boucle |
| `tinte` | 7,50 s | — | — | Les bracelets volés : elle lève le poignet gauche à l'oreille, le secoue, écoute l'effet, tête penchée. Encore une fois, plus doucement. Elle attend qu'on lui ouvre. | bracelets de la maquette |
| `imite` (boucle) | 8,00 s | — | — | Elle parle avec la voix de la grand-mère : la bouche articule, un peu en retard et trop grand, le reste du corps est mort. La tête cherche l'intonation. | voix de la grand-mère |
| `traine` (boucle) | 2,80 s | 1,08 m | 0,38 m/s | Elle traîne quelque chose de lourd derrière elle, de la main droite (prise à 54 cm du sol, 90 cm derrière la racine). Elle tire, ça résiste, ça vient. 0,38 m/s. | robe_traine_boucle |
| `assise` (boucle) | 7,00 s | — | — | Assise au bord d'un lit ou d'un banc (assise à 54 cm du sol), effondrée, le visage caché par les cheveux, les mains ouvertes sur les genoux. Elle se balance à peine. | — |
| `assise_leve` | 5,00 s | — | — | Suite d'« assise » : le balancement s'arrête, la tête se lève d'un coup, trop haut, les cheveux glissent. Elle se met debout sans s'aider des mains. | — |
| `passe_porte_lent` | 10,00 s | 2,46 m | — | Une porte de la maison (linteau à 2,05 m, 1,20 m devant la racine, mur de 20 cm). Quatre doigts passent par-dessus le linteau, un par un. Puis la tête descend dessous. Elle s'arrête, pliée, et regarde la pièce d'un bord à l'autre. L'épaule passe d'abord, la robe frotte les deux montants, et elle se déplie de l'autre côté, vertèbre par vertèbre. | griffes_bois, souffle, os_craque |
| `passe_porte_chasse` | 1,50 s | 4,21 m | — | La même porte en pleine poursuite (linteau à 2,05 m, 1,38 m devant la racine), en 1,5 s : la main claque sur le linteau, elle se balance dessous sans s'arrêter, l'épaule cogne le montant, et elle repart en courant, la mâchoire ouverte. | griffes_bois, os_craque, poursuite_boucle |
| `passe_porte_ancienne` | 10,60 s | 2,94 m | — | La porte de la vieille maison, plus basse (linteau à 1,87 m, 1,20 m devant la racine, mur de 68 cm) : comme `passe_porte_lent`, mais pliée en deux sur toute l'épaisseur du mur ; le dos racle le linteau quand elle se relève. | griffes_bois, souffle, os_craque, etoffe |
| `passe_ancienne_chasse` | 1,80 s | 4,70 m | — | La porte de la vieille maison en pleine poursuite, en 1,8 s (linteau à 1,87 m, 1,38 m devant la racine). | griffes_bois, os_craque |
| `plie_porte` | 12,00 s | — | — | Trop grande pour cette pièce : elle ne passe que la tête et un bras (linteau à 2,05 m, 1,20 m devant la racine). Le bras se déplie dans la pièce, la main tâte l'air et le sol, s'arrête. Elle renifle. Elle retire le bras, puis la tête ; les doigts quittent le linteau en dernier. Pour la cuisine et la salle d'eau. | griffes_bois, renifle, souffle, main_sol |

## Scènes prêtes

Réglées et filmées dans `pipeline/scenes_teryel.py` avec la troisième version : positions, œil du joueur, lumières et sons y sont écrits. Repère de la maison, en mètres. Avec la quatrième, reculer la racine de 20 % depuis le point que ses mains touchent, comme le fait déjà `build_traque.py`.

| Scène | Mouvement | Racine de Teryel (troisième version) | À prévoir dans Unreal |
|---|---|---|---|
| Caché dans le placard du couloir | `passe_cachette` | (-0,125 ; 9,35) | `cachettes/placard_lattes`, portes fermées. **Le mouvement commence 2,04 m derrière la racine annoncée** : elle arrive, s'arrête devant la fente à 7,3 s, repart à 9,5 s. Si le joueur bouge ou souffle à ce moment, enchaîner sur `ouvre_armoire` |
| Elle disparaît à reculons | `recule_noir` | à 2,8 m du joueur | lampe torche seule ; éteindre la torche 0,3 s à la fin, la rallumer sur un couloir vide |
| Il ne reste que la robe | `s_effondre` | à 2,2 m du joueur | à **0,42 s**, cacher toutes les matières sauf `teryel_robe`, `teryel_fouta` et les bijoux, et cacher les cheveux |
| Au plafond | `descend_plafond` | à 1,1 m du joueur | plafond de la maison à 2,85 m : garder l'acteur 32 cm plus bas (`DROP`), les pieds disparaissent dans le plafond ; un craquement au-dessus fait lever la torche |
| Caché sous le lit | `sous_lit` | (-4,22 ; 9,72) | lit de la chambre ; le joueur est à plat ventre en (-4,18 ; 8,46), l'œil à 13 cm du sol. La main part à 4,9 s |

Pour qu'elles gardent leur force : une seule fois chacune dans le jeu, jamais deux de suite, et une à deux secondes de silence juste avant.

## À vérifier à l'import

- qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh ;
- que les 192 os sont tous là (limite par défaut de 256 par section : ça passe) ;
- la fluidité : 320 779 triangles, comme la troisième. Activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail ;
- la peau : Subsurface Profile pour `teryel_tete`, `teryel_main`, `teryel_pied`, `teryel_jambe`, `teryel_bras` ;
- la robe et la fouta : Masked et Two Sided.
