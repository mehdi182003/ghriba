# Retours d'Unreal vers la session de modélisation

Tenu par la session Unreal (PC de Mehdi). Une ligne par défaut : pièce, problème, image si possible. La session cloud corrige dans Blender, puis note « fait » dans la dernière colonne.

## Défauts de modèles, de matières ou de tailles

| Date | Pièce | Problème | Fait |
|---|---|---|---|
| 25 décembre 2026 | `console_miroir_telephone` | Le voile, vu de face à la lampe, paraît plat : les plis se lisent comme des traits fins. Il faudrait des plis plus creux, avec un vrai volume, et un bas moins régulier. | fait le 25 décembre 2026 : le drap tombe vraiment (calcul de tissu), le haut retombe par-dessus la ficelle, plis profonds et inégaux, un coin resté accroché au cadre. Réimporter le modèle et la matière `drap`. Image : `media/objets/console_miroir_telephone.png` |

## Pièces qui manquent pour jouer les énigmes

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
