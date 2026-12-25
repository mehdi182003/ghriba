# Lieux du jeu

Le **sous-sol**, puis la **cuisine et la cour**, sont accordés par Mehdi (23 décembre 2026) : les plans ci-dessous sont ceux qui sont modélisés. La **chambre de Nna Tassadit**, la **salle d'eau** et la **façade avec sa rue** sont modélisées aussi : la maison est complète. Le **moulin à huile** et la **source** ont suivi (24 décembre 2026), puis la **forêt de l'Akfadou** et l'**école** (25 décembre 2026). Tous les lieux proposés sont donc modélisés. Ce qu'on y joue reste une **proposition** : c'est Mehdi qui écrit le scénario.

L'histoire se passe en **novembre 1989** : tous les objets sont de cette époque ou plus anciens.

Repère : celui de la maison, en mètres. x vers la droite, y vers le fond, z vers le haut, sol de l'axxam à z = 0.

## Le sous-sol

Une cave creusée à la main sous l'axxam, agrandie par des générations, puis par quelqu'un d'autre. On y descend par la trappe cachée sous la paille de l'étable. Plus on descend, moins c'est l'œuvre d'êtres humains : marches taillées, silos à grain, tombes, puis une caverne.

```
 vue de dessus                              coupe (de haut en bas)

  y                                         étable          z -0,7
  34        . ossuaire (D)                    \  escalier (A)
  32      /      \                             \___
  30   passage    \                                silos (B)      z -4,4
  28     |      galerie basse (C)                  |||   \
  26   garde-  /                                   |||    galerie (C)
  24   manger (E), sous les silos (B) ___/         |||        \
  22     |                                      garde-manger   ossuaire (D)  z -6,6
  19   escalier (A)                             (E) z -10,2 ___/
  17   trappe, étable
        -4    0    4     x
```

Le parcours fait une boucle : le garde-manger est **juste sous** la salle des silos, et le fond d'un silo s'est effondré entre les deux. On entend donc ce qui se passe en bas bien avant d'y arriver.

| Zone | Centre (x, y), sol | Taille | Ce qu'on y voit |
|---|---|---|---|
| **A. Escalier** | (-3,45 ; 18), de -0,7 à -4,4 | 0,9 m de large | Marches raides taillées au pic, usées au milieu ; niche à lampe ; racines qui percent la voûte ; courant d'air qui remonte |
| **B. Salle des silos** | (-2,6 ; 24,4), -4,4 | 6,4 × 5,4 m, 2,4 m sous voûte | Trois silos à grain en forme de cloche, avec leur couvercle de pierre ; paniers d'alfa ; piliers laissés dans la roche ; grain noirci |
| **C. Galerie basse** | de (0,4 ; 24,6) à (4,6 ; 31,6), de -4,4 à -6,3 | 9 m, 1,40 m de haut puis 1,20 m | On avance courbé. Niches creusées de chaque côté, morts dans leur linceul, poteries posées près d'eux, étais de bois |
| **D. Ossuaire** | (3,2 ; 33,6), -6,6 | 3,8 m de diamètre, 2,6 m de haut | Crânes et os longs rangés avec soin jusqu'à hauteur d'épaule ; bougies ; mains au henné sur la roche, l'une avec des doigts beaucoup trop longs |
| **E. Garde-manger de Teryel** | (-2,4 ; 26,2), -10,2 | 7,2 × 8,4 m, 3,5 m de haut | Caverne naturelle : stalactites, eau noire, marmite géante, paquets de laine pendus au plafond, nid de cheveux et de vêtements, chaussures alignées, bracelets d'argent suspendus à des fils |

### Passage du joueur

Mesuré sur les fichiers livrés, objets compris, avec une capsule de personnage Unreal. Pas encore essayé dans Unreal.

| Endroit | Debout (1,75 m) | Accroupi (1,05 m) |
|---|---|---|
| Escalier (A) | non : voûte trop étroite à hauteur de tête | rayon 36 cm |
| Salle des silos (B) | rayon 39 cm | rayon 50 cm |
| Galerie (C) | non : 1,25 m de haut par endroits | rayon 37 cm |
| Descente vers le garde-manger | rayon 25 cm : trop juste | rayon 40 cm |
| Garde-manger (E) | rayon 28 cm au bas des marches, large ensuite | rayon 34 cm |

La capsule par défaut d'Unreal (rayon 34 cm) passe donc partout, à condition d'être accroupie à 1,05 m au plus dans les trois passages. Marches de 24 cm au plus : la hauteur de marche par défaut (45 cm) suffit.

### Ce qu'on y joue (proposition)

- **Les bracelets suspendus.** Dans tout le jeu, le tintement veut dire « c'est l'un des nôtres ». Ici, des bracelets volés pendent en travers du chemin. Les frôler les fait tinter, et Teryel vient. La règle apprise en haut se retourne contre le joueur. Il faut se baisser, ou retenir un fil pour passer.
- **Les trois silos.** Des trois couvercles, un seul cache quelque chose d'utile. On écoute en y jetant une pierre : bruit sourd (grain), éclaboussure (eau), ou rien pendant longtemps, puis un écho : celui qui donne sur le garde-manger. Les pierres sont posées près du premier (`pierre_jeter_1` à `4`) ; le silo 3 est noyé (`eau_silo`, sur de l'orge pourrie).
- **Le feu.** « Ne laisse jamais mourir le feu » : les niches à lampe servent de points de repos. Une lampe allumée éloigne Teryel de la pièce, et l'huile est comptée.
- **La sortie.** Une corde descendue dans le silo effondré avant d'aller en bas donne un raccourci pour remonter pendant la poursuite.
- **À trouver** : une lampe à huile, une corde d'alfa (`corde_alfa`, lovée par terre ; `corde_silo` est la même, une fois nouée), la seconde paire de bracelets de Nna Tassadit, et une chaussure d'enfant dont le modèle est de 1989.

### Tradition et invention

| Élément | Statut |
|---|---|
| Silos à grain creusés dans le sol (*matmoura*, pluriel *mtamer*) | Usage réel au Maghreb. En Kabylie, le grain se gardait plutôt dans les jarres *ikufan* : silos sous une maison kabyle = **liberté prise** |
| Mains au henné sur les murs | Usage réel, sens à sourcer |
| Ogresse qui vit dans une grotte et garde ses victimes | Tradition |
| Ossuaire, morts dans des niches | **Invention**. Les musulmans enterrent leurs morts en pleine terre : ces tombes sont donc soit bien plus anciennes, soit l'œuvre de Teryel. Ne montrer ni croix, ni verset, ni symbole religieux |
| Bracelets suspendus comme pièges | **Invention** |

## La cuisine et la cour

Le refuge : aucun monstre n'y entre, on y revient entre deux lieux. On passe du couloir à la cuisine par une nouvelle porte, puis de la cuisine à la cour.

```
 vue de dessus                                         (nord en haut)

  y
  11   mur de l'axxam     | mur de parpaings, tessons
       échelle  brouette  |  figuier   poulailler
  10   jerrycans          |                        \
       pompe      PUITS      chien                  portail (enchaîné)
   8   paniers                                     /  figuiers de Barbarie
                                       four à pain
   6   fenêtre du couloir     flaque         bois, billot
       lavoir                     étendoir (deux draps, une robe)
   4   trottoir ----- fenêtre ---- gaz ---- porte bleue --- parpaings
       +--porte------------------+         |
       |  évier, paillasse       |         |  salle d'eau        
   2   |  table        cuisinière|         |
  porte|  buffet     réfrigérateur
   0   +-------------------------+
       1,3                      4,6       5,6               7,2   x
```

| Lieu | Limites (x ; y) | Ce qu'on y voit |
|---|---|---|
| **Cuisine** | 1,26 à 4,56 ; 0 à 3,60 | Refaite dans les années 70 : carreaux de ciment, bas de mur bleu, faïence tombée. Un seul couvert mis, une chaise reculée, du pain de trois jours. Réfrigérateur arrêté. Calendrier de novembre 1989 du moulin à huile, jours barrés jusqu'au 17, le 21 entouré |
| **Cour** | 1,27 à 7,25 ; 3,90 à 11,08 | Puits et son treuil, figuier de novembre, four à pain, lavoir, poulailler vide, linge resté sur le fil, portail enchaîné. Au-dessus du mur, des figuiers de Barbarie et le ciel |

### Raccords avec le couloir

- Le mur droit du couloir est percé de y = 1,06 à 1,94, sur 2,08 m. Il est livré tout fait : `cuisine/couloir_mur_d_ouvert.glb` remplace l'ancien mur, `cuisine/couloir_plinthe_d_ouverte.glb` remplace la plinthe. Mêmes bosses et mêmes UV : rien ne bouge ailleurs.
- La fenêtre du couloir donne sur la cour : `cour_mur_ouest` a l'ouverture qui correspond.
- `toit_tuiles` couvre l'avant de l'axxam. Si l'ancienne couverture unie dépasse, la cacher.

### Passage du joueur

Mesuré sur les fichiers livrés, objets compris, debout (1,70 m), par pas de 10 cm. Pas encore essayé dans Unreal.

| Endroit | Rayon de 28 cm |
|---|---|
| Cour : portail, puits, pompe, échelle, four, lavoir, porte de la salle d'eau | tout se rejoint |
| Cuisine : porte, buffet, évier, gaz | passe |
| Cuisine : entre la table et la cuisinière | tout juste. Avec la capsule par défaut d'Unreal (34 cm), il faut pousser la chaise |

### Ce qu'on y joue (proposition)

Remettre l'eau et le courant. Rien n'est montré du doigt, mais chaque étape se voit.

1. **La manivelle** du treuil n'est plus au puits : elle est dans un tiroir du buffet de la cuisine.
2. On remonte **le seau**. Il est au fond, à 3,85 m. Dedans, une boîte de conserve fermée : quelqu'un y a caché le **fusible** en porcelaine de la cuisine.
3. **La pompe** est désamorcée et grippée. L'huile de la cuisine libère son axe, l'eau du seau la réamorce par le bouchon de laiton. La tôle de l'abri se relève.
4. Le fusible remis au **tableau** et le disjoncteur levé, le tube au néon grésille, la lampe de la cour s'allume, la pompe tourne, la citerne du toit se remplit et le robinet crache.
5. **La bouteille de gaz pleine** est dehors, livrée mais jamais rentrée. Avec les allumettes, la bouilloire chauffe, et la buée fait apparaître un mot tracé au doigt sur la vitre de la fenêtre (`buee_cuisine_g`) : « شوفي ورا الإزار », *regarde derrière le drap*, dit à une femme, en arabe algérien. À faire relire.

**Ce qui inquiète sans attaquer** : un collier de chien bouclé et vide au bout de sa chaîne tendue vers la maison ; le grillage du poulailler déchiré vers l'extérieur, des plumes, et un seul œuf intact ; des empreintes de pieds nus, trop longues, qui sortent de la flaque et s'arrêtent côte à côte devant la porte de la cuisine. Aucune ne repart. Une robe qui sèche depuis des semaines, à hauteur de femme.

**Le son** : le vent dans le linge et la tôle, la chaîne, le portail. Quand la pompe tourne, elle couvre les autres bruits : on a l'eau, mais on n'entend plus rien venir.

### Tradition et invention

| Élément | Statut |
|---|---|
| Four à pain en terre, puits, figuier, figuiers de Barbarie, peigne à olives, houe *aggelzim* | Usage réel |
| Cueillette des olives en novembre | Usage réel : elle commence à cette période |
| Week-end jeudi et vendredi, calendrier du samedi au vendredi | Usage réel en Algérie en 1989 |
| Marques, prix et noms sur les boîtes et le calendrier | **Inventés** |
| La cour comme lieu où aucun monstre n'entre | **Invention**, règle du jeu |
| Empreintes, chien, fusible caché dans le puits | **Invention** |

## La chambre de Nna Tassadit

Le lieu du miroir. La porte est à gauche du couloir, entre le salon et l'axxam. Après l'enterrement, quelqu'un l'a condamnée avec deux planches clouées, **côté couloir** : on n'a pas voulu empêcher d'entrer, on a voulu empêcher de sortir.

```
 vue de dessus                                         (nord en haut)

  y
 10,85 +--------[ armoire à glace ]-------------------+
       |         (drap)            chaise   burnous   |
       | fenêtre                                canne |
  9,9  |                                             /
       | table     tapis                            / porte (condamnée)
  9,1  | de nuit   pantoufles                       sel
       | +-------------------+                        |
       | |  lit en fer       |                        | interrupteur
       | |          valise   | commode     poêle      |
  7,80 +-+----o---o----------+-------------+----------+
     -5,35    clous nus    -3,3                    -1,15   x
```

| Limites (x ; y) | Ce qu'on y voit |
|---|---|
| -5,35 à -1,15 ; 7,80 à 10,85 ; 2,85 m de haut | Murs roses peints au rouleau à motif, bas rouge sombre, sol de ciment rouge creusé là où elle posait les pieds. Lit en fer avec le creux de son corps, pantoufles prêtes, réveil arrêté à 3 h 15. Armoire à trois portes dont la glace est voilée par un drap. Commode de marbre avec broc, bijoux, henné et un peigne plein de cheveux trop longs. Poêle froid, burnous dont la capuche est vide |

### Raccord avec le couloir

Le mur gauche du couloir est percé de y = 9,02 à 9,88, sur 2,08 m. Il est livré tout fait : `chambre/couloir_mur_g_ouvert.glb` remplace l'ancien mur, `chambre/couloir_plinthe_g_ouverte.glb` remplace la plinthe. Mêmes bosses et mêmes UV.

### Passage du joueur

Mesuré comme pour la cuisine, avec un rayon de 28 cm : toute la surface libre (3,4 m²) se rejoint. On atteint la porte, le poêle, la commode, le tapis, la table de nuit et la fenêtre, et les trois portes de l'armoire s'ouvrent. Le passage entre le lit et l'armoire fait environ 85 cm. Pas encore essayé dans Unreal.

### Ce qu'on y joue (proposition)

**Règle du lieu** : le miroir montre la chambre telle qu'elle est vraiment. Mais tant qu'il est découvert, elle te voit aussi.

1. Les deux **planches** s'arrachent avec la hachette du billot, dans la cour.
2. On tire le **drap** (`drap_glace` laisse la place à `drap_tombe`). Dans la glace, la chambre a trois différences avec la vraie :
   - **le réveil** ne marque pas la même heure : 3 h 15 dans la chambre, **11 h 06 dans le reflet**, l'heure où l'horloge du salon s'est arrêtée (proposition ; angles dans « Pour Unreal ») ;
   - **le peigne** est sur la table de nuit, pas sur la commode ;
   - **les pantoufles** ont le bout tourné vers le lit.
3. On remet les trois en place dans la vraie chambre. À chaque fois, l'armoire craque. À la troisième, elle s'ouvre.
4. Entre-temps, le reflet du lit a changé. Il y avait une couverture rejetée ; il y a maintenant **quelqu'un dessous**, visage couvert, genoux relevés, trop long pour le lit. Dans la vraie chambre, le lit est toujours vide. Si on tourne le dos trop longtemps, le lit du reflet est vide lui aussi.
5. Sous les robes, un **plancher se soulève** : le **cahier**. Elle ne savait pas écrire, elle dessinait. Une page montre celle qui se tient derrière le métier à tisser, l'autre une meule et une flèche barrée : au moulin, il faudra tourner à l'envers.
6. Au-dessus du lit, deux clous nus. Dans la glace, une **clé** pend à l'un d'eux : la clé du moulin. On la prend en tendant la main vers le clou vide **sans quitter le miroir des yeux**.

**À trouver** : le cahier, la clé du moulin, et la photo posée sur la commode. Au dos, une date au crayon : 21 novembre 1959, trente ans jour pour jour avant la date entourée dans la cuisine.

**Se cacher** : sous le lit, côté tête. Le sommier grince.

### Pour Unreal

- **Le reflet** ne peut pas être un vrai miroir, puisqu'il montre autre chose. Le plus sûr est une copie retournée de la chambre derrière la glace, avec ses propres pièces : `forme_couverte` à la place de `couverture_lit` et sans `oreiller`, `cle_moulin` au clou, pantoufles tournées, aiguilles du réveil déplacées. Coût à surveiller sur la carte graphique : n'afficher cette copie que quand la glace est découverte et visible. Pas essayé.
- **L'heure du reflet.** Dans la copie retournée, mettre les aiguilles à 11 h 06 **avant** de retourner la copie. La glace retourne le cadran : qui lit trop vite y voit 12 h 54. L'horloge du salon, arrêtée à 11 h 06, permet de vérifier. Angles depuis midi, dans le sens des aiguilles :

  | Aiguille | Livrée (3 h 15) | À régler (11 h 06) | Tourner de |
  |---|---|---|---|
  | `reveil_aiguille_heures` | 97,5° | 333° | +235,5° |
  | `reveil_aiguille_minutes` | 90° | 36° | −54° |

  L'axe de `pieces.json` sort du cadran vers celui qui le regarde : tourner dans le sens des aiguilles, c'est un angle **négatif** autour de cet axe dans Blender. Accepter l'heure à 2 minutes près. Le réveil livré ne marche plus : quand l'heure est bonne, les deux aiguilles avancent d'une minute, toutes seules.
- `glace_armoire` est une pièce à part, solidaire de la porte du milieu. Sa matière garde le tain piqué sur les bords : la laisser opaque aux endroits sombres et claire au milieu.
- `mains_glace` : deux traces de mains, à faire apparaître en fondu.
- `robes`, `burnous`, `abat_jour_chambre` et `cintre_vide` ont leur origine au point d'accroche : une petite rotation suffit pour les faire balancer.

### Tradition et invention

| Élément | Statut |
|---|---|
| Couvrir les miroirs dans une maison en deuil | Usage signalé dans plusieurs régions, à faire relire |
| Fibules émaillées à corail, foulard noir à franges, fouta rayée, robe à galons, burnous de laine | Objets kabyles réels. Les motifs exacts sont **dessinés par moi** |
| Henné, eau de fleur d'oranger, savon à l'huile d'olive entre les draps | Usage réel |
| Lettres « par avion » d'un mari parti travailler en France | Situation réelle de beaucoup de familles. L'histoire est **inventée** |
| Marques sur les boîtes et les étiquettes | **Inventées** |
| Ligne de sel qui enferme, reflet différent, clé prise dans le miroir | **Invention**, règle du jeu |

## La salle d'eau

Au fond de la cour, à droite, derrière la porte bleue. Trois mètres sur deux, sans fenêtre qui s'ouvre. On l'a refaite dans les années 60, et on n'y a plus touché.

```
 vue de dessus                                (nord en haut)

  y                porte de la cour
 3,60 +-------------[=======]--------[étagère]--+
      | cabinet    /                   seau     |
      | turc     (griffures)                    |
 2,85 | chasse                         lavabo   |
      |            grille de sol     (journal)  |
      | tabouret     caillebotis                |
 2,29 |  + . . rideau . . .+-------------------+|
      | chauffe-bain | baignoire, eau noire     | fenestron
 1,55 +--------------+--------------------------+
     4,76           5,5                       7,05   x
```

| Limites (x ; y) | Ce qu'on y voit |
|---|---|
| 4,76 à 7,05 ; 1,55 à 3,60 ; 2,80 m de haut | Baignoire pleine d'une eau noire, à moitié cachée par un rideau de toile. Des cheveux mouillés en sortent, par paquets, collent à l'émail et filent dans la grille du sol. Le miroir du lavabo est couvert d'un journal du 15 novembre 1989. Un dentier dans un verre. Des griffures sur la porte, **à l'intérieur** |

### Passage du joueur

Pièce étroite, et c'est voulu : mesuré avec un rayon de 25 cm, il reste environ 0,9 m² où se tenir, devant la porte. De là on touche tout. Avec la capsule par défaut d'Unreal (34 cm), il faudra la réduire ou écarter le tabouret et le seau, qui sont libres. Pas encore essayé dans Unreal.

### Ce qu'on y joue (proposition)

**Règle du lieu** : l'eau couvre les bruits. Les tiens, donc on peut agir. Les siens aussi.

1. La porte se ferme par un crochet, **côté cour**. Les griffures sont de l'autre côté.
2. Tant que la pompe de la cour est arrêtée, les robinets crachent de l'air et la baignoire reste pleine. Une fois l'eau revenue, on tire la **chaînette du bouchon** : l'eau descend, puis s'arrête (`eau_baignoire` laisse la place à `eau_baignoire_basse`). Quelque chose bouche l'écoulement.
3. On tire sur les **cheveux**. Il en vient, et il en vient encore. Au bout, un objet noué dedans, `cheveux_grille` et `eau_cheveux` montrent le chemin sur le carrelage : `bracelet_cheveux`, **la première moitié du bracelet** (proposition, à confirmer par Mehdi). L'autre moitié est à la source.
4. Si on arrache le **journal**, le miroir est dessous, et la règle de la chambre s'applique. Le bruit du papier s'entend de loin.
5. On peut aussi rallumer le **chauffe-bain** avec le bois de la cour. La buée monte et cache tout, sauf ce qu'un doigt a déjà tracé : `buee_miroir_eau` montre une baignoire, des cheveux qui en sortent et un bracelet coupé en deux.

**Ce qui inquiète sans attaquer** : les claquettes de bois sont rangées devant la baignoire, mais on les entend marcher derrière la porte. Le rideau laisse passer la lumière : une ombre peut s'y dessiner, assise.

### Tradition et invention

| Élément | Statut |
|---|---|
| Ghassoul, savon, fouta, *tassa* de cuivre, claquettes de bois (*qabqab*), broc de fer-blanc | Objets réels du bain |
| Journal posé sur le miroir, faute de drap | **Invention**, dans la suite des miroirs couverts |
| Titre, articles et date du journal, marques des boîtes | **Inventés** |
| Cheveux dans l'écoulement, dentier, ombre au rideau | **Invention** |

## La façade et la rue

Le début du jeu, et l'endroit où l'on revient entre deux chapitres. Un village de montagne, la nuit, après trois jours de pluie. En face, la vallée, cinq fenêtres éclairées de l'autre côté, et la neige sur la crête.

```
 vue de dessus                                                      (nord en haut)

  y                                                              ruelle
 13,4                                              cour       |      |
                                                   [portail]=>|      |
              +------------------+                            |      | mur de
              | chambre, salon   |                            |      | soutènement
  2,8 jardin  +---------+        |                            |      |
              chaises de|        |                            |      |
              la veillée|  fût   | couloir   cuisine   s. eau |      |
 -0,24                  +--------+==porte=====================+      +--------
      éboulis                     perron  banc                          barrière
      (route    voiture bâchée                         flaque           (route
      coupée)              poteau et                olivier             fermée)
 -6,2 ------ brèche ------ lampadaire ---------------- creux ------------------
                                  la vallée
     -13          -6      -2        0        3        5,5         11,5     16,3  x
```

| Endroit | Ce qu'on y voit |
|---|---|
| **Façade** | Chaux et soubassement bleu refaits chaque année, jusqu'à ce qu'il n'y ait plus personne pour le faire. Boîte aux lettres pleine, une lettre encore dans la fente. Affiche de la mairie : l'eau coupée, et le bétail à ne pas sortir la nuit. Un verre de café oublié sur le banc |
| **Coin du salon** | Les chaises pliantes de la veillée : quatre rangées contre le mur, une renversée, et une ouverte, **tournée vers l'angle du mur** |
| **Rue** | Voiture sous sa bâche, immatriculée en 1978 à Tizi Ouzou, pneus à plat. Poteau et son lampadaire. Le fil du téléphone est coupé et pend jusqu'au sol. Un olivier creux, plus vieux que la maison |
| **Limites** | À l'ouest, un éboulis ferme la route du village. À l'est, une barrière de rondins et de barbelés. À droite, la ruelle monte au portail de la cour |

### Raccords avec la maison

- `couloir/porte_entree.glb` tombe au fond du renfoncement de `facade_mur_rue`. Les fenêtres du salon et de la chambre tombent dans `facade_mur_ouest`, le fenestron dans `facade_mur_est`, le portail de la cour dans la ruelle.
- `facade_toit` continue `cour/toit_terrasse`. `facade_pignon` ferme l'axxam à l'ouest.
- Les murs de la maison ont maintenant deux faces modélisées à part : celle de la pièce et celle de la rue.

### Passage du joueur

Mesuré avec un rayon de 30 cm : la rue, le coin du salon et la ruelle se rejoignent, de l'éboulis à la barrière. On atteint la porte, la boîte aux lettres, le banc, l'olivier, la voiture et le portail. **Une seule sortie est ouverte** : la brèche du muret, vers x = -5,9. Y mettre un mur invisible, ou s'en servir plus tard pour descendre vers la source. Pas encore essayé dans Unreal.

### Ce qu'on y joue (proposition)

**Règle du lieu** : on ne peut pas repartir, on peut seulement rentrer.

1. **Arrivée.** Le numéro 17, la porte fermée à clé. Le courrier de la boîte raconte la situation : dernier rappel d'électricité, deux lettres de France, une carte de Marseille. La clé de secours est sous un bidon de basilic mort, à gauche du perron.
2. **Le téléphone.** Dehors, on voit que la ligne est coupée. Plus tard, le téléphone du couloir sonne quand même.
3. **Les chaises.** À chaque retour dans la rue, une chaise de plus est dépliée. Elles se tournent peu à peu vers la porte. Il y en a six.
4. **Le lampadaire** se rallume avec le courant de la maison. Sa lumière n'atteint pas l'olivier. Le creux du tronc est à 80 cm du sol, assez grand pour un objet, ou pour une main.

**Le son** : le vent dans l'olivier et sous la bâche, le grésillement du lampadaire, un chien très loin, de l'autre côté de la vallée. Puis le chien se tait.

### Pour Unreal

- Le lointain est dans `dehors/`, commun à la rue, à la cour et à toutes les fenêtres : voir « Le dehors » ci-dessous.
- `coulures_facade` est un voile translucide à 2 mm des murs (ou un Decal). Sans lui, la façade paraît neuve.
- La treille laisse 2,1 m de passage au-dessus du banc et de la porte. Ses feuilles, le lierre, les ronces et les orties sont des cartes découpées, sans collision, à faire bouger au vent.
- Les murets, l'éboulis, l'olivier et la voiture sont les plus lourds : essayer Nanite dessus. Les feuilles, l'herbe et les arbres lointains sont des cartes découpées.
- `bache_voiture` est une pièce à part, à simuler au vent. `cordes_bache` est à cacher si on la retire.
- Lampadaire : la lumière part de `lampadaire_ampoule`, orangée, vers le bas.

### Tradition et invention

| Élément | Statut |
|---|---|
| Soubassement bleu, murets de pierre sèche, banc contre la façade, vieux olivier | Réels dans les villages. Le bleu contre le mauvais œil est une croyance répandue au Maghreb |
| Chaises pliantes sorties pour la veillée | Usage réel |
| Coupures d'eau de la fin des années 80 | Situation réelle. Le texte de l'affiche est **inventé** |
| Nom du village, adresses, noms de marques et de services | **Inventés** |
| Chaise tournée vers le mur, téléphone à la ligne coupée | **Invention** |

## Le dehors : le Djurdjura, la vallée, le ciel (fait)

Ce qu'on voit de la rue, par-dessus les murs de la cour et par les fenêtres : une nuit de novembre 1989, la lune à l'est, la neige sur la crête, une mer de brume dans la vallée, deux villages perchés avec peu de fenêtres allumées, le tube vert d'un minaret. Images : `media/lieux/rue_*.png`.

| Pièce (`dehors/`) | Rôle | Matière dans Unreal |
|---|---|---|
| `ciel_nuit` | dôme de 860 m : dégradé, étoiles, nuages éclairés par la lune | Unlit, albedo ÷ 3 dans l'émission |
| `lune` | disque de la lune, deux fois sa taille réelle | Unlit, découpée par l'alpha |
| `fond_montagnes` | bande de 360° à 420 m : montagnes, vallée, villages, brume | Unlit, translucide ou Masked par l'alpha, albedo ÷ 3 |
| `versant` | la vraie pente, jusqu'à 127 m de la porte | éclairée normalement, sans collision |
| `arbres_versant`, `broussailles_versant` | les arbres et buissons **lointains**, en cartes. À moins de 28 m (arbres) ou 12 m (buissons) de la rue, ce sont de vrais arbres : voir ci-dessous | Masked, deux faces |

- Ces trois pièces lumineuses : ni ombre, ni collision, ni Lumen (« Affect Dynamic Indirect Lighting » décoché), pas de Distance Field.
- La lumière directionnelle doit venir de la lune : direction vers la lune (4,45 ; -1,27 ; 3,38) dans les axes de Blender, soit 36° de haut, à l'est. C'est déjà celle du couloir et de la cour.
- Le brouillard est peint dans l'image. Ajouter seulement un brouillard volumétrique léger près du sol (Exponential Height Fog, densité 0,01 à 0,02) et le couper avant 300 m, sinon la montagne disparaît.
- `ciel_nuit` et `fond_montagnes` font 8192 pixels de large : les compresser en BC7, sans mipmaps pour le ciel, et régler le Virtual Texture Streaming si la mémoire manque.
- **Idée de jeu** : les lumières des villages s'éteignent une à une au fil de la nuit. Il suffit de poser un petit cache noir devant la bande. À la fin, plus aucune.
- Le relief est inventé, dans l'esprit du Djurdjura vu du nord. Aucune donnée réelle n'a servi.

### Les arbres en volume

Tronc, branches, rameaux et feuilles modélisés : on peut tourner autour, et la lampe torche passe entre les branches. Quelques modèles dans `arbres/`, **répétés** autour de la maison, du moulin et de la source.

| Modèle | De près | Version légère |
|---|---|---|
| `olivier_a`, `olivier_b` | `<nom>` (tronc et rameaux) et `<nom>_feuilles` | `<nom>_leger` |
| `chene_vert_a`, `chene_vert_b` | pareil | pareil |
| `frene` (étêté, pour nourrir les bêtes) | pareil | pareil |
| `lentisque_a`, `lentisque_b`, `lentisque_c` | `<nom>`, un seul fichier | pareil |

`arbres/poses.json` dit où les planter : `lieux`, puis le nom du lieu, puis une liste. Chaque ligne donne `modele`, `detail` (`plein` = version de près, `leger` = version légère), `origine` et `rotation` comme dans `pieces.json`, dans le repère du lieu, et `echelle` (la même sur les trois axes).

| Lieu | Arbres et buissons | Triangles répétés |
|---|---|---|
| `dehors` (rue et cour) | 143 | 408 000 |
| `moulin` | 109 | 282 000 |
| `source` | 49 | 108 000 |

Ces triangles s'ajoutent à ceux du lieu, mais ils tournent tout autour du joueur : il n'en voit qu'une partie à la fois. Si la carte peine, passer d'abord les `plein` en `leger`, puis enlever les ombres des `leger`.

- Bois : opaque, Nanite possible. Feuilles et versions légères : Masked, deux faces, Two Sided Foliage, Specular 0,15.
- Sans collision : le joueur n'atteint aucun de ces arbres.
- Vent : très léger, sur les feuilles seulement.

## Se cacher (fait : placard et lit)

| Cachette | Où | Ce qu'on voit | Mouvement de Teryel |
|---|---|---|---|
| Placard à lattes | couloir, mur de droite, juste après la fenêtre (`game/assets/models/cachettes/`) | le couloir par des fentes de 34 mm, l'œil à 1,50 m | `passe_cachette`, puis `ouvre_armoire` si on bouge |
| Sous le lit | chambre, côté tête | des pieds nus, puis son visage au ras du sol | `sous_lit` |

Règles proposées : on retient son souffle avec une touche, pas plus de dix secondes ; elle ne fouille jamais deux fois de suite le même endroit ; une cachette déjà utilisée trois fois finit par être ouverte. Dans les contes, Teryel reconnaît les gens à l'odeur : porter la gandoura de la grand-mère (armoire de la chambre) pourrait lui faire perdre la trace. Tout cela est inventé, sauf l'odorat de l'ogresse.

## Le moulin à huile (modélisé)

Accordé par Mehdi. Le moulin du village, à dix minutes à pied sous la maison. On y a pressé les olives jusqu'à la fin des années 1970 ; ensuite le village est allé au moulin à moteur de la vallée. En novembre 1989, c'est la saison des olives, et quelqu'un a recommencé à s'en servir.

La figure du lieu est **Settut**, la vieille qui ment toujours. On ne la voit pas : on l'entend, et on trouve où elle dort.

**Repère propre au moulin**, en mètres : x le long de la salle, y vers le fond, z vers le haut. Sol à z = 0, origine à l'angle intérieur entre le mur de la porte et le pignon ouest. Il se place dans Unreal où l'on veut, d'un seul bloc.

```
 vue de dessus (intérieur 9,6 x 5,8 m)

 y = 5,8 +--------------------------------------------------+
         | cases    \  piste du mulet  /        jarres foyer |
         | à olives   .-----------.             à huile      |
         | (3)       /  bassin     \            (nord)       |
         |          (   et meule    )===== flèche   PRESSOIR |
         |           \             /        bacs             |
         | harnais    '-----------'         établi, mesures  |
 y = 0   +-----[ porte ]------------------------------------+
         0    1,1   2,5     4,15          7,0            9,6   x
              aire du moulin : tas de grignons, vieille meule, abreuvoir
```

| Zone | Où | Ce qu'on y voit |
|---|---|---|
| Aire | y de -6 à -0,6 | sol noirci, tas de grignons, vieille meule usée contre le mur, muret. **Le squelette du mulet**, encore attaché à l'anneau de la façade, l'abreuvoir à une encolure de trop |
| Autour | jusqu'à 124 m | chemin qui descend vers le village depuis la brèche du muret (1,95 ; -6,2), talus et mur de soutènement éboulé derrière le moulin (y ≈ 8,7), trois vieux oliviers, broussailles, rochers |
| Meule | centre (4,15 ; 2,95), piste jusqu'à 2,6 m de rayon | bassin de pierre, meule debout de 1,24 m, axe vertical, flèche pour le mulet |
| Pressoir | x = 8,55 | deux montants, traverse taraudée, table de pierre à rigole, pile de scourtins. **La vis manque** |
| Bacs | x 7,0 à 7,9 | deux bacs de décantation : l'huile monte, l'eau noire reste dessous |
| Jarres, foyer | mur du fond et angle nord-est | grandes jarres à huile, chaudron pour l'eau chaude |
| Cases à olives | pignon ouest | une case par famille, avec sa marque. La troisième n'a pas d'olives : Settut y dort |
| Toit | faîte à 4,50 m | tuiles sur roseaux ; un trou, vers x = 7,8, laisse tomber la lune sur la meule debout |

### Passage du joueur

Rayon du joueur : 30 cm. Porte de 1,40 m. On fait le tour complet de la meule par la piste (1,2 m de large). Entre la piste et le pressoir, 0,9 m. Pousser la flèche se fait à pied, en marchant sur la piste.

### Ce qu'on y joue (proposition)

1. La clé du moulin vient du miroir de la chambre. Le cahier de Nna Tassadit montre une meule et une flèche barrée.
2. La vis du pressoir pend sous le toit, hors d'atteinte, au bout d'une corde. Cette corde passe par une poulie et s'enroule autour de l'axe de la meule.
3. Une voix de vieille femme, tout près, aide le joueur. Elle dit de quel côté pousser. **Elle ment.** Dans son sens, la corde s'enroule, la vis remonte et cogne la poutre : le bruit porte loin dans la nuit. Dans l'autre sens, la corde se déroule et la vis descend.
4. Les traces le disent aussi : les sabots du mulet tournent dans un sens, et des pieds nus sont revenus par-dessus, dans l'autre.
5. On remonte la vis, on presse la dernière pile de scourtins. Il coule d'abord un jus rouge sombre, puis l'huile. **Cette huile sert aux lampes de la source.**
6. En défaisant la pile, on trouve un scourtin qui n'est pas en alfa : il est tressé en cheveux de femmes, comme les ballots du garde-manger.

**Le mulet** : il est mort attaché, et depuis longtemps. Dans la piste, pourtant, ses sabots sont frais. Rien ne l'explique.

### Le son

Pierre qui roule sur les noyaux, bois qui grince à chaque tour au même endroit, goutte dans le bac. Settut parle toujours **dans le dos** du joueur, plus près à chaque tour. Quand on la contrarie, elle se tait ; c'est ce silence qui doit faire peur.

### Pour Unreal

- `moulin_axe` tourne autour de z, dans les deux sens, sans limite. `moulin_meule` est son enfant : elle roule autour de la flèche, d'un tour pour 0,62 m de rayon.
- `vis_moulin` se livre suspendue. Sa note donne sa place dans le pressoir.
- `huile_moulin` et `jus_moulin` sont masqués au départ.
- `moulin_terrain` remplace le sol de `prepare_terrain.py`. Le relief continue celui des montagnes peintes : poser `dehors/fond_montagnes` et `ciel_nuit` autour, comme à la maison. Le joueur peut marcher sur `moulin_chemin` ; le fermer dans le noir, vers 40 m, par un muret invisible ou un brouillard.
- `moulin_arbres` et `moulin_herbes` : cartes à deux faces, sans collision, hors de Lumen.
- Tout le reste comme pour la maison : mêmes règles, `pieces.json`, matières par leur nom.

### Tradition et invention

| Élément | Source |
|---|---|
| Meules tournées par des mulets, pâte en couches dans des sacs ronds d'alfa ou de jonc empilés autour d'une « aiguille », décantation d'un jour et demi à deux jours, eaux noires (margines) à part, grignons brûlés | Vérifié dans un reportage sur un moulin de Lakhdaria (algerie360.com, 2016) |
| Presses en bois à vis, scourtins, tissu pour ramasser l'huile sur l'eau | Vérifié pour le nord du Maroc (Revue d'ethnoécologie, 2017) ; le dessin exact du pressoir kabyle est reconstitué de mémoire, à vérifier par quelqu'un qui en a connu un |
| Settut, la vieille des contes, qui noue l'énigme avec le héros | Contes kabyles, vérifié dans l'article cité pour la source |
| Settut ment toujours, conseils à inverser, corde sur l'axe, scourtin de cheveux, mulet mort attaché | **Inventé** pour le jeu |

## La source, *tala* (modélisée)

Accordée par Mehdi. La fontaine du village, en contrebas, là où descend la brèche du mur de la rue (x ≈ -5,9). C'était l'endroit des femmes : les hommes n'y passaient qu'au petit matin, pour leurs ablutions. Le mur du sentier cache la fontaine à qui vient du village, et il cache aussi le village à celle qui est à la fontaine.

La figure du lieu est **la mariée de la source**. Quelques jours avant ses noces, la mariée allait déposer une offrande à la source. Celle-là n'est pas remontée.

**Repère propre à la source**, en mètres : x vers la droite, y vers la roche, z vers le haut. Parvis à z = 0, origine au milieu du parvis, au pied des arcs. Il fait nuit ; la lune vient du même côté qu'à la maison.

```
 vue de dessus

 y = 6    ////////// roche ///////[ fente : passage ]////////
 y = 4,2  +------------------------------------------+
          |  voûte     bassin 1 (l'œil de la source)  |
          |  niches    bassin 2 (deux becs)    niches |
 y = 0    +====[ arc ]=====(pilier)=====[ arc ]=======+
          |  banc     bassin 3 (cruches)        banc  |
          |            parvis de dalles               |
          |  lavoir : bassin 4, dalles à frotter      |
 y = -5   +-------------------------+    rigole       |
            escalier du sentier     |  bassin 5 (abreuvoir)
            derrière le mur écran   +-----------------+
         x = -3,6                 0                  3,6
```

| Bassin | Où | Ce qu'il a de particulier |
|---|---|---|
| 1. L'œil | au fond de la voûte, sous la roche | l'eau sort de la pierre ; la fente du passage est au-dessus |
| 2. Les becs | devant l'œil | deux becs de pierre, on y remplit les cruches |
| 3. Les cruches | entre les arcs et le parvis | margelle creusée par les cruches |
| 4. Le lavoir | parvis, à gauche | grandes dalles inclinées, le voile flotte ici |
| 5. L'abreuvoir | plus bas, à droite | long, étroit, pour les bêtes |

### Passage du joueur

Escalier de 1,1 m entre le mur écran et le talus. Arcs de 1,9 m. Sous la voûte, on circule autour des bassins par 0,8 m au moins. Le passage du fond ne s'ouvre qu'à la fin.

### Ce qu'on y joue (proposition)

1. La mariée approche **quand un bassin ne reflète plus aucune lumière**. On ne la voit d'abord que dans l'eau.
2. Neuf niches et rebords peuvent recevoir une lampe ; on en a quatre, plus l'huile du moulin. Chaque lampe ne se reflète que dans certains bassins, selon où elle est posée et où l'on se tient. C'est une énigme de regard : il faut aller voir dans l'eau, pas compter.
3. Les becs gouttent : chaque goutte trouble le reflet une seconde. La torche éclaire, mais elle ne compte pas : dès qu'on la tourne ailleurs, le bassin est noir.
4. Quand les cinq bassins gardent un reflet, l'eau du bassin 1 baisse et découvre le passage. Il suit l'eau dans la roche ; il peut rejoindre la mare de la caverne, sous la maison.
5. À trouver : le petit pot plein de fèves de l'offrande, le voile dans le lavoir, la bague au fond du bassin 3, et la **seconde moitié du bracelet** dans le bassin de l'œil.

**Ce qui inquiète sans attaquer** : des pieds nus mouillés vont du lavoir au bassin de l'œil et n'en reviennent pas (`pas_source`). Des savates de femme sont rangées au bord du lavoir (`savates_source`). Au figuier sauvage, parmi les vieux chiffons votifs, une bande arrachée au voile de la mariée, et le nœud est frais (`chiffon_voile`).

### Le son

L'eau couvre tout : on n'entend plus les bracelets de Teryel. La peur vient de là. Quand un bassin s'éteint, son filet d'eau s'arrête.

### Pour Unreal

- Une nappe d'eau par bassin (`eau_source_1` à `eau_source_5`), à plat, à part, pour les reflets. Lumen suffit de près ; un plan de réflexion se garde pour le bassin qu'on regarde.
- `eau_source_1` descend de 40 cm à la fin de l'énigme.
- **La mariée** : deux attitudes, jamais ensemble, masquées au départ. `mariee_loin` : debout, tête penchée, tant qu'un seul bassin est noir. `mariee_pres` : les paumes et la bouche ouverte contre le voile, quand il est trop tard. Origine entre les pieds, elle regarde vers -Y.
- **Son reflet d'abord** : pour qu'on ne la voie que dans l'eau, poser une copie retournée sous la nappe (échelle z = -1 autour du plan d'eau), visible seulement à travers le bassin noir ; ne montrer la vraie qu'ensuite, ailleurs que là où le joueur regardait.
- Ses voiles (`_voile`) : transparents, deux faces, sans collision ni ombre dure.
- Les places de lampe sont dans `pieces.json` sous le nom `place_lampe_1` à `place_lampe_9`.

### Tradition et invention

| Élément | Source |
|---|---|
| Fontaine des femmes, souvent hors du village, sentier raide ; hommes au petit matin pour les ablutions ; amendes si l'on salit l'eau | Vérifié : N. Belmessaoud-Boukhalfa, WIT Press, 2011 |
| La mariée y dépose une offrande (*waâda*), puis un petit pot rempli de fèves, signe de fécondité | Même article |
| Dans les contes, l'eau est le bord entre les mondes, et la rencontre avec Settut s'y fait souvent | Même article |
| Voûte, arcs, niches, nombre de bassins | Reconstitué d'après l'allure générale des fontaines de village ; à comparer avec celle que Mehdi ou sa famille connaît |
| Chiffons votifs noués aux branches près d'un lieu sacré | Usage attesté en Afrique du Nord |
| La mariée qui n'est pas remontée, son voile noué à l'arbre, les pas mouillés, la règle des reflets, le passage vers la caverne, l'année 1926 et l'interdiction de la commune | **Inventé** pour le jeu |

## La forêt de l'Akfadou (modélisée)

Accordée par Mehdi le 25 décembre 2026. C'est le dernier lieu : la forêt où habite Teryel. On y monte de nuit, dans le brouillard, par un chemin creux sous de très grands chênes. Au bout, une falaise de grès, une grotte murée, et trois portes qui n'ont rien à faire là.

**Repère propre à la forêt**, en mètres. Origine au pied de la porte du milieu ; la falaise est vers +y, le sentier arrive de -y ; la clairière est plate, à z = 0. Un seul bloc à poser dans Unreal.

```
 vue de dessus                                             z du sentier

  y = 13,3   porte du fond (celle du couloir, vue de l'autre côté)
  y = 11,1        ( salle ronde )                             -0,3
                       |  passage bas, 1,32 m au plus serré
  y =  0   ==[1]==[2]==[3]==  mur et trois portes              0
  y = -4      chaises en arc
  y = -11    ------ clairière ------                           0
  y = -21      sentier          chêne creux (0,3 ; -20,8)     -1,3
  y = -34          tronc couché en travers (0,95 m dessous)   -3,6
  y = -42               ~~~ passerelle ~~~ ruisseau           -4,6
  y = -57   barrière
  y = -60   panneau, début du sentier (y = -66)               -5,6
```

| Zone | Où | Ce qu'on y voit |
|---|---|---|
| Entrée | y de -66 à -55 | panneau du service des forêts, barrière restée entrouverte |
| Ruisseau | y ≈ -42 | deux troncs et des planches clouées. Une planche manque, une autre pend à son clou |
| Tronc couché | (3,9 ; -33,6) | un chêne arraché avec ses racines. On passe dessous à quatre pattes |
| Chêne creux | (0,3 ; -20,8) | **cachette**. Le garde forestier s'y est réfugié : sa lanterne vide, sa besace, son carnet |
| Clairière | y de -11 à 0 | cinq chaises pliantes, **les mêmes que devant la maison pendant la veillée**. Quatre regardent les portes, celle du milieu regarde le bois |
| Les trois portes | x = -2,05, 0 et 2,05 | à gauche une porte d'axxam sculptée, au milieu des planches bleues avec une main de laiton, à droite une tôle verte à judas. Une paire de chaussures et une lampe à huile devant chacune. Des tresses et des bracelets pendent du surplomb |
| Derrière la porte 1 | | un mur de terre et de racines ; une tresse y est prise |
| Derrière la porte 2 | | une niche, et un miroir couvert d'un drap |
| Derrière la porte 3 | y de 0,5 à 9 | le passage : on avance courbé |
| Salle ronde | centre (-0,35 ; 11,15) | un feu entretenu, une table basse mise pour deux, le mur des tresses et des bracelets, et au fond la vieille porte du couloir |

La forêt est faite de 335 arbres et plantes répétés (`arbres/poses.json`, lieu `foret`) : chênes zéens jeunes, vieux et morts, houx, fougères.

### Ce qu'on y joue (proposition)

1. Le carnet du garde donne la règle, sans la dire : « Trois voix. Deux ne font que parler. Derrière la troisième, quand elle parle, on entend tinter. Une voix n'a pas de bras. Elle, si. »
2. À chaque porte, une voix connue : la grand-mère à gauche, l'enfant au milieu, Teryel à droite, qui imite n'importe qui. Il faut **écouter les bracelets**, comme au début du jeu. Mais ici le vent fait aussi tinter ceux du surplomb : attendre qu'il tombe.
3. Cette fois, la règle est retournée. Dans la maison, les bracelets disaient à qui ouvrir. Ici, ils disent où elle est, et c'est là qu'il faut aller.
4. Une mauvaise porte n'est pas la mort. Derrière la première, de la terre, et derrière soi une chaise qui grince : l'une d'elles s'est tournée. Derrière la deuxième, le miroir : le découvrir montre la clairière avec les cinq chaises occupées.
5. Dans la salle, la table est mise pour deux, un bol est neuf. Au mur, chaque tresse est une femme qui a ouvert ; la cheville du milieu est vide et vient d'être taillée.
6. Au fond, la vieille porte du couloir. **Cette fois, c'est le joueur qui frappe trois coups**, de l'intérieur. De l'autre côté, quelqu'un écoute s'il porte des bracelets.

**La fin est à Mehdi.** Celle-ci referme l'histoire sur les trois coups du début ; elle ne demande aucun modèle de plus.

### Passage du joueur

Essayé dans Blender avec la capsule du jeu (rayon 0,24 m, 1,70 m debout, 1,00 m accroupi, marches de 0,20 m), arbres compris. Pas encore dans Unreal.

| Endroit | Résultat |
|---|---|
| Du panneau aux trois portes | Libre, sauf sous le tronc : **là, il faut s'accroupir**. À gauche et à droite du tronc, des fourrés de houx ferment la pente |
| Portes | 0,86 m sur 1,80 m |
| Passage de la grotte | Debout jusqu'à y = 3,2 environ, puis accroupi jusqu'à la salle ronde |
| Chêne creux | On y entre accroupi, on s'y relève. Entrée de 0,72 m, 1,25 m de creux |

Le terrain continue de tous les côtés. Fermer la marche à 6 m du sentier par des volumes invisibles : le brouillard et le noir font le reste. Les arbres repérés `arbre` n'ont pas de collision : en mettre une aux troncs `zeen_*` à moins de 6 m du sentier, et un volume dans les houx de chaque côté du tronc couché, vers (-3,3 ; -35,6) et (10,4 ; -32,1).

### Pour Unreal

- **Brouillard** : le lieu est fait pour. À 60 m on ne doit plus rien voir ; les images de `media/lieux/foret_*.png` donnent la densité. Lune basse, bleue, derrière la falaise.
- `ruisseau_eau` : même matière translucide que les bassins de la source. Faire glisser l'image vers +x.
- `passerelle_planche` tombe à l'eau au premier passage. Donner à `passerelle` une collision simple, une rampe de 1,1 m de large.
- `porte_voix_1` à `3` s'ouvrent vers le joueur : axe z, course -108°. Ne pas en ouvrir deux à la fois.
- `foyer_grotte_braises` et les quatre lampes à huile sont les seules lumières chaudes du lieu.
- `carnet_garde_ouvert` est une pièce `rechange` : la montrer quand le joueur lit le carnet.
- `tresse_mur_*` et `bracelets_pendus_*` ont leur origine au point d'accroche : quelques degrés de balancement suffisent.
- `feuilles_mortes_foret` et `chene_creux_lierre` : deux faces, découpés par l'alpha, sans ombre portée ni collision.
- La grotte ne se voit jamais en même temps que le sentier : deux niveaux séparés si la mémoire manque.

### Tradition et invention

| Élément | Source |
|---|---|
| Chênes zéens et afarès, certains vieux de plus de cinq siècles | Vérifié : [CIRAD, *Bois et forêts des tropiques*](https://revues.cirad.fr/index.php/BFT/article/view/20359/20118) |
| Grès de Numidie, houx dans le sous-bois | Vérifié : [Laribi et coll., *Fitosociologia*, 2008](https://www.scienzadellavegetazione.it/wp-content/uploads/2023/07/52.pdf) |
| Fougère aigle | Courante dans ce genre de forêt, mais non vérifiée pour l'Akfadou |
| Teryel qui vit à l'écart, dans la forêt ou une grotte | Tradition (voir `docs/CONCEPT.md`) |
| Les bracelets qu'on fait tinter pour être reconnue | Tradition : le conte de Ghriba |
| Le garde et son carnet, les trois portes, les chaises, la table mise, le mur des tresses, la porte du couloir au fond | **Inventé** pour le jeu |

## L'école d'Ighil (modélisée)

Accordée par Mehdi le 25 décembre 2026. Une école de village à classe unique, fermée le **lundi 21 novembre 1988 au milieu d'une leçon de lecture**, un an jour pour jour avant le mardi 21 novembre 1989 entouré sur le calendrier de la cuisine. Personne n'est revenu chercher les cartables.

**Repère propre à l'école**, en mètres. Origine au coin de la classe, au pied du mur du tableau et du mur du préau ; sol de la classe à z = 0. Le tableau est sur le mur x = 0 : les élèves regardent vers -x. La cour est vers -y, le ravin derrière la classe, vers +y.

```
 vue de dessus

  y = 6,2  +-----+==fen==+==fen==+==fen==+    ravin
           |rés. |bureau                 poêle
           |  R  |  du maître   [3]  [6]  [9]renversé
           +--p--|            =armoire=
                 |tableau       [2]  [5]  [8]
                 |estrade
                 |              [1]  [4]  [7]  patères
  y = 0          +-PORTE-+==fen==+==fen==+
                 |  préau (banc, robinets)      |
  y = -3,4       +--o-----o-----o-----o-----o---+
                         cour
                   mât             cloche
  y = -14  +--------------[portail]-------------+   chemin
        x = -4   0       3,6   6,4          13
```

| Zone | Où | Ce qu'on y voit |
|---|---|---|
| Cour | x de -4 à 13, y de -14 à -3,4 | portail de tôle entrouvert et sa chaîne, mât dont la corde bat, sol de terre, feuilles |
| Préau | y de -3,4 à -0,3 | toit de tôle à une feuille arrachée, robinets, banc, cloche, **marelle** dont la case du ciel s'appelle « la porte », **toise** des élèves : dix-sept traits, et un dix-huitième à 2,31 m, au nom de Ghriba |
| Classe | 8,60 x 6,20 m, 3,30 m de haut | neuf pupitres doubles, tableau, estrade, bureau du maître, poêle, armoire vitrée, carte murale, dix-huit patères, un trou dans le plafond au-dessus du dernier rang |
| Réserve | x de -1,90 à -0,22, y de 3,75 à 6,20 | **cachette** : une porte à claire-voie où il manque deux lames, d'où l'on voit toute la classe |

### Ce qu'on y joue (proposition)

1. Au tableau, la leçon du 21 novembre 1988, en arabe à droite et en français à gauche. Quatre mots ont été effacés du plat de la main, les mêmes dans les deux langues.
2. **Trois mots sont écrits sur des ardoises** : « la porte » dans le casier du pupitre 6, « mon père » dans la réserve, « tes bracelets » dehors, sur le banc du préau. Chacune se pose à sa place sous le tableau (`place_ardoise_1` à `3`).
3. Le quatrième mot est un prénom que personne n'a écrit. Il se déduit : le **registre** a dix-huit lignes, mais la douzième n'a qu'un prénom ; le **plan de la classe**, dans le tiroir du bureau, a une place barrée, au fond du côté de la porte ; une ardoise dit « 18 - 1 = 17 » ; la toise dit le même prénom.
4. Sur cette place (pupitre 7), une ardoise jamais servie cache cinq griffures. Avec une craie du tiroir, le joueur y écrit **Ghriba** (`ardoise_ghriba`).
5. Les quatre ardoises posées, les mots reviennent au tableau, d'une autre main (`tableau_panneaux_complet`). Dehors, la cloche sonne seule. Le pupitre 7 se déverrouille : dedans, un **bracelet d'enfant**. C'est celui qui manque au mur de la grotte, dans la forêt.
6. La leçon donne aussi la phrase de passe du conte, « fais sonner tes bracelets », avant les trois portes de l'Akfadou.

**Bou Berrak.** Il dort sur le dernier pupitre de la rangée du milieu, sous une couverture. Règle : **quand son souffle s'arrête, ne plus bouger et ne plus respirer** (une touche à tenir). Chaque bruit, verre, abattant ou plâtre, le rapproche d'un rang, jamais sous les yeux du joueur : la lampe se détourne, on entend un poids se poser, et il est plus près. Trois places, `bou_berrak_1` à `3`. À la troisième il tend la main : noir, son poids sur la poitrine, et l'on se réveille assis au pupitre 7. Se cacher dans la réserve le fait retourner au fond. **Depuis la réserve, lampe éteinte, on ne voit que les deux fenêtres de la cour** ; à sa troisième place, sa tête et ses épaules masquent le bas de la seconde. Le joueur sait où il est en regardant laquelle est entamée (vérifié : œil à 1,58 m, à 12 cm de la porte, là où manque une lame).

### Passage du joueur

Porte de la classe : 0,90 m sur 2,12 m. Deux allées de 0,86 m entre les pupitres. Porte de la réserve : 0,86 m sur 2,04 m. Mesuré debout (1,75 m) sur les fichiers livrés, objets compris, avec la capsule par défaut d'Unreal (rayon 34 cm) : du portail au tableau, au bureau, aux deux allées, au pupitre 7, au poêle, à l'armoire et jusque dans la réserve, tout se rejoint. Pas encore essayé dans Unreal. Les fenêtres ont des barreaux. Fermer la marche au portail et le long des murs de la cour.

### Pour Unreal

- Matières découpées par l'alpha : `pochoir_ecole` (nom de l'école, marelle, toise) et `feuilles_sol`. Le pochoir est posé 1 mm devant le mur : sans ombre portée, ou en Decal.
- `tableau_efface` et `tableau_complet` ont les mêmes UV : on peut aussi fondre l'un dans l'autre, au lieu d'échanger les pièces.
- `bou_berrak_1` à `3`, `registre_ouvert`, `ardoise_ghriba` et `tableau_panneaux_complet` sont des pièces `rechange` : masquées au départ. Sa couverture est figée : pour le faire respirer, un léger gonflement par le World Position Offset (0,8 cm, toutes les 6 s) suffit.
- `lampe_ecole_1` et `2` pendent à leur plafonnier : origine en haut du fil, quelques degrés de balancement quand il se déplace.
- La lune vient du côté de la cour : elle entre par les fenêtres du préau et par la tôle arrachée. Le ravin reste noir.
- Arbres du chemin et du ravin : `arbres/poses.json`, lieu `ecole`.
- Marcher sur `verre_casse_classe` ou `gravats_classe` doit faire du bruit pour lui.

### Tradition et invention

| Élément | Source |
|---|---|
| Bou Berrak, qui s'assoit sur la poitrine des dormeurs et les empêche de bouger | Tradition maghrébine de la paralysie du sommeil ; le nom et les détails changent d'une région à l'autre, **à faire relire** |
| La phrase du tableau : la fille frappe, le père demande de faire sonner les bracelets | Tradition : le conte de Ghriba (« Vava Inouva »), la phrase est récrite |
| La semaine d'école du samedi au mercredi | Repos du jeudi et du vendredi à cette époque |
| Mobilier : pupitres doubles à encriers, poêle, tabliers roses et bleus | Vraisemblable, mais **non vérifié** pour un village kabyle de 1988. La carte murale est dessinée d'après des coordonnées approchées |
| L'élève sans nom, la dix-huitième patère, les 2,31 m, le bracelet dans le pupitre, la règle du souffle | **Inventé** pour le jeu |

## Autres lieux proposés

Classés dans l'ordre où je les ferais. Chacun ajoute **une règle** au jeu, sonore ou lumineuse, comme la porte et les bracelets. La colonne « Travail » compare au salon (71 fichiers).

| # | Lieu | Règle et figure | Énigme principale | À trouver | Travail |
|---|---|---|---|---|---|
| 1 | **Cour et cuisine** de la maison (**fait**, voir plus haut) : figuier, puits, four à pain, cuisine de 1980 | Aucun monstre : c'est le refuge, où l'on revient entre deux lieux | Remettre l'eau et le courant : fusible en porcelaine, pompe du puits, bouteille de gaz | Fusible, manivelle, huile, allumettes | 1 salon |
| 2 | **Chambre de Nna Tassadit** (**faite**, voir plus haut), condamnée depuis l'enterrement | **Le miroir** : le découvrir montre la pièce telle qu'elle est vraiment, mais elle te voit aussi | La chambre n'est pas rangée pareil dans le miroir. Remettre les objets à leur place réelle ouvre l'armoire | Cahier de la grand-mère, photo datée, clé du moulin | 1 salon |
| 3 | **Moulin à huile** du village (**fait**, voir plus haut) : meule, pressoir à vis, jarres | **Settut**, la vieille qui ment toujours. Ses conseils s'inversent | Faire tourner la meule en suivant l'inverse de ce qu'elle dit | Huile pour les lampes, vis du pressoir | 1,5 salon |
| 4 | **La source** (*tala*) (**faite**, voir plus haut) : bassins, voûte, lavoir, nuit | **La mariée de la source**. Elle n'approche que si l'eau ne reflète aucune lumière | Placer des lampes pour que chaque bassin garde un reflet jusqu'au passage | Voile, bague, seconde moitié du bracelet | 1,5 salon |
| 5 | **École abandonnée** (**faite**, voir plus haut), fermée en cours d'année | **Bou Berrak**, qui pèse sur les dormeurs. Quand il est là, ne plus bouger ni respirer | Reconstituer la dernière leçon au tableau pour savoir quel enfant manquait | Registre d'appel, cloche, chaussure d'enfant | 2 salons |
| 6 | **Forêt de l'Akfadou** et fin du jeu (**faite**, voir plus haut) : chênes zéens, brouillard, grotte murée | **Teryel** chez elle. Toutes les règles à la fois | Reconnaître la vraie voix parmi trois, bracelets compris | (fin) | 3 salons |

À écarter pour l'instant : le **hammam** et la **casbah**. Ils sont en ville, loin du village, et casseraient l'unité de lieu d'une nuit de novembre 1989. Ils feraient une bonne suite.

Ce que disent les traditions sur Settut, Bou Berrak et la mariée de la source varie beaucoup d'une région à l'autre : les règles ci-dessus sont **inventées** à partir de ces figures, et à faire relire comme le reste.

## Les photos de famille

**Inventé, à garder ou à changer.** Toutes les photos de la maison ont été prises le même automne, dans la cour de l'axxam, et elles ne racontent pas la même chose d'une pièce à l'autre.

| Où | La photo | Ce qui cloche |
|---|---|---|
| Couloir, `cadre_1` | une femme seule devant le mur de pierres | son visage a été gratté à l'aiguille |
| Couloir, `cadre_2` | deux sœurs, l'une assise | rien, à première vue |
| Couloir, `cadre_3` | deux femmes et une enfant devant une couverture tendue | un visage gratté ; **deux pieds nus dépassent sous la couverture**, derrière elles |
| Salon, `cadre_buffet_2` | la femme seule | le visage est intact |
| Salon, `cadre_buffet_1` | les deux sœurs | celle qui est debout s'est tournée vers l'autre, on ne voit plus son visage |
| Salon, `cadre_mur` | la famille | la femme au visage gratté **n'y est plus** : sa place est vide |
| Chambre, `photo_datee` | deux femmes voilées, de près | au dos, au crayon : 21 nov. 1959. Arrachée d'un album : du papier noir est resté collé aux coins |

Énigme possible : comparer les photos du couloir et celles du salon pour comprendre laquelle des femmes a disparu, et qui se tenait derrière la couverture. Les photos sont des matières (`portrait_*`) : Unreal peut les échanger pendant que le joueur a le dos tourné.

## À décider par Mehdi

1. Quels lieux garder, et dans quel ordre.
2. Le garde-manger est-il la fin du premier chapitre, ou un endroit où l'on revient plusieurs fois ?
3. Qui est l'enfant à la chaussure ? Le sous-sol et l'école y font tous les deux allusion.
4. Que se passe-t-il le **mardi 21 novembre 1989** ? Le jour est entouré sur le calendrier de la cuisine, sans explication : c'est à toi de choisir.
5. Le chien et les empreintes de la cour : les garder dès le début, ou les faire apparaître après une étape ?
6. Qui sont les deux femmes voilées de la photo du **21 novembre 1959** ? L'une peut être Nna Tassadit jeune. L'autre reste à choisir. Et qui se tient derrière la couverture, sur la photo du couloir ?
7. Qui a cloué la porte de la chambre, et qui a posé le sel derrière ?
8. L'objet noué dans les cheveux de la baignoire : la première moitié du bracelet est modélisée et jouable. Est-ce que ça te va ?
9. Qui a écrit les deux lettres de France, et de quand date la dernière que Nna Tassadit a ouverte ?
10. Qui a tenu la plume pour la **lettre du salon** ? Elle est signée Nna Tassadit et écrite en français, alors que son cahier montre qu'elle ne savait pas écrire. Proposition : elle l'a dictée à l'écrivain public ou à l'institutrice du village, qui en saurait donc long. La lettre reste en français parce que le joueur doit pouvoir la lire.
