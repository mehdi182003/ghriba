"""The body of the player: arms and torch seen through her own eyes, legs when she looks down, and a shadow.

Outside Unreal first: prepare_joueuse.py (meshes, movements, textures). In the editor: build_joueuse.tout() imports what changed; build_joueur.player() calls composants() and jeu().
The arms are "first person" things for Unreal: drawn nearer to the eye than they are (SCALE), they never enter a wall.
"""
import hashlib, json, os, sys
import unreal

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE)); SRC = os.path.join(ROOT, "build/unreal/joueuse")
DIR = "/Game/Joueuse"; MESH, ANIM, TEX, MAT = (DIR + "/" + n for n in ("Corps", "Mouvements", "Textures", "Matieres"))
EAL, AT, MEL, P = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary, unreal.MaterialProperty
SKINS = ("SK_Joueuse_Bras", "SK_Joueuse_Corps", "SK_Joueuse_Ombre")
TILES = dict(joueuse_main=1.0, joueuse_maille=.096, joueuse_cotes=.096, joueuse_jean=.100, joueuse_cuir=.200)      # metres covered by one image: SIZE in textures_joueuse.py
PLAIN = dict(joueuse_semelle=((.020, .017, .014), .85, 0), joueuse_lacet=((.42, .36, .25), .90, 0), chrome=((.58, .58, .57), .26, 1), bakelite=((.018, .016, .015), .38, 0), reflecteur=((.80, .79, .74), .15, 1))       # colour, roughness, metal
GLOW = dict(verre=(.55, 14.0), ampoule=(1.0, 40.0))                              # tint, light when lit
SCALE, FOV = .30, 82.0                                                          # how near the arms are drawn; the angle they are drawn with, a little narrower than the room's so that they are not stretched
BACK, LOW, TALL, FLOAT = 24.0, 34.0, 1.0444, 2.15                               # cm: the body behind the eyes, standing and crouched; its size (eyes at 1.60 m); how far a capsule hangs above the floor
ONCE = ["prendre", "pousser", "cache", "saisie", "bas"]


def put(o, **k):
    for a, b in k.items():
        o.set_editor_property(a, b)
    return o


def stamp(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:16]


def load(p):
    return unreal.load_asset(p) if EAL.does_asset_exist(p) else None


# ------------------------------------------------------------------ import
def maillages():
    import build_teryel as T
    out = []
    for n in SKINS:
        src = os.path.join(SRC, n + ".glb"); f = stamp(src); p = MESH + "/" + n; m = load(p)
        if T.fresh(m, f) and m.skeleton:
            continue
        body = load(MESH + "/SK_Joueuse_Corps"); T.importer(src, MESH, body.skeleton if n.endswith("Ombre") else m.skeleton if m else None); m = load(p); assert isinstance(m, unreal.SkeletalMesh) and m.skeleton, "not imported: %s, folder has %s" % (p, EAL.list_assets(MESH))
        q = m.get_editor_property("nanite_settings"); q.set_editor_property("enabled", True); m.set_editor_property("nanite_settings", q); EAL.save_loaded_asset(m.skeleton, False); T.seal(m, f); out.append(n)
    src = os.path.join(SRC, "SM_Torche.glb"); f = stamp(src); p = MESH + "/SM_Torche"
    if not T.fresh(load(p), f):
        g = unreal.InterchangeGenericAssetsPipeline(); get = g.get_editor_property; put(get("material_pipeline"), import_materials=False); put(get("common_meshes_properties"), recompute_normals=False, recompute_tangents=True, use_mikk_t_space=True, keep_sections_separate=False)
        put(get("mesh_pipeline"), import_static_meshes=True, import_skeletal_meshes=False, build_nanite=False, collision=False); r = put(unreal.ImportAssetParameters(), is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(g.get_path_name())])
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(MESH, unreal.InterchangeManager.create_source_data(src), r); t = load(p); assert isinstance(t, unreal.StaticMesh), "no torch, folder has %s" % EAL.list_assets(MESH); T.seal(t, f); out.append("SM_Torche")
    return out


def gestes():
    import build_teryel as T
    out = []
    for n in json.load(open(os.path.join(SRC, "joueuse.json")))["gestes"]:
        sk = load(MESH + ("/SK_Joueuse_Bras" if n.startswith("bras") else "/SK_Joueuse_Corps")).skeleton; src = os.path.join(SRC, "anim", n + ".glb"); f = stamp(src); p = ANIM + "/" + n; a = load(p)
        if T.fresh(a, f) and a.get_editor_property("skeleton") == sk:
            continue
        T.importer(src, ANIM, sk, True); a = load(p); assert isinstance(a, unreal.AnimSequence) and a.get_editor_property("skeleton") == sk, "not imported: %s, folder has %s" % (p, EAL.list_assets(ANIM)); T.seal(a, f); out.append(n)
    return out


def textures():
    import build_teryel as T
    C = unreal.TextureCompressionSettings; todo = []
    for n in TILES:
        for k in ("albedo", "normal", "orm"):
            src = os.path.join(SRC, "tex", "%s_%s.png" % (n, k)); f = stamp(src); p = "%s/T_%s_%s" % (TEX, n, k)
            if not T.fresh(load(p), f):
                todo.append((p, k, src, f))
    AT.import_asset_tasks([put(unreal.AssetImportTask(), filename=s, destination_path=TEX, destination_name=p.split("/")[-1], automated=True, replace_existing=True, save=False) for p, _, s, _ in todo])
    for p, k, _, f in todo:                                                     # the relief is already turned the way Unreal wants it
        t = load(p); assert t, "not imported: " + p; put(t, srgb=k == "albedo", compression_settings=dict(albedo=C.TC_DEFAULT, normal=C.TC_NORMALMAP, orm=C.TC_MASKS)[k], max_texture_size=1024 if k == "orm" else 2048); T.seal(t, f)
    return [p for p, _, _, _ in todo]


# ------------------------------------------------------------------ materials
# red of the vertices: hollows; green: where the cloth is worn; blue: dirt
CLOTH = r"""
N_ = normalize(float3(N.xy * Relief, max(N.z, 0.05)));
float3 a = A * Teinte; float usure = saturate(V.g * Usure); a = lerp(a, Use.rgb * (0.55 + 0.9 * dot(A, 0.333) / max(dot(Teinte, 0.333), 0.01)), usure * 0.75);
float sale = saturate(V.b * Salete); a = lerp(a, float3(0.045, 0.031, 0.021), sale * 0.65);
float creux = ORM.r * lerp(1.0, V.r, 0.85); Creux_ = creux; a *= lerp(1.0, creux, 0.45);
a += a * Duvet * pow(1.0 - saturate(dot(E, Nm)), 3.0);
R_ = clamp(ORM.g * Rugosite + sale * 0.08, 0.05, 1.0); return a;
"""


def master(n, inputs, code, outs, tx, **k):
    import build_couloir as bc
    X = lambda c: getattr(unreal, "MaterialExpression" + c); S = unreal.MaterialSamplerType; p = MAT + "/" + n; m = load(p)
    if m:
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(n, MAT, unreal.Material, unreal.MaterialFactoryNew())
    put(m, used_with_skeletal_mesh=True, used_with_nanite=True, **k); c = bc.custom(m, code, [q for q, _ in inputs] + (["A", "N", "ORM"] if tx else []), outs, "Joueuse"); y = 0
    for q, v in inputs:
        y += 150
        if v == "couleur":
            bc.link(bc.node(m, X("VertexColor"), -1000, y), "", c, q)
        elif v == "oeil":
            bc.link(bc.node(m, X("CameraVectorWS"), -1000, y), "", c, q)
        elif v == "face":
            bc.link(bc.node(m, X("VertexNormalWS"), -1000, y), "", c, q)
        elif isinstance(v, tuple):
            bc.link(bc.node(m, X("VectorParameter"), -1000, y, parameter_name=q, default_value=unreal.LinearColor(*v, 1)), "", c, q)
        else:
            bc.link(bc.node(m, X("ScalarParameter"), -1000, y, parameter_name=q, default_value=v), "", c, q)
    if tx:
        uv = bc.node(m, X("TextureCoordinate"), -1500, 0); inv = bc.node(m, X("ScalarParameter"), -1500, 150, parameter_name="Fois", default_value=1.0); uv = bc.mul(m, uv, "", inv, "", -1300, 0)
        for i, (q, t, s) in enumerate((("A", "albedo", S.SAMPLERTYPE_COLOR), ("N", "normal", S.SAMPLERTYPE_NORMAL), ("ORM", "orm", S.SAMPLERTYPE_MASKS))):
            e = bc.node(m, X("TextureSampleParameter2D"), -1100, -300 * i - 300, parameter_name=q, texture=load("%s/T_joueuse_maille_%s" % (TEX, t)), sampler_type=s); bc.link(uv, "", e, "UVs"); bc.link(e, "RGB", c, q)
    return m, c, bc


def matieres():
    import build_teryel as T
    was, T.MAT = T.MAT, MAT
    try:
        SM = unreal.MaterialShadingModel; base = [("V", "couleur"), ("E", "oeil"), ("Nm", "face"), ("Teinte", (1., 1., 1.)), ("Use", (.3, .3, .3)), ("Relief", 1.0), ("Usure", 1.0), ("Salete", 1.0), ("Duvet", 0.0), ("Rugosite", 1.0)]; outs = [("N_", 3), ("R_", 1), ("Creux_", 1)]
        m, c, bc = master("M_Joueuse", base, CLOTH, outs, True); bc.to(c, "return", P.MP_BASE_COLOR); bc.to(c, "N_", P.MP_NORMAL); bc.to(c, "R_", P.MP_ROUGHNESS); bc.to(c, "Creux_", P.MP_AMBIENT_OCCLUSION); bc.to(bc.node(m, unreal.MaterialExpressionConstant, -300, 500, r=.35), "", P.MP_SPECULAR); bc.finish(m); cloth = m
        m, c, bc = master("M_Joueuse_Peau", base, CLOTH, outs, True, shading_model=SM.MSM_PREINTEGRATED_SKIN); bc.to(c, "return", P.MP_BASE_COLOR); bc.to(c, "N_", P.MP_NORMAL); bc.to(c, "R_", P.MP_ROUGHNESS); bc.to(c, "Creux_", P.MP_AMBIENT_OCCLUSION)
        bc.to(bc.node(m, unreal.MaterialExpressionConstant, -300, 500, r=.38), "", P.MP_SPECULAR); bc.to(bc.node(m, unreal.MaterialExpressionConstant3Vector, -300, 600, constant=unreal.LinearColor(.07, .020, .012, 1)), "", P.MP_SUBSURFACE_COLOR); bc.to(bc.node(m, unreal.MaterialExpressionConstant, -300, 700, r=.85), "", P.MP_OPACITY); bc.finish(m); skin = m
        m, c, bc = master("M_Joueuse_Uni", [("V", "couleur"), ("Teinte", (1., 1., 1.)), ("Rugosite", .5)], "R_ = clamp(Rugosite + (1.0 - V.r) * 0.25 + V.b * 0.15, 0.04, 1.0); return Teinte * lerp(0.35, 1.0, V.r);", [("R_", 1)], False)
        bc.to(c, "return", P.MP_BASE_COLOR); bc.to(c, "R_", P.MP_ROUGHNESS); bc.to(bc.node(m, unreal.MaterialExpressionScalarParameter, -300, 500, parameter_name="Metal", default_value=0.0), "", P.MP_METALLIC); bc.finish(m); plain = m
        m, c, bc = master("M_Joueuse_Lampe", [("Teinte", (1., .79, .51)), ("Fort", 10.0), ("Allume", 1.0)], "return Teinte * Fort * Allume;", [], False); bc.to(c, "", P.MP_EMISSIVE_COLOR); bc.to(bc.node(m, unreal.MaterialExpressionConstant, -300, 500, r=.08), "", P.MP_ROUGHNESS); bc.to(bc.node(m, unreal.MaterialExpressionConstant3Vector, -300, 600, constant=unreal.LinearColor(.05, .05, .05, 1)), "", P.MP_BASE_COLOR); bc.finish(m); lamp = m
        tx = lambda n: {q: load("%s/T_%s_%s" % (TEX, n, k)) for q, k in (("A", "albedo"), ("N", "normal"), ("ORM", "orm"))}
        more = dict(joueuse_main=dict(Usure=0.0, Salete=.9, Relief=3.0), joueuse_maille=dict(Duvet=1.3, Usure=.6), joueuse_cotes=dict(Duvet=1.3, Usure=.6), joueuse_jean=dict(Duvet=.3, Usure=.6), joueuse_cuir=dict(Usure=.9)); use = dict(joueuse_maille=(.33, .10, .09), joueuse_cotes=(.33, .10, .09), joueuse_jean=(.24, .32, .45), joueuse_cuir=(.30, .18, .10))
        for n, s in TILES.items():
            T.instance(n, skin if n == "joueuse_main" else cloth, tx(n), dict(Fois=1 / s, **more[n]), dict(Use=use.get(n, (.4, .3, .25)), Teinte=(.55, .515, .52) if n == "joueuse_main" else (1, 1, 1)))      # a pale hand, but always close to a bulb
        for n, (col, ro, me) in PLAIN.items():
            T.instance(n, plain, {}, dict(Rugosite=ro, Metal=me), dict(Teinte=col))
        for n, (k, f) in GLOW.items():
            T.instance(n, lamp, {}, dict(Fort=f), dict(Teinte=(k, .79 * k, .51 * k)))
        T.instance("ombre", plain, {}, dict(Rugosite=.9), dict(Teinte=(.1, .1, .1)))
    finally:
        T.MAT = was
    for n in SKINS:
        m = load(MESH + "/" + n); sl = list(m.get_editor_property("materials"))
        for s in sl:
            i = load("%s/MI_%s" % (MAT, s.get_editor_property("material_slot_name"))); assert i, "no material for %s" % s.get_editor_property("material_slot_name"); s.set_editor_property("material_interface", i)
        m.set_editor_property("materials", sl); EAL.save_loaded_asset(m, False)
    t = load(MESH + "/SM_Torche")
    for k, s in enumerate(t.get_editor_property("static_materials")):
        i = load("%s/MI_%s" % (MAT, s.get_editor_property("material_slot_name"))); assert i, "no material for %s" % s.get_editor_property("material_slot_name"); t.set_material(k, i)
    EAL.save_loaded_asset(t, False)


# ------------------------------------------------------------------ movements
def animation(J, name, sk, body):
    """Standing, walking and running are read at the place of the step (Marcher, Courir, Ramper: seconds), so that the feet fall with the sounds; a gesture goes on top."""
    B = J.B; mesh = load(MESH + "/" + sk); p = DIR + "/" + name; bp = load(p) or AT.create_asset(name, DIR, unreal.AnimBlueprint, put(unreal.AnimBlueprintFactory(), target_skeleton=mesh.skeleton)); have = B.list_variables(bp)
    for n in ("Marcher", "Courir", "Ramper", "Marche", "Course", "Accroupi"):
        if n not in have:
            B.add_variable(bp, n, "float"); B.set_variable_instance_editable(bp, n, True)
    B.compile_blueprint(bp); g = B.get_graph(bp, "AnimGraph"); root = None
    for n in B.find_nodes(g):
        if n.get_class().get_name() == "AnimGraphNode_Root":
            root = n
        else:
            B.delete_node(n)
    at = lambda t, x, y=0: B.create_node(g, t, unreal.IntPoint(x, y)); ins, outs = lambda n: B._get_node_info(n).input_pins, lambda n: B._get_node_info(n).output_pins; pin = lambda n, *names: next(q for q in ins(n) if q.name in names).pin_id
    var = lambda n, v, *names: B.connect_pins(outs(at("Variables|Default|Get" + v, -1500))[0].pin_id, pin(n, *names)); a = lambda n: ("bras_" if not body else "corps_") + n

    def play(n):
        q = at("Animation|Sequences|Play'%s'" % a(n), -1300); d = q.get_editor_property("node"); d.set_editor_property("loop_animation", True); q.set_editor_property("node", d); return q

    def read(n, v):
        q = at("Animation|Sequences|Evaluate'%s'" % a(n), -1300); d = q.get_editor_property("node"); put(d, should_loop=True, teleport_to_explicit_time=True) if hasattr(d, "should_loop") else None; q.set_editor_property("node", d); var(q, v, "ExplicitTime"); return q

    def mix(x, y, v):
        q = at("Animation|Blends|TwoWayBlend", -900); B.connect_pins(outs(x)[0].pin_id, pin(q, "A")); B.connect_pins(outs(y)[0].pin_id, pin(q, "B")); var(q, v, "Alpha"); return q
    last = mix(mix(play("debout" if body else "repos"), read("marche", "Marcher"), "Marche"), read("course", "Courir"), "Course")
    if body:
        last = mix(last, mix(play("accroupie"), read("accroupie_marche", "Ramper"), "Marche"), "Accroupi")
    else:
        s = at("Animation|Montage|Slot'DefaultSlot'", -400); B.connect_pins(outs(last)[0].pin_id, pin(s, "Source")); last = s
    B.connect_pins(outs(last)[0].pin_id, pin(root, "Result")); B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False); return bp


def tout(J=None):
    """Imports what changed since last time, then the materials and the two animation Blueprints."""
    if J is None:
        import build_joueur as J
    print("maillages:", maillages()); print("gestes:", gestes()); print("textures:", textures()); matieres(); animation(J, "ABP_Bras", "SK_Joueuse_Bras", False); animation(J, "ABP_Corps", "SK_Joueuse_Corps", True)


# ------------------------------------------------------------------ in the player's Blueprint: called by build_joueur.player()
def pret():
    return EAL.does_asset_exist(DIR + "/ABP_Corps") and EAL.does_asset_exist(MESH + "/SM_Torche")


def variables():
    return [("AnimBras", load(DIR + "/ABP_Bras").generated_class(), None), ("AnimCorps", load(DIR + "/ABP_Corps").generated_class(), None), ("Gestes", ["string"], ONCE), ("Mouvements", [unreal.AnimSequence], [load(ANIM + "/bras_" + n) for n in ONCE]),
            ("Geste", "string", None), ("Voulu", "string", None), ("Montre", "bool", True), ("Entier", "bool", True), ("Luit", "bool", False), ("Tourne", "float", 0.0), ("Pas", "float", 0.0), ("Ombree", "bool", True)]


def composants(J, bp):
    """The arms hang from the eyes, the torch from the hand, the rest from the capsule."""
    B, d = J.B, J.B.get_default_object(bp); of = lambda: {x.get_name().replace("_GEN_VARIABLE", ""): x for x in J.ActorTools.get_components(B.get_default_object(bp))}
    for parent, cls, n in (("Camera", unreal.SkeletalMeshComponent, "Bras"), ("Bras", unreal.StaticMeshComponent, "Torche"), (None, unreal.SkeletalMeshComponent, "Ombre")):
        if n not in of():
            J.ActorTools.add_component(of()[parent] if parent else B.get_default_object(bp).mesh, cls.static_class(), n); B.compile_blueprint(bp)
    d, c = B.get_default_object(bp), of(); FP = unreal.FirstPersonPrimitiveType; tick = unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED; face = unreal.Rotator(0, 0, -90)
    put(c["Camera"], enable_first_person_field_of_view=True, first_person_field_of_view=FOV, enable_first_person_scale=True, first_person_scale=SCALE)
    put(c["Bras"], skeletal_mesh_asset=load(MESH + "/SK_Joueuse_Bras"), animation_mode=unreal.AnimationMode.ANIMATION_BLUEPRINT, relative_rotation=face, cast_shadow=False, first_person_primitive_type=FP.FIRST_PERSON, bounds_scale=2.0, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False)
    c["Bras"].set_editor_property("anim_class", load(DIR + "/ABP_Bras").generated_class()); I = json.load(open(os.path.join(SRC, "joueuse.json")))["torche"]; V = lambda k, s: unreal.Vector(s * I[k][0], -s * I[k][1], s * I[k][2]); back = unreal.MathLibrary.make_rot_from_xz(V("axe", 1.0), V("haut", 1.0))
    put(c["Torche"], static_mesh=load(MESH + "/SM_Torche"), relative_location=V("au", 100.0), relative_rotation=back, cast_shadow=False, first_person_primitive_type=FP.FIRST_PERSON, bounds_scale=2.0, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False)
    put(d.mesh, skeletal_mesh_asset=load(MESH + "/SK_Joueuse_Corps"), animation_mode=unreal.AnimationMode.ANIMATION_BLUEPRINT, relative_location=unreal.Vector(-BACK, 0, -85.0 - FLOAT), relative_rotation=face, relative_scale3d=unreal.Vector(TALL, TALL, TALL), cast_shadow=False, bounds_scale=1.4, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False)
    d.mesh.set_editor_property("anim_class", load(DIR + "/ABP_Corps").generated_class()); put(c["Ombre"], skeletal_mesh_asset=load(MESH + "/SK_Joueuse_Ombre"), hidden_in_game=True, cast_hidden_shadow=True, cast_shadow=True, bounds_scale=1.4)
    for x in (c["Bras"], c["Torche"], d.mesh, c["Ombre"]):
        x.set_collision_profile_name("NoCollision"); x.set_editor_property("can_ever_affect_navigation", False)


DEBUT = """
      (Components|SkinnedMesh|SetLeaderPoseComponent :self $Ombre :NewLeaderBoneComponent (Variables|Character|GetMesh))
      (Transformation|AttachComponentToComponent :self $Torche :Parent $Bras :SocketName "handR" :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative" :bWeldSimulatedBodies false)
      (Utilities|Casting|CastToABP_Bras :Object (Components|SkeletalMesh|GetAnimInstance :self $Bras) (:then (@AnimBras _asabp_bras)
        (Utilities|Casting|CastToABP_Corps :Object (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)) (:then (@AnimCorps _asabp_corps)) (:CastFailed))) (:CastFailed))"""


def jeu(J, bp):
    """What moves the body, every image. Faire: one gesture of the left hand. Incarner: the rest."""
    v = dict(v=J.V3, rot=J.ROT, m="(Variables|Character|GetMesh)", pi=J.PI, back=BACK, low=LOW, float=FLOAT, walk=J.WALK, run=J.RUN, eye=85.0 + J.EYE)
    play = lambda name, loops: '(Animation|Montage|PlaySlotAnimationasDynamicMontage :self (Components|SkeletalMesh|GetAnimInstance :self $Bras) :Asset (Utilities|Array|Get(acopy) $Mouvements (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem :TargetArray $Gestes :ItemToFind %s))) :SlotNodeName "DefaultSlot" :BlendInTime 0.18 :BlendOutTime 0.25 :InPlayRate 1.0 :LoopCount %d :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)' % (name, loops)
    J.func(bp, "Faire", [("Nom", "string")], '      (if (and $Montre (Utilities|String|IsEmpty $Geste)) %s)' % play("Nom", 1))
    J.func(bp, "Incarner", [("Dt", "float")], """
      (bind titre (Couloir::GetTitre :self $Couloir))
      (bind saisi (Couloir::GetSaisi :self $Couloir))
      (bind montre (not (or titre $Vole)))
      (bind entier (and montre (not $Cache)))
      (if (!= montre $Montre)
        (@Montre montre)
        (Rendering|SetVisibility :self $Bras :bNewVisibility montre :bPropagateToChildren true))
      (if (!= entier $Entier)
        (@Entier entier)
        (Rendering|SetVisibility :self %(m)s :bNewVisibility entier)
        (Rendering|SetCastShadow :self $Ombre :NewCastShadow (and entier $Ombree)))
      (if (!= $Allumee $Luit)
        (@Luit $Allumee)
        (Rendering|Material|SetScalarParameterValueonMaterials :self $Torche :ParameterName "Allume" :ParameterValue (select $Allumee 1.0 0.0)))
      (@Voulu (select saisi "saisie" (select $Cache "cache" (select $Lit "bas" ""))))
      (if (Utilities|String|NotEqualExactly(String) $Voulu $Geste)
        (@Geste $Voulu)
        (if (Utilities|String|IsEmpty $Geste)
          (Animation|Montage|StopSlotAnimation :self (Components|SkeletalMesh|GetAnimInstance :self $Bras) :InBlendOutTime 0.25 :SlotNodeName "DefaultSlot")
        (else %(boucle)s)))
      (bind vit (Transformation|GetVelocity))
      (bind s (select (or $Cache (or saisi $Vole)) 0.0 (Math|Vector|VectorLengthXY vit)))
      (bind angle (Math|Rotator|NormalizeAxis (- (.yaw (Math|Conversions|RotationFromXVector vit)) (.yaw (Transformation|GetActorRotation)))))
      (bind recule (> (Math|Float|Absolute(Float) angle) 100.0))
      (@Tourne (Math|Interpolation|FInterpTo $Tourne (select (> s 25.0) (Math|Float|Clamp(Float) (select recule (Math|Rotator|NormalizeAxis (+ angle 180.0)) angle) -55.0 55.0) 0.0) Dt 8.0))
      (bind tour (Math|Float|Fraction (/ $Phase (* 2.0 %(pi)s))))
      (@Pas (select recule (- 1.0 tour) tour))
      (bind marche (Math|Float|Clamp(Float) (/ s 70.0) 0.0 1.0))
      (bind course (Math|Float|Clamp(Float) (/ (- s %(walk)s) (- %(run)s %(walk)s)) 0.0 1.0))
      (bind bas (Math|Float|Clamp(Float) (/ (- %(eye)s $Hauteur) (- %(eye)s 72.0)) 0.0 1.0))
      (if (SystemLibrary!!Utilities|IsValid $AnimBras)
        (AnimBras::SetMarcher :self $AnimBras :Marcher $Pas)
        (AnimBras::SetCourir :self $AnimBras :Courir (* 0.7 $Pas))
        (AnimBras::SetMarche :self $AnimBras :Marche marche)
        (AnimBras::SetCourse :self $AnimBras :Course course))
      (if (SystemLibrary!!Utilities|IsValid $AnimCorps)
        (AnimCorps::SetMarcher :self $AnimCorps :Marcher $Pas)
        (AnimCorps::SetCourir :self $AnimCorps :Courir (* 0.7 $Pas))
        (AnimCorps::SetRamper :self $AnimCorps :Ramper (* 1.2 $Pas))
        (AnimCorps::SetMarche :self $AnimCorps :Marche marche)
        (AnimCorps::SetCourse :self $AnimCorps :Course course)
        (AnimCorps::SetAccroupi :self $AnimCorps :Accroupi bas))
      (Transformation|SetRelativeLocationAndRotation :self %(m)s
        :NewLocation (%(v)s (- 0.0 (+ %(back)s (* bas (- %(low)s %(back)s)))) 0.0 (- (Math|Float|Max(Float) 0.0 (- $Hauteur %(eye)s)) (+ %(float)s (Components|Capsule|GetScaledCapsuleHalfHeight :self (Variables|Character|GetCapsuleComponent)))))
        :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (- $Tourne 90.0)))
      (bind traine (Math|Rotator|Delta(Rotator) $Main (Transformation|GetWorldRotation :self $Camera)))
      (Transformation|SetRelativeRotation :self $Bras :NewRotation (%(rot)s :Roll (* 0.3 (Math|Float|Clamp(Float) (.pitch traine) -20.0 20.0)) :Pitch 0.0 :Yaw (+ -90.0 (* 0.3 (Math|Float|Clamp(Float) (.yaw traine) -20.0 20.0)))))""" % dict(v, boucle=play("$Geste", 1000)))
