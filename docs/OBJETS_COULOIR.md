# Objets du couloir

Écrit par `python pipeline/objets_couloir.py --fiche`, d'après les fichiers de `game/assets/models/couloir/`. Images dans `media/objets/`.

Sommets dans le repère du couloir (mètres, Z vers le haut) : importer chaque objet à l'origine, sans rotation ni échelle. Exception : `porte_ancienne`, à poser en (-0.48, 11.16, 0.06), sa charnière.

## Matières à ajouter dans Unreal

Textures en 1024 (`_albedo`, `_normal`, `_orm`), relief OpenGL. Les UV sont déjà à l'échelle : une répétition = une unité d'UV. Elles s'ajoutent à `SETS` dans `unreal/scripts/build_couloir.py`. L'usure est déjà peinte : partir sans salissure supplémentaire.

| Matière | Remplace | Une répétition couvre |
|---|---|---|
| `laine_burnous` | laine (burnous) | 0,8 m |
| `soie_burnous` | laine (ganse et glands du burnous) | 0,1 m |
| `portrait_femme` | photo1 (cadre_1) | posée une fois sur la photo (UV de 0 à 1) |
| `portrait_soeurs` | photo2 (cadre_2) | posée une fois sur la photo (UV de 0 à 1) |
| `portrait_famille` | photo3 (cadre_3) | posée une fois sur la photo (UV de 0 à 1) |
| `plastique_bleu_use` | plastique_bleu | 0,5 m |
| `plastique_gris_use` | plastique_gris | 0,5 m |
| `bakelite` | noir (téléphone, douilles, compteur) | 0,4 m |
| `fer_rouille` | fer | 0,5 m |
| `cuir_use` | cuir | 0,3 m |
| `cuir_brut` | noir (semelles des babouches) | 0,3 m |
| `drap` | laine (voile du miroir) | 0,5 m |
| `email_jauni` | email | 0,5 m |
| `laiton` | fer (poignées, vis, culots) | 0,25 m |
| `paille` | bois_verni (assise de la chaise) | 0,2 m |
| `porte_sculptee` | bois_vieux (face sculptée de la porte ancienne) | posée une fois sur toute la porte (UV de 0 à 1) |

Matières unies encore utilisées (sans texture) : `ampoule`, `ampoule_morte`, `fil`, `miroir`, `noir`, `verre`.

## Les 23 objets

| Objet | Minimum | Maximum | Triangles | Matériaux |
|---|---|---|---|---|
| `bidon_bleu` | 0.58 4.44 0.00 | 0.86 4.66 0.43 | 22068 | plastique_bleu_use |
| `bidon_gris` | 0.56 4.85 0.00 | 0.84 5.05 0.42 | 22068 | plastique_gris_use |
| `babouches_cuir` | -0.84 5.16 0.00 | -0.61 5.45 0.05 | 28024 | cuir_brut, cuir_use, paille |
| `babouches_bois` | -0.82 3.48 0.00 | -0.56 3.73 0.07 | 17456 | bois_vieux, cuir_use, fer_rouille |
| `console_miroir_telephone` | 0.60 2.29 0.00 | 0.95 3.21 1.96 | 59654 | bakelite, bois_verni, drap, email_jauni, fil, laiton, miroir, noir |
| `burnous` | 0.68 8.65 0.46 | 0.95 9.20 2.02 | 41074 | bois_verni, fer_rouille, laine_burnous, noir, soie_burnous |
| `cadre_1` | -0.95 1.82 1.39 | -0.92 2.18 1.87 | 534 | bois_verni, fer_rouille, portrait_femme |
| `cadre_2` | -0.95 2.46 1.36 | -0.92 2.78 1.75 | 534 | bois_verni, fer_rouille, portrait_soeurs |
| `cadre_3` | -0.95 6.07 1.33 | -0.92 6.53 1.87 | 534 | bois_verni, fer_rouille, portrait_famille |
| `fil_ampoule` | -0.93 2.56 2.38 | 0.04 2.71 2.85 | 12444 | bakelite, email_jauni, fer_rouille, laiton, noir |
| `ampoule` | -0.03 2.57 2.31 | 0.03 2.63 2.38 | 3600 | ampoule |
| `fil_ampoule_morte` | -0.93 8.36 2.30 | 0.04 8.44 2.85 | 12944 | bakelite, email_jauni, fer_rouille, laiton, noir |
| `ampoule_morte` | -0.03 8.37 2.23 | 0.03 8.43 2.30 | 3600 | ampoule_morte |
| `interrupteur_entree` | 0.93 0.71 1.21 | 0.95 0.79 1.29 | 3016 | email_jauni, laiton, noir |
| `interrupteur_salon` | -0.95 3.58 1.16 | -0.91 3.66 2.82 | 4672 | email_jauni, fer_rouille, laiton, noir |
| `compteur` | 0.82 0.23 1.74 | 0.95 0.52 2.85 | 19857 | bakelite, bois_verni, cuir_use, email_jauni, fer_rouille, laiton, noir, plastique_gris_use |
| `fer_a_cheval` | -0.05 10.96 2.25 | 0.05 10.97 2.37 | 6324 | fer_rouille |
| `porte_entree` | -0.50 -0.10 0.00 | 0.50 0.04 2.12 | 22704 | fer_rouille, laiton, metal_peint, noir, verre |
| `fenetre` | 0.88 6.17 0.97 | 1.24 7.23 2.19 | 17860 | bois_vieux, fer_rouille, granito, verre |
| `encadrement_salon` | -1.17 3.94 -0.04 | -0.92 5.01 2.15 | 7122 | bois_verni, laiton, noir, pierre |
| `encadrement_ancien` | -0.75 10.96 -0.05 | 0.75 11.64 2.07 | 28120 | bois_vieux, pierre |
| `porte_ancienne` | 0.00 -0.05 0.01 | 0.96 0.06 1.80 | 52308 | bois_vieux, fer_rouille, noir, porte_sculptee |
| `chaise` | -0.06 9.31 0.00 | 0.87 10.06 0.45 | 12180 | bois_verni, paille |

Total : 398697 triangles.
