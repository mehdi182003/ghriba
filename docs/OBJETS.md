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
| `paille_litiere` | peau_mouton (paille de l'étable) | 1024 | 0,5 m |
| `toison_poil` | peau_mouton (laine, découpée par l'alpha, deux faces) | 2048 | posée une fois, UV de 0 à 1 |
| `paille_brins` | paille (brins, découpés par l'alpha, deux faces) | 1024 | 0,5 m |
| `tissage_axxam` | tapis (tissage sur le métier) | 2048 | posée une fois, UV de 0 à 1 |
| `laine_filee` | fil, laine (chaîne, écheveaux écrus) | 1024 | 0,05 m |
| `laine_rouge` | laine (écheveaux rouges) | 1024 | 0,05 m |
| `ail_tresse` | ail | 1024 | 0,1 m |
| `piment_sec` | piment | 1024 | 0,1 m |
| `pierre_meule` | pierre (meule, trépied du foyer) | 1024 | 0,6 m |
| `poterie_jarre` | poterie (grandes jarres à eau) | 1024 | posée une fois, UV de 0 à 1 |
| `terre_cuite` | poterie (marmite, jarres simples) | 1024 | 0,5 m |
| `jute` | laine (sacs, liens de chiffon) | 1024 | 0,1 m |
| `grain_orge` | paille (grain répandu, silos) | 1024 | 0,05 m |
| `farine` | sel (farine) | 1024 | 0,4 m |
| `lettre_recto` | papier (lettre, recto) | 2048 | posée une fois, UV de 0 à 1 |
| `lettre_verso` | papier (lettre, verso) | 2048 | posée une fois, UV de 0 à 1 |
| `argent_emaille` | argent (bracelets, face émaillée) | 1024 | 0,0581 m |
| `corail` | piment (perles des bracelets) | 512 | 0,03 m |
| `gros_sel` | sel (ligne de sel du seuil) | 1024 | 0,12 m |
| `noir_use` | noir (bakélite, fils et petites pièces noires) | 1024 | 0,25 m |
| `coton_file` | fil (coton : cordons, voile, ficelles) | 512 | 0,12 m |
| `ampoule_poudree` | ampoule (verre poussiéreux) | 512 | 0,12 m |
| `dorure_usee` | dorure (filet des verres à thé) | 512 | 0,06 m |
| `meche_brulee` | mèche (bougies, lampes à huile) | 256 | 0,04 m |
| `roche_taillee` | roche taillée (escalier, silos, galerie, ossuaire) | 2048 | 2 m |
| `roche_caverne` | roche nue (garde-manger) | 2048 | 2,5 m |
| `sol_caverne` | terre du sous-sol | 2048 | 2 m |
| `linceul` | linceul | 1024 | 0,6 m |
| `os_ancien` | os anciens | 1024 | 0,3 m |
| `toile_rouge` | toile de chaussure | 1024 | 0,16 m |
| `gomme_blanche` | caoutchouc blanc sali | 1024 | 0,2 m |
| `orge_moisie_bord` | bord des tas d'orge (découpé) | 1024 | posée une fois, UV de 0 à 1 |
| `cendre_fine_bord` | bord des cendres (découpé) | 1024 | posée une fois, UV de 0 à 1 |
| `bois_coupe` | bout de tronc | 1024 | posée une fois, UV de 0 à 1 |
| `eau_noire` | eau noire | 1024 | 1 m |
| `cheveux_feutres` | cheveux feutrés | 1024 | 0,4 m |
| `cheveux_meches` | mèches de cheveux (découpées) | 1024 | 1 m |
| `orge_moisie` | orge moisie | 1024 | 0,2 m |
| `laine_ballot` | laine des ballots | 1024 | 0,5 m |
| `calcite` | calcite (stalactites) | 1024 | 0,8 m |
| `mains_roche` | mains au henné (décalque) | 2048 | posée une fois, UV de 0 à 1 |

Matières du couloir réutilisées : `bakelite`, `cuir_brut`, `cuir_use`, `email_jauni`, `fer_rouille`, `laiton`, `paille`.

Matières transparentes, à faire dans Unreal : `the` (liquide sombre : thé dans les verres, huile dans les lampes), `verre_the` (verre à thé, légèrement vert), `verre_vitre` (vitre ancienne).

Matières unies, sans texture : `ecran`.

Réglages particuliers :

- `toison_poil` : découpée par l'alpha de l'albedo (Masked), deux faces : neuf feuilles empilées font l'épaisseur de la toison.
- `paille_brins` : découpée par l'alpha (Masked), deux faces.
- `orge_moisie_bord` : découpée par l'alpha (Masked) : grains épars autour des tas.
- `cendre_fine_bord` : découpée par l'alpha (Masked) : cendre éparse autour du foyer.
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

`game/assets/models/salon/` : 71 fichiers, 397 370 triangles. Limites et origines en mètres, axes de Blender, repère de la maison, comme `couloir.glb` : le salon va de x = -5,35 à -1,15, de y = 3,0 à 7,6, plafond à 2,85 m.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ampoule_salon` | libre | -3.300 5.300 2.418 | -3.33 5.27 2.38 | -3.27 5.33 2.45 | 3600 | — | 0,03 kg | verre | ampoule_poudree |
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
| `bougie_1` | libre | -2.780 3.272 0.982 | -2.80 3.25 0.93 | -2.76 3.30 1.03 | 3244 | — | 0,05 kg | mou | cire_use, meche_brulee |
| `bougie_2` | libre | -2.699 3.212 0.963 | -2.74 3.17 0.93 | -2.65 3.26 0.99 | 7514 | — | 0,18 kg | métal léger | cire_use, laiton, meche_brulee |
| `buffet` | fixe | 0 0 0 | -3.98 3.02 0.00 | -2.42 3.48 0.93 | 10660 | — | 48 kg | bois creux | bois_blanc, laiton, noyer_use, noyer_verni |
| `buffet_porte_c` | ouvrant | -2.966 3.457 0.393 | -3.43 3.43 0.09 | -2.96 3.48 0.69 | 5452 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `buffet_porte_d` | ouvrant | -3.904 3.457 0.393 | -3.91 3.43 0.09 | -3.47 3.48 0.69 | 5452 | tourne autour de +z, de 0 à 100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `buffet_porte_g` | ouvrant | -2.496 3.457 0.393 | -2.93 3.43 0.09 | -2.49 3.48 0.69 | 5452 | tourne autour de +z, de 0 à -100° | 2,6 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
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
| `fil_ampoule_salon` | fixe | 0 0 0 | -3.34 3.72 2.45 | -1.16 5.34 2.85 | 13112 | — | — | porcelaine | bakelite, email_jauni, laiton, noir_use |
| `gravats_salon` | fixe | 0 0 0 | -2.40 4.92 0.00 | -1.38 5.72 0.04 | 1865 | — | 1,5 kg | gravier | platre_casse |
| `horloge` | fixe | 0 0 0 | -4.76 3.00 1.79 | -4.44 3.04 2.11 | 6798 | — | 2,8 kg | bois creux | email_jauni, laiton, noir_use, noyer_verni |
| `horloge_aiguille_heures` | ouvrant | -4.600 3.031 1.950 | -4.61 3.03 1.93 | -4.56 3.03 2.02 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_aiguille_minutes` | ouvrant | -4.600 3.031 1.950 | -4.67 3.03 1.93 | -4.59 3.03 2.04 | 624 | tourne autour de -y, de 0 à 360° | 0,01 kg | métal léger | acier_bleui |
| `horloge_verre` | ouvrant | -4.451 3.039 1.950 | -4.75 3.03 1.80 | -4.45 3.05 2.10 | 3648 | tourne autour de +z, de 0 à -110° | 0,4 kg | verre | laiton, verre_vitre |
| `interrupteur_du_salon` | fixe | 0 0 0 | -1.18 3.68 1.16 | -1.15 3.76 2.84 | 5068 | — | — | porcelaine | email_jauni, fer_rouille, laiton, noir_use |
| `interrupteur_du_salon_levier` | ouvrant | -1.174 3.720 1.200 | -1.19 3.72 1.20 | -1.17 3.72 1.21 | 176 | tourne autour de +y, de 0 à -50° | 0,01 kg | porcelaine | email_jauni |
| `meuble_tele` | fixe | 0 0 0 | -1.79 6.03 0.00 | -1.26 7.07 0.55 | 11192 | — | 24 kg | bois creux | bois_blanc, caoutchouc, laiton, noyer_use, noyer_verni |
| `meuble_tele_porte_d` | ouvrant | -1.772 6.033 0.292 | -1.82 6.03 0.07 | -1.77 6.56 0.52 | 4580 | tourne autour de +z, de 0 à 105° | 2,2 kg | bois | bois_blanc, laiton, noir_use, noyer_use, noyer_verni |
| `meuble_tele_porte_g` | ouvrant | -1.772 7.067 0.292 | -1.82 6.55 0.07 | -1.77 7.07 0.52 | 3260 | tourne autour de +z, de 0 à -105° | 2,2 kg | bois | bois_blanc, laiton, noyer_use, noyer_verni |
| `plateau` | libre | -3.400 5.600 0.339 | -3.70 5.30 0.32 | -3.10 5.90 0.35 | 10584 | — | 1,9 kg | cuivre | cuivre_grave, laiton |
| `prise_murale` | fixe | 0 0 0 | -1.17 5.76 0.02 | -1.15 5.84 0.34 | 3068 | — | — | plastique | bois_verni, email_jauni, fer_rouille, laiton, noir_use |
| `television_fil` | fixe | 0 0 0 | -1.59 5.54 0.00 | -1.17 6.34 0.70 | 5540 | — | 0,25 kg | plastique | caoutchouc, email_jauni, laiton, noir_use |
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
| `television` | fixe | 0 0 0 | -1.75 6.22 0.55 | -1.32 6.88 1.04 | 25679 | — | 22 kg | bois creux et verre | alu_brosse, caoutchouc, chrome, ecran, fer_rouille, noir_use, plastique_noir, teck |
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
| `verre_1` | libre | -3.230 5.672 0.366 | -3.26 5.65 0.33 | -3.20 5.70 0.40 | 2662 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_2` | libre | -3.424 5.784 0.366 | -3.45 5.76 0.33 | -3.40 5.81 0.40 | 3344 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |
| `verre_3` | libre | -3.583 5.626 0.366 | -3.61 5.60 0.33 | -3.56 5.65 0.40 | 3314 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |
| `verre_4` | libre | -3.508 5.454 0.353 | -3.54 5.41 0.33 | -3.48 5.50 0.38 | 2726 | — | 0,09 kg | verre | dorure_usee, verre_the |
| `verre_5` | libre | -3.313 5.437 0.366 | -3.34 5.41 0.33 | -3.29 5.46 0.40 | 3324 | — | 0,09 kg | verre | dorure_usee, feuille_the, the, verre_the |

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

`game/assets/models/axxam/` : 73 fichiers, 397 732 triangles (sans les pièces de rechange : 16265). Limites et origines en mètres, axes de Blender, repère de la maison : x de -4,3 à 3,2, y de 11,6 à 18,5, sol à z = -0,16.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ail_1` | libre | 0.899 13.350 2.841 | 0.85 13.23 2.36 | 0.95 13.47 3.32 | 5810 | — | 0,9 kg | végétal | ail_tresse, corde_alfa |
| `ail_2` | libre | 2.400 13.350 2.901 | 2.35 13.23 2.48 | 2.45 13.47 3.32 | 4594 | — | 0,8 kg | végétal | ail_tresse, corde_alfa |
| `piments_1` | libre | 1.149 13.350 2.822 | 1.11 13.23 2.32 | 1.19 13.47 3.32 | 3834 | — | 0,3 kg | végétal | corde_alfa, piment_sec |
| `piments_2` | libre | -0.601 13.350 2.869 | -0.64 13.23 2.41 | -0.56 13.47 3.32 | 3378 | — | 0,3 kg | végétal | corde_alfa, piment_sec |
| `akufi_1` | fixe | 0 0 0 | -2.62 17.40 0.63 | -1.92 18.10 1.75 | 11600 | — | 140 kg | terre | argile_ikufan |
| `akufi_1_bonde` | libre | -1.996 17.763 0.757 | -2.05 17.73 0.72 | -1.94 17.79 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_1_couvercle` | libre | -2.264 17.744 1.775 | -2.47 17.53 1.75 | -2.06 17.96 1.80 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_2` | fixe | 0 0 0 | -2.63 16.57 0.63 | -1.90 17.32 1.85 | 11598 | — | 140 kg | terre | argile_ikufan |
| `akufi_2_bonde` | libre | -1.979 16.939 0.768 | -2.03 16.91 0.74 | -1.93 16.97 0.80 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_2_couvercle` | libre | -2.264 16.948 1.870 | -2.49 16.72 1.85 | -2.04 17.17 1.89 | 1100 | — | 1,6 kg | bois | cedre |
| `akufi_3` | fixe | 0 0 0 | -2.61 13.67 0.63 | -1.94 14.33 1.75 | 11600 | — | 140 kg | terre | argile_ikufan |
| `akufi_3_bonde` | libre | -2.004 14.008 0.757 | -2.06 13.98 0.72 | -1.95 14.04 0.79 | 648 | — | 0,08 kg | bois | bois_fume, jute |
| `akufi_4` | fixe | 0 0 0 | -2.59 12.98 0.63 | -1.95 13.62 1.56 | 11600 | — | 140 kg | terre | argile_ikufan |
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
| `bol_1` | libre | 2.850 16.750 0.319 | 2.69 16.59 0.27 | 3.01 16.91 0.37 | 2160 | — | 0,9 kg | terre cuite | poterie_kabyle |
| `bol_2` | libre | 2.853 16.746 0.356 | 2.71 16.61 0.31 | 2.99 16.89 0.40 | 2160 | — | 0,7 kg | terre cuite | poterie_kabyle |
| `bol_3` | libre | 1.850 14.351 -0.118 | 1.74 14.24 -0.15 | 1.96 14.46 -0.08 | 2160 | — | 0,5 kg | terre cuite | terre_cuite |
| `bougie_axxam_1` | libre | 2.719 16.100 0.330 | 2.69 16.08 0.27 | 2.75 16.12 0.39 | 3244 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_axxam_2` | libre | 2.768 16.020 0.305 | 2.74 16.00 0.27 | 2.79 16.05 0.34 | 3244 | — | 0,04 kg | cire | cire_use, meche_brulee |
| `coffre` | fixe | 0 0 0 | 2.52 14.18 -0.15 | 2.98 15.32 0.49 | 14184 | — | 34 kg | bois | cedre, coffre_sculpte, fer_rouille, noir_use |
| `coffre_couvercle` | ouvrant | 3.000 14.750 0.509 | 2.48 14.13 0.48 | 3.01 15.37 0.53 | 1638 | tourne autour de -y, de 0 à -100° | 9 kg | bois | cedre, fer_rouille |
| `echelle_axxam` | libre | -1.772 12.350 1.147 | -2.02 12.09 -0.16 | -1.52 12.61 2.45 | 5048 | — | 9 kg | bois | bois_fume, corde_alfa |
| `echeveaux` | fixe | 0 0 0 | -0.97 17.27 1.77 | 1.03 17.43 2.21 | 5040 | — | — | tissu | laine_filee, laine_rouge |
| `metier` | fixe | 0 0 0 | -1.39 17.21 -0.19 | 1.39 17.43 2.40 | 7688 | — | — | bois | bois_fume, corde_alfa, tissage_axxam |
| `metier_tissage` | fixe | 0 0 0 | -1.05 17.22 0.08 | 1.05 17.36 2.05 | 8694 | — | — | tissu | corde_alfa, laine_filee, laine_rouge, tissage_axxam |
| `foyer` | fixe | 0 0 0 | 0.83 14.29 -0.31 | 1.69 15.12 -0.03 | 9542 | — | — | terre | argile_ikufan, cendre_fine, charbon_bois |
| `foyer_braises` | fixe | 0 0 0 | 0.95 14.42 -0.25 | 1.47 14.93 -0.16 | 3395 | — | — | gravier | braise_vive, charbon_bois |
| `foyer_buches` | fixe | 0 0 0 | 0.78 14.27 -0.18 | 1.72 15.19 -0.07 | 1200 | — | — | bois | bois_fume, charbon_bois |
| `grain_repandu` | fixe | 0 0 0 | -1.09 15.04 -0.17 | -0.24 15.87 -0.10 | 12346 | — | — | gravier | grain_orge |
| `jarre_9` | libre | -0.925 15.570 -0.029 | -1.12 15.44 -0.16 | -0.73 15.70 0.10 | 4250 | — | 2,4 kg | terre cuite | poterie_kabyle |
| `gravats_axxam` | fixe | 0 0 0 | -1.88 11.64 -0.19 | 3.18 18.49 -0.10 | 4000 | — | — | gravier | argile_ikufan, pierre_meule |
| `jarre_1` | libre | -2.501 12.498 2.338 | -2.67 12.33 2.09 | -2.33 12.67 2.58 | 4250 | — | 3,2 kg | terre cuite | poterie_kabyle |
| `jarre_2` | libre | -2.446 15.900 2.388 | -2.62 15.73 2.09 | -2.28 16.07 2.68 | 5080 | — | 5 kg | terre cuite | poterie_jarre |
| `jarre_3` | libre | -2.620 16.398 2.288 | -2.78 16.26 2.09 | -2.46 16.54 2.48 | 4444 | — | 3,6 kg | terre cuite | terre_cuite |
| `jarre_4` | libre | 2.867 17.801 0.501 | 2.70 17.64 0.27 | 3.04 17.96 0.73 | 4250 | — | 2,8 kg | terre cuite | poterie_kabyle |
| `jarre_5` | libre | 2.852 17.250 0.549 | 2.69 17.06 0.27 | 3.02 17.44 0.83 | 5080 | — | 4,6 kg | terre cuite | poterie_jarre |
| `jarre_6` | libre | 2.901 15.750 0.442 | 2.77 15.61 0.27 | 3.03 15.89 0.62 | 4444 | — | 2,9 kg | terre cuite | terre_cuite |
| `jarre_7` | libre | 2.753 12.324 0.177 | 2.56 12.13 -0.17 | 2.95 12.52 0.52 | 5080 | — | 7,5 kg | terre cuite | poterie_jarre |
| `jarre_8` | libre | 2.331 12.050 0.112 | 2.13 11.83 -0.16 | 2.53 12.27 0.38 | 4444 | — | 6,8 kg | terre cuite | poterie_jarre |
| `lampe_huile_1` | libre | 2.769 16.350 0.375 | 2.66 16.24 0.27 | 2.88 16.46 0.48 | 3840 | — | 0,8 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lampe_huile_2` | libre | 0.611 14.756 -0.100 | 0.55 14.69 -0.17 | 0.68 14.82 -0.03 | 3728 | — | 0,35 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `marche_etable` | fixe | 0 0 0 | -2.56 11.61 -0.69 | -1.77 13.14 -0.14 | 6596 | — | — | pierre | pierre_meule |
| `marmite` | libre | 1.349 15.360 -0.066 | 1.21 15.22 -0.17 | 1.49 15.50 0.03 | 2788 | — | 2,6 kg | terre cuite | charbon_bois |
| `marmite_couvercle` | libre | 1.350 15.360 0.056 | 1.25 15.26 0.02 | 1.45 15.46 0.09 | 1266 | — | 0,6 kg | terre cuite | terre_cuite |
| `meule_dormante` | fixe | 0 0 0 | 2.19 13.32 -0.19 | 2.73 13.86 0.00 | 2356 | — | 28 kg | pierre | fer_rouille, pierre_meule |
| `meule_farine` | fixe | 0 0 0 | 2.12 13.27 -0.17 | 2.78 13.93 -0.15 | 1016 | — | — | terre | farine |
| `meule_tournante` | ouvrant | 2.450 13.600 -0.074 | 2.22 13.38 -0.08 | 2.68 13.82 0.16 | 3924 | tourne autour de +z, de 0 à 360° | 22 kg | pierre | cedre, fer_rouille, pierre_meule |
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
| `toison` | libre | 0.150 13.281 -0.149 | -0.59 12.88 -0.17 | 0.89 13.68 -0.13 | 10260 | — | 2,2 kg | tissu | toison_poil |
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

`game/assets/models/sous_sol/` : 104 fichiers, 678 038 triangles, soit escalier, silos et galerie 244 977 ; ossuaire 141 751 ; descente et garde-manger 291 310. Limites et origines en mètres, axes de Blender, repère de la maison, sous l'étable de l'axxam.

| Fichier | Genre | Origine (x y z) | Minimum | Maximum | Triangles | Mouvement | Masse | Son | Matériaux |
|---|---|---|---|---|---|---|---|---|---|
| `ballot_1` | libre | -0.550 27.450 -7.109 | -0.76 27.22 -9.20 | -0.32 27.63 -7.03 | 3384 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_2` | libre | -1.150 26.550 -6.691 | -1.37 26.31 -9.13 | -0.90 26.75 -6.61 | 4452 | — | 38 kg | tissu | corde_alfa, laine_ballot, os_ancien |
| `ballot_3` | libre | -0.250 26.350 -7.189 | -0.47 26.18 -9.35 | -0.05 26.55 -7.11 | 3420 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_4` | libre | -4.750 27.250 -7.237 | -5.02 27.09 -9.30 | -4.50 27.47 -7.16 | 3372 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `ballot_5` | libre | -3.050 24.350 -7.105 | -3.25 24.13 -9.29 | -2.83 24.53 -7.03 | 4440 | — | 38 kg | tissu | corde_alfa, laine_ballot, os_ancien |
| `ballot_6` | libre | -1.450 25.150 -7.066 | -1.63 24.97 -8.85 | -1.26 25.30 -6.99 | 3396 | — | 38 kg | tissu | corde_alfa, laine_ballot |
| `billot` | fixe | 0 0 0 | -3.25 23.22 -10.24 | -2.67 23.81 -9.54 | 1086 | — | 60 kg | bois | bois_coupe, bois_fume, os_ancien |
| `couperet` | libre | -2.969 23.604 -9.648 | -3.11 23.43 -9.73 | -2.83 23.77 -9.56 | 578 | — | 1,1 kg | metal | bois_vieux, fer_rouille |
| `bougie_ossuaire_1` | libre | 3.480 35.354 -5.647 | 3.46 35.32 -5.69 | 3.50 35.39 -5.60 | 2344 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_2` | libre | 3.392 35.452 -5.654 | 3.36 35.42 -5.72 | 3.42 35.49 -5.59 | 2344 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_3` | libre | 2.995 35.371 -5.699 | 2.96 35.34 -5.73 | 3.03 35.40 -5.67 | 2344 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_4` | libre | 2.869 35.436 -5.645 | 2.84 35.41 -5.70 | 2.90 35.46 -5.59 | 2344 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `bougie_ossuaire_5` | libre | 3.571 35.460 -5.654 | 3.53 35.43 -5.68 | 3.61 35.49 -5.63 | 2344 | — | 0,06 kg | cire | cire_use, meche_brulee |
| `crane_autel` | libre | 3.188 35.445 -5.620 | 3.12 35.34 -5.73 | 3.26 35.55 -5.51 | 3700 | — | 0,8 kg | os | crane_ancien, os_ancien |
| `lampe_ossuaire` | libre | 3.200 35.708 -5.539 | 3.15 35.64 -5.60 | 3.25 35.77 -5.48 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `bracelet_suspendu_1` | libre | -3.350 28.620 -7.184 | -3.39 28.59 -9.06 | -3.31 28.65 -7.15 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_2` | libre | -3.020 28.800 -7.274 | -3.05 28.76 -8.90 | -2.99 28.84 -7.24 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_3` | libre | -2.720 28.550 -7.137 | -2.76 28.52 -8.72 | -2.68 28.58 -7.11 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_4` | libre | -2.420 28.860 -7.238 | -2.46 28.85 -9.08 | -2.38 28.87 -7.21 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_5` | libre | -2.100 28.600 -7.196 | -2.13 28.56 -8.87 | -2.08 28.64 -7.17 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_6` | libre | -1.780 28.780 -7.186 | -1.80 28.74 -9.06 | -1.76 28.82 -7.16 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_7` | libre | -1.420 28.520 -7.280 | -1.46 28.50 -8.85 | -1.38 28.54 -7.25 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_8` | libre | -2.880 27.950 -7.134 | -2.90 27.91 -8.89 | -2.85 27.99 -7.10 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `bracelet_suspendu_9` | libre | -1.950 27.850 -6.730 | -1.99 27.84 -9.06 | -1.91 27.86 -6.70 | 1551 | — | 0,07 kg | argent | argent_emaille, argent_use, corail, laine_rouge |
| `braises_ogresse` | fixe | 0 0 0 | -4.19 25.11 -10.17 | -3.71 25.59 -10.10 | 98 | — | — | braise | braise_vive |
| `foyer_ogresse` | fixe | 0 0 0 | -4.77 24.46 -10.32 | -3.04 26.24 -9.92 | 5514 | — | — | pierre | cendre_fine, cendre_fine_bord, charbon_bois, moellons |
| `chaudron` | fixe | 0 0 0 | -4.50 24.84 -9.98 | -3.39 25.84 -9.34 | 4954 | — | 90 kg | metal | fer_rouille |
| `chaudron_contenu` | fixe | 0 0 0 | -4.41 24.88 -9.68 | -3.48 25.80 -9.35 | 2302 | — | — | eau | crane_ancien, eau_noire, os_ancien |
| `louche` | libre | -3.801 25.939 -9.357 | -3.91 25.67 -9.58 | -3.69 26.21 -9.14 | 126 | — | 1,2 kg | bois | bois_vieux |
| `chaussure_enfant` | libre | 0.460 26.333 -10.114 | 0.37 26.26 -10.16 | 0.55 26.41 -10.08 | 12654 | — | 0,16 kg | caoutchouc | coton_file, gomme_blanche, laiton, linceul, toile_rouge |
| `chaussures_1` | libre | 0.505 28.350 -10.146 | 0.36 28.23 -10.17 | 0.65 28.47 -10.12 | 1365 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_2` | libre | 0.527 28.014 -10.169 | 0.40 27.88 -10.20 | 0.66 28.15 -10.13 | 1500 | — | 0,7 kg | bois | bois_vieux, cuir_use, fer_rouille |
| `chaussures_3` | libre | 0.600 27.680 -10.125 | 0.46 27.57 -10.15 | 0.74 27.79 -10.10 | 1365 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_4` | libre | 0.599 27.345 -10.108 | 0.45 27.22 -10.13 | 0.75 27.47 -10.08 | 1365 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `chaussures_5` | libre | 0.601 27.011 -10.198 | 0.49 26.90 -10.23 | 0.72 27.12 -10.17 | 1500 | — | 0,7 kg | bois | bois_vieux, cuir_use, fer_rouille |
| `chaussures_6` | libre | 0.600 26.675 -10.192 | 0.48 26.58 -10.21 | 0.72 26.77 -10.17 | 1365 | — | 0,7 kg | cuir | cuir_brut, cuir_use, paille |
| `corde_silo` | fixe | 0 0 0 | -2.67 25.23 -10.12 | -0.89 26.00 -4.03 | 1860 | — | — | corde | corde_alfa |
| `couvercle_silo_1` | ouvrant | -4.550 25.050 -4.372 | -4.99 24.61 -4.44 | -4.13 25.47 -4.31 | 1500 | glisse le long de (0.80 0.60 0.00), de 0 à 62 cm | 68 kg | pierre | pierre_meule |
| `couvercle_silo_2a` | libre | -1.880 26.190 -4.373 | -2.27 25.80 -4.44 | -1.49 26.57 -4.30 | 900 | — | 36 kg | pierre | pierre_meule |
| `couvercle_silo_2b` | libre | -2.511 26.708 -4.444 | -2.89 26.38 -4.52 | -2.14 27.04 -4.37 | 900 | — | 32 kg | pierre | pierre_meule |
| `couvercle_silo_3` | ouvrant | -1.590 23.100 -4.337 | -2.04 22.68 -4.40 | -1.15 23.56 -4.27 | 1500 | glisse le long de (-0.92 0.40 0.00), de 0 à 50 cm | 68 kg | pierre | pierre_meule |
| `descente_parois` | fixe | 0 0 0 | -3.04 29.87 -9.87 | 1.32 34.11 -5.00 | 13084 | — | — | pierre | roche_taillee |
| `descente_plafond` | fixe | 0 0 0 | -2.86 29.77 -8.43 | 1.41 33.91 -4.91 | 3343 | — | — | pierre | roche_taillee |
| `descente_sol` | fixe | 0 0 0 | -3.04 28.62 -10.18 | 2.29 34.07 -6.53 | 6167 | — | — | terre | roche_taillee |
| `escalier_parois` | fixe | 0 0 0 | -3.94 16.49 -4.25 | -2.23 22.30 -0.75 | 11907 | — | — | pierre | roche_taillee |
| `escalier_plafond` | fixe | 0 0 0 | -3.80 17.70 -2.75 | -2.36 22.50 -0.75 | 2235 | — | — | pierre | roche_taillee |
| `escalier_sol` | fixe | 0 0 0 | -3.92 16.49 -4.33 | -2.31 21.78 -0.78 | 4387 | — | — | terre | roche_taillee |
| `etai_1` | fixe | 0 0 0 | 1.39 24.46 -4.55 | 1.97 25.60 -3.30 | 540 | — | — | bois | bois_fume |
| `etai_2` | fixe | 0 0 0 | 3.34 26.05 -4.96 | 4.29 27.10 -3.82 | 616 | — | — | bois | bois_fume |
| `etai_3` | fixe | 0 0 0 | 4.68 28.56 -5.56 | 5.80 29.19 -4.57 | 540 | — | — | bois | bois_fume |
| `lampe_galerie` | libre | 0.184 25.980 -3.317 | 0.13 25.93 -3.38 | 0.24 26.03 -3.25 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `galerie_parois` | fixe | 0 0 0 | 0.46 23.45 -6.40 | 6.40 32.36 -3.06 | 21436 | — | — | pierre | roche_taillee |
| `galerie_plafond` | fixe | 0 0 0 | 0.38 23.48 -5.40 | 6.36 32.26 -2.93 | 10619 | — | — | pierre | roche_taillee |
| `galerie_sol` | fixe | 0 0 0 | -0.39 24.08 -6.48 | 6.34 32.35 -4.33 | 7915 | — | — | terre | sol_caverne |
| `garde_manger_parois` | fixe | 0 0 0 | -6.46 21.73 -10.28 | 4.18 30.56 -6.51 | 41208 | — | — | pierre | roche_caverne |
| `garde_manger_plafond` | fixe | 0 0 0 | -6.24 21.82 -9.74 | 4.12 30.40 -6.50 | 30955 | — | — | pierre | roche_caverne |
| `garde_manger_sol` | fixe | 0 0 0 | -6.31 21.98 -10.43 | 4.11 30.46 -9.14 | 28146 | — | — | terre | sol_caverne |
| `grain_1` | fixe | 0 0 0 | -5.35 24.25 -5.64 | -3.75 25.85 -5.42 | 978 | — | — | grain | orge_moisie |
| `grain_2` | fixe | 0 0 0 | -2.85 22.50 -5.38 | -1.25 24.10 -5.16 | 978 | — | — | grain | orge_moisie |
| `grain_renverse` | fixe | 0 0 0 | -1.39 22.71 -4.47 | 0.32 24.21 -4.22 | 3406 | — | — | grain | orge_moisie, orge_moisie_bord |
| `grain_effondre` | fixe | 0 0 0 | -3.47 24.84 -10.28 | -1.69 26.59 -9.98 | 3602 | — | — | grain | orge_moisie, orge_moisie_bord |
| `refus_os` | fixe | 0 0 0 | -4.45 24.06 -10.27 | -1.76 26.59 -9.89 | 14132 | — | — | os | crane_ancien, os_ancien |
| `jarre_ogresse_1` | libre | -5.239 24.750 -9.721 | -5.48 24.45 -10.15 | -5.00 25.05 -9.30 | 2248 | — | 13,95 kg | terre cuite | poterie_jarre |
| `jarre_ogresse_2` | libre | -5.032 24.140 -9.739 | -5.35 23.83 -10.17 | -4.71 24.45 -9.31 | 2068 | — | 15,75 kg | terre cuite | terre_cuite |
| `jarre_ogresse_3` | libre | -4.538 23.797 -9.757 | -4.74 23.56 -10.10 | -4.34 24.04 -9.41 | 2248 | — | 11,25 kg | terre cuite | poterie_jarre |
| `jarre_silo_1` | libre | -5.049 24.305 -4.164 | -5.21 24.18 -4.39 | -4.89 24.43 -3.94 | 2248 | — | 4,1 kg | terre cuite | poterie_jarre |
| `jarre_silo_2` | libre | -4.724 24.018 -4.271 | -4.83 23.89 -4.42 | -4.62 24.14 -4.12 | 2068 | — | 3 kg | terre cuite | terre_cuite |
| `lampe_silos` | libre | -4.981 22.271 -3.289 | -5.03 22.21 -3.35 | -4.93 22.33 -3.23 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `pic` | libre | -5.490 23.550 -3.886 | -5.65 23.30 -4.32 | -5.33 23.80 -3.45 | 844 | — | 2,8 kg | metal | bois_vieux, fer_rouille |
| `main_courante` | fixe | 0 0 0 | -3.95 17.53 -3.76 | -3.27 21.72 -0.99 | 2744 | — | — | metal | corde_alfa, fer_rouille |
| `lampe_escalier` | libre | -2.867 19.600 -2.006 | -2.93 19.55 -2.07 | -2.80 19.65 -1.94 | 1628 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `lit_vide` | fixe | 0 0 0 | 3.86 25.65 -5.13 | 5.46 27.08 -4.50 | 15742 | — | — | tissu | corde_alfa, linceul |
| `mains_henne` | fixe | 0 0 0 | 3.82 33.77 -5.18 | 5.16 35.25 -4.30 | 3808 | — | — | pierre | mains_roche |
| `mare` | fixe | 0 0 0 | -1.84 24.02 -10.24 | 0.75 25.49 -10.24 | 2600 | — | — | eau | eau_noire |
| `mare_berge` | fixe | 0 0 0 | -2.00 23.27 -10.37 | 1.09 26.20 -9.99 | 11000 | — | — | boue | sol_caverne |
| `mort_1` | fixe | 0 0 0 | 0.69 23.71 -4.09 | 2.16 24.44 -3.90 | 7298 | — | — | tissu | corde_alfa, linceul |
| `mort_2` | fixe | 0 0 0 | 1.58 25.68 -4.33 | 2.83 26.75 -4.11 | 12276 | — | — | tissu | corde_alfa, crane_ancien, linceul, os_ancien |
| `mort_3` | fixe | 0 0 0 | 4.01 28.17 -5.31 | 4.96 29.61 -4.80 | 20046 | — | — | os | corde_alfa, crane_ancien, linceul, os_ancien |
| `mort_4` | fixe | 0 0 0 | 5.54 29.98 -5.60 | 6.21 31.48 -5.42 | 7298 | — | — | tissu | corde_alfa, linceul |
| `nid` | fixe | 0 0 0 | -5.93 27.45 -10.30 | -3.53 29.54 -9.77 | 15547 | — | — | tissu | cheveux_feutres, cheveux_meches, crane_ancien, jute, linceul, os_ancien, tissage_axxam |
| `ossements_eboules` | fixe | 0 0 0 | 1.97 31.88 -6.63 | 3.35 33.23 -6.40 | 17430 | — | — | os | crane_ancien, os_ancien |
| `ossuaire_cranes_1` | fixe | 0 0 0 | 1.48 32.73 -6.23 | 5.12 35.47 -5.12 | 33160 | — | — | os | crane_ancien |
| `ossuaire_cranes_2` | fixe | 0 0 0 | 1.50 31.64 -6.22 | 3.69 32.92 -5.14 | 15400 | — | — | os | crane_ancien |
| `ossuaire_mur_1` | fixe | 0 0 0 | 1.08 32.50 -6.75 | 5.52 35.88 -4.54 | 27227 | — | — | os | os_ancien, ossuaire_os |
| `ossuaire_mur_2` | fixe | 0 0 0 | 1.13 31.24 -6.74 | 3.80 32.94 -4.52 | 13552 | — | — | os | os_ancien, ossuaire_os |
| `ossuaire_parois` | fixe | 0 0 0 | 1.11 31.49 -6.63 | 5.27 35.89 -4.55 | 14300 | — | — | pierre | roche_taillee |
| `ossuaire_plafond` | fixe | 0 0 0 | 1.28 31.68 -5.23 | 5.10 35.48 -3.97 | 8030 | — | — | pierre | roche_taillee |
| `ossuaire_sol` | fixe | 0 0 0 | 1.19 31.54 -6.67 | 5.20 35.64 -6.49 | 8645 | — | — | terre | sol_caverne |
| `panier_1` | libre | -0.619 22.879 -4.218 | -0.86 22.64 -4.38 | -0.38 23.11 -4.06 | 3556 | — | 6 kg | végétal | corde_alfa, orge_moisie |
| `panier_2` | libre | -1.097 22.551 -4.220 | -1.29 22.35 -4.35 | -0.91 22.75 -4.09 | 2872 | — | 0,7 kg | végétal | corde_alfa |
| `panier_3` | libre | -0.768 23.556 -4.239 | -0.91 23.33 -4.47 | -0.63 23.78 -4.01 | 3180 | — | 0,7 kg | végétal | corde_alfa |
| `poterie_tombe_1` | libre | 0.782 23.994 -4.058 | 0.70 23.91 -4.09 | 0.86 24.07 -4.03 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `poterie_tombe_2` | libre | 0.930 24.317 -4.361 | 0.87 24.24 -4.44 | 0.99 24.39 -4.29 | 1028 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `poterie_tombe_3` | libre | 1.969 25.526 -4.420 | 1.89 25.46 -4.52 | 2.05 25.60 -4.32 | 1274 | — | 0,4 kg | terre cuite | poterie_kabyle |
| `poterie_tombe_4` | libre | 4.553 28.282 -5.292 | 4.46 28.19 -5.32 | 4.64 28.37 -5.26 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `poterie_tombe_5` | libre | 4.475 28.675 -4.940 | 4.40 28.61 -5.04 | 4.55 28.74 -4.84 | 1274 | — | 0,4 kg | terre cuite | poterie_kabyle |
| `poterie_tombe_6` | libre | 5.812 30.155 -5.511 | 5.73 30.10 -5.58 | 5.89 30.21 -5.44 | 1028 | — | 0,4 kg | terre cuite | meche_brulee, poterie_kabyle, the |
| `poterie_tombe_7` | libre | 5.534 31.203 -5.566 | 5.46 31.13 -5.59 | 5.61 31.27 -5.54 | 900 | — | 0,4 kg | terre cuite | terre_cuite |
| `racines` | fixe | 0 0 0 | -3.86 18.29 -2.34 | -2.84 21.03 -0.96 | 4052 | — | — | bois | bois_vieux |
| `silos_parois` | fixe | 0 0 0 | -5.89 21.55 -7.00 | 0.75 27.35 -2.07 | 46730 | — | — | pierre | roche_taillee |
| `silos_plafond` | fixe | 0 0 0 | -5.80 21.60 -5.23 | 0.69 27.29 -1.90 | 19873 | — | — | pierre | roche_taillee |
| `silos_sol` | fixe | 0 0 0 | -5.80 21.69 -6.32 | 0.69 27.19 -4.21 | 20831 | — | — | terre | sol_caverne |
| `stalactites` | fixe | 0 0 0 | -5.59 23.12 -9.08 | 0.89 28.24 -6.67 | 10810 | — | — | pierre | calcite |
| `stalagmites` | fixe | 0 0 0 | -5.75 23.12 -10.49 | 0.74 27.75 -8.87 | 4022 | — | — | pierre | calcite |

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
- `corde_silo` : à afficher quand le joueur l'a nouée ; 5,8 m, descend jusqu'au garde-manger.
- `couvercle_silo_1` : glisse sur le côté ; il faut les deux mains.
- `couvercle_silo_2a` : couvercle brisé du silo effondré.
- `couvercle_silo_3` : déjà tiré à moitié : le trou est entrouvert.
- `descente_sol` : marches de 22 cm.
- `escalier_sol` : marches de 24 cm, taillées raides ; le haut arrive au ras de la trappe.
- `etai_2` : bois de mine ; le deuxième a cédé.
- `lampe_galerie` : lampe à huile : une flamme peut y être placée.
- `galerie_sol` : se franchit courbé ; cinq lits creusés dans les parois.
- `garde_manger_sol` : roche naturelle ; creux de la mare et faille d'où vient le courant d'air.
- `grain_1` : orge noircie, au fond du silo fermé.
- `grain_renverse` : tas renversé d'un panier.
- `grain_effondre` : tombé du silo crevé, juste au-dessus.
- `refus_os` : restes de repas.
- `lampe_silos` : lampe à huile : une flamme peut y être placée.
- `pic` : appuyé à la paroi.
- `lampe_escalier` : lampe à huile : une flamme peut y être placée.
- `lit_vide` : le corps n'est plus là ; les cordes sont coupées.
- `mains_henne` : décalque : à poser en Decal ou en matière Masked.
- `mare` : surface d'eau noire, à z = -10.24 ; à remplacer par une matière d'eau dans Unreal.
- `mare_berge` : boue fine autour de la mare, posée sur le sol de la grotte.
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
- `racines` : racines du figuier de la cour.
- `silos_sol` : trois bouches de silo dans le sol ; celui du milieu est crevé et donne sur le garde-manger.
- `stalactites` : 89 ; l'eau goutte de leur pointe.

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
