"""Materials of the whole house. Run in the editor (Python), after prepare_matieres.py.

ensure(["teck", ...])     textures + MI_<name> for these names (default: everything whose textures are ready). Only what changed is redone; about 12 names per call.
noms("salon", ...)        names used in these rooms, to slice: ensure(noms("salon")[0:12])
controle(names)           compares every instance with matieres.json -> list of faults, empty when all is well
planche(names)            rebuilds /Game/Essais/Matieres/Matieres: one ball and one plate per name; vue(k) takes the picture of row k
fondu, on/off at run time: scalar parameters Opacite (voile, buee), Lueur (lumineux), Allume and Visite (ecran)
"""
import hashlib, inspect, json, math, os, sys
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_couloir as bc
from build_couloir import AT, EAL, MAT, MEL, P, ROOT, SRC, TEX, custom, link, node, tex, to

L, SM, BM, ST = unreal.LinearColor, unreal.MaterialShadingModel, unreal.BlendMode, unreal.MaterialSamplerType
TAG, NIVEAU, NANITE = "ghriba", "/Game/Essais/Matieres/Matieres", unreal.MaterialUsage.MATUSAGE_NANITE
CAPTURES = os.path.join(ROOT, "build/unreal/captures/matieres")


def fiche():
    return json.load(open(os.path.join(SRC, "matieres.json"), encoding="utf-8"))


def noms(*lieux):
    return [n for n, d in fiche()["matieres"].items() if not lieux or set(d["lieux"]) & set(lieux)]


def stamp(x):
    return hashlib.sha1(json.dumps(x, sort_keys=True).encode()).hexdigest()[:12]


def fresh(a, s):
    return a and EAL.get_metadata_tag(a, TAG) == s


def seal(a, s):
    EAL.set_metadata_tag(a, TAG, s); EAL.save_loaded_asset(a, False)


# ------------------------------------------------------------------ textures
def textures(names, T):
    C, M = unreal.TextureCompressionSettings, unreal.TextureMipGenSettings
    todo, mark = [], lambda n: stamp([T[n]["sha1"], T[n]["sorte"], T[n].get("seuil"), 3] + (["vt"] if T[n].get("vt") else []))
    for n in names:
        a = tex(n)
        if "fichier" in T[n] and not fresh(a, mark(n)):
            todo.append(n)
    tasks = []
    for n in todo:
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(SRC, "tex", T[n]["fichier"]), destination_path=TEX, destination_name="T_" + n, automated=True, replace_existing=True, save=False).items():
            t.set_editor_property(k, v)
        tasks.append(t)
    if tasks:
        AT.import_asset_tasks(tasks)
    for n in sorted(todo, key=lambda x: x.endswith("_orm")):                         # relief before roughness, which leans on it
        a, s = tex(n), T[n]["sorte"]; assert a, "texture not imported: " + n
        p = dict(srgb=s in ("albedo", "planche", "ciel"), virtual_texture_streaming=bool(T[n].get("vt")), max_texture_size=0 if s == "ciel" else 4096,
                 compression_settings=dict(albedo=C.TC_DEFAULT, planche=C.TC_BC7, ciel=C.TC_BC7, detail=C.TC_BC7, normal=C.TC_NORMALMAP, orm=C.TC_MASKS)[s])
        if s == "normal":
            p["flip_green_channel"] = True                                            # OpenGL relief -> DirectX
        if s == "ciel":
            p["mip_gen_settings"] = M.TMGS_NO_MIPMAPS
        if s == "orm" and tex(n[:-3] + "normal"):                                     # far away, lost relief becomes roughness: no sparkles under the torch
            p.update(composite_texture=tex(n[:-3] + "normal"), composite_texture_mode=unreal.CompositeTextureMode.CTM_NORMAL_ROUGHNESS_TO_GREEN)
        if T[n].get("seuil") and T[n].get("alpha"):                                   # leaves keep their mass in the small mips
            p.update(do_scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .4))
        for k, v in p.items():
            if a.get_editor_property(k) != v:
                a.set_editor_property(k, v)
        seal(a, mark(n))
    return todo


# ------------------------------------------------------------------ masters
MATIERE = r"""
float2 d = (Det.xy * 2 - 1) * Detail;
float3 n = float3(Nor.xy * Relief + d, max(Nor.z, .2));
float cav = lerp(1, Orm.r, Cavite);                              // dirt and shade in the hollows, also under a direct light
float3 col = Alb * Teinte * cav * (1 + (Det.z - .5) * .8 * Detail);
float ro = Orm.g * Rug + (Det.w - .5) * 1.1 * Detail;
col *= lerp(1, .70 + .60 * Tache.g, Macro); ro += (Tache.r - .5) * .22 * Macro;
Normale = normalize(n);
Rugosite = clamp(ro, .035, 1);
Speculaire = .5 * lerp(1, Orm.r, .85);
return saturate(col);
"""


def sc(m, n, v, x=-900, y=0):
    return node(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=n, default_value=v)


def ve(m, n, v, x=-900, y=0):
    return node(m, unreal.MaterialExpressionVectorParameter, x, y, parameter_name=n, default_value=L(*v, 1))


def sample(m, n, t, kind, uv=None):
    e = node(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, 0, parameter_name=n, texture=tex(t), sampler_type=kind)
    if uv:
        link(uv, "", e, "UVs")
    return e


def op(m, cls, a, ao, b, bo):
    e = node(m, cls, -600, 0); link(a, ao, e, "A"); link(b, bo, e, "B"); return e


def times(m, a, ao, b, bo=""):
    return op(m, unreal.MaterialExpressionMultiply, a, ao, b, bo)


PROPS = {}


def master(n, shading=SM.MSM_DEFAULT_LIT, blend=BM.BLEND_OPAQUE, **k):
    PROPS[n] = dict(blend_mode=blend, shading_model=shading, **k)                     # set once the graph is complete, see maitre()
    return bc.new_material(n)


def corps(m, relie=True, vt=False):
    """The common body: albedo, relief, ORM, detail and slow variation."""
    d, v = ("defaut_vt", "SAMPLERTYPE_VIRTUAL_") if vt else ("enduit", "SAMPLERTYPE_")
    al, no, om = (sample(m, k, d + "_" + t, getattr(ST, v + s)) for k, t, s in (("Albedo", "albedo", "COLOR"), ("Normal", "normal", "NORMAL"), ("ORM", "orm", "MASKS")))
    de = sample(m, "Detail", "detail_grain", ST.SAMPLERTYPE_LINEAR_COLOR, times(m, node(m, unreal.MaterialExpressionTextureCoordinate, -1300, 0), "", sc(m, "DetailEchelle", 4.0)))
    w = node(m, unreal.MaterialExpressionComponentMask, -1200, 0, r=True, g=True, b=False, a=False)      # world position, sheared so walls vary too
    wp = node(m, unreal.MaterialExpressionWorldPosition, -1500, 0); z = node(m, unreal.MaterialExpressionComponentMask, -1300, 0, r=False, g=False, b=True, a=False); link(wp, "", w, ""); link(wp, "", z, "")
    s = op(m, unreal.MaterialExpressionAdd, w, "", times(m, z, "", node(m, unreal.MaterialExpressionConstant2Vector, -1300, 0, r=.71, g=.53), ""), "")
    ta = sample(m, "Tache", "ecaille", ST.SAMPLERTYPE_MASKS, times(m, s, "", node(m, unreal.MaterialExpressionConstant, -1300, 0, r=.0013), ""))
    un = node(m, unreal.MaterialExpressionConstant4Vector, -900, 0, constant=L(.5, .5, .5, .5)); sw = node(m, unreal.MaterialExpressionStaticSwitchParameter, -700, 0, parameter_name="Macro", default_value=False); link(ta, "RGB", sw, "True"); link(un, "", sw, "False")
    c = custom(m, MATIERE, ["Alb", "Nor", "Orm", "Det", "Tache", "Teinte", "Rug", "Relief", "Detail", "Cavite", "Macro"], [("Normale", 3), ("Rugosite", 1), ("Speculaire", 1)], "Matiere, detail et variation lente")
    for a, o, i in ((al, "RGB", "Alb"), (no, "RGB", "Nor"), (om, "RGB", "Orm"), (de, "RGBA", "Det"), (sw, "", "Tache"), (ve(m, "Teinte", (1, 1, 1)), "", "Teinte"), (sc(m, "Rugosite", 1.0), "", "Rug"), (sc(m, "Relief", 1.0), "", "Relief"), (sc(m, "Detail", .2), "", "Detail"), (sc(m, "Cavite", .45), "", "Cavite"), (sc(m, "MacroForce", 1.0), "", "Macro")):
        link(a, o, c, i)
    if relie:
        for e, o, p in ((c, "return", P.MP_BASE_COLOR), (c, "Rugosite", P.MP_ROUGHNESS), (c, "Speculaire", P.MP_SPECULAR), (c, "Normale", P.MP_NORMAL), (om, "B", P.MP_METALLIC), (om, "R", P.MP_AMBIENT_OCCLUSION)):
            to(e, o, p)
    return c, al, om


def dithered(m, al):
    """Alpha: sharp by default, dithered for hair and webs (Trame = 1)."""
    f = node(m, unreal.MaterialExpressionMaterialFunctionCall, -600, 0); f.set_material_function(unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA"))
    link(al, "A", f, "Alpha Threshold"); e = node(m, unreal.MaterialExpressionLinearInterpolate, -300, 0); link(al, "A", e, "A"); link(f, "", e, "B"); link(sc(m, "Trame", 0.0), "", e, "Alpha"); to(e, "", P.MP_OPACITY_MASK)


def M_Objet():
    m = master("M_Objet"); corps(m); return m


def M_Rompu():
    """M_Objet for textures with marks one recognises: the picture is shifted from zone to zone, and zones meet where it hides best. Two objects never show the same marks at the same place."""
    m = master("M_Rompu"); uv = node(m, unreal.MaterialExpressionTextureCoordinate, -2200, 0); d = [node(m, k, -2000, 200) for k in (unreal.MaterialExpressionDDX, unreal.MaterialExpressionDDY)]
    for e in d:
        link(uv, "", e, "")
    z = custom(m, "float2 p = UV * 1.9 + O.xy * .013 + O.z * .007; float k = 3.5 * (2 + sin(p.x * 1.7 + 1.5 * sin(p.y * 1.3)) + sin(p.y * 2.1 + 1.7 * cos(p.x * .9))), i = floor(k); float2 h = O.xy * .0137;\nPart = k - i; Autre = float3(UV + sin(float2(3.1, 7.3) * (i + 1) + h), 0);\nreturn float3(UV + sin(float2(3.1, 7.3) * i + h), 0);", ["UV", "O"], [("Autre", 3), ("Part", 1)], "Zones")
    link(uv, "", z, "UV"); link(node(m, unreal.MaterialExpressionObjectPositionWS, -2200, 300), "", z, "O"); T = []
    for o in ("return", "Autre"):
        c = node(m, unreal.MaterialExpressionComponentMask, -1600, 0, r=True, g=True, b=False, a=False); link(z, o, c, "")
        for k, t, a in (("Albedo", "enduit_albedo", ST.SAMPLERTYPE_COLOR), ("Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL), ("ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS)):
            e = sample(m, k, t, a, c); e.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_DERIVATIVE); I = [str(x) for x in MEL.get_material_expression_input_names(e)]
            for x, w in zip(d, ("DDX", "DDY")):
                link(x, "", e, next(j for j in I if w in j.upper()))
            T.append(e)
    b = custom(m, "float w = smoothstep(.38, .62, Part + dot(A1 - A2, .5)); Nor = lerp(N1, N2, w); Orm = lerp(O1, O2, w);\nreturn lerp(A1, A2, w);", ["A1", "N1", "O1", "A2", "N2", "O2", "Part"], [("Nor", 3), ("Orm", 3)], "Rencontre des zones")
    for e, i in zip(T, ("A1", "N1", "O1", "A2", "N2", "O2")):
        link(e, "RGB", b, i)
    link(z, "Part", b, "Part"); de = sample(m, "Detail", "detail_grain", ST.SAMPLERTYPE_LINEAR_COLOR, times(m, uv, "", sc(m, "DetailEchelle", 4.0)))
    c = custom(m, MATIERE, ["Alb", "Nor", "Orm", "Det", "Tache", "Teinte", "Rug", "Relief", "Detail", "Cavite", "Macro"], [("Normale", 3), ("Rugosite", 1), ("Speculaire", 1)], "Matiere et detail")
    for a, o, i in ((b, "return", "Alb"), (b, "Nor", "Nor"), (b, "Orm", "Orm"), (de, "RGBA", "Det"), (node(m, unreal.MaterialExpressionConstant4Vector, -900, 0, constant=L(.5, .5, .5, .5)), "", "Tache"), (ve(m, "Teinte", (1, 1, 1)), "", "Teinte"), (sc(m, "Rugosite", 1.0), "", "Rug"), (sc(m, "Relief", 1.0), "", "Relief"), (sc(m, "Detail", .2), "", "Detail"), (sc(m, "Cavite", .45), "", "Cavite"), (node(m, unreal.MaterialExpressionConstant, -900, 0, r=0), "", "Macro")):
        link(a, o, c, i)
    x = [node(m, unreal.MaterialExpressionComponentMask, -400, 0, r=k == 0, g=False, b=k == 2, a=False) for k in (0, 2)]
    for e in x:
        link(b, "Orm", e, "")
    for e, o, q in ((c, "return", P.MP_BASE_COLOR), (c, "Rugosite", P.MP_ROUGHNESS), (c, "Speculaire", P.MP_SPECULAR), (c, "Normale", P.MP_NORMAL), (x[1], "", P.MP_METALLIC), (x[0], "", P.MP_AMBIENT_OCCLUSION)):
        to(e, o, q)
    return m


def M_Grand():
    """Walls, floors, ceilings: the same with virtual textures."""
    m = master("M_Grand"); corps(m, vt=True); return m


def M_Tissu():
    """Cloth shading: a soft sheen at grazing angles. Its amount goes by the clear coat pin, which Python only reaches through material attributes."""
    m = master("M_Tissu", SM.MSM_CLOTH, use_material_attributes=True); a = node(m, unreal.MaterialExpressionMakeMaterialAttributes, 0, 0); c, al, om = corps(m, relie=False)
    for e, o, i in ((c, "return", "BaseColor"), (c, "Rugosite", "Roughness"), (c, "Speculaire", "Specular"), (c, "Normale", "Normal"), (om, "B", "Metallic"), (om, "R", "AmbientOcclusion"), (times(m, c, "return", ve(m, "Reflet", (1.3, 1.25, 1.2))), "", "SubsurfaceColor"), (sc(m, "Duvet", .55), "", "ClearCoat")):
        link(e, o, a, i)
    to(a, "", P.MP_MATERIAL_ATTRIBUTES); return m


def M_Cire():
    m = master("M_Cire", SM.MSM_SUBSURFACE); c, *_ = corps(m)
    to(times(m, c, "return", ve(m, "Chair", (.60, .42, .25))), "", P.MP_SUBSURFACE_COLOR); to(sc(m, "Densite", .45), "", P.MP_OPACITY); return m


def M_Decoupe():
    m = master("M_Decoupe", blend=BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.4); _, al, _ = corps(m); dithered(m, al); return m


def M_Meche():
    """Hair shading for modelled locks: the highlight runs across the strands, which lie along V. Normal takes the direction of the strand, ClearCoat the light let through from behind (Contrejour)."""
    m = master("M_Meche", SM.MSM_HAIR, BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.33, use_material_attributes=True); t = node(m, unreal.MaterialExpressionMakeMaterialAttributes, 0, 0)
    al, no, om = sample(m, "Albedo", "toison_meche_albedo", ST.SAMPLERTYPE_COLOR), sample(m, "Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL), sample(m, "ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS)
    f = node(m, unreal.MaterialExpressionMaterialFunctionCall, -600, 0); f.set_material_function(unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA")); link(al, "A", f, "Alpha Threshold")
    e = node(m, unreal.MaterialExpressionLinearInterpolate, -300, 0); link(al, "A", e, "A"); link(f, "", e, "B"); link(sc(m, "Trame", 0.0), "", e, "Alpha")
    c = custom(m, "Brin = normalize(float3(Nor.x * Relief, 1, Nor.y * Relief)); Rugosite = clamp(Orm.g * Rug, .10, 1); Speculaire = saturate(.5 * Orm.r * Mouille);\nreturn Alb * Teinte * lerp(1, Orm.r, .6);", ["Alb", "Nor", "Orm", "Teinte", "Rug", "Relief", "Mouille"], [("Brin", 3), ("Rugosite", 1), ("Speculaire", 1)], "Meche")
    for x, o, i in ((al, "RGB", "Alb"), (no, "RGB", "Nor"), (om, "RGB", "Orm"), (ve(m, "Teinte", (.7, .7, .7)), "", "Teinte"), (sc(m, "Rugosite", .55), "", "Rug"), (sc(m, "Relief", 1.0), "", "Relief"), (sc(m, "Mouille", 1.6), "", "Mouille")):
        link(x, o, c, i)
    for x, o, i in ((c, "return", "BaseColor"), (c, "Brin", "Normal"), (c, "Rugosite", "Roughness"), (c, "Speculaire", "Specular"), (sc(m, "Diffusion", .08), "", "Metallic"), (sc(m, "Contrejour", .12), "", "ClearCoat"), (e, "", "OpacityMask")):
        link(x, o, t, i)
    to(t, "", P.MP_MATERIAL_ATTRIBUTES); return m


def M_Feuillage():
    m = master("M_Feuillage", SM.MSM_TWO_SIDED_FOLIAGE, BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.4); c, al, _ = corps(m); dithered(m, al)
    to(times(m, c, "Speculaire", sc(m, "Brillance", .30)), "", P.MP_SPECULAR)      # .15 in the end: whole twigs shone white against the moon
    to(times(m, c, "return", sc(m, "Transmission", .4)), "", P.MP_SUBSURFACE_COLOR); return m


def M_Lumineux():
    """Embers, neon tube, bulbs: gives its own colour back as light. Lueur 0 = off. Palpitation: slow breathing of the embers."""
    m = master("M_Lumineux"); c, al, _ = corps(m)
    b = custom(m, "float t = View.GameTime; float k = Alb.r * 7 + (W.x + W.y) * .09;\nreturn Alb * Lueur * lerp(1, dot(Alb, .4) * (.62 + .25 * sin(t * 1.7 + k) + .13 * sin(t * 4.3 + k * 2.3)), Palpitation);", ["Alb", "W", "Lueur", "Palpitation"], [], "Lueur")
    link(al, "RGB", b, "Alb"); link(node(m, unreal.MaterialExpressionWorldPosition, -900, 0), "", b, "W"); link(sc(m, "Lueur", 0.0), "", b, "Lueur"); link(sc(m, "Palpitation", 0.0), "", b, "Palpitation"); to(b, "", P.MP_EMISSIVE_COLOR); return m


def M_Voile():
    """Mesh decal: soft alpha, lit like the wall under it. The mesh must not be Nanite."""
    m = master("M_Voile", blend=BM.BLEND_TRANSLUCENT, material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL)
    al, no, om = sample(m, "Albedo", "main_henne", ST.SAMPLERTYPE_COLOR), sample(m, "Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL), sample(m, "ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS)
    to(times(m, al, "RGB", ve(m, "Teinte", (1, 1, 1))), "", P.MP_BASE_COLOR); to(no, "RGB", P.MP_NORMAL); to(times(m, om, "G", sc(m, "Rugosite", 1.0)), "", P.MP_ROUGHNESS)
    to(times(m, al, "A", sc(m, "Opacite", 1.0)), "", P.MP_OPACITY); return m


def M_Buee():
    """Mist on a window or a mirror, what is written in it left clear. Opacite 0 = no mist: a puzzle can make it come."""
    m = master("M_Buee", blend=BM.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); al, om = sample(m, "Albedo", "main_henne", ST.SAMPLERTYPE_COLOR), sample(m, "ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS); no = sample(m, "Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL)
    to(times(m, al, "RGB", ve(m, "Teinte", (1, 1, 1))), "", P.MP_BASE_COLOR); to(times(m, al, "A", sc(m, "Opacite", 1.0)), "", P.MP_OPACITY); to(om, "G", P.MP_ROUGHNESS); to(no, "RGB", P.MP_NORMAL); return m


def M_Roche():
    """Bare rock projected along the three axes: no seams. Taille = centimetres per repeat."""
    m = master("M_Roche", tangent_space_normal=False)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -1800, 0); d = op(m, unreal.MaterialExpressionDivide, wp, "", sc(m, "Taille", 200.0), ""); ins, C = [], unreal.MaterialExpressionComponentMask
    for ax, (r, g, b) in (("X", (0, 1, 1)), ("Y", (1, 0, 1)), ("Z", (1, 1, 0))):
        uv = node(m, C, -1400, 0, r=bool(r), g=bool(g), b=bool(b), a=False); link(d, "", uv, "")
        for k, t, s in (("Albedo", "enduit_albedo", ST.SAMPLERTYPE_COLOR), ("Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL), ("ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS)):
            ins.append((k[0] + ax, sample(m, k, t, s, uv)))
    c = custom(m, r"""
float3 w = pow(abs(N), 5); w /= w.x + w.y + w.z;
float3 o = OX * w.x + OY * w.y + OZ * w.z, s = sign(N);
float3 a = AX * w.x + AY * w.y + AZ * w.z;
float3 nx = float3(NX.xy * Relief + N.yz, abs(NX.z) * N.x), ny = float3(NY.xy * Relief + N.xz, abs(NY.z) * N.y), nz = float3(NZ.xy * Relief + N.xy, abs(NZ.z) * N.z);
Normale = normalize(nx.zxy * w.x + ny.xzy * w.y + nz.xyz * w.z);
Rugosite = clamp(o.g * Rug, .05, 1); Speculaire = .5 * lerp(1, o.r, .85); Occlusion = o.r;
return a * Teinte * lerp(1, o.r, .45);
""", [i for i, _ in ins] + ["N", "Relief", "Rug", "Teinte"], [("Normale", 3), ("Rugosite", 1), ("Speculaire", 1), ("Occlusion", 1)], "Projection sur trois axes")
    for i, e in ins:
        link(e, "RGB", c, i)
    link(node(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), "", c, "N"); link(sc(m, "Relief", 1.0), "", c, "Relief"); link(sc(m, "Rugosite", 1.0), "", c, "Rug"); link(ve(m, "Teinte", (1, 1, 1)), "", c, "Teinte")
    to(c, "return", P.MP_BASE_COLOR)
    for a, b in (("Normale", P.MP_NORMAL), ("Rugosite", P.MP_ROUGHNESS), ("Speculaire", P.MP_SPECULAR), ("Occlusion", P.MP_AMBIENT_OCCLUSION)):
        to(c, a, b)
    return m


def M_Ciel():
    """Painted sky, mountains, moon: their own light. The mountains take the mist that hangs in front of them, like everything else, or they stay black behind grey trees."""
    m = master("M_Ciel", SM.MSM_UNLIT, BM.BLEND_TRANSLUCENT, two_sided=True, opacity_mask_clip_value=.5, use_translucency_vertex_fog=True, compute_fog_per_pixel=True)
    al = sample(m, "Albedo", "main_henne", ST.SAMPLERTYPE_COLOR); to(times(m, al, "RGB", sc(m, "Intensite", 1.76)), "", P.MP_EMISSIVE_COLOR); to(al, "A", P.MP_OPACITY); to(al, "A", P.MP_OPACITY_MASK); return m


def M_Verre():
    """Thin glass: coloured by what crosses it, dust where the roughness map is high. No refraction."""
    m = master("M_Verre", SM.MSM_THIN_TRANSLUCENT, BM.BLEND_TRANSLUCENT, two_sided=False, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    al, om = sample(m, "Albedo", "vitre_sale_albedo", ST.SAMPLERTYPE_COLOR), sample(m, "ORM", "vitre_sale_orm", ST.SAMPLERTYPE_MASKS)
    c = custom(m, "float s = smoothstep(.20, .70, Orm.g) * Salete; float f = pow(1 - saturate(dot(N, V)), 3);\nOpacite = saturate(s * .75 + f * .10); Rugosite = lerp(Rug, .55, s); Passe = pow(Tr, 1 + f * 2);\nreturn Alb * .55;", ["Alb", "Orm", "Salete", "Rug", "Tr", "N", "V"], [("Opacite", 1), ("Rugosite", 1), ("Passe", 3)], "Verre")
    for e, o, i in ((al, "RGB", "Alb"), (om, "RGB", "Orm"), (sc(m, "Salete", .5), "", "Salete"), (sc(m, "Rugosite", .05), "", "Rug"), (ve(m, "Transmittance", (.86, .92, .88)), "", "Tr"), (node(m, unreal.MaterialExpressionPixelNormalWS, -900, 0), "", "N"), (node(m, unreal.MaterialExpressionCameraVectorWS, -900, 0), "", "V")):
        link(e, o, c, i)
    to(c, "return", P.MP_BASE_COLOR); to(c, "Opacite", P.MP_OPACITY); to(c, "Rugosite", P.MP_ROUGHNESS)
    link(c, "Passe", node(m, unreal.MaterialExpressionThinTranslucentMaterialOutput, 0, 400), "TransmittanceColor"); return m


GOUTTES = r"""
float t = View.GameTime; float2 g = 0;                            // drops: rings that widen and die, each cell in its own time
for (int k = 0; k < 3; k++) {
    float2 q = W.xy / (62 + 27 * k) + k * float2(.37, .71), c = floor(q), f = q - c - .5;
    float h = frac(sin(dot(c, float2(127.1, 311.7)) + k * 17.3) * 43758.5453), u = t * (.22 + .05 * k) + h * 7, a = frac(u);
    float2 o = (frac(sin(floor(u) * float2(12.9, 78.2) + h * float2(39.4, 11.1)) * 43758.5453) - .5) * .3, d = f - o; float r = length(d) + .0001, e = r - a * .30;
    g += d / r * sin(e * 150) * exp(-e * e * 700) * (1 - a) * (1 - a) * step(.35, h);
}
float2 p = W.xy * .031; g = g * Gouttes + Houle * float2(sin(p.x + t * .7) + sin(p.y * 1.9 - p.x * .8 + t * 1.1), cos(p.y * 1.3 + t * .6) + sin(p.x * 2.3 + p.y + t * .9));
Normale = normalize(N + float3((A.xy + B.xy * (1 - Film)) * Rides + g, 0));
Rugosite = clamp(Orm.g * .8, .025, 1); Flotte = lerp(smoothstep(.10, .45, Orm.g), Alb.a, FlotteAlpha);
return Alb.rgb;
"""


def M_Eau():
    """Still water: what floats is painted, the rest is deep and dark. Slow swell (Houle), drops falling here and there (Gouttes). Film = 1: water spilled on a floor, cut out by its alpha, relief that stays put."""
    m = master("M_Eau", SM.MSM_SINGLE_LAYER_WATER, tangent_space_normal=False)
    al, om = sample(m, "Albedo", "enduit_albedo", ST.SAMPLERTYPE_COLOR), sample(m, "ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS); uv = node(m, unreal.MaterialExpressionTextureCoordinate, -1500, 0); ns = []; film = sc(m, "Film", 0.0)
    i = node(m, unreal.MaterialExpressionOneMinus, -1500, 200); link(film, "", i, ""); T = times(m, node(m, unreal.MaterialExpressionTime, -1500, 100), "", i, "")
    for k, v in ((1.0, (.006, .004)), (1.7, (-.005, .007))):
        p = node(m, unreal.MaterialExpressionPanner, -1200, 0, speed_x=v[0], speed_y=v[1]); link(times(m, uv, "", node(m, unreal.MaterialExpressionConstant, -1400, 0, r=k)), "", p, "Coordinate"); link(T, "", p, "Time"); ns.append(sample(m, "Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL, p))
    c = custom(m, GOUTTES, ["Alb", "Orm", "A", "B", "W", "N", "Film", "Rides", "FlotteAlpha", "Gouttes", "Houle"], [("Normale", 3), ("Rugosite", 1), ("Flotte", 1)], "Eau")
    for e, o, i in ((al, "RGBA", "Alb"), (om, "RGB", "Orm"), (ns[0], "RGB", "A"), (ns[1], "RGB", "B"), (node(m, unreal.MaterialExpressionWorldPosition, -900, 0), "", "W"), (node(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), "", "N"), (film, "", "Film"), (sc(m, "Rides", .1), "", "Rides"), (sc(m, "FlotteAlpha", 0.0), "", "FlotteAlpha"), (sc(m, "Gouttes", .10), "", "Gouttes"), (sc(m, "Houle", .004), "", "Houle")):
        link(e, o, c, i)
    to(c, "return", P.MP_BASE_COLOR); to(c, "Normale", P.MP_NORMAL); to(c, "Rugosite", P.MP_ROUGHNESS); to(c, "Flotte", P.MP_OPACITY); to(al, "A", P.MP_OPACITY_MASK)
    w = node(m, unreal.MaterialExpressionSingleLayerWaterMaterialOutput, 0, 400); link(ve(m, "Diffusion", (.0006, .0007, .0005)), "", w, "ScatteringCoefficients"); link(ve(m, "Absorption", (.030, .022, .028)), "", w, "AbsorptionCoefficients"); return m


def coule(m, name, kind, t, flip=False):
    """Texture running down the fall: the pieces have V going up. flip: the streaks of the picture lie along U."""
    uv = node(m, unreal.MaterialExpressionTextureCoordinate, -1500, 0); c = custom(m, "float2 p = float2(UV.x, UV.y + View.GameTime * Defilement); return %s;" % ("p.yx" if flip else "p"), ["UV", "Defilement"], [], "Defilement"); c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    link(uv, "", c, "UV"); link(sc(m, "Defilement", .5), "", c, "Defilement"); return sample(m, name, t, kind, c)


def M_Liquide():
    """Oil and juice: glossy, opaque, running down where the surface is steep (Defilement: repeats per second), still in the tank."""
    m = master("M_Liquide"); al, om, a, b = sample(m, "Albedo", "enduit_albedo", ST.SAMPLERTYPE_COLOR), sample(m, "ORM", "enduit_orm", ST.SAMPLERTYPE_MASKS), sample(m, "Normal", "enduit_normal", ST.SAMPLERTYPE_NORMAL), coule(m, "Normal", ST.SAMPLERTYPE_NORMAL, "enduit_normal")
    e = coule(m, "Tache", ST.SAMPLERTYPE_MASKS, "ecaille")
    c = custom(m, "float s = 1 - smoothstep(.55, .85, abs(N.z)); float3 n = lerp(A, B, s); n.xy += (E.rg - .5) * .35 * s; Normale = normalize(n); Rugosite = clamp(Orm.g, .035, 1);\nreturn Alb * lerp(1, .75 + .6 * E.b, s);", ["Alb", "Orm", "A", "B", "E", "N"], [("Normale", 3), ("Rugosite", 1)], "Liquide")
    for x, o, i in ((al, "RGB", "Alb"), (om, "RGB", "Orm"), (a, "RGB", "A"), (b, "RGB", "B"), (e, "RGB", "E"), (node(m, unreal.MaterialExpressionVertexNormalWS, -900, 0), "", "N")):
        link(x, o, c, i)
    to(c, "return", P.MP_BASE_COLOR); to(c, "Normale", P.MP_NORMAL); to(c, "Rugosite", P.MP_ROUGHNESS); return m


def M_Filet():
    """Falling water: clear, streaks of light running down. Opacite 0 = the spring is dry."""
    m = master("M_Filet", blend=BM.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); al = coule(m, "Albedo", ST.SAMPLERTYPE_COLOR, "main_henne", True)
    c = custom(m, "float f = pow(1 - saturate(abs(dot(N, V))), 3); Voir = saturate(Alb.a * 1.4 + .05 + f * .30) * Opacite;\nreturn Alb.rgb * .8;", ["Alb", "N", "V", "Opacite"], [("Voir", 1)], "Filet")
    for x, o, i in ((al, "RGBA", "Alb"), (node(m, unreal.MaterialExpressionPixelNormalWS, -900, 0), "", "N"), (node(m, unreal.MaterialExpressionCameraVectorWS, -900, 0), "", "V"), (sc(m, "Opacite", 1.0), "", "Opacite")):
        link(x, o, c, i)
    to(c, "return", P.MP_BASE_COLOR); to(c, "Voir", P.MP_OPACITY); to(node(m, unreal.MaterialExpressionConstant, -300, 0, r=.06), "", P.MP_ROUGHNESS); return m


def M_Ecran():
    """Television, port of game/shaders/ecran.gdshader. Allume 0-1; Visite 0-1: someone walks up to the other side of the glass (Silhouette, alpha)."""
    m = master("M_Ecran"); si = node(m, unreal.MaterialExpressionTextureObjectParameter, -900, 0, parameter_name="Silhouette", texture=tex("main_henne"), sampler_type=ST.SAMPLERTYPE_COLOR)
    c = custom(m, r"""
#define H(p) frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453)
float t = fmod(View.GameTime, 512.0), f = floor(t * 24), row = floor(UV.y * 240);
float roll = smoothstep(0, .10, abs(frac(UV.y + t * .13) - .5));
float n = H(float2(floor(UV.x * 300 + H(float2(row, f)) * 6), row + f * 1.7));
float v = n * n * (.45 + .55 * roll) * (.78 + .22 * sin(UV.y * 240 * 6.2831));
float2 s = (UV - float2(.5, 1)) / lerp(.35, 1.7, Visite) + float2(.5, 1);
float g = all(s > 0) && all(s < 1) ? Texture2DSampleLevel(Silhouette, SilhouetteSampler, s, 0).a : 0;
v *= 1 - .75 * g * smoothstep(.05, .25, Visite);
return float3(.62, .80, 1) * v * Lueur * Allume;
""", ["UV", "Silhouette", "Visite", "Lueur", "Allume"], [], "Neige")
    for e, i in ((node(m, unreal.MaterialExpressionTextureCoordinate, -900, 0), "UV"), (si, "Silhouette"), (sc(m, "Visite", 0.0), "Visite"), (sc(m, "Lueur", 9.0), "Lueur"), (sc(m, "Allume", 0.0), "Allume")):
        link(e, "", c, i)
    to(c, "", P.MP_EMISSIVE_COLOR); to(node(m, unreal.MaterialExpressionConstant3Vector, -300, 0, constant=L(.010, .011, .010, 1)), "", P.MP_BASE_COLOR); to(node(m, unreal.MaterialExpressionConstant, -300, 0, r=.08), "", P.MP_ROUGHNESS); return m


MAITRES = {f.__name__: f for f in (M_Objet, M_Rompu, M_Grand, M_Tissu, M_Cire, M_Decoupe, M_Meche, M_Feuillage, M_Lumineux, M_Voile, M_Buee, M_Roche, M_Ciel, M_Verre, M_Eau, M_Liquide, M_Filet, M_Ecran)}


def maitre(n):
    """Builds a master once; again only when its code changes."""
    if n not in MAITRES:
        return unreal.load_asset(MAT + "/" + n)
    s = stamp([inspect.getsource(f) for f in (MAITRES[n], corps, dithered, coule, sample, sc, ve)] + [MATIERE] + [GOUTTES] * (n == "M_Eau")); m = unreal.load_asset(MAT + "/" + n)
    if not fresh(m, s):
        m = MAITRES[n]()
        for a, b in PROPS[n].items():
            m.set_editor_property(a, b)
        for e in MEL.get_material_expressions(m):                                     # Unreal adds an empty output node of its own for water and thin glass
            if "MaterialOutput" in e.get_class().get_name() and not any(MEL.get_inputs_for_material_expression(m, e)):
                MEL.delete_material_expression(m, e)
        bc.finish(m); assert MEL.get_statistics(m).get_editor_property("num_pixel_shader_instructions") > 0, n + " does not compile: see the log"
        seal(m, s)
    return m


# ------------------------------------------------------------------ instances
def permis(i, d, tenu=False):
    """The game alone turns a material grey on a Nanite mesh when it lacks this permission; the editor adds it without a word. True when it had to be given. tenu: it had the permission before being rewritten."""
    if not (d["nanite"] or tenu) or (MEL.has_material_usage_override(i, NANITE) and MEL.has_material_usage(i, NANITE)):
        return False
    MEL.set_material_usage_override(i, NANITE, True, True); return True


def instance(n, d):
    p = maitre(d["maitre"]); s = stamp([d[k] for k in ("maitre", "textures", "scalaires", "vecteurs", "interrupteurs", "deux_faces")] + [d.get("melange")])
    i = unreal.load_asset(MAT + "/MI_" + n) or AT.create_asset("MI_" + n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if fresh(i, s) and i.get_editor_property("parent") == p:
        if permis(i, d):
            EAL.save_loaded_asset(i, False)
        return False
    tenu = MEL.has_material_usage_override(i, NANITE); MEL.set_material_instance_parent(i, p); MEL.clear_all_material_instance_parameters(i)
    for k, v in d["textures"].items():
        MEL.set_material_instance_texture_parameter_value(i, k, tex(v))
    for k, v in d["scalaires"].items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in d["vecteurs"].items():
        MEL.set_material_instance_vector_parameter_value(i, k, L(*v, 1))
    for k, v in d["interrupteurs"].items():
        MEL.set_material_instance_static_switch_parameter_value(i, k, v)
    o = unreal.MaterialInstanceBasePropertyOverrides()
    if d["deux_faces"]:
        o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True)
    if d.get("melange"):
        o.set_editor_property("override_blend_mode", True); o.set_editor_property("blend_mode", dict(opaque=BM.BLEND_OPAQUE, decoupe=BM.BLEND_MASKED, translucide=BM.BLEND_TRANSLUCENT)[d["melange"]])
    i.set_editor_property("base_property_overrides", o); MEL.update_material_instance(i); permis(i, d, tenu); seal(i, s); return True


def ensure(names=None):
    F = fiche(); M, T = F["matieres"], F["textures"]; out = dict(textures=0, matieres=0, passees=[])
    names = [n for n in (names or M) if n]
    pret = lambda n: n in M and M[n]["genre"] not in ("couloir", "manquante") and all("fichier" in T[t] for t in M[n]["textures"].values())
    todo = [n for n in names if pret(n)]
    out["passees"] = [n for n in names if n not in todo and not (n in M and unreal.load_asset(MAT + "/MI_" + n))]      # neither made here nor by build_couloir: run prepare_matieres.py for its room
    out["textures"] = len(textures(sorted({t for n in todo for t in M[n]["textures"].values()} | {t for t in T if t.startswith(("detail_", "defaut_vt_"))}), T))
    out["matieres"] = sum(instance(n, M[n]) for n in todo)
    bc.log("matieres", out); return out


def controle(names=None):
    """Every parameter points to the right texture, imported the right way, and the shaders compile."""
    F = fiche(); bad = []; S = dict(albedo=(True, "TC_DEFAULT"), planche=(True, "TC_BC7"), ciel=(True, "TC_BC7"), detail=(False, "TC_BC7"), normal=(False, "TC_NORMALMAP"), orm=(False, "TC_MASKS"))
    for n in names or list(F["matieres"]):
        d = F["matieres"][n]; i = unreal.load_asset(MAT + "/MI_" + n)
        if d["genre"] in ("couloir", "manquante"):
            continue
        if not i:
            bad.append(n + " absente"); continue
        if i.get_editor_property("parent").get_name() != d["maitre"]:
            bad.append(n + " : mauvais parent")
        if d["nanite"] and not (MEL.has_material_usage_override(i, NANITE) and MEL.has_material_usage(i, NANITE)):
            bad.append(n + " : grise dans le jeu (permission Nanite)")
        for k, t in d["textures"].items():
            a = MEL.get_material_instance_texture_parameter_value(i, k); s = F["textures"][t]["sorte"]
            if not a or a.get_name() != "T_" + t:
                bad.append("%s.%s -> %s" % (n, k, a and a.get_name())); continue
            if (a.get_editor_property("srgb"), a.get_editor_property("compression_settings").name) != S[s] or a.get_editor_property("flip_green_channel") != (s == "normal") or a.get_editor_property("virtual_texture_streaming") != bool(F["textures"][t].get("vt")):
                bad.append("%s : reglages de %s" % (n, t))
    return bad


# ------------------------------------------------------------------ trial level
def planche(names, cols=8):
    """A wall of samples: a plate (one repeat) and a ball per name, soft neutral light and a grazing torch, same exposure as the game."""
    les, act = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist(NIVEAU):
        les.load_level(NIVEAU); act.destroy_actors([a for a in act.get_all_level_actors() if not isinstance(a, unreal.WorldSettings) and type(a) is not unreal.Brush])
    else:
        les.new_level(NIVEAU)

    def spawn(cls, name, loc, rot=None):
        a = act.spawn_actor_from_class(cls, unreal.Vector(*loc), rot or unreal.Rotator()); a.set_actor_label(name); return a

    def mesh(name, m, loc, rot, s, mat=None):
        a = spawn(unreal.StaticMeshActor, name, loc, rot); c = a.static_mesh_component; c.set_static_mesh(unreal.load_asset(m)); a.set_actor_scale3d(unreal.Vector(*s))
        if mat:
            c.set_material(0, unreal.load_asset(mat))
        return a
    rows = math.ceil(len(names) / cols); X = lambda c: ((cols - 1) / 2 - c) * 62; Z = lambda r: -r * 77
    mesh("fond", "/Engine/BasicShapes/Cube", (0, 34, Z(rows / 2)), None, (cols, .1, rows + 3), MAT + "/MI_enduit")
    for k, n in enumerate(names):
        c, r = k % cols, k // cols; m = MAT + "/MI_" + n
        mesh(n, "/Engine/BasicShapes/Plane", (X(c), 20, Z(r) + 12), unreal.Rotator(roll=90, pitch=0, yaw=180), (.5, .5, .5), m); mesh(n + "_boule", "/Engine/BasicShapes/Sphere", (X(c) - 8, -4, Z(r) - 25), None, (.27, .27, .27), m)
        t = spawn(unreal.TextRenderActor, n + "_nom", (X(c) + 27, 2, Z(r) - 46), unreal.Rotator(yaw=-90)); t.text_render.set_editor_property("text", n); t.text_render.set_editor_property("world_size", 6.0)
    for r in range(0, rows, 4):
        z = Z(r + 1.5)
        k = spawn(unreal.RectLight, "douce_%d" % r, (-90, -400, z + 80), unreal.Rotator(yaw=84, pitch=-10)).light_component; t = spawn(unreal.SpotLight, "torche_%d" % r, (330, -110, z + 60), unreal.Rotator(yaw=158, pitch=-10)).light_component
        for l, p in ((k, dict(intensity=210, source_width=250, source_height=250, attenuation_radius=900)), (t, dict(intensity=420, inner_cone_angle=20, outer_cone_angle=60, attenuation_radius=1000, source_radius=1.5))):
            l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            for a, b in p.items():
                l.set_editor_property(a, b)
        t.set_light_color(L(1, .90, .76)); c = spawn(unreal.CameraActor, "vue_%d" % (r // 4), (0, -470, z), unreal.Rotator(yaw=90)).camera_component; c.set_editor_property("field_of_view", 61.0); c.set_editor_property("aspect_ratio", 16 / 9)
    pp = spawn(unreal.PostProcessVolume, "image", (0, 0, 0)); pp.set_editor_property("unbound", True); s = pp.get_editor_property("settings")
    for a, b in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=bc.EXPOSURE).items():
        s.set_editor_property("override_" + a, True); s.set_editor_property(a, b)
    pp.set_editor_property("settings", s); les.save_current_level()


def vue(k, nom, n=14):
    """Picture of rows 4k to 4k+3 -> build/unreal/captures/matieres/<nom>.png. Written before it returns; call twice, some seconds apart, the first time the textures are loaded."""
    os.makedirs(CAPTURES, exist_ok=True); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cam = next((a for a in act.get_all_level_actors() if a.get_actor_label() == "vue_%d" % k), None)
    if not cam:
        return
    unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 1")
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB); a = act.spawn_actor_from_class(unreal.SceneCapture2D, cam.get_actor_location(), cam.get_actor_rotation()); c = a.capture_component2d
    for x, y in dict(texture_target=rt, fov_angle=61.0, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True).items():
        c.set_editor_property(x, y)
    q = c.get_editor_property("post_process_settings"); LU = (("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.LUMEN), ("reflection_method", unreal.ReflectionMethod.LUMEN))
    for x, y in LU:                                                                   # a capture comes without Lumen: no bounce, no mirror
        q.set_editor_property("override_" + x, True); q.set_editor_property(x, y)
    c.set_editor_property("post_process_settings", q); c.set_editor_property("show_flag_settings", [unreal.EngineShowFlagsSetting(x, True) for x in ("LocalExposure", "LumenGlobalIllumination", "LumenReflections")])
    for _ in range(n):                                                                # Lumen settles over a few passes
        c.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, CAPTURES, nom + ".png"); act.destroy_actor(a)


def grandeur(paires, noms="taille_%s"):
    """Third trial: [(material, wall behind)] on plates of their true size, one after the other, seen by torch light from where the player stands. One picture each."""
    G = fiche()["matieres"]; planche([m for m, _ in paires][:1]); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    act.destroy_actors([a for a in act.get_all_level_actors() if isinstance(a, (unreal.StaticMeshActor, unreal.TextRenderActor, unreal.RectLight, unreal.SpotLight, unreal.CameraActor))]); vus = []
    for k, (m, f) in enumerate(paires):
        t, x = min(G[m]["m_par_uv"] or 1, 3) * 100, k * 1500
        for n, y, e in ((f, 0, 500), (m, -.4, t)):
            a = act.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=90, pitch=0, yaw=180)); c = a.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane")); a.set_actor_scale3d(unreal.Vector(e / 100, e / 100, 1)); c.set_material(0, unreal.load_asset(MAT + "/MI_" + n))
        d = max(t * 1.05, 60); l = act.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x + d * .35, -d * 1.05, d * .2), unreal.Rotator(yaw=108, pitch=-10)).light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        for p, v in dict(intensity=60 * (d / 100) ** 2 + 6, inner_cone_angle=12, outer_cone_angle=42, attenuation_radius=1200, source_radius=1.5).items():
            l.set_editor_property(p, v)
        l.set_light_color(L(1, .90, .76)); c = act.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(x, -d, 0), unreal.Rotator(yaw=90)); c.set_actor_label("vue_%d" % k); vus.append((k, noms % m))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); return vus


def eaux(names):
    """Second trial, three names at most: each liquid in a black-bottomed stone basin that gets deeper, a lamp flame above, seen from standing height."""
    planche(names, cols=max(len(names), 4)); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    act.destroy_actors([a for a in act.get_all_level_actors() if isinstance(a, (unreal.StaticMeshActor, unreal.TextRenderActor, unreal.RectLight, unreal.SpotLight, unreal.CameraActor))])
    def pose(m, loc, rot, s, mat):
        a = act.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), rot or unreal.Rotator()); c = a.static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/" + m)); a.set_actor_scale3d(unreal.Vector(*s)); c.set_material(0, unreal.load_asset(MAT + "/MI_" + mat)); return a
    pose("Plane", (0, 60, -22), unreal.Rotator(roll=-13), (len(names) * 1.2, 2.4, 1), "pave_etable"); pose("Plane", (0, 170, 60), unreal.Rotator(roll=90, pitch=0, yaw=180), (len(names) * 1.2, 2.4, 1), "moellons")
    for k, n in enumerate(names):
        x = ((len(names) - 1) / 2 - k) * 110; pose("Plane", (x, 60, 0), None, (1.0, 2.1, 1), n); f = pose("Sphere", (x, 110, 22), None, (.02, .02, .05), "braise_vive"); f.static_mesh_component.set_editor_property("cast_shadow", False)
        l = act.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, 110, 24)).light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); l.set_editor_property("intensity", 6.0); l.set_editor_property("source_radius", 1.2); l.set_editor_property("attenuation_radius", 500.0); l.set_light_color(L(1, .62, .28))
    c = act.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, -150, 135), unreal.Rotator(yaw=90, pitch=-30)); c.set_actor_label("vue_0")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
