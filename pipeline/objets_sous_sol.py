"""The basement under the old house, for Unreal: the hollow cut into floors, walls and ceilings, then what is in it. One .glb per part, one picture per prop.

usage: objets_sous_sol.py [name ...] [--image] [--res=1000x750] [--spp=24]
       objets_sous_sol.py name --cam=x,y,z --cible=x,y,z --angle=60       look at the delivered files
Needs build/caverne.npz (python pipeline/caverne.py).
"""
import textures_sous_sol                                                       # registers the scales of its materials
from rustique import *
import atelier, caverne, objets_axxam as ax                                     # pots, lamps and sacks shared with the old house
from ossements import *
from ossements import _relief
from caverne import vide, fil, ESCALIER, GALERIE, DESCENTE, B, D, E, SILOS, PILIERS
from champ import noise as br, ss
from textures_maison import TAILLE_M

SIZE.update(TAILLE_M); atelier.SIZE.update(TAILLE_M)
atelier.DECOUPES = atelier.DECOUPES + ("mains_roche",)
atelier.ATELIER.clear(); lieu("sous_sol")
ZONES = ("escalier", "silos", "galerie", "ossuaire", "descente", "garde_manger")
GROTTE = os.path.join(ROOT, "build/grotte.npz")
_G = None


def grotte():
    """Whole hollow, thinned once, with its zone, its kind (0 floor, 1 wall, 2 ceiling) and the shading of the field."""
    global _G
    if _G is None:
        if not os.path.exists(GROTTE) or os.path.getmtime(GROTTE) < os.path.getmtime(caverne.CACHE):
            decouper()
        d = np.load(GROTTE); _G = {k: d[k] for k in d.files}
    return _G


def decouper(cible=150000):
    d = np.load(caverne.CACHE); caverne._L = [tuple(q) for q in d["lampes"]]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; V0, T0 = d["v"], d["t"]; _, lab = connected_components(coo_matrix((np.ones(len(T0) * 2), (np.r_[T0[:, 0], T0[:, 1]], np.r_[T0[:, 1], T0[:, 2]])), (len(V0), len(V0))), directed=False); T0 = T0[lab[T0[:, 0]] == np.bincount(lab[T0[:, 0]]).argmax()]
    me = bpy.data.meshes.new("g"); me.from_pydata(V0.astype(float).tolist(), [], T0.tolist()); o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / len(d["t"]); apply(o); me = o.data; me.validate(); me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); e = .012; n = np.stack([vide(*(v + a).T)[0] - vide(*(v - a).T)[0] for a in np.eye(3) * e], 1); n = -n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    c = v[t].mean(1); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); s = np.sign((fn * n[t].mean(1)).sum(1)); print("sens", (s > 0).mean()); t = t if (s > 0).mean() > .5 else t[:, ::-1]; fn = fn * (1 if (s > 0).mean() > .5 else -1); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; zone = vide(*c.T)[1]; nz = fn[:, 2]; ng = n[t].mean(1)[:, 2]
    genre = np.where(ng > .55, 0, np.where(ng < -.50, 2, 1)); esc = np.isin(zone, (0, 4)); genre[esc & (nz > -.2)] = np.where(sol_marche(c[esc & (nz > -.2)], zone[esc & (nz > -.2)]), 0, genre[esc & (nz > -.2)])
    m2 = (zone == 2) & (genre == 0); zf = fil(c[:, 0], c[:, 1], GALERIE)[3]; genre[m2 & (c[:, 2] > zf + .20)] = 1                                              # the beds are bare rock, not mud
    q = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); f = np.tile(np.arange(len(t)), 3); k = np.lexsort((q[:, 1], q[:, 0])); q, f = q[k], f[k]; p = np.nonzero((q[1:] == q[:-1]).all(1))[0]; a, b = f[p], f[p + 1]                                       # islands of one kind inside another take the kind around them
    for tab in (zone, genre):
        for _ in range(9):
            h = np.zeros((len(t), 6)); np.add.at(h, (a, tab[b]), 1); np.add.at(h, (b, tab[a]), 1); h[np.arange(len(t)), tab] += .9; tab[:] = h.argmax(1)
    for mini in (10, 40, 120):                                                  # crumbs of floor on a wall, of wall on a ceiling: melted into what surrounds them
        tab = zone * 3 + genre; m = tab[a] == tab[b]; _, lab = connected_components(coo_matrix((np.ones(m.sum()), (a[m], b[m])), (len(t), len(t))), directed=False); petit = np.bincount(lab)[lab] < mini
        for _ in range(20):
            h = np.zeros((len(t), 18)); ka, kb = ~petit[a], ~petit[b]; np.add.at(h, (b[ka], tab[a[ka]]), 1); np.add.at(h, (a[kb], tab[b[kb]]), 1); ok = petit & (h.sum(1) > 0)
            if not ok.any(): break
            tab[ok] = h[ok].argmax(1); petit[ok] = False
        zone, genre = tab // 3, tab % 3
    np.savez(GROTTE, v=v, t=t, n=n, zone=zone, genre=genre); bpy.data.objects.remove(o)


def sol_marche(c, zone):
    """Risers belong to the stairs, not to the walls."""
    out = np.zeros(len(c), bool)
    for k, P in ((0, ESCALIER), (4, DESCENTE)):
        m = zone == k; d, _, _, z, w, _ = fil(c[m, 0], c[m, 1], P, caverne.RISER if k == 0 else .22); out[m] = (c[m, 2] < z + .24) & (d < w * .93)
    return out


def adoucir(P):
    """The path without its corners: textures turn smoothly instead of fanning out."""
    P = np.asarray(P, float)
    for _ in range(4):
        P = np.concatenate([P[:1], np.stack([.75 * P[:-1] + .25 * P[1:], .25 * P[:-1] + .75 * P[1:]], 1).reshape(-1, P.shape[1]), P[-1:]])
    return P


DOUX = {0: adoucir(ESCALIER), 2: adoucir(GALERIE), 4: adoucir(DESCENTE)}


def derouler(p, zone, genre):
    """Texture coordinates in metres: along the passages, round the rooms, flat on floors and ceilings."""
    x, y, z = p.T
    if genre != 1:
        if zone in (0, 4) and genre == 0:                                       # treads and risers unrolled in one go
            d, c, s, *_ = fil(x, y, DOUX[zone]); return np.stack([d * c, s * .8 - z * .9], 1)
        return np.stack([x, y], 1)
    if zone in (0, 2, 4):
        d, c, s, zf, w, h = fil(x, y, DOUX[zone]); return np.stack([s * c + 1000 * 0, z + np.where(c > 0, 0, 1.3)], 1)
    q = {1: B, 3: D, 5: E}[zone]; r = np.mean(q["r"]); a = np.arctan2(y - q["c"][1], x - q["c"][0]); return np.stack([a * r, z], 1)


def sans_etirer(v, i, q, zone, genre, seuil=1.9):
    """Where the unrolling smears the rock (pillars, corners, ledges), another projection takes over, by whole patches. q in metres."""
    p = v[i].astype(np.float64); e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; a = np.linalg.norm(e1, axis=1); u = e1 / a[:, None]; w = np.cross(np.cross(e1, e2), u); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-12; x2, y2 = (e2 * u).sum(1), (e2 * w).sum(1)
    def etire(q):                                                               # worst metres of rock per metre of texture, either way
        d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; J1 = d1 / a[:, None]; J2 = (d2 - J1 * x2[:, None]) / (y2[:, None] + 1e-9); E_, F2, G_ = (J1 ** 2).sum(1), (J1 * J2).sum(1), (J2 ** 2).sum(1); r = np.sqrt((E_ - G_) ** 2 / 4 + F2 ** 2); return np.maximum(1 / np.sqrt(np.maximum((E_ + G_) / 2 - r, 1e-9)), np.sqrt((E_ + G_) / 2 + r))
    choix = [q, p[:, :, [0, 2]] + [3.1, .7], p[:, :, [1, 2]] + [1.7, 2.3], p[:, :, [0, 1]] + [.9, 5.1]]
    if zone == 1 and genre == 1:
        c = p.mean(1)
        for px, py, _ in PILIERS:
            g = np.arctan2(p[..., 1] - py, p[..., 0] - px); g += np.where(g.max(1, keepdims=True) - g > np.pi, 2 * np.pi, 0); k = np.stack([g * .40, p[..., 2]], 2); choix.append(np.where((np.hypot(c[:, 0] - px, c[:, 1] - py) < 1.0)[:, None, None], k, 0))
    S = np.stack([etire(k) for k in choix], 1); S[~np.isfinite(S)] = 99; S[:, 0] /= 1.45; S[:, 3] *= 1.15 if genre == 1 else 1; cout = np.minimum(S, 12); f = np.tile(np.arange(len(i)), 3); b = np.sort(np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]), 1); k = np.lexsort((b[:, 1], b[:, 0])); b, f = b[k], f[k]; m = np.nonzero((b[1:] == b[:-1]).all(1))[0]; A_, B_ = f[m], f[m + 1]; best = cout.argmin(1); best[S[:, 0] * 1.45 < seuil] = 0
    for _ in range(24):                                                         # neighbours agree, so that the seams are few
        h = np.zeros_like(cout); np.add.at(h, (A_, best[B_]), 1); np.add.at(h, (B_, best[A_]), 1); best = (cout - 1.1 * h).argmin(1)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for mini in (12, 40, 90):                                                    # small patches melt into the one around them
        m = best[A_] == best[B_]; _, lab = connected_components(coo_matrix((np.ones(m.sum()), (A_[m], B_[m])), (len(i), len(i))), directed=False); petit = np.bincount(lab)[lab] < mini
        for _ in range(12):
            h = np.zeros_like(cout); ka, kb = ~petit[A_], ~petit[B_]; np.add.at(h, (B_[ka], best[A_[ka]]), 1); np.add.at(h, (A_[kb], best[B_[kb]]), 1); ok = petit & (h.sum(1) > 0) 
            if not ok.any(): break
            best[ok] = (h - .02 * cout)[ok].argmax(1); petit[ok] = False
    return np.stack(choix)[best, np.arange(len(i))]


def coque(zone, genre, mat):
    g = grotte(); k = (g["zone"] == zone) & (g["genre"] == genre); t = g["t"][k]; u, i = np.unique(t, return_inverse=True); i = i.reshape(-1, 3); v = g["v"][u]; n = g["n"][u]; uv = derouler(v.astype(np.float64), zone, genre) / SIZE[mat]; q = uv[i].copy()
    if genre == 1:                                                              # closes the turn where the angle jumps, and keeps the two sides of a passage apart
        per = 2 * np.pi * np.mean({1: B, 3: D, 5: E}[zone]["r"]) / SIZE[mat] if zone in (1, 3, 5) else None
        if per:
            r = q[:, :, 0].max(1, keepdims=True); q[:, :, 0] += np.where(r - q[:, :, 0] > per / 2, per, 0)
        else:
            c = v[i].mean(1); cc = fil(c[:, 0].astype(float), c[:, 1].astype(float), DOUX[zone])[1]; w = v[i].reshape(-1, 3).astype(float); s = fil(w[:, 0], w[:, 1], DOUX[zone])[2].reshape(-1, 3); q = np.stack([s * cc[:, None], w[:, 2].reshape(-1, 3) + np.where(cc > 0, 0, 1.3)[:, None]], 2) / SIZE[mat]
    q = sans_etirer(v, i, q * SIZE[mat], zone, genre) / SIZE[mat]
    o = make("coque", v.astype(float), i.tolist(), mat, True); lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", q.astype(np.float32).ravel()); o["uv"] = 1; o.data.polygons.foreach_set("use_smooth", [True] * len(i)); fn = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; c = n[i].reshape(-1, 3).copy(); fn = np.repeat(fn, 3, 0); dur = (c * fn).sum(1) < .20; c[dur] = fn[dur]; o.data.normals_split_custom_set(c.tolist()); return o      # real edges stay sharp


NOTES = dict(escalier="marches de 24 cm, taillées raides ; le haut arrive au ras de la trappe", silos="trois bouches de silo dans le sol ; celui du milieu est crevé et donne sur le garde-manger", galerie="se franchit courbé ; cinq lits creusés dans les parois", ossuaire="salle ronde", descente="marches de 22 cm", garde_manger="roche naturelle ; creux de la mare et faille d'où vient le courant d'air")
VUES = dict(escalier=((-3.40, 19.35, -1.55), (-3.0, 21.6, -3.9), 80), silos=((-2.75, 21.95, -2.85), (-3.0, 25.5, -3.9), 88), galerie=((.5, 24.7, -3.45), (3.0, 25.9, -3.85), 84), ossuaire=((4.35, 32.3, -5.25), (2.7, 34.2, -5.6), 88), descente=((1.6, 33.6, -5.3), (-1.2, 32.4, -8.0), 78), garde_manger=((-2.3, 29.7, -8.5), (-2.3, 24.5, -8.9), 90))
LIM = dict(escalier=((-4.6, 16.4, -4.75), (-2.0, 22.6, -.60)), silos=((-6.4, 21.0, -7.2), (1.6, 27.6, -1.6)), galerie=((-.8, 23.4, -7.1), (7.0, 33.8, -2.6)), ossuaire=((.6, 31.2, -7.0), (5.9, 36.3, -3.6)), descente=((-3.5, 28.0, -10.6), (2.6, 34.6, -4.5)), garde_manger=((-7.1, 21.0, -10.95), (5.2, 31.8, -5.5)))


def zone_(i):
    nom = ZONES[i]; cam, cible, angle = VUES[nom]; roche = "roche_caverne" if i == 5 else "roche_taillee"
    def f():
        return [Piece("%s_%s" % (nom, g), [coque(i, k, m)], son="pierre" if k else "terre", note=NOTES[nom] if not k else "") for k, (g, m) in enumerate((("sol", "sol_caverne" if i not in (0, 4) else roche), ("parois", roche), ("plafond", roche)))]
    f.__name__ = nom + "_coque"; objet(*LIM[nom], cam, cible, tuple(np.array(cam) * .82 + np.array(cible) * .18 + (.12, 0, .25)), angle=angle, expo=-.55)(f)


for i_ in range(6):
    zone_(i_)


@decor
def autour(nom, q):
    """The rock round the prop."""
    J = carnet("sous_sol")
    for z in ZONES:
        if nom != z + "_coque":
            charger("sous_sol", [k for k in J if J[k]["objet"] == z + "_coque"])


# ------------------------------------------------------------------ touching the rock
_A = None
def _arbre():
    global _A
    if _A is None:
        g = grotte(); _A = BVHTree.FromPolygons(g["v"].tolist(), g["t"].tolist())
    return _A


def sol(x, y, z):
    """Height of the ground under a point that hangs in the air."""
    h = _arbre().ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))[0]; return h.z if h else z


def plafond(x, y, z):
    h = _arbre().ray_cast(Vector((x, y, z)), Vector((0, 0, 1)))[0]; return h.z if h else z


def paroi(p, d, loin=6):
    """Point and normal of the rock seen from p towards d."""
    h, n, _, l = _arbre().ray_cast(Vector(p), Vector(d).normalized(), loin); return h, n


PIERRE, OSS, FERS, BOIS_, TISSU, TERRE_ = dict(son="pierre"), dict(son="os"), dict(son="metal"), dict(son="bois"), dict(son="tissu"), dict(son="terre cuite")


# ------------------------------------------------------------------ D. ossuary: long bones stacked like logs, rows of skulls
DX, DY = D["c"]; ZD = D["z"]
RANGS = ((.40, .150), (.95, .150))                                              # rows of skulls inside the wall: bottom, height
HAUT = 1.26


def trace(a0, a1, pas=.02):
    """Front of the wall in plan: out of the rock, round the room, back into the rock. Points, normals towards the room, length."""
    def rr(a):
        h, _ = paroi((DX, DY, ZD + .75), (math.cos(a), math.sin(a), 0)); return math.hypot(h.x - DX, h.y - DY)
    A_ = np.linspace(a0, a1, 90); Q = np.array([min(rr(a), 2.35) for a in A_]); Q = np.convolve(np.pad(Q, 9, mode="edge"), np.ones(19) / 19, "valid") - .40; P = [((Q[0] + .55 - .1 * k) * math.cos(a0), (Q[0] + .55 - .1 * k) * math.sin(a0)) for k in range(5)] + [(q * math.cos(a), q * math.sin(a)) for q, a in zip(Q, A_)] + [((Q[-1] + .15 + .1 * k) * math.cos(a1), (Q[-1] + .15 + .1 * k) * math.sin(a1)) for k in range(5)]
    P = np.array(P); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; S = np.linspace(0, l[-1], int(l[-1] / pas)); P = np.stack([np.interp(S, l, P[:, i]) for i in (0, 1)], 1)
    for _ in range(3):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); return P + (DX, DY), N, S        # counter-clockwise round the room: the room is on the left


def _lire_(o):
    me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", t); return v.reshape(-1, 3), t.reshape(-1, 3), None, None


def mur_ossements(a0, a1, graine, creux):
    """creux(s, z): what is missing from the top. Returns the face of bone ends, and a function that puts something in the wall."""
    from scipy.spatial import Delaunay
    P, N, S = trace(a0, a1); L = S[-1]; E_ = empilement(); n = 512; H, _, _ = _relief((n, E_)); zs = np.array([sol(*(P[i] + N[i] * .02), ZD + .8) for i in range(len(P))])
    lire = lambda s, z: H[(np.asarray(z / COTE_M * n).astype(int)) % n, (np.asarray(s / COTE_M * n).astype(int)) % n]
    haut = lambda s: HAUT - creux(np.asarray(s, float)); C = [(x + i * COTE_M, y + j * COTE_M) for i in range(-1, int(L / COTE_M) + 2) for j in range(-1, 2) for x, y in E_[:, :2]]; C = np.array([c for c in C if -.02 < c[0] < L + .02 and -.10 < c[1] < haut(c[0]) - .012])
    T = Delaunay(C).simplices; e = np.max([np.linalg.norm(C[T[:, i]] - C[T[:, i - 1]], axis=1) for i in range(3)], 0); G = C[T[e < .11]].mean(1); bord = np.array([(s, haut(s)) for s in np.arange(0, L, .035)] + [(s, -.12) for s in np.arange(0, L, .08)]); W = np.concatenate([C, G, bord]); T = Delaunay(W).simplices; e = np.max([np.linalg.norm(W[T[:, i]] - W[T[:, i - 1]], axis=1) for i in range(3)], 0); T = T[(e < .16) & (W[T].mean(1)[:, 1] < haut(W[T].mean(1)[:, 0]) + .004)]
    ent = np.r_[np.full(len(C), 1), np.full(len(G), 0), np.full(len(bord), 0)]
    def place(s, z, d):
        s = np.asarray(s, float); z = np.asarray(z, float); d = np.asarray(d, float); q = np.stack([np.interp(s, S, P[:, i]) for i in (0, 1)], 1); m = np.stack([np.interp(s, S, N[:, i]) for i in (0, 1)], 1); m /= np.linalg.norm(m, axis=1, keepdims=True); d = d - .06 * np.maximum(z, 0) + .025 * np.sin(s * 2.3 + graine) * np.sin(z * 2.6 + 1); return np.c_[q + m * d[:, None], np.interp(s, S, zs) + z], m
    ren = np.zeros(len(W))
    for z0, h in RANGS:
        ren = np.maximum(ren, np.clip(np.minimum(W[:, 1] - z0 + .012, z0 + h + .008 - W[:, 1]) / .018, 0, 1))
    V, m = place(W[:, 0], W[:, 1], np.where(ent > 0, np.clip(lire(W[:, 0], W[:, 1]), -.03, .03), -.022) - .10 * ren); o = make("ossuaire", V, T.tolist(), "ossuaire_os", True, (W / COTE_M).tolist()); c = V[T]; k = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); s_ = (k[:, :2] * m[T].mean(1)).sum(1)
    if np.median(s_) < 0:
        o.data.flip_normals()
    V_, t, _, _ = _lire_(o); f = np.cross(V_[t[:, 1]] - V_[t[:, 0]], V_[t[:, 2]] - V_[t[:, 0]]); f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-12; f = np.repeat(f, 3, 0); w = np.c_[m, np.full(len(m), .06)][t.ravel()]; dur = (w * f).sum(1) < .20; w[dur] = f[dur] + .35 * w[dur]; w /= np.linalg.norm(w, axis=1, keepdims=True)      # the picture carries the relief: smooth shading, except under the overhangs
    o["uv"] = 1; o.data.polygons.foreach_set("use_smooth", [True] * len(T)); o.data.normals_split_custom_set(w.tolist()); return o, place, L, haut


def rangee(A, place, L, haut, graine):
    """Skulls: two rows inside the wall and one standing on it."""
    r = random.Random(graine)
    for z0, posee in [(q[0], 0) for q in RANGS] + [(None, 1)]:
        s = .54 + r.uniform(0, .03)
        while s < L - .52:
            z = float(haut(s)) if posee else z0
            if posee or float(haut(s)) > z0 + .17:
                (p,), (m,) = place([s], [z], [-.100 if posee else -.112]); a = math.atan2(m[1], m[0]); k = r.uniform(.95, 1.04); v = r.randrange(2); niv = r.choices(("loin", "moyen"), (80, 20))[0]
                if r.random() > (.12 if posee else .015):                       # a few are gone
                    A.os("crane%d_%s" % (v, niv), Tr(p + np.array((0, 0, .026 * k + (.004 if posee else .002)))) @ Rz(a + PI / 2 + r.gauss(0, .16 if posee else .06)) @ Ry(r.gauss(0, .07)) @ Rx(r.gauss(-.03 if posee else .02, .05)) @ Matrix.Diagonal((k * r.uniform(.97, 1.02), k, k * r.uniform(.96, 1.03), 1)))
            s += r.uniform(.146, .158) if not posee else r.uniform(.150, .185)


def dessus(A, place, L, haut, graine, n):
    """Bones thrown on top, behind the skulls, and dust-dark filling under them."""
    r = random.Random(graine + 90)
    for _ in range(n):
        s = r.uniform(.50, L - .45); z = float(haut(s)); (p, q), _ = place([s, s + r.choice((-1, 1)) * r.uniform(.18, .40)], [z, z], [-r.uniform(.16, .40), -r.uniform(.16, .40)]); k = r.choice(("femur_loin", "tibia_loin", "humerus_loin", "tibia_loin")); A.os(k, aligne(p + (0, 0, r.uniform(.012, .055)), q + (0, 0, r.uniform(.012, .06)), r.uniform(0, 6)))
    S_ = np.linspace(.40, L - .40, max(8, int(L / .12))); V = []; T = []
    for s in S_:
        q, _ = place([s] * 3, [float(haut(s)) - .004] * 3, [-.015, -.22, -.62]); V += [tuple(q[0]), tuple(q[1] + (0, 0, .012)), tuple(q[2] + (0, 0, .03))]
    for i in range(len(S_) - 1):
        for j in (0, 1): a = i * 3 + j; T += [(a, a + 1, a + 4), (a, a + 4, a + 3)]
    T = [t if (Vector(V[t[1]]) - Vector(V[t[0]])).cross(Vector(V[t[2]]) - Vector(V[t[0]])).z > 0 else t[::-1] for t in T]; o = make("dessus", V, T, "ossuaire_os", False, [(v[0] / COTE_M, v[1] / COTE_M) for v in V])
    o["uv"] = 1; return o


ANG = ((math.radians(-29), math.radians(157)), (math.radians(203), math.radians(286)))
AUTEL = 2.62                                                                    # length along the first wall where it is lower: the niche of the lamp is above
def creux_1(s): return .36 * np.clip(1.6 - np.abs(s - AUTEL) / .30, 0, 1) ** .6 + .02 * np.sin(s * 5)
def creux_2(s): return .62 * np.exp(-((s - 1.62) / .52) ** 4) + .05 * np.sin(s * 9) * np.exp(-((s - 1.62) / .6) ** 2) + .02 * np.sin(s * 5)


def mur_(i, creux):
    o, place, L, haut = mur_ossements(*ANG[i], i * 2 + 1, creux); A = Amas(); d = dessus(A, place, L, haut, i, (34, 18)[i]); B_ = Amas(); rangee(B_, place, L, haut, i + 5); print("mur", i, "long", round(L, 2)); return o, d, A, B_, place, L, haut


@objet((.8, 31.2, -6.95), (5.7, 36.2, -4.4), (2.55, 32.55, -5.05), (3.75, 34.9, -5.75), (2.1, 33.2, -4.7), angle=76, expo=.0, fond=("ossuaire_cranes_1", "ossuaire_mur_2", "ossuaire_cranes_2"))
def ossuaire_mur_1():
    o, d, A, *_ = mur_(0, creux_1); return [Piece("ossuaire_mur_1", [o, d, A.objet()], note="os longs empilés ; plus bas sous la niche de la lampe", **OSS)]


@objet((.8, 31.2, -6.95), (5.7, 36.2, -4.4), (2.55, 32.55, -5.05), (3.75, 34.9, -5.75), (2.1, 33.2, -4.7), angle=76, expo=.0, fond=("ossuaire_mur_1", "ossuaire_mur_2", "ossuaire_cranes_2"))
def ossuaire_cranes_1():
    return [Piece("ossuaire_cranes_1", [mur_(0, creux_1)[3].objet()], note="trois rangées de crânes", **OSS)]


@objet((.8, 31.2, -6.95), (5.7, 36.2, -4.4), (3.9, 34.9, -5.05), (2.3, 32.4, -6.0), (4.6, 34.2, -4.7), angle=72, expo=.0, fond=("ossuaire_cranes_2", "ossuaire_mur_1", "ossuaire_cranes_1"))
def ossuaire_mur_2():
    o, d, A, *_ = mur_(1, creux_2); return [Piece("ossuaire_mur_2", [o, d, A.objet()], note="le haut s'est effondré", **OSS)]


@objet((.8, 31.2, -6.95), (5.7, 36.2, -4.4), (3.9, 34.9, -5.05), (2.3, 32.4, -6.0), (4.6, 34.2, -4.7), angle=72, expo=.0, fond=("ossuaire_mur_2", "ossuaire_mur_1", "ossuaire_cranes_1"))
def ossuaire_cranes_2():
    return [Piece("ossuaire_cranes_2", [mur_(1, creux_2)[3].objet()], **OSS)]


# ------------------------------------------------------------------ C. the dead in their beds
CORPS = np.array([(0, .035, .05), (.03, .085, .19), (.07, .080, .175), (.12, .078, .115), (.28, .125, .140), (.38, .135, .150), (.48, .178, .185), (.60, .160, .170), (.74, .205, .215), (.82, .205, .185), (.868, .100, .125), (.90, .090, .165), (.945, .092, .195), (.975, .072, .165), (1.0, .028, .10)])
LIENS = (.105, .285, .60, .872)                                                 # where the shroud is tied
LC = 1.56


def lit(i):
    """Bed i: matrix with X towards the passage, Y along the bed (head at +Y), origin on the rock in the middle of the bed."""
    q = caverne.lieux()[i]; d, n = Vector((*q["d"], 0)), Vector((*q["n"], 0)); x = -n; y = d if (Vector((0, 0, 1)).cross(x)).dot(d) > 0 else -d; c = Vector(q["c"]); pts = [c + y * a + x * b for a in np.linspace(-.6, .6, 7) for b in (-.14, 0, .14)]; z = float(np.median([sol(p.x, p.y, c.z + .28) for p in pts])); M = Matrix((x, y, Vector((0, 0, 1)))).transposed().to_4x4(); M.translation = (c.x, c.y, z); return M


def peau_linceul(graine, liens=LIENS, nu=88, nv=30, creux=0.0):
    """Body wrapped in cloth, lying on its back: grid of points, arc lengths. creux: how much the body has sunk under the cloth."""
    r_ = np.random.default_rng(graine); u = np.linspace(0, 1, nu); w, h = (np.interp(u, CORPS[:, 0], CORPS[:, i]) for i in (1, 2)); w, h = (np.convolve(np.pad(q, 2, mode="edge"), (.1, .2, .4, .2, .1), "valid") for q in (w, h)); a = np.linspace(0, 2 * np.pi, nv + 1); U, A_ = np.meshgrid(u, a, indexing="ij"); W_, H_ = w[:, None], h[:, None]; ph = r_.uniform(0, 6, 5)
    ser = np.zeros_like(U)
    for l in liens: ser = np.maximum(ser, np.exp(-((U - l) / .020) ** 2))
    pr = np.zeros_like(U)
    for l in liens: pr = np.maximum(pr, np.exp(-np.abs(U - l) / .055))
    c, s = np.cos(A_), np.sin(A_); e = .82; X = np.sign(c) * np.abs(c) ** e * W_; Z = np.sign(s) * np.abs(s) ** (.80 + .15 * (s > 0)) * H_ * .5; bas = np.clip(-s, 0, 1); Z = np.maximum(Z, -H_ * .40); x3, y3, z3 = X, (U - .5) * LC, Z + H_ * .5; b = bruit(x3 + graine, y3, z3, 5.5) * .010 + bruit(x3, y3 + graine, z3, 13, 1) * .006
    spire = np.abs(((U * LC * 6.5 + A_ / (2 * np.pi) * 1.0 + .18 * bruit(x3, y3 + graine * 3, z3, 7, 2)) % 1) - .5) * 2; sc_ = ((U * LC * 7.5 + A_ / (2 * np.pi) + .30 * bruit(x3, y3 + graine * 3, z3, 5, 2)) % 1); pli = .0125 * (sc_ - .5) * (1 - np.clip((sc_ - .86) / .14, 0, 1) * 1.6) + .0050 * bruit(x3 * .6, y3 * 3.2, z3 * .6 + graine, 11, 1) + .0035 * bruit(x3 * 2.4, y3 * .8, z3 * 2.4, 14, 2); fr = .013 * np.sin(A_ * 15 + ph[0] + 2.2 * np.sin(A_ * 2 + ph[1]) + U * 26) * pr * (1 - .5 * bas)
    k = 1 + (b + pli * (1 - pr * .6) + fr) / np.maximum(np.minimum(W_, H_ * .5), .05) - .20 * ser; aff = creux * np.exp(-((U - .66) / .10) ** 2) * np.clip(s, 0, 1) * H_ * .42; X, Z = X * k, Z * k - aff; Z = Z + H_ * .40; Z = np.maximum(Z, .002 + .003 * bruit(x3, y3, z3, 9))
    return np.stack([X, y3, Z], -1), u, a


def coudre(P, mat, garde=None, inverse=False, taille=None, lisse=True):
    """Surface over a grid of points, cut along garde = 0 so that a tear has a ragged, not a stepped, edge. UV in metres."""
    nu, nv = P.shape[:2]; T_ = taille or SIZE[mat]; lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; V = P.reshape(-1, 3).tolist(); UV = [(a / T_, b / T_) for b in lu for a in lv]; g = garde.ravel() if garde is not None else np.ones(nu * nv); F_ = []; idx = lambda i, j: i * nv + j; mil = {}
    gu = np.gradient(P, axis=0); gv = np.gradient(P, axis=1); N = np.cross(gv, gu).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N = N.tolist()
    def coupe(a, b):
        k = (min(a, b), max(a, b))
        if k not in mil:
            t = g[a] / (g[a] - g[b]); mil[k] = len(V); V.append([V[a][q] + t * (V[b][q] - V[a][q]) for q in range(3)]); UV.append(tuple(UV[a][q] + t * (UV[b][q] - UV[a][q]) for q in (0, 1))); N.append([N[a][q] + t * (N[b][q] - N[a][q]) for q in range(3)])
        return mil[k]
    for i in range(nu - 1):
        for j in range(nv - 1):
            for t in ((idx(i, j), idx(i, j + 1), idx(i + 1, j + 1)), (idx(i, j), idx(i + 1, j + 1), idx(i + 1, j))):
                q = []
                for a, b in zip(t, t[1:] + t[:1]):
                    if g[a] > 0: q.append(a)
                    if (g[a] > 0) != (g[b] > 0): q.append(coupe(a, b))
                for k in range(1, len(q) - 1): F_.append((q[0], q[k], q[k + 1]))
    V_ = np.array(V); F_ = [f for f in F_ if np.linalg.norm(np.cross(V_[f[1]] - V_[f[0]], V_[f[2]] - V_[f[0]])) > 1e-10]
    if inverse:
        F_ = [f[::-1] for f in F_]; N = [[-a for a in n] for n in N]
    o = make("drap", V, F_, mat, True, UV); n = np.array(N); f = np.array(F_); c = V_[f]; fn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); w = n[f.ravel()]; fn = np.repeat(fn, 3, 0); dur = (w * fn).sum(1) < .15; w[dur] = fn[dur]; o.data.normals_split_custom_set(w.tolist()); return o


def liens_corde(P, u, a, graine, liens=LIENS):
    """Cords round the shroud, following the cloth."""
    o = []; r = random.Random(graine)
    for l in liens:
        for k in range(2 if l != .60 else 3):
            uu = np.clip(l + (k - .5) * .0085 + .003 * np.sin(a + r.uniform(0, 6)), 0, 1); q = [Vector([np.interp(uu[j], u, P[:, j, c]) for c in range(3)]) for j in range(len(a) - 1)]; c = sum(q, Vector()) / len(q); o.append(tube([p + (p - c).normalized() * .0030 for p in q[::2]] + [q[0] + (q[0] - c).normalized() * .0030], .0042, "corde_alfa", 5, cap=False))
        j = int(np.argmax(P[int(l * (len(u) - 1)), :, 2])); p = Vector(P[int(l * (len(u) - 1)), j]) + Vector((0, 0, .008)); o.append(ellips_noeud(p, r))
        for q in (-1, 1):
            o.append(tube([p, p + Vector((q * .02, .012 * q, .004)), p + Vector((q * .045, .030 * q + r.uniform(-.01, .01), -.004)), p + Vector((q * .062, .05 * q, -.020))], [.0040, .0038, .0036, .0044], "corde_alfa", 5))
    return o


def ellips_noeud(p, r):
    o = solide(lambda x, y, z: ellips(x, y, z, (0, 0, 0), (.0125, .0095, .0075)) + .0022 * np.sin(x * 700 + y * 500), (-.016, -.013, -.011), (.016, .013, .011), .0022, "corde_alfa", 110, "noeud"); boxuv(o); return poser([o], M=Tr(p) @ Rz(r.uniform(0, 3)))[0]


def squelette(A, M, graine=0, crane="crane0_fin", tete=(0, 0, 0), bras_tombe=0, parties="tctbj", machoire=True):
    """Skeleton lying on its back. M: bed frame, X towards the passage, Y to the head. bras_tombe: +1, the arm on the passage side hangs out."""
    r = random.Random(graine); C_ = M @ Matrix(((1, 0, 0, 0), (0, 0, 1, -.78), (0, -1, 0, .062), (0, 0, 0, 1))); j = lambda e: r.gauss(0, e); W = lambda *p: C_ @ Vector(p)       # standing frame (Z to the head, -Y to the front), laid down
    if "t" in parties:
        T_ = C_ @ Tr(0, .012, 1.425) @ Matrix.Rotation(tete[2], 4, "Z") @ Ry(tete[1]) @ Rx(tete[0]); A.os(crane, T_)
        if machoire: A.os("mandibule", T_ @ Tr(0, .004, -.016) @ Rx(.34) @ Tr(0, 0, -.018))
    if "c" in parties:
        for k in range(18):
            z = 1.395 - k * .0245; A.os("vertebre", C_ @ Tr(j(.002), .022 + .012 * math.sin(k * .33), z) @ Rz(j(.05)) @ Matrix.Scale(.80 + .017 * k, 4))
        for k in range(12):
            for c in (0, 1):
                if r.random() > .06:
                    A.os("cote%d" % k, C_ @ Tr(j(.003), -.004 + max(0, j(.004)), 1.335 - k * .0245) @ Rz(j(.03)) @ Rx(.10 + j(.04)) @ Matrix.Diagonal((1, .74, 1, 1)), bool(c))
        for c in (0, 1):
            A.os("omoplate", C_ @ Tr((.095 if not c else -.095), .030, 1.27) @ Rz((-.25 if not c else .25)), bool(c)); A.os("petit", aligne(W((.02 if not c else -.02), -.080, 1.335), W((.155 if not c else -.155), -.020, 1.345), 0, 2.4))
    if "b" in parties:
        for c in (-1, 1):
            if bras_tombe and c == bras_tombe:
                ep, co, po = W(c * .165, -.01, 1.315), W(c * .36, -.055, 1.12), W(c * .425, .165, 1.05); A.os("humerus", aligne(co, ep, c)); A.os("radius", aligne(co, po, .3)); A.os("radius", aligne(co + Vector((0, .016, 0)), po + Vector((0, .018, 0)), 2)); main_os(A, po, Vector((0, 0, -1)), M.to_3x3() @ Vector((0, 1, 0)), r)
            else:
                ep, co, po = W(c * .160, .018, 1.315), W(c * .190, .020, 1.02), W(c * .030, -.085, .93 + .03 * c); A.os("humerus", aligne(co, ep, c)); A.os("radius", aligne(co, po, .3)); A.os("radius", aligne(co + Vector((0, 0, .013)), po + Vector((0, .010, .010)), 2)); main_os(A, po, (po - co).normalized(), M.to_3x3() @ Vector((0, 1, 0)), r)
    if "j" in parties:
        A.os("bassin", C_ @ Tr(0, -.005, .86) @ Rx(.12))
        for c in (-1, 1):
            A.os("femur", aligne(W(c * .095, .004, .445), W(c * .125, .010, .865), 0) @ Matrix.Diagonal((c, 1, 1, 1)) if c > 0 else aligne(W(c * .095, .004, .445), W(c * .125, .010, .865), PI)); A.os("tibia", aligne(W(c * .075, .010, .075), W(c * .092, .006, .438), j(.2))); A.os("radius", aligne(W(c * .098, .022, .08), W(c * .125, .020, .43), 0, 1.45))


def main_os(A, p, d, larg, r, k=1.0, ouvert=.35):
    """Hand bones: five rays of small bones, slightly curled."""
    d = d.normalized(); l = (larg - d * larg.dot(d)).normalized(); n = d.cross(l)
    for i in range(5):
        a = (i - 2) * .16 * ouvert * 2; e = (d * math.cos(a) + l * math.sin(a)).normalized(); q = p + l * (i - 2) * .013 + d * .018
        for m, (lo, ep) in enumerate(((.058, .95), (.036, .80), (.022, .66), (.017, .55)) if i else ((.040, 1.0), (.030, .85), (.020, .7))):
            e = (e + n * (.16 * m) + Vector((r.gauss(0, .05), r.gauss(0, .05), 0))).normalized(); b = q + e * lo * k; M = aligne(q, b, r.uniform(0, 6)); A.os("petit", M @ Matrix.Diagonal((ep * k, ep * k, lo * k / .06, 1))); q = b + e * .0015


def gisant(i, graine, trous=None, os_=None, creux=0.0, dedans=False):
    M = lit(i); P, u, a = peau_linceul(graine, creux=creux); U, A_ = np.meshgrid(u, a, indexing="ij"); g = trous(U, A_, P) if trous else None; o = [coudre(P, "linceul", g)]
    if dedans:
        c = P.mean(1, keepdims=True); o.append(coudre(c + (P - c) * .975, "linceul", g, True))
    liens = [l for l in LIENS if not trous or l not in dedans_sans(trous)]; o += liens_corde(P, u, a, graine, liens); poser(o, M=M)
    if os_:
        A = Amas(); os_(A, M); o.append(A.objet())
    return o


def dedans_sans(t): return getattr(t, "liens", ())


def visage_nu(U, A_, P):
    b = bruit(P[..., 0], P[..., 1], P[..., 2], 24) * .30 + bruit(P[..., 0], P[..., 1], P[..., 2], 60, 1) * .22; return np.hypot((U - .940) / .042, (A_ - np.pi * .53) / .98) - 1 + b


def poitrine_ouverte(U, A_, P):
    b = bruit(P[..., 0] + 2, P[..., 1], P[..., 2], 15) * .34 + bruit(P[..., 0], P[..., 1], P[..., 2], 50, 1) * .22; g = np.hypot((U - .735) / .115, (A_ - np.pi * .40) / 1.25) - 1 + b; return np.minimum(g, np.hypot((U - .955) / .062, (A_ - np.pi * .5) / 1.35) - 1 + b)
poitrine_ouverte.liens = (.872,)


def boite(i, h=(.45, .95), z=(-.30, .62)):
    q = caverne.lieux()[i]; c = q["c"]; return (c[0] - 1.25, c[1] - 1.25, c[2] - .6), (c[0] + 1.25, c[1] + 1.25, c[2] + .75)


def vue_lit(i, d=1.05, h=.62, lon=.35, vise=.10):
    q = caverne.lieux()[i]; c, n, a = np.array(q["c"]), np.array((*q["n"], 0)), np.array((*q["d"], 0)); return tuple(c - n * d + a * lon + (0, 0, h)), tuple(c + a * vise + (0, 0, .10)), tuple(c - n * (d * .80) - a * .75 + (0, 0, .85))


def au_mort(i, nom, f, note, **k):
    lo, hi = boite(i); cam, cible, lampe = vue_lit(i, **k); f.__name__ = nom; objet(lo, hi, cam, cible, lampe, angle=88, expo=.0)(f)


au_mort(0, "mort_1", lambda: [Piece("mort_1", gisant(0, 11, creux=.25), note="linceul intact", **TISSU)], "")
au_mort(1, "mort_2", lambda: [Piece("mort_2", gisant(1, 23, visage_nu, lambda A, M: squelette(A, M, 4, "crane1_fin", (.05, .22, .10), parties="t"), .5, True), note="visage à découvert", **TISSU)], "")
au_mort(3, "mort_3", lambda: [Piece("mort_3", gisant(3, 37, poitrine_ouverte, lambda A, M: squelette(A, M, 8, "crane0_fin", (-.02, -.34, -.18), 1, "tcb"), .0, True), note="linceul déchiré ; un bras pend dans le passage, à hauteur du joueur accroupi", **OSS)], "")
au_mort(4, "mort_4", lambda: [Piece("mort_4", gisant(4, 52, creux=.6), note="affaissé : presque plus rien sous le tissu", **TISSU)], "")


def lit_vide():
    """The shroud alone, opened and thrown back, with the print of the body; the cords lie cut."""
    from scipy.ndimage import gaussian_filter
    M = lit(2); nu, nv = 66, 44; y = np.linspace(-.76, .76, nu); t = np.linspace(-.27, .86, nv); Y, T_ = np.meshgrid(y, t, indexing="ij"); ar = .30 + .035 * np.sin(Y * 3 + 1) + .02 * bruit(Y, Y * 0, Y * 0, 6); rc = .055; q = T_ - ar; ang = np.clip(q / rc, 0, np.pi / 2 * .96); X = np.minimum(T_, ar) + rc * np.sin(ang); tombe = np.maximum(q - rc * np.pi / 2, 0); Z = -rc * (1 - np.cos(ang)) - tombe
    base = np.array([[np.clip(sol(*(M @ Vector((min(x, .20), a, .16)))) - M.translation.z, -.02, .07) for x in X[i]] for i, a in enumerate(y)]); base = gaussian_filter(base, 2.2); ph = bruit(Y, Y * 0, Y * 0 + 2, 4.5) * 2.4; k = np.clip(tombe / .22, 0, 1.3); X = X + k * (.026 * np.sin(Y * 27 + ph) + .012 * np.sin(Y * 61 + ph * 2) + .016) + .010 * bruit(T_, Y, 0 * Y + 5, 8); Yd = Y + k * .022 * np.cos(Y * 27 + ph) + .03 * bruit(T_, Y, 0 * Y, 3.5) + .045 * np.sign(Y) * 0
    corps = np.hypot(T_ / .185, (Y - .02) / .70); plat = 1 - np.clip(ang * 2, 0, 1); ride = np.abs(bruit(T_ * 1.0, Y * .45, 0 * Y, 13, 1)) ** .8; Z = Z + base + .016 + plat * (.050 * np.exp(-((corps - 1.16) / .17) ** 2) * (1 + .7 * bruit(T_, Y, 0 * Y, 8)) + .020 * (1 - ride) * np.clip(corps - .75, 0, 1) + .0045 * bruit(T_, Y, 0 * Y, 30, 2) + .010 * np.sin(T_ * 30 + 6 * bruit(T_, Y, 0 * Y, 3, 2)) * np.exp(-((Y + .56) / .22) ** 2)); P = np.stack([X, Yd, Z], -1)
    U, V_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); b = bruit(T_, Y, 0 * Y, 11) * .5 + bruit(T_, Y, 0 * Y, 38, 1) * .4; g = np.minimum(np.minimum(U, 1 - U) * 14, np.minimum(V_ + .03, 1 - V_) * 10) - .12 + b * .45; g = np.minimum(g, np.hypot((U - .30) / .040, (V_ - .80) / .09) - 1 + b); g = np.minimum(g, np.hypot((U - .72) / .022, (V_ - .70) / .05) - 1 + b); o = [coudre(P, "linceul", g), coudre(P - (.003, 0, .003), "linceul", g, True)]
    for k, a in enumerate((-.50, -.10, .33)):
        Q = []
        for t_ in np.linspace(0, 1, 18):
            x, yy = -.02 + .10 * k + .15 * math.sin(t_ * 5 + k), a + .20 * (t_ - .5) + .06 * math.sin(t_ * 9 + k); i = int(np.abs(y - yy).argmin()); j = int(np.abs(X[i] - x).argmin()); Q.append(Vector((X[i, j], Yd[i, j], Z[max(0, i - 1):i + 2, max(0, j - 1):j + 2].max() + .003)))
        o.append(tube(Q, .0042, "corde_alfa", 5))
    return [Piece("lit_vide", poser(o, M=M), note="le corps n'est plus là ; les cordes sont coupées", **TISSU)]


au_mort(2, "lit_vide", lit_vide, "")


# ------------------------------------------------------------------ C. pots beside the dead, and the props that hold the roof
def bord(i, x, y, dz=.30):
    """A place on the edge of bed i."""
    M = lit(i); p = M @ Vector((x, y, dz)); return Vector((p.x, p.y, sol(p.x, p.y, p.z)))


@objet((-1.5, 23.0, -7.6), (7.2, 34.5, -2.6), *vue_lit(0, d=.95, h=.40, lon=.62, vise=.55), angle=50, expo=.0, fond=("mort_1",))
def poteries_tombes():
    r = random.Random(5); L = ((0, .24, .66, "ecuelle"), (0, .27, .47, "lampe"), (1, .25, -.62, "cruche"), (3, .24, -.60, "ecuelle"), (3, .25, -.40, "cruche"), (4, .22, .58, "lampe"), (4, .24, -.55, "ecuelle")); out = []
    for k, (i, x, y, t) in enumerate(L):
        p = bord(i, x, y); q = ax.ecuelle(r.uniform(.070, .090), r.uniform(.045, .058), "terre_cuite", k + 1, 26) if t == "ecuelle" else ax.mesbah(1) if t == "lampe" else ax.cruche(.46, "poterie_kabyle", k + 1); out.append(Piece("poterie_tombe_%d" % (k + 1), poser(q, M=Tr(p - Vector((0, 0, .004))) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.05, .05))), "libre", masse=.4, **TERRE_))
    return out


def etai(s, graine, casse=False):
    """Two posts and a cap wedged under the roof of the gallery."""
    P = GALERIE; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; i = np.searchsorted(L, s) - 1; t = (s - L[i]) / (L[i + 1] - L[i]); c = P[i] + t * (P[i + 1] - P[i]); d = P[i + 1, :2] - P[i, :2]; d /= np.hypot(*d); n = np.array((-d[1], d[0])); r = random.Random(graine); o = []; H = []
    for q in (-1, 1):
        x, y = c[:2] + n * q * .40; zb = sol(x, y, c[2] + .6); zh = plafond(x, y, c[2] + .6); H.append(((x, y), zb, zh))
    zt = min(h[2] for h in H) - .055
    for k, ((x, y), zb, zh) in enumerate(H):
        if casse and k: o.append(rondin((x, y, zb - .05), (x + .03, y + .02, zb + .52), .052, .046, graine + k, n=7, seg=8, noeuds=1)); o.append(rondin((x - n[0] * .06 + d[0] * .10, y - n[1] * .06 + d[1] * .10, zb + .045), (x - n[0] * .34 + d[0] * .72, y - n[1] * .34 + d[1] * .72, zb + .05), .048, .040, graine + 9, n=7, seg=8, noeuds=1))
        else: o.append(rondin((x + r.uniform(-.02, .02), y, zb - .06), (x, y, zt - .035), .054, .047, graine + k, n=9, seg=9, noeuds=2))
    a, b = (np.r_[c[:2] - n * .60, zt], np.r_[c[:2] + n * .60, zt - (.10 if casse else 0)]); o.append(rondin(tuple(a), tuple(b), .060, .052, graine + 5, n=9, seg=9, noeuds=2)); return o


@objet((-1.5, 23.0, -7.6), (7.2, 34.5, -2.6), (.55, 24.70, -3.55), (2.4, 25.4, -3.95), (.62, 24.55, -3.25), angle=74, expo=.0, fond=("mort_1", "mort_2"))
def etais_galerie():
    return [Piece("etai_%d" % (k + 1), etai(s, 20 + k * 7, k == 1), note="bois de mine ; le deuxième a cédé" if k == 1 else "", **BOIS_) for k, s in enumerate((1.95, 4.55, 7.35))]


if __name__ == "__main__":
    principal()
