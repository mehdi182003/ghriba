"""The basement under the old house, for Unreal: the hollow cut into floors, walls and ceilings, then what is in it. One .glb per part, one picture per prop.

usage: objets_sous_sol.py [name ...] [--image] [--res=1000x750] [--spp=24]
       objets_sous_sol.py name --cam=x,y,z --cible=x,y,z --angle=60       look at the delivered files
Needs build/caverne.npz (python pipeline/caverne.py).
"""
import textures_mare, textures_cour, textures_tissus
import textures_sous_sol                                                       # registers the scales of its materials
from rustique import *
import atelier, caverne, objets_axxam as ax                                     # pots, lamps and sacks shared with the old house
from ossements import *
from ossements import _relief, machoire as os_machoire
from basket import basket
from caverne import vide, fil, ESCALIER, GALERIE, DESCENTE, B, D, E, SILOS, PILIERS
from champ import noise as br, ss
from textures_maison import TAILLE_M

SIZE.update(TAILLE_M); atelier.SIZE.update(TAILLE_M)
atelier.DECOUPES = atelier.DECOUPES + ("mains_roche", "orge_moisie_bord", "cendre_fine_bord")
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
        polir(_G, np.load(caverne.CACHE)["lampes"][3][:3]); border(_G)
    return _G


def polir(g, c, r=.46):
    """The lamp niche of the ossuary was chewed by the thinning: edges relaxed without closing it, shading taken again from the faces."""
    v, t, n = g["v"].astype(np.float64), g["t"], g["n"]; c = np.asarray(c, float) + (0, .03, .07); k = np.nonzero(np.linalg.norm(v - c, axis=1) < r * 1.3)[0]; p = np.clip((r - np.linalg.norm(v[k] - c, axis=1)) / (r * .35), 0, 1)[:, None]; m = np.isin(t, k).any(1); f = t[m]; e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
    def moyenne():
        S = np.zeros_like(v); N = np.zeros(len(v)); np.add.at(S, e[:, 0], v[e[:, 1]]); np.add.at(S, e[:, 1], v[e[:, 0]]); np.add.at(N, e.ravel(), 1); return S[k] / np.maximum(N[k], 1)[:, None]
    for i in range(3):                                                          # folds first, plain
        v[k] += .5 * p * (moyenne() - v[k])
    for i in range(16):                                                         # then without shrinking
        for l in (.50, -.53):
            v[k] += l * p * (moyenne() - v[k])
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); S = np.zeros_like(v); [np.add.at(S, f[:, j], fn) for j in range(3)]; q = S[k] / (np.linalg.norm(S[k], axis=1, keepdims=True) + 1e-12); q *= np.sign((q * n[k]).sum(1).mean()); h = n[k] * (1 - p) + q * p; n[k] = h / (np.linalg.norm(h, axis=1, keepdims=True) + 1e-12); g["v"] = v.astype(np.float32); g["n"] = n


def border(g, tours=14):
    """Where mud meets rock the cut followed the triangles, like a saw: the line is drawn again as a soft curve, still lying on the surface."""
    v, t = g["v"].astype(np.float64), g["t"]; e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); f = np.tile(np.arange(len(t)), 3); k = np.lexsort((e[:, 1], e[:, 0])); e, f = e[k], f[k]; p = np.nonzero((e[1:] == e[:-1]).all(1))[0]; a, b = f[p], f[p + 1]; m = g["genre"][a] != g["genre"][b]; e = e[p][m]
    d = np.bincount(e.ravel(), minlength=len(v)); esc = np.zeros(len(v), bool); esc[t[np.isin(g["zone"], (0, 4))].ravel()] = True; q = np.nonzero((d == 2) & ~esc)[0]; fait = v.copy()                       # the treads of the stairs keep their edges
    N_ = lambda x: np.stack([vide(*(x + u).T)[0] - vide(*(x - u).T)[0] for u in np.eye(3) * .012], 1) / .024
    for i in range(tours):
        S = np.zeros_like(v); np.add.at(S, e[:, 0], v[e[:, 1]]); np.add.at(S, e[:, 1], v[e[:, 0]]); v[q] += (.55 if i % 2 == 0 else -.30 if i < tours - 2 else .4) * (S[q] / 2 - v[q])
    dep = v[q] - fait[q]; l = np.linalg.norm(dep, axis=1, keepdims=True); v[q] = fait[q] + dep * np.minimum(1, .035 / np.maximum(l, 1e-9)); n = g["n"].copy()
    G_ = N_(v[q]); f_ = vide(*v[q].T)[0] - vide(*fait[q].T)[0]; v[q] -= G_ / np.maximum(np.linalg.norm(G_, axis=1), .3)[:, None] ** 2 * np.clip(f_, -.02, .02)[:, None]; vise = v.copy(); w = np.ones(len(v)); n0 = np.cross(fait[t[:, 1]] - fait[t[:, 0]], fait[t[:, 2]] - fait[t[:, 0]]); a0 = (n0 ** 2).sum(1)
    for i in range(12):                                                         # a point that would fold its triangles goes less far
        v = fait + (vise - fait) * w[:, None]; n1 = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); mal = np.unique(t[(n0 * n1).sum(1) < .12 * a0]); w[mal] *= .72 if i < 10 else 0
    G_ = N_(v[q]); n[q] = -G_ / (np.linalg.norm(G_, axis=1, keepdims=True) + 1e-9); print("border", len(q), "points, retenus %.0f %%" % (100 * (w[q] < .5).mean()), "deplacement moyen %.1f mm" % (1000 * np.linalg.norm(v[q] - fait[q], axis=1).mean()), "triangles nuls", int((a0 < 1e-14).sum())); g["v"], g["n"] = v.astype(np.float32), n.astype(np.float32)


def decouper(cible=300000):
    d = np.load(caverne.CACHE); caverne._L = [tuple(q) for q in d["lampes"]]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; V0, T0 = d["v"], d["t"]; _, lab = connected_components(coo_matrix((np.ones(len(T0) * 2), (np.r_[T0[:, 0], T0[:, 1]], np.r_[T0[:, 1], T0[:, 2]])), (len(V0), len(V0))), directed=False); T0 = T0[lab[T0[:, 0]] == np.bincount(lab[T0[:, 0]]).argmax()]
    me = bpy.data.meshes.new("g"); me.from_pydata(V0.astype(float).tolist(), [], T0.tolist()); o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / len(d["t"]); apply(o); me = o.data
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, caverne.SZ - .088), plane_no=(0, 0, 1), clear_outer=True); w = [q for q in bmesh.ops.extrude_edge_only(bm, edges=[q for q in bm.edges if q.is_boundary])["geom"] if isinstance(q, bmesh.types.BMVert)]      # the shaft opens under the frame of the trapdoor, on a ledge that carries it
    for q in w:
        x, y = q.co.x - caverne.TX, q.co.y - caverne.TY; k = (caverne.TT + .065) / max(abs(x), abs(y)); q.co = (caverne.TX + x * k, caverne.TY + y * k, q.co.z + .002)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
    me.validate(); me.calc_loop_triangles()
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


def detendre(v, i, q, tours=60):
    """Lets every patch of the unrolling slide until its triangles keep their real shape (as-rigid-as-possible). q in metres, one uv per corner."""
    from scipy.sparse import coo_matrix, identity; from scipy.sparse.csgraph import connected_components; from scipy.sparse.linalg import splu
    n = len(i); cle = np.concatenate([i.reshape(-1, 1).astype(np.float64), np.round(q.reshape(-1, 2), 6)], 1); _, un, t = np.unique(cle, axis=0, return_index=True, return_inverse=True); t = t.reshape(-1, 3); w = q.reshape(-1, 2)[un].astype(np.float64); N = len(w)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)), directed=False)
    a = w[t]; sg = np.cross(np.c_[a[:, 1] - a[:, 0], np.zeros(n)], np.c_[a[:, 2] - a[:, 0], np.zeros(n)])[:, 2]; tot = np.zeros(lab.max() + 1); np.add.at(tot, lab[t[:, 0]], sg); w[:, 0] *= np.where(tot[lab] < 0, -1, 1)          # no mirrored patch
    p = v[i].astype(np.float64); e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; L = np.linalg.norm(e1, axis=1) + 1e-9; u = e1 / L[:, None]; x2 = (e2 * u).sum(1); y2 = np.maximum(np.linalg.norm(e2 - u * x2[:, None], axis=1), .04 * L); X = np.zeros((n, 3, 2)); X[:, 1, 0] = L; X[:, 2, 0] = x2; X[:, 2, 1] = y2
    K = np.empty((n, 3)); D = np.empty((n, 3, 2))
    for k in range(3):                                                          # edge k -> k+1, weight = cotangent of the angle opposite
        b, c, o = X[:, k], X[:, (k + 1) % 3], X[:, (k + 2) % 3]; f, g = b - o, c - o; K[:, k] = .5 * (f * g).sum(1) / np.maximum(np.abs(f[:, 0] * g[:, 1] - f[:, 1] * g[:, 0]), 1e-9); D[:, k] = b - c
    A_, B_ = t, np.roll(t, -1, 1); I, J, V = A_.ravel(), B_.ravel(), K.ravel(); H = coo_matrix((np.r_[V, V, -V, -V], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (N, N)).tocsc(); eps = 1e-6; S = splu((H + eps * identity(N)).tocsc())
    for _ in range(tours):
        d = w[A_] - w[B_]; k = K[..., None]; c = (k * d * D).sum((1, 2)); s_ = (K * (d[..., 1] * D[..., 0] - d[..., 0] * D[..., 1])).sum(1); h = np.hypot(c, s_) + 1e-12; c, s_ = (c / h)[:, None], (s_ / h)[:, None]
        g = K[..., None] * np.stack([c * D[..., 0] - s_ * D[..., 1], s_ * D[..., 0] + c * D[..., 1]], 2); R = eps * w; np.add.at(R, I, g.reshape(-1, 2)); np.add.at(R, J, -g.reshape(-1, 2)); w = S.solve(R)
    return w[t]


def etirement(v, i, q):
    """Metres of rock per metre of texture in the worst direction, for each triangle; 9 when it is turned over."""
    p = v[i].astype(np.float64); e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; L = np.linalg.norm(e1, axis=1) + 1e-12; u = e1 / L[:, None]; x2 = (e2 * u).sum(1); y2 = np.linalg.norm(e2 - u * x2[:, None], axis=1) + 1e-9; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; J1 = d1 / L[:, None]; J2 = (d2 - J1 * x2[:, None]) / y2[:, None]; E_, F2, G_ = (J1 ** 2).sum(1), (J1 * J2).sum(1), (J2 ** 2).sum(1); r = np.sqrt((E_ - G_) ** 2 / 4 + F2 ** 2)
    e = np.maximum(1 / np.sqrt(np.maximum((E_ + G_) / 2 - r, 1e-4)), np.sqrt((E_ + G_) / 2 + r)); return np.where(J1[:, 0] * J2[:, 1] - J1[:, 1] * J2[:, 0] <= 0, 9, e), L * y2 / 2


def deplier(v, i, q, zone, genre):
    """Unrolls in one piece; only what still smears after that is cut out and gets a projection of its own."""
    q = detendre(v, i, q, 250); e, a = etirement(v, i, q); f = np.tile(np.arange(len(i)), 3); b = np.sort(np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]), 1); k = np.lexsort((b[:, 1], b[:, 0])); b, f = b[k], f[k]; m = np.nonzero((b[1:] == b[:-1]).all(1))[0]; A_, B_ = f[m], f[m + 1]; mal = e > 1.7
    for _ in range(4):
        h = mal.copy(); np.logical_or.at(h, A_, mal[B_]); np.logical_or.at(h, B_, mal[A_]); mal = h
    for _ in range(3):
        h = mal.copy(); np.logical_and.at(h, A_, mal[B_]); np.logical_and.at(h, B_, mal[A_]); mal = h
    print("deplier", zone, genre, "x1.7 %.1f%%" % (100 * a[e > 1.7].sum() / a.sum()), "decoupe %.1f%%" % (100 * a[mal].sum() / a.sum()))
    if mal.any():
        q[mal] = detendre(v, i[mal], sans_etirer(v, i[mal], np.zeros((mal.sum(), 3, 2)), zone, genre))
    return q


def coque(zone, genre, mat):
    g = grotte(); k = (g["zone"] == zone) & (g["genre"] == genre); t = g["t"][k]; u, i = np.unique(t, return_inverse=True); i = i.reshape(-1, 3); v = g["v"][u]; n = g["n"][u]; uv = derouler(v.astype(np.float64), zone, genre) / SIZE[mat]; q = uv[i].copy()
    if genre == 1:                                                              # closes the turn where the angle jumps, and keeps the two sides of a passage apart
        per = 2 * np.pi * np.mean({1: B, 3: D, 5: E}[zone]["r"]) / SIZE[mat] if zone in (1, 3, 5) else None
        if per:
            r = q[:, :, 0].max(1, keepdims=True); q[:, :, 0] += np.where(r - q[:, :, 0] > per / 2, per, 0)
        else:
            c = v[i].mean(1); cc = fil(c[:, 0].astype(float), c[:, 1].astype(float), DOUX[zone])[1]; w = v[i].reshape(-1, 3).astype(float); s = fil(w[:, 0], w[:, 1], DOUX[zone])[2].reshape(-1, 3); q = np.stack([s * cc[:, None], w[:, 2].reshape(-1, 3) + np.where(cc > 0, 0, 1.3)[:, None]], 2) / SIZE[mat]
    q = deplier(v, i, q * SIZE[mat], zone, genre) / SIZE[mat]
    o = make("coque", v.astype(float), i.tolist(), mat, True); lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", q.astype(np.float32).ravel()); o["uv"] = 1; o.data.polygons.foreach_set("use_smooth", [True] * len(i)); fn = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; c = n[i].reshape(-1, 3).copy(); fn = np.repeat(fn, 3, 0); dur = (c * fn).sum(1) < .20; c[dur] = fn[dur]; o.data.normals_split_custom_set(c.tolist()); return o      # real edges stay sharp


NOTES = dict(escalier="marches de 24 cm, taillées raides ; le haut arrive au ras de la trappe", silos="trois bouches de silo dans le sol ; celui du milieu est crevé et donne sur le garde-manger", galerie="se franchit courbé ; cinq lits creusés dans les parois", ossuaire="salle ronde", descente="marches de 22 cm", garde_manger="roche naturelle ; creux de la mare et faille d'où vient le courant d'air")
VUES = dict(escalier=((-3.40, 19.35, -1.55), (-3.0, 21.6, -3.9), 80), silos=((-.35, 24.10, -2.95), (-4.2, 24.2, -3.9), 88), galerie=((.5, 24.7, -3.45), (3.0, 25.9, -3.85), 84), ossuaire=((4.35, 32.3, -5.25), (2.7, 34.2, -5.6), 88), descente=((1.6, 33.6, -5.3), (-1.2, 32.4, -8.0), 78), garde_manger=((-2.3, 29.7, -8.5), (-2.3, 24.5, -8.9), 90))
LIM = dict(escalier=((-4.6, 16.4, -4.75), (-2.0, 22.6, -.60)), silos=((-6.4, 21.0, -7.2), (1.6, 27.6, -1.6)), galerie=((-.8, 23.4, -7.1), (7.0, 33.8, -2.6)), ossuaire=((.6, 31.2, -7.0), (5.9, 36.3, -3.6)), descente=((-3.5, 28.0, -10.6), (2.6, 34.6, -4.5)), garde_manger=((-7.1, 21.0, -10.95), (5.2, 31.8, -5.5)))


def zone_(i):
    nom = ZONES[i]; cam, cible, angle = VUES[nom]; roche = "roche_caverne" if i == 5 else "roche_taillee"
    def f():
        return [Piece("%s_%s" % (nom, g), [coque(i, k, m)], son="pierre" if k else "terre", note=NOTES[nom] if not k else "") for k, (g, m) in enumerate((("sol", "sol_caverne" if i not in (0, 4) else roche), ("parois", roche), ("plafond", roche)))]
    f.__name__ = nom + "_coque"; objet(*LIM[nom], cam, cible, tuple(np.array(cam) + (.10, 0, .10)), angle=angle, expo=-1.8 if i in (0, 2, 4) else -.5)(f)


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
    V, m = place(W[:, 0], W[:, 1], np.where(ent > 0, np.clip(lire(W[:, 0], W[:, 1]), -.03, .03) * .55, -.011) - .10 * ren); o = make("ossuaire", V, T.tolist(), "ossuaire_os", True, (W / COTE_M).tolist()); c = V[T]; k = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); s_ = (k[:, :2] * m[T].mean(1)).sum(1)
    if np.median(s_) < 0:
        o.data.flip_normals()
    V_, t, _, _ = _lire_(o); f = np.cross(V_[t[:, 1]] - V_[t[:, 0]], V_[t[:, 2]] - V_[t[:, 0]]); f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-12; f = np.repeat(f, 3, 0); w = np.c_[m, np.full(len(m), .06)][t.ravel()]; dur = (w * f).sum(1) < .20; w[dur] = f[dur] + .35 * w[dur]; w /= np.linalg.norm(w, axis=1, keepdims=True)      # the picture carries the relief: smooth shading, except under the overhangs
    o["uv"] = 1; o.data.polygons.foreach_set("use_smooth", [True] * len(T)); o.data.normals_split_custom_set(w.tolist()); return o, place, L, haut


def rangee(A, place, L, haut, graine, libre=()):
    """Skulls: two rows inside the wall and one standing on it."""
    r = random.Random(graine)
    for z0, posee in [(q[0], 0) for q in RANGS] + [(None, 1)]:
        s = .54 + r.uniform(0, .03)
        while s < L - .52:
            z = float(haut(s)) if posee else z0
            if posee and any(abs(s - q) < .56 for q in libre):                  # room left for the candles
                s += .1; continue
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
    S_ = np.linspace(.40, L - .40, max(16, int(L / .055))); D_ = (-.015, -.06, -.12, -.20, -.30, -.42, -.62); V = []; T = []; m_ = len(D_)
    for s in S_:
        z = float(haut(s)); q, _ = place([s] * m_, [z] * m_, list(D_))
        for j, p in enumerate(q):                                              # rubble and dust heaped behind the skulls: it is not a shelf
            x, y = p[0], p[1]; b_ = float(bruit(np.array([x]), np.array([y]), np.array([z * 0.0 + graine]), 9)[0]); c_ = float(bruit(np.array([x]), np.array([y]), np.array([3.0 + graine]), 24, 1)[0]); V.append((x, y, p[2] - .004 + .05 * -D_[j] + min(1, -D_[j] / .06) * (.022 * b_ + .009 * c_)))
    for i in range(len(S_) - 1):
        for j in range(m_ - 1): a = i * m_ + j; T += [(a, a + 1, a + m_ + 1), (a, a + m_ + 1, a + m_)]
    T = [t if (Vector(V[t[1]]) - Vector(V[t[0]])).cross(Vector(V[t[2]]) - Vector(V[t[0]])).z > 0 else t[::-1] for t in T]; k_ = SIZE["sol_caverne"]; o = make("dessus", V, T, "sol_caverne", True, [(v[0] / k_, v[1] / k_) for v in V])
    o["uv"] = 1; return o


ANG = ((math.radians(-29), math.radians(157)), (math.radians(203), math.radians(286)))
AUTEL = 3.95                                                                    # length along the first wall where it is lower: the niche of the lamp is above
def creux_1(s): return .36 * np.clip(2.1 - np.abs(s - AUTEL) / .30, 0, 1) ** .6 + .02 * np.sin(s * 5)
def creux_2(s): return .62 * np.exp(-((s - 1.62) / .52) ** 4) + .05 * np.sin(s * 9) * np.exp(-((s - 1.62) / .6) ** 2) + .02 * np.sin(s * 5)


def mur_(i, creux):
    o, place, L, haut = mur_ossements(*ANG[i], i * 2 + 1, creux); A = Amas(); d = dessus(A, place, L, haut, i, (34, 18)[i]); B_ = Amas(); rangee(B_, place, L, haut, i + 5, () if i else (AUTEL,)); print("mur", i, "long", round(L, 2)); return o, d, A, B_, place, L, haut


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
        if machoire: A.os("mandibule", T_ @ os_machoire(.30))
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


def froncer(P, u, graine):
    """Closes both ends of the shroud: the cloth drawn together, tucked in, in uneven pleats."""
    a = np.linspace(0, 2 * np.pi, P.shape[1])
    def bout(q, d):
        c = q.mean(0); L = []
        for k, y in ((.80, .012), (.56, .018), (.33, .016), (.14, .006), (.012, -.006)):
            f = 1 + .20 * (1 - k) * np.sin(a * 7 + graine + 1.3 * np.sin(a * 2 + graine)) * (k > .05); e = c + (q - c) * (k * f)[:, None]; e[:, 1] = q[:, 1] + d * (y + .005 * np.sin(a * 7 + graine + 1.6)); e[:, 2] = np.maximum(e[:, 2], .002); e[-1] = e[0]; L.append(e)
        return np.array(L)
    e = .0015 * np.arange(1, 6); return np.concatenate([bout(P[0], -1)[::-1], P, bout(P[-1], 1)]), np.concatenate([u[0] - e[::-1], u, u[-1] + e])


def gisant(i, graine, trous=None, os_=None, creux=0.0, dedans=False):
    M = lit(i); P, u, a = peau_linceul(graine, creux=creux); P0, u0 = P, u; P, u = froncer(P, u, graine); U, A_ = np.meshgrid(u, a, indexing="ij"); g = trous(U, A_, P) if trous else None; o = [coudre(P, "linceul", g, True)]
    if dedans:
        gu, gv = np.gradient(P, axis=0), np.gradient(P, axis=1); gv[:, 0] = gv[:, -1] = (P[:, 1] - P[:, -2]) / 2; n = np.cross(gv, gu); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; l = np.nonzero((g < 0).any(1))[0]; k = slice(max(5, l[0] - 9), min(len(u) - 5, l[-1] + 10)); o.append(coudre((P + n * .0032)[k], "linceul", g[k]))     # the other side of the cloth, where a tear lets the look in
    liens = [l for l in LIENS if not trous or l not in dedans_sans(trous)]; o += liens_corde(P0, u0, a, graine, liens); poser(o, M=M)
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


def vue_pots(i, p):
    q = caverne.lieux()[i]; n, a = np.array((*q["n"], 0)), np.array((*q["d"], 0)); p = np.array(p); return tuple(p - n * .74 + a * .10 + (0, 0, .34)), tuple(p + n * .05), tuple(p - n * .55 - a * .35 + (0, 0, .62))


def au_mort(i, nom, f, note, **k):
    lo, hi = boite(i); cam, cible, lampe = vue_lit(i, **k); f.__name__ = nom; objet(lo, hi, cam, cible, lampe, angle=88, expo=.0)(f)


au_mort(0, "mort_1", lambda: [Piece("mort_1", gisant(0, 11, creux=.25), note="linceul intact", **TISSU)], "")
au_mort(1, "mort_2", lambda: [Piece("mort_2", gisant(1, 23, visage_nu, lambda A, M: squelette(A, M, 4, "crane1_fin", (.05, .22, .10), parties="t"), .5, True), note="visage à découvert", **TISSU)], "")
au_mort(3, "mort_3", lambda: [Piece("mort_3", gisant(3, 37, poitrine_ouverte, lambda A, M: squelette(A, M, 8, "crane0_fin", (-.02, -.34, -.18), 1, "tcb"), .0, True), note="linceul déchiré ; un bras pend dans le passage, à hauteur du joueur accroupi", **OSS)], "")
au_mort(4, "mort_4", lambda: [Piece("mort_4", gisant(4, 52, creux=.6), note="affaissé : presque plus rien sous le tissu", **TISSU)], "")


def lit_vide():
    """The shroud alone, opened and thrown back, with the print of the body; the cords lie cut."""
    from scipy.ndimage import gaussian_filter
    M = lit(2); nu, nv = 132, 92; y = np.linspace(-.76, .76, nu); t = np.linspace(-.27, .86, nv); Y, T_ = np.meshgrid(y, t, indexing="ij"); ar = .30 + .035 * np.sin(Y * 3 + 1) + .02 * bruit(Y, Y * 0, Y * 0, 6); rc = .055; q = T_ - ar; ang = np.clip(q / rc, 0, np.pi / 2 * .96); X = np.minimum(T_, ar) + rc * np.sin(ang); tombe = np.maximum(q - rc * np.pi / 2, 0); Z = -rc * (1 - np.cos(ang)) - tombe
    base = np.array([[np.clip(sol(*(M @ Vector((min(x, .20), a, .16)))) - M.translation.z, -.02, .07) for x in X[i, ::3]] for i, a in enumerate(y[::3])]); from scipy.interpolate import RegularGridInterpolator as RG; base = RG((y[::3], t[::3]), base, bounds_error=False, fill_value=None)(np.stack([Y, T_], -1)); base = gaussian_filter(base, 4.4); ph = bruit(Y, Y * 0, Y * 0 + 2, 4.5) * 2.4; k = np.clip(tombe / .22, 0, 1.3); X = X + k * (.024 * np.sin(Y * 27 + ph) + .008 * np.sin(Y * 61 + ph * 2) + .018) + .010 * bruit(T_, Y, 0 * Y + 5, 8); Yd = Y + k * .022 * np.cos(Y * 27 + ph) + .03 * bruit(T_, Y, 0 * Y, 3.5) + .045 * np.sign(Y) * 0
    corps = np.hypot(T_ / .185, (Y - .02) / .70); plat = 1 - np.clip(ang * 2, 0, 1); ride = np.abs(bruit(T_ * 1.0, Y * .45, 0 * Y, 13, 1)) ** .8; Z = Z + base + .016 + plat * (.030 * np.clip(corps * 1.1 - .55, 0, .5) + .058 * np.exp(-((corps - 1.16) / .17) ** 2) * (1 + .7 * bruit(T_, Y, 0 * Y, 8)) + .020 * (1 - ride) * np.clip(corps - .75, 0, 1) + .0045 * bruit(T_, Y, 0 * Y, 30, 2) + .010 * np.sin(T_ * 30 + 6 * bruit(T_, Y, 0 * Y, 3, 2)) * np.exp(-((Y + .56) / .22) ** 2)); P = np.stack([X, Yd, Z], -1)
    U, V_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); b = bruit(T_, Y, 0 * Y, 11) * .5 + bruit(T_, Y, 0 * Y, 38, 1) * .4; g = np.minimum(np.minimum(U, 1 - U) * 14, np.minimum(V_ + .03, 1 - V_ - .05 - .03 * np.sin(Y * 9 + 1)) * 10) - .06 + b * .24 + .10 * bruit(T_, Y, 0 * Y, 95, 1); g = np.minimum(g, np.hypot((U - .30) / .040, (V_ - .80) / .09) - 1 + b); g = np.minimum(g, np.hypot((U - .72) / .022, (V_ - .70) / .05) - 1 + b); o = [alleger(coudre(P, "linceul", g), 11500), alleger(coudre((P - (.004, 0, .004))[::3, ::3], "linceul", g[::3, ::3], True), 2600)]
    for k, a in enumerate((-.50, -.10, .33)):
        Q = []
        for t_ in np.linspace(0, 1, 46):
            x, yy = -.02 + .10 * k + .15 * math.sin(t_ * 5 + k), a + .20 * (t_ - .5) + .06 * math.sin(t_ * 9 + k); i = int(np.abs(y - yy).argmin()); j = int(np.abs(X[i] - x).argmin()); Q.append(Vector((X[i, j], Yd[i, j], Z[max(0, i - 1):i + 2, max(0, j - 1):j + 2].max() + .003)))
        q = np.array(Q); q[:, 2] = np.maximum(gaussian_filter(q[:, 2], 1.6), q[:, 2] - .002); q[:, :2] = np.c_[gaussian_filter(q[:, 0], 1.4), gaussian_filter(q[:, 1], 1.4)]; o.append(tube([Vector(v) for v in q], [.0040 + .0010 * (i in (0, 45)) for i in range(46)], "corde_alfa", 6))
    return [Piece("lit_vide", poser(o, M=M), note="le corps n'est plus là ; les cordes sont coupées", **TISSU)]


au_mort(2, "lit_vide", lit_vide, "")


# ------------------------------------------------------------------ C. pots beside the dead, and the props that hold the roof
def a_plat(i, x, y, rayon, pris):
    """Flattest place near (x, y) on the edge of bed i, for a pot of that radius: no rock may come up through it."""
    M = lit(i); C = []
    for dx in np.linspace(-.10, .16, 9):
        for dy in np.linspace(-.24, .24, 13):
            p = M @ Vector((x + dx, y + dy, .30))
            if any(math.hypot(p.x - a, p.y - b) < rayon + c + .025 for a, b, c in pris): continue
            h = [sol(p.x + math.cos(a) * rr, p.y + math.sin(a) * rr, p.z) for rr in (rayon, rayon * .55) for a in np.arange(8) * PI / 4] + [sol(p.x, p.y, p.z)]; C.append((max(h) - min(h) + .10 * math.hypot(dx, dy), p.x, p.y, max(h) - .25 * (max(h) - min(h))))
    e, a, b, z = min(C); pris.append((a, b, rayon)); print("pot", i, round(e, 3)); return Vector((a, b, z))


def bord(i, x, y, dz=.30):
    """A place on the edge of bed i."""
    M = lit(i); p = M @ Vector((x, y, dz)); return Vector((p.x, p.y, sol(p.x, p.y, p.z)))


@objet((-1.5, 23.0, -7.6), (7.2, 34.5, -2.6), *vue_pots(3, (4.50, 28.50, -5.08)), angle=62, expo=-.2, fond=("mort_3",))
def poteries_tombes():
    r = random.Random(5); L = ((0, .24, .66, "ecuelle"), (0, .27, .47, "lampe"), (1, .25, -.62, "cruche"), (3, .24, -.60, "ecuelle"), (3, .25, -.40, "cruche"), (4, .22, .58, "lampe"), (4, .24, -.55, "ecuelle")); out, pris = [], []
    for k, (i, x, y, t) in enumerate(L):
        p = a_plat(i, x, y, .095 if t == "ecuelle" else .075, pris); q = ax.ecuelle(r.uniform(.070, .090), r.uniform(.045, .058), "terre_cuite", k + 1, 26) if t == "ecuelle" else ax.mesbah(1) if t == "lampe" else ax.cruche(.46, "poterie_kabyle", k + 1); out.append(Piece("poterie_tombe_%d" % (k + 1), poser([alleger(w, 900) for w in q], M=Tr(p - Vector((0, 0, .003))) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.05, .05))), "libre", masse=.4, **TERRE_))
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
    return [Piece("etai_%d" % (k + 1), etai(s, 20 + k * 7, k == 1), note="bois de mine ; le deuxième a cédé" if k == 1 else "", **BOIS_) for k, s in enumerate((1.95, 4.55, 7.35))] + [lampe_posee(2, "lampe_galerie")]


# ------------------------------------------------------------------ shared small tools
def alleger(o, tris):
    """Thins a mesh without losing its shading."""
    o.data.calc_loop_triangles(); n = len(o.data.loop_triangles)
    if n > tris:
        if o.data.has_custom_normals:
            bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / n; m.use_collapse_triangulate = True; apply(o); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); lisser(o, 50)
    return o


def modele(l, nom, tris):
    """A delivered model, thinned, standing on the origin."""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MODELES, l, nom + ".glb")); o = [x for x in bpy.data.objects if x not in a and x.type == "MESH"][0]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); v = np.array([q.co for q in o.data.vertices]); o.data.transform(Tr(-(v[:, 0].min() + v[:, 0].max()) / 2, -(v[:, 1].min() + v[:, 1].max()) / 2, -v[:, 2].min()))
    for i, m in enumerate(o.data.materials):
        k = m.name.split(".")[0]; m.name = "_" + k; o.data.materials[i] = material(k)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free(); o["uv"] = 1; o["mat"], o["room"] = me.materials[0].name, "sous_sol"
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    alleger(o, tris); me = o.data; D = {}; plats = set()
    for f in me.polygons:                                                      # what the thinning crushed flat keeps one face, the one that looks up
        k = tuple(sorted(f.vertices)); plats.add(k) if k in D else D.setdefault(k, 1)
    if plats:
        me.validate(clean_customdata=False); [f.flip() for f in me.polygons if f.normal.z < 0 and tuple(sorted(f.vertices)) in plats]; me.update()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return lisser(o, 50)


def lampe_posee(k, nom, dz=0.0):
    """Oil lamp in one of the niches cut for it."""
    x, y, z, dx, dy = np.load(caverne.CACHE)["lampes"][k]; x, y = x + dx * .055, y + dy * .055; return Piece(nom, poser([alleger(o, 1500) for o in ax.mesbah(1)], M=Tr(x, y, sol(x, y, z + .05) - .003 + dz) @ Rz(math.atan2(-dy, -dx) + .2) @ Matrix.Scale(.86, 4)), "libre", masse=.4, note="lampe à huile : une flamme peut y être placée", **TERRE_)


def corde(P, r=.011, seg=6, pas=.06):
    """Rope along a loose path."""
    P = [Vector(p) for p in P]; l = np.r_[0, np.cumsum([(b - a).length for a, b in zip(P, P[1:])])]; T_ = np.linspace(0, l[-1], max(4, int(l[-1] / pas))); Q = np.array([[np.interp(t, l, [p[i] for p in P]) for i in range(3)] for t in T_])
    for _ in range(3): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    return tube([Vector(q) for q in Q], r, "corde_alfa", seg)


def disque_z(cx, cy, z, r, mat, n=28, bruit_=.0):
    V = [(cx, cy, z)] + [(cx + math.cos(a) * r * (1 + bruit_ * math.sin(a * 5 + 1)), cy + math.sin(a) * r * (1 + bruit_ * math.sin(a * 3)), z) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; return make("disque", V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], mat, True, [(v[0] / SIZE[mat], v[1] / SIZE[mat]) for v in V])


# ------------------------------------------------------------------ A. stair
@objet((-4.6, 16.2, -4.8), (-1.8, 23.0, -.5), (-3.05, 20.95, -2.45), (-3.35, 19.2, -1.75), (-2.9, 20.8, -2.75), angle=66, expo=.0)
def racines():
    """Roots of the fig tree, come through the vault."""
    r = random.Random(12); o = []; L = ((-3.62, 18.35), (-3.25, 18.55), (-3.45, 18.75), (-3.62, 19.15), (-3.30, 19.45), (-3.20, 19.95), (-3.50, 19.90), (-3.0, 20.6), (-3.55, 18.95), (-3.18, 19.25), (-3.66, 19.55), (-3.35, 19.75), (-3.05, 20.25), (-3.40, 20.10), (-2.85, 21.0))
    for k, (x, y) in enumerate(L):
        zp = plafond(x, y, float(np.interp(y, ESCALIER[:, 1], ESCALIER[:, 2])) + 1.0); l = r.uniform(.22, .62); p = Vector((x, y, zp + .07)); d = Vector((r.gauss(0, .3), r.gauss(0, .3), -1)); Q = [p]; ry = r.uniform(.008, .017); n = 10
        for i in range(n):
            d = (d + Vector((r.gauss(0, .34), r.gauss(0, .34), -.18 + r.gauss(0, .1)))).normalized(); Q.append(Q[-1] + d * l / n)
        o.append(tube(Q, [ry * (1 - .82 * (i / n) ** .8) for i in range(n + 1)], "bois_vieux", 6))
        for _ in range(r.randint(2, 4)):
            i = r.randrange(2, n - 1); b = Q[i]; e = Vector((r.gauss(0, 1), r.gauss(0, 1), -.7)).normalized(); W = [b]; m = 6; ll = l * r.uniform(.25, .55); rb = ry * (1 - .82 * (i / n) ** .8) * .62
            for j in range(m):
                e = (e + Vector((r.gauss(0, .35), r.gauss(0, .35), -.30))).normalized(); W.append(W[-1] + e * ll / m)
            o.append(tube(W, [rb * (1 - .85 * j / m) for j in range(m + 1)], "bois_vieux", 4))
    return [Piece("racines", o, son="bois", note="racines du figuier de la cour")]


@objet((-4.6, 16.2, -4.8), (-1.8, 23.0, -.5), (-3.45, 18.75, -1.75), (-2.95, 20.0, -2.55), (-3.55, 18.9, -1.5), angle=66, expo=.0)
def main_courante():
    """Rope along the stair, held by iron pegs driven into the rock, and the lamp of the first niche."""
    Q, o = [], []
    for y in (17.55, 18.45, 19.25, 20.05, 20.85, 21.65):
        i = np.searchsorted(ESCALIER[:, 1], y) - 1; t = (y - ESCALIER[i, 1]) / (ESCALIER[i + 1, 1] - ESCALIER[i, 1]); c = ESCALIER[i] + t * (ESCALIER[i + 1] - ESCALIER[i]); h, n = paroi((c[0], y, c[2] + .92), (-1, 0, 0)); p = h + Vector((.055, 0, 0)); Q.append(p); o += [tube([h - Vector((.05, 0, .006)), h + Vector((.03, 0, 0)), h + Vector((.068, 0, .004)), h + Vector((.080, 0, .022))], [.0090, .0080, .0070, .0060], "fer_rouille", 6)]
        o.append(ligature(p + Vector((0, 0, .004)), (0, 1, 0), .0120, 3, .0055, graine=int(y * 10), seg=7))
    P = []
    for a, b in zip(Q, Q[1:]):
        P += [a.lerp(b, t) - Vector((0, 0, .085 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 8)[:-1]]
    P.append(Q[-1]); P += [Q[-1] + Vector((.01, .05, -.12)), Q[-1] + Vector((.02, .06, -.38))]; o.append(corde(P, .0105)); return [Piece("main_courante", o, **FERS), lampe_posee(0, "lampe_escalier")]


# ------------------------------------------------------------------ B. grain store
ZB = B["z"]


def couvercle(cx, cy, z, rx=0.0, ry=0.0, tourne=0.0, casse=0, tris=5200):
    """Stone lid with a groove for the fingers and a worn hole for the rope. casse: 0 whole, 1 and 2 the halves."""
    def f(x, y, z_):
        x, y, z_ = np.broadcast_arrays(x, y, z_); a = np.arctan2(y, x); q = np.hypot(x, y); r = .430 + .014 * np.sin(a * 3 + 1) + .010 * np.sin(a * 7) + .012 * bruit(x, y, z_, 9); d = -sunion(-(q - r), -(np.abs(z_) - .050 - .010 * np.cos(q * 5) + .004 * bruit(x, y, z_, 12, 1)), .022); d = scut(d, np.hypot(x - .02, y) - .036 - .010 * np.abs(z_) / .05, .010); d = scut(d, np.hypot(np.abs(x) - .30, (z_ - .062) * 1.3) + np.maximum(np.abs(y) - .10, 0) - .026, .010)
        if casse:
            b = y - .05 - .10 * x + .030 * bruit(x, y * .2, z_ * .3, 13) + .014 * bruit(x, y, z_, 40, 1); d = np.maximum(d, b if casse == 1 else -b + .004)
        bord = np.exp(-((q - r) / .035) ** 2) * (np.abs(z_) > .012); d = d + bord * .020 * np.clip(bruit(x, y, z_, 15, 1) - .10, 0, .6) + .0016 * np.abs(np.sin((x * .8 + y * .6 + .02 * np.sin(y * 9)) * 95)) * (q < r - .03)      # rim chipped by years of dragging, dressed with a point
        return d + .0030 * bruit(x, y, z_, 34)
    o = solide(f, (-.48, -.48, -.08), (.48, .48, .08), .0085, "pierre_meule", tris, "couvercle"); boxuv(o); return poser([o], M=Tr(cx, cy, z) @ Ry(ry) @ Rx(rx) @ Rz(tourne))[0]


@objet((-6.6, 20.9, -7.6), (1.4, 27.8, -1.7), (-.35, 24.15, -2.95), (-2.9, 24.75, -4.45), (-.9, 24.6, -2.55), angle=84, expo=.0, fond=("grain_1", "grain_2", "grain_renverse"))
def couvercles_silos():
    (x0, y0, _), (x1, y1, _), (x2, y2, _) = SILOS; h = lambda x, y: max(sol(x + math.cos(a) * .40, y + math.sin(a) * .40, ZB + .6) for a in np.linspace(0, 6.28, 9)); z0, z2 = h(x0, y0), h(x2, y2)
    a = np.linspace(0, 2 * PI, 12, endpoint=False); fx, fy = x2 + .46, y2 - .20; zf = max(sol(fx + math.cos(t) * .30, fy + math.sin(t) * .30, ZB + .6) for t in a)
    return [Piece("couvercle_silo_1", [couvercle(x0, y0, z0 + .044, tourne=.4)], "ouvrant", (x0, y0, z0 + .044), (.8, .6, 0), .62, False, 68, note="glisse sur le côté ; il faut les deux mains", **PIERRE), Piece("couvercle_silo_2a", [couvercle(x1 + .62, y1 + .40, sol(x1 + .62, y1 + .40, ZB + .6) + .046, .03, -.05, 2.2, 1, 3000)], "libre", masse=36, note="couvercle brisé du silo effondré", **PIERRE), Piece("couvercle_silo_2b", [couvercle(x1 + .10, y1 + .86, sol(x1 + .20, y1 + .70, ZB + .6) + .050, -.06, .02, .6, 2, 3000)], "libre", masse=32, **PIERRE), Piece("couvercle_silo_3", [couvercle(fx, fy, zf + .046, tourne=1.3)], "ouvrant", (fx, fy, zf + .046), (-.92, .40, 0), .50, False, 68, note="déjà tiré à moitié : le trou est entrouvert", **PIERRE)]


def monceau(x0, y0, R_, ep, mat, z0, seuil=.006, n=56, graine=0, large=.20):
    """Loose heap that dies away into the ground: ep(x, y) = thickness. Returns the heap and a ring of scattered grains round it (material mat + "_bord", cut out)."""
    from skimage.measure import find_contours
    from scipy.interpolate import RegularGridInterpolator
    from scipy.ndimage import gaussian_filter1d
    ax_, ay_ = np.linspace(-R_, R_, n) + x0, np.linspace(-R_, R_, n) + y0; X, Y = np.meshgrid(ax_, ay_, indexing="ij"); G_ = np.array([[sol(x, y, z0) for x, y in zip(a, b)] for a, b in zip(X, Y)]); e = ep(X, Y); g = e / seuil - 1 + .45 * bruit(X + graine, Y, X * 0, 9); H = G_ + e - seuil * .7; o = coudre(np.stack([X, Y, H], -1), mat, g); s = SIZE[mat]; lay = o.data.uv_layers.active
    for lp in o.data.loops:
        v = o.data.vertices[lp.vertex_index].co; lay.data[lp.index].uv = (v.x / s, v.y / s)
    if np.median([p.normal.z for p in o.data.polygons]) < 0:
        o.data.flip_normals()
    c = max(find_contours(g, 0.0), key=len); Q = np.c_[np.interp(c[:, 0], range(n), ax_), np.interp(c[:, 1], range(n), ay_)]; ferme = np.hypot(*(Q[0] - Q[-1])) < .05; l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; m = max(24, int(l[-1] / .055)); Q = np.stack([np.interp(np.linspace(0, l[-1], m + 1), l, Q[:, k]) for k in (0, 1)], 1); mode = "wrap" if ferme else "nearest"; Q = gaussian_filter1d(Q, 1.2, axis=0, mode=mode)
    if ferme: Q[-1] = Q[0]
    N_ = np.gradient(Q, axis=0); N_ = np.c_[N_[:, 1], -N_[:, 0]]; N_ = gaussian_filter1d(N_, 2.5, axis=0, mode=mode)
    if ferme: N_[-1] = N_[0]
    N_ /= np.linalg.norm(N_, axis=1, keepdims=True); N_ *= np.sign((N_ * (Q - Q.mean(0))).sum()); h_ = RegularGridInterpolator((ax_, ay_), np.maximum(H, G_), bounds_error=False, fill_value=None); T = SIZE[mat + "_bord"]; tours = max(1, round(l[-1] / T)); K = np.array([-.30, -.12, .05, .25, .50, .75, 1.0]); V, UV, F_ = [], [], []
    for a in range(m + 1):
        for b, k in enumerate(K):
            q = Q[a] + N_[a] * k * large * (1 + .55 * math.sin(a * 2 * PI / m * 3 + graine) * .5 + .45 * math.sin(a * 2 * PI / m * 7 + 2) * .5); z = max(float(h_(q)[0]), sol(q[0], q[1], z0)) if k < .30 else sol(q[0], q[1], z0); V.append((q[0], q[1], z + (-.004 if k < -.2 else .0040))); UV.append((a / m * tours, (k + .30) / 1.30))
    nk = len(K)
    for a in range(m):
        for b in range(nk - 1):
            f_ = (a * nk + b, (a + 1) * nk + b, (a + 1) * nk + b + 1, a * nk + b + 1); zz = [V[q][2] for q in f_]
            if max(zz) - min(zz) < .09: F_.append(f_)                       # stops at the foot of a wall
    r_ = make("bord", V, F_, mat + "_bord", True, UV)
    if np.median([p.normal.z for p in r_.data.polygons]) < 0: r_.data.flip_normals()
    return [o, r_]


def grain_dans(q, z, graine):
    x0, y0, _ = q; X = np.linspace(-.80, .80, 26); r = lambda x, y: np.hypot(x - x0, y - y0); f = lambda x, y: z + .16 * np.exp(-(r(x + .1, y) / .30) ** 2) - .06 * r(x, y) + .02 * bruit(x, y, 0 * x + graine, 5) + .008 * bruit(x, y, 0 * x, 16, 1); return nappe("grain", f, X + x0, X + y0, "orge_moisie", lambda x, y: math.hypot(x - x0, y - y0) < .80)


@objet((-6.6, 20.9, -7.6), (1.4, 27.8, -1.7), (-1.85, 22.55, -3.35), (-2.10, 23.40, -5.3), (-2.4, 22.5, -3.1), angle=62, expo=.0, fond=("couvercle_silo_3",))
def grain_silos():
    x, y = -.55, 23.45; q_ = lambda a, b: np.hypot((a - x) / .27, (b - y) / .22); e = lambda a, b: .16 * np.exp(-q_(a, b) ** 1.5) + .016 * np.exp(-(q_(a, b) / 1.9) ** 3); t = monceau(x, y, .84, e, "orge_moisie", ZB + .9)
    return [Piece("grain_1", [grain_dans(SILOS[0], ZB - 1.18, 1)], note="orge noircie, au fond du silo fermé", son="grain"), Piece("grain_2", [grain_dans(SILOS[2], ZB - 1.62, 2)], son="grain", note="orge pourrie, sous l'eau du troisième silo (eau_silo)"), Piece("grain_renverse", t, son="grain", note="tas renversé d'un panier")]


def panier(r, h, graine, ecrase=0.0):
    """Coiled basket of esparto, coil on coil: each one turns with its own number of stitches, the joints of the texture lie in the grooves. ecrase: how far its side has given way."""
    from maconnerie import maille
    e = .0150; g = random.Random(graine); mat_ = "vannerie_spirale"; ns = 40; nb = int(r * .74 / e); nh = int((h - .006) / (e * .97)); C = [(e * (k + .5), .0072, 0) for k in range(nb)]; dv = g.randrange(12); V, F_, UV = [], [], []; du = g.random()
    prof = lambda t: r * (.76 + .27 * math.sin(t * 2.15 + .22)); A = [(k * e, .0, k * e, .0145) for k in range(nb + 1)]
    rings = [(k * e, .0005, (k + 1) * e, .0005, (0, -1)) for k in range(nb)]                                   # bottom, flat
    P = [(prof(k / nh) if k else nb * e, .0005 + (h * k / nh)) for k in range(nh + 1)]
    for k in range(nh):
        (r0, z0), (r1, z1) = P[k], P[k + 1]; n_ = Vector((z1 - z0, -(r1 - r0))).normalized(); rings.append((r0, z0, r1, z1, (n_.x, n_.y)))
    def deforme(q, a, z):
        t = max(0, z / h); w = 1 + .030 * math.sin(2 * a + graine) * t + .016 * math.sin(3 * a + graine * 2.3) * t + .006 * math.sin(9 * a + z * 40 + graine); zz = z + .007 * t * t * math.sin(2 * a + graine * 1.7) + .0012 * math.sin(5 * a + z * 90)
        x, y = q * w * math.cos(a), q * w * math.sin(a)
        if ecrase:                                                             # one side folds in, the rim follows
            k = ecrase * t ** 1.2 * max(0, math.cos(a - graine)) ** 1.5; x, y = x * (1 - k), y * (1 - k); zz -= k * h * .45
        return (x, y, zz)
    def bande(L, v0, k, inv=False):                                            # L: rings of (radius, z, v)
        m = max(6, round(2 * PI * max(.004, (L[0][0] + L[-1][0]) / 2) / .0050)); b = len(V)
        for q, z, _ in L:
            V.extend(deforme(max(q, .0004), 2 * PI * i / ns, z) for i in range(ns))
        for j_ in range(len(L) - 1):
            for i in range(ns):
                f = [b + j_ * ns + i, b + j_ * ns + (i + 1) % ns, b + (j_ + 1) * ns + (i + 1) % ns, b + (j_ + 1) * ns + i]; t = [(u_ * m / ns / 40 + du * k, (v0 + L[jj][2]) / 12) for u_, jj in ((i, j_), (i + 1, j_), (i + 1, j_ + 1), (i, j_ + 1))]
                F_.append(f[::-1] if inv else f); UV.append(t[::-1] if inv else t)
    for k, (r0, z0, r1, z1, n_) in enumerate(rings):
        b = .0056 * g.uniform(.86, 1.12); bande([(r0, z0, 0), ((r0 * .78 + r1 * .22) + n_[0] * b * .80, z0 * .78 + z1 * .22 + n_[1] * b * .80 * (k >= nb), .22), ((r0 * .22 + r1 * .78) + n_[0] * b * .80, z0 * .22 + z1 * .78 + n_[1] * b * .80 * (k >= nb), .78), (r1, z1, 1)] if k >= nb - 1 else [(r0, z0, 0), (r1, z1, 1)], dv + k, k)
    rh, zh = P[-1]; ep = .0125; T_ = [(rh - ep / 2 + math.cos(t) * .0088, zh + .0035 + math.sin(t) * .0078, i / 6) for i, t in enumerate(np.linspace(-.5, PI + .5, 7))]; bande(T_, dv + len(rings), 91)                # rim, a thicker coil
    I = [(max(.0004, q - ep), max(z, .0140), 0) for q, z in P[1:]][::-1] + [(nb * e * .92, .0140, 0)]
    for k in range(0, len(I) - 1):
        bande([(I[k][0], I[k][1], 1), (I[k + 1][0], I[k + 1][1], 0)], dv + len(rings) - 1 - k, k + 7)
    for k in range(nb):
        q0, q1 = nb * e * .92 * (1 - k / nb), nb * e * .92 * (1 - (k + 1) / nb); bande([(q0, .0140, 1), (q1, .0140, 0)], dv + nb - k, k + 31)
    o = maille("panier", V, F_, [mat_], [0] * len(F_), UV); o["uv"] = 1; o = souder(o, 1.5e-4); lisser(o, 75); an = []
    if not ecrase:
        for s_ in (0, PI):
            H_ = [Vector(deforme(rh + .004, s_ + a, h * .90)) for a in (-.36, .36)]; p0, p1 = H_; c = (p0 + p1) / 2; d = Vector((c.x, c.y, 0)).normalized(); an.append(tube(spline([p0 - Vector((0, 0, .030)) + d * .001, p0 + d * .006 + Vector((0, 0, .014)), c + d * .034 + Vector((0, 0, .062 if s_ else .030)), p1 + d * .006 + Vector((0, 0, .014)), p1 - Vector((0, 0, .030)) + d * .001], 5), .0072, "corde_alfa", 7))
            an += [ligature(p + d * .004, (0, 0, 1), .0085, 3, .0017, "corde_alfa", 5 + k, 0, 7) for k, p in enumerate(H_)]
    return [o] + an


@objet((-6.6, 20.9, -7.6), (1.4, 27.8, -1.7), (-1.75, 24.35, -3.25), (-.45, 23.35, -4.2), (-2.0, 23.9, -2.9), angle=62, expo=.0, fond=("grain_renverse",))
def paniers():
    g = lambda x, y: sol(x, y, ZB + .7); a, b, c = (-.62, 22.88), (-1.10, 22.55), (-.86, 23.52)
    pl = disque_z(0, 0, .196, .175, "orge_moisie", 24); [setattr(v.co, "z", v.co.z + .042 * max(0, 1 - math.hypot(v.co.x, v.co.y) / .19)) for v in pl.data.vertices]
    return [Piece("panier_1", poser(panier(.215, .25, 1) + [pl], M=Tr(*a, g(*a) - .004) @ Rz(.6)), "libre", masse=6, son="végétal", note="plein d'orge"), Piece("panier_2", poser(panier(.175, .20, 2), M=Tr(*b, g(*b) - .004) @ Rz(2.1)), "libre", masse=.7, son="végétal"), Piece("panier_3", poser(panier(.20, .24, 3, .34), M=Tr(c[0], c[1], g(*c) + .165) @ Rz(.25) @ Ry(1.72)), "libre", masse=.7, son="végétal", note="renversé, à moitié écrasé")]


@objet((-6.6, 20.9, -7.6), (1.4, 27.8, -1.7), (-3.45, 24.55, -3.15), (-5.0, 23.65, -4.0), (-3.3, 24.9, -2.7), angle=66, expo=.0)
def outils_silos():
    """Pick left against the wall, wooden grain shovel, water jars, and the lamp in its niche."""
    p, n = paroi((-4.2, 23.45, ZB + .85), (-1, .08, 0)); px, py = p.x + .035, p.y; zb = sol(px + .30, py + .05, ZB + .5); a, b = Vector((px + .30, py + .05, zb)), Vector((px + .012, py, zb + .86)); m = rondin(tuple(a), tuple(b), .0165, .0185, 4, "bois_vieux", 8, 8, .15, 1); t = (b - a).normalized(); lat = t.cross(Vector((1, 0, 0))).normalized(); c = b - t * .035
    fer = solide(lambda x, y, z: np.minimum(np.maximum(sunion(capsule(x, y, z - .10 * x * x * 2.2, (-.27, 0, 0), (0, 0, 0), .0055, .0185), capsule(np.abs(x) * 0 + x, y * (1 - .55 * np.clip(x / .22, 0, 1)), (z - .10 * x * x * 2.2) * (1 + 1.8 * np.clip(x / .22, 0, 1)), (0, 0, 0), (.22, 0, 0), .0185, .0160), .01), -(np.hypot(y, z * 0 + (x)) - .0155)), 9) + .0008 * bruit(x, y, z, 60), (-.29, -.03, -.04), (.25, .04, .05), .0042, "fer_rouille", 700, "pic"); boxuv(fer); M = Matrix((lat, t.cross(lat) * 1.0, t)).transposed().to_4x4(); pic = [m] + poser([fer], M=Tr(c) @ M @ Matrix.Rotation(-PI / 2, 4, "X") @ Matrix.Rotation(PI, 4, "Z") if False else Tr(c) @ Matrix((lat, t, lat.cross(t))).transposed().to_4x4() @ Matrix.Rotation(-PI / 2, 4, "X"))
    j = ((-5.05, 24.30, .82, "poterie_jarre", 3), (-4.72, 24.02, .60, "terre_cuite", 5)); g = lambda x, y: sol(x, y, ZB + .7); J = [Piece("jarre_silo_%d" % (k + 1), poser([alleger(q, 1500) for q in (ax.amphore(s, tx, gr) if k == 0 else ax.pansue(s, tx, gr))], M=Tr(x, y, g(x, y) - .010) @ Rz(gr) @ Rx(.03)), "libre", masse=5 * s, **TERRE_) for k, (x, y, s, tx, gr) in enumerate(j)]
    return [Piece("pic", pic, "libre", masse=2.8, note="appuyé à la paroi", **FERS)] + J + [lampe_posee(1, "lampe_silos")]


@objet((-6.6, 20.9, -10.8), (1.4, 27.8, -1.7), (-1.35, 24.55, -3.15), (-2.2, 25.75, -4.5), (-1.7, 24.4, -2.8), angle=66, expo=.0, fond=("couvercle_silo_2a", "couvercle_silo_2b"))
def corde_silo():
    """Rope tied round the pillar and let down through the broken pit: the short cut back up."""
    px, py, r = PILIERS[1]; x1, y1, _ = SILOS[1]; z = ZB + .34; Q = []; rr = [paroi((px + math.cos(a) * .95, py + math.sin(a) * .95, z), (-math.cos(a), -math.sin(a), 0))[0] for a in np.linspace(PI, 3 * PI, 25)]; o = [corde([p + (p - Vector((px, py, p.z))).normalized() * .012 + Vector((0, 0, .02 * math.sin(i * .5))) for i, p in enumerate(rr)], .0125), corde([p + (p - Vector((px, py, p.z))).normalized() * .012 + Vector((0, 0, -.030 + .01 * math.sin(i))) for i, p in enumerate(rr)], .0125)]
    d = rr[0] + Vector((-.03, 0, -.01)); b = Vector((x1 + .22, y1 - .06, 0)); zf = sol(d.x - .30, d.y + .08, ZB + .5) + .014; zr = sol(x1 + .46, y1 - .03, ZB + .5) + .016; P = [d, d + Vector((-.10, .02, -.18)), Vector((d.x - .26, d.y + .06, zf)), Vector((x1 + .62, y1 + .02, sol(x1 + .62, y1 + .02, ZB + .5) + .014)), Vector((x1 + .44, y1 - .03, zr + .004)), Vector((x1 + .27, y1 - .05, zr - .06))]; zb = sol(x1 + .10, y1 - .05, -8.0); P += [Vector((x1 + .20 + .02 * math.sin(k), y1 - .06, zz)) for k, zz in enumerate(np.linspace(zr - .5, zb + .25, 9))]; P += [Vector((x1 + .12, y1 - .10, zb + .02)), Vector((x1 - .10, y1 - .02, zb + .016)), Vector((x1 - .16, y1 + .14, zb + .016)), Vector((x1 + .02, y1 + .24, zb + .02))]; o.append(corde(P, .0125, 6, .09)); return [Piece("corde_silo", o, son="corde", note="à afficher quand le joueur l'a nouée ; 5,8 m, descend jusqu'au garde-manger")]


# ------------------------------------------------------------------ D. small things of the ossuary
@objet((.8, 31.2, -6.95), (5.7, 36.2, -4.2), (3.15, 34.15, -5.05), (3.2, 35.5, -5.55), (2.5, 34.3, -4.7), angle=56, expo=-.1, fond=("ossuaire_mur_1", "ossuaire_cranes_1"))
def autel():
    """Candles and one skull set apart, in the dip of the wall, under the lamp niche."""
    _, _, _, _, place, L, haut = mur_(0, creux_1)
    for n in ("ossuaire", "dessus"): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(n)]
    h = float(haut(AUTEL)); r = random.Random(7); out = []
    for k, (ds, d, hh, rr) in enumerate(((-.26, -.10, .075, .017), (-.17, -.19, .120, .019), (.19, -.12, .050, .018), (.29, -.20, .095, .016), (-.33, -.22, .035, .020))):
        (p,), _ = place([AUTEL + ds], [float(haut(AUTEL + ds))], [d]); out.append(Piece("bougie_ossuaire_%d" % (k + 1), poser(bougie(hh, rr, k + 30), M=Tr(p + (0, 0, .006))), "libre", masse=.06, son="cire"))
    (p,), (m,) = place([AUTEL + .01], [h], [-.17]); A = Amas(); T_ = Tr(p + (0, 0, .062)) @ Rz(math.atan2(m[1], m[0]) + PI / 2 + .12) @ Rx(-.05); A.os("crane0_main", T_); A.os("crane_mandibule", T_ @ os_machoire(.045)); out.append(Piece("crane_autel", [A.objet()], "libre", masse=.8, note="se prend en main", **OSS)); return out + [lampe_posee(3, "lampe_ossuaire")]


@objet((.8, 31.2, -7.1), (5.9, 36.4, -4.2), (3.55, 34.45, -5.0), (2.75, 32.75, -6.45), (4.1, 34.3, -4.7), angle=56, expo=.0, fond=("ossuaire_mur_2", "ossuaire_cranes_2"))
def ossements_eboules():
    """What fell from the second wall."""
    P, N, S = trace(*ANG[1]); r = random.Random(19); A = Amas(); c = np.array([np.interp(1.62, S, P[:, i]) for i in (0, 1)]); n = np.array([np.interp(1.62, S, N[:, i]) for i in (0, 1)]); n /= np.hypot(*n); t = np.array((n[1], -n[0])); g = lambda x, y: sol(x, y, ZD + 1.0); occ = []
    for k in range(46):
        a = abs(r.gauss(0, .30)) + .05; b = r.gauss(0, .30); q = c + n * a + t * b; an = r.uniform(0, 2 * PI); l = r.choice(("femur", "tibia", "humerus", "femur_casse", "tibia_loin", "femur_loin", "radius", "tibia_casse")); ll = dict(femur=.43, tibia=.36, humerus=.31, femur_casse=.27, tibia_loin=.36, femur_loin=.43, radius=.235, tibia_casse=.19)[l]; e = np.array((math.cos(an), math.sin(an))) * ll; tas = .20 * math.exp(-((a / .26) ** 2 + (b / .34) ** 2)) * r.random(); p0, p1 = q - e / 2, q + e / 2; m = .022 if l.startswith(("femur", "tib")) else .012; A.os(l, aligne((*p0, g(*p0) + m + tas), (*p1, g(*p1) + m + tas * r.uniform(.6, 1.3)), r.uniform(0, 6)))
    for k in range(7):
        a = .16 + .13 * k ** .9 + r.uniform(0, .06); b = r.uniform(-.55, .55); q = c + n * a + t * b; tas = .10 * math.exp(-((a / .26) ** 2 + (b / .34) ** 2)); inc = r.choice((0, 0, 1.25, -1.1)); A.os("crane%d_moyen" % (k % 2), Tr(*q, g(*q) + (.028 if not inc else .070) + tas) @ Rz(r.uniform(0, 6.28)) @ Ry(inc) @ Rx(r.uniform(-.3, .5)) @ Tr(0, 0, 0 if not inc else -.05))
    q = c + n * .46 + t * .30; A.os("mandibule", Tr(*q, g(*q) + .064) @ Rz(1.0)); q = c + n * .62 - t * .22; A.os("bassin", Tr(*q, g(*q) + .070) @ Rz(2.2) @ Rx(-1.35)); q = c + n * .75 + t * .1; A.os("omoplate", Tr(*q, g(*q) + .020) @ Rz(.8) @ Rx(-1.5)); return [Piece("ossements_eboules", [A.objet()], note="tombés du second mur", **OSS)]


@objet((.8, 31.2, -7.1), (5.9, 36.4, -3.9), (2.9, 33.3, -5.05), (4.5, 35.0, -4.95), (2.6, 33.9, -4.7), angle=64, expo=-.1, fond=("ossuaire_mur_1", "ossuaire_cranes_1"))
def mains_henne():
    """Hands of henna on the rock above the wall, one of them far too long. Laid 4 mm in front of the rock."""
    a0, a1, z0, z1 = math.radians(8), math.radians(58), ZD + 1.42, ZD + 2.30; nu, nv = 56, 34; V, UV = [], []; o = Vector((DX, DY, 0))
    for j in range(nv + 1):
        z = z0 + (z1 - z0) * j / nv
        for i in range(nu + 1):
            a = a0 + (a1 - a0) * i / nu; h, _ = paroi((DX, DY, z), (math.cos(a), math.sin(a), 0)); d = (Vector((DX, DY, h.z)) - h).normalized(); V.append(tuple(h + d * .010)); UV.append((1 - i / nu, .42 + .56 * j / nv))
    F_ = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]; m = make("mains", V, F_, "mains_roche", True, UV); m.data.update()
    if (Vector((DX, DY, m.data.polygons[0].center.z)) - m.data.polygons[0].center).dot(m.data.polygons[0].normal) < 0: m.data.flip_normals()
    return [Piece("mains_henne", [m], son="pierre", note="décalque : à poser en Decal ou en matière Masked")]


# ------------------------------------------------------------------ E. Teryel's larder
ZE = E["z"]; EAU = ZE - .055
gE = lambda x, y, z=-8.7: sol(x, y, z)
BOITE_E = ((-7.2, 21.0, -11.2), (5.3, 32.0, -5.4))


def objet_e(cam, cible, lampe, angle, expo=.0, fond=()):
    return objet(*BOITE_E, cam, cible, lampe, angle=angle, expo=expo, fond=fond)


def stalactite(x, y, l, r0, graine, seg=8, haut=True):
    """Dripstone. haut: hangs; else stands on the ground."""
    r = random.Random(graine); n = max(7, int(l / .055)); z0 = (plafond if haut else sol)(x, y, -8.6); V, F_, UV = [], [], []; s = SIZE["calcite"]; px, py = r.uniform(-.05, .05), r.uniform(-.05, .05); sg = -1 if haut else 1; ph = r.uniform(0, 6)
    for i in range(n + 1):
        t = i / n; q = r0 * ((1 - t) ** (.95 if haut else .62) * .92 * (.55 + .45 * abs(math.cos(t * 2.1 + ph * .3))) + .10 * (1 - t) + .05 * (t < .97) + .012) * (1 + .10 * math.sin(t * l * 38 + ph) * (1 - t)) + r0 * 1.1 * math.exp(-t * l / .07); z = z0 - sg * .10 + sg * t * (l + .10); c = (x + px * t * l + .012 * math.sin(t * 5 + ph), y + py * t * l + .012 * math.cos(t * 4 + ph))
        for j in range(seg + 1):
            a = 2 * PI * (j % seg) / seg; k = 1 + .16 * math.sin(a * 2 + ph + t * 1.5) + .10 * math.sin(a * 3 + ph * 2 + t * 4) + .30 * noise.noise(Vector((math.cos(a) * 1.3 + ph, math.sin(a) * 1.3, t * l * 9))) * (1 - .4 * t) + .16 * noise.noise(Vector((math.cos(a) * 2.6, math.sin(a) * 2.6 + ph, t * l * 26))); V.append((c[0] + math.cos(a) * q * k, c[1] + math.sin(a) * q * k, z)); UV.append((j / seg * max(.25, 2 * PI * r0 / s) + ph, t * l / s))
    m = seg + 1; F_ = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(seg)]; F_ = [f if not haut else f[::-1] for f in F_]; o = make("goutte", V, F_, "calcite", True, UV); return souder(o)


@objet_e((-3.1, 28.9, -8.65), (-1.0, 25.4, -7.9), (-3.6, 28.0, -8.2), 82)
def stalactites():
    r = random.Random(31); H, B_, n = [], [], 0; foyers_ = ((.2, 24.9, 1.0), (-4.7, 26.6, .8), (-1.0, 27.7, .7), (-3.6, 23.6, .7), (-.3, 26.3, .6), (-5.0, 24.6, .5))
    for k in range(92):
        cx, cy, e = foyers_[k % 6] if r.random() < .85 else (-2.2, 26, 2.4); x, y = r.gauss(cx, e * .45), r.gauss(cy, e * .45)
        if vide(np.array([x]), np.array([y]), np.array([-8.6]))[0][0] > -.12: continue
        zp = plafond(x, y, -8.6); zs = gE(x, y); libre = zp - zs; l = min(r.lognormvariate(-1.15, .55), libre - (2.05 if math.hypot(x + 2.4, y - 27) < 1.7 else 1.25))
        if l < .10: continue
        rr = (.011 if k % 3 == 0 else .024) + (.025 if k % 3 == 0 else .085) * l * r.uniform(.6, 1.25); H.append(stalactite(x, y, l, rr, k, 9 if rr > .05 else 6)); n += 1
        if l > .42 and r.random() < .75: B_.append(stalactite(x + r.gauss(0, .03), y + r.gauss(0, .03), l * r.uniform(.30, .65), rr * 1.5, k + 200, 9, False))
    C = [stalactite(-5.15, 25.55, 1.55, .20, 301, 12), stalactite(-5.15, 25.55, 1.30, .27, 302, 12, False), stalactite(.45, 26.55, 1.05, .15, 303, 11), stalactite(.45, 26.55, .95, .20, 304, 11, False)]; return [Piece("stalactites", H + [C[0], C[2]], son="pierre", note="%d ; l'eau goutte de leur pointe" % (n + 2)), Piece("stalagmites", B_ + [C[1], C[3]], son="pierre")]


RECT = (-2.0, 1.4, 23.2, 26.2)                                                  # the pool and its bank: x0, x1, y0, y1


def terrain_mare():
    """Heights round the pool: X, Y, bank H, where the bank shows g, water w (> 0: water), walls, level of the water."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    nx, ny = 137, 121; x, y = np.linspace(-2.0, 1.4, nx), np.linspace(23.2, 26.2, ny); G = np.array([[gE(a, b) for b in y] for a in x]); X, Y = np.meshgrid(x, y, indexing="ij"); eau = EAU + .012; mur = G > EAU + .26; G = np.minimum(G, EAU + .26); H = gaussian_filter(maximum_filter(G, 5), 3.8) + .010 + .010 * bruit(X, Y, X * 0, 7) + .004 * bruit(X, Y, X * 0, 26, 1); q = np.hypot((X + .3) / 1.62, (Y - 24.7) / 1.32) + .10 * bruit(X, Y, X * 0 + 3, 2.2); H = H - .10 * np.clip((q - .92) / .16, 0, 1) ** 1.5; vu = (H > G - .006) | (H < eau + .02); g = np.where(maximum_filter(vu, 5), 1, -1) * 1.0; g = np.minimum(g, (1.10 - q) * 4); g = np.minimum(g, .5 - 1.0 * gaussian_filter(maximum_filter(mur, 5) * 1.0, 1.6) * 1.4)
    fond = np.maximum(H, G); w = (eau + .012 - fond) * 60; w = gaussian_filter(np.clip(np.minimum(w, (1.06 - q) * 6), -2, 2), 3.2); w[mur] = -1; k = np.clip(w, -1, 1); H = np.where(k < 0, np.maximum(H, eau + .0015 - .022 * k), np.minimum(H, eau - .0015 - .020 * k)); return X, Y, H, g, w, mur, eau      # the bank crosses the level of the water exactly on its edge


def pose_mare(b):
    """Laid once over the rectangle: UV 0 to 1."""
    lay = b.data.uv_layers.active
    for lp in b.data.loops: v = b.data.vertices[lp.vertex_index].co; lay.data[lp.index].uv = ((v.x - RECT[0]) / (RECT[1] - RECT[0]), (v.y - RECT[2]) / (RECT[3] - RECT[2]))
    if np.median([p.normal.z for p in b.data.polygons]) < 0: b.data.flip_normals()
    return b


@objet_e((-1.55, 26.25, -9.15), (-.25, 24.55, -10.25), (-1.3, 27.2, -8.0), 58)
def mare():
    """Still water in the hollow, and the bank of fine mud that the flood left round it. Somebody comes to drink here."""
    from scipy.ndimage import gaussian_filter
    X, Y, H, g, w, mur, eau = terrain_mare(); b = alleger(pose_mare(coudre(np.stack([X, Y, H], -1), "vase_mare", g)), 11000); m = alleger(pose_mare(coudre(np.stack([X, Y, X * 0 + eau], -1), "eau_mare", gaussian_filter(np.where(mur, -1, w), 1.0) + .55)), 2600)
    return [Piece("mare", [m], son="eau", note="surface d'eau noire, à z = %.2f ; à remplacer par une matière d'eau dans Unreal" % eau), Piece("mare_berge", [b], son="boue", note="vase autour de la mare, posée sur le sol de la grotte ; des pieds nus sont venus jusqu'au bord et n'en sont pas repartis")]


CX, CY = -3.95, 25.35                                                           # hearth of the giant pot


@objet_e((-2.45, 26.75, -8.85), (CX, CY, -9.85), (-2.6, 25.7, -8.3), 58, fond=("foyer_ogresse", "refus_os"))
def chaudron():
    """Iron pot big enough for a man, black with grease, on three stones."""
    zf = gE(CX, CY); R0, H_ = .50, .60; z0 = zf + .245; pr = [(0, .0), (.16, .012), (.34, .075), (.47, .22), (.50, .36), (.462, .50), (.432, .545), (.445, .575), (.492, .600), (.494, .612), (.470, .614), (.430, .590), (.415, .548), (.443, .50), (.480, .36), (.452, .225), (.33, .09), (.15, .03), (0, .022)]; c = ax.poterie(pr, [0, .05, .07, .09, .08, .03, .012, .01, .005, .004, .006, .012, .012, .03, .08, .08, .07, .04, 0], "fer_rouille", H_, 3.0, 0, 1.0, 40, 1.7, .010, 2); boxuv(c); o = [c]
    for q in (-1, 1):
        o += [tube([(q * .462, -.085, .50), (q * .515, -.080, .515), (q * .560, -.045, .505), (q * .570, 0, .500), (q * .560, .045, .505), (q * .515, .080, .515), (q * .462, .085, .50)], .0150, "fer_rouille", 7)]
    for a in np.linspace(0, 2 * PI, 14, endpoint=False): o.append(poser([tour(arrondi([(0, .010), (.010, .006), (.013, 0)], [0, .004, 0], 2), "fer_rouille", 7)], M=Tr(math.cos(a) * .492, math.sin(a) * .492, .30) @ Rz(a) @ Ry(PI / 2))[0])
    A = Amas(); A.os("crane1_moyen", Tr(.10, -.12, .425) @ Rz(.8) @ Rx(-.55)); A.os("femur", aligne((-.20, .06, .33), (.02, .34, .60), 1)); A.os("tibia", aligne((-.10, -.22, .36), (-.36, -.02, .57), 2)); A.os("humerus", aligne((.18, .10, .36), (.40, .16, .585), 0)); [A.os("cote%d" % (3 + k), Tr(-.05 + .07 * k, .05 - .06 * k, .47) @ Rz(k * 1.3) @ Rx(1.3 + .2 * k)) for k in range(4)]
    eau = disque_z(0, 0, .440, .462, "eau_noire", 30); lou = [rondin((.16, .30, .40), (.52, .74, .80), .0135, .0165, 6, "bois_vieux", 8, 7, .3, 1)]; M = Tr(CX, CY, z0) @ Rz(.35) @ Rx(.03); return [Piece("chaudron", poser(o, M=M), masse=90, note="fixe : trop lourd", **FERS), Piece("chaudron_contenu", poser([eau, A.objet()], M=M), son="eau"), Piece("louche", poser(lou, M=M), "libre", masse=1.2, **BOIS_)]


@objet_e((-2.45, 26.75, -8.85), (CX, CY, -10.0), (-2.6, 25.7, -8.3), 52, fond=("chaudron",))
def foyer_ogresse():
    """Three stones, ash and charred logs under the pot."""
    zf = gE(CX, CY); r = random.Random(8); o = []
    for k in range(3):
        a = k * 2 * PI / 3 + .4; x, y = CX + math.cos(a) * .36, CY + math.sin(a) * .36; z = gE(x, y); h = zf + .285 - z; g = solide(lambda X, Y, Z: rbox(X, Y, Z, (0, 0, h * .5 - .03), (.125, .105, h * .5 + .03), .05) + .022 * bruit(X + k, Y, Z, 8) + .006 * bruit(X, Y + k, Z, 26, 1), (-.17, -.15, -.08), (.17, .15, h + .03), .0115, "moellons", 420, "pierre"); boxuv(g); o += poser([g], M=Tr(x, y, z) @ Rz(a))
    X = np.linspace(-.78, .78, 30); e = lambda a, b: .055 * np.exp(-(np.hypot(a - CX, b - CY) / .46) ** 4) + .010 * np.exp(-(np.hypot(a - CX, b - CY) / .74) ** 5) + (.010 * bruit(a, b, a * 0, 9) + .005 * bruit(a, b, a * 0, 26, 1)) * np.exp(-(np.hypot(a - CX, b - CY) / .55) ** 4); t_ = nappe("cendre", lambda a, b: np.array([[gE(p, q) for p, q in zip(l, m)] for l, m in zip(a, b)]) + e(a, b) + .007 - .030 * np.clip((np.hypot(a - CX, b - CY) - .80) / .14, 0, 1) ** 2, np.linspace(-.94, .94, 48) + CX, np.linspace(-.94, .94, 48) + CY, "cendre_foyer", lambda a, b: math.hypot(a - CX, b - CY) < .93)
    for lp in t_.data.loops:                                                   # the sheet is the hearth itself
        v = t_.data.vertices[lp.vertex_index].co; t_.data.uv_layers.active.data[lp.index].uv = (.5 + (v.x - CX) / 2, .5 + (v.y - CY) / 2)
    t_["uv"] = 1; o.append(t_); f = lambda a, b: np.array([[gE(p, q) for p, q in zip(l, m)] for l, m in zip(a, b)]) + e(a, b)
    for k in range(6):
        a = k * 1.05 + .9 + r.uniform(-.15, .15); l0, l1 = r.uniform(.05, .14), r.uniform(.55, .92); p, q = [(CX + math.cos(a + d) * l, CY + math.sin(a + d) * l) for l, d in ((l0, 0), (l1, .08))]; o.append(rondin((*p, gE(*p) + .105), (*q, gE(*q) + .052), .034, .045, k + 40, "charbon_bois", 7, 8, .5, 1))
    b = nappe("braises", lambda a, b_: f(a, b_) + .020 + .018 * bruit(a, b_, a * 0 + 4, 22), X[9:21] + CX, X[9:21] + CY, "braise_vive", lambda a, b_: math.hypot(a - CX, b_ - CY) < .22); return [Piece("foyer_ogresse", o, **PIERRE), Piece("braises_ogresse", [b], son="braise", note="à rendre lumineuse : le feu n'est pas éteint")]


def ballot(L, r, graine, main=False):
    """Something the size of a person, wound in wool and hung head down. Origin at the hook."""
    g = random.Random(graine); ph = g.uniform(0, 6); zz = np.array([0, .035, .09, .17, .27, .38, .52, .66, .80, .92, 1.0]); rr = np.array([.16, .30, .46, .52, .47, .70, .98, 1.0, .74, .55, .22]) * r
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); t = np.clip(-z / L, 0, 1); R_ = np.interp(t, zz, rr).astype(F); a = np.arctan2(y, x); q = np.hypot(x, y * 1.22 - .03 * np.sin(t * 5 + ph)); sp = z * 9.5 + a / (2 * PI) + .55 * bruit(x + graine, y, z, 4); w = .5 - np.abs((sp % 1) - .5); d = (q - R_ * (1 + .10 * np.sin(a * 2 + ph + t * 4) + .05 * np.sin(a * 3 + ph))) * .8; return np.maximum(d, np.maximum(z, -L - z)) - .030 * w + .009 * bruit(x, y + graine, z, 13, 1)
    o = solide(f, (-r * 1.4, -r * 1.4, -L * 1.03), (r * 1.4, r * 1.4, .02), .017, "laine_ballot", 1900, "ballot"); s = SIZE["laine_ballot"]; lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); me = o.data
    for p in me.polygons:                                                       # the yarn runs round, each turn on its own slant, and meets itself behind
        ref = math.atan2(p.center.y, p.center.x)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; a = math.atan2(v.y, v.x); a += 2 * PI * round((ref - a) / (2 * PI)); lay.data[li].uv = ((v.z + .032 * math.sin(a + v.z * 2.6 + ph) + .012 * math.sin(2 * a - v.z * 7 + graine)) / s, a / (2 * PI) * max(1, round(2 * PI * r * .8 / s)))
    o["uv"] = 1; O = [o]
    for k in range(3):
        h = (.10, .40, .86)[k] * L; c = Vector((0, 0, -h)); n = 34; tours = (2.6, 3.2, 2.2)[k]; Q = []
        for i in range(n):
            a = 2 * PI * i / (n - 1) * tours; p = Vector((math.cos(a), math.sin(a), 0)); z = -h - (i / n - .5) * .055 * tours / 2 + .020 * math.sin(a + k); hit = BVH(o).ray_cast(Vector((p.x * r * 2, p.y * r * 2, z)), -p)[0]; Q.append((hit if hit else p * r * .5 + Vector((0, 0, z))) + p * .0035)
        O.append(tube(Q, .0062, "corde_alfa", 5, cap=False))
    return O


_BV = {}
def BVH(o):
    if o.name not in _BV: _BV[o.name] = arbre(o)
    return _BV[o.name]


@objet_e((-1.55, 28.15, -9.0), (-.65, 26.5, -8.35), (-2.2, 27.6, -8.1), 78)
def ballots():
    r = random.Random(17); L = ((-.55, 27.45, 1.45, .215, .62), (-1.15, 26.55, 1.55, .225, .70), (-.25, 26.35, 1.20, .190, .95), (-4.75, 27.25, 1.50, .220, .55), (-3.05, 24.35, 1.40, .205, .60), (-1.45, 25.15, 1.05, .175, .72)); out = []; _BV.clear()
    for k, (x, y, l, rr, lc) in enumerate(L):
        zp = plafond(x, y, -8.6); l = min(l, zp - lc - gE(x, y) - .38); q = ballot(l, rr, k + 3); M = Tr(x, y, zp - lc); A = Amas()
        if k in (1, 4):                                                         # a hand hangs out of the wool
            p = Vector((.05, .02, -l + .06)); A.os("radius", aligne(p + Vector((.02, 0, -.10)), p + Vector((-.01, 0, .12)), 0)); A.os("radius", aligne(p + Vector((.03, .014, -.10)), p + Vector((0, .010, .12)), 1)); main_os(A, p + Vector((.022, .006, -.10)), Vector((.1, 0, -1)), Vector((0, 1, 0)), r, 1.0, .25)
        q = poser(q + [corde([(0, 0, lc + .08), (.004, 0, lc * .5), (0, 0, 0), (.004, 0, -.06)], .0085, 6, .12), ligature((0, 0, -.030), (0, 0, 1), rr * .20, 5, .0060, graine=k, seg=8)] + ([A.objet()] if A.q else []), M=M); out.append(Piece("ballot_%d" % (k + 1), q, "libre", (x, y, zp), masse=38, note="pend au plafond ; origine au point d'accroche, pour le faire osciller" + (" ; une main dépasse" if k in (1, 4) else ""), **TISSU))
    return out


@objet_e((-2.35, 30.05, -8.85), (-2.45, 28.2, -8.75), (-1.95, 29.75, -8.5), 62, fond=("ballot_1", "ballot_3"))
def bracelets_suspendus():
    """Stolen bracelets hung on hair-thin threads across the way: touch one and it rings."""
    r = random.Random(23); out = []; b = modele("objets", "bracelet_1", 1500); v = np.array([q.co for q in b.data.vertices]); haut_ = max(v[:, 0].max(), v[:, 1].max()); P = [(-3.35, 28.62, .95), (-3.02, 28.80, 1.22), (-2.72, 28.55, 1.44), (-2.42, 28.86, 1.08), (-2.10, 28.60, 1.36), (-1.78, 28.78, 1.16), (-1.42, 28.52, 1.40), (-2.88, 27.95, 1.30), (-1.95, 27.85, 1.18)]
    for k, (x, y, h) in enumerate(P):
        zp = plafond(x, y, -8.6); z = gE(x, y) + h; m = bpy.data.objects.new("b", b.data.copy()); bpy.context.scene.collection.objects.link(m); m["mat"], m["room"], m["uv"] = b["mat"], b["room"], 1; poser([m], M=Tr(x, y, z) @ Rz(r.uniform(0, 6)) @ Rx(PI / 2 + r.uniform(-.1, .1)) @ Tr(0, 0, -float(v[:, 2].max()) / 2)); top = z + float(np.hypot(v[:, 0], v[:, 1]).max()) - .002; o = [m, tube([(x, y, zp + .03), (x + .002, y, (zp + top) / 2), (x, y, top + .012), (x, y + .006, top + .001), (x, y, top - .010), (x, y - .006, top + .001), (x, y, top + .012)], .0011, "laine_rouge", 4)]; out.append(Piece("bracelet_suspendu_%d" % (k + 1), o, "libre", (x, y, zp), masse=.07, son="argent", note="pend à un fil : origine au plafond" if not k else ""))
    bpy.data.objects.remove(b); return out


NX, NY = -4.72, 28.55                                                           # nest


@objet_e((-3.15, 27.75, -8.75), (NX, NY, -10.0), (-3.2, 28.8, -8.2), 62)
def nid():
    """Nest of matted hair, straw and the clothes of those who came before."""
    r = random.Random(29); q_ = lambda x, y: np.hypot((x - NX) / 1.0, (y - NY) / .88); prof = lambda q: .30 * np.exp(-((q - .66) / .20) ** 2) + .07 * np.exp(-(q / .5) ** 4)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); g = np.vectorize(lambda a, b: gE(a, b))(x, y); q = q_(x, y); a = np.arctan2(y - NY, x - NX); return g - .012 + prof(q) * (1 + .22 * np.sin(a * 3 + 1) + .12 * np.sin(a * 7)) + (.030 * bruit(x, y, x * 0, 6) + .016 * np.abs(bruit(x, y, x * 0, 17, 1))) * np.clip(1.12 - q, 0, 1) * 1.6
    X = np.linspace(-1.12, 1.12, 50); m = nappe("nid", f, X + NX, X * .9 + NY, "cheveux_feutres", lambda x, y: float(prof(q_(np.array(x), np.array(y)))) > .012 and vide(np.array([x]), np.array([y]), np.array([-9.6]))[0][0] < .05); s = SIZE["cheveux_feutres"]; lay = m.data.uv_layers.active
    for p in m.data.polygons:                                                   # the locks turn with the nest
        ref = math.atan2(p.center.y - NY, p.center.x - NX)
        for li in p.loop_indices:
            v = m.data.vertices[m.data.loops[li].vertex_index].co; a = math.atan2(v.y - NY, v.x - NX); a += 2 * PI * round((ref - a) / (2 * PI)); q = math.hypot(v.x - NX, v.y - NY); lay.data[li].uv = (q / s, a * .70 / s)
    o = [m]
    V, F_, UV = [], [], []                                                       # loose locks, cut out strand by strand
    for k in range(210):
        a0 = r.uniform(0, 2 * PI); q0 = r.choice((r.uniform(.45, .95), r.uniform(.05, 1.02), r.uniform(.80, 1.12))); l = r.uniform(.38, .75) / max(q0, .35); w = r.uniform(.055, .10); n = 9; col = r.randrange(4); lev = r.uniform(.004, .030); inv = r.random() < .5; b0 = len(V); der = r.uniform(-.22, .22)
        for i in range(n):
            t = i / (n - 1); a = a0 + l * t; q = q0 + der * (t - .5) + .05 * math.sin(t * 5 + k); e = Vector((math.cos(a), math.sin(a) * .88, 0))
            for c in (-.5, .5):
                qq = q + c * w; x, y = NX + e.x * qq, NY + e.y * qq; V.append((x, y, float(f(x, y)) + lev + .012 * math.sin(PI * t) + .010 * math.sin(t * 9 + k + c * 2))); UV.append(((col + .5 + c * .86) / 4, 1 - t if inv else t))
        F_ += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(n - 1)]
    m2 = make("meches", V, F_, "cheveux_meches", True, UV); m2.data.update()
    if np.median([p.normal.z for p in m2.data.polygons]) < 0: m2.data.flip_normals()
    o.append(m2)
    for k in range(26):                                                         # felted ropes of hair
        a0 = r.uniform(0, 2 * PI); l = r.uniform(.6, 1.6); q0 = r.uniform(.50, .88); n = 17; Q = []
        for i in range(n):
            t = i / (n - 1); a = a0 + l * t; q = q0 + .08 * math.sin(t * 5 + k) + .02 * math.sin(t * 13 + k); x, y = NX + math.cos(a) * q, NY + math.sin(a) * q * .88; Q.append(Vector((x, y, float(f(x, y)) + .008 + .012 * abs(math.sin(t * 7 + k)))))
        e = r.uniform(.004, .010); o.append(tube(Q, [e * (.30 + .70 * math.sin(PI * min(1, .12 + .9 * i / (n - 1))) ** .5) for i in range(n)], "cheveux_feutres", 5, cap=False))
    from drapes import tomber, garder, drape                                   # clothes dropped there one after the other: they really fall and crumple on the nest
    gx = np.linspace(-1.35, 1.35, 109); GX, GY = np.meshgrid(NX + gx, NY + gx, indexing="ij"); Z = np.asarray(f(GX, GY), float); from scipy.ndimage import gaussian_filter, maximum_filter; Z = gaussian_filter(maximum_filter(Z, 3), .8) + .026
    def chute_nid(cx, cy, cap, l, w, serre, graine, v=1):
        nu, nv = 84, int(84 * w / l); g = np.random.default_rng(graine); u, t = np.linspace(-.5, .5, nu), np.linspace(-.5, .5, nv); U, T_ = np.meshgrid(u * l, t * w, indexing="ij"); c, s_ = math.cos(cap), math.sin(cap); pl = np.zeros_like(U)
        for q in range(7):
            k = g.normal(0, 1, 2); k = k / np.hypot(*k) * g.uniform(9, 24); pl += np.sin(U * k[0] + T_ * k[1] + g.uniform(0, 6.28)) * .016
        a_, b_ = U * serre[0], T_ * serre[1]; X_ = np.stack([cx + a_ * c - b_ * s_, cy + a_ * s_ + b_ * c, np.zeros_like(U)], 2); X_[..., 2] = np.interp(np.hypot(X_[..., 0] - NX, X_[..., 1] - NY), (0, .7, 1.1), (Z[54, 54] + .22, Z.max() + .10, Z.max() + .06)) + pl
        return tomber(X_, np.stack([U, T_], 2), relief=(NX - 1.35, NY - 1.35, gx[1] - gx[0], Z), duree=1.5, raide=4e-4, ep=.004, soi=.0085, sous=16, frein=.994, graine=graine, bavard="chiffon")
    for k, (a, q, l, w, mt, serre) in enumerate(((.35, .60, .86, .62, "laine_burnous", (.74, .72)), (2.15, .64, .80, .56, "robe_fleurie", (.70, .76)), (3.75, .62, .70, .52, "linceul", (.76, .74)), (5.05, .70, .74, .50, "tissage_axxam", (.80, .78)), (5.9, .26, .62, .46, "jute", (.80, .74)))):
        x = garder("nid", chute_nid, cx=round(NX + math.cos(a) * q, 3), cy=round(NY + math.sin(a) * q * .88, 3), cap=round(a + 1.35, 3), l=l, w=w, serre=serre, graine=40 + k); nu, nv = x.shape[:2]; U, V_ = np.meshgrid(np.linspace(0, l, nu), np.linspace(0, w, nv), indexing="ij"); d = np.minimum(np.minimum(U, l - U), np.minimum(V_, w - V_)) - .012 - .020 * bruit(U, V_, U * 0 + k, 9) - .012 * bruit(U, V_, U * 0, 40, 1); trou = np.hypot(U - l * .62, V_ - w * .4) - .035 - .02 * bruit(U, V_, U * 0 + 5 + k, 26); gd = (np.minimum(d, trou) > 0)[:-1, :-1]
        o.append(drape("chiffon", x, mt, SIZE[mt], 1700, .0034, (U, V_), garde=gd, decal=(k * .31, k * .17)))
    A = Amas(); [A.os(k, aligne((NX + a, NY + b, float(f(NX + a, NY + b)) + .02), (NX + c, NY + d, float(f(NX + c, NY + d)) + .03), i)) for i, (k, a, b, c, d) in enumerate((("femur", .52, -.35, .72, .02), ("tibia", -.10, .30, -.42, .20), ("radius", .10, -.10, .28, -.24), ("humerus", -.62, -.30, -.40, -.52)))]; A.os("crane0_moyen", Tr(NX + .42, NY - .52, float(f(NX + .42, NY - .52)) + .040) @ Rz(.9) @ Rx(.1)); o.append(A.objet()); return [Piece("nid", o, son="tissu", note="le centre garde la forme d'un corps endormi")]


@objet_e((-.42, 28.05, -9.42), (.46, 27.45, -10.14), (-1.0, 27.6, -8.8), 66)
def chaussures():
    """Shoes of the lost, set side by side against the wall. The last one is a child's, and it is new."""
    r = random.Random(37); out = []; types = [modele("couloir", "babouches_cuir", 7000), modele("couloir", "babouches_bois", 5000)]; y = 28.35; k = 0
    for i, (t, ech) in enumerate(((0, 1.0), (1, 1.0), (0, .92), (0, 1.04), (1, .90), (0, .80))):
        h, _ = paroi((-1.6, y, ZE + .22), (1, 0, 0)); x = min(h.x - .27, .60); m = bpy.data.objects.new("c", types[t].data.copy()); bpy.context.scene.collection.objects.link(m); m["mat"], m["room"], m["uv"] = types[t]["mat"], "sous_sol", 1; haut_ = lambda x: max(gE(x + a, y + b, ZE + .55) for a in (-.09, 0, .09) for b in (-.08, .08))
        while haut_(x) > ZE + .20: x -= .08
        G_ = np.array([(a, b, gE(x + a, y + b, ZE + .55)) for a in np.linspace(-.13, .13, 7) for b in np.linspace(-.13, .13, 7)]); pl = np.linalg.lstsq(np.c_[G_[:, :2], np.ones(len(G_))], G_[:, 2], rcond=None)[0]; z = pl[2] + max(0, float(np.quantile(G_[:, 2] - G_[:, :2] @ pl[:2] - pl[2], .85))) - .003; nz = Vector((-pl[0], -pl[1], 1)).normalized()      # laid on the slope, not across it
        out.append(Piece("chaussures_%d" % (i + 1), poser([m], M=Tr(x, y, z) @ Vector((0, 0, 1)).rotation_difference(nz).to_matrix().to_4x4() @ Rz(PI / 2 + r.uniform(-.12, .12)) @ Matrix.Scale(ech, 4)), "libre", masse=.7, son="cuir" if t == 0 else "bois")); y -= .335
    for t in types: bpy.data.objects.remove(t)
    return out


@objet_e((.02, 25.92, -9.62), (.44, 26.34, -10.12), (-.30, 26.35, -9.5), 34)
def chaussure_enfant():
    y = 26.34; x = .46; z = max(gE(x + a, y + b, ZE + .5) for a in (-.07, 0, .07) for b in (-.03, .03)); return [Piece("chaussure_enfant", poser(basket(coudre), M=Tr(x + .09, y, z - .002) @ Rz(PI / 2 + .16)), "libre", masse=.16, son="caoutchouc", note="une seule, pied droit, modèle de 1989 : objet à trouver")]


@objet_e((-2.15, 24.35, -9.05), (-2.93, 23.50, -9.62), (-2.6, 24.7, -8.5), 52)
def billot():
    """Chopping block cut from a trunk, and a cleaver left standing in it."""
    x, y = -2.95, 23.50; z = min(gE(x + a, y + b) for a in (-.2, .2) for b in (-.2, .2)); b = rondin((x, y, z - .02), (x + .015, y, z + .50), .275, .255, 61, "bois_fume", 9, 30, .12, 2, (False, False)); me_ = b.data; me_.materials.append(material("bois_coupe")); zm = max(v.co.z for v in me_.vertices); bm = bmesh.new(); bm.from_mesh(me_); lay = bm.loops.layers.uv.active; haut_ = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > zm - .06]; F2 = bmesh.ops.holes_fill(bm, edges=haut_, sides=0)["faces"]
    for f_ in F2:
        f_.material_index = 1; f_.smooth = False
        if f_.normal.z < 0: f_.normal_flip()
        for l_ in f_.loops: l_[lay].uv = ((l_.vert.co.x - x) / .62 + .5, (l_.vert.co.y - y) / .62 + .5)
    bm.to_mesh(me_); bm.free(); t = z + .505
    lame = solide(lambda X, Y, Z: np.maximum(rbox(X, Y, Z, (0, 0, .080), (.0030 - .0, .115, .078), .002) + .0009 * bruit(X, Y, Z, 60), np.maximum(-(Z - .003) + 0 * X, np.abs(X) - .0004 - .055 * np.maximum(Z, 0))), (-.006, -.12, -.002), (.006, .12, .165), .0021, "fer_rouille", 420, "lame"); boxuv(lame); man = [lame, tube([(0, .112, .128), (0, .150, .130), (0, .19, .131)], [.0060, .0055, .0050], "fer_rouille", 6), rondin((0, .165, .1305), (0, .300, .137), .0150, .0175, 3, "bois_vieux", 6, 9, .1, 0)]; M = Tr(x + .04, y + .02, t - .022) @ Rz(.7) @ Rx(-.05) @ Ry(.10); A = Amas(); A.os("femur_casse", aligne((x - .20, y - .05, t + .024), (x - .02, y - .19, t + .024), 1)); A.os("vertebre", Tr(x + .12, y - .14, t + .018) @ Rz(1.2)); A.os("cote6", Tr(x - .06, y + .12, t + .010) @ Rz(2.0) @ Rx(-1.45)); return [Piece("billot", [b, A.objet()], masse=60, **BOIS_), Piece("couperet", poser(man, M=M), "libre", masse=1.1, note="planté dans le billot", **FERS)]


@objet_e((-3.35, 25.0, -8.9), (-5.1, 24.35, -9.9), (-3.5, 25.8, -8.3), 62)
def jarres_ogresse():
    L = ((-5.22, 24.75, 1.55, "poterie_jarre", 11, 0), (-5.05, 24.12, 1.75, "terre_cuite", 12, 1), (-4.55, 23.80, 1.25, "poterie_jarre", 14, 0)); out = []
    for k, (x, y, s, t, g, p) in enumerate(L):
        q = ax.pansue(s, t, g) if p else ax.amphore(s, t, g); out.append(Piece("jarre_ogresse_%d" % (k + 1), poser([alleger(o, 1500) for o in q], M=Tr(x, y, gE(x, y) - .02) @ Rz(g) @ Rx(.05 * (-1) ** k)), "libre", masse=9 * s, **TERRE_))
    return out


@objet_e((-1.75, 26.75, -8.8), (-2.75, 25.65, -10.1), (-1.9, 27.2, -8.2), 58, fond=("chaudron",))
def refus_os():
    """What is left of the meals, thrown round the pot; the heap under the broken silo is mixed with grain."""
    r = random.Random(43); A = Amas(); x0, y0 = SILOS[1][0], SILOS[1][1]
    for k in range(58):
        if k < 34: x, y = r.gauss(x0 - .05, .34), r.gauss(y0 - .05, .30); tas = .14 * math.exp(-(math.hypot(x - x0, y - y0) / .32) ** 2)
        else: a = r.uniform(-2.2, 1.9); q = r.uniform(.78, 1.25); x, y = CX + math.cos(a) * q, CY + math.sin(a) * q; tas = 0
        l = r.choice(("femur_casse", "tibia_casse", "femur", "humerus", "radius", "tibia_loin", "vertebre", "vertebre", "cote3", "cote7", "omoplate")); z = gE(x, y) + tas; an = r.uniform(0, 6.28)
        if l == "vertebre": A.os(l, Tr(x, y, z + .016) @ Rz(an) @ Rx(r.uniform(-1.6, 1.6)))
        elif l.startswith("cote"): A.os(l, Tr(x, y, z + .010) @ Rz(an) @ Rx(-1.45 + r.uniform(-.1, .1)) @ Tr(0, 0, .04))
        elif l == "omoplate": A.os(l, Tr(x, y, z + .022) @ Rz(an) @ Rx(-1.5))
        else:
            ll = dict(femur_casse=.27, tibia_casse=.19, femur=.43, humerus=.31, radius=.235, tibia_loin=.36)[l]; e = (math.cos(an) * ll / 2, math.sin(an) * ll / 2); m = .012 if l in ("radius", "humerus") else .021; A.os(l, aligne((x - e[0], y - e[1], gE(x - e[0], y - e[1]) + m + tas * .8), (x + e[0], y + e[1], gE(x + e[0], y + e[1]) + m + tas), r.uniform(0, 6)))
    for x, y, an, c in ((x0 + .30, y0 + .22, .6, 0), (x0 - .36, y0 + .10, 3.6, 1), (CX + .95, CY - .55, 2.2, 0)): A.os("crane%d_moyen" % c, Tr(x, y, gE(x, y) + .034 + (.03 if c else .02)) @ Rz(an) @ Ry(r.uniform(-.5, .5)))
    e = lambda a, b: .13 * np.exp(-(np.hypot(a - x0, b - y0) / .30) ** 1.7) + .016 * np.exp(-(np.hypot(a - x0, b - y0) / .55) ** 3); return [Piece("refus_os", [A.objet()], note="restes de repas", **OSS), Piece("grain_effondre", monceau(x0, y0, .92, e, "orge_moisie", -8.7, graine=4), son="grain", note="tombé du silo crevé, juste au-dessus")]


if __name__ == "__main__":
    principal()
