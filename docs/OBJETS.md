# Objets de la maison

Écrit par `python pipeline/fiche.py`, d'après les fichiers livrés. Images dans `media/objets/`. Le couloir a sa propre fiche : `docs/OBJETS_COULOIR.md`.

**Rien n'a encore été essayé dans Unreal.**

## Importer

- Un `.glb` = une pièce, sans image : le nom du matériau désigne la texture. Mètres, Y vers le haut dans le fichier, standard glTF.
- Poser chaque pièce à l'origine indiquée, sans rotation ni échelle. Origine `0 0 0` : les sommets sont déjà dans le repère de la maison.
- Unreal est en centimètres et main gauche : une position (x y z) de Blender devient (100x, -100y, 100z), et l'angle d'une rotation autour de z change de signe.
- **fixe** : ne bouge pas. **ouvrant** : origine sur la charnière ou la glissière ; l'axe et la course sont dans les axes de Blender, 0 = fermé, tel que livré. **libre** : peut se prendre ou tomber ; origine au centre.
- Pas de maillage de collision dans les fichiers. Masses approximatives. Tout est aussi dans `pieces.json`, à côté des modèles.

## Matières à ajouter dans Unreal

Fichiers `game/assets/textures/<nom>_{albedo,normal,orm}.webp`, relief OpenGL (inverser le vert). Les UV sont à l'échelle : une répétition = une unité d'UV. L'usure est déjà peinte.

| Matière | Remplace dans la maquette | Taille | Une répétition couvre |
|---|---|---|---|
| `teck` | plastique_gris (boîtier de la télévision) | 1024 | 0,6 m |
| `noyer_verni` | bois_verni (meubles du salon) | 1024 | 0,7 m |
| `noyer_use` | bois_verni (arêtes usées des meubles) | 1024 | 0,7 m |
| `bois_blanc` | bois_verni (intérieur et dos des meubles) | 1024 | 0,6 m |
| `plastique_noir` | noir (façade de la télévision) | 1024 | 0,4 m |
| `chrome` | argent (chromes de la télévision) | 1024 | 0,25 m |
| `coton` | laine (napperon) | 1024 | 0,2 m |
| `caoutchouc` | noir (pieds, joints, fil et fiche) | 1024 | 0,3 m |
| `bakelite_rouge` | noir (bouton marche de la télévision) | 1024 | 0,2 m |
| `alu` | argent (papier d'aluminium de l'antenne) | 1024 | 0,12 m |
| `alu_brosse` | argent (plaques gravées) | 1024 | 0,25 m |
| `velours_damas` | velours (banquettes, coussins) | 1024 | 0,5 m |
| `velours_uni` | velours (rideaux) | 1024 | 0,5 m |
| `cordon` | laine (passepoil, cordons, franges) | 1024 | 0,06 m |
| `tapis_salon` | tapis (tapis du salon) | 2048 | posée une fois, UV de 0 à 1 |
| `cuivre_grave` | cuivre (plateau à thé) | 1024 | posée une fois, UV de 0 à 1 |
| `argent_use` | argent (théière) | 1024 | 0,25 m |
| `argent_grave` | argent (frise de la théière) | 1024 | 0,1 m |
| `os_vieux` | poterie (incrustations de la table) | 1024 | 0,2 m |
| `feuille_the` | aucune (feuilles de menthe au fond des verres) | 1024 | 0,05 m |
| `poterie_kabyle` | poterie (vase, jarres et bols peints) | 1024 | posée une fois, UV de 0 à 1 |
| `cire_use` | cire (bougies) | 1024 | 0,15 m |
| `acier_bleui` | noir (aiguilles de l'horloge) | 1024 | 0,2 m |
| `salon_bas` | mur_s (bas des murs du salon, de 0 à 1,35 m) | 2048 | 2 m |
| `salon_haut` | mur_s (haut des murs du salon, de 1,35 à 2,85 m) | 2048 | 2 m |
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
| `coffre_sculpte` | bois_vieux (face sculptée du coffre) | 2048 | posée une fois, UV de 0 à 1 |
| `cendre_fine` | cendre | 1024 | 0,5 m |
| `charbon_bois` | charbon (bûches brûlées, marmite) | 1024 | 0,3 m |
| `braise_vive` | braise (lumière propre : multiplier l'albédo) | 1024 | 0,12 m |
| `corde_alfa` | fil (cordes d'alfa, liens) | 1024 | 0,06 m |
| `pierre_meule` | pierre (meule, trépied du foyer) | 1024 | 0,6 m |
| `poterie_jarre` | poterie (grandes jarres à eau) | 1024 | posée une fois, UV de 0 à 1 |
| `terre_cuite` | poterie (marmite, jarres simples) | 1024 | 0,5 m |
| `jute` | laine (sacs, liens de chiffon) | 1024 | 0,1 m |
| `grain_orge` | paille (grain répandu, silos) | 1024 | 0,05 m |
| `farine` | sel (farine) | 1024 | 0,4 m |

Matières du couloir réutilisées : `bakelite`, `email_jauni`, `fer_rouille`, `laiton`, `paille`.

Matières transparentes, à faire dans Unreal : `verre_the` (verre à thé, légèrement vert), `verre_vitre` (vitre ancienne).

Matières unies, sans texture : `ampoule_morte`, `dorure`, `ecran`, `meche`, `noir`, `the`.

`ecran` garde des UV de 0 à 1 : le jeu y affiche la neige.

## Salon

`game/assets/models/salon/` : 71 fichiers, 397 370 triangles. Limites et origines en mètres, axes de Blender, repère de la maison, comme `couloir.glb` : le salon va de x = -5,35 à -1,15, de y = 3,0 à 7,6, plafond à 2,85 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ampoule_salon` | libre | -3.300 5.300 2.418 | -3.33 5.27 2.38 | -3.27 5.33 2.45 | 3600 | — | 0,03 kg | verre | ampoule_morte |
| `banquette_fenetre` | fixe | 0 0 0 | -5.29 4.01 0.00 | -4.60 6.69 0.19 | 5452 | — | 38 kg | bois plein | bois_blanc, noyer_use, noyer_verni |
| `banquette_fenetre_matelas` | fixe | 0 0 0 | -5.34 4.00 0.19 | -4.59 6.70 0.39 | 11500 | — | 16 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_1` | libre | -5.191 4.387 0.582 | -5.32 4.11 0.38 | -5.06 4.66 0.78 | 4298 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_2` | libre | -5.199 5.652 0.573 | -5.32 5.38 0.38 | -5.07 5.92 0.76 | 4299 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fenetre_coussin_3` | libre | -5.192 6.333 0.593 | -5.32 6.06 0.39 | -5.06 6.61 0.80 | 4299 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond` | fixe | 0 0 0 | -5.14 6.85 0.00 | -1.56 7.54 0.19 | 7252 | — | 50 kg | bois plein | bois_blanc, noyer_use, noyer_verni |
| `banquette_fond_matelas` | fixe | 0 0 0 | -5.15 6.84 0.19 | -1.55 7.59 0.39 | 14292 | — | 21 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_1` | libre | -4.768 7.443 0.579 | -5.04 7.31 0.39 | -4.50 7.57 0.77 | 4298 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_2` | libre | -4.054 7.436 0.576 | -4.33 7.30 0.38 | -3.78 7.57 0.77 | 4299 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_3` | libre | -3.318 7.446 0.577 | -3.58 7.32 0.38 | -3.05 7.57 0.77 | 4298 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_4` | libre | -2.606 7.436 0.588 | -2.89 7.30 0.38 | -2.33 7.57 0.79 | 4298 | — | 1,6 kg | tissu | cordon, velours_damas |
| `banquette_fond_coussin_5` | libre | -1.914 7.445 0.577 | -2.18 7.32 0.39 | -1.65 7.57 0.77 | 4299 | — | 1,6 kg | tissu | cordon, velours_damas |
| `bougie_1` | libre | -2.780 3.272 0.982 | -2.80 3.25 0.93 | -2.76 3.30 1.03 | 3244 | — | 0,05 kg | mou | cire_use, meche |
| `bougie_2` | libre | -2.699 3.212 0.963 | -2.74 3.17 0.93 | -2.65 3.26 0.99 | 7514 | — | 0,18 kg | métal léger | cire_use, laiton, meche |
| `buffet` | fixe | 0 0 0 | -3.98 3.02 0.00 | -2.42 3.48 0.93 | 10660 | — | 48 kg | bois creux | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_porte_c` | ouvrant | -2.966 3.457 0.393 | -3.43 3.43 0.09 | -2.96 3.48 0.69 | 5452 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir, noyer_use, noyer_verni |
| `buffet_porte_d` | ouvrant | -3.904 3.457 0.393 | -3.91 3.43 0.09 | -3.47 3.48 0.69 | 5452 | tourne autour de +z, de 0 à 100° | 2,6 kg | bois | bois_blanc, laiton, noir, noyer_use, noyer_verni |
| `buffet_porte_g` | ouvrant | -2.496 3.457 0.393 | -2.93 3.43 0.09 | -2.49 3.48 0.69 | 5452 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir, noyer_use, noyer_verni |
| `buffet_tiroir_c` | ouvrant | -3.200 3.468 0.798 | -3.43 3.09 0.72 | -2.97 3.49 0.88 | 1864 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_tiroir_d` | ouvrant | -3.685 3.468 0.798 | -3.90 3.09 0.72 | -3.47 3.49 0.88 | 1864 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_tiroir_g` | ouvrant | -2.715 3.468 0.798 | -2.93 3.09 0.72 | -2.50 3.49 0.88 | 1864 | glisse le long de +y, de 0 à 30 cm | 1,8 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `cadre_buffet_1` | libre | -3.654 3.301 1.095 | -3.79 3.23 0.93 | -3.52 3.37 1.26 | 466 | — | 0,6 kg | bois | bois_blanc, laiton, noyer_verni, photo2 |
| `cadre_buffet_2` | libre | -3.149 3.221 1.129 | -3.31 3.14 0.93 | -2.99 3.30 1.33 | 466 | — | 0,6 kg | bois | bois_blanc, laiton, noyer_verni, photo1 |
| `cadre_mur` | libre | -3.200 3.028 1.895 | -3.53 3.00 1.47 | -2.87 3.06 2.32 | 554 | — | 3,2 kg | bois et verre | bois_blanc, fer_rouille, laiton, noyer_verni, photo3 |
| `carreau_descelle_miettes` | fixe | 0 0 0 | -4.45 3.37 0.00 | -4.09 3.74 0.01 | 239 | — | — | gravier | platre_casse |
| `carreau_descelle` | libre | -4.350 3.600 -0.009 | -4.55 3.40 -0.02 | -4.15 3.80 0.00 | 26 | — | 6,5 kg | pierre | granito_salon, platre_casse |
| `chaise_salon` | libre | -1.909 3.764 0.462 | -2.22 3.45 0.00 | -1.60 4.08 0.92 | 12180 | — | 3,4 kg | bois | bois_verni, paille |
| `fenetre_salon` | fixe | 0 0 0 | -5.51 4.68 0.92 | -5.33 5.92 2.14 | 1836 | — | — | bois | bois_peint, fer_rouille, granito |
| `volet_salon_d` | ouvrant | -5.500 5.856 1.550 | -5.51 5.29 1.00 | -5.44 5.86 2.10 | 4920 | tourne autour de +z, de 0 à -95° | 6 kg | bois | bois_peint, fer_rouille |
| `volet_salon_g` | ouvrant | -5.500 4.745 1.550 | -5.51 4.74 1.00 | -5.46 5.30 2.10 | 3020 | tourne autour de +z, de 0 à 95° | 6 kg | bois | bois_peint, fer_rouille |
| `fil_ampoule_salon` | fixe | 0 0 0 | -3.34 3.72 2.45 | -1.16 5.34 2.85 | 13112 | — | — | porcelaine | bakelite, email_jauni, laiton, noir |
| `gravats_salon` | fixe | 0 0 0 | -2.40 4.92 0.00 | -1.38 5.72 0.04 | 1865 | — | 1,5 kg | gravier | platre_casse |
| `horloge` | fixe | 0 0 0 | -4.76 3.00 1.79 | -4.44 3.04 2.11 | 6798 | — | 2,8 kg | bois creux | email_jauni, laiton, noir, noyer_verni |
| `horloge_aiguille_heures` | ouvrant | -4.600 3.031 1.950 | -4.61 3.03 1.93 | -4.56 3.03 2.02 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_aiguille_minutes` | ouvrant | -4.600 3.031 1.950 | -4.67 3.03 1.93 | -4.59 3.03 2.04 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_verre` | ouvrant | -4.451 3.039 1.950 | -4.75 3.03 1.80 | -4.45 3.05 2.10 | 3648 | tourne autour de +z, de 0 à -110° | 0,4 kg | verre | laiton, verre_vitre |
| `interrupteur_du_salon` | fixe | 0 0 0 | -1.18 3.68 1.16 | -1.15 3.76 2.84 | 5068 | — | — | porcelaine | email_jauni, fer_rouille, laiton, noir |
| `interrupteur_du_salon_levier` | ouvrant | -1.174 3.720 1.200 | -1.19 3.72 1.20 | -1.17 3.72 1.21 | 176 | tourne autour de +y, de 0 à -50° | 0,01 kg | porcelaine | email_jauni |
| `meuble_tele` | fixe | 0 0 0 | -1.79 6.03 0.00 | -1.26 7.07 0.55 | 11192 | — | 24 kg | bois creux | bois_blanc, caoutchouc, laiton, noyer_use, noyer_verni |
| `meuble_tele_porte_d` | ouvrant | -1.772 6.033 0.292 | -1.82 6.03 0.07 | -1.77 6.56 0.52 | 4580 | tourne autour de +z, de 0 à 105° | 2,2 kg | bois | bois_blanc, laiton, noir, noyer_use, noyer_verni |
| `meuble_tele_porte_g` | ouvrant | -1.772 7.067 0.292 | -1.82 6.55 0.07 | -1.77 7.07 0.52 | 3260 | tourne autour de +z, de 0 à -105° | 2,2 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `plateau` | libre | -3.400 5.600 0.339 | -3.70 5.30 0.32 | -3.10 5.90 0.35 | 10584 | — | 1,9 kg | cuivre | cuivre_grave, laiton |
| `prise_murale` | fixe | 0 0 0 | -1.17 5.76 0.02 | -1.15 5.84 0.34 | 3068 | — | — | plastique | bois_verni, email_jauni, fer_rouille, laiton, noir |
| `television_fil` | fixe | 0 0 0 | -1.59 5.54 0.00 | -1.17 6.34 0.70 | 5540 | — | 0,25 kg | plastique | caoutchouc, email_jauni, laiton, noir |
| `rideau_salon_d` | fixe | 0 0 0 | -5.32 5.69 0.83 | -5.16 6.17 2.41 | 12084 | — | 1,4 kg | tissu | laiton, velours_uni |
| `rideau_salon_g` | fixe | 0 0 0 | -5.29 4.43 0.85 | -5.17 4.92 2.41 | 12240 | — | 1,4 kg | tissu | laiton, velours_uni |
| `salon_mur_couloir` | fixe | 0 0 0 | -1.16 3.00 0.00 | -1.12 7.60 2.85 | 4813 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_haut |
| `salon_mur_entree` | fixe | 0 0 0 | -5.35 2.80 0.00 | -1.15 3.01 2.85 | 5776 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_haut |
| `salon_mur_fenetre` | fixe | 0 0 0 | -5.60 3.00 0.00 | -5.34 7.60 2.85 | 5757 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_haut |
| `salon_mur_fond` | fixe | 0 0 0 | -5.35 7.59 0.00 | -1.15 7.80 2.85 | 8710 | — | — | plâtre | brique_creuse, granito_salon, platre_casse, salon_bas, salon_haut |
| `salon_plafond` | fixe | 0 0 0 | -5.35 3.00 2.84 | -1.15 7.60 3.00 | 7667 | — | — | plâtre | brique_creuse, fer_rouille, platre_casse, salon_plafond |
| `salon_sol` | fixe | 0 0 0 | -5.35 3.00 -0.16 | -1.15 7.60 0.00 | 1950 | — | — | carrelage | granito_salon, platre_casse |
| `table_basse` | libre | -3.400 5.600 0.160 | -3.82 5.18 0.01 | -2.98 6.02 0.32 | 12150 | — | 11 kg | bois plein | laiton, noyer_use, noyer_verni, os_vieux |
| `tapis` | fixe | 0 0 0 | -4.35 4.54 0.00 | -2.45 6.61 0.08 | 15440 | — | 6 kg | tissu | coton, tapis_salon |
| `television` | fixe | 0 0 0 | -1.75 6.22 0.55 | -1.32 6.88 1.04 | 25679 | — | 22 kg | bois creux et verre | alu_brosse, caoutchouc, chrome, ecran, fer_rouille, noir, plastique_noir, teck |
| `television_napperon` | fixe | 0 0 0 | -1.75 6.38 0.99 | -1.50 6.68 1.04 | 13616 | — | 0,03 kg | tissu | coton |
| `television_antenne` | libre | -1.630 6.520 1.044 | -1.68 6.30 0.87 | -1.41 6.88 1.50 | 7060 | — | 0,35 kg | metal leger | alu, chrome, plastique_noir |
| `television_bouton_canaux` | ouvrant | -1.732 6.806 0.945 | -1.76 6.78 0.92 | -1.73 6.83 0.97 | 1444 | tourne autour de -x, de 0 à 330° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_bouton_lumiere` | ouvrant | -1.732 6.806 0.843 | -1.75 6.79 0.83 | -1.73 6.82 0.86 | 1444 | tourne autour de -x, de 0 à 270° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_bouton_volume` | ouvrant | -1.732 6.806 0.880 | -1.75 6.79 0.87 | -1.73 6.82 0.89 | 1444 | tourne autour de -x, de 0 à 270° | 0,02 kg | plastique | chrome, email_jauni, plastique_noir |
| `television_marche` | ouvrant | -1.732 6.806 0.802 | -1.74 6.79 0.80 | -1.73 6.82 0.81 | 188 | glisse le long de +x, de 0 à 0.4 cm | 0,005 kg | plastique | bakelite_rouge |
| `theiere` | libre | -3.369 5.657 0.391 | -3.48 5.58 0.33 | -3.26 5.73 0.46 | 13944 | — | 0,75 kg | metal creux | argent_grave, argent_use, os_vieux |
| `theiere_couvercle` | ouvrant | -3.415 5.682 0.453 | -3.42 5.62 0.45 | -3.34 5.70 0.51 | 3968 | tourne autour de (-0.52 -0.85 0.00), de 0 à 95° | 0,12 kg | metal leger | argent_use |
| `tringle` | fixe | 0 0 0 | -5.35 4.23 2.36 | -5.24 6.37 2.42 | 4642 | — | 1,6 kg | métal | fer_rouille, laiton |
| `vase` | libre | -3.350 3.290 1.051 | -3.43 3.21 0.93 | -3.27 3.37 1.17 | 8288 | — | 1,1 kg | terre cuite | poterie_kabyle |
| `verre_1` | libre | -3.230 5.672 0.366 | -3.26 5.65 0.33 | -3.20 5.70 0.40 | 2662 | — | 0,09 kg | verre | dorure, verre_the |
| `verre_2` | libre | -3.424 5.784 0.366 | -3.45 5.76 0.33 | -3.40 5.81 0.40 | 3344 | — | 0,09 kg | verre | dorure, feuille_the, the, verre_the |
| `verre_3` | libre | -3.583 5.626 0.366 | -3.61 5.60 0.33 | -3.56 5.65 0.40 | 3314 | — | 0,09 kg | verre | dorure, feuille_the, the, verre_the |
| `verre_4` | libre | -3.508 5.454 0.353 | -3.54 5.41 0.33 | -3.48 5.50 0.38 | 2726 | — | 0,09 kg | verre | dorure, verre_the |
| `verre_5` | libre | -3.313 5.437 0.366 | -3.34 5.41 0.33 | -3.29 5.46 0.40 | 3324 | — | 0,09 kg | verre | dorure, feuille_the, the, verre_the |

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

`game/assets/models/axxam/` : 55 fichiers, 339 279 triangles. Limites et origines en mètres, axes de Blender, repère de la maison : x de -4,3 à 3,2, y de 11,6 à 18,5, sol à z = -0,16.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `akufi_1` | fixe | 0 0 0 | -2.62 17.40 0.63 | -1.92 18.10 1.75 | 12500 | — | 140 kg | terre | argile_ikufan |
| `akufi_1_bonde` | libre | -1.996 17.763 0.757 | -2.05 17.73 0.72 | -1.94 17.79 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_1_couvercle` | libre | -2.264 17.744 1.775 | -2.47 17.53 1.75 | -2.06 17.96 1.80 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_2` | fixe | 0 0 0 | -2.63 16.57 0.63 | -1.90 17.32 1.85 | 12498 | — | 140 kg | terre | argile_ikufan |
| `akufi_2_bonde` | libre | -1.979 16.939 0.768 | -2.03 16.91 0.74 | -1.93 16.97 0.80 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_2_couvercle` | libre | -2.264 16.948 1.870 | -2.49 16.72 1.85 | -2.04 17.17 1.89 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_3` | fixe | 0 0 0 | -2.61 13.67 0.63 | -1.94 14.33 1.75 | 12500 | — | 140 kg | terre | argile_ikufan |
| `akufi_3_bonde` | libre | -2.004 14.008 0.757 | -2.06 13.98 0.72 | -1.95 14.04 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_4` | fixe | 0 0 0 | -2.59 12.98 0.63 | -1.95 13.62 1.56 | 12500 | — | 140 kg | terre | argile_ikufan |
| `akufi_4_bonde` | libre | -2.022 13.288 0.734 | -2.07 13.26 0.70 | -1.97 13.32 0.77 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_4_couvercle` | libre | -2.265 13.295 1.580 | -2.45 13.10 1.56 | -2.08 13.49 1.60 | 1100 | — | 1,6 kg | bois | cedre |
| `axxam_banquette` | fixe | 0 0 0 | 2.58 15.36 -0.21 | 3.22 18.21 0.27 | 6500 | — | — | terre | argile_ikufan |
| `axxam_charpente` | fixe | 0 0 0 | -4.51 11.48 2.40 | 3.41 18.62 4.22 | 7396 | — | — | bois | bois_fume |
| `axxam_mur_fond` | fixe | 0 0 0 | -4.32 18.49 -0.74 | 3.20 18.95 2.63 | 13790 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, moellons |
| `axxam_mur_porte` | fixe | 0 0 0 | -4.31 11.54 -0.74 | 3.20 11.61 2.63 | 13148 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, moellons |
| `axxam_muret` | fixe | 0 0 0 | -2.47 13.09 -0.72 | -2.06 18.51 0.65 | 9974 | — | — | terre | axxam_mur, bois_fume, moellons |
| `axxam_pignon` | fixe | 0 0 0 | 3.14 11.60 -0.22 | 3.70 18.50 4.28 | 8688 | — | — | terre | argile_ikufan, axxam_haut, axxam_mur, bois_fume, moellons |
| `axxam_pignon_etable` | fixe | 0 0 0 | -4.80 11.60 -0.72 | -4.26 18.50 4.23 | 12511 | — | — | pierre | moellons |
| `axxam_sol` | fixe | 0 0 0 | -2.11 11.05 -0.26 | 3.23 18.53 -0.12 | 11000 | — | — | terre | axxam_sol |
| `axxam_sol_etable` | fixe | 0 0 0 | -4.33 11.57 -0.73 | -2.06 18.53 -0.64 | 14499 | — | — | pierre | pave_etable |
| `axxam_soupente` | fixe | 0 0 0 | -4.40 11.63 1.95 | -1.88 18.47 2.10 | 5800 | — | — | bois | bois_fume |
| `axxam_toit_arriere` | fixe | 0 0 0 | -4.58 15.05 2.44 | 3.50 18.70 4.47 | 8140 | — | — | roseaux | roseaux_fumes, terre_cuite |
| `axxam_toit_avant` | fixe | 0 0 0 | -4.58 11.40 2.44 | 3.50 15.05 4.47 | 7218 | — | — | roseaux | roseaux_fumes, terre_cuite |
| `bol_1` | libre | 2.850 16.752 0.320 | 2.69 16.59 0.27 | 3.01 16.91 0.37 | 3168 | — | 0,9 kg | terre cuite | poterie_kabyle |
| `bol_2` | libre | 2.852 16.748 0.355 | 2.71 16.61 0.31 | 2.99 16.89 0.41 | 3168 | — | 0,7 kg | terre cuite | poterie_kabyle |
| `bol_3` | libre | 1.851 14.351 -0.117 | 1.74 14.24 -0.15 | 1.96 14.46 -0.08 | 3168 | — | 0,5 kg | terre cuite | terre_cuite |
| `bougie_axxam_1` | libre | 2.719 16.100 0.330 | 2.69 16.08 0.27 | 2.75 16.12 0.39 | 3244 | — | 0,06 kg | cire | cire_use, meche |
| `bougie_axxam_2` | libre | 2.768 16.020 0.305 | 2.74 16.00 0.27 | 2.79 16.05 0.34 | 3244 | — | 0,04 kg | cire | cire_use, meche |
| `coffre` | fixe | 0 0 0 | 2.52 14.18 -0.15 | 2.98 15.32 0.49 | 14184 | — | 34 kg | bois | cedre, coffre_sculpte, fer_rouille, noir |
| `coffre_couvercle` | ouvrant | 3.000 14.750 0.509 | 2.48 14.13 0.48 | 3.01 15.37 0.53 | 1638 | tourne autour de -y, de 0 à -100° | 9 kg | bois | cedre, fer_rouille |
| `echelle_axxam` | libre | -1.773 12.350 1.147 | -2.02 12.09 -0.16 | -1.52 12.61 2.45 | 5048 | — | 9 kg | bois | bois_fume, corde_alfa |
| `foyer` | fixe | 0 0 0 | 0.83 14.29 -0.31 | 1.69 15.12 -0.03 | 9542 | — | — | terre | argile_ikufan, cendre_fine, charbon_bois |
| `foyer_braises` | fixe | 0 0 0 | 0.95 14.42 -0.25 | 1.47 14.93 -0.16 | 3395 | — | — | gravier | braise_vive, charbon_bois |
| `foyer_buches` | fixe | 0 0 0 | 0.78 14.27 -0.18 | 1.72 15.19 -0.07 | 1200 | — | — | bois | bois_fume, charbon_bois |
| `grain_repandu` | fixe | 0 0 0 | -0.85 15.12 -0.17 | -0.40 15.83 -0.12 | 7142 | — | — | gravier | grain_orge |
| `jarre_9` | libre | -0.925 15.571 -0.028 | -1.12 15.44 -0.16 | -0.73 15.71 0.10 | 6400 | — | 2,4 kg | terre cuite | poterie_kabyle |
| `jarre_1` | libre | -2.501 12.499 2.341 | -2.67 12.33 2.09 | -2.33 12.67 2.59 | 6400 | — | 3,2 kg | terre cuite | poterie_kabyle |
| `jarre_2` | libre | -2.446 15.900 2.389 | -2.62 15.73 2.09 | -2.27 16.07 2.68 | 7520 | — | 5 kg | terre cuite | poterie_jarre |
| `jarre_3` | libre | -2.620 16.398 2.288 | -2.78 16.26 2.09 | -2.46 16.54 2.48 | 6616 | — | 3,6 kg | terre cuite | terre_cuite |
| `jarre_4` | libre | 2.870 17.800 0.498 | 2.70 17.64 0.27 | 3.04 17.96 0.73 | 6400 | — | 2,8 kg | terre cuite | poterie_kabyle |
| `jarre_5` | libre | 2.853 17.250 0.551 | 2.69 17.06 0.27 | 3.02 17.44 0.83 | 7520 | — | 4,6 kg | terre cuite | poterie_jarre |
| `jarre_6` | libre | 2.902 15.750 0.443 | 2.77 15.61 0.27 | 3.03 15.89 0.62 | 6616 | — | 2,9 kg | terre cuite | terre_cuite |
| `jarre_7` | libre | 2.752 12.323 0.175 | 2.56 12.13 -0.17 | 2.95 12.52 0.52 | 7520 | — | 7,5 kg | terre cuite | poterie_jarre |
| `jarre_8` | libre | 2.331 12.050 0.112 | 2.13 11.83 -0.16 | 2.53 12.27 0.39 | 6616 | — | 6,8 kg | terre cuite | poterie_jarre |
| `lampe_huile_1` | libre | 2.769 16.350 0.375 | 2.66 16.24 0.27 | 2.88 16.46 0.48 | 3840 | — | 0,8 kg | terre cuite | meche, poterie_kabyle, the |
| `lampe_huile_2` | libre | 0.611 14.756 -0.100 | 0.55 14.69 -0.17 | 0.68 14.82 -0.03 | 3728 | — | 0,35 kg | terre cuite | meche, poterie_kabyle, the |
| `marche_etable` | fixe | 0 0 0 | -2.56 11.61 -0.69 | -1.77 13.14 -0.14 | 6596 | — | — | pierre | pierre_meule |
| `marmite` | libre | 1.349 15.360 -0.065 | 1.21 15.22 -0.16 | 1.49 15.50 0.03 | 6112 | — | 2,6 kg | terre cuite | charbon_bois |
| `marmite_couvercle` | libre | 1.349 15.359 0.057 | 1.25 15.26 0.02 | 1.45 15.46 0.09 | 2560 | — | 0,6 kg | terre cuite | terre_cuite |
| `meule_dormante` | fixe | 0 0 0 | 2.19 13.32 -0.19 | 2.73 13.86 0.00 | 2356 | — | 28 kg | pierre | fer_rouille, pierre_meule |
| `meule_farine` | fixe | 0 0 0 | 2.14 13.29 -0.17 | 2.76 13.91 -0.15 | 592 | — | — | terre | farine |
| `meule_tournante` | ouvrant | 2.450 13.600 -0.074 | 2.22 13.38 -0.08 | 2.68 13.82 0.16 | 3924 | tourne autour de +z, de 0 à 360° | 22 kg | pierre | cedre, fer_rouille, pierre_meule |
| `plat_bois` | libre | 0.450 14.098 -0.119 | 0.18 13.83 -0.17 | 0.72 14.37 -0.07 | 3852 | — | 1,9 kg | bois | cedre, fer_rouille |
| `poteau_etable` | fixe | 0 0 0 | -2.30 14.71 -0.72 | -1.80 15.40 3.99 | 5708 | — | — | bois | bois_fume, pierre_meule |
| `poteau_foyer` | fixe | 0 0 0 | 1.65 14.70 -0.22 | 2.16 15.39 3.99 | 5708 | — | — | bois | bois_fume, pierre_meule |

Notes :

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
- `foyer` : trois supports d'argile (inyen) pour la marmite.
- `foyer_braises` : matière lumineuse : braise_vive, à faire palpiter.
- `grain_repandu` : orge répandue : crisse sous les pas.
- `jarre_9` : creuse ; peut se briser.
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
- `plat_bois` : plat à rouler le couscous.
- `poteau_etable` : engagé dans le muret.
