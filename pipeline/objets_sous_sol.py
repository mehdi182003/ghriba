"""The basement under the old house, for Unreal: the hollow cut into floors, walls and ceilings, then what is in it. One .glb per part, one picture per prop.

usage: objets_sous_sol.py [name ...] [--image] [--res=1000x750] [--spp=24]
       objets_sous_sol.py name --cam=x,y,z --cible=x,y,z --angle=60       look at the delivered files
Needs build/caverne.npz (python pipeline/caverne.py).
"""
import textures_sous_sol                                                       # registers the scales of its materials
from rustique import *
import atelier, caverne
from caverne import vide, fil, ESCALIER, GALERIE, DESCENTE, B, D, E, SILOS, PILIERS
from champ import noise as br, ss
from textures_maison import TAILLE_M

SIZE.update(TAILLE_M); atelier.SIZE.update(TAILLE_M)
atelier.DECOUPES = atelier.DECOUPES + ("mains_roche",)
lieu("sous_sol")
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


def decouper(cible=172000):
    d = np.load(caverne.CACHE); caverne._L = [tuple(q) for q in d["lampes"]]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; V0, T0 = d["v"], d["t"]; _, lab = connected_components(coo_matrix((np.ones(len(T0) * 2), (np.r_[T0[:, 0], T0[:, 1]], np.r_[T0[:, 1], T0[:, 2]])), (len(V0), len(V0))), directed=False); T0 = T0[lab[T0[:, 0]] == np.bincount(lab[T0[:, 0]]).argmax()]
    me = bpy.data.meshes.new("g"); me.from_pydata(V0.astype(float).tolist(), [], T0.tolist()); o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / len(d["t"]); apply(o); me = o.data; me.validate(); me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); e = .012; n = np.stack([vide(*(v + a).T)[0] - vide(*(v - a).T)[0] for a in np.eye(3) * e], 1); n = -n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    c = v[t].mean(1); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); s = np.sign((fn * n[t].mean(1)).sum(1)); print("sens", (s > 0).mean()); t = t if (s > 0).mean() > .5 else t[:, ::-1]; fn = fn * (1 if (s > 0).mean() > .5 else -1); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; zone = vide(*c.T)[1]; nz = fn[:, 2]; ng = n[t].mean(1)[:, 2]
    genre = np.where(ng > .55, 0, np.where(ng < -.50, 2, 1)); esc = np.isin(zone, (0, 4)); genre[esc & (nz > -.2)] = np.where(sol_marche(c[esc & (nz > -.2)], zone[esc & (nz > -.2)]), 0, genre[esc & (nz > -.2)])
    q = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); f = np.tile(np.arange(len(t)), 3); k = np.lexsort((q[:, 1], q[:, 0])); q, f = q[k], f[k]; p = np.nonzero((q[1:] == q[:-1]).all(1))[0]; a, b = f[p], f[p + 1]                                       # islands of one kind inside another take the kind around them
    for tab in (zone, genre):
        for _ in range(9):
            h = np.zeros((len(t), 6)); np.add.at(h, (a, tab[b]), 1); np.add.at(h, (b, tab[a]), 1); h[np.arange(len(t)), tab] += .9; tab[:] = h.argmax(1)
    np.savez(GROTTE, v=v, t=t, n=n, zone=zone, genre=genre); bpy.data.objects.remove(o)


def sol_marche(c, zone):
    """Risers belong to the stairs, not to the walls."""
    out = np.zeros(len(c), bool)
    for k, P in ((0, ESCALIER), (4, DESCENTE)):
        m = zone == k; d, _, _, z, w, _ = fil(c[m, 0], c[m, 1], P, caverne.RISER if k == 0 else .22); out[m] = (c[m, 2] < z + .24) & (d < w * .93)
    return out


def derouler(p, zone, genre):
    """Texture coordinates in metres: along the passages, round the rooms, flat on floors and ceilings."""
    x, y, z = p.T
    if genre != 1:
        if zone in (0, 4) and genre == 0:                                       # treads and risers unrolled in one go
            d, c, s, *_ = fil(x, y, ESCALIER if zone == 0 else DESCENTE); return np.stack([d * c, s * .8 - z * .9], 1)
        return np.stack([x, y], 1)
    if zone in (0, 2, 4):
        P = {0: ESCALIER, 2: GALERIE, 4: DESCENTE}[zone]; d, c, s, zf, w, h = fil(x, y, P); return np.stack([s * c + 1000 * 0, z + np.where(c > 0, 0, 1.3)], 1)
    q = {1: B, 3: D, 5: E}[zone]; r = np.mean(q["r"]); a = np.arctan2(y - q["c"][1], x - q["c"][0]); return np.stack([a * r, z], 1)


def sans_etirer(v, i, q, zone, genre, seuil=1.75):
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
    for _ in range(14):                                                         # neighbours agree, so that the seams are few
        h = np.zeros_like(cout); np.add.at(h, (A_, best[B_]), 1); np.add.at(h, (B_, best[A_]), 1); best = (cout - .9 * h).argmin(1)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for mini in (8, 24, 60):                                                    # small patches melt into the one around them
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
            c = v[i].mean(1); cc = fil(c[:, 0].astype(float), c[:, 1].astype(float), {0: ESCALIER, 2: GALERIE, 4: DESCENTE}[zone])[1]; w = v[i].reshape(-1, 3).astype(float); s = fil(w[:, 0], w[:, 1], {0: ESCALIER, 2: GALERIE, 4: DESCENTE}[zone])[2].reshape(-1, 3); q = np.stack([s * cc[:, None], w[:, 2].reshape(-1, 3) + np.where(cc > 0, 0, 1.3)[:, None]], 2) / SIZE[mat]
    q = sans_etirer(v, i, q * SIZE[mat], zone, genre) / SIZE[mat]
    o = make("coque", v.astype(float), i.tolist(), mat, True); lay = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", q.astype(np.float32).ravel()); o["uv"] = 1; o.data.polygons.foreach_set("use_smooth", [True] * len(i)); fn = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; c = n[i].reshape(-1, 3).copy(); fn = np.repeat(fn, 3, 0); dur = (c * fn).sum(1) < .45; c[dur] = fn[dur]; o.data.normals_split_custom_set(c.tolist()); return o      # real edges stay sharp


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


if __name__ == "__main__":
    principal()
