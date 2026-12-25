"""The story in the old house: the fire dies, she comes closer at every flicker of the torch, breathing on the embers brings it back.

build_recit.build()                 makes /Game/Joueur/BP_Feu (after build_joueur and, for her to appear, build_teryel)
build_recit.place(lieu, spawn)      called by build_enigmes.place(): puts it on the hearth of the axxam and gives it the lamps and flames of that level

The words, times and distances are those of game/scripts/recit.gd. The front half (letter, key, knocks, door) is in BP_Couloir, see build_joueur.corridor().
"""
import unreal
import build_joueur as bj
from build_joueur import B, DIR, EAL, SND, V3, blueprint, events, func, ref, snd

TERYEL = "/Game/Teryel/BP_Teryel"
HEARTH = (1.21, 14.68, -.02)                                                 # metres, Blender axes
LOOM, AROUND, BACK = (15.0, -1795.0, -16.0), (-162.0, -1730.0, -16.0), (50.0, -1660.0, 75.0)     # Unreal, cm: behind the loom, beside it, where the player wakes up


def she():
    return EAL.does_asset_exist(TERYEL)


def feu(BI, BJ, BC):
    lady = [("Elle", unreal.load_asset(TERYEL).generated_class(), None)] if she() else []
    bp = blueprint("BP_Feu", BI.generated_class(), [
        ("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None), ("Moment", "int", 0), ("Haleine", "float", 0.0), ("Niveau", "float", 1.0), ("But", "float", 1.0), ("Vitesse", "float", .45),
        ("Depuis", "float", 0.0), ("Approche", "float", 0.0), ("Ou", "Vector", None), ("Lampes", [unreal.Light], None), ("Bases", ["float"], None), ("Petites", [unreal.Light], None), ("Flammes", [unreal.StaticMeshActor], None),
        ("Crepite", unreal.AmbientSound, None), ("Souffle", unreal.AmbientSound, None)] + lady)
    v = lambda p: "(%s %s %s %s)" % ((V3,) + tuple(p))
    play = lambda s, at, vol=1.0, pitch=1.0: '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :PitchMultiplier %s :AttenuationSettings "%s")' % (ref(snd(s)), at, vol, pitch, ref(SND + "/ATT_Piece"))
    say = lambda t, d: '(Couloir::Dire :self $Couloir :Phrase "%s" :Duree %s)' % (t, d)
    wait = lambda t: "(Utilities|FlowControl|Delay %s)" % t
    knows = lambda n: '(Utilities|Array|ContainsItem :TargetArray (Couloir::GetConnait :self $Couloir) :ItemToFind "%s")' % n
    sound = lambda a, x: "(AudioComponent!!Audio|Components|Audio|AdjustVolume :self (Class|AmbientSound|GetAudioComponent :self $%s) :AdjustVolumeDuration 0.3 :AdjustVolumeLevel %s)" % (a, x)
    show = lambda p, g: '(Elle::Montrer :self $Elle :Ou %s :Vers (Transformation|GetActorLocation :self $Joueur) :Geste "%s")' % (p, g) if lady else ""
    hide = "(Elle::Cacher :self $Elle)" if lady else ""
    # the lamps of the hearth follow the level of the fire; the small flames are lit or not
    func(bp, "Eclairer", [("Dt", "float")], """
      (@Niveau (Math|Interpolation|FInterptoConstant $Niveau $But Dt $Vitesse))
      (for i (range (Utilities|Array|Length $Lampes))
        (Rendering|Components|Light|SetIntensity :self (Class|Light|GetLightComponent :self (Utilities|Array|Get(acopy) $Lampes i)) :NewIntensity (* (Utilities|Array|Get(acopy) $Bases i) $Niveau)))
      (for f $Flammes (Rendering|SetActorHiddenInGame :self f :bNewHidden (< $Niveau 0.25)))""")
    func(bp, "Allumer", [("Oui", "bool")], """
      (for l $Petites (Rendering|SetVisibility :self (Class|Light|GetLightComponent :self l) :bNewVisibility Oui))
      (for a (Actor|GetAllActorswithTag :Tag "flamme:lampe_huile_1") (Rendering|SetActorHiddenInGame :self a :bNewHidden (not Oui)))""")
    # one flicker, one step nearer: around the loom, never through it, never closer than an arm
    func(bp, "Avancer", [], """
      (bind j (Transformation|GetActorLocation :self $Joueur))
      (bind (jx jy jz) (Math|Vector|BreakVector j))
      (bind (ox oy oz) (Math|Vector|BreakVector $Ou))
      (bind d (- (%(v)s jx jy -16.0) $Ou))
      (if (< oy -1750.0) (@Ou %(around)s)
      (else (@Ou (+ $Ou (* (Math|Vector|Normalize d) (Math|Float|Clamp(Float) (- (Math|Vector|VectorLength d) 75.0) 0.0 105.0))))))""" % dict(v=V3, around=v(AROUND)))
    events(bp, """
    (event EventTick (DeltaSeconds)
      (if (not (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir)))
        (@Joueur (Actor|GetActorOfClass :ActorClass "%(j)s"))
        (@Couloir (Actor|GetActorOfClass :ActorClass "%(c)s"))
        %(find)s
        (if %(deja)s (@Moment 3))
      (else
        (CallFunction|Eclairer :Dt DeltaSeconds)
        (@Depuis (+ $Depuis DeltaSeconds))
        (if (and (== $Moment 0) %(bracelets)s) (@Moment 1) (CallFunction|Mourant)
        (elif (== $Moment 2)
          (@Approche (+ $Approche DeltaSeconds))
          (@Haleine (Math|Float|Clamp(Float) (+ $Haleine (select $Tenu (/ DeltaSeconds 4.5) (/ DeltaSeconds -9.0))) 0.0 1.0))
          (@But (+ 0.035 (* 0.3 (* $Haleine $Haleine))))
          %(breath)s
          (if (>= $Haleine 1.0) (@Moment 3) (@Actif false) (CallFunction|Ranimer)
          (elif (and (> $Depuis 6.0) (< (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self $Joueur) $Ou)) 100.0)) (@Moment 1) (@Actif false) (CallFunction|Prendre)
          (elif (and (> $Approche 4.2) (> $Depuis 3.0)) (@Approche 0.0) (CallFunction|Coupure)))))))))
    (event Custom|Mourant
      %(w28)s
      (Couloir::SetVitessePorte :self $Couloir :VitessePorte 600.0)
      (Couloir::SetAngleBut :self $Couloir :AngleBut 0.0)
      %(slam)s
      (@Vitesse 0.45)
      (@But 0.035)
      (Couloir::SetNiveau :self $Couloir :Niveau 0.0)
      (Couloir::SetScintille :self $Couloir :Scintille 1.6)
      %(w08)s
      (CallFunction|Allumer :Oui false)
      %(low)s
      %(w14)s
      %(never)s
      (CallFunction|Commencer))
    (event Custom|Commencer
      (@Ou %(loom)s)
      %(weave)s
      (@Vitesse 3.0)
      (@Haleine 0.0)
      (@Depuis 0.0)
      (@Approche 0.0)
      (@Actif true)
      (@Moment 2))
    (event Custom|Coupure
      (Couloir::SetScintille :self $Couloir :Scintille 0.75)
      (@Vitesse 30.0)
      %(tinkle)s
      %(w035)s
      (if (== $Moment 2)
        (CallFunction|Avancer)
        %(wait)s))
    (event Custom|Prendre
      %(grab)s
      %(scream)s
      %(w095)s
      (Couloir::SetNoir :self $Couloir :Noir 1.0)
      (Couloir::SetNoirBut :self $Couloir :NoirBut 1.0)
      (Couloir::SetMessage :self $Couloir :Message "Le feu est mort.")
      %(hide)s
      %(w3)s
      (Transformation|SetActorLocation :self $Joueur :NewLocation %(back)s :bTeleport true)
      (Couloir::SetMessage :self $Couloir :Message "")
      (Couloir::SetNoirBut :self $Couloir :NoirBut 0.0)
      (CallFunction|Commencer))
    (event Custom|Ranimer
      %(mute)s
      %(roar)s
      (@Vitesse 1.4)
      (@But 1.0)
      %(hide)s
      %(whoosh)s
      %(w06)s
      (CallFunction|Allumer :Oui true)
      %(w25)s
      %(gone)s
      %(w25)s
      %(lock)s
      %(w07)s
      %(creak)s
      (Couloir::SetVitessePorte :self $Couloir :VitessePorte 34.0)
      (Couloir::SetAngleBut :self $Couloir :AngleBut 100.0)
      (Couloir::SetNiveau :self $Couloir :Niveau 1.0)
      (Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem "feu_ranime")
      %(leave)s)
    """ % dict(j=DIR + "/BP_Joueur.BP_Joueur_C", c=DIR + "/BP_Couloir.BP_Couloir_C", find='(@Elle (Actor|GetActorOfClass :ActorClass "%s.BP_Teryel_C"))' % TERYEL if lady else "",
               deja=knows("feu_ranime"), bracelets=knows("bracelets"), breath="(AudioComponent!!Audio|Components|Audio|SetVolumeMultiplier :self (Class|AmbientSound|GetAudioComponent :self $Souffle) :NewVolumeMultiplier (select $Tenu 0.6 0.001))",
               slam=play("porte_claque", "(Couloir::GetPorte :self $Couloir)"), low=sound("Crepite", .12), never=say("Le feu ! Ne laisse jamais mourir le feu.", 4), loom=v(LOOM), weave=show("$Ou", "tissage"), wait=show("$Ou", "attente"),
               tinkle=play("bracelets", "(+ $Ou %s)" % v((0, 0, 100)), .5, .8), grab='(Elle::Jouer :self $Elle :Geste "saisie")' if lady else "", scream=play("cri", "$Ou"), hide=hide, back=v(BACK), mute=sound("Souffle", .001), roar=sound("Crepite", 1.0),
               whoosh=play("impact", "(Transformation|GetActorLocation)", .6), gone=say("Elle n'est plus là.", 3), lock=play("serrure", "(Couloir::GetPorte :self $Couloir)", .8), creak=play("porte_grince", "(Couloir::GetPorte :self $Couloir)", .8),
               leave=say("Sors d'ici.", 3), w28=wait(2.8), w08=wait(.8), w14=wait(1.4), w035=wait(.35), w095=wait(.95), w3=wait(3.0), w06=wait(.6), w25=wait(2.5), w07=wait(.7)))
    return bp


def build():
    bj.import_sounds({n: n for n in ("feu_boucle", "impact") if not EAL.does_asset_exist(snd(n))})
    s = unreal.load_asset(snd("feu_boucle")); s.set_editor_property("looping", True); EAL.save_loaded_asset(s, False)
    bp = feu(*(unreal.load_asset("%s/BP_%s" % (DIR, n)) for n in ("Interaction", "Joueur", "Couloir"))); bj.first(bp, .3); B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False)
    unreal.log("GHRIBA recit ok"); return bp


def place(lieu, spawn):
    if lieu != "axxam" or not EAL.does_asset_exist(DIR + "/BP_Feu"):
        return
    ue = lambda x, y, z: unreal.Vector(100 * x, -100 * y, 100 * z)
    every = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); lights = [a for a in every if isinstance(a, unreal.Light)]
    fire = [a for a in lights if a.get_actor_label() in ("foyer", "braises", "douceur_foyer", "douceur_toit")]; assert len(fire) >= 3, [a.get_actor_label() for a in lights]

    def sound(name, vol):
        a = spawn(unreal.AmbientSound, name, ue(*HEARTH), folder="Sons"); c = a.audio_component; c.set_sound(unreal.load_asset(snd(name))); c.set_editor_property("volume_multiplier", vol)
        c.set_editor_property("override_attenuation", True); c.set_editor_property("attenuation_overrides", bj.attenuation(100, 1100)); return a
    spawn(EAL.load_blueprint_class(DIR + "/BP_Feu"), "feu", ue(*HEARTH), folder="Jeu", tags=["axxam", "recit"], Texte="Souffler sur les braises", Portee=190.0, Actif=False, Lampes=fire, Bases=[a.light_component.get_editor_property("intensity") for a in fire],
          Petites=[a for a in lights if a.get_actor_label().startswith("lampe_huile_1")], Flammes=[a for a in every if "flamme:foyer" in [str(t) for t in a.tags]], Crepite=sound("feu_boucle", .8), Souffle=sound("souffle_boucle", .001))
