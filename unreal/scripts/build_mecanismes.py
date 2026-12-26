"""Mechanisms of the mill and of the spring: what the player pushes, turns or lights, and what answers.

build_mecanismes.build()                 makes BP_Meule, BP_Presse, BP_Lampe, BP_Bassins in /Game/Joueur (after build_joueur)
build_mecanismes.place(lieu, spawn)      called by build_enigmes.place(): puts them in the level and ties them to the parts of enigmes.PILOTES

Mill: walk round with the shaft in hand. One way the rope unwinds and the screw comes down; the other way, the one Settut asks for, it bangs against the beam.
Press: hold E to screw down; first comes a red juice, then the oil. Spring: four lamps, nine places, five basins that must all hold a light.
A place left behind is unloaded and comes back new: each mechanism looks at what is known (BP_Couloir.Connait) and puts itself back where it was. Saved games rely on it too.
What they teach the story: vis_basse, presse, bassin_1 to bassin_5, source_ouverte (enigmes.RECIT).
"""
import math
import unreal
import build_joueur as bj, enigmes
from build_joueur import B, COS, DIR, EAL, ROT, SIN, SND, V3, blueprint, events, func, ref, snd

TURNS, DROP, STOP = 3, 216.0, -60.0                                          # turns to bring the screw down, cm; degrees the wrong way before it hits the beam
SHAFT, REACH = 35.5, 215.0                                                   # where the shaft points at rest (degrees), where the hands hold it (cm from the axle)
ROLL = (.8139, .5810, 0.0)                                                   # axle of the stone, Unreal axes
SCREW, SEAT = (6.72, 2.9, 3.66), (8.55, 2.90, 1.12)
# place -> basins where its light shows. Only place 2 serves two basins, so that four lamps are just enough
REFLETS = {1: "3", 2: "1 2", 3: "3", 4: "2", 5: "1", 6: "3", 7: "4", 8: "4", 9: "5"}
JETS = {1: [], 2: ["piece:filet_bec_1", "piece:filet_bec_2"], 3: ["piece:filet_pilier"], 4: [], 5: ["piece:filet_abreuvoir"]}
JOUEUR, COULOIR = DIR + "/BP_Joueur.BP_Joueur_C", DIR + "/BP_Couloir.BP_Couloir_C"

play = lambda s, at, vol=1.0, pitch=1.0: '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :PitchMultiplier %s :AttenuationSettings "%s")' % (ref(snd(s)), at, vol, pitch, ref(SND + "/ATT_Piece"))
say = lambda t, d: '(Couloir::Dire :self $Couloir :Phrase "%s" :Duree %s)' % (t, d)
knows = lambda n: '(Utilities|Array|ContainsItem :TargetArray (Couloir::GetConnait :self $Couloir) :ItemToFind %s)' % n
learn = lambda n: '(Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem %s)' % n
forget = lambda n: '(Utilities|Array|RemoveItem :TargetArray (Couloir::GetConnait :self $Couloir) :Item %s)' % n
HERE = "(Transformation|GetActorLocation)"
FIND = """
      (if (not (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir)))
        (@Joueur (Actor|GetActorOfClass :ActorClass "%s"))
        (@Couloir (Actor|GetActorOfClass :ActorClass "%s"))
""" % (JOUEUR, COULOIR)
who = lambda BJ, BC: [("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None)]
M = unreal.StaticMeshActor


def meule(BI, BJ, BC):
    bp = blueprint("BP_Meule", BI.generated_class(), who(BJ, BC) + [("Axe", M, None), ("Pierre", M, None), ("Vis", M, None), ("Corde", M, None), ("Angle", "float", 0.0), ("Decal", "float", 0.0), ("Prise", "bool", False), ("Moment", "int", 0), ("Demi", "int", 0),
                                                                     ("Centre", "Vector", None), ("Tete", "Vector", None), ("Longueur", "float", 0.0), ("Pas", "float", 0.0), ("Elan", "float", 0.0), ("Lancee", "bool", False), ("Roule", unreal.AmbientSound, None), ("Crie", unreal.AmbientSound, None)])
    # shaft, stone, screw and rope all follow one angle
    func(bp, "Poser", [], """
      (Transformation|SetActorRotation :self $Axe :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw $Angle))
      (Transformation|SetActorRelativeRotation :self $Pierre :NewRelativeRotation (Math|Vector|RotatorfromAxisandAngle (%(v)s %(roll)s) (* $Angle -0.97)))
      (@Longueur (* $Angle %(drop)s))
      (Transformation|SetActorLocation :self $Vis :NewLocation (- $Tete (%(v)s 0.0 0.0 $Longueur)))
      (Transformation|SetActorLocation :self $Corde :NewLocation (+ $Tete (%(v)s 0.0 0.0 (- 164.0 (* 0.5 $Longueur)))))
      (Transformation|SetActorScale3D :self $Corde :NewScale3D (%(v)s 0.022 0.022 (/ (+ 60.0 (Math|Float|Max(Float) $Longueur -20.0)) 100.0)))
      (Transformation|SetActorLocation :NewLocation (+ $Centre (%(v)s (* %(reach)s (%(cos)s (+ $Angle %(shaft)s))) (* %(reach)s (%(sin)s (+ $Angle %(shaft)s))) 100.0)))"""
         % dict(rot=ROT, v=V3, roll="%s %s %s" % ROLL, drop=DROP / (360 * TURNS), reach=REACH, shaft=SHAFT, cos="Math|Trig|Cos(Degrees)", sin="Math|Trig|Sin(Degrees)"))
    # the shaft follows the player round the basin, as fast as one walks and no faster
    func(bp, "Pousser", [("Dt", "float")], """
      (bind (px py pz) (Math|Vector|BreakVector (Transformation|GetActorLocation :self $Joueur)))
      (bind (cx cy cz) (Math|Vector|BreakVector $Centre))
      (bind a (Math|Trig|Atan2(Degrees) (- py cy) (- px cx)))
      (if (not $Prise) (@Prise true) (@Decal (- a $Angle)))
      (@Pas (Math|Float|Clamp(Float) (Math|Rotator|NormalizeAxis (- (- a $Decal) $Angle)) (* Dt -46.0) (* Dt 46.0)))
      (@Angle (Math|Float|Max(Float) (+ $Angle $Pas) %(stop)s))""" % dict(stop=STOP))
    # the stone starts late, rolls at the pace of the player and falls back into its hollow; the axle cries once a turn
    A = "(AudioComponent!!Audio|Components|Audio|%s :self (Class|AmbientSound|GetAudioComponent :self $%s) :New%s %s)"
    func(bp, "Sonner", [("Dt", "float")], """
      (@Elan (Math|Interpolation|FInterptoConstant $Elan (select (and $Tenu $Actif) (Math|Float|Clamp(Float) (/ (Math|Float|Absolute(Float) $Pas) (Math|Float|Max(Float) 0.001 (* Dt 46.0))) 0.0 1.0) 0.0) Dt 1.1))
      (if (and (not $Lancee) (> $Elan 0.12)) (@Lancee true) %s
      (elif (and $Lancee (< $Elan 0.02)) (@Lancee false) %s))
      (bind fort (Math|Float|Max(Float) 0.001 $Elan))
      %s""" % (play("meule_demarre", "$Centre", .9), play("meule_arrete", "$Centre", .9), " ".join(A % ("SetVolumeMultiplier", n, "VolumeMultiplier", "(* fort %s)" % v) + " " + A % ("SetPitchMultiplier", n, "PitchMultiplier", "(+ 0.6 (* 0.5 $Elan))") for n, v in (("Roule", .9), ("Crie", .7)))))
    events(bp, """
    (event EventTick (DeltaSeconds)%(find)s
        (@Centre (Transformation|GetActorLocation :self $Axe))
        (@Tete (Transformation|GetActorLocation :self $Vis))
        (if %(deja)s (@Angle %(end)s) (@Moment 4) (@Actif false) (CallFunction|Poser))
      (else
        (@Garde (and $Tenu $Actif))
        (CallFunction|Sonner :Dt DeltaSeconds)
        (if (and $Tenu $Actif)
          (CallFunction|Pousser :Dt DeltaSeconds)
          (CallFunction|Poser)
          (CallFunction|Repondre)
        (else (@Prise false))))))
    (event Custom|Repondre
      (if (!= $Demi (Math|Float|Floor (/ $Angle 360.0)))
        (@Demi (Math|Float|Floor (/ $Angle 360.0)))
        %(creak)s)
      (if (== $Moment 0) (@Moment 1) %(lie)s
      (elif (and (== $Moment 1) (<= $Angle %(near)s)) (@Moment 2) %(bang)s %(again)s
      (elif (and (< $Moment 3) (> $Angle 200.0)) (@Moment 3) %(no)s
      (elif (and (== $Moment 3) (> $Angle %(end)s)) (@Moment 4) (@Actif false) (@Garde false) %(learn)s %(done)s)))))
    """ % dict(deja=knows('"vis_basse"'), find=FIND, creak=play("maison_craque_3", "$Centre", .8, .8), lie=say("« Vers la montagne, ma fille. Pousse vers la montagne. »", 4), near=STOP + 1, bang=play("frappe_forte", "$Tete"), again=say("La vis cogne la poutre. « Encore ! Encore un peu ! »", 4),
               no=say("« Non ! Pas par là ! Tu vas tout casser ! »", 3.5), end=360.0 * TURNS, learn=learn('"vis_basse"'), done=say("Elle s'est tue. La vis pend à hauteur de main.", 4)))
    return bp


def presse(BI, BJ, BC):
    bp = blueprint("BP_Presse", BI.generated_class(), who(BJ, BC) + [("Vis", M, None), ("Mouton", M, None), ("Pile", M, None), ("Jus", M, None), ("Huile", M, None), ("Avance", "float", 0.0), ("Moment", "int", 0), ("Tour", "int", 0), ("BasVis", "Vector", None), ("BasMouton", "Vector", None), ("BasPile", "Vector", None), ("Craques", [unreal.SoundBase], None)])
    see = lambda n, on: "(Rendering|SetVisibility :self (Class|StaticMeshActor|GetStaticMeshComponent :self $%s) :bNewVisibility %s)" % (n, on)
    events(bp, """
    (event EventTick (DeltaSeconds)%(find)s
        (@BasVis (Transformation|GetActorLocation :self $Vis))
        (@BasMouton (Transformation|GetActorLocation :self $Mouton))
        (@BasPile (Transformation|GetActorLocation :self $Pile))
        (if %(deja)s (@Avance 1.0) (@Moment 1) (CallFunction|Serrer))
      (else
        (@Actif (and %(posee)s (< $Moment 2)))
        (@Garde (and $Tenu $Actif))
        (if (and $Tenu $Actif) (@Avance (Math|Float|Min(Float) 1.0 (+ $Avance (/ DeltaSeconds 11.0)))) (CallFunction|Serrer)))))
    (event Custom|Serrer
      (bind bas (%(v)s 0.0 0.0 (* $Avance 14.0)))
      (Transformation|SetActorLocation :self $Vis :NewLocation (- $BasVis bas))
      (Transformation|SetActorRotation :self $Vis :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (* $Avance 1080.0)))
      (Transformation|SetActorLocation :self $Mouton :NewLocation (- $BasMouton bas))
      (Transformation|SetActorLocation :self $Pile :NewLocation (- $BasPile (* bas 0.4)))
      (if (!= $Tour (Math|Float|Floor (* $Avance 6.0))) (@Tour (Math|Float|Floor (* $Avance 6.0))) %(creak)s)
      (if (and (== $Moment 0) (> $Avance 0.35)) (@Moment 1) %(jus)s %(drip)s %(blood)s
      (elif (and (== $Moment 1) (>= $Avance 1.0)) (@Moment 2) (@Garde false) %(nojus)s %(oil)s %(learn)s %(gold)s)))
    """ % dict(deja=knows('"presse"'), find=FIND, posee=knows('"vis_posee"'), v=V3, rot=ROT, creak='(Audio|PlaySoundatLocation :Sound (Utilities|Array|RandomArrayItem $Craques) :Location %s :AttenuationSettings "%s")' % (HERE, ref(SND + "/ATT_Piece")), jus=see("Jus", "true"), drip=play("goutte_4", HERE), blood=say("Ça coule. Rouge, presque noir.", 4), nojus=see("Jus", "false"), oil=see("Huile", "true") + play("huile", HERE), learn=learn('"presse"'), gold=say("Et puis l'huile, enfin.", 3.5)))
    return bp


def lampe(BI, BJ, BC):
    bp = blueprint("BP_Lampe", BI.generated_class(), who(BJ, BC) + [("Bassins", "string", None), ("Corps", M, None), ("Flamme", M, None), ("Lueur", unreal.PointLight, None), ("Posee", "string", None), ("Numero", "string", None), ("Memoire", "string", None), ("Eclaire", "bool", False)])
    func(bp, "Montrer", [], """
      (Rendering|SetVisibility :self (Class|StaticMeshActor|GetStaticMeshComponent :self $Corps) :bNewVisibility $Eclaire)
      (Rendering|SetVisibility :self (Class|StaticMeshActor|GetStaticMeshComponent :self $Flamme) :bNewVisibility $Eclaire)
      (Rendering|SetVisibility :self (Class|Light|GetLightComponent :self $Lueur) :bNewVisibility $Eclaire)
      (@Texte (select $Eclaire "Reprendre la lampe" "Poser une lampe"))""")
    back = "\n".join('        (if %s (@Posee "%s") (@Eclaire true))' % (knows('(Utilities|String|Append $Memoire "%s")' % n), n) for n in enigmes.LAMPES)
    take = "\n".join('          (if (and (not $Eclaire) %s) (@Posee "%s") (@Eclaire true))' % (knows('"%s"' % n), n) for n in enigmes.LAMPES)
    events(bp, """
    (event EventTick (DeltaSeconds)%(find)s
        (@Memoire (Utilities|String|Append (Utilities|String|Append "place" $Numero) "="))
%(again)s
        (CallFunction|Montrer)
      (elif $Utilise
        (@Utilise false)
        (if $Eclaire
          (@Eclaire false)
          %(back)s %(lose)s
          (CallFunction|Montrer)
        (elif (not %(oil)s) %(dry)s
        (else
%(take)s
          (if $Eclaire %(put)s %(keep)s %(clink)s (CallFunction|Montrer) (else %(none)s))))))))
    """ % dict(again=back, lose=forget("(Utilities|String|Append $Memoire $Posee)"), keep=learn("(Utilities|String|Append $Memoire $Posee)"), find=FIND, back=learn("$Posee"), oil=knows('"%s"' % enigmes.HUILE_NEUVE), dry=say("Il me faudrait une lampe, et de l'huile.", 3), take=take, put=forget("$Posee"), clink=play("cle", HERE, .5, .7), none=say("Je n'ai plus de lampe.", 2.5)))
    return bp


def bassins(BJ, BC, BL):
    bp = blueprint("BP_Bassins", unreal.Actor, who(BJ, BC) + [("Lampes", [BL.generated_class()], None), ("Vus", "string", None), ("Avant", "string", None), ("Eau", M, None), ("HautEau", "Vector", None), ("Baisse", "float", 0.0), ("Ouverte", "bool", False), ("Lampe", BL.generated_class(), None), ("Combien", "int", 0), ("Repos", "float", 0.0)])
    func(bp, "Regarder", [], """
      (@Vus "")
      (for l $Lampes (if (Lampe::GetEclaire :self l) (@Vus (Utilities|String|Append $Vus (Lampe::GetBassins :self l)))))""")
    func(bp, "Bassin", [("Numero", "string"), ("Jet", "name")], """
      (bind oui (Utilities|String|Contains :SearchIn $Vus :Substring Numero))
      (if oui (@Combien (+ $Combien 1)))
      (if (!= oui (Utilities|String|Contains :SearchIn $Avant :Substring Numero))
        (for s (Actor|GetAllActorswithTag :Tag (Utilities|String|StringToName :InString (Utilities|String|Append "chant:" Numero)))
          (AudioComponent!!Audio|Components|Audio|AdjustVolume :self (Actor|GetComponentbyClass :self s :ComponentClass "/Script/Engine.AudioComponent") :AdjustVolumeDuration 1.5 :AdjustVolumeLevel (select oui 0.8 0.001)))
        (for a (Actor|GetAllActorswithTag :Tag Jet) (Rendering|SetVisibility :self (Actor|GetComponentbyClass :self a :ComponentClass "/Script/Engine.StaticMeshComponent") :bNewVisibility oui))
        (if oui
          (Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem (Utilities|String|Append "bassin_" Numero))
          %(answer)s
        (else (Utilities|Array|RemoveItem :TargetArray (Couloir::GetConnait :self $Couloir) :Item (Utilities|String|Append "bassin_" Numero)))))""" % dict(answer=play("goutte_1", "(Transformation|GetActorLocation :self $Eau)", .8)))
    events(bp, """
    (event EventTick (DeltaSeconds)%(find)s
        (@HautEau (Transformation|GetActorLocation :self $Eau))
        (if %(deja)s (@Ouverte true) (@Baisse 39.0))
      (elif $Ouverte
        (if (< $Baisse 40.0)
          (@Baisse (+ $Baisse (* DeltaSeconds 6.0)))
          (Transformation|SetActorLocation :self $Eau :NewLocation (- $HautEau (%(v)s 0.0 0.0 $Baisse))))
      (else
        (@Repos (+ $Repos DeltaSeconds))
        (CallFunction|Regarder)
        (if (not (Utilities|String|EqualExactly(String) $Vus $Avant))
          (@Combien 0)
%(each)s
          (if (> (Utilities|String|Len $Vus) (Utilities|String|Len $Avant)) (CallFunction|Parler))
          (@Avant $Vus))))))
    (event Custom|Parler
      (Utilities|FlowControl|Delay 0.8)
      (if (and (== $Combien 5) (not $Ouverte)) (@Ouverte true) %(learn)s %(open)s
      (elif (== $Combien 1) %(first)s
      (elif (== $Combien 4) %(four)s))))
    """ % dict(deja=knows('"source_ouverte"'), find=FIND, v=V3, each="\n".join('          (CallFunction|Bassin :Numero "%d" :Jet "bassin:%d")' % (i, i) for i in JETS), learn=learn('"source_ouverte"'), open=say("Les cinq bassins gardent la lumière. L'eau de l'œil descend.", 5), first=say("Un bassin a gardé la lumière. Dans les autres, il fait noir. Et quelqu'un attend.", 5), four=say("Il en reste un.", 3)))
    return bp


PLACES_MARIEE = [(-1.9, 1.2), (2.5, 1.5), (-2.9, -1.3), (2.7, -2.4), (.3, -4.6)]        # metres from the middle of the paving, where her actor stands (a level that is moved takes its actors along, not the points they keep): where she can stand, never on the way to a basin


def mariee(BJ, BC, BB):
    """The bride of the spring. While some basins hold a light and others are dark, she comes where the player is not looking, with a wet step; she is gone when he looks away. She never touches him: too close, and she lifts her face."""
    bp = blueprint("BP_Mariee", unreal.Actor, who(BJ, BC) + [("Bassins", BB.generated_class(), None), ("Loin", [M], None), ("Pres", [M], None), ("Places", ["Vector"], None), ("La", "bool", False), ("Ou", "Vector", None), ("Vue", "float", 0.0), ("Repos", "float", 9.0), ("Fin", "float", -1.0), ("Depart", "int", 0), ("Pieds", [unreal.SoundBase], None)])
    show = lambda who_, on: '(for a $%s (Rendering|SetVisibility :self (Class|StaticMeshActor|GetStaticMeshComponent :self a) :bNewVisibility %s))' % (who_, on)
    func(bp, "Partir", [], """
      (@La false)
      (@Fin -1.0)
      (@Repos (Math|Random|RandomFloatinRange 14.0 32.0))
      %s
      %s""" % (show("Loin", "false"), show("Pres", "false")))
    # behind his back, three and a half metres away at least, turned towards him
    func(bp, "Venir", [], """
      (@Repos 1.0)
      (@Depart (Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length $Places) 1)))
      (bind oeil (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager 0)))
      (bind sens (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self (Game|GetPlayerCameraManager 0))))
      (for i (range 0 (Utilities|Array|Length $Places))
        (bind p (+ (Transformation|GetActorLocation) (Utilities|Array|Get(acopy) $Places (Math|Integer|%%(Integer) (+ i $Depart) (Utilities|Array|Length $Places)))))
        (bind d (Math|Vector|Distance2D(Vector) p oeil))
        (if (and (not $La) (and (> d 330.0) (< (Math|Vector|DotProduct (Math|Vector|Normalize (- p oeil)) sens) 0.15)))
          (@La true)
          (@Vue 0.0)
          (@Ou p)
          (bind cap (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (- (.yaw (Math|Rotator|FindLookatRotation p oeil)) 90.0)))
          (for a $Loin (Transformation|SetActorLocationAndRotation :self a :NewLocation p :NewRotation cap))
          (for b $Pres (Transformation|SetActorLocationAndRotation :self b :NewLocation p :NewRotation cap))
          %(montre)s
          (Audio|PlaySoundatLocation :Sound (Utilities|Array|RandomArrayItem $Pieds) :Location p :VolumeMultiplier 0.8 :AttenuationSettings "%(att)s")))""" % dict(rot=ROT, montre=show("Loin", "true"), att=ref(SND + "/ATT_Piece")))
    events(bp, """
    (event EventTick (DeltaSeconds)%(find)s
      (elif (SystemLibrary!!Utilities|IsValid $Bassins)
        (bind n (Bassins::GetCombien :self $Bassins))
        (bind attend (and (and (> n 0) (< n 5)) (not (Bassins::GetOuverte :self $Bassins))))
        (bind oeil (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager 0)))
        (bind sens (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self (Game|GetPlayerCameraManager 0))))
        (bind vu (> (Math|Vector|DotProduct (Math|Vector|Normalize (- $Ou oeil)) sens) 0.5))
        (if (> $Fin 0.0)
          (@Fin (- $Fin DeltaSeconds))
          (if (<= $Fin 0.0) (CallFunction|Partir))
        (elif $La
          (if vu (@Vue (+ $Vue DeltaSeconds)))
          (if (and vu (< (Math|Vector|Distance2D(Vector) $Ou oeil) 210.0))
            %(cache)s %(montre)s (@Fin 0.55) %(cri)s
          (elif (and (not vu) (or (> $Vue 0.4) (not attend))) (CallFunction|Partir)))
        (elif attend
          (@Repos (- $Repos DeltaSeconds))
          (if (< $Repos 0.0) (CallFunction|Venir))))))))""" % dict(find=FIND, cache=show("Loin", "false"), montre=show("Pres", "true"), cri=play("sursaut_4", "$Ou", .7)))
    return bp


def build():
    want = ("maison_craque_3", "goutte_1", "goutte_4", "cle", "frappe_forte", "meule_demarre", "meule_boucle", "meule_arrete", "axe_moulin_boucle", "pressoir_vis_1", "pressoir_vis_2", "pressoir_vis_3", "filet_eau_boucle", "bassin_boucle", "sursaut_4", "pas_eau_1", "pas_eau_2", "pas_eau_3", "pas_eau_4")
    bj.import_sounds(dict({n: n for n in want}, huile="huile_boucle"))
    BI, BJ, BC = (unreal.load_asset("%s/BP_%s" % (DIR, n)) for n in ("Interaction", "Joueur", "Couloir")); BL = lampe(BI, BJ, BC); out = [BL, meule(BI, BJ, BC), presse(BI, BJ, BC), bassins(BJ, BC, BL)]; out.append(mariee(BJ, BC, out[3]))
    for b in out[:3]:
        bj.first(b)
    for b in out:
        B.compile_blueprint(b)
    B.get_default_object(out[4]).set_editor_property("Pieds", [unreal.load_asset(snd("pas_eau_%d" % i)) for i in (1, 2, 3, 4)])
    B.get_default_object(out[2]).set_editor_property("Craques", [unreal.load_asset(snd("pressoir_vis_%d" % i)) for i in (1, 2, 3)])
    for b in out:
        EAL.save_loaded_asset(b, False)
    unreal.log("GHRIBA mecanismes ok"); return out


# ------------------------------------------------------------------ levels
def place(lieu, spawn):
    if lieu not in ("moulin", "source") or not EAL.does_asset_exist(DIR + "/BP_Meule"):
        return
    every = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); part = {}; ue = lambda x, y, z: unreal.Vector(100 * x, -100 * y, 100 * z)
    for a in every:
        for t in a.tags:
            if str(t).startswith("piece:"):
                part[str(t)[6:]] = a
    cls = lambda n: EAL.load_blueprint_class("%s/%s" % (DIR, n))

    def shape(name, mesh, at, mat=None, tags=(), scale=None, show=True):
        a = spawn(M, name, at, folder="Mecanismes", tags=[lieu, *tags]); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset(mesh)); c.set_collision_profile_name("NoCollision"); c.set_visibility(show)
        if mat:
            c.set_material(0, unreal.load_asset(mat))
        if scale:
            a.set_actor_scale3d(scale)
        return a
    def song(name, wave, at, vol, far, tags=()):
        a = spawn(unreal.AmbientSound, name, at, folder="Sons", tags=[lieu, *tags]); c = a.audio_component; c.set_sound(unreal.load_asset(snd(wave)))
        for k, v in dict(volume_multiplier=vol, override_attenuation=True, attenuation_overrides=bj.attenuation(far * .1, far * .9)).items():
            c.set_editor_property(k, v)
        return a
    if lieu == "moulin":
        stone, axle, screw = part["moulin_meule"], part["moulin_axe"], part["vis_moulin"]; K = unreal.AttachmentRule.KEEP_WORLD
        stone.attach_to_actor(axle, "", K, K, K, False); screw.set_editor_property("tags", list(screw.tags) + ["corde_vis"])
        x, y, z = SCREW; rope = shape("corde_qui_descend", "/Engine/BasicShapes/Cylinder", ue(x, y, z + 1.64), "/Game/Commun/Matieres/MI_corde", ["corde_vis"], unreal.Vector(.022, .022, .6))
        a = math.radians(SHAFT); c = axle.get_actor_location()
        spawn(cls("BP_Meule"), "meule", c + unreal.Vector(REACH * math.cos(a), REACH * math.sin(a), 100), folder="Mecanismes", tags=[lieu], Texte="Pousser la flèche", Portee=150.0, Actif=True, Axe=axle, Pierre=stone, Vis=screw, Corde=rope, Roule=song("meule_tourne", "meule_boucle", c, .001, 2500), Crie=song("axe_crie", "axe_moulin_boucle", c + unreal.Vector(0, 0, 120), .001, 2000))
        seat = shape("vis_dans_le_pressoir", "/Game/Moulin/Mesh/vis_moulin", ue(*SEAT), tags=["presse:vis"], show=False)
        spawn(cls("BP_Presse"), "presse", ue(SEAT[0], SEAT[1], 1.75), folder="Mecanismes", tags=[lieu], Texte="Serrer la vis", Portee=190.0, Actif=False, Vis=seat, Mouton=part["mouton_pressoir"], Pile=part["scourtins_haut"], Jus=part["jus_moulin"], Huile=part["huile_moulin"])
        for n in ("scourtins_haut",):
            part[n].static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    else:
        for i, tags in JETS.items():
            for t in tags:
                part[t[6:]].set_editor_property("tags", list(part[t[6:]].tags) + ["bassin:%d" % i])
        for i, (n, at, far) in {2: ("bec", (.35, 2.55, .5), 700), 3: ("pilier", (0, -.75, .5), 600), 5: ("abreuvoir", (2.6, -5.45, -.1), 700)}.items():      # one voice for each jet, out of step
            song("filet_" + n, "filet_eau_boucle", ue(*at), .001, far, ["chant:%d" % i]).audio_component.set_editor_property("pitch_multiplier", 1 + .04 * (i - 3))
        song("debord", "bassin_boucle", ue(-2.2, -3.5, .3), .5, 1200)
        spots = enigmes.pieces("source"); lamps = []
        for i, light in REFLETS.items():
            x, y, z = spots["place_lampe_%d" % i]["origine"]; body = shape("lampe_%d" % i, "/Game/Moulin/Mesh/lampe_moulin", ue(x, y, z + .02), show=False)
            flame = shape("flamme_%d" % i, "/Engine/BasicShapes/Plane", ue(x, y, z + .13), "/Game/Maison/Feu/MI_bougie_%d" % (i % 4), ["flamme"], unreal.Vector(.1, .1, .1), False); flame.static_mesh_component.set_editor_property("cast_shadow", False)
            glow = spawn(unreal.PointLight, "lueur_%d" % i, ue(x, y, z + .16), folder="Mecanismes", tags=[lieu]); c = glow.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
            for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, attenuation_radius=600.0, source_radius=1.2, volumetric_scattering_intensity=.6).items():
                c.set_editor_property(k, v)
            c.set_editor_property("intensity", 9.0); c.set_light_color(unreal.LinearColor(1, .58, .24, 1)); c.set_visibility(False)
            lamps.append(spawn(cls("BP_Lampe"), "place_%d" % i, ue(x, y, z + .12), folder="Mecanismes", tags=[lieu], Texte="Poser une lampe", Portee=150.0, Actif=True, Bassins=light, Numero=str(i), Corps=body, Flamme=flame, Lueur=glow))
        water = part["eau_source_1"]; water.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        pools = spawn(cls("BP_Bassins"), "bassins", ue(0, 1, 1), folder="Mecanismes", tags=[lieu], Lampes=lamps, Eau=water)
        if "mariee_loin" in part:
            for n in ("mariee_loin", "mariee_loin_voile", "mariee_pres", "mariee_pres_voile"):
                part[n].static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            spawn(cls("BP_Mariee"), "mariee", ue(0, 0, 0), folder="Mecanismes", tags=[lieu], Bassins=pools, Loin=[part["mariee_loin"], part["mariee_loin_voile"]], Pres=[part["mariee_pres"], part["mariee_pres_voile"]], Places=[ue(x, y, .02) for x, y in PLACES_MARIEE])
