"""Shared workshop of the salon, axxam, small-object and basement scripts: separate parts with a pivot, checks, opening tests, pictures, spec sheet.

A prop function returns a list of Piece. Everything is modelled in house space (metres, Z up); a part that opens or can be taken is
then exported around its own origin. game/assets/models/<lieu>/pieces.json keeps where each part goes, how it moves and what it weighs.
"""
import json, math, os, random, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, mathutils
from mathutils.bvhtree import BVHTree
import objets_couloir as oc
from objets_couloir import *
from textures_objets import TAILLE
from textures_maison import TAILLE_M, REMPLACE_M

SIZE.update(TAILLE); SIZE.update(TAILLE_M)
VRAIES = dict(noir="noir_use", fil="coton_file", dorure="dorure_usee", meche="meche_brulee", ampoule_morte="ampoule_poudree")      # plain colours of the first import -> real materials, same scale
SIZE.update({k: SIZE[v] for k, v in VRAIES.items()})
MODELES = os.path.join(ROOT, "game/assets/models")
LIEU, ATELIER, DECOR = "", {}, {}
Rz = lambda a: Matrix.Rotation(a, 4, "Z")
Rx = lambda a: Matrix.Rotation(a, 4, "X")
Ry = lambda a: Matrix.Rotation(a, 4, "Y")
Tr = lambda *a: Matrix.Translation(Vector(a[0] if len(a) == 1 else a))


# see-through materials: colour, roughness, and how Unreal should treat them
CLAIR = dict(verre_the=((.86, .93, .88), .06), verre_vitre=((.80, .86, .84), .12), verre_lampe=((.95, .93, .88), .05), verre_martele=((.78, .84, .78), .34), verre_vert=((.20, .42, .24), .07))
FLAT.update({k: (c, r, 0) for k, (c, r) in CLAIR.items()}); FLAT.update(the=((.030, .011, .004), .10, 0), dorure=((.62, .42, .16), .30, 1), meche=((.020, .017, .015), .95, 0))


DECOUPES = ("feuilles_chene_vert", "pochoir_ecole", "feuilles_frene", "feuilles_lentisque", "feuilles_zeen", "feuilles_houx", "fougere_aigle", "feuilles_sol", "pochoirs", "toison_poil", "toison_meche", "paille_brins", "cheveux_meches", "grillage_poule", "herbes_seches", "plumes_poule", "empreintes_boue", "dentelle", "toile_araignee", "mains_glace", "griffures", "cheveux_trempes", "feuilles_olivier", "oliviers_loin", "feuilles_figue", "plantes_sauvages", "lierre", "arbres_loin", "feuilles_vigne", "coulures_facade", "boue_rive", "empreintes_moulin", "comptes_moulin", "capillaire", "laurier_rose", "cresson", "voile_mariee", "pochoir_source", "pas_mouilles", "cheveux_noyes_brins", "eau_repandue")                              # cut out by the alpha of their colour, seen from both sides

FEUILLAGE = ("feuilles_chene_vert", "feuilles_frene", "feuilles_lentisque", "feuilles_zeen", "feuilles_houx", "fougere_aigle", "feuilles_sol", "feuilles_olivier", "feuilles_figue", "plantes_sauvages", "lierre", "arbres_loin", "feuilles_vigne", "herbes_seches", "oliviers_loin", "capillaire", "laurier_rose", "voile_mariee", "voile_noye")

EAUX = ("eau_source", "filet_source")                                                          # clear water: what floats on it is painted, the rest lets the bottom through


LUMINEUX = {"ciel_nuit": .36, "fond_montagnes": .36, "lune": 2.2}               # painted sky and far country: they give their own light, by how much


def souder(o, d=1e-6):
    """Welds the seam and the poles of a turned part: smooth normals there, and no degenerate triangles. UVs live on the corners, so they stay."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=d); bm.to_mesh(o.data); bm.free(); return o


def tour(*a, **k):
    return souder(oc.tour(*a, **k))


def lathe(*a, **k):
    return souder(oc.lathe(*a, **k))


def preparer():
    """Fresh scene, with the glass materials ready."""
    reset()
    for k, (c, r) in CLAIR.items():
        b = material(k).node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.46
    for k, f in LUMINEUX.items():
        p = os.path.join(TEX, k + "_albedo.webp")
        if os.path.exists(p):
            m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); i, e, x, tr = (t.nodes.new("ShaderNode" + n) for n in ("TexImage", "Emission", "MixShader", "BsdfTransparent")); i.image = bpy.data.images.load(p); i.extension = "EXTEND"; e.inputs[1].default_value = f; t.links.new(i.outputs[0], e.inputs[0]); t.links.new(i.outputs[1], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    for k in EAUX:
        if os.path.exists(os.path.join(TEX, k + "_albedo.webp")):                # tinted clear sheet + mirror by the angle of view (no refraction: lamps would leave the bottom black)
            T = material(k).node_tree; a = next(q for q in T.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name); o = next(q for q in T.nodes if q.type == "OUTPUT_MATERIAL"); pb = T.nodes["Principled BSDF"]; tr, gl, fr, m1, m2 = (T.nodes.new("ShaderNode" + q) for q in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "MixShader")); L = T.links.new; tr.inputs[0].default_value = (.66, .77, .70, 1) if k == "eau_source" else (.93, .96, .95, 1); gl.inputs[1].default_value = .015; fr.inputs[0].default_value = 1.33
            nm = pb.inputs["Normal"].links[0].from_socket if pb.inputs["Normal"].links else None; [L(nm, q.inputs["Normal"]) for q in (gl, fr) if nm]; L(a.outputs[1], m1.inputs[0]); L(tr.outputs[0], m1.inputs[1]); L(pb.outputs[0], m1.inputs[2]); L(fr.outputs[0], m2.inputs[0]); L(m1.outputs[0], m2.inputs[1]); L(gl.outputs[0], m2.inputs[2]); L(m2.outputs[0], o.inputs[0])
    for k in DECOUPES:
        if os.path.exists(os.path.join(TEX, k + "_albedo.webp")):
            T = material(k).node_tree; T.links.new(next(q for q in T.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name).outputs[1], T.nodes["Principled BSDF"].inputs["Alpha"])
            if k in FEUILLAGE:                                                  # a leaf lets part of the light through: as Two Sided Foliage does in Unreal
                T.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .15   # flat cards: a whole sprig would flash white against the moon
                a = next(q for q in T.nodes if q.type == "TEX_IMAGE" and "albedo" in q.image.name); o = next(q for q in T.nodes if q.type == "OUTPUT_MATERIAL"); tl, tr, m1, m2, g = (T.nodes.new("ShaderNode" + q) for q in ("BsdfTranslucent", "BsdfTransparent", "MixShader", "MixShader", "Gamma")); L = T.links.new
                g.inputs[1].default_value = .80; L(a.outputs[0], g.inputs[0]); L(g.outputs[0], tl.inputs[0]); L(a.outputs[1], m1.inputs[0]); L(tr.outputs[0], m1.inputs[1]); L(tl.outputs[0], m1.inputs[2]); m2.inputs[0].default_value = .42; L(T.nodes["Principled BSDF"].outputs[0], m2.inputs[1]); L(m1.outputs[0], m2.inputs[2]); L(m2.outputs[0], o.inputs[0])


class Piece:
    """genre: fixe, ouvrant (axe + course: degrees if tourne, else metres) or libre. origine: pivot in house space; None: centre of the part."""
    def __init__(s, nom, objs, genre="fixe", origine=None, axe=None, course=None, tourne=True, masse=None, son="bois", note="", montre=0.0, contact=(), rot=None):
        s.nom, s.objs, s.genre, s.origine, s.axe, s.course, s.tourne, s.masse, s.son, s.note, s.montre, s.contact, s.rot = nom, [o for o in objs if o], genre, origine, axe, course, tourne, masse, son, note, montre, contact, rot

    def pose(s, t):
        """Transform in house space at the fraction t of the travel."""
        if s.genre != "ouvrant" or not t:
            return Matrix.Identity(4)
        a, c = Vector(s.axe).normalized(), s.course * t
        return Tr(s.origine) @ Matrix.Rotation(math.radians(c), 4, a) @ Tr(-Vector(s.origine)) if s.tourne else Tr(a * c)


def lieu(nom):
    global LIEU
    LIEU = nom


def objet(lo, hi, cam, cible=None, lampe=None, haut=False, res=None, angle=None, expo=.3, fond=()):
    def deco(f):
        ATELIER[f.__name__] = dict(f=f, lo=lo, hi=hi, cam=cam, cible=cible or tuple((a + b) / 2 for a, b in zip(lo, hi)), lampe=lampe, haut=haut, angle=angle, expo=expo, lieu=LIEU, fond=fond); return f
    return deco


def decor(f):
    DECOR[LIEU] = f; return f


def dossier(l):
    return os.path.join(MODELES, l)


def carnet(l):
    p = os.path.join(dossier(l), "pieces.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def arbre(o, M=Matrix.Identity(4)):
    me = o.data; me.calc_loop_triangles(); return BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles])


def croisements(faits):
    """Opens every moving part and counts the triangles that cross the rest, closed and along the travel."""
    out = []
    for p, o in faits:
        if p.genre != "ouvrant":
            continue
        autres = [(q.nom, arbre(r)) for q, r in faits if q is not p and q.nom not in p.contact]
        for t in (0, .02, .1, .3, .6, 1):
            a = arbre(o, p.pose(t))
            for n, b in autres:
                k = a.overlap(b)
                if k:
                    v = o.data.loop_triangles[k[0][0]].center; w = p.pose(t) @ Vector(v)
                    out.append("%s croise %s a %d %% (%d, vers %s)" % (p.nom, n, t * 100, len(k), [round(x, 3) for x in w]))
    return out


# Triangles kept for the heaviest props, so that every place stays under 400 000. The flat parts pay first, the shading stays that of the dense mesh.
BUDGET = dict(television=40500, verres=17500, buffet=30500, banquette_fond=31000, banquette_fenetre=22000, rideau_salon_g=17500, rideau_salon_d=17500, theiere=15000, bougies=14500,
              chapelets=12000, toison=14000, coffre=13500, metier=17500, foyer=12500, jarres_soupente=12500,
              vaisselle_buffet=24000, rideau_perles=12500, couscoussier=11500, seau_evier=8500, ustensiles_mur=10000, bouteille_gaz=7800, porte_cour=8800, pain_table=13500, provisions=12500, refrigerateur=15000, tableau_fusibles=13500, paillasse=14500, cuisiniere=15700, fenetre_cuisine=12500, batterie_cuisine=16000, contenu_frigo=12500, radio_cuisine=14000,
              figuier=61300, linge=31000, puits=18700, figuier_barbarie=15500,
              patere=32000, descente_lit=9000, robes_armoire=22500, drap_lit=11500, matelas=10500, oreillers=11000, armoire=25500, couverture_lit=14000, commode=16500, drap_glace=10300, lit_fer=15000, sommier=11700, chaise_chambre=14500, plafonnier_chambre=12500,
              olivier=38500, treille=29500, mur_ruelle=17500, muret_rue_est=15500, muret_rue_ouest=14500, rue_sol=15000, cailloux_rue=8000, chaises_veillee=14000, poteau_rue=12000, mur_jardin=8500, mur_talus=8500,
              facade_mur_rue=12000, banc_pierre=8000, facade_mur_ouest=9000, facade_pignon=7500)


def etirement(o):
    """Per triangle: area, and metres of texture per metre of prop (geometric mean)."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); t, l = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("loops", l); p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", p); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv)
    p = p.reshape(-1, 3)[t.reshape(-1, 3)].astype(float); w = uv.reshape(-1, 2)[l.reshape(-1, 3)].astype(float); a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2; e, f = w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]; return p.mean(1), a, np.sqrt(np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2 / np.maximum(a, 1e-14))


def amincir(o, garde):
    """Thins a prop to that share of its triangles, then gives it back the shading it had. The seams of the texture and the borders between materials do not move."""
    from scipy.spatial import cKDTree
    src = o.copy(); src.data = o.data.copy(); bpy.context.scene.collection.objects.link(src); me = o.data; nl = len(me.loops); v = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", v); uv = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); k = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", k); m_ = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", m_)
    q = np.concatenate([uv, np.repeat(m_, k)[:, None].astype(np.float32)], 1); hi, lo = np.full((len(me.vertices), 3), -1e9, np.float32), np.full((len(me.vertices), 3), 1e9, np.float32); np.maximum.at(hi, v, q); np.minimum.at(lo, v, q); libre = np.nonzero((hi - lo).max(1) < 2e-4)[0]
    if len(libre) < .45 * len(hi):                                             # all edges and flats: nothing to gain, much to spoil
        bpy.data.objects.remove(src); return o
    g = o.vertex_groups.new(name="libre"); g.add(libre.tolist(), 1.0, "REPLACE")
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = garde; m.use_collapse_triangulate = True; m.vertex_group = "libre"; m.vertex_group_factor = 1000; apply(o); o.vertex_groups.clear(); o.data.validate(clean_customdata=False)
    m = o.modifiers.new("n", "DATA_TRANSFER"); m.object = src; m.use_loop_data = True; m.data_types_loops = {"CUSTOM_NORMAL"}; m.loop_mapping = "NEAREST_POLYNOR"; apply(o)
    c0, a0, e0 = etirement(src); c1, a, e1 = etirement(o); T_ = cKDTree(c0); r = e1 / np.maximum(e0[T_.query(c1)[1]], 1e-9); r0 = e0 / np.maximum(e0[T_.query(c0, k=2)[1][:, 1]], 1e-9); print("   aminci %-26s %6d -> %6d tri, points libres %3.0f %%, texture deformee sur %.2f %% de la surface (d'un triangle a l'autre avant : %.2f %%)" % (o.name, len(e0), len(e1), 100 * len(libre) / len(hi), 100 * a[(r < .6) | (r > 1.7)].sum() / a.sum(), 100 * a0[(r0 < .6) | (r0 > 1.7)].sum() / a0.sum()), flush=True); bpy.data.objects.remove(src)
    me = o.data; n = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3); f = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", f); k = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", k); f = np.repeat(f.reshape(-1, 3), k, 0); faux = (n * f).sum(1) < .25; n[faux] = f[faux]      # never the shading of the other side of a thin sheet
    me.normals_split_custom_set(n.astype(float).tolist()); return o


ENDROIT_TEL_QUEL = ("mort_2", "mort_3", "scourtins_pressoir", "puits", "toit_tuiles", "moulin_tuiles")    # open sheets already right, that the look from the camera would get wrong: the shaft is under the ground, one tile hides the next


def orienter(nom, o, cam, cible=None, n=2600):
    """Every shell with its faces outwards, since the game shows one side only. Closed shell: by its volume. Open sheet: towards the place it is looked at from; what is hidden from there, from the two sides."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    me = o.data; me.calc_loop_triangles(); nt, np_ = len(me.loop_triangles), len(me.polygons); t, tp = np.empty(nt * 3, np.int32), np.empty(nt, np.int32); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("polygon_index", tp); t = t.reshape(-1, 3); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float); lisible = [not m or m.name.split(".")[0].lstrip("_") not in DECOUPES + EAUX for m in o.data.materials] or [True]
    u = np.unique(np.round(co, 5), axis=0, return_inverse=True)[1].ravel(); w = u[t]; ok = (w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 2] != w[:, 0]); e = np.sort(np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]), 1); f = np.tile(np.arange(nt), 3); bon = np.tile(ok, 3); cle = e[:, 0].astype(np.int64) * (u.max() + 1) + e[:, 1]; k, inv, nb = np.unique(cle[bon], return_inverse=True, return_counts=True); ordre = np.argsort(inv, kind="stable"); ff = f[bon][ordre]; ii = inv[ordre]; m = ii[1:] == ii[:-1]
    p1 = np.full(np_, -1); p1[tp] = np.arange(nt); C = connected_components(coo_matrix((np.ones(len(ff[1:][m]) + nt, bool), (np.concatenate([ff[1:][m], np.arange(nt)]), np.concatenate([ff[:-1][m], p1[tp]]))), shape=(nt, nt)), False)[1]; nc = C.max() + 1                 # triangles of one polygon stay together
    ouvert = np.zeros(nc, bool); ouvert[C[f[bon][nb[inv] != 2]]] = True; a, b, c = (co[t[:, i]] for i in range(3)); mil = np.zeros((nc, 3)); np.add.at(mil, C, (a + b + c) / 3); mil /= np.bincount(C, minlength=nc)[:, None]; q = mil[C]; vol = np.zeros(nc); np.add.at(vol, C, np.einsum("ij,ij->i", a - q, np.cross(b - q, c - q)) / 6); tourne = ~ouvert & (vol < -1e-12); vus, dos = np.zeros(nc), np.zeros(nc)
    g = f[bon][nb[inv] == 1]; ev = e[bon][nb[inv] == 1]; lg = np.zeros(nc); aire = np.zeros(nc); np.add.at(aire, C, np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2); double = np.zeros(nc)
    if len(ev):                                                                # twigs and wires left open at the ends: tubes, so by their volume too
        pu = np.zeros((u.max() + 1, 3)); pu[u] = co; np.add.at(lg, C[g], np.linalg.norm(pu[ev[:, 0]] - pu[ev[:, 1]], axis=1)); L_ = connected_components(coo_matrix((np.ones(len(ev), bool), (ev[:, 0], ev[:, 1])), shape=(len(pu), len(pu))), False)[1]; bd = np.unique(np.stack([C[g], L_[ev[:, 0]]], 1), axis=0); nl = np.bincount(bd[:, 0], minlength=nc); q_ = lg ** 2 / np.maximum(aire, 1e-12); tuyau = ouvert & ((nl == 1) & (q_ < .3) | (nl == 2) & (q_ < 4) & (lg < .6)); ouvert &= ~tuyau; tourne |= tuyau & (vol < -1e-12)
    ju = np.unique(np.sort(w, 1), axis=0, return_inverse=True, return_counts=True); np.add.at(double, C, ju[2][ju[1].ravel()] > 1); ouvert &= double < .5 * np.bincount(C, minlength=nc)      # sheets already doubled back to back: nothing to choose
    if ouvert.any() and cam is not None and nom not in ENDROIT_TEL_QUEL:
        from mathutils.bvhtree import BVHTree
        mi = np.array([lisible[min(i, len(lisible) - 1)] for i in range(max(1, len(lisible)))]); pm = np.empty(np_, np.int32); me.polygons.foreach_get("material_index", pm); T = BVHTree.FromPolygons([Vector(v) for v in co], t.tolist()); rg = np.random.default_rng(3); cand = np.nonzero(ouvert[C])[0]; M_ = (a + b + c) / 3; n = max(n, 5 * int(ouvert.sum())); c0 = Vector(cam); b0 = Vector(cible or M_.mean(0)); fait = ~ouvert
        for tour_ in (0, 1.1, -1.1):
            e = c0 - b0; O = b0 + Vector((e.x * math.cos(tour_) - e.y * math.sin(tour_), e.x * math.sin(tour_) + e.y * math.cos(tour_), e.z)); cand = np.nonzero(~fait[C])[0]; vus[:], dos[:] = 0, 0
            if not len(cand):
                break
            for i in rg.choice(cand, min(n, len(cand)), replace=False):
                d = Vector(M_[i]) - O; l = d.length; d /= max(l, 1e-9); s = O.copy()
                for _ in range(8):
                    h = T.ray_cast(s, d)
                    if h[0] is None:
                        break
                    if not mi[min(pm[tp[h[2]]], len(mi) - 1)]:
                        s = h[0] + d * 1e-4; continue
                    g = C[h[2]]; x = float(np.dot(np.cross(b[h[2]] - a[h[2]], c[h[2]] - a[h[2]]), d)); vus[g] += 1; dos[g] += x > 0; break
            tourne |= ~fait & (dos > .6 * vus) & (dos >= 1); fait |= vus >= 1
    if not tourne.any():
        return o
    P_ = np.unique(tp[tourne[C]]); ln = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", ln); ln = ln.reshape(-1, 3); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); garde = {}
    for i in P_:
        p = me.polygons[i]; garde[int(i)] = {int(lv[l]): -ln[l] for l in p.loop_indices}; p.flip()
    me.update(); me.loops.foreach_get("vertex_index", lv)
    for i, g in garde.items():
        for l in me.polygons[i].loop_indices:
            ln[l] = g[int(lv[l])]
    me.normals_split_custom_set(ln.astype(float).tolist()); par = {}
    for i in P_:
        k = me.materials[me.polygons[i].material_index].name; par[k] = par.get(k, 0) + 1
    print("   remis a l'endroit %-22s %d coques fermees, %d ouvertes : %s" % (o.name, int((tourne & ~ouvert).sum()), int((tourne & ouvert).sum()), par), flush=True); return o


def tenir_budget(nom, O):
    """O: joined pieces of one prop. Leaves and other cut-out cards are left alone."""
    if nom in BUDGET:
        n = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in O]; k = [i for i, o in enumerate(O) if n[i] > 600 and not any(m and m.name.split(".")[0] in DECOUPES for m in o.data.materials)]; gros = sum(n[i] for i in k); g = (BUDGET[nom] - (sum(n) - gros)) / max(gros, 1)
        if g < 1:
            [amincir(O[i], max(g, .3)) for i in k]


def fabriquer(nom, img, res, spp, dessus=None):
    q = ATELIER[nom]; preparer(); room(q["lieu"]); random.seed(nom); R.seed(nom); np.random.seed(abs(hash_(nom)) % 2 ** 31); t0 = time.time()
    P = q["f"](); P = P if isinstance(P[0], Piece) else [Piece(nom, P)]; faits, bon, tot = [], True, 0
    d = dossier(q["lieu"]); os.makedirs(d, exist_ok=True); fiche_ = {}
    for p in P:
        for o in p.objs:
            if not o.get("uv") and not o.data.uv_layers:
                boxuv(o)
        p.objs = [join(p.objs, p.nom)]
    tenir_budget(nom, [p.objs[0] for p in P])
    for p in P:
        orienter(nom, p.objs[0], q["cam"], q["cible"])
    for p in P:
        o = p.objs[0]
        for i, m in enumerate(o.data.materials):
            if m and m.name in VRAIES:
                o.data.materials[i] = material(VRAIES[m.name])
        oc.OBJETS[p.nom] = dict(lo=q["lo"], hi=q["hi"]); i = controle(p.nom, o); bon &= i["ok"]; tot += i["tris"]; faits.append((p, o))
        if p.genre == "libre" and p.origine is None:
            c = np.array([v.co for v in o.data.vertices]); p.origine = tuple(float(x) for x in np.round((c.min(0) + c.max(0)) / 2, 4))
    x = croisements(faits)
    if x:
        bon = False; print("   PROBLEME : " + " ; ".join(x[:6]), flush=True)
    for p, o in faits:
        O = Vector(p.origine or (0, 0, 0)); place = Tr(O) @ (mathutils.Euler([math.radians(a) for a in p.rot]).to_matrix().to_4x4() if p.rot else Matrix.Identity(4)); o.data.transform(place.inverted()); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(d, "tmp_%d.glb" % os.getpid()), use_selection=True, export_image_format="NONE", export_yup=True, export_animations=False, export_apply=False, export_vertex_color="NONE", export_extras=False); os.replace(os.path.join(d, "tmp_%d.glb" % os.getpid()), os.path.join(d, p.nom + ".glb"))       # never a half-written file: other props may be reading it
        o.data.transform(place); fiche_[p.nom] = dict(objet=nom, genre=p.genre, origine=[round(float(v), 4) for v in O], **(dict(rotation=[round(a, 3) for a in p.rot]) if p.rot else {}), axe=list(p.axe) if p.axe else None, course=p.course, unite=("degres" if p.tourne else "metres") if p.genre == "ouvrant" else None, masse=p.masse, son=p.son, note=p.note, montre=p.montre)
    import fcntl
    with open(os.path.join(ROOT, "build", "pieces.lock") if os.path.isdir(os.path.join(ROOT, "build")) else os.path.join(d, ".lock"), "w") as v:      # several props may be built at once
        fcntl.flock(v, fcntl.LOCK_EX); J = carnet(q["lieu"]); J = {k: v_ for k, v_ in J.items() if v_["objet"] != nom}; J.update(fiche_)
        with open(os.path.join(d, "pieces.json.tmp"), "w", encoding="utf-8") as f:
            json.dump(dict(sorted(J.items())), f, ensure_ascii=False, indent=1)
        os.replace(os.path.join(d, "pieces.json.tmp"), os.path.join(d, "pieces.json"))
    print("%s : %d pieces, %d triangles, %.0f s" % (nom, len(P), tot, time.time() - t0), flush=True)
    if img:
        os.makedirs(IMG, exist_ok=True)
        for p, o in faits:
            o.data.transform(p.pose(p.montre))
        image(nom, [o for _, o in faits], res, spp)
    return dict(tris=tot, ok=bon)


def hash_(s):
    h = 7
    for c in s:
        h = (h * 31 + ord(c)) & 0x7FFFFFFF
    return h


def charger(l, pieces, montre=False):
    """Delivered files, put back in the house."""
    J, out = carnet(l), []
    for n in pieces:
        a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(dossier(l), n + ".glb")); f = J.get(n) or dict(genre="fixe", origine=(0, 0, 0), axe=None, course=None, unite=None)      # the corridor has no notebook: all in house space
        p = Piece(n, [], f["genre"], tuple(f["origine"]), f["axe"], f["course"], f["unite"] == "degres")
        for o in [x for x in bpy.data.objects if x not in a and x.type == "MESH"]:
            bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            o.data.transform((p.pose(f["montre"] if montre is True else montre) if montre else Matrix.Identity(4)) @ Tr(f["origine"]) @ (mathutils.Euler([math.radians(a) for a in f["rotation"]]).to_matrix().to_4x4() if f.get("rotation") else Matrix.Identity(4)))
            for i, m in enumerate(o.data.materials):
                if m and not m.name.startswith("_"):
                    k = m.name.split(".")[0]; m.name = "_" + k
                else:
                    k = m.name[1:].split(".")[0]
                o.data.materials[i] = material(k)
                if k in LUMINEUX:                                              # seen, reflected, but no shadow and no light on the rest
                    o.visible_shadow = o.visible_diffuse = False
            out.append(o)
    return out


def image(nom, objs, res, spp, vue=None):
    """Picture of a prop where it stands, in its room, one warm lamp like a torch held to the side."""
    q = dict(ATELIER[nom], **(vue or {})); sc = bpy.context.scene; room("decor"); random.seed(1)
    if q["haut"]:
        res = res[::-1]
    if q["lieu"] in DECOR:
        DECOR[q["lieu"]](nom, q)
    if q["fond"]:
        charger(q["lieu"], q["fond"], True)
    c, cam = Vector(q["cible"]), Vector(q["cam"]); d = c - cam; L = d.length; d.normalize(); s = d.cross(Vector((0, 0, 1))).normalized()

    def aire(loc, e, col, size):
        l = bpy.data.lights.new("l", "AREA"); l.energy, l.color, l.size = e, col, size; b = bpy.data.objects.new("l", l); b.location = loc
        b.rotation_euler = (c - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(b); b.visible_camera = False
    lune = q["lampe"] == "lune"; key = Vector(q["lampe"]) if q["lampe"] and not lune else cam - s * L * .55 + Vector((0, 0, L * .55)); k = (key - c).length
    if lune:                                           # far things: moonlight, as bright as a photograph would make it
        l = bpy.data.lights.new("lune", "SUN"); l.energy, l.color, l.angle = 3.2, (.72, .82, 1), math.radians(.6); o = bpy.data.objects.new("lune", l); o.rotation_euler = Vector((-.62, .52, -.58)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    else:
        aire(key, 17 * k * k, (1, .80, .58), .16 * k); aire(cam + s * L * .5 + Vector((0, 0, .1)), 2.6 * L * L, (.62, .76, 1), .5 * L)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.10, .12, .16, 1); b.inputs[1].default_value = .35
    cd = bpy.data.cameras.new("c"); cd.clip_start = .005; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.camera = co
    p = np.concatenate([np.array([v.co for v in o.data.vertices])[::7] for o in objs]); r = np.array(co.rotation_euler.to_matrix().inverted()) @ (p - np.array(cam)).T
    cd.sensor_fit = "HORIZONTAL"; cd.angle = math.radians(q["angle"]) if q.get("angle") else 2 * math.atan(max(np.abs(r[0] / r[2]).max(), np.abs(r[1] / r[2]).max() * res[0] / res[1]) * 1.12)
    rendre(nom, res, spp, q["expo"])


def rendre(nom, res, spp, expo=.3):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.transmission_bounces = 14, 4, 4, 14; sc.cycles.transparent_max_bounces = 32; sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = expo
    if os.environ.get("FILS"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["FILS"])
    sc.render.filepath = os.path.join(os.environ.get("SORTIE", IMG), nom + ".png"); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)


def revoir(nom, res, spp, vue, ouvert=True):
    """Reads the delivered files of a prop back and looks at them closely."""
    l = ATELIER[nom]["lieu"]; preparer(); J = carnet(l); image(nom, charger(l, [k for k, v in J.items() if v["objet"] == nom], ouvert), res, spp, vue)


def principal(objets_=None):
    arg = [a for a in sys.argv[1:] if a.startswith("--")]; noms = [a for a in sys.argv[1:] if not a.startswith("--")] or list(objets_ or ATELIER)
    opt = dict(a[2:].split("=") for a in arg if "=" in a); res = tuple(int(x) for x in opt.get("res", "1000x750").split("x")); v3 = lambda k: tuple(float(x) for x in opt[k].split(","))
    if "cam" in opt:                                   # --cam=x,y,z --cible=x,y,z --angle=20 : close look at the delivered files
        vue = dict(cam=v3("cam"), cible=v3("cible"), angle=float(opt.get("angle", 25)), haut=False)
        if "lampe" in opt:
            vue["lampe"] = v3("lampe")
        revoir(noms[0], res, int(opt.get("spp", 24)), vue, "--ferme" not in arg); return
    b = {n: fabriquer(n, "--image" in arg, res, int(opt.get("spp", 24))) for n in noms}
    print("total", sum(x["tris"] for x in b.values()), "tri ;", "tout est conforme" if all(x["ok"] for x in b.values()) else "A CORRIGER : " + " ".join(n for n, x in b.items() if not x["ok"]))
