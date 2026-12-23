"""The things the player holds: key, bracelets, letter, and the line of salt. One .glb per part, one picture per prop.

usage: objets_petits.py [name ...] [--image] [--res=1000x750] [--spp=24]
       objets_petits.py name --cam=x,y,z --cible=x,y,z --angle=20
Each one is modelled in its own frame (origin of the mock-up: bow of the key, centre of the letter...), pieces.json says where it lies in the house.
"""
from rustique import *
from cuisson import *
from maconnerie import nappe
from noise import rgb
from textures_maison import BRX, BRY, LX, LY

lieu("objets")
ICI = {}                                                      # what lies round each one, for the pictures


def importer(chemin, garde=None):
    """Older files, already in house space: no pieces.json."""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MODELES, chemin))
    for o in [o for o in bpy.data.objects if o not in a and o.type == "MESH"]:
        for i, m in enumerate(o.data.materials):
            if not m.name.startswith("_"):
                m.name = "_" + m.name.split(".")[0]
            o.data.materials[i] = material(m.name[1:].split(".")[0])
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        if garde:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not garde(f.calc_center_median())], context="FACES")
        bm.to_mesh(o.data); bm.free()


def posee(nom, objs, loc, rot, **k):
    """A thing modelled in its own frame, laid where it is found."""
    return Piece(nom, poser(objs, M=Tr(loc) @ mathutils.Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()), "libre", loc, rot=rot, **k)


@decor
def autour(nom, q):
    for l, k in ICI.get(nom, ()):
        if l == "couloir":
            for n in k:
                importer("couloir/%s.glb" % n)
        elif l:
            charger(l, k)
        else:                                                 # floor of the corridor, from the first import
            importer("couloir.glb", lambda c: c.z < .05 and c.y > 8 or c.z < 2.4 and c.y > 10.8)


# ------------------------------------------------------------------ the key of the old door
RAYON = np.array([(16, 0), (16.2, 4.4), (17.2, 5.1), (18.2, 5.0), (19.0, 6.4), (20.2, 7.0), (21.4, 6.4), (22.2, 5.1), (23.4, 5.1), (24.2, 7.4), (25.6, 8.2), (27.2, 8.2), (28.6, 7.4), (29.4, 5.4), (30.6, 5.2), (31.4, 6.2), (32.6, 6.2), (33.4, 4.9), (36, 4.75), (90, 4.45), (118, 4.45), (126, 4.6), (129.4, 5.3), (131.4, 5.3), (132.4, 4.6), (132.6, 0)], float)


def cle_brute(x, y, z):
    """Forged iron key, millimetres: kidney bow, turned collar, pipe shank, bit cut with wards."""
    x, y, z = np.broadcast_arrays(*[np.asarray(v, F) for v in (x, y, z)]); y = y - .55 * np.sin(np.clip(x / 130, 0, 1) * PI); z = z - .30 * np.sin(np.clip(x / 100, 0, 1) * PI * 1.3)
    a = np.arctan2(y, -x); r = np.hypot(x * 1.02, y * .90); R0 = 18 - 2.4 * np.exp(-((np.abs(a) - PI) / .42) ** 2) + .5 * np.cos(2 * a); w = 3.3 + 1.2 * np.exp(-((np.abs(a) - PI) / .7) ** 2) - .35 * np.exp(-(a / .8) ** 2); t = 2.75
    d = ((np.abs((r - R0) / w) ** 2.5 + np.abs(z / t) ** 2.5) ** (1 / 2.5) - 1) * 2.7
    d = sunion(d, ellips(x, y, z, (13.0, 0, 0), (4.6, 2.6, 2.2)), 1.6)                                                          # cusp inside the bow
    for s in (-1, 1):
        d = sunion(d, ellips(x, y, z, (2.0, s * 25.0, 0), (3.0, 2.0, 2.0)), 1.2)                                                 # small knops on both sides
        for k in (-1, 0, 1):                                                                                                  # filed notches at the end of the bow
            d = scut(d, np.hypot(x + 21.6 - .16 * abs(k) * 3, 0 * x) * 0 + np.hypot(np.abs(y) - (3.0 + 2.6 * (k + 1)), np.where(s > 0, z - 3.0, z + 3.0)) - .75 + np.clip(x + 14, 0, None), .4)
    rho = np.hypot(y, z); th = np.arctan2(z, y); Rx_ = np.interp(x, RAYON[:, 0], RAYON[:, 1]).astype(F); Rx_ = Rx_ - .42 * np.clip(np.cos(th * 11), 0, 1) ** 2 * bosse(x - 26.4, 1.3, 1.2) + .10 * np.cos(4 * th + .4) * step(x, 34, 40) * step(-x, -120, -112)     # filed bead, shank hammered on four sides
    f_ = np.maximum(np.maximum((rho - Rx_) * .80, 16.2 - x), x - 132.6); d = sunion(d, f_, 1.1); d = scut(d, np.maximum(rho - 2.45, 114 - x), .35)                                                             # hollow end
    ep = 2.15 - .022 * np.clip(y, 0, 30) + .25 * bosse(y - 26, 2.6, 2)
    pan = rbox(x, y, z, (115.0, 14.2, 0), (11.2, 13.4, 1), .9); pan = np.maximum(np.maximum(np.abs(x - 115) - 11.2, np.abs(y - 14) - 13.6), np.abs(z) - ep); pan = pan + .0
    for c, h in (((111.3, 23.5), (1.05, 7.0)), ((117.6, 11.6), (3.9, 1.0)), ((117.6, 11.6), (1.0, 4.1)), ((124.0, 20.3), (4.4, .95)), ((104.4, 13.2), (3.4, .95)), ((121.4, 27.4), (1.3, 2.6))):                                        # wards
        pan = np.maximum(pan, -np.maximum(np.abs(x - c[0]) - h[0], np.abs(y - c[1]) - h[1]))
    d = sunion(d, pan + .25, .8); dent = np.maximum(np.maximum(np.abs(x - 92) - 3.6, np.abs(y - 11) - 14.2), np.abs(z) - 2.0); dent = np.maximum(dent, -np.maximum(np.abs(x - 92) - .9, np.abs(y - 23) - 4.6)); dent = np.maximum(dent, -np.maximum(np.abs(x - 95) - 1.6, np.abs(y - 12.5) - .9)); return sunion(d, dent + .25, .8)


def cle_champ(x, y, z):
    """The same in metres, with the marks of the forge."""
    x, y, z = np.broadcast_arrays(*[np.asarray(v, F) * 1000 for v in (x, y, z)]); return (cle_brute(x, y, z) + .16 * bruit(x, y, z, .19, 1) + .09 * bruit(x, y, z, .55, 2)) * .001


def fil_rouge():
    """Red loom wool wound round the shank by the grandmother, one knot, two loose ends."""
    L = lambda p: tuple(v * .001 for v in p); H = []
    for i in range(5 * 11 + 1):
        a = i * 2 * PI / 11; q = i / 55; H.append(L((36.4 + 7.6 * q + .5 * math.sin(a * .5), math.cos(a) * 5.95 + .30 * math.sin(i * .9), math.sin(a) * 5.95)))
    o = torsade(H, .00062, .0042, "laine_rouge", 5); r = random.Random(3)
    for k, P in enumerate(([(44.0, 5.9, 0), (43.0, 7.4, 1.6), (40.4, 8.0, 2.6), (38.6, 7.2, 1.0), (40.6, 6.6, -.6), (43.6, 7.9, .4), (48.0, 10.6, -.6), (53.0, 12.0, -2.6), (59.0, 14.6, -3.4), (64.0, 13.2, -3.6)], [(36.4, 5.9, 0), (38.0, 7.6, -1.2), (41.0, 8.4, -.4), (42.0, 7.4, 1.6), (39.4, 7.9, 1.0), (35.8, 9.8, -.6), (31.0, 13.2, -2.8), (26.5, 17.6, -3.5), (24.4, 21.0, -3.6)])):
        c = spline([Vector(L(p)) for p in P], 7); o += torsade(c, .00062, .0042, "laine_rouge", 5); t, u = c[-1], (c[-1] - c[-3]).normalized()
        for i in range(7):                                                      # frayed end
            v = (u + Vector((r.gauss(0, .5), r.gauss(0, .5), r.uniform(-.05, .30)))).normalized(); q = r.uniform(.003, .0065); o.append(tube([t - u * .001, t + v * q * .5, t + (v + Vector((r.gauss(0, .3), r.gauss(0, .3), -.1))).normalized() * q], .00022, "laine_rouge", 3))
    return o


ICI["cle"] = [("salon", ("table_basse", "plateau", "verre_4", "verre_5", "theiere"))]


@objet((-3.46, 5.33, .322), (-3.36, 5.52, .350), (-3.56, 5.20, .56), (-3.408, 5.428, .335), (-3.22, 5.12, .74), angle=25, expo=1.0)
def cle():
    o = solide(cle_champ, (-.026, -.030, -.0085), (.135, .031, .0085), .00036, "fer_rouille", 15000, "cle"); atlas(o, 55, .003)

    def peindre(P, N_):
        x, y, z = P.T; f = cle_champ; ao = creux(f, P, N_, (.0006, .0015, .004)); ar = arete(f, P, N_, .0009) * 1; g = lambda q, k: bruit(x, y, z, q, k)
        main = np.clip(1.15 - np.hypot(x, y) / .034, 0, 1); gros, moy, fin = g(110, 0), g(420, 1), g(1500, 2); us = np.clip((ar - .55) * .9 + .30 * moy + .25 * main, 0, 1); rouille = np.clip((.62 - ao) * 1.6 + .55 * gros + .45 * moy - .55 * main - us * .8 + .42, 0, 1); piq = np.clip(g(900, 3) * .9 + .6 * moy - .55, 0, 1) * (1 - main * .7)
        c = np.outer(1 - .3 * np.abs(moy), rgb(96, 86, 77)); m3 = lambda c, d, t: c + (np.asarray(d, np.float32) - c) * t[:, None]; c = m3(c, rgb(122, 72, 42), rouille * .85); c = m3(c, rgb(168, 100, 52), np.clip(rouille - .55, 0, 1) * (fin > .1) * 1.3); c = m3(c, rgb(178, 170, 160), us * .85); c = m3(c, rgb(24, 18, 14), np.clip((.55 - ao) * 1.7, 0, 1) * .85); c = m3(c, rgb(30, 22, 17), piq * .6)
        ray = lambda a, b, d: .000006 * bruit(a * 260, b * 2600, d * 2600, 1, 2); h = lambda X, Y, Z: (-np.clip(bruit(X, Y, Z, 900, 3) * .9 + .6 * bruit(X, Y, Z, 420, 1) - .55, 0, 1) * .00016 + .000030 * bruit(X, Y, Z, 1500, 2) + ray(X, Y, Z))
        return dict(c=c, r=.46 + rouille * .36 - us * .14 - main * .08 + piq * .2 + .05 * fin, m=np.clip(.72 - rouille * .75 - piq * .4 + us * .4, .02, 1), ao=ao, n=relief3(h, P, N_, .00012))
    cuire(o, "fer_cle", 2048, peindre); return [posee("cle", [o] + fil_rouge(), (-3.405, 5.372, .3296), (0, 0, 84), masse=.19, son="métal", note="ouvre la porte ancienne ; origine au centre de l'anneau, X vers le panneton ; brin de laine rouge du métier")]


# ------------------------------------------------------------------ the bracelets of the tale
def bracelet(k):
    """Hinged silver bangle, enamel cells and eight corals. Own frame: axis Z, hinge towards +X."""
    r = random.Random(40 + k); R0, H = (.0340, .0332)[k], BRY; h = H / 2; n = 120; d1, d2, p1, p2 = r.uniform(.0004, .0008), r.uniform(.0002, .0005), r.random() * 6, r.random() * 6
    ov = lambda a: R0 + d1 * math.cos(2 * a + p1) + d2 * math.cos(3 * a + p2); joint = lambda a: 0 if min(abs(math.sin(a / 2)), abs(math.cos(a / 2))) > .012 else 1
    prof = [(0, -h + .0012), (.0004, -h + .0003), (.0012, -h), (.0020, -h + .0003), (.0023, -h + .0012), (.0025, -.0035), (.0026, 0), (.0025, .0035), (.0023, h - .0012), (.0020, h - .0003), (.0012, h), (.0004, h - .0003), (0, h - .0012), (-.0002, 0)]; m = len(prof); V, F_, UV, ix = [], [], [], []
    for i in range(n + 1):
        a = 2 * PI * i / n
        for (e, z) in prof:
            q = ov(a) + e; V.append((math.cos(a) * q, math.sin(a) * q, z))
    for i in range(n):
        for j in range(m):
            q = (i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m); F_.append(q); ext = 4 <= j <= 7
            uv = [((t % 100000 // m) / n * 4 + .5 * k, .5 + V[t][2] / H) for t in q] if ext else [((t // m) / n * 2 * PI * R0 / .25, (jj if jj else (m if j == m - 1 else 0)) * .0022 / .25) for t, jj in zip(q, (j, j, (j + 1) % m, (j + 1) % m))]
            UV.append(uv); ix.append(0 if ext else 1)
    o = [lisser(souder(maille("bande", V, F_, ["argent_emaille", "argent_use"], ix, UV), 1e-7), 50)]
    for s in (-1, 1):                                                          # twisted wire along both edges
        L, C = 118, 5; P = []
        for i in range(L * 4):
            a = 2 * PI * i / (L * 4); q = ov(a) + .00285; t = Vector((-math.sin(a), math.cos(a), 0)); u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, 1)); c = Vector((math.cos(a) * q, math.sin(a) * q, s * (h - .00135))); g = i * PI / 4
            P.append([c + (u * math.cos(b) + w * math.sin(b)) * (.00086 * (1 - .30 * math.cos(2 * (b - g)) ** 2 * 1.0)) for b in [2 * PI * z / 6 for z in range(6)]])
        V, F_, UV = [tuple(v) for A_ in P for v in A_], [], []; M_ = len(P)
        for i in range(M_):
            for j in range(6):
                F_.append((i * 6 + j, ((i + 1) % M_) * 6 + j, ((i + 1) % M_) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6)); UV.append([(i * .0011, j * .004), ((i + 1) * .0011, j * .004), ((i + 1) * .0011, (j + 1) * .004), (i * .0011, (j + 1) * .004)])
        o.append(lisser(maille("torsade", V, F_, ["argent_use"], [0] * len(F_), UV), 60))
    for i in range(8):                                                         # corals in their bezels
        a = 2 * PI * (i + .5) / 8; q = ov(a) + .0025; M = Matrix.Translation((math.cos(a) * q, math.sin(a) * q, 0)) @ Rz(a) @ Ry(PI / 2); t = r.uniform(.94, 1.05); c = tour([(.00345 * t, 0), (.00350 * t, .0008), (.00318 * t, .0019), (.0022 * t, .0028), (.0011 * t, .00325), (0, .00335)], "corail", 16)
        c.data.transform(Matrix.Scale(r.uniform(.94, 1.06), 4, (1, 0, 0)) @ Rz(r.random() * 6)); b = lathe(arrondi([(.00425, -.0002), (.00420, .0010), (.00362, .00155), (.00345, .0010)], .0003, 2), "argent_use", 24)
        for v in b.data.vertices:                                              # scalloped edge pressed over the stone
            if v.co.z > .0009:
                g = math.atan2(v.co.y, v.co.x); v.co.z += .00042 * math.cos(g * 12)
        G = [lathe([(.00062, -.0001), (.00054, .00034), (0, .00056)], "argent_use", 6, (math.cos(z) * .00468, math.sin(z) * .00468, 0)) for z in [2 * PI * j / 18 for j in range(18)]]; o += poser([lisser(c, 80), lisser(b, 50)] + G, M=M)
    for a, ouvre in ((0, 0), (PI, 1)):                                          # hinge, and the clasp with its pin
        q = ov(a) + .0014; X = Vector((math.cos(a), math.sin(a), 0)); c = X * (q + .0014); o.append(poser([box((.0016, .0078, H * .86), (0, 0, 0), "argent_use", bev=.0004)], M=Matrix.Translation(X * (q + .0006)) @ Rz(a))[0])
        for j in range(5):
            z0 = -h + .0011 + j * (H - .0022) / 5; zh = (H - .0022) / 5 - .00022; o.append(tour(arrondi([(0, 0), (.0021, 0), (.0021, zh), (0, zh)], .00025, 1), "argent_use", 12, (c.x, c.y, z0)))
        o.append(tour(arrondi([(0, -h - .0008), (.0011, -h - .0006), (.0011, -h + .0012)], .0004, 2), "argent_use", 8, (c.x, c.y, 0)))
        if ouvre:                                                              # head of the pin: a ball, its ring and a short chain
            o.append(tour([(.0010, h - .0014), (.0010, h + .0008), (.0019, h + .0014), (.0024, h + .0027), (.0019, h + .0040), (.0008, h + .0047), (0, h + .0048)], "argent_use", 12, (c.x, c.y, 0))); A_ = c + Vector((-.0002, .0021, h + .0024)); B_ = Vector((math.cos(a - .42) * (ov(a - .42) + .0031), math.sin(a - .42) * (ov(a - .42) + .0031), h - .0022)); nb = 9
            for j in range(nb):
                t = (j + .5) / nb; p = A_.lerp(B_, t) + X * (.0045 * math.sin(PI * t)) + Vector((0, 0, -.0066 * math.sin(PI * t))); t2 = t + .02; d = (A_.lerp(B_, t2) + X * (.0045 * math.sin(PI * t2)) + Vector((0, 0, -.0066 * math.sin(PI * t2))) - p).normalized(); E_ = [(math.cos(b) * .00150, math.sin(b) * .00092, 0) for b in [2 * PI * z / 10 for z in range(11)]]
                o += poser([tube(E_, .00030, "argent_use", 4, cap=False)], M=Matrix.Translation(p) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ Rx(PI / 2 * (j % 2) + .3))
            o.append(tour(arrondi([(0, 0), (.0011, 0), (.0008, .0008), (0, .0010)], .0003, 1), "argent_use", 8, tuple(B_), (0, 0, 0)))
    return o


ICI["bracelets"] = [("axxam", ("axxam_sol", "axxam_mur_fond", "metier", "metier_tissage"))]


@objet((.54, 17.04, -.175), (.76, 17.20, -.05), (.56, 16.80, .06), (.645, 17.10, -.142), (.30, 16.70, .35), angle=24, expo=.35)
def bracelets():
    P = []; A_ = (.62, 17.12, -.1617)                                       # poses worked out on the real floor, the second one leaning on the first
    P.append(posee("bracelet_1", bracelet(0), A_, (0, 0, 25), masse=.062, son="argent", note="au pied du métier ; en jeu, ce sont eux qui tintent"))
    P.append(posee("bracelet_2", bracelet(1), (.6709, 17.0922, -.1506), (5.37, 15.09, -8.79), masse=.060, son="argent", note="appuyé sur l'autre ; deux pièces séparées pour pouvoir les faire tinter")); return P


# ------------------------------------------------------------------ the letter
ICI["lettre"] = [("salon", ("table_basse", "plateau", "verre_1", "verre_4", "verre_5", "theiere"))]


@objet((-3.32, 5.26, .315), (-3.02, 5.54, .39), (-3.02, 5.05, .72), (-3.165, 5.42, .335), (-2.75, 5.25, .85), angle=27, expo=.35)
def lettre():
    """A page torn out of an exercise book, folded in four, opened again. Two faces with their own picture."""
    nx, ny = 60, 84; r = random.Random(6); us = np.linspace(0, 1, nx + 1); vs = np.linspace(0, 1, ny + 1); P = {}
    def z(x, y):
        """x, y in metres from the centre."""
        a, b = math.sqrt(x * x + .0016 ** 2), math.sqrt(y * y + .0016 ** 2); s, t = math.tanh(x / .010), math.tanh(y / .010); q = -.150 * a + .085 * b + .0085 * math.sin(x * 26 + 1) * math.cos(y * 17 + .6 * s) + .0016 * math.sin(x * 90 + y * 50 + 2 * s) * (abs(x) / .074) ** 2
        q += .55 * max(0, (x / .074 + y / .105) - 1.42) ** 1.6 * .10 + .35 * max(0, (-x / .074 - y / .105) - 1.55) ** 1.5 * .09; return q + .0007 * noise.noise(Vector((x * 60, y * 60, 3))) + .0010 * noise.noise(Vector((x * 24, y * 24, 5)))
    dech = [.0011 * noise.noise(Vector((0, v * 46, 1))) + .0006 * noise.noise(Vector((0, v * 150, 2))) + (.0016 if abs(v - .24) < .018 or abs(v - .76) < .018 else 0) for v in vs]
    V, UV = [], []
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            x = (u - .5) * LX; x = x + max(0, dech[j] + .0006) * max(0, 1 - u * nx / 3) if i < 3 else x; y = (.5 - v) * LY; V.append(Vector((x, y, z(x, y)))); UV.append((x / LX + .5, y / LY + .5))
    w = nx + 1; Q = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(ny) for i in range(nx)]
    f = maille("recto", [tuple(v) for v in V], Q, ["lettre_recto"], [0] * len(Q), [[UV[k] for k in q] for q in Q]); f.data.polygons.foreach_set("use_smooth", [True] * len(Q)); f.data.update(); N_ = [v.normal.copy() for v in f.data.vertices]; e = .00018
    dos = [tuple(v - n * e) for v, n in zip(V, N_)]; g = maille("verso", dos, [q[::-1] for q in Q], ["lettre_verso"], [0] * len(Q), [[(1 - UV[k][0], UV[k][1]) for k in q[::-1]] for q in Q]); g.data.polygons.foreach_set("use_smooth", [True] * len(Q))
    b = [i for i in range(w)] + [j * w + nx for j in range(1, ny + 1)] + [ny * w + i for i in range(nx - 1, -1, -1)] + [j * w for j in range(ny - 1, 0, -1)]; n = len(b); W = [tuple(V[k]) for k in b] + [dos[k] for k in b]
    T = maille("tranche", W, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ["lettre_verso"], [0] * n, [[(.02 + .9 * i / n, .985), (.02 + .9 * (i + 1) / n, .985), (.02 + .9 * (i + 1) / n, .982), (.02 + .9 * i / n, .982)] for i in range(n)]); return [posee("lettre", [affiner(f, 5200), affiner(g, 5200), T], *POSE_L, masse=.003, son="papier", note="page d'écolier posée contre le bord du plateau ; le texte est celui de textes.gd, lisible en main")]


POSE_L = ((-3.185, 5.375, .3587), (17.32, .97, 52.15))                    # dropped on the real table: rests on the rim of the tray


# ------------------------------------------------------------------ the salt
ICI["sel"] = [("", ()), ("couloir", ("porte_ancienne", "encadrement_ancien"))]


@objet((-.52, 10.79, -.002), (.52, 10.93, .022), (-.30, 10.28, .30), (-.10, 10.86, .0), (.55, 10.20, .50), angle=34, expo=.35)
def sel():
    """Coarse salt poured by hand along the threshold of the old door."""
    axe = lambda x: 10.86 + .012 * np.sin(x * 7) + .004 * bruit(x, 0 * x, 0 * x + 3, 9); lar = lambda x: (.0215 + .0085 * bruit(x, 0 * x, 0 * x + 1, 13) + .0060 * bruit(x, 0 * x, 0 * x + 2, 46)) * np.clip((.502 - np.abs(x)) / .03, 0, 1) ** .5
    haut = lambda x: .0098 * (1 + .34 * bruit(x, 0 * x, 0 * x + 4, 11) + .16 * bruit(x, 0 * x, 0 * x + 5, 34)) * np.clip((.502 - np.abs(x)) / .05, 0, 1)
    def tas(x, y):
        x, y = np.asarray(x, F), np.asarray(y, F); q = (y - axe(x)) / np.maximum(lar(x), 1e-4); q = q * (1 + .30 * bruit(x, y, 0 * x + 7, 75) + .16 * bruit(x, y, 0 * x + 8, 170)); b = haut(x) * np.exp(-1.9 * np.abs(q) ** 1.45); g = .0016 * bruit(x, y, 0 * x, 210, 1) + .0009 * bruit(x, y, 0 * x, 480, 2); return b + g * np.clip(b / .003, 0, 1) - .0019
    X = np.linspace(-.512, .512, 420); Y = np.linspace(10.795, 10.925, 62); o = [nappe("tas", tas, X, Y, "gros_sel", lambda x, y: float(tas(x, y)) > -.0002, 9000)]; r = random.Random(20)
    for i in range(2700):                                                      # loose crystals: broken cubes
        x = r.uniform(-.505, .505); k = float(lar(x)); y = float(axe(x)) + r.gauss(0, max(k, .004) * (.58 if r.random() < .84 else 1.35)); y = min(10.926, max(10.794, y)); t = r.uniform(.0011, .0024) * (1.6 if r.random() < .10 else 1); z = max(0, float(tas(x, y))); M = Matrix.Translation((x, y, z + t * .28)) @ Rz(r.random() * 6.3) @ Rx(r.gauss(0, .5)) @ Ry(r.gauss(0, .5)); s = [t * r.uniform(.7, 1.15) for _ in range(3)]; c = r.uniform(.25, .75)
        P = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1 - 2 * c * (r.random() < .5), 1, 1), (-1, 1, 1)]; P = [tuple(M @ Vector([a * b / 2 * r.uniform(.86, 1.05) for a, b in zip(p, s)])) for p in P]; u, v = r.random(), r.random(); F_ = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)][1 if z < .002 else 0:]; o.append(maille("grain", P, F_, ["gros_sel"], [0] * len(F_), [[(u, v), (u + .003, v), (u + .003, v + .003), (u, v + .003)]] * len(F_)))
    return [Piece("sel", o, son="gravier", note="devant la vieille porte ; à garder intact, il est cité dans la règle de la maison")]


if __name__ == "__main__":
    principal()
