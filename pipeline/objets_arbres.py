"""Trees and bushes in the round, to be repeated: a few models, each placed many times with its own turn, lean and size (semis.py writes where). Folder arbres/, foot of the tree at the origin.

usage: objets_arbres.py [name ...] [--image] [--res=1000x750] [--spp=24]
Three files a tree: <name> (wood), <name>_feuilles, for what stands within a dozen metres of the player; <name>_leger (both in one, four times lighter) beyond.
"""
from objets_terrain_moulin import *
from objets_terrain_moulin import houppe
from arbres import Arbre, _u
import textures_foret

SIZE.update(TAILLE_M)

AVANT = set(ATELIER)
lieu("arbres")


def feuillir(T_, mat_, nb, taille, cellules, r, n=1, pend=.0, part=1.0, garde=1.0, base=0):
    """Sprigs along the last hand of every twig. nb: how many on each, taille: height of the cell in metres, cellules: which to draw from, pend: how much they hang."""
    f = Feuillage(mat_); k = 0
    for b in T_.bouts():
        if b < base or r.random() > garde:
            continue
        ch = [b]
        while len(ch) < 6 and T_.pa[ch[-1]] >= 0:
            ch.append(T_.pa[ch[-1]])
        for j in range(r.choice(nb)):
            q = r.choice(ch[:4]) if j else b; i = ch.index(q); p = Vector(T_.P[q]); d = Vector(T_.P[ch[max(0, i - 1)]] - T_.P[ch[min(len(ch) - 1, i + 1)]]).normalized(); a = r.uniform(0, 6.28); y = (d * (.9 if j == 0 else .5) + Vector((math.cos(a), math.sin(a), r.uniform(-.55, .45) - pend)) * (.45 if j == 0 else .8)).normalized(); z = Vector((r.gauss(0, .45), r.gauss(0, .45), 1)); x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p - y * taille[0] * .06; f.feuille(M, r.choice(cellules), r.uniform(*taille), r.uniform(.05, .45), r.uniform(-.2, .3), n=n); k += 1
    return f.objet(), k


def pousser(graine, H, rt, fut, nb, portee, monte, lobe, fleche=0.0, penche=(0, 0), etages=(.0, .0), npts=1800, pas=.12, dk=.20, bout=.0050, expo=2.35, racines=6, jeune=.10, bas=None, plat=.80, tombant=.06, torsade=0, hasard=.24):
    """Trunk, limbs, twigs. fut: height of the first fork; fleche: how far the trunk goes on above it, in shares of H; etages: lowest and highest limb, in shares of the height above the fork; portee, monte: reach and rise of the limbs, metres; lobe: radius of the rounded heads."""
    T_ = Arbre(graine); r, g = T_.r, T_.g; zt = fut; tx, ty = penche; top = (tx * 1.0, ty * 1.0, zt); ze = zt + (H - zt) * fleche
    axe = [(0, 0, -.30), (tx * .10 + r.uniform(-.04, .04), ty * .10, zt * .30), (tx * .45, ty * .45 + r.uniform(-.05, .05), zt * .65), top] + ([(tx * 1.2 + r.uniform(-.3, .3), ty * 1.2 + r.uniform(-.3, .3), zt + (ze - zt) * .5), (tx * 1.3 + r.uniform(-.4, .4), ty * 1.3 + r.uniform(-.4, .4), ze)] if fleche else [])
    A = T_.membre(axe, rt * 1.06, rt * (.30 if fleche else .82), pas=max(.10, pas * .8), tors=.014 + .02 * rt); Z = np.array([T_.P[i][2] for i in A]); n0 = len(T_.P); lobes = []; a = r.uniform(0, 6.28)
    for j in range(nb):
        t = etages[0] + (etages[1] - etages[0]) * (j + r.uniform(-.3, .3)) / max(1, nb - 1); h0 = zt + (H - zt) * max(0, t) if fleche else zt - r.uniform(0, .22) * min(1, zt * .3); i = A[int(np.argmin(np.abs(Z - h0)))]; a += 2.399 + r.uniform(-.35, .35); L = r.uniform(*portee) * (1 - .45 * t if fleche else 1); up = r.uniform(*monte) * (1 - .35 * t if fleche else 1); P0 = T_.P[i]; e = r.uniform(-.35, .35); f = lambda u, v, da=0: (P0[0] + math.cos(a + da) * L * u, P0[1] + math.sin(a + da) * L * u, P0[2] + up * v)
        T_.membre([tuple(P0), f(.20, .20, e), f(.50, .46, -e), f(.78, .74, e * .6), f(1.0, 1.0)], rt * r.uniform(.42, .60) * (1 - .35 * t if fleche else 1), max(.022, rt * .13), i, tors=.03, pas=pas); q = lobe * r.uniform(.85, 1.15) * (1 - .25 * t if fleche else 1); lobes += [(*f(1.0, 1.03), q), (*f(.62, .98, .4), q * .82), (*f(.70, .80, -.45), q * .72)]
    if fleche:
        lobes += [(T_.P[A[-1]][0], T_.P[A[-1]][1], ze + lobe * .5, lobe), (T_.P[A[-1]][0] + .3, T_.P[A[-1]][1] - .2, zt + (ze - zt) * .72, lobe * .9)]
    else:
        lobes += [(top[0] + r.uniform(-.3, .3), top[1] + r.uniform(-.3, .3), zt + (H - zt) * .62, lobe * 1.1)]
    zb = bas if bas is not None else zt * .9; pts = []; W = np.array([l[3] for l in lobes]) ** 2; W /= W.sum()
    while len(pts) < npts:
        v = g.uniform(-1, 1, 3); l = np.linalg.norm(v); X, Y, Z_, R_ = lobes[g.choice(len(lobes), p=W)]
        if l > 1 or g.random() > .30 + .70 * l:
            continue
        p = np.array((X, Y, Z_)) + v * (R_, R_, R_ * plat); p[2] -= tombant * max(0, math.hypot(p[0], p[1]) - portee[0]) ** 2
        if p[2] > zb + .10 * g.random() and p[2] < zb + (H * 1.03 - zb) * math.sqrt(max(.02, 1 - (math.hypot(p[0] - tx, p[1] - ty) / (portee[1] + lobe * .95)) ** 2)) + g.normal(0, .16) * lobe:
            pts.append(p)
    T_.coloniser(pts, pas=pas, di=max(1.0, lobe * 1.1), dk=dk, monte=.05, inertie=.55, hasard=hasard, interdit=lambda p: p[2] < zb, tours=150, depuis=n0); T_.girth(bout, expo); T_.adoucir(1, n0); B_ = []
    for j in range(racines):                                                   # roots that plunge
        a = j * 2 * PI / racines + r.uniform(-.3, .3); e = np.array((math.cos(a), math.sin(a), 0)); L = rt * r.uniform(2.2, 3.8); m = np.array((-e[1], e[0], 0)) * r.uniform(-.3, .3) * L; p0, p1, p2 = e * rt * .55 + (0, 0, rt * r.uniform(1.0, 1.9)), e * L * .52 + m * .3 + (0, 0, rt * .14), e * L + m + (0, 0, -rt * .42); B_ += [(tuple(p0), tuple(p1), rt * .46, rt * .28), (tuple(p1), tuple(p2), rt * .28, rt * .12)]
    if torsade:                                                                # old olive: strands round a hollow
        tw = r.choice((-1, 1)) * r.uniform(.8, 1.4)
        for j in range(torsade):
            a0 = j * 2 * PI / torsade + r.uniform(-.25, .25); e = r.uniform(.8, 1.3); Q = []
            for i in range(10):
                t = i / 9; a = a0 + tw * t; q = rt * (.86 - .15 * t) * (1 + .10 * math.sin(t * 7 + j)) + rt * 1.0 * e * math.exp(-t * 6); Q.append(((tx * t ** 1.4 * .8 + math.cos(a) * q, ty * t ** 1.4 * .8 + math.sin(a) * q * .92, zt * .96 * t - (0 if i else .12)), rt * (.50 - .12 * t) * (1 + .15 * math.sin(j * 3 + t * 9))))
            B_ += [(Q[i][0], Q[i + 1][0], Q[i][1], Q[i + 1][1]) for i in range(9)]
    T_.lobes, T_.racines_, T_.n0, T_.rt, T_.fut = lobes, B_, n0, rt, zt; return T_


def habiller(nom, T_, ecorce, feuilles, nb, taille, cellules, tris=9000, pas=.020, rmin=.020, cotes=((.022, 5), (.013, 4), (0, 3)), sillons=0.0, note="", n=2, pend=0.0, leger=(1700, .042, 1.5, .55), garde=1.0, noeuds=8, fin=.0, dernier=False):
    """The near model and the light one, from the same skeleton. leger: triangles of wood, girth under which twigs are drawn as threads, how much larger the sprigs, share of them kept."""
    r, g = random.Random(nom), T_.g; rt = T_.rt
    def relief_(x, y, z, rr):
        q = np.clip(rr / .13, .06, 1.6); w = np.clip(1.6 - z / max(rt * 5, .01), 0, 1); a = np.arctan2(y, x) - z * .3; return q * (-sillons * w * np.sin(a * 7 + 2 * np.sin(z * 2.1)) + .020 * bruit(x, y, z * .45, 5) + .0075 * bruit(x, y, z * .35, 21))
    c = [i for i in range(T_.n0, len(T_.P)) if T_.R[i] > max(.045, rt * .14)]; N_ = []
    for i in r.sample(c, min(noeuds, len(c))):
        d = T_.P[i] - T_.P[T_.pa[i]]; d = d / np.linalg.norm(d); u = _u(np.cross(d, g.normal(0, 1, 3))); N_.append((T_.P[i] + u * T_.R[i] * .95, min(.09, T_.R[i] * r.uniform(.4, .8))))
    bois = T_.bois(ecorce, rmin, pas, tris, relief_, N_, T_.racines_, fondu=.16); ram = T_.rameaux(ecorce, rmin, cotes, .42, 2.0); f, k = feuillir(T_, feuilles, nb, taille, cellules, r, n, pend, garde=garde); houppe(f, T_.lobes)
    t_, rm, gr, part = leger; b2 = T_.bois(ecorce, rm, max(pas * 1.9, .030), t_, relief_, (), T_.racines_, fondu=.16); r2 = T_.rameaux(ecorce, rm, ((.03, 4), (0, 3)), .9, 1.5, rmin=max(rm * .30, .010)); nb2 = [max(1, round(q * part)) for q in nb]; f2, k2 = feuillir(T_, feuilles, nb2, (taille[0] * gr, taille[1] * gr), cellules, r, 1, pend, garde=min(1.0, garde)); houppe(f2, T_.lobes); nt = lambda *o: sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o)
    print("%-16s bois %d rameaux %d feuilles %d (%d brins) | leger %d + %d + %d = %d" % (nom, nt(bois), nt(ram), nt(f), k, nt(b2), nt(r2), nt(f2), nt(b2, r2, f2)), flush=True)
    b2.location = r2.location = f2.location = (0, 0, 0); return [Piece(nom, [bois, ram], son="bois", note=note + " ; modèle à répéter, voir poses.json"), Piece(nom + "_feuilles", [f], son="feuillage", note="deux faces, découpe par l'alpha ; à poser avec " + nom), Piece(nom + "_leger", [b2, r2, f2], son="", note="le même, léger, à plus de douze mètres du joueur")]


def modele(H, R_, **k):
    """Registers a tree: picture taken by the moon from three quarters."""
    def deco(f):
        BUDGET[f.__name__] = 90000; d = max(H * 1.35, R_ * 2.6); return objet((-R_, -R_, -1.2), (R_, R_, H + 1.0), (d * .55, -d * .84, max(1.6, H * .34)), (0, 0, H * .50), "lune", angle=46, expo=.9, **k)(f)
    return deco


@modele(5.4, 4.2)
def olivier_a():
    """An olive tree of fifty years, its trunk in two strands, leaning."""
    T_ = pousser(3101, 5.2, .19, 1.35, 5, (1.5, 2.2), (1.2, 2.2), 1.05, penche=(.42, -.18), npts=1500, pas=.11, dk=.18, bout=.0044, bas=1.35, torsade=4, racines=5, tombant=.10); return habiller("olivier_a", T_, "ecorce_ancienne", "feuilles_olivier", (2, 3, 3), (.32, .52), (0, 0, 1, 1, 2, 2, 3), 6500, .017, .016, sillons=.010, note="olivier")


@modele(6.2, 5.0)
def olivier_b():
    """An old one, broad and hollow."""
    T_ = pousser(3112, 6.0, .33, 1.60, 6, (2.0, 3.0), (1.4, 2.5), 1.30, penche=(-.25, .20), npts=2100, pas=.12, dk=.19, bout=.0046, bas=1.5, torsade=6, racines=6, tombant=.09); return habiller("olivier_b", T_, "ecorce_ancienne", "feuilles_olivier", (2, 2, 3, 3), (.36, .56), (0, 0, 1, 1, 2, 2, 3), 8500, .019, .018, sillons=.014, note="vieil olivier")


@modele(7.6, 5.0)
def chene_vert_a():
    """Evergreen oak grown in the open: short trunk, dense dark head down to a man's height."""
    T_ = pousser(3201, 7.4, .30, 1.9, 8, (1.7, 2.9), (1.3, 3.6), 1.30, penche=(.25, .15), npts=2500, pas=.13, dk=.20, bout=.0046, bas=1.6, racines=6, tombant=.07); return habiller("chene_vert_a", T_, "ecorce_chene_vert", "feuilles_chene_vert", (2, 3, 3), (.38, .60), (0, 1, 2, 3), 7500, .020, .018, note="chêne vert")


@modele(5.6, 3.8)
def chene_vert_b():
    """Three stems from an old stump, cut for charcoal and grown again."""
    T_ = pousser(3215, 5.4, .16, .55, 6, (1.2, 2.0), (1.8, 3.4), 1.15, penche=(-.08, .05), npts=1800, pas=.12, dk=.19, bout=.0044, bas=.75, racines=6, tombant=.05); return habiller("chene_vert_b", T_, "ecorce_chene_vert", "feuilles_chene_vert", (2, 3), (.36, .58), (0, 1, 2, 3), 6500, .017, .016, note="chêne vert en cépée")


@modele(8.4, 4.0)
def frene():
    """Ash lopped every few years for the cattle, as they are around the Kabyle villages: a thick trunk, a head swollen by the cuts, and a spray of straight shoots; in November the leaves are going."""
    T_ = Arbre(3301); r, g = T_.r, T_.g; rt, zt = .30, 2.35; A = T_.membre([(0, 0, -.3), (.07, .02, .45), (.03, .08, 1.15)], rt * 1.30, rt * .90, pas=.11, tors=.03); A += T_.membre([tuple(T_.P[A[-1]]), (-.02, .12, 1.7), (.06, .05, zt)], rt * .90, rt * 1.18, A[-1], pas=.10, tors=.03)[1:]; n0 = len(T_.P); tete = []; lobes = [(.06, .05, 4.6, 2.2), (.6, .3, 5.9, 1.9), (-.6, -.2, 5.4, 1.9)]
    for j in range(6):                                                         # stumps of the head
        a = j * 1.047 + r.uniform(-.25, .25); q = T_.membre([tuple(T_.P[A[-2]]), (.06 + math.cos(a) * .26, .05 + math.sin(a) * .26, zt + .02 + r.uniform(-.06, .10)), (.06 + math.cos(a) * .44, .05 + math.sin(a) * .44, zt + .22 + r.uniform(-.05, .14))], .19, .155, A[-2], pas=.09); tete.append(q[-1])
    for j in range(25):
        o = tete[j % 6] if j < 20 else A[-1]; P0 = T_.P[o]; a = math.atan2(P0[1] - .05, P0[0] - .06) + r.uniform(-.75, .75) if j < 20 else r.uniform(0, 6.28); L = r.uniform(2.6, 5.4) * (1.05 if j >= 20 else 1); ou = r.uniform(.16, .46) if j < 20 else .16; e = (math.cos(a), math.sin(a)); f = lambda t: (P0[0] + e[0] * ou * L * t ** .72, P0[1] + e[1] * ou * L * t ** .72, P0[2] + L * t * (1 - .10 * t)); i0 = len(T_.P); T_.membre([tuple(P0), f(.12), f(.40), f(.72), f(1)], r.uniform(.034, .060), .009, o, pas=.13, tors=.014)
        for k in range(i0 + 7, len(T_.P), 2):                                    # side shoots, facing pairs, each pair across the last
            if r.random() < .78:
                d = _u(T_.P[k] - T_.P[k - 1]); u = _u(np.cross(d, (math.cos(k * 1.57), math.sin(k * 1.57), .2)))
                for sg in (-1, 1):
                    l = r.uniform(.25, .80) * (1.1 - .6 * (k - i0) / (len(T_.P) - i0 + 1)); v = d * .75 + u * sg * .75; T_.membre([tuple(T_.P[k]), tuple(T_.P[k] + v * l * .5), tuple(T_.P[k] + v * l + np.array((0, 0, l * .12)))], .0085, .0045, k, pas=.12, tors=.006)
    T_.girth(.0046, 2.2); T_.lobes, T_.n0, T_.rt, T_.fut = lobes, n0, rt, zt; T_.racines_ = []
    for j in range(7):
        a = j * .9 + r.uniform(-.3, .3); e = np.array((math.cos(a), math.sin(a), 0)); L = r.uniform(.7, 1.15); T_.racines_ += [(tuple(e * .16 + (0, 0, .45)), tuple(e * L * .52 + (0, 0, .05)), .14, .085), (tuple(e * L * .52 + (0, 0, .05)), tuple(e * L + (0, 0, -.12)), .085, .035)]
    return habiller("frene", T_, "ecorce_frene", "feuilles_frene", (1, 2, 2), (.42, .66), (0, 0, 1, 2, 2, 3), 8000, .020, .016, note="frêne étêté pour nourrir les bêtes", garde=.80, noeuds=16, sillons=.016, leger=(2100, .024, 1.35, .60))


def buisson(nom, graine, H, R_, tiges, npts, mat_="feuilles_lentisque", ecorce="ecorce_chene_vert", taille=(.28, .44), note="lentisque", nb=(3, 4), pas=.085):
    """Many stems from one stump, leaves down to the ground. The near model, and one that is almost only leaves."""
    T_ = Arbre(graine); r, g = T_.r, T_.g; c = T_.noeud((0, 0, -.14), -1, .05); n0 = 1; lobes = []
    for j in range(tiges):
        a = j * 2.399 + r.uniform(-.3, .3); u = (.25 + .75 * (j / tiges)) * R_ * .62; h = H * (.80 - .42 * (j / tiges) ** 1.5) * r.uniform(.85, 1.1); T_.membre([(0, 0, -.14), (math.cos(a) * u * .30, math.sin(a) * u * .30, h * .30), (math.cos(a) * u * .75, math.sin(a) * u * .75, h * .68), (math.cos(a) * u, math.sin(a) * u, h)], .024, .009, c, pas=pas, tors=.02); lobes.append((math.cos(a) * u * 1.05, math.sin(a) * u * 1.05, h * .92, R_ * r.uniform(.34, .46)))
    pts = []
    while len(pts) < npts:
        v = g.uniform(-1, 1, 3); l = np.linalg.norm(v); X, Y, Z_, q = lobes[g.integers(len(lobes))]
        if l < 1 and g.random() < .3 + .7 * l:
            p = np.array((X, Y, Z_)) + v * (q, q, q * .85)
            if .12 < p[2] < H * 1.05:
                pts.append(p)
    T_.coloniser(pts, pas=pas, di=.8, dk=.13, monte=.04, inertie=.5, hasard=.25, interdit=lambda p: p[2] < .06, tours=90, depuis=n0); T_.girth(.0036, 2.3); T_.lobes = lobes; T_.rt = .06; f, k = feuillir(T_, mat_, nb, taille, (0, 1, 2, 3), r, 2); houppe(f, lobes); ram = T_.rameaux(ecorce, 9, ((.014, 5), (.007, 4), (0, 3)), .20, 2.0); r2 = T_.rameaux(ecorce, 9, ((0, 3),), 1.2, 1.5, rmin=.0160); f2, k2 = feuillir(T_, mat_, (1, 2, 2), (taille[0] * 1.45, taille[1] * 1.45), (0, 1, 2, 3), r, 1, garde=.85); houppe(f2, lobes); nt = lambda *o: sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o); print("%-16s bois %d feuilles %d | leger %d + %d" % (nom, nt(ram), nt(f), nt(r2), nt(f2)), flush=True)
    return [Piece(nom, [ram, f], son="feuillage", note=note + " ; modèle à répéter, voir poses.json"), Piece(nom + "_leger", [r2, f2], son="", note="le même, léger, à plus de huit mètres du joueur")]


@modele(2.0, 1.9)
def lentisque_a():
    return buisson("lentisque_a", 3401, 1.55, 1.25, 11, 620)


@modele(1.4, 1.5)
def lentisque_b():
    return buisson("lentisque_b", 3402, 1.00, 1.00, 9, 380)


@modele(3.0, 2.3)
def lentisque_c():
    return buisson("lentisque_c", 3403, 2.30, 1.55, 13, 900, taille=(.32, .48))


# ------------------------------------------------------------------ the forest of Akfadou
def zeen(nom, graine, H, rt, fut, nb, portee, monte, lobe, fleche, tris, note, brins=(2, 3, 4), garde=1.0, taille=(.62, .98), npts=2600, leger=(1900, .075, 1.55, .5), cellules=(0, 1, 1, 2, 2, 3), racines=8, penche=(.3, .1), pas=.27, sillons=.05):
    """Zean oak grown in the forest: a tall trunk, limbs only from the first fork up, a broken-looking crown that keeps its dead leaves."""
    T_ = pousser(graine, H, rt, fut, nb, portee, monte, lobe, fleche, penche, (.02, .92), npts, pas, pas * 1.25, .0085, 2.30, racines, bas=fut * .92, plat=.75, tombant=.03, hasard=.30); return habiller(nom, T_, "ecorce_zeen", "feuilles_zeen", brins, taille, cellules, tris, .034, .034, ((.05, 5), (.024, 4), (0, 3)), sillons, note, 1, .05, leger, garde, 14)


@modele(23.0, 11.0)
def zeen_a():
    """One of the old ones, four centuries: a man cannot put his arms round half of it."""
    return zeen("zeen_a", 3506, 21.5, .82, 5.4, 11, (4.2, 7.2), (2.4, 5.8), 2.7, .74, 18000, "vieux chêne zéen", npts=4200, racines=10, sillons=.09, garde=.60, pas=.30)


@modele(19.0, 7.5)
def zeen_b():
    return zeen("zeen_b", 3512, 17.5, .40, 6.4, 9, (2.6, 4.8), (2.0, 4.6), 2.0, .78, 12000, "chêne zéen", garde=.62, npts=3000, penche=(-.45, .30), racines=7)


@modele(12.0, 4.0)
def zeen_c():
    """A young one that has shot up looking for the light."""
    return zeen("zeen_c", 3523, 11.5, .135, 4.6, 6, (1.1, 2.0), (1.2, 2.6), 1.05, .80, 6500, "jeune chêne zéen", npts=1600, penche=(.35, -.40), racines=5, pas=.20, taille=(.50, .80), garde=.66, leger=(1100, .040, 1.5, .55), sillons=.0, cellules=(0, 0, 1, 1, 2))


@modele(10.0, 3.0)
def zeen_mort():
    """Dead on its feet, its head gone in a storm: stubs of limbs, bark coming off."""
    T_ = Arbre(3534); r, g = T_.r, T_.g; rt = .42; A = T_.membre([(0, 0, -.3), (.05, .03, 2.0), (.22, -.05, 4.6), (.18, .10, 7.4), (.30, .16, 9.0)], rt * 1.05, rt * .62, pas=.20, tors=.03); n0 = len(T_.P)
    for j in range(8):
        i = A[int(len(A) * (.42 + .54 * j / 7))]; a = j * 2.4 + r.uniform(-.4, .4); L = r.uniform(.45, 2.3); P0 = T_.P[i]; f = lambda u, v: (P0[0] + math.cos(a) * L * u, P0[1] + math.sin(a) * L * u, P0[2] + L * v); T_.membre([tuple(P0), f(.4, .15), f(.75, .42), f(1, .52)], r.uniform(.09, .17), r.uniform(.035, .07), i, pas=.14, tors=.05)
    for i in list(range(n0, len(T_.P))):
        if r.random() < .10:
            a = r.uniform(0, 6.28); P0 = T_.P[i]; L = r.uniform(.2, .7); T_.membre([tuple(P0), (P0[0] + math.cos(a) * L * .5, P0[1] + math.sin(a) * L * .5, P0[2] + .05), (P0[0] + math.cos(a) * L, P0[1] + math.sin(a) * L, P0[2] + r.uniform(-.1, .3))], .028, .009, i, pas=.10, tors=.04)
    T_.girth(.02, 2.2, 1.0); T_.rt = rt; T_.lobes = [(0, 0, 5, 2)]; T_.n0 = n0; B_ = []
    for j in range(8):
        a = j * .785 + r.uniform(-.3, .3); e = np.array((math.cos(a), math.sin(a), 0)); L = r.uniform(1.0, 1.7); B_ += [(tuple(e * .22 + (0, 0, .7)), tuple(e * L * .5 + (0, 0, .06)), .20, .13), (tuple(e * L * .5 + (0, 0, .06)), tuple(e * L + (0, 0, -.2)), .13, .05)]
    z_ = 8.35
    def relief_(x, y, z, rr):
        q = np.clip(rr / .13, .06, 1.6); a = np.arctan2(y, x); return q * (-.05 * np.clip(1.5 - z / 2.2, 0, 1) * np.sin(a * 7 + 2 * np.sin(z * 2.1)) + .022 * bruit(x, y, z * .45, 5) + .008 * bruit(x, y, z * .35, 21)) + np.maximum(0, z - z_ - .45 * bruit(x, y, z * .15, 3.5) - .5 * np.abs(np.sin(a * 2.5))) * -.8      # torn head
    o = []
    for t_, pas, rm in ((9000, .030, .010), (1500, .055, .025)):
        o.append(T_.bois("ecorce_zeen", rm, pas, t_, relief_, (), B_, fondu=.16)); o[-1].location = (0, 0, 0)
    print("zeen_mort", [sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o], flush=True); return [Piece("zeen_mort", [o[0]], son="bois", note="chêne mort, étêté par une tempête ; modèle à répéter, voir poses.json"), Piece("zeen_mort_leger", [o[1]], son="", note="le même, léger")]


@modele(4.6, 2.2)
def houx():
    """Holly under the oaks, dark all year, taller than a man."""
    return buisson("houx", 3541, 3.3, 1.35, 10, 1100, "feuilles_houx", "ecorce_frene", (.30, .46), "houx et ses baies", (2, 3), .11)


def touffe(nom, graine, nb, H):
    """Bracken: every frond on its own stalk, bent over by the rain. The bare stalk is mostly in the ground: too thin to be seen from afar, the blade would seem to float."""
    r = random.Random(graine); out = []
    for n_, k_, m in ((nb, 1.0, 2), (nb, 1.0, 1)):
        f = Feuillage("fougere_aigle"); r = random.Random(graine); lob = [(0, 0, H * .35, H)]
        for i in range(n_):
            a = i * 2.399 + r.uniform(-.4, .4); q = .10 + .30 * H * math.sqrt(i / nb); inc = r.uniform(.22, .92) + .30 * (i / nb) + (.22 if m == 1 else 0); d = Vector((math.cos(a) * math.sin(inc), math.sin(a) * math.sin(inc), math.cos(inc))); y = d; z = Vector((-math.cos(a) * math.cos(inc), -math.sin(a) * math.cos(inc), math.sin(inc))); z = (z + Vector((r.gauss(0, .2), r.gauss(0, .2), 0))).normalized(); x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector((math.cos(a) * q * .5, math.sin(a) * q * .5, 0)) - d * H * (.13 if m == 2 else .22); f.feuille(M, r.choice((0, 0, 1, 2, 2, 3)), H * r.uniform(.80, 1.12) * k_, r.uniform(.05, .35), r.uniform(.35, .95), n=m)
        out.append(houppe(f.objet(), lob))
    nt = lambda q: sum(len(p.vertices) - 2 for p in q.data.polygons); print("%-16s %d | leger %d" % (nom, nt(out[0]), nt(out[1])), flush=True); return [Piece(nom, [out[0]], son="feuillage", note="fougère aigle rouillée ; modèle à répéter, voir poses.json"), Piece(nom + "_leger", [out[1]], son="", note="la même, légère")]


@modele(1.8, 2.0)
def fougere_a():
    return touffe("fougere_a", 3551, 20, 1.15)


@modele(1.3, 1.5)
def fougere_b():
    return touffe("fougere_b", 3552, 13, .80)


def lointain(nom, graine, H, rt, fut, nb, portee, monte, lobe, fleche, part, penche=(.3, .1)):
    """A zean oak for the back of the wood: still a real trunk, real limbs and leaves all round, for a few hundred triangles."""
    T_ = pousser(graine, H, rt, fut, nb, portee, monte, lobe, fleche, penche, (.02, .92), 420, .48, .60, .016, 2.2, 4, bas=fut * .92, plat=.75, tombant=.03, hasard=.30); r = random.Random(nom); b = T_.bois("ecorce_zeen", .055, .10, 520, lambda x, y, z, rr: 0 * x, (), T_.racines_, fondu=.16); f, k = feuillir(T_, "feuilles_zeen", (1, 2), (1.5, 2.3), (0, 1, 1, 2, 2, 3), r, 1, .05, garde=part); houppe(f, T_.lobes); print("%-16s bois %d feuilles %d" % (nom, sum(len(p.vertices) - 2 for p in b.data.polygons), k * 2), flush=True); b.location = (0, 0, 0)
    return [Piece(nom, [b, f], son="", note="chêne zéen pour le fond du bois, à plus de vingt mètres ; modèle à répéter, voir poses.json")]


@modele(21.0, 9.0)
def zeen_loin_a():
    return lointain("zeen_loin_a", 3561, 19.5, .46, 6.8, 8, (3.0, 5.2), (2.2, 5.0), 2.2, .78, .8)


@modele(18.0, 7.0)
def zeen_loin_b():
    return lointain("zeen_loin_b", 3572, 16.0, .30, 6.2, 6, (2.2, 3.8), (1.8, 4.2), 1.8, .80, .8, (-.5, .2))


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
