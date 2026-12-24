"""Player, sounds, interactions and on-screen text. Run in the editor through build_couloir.py (step "joueur").

The editor must run in English (-culture=en): Blueprint node names are translated and the graphs below use the English ones.
Every Blueprint is rebuilt from the text in this file, so change the graphs here and not in the editor.
Values come from the mock-up: game/scripts/joueur.gd, recit.gd, sons.gd.
"""
import os, re
import unreal
from editor_toolset.toolsets.actor import ActorTools
import toolset_registry
from editor_toolset.toolsets import blueprint_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
DIR, SND, MAT = "/Game/Joueur", "/Game/Commun/Sons", "/Game/Commun/Matieres"
EAL, AT = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools()
SOUNDS = ["pas_carreaux_%d" % i for i in range(1, 6)] + ["pluie_boucle", "vent_boucle", "nappe_boucle", "tonalite_boucle", "bourdon_ampoule_boucle", "souffle_boucle", "coeur_boucle",
          "serrure", "frappe", "frappe_forte", "voix_porte", "porte_claque"]


def snd(n):
    return "%s/S_%s" % (SND, n)


def ref(path):
    return "%s.%s" % (path, path.split("/")[-1])


# ------------------------------------------------------------------ sounds
def sounds():
    tasks = []
    for n in SOUNDS:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(ROOT, "game/assets/audio", n + ".ogg"), destination_path=SND, destination_name="S_" + n, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        tasks.append(t)
    AT.import_asset_tasks(tasks)
    for n in SOUNDS:
        s = unreal.load_asset(snd(n)); assert isinstance(s, unreal.SoundWave), "sound not imported: " + n
        s.set_editor_property("looping", n.endswith("_boucle")); EAL.save_loaded_asset(s, False)
    # near = full volume within 1.5 m, then fades over 16 m; part of it feeds the echo of the bare corridor
    a = unreal.load_asset(SND + "/ATT_Piece") or AT.create_asset("ATT_Piece", SND, unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    a.set_editor_property("attenuation", attenuation(150, 1600)); EAL.save_loaded_asset(a, False)
    r = unreal.load_asset(SND + "/ECHO_Couloir") or AT.create_asset("ECHO_Couloir", SND, unreal.ReverbEffect, unreal.ReverbEffectFactory())
    for k, v in dict(density=.8, diffusion=.75, gain=.32, gain_hf=.55, decay_time=1.1, decay_hf_ratio=.6, reflections_gain=.12, reflections_delay=.012, late_gain=.7, late_delay=.018).items():
        r.set_editor_property(k, v)
    EAL.save_loaded_asset(r, False)


def attenuation(near, far, echo=.35):
    s = unreal.SoundAttenuationSettings()
    for k, v in dict(attenuate=True, spatialize=True, attenuation_shape_extents=unreal.Vector(near, 0, 0), falloff_distance=far, distance_algorithm=unreal.AttenuationDistanceModel.NATURAL_SOUND,
                     enable_reverb_send=True, reverb_send_method=unreal.ReverbSendMethod.MANUAL, manual_reverb_send_level=echo).items():
        s.set_editor_property(k, v)
    return s


# ------------------------------------------------------------------ torch beam: hot centre, dirty rings (same figure as Matieres.faisceau)
BEAM = r"""
float2 p = UV * 2.0 - 1.0 + float2(0.03, -0.02);
float r = length(p), a = atan2(p.y, p.x);
float v = 0.30 * smoothstep(1.0, 0.55, r) + 0.62 * smoothstep(0.52, 0.10, r);
v += 0.10 * exp(-pow((r - 0.56) / 0.035, 2)) + 0.07 * exp(-pow((r - 0.78) / 0.03, 2)) - 0.10 * exp(-pow((r - 0.20) / 0.05, 2));
v *= 1.0 + 0.05 * sin(a * 5.0 + 1.0) * smoothstep(0.2, 0.7, r);
return v * smoothstep(1.0, 0.92, r);
"""


def beam():
    import build_couloir as bc
    m = bc.new_material("M_Faisceau"); m.set_editor_property("material_domain", unreal.MaterialDomain.MD_LIGHT_FUNCTION)
    c = bc.node(m, unreal.MaterialExpressionCustom, -300, 0, code=BEAM, description="Faisceau", output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    i = unreal.CustomInput(); i.set_editor_property("input_name", "UV"); c.set_editor_property("inputs", [i])
    bc.link(bc.node(m, unreal.MaterialExpressionTextureCoordinate, -600, 0), "", c, "UV"); bc.to(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    bc.finish(m); return m


# ------------------------------------------------------------------ Blueprints
def blueprint(name, parent, variables=(), components=()):
    """Empty Blueprint with its variables. variables: (name, type or class, default)."""
    p = "%s/%s" % (DIR, name)
    bp = unreal.load_asset(p) or B.create(DIR, name, parent.static_class())
    have = B.list_variables(bp)
    for n, t, _ in variables:
        if n in have:
            continue
        arr = isinstance(t, list); t = t[0] if arr else t; box = ContainerType.ARRAY if arr else None
        B.add_variable(bp, n, t, None, box) if isinstance(t, str) else B.add_object_variable(bp, n, t if isinstance(t, unreal.Class) else t.static_class(), None, box)
    for n, _, _ in variables:
        B.set_variable_instance_editable(bp, n, True)
    old = {c.get_name().replace("_GEN_VARIABLE", "") for c in ActorTools.get_components(B.get_default_object(bp))} if components else set()
    for cls, n in components:
        if n not in old and n not in have:
            ActorTools.add_component(bp, cls.static_class(), n)
    B.compile_blueprint(bp)
    d = B.get_default_object(bp)
    for n, _, v in variables:
        if v is not None:
            d.set_editor_property(n, v)
    return bp


def write(graph, code):
    """Epic's text -> graph tool, plus "variable::Member" to reach a member of the Blueprint a variable points to. Any warning stops the build."""
    def create(g, t, pos):
        if "::" not in t:
            cls, _, t = t.rpartition("!!")                                  # "Class!!node" when several classes have a node of that name
            try:
                if not cls:
                    return B.create_node(g, t, pos)
                n = unreal.BlueprintGraphEditor.get_graph_editor(g).create_node_from_name(t, unreal.Vector2D(pos.x, pos.y), [], getattr(unreal, cls).static_class())
                assert n, "no node %s in %s" % (t, cls)                     # not through B.create_node: it prefers a macro of the same name ("Is Valid")
                n.set_node_pos(pos); return n
            except AttributeError:
                raise RuntimeError("no node called " + t)
        var, member = t.split("::")
        src = B.create_node(g, "Variables|Default|Get" + var, pos)          # only there to tell the editor which class is meant
        pin = B._resolve_pin(B._get_node_info(src).output_pins[0].pin_id)
        t = ("Variables|Default|" if member[:3] in ("Get", "Set") else "CallFunction|") + member
        n = unreal.BlueprintGraphEditor.get_graph_editor(g).create_node_from_name(t, unreal.Vector2D(pos.x, pos.y), [pin], None)
        assert n, "%s: no node %s" % (var, t)
        B.delete_node(src); n.set_node_pos(pos); return n
    with toolset_registry.tool_raising_exceptions():
        keep = {n.get_path_name() for n in B.find_nodes(graph, entry_points_only=True)}
        for n in B.find_nodes(graph):                                        # the tool leaves the nodes of the last build behind
            if n.get_path_name() not in keep:
                B.delete_node(n)
        blueprint_dsl.Transpiler(graph, create, B.connect_pins, B._get_node_info, B.set_pin_value, B.find_nodes, delete_node_fn=B.delete_node, find_node_types_fn=lambda f: B.find_node_types(graph, f)).transpile(code)
        B.compile_blueprint(unreal.Blueprint.cast(graph.get_outer()))
    for n in B.find_nodes(graph):                                            # a node that never runs compiles without a word
        for q in B._get_node_info(n).input_pins:
            assert q.name not in ("execute", "exec") or len(q.connected_pins), "%s: nothing runs %s" % (graph.get_name(), n.get_node_title())


def dsl(s):
    """$Name reads a variable, @Name writes it."""
    return re.sub(r"@(\w+)", r"Variables|Default|Set\1", re.sub(r"\$(\w+)", r"(Variables|Default|Get\1)", s))


def func(bp, name, params, body):
    g = B.add_function_graph(bp, name)                                       # existing nodes are replaced
    have = [q.name for n in B.find_nodes(g, entry_points_only=True) for q in B._get_node_info(n).output_pins]
    for n, t in params:
        if n not in have:
            B.add_function_param(g, n, t, True)
    write(g, dsl("(fn %s (%s)\n%s)" % (name, " ".join(n for n, _ in params), body)))


def events(bp, body):
    g = B.get_graph(bp, "EventGraph")
    for n in {x.get_node_title().split("\n")[0] for x in B.find_nodes(g, entry_points_only=True)}:
        body = body.replace("(event Custom|%s\n" % n, "(event %s\n" % n)        # already there from the last build
    write(B.get_graph(bp, "EventGraph"), dsl(body))


def add(*a):                                                                 # (+ a b c) for a tool that only adds two by two
    return a[0] if len(a) == 1 else "(+ %s %s)" % (a[0], add(*a[1:]))


def key(*names):
    """1.0 while one of these keys is down."""
    e = '(Game|Player|IsInputKeyDown :self pc :Key "%s")' % names[0]
    for n in names[1:]:
        e = '(or %s (Game|Player|IsInputKeyDown :self pc :Key "%s"))' % (e, n)
    return "(select %s 1.0 0.0)" % e


def pressed(*names):
    e = '(Game|Player|WasInputKeyJustPressed :self pc :Key "%s")' % names[0]
    for n in names[1:]:
        e = '(or %s (Game|Player|WasInputKeyJustPressed :self pc :Key "%s"))' % (e, n)
    return e


PI = 3.14159265
SIN, COS, V3, ROT = "Math|Trig|Sin(Radians)", "Math|Trig|Cos(Radians)", "Math|Vector|MakeVector", "Math|Rotator|MakeRotator"


# ------------------------------------------------------------------ things to look at and use
ID = dict(telephone=1, miroir=2, entree=3, salon=4, porte=5, ecouter=6)


def interaction():
    """Utilise: E was pressed on it (the object clears it). Tenu: E is held on it. Souris: the object takes the mouse. Garde: it stays the target until it lets go."""
    return blueprint("BP_Interaction", unreal.Actor, [("Id", "int", 0), ("Texte", "string", None), ("Portee", "float", 150.0), ("Actif", "bool", True), ("Utilise", "bool", False), ("Tenu", "bool", False), ("Souris", "bool", False), ("Garde", "bool", False)])


# ------------------------------------------------------------------ the corridor: bulb, sounds, subtitles, the old door
def corridor(BI):
    A = unreal.AmbientSound
    bp = blueprint("BP_Couloir", unreal.Actor, [
        ("SousTitre", "string", None), ("FinSousTitre", "float", 0.0), ("Cible", BI.generated_class(), None), ("Aide", "string", None), ("Etat", "int", 0), ("Occupe", "bool", False), ("Temps", "float", 0.0),
        ("Ampoule", unreal.PointLight, None), ("VerreAmpoule", unreal.StaticMeshActor, None), ("Force", "float", 300.0), ("Niveau", "float", 1.0), ("Scintille", "float", 0.0),
        ("Pluie", A, None), ("Vent", A, None), ("Nappe", A, None), ("Tonalite", A, None), ("Souffle", A, None), ("Coeur", A, None), ("Ecouter", BI.generated_class(), None), ("Porte", "Vector", None)])
    play = lambda s, at, vol=1.0, pitch=1.0: '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :PitchMultiplier %s :AttenuationSettings "%s")' % (ref(snd(s)), at, vol, pitch, ref(SND + "/ATT_Piece"))
    wait = lambda t: "(Utilities|FlowControl|Delay %s)" % t
    bed = lambda f, v, d, a="": '(AudioComponent!!Audio|Components|Audio|%s :self (Class|AmbientSound|GetAudioComponent :self $%s) :%sDuration %s %s)' % (f, v, f, d, a)
    level = lambda v, x, d=.8: bed("AdjustVolume", v, d, ":AdjustVolumeLevel %s" % x)
    start = lambda v, x, d=.8: bed("FadeIn", v, d, ":FadeVolumeLevel %s" % x)
    stop = lambda v, d=.8: bed("FadeOut", v, d, ":FadeVolumeLevel 0.0")
    here = "(Transformation|GetActorLocation :self $Cible)"
    func(bp, "Dire", [("Phrase", "string"), ("Duree", "float")], """
      (@SousTitre Phrase)
      (@FinSousTitre (+ $Temps Duree))""")
    say = lambda t, d: '(CallFunction|Dire :Phrase "%s" :Duree %s)' % (t, d)
    # the bulb hums, sags, and drops out for a moment every seven seconds
    func(bp, "Lampe", [("Dt", "float")], """
      (@Scintille (Math|Float|Max(Float) 0.0 (- $Scintille Dt)))
      (bind dip (select (< (Math|Float|%%(Float) $Temps 7.3) 0.3) (+ 0.35 (* 0.65 (Math|Float|Absolute(Float) (%(sin)s (* $Temps 71.0))))) 1.0))
      (bind coup (select (> $Scintille 0.0) (select (> (%(sin)s (* $Temps 37.0)) -0.15) 0.05 0.8) 1.0))
      (bind f (* (* $Niveau (+ 0.96 (* 0.04 (%(sin)s (* $Temps 60.0))))) (* dip coup)))
      (Rendering|Components|Light|SetIntensity :self (Class|Light|GetLightComponent :self $Ampoule) :NewIntensity (* $Force f))
      (Rendering|Material|SetVectorParameterValueonMaterials :self (Class|StaticMeshActor|GetStaticMeshComponent :self $VerreAmpoule) :ParameterName "Lueur" :ParameterValue (%(v)s (* 900.0 f) (* 560.0 f) (* 240.0 f)))""" % dict(sin=SIN, v=V3))
    events(bp, """
    (event EventBeginPlay
      (Audio|ActivateReverbEffect :ReverbEffect "%(echo)s" :TagName "couloir" :Priority 0.0 :Volume 0.5 :FadeTime 0.5)
      %(lits)s
      %(w8)s
      %(arrivee)s
      %(w9)s
      (@Aide "ZQSD : marcher     Maj : courir     E : agir     F : lampe")
      %(w10)s
      (@Aide ""))
    (event EventTick (DeltaSeconds)
      (@Temps (+ $Temps DeltaSeconds))
      (CallFunction|Lampe :Dt DeltaSeconds))
    (event Custom|Agir
      (bind id (Cible::GetId :self $Cible))
      (if (== id %(id_telephone)s)
          (Cible::SetActif :self $Cible :Actif false)
          %(coupe)s
          %(raccroche)s
      (elif (== id %(id_miroir)s)
 %(miroir)s
      (elif (== id %(id_entree)s)
 %(verrou)s %(entree)s
      (elif (== id %(id_salon)s)
 %(verrou2)s %(salon)s
      (elif (== id %(id_porte)s)
      (if (not $Occupe)
        %(cle)s
        %(fermee)s
        (if (== $Etat 0)
          (@Etat 1)
          (@Occupe true)
          %(w1)s
          %(frappe)s
          (@Scintille 0.6)
          %(w2)s
          %(voix)s
          %(phrase)s
          (Ecouter::SetActif :self $Ecouter :Actif true)
          (@Occupe false)))
      (elif (== id %(id_ecouter)s)
      (if (not $Occupe)
        (@Occupe true)
        (Ecouter::SetActif :self $Ecouter :Actif false)
        %(baisse)s
        %(w3)s
        %(souffle)s
        %(w4)s
        %(respire)s
        %(w5)s
        %(remonte)s
        %(w6)s
        %(forte)s
        (@Scintille 1.2)
        (@Niveau 0.35)
        %(w7)s
        (@Niveau 1.0)
        (@Occupe false)))))))))
    """ % dict({"id_" + k: v for k, v in ID.items()}, echo=ref(SND + "/ECHO_Couloir"), coupe=stop("Tonalite", .05), raccroche=play("serrure", here, .3, 1.6), miroir=say("Non. Si elle l'a couvert, c'est qu'elle avait une raison.", 4),
               verrou=play("serrure", here, .8, .8), entree=say("La porte ne s'ouvre plus.", 3), verrou2=play("serrure", here, .5, .9), salon=say("Coincée.", 2.5), cle=play("serrure", "$Porte", .7), fermee=say("Fermée à clé.", 2.5),
               w1=wait(3.4), frappe=play("frappe", "$Porte"), w2=wait(2.9), voix=play("voix_porte", "$Porte", 1.0, .92), phrase=say("« Lli-yi tabburt, a yelli… »|Ouvre-moi la porte, ma fille.", 4.5),
               baisse=level("Pluie", .1) + level("Vent", .05) + level("Nappe", .15) + start("Coeur", .5), w3=wait(1.6), souffle=start("Souffle", 1.0), w4=wait(3.6), respire=say("Quelqu'un respire, collé au bois. Aucun bracelet.", 4), w5=wait(2.6),
               remonte=stop("Souffle") + stop("Coeur") + level("Pluie", .55, 2) + level("Vent", .35, 2) + level("Nappe", .45, 2), w6=wait(3.0), forte=play("frappe_forte", "$Porte"), w7=wait(9.0),
               lits=play("porte_claque", "(%s 0.0 0.0 100.0)" % V3, .6) + start("Pluie", .55, 2) + start("Vent", .35, 2) + start("Nappe", .45, 6) + start("Tonalite", .5, 1), w8=wait(3.0),
               arrivee=say("La maison n'a pas changé.|Elle disait avoir laissé quelque chose pour moi, au salon.", 5), w9=wait(6.0), w10=wait(8.0)))
    return bp


# ------------------------------------------------------------------ the player: slow, heavy, always a little out of breath
WALK, RUN, EYE, MOUSE, TORCH = 155.0, 310.0, 75.0, 1.56, 300.0            # cm/s, cm above the capsule centre, degrees per mouse unit, candelas


def player(BI, BC):
    bp = blueprint("BP_Joueur", unreal.Character, [
        ("Yaw", "float", 0.0), ("Pitch", "float", 0.0), ("Phase", "float", 0.0), ("Temps", "float", 0.0), ("PasNumero", "int", 0), ("Pupille", "float", 1.0), ("Allumee", "bool", True), ("Pause", "bool", False), ("Tient", "bool", False), ("Fige", "bool", False),
        ("Main", "Rotator", None), ("Invite", "string", None), ("Score", "float", 0.0), ("Cible", BI.generated_class(), None), ("Couloir", BC.generated_class(), None), ("Sons", [unreal.SoundBase], None)],
        [(unreal.CameraComponent, "Camera"), (unreal.SpotLightComponent, "Lampe")])
    d = B.get_default_object(bp)
    d.set_editor_property("Sons", [unreal.load_asset(snd("pas_carreaux_%d" % i)) for i in range(1, 6)])
    d.capsule_component.set_editor_property("capsule_radius", 24.0); d.capsule_component.set_editor_property("capsule_half_height", 85.0)
    for k, v in dict(max_walk_speed=WALK, max_acceleration=900.0, braking_deceleration_walking=700.0, ground_friction=6.0, max_step_height=20.0).items():
        d.character_movement.set_editor_property(k, v)
    c = {x.get_name().replace("_GEN_VARIABLE", ""): x for x in ActorTools.get_components(d)}
    for k, v in dict(relative_location=unreal.Vector(0, 0, EYE), field_of_view=100.3, use_pawn_control_rotation=False).items():
        c["Camera"].set_editor_property(k, v)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=TORCH, inner_cone_angle=26.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True,
                     light_function_material=unreal.load_asset(MAT + "/M_Faisceau")).items():
        c["Lampe"].set_editor_property(k, v)
    c["Lampe"].set_light_color(unreal.LinearColor(1, .79, .51, 1))

    look = "(bind pc (Game|GetPlayerController 0))\n"
    func(bp, "Regarder", [("Dt", "float")], look + """
      (bind (dx dy) (Game|Player|GetInputMouseDelta :self pc))
      (bind (sx sy) (Game|Player|GetInputAnalogStickState :self pc :WhichStick "CRS_RightStick"))
      (@Yaw (+ $Yaw (+ (* dx %(m)s) (* sx (* Dt 137.0)))))
      (@Pitch (Math|Float|Clamp(Float) (+ $Pitch (+ (* dy %(m)s) (* sy (* Dt 109.0)))) -83.0 83.0))
      (Pawn|SetControlRotation :self pc :NewRotation (%(rot)s :Roll 0.0 :Pitch $Pitch :Yaw $Yaw))""" % dict(m=MOUSE, rot=ROT))
    # ZQSD and WASD both work; the unused letters do no harm
    func(bp, "Marcher", [], look + """
      (bind (lx ly) (Game|Player|GetInputAnalogStickState :self pc :WhichStick "CRS_LeftStick"))
      (Class|CharacterMovementComponent|SetMaxWalkSpeed :self (Variables|Character|GetCharacterMovement) :MaxWalkSpeed (select (or (Game|Player|IsInputKeyDown :self pc :Key "LeftShift") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_LeftTrigger")) %s %s))
      (Pawn|Input|AddMovementInput :WorldDirection (Transformation|GetActorForwardVector) :ScaleValue (+ ly (- %s %s)))
      (Pawn|Input|AddMovementInput :WorldDirection (Transformation|GetActorRightVector) :ScaleValue (+ lx (- %s %s)))""" % (RUN, WALK, key("Z", "W", "Up"), key("S", "Down"), key("D", "Right"), key("Q", "A", "Left")))
    # breath, sway of the walk, one step sound per half cycle
    func(bp, "Bouger", [("Dt", "float")], """
      (bind s (Math|Vector|VectorLengthXY (Transformation|GetVelocity)))
      (if (> s 25.0)
        (@Phase (+ $Phase (* Dt (* %(pi)s (+ 1.05 (* s 0.0052))))))
        (if (!= (Math|Float|Floor (/ $Phase %(pi)s)) $PasNumero)
          (@PasNumero (Math|Float|Floor (/ $Phase %(pi)s)))
          (Audio|PlaySoundatLocation :Sound (Utilities|Array|Get(acopy) $Sons (Math|Random|RandomIntegerinRange 0 4)) :Location (- (Transformation|GetActorLocation) (%(v)s 0.0 0.0 80.0))
            :VolumeMultiplier (select (> s 200.0) 0.8 0.55) :PitchMultiplier (Math|Random|RandomFloatinRange 0.92 1.08) :AttenuationSettings "%(att)s")))
      (bind k (Math|Float|Clamp(Float) (/ s %(walk)s) 0.0 1.5))
      (Transformation|SetRelativeLocationAndRotation :self $Camera
        :NewLocation (%(v)s 0.0 (* k (* 1.4 (%(cos)s $Phase))) (+ %(eye)s (- (* 0.4 (%(sin)s (* $Temps 1.5))) (* k (* 2.6 (Math|Float|Absolute(Float) (%(sin)s $Phase)))))))
        :NewRotation (%(rot)s :Roll (+ (* k (* 0.26 (%(cos)s $Phase))) (* 0.14 (%(sin)s (* $Temps 0.55)))) :Pitch (+ $Pitch (* 0.115 (%(sin)s (* $Temps 0.9)))) :Yaw 0.0))"""
         % dict(pi=PI, walk=WALK, eye=EYE, v=V3, sin=SIN, cos=COS, rot=ROT, att=ref(SND + "/ATT_Piece")))
    # the hand lags behind the eyes; the eye adapts when the beam hits something close
    func(bp, "Eclairer", [("Dt", "float")], """
      (@Main (Math|Interpolation|RInterpTo $Main (Transformation|GetWorldRotation :self $Camera) Dt 9.0))
      (bind cam (Transformation|GetWorldLocation :self $Camera))
      (bind pos (+ cam (- (* (Transformation|GetRightVector :self $Camera) 20.0) (* (Transformation|GetUpVector :self $Camera) 24.0))))
      (bind but (+ (+ cam (* (Math|Vector|GetForwardVector $Main) 600.0)) (%(v)s 0.0 (* 3.0 (%(sin)s (* $Temps 1.3))) (* 3.0 (%(cos)s (* $Temps 1.7))))))
      (Transformation|SetWorldLocationAndRotation :self $Lampe :NewLocation pos :NewRotation (Math|Rotator|FindLookatRotation pos but))
      (bind debut (Transformation|GetWorldLocation :self $Lampe))
      (bind (h touche) (Collision|LineTraceByChannel :Start debut :End (+ debut (* (Transformation|GetForwardVector :self $Lampe) 1200.0))))
      (bind (bloque dedans temps loin) (Collision|BreakHitResult h))
      (@Pupille (Math|Interpolation|FInterpTo $Pupille (Math|Float|Clamp(Float) (Math|Float|Power (/ (select touche loin 1200.0) 300.0) 1.5) 0.08 1.0) Dt 5.0))
      (Rendering|Components|Light|SetIntensity :self $Lampe :NewIntensity (select $Allumee (* (* %(cd)s $Pupille) (+ 1.0 (* 0.02 (%(sin)s (* $Temps 31.0))))) 0.0))""" % dict(v=V3, sin=SIN, cos=COS, cd=TORCH))
    # what is under the eyes and close enough
    func(bp, "Chercher", [], """
      (@Cible)
      (@Score 0.80)
      (bind cam (Transformation|GetWorldLocation :self $Camera))
      (bind devant (Transformation|GetForwardVector :self $Camera))
      (bind tous (Actor|GetAllActorsOfClass :ActorClass "%(cls)s"))
      (for p tous
        (bind d (- (Transformation|GetActorLocation :self p) cam))
        (if (and (and (Cible::GetActif :self p) (< (Math|Vector|VectorLengthXY d) (Cible::GetPortee :self p))) (> (Math|Vector|DotProduct (Math|Vector|Normalize d) devant) $Score))
          (@Score (Math|Vector|DotProduct (Math|Vector|Normalize d) devant))
          (@Cible p)))""" % dict(cls=DIR + "/BP_Interaction.BP_Interaction_C"))
    # an object held in the hand stays the target, and may take the mouse for itself
    func(bp, "Viser", [], look + """
      (@Tient false)
      (if (SystemLibrary!!Utilities|IsValid $Cible)
        (Cible::SetTenu :self $Cible :Tenu false)
        (@Tient (Cible::GetGarde :self $Cible)))
      (if (not $Tient) (CallFunction|Chercher))
      (@Fige false)
      (if (SystemLibrary!!Utilities|IsValid $Cible)
        (@Fige (Cible::GetSouris :self $Cible))
        (@Invite (Utilities|String|Append "[E]  " (Cible::GetTexte :self $Cible)))
        (Cible::SetTenu :self $Cible :Tenu %(hold)s)
        (if %(use)s
          (Cible::SetUtilise :self $Cible :Utilise true)
          (Couloir::SetCible :self $Couloir :Cible $Cible)
          (Couloir::Agir :self $Couloir))
        (else (@Invite "")))""" % dict(use=pressed("E", "Gamepad_FaceButton_Bottom"), hold='(or (Game|Player|IsInputKeyDown :self pc :Key "E") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_FaceButton_Bottom"))'))
    events(bp, """
    (event EventBeginPlay
      (@Yaw (.yaw (Transformation|GetActorRotation)))
      (@Main (Transformation|GetActorRotation))
      (@Couloir (Actor|GetActorOfClass :ActorClass "%(cls)s")))
    (event EventTick (DeltaSeconds)
      %(look)s
      (@Temps (+ $Temps DeltaSeconds))
      (if %(esc)s
        (if $Pause (Game|QuitGame :SpecificPlayer pc) (else (@Pause true))))
      (if %(clic)s (@Pause false))
      (if (not $Pause)
        (if (not $Fige) (CallFunction|Regarder :Dt DeltaSeconds))
        (CallFunction|Marcher)
        (CallFunction|Viser)
        (if %(f)s (@Allumee (not $Allumee))))
      (CallFunction|Bouger :Dt DeltaSeconds)
      (CallFunction|Eclairer :Dt DeltaSeconds))""" % dict(look=look, cls=DIR + "/BP_Couloir.BP_Couloir_C", esc=pressed("Escape", "Gamepad_Special_Right"), clic=pressed("LeftMouseButton", "Gamepad_FaceButton_Right"), f=pressed("F", "Gamepad_FaceButton_Top")))
    return bp


# ------------------------------------------------------------------ on-screen text
def screen(BJ, BC):
    bp = blueprint("BP_Ecran", unreal.HUD, [("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None)])
    font = "/Engine/EngineFonts/Roboto.Roboto"
    func(bp, "Ecrire", [("Phrase", "string"), ("X", "float"), ("Y", "float"), ("Taille", "float"), ("Force", "float")], """
      (bind (w h) (HUD|GetTextSize :Text Phrase :Font "%(f)s" :Scale Taille))
      (HUD|DrawText :Text Phrase :TextColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A (* 0.8 Force)) :ScreenX (+ 2.0 (- X (/ w 2.0))) :ScreenY (+ 2.0 (- Y (/ h 2.0))) :Font "%(f)s" :Scale Taille)
      (HUD|DrawText :Text Phrase :TextColor (Utilities|Struct|MakeLinearColor :R 0.86 :G 0.82 :B 0.74 :A Force) :ScreenX (- X (/ w 2.0)) :ScreenY (- Y (/ h 2.0)) :Font "%(f)s" :Scale Taille)""" % dict(f=font))
    put = lambda t, y, size, a="1.0": "(CallFunction|Ecrire :Phrase %s :X (/ SizeX 2) :Y (* SizeY %s) :Taille (* SizeY %s) :Force %s)" % (t, y, size, a)
    events(bp, """
    (event EventReceiveDrawHUD (SizeX SizeY)
      (if (not (SystemLibrary!!Utilities|IsValid $Joueur)) (@Joueur (Actor|GetActorOfClass :ActorClass "%(j)s")))
      (if (not (SystemLibrary!!Utilities|IsValid $Couloir)) (@Couloir (Actor|GetActorOfClass :ActorClass "%(c)s")))
      (if (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir))
        (bind noir (- 1.0 (Math|Float|Clamp(Float) (/ (- (Couloir::GetTemps :self $Couloir) 1.0) 2.5) 0.0 1.0)))
        (if (> noir 0.0) (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A noir) :ScreenX 0.0 :ScreenY 0.0 :ScreenW SizeX :ScreenH SizeY))
        (if (< (Couloir::GetTemps :self $Couloir) (Couloir::GetFinSousTitre :self $Couloir))
          (bind (haut bas deux) (Utilities|String|Split :SourceString (Couloir::GetSousTitre :self $Couloir) :InStr "|"))
          (if deux %(l1)s %(l2)s (else %(l0)s)))
        (if (Joueur::GetPause :self $Joueur) %(pause)s
          (else
            %(invite)s
            %(aide)s
            (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.86 :G 0.82 :B 0.74 :A 0.35) :ScreenX (- (/ SizeX 2) 1.5) :ScreenY (- (/ SizeY 2) 1.5) :ScreenW 3.0 :ScreenH 3.0)))))"""
           % dict(j=DIR + "/BP_Joueur.BP_Joueur_C", c=DIR + "/BP_Couloir.BP_Couloir_C", l1=put("haut", .83, .00125), l2=put("bas", .875, .00125), l0=put("(Couloir::GetSousTitre :self $Couloir)", .85, .00125),
                  pause=put('"Échap : quitter      Clic : reprendre"', .5, .0013), invite=put("(Joueur::GetInvite :self $Joueur)", .62, .0011), aide=put("(Couloir::GetAide :self $Couloir)", .94, .0010, "0.7")))
    return bp


def game(BJ, BE):
    bp = blueprint("BP_Partie", unreal.GameModeBase)
    d = B.get_default_object(bp); d.set_editor_property("default_pawn_class", BJ.generated_class()); d.set_editor_property("hud_class", BE.generated_class())
    return bp


def build():
    sounds(); beam()
    BI = interaction(); BC = corridor(BI); BJ = player(BI, BC); BE = screen(BJ, BC); BG = game(BJ, BE)
    for b in (BI, BC, BJ, BE, BG):
        B.compile_blueprint(b); EAL.save_loaded_asset(b, False)
    unreal.log("GHRIBA joueur ok")


# ------------------------------------------------------------------ level: called by build_couloir.level()
# x0, x1, y0, y1, z0, z1 in Blender axes, plain boxes so that nothing snags (same list as Monde._collisions, corridor only)
OPEN = (4.02, 4.93, 2.08)                                                    # way into the living room: from y, to y, height
WALLS = [(-6, 4, -1, 11.35, -.2, 0), (-1.15, -.95, -.3, OPEN[0], 0, 3), (-1.15, -.95, OPEN[1], 11.6, 0, 3), (-1.15, -.95, OPEN[0], OPEN[1], OPEN[2], 3), (.95, 1.25, -.3, 11.6, 0, 3), (-1.2, 1.2, -.3, 0, 0, 3), (-1.2, 1.2, -.3, 11.6, 2.85, 3),
         (-.95, -.53, 11, 11.62, 0, 3), (.53, .95, 11, 11.62, 0, 3), (-.6, .6, 11.10, 11.62, 0, 3),
         (.58, .95, 2.25, 3.25, 0, 1.0), (.55, .95, 4.4, 5.1, 0, .5), (.70, .95, 8.6, 9.2, 0, 2.0), (.22, .8, 9.45, 10.05, 0, .5)]


def place(spawn, mesh, ue):
    cls = lambda n: EAL.load_blueprint_class("%s/%s" % (DIR, n))
    cube = "/Engine/BasicShapes/Cube"
    salon = EAL.does_asset_exist("/Game/Salon/Salon")                        # played from /Game/Maison/Maison: the way in is open
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(WALLS + ([] if salon else [(-1.15, -.95, OPEN[0], OPEN[1], 0, OPEN[2])])):
        c = mesh("bloc_%02d" % i, cube, ue((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), scale=unreal.Vector(x1 - x0, y1 - y0, z1 - z0), folder="Collisions", shadow=False).static_mesh_component
        c.set_editor_property("visible", False); c.set_collision_profile_name("BlockAll")
    # closed door until the living room exists
    for n, x, y, z, sx, sy, sz, m in (("battant", -1.05, 4.475, 1.045, .04, .92, 2.09, "bois_verni"), ("panneau_haut", -1.03, 4.475, 1.50, .02, .62, .80, "bois_verni"), ("panneau_bas", -1.03, 4.475, .52, .02, .62, .62, "bois_verni"),
                                      ("plaque", -1.028, 4.86, 1.02, .008, .04, .18, "fer"), ("poignee", -1.0, 4.835, 1.05, .018, .11, .018, "fer")) if not salon else ():
        c = mesh("porte_salon_" + n, cube, ue(x, y, z), scale=unreal.Vector(sx, sy, sz), folder="Provisoire", mat=m).static_mesh_component
        c.set_collision_profile_name("NoCollision")

    def sound(name, wave, at, vol=1.0, near=None, far=0, auto=False):
        a = spawn(unreal.AmbientSound, name, at, folder="Sons"); c = a.audio_component
        c.set_sound(unreal.load_asset(snd(wave))); c.set_editor_property("volume_multiplier", vol); c.set_editor_property("auto_activate", auto)
        if near:
            c.set_editor_property("override_attenuation", True); c.set_editor_property("attenuation_overrides", attenuation(near, far))
        else:
            c.set_editor_property("allow_spatialization", False)
        return a
    door = ue(0, 11.0, 1.1)
    beds = dict(Pluie=sound("pluie", "pluie_boucle", ue(0, 5, 2)), Vent=sound("vent", "vent_boucle", ue(0, 5, 2)), Nappe=sound("nappe", "nappe_boucle", ue(0, 5, 2)), Coeur=sound("coeur", "coeur_boucle", ue(0, 5, 2)),
                Tonalite=sound("tonalite", "tonalite_boucle", ue(.72, 2.8, .85), near=40, far=600), Souffle=sound("souffle", "souffle_boucle", door, near=80, far=300))
    sound("bourdon_ampoule", "bourdon_ampoule_boucle", ue(0, 2.6, 2.4), .5, 40, 700, True)

    use = {}
    for n, text, at, reach, on in (("miroir", "Soulever le voile", (.86, 2.75, 1.5), 140, True), ("telephone", "Raccrocher", (.76, 2.6, .86), 130, True), ("entree", "Sortir", (.3, 0, 1.1), 150, True),
                                   ("salon", "Entrer au salon", (-1.0, 4.475, 1.15), 130, True), ("porte", "Ouvrir la vieille porte", (.22, 11.1, 1.05), 160, True), ("ecouter", "Écouter à la porte", (-.20, 11.1, 1.45), 150, False)):
        if n == "salon" and salon:
            continue
        use[n] = spawn(cls("BP_Interaction"), "action_" + n, ue(*at), folder="Jeu", Id=ID[n], Texte=text, Portee=float(reach), Actif=on)
    every = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    lamp = next(a for a in every if isinstance(a, unreal.PointLight) and a.get_actor_label() == "ampoule")
    glass = next(a for a in every if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label() == "ampoule")
    spawn(cls("BP_Couloir"), "couloir", ue(0, 5, 1), folder="Jeu", Ampoule=lamp, VerreAmpoule=glass, Force=lamp.light_component.get_editor_property("intensity"), Ecouter=use["ecouter"], Porte=door, **beds)
