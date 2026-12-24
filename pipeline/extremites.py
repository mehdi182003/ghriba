"""Teryel's shins and feet, her nails, her mouth: thinned out, unwrapped, and painted instead of coloured by vertex.

`python pipeline/extremites.py [vite] [pieds] [ongles] [bouche]` writes teryel_pied, teryel_ongles, teryel_bouche and keeps the unwrapped parts in build/extremites_*.npz.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import visage
from champ import noise, cells, ss, mix, creases, Peau, F
from peau_v2 import A, chair, reseau, finir

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build")
CACHE = lambda n: os.path.join(DIR, "extremites_%s.npz" % n)


# ---------------------------------------------------------------- tools
def deplier(v, f, cible, extra=None, angle=62, marge=.006):
    """Decimates to `cible` triangles, unwraps. Returns (v, triangles, uv per corner, extra per vertex, from the nearest original points)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("m"); me.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in f]); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); me.calc_loop_triangles(); n = len(me.loop_triangles)
    m = o.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
    if cible < n:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / n; bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=np.radians(angle), island_margin=marge, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT"); me = o.data
    w = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", w); w = w.reshape(-1, 3); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", t); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", u); e = None
    if extra is not None:
        d, i = cKDTree(v).query(w, 3); q = 1 / (d + 1e-6); q /= q.sum(1, keepdims=True); e = (extra[i] * q[..., None]).sum(1).astype(F)
    return w, t.reshape(-1, 3), u.reshape(-1, 3, 2), e


def ciel(v, f, dist, n=28, autres=None):
    """Open share of the hemisphere above every vertex."""
    t = BVHTree.FromPolygons(v.tolist(), f.tolist()); f = np.asarray(f); N = visage.normals(v, np.c_[f, f[:, 2]] if f.shape[1] == 3 else f); rg = np.random.default_rng(1); d = rg.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.zeros(len(v), F)
    for i in range(len(v)):
        p, m = v[i] + N[i] * dist * .012, N[i]; c = 0
        for q in d:
            q = q if q @ m > 0 else -q; c += t.ray_cast(Vector(p), Vector(q + m * .25), dist)[0] is None
        o[i] = c / n
    return o


def toile(v, f, uv, n, extra):
    q = np.c_[f, f[:, 2]]; return Peau(uv[:, [0, 1, 2, 2]], q, v.astype(F), v.astype(F), n, extra.astype(F))


# ---------------------------------------------------------------- feet
ORTEILS = [((.1075, -.155, .0165), .0068), ((.1285, -.1475, .0105), .0043), ((.1415, -.1365, .0110), .0041), ((.1510, -.1235, .0110), .0039), ((.1600, -.1110, .0100), .0042)]


def allonger(P):
    """Long toes that grip: stretched past the ball of the foot, raised at the joint."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; bas = 1 - ss(z, .06, .10); t = np.clip((-y - .085 + .55 * (x - .107)) / .055, 0, 1.2) * bas; Q = P.copy(); Q[:, 1] -= .026 * t; Q[:, 0] += np.sign(P[:, 0]) * (x - .125) * .16 * t; Q[:, 2] += .0065 * np.exp(-((t - .48) / .20) ** 2) * ss(z, .008, .020) * bas - .0010 * t; Q[:, 2] = np.maximum(Q[:, 2], .0015); return Q


def genoux(P, f, W, bones):
    """Bare knees of someone who has not eaten for years: kneecap, the two heads of the bones, cords behind, hollows in the thigh. The two legs are parted at the top."""
    f = np.asarray(f); f = f[~((np.abs(P[f][:, :, 0]) < .026) | (P[f][:, :, 2] > .90)).any(1)]; u, i = np.unique(f, return_inverse=True); P, W, f = P[u].astype(np.float64), W[u], i.reshape(-1, f.shape[1]); N = visage.normals(P.astype(F), f if f.shape[1] == 4 else np.c_[f, f[:, 2]]).astype(np.float64); d = np.zeros(len(P))
    g = lambda c, r: np.exp(-(((P - c) / r) ** 2).sum(1))
    for s, c in ((1, "L"), (-1, "R")):
        k = np.array(bones["shin" + c][0], float); h = np.array(bones["thigh" + c][0], float); m = np.sign(P[:, 0]) == s; av = np.clip(-N[:, 1], 0, 1); ar = np.clip(N[:, 1], 0, 1); lat = np.clip(np.abs(N[:, 0]), 0, 1); y = P[:, 2]
        d += m * (av * (.0085 * g(k + [0, -.035, .012], [.019, .06, .022]) - .0050 * g(k + [0, -.035, .055], [.030, .06, .020]) + .0050 * g(k + [0, -.035, -.050], [.013, .06, .016])) + lat * (.0060 * g(k + [0, 0, .010], [.09, .030, .020]) + .0045 * g(k + [0, 0, -.034], [.09, .028, .016])) + ar * (.0055 * (g(k + [.020 * s, .035, .02], [.0075, .06, .05]) + g(k + [-.020 * s, .035, .02], [.0075, .06, .05])) - .0060 * g(k + [0, .035, .015], [.012, .06, .035])))
        t = (h[2] - y) / (h[2] - k[2]); th = np.arctan2(P[:, 1] - np.interp(y, [k[2], h[2]], [k[1], h[1]]), (P[:, 0] - np.interp(y, [k[2], h[2]], [k[0], h[0]])) * s); d += m * np.exp(-((t - .50) / .26) ** 2) * (-.0085 * np.exp(-((th - .15) / .55) ** 2) - .0075 * np.exp(-((np.abs(th) - 2.9) / .45) ** 2) + .0030 * np.exp(-((th + 1.45) / .30) ** 2))
    return (P + N * d[:, None]).astype(F), f, W


def pieds(bones, n, haut=.60, cible=26000, cache="pieds", nom="teryel_pied"):
    import corps
    P, f, _, noms, W = corps.jambes(bones, haut); P = allonger(P)
    if haut > .7:
        P, f, W = genoux(P, f, W, bones)
    v, t, uv, W = deplier(P, f, cible, W); occ = ciel(v, t, .05); np.savez_compressed(CACHE(cache), v=v, f=t, uv=uv, W=W, noms=np.array(noms)); c = toile(v, t, uv, n, occ[:, None]); r = c.rest; o = c.extra[:, 0]
    x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]; n1, n2, n3 = noise(r, 34, 501, 4), noise(r, 95, 502, 4), noise(r, 300, 503, 3); pied = 1 - ss(z, .07, .11); plante = 1 - ss(z, .004, .016); talon = ss(y, .012, .045) * (1 - ss(z, .030, .052)); doigt = np.clip((-y - .098 + .55 * (x - .107)) / .05, 0, 1) * pied
    col = np.broadcast_to(A(.225, .178, .135), (len(r), 3)).copy(); mix(col, .5 + .6 * n1, (.165, .138, .112)); mix(col, ss(n2, .1, .9) * .45, (.290, .220, .155))
    f1, f2, _ = cells(r, (900, 900, 700), 1); h = -np.exp(-((f2 - f1) / .20) ** 2) * .000060; f1, f2, _ = cells(r, 430, 5); h -= np.exp(-((f2 - f1) / .16) ** 2) * .000060; h += noise(r, 420, 34, 3) * .00005; pl = creases(-y * .8 + z * .6 + noise(r, 90, 504, 3) * .0030, .0030, .28, 31); h += pl * ss(noise(r, 60, 505, 2), -.4, .4) * .00022 * np.maximum(pied * .7, doigt); h = h.astype(F); ro = np.full(len(r), .62, F) + n3 * .05
    dos = ss(z, .012, .030) * (1 - doigt * .7); col, h, ro = chair(r, col, h, ro, (1 - doigt * .6).astype(F), dos.astype(F), n2, 1.2, 1.1); v1 = reseau(r, (40, 40, 22), 510, .10, .9) * dos; h += (np.sqrt(v1) * .00045).astype(F); mix(col, v1 * .45, (.060, .064, .080))
    fe = np.clip(reseau(r, (150, 150, 70), 520, .085, .6) * talon * 1.6 + reseau(r, (240, 240, 150), 525, .08, .6) * pied * (1 - dos) * .7, 0, 1); h -= fe * .0011; corne = np.clip(talon + plante * .8, 0, 1); mix(col, corne * .55 * (.7 + .4 * n2), (.300, .235, .150)); mix(col, fe * .95, (.030, .012, .009))                                   # horny heels, split to the blood
    mix(col, doigt * (.85 + .4 * n1), (.026, .015, .012)); mix(col, doigt * ss(n3, .2, .9) * .4, (.095, .045, .028))                                                                  # henna and frostbite
    cav, cav2 = c.cavity(h * 1e3, .5), c.cavity(h * 1e3, 1.8); voile = pied * np.clip(.62 + .5 * n1 + .35 * n2, 0, 1) * (1 - .35 * np.clip(cav2 * 4, 0, 1)); mix(col, voile * .80, (.058, .043, .031)); boue = np.clip(ss(.036 - z + .016 * n1 + .012 * n2, .0, .024) * .95 + ss(n1 + .5 * n2, -.2, .6) * .70 * (1 - ss(z, .10, .40)) + (1 - ss(o, .30, .75)) * .8, 0, 1); croute = boue * ss(n2 + .6 * n3, -.35, .45); mix(col, boue * .78, (.046, .033, .023)); mix(col, croute * .50, (.092, .070, .050)); f1, f2, _ = cells(r + (n3 * .0009)[:, None], 210, 530); cr = np.exp(-((f2 - f1) / .07) ** 2) * croute; h += croute * .00055 - cr * .00065; mix(col, cr * .7, (.020, .014, .011)); ro += croute * .22   # mud dried and cracked
    mix(col, np.clip(-cav * 8, 0, 1) * .55, (.022, .016, .013)); mix(col, np.clip(cav * 5 - .1, 0, 1) * .20, (.290, .230, .165)); og = (1 - ss(o, .15, .75)); col *= (1 - .55 * og)[:, None]; ro = np.where(doigt > .5, ro - .06, ro); finir(c, nom, col, h, np.clip(.35 + .75 * o, 0, 1) * (1 - .3 * np.clip(-cav2 * 3, 0, 1)), ro, n, 1.2)


# ---------------------------------------------------------------- nails
def ongle(tree, bout, d, dors, larg, L, g, courbe, pris=.0095):
    """One overgrown nail, 0.6 mm thick, rooted in the finger. Column of the sheet from the seed g, V along the nail (0 root, 1 tip)."""
    rg = np.random.default_rng(g); d = d / np.linalg.norm(d); dors = dors - d * (dors @ d); dors /= np.linalg.norm(dors); cote = np.cross(d, dors); nu, nv = 6, 13; dessus, L = [], L + pris; last = .003; casse = rg.uniform(-1, 1, nu + 1) * .0022; tor = rg.normal(0, .5); der = rg.normal(0, .12); s0 = pris / L
    for j in range(nv + 1):
        t = j / nv; s = -pris + L * t; h = tree.ray_cast(Vector(bout + d * s + dors * .03), Vector(-dors), .04); lib = max(0, t - s0) / (1 - s0)
        if h[0] is not None and t < s0 + .06:
            last = (np.array(h[0]) - (bout + d * s)) @ dors + .00025
        c = bout + d * s + dors * (last - courbe * lib ** 2 * L) + cote * der * lib ** 2 * L; w = larg * (1 + .10 * lib) * (1 - .62 * max(0, (lib - .25) / .75) ** 1.7); a = tor * lib ** 1.5; cc = cote * np.cos(a) + dors * np.sin(a); dd = dors * np.cos(a) - cote * np.sin(a)
        for i in range(nu + 1):
            q = i / nu * 2 - 1; dessus.append(c + cc * q * w - dd * (.42 * w * q * q * (1 + .5 * lib)) + d * casse[i] * lib ** 6 + dd * .00010 * np.sin(i * 2.4 + g))
    V = np.array(dessus); R = V.reshape(nv + 1, nu + 1, 3); du = np.gradient(R, axis=1); dv = np.gradient(R, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; N *= np.sign((N[0, nu // 2] @ dors)); ep = .00065 * (1 - .4 * np.linspace(0, 1, nv + 1) ** 3)[:, None, None]; V = np.vstack([V, (R - N * ep).reshape(-1, 3)]); k = (nv + 1) * (nu + 1); I = lambda j, i, b=0: j * (nu + 1) + i + b * k
    sens = np.dot(np.cross(R[0, 1] - R[0, 0], R[1, 0] - R[0, 0]), dors) > 0; fc, uv = [], []; col = g % 4; U = lambda j, i: ((col + .06 + .88 * i / nu) / 4, j / nv * .96 + .02)
    def face(q):
        q = q if sens else q[::-1]; fc.append([a for a, _ in q]); uv.append([b for _, b in q])
    for j in range(nv):
        for i in range(nu):
            face([(I(j, i), U(j, i)), (I(j, i + 1), U(j, i + 1)), (I(j + 1, i + 1), U(j + 1, i + 1)), (I(j + 1, i), U(j + 1, i))]); face([(I(j, i, 1), U(j, i)), (I(j + 1, i, 1), U(j + 1, i)), (I(j + 1, i + 1, 1), U(j + 1, i + 1)), (I(j, i + 1, 1), U(j, i + 1))])
        for i, o in ((0, 1), (nu, -1)):
            q = [(I(j, i), U(j, i)), (I(j + 1, i), U(j + 1, i)), (I(j + 1, i, 1), U(j + 1, i)), (I(j, i, 1), U(j, i))]; face(q if o > 0 else q[::-1])
    for i in range(nu):
        face([(I(nv, i), U(nv, i)), (I(nv, i + 1), U(nv, i + 1)), (I(nv, i + 1, 1), U(nv, i + 1)), (I(nv, i, 1), U(nv, i))])
    return V.astype(F), fc, uv


def griffes(P, f, bones, n):
    """Nails of one hand: [(bone, mesh)]."""
    s = 1 if n == "L" else -1; tree = BVHTree.FromPolygons(P.tolist(), f.tolist()); out = []; rg = np.random.default_rng(31 if s > 0 else 32); casses = {("f12", 1), ("f32", -1)}
    for k in ["f%d2" % i for i in range(4)] + ["t1"]:
        a, b = (np.array(q, float) for q in bones[k + n][:2]); d = (b - a) / np.linalg.norm(b - a); dors = np.array([s, 0, 0.]) if k[0] == "f" else np.array([s * .75, -.65, .1]); L = rg.uniform(.030, .046) * (.24 if (k, s) in casses else 1) * (.85 if k == "t1" else 1); out.append((k + n, ongle(tree, b, d, dors, .0053 if k == "t1" else .0045, L, int(rg.integers(0, 999)), rg.uniform(.16, .34))))
    return out


def ongles_pieds(P, f):
    tree = BVHTree.FromPolygons(P.tolist(), f.tolist()); out = []; rg = np.random.default_rng(33)
    for s, n in ((1, "L"), (-1, "R")):
        for i, (b, w) in enumerate(ORTEILS):
            q = allonger(np.array([b], F))[0].astype(float); q[2] = b[2]; q[1] += .004; d = q - np.array([.112 + .010 * i, .02, .012]); d[2] = -.018; d /= np.linalg.norm(d); m = np.array([s, 1, 1.]); L = rg.uniform(.010, .021) * (1.15 if i == 0 else 1) * (.3 if (i, s) == (2, 1) else 1); out.append(("foot" + n, ongle(tree, q * m, d * m, np.array([0, 0, 1.]), w, L, int(rg.integers(0, 999)), rg.uniform(.25, .5), .009 if i == 0 else .0065)))
    return out


def peindre_ongles(n=1024):
    y, x = np.mgrid[0:n, 0:n].astype(F); w = n // 4; k = (x // w).astype(int); u = (x % w + .5) / w - .5; v = (y + .5) / n; r = np.stack([u * .010 + k * .07, v * .045, k * .31], -1).reshape(-1, 3).astype(F); U, V, K = u.ravel(), v.ravel(), k.ravel(); st = noise(r, (1500, 50, 1), 601, 3); n1, n2 = noise(r, 130, 602, 4), noise(r, 420, 603, 3); lit = 1 - ss(V + .05 * n1 + .10 * U * U * 4, .20, .34); bout = ss(V + .05 * n2, .70, .98)
    c = np.broadcast_to(A(.230, .165, .088), (n * n, 3)).copy(); mix(c, .5 + .6 * n1, (.150, .098, .050)); mix(c, ss(st, -.1, .7) * .6, (.075, .045, .026)); mix(c, lit * .9, (.046, .017, .014)); mix(c, lit * ss(n1, -.1, .5) * .8, (.022, .010, .012)); mix(c, bout * .8, (.028, .019, .014)); mix(c, ss(np.abs(U), .34, .5) * .75, (.026, .017, .013)); mix(c, (1 - ss(V, .0, .07)) * .9, (.020, .013, .011)); f1, _, i = cells(r, 420, 604); mix(c, (1 - ss(f1, .1, .35)) * (i > .86) * .5, (.36, .30, .20)); fe = np.exp(-(noise(r, (420, 60, 1), 605, 3) / .025) ** 2) * ss(V, .35, .8); mix(c, fe * .85, (.018, .012, .010))
    h = (st * .00006 + creases(V * .045 + n1 * .0008, .0021, .4, 7) * .00006 - fe * .00016).reshape(n, n); from make_textures import normal_from_height; from PIL import Image; from visage import TEX; from champ import srgb; p = TEX + "teryel_ongles"; im = lambda a: Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)); im(srgb(c).reshape(n, n, 3)).save(p + "_albedo.webp", quality=93, method=4); Image.fromarray(((normal_from_height(h[::-1], .040, 1.0) * .5 + .5).clip(0, 1) * 255 + .5).astype(np.uint8)).save(p + "_normal.webp", quality=94, method=4); ro = np.clip(.40 + .10 * n1 + bout * .25 + fe * .3 + lit * .05, 0, 1); im(np.stack([np.ones(n * n), ro, ro * 0], -1).reshape(n, n, 3)).save(p + "_orm.webp", quality=90, method=4); print("ok teryel_ongles", flush=True)


# ---------------------------------------------------------------- mouth
def bouche(n):
    """Gums, tongue and teeth, one sheet, split between skull and jaw."""
    V, T, C, G, M = [], [], [], [], []; k = 0
    for v, fc, col, bas, genre in visage.dents():
        d = genre == "dent"; vt, ft, _, _ = lisse(v, fc); q, i = cKDTree(v).query(vt); V.append(vt); T += [[a + k for a in t] for t in ft]; C.append(col[i]); G.append(np.full(len(vt), float(d))); M.append(np.full(len(vt), float(bas))); k += len(vt)
    V = np.vstack(V); X = np.hstack([np.vstack(C), np.concatenate(G)[:, None], np.concatenate(M)[:, None]]).astype(F); lot = []; tri = np.array([[t[0], t[i], t[i + 1]] for t in T for i in range(1, len(t) - 1)]); dt = X[tri[:, 0], 3] > .5
    for g, cible in ((True, 7000), (False, 5000)):
        q = tri[dt == g]; u, i = np.unique(q, return_inverse=True); lot.append((V[u], i.reshape(-1, 3), X[u], cible))
    vs, ts, us, es, k = [], [], [], [], 0
    for m, (v, t, x, cible) in enumerate(lot):
        a, b, u, e = deplier(v, t, cible, x, 66, .004); u = u * [.5 if m else .5, 1] + [.5 * m, 0]; vs.append(a); ts.append(b + k); us.append(u); es.append(e); k += len(a)
    v, t, uv, e = np.vstack(vs), np.vstack(ts), np.vstack(us).astype(F), np.vstack(es); occ = ciel(v, t, .012, 24); np.savez_compressed(CACHE("bouche"), v=v, f=t, uv=uv, bas=e[:, 4] > .5); c = toile(v, t, uv, n, np.hstack([e[:, :4], occ[:, None]])); r = c.rest; col, d, o = c.extra[:, :3].copy(), c.extra[:, 3], c.extra[:, 4]; n1, n2, n3 = noise(r, 260, 701, 4), noise(r, 700, 702, 4), noise(r, 1800, 703, 3)
    st = noise(r, (1900, 1900, 220), 704, 3); mix(col, d * ss(st, .0, .7) * .45, (.115, .064, .034)); mix(col, d * ss(n1, .15, .7) * .6, (.060, .030, .018)); fe = np.exp(-(noise(r, (900, 900, 160), 705, 3) / .030) ** 2) * d; mix(col, fe * .8, (.022, .012, .009)); ta = d * (1 - ss(o, .30, .72)); mix(col, ta * (.6 + .5 * n2), (.120, .082, .036)); mix(col, d * (1 - ss(o, .10, .40)) * .8, (.020, .009, .007)); g = 1 - d; mix(col, g * ss(n1, .0, .6) * .6, (.060, .012, .018)); mix(col, g * ss(n2, .2, .8) * .5, (.200, .070, .060)); f1, f2, _ = cells(r, 1700, 706); pa = np.exp(-(f1 / .30) ** 2) * g
    sang = ss(noise(r, 150, 707, 3) + (1 - o) * .5, .25, .65); mix(col, sang * .70, (.050, .006, .005)); h = (n2 * .00005 + st * .00004 * d - fe * .00010 + pa * .00010 * g + n3 * .00002).astype(F); ro = d * (.34 + .16 * n1 + ta * .25) + g * (.20 + .07 * n2) - sang * .08; finir(c, "teryel_bouche", col, h, np.clip(.25 + .85 * o, 0, 1), ro, n, 1.0)


def lisse(v, fc):
    """One level of subdivision, like the first version had."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("d"); me.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in fc]); o = bpy.data.objects.new("d", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; bpy.ops.object.modifier_apply(modifier="s"); me = o.data; return np.array([q.co for q in me.vertices], F), [list(p.vertices) for p in me.polygons], None, None


if __name__ == "__main__":
    from teryel import BONES
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 1024 if "vite" in sys.argv else 2048; tout = not {"pieds", "ongles", "bouche"} & set(sys.argv)
    if tout or "ongles" in sys.argv:
        peindre_ongles()
    if tout or "bouche" in sys.argv:
        bouche(1024)
    if tout or "pieds" in sys.argv:
        pieds(BONES, n)
