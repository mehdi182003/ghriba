"""The puzzles, as a table: no Unreal in here, so that it can be checked offline (python unreal/scripts/enigmes.py).

A step sits on a part ("piece": it takes its place) or at a point ("ou": metres, Blender axes). See DEFAUTS for the fields and build_enigmes.py for what they do.
Names: "piece:<part>" is the tag of a part. A known thing called "objet:..." shows in the bag (Tab).
"""
import json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DOSSIERS = dict(salon="Salon", axxam="Axxam", cuisine="Cuisine", cour="Cour", chambre="Chambre", salle_eau="SalleEau", facade="Facade", dehors="Dehors", cachettes="Cachettes", objets="Objets", sous_sol="SousSol", moulin="Moulin", source="Source", foret="Foret", ecole="Ecole")
DEFAUTS = dict(texte="", portee=170, apres=[], exige=[], manque="", donne=[], perd=[], dit="", duree=4, page="", modele="", loin=45, pose=None, sur="", montre=[], cache=[], ouvre=[], son="", auto=False, garder=False, delai=0, prend=False, pose_la=None, tourne=[], entrouvre=0, vers=None, cap=0)

LETTRE = """Ma fille,

Si tu lis ceci, je ne suis plus là pour garder le seuil.
Retiens trois choses et tu repartiras vivante.
Ne laisse jamais mourir le feu dans la vieille maison.
Ne regarde pas dans le miroir que j'ai couvert.
Et si on frappe à la vieille porte, n'ouvre pas à la voix.
Les voix, elle sait les prendre. Demande les bracelets, comme dans le conte.
Colle ton oreille au bois et écoute.
Ceux qui sont des nôtres les font tinter. Elle, elle n'en a jamais eu.

Nna Tassadit"""

HACHETTE, HUILE, FEU, MANIVELLE, FUSIBLE, GAZ = ("objet:" + x for x in ("La hachette", "Un peu d'huile d'olive", "Les allumettes", "La manivelle du puits", "Le fusible de la cuisine", "La bouteille de gaz pleine"))
LAMPES = ["objet:La lampe " + x for x in ("de l'étable", "du moulin", "de l'escalier", "de l'ossuaire")]; HUILE_NEUVE, VIS, CORDE, ENTIER = ("objet:" + x for x in ("L'huile neuve du moulin", "La vis du pressoir", "Une corde", "Le bracelet entier"))
BOIS, PIERRES, SECOURS = "objet:Des bûches d'olivier", "objet:Quelques pierres", "objet:Les clés de secours"
CLE_MOULIN, CAHIER, BRACELET = "objet:La clé du moulin", "objet:Le cahier de Nna Tassadit", "objet:La moitié d'un bracelet"

# prend=True: the part leaves the room and goes into the bag
# pose_la=(place, part, (x, y, z), turn): a copy of a part, hidden until the step is done
# entrouvre: how far what the step unlocks swings by itself, 0 (stays shut) to 1
# tourne=[(part, degrees)]: hands of a clock, clockwise for who looks at it
# vers=(place, (x, y, z), turn): the player walks there, through a black screen; cap: where the eyes point on arrival, degrees around z in Blender axes (0 = +x)
# PROPOSITION: words or links that docs/LIEUX.md leaves open, to be confirmed by Mehdi
ETAPES = dict(
    objets=[
        dict(nom="lettre", piece="lettre", texte="Lire la lettre", prend=True, donne=["objet:La lettre de Nna Tassadit"], page=LETTRE, son="papier", loin=34),
        dict(nom="cle", piece="cle", texte="Prendre la clé", prend=True, donne=["objet:La clé de la vieille maison"], son="cle", page="La clé de la vieille maison.\nElle ne la quittait jamais.", loin=26),
        dict(nom="bracelets", piece="bracelet_1", texte="Prendre les bracelets", portee=220, prend=True, apres=["porte_ouverte"], cache=["piece:bracelet_2"], donne=["objet:Les bracelets de Nna Tassadit"], son="bracelets", dit="Ses bracelets. Alors qui les faisait tinter ?"),
    ],
    couloir=[
        dict(nom="bracelet_entier", ou=(0, .4, 1.2), auto=True, exige=[BRACELET, "objet:L'autre moitié du bracelet"], perd=[BRACELET, "objet:L'autre moitié du bracelet"], donne=[ENTIER], son="bracelets", dit="Les deux moitiés n'en font plus qu'une."),       # PROPOSITION
    ],
    cuisine=[
        dict(nom="cuisine_ouverte", piece="porte_cuisine", auto=True, apres=["apparition"], delai=1, ouvre=["piece:porte_cuisine"], entrouvre=.18, son="serrure", dit="Ça vient de la cuisine."),
        dict(nom="allumettes", piece="allumettes", texte="Prendre les allumettes", prend=True, donne=[FEU], son="papier", dit="Il en reste quatre."),
        dict(nom="huile", piece="bidon_huile", texte="Prendre un peu d'huile", donne=[HUILE], dit="De l'huile d'olive. Le bidon est presque vide."),
        dict(nom="calendrier", piece="calendrier", texte="Regarder le calendrier", garder=True, loin=50, son="papier", page="Moulin du village, novembre 1989. « Nous pressons vos olives jour et nuit. »\nLes jours sont barrés jusqu'au 17. Le mardi 21 est entouré."),
        dict(nom="fusible_pose", ou=(1.33, .54, 1.61), texte="Remettre le fusible", exige=[FUSIBLE], perd=[FUSIBLE], manque="Le fusible de la cuisine a été retiré.", son="serrure", pose_la=("cour", "fusible_cuisine", (1.31, .54, 1.61), 0)),
        dict(nom="courant", piece="disjoncteur", texte="Relever le disjoncteur", exige=["fusible_pose"], manque="Rien. Il manque un fusible au tableau.", son="serrure", montre=["courant"], dit="Le courant est revenu."),
        dict(nom="gaz", piece="bouteille_gaz", texte="Changer la bouteille de gaz", exige=[GAZ], perd=[GAZ], manque="Vide. Il doit y en avoir une autre, dehors.", son="serrure", dit="Ça sent le gaz. Donc elle est pleine."),
        dict(nom="buee", piece="bouilloire", texte="Faire chauffer de l'eau", exige=["eau", "gaz", FEU], manque="Il faut de l'eau, du gaz et une flamme.", son="bouilloire_chauffe", delai=1, montre=["piece:buee_cuisine_g", "piece:buee_cuisine_d"], dit="La vitre se couvre de buée. Quelqu'un avait écrit dessus, au doigt :\n« Regarde derrière le drap. »", duree=8),     # PROPOSITION
    ],
    cour=[
        dict(nom="manivelle", piece="manivelle_puits", texte="Prendre la manivelle", prend=True, donne=[MANIVELLE], son="cle", dit="Une manivelle. Celle du puits."),
        dict(nom="hachette", piece="hachette", texte="Prendre la hachette", prend=True, donne=[HACHETTE], son="impact", dit="Elle tient bien en main."),
        dict(nom="treuil", piece="treuil_puits", texte="Remonter le seau", exige=[MANIVELLE], perd=[MANIVELLE], manque="Il manque la manivelle.", son="corde_puits_boucle", pose_la=("cour", "manivelle_puits", (3.748, 8.30, 1.36), 0)),
        dict(nom="seau", piece="seau_puits", auto=True, apres=["treuil"], delai=4, montre=["piece:" + x for x in ("seau_puits", "seau_puits_eau", "boite_fusible", "boite_fusible_couvercle", "fusible_cuisine")], dit="Quelque chose flotte dans le seau."),
        dict(nom="boite_ouverte", piece="boite_fusible", texte="Ouvrir la boîte", apres=["seau"], cache=["piece:boite_fusible_couvercle"], son="cle"),
        dict(nom="fusible", piece="fusible_cuisine", texte="Prendre le fusible", prend=True, apres=["boite_ouverte"], donne=[FUSIBLE], son="cle", dit="Un fusible en porcelaine. Pourquoi le cacher au fond du puits ?"),
        dict(nom="pompe_huilee", piece="axe_pompe", texte="Dégripper la pompe", exige=[HUILE], perd=[HUILE], manque="L'axe est grippé. Il faudrait de l'huile.", son="pompe_grippee_2", dit="Il tourne."),
        dict(nom="pompe_amorcee", piece="axe_pompe", texte="Verser le seau dans la pompe", apres=["pompe_huilee", "seau"], cache=["piece:seau_puits_eau"], son="pompe_2", dit="La pompe est amorcée."),
        dict(nom="eau", piece="axe_pompe", auto=True, apres=["pompe_amorcee", "courant"], delai=2, dit="La pompe tourne. L'eau revient. On n'entend plus rien d'autre.", duree=5),
        dict(nom="gaz_plein", piece="bouteille_gaz_pleine", texte="Prendre la bouteille de gaz", prend=True, donne=[GAZ], son="impact", dit="Lourde. Livrée, et jamais rentrée."),
        dict(nom="bois", ou=(6.69, 5.92, 0.56), texte="Prendre quelques bûches", donne=[BOIS], son="impact", dit="De l'olivier. Il brûlera longtemps."),
        dict(nom="collier", piece="collier_chien", texte="Regarder le collier", garder=True, loin=30, page="Un collier de fer, encore bouclé.\nLa bête n'a pas été détachée."),
        dict(nom="chaine", piece="cadenas_portail", texte="Casser la chaîne du portail", exige=[HACHETTE], manque="Un cadenas neuf. Quelqu'un a fermé la grille depuis peu.", cache=["piece:cadenas_portail", "piece:chaine_portail"], montre=["piece:chaine_portail_cassee", "piece:cadenas_tombe"], ouvre=["piece:portail_g", "piece:portail_d"], entrouvre=.15, son="frappe_forte", dit="Le bruit a dû s'entendre jusqu'en bas."),        # PROPOSITION: nothing else opened the way to the mill
        dict(nom="vers_le_moulin", ou=(8.3, 9.4, 1.1), texte="Descendre au moulin", apres=["chaine"], exige=[CLE_MOULIN], manque="Le sentier descend au moulin. La porte est fermée, il faudrait la clé.", garder=True, vers=("moulin", (1.8, -4.6, .95), 90)),
    ],
    chambre=[
        dict(nom="planche_haut", piece="planche_clouee_h", texte="Arracher la planche", portee=150, exige=[HACHETTE], manque="Clouée de ce côté. On n'a pas voulu empêcher d'entrer.", cache=["piece:planche_clouee_h"], son="planche_arrachee_1"),
        dict(nom="planche_bas", piece="planche_clouee_b", texte="Arracher la planche", portee=150, exige=[HACHETTE], manque="On a voulu empêcher de sortir.", cache=["piece:planche_clouee_b"], son="planche_arrachee_3"),
        dict(nom="chambre_ouverte", piece="porte_chambre", auto=True, apres=["planche_haut", "planche_bas"], ouvre=["piece:porte_chambre"], entrouvre=.25),
        dict(nom="drap", piece="drap_glace", texte="Tirer le drap", cache=["piece:drap_glace"], montre=["piece:drap_tombe"], son="etoffe_1", dit="Dans la glace, la chambre n'est pas tout à fait la même."),
        dict(nom="reveil", piece="reveil", texte="Mettre le réveil à l'heure du miroir", apres=["drap"], son="maison_craque_1", portee=140, tourne=[("reveil_aiguille_heures", 235.5), ("reveil_aiguille_minutes", -54)], dit="Onze heures six. L'heure de l'horloge du salon."),
        dict(nom="peigne", piece="peigne", texte="Poser le peigne sur la table de nuit", apres=["drap"], cache=["piece:peigne"], son="maison_craque_2", pose_la=("chambre", "peigne", (-5.02, 9.28, .635), 40)),
        dict(nom="pantoufles", piece="pantoufle_g", texte="Tourner les pantoufles vers le lit", apres=["drap"], cache=["piece:pantoufle_g", "piece:pantoufle_d"], son="maison_craque_3", pose_la=("chambre", "pantoufle_g", (-4.22, 9.47, .03), 180)),
        dict(nom="armoire", piece="armoire_porte_c", auto=True, apres=["reveil", "peigne", "pantoufles"], delai=1.5, ouvre=["piece:armoire_porte_c", "piece:armoire_porte_d", "piece:armoire_porte_g", "piece:armoire_double_fond"], entrouvre=.92, son="maison_craque_6", dit="L'armoire s'est ouverte."),
        dict(nom="cahier", piece="cahier_nna", texte="Prendre le cahier", apres=["armoire"], prend=True, donne=[CAHIER], modele="/Game/Chambre/Mesh/cahier_ouvert", son="papier", loin=40,
             page="Elle ne savait pas écrire. Elle dessinait.\nSur une page, quelqu'un se tient derrière un métier à tisser.\nSur l'autre, une meule, et une flèche barrée."),
        dict(nom="cle_moulin", piece="cle_moulin", texte="Tendre la main vers le clou vide", apres=["cahier"], donne=[CLE_MOULIN], modele="/Game/Chambre/Mesh/cle_moulin", son="cle", loin=26, page="La clé du moulin.\nElle n'était que dans la glace."),
        dict(nom="photo_datee", piece="photo_datee", texte="Regarder la photo", garder=True, loin=26, son="papier", page="Deux femmes voilées.\nAu dos, au crayon : 21 nov. 1959."),
        dict(nom="ordonnance", piece="ordonnance", texte="Lire l'ordonnance", garder=True, loin=30, son="papier", page="Dispensaire du village, 12 novembre 1989.\n« Ne plus dormir seule. Ne plus veiller la nuit. »"),
    ],
    salle_eau=[
        dict(nom="bonde", piece="bouchon_bain", texte="Tirer la chaînette", exige=["eau"], manque="La baignoire est pleine d'une eau noire. Je n'y mets pas la main.", cache=["piece:eau_baignoire", "piece:bouchon_bain"], montre=["piece:eau_baignoire_basse"], son="goutte_2", dit="L'eau descend, puis s'arrête. Quelque chose bouche l'écoulement."),     # PROPOSITION: refuses while the water is cut
        dict(nom="cheveux", ou=(5.69, 1.94, .15), texte="Tirer sur les cheveux", apres=["bonde"], cache=["piece:cheveux_bonde"], montre=["piece:bracelet_cheveux"], son="etoffe_2", dit="Il en vient, et il en vient encore. Quelque chose est noué au bout."),
        dict(nom="bracelet_noye", piece="bracelet_cheveux", texte="Dénouer les cheveux", apres=["cheveux"], prend=True, donne=[BRACELET], son="cle", loin=24, page="La moitié d'un bracelet.\nIl a été brisé, pas ouvert."),     # PROPOSITION: decision 8
        dict(nom="chauffe_bain", ou=(5.00, 1.99, 0.25), texte="Allumer le chauffe-bain", exige=["eau", BOIS, FEU], perd=[BOIS], manque="Il faudrait de l'eau, du bois et une flamme.", son="maison_craque_1", dit="Il ronfle. L'eau va être brûlante."),
        dict(nom="buee_miroir", ou=(5.9, 2.6, 1.5), auto=True, apres=["chauffe_bain", "journal"], delai=4, montre=["piece:buee_miroir_eau"], son="souffle_1", dit="Un doigt avait déjà dessiné sur la glace. Une baignoire, ce qui en sort, un bracelet coupé en deux.", duree=6),
        dict(nom="journal", piece="journal_miroir", texte="Arracher le journal", cache=["piece:journal_miroir"], son="papier", dit="Le miroir est dessous."),
    ],
    axxam=[
        dict(nom="lampe", piece="lampe_huile_2", texte="Prendre la lampe à huile", prend=True, donne=[LAMPES[0]], son="cle", dit="Éteinte, et vide."),
        dict(nom="paille", piece="trappe", texte="Écarter la paille", apres=["feu_ranime"], cache=["piece:paille_etable"], montre=["piece:paille_ecartee"], ouvre=["piece:trappe"], son="etoffe_3", dit="Une trappe."),
        # the opening is 60 cm wide and the stairs begin 1.10 m lower: one can fall in, not climb out. He is set down on the sixth step, clear of the leaf that is still opening
        dict(nom="descendre", ou=(-3.45, 16.72, -.56), texte="Descendre", portee=150, apres=["paille"], garder=True, ouvre=["piece:trappe"], entrouvre=1.0, vers=("sous_sol", (-3.35, 18.75, -1.95), 90), son="maison_craque_3", dit="C'est bas. Il faut se baisser. [C]"),
    ],
    sous_sol=[
        # also for who came in by the spring and finds the trap shut above him
        dict(nom="hisser", ou=(-3.45, 18.0, -1.25), texte="Se hisser dans l'étable", garder=True, donne=["paille"], ouvre=["piece:trappe"], entrouvre=1.0, cache=["piece:paille_etable"], montre=["piece:paille_ecartee"], vers=("axxam", (-3.45, 16.2, .23), -90), son="etoffe_4"),
        dict(nom="lampe_escalier", piece="lampe_escalier", texte="Prendre la lampe", prend=True, donne=[LAMPES[2]], son="cle", dit="Elle est encore tiède."),
        dict(nom="lampe_ossuaire", piece="lampe_ossuaire", texte="Prendre la lampe", prend=True, donne=[LAMPES[3]], son="cle", dit="Pardon."),
        dict(nom="pierres", piece="pierre_jeter_1", texte="Ramasser les pierres", prend=True, cache=["piece:pierre_jeter_%d" % i for i in (2, 3, 4)], donne=[PIERRES], son="pas_terre_2", dit="Des galets de rivière. Quelqu'un les a montés jusqu'ici."),
        dict(nom="corde_alfa", piece="corde_alfa", texte="Prendre la corde", prend=True, donne=[CORDE], son="etoffe_2", dit="De l'alfa. Elle tient encore."),
        dict(nom="silo_grain", ou=(-4.35, 25.05, -4.2), texte="Écouter le silo", exige=[PIERRES], manque="Un trou noir. Il faudrait y jeter quelque chose, et écouter.", garder=True, son="pas_terre_1", page="Un caillou, lâché par la fente.\nUn bruit sourd, tout de suite. Du grain.", loin=60),
        dict(nom="silo_eau", ou=(-1.59, 23.1, -4.2), texte="Écouter le silo", exige=[PIERRES], manque="Un trou noir. Il faudrait y jeter quelque chose, et écouter.", garder=True, son="goutte_3", page="Un caillou, lâché par la fente.\nUne éclaboussure. Il y a de l'eau, tout au fond.", loin=60),
        dict(nom="silo_creve", ou=(-2.2, 25.5, -4.2), texte="Écouter le silo", exige=[PIERRES], manque="Un trou noir. Il faudrait y jeter quelque chose, et écouter.", garder=True, son="os_craque_6", page="Un caillou, lâché dans le trou.\nRien. Puis un écho, très loin.\nEt quelque chose qui se retourne dans son sommeil.", loin=60),
        dict(nom="corde", ou=(-2.2, 24.6, -3.9), texte="Nouer la corde", exige=[CORDE], perd=[CORDE], manque="Trop haut pour remonter par là, sans corde.", montre=["piece:corde_silo"], son="etoffe_4", dit="De quoi remonter vite."),
        dict(nom="remonter", ou=(-2.2, 25.4, -8.9), texte="Remonter par la corde", apres=["corde"], garder=True, vers=("sous_sol", (-2.6, 22.4, -3.5), -90), son="corde_puits_boucle"),
        dict(nom="chaussure", piece="chaussure_enfant", texte="Regarder la chaussure", garder=True, loin=30, page="Une seule. Pied droit.\nElle est neuve."),
    ],
    moulin=[
        dict(nom="vis", ou=(6.72, 2.9, 1.5), texte="Décrocher la vis", apres=["vis_basse"], donne=[VIS], cache=["piece:vis_moulin", "corde_vis"], son="impact", dit="Lourde comme un enfant."),
        dict(nom="vis_posee", ou=(8.3, 2.9, 1.55), texte="Remettre la vis du pressoir", exige=[VIS], perd=[VIS], manque="Il manque la vis.", son="pressoir_vis_1", montre=["presse:vis"]),
        dict(nom="lampe_moulin", piece="lampe_moulin", texte="Prendre la lampe", prend=True, donne=[LAMPES[1]], son="cle", dit="Une mèche neuve. Quelqu'un l'a préparée."),
        dict(nom="huile_neuve", ou=(7.45, 2.9, .5), texte="Remplir d'huile neuve", apres=["presse"], donne=[HUILE_NEUVE], son="goutte_2", dit="De quoi tenir quatre lampes jusqu'au matin."),
        dict(nom="scourtin", piece="scourtin_cheveux", texte="Défaire la pile", apres=["presse"], garder=True, cache=["piece:scourtins_haut"], son="etoffe_1", loin=60, page="Celui-ci n'est pas en alfa.\nIl est tressé en cheveux.\nDes cheveux de plusieurs femmes."),
        dict(nom="corde_moulin", piece="corde_moulin", texte="Prendre la corde", prend=True, donne=[CORDE], son="etoffe_2", dit="Huit mètres de bonne corde."),
        dict(nom="mulet", piece="mulet_licol", ou=(3.2, -1.0, 1.1), texte="Regarder le licol", garder=True, dit="On l'a laissé mourir attaché. L'eau était à une encolure de trop."),
        dict(nom="miroir_settut", piece="miroir_settut", texte="Regarder l'éclat de miroir", garder=True, loin=26, page="Il est tourné vers la porte.\nElle voit entrer sans bouger de son lit."),
        dict(nom="vers_maison_m", ou=(1.8, -5.6, 1.1), texte="Remonter à la maison", garder=True, vers=("cour", (6.6, 9.4, 1.0), 180)),
        dict(nom="vers_source", ou=(5.6, -5.6, 1.1), texte="Descendre à la source", garder=True, exige=["huile_neuve"], manque="Le sentier de la source. Sans huile pour les lampes, je n'y verrais rien.", vers=("source", (-2.9, -5.6, .95), 58)),
    ],
    source=[
        dict(nom="voile", piece="voile_source", texte="Prendre le voile", prend=True, donne=["objet:Le voile de la mariée"], son="etoffe_3", loin=60, page="Un voile de mariée, trempé.\nUne main au henné y est imprimée.\nIl en manque une bande."),
        dict(nom="feves", piece="pot_feves", texte="Regarder le petit pot", garder=True, loin=28, page="Un petit pot plein de fèves.\nOn le dépose ici avant ses noces."),
        dict(nom="bague", piece="bague_source", texte="Prendre la bague", prend=True, apres=["bassin_3"], donne=["objet:Une bague d'argent"], son="cle", loin=16, page="Une bague d'argent, un corail.\nElle était au fond, sous les cruches."),
        dict(nom="autre_moitie", piece="bracelet_moitie", texte="Plonger la main", apres=["source_ouverte"], prend=True, donne=["objet:L'autre moitié du bracelet"], son="goutte_4", loin=24, page="L'autre moitié.\nLes deux bords se répondent."),
        dict(nom="passage", ou=(0, 4.6, .9), texte="Se glisser dans la roche", apres=["source_ouverte"], garder=True, portee=200, vers=("sous_sol", (-3.2, 28.3, -9.2), -90), dit="L'eau continue dans la roche."),
        dict(nom="vers_moulin", ou=(-2.9, -5.9, 1.1), texte="Remonter au moulin", garder=True, vers=("moulin", (5.6, -4.6, .95), 90)),
    ],
    facade=[
        dict(nom="pot", piece="pot_fleurs_1", texte="Soulever le pot", cache=["piece:pot_fleurs_1"], son="impact", pose_la=("facade", "pot_fleurs_1", (-1.42, -.50, -.1803), 25), dit="La terre est nue, dessous. On l'a souvent soulevé."),
        dict(nom="cle_secours", piece="cle_secours", texte="Prendre les clés", apres=["pot"], prend=True, donne=[SECOURS], son="cle", loin=26, page="Deux clés sur le même fil de fer.\nLa porte, et la boîte aux lettres."),
        dict(nom="facture", piece="lettre_boite_1", texte="Lire la facture", exige=[SECOURS], manque="La boîte aux lettres est fermée à clé.", garder=True, loin=32, son="papier", page="Électricité et gaz. Dernier rappel.\nLe courant sera coupé le 30 novembre 1989 si la facture n'est pas payée."),
        dict(nom="carte_postale", piece="lettre_boite_3", texte="Lire la carte postale", exige=[SECOURS], manque="La boîte aux lettres est fermée à clé.", garder=True, loin=28, son="papier", page="« Ici tout va bien. Le travail est dur mais je pense à la maison.\nFerme bien la porte le soir et ne réponds à personne. Je rentre pour les olives. »"),
    ],
)
# doors locked and parts out of sight when the game starts
VERROUS = dict(cuisine=["porte_cuisine"], cour=["portail_g", "portail_d"], chambre=["porte_chambre", "armoire_porte_c", "armoire_porte_d", "armoire_porte_g", "armoire_double_fond"], axxam=["trappe"])
ABSENTS = dict(sous_sol=["corde_silo"], moulin=["huile_moulin", "jus_moulin"], source=["filet_bec_1", "filet_bec_2", "filet_pilier", "filet_abreuvoir"], cour=["seau_puits", "seau_puits_eau", "boite_fusible", "boite_fusible_couvercle", "fusible_cuisine"])
# known things that the story gives, not a step (BP_Couloir)
RECIT = {"porte_ouverte", "apparition", "feu_ranime", "vis_basse", "presse", "source_ouverte"} | {"bassin_%d" % i for i in range(1, 6)}
# parts moved by a mechanism of build_mecanismes.py: plain movable meshes, no BP_Libre nor BP_Ouvrant, nothing to bump into
PILOTES = dict(moulin=["moulin_axe", "moulin_meule", "vis_moulin", "mouton_pressoir"])
# where the places that have their own frame stand in the world (metres, Blender axes), far enough not to be seen from the house
LOIN = dict(moulin=(400, 0, 0), source=(-400, 0, 0), foret=(0, 500, 0), ecole=(0, -500, 0))


# where one hides (metres, Blender axes; angles around z, 0 = +x). oeil: where the eyes go; devant, vers: where Teryel starts the scene and where she heads; face: the point her hands reach, from which her places are pushed back when she is made taller (build_teryel.S); risque: seconds of the scene when one must not breathe nor light the lamp
CACHETTES = dict(
    cachettes=[dict(nom="placard", ou=(.36, 7.855, 1.2), oeil=(.70, 7.855, 1.5), regard=180, sortie=(-.05, 7.855, 0), devant=(-.125, 9.35, 0), vers=(-.125, 0, 0), ouvre_devant=(-.18, 7.855, 0), face=(.495, 7.855, 0), passe="passe_cachette", ouvre="ouvre_armoire", risque=(6.6, 9.4), duree=13)],
    chambre=[dict(nom="lit", ou=(-4.2, 9.2, .45), oeil=(-4.18, 8.46, .13), regard=90, sortie=(-4.2, 9.75, 0), devant=(-4.22, 9.72, 0), vers=(-4.22, 0, 0), ouvre_devant=(-4.22, 9.72, 0), face=(-4.22, 9.17, 0), passe="sous_lit", ouvre="sous_lit", risque=(2.8, 7.2), duree=9)],
)
# when she walks the house. PROPOSITION: moments, routes and lengths. zone: she never leaves this box, so what lies outside is a refuge (the kitchen and the yard, always); declenche, rayon: where the player must be for it to start
HANTISES = dict(
    # she comes out of the old house, bent under its lintel: from beside the door, where the corridor does not see her stand up
    couloir=[dict(nom="hantise_couloir", apres=["courant", HACHETTE], sauf=["chambre_ouverte"], depart=(1.3, 12.6, -.15), rondes=[(0, 8.9, 0), (0, 6.4, 0), (0, 3.6, 0), (0, 5.6, 0)], zone=((-6.4, 0, -.5), (1.6, 13.5, 3)), declenche=(0, 5.6, 0), rayon=3.0, duree=70),
             dict(nom="hantise_retour", apres=["cle_moulin"], depart=(0, 1.2, 0), rondes=[(0, 4.0, 0), (0, 7.0, 0), (0, 9.4, 0), (-2.2, 9.45, 0), (0, 9.4, 0)], zone=((-6.4, 0, -.5), (.95, 11, 3)), declenche=(-3.5, 9.6, 0), rayon=3.2, duree=60)],
    # the shoe wakes her: the rope of the broken silo is the quick way out, the stairs the slow one
    sous_sol=[dict(nom="hantise_nid", apres=["chaussure"], depart=(-3.4, 27.2, -10.2), rondes=[(-2.4, 26.2, -10.18), (-.6, 24.5, -10.29), (-.5, 27.5, -10.19), (-3.2, 27.0, -10.18)], zone=((-6.5, 21.7, -10.8), (4.2, 30.6, -6.4)), declenche=(.3, 26.3, -10.1), rayon=4.5, duree=45)],
)


# page objects held up to the eyes: (side that faces the player, side that points up), Blender axes. Read from the texture of each page; None: as it lies in the room
FACES = dict(lettre=((0, 0, 1), (0, 1, 0)), cle=((0, -.35, 1), (0, 1, 0)), calendrier=((1, 0, 0), (0, 0, 1)), collier_chien=((0, -.7, 1), (0, 1, 0)), cahier_ouvert=((0, 0, 1), (-.1, 1, 0)), cle_moulin=((.3, -1, 0), (0, 0, 1)), photo_datee=((-.05, -1, -.2), (0, -.2, 1)),
             ordonnance=((0, 0, 1), (-.22, -.98, 0)), bracelet_moitie=((0, -.6, 1), (0, 1, 0)), chaussure_enfant=((.3, -1, .6), (0, 0, 1)), scourtin_cheveux=((0, -.25, 1), (0, 1, 0)), voile_source=((0, -.6, 1), (0, 1, 0)), pot_feves=((0, -1, .8), (0, 0, 1)),
             lettre_boite_1=((0, -1, 0), (0, 0, 1)), lettre_boite_3=((0, -1, 0), (0, 0, 1)), miroir_settut=((1, 0, 0), (0, 0, 1)), bague_source=((0, -1, .4), (0, 0, 1)))


def tenu(face, haut):
    """(face, up) -> roll, pitch, yaw in Unreal, for an object seen by a camera that looks along +x."""
    dot = lambda a, b: sum(x * y for x, y in zip(a, b)); unit = lambda a: [x / math.sqrt(dot(a, a)) for x in a]; cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    f = unit((face[0], -face[1], face[2])); h = (haut[0], -haut[1], haut[2]); h = unit([a - dot(h, f) * b for a, b in zip(h, f)]); r = cross(h, f)          # f goes to -x, h to +z, r to +y or -y whichever keeps the hand
    image = lambda v: (-dot(v, f), -dot(v, r), dot(v, h)); X, Y, Z = (image(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    pitch, yaw = math.atan2(X[2], math.hypot(X[0], X[1])), math.atan2(X[1], X[0]); s = (-math.sin(yaw), math.cos(yaw), 0)
    return tuple(round(math.degrees(a), 2) for a in (math.atan2(dot(Z, s), dot(Y, s)), pitch, yaw))


def piece(lieu, n):
    return pieces(lieu)[n]


def pieces(lieu):
    p = os.path.join(ROOT, "game/assets/models", lieu, "pieces.json"); return json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}


def monde(lieu, p):
    """A point of a place -> metres in the world of the game, Blender axes."""
    return tuple(a + b for a, b in zip(p, LOIN.get(lieu, (0, 0, 0))))


def etapes(lieu):
    P, out = pieces(lieu), []
    for e in ETAPES.get(lieu, ()):
        assert not set(e) - set(DEFAUTS) - {"nom", "piece", "ou"}, "%s: unknown field %s" % (e["nom"], set(e) - set(DEFAUTS))
        d = dict(DEFAUTS, **e); n = e.get("piece")
        if n:
            assert n in P, "%s: no part %s in %s" % (e["nom"], n, lieu)
            d["ou"] = e.get("ou", P[n]["origine"]); d["sur"] = P[n]["objet"]
            if d["prend"]:
                d["cache"] = d["cache"] + ["piece:" + n]
            if d["page"] and not d["modele"]:
                d["modele"] = "/Game/%s/Mesh/%s" % (DOSSIERS[lieu], n)
        d["pose"] = d["pose"] or (tenu(*FACES[d["modele"].split("/")[-1]]) if d["modele"].split("/")[-1] in FACES else (0, 0, 0))
        if d["pose_la"] or d["tourne"]:
            d["montre"] = d["montre"] + ["pose:" + e["nom"]]
        d["cache"] = d["cache"] + ["piece:" + p for p, _ in d["tourne"]]
        d["page"], d["dit"] = d["page"].replace("\n", "|"), d["dit"].replace("\n", "|"); out.append(d)
    return out


def pris(lieu):
    """Parts that go into the bag or follow a mechanism: build_maison must not make them physical objects."""
    return {e["piece"] for e in ETAPES.get(lieu, ()) if e.get("prend")} | set(PILOTES.get(lieu, ()))


def verifier():
    noms, connus, tags = [], set(RECIT), set()
    for l in ETAPES:
        tags |= {"piece:" + n for n in pieces(l)}
        for e in etapes(l):
            noms.append(e["nom"]); connus |= {e["nom"], *e["donne"]}
    faux = ["%s asks for %s, never given" % (e["nom"], f) for l in ETAPES for e in etapes(l) for f in e["apres"] + e["exige"] + e["perd"] if f not in connus]
    faux += ["%s: no part %s" % (e["nom"], t) for l in ETAPES for e in etapes(l) for t in e["montre"] + e["cache"] + e["ouvre"] if t.startswith("piece:") and t not in tags]
    faux += ["%s: no part %s" % (l, n) for D in (VERROUS, ABSENTS) for l in D for n in D[l] if n not in pieces(l)]
    faux += ["%s: no copy of %s" % (e["nom"], e["pose_la"][1]) for l in ETAPES for e in etapes(l) if e["pose_la"] and e["pose_la"][1] not in pieces(e["pose_la"][0])]
    faux += ["%s opens %s, which was not locked" % (e["nom"], t) for l in ETAPES for e in etapes(l) for t in e["ouvre"] if not any(t[6:] in v for v in VERROUS.values())]
    for e in (e for l in ETAPES for e in etapes(l)):                           # a sound that is missing would only be silence
        if e["son"] and not any(os.path.exists(os.path.join(ROOT, "game/assets/audio", d, e["son"] + ".ogg")) for d in ("", "maison", "chasse", "teryel", "moulin", "source", "foret", "ecole")):
            faux.append("%s: no sound %s" % (e["nom"], e["son"]))
    faux += ["%s is there twice" % n for n in set(noms) if noms.count(n) > 1]
    for l, h in ((l, h) for l in HANTISES for h in HANTISES[l]):
        faux += ["%s waits for %s, never given" % (h["nom"], f) for f in h["apres"] + h.get("sauf", []) if f not in connus]
        faux += ["%s: %s is outside its zone" % (h["nom"], q) for q in h["rondes"] + [h["depart"]] if not all(a <= x <= b for a, x, b in zip(h["zone"][0], q, h["zone"][1]))]
    return noms, faux


if __name__ == "__main__":
    noms, faux = verifier(); print(len(noms), "steps"); print("\n".join(faux) or "no mistake")
