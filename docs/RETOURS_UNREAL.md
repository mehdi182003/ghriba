# Retours d'Unreal vers la session de modélisation

Tenu par la session Unreal (PC de Mehdi). Une ligne par défaut : pièce, problème, image si possible. La session cloud corrige dans Blender, puis note « fait » dans la dernière colonne.

## Défauts de modèles, de matières ou de tailles

| Date | Pièce | Problème | Fait |
|---|---|---|---|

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
| Source | `place_lampe_1` à `_9`, `eau_source_1` à `_5`, pot de fèves, voile, bague, demi-bracelet, la mariée | en cours de modélisation |

## Points de jeu à trancher

- Quatre lampes sont nécessaires à la source : deux viennent de l'axxam, une du moulin ; la dernière viendrait du sous-sol, à visiter donc avant.
- `bidon_huile` (cuisine) et `jarre_huile_1` contiennent déjà de l'huile : le moulin n'est plus obligatoire. Les vider, ou dire pourquoi elle ne brûle pas.
- La clé du moulin s'obtient sans avoir lu le cahier : ajouter une condition, sinon l'indice peut être manqué.
- Rien ne verrouille la trappe du sous-sol au premier passage dans l'axxam.
- Sons absents : pompe, robinets, bouilloire, planches arrachées, meule, voix de Settut.

## Ordre de jeu possible

Rue → couloir et salon → axxam → cuisine et cour (prendre la hachette) → salle d'eau → chambre → moulin → haut du sous-sol → source → garde-manger → remontée par la corde. Aucune boucle sans issue trouvée.
