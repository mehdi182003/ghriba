"""Pieces that the puzzles needed and that no place had: keys, broken chain, steam, half bracelet tied in hair, stones, ropes, flooded pit. Each goes in the folder of its place.

usage: objets_enigmes.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_enigmes.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
import atelier
from objets_tala import *
from objets_cour import CX1, CZ, PORTAIL
from objets_cour import sol as sol_cour
from objets_facade import sol as sol_rue
from objets_rue import bloc
import objets_bain as bain
import objets_cuisine as cuis
import objets_sous_sol as cave
from objets_petits import BRY
import textures_enigmes

AVANT = set(ATELIER)
SIZE.update(TAILLE_M)
for k in ("buee_vitre", "buee_cuisine", "buee_miroir"):
    if k not in atelier.DECOUPES:
        atelier.DECOUPES += (k,)


def surfaces_de(l, *noms):
    o = charger(l, noms); t = [arbre(q) for q in o]
    for q in o:
        bpy.data.objects.remove(q)
    return t


def bas(objs):
    return min(v.co.z for o in objs for v in o.data.vertices)


# ------------------------------------------------------------------ street: under the pot of dead basil
lieu("facade")
POT = (-1.04, -.47, .10, .190)                                                 # middle, turn and width of the tin (objets_facade.pots_fleurs)


def cle_plate(l, tete, ep, crans, mat, graine, lame=.0078):
    """Flat key lying on its side, bow towards +y: milled groove, cuts of its own, a stamped ring round the hole."""
    r = tete / 2
    def f(x, y, z):
        q = np.hypot(x * .94, y - r); d = sunion(q - r, np.maximum(np.maximum(np.abs(x) - lame / 2, y - .003), -(y + l)), .0022)              # bow and blade
        d = np.maximum(d, -(np.hypot(x, y - r * 1.30) - r * .30)); t = -(y + .004)
        for a, h, w in crans:                                                  # cuts, each with its slopes
            d = np.maximum(d, -np.maximum(np.abs(t - a) - w - np.clip(h - lame / 2 - x, 0, 1) * .8, x + lame / 2 - h))
        d = np.maximum(d, (-(y + l) + np.abs(x) * .75) * .78); e = np.abs(z) - ep / 2      # pointed end, thickness
        g = np.maximum(np.abs(x - lame * .16) - lame * .085, y - .001); e = np.maximum(e, -np.maximum(g, -(np.abs(z) - ep * .22))); k = np.abs(q - r * .80) - .00035; e = np.maximum(e, -np.maximum(k, -(np.abs(z) - ep * .5 + .00022)))
        return np.maximum(d, e) + .00007 * bruit(x, y, z, 300, graine % 2)
    return solide(f, (-r - .002, -l - .002, -ep), (r + .002, tete + .002, ep), .00055, mat, 2100, "cle")


@objet((-1.20, -.66, -.45), (-.86, -.30, -.36), (-.90, -.74, -.08), (-1.035, -.478, -.405), (-1.45, -.80, .1), angle=19, expo=.4)
def cle_secours():
    """The spare key and the small one of the letter box, on a loop of fence wire, pressed for years into the earth under the tin; its square of rust, white roots, woodlice."""
    x0, y0, a, w = POT; r = random.Random(1717); z0 = float(sol_rue(x0, y0)) - .004; M = Tr(x0, y0, z0) @ Rz(a); inv = M.inverted(); T = surfaces_de("facade", "rue_sol"); H = lambda x, y: np.vectorize(lambda p, q: touche(T, tuple((M @ Vector((p, q, 0))).to_2d()) + (.3,), (0, 0, -1), Vector((0, 0, z0))).z - z0)(x, y)      # the ground as it was delivered
    # keys, in the frame of the tin
    K = [poser([cle_plate(.0300, .0245, .0022, ((.0052, .0024, .0011), (.0100, .0012, .0011), (.0148, .0030, .0010), (.0196, .0018, .0011), (.0244, .0026, .0010)), "fer_cle", 3)], M=Tr(-.012, -.004, .0052) @ Rz(.55) @ Rx(.02)), poser([cle_plate(.0190, .0170, .0014, ((.0046, .0020, .0008), (.0088, .0010, .0008), (.0130, .0022, .0008)), "laiton", 9, .0062)], M=Tr(.014, .004, .0058) @ Rz(-.80) @ Rx(-.10))]
    c1, c2 = Tr(-.012, -.004, .0052) @ Rz(.55) @ Vector((0, .0159, 0)), Tr(.014, .004, .0058) @ Rz(-.80) @ Vector((0, .0111, 0)); m = (c1 + c2) / 2 + Vector((0, .010, 0)); R_ = .0165; n = 26; an = []
    for i in range(n + 1):                                                     # one turn and a half of galvanised wire, its two ends twisted together
        t = -1.9 + i / n * (2 * PI + .5); an.append((m.x + R_ * math.cos(t) * 1.10, m.y + R_ * math.sin(t), .0062 + .0030 * math.sin(t * 2 + 1) + .0012 * i / n))
    fil_ = [tube(spline(an, 3), .00062, "zinc_galva", 6)]; b = Vector(an[-1]); f2 = [tube(spline([tuple(b + Vector((.0008 * math.cos(t * 2.4 + k * PI), .0030 * t, .0008 * math.sin(t * 2.4 + k * PI)))) for t in np.linspace(0, 4, 13)], 2), .00060, "zinc_galva", 5) for k in (0, 1)]
    q = [o for k in K for o in k] + fil_ + f2; dz = float(H(0, .01)); P = [Piece("cle_secours", poser(q, M=M @ Tr(0, .004, dz + .0002)), "libre", masse=.022, son="clé", montre=1, note="clé de secours de la porte d'entrée, et petite clé de laiton de la boîte aux lettres, sur le même fil de fer : une seule prise ouvre les deux")]
    # the print of the tin: a square of damp bare earth, a rim pushed up, flakes of rust
    X = np.r_[np.linspace(-.130, -.0875, 14), np.linspace(-.080, .080, 24), np.linspace(.0875, .130, 14)]
    def terre(x, y):
        e = np.maximum(np.abs(x), np.abs(y)) - w / 2; c = np.hypot(np.maximum(np.abs(x) - w / 2 + .010, 0), np.maximum(np.abs(y) - w / 2 + .010, 0)) - .010; e = np.where(c > 0, c, e); g = np.where(e < 0, .0009 + .0005 * bz((x, y), 60, 3), .0009 + .0024 * np.exp(-((e - .004) / .0060) ** 2) * (1 + .9 * bz((x, y), 34, 5))); return H(x, y) + g - .0034 * np.clip((e - .010 - .016 * bz((x, y), 26, 7)) / .018, 0, 1)
    o = [nappe("empreinte", terre, X, X, "cour_terre")]; zt = lambda x, y: float(terre(np.array(x), np.array(y)))
    for i in range(64):                                                        # flakes left by the rim of the tin
        s_ = r.randrange(4); t = r.uniform(-w / 2, w / 2); e = w / 2 + r.gauss(-.001, .0022); x, y = ((t, e), (t, -e), (e, t), (-e, t))[s_]; g = r.uniform(.0014, .0050); pt = [(g * r.uniform(.6, 1) * math.cos(b_), g * r.uniform(.6, 1) * math.sin(b_)) for b_ in np.linspace(0, 5.2, 5)]; q = make("ecaille", [(u, v, z_) for z_ in (0, .0007) for u, v in pt], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k) for k in range(5)], "fer_rouille"); boxuv(q); q["uv"] = 1; o += poser([q], M=Tr(x, y, zt(x, y) + .0004) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.35, .35)))
    for i in range(9):                                                         # roots that came out through the holes of the bottom, flattened, looking for water
        x, y, b_ = r.gauss(0, .045), r.gauss(-.02, .045), r.uniform(0, 6.28); L = []; dv = r.gauss(0, 8)
        for k in range(r.randint(10, 26)):
            if max(abs(x), abs(y)) > w / 2 - .006:
                break
            L.append((x, y, zt(x, y) + .0004)); b_ += dv * .004 + r.gauss(0, .28); x += .004 * math.cos(b_); y += .004 * math.sin(b_)
        if len(L) > 4:
            o.append(tube(L, [.00055 * (1 - .75 * k / len(L)) for k in range(len(L))], "ail_tresse", 4))
    for x, y, b_, roule in ((.062, -.052, .8, 0), (.050, -.066, 2.6, 0), (-.058, .060, 4.0, 1), (-.070, -.030, 1.2, 0)):      # woodlice: seven plates, one rolled up
        if roule:
            q = [tour([(0, -.0021), (.0013, -.0017), (.0021, -.0002), (.0014, .0016), (0, .0021)], "noir_use", 12)]; G = Tr(x, y, zt(x, y) + .0018)
        else:
            q = [solide(lambda u, v, z: ellips(u, v, z, (0, 0, 0), (.0021, .0046, .0016)) - .00016 * np.abs(np.sin(v * 2300)), (-.003, -.0056, -.0003), (.003, .0056, .0022), .00042, "noir_use", 420, "cloporte")]; q += [tube([(s_ * .0006, .0042, .0006), (s_ * .0016, .0058, .0010), (s_ * .0024, .0066, .0004)], .00014, "noir_use", 3) for s_ in (-1, 1)]; G = Tr(x, y, zt(x, y) + .0002) @ Rz(b_)
        o += poser(q, M=G)
    P.append(Piece("empreinte_pot", poser(o, M=M), son="terre", note="empreinte du bidon : terre nue, cerne de rouille, racines, cloportes ; ne se voit que si pot_fleurs_1 est déplacé")); return P


# ------------------------------------------------------------------ yard: the chain after the axe
lieu("cour")


@objet((6.72, 9.05, -.20), (7.30, 9.75, .02), (6.20, 8.72, .52), (6.98, 9.40, -.08), (6.3, 9.9, 1.3), angle=34, expo=.4, fond=("cour_sol", "portail_g", "portail_d", "gonds_portail"))
def chaine_cassee():
    """Where the chain fell: a loose heap, the new padlock still shut on it, and one link opened by the axe."""
    r = random.Random(2111); zs = lambda x, y: float(sol_cour(x, y)); P0 = [(7.17, 9.60), (7.10, 9.55), (7.04, 9.46), (7.06, 9.37), (7.13, 9.34), (7.16, 9.41), (7.09, 9.47), (6.99, 9.45), (6.96, 9.36), (7.02, 9.29), (7.11, 9.27), (7.15, 9.33), (7.07, 9.40), (6.95, 9.42), (6.89, 9.35), (6.91, 9.26), (6.86, 9.20)]
    C = np.array([p for p in spline([(x, y, 0) for x, y in P0], 14)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]; l, e = .0265, .0040; n = int(s[-1] / l); at = lambda t: np.array([np.interp(t, s, C[:, k]) for k in (0, 1)]); Q = [at((i + .5) * l) for i in range(n)]; Z = []
    for i, q in enumerate(Q):                                                  # each link rests on the ground or on the ones already there
        z = zs(*q) + (e * 1.05 if i % 2 == 0 else l * .30)
        for j in range(i - 2):
            d = np.linalg.norm(q - Q[j])
            if d < .021:
                z = max(z, Z[j] + math.sqrt(max(0, .021 ** 2 - d * d)) * .55)
        Z.append(z if i < 1 else max(z, Z[-1] - .007))
    for i in range(n - 2, -1, -1):
        Z[i] = max(Z[i], Z[i + 1] - .007)
    o = []; coupe = n - 1
    for i in range(n):
        d = at((i + 1) * l) - at(i * l); a = math.atan2(d[1], d[0]); dz = (Z[min(i + 1, n - 1)] - Z[max(i - 1, 0)]) / 2; roule = (r.uniform(-.30, .30) if i % 2 == 0 else r.choice((-1, 1)) * r.uniform(.85, 1.25)); h, w = l * .5 + e * 1.6, l * .32; G = Tr(Q[i][0], Q[i][1], Z[i]) @ Rz(a) @ Ry(-math.asin(max(-.7, min(.7, dz / l)))) @ Rx(roule)
        if i in (0, coupe):                                                    # the link that took the blow is in two halves, one at each end
            B_ = [(math.copysign(max(0, h - w), math.cos(g)) + w * math.cos(g), w * math.sin(g) * (1 + .20 * max(0, math.cos(g))), 0) for g in np.linspace(PI * .62, PI * 1.72, 12)]; q = [tube(B_, [e * .8] + [e] * 10 + [e * .72], "fer_rouille", 9)]
            for k, f in ((0, -1), (-1, 1)):                                    # bright metal where the edge went through
                p, p2 = Vector(B_[k]), Vector(B_[1 if k == 0 else -2]); t = (p - p2).normalized(); q.append(poser([tour([(e * .92, -.0006), (e * .80, .0010), (e * .35, .0022), (0, .0019)], "chrome", 10)], M=Tr(p) @ t.to_track_quat("Z", "Y").to_matrix().to_4x4())[0])
            o += poser(q, M=G)
        else:
            B_ = [(math.copysign(max(0, h - w), math.cos(g)) + w * math.cos(g), w * math.sin(g), 0) for g in np.linspace(0, 2 * PI, 13)[:-1]]; m = 6; V = []
            for k, p in enumerate(B_):
                t = (Vector(B_[(k + 1) % 12]) - Vector(B_[k - 1])).normalized(); u = Vector((0, 0, 1)); v = t.cross(u); V += [tuple(Vector(p) + (v * math.cos(2 * PI * j / m) + u * math.sin(2 * PI * j / m)) * e) for j in range(m)]
            q = make("maillon", V, [(k * m + j, ((k + 1) % 12) * m + j, ((k + 1) % 12) * m + (j + 1) % m, k * m + (j + 1) % m) for k in range(12) for j in range(m)], "fer_rouille", True); boxuv(q); q["uv"] = 1; o += poser([lisser(q, 60)], M=G)
    k = [q for q in charger("cour", ["cadenas_portail"])]; c = Vector(carnet("cour")["cadenas_portail"]["origine"]); k[0]["uv"] = 1; k[0]["room"] = "cour"; k[0]["mat"] = "laiton"; poser(k, M=Ry(PI / 2) @ Tr(-c)); z = zs(6.965, 9.30); poser(k, M=Rz(2.35)); poser(k, M=Tr(6.975, 9.318, z - bas(k) + .0062)); return [Piece("chaine_portail_cassee", o, "rechange", masse=1.4, son="métal", note="remplace chaine_portail et cadenas_portail quand la hachette a frappé ; le maillon coupé est en deux morceaux, un à chaque bout"), Piece("cadenas_tombe", k, "rechange", masse=.18, son="métal", note="le cadenas neuf, toujours fermé, tombé avec la chaîne")]


# ------------------------------------------------------------------ kitchen: the word in the steam
lieu("cuisine")


def buee(l, h, mat, u=(0, 1), v=(0, 1)):
    q = make("buee", [(-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0)], [(0, 1, 2, 3)], mat, False, [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])]); q["uv"] = 1; return q


@objet((2.95, 3.66, 1.20), (3.95, 3.80, 2.16), (3.32, 2.55, 1.66), (3.40, 3.74, 1.62), (2.7, 2.9, 2.2), haut=True, angle=46, expo=.6, fond=("fenetre_cuisine", "battant_cuisine_g", "battant_cuisine_d"))
def buee_fenetre():
    """Steam on the three panes that are left. A finger had already been over the big one."""
    x0, x1, z0, z1 = cuis.FEN; cx = (x0 + x1) / 2; zb = z0 + .016; W, H_ = x1 - x0, z1 - zb; F_ = Matrix(((1, 0, 0, cx), (0, 0, -1, cuis.KY1 + .170), (0, 1, 0, (zb + z1) / 2), (0, 0, 0, 1))); lw, lh = (W - .092) / 2 - .003, H_ - .092 - .006; ga, gb = (lh * .12 - .010 + lh / 2 - .044), (lh / 2 - .044 - lh * .12 - .010); P = []
    for s, n in ((-1, "g"), (1, "d")):
        G = F_ @ Tr(s * (lw / 2 + .0015), 0, .010); l = lw - .081; q = poser([buee(l, ga, "buee_cuisine" if n == "g" else "buee_vitre", (0, 1) if n == "g" else (.1, .1 + l / .4), (0, 1) if n == "g" else (0, ga / .4))], (0, -lh / 2 + .044 + ga / 2, .0006))
        if n == "g":
            q += poser([buee(l, gb, "buee_vitre", (.4, .4 + l / .4), (.3, .3 + gb / .4))], (0, lh / 2 - .044 - gb / 2, .0006))
        P.append(Piece("buee_cuisine_" + n, poser(q, M=G), "rechange", son="", note="solidaire de battant_cuisine_%s ; voile translucide à faire monter en fondu quand la bouilloire chauffe%s" % (n, " ; « شوفي ورا الإزار », regarde derrière le drap, écrit au doigt" if n == "g" else "")))
    return P


# ------------------------------------------------------------------ washroom: the drawing in the steam, what the hair was holding
lieu("salle_eau")


@objet((6.95, 2.70, 1.22), (7.06, 3.20, 1.90), (6.30, 2.95, 1.56), (7.05, 2.95, 1.56), (6.2, 2.5, 2.0), haut=True, angle=52, expo=.5, fond=("miroir_eau",))
def buee_miroir_eau():
    """Steam on the mirror over the basin, once the newspaper is off and the water heater lit."""
    y0, y1, z0, z1 = bain.MIR; G = Matrix(((0, 0, -1, bain.SX1 - bain.TU), (-1, 0, 0, (y0 + y1) / 2), (0, 1, 0, (z0 + z1) / 2), (0, 0, 0, 1))); return [Piece("buee_miroir_eau", poser([buee(y1 - y0 - .004, z1 - z0 - .004, "buee_miroir")], M=G @ Tr(0, 0, .0076)), "rechange", son="", note="voile translucide à faire monter en fondu quand le chauffe-bain est allumé et le journal arraché ; dessin au doigt : la baignoire, ce qui en sort, un bracelet coupé en deux")]


@objet((5.62, 1.78, .08), (6.05, 2.10, .24), (5.99, 2.06, .60), (5.835, 1.950, .145), (5.72, 2.06, .72), angle=31, expo=.5, fond=("baignoire",))
def bracelet_cheveux():
    """The first half of the bracelet, as it comes out of the waste: hair wound and knotted round the silver, a tail that still drips."""
    from meches import Chevelure, lisse_, fin
    def autour(Q):
        """Away from the band, all round its section."""
        c = Q[:, :2] / (np.linalg.norm(Q[:, :2], axis=1)[:, None] + 1e-9) * (.0332 + .0012); v = np.c_[Q[:, :2] - c, Q[:, 2] - np.clip(Q[:, 2], -BRY / 2 + .001, BRY / 2 - .001)]; return v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9), np.ones(len(Q))
    b = bracelet(1); d = tranche(b, (0, 0, 0), (0, 1, 0), -1); [bpy.data.objects.remove(q) for q in b]; r = random.Random(1959); R0 = .0332; G = Chevelure(autour, 4); h = BRY / 2 + .0016
    def tour_(a0, a1, n, e, k):
        """Coils round the band, from the angle a0 to a1."""
        t = np.linspace(0, 1, 60 * n); a = a0 + (a1 - a0) * t + .05 * np.sin(t * 9 + k); f = 2 * PI * n * t + k; c = np.cos(f); s_ = np.sin(f); q = R0 + .0012 + (.0040 + e) * np.sign(c) * np.abs(c) ** .55; return np.stack([np.cos(a) * q, np.sin(a) * q, np.sign(s_) * np.abs(s_) ** .55 * (h + e)], 1)
    noeud = -PI / 2 + .25
    for k in range(9):                                                         # tight winding round the middle, knots
        P = tour_(noeud - r.uniform(.10, .30), noeud + r.uniform(.10, .34), r.randint(2, 4), .0004 + .00045 * k, r.uniform(0, 6.28)); q, t = fin(lisse_(P, 1), .0022); G.boucle(q, np.full(len(q), r.uniform(.0014, .0024)), 3, .0004, pas=.0022, lon=(.05, .16))
    for k in range(3):                                                         # loose turns further on
        P = tour_(noeud + .3 + .25 * k, noeud + 1.0 + .30 * k, 1, .0014, r.uniform(0, 6.28)); q, t = fin(P, .0022); G.boucle(q, np.full(len(q), .0011), 2, .0004, pas=.0022, lon=(.05, .12))
    A0 = np.array((math.cos(noeud) * (R0 + .004), math.sin(noeud) * (R0 + .004), 0))
    G.nor = lambda Q: (np.tile(np.array((0, 0, 1.0)), (len(Q), 1)), np.ones(len(Q))); zb = -h - .0005
    TT = []
    for k in range(78):                                                        # the tails, let down on the enamel, drawn towards the waste: many thin locks that share, cross and stick to one another
        clan = k % 6; lon = r.uniform(.05, .19) if k < 60 else r.uniform(.02, .06); a = noeud - .15 + (clan - 2.5) * .17 + r.gauss(0, .06 if k < 60 else .8); L = [A0 + np.array((r.gauss(0, .003), r.gauss(0, .003), r.uniform(-.004, .006)))]; f, p_ = 13 + 4 * (clan % 3) + r.gauss(0, 1.5), clan * 1.3 + r.gauss(0, .25); s_ = 0; g = (-.6, .5, -.2, .7, .1, -.8)[clan] + r.gauss(0, .10); et = r.gauss(0, .0035)
        while s_ < lon:
            s_ += .003; b_ = a + .50 * math.sin(s_ * f + p_) + g * s_ / .10 + .22 * noise.noise(Vector((s_ * 60, k, 0))); q = L[-1] + np.array((math.cos(b_) - et * 8 * math.sin(b_) * (1 if s_ < .03 else 0), math.sin(b_) + et * 8 * math.cos(b_) * (1 if s_ < .03 else 0), 0)) * .003; q[2] = max(zb + .0004 + .0012 * (k % 5) / 4, q[2] - .0013 - .0008 * (k % 2)); L.append(q)
        q, t = fin(lisse_(np.array(L), 2), .0030); u = t / t[-1]; TT.append((clan, q)); e = r.uniform(.0007, .0017) * np.interp(u, [0, .2, .7, 1], [.9, 1, .6, .05]); et_ = np.clip((zb + .004 - q[:, 2]) / .003, 0, 1)
        G.boucle(q, e, 3 if k < 60 else 2, .0004, pas=.0030, lon=(.04, .12), etale=et_)
    for k in range(120):                                                       # hairs between the locks
        c_ = r.randrange(6); Z = [q for d_, q in TT if d_ == c_ and len(q) > 18]
        if len(Z) > 1:
            m, n_ = r.sample(Z, 2); u0 = r.uniform(0, .5); G.voile(m, n_, r.uniform(.0025, .006), None, (u0, min(1, u0 + r.uniform(.3, .5))), pas=.003, tol=.0004)
    for k in range(46):
        c_, q = r.choice(TT); q = np.array(q) + np.array((r.gauss(0, .004), r.gauss(0, .004), .0004)); w = np.linspace(0, 1, len(q))[:, None]; q = q + np.array((r.gauss(0, .012), r.gauss(0, .012), 0)) * w ** 2; G.cheveu(q, r.uniform(.00013, .00024), .0003)
    c = G.objet("cheveux"); gouttes = [tour([(0, 0), (.0022, .0002), (.0020, .0010), (0, .0014)], "eau_source", 10, (r.gauss(-.02, .03), r.gauss(-.06, .03), zb)) for _ in range(7)]
    M = Tr(5.812, 1.955, .160) @ Rz(1.15) @ Rx(.10); return [Piece("bracelet_cheveux", poser(d + [c] + gouttes, M=M), "rechange", tuple(M @ Vector((0, 0, 0))), masse=.040, son="argent", montre=1, note="objet à prendre au bout des cheveux : la première moitié du bracelet ; ses bords cassés répondent à bracelet_moitie, dans la source (proposition, à confirmer par Mehdi)")]


# ------------------------------------------------------------------ basement: what to throw, what to tie, the pit that holds water
lieu("sous_sol")


@objet((-5.75, 24.40, -4.50), (-3.30, 26.35, -4.05), (-3.35, 23.95, -3.20), (-4.05, 24.62, -4.35), (-3.0, 24.8, -2.7), angle=30, expo=.4, fond=("silos_sol", "silos_parois", "couvercle_silo_1", "jarre_silo_1"))
def pierres_jeter():
    """Four pebbles that fit the hand, brought from the river: rounder than anything the rock gives here."""
    r = random.Random(63); P = []; zs = lambda x, y: cave.sol(x, y, cave.ZB + .6)
    for i, (x, y, t) in enumerate(((-3.98, 24.70, .036), (-3.88, 24.63, .031), (-4.04, 24.58, .028), (-3.93, 24.54, .024))):
        g = 40 + i * 7.3; a, b, c = r.uniform(1.05, 1.3), r.uniform(.85, 1.0), r.uniform(.60, .75)
        q = solide(lambda X, Y, Z: ellips(X, Y, Z, (0, 0, 0), (t * a, t * b, t * c)) + t * .19 * bruit(X + g, Y, Z, 26) + t * .02 * bruit(X + g, Y, Z, 110, 1), (-t * 1.6, -t * 1.6, -t * 1.2), (t * 1.6, t * 1.6, t * 1.2), t / 13, "pierre_meule", 900, "galet"); q = poser([q], M=Rz(r.uniform(0, 6)) @ Rx(r.uniform(-.15, .15))); z = max(zs(x + u * t * .6, y + v * t * .6) for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))); P.append(Piece("pierre_jeter_%d" % (i + 1), poser(q, M=Tr(x, y, z - bas(q) - t * .10)), "libre", masse=round(4.19 * t ** 3 * a * b * c * 2600, 2), son="pierre", note="galet de rivière, tient dans la main : à lâcher dans un silo pour écouter"))
    return P


def rouleau(R_, tours, r_, graine, creux=.55, z0=0.0):
    """Coil of rope laid down turn on turn, never twice in the same place."""
    r = random.Random(graine); Q = []; n = 30
    for i in range(int(tours * n) + 1):
        t = i / n; k = int(t); a = 2 * PI * t; et = (k % 3) / 3; q = R_ * (creux + (1 - creux) * (.5 + .5 * math.sin(k * 2.4 + graine))) + .010 * noise.noise(Vector((t * 1.3, graine, 0))) + .006 * math.sin(3 * a + k); Q.append((q * math.cos(a) * 1.06, q * math.sin(a), z0 + r_ * 1.02 + (t / tours) * r_ * 2 * (tours * .42) + .0035 * noise.noise(Vector((t * 2.1, graine, 5)))))
    return Q


@objet((-6.05, 23.30, -4.50), (-4.90, 24.35, -4.10), (-4.55, 23.10, -3.45), (-5.42, 23.98, -4.30), (-4.4, 23.9, -2.8), angle=30, expo=.4, fond=("silos_sol", "silos_parois", "jarre_silo_1", "jarre_silo_2", "pic"))
def corde_alfa():
    """Six metres of esparto rope, three strands, coiled and bound by its own end: the short cut back up is tied with it."""
    from objets_couloir import torsade
    zs = lambda x, y: cave.sol(x, y, cave.ZB + .6); x0, y0 = -5.42, 23.99; Q = rouleau(.145, 7.5, .0125, 6, .62); o = tresser(Q, .0125); o += lien_corde(Q, .0125, (.35, 2.6)); z = max(zs(x0 + .14 * math.cos(a), y0 + .14 * math.sin(a)) for a in np.linspace(0, 6.28, 9)); o = poser(o, M=Tr(x0, y0, z - .006)); return [Piece("corde_alfa", o, "libre", masse=2.1, son="corde", note="corde à prendre : une fois nouée au pilier, montrer corde_silo")]


def tresser(Q, r_, mat="toron_alfa", seg=5, pas=.0095, poils=26, graine=1):
    """Rope of three strands along a path, really laid: seen from very close. poils: leaves that stick out, per metre."""
    P = [Vector(p) for p in Q]; s = np.r_[0, np.cumsum([(b - a).length for a, b in zip(P, P[1:])])]; n = max(8, int(s[-1] / pas)); T_ = np.linspace(0, s[-1], n); C = np.array([[np.interp(t, s, [p[k] for p in P]) for k in range(3)] for t in T_])
    for _ in range(2):
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; v = np.cross(d, u); o = []
    rg = random.Random(graine)
    for k in range(3):
        a = T_ * 2 * PI / (r_ * 6.6) + k * 2 * PI / 3; q = tube([tuple(p) for p in C + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * r_ * .48], [r_ * .56 * (1 + .07 * math.sin(t * 61 + k * 2) + .05 * math.sin(t * 143 + k)) for t in T_], mat, seg); e = q.data.uv_layers.active.data; w = np.empty(len(e) * 2, np.float32); e.foreach_get("uv", w); w = w.reshape(-1, 2); w[:, 0] = w[:, 0] + w[:, 1] * .22 + k * .37; w[:, 1] += k * .41; e.foreach_set("uv", w.ravel()); o.append(q)
    V, F_, UV = [], [], []
    for _ in range(int(s[-1] * poils)):                                        # ends of leaves standing out of the lay
        i = rg.randrange(2, n - 3); b = rg.uniform(0, 6.28); rd = u[i] * math.cos(b) + v[i] * math.sin(b); tg = np.cross(d[i], rd); l = rg.uniform(.010, .034); w = rg.uniform(.0005, .0011); sg = rg.choice((-1, 1)); p0 = C[i] + rd * r_ * .86; dr = d[i] * sg * rg.uniform(.6, 1) + tg * rg.uniform(-.5, .5) + rd * rg.uniform(.15, .7); dr /= np.linalg.norm(dr); cb = rd * rg.uniform(-.3, .2) + np.array((0, 0, -.25)); L_ = [p0 + dr * l * t + cb * l * t * t for t in (0, .5, 1)]; lat = np.cross(dr, rd); lat /= np.linalg.norm(lat) + 1e-9; m = len(V); V += [tuple(L_[0] - lat * w), tuple(L_[0] + lat * w), tuple(L_[1] - lat * w * .8), tuple(L_[1] + lat * w * .8), tuple(L_[2])]; uu = rg.random(); q = [(uu, 0), (uu + .03, 0), (uu, .3), (uu + .03, .3), (uu + .015, .6)]
        for f in ((0, 1, 3, 2), (2, 3, 4)):
            F_ += [tuple(m + i_ for i_ in f), tuple(m + i_ for i_ in f[::-1])]; UV += [q[i_] for i_ in f] + [q[i_] for i_ in f[::-1]]
    if V:
        q = make("poils", V, F_, mat, False, UV if len(UV) == sum(map(len, F_)) else None); q["uv"] = 1; o.append(q)
    return o


def lien_corde(Q, r_, angles):
    """The end of the rope passed three times round the coil."""
    A = np.array(Q); o = []
    for a in angles:
        d = np.array((math.cos(a), math.sin(a))); t = np.array((-d[1], d[0])); m = [q for q in A if abs(q[:2] @ t) < .030 and q[:2] @ d > 0]; m = np.array(m); r0, r1, z0, z1 = (m[:, :2] @ d).min(), (m[:, :2] @ d).max(), m[:, 2].min(), m[:, 2].max(); cr, cz, hr, hz = (r0 + r1) / 2, (z0 + z1) / 2, (r1 - r0) / 2 + r_ * 1.7, (z1 - z0) / 2 + r_ * 1.7; L = []
        for i in range(64):
            f = i / 64 * 3 * 2 * PI; c, s_ = math.cos(f), math.sin(f); q = cr + hr * math.copysign(abs(c) ** .7, c); z = cz + hz * math.copysign(abs(s_) ** .7, s_); p = d * q + t * ((i / 64 - .5) * r_ * 5.6); L.append((p[0], p[1], max(z, r_ * .7)))
        o += tresser(L, r_ * .72, pas=.010)
    return o


@objet((-2.95, 22.40, -6.40), (-1.15, 24.20, -5.40), (-2.02, 22.98, -4.02), (-2.07, 23.42, -5.66), (-2.30, 23.35, -4.15), angle=50, expo=.6, fond=("silos_parois", "grain_2"))
def eau_silo():
    """The third pit took water: black, still, a crust of rotten barley round the edge and islands of husks."""
    smooth_ = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1)); x0, y0, _ = cave.SILOS[2]; z = cave.ZB - 1.27; o = [nappe("eau", lambda x, y: z + .0006 * bz((x, y), 6, 2), np.linspace(x0 - .82, x0 + .82, 12), np.linspace(y0 - .82, y0 + .82, 12), "eau_noire", lambda x, y: math.hypot(x - x0, y - y0) < .82)]; r = random.Random(23)
    def croute(x, y):
        q = np.hypot(x - x0, y - y0); k = bz((x, y), 4.5, 8) + .5 * bz((x, y), 13, 9); return z - .009 + .013 * smooth_((q - .56 + .20 * k + .035 * bz((x, y), 30, 7)) / .16) + .0035 * bz((x, y), 60, 3) + .0030 * bz((x, y), 150, 4) + .012 * smooth_((k * 1.5 - .60 + .16 * bz((x, y), 32, 5)) / .5)
    X = np.linspace(-.80, .80, 170); o.append(nappe("croute", croute, x0 + X, y0 + X, "orge_noyee", lambda x, y: math.hypot(x - x0, y - y0) < .80 and float(croute(np.array(x), np.array(y))) > z - .0060, 9000)); return [Piece("eau_silo", o, son="eau", note="silo n° 3 : de l'eau à 1,3 m sous le bord, grain pourri en surface ; c'est lui qui répond par une éclaboussure")]


# ------------------------------------------------------------------ mill: a rope to take
lieu("moulin")


@objet((-.10, 1.05, .70), (.45, 1.60, 1.80), (1.35, 2.05, 1.45), (.08, 1.32, 1.28), (1.3, .7, 2.0), haut=True, angle=30, expo=.4, fond=("moulin_pignon_ouest", "chevilles_harnais", "bandeau_mulet_2"))
def corde_moulin():
    """Well rope hung on the third peg, doubled and doubled again, its end wound round the hank."""
    T = surfaces_de("moulin", "moulin_pignon_ouest"); y0, z0 = 1.34, 1.622; xm = touche(T, (.40, y0, z0 - .2), (-1, 0, 0), Vector((.02, y0, z0))).x; r = random.Random(77); Q = []; n = 22; N = 6
    for i in range(N * n + 1):                                                 # long loops over the peg, the lower end free to swing apart
        t = i / n; k = int(min(t, N - .01)); f = t - k; L = .56 + .05 * math.sin(k * 2.1 + 1); a = 2 * PI * f; w = .062 + .012 * math.sin(k * 1.7); y = y0 + math.sin(a) * w * (1 - .45 * math.cos(a)) * .8 + .006 * math.sin(k * 3); z = z0 + .030 - L * (.5 - .5 * math.cos(a)); x = xm + .030 + .0145 * ((k + f) % 3) + .012 * noise.noise(Vector((t * 1.7, 3, 1))); Q.append((x, y, z))
    o = tresser(Q, .0085, pas=.012); zc = z0 - .19; L = []
    for i in range(110):                                                       # the end wound round all the strands
        f = i / 110 * 6 * 2 * PI; L.append((xm + .046 + .036 * math.cos(f), y0 + .068 * math.sin(f), zc + .018 * i / 110 * 6 - .054))
    L += [(xm + .085, y0 + .02, zc + .05), (xm + .092, y0 + .035, zc - .02), (xm + .088, y0 + .030, zc - .12)]; o += tresser(L, .0085, pas=.012); [alleger(q, int(sum(len(f.vertices) - 2 for f in q.data.polygons) * .55)) for q in o]; return [Piece("corde_moulin", o, "libre", masse=1.6, son="corde", note="corde à prendre, huit mètres ; peut remplacer celle du licol du mulet")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
