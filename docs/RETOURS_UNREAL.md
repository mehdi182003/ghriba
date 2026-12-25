# Retours d'Unreal vers la session de modélisation

Tenu par la session Unreal (PC de Mehdi). Une ligne par défaut : pièce, problème, image si possible. La session cloud corrige dans Blender, puis note « fait » dans la dernière colonne.

## Défauts de modèles, de matières ou de tailles

| Date | Pièce | Problème | Fait |
|---|---|---|---|
| 25 décembre 2026 | `console_miroir_telephone` | Le voile, vu de face à la lampe, paraît plat : les plis se lisent comme des traits fins. Il faudrait des plis plus creux, avec un vrai volume, et un bas moins régulier. | fait le 25 décembre 2026 : le drap tombe vraiment (calcul de tissu), le haut retombe par-dessus la ficelle, plis profonds et inégaux, un coin resté accroché au cadre. Réimporter le modèle et la matière `drap`. Image : `media/objets/console_miroir_telephone.png` |
| 25 décembre 2026 | Teryel : taille et carrure | **Demande de Mehdi** : plus grande, plus imposante, même direction artistique, jamais élégante. Dans Unreal, elle est agrandie de 20 % (2,35 m debout) et ses épaules, bras et mains sont élargis par les os. Faire la même chose proprement dans une nouvelle version, à côté de `teryel_v3.glb` : épaules et dos plus larges, bras et doigts plus longs, mains plus fortes, nuque épaisse, robe recalculée sur ce corps. Le visage validé, le squelette et les noms des animations ne changent pas. | |
| 25 décembre 2026 | Teryel : passage des portes | **Demande de Mehdi** : elle agrippe le haut de la porte et se baisse pour entrer, tellement elle est grande. `passe_porte_basse` sert déjà, main recalée sur le vrai linteau. À faire à sa nouvelle taille : une version lente (les doigts d'abord, puis la tête, un temps d'arrêt à regarder la pièce, le dos qui racle et se déplie) et une version de poursuite, brutale, en 1,5 s. Linteaux mesurés : 2,04 à 2,06 m (chambre, cuisine, salon, largeur 0,78 à 0,87 m) et 1,87 m (vieille maison, largeur 0,90 m, mur de 68 cm). Variante : elle reste pliée dans l'encadrement sans entrer (cuisine, salle d'eau). | |
| 25 décembre 2026 | Cris de Teryel | Mehdi les a entendus et doute du résultat. Ils viennent maintenant d'un corps bien plus grand : plus graves, plus de poitrine et de gorge, moins synthétiques. En attendant, Unreal les joue à 82 % de hauteur, avec une seconde couche plus grave pour la capture. | |
| 25 décembre 2026 | Teryel : yeux | Dans `teryel_v3.glb`, les faces des yeux sont tournées vers l'intérieur : on voyait le fond rouge de l'œil à travers. Retournées à l'import dans Unreal ; à corriger dans la prochaine version. | |
| 25 décembre 2026 | Teryel : cheveux | De loin et à 2 m, des mèches larges et grasses devant le visage marchent très bien. À moins d'un mètre (la capture), elles font du plastique : prévoir dans la nouvelle version deux jeux, des mèches larges pour l'ensemble et des mèches fines, écartées du visage, pour les gros plans. | |
| 25 décembre 2026 | Teryel : mouvements | `passe_cachette` part 1,70 m derrière la racine annoncée. `quatre_pattes` dure 0,97 s, la fiche dit 1,0. Ongles de 5 à 17 cm sous le sol dans `quatre_pattes`, `sous_lit` et `se_deplie`. `passe_porte_basse` : la main se ferme sur une barre placée à l'intérieur du mur ; elle doit s'accrocher au bord du linteau. | |
| 25 décembre 2026 | Teryel : cheveux et robe | Dans les `.abc`, la largeur en mètres est lue en centimètres et il n'y a pas d'attribut de couleur. Dans les textures de la robe, les pixels transparents sont noirs et font un liseré ; compensé à l'import. | |
| 25 décembre 2026 | Moulin, `moulin_aire` | Rien autour : on voyait le ciel sous l'horizon, comme un lac. Un sol simple est fabriqué par `unreal/scripts/prepare_terrain.py`. Un vrai terrain avec talus, chemin et oliviers serait mieux. | |
| 25 décembre 2026 | `robe_veuve`, `oeilleres_1`, `oeilleres_2` | Livrées sans fiche dans `pieces.json` : elles ne sont pas posées. | |
| 25 décembre 2026 | `eau_dentier`, `griffures_porte` | Masse absente dans `pieces.json`. | |
| 25 décembre 2026 | Cuisine, claustra | Il donne sur le mur de la salle d'eau et non sur l'extérieur : la lune n'y passe pas. | |
| 25 décembre 2026 | Matière `comptes_moulin` | Les bâtons au charbon se lisent mal sur un mur sombre. | |
| 25 décembre 2026 | Matière `filet_source` | Les traînées suivent U alors que l'eau coule le long de V. Compensé dans Unreal. | |
| 25 décembre 2026 | Matières `scourtin`, `scourtin_cheveux` | Annoncées découpées, mais livrées sans alpha. | |
| 25 décembre 2026 | Matières `argent_grave`, `charbon_bois`, `tuyau_orange`, `plastique_vert`, `pousse_verte`, `verre_martele` | L'échelle écrite dans la fiche n'est pas celle du fichier. | |
| 25 décembre 2026 | `email_blanc` sur le frigo, `salon_haut` | Les éclats de rouille du frigo se répètent visiblement ; le haut des murs du salon ressemble à du tissu froissé. | |

## Pièces qui manquent pour jouer les énigmes

**Mise à jour du 25 décembre 2026** : les clés de secours, la chaîne cassée, les buées, la moitié de bracelet, les pierres, les cordes, le silo noyé et l'heure du miroir sont branchés dans `enigmes.py` et jouables. Restent les voix de Settut, les sons de la meule, de la pompe et de l'eau qui bout, et le reflet de la mariée.

Relevé le 24 décembre 2026 en comparant `docs/LIEUX.md` aux `pieces.json`. Les lignes marquées *Mehdi* attendent son choix (section « À décider par Mehdi »).

| Lieu | Il manque | Pourquoi |
|---|---|---|
| Rue | clé de secours, sous `pot_fleurs_1` | entrer dans la maison au début |
| Rue | clé de la boîte aux lettres, ou une façon de l'ouvrir sans la `pelle` (elle est dans la cour) | lire le courrier dès l'arrivée |
| Rue, cour | clé du cadenas du portail, ou un autre chemin | **aucun chemin ne mène au moulin** : la brèche de la rue est réservée à la source |
| Cuisine, salle d'eau | mot tracé au doigt dans la buée (décalque) | la bouilloire et le chauffe-bain ne servent à rien sans lui |
| Salle d'eau | objet noué dans les cheveux (*Mehdi*) | la première moitié du bracelet y trouverait sa place : elle n'existe nulle part ailleurs |
| Chambre | heure montrée par le réveil dans le miroir, à écrire dans `LIEUX.md` | première différence à corriger |
| Sous-sol | pierre à jeter, corde à porter (`corde_silo` est déjà nouée) | énigme des silos et raccourci |
| Sous-sol | un silo avec de l'eau : les silos 1 et 3 sont pleins de grain | l'éclaboussure annoncée n'a pas de cause |
| Moulin | voix de **Settut** (une dizaine de phrases, vieille femme, tout près) | elle n'existe qu'en sous-titres pour l'instant |
| Moulin | pierre qui roule sur les noyaux (boucle), grincement de l'axe | pousser la flèche est presque muet |
| Moulin | une corde à prendre | je prends celle du licol du mulet en attendant |
| Source | la mariée, au moins son reflet dans l'eau | les autres pièces sont livrées, `bracelet_moitie` compris |

## Points de jeu à trancher

- Quatre lampes sont nécessaires à la source : deux viennent de l'axxam, une du moulin ; la dernière viendrait du sous-sol, à visiter donc avant.
- `bidon_huile` (cuisine) et `jarre_huile_1` contiennent déjà de l'huile : le moulin n'est plus obligatoire. Les vider, ou dire pourquoi elle ne brûle pas.
- La clé du moulin s'obtient sans avoir lu le cahier : ajouter une condition, sinon l'indice peut être manqué.
- Choix faits pour pouvoir jouer, tous modifiables dans `unreal/scripts/enigmes.py` (lignes marquées `PROPOSITION`) : la hachette casse la chaîne du portail et ouvre le chemin du moulin ; la moitié de bracelet est nouée dans les cheveux de la baignoire ; les deux moitiés réunies ouvrent la porte d'entrée et terminent le chapitre.
- Source : chaque place de lampe éclaire un bassin, sauf la niche de gauche au fond, qui en éclaire deux. Quatre lampes suffisent donc tout juste.
- Rien ne verrouille la trappe du sous-sol au premier passage dans l'axxam.
- Sons absents : pompe, robinets, bouilloire, planches arrachées, meule, voix de Settut.

## Ordre de jeu possible

Rue → couloir et salon → axxam → cuisine et cour (prendre la hachette) → salle d'eau → chambre → moulin → haut du sous-sol → source → garde-manger → remontée par la corde. Aucune boucle sans issue trouvée.
