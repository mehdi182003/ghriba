"""The spring of the village (tala), prop by prop, for Unreal: vault, arches, rock, five basins, washing place, stairs. Goes with objets_tala.py (water, plants, lamps, what was left there).

usage: objets_source.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_source.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
A place of its own: metres, Z up, origin on the paving at the foot of the central pillar; x to the right, y towards the rock. Unreal puts it down below the road.
"""
from objets_moulin import *
import textures_source

AVANT = set(ATELIER)
SIZE.update(TAILLE_M)
lieu("source")
HX, HY = 3.60, 4.20                                            # vaulted room: half width, depth
ZV, CV = 1.85, 3.15                                            # springing and crown of the vault
RV = (HX ** 2 + (CV - ZV) ** 2) / (2 * (CV - ZV))
AX, AR, AZ = 1.65, 1.30, 1.42                                  # arches: axis, radius, springing
XO, HF = 4.12, 3.50                                            # outside of the front, its height
OEX, OEZ = .35, .92                                            # the eye: axis, height of its middle
EAU = (.90, .34, .36, .29, -.20)                               # water in the five basins
RIG = ([(1.30, 1.78), (1.72, 1.15), (1.70, -.60), (1.95, -2.6), (2.60, -5.35)], [(-.80, -1.05), (-1.35, -1.55), (-1.75, -2.60)])      # gutters cut in the paving
voute_z = lambda x: CV - RV + np.sqrt(np.maximum(RV * RV - np.asarray(x, float) ** 2, 0))
BATI = ("source_sol", "source_facade", "source_tympan", "source_murs", "source_voute", "roche_oeil", "boyau_source", "bassin_oeil", "bassin_becs", "bassin_cruches", "lavoir_source", "abreuvoir_source")
AUTOUR_S = {}


@decor
def source(nom, q):
    J = carnet("source")
    for k in BATI + AUTOUR_S.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            charger("source", (k,))


def grain_s(nom, x, y):
    if not os.path.exists(os.path.join(ROOT, "build", "relief_%s.npy" % nom)):
        getattr(textures_source, nom)()
    return relief(nom, x, y)


bn = lambda f, k=0: (lambda x, y, z: bruit(x, y, z, f, k))
vn = lambda x, y, k, s=0.0: np.vectorize(lambda a, b: noise.noise(Vector((a * k, b * k, s))))(np.asarray(x, float), np.asarray(y, float))


# ------------------------------------------------------------------ dressed stone
def coins_(c, h, r, nb):
    """Planes that knock corners and edges off a block."""
    out = []
    for _ in range(nb):
        s = np.array([r.choice((-1, 1)) for _ in range(3)], float); n = s * np.array([r.uniform(.15, 1), r.uniform(.15, 1), r.uniform(.12, .9)]); n /= np.linalg.norm(n); out.append((n, float(np.dot(n, s * h)) - r.uniform(.006, .030)))
    return out


def dresse(c, h, g, tris=420, r=.018, eclats=3, plus=None, mat="pierre_source", pas=None, gros=1.0):
    """Dressed block, centre c, half sizes h: worn arrises, a few corners gone, hollows of the tool. plus(d, x, y, z): what is carved in it."""
    q = random.Random(g); c, h = np.array(c, float), np.array(h, float); K = coins_(c, h, q, eclats); a, b = q.uniform(0, 40), q.uniform(0, 40)
    def f(x, y, z):
        d = rbox(x, y, z, c, h, r)
        for n, l in K:
            d = sinter(d, (x - c[0]) * n[0] + (y - c[1]) * n[1] + (z - c[2]) * n[2] - l, .008)
        d = d + gros * (.0062 * bruit(x + a, y, z, 5) + .0036 * bruit(x, y + b, z, 14, 1) + .0018 * bruit(x + b, y, z, 36, 2)); return plus(d, x, y, z) if plus else d
    o = solide(f, c - h - .02, c + h + .02, pas or max(.0095, float(h.min()) / 7), mat, tris, "pierre"); boxuv(o, SIZE[mat], (q.random(), q.random())); o["uv"] = 1; return o


def secteur(axe, c, r0, r1, a0, a1, b0, b1, g, tris=300, joint=.0035, usure=0.0, k=(1, 1), eclats=2, plus=None):
    """Block of a ring round c = (u, v), from angle a0 to a1, radii r0 to r1, b0 to b1 along the axis. axe "y": arch in the plane (x, z); "z": curb of a basin in (x, y). k stretches the ring."""
    q = random.Random(g); am, rm, ha = (a0 + a1) / 2, (r0 + r1) / 2, (a1 - a0) / 2; h = np.array(((r1 - r0) / 2, ha * rm - joint, (b1 - b0) / 2)); C = np.array((rm, 0, (b0 + b1) / 2)); K = coins_(C, h, q, eclats); s = q.uniform(0, 40)
    def f(x, y, z):
        u, v, w = (x, z, y) if axe == "y" else (x, y, z); u, v = (u - c[0]) / k[0], (v - c[1]) / k[1]; R_ = np.hypot(u, v); t = ((np.arctan2(v, u) - am + PI) % (2 * PI) - PI) * rm; d = rbox(R_, t, w, C, h, .016)
        for n, l in K:
            d = sinter(d, (R_ - C[0]) * n[0] + t * n[1] + (w - C[2]) * n[2] - l, .008)
        if usure:
            d = np.maximum(d, w - (b1 - usure * np.exp(-(t / (h[1] * .62)) ** 2) * (.55 + .45 * np.exp(-((R_ - r0) / ((r1 - r0) * .8)) ** 2))))
        d = d + .0060 * bruit(x + s, y, z, 5) + .0034 * bruit(x, y + s, z, 14, 1) + .0017 * bruit(x + s, y, z, 36, 2); return plus(d, x, y, z) if plus else d
    P = np.array([(c[0] + k[0] * R_ * math.cos(a), c[1] + k[1] * R_ * math.sin(a)) for R_ in (r0, r1) for a in np.linspace(a0, a1, 9)]); lo, hi = P.min(0) - .02, P.max(0) + .02; L, H = ((lo[0], b0 - .02, lo[1]), (hi[0], b1 + .02, hi[1])) if axe == "y" else ((lo[0], lo[1], b0 - .02), (hi[0], hi[1], b1 + .02)); o = solide(f, L, H, max(.0105, float(h.min()) / 7), "pierre_source", tris, "bloc"); boxuv(o, SIZE["pierre_source"], (q.random(), q.random())); o["uv"] = 1; return o


def trait(P, r_):
    """Distance to a drawn line, in the plane given by the caller: list of points."""
    def d(u, v):
        m = 9.0
        for (a, b), (c, e) in zip(P, P[1:]):
            L = max(1e-9, (c - a) ** 2 + (e - b) ** 2); t = np.clip(((u - a) * (c - a) + (v - b) * (e - b)) / L, 0, 1); m = np.minimum(m, np.hypot(u - a - (c - a) * t, v - b - (e - b) * t))
        return m - r_
    return d


# ------------------------------------------------------------------ paving
def gouttiere(x, y):
    """0 to 1 in the two gutters."""
    m = np.full(np.shape(x), 9.0)
    for P in RIG:
        m = np.minimum(m, trait(P, 0)(np.asarray(x, float), np.asarray(y, float)))
    return m


def sol_s(x, y):
    """Paving: the drawing of its stones in relief, sagging where people stood, two gutters."""
    x, y = np.asarray(x, float), np.asarray(y, float); g = gouttiere(x, y); s = -.022 * np.exp(-((x + 1.2) / .8) ** 2 - ((y + 2.1) / .5) ** 2) - .020 * np.exp(-((x - .3) / 1.1) ** 2 - ((y - 1.45) / .3) ** 2) - .018 * np.exp(-((np.abs(x) - 1.65) / .5) ** 2 - ((y + .3) / .5) ** 2)
    return grain_s("dalle_source", x, y) * 1.15 - .012 + vn(x, y, .9, 3.0) * .014 + vn(x, y, 2.6, 5.0) * .006 + s - .055 * (1 - smooth_(g, .045, .085))


def smooth_(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


z_s = lambda x, y: float(sol_s(np.array([[x]]), np.array([[y]]))[0, 0])
CREUX = ((-.68, 1.38, 1.95, 2.70), (-.70, .70, -1.26, -.60), (-3.36, -1.04, -4.30, -2.70))      # where a basin stands there is no floor to see


def pave(x, y):
    return (-3.95 < x < 3.95 and -5.20 < y or -.95 < x < .95 and -6.40 < y) and ((x - OEX) / 1.42) ** 2 + ((y - 3.95) / 1.10) ** 2 > 1 and not any(a < x < b and c < y < d for a, b, c, d in CREUX)


@objet((-4.0, -6.5, -.25), (4.0, 4.4, .12), (2.6, -4.4, 1.7), (.3, -1.6, -.1), (-1.6, -2.4, 2.6), angle=66, fond=("source_voute",))
def source_sol():
    o = nappe("sol", sol_s, lignes(-3.95, 3.95, .046), lignes(-6.40, 4.35, .046, (-5.20,)), "dalle_source", pave, 15000); return [Piece("source_sol", [o], son="pierre", note="dalles du parvis et du dessous de la voûte, avec leurs deux rigoles ; mouillé partout")]


# ------------------------------------------------------------------ front: pillar, piers, two arches
def an_1926(d, x, y, z):
    """Year and a lozenge, cut in the keystone of the left arch: the village rebuilt its fountain."""
    u, v = x + AX, z - (AZ + AR + .150); s = .040; ch = {"1": [[(-.25, .55), (0, 1), (0, -1)]], "9": [[(.45, .1), (0, -.1), (-.45, .25), (-.45, .75), (0, 1), (.45, .75), (.45, .1), (.35, -.6), (-.1, -1)]], "2": [[(-.45, .6), (-.2, .95), (.25, .95), (.45, .55), (.2, 0), (-.45, -1), (.5, -1)]], "6": [[(.3, 1), (-.2, .6), (-.45, -.1), (-.45, -.7), (0, -1), (.45, -.7), (.45, -.2), (0, .05), (-.42, -.2)]]}
    m = 9.0
    for i, c in enumerate("1926"):
        for P in ch[c]:
            m = np.minimum(m, trait([((i - 1.5) * .056 + a * s * .5, .030 + b * s * .72) for a, b in P], .0042)(u, v))
    for t in (.034, .016):
        m = np.minimum(m, np.abs(np.abs(u) * .72 + np.abs(v + .060) - t) * .8 - .0030)
    return scut(d, np.maximum(m, y + .5535 + .0065 * 0 - .006), .0025)


@objet((-4.25, -.68, -.12), (4.25, .14, 3.12), (-3.4, -4.4, 1.6), (-.6, -.3, 1.3), (-2.6, -3.0, 2.9), angle=54, fond=("source_tympan", "source_murs", "source_voute", "roche_oeil"))
def source_facade():
    """A short pillar as wide as a woman with her jar, two piers, two round arches of dressed stone. The keystone of the left one bears the year."""
    o = []; r = random.Random(31); Z = [-.08]
    while Z[-1] < 1.29:
        h = r.uniform(.22, .31); Z.append(1.30 if 1.30 - Z[-1] - h < .16 else Z[-1] + h)
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        c, h = (a + b) / 2, (b - a) / 2 - .004; j = r.uniform(-.09, .09)
        if i % 2:                                                               # pillar: whole stones and pairs in turn
            o.append(dresse((r.uniform(-.006, .006), -.250, c), (.350, .283, h), 100 + i, 640, .020, 4))
        else:
            o += [dresse((-(.350 - j) / 2 - .002 + 0, -.250, c), ((.350 + j) / 2 - .003, .283, h), 120 + i, 420, .018, 3), dresse(((.350 + j) / 2 + .002, -.250, c), ((.350 - j) / 2 - .003, .283, h), 140 + i, 420, .018, 3)]
        for s in (-1, 1):                                                       # piers
            x0 = 2.95; x1 = x0 + (r.uniform(.40, .48) if i % 2 else r.uniform(.62, .74)); o += [dresse((s * (x0 + x1) / 2, -.255, c), ((x1 - x0) / 2 - .003, .288, h), 160 + i * 2 + (s > 0), 460, .018, 3), dresse((s * (x1 + XO) / 2, -.255 + .010, c), ((XO - x1) / 2 - .003, .270, h), 200 + i * 2 + (s > 0), 300, .018, 2)]
    o.append(dresse((0, -.250, 1.360), (.405, .335, .058), 230, 620, .014, 5)); o += [dresse((s * (2.90 + XO + .02) / 2, -.255, 1.360), ((XO + .02 - 2.90) / 2, .335, .058), 231 + (s > 0), 620, .014, 5) for s in (-1, 1)]      # imposts
    n = 13
    for s in (-1, 1):
        J = [PI * k / n for k in range(n + 1)]; J = [0] + [a + r.uniform(-.018, .018) for a in J[1:-1]] + [PI]; m = n // 2; J[m], J[m + 1] = PI / 2 - .125, PI / 2 + .125
        for k in range(n):
            cle = k == m; o.append(secteur("y", (s * AX, AZ), AR + r.uniform(-.006, .006) - .012 * cle, AR + (.285 if k % 2 else .305) + .030 * cle, J[k], J[k + 1], -.548 - .020 * cle, .030, 240 + k + 20 * (s > 0), 1500 if cle and s < 0 else 300, eclats=1 if cle else 2, plus=an_1926 if cle and s < 0 else None))
    return [Piece("source_facade", o, son="pierre", note="année gravée sur la clé de l'arc de gauche")]


def arcs(x0, x1, y0, H, rr=1.46):
    """Outline of the masonry above the springing, two arches cut out, in the frame of a wall that starts at x0 (counter-clockwise)."""
    P = [(0, 0)]
    for cx in (-AX, AX):
        P += [(cx - x0 - rr * math.cos(PI * i / 22), rr * math.sin(PI * i / 22)) for i in range(23)]
    return P + [(x1 - x0, 0)] + H


CHAUX = [(99, "voute_source", 0.0, 2.0)]


@objet((-4.25, -.66, 1.30), (4.25, .12, 3.72), (-2.4, -4.6, 1.6), (0, -.4, 2.3), (-2.6, -3.4, 3.4), angle=62, fond=("source_voute",))
def source_tympan():
    """Lime over the rubble above the arches, front and back, scaled off where the rain gets in; a drip course of flat stones along the top."""
    H = HF - AZ; M = Matrix(((1, 0, 0, -XO), (0, 0, -1, -.50), (0, 1, 0, AZ), (0, 0, 0, 1))); br = [breche(4.12, 1.36, .40, .30, 3101, .05), breche(7.55, 1.62, .52, .30, 3102, .05), breche(.62, 1.10, .34, .52, 3103, .05)]; fi = [fissure((2.52, 1.56), (3.05, 2.02), 3104, .0030), fissure((5.90, 1.60), (6.35, 2.00), 3105, .0026)]
    o = paroi("tympan", M, 2 * XO, H, CHAUX, br, (), .20, 3110, onde=.014, pas=.15, fond="moellons", epais=.028, fissures=fi, contour=arcs(-XO, XO, 0, [(2 * XO, H), (0, H)]), tranche="argile_ikufan")
    e = HX + .04; T_ = [(e + e - 2 * e * i / 26, float(voute_z(e - 2 * e * i / 26)) + .03 - AZ) for i in range(27)]; Mi = Matrix(((-1, 0, 0, e), (0, 0, 1, -.004), (0, 1, 0, AZ), (0, 0, 0, 1))); o += paroi("tympan_d", Mi, 2 * e, H, CHAUX, [breche(3.70, 1.42, .26, .20, 3121, .05)], (), .04, 3120, onde=.012, pas=.17, fond="moellons", epais=.028, contour=arcs(-e, e, 0, T_), tranche="argile_ikufan")
    r = random.Random(33); x = -XO - .10
    while x < XO + .06:                                                         # flat stones of the drip course
        w = min(r.uniform(.26, .52), XO + .12 - x); w = XO + .12 - x if XO + .12 - x - w < .18 else w; o.append(dresse((x + w / 2, -.36 + r.uniform(-.015, .015), HF + .035 + r.uniform(-.004, .006)), (w / 2 - .006, .275, .034), 330 + int(x * 40), 190, .010, 3, pas=.013)); x += w
    return [Piece("source_tympan", o, son="pierre", note="enduit à la chaux au-dessus des arcs, devant et derrière")]


# ------------------------------------------------------------------ inside: walls, vault, rock
NICHES = ((-1, .98), (-1, 2.62), (1, .98), (1, 2.62))          # side, y: small places in the walls for a lamp
NZ, NW, NH, NP = 1.02, .33, .40, .25                           # their sill, width, height, depth


def mur_s(M, L, H, graine, br, fi, trous):
    o = paroi("mur", M, L, H, [(99, "chaux_source", 0.0, 2.0)], br, trous, NP, graine, onde=.018, pas=.16, fond="moellons", epais=.030, fissures=fi, tranche="argile_ikufan"); uv = o[0].data.uv_layers.active.data
    for l in uv:
        l.uv.x *= .5
    return o


@objet((-HX - .40, -.05, -.12), (HX + .40, HY + .35, 2.05), (1.9, .55, 1.55), (-3.4, 2.2, .95), (.8, 1.3, 2.3), angle=66)
def source_murs():
    """Side walls, limewashed every spring for as long as there were brides; two small niches in each, black with smoke."""
    o = []; L, H = HY + .30, ZV + .14; r = random.Random(34)
    for s, M, br, fi in ((-1, Matrix(((0, 0, 1, -HX), (1, 0, 0, 0), (0, 1, 0, -.08), (0, 0, 0, 1))), [breche(3.60, .62, .30, .24, 3401, .05)], [fissure((1.78, 1.96), (1.70, 1.22), 3402, .0030)]), (1, Matrix(((0, 0, -1, HX), (-1, 0, 0, L), (0, 1, 0, -.08), (0, 0, 0, 1))), [breche(.95, 1.52, .32, .20, 3403, .05)], [fissure((2.72, .30), (2.60, 1.05), 3404, .0028)])):
        T_ = [(y - NW / 2, NZ + .08, y + NW / 2, NZ + .08 + NH) if s < 0 else (L - y - NW / 2, NZ + .08, L - y + NW / 2, NZ + .08 + NH) for q, y in NICHES if q == s]; o += mur_s(M, L, H, 3410 + s, br, fi, T_)
        for q, y in NICHES:
            if q != s:
                continue
            x = s * (HX + NP - .006); w, h = NW / 2 + .03, NH / 2 + .03; zc = NZ + NH / 2; n = 5; V = [(x - s * (.010 * noise.noise(Vector((i, j, y))) + .004), y - w + 2 * w * i / n, zc - h + 2 * h * j / n) for j in range(n + 1) for i in range(n + 1)]; F_ = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; f = make("fond", V, F_ if s < 0 else [t[::-1] for t in F_], "voute_source", True); boxuv(f, 2.0, (r.random(), r.random())); f["uv"] = 1; o.append(f)
            o.append(dresse((s * (HX + .095), y, NZ - .012), (.140, NW / 2 + .045, .030), 350 + int(y * 10) + s, 300, .009, 3)); o.append(dresse((s * (HX + .110), y, NZ + NH + .035), (.118, NW / 2 + .085, .042), 370 + int(y * 10) + s, 260, .010, 3))
    return [Piece("source_murs", o, son="pierre", note="quatre niches pour les lampes")]


@objet((-HX - .1, -.05, 1.7), (HX + .1, HY + .4, 3.3), (0, .5, 1.45), (0, 2.6, 2.9), (0, 1.0, 1.2), angle=84)
def source_voute():
    """Low vault: the mark of the boards it was cast on, a long crack at the crown, straws of calcite hanging where it drips."""
    def f(x, y):
        return voute_z(x) - .02 - .020 * vn(x, y, .7, 1.0) - .009 * vn(x, y, 2.1, 2.0) - .0045 * np.abs(np.sin(x * 9.5 + .15 * np.sin(y * 3))) - .012 * np.exp(-((x - .16 - .10 * np.sin(y * 1.3)) / .012) ** 2) * -1
    o = nappe("voute", f, lignes(-HX - .04, HX + .04, .052), lignes(-.02, HY + .35, .06), "voute_source", None, 5200); o.data.flip_normals(); r = random.Random(35); P = []
    for i in range(74):                                                        # straws, most of them along the crack
        y = r.uniform(.2, HY - .1); x = .16 + .10 * math.sin(y * 1.3) + r.gauss(0, .015) if i < 46 else r.uniform(-3.2, 3.2); L = r.gammavariate(1.6, .020) + .012; L = min(L, .16); z = float(f(np.array([[x]]), np.array([[y]]))[0, 0]); R_ = r.uniform(.0045, .0080) + L * .025; P.append(tube([(x, y, z + .008), (x + r.gauss(0, .001), y, z - L * .25), (x + r.gauss(0, .002), y, z - L * .7), (x + r.gauss(0, .003), y, z - L)], [R_ * 2.6, R_, R_ * .72, R_ * .30], "calcite", 6)); boxuv(P[-1])
    return [Piece("source_voute", [o] + P, son="pierre", note="voûte basse ; il en tombe une goutte de temps en temps")]


def oeil(x, z):
    """Outline of the opening: an eye lying on its side. Negative inside."""
    a = (x - OEX) / .64; return (np.abs(z - OEZ - .03 * np.sin(a * 2)) - .42 * np.clip(1 - a * a, 0, 1) ** .75) * .80 + .5 * np.maximum(np.abs(a) - 1, 0)


@objet((-HX - .25, 3.20, -.25), (HX + .25, 5.05, 3.45), (-.6, .7, 1.6), (.3, 4.2, 1.25), (1.4, 1.6, 2.5), angle=62)
def roche_oeil():
    """The bedrock at the back: beds of limestone worn into ledges, a cleft, and under it the eye the water comes out of."""
    def f(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); o_ = 0 * z; w = .36 * bruit(x, z * .7, o_ + 3, .55) + .17 * bruit(x + 9, z, o_, 1.3, 1) + .06 * bruit(x, z, o_ + 5, 3.4, 2); s = 4.22 + w
        for k, (pente, pas_, am) in enumerate(((.16, .78, .20), (.10, .31, .060))):      # beds, unequal, some hollowed, some gone
            lit = (z + pente * x + .16 * bruit(x, z, o_ + 8 + k, .8, 1) + .05 * bruit(x, z, o_ + 11, 3, 2)) / pas_; n = np.floor(lit); q = lit - n; ha = np.abs(np.sin(n * 12.9898 + k * 7.7) * 43758.5453) % 1; b = np.floor(x * (.75 + .5 * ha) + ha * 9 + .30 * bruit(x, z, o_ + 2, 1.1, 3)); hb = np.abs(np.sin(b * 78.233 + n * 37.719 + k) * 24634.6345) % 1; fx = x * (.75 + .5 * ha) + ha * 9 + .30 * bruit(x, z, o_ + 2, 1.1, 3) - b
            sail = am * (.25 + .75 * hb) * (.45 + .55 * smooth_(bruit(x, z, o_ + 20 + k, .7, 1), -.5, .5)); s = s - sail * smooth_(q, .0, .10) * (1 - .55 * smooth_(q, .60, 1.0)) * smooth_(np.minimum(fx, 1 - fx), 0, .055)      # blocks between joints
        s = s - .16 * smooth_(np.abs(x - OEX), 1.2, 3.2) - .10 * np.exp(-((z - 2.9) / .5) ** 2)
        d = (s - y) * .82 + .024 * bruit(x, y, z, 7, 1) + .010 * bruit(x, y, z, 19, 2); d = scut(d, oeil(x, z) + .035 * bruit(x, y, z, 5, 2), .07)
        xf = OEX + .10 * np.sin(z * 3.1) + .06 * (z - 1.3); wf = .085 * smooth_(z, 1.05, 1.5) * (1 - smooth_(z, 1.7, 2.75)) + .012; d = scut(d, np.maximum(np.maximum(np.abs(x - xf) - wf, np.maximum(1.12 - z, z - 2.72)), y - 4.78), .035); return np.maximum(d, np.maximum.reduce([np.abs(x) - HX - .14, y - 4.94, z - 3.35, -.17 - z]))
    o = solide(f, (-HX - .15, 3.42, -.18), (HX + .15, 4.95, 3.36), .040, "roche_source", 24000, "roche"); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.y > 4.90 or v.co.z < -.12 or v.co.z > 3.33 or abs(v.co.x) > HX + .13 for v in q.verts)], context="FACES"); b.to_mesh(o.data); b.free(); boxuv(o); return [Piece("roche_oeil", [o], son="pierre", note="l'ouverture (1,25 m sur 0,80 m) est à moitié noyée ; elle se découvre quand l'eau du bassin 1 baisse, et l'on y passe à genoux")]


@objet((-.8, 4.2, -.2), (3.3, 8.2, 1.9), (.35, 3.2, 1.05), (.5, 6.0, .85), (.35, 3.0, 1.2), angle=50)
def boyau_source():
    """The way the water came: a low gut in the rock that bends out of sight."""
    C = spline([(OEX, 4.55, .93), (OEX + .02, 5.1, .90), (.52, 5.7, .84), (.95, 6.35, .76), (1.65, 6.85, .70), (2.5, 7.1, .66)], 7); n, m = len(C), 34; V = []
    for i, c in enumerate(C):
        t = (Vector(C[min(i + 1, n - 1)]) - Vector(C[max(i - 1, 0)])).normalized(); u = t.cross(Vector((0, 0, 1))).normalized(); w = u.cross(t); k = i / (n - 1); a_, b_ = .74 + .10 * math.sin(k * 7), .50 + .07 * math.sin(k * 9 + 1)
        for j in range(m):
            a = 2 * PI * j / m; q = Vector((math.cos(a), math.sin(a), k * 5)); g = 1 + .26 * noise.noise(q * 1.1 + Vector((0, 0, 3))) + .12 * noise.noise(q * 2.6) + .05 * noise.noise(q * 6); g *= 1 - .22 * max(0, -math.sin(a)) ** 3; V.append(Vector(c) + u * (math.cos(a) * a_ * g) + w * (math.sin(a) * b_ * g))
    o = make("boyau", V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], "roche_source", True); p = o.data.polygons[len(o.data.polygons) // 2]
    if (p.center - Vector(C[n // 2])).dot(p.normal) > 0:
        o.data.flip_normals()
    boxuv(o); f = make("bout", [V[(n - 1) * m + j] for j in range(m)], [tuple(range(m))], "noir"); return [Piece("boyau_source", [o, f], son="pierre", note="amorce du passage vers la caverne ; à continuer dans Unreal")]


# ------------------------------------------------------------------ basins
def bec(x, y0, y1, z, g, w=.085, h=.075, tris=620):
    """Stone spout: a stub with a runnel, thinner at its lip, worn by the water. Runs towards -y from y0 to y1; z: bottom of the runnel."""
    def f(X, Y, Z):
        t = np.clip((y0 - Y) / (y0 - y1), 0, 1); k = 1 - .26 * t; d = rbox((X - x) / k, Y, (Z - z + .01) / k, (0, (y0 + y1) / 2, 0), (w, (y0 - y1) / 2, h), .022) * .8; d = scut(d, np.hypot(X - x, (Z - z - .034) * 1.05) - .036 * (1 + .12 * t), .008); return d + .0038 * bruit(X + g, Y, Z, 11) + .0016 * bruit(X, Y + g, Z, 32, 1)
    o = solide(f, (x - w - .02, y1 - .02, z - h - .03), (x + w + .02, y0 + .02, z + h + .02), .0085, "pierre_source", tris, "bec"); boxuv(o); return o


def fond_(x0, x1, y0, y1, z, tris=700, bosse=.03, garde=None):
    return nappe("fond", lambda x, y: z + bosse * vn(x, y, 1.7, z) + .4 * bosse * vn(x, y, 5.0, z + 3), lignes(x0, x1, .07), lignes(y0, y1, .07), "fond_source", garde, tris)


KO = (1.25, 1.0)                                                # the first basin is an oval


@objet((-1.50, 2.40, -.15), (2.15, 4.60, 1.15), (-1.2, .5, 1.75), (.35, 3.1, .60), (1.6, 1.0, 2.5), angle=44, fond=("bassin_becs",))
def bassin_oeil():
    """The basin of the eye: three rounds of curved stones against the rock, two spouts through the last one."""
    r = random.Random(41); o = []; c = (OEX, 3.95)
    for k, (z0, z1, r0, r1, n) in enumerate(((-.06, .34, 1.06, 1.29, 6), (.34, .73, 1.05, 1.28, 7), (.73, 1.02, 1.00, 1.33, 6))):
        J = [PI - .36 + (PI + .72) * i / n for i in range(n + 1)]; J = [J[0]] + [a + r.uniform(-.06, .06) + (.10 if k == 1 else 0) for a in J[1:-1]] + [J[-1]]
        for i in range(n):
            o.append(secteur("z", c, r0, r1 + r.uniform(-.006, .010), J[i], J[i + 1], z0, z1 + (r.uniform(-.008, .008) if k == 2 else 0), 410 + k * 20 + i, 620 if k == 2 else 380, usure=(.028 if i in (2, 3) else .014) if k == 2 else 0, k=KO, eclats=3))
    o += [bec(x, 2.86, 2.44, .815, 450 + i) for i, x in enumerate((.02, .70))]; o.append(fond_(-1.05, 1.75, 2.85, 4.45, .06, 900, .05, lambda x, y: math.hypot((x - c[0]) / KO[0], y - c[1]) < 1.12 or y > c[1]))
    return [Piece("bassin_oeil", o, son="pierre", note="margelle à 1,02 m ; fond à 0,06 m")]


def cuve(x0, x1, y0, y1, zb, zt, t, g, cotes="AVGD", pas_=None, plus=None, r=None, tris=560):
    """Rectangular basin made of long slabs on edge. cotes: which sides are built (A back, V front, G left, D right). plus: carving of the front slabs."""
    q = random.Random(g); o = []; zc, hz = (zb + zt) / 2, (zt - zb) / 2
    def suite(a, b, fixe, axe, s):
        L = b - a; n = max(1, round(L / 1.15)); J = [a] + [a + L * (i + 1) / n + (q.uniform(-.10, .10) if i < n - 1 else 0) for i in range(n)]
        for i in range(n):
            c_ = ((J[i] + J[i + 1]) / 2, fixe, zc + q.uniform(-.005, .005)); h = ((J[i + 1] - J[i]) / 2 - .003, t / 2, hz)
            if axe == "y":
                c_, h = (c_[1], c_[0], c_[2]), (h[1], h[0], h[2])
            o.append(dresse(c_, h, g * 10 + s * 5 + i, tris, .026, 4, plus if s == 1 else None))
    if "A" in cotes: suite(x0, x1, y1 - t / 2, "x", 0)
    if "V" in cotes: suite(x0, x1, y0 + t / 2, "x", 1)
    if "G" in cotes: suite(y0 + t, y1 - (t if "A" in cotes else 0), x0 + t / 2, "y", 2)
    if "D" in cotes: suite(y0 + t, y1 - (t if "A" in cotes else 0), x1 - t / 2, "y", 3)
    return o


@objet((-.92, 1.66, -.15), (1.62, 3.10, .62), (-.9, .2, 1.5), (.35, 2.2, .30), (1.3, .5, 2.2), angle=40, fond=("bassin_oeil",))
def bassin_becs():
    """Under the two spouts: long slabs, their edge hollowed by jars, a notch where it runs over."""
    def us(d, x, y, z):
        d = np.maximum(d, z - (.44 - .030 * np.exp(-((x - .02) / .16) ** 2) - .034 * np.exp(-((x - .70) / .17) ** 2))); return scut(d, rbox(x, y, z, (1.24, 1.86, .46), (.045, .30, .118), .02), .012)
    o = cuve(-.80, 1.50, 1.78, 2.76, -.06, .44, .165, 43, "VGD", plus=us, tris=760); o.append(fond_(-.68, 1.38, 1.90, 3.0, .05, 500)); return [Piece("bassin_becs", o, son="pierre", note="margelle à 0,44 m ; trop-plein à droite, vers la rigole")]


@objet((-1.0, -1.55, -.30), (1.0, -.46, 1.25), (-1.35, -3.3, 1.55), (0, -.8, .55), (1.2, -2.6, 2.2), angle=36)
def bassin_cruches():
    """Before the pillar: the basin of the jars. Its edge is scalloped by a hundred years of them; a sun cut in the slab above the spout."""
    us = lambda d, x, y, z: np.maximum(d, z - (.46 - sum(a * np.exp(-(np.abs((x - c) / w) ** 2.6)) for c, w, a in ((-.46, .105, .058), (-.02, .115, .070), (.44, .100, .052)))))
    o = cuve(-.85, .85, -1.42, -.545, -.10, .46, .165, 45, "VGD", plus=us, tris=1150); o.append(fond_(-.74, .74, -1.30, -.50, -.04, 420)); o.append(bec(0, -.50, -.76, .640, 46, .075, .066))
    def soleil_(d, x, y, z):
        u, v = x, z - .965; q = np.hypot(u, v); a = np.arctan2(v, u); m = np.minimum(np.abs(q - .030) - .0032, np.abs(q - .092) - .0030); ray = np.maximum(np.abs(((a / (2 * PI) * 12) % 1) - .5) * 2 * PI / 12 * q - .0045, np.maximum(.042 - q, q - .080)); m = np.minimum(m, ray); m = np.minimum(m, np.maximum(np.abs(np.abs(u) - .148) - .003, np.abs(v) - .100)); m = np.minimum(m, np.maximum(np.abs(np.abs(v) - .118) - .003, np.abs(u) - .148)); return scut(d, np.maximum(m, y + .5785 - .0), .0025)
    o.append(dresse((0, -.553, .965), (.185, .030, .150), 47, 2400, .010, 2, soleil_, pas=.0062)); return [Piece("bassin_cruches", o, son="pierre", note="margelle à 0,46 m, creusée par les cruches ; la bague est au fond")]


@objet((-3.75, -4.75, -.35), (-.62, -2.30, .72), (.4, -5.2, 1.65), (-2.1, -3.5, .15), (-.6, -2.6, 2.4), angle=52)
def lavoir_source():
    """The washing place: a wide shallow basin, four sloping slabs polished by linen and knees, ribbed where the soap was rubbed in."""
    o = cuve(-3.50, -.90, -4.45, -2.55, -.16, .40, .19, 48, "AG", tris=560) + cuve(-3.50, -.90, -4.45, -2.55, -.16, .33, .19, 49, "VD", tris=420); o.append(fond_(-3.36, -1.04, -4.30, -2.70, -.11, 900))
    def lave(g, w):
        return dresse((0, 0, 0), (w, .325, .050), g, 1050, .020, 4, lambda d, x, y, z: np.maximum(d, z - (.050 - .016 * np.exp(-(x / (w * .6)) ** 2 - ((y - .02) / .22) ** 2) - .0022 * (.5 + .5 * np.sin(y * 2 * PI / .026)) * smooth_(.24 - np.abs(y), 0, .05) * smooth_(w * .78 - np.abs(x), 0, .06))), pas=.0115)
    for i, x in enumerate((-2.98, -2.16, -1.36)):
        o += poser([lave(481 + i, .385 - .012 * i)], M=Tr(x, -4.335, .372 + .008 * (i % 2)) @ Rz(.012 * (i - 1)) @ Rx(-.27))
    o += poser([lave(486, .40)], M=Tr(-1.015, -3.40, .374) @ Rz(PI / 2 + .02) @ Rx(-.27)); return [Piece("lavoir_source", o, son="pierre", note="dalles à frotter côté parvis ; le voile flotte dans ce bassin")]


@objet((1.40, -6.20, -.80), (3.95, -5.10, .12), (.6, -8.0, 1.0), (2.6, -5.7, -.35), (3.9, -7.6, 1.8), angle=38)
def abreuvoir_source():
    """Lower down, for the beasts: one long stone hollowed out, licked smooth on its near edge, and the end of the gutter that fills it."""
    def f(x, y, z):
        d = rbox(x, y, z, (2.66, -5.70, -.37), (1.10, .290, .265), .045) + .012 * bruit(x, y, z, 4) + .005 * bruit(x, y, z, 14, 1); d = scut(d, rbox(x, y, z, (2.66, -5.70, -.12), (.98, .185, .265), .07) + .005 * bruit(x, y, z, 8, 2), .02); return np.maximum(d, z + .115 + .022 * np.exp(-((y + 5.95) / .06) ** 2) * (.6 + .4 * np.sin(x * 5)))
    o = solide(f, (1.50, -6.04, -.68), (3.82, -5.38, -.06), .0185, "pierre_source", 3400, "auge"); boxuv(o); return [Piece("abreuvoir_source", [o, bec(2.60, -5.10, -5.56, -.045, 52, .095, .070)], son="pierre", note="bord usé par les bêtes")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
