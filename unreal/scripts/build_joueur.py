"""Player, sounds, interactions and on-screen text. Run in the editor through build_couloir.py (step "joueur").

The editor must run in English (-culture=en): Blueprint node names are translated and the graphs below use the English ones.
Every Blueprint is rebuilt from the text in this file, so change the graphs here and not in the editor.
Values come from the mock-up: game/scripts/joueur.gd, recit.gd, sons.gd.
"""
import functools, hashlib, importlib, json, math, os, re, sys
import unreal
from editor_toolset.toolsets.actor import ActorTools
import toolset_registry
from editor_toolset.toolsets import blueprint_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
DIR, SND, MAT = "/Game/Joueur", "/Game/Commun/Sons", "/Game/Commun/Matieres"
EAL, AT = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools()
SOUNDS = ["pas_carreaux_%d" % i for i in range(1, 6)] + ["pluie_boucle", "vent_boucle", "nappe_boucle", "tonalite_boucle", "bourdon_ampoule_boucle", "souffle_boucle", "coeur_boucle",
          "serrure", "frappe", "frappe_forte", "voix_porte", "porte_claque", "porte_grince", "bracelets", "cri", "ampoule_claque", "cri_teryel_1", "chute_plafond"]


def snd(n):
    return "%s/S_%s" % (SND, n)


def ref(path):
    return "%s.%s" % (path, path.split("/")[-1])


# ------------------------------------------------------------------ sounds
def import_sounds(names):
    """names: {asset name: file name without .ogg}, looked for in game/assets/audio and its folders. Only the files that changed are read again."""
    tasks, marks = [], {}
    for n, f in names.items():
        p = next(q for q in (os.path.join(ROOT, "game/assets/audio", d, f + ".ogg") for d in ("", "maison", "chasse", "teryel", "moulin", "source", "foret", "ecole")) if os.path.exists(q)); mark = hashlib.md5(open(p, "rb").read()).hexdigest()[:12]
        if EAL.does_asset_exist(snd(n)) and EAL.get_metadata_tag(unreal.load_asset(snd(n)), "Ghriba") == mark:
            continue
        t = unreal.AssetImportTask(); marks[n] = mark
        for k, v in dict(filename=p, destination_path=SND, destination_name="S_" + n, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        tasks.append(t)
    AT.import_asset_tasks(tasks)
    for n, mark in marks.items():
        s = unreal.load_asset(snd(n)); assert isinstance(s, unreal.SoundWave), "sound not imported: " + n
        s.set_editor_property("looping", n.endswith("_boucle")); EAL.set_metadata_tag(s, "Ghriba", mark); EAL.save_loaded_asset(s, False)


def sounds():
    import_sounds({n: n for n in SOUNDS})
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
CLASSES = {}                                                                 # (Blueprint, variable) -> class of the Blueprint it points to


def first(bp, much=.07):
    """What the story needs is aimed at before the small things lying around it."""
    B.get_default_object(bp).set_editor_property("Priorite", much); return bp


def blueprint(name, parent, variables=(), components=()):
    """Empty Blueprint with its variables. variables: (name, type or class, default)."""
    p = "%s/%s" % (DIR, name)
    bp = unreal.load_asset(p) or B.create(DIR, name, parent if isinstance(parent, unreal.Class) else parent.static_class())
    for g in B.list_graphs(bp):                                              # a cast to a Blueprint that was never saved comes back broken, and nothing compiles until it is gone
        for n in B.find_nodes(g):
            if "bad cast" in str(n.get_node_title()).lower():
                B.delete_node(n)
    have = B.list_variables(bp)
    for n, t, _ in variables:
        k = (t[0] if isinstance(t, list) else t)
        if isinstance(k, unreal.Class) and k.get_path_name().startswith("/Game/"):
            CLASSES[(bp.get_path_name(), n)] = k.get_path_name()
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


# Finding a node by its name costs the editor 0.1 to 0.4 s, making it from its function 1 ms. A shortcut that does not give the node of that name is reported once, then no longer used.
_A, _S, _P, _K, _M, _L, _H = ("/Script/Engine.%s:" % c for c in ("Actor", "SceneComponent", "PlayerController", "KismetSystemLibrary", "KismetMathLibrary", "KismetStringLibrary", "HUD")); _G = "/Script/Engine.GameplayStatics:"
DIRECT = {"Actor|GetActorOfClass": _G + "GetActorOfClass", "Actor|GetAllActorsOfClass": _G + "GetAllActorsOfClass", "Actor|GetAllActorswithTag": _G + "GetAllActorsWithTag", "Game|GetPlayerPawn": _G + "GetPlayerPawn", "Game|GetPlayerController": _G + "GetPlayerController",
          "Game|GetStreamingLevel": _G + "GetStreamingLevel", "Game|IsStreamingStatePending": "/Script/Engine.LevelStreaming:IsStreamingStatePending", "Game|IsLevelVisible": "/Script/Engine.LevelStreaming:IsLevelVisible", "Audio|PlaySoundatLocation": _G + "PlaySoundAtLocation", "Pawn|Components|CharacterMovement|StopMovementImmediately": "/Script/Engine.MovementComponent:StopMovementImmediately", "Actor|GetComponentbyClass": _A + "GetComponentByClass", "Transformation|GetActorLocation": _A + "K2_GetActorLocation", "Transformation|SetActorLocation": _A + "K2_SetActorLocation",
          "Transformation|GetActorRotation": _A + "K2_GetActorRotation", "Transformation|SetActorRotation": _A + "K2_SetActorRotation", "Transformation|SetActorScale3D": _A + "SetActorScale3D", "Rendering|SetActorHiddenInGame": _A + "SetActorHiddenInGame",
          "Collision|SetActorEnableCollision": _A + "SetActorEnableCollision", "Rendering|SetVisibility": _S + "SetVisibility", "Transformation|GetWorldLocation": _S + "K2_GetComponentLocation", "Transformation|GetWorldRotation": _S + "K2_GetComponentRotation",
          "Transformation|GetForwardVector": _S + "GetForwardVector", "Transformation|GetRightVector": _S + "GetRightVector", "Transformation|GetUpVector": _S + "GetUpVector", "Transformation|SetWorldLocation": _S + "K2_SetWorldLocation",
          "Game|Player|IsInputKeyDown": _P + "IsInputKeyDown", "Game|Player|WasInputKeyJustPressed": _P + "WasInputKeyJustPressed", "Utilities|FlowControl|Delay": _K + "Delay", "Rendering|Components|Light|SetIntensity": "/Script/Engine.LightComponent:SetIntensity",
          "Math|Float|Clamp(Float)": _M + "FClamp", "Math|Float|Floor": _M + "FFloor", "Math|Float|Max(Float)": _M + "FMax", "Math|Float|Min(Float)": _M + "FMin", "Math|Float|Absolute(Float)": _M + "Abs", "Math|Vector|MakeVector": _M + "MakeVector",
          "Math|Vector|BreakVector": _M + "BreakVector", "Math|Rotator|MakeRotator": _M + "MakeRotator", "Math|Trig|Sin(Radians)": _M + "Sin", "Math|Trig|Cos(Radians)": _M + "Cos", "Math|Interpolation|FInterpTo": _M + "FInterpTo",
          "Math|Interpolation|FInterptoConstant": _M + "FInterpTo_Constant", "Utilities|Struct|MakeLinearColor": _M + "MakeColor", "Utilities|String|Append": _L + "Concat_StrStr", "Utilities|String|IsEmpty": _L + "IsEmpty", "Utilities|String|ToString(Integer)": _L + "Conv_IntToString", "Utilities|String|StringToName": _L + "Conv_StringToName", "Math|Float|Round": _M + "Round",
          "Math|Boolean|NOTBoolean": _M + "Not_PreBool", "Math|Boolean|ANDBoolean": _M + "BooleanAND", "Math|Boolean|ORBoolean": _M + "BooleanOR", "Math|Rotator|CombineRotators": _M + "ComposeRotators", "Transformation|SetWorldRotation": _S + "K2_SetWorldRotation",
          "SystemLibrary!!Utilities|IsValid": _K + "IsValid", "Utilities|Array|ForEachLoop": "macro:/Engine/EditorBlueprintResources/StandardMacros.StandardMacros:ForEachLoop",
          "Utilities|GetDisplayName": _K + "GetDisplayName", "Development|ExecuteConsoleCommand": _K + "ExecuteConsoleCommand",
          "HUD|DrawRect": _H + "DrawRect", "HUD|DrawTexture": _H + "DrawTexture", "HUD|DrawText": _H + "DrawText"}
SLOW, SEARCHED = set(), {}                                                   # shortcuts that failed; how many times each node was searched by name: what to add to DIRECT


def direct(g, t, var=None):
    """The node t, made without searching for it, or None. var: class of the Blueprint that owns the member, when it is not this one."""
    if (t, var) in SLOW:
        return None
    ed, n = unreal.BlueprintGraphEditor.get_graph_editor(g), None; own = unreal.Blueprint.cast(g.get_outer()).generated_class().get_path_name(); full = t
    if t.startswith("Class|BP_"):                                            # member of another Blueprint: the search does not list it
        _, c, m = t.split("|"); d = next((k + "/" + c for k in (DIR, "/Game/Commun/Jeu", "/Game/Teryel") if EAL.does_asset_exist(k + "/" + c)), None)
        if d:
            var = unreal.load_asset(d).generated_class().get_path_name(); t = ("Variables|Default|" if m[:3] in ("Get", "Set") else "CallFunction|") + m
    try:
        if t == "Utilities|FlowControl|Branch":
            return ed.add_branch_node()
        if t.startswith(("Variables|Default|Get", "Variables|Default|Set")):
            n = (ed.add_get_member_variable_node if t[18:21] == "Get" else ed.add_set_member_variable_node)(t[21:], *([var] if var else []))
        elif t.startswith("CallFunction|"):
            n = ed.add_call_function_node("%s:%s" % (var or own, t[13:]))
        elif DIRECT.get(t, "").startswith("macro:"):
            n = ed.add_macro_node(DIRECT[t][6:])
        elif DIRECT.get(t):
            n = ed.add_call_function_node(DIRECT[t])
        else:
            return None
        got = B._get_node_info(n); same = got.type_id.split("|")[-1].lower() == t.split("|")[-1].lower() and (got.input_pins or got.output_pins)
    except AttributeError:
        same = False
    if same:
        return n
    if n:
        B.delete_node(n)
    SLOW.add((full, None if full != t else var)); unreal.log("GHRIBA slow node: %s %s" % (full, var or "")); return None


FORCE = False                                                                # True: every graph is written again
MADE = os.path.join(ROOT, "build/unreal/graphes.json")


def write(graph, code):
    """write_graph(), unless the same text already made this graph: an editor stuck two minutes for one line changed elsewhere is two minutes lost for everyone."""
    done = json.load(open(MADE, encoding="utf8")) if os.path.exists(MADE) else {}; key = graph.get_path_name(); mark = hashlib.md5(code.encode()).hexdigest(); nodes = B.find_nodes(graph)
    if not FORCE and done.get(key) == [mark, len(nodes)] and not any("bad cast" in str(n.get_node_title()).lower() for n in nodes):       # a cast to a Blueprint that was never saved comes back broken
        return
    done.pop(key, None); json.dump(done, open(MADE, "w", encoding="utf8")); write_graph(graph, code)
    done[key] = [mark, len(B.find_nodes(graph))]; json.dump(done, open(MADE, "w", encoding="utf8"), indent=0)


def write_graph(graph, code):
    """Epic's text -> graph tool, plus "variable::Member" to reach a member of the Blueprint a variable points to. Any warning stops the build."""
    def create(g, t, pos):
        if "::" not in t and ("!!" not in t or t in DIRECT):
            n = direct(g, t)
            if n:
                n.set_node_pos(pos); return n
        SEARCHED[t] = SEARCHED.get(t, 0) + 1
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
        var, member = t.split("::"); hold = CLASSES.get((g.get_outer().get_path_name(), var))
        n = direct(g, ("Variables|Default|" if member[:3] in ("Get", "Set") else "CallFunction|") + member, hold) if hold else None
        if n:
            n.set_node_pos(pos); return n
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
    drop = set(have) - {n for n, _ in params} - {"then"}
    if drop:                                                                 # renamed or dropped: the calls written before still carry it and would not compile. They go too, and the graphs they were in are written again
        for h in B.list_graphs(bp):
            for n in (list(B.find_nodes(h)) if h.get_name() != name else ()):
                if n.get_node_title().split("\n")[0].strip() == name:
                    B.delete_node(n)
        for n in drop:
            B.remove_function_param(g, n, True)
    write(g, dsl("(fn %s (%s)\n%s)" % (name, " ".join(n for n, _ in params), body)))


def events(bp, body):
    g = B.get_graph(bp, "EventGraph"); there = {x.get_node_title().split("\n")[0] for x in B.find_nodes(g, entry_points_only=True)}; names = re.findall(r"\(event Custom\|(\w+)", body)
    for i, n in enumerate(n for n in names if n not in there):               # all of them first, so that any event can call any other
        B.create_node(g, "AddEvent|Custom|" + n, unreal.IntPoint(0, 600 * i))
    B.compile_blueprint(bp)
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


TERYEL = "/Game/Teryel/BP_Teryel"                                            # made by build_teryel.py
PI = 3.14159265
SIN, COS, V3, ROT = "Math|Trig|Sin(Radians)", "Math|Trig|Cos(Radians)", "Math|Vector|MakeVector", "Math|Rotator|MakeRotator"


# ------------------------------------------------------------------ things to look at and use
ID = dict(telephone=1, miroir=2, entree=3, salon=4, porte=5, ecouter=6)


def interaction():
    """Utilise: E was pressed on it (the object clears it). Tenu: E is held on it. Souris: the object takes the mouse. Garde: it stays the target until it lets go. Sur: tag of the thing it belongs to, which never hides it."""
    return blueprint("BP_Interaction", unreal.Actor, [("Priorite", "float", 0.0), ("Sur", "name", None), ("Id", "int", 0), ("Texte", "string", None), ("Portee", "float", 150.0), ("Actif", "bool", True), ("Utilise", "bool", False), ("Tenu", "bool", False), ("Souris", "bool", False), ("Garde", "bool", False)])


# ------------------------------------------------------------------ the corridor: bulb, sounds, subtitles, the old door
def saved():
    """What a saved game holds. Everything else follows from what is known: see BP_Etape and the mechanisms."""
    return blueprint("BP_Sauvegarde", unreal.SaveGame, [("Connait", ["string"], None), ("Etat", "int", 0), ("Ou", "Vector", None), ("Cap", "float", 0.0)])


# the visit: what has to be known for every door to be open and the power on. Nothing is saved, nobody hunts
VISITE = ("porte_ouverte", "apparition", "feu_ranime", "cuisine_ouverte", "courant", "planche_haut", "planche_bas", "chambre_ouverte", "armoire", "chaine", "paille")
SITES = dict(couloir="Couloir", salon="Salon", axxam="Vieille maison", cuisine="Cuisine", cour="Cour", chambre="Chambre", salle_eau="Salle d'eau", facade="Façade", moulin="Moulin", source="Source", sous_sol="Sous-sol", foret="Forêt", ecole="École")


def sites():
    """(name, where the player stands, yaw) for each stop of the visit, from the cameras of build_maison; only the places that have a level."""
    import enigmes, build_maison as bm
    D = bm.data(); out = [("Couloir", unreal.Vector(0, -80, 87), -90.0)]
    for l, name in SITES.items():
        if l in bm.CAMERAS and l in D["lieux"] and EAL.does_asset_exist("%s/%s" % (bm.folder(l, D), D["lieux"][l])):
            cams = bm.CAMERAS[l]; keep = cams if l in ("sous_sol", "facade", "moulin", "source", "foret", "ecole") else cams[:1]
            for tag, a, b in keep:
                x, y, z = enigmes.monde(l, a); out.append((name if len(keep) == 1 else "%s : %s" % (name, dict(garde_manger="garde-manger", vallee="vallée", arrivee="arrivée", entree="entrée", oeil="œil", chene="chêne creux", clairiere="clairière", preau="préau", fond="le dernier rang").get(tag, tag)), unreal.Vector(100 * x, -100 * y, 100 * z - EYE), math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))))
    return out


def corridor(BI, BS):
    import lumieres, build_maison as bm; importlib.reload(lumieres)
    A = unreal.AmbientSound; T = unreal.load_asset(TERYEL) if EAL.does_asset_exist(TERYEL) else None      # without her, the same scenes play with the lights and the sounds alone
    has = {str(v) for v in B.list_variables(T)} if T else set()
    bp = blueprint("BP_Couloir", unreal.Actor, [
        ("SousTitre", "string", None), ("FinSousTitre", "float", 0.0), ("Cible", BI.generated_class(), None), ("Aide", "string", None), ("Etat", "int", 0), ("Occupe", "bool", False), ("Temps", "float", 0.0),
        ("Ampoule", unreal.PointLight, None), ("VerreAmpoule", unreal.StaticMeshActor, None), ("Force", "float", 300.0), ("Niveau", "float", 1.0), ("Scintille", "float", 0.0),
        ("Pluie", A, None), ("Vent", A, None), ("Nappe", A, None), ("Tonalite", A, None), ("Souffle", A, None), ("Coeur", A, None), ("Ecouter", BI.generated_class(), None), ("Porte", "Vector", None),
        ("Connait", ["string"], None), ("Depuis", "float", 0.0), ("Coups", "float", 0.0), ("AEcoute", "bool", False), ("EtatCoup", "int", 0), ("Battant", unreal.StaticMeshActor, None), ("Angle", "float", 0.0), ("AngleBut", "float", 0.0), ("VitessePorte", "float", 34.0),
        ("Noir", "float", 0.0), ("NoirBut", "float", 0.0), ("Voyage", "bool", False), ("Voile", "bool", False), ("VoileDepuis", "float", 0.0), ("Calme", "float", 0.0), ("Paquets", ["name"], ["Couloir"] + list(bm.data()["lieux"].values())), ("VueLune", "float", 0.0), ("Brume", "float", 0.0), ("VueLampes", "float", 0.0), ("Vues", ["name"], None), ("Vu", "bool", False), ("Ouvertes", "int", 0), ("Arrivee", "bool", False), ("But", "Vector", None), ("Message", "string", None), ("Feu", "float", 1.0), ("Tele", "float", 0.0), ("Retour", "Vector", unreal.Vector(-20, -800, 90)), ("Fini", "bool", False), ("Titre", "bool", True), ("Essai", "bool", False), ("Existe", "bool", False), ("Connus", "int", 0), ("Garde", BS.generated_class(), None), ("Traque", "bool", False), ("Bruit", "Vector", None), ("BruitForce", "float", 0.0), ("Visite", "bool", False), ("Saisi", "bool", False), ("CapSaisi", "float", 0.0), ("OuPrise", "Vector", None)] + ([("Elle", T.generated_class(), None)] if T else []))
    joueur = "(Game|GetPlayerPawn 0)"
    show = lambda x, y, z, g: '(Elle::Montrer :self $Elle :Ou (%s %s %s %s) :Vers (Transformation|GetActorLocation :self %s) :Geste "%s")' % (V3, x, y, z, joueur, g) if T else ""
    hide = "(Elle::Cacher :self $Elle)" if T else ""
    play = lambda s, at, vol=1.0, pitch=1.0: '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :PitchMultiplier %s :AttenuationSettings "%s")' % (ref(snd(s)), at, vol, pitch, ref(SND + "/ATT_Piece"))
    wait = lambda t: "(Utilities|FlowControl|Delay %s)" % t
    bed = lambda f, v, d, a="": '(AudioComponent!!Audio|Components|Audio|%s :self (Class|AmbientSound|GetAudioComponent :self $%s) :%sDuration %s %s)' % (f, v, f, d, a)
    level = lambda v, x, d=.8: bed("AdjustVolume", v, d, ":AdjustVolumeLevel %s" % x)
    start = lambda v, x, d=.8: bed("FadeIn", v, d, ":FadeVolumeLevel %s" % x)
    stop = lambda v, d=.8: bed("FadeOut", v, d, ":FadeVolumeLevel 0.0")
    here = "(Transformation|GetActorLocation :self $Cible)"; at_him = "(Transformation|GetActorLocation :self (Game|GetPlayerPawn 0))"
    LEGS = '(Actor|GetComponentbyClass :self (Game|GetPlayerPawn 0) :ComponentClass "/Script/Engine.CharacterMovementComponent")'
    # she takes his face in her hands ("saisie": the hands close after 0.4 s, 85 cm in front of her). She steps back to the right distance; when he was hidden, he is pulled in front of her instead. She comes in at full speed: without the stop she slides through him
    if T:
        import build_teryel; importlib.reload(build_teryel)
        func(bp, "Empoigner", [], """
      (bind la (Transformation|GetActorLocation :self $Elle))
      (bind (x y z) (Math|Vector|BreakVector la))
      (bind (px py pz) (Math|Vector|BreakVector %(lui)s))
      (bind (dx dy dz) (Math|Vector|BreakVector (Math|Vector|Normalize (%(v)s (- x px) (- y py) 0.0))))
      (bind cache (< (Math|Vector|VectorLengthXY (- la %(lui)s)) 60.0))
      (@OuPrise (select cache (%(v)s x y (- z %(demi)s)) (%(v)s (+ px (* dx %(loin)s)) (+ py (* dy %(loin)s)) (- z %(demi)s))))
      (@CapSaisi (select cache (+ 180.0 (.yaw (Transformation|GetActorRotation :self $Elle))) (.yaw (Math|Rotator|FindLookatRotation %(lui)s la))))
      (Pawn|Components|CharacterMovement|DisableMovement :self %(jambes)s)
      (if cache
        (Collision|SetActorEnableCollision :self (Game|GetPlayerPawn 0) :bNewActorEnableCollision false)
        (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation (- (+ $OuPrise (%(v)s 0.0 0.0 86.0)) (* (Math|Vector|GetForwardVector (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw $CapSaisi)) %(loin)s)) :bTeleport true))
      (@Saisi true)
      (Elle::Montrer :self $Elle :Ou $OuPrise :Vers (- $OuPrise (* (Math|Vector|GetForwardVector (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw $CapSaisi)) 100.0)) :Geste "saisie")
      (Pawn|Components|CharacterMovement|StopMovementImmediately :self %(siennes)s)"""
             % dict(lui=at_him, v=V3, rot=ROT, jambes=LEGS, siennes=LEGS.replace("(Game|GetPlayerPawn 0)", "$Elle"), demi=build_teryel.HALF + build_teryel.FLOAT, loin=85.0 * getattr(build_teryel, "S", 1.0)))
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
    knows = lambda n: '(Utilities|Array|ContainsItem :TargetArray $Connait :ItemToFind "%s")' % n
    learn = lambda n: '(Utilities|Array|AddUnique :TargetArray $Connait :NewItem "%s")' % n
    state = lambda n: "(@Etat %d) (@Depuis 0.0) (@Coups 0.0)" % n
    cle, tag = knows("objet:La clé de la vieille maison"), lambda t: '(Actor|GetAllActorswithTag :Tag "%s")' % t
    comp = lambda c: '(Actor|GetComponentbyClass :self a :ComponentClass "/Script/Engine.%s")' % c
    # the door turns on its hinge towards AngleBut; what blocks the way follows
    # the moon outside costs 5 ms and is not seen from the corridor, the living room, the bedroom and the old house: their windows have lights of their own
    F = "Rendering|Components|ExponentialHeightFog|"; mist = lambda b: """
          (%sSetFogDensity :self c :Value %s) (%sSetFogCutoffDistance :self c :Value %s) (%sSetFogInscatteringColor :self c :Value (Utilities|Struct|MakeLinearColor %s %s %s 1.0))
          (Rendering|VolumetricFog|SetVolumetricFogDistance :self c :NewValue %s) (Rendering|VolumetricFog|SetVolumetricFogExtinctionScale :self c :NewValue %s)
          (Rendering|VolumetricFog|SetVolumetricFogEmissive :self c :NewValue (Utilities|Struct|MakeLinearColor %s %s %s 1.0))""" % (F, b[0], F, b[4], F, *b[3], b[1], b[2], *bm.glow(b))
    func(bp, "Embrumer", [("Ou", "float")], """
      (@Brume Ou)
      (for f (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.ExponentialHeightFog")
        (bind c (Actor|GetComponentbyClass :self f :ComponentClass "/Script/Engine.ExponentialHeightFogComponent"))
        (if (== Ou 1.0) %s
        (elif (== Ou 2.0) %s
        (elif (== Ou 3.0) %s
        (else %s)))))
      (for s (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.SkyLight") (Rendering|Components|SkyLight|RecaptureSky :self (Actor|GetComponentbyClass :self s :ComponentClass "/Script/Engine.SkyLightComponent")))
      (bind lampe (Actor|GetComponentbyClass :self (Game|GetPlayerPawn 0) :ComponentClass "/Script/Engine.SpotLightComponent"))
      (if (SystemLibrary!!Utilities|IsValid lampe) (Rendering|Components|Light|SetVolumetricScatteringIntensity :self lampe :NewIntensity (select (== Ou 1.0) 0.2 0.35)))
      (if (or (== Ou 1.0) (== Ou 3.0)) %s (else %s))""" % (*(mist(bm.BRUMES[n]) for n in ("foret", "ecole", "grotte", "maison")), level("Pluie", .001, 2) + level("Vent", .001, 2), level("Pluie", .55, 2) + level("Vent", .35, 2)))
    func(bp, "Lune", [], """
      (@VueLune $Temps)
      (bind (x y z) (Math|Vector|BreakVector (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0))))
      (bind dedans (and (and (and (< x 95.0) (> x -650.0)) (and (< y -150.0) (> y -1850.0))) (and (< z 320.0) (> z -120.0))))
      (for a (Actor|GetAllActorswithTag :Tag "lune_dehors") (Rendering|SetActorHiddenInGame :self a :bNewHidden dedans))
      (bind brume (select (< y -30000.0) (select (< y -50520.0) 3.0 1.0) (select (> y 30000.0) 2.0 0.0)))
      (if (!= brume $Brume) (CallFunction|Embrumer :Ou brume))
      (bind moulin (and (and (> x 39950.0) (< x 41050.0)) (and (< y 20.0) (> y -650.0))))
      (for r (Actor|GetAllActorswithTag :Tag "rayon_dedans") (Rendering|SetActorHiddenInGame :self r :bNewHidden (not moulin)))""")
    # a lamp behind a wall costs as much as the one overhead: only the ones that can be seen from this room, through the doors that are open, stay lit (lumieres.py worked out which)
    name = lambda t: "(Utilities|String|StringToName :InString %s)" % t; where = '"%s"' % lumieres.ROOMS[-1][0]
    for n, a, b in reversed(lumieres.ROOMS[:-1]):
        far = [("(> %s %.1f)" if w == 0 else "(< %s %.1f)") % (q, v[i]) for i, q in enumerate("xyz") for w, v in enumerate((a, b)) if abs(v[i]) not in (9999, 99999)]
        where = '(select %s "%s" %s)' % (functools.reduce(lambda u, v: "(and %s %s)" % (u, v), far), n, where)
    seen = lambda d: "(@Ouvertes (+ $Ouvertes 1)) (Utilities|Array|Add $Vues %s)" % name('(Utilities|String|Append (Utilities|String|Append "vue:" ou) "+%s")' % d)
    leaf = lambda d: """      (for a %s
        (bind (roulis tangage lacet) (Math|Rotator|BreakRotator (Transformation|GetWorldRotation :self %s)))
        (if (> (+ (Math|Float|Absolute(Float) roulis) (+ (Math|Float|Absolute(Float) tangage) (Math|Float|Absolute(Float) lacet))) 1.0) %s))""" % (tag("piece:" + d), comp("StaticMeshComponent"), seen(d))
    func(bp, "Lampes", [], """
      (@VueLampes $Temps)
      (bind (x y z) (Math|Vector|BreakVector (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0))))
      (bind ou %s)
      (@Ouvertes 0)
      (Utilities|Array|Clear $Vues)
      (Utilities|Array|Add $Vues %s)
%s
      (if (> (Math|Float|Absolute(Float) $Angle) 1.0) %s)
      (if (> $Ouvertes 1) (Utilities|Array|Add $Vues %s))
      (for l %s
        (@Vu false)
        (for v $Vues (if (Actor|ActorHasTag :self l :Tag v) (@Vu true)))
        (Rendering|SetActorHiddenInGame :self l :bNewHidden (not $Vu)))""" % (where, name('(Utilities|String|Append "vue:" ou)'), "\n".join(leaf(d) for d in lumieres.PASSAGES if d != "porte_ancienne"), seen("porte_ancienne"),
          name('(Utilities|String|Append (Utilities|String|Append "vue:" ou) "+2")'), tag("compte")))
    func(bp, "Tourner", [("Dt", "float")], """
      (if (!= $Angle $AngleBut)
        (@Angle (Math|Interpolation|FInterptoConstant $Angle $AngleBut Dt $VitessePorte))
        (Transformation|SetActorRotation :self $Battant :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw $Angle))
        (for a %(bloc)s (Collision|SetActorEnableCollision :self a :bNewActorEnableCollision (< (Math|Float|Absolute(Float) $Angle) 40.0))))""" % dict(rot=ROT, bloc=tag("bloc_porte")))
    func(bp, "Television", [("Allumee", "bool")], "      (for a %s (Rendering|SetVisibility :self %s :bNewVisibility Allumee :bPropagateToChildren true))" % (tag("tele"), comp("SceneComponent")))
    func(bp, "Sauver", [], """
      (@Connus (Utilities|Array|Length $Connait))
      (if (not $Essai)
        (Utilities|Casting|CastToBP_Sauvegarde :Object (SaveGame|CreateSaveGameObject :SaveGameClass "%(cls)s")
          (:then
            (Class|BP_Sauvegarde|SetConnait :self _asbp_sauvegarde :Connait $Connait)
            (Class|BP_Sauvegarde|SetEtat :self _asbp_sauvegarde :Etat $Etat)
            (Class|BP_Sauvegarde|SetOu :self _asbp_sauvegarde :Ou (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0)))
            (Class|BP_Sauvegarde|SetCap :self _asbp_sauvegarde :Cap (.yaw (Transformation|GetActorRotation :self (Game|GetPlayerPawn 0))))
            (SaveGame|SaveGametoSlot :SaveGameObject _asbp_sauvegarde :SlotName "ghriba" :UserIndex 0))))""" % dict(cls=DIR + "/BP_Sauvegarde.BP_Sauvegarde_C"))
    # a black screen as long as a place is loading. Unreal gives it a few milliseconds per image so as not to stutter: at 13 images per second a kitchen took more than five seconds to come, and one stood in the void. Nothing to see, nothing to spare: it takes all it wants
    func(bp, "Voiler", [], """
      (if (not $Voile) (Development|ExecuteConsoleCommand :Command "s.LevelStreamingActorsUpdateTimeLimit 40"))
      (@Voile true)
      (@VoileDepuis 0.0)
      (@Calme 0.0)
      (@Noir 1.0)""")
    # a place still seen and already changing is one that leaves: it takes its time, nobody waits for it
    func(bp, "Devoiler", [("Dt", "float")], """
      (@VoileDepuis (+ $VoileDepuis Dt))
      (@Calme (+ $Calme Dt))
      (for paquet $Paquets
        (bind lieu (Game|GetStreamingLevel :PackageName paquet))
        (if (SystemLibrary!!Utilities|IsValid lieu)
          (if (and (Game|IsStreamingStatePending :self lieu) (not (Game|IsLevelVisible :self lieu))) (@Calme 0.0))))
      (if (or (> $Calme 0.5) (> $VoileDepuis 20.0))
        (@Voile false)
        (Development|ExecuteConsoleCommand :Command "s.LevelStreamingActorsUpdateTimeLimit 8"))""")
    # back to the last thing learnt; a scene that was under way starts again from its beginning
    func(bp, "Charger", [], """
      (Utilities|Casting|CastToBP_Sauvegarde :Object (SaveGame|LoadGamefromSlot :SlotName "ghriba" :UserIndex 0)
        (:then
          (@Connait (Class|BP_Sauvegarde|GetConnait :self _asbp_sauvegarde))
          (@Etat (select (>= (Class|BP_Sauvegarde|GetEtat :self _asbp_sauvegarde) 5) (Class|BP_Sauvegarde|GetEtat :self _asbp_sauvegarde) (select (>= (Class|BP_Sauvegarde|GetEtat :self _asbp_sauvegarde) 1) 1 0)))
          (@Retour (Class|BP_Sauvegarde|GetOu :self _asbp_sauvegarde))
          (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation $Retour :bTeleport true)
          (CallFunction|Voiler)
          (@Connus (Utilities|Array|Length $Connait))
          (if (>= $Etat 5) (@AngleBut 104.0) (@VitessePorte 900.0))
          (if (== $Etat 6) (@Niveau 0.0))))""")
    events(bp, """
    (event EventBeginPlay
      %(trouver)s
      (CallFunction|Television :Allumee false)
      (@Existe (SaveGame|DoesSaveGameExist :SlotName "ghriba" :UserIndex 0))
      (CallFunction|Voiler)
      (@NoirBut 1.0)
      (@Message "GHRIBA")
      (@Aide (select $Existe "E : continuer          N : nouvelle partie          V : visiter les lieux" "E : commencer          V : visiter les lieux")))
    (event Custom|Continuer
      (@Titre false)
      (CallFunction|Charger)
      (@Message "")
      (@Aide "")
      %(debut)s
      %(w2)s
      (@NoirBut 0.0)
      (@VitessePorte 34.0))
    (event Custom|Visiter
      (@Visite true)
      (@Essai true)
      (@Traque true)
      %(ouvert)s
      (@Connus (Utilities|Array|Length $Connait))
      (@Etat 6)
      (@AngleBut 104.0)
      (@VitessePorte 900.0)
      (@Message "")
      (@Aide "T, R : lieu suivant, précédent     V : voler ou marcher     Espace, C : monter, descendre     L : tout éclairer     P : photo     Échap : quitter")
      (@Titre false)
      %(debut)s
      (@NoirBut 0.0))
    (event Custom|Commencer
      (@Titre false)
      (@Message "")
      (@Aide "")
      %(kabylie)s
      %(w3)s
      (@NoirBut 0.0)
      (Audio|ActivateReverbEffect :ReverbEffect "%(echo)s" :TagName "couloir" :Priority 0.0 :Volume 0.5 :FadeTime 0.5)
      %(lits)s
      %(w8)s
      %(arrivee)s
      %(w9)s
      (@Aide "ZQSD : marcher     Maj : courir     C : se baisser     E : agir     F : lampe     Tab : sac")
      %(w10)s
      (@Aide ""))
    (event EventTick (DeltaSeconds)
      (@Temps (+ $Temps DeltaSeconds))
      (@Depuis (+ $Depuis DeltaSeconds))
      (if $Voile (CallFunction|Devoiler :Dt DeltaSeconds)
      (else (@Noir (Math|Interpolation|FInterptoConstant $Noir $NoirBut DeltaSeconds 1.2))))
      (CallFunction|Lampe :Dt DeltaSeconds)
      (CallFunction|Tourner :Dt DeltaSeconds)
      (if (> (- $Temps $VueLune) 0.3) (CallFunction|Lune))
      (if (> (- $Temps $VueLampes) 0.15) (CallFunction|Lampes))
      %(attrapee)s
      (if (and (and (not $Titre) (not $Occupe)) (!= $Connus (Utilities|Array|Length $Connait))) (CallFunction|Sauver))
      (if (and $Voyage (not $Occupe)) (@Voyage false) (@Occupe true) (CallFunction|Voyager))
      (if $Arrivee
        (bind (hs sol) (Collision|LineTraceByChannel :Start (+ $But (%(v)s 0.0 0.0 60.0)) :End (- $But (%(v)s 0.0 0.0 200.0))))
        (if (and sol (not $Voile)) (@Arrivee false) (CallFunction|Arriver)))
      (if $Titre
        (bind pc (Game|GetPlayerController 0))
        (if %(oui)s (if $Existe (CallFunction|Continuer) (else (CallFunction|Commencer)))
        (elif %(neuf)s (CallFunction|Commencer)
        (elif %(visite)s (CallFunction|Visiter))))
      (elif (== $Etat 0)
        (if (and %(lettre)s %(cle)s) %(e1)s)
      (elif (== $Etat 5)
        (bind (jx jy jz) (Math|Vector|BreakVector (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0))))
        (if (and %(ranime)s (> jy -960.0)) %(e6)s (CallFunction|Apparition))
      (elif (== $Etat 1)
        (if (and (> $Depuis 3.0) (not $Occupe)) (@Occupe true) (CallFunction|PremiersCoups))
      (elif (or (== $Etat 2) (== $Etat 4))
        (@Coups (+ $Coups DeltaSeconds))
        (Ecouter::SetActif :self $Ecouter :Actif (and (not $AEcoute) (not $Occupe)))
        (if (> $Coups 14.5) (@Coups 0.0) (CallFunction|Frapper)
        (elif (and (and $AEcoute (== $Etat 2)) (and (> $Depuis 6.0) (not $Occupe))) (@Occupe true) (CallFunction|Silence)))))))))
    (event Custom|Apparition
      (CallFunction|Television :Allumee true)
      %(peur)s
      %(w05)s
      %(la)s
      %(tinte_loin)s
      %(w2c)s
      %(eclate)s
      (@Niveau 0.0)
      (@Scintille 1.0)
      %(w05)s
      %(hide)s
      %(w2b)s
      %(calme)s
      (CallFunction|Television :Allumee false)
      %(w1)s
      %(sait_vue)s)
    (event Custom|Voyager
      (@NoirBut 1.0)
      (Utilities|FlowControl|Delay 1.0)
      (Pawn|Components|CharacterMovement|DisableMovement :self %(jambes)s)
      (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation $But :bTeleport true)
      (CallFunction|Voiler)
      (@Retour $But)
      (Utilities|FlowControl|Delay 1.0)
      (@Arrivee true))
    (event Custom|Arriver
      (Utilities|FlowControl|Delay 1.2)
      (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation $But :bTeleport true)
      (Pawn|Components|CharacterMovement|SetMovementMode :self %(jambes)s :NewMovementMode "MOVE_Walking")
      (@NoirBut 0.0)
      (@Occupe false))
    (event Custom|Attraper
      (Utilities|FlowControl|Delay 0.06)
      %(empoigne)s
      %(crie)s
      (@FinSousTitre 0.0)
      %(etouffe)s
      %(w_prise)s
      (@Noir 1.0)
      (@NoirBut 1.0)
      %(hide)s
      %(lache)s
      (@Saisi false)
      %(w0)s
      %(tombe)s
      (@Message "Elle t'a senti avant de te voir.")
      %(w1)s
      (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation $Retour :bTeleport true)
      (Collision|SetActorEnableCollision :self (Game|GetPlayerPawn 0) :bNewActorEnableCollision true)
      (Pawn|Components|CharacterMovement|SetMovementMode :self %(jambes)s :NewMovementMode "MOVE_Walking")
      %(ambiance)s
      (@Message "")
      (@NoirBut 0.0)
      (@Occupe false))
    (event Custom|Sortir
      %(les_bracelets)s
      %(w2)s
      %(cle_entree)s
      %(w0)s
      %(grince_entree)s
      (@NoirBut 1.0)
      %(w3)s
      %(tout_baisse)s
      %(w1)s
      (@Fini true)
      (@Message "GHRIBA"))
    (event Custom|PremiersCoups
      %(frappe)s
      %(nappe_basse)s
      %(w1)s
      (CallFunction|Television :Allumee true)
      (@Scintille 0.6)
      %(w2b)s
      (@Occupe false)
      %(e2)s
      (CallFunction|Frapper))
    (event Custom|Frapper
      (@EtatCoup $Etat)
      %(frappe)s
      %(w2)s
      (if (== $Etat $EtatCoup)
        %(voix)s
        %(phrase)s
        %(w2c)s
        (if (and (== $Etat 4) (== $EtatCoup 4)) %(tinte)s)))
    (event Custom|Silence
      %(e3)s
      (CallFunction|Television :Allumee false)
      %(w6)s
      %(forte)s
      (@Scintille 1.2)
      (@Niveau 0.35)
      %(w7)s
      (@Niveau 1.0)
      (@AEcoute false)
      %(e4)s
      (@Occupe false)
      (CallFunction|Frapper))
    (event Custom|Ouvrir
      %(cle_tourne)s
      %(w0)s
      %(grince)s
      (@AngleBut 104.0)
      %(e5)s
      %(sait_ouverte)s
      %(w1)s
      (@Occupe false)
      %(personne)s)
    (event Custom|Mourir
      %(cle_tourne)s
      %(w0)s
      %(claque)s
      (@VitessePorte 900.0)
      (@AngleBut 108.0)
      %(w05)s
      (@Noir 1.0)
      (@NoirBut 1.0)
      (@FinSousTitre 0.0)
      (@Message "Tu as ouvert à la voix.")
      %(w1)s
      (@AngleBut 0.0)
      (Transformation|SetActorLocation :self (Game|GetPlayerPawn 0) :NewLocation (%(v)s -20.0 -800.0 90.0) :bTeleport true)
      (@Message "")
      %(w05)s
      (@NoirBut 0.0)
      (@VitessePorte 34.0)
      (@AEcoute false)
      %(e2)s
      (@Occupe false))
    (event Custom|Agir
      (bind id (Cible::GetId :self $Cible))
      (if (== id %(id_telephone)s)
          (Cible::SetActif :self $Cible :Actif false)
          %(coupe)s
          %(raccroche)s
      (elif (== id %(id_miroir)s)
 %(miroir)s
      (elif (== id %(id_entree)s)
 (if %(entier)s (if (not $Occupe) (@Occupe true) (CallFunction|Sortir)) (else %(verrou)s %(entree)s))
      (elif (== id %(id_salon)s)
 %(verrou2)s %(salon)s
      (elif (== id %(id_porte)s)
      (if (not $Occupe)
        (if (not %(cle)s) %(cle_bloque)s %(fermee)s
        (elif (< $Etat 2) %(pas_maintenant)s
        (elif (== $Etat 4) (@Occupe true) (Cible::SetActif :self $Cible :Actif false) (CallFunction|Ouvrir)
        (elif (< $Etat 4) (@Occupe true) (CallFunction|Mourir))))))
      (elif (== id %(id_ecouter)s)
      (if (not $Occupe)
        (@Occupe true)
        (Ecouter::SetActif :self $Ecouter :Actif false)
        %(baisse)s
        %(w3)s
        (if (== $Etat 4)
          %(tinte_fort)s
          %(ils_tintent)s
          %(w4)s
          %(remonte)s
          (@AEcoute true)
          (@Occupe false)
        (else
          %(souffle)s
          %(w4b)s
          %(respire)s
          %(w5)s
          %(remonte)s
          (@AEcoute true)
          (@Occupe false)))))))))))
    """ % dict({"id_" + k: v for k, v in ID.items()}, trouver='(@Elle (Actor|GetActorOfClass :ActorClass "%s.BP_Teryel_C"))' % TERYEL if T else "", attrapee="""(if (and (SystemLibrary!!Utilities|IsValid $Elle) (not $Occupe))
        (if (Elle::GetAttrape :self $Elle) (Elle::SetAttrape :self $Elle :Attrape false) (@Occupe true) (CallFunction|Attraper)))""" if "Attrape" in has else "",
               oui=pressed("E", "Enter", "Gamepad_FaceButton_Bottom"), neuf=pressed("N", "Gamepad_FaceButton_Left"), visite=pressed("V", "Gamepad_FaceButton_Top"), ouvert=" ".join(learn(n) for n in VISITE), debut=start("Pluie", .55, 2) + start("Vent", .35, 2) + start("Nappe", .45, 6) + '(Audio|ActivateReverbEffect :ReverbEffect "%s" :TagName "couloir" :Priority 0.0 :Volume 0.5 :FadeTime 0.5)' % ref(SND + "/ECHO_Couloir"),
               kabylie=say("Kabylie, novembre 1989.|Trois jours après l'enterrement de ta grand-mère.", 5), ranime=knows("feu_ranime"), entier=knows("objet:Le bracelet entier"), e6=state(6), peur=start("Coeur", .7), calme=stop("Coeur", 3), la=show(0, -360, 0, "attente"), hide=hide, tinte_loin=play("bracelets", "(%s 0.0 -360.0 100.0)" % V3, 1.0, .9), eclate=play("ampoule_claque", "(Transformation|GetActorLocation :self $Ampoule)"),
               sait_vue=learn("apparition"), crie=play("cri_teryel_1", at_him), empoigne="(CallFunction|Empoigner)" if T else "", lache="(Elle::SetAttrape :self $Elle :Attrape false)" if T else "", jambes=LEGS, w_prise=wait(1.5), tombe=play("chute_plafond", at_him, .9, .8),
               etouffe=level("Pluie", .08, .2) + level("Vent", .05, .2) + level("Nappe", .05, .2), ambiance=level("Pluie", .55, 2) + level("Vent", .35, 2) + level("Nappe", .45, 3), les_bracelets=play("bracelets", here), cle_entree=play("serrure", here), grince_entree=play("porte_grince", here), tout_baisse=level("Vent", .1, 3) + level("Nappe", .05, 3) + level("Pluie", .9, 3), echo=ref(SND + "/ECHO_Couloir"), v=V3, coupe=stop("Tonalite", .05), raccroche=play("serrure", here, .3, 1.6), miroir=say("Non. Si elle l'a couvert, c'est qu'elle avait une raison.", 4),
               verrou=play("serrure", here, .8, .8), entree=say("La porte ne s'ouvre plus.", 3), verrou2=play("serrure", here, .5, .9), salon=say("Coincée.", 2.5), cle_bloque=play("serrure", "$Porte", .7), fermee=say("Fermée à clé.", 2.5),
               pas_maintenant=say("Pas maintenant. Je n'ai rien à faire là-dedans.", 3), cle_tourne=play("serrure", "$Porte"), grince=play("porte_grince", "$Porte", .9), claque=play("porte_claque", "$Porte") + play("cri", "$Porte"),
               personne=say("Personne. Mais quelqu'un a allumé le feu.", 4), sait_ouverte=learn("porte_ouverte"), lettre=knows("lettre"), cle=cle, tinte=play("bracelets", "$Porte", .8), tinte_fort=play("bracelets", "$Porte"), ils_tintent=say("Les bracelets. Ils tintent.", 3.5),
               e1=state(1), e2=state(2), e3=state(3), e4=state(4), e5=state(5), w0=wait(.9), w05=wait(.5), w2b=wait(2.0), w2c=wait(2.6), nappe_basse=level("Nappe", .2),
               w1=wait(3.4), frappe=play("frappe", "$Porte"), w2=wait(2.9), voix=play("voix_porte", "$Porte", 1.0, "(select (== $Etat 4) 1.0 0.92)"), phrase=say("« Lli-yi tabburt, a yelli… »|Ouvre-moi la porte, ma fille.", 4.5),
               baisse=level("Pluie", .1) + level("Vent", .05) + level("Nappe", .15) + start("Coeur", .5), w3=wait(1.6), souffle=start("Souffle", 1.0), w4=wait(3.4), w4b=wait(3.6), respire=say("Quelqu'un respire, collé au bois. Aucun bracelet.", 4), w5=wait(2.6),
               remonte=stop("Souffle") + stop("Coeur") + level("Pluie", .55, 2) + level("Vent", .35, 2) + level("Nappe", .45, 2), w6=wait(3.0), forte=play("frappe_forte", "$Porte"), w7=wait(9.0),
               lits=play("porte_claque", "(%s 0.0 0.0 100.0)" % V3, .6) + start("Pluie", .55, 2) + start("Vent", .35, 2) + start("Nappe", .45, 6) + start("Tonalite", .5, 1), w8=wait(3.0),
               arrivee=say("La maison n'a pas changé.|Elle disait avoir laissé quelque chose pour moi, au salon.", 5), w9=wait(6.0), w10=wait(8.0)))
    return bp


# ------------------------------------------------------------------ the player: slow, heavy, always a little out of breath
WALK, RUN, EYE, MOUSE, TORCH = 155.0, 310.0, 75.0, 1.56, 300.0            # cm/s, cm above the capsule centre, degrees per mouse unit, candelas


# the ground of these places is beaten earth or rock: the steps sound different
EARTH = "false"
for _l in ("axxam", "cour", "sous_sol", "moulin", "source", "facade", "dehors", "foret", "piece:cour_ecole_sol", "piece:terrain_ecole"):
    EARTH = '(or %s (Actor|ActorHasTag :self sol :Tag "%s"))' % (EARTH, _l)

LEAVES = '(or (Actor|ActorHasTag :self sol :Tag "piece:foret_terrain") (or (Actor|ActorHasTag :self sol :Tag "piece:foret_sentier") (Actor|ActorHasTag :self sol :Tag "piece:chene_creux_sol")))'      # dead leaves, all the way up the wood


def player(BI, BC):
    import importlib, build_joueuse; body = importlib.reload(build_joueuse); has = body.pret()                 # her arms and legs: without them the game plays as before
    stops = sites()
    bp = blueprint("BP_Joueur", unreal.Character, [
        ("Yaw", "float", 0.0), ("Pitch", "float", 0.0), ("Phase", "float", 0.0), ("Temps", "float", 0.0), ("PasNumero", "int", 0), ("Pupille", "float", 1.0), ("Allumee", "bool", True), ("Pause", "bool", False), ("Tient", "bool", False), ("Fige", "bool", False),
        ("Main", "Rotator", None), ("Invite", "string", None), ("Score", "float", 0.0), ("Cible", BI.generated_class(), None), ("Couloir", BC.generated_class(), None), ("Sons", [unreal.SoundBase], None), ("SonsTerre", [unreal.SoundBase], None), ("SonsFeuilles", [unreal.SoundBase], None),
        ("Lit", "bool", False), ("Page", "string", None), ("Loin", "float", 45.0), ("Sac", "bool", False), ("Hauteur", "float", 85.0 + EYE), ("Cache", "bool", False), ("OeilCache", "Vector", None), ("CapCache", "float", 0.0), ("Souffle", "float", 10.0), ("Retient", "bool", False),
        ("Noms", ["string"], [n for n, _, _ in stops]), ("Points", ["Vector"], [q for _, q, _ in stops]), ("Caps", ["float"], [c for _, _, c in stops]), ("Lieu", "int", 0), ("Vole", "bool", False), ("Retombe", "bool", False), ("Attente", "float", 0.0), ("Eclaire", "bool", False), ("Regarde", "string", None), ("Empoigne", "float", 0.0)] + (body.variables() if has else []),
        [(unreal.PointLightComponent, "Phare"), (unreal.CameraComponent, "Camera"), (unreal.SpotLightComponent, "Lampe"), (unreal.StaticMeshComponent, "Examen"), (unreal.PointLightComponent, "Veilleuse")])
    if has:
        body.composants(sys.modules[__name__], bp); B.compile_blueprint(bp)
    d = B.get_default_object(bp)
    earth = ["pas_terre_%d" % i for i in range(1, 6)]; leaves = ["pas_feuilles_%d" % i for i in range(1, 6)]; import_sounds({n: n for n in earth + leaves}); d.set_editor_property("SonsFeuilles", [unreal.load_asset(snd(n)) for n in leaves])
    d.set_editor_property("Sons", [unreal.load_asset(snd("pas_carreaux_%d" % i)) for i in range(1, 6)]); d.set_editor_property("SonsTerre", [unreal.load_asset(snd(n)) for n in earth])
    d.capsule_component.set_editor_property("capsule_radius", 24.0); d.capsule_component.set_editor_property("capsule_half_height", 85.0)
    for k, v in dict(max_walk_speed=WALK, max_acceleration=900.0, max_walk_speed_crouched=85.0, crouched_half_height=40.0, braking_deceleration_walking=700.0, ground_friction=6.0, max_step_height=26.0).items():
        d.character_movement.set_editor_property(k, v)
    can = d.character_movement.get_editor_property("nav_agent_props"); can.set_editor_property("can_crouch", True); d.character_movement.set_editor_property("nav_agent_props", can)      # off by default: Crouch() then does nothing, and says nothing
    import build_physique
    for k, v in build_physique.PUSH.items():                                 # walking into a pot pushes it, does not throw it
        d.character_movement.set_editor_property(k, v)
    c = {x.get_name().replace("_GEN_VARIABLE", ""): x for x in ActorTools.get_components(d)}
    for k, v in dict(relative_location=unreal.Vector(0, 0, EYE), field_of_view=100.3, use_pawn_control_rotation=False).items():
        c["Camera"].set_editor_property(k, v)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=TORCH, inner_cone_angle=26.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True,
                     light_function_material=unreal.load_asset(MAT + "/M_Faisceau")).items():
        c["Lampe"].set_editor_property(k, v)
    c["Lampe"].set_light_color(unreal.LinearColor(1, .79, .51, 1))
    for k, v in dict(visible=False, cast_shadow=False, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False).items():
        c["Examen"].set_editor_property(k, v)
    c["Examen"].set_collision_profile_name("NoCollision")
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=1.4, attenuation_radius=120.0, source_radius=6.0, cast_shadows=False, visible=False, volumetric_scattering_intensity=0.0).items():
        c["Veilleuse"].set_editor_property(k, v)
    c["Veilleuse"].set_light_color(unreal.LinearColor(1, .84, .62, 1))
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=45.0, attenuation_radius=2500.0, source_radius=20.0, cast_shadows=False, visible=False, volumetric_scattering_intensity=0.0, relative_location=unreal.Vector(0, 0, EYE)).items():
        c["Phare"].set_editor_property(k, v)
    d.character_movement.set_editor_property("braking_deceleration_flying", 2500.0)

    look = "(bind pc (Game|GetPlayerController 0))\n"
    if has:
        body.jeu(sys.modules[__name__], bp)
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
    # C or left Ctrl, held: 1 m high, for the cellar; the eyes come down smoothly
    func(bp, "Accroupir", [("Dt", "float")], look + """
      (if %(bas)s (Character|Crouch) (else (Character|UnCrouch)))
      (@Hauteur (Math|Interpolation|FInterpTo $Hauteur (select (Variables|Character|GetIsCrouched) 70.0 %(haut)s) Dt 7.0))""" % dict(haut=85.0 + EYE, bas='(or (Game|Player|IsInputKeyDown :self pc :Key "C") (or (Game|Player|IsInputKeyDown :self pc :Key "LeftControl") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_RightThumbstick")))'))
    # breath, sway of the walk, one step sound per half cycle
    func(bp, "Bouger", [("Dt", "float")], """
      (bind s (Math|Vector|VectorLengthXY (Transformation|GetVelocity)))
      (if (> s 25.0)
        (@Phase (+ $Phase (* Dt (* %(pi)s (+ 1.05 (* s 0.0052))))))
        (if (!= (Math|Float|Floor (/ $Phase %(pi)s)) $PasNumero)
          (@PasNumero (Math|Float|Floor (/ $Phase %(pi)s)))
          (bind (sous marche) (Collision|LineTraceByChannel :Start (Transformation|GetActorLocation) :End (- (Transformation|GetActorLocation) (%(v)s 0.0 0.0 160.0))))
          (bind (b1 b2 b3 b4 b5 b6 b7 b8 b9 sol) (Collision|BreakHitResult sous))
          (bind terre (and marche %(terre)s))
          (bind feuilles (and marche %(feuilles)s))
          (bind numero (Math|Random|RandomIntegerinRange 0 4))
          (Audio|PlaySoundatLocation :Sound (select feuilles (Utilities|Array|Get(acopy) $SonsFeuilles numero) (select terre (Utilities|Array|Get(acopy) $SonsTerre numero) (Utilities|Array|Get(acopy) $Sons numero))) :Location (- (Transformation|GetActorLocation) (%(v)s 0.0 0.0 80.0))
            :VolumeMultiplier (* (select terre 1.7 1.0) (select (> s 200.0) 0.8 0.55)) :PitchMultiplier (Math|Random|RandomFloatinRange 0.92 1.08) :AttenuationSettings "%(att)s")
          (if (and (> s 200.0) (SystemLibrary!!Utilities|IsValid $Couloir))
            (if (< (Couloir::GetBruitForce :self $Couloir) 800.0)
              (Couloir::SetBruit :self $Couloir :Bruit (Transformation|GetActorLocation))
              (Couloir::SetBruitForce :self $Couloir :BruitForce 800.0)))))
      (bind k (Math|Float|Clamp(Float) (/ s %(walk)s) 0.0 1.5))
      (Transformation|SetRelativeLocationAndRotation :self $Camera
        :NewLocation (%(v)s 0.0 (* k (* 1.4 (%(cos)s $Phase))) (+ (- $Hauteur (Components|Capsule|GetScaledCapsuleHalfHeight :self (Variables|Character|GetCapsuleComponent))) (- (* 0.4 (%(sin)s (* $Temps 1.5))) (* k (* 2.6 (Math|Float|Absolute(Float) (%(sin)s $Phase)))))))
        :NewRotation (%(rot)s :Roll (+ (* k (* 0.26 (%(cos)s $Phase))) (* 0.14 (%(sin)s (* $Temps 0.55)))) :Pitch (+ $Pitch (* 0.115 (%(sin)s (* $Temps 0.9)))) :Yaw 0.0))"""
         % dict(terre=EARTH, feuilles=LEAVES, pi=PI, walk=WALK, eye=EYE, v=V3, sin=SIN, cos=COS, rot=ROT, att=ref(SND + "/ATT_Piece")))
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
    # what is under the eyes and close enough: Chercher, written with the doors and the loose objects
    import build_physique, build_teryel; importlib.reload(build_teryel); importlib.reload(build_physique).viser(bp)
    # an object held up to the eyes: the mouse turns it, E or a click puts it down (BP_Etape chooses the mesh and the text)
    func(bp, "Lire", [], look + """
      (bind cam (Transformation|GetWorldLocation :self $Camera))
      (bind f (Transformation|GetForwardVector :self $Camera))
      (bind u (Transformation|GetUpVector :self $Camera))
      (bind (dx dy) (Game|Player|GetInputMouseDelta :self pc))
      (Transformation|SetWorldLocation :self $Examen :NewLocation (+ (+ cam (* f $Loin)) (* u (* $Loin 0.17))))
      (Transformation|SetWorldLocation :self $Veilleuse :NewLocation (+ (+ cam (* f 4.0)) (* u 16.0)))
      (Transformation|AddWorldRotation :self $Examen :DeltaRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (* dx -1.2)))
      (Rendering|SetVisibility :self $Examen :bNewVisibility true)
      (Rendering|SetVisibility :self $Veilleuse :bNewVisibility true)
      (@Invite "")
      (if %(ferme)s
        (@Lit false)
        (Rendering|SetVisibility :self $Examen :bNewVisibility false)
        (Rendering|SetVisibility :self $Veilleuse :bNewVisibility false))""" % dict(rot=ROT, ferme="(or %s %s)" % (pressed("E", "Gamepad_FaceButton_Bottom"), pressed("LeftMouseButton", "Escape"))))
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
          %(geste)s
          (Couloir::SetCible :self $Couloir :Cible $Cible)
          (Couloir::Agir :self $Couloir))
        (else (@Invite "")))""" % dict(use=pressed("E", "Gamepad_FaceButton_Bottom"), hold='(or (Game|Player|IsInputKeyDown :self pc :Key "E") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_FaceButton_Bottom"))',
         geste='(CallFunction|Faire :Nom (select %s "pousser" "prendre"))' % build_teryel.has_any("(Cible::GetTexte :self $Cible)", ["ouvr", "pouss", "tir", "forcer", "fermer"]) if has else ""))
    # the visit: from place to place, walking or flying through the walls, with the name of what is under the eyes
    move = lambda m: '(Pawn|Components|CharacterMovement|SetMovementMode :self (Variables|Character|GetCharacterMovement) :NewMovementMode "MOVE_%s")' % m
    func(bp, "Visiter", [("Dt", "float")], look + """
      (@Attente (- $Attente Dt))
      (bind suivant %(t)s)
      (if (or suivant %(r)s)
        (@Lieu (Math|Integer|%%(Integer) (+ $Lieu (select suivant 1 (- (Utilities|Array|Length $Noms) 1))) (Utilities|Array|Length $Noms)))
        (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
        %(vole)s
        (Transformation|SetActorLocation :NewLocation (Utilities|Array|Get(acopy) $Points $Lieu) :bTeleport true)
        (@Yaw (Utilities|Array|Get(acopy) $Caps $Lieu))
        (@Pitch 0.0)
        (Couloir::Voiler :self $Couloir)
        (@Attente 0.5)
        (@Retombe (not $Vole))
      (elif %(v)s
        (@Vole (not $Vole))
        (@Retombe false)
        (Collision|SetActorEnableCollision :bNewActorEnableCollision (not $Vole))
        (if $Vole %(vole)s (else %(marche)s))
      (elif (and (and $Retombe (< $Attente 0.0)) (not (Couloir::GetVoile :self $Couloir)))
        (bind (h touche) (Collision|LineTraceByChannel :Start (Transformation|GetActorLocation) :End (- (Transformation|GetActorLocation) (%(vec)s 0.0 0.0 400.0))))
        (if touche
          (@Retombe false)
          (Collision|SetActorEnableCollision :bNewActorEnableCollision true)
          %(marche)s))))
      (if $Vole
        (Class|CharacterMovementComponent|SetMaxFlySpeed :self (Variables|Character|GetCharacterMovement) :MaxFlySpeed (select (Game|Player|IsInputKeyDown :self pc :Key "LeftShift") 1200.0 350.0))
        (Pawn|Input|AddMovementInput :WorldDirection (%(vec)s 0.0 0.0 1.0) :ScaleValue (- %(haut)s %(bas)s)))
      (if %(l)s
        (@Eclaire (not $Eclaire))
        (Rendering|SetVisibility :self $Phare :bNewVisibility $Eclaire))
      (if %(p)s (Development|ExecuteConsoleCommand :Command "Shot showui"))
      (bind cam (Transformation|GetWorldLocation :self $Camera))
      (bind (h3 vu) (Collision|LineTraceByChannel :Start cam :End (+ cam (* (Transformation|GetForwardVector :self $Camera) 3000.0))))
      (bind (bloque dedans temps loin lieu impact normale pente matiere acteur piece) (Collision|BreakHitResult h3))
      (@Regarde "")
      (if vu
        (Utilities|Casting|CastToStaticMeshComponent :Object piece
          (:then (@Regarde (Utilities|GetDisplayName :Object (Class|StaticMeshComponent|GetStaticMesh :self _asstatic_mesh_component))))))"""
         % dict(t=pressed("T"), r=pressed("R"), v=pressed("V"), l=pressed("L"), p=pressed("P"), vole=move("Flying"), marche=move("Walking"), vec=V3, haut=key("SpaceBar"), bas=key("C")))
    # in a hiding place (BP_Cachette): only the eyes move, a little; Space holds the breath, ten seconds at most, and it comes back slowly
    func(bp, "SeCacher", [("Dt", "float")], look + """
      (CallFunction|Regarder :Dt Dt)
      (@Yaw (+ $CapCache (Math|Float|Clamp(Float) (Math|Rotator|NormalizeAxis (- $Yaw $CapCache)) -42.0 42.0)))
      (@Pitch (Math|Float|Clamp(Float) $Pitch -24.0 24.0))
      (@Retient (and (> $Souffle 0.0) %(retient)s))
      (@Souffle (Math|Float|Clamp(Float) (+ $Souffle (* Dt (select $Retient -1.0 1.4))) -1.5 10.0))
      (Transformation|SetWorldLocationAndRotation :self $Camera :NewLocation (+ $OeilCache (%(v)s 0.0 0.0 (select $Retient 0.0 (* 0.7 (%(sin)s (* $Temps 2.6)))))) :NewRotation (%(rot)s :Roll 0.0 :Pitch $Pitch :Yaw $Yaw))
      (if (SystemLibrary!!Utilities|IsValid $Cible) (Cible::SetTenu :self $Cible :Tenu false))
      (@Cible)
      (@Invite (select $Retient "" "[E]  sortir          [Espace]  retenir son souffle"))
      (if %(sort)s (@Cache false) (@Invite ""))""" % dict(v=V3, sin=SIN, rot=ROT, sort=pressed("E", "Gamepad_FaceButton_Bottom"), retient='(or (Game|Player|IsInputKeyDown :self pc :Key "SpaceBar") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_RightTrigger"))'))
    # caught (BP_Couloir.Empoigner): the head is turned to her, then the feet leave the ground. Measured on "saisie": her palms close at 0.4 s, 1.02 m in front of her and 1.80 m up; the face has to be there by then
    func(bp, "Soulever", [("Dt", "float")], look + """
      (@Empoigne (+ $Empoigne Dt))
      (bind serre (> $Empoigne 0.4))
      (@Allumee true)
      (@Invite "")
      (@Yaw (.yaw (Math|Interpolation|RInterpTo (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw $Yaw) (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (Couloir::GetCapSaisi :self $Couloir)) Dt 15.0)))
      (@Pitch (Math|Interpolation|FInterpTo $Pitch (select serre (+ 11.0 (* 1.6 (%(sin)s (* $Temps 47.0)))) 7.0) Dt 14.0))
      (@Hauteur (Math|Interpolation|FInterpTo $Hauteur (select (> $Empoigne 0.1) %(haut)s %(debout)s) Dt 9.0))
      (Pawn|SetControlRotation :self pc :NewRotation (%(rot)s :Roll 0.0 :Pitch $Pitch :Yaw (+ $Yaw (select serre (* 0.9 (%(sin)s (* $Temps 61.0))) 0.0))))"""
         % dict(rot=ROT, sin=SIN, haut=150.0 * getattr(build_teryel, "S", 1.0), debout=85.0 + EYE))
    events(bp, """
    (event EventBeginPlay
      (@Yaw (.yaw (Transformation|GetActorRotation)))
      (@Main (Transformation|GetActorRotation))
      (@Couloir (Actor|GetActorOfClass :ActorClass "%(cls)s"))%(debut)s)
    (event EventTick (DeltaSeconds)
      %(look)s
      (@Temps (+ $Temps DeltaSeconds))
      (if (not (SystemLibrary!!Utilities|IsValid $Couloir)) (@Couloir (Actor|GetActorOfClass :ActorClass "%(cls)s")))
      (if (and %(esc)s (not $Lit))
        (if $Pause (Game|QuitGame :SpecificPlayer pc) (else (@Pause true))))
      (if %(clic)s (@Pause false))
      (@Sac %(sac)s)
      (if (not (or $Pause (Couloir::GetTitre :self $Couloir)))
        (if (Couloir::GetSaisi :self $Couloir) (CallFunction|Soulever :Dt DeltaSeconds)
        (elif $Lit (CallFunction|Lire)
        (elif $Cache
          (CallFunction|SeCacher :Dt DeltaSeconds)
          (if %(f)s (@Allumee (not $Allumee)))
        (else
          (if (not $Fige) (CallFunction|Regarder :Dt DeltaSeconds))
          (CallFunction|Marcher)
          (CallFunction|Viser)
          (if (Couloir::GetVisite :self $Couloir) (CallFunction|Visiter :Dt DeltaSeconds))
          (if %(f)s (@Allumee (not $Allumee))))))))
      (if (not $Cache)
        (if (not (Couloir::GetSaisi :self $Couloir)) (@Empoigne 0.0) (CallFunction|Accroupir :Dt DeltaSeconds))
        (CallFunction|Bouger :Dt DeltaSeconds))
      (CallFunction|Eclairer :Dt DeltaSeconds)%(corps)s)""" % dict(debut=body.DEBUT if has else "", corps="\n      (CallFunction|Incarner :Dt DeltaSeconds)" if has else "", look=look, cls=DIR + "/BP_Couloir.BP_Couloir_C", esc=pressed("Escape", "Gamepad_Special_Right"), clic=pressed("LeftMouseButton", "Gamepad_FaceButton_Right"), f=pressed("F", "Gamepad_FaceButton_Top"),
                                                    sac='(or (Game|Player|IsInputKeyDown :self pc :Key "Tab") (Game|Player|IsInputKeyDown :self pc :Key "Gamepad_Special_Left"))'))
    return bp


# ------------------------------------------------------------------ on-screen text
def title():
    """The painted name of the game, made by prepare_titre.py."""
    t = unreal.AssetImportTask()
    for k, v in dict(filename=os.path.join(ROOT, "build/unreal/titre.png"), destination_path=DIR, destination_name="T_Titre", automated=True, replace_existing=True, save=False).items():
        t.set_editor_property(k, v)
    AT.import_asset_tasks([t]); a = unreal.load_asset(DIR + "/T_Titre")
    for k, v in dict(lod_group=unreal.TextureGroup.TEXTUREGROUP_UI, compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, never_stream=True, srgb=True).items():
        a.set_editor_property(k, v)
    EAL.save_loaded_asset(a, False)


def screen(BJ, BC):
    import reglages; importlib.reload(reglages)
    BR = reglages.saved(sys.modules[__name__]); B.compile_blueprint(BR); EAL.save_loaded_asset(BR, False)
    bp = blueprint("BP_Ecran", unreal.HUD, [("Joueur", BJ.generated_class(), None), ("Couloir", BC.generated_class(), None), ("Ligne", "float", 0.0)] + reglages.VARS)
    # the font of the engine is drawn at 10 points and stretched: one copy per use, drawn at its real size, keeps the letters sharp. Taille stays in tenths of 10 points
    for fn, name, size in (("Ecrire", "Police_Texte", 16), ("Titrer", "Police_Titre", 64)):
        path = "%s/%s" % (DIR, name); f = unreal.load_asset(path) or EAL.duplicate_asset("/Engine/EngineFonts/Roboto", path); f.set_editor_property("legacy_font_size", size); EAL.save_loaded_asset(f, False)
        func(bp, fn, [("Phrase", "string"), ("X", "float"), ("Y", "float"), ("Taille", "float"), ("Force", "float")], """
      (bind corps (* Taille %(k)s))
      (bind (w h) (HUD|GetTextSize :Text Phrase :Font "%(f)s" :Scale corps))
      (HUD|DrawText :Text Phrase :TextColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A (* 0.8 Force)) :ScreenX (+ 2.0 (- X (/ w 2.0))) :ScreenY (+ 2.0 (- Y (/ h 2.0))) :Font "%(f)s" :Scale corps)
      (HUD|DrawText :Text Phrase :TextColor (Utilities|Struct|MakeLinearColor :R 0.86 :G 0.82 :B 0.74 :A Force) :ScreenX (- X (/ w 2.0)) :ScreenY (- Y (/ h 2.0)) :Font "%(f)s" :Scale corps)""" % dict(f="%s.%s" % (path, name), k=10.0 / size))
    put = lambda t, y, size, a="1.0", fn="Ecrire": "(CallFunction|%s :Phrase %s :X (/ SizeX 2) :Y (* SizeY %s) :Taille (* SizeY %s) :Force %s)" % (fn, t, y, size, a)
    title()
    # lines separated by "|", centred on a dark band at the bottom of the picture
    func(bp, "Feuille", [("Texte", "string"), ("X", "float"), ("Y", "float")], """
      (bind lignes (Utilities|String|ParseIntoArray :SourceString Texte :Delimiter "|" :CullEmptyStrings false))
      (bind n (Utilities|Array|Length lignes))
      (bind haut (* Y 0.034))
      (@Ligne (- (* Y 0.94) (* haut n)))
      (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A 0.80) :ScreenX 0.0 :ScreenY (- $Ligne (* haut 0.7)) :ScreenW X :ScreenH (- Y (- $Ligne (* haut 0.7))))
      (for l lignes
        (CallFunction|Ecrire :Phrase l :X (/ X 2) :Y (+ $Ligne (* haut 0.4)) :Taille (* Y 0.00112) :Force 1.0)
        (@Ligne (+ $Ligne haut)))""")
    # what she carries: every known thing whose name starts with "objet:"
    func(bp, "Sac", [("X", "float"), ("Y", "float")], """
      (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A 0.55) :ScreenX (* X 0.70) :ScreenY 0.0 :ScreenW (* X 0.30) :ScreenH Y)
      (CallFunction|Ecrire :Phrase "Sur moi" :X (* X 0.85) :Y (* Y 0.12) :Taille (* Y 0.0015) :Force 1.0)
      (@Ligne (* Y 0.20))
      (for c (Couloir::GetConnait :self $Couloir)
        (bind (avant nom trouve) (Utilities|String|Split :SourceString c :InStr "objet:"))
        (if trouve
          (CallFunction|Ecrire :Phrase nom :X (* X 0.85) :Y $Ligne :Taille (* Y 0.00112) :Force 0.9)
          (@Ligne (+ $Ligne (* Y 0.04)))))""")
    reglages.functions(sys.modules[__name__], bp)
    events(bp, """
    (event EventBeginPlay (CallFunction|Lire) (CallFunction|Regler :Numero $Mode))
    (event EventTick (DeltaSeconds) (CallFunction|Touches :Dt DeltaSeconds))
    (event Custom|Banc (CallFunction|Mesurer :Numero 0))
    (event EventReceiveDrawHUD (SizeX SizeY)
      (if (not (SystemLibrary!!Utilities|IsValid $Joueur)) (@Joueur (Actor|GetActorOfClass :ActorClass "%(j)s")))
      (if (not (SystemLibrary!!Utilities|IsValid $Couloir)) (@Couloir (Actor|GetActorOfClass :ActorClass "%(c)s")))
      (if (and (SystemLibrary!!Utilities|IsValid $Joueur) (SystemLibrary!!Utilities|IsValid $Couloir))
        (bind noir (- 1.0 (Math|Float|Clamp(Float) (/ (- (Couloir::GetTemps :self $Couloir) 1.0) 2.5) 0.0 1.0)))
        (if (> noir 0.0) (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A noir) :ScreenX 0.0 :ScreenY 0.0 :ScreenW SizeX :ScreenH SizeY))
        (if (> (Couloir::GetNoir :self $Couloir) 0.0) (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A (Couloir::GetNoir :self $Couloir)) :ScreenX 0.0 :ScreenY 0.0 :ScreenW SizeX :ScreenH SizeY)
          (if (Couloir::GetTitre :self $Couloir) (HUD|DrawTexture :Texture "%(peint)s" :ScreenX (- (/ SizeX 2) (* SizeY 0.48)) :ScreenY (* SizeY 0.24) :ScreenW (* SizeY 0.96) :ScreenH (* SizeY 0.36) :TextureU 0.0 :TextureV 0.0 :TextureUWidth 1.0 :TextureVHeight 1.0 :BlendMode "BLEND_Translucent")
          (elif (Couloir::GetFini :self $Couloir) %(titre)s (else %(message)s))))
        (if (and (< (Couloir::GetTemps :self $Couloir) (Couloir::GetFinSousTitre :self $Couloir)) (not (Joueur::GetLit :self $Joueur)))
          (bind (haut bas deux) (Utilities|String|Split :SourceString (Couloir::GetSousTitre :self $Couloir) :InStr "|"))
          (if deux %(l1)s %(l2)s (else %(l0)s)))
        (if (Joueur::GetPause :self $Joueur) %(pause)s
          (elif (Joueur::GetLit :self $Joueur) (CallFunction|Feuille :Texte (Joueur::GetPage :self $Joueur) :X SizeX :Y SizeY)
          (elif (Couloir::GetTitre :self $Couloir) %(aide)s %(image)s
          (else
            (if (Joueur::GetSac :self $Joueur) (CallFunction|Sac :X SizeX :Y SizeY))
            (if (< (Couloir::GetNoir :self $Couloir) 0.5) %(invite)s)
            %(aide)s
            (if (Couloir::GetVisite :self $Couloir) %(lieu)s %(objet)s)
            (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.86 :G 0.82 :B 0.74 :A 0.35) :ScreenX (- (/ SizeX 2) 1.5) :ScreenY (- (/ SizeY 2) 1.5) :ScreenW 3.0 :ScreenH 3.0)))))
        (CallFunction|Panneau :X SizeX :Y SizeY)))"""
           % dict(j=DIR + "/BP_Joueur.BP_Joueur_C", c=DIR + "/BP_Couloir.BP_Couloir_C", message=put("(Couloir::GetMessage :self $Couloir)", .5, .0015), titre=put("(Couloir::GetMessage :self $Couloir)", .44, .0052, fn="Titrer"), peint=DIR + "/T_Titre.T_Titre", l1=put("haut", .83, .00125), l2=put("bas", .875, .00125), l0=put("(Couloir::GetSousTitre :self $Couloir)", .85, .00125),
                  pause=put('"Échap : quitter      Clic : reprendre      G : image"', .5, .0013), image=put('(Utilities|String|Append "G : qualité de l\'image, réglée sur " (Utilities|Array|Get(acopy) $Modes $Mode))', .90, .0010, "0.7"), invite=put("(Joueur::GetInvite :self $Joueur)", .62, .0011), lieu=put("(Utilities|Array|Get(acopy) (Joueur::GetNoms :self $Joueur) (Joueur::GetLieu :self $Joueur))", .05, .0014), objet=put("(Joueur::GetRegarde :self $Joueur)", .09, .0010, "0.8"), aide=put("(Couloir::GetAide :self $Couloir)", .94, .0010, "0.7")))
    return bp


def game(BJ, BE):
    bp = blueprint("BP_Partie", unreal.GameModeBase)
    d = B.get_default_object(bp); d.set_editor_property("default_pawn_class", BJ.generated_class()); d.set_editor_property("hud_class", BE.generated_class())
    return bp


def build():
    sounds(); beam()
    BI = interaction(); BS = saved(); B.compile_blueprint(BS); EAL.save_loaded_asset(BS, False); BC = corridor(BI, BS); BJ = player(BI, BC); BE = screen(BJ, BC); BG = game(BJ, BE)
    for b in (BI, BC, BJ, BE, BG):
        B.compile_blueprint(b); EAL.save_loaded_asset(b, False)
    unreal.log("GHRIBA joueur ok")


# ------------------------------------------------------------------ level: called by build_couloir.level()
# x0, x1, y0, y1, z0, z1 in Blender axes, plain boxes so that nothing snags (same list as Monde._collisions, corridor only)
# ways out of the corridor: room -> wall, from y, to y, height. A room whose level does not exist yet stays walled up
OPEN = dict(salon=("g", 4.02, 4.93, 2.08), chambre=("g", 9.02, 9.88, 2.08), cuisine=("d", 1.06, 1.94, 2.08))
WALLS = [(-1.2, 1.25, -.28, 11.35, -.2, 0), (-1.2, 1.2, -.3, 0, 0, 3), (-1.2, 1.2, -.3, 11.6, 2.85, 3),
         (-.95, -.53, 11, 11.62, 0, 3), (.53, .95, 11, 11.62, 0, 3), (-.6, .6, 11.10, 11.62, 0, 3),
         (.58, .95, 2.25, 3.25, 0, 1.0), (.55, .95, 4.4, 5.1, 0, .5), (.70, .95, 8.6, 9.2, 0, 2.0), (.22, .8, 9.45, 10.05, 0, .5)]


def ready(room):
    n = dict(salon="Salon", chambre="Chambre", cuisine="Cuisine")[room]; return EAL.does_asset_exist("/Game/%s/%s" % (n, n))


def side(wall, x0, x1):
    """The blocks of one side wall, with a hole for every room that exists."""
    out, y = [], -.3
    for r, (w, a, b, h) in sorted(OPEN.items(), key=lambda k: k[1][1]):
        if w == wall and ready(r):
            out += [(x0, x1, y, a, 0, 3), (x0, x1, a, b, h, 3)]; y = b
    return out + [(x0, x1, y, 11.6, 0, 3)]


def place(spawn, mesh, ue):
    cls = lambda n: EAL.load_blueprint_class("%s/%s" % (DIR, n))
    cube = "/Engine/BasicShapes/Cube"
    salon = ready("salon")                                                   # played from /Game/Maison/Maison
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(WALLS + side("g", -1.15, -.95) + side("d", .95, 1.25)):
        c = mesh("bloc_%02d" % i, cube, ue((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), scale=unreal.Vector(x1 - x0, y1 - y0, z1 - z0), folder="Collisions", shadow=False).static_mesh_component
        c.set_editor_property("visible", False); c.set_collision_profile_name("BlockAll")
        if (x0, y0) == (-.6, 11.10):                                         # in front of the old door: gone once it is open
            c.get_owner().set_editor_property("tags", ["bloc_porte"])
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
    old = next(a for a in every if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label() == "porte_ancienne"); old.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    if EAL.does_asset_exist(TERYEL):                                         # one in the whole game: hidden far below, called by the scenes and the hunts
        spawn(EAL.load_blueprint_class(TERYEL), "teryel", ue(0, -20, -30), folder="Jeu")
    spawn(cls("BP_Couloir"), "couloir", ue(0, 5, 1), folder="Jeu", Battant=old, Ampoule=lamp, VerreAmpoule=glass, Force=lamp.light_component.get_editor_property("intensity"), Ecouter=use["ecouter"], Porte=door, **beds)
