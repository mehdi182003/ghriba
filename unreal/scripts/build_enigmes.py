"""Puzzles inside Unreal: one Blueprint, BP_Etape, and the table of enigmes.py. Run in the editor (Python).

build()              /Game/Joueur/BP_Etape. After build_joueur.build()
place(lieu, spawn)   puts the steps of a place in the open level; called by build_maison.level()

A step is something to use (it is a BP_Interaction). It asks for things the player knows (Exige), gives others (Donne), speaks (Dit), holds an object up to the eyes with a text (Modele, Page),
shows and hides parts by tag (Montre, Cache) and unlocks doors (Ouvre). What is known lives in BP_Couloir.Connait, so a step already done puts its effects back when its place is loaded again.
"""
import os, sys
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_joueur as bj, enigmes
from build_joueur import B, DIR, EAL, blueprint, events, func, ref, snd

OUVRANT = "/Game/Commun/Jeu/BP_Ouvrant"


def etape(BI, BJ, BC):
    bp = blueprint("BP_Etape", BI.generated_class(), [
        ("Nom", "string", None), ("Apres", ["string"], None), ("Exige", ["string"], None), ("Manque", "string", None), ("Donne", ["string"], None), ("Perd", ["string"], None), ("Dit", "string", None), ("Duree", "float", 4.0),
        ("Page", "string", None), ("Modele", unreal.StaticMesh, None), ("Pose", "Rotator", None), ("Loin", "float", 45.0), ("Montre", ["name"], None), ("Cache", ["name"], None), ("Ouvre", ["name"], None),
        ("Bruit", unreal.SoundBase, None), ("Auto", "bool", False), ("Garder", "bool", False), ("Delai", "float", 0.0), ("Entrouvre", "float", 0.0),
        ("Faite", "bool", False), ("Prete", "bool", False), ("Va", "bool", False), ("Aller", "Vector", None), ("Cap", "float", 0.0), ("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None)])
    root = '(Actor|GetComponentbyClass :self a :ComponentClass "/Script/Engine.SceneComponent")'
    tous = "(for a (Actor|GetAllActorswithTag :Tag t)"
    # every name of a list is known
    for nom, liste in (("VerifierApres", "Apres"), ("VerifierExige", "Exige")):
        func(bp, nom, [], """
      (@Prete true)
      (for f $%s
        (if (not (Utilities|Array|ContainsItem :TargetArray (Couloir::GetConnait :self $Couloir) :ItemToFind f)) (@Prete false)))""" % liste)
    func(bp, "Effets", [], """
      (for t $Montre %(tous)s
        (Rendering|SetVisibility :self %(root)s :bNewVisibility true :bPropagateToChildren true)))
      (for t $Cache %(tous)s
        (Rendering|SetVisibility :self %(root)s :bNewVisibility false :bPropagateToChildren true)
        (Rendering|SetActorHiddenInGame :self a :bNewHidden true)
        (Collision|SetActorEnableCollision :self a :bNewActorEnableCollision false)))
      %(ouvre)s""" % dict(tous=tous, root=root, ouvre='' if not EAL.does_asset_exist(OUVRANT) else """(for t $Ouvre %s
        (Utilities|Casting|CastToBP_Ouvrant :Object a
          (:then
            (Class|BP_Ouvrant|SetVerrou :self _asbp_ouvrant :Verrou false)
            (if (> $Entrouvre 0.0) (Class|BP_Ouvrant|Aller :self _asbp_ouvrant :Part $Entrouvre :Force 0.4))))))""" % tous))
    func(bp, "Lecture", [], """
      (if (not (Utilities|String|IsEmpty $Page))
        (Components|StaticMesh|SetStaticMesh :self (Joueur::GetExamen :self $Joueur) :NewMesh $Modele)
        (Transformation|SetWorldRotation :self (Joueur::GetExamen :self $Joueur) :NewRotation (Math|Rotator|CombineRotators $Pose (Transformation|GetWorldRotation :self (Joueur::GetCamera :self $Joueur))))
        (Joueur::SetLoin :self $Joueur :Loin $Loin)
        (Joueur::SetPage :self $Joueur :Page $Page)
        (Joueur::SetLit :self $Joueur :Lit true))""")
    events(bp, """
    (event EventTick (DeltaSeconds)
      (if (not (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir)))
        (@Joueur (Actor|GetActorOfClass :ActorClass "%(j)s"))
        (@Couloir (Actor|GetActorOfClass :ActorClass "%(c)s"))
        (if (and (SystemLibrary!!Utilities|IsValid $Couloir) (Utilities|Array|ContainsItem :TargetArray (Couloir::GetConnait :self $Couloir) :ItemToFind $Nom))
          (@Faite true)
          (CallFunction|Effets))
      (elif $Faite
        (@Actif $Garder)
        (if $Utilise (@Utilise false) (if $Va (CallFunction|Partir) (else (CallFunction|Lecture))))
      (else
        (CallFunction|VerifierApres)
        (@Actif (and $Prete (not $Auto)))
        (if (and $Prete (or $Auto $Utilise))
          (CallFunction|VerifierExige)
          (if $Prete (@Faite true) (@Utilise false) (CallFunction|Faire)
          (elif $Utilise
            (@Utilise false)
            (Couloir::Dire :self $Couloir :Phrase $Manque :Duree 3.0))))))))
    (event Custom|Partir
      (Couloir::SetNoirBut :self $Couloir :NoirBut 1.0)
      (Couloir::SetOccupe :self $Couloir :Occupe true)
      (Utilities|FlowControl|Delay 1.0)
      (Transformation|SetActorLocation :self $Joueur :NewLocation $Aller :bTeleport true)
      (Couloir::SetRetour :self $Couloir :Retour $Aller)
      (Joueur::SetYaw :self $Joueur :Yaw $Cap)
      (Joueur::SetPitch :self $Joueur :Pitch 0.0)
      (Utilities|FlowControl|Delay 2.6)
      (Transformation|SetActorLocation :self $Joueur :NewLocation $Aller :bTeleport true)
      (Couloir::SetNoirBut :self $Couloir :NoirBut 0.0)
      (Couloir::SetOccupe :self $Couloir :Occupe false))
    (event Custom|Faire
      (@Actif false)
      (Utilities|FlowControl|Delay $Delai)
      (if (SystemLibrary!!Utilities|IsValid $Bruit) (Audio|PlaySoundatLocation :Sound $Bruit :Location (Transformation|GetActorLocation) :AttenuationSettings "%(att)s"))
      (Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem $Nom)
      (for f $Donne (Utilities|Array|AddUnique :TargetArray (Couloir::GetConnait :self $Couloir) :NewItem f))
      (for f $Perd (Utilities|Array|RemoveItem :TargetArray (Couloir::GetConnait :self $Couloir) :Item f))
      (CallFunction|Lecture)
      (CallFunction|Effets)
      (if (not (Utilities|String|IsEmpty $Dit)) (Couloir::Dire :self $Couloir :Phrase $Dit :Duree $Duree))
      (if $Va (CallFunction|Partir)))""" % dict(j=DIR + "/BP_Joueur.BP_Joueur_C", c=DIR + "/BP_Couloir.BP_Couloir_C", att=ref(bj.SND + "/ATT_Piece")))
    return bp


def build():
    # a step plays its sound once: a loop is imported a second time without its "_boucle", so that it stops
    want = {e["son"].replace("_boucle", ""): e["son"] for l in enigmes.ETAPES for e in enigmes.etapes(l) if e["son"]}
    bj.import_sounds({n: f for n, f in want.items() if not EAL.does_asset_exist(snd(n))})
    BI, BJ, BC = (unreal.load_asset("%s/BP_%s" % (DIR, n)) for n in ("Interaction", "Joueur", "Couloir"))
    bp = bj.first(etape(BI, BJ, BC)); B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False)
    unreal.log("GHRIBA etapes ok"); return bp


def place(lieu, spawn):
    """spawn(cls, name, loc, rot, folder, tags, **properties), as in build_maison.spawner()."""
    cls = EAL.load_blueprint_class(DIR + "/BP_Etape"); names = lambda l: [unreal.Name(x) for x in l]
    steps = list(enigmes.etapes(lieu))
    if lieu != "cuisine" and any("courant" in [str(t) for t in a.tags] for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()):
        steps.append(dict(enigmes.DEFAUTS, pose=(0, 0, 0), nom="courant_" + lieu, ou=(0, 0, 0), auto=True, apres=["courant"], montre=["courant"]))      # the breaker is in the kitchen: a place loaded later has to light up too
    for e in steps:
        x, y, z = e["ou"]
        k = dict(Nom=e["nom"], Texte=e["texte"], Portee=float(e["portee"]), Actif=False, Apres=e["apres"], Exige=e["exige"], Manque=e["manque"], Donne=e["donne"], Perd=e["perd"], Dit=e["dit"], Duree=float(e["duree"]), Page=e["page"], Loin=float(e["loin"]),
                 Pose=unreal.Rotator(roll=e["pose"][0], pitch=e["pose"][1], yaw=e["pose"][2]), Montre=names(e["montre"]), Cache=names(e["cache"]), Ouvre=names(e["ouvre"]), Auto=e["auto"], Garder=e["garder"], Entrouvre=float(e["entrouvre"]), Delai=float(e["delai"]), Sur=unreal.Name(e["sur"]))
        if e["vers"]:
            l, p, turn = e["vers"]; x1, y1, z1 = enigmes.monde(l, p); k.update(Va=True, Aller=unreal.Vector(100 * x1, -100 * y1, 100 * z1 + 6), Cap=float(-turn))
        if e["modele"]:
            k["Modele"] = unreal.load_asset(e["modele"])
        if e["son"]:
            k["Bruit"] = unreal.load_asset(snd(e["son"].replace("_boucle", "")))
        spawn(cls, "etape_" + e["nom"], unreal.Vector(100 * x, -100 * y, 100 * z), None, "Enigmes", [lieu, "etape"], **k)
        if e["pose_la"]:
            l, n, (x, y, z), turn = e["pose_la"]
            c = spawn(unreal.StaticMeshActor, "pose_" + e["nom"], unreal.Vector(100 * x, -100 * y, 100 * z), unreal.Rotator(yaw=-turn), "Enigmes", [lieu, "pose:" + e["nom"]]).static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset("/Game/%s/Mesh/%s" % (enigmes.DOSSIERS[l], n))); c.set_collision_profile_name("NoCollision"); c.set_visibility(False)
        for n, turn in e["tourne"]:                                          # a hand of the clock: its copy, already turned, takes its place (degrees, clockwise for who looks at it)
            old = next(a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if "piece:" + n in [str(t) for t in a.tags]).get_component_by_class(unreal.StaticMeshComponent)
            ax, ay, az = enigmes.piece(lieu, n)["axe"]; T = old.get_world_transform(); L = unreal.MathLibrary
            c = spawn(unreal.StaticMeshActor, "tourne_" + n, T.translation, L.compose_rotators(T.rotation.rotator(), L.rotator_from_axis_and_angle(unreal.Vector(ax, -ay, az), turn)), "Enigmes", [lieu, "pose:" + e["nom"]]).static_mesh_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(old.static_mesh); c.set_collision_profile_name("NoCollision"); c.set_visibility(False)
    lock, away = ({"piece:" + n for n in D.get(lieu, ())} for D in (enigmes.VERROUS, enigmes.ABSENTS))
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        t = {str(x) for x in a.tags}
        if t & lock and a.get_class().get_name() == "BP_Ouvrant_C":
            a.set_editor_property("Verrou", True)
        if t & away:
            a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False)
    import build_mecanismes, build_recit, build_traque
    build_recit.place(lieu, spawn); build_mecanismes.place(lieu, spawn); build_traque.place(lieu, spawn)
