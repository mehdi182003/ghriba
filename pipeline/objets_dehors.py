"""What lies beyond the walls, seen from the lane, the yard and every window, for Unreal: the slope and its trees, then the country as a picture (paysage.py), the sky, the moon. Folder dehors/, shared by all the rooms.

usage: objets_dehors.py [name ...] [--image] [--res=1000x750] [--spp=24]
Vertices in house space. fond_montagnes, ciel_nuit and lune give their own light (Unlit); they follow the player if he goes far, else they may stay where they are.
"""
from objets_rue import *
import paysage

AVANT = set(ATELIER)
lieu("dehors")
O_ = Vector(paysage.OEIL)


@decor
def dehors_(nom, q):
    for k, v in carnet("dehors").items():
        if v["objet"] != nom:
            charger("dehors", (k,))
    charger("facade", ("muret_rue_ouest", "muret_rue_est", "terrain_proche"))



def sphere(nom, mat, R_, a0, a1, e0, e1, na, ne, uv):
    """Inside of a sphere round the eye: azimuth from the south, turning to the west; elevation in degrees."""
    A = np.radians(np.linspace(a0, a1, na + 1)); E = np.radians(np.linspace(e0, e1, ne + 1)); V = [tuple(O_ + Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R_) for e in E for a in A]; U = [uv(i / na, j / ne) for j in range(ne + 1) for i in range(na + 1)]; F_ = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(ne) for i in range(na)]
    o = make(nom, V, F_, mat, True, U); o["uv"] = 1; me = o.data
    if sum((O_ - p.center) @ p.normal for p in me.polygons) < 0:
        me.flip_normals()
    return o


@objet((-900, -900, -260), (900, 900, 900), (1.5, -3.2, 1.62), (1.0, -60, 10), "lune", angle=74, expo=.2)
def ciel_nuit():
    b = paysage.CIEL_BAS; return [Piece("ciel_nuit", [sphere("ciel", "ciel_nuit", 860, -180, 180, b, 90, 96, 30, lambda u, v: (u, v))], son="", note="dôme ; matière non éclairée (Unlit), couleur divisée par %.1f ; ni ombre ni collision ni Lumen" % paysage.GAIN)]


@objet((-900, -900, -400), (900, 900, 900), (1.5, -3.2, 1.62), (1.0, -60, 10), "lune", angle=74, expo=.2)
def lune():
    """Disc of the moon, a day before it is full, twice its true size: that is how one remembers it."""
    d = Vector(paysage.VERS_LUNE); c = O_ + d * 850; x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d); q = 850 * math.tan(math.radians(.55)); o = make("lune", [tuple(c + x * a * q + y * b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], "lune", False, [(0, 0), (1, 0), (1, 1), (0, 1)]); o["uv"] = 1
    if o.data.polygons[0].normal @ d > 0:
        o.data.flip_normals()
    return [Piece("lune", [o], son="", note="disque ; matière non éclairée, découpée par l'alpha ; la lumière directionnelle vient de là")]


@objet((-500, -500, -260), (500, 500, 260), (1.5, -3.2, 1.62), (1.0, -60, 10), "lune", angle=74, expo=.2)
def fond_montagnes():
    return [Piece("fond_montagnes", [sphere("fond", "fond_montagnes", 420, -180, 180, paysage.BAS, paysage.HAUT, 144, 10, lambda u, v: (u, v))], son="", note="le Djurdjura, la vallée, les villages ; matière non éclairée, transparente par l'alpha, couleur divisée par %.1f ; ni ombre ni collision ni Lumen" % paysage.GAIN)]


@objet((-135, -140, -80), (135, 135, 60), (1.5, -3.2, 1.62), (6, -60, -14), "lune", angle=78, expo=.6)
def versant():
    """The hill itself, to 125 m from the door; further, it is painted."""
    e = lambda a, b, n, k: [a + (b - a) * (i / n) ** k for i in range(n + 1)]; X = sorted(set([round(-v, 3) for v in e(20, 128, 30, 1.4)] + [round(v, 3) for v in np.linspace(-20, 26, 18)] + [round(v, 3) for v in e(26, 128, 28, 1.4)])); Y = sorted(set([round(-v, 3) for v in e(13, 132, 44, 1.3)] + [round(v, 3) for v in np.linspace(-13, 23, 14)] + [round(v, 3) for v in e(23, 128, 28, 1.4)]))
    f = lambda x, y: paysage.sol(x, y) - .30 * ((x > -23) & (x < 29) & (y > -16) & (y < 26)); g = lambda x, y: not (-20 < x < 26 and -13 < y < 23) and math.hypot(x, y) < 127; return [Piece("versant", [nappe("versant", f, X, Y, "versant", g, 12000)], son="", note="pente autour de la maison ; décor, sans collision")]


@objet((-140, -140, -80), (140, 135, 75), (1.5, -3.2, 1.62), (6, -60, -14), "lune", angle=78, expo=.6)
def arbres_versant():
    """Olive trees, holm oaks, ashes and lentisks of the slope, each on two crossed cards bent a little."""
    r = random.Random(721); f = Fouillis("arbres_loin"); pris = []; n = [0] * 4; T = (6.0, 7.6, 9.0, 2.6); essais = 0
    while sum(n) < 2300 and essais < 60000:
        essais += 1; d = 15 + 108 * r.random() ** .75; a = r.uniform(-PI, PI); x, y = 1.5 - math.sin(a) * d, -4 - math.cos(a) * d; c = r.choices((0, 1, 2, 3), (30, 26, 7, 60))[0]; rr = T[c] * .36
        if not dehors(x, y) or (-9 < x < 15 and 0 < y < 21) or (c < 3 and -8 < x < 20 and -13.5 < y < 18) or (c == 3 and -9 < x < 14 and -9 < y < 0) or (abs(math.degrees(a)) < 26 and d < 44 and c < 3) or any(abs(x - p) < rr + q and math.hypot(x - p, y - t) < (rr + q) * .82 for p, t, q in pris):
            continue
        if bruit(np.array([x]), np.array([y]), np.array([4.0]), .045)[0] < (-.22 if c < 3 else -.42) - (.25 if y > 10 else 0):
            continue
        pris.append((x, y, rr)); n[c] += 1; h = T[c] * r.uniform(.72, 1.12); f.plante(x, y, float(paysage.sol(x, y)) - .03 * h, h, c, r.uniform(0, 3.14) if d < 60 else -a + r.uniform(-.35, .35), 2 if d < 60 else 1, 0, r.choice((-1, 1)))
    print("arbres :", n); return [Piece("arbres_versant", [f.objet("arbres")], son="", note="décor ; cartes à deux faces, découpe par l'alpha ; ombre portée utile, sans collision")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
