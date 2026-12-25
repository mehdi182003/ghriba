#!/bin/sh
# Regenerates every asset, in order. Needs python (see requirements.txt), ffmpeg and godot 4.6 in PATH.
set -e
cd "$(dirname "$0")/.."
mkdir -p build game/assets/textures game/assets/models game/assets/lightmaps game/assets/audio
export OMP_NUM_THREADS=1
python pipeline/make_textures.py
for i in 1 2 3; do python pipeline/photos.py $i; done
python pipeline/make_audio.py
python pipeline/level.py
python pipeline/textures_objets.py
python pipeline/textures_tissus.py             # burnous wool, fleece, bread crust; family pictures once they have been taken
python pipeline/objets_couloir.py --image      # corridor props for Unreal, one file each
python pipeline/objets_couloir.py --fiche
python pipeline/textures_maison.py             # materials of the living room and of the old house
python pipeline/objets_salon.py --image
python pipeline/objets_axxam.py --image
python pipeline/objets_petits.py --image        # key, bracelets, letter, salt
python pipeline/textures_sous_sol.py           # rock, bones, shrouds, hair, yarn
python pipeline/textures_mare.py              # mud and water of the pool, laid once
python pipeline/ossements.py                   # skulls and stacked bones
python pipeline/caverne.py                     # hollow of the basement, cached in build/
python pipeline/objets_sous_sol.py --image
python pipeline/textures_cuisine.py           # materials of the kitchen
python pipeline/objets_cuisine.py --image
python pipeline/textures_cour.py              # materials of the courtyard
python pipeline/objets_cour.py --image        # ground, walls, roofs, gate
python pipeline/objets_jardin.py --image      # props of the courtyard; one of them lies in the kitchen dresser
python pipeline/objets_vaisselle.py --image   # crockery and food of the kitchen
python pipeline/textures_chambre.py           # materials of the bedroom
python pipeline/objets_chambre.py --image     # walls, door, boards, window, lace
python pipeline/objets_lit.py --image         # bed and bedside; the cloths are dropped by simulation
python pipeline/objets_armoire.py --image     # wardrobe, sheet over the mirror, dresses, notebook
python pipeline/objets_commode.py --image     # chest of drawers and what stands on it
python pipeline/objets_poele.py --image       # stove, chair, clothes, lamp, salt
python pipeline/textures_eau.py               # materials of the washroom
python pipeline/objets_eau.py --image         # its walls, floor, ceiling, louvred window
python pipeline/objets_bain.py --image        # bath, water heater, washbasin, curtain, hair
python pipeline/textures_facade.py            # materials of the front and of the lane
python pipeline/textures_vegetal.py           # bark, leaves, wild plants, trees of the slope
python pipeline/imprimes.py                   # everything printed: tins, papers, newspaper, stencils
python pipeline/objets_facade.py --image      # front, steps, letter box, bench, chairs of the wake
python pipeline/objets_rue.py --image         # lane, dry-stone walls, olive tree, car, ivy, vine
python pipeline/paysage.py relief             # the country round the house: relief, then the picture, about ten minutes
python pipeline/paysage.py rendu
python pipeline/paysage.py ciel compose lune
python pipeline/textures_foret.py             # leaves and barks of the trees in the round, about ten minutes
python pipeline/objets_arbres.py              # the few trees and bushes repeated outside (arbres/), before the places that plant them
python pipeline/vue_arbres.py olivier_a olivier_b chene_vert_a chene_vert_b frene lentisque_a lentisque_b lentisque_c --jour
python pipeline/objets_dehors.py --image      # slope, trees, mountains, sky, moon
python pipeline/objets_cachettes.py --image   # slatted cupboard of the corridor
python pipeline/textures_moulin.py            # materials of the oil mill
python pipeline/objets_moulin.py --image      # building, millstone, press
python pipeline/objets_olives.py --image      # jars, sacks, tools, Settut's corner, the mule
python pipeline/objets_terrain_moulin.py --image   # land, road, bank, olive trees around the mill
python pipeline/textures_source.py            # materials of the spring
python pipeline/objets_source.py --image      # vault, basins, washing place, rock
python pipeline/objets_tala.py --image        # what stands and grows there
python pipeline/textures_foret.py papiers_foret      # sign and notebook of the forest service
python pipeline/objets_foret.py --image       # Akfadou forest: land, great oaks, footbridge, hut
python pipeline/objets_grotte.py --image      # the three doors, the bracelets, Teryel's round chamber
python pipeline/objets_sentier.py --image     # what lies along the path
python pipeline/textures_ecole.py             # materials of the school: paints, boards, papers, slates, Bou Berrak
for i in 1 2 3; do python pipeline/berrak.py $i; done   # his blanket falls, cached in build/
python pipeline/objets_ecole.py --image       # school: classroom, store room, covered yard, yard, land
python pipeline/objets_classe.py --image      # what is in the classroom
python pipeline/textures_enigmes.py           # steam on the panes
python pipeline/objets_enigmes.py --image     # pieces asked for by the riddles, in every place
for a in loin pres; do python pipeline/mariee.py $a; done   # her veil and her dress fall, cached in build/
python pipeline/objets_mariee.py --image      # the bride of the spring
python pipeline/robe.py                   # cloth simulation, cached in build/
python pipeline/cheveux.py
python pipeline/teryel.py peindre
python pipeline/unreal.py
for s in robe_v2 robe_peinte parure peau_v2 extremites cheveux_v2; do python pipeline/$s.py; done      # second Teryel, next to the first
python pipeline/teryel_v2.py
python pipeline/teryel_v2.py export
python pipeline/membres.py                     # third Teryel: whole legs and arms
python pipeline/drape.py modele                # her dress simulated on the forty movements, then carried by extra bones; about an hour
python pipeline/drape.py simuler tout
python pipeline/drape.py os
python pipeline/drape.py tours tout
python pipeline/teryel_v3.py
python pipeline/teryel_v3.py export
export TERYEL=4                                # fourth Teryel: broader, taller, same bones; about an hour as well
python pipeline/teryel_v4.py corps
python pipeline/teryel_v4.py pres
python pipeline/drape.py simuler tout
python pipeline/drape.py os
python pipeline/drape.py tours tout
python pipeline/teryel_v4.py
python pipeline/teryel_v4.py cheveux
python pipeline/teryel_v4.py export
unset TERYEL
python pipeline/portraits.py                  # the family sits for its pictures: modelled and draped people, photographed in the courtyard
python pipeline/textures_tissus.py            # the prints
python pipeline/textures_chambre.py tirage_date
python pipeline/objets_couloir.py cadre_1 cadre_2 cadre_3 --image
python pipeline/objets_salon.py cadres_buffet cadre_mur --image
python pipeline/objets_commode.py photo_datee --image
python pipeline/fiche_teryel.py                # docs/TERYEL.md
for s in passage effondre recule plafond dessous; do python pipeline/scenes_teryel.py $s video --ips=12 --res=640x360 --spp=8; python pipeline/scenes_teryel.py $s montage --ips=12; done      # short films of her scenes, hours
TERYEL=4 SORTIE=media/teryel python pipeline/scenes_teryel.py porte image 1.7,4.8,6.3 --res=1600x900 --spp=32      # the fourth one in the bedroom door
TERYEL=4 python pipeline/scenes_teryel.py porte video --ips=12 --res=640x360 --spp=10; TERYEL=4 python pipeline/scenes_teryel.py porte montage --ips=12      # and its film
python pipeline/planche_teryel.py              # media/teryel/mouvements.png, ten poses on one sheet
python pipeline/sons_teryel.py                 # her voice, the house, the chase
python pipeline/sons_objets.py                 # mechanisms and water
python pipeline/sons_lieux.py                  # forest and school
python pipeline/images_objets.py moulin olives source tala      # one picture per prop, for those that have none yet
python pipeline/fiche.py                       # docs/OBJETS.md, written from the delivered files
python pipeline/export.py
unset OMP_NUM_THREADS
for r in couloir salon axxam; do for g in 0 1 2; do python pipeline/bake.py $r $g 1024 80; done; done
python pipeline/lightmaps.py
python pipeline/import_settings.py
cd game && godot --headless --import && godot --headless -s res://outils/cheveux.gd
