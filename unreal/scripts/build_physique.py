"""Doors, drawers and loose objects: what the hand can open, take, turn over, put back and throw. Run in the editor (Python).

build()        /Game/Commun/Jeu: sounds (run sons_chocs.py first), physical materials, BP_Chocs, BP_Libre, BP_Ouvrant. After build_joueur.interaction(), before build_joueur.player()
viser(bp)      rewrites "Chercher" in the player: a ray first, then the points without geometry; neither goes through a wall
run()          build() on the BP_Interaction that already exists

BP_Ouvrant   E tapped: opens or closes with its own weight. E held: the mouse pulls it, slowly and without a sound. Verrou: it rattles. From another Blueprint: Aller(Part 0..1, Force 1 = normal), Forcer() bursts it open in 0.4 s.
BP_Libre     asleep until touched. E takes it, E puts it down where one looks, click throws it, right click turns it over. Too big or too heavy: E pushes it. Suspendu: swings when brushed.
BP_Chocs     one per game, made by the first part that needs it: sounds by material; a loud one is told to BP_Couloir (Bruit: where, BruitForce: heard from how many cm; 400 light, 900 loud, 1600 crash).
Lengths in centimetres, masses in kilograms. Axe, Course, Glisse, Masse, Son, Suspendu are set by build_maison.level().
"""
import importlib, json, os, sys
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_joueur as bj
from build_joueur import ActorTools, B, EAL, AT, ROOT, SND, SIN, attenuation, events, pressed, ref

JEU, SONS = "/Game/Commun/Jeu", "/Game/Commun/Jeu/Sons"
WAV = os.path.join(ROOT, "build/unreal/sons")
CLS = lambda n: "%s/%s.%s_C" % (JEU, n, n)

# nodes made without searching for their name (see build_joueur.direct)
_E = "/Script/Engine."
bj.DIRECT.update({"Physics|SetSimulatePhysics": _E + "PrimitiveComponent:SetSimulatePhysics", "Physics|IsSimulatingPhysics": _E + "PrimitiveComponent:IsSimulatingPhysics", "Physics|IsAnyRigidBodyAwake": _E + "PrimitiveComponent:IsAnyRigidBodyAwake",
                  "Physics|WakeRigidBody": _E + "PrimitiveComponent:WakeRigidBody", "Physics|PutRigidBodytoSleep": _E + "PrimitiveComponent:PutRigidBodyToSleep", "Physics|SetPhysicsLinearVelocity": _E + "PrimitiveComponent:SetPhysicsLinearVelocity",
                  "Physics|SetPhysicalMaterialOverride": _E + "PrimitiveComponent:SetPhysMaterialOverride", "Physics|SetUseCCD": _E + "PrimitiveComponent:SetUseCCD", "Collision|SetCollisionEnabled": _E + "PrimitiveComponent:SetCollisionEnabled",
                  "Collision|SetCollisionResponsetoChannel": _E + "PrimitiveComponent:SetCollisionResponseToChannel", "Collision|GetComponentBounds": _E + "KismetSystemLibrary:GetComponentBounds", "Collision|LineTraceByChannel": _E + "KismetSystemLibrary:LineTraceSingle",
                  "Collision|BreakHitResult": _E + "GameplayStatics:BreakHitResult", "Utilities|Time|GetGameTimeinSeconds": _E + "KismetSystemLibrary:GetGameTimeInSeconds", "Actor|Tick|SetActorTickInterval": _E + "Actor:SetActorTickInterval",
                  "Actor|ActorHasTag": _E + "Actor:ActorHasTag", "Actor|GetAttachParentActor": _E + "Actor:GetAttachParentActor", "Transformation|GetVelocity": _E + "Actor:GetVelocity", "Transformation|SetWorldLocationAndRotation": _E + "SceneComponent:K2_SetWorldLocationAndRotation",
                  "Transformation|SetRelativeLocationAndRotation": _E + "SceneComponent:K2_SetRelativeLocationAndRotation", "Transformation|SetWorldRotation": _E + "SceneComponent:K2_SetWorldRotation", "Game|Player|GetInputMouseDelta": _E + "PlayerController:GetInputMouseDelta",
                  "Math|Vector|RotatorfromAxisandAngle": _E + "KismetMathLibrary:RotatorFromAxisAndAngle", "Math|Vector|RotateVector": _E + "KismetMathLibrary:GreaterGreater_VectorRotator", "Math|Vector|UnrotateVector": _E + "KismetMathLibrary:LessLess_VectorRotator",
                  "Math|Rotator|CombineRotators": _E + "KismetMathLibrary:ComposeRotators", "Math|Vector|VectorLength": _E + "KismetMathLibrary:VSize", "Math|Vector|VectorLengthXY": _E + "KismetMathLibrary:VSizeXY", "Math|Vector|Normalize": _E + "KismetMathLibrary:Normal",
                  "Math|Vector|DotProduct": _E + "KismetMathLibrary:Dot_VectorVector", "Math|Vector|CrossProduct": _E + "KismetMathLibrary:Cross_VectorVector", "Math|Float|Sqrt": _E + "KismetMathLibrary:Sqrt", "Math|Float|Power": _E + "KismetMathLibrary:MultiplyMultiply_FloatFloat",
                  "Math|Interpolation|RInterpTo": _E + "KismetMathLibrary:RInterpTo", "Math|Interpolation|VInterpTo": _E + "KismetMathLibrary:VInterpTo", "Math|Random|RandomFloatinRange": _E + "KismetMathLibrary:RandomFloatInRange", "Math|Integer|SelectInt": _E + "KismetMathLibrary:SelectInt"})

# order of sons_chocs.FAMILIES: friction, restitution, loop of a hinge, loop of a slide
FAMILY = dict(bois=(.45, .25, "grince_bois", "glisse_bois"), bois_creux=(.42, .28, "grince_bois", "glisse_bois"), metal=(.35, .18, "grince_metal", "glisse_metal"), tole=(.35, .25, "grince_metal", "glisse_metal"), argent=(.30, .30, "grince_metal", "glisse_metal"),
              verre=(.35, .20, "grince_metal", "glisse_bois"), porcelaine=(.35, .15, "glisse_pierre", "glisse_pierre"), terre_cuite=(.50, .10, "glisse_pierre", "glisse_pierre"), pierre=(.65, .10, "glisse_pierre", "glisse_pierre"), plastique=(.35, .40, "glisse_bois", "glisse_bois"),
              terre=(.80, .0, "glisse_pierre", "glisse_pierre"), tissu=(.75, .02, "glisse_tissu", "glisse_tissu"), papier=(.50, .05, "glisse_tissu", "glisse_tissu"), cuir=(.60, .15, "glisse_tissu", "glisse_tissu"), os=(.40, .30, "grince_bois", "glisse_bois"),
              vegetal=(.60, .10, "grince_bois", "glisse_tissu"), grain=(.75, .0, "glisse_tissu", "glisse_tissu"), eau=(.60, .0, "glisse_tissu", "glisse_tissu"))
SOFT = ("terre", "tissu", "papier", "cuir", "os", "vegetal", "grain", "eau")
# every word of the "son" column of pieces.json -> family
WORDS = {"bois": ["", "bois", "bois et verre", "bois léger", "bois plein"], "bois_creux": ["bois creux", "bois creux et verre"], "metal": ["cuivre", "fer", "fil d'acier", "fonte", "laiton", "metal", "métal", "métal et bois", "métal plein"],
         "tole": ["aluminium", "fer-blanc", "fer-blanc plein", "metal creux", "metal leger", "métal creux", "métal émaillé", "métal léger", "tôle", "tôle émaillée", "zinc"], "argent": ["argent", "chaîne", "perles"], "verre": ["verre"],
         "porcelaine": ["carrelage", "céramique", "porcelaine", "porcelaine cassée"], "terre_cuite": ["terre cuite"], "pierre": ["carreau de ciment", "ciment", "gravats", "pierre", "plâtre"], "plastique": ["cire", "plastique", "savon"], "terre": ["boue", "braise", "terre"],
         "tissu": ["corde", "mou", "tissu", "tissu mouillé", "toile", "toile cirée"], "papier": ["carton", "papier"], "cuir": ["caoutchouc", "cuir", "fruit", "légumes", "pain"], "os": ["oeuf", "œuf", "os", "pain dur"],
         "vegetal": ["feuillage", "feuilles", "mousse", "paille", "plante", "roseaux", "vannerie", "végétal"], "grain": ["grain", "gravier", "sac de grain"], "eau": ["eau", "huile"]}
# parts fixed to another moving part: carrier, part, True when both move as one (the hand then opens the carrier)
RIDERS = [("buffet_cuisine_tiroir_g", "couverts_tiroir", True), ("commode_tiroir_hg", "mercerie", True), ("refrigerateur_porte", "oeufs", True), ("refrigerateur_porte", "refrigerateur_volet", False), ("armoire_porte_c", "glace_armoire", True),
          ("porte_salle_eau", "griffures_porte", True), ("porte_cour", "verrou_cour_haut", False), ("porte_cour", "verrou_cour_bas", False)]


# for the CharacterMovement of the player: by default Unreal pushes a chair with 75 kN and it crosses the room
PUSH = dict(push_force_scaled_to_mass=True, initial_push_force_factor=40.0, push_force_factor=900.0, touch_force_factor=0.0, repulsion_force=0.0, standing_downward_force_scale=0.3)


# ------------------------------------------------------------------ sounds and physical materials
def sounds():
    """Imports the .wav that changed."""
    out = {}
    for f in sorted(os.listdir(WAV)):
        if not f.endswith(".wav"):
            continue
        n = f[:-4]; p = "%s/S_%s" % (SONS, n); at = str(int(os.path.getmtime(os.path.join(WAV, f)))); s = unreal.load_asset(p) if EAL.does_asset_exist(p) else None; out[n] = p
        if s and EAL.get_metadata_tag(s, "Ghriba") == at:
            continue
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(WAV, f), destination_path=SONS, destination_name="S_" + n, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        AT.import_asset_tasks([t]); s = unreal.load_asset(p); assert isinstance(s, unreal.SoundWave), "sound not imported: " + n
        s.set_editor_property("looping", n.endswith("_boucle")); EAL.set_metadata_tag(s, "Ghriba", at); EAL.save_loaded_asset(s, False)
    p = SONS + "/ATT_Objet"; a = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("ATT_Objet", SONS, unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    a.set_editor_property("attenuation", attenuation(80, 1300, .25)); EAL.save_loaded_asset(a, False)
    return out


def physicals():
    out = []
    for n, (mu, e, _, _) in FAMILY.items():
        p = "%s/Matieres/PM_%s" % (JEU, n); m = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("PM_" + n, JEU + "/Matieres", unreal.PhysicalMaterial, unreal.PhysicalMaterialFactoryNew())
        for k, v in dict(friction=mu, static_friction=mu * 1.2, restitution=e, sleep_linear_velocity_threshold=2.0, sleep_angular_velocity_threshold=.12, sleep_counter_threshold=8).items():
            m.set_editor_property(k, v)
        EAL.save_loaded_asset(m, False); out.append(m)
    return out


# ------------------------------------------------------------------ Blueprints
W = dict(V3="Math|Vector|MakeVector", ROT="Math|Rotator|MakeRotator", SIN=SIN, AXIS="Math|Vector|RotatorfromAxisandAngle", TURN="Math|Vector|RotateVector", BACK="Math|Vector|UnrotateVector", BOTH="Math|Rotator|CombineRotators", LEN="Math|Vector|VectorLength", FLAT="Math|Vector|VectorLengthXY",
         DOT="Math|Vector|DotProduct", UNIT="Math|Vector|Normalize", MIN="Math|Float|Min(Float)", MAX="Math|Float|Max(Float)", CLAMP="Math|Float|Clamp(Float)", ABS="Math|Float|Absolute(Float)", SQRT="Math|Float|Sqrt", POW="Math|Float|Power", FTO="Math|Interpolation|FInterpTo", VTO="Math|Interpolation|VInterpTo",
         RTO="Math|Interpolation|RInterpTo", VALID="SystemLibrary!!Utilities|IsValid", BOUNDS="Collision|GetComponentBounds", NOW="(Utilities|Time|GetGameTimeinSeconds)", ME="(Game|GetPlayerPawn 0)", PC="(Game|GetPlayerController 0)", ICI="(Transformation|GetWorldLocation :self $Piece)",
         TOURNE="(Transformation|GetWorldRotation :self $Piece)", RACINE="(Variables|Transformation|GetRootComponent)", RAND="Math|Random|RandomFloatinRange", NTH="Utilities|Array|Get(acopy)", PACE="Actor|Tick|SetActorTickInterval", KEEP=':LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld"',
         ATT=ref(SONS + "/ATT_Objet"), CHOCS=CLS("BP_Chocs"), OEIL='(Actor|GetComponentbyClass :self (Game|GetPlayerPawn 0) :ComponentClass "/Script/Engine.CameraComponent")')
T = lambda s, **k: s.format(**W, **k)


def blueprint(folder, *a):
    """build_joueur.blueprint in another folder."""
    old, bj.DIR = bj.DIR, folder
    try:
        return bj.blueprint(*a)
    finally:
        bj.DIR = old


TODO = []


def func(bp, name, params, body):
    TODO.append((bp, name, params, body))


def written():
    """Writes the functions put aside by func(): all of them exist before the first is written, so they can call one another."""
    for bp, name, params, _ in TODO:
        g = B.add_function_graph(bp, name); have = [q.name for n in B.find_nodes(g, entry_points_only=True) for q in B._get_node_info(n).output_pins]
        for n, t in params:
            if n not in have:
                B.add_function_param(g, n, t, True) if isinstance(t, str) else B.add_object_function_param(g, n, t.static_class(), True)
    for bp in {id(x[0]): x[0] for x in TODO}.values():
        B.compile_blueprint(bp)
    todo, TODO[:], bad = list(TODO), [], []
    for x in todo:
        try:
            bj.func(*x)
        except Exception as e:
            bad.append("%s.%s: %s" % (x[0].get_name(), x[1], e))
    if bad:
        raise RuntimeError("\n".join(bad))


def parts_of(bp):
    return {c.get_name().replace("_GEN_VARIABLE", ""): c for c in ActorTools.get_components(B.get_default_object(bp))}


def object_types(bp, name, values):
    """Array of object types: the tool cannot name that kind of variable, so its type is copied from a pin."""
    if name not in B.list_variables(bp):
        g = B.get_graph(bp, "EventGraph"); n = B.create_node(g, "Collision|ComponentOverlapActors", unreal.IntPoint(0, -900))
        pin = next(B._resolve_pin(q.pin_id) for q in B._get_node_info(n).input_pins if q.name == "ObjectTypes")
        assert unreal.BlueprintEditorLibrary.add_member_variable(bp, name, pin.get_pin_type()); B.delete_node(n); blueprint_changed(bp)
    B.compile_blueprint(bp); B.get_default_object(bp).set_editor_property(name, values)


def blueprint_changed(bp):
    from editor_toolset.toolsets import blueprint as m
    m._BlueprintCache.invalidate(bp)


def chocs(files, pm):
    """The sounds of the objects. A loud one is written in BP_Couloir (Bruit, BruitForce: how far it is heard, in cm) for the one who hunts."""
    F = list(FAMILY); BC = unreal.load_asset(bj.DIR + "/BP_Couloir"); told = bool(BC) and {"Bruit", "BruitForce"} <= set(B.list_variables(BC))
    bp = blueprint(JEU, "BP_Chocs", unreal.Actor, [
        ("Noms", ["string"], None), ("Vers", ["int"], None), ("Sons", [unreal.SoundBase], None), ("Boucles", [unreal.SoundBase], None), ("Prises", [unreal.SoundBase], None), ("Loquets", [unreal.SoundBase], None), ("Declics", [unreal.SoundBase], None), ("Physiques", [unreal.PhysicalMaterial], None),
        ("Reserve", "float", 6.0), ("Dernier", "float", 0.0), ("Lieu", "Vector", None), ("Portee", "float", 0.0), ("Nombre", "int", 0)] + ([("Couloir", BC.generated_class(), None)] if told else []), [(unreal.PointLightComponent, "Veilleuse")])
    # at most twelve sounds a second, six at once: a shelf that falls does not saturate
    func(bp, "Choc", [("F", "int"), ("Ou", "Vector"), ("Force", "float"), ("Ton", "float")], T("""
      (@Reserve ({MIN} 6.0 (+ $Reserve (* 12.0 (- {NOW} $Dernier)))))
      (@Dernier {NOW})
      (if (>= $Reserve 1.0)
        (@Reserve (- $Reserve 1.0))
        (@Nombre (+ $Nombre 1))
        (Audio|PlaySoundatLocation :Sound ({NTH} $Sons (+ (* F 6) (+ (Math|Integer|SelectInt :A 3 :B 0 :bPickA (> Force 0.4)) (Math|Random|RandomIntegerinRange 0 2)))) :Location Ou
          :VolumeMultiplier (select (> Force 0.4) (+ 0.35 (* 0.65 Force)) (+ 0.06 (* 2.35 Force))) :PitchMultiplier (* Ton ({RAND} 0.94 1.06)) :AttenuationSettings "{ATT}"))
      (if (> Force 0.25)
        (@Lieu Ou)
        (@Portee (+ 400.0 (* 1600.0 (- Force 0.25)))){dit})""", dit="" if not told else T("""
        (if (not ({VALID} $Couloir)) (@Couloir (Actor|GetActorOfClass :ActorClass "{couloir}")))
        (if ({VALID} $Couloir)
          (if (< (Couloir::GetBruitForce :self $Couloir) $Portee)
            (Couloir::SetBruit :self $Couloir :Bruit Ou)
            (Couloir::SetBruitForce :self $Couloir :BruitForce $Portee)))""", couloir=ref(bj.DIR + "/BP_Couloir") + "_C"))); written()
    for n in ("BruitLieu", "BruitForce", "BruitTemps"):                      # from an older version
        if n in B.list_variables(bp):
            B.remove_variable(bp, n)
    d = B.get_default_object(bp); snd = lambda n: unreal.load_asset(files[n]); words = [(w, i) for i, f in enumerate(F) for w in WORDS[f]]
    words.sort(key=lambda x: x[0] != "")                                     # "" first: an unknown word falls on it
    for k, v in dict(Noms=[w for w, _ in words], Vers=[i for _, i in words], Physiques=pm, Sons=[snd("choc_%s%s_%d" % (f, "_fort" * (s and f not in SOFT), i)) for f in F for s in (0, 1) for i in (1, 2, 3)], Boucles=[snd(n + "_boucle") for f in F for n in FAMILY[f][2:]],
                     Prises=[snd("prise_%d" % i) for i in (1, 2, 3)], Loquets=[snd("loquet_%d" % i) for i in (1, 2)], Declics=[snd("declic_%d" % i) for i in (1, 2)]).items():
        d.set_editor_property(k, v)
    c = parts_of(bp)["Veilleuse"]                                            # one small lamp for the object held in the hand: the torch passes beside it
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=.6, attenuation_radius=110.0, source_radius=6.0, cast_shadows=False, visible=False, volumetric_scattering_intensity=0.0, affects_world=True).items():
        c.set_editor_property(k, v)
    c.set_light_color(unreal.LinearColor(1, .84, .62, 1))
    B.compile_blueprint(bp); return bp


# finds or makes the one BP_Chocs, then the family of this part
REGLER = """
      (if (not ({VALID} $Regie))
        (@Regie (Actor|GetActorOfClass :ActorClass "{CHOCS}"))
        (if (not ({VALID} $Regie))
          (Game|SpawnActorfromClass :Class "{CHOCS}" :SpawnTransform (Math|Transform|MakeTransform))
          (@Regie (Actor|GetActorOfClass :ActorClass "{CHOCS}"))))
      (@Fam ({NTH} (Regie::GetVers :self $Regie) (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem (Regie::GetNoms :self $Regie) $Son))))
      (@Ton ({CLAMP} ({POW} (+ $Masse 0.2) -0.10) 0.72 1.2))
      (Physics|SetPhysicalMaterialOverride :self $Piece :NewPhysMaterial ({NTH} (Regie::GetPhysiques :self $Regie) $Fam))"""
# far from the player a resting part only looks around two or three times a second
REPOS = "({PACE} :TickInterval (select (< ({LEN} (- (Transformation|GetActorLocation) (Transformation|GetActorLocation :self {ME}))) 420.0) 0.045 0.4))"


def libre(BI, BR):
    bp = blueprint(JEU, "BP_Libre", BI.generated_class(), [
        ("Masse", "float", 1.0), ("Son", "string", None), ("Suspendu", "bool", False), ("Nom", "string", None),
        ("Etat", "int", 0), ("Pret", "bool", False), ("Regie", BR.generated_class(), None), ("Fam", "int", 0), ("Ton", "float", 1.0), ("Rayon", "float", 0.0), ("Mince", "float", 0.0), ("Moyen", "float", 0.0), ("Bas", "float", 0.0),
        ("Prenable", "bool", True), ("Inerte", "bool", False), ("Etoffe", "bool", False), ("Pendule", "bool", False), ("Passe", "bool", False), ("Depart", "Vector", None), ("Repos", "Rotator", None), ("Centre", "Vector", None), ("Depuis", "float", 0.0),
        ("Oeil", unreal.SceneComponent, None), ("Suit", "Rotator", None), ("Rel", "Rotator", None), ("RelBut", "Rotator", None), ("Vue", "float", 0.0), ("Recul", "float", 100.0), ("But", "Vector", None), ("Tourne", "Rotator", None),
        ("Pivot", "Vector", None), ("Longueur", "float", 50.0), ("Angle", "Vector", None), ("Elan", "Vector", None), ("Frole", "float", -10.0), ("Choque", "float", -10.0), ("Dernier", "float", 0.0), ("Chocs", "int", 0)], [(unreal.StaticMeshComponent, "Piece")])
    object_types(bp, "Types", [unreal.ObjectTypeQuery.ECC_PHYSICS_BODY])
    c = parts_of(bp)["Piece"]; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_profile_name("PhysicsActor"); c.set_editor_property("generate_overlap_events", False); c.set_editor_property("can_ever_affect_navigation", False)
    b = c.get_editor_property("body_instance")
    for k, v in dict(simulate_physics=False, start_awake=False, notify_rigid_body_collision=True, linear_damping=.08, angular_damping=.9).items():
        b.set_editor_property(k, v)
    c.set_editor_property("body_instance", b); c.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO); B.get_default_object(bp).set_editor_property("Portee", 165.0)
    pawn = '(Collision|SetCollisionResponsetoChannel :self $Piece :Channel "ECC_Pawn" :NewResponse "ECR_%s")'

    func(bp, "Preparer", [], T("""
      (@Pret true)""" + REGLER + """
      (bind (o e r) ({BOUNDS} $Piece))
      (@Rayon ({LEN} e))
      (@Mince ({MIN} (.x e) ({MIN} (.y e) (.z e))))
      (@Moyen (- (- (+ (.x e) (+ (.y e) (.z e))) $Mince) ({MAX} (.x e) ({MAX} (.y e) (.z e)))))
      (@Depart {ICI})
      (@Repos {TOURNE})
      (@Bas (- (.z $Depart) (- (.z o) (.z e))))
      (@Centre ({BACK} (- o $Depart) $Repos))
      (@Prenable (and (<= $Masse 8.0) (or (< $Rayon 32.0) (and (< $Mince 14.0) (and (< $Moyen 26.0) (< $Rayon 75.0))))))
      (@Etoffe (and (== $Fam {tissu}) (> $Rayon 60.0)))
      (@Pendule (or $Suspendu (and $Etoffe (> (.z e) 25.0))))
      (if $Pendule
        (@Pivot (select $Suspendu $Depart (+ o ({V3} 0.0 0.0 (.z e)))))
        (@Longueur ({MAX} 15.0 (* 1.3 (- (.z $Pivot) (.z o)))))
        (if (Utilities|String|IsEmpty $Texte) (@Texte (Utilities|String|Append "Toucher " $Nom)))
        {passe}
      (elif $Etoffe
        (@Actif false)
        (@Inerte true)
      (else
        (if (Utilities|String|IsEmpty $Texte) (@Texte (Utilities|String|Append (select $Prenable "Prendre " "Pousser ") $Nom)))
        (if (< $Rayon 12.0) {passe})
        (Physics|SetMassOverrideinKg :self $Piece :MassInKg ({MAX} $Masse 0.02) :bOverrideMass true)
        (Physics|SetSimulatePhysics :self $Piece :bSimulate (<= $Masse 25.0))
        (Physics|SetMaxDepenetrationVelocity :self $Piece :InMaxDepenetrationVelocity 90.0)
        (if (Physics|IsSimulatingPhysics :self $Piece)
          (Physics|PutRigidBodytoSleep :self $Piece)
          (else (@Inerte true))))))""", tissu=list(FAMILY).index("tissu"), passe=pawn % "Ignore"))
    # asleep, or moving by itself: the actor follows its body, which the engine takes off the actor as soon as it is simulated
    func(bp, "Vivre", [], T("""
      (if $Utilise
        (@Utilise false)
        (if $Prenable (CallFunction|Prendre) (else (CallFunction|Pousser)))
      (elif (and (not $Inerte) (and (Physics|IsSimulatingPhysics :self $Piece) (Physics|IsAnyRigidBodyAwake :self $Piece)))
        (if (== $Etat 0)
          (@Etat 1)
          (@Depuis {NOW})
          ({PACE} :TickInterval 0.0))
        (Transformation|SetActorLocation :NewLocation {ICI})
        (if (and $Passe (> (- {NOW} $Depuis) 0.6))
          (@Passe false)
          {bloque})
        (if (< (.z {ICI}) (- (.z $Depart) 2500.0))
          (Physics|SetPhysicsLinearVelocity :self $Piece :NewVel ({V3} 0.0 0.0 0.0))
          (Transformation|SetWorldLocationAndRotation :self $Piece :NewLocation $Depart :NewRotation $Repos :bTeleport true))
      (else
        (if (== $Etat 1) (@Etat 0) (Physics|SetUseCCD :self $Piece :InUseCCD false))
        {repos})))""", bloque=pawn % "Block", repos=T(REPOS)))
    func(bp, "Prendre", [], T("""
      (@Oeil {OEIL})
      (@Suit (Transformation|GetWorldRotation :self $Oeil))
      (@Rel ({BOTH} {TOURNE} ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (- 0.0 (.yaw $Suit)))))
      (@RelBut ({BOTH} $Repos ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (- 0.0 (.yaw $Suit)))))
      (Physics|SetSimulatePhysics :self $Piece :bSimulate false)
      (Collision|SetCollisionEnabled :self $Piece :NewType "NoCollision")
      (Transformation|DetachFromActor {KEEP})
      (bind (voisins trouve) (Collision|SphereOverlapActors :SpherePos {ICI} :SphereRadius (+ $Rayon 4.0) :ObjectTypes $Types))
      (for v voisins
        (Physics|WakeRigidBody :self (Actor|GetComponentbyClass :self v :ComponentClass "/Script/Engine.StaticMeshComponent")))
      (@Etat 2)
      (@Garde true)
      (@Vue 0.0)
      (@Recul 100.0)
      (@Texte "Poser      [Clic]  Lancer      [Clic droit]  Examiner")
      (Actor|Tick|AddTickPrerequisiteActor :PrerequisiteActor {ME})
      ({PACE} :TickInterval 0.0)
      (Audio|PlaySoundatLocation :Sound (Utilities|Array|RandomArrayItem (Regie::GetPrises :self $Regie)) :Location {ICI} :VolumeMultiplier 0.35 :AttenuationSettings "{ATT}")
      (Rendering|SetVisibility :self (Regie::GetVeilleuse :self $Regie) :bNewVisibility true)"""))
    # puts the body (and the actor with it) so that the middle of the object is at Ou
    func(bp, "Tenir", [("Ou", "Vector"), ("Comment", "Rotator")], T("""
      (Transformation|SetActorLocation :NewLocation (- Ou ({TURN} $Centre Comment)))
      (Transformation|SetWorldLocationAndRotation :self $Piece :NewLocation (- Ou ({TURN} $Centre Comment)) :NewRotation Comment)"""))
    # in the hand: low on the right, late by its weight; right click brings it to the eyes and the mouse turns it
    droit = '(or (Game|Player|IsInputKeyDown :self pc :Key "RightMouseButton") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_RightShoulder"))'
    func(bp, "Porter", [("Dt", "float")], T("""
      (bind pc {PC})
      (bind cam (Transformation|GetWorldLocation :self $Oeil))
      (@Souris {droit})
      (@Suit ({RTO} $Suit (Transformation|GetWorldRotation :self $Oeil) Dt (/ 17.0 (+ 1.0 (* 0.22 $Masse)))))
      (@Vue ({FTO} $Vue (select $Souris 1.0 0.0) Dt 9.0))
      (bind loin ({CLAMP} (+ 26.0 (* 1.05 $Rayon)) 34.0 78.0))
      (bind pres ({CLAMP} (* 2.5 $Rayon) 19.0 72.0))
      (bind ou (Math|Vector|Lerp(Vector) ({V3} loin (* loin 0.40) (* loin -0.33)) ({V3} pres 0.0 0.0) $Vue))
      (bind vers ({TURN} ou $Suit))
      (bind (h touche) (Collision|LineTraceByChannel :Start cam :End (+ cam (* vers (+ 1.0 (/ (* 0.8 $Rayon) ({LEN} ou)))))))
      (bind (bloque dedans temps distance) (Collision|BreakHitResult h))
      (@Recul ({FTO} $Recul (select touche ({MAX} 9.0 (- distance (* 0.8 $Rayon))) ({LEN} ou)) Dt 14.0))
      (if $Souris
        (bind (dx dy) (Game|Player|GetInputMouseDelta :self pc))
        (bind (sx sy) (Game|Player|GetInputAnalogStickState :self pc :WhichStick "CRS_RightStick"))
        (bind suivi ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (.yaw $Suit)))
        (@Tourne ({BOTH} ({BOTH} $Rel suivi) ({BOTH} ({AXIS} ({V3} 0.0 0.0 1.0) (- (* dx -3.0) (* sx (* Dt 160.0)))) ({AXIS} (Transformation|GetRightVector :self $Oeil) (- (* dy -3.0) (* sy (* Dt 160.0)))))))
        (@Rel ({BOTH} $Tourne ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (- 0.0 (.yaw $Suit)))))
        (else (@Rel ({RTO} $Rel $RelBut Dt 5.0))))
      (CallFunction|Tenir :Ou (+ cam (* ({UNIT} vers) $Recul)) :Comment ({BOTH} $Rel ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (.yaw $Suit))))
      (bind lampe (Regie::GetVeilleuse :self $Regie))
      (Transformation|SetWorldLocation :self lampe :NewLocation (+ (+ cam (* (Transformation|GetForwardVector :self $Oeil) 4.0)) (- (* (Transformation|GetUpVector :self $Oeil) 17.0) (* (Transformation|GetRightVector :self $Oeil) (* 12.0 $Vue)))))
      (Rendering|Components|Light|SetIntensity :self lampe :NewIntensity (* (+ 0.45 (* 0.95 $Vue)) ({POW} (/ pres 30.0) 1.5)))
      (if $Utilise
        (@Utilise false)
        (CallFunction|Viser)
      (elif {jette}
        (if $Inerte (CallFunction|Viser)
          (else (CallFunction|Lacher
            :Vers (+ (+ (* (Transformation|GetForwardVector :self $Oeil) ({CLAMP} (/ 540.0 ({SQRT} (+ 1.0 $Masse))) 150.0 520.0)) ({V3} 0.0 0.0 70.0)) (Transformation|GetVelocity :self {ME}))
            :Vrille ({V3} ({RAND} -160.0 160.0) ({RAND} -160.0 160.0) ({RAND} -90.0 90.0)))))))""", droit=droit, jette=pressed("LeftMouseButton", "Gamepad_RightTrigger")))
    # where it will be put: on what one looks at if it is flat enough, otherwise it drops in front of it
    func(bp, "Viser", [], T("""
      (bind cam (Transformation|GetWorldLocation :self $Oeil))
      (bind devant (Transformation|GetForwardVector :self $Oeil))
      (bind (h touche) (Collision|LineTraceByChannel :Start cam :End (+ cam (* devant 185.0))))
      (bind (bloque dedans temps distance lieu impact normale pente) (Collision|BreakHitResult h))
      (if (and touche (> (.z pente) 0.65))
        (@But (+ impact ({V3} 0.0 0.0 (+ $Bas 0.4))))
        (else (@But (- (+ cam (* devant ({MAX} 12.0 (- (select touche distance 75.0) $Rayon)))) ({TURN} $Centre {TOURNE})))))
      (@Tourne ({BOTH} $RelBut ({ROT} :Roll 0.0 :Pitch 0.0 :Yaw (.yaw $Suit))))
      (@Depuis {NOW})
      (@Souris false)
      (@Etat 3)"""))
    func(bp, "Deposer", [("Dt", "float")], T("""
      (@Rel ({RTO} {TOURNE} $Tourne Dt 13.0))
      (@Pivot ({VTO} {ICI} $But Dt 12.0))
      (Transformation|SetActorLocation :NewLocation $Pivot)
      (Transformation|SetWorldLocationAndRotation :self $Piece :NewLocation $Pivot :NewRotation $Rel)
      (if (or (> (- {NOW} $Depuis) 0.6) (< ({LEN} (- {ICI} $But)) 0.5))
        (Transformation|SetWorldRotation :self $Piece :NewRotation $Tourne)
        (CallFunction|Lacher :Vers ({V3} 0.0 0.0 0.0) :Vrille ({V3} 0.0 0.0 0.0)))"""))
    func(bp, "Lacher", [("Vers", "Vector"), ("Vrille", "Vector")], T("""
      (@Garde false)
      (@Souris false)
      (@Utilise false)
      (@Texte (Utilities|String|Append "Prendre " $Nom))
      (@Depuis {NOW})
      (Rendering|SetVisibility :self (Regie::GetVeilleuse :self $Regie) :bNewVisibility false)
      (Collision|SetCollisionEnabled :self $Piece :NewType "QueryAndPhysics")
      (Actor|Tick|RemoveTickPrerequisiteActor :PrerequisiteActor {ME})
      (if $Inerte (@Etat 0)
        (else
          (@Etat 1)
          (@Passe (>= $Rayon 12.0))
          {passe}
          (Physics|SetSimulatePhysics :self $Piece :bSimulate true)
          (Physics|SetUseCCD :self $Piece :InUseCCD true)
          (Physics|WakeRigidBody :self $Piece)
          (Physics|SetPhysicsLinearVelocity :self $Piece :NewVel Vers)
          (Physics|SetPhysicsAngularVelocityinDegrees :self $Piece :NewAngVel Vrille)))""", passe=pawn % "Ignore"))
    # above 25 kg a part does not move until E is pressed: the engine lets the player push any mass
    func(bp, "Pousser", [], T("""
      (@Oeil {OEIL})
      (bind d (Transformation|GetForwardVector :self $Oeil))
      (if $Inerte
        (@Inerte false)
        (Physics|SetSimulatePhysics :self $Piece :bSimulate true))
      (Physics|WakeRigidBody :self $Piece)
      (Physics|AddImpulse :self $Piece :Impulse (* ({UNIT} ({V3} (.x d) (.y d) 0.12)) (/ 170.0 (+ 1.0 (* 0.07 $Masse)))) :bVelChange true)"""))
    # set down inside a drawer: rides with it until it is taken again
    func(bp, "Accrocher", [("Quoi", unreal.Actor)], T("""
      (if (and (== $Etat 0) (not $Pendule))
        (Physics|SetSimulatePhysics :self $Piece :bSimulate false)
        (Transformation|SetActorLocation :NewLocation {ICI})
        (Transformation|AttachComponentToComponent :self $Piece :Parent {RACINE} {KEEP} :bWeldSimulatedBodies false)
        (Transformation|AttachActorToActor :ParentActor Quoi {KEEP} :bWeldSimulatedBodies false))"""))
    # hung by its origin: a pendulum that the player brushes against. Angle: lean in radians along x and y
    func(bp, "Balancer", [("Dt", "float")], T("""
      (bind v (Transformation|GetVelocity :self {ME}))
      (bind d (- (Transformation|GetActorLocation :self {ME}) $Pivot))
      (bind lourd (+ 1.0 (* 0.06 $Masse)))
      (bind frotte (and (< ({FLAT} d) (+ 34.0 $Moyen)) (> ({FLAT} v) 15.0)))
      (bind tinte (and (or frotte $Utilise) (> (- {NOW} $Frole) 1.1)))
      (if tinte
        (@Frole {NOW})
        (Regie::Choc :self $Regie :F $Fam :Ou (- $Pivot ({V3} 0.0 0.0 $Longueur)) :Force 0.16 :Ton $Ton))
      (if frotte (@Elan (+ $Elan (* v (/ (* Dt 0.011) lourd)))))
      (if $Utilise
        (@Utilise false)
        (@Elan (+ $Elan (* (Transformation|GetActorForwardVector :self {ME}) (/ 1.1 lourd)))))
      (bind raideur (/ 981.0 $Longueur))
      (@Elan (- $Elan (* $Angle (* raideur Dt))))
      (@Elan (* $Elan ({MAX} 0.0 (- 1.0 (* 0.17 (* ({SQRT} raideur) Dt))))))
      (@Angle (+ $Angle (* $Elan Dt)))
      (@Angle ({V3} ({CLAMP} (.x $Angle) -0.7 0.7) ({CLAMP} (.y $Angle) -0.7 0.7) 0.0))
      (if (< (+ ({LEN} $Angle) ({LEN} $Elan)) 0.003)
        {repos}
        (else
          ({PACE} :TickInterval 0.0)
          (@Tourne ({AXIS} ({UNIT} ({V3} (.y $Angle) (- 0.0 (.x $Angle)) 0.0)) (* 57.2958 ({LEN} $Angle))))
          (Transformation|SetWorldLocationAndRotation :self $Piece :NewLocation (+ $Pivot ({TURN} (- $Depart $Pivot) $Tourne)) :NewRotation ({BOTH} $Repos $Tourne))))""", repos=T(REPOS)))
    written(); events(bp, T("""
    (event EventTick (DeltaSeconds)
      (bind dt ({MIN} DeltaSeconds 0.05))
      (if (not $Pret) (CallFunction|Preparer)
      (elif (== $Etat 2) (CallFunction|Porter :Dt dt)
      (elif (== $Etat 3) (CallFunction|Deposer :Dt dt)
      (elif $Pendule (CallFunction|Balancer :Dt dt)
      (else (CallFunction|Vivre)))))))
    (event Collision|EventHit (MyComp Other OtherComp bSelfMoved HitLocation HitNormal NormalImpulse Hit)
      (bind dv (/ ({LEN} NormalImpulse) ({MAX} $Masse 0.02)))
      (if (and (and $Pret (< $Etat 2)) (and (> dv 60.0) (> (- {NOW} $Choque) 0.13)))
        (@Choque {NOW})
        (@Dernier dv)
        (@Chocs (+ $Chocs 1))
        (Regie::Choc :self $Regie :F $Fam :Ou HitLocation :Force ({CLAMP} (* (/ dv 520.0) ({POW} (+ $Masse 0.15) 0.25)) 0.04 1.0) :Ton $Ton)))"""))
    B.compile_blueprint(bp); return bp


def ouvrant(BI, BR, BL):
    bp = blueprint(JEU, "BP_Ouvrant", BI.generated_class(), [
        ("Axe", "Vector", unreal.Vector(0, 0, 1)), ("Course", "float", 90.0), ("Glisse", "bool", False), ("Masse", "float", 5.0), ("Son", "string", None), ("Verrou", "bool", False), ("Ouvre", "string", None), ("Ferme", "string", None),
        ("Etat", "int", 0), ("Pret", "bool", False), ("Regie", BR.generated_class(), None), ("Fam", "int", 0), ("Ton", "float", 1.0), ("Petit", "bool", False), ("Depart", "Vector", None), ("Repos", "Rotator", None), ("Sens", "float", 1.0), ("Fin", "float", 90.0),
        ("Pos", "float", 0.0), ("Vit", "float", 0.0), ("But", "float", 0.0), ("Vmax", "float", 90.0), ("Acc", "float", 200.0), ("Allure", "float", 1.0), ("T", "float", 0.0), ("Vise", "float", 0.0), ("Avant", "float", 0.0), ("Gene", "bool", False), ("Rebond", "bool", False), ("Attend", "float", 0.0), ("Chocs", "int", 0),
        ("Voix", unreal.AudioComponent, None), ("Oeil", unreal.SceneComponent, None), ("Objet", BL.generated_class(), None), ("Meres", ["name"], None), ("Filles", ["name"], None), ("Colles", ["bool"], None)], [(unreal.StaticMeshComponent, "Piece")])
    blueprint(JEU, "BP_Ouvrant", BI.generated_class(), [("Autre", bp.generated_class(), None)])
    object_types(bp, "Types", [unreal.ObjectTypeQuery.ECC_PAWN, unreal.ObjectTypeQuery.ECC_PHYSICS_BODY])
    c = parts_of(bp)["Piece"]; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_profile_name("BlockAllDynamic"); c.set_editor_property("generate_overlap_events", False); c.set_editor_property("can_ever_affect_navigation", False); c.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
    d = B.get_default_object(bp); d.set_editor_property("Portee", 175.0)
    for k, v in dict(Meres=[unreal.Name("piece:" + a) for a, _, _ in RIDERS], Filles=[unreal.Name("piece:" + b) for _, b, _ in RIDERS], Colles=[s for _, _, s in RIDERS]).items():
        d.set_editor_property(k, v)
    F = list(FAMILY)

    func(bp, "Nommer", [], """
      (@Texte (select (> $Pos (* $Fin 0.5)) $Ferme $Ouvre))
      (if (Utilities|String|IsEmpty $Texte)
        (@Texte (select $Petit "Actionner" (select (> $Pos (* $Fin 0.5)) "Fermer" "Ouvrir"))))""")
    # carried by another part; Colle: the hand opens the carrier instead
    func(bp, "Suivre", [("Colle", "bool")], """
      (@Pret false)
      (if Colle (@Actif false))""")
    # the pose is relative to the carrier, so a bolt slides on a door that turns
    func(bp, "Preparer", [], T("""
      (@Pret true)""" + REGLER + """
      (@Depart (.location (Transformation|GetRelativeTransform :self {RACINE})))
      (@Repos (.rotation (Transformation|GetRelativeTransform :self {RACINE})))
      (@Sens (select (< $Course 0.0) -1.0 1.0))
      (@Fin ({MAX} ({ABS} $Course) 0.01))
      (bind duree (* (select (== $Fam {pierre}) 1.6 1.0) (+ 0.35 (* 0.3 ({SQRT} $Masse)))))
      (@Vmax (/ $Fin (* 0.75 duree)))
      (@Acc (/ $Vmax (* 0.30 duree)))
      (@Petit (or (< $Masse 0.25) (and $Glisse (< $Fin 4.0))))
      (CallFunction|Nommer)
      (for i (range 0 {n})
        (if (Actor|ActorHasTag :Tag ({NTH} $Meres i))
          (for a (Actor|GetAllActorswithTag :Tag ({NTH} $Filles i))
            (Transformation|AttachActorToActor :self a :ParentActor self {KEEP} :bWeldSimulatedBodies false)
            (Utilities|Casting|CastToBP_Ouvrant :Object a
              (:then
                (@Autre _asbp_ouvrant)
                (Autre::Suivre :self $Autre :Colle ({NTH} $Colles i)))))))""", n=len(RIDERS), pierre=F.index("pierre")))
    func(bp, "Placer", [("P", "float")], T("""
      (@Pos P)
      (if $Glisse
        (Transformation|SetRelativeLocationAndRotation :self {RACINE} :NewLocation (+ $Depart (* ({TURN} $Axe $Repos) (* P $Sens))) :NewRotation $Repos)
        (else (Transformation|SetRelativeLocationAndRotation :self {RACINE} :NewLocation $Depart :NewRotation ({BOTH} ({AXIS} $Axe (* P $Sens)) $Repos))))"""))
    # one step, taken back when it would go into the player or into something too heavy to be pushed
    func(bp, "Avancer", [("Dt", "float")], T("""
      (@Avant $Pos)
      (@Gene false)
      (CallFunction|Placer :P ({CLAMP} (+ $Pos (* $Vit Dt)) 0.0 $Fin))
      (bind (autour trouve) (Collision|ComponentOverlapActors :Component $Piece :ComponentTransform (Transformation|GetWorldTransform :self $Piece) :ObjectTypes $Types))
      (for a autour
        (Utilities|Casting|CastToPawn :Object a
          (:then
            (if (Pawn|IsPlayerControlled :self _aspawn)
              (bind p (Transformation|GetActorLocation :self _aspawn))
              (bind (bord loin) (Collision|GetClosestPointonCollision :self $Piece :Point p))
              (bind w ({TURN} $Axe (Transformation|GetActorRotation)))
              (bind pousse (* (select $Glisse w (Math|Vector|CrossProduct w (- p (Transformation|GetActorLocation)))) (* $Sens $Vit)))
              (if (or (<= loin 0.0) (> ({DOT} pousse (- p bord)) 0.0)) (@Gene true))))
          (:CastFailed
            (Utilities|Casting|CastToBP_Libre :Object a
              (:then
                (@Objet _asbp_libre)
                (if (not ({VALID} (Actor|GetAttachParentActor :self $Objet)))
                  (Physics|WakeRigidBody :self (Objet::GetPiece :self $Objet))
                  (if (> (Objet::GetMasse :self $Objet) (+ 1.0 (* 0.6 $Masse))) (@Gene true))))))))
      (if $Gene
        (CallFunction|Placer :P $Avant)
        (@Vit 0.0))"""))
    # creak or slide, louder and higher with speed; nothing when it goes slowly
    func(bp, "Chanter", [], T("""
      (bind s (/ ({ABS} $Vit) $Vmax))
      (if (and (and (> s 0.10) (not $Petit)) (not ({VALID} $Voix)))
        (@Voix (Audio|SpawnSoundAttached :Sound ({NTH} (Regie::GetBoucles :self $Regie) (+ (* $Fam 2) (Math|Integer|SelectInt :A 1 :B 0 :bPickA $Glisse))) :AttachToComponent $Piece :VolumeMultiplier 0.01 :StartTime ({RAND} 0.0 2.0) :AttenuationSettings "{ATT}" :bAutoDestroy true)))
      (if ({VALID} $Voix)
        (AudioComponent!!Audio|Components|Audio|SetVolumeMultiplier :self $Voix :NewVolumeMultiplier ({MAX} 0.001 (* (select $Glisse 0.75 0.55) ({CLAMP} (- s 0.10) 0.0 1.2))))
        (AudioComponent!!Audio|Components|Audio|SetPitchMultiplier :self $Voix :NewPitchMultiplier (* $Ton (+ 0.78 (* 0.40 ({CLAMP} s 0.0 1.5))))))"""))
    func(bp, "Taire", [], T("""
      (if ({VALID} $Voix)
        (AudioComponent!!Audio|Components|Audio|FadeOut :self $Voix :FadeOutDuration 0.12 :FadeVolumeLevel 0.0)
        (@Voix))
      (@Vit 0.0)
      (@Etat 0)
      (@Garde false)
      (@Souris false)
      (CallFunction|Nommer)"""))
    bruit = lambda liste, vol: '(Audio|PlaySoundatLocation :Sound (Utilities|Array|RandomArrayItem (Regie::Get%s :self $Regie)) :Location o :VolumeMultiplier %s :PitchMultiplier (* $Ton ({RAND} 0.95 1.05)) :AttenuationSettings "{ATT}")' % (liste, vol)
    # against one of its two ends, at the speed s (1 = its own top speed)
    func(bp, "Heurter", [("S", "float")], T("""
      (bind (o e r) ({BOUNDS} $Piece))
      (@Chocs (+ $Chocs 1))
      (if $Petit """ + bruit("Declics", "0.4") + """
        (else
          (Regie::Choc :self $Regie :F $Fam :Ou o :Force ({CLAMP} (* (* S (select (< $Pos (* $Fin 0.5)) 0.62 0.34)) ({POW} (+ $Masse 0.3) 0.22)) 0.05 1.0) :Ton $Ton)
          (if (and (not $Glisse) (< $Pos (* $Fin 0.5))) """ + bruit("Loquets", "({CLAMP} (* S 0.6) 0.15 0.7)") + """)))"""))
    # what lies in a drawer rides with it
    func(bp, "Ramasser", [], T("""
      (if (and $Glisse (> $Fin 6.0))
        (bind (o e r) ({BOUNDS} $Piece))
        (for a (Actor|GetAllActorswithTag :Tag "libre")
          (bind d (- (Transformation|GetActorLocation :self a) o))
          (if (and (and (< ({ABS} (.x d)) (.x e)) (< ({ABS} (.y d)) (.y e))) (and (< ({ABS} (.z d)) (+ (.z e) 1.0)) (not ({VALID} (Actor|GetAttachParentActor :self a)))))
            (Utilities|Casting|CastToBP_Libre :Object a
              (:then
                (@Objet _asbp_libre)
                (Objet::Accrocher :self $Objet :Quoi self))
              (:CastFailed (Transformation|AttachActorToActor :self a :ParentActor self {KEEP} :bWeldSimulatedBodies false))))))"""))
    # Part: 0 shut, 1 open. Force: 1 as a hand does, 4 thrown open
    func(bp, "Aller", [("Part", "float"), ("Force", "float")], T("""
      (bind (o e r) ({BOUNDS} $Piece))
      (if (and (< $Pos (* $Fin 0.02)) (and (> Part 0.1) (not (or $Petit $Glisse)))) """ + bruit("Loquets", "({CLAMP} (* Force 0.3) 0.1 0.8)") + """)
      (@But (* Part $Fin))
      (@Allure Force)
      (@Attend 0.0)
      (@Rebond false)
      (@Etat 1)
      (@Garde false)
      (@Souris false)
      ({PACE} :TickInterval 0.0)
      (CallFunction|Ramasser)"""))
    # thrown wide open in 0.4 s, for the one who hunts: nothing if it is locked
    func(bp, "Forcer", [], T("""
      (if (not $Verrou)
        (Regie::Choc :self $Regie :F $Fam :Ou (Transformation|GetActorLocation) :Force 0.85 :Ton $Ton)
        (CallFunction|Aller :Part 1.0 :Force ({MAX} 1.0 (/ $Fin (* 0.3 $Vmax)))))"""))
    # by itself: speeds up, slows down before the end, knocks and comes back a little when it opens
    func(bp, "Rouler", [("Dt", "float")], T("""
      (bind reste (- $But $Pos))
      (bind cote (select (< reste 0.0) -1.0 1.0))
      (bind haut (* $Vmax $Allure))
      (bind elan (* $Acc (* $Allure $Allure)))
      (bind bout (* haut (select (< $But (* $Fin 0.5)) 0.42 0.36)))
      (bind veut (* cote ({MIN} haut ({SQRT} (+ (* bout bout) (* (* 1.3 elan) ({ABS} reste)))))))
      (bind force (* (* elan (select (and $Rebond (< (* $Vit reste) 0.0)) 0.12 1.6)) Dt))
      (@Vit ({CLAMP} veut (- $Vit force) (+ $Vit force)))
      (if (and (> (* $Vit reste) 0.0) (>= ({ABS} (* $Vit Dt)) ({ABS} reste)))
        (@Avant (/ ({ABS} $Vit) $Vmax))
        (CallFunction|Avancer :Dt (/ ({ABS} reste) ({ABS} $Vit)))
        (if (not $Gene)
          (if (> $Avant 0.2) (CallFunction|Heurter :S $Avant))
          (if (and (> $But (* $Fin 0.5)) (> $Avant 0.2))
            (@Rebond true)
            (@Vit (* $Vit -0.24))
            (else (CallFunction|Taire))))
      (elif (< ({ABS} reste) 0.0001) (CallFunction|Taire)
      (else (CallFunction|Avancer :Dt Dt))))
      (CallFunction|Chanter)
      (if $Gene
        (@Attend (+ $Attend Dt))
        (if (> $Attend 3.0) (CallFunction|Taire)))"""))
    # pressed: a tap or the start of a pull?
    func(bp, "Attendre", [("Dt", "float")], T("""
      (@T (+ $T Dt))
      (if (or $Petit (not $Tenu))
        (CallFunction|Aller :Part (select (> (select (== $Vit 0.0) $Pos $But) (* $Fin 0.5)) 0.0 1.0) :Force 1.0)
      (elif (> $T 0.22)
        (@Vit 0.0)
        (@Etat 2)
        (@Souris true)
        (@Oeil {OEIL})
        (CallFunction|Ramasser)))"""))
    # pulled by the mouse: the middle of the part follows the gesture, with its weight
    func(bp, "Tirer", [("Dt", "float")], T("""
      (bind pc {PC})
      (bind (dx dy) (Game|Player|GetInputMouseDelta :self pc))
      (bind (sx sy) (Game|Player|GetInputAnalogStickState :self pc :WhichStick "CRS_RightStick"))
      (bind (o e r) ({BOUNDS} $Piece))
      (bind w ({TURN} $Axe (Transformation|GetActorRotation)))
      (bind bras (Math|Vector|CrossProduct w (- o (Transformation|GetActorLocation))))
      (bind t (* (select $Glisse w ({UNIT} bras)) $Sens))
      (bind devant (Transformation|GetForwardVector :self $Oeil))
      (bind tx ({DOT} t (Transformation|GetRightVector :self $Oeil)))
      (bind ty (+ ({DOT} t ({UNIT} ({V3} (.x devant) (.y devant) 0.0))) (.z t)))
      (bind net ({MAX} 0.3 ({SQRT} (+ (* tx tx) (* ty ty)))))
      (bind geste (/ (+ (* (+ dx (* sx (* Dt 90.0))) tx) (* (+ dy (* sy (* Dt 90.0))) ty)) net))
      (@Vise (select $Tenu ({CLAMP} (/ (* geste (select $Glisse 1.6 (/ 92.0 ({MAX} 4.0 ({LEN} bras))))) Dt) (* $Vmax -1.4) (* $Vmax 1.4)) 0.0))
      (@Vit ({FTO} $Vit $Vise Dt (/ 13.0 (+ 1.0 (* 0.05 $Masse)))))
      (@Avant (/ ({ABS} $Vit) $Vmax))
      (bind bout (or (and (> $Vit 0.0) (>= (+ $Pos (* $Vit Dt)) $Fin)) (and (< $Vit 0.0) (<= (+ $Pos (* $Vit Dt)) 0.0))))
      (bind libre (or (and (> $Vit 0.0) (< $Pos $Fin)) (and (< $Vit 0.0) (> $Pos 0.0))))
      (@T (select (and bout libre) (/ ({ABS} $Vit) $Vmax) 0.0))
      (if (!= $Vit 0.0) (CallFunction|Avancer :Dt Dt))
      (if (> $T 0.08) (CallFunction|Heurter :S $T))
      (if (> $T 0.0) (@Vit 0.0))
      (CallFunction|Chanter)
      (@Souris $Tenu)
      (if (and (not $Tenu) (< ({ABS} $Vit) (* $Vmax 0.04)))
        (if (and (> $Pos 0.0) (< $Pos (* $Fin 0.05)))
          (CallFunction|Aller :Part 0.0 :Force 0.35)
          (else (CallFunction|Taire))))"""))
    func(bp, "Secouer", [("Dt", "float")], T("""
      (@T (+ $T Dt))
      (CallFunction|Placer :P (* (* ({MIN} (* $Fin 0.03) (select $Glisse 0.35 1.3)) ({POW} 2.718 (* $T -6.5))) ({ABS} ({SIN} (* $T 41.0)))))
      (if (> $T 0.6)
        (CallFunction|Placer :P 0.0)
        (CallFunction|Taire))"""))
    written(); events(bp, T("""
    (event EventTick (DeltaSeconds)
      (bind dt ({MIN} DeltaSeconds 0.05))
      (if (not $Pret) (CallFunction|Preparer)
      (else
        (if (and $Utilise (or (== $Etat 2) (== $Etat 4))) (@Utilise false))
        (if $Utilise
          (@Utilise false)
          (@T 0.0)
          ({PACE} :TickInterval 0.0)
          (if (and $Verrou (< $Pos (* $Fin 0.02)))
            (if (!= $Etat 3) (Audio|PlaySoundatLocation :Sound "{serrure}" :Location (Transformation|GetActorLocation) :VolumeMultiplier 0.7 :PitchMultiplier $Ton :AttenuationSettings "{ATT}"))
            (@Etat 3)
            (else
              (@Etat 4)
              (@Garde true))))
        (if (== $Etat 1) (CallFunction|Rouler :Dt dt)
        (elif (== $Etat 2) (CallFunction|Tirer :Dt dt)
        (elif (== $Etat 3) (CallFunction|Secouer :Dt dt)
        (elif (== $Etat 4) (CallFunction|Attendre :Dt dt)
        (else {repos}))))))))""", serrure=ref(SND + "/S_serrure"), repos=T(REPOS)))
    B.compile_blueprint(bp); return bp


# ------------------------------------------------------------------ what the player looks at
def viser(bp):
    """Rewrites Chercher (called at every image by the player): sets Cible to the BP_Interaction under the eyes, or to nothing.
    The ray comes first; a point (step of a puzzle, small part without a shape) wins over the door behind it when it is looked at closely. Nothing is seen through a wall, nor through a closed drawer."""
    BI = unreal.load_asset(bj.DIR + "/BP_Interaction")
    have = B.list_variables(bp)
    for n, t in (("Proches", BI.generated_class()), ("Relu", "float"), ("Devant", "bool")):
        if n not in have:
            B.add_variable(bp, n, t, None, None) if isinstance(t, str) else B.add_object_variable(bp, n, t, None, bj.ContainerType.ARRAY)
    B.compile_blueprint(bp)
    cam = "(Transformation|GetWorldLocation :self $Camera)"
    # the ones to look for by their point: everything but the doors, whose origin is the hinge. Read again five times a second, near the player only
    func(bp, "Recenser", [], T("""
      (@Relu {NOW})
      (Utilities|Array|Clear $Proches)
      (for p (Actor|GetAllActorsOfClass :ActorClass "{inter}")
        (if (and (Cible::GetActif :self p) (and (< ({LEN} (- (Transformation|GetActorLocation :self p) {cam})) 330.0) (not (Actor|ActorHasTag :self p :Tag "ouvrant"))))
          (Utilities|Array|Add $Proches p)))""", inter=ref(bj.DIR + "/BP_Interaction") + "_C", cam=cam))
    # the part hit by the ray, or the one that carries it (the mirror on the door of the wardrobe)
    func(bp, "Retenir", [("Quoi", unreal.Actor), ("Distance", "float")], """
      (Utilities|Casting|CastToBP_Interaction :Object Quoi
        (:then
          (if (Cible::GetActif :self _asbp_interaction)
            (if (< Distance (Cible::GetPortee :self _asbp_interaction)) (@Cible _asbp_interaction))
            (else (CallFunction|Retenir :Quoi (Actor|GetAttachParentActor :self Quoi) :Distance Distance)))))""")
    func(bp, "Chercher", [], T("""
      (@Cible)
      (bind cam {cam})
      (bind devant (Transformation|GetForwardVector :self $Camera))
      (bind (h touche) (Collision|LineTraceByChannel :Start cam :End (+ cam (* devant 260.0))))
      (bind (bloque dedans temps loin lieu impact normale pente matiere acteur) (Collision|BreakHitResult h))
      (if touche (CallFunction|Retenir :Quoi acteur :Distance ({FLAT} (- impact cam))))
      (if (> (- {NOW} $Relu) 0.2) (CallFunction|Recenser))
      (@Devant ({VALID} $Cible))
      (@Score 0.80)
      (for p $Proches
        (if ({VALID} p)
          (bind d (- (Transformation|GetActorLocation :self p) cam))
          (bind vu ({DOT} ({UNIT} d) devant))
          (bind net (+ vu (Cible::GetPriorite :self p)))
          (bind petit (Actor|ActorHasTag :self p :Tag "libre"))
          (if (and (and (Cible::GetActif :self p) (< ({FLAT} d) (Cible::GetPortee :self p))) (and (> net $Score) (> vu (select $Devant (select petit 0.996 0.97) (select petit 0.985 0.80)))))
            (bind (h2 mur) (Collision|LineTraceByChannel :Start cam :End (Transformation|GetActorLocation :self p)))
            (bind (b2 d2 t2 l2 lieu2 impact2 n2 pente2 m2 acteur2) (Collision|BreakHitResult h2))
            (if (or (not mur) (Actor|ActorHasTag :self acteur2 :Tag (Cible::GetSur :self p)))
              (@Score net)
              (@Cible p)
            (elif (or (== acteur2 p) (< ({LEN} (- (Transformation|GetActorLocation :self p) impact2)) (select (or petit (Actor|ActorHasTag :self acteur2 :Tag "ouvrant")) 4.0 25.0)))
              (@Score net)
              (@Cible p))))))""", cam=cam))
    written(); return bp


# ------------------------------------------------------------------
def words():
    """Words of pieces.json that no family knows."""
    P = json.load(open(os.path.join(ROOT, "build/unreal/maison.json"), encoding="utf8"))["pieces"].values(); known = {w for l in WORDS.values() for w in l}; return sorted({p["son"] for p in P} - known)


def nommer():
    """Gives every part of the open level its text ("Prendre le bol"): noms_objets.py. The level is not saved here."""
    import noms_objets; importlib.reload(noms_objets); n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        g = {"BP_Ouvrant_C": "ouvrant", "BP_Libre_C": "libre"}.get(a.get_class().get_name()); p = [str(t)[6:] for t in a.tags if str(t).startswith("piece:")]
        if g and p:
            for k, v in noms_objets.textes(p[0], g).items():
                a.set_editor_property(k, v)
            n += 1
    return n


def build(BI=None):
    BI = BI or unreal.load_asset(bj.DIR + "/BP_Interaction"); lost = words(); BR = chocs(sounds(), physicals()); BL = libre(BI, BR); BO = ouvrant(BI, BR, BL)
    for b in (BR, BL, BO):
        B.compile_blueprint(b); EAL.save_loaded_asset(b, False)
    unreal.log("GHRIBA physique ok" + (", unknown sounds: " + ", ".join(lost) if lost else "")); return BR, BL, BO
