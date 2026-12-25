"""What the player reads under a part: "Prendre le bol", "Ouvrir l'armoire". One line per word of the part's name in pieces.json; the longest beginning wins.

python unreal/scripts/noms_objets.py       lists the parts of maison.json without a name
"""
import json, os, re

# loose objects (BP_Libre): the name with its article, after "Prendre", "Pousser" or "Toucher"
LIBRES = {k.strip(): v.strip() for k, v in (x.split("=") for x in """
ampoule = l'ampoule
banquette = le coussin
bougie = la bougie
cadre = le cadre
carreau = le carreau
chaise = la chaise
plateau = le plateau
table_basse = la table basse
television_antenne = l'antenne
theiere = la théière
vase = le vase
verre = le verre
verre_eau_niveau = l'eau
ail = la tresse d'ail
akufi_1_bonde = la bonde de l'akufi
akufi_2_bonde = la bonde de l'akufi
akufi_3_bonde = la bonde de l'akufi
akufi_4_bonde = la bonde de l'akufi
akufi = le couvercle de l'akufi
bol = le bol
echelle = l'échelle
jarre = la jarre
lampe = la lampe à huile
lampe_petrole = la lampe à pétrole
lampe_petrole_verre = le verre de la lampe
marmite = la marmite
marmite_couvercle = le couvercle
peigne_tisser = le peigne à tisser
pelote = la pelote de laine
piments = les piments
plat = le plat
sac_laine = le sac de laine
toison = la toison
allumettes = les allumettes
assiette = l'assiette
balai = le balai
bassine = la bassine
bidon_bleu = le bidon
bidon_gris = le bidon
bidon_huile = le bidon d'huile
bidon_huile_bouchon = le bouchon
bocal_olives = le bocal d'olives
boite_cafe = la boîte de café
boite_sucre = la boîte de sucre
boite_the = la boîte de thé
boite_cafe_couvercle = le couvercle
boite_sucre_couvercle = le couvercle
boite_the_couvercle = le couvercle
boite_fusible = la boîte à fusible
boite_fusible_couvercle = le couvercle
boite_billets = la boîte en fer
boite_coraline = la boîte de médicaments
boite_serenol = la boîte de médicaments
bouilloire = la bouilloire
bouilloire_couvercle = le couvercle
bouteille_eau = la bouteille d'eau
bouteille_gaz = la bouteille de gaz
cafetiere = la cafetière
cageot = le cageot
calendrier = le calendrier
carafe = la carafe
casserole = la casserole
citrons = les citrons
cocotte = la cocotte
cocotte_couvercle = le couvercle
couscoussier = le couscoussier
couscoussier_couvercle = le couvercle
couteau_pain = le couteau à pain
cuillere = la cuillère
cuisiniere_grille = la grille
eclat_assiette = l'éclat d'assiette
ecumoire = l'écumoire
egouttoir = l'égouttoir
fourchette = la fourchette
fusible = le fusible
gobelet = le gobelet
louche = la louche
mesure = la mesure à grain
morceau_pain = le morceau de pain
mortier = le mortier
moulin_cafe = le moulin à café
neon_cuisine_tube = le tube au néon
pain = le pain
paquet_sel = le paquet de sel
pile_assiettes = les assiettes
pile_bols = les bols
pilon = le pilon
planche = la planche
poele = la poêle
pot_smen = le pot de smen
pot_fleurs = le pot de fleurs
pot_feves = le pot de fèves
radio_cuisine = la radio
rape = la râpe
refrigerateur_clayette = la clayette
sachet_levure = le sachet de levure
seau = le seau
serpilliere = la serpillière
soupiere = la soupière
soupiere_couvercle = le couvercle
tabouret = le tabouret
tamis = le tamis
tasse = la tasse
torchon = le torchon
auge = l'auge
billot = le billot
brosse_lavoir = la brosse
brosse_dents = la brosse à dents
brouette = la brouette
cadenas = le cadenas
chaine = la chaîne
collier_chien = le collier du chien
collier_corail = le collier de corail
collier_mulet = le collier du mulet
corde = la corde
drap = le drap
hachette = la hachette
houe = la houe
jerrycan = le jerrycan
manivelle = la manivelle
oeuf_nid = l'œuf
panier = le panier
panier_olives = le panier d'olives
parpaing = le parpaing
peigne_olives = le peigne à olives
peigne = le peigne
pelle = la pelle
pelle_four = la pelle à pain
perche = la perche
pierres_tole = les pierres
porte_four = la porte du four
robe = la robe
savon = le savon
savons = les savons
abat_jour = l'abat-jour
broc = le broc
burnous = le burnous
cahier = le cahier
canne = la canne
cintre = le cintre
coffret_bijoux = le coffret à bijoux
cuvette = la cuvette
descente_lit = la descente de lit
eau_fleur_oranger = l'eau de fleur d'oranger
eau_dentier = l'eau du verre
fibules = les fibules
foulard = le foulard
fouta = la fouta
henne = le henné
henne_coupelle = la coupelle de henné
lettres = les lettres
lettre = la lettre
lunettes = les lunettes
ordonnance = l'ordonnance
oreiller = l'oreiller
pantoufle = la pantoufle
parfum = le parfum
photo = la photo
pile_linge = le linge
pommeau = le pommeau du lit
reveil = le réveil
reveil_vitre = la vitre du réveil
traversin = le traversin
valise = la valise
valise_sangles = les sangles
bouchon_bain = le bouchon
caillebotis = le caillebotis
dentier = le dentier
dentifrice = le dentifrice
ghassoul = le ghassoul
hublot_ampoule = l'ampoule
hublot_verre = le hublot
ibrik = l'ibrik
ibrik_couvercle = le couvercle
javel = l'eau de Javel
journal = le journal
lessive = la lessive
poudre_riz = la poudre de riz
raclette = la raclette
sabot = le sabot de bain
tassa = la tassa
bache = la bâche
fut_eau = le fût
lampadaire_ampoule = l'ampoule
bracelet = le bracelet
cle = la clé
ballot = le ballot
chaussure = la chaussure
chaussures = les chaussures
couperet = le couperet
couvercle = le couvercle
crane = le crâne
lampe_escalier = la lampe
lampe_galerie = la lampe
lampe_ossuaire = la lampe
lampe_silos = la lampe
lampe_moulin = la lampe
pic = le pic
poterie = la poterie
balayette = la balayette
baluchon = le baluchon
bandeau = le bandeau du mulet
chaudron = le chaudron
entonnoir = l'entonnoir
miroir = le miroir
ouvrage = l'ouvrage
peau = la peau
scourtin = le scourtin
tesson = le tesson
tisonnier = le tisonnier
vis = la vis
bague = la bague
battoir = le battoir
cruche = la cruche
offrande = les œufs
savates = les savates
timbale = la timbale
voile = le voile
""".strip().split("\n"))}
# doors, drawers, buttons (BP_Ouvrant): a name after "Ouvrir" / "Fermer", or the two sentences
OUVRANTS = {k.strip(): v.strip() for k, v in (x.split("=") for x in """
buffet_porte = le buffet
buffet_tiroir = le tiroir
buffet_cuisine_porte = le buffet
buffet_cuisine_vitre = la vitrine
buffet_cuisine_tiroir = le tiroir
horloge_aiguille = Tourner l'aiguille
horloge_verre = la vitre de l'horloge
interrupteur = Actionner l'interrupteur
meuble_tele_porte = le meuble
television_bouton_canaux = Changer de chaîne
television_bouton = Tourner le bouton
television_marche = Appuyer sur le bouton
theiere_couvercle = la théière
volet = le volet
coffre_couvercle = le coffre
meule_tournante = Tourner la meule
trappe = la trappe
allumettes_tiroir = la boîte d'allumettes
battant = la fenêtre
bouilloire_anse = Relever l'anse / Rabattre l'anse
bouteille_gaz_robinet = Tourner le robinet
couverts_tiroir = le tiroir
cuisiniere_bouton = Tourner le bouton
cuisiniere_four = le four
cuisiniere_tiroir = le tiroir
disjoncteur = Actionner le disjoncteur
moulin_cafe_manivelle = Tourner la manivelle
moulin_cafe_tiroir = le tiroir
oeufs = le réfrigérateur
porte = la porte
porte_poulailler = le poulailler
radio_cuisine_antenne = Tirer l'antenne / Rentrer l'antenne
radio_cuisine_bouton = Tourner le bouton
radio_cuisine_poignee = Relever la poignée / Rabattre la poignée
refrigerateur_porte = le réfrigérateur
refrigerateur_volet = le compartiment à glace
rideau_paillasse = le rideau
rideau_bain = le rideau
robinet = le robinet
seau_evier_anse = Relever l'anse / Rabattre l'anse
seau_puits_anse = Relever l'anse / Rabattre l'anse
seau_bain_anse = Relever l'anse / Rabattre l'anse
table_cuisine_tiroir = le tiroir
verrou = Tirer le verrou / Pousser le verrou
axe_pompe = Pomper
bouchon_amorcage = le bouchon
brouette_roue = Tourner la roue
portail = le portail
tole_abri = Soulever la tôle / Rabattre la tôle
treuil_puits = Tourner le treuil
armoire_double_fond = le double fond
armoire_porte = l'armoire
armoire_tiroir = le tiroir
boite_billets_couvercle = la boîte
coffret_bijoux_couvercle = le coffret
commode_tiroir = le tiroir
glace_armoire = l'armoire
mercerie = le tiroir
persienne = la persienne
reveil_aiguille = Tourner l'aiguille
table_nuit_porte = la table de nuit
table_nuit_tiroir = le tiroir
valise_couvercle = la valise
chauffe_bain_porte = le chauffe-bain
griffures_porte = la porte
lame_fenestron = la lame
tirette_chasse = Tirer la chasse
boite_lettres_porte = la boîte aux lettres
placard_crochet = Lever le crochet / Remettre le crochet
placard_porte = le placard
couvercle_silo = le silo
moulin_axe = Tourner l'axe
moulin_meule = Tourner la meule
mouton_pressoir = Bouger le mouton
romaine = Bouger la romaine
""".strip().split("\n"))}


def nom(piece, table):
    w = piece.split("_")
    return next((table[k] for k in ("_".join(w[:i]) for i in range(len(w), 0, -1)) if k in table), "")


# held by a nail, a hook or a cord: does not fall until it is taken or shoved
TENUS = {"cadre_mur", "ail_1", "ecumoire", "louche", "poele", "rape", "torchon", "bouchon_bain", "planche_clouee_h", "planche_clouee_b"}
CLOUES = {"planche_clouee_h", "planche_clouee_b"}                              # only the hatchet takes them off (enigmes.py)
SOLIDAIRES = {"reveil_vitre", "verre_eau_niveau", "eau_dentier", "seau_puits_eau", "lampe_petrole_verre", "hublot_verre"}   # never taken alone
PORTEURS = {"eau_dentier": "verre_dentier", "henne_coupelle": None, "robe_maison_2": None, "pelle_four": None}


def porteur(piece, libres):
    """The loose object that carries this part: the one whose name begins its own (bouilloire_anse -> bouilloire)."""
    if piece in PORTEURS:
        return PORTEURS[piece] if PORTEURS[piece] in libres else None
    w = piece.split("_"); return next((n for n in ("_".join(w[:i]) for i in range(len(w) - 1, 0, -1)) if n in libres), None)


def textes(piece, genre):
    """The variables to give to the BP_Ouvrant or the BP_Libre of this part (its name without the place)."""
    n = nom(piece, OUVRANTS if genre == "ouvrant" else LIBRES)
    if genre != "ouvrant":
        return dict(Nom=n)
    if n and n[0].isupper():
        a, _, b = n.partition(" / "); return dict(Ouvre=a, Ferme=b or a)
    return dict(Ouvre=("Ouvrir " + n).strip(), Ferme=("Fermer " + n).strip())


if __name__ == "__main__":
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../build/unreal/maison.json"); P = json.load(open(f, encoding="utf8"))["pieces"]
    lost = sorted(k for k, p in P.items() if p["genre"] in ("ouvrant", "libre") and not nom(k.split("/")[1], OUVRANTS if p["genre"] == "ouvrant" else LIBRES)); print(len(lost), "without a name", lost)
