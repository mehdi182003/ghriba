"""The forest of Akfadou and the front of the ogress's cave, for Unreal: ground, path, stream, cliff, cave. Goes with objets_grotte.py (doors, chamber, what hangs and lies there).

usage: objets_foret.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_foret.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
A place of its own: metres, Z up, origin at the foot of the middle door, cliff towards +y, the path arrives from -y. The clearing is flat, at z = 0.
Trees are not in these files: they are repeated from arbres/, see arbres/poses.json (group semis_foret).
"""
from objets_source import *
from objets_jardin import Feuillage
from objets_rue import bloc
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import textures_foret
from textures_foret import TAILLE_M as T_FORET
from semis import Semis

AVANT = set(ATELIER)
SIZE.update(T_FORET)
WOOD.update({"bois_pourri"})
lieu("foret")
BUDGET.update(foret_terrain=17000, foret_sentier=11000)
SENTIER = [(-7, -66, -5.65), (-6, -56, -5.45), (-1, -49, -5.0), (3.2, -42.6, -4.62), (4.6, -35, -3.75), (1, -28, -2.6), (-4, -22.5, -1.55), (-3.5, -16, -.62), (-.4, -10.5, -.04), (0, -3, 0)]      # where the player walks
GUE = (3.2, -42.6)                                              # the footbridge
CLAIR = (0, -5.4, 7.2, 5.9)                                     # clearing: centre, radii
BOUCHE = (3.25, 2.78, .088)                                     # mouth of the cave: half width, height, how fast it comes down sideways
rampe = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
_S = {}


def sentier():
    """Points of the path every 20 cm, a tree to find the nearest, distance walked."""
    if "P" not in _S:
        P = np.array([tuple(p) for p in spline(SENTIER, 30)]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.arange(0, L[-1], .2); P = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1); P[:, 2] = gaussian_filter1d(P[:, 2], 12, mode="nearest"); _S["P"] = P, cKDTree(P[:, :2]), s
    return _S["P"]


def loin(x, y):
    """Distance to where the player can stand."""
    d = sentier()[1].query(np.stack([np.ravel(x), np.ravel(y)], 1))[0].reshape(np.shape(x)); e = np.hypot((np.asarray(x) - CLAIR[0]) / CLAIR[2], (np.asarray(y) - CLAIR[1]) / CLAIR[3]); return np.minimum(d, np.maximum(0, e - 1) * 6.4)


bed = lambda x: GUE[1] + .9 - .16 * (np.asarray(x, float) - GUE[0]) + .9 * np.sin((np.asarray(x, float) - 3) * .23) - .9 * np.sin(.2 * .23)      # line of the stream, runs to +x
lit_z = lambda x: -5.98 - .055 * (np.asarray(x, float) - GUE[0]) - .10 * np.sin(np.asarray(x, float) * .9)       # its bed
front = lambda x: -.42 - .0125 * np.minimum(np.abs(np.asarray(x, float)), 16) ** 2                         # foot of the cliff
haut_f = lambda x: 7.7 - 3.0 * rampe((np.abs(np.asarray(x, float)) - 9) / 12)


def ter(x, y):
    """The ground, everywhere: a hollow way up through the wood, a stream across it, then the clearing under the cliff."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); sh = x.shape; P, T, s = sentier(); d, i = T.query(np.stack([x.ravel(), y.ravel()], 1)); d = d.reshape(sh); yc = np.clip(y, -66, -3); K = np.array(SENTIER); Ps = P[np.argsort(P[:, 1])]; xp, zp = np.interp(yc, Ps[:, 1], Ps[:, 0]), np.interp(y, np.r_[-100, Ps[:, 1]], np.r_[-7.0, Ps[:, 2]]); u = x - gaussian_dir(xp)
    g, dr = np.maximum(0, -u - 1.0), np.maximum(0, u - 1.0); am = rampe((y + 20) / 12); z = zp + 10.5 * (1 - np.exp(-g / 27)) + (1 - am) * -6.0 * (1 - np.exp(-dr / 24)) + am * 5.0 * (1 - np.exp(-np.maximum(0, dr - 4) / 13))
    n = .42 * vn(x, y, .16, 3) + .20 * vn(x, y, .42, 5) + .075 * vn(x, y, 1.25, 7); z = z + n * rampe((d - .8) / 3.0) + .018 * vn(x, y, 3.2, 9); q = rampe((d - .9) / 1.6); z = P[i.reshape(sh), 2] * (1 - q) + z * q
    e = np.hypot((x - CLAIR[0]) / CLAIR[2], (y - CLAIR[1]) / CLAIR[3]); k = 1 - rampe((e - .92) / .34); z = z * (1 - k) + k * (.035 * vn(x, y, .9, 11) + .014 * vn(x, y, 2.8, 12))
    b = np.abs(y - bed(x)); w = np.exp(-(b / 1.55) ** 4) * .55 + np.exp(-(b / 2.7) ** 2) * .45; z = np.minimum(z, z * (1 - w) + (lit_z(x) - .02 * vn(x, y, 2.0, 13)) * w)
    ff = front(x); la = .75 + 6.5 * rampe((np.abs(x) - 9.5) / 9); m = rampe((y - ff - .85) / la); return z * (1 - m) + (haut_f(x) + .20 * np.maximum(0, y - ff) + n * 1.2) * m


def gaussian_dir(v):
    return v


t1 = lambda x, y: float(ter(np.array([[x]]), np.array([[y]]))[0, 0])


def normale(x, y, e=.12):
    return Vector((t1(x - e, y) - t1(x + e, y), t1(x, y - e) - t1(x, y + e), 2 * e)).normalized()


# ------------------------------------------------------------------ ground
def progress(a, b, n, k=1.5):
    return [round(a + (b - a) * (i / n) ** k, 3) for i in range(1, n + 1)]


@objet((-52, -92, -20), (52, 48, 26), (-4.2, -60, -3.6), (1, -46, -4.9), "lune", angle=62, expo=.9)
def foret_terrain():
    X = sorted(set(progress(-14, -48, 16) + list(np.round(np.linspace(-14, 14, 72), 3)) + progress(14, 48, 16))); Y = sorted(set(progress(-68, -88, 9) + list(np.round(np.linspace(-68, 2.4, 176), 3)) + progress(2.4, 44, 16)))
    trou = lambda x, y: abs(x) < 4.4 and -.30 < y < 1.75 or abs(x) < 9 and .55 < y - float(front(x)) < 1.62
    o = nappe("terrain", lambda x, y: ter(x, y) - .035 * (1 - rampe((sentier()[1].query(np.stack([x.ravel(), y.ravel()], 1))[0].reshape(x.shape) - .75) / .35)) * (y < -9), X, Y, "litiere_zeen", lambda x, y: not trou(x, y), 17000); return [Piece("foret_terrain", [talus_s(o)], son="feuilles", note="tout le bois, de l'arrivée au-dessus de la falaise ; le joueur reste sur le sentier et dans la clairière")]


@objet((-9, -67, -7), (7, -7, 1), (-5.9, -57.5, -3.8), (-1.5, -48.5, -4.9), "lune", angle=58, expo=.9, fond=("foret_terrain",))
def foret_sentier():
    """The path: beaten by goats and one pair of bare feet, hollowed, wet in its middle, its edges lost in the leaves."""
    P, T, s = sentier(); n = 16; o = []
    for a, b in ((-66, GUE[1] - 1.55), (GUE[1] + 1.65, -7.6)):
        I = [i for i in range(1, len(P) - 1) if a < P[i][1] < b]; V, UV = [], []
        for i in I:
            t = (P[i + 1] - P[i - 1])[:2]; t /= np.linalg.norm(t); m = np.array((-t[1], t[0])); la = 1.02 + .26 * noise.noise(Vector((s[i] * .32, 1.7, 0))) + .12 * noise.noise(Vector((s[i] * 1.3, 4.1, 0))); fin = min(1, (P[i][1] - a) / .8, (b - P[i][1]) / .8)
            for j in range(n + 1):
                u = j / n * 2 - 1; x, y = P[i][:2] + m * u * la; q = float(rampe((abs(u) - .55) / .35)); zt = t1(x, y); z = zt * 1.0 - .055 * math.exp(-(u * la / .42) ** 2) + .020 * noise.noise(Vector((x * 2.1, y * 2.1, 3))) + .010 * noise.noise(Vector((x * 6, y * 6, 5))); z = z * (1 - q) + q * (zt + .012 + .055 * noise.noise(Vector((x * 2.6, y * 2.6, 6))) + .025 * noise.noise(Vector((x * 8, y * 8, 2))) - .075 * max(0, abs(u) - .82) / .18); V.append((x, y, z - .05 * (1 - max(0, fin)))); UV.append((x / 2.0, y / 2.0))
        m_ = n + 1; F_ = [(a_ * m_ + j, (a_ + 1) * m_ + j, (a_ + 1) * m_ + j + 1, a_ * m_ + j + 1) for a_ in range(len(I) - 1) for j in range(n)]; q = make("chemin", V, F_, "sentier_foret", True, UV)
        if sum(p.normal.z for p in q.data.polygons) < 0:
            q.data.flip_normals()
        o.append(affiner(q, int(12000 * (b - a) / 58)))
    return [Piece("foret_sentier", o, son="boue", note="posé sur foret_terrain ; coupé par le ruisseau")]


# ------------------------------------------------------------------ cliff
def ouverture(x, z):
    """Outline of the mouth: a low arch. Negative inside."""
    a = np.abs(x + .10 * np.sin(z * 2.3)); return sunion(np.maximum(z - (BOUCHE[1] - BOUCHE[2] * a * a), a - BOUCHE[0]) + .0 * x, np.hypot((a - 2.55) / 1.1, (z - .9) / 1.2) * 1.0 - .82, .12) * .9


def roche_f(x, y, z):
    """Numidian sandstone: thick beds, one hollowed out above the mouth, joints, blocks gone."""
    x, y, z = np.broadcast_arrays(x, y, z); o_ = 0 * z; calme = 1 - .72 * np.exp(-(x / 5.0) ** 4 - ((z - 1.2) / 2.3) ** 4); s = front(x) + calme * (.62 * bruit(x, z * .8, o_ + 3, .28) + .30 * bruit(x + 9, z, o_, .75, 1) + .10 * bruit(x, z, o_ + 5, 2.1, 2))
    for k, (pente, pas_, am) in enumerate(((.055, 1.55, .34), (.075, .52, .105))):
        lit = (z + pente * x + .20 * bruit(x, z, o_ + 8 + k, .45, 1) + .05 * bruit(x, z, o_ + 11, 2, 2)) / pas_ + .35; n = np.floor(lit); q = lit - n; ha = np.abs(np.sin(n * 12.9898 + k * 7.7) * 43758.5453) % 1; m = .42 + .30 * ha + .5 * k; fx = x * m + ha * 9 + .30 * bruit(x, z, o_ + 2, .8, 3); b = np.floor(fx); hb = np.abs(np.sin(b * 78.233 + n * 37.719 + k) * 24634.6345) % 1; fx = fx - b
        s = s - am * calme * (.2 + .8 * hb) * smooth_(q, .0, .09) * (1 - .55 * smooth_(q, .60, 1.0)) * smooth_(np.minimum(fx, 1 - fx), 0, .045)
    s = s - .85 * smooth_(z, 2.7, 3.7) * (1 - .55 * smooth_(z, 5.6, 7.4)) - .35 * np.exp(-((z - 3.5) / .6) ** 2) + .55 * np.exp(-((z - 2.9 - .06 * x) / .34) ** 2) * smooth_(np.abs(x), 3.2, 5.0) * .8       # the roof that shelters the doors
    d = (s - y) * .80 + .030 * bruit(x, y, z, 5, 1) + .012 * bruit(x, y, z, 14, 2); top = haut_f(x) + .45 + .30 * bruit(x, y, o_, .6, 3); d = np.maximum(d, (z - top) * .9); return scut(d, np.maximum(ouverture(x, z) + .05 * bruit(x, y, z, 3, 2), y - 3), .10)


def pan_roche(nom, lo, hi, pas, tris, recul=0.0):
    f = (lambda x, y, z: roche_f(x, y - recul, z)) if recul else roche_f; fond_y = lambda x: front(x) + 2.0
    g = lambda x, y, z: np.maximum(f(x, y, z), np.maximum.reduce(np.broadcast_arrays(lo[0] - x, x - hi[0], y - fond_y(x), lo[2] - z, z - hi[2])))
    o = solide(g, (lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2]), pas, "gres_mousse", tris, "roche"); b = bmesh.new(); b.from_mesh(o.data); e = pas * .8
    bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.y > float(fond_y(v.co.x)) - e for v in q.verts) or all(v.co.z < lo[2] + e for v in q.verts) or all(v.co.x < lo[0] + e for v in q.verts) or all(v.co.x > hi[0] - e for v in q.verts) or all(v.co.z > hi[2] - e for v in q.verts)], context="FACES"); b.to_mesh(o.data); b.free(); deplier(o, (1, 0, 0), (0, 0, 1), "gres_mousse"); return o


VUE_F = dict(angle=66, expo=.9)


@objet((-5.4, -3.6, -.6), (5.4, 2.6, 4.9), (-1.2, -7.2, 1.65), (0, 0, 2.0), "lune", fond=("foret_terrain",), **VUE_F)
def falaise_milieu():
    """The rock round the mouth of the cave, and the ledge that hangs over the doors."""
    return [Piece("falaise_milieu", [pan_roche("m", (-5.3, -3.4, -.45), (5.3, 2.0, 4.8), .060, 24000)], son="pierre", note="bouche de la grotte : 6,5 m de large, 2,8 m de haut")]


@objet((-15.8, -6.4, -.9), (-5.0, 2.6, 9.2), (-3.0, -9.0, 1.65), (-9, -1.4, 3.2), "lune", fond=("foret_terrain", "falaise_milieu"), **VUE_F)
def falaise_gauche():
    return [Piece("falaise_gauche", [pan_roche("g", (-15.5, -6.0, -.8), (-5.1, 2.0, 9.0), .095, 13000, .03)], son="pierre")]


@objet((5.0, -6.4, -.9), (15.8, 2.6, 9.2), (3.0, -9.0, 1.65), (9, -1.4, 3.2), "lune", fond=("foret_terrain", "falaise_milieu"), **VUE_F)
def falaise_droite():
    return [Piece("falaise_droite", [pan_roche("d", (5.1, -6.0, -.8), (15.5, 2.0, 9.0), .095, 13000, .03)], son="pierre")]


@objet((-5.6, -4.4, 4.4), (5.6, 2.6, 9.4), (-1.0, -9.5, 1.65), (0, -1.0, 6.0), "lune", fond=("falaise_milieu", "falaise_gauche", "falaise_droite"), **VUE_F)
def falaise_haut():
    return [Piece("falaise_haut", [pan_roche("h", (-5.3, -4.2, 4.6), (5.3, 2.0, 9.2), .095, 7000, .03)], son="pierre")]


# ------------------------------------------------------------------ the wood
VIEUX = [("zeen_a", 9.6, -9.8, 21), ("zeen_a", -10.6, -11.4, 20), ("zeen_a", -4.7, -29.4, 22), ("zeen_a", 4.6, -25.9, 20.5), ("zeen_a", 10.8, -47.8, 21), ("zeen_a", -8.4, -51.2, 20), ("zeen_b", 4.6, -17.4, 17), ("zeen_b", -7.9, -18.9, 16.5), ("zeen_b", -2.7, -33.4, 17.5), ("zeen_b", 8.4, -37.6, 16), ("zeen_b", -3.6, -44.9, 17), ("zeen_b", 2.6, -54.6, 17.5), ("zeen_b", -9.8, -61.2, 16),
         ("zeen_mort", 5.6, -29.6, 9.2), ("zeen_mort", -5.8, -35.8, 8.2), ("zeen_c", -1.0, -15.9, 10.5), ("zeen_c", 2.2, -23.6, 11.5), ("zeen_c", -4.4, -51.0, 11), ("zeen_c", 6.9, -13.2, 12), ("zeen_c", -6.9, -13.7, 10.5), ("zeen_b", -5.0, 3.1, 15), ("zeen_b", 5.8, 3.6, 16), ("zeen_a", -11.5, 5.5, 19), ("zeen_a", 13.0, 6.0, 20)]      # the ones the player walks past; the last four lean over the cliff
SOUCHES = [(.3, -20.8, 2.2), (-1.8, -20.9, 1.6), (4.0, -33.8, 1.6), (7.6, -32.6, 2.3), (1.4, -34.6, 1.1), (-1.0, -35.4, 1.3), (-8.8, -59.6, 1.4), (-7.6, -56.6, .9), (-4.2, -57.3, .9)]      # kept clear: hollow oak, fallen trunk, board, gate


def libre(x, y, m):
    """Nothing grows in the path, in the stream, in the clearing, on the cliff."""
    e = math.hypot((x - CLAIR[0]) / CLAIR[2], (y - CLAIR[1]) / CLAIR[3]); f = float(front(x)); return float(sentier()[1].query((x, y))[0]) > m and abs(y - float(bed(x))) > 1.2 + m * .5 and e > 1.02 + m * .06 and not (f - 1.6 - .4 * m < y < f + 2.6 + 6 * float(rampe((abs(x) - 9.5) / 9))) and all(math.hypot(x - a, y - b) > c + m * .5 for a, b, c in SOUCHES)


def semer():
    """Writes where every tree of the wood stands."""
    prox = lambda x, y: float(loin(np.array([x]), np.array([y]))[0]); S_ = Semis("foret", "semis_foret", 881, prox); r = S_.r; T = []
    for m, x, y, h in VIEUX:
        T.append((x, y, 3.4 if m == "zeen_a" else 2.4)); S_.pose(m, x, y, t1(x, y) - .05, h, 4.2, 3.0)
    def place(n, m, ecart, tirage, essais=9000):
        k = 0
        for _ in range(essais):
            if k >= n:
                break
            x, y = tirage()
            if libre(x, y, m) and all(math.hypot(x - a, y - b) > ecart * .5 + c for a, b, c in T) and normale(x, y).z > .72:
                T.append((x, y, ecart * .5)); k += 1; yield x, y
    bande = lambda a, b: lambda: (lambda q, u, s_: (sentier()[0][q][0] + s_ * u, sentier()[0][q][1] + r.uniform(-3, 3)))(r.randrange(len(sentier()[0])), r.uniform(a, b), r.choice((-1, 1)))
    for x, y in place(24, 2.6, 5.0, bande(3, 17)):
        S_.pose("zeen_b", x, y, t1(x, y) - .05, r.uniform(14, 18.5), 3.2, 4.0)
    for x, y in place(22, 1.7, 2.8, bande(2, 15)):
        S_.pose("zeen_c", x, y, t1(x, y) - .04, r.uniform(8, 13), 2.3, 6.0)
    for x, y in place(4, 2.6, 4.0, bande(5, 14)):
        S_.pose("zeen_mort", x, y, t1(x, y) - .05, r.uniform(6.5, 10), 4.0, 6.0)
    for x, y in place(90, 3.0, 5.4, lambda: (r.uniform(-42, 42), r.uniform(-84, 34))):
        if prox(x, y) > 15:
            S_.pose(r.choice(("zeen_loin_a", "zeen_loin_b", "zeen_loin_b")), x, y, t1(x, y) - .05, r.uniform(14, 20), 999, 4.0)
    for x, y in place(20, 1.7, 2.2, bande(1.8, 9)):
        S_.pose("houx", x, y, t1(x, y) - .05, r.uniform(1.9, 3.7), 3.5, 5.0)
    F = []
    for _ in range(6000):                                                       # bracken in colonies
        if len(F) > 150:
            break
        x, y = bande(1.1, 11)()
        if libre(x, y, .85) and noise.noise(Vector((x * .16, y * .16, 5))) > .02 + .02 * prox(x, y) and all(math.hypot(x - a, y - b) > .75 for a, b in F) and all(math.hypot(x - a, y - b) > .9 for a, b, _c in T):
            F.append((x, y)); q = r.random(); S_.pose("fougere_a" if q < .6 else "fougere_b", x, y, t1(x, y) - .02, r.uniform(.75, 1.25) if q < .6 else r.uniform(.45, .75), 7.0, 14.0)
    for x, y, h in ((-1.75, -35.75, 2.6), (-2.75, -35.55, 3.1), (-3.85, -35.75, 2.8), (-4.85, -35.60, 3.0), (9.45, -32.35, 3.0), (10.45, -32.10, 2.7), (11.45, -31.90, 3.2)):
        S_.pose("houx", x, y, t1(x, y) - .05, h, 6.5, 5.0)                      # thickets that close both ends of the fallen trunk: under it is the only way
    S_.ecrire()


if __name__ == "__main__":
    if "semis" in sys.argv:
        semer()
    else:
        principal([k for k in ATELIER if k not in AVANT])
