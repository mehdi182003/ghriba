# Objets de la maison

Écrit par `python pipeline/fiche.py`, d'après les fichiers livrés. Images dans `media/objets/`. Le couloir a sa propre fiche : `docs/OBJETS_COULOIR.md`.

**Rien n'a encore été essayé dans Unreal.**

## Importer

- Un `.glb` = une pièce, sans image : le nom du matériau désigne la texture. Mètres, Y vers le haut dans le fichier, standard glTF.
- Poser chaque pièce à l'origine indiquée, sans échelle, et sans rotation sauf si la colonne Origine en donne une (angles autour de x, y puis z, axes de Blender). Origine `0 0 0` : les sommets sont déjà dans le repère de la maison.
- Unreal est en centimètres et main gauche : une position (x y z) de Blender devient (100x, -100y, 100z), et l'angle d'une rotation autour de z change de signe.
- **fixe** : ne bouge pas. **ouvrant** : origine sur la charnière ou la glissière ; l'axe et la course sont dans les axes de Blender, 0 = fermé, tel que livré. **libre** : peut se prendre ou tomber ; origine au centre, sauf pour ce qui pend (au point d'accroche). **rechange** : remplace une autre pièce à un moment du jeu, ne pas poser les deux.
- Pas de maillage de collision dans les fichiers. Masses approximatives. Tout est aussi dans `pieces.json`, à côté des modèles.

## Matières à ajouter dans Unreal

Fichiers `game/assets/textures/<nom>_{albedo,normal,orm}.webp`, relief OpenGL (inverser le vert). Les UV sont à l'échelle : une répétition = une unité d'UV. L'usure est déjà peinte.

| Matière | Remplace dans la maquette | Taille | Une répétition couvre |
|---|---|---|---|
| `teck` | plastique_gris (boîtier de la télévision) | 1024 | 0,4 m |
| `noyer_verni` | bois_verni (meubles du salon) | 1024 | 0,7 m |
| `noyer_use` | bois_verni (arêtes usées des meubles) | 1024 | 0,7 m |
| `bois_blanc` | bois_verni (intérieur et dos des meubles) | 1024 | 0,6 m |
| `plastique_noir` | noir (façade de la télévision) | 1024 | 0,4 m |
| `chrome` | argent (chromes de la télévision) | 1024 | 0,25 m |
| `coton` | laine (napperon) | 1024 | 0,072 m |
| `caoutchouc` | noir (pieds, joints, fil et fiche) | 1024 | 0,3 m |
| `bakelite_rouge` | noir (bouton marche de la télévision) | 1024 | 0,2 m |
| `alu` | argent (papier d'aluminium de l'antenne) | 1024 | 0,12 m |
| `alu_brosse` | argent (plaques gravées) | 1024 | 0,25 m |
| `velours_damas` | velours (banquettes, coussins) | 1024 | 0,5 m |
| `velours_uni` | velours (rideaux) | 1024 | 0,5 m |
| `cordon` | laine (passepoil, cordons, franges) | 1024 | 0,04 m |
| `tapis_salon` | tapis (tapis du salon) | 2048 | posée une fois, UV de 0 à 1 |
| `cuivre_grave` | cuivre (plateau à thé) | 1024 | posée une fois, UV de 0 à 1 |
| `argent_use` | argent (théière) | 1024 | 0,25 m |
| `argent_grave` | argent (frise de la théière) | 1024 | 0,038 m |
| `os_vieux` | poterie (incrustations de la table) | 1024 | 0,2 m |
| `feuille_the` | aucune (feuilles de menthe au fond des verres) | 1024 | 0,05 m |
| `poterie_kabyle` | poterie (vase, jarres et bols peints) | 1024 | posée une fois, UV de 0 à 1 |
| `cire_use` | cire (bougies) | 1024 | 0,15 m |
| `acier_bleui` | noir (aiguilles de l'horloge) | 1024 | 0,2 m |
| `salon_bas` | mur_s (bas des murs du salon, de 0 à 1,35 m) | 2048 | 2 m |
| `salon_platre` | haut des murs du salon, de 1,35 à 2,85 m (remplace salon_haut) | 2048 | 2 m |
| `salon_plafond` | enduit (plafond du salon) | 2048 | 2 m |
| `granito_salon` | granito (sol du salon) | 2048 | 1,6 m |
| `platre_casse` | nouvelle matière : plâtre cassé et gravats | 1024 | 0,5 m |
| `brique_creuse` | nouvelle matière : briques creuses sous le plâtre | 1024 | 0,84 m |
| `bois_peint` | bois_vieux (volets du salon) | 1024 | 0,8 m |
| `moellons` | pierre (mur de l'étable, pierres sous l'enduit) | 2048 | 2 m |
| `pave_etable` | pierre (sol de l'étable et du sous-sol) | 2048 | 1,6 m |
| `axxam_sol` | terre_battue (sol de l'axxam) | 2048 | 2 m |
| `axxam_mur` | chaux et frise (murs de l'axxam, de z = -0,16 à 1,84 m) | 2048 | 2 m |
| `axxam_haut` | chaux (murs de l'axxam, au-dessus de 1,84 m) | 2048 | 2 m |
| `roseaux_fumes` | roseaux (sous-face du toit) | 1024 | 0,8 m |
| `bois_fume` | bois_vieux (poutres, poteaux, soupente, métier) | 1024 | 1 m |
| `cedre` | bois_vieux (coffre, trappe, plats) | 1024 | 0,7 m |
| `argile_ikufan` | argile (jarres à grain, foyer, banquette) | 1024 | 0,8 m |
| `ikufan_releves` | nouvelle matière : jarres à grain, décor en relief blanchi au kaolin et peint | 2048 | posée une fois, UV de 0 à 1 |
| `coffre_sculpte` | bois_vieux (face sculptée du coffre) | 2048 | posée une fois, UV de 0 à 1 |
| `cendre_fine` | cendre | 1024 | 0,5 m |
| `charbon_bois` | charbon (bûches brûlées, marmite) | 1024 | 0,41 m |
| `braise_vive` | braise (lumière propre : multiplier l'albédo) | 1024 | 0,12 m |
| `corde_alfa` | fil (cordes d'alfa, liens) | 1024 | 0,06 m |
| `paille_litiere` | peau_mouton (paille de l'étable) | 1024 | 0,5 m |
| `toison_brute` | peau_mouton (toison) | 1024 | 0,4 m |
| `toison_poil` | peau_mouton (laine, découpée par l'alpha, deux faces) | 2048 | posée une fois, UV de 0 à 1 |
| `paille_brins` | paille (brins, découpés par l'alpha, deux faces) | 1024 | 0,5 m |
| `tissage_axxam` | tapis (tissage sur le métier) | 2048 | posée une fois, UV de 0 à 1 |
| `laine_filee` | fil, laine (chaîne, écheveaux écrus) | 1024 | 0,05 m |
| `laine_rouge` | laine (écheveaux rouges) | 1024 | 0,035 m |
| `ail_tresse` | ail | 1024 | 0,1 m |
| `piment_sec` | piment | 1024 | 0,053 m |
| `pierre_marche` | nouvelle matière : pierre taillée des marches de l'étable | 1024 | 1 m |
| `pierre_meule` | pierre (meule, trépied du foyer) | 1024 | 0,6 m |
| `poterie_jarre` | poterie (grandes jarres à eau) | 1024 | posée une fois, UV de 0 à 1 |
| `terre_cuite` | poterie (marmite, jarres simples) | 1024 | 0,5 m |
| `jute` | laine (sacs, liens de chiffon) | 1024 | 0,1 m |
| `grain_orge` | paille (grain répandu, silos) | 1024 | 0,05 m |
| `farine` | sel (farine) | 1024 | 0,4 m |
| `lettre_recto` | papier (lettre, recto) | 2048 | posée une fois, UV de 0 à 1 |
| `lettre_verso` | papier (lettre, verso) | 2048 | posée une fois, UV de 0 à 1 |
| `argent_emaille` | argent (bracelets, face émaillée) | 1024 | 0,032 m |
| `corail` | piment (perles des bracelets) | 512 | 0,03 m |
| `gros_sel` | sel (ligne de sel du seuil) | 1024 | 0,12 m |
| `noir_use` | noir (bakélite, fils et petites pièces noires) | 1024 | 0,25 m |
| `coton_file` | fil (coton : cordons, voile, ficelles) | 512 | 0,044 m |
| `miroir_pique` | miroir (tain piqué) | 1024 | 1 m |
| `ampoule_poudree` | ampoule (verre poussiéreux) | 512 | 0,12 m |
| `dorure_usee` | dorure (filet des verres à thé) | 512 | 0,06 m |
| `meche_brulee` | mèche (bougies, lampes à huile) | 256 | 0,025 m |
| `roche_taillee` | roche taillée (escalier, silos, galerie, ossuaire) | 2048 | 2 m |
| `roche_caverne` | roche nue (garde-manger) | 2048 | 2,5 m |
| `sol_caverne` | terre du sous-sol | 2048 | 2 m |
| `linceul` | linceul | 1024 | 0,6 m |
| `os_ancien` | os anciens | 1024 | 0,3 m |
| `toile_rouge` | toile de chaussure | 1024 | 0,16 m |
| `gomme_blanche` | caoutchouc blanc sali | 1024 | 0,2 m |
| `orge_moisie_bord` | bord des tas d'orge (découpé) | 1024 | posée une fois, UV de 0 à 1 |
| `vannerie_spirale` | nouvelle matière : vannerie en spirale (colombins d'alfa cousus, V suit les colombins : 12 par carreau) | 1024 | 0,2 m |
| `cendre_foyer` | nouvelle matière : cendre d'un grand foyer (non répétée, centrée sur le feu ; la couleur rejoint celle du sol de la caverne au bord) | 2048 | 2 m |
| `bois_coupe` | bout de tronc | 1024 | posée une fois, UV de 0 à 1 |
| `eau_noire` | eau noire | 1024 | 1 m |
| `cheveux_feutres` | cheveux feutrés | 1024 | 0,14 m |
| `cheveux_meches` | mèches de cheveux (découpées) | 1024 | 0,47 m |
| `orge_moisie` | orge moisie | 1024 | 0,2 m |
| `laine_ballot` | laine des ballots | 1024 | 0,5 m |
| `calcite` | calcite (stalactites) | 1024 | 0,8 m |
| `mains_roche` | mains au henné (décalque) | 2048 | posée une fois, UV de 0 à 1 |
| `faience` | nouvelle matière : faïence blanche de 15 cm, seize carreaux | 2048 | 0,6 m |
| `faience_frise` | nouvelle matière : frise de faïence bleue et ocre, seize carreaux | 2048 | 0,6 m |
| `carreau_ciment` | carreaux (sol de la cuisine), seize carreaux de 20 cm | 2048 | 0,8 m |
| `cuisine_bas` | nouvelle matière : bas des murs de la cuisine, de 0 à 1,35 m | 2048 | 2 m |
| `cuisine_haut` | nouvelle matière : haut des murs de la cuisine, de 1,35 à 2,85 m | 2048 | 2 m |
| `cuisine_plafond` | enduit (plafond de la cuisine) | 2048 | 2 m |
| `email_blanc` | email (cuisinière, réfrigérateur, bassines) | 1024 | 0,6 m |
| `email_frigo` | émail du réfrigérateur (remplace email_blanc sur lui) : un dessin plus grand que l'objet, rien ne se répète | 2048 | 1,4 m |
| `email_bleu` | email (casseroles bleues) | 1024 | 0,4 m |
| `email_vert` | email (théière et gobelets) | 1024 | 0,4 m |
| `alu_cuisine` | nouvelle matière : aluminium des marmites | 1024 | 0,3 m |
| `fonte_grasse` | nouvelle matière : fonte des brûleurs et de la pompe | 1024 | 0,4 m |
| `zinc_galva` | nouvelle matière : tôle galvanisée (seaux, bassines) | 1024 | 0,5 m |
| `porcelaine` | email (fusibles, isolateurs) | 1024 | 0,12 m |
| `tube_neon` | nouvelle matière : tube fluorescent (à rendre lumineux quand le courant revient) | 512 | posée une fois, UV de 0 à 1 |
| `tole_gaz` | nouvelle matière : bouteille de gaz | 1024 | 0,6 m |
| `tole_verte` | nouvelle matière : tôle peinte en vert (porte de la cour, portail) | 1024 | 1 m |
| `carton` | nouvelle matière : carton | 1024 | 0,5 m |
| `formica_jaune` | nouvelle matière : formica jaune (buffet, table) | 1024 | 0,5 m |
| `formica_creme` | nouvelle matière : formica crème (portes, chaises) | 1024 | 0,5 m |
| `plastique_rouge` | nouvelle matière : plastique rouge (bassine, passoire) | 1024 | 0,32 m |
| `plastique_creme` | nouvelle matière : plastique crème (radio, réfrigérateur) | 1024 | 0,4 m |
| `tuyau_orange` | nouvelle matière : tuyau de gaz | 1024 | 0,15 m |
| `plastique_vert` | nouvelle matière : plastique vert (balai, pinces, jerrican) | 1024 | 0,19 m |
| `vichy_rouge` | nouvelle matière : cotonnade à carreaux (rideau de la paillasse) | 1024 | 0,2 m |
| `toile_ciree` | nouvelle matière : toile cirée de la table (posée une fois) | 2048 | posée une fois, UV de 0 à 1 |
| `bois_creme` | bois_verni (porte, fenêtre et étagères de la cuisine) | 1024 | 0,8 m |
| `ciment_use` | nouvelle matière : ciment lissé (paillasse, lavoir, dalles) | 2048 | 1,2 m |
| `granito_coule` | granito (évier, appuis de fenêtre) | 2048 | 0,8 m |
| `oignon` | nouvelle matière : oignons (U autour, V de la racine au col) | 512 | posée une fois, UV de 0 à 1 |
| `pousse_verte` | nouvelle matière : pousse d'oignon | 512 | 0,2 m |
| `olive_noire` | nouvelle matière : olives noires | 512 | 0,2 m |
| `citron` | nouvelle matière : citron desséché | 512 | 0,1 m |
| `oeuf` | nouvelle matière : coquille d'œuf | 512 | 0,1 m |
| `semoule_grain` | nouvelle matière : semoule en grain | 1024 | 0,2 m |
| `smen` | nouvelle matière : smen (beurre salé) | 512 | 0,3 m |
| `pain_rassis` | nouvelle matière : pain rassis | 1024 | 0,24 m |
| `cour_crepi` | nouvelle matière : crépi des murs de la cour, plus de 1,25 m au-dessus du sol | 2048 | 2 m |
| `cour_crepi_bas` | nouvelle matière : crépi des murs de la cour, de 0 à 1,25 m (V = hauteur) | 2048 | 2 m |
| `cour_parpaing` | nouvelle matière : parpaings nus (mur de clôture) | 2048 | 2 m |
| `moellons_cour` | nouvelle matière : mur de pierres, dehors (façade de l'axxam) | 2048 | 2 m |
| `beton_coffre` | nouvelle matière : béton coffré (dalle du toit, poteaux, margelle) | 2048 | 1,5 m |
| `bloc_ciment` | nouvelle matière : parpaing brut (blocs posés dans la cour) | 1024 | 0,5 m |
| `cour_terre` | nouvelle matière : terre de la cour | 2048 | 2 m |
| `cour_dalle` | nouvelle matière : dalle de ciment du trottoir | 2048 | 2 m |
| `ecorce_olivier` | nouvelle matière : écorce d'olivier (bois de chauffage) | 1024 | 0,5 m |
| `raquette` | nouvelle matière : raquette de figuier de Barbarie | 1024 | 0,5 m |
| `tuile_canal` | nouvelle matière : tuile canal | 1024 | 0,6 m |
| `tole_bleue` | nouvelle matière : tôle peinte en bleu (portail) | 1024 | 1 m |
| `bois_gris` | nouvelle matière : bois grisé par la pluie | 1024 | 0,8 m |
| `alfa_tresse` | nouvelle matière : alfa tressé (paniers) | 1024 | 0,16 m |
| `grillage_poule` | nouvelle matière : grillage à poules (découpé par l'alpha, deux faces) | 1024 | 0,1 m |
| `terre_four` | nouvelle matière : terre du four à pain | 1024 | 1 m |
| `four_dome` | nouvelle matière : dôme du four à pain (vu de dessus, posé une fois) | 2048 | posée une fois, UV de 0 à 1 |
| `herbes_seches` | nouvelle matière : herbes sèches (découpées par l'alpha, deux faces ; 50 x 25 cm) | 1024 | posée une fois, UV de 0 à 1 |
| `suie` | nouvelle matière : suie | 1024 | 0,34 m |
| `robe_fleurie` | nouvelle matière : cotonnade fleurie (robe sur le fil) | 1024 | 0,6 m |
| `drap_lave` | nouvelle matière : drap lavé, resté dehors (linge sur le fil) | 1024 | 1 m |
| `plumes_poule` | nouvelle matière : plumes de poule (découpées par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `bois_bleu` | nouvelle matière : bois peint en bleu, écaillé (porte de la salle d'eau) | 1024 | 0,8 m |
| `empreintes_boue` | nouvelle matière : empreintes de pieds nus dans la boue (découpées par l'alpha ; gauche et droite) | 1024 | posée une fois, UV de 0 à 1 |
| `eau_flaque` | nouvelle matière : eau de pluie dans la boue (flaque) | 1024 | 1,6 m |
| `boue_rive` | nouvelle matière : boue mouillée au bord des flaques (bande découpée, V de l'eau vers la terre) | 1024 | posée une fois, UV de 0 à 1 |
| `chambre_haut` | nouvelle matière : haut des murs de la chambre, à partir de 1 m (motif au rouleau) | 2048 | 2 m |
| `chambre_bas` | nouvelle matière : bas des murs de la chambre, de 0 à 1 m (V = hauteur) | 2048 | 2 m |
| `ciment_rouge` | nouvelle matière : ciment teinté rouge, ciré (sol de la chambre) | 2048 | 2,4 m |
| `toile_matelas` | nouvelle matière : toile à matelas rayée | 1024 | 0,6 m |
| `couverture_laine` | nouvelle matière : couverture de laine tissée, bandes rouges et noires | 2048 | 1,2 m |
| `tapis_brun` | nouvelle matière : tapis tissé, fond brun (descente de lit) | 1024 | 0,8 m |
| `dentelle` | nouvelle matière : rideau au crochet (découpé par l'alpha, deux faces) | 1024 | posée une fois, UV de 0 à 1 |
| `amendil` | nouvelle matière : foulard kabyle noir à fleurs et bandes (posé une fois) | 1024 | posée une fois, UV de 0 à 1 |
| `carton_valise` | nouvelle matière : carton gaufré (valise) | 1024 | 0,5 m |
| `marbre_gris` | nouvelle matière : marbre gris (dessus de commode) | 1024 | 1 m |
| `fer_laque` | nouvelle matière : fer laqué noir (lit) | 1024 | 0,8 m |
| `toile_araignee` | nouvelle matière : toile d'araignée d'angle (découpée par l'alpha, deux faces, posée une fois) | 1024 | posée une fois, UV de 0 à 1 |
| `cahier_nna` | nouvelle matière : cahier de Nna Tassadit (planche : couverture, dos, deux pages dessinées) | 2048 | posée une fois, UV de 0 à 1 |
| `tirage_date` | nouvelle matière : photographie datée (planche : image et dos) | 1024 | posée une fois, UV de 0 à 1 |
| `glace_armoire` | nouvelle matière : glace de l'armoire (posée une fois, au milieu) | 2048 | posée une fois, UV de 0 à 1 |
| `mains_glace` | nouvelle matière : mains sur la glace (découpées par l'alpha, posées une fois) | 1024 | posée une fois, UV de 0 à 1 |
| `robe_fete` | nouvelle matière : robe de fête kabyle (galons en bas, uni en haut) | 1024 | 0,94 m |
| `fouta_rayee` | nouvelle matière : fouta rayée (tissu de hanches kabyle) | 1024 | 0,8 m |
| `email_brun` | nouvelle matière : émail brun (poêle à mazout) | 1024 | 0,6 m |
| `tole_noire` | nouvelle matière : tôle noire (tuyau de poêle) | 1024 | 0,7 m |
| `faience_eau` | nouvelle matière : faïence céladon de 15 cm, douze carreaux ; la dernière rangée est vert bouteille (frise) | 2048 | 0,6 m |
| `eau_haut` | nouvelle matière : haut des murs de la salle d'eau, de 1,50 à 2,85 m | 2048 | 2 m |
| `eau_plafond` | nouvelle matière : plafond de la salle d'eau | 2048 | 2 m |
| `gres_casse` | nouvelle matière : sol en carreaux cassés, scellés au ciment | 2048 | 1,2 m |
| `email_bain` | nouvelle matière : émail intérieur de la baignoire et du lavabo (posé une fois : U autour, 0 sous le robinet ; V de la bonde, 0, au bord, 1) | 2048 | posée une fois, UV de 0 à 1 |
| `fonte_bain` | nouvelle matière : fonte peinte en vert d'eau, écaillée (extérieur de la baignoire) | 1024 | 0,8 m |
| `cuivre_bain` | nouvelle matière : cuivre du chauffe-bain | 1024 | 0,8 m |
| `gres_turc` | nouvelle matière : grès émaillé du cabinet à la turque (posé une fois, vu de dessus) | 1024 | posée une fois, UV de 0 à 1 |
| `verre_martele` | nouvelle matière : verre martelé (lames du fenestron) | 1024 | 0,72 m |
| `toile_bain` | nouvelle matière : rideau de douche en toile plastifiée (V = hauteur depuis l'ourlet), deux faces | 2048 | 2 m |
| `resine_rose` | nouvelle matière : résine rose (dentier) | 512 | 0,1 m |
| `crepe_noir` | nouvelle matière : crêpe noir du gant de gommage | 512 | 0,1 m |
| `griffures` | nouvelle matière : griffures sur la porte, côté intérieur (découpées par l'alpha, posées une fois) | 1024 | posée une fois, UV de 0 à 1 |
| `bois_mouille` | nouvelle matière : bois mouillé de la salle d'eau (tabouret, caillebotis) | 1024 | 0,36 m |
| `cheveux_noyes` | nouvelle matière : cheveux noirs trempés, serrés (V le long de la mèche, une image pour 36 cm) | 1024 | 0,08 m |
| `cheveux_noyes_brins` | nouvelle matière : fines mèches trempées, brin par brin (découpe alpha, quatre mèches côte à côte, pointes en haut) | 1024 | 0,12 m |
| `eau_repandue` | nouvelle matière : eau répandue sur le carrelage, à poser en décalque (alpha progressif) | 1024 | 0,8 m |
| `facade_chaux` | nouvelle matière : façade blanchie à la chaux, plus de 1,25 m au-dessus de la rue | 2048 | 2 m |
| `facade_bleu` | nouvelle matière : bas de la façade, soubassement bleu, de 0 à 1,25 m (V = hauteur) | 2048 | 2 m |
| `pierre_seche` | nouvelle matière : murets de pierre sèche, au bord de la rue | 2048 | 2 m |
| `rue_terre` | nouvelle matière : rue du village, terre détrempée et pierres | 2048 | 2 m |
| `versant` | nouvelle matière : versant vu de loin (herbe sèche en touffes, terre, schiste à nu) | 2048 | 9 m |
| `feuilles_olivier` | nouvelle matière : rameaux d'olivier (découpés par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `bache` | nouvelle matière : bâche de toile cirée, verte, moisie (voiture) | 2048 | 1,5 m |
| `rocher` | nouvelle matière : roche nue, calcaire et schiste (blocs éboulés, pierres isolées, dessus des murets) | 2048 | 1 m |
| `ecorce_ancienne` | nouvelle matière : écorce d'un olivier très vieux (V le long du tronc) | 2048 | 0,094 m |
| `poteau_bois` | nouvelle matière : poteau de bois créosoté (V le long du poteau) | 1024 | 1,2 m |
| `feuilles_figue` | nouvelle matière : feuilles du grand figuier (découpées par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `ecorce_vieux_figuier` | nouvelle matière : écorce du grand figuier (V le long de la branche) | 2048 | 0,078 m |
| `plantes_sauvages` | nouvelle matière : plantes sauvages (touffe d'herbe, orties, ronce, fenouil sec ; découpées par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `lierre` | nouvelle matière : lierre (rameaux découpés par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `feuilles_vigne` | nouvelle matière : feuilles de vigne en novembre et grappe oubliée (découpées par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `coulures_facade` | nouvelle matière : coulures de pluie, humidité, salpêtre, fissures (voile sur les façades ; à poser en Decal ou en matière translucide) | 2048 | posée une fois, UV de 0 à 1 |
| `arbres_loin` | nouvelle matière : arbres du versant (olivier, chêne vert, frêne, lentisque), photographiés sur de vrais arbres modélisés ; découpés par l'alpha, deux faces ; planche 2 x 2 | 2048 | posée une fois, UV de 0 à 1 |
| `laine_burnous` | nouvelle matière : laine blanche foulée des burnous | 2048 | 0,8 m |
| `soie_burnous` | nouvelle matière : soie tressée (ganses, glands et brandebourgs des burnous) | 512 | 0,048 m |
| `toison_meche` | nouvelle matière : mèches de la toison (découpées par l'alpha, deux faces ; quatre touffes côte à côte, racine en bas) | 1024 | posée une fois, UV de 0 à 1 |
| `galette` | nouvelle matière : croûte de la galette de semoule (posée, vue d'en haut) | 1024 | posée une fois, UV de 0 à 1 |
| `portrait_femme_salon` | nouvelle matière : la même photo, intacte (buffet du salon) | 1024 | posée une fois, UV de 0 à 1 |
| `portrait_soeurs_salon` | nouvelle matière : les deux sœurs, une autre pose (buffet du salon) | 1024 | posée une fois, UV de 0 à 1 |
| `portrait_famille_salon` | nouvelle matière : la famille ; la femme grattée n'y est plus (grand cadre du salon) | 1024 | posée une fois, UV de 0 à 1 |
| `vase_mare` | nouvelle matière : vase autour de la mare, posée d'en haut sur 3,4 x 3 m | 2048 | posée une fois, UV de 0 à 1 |
| `eau_mare` | nouvelle matière : eau de la mare, posée d'en haut sur 3,4 x 3 m | 2048 | posée une fois, UV de 0 à 1 |
| `boites_fer` | nouvelle matière : boîtes en fer, bidon d'huile, allumettes (planche d'étiquettes) | 2048 | posée une fois, UV de 0 à 1 |
| `papiers_eau` | nouvelle matière : étiquettes et emballages de la salle d'eau (planche) | 2048 | posée une fois, UV de 0 à 1 |
| `calendrier_1989` | nouvelle matière : calendrier de novembre 1989 (posé une fois) | 2048 | posée une fois, UV de 0 à 1 |
| `sac_papier` | nouvelle matière : sac de ciment en papier kraft (imprimé, mouillé, séché) | 1024 | 0,66 m |
| `journal_1989` | nouvelle matière : journal du 15 novembre 1989 (posé une fois, double page de 82 x 57 cm, dans le bas de l'image) | 2048 | posée une fois, UV de 0 à 1 |
| `papiers_facade` | nouvelle matière : plaques et papiers de la façade (planche) | 2048 | posée une fois, UV de 0 à 1 |
| `papiers_chambre` | nouvelle matière : papiers, étiquettes et cadran (planche) | 2048 | posée une fois, UV de 0 à 1 |
| `pochoirs` | nouvelle matière : encres et peintures au pochoir, découpées par l'alpha (sac de semoule, bouteille de gaz) | 1024 | posée une fois, UV de 0 à 1 |
| `moulin_mur` | nouvelle matière : murs du moulin, de 0 à 1,9 m (V = hauteur), noircis par l'huile ; image deux fois plus large que haute : 4 m sur 2 m | 2048 | 2,8 m |
| `moulin_haut` | nouvelle matière : murs du moulin, plus haut (même dessin, sans huile) | 2048 | 2 m |
| `moulin_sol` | nouvelle matière : sol du moulin, terre et grignons tassés, gras | 2048 | 2 m |
| `moulin_aire` | nouvelle matière : aire devant le moulin, terre tachée de grignons | 2048 | 2 m |
| `pierre_moulin` | nouvelle matière : pierre du moulin, imbibée d'huile (bassin, table du pressoir) | 2048 | 1 m |
| `meule_flanc` | nouvelle matière : flanc de la meule (disque posé une fois, centre au milieu) | 2048 | posée une fois, UV de 0 à 1 |
| `tresse_huile` | nouvelle matière : tranche des scourtins, tresse d'alfa trempée d'huile et de pâte | 1024 | 0,24 m |
| `bois_huile` | nouvelle matière : bois du moulin et du pressoir, imbibé d'huile | 2048 | 1 m |
| `cuir_harnais` | nouvelle matière : cuir de harnais, sec et craquelé | 1024 | 0,54 m |
| `peau_mulet` | nouvelle matière : peau de mulet desséchée, poil ras | 1024 | 0,5 m |
| `olives_tas` | nouvelle matière : olives ridées en tas (cases du moulin) | 2048 | 0,42 m |
| `pate_olive` | nouvelle matière : pâte d'olive sèche au fond du bassin | 2048 | 0,6 m |
| `grignons` | nouvelle matière : grignons (marc d'olive), tas et sol | 2048 | 0,4 m |
| `scourtin` | nouvelle matière : scourtin d'alfa (disque posé une fois, centre au milieu) | 2048 | posée une fois, UV de 0 à 1 |
| `scourtin_cheveux` | nouvelle matière : scourtin tressé en cheveux (même disque) | 2048 | posée une fois, UV de 0 à 1 |
| `huile_rance` | nouvelle matière : huile rance et eau noire dans les bacs | 1024 | 1 m |
| `huile_neuve` | nouvelle matière : huile fraîche (nappe, filet du pressoir) | 512 | 1 m |
| `jus_olive` | nouvelle matière : jus rouge sombre (margines) qui sort avant l'huile | 512 | 1 m |
| `empreintes_moulin` | nouvelle matière : piste de la meule, sabots et pieds nus (découpe ; U le long de la piste sur 2,2 m, V du mur vers le bassin sur 1,1 m) | 2048 | posée une fois, UV de 0 à 1 |
| `comptes_moulin` | nouvelle matière : comptes des familles au charbon et à la chaux (découpe, posée une fois) | 2048 | posée une fois, UV de 0 à 1 |
| `bois_bout` | nouvelle matière : bois de bout d'un poteau scié (un disque par image, cœur au milieu) | 512 | 0,12 m |
| `chaux_source` | nouvelle matière : murs de la source, de 0 à 2 m (V = hauteur), chaux humide verdie au pied ; image deux fois plus large que haute : 4 m sur 2 m | 2048 | 2,7 m |
| `voute_source` | nouvelle matière : enduit de la voûte, gouttes, dépôts de calcaire, suie des lampes | 2048 | 2 m |
| `pierre_source` | nouvelle matière : pierre taillée des bassins, des arcs et du pilier, mouillée, verdie dans les creux | 2048 | 1 m |
| `dalle_source` | nouvelle matière : dalles du parvis et du sol de la voûte, usées, mousse dans les joints, flaques | 2048 | 2,6 m |
| `roche_source` | nouvelle matière : roche vive de la source, ruisselante, mousse sur les ressauts | 2048 | 2,5 m |
| `mousse_source` | nouvelle matière : coussins de mousse | 1024 | 0,4 m |
| `fond_source` | nouvelle matière : fond des bassins, vase, algues, gravier, tessons | 2048 | 1 m |
| `eau_source` | nouvelle matière : eau claire de la source. L'albedo est ce qui flotte (poussière, film, feuilles mortes), son alpha dit où ; à l'état pur l'eau est transparente et teintée | 2048 | posée une fois, UV de 0 à 1 |
| `filet_source` | nouvelle matière : filet d'eau qui tombe (alpha = l'écume et les stries, le reste est transparent) ; faire défiler dans le sens de la longueur | 512 | posée une fois, UV de 0 à 1 |
| `capillaire` | nouvelle matière : capillaire (fougère des murs mouillés, tiges noires, folioles en éventail ; découpée par l'alpha, deux faces ; planche 2 x 2, le pied en bas) | 2048 | posée une fois, UV de 0 à 1 |
| `laurier_rose` | nouvelle matière : laurier-rose en novembre, gousses et dernières fleurs (découpé par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `cresson` | nouvelle matière : cresson et lentilles d'eau vus de dessus (découpés par l'alpha ; planche 2 x 2, à plat sur l'eau) | 1024 | posée une fois, UV de 0 à 1 |
| `voile_mariee` | nouvelle matière : voile de la mariée, mousseline trempée, bordure brodée (posé une fois ; l'alpha est une transparence : à lire en Translucent, ou Masked tramé) | 2048 | posée une fois, UV de 0 à 1 |
| `feves` | nouvelle matière : fèves sèches | 512 | 0,12 m |
| `pochoir_source` | nouvelle matière : interdiction peinte sur le mur de la source, au pochoir (découpée par l'alpha, posée une fois sur 1,1 x 0,55 m) | 2048 | posée une fois, UV de 0 à 1 |
| `pas_mouilles` | nouvelle matière : pas mouillés d'une femme, pieds nus (découpés par l'alpha, deux pas par image : le gauche à gauche, le droit à droite, orteils en haut) | 1024 | posée une fois, UV de 0 à 1 |
| `buee_vitre` | nouvelle matière : buée sur une vitre (alpha progressif : translucide ou Decal, à faire monter en fondu) | 1024 | 0,4 m |
| `buee_cuisine` | nouvelle matière : buée de la fenêtre de la cuisine, « regarde derrière le drap » écrit au doigt en arabe (dessin unique ; translucide ou Decal, en fondu) | 1024 | posée une fois, UV de 0 à 1 |
| `buee_miroir` | nouvelle matière : buée du miroir de la salle d'eau, dessin au doigt : la baignoire, ce qui en sort, un bracelet coupé en deux (dessin unique ; translucide ou Decal, en fondu) | 1024 | posée une fois, UV de 0 à 1 |
| `toron_alfa` | nouvelle matière : toron d'alfa (feuilles d'alfa entières, V le long du toron) | 1024 | 0,05 m |
| `orge_noyee` | nouvelle matière : grain noyé (orge pourrie, trempée, peau de moisissure) | 1024 | 0,2 m |
| `voile_noye` | nouvelle matière : voile porté par la mariée, mousseline trempée (posé une fois, U = largeur, V = longueur, bas de l'image = devant ; l'alpha est une transparence) | 2048 | posée une fois, UV de 0 à 1 |
| `robe_noyee` | nouvelle matière : robe de la mariée, robe de fête trempée (V = 0 à l'ourlet) | 1024 | 1,2 m |
| `peau_noyee` | nouvelle matière : peau de la mariée, livide et mouillée (vue seulement à travers le voile) | 1024 | 0,3 m |
| `feuilles_chene_vert` | nouvelle matière : rameaux de chêne vert (découpés par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `feuilles_frene` | nouvelle matière : rameaux de frêne en novembre (découpés par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `feuilles_lentisque` | nouvelle matière : rameaux de lentisque et ses baies (découpés par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `feuilles_zeen` | nouvelle matière : rameaux de chêne zéen en novembre (découpés par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `ecorce_zeen` | nouvelle matière : écorce de chêne zéen, avec sa mousse (V le long du tronc) | 2048 | 0,19 m |
| `ecorce_chene_vert` | nouvelle matière : écorce de chêne vert (V le long du tronc) | 1024 | 0,086 m |
| `ecorce_frene` | nouvelle matière : écorce de frêne (V le long du tronc) | 1024 | 0,096 m |
| `feuilles_sol` | nouvelle matière : feuilles mortes de chêne zéen, une par case (découpées par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `litiere_zeen` | nouvelle matière : sol de la forêt, feuilles mortes de chêne zéen | 2048 | 2 m |
| `sentier_foret` | nouvelle matière : sentier de la forêt, boue tassée et feuilles écrasées | 2048 | 1,6 m |
| `gres_mousse` | nouvelle matière : grès de l'Akfadou, moussu (rochers, falaise de la grotte) | 2048 | 2,5 m |
| `bois_pourri` | nouvelle matière : bois pourri, cœur des vieux troncs (V le long du fil) | 1024 | 0,8 m |
| `fougere_aigle` | nouvelle matière : frondes de fougère aigle rouillées (découpées par l'alpha, deux faces ; planche 2 x 2) | 2048 | posée une fois, UV de 0 à 1 |
| `feuilles_houx` | nouvelle matière : rameaux de houx et ses baies (découpés par l'alpha, deux faces ; planche 2 x 2) | 1024 | posée une fois, UV de 0 à 1 |
| `papiers_foret` | nouvelle matière : panneau de la forêt et carnet du garde (planche) | 2048 | posée une fois, UV de 0 à 1 |
| `ecole_bas` | nouvelle matière : bas des murs de l'école, de 0 à 1,40 m | 2048 | 2 m |
| `ecole_haut` | nouvelle matière : haut des murs de l'école, de 1,40 à 3,30 m | 2048 | 2 m |
| `ecole_carreaux` | nouvelle matière : carreaux de ciment de l'école, seize carreaux de 25 cm | 2048 | 1 m |
| `tableau_efface` | nouvelle matière : tableau noir de l'école, dernière leçon, quatre mots effacés (dessin unique) | 2048 | posée une fois, UV de 0 à 1 |
| `tableau_complet` | nouvelle matière : tableau noir de l'école, leçon reconstituée (remplace tableau_efface, mêmes UV) | 2048 | posée une fois, UV de 0 à 1 |
| `ardoises_ecole` | nouvelle matière : ardoises d'écoliers, écrites à la craie (planche de douze, 24 x 16 cm chacune) | 2048 | posée une fois, UV de 0 à 1 |
| `bois_pupitre` | nouvelle matière : bois des pupitres | 1024 | 0,7 m |
| `dessus_pupitre` | nouvelle matière : abattants des pupitres, encre et couteau (planche de six, 62 x 41 cm chacun) | 2048 | posée une fois, UV de 0 à 1 |
| `pochoir_ecole` | nouvelle matière : peinture et craie sur les murs de l'école (nom de l'école, marelle, tailles des enfants), découpées par l'alpha | 2048 | posée une fois, UV de 0 à 1 |
| `papiers_ecole` | nouvelle matière : papiers de l'école (registre, plan de classe, alphabet, horaire, cahiers) | 2048 | posée une fois, UV de 0 à 1 |
| `carte_algerie` | nouvelle matière : carte murale de l'Algérie, toilée (posée une fois) | 2048 | posée une fois, UV de 0 à 1 |
| `tablier_rose` | nouvelle matière : tablier d'écolière, vichy rose | 1024 | 0,13 m |
| `tablier_bleu` | nouvelle matière : tablier d'écolier, vichy bleu | 1024 | 0,13 m |
| `couverture_berrak` | nouvelle matière : couverture de Bou Berrak, laine sombre et crasseuse | 2048 | 1,2 m |
| `tunique_berrak` | nouvelle matière : tunique de Bou Berrak | 1024 | 1 m |
| `peau_berrak` | nouvelle matière : peau de Bou Berrak, grise et gonflée, comme celle d'un dormeur qui ne se lève plus | 1024 | 0,3 m |

Matières du couloir réutilisées : `bakelite`, `cuir_brut`, `cuir_use`, `drap`, `email_jauni`, `fer_rouille`, `laiton`, `paille`, `plastique_bleu_use`, `plastique_gris_use`, `porte_sculptee`.

Matières transparentes, à faire dans Unreal : `the` (liquide sombre : thé dans les verres, huile dans les lampes), `verre_lampe` (verre de lampe), `verre_martele` (verre martelé des portes : laisse passer la lumière, pas la vue), `verre_the` (verre à thé, légèrement vert), `verre_vert` (verre à bouteille vert), `verre_vitre` (vitre ancienne).

Matières unies, sans texture : `ampoule`, `ecran`, `mur_c`, `verre`.

Réglages particuliers :

- `feuilles_sol` : découpée par l'alpha (Masked), deux faces, sans collision.
- `sentier_foret` : bande qui suit le sentier : V va le long du chemin, U en travers ; ne pas décaler.
- `papiers_foret` : planche : panneau et carnet du garde.
- `papiers_ecole` : planche : registre, plan de la classe, alphabet, horaire, cahiers.
- `carte_algerie` : un seul dessin, celui de la carte murale.
- `pochoir_ecole` : découpée par l'alpha (Masked) : nom de l'école, marelle et toise, posés à 1 mm du support ; sans ombre portée, ou en Decal.
- `tableau_efface` : un seul dessin : les trois panneaux du tableau, quatre mots effacés.
- `tableau_complet` : même tableau, mêmes UV, les quatre mots revenus : peut se fondre dans `tableau_efface`.
- `ardoises_ecole` : planche de onze ardoises écrites ; les lignes de la craie sont dans l'albedo et la rugosité.
- `ecole_bas` : peinture verte du bas des murs : V est la hauteur, ne pas décaler.
- `ecole_haut` : enduit du haut des murs : V est la hauteur, ne pas décaler.
- `peau_berrak` : un peu de Subsurface aide ; pas de reflet franc.
- `couverture_berrak` : laine tissée, deux faces : cocher Two Sided.
- `tablier_rose` : coton léger, deux faces.
- `tablier_bleu` : coton léger, deux faces.
- `salon_platre` : V est la hauteur : (z - 1,35) / 2, l'humidité est peinte sous le plafond ; ne pas décaler.
- `moulin_mur` : V est la hauteur (0 à 1,9 m) ; image deux fois plus large que haute, 4 m sur 2 m.
- `chaux_source` : V est la hauteur (0 à 2 m) ; image deux fois plus large que haute, 4 m sur 2 m.
- `empreintes_moulin` : découpée par l'alpha (Masked), deux faces ; mieux en Decal.
- `comptes_moulin` : découpée par l'alpha (Masked), deux faces ; mieux en Decal.
- `meule_flanc` : disque posé une fois, centre au milieu de l'image.
- `scourtin` : disque posé une fois, **opaque** : la tresse est découpée dans le modèle.
- `scourtin_cheveux` : même chose que `scourtin`, opaque.
- `huile_neuve` : liquide : rugosité presque nulle, faire défiler V le long du filet.
- `huile_rance` : liquide épais : rugosité faible, reflets nets.
- `jus_olive` : liquide : comme `huile_neuve`.
- `peau_mulet` : cuir sec : tissu fin par endroits, cocher Two Sided.
- `toron_alfa` : V suit le toron : ne pas projeter autrement.
- `tresse_huile` : V suit la tranche du scourtin.
- `capillaire` : découpée par l'alpha (Masked), deux faces ; un peu de Subsurface (Two Sided Foliage).
- `cresson` : découpée par l'alpha (Masked), deux faces, à plat sur l'eau.
- `laurier_rose` : découpée par l'alpha (Masked), deux faces ; Two Sided Foliage.
- `pas_mouilles` : alpha progressif : translucide ou Decal, avec une rugosité basse ; peut sécher en fondu.
- `pochoir_source` : peinture au pochoir, découpée par l'alpha ; mieux en Decal.
- `filet_source` : translucide. **Les stries suivent U, alors que l'eau tombe le long de V** : tourner les UV d'un quart de tour dans la matière, puis faire défiler. Laissé ainsi exprès, puisque c'est déjà compensé.
- `voile_mariee` : l'alpha est une transparence : Translucent, ou Masked tramé ; deux faces.
- `voile_noye` : l'alpha est une transparence : Translucent, ou Masked tramé ; deux faces, sans collision, ombre légère.
- `robe_noyee` : tissu trempé : rugosité basse déjà peinte ; cocher Two Sided.
- `peau_noyee` : peau mouillée : Subsurface Profile ; ne se voit qu'à travers le voile.
- `cheveux_noyes` : cheveux trempés : rugosité basse, V le long de la mèche.
- `cheveux_noyes_brins` : découpée par l'alpha (Masked), deux faces ; rugosité basse.
- `eau_repandue` : alpha progressif : translucide ou Decal, ne pas seuiller.
- `orge_noyee` : grain sous l'eau de `eau_silo`.
- `buee_vitre` : alpha progressif : translucide ou Decal, opacité à faire monter en fondu.
- `buee_cuisine` : comme `buee_vitre`, posée une fois ; le texte doit se lire de l'intérieur.
- `buee_miroir` : comme `buee_vitre`, posée une fois.
- `mousse_source` : un peu de Subsurface aide.
- `fond_source` : sous l'eau : la nappe `eau_source_N` passe au-dessus.
- `toison_meche` : découpée par l'alpha (Masked), deux faces : les mèches bouclées du bord et du dessus de la peau de mouton.
- `vase_mare` : dessin unique, posé sur la mare du sous-sol : ne pas répéter.
- `eau_mare` : surface de la mare : à remplacer si possible par une matière d'eau (Single Layer Water), en gardant l'albedo pour l'écume.
- `pochoirs` : encre et peinture au pochoir, découpées par l'alpha (Masked), posées à 1 mm du support ; le relief du support doit se voir au travers, donc mieux en Decal si possible.
- `boue_rive` : bande de boue mouillée au bord des flaques, à 3 mm du sol : translucide ou Decal, alpha progressif ; se raccorde de gauche à droite.
- `coulures_facade` : voile translucide ou Decal : l'alpha est progressif, ne pas le seuiller ; se raccorde de gauche à droite.
- `feuilles_vigne` : découpée par l'alpha (Masked), modèle Two Sided Foliage : un peu de lumière passe au travers.
- `plantes_sauvages` : découpée par l'alpha (Masked), modèle Two Sided Foliage.
- `lierre` : découpée par l'alpha (Masked), deux faces.
- `arbres_loin` : découpée par l'alpha (Masked), modèle Two Sided Foliage : à contre-jour, un peu de lune doit traverser, sinon les arbres sont noirs ; ombre déjà peinte dans le feuillage.
- `griffures` : transparente par l'alpha, posée à 1 mm de la porte ; peut devenir un Decal.
- `toile_bain` : deux faces ; laisse passer la lumière : une ombre peut s'y dessiner.
- `feuilles_olivier` : découpée par l'alpha (Masked), deux faces ; dessous des feuilles argenté ; vent par les sommets ; Specular 0,15, sinon des rameaux entiers brillent en blanc à contre-jour (de même pour les autres feuillages).
- `facade_bleu` : V est la hauteur au-dessus du pied du mur : ne pas décaler, la limite du bleu est peinte à 1,10 m.
- `ecorce_ancienne` : V suit le tronc et les branches.
- `papiers_facade` : planche : plaques, enveloppes, affiche ; la nommer dans les réglages sans compression forte.
- `dentelle` : découpée par l'alpha (Masked), deux faces ; laisse passer un peu de lumière.
- `toile_araignee` : alpha (Translucent ou Masked), deux faces, sans collision.
- `mains_glace` : alpha (Translucent), à faire apparaître en fondu sur la glace.
- `glace_armoire` : miroir : métal 1 et rugosité presque nulle au milieu, tain mort sur les bords ; voir docs/LIEUX.md pour le reflet.
- `eau_flaque` : eau : transparence, reflet, rides légères.
- `drap_lave` : tissu fin : cocher Two Sided ; laisse deviner une lumière placée derrière.
- `robe_fete` : deux faces.
- `amendil` : deux faces.
- `grillage_poule` : découpée par l'alpha (Masked), deux faces.
- `herbes_seches` : découpée par l'alpha (Masked), deux faces ; vent léger possible.
- `plumes_poule` : découpée par l'alpha (Masked), deux faces.
- `empreintes_boue` : empreintes de pieds nus : découpée par l'alpha, posée à 2 mm du sol ; mieux en Decal.
- `raquette` : peau de cactus : un peu de Subsurface aide.
- `four_dome` : dessin unique, déroulé depuis le sommet du four.
- `robe_fleurie` : tissu fin : cocher Two Sided.
- `mur_c` : matière du mur du couloir, déjà faite dans Unreal (bas peint, haut enduit) : à réutiliser telle quelle sur `couloir_mur_d_ouvert`.
- `toison_poil` : découpée par l'alpha de l'albedo (Masked), deux faces : neuf feuilles empilées font l'épaisseur de la toison.
- `paille_brins` : découpée par l'alpha (Masked), deux faces.
- `orge_moisie_bord` : découpée par l'alpha (Masked) : grains épars autour des tas.
- `cheveux_meches` : découpée par l'alpha (Masked), deux faces : mèches du nid.
- `mains_roche` : empreintes au henné : transparente par l'alpha, posée à 1 cm devant la roche ; peut devenir un Decal.
- `linceul` : tissu à une seule épaisseur par endroits : cocher Two Sided.
- `tissage_axxam` : chiffons du nid à une seule épaisseur : cocher Two Sided.
- `jute` : chiffons du nid à une seule épaisseur : cocher Two Sided.
- `roche_taillee` : les UV sont propres, mais une projection sur trois axes (World Aligned Texture) efface les derniers raccords.
- `roche_caverne` : même conseil que `roche_taillee`.
- `sol_caverne` : même conseil que `roche_taillee`.
- `eau_noire` : surface d'eau immobile ; à remplacer si possible par une matière d'eau (Single Layer Water).
- `braise_vive` : à rendre lumineuse : l'albedo sert de couleur d'émission.
- `crane_ancien` : un seul dessin pour tous les crânes, UV de 0 à 1, sans répétition.
- `cire_use` : gagne beaucoup avec Subsurface.

Vraies textures pour les matières unies du couloir. Les fichiers du couloir ne changent pas : il suffit de donner à la matière de gauche les textures de droite.

| Nom dans le `.glb` | Textures à lui donner |
|---|---|
| `noir` | `noir_use` |
| `fil` | `coton_file` |
| `miroir` | `miroir_pique` |
| `verre` | `vitre_sale` |
| `ampoule` | `ampoule_poudree` |
| `ampoule_morte` | `ampoule_poudree` |
| `dorure` | `dorure_usee` |
| `meche` | `meche_brulee` |

`ecran` garde des UV de 0 à 1 : le jeu y affiche la neige.

## Salon

`game/assets/models/salon/` : 71 fichiers, 399 973 triangles. Limites et origines en mètres, axes de Blender, repère de la maison, comme `couloir.glb` : le salon va de x = -5,35 à -1,15, de y = 3,0 à 7,6, plafond à 2,85 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ampoule_salon` | libre | -3.300 5.300 2.418 | -3.33 5.27 2.38 | -3.27 5.33 2.45 | 3600 | — | 0,03 kg | verre | ampoule_poudree |
| `banquette_fenetre` | fixe | 0 0 0 | -5.29 4.01 0.00 | -4.60 6.69 0.19 | 5452 | — | 38 kg | bois plein | bois_blanc, noyer_use, noyer_verni |
| `banquette_fenetre_matelas` | fixe | 0 0 0 | -5.34 4.00 0.19 | -4.59 6.70 0.39 | 8476 | — | 16 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_1` | libre | -5.191 4.387 0.582 | -5.32 4.11 0.38 | -5.06 4.66 0.78 | 3166 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_2` | libre | -5.199 5.652 0.573 | -5.32 5.38 0.38 | -5.07 5.92 0.76 | 3167 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_3` | libre | -5.192 6.333 0.593 | -5.32 6.06 0.39 | -5.06 6.61 0.80 | 3168 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond` | fixe | 0 0 0 | -5.14 6.85 0.00 | -1.56 7.54 0.19 | 7252 | — | 50 kg | bois plein | bois_blanc, noyer_use, noyer_verni |
| `banquette_fond_matelas` | fixe | 0 0 0 | -5.15 6.84 0.19 | -1.55 7.59 0.39 | 10293 | — | 21 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_1` | libre | -4.768 7.444 0.579 | -5.04 7.31 0.38 | -4.50 7.57 0.77 | 3095 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_2` | libre | -4.054 7.436 0.576 | -4.33 7.30 0.38 | -3.78 7.57 0.77 | 3095 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_3` | libre | -3.318 7.446 0.577 | -3.58 7.32 0.38 | -3.05 7.57 0.77 | 3095 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_4` | libre | -2.606 7.436 0.588 | -2.89 7.30 0.38 | -2.33 7.57 0.79 | 3094 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_5` | libre | -1.914 7.445 0.577 | -2.18 7.32 0.39 | -1.65 7.57 0.77 | 3096 | — | 1,6 kg | tissu | cordon, velours_damas |
| `bougie_1` | libre | -2.780 3.271 0.982 | -2.80 3.25 0.93 | -2.76 3.30 1.03 | 5834 | — | 0,05 kg | mou | cire_use, meche_brulee |
| `bougie_2` | libre | -2.699 3.212 0.963 | -2.74 3.17 0.93 | -2.65 3.26 0.99 | 9192 | — | 0,18 kg | métal léger | cire_use, laiton, meche_brulee |
| `buffet` | fixe | 0 0 0 | -3.98 3.02 0.00 | -2.42 3.48 0.93 | 10660 | — | 48 kg | bois creux | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_porte_c` | ouvrant | -2.966 3.457 0.393 | -3.43 3.43 0.09 | -2.96 3.48 0.69 | 5098 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `buffet_porte_d` | ouvrant | -3.904 3.457 0.393 | -3.91 3.43 0.09 | -3.47 3.48 0.69 | 5098 | tourne autour de +z, de 0 à 100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `buffet_porte_g` | ouvrant | -2.496 3.457 0.393 | -2.93 3.43 0.09 | -2.49 3.48 0.69 | 5098 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `buffet_tiroir_c` | ouvrant | -3.200 3.468 0.798 | -3.43 3.09 0.72 | -2.97 3.49 0.88 | 1742 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_tiroir_d` | ouvrant | -3.685 3.468 0.798 | -3.90 3.09 0.72 | -3.47 3.49 0.88 | 1742 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_tiroir_g` | ouvrant | -2.715 3.468 0.798 | -2.93 3.09 0.72 | -2.50 3.49 0.88 | 1742 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `cadre_buffet_1` | libre | -3.654 3.301 1.095 | -3.79 3.23 0.93 | -3.52 3.37 1.26 | 466 | — | 0,6 kg | bois | bois_blanc, laiton, noyer_verni, portrait_soeurs_salon |
| `cadre_buffet_2` | libre | -3.149 3.221 1.129 | -3.31 3.14 0.93 | -2.99 3.30 1.33 | 466 | — | 0,6 kg | bois | bois_blanc, laiton, noyer_verni, portrait_femme_salon |
| `cadre_mur` | libre | -3.200 3.028 1.895 | -3.53 3.00 1.47 | -2.87 3.06 2.32 | 554 | — | 3,2 kg | bois et verre | bois_blanc, fer_rouille, laiton, noyer_verni, portrait_famille_salon |
| `carreau_descelle_miettes` | fixe | 0 0 0 | -4.45 3.37 0.00 | -4.09 3.74 0.01 | 239 | — | — | gravier | platre_casse |
| `carreau_descelle` | libre | -4.350 3.600 -0.009 | -4.55 3.40 -0.02 | -4.15 3.80 0.00 | 26 | — | 6,5 kg | pierre | granito_salon, platre_casse |
| `chaise_salon` | libre | -1.909 3.764 0.462 | -2.22 3.45 0.00 | -1.60 4.08 0.92 | 12180 | — | 3,4 kg | bois | bois_verni, paille |
| `fenetre_salon` | fixe | 0 0 0 | -5.51 4.68 0.92 | -5.33 5.92 2.14 | 1836 | — | — | bois | bois_peint, fer_rouille, granito |
| `volet_salon_d` | ouvrant | -5.500 5.856 1.550 | -5.51 5.29 1.00 | -5.44 5.86 2.10 | 4920 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_peint, fer_rouille |
| `volet_salon_g` | ouvrant | -5.500 4.745 1.550 | -5.51 4.74 1.00 | -5.46 5.30 2.10 | 3020 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_peint, fer_rouille |
| `fil_ampoule_salon` | fixe | 0 0 0 | -3.34 3.72 2.45 | -1.16 5.34 2.85 | 13112 | — | — | porcelaine | bakelite, email_jauni, laiton, noir_use |
| `gravats_salon` | fixe | 0 0 0 | -2.40 4.92 0.00 | -1.38 5.72 0.04 | 1865 | — | 1,5 kg | gravier | platre_casse |
| `horloge` | fixe | 0 0 0 | -4.76 3.00 1.79 | -4.44 3.04 2.11 | 6687 | — | 2,8 kg | bois creux | email_jauni, laiton, noir_use, noyer_verni |
| `horloge_aiguille_heures` | ouvrant | -4.600 3.031 1.950 | -4.61 3.03 1.93 | -4.56 3.03 2.02 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_aiguille_minutes` | ouvrant | -4.600 3.031 1.950 | -4.67 3.03 1.93 | -4.59 3.03 2.04 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_verre` | ouvrant | -4.451 3.039 1.950 | -4.75 3.03 1.80 | -4.45 3.05 2.10 | 3648 | tourne autour de +z, de 0 à -110° | 0,4 kg | verre | laiton, verre_vitre |
| `interrupteur_du_salon` | fixe | 0 0 0 | -1.18 3.68 1.16 | -1.15 3.76 2.84 | 5068 | — | — | porcelaine | email_jauni, fer_rouille, laiton, noir_use |
| `interrupteur_du_salon_levier` | ouvrant | -1.174 3.720 1.200 | -1.19 3.72 1.20 | -1.17 3.72 1.21 | 176 | tourne autour de +y, de 0 à -50° | 0,01 kg | porcelaine | email_jauni |
| `meuble_tele` | fixe | 0 0 0 | -1.79 6.03 0.00 | -1.26 7.07 0.55 | 11192 | — | 24 kg | bois creux | bois_blanc, caoutchouc, laiton, noyer_use, noyer_verni |
| `meuble_tele_porte_d` | ouvrant | -1.772 6.033 0.292 | -1.82 6.03 0.07 | -1.77 6.56 0.52 | 4580 | tourne autour de +z, de 0 à 105° | 2,2 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `meuble_tele_porte_g` | ouvrant | -1.772 7.067 0.292 | -1.82 6.55 0.07 | -1.77 7.07 0.52 | 3260 | tourne autour de +z, de 0 à -105° | 2,2 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `plateau` | libre | -3.400 5.600 0.339 | -3.70 5.30 0.32 | -3.10 5.90 0.35 | 11760 | — | 1,9 kg | cuivre | cuivre_grave, laiton |
| `prise_murale` | fixe | 0 0 0 | -1.17 5.76 0.02 | -1.15 5.84 0.34 | 3068 | — | — | plastique | bois_verni, email_jauni, fer_rouille, laiton, noir_use |
| `television_fil` | fixe | 0 0 0 | -1.59 5.54 0.00 | -1.17 6.34 0.70 | 5540 | — | 0,25 kg | plastique | caoutchouc, email_jauni, laiton, noir_use |
| `rideau_salon_d` | fixe | 0 0 0 | -5.32 5.66 0.80 | -5.20 6.16 2.41 | 17500 | — | 1,4 kg | tissu | laiton, velours_uni |
| `rideau_salon_g` | fixe | 0 0 0 | -5.32 4.42 0.83 | -5.21 4.91 2.41 | 17499 | — | 1,4 kg | tissu | laiton, velours_uni |
| `salon_mur_couloir` | fixe | 0 0 0 | -1.16 3.00 0.00 | -1.12 7.60 2.85 | 6260 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_platre |
| `salon_mur_entree` | fixe | 0 0 0 | -5.35 2.80 0.00 | -1.15 3.01 2.85 | 7427 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_platre |
| `salon_mur_fenetre` | fixe | 0 0 0 | -5.60 3.00 0.00 | -5.34 7.60 2.85 | 7470 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_platre |
| `salon_mur_fond` | fixe | 0 0 0 | -5.35 7.59 0.00 | -1.15 7.80 2.85 | 10847 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_platre |
| `salon_plafond` | fixe | 0 0 0 | -5.35 3.00 2.84 | -1.15 7.60 3.00 | 9963 | — | — | plâtre | brique_creuse, fer_rouille, platre_casse, salon_plafond |
| `salon_sol` | fixe | 0 0 0 | -5.35 3.00 -0.16 | -1.15 7.60 0.00 | 1950 | — | — | carrelage | granito_salon, platre_casse |
| `table_basse` | libre | -3.400 5.600 0.160 | -3.82 5.18 0.01 | -2.98 6.02 0.32 | 12150 | — | 11 kg | bois plein | laiton, noyer_use, noyer_verni, os_vieux |
| `tapis` | fixe | 0 0 0 | -4.35 4.54 0.00 | -2.45 6.61 0.08 | 15440 | — | 6 kg | tissu | coton, tapis_salon |
| `television` | fixe | 0 0 0 | -1.75 6.22 0.55 | -1.32 6.88 1.04 | 27491 | — | 22 kg | bois creux et verre | alu_brosse, caoutchouc, chrome, ecran, fer_rouille, noir_use, plastique_noir, teck |
| `television_napperon` | fixe | 0 0 0 | -1.75 6.38 0.99 | -1.50 6.68 1.04 | 10454 | — | 0,03 kg | tissu | coton |
| `television_antenne` | libre | -1.630 6.520 1.044 | -1.68 6.30 0.87 | -1.41 6.88 1.50 | 5420 | — | 0,35 kg | metal leger | alu, chrome, plastique_noir |
| `television_bouton_canaux` | ouvrant | -1.732 6.806 0.945 | -1.76 6.78 0.92 | -1.73 6.83 0.97 | 1108 | tourne autour de -x, de 0 à 330° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_bouton_lumiere` | ouvrant | -1.732 6.806 0.843 | -1.75 6.79 0.83 | -1.73 6.82 0.86 | 1107 | tourne autour de -x, de 0 à 270° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_bouton_volume` | ouvrant | -1.732 6.806 0.880 | -1.75 6.79 0.87 | -1.73 6.82 0.89 | 1108 | tourne autour de -x, de 0 à 270° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_marche` | ouvrant | -1.732 6.806 0.802 | -1.74 6.79 0.80 | -1.73 6.82 0.81 | 188 | glisse le long de +x, de 0 à 0.4 cm | 0,005 kg | plastique | bakelite_rouge |
| `theiere` | libre | -3.369 5.657 0.391 | -3.48 5.58 0.33 | -3.26 5.73 0.46 | 11677 | — | 0,75 kg | metal creux | argent_grave, argent_use, os_vieux |
| `theiere_couvercle` | ouvrant | -3.415 5.682 0.453 | -3.42 5.62 0.45 | -3.34 5.70 0.51 | 3322 | tourne autour de (-0.52 -0.85 0.00), de 0 à 95° | 0,12 kg | metal leger | argent_use |
| `tringle` | fixe | 0 0 0 | -5.35 4.23 2.36 | -5.24 6.37 2.42 | 4642 | — | 1,6 kg | métal | fer_rouille, laiton |
| `vase` | libre | -3.350 3.290 1.051 | -3.43 3.21 0.93 | -3.27 3.37 1.17 | 8288 | — | 1,1 kg | terre cuite | poterie_kabyle |
| `verre_1` | libre | -3.230 5.672 0.366 | -3.26 5.65 0.33 | -3.20 5.70 0.40 | 3122 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_2` | libre | -3.424 5.784 0.366 | -3.45 5.76 0.33 | -3.40 5.81 0.40 | 3746 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |
| `verre_3` | libre | -3.583 5.626 0.366 | -3.61 5.60 0.33 | -3.56 5.65 0.40 | 3712 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |
| `verre_4` | libre | -3.508 5.453 0.353 | -3.54 5.41 0.33 | -3.48 5.50 0.38 | 3196 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_5` | libre | -3.313 5.437 0.366 | -3.34 5.41 0.33 | -3.29 5.46 0.40 | 3720 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |

Notes :

- `ampoule_salon` : grillée ; se dévisse, peut se briser.
- `banquette_fenetre` : bati de bois sous le matelas.
- `banquette_fenetre_matelas` : matelas de laine ; lourd, ne bouge pas.
- `banquette_fenetre_coussin_1` : coussin de laine.
- `banquette_fenetre_coussin_2` : coussin de laine.
- `banquette_fenetre_coussin_3` : coussin de laine.
- `banquette_fond` : bati de bois sous le matelas.
- `banquette_fond_matelas` : matelas de laine ; lourd, ne bouge pas.
- `banquette_fond_coussin_1` : coussin de laine.
- `banquette_fond_coussin_2` : coussin de laine.
- `banquette_fond_coussin_3` : coussin de laine.
- `banquette_fond_coussin_4` : coussin de laine.
- `banquette_fond_coussin_5` : coussin de laine.
- `bougie_1` : collée dans sa cire ; flamme en (-2.775, 3.268, 1.035).
- `bougie_2` : bougeoir de laiton ; flamme au bout de la mèche.
- `buffet` : trois placards avec étagère, trois tiroirs : tout est vide, de quoi cacher des objets.
- `buffet_porte_c` : porte à serrure.
- `buffet_porte_d` : porte à serrure.
- `buffet_porte_g` : porte à serrure.
- `buffet_tiroir_c` : tiroir.
- `buffet_tiroir_d` : tiroir.
- `buffet_tiroir_g` : tiroir.
- `cadre_buffet_1` : portrait posé, avec son pied.
- `cadre_buffet_2` : portrait posé, avec son pied.
- `cadre_mur` : accroché à un clou ; peut tomber.
- `carreau_descelle_miettes` : mortier émietté autour du carreau : indice visuel.
- `carreau_descelle` : se soulève : cavité dessous, pour cacher un objet.
- `chaise_salon` : chaise de paille.
- `fenetre_salon` : dormant et appui.
- `volet_salon_d` : s'ouvre vers dehors ; lames manquantes d'origine.
- `volet_salon_g` : s'ouvre vers dehors ; lames manquantes d'origine.
- `gravats_salon` : crisse sous les pas ; posé à plat, sans gêner la marche.
- `horloge` : arrêtée à 11 h 06.
- `horloge_aiguille_heures` : tourne dans le sens des aiguilles autour de l'axe.
- `horloge_aiguille_minutes` : un tour par heure.
- `horloge_verre` : lunette de laiton vitrée, charnière à gauche.
- `interrupteur_du_salon_levier` : bascule ; l'ampoule est grillée.
- `meuble_tele` : interieur vide, une etagere : de quoi cacher un objet.
- `meuble_tele_porte_d` : porte a serrure, la derniere fermee.
- `meuble_tele_porte_g` : s'ouvre apres celle de droite.
- `plateau` : plateau de cuivre gravé.
- `prise_murale` : prise vide, a 30 cm du sol.
- `television_fil` : debranchee : la fiche est par terre, broches vers la porte.
- `rideau_salon_d` : deux anneaux défaits, le coin pend.
- `rideau_salon_g` : peut recevoir une simulation de tissu : tenu par le haut.
- `salon_mur_couloir` : passage vers le couloir ; l'encadrement est dans les objets du couloir.
- `salon_mur_fenetre` : ouverture de la fenêtre comprise.
- `salon_mur_fond` : grande brèche dans le plâtre, briques visibles.
- `salon_plafond` : trou au-dessus du passage, ferraille visible.
- `salon_sol` : cavité de 35 x 35 x 12 cm sous le carreau descellé, en (-4.35, 3.60).
- `table_basse` : posée sur le tapis ; incrustations d'os.
- `tapis` : tapis de laine ; un coin s'est enroulé.
- `television` : posee sur son meuble ; l'ecran garde la matiere `ecran`, UV de 0 a 1.
- `television_napperon` : coton au crochet, pose sur la television.
- `television_antenne` : antenne interieure, posee sur le napperon.
- `television_bouton_canaux` : se tourne ; 12 crans de 30 degres.
- `television_bouton_lumiere` : se tourne.
- `television_bouton_volume` : se tourne.
- `television_marche` : bouton marche-arret : s'enfonce de 4 mm.
- `theiere` : vide ; le couvercle s'ouvre.
- `theiere_couvercle` : charnière côté anse.
- `vase` : creux ; peut se briser.
- `verre_1` : vide.
- `verre_2` : reste de thé séché.
- `verre_3` : reste de thé séché.
- `verre_4` : renversé.
- `verre_5` : reste de thé séché.

## Axxam

`game/assets/models/axxam/` : 73 fichiers, 399 631 triangles (sans les pièces de rechange : 16265). Limites et origines en mètres, axes de Blender, repère de la maison : x de -4,3 à 3,2, y de 11,6 à 18,5, sol à z = -0,16.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ail_1` | libre | 0.899 13.350 2.841 | 0.85 13.23 2.36 | 0.95 13.47 3.32 | 3957 | — | 0,9 kg | végétal | ail_tresse, corde_alfa |
| `ail_2` | libre | 2.400 13.350 2.901 | 2.35 13.23 2.48 | 2.45 13.47 3.32 | 3129 | — | 0,8 kg | végétal | ail_tresse, corde_alfa |
| `piments_1` | libre | 1.149 13.350 2.823 | 1.11 13.23 2.32 | 1.19 13.47 3.32 | 2610 | — | 0,3 kg | végétal | corde_alfa, piment_sec |
| `piments_2` | libre | -0.601 13.350 2.869 | -0.64 13.23 2.42 | -0.56 13.47 3.32 | 2300 | — | 0,3 kg | végétal | corde_alfa, piment_sec |
| `akufi_1` | fixe | 0 0 0 | -2.60 17.43 0.63 | -1.94 18.08 1.76 | 10900 | — | 140 kg | terre | argile_ikufan, ikufan_releves |
| `akufi_1_bonde` | libre | -1.996 17.763 0.757 | -2.05 17.73 0.72 | -1.94 17.79 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_1_couvercle` | libre | -2.264 17.744 1.775 | -2.47 17.53 1.75 | -2.06 17.96 1.80 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_2` | fixe | 0 0 0 | -2.61 16.60 0.63 | -1.92 17.30 1.85 | 10900 | — | 140 kg | terre | argile_ikufan, ikufan_releves |
| `akufi_2_bonde` | libre | -1.979 16.939 0.768 | -2.03 16.91 0.74 | -1.93 16.97 0.80 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_2_couvercle` | libre | -2.264 16.948 1.870 | -2.49 16.72 1.85 | -2.04 17.17 1.89 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_3` | fixe | 0 0 0 | -2.58 13.69 0.63 | -1.96 14.31 1.76 | 10900 | — | 140 kg | terre | argile_ikufan, ikufan_releves |
| `akufi_3_bonde` | libre | -2.004 14.008 0.757 | -2.06 13.98 0.72 | -1.95 14.04 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_4` | fixe | 0 0 0 | -2.56 13.01 0.63 | -1.97 13.60 1.56 | 10900 | — | 140 kg | terre | argile_ikufan, ikufan_releves |
| `akufi_4_bonde` | libre | -2.022 13.288 0.734 | -2.07 13.26 0.70 | -1.97 13.32 0.77 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_4_couvercle` | libre | -2.265 13.295 1.580 | -2.45 13.10 1.56 | -2.08 13.49 1.60 | 1100 | — | 1,6 kg | bois | cedre |
| `axxam_banquette` | fixe | 0 0 0 | 2.58 15.36 -0.21 | 3.22 18.21 0.27 | 6500 | — | — | terre | argile_ikufan |
| `axxam_charpente` | fixe | 0 0 0 | -4.51 11.48 2.40 | 3.41 18.62 4.22 | 7396 | — | — | bois | bois_fume |
| `axxam_mur_fond` | fixe | 0 0 0 | -4.32 18.49 -0.74 | 3.20 18.95 2.63 | 16316 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, moellons |
| `axxam_mur_porte` | fixe | 0 0 0 | -4.31 11.54 -0.74 | 3.20 11.61 2.63 | 15258 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, moellons |
| `axxam_muret` | fixe | 0 0 0 | -2.47 13.09 -0.72 | -2.06 18.51 0.65 | 9974 | — | — | terre | axxam_mur, bois_fume, moellons |
| `axxam_pignon` | fixe | 0 0 0 | 3.14 11.60 -0.22 | 3.70 18.50 4.28 | 11841 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, bois_fume, moellons |
| `axxam_pignon_etable` | fixe | 0 0 0 | -4.80 11.60 -0.72 | -4.26 18.50 4.23 | 12511 | — | — | pierre | moellons |
| `axxam_sol` | fixe | 0 0 0 | -2.11 11.05 -0.26 | 3.23 18.53 -0.12 | 11000 | — | — | terre | axxam_sol |
| `axxam_sol_etable` | fixe | 0 0 0 | -4.33 11.57 -0.73 | -2.06 18.53 -0.64 | 14499 | — | — | pierre | pave_etable |
| `axxam_soupente` | fixe | 0 0 0 | -4.40 11.63 1.95 | -1.88 18.47 2.10 | 5800 | — | — | bois | bois_fume |
| `axxam_toit_arriere` | fixe | 0 0 0 | -4.58 15.05 2.44 | 3.50 18.70 4.47 | 8140 | — | — | roseaux | roseaux_fumes, terre_cuite |
| `axxam_toit_avant` | fixe | 0 0 0 | -4.58 11.40 2.44 | 3.50 15.05 4.47 | 7218 | — | — | roseaux | roseaux_fumes, terre_cuite |
| `bol_1` | libre | 2.850 16.750 0.319 | 2.69 16.59 0.27 | 3.01 16.91 0.37 | 2160 | — | 0,9 kg | terre cuite | poterie_kabyle |
| `bol_2` | libre | 2.853 16.746 0.356 | 2.71 16.61 0.31 | 2.99 16.89 0.40 | 2160 | — | 0,7 kg | terre cuite | poterie_kabyle |
| `bol_3` | libre | 1.850 14.351 -0.118 | 1.74 14.24 -0.15 | 1.96 14.46 -0.08 | 2160 | — | 0,5 kg | terre cuite | terre_cuite |
| `bougie_axxam_1` | libre | 2.720 16.097 0.330 | 2.69 16.07 0.27 | 2.75 16.12 0.39 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_axxam_2` | libre | 2.773 16.023 0.305 | 2.75 16.00 0.27 | 2.80 16.05 0.34 | 5834 | — | 0,04 kg | cire | cire_use, meche_brulee |
| `coffre` | fixe | 0 0 0 | 2.52 14.18 -0.15 | 2.98 15.32 0.49 | 12102 | — | 34 kg | bois | cedre, coffre_sculpte, fer_rouille, noir_use |
| `coffre_couvercle` | ouvrant | 3.000 14.750 0.509 | 2.48 14.13 0.48 | 3.01 15.37 0.53 | 1396 | tourne autour de -y, de 0 à -100° | 9 kg | bois | cedre, fer_rouille |
| `echelle_axxam` | libre | -1.772 12.350 1.147 | -2.02 12.09 -0.16 | -1.52 12.61 2.45 | 5048 | — | 9 kg | bois | bois_fume, corde_alfa |
| `echeveaux` | fixe | 0 0 0 | -0.97 17.27 1.77 | 1.03 17.43 2.21 | 4116 | — | — | tissu | laine_filee, laine_rouge |
| `metier` | fixe | 0 0 0 | -1.39 17.21 -0.19 | 1.39 17.43 2.40 | 6280 | — | — | bois | bois_fume, corde_alfa, tissage_axxam |
| `metier_tissage` | fixe | 0 0 0 | -1.05 17.22 0.08 | 1.05 17.36 2.05 | 7101 | — | — | tissu | corde_alfa, laine_filee, laine_rouge, tissage_axxam |
| `foyer` | fixe | 0 0 0 | 0.83 14.29 -0.31 | 1.69 15.12 -0.03 | 8437 | — | — | terre | argile_ikufan, cendre_fine, charbon_bois |
| `foyer_braises` | fixe | 0 0 0 | 0.95 14.42 -0.25 | 1.47 14.93 -0.16 | 3395 | — | — | gravier | braise_vive, charbon_bois |
| `foyer_buches` | fixe | 0 0 0 | 0.78 14.27 -0.18 | 1.72 15.19 -0.07 | 1060 | — | — | bois | bois_fume, charbon_bois |
| `grain_repandu` | fixe | 0 0 0 | -1.01 15.26 -0.17 | -0.38 15.77 -0.11 | 8866 | — | — | gravier | grain_orge |
| `jarre_9` | libre | -0.926 15.572 -0.027 | -1.12 15.44 -0.16 | -0.73 15.70 0.11 | 4250 | — | 2,4 kg | terre cuite | poterie_kabyle |
| `gravats_axxam` | fixe | 0 0 0 | -1.88 11.64 -0.19 | 3.18 18.49 -0.10 | 4000 | — | — | gravier | argile_ikufan, pierre_meule |
| `jarre_1` | libre | -2.501 12.498 2.341 | -2.67 12.33 2.09 | -2.33 12.67 2.59 | 3856 | — | 3,2 kg | terre cuite | poterie_kabyle |
| `jarre_2` | libre | -2.448 15.900 2.391 | -2.62 15.73 2.10 | -2.28 16.07 2.69 | 4610 | — | 5 kg | terre cuite | poterie_jarre |
| `jarre_3` | libre | -2.620 16.398 2.288 | -2.78 16.26 2.09 | -2.46 16.54 2.48 | 4032 | — | 3,6 kg | terre cuite | terre_cuite |
| `jarre_4` | libre | 2.867 17.801 0.501 | 2.70 17.64 0.27 | 3.04 17.96 0.73 | 4250 | — | 2,8 kg | terre cuite | poterie_kabyle |
| `jarre_5` | libre | 2.852 17.250 0.549 | 2.69 17.06 0.27 | 3.02 17.44 0.83 | 5080 | — | 4,6 kg | terre cuite | poterie_jarre |
| `jarre_6` | libre | 2.901 15.750 0.442 | 2.77 15.61 0.27 | 3.03 15.89 0.62 | 4444 | — | 2,9 kg | terre cuite | terre_cuite |
| `jarre_7` | libre | 2.753 12.324 0.177 | 2.56 12.13 -0.17 | 2.95 12.52 0.52 | 5080 | — | 7,5 kg | terre cuite | poterie_jarre |
| `jarre_8` | libre | 2.331 12.050 0.112 | 2.13 11.83 -0.16 | 2.53 12.27 0.38 | 4444 | — | 6,8 kg | terre cuite | poterie_jarre |
| `lampe_huile_1` | libre | 2.769 16.350 0.375 | 2.66 16.24 0.27 | 2.88 16.46 0.48 | 3840 | — | 0,8 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lampe_huile_2` | libre | 0.611 14.756 -0.100 | 0.55 14.69 -0.17 | 0.68 14.82 -0.03 | 3728 | — | 0,35 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `marche_etable` | fixe | 0 0 0 | -2.56 11.58 -0.69 | -1.74 13.16 -0.14 | 6960 | — | — | pierre | argile_ikufan, pierre_marche |
| `marmite` | libre | 1.351 15.360 -0.064 | 1.22 15.22 -0.16 | 1.49 15.50 0.03 | 2788 | — | 2,6 kg | terre cuite | charbon_bois |
| `marmite_couvercle` | libre | 1.350 15.359 0.056 | 1.25 15.26 0.02 | 1.45 15.46 0.09 | 1266 | — | 0,6 kg | terre cuite | terre_cuite |
| `meule_dormante` | fixe | 0 0 0 | 2.18 13.34 -0.18 | 2.72 13.86 0.00 | 3156 | — | 28 kg | pierre | fer_rouille, pierre_meule |
| `meule_farine` | fixe | 0 0 0 | 2.11 13.27 -0.18 | 2.79 13.94 -0.13 | 2600 | — | — | terre | farine |
| `meule_tournante` | ouvrant | 2.450 13.600 -0.074 | 2.22 13.38 -0.08 | 2.68 13.83 0.16 | 4024 | tourne autour de +z, de 0 à 360° | 22 kg | pierre | cedre, fer_rouille, pierre_meule |
| `paille_ecartee` | rechange | 0 0 0 | -4.28 16.20 -0.70 | -2.48 18.48 -0.29 | 16265 | — | 12 kg | paille | paille, paille_brins, paille_litiere |
| `paille_etable` | fixe | 0 0 0 | -4.28 16.31 -0.70 | -2.57 18.47 -0.23 | 14939 | — | 12 kg | paille | paille, paille_brins, paille_litiere |
| `peigne_tisser` | libre | 0.753 16.877 -0.153 | 0.64 16.80 -0.16 | 0.87 16.95 -0.15 | 396 | — | 0,45 kg | métal | fer_rouille |
| `pelote_1` | libre | 0.573 16.897 -0.132 | 0.41 16.85 -0.18 | 0.73 16.95 -0.09 | 1664 | — | 0,12 kg | tissu | laine_rouge |
| `pelote_2` | libre | 0.456 16.733 -0.143 | 0.30 16.69 -0.18 | 0.61 16.78 -0.10 | 1664 | — | 0,12 kg | tissu | laine_filee |
| `plat_bois` | libre | 0.451 14.098 -0.117 | 0.18 13.83 -0.17 | 0.72 14.37 -0.06 | 2966 | — | 1,9 kg | bois | cedre, fer_rouille, noir_use |
| `poteau_etable` | fixe | 0 0 0 | -2.30 14.71 -0.72 | -1.80 15.40 3.99 | 5708 | — | — | bois | bois_fume, pierre_meule |
| `poteau_foyer` | fixe | 0 0 0 | 1.65 14.70 -0.22 | 2.16 15.39 3.99 | 5708 | — | — | bois | bois_fume, pierre_meule |
| `sac_laine_1` | libre | -2.686 13.420 2.277 | -3.02 13.17 2.10 | -2.35 13.67 2.45 | 3026 | — | 9 kg | tissu | corde_alfa, jute |
| `sac_laine_2` | libre | -2.809 14.099 2.253 | -3.01 13.79 2.11 | -2.61 14.41 2.40 | 3026 | — | 7 kg | tissu | corde_alfa, jute |
| `toison` | libre | 0.150 13.299 -0.150 | -0.59 12.88 -0.18 | 0.89 13.71 -0.12 | 17010 | — | 2,2 kg | tissu | toison_meche, toison_poil |
| `trappe_cadre` | fixe | 0 0 0 | -3.96 16.79 -0.76 | -2.94 17.81 -0.61 | 3580 | — | — | bois | bois_fume, fer_rouille |
| `trappe` | ouvrant | -3.450 17.698 -0.621 | -3.85 16.90 -0.71 | -3.06 17.71 -0.61 | 3646 | tourne autour de +x, de 0 à -102° | 24 kg | bois | bois_fume, fer_rouille |

Notes :

- `ail_1` : pend à la panne ; se décroche.
- `akufi_1` : creux, vide : on peut y cacher un objet.
- `akufi_1_bonde` : bonde du trou de vidange : tirée, le grain coule.
- `akufi_1_couvercle` : se soulève de 7 cm puis glisse de côté.
- `akufi_2` : creux, vide : on peut y cacher un objet.
- `akufi_2_bonde` : bonde du trou de vidange : tirée, le grain coule.
- `akufi_2_couvercle` : se soulève de 7 cm puis glisse de côté.
- `akufi_3` : creux, vide : on peut y cacher un objet ; ouvert, son couvercle a disparu.
- `akufi_3_bonde` : bonde du trou de vidange : tirée, le grain coule.
- `akufi_4` : creux, vide : on peut y cacher un objet.
- `akufi_4_bonde` : bonde du trou de vidange : tirée, le grain coule.
- `akufi_4_couvercle` : se soulève de 7 cm puis glisse de côté.
- `axxam_banquette` : deux niches ouvertes sous l'assise, 40 cm de profondeur : cachettes.
- `axxam_mur_fond` : chaux peinte côté maison, pierres nues derrière l'étable.
- `axxam_mur_porte` : ouverture de la porte ancienne ; l'encadrement est dans les objets du couloir.
- `axxam_muret` : trois mangeoires : on voit l'étable au travers.
- `axxam_pignon` : fente d'aération : le rayon de lune entre par là.
- `axxam_pignon_etable` : pierres sèches.
- `axxam_sol` : creux du foyer compris.
- `axxam_sol_etable` : rigole au milieu ; trou de 0.89 m pour la trappe du sous-sol, centre (-3.45, 17.30).
- `axxam_soupente` : grenier au-dessus de l'étable ; porte un adulte accroupi.
- `axxam_toit_avant` : roseaux tombés : on voit le dessous des tuiles.
- `bol_1` : creuse ; peut se briser.
- `bol_2` : creuse ; peut se briser.
- `bol_3` : creuse ; peut se briser.
- `coffre` : vide, vrai fond, petite case à gauche : cachette.
- `coffre_couvercle` : grince.
- `echelle_axxam` : appuyée à la soupente : se grimpe, peut se déplacer.
- `echeveaux` : peuvent balancer.
- `metier` : bâti seul ; l'ouvrage est dans metier_tissage.
- `metier_tissage` : fils cassés, travail interrompu ; quatre fils peuvent vibrer.
- `foyer` : trois supports d'argile (inyen) pour la marmite.
- `foyer_braises` : matière lumineuse : braise_vive, à faire palpiter.
- `grain_repandu` : orge répandue : crisse sous les pas.
- `jarre_9` : creuse ; peut se briser.
- `gravats_axxam` : crisse sous les pas ; rien sur le passage.
- `jarre_1` : creuse ; peut se briser.
- `jarre_2` : creuse ; peut se briser.
- `jarre_3` : creuse ; peut se briser.
- `jarre_4` : creuse ; peut se briser.
- `jarre_5` : creuse ; peut se briser.
- `jarre_6` : creuse ; peut se briser.
- `jarre_7` : creuse ; peut se briser.
- `jarre_8` : creuse ; peut se briser.
- `lampe_huile_1` : trois becs ; flammes au bout des mèches.
- `lampe_huile_2` : un seul bec, éteinte : le joueur peut la prendre et l'allumer au foyer.
- `marche_etable` : deux marches de 25 cm entre la maison et l'étable.
- `marmite` : creuse ; peut se briser.
- `marmite_couvercle` : creuse ; peut se briser.
- `meule_farine` : farine tombée.
- `meule_tournante` : se tourne à la main par la poignée ; tours illimités.
- `paille_ecartee` : la même paille, écartée : cachée au début, prend la place de paille_etable quand le joueur dégage la trappe.
- `paille_etable` : cache entièrement la trappe du sous-sol ; à remplacer par paille_ecartee une fois poussée.
- `peigne_tisser` : peigne de fer : tasse la trame ; objet à prendre.
- `plat_bois` : plat à rouler le couscous.
- `poteau_etable` : engagé dans le muret.
- `sac_laine_1` : laine brute : étouffe les pas.
- `toison` : peau de mouton : on peut la soulever.
- `trappe_cadre` : scellé dans le pavé, au-dessus de l'escalier du sous-sol.
- `trappe` : se lève par l'anneau et retombe contre le mur du fond ; cachée sous la paille.

## Cuisine

`game/assets/models/cuisine/` : 180 fichiers, 399 915 triangles (sans les pièces de rechange : 1806). Limites et origines en mètres, axes de Blender, repère de la maison, à droite du couloir : x de 1,26 à 4,56, y de 0 à 3,60, sol à z = 0, plafond à 2,85 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `allumettes` | libre | 3.925 3.095 0.868 | 3.89 3.07 0.86 | 3.96 3.12 0.87 | 16 | — | 0,02 kg | carton | boites_fer, carton |
| `allumettes_tiroir` | ouvrant | 3.925 3.095 0.868 | 3.89 3.07 0.86 | 3.96 3.12 0.87 | 1696 | glisse le long de (0.91 0.41 0.00), de 0 à 3.4 cm | 0,01 kg | carton | bois_blanc, carton, plastique_rouge |
| `assiette_egouttoir_1` | libre | 3.977 3.334 0.994 | 3.95 3.22 0.88 | 4.00 3.45 1.11 | 1232 | — | 0,4 kg | porcelaine | email_bleu, porcelaine |
| `assiette_egouttoir_2` | libre | 4.020 3.334 0.994 | 4.00 3.22 0.88 | 4.04 3.45 1.11 | 1232 | — | 0,4 kg | porcelaine | email_bleu, porcelaine |
| `assiette_egouttoir_3` | libre | 4.062 3.334 0.994 | 4.04 3.22 0.88 | 4.09 3.45 1.11 | 1232 | — | 0,4 kg | porcelaine | email_bleu, porcelaine |
| `assiette_egouttoir_4` | libre | 4.105 3.334 0.994 | 4.08 3.22 0.88 | 4.13 3.45 1.11 | 1232 | — | 0,4 kg | porcelaine | email_bleu, porcelaine |
| `egouttoir` | libre | 4.110 3.330 0.902 | 3.91 3.19 0.86 | 4.31 3.47 0.94 | 2006 | — | 0,5 kg | fil d'acier | caoutchouc, chrome |
| `gobelet_egouttoir` | libre | 4.218 3.300 0.921 | 4.18 3.26 0.88 | 4.26 3.34 0.96 | 1408 | — | 0,16 kg | verre | verre_the |
| `assiette_frigo` | libre | 4.180 0.283 0.738 | 4.09 0.19 0.73 | 4.27 0.38 0.75 | 1402 | — | 0,3 kg | porcelaine | email_bleu, porcelaine |
| `bocal_olives` | libre | 4.100 0.485 0.724 | 4.05 0.44 0.67 | 4.15 0.53 0.78 | 2776 | — | 0,5 kg | verre | alu_cuisine, olive_noire, verre_vitre |
| `bol_frigo` | libre | 4.180 0.285 0.695 | 4.10 0.21 0.66 | 4.26 0.36 0.73 | 1592 | — | 0,4 kg | tôle émaillée | email_vert |
| `bouteille_eau` | libre | 4.226 0.358 0.516 | 4.18 0.21 0.47 | 4.27 0.51 0.56 | 2698 | — | 0,9 kg | verre | carton, verre_vert |
| `citrons` | libre | 4.103 0.270 0.890 | 4.04 0.21 0.86 | 4.17 0.33 0.92 | 1114 | — | 0,25 kg | fruit | citron |
| `oeufs` | ouvrant | 3.978 0.091 0.700 | 3.91 0.34 0.76 | 3.97 0.51 0.81 | 1168 | tourne autour de +z, de 0 à 92° | 0,15 kg | œuf | oeuf |
| `pot_smen` | libre | 4.160 0.465 0.906 | 4.09 0.39 0.86 | 4.23 0.54 0.95 | 1744 | — | 0,9 kg | terre cuite | smen, terre_cuite |
| `assiette_table` | libre | 2.765 1.420 0.775 | 2.65 1.30 0.76 | 2.88 1.54 0.79 | 1584 | — | 0,45 kg | porcelaine | email_bleu, porcelaine |
| `carafe` | libre | 3.000 1.495 0.865 | 2.94 1.44 0.76 | 3.06 1.55 0.97 | 3514 | — | 0,7 kg | verre | verre_the, verre_vitre |
| `cuillere_table` | libre | 2.775 1.281 0.762 | 2.68 1.26 0.76 | 2.87 1.30 0.77 | 416 | — | 0,04 kg | métal | alu_brosse |
| `fourchette_table` | libre | 2.767 1.566 0.762 | 2.67 1.55 0.76 | 2.86 1.58 0.77 | 556 | — | 0,04 kg | métal | alu_brosse |
| `gobelet_table` | libre | 2.930 1.315 0.800 | 2.89 1.28 0.76 | 2.97 1.35 0.84 | 1408 | — | 0,16 kg | verre | verre_the |
| `attrape_mouches` | fixe | 0 0 0 | 2.33 2.53 2.10 | 2.37 2.57 2.85 | 2800 | — | — | papier | carton, cire_use, coton_file, fer_rouille, noir_use |
| `balai` | libre | 1.391 3.438 0.691 | 1.25 3.30 0.00 | 1.54 3.57 1.38 | 3464 | — | 0,7 kg | bois | bois_blanc, paille |
| `bassine` | libre | 2.770 3.330 0.920 | 2.58 3.14 0.86 | 2.96 3.52 0.98 | 2808 | — | 0,4 kg | plastique | plastique_rouge |
| `cafetiere` | libre | 2.764 3.355 0.958 | 2.67 3.26 0.87 | 2.86 3.45 1.05 | 2810 | — | 0,5 kg | tôle émaillée | email_vert |
| `fenetre_cuisine` | fixe | 0 0 0 | 2.95 3.57 1.16 | 3.95 3.87 2.18 | 9714 | — | — | bois | bois_creme, fer_rouille, granito_coule |
| `battant_cuisine_d` | ouvrant | 3.904 3.740 1.688 | 3.45 3.73 1.24 | 3.91 3.77 2.13 | 1391 | tourne autour de +z, de 0 à 92° | 4 kg | bois | bois_creme, carton, fer_rouille, verre_vitre |
| `battant_cuisine_g` | ouvrant | 2.997 3.740 1.688 | 2.99 3.69 1.24 | 3.48 3.77 2.13 | 1391 | tourne autour de +z, de 0 à -92° | 4 kg | bois | bois_creme, fer_rouille, verre_vitre |
| `oignons` | fixe | 0 0 0 | 4.21 1.52 0.01 | 4.48 1.86 0.23 | 4283 | — | 2 kg | légumes | oignon, pousse_verte |
| `sac_semoule` | fixe | 0 0 0 | 4.11 0.81 0.00 | 4.51 1.21 0.52 | 5938 | — | 18 kg | sac de grain | jute, pochoirs, semoule_grain |
| `bidon_huile` | libre | 4.420 1.345 0.164 | 4.35 1.26 0.00 | 4.49 1.43 0.33 | 341 | — | 3,2 kg | fer-blanc plein | boites_fer, zinc_galva |
| `bidon_huile_bouchon` | libre | 4.448 1.309 0.309 | 4.43 1.29 0.30 | 4.47 1.33 0.32 | 286 | — | 0,01 kg | plastique | bakelite_rouge |
| `cageot` | libre | 4.360 1.690 0.100 | 4.21 1.48 0.00 | 4.51 1.90 0.20 | 1404 | — | 0,8 kg | bois léger | bois_blanc, fer_rouille |
| `mesure_semoule` | libre | 4.238 1.075 0.383 | 4.18 1.02 0.32 | 4.29 1.13 0.45 | 860 | — | 0,12 kg | tôle | zinc_galva |
| `boite_cafe` | libre | 4.460 1.755 1.434 | 4.41 1.70 1.36 | 4.51 1.81 1.51 | 1780 | — | 0,2 kg | fer-blanc | boites_fer |
| `boite_cafe_couvercle` | libre | 4.460 1.755 1.499 | 4.40 1.70 1.49 | 4.52 1.81 1.51 | 1073 | — | 0,05 kg | fer-blanc | boites_fer |
| `boite_sucre` | libre | 4.448 1.905 1.446 | 4.38 1.84 1.36 | 4.51 1.97 1.53 | 1840 | — | 0,2 kg | fer-blanc | boites_fer |
| `boite_sucre_couvercle` | libre | 4.448 1.905 1.523 | 4.38 1.84 1.51 | 4.51 1.97 1.53 | 1160 | — | 0,05 kg | fer-blanc | boites_fer |
| `boite_the` | libre | 4.442 1.628 1.422 | 4.40 1.58 1.36 | 4.49 1.67 1.48 | 1720 | — | 0,2 kg | fer-blanc | boites_fer |
| `boite_the_couvercle` | libre | 4.442 1.628 1.475 | 4.40 1.58 1.46 | 4.49 1.67 1.49 | 986 | — | 0,05 kg | fer-blanc | boites_fer |
| `paquet_sel` | libre | 4.455 1.505 1.424 | 4.41 1.45 1.36 | 4.50 1.56 1.49 | 116 | — | 0,6 kg | carton | boites_fer, carton |
| `sachet_levure` | libre | 4.480 1.431 1.399 | 4.47 1.40 1.36 | 4.49 1.46 1.44 | 144 | — | 0,02 kg | papier | boites_fer |
| `bouilloire` | libre | 4.134 2.592 0.930 | 4.04 2.48 0.87 | 4.23 2.70 0.99 | 4972 | — | 0,7 kg | tôle émaillée | acier_bleui, email_bleu, noir_use |
| `bouilloire_anse` | ouvrant | 4.134 2.577 0.984 | 4.09 2.50 0.98 | 4.22 2.64 1.05 | 454 | tourne autour de (0.60 0.80 0.00), de 0 à -54° | 0,05 kg | métal | acier_bleui, teck |
| `bouilloire_couvercle` | libre | 4.134 2.577 0.997 | 4.09 2.53 0.98 | 4.18 2.62 1.01 | 1396 | — | 0,08 kg | tôle émaillée | bakelite, email_bleu |
| `detendeur_gaz` | fixe | 0 0 0 | 2.81 2.51 0.28 | 4.57 3.57 0.62 | 1984 | — | — | métal | alu_cuisine, chrome, laiton, tuyau_orange |
| `bouteille_gaz` | libre | 2.845 3.330 0.000 | 2.69 3.18 0.00 | 3.00 3.48 0.60 | 5334 | — | 14 kg | métal creux | laiton, pochoirs, tole_gaz |
| `bouteille_gaz_robinet` | ouvrant | 2.845 3.330 0.546 | 2.82 3.31 0.54 | 2.87 3.35 0.55 | 700 | tourne autour de +z, de 0 à 300° | 0,05 kg | plastique | bakelite |
| `buee_cuisine_d` | rechange | 0 0 0 | 3.49 3.76 1.29 | 3.86 3.76 1.78 | 2 | — | — |  | buee_vitre |
| `buee_cuisine_g` | rechange | 0 0 0 | 3.04 3.76 1.29 | 3.41 3.76 2.09 | 4 | — | — |  | buee_cuisine, buee_vitre |
| `buffet_cuisine` | fixe | 0 0 0 | 1.69 0.01 0.00 | 3.01 0.44 1.86 | 1616 | — | 44 kg | bois creux | alu_brosse, bois_blanc, formica_creme, noyer_verni |
| `buffet_cuisine_porte_d` | ouvrant | 1.708 0.414 0.390 | 1.71 0.40 0.11 | 2.35 0.45 0.67 | 356 | tourne autour de +z, de 0 à 95° | 2,8 kg | bois | alu_brosse, formica_jaune |
| `buffet_cuisine_porte_g` | ouvrant | 2.993 0.414 0.390 | 2.35 0.40 0.11 | 2.99 0.45 0.67 | 356 | tourne autour de +z, de 0 à -95° | 2,8 kg | bois | alu_brosse, formica_jaune |
| `buffet_cuisine_tiroir_d` | ouvrant | 2.027 0.436 0.764 | 1.71 0.05 0.68 | 2.35 0.45 0.85 | 360 | glisse le long de +y, de 0 à 28 cm | 1,6 kg | bois | alu_brosse, bois_blanc, formica_creme |
| `buffet_cuisine_tiroir_g` | ouvrant | 2.672 0.436 0.764 | 2.35 0.05 0.68 | 2.99 0.45 0.85 | 448 | glisse le long de +y, de 0 à 28 cm | 1,6 kg | bois | alu_brosse, bois_blanc, formica_creme |
| `buffet_cuisine_vitre_d` | ouvrant | 2.045 0.274 1.530 | 1.72 0.27 1.24 | 2.37 0.28 1.84 | 265 | glisse le long de +x, de 0 à 56 cm | 1,4 kg | verre | alu_brosse, verre_vitre |
| `buffet_cuisine_vitre_g` | ouvrant | 2.655 0.284 1.530 | 2.33 0.28 1.24 | 2.98 0.29 1.84 | 265 | glisse le long de -x, de 0 à 56 cm | 1,4 kg | verre | alu_brosse, verre_vitre |
| `calendrier` | libre | 1.265 2.830 1.747 | 1.26 2.69 1.53 | 1.27 2.97 1.96 | 940 | — | 0,15 kg | papier | alu_brosse, calendrier_1989, carton, coton_file, fer_rouille |
| `carreau_parti_1` | libre | 3.696 1.585 -0.001 | 3.58 1.47 -0.02 | 3.81 1.70 0.02 | 26 | — | 1,4 kg | carreau de ciment | carreau_ciment, platre_casse |
| `carreau_parti_2` | libre | 3.980 2.020 0.009 | 3.84 1.88 0.00 | 4.12 2.16 0.02 | 20 | — | 1,4 kg | carreau de ciment | carreau_ciment, platre_casse |
| `casserole_1` | libre | 4.411 1.448 1.775 | 4.28 1.31 1.73 | 4.55 1.59 1.82 | 1742 | — | 0,45 kg | aluminium | alu_cuisine, bakelite, chrome |
| `casserole_2` | libre | 4.398 1.460 1.789 | 4.26 1.35 1.75 | 4.53 1.57 1.83 | 1742 | — | 0,35 kg | aluminium | alu_cuisine, bakelite, chrome |
| `casserole_3` | libre | 4.425 1.430 1.803 | 4.33 1.30 1.77 | 4.52 1.56 1.84 | 1742 | — | 0,25 kg | aluminium | alu_cuisine, bakelite, chrome |
| `cocotte` | libre | 4.432 1.830 1.799 | 4.32 1.69 1.73 | 4.55 1.97 1.87 | 2676 | — | 1,6 kg | aluminium | alu_cuisine, bakelite |
| `cocotte_couvercle` | libre | 4.432 1.830 1.899 | 4.32 1.71 1.85 | 4.55 1.95 1.95 | 3570 | — | 0,9 kg | aluminium | alu_cuisine, bakelite, chrome |
| `mortier` | libre | 4.442 1.100 1.794 | 4.37 1.02 1.73 | 4.51 1.18 1.86 | 3642 | — | 2,4 kg | laiton | laiton |
| `pilon` | libre | 4.453 1.063 1.856 | 4.43 1.03 1.77 | 4.47 1.10 1.94 | 878 | — | 0,6 kg | laiton | laiton |
| `chaise_cuisine_1` | libre | 2.350 1.473 0.434 | 2.06 1.19 0.00 | 2.64 1.75 0.87 | 2708 | — | 4,2 kg | métal | caoutchouc, chrome, formica_jaune, noir_use |
| `chaise_cuisine_2` | libre | 3.457 1.760 0.434 | 3.22 1.54 0.00 | 3.70 1.98 0.87 | 2708 | — | 4,2 kg | métal | caoutchouc, chrome, formica_jaune, noir_use |
| `claustra` | fixe | 0 0 0 | 4.06 3.72 2.12 | 4.45 3.78 2.72 | 6600 | — | — | ciment | ciment_use |
| `couloir_mur_d_ouvert` | rechange | 0 0 0 | 0.94 0.00 0.00 | 1.26 11.05 2.86 | 1584 | — | — | plâtre | mur_c |
| `couloir_plinthe_d_ouverte` | rechange | 0 0 0 | 0.93 0.00 0.00 | 0.95 11.00 0.10 | 216 | — | — | bois | bois_vieux |
| `couscoussier_bande` | fixe | 0 0 0 | 4.25 2.74 1.01 | 4.50 2.97 1.06 | 824 | — | — | tissu | coton |
| `couscoussier_couvercle` | libre | 4.379 2.851 1.187 | 4.24 2.71 1.16 | 4.52 2.99 1.22 | 1924 | — | 0,3 kg | aluminium | alu_cuisine, bakelite |
| `couscoussier_haut` | libre | 4.380 2.853 1.091 | 4.24 2.69 1.02 | 4.52 3.02 1.16 | 4456 | — | 0,7 kg | aluminium | alu_cuisine |
| `couscoussier_marmite` | libre | 4.380 2.853 0.961 | 4.25 2.69 0.87 | 4.51 3.01 1.06 | 4290 | — | 0,9 kg | aluminium | alu_cuisine |
| `miettes_pain` | fixe | 0 0 0 | 2.80 1.73 0.76 | 3.13 2.02 0.78 | 680 | — | — | pain | pain_rassis |
| `couteau_pain` | libre | 3.018 1.774 0.784 | 2.89 1.74 0.77 | 3.15 1.81 0.79 | 1234 | — | 0,14 kg | métal | acier_bleui, laiton, teck |
| `morceau_pain` | libre | 2.858 1.689 0.768 | 2.81 1.61 0.76 | 2.91 1.77 0.78 | 2356 | — | 0,1 kg | pain dur | galette, pain_rassis |
| `pain` | libre | 3.037 1.895 0.786 | 2.91 1.77 0.78 | 3.16 2.02 0.80 | 6634 | — | 0,7 kg | pain dur | galette, pain_rassis |
| `planche_pain` | libre | 3.005 1.880 0.766 | 2.81 1.72 0.76 | 3.20 2.04 0.78 | 4200 | — | 0,9 kg | bois | bois_blanc |
| `couverts_tiroir` | ouvrant | 2.672 0.436 0.764 | 2.51 0.16 0.70 | 2.94 0.38 0.73 | 6772 | glisse le long de +y, de 0 à 28 cm | 0,9 kg | métal | acier_bleui, alu_brosse, laiton, teck |
| `cuisine_mur_couloir` | fixe | 0 0 0 | 1.23 0.00 0.00 | 1.27 3.60 2.85 | 4634 | — | — | plâtre | brique_creuse, carreau_ciment, cuisine_bas, cuisine_haut, platre_casse |
| `cuisine_mur_cour` | fixe | 0 0 0 | 1.26 3.59 0.00 | 4.56 3.88 2.85 | 3140 | — | — | plâtre | brique_creuse, carreau_ciment, cuisine_bas, cuisine_haut, platre_casse |
| `cuisine_mur_droit` | fixe | 0 0 0 | 4.55 0.00 0.00 | 4.76 3.60 2.85 | 5507 | — | — | plâtre | brique_creuse, carreau_ciment, cuisine_bas, cuisine_haut, platre_casse |
| `cuisine_mur_rue` | fixe | 0 0 0 | 1.26 -0.20 0.00 | 4.56 0.01 2.85 | 6881 | — | — | plâtre | brique_creuse, carreau_ciment, cuisine_bas, cuisine_haut, platre_casse |
| `cuisine_plafond` | fixe | 0 0 0 | 1.26 0.00 2.84 | 4.56 3.60 3.02 | 5685 | — | — | plâtre | brique_creuse, cuisine_plafond, fer_rouille, platre_casse |
| `cuisine_sol` | fixe | 0 0 0 | 1.26 0.00 -0.12 | 4.56 3.60 0.00 | 4558 | — | — | carrelage | carreau_ciment, platre_casse |
| `cuisiniere` | fixe | 0 0 0 | 3.96 2.43 0.00 | 4.56 2.99 1.32 | 10559 | — | 46 kg | tôle émaillée | alu_cuisine, bakelite, chrome, email_blanc, email_bleu, fer_rouille, fonte_grasse, laiton, noir_use, tole_gaz |
| `cuisiniere_bouton_1` | ouvrant | 3.960 2.915 0.806 | 3.93 2.90 0.79 | 3.96 2.93 0.82 | 494 | tourne autour de -x, de 0 à -90° | 0,04 kg | plastique | bakelite, email_jauni |
| `cuisiniere_bouton_2` | ouvrant | 3.960 2.815 0.806 | 3.93 2.80 0.79 | 3.96 2.83 0.82 | 494 | tourne autour de -x, de 0 à -90° | 0,04 kg | plastique | bakelite, email_jauni |
| `cuisiniere_bouton_3` | ouvrant | 3.960 2.715 0.806 | 3.93 2.70 0.79 | 3.96 2.73 0.82 | 494 | tourne autour de -x, de 0 à -90° | 0,04 kg | plastique | bakelite, email_jauni |
| `cuisiniere_bouton_4` | ouvrant | 3.960 2.615 0.806 | 3.93 2.60 0.79 | 3.96 2.63 0.82 | 494 | tourne autour de -x, de 0 à -90° | 0,04 kg | plastique | bakelite, email_jauni |
| `cuisiniere_bouton_5` | ouvrant | 3.960 2.515 0.806 | 3.93 2.50 0.79 | 3.96 2.53 0.82 | 494 | tourne autour de -x, de 0 à -90° | 0,04 kg | plastique | bakelite, email_jauni |
| `cuisiniere_four` | ouvrant | 3.992 2.715 0.262 | 3.93 2.44 0.26 | 4.01 2.99 0.73 | 705 | tourne autour de -y, de 0 à 84° | 5 kg | tôle émaillée | chrome, email_blanc, email_bleu, verre_lampe |
| `cuisiniere_grille_d` | libre | 4.252 2.580 0.852 | 4.00 2.46 0.84 | 4.50 2.70 0.87 | 608 | — | 1,1 kg | fonte | fonte_grasse |
| `cuisiniere_grille_g` | libre | 4.252 2.850 0.852 | 4.00 2.73 0.84 | 4.50 2.97 0.87 | 608 | — | 1,1 kg | fonte | fonte_grasse |
| `cuisiniere_tiroir` | ouvrant | 3.962 2.715 0.132 | 3.94 2.44 0.05 | 4.42 2.99 0.22 | 746 | glisse le long de -x, de 0 à 36 cm | 2,5 kg | tôle | chrome, email_blanc, fer_rouille |
| `tableau_fusibles` | fixe | 0 0 0 | 1.24 0.23 1.20 | 1.32 0.63 2.83 | 10887 | — | 3 kg | bois | bakelite, caoutchouc, cuivre, email_jauni, email_vert, fer_rouille, laiton, noir_use, noyer_verni, platre_casse, porcelaine |
| `disjoncteur` | ouvrant | 1.311 0.430 1.782 | 1.30 0.40 1.77 | 1.44 0.46 1.83 | 532 | tourne autour de +y, de 0 à -62° | 0,2 kg | métal | bakelite, cuivre |
| `fusible_chambres` | libre | 1.312 0.430 1.615 | 1.29 0.41 1.59 | 1.34 0.45 1.64 | 1296 | — | 0,06 kg | porcelaine | alu, laiton, porcelaine |
| `fusible_pompe` | libre | 1.312 0.322 1.615 | 1.29 0.31 1.59 | 1.34 0.34 1.64 | 1296 | — | 0,06 kg | porcelaine | alu, laiton, porcelaine |
| `dormant_porte_cour` | fixe | 0 0 0 | 1.55 3.60 -0.05 | 2.35 3.90 2.08 | 2580 | — | — | métal | ciment_use, tole_verte |
| `porte_cour` | ouvrant | 1.559 3.844 1.040 | 1.55 3.73 0.01 | 2.34 3.89 2.06 | 5330 | tourne autour de +z, de 0 à 105° | 34 kg | métal | fer_rouille, noir_use, tole_verte, verre_martele |
| `verrou_cour_bas` | ouvrant | 2.279 3.784 0.620 | 2.21 3.75 0.57 | 2.34 3.79 0.63 | 444 | glisse le long de +x, de 0 à 3.4 cm | 0,3 kg | métal | fer_rouille |
| `verrou_cour_haut` | ouvrant | 2.279 3.784 1.720 | 2.21 3.75 1.67 | 2.34 3.79 1.73 | 444 | glisse le long de +x, de 0 à 3.4 cm | 0,3 kg | métal | fer_rouille |
| `eclat_assiette_1` | libre | 2.625 2.499 0.015 | 2.55 2.46 0.00 | 2.70 2.54 0.03 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_2` | libre | 2.449 2.705 0.013 | 2.40 2.67 0.00 | 2.50 2.74 0.02 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_3` | libre | 2.317 2.592 0.015 | 2.27 2.52 0.00 | 2.37 2.66 0.03 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_4` | libre | 2.443 2.365 0.012 | 2.40 2.33 0.00 | 2.48 2.40 0.02 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_5` | libre | 2.612 2.237 0.013 | 2.55 2.19 0.00 | 2.67 2.28 0.03 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_6` | libre | 2.700 2.428 0.013 | 2.66 2.38 0.00 | 2.74 2.48 0.02 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_7` | libre | 2.496 2.694 0.004 | 2.45 2.67 0.00 | 2.54 2.72 0.01 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_8` | libre | 2.417 2.402 0.004 | 2.38 2.38 0.00 | 2.45 2.43 0.01 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `eclat_assiette_9` | libre | 2.601 2.375 0.004 | 2.56 2.35 0.00 | 2.64 2.40 0.01 | 136 | — | 0,05 kg | porcelaine cassée | porcelaine |
| `ecumoire` | libre | 4.503 1.615 1.101 | 4.49 1.56 0.92 | 4.52 1.67 1.28 | 2956 | — | 0,13 kg | aluminium | alu_cuisine, chrome |
| `louche` | libre | 4.467 1.760 1.137 | 4.42 1.72 0.99 | 4.52 1.80 1.28 | 1808 | — | 0,15 kg | aluminium | alu_cuisine, chrome |
| `poele` | libre | 4.513 1.168 1.082 | 4.49 1.06 0.88 | 4.53 1.28 1.28 | 1636 | — | 0,9 kg | fer | chrome, fonte_grasse |
| `rape` | libre | 4.504 1.000 1.147 | 4.49 0.95 1.01 | 4.52 1.04 1.28 | 2640 | — | 0,15 kg | tôle | chrome, zinc_galva |
| `tamis` | libre | 4.512 1.405 1.152 | 4.48 1.29 1.02 | 4.55 1.52 1.28 | 1510 | — | 0,3 kg | bois | alu_brosse, bois_blanc, chrome |
| `encadrement_cuisine` | fixe | 0 0 0 | 0.92 1.00 -0.04 | 1.29 2.00 2.13 | 7928 | — | — | bois | bois_creme, laiton, noir_use, pierre |
| `etagere_cuisine` | fixe | 0 0 0 | 4.34 0.78 1.17 | 4.56 2.02 1.73 | 9772 | — | 6 kg | bois | bois_creme, chrome, fer_rouille, laiton, noir_use, vichy_rouge |
| `faience_cuisine` | fixe | 0 0 0 | 2.46 1.95 0.71 | 4.56 3.60 1.46 | 2498 | — | — | carrelage | faience, faience_frise, platre_casse |
| `gobelet_1` | libre | 2.885 0.181 1.579 | 2.85 0.14 1.54 | 2.92 0.22 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `gobelet_2` | libre | 2.793 0.181 1.579 | 2.75 0.14 1.54 | 2.83 0.22 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `gobelet_3` | libre | 2.701 0.181 1.579 | 2.66 0.14 1.54 | 2.74 0.22 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `gobelet_4` | libre | 2.885 0.089 1.579 | 2.85 0.05 1.54 | 2.92 0.13 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `gobelet_5` | libre | 2.793 0.089 1.579 | 2.75 0.05 1.54 | 2.83 0.13 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `gobelet_6` | libre | 2.701 0.089 1.579 | 2.66 0.05 1.54 | 2.74 0.13 1.62 | 594 | — | 0,16 kg | verre | verre_the |
| `pile_assiettes` | libre | 2.805 0.136 1.276 | 2.69 0.02 1.23 | 2.92 0.25 1.32 | 3986 | — | 2,6 kg | porcelaine | email_bleu, porcelaine |
| `pile_bols` | libre | 2.586 0.116 1.294 | 2.52 0.05 1.23 | 2.66 0.19 1.35 | 3146 | — | 1 kg | porcelaine | porcelaine |
| `plat_buffet` | libre | 2.080 0.096 1.667 | 1.95 0.07 1.54 | 2.21 0.13 1.79 | 1116 | — | 0,7 kg | porcelaine | email_bleu, porcelaine |
| `soupiere` | libre | 2.305 0.136 1.292 | 2.17 0.03 1.23 | 2.44 0.24 1.35 | 2302 | — | 1,3 kg | porcelaine | email_bleu, porcelaine |
| `soupiere_couvercle` | libre | 2.305 0.136 1.379 | 2.21 0.04 1.34 | 2.40 0.23 1.41 | 1170 | — | 0,5 kg | porcelaine | porcelaine |
| `tasse_1` | libre | 2.115 0.191 1.262 | 2.05 0.13 1.23 | 2.17 0.25 1.29 | 1078 | — | 0,25 kg | porcelaine | porcelaine |
| `tasse_2` | libre | 1.980 0.191 1.262 | 1.92 0.13 1.23 | 2.04 0.25 1.29 | 1078 | — | 0,25 kg | porcelaine | porcelaine |
| `tasse_3` | libre | 2.095 0.066 1.262 | 2.03 0.01 1.23 | 2.15 0.13 1.29 | 1078 | — | 0,25 kg | porcelaine | porcelaine |
| `tasse_4` | libre | 1.960 0.066 1.262 | 1.90 0.01 1.23 | 2.02 0.13 1.29 | 1078 | — | 0,25 kg | porcelaine | porcelaine |
| `verre_buffet_1` | libre | 2.545 0.171 1.574 | 2.52 0.14 1.54 | 2.57 0.20 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_buffet_2` | libre | 2.479 0.171 1.574 | 2.45 0.14 1.54 | 2.51 0.20 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_buffet_3` | libre | 2.413 0.171 1.574 | 2.39 0.14 1.54 | 2.44 0.20 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_buffet_4` | libre | 2.545 0.101 1.574 | 2.52 0.07 1.54 | 2.57 0.13 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_buffet_5` | libre | 2.479 0.101 1.574 | 2.45 0.07 1.54 | 2.51 0.13 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_buffet_6` | libre | 2.413 0.101 1.574 | 2.39 0.07 1.54 | 2.44 0.13 1.61 | 730 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `interrupteur_cuisine` | fixe | 0 0 0 | 1.26 0.86 1.21 | 1.27 0.94 1.29 | 1980 | — | — | plastique | email_jauni, laiton, noir_use |
| `interrupteur_cuisine_touche` | ouvrant | 1.267 0.900 1.250 | 1.26 0.89 1.23 | 1.28 0.91 1.27 | 188 | tourne autour de +y, de 0 à -16° | 0,01 kg | plastique | email_jauni |
| `lampe_petrole` | libre | 2.680 0.201 0.974 | 2.62 0.14 0.88 | 2.74 0.26 1.07 | 4436 | — | 0,7 kg | verre | laiton, meche_brulee, verre_vert |
| `lampe_petrole_verre` | libre | 2.680 0.201 1.126 | 2.64 0.16 1.04 | 2.72 0.24 1.21 | 2542 | — | 0,12 kg | verre | verre_lampe |
| `moulin_cafe` | libre | 2.200 0.226 0.966 | 2.12 0.14 0.88 | 2.28 0.31 1.05 | 3103 | — | 0,9 kg | bois | fer_rouille, laiton, teck |
| `moulin_cafe_manivelle` | ouvrant | 2.200 0.226 1.053 | 2.19 0.16 1.05 | 2.30 0.23 1.11 | 616 | tourne autour de +z, de 0 à 360° | 0,1 kg | fer | fer_rouille, teck |
| `moulin_cafe_tiroir` | ouvrant | 2.200 0.226 0.914 | 2.14 0.17 0.89 | 2.25 0.30 0.94 | 1752 | glisse le long de (-0.30 0.96 0.00), de 0 à 8 cm | 0,1 kg | bois | laiton, teck |
| `nappe_ciree` | fixe | 0 0 0 | 2.59 1.06 0.63 | 3.32 2.17 0.76 | 5998 | — | 0,5 kg | toile cirée | toile_ciree |
| `neon_cuisine` | fixe | 0 0 0 | 1.26 0.90 1.31 | 3.52 1.83 2.85 | 7164 | — | 2 kg | tôle | coton_file, email_blanc, plastique_creme, porcelaine |
| `neon_cuisine_tube` | libre | 2.900 1.800 2.749 | 2.30 1.78 2.73 | 3.50 1.82 2.77 | 540 | — | 0,2 kg | verre | alu_brosse, tube_neon |
| `paillasse` | fixe | 0 0 0 | 2.49 3.01 0.00 | 4.55 3.61 1.15 | 13930 | — | — | ciment | ciment_use, cuisine_bas, faience, fer_rouille, granito_coule, laiton, noir_use, plastique_gris_use, platre_casse, zinc_galva |
| `robinet_evier` | ouvrant | 3.360 3.512 1.151 | 3.33 3.48 1.15 | 3.39 3.54 1.17 | 568 | tourne autour de +z, de 0 à 270° | 0,1 kg | métal | laiton |
| `porte_cuisine` | ouvrant | 1.266 1.915 1.040 | 1.16 1.08 0.01 | 1.32 1.92 2.05 | 8876 | tourne autour de +z, de 0 à 100° | 19 kg | bois | bois_creme, laiton, noir_use, verre_martele |
| `radio_cuisine` | libre | 4.473 1.140 1.445 | 4.42 1.00 1.36 | 4.53 1.28 1.53 | 13711 | — | 1,1 kg | bois creux | alu_brosse, bakelite, caoutchouc, chrome, dorure_usee, email_jauni, laiton, noir_use, noyer_verni, plastique_noir, plastique_rouge |
| `radio_cuisine_antenne` | ouvrant | 4.477 1.255 1.531 | 4.47 1.25 1.53 | 4.48 1.33 1.67 | 132 | tourne autour de (0.99 0.16 0.00), de 0 à 60° | 0,02 kg | métal | chrome |
| `radio_cuisine_bouton_stations` | ouvrant | 4.458 1.036 1.418 | 4.44 1.02 1.40 | 4.46 1.05 1.44 | 531 | tourne autour de (-0.99 -0.16 0.00), de 0 à -270° | 0,01 kg | plastique | alu_brosse, plastique_noir, plastique_rouge |
| `radio_cuisine_bouton_volume` | ouvrant | 4.450 1.084 1.418 | 4.44 1.06 1.40 | 4.45 1.10 1.44 | 531 | tourne autour de (-0.99 -0.16 0.00), de 0 à -270° | 0,01 kg | plastique | alu_brosse, plastique_noir, plastique_rouge |
| `radio_cuisine_poignee` | ouvrant | 4.474 1.140 1.504 | 4.45 1.00 1.50 | 4.50 1.28 1.56 | 192 | tourne autour de (0.16 -0.99 0.00), de 0 à 85° | 0,05 kg | métal | chrome, plastique_noir |
| `refrigerateur` | fixe | 0 0 0 | 3.98 0.08 0.00 | 4.51 0.65 1.30 | 6140 | — | 52 kg | tôle émaillée | alu_brosse, bakelite, chrome, email_frigo, gros_sel, plastique_creme |
| `refrigerateur_clayette_1` | libre | 4.210 0.365 0.470 | 4.04 0.13 0.47 | 4.38 0.60 0.47 | 460 | — | 0,5 kg | fil d'acier | chrome |
| `refrigerateur_clayette_2` | libre | 4.210 0.365 0.660 | 4.04 0.13 0.66 | 4.38 0.60 0.66 | 460 | — | 0,5 kg | fil d'acier | chrome |
| `refrigerateur_clayette_3` | libre | 4.210 0.365 0.860 | 4.04 0.13 0.86 | 4.38 0.60 0.86 | 460 | — | 0,5 kg | fil d'acier | chrome |
| `refrigerateur_porte` | ouvrant | 3.978 0.091 0.700 | 3.88 0.08 0.11 | 4.05 0.65 1.30 | 7263 | tourne autour de +z, de 0 à 92° | 11 kg | tôle émaillée | caoutchouc, chrome, email_frigo, plastique_creme |
| `refrigerateur_volet` | ouvrant | 4.052 0.365 1.201 | 4.04 0.16 1.06 | 4.05 0.57 1.20 | 216 | tourne autour de -y, de 0 à -85° | 0,3 kg | aluminium | alu_brosse, bakelite |
| `tringles_paillasse` | fixe | 0 0 0 | 2.58 3.05 0.74 | 3.84 3.06 0.75 | 408 | — | — | métal | fer_rouille |
| `rideau_paillasse_c` | ouvrant | 3.075 3.056 0.745 | 3.07 3.03 0.06 | 3.44 3.09 0.76 | 1956 | glisse le long de +x, de 0 à -18 cm | 0,15 kg | tissu | vichy_rouge |
| `rideau_paillasse_d` | ouvrant | 3.830 3.056 0.745 | 3.42 3.03 0.06 | 3.83 3.08 0.76 | 2276 | glisse le long de +x, de 0 à 18 cm | 0,15 kg | tissu | vichy_rouge |
| `rideau_paillasse_g` | ouvrant | 2.600 3.056 0.745 | 2.60 3.03 0.06 | 2.76 3.09 0.76 | 1636 | glisse le long de +x, de 0 à -10 cm | 0,15 kg | tissu | vichy_rouge |
| `rideau_perles` | fixe | 0 0 0 | 1.52 3.54 0.15 | 2.39 3.57 2.14 | 12109 | — | 1,2 kg | perles | plastique_creme, plastique_rouge, plastique_vert, teck |
| `tringle_perles` | fixe | 0 0 0 | 1.50 3.55 2.13 | 2.40 3.60 2.18 | 390 | — | 0,5 kg | bois | fer_rouille, teck |
| `seau_evier` | libre | 3.340 3.345 0.129 | 3.21 3.21 0.00 | 3.47 3.48 0.26 | 1908 | — | 1,1 kg | zinc | zinc_galva |
| `seau_evier_anse` | ouvrant | 3.340 3.345 0.231 | 3.20 3.28 0.23 | 3.46 3.48 0.26 | 248 | tourne autour de (0.88 0.48 0.00), de 0 à 78° | 0,1 kg | métal | zinc_galva |
| `serpilliere` | libre | 3.397 3.264 0.132 | 3.31 3.19 0.00 | 3.49 3.34 0.26 | 6342 | — | 0,3 kg | tissu | coton |
| `table_cuisine` | fixe | 0 0 0 | 2.61 1.06 0.00 | 3.30 2.14 0.75 | 2120 | — | 17 kg | bois creux | alu_brosse, caoutchouc, chrome, fer_rouille, formica_creme, formica_jaune |
| `table_cuisine_tiroir` | ouvrant | 2.955 1.122 0.691 | 2.69 1.10 0.66 | 3.22 1.44 0.72 | 332 | glisse le long de -y, de 0 à 22 cm | 0,9 kg | bois | alu_brosse, bois_blanc, formica_creme |
| `tabouret` | libre | 1.560 0.660 0.220 | 1.36 0.48 0.00 | 1.76 0.84 0.44 | 2052 | — | 2,4 kg | bois | bois_creme |
| `torchon` | libre | 4.523 2.225 1.326 | 4.48 2.18 1.00 | 4.56 2.27 1.65 | 4286 | — | 0,12 kg | tissu | coton, fer_rouille, vichy_rouge |

Notes :

- `allumettes` : boîte d'allumettes : pour le gaz, la lampe à pétrole et les bougies.
- `allumettes_tiroir` : solidaire de la boîte.
- `bocal_olives` : olives noires.
- `bol_frigo` : restes, couverts d'une assiette.
- `bouteille_eau` : couchée sur la grille du bas.
- `citrons` : desséchés.
- `oeufs` : dans la porte : même axe et même course que refrigerateur_porte.
- `pot_smen` : pot de smen (beurre rance salé) : l'odeur couvre celle du joueur, idée à garder ou non.
- `assiette_table` : couvert mis pour une seule personne.
- `carafe` : un fond d'eau, la dernière avant la coupure.
- `attrape_mouches` : papier tue-mouches ; peut tourner lentement.
- `fenetre_cuisine` : dormant, appui et grille.
- `battant_cuisine_d` : s'ouvre vers la cuisine ; un carton remplace la vitre du haut.
- `battant_cuisine_g` : s'ouvre vers la cuisine ; la buée peut s'y déposer (vitre à part : matériau verre_vitre).
- `oignons` : germés dans le noir ; solidaires du cageot.
- `sac_semoule` : sac ouvert ; on peut y enfouir un objet.
- `bidon_huile` : huile d'olive : sert aussi à dégripper la pompe du puits.
- `mesure_semoule` : mesure en zinc à demi enfoncée.
- `boite_cafe` : un fond de café moulu.
- `boite_sucre` : vide.
- `boite_the` : peut cacher le fusible, au choix du scénario.
- `paquet_sel` : paquet de sel fin entamé.
- `bouilloire` : vide ; à remplir au robinet, une fois la pompe réamorcée.
- `bouilloire_anse` : anse rabattue ; se redresse.
- `detendeur_gaz` : détendeur et tuyau jusqu'à la cuisinière ; à rebrancher sur la bouteille pleine.
- `bouteille_gaz` : vide ; la pleine est dans la cour (bouteille_gaz_pleine).
- `bouteille_gaz_robinet` : se visse et se dévisse ; solidaire de la bouteille.
- `buee_cuisine_d` : solidaire de battant_cuisine_d ; voile translucide à faire monter en fondu quand la bouilloire chauffe.
- `buee_cuisine_g` : solidaire de battant_cuisine_g ; voile translucide à faire monter en fondu quand la bouilloire chauffe ; « شوفي ورا الإزار », regarde derrière le drap, écrit au doigt.
- `buffet_cuisine` : deux placards, deux tiroirs, vitrine : vaisselle à part (vaisselle_buffet).
- `buffet_cuisine_tiroir_d` : tiroir à tout : la manivelle du puits y est rangée (objet à part).
- `buffet_cuisine_tiroir_g` : tiroir à couverts.
- `buffet_cuisine_vitre_d` : vitre coulissante.
- `buffet_cuisine_vitre_g` : vitre coulissante.
- `calendrier` : novembre 1989 ; jours barrés jusqu'au 17, le 21 entouré : à relier au scénario.
- `carreau_parti_1` : à demi reposé sur le trou : cachette.
- `carreau_parti_2` : posé à côté.
- `casserole_1` : emboîtées.
- `casserole_2` : emboîtées.
- `casserole_3` : emboîtées.
- `cocotte` : cocotte-minute, creuse.
- `cocotte_couvercle` : couvercle à étrier, soupape.
- `mortier` : mortier de laiton : lourd, sonne clair.
- `chaise_cuisine_1` : reculée, tournée vers la porte.
- `claustra` : donne sur la cour : on en voit la lueur et on entend la nuit par ces trous.
- `couloir_mur_d_ouvert` : remplace le mur droit du couloir : même mur, percé pour la porte de la cuisine (y 1,06 à 1,94, hauteur 2,08).
- `couloir_plinthe_d_ouverte` : remplace la plinthe droite du couloir, coupée de chaque côté de la porte.
- `couscoussier_bande` : bande de tissu qui bouche le joint ; solidaire de la marmite.
- `couscoussier_haut` : panier percé ; peut cacher un petit objet.
- `couscoussier_marmite` : marmite du bas, vide.
- `miettes_pain` : miettes, décor.
- `couteau_pain` : couteau à pain, objet utile.
- `pain` : aghroum (galette de semoule) entamé, trop dur pour être coupé.
- `couverts_tiroir` : solidaire du tiroir gauche du buffet : même axe, même course.
- `cuisine_mur_couloir` : face côté cuisine du mur droit du couloir ; percer ce mur de y = 1,06 à 1,94, sur 2,08 m de haut.
- `cuisine_mur_cour` : ouvertures de la porte de la cour, de la fenêtre et du claustra comprises.
- `cuisine_mur_droit` : plein : la salle d'eau est derrière.
- `cuisine_plafond` : trou au-dessus de la cuisinière, ferraille visible.
- `cuisine_sol` : deux carreaux manquent devant la cuisinière : ils sont à côté (carreaux_partis).
- `cuisiniere` : four et tiroir vides : on peut y cacher un objet.
- `cuisiniere_bouton_1` : grand feu.
- `cuisiniere_bouton_2` : petit feu.
- `cuisiniere_bouton_3` : petit feu (resté ouvert).
- `cuisiniere_bouton_4` : feu moyen.
- `cuisiniere_bouton_5` : four.
- `cuisiniere_four` : porte du four, bascule vers l'avant.
- `cuisiniere_tiroir` : tiroir à casseroles.
- `tableau_fusibles` : le fusible « cuisine » manque : c'est celui à retrouver ; voyant éteint sous les fusibles.
- `disjoncteur` : interrupteur à couteau, ouvert ; il se ferme une fois le fusible remis.
- `dormant_porte_cour` : cornière et seuil.
- `porte_cour` : s'ouvre vers la cour ; se bloque avec les deux verrous.
- `verrou_cour_bas` : coulisse de 34 mm vers la droite pour verrouiller ; solidaire de la porte.
- `verrou_cour_haut` : coulisse de 34 mm vers la droite pour verrouiller ; solidaire de la porte.
- `eclat_assiette_1` : marcher dessus fait du bruit.
- `eclat_assiette_2` : marcher dessus fait du bruit.
- `eclat_assiette_3` : marcher dessus fait du bruit.
- `eclat_assiette_4` : marcher dessus fait du bruit.
- `eclat_assiette_5` : marcher dessus fait du bruit.
- `eclat_assiette_6` : marcher dessus fait du bruit.
- `eclat_assiette_7` : marcher dessus fait du bruit.
- `eclat_assiette_8` : marcher dessus fait du bruit.
- `eclat_assiette_9` : marcher dessus fait du bruit.
- `ecumoire` : pendu à la barre.
- `louche` : pendu à la barre.
- `poele` : pendu à la barre.
- `rape` : pendu à la barre.
- `tamis` : tamis à semoule.
- `encadrement_cuisine` : cache les bords du trou à percer dans le mur du couloir : y de 1,06 à 1,94, 2,08 m de haut.
- `faience_cuisine` : carreaux de 15 cm posés un par un ; quatre sont tombés près de la cuisinière.
- `pile_assiettes` : six assiettes, en une seule pièce.
- `pile_bols` : quatre bols, en une seule pièce.
- `plat_buffet` : plat posé debout contre le fond.
- `soupiere` : soupière ; assez grande pour cacher un objet.
- `tasse_1` : tasse à café et sa soucoupe.
- `tasse_2` : tasse à café et sa soucoupe.
- `tasse_3` : tasse à café et sa soucoupe.
- `tasse_4` : tasse à café et sa soucoupe.
- `verre_buffet_1` : verre à thé.
- `verre_buffet_2` : verre à thé.
- `verre_buffet_3` : verre à thé.
- `verre_buffet_4` : verre à thé.
- `verre_buffet_5` : verre à thé.
- `verre_buffet_6` : verre à thé.
- `interrupteur_cuisine_touche` : allume le néon quand le courant est là.
- `lampe_petrole` : éclaire sans courant ; flamme à poser 18 cm au-dessus de la base, il faut des allumettes.
- `lampe_petrole_verre` : verre de lampe : à soulever pour allumer la mèche.
- `moulin_cafe` : le tiroir cache la place d'un petit objet.
- `nappe_ciree` : posée sur la table ; dessin unique, taches comprises.
- `neon_cuisine` : réglette et fil jusqu'à l'interrupteur.
- `neon_cuisine_tube` : matière tube_neon : la rendre lumineuse quand le courant revient ; lumière froide, 1,2 m de long.
- `paillasse` : évier en granito, plomberie et support du robinet.
- `robinet_evier` : croisillon du robinet ; rien ne coule tant que la pompe de la cour n'est pas réamorcée.
- `porte_cuisine` : vitre martelée : une silhouette se devine derrière ; un éclat manque en bas.
- `radio_cuisine` : marche sur piles : peut grésiller sans courant quand Teryel approche.
- `radio_cuisine_antenne` : antenne orientable, repliée aux deux tiers.
- `refrigerateur` : intérieur complet, trois clayettes ; débranché (pas de courant).
- `refrigerateur_porte` : joint collé : bruit de ventouse à l'ouverture.
- `refrigerateur_volet` : volet du compartiment à glace, se relève quand la porte est ouverte.
- `tringles_paillasse` : fils de fer tendus sous la paillasse.
- `rideau_paillasse_c` : glisse sur le fil ; à simuler comme un tissu fixé en haut.
- `rideau_paillasse_d` : glisse sur le fil ; à simuler comme un tissu fixé en haut.
- `rideau_paillasse_g` : glisse sur le fil ; à simuler comme un tissu fixé en haut.
- `rideau_perles` : 22 fils entiers, deux cassés ; à simuler fil par fil (câbles) ou en tissu fixé en haut. Le bruit rappelle les bracelets.
- `seau_evier` : sous l'évier, derrière le rideau.
- `serpilliere` : raide, sèche.
- `table_cuisine_tiroir` : petit tiroir de la table.
- `tabouret` : pour atteindre le tableau de fusibles ou le haut du buffet.
- `torchon` : à simuler comme un tissu fixé au clou, ou à laisser fixe.

## Cachettes

`game/assets/models/cachettes/` : 4 fichiers, 60 589 triangles. Limites et origines en mètres, axes de Blender, repère de la maison : placard à lattes du couloir, contre le mur de droite, juste après la fenêtre.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `placard_lattes` | fixe | 0 0 0 | 0.39 7.27 0.00 | 0.95 8.44 2.03 | 36008 | — | 46 kg | bois creux | bois_fume, bois_peint |
| `placard_crochet` | ouvrant | 0.473 7.797 1.016 | 0.47 7.79 1.01 | 0.48 7.91 1.02 | 234 | tourne autour de +x, de 0 à 95° | 0,02 kg | metal | fer_rouille |
| `placard_porte_d` | ouvrant | 0.423 7.386 1.000 | 0.41 7.38 0.09 | 0.48 7.84 1.91 | 13041 | tourne autour de +z, de 0 à 100° | 6 kg | bois | bois_fume, bois_peint, fer_rouille |
| `placard_porte_g` | ouvrant | 0.423 8.325 1.000 | 0.42 7.87 0.09 | 0.48 8.33 1.91 | 11306 | tourne autour de +z, de 0 à -100° | 6 kg | bois | bois_fume, bois_peint, fer_rouille |

Notes :

- `placard_lattes` : cachette du couloir : 40 cm de profondeur utiles, l'oeil a 1,50 m derriere la cinquieme fente ; matieres deja livrees.
- `placard_crochet` : crochet interieur : le joueur le ferme derriere lui ; il ne tient pas si elle tire.
- `placard_porte_d` : s'ouvre vers le couloir ; lattes a 11,5 cm, fentes de 34 mm.
- `placard_porte_g` : s'ouvre vers le couloir ; lattes a 11,5 cm, fentes de 34 mm.

## Cour

`game/assets/models/cour/` : 91 fichiers, 400 049 triangles (sans les pièces de rechange : 10766). Limites et origines en mètres, axes de Blender, repère de la maison : x de 1,27 à 7,25, y de 3,90 à 11,08, sol vers z = -0,15 ; à ciel ouvert.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `abri_pompe` | fixe | 0 0 0 | 1.28 8.20 -0.28 | 2.00 8.90 0.32 | 3620 | — | — | ciment | beton_coffre, ciment_use |
| `pompe_cour` | fixe | 0 0 0 | 1.28 8.45 -0.07 | 1.77 8.74 0.18 | 7492 | — | — | fonte | alu, fer_rouille, fonte_grasse, noir_use, tole_gaz, zinc_galva |
| `axe_pompe` | ouvrant | 1.300 8.550 0.047 | 1.59 8.53 0.02 | 1.65 8.57 0.07 | 224 | tourne autour de +x, de 0 à 360° | 0,6 kg | métal | fer_rouille |
| `bouchon_amorcage` | ouvrant | 1.692 8.520 0.153 | 1.67 8.50 0.15 | 1.71 8.54 0.18 | 548 | tourne autour de +z, de 0 à 720° | 0,09 kg | laiton | laiton |
| `pierres_tole` | libre | 2.076 8.347 -0.124 | 1.94 8.16 -0.17 | 2.21 8.54 -0.08 | 400 | — | 4 kg | pierre | pierre_meule |
| `tole_abri` | ouvrant | 1.304 8.550 0.373 | 1.30 8.13 0.28 | 2.10 8.97 0.38 | 1604 | tourne autour de +y, de 0 à -72° | 6 kg | tôle | zinc_galva |
| `antenne_tele` | fixe | 0 0 0 | -1.24 4.34 3.02 | 1.28 6.10 5.21 | 1884 | — | — | métal | alu, beton_coffre, fer_rouille, noir_use, plastique_noir, zinc_galva |
| `applique_cour` | fixe | 0 0 0 | 1.58 3.87 2.31 | 2.05 4.02 2.52 | 3476 | — | — | métal | alu, ciment_use, fer_rouille, noir_use, plastique_gris_use, porcelaine |
| `applique_cour_ampoule` | fixe | 0 0 0 | 1.93 3.95 2.40 | 1.97 4.00 2.44 | 612 | — | — | verre | ampoule |
| `applique_cour_verre` | fixe | 0 0 0 | 1.87 3.93 2.34 | 2.03 4.00 2.50 | 736 | — | — | verre | verre |
| `plumes` | fixe | 0 0 0 | 5.43 9.66 -0.17 | 6.94 11.01 -0.07 | 1376 | — | — |  | plumes_poule |
| `poulailler` | fixe | 0 0 0 | 5.35 10.15 -0.21 | 6.90 11.10 0.78 | 5684 | — | — | bois | bois_gris, grillage_poule, paille_litiere, zinc_galva |
| `auge_poules` | libre | 6.620 9.977 -0.117 | 6.45 9.85 -0.15 | 6.79 10.10 -0.09 | 4054 | — | 0,5 kg | tôle | zinc_galva |
| `oeuf_nid` | libre | 5.684 10.700 -0.102 | 5.66 10.67 -0.12 | 5.71 10.73 -0.08 | 736 | — | 0,055 kg | oeuf | oeuf |
| `porte_poulailler` | ouvrant | 5.934 10.370 -0.080 | 5.93 10.35 -0.09 | 6.34 10.38 0.53 | 626 | tourne autour de +z, de 0 à -115° | 1,2 kg | bois | bois_gris, cuir_use, grillage_poule |
| `bois_four` | fixe | 0 0 0 | 6.14 5.29 -0.16 | 7.24 6.56 0.66 | 3632 | — | — | bois | bois_coupe, bois_gris, ecorce_olivier |
| `billot` | libre | 6.344 5.129 0.017 | 6.15 4.93 -0.19 | 6.54 5.33 0.23 | 2200 | — | 22 kg | bois | bois_coupe, ecorce_olivier |
| `hachette` | libre | 6.394 5.275 0.249 | 6.27 5.11 0.17 | 6.52 5.44 0.33 | 180 | — | 0,9 kg | métal | bois_gris, fer_rouille |
| `boite_fusible` | libre | 3.194 8.388 0.764 | 3.16 8.35 0.73 | 3.23 8.43 0.80 | 1640 | — | 0,06 kg | fer-blanc | boites_fer |
| `boite_fusible_couvercle` | libre | 3.191 8.384 0.788 | 3.15 8.35 0.77 | 3.23 8.42 0.81 | 899 | — | 0,02 kg | fer-blanc | boites_fer |
| `fusible_cuisine` | libre | 3.192 8.387 0.765 | 3.17 8.36 0.73 | 3.21 8.41 0.80 | 1296 | — | 0,05 kg | porcelaine | alu, laiton, porcelaine |
| `seau_puits` | libre | 3.225 8.371 0.640 | 3.08 8.22 0.64 | 3.37 8.52 0.86 | 4054 | — | 2,2 kg | caoutchouc | caoutchouc, fer_rouille |
| `seau_puits_anse` | ouvrant | 3.225 8.371 0.815 | 3.09 8.29 0.81 | 3.36 8.45 0.95 | 248 | tourne autour de (0.85 0.52 0.00), de 0 à 95° | 0,15 kg | métal | fer_rouille |
| `seau_puits_eau` | libre | 3.225 8.371 0.760 | 3.10 8.25 0.76 | 3.35 8.49 0.76 | 26 | — | 5 kg | eau | eau_noire |
| `bouteille_gaz_pleine` | libre | 4.860 4.155 -0.058 | 4.71 4.00 -0.05 | 5.01 4.31 0.54 | 5680 | — | 26 kg | métal plein | laiton, plastique_rouge, pochoirs, tole_gaz |
| `lavoir` | fixe | 0 0 0 | 3.00 3.90 -0.13 | 4.46 4.93 0.72 | 9684 | — | — | ciment | beton_coffre, chrome, ciment_use, plastique_gris_use |
| `robinet_lavoir` | fixe | 0 0 0 | 3.34 3.90 0.89 | 3.38 4.04 0.97 | 1656 | — | — | métal | laiton |
| `brosse_lavoir` | libre | 4.069 4.262 0.642 | 4.03 4.19 0.60 | 4.11 4.34 0.68 | 2400 | — | 0,15 kg | bois | bois_gris, corde_alfa |
| `robinet_lavoir_clef` | ouvrant | 3.360 3.982 0.980 | 3.33 3.97 0.96 | 3.39 4.00 0.99 | 458 | tourne autour de +z, de 0 à -90° | 0,05 kg | métal | laiton |
| `savon_lavoir` | libre | 4.240 3.938 0.738 | 4.20 3.91 0.72 | 4.28 3.97 0.75 | 800 | — | 0,2 kg | savon | cire_use |
| `brouette` | libre | 3.255 10.634 0.098 | 2.47 10.29 -0.15 | 4.04 10.98 0.35 | 3530 | — | 16 kg | métal | caoutchouc, ciment_use, fer_rouille, tole_verte |
| `brouette_roue` | ouvrant | 4.013 10.686 0.047 | 3.83 10.64 -0.14 | 4.20 10.73 0.24 | 2256 | tourne autour de (0.07 -1.00 0.00), de 0 à 360° | 2 kg | caoutchouc | caoutchouc, tole_verte |
| `gonds_portail` | fixe | 0 0 0 | 7.25 8.56 0.20 | 7.28 10.24 1.64 | 816 | — | — | métal | fer_rouille |
| `cadenas_portail` | libre | 7.220 9.399 1.064 | 7.21 9.36 1.04 | 7.23 9.44 1.09 | 2318 | — | 0,18 kg | métal | chrome, laiton, noir_use |
| `chaine_portail` | libre | 7.256 9.399 1.034 | 7.21 9.20 0.89 | 7.30 9.60 1.17 | 3800 | — | 1,4 kg | métal | fer_rouille |
| `portail_d` | ouvrant | 7.264 8.604 0.925 | 7.25 8.59 -0.07 | 7.29 9.39 2.13 | 6420 | tourne autour de +z, de 0 à 95° | 46 kg | métal | fer_rouille, tole_bleue |
| `portail_g` | ouvrant | 7.264 10.197 0.925 | 7.25 9.41 -0.07 | 7.29 10.21 2.13 | 6420 | tourne autour de +z, de 0 à -95° | 46 kg | métal | fer_rouille, tole_bleue |
| `cadenas_tombe` | rechange | 0 0 0 | 6.95 9.28 -0.16 | 7.02 9.36 -0.14 | 2318 | — | 0,18 kg | métal | chrome, laiton, noir_use |
| `chaine_portail_cassee` | rechange | 0 0 0 | 6.85 9.20 -0.17 | 7.18 9.61 -0.12 | 8448 | — | 1,4 kg | métal | chrome, fer_rouille |
| `chaine_chien` | fixe | 0 0 0 | 3.17 9.21 -0.18 | 5.16 10.45 0.51 | 8500 | — | — | chaîne | fer_rouille |
| `collier_chien` | libre | 3.084 9.164 -0.111 | 3.01 9.10 -0.13 | 3.16 9.23 -0.09 | 1380 | — | 0,08 kg | cuir | chrome, cuir_use, laiton |
| `citerne_toit` | fixe | 0 0 0 | 0.34 8.62 3.02 | 1.07 9.32 4.28 | 3036 | — | — | métal creux | beton_coffre, zinc_galva |
| `tuyaux_cour` | fixe | 0 0 0 | 1.04 8.51 -3.60 | 2.76 8.99 4.12 | 3384 | — | — | métal | fer_rouille, zinc_galva |
| `puits` | fixe | 0 0 0 | 2.45 7.66 -3.95 | 3.75 8.94 1.58 | 15444 | — | — | pierre | bois_gris, ciment_use, fer_rouille, moellons_cour |
| `puits_eau` | fixe | 0 0 0 | 2.63 7.83 -3.38 | 3.57 8.77 -3.38 | 30 | — | — | eau | eau_noire |
| `corde_puits` | libre | 3.225 8.371 1.360 | 3.21 8.35 0.91 | 3.25 8.40 1.36 | 406 | — | 0,6 kg | corde | corde_alfa |
| `treuil_puits` | ouvrant | 3.100 8.300 1.360 | 2.48 8.22 1.28 | 3.78 8.38 1.44 | 2818 | tourne autour de +x, de 0 à 360° | 11 kg | bois | bois_gris, corde_alfa, fer_rouille |
| `cour_mur_axxam` | fixe | 0 0 0 | 1.25 10.93 -0.19 | 3.72 11.41 2.46 | 12770 | — | — | pierre | moellons_cour, pierre_meule |
| `cour_mur_est` | fixe | 0 0 0 | 7.17 3.90 -0.20 | 7.53 11.08 2.64 | 4896 | — | — | ciment | beton_coffre, ciment_use, cour_parpaing |
| `tessons_est` | fixe | 0 0 0 | 7.28 3.96 2.27 | 7.43 11.05 2.41 | 4048 | — | — | verre | verre_the, verre_vert, verre_vitre |
| `cour_mur_nord` | fixe | 0 0 0 | 3.70 11.06 -0.15 | 7.45 11.30 2.30 | 1108 | — | — | ciment | ciment_use, cour_parpaing |
| `tessons_nord` | fixe | 0 0 0 | 3.74 11.11 2.27 | 7.40 11.25 2.41 | 2596 | — | — | verre | verre_the, verre_vert, verre_vitre |
| `cour_mur_ouest` | fixe | 0 0 0 | 1.23 3.90 -0.15 | 1.38 11.10 2.86 | 12685 | — | — | ciment | brique_creuse, ciment_use, cour_crepi, cour_crepi_bas, platre_casse |
| `cour_mur_sud` | fixe | 0 0 0 | 1.25 3.86 -0.15 | 7.25 4.01 2.86 | 11543 | — | — | ciment | brique_creuse, ciment_use, cour_crepi, cour_crepi_bas, platre_casse |
| `cour_sol` | fixe | 0 0 0 | 1.22 4.52 -0.22 | 7.30 11.14 -0.08 | 12681 | — | — | terre | cour_terre, moellons_cour |
| `cour_trottoir` | fixe | 0 0 0 | 1.28 3.90 -0.20 | 7.24 4.97 -0.03 | 2897 | — | — | ciment | cour_dalle |
| `fil_linge` | fixe | 0 0 0 | 1.25 5.42 2.02 | 7.28 6.02 2.14 | 618 | — | — | métal | fer_rouille |
| `pinces_linge` | fixe | 0 0 0 | 2.01 5.48 1.99 | 6.66 5.98 2.16 | 1672 | — | — | bois | bois_gris, fer_rouille |
| `drap_linge_1` | libre | 3.524 5.578 1.294 | 3.08 5.46 0.47 | 3.97 5.70 2.12 | 9062 | — | 0,9 kg | tissu | drap_lave |
| `drap_linge_2` | libre | 5.651 5.801 1.292 | 5.08 5.68 0.54 | 6.22 5.93 2.05 | 9826 | — | 0,9 kg | tissu | drap_lave |
| `perche_linge` | libre | 4.183 5.919 0.982 | 4.04 5.70 -0.22 | 4.32 6.14 2.19 | 342 | — | 1,4 kg | bois | bois_gris |
| `robe_linge` | libre | 4.634 5.753 1.389 | 4.25 5.56 0.69 | 5.02 5.94 2.09 | 9740 | — | 0,5 kg | tissu | laine_rouge, robe_fleurie |
| `echelle` | libre | 2.300 10.280 -0.172 | 1.51 10.01 -0.18 | 2.33 10.55 3.50 | 2272 | — | 9 kg | bois | bois_gris, fer_rouille |
| `empreintes_cour` | fixe | 0 0 0 | 1.79 3.93 -0.19 | 4.60 5.75 -0.04 | 448 | — | — |  | empreintes_boue |
| `encadrement_salle_eau` | fixe | 0 0 0 | 5.60 3.60 -0.07 | 6.30 3.95 2.03 | 1340 | — | — | bois | bois_bleu, ciment_use, fer_rouille |
| `porte_salle_eau` | ouvrant | 5.650 3.894 0.045 | 5.64 3.84 0.05 | 6.24 3.91 1.97 | 3884 | tourne autour de +z, de 0 à 105° | 13 kg | bois | bois_bleu, fer_rouille |
| `fers_attente` | fixe | 0 0 0 | 0.81 -0.20 2.97 | 7.49 11.00 3.90 | 6336 | — | — | métal | beton_coffre, fer_rouille |
| `feuilles_mortes` | fixe | 0 0 0 | 1.27 4.89 -0.21 | 7.27 11.13 0.01 | 4176 | — | — | feuilles | feuilles_figue |
| `figuier` | fixe | 0 0 0 | 1.51 5.37 -0.77 | 8.64 12.43 5.67 | 20842 | — | — | bois | ecorce_vieux_figuier |
| `figuier_feuilles` | fixe | 0 0 0 | 0.80 4.64 -0.23 | 8.93 13.11 6.55 | 16688 | — | — | feuillage | feuilles_figue |
| `figuier_rameaux` | fixe | 0 0 0 | 1.00 4.86 -0.32 | 8.84 12.95 6.44 | 23769 | — | — | bois | ecorce_vieux_figuier |
| `figuier_barbarie` | fixe | 0 0 0 | 7.30 5.60 -0.35 | 8.35 8.49 3.19 | 15500 | — | — | plante | raquette |
| `flaque` | fixe | 0 0 0 | 4.14 5.36 -0.19 | 5.68 6.52 -0.16 | 252 | — | — | eau | boue_rive, eau_flaque |
| `four_pain` | fixe | 0 0 0 | 5.58 6.68 -0.22 | 7.11 8.03 0.90 | 14476 | — | — | terre | cendre_fine, charbon_bois, four_dome, moellons_cour, pierre_meule, suie |
| `porte_four` | libre | 5.703 6.973 0.012 | 5.61 6.79 -0.16 | 5.80 7.16 0.18 | 976 | — | 2,4 kg | métal | fer_rouille |
| `herbes_cour` | fixe | 0 0 0 | 1.28 4.80 -0.23 | 7.24 11.08 0.37 | 2620 | — | — |  | plantes_sauvages |
| `houe` | libre | 1.601 5.225 0.358 | 1.32 5.15 -0.13 | 1.88 5.30 0.85 | 692 | — | 1,7 kg | métal | bois_gris, fer_rouille |
| `peigne_olives` | libre | 1.498 5.336 0.545 | 1.28 5.17 -0.12 | 1.71 5.50 1.21 | 548 | — | 0,7 kg | bois | bois_gris |
| `pelle` | libre | 1.494 5.013 0.583 | 1.25 4.91 -0.16 | 1.74 5.12 1.32 | 1276 | — | 1,9 kg | métal | bois_gris, fer_rouille |
| `jerrycan_1` | libre | 1.600 9.420 0.094 | 1.42 9.29 -0.14 | 1.78 9.55 0.33 | 2882 | — | 18,5 kg | métal creux | fer_rouille, tole_verte |
| `jerrycan_2` | libre | 1.796 9.698 0.085 | 1.65 9.52 -0.15 | 1.94 9.88 0.32 | 2882 | — | 4,2 kg | métal creux | fer_rouille, tole_verte |
| `manivelle_puits` | libre | 2.105 0.178 0.722 | 1.95 0.11 0.70 | 2.26 0.25 0.74 | 2144 | — | 1,3 kg | métal | bois_fume, fer_rouille |
| `olives_renversees` | fixe | 0 0 0 | 1.89 7.07 -0.17 | 2.32 7.37 -0.14 | 2850 | — | — |  | olive_noire |
| `panier_olives` | libre | 1.600 7.720 0.031 | 1.37 7.50 -0.15 | 1.83 7.94 0.21 | 6776 | — | 9 kg | vannerie | alfa_tresse, corde_alfa, olive_noire |
| `panier_renverse` | libre | 1.878 7.271 0.076 | 1.66 7.05 -0.16 | 2.09 7.49 0.32 | 1970 | — | 1,2 kg | vannerie | alfa_tresse, corde_alfa |
| `sacs_ciment` | fixe | 0 0 0 | 6.41 4.10 -0.05 | 7.10 4.61 0.21 | 3000 | — | — | ciment | ciment_use, sac_papier |
| `tas_parpaings` | fixe | 0 0 0 | 6.95 3.91 -0.05 | 7.21 4.75 0.53 | 6250 | — | — | ciment | bloc_ciment |
| `parpaing_casse` | libre | 6.515 4.028 0.054 | 6.36 3.88 -0.04 | 6.67 4.18 0.15 | 1248 | — | 7 kg | ciment | bloc_ciment |
| `pelle_four` | libre | 7.056 8.193 0.848 | 6.90 8.04 -0.15 | 7.21 8.35 1.84 | 284 | — | 1,6 kg | bois | bois_gris, suie |
| `toit_terrasse` | fixe | 0 0 0 | -1.25 -0.35 2.86 | 7.55 11.08 3.02 | 4860 | — | — | ciment | beton_coffre, fer_rouille |
| `toit_tuiles` | fixe | 0 0 0 | -4.62 10.81 2.27 | 3.80 15.17 4.53 | 23841 | — | — | terre cuite | bois_gris, moellons_cour, tuile_canal |

Notes :

- `abri_pompe` : socle et murets.
- `pompe_cour` : tourne si : fusible en place, disjoncteur POMPE levé, axe dégrippé à l'huile, corps rempli d'eau par le bouchon.
- `axe_pompe` : tourne sans fin quand la pompe marche ; grippé au départ : le bidon d'huile de la cuisine le libère.
- `bouchon_amorcage` : se dévisse ; verser l'eau du seau pour amorcer.
- `pierres_tole` : elles tenaient la tôle ; quelqu'un les a ôtées.
- `tole_abri` : tôle ondulée posée sur les murets ; se relève contre le mur pour atteindre la pompe.
- `antenne_tele` : le câble part vers le salon ; il est coupé avant d'y arriver : la télévision s'allume quand même.
- `applique_cour` : s'allume quand le courant revient ; la seule lampe de la cour.
- `applique_cour_ampoule` : lumière au centre de l'ampoule.
- `applique_cour_verre` : verre seul.
- `plumes` : plumes de poule ; quelques-unes peuvent s'envoler.
- `poulailler` : grillage déchiré vers l'extérieur ; nid dans le compartiment de gauche : cachette.
- `auge_poules` : renversée quand on la pousse.
- `oeuf_nid` : un seul œuf, intact, encore tiède.
- `porte_poulailler` : charnières de cuir ; bat au vent.
- `bois_four` : bûches d'olivier ; les cinq du devant peuvent devenir libres.
- `billot` : billot entaillé.
- `hachette` : plantée dans le billot ; on peut la prendre.
- `boite_fusible` : flotte dans le seau ; contient fusible_cuisine.
- `boite_fusible_couvercle` : s'enlève.
- `fusible_cuisine` : dans la boîte ; va dans l'emplacement vide du tableau de la cuisine.
- `seau_puits` : au départ : 3,85 m plus bas, au ras de l'eau ; ici remonté à hauteur de main ; cinq litres d'eau, de quoi amorcer la pompe.
- `seau_puits_anse` : solidaire du seau.
- `seau_puits_eau` : disparaît quand on verse le seau dans la pompe.
- `bouteille_gaz_pleine` : à porter dans la cuisine, à la place de la vide ; le plombage rouge s'arrache.
- `lavoir` : bac à rincer et planche à laver ; l'eau s'écoule sur le trottoir.
- `robinet_lavoir` : laiton ; coule quand la pompe tourne.
- `brosse_lavoir` : brosse de chiendent, oubliée sur la planche.
- `robinet_lavoir_clef` : solidaire du robinet.
- `savon_lavoir` : savon de Marseille fendu.
- `brouette` : croûte de ciment au fond.
- `brouette_roue` : tourne sans fin ; solidaire de la brouette.
- `gonds_portail` : scellés dans les poteaux.
- `cadenas_portail` : neuf, brillant : quelqu'un a fermé la grille depuis peu ; à retirer quand le joueur a la clé.
- `chaine_portail` : passe entre les deux derniers barreaux.
- `portail_d` : s'ouvre vers la cour, une fois la chaîne ôtée.
- `portail_g` : s'ouvre vers la cour, une fois la chaîne ôtée.
- `cadenas_tombe` : le cadenas neuf, toujours fermé, tombé avec la chaîne.
- `chaine_portail_cassee` : remplace chaine_portail et cadenas_portail quand la hachette a frappé ; le maillon coupé est en deux morceaux, un à chaque bout.
- `chaine_chien` : nouée au figuier, tendue vers la maison ; physique de chaîne possible.
- `collier_chien` : bouclé, et vide : la bête n'a pas été détachée.
- `citerne_toit` : citerne galvanisée de 350 litres : elle alimente la cuisine et la salle d'eau.
- `tuyaux_cour` : aspiration dans le puits, refoulement jusqu'à la citerne du toit ; ruisselle quand la pompe tourne.
- `puits` : margelle, conduit de 4,5 m, poteaux ; passer sous la terre : cour_sol est percé.
- `puits_eau` : 3,4 m plus bas ; à remplacer si possible par une matière d'eau.
- `corde_puits` : partie pendante : l'allonger (échelle Z) quand le seau descend, jusqu'à 4,3 m.
- `treuil_puits` : tourne sans fin ; un tour remonte le seau de 45 cm ; la manivelle s'emmanche sur le carré à droite.
- `cour_mur_axxam` : face extérieure du mur d'entrée de l'axxam ; trois pierres saillantes servent d'échelons.
- `cour_mur_est` : mur de clôture et poteaux du portail.
- `tessons_est` : verre planté dans le mortier.
- `cour_mur_nord` : parpaings nus ; il en manque un au dernier rang.
- `tessons_nord` : verre planté dans le mortier : blesse si on grimpe.
- `cour_mur_ouest` : face extérieure du mur droit du couloir, avec l'appui de sa fenêtre.
- `cour_mur_sud` : face extérieure de la cuisine et de la salle d'eau.
- `cour_sol` : trou de 50 cm de rayon sous la margelle du puits.
- `cour_trottoir` : 10 cm sous le sol de la cuisine.
- `fil_linge` : fil de fer tendu entre deux murs.
- `pinces_linge` : pinces en bois.
- `drap_linge_1` : à simuler (tissu, vent faible) ; tenu par trois pinces.
- `drap_linge_2` : à simuler (tissu, vent faible).
- `perche_linge` : perche fourchue qui soutient le fil.
- `robe_linge` : robe de Nna Tassadit, tenue aux épaules par deux pinces ; à simuler avec un vent faible ; de loin, on croit voir quelqu'un.
- `echelle` : mène au toit-terrasse ; le septième barreau est cassé.
- `empreintes_cour` : à poser en décalque dans Unreal ; peut n'apparaître qu'après une étape de l'histoire.
- `encadrement_salle_eau` : dormant et seuil ; la salle d'eau vient ensuite.
- `porte_salle_eau` : s'ouvre vers la cour ; fermée au crochet, de l'extérieur.
- `fers_attente` : fers en attente d'un étage jamais construit.
- `feuilles_mortes` : bruit de pas différent dessus ; deux faces, découpe par l'alpha.
- `figuier` : le grand figuier : tronc et grosses branches ; il passe au-dessus des murs et des toits.
- `figuier_feuilles` : feuilles de novembre ; à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha.
- `figuier_rameaux` : branches fines ; à faire bouger à peine au vent.
- `figuier_barbarie` : dehors, contre le mur de clôture ; dépasse au-dessus des tessons, en contre-jour de la lune.
- `flaque` : plan d'eau immobile et sa rive de boue ; reflète le ciel ; à remplacer si possible par une matière d'eau.
- `four_pain` : creux : on peut y cacher un objet, au fond de la cendre.
- `porte_four` : plaque de tôle qui ferme la bouche ; ici posée contre le four.
- `herbes_cour` : touffes d'herbe et orties, cartes à deux faces ; sans collision ; vent léger possible.
- `houe` : aggelzim, la houe kabyle.
- `peigne_olives` : peigne pour la cueillette des olives.
- `pelle` : contre le mur.
- `jerrycan_1` : presque plein d'eau.
- `jerrycan_2` : vide.
- `manivelle_puits` : rangée dans le tiroir droit du buffet de la cuisine ; s'emmanche sur le carré du treuil, en (3.748, 8.30, 1.36), le long de X.
- `olives_renversees` : roulent sous le pied.
- `panier_olives` : plein.
- `panier_renverse` : renversé.
- `sacs_ciment` : durcis par la pluie : une seule masse.
- `tas_parpaings` : empilement ; la trémie du bas peut cacher un objet.
- `parpaing_casse` : on peut le pousser.
- `pelle_four` : pelle à enfourner.
- `toit_terrasse` : dalle au-dessus du couloir, de la cuisine et de la salle d'eau ; débord de 30 à 55 cm sur la cour.
- `toit_tuiles` : pan avant du toit de l'axxam, au-dessus de axxam_toit_avant : cacher la peau unie « couverture » de ce fichier si elle dépasse.

## Chambre de Nna Tassadit

`game/assets/models/chambre/` : 115 fichiers, 399 341 triangles (sans les pièces de rechange : 44618). Limites et origines en mètres, axes de Blender, repère de la maison, à gauche du couloir : x de -5,35 à -1,15, y de 7,80 à 10,85, sol à z = 0, plafond à 2,85 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `fil_plafond_chambre` | fixe | 0 0 0 | -3.20 9.32 2.84 | -1.16 9.33 2.85 | 2641 | — | — | métal | fer_rouille, noir_use |
| `plafonnier_chambre` | fixe | 0 0 0 | -3.30 9.27 2.29 | -3.20 9.38 2.85 | 2856 | — | 0,4 kg | porcelaine | laiton, noir_use, porcelaine |
| `abat_jour_chambre` | libre | -3.250 9.325 2.850 | -3.45 9.13 2.20 | -3.05 9.52 2.32 | 3817 | — | 0,8 kg | verre | porcelaine |
| `ampoule_chambre` | libre | -3.250 9.325 2.260 | -3.28 9.30 2.22 | -3.22 9.35 2.30 | 3181 | — | 0,03 kg | verre | ampoule_poudree |
| `armoire` | fixe | 0 0 0 | -4.88 10.24 0.00 | -3.32 10.86 2.24 | 11716 | — | 96 kg | bois creux | bois_blanc, laiton, noyer_use, noyer_verni |
| `armoire_double_fond` | ouvrant | -3.905 10.813 0.322 | -4.40 10.35 0.31 | -3.41 10.82 0.33 | 140 | tourne autour de +x, de 0 à -62° | 2,4 kg | bois | bois_blanc, noir_use |
| `armoire_porte_c` | ouvrant | -4.397 10.288 1.114 | -4.40 10.24 0.34 | -3.80 10.31 1.89 | 2576 | tourne autour de +z, de 0 à -100° | 16 kg | bois | bois_blanc, laiton, noir_use, noyer_verni |
| `armoire_porte_d` | ouvrant | -3.411 10.316 1.114 | -3.77 10.31 0.34 | -3.41 10.34 1.89 | 3799 | tourne autour de +z, de 0 à 105° | 7 kg | bois | laiton, noir_use, noyer_verni |
| `armoire_porte_g` | ouvrant | -4.789 10.316 1.114 | -4.79 10.31 0.34 | -4.43 10.34 1.89 | 3798 | tourne autour de +z, de 0 à -105° | 7 kg | bois | laiton, noir_use, noyer_verni |
| `armoire_tiroir` | ouvrant | -4.100 10.286 0.230 | -4.40 10.26 0.15 | -3.80 10.81 0.31 | 3394 | glisse le long de -y, de 0 à 36 cm | 4 kg | bois | bois_blanc, laiton, noyer_verni |
| `glace_armoire` | ouvrant | -4.397 10.288 1.114 | -4.32 10.30 0.41 | -3.88 10.30 1.82 | 73 | tourne autour de +z, de 0 à -100° | 4 kg | verre | glace_armoire |
| `fenetre_chambre` | fixe | 0 0 0 | -5.52 9.35 0.96 | -5.32 10.31 2.12 | 304 | — | — | bois | bois_creme, granito_coule |
| `battant_chambre_d` | ouvrant | -5.425 10.254 1.558 | -5.46 9.83 1.04 | -5.42 10.26 2.07 | 996 | tourne autour de +z, de 0 à 95° | 4,5 kg | bois | bois_creme, fer_rouille, verre_vitre |
| `battant_chambre_g` | ouvrant | -5.425 9.406 1.558 | -5.46 9.40 1.04 | -5.38 9.86 2.07 | 1956 | tourne autour de +z, de 0 à -95° | 4,5 kg | bois | bois_creme, fer_rouille, verre_vitre |
| `persienne_d` | ouvrant | -5.599 10.294 1.558 | -5.61 9.77 1.00 | -5.55 10.30 2.12 | 4268 | tourne autour de +z, de 0 à -95° | 7 kg | bois | bois_bleu, fer_rouille |
| `persienne_g` | ouvrant | -5.599 9.366 1.558 | -5.61 9.36 1.00 | -5.56 9.83 2.12 | 3424 | tourne autour de +z, de 0 à 95° | 7 kg | bois | bois_bleu, fer_rouille |
| `boite_billets` | libre | -3.500 10.730 0.159 | -3.57 10.66 0.12 | -3.43 10.80 0.19 | 640 | — | 0,2 kg | tôle | boites_fer |
| `boite_billets_couvercle` | ouvrant | -3.500 10.730 0.182 | -3.58 10.65 0.18 | -3.42 10.81 0.20 | 1120 | glisse le long de +z, de 0 à 16 cm | 0,05 kg | tôle | boites_fer |
| `cahier_nna` | libre | -3.616 10.505 0.152 | -3.72 10.38 0.15 | -3.51 10.63 0.15 | 224 | — | 0,12 kg | papier | cahier_nna, corail |
| `foulard_cachette` | libre | -3.608 10.505 0.141 | -3.80 10.33 0.13 | -3.42 10.68 0.16 | 4076 | — | 0,08 kg | tissu | amendil |
| `boite_coraline` | libre | -5.167 9.375 0.676 | -5.20 9.33 0.66 | -5.14 9.42 0.69 | 12 | — | 0,05 kg | carton | papiers_chambre |
| `boite_serenol` | libre | -5.170 9.370 0.650 | -5.20 9.32 0.64 | -5.14 9.42 0.66 | 12 | — | 0,03 kg | carton | papiers_chambre |
| `lunettes` | libre | -5.024 9.358 0.659 | -5.05 9.30 0.64 | -4.99 9.42 0.68 | 2652 | — | 0,03 kg | métal | coton_file, laiton, verre_vitre |
| `ordonnance` | libre | -5.100 9.425 0.646 | -5.17 9.35 0.64 | -5.03 9.50 0.65 | 308 | — | 0,003 kg | papier | papiers_chambre |
| `verre_eau` | libre | -5.190 9.573 0.690 | -5.22 9.54 0.64 | -5.16 9.61 0.74 | 1218 | — | 0,17 kg | verre | verre_the |
| `verre_eau_niveau` | libre | -5.190 9.573 0.700 | -5.22 9.54 0.70 | -5.16 9.60 0.70 | 84 | — | 0,02 kg | eau | eau_flaque |
| `cuvette_eau` | fixe | 0 0 0 | -2.63 7.91 0.92 | -2.35 8.18 0.92 | 240 | — | — |  | eau_flaque |
| `broc` | libre | -2.500 8.031 1.026 | -2.58 7.94 0.88 | -2.42 8.12 1.17 | 6026 | — | 0,9 kg | tôle | email_blanc, email_bleu |
| `cuvette` | libre | -2.490 8.048 0.918 | -2.69 7.85 0.87 | -2.29 8.24 0.96 | 4928 | — | 0,7 kg | tôle | email_blanc, email_bleu |
| `patere` | fixe | 0 0 0 | -2.31 10.75 1.67 | -1.45 10.85 1.80 | 3068 | — | 2 kg | bois | fer_laque, fer_rouille, noir_use, noyer_use, porcelaine |
| `burnous` | libre | -1.990 10.759 1.786 | -2.23 10.56 0.33 | -1.75 10.85 1.79 | 28011 | — | 2,2 kg | tissu | laine_burnous, soie_burnous |
| `canne_nna` | libre | -1.618 10.805 0.831 | -1.67 10.78 0.01 | -1.56 10.83 1.65 | 919 | — | 0,4 kg | bois | bois_vieux, caoutchouc |
| `cahier_ouvert` | rechange | 0 0 0 | -3.80 10.39 0.15 | -3.43 10.64 0.16 | 180 | — | 0,12 kg | papier | cahier_nna |
| `chaise_chambre` | libre | -2.620 10.441 0.460 | -2.90 10.14 0.00 | -2.34 10.74 0.92 | 10551 | — | 3,4 kg | bois | bois_verni, paille |
| `fouta_chaise` | libre | -2.706 10.622 0.717 | -2.85 10.52 0.55 | -2.56 10.73 0.88 | 3946 | — | 0,4 kg | tissu | fouta_rayee |
| `chambre_mur_axxam` | fixe | 0 0 0 | -5.35 10.84 0.00 | -1.15 11.05 2.85 | 4784 | — | — | plâtre | chambre_bas, chambre_haut, ciment_rouge, moellons, platre_casse |
| `chambre_mur_couloir` | fixe | 0 0 0 | -1.16 7.80 0.00 | -1.12 10.85 2.85 | 3882 | — | — | plâtre | brique_creuse, chambre_bas, chambre_haut, ciment_rouge, platre_casse |
| `chambre_mur_fenetre` | fixe | 0 0 0 | -5.60 7.80 0.00 | -5.34 10.85 2.85 | 4062 | — | — | plâtre | brique_creuse, chambre_bas, chambre_haut, ciment_rouge, platre_casse |
| `chambre_mur_salon` | fixe | 0 0 0 | -5.35 7.77 0.00 | -1.15 7.82 2.85 | 5004 | — | — | plâtre | brique_creuse, chambre_bas, chambre_haut, ciment_rouge, fer_rouille, platre_casse |
| `chambre_plafond` | fixe | 0 0 0 | -5.35 7.80 2.84 | -1.15 10.85 3.02 | 5304 | — | — | plâtre | brique_creuse, fer_rouille, platre_casse, salon_plafond |
| `chambre_sol` | fixe | 0 0 0 | -5.35 7.80 -0.12 | -1.15 10.85 0.00 | 4594 | — | — | ciment | ciment_rouge, platre_casse |
| `cheveux_peigne` | fixe | 0 0 0 | -2.71 8.21 0.65 | -2.52 8.32 0.88 | 3280 | — | — |  | noir_use |
| `peigne` | libre | -2.599 8.241 0.873 | -2.67 8.21 0.87 | -2.52 8.27 0.88 | 1276 | — | 0,05 kg | os | os_vieux |
| `cintre_vide` | libre | -3.580 10.589 1.777 | -3.65 10.42 1.62 | -3.52 10.74 1.80 | 318 | — | 0,15 kg | bois | bois_vieux, fer_rouille |
| `robe_fete_1` | libre | -4.315 10.589 1.777 | -4.41 10.36 0.55 | -4.21 10.82 1.80 | 4569 | — | 0,8 kg | tissu | bois_vieux, fer_rouille, laine_rouge, robe_fete |
| `robe_fete_2` | libre | -4.025 10.589 1.777 | -4.11 10.35 0.53 | -3.92 10.82 1.80 | 4569 | — | 0,8 kg | tissu | bois_vieux, fer_rouille, laine_rouge, robe_fete |
| `robe_maison` | libre | -4.205 10.589 1.777 | -4.30 10.35 0.58 | -4.12 10.82 1.80 | 4569 | — | 0,8 kg | tissu | bois_vieux, fer_rouille, laine_rouge, robe_fleurie |
| `robe_maison_2` | libre | -3.770 10.589 1.777 | -3.86 10.35 0.60 | -3.67 10.82 1.80 | 4570 | — | 0,8 kg | tissu | bois_vieux, fer_rouille, laine_rouge, robe_fleurie |
| `robe_velours` | libre | -3.900 10.589 1.777 | -4.00 10.36 0.50 | -3.80 10.82 1.80 | 3900 | — | 0,8 kg | tissu | bois_vieux, fer_rouille, velours_uni |
| `cle_moulin` | rechange | -3.570 7.810 1.722 | -3.60 7.80 1.54 | -3.53 7.82 1.72 | 3528 | — | 0,35 kg | fer | bois_vieux, fer_rouille, laine_rouge, noir_use |
| `coffret_bijoux` | libre | -2.855 8.078 0.891 | -2.97 7.99 0.87 | -2.74 8.17 0.91 | 1628 | — | 0,6 kg | bois | cedre, velours_uni |
| `coffret_bijoux_couvercle` | ouvrant | -2.870 8.010 0.915 | -2.97 7.99 0.91 | -2.74 8.17 0.93 | 432 | tourne autour de (-0.98 0.22 0.00), de 0 à -102° | 0,2 kg | bois | cedre, velours_uni |
| `collier_corail` | libre | -2.850 8.107 0.882 | -2.90 8.08 0.88 | -2.79 8.13 0.89 | 2944 | — | 0,05 kg | métal | argent_use, corail |
| `fibules` | libre | -2.859 8.080 0.883 | -2.92 8.03 0.88 | -2.80 8.13 0.89 | 5470 | — | 0,12 kg | métal | argent_emaille, argent_use, corail |
| `commode` | fixe | 0 0 0 | -3.03 7.82 0.00 | -2.02 8.29 0.97 | 7940 | — | 62 kg | bois creux | bois_blanc, marbre_gris, noyer_verni |
| `commode_tiroir_b` | ouvrant | -2.525 8.273 0.273 | -2.96 7.86 0.16 | -2.09 8.29 0.39 | 3053 | glisse le long de +y, de 0 à 32 cm | 3 kg | bois | bois_blanc, laiton, noir_use, noyer_verni |
| `commode_tiroir_hd` | ouvrant | -2.751 8.273 0.737 | -2.96 7.86 0.66 | -2.54 8.29 0.81 | 1224 | glisse le long de +y, de 0 à 30 cm | 1,2 kg | bois | bois_blanc, laiton, noyer_verni |
| `commode_tiroir_hg` | ouvrant | -2.299 8.273 0.737 | -2.51 7.86 0.66 | -2.09 8.29 0.81 | 1224 | glisse le long de +y, de 0 à 30 cm | 1,2 kg | bois | bois_blanc, laiton, noyer_verni |
| `commode_tiroir_m` | ouvrant | -2.525 8.273 0.525 | -2.96 7.86 0.41 | -2.09 8.29 0.64 | 3053 | glisse le long de +y, de 0 à 32 cm | 3 kg | bois | bois_blanc, laiton, noir_use, noyer_verni |
| `couloir_mur_g_ouvert` | rechange | 0 0 0 | -1.16 0.00 -0.01 | -0.94 11.06 2.85 | 1548 | — | — | plâtre | mur_c |
| `couloir_plinthe_g_ouverte` | rechange | 0 0 0 | -0.95 0.00 0.00 | -0.93 11.00 0.10 | 324 | — | — | bois | bois_vieux |
| `couverture_lit` | fixe | 0 0 0 | -4.34 7.89 0.22 | -3.28 9.26 0.71 | 14000 | — | 4 kg | tissu | couverture_laine |
| `descente_lit` | libre | -4.061 9.727 0.017 | -4.81 9.33 0.00 | -3.31 10.13 0.04 | 9000 | — | 1,6 kg | tissu | coton_file, tapis_brun |
| `drap_glace` | libre | -4.085 10.319 1.215 | -4.68 10.19 0.18 | -3.49 10.45 2.25 | 10300 | — | 1 kg | tissu | drap_lave |
| `drap_lit` | fixe | 0 0 0 | -5.22 7.92 0.42 | -3.35 9.20 0.64 | 11500 | — | 0,9 kg | tissu | drap_lave |
| `drap_tombe` | rechange | 0 0 0 | -4.42 9.41 0.01 | -3.33 10.10 0.23 | 15684 | — | 1 kg | tissu | drap_lave |
| `eau_fleur_oranger` | libre | -2.135 8.013 0.958 | -2.17 7.98 0.87 | -2.10 8.04 1.05 | 2525 | — | 0,4 kg | verre | eau_flaque, ecorce_olivier, papiers_chambre, verre_the |
| `henne` | libre | -2.105 8.118 0.910 | -2.14 8.09 0.87 | -2.07 8.15 0.95 | 12 | — | 0,1 kg | carton | papiers_chambre |
| `henne_coupelle` | libre | -2.190 8.178 0.877 | -2.24 8.13 0.87 | -2.14 8.22 0.89 | 1156 | — | 0,08 kg | verre | porcelaine, terre_four |
| `parfum_jasmin` | libre | -2.225 8.078 0.920 | -2.25 8.06 0.87 | -2.20 8.09 0.97 | 526 | — | 0,15 kg | verre | cire_use, laiton, papiers_chambre, verre_the |
| `encadrement_chambre` | fixe | 0 0 0 | -1.18 8.96 -0.04 | -0.92 9.94 2.13 | 7148 | — | — | bois | bois_peint, fer_rouille, noir_use, pierre |
| `forme_couverte` | rechange | 0 0 0 | -5.21 7.93 0.22 | -3.36 9.23 1.06 | 23352 | — | — | tissu | couverture_laine |
| `foulard_lit` | libre | -3.289 9.163 0.612 | -3.35 9.06 0.40 | -3.23 9.27 0.83 | 5832 | — | 0,12 kg | tissu | amendil, cordon, laine_rouge, noir_use |
| `gravats_chambre` | fixe | 0 0 0 | -5.31 7.85 0.00 | -1.72 10.72 0.03 | 2125 | — | 0,8 kg | gravier | platre_casse |
| `interrupteur_chambre` | fixe | 0 0 0 | -1.18 8.82 1.16 | -1.15 9.33 2.84 | 4284 | — | — | porcelaine | email_jauni, fer_rouille, laiton, noir_use |
| `interrupteur_chambre_levier` | ouvrant | -1.174 8.860 1.200 | -1.19 8.86 1.20 | -1.17 8.86 1.21 | 176 | tourne autour de +y, de 0 à -50° | 0,01 kg | porcelaine | email_jauni |
| `lettres_valise` | libre | -3.700 8.621 0.025 | -3.78 8.53 0.01 | -3.62 8.71 0.04 | 1182 | — | 0,1 kg | papier | laine_rouge, papiers_chambre |
| `lit_fer` | fixe | 0 0 0 | -5.28 7.88 0.00 | -3.29 9.17 1.39 | 14226 | — | 42 kg | métal | fer_laque, laiton, noir_use |
| `pommeau_lit` | libre | -3.315 9.145 0.886 | -3.34 9.12 0.83 | -3.29 9.17 0.92 | 772 | — | 0,18 kg | laiton | laiton |
| `mains_glace` | rechange | 0 0 0 | -4.34 10.28 0.94 | -3.86 10.28 1.46 | 2 | — | — | bois | mains_glace |
| `matelas` | fixe | 0 0 0 | -5.24 7.89 0.44 | -3.33 9.16 0.63 | 10500 | — | 14 kg | tissu | coton_file, toile_matelas |
| `mercerie` | ouvrant | -2.299 8.273 0.737 | -2.45 7.98 0.67 | -2.13 8.18 0.72 | 7412 | glisse le long de +y, de 0 à 30 cm | 0,4 kg | bois | acier_bleui, bois_blanc, carton, corail, cordon, coton_file, email_blanc, email_bleu, laine_rouge, laiton, noir_use, os_vieux, velours_uni |
| `napperon` | fixe | 0 0 0 | -2.83 7.90 0.83 | -2.22 8.31 0.87 | 2106 | — | — | tissu | dentelle |
| `oreiller` | libre | -4.846 8.617 0.783 | -5.13 8.33 0.63 | -4.56 8.90 0.93 | 6319 | — | 0,8 kg | tissu | coton_file, drap_lave |
| `traversin` | libre | -5.095 8.534 0.711 | -5.20 7.97 0.64 | -4.99 9.10 0.79 | 4680 | — | 1,2 kg | tissu | drap_lave |
| `pantoufle_d` | libre | -4.204 9.485 0.028 | -4.26 9.36 -0.01 | -4.15 9.61 0.06 | 2960 | — | 0,12 kg | tissu | cordon, laine_ballot, velours_uni |
| `pantoufle_g` | libre | -4.310 9.470 0.028 | -4.36 9.34 -0.01 | -4.26 9.60 0.06 | 2960 | — | 0,12 kg | tissu | cordon, laine_ballot, velours_uni |
| `photo_datee` | libre | -2.737 7.877 0.931 | -2.78 7.86 0.87 | -2.69 7.89 0.99 | 32 | — | 0,01 kg | papier | tirage_date |
| `pile_linge_1` | libre | -4.612 10.535 0.453 | -4.78 10.35 0.33 | -4.44 10.72 0.58 | 872 | — | 1,5 kg | tissu | couverture_laine |
| `pile_linge_2` | libre | -4.606 10.534 0.720 | -4.77 10.36 0.63 | -4.44 10.71 0.81 | 2360 | — | 1,5 kg | tissu | drap, drap_lave |
| `pile_linge_3` | libre | -4.605 10.542 0.984 | -4.78 10.36 0.93 | -4.43 10.72 1.04 | 1504 | — | 1,5 kg | tissu | amendil, fouta_rayee, vichy_rouge |
| `pile_linge_4` | libre | -4.606 10.551 1.274 | -4.78 10.37 1.23 | -4.43 10.73 1.32 | 872 | — | 1,5 kg | tissu | drap_lave, tissage_axxam |
| `pile_linge_5` | libre | -4.614 10.540 1.553 | -4.77 10.39 1.53 | -4.45 10.69 1.58 | 376 | — | 1,5 kg | tissu | jute |
| `savons_armoire` | libre | -4.624 10.492 1.351 | -4.72 10.40 1.32 | -4.53 10.58 1.38 | 888 | — | 0,7 kg | mou | bois_vieux, cire_use |
| `planche_clouee_b` | libre | -0.917 9.460 1.145 | -0.93 8.79 1.04 | -0.87 10.13 1.25 | 1222 | — | 1,4 kg | bois | bois_gris, fer_rouille |
| `planche_clouee_h` | libre | -0.918 9.450 1.478 | -0.93 8.83 1.39 | -0.87 10.07 1.57 | 1222 | — | 1,4 kg | bois | bois_gris, fer_rouille |
| `poele` | fixe | 0 0 0 | -1.75 7.87 0.00 | -1.28 8.34 0.73 | 8312 | — | 38 kg | tôle | bakelite, chrome, email_blanc, email_brun, fonte_grasse, laiton, noir_use |
| `poele_tuyau` | fixe | 0 0 0 | -1.72 7.89 0.72 | -1.49 8.20 2.85 | 3032 | — | 6 kg | tôle | fer_rouille, fonte_grasse, tole_noire |
| `porte_chambre` | ouvrant | -1.164 9.855 1.040 | -1.22 9.04 0.01 | -1.06 9.86 2.05 | 7928 | tourne autour de +z, de 0 à -100° | 26 kg | bois | bois_peint, fer_rouille, noir_use |
| `reveil` | libre | -5.066 9.522 0.708 | -5.10 9.47 0.64 | -5.03 9.57 0.78 | 7799 | — | 0,32 kg | métal | chrome, email_vert, laiton, papiers_chambre |
| `reveil_aiguille_heures` | ouvrant | -5.050 9.522 0.694 | -5.05 9.51 0.69 | -5.05 9.54 0.70 | 132 | tourne autour de (0.98 0.16 0.10), de 0 à 360° | 0,001 kg | métal | laiton, noir_use |
| `reveil_aiguille_minutes` | ouvrant | -5.049 9.522 0.694 | -5.05 9.51 0.69 | -5.05 9.56 0.70 | 132 | tourne autour de (0.98 0.16 0.10), de 0 à 360° | 0,001 kg | métal | laiton, noir_use |
| `reveil_vitre` | libre | -5.046 9.522 0.694 | -5.05 9.48 0.65 | -5.04 9.57 0.74 | 330 | — | 0,01 kg | verre | verre_vitre |
| `rideau_dentelle_d` | fixe | 0 0 0 | -5.32 9.93 0.63 | -5.23 10.42 2.29 | 3570 | — | — | tissu | dentelle, laiton |
| `rideau_dentelle_g` | fixe | 0 0 0 | -5.30 9.22 0.79 | -5.23 9.81 2.29 | 3716 | — | — | tissu | dentelle, laiton |
| `tringle_chambre` | fixe | 0 0 0 | -5.35 9.13 2.26 | -5.25 10.59 2.31 | 1692 | — | — | métal | laiton |
| `sel_seuil` | fixe | 0 0 0 | -1.44 9.03 0.00 | -1.21 9.87 0.01 | 8400 | — | — | gravier | gros_sel |
| `sommier` | fixe | 0 0 0 | -5.24 7.92 0.40 | -3.33 9.13 0.43 | 11700 | — | — | métal | fer_rouille |
| `table_nuit` | fixe | 0 0 0 | -5.28 9.26 0.00 | -4.93 9.63 0.64 | 3464 | — | 13 kg | bois creux | bois_blanc, laiton, marbre_gris, noyer_verni |
| `table_nuit_porte` | ouvrant | -4.950 9.302 0.294 | -4.98 9.30 0.12 | -4.93 9.59 0.47 | 3780 | tourne autour de +z, de 0 à -105° | 1,1 kg | bois | laiton, noir_use, noyer_verni |
| `table_nuit_tiroir` | ouvrant | -4.941 9.445 0.548 | -5.23 9.30 0.49 | -4.92 9.59 0.60 | 1528 | glisse le long de +x, de 0 à 21 cm | 1 kg | bois | bois_blanc, laiton, noyer_verni |
| `toiles_araignee` | fixe | 0 0 0 | -5.35 7.81 1.62 | -1.16 10.85 2.85 | 516 | — | — |  | toile_araignee |
| `valise` | libre | -3.659 8.520 0.062 | -3.90 8.19 0.00 | -3.42 8.85 0.12 | 1890 | — | 3,2 kg | carton | carton_valise, cuir_use, fer_rouille, laiton, papiers_chambre |
| `valise_couvercle` | ouvrant | -3.869 8.499 0.119 | -3.89 8.19 0.12 | -3.44 8.85 0.19 | 852 | tourne autour de (-0.10 1.00 0.00), de 0 à -98° | 0,9 kg | carton | carton_valise, fer_rouille, laiton, papiers_chambre |
| `valise_sangles` | libre | -3.663 8.523 0.097 | -3.88 8.38 0.00 | -3.45 8.66 0.20 | 896 | — | 0,2 kg | cuir | cuir_use, laiton |

Notes :

- `plafonnier_chambre` : le fil peut se balancer.
- `abat_jour_chambre` : opaline ; se balance avec le fil.
- `ampoule_chambre` : grillée.
- `armoire` : penderie à droite et au milieu, étagères à gauche, tiroir en bas ; un plancher se soulève sous les robes.
- `armoire_double_fond` : plancher de la penderie : se soulève par le trou du fond, 19 cm de cache dessous à droite du tiroir.
- `armoire_porte_c` : porte à glace, clé sur la serrure.
- `armoire_porte_d` : devant la penderie.
- `armoire_porte_g` : devant les étagères.
- `armoire_tiroir` : grand tiroir du bas.
- `glace_armoire` : solidaire de armoire_porte_c ; pièce à part pour y brancher le vrai reflet (Planar Reflection ou seconde pièce).
- `fenetre_chambre` : dormant et appui.
- `battant_chambre_d` : s'ouvre vers la chambre ; vitres : matériau verre_vitre.
- `battant_chambre_g` : s'ouvre vers la chambre ; vitres : matériau verre_vitre.
- `persienne_d` : s'ouvre vers dehors ; lames manquantes d'origine : la lune passe par là.
- `persienne_g` : s'ouvre vers dehors ; lames manquantes d'origine : la lune passe par là.
- `boite_billets_couvercle` : se soulève.
- `cahier_nna` : objet à trouver : cahier fermé ; à lire avec cahier_nna_ouvert.
- `boite_coraline` : gouttes pour le coeur ; posée sur l'autre boîte.
- `lunettes` : branches repliées, une charnière réparée au fil.
- `ordonnance` : datée du 12 novembre 1989 ; écriture illisible.
- `verre_eau_niveau` : surface de l'eau, voilée de poussière ; solidaire du verre.
- `cuvette_eau` : eau : transparence, reflet, rides légères ; quelques cheveux dessus.
- `broc` : dans la cuvette ; il manque de l'émail au bec.
- `burnous` : burnous de laine blanche, capuche dressée ; de loin, dans le noir, on croit voir quelqu'un.
- `canne_nna` : canne d'olivier ; on l'entendait la nuit dans le couloir.
- `cahier_ouvert` : cahier_nna ouvert, à montrer au joueur quand il le lit : deux dessins.
- `chaise_chambre` : chaise de paille.
- `fouta_chaise` : fouta posée sur le dossier.
- `chambre_mur_axxam` : adossé au vieux mur de l'axxam : la pierre apparaît sous le plâtre.
- `chambre_mur_couloir` : face côté chambre du mur gauche du couloir ; percer ce mur de y = 9,02 à 9,88, sur 2,08 m de haut.
- `chambre_mur_fenetre` : ouverture de la fenêtre comprise.
- `chambre_mur_salon` : deux clous nus : des cadres ont été décrochés.
- `chambre_plafond` : ferraille visible au-dessus du poêle.
- `chambre_sol` : d'une seule pièce.
- `cheveux_peigne` : cheveux noirs, trop longs : tombent devant le tiroir.
- `cintre_vide` : cintre vide : manque une robe ; peut encore se balancer quand on ouvre.
- `robe_fete_1` : robe de fête à galons ; glisse et se balance sur la tringle.
- `robe_fete_2` : robe de fête, plus usée ; glisse et se balance sur la tringle.
- `robe_maison` : robe de tous les jours ; glisse et se balance sur la tringle.
- `robe_maison_2` : robe de tous les jours ; glisse et se balance sur la tringle.
- `robe_velours` : velours, à peine portée ; glisse et se balance sur la tringle.
- `cle_moulin` : clé du moulin, à prendre (devient libre une fois prise) ; n'existe d'abord que dans le miroir : le clou est nu quand on le regarde en face.
- `fibules` : paire de fibules et leur chaîne.
- `commode` : dessus de marbre gris ; quatre tiroirs qui s'ouvrent.
- `commode_tiroir_b` : coince : à ouvrir en deux temps.
- `commode_tiroir_hd` : petits papiers.
- `commode_tiroir_hg` : mercerie.
- `commode_tiroir_m` : bas, châles.
- `couloir_mur_g_ouvert` : remplace le mur gauche du couloir : même mur, percé en plus pour la porte de la chambre (y 9,02 à 9,88, hauteur 2,08).
- `couloir_plinthe_g_ouverte` : remplace la plinthe gauche du couloir, coupée de chaque côté de la porte.
- `couverture_lit` : laine tissée, rejetée vers le pied ; tissu simulable.
- `descente_lit` : un coin retourné.
- `drap_glace` : voile la glace ; à tirer (fait place à drap_tombe) ; tant qu'il est là, les trois portes restent fermées.
- `drap_lit` : empreinte du corps.
- `drap_tombe` : drap_glace une fois tiré, en tas devant l'armoire.
- `henne_coupelle` : reste de henné en poudre.
- `parfum_jasmin` : bouchon à facettes.
- `encadrement_chambre` : cache les bords du trou à percer dans le mur du couloir : y de 9,02 à 9,88, 2,08 m de haut.
- `forme_couverte` : sans oreiller (retirer la pièce « oreiller » du reflet) ; visible seulement dans le miroir de l'armoire : y remplace couverture_lit. Quelqu'un est couché, visage couvert.
- `foulard_lit` : foulard noir à franges, noué au montant.
- `gravats_chambre` : crisse sous les pas.
- `interrupteur_chambre_levier` : bascule ; l'ampoule est grillée.
- `lettres_valise` : dans la valise ; paquet de lettres de France.
- `lit_fer` : on peut se cacher dessous : 36 cm sous les ressorts.
- `pommeau_lit` : se dévisse : le montant du lit est creux.
- `mains_glace` : buée de deux mains sur la glace, côté reflet ; à montrer après la chute du drap ; solidaire de armoire_porte_c.
- `matelas` : le creux de son corps y est resté.
- `mercerie` : solidaire de commode_tiroir_hg : même axe, même course.
- `napperon` : dentelle au crochet : alpha, deux faces.
- `oreiller` : creux de la tête, quelques cheveux blancs très longs.
- `pantoufle_d` : bout vers la chambre.
- `pantoufle_g` : bout vers la chambre ; dans le miroir, elles sont tournées vers le lit.
- `photo_datee` : objet à trouver : à retourner, la date est au dos (21 nov. 1959).
- `pile_linge_1` : couvertures de laine.
- `pile_linge_2` : draps du trousseau.
- `pile_linge_3` : foutas, foulard, torchons.
- `pile_linge_4` : tenture tissée et drap.
- `pile_linge_5` : vieux sac de jute.
- `savons_armoire` : savon à l'huile d'olive, mis entre les draps.
- `planche_clouee_b` : clouée sur l'encadrement, côté couloir : à arracher avec un outil (la hachette de la cour).
- `planche_clouee_h` : clouée sur l'encadrement, côté couloir : à arracher avec un outil (la hachette de la cour).
- `poele` : poêle à mazout, froid.
- `poele_tuyau` : traverse le plafond ; un bruit peut y descendre.
- `porte_chambre` : condamnée par deux planches clouées côté couloir ; s'ouvre vers la chambre.
- `reveil` : arrêté à 3 h 15 ; remontoir et sonnerie.
- `reveil_aiguille_heures` : tourne autour du centre du cadran ; aiguille livrée à 3 h 15.
- `reveil_aiguille_minutes` : tourne autour du centre du cadran ; aiguille livrée à 3 h 15.
- `reveil_vitre` : solidaire du réveil ; à enlever si on règle l'heure.
- `rideau_dentelle_d` : dentelle découpée par l'alpha, deux faces ; tissu simulable, tenu en haut.
- `rideau_dentelle_g` : dentelle découpée par l'alpha, deux faces ; tissu simulable, tenu en haut.
- `sel_seuil` : ligne de sel posée côté chambre : elle enferme au lieu de protéger ; déjà rompue par une trace de pied.
- `sommier` : grince : un son pour qui s'assoit ou se cache dessous.
- `table_nuit` : un tiroir, une niche fermée avec étagère.
- `table_nuit_tiroir` : tiroir.
- `toiles_araignee` : alpha, deux faces, sans collision.
- `valise` : vide ou à remplir : 58 × 36 × 17 cm ; glissée sous le pied du lit.
- `valise_couvercle` : solidaire de la valise ; à ouvrir une fois la valise tirée de sous le lit.
- `valise_sangles` : à retirer pour ouvrir la valise.

## Salle d'eau

`game/assets/models/salle_eau/` : 67 fichiers, 291 733 triangles (sans les pièces de rechange : 40278). Limites et origines en mètres, axes de Blender, repère de la maison, au fond de la cour à droite : x de 4,76 à 7,05, y de 1,55 à 3,60, sol à z = 0 en pente vers la grille, plafond à 2,80 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `baignoire` | fixe | 0 0 0 | 5.51 1.58 0.00 | 7.02 2.29 0.60 | 13778 | — | 95 kg | fonte | email_bain, fonte_bain, laiton, noir_use |
| `eau_baignoire` | fixe | 0 0 0 | 5.58 1.65 0.44 | 6.91 2.22 0.44 | 448 | — | — | eau | eau_noire |
| `bouchon_bain` | libre | 5.687 1.935 0.300 | 5.59 1.91 0.11 | 5.79 1.96 0.49 | 1908 | — | 0,08 kg | caoutchouc | caoutchouc, laiton |
| `eau_baignoire_basse` | rechange | 0 0 0 | 5.63 1.69 0.20 | 6.77 2.18 0.20 | 448 | — | — | eau | eau_noire |
| `bracelet_cheveux` | rechange | 5.812 1.955 0.160 | 5.80 1.79 0.13 | 6.03 2.00 0.17 | 30340 | — | 0,04 kg | argent | argent_emaille, argent_use, cheveux_noyes, cheveux_noyes_brins, corail, eau_source |
| `tablette_lavabo` | fixe | 0 0 0 | 6.92 2.74 1.11 | 7.05 3.16 1.14 | 716 | — | 0,6 kg | verre | chrome, verre_vitre |
| `brosse_dents` | libre | 6.968 2.842 1.144 | 6.95 2.76 1.14 | 6.98 2.92 1.15 | 614 | — | 0,012 kg | plastique | coton_file, plastique_vert |
| `dentier` | libre | 6.994 3.068 1.172 | 6.97 3.05 1.15 | 7.02 3.09 1.19 | 2612 | — | 0,02 kg | os | os_vieux, resine_rose |
| `dentifrice` | libre | 6.994 2.843 1.145 | 6.97 2.77 1.13 | 7.02 2.92 1.16 | 596 | — | 0,05 kg | tôle | alu, email_blanc, papiers_eau |
| `eau_dentier` | libre | 6.989 3.065 1.195 | 6.96 3.03 1.19 | 7.02 3.10 1.20 | 26 | — | 0,08 kg | eau | eau_flaque |
| `poudre_riz` | libre | 6.991 2.968 1.151 | 6.95 2.93 1.13 | 7.03 3.01 1.17 | 620 | — | 0,09 kg | tôle | papiers_eau |
| `verre_dentier` | libre | 6.990 3.065 1.180 | 6.96 3.03 1.14 | 7.02 3.10 1.23 | 696 | — | 0,16 kg | verre | verre_vitre |
| `buee_miroir_eau` | rechange | 0 0 0 | 7.04 2.74 1.27 | 7.04 3.16 1.86 | 2 | — | — |  | buee_miroir |
| `cabinet_turc` | fixe | 0 0 0 | 4.77 2.85 0.00 | 5.51 3.59 0.16 | 10040 | — | 60 kg | carrelage | ciment_use, faience_eau, gres_turc, noir_use, platre_casse |
| `caillebotis` | libre | 6.498 2.624 0.010 | 6.18 2.43 -0.01 | 6.81 2.82 0.03 | 5412 | — | 3,2 kg | bois | bois_mouille, fer_rouille |
| `sabot_bain_d` | libre | 6.613 2.637 0.068 | 6.57 2.52 0.03 | 6.66 2.75 0.11 | 1896 | — | 0,3 kg | bois | bois_vieux, caoutchouc, laiton |
| `sabot_bain_g` | libre | 6.507 2.613 0.068 | 6.46 2.50 0.03 | 6.55 2.73 0.11 | 1896 | — | 0,3 kg | bois | bois_vieux, caoutchouc, laiton |
| `chasse_eau` | fixe | 0 0 0 | 4.75 3.01 0.16 | 4.96 3.44 2.29 | 7699 | — | 17 kg | fonte | email_blanc, email_bleu, fer_rouille, fonte_grasse, laiton, zinc_galva |
| `tirette_chasse` | ouvrant | 4.864 3.060 2.255 | 4.85 3.04 1.16 | 4.88 3.08 2.26 | 5840 | glisse le long de -z, de 0 à 5.5 cm | 0,15 kg | métal | fer_rouille, laiton, porcelaine |
| `chauffe_bain` | fixe | 0 0 0 | 4.80 1.56 0.00 | 5.66 1.99 2.85 | 22085 | — | 48 kg | cuivre | caoutchouc, cendre_fine, charbon_bois, cuivre_bain, email_jauni, fonte_grasse, laiton, noir_use, os_vieux, tole_noire |
| `chauffe_bain_porte` | ouvrant | 4.999 1.993 0.250 | 4.99 1.89 0.18 | 5.17 2.00 0.32 | 1076 | tourne autour de +z, de 0 à 112° | 1,3 kg | fonte | fonte_grasse |
| `robinet_bain_chaud` | ouvrant | 5.465 1.869 0.800 | 5.43 1.86 0.77 | 5.50 1.88 0.83 | 490 | tourne autour de -y, de 0 à 220° | 0,1 kg | métal | email_blanc, laiton |
| `robinet_bain_froid` | ouvrant | 5.465 2.001 0.800 | 5.43 1.99 0.77 | 5.50 2.01 0.83 | 490 | tourne autour de +y, de 0 à 220° | 0,1 kg | métal | email_blanc, laiton |
| `cheveux_bonde` | fixe | 0 0 0 | 5.56 1.91 0.07 | 6.12 2.30 0.61 | 43996 | — | — | mou | cheveux_noyes, cheveux_noyes_brins |
| `cheveux_grille` | fixe | 0 0 0 | 5.60 2.20 -0.04 | 6.15 2.89 0.13 | 37522 | — | — | mou | cheveux_noyes, cheveux_noyes_brins |
| `eau_cheveux` | fixe | 0 0 0 | 5.52 2.17 -0.01 | 6.24 2.82 0.39 | 1320 | — | — | eau | eau_repandue, eau_source |
| `cheveux_eau` | fixe | 0 0 0 | 5.65 1.68 0.42 | 6.36 2.19 0.45 | 16372 | — | — | mou | cheveux_noyes, cheveux_noyes_brins |
| `eau_mur_baignoire` | fixe | 0 0 0 | 4.76 1.35 0.00 | 7.06 1.56 2.85 | 7693 | — | — | carrelage | brique_creuse, ciment_use, eau_haut, faience_eau, platre_casse |
| `eau_mur_cuisine` | fixe | 0 0 0 | 4.73 1.55 0.00 | 4.77 3.60 2.85 | 6500 | — | — | carrelage | brique_creuse, ciment_use, eau_haut, faience_eau, platre_casse |
| `eau_mur_fenetre` | fixe | 0 0 0 | 7.05 1.55 0.00 | 7.26 3.60 2.85 | 5298 | — | — | carrelage | brique_creuse, ciment_use, eau_haut, faience_eau, platre_casse |
| `eau_mur_porte` | fixe | 0 0 0 | 4.76 3.59 0.00 | 7.06 3.88 2.85 | 5164 | — | — | carrelage | brique_creuse, ciment_use, eau_haut, faience_eau, platre_casse |
| `eau_plafond` | fixe | 0 0 0 | 4.76 1.55 2.80 | 7.06 3.60 3.02 | 10310 | — | — | plâtre | brique_creuse, eau_plafond, fer_rouille, platre_casse |
| `eau_sol` | fixe | 0 0 0 | 4.76 1.55 -0.12 | 7.06 3.60 0.00 | 4658 | — | — | carrelage | fonte_grasse, gres_casse, laiton, noir_use, platre_casse |
| `etagere_bain` | fixe | 0 0 0 | 6.45 3.44 1.42 | 6.98 3.60 1.66 | 1196 | — | 2 kg | bois | bois_bleu, fer_rouille, zinc_galva |
| `fouta_bain` | libre | 6.645 3.529 1.265 | 6.48 3.50 1.09 | 6.81 3.56 1.45 | 4572 | — | 0,3 kg | tissu | fouta_rayee |
| `javel_clairval` | libre | 6.766 3.517 1.777 | 6.71 3.47 1.66 | 6.82 3.56 1.90 | 2026 | — | 0,9 kg | plastique | bakelite_rouge, papiers_eau, plastique_vert |
| `lessive_neigeol` | libre | 6.570 3.514 1.758 | 6.49 3.47 1.65 | 6.65 3.55 1.86 | 60 | — | 0,5 kg | carton | papiers_eau |
| `fenestron` | fixe | 0 0 0 | 7.06 1.78 1.78 | 7.26 2.34 2.26 | 5508 | — | — | métal | bakelite, ciment_use, fer_rouille, zinc_galva |
| `lame_fenestron_1` | ouvrant | 7.165 2.060 1.855 | 7.13 1.80 1.81 | 7.20 2.32 1.90 | 60 | tourne autour de +y, de 0 à -34° | 0,3 kg | verre | verre_martele |
| `lame_fenestron_3` | ouvrant | 7.165 2.060 2.027 | 7.13 1.80 1.98 | 7.20 2.32 2.07 | 60 | tourne autour de +y, de 0 à -34° | 0,3 kg | verre | verre_martele |
| `lame_fenestron_4` | ouvrant | 7.165 2.060 2.113 | 7.13 1.80 2.07 | 7.20 2.32 2.16 | 216 | tourne autour de +y, de 0 à -34° | 0,3 kg | verre | verre_martele |
| `lame_fenestron_5` | ouvrant | 7.165 2.060 2.199 | 7.13 1.80 2.15 | 7.20 2.32 2.24 | 60 | tourne autour de +y, de 0 à -34° | 0,3 kg | verre | verre_martele |
| `ghassoul` | libre | 5.406 2.356 0.338 | 5.36 2.31 0.28 | 5.45 2.40 0.39 | 140 | — | 0,2 kg | papier | papiers_eau |
| `savon_bain` | libre | 5.437 2.483 0.298 | 5.40 2.45 0.28 | 5.47 2.52 0.31 | 700 | — | 0,09 kg | mou | papiers_eau |
| `tabouret_bain` | libre | 5.375 2.415 0.141 | 5.23 2.26 0.00 | 5.52 2.57 0.29 | 3140 | — | 1,8 kg | bois | bois_mouille |
| `tassa_cuivre` | libre | 5.330 2.455 0.312 | 5.25 2.37 0.28 | 5.41 2.54 0.34 | 2288 | — | 0,32 kg | cuivre | cuivre_grave |
| `gravats_eau` | fixe | 0 0 0 | 4.79 2.35 -0.01 | 5.66 2.81 0.04 | 2303 | — | — | gravier | eau_plafond, faience_eau, platre_casse |
| `griffures_porte` | ouvrant | 5.650 3.894 0.045 | 5.67 3.87 0.78 | 6.23 3.87 1.38 | 2 | tourne autour de +z, de 0 à 105° | 0,01 kg |  | griffures |
| `hublot` | fixe | 0 0 0 | 5.87 3.48 2.26 | 6.03 3.60 2.85 | 4068 | — | — | céramique | bakelite, caoutchouc, fer_rouille, noir_use, porcelaine |
| `hublot_ampoule` | libre | 5.950 3.532 2.345 | 5.93 3.50 2.32 | 5.97 3.56 2.37 | 498 | — | 0,03 kg | verre | ampoule_poudree, laiton |
| `hublot_verre` | libre | 5.950 3.532 2.345 | 5.89 3.50 2.29 | 6.01 3.57 2.40 | 1209 | — | 0,2 kg | verre | verre_martele |
| `ibrik` | libre | 5.365 3.444 0.265 | 5.27 3.35 0.16 | 5.46 3.54 0.37 | 3792 | — | 0,35 kg | tôle | zinc_galva |
| `ibrik_couvercle` | libre | 5.375 3.455 0.383 | 5.32 3.40 0.36 | 5.43 3.51 0.41 | 930 | — | 0,06 kg | tôle | zinc_galva |
| `miroir_eau` | fixe | 0 0 0 | 7.04 2.74 1.26 | 7.05 3.16 1.87 | 1052 | — | 2,1 kg | verre | chrome, miroir_pique |
| `journal_miroir` | libre | 6.992 2.949 1.574 | 6.94 2.71 1.26 | 7.05 3.19 1.89 | 4232 | — | 0,05 kg | papier | journal_1989, papiers_eau |
| `lavabo` | fixe | 0 0 0 | 6.64 2.70 0.49 | 7.05 3.20 0.91 | 10048 | — | 16 kg | céramique | email_bain, email_blanc, fer_rouille, fonte_grasse, laiton, noir_use, plastique_gris_use |
| `robinet_lavabo` | ouvrant | 7.011 2.950 0.909 | 6.98 2.92 0.91 | 7.05 2.98 0.92 | 478 | tourne autour de +z, de 0 à 270° | 0,1 kg | métal | laiton |
| `plomberie` | fixe | 0 0 0 | 4.77 1.56 0.45 | 7.05 3.58 2.85 | 7264 | — | — | métal | corde_alfa, fer_rouille, laiton, zinc_galva |
| `robinet_bas` | ouvrant | 4.819 3.532 0.548 | 4.80 3.51 0.55 | 4.84 3.55 0.55 | 108 | tourne autour de +z, de 0 à 90° | 0,05 kg | métal | laiton |
| `raclette` | libre | 6.862 3.474 0.658 | 6.68 3.36 0.00 | 7.04 3.59 1.32 | 556 | — | 0,7 kg | bois | bois_mouille, caoutchouc |
| `seau_bain` | libre | 6.490 3.412 0.119 | 6.35 3.27 0.00 | 6.63 3.55 0.24 | 3144 | — | 1,1 kg | tôle | fer_rouille, zinc_galva |
| `seau_bain_anse` | ouvrant | 6.490 3.412 0.214 | 6.41 3.30 0.19 | 6.63 3.55 0.21 | 272 | tourne autour de (-0.57 0.82 0.00), de 0 à -80° | 0,05 kg | métal | fer_rouille |
| `serpilliere` | libre | 6.411 3.351 0.155 | 6.34 3.27 0.06 | 6.48 3.44 0.25 | 3344 | — | 0,25 kg | tissu | linceul |
| `tringle_bain` | fixe | 0 0 0 | 5.43 1.56 1.95 | 7.05 2.37 2.85 | 804 | — | — | métal | zinc_galva |
| `rideau_bain` | ouvrant | 7.035 2.338 1.980 | 6.02 2.30 0.14 | 7.04 2.38 1.99 | 9488 | glisse le long de +x, de 0 à 60 cm | 0,9 kg | tissu | laiton, toile_bain |
| `rideau_bain_ouvert` | rechange | 0 0 0 | 6.69 2.26 0.14 | 7.05 2.42 1.99 | 9488 | — | 0,9 kg | tissu | laiton, toile_bain |
| `toiles_eau` | fixe | 0 0 0 | 4.77 1.56 1.10 | 7.05 3.59 2.85 | 344 | — | — |  | toile_araignee |

Notes :

- `baignoire` : la bonde est du côté du robinet ; se vide quand on tire la chaîne.
- `eau_baignoire` : translucide presque noire ; descend quand la bonde s'ouvre : baisser la pièce et la remplacer par eau_baignoire_basse sous z = 0,30.
- `bouchon_bain` : bouchon et sa chaînette, accrochée au trop-plein : à tirer pour vider la baignoire.
- `eau_baignoire_basse` : le fond qui reste, une fois la bonde bouchée par les cheveux.
- `bracelet_cheveux` : objet à prendre au bout des cheveux : la première moitié du bracelet ; ses bords cassés répondent à bracelet_moitie, dans la source (proposition, à confirmer par Mehdi).
- `dentier` : dans le verre ; il manque une dent d'un regard à l'autre (à scripter).
- `eau_dentier` : solidaire du verre ; eau trouble.
- `buee_miroir_eau` : voile translucide à faire monter en fondu quand le chauffe-bain est allumé et le journal arraché ; dessin au doigt : la baignoire, ce qui en sort, un bracelet coupé en deux.
- `cabinet_turc` : grès émaillé sur une marche carrelée.
- `sabot_bain_d` : claquettes de bois (qabqab) : le claquement qu'on entend derrière la porte.
- `sabot_bain_g` : claquettes de bois (qabqab) : le claquement qu'on entend derrière la porte.
- `chasse_eau` : chasse d'eau haute, en fonte émaillée ; tuyau jusqu'au bac.
- `tirette_chasse` : chaîne et poignée de porcelaine ; se balance ; bruit fort, attire ce qui écoute.
- `chauffe_bain` : chauffe-bain à bois, tuyau au plafond, mitigeur et douchette ; allumé, il fait monter la buée.
- `chauffe_bain_porte` : foyer à bois ; vrai intérieur, cendre froide : cachette.
- `robinet_bain_chaud` : croisillon ; l'eau vient quand la pompe de la cour tourne.
- `robinet_bain_froid` : croisillon ; l'eau vient quand la pompe de la cour tourne.
- `cheveux_bonde` : cheveux : sortent de la bonde de la baignoire et passent le bord ; à cacher au premier passage, avec cheveux_grille et eau_cheveux, si on veut qu'ils soient venus ensuite.
- `cheveux_grille` : la suite de cheveux_bonde, sur le carrelage, jusque dans la grille.
- `eau_cheveux` : eau qui a coulé avec les cheveux, et gouttes au bout des mèches ; décalque translucide, sans collision.
- `cheveux_eau` : flotte sur l'eau noire, autour d'un point où rien ne se voit ; descend avec eau_baignoire, jusqu'à z = 0,20 au plus.
- `eau_mur_cuisine` : mur mitoyen avec la cuisine ; la citerne descend le long.
- `eau_mur_fenetre` : mur est : le fenestron, au-dessus de la baignoire.
- `eau_mur_porte` : ouverture de la porte de la cour comprise : dos de cour_mur_sud.
- `eau_plafond` : la ferraille se voit au-dessus de la baignoire.
- `eau_sol` : en pente vers la grille : l'eau doit y courir.
- `fouta_bain` : encore humide au bout de trois jours.
- `fenestron` : fenêtre à lames de verre ; il manque la deuxième lame.
- `lame_fenestron_1` : lame du fenestron ; toutes tournent ensemble.
- `lame_fenestron_3` : lame du fenestron ; toutes tournent ensemble.
- `lame_fenestron_4` : lame du fenestron ; toutes tournent ensemble ; fendue.
- `lame_fenestron_5` : lame du fenestron ; toutes tournent ensemble.
- `ghassoul` : terre à laver les cheveux.
- `savon_bain` : entamé, sec, un cheveu dessus.
- `tassa_cuivre` : bol à verser l'eau.
- `griffures_porte` : calque alpha, solidaire de cour/porte_salle_eau, côté intérieur ; même pivot, même course.
- `hublot_ampoule` : matière à rendre lumineuse quand le courant revient.
- `ibrik` : broc de fer-blanc.
- `miroir_eau` : miroir du lavabo, piqué ; à ne montrer que si le journal est arraché.
- `journal_miroir` : journal du 15 novembre 1989, posé pour le deuil : à arracher ; le bruit s'entend de loin.
- `robinet_lavabo` : grippé ; crache noir, puis clair.
- `plomberie` : alimente le chauffe-bain, la chasse, le robinet bas et le lavabo ; vibre et cogne quand l'eau revient.
- `rideau_bain` : tiré sur la moitié de la baignoire ; à simuler comme un tissu tenu par ses anneaux, ou à échanger avec rideau_bain_ouvert ; laisse passer la lumière : une ombre peut s'y dessiner.
- `rideau_bain_ouvert` : rideau_bain, une fois tiré.
- `toiles_eau` : alpha, deux faces, sans collision.

## Façade et rue

`game/assets/models/facade/` : 61 fichiers, 418 221 triangles. Limites et origines en mètres, axes de Blender, repère de la maison : façade en y = -0,24, rue de x = -13,2 à 18,6 et de y = -6,2 à -0,24, vers z = -0,40 ; ruelle du portail à droite, jusqu'à y = 13,4.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `avis_mur` | fixe | 0 0 0 | 1.59 -0.29 1.22 | 1.91 -0.24 1.66 | 2940 | — | — | papier | papiers_facade |
| `cordes_bache` | fixe | 0 0 0 | -9.67 -5.29 -0.23 | -7.46 -3.45 0.71 | 1336 | — | — |  | corde_alfa |
| `voiture_bachee` | fixe | 0 0 0 | -10.38 -5.26 -0.50 | -5.92 -3.44 0.92 | 16088 | — | 1100 kg | tôle | bakelite_rouge, caoutchouc, chrome, email_blanc, fer_rouille, noir_use, papiers_facade, verre_vitre |
| `bache_voiture` | libre | -8.193 -4.395 0.222 | -10.67 -5.50 -0.50 | -5.72 -3.29 0.95 | 18648 | — | 9 kg | toile | bache, laiton, noir_use |
| `banc_pierre` | fixe | 0 0 0 | 2.21 -0.72 -0.45 | 4.43 -0.23 0.06 | 7454 | — | — | pierre | pierre_meule |
| `verre_cafe` | libre | 2.860 -0.440 0.086 | 2.83 -0.47 0.05 | 2.89 -0.41 0.12 | 544 | — | 0,11 kg | verre | noir_use, verre_vitre |
| `barriere_rue` | fixe | 0 0 0 | 15.28 -6.18 -0.60 | 16.72 -0.47 1.20 | 14776 | — | — | bois | bois_coupe, bois_gris, ecorce_ancienne, fer_rouille, linceul |
| `boite_lettres` | fixe | 0 0 0 | 0.98 -0.38 1.12 | 1.28 -0.25 1.48 | 848 | — | 1,6 kg | tôle | fer_rouille, tole_bleue |
| `boite_lettres_porte` | ouvrant | 0.993 -0.360 1.120 | 0.99 -0.39 1.12 | 1.27 -0.35 1.45 | 1233 | tourne autour de +z, de 0 à -112° | 0,4 kg | tôle | fer_rouille, laiton, noir_use, papiers_facade, tole_bleue |
| `lettre_boite_1` | libre | 1.075 -0.266 1.204 | 1.02 -0.27 1.12 | 1.13 -0.26 1.29 | 700 | — | 0,012 kg | papier | papiers_facade |
| `lettre_boite_2` | libre | 1.165 -0.282 1.181 | 1.08 -0.29 1.12 | 1.25 -0.28 1.24 | 304 | — | 0,012 kg | papier | papiers_facade |
| `lettre_boite_3` | libre | 1.150 -0.294 1.176 | 1.08 -0.30 1.12 | 1.22 -0.29 1.23 | 348 | — | 0,012 kg | papier | papiers_facade |
| `lettre_boite_4` | libre | 1.100 -0.306 1.183 | 1.01 -0.31 1.12 | 1.19 -0.30 1.24 | 304 | — | 0,012 kg | papier | papiers_facade |
| `lettre_fente` | libre | 1.142 -0.368 1.386 | 1.06 -0.42 1.37 | 1.22 -0.32 1.40 | 212 | — | 0,012 kg | papier | papiers_facade |
| `cailloux_rue` | fixe | 0 0 0 | -10.45 -6.10 -0.58 | 18.02 12.87 -0.03 | 14106 | — | — | pierre | rocher |
| `chaise_pliante_1` | libre | -3.050 2.572 0.011 | -3.27 2.49 -0.41 | -2.83 2.66 0.43 | 2226 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, metal_peint |
| `chaise_pliante_2` | libre | -3.000 2.498 0.007 | -3.22 2.41 -0.41 | -2.78 2.59 0.43 | 2226 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, metal_peint |
| `chaise_pliante_3` | libre | -3.079 2.424 0.001 | -3.30 2.33 -0.42 | -2.86 2.52 0.42 | 2226 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, metal_peint |
| `chaise_pliante_4` | libre | -2.892 2.350 -0.002 | -3.11 2.24 -0.42 | -2.67 2.46 0.42 | 2226 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, metal_peint |
| `chaise_pliante_5` | libre | -4.978 2.015 -0.048 | -5.28 1.71 -0.47 | -4.67 2.32 0.37 | 2544 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chaise_pliante_6` | libre | -2.886 0.728 -0.157 | -3.37 0.32 -0.43 | -2.40 1.13 0.12 | 2544 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `empreinte_pot` | fixe | 0 0 0 | -1.18 -0.61 -0.42 | -0.90 -0.33 -0.40 | 8491 | — | — | terre | ail_tresse, cour_terre, fer_rouille, noir_use |
| `cle_secours` | libre | -1.042 -0.462 -0.406 | -1.07 -0.50 -0.41 | -1.01 -0.43 -0.40 | 5636 | — | 0,022 kg | clé | fer_cle, laiton, zinc_galva |
| `coulures_facade` | fixe | 0 0 0 | -5.65 -0.25 -0.44 | 7.48 9.50 2.86 | 17307 | — | — |  | coulures_facade |
| `descente_pluie` | fixe | 0 0 0 | -1.58 0.26 0.60 | -1.27 0.38 2.88 | 2056 | — | — | tôle | fer_rouille, noir_use, zinc_galva |
| `fut_eau_eau` | fixe | 0 0 0 | -1.90 0.08 0.36 | -1.33 0.64 0.36 | 40 | — | — | eau | eau_noire |
| `fut_eau` | libre | -1.614 0.360 0.031 | -1.91 0.06 -0.41 | -1.32 0.66 0.47 | 8288 | — | 160 kg | tôle | tole_bleue |
| `eboulis_rue` | fixe | 0 0 0 | -13.20 -6.22 -0.71 | -9.39 2.88 0.82 | 17232 | — | — | pierre | rocher, rue_terre |
| `poteau_tombe` | fixe | 0 0 0 | -12.62 -5.86 -0.53 | -10.21 1.77 0.35 | 2881 | — | — | bois | bois_gris, bois_vieux, caoutchouc, fer_rouille, porcelaine, poteau_bois |
| `facade_mur_couloir` | fixe | 0 0 0 | -1.28 -0.24 -0.45 | -1.13 2.76 2.86 | 4870 | — | — | ciment | brique_creuse, facade_bleu, facade_chaux, platre_casse |
| `facade_mur_est` | fixe | 0 0 0 | 7.23 -0.24 -0.45 | 7.57 3.90 2.86 | 7019 | — | — | ciment | brique_creuse, ciment_use, cour_parpaing, facade_bleu, facade_chaux, platre_casse |
| `facade_mur_ouest` | fixe | 0 0 0 | -5.74 2.76 -0.45 | -5.51 11.08 2.86 | 9000 | — | — | ciment | brique_creuse, ciment_use, facade_bleu, facade_chaux, platre_casse |
| `facade_mur_rue` | fixe | 0 0 0 | -1.27 -0.25 -0.45 | 7.47 -0.05 2.86 | 12000 | — | — | ciment | brique_creuse, ciment_use, facade_bleu, facade_chaux, platre_casse |
| `facade_mur_salon` | fixe | 0 0 0 | -5.64 2.75 -0.45 | -1.27 2.90 2.86 | 8078 | — | — | ciment | brique_creuse, facade_bleu, facade_chaux, platre_casse |
| `facade_pignon` | fixe | 0 0 0 | -4.68 11.07 -0.72 | -4.36 18.95 4.52 | 7500 | — | — | pierre | moellons_cour, noir_use |
| `facade_toit` | fixe | 0 0 0 | -5.78 2.62 2.86 | -1.25 11.08 3.02 | 4044 | — | — | ciment | beton_coffre, fer_rouille |
| `fil_telephone_coupe` | fixe | 0 0 0 | -1.79 -5.67 -0.44 | -0.92 -4.61 3.76 | 569 | — | — | caoutchouc | caoutchouc, laiton |
| `poteau_rue` | fixe | 0 0 0 | -34.12 -6.40 -1.65 | 37.19 -0.21 6.62 | 11118 | — | — | bois | bois_gris, caoutchouc, email_blanc, fer_rouille, porcelaine, poteau_bois, zinc_galva |
| `lampadaire_ampoule` | libre | -1.895 -4.100 4.747 | -1.93 -4.13 4.68 | -1.86 -4.07 4.81 | 312 | — | 0,05 kg | verre | ampoule_poudree |
| `flaques_rue` | fixe | 0 0 0 | -5.19 -4.04 -0.48 | 9.30 0.59 -0.27 | 1232 | — | — | eau | boue_rive, eau_flaque |
| `herbes_rue` | fixe | 0 0 0 | -13.67 -16.78 -4.14 | 21.44 17.69 3.55 | 5736 | — | — |  | plantes_sauvages |
| `lierre_rue` | fixe | 0 0 0 | 5.50 -0.26 -0.26 | 11.51 12.46 2.86 | 4792 | — | — | bois | ecorce_ancienne |
| `lierre_rue_feuilles` | fixe | 0 0 0 | 5.31 -0.54 -0.52 | 12.18 12.65 3.23 | 9114 | — | — | feuillage | lierre |
| `mur_jardin` | fixe | 0 0 0 | -13.32 2.83 -0.95 | -5.65 3.44 1.06 | 8499 | — | — | pierre | pierre_seche, rocher |
| `mur_ruelle` | fixe | 0 0 0 | 7.17 -0.48 -0.96 | 12.03 13.95 1.97 | 17500 | — | — | pierre | pierre_seche, rocher |
| `mur_talus` | fixe | 0 0 0 | 11.40 -0.53 -0.95 | 18.62 0.05 1.64 | 8500 | — | — | pierre | pierre_seche, rocher |
| `muret_rue_est` | fixe | 0 0 0 | 1.89 -6.73 -0.96 | 18.60 -6.08 0.83 | 15499 | — | — | pierre | pierre_seche, rocher |
| `muret_rue_ouest` | fixe | 0 0 0 | -13.24 -6.72 -0.96 | 2.17 -6.08 0.65 | 14500 | — | — | pierre | pierre_seche, rocher |
| `numero_maison` | fixe | 0 0 0 | -0.91 -0.25 1.73 | -0.75 -0.24 1.85 | 600 | — | 0,15 kg | métal | fer_rouille, laiton, noir_use, papiers_facade |
| `olivier` | fixe | 0 0 0 | 2.51 -8.26 -0.71 | 8.09 -2.95 5.20 | 12270 | — | — | bois | ecorce_ancienne |
| `olivier_feuilles` | fixe | 0 0 0 | 1.41 -9.36 1.82 | 9.62 -2.10 6.57 | 13808 | — | — | feuillage | feuilles_olivier |
| `olivier_rameaux` | fixe | 0 0 0 | 1.84 -9.14 2.21 | 9.29 -2.42 6.43 | 12420 | — | — | bois | ecorce_ancienne |
| `perron` | fixe | 0 0 0 | -1.02 -1.46 -0.56 | 1.02 -0.06 0.09 | 8224 | — | — | ciment | ciment_use, fer_rouille, granito |
| `plantes_rue` | fixe | 0 0 0 | -14.68 -12.97 -2.61 | 22.00 14.81 3.91 | 8576 | — | — |  | plantes_sauvages |
| `pot_fleurs_1` | libre | -1.023 -0.487 -0.180 | -1.16 -0.61 -0.42 | -0.89 -0.37 0.06 | 1590 | — | 5,5 kg | tôle | bois_gris, cour_terre, herbes_seches, tole_bleue |
| `pot_fleurs_2` | libre | -1.049 -0.802 -0.212 | -1.17 -0.93 -0.42 | -0.93 -0.68 0.00 | 1590 | — | 3,5 kg | tôle | bois_gris, cour_terre, fer_rouille, herbes_seches |
| `rue_sol` | fixe | 0 0 0 | -13.20 -6.32 -0.62 | 18.60 13.55 -0.10 | 15000 | — | — | boue | rue_terre |
| `terrain_proche` | fixe | 0 0 0 | -24.00 -17.00 -4.28 | 30.00 27.00 6.60 | 9000 | — | — | terre | versant |
| `treille` | fixe | 0 0 0 | -1.93 -2.67 -0.85 | 5.48 -0.16 2.65 | 19992 | — | — | bois | bois_coupe, bois_gris, ecorce_ancienne, fer_rouille |
| `vigne` | fixe | 0 0 0 | -1.96 -2.70 -0.58 | 5.45 -0.37 2.85 | 7025 | — | — | bois | ecorce_ancienne |
| `vigne_feuilles` | fixe | 0 0 0 | -2.05 -3.76 -0.44 | 5.76 -0.15 2.82 | 2480 | — | — | feuillage | feuilles_vigne |

Notes :

- `avis_mur` : affiche de la mairie : eau coupée, bétail à rentrer la nuit.
- `cordes_bache` : à cacher si on retire la bâche.
- `voiture_bachee` : berline des années 70, pneus à plat, jamais bâchée pour rien.
- `bache_voiture` : à simuler au vent, ou à soulever d'un coin.
- `banc_pierre` : banc des vieux, contre la façade.
- `verre_cafe` : café de la veillée, séché au fond.
- `barriere_rue` : ferme la rue de l'autre côté.
- `boite_lettres` : vrai intérieur, 28 x 34 x 11 cm : où cacher une lettre ou une clé.
- `boite_lettres_porte` : fermée à clé ; ou à forcer avec la pelle.
- `lettre_boite_1` : facture d'électricité, dernier rappel.
- `lettre_boite_2` : lettre par avion, timbrée le 24 octobre 1989.
- `lettre_boite_3` : carte postale de Marseille.
- `lettre_boite_4` : seconde lettre par avion.
- `lettre_fente` : lettre restée dans la fente ; tombe quand la porte s'ouvre.
- `cailloux_rue` : pierres tombées des murets ; sans collision sous 5 cm.
- `chaise_pliante_1` : pliée, appuyée contre le mur du salon.
- `chaise_pliante_2` : pliée, appuyée contre le mur du salon.
- `chaise_pliante_3` : pliée, appuyée contre le mur du salon.
- `chaise_pliante_4` : pliée, appuyée contre le mur du salon.
- `chaise_pliante_5` : ouverte, tournée vers le coin du mur.
- `chaise_pliante_6` : renversée.
- `empreinte_pot` : empreinte du bidon : terre nue, cerne de rouille, racines, cloportes ; ne se voit que si pot_fleurs_1 est déplacé.
- `cle_secours` : clé de secours de la porte d'entrée, et petite clé de laiton de la boîte aux lettres, sur le même fil de fer : une seule prise ouvre les deux.
- `coulures_facade` : voile translucide (ou Decal) à 2 mm des murs ; sans collision ni ombre.
- `descente_pluie` : descente d'eau du toit.
- `fut_eau_eau` : surface de l'eau, sans collision.
- `fut_eau` : bidon de 200 litres, plein d'eau de pluie : trop lourd pour bouger ; vide, 15 kg.
- `eboulis_rue` : ferme la rue côté village : on ne repart pas par là.
- `poteau_tombe` : poteau du téléphone arraché par l'éboulement : traverse, deux isolateurs sur trois, fils cassés.
- `facade_mur_couloir` : face extérieure du mur gauche du couloir.
- `facade_mur_est` : mur de la salle d'eau, le long de la ruelle du portail.
- `facade_mur_ouest` : côté du soleil couchant : fenêtres du salon et de la chambre.
- `facade_mur_rue` : face extérieure du couloir, de la cuisine et de la salle d'eau, côté rue ; la porte d'entrée (couloir/porte_entree) est au fond du renfoncement.
- `facade_mur_salon` : mur du salon, en retrait de la rue.
- `facade_pignon` : pignon ouest de l'axxam.
- `facade_toit` : dalle au-dessus du salon et de la chambre ; continue cour/toit_terrasse.
- `fil_telephone_coupe` : ligne du téléphone du couloir, coupée net : s'il sonne quand même….
- `poteau_rue` : poteau, lampadaire, fils jusqu'à la façade et aux deux poteaux suivants.
- `lampadaire_ampoule` : rendre la matière lumineuse quand la rue est éclairée ; grésille, puis s'éteint.
- `flaques_rue` : surface de l'eau et sa rive de boue, sans collision ; reflète la lune et le lampadaire.
- `herbes_rue` : touffes d'herbe, cartes à deux faces, sans collision ; vent.
- `lierre_rue` : tiges du lierre, sans collision.
- `lierre_rue_feuilles` : deux faces, découpe par l'alpha ; à peine bouger au vent.
- `mur_jardin` : muret du jardin, contre le salon.
- `mur_ruelle` : mur de soutènement de la ruelle.
- `mur_talus` : mur de soutènement, après la ruelle.
- `muret_rue_est` : muret de pierre sèche, soulevé par les racines de l'olivier.
- `muret_rue_ouest` : muret de pierre sèche ; éboulé à x = -5,9 : on peut l'enjamber.
- `numero_maison` : le 17.
- `olivier` : creux dans le tronc, côté rue, à 80 cm du sol : où cacher un objet.
- `olivier_feuilles` : à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha.
- `olivier_rameaux` : branches fines ; à faire bouger à peine au vent.
- `perron` : deux marches et seuil ; décrottoir.
- `plantes_rue` : orties, ronces, herbe, fenouil sec ; cartes à deux faces, découpe par l'alpha, sans collision ; vent.
- `pot_fleurs_1` : basilic mort ; bidon d'huile : on y cache la clé de secours, sous le fond.
- `pot_fleurs_2` : basilic mort ; bidon d'huile.
- `rue_sol` : rue, renfoncement devant le salon et ruelle jusqu'au portail de la cour.
- `terrain_proche` : derrière les murets : le joueur n'y va pas.
- `treille` : perches et fil de fer au-dessus du banc et de la porte ; hauteur libre 2,1 m.
- `vigne` : cep et sarments, presque nus.
- `vigne_feuilles` : dernières feuilles, grappes sèches, feuilles tombées ; deux faces, découpe par l'alpha ; vent.

## Dehors

`game/assets/models/dehors/` : 7 fichiers, 110 902 triangles. Limites et origines en mètres, axes de Blender, repère de la maison ; commun à la rue, à la cour et aux fenêtres : pente, arbres, montagnes, ciel.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `arbres_versant` | fixe | 0 0 0 | -121.99 -126.66 -49.38 | 124.68 118.17 52.83 | 17696 | — | — |  | arbres_loin |
| `broussailles_versant` | fixe | 0 0 0 | -114.31 -121.63 -47.73 | 113.98 112.83 45.12 | 40140 | — | — |  | arbres_loin, rocher |
| `herbes_versant` | fixe | 0 0 0 | -58.67 -64.02 -21.74 | 62.14 53.80 14.74 | 34044 | — | — |  | plantes_sauvages |
| `ciel_nuit` | fixe | 0 0 0 | -858.16 -863.66 -177.05 | 861.16 855.66 861.75 | 5760 | — | — |  | ciel_nuit |
| `fond_montagnes` | fixe | 0 0 0 | -418.24 -423.74 -169.08 | 421.24 415.74 198.93 | 2880 | — | — |  | fond_montagnes |
| `lune` | fixe | 0 0 0 | 654.69 -201.54 496.50 | 668.42 -183.21 509.68 | 2 | — | — |  | lune |
| `versant` | fixe | 0 0 0 | -128.00 -128.50 -50.58 | 128.00 128.00 55.23 | 10380 | — | — |  | versant |

Notes :

- `arbres_versant` : décor ; cartes à deux faces, découpe par l'alpha ; ombre portée utile, sans collision.
- `broussailles_versant` : décor ; cartes à deux faces, découpe par l'alpha, et rochers ; ombre portée utile, sans collision.
- `herbes_versant` : décor ; touffes d'herbe sèche et fenouil, cartes à deux faces ; ni collision ni Lumen.
- `ciel_nuit` : dôme ; matière non éclairée (Unlit), couleur divisée par 3.0 ; ni ombre ni collision ni Lumen.
- `fond_montagnes` : le Djurdjura, la vallée, les villages ; matière non éclairée, transparente par l'alpha, couleur divisée par 3.0 ; ni ombre ni collision ni Lumen.
- `lune` : disque ; matière non éclairée, découpée par l'alpha ; la lumière directionnelle vient de là.
- `versant` : pente autour de la maison ; décor, sans collision.

## Petits objets

`game/assets/models/objets/` : 5 fichiers, 118 099 triangles. Limites et origines en mètres, axes de Blender, chacun autour de sa propre origine : le jeu les pose et les met en main.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `bracelet_1` | libre | 0.620 17.120 -0.162, tournée de (0 0 25)° | 0.58 17.08 -0.17 | 0.66 17.16 -0.15 | 23324 | — | 0,062 kg | argent | argent_emaille, argent_use, corail |
| `bracelet_2` | libre | 0.671 17.092 -0.151, tournée de (5.37 15.09 -8.79)° | 0.63 17.06 -0.16 | 0.71 17.13 -0.14 | 23324 | — | 0,06 kg | argent | argent_emaille, argent_use, corail |
| `cle` | libre | -3.405 5.372 0.330, tournée de (0 0 84)° | -3.43 5.34 0.32 | -3.27 5.40 0.34 | 21212 | — | 0,19 kg | métal | fer_cle, laine_rouge |
| `lettre` | libre | -3.185 5.375 0.359, tournée de (17.32 0.97 52.15)° | -3.26 5.27 0.34 | -3.11 5.48 0.38 | 10975 | — | 0,003 kg | papier | lettre_recto, lettre_verso |
| `sel` | fixe | 0 0 0 | -0.51 10.79 0.00 | 0.51 10.93 0.01 | 39264 | — | — | gravier | gros_sel |

Notes :

- `bracelet_1` : au pied du métier ; en jeu, ce sont eux qui tintent.
- `bracelet_2` : appuyé sur l'autre ; deux pièces séparées pour pouvoir les faire tinter.
- `cle` : ouvre la porte ancienne ; origine au centre de l'anneau, X vers le panneton ; brin de laine rouge du métier.
- `lettre` : page d'écolier posée contre le bord du plateau ; le texte est celui de textes.gd, lisible en main.
- `sel` : devant la vieille porte ; à garder intact, il est cité dans la règle de la maison.

## Sous-sol

`game/assets/models/sous_sol/` : 110 fichiers, 834 697 triangles, soit escalier, silos et galerie 286 416 ; ossuaire 181 756 ; descente et garde-manger 366 525. Limites et origines en mètres, axes de Blender, repère de la maison, sous l'étable de l'axxam.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ballot_1` | libre | -0.550 27.450 -7.107 | -0.76 27.22 -9.19 | -0.32 27.63 -7.03 | 3384 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_2` | libre | -1.150 26.550 -6.683 | -1.37 26.31 -9.12 | -0.90 26.75 -6.60 | 4452 | — | 38 kg | tissu | corde_alfa, laine_ballot, os_ancien |
| `ballot_3` | libre | -0.250 26.350 -7.192 | -0.47 26.18 -9.36 | -0.05 26.55 -7.11 | 3420 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_4` | libre | -4.750 27.250 -7.229 | -5.02 27.09 -9.29 | -4.50 27.47 -7.15 | 3372 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_5` | libre | -3.050 24.350 -7.102 | -3.25 24.13 -9.29 | -2.83 24.53 -7.02 | 4440 | — | 38 kg | tissu | corde_alfa, laine_ballot, os_ancien |
| `ballot_6` | libre | -1.450 25.150 -7.066 | -1.63 24.97 -8.85 | -1.26 25.30 -6.99 | 3396 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `billot` | fixe | 0 0 0 | -3.25 23.22 -10.25 | -2.67 23.81 -9.55 | 1086 | — | 60 kg | bois | bois_coupe, bois_fume, os_ancien |
| `couperet` | libre | -2.969 23.604 -9.658 | -3.11 23.43 -9.74 | -2.83 23.77 -9.58 | 578 | — | 1,1 kg | metal | bois_vieux, fer_rouille |
| `bougie_ossuaire_1` | libre | 3.525 35.362 -5.657 | 3.50 35.33 -5.70 | 3.55 35.40 -5.62 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_2` | libre | 3.436 35.463 -5.641 | 3.40 35.43 -5.70 | 3.47 35.50 -5.58 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_3` | libre | 3.031 35.393 -5.684 | 3.00 35.36 -5.71 | 3.06 35.43 -5.66 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_4` | libre | 2.916 35.456 -5.654 | 2.88 35.42 -5.71 | 2.95 35.49 -5.60 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_5` | libre | 3.620 35.478 -5.668 | 3.58 35.44 -5.69 | 3.66 35.51 -5.65 | 5834 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `crane_autel` | libre | 3.232 35.465 -5.621 | 3.16 35.36 -5.73 | 3.30 35.57 -5.52 | 25000 | — | 0,8 kg | os | crane_ancien |
| `lampe_ossuaire` | libre | 3.200 35.708 -5.536 | 3.15 35.64 -5.60 | 3.25 35.77 -5.47 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `bracelet_suspendu_1` | libre | -3.350 28.620 -7.182 | -3.39 28.59 -9.06 | -3.31 28.65 -7.15 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_2` | libre | -3.020 28.800 -7.273 | -3.05 28.76 -8.90 | -2.99 28.84 -7.24 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_3` | libre | -2.720 28.550 -7.134 | -2.76 28.52 -8.72 | -2.68 28.58 -7.10 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_4` | libre | -2.420 28.860 -7.237 | -2.46 28.85 -9.10 | -2.38 28.87 -7.21 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_5` | libre | -2.100 28.600 -7.194 | -2.13 28.56 -8.87 | -2.08 28.64 -7.16 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_6` | libre | -1.780 28.780 -7.185 | -1.80 28.74 -9.06 | -1.76 28.82 -7.15 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_7` | libre | -1.420 28.520 -7.266 | -1.46 28.50 -8.86 | -1.38 28.54 -7.24 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_8` | libre | -2.880 27.950 -7.133 | -2.90 27.91 -8.90 | -2.85 27.99 -7.10 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_9` | libre | -1.950 27.850 -6.725 | -1.99 27.84 -9.06 | -1.91 27.86 -6.69 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `braises_ogresse` | fixe | 0 0 0 | -4.19 25.11 -10.18 | -3.71 25.59 -10.10 | 98 | — | — | braise | braise_vive |
| `foyer_ogresse` | fixe | 0 0 0 | -4.89 24.41 -10.33 | -3.01 26.29 -9.92 | 5414 | — | — | pierre | cendre_foyer, charbon_bois, moellons |
| `chaudron` | fixe | 0 0 0 | -4.50 24.83 -9.98 | -3.39 25.84 -9.35 | 4954 | — | 90 kg | metal | fer_rouille |
| `chaudron_contenu` | fixe | 0 0 0 | -4.41 24.88 -9.68 | -3.48 25.80 -9.35 | 2302 | — | — | eau | crane_ancien, eau_noire, os_ancien |
| `louche` | libre | -3.801 25.939 -9.360 | -3.91 25.67 -9.58 | -3.69 26.21 -9.14 | 126 | — | 1,2 kg | bois | bois_vieux |
| `chaussure_enfant` | libre | 0.460 26.333 -10.110 | 0.37 26.26 -10.16 | 0.55 26.41 -10.08 | 15116 | — | 0,16 kg | caoutchouc | coton_file, gomme_blanche, laiton, linceul, toile_rouge |
| `chaussures_1` | libre | 0.509 28.348 -10.156 | 0.36 28.23 -10.19 | 0.66 28.47 -10.12 | 6665 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_2` | libre | 0.531 28.015 -10.172 | 0.40 27.88 -10.21 | 0.66 28.15 -10.13 | 5000 | — | 0,7 kg | bois | bois_vieux, cuir_use, fer_rouille |
| `chaussures_3` | libre | 0.600 27.681 -10.141 | 0.46 27.58 -10.17 | 0.74 27.79 -10.11 | 6665 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_4` | libre | 0.600 27.343 -10.133 | 0.45 27.22 -10.17 | 0.75 27.47 -10.09 | 6665 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_5` | libre | 0.603 27.008 -10.217 | 0.49 26.89 -10.25 | 0.72 27.12 -10.18 | 5000 | — | 0,7 kg | bois | bois_vieux, cuir_use, fer_rouille |
| `chaussures_6` | libre | 0.602 26.676 -10.223 | 0.49 26.59 -10.26 | 0.72 26.77 -10.19 | 6665 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `corde_alfa` | libre | -5.414 23.989 -4.301 | -5.60 23.83 -4.37 | -5.23 24.15 -4.23 | 25761 | — | 2,1 kg | corde | toron_alfa |
| `corde_silo` | fixe | 0 0 0 | -2.67 25.26 -10.13 | -0.90 26.00 -4.03 | 1836 | — | — | corde | corde_alfa |
| `couvercle_silo_1` | ouvrant | -4.550 25.050 -4.385 | -4.99 24.61 -4.45 | -4.13 25.47 -4.32 | 5200 | glisse le long de (0.80 0.60 0.00), de 0 à 62 cm | 68 kg | pierre | pierre_meule |
| `couvercle_silo_2a` | libre | -1.881 26.190 -4.397 | -2.27 25.80 -4.47 | -1.49 26.58 -4.33 | 3000 | — | 36 kg | pierre | pierre_meule |
| `couvercle_silo_2b` | libre | -2.514 26.709 -4.444 | -2.89 26.38 -4.52 | -2.14 27.04 -4.37 | 2998 | — | 32 kg | pierre | pierre_meule |
| `couvercle_silo_3` | ouvrant | -1.590 23.100 -4.352 | -2.04 22.68 -4.42 | -1.15 23.56 -4.29 | 5200 | glisse le long de (-0.92 0.40 0.00), de 0 à 50 cm | 68 kg | pierre | pierre_meule |
| `descente_parois` | fixe | 0 0 0 | -2.95 29.88 -9.91 | 1.33 34.12 -5.02 | 9159 | — | — | pierre | roche_taillee |
| `descente_plafond` | fixe | 0 0 0 | -2.86 29.75 -8.43 | 1.42 33.89 -4.85 | 3457 | — | — | pierre | roche_taillee |
| `descente_sol` | fixe | 0 0 0 | -3.04 28.62 -10.17 | 2.31 34.07 -6.53 | 5730 | — | — | terre | roche_taillee |
| `eau_silo` | fixe | 0 0 0 | -2.87 22.48 -5.68 | -1.23 24.12 -5.65 | 9194 | — | — | eau | eau_noire, orge_noyee |
| `escalier_parois` | fixe | 0 0 0 | -3.94 16.48 -4.23 | -2.23 21.92 -0.75 | 7945 | — | — | pierre | roche_taillee |
| `escalier_plafond` | fixe | 0 0 0 | -3.81 17.69 -2.84 | -2.36 22.52 -0.75 | 2569 | — | — | pierre | roche_taillee |
| `escalier_sol` | fixe | 0 0 0 | -3.92 16.50 -4.33 | -2.28 21.82 -0.77 | 3686 | — | — | terre | roche_taillee |
| `etai_1` | fixe | 0 0 0 | 1.39 24.46 -4.55 | 1.97 25.60 -3.31 | 540 | — | — | bois | bois_fume |
| `etai_2` | fixe | 0 0 0 | 3.34 26.05 -4.95 | 4.28 27.10 -3.75 | 616 | — | — | bois | bois_fume |
| `etai_3` | fixe | 0 0 0 | 4.68 28.56 -5.55 | 5.80 29.19 -4.47 | 540 | — | — | bois | bois_fume |
| `lampe_galerie` | libre | 0.184 25.980 -3.337 | 0.13 25.93 -3.40 | 0.24 26.03 -3.27 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `galerie_parois` | fixe | 0 0 0 | 0.50 23.45 -6.40 | 6.42 32.36 -3.08 | 18471 | — | — | pierre | roche_taillee |
| `galerie_plafond` | fixe | 0 0 0 | 0.38 23.48 -5.37 | 6.39 32.27 -2.94 | 11556 | — | — | pierre | roche_taillee |
| `galerie_sol` | fixe | 0 0 0 | -0.42 24.05 -6.46 | 6.33 32.29 -4.36 | 6513 | — | — | terre | sol_caverne |
| `garde_manger_parois` | fixe | 0 0 0 | -6.45 21.73 -10.28 | 4.19 30.55 -6.49 | 54015 | — | — | pierre | roche_caverne |
| `garde_manger_plafond` | fixe | 0 0 0 | -6.24 21.84 -9.73 | 4.10 30.40 -6.49 | 42595 | — | — | pierre | roche_caverne |
| `garde_manger_sol` | fixe | 0 0 0 | -6.30 21.99 -10.44 | 4.10 30.47 -9.17 | 38501 | — | — | terre | sol_caverne |
| `grain_1` | fixe | 0 0 0 | -5.35 24.25 -5.64 | -3.75 25.85 -5.42 | 978 | — | — | grain | orge_moisie |
| `grain_2` | fixe | 0 0 0 | -2.85 22.50 -6.08 | -1.25 24.10 -5.86 | 978 | — | — | grain | orge_moisie |
| `grain_renverse` | fixe | 0 0 0 | -1.39 22.71 -4.45 | 0.32 24.21 -4.23 | 3406 | — | — | grain | orge_moisie, orge_moisie_bord |
| `grain_effondre` | fixe | 0 0 0 | -3.47 24.84 -10.28 | -1.69 26.59 -9.98 | 3602 | — | — | grain | orge_moisie, orge_moisie_bord |
| `refus_os` | fixe | 0 0 0 | -4.45 24.06 -10.28 | -1.76 26.59 -9.90 | 14132 | — | — | os | crane_ancien, os_ancien |
| `jarre_ogresse_1` | libre | -5.240 24.750 -9.718 | -5.48 24.45 -10.14 | -5.00 25.05 -9.29 | 2248 | — | 13,95 kg | terre cuite | poterie_jarre |
| `jarre_ogresse_2` | libre | -5.032 24.140 -9.747 | -5.35 23.82 -10.18 | -4.71 24.46 -9.31 | 2068 | — | 15,75 kg | terre cuite | terre_cuite |
| `jarre_ogresse_3` | libre | -4.537 23.797 -9.760 | -4.73 23.56 -10.11 | -4.34 24.04 -9.41 | 2248 | — | 11,25 kg | terre cuite | poterie_jarre |
| `jarre_silo_1` | libre | -5.049 24.305 -4.173 | -5.21 24.18 -4.40 | -4.89 24.43 -3.95 | 2248 | — | 4,1 kg | terre cuite | poterie_jarre |
| `jarre_silo_2` | libre | -4.725 24.018 -4.290 | -4.83 23.89 -4.44 | -4.62 24.14 -4.14 | 2068 | — | 3 kg | terre cuite | terre_cuite |
| `lampe_silos` | libre | -4.981 22.271 -3.297 | -5.03 22.21 -3.36 | -4.93 22.33 -3.23 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `pic` | libre | -5.519 23.552 -3.901 | -5.68 23.30 -4.34 | -5.35 23.81 -3.47 | 844 | — | 2,8 kg | metal | bois_vieux, fer_rouille |
| `main_courante` | fixe | 0 0 0 | -3.96 17.53 -3.76 | -3.29 21.72 -0.99 | 2744 | — | — | metal | corde_alfa, fer_rouille |
| `lampe_escalier` | libre | -2.867 19.600 -2.026 | -2.93 19.55 -2.09 | -2.80 19.65 -1.96 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lit_vide` | fixe | 0 0 0 | 3.86 25.65 -5.15 | 5.46 27.08 -4.52 | 15743 | — | — | tissu | corde_alfa, linceul |
| `mains_henne` | fixe | 0 0 0 | 3.84 33.77 -5.18 | 5.14 35.27 -4.30 | 3808 | — | — | pierre | mains_roche |
| `mare` | fixe | 0 0 0 | -2.00 23.99 -10.24 | 0.97 26.01 -10.24 | 2599 | — | — | eau | eau_mare |
| `mare_berge` | fixe | 0 0 0 | -2.00 23.27 -10.38 | 1.10 26.20 -9.99 | 11000 | — | — | boue | vase_mare |
| `mort_1` | fixe | 0 0 0 | 0.68 23.71 -4.10 | 2.17 24.44 -3.92 | 7898 | — | — | tissu | corde_alfa, linceul |
| `mort_2` | fixe | 0 0 0 | 1.57 25.67 -4.35 | 2.83 26.75 -4.12 | 12890 | — | — | tissu | corde_alfa, crane_ancien, linceul, os_ancien |
| `mort_3` | fixe | 0 0 0 | 4.01 28.16 -5.32 | 4.96 29.61 -4.82 | 21871 | — | — | os | corde_alfa, crane_ancien, linceul, os_ancien |
| `mort_4` | fixe | 0 0 0 | 5.54 29.96 -5.61 | 6.21 31.50 -5.43 | 7898 | — | — | tissu | corde_alfa, linceul |
| `nid` | fixe | 0 0 0 | -5.93 27.45 -10.31 | -3.53 29.54 -9.75 | 31692 | — | — | tissu | cheveux_feutres, cheveux_meches, crane_ancien, jute, laine_burnous, linceul, os_ancien, robe_fleurie, tissage_axxam |
| `ossements_eboules` | fixe | 0 0 0 | 1.95 31.86 -6.65 | 3.33 33.21 -6.42 | 17730 | — | — | os | crane_ancien, os_ancien |
| `ossuaire_cranes_1` | fixe | 0 0 0 | 1.41 32.72 -6.22 | 5.14 35.49 -5.13 | 33160 | — | — | os | crane_ancien |
| `ossuaire_cranes_2` | fixe | 0 0 0 | 1.49 31.61 -6.22 | 3.73 32.91 -5.17 | 16160 | — | — | os | crane_ancien |
| `ossuaire_mur_1` | fixe | 0 0 0 | 1.07 32.48 -6.74 | 5.54 35.90 -4.54 | 28625 | — | — | os | os_ancien, ossuaire_os, sol_caverne |
| `ossuaire_mur_2` | fixe | 0 0 0 | 1.14 31.21 -6.74 | 3.81 32.93 -4.52 | 14290 | — | — | os | os_ancien, ossuaire_os, sol_caverne |
| `ossuaire_parois` | fixe | 0 0 0 | 1.09 31.50 -6.59 | 5.29 35.88 -4.69 | 11541 | — | — | pierre | roche_taillee |
| `ossuaire_plafond` | fixe | 0 0 0 | 1.28 31.69 -5.25 | 5.16 35.55 -3.97 | 8548 | — | — | pierre | roche_taillee |
| `ossuaire_sol` | fixe | 0 0 0 | 1.14 31.56 -6.65 | 5.20 35.64 -6.42 | 5346 | — | — | terre | sol_caverne |
| `panier_1` | libre | -0.624 22.878 -4.233 | -0.86 22.65 -4.38 | -0.39 23.11 -4.08 | 8898 | — | 6 kg | végétal | corde_alfa, orge_moisie, vannerie_spirale |
| `panier_2` | libre | -1.101 22.540 -4.235 | -1.28 22.34 -4.36 | -0.92 22.74 -4.11 | 7594 | — | 0,7 kg | végétal | corde_alfa, vannerie_spirale |
| `panier_3` | libre | -0.732 23.555 -4.255 | -0.90 23.35 -4.46 | -0.56 23.76 -4.05 | 7193 | — | 0,7 kg | végétal | vannerie_spirale |
| `pierre_jeter_1` | libre | -3.982 24.702 -4.386 | -4.02 24.67 -4.41 | -3.94 24.74 -4.36 | 900 | — | 0,39 kg | pierre | pierre_meule |
| `pierre_jeter_2` | libre | -3.882 24.632 -4.388 | -3.92 24.60 -4.41 | -3.85 24.66 -4.37 | 900 | — | 0,22 kg | pierre | pierre_meule |
| `pierre_jeter_3` | libre | -4.037 24.585 -4.405 | -4.06 24.55 -4.42 | -4.01 24.62 -4.39 | 900 | — | 0,18 kg | pierre | pierre_meule |
| `pierre_jeter_4` | libre | -3.927 24.541 -4.399 | -3.95 24.52 -4.42 | -3.90 24.57 -4.38 | 900 | — | 0,11 kg | pierre | pierre_meule |
| `poterie_tombe_1` | libre | 0.557 24.110 -4.406 | 0.48 24.03 -4.44 | 0.64 24.19 -4.37 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `poterie_tombe_2` | libre | 0.943 24.287 -4.363 | 0.89 24.21 -4.44 | 1.00 24.36 -4.29 | 1028 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `poterie_tombe_3` | libre | 1.990 25.502 -4.434 | 1.91 25.43 -4.53 | 2.07 25.57 -4.33 | 1274 | — | 0,4 kg | terre cuite | poterie_kabyle |
| `poterie_tombe_4` | libre | 4.571 28.315 -5.309 | 4.48 28.23 -5.34 | 4.66 28.40 -5.28 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `poterie_tombe_5` | libre | 4.642 28.502 -5.259 | 4.57 28.43 -5.36 | 4.72 28.57 -5.16 | 1274 | — | 0,4 kg | terre cuite | poterie_kabyle |
| `poterie_tombe_6` | libre | 5.850 30.041 -5.531 | 5.77 29.98 -5.60 | 5.93 30.10 -5.46 | 1028 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `poterie_tombe_7` | libre | 5.535 31.203 -5.581 | 5.46 31.13 -5.61 | 5.61 31.27 -5.55 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `racines` | fixe | 0 0 0 | -3.86 18.29 -2.26 | -2.84 21.03 -0.89 | 4052 | — | — | bois | bois_vieux |
| `silos_parois` | fixe | 0 0 0 | -5.88 21.51 -6.98 | 0.75 27.39 -2.11 | 34941 | — | — | pierre | roche_taillee |
| `silos_plafond` | fixe | 0 0 0 | -5.83 21.60 -5.12 | 0.71 27.34 -1.89 | 21671 | — | — | pierre | roche_taillee |
| `silos_sol` | fixe | 0 0 0 | -5.79 21.67 -6.32 | 0.71 27.19 -4.23 | 13728 | — | — | terre | sol_caverne |
| `stalactites` | fixe | 0 0 0 | -5.59 23.12 -9.09 | 0.89 28.24 -6.39 | 10810 | — | — | pierre | calcite |
| `stalagmites` | fixe | 0 0 0 | -5.75 23.12 -10.49 | 0.74 27.75 -8.88 | 4022 | — | — | pierre | calcite |

Notes :

- `ballot_1` : pend au plafond ; origine au point d'accroche, pour le faire osciller.
- `ballot_2` : pend au plafond ; origine au point d'accroche, pour le faire osciller ; une main dépasse.
- `ballot_3` : pend au plafond ; origine au point d'accroche, pour le faire osciller.
- `ballot_4` : pend au plafond ; origine au point d'accroche, pour le faire osciller.
- `ballot_5` : pend au plafond ; origine au point d'accroche, pour le faire osciller ; une main dépasse.
- `ballot_6` : pend au plafond ; origine au point d'accroche, pour le faire osciller.
- `couperet` : planté dans le billot.
- `crane_autel` : se prend en main.
- `lampe_ossuaire` : lampe à huile : une flamme peut y être placée.
- `bracelet_suspendu_1` : pend à un fil : origine au plafond.
- `braises_ogresse` : à rendre lumineuse : le feu n'est pas éteint.
- `chaudron` : fixe : trop lourd.
- `chaussure_enfant` : une seule, pied droit, modèle de 1989 : objet à trouver.
- `corde_alfa` : corde à prendre : une fois nouée au pilier, montrer corde_silo.
- `corde_silo` : à afficher quand le joueur l'a nouée ; 5,8 m, descend jusqu'au garde-manger.
- `couvercle_silo_1` : glisse sur le côté ; il faut les deux mains.
- `couvercle_silo_2a` : couvercle brisé du silo effondré.
- `couvercle_silo_3` : déjà tiré à moitié : le trou est entrouvert.
- `descente_sol` : marches de 22 cm.
- `eau_silo` : silo n° 3 : de l'eau à 1,3 m sous le bord, grain pourri en surface ; c'est lui qui répond par une éclaboussure.
- `escalier_sol` : marches de 24 cm, taillées raides ; le haut arrive au ras de la trappe.
- `etai_2` : bois de mine ; le deuxième a cédé.
- `lampe_galerie` : lampe à huile : une flamme peut y être placée.
- `galerie_sol` : se franchit courbé ; cinq lits creusés dans les parois.
- `garde_manger_sol` : roche naturelle ; creux de la mare et faille d'où vient le courant d'air.
- `grain_1` : orge noircie, au fond du silo fermé.
- `grain_2` : orge pourrie, sous l'eau du troisième silo (eau_silo).
- `grain_renverse` : tas renversé d'un panier.
- `grain_effondre` : tombé du silo crevé, juste au-dessus.
- `refus_os` : restes de repas.
- `lampe_silos` : lampe à huile : une flamme peut y être placée.
- `pic` : appuyé à la paroi.
- `lampe_escalier` : lampe à huile : une flamme peut y être placée.
- `lit_vide` : le corps n'est plus là ; les cordes sont coupées.
- `mains_henne` : décalque : à poser en Decal ou en matière Masked.
- `mare` : surface d'eau noire, à z = -10.24 ; à remplacer par une matière d'eau dans Unreal.
- `mare_berge` : vase autour de la mare, posée sur le sol de la grotte ; des pieds nus sont venus jusqu'au bord et n'en sont pas repartis.
- `mort_1` : linceul intact.
- `mort_2` : visage à découvert.
- `mort_3` : linceul déchiré ; un bras pend dans le passage, à hauteur du joueur accroupi.
- `mort_4` : affaissé : presque plus rien sous le tissu.
- `nid` : le centre garde la forme d'un corps endormi.
- `ossements_eboules` : tombés du second mur.
- `ossuaire_cranes_1` : trois rangées de crânes.
- `ossuaire_mur_1` : os longs empilés ; plus bas sous la niche de la lampe.
- `ossuaire_mur_2` : le haut s'est effondré.
- `ossuaire_sol` : salle ronde.
- `panier_1` : plein d'orge.
- `panier_3` : renversé, à moitié écrasé.
- `pierre_jeter_1` : galet de rivière, tient dans la main : à lâcher dans un silo pour écouter.
- `pierre_jeter_2` : galet de rivière, tient dans la main : à lâcher dans un silo pour écouter.
- `pierre_jeter_3` : galet de rivière, tient dans la main : à lâcher dans un silo pour écouter.
- `pierre_jeter_4` : galet de rivière, tient dans la main : à lâcher dans un silo pour écouter.
- `racines` : racines du figuier de la cour.
- `silos_sol` : trois bouches de silo dans le sol ; celui du milieu est crevé et donne sur le garde-manger.
- `stalactites` : 89 ; l'eau goutte de leur pointe.

## Moulin à huile

`game/assets/models/moulin/` : 104 fichiers, 588 249 triangles. Limites et origines en mètres, axes de Blender, **repère propre au moulin** : salle de x = 0 à 9,6 et de y = 0 à 5,8, sol à z = 0, faîte à 4,50 m ; aire devant la porte jusqu'à y = -6 ; terrain jusqu'à 124 m autour.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `abreuvoir` | fixe | 0 0 0 | 4.41 -3.17 -0.15 | 5.63 -2.67 0.27 | 2300 | — | — | pierre | pierre_moulin |
| `eau_abreuvoir` | fixe | 0 0 0 | 4.51 -3.08 0.12 | 5.53 -2.76 0.12 | 64 | — | — | eau | eau_mare |
| `bacs_moulin` | fixe | 0 0 0 | 7.13 2.39 -0.26 | 8.06 4.25 0.39 | 7840 | — | — | pierre | bois_huile, jute, pierre_moulin |
| `huile_bac_1` | fixe | 0 0 0 | 7.38 2.51 0.05 | 7.95 3.25 0.05 | 330 | — | — | huile | huile_rance |
| `huile_bac_2` | fixe | 0 0 0 | 7.38 3.37 0.09 | 7.95 4.13 0.09 | 330 | — | — | huile | huile_rance |
| `etabli_moulin` | fixe | 0 0 0 | 5.34 0.02 -0.02 | 7.01 0.47 0.81 | 1352 | — | — | bois | bois_huile |
| `balayette_alfa` | libre | 6.148 0.134 0.787 | 6.08 0.09 0.74 | 6.22 0.17 0.83 | 826 | — | 0,05 kg | végétal | corde_alfa |
| `entonnoir_moulin` | libre | 6.389 0.251 0.892 | 6.29 0.16 0.80 | 6.49 0.34 0.98 | 1064 | — | 0,3 kg | métal | zinc_galva |
| `lampe_moulin` | libre | 6.830 0.237 0.875 | 6.77 0.16 0.80 | 6.89 0.31 0.95 | 1640 | — | 0,35 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `louche_moulin` | libre | 6.611 0.173 0.829 | 6.47 0.11 0.80 | 6.75 0.24 0.86 | 700 | — | 0,12 kg | bois | bois_huile |
| `mesure_1` | libre | 5.539 0.205 0.920 | 5.43 0.11 0.80 | 5.65 0.30 1.04 | 1320 | — | 0,6 kg | métal | zinc_galva |
| `mesure_2` | libre | 5.766 0.250 0.887 | 5.67 0.18 0.80 | 5.86 0.32 0.97 | 1320 | — | 0,35 kg | métal | zinc_galva |
| `mesure_3` | libre | 5.970 0.237 0.866 | 5.92 0.17 0.80 | 6.02 0.31 0.93 | 1320 | — | 0,2 kg | métal | zinc_galva |
| `mesure_4` | libre | 6.120 0.287 0.851 | 6.08 0.23 0.80 | 6.16 0.34 0.90 | 1320 | — | 0,12 kg | métal | zinc_galva |
| `bougies_settut` | fixe | 0 0 0 | 0.92 4.86 0.21 | 0.95 5.10 0.27 | 7194 | — | — | cire | cire_use, meche_brulee |
| `natte_settut` | fixe | 0 0 0 | 0.12 4.49 0.00 | 0.86 5.64 0.02 | 500 | — | — | vannerie | alfa_tresse |
| `baluchon_settut` | libre | 0.420 5.550 0.131 | 0.24 5.35 0.01 | 0.60 5.75 0.25 | 1700 | — | 3 kg | tissu | fouta_rayee |
| `canne_settut` | libre | 0.694 5.615 0.561 | 0.58 5.51 0.00 | 0.81 5.72 1.12 | 518 | — | 0,5 kg | bois | bois_huile |
| `miroir_settut` | libre | 0.068 5.024 0.371 | 0.05 4.95 0.28 | 0.09 5.09 0.46 | 140 | — | 0,1 kg | verre | miroir_pique |
| `ouvrage_settut` | libre | 0.643 4.901 0.047 | 0.41 4.65 0.02 | 0.88 5.15 0.07 | 1400 | — | 0,3 kg |  | cheveux_feutres, scourtin_cheveux |
| `peau_settut` | libre | 0.503 5.001 0.037 | 0.12 4.47 0.00 | 0.89 5.53 0.07 | 8499 | — | 2 kg | tissu | toison_brute, toison_meche |
| `theiere_settut` | libre | 0.794 4.612 0.084 | 0.70 4.54 0.01 | 0.89 4.68 0.15 | 1593 | — | 0,5 kg | métal | email_bleu |
| `verre_settut` | libre | 0.738 4.516 0.046 | 0.71 4.49 0.01 | 0.76 4.54 0.08 | 258 | — | 0,08 kg | verre | the, versant |
| `chevilles_harnais` | fixe | 0 0 0 | -0.06 0.42 1.57 | 0.16 1.36 1.76 | 324 | — | — | bois | bois_huile |
| `bandeau_mulet_1` | libre | 0.056 0.980 1.397 | 0.00 0.90 1.10 | 0.11 1.06 1.69 | 2700 | — | 0,4 kg | cuir | corde_alfa, cuir_harnais |
| `bandeau_mulet_2` | libre | 0.051 1.340 1.475 | -0.01 1.30 1.32 | 0.11 1.38 1.63 | 2700 | — | 0,208 kg | cuir | corde_alfa, cuir_harnais |
| `collier_mulet` | libre | 0.098 0.440 1.304 | 0.01 0.17 0.77 | 0.19 0.71 1.84 | 3102 | — | 5 kg | cuir | bois_huile, cuir_harnais, fer_rouille |
| `bassin_moulin` | fixe | 0 0 0 | 2.97 1.72 -0.13 | 5.45 4.09 0.63 | 14148 | — | — | pierre | pate_olive, pierre_moulin |
| `cadre_porte_moulin` | fixe | 0 0 0 | 1.06 -0.50 -0.04 | 2.54 -0.41 2.15 | 708 | — | — | bois | bois_gris, fer_rouille |
| `porte_moulin_d` | ouvrant | 2.488 -0.421 0.012 | 1.80 -0.43 0.02 | 2.51 -0.32 2.11 | 2704 | tourne autour de -z, de 0 à 96° | 33 kg | bois | bois_gris, fer_rouille |
| `porte_moulin_g` | ouvrant | 1.112 -0.421 0.012 | 1.09 -0.48 0.02 | 1.80 -0.32 2.11 | 3720 | tourne autour de +z, de 0 à 96° | 34 kg | bois | bois_gris, fer_rouille, noir_use |
| `cases_moulin` | fixe | 0 0 0 | -0.01 1.74 -0.06 | 0.99 5.79 0.77 | 7486 | — | — | bois | bois_bout, bois_gris, charbon_bois |
| `foyer_moulin` | fixe | 0 0 0 | 8.45 4.63 -0.06 | 9.53 5.72 0.47 | 2300 | — | — | pierre | argile_ikufan, charbon_bois |
| `foyer_moulin_cendre` | fixe | 0 0 0 | 8.38 4.60 -0.03 | 9.38 5.58 0.15 | 1332 | — | — | bois | bois_gris, cendre_fine, charbon_bois |
| `chaudron_moulin` | libre | 8.980 5.180 0.497 | 8.58 4.78 0.29 | 9.38 5.58 0.70 | 4526 | — | 14 kg | métal | charbon_bois, cuivre, eau_noire, fer_rouille |
| `tisonnier_moulin` | libre | 8.617 4.870 0.061 | 8.37 4.71 0.00 | 8.86 5.03 0.12 | 178 | — | 1,1 kg | métal | fer_rouille |
| `comptes_murs` | fixe | 0 0 0 | -0.01 1.92 0.80 | 0.01 3.52 2.40 | 800 | — | — |  | comptes_moulin |
| `corde_moulin` | libre | 0.054 1.336 1.347 | 0.00 1.25 1.04 | 0.11 1.42 1.66 | 13196 | — | 1,6 kg | corde | toron_alfa |
| `corde_vis` | fixe | 0 0 0 | 4.19 2.82 2.15 | 6.85 3.01 4.15 | 1140 | — | — | corde | corde_alfa |
| `poulie_moulin` | fixe | 0 0 0 | 6.57 2.72 3.97 | 6.73 3.06 4.52 | 1439 | — | — | bois | bois_huile, corde_alfa, fer_rouille |
| `vis_moulin` | libre | 6.720 2.900 3.660, tournée de (180 0 0)° | 6.60 2.78 3.66 | 6.84 3.02 5.06 | 11418 | — | 24 kg | bois | bois_coupe, bois_huile, fer_rouille |
| `jarre_huile_1` | fixe | 0 0 0 | 5.50 5.03 -0.03 | 6.22 5.67 1.04 | 2682 | — | 48 kg | terre cuite | huile_rance, terre_cuite |
| `jarre_huile_2` | fixe | 0 0 0 | 6.29 5.07 -0.03 | 6.89 5.74 0.96 | 2660 | — | 48 kg | terre cuite | poterie_jarre |
| `jarre_huile_3` | fixe | 0 0 0 | 7.57 5.08 -0.02 | 8.18 5.71 1.01 | 2788 | — | 48 kg | terre cuite | terre_cuite |
| `jarre_huile_4` | fixe | 0 0 0 | 6.92 5.14 -0.40 | 7.51 5.73 0.52 | 2682 | — | 48 kg | terre cuite | huile_rance, poterie_jarre |
| `tache_huile` | fixe | 0 0 0 | 7.37 4.70 -0.02 | 8.09 5.50 0.01 | 828 | — | — |  | huile_rance |
| `couvercle_jarre` | libre | 6.600 5.400 1.012 | 6.39 5.19 0.96 | 6.81 5.61 1.07 | 492 | — | 3 kg | bois | bois_huile, rocher |
| `tesson_jarre` | libre | 7.582 5.012 0.069 | 7.35 4.76 0.00 | 7.81 5.27 0.14 | 363 | — | 1,4 kg | terre cuite | terre_cuite |
| `debris_toit` | fixe | 0 0 0 | 7.35 1.01 -0.04 | 8.42 2.30 0.10 | 3058 | — | — | gravats | argile_ikufan, roseaux_fumes, tuile_canal |
| `empreintes_piste` | fixe | 0 0 0 | 1.62 0.37 -0.05 | 6.68 5.43 0.01 | 1680 | — | — |  | empreintes_moulin |
| `facade_moulin_est` | fixe | 0 0 0 | 9.96 -0.60 -0.35 | 10.28 6.40 4.63 | 8927 | — | — | pierre | bois_gris, moellons_cour, pierre_marche |
| `facade_moulin_fond` | fixe | 0 0 0 | -0.61 6.16 -0.35 | 10.20 6.45 2.52 | 6507 | — | — | pierre | moellons_cour |
| `facade_moulin_ouest` | fixe | 0 0 0 | -0.64 -0.60 -0.35 | -0.36 6.40 4.63 | 7510 | — | — | pierre | moellons_cour |
| `facade_moulin_porte` | fixe | 0 0 0 | -0.60 -0.73 -0.35 | 10.20 0.00 2.52 | 17500 | — | — | pierre | argile_ikufan, bois_fume, bois_gris, fer_rouille, moellons_cour, pierre_marche |
| `huile_moulin` | fixe | 0 0 0 | 7.38 2.47 0.13 | 9.00 3.34 0.48 | 1352 | — | — | huile | huile_neuve |
| `jus_moulin` | fixe | 0 0 0 | 7.38 2.46 0.09 | 9.00 3.33 0.49 | 1352 | — | — | eau | jus_olive |
| `moulin_aire` | fixe | 0 0 0 | -1.60 -7.00 -0.45 | 11.20 -0.30 0.05 | 7999 | — | — | terre | moulin_aire |
| `moulin_arbres` | fixe | 0 0 0 | -108.24 -117.32 -44.16 | 116.47 109.33 70.00 | 13738 | — | — |  | arbres_loin, rocher |
| `moulin_axe` | ouvrant | 4.150 2.900 0.000 | 3.71 1.32 0.14 | 6.25 3.68 2.50 | 6824 | tourne autour de +z, de 0 à -360° | 95 kg | bois | bois_huile, corde_alfa, cuir_harnais, fer_rouille |
| `moulin_meule` | ouvrant | 4.638 2.551 1.053 | 4.16 1.97 0.43 | 5.12 3.13 1.68 | 7673 | tourne autour de (0.81 -0.58 0.00), de 0 à 360° | 950 kg | pierre | bois_huile, fer_rouille, meule_flanc, pierre_moulin |
| `moulin_charpente` | fixe | 0 0 0 | -0.59 -0.78 2.30 | 10.19 6.58 4.57 | 12000 | — | — | bois | bois_fume, corde_alfa |
| `moulin_chemin` | fixe | 0 0 0 | -67.61 -52.68 -14.30 | 3.93 -6.70 -0.34 | 9000 | — | — | terre | moulin_aire |
| `moulin_herbes` | fixe | 0 0 0 | -44.61 -51.82 -15.77 | 53.57 45.73 20.29 | 20630 | — | — |  | plantes_sauvages |
| `moulin_mur_fond` | fixe | 0 0 0 | 0.00 5.79 -0.08 | 9.60 6.14 2.87 | 12500 | — | — | terre | argile_ikufan, moellons, moulin_haut, moulin_mur |
| `moulin_mur_porte` | fixe | 0 0 0 | 0.00 -0.34 -0.08 | 9.60 0.02 2.87 | 13256 | — | — | terre | argile_ikufan, moellons, moulin_haut, moulin_mur |
| `moulin_olivier_1` | fixe | 0 0 0 | -9.92 -7.15 -0.78 | -6.45 -2.72 3.67 | 11000 | — | — | bois | ecorce_ancienne |
| `moulin_olivier_1_feuilles` | fixe | 0 0 0 | -11.42 -8.66 0.94 | -4.96 -1.16 4.70 | 3616 | — | — | feuillage | feuilles_olivier |
| `moulin_olivier_1_rameaux` | fixe | 0 0 0 | -10.97 -8.17 1.28 | -5.45 -1.65 4.49 | 15616 | — | — | bois | ecorce_ancienne |
| `moulin_olivier_2` | fixe | 0 0 0 | 7.83 -12.73 -1.85 | 11.16 -9.41 2.01 | 11000 | — | — | bois | ecorce_ancienne |
| `moulin_olivier_2_feuilles` | fixe | 0 0 0 | 6.45 -14.13 -0.41 | 12.44 -8.03 3.07 | 2886 | — | — | feuillage | feuilles_olivier |
| `moulin_olivier_2_rameaux` | fixe | 0 0 0 | 6.97 -13.64 0.07 | 12.00 -8.51 2.79 | 11883 | — | — | bois | ecorce_ancienne |
| `moulin_olivier_3` | fixe | 0 0 0 | 15.24 -6.37 -1.28 | 19.61 -2.12 2.85 | 10998 | — | — | bois | ecorce_ancienne |
| `moulin_olivier_3_feuilles` | fixe | 0 0 0 | 13.96 -7.66 0.39 | 20.95 -0.71 3.90 | 3446 | — | — | feuillage | feuilles_olivier |
| `moulin_olivier_3_rameaux` | fixe | 0 0 0 | 14.38 -7.24 0.78 | 20.51 -1.08 3.62 | 14155 | — | — | bois | ecorce_ancienne |
| `moulin_pignon_est` | fixe | 0 0 0 | 9.59 0.00 -0.08 | 9.94 5.80 4.60 | 9686 | — | — | terre | argile_ikufan, moellons, moulin_haut, moulin_mur |
| `moulin_pignon_ouest` | fixe | 0 0 0 | -0.34 0.00 -0.08 | 0.01 5.80 4.60 | 9723 | — | — | terre | argile_ikufan, moellons, moulin_haut, moulin_mur |
| `moulin_sol` | fixe | 0 0 0 | -0.03 -0.62 -0.06 | 9.63 5.83 0.01 | 10499 | — | — | terre | moulin_sol |
| `moulin_talus` | fixe | 0 0 0 | -4.60 7.28 -0.26 | 14.54 8.81 1.53 | 15999 | — | — | pierre | pierre_seche, rocher |
| `moulin_terrain` | fixe | 0 0 0 | -119.98 -122.71 -46.85 | 126.00 126.00 66.44 | 14999 | — | — | terre | versant |
| `moulin_toit_arriere` | fixe | 0 0 0 | -0.70 2.90 2.36 | 10.30 6.60 4.62 | 8344 | — | — | roseaux | argile_ikufan, roseaux_fumes |
| `moulin_toit_avant` | fixe | 0 0 0 | -0.70 -0.80 2.36 | 10.30 2.90 4.61 | 8814 | — | — | roseaux | argile_ikufan, roseaux_fumes |
| `moulin_tuiles` | fixe | 0 0 0 | -0.82 -1.00 2.35 | 10.55 6.76 4.86 | 46711 | — | — | terre cuite | argile_ikufan, cour_terre, moellons_cour, roseaux_fumes, tuile_canal |
| `pressoir` | fixe | 0 0 0 | 7.83 1.77 -0.11 | 9.09 4.02 2.75 | 16090 | — | — | bois | bois_huile, fer_rouille, pate_olive, pierre_moulin |
| `mouton_pressoir` | ouvrant | 8.550 2.900 1.000 | 8.23 2.20 0.84 | 8.87 3.60 1.13 | 1882 | glisse le long de -z, de 0 à 14 cm | 40 kg | bois | bois_huile, fer_rouille |
| `mulet_licol` | fixe | 0 0 0 | 3.07 -2.08 -0.06 | 4.36 -0.64 1.13 | 1846 | — | — | corde | corde_alfa, cuir_harnais |
| `mulet_os` | fixe | 0 0 0 | 2.05 -2.58 -0.09 | 4.10 -0.94 0.41 | 16448 | — | — | os | charbon_bois, os_ancien |
| `mulet_peau` | fixe | 0 0 0 | 2.11 -2.42 -0.05 | 3.55 -0.95 0.41 | 4354 | — | — | cuir | peau_mulet |
| `muret_moulin` | fixe | 0 0 0 | -1.61 -6.95 -0.90 | 11.00 -5.38 0.31 | 12540 | — | — | pierre | pierre_seche, rocher |
| `olives_case_1` | fixe | 0 0 0 | 0.02 1.85 0.45 | 0.90 3.05 0.70 | 3119 | — | — |  | olive_noire, olives_tas |
| `olives_case_2` | fixe | 0 0 0 | 0.02 3.15 0.06 | 0.90 4.35 0.35 | 2640 | — | — |  | olive_noire, olives_tas |
| `sac_olives_1` | fixe | 0 0 0 | 7.97 0.18 0.00 | 8.47 0.64 0.63 | 2733 | — | 42 kg | tissu | jute, olive_noire, olives_tas |
| `sac_olives_2` | fixe | 0 0 0 | 8.55 0.10 -0.01 | 9.04 0.61 0.71 | 1608 | — | 45 kg | tissu | charbon_bois, corde_alfa, jute |
| `sac_olives_3` | fixe | 0 0 0 | 8.97 0.62 0.01 | 9.38 1.37 0.30 | 2456 | — | 30 kg | tissu | corde_alfa, jute |
| `panier_moulin_1` | libre | 7.860 1.020 0.161 | 7.65 0.80 -0.01 | 8.07 1.24 0.33 | 1599 | — | 1 kg | vannerie | alfa_tresse, corde_alfa |
| `panier_moulin_2` | libre | 8.502 1.161 0.210 | 8.30 0.96 -0.02 | 8.70 1.37 0.44 | 1598 | — | 1 kg | vannerie | corde_alfa, tresse_huile |
| `pate_bassin` | fixe | 0 0 0 | 3.18 1.93 0.42 | 5.12 3.87 0.47 | 6864 | — | — | terre | pate_olive |
| `romaine_attache` | fixe | 0 0 0 | 7.02 0.84 2.14 | 7.36 0.91 2.78 | 844 | — | — | corde | corde_alfa, fer_rouille |
| `romaine` | ouvrant | 7.180 0.880 2.135 | 7.03 0.84 1.80 | 7.78 0.92 2.19 | 2172 | tourne autour de +y, de 0 à 14° | 4 kg | métal | fer_rouille, noir_use |
| `scourtins_bas` | fixe | 0 0 0 | 8.21 2.56 0.49 | 8.89 3.24 0.71 | 5616 | — | — | corde | pate_olive, scourtin, tresse_huile |
| `scourtins_haut` | fixe | 0 0 0 | 8.21 2.56 0.71 | 8.89 3.24 0.85 | 3104 | — | — | corde | pate_olive, scourtin, tresse_huile |
| `scourtin_cheveux` | libre | 8.542 2.898 0.709 | 8.22 2.57 0.69 | 8.87 3.23 0.73 | 1168 | — | 1,6 kg | corde | cheveux_feutres, pate_olive, scourtin_cheveux |
| `tas_grignons` | fixe | 0 0 0 | 5.99 -4.66 -0.20 | 9.25 -1.68 0.69 | 3647 | — | — | gravier | grignons |
| `vieille_meule` | fixe | 0 0 0 | 4.95 -0.96 -0.03 | 6.06 -0.64 1.09 | 3094 | — | 480 kg | pierre | meule_flanc, pierre_moulin |
| `vieille_meule_eclat` | fixe | 0 0 0 | 4.79 -2.00 -0.05 | 5.21 -1.08 0.17 | 2002 | — | 60 kg | pierre | meule_flanc, pierre_moulin |

Notes :

- `eau_abreuvoir` : deux doigts d'eau de pluie.
- `bacs_moulin` : cavités comprises : ne pas laisser le sol les boucher.
- `huile_bac_1` : vieille huile.
- `lampe_moulin` : à remplir d'huile neuve : la première des lampes de la source.
- `louche_moulin` : pour prendre l'huile sur l'eau.
- `mesure_1` : cinq litres.
- `mesure_2` : deux litres.
- `mesure_3` : un litre.
- `mesure_4` : demi-litre.
- `bougies_settut` : collées sur la planche ; mèches au sommet.
- `baluchon_settut` : tient lieu d'oreiller ; noué à quatre coins.
- `canne_settut` : la canne qu'on entend cogner.
- `miroir_settut` : éclat de miroir calé dans la planche, tourné vers la porte : elle voit entrer sans bouger.
- `ouvrage_settut` : un scourtin commencé, en cheveux : le même travail que celui du pressoir.
- `peau_settut` : peau de mouton creusée par un corps de la taille d'un enfant.
- `theiere_settut` : encore tiède ?.
- `bandeau_mulet_1` : bandeau du mulet, pour qu'il tourne sans vertige.
- `bandeau_mulet_2` : le même, trop petit pour un mulet.
- `collier_mulet` : collier rembourré, attelles de bois.
- `bassin_moulin` : bec de sortie tourné vers le pressoir.
- `porte_moulin_d` : s'ouvre vers l'intérieur, après l'autre.
- `porte_moulin_g` : s'ouvre vers l'intérieur ; serrure pour cle_moulin (chambre).
- `cases_moulin` : une case par famille ; la troisième a perdu deux planches.
- `foyer_moulin_cendre` : on l'a rallumé il y a peu : braise_vive à poser au centre si l'histoire le demande.
- `chaudron_moulin` : eau noire et froide au fond.
- `comptes_murs` : à poser en décalque dans Unreal.
- `corde_moulin` : corde à prendre, huit mètres ; peut remplacer celle du licol du mulet.
- `corde_vis` : à refaire en câble dans Unreal : elle suit la vis quand l'axe tourne.
- `vis_moulin` : vis du pressoir, pendue la tête en haut. Sa place une fois trouvée : origine à (8.55, 2.90, 1.12), rotation 0, dans le pressoir ; elle descend de 4,6 cm par tour.
- `jarre_huile_1` : pleine aux deux tiers.
- `jarre_huile_2` : bouchée d'une planche et d'une pierre.
- `jarre_huile_3` : éventrée : la terre a bu l'huile.
- `jarre_huile_4` : enterrée jusqu'à l'épaule, pour garder l'huile au frais.
- `tache_huile` : terre grasse sous la jarre éventrée.
- `tesson_jarre` : creuse ; peut se briser.
- `debris_toit` : sous le trou du toit : la lune y tombe.
- `empreintes_piste` : à poser en décalque dans Unreal ; sabots dans un sens, pieds nus dans l'autre.
- `facade_moulin_porte` : anneau pour attacher le mulet, à droite de la porte.
- `huile_moulin` : masquée au départ ; remplace jus_moulin. On y remplit la jarre à huile des lampes.
- `jus_moulin` : masqué au départ ; paraît quand on presse. Faire défiler la matière le long du filet.
- `moulin_aire` : devant la porte ; moulin_terrain le continue de tous les côtés.
- `moulin_arbres` : décor ; cartes à deux faces, découpe par l'alpha, et rochers ; ombre portée utile, sans collision.
- `moulin_axe` : tourne dans les deux sens, sans limite ; course négative = sens des aiguilles vu de dessus = la corde se déroule et la vis descend. Le collier de cuir est resté attaché.
- `moulin_meule` : enfant de moulin_axe ; roule autour de la flèche : 0,97 tour par tour de piste (0,60 m de l'axe, rayon 0,62 m).
- `moulin_charpente` : la poutre du milieu porte le haut de l'axe de la meule.
- `moulin_chemin` : posé sur moulin_terrain ; de l'aire au bas de la pente ; il disparaît vers le village.
- `moulin_herbes` : décor ; touffes d'herbe sèche et fenouil, cartes à deux faces ; ni collision ni Lumen.
- `moulin_mur_fond` : deux fentes d'aération, traversantes.
- `moulin_mur_porte` : face intérieure ; les battants et leur cadre sont dans porte_moulin.
- `moulin_olivier_1` : vieil olivier creux.
- `moulin_olivier_1_feuilles` : deux faces, découpe par l'alpha ; à faire trembler au vent.
- `moulin_olivier_1_rameaux` : branches fines.
- `moulin_olivier_2` : vieil olivier creux.
- `moulin_olivier_2_feuilles` : deux faces, découpe par l'alpha ; à faire trembler au vent.
- `moulin_olivier_2_rameaux` : branches fines.
- `moulin_olivier_3` : vieil olivier creux.
- `moulin_olivier_3_feuilles` : deux faces, découpe par l'alpha ; à faire trembler au vent.
- `moulin_olivier_3_rameaux` : branches fines.
- `moulin_pignon_est` : petite fenêtre sans vitre, au-dessus du pressoir.
- `moulin_sol` : piste creusée autour du bassin comprise ; seuil de la porte compris.
- `moulin_talus` : soutient la pente derrière le moulin, éboulé à un endroit.
- `moulin_terrain` : tout le tour du moulin jusqu'à 124 m ; remplace le sol fabriqué par prepare_terrain.py ; le joueur peut marcher sur les 30 premiers mètres.
- `moulin_toit_arriere` : côté montagne.
- `moulin_toit_avant` : côté porte ; le grand trou laisse passer la lune, qui tombe sur la meule.
- `moulin_tuiles` : peau extérieure du toit, au-dessus des roseaux.
- `pressoir` : le trou de la traverse attend la vis (vis_moulin).
- `mouton_pressoir` : descend avec la vis et écrase la pile de scourtins.
- `mulet_licol` : de l'anneau de la façade au licol.
- `mulet_os` : mort attaché, l'abreuvoir à une encolure de trop. Les sabots dans la piste, eux, sont frais.
- `mulet_peau` : peau sèche ; masque « peau_mulet ».
- `olives_case_1` : récolte de cet automne : fraîche, luisante.
- `olives_case_2` : le tas a été entamé à la main.
- `sac_olives_1` : ouvert, plein.
- `sac_olives_2` : noué ; marqué du signe de la troisième famille, tourné vers la salle.
- `sac_olives_3` : couché contre le pignon.
- `panier_moulin_1` : vide.
- `panier_moulin_2` : renversé.
- `pate_bassin` : pâte d'olive sèche ; à remplacer par une pâte mouillée quand la meule a tourné.
- `romaine` : balance ; bat autour de son anneau.
- `scourtins_bas` : sept scourtins pleins de pâte.
- `scourtins_haut` : descend et s'écrase avec mouton_pressoir.
- `scourtin_cheveux` : tressé en cheveux de femmes ; on ne le voit qu'en défaisant la pile.
- `tas_grignons` : on y a pris il y a peu : le foyer a servi.
- `vieille_meule` : appuyée contre le mur ; la première meule du village.

## Arbres et buissons

`game/assets/models/arbres/` : 40 fichiers, 314 204 triangles. Limites et origines en mètres, axes de Blender, chacun autour de son pied. **À répéter, pas à poser une fois** : les places sont dans `arbres/poses.json`, le mode d'emploi dans `docs/LIEUX.md`, « Les arbres en volume ».

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `chene_vert_a` | fixe | 0 0 0 | -2.95 -3.57 -0.56 | 3.63 3.24 6.40 | 23736 | — | — | bois | ecorce_chene_vert |
| `chene_vert_a_feuilles` | fixe | 0 0 0 | -3.60 -4.05 1.87 | 4.15 3.61 6.83 | 14112 | — | — | feuillage | feuilles_chene_vert |
| `chene_vert_a_leger` | fixe | 0 0 0 | -3.65 -4.22 -0.57 | 4.54 3.60 6.89 | 4356 | — | — |  | ecorce_chene_vert, feuilles_chene_vert |
| `chene_vert_b` | fixe | 0 0 0 | -2.45 -2.36 -0.48 | 2.60 2.26 4.60 | 16277 | — | — | bois | ecorce_chene_vert |
| `chene_vert_b_feuilles` | fixe | 0 0 0 | -2.95 -2.80 1.29 | 3.19 2.66 4.96 | 8072 | — | — | feuillage | feuilles_chene_vert |
| `chene_vert_b_leger` | fixe | 0 0 0 | -3.08 -3.04 -0.48 | 3.23 3.04 4.95 | 3435 | — | — |  | ecorce_chene_vert, feuilles_chene_vert |
| `fougere_a` | fixe | 0 0 0 | -1.19 -1.19 -0.14 | 1.15 1.27 1.18 | 160 | — | — | feuillage | fougere_aigle |
| `fougere_a_leger` | fixe | 0 0 0 | -0.95 -1.22 -0.17 | 1.18 1.13 1.02 | 40 | — | — |  | fougere_aigle |
| `fougere_b` | fixe | 0 0 0 | -0.80 -0.67 -0.10 | 0.74 0.86 0.76 | 104 | — | — | feuillage | fougere_aigle |
| `fougere_b_leger` | fixe | 0 0 0 | -0.81 -0.68 -0.06 | 0.55 0.88 0.65 | 26 | — | — |  | fougere_aigle |
| `frene` | fixe | 0 0 0 | -1.86 -2.67 -0.61 | 2.09 2.17 7.96 | 14545 | — | — | bois | ecorce_frene |
| `frene_feuilles` | fixe | 0 0 0 | -2.57 -3.12 3.31 | 2.74 2.70 8.48 | 4840 | — | — | feuillage | feuilles_frene |
| `frene_leger` | fixe | 0 0 0 | -2.62 -3.32 -0.61 | 2.87 2.67 8.62 | 3607 | — | — |  | ecorce_frene, feuilles_frene |
| `houx` | fixe | 0 0 0 | -1.62 -1.66 -0.15 | 1.45 1.46 3.08 | 9784 | — | — | feuillage | ecorce_frene, feuilles_houx |
| `houx_leger` | fixe | 0 0 0 | -1.73 -1.68 -0.15 | 1.60 1.51 3.15 | 1208 | — | — |  | ecorce_frene, feuilles_houx |
| `lentisque_a` | fixe | 0 0 0 | -1.40 -1.53 -0.15 | 1.39 1.26 1.86 | 7420 | — | — | feuillage | ecorce_chene_vert, feuilles_lentisque |
| `lentisque_a_leger` | fixe | 0 0 0 | -1.49 -1.74 -0.15 | 1.61 1.28 1.88 | 923 | — | — |  | ecorce_chene_vert, feuilles_lentisque |
| `lentisque_b` | fixe | 0 0 0 | -1.10 -1.13 -0.22 | 1.27 1.04 1.33 | 3981 | — | — | feuillage | ecorce_chene_vert, feuilles_lentisque |
| `lentisque_b_leger` | fixe | 0 0 0 | -1.14 -1.24 -0.28 | 1.36 1.14 1.55 | 549 | — | — |  | ecorce_chene_vert, feuilles_lentisque |
| `lentisque_c` | fixe | 0 0 0 | -1.78 -1.55 -0.15 | 1.47 1.82 2.45 | 13489 | — | — | feuillage | ecorce_chene_vert, feuilles_lentisque |
| `lentisque_c_leger` | fixe | 0 0 0 | -1.93 -1.76 -0.19 | 1.66 1.96 2.58 | 1535 | — | — |  | ecorce_chene_vert, feuilles_lentisque |
| `olivier_a` | fixe | 0 0 0 | -2.29 -2.62 -0.52 | 3.03 2.74 4.54 | 15333 | — | — | bois | ecorce_ancienne |
| `olivier_a_feuilles` | fixe | 0 0 0 | -2.68 -3.06 1.78 | 3.37 3.08 4.86 | 7816 | — | — | feuillage | feuilles_olivier |
| `olivier_a_leger` | fixe | 0 0 0 | -2.96 -3.18 -0.52 | 3.80 3.18 5.10 | 3248 | — | — |  | ecorce_ancienne, feuilles_olivier |
| `olivier_b` | fixe | 0 0 0 | -3.78 -3.58 -0.56 | 2.89 3.35 5.29 | 22794 | — | — | bois | ecorce_ancienne |
| `olivier_b_feuilles` | fixe | 0 0 0 | -4.16 -4.05 1.66 | 3.30 3.80 5.55 | 11664 | — | — | feuillage | feuilles_olivier |
| `olivier_b_leger` | fixe | 0 0 0 | -4.44 -4.25 -0.57 | 3.56 4.35 6.05 | 3820 | — | — |  | ecorce_ancienne, feuilles_olivier |
| `zeen_a` | fixe | 0 0 0 | -8.00 -8.19 -0.77 | 7.94 6.98 22.18 | 47510 | — | — | bois | ecorce_zeen |
| `zeen_a_feuilles` | fixe | 0 0 0 | -8.72 -8.87 6.64 | 8.57 7.52 22.59 | 4444 | — | — | feuillage | feuilles_zeen |
| `zeen_a_leger` | fixe | 0 0 0 | -9.02 -9.58 -0.78 | 8.53 8.15 22.88 | 5369 | — | — |  | ecorce_zeen, feuilles_zeen |
| `zeen_b` | fixe | 0 0 0 | -4.15 -4.45 -0.58 | 5.16 5.66 18.12 | 25938 | — | — | bois | ecorce_zeen |
| `zeen_b_feuilles` | fixe | 0 0 0 | -4.66 -5.05 8.05 | 5.54 6.47 18.62 | 2236 | — | — | feuillage | feuilles_zeen |
| `zeen_b_leger` | fixe | 0 0 0 | -5.39 -5.74 -0.58 | 6.15 6.80 19.14 | 3866 | — | — |  | ecorce_zeen, feuilles_zeen |
| `zeen_c` | fixe | 0 0 0 | -1.94 -1.84 -0.45 | 2.12 2.26 11.74 | 11793 | — | — | bois | ecorce_zeen |
| `zeen_c_feuilles` | fixe | 0 0 0 | -2.65 -2.36 5.62 | 2.71 3.01 12.27 | 988 | — | — | feuillage | feuilles_zeen |
| `zeen_c_leger` | fixe | 0 0 0 | -3.21 -2.90 -0.45 | 2.96 3.27 12.30 | 3130 | — | — |  | ecorce_zeen, feuilles_zeen |
| `zeen_loin_a` | fixe | 0 0 0 | -6.90 -6.55 -0.63 | 8.64 5.76 21.91 | 828 | — | — |  | ecorce_zeen, feuilles_zeen |
| `zeen_loin_b` | fixe | 0 0 0 | -5.52 -4.98 -0.56 | 3.68 5.87 18.43 | 729 | — | — |  | ecorce_zeen, feuilles_zeen |
| `zeen_mort` | fixe | 0 0 0 | -1.29 -1.55 -0.59 | 1.63 1.74 9.18 | 9000 | — | — | bois | ecorce_zeen |
| `zeen_mort_leger` | fixe | 0 0 0 | -1.25 -1.55 -0.59 | 1.62 1.71 9.19 | 1499 | — | — |  | ecorce_zeen |

Notes :

- `chene_vert_a` : chêne vert ; modèle à répéter, voir poses.json.
- `chene_vert_a_feuilles` : deux faces, découpe par l'alpha ; à poser avec chene_vert_a.
- `chene_vert_a_leger` : le même, léger, à plus de douze mètres du joueur.
- `chene_vert_b` : chêne vert en cépée ; modèle à répéter, voir poses.json.
- `chene_vert_b_feuilles` : deux faces, découpe par l'alpha ; à poser avec chene_vert_b.
- `chene_vert_b_leger` : le même, léger, à plus de douze mètres du joueur.
- `fougere_a` : fougère aigle rouillée ; modèle à répéter, voir poses.json.
- `fougere_a_leger` : la même, légère.
- `fougere_b` : fougère aigle rouillée ; modèle à répéter, voir poses.json.
- `fougere_b_leger` : la même, légère.
- `frene` : frêne étêté pour nourrir les bêtes ; modèle à répéter, voir poses.json.
- `frene_feuilles` : deux faces, découpe par l'alpha ; à poser avec frene.
- `frene_leger` : le même, léger, à plus de douze mètres du joueur.
- `houx` : houx et ses baies ; modèle à répéter, voir poses.json.
- `houx_leger` : le même, léger, à plus de huit mètres du joueur.
- `lentisque_a` : lentisque ; modèle à répéter, voir poses.json.
- `lentisque_a_leger` : le même, léger, à plus de huit mètres du joueur.
- `lentisque_b` : lentisque ; modèle à répéter, voir poses.json.
- `lentisque_b_leger` : le même, léger, à plus de huit mètres du joueur.
- `lentisque_c` : lentisque ; modèle à répéter, voir poses.json.
- `lentisque_c_leger` : le même, léger, à plus de huit mètres du joueur.
- `olivier_a` : olivier ; modèle à répéter, voir poses.json.
- `olivier_a_feuilles` : deux faces, découpe par l'alpha ; à poser avec olivier_a.
- `olivier_a_leger` : le même, léger, à plus de douze mètres du joueur.
- `olivier_b` : vieil olivier ; modèle à répéter, voir poses.json.
- `olivier_b_feuilles` : deux faces, découpe par l'alpha ; à poser avec olivier_b.
- `olivier_b_leger` : le même, léger, à plus de douze mètres du joueur.
- `zeen_a` : vieux chêne zéen ; modèle à répéter, voir poses.json.
- `zeen_a_feuilles` : deux faces, découpe par l'alpha ; à poser avec zeen_a.
- `zeen_a_leger` : le même, léger, à plus de douze mètres du joueur.
- `zeen_b` : chêne zéen ; modèle à répéter, voir poses.json.
- `zeen_b_feuilles` : deux faces, découpe par l'alpha ; à poser avec zeen_b.
- `zeen_b_leger` : le même, léger, à plus de douze mètres du joueur.
- `zeen_c` : jeune chêne zéen ; modèle à répéter, voir poses.json.
- `zeen_c_feuilles` : deux faces, découpe par l'alpha ; à poser avec zeen_c.
- `zeen_c_leger` : le même, léger, à plus de douze mètres du joueur.
- `zeen_loin_a` : chêne zéen pour le fond du bois, à plus de vingt mètres ; modèle à répéter, voir poses.json.
- `zeen_loin_b` : chêne zéen pour le fond du bois, à plus de vingt mètres ; modèle à répéter, voir poses.json.
- `zeen_mort` : chêne mort, étêté par une tempête ; modèle à répéter, voir poses.json.
- `zeen_mort_leger` : le même, léger.

## La source (*tala*)

`game/assets/models/source/` : 80 fichiers, 423 749 triangles (sans les pièces de rechange : 115216). Limites et origines en mètres, axes de Blender, **repère propre à la source** : parvis à z = 0, origine au milieu, au pied des arcs ; voûte de y = 0 à 4,2, parvis de y = 0 à -5, roche derrière.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `abreuvoir_source` | fixe | 0 0 0 | 1.55 -6.00 -0.65 | 3.77 -5.10 0.02 | 4020 | — | — | pierre | pierre_source |
| `bague_source` | libre | 0.300 -1.020 -0.043 | 0.29 -1.03 -0.05 | 0.31 -1.01 -0.03 | 717 | — | 0,006 kg | argent | argent_grave, corail |
| `bracelet_moitie` | libre | 0.978 3.429 0.076 | 0.94 3.40 0.06 | 1.02 3.46 0.09 | 8282 | — | 0,031 kg | argent | argent_emaille, argent_use, corail |
| `bassin_becs` | fixe | 0 0 0 | -0.81 1.77 -0.07 | 1.51 3.00 0.45 | 3539 | — | — | pierre | fond_source, pierre_source |
| `bassin_cruches` | fixe | 0 0 0 | -0.86 -1.43 -0.11 | 0.86 -0.50 1.12 | 6889 | — | — | pierre | fond_source, pierre_source |
| `bassin_oeil` | fixe | 0 0 0 | -1.32 2.44 -0.07 | 2.03 4.45 1.03 | 10796 | — | — | pierre | fond_source, pierre_source |
| `bassine_linge` | fixe | 0 0 0 | -0.56 -3.22 0.03 | -0.27 -2.95 0.18 | 5442 | — | — | tissu mouillé | robe_fleurie |
| `bassine_source` | fixe | 0 0 0 | -0.71 -3.30 0.02 | -0.21 -2.80 0.15 | 1956 | — | — | métal émaillé | email_blanc, email_bleu |
| `linge_source` | fixe | 0 0 0 | -3.21 -4.29 0.24 | -2.46 -3.69 0.43 | 4114 | — | — | tissu mouillé | fouta_rayee |
| `battoir_source` | libre | -1.369 -4.387 0.438 | -1.58 -4.50 0.40 | -1.16 -4.28 0.48 | 664 | — | 0,45 kg | bois | bois_mouille |
| `savon_source` | libre | -1.620 -4.240 0.406 | -1.66 -4.27 0.39 | -1.58 -4.21 0.43 | 420 | — | 0,12 kg | savon | cire_use |
| `bords_parvis` | fixe | 0 0 0 | -5.40 -8.02 -0.78 | 4.98 -5.09 2.60 | 32499 | — | — | pierre | pierre_marche, pierre_seche, pierre_source, rocher |
| `boyau_source` | fixe | 0 0 0 | -0.49 4.77 0.17 | 4.11 8.50 1.56 | 4970 | — | — | pierre | noir_use, roche_source |
| `capillaires` | fixe | 0 0 0 | -3.64 -5.63 -0.30 | 3.64 4.99 2.92 | 3904 | — | — | feuillage | capillaire |
| `cresson_source` | fixe | 0 0 0 | -3.37 -5.98 -0.20 | 3.61 2.32 0.39 | 522 | — | — | feuillage | cresson |
| `mousses_source` | fixe | 0 0 0 | -3.61 -5.53 -0.35 | 3.61 4.00 1.04 | 2310 | — | — | mousse | mousse_source |
| `chiffon_voile` | fixe | 0 0 0 | 3.90 -2.90 1.78 | 3.97 -2.75 2.27 | 520 | — | — | tissu | voile_mariee |
| `chiffons_source` | fixe | 0 0 0 | 3.51 -3.65 1.62 | 4.55 -2.01 3.36 | 11700 | — | — | tissu | amendil, coton, coton_file, fouta_rayee, laine_rouge, linceul, robe_fleurie, toile_rouge, vichy_rouge |
| `cruche_cassee` | fixe | 0 0 0 | 0.82 -2.06 0.00 | 1.62 -1.48 0.31 | 3039 | — | — | terre cuite | poterie_kabyle, terre_cuite |
| `cruche_banc_1` | libre | 3.659 -3.421 0.734 | 3.50 -3.58 0.46 | 3.82 -3.27 1.01 | 2996 | — | 2,4 kg | terre cuite | poterie_jarre |
| `cruche_banc_2` | libre | 3.720 -3.863 0.678 | 3.57 -4.01 0.46 | 3.87 -3.71 0.90 | 2466 | — | 2,4 kg | terre cuite | poterie_kabyle |
| `cruche_bec` | libre | 0.020 2.337 0.325 | -0.15 2.18 0.05 | 0.19 2.49 0.60 | 2996 | — | 3,2 kg | terre cuite | poterie_jarre |
| `eau_rigoles` | fixe | 0 0 0 | -1.82 -5.22 -0.06 | 2.66 1.86 -0.03 | 2200 | — | — | eau | eau_source |
| `eau_source_1` | fixe | 0 0 0 | -1.05 2.86 0.90 | 1.75 4.95 0.90 | 699 | — | — | eau | eau_source |
| `eau_source_2` | fixe | 0 0 0 | -0.66 1.92 0.34 | 1.36 2.98 0.34 | 2599 | — | — | eau | eau_source |
| `eau_source_3` | fixe | 0 0 0 | -0.70 -1.28 0.36 | 0.70 -0.50 0.36 | 1699 | — | — | eau | eau_source |
| `eau_source_4` | fixe | 0 0 0 | -3.33 -4.28 0.29 | -1.07 -2.72 0.29 | 899 | — | — | eau | eau_source |
| `eau_source_5` | fixe | 0 0 0 | 1.67 -5.90 -0.20 | 3.65 -5.50 -0.20 | 1300 | — | — | eau | eau_source |
| `flaque_abreuvoir` | fixe | 0 0 0 | 1.35 -6.95 -0.59 | 3.60 -6.04 -0.59 | 899 | — | — | eau | eau_flaque |
| `escalier_source` | fixe | 0 0 0 | -5.35 -6.36 -0.20 | -0.85 -5.05 1.95 | 7702 | — | — | pierre | pierre_marche, versant |
| `feuilles_source` | fixe | 0 0 0 | -3.04 -7.06 -0.64 | 4.16 0.12 0.98 | 696 | — | — | feuillage | feuilles_figue |
| `figuier_source` | fixe | 0 0 0 | 2.18 -3.11 1.15 | 6.25 0.91 6.86 | 13000 | — | — | bois | ecorce_vieux_figuier |
| `figuier_source_feuilles` | fixe | 0 0 0 | 1.17 -4.16 1.73 | 7.77 0.98 7.55 | 3884 | — | — | feuillage | feuilles_figue |
| `figuier_source_rameaux` | fixe | 0 0 0 | 1.39 -4.02 1.81 | 7.64 0.92 7.49 | 9789 | — | — | bois | ecorce_vieux_figuier |
| `filet_abreuvoir` | fixe | 0 0 0 | 2.59 -5.66 -0.21 | 2.61 -5.24 -0.01 | 374 | — | — | eau | filet_source |
| `filet_bec_1` | fixe | 0 0 0 | 0.00 2.32 0.33 | 0.04 2.80 0.85 | 554 | — | — | eau | filet_source |
| `filet_bec_2` | fixe | 0 0 0 | 0.68 2.31 0.33 | 0.72 2.80 0.85 | 554 | — | — | eau | filet_source |
| `filet_pilier` | fixe | 0 0 0 | -0.01 -0.90 0.35 | 0.01 -0.60 0.67 | 464 | — | — | eau | filet_source |
| `interdit_source` | fixe | 0 0 0 | -0.50 -0.51 2.59 | 0.52 -0.50 3.10 | 484 | — | — | bois | pochoir_source |
| `laurier_rose` | fixe | 0 0 0 | -2.71 -10.62 -2.34 | 12.68 -3.43 3.12 | 1352 | — | — | feuillage | laurier_rose |
| `plantes_tala` | fixe | 0 0 0 | -18.77 -22.44 -6.05 | 22.15 7.87 9.68 | 12580 | — | — | feuillage | plantes_sauvages |
| `roseaux_tala` | fixe | 0 0 0 | -1.74 -10.75 -0.50 | 9.91 -2.84 4.80 | 9600 | — | — | feuillage | paille, pousse_verte |
| `lavoir_source` | fixe | 0 0 0 | -3.51 -4.66 -0.17 | -0.69 -2.54 0.51 | 8039 | — | — | pierre | fond_source, pierre_source |
| `lierre_tala` | fixe | 0 0 0 | -6.87 -0.56 1.00 | 5.72 1.95 4.90 | 2148 | — | — | bois | ecorce_ancienne |
| `lierre_tala_feuilles` | fixe | 0 0 0 | -7.12 -1.02 0.93 | 5.94 1.98 5.11 | 4234 | — | — | feuillage | lierre |
| `mariee_loin` | rechange | -1.550 1.300 0.014 | -2.10 0.78 0.02 | -1.01 1.81 1.66 | 26609 | — | — | tissu mouillé | argent_emaille, argent_use, cheveux_noyes, corail, noir_use, peau_noyee, robe_noyee |
| `mariee_loin_voile` | rechange | -1.550 1.300 0.014 | -1.85 1.00 0.03 | -1.25 1.64 1.66 | 30000 | — | — | tissu mouillé | voile_noye |
| `mariee_pres` | rechange | -1.550 1.300 0.014 | -2.10 0.78 0.02 | -1.01 1.81 1.65 | 26607 | — | — | tissu mouillé | argent_emaille, argent_use, cheveux_noyes, corail, noir_use, peau_noyee, robe_noyee |
| `mariee_pres_voile` | rechange | -1.550 1.300 0.014 | -1.85 0.89 0.15 | -1.24 2.16 1.66 | 32000 | — | — | tissu mouillé | voile_noye |
| `mur_ecran` | fixe | 0 0 0 | -5.60 -5.27 -0.10 | -0.82 -4.59 3.02 | 23952 | — | — | pierre | pierre_marche, pierre_seche, rocher |
| `murs_parvis` | fixe | 0 0 0 | -4.36 -5.38 -0.61 | 4.40 -0.42 1.87 | 33499 | — | — | pierre | pierre_marche, pierre_seche, pierre_source, rocher |
| `offrande_bougies` | fixe | 0 0 0 | -2.11 3.27 0.05 | -1.70 3.54 0.11 | 2050 | — | — | cire | cire_use, meche_brulee |
| `offrande_ecuelle` | fixe | 0 0 0 | -2.08 3.37 0.06 | -1.91 3.54 0.11 | 1644 | — | — | terre cuite | poterie_kabyle, semoule_grain |
| `offrande_pierre` | fixe | 0 0 0 | -2.16 3.23 -0.02 | -1.64 3.60 0.06 | 700 | — | — | pierre | pierre_marche |
| `offrande_oeufs` | libre | -1.848 3.510 0.075 | -1.90 3.45 0.05 | -1.80 3.56 0.10 | 672 | — | 0,18 kg | œuf | oeuf |
| `pot_feves` | libre | -1.775 3.364 0.113 | -1.83 3.31 0.06 | -1.72 3.42 0.17 | 4788 | — | 0,55 kg | terre cuite | feves, poterie_kabyle |
| `pas_source` | fixe | 0 0 0 | -1.78 -3.47 -0.05 | -0.58 2.56 0.02 | 420 | — | — | bois | pas_mouilles |
| `place_lampe_1` | fixe | -3.700 0.980 1.060 | -3.77 0.92 1.03 | -3.63 1.04 1.08 | 884 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_2` | fixe | -3.700 2.620 1.063 | -3.77 2.56 1.03 | -3.63 2.69 1.08 | 898 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_3` | fixe | 3.700 0.980 1.059 | 3.63 0.91 1.03 | 3.77 1.04 1.08 | 888 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_4` | fixe | 3.700 2.620 1.057 | 3.63 2.55 1.03 | 3.78 2.69 1.07 | 882 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_5` | fixe | 1.580 3.220 1.022 | 1.50 3.16 1.00 | 1.65 3.29 1.04 | 888 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_6` | fixe | 3.700 -1.620 0.477 | 3.63 -1.67 0.45 | 3.77 -1.56 0.49 | 884 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_7` | fixe | -2.150 -4.720 1.348 | -2.21 -4.78 1.32 | -2.08 -4.65 1.36 | 884 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_8` | fixe | -3.400 -2.650 0.414 | -3.48 -2.72 0.39 | -3.33 -2.57 0.43 | 890 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `place_lampe_9` | fixe | 3.300 -5.230 0.031 | 3.22 -5.30 0.01 | 3.37 -5.15 0.05 | 878 | — | — | pierre | cire_use, meche_brulee, pierre_marche, suie |
| `roche_oeil` | fixe | 0 0 0 | -3.74 3.47 -0.17 | 3.74 4.94 3.35 | 22964 | — | — | pierre | roche_source |
| `savates_source` | libre | -0.604 -3.862 0.038 | -0.75 -3.97 0.01 | -0.46 -3.75 0.07 | 3808 | — | 0,25 kg | plastique | plastique_bleu_use |
| `source_facade` | fixe | 0 0 0 | -4.14 -0.60 -0.08 | 4.15 0.09 3.06 | 22256 | — | — | pierre | pierre_source |
| `source_massif` | fixe | 0 0 0 | -7.90 -0.70 -0.30 | 7.90 6.40 7.42 | 24884 | — | — | pierre | roche_source |
| `source_murs` | fixe | 0 0 0 | -3.85 0.00 -0.08 | 3.85 4.50 1.91 | 7152 | — | — | pierre | argile_ikufan, chaux_source, moellons, pierre_source, voute_source |
| `source_sol` | fixe | 0 0 0 | -3.95 -7.55 -0.07 | 3.95 4.35 0.02 | 14999 | — | — | pierre | dalle_source |
| `source_terrain` | fixe | 0 0 0 | -20.00 -23.00 -7.60 | 24.00 11.00 9.34 | 8999 | — | — | terre | versant |
| `source_terrasse` | fixe | 0 0 0 | 0.93 -8.52 -1.43 | 9.40 -5.12 -0.54 | 7000 | — | — | boue | rue_terre |
| `source_toit` | fixe | 0 0 0 | -4.30 -0.18 3.49 | 4.30 4.95 4.28 | 1500 | — | — | terre | versant |
| `source_tympan` | fixe | 0 0 0 | -4.21 -0.66 1.42 | 4.32 0.00 3.58 | 11622 | — | — | pierre | argile_ikufan, moellons, pierre_source, voute_source |
| `source_voute` | fixe | 0 0 0 | -3.64 -0.02 1.78 | 3.64 4.55 3.15 | 8456 | — | — | pierre | calcite, voute_source |
| `timbale_chaine` | fixe | 0 0 0 | 0.29 -1.35 0.44 | 0.35 -0.50 0.83 | 3760 | — | — | chaîne | fer_rouille |
| `timbale_source` | libre | 0.284 -1.332 0.487 | 0.23 -1.38 0.43 | 0.34 -1.28 0.54 | 638 | — | 0,08 kg | métal | zinc_galva |
| `voile_source` | libre | -1.960 -3.348 0.301 | -2.59 -3.94 0.23 | -1.33 -2.75 0.37 | 9500 | — | 0,15 kg | tissu mouillé | voile_mariee |

Notes :

- `abreuvoir_source` : bord usé par les bêtes.
- `bague_source` : objet à trouver au fond du bassin des cruches : bague d'argent, un corail.
- `bracelet_moitie` : objet à trouver au fond du bassin de l'œil : la seconde moitié du bracelet ; visible quand l'eau a baissé.
- `bassin_becs` : margelle à 0,44 m ; trop-plein à droite, vers la rigole.
- `bassin_cruches` : margelle à 0,46 m, creusée par les cruches ; la bague est au fond.
- `bassin_oeil` : margelle à 1,02 m ; fond à 0,06 m.
- `bassine_linge` : robe mouillée en tas dans la cuvette.
- `bassine_source` : cuvette émaillée.
- `linge_source` : fouta laissée sur la dalle, un pan dans l'eau.
- `battoir_source` : battoir à linge.
- `savon_source` : morceau de savon de Marseille, fondu d'un côté.
- `bords_parvis` : trois marches descendent à l'abreuvoir ; murets du talus.
- `boyau_source` : amorce du passage vers la caverne ; à continuer dans Unreal.
- `capillaires` : fougères des joints mouillés ; deux faces, découpe par l'alpha.
- `cresson_source` : à plat sur l'eau ; deux faces.
- `mousses_source` : coussins de mousse moulés sur la pierre.
- `chiffon_voile` : à regarder : bande déchirée du voile de la mariée ; même étoffe que voile_source, et le nœud est frais.
- `chiffons_source` : chiffons votifs noués aux branches ; vent.
- `cruche_cassee` : cruche tombée, en morceaux.
- `cruche_banc_1` : cruche posée sur le banc.
- `cruche_banc_2` : cruche posée sur le banc.
- `cruche_bec` : cruche oubliée sous le bec 1 : pleine, elle déborde.
- `eau_rigoles` : ce qui court dans les deux rigoles.
- `eau_source_1` : nappe à part, translucide ; à la fin elle descend de 40 cm et découvre le passage.
- `eau_source_4` : le voile flotte dessus.
- `flaque_abreuvoir` : flaque devant l'abreuvoir.
- `escalier_source` : marches de 18 cm, giron de 39 cm.
- `feuilles_source` : feuilles tombées, sur les dalles et sur l'eau ; sans collision.
- `figuier_source` : figuier sauvage pris dans le rocher ; une branche descend derrière le banc.
- `figuier_source_feuilles` : deux faces, découpe par l'alpha ; vent.
- `figuier_source_rameaux` : branches fines ; vent.
- `filet_abreuvoir` : filet du bassin 5.
- `filet_bec_1` : filet du bec 1 ; à masquer quand le bassin 2 s'éteint. Faire défiler la matière le long du filet.
- `filet_bec_2` : filet du bec 2 ; à masquer quand le bassin 2 s'éteint. Faire défiler la matière le long du filet.
- `filet_pilier` : filet du bassin 3.
- `interdit_source` : « Interdit de laver dans les bassins à boire. La commune. » Décalque, sans collision.
- `laurier_rose` : deux faces, découpe par l'alpha ; vent.
- `plantes_tala` : herbe, ronces, fenouil sec, orties ; deux faces, découpe par l'alpha ; vent.
- `roseaux_tala` : cannes ; vent.
- `lavoir_source` : dalles à frotter côté parvis ; le voile flotte dans ce bassin.
- `lierre_tala` : tiges du lierre, sans collision.
- `lierre_tala_feuilles` : deux faces, découpe par l'alpha ; vent.
- `mariee_loin` : la mariée de la source, immobile, tête penchée ; origine entre les pieds, elle regarde vers -Y ; avec mariee_loin_voile, jamais les deux attitudes ensemble.
- `mariee_loin_voile` : son voile trempé, à part : transparent, deux faces, sans collision.
- `mariee_pres` : la mariée de la source, les paumes et le visage contre le voile, bouche ouverte ; origine entre les pieds, elle regarde vers -Y ; avec mariee_pres_voile, jamais les deux attitudes ensemble.
- `mariee_pres_voile` : son voile trempé, à part : transparent, deux faces, sans collision.
- `mur_ecran` : cache la fontaine à qui vient du village ; pierre plate en saillie pour une lampe à x = -2,15.
- `murs_parvis` : murets et bancs.
- `offrande_bougies` : bouts de bougies ; éteintes depuis longtemps, sauf une encore tiède.
- `offrande_ecuelle` : semoule de l'offrande.
- `offrande_pierre` : pierre plate devant l'œil.
- `offrande_oeufs` : trois œufs.
- `pot_feves` : objet à trouver : petit pot plein de fèves, l'offrande de la mariée.
- `pas_source` : traces de pieds nus mouillés, du lavoir au bassin de l'œil ; décalque sans collision, qui peut sécher.
- `place_lampe_1` : place de lampe : niche de gauche, devant. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_2` : place de lampe : niche de gauche, au fond. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_3` : place de lampe : niche de droite, devant. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_4` : place de lampe : niche de droite, au fond. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_5` : place de lampe : margelle du bassin de l'œil. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_6` : place de lampe : banc de droite. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_7` : place de lampe : pierre en saillie du mur écran. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_8` : place de lampe : coin du lavoir. Une lampe posée ici se reflète dans certains bassins seulement.
- `place_lampe_9` : place de lampe : bord du parvis, au-dessus de l'abreuvoir. Une lampe posée ici se reflète dans certains bassins seulement.
- `roche_oeil` : l'ouverture (1,25 m sur 0,80 m) est à moitié noyée ; elle se découvre quand l'eau du bassin 1 baisse, et l'on y passe à genoux.
- `savates_source` : savates de femme, laissées bien rangées au bord du lavoir.
- `source_facade` : année gravée sur la clé de l'arc de gauche.
- `source_massif` : rocher autour et au-dessus de la fontaine.
- `source_murs` : quatre niches pour les lampes.
- `source_sol` : dalles du parvis et du dessous de la voûte, avec leurs deux rigoles ; mouillé partout.
- `source_terrain` : derrière les murs : le joueur n'y va pas.
- `source_terrasse` : terre piétinée devant l'abreuvoir ; le sentier des bêtes repart à droite.
- `source_tympan` : enduit à la chaux au-dessus des arcs, devant et derrière.
- `source_voute` : voûte basse ; il en tombe une goutte de temps en temps.
- `timbale_chaine` : chaîne scellée dans le pilier.
- `timbale_source` : timbale en fer-blanc.
- `voile_source` : objet à trouver : le voile de la mariée ; une main au henné y est imprimée, il en manque une bande.

## La forêt de l'Akfadou

`game/assets/models/foret/` : 91 fichiers, 549 652 triangles (sans les pièces de rechange : 408). Limites et origines en mètres, axes de Blender, **repère propre à la forêt** : origine au pied de la porte du milieu, clairière à z = 0, falaise vers +y ; le sentier arrive de y = -62. Les grands arbres répétés sont dans `arbres/poses.json`, lieu `foret`.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `babouches_seuil` | libre | -2.018 -0.522 0.032 | -2.14 -0.66 0.01 | -1.90 -0.39 0.06 | 12619 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `pantoufles_seuil` | libre | -0.002 -0.499 0.045 | -0.11 -0.63 0.01 | 0.10 -0.37 0.08 | 3205 | — | 0,24 kg | tissu | cordon, laine_ballot, velours_uni |
| `savates_seuil` | libre | 2.044 -0.514 0.036 | 1.93 -0.60 0.01 | 2.16 -0.43 0.06 | 1714 | — | 0,13 kg | plastique | plastique_bleu_use |
| `barriere_poteaux` | fixe | 0 0 0 | -8.24 -57.57 -5.80 | -4.29 -56.09 -4.07 | 1740 | — | — | bois | bois_coupe, ecorce_zeen, fer_rouille, gres_mousse |
| `barriere_foret` | ouvrant | -7.947 -56.431 -3.947 | -8.93 -57.39 -4.88 | -4.22 -56.06 -3.72 | 3640 | tourne autour de +z, de 0 à 95° | 34 kg | bois | bois_gris, fer_rouille, gres_mousse |
| `besace_garde` | fixe | 0 0 0 | 0.77 -21.03 -1.37 | 0.96 -20.70 -0.55 | 6016 | — | — | toile | bache, cordon, cuir_use, fer_rouille, laiton |
| `natte_grotte_1` | fixe | 0 0 0 | -1.63 10.46 -0.35 | -1.05 11.04 -0.30 | 4800 | — | — | paille | alfa_tresse |
| `natte_grotte_2` | fixe | 0 0 0 | -0.39 10.91 -0.38 | 0.19 11.50 -0.33 | 4800 | — | — | paille | alfa_tresse |
| `bol_grotte_1` | libre | -0.978 10.884 -0.059 | -1.04 10.82 -0.08 | -0.91 10.95 -0.03 | 1260 | — | 0,22 kg | terre cuite | poterie_kabyle |
| `bol_grotte_2` | libre | -0.462 11.075 -0.058 | -0.53 11.01 -0.08 | -0.40 11.14 -0.03 | 1260 | — | 0,22 kg | terre cuite | terre_cuite |
| `cuillere_grotte_1` | libre | -0.972 11.025 -0.076 | -1.06 10.99 -0.09 | -0.88 11.06 -0.06 | 520 | — | 0,03 kg | bois | bois_vieux |
| `cuillere_grotte_2` | libre | -0.549 11.176 -0.076 | -0.58 11.08 -0.09 | -0.52 11.27 -0.06 | 520 | — | 0,03 kg | bois | bois_vieux |
| `lampe_table` | libre | -0.839 11.256 -0.011 | -0.90 11.18 -0.08 | -0.78 11.33 0.06 | 3728 | — | 0,35 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `plat_grotte` | libre | -0.721 10.980 -0.046 | -0.92 10.79 -0.08 | -0.53 11.17 -0.01 | 3672 | — | 2,1 kg | bois | cedre, semoule_grain |
| `table_grotte` | libre | -0.720 10.980 -0.216 | -1.09 10.61 -0.36 | -0.35 11.35 -0.07 | 1824 | — | 6,5 kg | bois | bois_vieux |
| `bracelets_pendus_1` | libre | -3.050 -0.950 2.917 | -3.10 -1.00 1.39 | -3.00 -0.89 2.98 | 4096 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_2` | libre | -1.220 -0.620 2.776 | -1.26 -0.66 1.61 | -1.17 -0.57 2.84 | 3938 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_3` | libre | -0.860 -0.860 2.960 | -0.91 -0.91 1.49 | -0.81 -0.82 3.02 | 4902 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_4` | libre | 0.920 -0.700 2.787 | 0.87 -0.75 1.57 | 0.97 -0.65 2.85 | 3562 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_5` | libre | 1.180 -0.980 3.066 | 1.13 -1.04 1.45 | 1.24 -0.93 3.13 | 4706 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_6` | libre | 3.020 -0.800 2.782 | 2.96 -0.85 1.42 | 3.07 -0.76 2.85 | 4734 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `bracelets_pendus_7` | libre | -0.100 -1.420 3.284 | -0.15 -1.48 1.85 | -0.04 -1.37 3.35 | 3946 | — | 0,35 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `cadre_porte_voix_1` | fixe | 0 0 0 | -2.60 0.03 0.00 | -1.50 0.18 1.91 | 2133 | — | — | bois | bois_vieux, fer_rouille, platre_casse |
| `cadre_porte_voix_2` | fixe | 0 0 0 | -0.55 -0.02 0.00 | 0.55 0.16 1.90 | 2134 | — | — | bois | bois_bleu, fer_rouille, platre_casse |
| `cadre_porte_voix_3` | fixe | 0 0 0 | 1.51 0.02 0.00 | 2.59 0.17 1.90 | 2134 | — | — | tôle | fer_rouille, platre_casse, tole_verte |
| `carnet_garde` | libre | 0.336 -20.468 -1.974 | 0.22 -20.60 -1.98 | 0.46 -20.34 -1.97 | 236 | — | 0,16 kg | papier | bois_vieux, papiers_foret |
| `carnet_garde_ouvert` | rechange | 0 0 0 | 0.15 -20.56 -1.97 | 0.50 -20.28 -1.97 | 408 | — | 0,16 kg | papier | papiers_foret |
| `chaise_foret_1` | libre | -2.445 -3.261 0.419 | -2.72 -3.55 -0.01 | -2.18 -2.98 0.84 | 3198 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chaise_foret_2` | libre | -1.279 -3.932 0.415 | -1.54 -4.20 -0.01 | -1.02 -3.66 0.84 | 3198 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chaise_foret_3` | libre | 0.028 -4.136 0.416 | -0.20 -4.39 0.00 | 0.26 -3.88 0.83 | 3198 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chaise_foret_4` | libre | 1.293 -3.873 0.407 | 1.04 -4.14 -0.01 | 1.54 -3.60 0.83 | 3198 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chaise_foret_5` | libre | 2.526 -3.211 0.412 | 2.25 -3.50 -0.01 | 2.81 -2.93 0.84 | 3198 | — | 3,4 kg | métal et bois | bois_verni, caoutchouc, fer_rouille, metal_peint |
| `chene_creux` | fixe | 0 0 0 | -1.33 -23.18 -3.57 | 2.14 -19.05 4.31 | 18221 | — | — | bois | bois_pourri, ecorce_ancienne, ecorce_zeen |
| `chene_creux_lierre` | fixe | 0 0 0 | 0.09 -21.99 -2.16 | 1.62 -19.76 1.53 | 1568 | — | — | feuillage | lierre |
| `chene_creux_sol` | fixe | 0 0 0 | -1.15 -21.62 -2.03 | 1.10 -19.98 -1.83 | 924 | — | — | feuilles | litiere_zeen |
| `chevilles_mur` | fixe | 0 0 0 | -2.36 9.93 1.10 | -1.49 12.40 1.36 | 1056 | — | — | bois | bois_coupe, bois_vieux |
| `tresse_mur_1` | libre | -1.506 12.287 1.308 | -1.54 12.25 0.32 | -1.45 12.35 1.33 | 5018 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_10` | libre | -2.068 10.591 1.147 | -2.13 10.56 0.28 | -2.04 10.66 1.17 | 4342 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_11` | libre | -1.908 10.369 1.303 | -1.96 10.34 0.32 | -1.87 10.43 1.33 | 5000 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_12` | libre | -1.887 10.095 1.141 | -1.95 10.06 0.41 | -1.85 10.15 1.16 | 3648 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_13` | libre | -1.915 10.076 1.134 | -1.98 10.05 0.12 | -1.88 10.14 1.16 | 5054 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_14` | libre | -1.522 10.037 1.325 | -1.58 10.00 0.32 | -1.49 10.10 1.35 | 5036 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_2` | libre | -1.530 12.311 1.301 | -1.56 12.28 0.50 | -1.46 12.38 1.32 | 3762 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_3` | libre | -1.720 12.163 1.166 | -1.76 12.12 0.55 | -1.66 12.23 1.19 | 2972 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_4` | libre | -1.743 11.870 1.295 | -1.78 11.84 0.43 | -1.70 11.94 1.32 | 4324 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_5` | libre | -2.072 11.676 1.157 | -2.11 11.65 0.47 | -2.02 11.75 1.18 | 3104 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_6` | libre | -2.104 11.685 1.150 | -2.15 11.66 0.19 | -2.05 11.76 1.17 | 4952 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_7` | libre | -2.083 11.395 1.310 | -2.13 11.36 0.60 | -2.04 11.46 1.33 | 3140 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_8` | libre | -1.929 10.877 1.343 | -1.98 10.84 0.44 | -1.89 10.94 1.37 | 4408 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `tresse_mur_9` | libre | -1.962 10.871 1.336 | -2.02 10.84 0.65 | -1.92 10.93 1.36 | 3104 | — | 0,32 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |
| `encadrement_fond` | fixe | 0 0 0 | -1.10 12.99 -0.38 | 0.40 13.67 1.75 | 12586 | — | — | pierre | bois_vieux, pierre |
| `porte_fond` | ouvrant | 0.130 13.470 -0.260 | -0.83 13.41 -0.25 | 0.13 13.52 1.54 | 23412 | tourne autour de +z, de 0 à 95° | 38 kg | bois | bois_vieux, fer_rouille, noir_use, porte_sculptee |
| `falaise_droite` | fixe | 0 0 0 | 5.09 -4.40 -0.80 | 15.51 1.24 8.31 | 11792 | — | — | pierre | gres_mousse |
| `falaise_gauche` | fixe | 0 0 0 | -15.50 -5.10 -0.80 | -5.10 1.25 8.29 | 11663 | — | — | pierre | gres_mousse |
| `falaise_haut` | fixe | 0 0 0 | -5.30 -2.08 4.60 | 5.30 1.58 8.33 | 6605 | — | — | pierre | gres_mousse |
| `falaise_milieu` | fixe | 0 0 0 | -5.30 -2.57 -0.45 | 5.30 1.58 4.80 | 20673 | — | — | pierre | gres_mousse |
| `feuilles_mortes_foret` | fixe | 0 0 0 | -9.29 -66.46 -6.01 | 6.62 -0.56 0.20 | 12480 | — | — | feuilles | feuilles_sol |
| `foret_sentier` | fixe | 0 0 0 | -8.11 -65.89 -6.07 | 5.70 -7.70 0.04 | 9856 | — | — | boue | sentier_foret |
| `foret_terrain` | fixe | 0 0 0 | -48.00 -88.00 -11.93 | 48.00 44.00 16.93 | 17000 | — | — | feuilles | litiere_zeen |
| `foyer_grotte` | fixe | 0 0 0 | 0.55 10.64 -0.38 | 1.49 11.56 -0.18 | 2546 | — | — | cendre | cendre_fine, charbon_bois, gres_mousse |
| `foyer_grotte_braises` | fixe | 0 0 0 | 0.83 10.89 -0.30 | 1.18 11.33 -0.24 | 3066 | — | — | gravier | braise_vive, charbon_bois |
| `foyer_grotte_buches` | fixe | 0 0 0 | 0.56 10.67 -0.27 | 1.38 11.49 -0.17 | 640 | — | — | bois | charbon_bois, ecorce_zeen |
| `grotte_galerie` | fixe | 0 0 0 | -2.81 0.42 -0.69 | 3.57 13.64 2.04 | 23231 | — | — | pierre | roche_caverne |
| `grotte_mur` | fixe | 0 0 0 | -3.62 -0.42 -0.20 | 3.62 0.39 3.02 | 21000 | — | — | pierre | ecorce_zeen, gres_mousse, pierre_marche, pierre_seche |
| `grotte_seuil` | fixe | 0 0 0 | -3.42 -1.12 -0.07 | 3.42 0.55 0.03 | 2599 | — | — | terre | sol_caverne |
| `grotte_sol` | fixe | 0 0 0 | -3.10 0.42 -0.38 | 4.00 13.62 0.03 | 9000 | — | — | terre | sol_caverne |
| `pierres_lampes` | fixe | 0 0 0 | -2.90 -0.62 -0.03 | 2.87 -0.25 0.12 | 570 | — | — | pierre | gres_mousse |
| `lampe_porte_1` | libre | -2.710 -0.440 0.094 | -2.78 -0.56 0.09 | -2.64 -0.37 0.28 | 3728 | — | 0,6 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lampe_porte_2` | libre | -0.660 -0.440 0.113 | -0.73 -0.56 0.11 | -0.59 -0.37 0.29 | 3728 | — | 0,6 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lampe_porte_3` | libre | 2.710 -0.440 0.093 | 2.64 -0.56 0.09 | 2.78 -0.37 0.27 | 3728 | — | 0,6 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lanterne_garde` | libre | 0.530 -21.237 -1.867 | 0.43 -21.35 -1.99 | 0.63 -21.13 -1.74 | 6756 | — | 0,9 kg | métal | fer_rouille, laiton, meche_brulee, verre_lampe, zinc_galva |
| `miroir_grotte` | fixe | 0 0 0 | -0.33 0.97 0.01 | 0.31 1.26 1.74 | 1674 | — | — | bois | bois_blanc, miroir_pique, noyer_use |
| `miroir_grotte_drap` | fixe | 0 0 0 | -0.40 0.94 0.43 | 0.31 1.30 1.79 | 13468 | — | — | tissu | drap_lave |
| `panneau_foret` | fixe | 0 0 0 | -9.43 -59.64 -5.82 | -8.14 -59.19 -3.63 | 3324 | — | — | bois | bois_gris, fer_rouille, noir_use, papiers_foret |
| `passerelle` | fixe | 0 0 0 | 1.39 -45.41 -5.05 | 4.88 -38.69 -4.35 | 19240 | — | — | bois | bois_gris, ecorce_zeen, fer_rouille, noir_use |
| `passerelle_garde_corps` | fixe | 0 0 0 | 2.41 -45.23 -5.09 | 4.96 -39.18 -3.54 | 5844 | — | — | bois | bois_coupe, bois_gris, corde_alfa, ecorce_zeen |
| `passerelle_pierres` | fixe | 0 0 0 | 1.10 -45.67 -5.06 | 5.17 -38.33 -4.26 | 1900 | — | — | pierre | gres_mousse |
| `passerelle_planche` | libre | 3.051 -42.099 -4.761 | 2.61 -42.43 -5.06 | 3.50 -41.76 -4.46 | 552 | — | 5 kg | bois | bois_gris |
| `porte_voix_1` | ouvrant | -2.484 0.070 0.022 | -2.48 0.02 0.02 | -1.61 0.12 1.82 | 15932 | tourne autour de +z, de 0 à -108° | 34 kg | bois | bois_fume, bois_vieux, corde_alfa, fer_rouille |
| `porte_voix_2` | ouvrant | -0.434 0.070 0.022 | -0.45 0.02 0.02 | 0.43 0.13 1.82 | 8244 | tourne autour de +z, de 0 à -108° | 27 kg | bois | bois_bleu, fer_rouille, laiton, noir_use |
| `porte_voix_3` | ouvrant | 1.616 0.070 0.022 | 1.60 0.01 0.02 | 2.48 0.11 1.82 | 13634 | tourne autour de +z, de 0 à -108° | 31 kg | tôle | alu, crepe_noir, fer_rouille, noir_use, tole_verte |
| `racines_sentier` | fixe | 0 0 0 | -9.55 -63.51 -6.52 | 8.15 -8.35 0.85 | 12082 | — | — | bois | ecorce_zeen |
| `rochers_foret` | fixe | 0 0 0 | -10.34 -36.14 -4.43 | 10.56 -1.15 3.77 | 12728 | — | — | pierre | gres_mousse |
| `ruisseau_eau` | fixe | 0 0 0 | -21.00 -45.69 -7.31 | 16.92 -36.72 -4.56 | 2600 | — | — | eau | eau_source |
| `ruisseau_fond` | fixe | 0 0 0 | -21.00 -45.69 -7.44 | 16.92 -36.59 -4.38 | 2600 | — | — | gravier | fond_source |
| `ruisseau_pierres` | fixe | 0 0 0 | -20.06 -43.59 -7.01 | 16.00 -36.34 -4.04 | 11346 | — | — | pierre | gres_mousse |
| `tronc_couche` | fixe | 0 0 0 | -1.37 -35.83 -3.16 | 7.89 -31.74 -1.35 | 5813 | — | — | bois | bois_pourri, ecorce_zeen, mousse_source |
| `tronc_couche_racines` | fixe | 0 0 0 | 6.92 -34.42 -4.48 | 8.73 -30.53 0.09 | 11184 | — | — | terre | ecorce_zeen, gres_mousse, sentier_foret |
| `voix_niche` | fixe | 0 0 0 | -0.92 0.40 -0.10 | 0.94 1.57 2.24 | 4477 | — | — | pierre | roche_caverne |
| `voix_terre` | fixe | 0 0 0 | -2.82 0.24 -0.08 | -1.26 0.81 2.24 | 10769 | — | — | terre | ecorce_frene, rue_terre |
| `voix_terre_tresse` | libre | -1.920 0.545 1.860 | -1.97 0.41 1.23 | -1.89 0.60 1.89 | 2120 | — | 0,09 kg | argent | argent_emaille, argent_use, cheveux_feutres, corail, laine_rouge |

Notes :

- `babouches_seuil` : des babouches d'homme.
- `pantoufles_seuil` : les pantoufles rouges de Nna Tassadit.
- `savates_seuil` : des savates d'enfant, mouillées.
- `barriere_foret` : tourne sur sa broche ; à livrer entrouverte de 40° : quelqu'un est passé.
- `besace_garde` : tient le carnet au départ si on préfère ; ne s'ouvre pas.
- `natte_grotte_1` : creusée par qui s'y assoit.
- `natte_grotte_2` : neuve.
- `bol_grotte_1` : ébréché par l'usage.
- `bol_grotte_2` : neuf : il attend quelqu'un.
- `lampe_table` : allumée.
- `plat_grotte` : couscous encore tiède ; la part du bord est entamée d'un côté.
- `bracelets_pendus_1` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_2` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_3` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_4` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_5` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_6` : suspendus par leur origine ; le vent les fait tinter.
- `bracelets_pendus_7` : suspendus par leur origine ; le vent les fait tinter.
- `carnet_garde` : à lire : carnet_garde_ouvert.
- `carnet_garde_ouvert` : à montrer quand le joueur lit le carnet ; texte dans docs/TEXTES.md.
- `chaise_foret_1` : les mêmes que devant la maison.
- `chaise_foret_2` : les mêmes que devant la maison.
- `chaise_foret_3` : les mêmes que devant la maison ; tournée vers le bois.
- `chaise_foret_4` : les mêmes que devant la maison.
- `chaise_foret_5` : les mêmes que devant la maison.
- `chene_creux` : cachette : entrée de 0,72 m tournée vers le sentier, creux de 1,25 m.
- `chene_creux_lierre` : deux faces, découpé par l'alpha.
- `chevilles_mur` : celle du milieu est vide, fraîchement taillée.
- `tresse_mur_1` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_10` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_11` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_12` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_13` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_14` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_2` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_3` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_4` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_5` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_6` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_7` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_8` : suspendue par son origine ; tinte quand on la frôle.
- `tresse_mur_9` : suspendue par son origine ; tinte quand on la frôle.
- `porte_fond` : la même que porte_ancienne du couloir, vue de l'autre côté : cette fois, c'est le joueur qui frappe.
- `falaise_milieu` : bouche de la grotte : 6,5 m de large, 2,8 m de haut.
- `feuilles_mortes_foret` : deux faces, découpé par l'alpha, sans ombre portée ni collision.
- `foret_sentier` : posé sur foret_terrain ; coupé par le ruisseau.
- `foret_terrain` : tout le bois, de l'arrivée au-dessus de la falaise ; le joueur reste sur le sentier et dans la clairière.
- `foyer_grotte_braises` : braise_vive : matière lumineuse, à faire palpiter ; seule lumière de la salle avec la lampe de la table.
- `grotte_galerie` : passage de 9 m derrière la porte de droite, salle ronde de 4,9 m sur 4,3 m ; on s'y baisse au milieu (1,32 m).
- `grotte_mur` : trois ouvertures de 0,98 m sur 1,90 m, à x = -2,05, 0 et 2,05.
- `lampe_porte_1` : lampe à huile, une par porte.
- `lampe_porte_2` : lampe à huile, une par porte.
- `lampe_porte_3` : lampe à huile, une par porte.
- `lanterne_garde` : éteinte, vide ; verre_lampe comme les autres lampes.
- `miroir_grotte` : miroir_pique : matière miroir, comme les autres ; ne reflète pas le joueur mais ce qui est derrière lui.
- `miroir_grotte_drap` : glissé d'un côté : on voit déjà un coin de la glace.
- `panneau_foret` : texte dans docs/TEXTES.md.
- `passerelle` : collision : une rampe simple de 1,1 m de large.
- `passerelle_planche` : tombe dans le ruisseau au premier passage.
- `porte_voix_1` : porte d'un axxam ; derrière, un mur de terre.
- `porte_voix_2` : porte de maison, un heurtoir en forme de main ; derrière, un miroir couvert.
- `porte_voix_3` : porte de tôle des maisons neuves ; derrière, le passage.
- `racines_sentier` : font trébucher : ralentir un peu le joueur s'il court.
- `ruisseau_eau` : translucide, comme les bassins de la source ; faire glisser l'image vers +x.
- `tronc_couche` : 0,95 m sous le tronc : on passe accroupi.
- `voix_terre` : rien que la colline ; un creux à la hauteur d'un front.
- `voix_terre_tresse` : le bracelet qui tintait derrière la porte de gauche ; pend à une tresse.

## L'école d'Ighil

`game/assets/models/ecole/` : 135 fichiers, 518 884 triangles (sans les pièces de rechange : 100942). Limites et origines en mètres, axes de Blender, **repère propre à l'école** : classe de x = 0 à 8,6 et de y = 0 à 6,2, sol à z = 0, tableau en x = 0 ; réserve de x = -1,90 à -0,22 ; cour vers -y. Les arbres sont dans `arbres/poses.json`, lieu `ecole`.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `pupitre_1` | fixe | 0 0 0 | 2.72 0.19 0.00 | 3.74 1.46 0.76 | 7714 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, noir_use, porcelaine |
| `pupitre_2` | fixe | 0 0 0 | 2.73 2.44 0.00 | 3.78 3.69 0.76 | 7309 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, noir_use, porcelaine |
| `pupitre_3` | fixe | 0 0 0 | 2.65 4.75 0.00 | 3.75 6.04 0.76 | 7904 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, porcelaine |
| `pupitre_4` | fixe | 0 0 0 | 4.25 0.14 0.00 | 5.29 1.41 0.76 | 7900 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, porcelaine |
| `pupitre_5` | fixe | 0 0 0 | 4.20 2.49 0.00 | 5.25 3.75 0.76 | 7711 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, noir_use, porcelaine |
| `pupitre_6` | fixe | 0 0 0 | 4.22 4.59 0.00 | 5.34 5.90 0.76 | 7504 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, porcelaine |
| `pupitre_7` | fixe | 0 0 0 | 5.74 0.22 0.00 | 6.73 1.42 0.76 | 7320 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, noir_use, porcelaine |
| `pupitre_8` | fixe | 0 0 0 | 5.74 2.47 0.00 | 6.78 3.72 0.76 | 7505 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, porcelaine |
| `pupitre_9` | fixe | 0 0 0 | 5.53 5.01 0.00 | 6.62 5.98 1.23 | 7314 | — | 31 kg | bois | bois_pupitre, fer_rouille, laiton, noir_use, porcelaine |
| `abattant_2d` | ouvrant | 2.904 3.376 0.736 | 2.89 3.07 0.66 | 3.29 3.66 0.74 | 586 | tourne autour de (0.05 1.00 0.00), de 0 à -78° | 1,6 kg | bois | bois_pupitre, dessus_pupitre, fer_rouille |
| `abattant_6g` | ouvrant | 4.384 4.995 0.736 | 4.35 4.67 0.66 | 4.78 5.28 0.74 | 586 | tourne autour de (0.12 0.99 0.00), de 0 à -78° | 1,6 kg | bois | bois_pupitre, dessus_pupitre, fer_rouille |
| `abattant_7g` | ouvrant | 5.870 0.527 0.736 | 5.87 0.24 0.66 | 6.24 0.81 0.74 | 586 | tourne autour de +y, de 0 à -78° | 1,6 kg | bois | bois_pupitre, dessus_pupitre, fer_rouille |
| `abattant_8d` | ouvrant | 5.885 3.368 0.736 | 5.87 3.08 0.66 | 6.27 3.67 0.74 | 586 | tourne autour de (-0.05 1.00 0.00), de 0 à -78° | 1,6 kg | bois | bois_pupitre, dessus_pupitre, fer_rouille |
| `abattant_arrache` | libre | 5.680 4.496 0.017 | 5.35 4.23 0.00 | 6.01 4.76 0.03 | 586 | — | 1,6 kg | bois | bois_pupitre, dessus_pupitre, fer_rouille |
| `alphabet_mural` | fixe | 0 0 0 | 1.79 0.00 1.50 | 2.85 0.02 2.26 | 1098 | — | — | papier | laiton, papiers_ecole |
| `horaire_mural` | fixe | 0 0 0 | 7.63 0.00 1.55 | 8.09 0.02 1.89 | 1098 | — | — | papier | laiton, papiers_ecole |
| `carte_murale` | libre | 5.050 0.012 2.580 | 4.40 0.00 1.19 | 5.70 0.04 2.59 | 3232 | — | 1,4 kg | papier | bois_huile, carte_algerie, corde_alfa, fer_rouille |
| `ardoise_bracelets` | libre | 6.340 -0.620 0.293 | 6.17 -0.75 0.29 | 6.50 -0.49 0.31 | 1392 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, coton_file, laiton, toison_brute |
| `ardoise_compte` | libre | 4.638 5.554 0.715 | 4.52 5.40 0.69 | 4.76 5.71 0.73 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_dessin` | libre | 4.584 0.485 0.715 | 4.48 0.34 0.69 | 4.69 0.66 0.74 | 1392 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, coton_file, laiton, toison_brute |
| `ardoise_efface` | libre | 2.995 5.672 0.715 | 2.89 5.53 0.70 | 3.10 5.84 0.73 | 1392 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, coton_file, laiton, toison_brute |
| `ardoise_ghriba` | rechange | 6.067 0.547 0.713 | 5.96 0.40 0.69 | 6.17 0.69 0.73 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_lettres` | libre | 3.064 0.537 0.715 | 2.96 0.39 0.69 | 3.17 0.68 0.73 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_ligne` | libre | 4.607 1.070 0.715 | 4.51 0.93 0.70 | 4.70 1.21 0.73 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_maison` | libre | 3.063 5.090 0.713 | 2.96 4.95 0.69 | 3.17 5.26 0.73 | 1392 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, coton_file, laiton, toison_brute |
| `ardoise_pere` | libre | -1.620 5.350 1.022 | -1.73 5.20 1.02 | -1.51 5.50 1.03 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_porte` | libre | 4.536 4.997 0.591 | 4.44 4.86 0.59 | 4.64 5.14 0.60 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_soleil` | libre | 3.860 2.160 0.004 | 3.69 2.00 0.00 | 4.03 2.32 0.01 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `ardoise_vide` | libre | 6.067 0.547 0.713 | 5.96 0.40 0.69 | 6.17 0.69 0.73 | 816 | — | 0,35 kg | pierre | ardoises_ecole, bois_pupitre, laiton |
| `armoire_ecole` | fixe | 0 0 0 | 8.16 3.99 0.00 | 8.60 5.05 1.95 | 6740 | — | — | bois | bois_blanc, noyer_use |
| `armoire_ecole_porte_d` | ouvrant | 8.189 5.020 0.986 | 8.17 4.52 0.09 | 8.19 5.02 1.88 | 2328 | tourne autour de +z, de 0 à 112° | 5 kg | bois | noyer_use, verre_vitre |
| `armoire_ecole_porte_g` | ouvrant | 8.189 4.020 0.986 | 8.17 4.02 0.09 | 8.19 4.52 1.88 | 3000 | tourne autour de +z, de 0 à -112° | 5 kg | bois | laiton, noir_use, noyer_use, verre_vitre |
| `bac_robinets` | fixe | 0 0 0 | -3.96 -9.42 -0.48 | -3.32 -7.18 0.55 | 8000 | — | — | ciment | ciment_use, laiton, zinc_galva |
| `reserve_fournitures` | fixe | 0 0 0 | -1.85 4.86 0.47 | -1.61 6.06 2.23 | 2272 | — | — | papier | carton, cuir_use, papiers_ecole, toile_rouge, verre_vert |
| `reserve_rayons` | fixe | 0 0 0 | -1.89 4.86 0.00 | -1.55 6.18 2.14 | 4752 | — | — | bois | bois_gris |
| `balai_ecole` | libre | -1.018 6.053 0.748 | -1.12 5.96 0.01 | -0.92 6.14 1.48 | 2528 | — | 0,7 kg | bois | alfa_tresse, bois_gris, corde_alfa |
| `cartes_roulees` | libre | -0.531 6.006 0.851 | -0.74 5.90 0.00 | -0.32 6.12 1.70 | 1956 | — | 3 kg | papier | bois_huile, carton, corde_alfa, coton |
| `livres_ecole` | fixe | 0 0 0 | 8.33 4.04 0.53 | 8.52 4.94 1.82 | 8040 | — | — | papier | carton, cuir_harnais, cuir_use, gros_sel, toile_rouge, tole_verte |
| `balance_ecole` | libre | 8.406 4.780 1.337 | 8.34 4.60 1.25 | 8.47 4.96 1.43 | 1597 | — | 3,1 kg | métal | bois_huile, fonte_grasse, laiton |
| `boulier_ecole` | libre | 8.417 4.250 0.659 | 8.39 4.08 0.53 | 8.45 4.42 0.79 | 5844 | — | 0,9 kg | bois | bois_blanc, bois_pupitre, toile_rouge |
| `mesures_ecole` | libre | 8.416 4.322 0.996 | 8.37 4.10 0.91 | 8.46 4.55 1.08 | 2460 | — | 1,2 kg | métal | zinc_galva |
| `banc_preau` | fixe | 0 0 0 | 3.05 -0.81 -0.16 | 7.25 -0.43 0.29 | 6880 | — | — | ciment | ciment_use |
| `bou_berrak_1` | rechange | 0 0 0 | 5.53 2.45 0.01 | 6.83 3.78 1.78 | 32999 | — | 140 kg | tissu | couverture_berrak, noir_use, peau_berrak, tunique_berrak |
| `bou_berrak_2` | rechange | 0 0 0 | 3.96 2.47 0.01 | 5.31 3.80 1.81 | 33000 | — | 140 kg | tissu | couverture_berrak, noir_use, peau_berrak, tunique_berrak |
| `bou_berrak_3` | rechange | 0 0 0 | 2.16 2.38 0.01 | 3.83 3.71 1.79 | 32999 | — | 140 kg | tissu | couverture_berrak, noir_use, peau_berrak, tunique_berrak |
| `bracelet_ecole` | libre | 6.086 0.667 0.589 | 6.06 0.64 0.59 | 6.11 0.69 0.59 | 740 | — | 0,02 kg | métal | argent_grave, argent_use |
| `bureau_maitre` | fixe | 0 0 0 | 1.67 4.45 0.00 | 2.29 5.75 0.76 | 5676 | — | — | bois | bois_blanc, laiton, noyer_use |
| `bureau_maitre_tiroir` | ouvrant | 1.705 4.806 0.656 | 1.68 4.54 0.60 | 2.16 5.08 0.71 | 1528 | glisse le long de -x, de 0 à 34 cm | 2,4 kg | bois | bois_blanc, laiton, noyer_use |
| `cahiers_maitre` | libre | 1.999 5.538 0.781 | 1.88 5.43 0.76 | 2.12 5.64 0.80 | 540 | — | 0,9 kg | papier | papiers_ecole |
| `cloche_maitre` | libre | 2.140 4.700 0.830 | 2.10 4.66 0.76 | 2.18 4.74 0.90 | 1868 | — | 0,35 kg | métal | bois_pupitre, fer_rouille, laiton |
| `encrier_maitre` | libre | 2.180 5.200 0.780 | 2.12 5.11 0.76 | 2.24 5.29 0.80 | 2484 | — | 0,5 kg | verre | bois_huile, bois_verni, noir_use, toile_rouge, verre_the, verre_vert |
| `registre_appel` | libre | 1.920 5.079 0.770 | 1.76 4.96 0.76 | 2.08 5.20 0.78 | 552 | — | 0,7 kg | papier | papiers_ecole, toile_rouge |
| `registre_ouvert` | rechange | 0 0 0 | 1.75 4.87 0.76 | 2.09 5.33 0.77 | 984 | — | 0,7 kg | papier | papiers_ecole |
| `cartable_1` | libre | 2.464 0.292 0.152 | 2.29 0.18 0.00 | 2.64 0.40 0.31 | 3500 | — | 1,6 kg | cuir | cuir_harnais, cuir_use, laiton |
| `cartable_2` | libre | 5.421 2.261 0.152 | 5.25 2.19 0.00 | 5.59 2.33 0.31 | 3500 | — | 1,6 kg | cuir | cuir_harnais, laiton |
| `cartable_3` | libre | 8.229 1.420 0.062 | 8.07 1.24 0.00 | 8.38 1.60 0.13 | 3500 | — | 1,6 kg | cuir | cuir_harnais, cuir_use, laiton |
| `chaise_maitre` | libre | 1.334 5.049 0.459 | 1.07 4.81 0.00 | 1.60 5.29 0.92 | 7500 | — | 4,5 kg | bois | bois_verni, paille |
| `chaussure_ecole` | libre | 8.429 3.647 0.046 | 8.34 3.59 0.00 | 8.52 3.71 0.07 | 6000 | — | 0,16 kg | caoutchouc | coton_file, gomme_blanche, laiton, linceul, toile_rouge |
| `cloche_ecole_potence` | fixe | 0 0 0 | -0.05 -3.51 2.10 | 0.05 -3.28 2.27 | 930 | — | — | métal | fer_rouille, noir_use |
| `cloche_ecole` | ouvrant | 0.000 -3.502 2.226 | -0.09 -3.59 1.39 | 0.09 -3.41 2.23 | 5786 | tourne autour de +y, de 0 à 24° | 2,6 kg | métal | bois_pupitre, cuivre, fer_rouille |
| `cour_ecole_sol` | fixe | 0 0 0 | -4.30 -18.20 -0.50 | 13.30 -0.30 -0.25 | 13000 | — | — | terre | cour_terre |
| `craies_tiroir` | libre | 1.895 4.957 0.632 | 1.85 4.90 0.62 | 1.94 5.01 0.64 | 1100 | — | 0,08 kg | papier | carton, gros_sel |
| `plan_classe` | libre | 1.905 4.726 0.622 | 1.79 4.57 0.62 | 2.02 4.88 0.62 | 240 | — | 0,01 kg | papier | papiers_ecole |
| `dormant_porte_classe` | fixe | 0 0 0 | 0.69 -0.33 -0.15 | 1.71 0.01 2.18 | 2993 | — | — | bois | bois_bleu, facade_chaux, pierre |
| `porte_classe` | ouvrant | 1.607 0.004 1.040 | 0.79 -0.10 0.01 | 1.61 0.06 2.08 | 6504 | tourne autour de +z, de 0 à 104° | 21 kg | bois | bois_bleu, fer_rouille, noir_use, verre_vitre |
| `dormant_porte_reserve` | fixe | 0 0 0 | -0.11 4.98 0.00 | 0.01 5.96 2.10 | 3216 | — | — | bois | bois_bleu |
| `porte_reserve` | ouvrant | 0.004 5.083 1.000 | -0.05 5.08 0.01 | 0.04 5.86 2.00 | 5392 | tourne autour de +z, de 0 à -98° | 11 kg | bois | bois_bleu, fer_rouille, porcelaine |
| `mat_drapeau` | fixe | 0 0 0 | 10.26 -6.74 -0.46 | 10.94 -6.06 7.11 | 3328 | — | — | métal | ciment_use, fer_rouille, laiton, zinc_galva |
| `drisse` | libre | 10.561 -6.396 6.929 | 10.45 -6.45 0.25 | 10.57 -6.30 6.94 | 1996 | — | 0,3 kg | métal | corde_alfa |
| `ecole_facade` | fixe | 0 0 0 | -0.25 -0.34 -0.30 | 8.93 -0.11 4.22 | 17471 | — | — | ciment | beton_coffre, brique_creuse, facade_bleu, facade_chaux, platre_casse, pochoir_ecole |
| `ecole_mur_cour` | fixe | 0 0 0 | 0.00 -0.15 0.00 | 8.60 0.01 3.30 | 11461 | — | — | plâtre | brique_creuse, ecole_bas, ecole_carreaux, ecole_haut, platre_casse |
| `ecole_mur_fond` | fixe | 0 0 0 | 8.59 0.00 0.00 | 8.80 6.20 3.30 | 11601 | — | — | plâtre | brique_creuse, ecole_bas, ecole_carreaux, ecole_haut, platre_casse |
| `ecole_mur_nord` | fixe | 0 0 0 | 0.00 6.19 0.00 | 8.60 6.50 3.30 | 12852 | — | — | plâtre | brique_creuse, ecole_bas, ecole_carreaux, ecole_haut, platre_casse |
| `ecole_mur_tableau` | fixe | 0 0 0 | -0.03 0.00 0.00 | 0.01 6.20 3.30 | 7665 | — | — | plâtre | brique_creuse, ecole_bas, ecole_carreaux, ecole_haut, platre_casse |
| `ecole_plafond` | fixe | 0 0 0 | 0.00 0.00 3.06 | 8.60 6.20 3.48 | 22809 | — | — | plâtre | brique_creuse, cuisine_plafond, fer_rouille, platre_casse |
| `ecole_sol` | fixe | 0 0 0 | 0.00 0.00 -0.12 | 8.60 6.20 0.00 | 14460 | — | — | carrelage | ecole_carreaux, platre_casse |
| `estrade` | fixe | 0 0 0 | 0.01 0.93 0.00 | 1.58 4.47 0.18 | 5200 | — | — | bois | bois_vieux, fer_rouille |
| `fenetre_ecole_1` | fixe | 0 0 0 | 0.95 6.15 0.93 | 2.55 6.51 2.70 | 960 | — | — | bois | bois_bleu, fer_rouille, granito_coule |
| `fenetre_ecole_1_d` | ouvrant | 2.478 6.274 1.825 | 1.75 6.27 1.00 | 2.49 6.31 2.65 | 1792 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_ecole_1_g` | ouvrant | 1.022 6.274 1.825 | 1.01 6.23 1.00 | 1.78 6.31 2.65 | 2296 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_ecole_2` | fixe | 0 0 0 | 3.50 6.15 0.93 | 5.10 6.51 2.70 | 960 | — | — | bois | bois_bleu, fer_rouille, granito_coule |
| `fenetre_ecole_2_d` | ouvrant | 5.029 6.274 1.825 | 4.30 6.27 1.00 | 5.04 6.31 2.65 | 1868 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_ecole_2_g` | ouvrant | 3.571 6.274 1.825 | 3.56 6.23 1.00 | 4.33 6.31 2.65 | 2708 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_ecole_3` | fixe | 0 0 0 | 6.05 6.15 0.93 | 7.65 6.51 2.70 | 960 | — | — | bois | bois_bleu, fer_rouille, granito_coule |
| `fenetre_ecole_3_d` | ouvrant | 7.579 6.274 1.825 | 6.85 6.27 1.00 | 7.59 6.31 2.65 | 1792 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_ecole_3_g` | ouvrant | 6.122 6.274 1.825 | 6.11 6.23 1.00 | 6.88 6.31 2.65 | 3348 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_preau_1` | fixe | 0 0 0 | 2.93 -0.31 1.38 | 4.38 0.05 2.42 | 960 | — | — | bois | bois_bleu, fer_rouille, granito_coule |
| `fenetre_preau_2` | fixe | 0 0 0 | 5.72 -0.31 1.38 | 7.17 0.05 2.42 | 960 | — | — | bois | bois_bleu, fer_rouille, granito_coule |
| `fenetre_preau_1_d` | ouvrant | 2.997 -0.074 1.910 | 2.99 -0.11 1.45 | 3.65 -0.07 2.37 | 1088 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_preau_1_g` | ouvrant | 4.303 -0.074 1.910 | 3.62 -0.11 1.45 | 4.31 -0.03 2.37 | 1636 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_preau_2_d` | ouvrant | 5.796 -0.074 1.910 | 5.79 -0.11 1.45 | 6.45 -0.07 2.37 | 676 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `fenetre_preau_2_g` | ouvrant | 7.104 -0.074 1.910 | 6.42 -0.11 1.45 | 7.11 -0.03 2.37 | 2080 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_bleu, fer_rouille, verre_vitre |
| `feuilles_classe` | fixe | 0 0 0 | 0.65 0.12 -0.01 | 7.91 6.13 0.06 | 672 | — | — | feuilles | feuilles_sol |
| `pages_classe` | fixe | 0 0 0 | 2.22 0.19 0.00 | 7.05 5.99 0.01 | 1200 | — | — | papier | papiers_ecole |
| `verre_casse_classe` | fixe | 0 0 0 | 1.01 5.64 0.00 | 7.60 6.13 0.00 | 2508 | — | — | verre | verre_vitre |
| `feuilles_cour_ecole` | fixe | 0 0 0 | -4.02 -16.23 -0.46 | 12.96 -0.32 -0.07 | 6080 | — | — | feuilles | feuilles_sol |
| `gravats_classe` | fixe | 0 0 0 | 6.11 3.23 -0.01 | 8.22 4.83 0.09 | 7999 | — | — | plâtre | brique_creuse, platre_casse |
| `horloge_ecole` | fixe | 0 0 0 | 0.00 2.51 2.59 | 0.05 2.89 2.96 | 3713 | — | — | métal | bakelite, email_jauni, laiton, noir_use |
| `lampe_ecole_1` | libre | 2.950 3.100 3.299 | 2.77 2.92 2.45 | 3.13 3.28 3.30 | 4616 | — | 1,1 kg | métal | ampoule_poudree, bakelite, coton_file, email_blanc |
| `lampe_ecole_2` | libre | 6.050 3.100 3.299 | 5.83 2.92 2.41 | 6.18 3.28 3.30 | 4616 | — | 1,1 kg | métal | ampoule_poudree, bakelite, coton_file, email_blanc |
| `manteau_rouge` | libre | 8.534 3.760 1.181 | 8.45 3.58 0.51 | 8.58 3.94 1.18 | 3207 | — | 0,8 kg | tissu | coton_file, laine_rouge, porcelaine |
| `tablier_1` | libre | 8.534 0.720 1.181 | 8.48 0.55 0.51 | 8.59 0.88 1.18 | 3130 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_bleu |
| `tablier_12` | libre | 8.534 2.687 1.181 | 8.47 2.52 0.49 | 8.58 2.85 1.18 | 3131 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_bleu |
| `tablier_15` | libre | 8.534 3.224 1.181 | 8.48 3.05 0.59 | 8.58 3.39 1.18 | 3130 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_rose |
| `tablier_4` | libre | 8.534 1.256 1.181 | 8.47 1.09 0.57 | 8.57 1.42 1.18 | 3130 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_rose |
| `tablier_6` | libre | 8.534 1.614 1.181 | 8.47 1.45 0.47 | 8.58 1.78 1.18 | 3130 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_bleu |
| `tablier_9` | libre | 8.534 2.151 1.181 | 8.47 1.98 0.55 | 8.58 2.32 1.18 | 3130 | — | 0,3 kg | tissu | coton_file, porcelaine, tablier_rose |
| `mur_ecole_est` | fixe | 0 0 0 | 12.94 -14.20 -0.65 | 13.38 0.00 1.85 | 8076 | — | — | pierre | ciment_use, moellons_cour |
| `mur_ecole_nord` | fixe | 0 0 0 | -4.02 -0.38 -0.65 | 13.00 0.06 1.85 | 5736 | — | — | pierre | ciment_use, moellons_cour |
| `mur_ecole_ouest` | fixe | 0 0 0 | -4.37 -14.20 -0.65 | -3.94 0.00 1.85 | 8075 | — | — | pierre | ciment_use, moellons_cour |
| `mur_ecole_sud` | fixe | 0 0 0 | -4.00 -14.41 -0.77 | 13.00 -13.91 2.28 | 10999 | — | — | pierre | ciment_use, facade_chaux, moellons_cour |
| `outils_tableau` | fixe | 0 0 0 | 0.00 0.18 1.02 | 0.04 0.82 2.02 | 2124 | — | — | bois | bois_pupitre, fer_rouille, gros_sel, laiton, noir_use |
| `pignons_ecole` | fixe | 0 0 0 | -0.23 -0.30 1.75 | 8.91 6.50 4.15 | 9083 | — | — | ciment | beton_coffre, brique_creuse, facade_chaux, platre_casse |
| `place_ardoise_1` | fixe | 0.034 4.110 0.930 | 0.08 4.00 0.93 | 0.09 4.22 0.94 | 216 | — | — | bois | bois_pupitre |
| `place_ardoise_2` | fixe | 0.034 3.690 0.930 | 0.08 3.58 0.93 | 0.09 3.80 0.94 | 216 | — | — | bois | bois_pupitre |
| `place_ardoise_3` | fixe | 0.034 3.270 0.930 | 0.08 3.16 0.93 | 0.09 3.38 0.94 | 216 | — | — | bois | bois_pupitre |
| `place_ardoise_4` | fixe | 0.034 2.850 0.930 | 0.08 2.75 0.93 | 0.09 2.96 0.94 | 216 | — | — | bois | bois_pupitre |
| `tableau_cadre` | fixe | 0 0 0 | 0.00 0.93 0.85 | 0.12 4.47 2.23 | 3576 | — | — | bois | bois_pupitre, fer_rouille |
| `tableau_panneaux` | fixe | 0 0 0 | 0.02 0.99 0.98 | 0.02 4.41 2.18 | 144 | — | — | bois | tableau_efface |
| `poele_ecole` | fixe | 0 0 0 | 7.71 5.21 0.00 | 8.33 6.20 2.96 | 8994 | — | — | métal | fonte_grasse, tole_noire |
| `poele_ecole_porte` | ouvrant | 7.845 5.460 0.345 | 7.84 5.31 0.27 | 7.96 5.47 0.42 | 1588 | tourne autour de +z, de 0 à -110° | 2,2 kg | métal | chrome, fonte_grasse, noir_use |
| `portail_ecole_d` | ouvrant | 6.388 -14.160 -0.360 | 5.00 -14.21 -0.34 | 6.40 -14.14 1.80 | 3440 | tourne autour de +z, de 0 à -88° | 46 kg | métal | fer_rouille, tole_bleue |
| `portail_ecole_g` | ouvrant | 3.612 -14.160 -0.360 | 3.60 -14.18 -0.34 | 4.87 -13.59 1.80 | 2240 | tourne autour de +z, de 0 à 62° | 46 kg | métal | fer_rouille, tole_bleue |
| `portemanteaux` | fixe | 0 0 0 | 8.51 0.62 1.12 | 8.60 3.86 1.24 | 6000 | — | — | bois | bois_bleu, fer_laque, laiton |
| `preau_poteaux` | fixe | 0 0 0 | -0.22 -3.42 -0.15 | 8.90 -0.28 2.88 | 7660 | — | — | métal | bois_gris, fer_rouille, noir_use, tole_bleue |
| `preau_sol` | fixe | 0 0 0 | -0.22 -3.40 -0.32 | 8.90 -0.30 -0.14 | 5429 | — | — | ciment | ciment_use, cour_dalle, moellons, pochoir_ecole |
| `preau_toit` | fixe | 0 0 0 | -0.32 -3.62 2.48 | 8.98 -0.28 3.06 | 13000 | — | — | métal | fer_rouille, zinc_galva |
| `reserve_mur_classe` | fixe | 0 0 0 | -0.22 3.75 0.00 | 0.00 6.20 2.70 | 361 | — | — | plâtre | chaux, ecole_haut, platre_casse |
| `reserve_mur_nord` | fixe | 0 0 0 | -1.90 6.19 0.00 | -0.22 6.32 2.70 | 1793 | — | — | plâtre | brique_creuse, chaux, platre_casse |
| `reserve_mur_ouest` | fixe | 0 0 0 | -2.02 3.75 0.00 | -1.90 6.20 2.70 | 2990 | — | — | plâtre | brique_creuse, chaux, platre_casse |
| `reserve_mur_sud` | fixe | 0 0 0 | -1.90 3.63 0.00 | -0.22 3.76 2.70 | 616 | — | — | plâtre | chaux, platre_casse |
| `reserve_plafond` | fixe | 0 0 0 | -1.90 3.75 2.70 | -0.22 6.20 2.85 | 180 | — | — | plâtre | cuisine_plafond, platre_casse |
| `reserve_sol` | fixe | 0 0 0 | -1.90 3.75 -0.09 | 0.00 6.20 0.00 | 1978 | — | — | ciment | ciment_use, pierre, platre_casse |
| `tableau_panneaux_complet` | rechange | 0 0 0 | 0.02 0.99 0.98 | 0.02 4.41 2.18 | 144 | — | — | bois | tableau_complet |
| `terrain_ecole` | fixe | 0 0 0 | -34.00 -42.00 -18.09 | 42.00 34.00 7.28 | 6854 | — | — | terre | versant |

Notes :

- `pupitre_7` : place de gauche : celle qui n'a pas de nom sur le plan de classe ; bois propre, cinq griffures.
- `pupitre_9` : renversé sur le côté, sous le trou du plafond ; un abattant arraché.
- `abattant_2d` : se soulève ; casier vide dessous.
- `abattant_6g` : se soulève ; casier vide dessous.
- `abattant_7g` : se soulève ; casier vide dessous ; ne s'ouvre que lorsque le tableau est complet (PROPOSITION).
- `abattant_8d` : se soulève ; casier vide dessous.
- `carte_murale` : carte de l'Algérie ; l'encre est partie à un endroit, à force d'un doigt posé dessus.
- `ardoise_bracelets` : troisième mot : « tes bracelets » ; dehors, sur le banc du préau.
- `ardoise_compte` : 18 - 1 = 17.
- `ardoise_dessin` : dessin d'enfant : quatre élèves en rang, et une femme plus haute que le toit, trois bracelets au bras.
- `ardoise_efface` : un mot mal effacé : « ma mère ».
- `ardoise_ghriba` : remplace ardoise_vide quand le joueur a écrit le nom.
- `ardoise_pere` : deuxième mot : « mon père » ; dans la réserve, sur l'étagère.
- `ardoise_porte` : premier mot : « la porte » ; dans le casier du pupitre 6.
- `ardoise_soleil` : tombée dans l'allée.
- `ardoise_vide` : jamais servie ; posée sur la place sans nom, elle cache les cinq griffures ; le joueur y écrit le quatrième mot.
- `armoire_ecole_porte_d` : vitrée ; vitre cassée.
- `armoire_ecole_porte_g` : vitrée.
- `bac_robinets` : quatre robinets, un manque ; fixes.
- `reserve_fournitures` : cahiers, bouteille d'encre, boîtes.
- `livres_ecole` : manuels ; un vide dans la rangée du haut.
- `balance_ecole` : balance de Roberval et ses poids de laiton.
- `mesures_ecole` : mesures en étain, du litre au centilitre.
- `bou_berrak_1` : assis sur le pupitre du fond, tête basse : il dort. Première position, masquée au départ.
- `bou_berrak_2` : deuxième position : un rang plus près, la tête relevée ; les yeux sont fermés.
- `bou_berrak_3` : dernière position : au premier rang, une main tendue, la bouche ouverte. S'il touche le joueur, noir et voix de Settut, puis retour devant la porte.
- `bracelet_ecole` : bracelet d'enfant, dans le casier de la place sans nom : à pendre à la cheville vide de la grotte (foret/mur_bracelets).
- `bureau_maitre_tiroir` : coulisse de 34 cm ; plan_classe et craies dedans.
- `cahiers_maitre` : cahiers corrigés, jamais rendus.
- `cloche_maitre` : clochette du maître.
- `encrier_maitre` : encre noire et encre rouge, séchées.
- `registre_appel` : à lire : registre_ouvert ; reliure à droite, comme un livre arabe.
- `registre_ouvert` : remplace registre_appel quand on le lit : dix-sept élèves avec un nom, et une ligne avec seulement « Ghriba ».
- `cartable_1` : debout.
- `cartable_2` : debout.
- `cartable_3` : couché.
- `chaise_maitre` : repoussée, comme si le maître venait de se lever.
- `chaussure_ecole` : pied gauche, sous la patère de la dix-huitième ; la droite est au sous-sol (sous_sol/chaussure_enfant).
- `cloche_ecole` : cloche de la cour, oscille autour de son anneau ; elle sonne seule quand le tableau est complet (PROPOSITION).
- `cour_ecole_sol` : continue 4 m devant le portail.
- `craies_tiroir` : boîte de craies ; une craie suffit pour écrire sur l'ardoise vide.
- `plan_classe` : plan de la classe : une place est barrée, au fond à gauche.
- `dormant_porte_classe` : dormant, chambranle, seuil et marche.
- `porte_classe` : s'ouvre vers la classe ; trois carreaux cassés sur quatre.
- `porte_reserve` : cachette : persiennes, deux lames manquent, on voit la classe de l'intérieur ; loquet côté réserve.
- `mat_drapeau` : sans drapeau.
- `drisse` : corde du mât ; la faire battre contre le tube quand le vent se lève.
- `ecole_facade` : nom de l'école au-dessus du préau ; à droite de la porte, les tailles des enfants : une marque à 2,31 m porte le nom de Ghriba.
- `ecole_mur_cour` : côté cour : porte et deux fenêtres hautes ; la face extérieure est ecole_facade.
- `ecole_mur_fond` : mur du fond, derrière les pupitres.
- `ecole_mur_nord` : trois grandes fenêtres au-dessus du ravin.
- `ecole_mur_tableau` : mur du tableau, face classe ; ouverture de la réserve comprise.
- `ecole_plafond` : grand trou au-dessus du dernier rang, un fer pend à 24 cm ; les gravats sont dessous (gravats_classe).
- `ecole_sol` : carreaux de 25 cm ; creusés dans les allées ; quatre manquent.
- `estrade` : 18 cm de haut ; sonne creux.
- `fenetre_ecole_1` : dormant, appui et grille.
- `fenetre_ecole_1_d` : battant, s'ouvre vers la classe.
- `fenetre_ecole_1_g` : battant, s'ouvre vers la classe.
- `fenetre_ecole_2` : dormant, appui et grille.
- `fenetre_ecole_2_d` : battant, s'ouvre vers la classe.
- `fenetre_ecole_2_g` : battant, s'ouvre vers la classe.
- `fenetre_ecole_3` : dormant, appui et grille.
- `fenetre_ecole_3_d` : battant, s'ouvre vers la classe.
- `fenetre_ecole_3_g` : battant, s'ouvre vers la classe.
- `fenetre_preau_1` : dormant, appui et grille.
- `fenetre_preau_2` : dormant, appui et grille.
- `fenetre_preau_1_d` : battant, s'ouvre vers la classe.
- `fenetre_preau_1_g` : battant, s'ouvre vers la classe.
- `fenetre_preau_2_d` : battant, s'ouvre vers la classe.
- `fenetre_preau_2_g` : battant, s'ouvre vers la classe.
- `feuilles_classe` : deux faces, découpé par l'alpha, sans ombre portée ni collision.
- `verre_casse_classe` : on marche dessus : bruit.
- `feuilles_cour_ecole` : deux faces, découpé par l'alpha, sans ombre portée ni collision.
- `gravats_classe` : on marche dessus : bruit (Bou Berrak entend).
- `horloge_ecole` : arrêtée à 11 h 06.
- `lampe_ecole_1` : pend au plafond ; l'ampoule ne marche plus.
- `lampe_ecole_2` : pend au plafond ; l'ampoule ne marche plus.
- `manteau_rouge` : patère de la dix-huitième : manteau de laine rouge d'enfant, le seul sans poussière.
- `mur_ecole_sud` : piliers du portail compris.
- `pignons_ecole` : vus de la cour seulement.
- `place_ardoise_1` : place de la première ardoise, de droite à gauche comme on lit l'arabe ; l'origine est le milieu du bord bas, l'ardoise penche de 14° vers le mur.
- `place_ardoise_2` : place de la deuxième ardoise, de droite à gauche comme on lit l'arabe ; l'origine est le milieu du bord bas, l'ardoise penche de 14° vers le mur.
- `place_ardoise_3` : place de la troisième ardoise, de droite à gauche comme on lit l'arabe ; l'origine est le milieu du bord bas, l'ardoise penche de 14° vers le mur.
- `place_ardoise_4` : place de la quatrième ardoise, de droite à gauche comme on lit l'arabe ; l'origine est le milieu du bord bas, l'ardoise penche de 14° vers le mur.
- `tableau_panneaux` : quatre mots effacés, dans les deux langues.
- `poele_ecole` : froid ; tuyau vers le mur nord.
- `poele_ecole_porte` : on peut cacher ou trouver quelque chose dans le foyer.
- `portail_ecole_d` : s'ouvre vers la cour ; une chaîne ouverte pend au montant.
- `portail_ecole_g` : s'ouvre vers la cour ; livré entrouvert de 24°.
- `portemanteaux` : dix-huit patères ; origine du crochet n à y = 0,72 + 0,179 (n - 1).
- `preau_poteaux` : poteaux, poutre, chevrons.
- `preau_sol` : marelle à la craie comprise (découpée par l'alpha).
- `preau_toit` : une tôle manque au-dessus de la marelle (x de 6,4 à 7,3) : le clair de lune passe ; le coin de la suivante est relevé, elle peut battre au vent.
- `reserve_mur_classe` : face réserve du mur du tableau, tableau de la porte compris.
- `reserve_sol` : seuil de pierre compris.
- `tableau_panneaux_complet` : remplace tableau_panneaux quand les quatre ardoises sont en place : les mots sont revenus, écrits par une autre main.
- `terrain_ecole` : hors de portée du joueur ; arbres dans arbres/poses.json, lieu ecole.

## Teryel, deuxième version

L'ancienne (`teryel.glb`) reste en place. Même squelette (52 os), même pose de repos, mêmes animations : `attente`, `tissage`, `marche`, `saisie`. Les traits du visage n'ont pas changé. Images : `media/teryel/`.

| Fichier | Contenu |
|---|---|
| `teryel_v2.glb` | corps, robe, fouta, bijoux de cou : 277 989 triangles |
| `teryel_v2_bracelets.glb` | bracelets d'argent volés, sur le même squelette : **à montrer seulement après le vol**, car avant rien ne doit tinter sur elle ; 14 000 triangles |
| `teryel_v2_cheveux.abc` | cheveux noirs (Groom) |
| `teryel_v2_cheveux_gris.abc` | cheveux gris (Groom) |
| `teryel_v2_cheveux_laine.abc` | brins de laine rouge mêlés aux tresses (Groom) |

| Matière | Triangles | Texture |
|---|---|---|
| `teryel_bouche` | 12000 | 1024 px, UV de 0 à 1 |
| `teryel_tete` | 80000 | 4096 px, UV de 0 à 1 |
| `oeil` | 7680 | 1024 px, UV de 0 à 1 |
| `teryel_main` | 43000 | 4096 px, UV de 0 à 1 |
| `teryel_ongles` | 7520 | 1024 px, UV de 0 à 1 |
| `teryel_parure` | 41792 | 1024 px, UV de 0 à 1 |
| `teryel_pied` | 25998 | 2048 px, UV de 0 à 1 |
| `teryel_robe` | 46000 | 4096 px, UV de 0 à 1 |
| `teryel_fouta` | 13999 | 2048 px, UV de 0 à 1 |

- Peau : modèle Subsurface Profile conseillé pour `teryel_tete`, `teryel_main` et `teryel_pied`. La rugosité est dans l'ORM.
- `teryel_robe` et `teryel_fouta` : découpées par l'alpha de l'albedo (Masked), deux faces ; les déchirures sont dans l'alpha.
- Cheveux : trois Grooms, une matière Hair par couleur, tous attachés à l'os de la tête. Les fichiers n'ont pas d'attribut `groom_width` : régler l'épaisseur dans l'asset (racine 0,08 mm, pointe 0,03 mm), sinon Unreal peut prendre 1 cm par cheveu.
- Vérifier à l'import qu'Unreal ne découpe pas le corps en plusieurs Skeletal Mesh.
- 278 000 triangles, c'est beaucoup pour 4 Go : activer Nanite pour les Skeletal Mesh, ou laisser Unreal fabriquer des niveaux de détail.

**La version à utiliser est la quatrième (`teryel_v4.glb`, 45 mouvements, 2,35 m, robe simulée). Voir `docs/TERYEL.md`.**
