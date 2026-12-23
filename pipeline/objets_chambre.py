"""The bedroom of Nna Tassadit, prop by prop, for Unreal: walls, door, window, bed, wardrobe with the covered mirror. One .glb per part, one picture per prop.

usage: objets_chambre.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_chambre.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
Vertices in house space (metres, Z up); parts that open or can be taken are exported around their own origin, see chambre/pieces.json.
The room lies to the left of the corridor, between the living room and the axxam, behind a new door in the left wall (y 9.02 to 9.88).
"""
from rustique import *
import textures_cuisine, textures_cour, textures_chambre
import formes
from objets_axxam import ais
from objets_cuisine import bequille, vitre, coude, cotes, tour, tube

formes.FIN = .0032

SIZE.update(TAILLE_M)
lieu("chambre")
HX0, HX1, HY0, HY1, HH = -5.35, -1.15, 7.80, 10.85, 2.85
PORTE_N = (9.02, 9.88, 2.08)                                   # opening from the corridor: y0, y1, height
FEN_N = (9.36, 10.30, .98, 2.12)                               # window: y0, y1, z0, z1
EPF = .25                                                      # thickness of its wall
N_COU = Matrix(((0, 0, -1, HX1), (-1, 0, 0, HY1), (0, 1, 0, 0), (0, 0, 0, 1)))      # wall of the corridor: s = HY1 - y
N_FEN = Matrix(((0, 0, 1, HX0), (1, 0, 0, HY0), (0, 1, 0, 0), (0, 0, 0, 1)))        # wall of the window: s = y - HY0
N_SAL = Matrix(((-1, 0, 0, HX1), (0, 0, 1, HY0), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the living room: s = HX1 - x
N_AXX = Matrix(((1, 0, 0, HX0), (0, 0, -1, HY1), (0, 1, 0, 0), (0, 0, 0, 1)))       # wall of the axxam: s = x - HX0
N_PLA = Matrix(((1, 0, 0, HX0), (0, -1, 0, HY1), (0, 0, -1, HH), (0, 0, 0, 1)))     # ceiling: s = x - HX0, t = HY1 - y
ZONES = [(1.0, "chambre_bas", 0.0, 2.0), (99, "chambre_haut", 1.0, 2.0)]
SURFACES = ("chambre_sol", "chambre_plafond", "chambre_mur_couloir", "chambre_mur_salon", "chambre_mur_axxam", "chambre_mur_fenetre")
AUTOUR = {}                                                    # props that need another one in their picture


@decor
def piece(nom, q):
    """The real room round the prop, for the pictures."""
    J = carnet("chambre")
    for k in SURFACES + ("fenetre_chambre", "battant_chambre_g", "battant_chambre_d", "persienne_g", "persienne_d", "encadrement_chambre", "porte_chambre") + AUTOUR.get(nom, ()):
        if k in J and J[k]["objet"] != nom and k not in q["fond"]:
            if nom in ("encadrement_chambre", "planches_clouees") and k == "chambre_mur_couloir":      # seen from the corridor: its own wall, already cut
                k = "couloir_mur_g_ouvert"
            charger("chambre", (k,))


# ------------------------------------------------------------------ walls, ceiling, floor
def plinthe_ciment(M, a, b, graine=1, h=.105, ep=.011):
    """Skirting run in tinted cement, rounded on top, never quite straight; it came off here and there."""
    n = max(2, int((b - a) / .09)); pr = arrondi([(0, 0), (0, ep), (h - .010, ep * .92), (h, ep * .35), (h, 0)], [0, .001, .006, .004, 0], 2); m = len(pr); V, UV = [], []; T = SIZE["ciment_rouge"]; r = random.Random(graine)
    for i in range(n + 1):
        s = a + (b - a) * i / n; k = 1 + .10 * noise.noise(Vector((s * 3, graine, 0))); d = .0018 * noise.noise(Vector((s * 5, graine, 7)))
        for j, (y, z) in enumerate(pr):
            V.append((s, y * (1 + .02 * noise.noise(Vector((s * 4, graine, 3)))), max(0, z * k + d * (z > 0)))); UV.append((s / T, (y + z) / T + graine * .17))
    G = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]; o = make("plinthe", V, G, "ciment_rouge", True, UV)
    if sum(f.normal.z + f.normal.y for f in o.data.polygons) < 0:
        o.data.flip_normals()
    b_ = []
    for i, sg in ((0, 1), (n, -1)):
        q = make("bout", V[i * m:(i + 1) * m], [tuple(range(m))[::sg]], "ciment_rouge"); boxuv(q); b_.append(q)
    return poser([lisser(o, 50)] + b_, M=M)


@objet((HX1 - .03, HY0 - .01, -.01), (HX1 + .03, HY1 + .01, HH + .01), (-4.3, 9.0, 1.55), (HX1, 9.35, 1.40), (-3.5, 8.4, 2.3), angle=66)
def chambre_mur_couloir():
    a, b = HY1 - PORTE_N[1], HY1 - PORTE_N[0]
    o = paroi("mur", N_COU, HY1 - HY0, HH, ZONES, [breche(2.52, 2.30, .20, .15, 201), breche(.46, .42, .13, .17, 202)], [(a, 0, b, PORTE_N[2])], .01, 41, du=.13, fissures=[fissure((b + .02, 2.11), (2.36, 2.24), 141, .0028), fissure((.40, .62), (.55, 1.55), 142), fissure((a - .02, 2.12), (.34, 2.70), 143, .0030)])
    return [Piece("chambre_mur_couloir", o + plinthe_ciment(N_COU, 0, a - .10, 1) + plinthe_ciment(N_COU, b + .10, HY1 - HY0, 2), son="plâtre", note="face côté chambre du mur gauche du couloir ; percer ce mur de y = 9,02 à 9,88, sur 2,08 m de haut")]


@objet((HX0 - .01, HY0 - .03, -.01), (HX1 + .01, HY0 + .03, HH + .01), (-2.4, 10.6, 1.55), (-3.3, HY0, 1.35), (-2.0, 9.6, 2.3), angle=70)
def chambre_mur_salon():
    o = paroi("mur", N_SAL, HX1 - HX0, HH, ZONES, [breche(.52, 2.44, .22, .18, 211), breche(3.72, 2.30, .17, .13, 212)], (), .01, 42, du=.67, fissures=[fissure((.72, 2.34), (1.62, 1.92), 151, .0030), fissure((3.60, 2.18), (3.22, 1.36), 152), fissure((2.20, 2.82), (2.32, 2.10), 153, .0022)])
    c = []                                                                     # nails of the pictures that were taken down
    for s, z in ((2.42, 1.72), (2.86, 1.80)):
        c.append(tube([(s, z, -.004), (s, z + .002, .016)], .0013, "fer_rouille", 7)); c.append(tour(arrondi([(.0034, 0), (.0030, .0010), (0, .0014)], .0004, 1), "fer_rouille", 9, (s, z + .002, .0155)))
    return [Piece("chambre_mur_salon", o + poser(c, M=N_SAL) + plinthe_ciment(N_SAL, 0, HX1 - HX0, 3), son="plâtre", note="deux clous nus : des cadres ont été décrochés")]


@objet((HX0 - .01, HY1 - .03, -.01), (HX1 + .01, HY1 + .21, HH + .01), (-4.4, 8.1, 1.55), (-3.3, HY1, 1.35), (-4.4, 9.0, 2.3), angle=70)
def chambre_mur_axxam():
    o = paroi("mur", N_AXX, HX1 - HX0, HH, ZONES, [breche(2.62, .62, .26, .20, 221), breche(3.62, 2.36, .20, .22, 222)], (), .20, 43, du=.29, fond="moellons", fissures=[fissure((2.50, .84), (2.28, 1.92), 161, .0036), fissure((3.52, 2.12), (2.98, 1.66), 162, .0028), fissure((.36, 2.80), (.62, 1.98), 163, .0024)])
    return [Piece("chambre_mur_axxam", o + plinthe_ciment(N_AXX, 0, HX1 - HX0, 4), son="plâtre", note="adossé au vieux mur de l'axxam : la pierre apparaît sous le plâtre")]


@objet((HX0 - EPF - .01, HY0 - .01, -.01), (HX0 + .03, HY1 + .01, HH + .01), (-2.0, 9.0, 1.55), (HX0, 9.35, 1.40), (-3.0, 8.4, 2.3), angle=66)
def chambre_mur_fenetre():
    a, b = FEN_N[0] - HY0, FEN_N[1] - HY0
    o = paroi("mur", N_FEN, HY1 - HY0, HH, ZONES, [breche(2.76, 2.46, .16, .14, 231), breche(1.18, .52, .14, .19, 232)], [(a, FEN_N[2], b, FEN_N[3])], EPF, 44, du=.41, fissures=[fissure((b + .02, FEN_N[3] + .02), (2.66, 2.36), 171, .0024), fissure((a - .01, FEN_N[2] - .02), (1.26, .72), 172, .0032), fissure((a - .02, FEN_N[3] + .02), (.92, 2.72), 173, .0026)])
    return [Piece("chambre_mur_fenetre", o + plinthe_ciment(N_FEN, 0, HY1 - HY0, 5), son="plâtre", note="ouverture de la fenêtre comprise")]


@objet((HX0 - .01, HY0 - .01, HH - .02), (HX1 + .01, HY1 + .01, HH + .18), (-1.8, 8.2, 1.0), (-3.5, 9.6, HH), (-2.6, 8.8, 1.1), angle=70)
def chambre_plafond():
    o = paroi("plafond", N_PLA, HX1 - HX0, HY1 - HY0, [(9.0, "salon_plafond", 0.0, 2.0)], [breche(3.42, 2.42, .26, .22, 241), breche(.62, .56, .20, .16, 242)], (), .17, 45, onde=.005, fissures=[fissure((3.18, 2.28), (2.02, 1.62), 181, .0034), fissure((3.56, 2.18), (3.86, 1.16), 182, .0026), fissure((.80, .66), (1.72, 1.10), 183, .0026)])
    for a, b in (((3.20, 2.36), (3.64, 2.44)), ((3.36, 2.24), (3.42, 2.62))):
        o += poser([tube([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.0128 - .003 * math.sin(t * 5)) for t in np.linspace(0, 1, 12)], .0042, "fer_rouille", 7)], M=N_PLA)
    return [Piece("chambre_plafond", o, son="plâtre", note="ferraille visible au-dessus du poêle")]


@objet((HX0 - .01, HY0 - .01, -.13), (HX1 + .01, HY1 + .01, .01), (-1.6, 8.2, 1.65), (-3.4, 9.6, 0), (-2.4, 8.6, 2.1), angle=62)
def chambre_sol():
    """One slab of tinted cement, trowelled by hand; it sank where she got out of bed for forty years."""
    f = lambda x, y: -.0008 + .0014 * np.vectorize(lambda a, b: noise.noise(Vector((a * 1.7, b * 1.7, 5))))(x, y) * .6 - .0035 * np.exp(-((x + 4.2) / .55) ** 2 - ((y - 9.5) / .28) ** 2) - .0025 * np.exp(-((x + 1.5) / .30) ** 2 - ((y - 9.45) / .30) ** 2)
    q = nappe("sol", f, lignes(HX0, HX1, .075), lignes(HY0, HY1, .075), "ciment_rouge"); d = make("dessous", [(HX0, HY0, -.12), (HX0, HY1, -.12), (HX1, HY1, -.12), (HX1, HY0, -.12)], [(0, 1, 2, 3)], "platre_casse"); boxuv(d)
    return [Piece("chambre_sol", [q, d], son="ciment", note="d'une seule pièce")]


# ------------------------------------------------------------------ door
@objet((-1.28, -.02, -.02), (-.92, 11.08, 2.89), (.70, 7.55, 1.55), (-1.0, 9.35, 1.10), (.5, 8.4, 2.4), angle=66, expo=.4)
def raccord_couloir_gauche():
    """Left wall of the corridor with the door of the bedroom cut out of it: same plaster, same bumps, same UVs as in couloir.glb; and its skirting."""
    y0, y1, h = PORTE_N; m = slab((-.95, 0, 0), (0, 1, 0), (0, 0, 1), 11.05, 2.85, .2, "mur_c", [(4.0, 0, 4.95, 2.1), (y0, 0, y1, h)], .3, .010, .9, name="mur_g", seed=1)
    p = [box((.022, b - a, .10), (-.94, (a + b) / 2, .05), "bois_vieux", bev=.004) for a, b in ((0, 4.0), (4.95, y0 - .095), (y1 + .095, 11.0))]
    return [Piece("couloir_mur_g_ouvert", [m], "rechange", (0, 0, 0), son="plâtre", note="remplace le mur gauche du couloir : même mur, percé en plus pour la porte de la chambre (y 9,02 à 9,88, hauteur 2,08)"),
            Piece("couloir_plinthe_g_ouverte", p, "rechange", (0, 0, 0), son="bois", note="remplace la plinthe gauche du couloir, coupée de chaque côté de la porte")]


F_POR = Matrix(((0, 0, -1, -1.118), (-1, 0, 0, (PORTE_N[0] + PORTE_N[1]) / 2), (0, 1, 0, 0), (0, 0, 0, 1)))        # leaf: X = towards -y, Y up, Z into the bedroom; its back at z = 0


@objet((-1.20, 8.92, -.04), (-.91, 9.98, 2.17), (.75, 8.35, 1.45), (-1.05, 9.45, 1.05), haut=True, expo=.4)
def encadrement_chambre():
    """Lining, architraves, stone threshold. The keeper of the lock was torn half out once and screwed back."""
    m = "bois_peint"; o = []; y0, y1, h = PORTE_N; ep = .026; xa, xb = -1.158, -.944; cy = (y0 + y1) / 2; xm = (xa + xb) / 2
    for y, s in ((y0 + ep / 2, 1), (y1 - ep / 2, -1)):
        o += [box((xb - xa, ep, h), (xm, y, h / 2), m, bev=.0025, wob=.0005), box((.040, .012, h - ep), (-1.096, y + s * (ep / 2 + .006), (h - ep) / 2), m, bev=.003)]
    o += [box((xb - xa, y1 - y0 - 2 * ep, ep), (xm, cy, h - ep / 2), m, bev=.0025, wob=.0005), box((.040, y1 - y0 - 2 * ep - .024, .012), (-1.096, cy, h - ep - .006), m, bev=.003)]
    pr = arrondi([(0, -.006), (0, .0110), (.0050, .0150), (.0130, .0150), (.0170, .0115), (.0400, .0145), (.0460, .0200), (.0560, .0215), (.0600, .0170), (.0600, -.006)], .0022, 3); w, hh = y1 - y0 - .012, h - .006
    for x, d in ((-.9495, 1), (-1.1525, -1)):
        q = cadre(w, hh, pr, m, "chambranle")
        for k in q[1:]:
            for v in k.data.vertices:
                v.co.y = max(v.co.y, -hh / 2)
        bpy.data.objects.remove(q[0]); o += poser(q[1:], M=Matrix(((0, 0, d, x), (d, 0, 0, cy), (0, 1, 0, hh / 2), (0, 0, 0, 1))))
        for s in (-1, 1):
            o.append(box((.030, .070, .140), (x + d * .012, cy + s * (w / 2 + .031), .070), m, bev=.004, seg=3))
    for z in (.26, 1.05, 1.82):
        fx, _ = charniere_fiche(.080, .0060, "fer_rouille"); o += poser(fx, (-1.1640, y1 - ep + .0010, z)); o.append(box((.030, .0022, .078), (-1.1450, y1 - ep - .0004, z), "fer_rouille", bev=.0006))
    o += [box((.026, .0025, .150), (-1.136, y0 + ep + .0008, 1.02), "fer_rouille", bev=.0008), box((.013, .0010, .030), (-1.136, y0 + ep + .0024, 1.042), "noir", bev=0)] + vis((-1.136, y0 + ep + .002, 1.080), (0, 1, 0), .0028, "fer_rouille") + vis((-1.136, y0 + ep + .002, .960), (0, 1, 0), .0028, "fer_rouille")
    us = lambda x, y, z: .0085 * np.exp(-((y - cy) / .20) ** 2) * bosse(x + 1.05, .09, .05)
    o.append(solide(lambda x, y, z: rbox(x, y, z + us(x, y, z), (-1.051, cy, -.0130), (.106, .4295, .0200), .006) + .0010 * bruit(x, y, z, 24), (-1.162, 9.015, -.036), (-.940, 9.885, .010), .0042, "pierre", 2400, "seuil"))
    return [Piece("encadrement_chambre", o, son="bois", note="cache les bords du trou à percer dans le mur du couloir : y de 9,02 à 9,88, 2,08 m de haut")]


@objet((-1.24, 9.02, -.01), (-1.04, 9.90, 2.10), (.75, 8.55, 1.45), (-1.10, 9.45, 1.05), haut=True, expo=.5)
def porte_chambre():
    """Solid four-panel door. Two boards were nailed across it after the funeral (planches_clouees)."""
    m = "bois_peint"; o = []; y0, y1, h = PORTE_N; w = y1 - y0 - .052 - .006; H_ = h - .026 - .013; ep = .038; mo = .105; b0 = .009; F_ = F_POR @ Tr(0, b0 + H_ / 2, 0)
    for s in (-1, 1):
        o.append(box((mo, H_, ep), (s * (w - mo) / 2, 0, ep / 2), m, bev=.0024, wob=.0006))
    zs = [-H_ / 2, -H_ / 2 + .20, -.12, .02, H_ / 2 - .11, H_ / 2]
    for a, b in ((zs[0], zs[1]), (zs[2], zs[3]), (zs[4], zs[5])):
        o.append(box((w - 2 * mo + .0006, b - a, ep - .0004), (0, (a + b) / 2, ep / 2), m, bev=.0018, wob=.0004))
    iw = w - 2 * mo; mm = .080; pr = [(a, z) for a, z in arrondi([(.0006, ep - .0004), (-.0030, ep + .0004), (-.0100, ep - .0060), (-.0125, ep - .0060), (-.0125, ep - .0160)], [0, .001, .003, .001, 0], 3)][::-1]
    for p0, p1 in ((zs[1], zs[2]), (zs[3], zs[4])):
        o.append(box((mm, p1 - p0, ep - .0006), (0, (p0 + p1) / 2, ep / 2), m, bev=.0018))
        for s in (-1, 1):
            c, l, hp = s * (iw + mm) / 4, (iw - mm) / 2, p1 - p0
            for f in (Matrix.Identity(4), Tr(0, 0, ep) @ Ry(PI)):
                T_ = Tr(c, (p0 + p1) / 2, 0) @ f; q = cadre(l, hp, pr, m); poser(q, M=T_); o += q; k = panneau(l - .022, hp - .022, .009, m, .034); poser([k], M=T_ @ Tr(0, 0, ep - .0165)); o.append(k)
    zp = 1.02 - b0 - H_ / 2
    for f, s in ((Tr(w / 2 - .052, zp, ep), -1), (Tr(w / 2 - .052, zp, 0) @ Ry(PI), 1)):
        o += poser(bequille("fer_rouille", s), M=f)
    o += [box((.0030, .180, .024), (w / 2 + .0004, zp, ep / 2), "fer_rouille", bev=.0008), box((.010, .026, .012), (w / 2 + .0020, zp + .014, ep / 2), "fer_rouille", bev=.003)]
    poser(o, M=F_); q = []; hx, hy = -1.1640, y1 - .0260 + .0010
    for z in (.26, 1.05, 1.82):
        _, mv = charniere_fiche(.080, .0060, "fer_rouille"); q += poser(mv, (hx, hy, z)); q.append(box((.026, .0020, .0245), (-1.1500, hy - .0045, z), "fer_rouille", bev=.0006))
    return [Piece("porte_chambre", o + q, "ouvrant", (hx, hy, 1.04), (0, 0, 1), -100, masse=26, son="bois", note="condamnée par deux planches clouées côté couloir ; s'ouvre vers la chambre", montre=0, contact=("encadrement_chambre",))]


def planche_brute(a, b, w, ep, graine, face, mat="bois_gris", n=4, gauchi=.4):
    """Sawn board from a to b standing on edge: face is the direction its broad side looks at."""
    a, b, k = Vector(a), Vector(b), Vector(face).normalized(); t = (b - a).normalized(); k = (k - t * k.dot(t)).normalized(); o = ais((0, 0, 0), ((b - a).length, 0, 0), w, ep, graine, mat, n, gauchi); M = Matrix((t, k.cross(t), k)).transposed().to_4x4(); M.translation = a; o.data.transform(M); return o


def clou_tordu(l=.055, plie=0.0, r=.0021, a=0.0):
    """Big square-ish nail driven in at the origin, axis +Z; plie: how far the head was bent over."""
    P = spline([(0, 0, -l * .4), (0, 0, l * .10), (math.cos(a) * plie * .25, math.sin(a) * plie * .25, l * .34), (math.cos(a) * plie, math.sin(a) * plie, l * (.60 - plie * 4))], 4); d = (P[-1] - P[-2]).normalized(); t = tour(arrondi([(0, 0), (.0056, 0), (.0056, .0014), (.0030, .0026), (0, .0026)], .0006, 1), "fer_rouille", 11); poser([t], M=Matrix.Translation(P[-1]) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()); return [tube(P, r, "fer_rouille", 7), t]


@objet((-.955, 8.76, .98), (-.86, 10.16, 1.66), (.70, 8.75, 1.45), (-.95, 9.45, 1.30), (.5, 8.9, 2.3), haut=False, angle=40, expo=.4, fond=("porte_chambre", "encadrement_chambre"))
def planches_clouees():
    """Two formwork boards from the yard, nailed in a hurry over the frame: bent nails, one hammer blow beside."""
    P = []; r = random.Random(301); xf = -.9280
    for n, (za, zb, y0, y1, lw, ep, g) in enumerate(((1.10, 1.19, 8.80, 10.12, .118, .021, 31), (1.52, 1.435, 8.84, 10.06, .098, .019, 32))):
        o = [planche_brute((xf + ep / 2 + .0008, y0, za), (xf + ep / 2 + .0008, y1, zb), lw, ep, g, (1, 0, 0), "bois_gris")]; pente = (zb - za) / (y1 - y0); c = (xf + ep / 2, (y0 + y1) / 2, (za + zb) / 2)
        for y in (PORTE_N[0] - .035, PORTE_N[1] + .035):
            for k in (-1, 1):
                yy, zz = y + r.uniform(-.012, .012), za + pente * (y - y0) + k * lw * .26; pl = r.choice((0, .0, .010, .014)); o += poser(clou_tordu(.055 if pl else .020, pl, .0021, r.uniform(0, 6.28)), M=Tr(xf + ep + .0006, yy, zz) @ Ry(PI / 2))
        P.append(Piece("planche_clouee_" + "bh"[n], o, "libre", c, masse=1.4, son="bois", note="clouée sur l'encadrement, côté couloir : à arracher avec un outil (la hachette de la cour)", contact=("encadrement_chambre",)))
    return P


# ------------------------------------------------------------------ window, lace
@objet((HX0 - EPF - .06, FEN_N[0] - .04, FEN_N[2] - .06), (HX0 + .05, FEN_N[1] + .04, FEN_N[3] + .02), (-3.35, 9.15, 1.70), (-5.40, 9.83, 1.55), (-3.9, 8.9, 2.1), angle=34, expo=.8)
def fenetre_chambre():
    """Two casements inside, two louvred shutters outside, held shut by a hook. Three slats are gone: the moon comes in there."""
    m, mv_ = "bois_creme", "bois_bleu"; y0, y1, z0, z1 = FEN_N; cy = (y0 + y1) / 2; zb = z0 + .016; W, H_ = y1 - y0, z1 - zb; cz = (zb + z1) / 2
    o = [box((.190, W - .002, .022), (HX0 - .072, cy, z0 + .0060), "granito_coule", bev=.004), box((.040, W + .01, .026), (HX0 + .012, cy, z0 - .0040), "granito_coule", bev=.006)]
    F_ = Matrix(((0, 0, 1, HX0 - .105), (1, 0, 0, cy), (0, 1, 0, cz), (0, 0, 0, 1))); pr = arrondi([(0, .026), (0, -.022), (.044, -.022), (.044, .026), (.030, .031), (.012, .031), (0, .026)], [0, .002, .001, .003, .003, .003, 0], 2)[::-1]; o += poser(cadre(W - .092, H_ - .092, pr, m, "dormant"), M=F_)
    P = [Piece("fenetre_chambre", o, son="bois", note="dormant et appui")]; lw, lh = (W - .092) / 2 - .003, H_ - .092 - .006; prf = arrondi([(-.044, -.014), (-.044, .006), (-.038, .012), (-.030, .013), (-.024, .018), (-.002, .018), (0, .014), (0, -.014), (-.044, -.014)], [0, .001, .002, .002, .003, .002, .002, .001, 0], 2)
    for s, n in ((-1, "g"), (1, "d")):
        G = F_ @ Tr(s * (lw / 2 + .0015), 0, .010); k = cadre(lw, lh, prf, m, "battant"); vs = [-lh / 2 + .044, -lh / 6 + .015, lh / 6 - .015, lh / 2 - .044]; vs = np.linspace(-lh / 2 + .044, lh / 2 - .044, 4)
        for v in vs[1:3]:
            k.append(box((lw - .086, .020, .018), (0, v, .001), m, bev=.0035, wob=.0005))
        for a, b in zip(vs, vs[1:]):
            k += poser([vitre(lw - .080, b - a - .008, "verre_vitre", .003)], (0, (a + b) / 2, -.004))
        for z in (-.36, .36):
            k += poser([tour(arrondi([(0, -.032), (.0058, -.030), (.0058, .030), (0, .032)], .002, 2), "fer_rouille", 12, (0, 0, 0), (PI / 2, 0, 0))], (s * (lw / 2 + .0010), z, .0205))
        if n == "g":
            k += [box((.034, lh, .010), (lw / 2 + .0010, 0, .0225), m, bev=.003), tube([(lw / 2 - .001, -lh / 2 + .02, .0330), (lw / 2 - .001, lh / 2 - .02, .0330)], .0052, "fer_rouille", 8), box((.030, .058, .010), (lw / 2 - .001, -.06, .0330), "fer_rouille", bev=.002), tube(spline([(lw / 2, -.06, .037), (lw / 2 + .004, -.062, .053), (lw / 2 + .018, -.085, .060), (lw / 2 + .026, -.125, .059)], 5), [.0058] * 6 + [.0052] * 5 + [.0060] * 4 + [.0072], "fer_rouille", 10)]
            for z in (-.42, -.22, .18, .42):
                k.append(box((.028, .012, .010), (lw / 2 - .001, z, .0320), "fer_rouille", bev=.002))
        ax = F_ @ Vector((s * (lw + .0025), 0, .0305)); P.append(Piece("battant_chambre_" + n, poser(k, M=G), "ouvrant", tuple(ax), (0, 0, 1), -95 if s < 0 else 95, masse=4.5, son="bois", note="s'ouvre vers la chambre ; vitres : matériau verre_vitre", contact=("fenetre_chambre", "battant_chambre_g", "battant_chambre_d")))
    # shutters, flush with the outside of the wall
    F2 = Matrix(((0, 0, 1, HX0 - EPF + .020), (1, 0, 0, cy), (0, 1, 0, cz), (0, 0, 0, 1))); lw, lh = (W - .012) / 2 - .003, H_ - .010; r = random.Random(312); mo, tr_ = .055, .070
    for s, n in ((-1, "g"), (1, "d")):
        G = F2 @ Tr(s * (lw / 2 + .0015), 0, 0); f = [box((mo, lh, .030), (k * (lw - mo) / 2, 0, 0), mv_, bev=.0030, wob=.0006) for k in (-1, 1)] + [box((lw - 2 * mo + .002, h, .028), (0, z, 0), mv_, bev=.0025, wob=.0005) for z, h in ((-(lh - tr_) / 2, tr_), (-.06, .062), ((lh - tr_) / 2, tr_))]
        for e, (a, b) in enumerate(((-lh / 2 + tr_, -.091), (-.029, lh / 2 - tr_))):
            nb = int((b - a) / .036)
            for k in range(nb):
                if (n, e, k) in (("g", 1, 9), ("g", 1, 10), ("d", 1, 4)):
                    continue
                z = a + (k + .5) * (b - a) / nb; L = Tr(0, z, 0) @ Rx(math.radians(-48) + r.uniform(-.06, .06))
                if (n, e, k) == ("d", 1, 11):
                    L = Tr((lw - 2 * mo) / 2, z, .004) @ Rz(.10) @ Tr(-(lw - 2 * mo) / 2, 0, 0) @ Rx(math.radians(-62))
                f += poser([box((lw - 2 * mo + .012, .046, .0065), (0, 0, 0), mv_, bev=.0022, seg=1)], M=L)
        for k in (-1, 1):
            f += [box((.200, .026, .0040), (s * (lw / 2 - .100), k * lh * .36, -.0172), "fer_rouille", bev=.0010), tour(arrondi([(0, -.022), (.0080, -.020), (.0080, .020), (0, .022)], .002, 2), "fer_rouille", 12, (s * (lw / 2 + .0015), k * lh * .36, -.0190), (PI / 2, 0, 0))]
            for x in (.03, .10, .17):
                f.append(tour(arrondi([(.0050, 0), (.0046, .0016), (0, .0030)], .0012, 1), "fer_rouille", 8, (s * (lw / 2 - x), k * lh * .36, -.0190), (PI, 0, 0)))
        if n == "d":                                                           # hook and its eye
            f += [box((.030, lh, .010), (-lw / 2 - .0010, 0, -.0190), mv_, bev=.003, wob=.0004), tube(spline([(-lw / 2 + .030, .02, .020), (-lw / 2 + .010, .021, .023), (-lw / 2 - .030, .016, .0235), (-lw / 2 - .052, .018, .022), (-lw / 2 - .060, .020, .012)], 5), .0030, "fer_rouille", 8), tour([(.0055, .014), (.0085, .014), (.0085, .018), (.0055, .018)], "fer_rouille", 14, (-lw / 2 + .030, .02, 0))]
        ax = F2 @ Vector((s * (lw + .0030), 0, -.0190)); P.append(Piece("persienne_" + n, poser(f, M=G), "ouvrant", tuple(ax), (0, 0, 1), 95 if s < 0 else -95, masse=7, son="bois", note="s'ouvre vers dehors ; lames manquantes d'origine : la lune passe par là", contact=("fenetre_chambre", "persienne_g", "persienne_d")))
    return P


def dentelle(u0, u1, z0, z1, plis, amp, graine, large, coin=None, nv=26):
    """Lace panel hanging in a plane (u, depth, z), scalloped hem, gathered on its rod. coin: (z drop, fraction) when the rings gave way at one end."""
    r = random.Random(graine); ph = [r.uniform(0, 6.28) for _ in range(6)]; T = SIZE["dentelle"]; nu = plis * 7; H_ = z1 - z0; V, UV = [], []; k = [r.uniform(.55, 1.25) for _ in range(plis + 2)]
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu; t = u + (.012 * math.sin(2 * u * 6.28 + ph[5]) + .020 * v * math.sin(3 * u * 6.28 + ph[0])) * (1 - abs(2 * u - 1) ** 6); g = t * plis; a = amp * (.45 + .55 * min(1, v * 1.6)) * k[int(min(plis, max(0, g + .5)))]
            y = a * math.sin(g * 2 * PI + ph[1] + v * .6 * math.sin(u * 9 + ph[2])) + .012 * v * math.sin(u * 5 + ph[3]); x = u0 + (u1 - u0) * t + .35 * a * math.sin(g * 4 * PI + 2 * ph[1]) * v; z = z1 - v * H_ + (.012 * abs(math.sin(u * large / .15 * PI)) - .012) * (v > .999)
            if coin:                                                           # sagging corner: the cloth folds over itself
                q = max(0, (u - coin[1]) / (1 - coin[1])); d = coin[0] * q ** 1.6; z -= d * (1 - v * .55); x -= .32 * d * q * (1 - .3 * v); y += .030 * q * math.sin(v * 9 + u * 6)
            V.append((x, y, z)); UV.append((u * large / T, (1 - v) * H_ / T))
    m = nu + 1; return lisser(make("dentelle", V, [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(nv) for i in range(nu)], "dentelle", True, UV), 80)


@objet((HX0 - .01, 9.10, .62), (HX0 + .16, 10.62, 2.36), (-3.45, 9.25, 1.55), (HX0, 9.85, 1.50), (-4.0, 9.0, 2.0), angle=40, haut=True, expo=.7)
def rideaux_dentelle():
    """Crochet lace, made by her: one panel hangs, the other lost half its rings."""
    xt, zt = HX0 + .085, 2.285; o = []; ya, yb = 9.16, 10.56; A = Matrix(((0, 1, 0, xt), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    for y in (ya + .07, yb - .07):                                             # brackets, rod, turned ends
        o += [tour(arrondi([(.022, 0), (.022, .003), (.012, .008), (.0060, .012), (.0060, .085), (0, .086)], .002, 1), "laiton", 16, (HX0 + .001, y, zt), (0, PI / 2, 0)), tour([(.0072, -.005), (.0110, -.004), (.0110, .004), (.0072, .005)], "laiton", 16, (xt, y, zt), (PI / 2, 0, 0))]
    o.append(tube([(xt, y, zt - .004 * math.sin(PI * (y - ya) / (yb - ya))) for y in np.linspace(ya, yb, 12)], .0062, "laiton", 10))
    for y, s in ((ya, -1), (yb, 1)):
        o.append(tour(arrondi([(0, 0), (.0070, 0), (.0070, .006), (.0110, .008), (.0145, .018), (.0100, .028), (0, .032)], [0, .001, .001, .003, .006, .004, 0], 2), "laiton", 16, (xt, y, zt), (-s * PI / 2, 0, 0)))
    def anneau(y, dz=0.0, a=0.0):
        t = np.linspace(0, 2 * PI, 15); return tube([(xt + .0105 * math.cos(q) * math.cos(a) , y + .0105 * math.cos(q) * math.sin(a), zt - .0045 + dz + .0105 * math.sin(q)) for q in t], .0011, "laiton", 5)
    P = []
    for n, (a, b, g, coin) in enumerate(((9.22, 9.80, 321, None), (9.93, 10.50, 322, (.34, .42)))):
        q = dentelle(a, b, .80, zt - .020, 7, .022, g, 1.05, coin); q.data.transform(A); q.data.flip_normals() if 0 else None; an = [anneau(y, 0, .3 * (-1) ** i) for i, y in enumerate(np.linspace(a + .02, (b - .02) if not coin else a + (b - a) * .44, 8 if not coin else 4))]
        if coin:
            an += [anneau(y, 0, .2) for y in (10.31, 10.335, 10.36)]          # empty rings, pushed to the end
        P.append(Piece("rideau_dentelle_" + "gd"[n], [q] + an, son="tissu", note="dentelle découpée par l'alpha, deux faces ; tissu simulable, tenu en haut", contact=("tringle_chambre",)))
    return [Piece("tringle_chambre", o, son="métal")] + P


if __name__ == "__main__":
    principal()
