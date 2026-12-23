"""Joinery and small fittings shared by the furniture of the house. Local frame of a piece of furniture: X to the right, Y away from the viewer, Z up."""
from atelier import *

WOOD.update({"teck", "noyer_verni", "bois_blanc", "noyer_use"})
NU = {"noyer_verni": "noyer_use"}
AXE_Y = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # local Z of a fitting -> -Y (towards the viewer), its Y -> up


def rrect(w, h, r, n=6, exp=None):
    """Closed outline of a rounded rectangle, counter-clockwise, always 4 (n + 1) points."""
    r = max(min(r, w / 2 - 1e-5, h / 2 - 1e-5), 1e-5); P = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = (k + i / n) * PI / 2; P.append((sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)))
    return P


def loft(anneaux, mat, bouts=(False, False), deg=40, tour_v=True, name="loft"):
    """Skin through closed rings of 3D points, all with the same count. UV: V along the ring (the grain of a bent veneer) or across it."""
    A = np.asarray(anneaux, float); k, m = A.shape[:2]; A = np.concatenate([A, A[:, :1]], 1); s = SIZE.get(mat, 1.0)
    lt = np.concatenate([np.zeros((k, 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), 1)], 1); i0 = int(np.argmax(lt[:, -1])); la = np.concatenate([[0], np.cumsum(np.median(np.linalg.norm(np.diff(A, axis=0), axis=2), 1))])
    o0 = random.random(); uv = [((la[i] / s + o0, lt[i0, j] / s) if tour_v else (lt[i0, j] / s + o0, la[i] / s)) for i in range(k) for j in range(m + 1)]
    F_ = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(k - 1) for j in range(m)]
    o = make(name, A.reshape(-1, 3), F_, mat, True, uv); P = [o]
    for i, b in ((0, bouts[0]), (k - 1, bouts[1])):
        if b:
            q = make(name, A[i, :-1], [tuple(range(m))[::1 if i else -1]], mat); boxuv(q); P.append(q)
    if len(P) > 1:
        o = join(P, name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free(); o["uv"] = 1
    c = A.reshape(-1, 3).mean(0); v = sum((Vector(p.center) - Vector(c)).dot(p.normal) * p.area for p in o.data.polygons)
    if v < 0:
        o.data.flip_normals()
    return lisser(o, deg)


def moulure(w, h, r, profil, mat, bouts=(True, True), deg=35, n=6):
    """Board or pad whose edge follows profil [(inset, z)], from the lower face to the upper one."""
    return loft([[(x, y, z) for x, y in rrect(w - 2 * d, h - 2 * d, r - d, n)] for d, z in profil], mat, bouts, deg)


def planche(w, d, h, loc, mat, bev=.0015, wob=.0006, rot=(0, 0, 0)):
    """A sawn board: soft edges, never quite true."""
    cache = mat == "bois_blanc"                                                # raw boards inside the furniture: straight and cheap
    o = box((w, d, h), (0, 0, 0), mat, bev=bev, seg=1 if cache else 2, wob=wob if max(w, d, h) > .15 and not cache else 0); return place(o, loc, rot)


def panneau(w, h, ep, mat, champ=.028, r=.0):
    """Fielded panel lying in XY, face up: flat border, slope, raised field."""
    return moulure(w, h, .001, [(0, -ep), (0, 0), (.006, 0), (.006 + champ, ep * .55), (.0085 + champ, ep * .55), (.0095 + champ, ep * .85), (.012 + champ, ep * .85)], mat, n=1, deg=12)


def porte_meuble(w, h, mat="noyer_verni", mont=.052, ep=.020):
    """Frame and panel door. Lies in XY, centred, face towards +Z, back at z = 0."""
    o = [box((mont, h, ep), (s * (w - mont) / 2, 0, ep / 2), mat, bev=.0016, wob=.0003) for s in (-1, 1)] + [box((w - 2 * mont + .0004, mont, ep), (0, s * (h - mont) / 2, ep / 2 - .0002), mat, bev=.0010, wob=.0003) for s in (-1, 1)]
    iw, ih = w - 2 * mont, h - 2 * mont
    p = arrondi([(.0006, ep - .0004), (-.0020, ep + .0030), (-.0070, ep + .0030), (-.0090, ep - .0015), (-.0120, ep - .0020), (-.0150, ep - .0075), (-.0150, ep - .013)], [0, .0012, .002, .0015, .001, .003, 0], 2)
    c = cadre(iw, ih, [(a, z) for a, z in p][::-1], mat); o += c
    q = panneau(iw - .024, ih - .024, .010, mat); q.data.transform(Tr(0, 0, ep - .013)); o.append(q)
    return o


def rosette_laiton(r, mat="laiton", n=0):
    """Pressed backplate under a knob."""
    o = tour(arrondi([(r, 0), (r, .0010), (r * .86, .0022), (r * .70, .0012), (r * .52, .0016), (0, .0016)], .0005, 1), mat, 36)
    if n:
        for v in o.data.vertices:
            a, q = math.atan2(v.co.y, v.co.x), math.hypot(v.co.x, v.co.y)
            if q > r * .72:
                k = 1 + .07 * abs(math.cos(a * n / 2)); v.co.x, v.co.y = v.co.x * k, v.co.y * k
    return o


def bouton(r=.0125, h=.026, mat="laiton"):
    """Turned furniture knob on its rosette, axis +Z, base at 0."""
    return [rosette_laiton(r * 1.18, mat, 12), tour(arrondi([(r * .46, .0010), (r * .34, h * .22), (r * .36, h * .40), (r * .62, h * .50), (r, h * .72), (r * .94, h * .90), (r * .55, h * .985), (0, h)], [0, .002, .002, .002, .004, .003, .004, 0], 2), mat, 24)]


def entree_cle(h=.042, mat="laiton"):
    """Keyhole plate: cut brass, bevelled hole, two pins. Lies in XY, face +Z."""
    w = h * .52; P = []
    for i in range(40):
        a = 2 * PI * i / 40; k = 1 + .07 * math.cos(4 * a) + .05 * math.cos(8 * a); P.append((w / 2 * k * math.cos(a), h / 2 * (1 + .06 * math.cos(4 * a)) * math.sin(a)))
    t = [(.0030 * math.cos(a), .0035 + .0030 * math.sin(a)) for a in np.linspace(-.9, PI + .9, 16)] + [(-.0024, -.0085), (.0024, -.0085)]
    o = [plaque([P, t], .0014, .0004, mat), box((.007, .015, .0004), (0, -.0015, -.0006), "noir", bev=0)]
    for s in (-1, 1):
        o += vis((0, s * h * .40, .0006), (0, 0, 1), .0016, mat)[:1]
    return poser(o, (0, 0, .0009))


def charniere_fiche(h=.052, r=.0042, mat="laiton"):
    """Ball-tipped loose-pin hinge along Z: returns (parts fixed to the carcass, parts fixed to the door)."""
    fixe = [tour(arrondi([(0, -h / 2 - .0075), (r * .7, -h / 2 - .0060), (r * .8, -h / 2 - .0035), (r * .5, -h / 2 - .0012), (r, -h / 2), (r, -h / 6 - .0002), (0, -h / 6 - .0002)], [0, .002, .002, .0008, .0004, .0004, 0], 1), mat, 10), tour(arrondi([(0, h / 6 + .0002), (r, h / 6 + .0002), (r, h / 2), (r * .5, h / 2 + .0012), (r * .8, h / 2 + .0035), (r * .7, h / 2 + .0060), (0, h / 2 + .0075)], [0, .0004, .0004, .0008, .002, .002, 0], 1), mat, 10)]
    return fixe, [tour(arrondi([(0, -h / 6 + .0002), (r, -h / 6 + .0002), (r, h / 6 - .0002), (0, h / 6 - .0002)], .0004, 1), mat, 10)]


def pied_droit(w, h, mat, bas=.72):
    """Short square foot, tapered."""
    o = box((w, w, h), (0, 0, h / 2), mat, bev=.002)
    for v in o.data.vertices:
        k = bas + (1 - bas) * v.co.z / h; v.co.x *= k; v.co.y *= k
    return o


def user(objs, seuil=.12, f=22):
    """Finish worn through along the edges: patches of the bevels show the bare wood."""
    for o in objs:
        m = NU.get(o["mat"])
        if not m or o.name.startswith(("cadre", "losange")) or len(o.data.materials) > 1:
            continue
        me = o.data; q = [p for p in me.polygons if p.area < 6e-4 and max(abs(c) for c in p.normal) < .985 and noise.noise(p.center * f + Vector((7.1, 3.3, 1.7))) + .5 * noise.noise(p.center * f * 3.1) > seuil]
        if q:
            me.materials.append(material(m))
            for p in q:
                p.material_index = 1


# ------------------------------------------------------------------ upholstery
def gonfler(V, F_, uv, mat, vise, axe=2, pression=9.0, images=40, lisse=2, tris=6000, raide=14, pli=.12, name="coussin", bord=None, volume=None):
    """Sews a closed cover, then fills it: cloth under pressure, stopped when the thickness reaches `vise`. Returns (object, path of the seam)."""
    o = make(name, V, F_, mat, True); lay = o.data.uv_layers.new(name="UVMap"); k = 0
    for p in o.data.polygons:
        for li, c in zip(p.loop_indices, uv[p.index]):
            lay.data[li].uv = c
    o["uv"] = 1; sc = bpy.context.scene; g = sc.use_gravity; sc.use_gravity = False
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness, s.air_damping = 6, .3, raide, raide * .7, raide * .25, pli, 3
    s.tension_damping = s.compression_damping = s.shear_damping = 6; s.bending_damping = .6; s.use_pressure = True; s.uniform_pressure_force = pression
    if volume:
        s.use_pressure_volume, s.target_volume = True, volume
    c.collision_settings.use_collision = False; c.collision_settings.use_self_collision = False; c.point_cache.frame_end = images
    for f in range(1, images + 1):
        sc.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; q = np.empty(len(e.vertices) * 3, F); e.vertices.foreach_get("co", q); q = q.reshape(-1, 3)
        if not volume and np.ptp(q[:, axe]) >= vise:
            break
    apply(o); sc.frame_set(1); sc.use_gravity = g; couture = [Vector(q[i]) for i in bord] if bord else None
    m = o.modifiers.new("l", "SMOOTH"); m.factor, m.iterations = .4, lisse; m = o.modifiers.new("s", "SUBSURF"); m.levels = 1; apply(o); print("   gonfle en %d images, epaisseur %.3f" % (f, np.ptp(q[:, axe])), flush=True)
    return o, couture


def alleger(o, tris):
    """Thins a soft shape without losing its shading."""
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; m.use_symmetry = False; apply(o)
    return lisser(o, 80)


def housse_plate(w, h, nu, nv, s):
    """Two panels sewn all round, lying in XY. Returns vertices, faces, UV per corner, seam loop."""
    V, idx, F_, uv = [], {}, [], []
    def vid(i, j, c):
        b = i in (0, nu) or j in (0, nv); k = (i, j, 0 if b else c)
        if k not in idx:
            a, e = i / nu * 2 - 1, j / nv * 2 - 1; idx[k] = len(V); V.append((a * w / 2 * (1 + .050 * (1 - e * e)), e * h / 2 * (1 + .060 * (1 - a * a)), 0 if b else c * .008 * (1 - a ** 4) * (1 - e ** 4)))
        return idx[k]
    for c in (1, -1):
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][::c]; F_.append([vid(a, b, c) for a, b in q]); uv.append([((a / nu - .5) * w / s + (.5 if c > 0 else .31), (b / nv - .5) * h / s + (.5 if c > 0 else .77)) for a, b in q])
    tour_ = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    return V, F_, uv, [vid(i, j, 1) for i, j in tour_]


def passepoil(P, r, mat="cordon", pas=2, seg=6):
    """Cord sewn along a closed seam."""
    P = P[::pas]; P = [(P[i - 1] + P[i] * 2 + P[(i + 1) % len(P)]) / 4 for i in range(len(P))]; P = P + [P[0]]; l = sum((b - a).length for a, b in zip(P, P[1:])); o = tube(P, r, mat, seg, cap=False)
    s = SIZE.get(mat, 1.0); k = max(1, round(l / s)) * s / l
    for d in o.data.uv_layers[0].data:
        d.uv.y *= k
    return o


def coussin(w, h, ep, mat, graine, tris=5200, corde="cordon"):
    """Square stuffed cushion, corded seam. Lies in XY, height along Y."""
    n = .0135; nu, nv = round(w / n), round(h / n); V, F_, uv, b = housse_plate(w, h, nu, nv, SIZE.get(mat, 1.0)); rnd = random.Random(graine); a, c = rnd.random(), rnd.random()
    uv = [[(x + a, y + c) for x, y in q] for q in uv]; V = [(x, y, z + .004 * noise.noise(Vector((x * 9 + graine, y * 9, 0)))) for x, y, z in V]
    o, P = gonfler(V, F_, uv, mat, ep, tris=tris, bord=b, volume=w * h * ep * .39, pression=6, images=34, raide=11, pli=.03, lisse=1); return alleger(o, tris), passepoil(P, .0050, corde)


def reposer(objs, f):
    """Pushes every vertex through f(Vector) -> Vector and refreshes."""
    for o in objs:
        for v in o.data.vertices:
            v.co = f(v.co)
        o.data.update()
    return objs


def deposer(objs, sol, marge=.0008):
    """Lowers loose things onto `sol` (list of objects) until they touch."""
    A = [arbre(q) for q in sol]; g = 1e9
    for o in objs:
        for v in o.data.vertices:
            for a in A:
                h = a.ray_cast(v.co + Vector((0, 0, .25)), Vector((0, 0, -1)))
                if h[0]:
                    g = min(g, v.co.z - h[0].z)
    for o in objs:
        o.data.transform(Tr(0, 0, marge - g))
    return objs
