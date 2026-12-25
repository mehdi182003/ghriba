"""The hunt: when Teryel walks the house, what she hears, how she chases, where one hides.

build_traque.build()                 makes BP_Cachette and BP_Hantise in /Game/Joueur (after build_joueur and build_teryel)
build_traque.place(lieu, spawn)      called by build_enigmes.place(): the hiding places and the hunts of this place (enigmes.CACHETTES, enigmes.HANTISES)

BP_Teryel is the body (Montrer, Aller, Arreter, VoitJoueur, Attrape), BP_Hantise the head: one per hunt, asleep until its turn, never two at once (BP_Couloir.Traque).
She notices by degrees (Eveil): the lamp and the distance count. First she stops, growls and comes to look; then only she screams and runs.
She prowls from point to point, goes to what she hears (BP_Couloir.Bruit, BruitForce), runs when she sees the player, searches where she lost him, and leaves for good after a while.
She never leaves her zone: a room outside it is a refuge. A hiding place she passes in front of is opened if one moves the lamp, breathes, went in under her eyes, or has used it three times.
"""
import unreal
import build_joueur as bj, enigmes
from build_joueur import B, DIR, EAL, ROT, SIN, SND, V3, blueprint, events, func, ref, snd

JOUEUR, COULOIR = DIR + "/BP_Joueur.BP_Joueur_C", DIR + "/BP_Couloir.BP_Couloir_C"
SOUNDS = {n: n for n in ("reperee", "presence_boucle", "poursuite_boucle", "cachette_boucle", "disparait", "grogne_1", "grogne_2", "grogne_3", "rale_1", "rale_2", "rale_3", "rale_4", "cri_teryel_1", "cri_teryel_2", "cri_teryel_3")}
CALME, RODE, VA, CHERCHE, POURSUIT, FOUILLE, PART = range(7)                # Moment of a hunt

# her voice comes out of a body of 2.35 m: lower than recorded
play = lambda s, at, vol=1.0: '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :PitchMultiplier %s :AttenuationSettings "%s")' % (ref(snd(s)), at, vol, .82 if s.startswith(("cri_", "grogne", "rale")) else 1.0, ref(SND + "/ATT_Piece"))
knows = lambda n: '(Utilities|Array|ContainsItem :TargetArray (Couloir::GetConnait :self $Couloir) :ItemToFind %s)' % n
learn = lambda n: '(Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem %s)' % n
FIND = """
      (if (not (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir)))
        (@Joueur (Actor|GetActorOfClass :ActorClass "%s"))
        (@Couloir (Actor|GetActorOfClass :ActorClass "%s"))
""" % (JOUEUR, COULOIR)
who = lambda BJ, BC: [("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None)]
HE = "(Transformation|GetActorLocation :self $Joueur)"
SHE = "(Transformation|GetActorLocation :self $Elle)"


def cachette(BI, BJ, BC):
    """E: in. The eyes go to Oeil and can only look around Regard; the body waits there without weight. E again: out, at Sortie."""
    bp = blueprint("BP_Cachette", BI.generated_class(), who(BJ, BC) + [("Oeil", "Vector", None), ("Regard", "float", 0.0), ("Sortie", "Vector", None), ("Devant", "Vector", None), ("Vers", "Vector", None), ("Passe", "string", "passe_cachette"), ("Ouvre", "string", "ouvre_armoire"),
                                                                       ("Debut", "float", 6.5), ("Fin", "float", 9.6), ("Duree", "float", 13.0), ("OuvreDevant", "Vector", None), ("Fois", "int", 0), ("Dedans", "bool", False)])
    B.get_default_object(bp).set_editor_property("Texte", "Se cacher")
    events(bp, """
    (event EventTick (DeltaSeconds)
      %(find)s
      (elif $Dedans
        (@Actif false)
        (if (not (Joueur::GetCache :self $Joueur))
          (@Dedans false)
          %(noir)s
          (Transformation|SetActorLocation :self $Joueur :NewLocation $Sortie :bTeleport true)
          (Collision|SetActorEnableCollision :self $Joueur :bNewActorEnableCollision true)
          (Pawn|Components|CharacterMovement|SetMovementMode :self (Actor|GetComponentbyClass :self $Joueur :ComponentClass "/Script/Engine.CharacterMovementComponent") :NewMovementMode "MOVE_Walking"))
      (else
        (@Actif true)
        (if $Utilise
          (@Utilise false)
          (@Dedans true)
          %(noir)s
          (@Fois (+ $Fois 1))
          (Joueur::SetOeilCache :self $Joueur :OeilCache $Oeil)
          (Joueur::SetCapCache :self $Joueur :CapCache $Regard)
          (Joueur::SetYaw :self $Joueur :Yaw $Regard)
          (Joueur::SetPitch :self $Joueur :Pitch 0.0)
          (Joueur::SetSouffle :self $Joueur :Souffle 10.0)
          (Joueur::SetCache :self $Joueur :Cache true)
          (Pawn|Components|CharacterMovement|DisableMovement :self (Actor|GetComponentbyClass :self $Joueur :ComponentClass "/Script/Engine.CharacterMovementComponent"))
          (Collision|SetActorEnableCollision :self $Joueur :bNewActorEnableCollision false)
          (Transformation|SetActorLocation :self $Joueur :NewLocation $Oeil :bTeleport true)
          %(entre)s)))))""" % dict(find=FIND, entre=play("etoffe_2", "$Oeil", .6), noir="(Couloir::SetNoir :self $Couloir :Noir 1.0) (Couloir::SetNoirBut :self $Couloir :NoirBut 0.0)"))          # a blink: the eyes reach their place one image after the body
    return bp


def hantise(BI, BJ, BC, BT, BK):
    E = bj.unreal.Actor
    bp = blueprint("BP_Hantise", E, who(BJ, BC) + [("Elle", BT.generated_class(), None), ("Nom", "string", None), ("Apres", ["string"], None), ("Sauf", ["string"], None), ("Depart", "Vector", None), ("Rondes", ["Vector"], None), ("Bas", "Vector", None), ("Haut", "Vector", None),
        ("Declenche", "Vector", None), ("Rayon", "float", 500.0), ("Duree", "float", 75.0), ("Allure", "string", "traque"), ("Moment", "int", 0), ("Chrono", "float", 0.0), ("Depuis", "float", 0.0), ("Pas", "int", 0), ("Vu", "Vector", None), ("Perdu", "float", 0.0), ("Repos", "float", 0.0),
        ("Ici", "bool", False), ("Prete", "bool", False), ("Trahi", "bool", False), ("Planque", BK.generated_class(), None), ("Derniere", BK.generated_class(), None), ("Rale", "float", 6.0), ("Loin", "float", 0.0), ("Eveil", "float", 0.0)],
        [(unreal.AudioComponent, "Presence"), (unreal.AudioComponent, "Course"), (unreal.AudioComponent, "Cachee")])
    d = B.get_default_object(bp); c = {x.get_name().replace("_GEN_VARIABLE", ""): x for x in bj.ActorTools.get_components(d)}
    for n, s in (("Presence", "presence_boucle"), ("Course", "poursuite_boucle"), ("Cachee", "cachette_boucle")):
        c[n].set_editor_property("sound", unreal.load_asset(snd(s))); c[n].set_editor_property("auto_activate", False); c[n].set_editor_property("allow_spatialization", False)
    fade = lambda n, on, t: '(AudioComponent!!Audio|Components|Audio|%s :self $%s :%sDuration %s :FadeVolumeLevel %s)' % ("FadeIn" if on else "FadeOut", n, "FadeIn" if on else "FadeOut", t, on or "0.0")
    to = lambda m: "(@Moment %d) (@Depuis 0.0)" % m
    # is the player where she may go?
    func(bp, "Situer", [], """
      (bind (x y z) (Math|Vector|BreakVector %(he)s))
      (bind (ax ay az) (Math|Vector|BreakVector $Bas))
      (bind (bx by bz) (Math|Vector|BreakVector $Haut))
      (@Ici (and (and (and (> x ax) (< x bx)) (and (> y ay) (< y by))) (and (> z az) (< z bz))))
      (@Loin (Math|Vector|VectorLengthXY (- %(he)s %(she)s)))""" % dict(he=HE, she=SHE))
    # its turn: everything it waits for is known, nobody else hunts, the player is there and does not look at the spot she comes from
    func(bp, "Guetter", [], """
      (@Prete (and (not (Couloir::GetTraque :self $Couloir)) (not (Couloir::GetOccupe :self $Couloir))))
      (for n $Apres (if (not %(sait)s) (@Prete false)))
      (for n $Sauf (if %(sait)s (@Prete false)))
      (if (and $Prete (< (Math|Vector|VectorLengthXY (- %(he)s $Declenche)) $Rayon))
        (bind vers (- $Depart %(he)s))
        (if (and (> (Math|Vector|VectorLengthXY vers) 350.0) (or (> (Math|Vector|VectorLengthXY vers) 1100.0) (< (Math|Vector|DotProduct (Math|Vector|Normalize vers) (Transformation|GetActorForwardVector :self $Joueur)) 0.35)))
          (Couloir::SetTraque :self $Couloir :Traque true)
          (Couloir::SetBruitForce :self $Couloir :BruitForce 0.0)
          (Elle::Montrer :self $Elle :Ou $Depart :Vers %(he)s :Geste "ecoute")
          (@Chrono 0.0) (@Pas 0) (@Rale 5.0) (@Perdu 99.0) (@Eveil -1.5) (@Derniere) (@Planque)
          %(presence)s
          %(rode)s))""" % dict(sait=knows("n"), he=HE, presence=fade("Presence", ".8", 3.0), rode=to(CHERCHE)))          # she listens a while in the doorway first
    func(bp, "Finir", [("Pour", "bool")], """
      (Elle::Cacher :self $Elle)
      (Couloir::SetTraque :self $Couloir :Traque false)
      %(p)s %(c)s %(k)s
      (@Repos (select Pour 0.0 25.0))
      (if Pour %(sait)s)
      %(calme)s""" % dict(p=fade("Presence", "", 2.0), c=fade("Course", "", 1.5), k=fade("Cachee", "", 1.0), sait=learn("$Nom"), calme=to(CALME)))
    # the hiding place the player is in, with where she stands to look into it
    func(bp, "Flairer", [], """
      (@Planque)
      (for k (Actor|GetAllActorsOfClass :ActorClass "%(cls)s") (if (Planque::GetDedans :self k) (@Planque k)))""" % dict(cls=DIR + "/BP_Cachette.BP_Cachette_C"))
    func(bp, "Rugir", [], """
      %(crie)s
      %(vu)s
      %(p)s
      %(c)s
      %(poursuit)s""" % dict(crie=play("cri_teryel_1", SHE), vu=play("reperee", HE), p=fade("Presence", "", .5), c=fade("Course", ".9", .3), poursuit=to(POURSUIT)))
    # in front of the hiding place: the scene is played whole, and cut short if the player gives himself away while she looks
    func(bp, "Fouiller", [], """
      (if (not (and (Joueur::GetCache :self $Joueur) (SystemLibrary!!Utilities|IsValid $Planque)))
        %(finc)s
        (@Trahi false)
        (Elle::Arreter :self $Elle :Geste "cherche")
        %(cherche)s
      (elif (!= $Derniere $Planque)
        (@Derniere $Planque)
        (@Depuis 0.0)
        (if (or $Trahi (>= (Planque::GetFois :self $Planque) 3))
          (@Trahi true)
          (Elle::Montrer :self $Elle :Ou (Planque::GetOuvreDevant :self $Planque) :Vers (Planque::GetOeil :self $Planque) :Geste (Planque::GetOuvre :self $Planque))
        (else
          (Elle::Montrer :self $Elle :Ou (Planque::GetDevant :self $Planque) :Vers (Planque::GetVers :self $Planque) :Geste (Planque::GetPasse :self $Planque))))
      (elif $Trahi
        (if (> $Depuis 2.4) (@Trahi false) (@Derniere) (Joueur::SetCache :self $Joueur :Cache false) %(finc)s (Elle::SetAttrape :self $Elle :Attrape true))
      (else
        (if (and (and (> $Depuis (Planque::GetDebut :self $Planque)) (< $Depuis (Planque::GetFin :self $Planque))) (or (Joueur::GetAllumee :self $Joueur) (not (Joueur::GetRetient :self $Joueur))))
          (@Trahi true)
          (@Depuis 0.0)
          (Elle::Montrer :self $Elle :Ou (Planque::GetOuvreDevant :self $Planque) :Vers (Planque::GetOeil :self $Planque) :Geste (Planque::GetOuvre :self $Planque))
        (elif (> $Depuis (Planque::GetDuree :self $Planque)) %(finc)s (CallFunction|Finir :Pour true)))))))""" % dict(finc=fade("Cachee", "", 1.5), cherche=to(CHERCHE)))
    func(bp, "Suivre", [("Dt", "float")], """
      (if (and (> (Couloir::GetBruitForce :self $Couloir) 0.0) (< $Moment 4))
        (if (< (Math|Vector|VectorLengthXY (- (Couloir::GetBruit :self $Couloir) %(she)s)) (Couloir::GetBruitForce :self $Couloir))
          (@Vu (Couloir::GetBruit :self $Couloir))
          (if (!= $Moment 2) %(grogne)s)
          %(va)s)
        (Couloir::SetBruitForce :self $Couloir :BruitForce 0.0))
      (if (== $Moment 1)
        (Elle::Aller :self $Elle :Ou (Utilities|Array|Get(acopy) $Rondes $Pas) :Allure $Allure)
        (@Rale (- $Rale Dt))
        (if (< $Rale 0.0) (@Rale (Math|Random|RandomFloatinRange 9.0 18.0)) %(rale)s)
        (if (Elle::GetArrivee :self $Elle)
          (@Pas (Math|Integer|%%(Integer) (+ $Pas 1) (Utilities|Array|Length $Rondes)))
          (Elle::Arreter :self $Elle :Geste "ecoute")
          %(cherche)s)
        (if (> $Chrono $Duree) %(part)s)
      (elif (== $Moment 2)
        (Elle::Aller :self $Elle :Ou $Vu :Allure "marche")
        (if (or (Elle::GetArrivee :self $Elle) (> $Depuis 25.0)) (Elle::Arreter :self $Elle :Geste "cherche") %(cherche)s)
      (elif (== $Moment 3)
        (if (> $Depuis 4.5) (if (> $Chrono $Duree) %(part)s (else %(rode)s)))
      (elif (== $Moment 4)
        (Elle::Aller :self $Elle :Ou $Vu :Allure "course")
        (if (Joueur::GetCache :self $Joueur)
          (CallFunction|Flairer)
          (@Trahi (or (< $Perdu 1.5) (Joueur::GetAllumee :self $Joueur)))
          %(finc)s
          %(cache)s
          %(fouille)s
        (elif (not $Ici) %(finc)s %(part)s
        (elif (and (> $Perdu 4.0) (or (Elle::GetArrivee :self $Elle) (> $Perdu 9.0)))
          %(finc)s
          %(presence)s
          (Elle::Arreter :self $Elle :Geste "cherche")
          (@Chrono (Math|Float|Max(Float) $Chrono (- $Duree 25.0)))
          %(cherche)s)))
      (elif (== $Moment 5) (CallFunction|Fouiller)
      (elif (== $Moment 6)
        (if (== $Pas -1)
          (if (> $Depuis 5.6) (CallFunction|Finir :Pour true))
        (else
          (@Pas -1)
          (Elle::Arreter :self $Elle :Geste "recule_noir")
          %(disparait)s))))))))""" % dict(she=SHE, he=HE, grogne=play("grogne_1", SHE), rale=play("rale_2", SHE), va=to(VA), cherche=to(CHERCHE), part=to(PART), rode=to(RODE), fouille=to(FOUILLE), finc=fade("Course", "", 1.5), cache=fade("Cachee", ".9", .6), presence=fade("Presence", ".8", 2.0),
                                          disparait=play("disparait", SHE)))
    events(bp, """
    (event EventTick (DeltaSeconds)
      %(find)s
      (elif (not (SystemLibrary!!Utilities|IsValid $Elle)) (@Elle (Actor|GetActorOfClass :ActorClass "%(elle)s"))
      (elif (== $Moment 0)
        (@Repos (- $Repos DeltaSeconds))
        (if (and (< $Repos 0.0) (not %(fait)s)) (CallFunction|Guetter))
      (elif (Couloir::GetOccupe :self $Couloir) (@Depuis 0.0)
      (elif (not (Elle::GetVisible :self $Elle)) (CallFunction|Finir :Pour false)
      (else
        (@Chrono (+ $Chrono DeltaSeconds))
        (@Depuis (+ $Depuis DeltaSeconds))
        (@Perdu (+ $Perdu DeltaSeconds))
        (CallFunction|Situer)
        (if (and (Elle::GetVoitJoueur :self $Elle) (not (Joueur::GetCache :self $Joueur)))
          (@Eveil (Math|Float|Min(Float) 1.0 (+ $Eveil (* DeltaSeconds (* (select (Joueur::GetAllumee :self $Joueur) 1.0 0.45) (select (< $Loin 300.0) 3.0 (select (< $Loin 700.0) 1.0 0.5)))))))
          (if (or (== $Moment 4) (>= $Eveil 1.0))
            (@Perdu 0.0)
            (@Vu %(he)s)
            (if (and $Ici (< $Moment 4)) (CallFunction|Rugir))
          (elif (and (> $Eveil 0.3) (or (== $Moment 1) (== $Moment 3)))
            (@Vu %(he)s)
            %(grogne)s
            %(va)s))
        (else (@Eveil (Math|Float|Max(Float) (Math|Float|Min(Float) $Eveil 0.0) (- $Eveil (* DeltaSeconds 0.25))))))
        (CallFunction|Suivre :Dt DeltaSeconds))))))))""" % dict(find=FIND, elle="%s.BP_Teryel_C" % bj.TERYEL, fait=knows("$Nom"), he=HE, grogne=play("grogne_2", SHE), va=to(VA)))
    return bp


def build():
    bj.import_sounds({n: f for n, f in SOUNDS.items() if not EAL.does_asset_exist(snd(n))})
    BI, BJ, BC = (unreal.load_asset("%s/BP_%s" % (DIR, n)) for n in ("Interaction", "Joueur", "Couloir")); BT = unreal.load_asset(bj.TERYEL)
    k = bj.first(cachette(BI, BJ, BC), .04); h = hantise(BI, BJ, BC, BT, k)
    for b in (k, h):
        B.compile_blueprint(b); EAL.save_loaded_asset(b, False)
    unreal.log("GHRIBA traque ok"); return h


def place(lieu, spawn):
    ue = lambda p, up=0.0: unreal.Vector(*[100 * a * s + o for a, s, o in zip(enigmes.monde(lieu, p), (1, -1, 1), (0, 0, up))])
    if EAL.does_asset_exist(DIR + "/BP_Cachette"):
        import importlib, build_teryel; importlib.reload(build_teryel)
        k = getattr(build_teryel, "S", 1.0); cls = EAL.load_blueprint_class(DIR + "/BP_Cachette"); loin = lambda e, p: tuple(c + (a - c) * k for a, c in zip(p[:2], e["face"])) + (p[2],)      # taller, she stands further back for her hands to land at the same spot
        for e in enigmes.CACHETTES.get(lieu, ()):
            spawn(cls, "cachette_" + e["nom"], ue(e["ou"]), None, "Traque", [lieu, "cachette"], Oeil=ue(e["oeil"]), Regard=float(-e["regard"]), Sortie=ue(e["sortie"], 87), Devant=ue(loin(e, e["devant"])), Vers=ue((loin(e, e["devant"])[0], e["vers"][1], e["vers"][2])), OuvreDevant=ue(loin(e, e["ouvre_devant"])),
                  Passe=e["passe"], Ouvre=e["ouvre"], Debut=float(e["risque"][0]), Fin=float(e["risque"][1]), Duree=float(e["duree"]), Portee=float(e.get("portee", 170)))
    if EAL.does_asset_exist(DIR + "/BP_Hantise"):
        cls = EAL.load_blueprint_class(DIR + "/BP_Hantise")
        for e in enigmes.HANTISES.get(lieu, ()):
            a, b = (ue(q) for q in e["zone"]); lo, hi = ([f(u, w) for u, w in zip((a.x, a.y, a.z), (b.x, b.y, b.z))] for f in (min, max))
            spawn(cls, "hantise_" + e["nom"], ue(e["depart"]), None, "Traque", [lieu, "hantise"], Nom=e["nom"], Apres=e["apres"], Sauf=e.get("sauf", []), Depart=ue(e["depart"]), Rondes=[ue(q) for q in e["rondes"]], Bas=unreal.Vector(*lo), Haut=unreal.Vector(*hi),
                  Declenche=ue(e["declenche"]), Rayon=100.0 * e["rayon"], Duree=float(e["duree"]), Allure=e.get("allure", "traque"))
