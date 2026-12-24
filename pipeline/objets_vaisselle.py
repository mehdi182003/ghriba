"""What fills the kitchen: pots, crockery, tins, the meal left on the table, tools. Same rules and same folder as objets_cuisine.py.

usage: objets_vaisselle.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_vaisselle.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
import objets_cuisine
import textures_tissus
from objets_cuisine import *

AVANT = set(ATELIER)
lieu("cuisine")
GZ = .8658                                                     # top of the cast grids
ETA = Tr(KX1, 1.400, 0) @ Rz(-PI / 2)                          # shelf on the wall of the cooker: X towards -y, front at -Y
E1, E2 = 1.360, 1.730                                          # tops of its two boards
G_CUI = ("cuisiniere", "cuisiniere_bouton_1", "cuisiniere_bouton_2", "cuisiniere_bouton_3", "cuisiniere_bouton_4", "cuisiniere_bouton_5", "cuisiniere_grille_g", "cuisiniere_grille_d", "cuisiniere_four", "cuisiniere_tiroir")
G_TAB = ("table_cuisine", "nappe_ciree")
G_BUF = ("buffet_cuisine", "buffet_cuisine_porte_g", "buffet_cuisine_porte_d")
ZN = TH + .0022                                                # top of the oilcloth


# ------------------------------------------------------------------ labels
def atlas(cle, u, v):
    """Point (u, v) of a label, 0..1 with v up, in the 2048 px sheet of printed tins."""
    x, y, w, h = BOITES[cle]; u, v = min(.998, max(.002, u)), min(.995, max(.005, v)); return ((x + u * w) / 2048, 1 - (y + (1 - v) * h) / 2048)


def fer_blanc(o):
    """Bare tin: puts a part made of boites_fer on the plain corner of the sheet, at real scale."""
    me = o.data; uv = me.uv_layers[0].data if me.uv_layers else me.uv_layers.new().data
    for p in me.polygons:
        n = [abs(c) for c in p.normal]; a = n.index(max(n)); i, j = ((1, 2), (0, 2), (0, 1))[a]
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = atlas("couvercle", .5 + c[i] / .5, 1 - abs((.5 + c[j] / .140) % 2 - 1))
    o["uv"] = 1; return o


def manchon(cle, pts, seg=40, face=-PI / 2):
    """Label wrapped once round a turned body. pts: [(r, z)] from bottom to top; face: where the first drawing looks."""
    z0, z1 = pts[0][1], pts[-1][1]; V, UV, G = [], [], []; m = seg + 1
    for r, z in pts:
        for k in range(m):
            a = face - PI / 2 + 2 * PI * k / seg; V.append((r * math.cos(a), r * math.sin(a), z)); UV.append(atlas(cle, k / seg, (z - z0) / (z1 - z0)))
    G = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(pts) - 1) for k in range(seg)]; o = make("manchon", V, G, "boites_fer", True, UV); o["uv"] = 1; return lisser(o, 50)


def boite_ronde(cle, r, h):
    """Round tin with an inside: (body, lid), both standing on z = 0 and in place."""
    c = [manchon(cle, arrondi([(r - .0016, .0004), (r, .0022), (r, .0044), (r - .0006, .0052), (r - .0006, h - .0250), (r, h - .0240), (r, h - .0225), (r - .0014, h - .0215)], .0006, 1)), fer_blanc(tour(arrondi([(r - .0014, h - .0216), (r - .0014, h - .0006), (r - .0022, h), (r - .0030, h - .0006), (r - .0030, .0030), (0, .0030)], .0005, 1), "boites_fer", 40)), fer_blanc(tour([(0, .0012), (r - .0024, .0012), (r - .0016, .0004)], "boites_fer", 40))]
    l = [fer_blanc(tour(arrondi([(r - .0004, h - .0195), (r + .0004, h - .0200), (r + .0004, h + .0006), (r - .0012, h + .0020), (r - .0050, h + .0020), (r - .0064, h + .0010), (r * .55, h + .0010), (r * .52, h + .0018), (0, h + .0018)], .0008, 2), "boites_fer", 40))]; return c, l


def paquet(cle, w, d, h, faces=(0, 0, 1, 1), u=(.5, .5)):
    """Printed carton. The front carries the middle of the first label, the sides what follows."""
    P = w + d; V, UV, G = [], [], []; U = [.25 - w / P / 4, .25 + w / P / 4, .75 - w / P / 4, .75 + w / P / 4]; C = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; u0 = U[i]; u1 = U[(i + 1) % 4] + (1 if i == 3 else 0); k = len(V); V += [(*a, 0), (*b, 0), (*b, h), (*a, h)]; UV += [atlas(cle, u0 % 1, 0), atlas(cle, u1 % 1, 0), atlas(cle, u1 % 1, 1), atlas(cle, u0 % 1, 1)]; G.append((k, k + 1, k + 2, k + 3))
    UV[12:16] = [atlas(cle, .51, 0), atlas(cle, .56, 0), atlas(cle, .56, 1), atlas(cle, .51, 1)]; UV[4:8] = UV[12:16]; o = make("paquet", V, G, "boites_fer", False, UV); o["uv"] = 1; return [o, box((w - .0004, d - .0004, h - .0004), (0, 0, h / 2), "carton", bev=.0008)]


# ------------------------------------------------------------------ metal
def pot_alu(r, h, ep=.0022, m="alu_cuisine", seg=40, bord=.004):
    """Spun pan body, inside included."""
    return tour(arrondi([(0, .0010), (r * .55, .0010), (r * .86, 0), (r, r * .13), (r, h - .003), (r + bord, h), (r + bord, h + .0020), (r - ep, h + .0010), (r - ep, r * .15), (r * .84, ep), (0, ep)], [0, .02, .02, .02, .002, .001, .001, .002, .02, .02, 0], 2), m, seg)


def oreille(r, z, a, l=.046, s=.026, m="alu_cuisine", ep=.0042):
    """Riveted loop handle on the side of a pot of radius r."""
    M = Rz(a) @ Tr(r, 0, z); o = [tube(coude([(-.001, -l, 0), (s, -l, .002), (s, l, .002), (-.001, l, 0)], .020, 5), ep, m, 10, flat=.8)]
    for t in (-1, 1):
        o.append(tour(arrondi([(.0095, -.0010), (.0095, .0012), (.0040, .0030), (0, .0030)], .001, 1), m, 12, (-.0006, t * l, 0), (0, PI / 2, 0)))
    return poser(o, M=M)


@objet((3.96, 2.68, .84), (4.56, 3.02, 1.30), (3.15, 2.25, 1.32), (4.36, 2.86, 1.03), (3.2, 3.0, 1.9), haut=True, expo=.4, fond=G_CUI)
def couscoussier():
    """Two-storey aluminium couscous steamer, the cloth that seals the joint still tied round it."""
    M = CUI @ Tr(-.138, .418, GZ); a = "alu_cuisine"; b = [tour(arrondi([(0, .0012), (.070, .0012), (.092, 0), (.116, .016), (.132, .072), (.124, .132), (.106, .168), (.106, .186), (.110, .188), (.110, .190), (.1040, .189), (.1038, .168), (.1215, .131), (.1294, .072), (.1140, .018), (.0915, .0026), (0, .0032)], [0, .02, .012, .02, .04, .03, .012, .002, .001, .001, .002, .012, .03, .04, .02, .012, 0], 3), a, 44)] + oreille(.1290, .098, 0) + oreille(.1290, .098, PI)
    P = [Piece("couscoussier_marmite", poser(b, M=M), "libre", masse=.9, son="aluminium", note="marmite du bas, vide")]
    tr = [rond(0, 0, .1000, 40)] + [rond(q * .019 * math.cos(t), q * .019 * math.sin(t), .0032, 6) for q in range(5) for t in (np.arange(max(1, 6 * q)) * 2 * PI / max(1, 6 * q))]
    h = [plaque(tr, .0016, 0, a), tour(arrondi([(.0990, .0008), (.1010, -.0040), (.1010, .0300), (.1110, .0330), (.1330, .0400), (.1360, .1280), (.1400, .1300), (.1400, .1320), (.1338, .1312), (.1306, .0416), (.1090, .0350), (.0990, .0310), (.0990, .0008)], [0, .001, .004, .004, .010, .003, .001, .001, .003, .010, .004, .003, 0], 2), a, 44)] + oreille(.1335, .092, 0) + oreille(.1335, .092, PI)
    P.append(Piece("couscoussier_haut", poser(h, M=M @ Tr(0, 0, .1905 - .030)), "libre", masse=.7, son="aluminium", note="panier percé ; peut cacher un petit objet", contact=("couscoussier_marmite",)))
    f = []                                                                     # strip of cloth soaked in flour, tied
    n, q = 60, 5; V = [((.1125 + .0030 * math.sin(PI * j / (q - 1)) + .0010 * noise.noise(Vector((i * .5, j, 3)))) * math.cos(2 * PI * i / n), (.1125 + .0030 * math.sin(PI * j / (q - 1)) + .0010 * noise.noise(Vector((i * .5, j, 3)))) * math.sin(2 * PI * i / n), .176 + .014 * j / (q - 1) + .0012 * math.sin(i * .9 + j)) for i in range(n) for j in range(q)]; e = make("bande", V, [(i * q + j, ((i + 1) % n) * q + j, ((i + 1) % n) * q + j + 1, i * q + j + 1) for i in range(n) for j in range(q - 1)], "coton", True); boxuv(e); f.append(lisser(e, 60))
    f.append(tour(arrondi([(0, -.007), (.0080, -.005), (.0080, .005), (0, .007)], .004, 2), "coton", 10, (0, -.1190, .183), (PI / 2, 0, .3)))
    for s in (-1, 1):
        k = sheet(lambda u, v, s=s: Vector((s * (.004 + .040 * v) + (u - .5) * .020 * s * .4, -.1200 - .006 * math.sin(v * 3), .184 - .034 * v - (u - .5) * .016 + .002 * math.sin(v * 7 + s))), 4, 8, "coton", "bout", .0010); f.append(k)
    P.append(Piece("couscoussier_bande", poser(f, M=M), son="tissu", note="bande de tissu qui bouche le joint ; solidaire de la marmite", contact=("couscoussier_marmite", "couscoussier_haut")))
    c = [tour(arrondi([(.1330, 0), (.1435, 0), (.1435, .0024), (.1300, .0060), (.090, .0240), (.030, .0320), (.012, .0320), (0, .0320), ], [0, .001, .002, .012, .03, .01, .002, 0], 3), a, 44), tour([(0, .0296), (.030, .0296), (.090, .0216), (.1300, .0036), (.1330, 0)], a, 44), tour(arrondi([(.0090, .031), (.0070, .036), (.0070, .042), (.0190, .046), (.0190, .053), (0, .058)], .004, 3), "bakelite", 24)]
    P.append(Piece("couscoussier_couvercle", poser(c, M=M @ Tr(.002, -.001, .1905 - .030 + .1324) @ Ry(.006)), "libre", masse=.3, son="aluminium", contact=("couscoussier_haut",))); return P


@objet((3.96, 2.42, .84), (4.36, 2.74, 1.14), (3.35, 2.10, 1.18), (4.13, 2.57, .955), (3.2, 2.9, 1.8), expo=.4, fond=G_CUI)
def bouilloire():
    """Blue enamel kettle. Once there is gas again, its steam brings out what a finger wrote on the window pane."""
    M = CUI @ Tr(.138, .172, GZ) @ Rz(2.5); m = "email_bleu"; b = [tour(arrondi([(0, .0014), (.068, .0014), (.082, 0), (.0935, .0100), (.0960, .040), (.0860, .080), (.0640, .108), (.0440, .1165), (.0440, .1200), (.0415, .1200), (.0415, .1150), (.0620, .1055), (.0835, .078), (.0935, .040), (.0910, .0110), (.0800, .0024), (0, .0034)], [0, .01, .006, .01, .03, .03, .014, .002, .001, .001, .002, .014, .03, .03, .01, .006, 0], 3), m, 44)]
    s = spline([(.076, 0, .036), (.100, 0, .050), (.118, 0, .078), (.130, 0, .106), (.146, 0, .121)], 5); b += [tube(s, [.0200 - .0110 * (i / (len(s) - 1)) ** .7 for i in range(len(s))], m, 16, cap=False), tour([(0, 0), (.0078, 0)], "noir", 12, tuple(s[-1] - (s[-1] - s[-3]) * .30), tuple((s[-1] - s[-3]).to_track_quat("Z", "Y").to_euler()))]
    for t in (-1, 1):
        b.append(tour(arrondi([(.0130, 0), (.0130, .0020), (.0070, .0050), (0, .0050)], .001, 2), m, 16, (t * .0660, 0, .1040), (0, t * .72, 0))); b.append(tube([(t * .0700, -.010, .1080), (t * .0740, -.007, .1160), (t * .0750, 0, .1190), (t * .0740, .007, .1160), (t * .0700, .010, .1080)], .0024, "acier_bleui", 8))
    P = [Piece("bouilloire", poser(b, M=M), "libre", masse=.7, son="tôle émaillée", note="vide ; à remplir au robinet, une fois la pompe réamorcée")]
    c = [tour(arrondi([(.0400, -.0060), (.0412, -.0060), (.0412, .0006), (.0480, .0010), (.0480, .0026), (.0380, .0060), (.0100, .0120), (0, .0120)], [0, .0004, .0006, .0008, .001, .006, .004, 0], 2), m, 36), tour([(0, .0100), (.0100, .0100), (.0370, .0044), (.0400, -.0060)], m, 36), tour(arrondi([(.0055, .0110), (.0045, .0150), (.0110, .0200), (.0110, .0250), (0, .0285)], .003, 3), "bakelite", 20)]
    P.append(Piece("bouilloire_couvercle", poser(c, M=M @ Tr(0, 0, .1202)), "libre", masse=.08, son="tôle émaillée", contact=("bouilloire",)))
    h = [Vector((.0740 * math.cos(t) * (1 + .10 * math.sin(t)), .0, .0920 * math.sin(t))) for t in np.linspace(0, PI, 25)]; q = [tube(h, .0024, "acier_bleui", 8), tube(h[8:17], [.0060, .0078, .0082, .0082, .0082, .0082, .0082, .0078, .0060], "teck", 14)]
    P.append(Piece("bouilloire_anse", poser(q, M=M @ Tr(0, 0, .1180) @ Rx(.95)), "ouvrant", tuple(M @ Vector((0, 0, .1180))), tuple((M.to_3x3() @ Vector((1, 0, 0)))), -54, masse=.05, son="métal", note="anse rabattue ; se redresse", contact=("bouilloire", "bouilloire_couvercle"))); return P


@objet((KX1 - .26, .76, E1 - .28), (KX1 + .01, 2.04, E2 + .02), (3.30, .85, 1.72), (KX1, 1.40, 1.50), (3.1, 1.9, 2.2), expo=.5)
def etagere_cuisine():
    """Two painted boards on iron brackets, edged with scalloped gingham, a rail with hooks below."""
    o = []; b = "bois_creme"; L = 1.240; D = .215
    for z in (E1, E2):
        o.append(planche(L, D, .022, (0, -D / 2 - .001, z - .011), b)); n = 64; w = L - .01; V = []
        for i in range(n * 5 // 2 + 1):                                        # scalloped edging, pinned
            x = -w / 2 + w * i / (n * 5 // 2); t = (i % 10) / 10; f = .036 + .015 * math.sin(PI * t) ** .6; y = -D - .0022 - .0008 * math.sin(i * .37) - .0006 * math.sin(i * .11); V += [(x, y, z - .001), (x, y - .0004, z - .022), (x, y - .0016 - .0010 * math.sin(i * .23), z - f)]
        e = make("volant", V, [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(n * 5 // 2) for j in range(2)], "vichy_rouge", True, [(p[0] / .20, p[2] / .20) for p in V]); k = e.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = .0008, 0; apply(e); o.append(lisser(e, 60))
        for i in range(9):
            o += vis((-w / 2 + .02 + (w - .04) * i / 8, -D - .0030, z - .009), (0, -1, 0), .0026, "laiton")[:1]
        for s in (-1, 1):                                                      # brackets
            x = s * .46; r = "fer_rouille"; o += [box((.018, D - .030, .0035), (x, -(D - .030) / 2, z - .0238), r, bev=.0008), box((.018, .0035, .165), (x, -.0022, z - .022 - .0825), r, bev=.0008)]
            c = spline([(x, -.0040, z - .172), (x, -.040, z - .150), (x, -.092, z - .098), (x, -.128, z - .052), (x, -.158, z - .034), (x, -.172, z - .046), (x, -.162, z - .058), (x, -.150, z - .052)], 5); o.append(tube(c, .0034, r, 8, flat=1.6)); o += vis((x, -.0040, z - .070), (0, -1, 0), .0040, r) + vis((x, -.0040, z - .150), (0, -1, 0), .0040, r)
    zr = E1 - .085; o.append(tube([(-.44, -.052, zr), (.44, -.052, zr)], .0050, "chrome", 10))
    for s in (-.43, .43):
        o += [tube([(s, -.052, zr), (s, -.001, zr)], .0042, "chrome", 8), tour(arrondi([(.0140, 0), (.0140, .0020), (.0060, .005)], .001, 1), "chrome", 16, (s, -.0005, zr), (PI / 2, 0, 0))]
    return [Piece("etagere_cuisine", poser(o, M=ETA), masse=6, son="bois")]


def crochet(x, zr):
    """S hook over the rail: returns its parts and the point where things hang."""
    return [tube(spline([(x, -.0440, zr - .004), (x, -.0460, zr + .0062), (x, -.0540, zr + .0072), (x, -.0590, zr), (x, -.0570, zr - .018), (x, -.0560, zr - .030), (x, -.0610, zr - .038), (x, -.0680, zr - .032)], 4), .0015, "chrome", 6)]


@objet((KX1 - .30, .85, .76), (KX1 + .01, 1.92, E1 - .05), (3.50, 1.02, 1.32), (KX1 - .05, 1.38, 1.09), (3.3, 1.9, 1.9), expo=.5, fond=("etagere_cuisine",))
def ustensiles_mur():
    """Ladle, skimmer, sieve, frying pan and grater on their hooks."""
    zr = E1 - .085; P = []; a = "alu_cuisine"; y = -.0600; z0 = zr - .0335
    def pend(nom, x, o, masse, son, note="", rz=0.0):
        P.append(Piece(nom, poser(crochet(x, zr) + poser(o, M=Tr(x, y, z0) @ Rz(rz)), M=ETA), "libre", masse=masse, son=son, note=note or "pendu à la barre"))
    def manche(l, w=.0062):                                                   # flat handle with its eye, hanging from z = 0
        h = [tube([(0, 0, .0010), (0, 0, -.018)], .0001, a, 3)] if 0 else []; c = [(.0075 * math.cos(t), .0075 * math.sin(t) - .0035) for t in np.linspace(-1.1, PI + 1.1, 16)]; q = plaque([c + [(-w, -.035), (-w * 1.05, -l), (w * 1.05, -l), (w, -.035)], rond(0, -.0035, .0042, 12)], .0018, .0004, a); q.data.transform(AXE_Y); return h + [q]
    l = .235; o = manche(l); cup = tour(arrondi([(0, -.0300), (.022, -.0270), (.040, -.0110), (.0440, 0), (.0452, .0012), (.0430, .0004), (.0385, -.0105), (.0212, -.0252), (0, -.0280)], [0, .02, .02, .001, .001, .001, .02, .02, 0], 3), a, 32); o += poser([cup], M=Tr(0, -.0412, -l + .0140) @ Rx(-.35)); pend("louche", -.360, o, .15, "aluminium")
    tr = [rond(0, 0, .0520, 32)] + [rond(q * .0125 * math.cos(t + q), q * .0125 * math.sin(t + q), .0026, 7) for q in range(4) for t in np.arange(max(1, 6 * q)) * 2 * PI / max(1, 6 * q)]; k = [plaque(tr, .0014, 0, a), tour(arrondi([(.0510, -.0007), (.0540, .0004), (.0560, .0040), (.0570, .0040), (.0552, -.0004), (.0520, -.0014), (.0510, -.0007)], .0006, 1), a, 36)]
    pend("ecumoire", -.215, manche(.215) + poser(k, M=Tr(0, -.0045, -.268) @ Rx(PI / 2 - .06)), .13, "aluminium")
    r_ = .108; t = [tour(arrondi([(r_, -.030), (r_, .030), (r_ - .0035, .030), (r_ - .0035, -.030), (r_, -.030)], .0004, 1), "bois_blanc", 40), tour(arrondi([(r_ + .0004, .014), (r_ + .0032, .015), (r_ + .0032, .029), (r_ + .0004, .030)], .0006, 1), "bois_blanc", 40)]          # sieve: hoop and wires
    for i in range(-15, 16):
        d = i * .0068; w = math.sqrt(max(0, (r_ - .003) ** 2 - d * d)); t += [tube([(d, -w, .0135), (d, w, .0135)], .00055, "alu_brosse", 3, cap=False), tube([(-w, d, .0145), (w, d, .0145)], .00055, "alu_brosse", 3, cap=False)]
    pend("tamis", -.005, poser(t, M=Tr(0, .012, -r_ - .0010) @ Rx(PI / 2 + .06)), .3, "bois", "tamis à semoule")
    h = manche(.150, .0085)[0]; h.data.materials[0] = material("fonte_grasse"); po = tour(arrondi([(0, 0), (.082, 0), (.108, .036), (.1100, .037), (.1090, .0385), (.0795, .0026), (0, .0026)], [0, .012, .001, .001, .001, .012, 0], 3), "fonte_grasse", 40); pend("poele", .232, [h] + poser([po], M=Tr(0, .034, -.252) @ Rx(PI / 2)), .9, "fer")
    g = plaque([rrect(.090, .205, .008, 4)] + [rond(x * .0105 + (.005 if j % 2 else 0), j * .0135 - .055, .0024, 6) for j in range(10) for x in range(-3, 4)], .0010, 0, "zinc_galva")
    w = [tube(coude([(-.0400, -.098, 0), (-.0400, .100, 0), (-.008, .128, 0), (.008, .128, 0), (.0400, .100, 0), (.0400, -.098, 0)], .012, 4), .0022, "zinc_galva", 7)]; pend("rape", .400, poser([g] + w, M=Tr(0, .006, -.1300) @ AXE_Y), .15, "tôle"); return P


@objet((KX1 - .26, .76, E1 - .01), (KX1, 2.03, E1 + .24), (3.86, 1.35, 1.58), (KX1 - .10, 1.67, 1.445), (3.3, 2.0, 2.0), expo=.4, fond=("etagere_cuisine",))
def boites_cuisine():
    """Row of printed tins, a carton of salt, a sachet of yeast. The tins are hollow: things can be hidden in them."""
    P = []; r = random.Random(5)
    for cle, x, y, rr, h, note in (("sucre", -.505, -.112, .0640, .172, "vide"), ("cafe", -.355, -.100, .0550, .148, "un fond de café moulu"), ("the", -.228, -.118, .0460, .124, "peut cacher le fusible, au choix du scénario")):
        c, l = boite_ronde(cle, rr, h); M = ETA @ Tr(x, y, E1 + .0002) @ Rz(r.uniform(-.35, .35)); P += [Piece("boite_" + cle, poser(c, M=M), "libre", masse=.2, son="fer-blanc", note=note), Piece("boite_%s_couvercle" % cle, poser(l, M=M), "libre", masse=.05, son="fer-blanc", contact=("boite_" + cle,))]
    P.append(Piece("paquet_sel", poser(paquet("sel", .108, .060, .128), M=ETA @ Tr(-.105, -.105, E1 + .0002) @ Rz(-.22)), "libre", masse=.6, son="carton", note="paquet de sel fin entamé"))
    s = make("sachet", [((i / 6 - .5) * .066, -.0060 * (1 - (2 * i / 6 - 1) ** 4) * (1 - (2 * j / 6 - 1) ** 4) * k, j / 6 * .078) for k in (1, -.4) for j in range(7) for i in range(7)], [tuple(q + 49 * k for q in ((j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) if not k else (j * 7 + i, j * 7 + i + 7, j * 7 + i + 8, j * 7 + i + 1))) for k in (0, 1) for j in range(6) for i in range(6)], "boites_fer", True, [atlas("levure", 1 - i / 6 if k else i / 6, j / 6) for k in (0, 1) for j in range(7) for i in range(7)]); s["uv"] = 1
    P.append(Piece("sachet_levure", poser([s], M=ETA @ Tr(-.030, -.088, E1 + .0006) @ Rz(.10) @ Rx(-.20)), "libre", masse=.02, son="papier", contact=("paquet_sel",))); return P


@objet((KX1 - .22, .80, E1 - .01), (KX1, 1.42, E1 + .36), (3.85, .85, 1.56), (KX1 - .10, 1.13, 1.445), (3.4, 1.7, 2.0), expo=.4, fond=("etagere_cuisine",))
def radio_cuisine():
    """Transistor radio: walnut-look sides, pierced grille, dial glass, folding aerial. It crackles when something comes near."""
    W, H_, D = .262, .162, .066; M = ETA @ Tr(.260, -.088, E1) @ Rz(.16); b, c = "plastique_noir", "chrome"; o = [solide(lambda x, y, z: scut(rbox(x, y, z, (0, 0, H_ / 2), (W / 2, D / 2, H_ / 2), .012), rbox(x, y, z, (0, -D / 2, H_ / 2), (W / 2 - .009, .0030, H_ / 2 - .009), .006), .001), (-W / 2, -D / 2, 0), (W / 2, D / 2, H_), .0030, "noyer_verni", 2400, "coffre")]; y = -D / 2 + .0028; F_ = lambda x, z, d=0.0: Tr(x, y - d, z) @ AXE_Y
    gw, gh = .138, .106; tr = [rrect(gw, gh, .006, 3)] + [rond(i * .0082 + (.0041 if j % 2 else 0), j * .0072, .0026, 6) for j in range(-6, 7) for i in range(-8, 9) if abs(i * .0082 + .0041 * (j % 2)) < gw / 2 - .007]; o += [box((W - .020, .002, H_ - .020), (0, y + .0012, H_ / 2), b, bev=0)] + poser([plaque(tr, .0014, 0, "alu_brosse")], M=F_(-.050, H_ / 2, .0010)) + poser(cadre(gw, gh, arrondi([(0, 0), (0, .0026), (.0030, .0026), (.0036, 0)], .0008, 1), c), M=F_(-.050, H_ / 2, .0004))
    X = .076; o += poser([moulure(.088, .044, .003, [(.001, 0), (0, .0004), (0, .0020), (.001, .0026)], "email_jauni", n=2)], M=F_(X, .118))                                   # dial
    for i in range(21):
        o.append(box((.0007, .0003, .010 if i % 5 == 0 else .005), (X - .036 + i * .0036, y - .0028, .123), "bakelite", bev=0))
    o += poser([lettrage("88   94   100  104", .0036, .00012, "bakelite", Matrix.Identity(4), .16, .072)], M=F_(X, .110, .0028)) + poser([lettrage("PO", .0040, .00012, "bakelite", Tr(-.032, 0, 0)), lettrage("GO", .0040, .00012, "bakelite", Tr(-.018, 0, 0)), lettrage("FM", .0040, .00012, "bakelite", Tr(.032, 0, 0)), lettrage("الجزائر", .0048, .00012, "bakelite", Tr(.006, 0, 0), .66)], M=F_(X, .102, .0028)); o.append(box((.0012, .0006, .032), (X + .011, y - .0034, .118), "plastique_rouge", bev=0)); o += poser(cadre(.086, .042, arrondi([(0, 0), (0, .0036), (.0028, .0036), (.0034, 0)], .0008, 1), c), M=F_(X, .118))
    o += poser([lettrage("نغم", .0096, .0004, "dorure_usee", Tr(.026, .0006, 0), .78), lettrage("NAGHAM", .0072, .0004, "dorure_usee", Tr(-.018, 0, 0), .20)], M=F_(-.050, .0200, .0002)); P = []
    yb = D / 2; B_ = lambda x, z, d=0.0: Tr(x, yb + d, z) @ Rz(PI) @ AXE_Y          # the back: a moulded cover, its slots, four screws, the battery hatch
    o.append(box((.146, .0010, .040), (0, yb + .0001, H_ / 2 + .034), "noir_use", bev=0)); fe = [rrect(.0030, .034, .0014, 1)]; t = [rrect(W - .026, H_ - .026, .007, 3)] + [[(x + a, z + b) for a, b in fe[0]] for z in (.034,) for x in [q * .0085 for q in range(-8, 9)]]; o += poser([plaque(t, .0016, 0, b)], M=B_(0, H_ / 2, .0004)); o += poser([moulure(.128, .050, .004, [(.0008, 0), (0, .0004), (0, .0014), (.0010, .0020)], b, n=2)], M=B_(0, .050, .0010)); o += poser([lettrage("6 X 1,5 V", .0070, .0003, b, Tr(0, 0, 0), .2)], M=B_(0, .050, .0030))
    o += [tour(arrondi([(.0034, 0), (.0034, .0006), (.0024, .0014), (0, .0016)], .0004, 1), "alu_brosse", 14, (x, yb + .0010, z), (-PI / 2, 0, 0)) for x in (-W / 2 + .020, W / 2 - .020) for z in (.021, H_ - .021)] + [box((.0046, .0003, .0008), (x, yb + .0027, z), "noir_use", (0, .6 * i - .5, 0), 0) for i, (x, z) in enumerate((x, z) for x in (-W / 2 + .020, W / 2 - .020) for z in (.021, H_ - .021))]
    o += [box((.016, .0030, .0036), (0, yb + .0022, .0735), b, bev=.0006)] + [box((.014, .0004, .0004), (0, yb + .0038, .0735 + q * .0011), b, bev=0) for q in (-1, 0, 1)] + poser([tour([(.0026, -.004), (.0026, .0012), (.0044, .0014), (.0044, .0002)], "laiton", 16)], M=B_(-.098, .040, .0006))
    for i, x in enumerate((X - .024, X + .024)):
        k = [tour(arrondi([(.0170, 0), (.0170, .0100), (.0155, .0120), (0, .0120)], .0012, 2), b, 30), tour(arrondi([(.0130, .0118), (.0130, .0126), (0, .0126)], .0003, 1), "alu_brosse", 30), box((.0014, .0080, .0008), (0, .0085, .0128), "plastique_rouge", bev=0)]; k += [box((.0012, .0014, .0090), (.0170 * math.cos(t), .0170 * math.sin(t), .0054), b, (0, 0, t), 0) for t in np.arange(20) * 2 * PI / 20]; C_ = M @ F_(x, .058); P.append(Piece("radio_cuisine_bouton_" + ("volume", "stations")[i], poser(k, M=C_ @ Rz(-.8 if i else .6)), "ouvrant", tuple(C_ @ Vector((0, 0, 0))), tuple(C_.to_3x3() @ Vector((0, 0, 1))), -270, masse=.01, son="plastique", contact=("radio_cuisine",)))
    o.append(box((.060, .0030, .0090), (X, y - .0010, .0230), "alu_brosse", bev=.0008)); o += [box((.0135, .0060, .0070), (X - .020 + i * .020, y - .0035 - (.0015 if i != 1 else -.001), .0230), b, bev=.001) for i in range(3)]
    for s in (-1, 1):
        o.append(tour(arrondi([(.0075, 0), (.0075, .0040), (.0055, .0060), (0, .0060)], .001, 1), c, 16, (s * W / 2, .002, H_ - .018), (0, s * PI / 2, 0)))
    o.append(tour(arrondi([(.0050, -.006), (.0050, .006), (0, .006)], .001, 1), c, 12, (-W / 2 + .018, D / 2 - .010, H_ + .002))); r_ = "radio_cuisine"; o += [box((.018, .010, .003), (s * .10, 0, -.0002 + .0015), "caoutchouc", bev=.0005) for s in (-1, 1)]
    P.insert(0, Piece(r_, poser(o, M=M), "libre", masse=1.1, son="bois creux", note="marche sur piles : peut grésiller sans courant quand Teryel approche"))
    a = W / 2 + .0035; q = [tube(coude([(-a, .002, H_ - .018), (-a, .002, H_ + .036), (a, .002, H_ + .036), (a, .002, H_ - .018)], .016, 5), .0032, c, 9, flat=1.5), tube([(-.062, .002, H_ + .036), (.062, .002, H_ + .036)], .0062, b, 12)]; C_ = M @ Vector((0, .002, H_ - .018)); P.append(Piece("radio_cuisine_poignee", poser(q, M=M), "ouvrant", tuple(C_), tuple(M.to_3x3() @ Vector((1, 0, 0))), 85, masse=.05, son="métal", contact=("radio_cuisine",)))
    p0 = Vector((-W / 2 + .018, D / 2 - .010, H_ + .009)); d = Vector((-.45, .05, .90)).normalized(); q = []; l0 = 0
    for i, (l, r) in enumerate(((.075, .0030), (.045, .0022), (.030, .0015))):
        q.append(tube([p0 + d * l0, p0 + d * (l0 + l)], r, c, 9)); l0 += l
    q.append(tour(arrondi([(0, -.0030), (.0030, -.002), (.0030, .002), (0, .0030)], .0015, 2), c, 10, tuple(p0 + d * l0))); P.append(Piece("radio_cuisine_antenne", poser(q, M=M), "ouvrant", tuple(M @ p0), tuple(M.to_3x3() @ Vector((0, 1, 0))), 60, masse=.02, son="métal", note="antenne orientable, repliée aux deux tiers", contact=("radio_cuisine", "radio_cuisine_poignee"))); return P


@objet((KX1 - .30, .80, E2 - .01), (KX1, 2.05, E2 + .28), (3.45, .92, 2.10), (KX1 - .10, 1.45, 1.83), (3.2, 2.2, 2.5), expo=.5, fond=("etagere_cuisine",))
def batterie_cuisine():
    """Top board: pressure cooker, three nested saucepans, the brass mortar and its pestle."""
    P = []; a, k = "alu_cuisine", "bakelite"; M = ETA @ Tr(-.430, -.128, E2 + .0002) @ Rz(.5); r = .108; h = .135
    b = [pot_alu(r, h, .003, seg=48, bord=.006)] + [q for t in (0, PI) for q in poser([solide(lambda x, y, z: scut(rbox(x, y, z, (.020, 0, 0), (.022, .036, .0085), .007), rbox(x, y, z, (.014, 0, 0), (.011, .021, .02), .006), .002), (0, -.036, -.009), (.043, .036, .009), .0028, k, 420, "poignee")], M=Rz(t) @ Tr(r - .004, 0, h - .030))]
    P.append(Piece("cocotte", poser(b, M=M), "libre", masse=1.6, son="aluminium", note="cocotte-minute, creuse"))
    c = [tour(arrondi([(r - .004, -.002), (r + .0085, -.002), (r + .0085, .0075), (r - .006, .0105), (.060, .0200), (.030, .0215), (0, .0215)], [0, .002, .003, .01, .02, .01, 0], 2), a, 48), tour([(0, .0190), (.060, .0175), (r - .008, .0080), (r - .004, -.002)], a, 48)]
    c += [solide(lambda x, y, z: scut(rbox(x, y, z, (0, 0, .0360 - 1.3 * x * x * 1.0), (r + .017, .0125, .0060), .004), cyl(x, y, z, (0, 0, .036), .0060, .05, .001), .001), (-r - .018, -.013, .012), (r + .018, .013, .044), .0030, a, 900, "etrier")]
    for s in (-1, 1):
        c.append(box((.0070, .024, .042), (s * (r + .0140), 0, .0030), a, bev=.002)); c.append(box((.014, .024, .0060), (s * (r + .0105), 0, -.0160), a, bev=.002))
    c += [tube([(0, 0, .020), (0, 0, .060)], .0055, "chrome", 12), solide(lambda x, y, z: np.hypot(x, y) - .0290 - .0045 * np.cos(np.arctan2(y, x) * 6) + np.maximum(0, np.abs(z - .066) - .004) * 1.2, (-.035, -.035, .054), (.035, .035, .078), .0024, k, 900, "volant"), tour(arrondi([(.0080, .012), (.0080, .026), (.0120, .029), (.0120, .040), (.0050, .046), (0, .046)], .002, 2), "chrome", 16, (.052, .040, 0))]
    P.append(Piece("cocotte_couvercle", poser(c, M=M @ Tr(0, 0, h + .0022)), "libre", masse=.9, son="aluminium", note="couvercle à étrier, soupape", contact=("cocotte",)))
    M = ETA @ Tr(-.090, -.112, E2 + .0002); z = 0
    for i, (r, h, t) in enumerate(((.094, .088, .75), (.080, .076, .95), (.067, .064, .60))):
        o = [pot_alu(r, h, seg=32)]; m = [solide(lambda x, y, z: rbox(x, y * (1 + 1.2 * np.clip(.05 - x, 0, 1)), z - .10 * x * x, (.078, 0, 0), (.070, .0110, .0070), .0055), (0, -.013, -.009), (.152, .013, .012), .0026, k, 380, "manche"), box((.020, .016, .010), (.006, 0, 0), a, bev=.002), tube([(.142, -.004, .004), (.150, 0, .005), (.142, .004, .004)], .0012, "chrome", 5)]; o += poser(m, M=Rz(-t) @ Tr(r + .001, 0, h - .012)); P.append(Piece("casserole_%d" % (i + 1), poser(o, M=M @ Tr(.002 * i, .003 * i, z) @ Rz(0)), "libre", masse=.45 - .1 * i, son="aluminium", note="emboîtées", contact=tuple("casserole_%d" % j for j in (1, 2, 3)))); z += .0200
    M = ETA @ Tr(.300, -.118, E2 + .0002); l = "laiton"; b = [tour(arrondi([(0, .003), (.046, .003), (.052, 0), (.052, .008), (.034, .018), (.030, .026), (.036, .034), (.050, .050), (.056, .090), (.064, .116), (.071, .122), (.071, .128), (.062, .127), (.048, .092), (.040, .056), (.022, .036), (0, .032)], [0, .002, .002, .003, .006, .004, .004, .012, .02, .004, .002, .002, .003, .02, .016, .01, 0], 2), l, 40)]
    b += [tour(arrondi([(.0528 + e, zz - .002), (.0560 + e, zz), (.0528 + e, zz + .002)], .001, 2), l, 48) for zz, e in ((.066, .0000), (.073, .0008))]
    for t in (0, PI):
        b.append(tour(arrondi([(.0070, -.004), (.0060, .004), (.0110, .010), (.0110, .016), (.0050, .022), (0, .022)], .003, 3), l, 18, (.0590 * math.cos(t), .0590 * math.sin(t), .100), (0, PI / 2, t)))
    P.append(Piece("mortier", poser(b, M=M), "libre", masse=2.4, son="laiton", note="mortier de laiton : lourd, sonne clair"))
    q = [tour(arrondi([(0, 0), (.0130, .002), (.0165, .010), (.0140, .022), (.0080, .040), (.0072, .100), (.0092, .150), (.0125, .158), (.0125, .166), (.0085, .176), (0, .180)], [0, .003, .004, .006, .02, .03, .01, .002, .002, .004, 0], 3), l, 24)]; P.append(Piece("pilon", poser(q, M=M @ Tr(.012, .004, .0410) @ Ry(.31) @ Rx(-.10)), "libre", masse=.6, son="laiton", contact=("mortier",))); return P


# ------------------------------------------------------------------ crockery
def assiette(r=.118, creuse=True, seg=36, seule=True):
    """Thick white plate with a worn blue rim line. seule: False for the plates buried in a pile, of which only the rim shows."""
    h = .034 if creuse else .021; bas = [(r * .50, .0030), (r * .53, 0), (r * .58, .0010), (r * .74, h * .62), (r, h), (r + .0004, h + .0018), (r - .001, h + .0026)]; ha = [(r * .73, h * .62 + .0040), (r * .52, .0068), (0, .0062)] if seule else [(r * .90, h * .87 + .0032)]
    o = [tour(arrondi(([(0, .0030)] if seule else []) + bas + ha, ([0] if seule else []) + [.001, .001, .008, .012, .001, .0006, .0006] + ([.012, .014, 0] if seule else [0]), 2), "porcelaine", seg)]
    if seule:
        a, b = r - .0065, r - .0045; f = lambda q: (h * .62 + .0040) + (q - r * .73) / (r - .001 - r * .73) * (h + .0026 - h * .62 - .0040) + .00018; k = tour([(a, f(a)), (b, f(b))], "email_bleu", seg); k.data.flip_normals() if sum(p.normal.z for p in k.data.polygons) < 0 else None; o.append(k)
    return o


def gobelet(h=.086, r0=.0275, r1=.0390, seg=40):
    """Tempered-glass tumbler with its cut foot."""
    o = tour(arrondi([(0, .0040), (r0 * .8, .0040), (r0, 0), (r0 + .0030, .004), (r0 + .0060, h * .45), (r1 - .0010, h * .50), (r1, h - .001), (r1 - .0012, h), (r1 - .0026, h - .001), (r1 - .0040, h * .5), (r0 + .0010, .0110), (r0 * .7, .0090), (0, .0090)], [0, .001, .001, .003, .001, .001, .0006, .0004, .0006, .01, .006, .004, 0], 1), "verre_the", seg)
    for v in o.data.vertices:                                                  # ten facets on the lower half, outside only
        x, y, z = v.co; r = math.hypot(x, y); lim = r0 + .0030 + .0030 * z / (h * .45)
        if z < h * .455 and r > lim - .0022:
            a = math.atan2(y, x); s = 2 * PI / 10; k = math.cos(s / 2) / math.cos((a % s) - s / 2); v.co.x, v.co.y = x * k, y * k
    return [o]


def bol(r=.068, h=.066, m="porcelaine", seg=36, n=3):
    return [tour(arrondi([(0, .0040), (.026, .0040), (.028, 0), (.031, .0008), (.032, .006), (r * .86, h * .42), (r, h), (r - .0014, h + .0016), (r - .0030, h), (r * .82, h * .42), (.026, .0105), (0, .0090)], [0, .001, .001, .001, .003, .02, .0008, .0008, .0008, .02, .01, 0], n), m, seg)]


@objet((1.70, .02, 1.20), (3.00, .33, 1.85), (2.05, 1.65, 1.62), (2.35, .20, 1.50), (3.2, 1.7, 2.1), expo=.5, fond=G_BUF)
def vaisselle_buffet():
    """Behind the sliding glass: plates, bowls, tureen, coffee cups, tumblers and tea glasses for a family that no longer comes."""
    P = []; z1, z2 = 1.2344, 1.5354; Y = .300; r = random.Random(8)
    def pose(nom, o, x, y, z, masse, son="porcelaine", note="", rz=0.0, **k):
        P.append(Piece(nom, poser(o, M=BUFF @ Tr(x, y, z) @ Rz(rz)), "libre", masse=masse, son=son, note=note, **k))
    o = []
    for i in range(6):
        o += poser(assiette(.116, True, 32, i == 5), (r.uniform(-.0015, .0015), r.uniform(-.0015, .0015), i * .0092), r.random() * 6)
    pose("pile_assiettes", o, -.455, Y, z1, 2.6, note="six assiettes, en une seule pièce")
    o = []
    for i in range(4):
        o += poser(bol(.070, .062, seg=28, n=2 if i == 3 else 1), (r.uniform(-.001, .001), r.uniform(-.001, .001), i * .0185), r.random() * 6)
    pose("pile_bols", o, -.235, Y + .02, z1, 1.0, note="quatre bols, en une seule pièce")
    b = [tour(arrondi([(0, .006), (.050, .006), (.056, 0), (.060, .001), (.058, .014), (.092, .040), (.104, .078), (.098, .108), (.102, .114), (.101, .116), (.0955, .115), (.0950, .108), (.100, .078), (.088, .043), (.052, .020), (0, .018)], [0, .002, .001, .001, .006, .02, .03, .004, .001, .001, .002, .004, .03, .02, .02, 0], 2), "porcelaine", 36)]
    for s in (-1, 1):
        b.append(tube(spline([(s * .098, 0, .094), (s * .118, 0, .098), (s * .126, 0, .082), (s * .116, 0, .066), (s * .101, 0, .066)], 5), .0050, "porcelaine", 10, flat=1.7))
    zf = lambda z: np.interp(z, (.014, .040, .078, .108), (.058, .092, .104, .098)); b += [tour([(zf(z) + .0010 + .0012, z), (zf(z + .003) + .0010 + .0012, z + .003)], "email_bleu", 36) for z in (.088, .100)]
    pose("soupiere", b, .045, Y, z1, 1.3, note="soupière ; assez grande pour cacher un objet"); c = [tour(arrondi([(.090, -.004), (.0930, -.002), (.0930, .001), (.0985, .002), (.0985, .005), (.070, .026), (.024, .036), (.012, .039), (.009, .045), (.016, .053), (.013, .062), (0, .064)], [0, .001, .001, .001, .002, .02, .006, .003, .003, .004, .004, 0], 2), "porcelaine", 32), tour([(0, .033), (.024, .033), (.070, .0225), (.090, -.004)], "porcelaine", 32)]
    pose("soupiere_couvercle", c, .045, Y, z1 + .1160 - .0018, .5, contact=("soupiere",))
    for i in range(4):
        s = tour(arrondi([(0, .002), (.026, .002), (.028, 0), (.031, .001), (.060, .0105), (.0600, .0125), (.030, .0045), (0, .0045)], [0, .001, .001, .004, .001, .001, .006, 0], 1), "porcelaine", 24); t = bol(.0370, .050) if 0 else [tour(arrondi([(0, .003), (.017, .003), (.019, 0), (.021, .002), (.031, .020), (.0345, .050), (.0335, .0514), (.0322, .050), (.0285, .021), (.016, .008), (0, .007)], [0, .001, .001, .003, .01, .001, .001, .001, .01, .006, 0], 1), "porcelaine", 24), tube(spline([(.0325, 0, .042), (.046, 0, .043), (.050, 0, .031), (.041, 0, .018), (.030, 0, .018)], 3), .0026, "porcelaine", 6, flat=1.5)]
        pose("tasse_%d" % (i + 1), [s] + poser(t, (0, 0, .0046), r.uniform(-1, 1)), .235 + .135 * (i % 2) + .02 * (i // 2), Y - .055 + .125 * (i // 2), z1, .25, note="tasse à café et sa soucoupe")
    for i in range(6):
        pose("gobelet_%d" % (i + 1), gobelet(seg=20), -.535 + .092 * (i % 3), Y - .045 + .092 * (i // 3), z2, .16, "verre")
    for i in range(6):
        v = tour(arrondi([(0, .0012), (.0150, .0012), (.0170, 0), (.0195, .0008), (.0205, .0060), (.0186, .0340), (.0215, .0540), (.0262, .0776), (.0254, .0780), (.0248, .0770), (.0202, .0540), (.0172, .0340), (.0178, .0200), (.0110, .0090), (0, .0085)], [0, .001, .001, .002, .004, .02, .02, .0006, .0003, .0004, .02, .02, .01, .003, 0], 1), "verre_the", 20); pose("verre_buffet_%d" % (i + 1), [v, tour([(.0251 + .0008, .0720), (.0259 + .0008, .0755)], "dorure_usee", 20)], -.195 + .066 * (i % 3), Y - .035 + .070 * (i // 3), z2, .09, "verre", "verre à thé")
    p = assiette(.128, False) + [tour([(.034, .0072), (.040, .0073)], "email_bleu", 32)]; pose("plat_buffet", poser(p, M=Tr(0, 0, .1275) @ Rx(PI / 2 - .20) @ Tr(0, 0, 0)), .270, .392 - .035, z2, .7, note="plat posé debout contre le fond"); return P


def couvert(l, W_, Z_, m="alu_brosse", ep=.0014, n=20, nv=4, creux=lambda t: 0.0):
    """Stamped spoon or spatula lying along X: W_(t) half width, Z_(t) height, creux(t) depth of the bowl."""
    V = []
    for i in range(n + 1):
        t = i / n; w = W_(t)
        for j in range(nv + 1):
            s = 2 * j / nv - 1; V.append((t * l, s * w, Z_(t) - creux(t) * (1 - s * s)))
    o = make("couvert", V, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(n) for j in range(nv)], m, True); k = o.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = ep, 0; apply(o); boxuv(o); return lisser(o, 60)


def cuillere(l=.190):
    W_ = lambda t: float(np.interp(t, (0, .02, .08, .30, .58, .68, .74, .84, .93, .985, 1), (.0030, .0070, .0095, .0060, .0036, .0060, .0145, .0200, .0165, .0060, .0010))); Z_ = lambda t: .0008 + .0104 * max(0, math.sin(PI * min(1, t / .72))) ** 1.6 + .0060 * float(step(np.float32(t), .66, .80)); return [couvert(l, W_, Z_, creux=lambda t: .0065 * math.sin(PI * min(1, max(0, (t - .66) / .34))) ** .7)]


def fourchette(l=.188):
    c = [(0, .0045), (.004, .0080), (.016, .0092), (.055, .0060), (.108, .0036), (.126, .0050), (.138, .0110)]; d = []; y = .0110; g = .0032
    for i in range(4):                                                         # four tines
        a = y - i * (.0220 + g) / 4 * .985; b = a - (.0220 + g) / 4 * .985 + g; d += [(l - .004, a - .0003), (l, (a + b) / 2), (l - .004, b + .0003)] + ([(.150, b), (.1485, b - g / 2), (.150, b - g)] if i < 3 else [])
    k = plaque([(c + d + [(x, -y_) for x, y_ in c[::-1]])[::-1]], .0014, .0003, "alu_brosse")
    for v in k.data.vertices:
        t = v.co.x / l; v.co.z += .0010 + .0115 * max(0, math.sin(PI * min(1, max(0, t / .74)))) ** 1.6 - .0035 * math.sin(PI * max(0, (t - .74) / .26)) + .0050 * max(0, (t - .85) / .15) ** 2
    return [k]


def couteau(l=.205, lame=.110, m="acier_bleui", manche="teck", h=.0190):
    """Kitchen knife lying flat along X, edge towards -Y."""
    a = l - lame; b = plaque([[(a - .004, h * .42), (l * .90, h * .40), (l - .004, h * .12), (l, -h * .08), (l * .93, -h * .38), (a + lame * .45, -h * .56), (a + .004, -h * .56), (a - .004, -h * .20)]], .0015, .0006, m); q = [b]
    for s in (-1, 1):
        q.append(solide(lambda x, y, z: sunion(rbox(x, y, z, (a * .48, .001 * 1 + .06 * (x - a * .5) ** 2 * 6, s * .0040), (a * .50, .0095, .0040), .0036), ellips(x, y, z, (.010, -.003, s * .0040), (.014, .0110, .0050)), .006), (-.006, -.018, min(0, s * .010)), (a + .006, .018, max(0, s * .010)), .0022, manche, 420, "plaquette"))
    for x in (.18, .50, .82):
        q += [tour(arrondi([(.0026, 0), (.0026, .0006), (0, .0010)], .0003, 1), "laiton", 10, (a * x, .001, s * .0080), (0 if s > 0 else PI, 0, 0)) for s in (-1, 1)]
    return poser(q, (0, 0, .0092))


@objet((2.55, 1.00, .73), (3.42, 2.20, .92), (2.35, .78, 1.38), (2.98, 1.62, .78), (2.3, 2.5, 1.9), expo=.4, fond=G_TAB)
def pain_table():
    """Flat semolina loaf, a quarter torn off, on its board with the knife; crumbs. Three days old."""
    M = Tr(TAB[0] + .050, 1.880, ZN) @ Rz(.35); L, l, e = .335, .225, .018; b = solide(lambda x, y, z: scut(rbox(x, y, z, (0, 0, e / 2), (L / 2, l / 2, e / 2), .008), cyl(x, y, z, (-L / 2 + .026, 0, 0), .0085, .05, .003), .002) + .0010 * np.maximum(0, bruit(x * 6, y, z, 40)) * (z > e - .004), (-L / 2, -l / 2, 0), (L / 2, l / 2, e), .0019, "bois_blanc", 4200, "planche")
    P = [Piece("planche_pain", poser([b], M=M), "libre", masse=.9, son="bois")]
    RG, EG = .122, .0215                                                       # aghroum: round, flat, thicker towards the rim, cooked on both sides on a clay plate
    def miche(x, y, z, dehors):
        r = np.hypot(x, y); a = np.arctan2(y, x); R_ = RG * (1 + .012 * np.sin(a * 2 + 1) + .008 * np.sin(a * 5 + .4) + .006 * np.sin(a * 9)); h = EG * (.86 + .14 * np.clip(r / RG, 0, 1) ** 2) + .0011 * bruit(x, y, z * 0, 34) + .0006 * bruit(x, y, z * 0, 90, 1); d = np.sqrt(np.maximum(r - R_ + .0098, 0) ** 2 + np.maximum(np.abs(z - h / 2) - h / 2 + .0098, 0) ** 2) - .0098 + np.minimum(np.maximum(r - R_ + .0098, np.abs(z - h / 2) - h / 2 + .0098), 0)
        for q in range(26):                                                    # pricked before cooking
            an, rr = q * 2.4, .108 * math.sqrt((q + .5) / 26); d = np.maximum(d, .0022 - np.sqrt((x - rr * math.cos(an)) ** 2 + (y - rr * math.sin(an)) ** 2 + (np.minimum(z - EG + .006, 0)) ** 2))
        w = .0034 * bruit(x, y, z, 55, 1) + .0070 * bruit(x, y, z * 0, 20, 2) + .0016 * bruit(x, y, z, 170, 1) + .45 * (z - .010) * np.sin(a * 3)      # torn by hand, not cut: from the middle, two ragged sides
        s1, s2 = y * math.cos(.12) - x * math.sin(.12) + w, x * math.cos(.10) + y * math.sin(.10) + w * .9; q = np.minimum(s1, s2); return np.maximum(d, q if dehors else .0024 - q)
    def croute(o):                                                             # crust above and below, crumb where it is torn
        me = o.data; me.materials.append(material("galette")); lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            c = p.center; r = math.hypot(c.x, c.y); q = min(c.y * math.cos(.12) - c.x * math.sin(.12), c.x * math.cos(.10) + c.y * math.sin(.10)); dech = abs(q) < .013 and abs(p.normal.z) < .80 and r < RG - .004
            if not dech:
                p.material_index = 1
                for l in p.loop_indices:
                    v = me.vertices[me.loops[l].vertex_index].co; k = 1 + .10 * max(0, 1 - v.z / .010) * (r > RG - .012); lay.data[l].uv = (.5 + v.x * k / .27, .5 + (v.y if p.normal.z > -.3 else -v.y) * k / .27)
        return o
    p_ = solide(lambda x, y, z: miche(x, y, z, True), (-.130, -.130, -.001), (.130, .130, .030), .0017, "pain_rassis", 9000, "pain"); boxuv(p_); croute(p_); P.append(Piece("pain", poser([p_], M=M @ Tr(.036, .004, e) @ Rz(2.75)), "libre", masse=.7, son="pain dur", note="aghroum (galette de semoule) entamé, trop dur pour être coupé", contact=("planche_pain",)))
    t = solide(lambda x, y, z: np.maximum(miche(x, y, z, False), .058 - np.hypot(x, y) + .008 * bruit(x, y, z, 30) + .002 * bruit(x, y, z, 150)), (-.012, -.012, -.001), (.130, .130, .030), .0016, "pain_rassis", 3200, "morceau"); boxuv(t); croute(t); P.append(Piece("morceau_pain", poser([t], M=Tr(2.785, 1.665, ZN - .0002) @ Rz(-.6)), "libre", masse=.10, son="pain dur"))
    r = random.Random(3); mi = []
    for i in range(34):
        s = r.uniform(.0008, .0024); x, y = r.gauss(0, .10), r.gauss(0, .07); on = abs(x) < L / 2 - .012 and abs(y) < l / 2 - .012; q = bmesh.new(); bmesh.ops.create_icosphere(q, subdivisions=1, radius=s); m_ = bpy.data.meshes.new("m"); q.to_mesh(m_); q.free(); k = make("miette", [tuple(v.co * r.uniform(.7, 1.2)) for v in m_.vertices], [tuple(p.vertices) for p in m_.polygons], "pain_rassis", True); boxuv(k); mi += poser([k], (x, y, (e if on else 0) + s * .6))
    P.append(Piece("miettes_pain", poser(mi, M=M), son="pain", note="miettes, décor", contact=("pain", "planche_pain", "morceau_pain", "couteau_pain")))
    k = couteau(.262, .150, h=.024); poser(k, M=M @ Tr(-.150, -.085, e) @ Rz(-.12)); P.append(Piece("couteau_pain", k, "libre", masse=.14, son="métal", note="couteau à pain, objet utile", contact=("planche_pain",))); return P


@objet((2.57, 1.04, .73), (3.40, 1.70, 1.06), (2.28, .72, 1.42), (2.94, 1.38, .82), (2.2, 2.3, 1.9), expo=.4, fond=G_TAB)
def couvert_table():
    """One place laid, facing the pushed-back chair: plate, spoon, fork, tumbler, carafe with a little water left."""
    P = []; M = Tr(TAB[0] - .190, 1.420, ZN) @ Rz(-PI / 2); A = lambda n, o, x, y, z, rz, masse, son, note="", **k: P.append(Piece(n, poser(o, M=M @ Tr(x, y, z) @ Rz(rz)), "libre", masse=masse, son=son, note=note, **k))
    A("assiette_table", assiette(.118), 0, 0, 0, .4, .45, "porcelaine", "couvert mis pour une seule personne"); A("cuillere_table", cuillere(), .150, -.085, 0, PI / 2 + .07, .04, "métal"); A("fourchette_table", fourchette(), -.152, -.092, 0, PI / 2 - .05, .04, "métal"); A("gobelet_table", gobelet(), .105, .165, 0, .2, .16, "verre")
    c = [tour(arrondi([(0, .006), (.040, .006), (.045, 0), (.049, .003), (.056, .060), (.054, .110), (.036, .160), (.030, .186), (.036, .214), (.0350, .2155), (.0335, .214), (.0275, .186), (.0335, .159), (.0510, .110), (.0530, .060), (.0450, .012), (0, .010)], [0, .002, .001, .003, .03, .03, .02, .02, .0006, .0006, .0006, .02, .02, .03, .03, .006, 0], 3), "verre_the", 44), tour([(0, .0540), (.0526, .0540)], "verre_vitre", 36)]
    A("carafe", c, -.075, .235, 0, 0, .7, "verre", "un fond d'eau, la dernière avant la coupure"); return P


@objet((1.72, .02, .86), (3.00, .44, 1.23), (2.35, 1.40, 1.25), (2.68, .20, 1.045), (3.2, 1.6, 1.9), haut=True, expo=.4, fond=G_BUF)
def lampe_petrole():
    """Paraffin lamp: green glass font, brass burner, tall chimney. A light that needs no current."""
    M = BUFF @ Tr(-.330, .235, HB_ + .0004); l = "laiton"; b = [tour(arrondi([(0, .006), (.056, .006), (.062, 0), (.064, .004), (.050, .014), (.022, .022), (.018, .034), (.030, .044), (.058, .058), (.066, .082), (.056, .106), (.026, .118), (.021, .121)], [0, .002, .002, .003, .01, .008, .006, .01, .02, .02, .02, .006, 0], 3), "verre_vert", 36), tour([(.0205, .120), (.0540, .1045), (.0635, .082), (.0635, .074), (0, .074)], "verre_vert", 36)]
    b += [tour(arrondi([(.0235, .117), (.0245, .119), (.0245, .131), (.0210, .134), (.0210, .140), (.0260, .146), (.0340, .150), (.0350, .158), (.0330, .160), (.0300, .152), (.0100, .150), (.0100, .166), (.0085, .168), (.0085, .150)], .0014, 2), l, 40), tube([(.020, 0, .140), (.040, 0, .140)], .0016, l, 8), tour(arrondi([(.0085, -.0014), (.0095, 0), (.0085, .0014), (0, .0014)], .0006, 1), l, 18, (.041, 0, .140), (0, PI / 2, 0))]
    for i in range(8):                                                         # spring claws of the gallery
        a = i * PI / 4; b.append(tube([(.0335 * math.cos(a), .0335 * math.sin(a), .158), (.0350 * math.cos(a), .0350 * math.sin(a), .168), (.0318 * math.cos(a), .0318 * math.sin(a), .178), (.0335 * math.cos(a), .0335 * math.sin(a), .184)], .0016, l, 5, flat=2.4))
    b.append(box((.0130, .0022, .014), (0, 0, .172), "meche_brulee", bev=.0008)); P = [Piece("lampe_petrole", poser(b, M=M), "libre", masse=.7, son="verre", note="éclaire sans courant ; flamme à poser 18 cm au-dessus de la base, il faut des allumettes")]
    v = [tour(arrondi([(.0290, .1600), (.0290, .172), (.0360, .196), (.0370, .214), (.0270, .246), (.0230, .300), (.0240, .330), (.0228, .3305), (.0216, .300), (.0256, .246), (.0355, .214), (.0345, .196), (.0276, .172), (.0276, .1600), (.0290, .1600)], [0, .006, .02, .02, .03, .03, .0004, .0004, .03, .03, .02, .02, .006, .0004, 0], 3), "verre_lampe", 40)]; P.append(Piece("lampe_petrole_verre", poser(v, M=M), "libre", masse=.12, son="verre", note="verre de lampe : à soulever pour allumer la mèche", contact=("lampe_petrole",))); return P


HB_ = .880                                                     # worktop of the sideboard


@objet((1.72, .02, .86), (3.00, .44, 1.20), (2.55, 1.10, 1.28), (2.20, .22, .985), (1.8, 1.4, 1.9), expo=.4, fond=G_BUF)
def moulin_cafe():
    """Hand coffee mill: beech box, dovetails, little drawer, iron crank."""
    M = BUFF @ Tr(.150, .210, HB_ + .0004) @ Rz(.30); t, f = "teck", "fer_rouille"; W, H_ = .112, .105; o = [box((W + .022, W + .022, .010), (0, 0, .005), t, bev=.003), box((W + .014, W + .014, .008), (0, 0, H_ + .013), t, bev=.003)]
    o += [planche(W, .009, H_, (0, W / 2 - .0045, .010 + H_ / 2), t)] + [planche(.009, W - .009, H_, (s * (W / 2 - .0045), -.0045, .010 + H_ / 2), t) for s in (-1, 1)] + [planche(W - .018, .009, H_ - .050, (0, -W / 2 + .0045, .060 + (H_ - .050) / 2 - .0005), t)]
    o += [tour(arrondi([(.0160, .0), (.0420, .006), (.0480, .030), (.0500, .032), (.0490, .034), (.0400, .009), (.0140, .003)], [0, .01, .001, .001, .001, .01, 0], 3), "laiton", 36, (0, 0, H_ + .017)), tube([(0, 0, H_ + .010), (0, 0, H_ + .066)], .0050, f, 10), box((.092, .008, .0040), (0, 0, H_ + .046), f, bev=.001)]
    o += poser([lettrage("الأصيلة", .0125, .0003, "laiton", Tr(0, .0030, 0), .76), lettrage("EL ACILA", .0050, .0003, "laiton", Tr(0, -.0125, 0), .20)], M=Tr(0, -W / 2 - .0002, .088) @ AXE_Y); P = [Piece("moulin_cafe", poser(o, M=M), "libre", masse=.9, son="bois", note="le tiroir cache la place d'un petit objet")]
    k = [tube(spline([(0, 0, 0), (.030, 0, .006), (.070, 0, .020), (.098, 0, .022)], 5), .0042, f, 9, flat=1.7), tour(arrondi([(.0090, -.004), (.0090, .004), (0, .006)], .002, 1), f, 14), tube([(.098, 0, .018), (.098, 0, .052)], .0026, f, 8), tour(arrondi([(.0040, .026), (.0090, .030), (.0130, .044), (.0110, .056), (0, .060)], .004, 3), t, 20, (.098, 0, 0))]; C_ = M @ Tr(0, 0, H_ + .068) @ Rz(2.3); P.append(Piece("moulin_cafe_manivelle", poser(k, M=C_), "ouvrant", tuple(C_ @ Vector((0, 0, 0))), (0, 0, 1), 360, masse=.1, son="fer", contact=("moulin_cafe",)))
    d = [planche(W - .020, .009, .046, (0, -W / 2 + .0045, .0345), t), planche(W - .024, W - .024, .003, (0, 0, .0135), t), planche(W - .024, .005, .034, (0, W / 2 - .014, .031), t)] + [planche(.005, W - .026, .034, (s * (W / 2 - .0145), -.001, .031), t) for s in (-1, 1)] + poser(bouton(.0075, .016), M=Tr(0, -W / 2, .0345) @ AXE_Y); P.append(Piece("moulin_cafe_tiroir", poser(d, M=M), "ouvrant", tuple(M @ Vector((0, 0, .034))), tuple(M.to_3x3() @ Vector((0, -1, 0))), .080, False, .1, "bois", contact=("moulin_cafe",), montre=.55)); return P


@objet((2.32, .12, .66), (3.02, .46, .76), (2.60, 1.12, 1.42), (2.66, .52, .72), (3.3, 1.6, 2.2), angle=34, expo=.4, fond=("buffet_cuisine", "buffet_cuisine_tiroir_g"))
def couverts_tiroir():
    """Cutlery in the left drawer of the sideboard."""
    r = random.Random(12); o = []; z = .7032; X = lambda x: BUFF @ Tr(x, .165, 0)
    for i in range(5):
        o += poser(cuillere(), M=BUFF @ Tr(-.560 + r.uniform(-.018, .018), .058 + r.uniform(0, .010), z + .0030 * i) @ Rz(PI / 2 + r.uniform(-.09, .09)))
    for i in range(4):
        o += poser(fourchette(), M=BUFF @ Tr(-.395 + r.uniform(-.018, .018), .060 + r.uniform(0, .010), z + .0030 * i) @ Rz(PI / 2 + r.uniform(-.09, .09)))
    for i in range(2):
        o += poser(couteau(.205, .110), M=BUFF @ Tr(-.210 + .030 * i, .062 + r.uniform(0, .010), z) @ Rz(PI / 2 + r.uniform(-.06, .06)))
    return [Piece("couverts_tiroir", o, "ouvrant", tuple(BUFF @ Vector((-.3225, 0, .764))), (0, 1, 0), .28, False, .9, "métal", "solidaire du tiroir gauche du buffet : même axe, même course", montre=.75, contact=("buffet_cuisine", "buffet_cuisine_tiroir_g"))]


@objet((2.50, 3.00, .84), (KX1, KY1, 1.10), (3.55, 2.05, 1.38), (4.12, 3.32, .94), (2.9, 2.5, 2.0), expo=.4, fond=("paillasse", "robinet_evier") + G_CUI)
def egouttoir():
    """Wire dish rack with four plates and a tumbler upside down, dry for days."""
    M = Tr(4.110, 3.330, ZT + .0006); c = "chrome"; W, D = .400, .270; o = [tube(coude([(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z), (-W / 2, -D / 2 + .001, z)], .025, 4), r, c, 8) for z, r in ((.016, .0032), (.080, .0026))]
    for i in range(17):
        x = -W / 2 + .030 + i * (W - .06) / 16; o.append(tube(coude([(x, -D / 2, .080), (x, -D / 2, .016), (x, D / 2, .016), (x, D / 2, .080)], .010, 2), .0015, c, 5, cap=False))
    for s in (-1, 1):
        for y in (-.07, 0, .07):
            o.append(tube([(s * W / 2, y, .016), (s * W / 2, y, .080)], .0015, c, 5))
        for y in (-D / 2 + .02, D / 2 - .02):
            o.append(tour(arrondi([(0, 0), (.0065, 0), (.0065, .011), (0, .015)], .002, 2), "caoutchouc", 10, (s * (W / 2 - .02), y, 0)))
    P = [Piece("egouttoir", poser(o, M=M), "libre", masse=.5, son="fil d'acier")]
    for i in range(4):
        x = -W / 2 + .052 + i * .0425; P.append(Piece("assiette_egouttoir_%d" % (i + 1), poser(assiette(.112, False, 28), M=M @ Tr(x, .004, .0178 + .1125) @ Ry(PI / 2 - .14)), "libre", masse=.4, son="porcelaine", contact=("egouttoir",)))
    P.append(Piece("gobelet_egouttoir", poser(gobelet(), M=M @ Tr(.108, -.030, .0178 + .086) @ Rx(PI)), "libre", masse=.16, son="verre", contact=("egouttoir",))); return P


@objet((2.50, 3.00, .84), (3.10, KY1, 1.16), (2.25, 2.15, 1.42), (2.79, 3.32, .96), (3.2, 2.4, 2.0), expo=.4, fond=("paillasse", "robinet_evier"))
def bassine():
    """Red plastic basin holding the green coffee pot, washed and never put away; the box of matches beside it."""
    P = []; r, h = .178, .118; M = Tr(2.770, 3.330, ZT + .0004); b = [tour(arrondi([(0, .003), (.110, .003), (.118, 0), (.126, .002), (r - .010, h - .010), (r + .004, h - .004), (r + .008, h - .008), (r + .009, h - .002), (r - .010, h + .002), (r - .014, h - .010), (.121, .008), (.112, .0055), (0, .0055)], [0, .002, .002, .004, .006, .003, .001, .002, .004, .006, .008, .003, 0], 3), "plastique_rouge", 52)]
    P.append(Piece("bassine", poser(b, M=M), "libre", masse=.4, son="plastique"))
    C = M @ Tr(-.020, .010, .0400) @ Rz(.8) @ Tr(-.060, 0, .040) @ Ry(PI / 2 - .20) @ Tr(0, 0, 0); m = "email_vert"; c = [tour(arrondi([(0, .0014), (.050, .0014), (.0600, 0), (.0620, .004), (.0440, .158), (.0440, .176), (.0470, .178), (.0425, .178), (.0425, .158), (.0600, .006), (0, .0034)], [0, .004, .003, .003, .012, .001, .001, .001, .012, .003, 0], 3), m, 40)]
    c.append(solide(lambda x, y, z: np.maximum(np.abs(np.maximum(np.abs(y) - .55 * np.clip(.0750 - x, 0, 1) * np.clip((z - .092) / .080, 0, 1) - .0006, x - .0750) + .0016) - .0011, np.maximum(.0425 - x, np.maximum(z - .1770, .100 + (x - .044) * 1.5 - z))), (.040, -.022, .095), (.080, .022, .180), .0018, m, 700, "bec")); c.append(tube(spline([(-.0440, 0, .158), (-.066, 0, .168), (-.086, 0, .150), (-.092, 0, .110), (-.080, 0, .066), (-.056, 0, .050)], 6), .0045, m, 10, flat=2.1))
    q = poser(c, M=C); z = min(v.co.z for o in q for v in o.data.vertices); poser(q, (0, 0, ZT + .0062 - z)); P.append(Piece("cafetiere", q, "libre", masse=.5, son="tôle émaillée", contact=("bassine",))); return P


@objet((3.84, 3.02, ZT - .01), (4.00, 3.18, ZT + .05), (3.70, 2.80, 1.06), (3.925, 3.095, ZT + .008), (3.5, 3.1, 1.3), expo=.3, fond=("paillasse",) + G_CUI)
def allumettes():
    """Box of safety matches, half open."""
    w, l, h = .0355, .0530, .0145; M = Tr(3.925, 3.095, ZT + .0004) @ Rz(.42); e = .0005; V, UV, G = [], [], []
    def face(a, b, c, d, uv):
        k = len(V); V.extend([a, b, c, d]); UV.extend(uv); G.append((k, k + 1, k + 2, k + 3))
    A = lambda u0, u1, v0, v1: [atlas("allumettes", u0, v0), atlas("allumettes", u1, v0), atlas("allumettes", u1, v1), atlas("allumettes", u0, v1)]; x, y = l / 2, w / 2; vb = 1 - 252 / 384
    face((-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h), A(0, 1, vb, 1)); face((x, -y, 0), (-x, -y, 0), (-x, y, 0), (x, y, 0), A(0, 1, vb, 1)); face((-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h), A(0, 1, .035, .305)); face((x, y, 0), (-x, y, 0), (-x, y, h), (x, y, h), A(0, 1, .035, .305)); o = make("etui", V, G, "boites_fer", False, UV); o["uv"] = 1
    i = loft([[(s * x * .999, a, b) for a, b in ((y - e, e), (-y + e, e), (-y + e, h - e), (y - e, h - e))] for s in (-1, 1)], "carton"); i.data.flip_normals() if sum(p.normal.dot(Vector((0, p.center.y, p.center.z - h / 2))) for p in i.data.polygons) > 0 else None; [setattr(p, "use_smooth", False) for p in i.data.polygons]
    P = [Piece("allumettes", poser([o, i], M=M), "libre", masse=.02, son="carton", note="boîte d'allumettes : pour le gaz, la lampe à pétrole et les bougies")]; ti = [planche(l - .001, w - .003, .0006, (0, 0, .0012), "carton")] + [planche(l - .001, .0006, h - .003, (0, s * (y - .0014), h / 2), "carton") for s in (-1, 1)] + [planche(.0006, w - .003, h - .003, (s * (x - .0008), 0, h / 2), "carton") for s in (-1, 1)]; r = random.Random(4)
    for k in range(17):
        a = r.uniform(-.04, .04); q = [box((.0430, .0019, .0019), (0, 0, 0), "bois_blanc", bev=0), tour(arrondi([(0, -.0028), (.0015, -.0020), (.0017, .0006), (0, .0024)], .0008, 2), "plastique_rouge", 7, (.0222, 0, 0), (0, PI / 2, 0))]; ti += poser(q, (r.uniform(-.002, .001), -.0125 + .0032 * (k % 9) - (k > 8) * -.0014, .0028 + .0021 * (k // 9)), a)
    D_ = M.to_3x3() @ Vector((1, 0, 0)); P.append(Piece("allumettes_tiroir", poser(ti, M=M), "ouvrant", tuple(M @ Vector((0, 0, h / 2))), tuple(D_), .034, False, .01, "carton", "solidaire de la boîte", contact=("allumettes",), montre=.65)); return P


# ------------------------------------------------------------------ floor and walls
@objet((4.02, .76, 0), (KX1, 1.90, .78), (3.10, .80, 1.12), (4.28, 1.30, .30), (3.0, 2.2, 1.9), expo=.5, fond=("etagere_cuisine",))
def provisions():
    """Under the shelf: open sack of semolina with its measure, five-litre tin of oil, crate of onions gone to sprout."""
    P = []; M = Tr(4.300, 1.010, 0); R_ = lambda a, z: (.178 + .020 * math.sin(PI * min(1, z / .40)) - .030 * max(0, z - .36) / .1 * .4) * (1 + .040 * math.sin(3 * a + 1) * (1 - z) + .022 * math.sin(7 * a + 9 * z) + .016 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, z * 5)))) * (.90 + .10 * min(1, z / .05)); H_ = .445; n, m = 64, 24; V, UV = [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            a = 2 * PI * i / n; b = (i % n) * 2 * PI / n; w = .014 * math.sin(3 * b + .6) + .008 * math.sin(5 * b)
            if t < .80:                                                        # side
                z = t / .80 * H_; r = R_(b, z); r *= 1 if j else .97; z += w * (t / .80) ** 3
            else:                                                              # rolled collar
                q = (t - .80) / .20 * 1.55 * PI; c = .024 + .004 * math.sin(4 * b); r = R_(b, H_) + c - c * math.cos(q) - .002; r = R_(b, H_) + (c * math.sin(q) if q < PI else -c * .7 * math.sin(q - PI) * -1 * .2); z = H_ + w + c * (1 - math.cos(q)) * .5
                r = R_(b, H_) + c * math.sin(q) * .9 if q < PI else R_(b, H_) - .010 * math.sin(q - PI); z = H_ + w + c * (1 - math.cos(q)) * .9 - (max(0, q - PI)) * .030
            V.append((r * math.cos(a), r * math.sin(a), max(.0008, z))); UV.append((a * .18 / SIZE["jute"], t * .60 / SIZE["jute"]))
    s = make("sac", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], "jute", True, UV); o = [s]
    from imprimes import POCHOIRS
    o.append(calque(POCHOIRS["semoule"], .330, .206, lambda x, z: (lambda a, z: ((R_(a % (2 * PI), z) + .0014) * math.cos(a), (R_(a % (2 * PI), z) + .0014) * math.sin(a), z))(PI + x / .19, .215 + z), nu=28, nv=14))
    f = lambda x, y: .395 + .030 * np.exp(-((x + .03) ** 2 + y ** 2) / .008) - .050 * np.exp(-((x + .06) ** 2 + (y - .06) ** 2) / .0022) + .003 * np.sin(x * 70 + y * 40); g = nappe("semoule", f, np.linspace(-.20, .20, 44), np.linspace(-.20, .20, 44), "semoule_grain", lambda x, y: math.hypot(x, y) < R_(math.atan2(y, x) % (2 * PI), .40) - .004); o.append(g)
    P.append(Piece("sac_semoule", poser(o, M=M), masse=18, son="sac de grain", note="sac ouvert ; on peut y enfouir un objet"))
    k = [pot_alu(.044, .072, .0016, "zinc_galva", 28, .001)] + poser([tube(spline([(0, 0, .058), (.030, 0, .062), (.036, 0, .036), (.026, 0, .014), (0, 0, .012)], 5), .0028, "zinc_galva", 8, flat=2)], (.0440, 0, 0)); P.append(Piece("mesure_semoule", poser(k, M=M @ Tr(-.060, .062, .395) @ Rz(2.0) @ Ry(1.15) @ Tr(0, 0, -.036)), "libre", masse=.12, son="tôle", note="mesure en zinc à demi enfoncée", contact=("sac_semoule",)))
    w, d, h = .150, .112, .300; M = Tr(4.420, 1.345, 0) @ Rz(-PI / 2 + .16); V, UV, G = [], [], []; C_ = [(x, y) for x, y in rrect(w, d, .010, 3)]; N = len(C_); per = []
    for q in range(N + 1):                                                     # square tin: the front carries one whole label
        x, y = C_[q % N]; per.append((x, y))
    def uvf(x, y, nx, ny):
        return (.25 + x / w * .49) if ny < 0 else (.75 - x / w * .49)
    zs = (0, .004, .008, h - .008, h - .004, h); rr = (.985, 1.0, .990, .990, 1.0, .985)
    for q in range(N):
        a, b = per[q], per[q + 1]; av = abs((a[1] + b[1]) / 2) > d / 2 - .009
        for j in range(5):
            k_ = len(V); V += [(a[0] * rr[j], a[1] * rr[j], zs[j]), (b[0] * rr[j], b[1] * rr[j], zs[j]), (b[0] * rr[j + 1], b[1] * rr[j + 1], zs[j + 1]), (a[0] * rr[j + 1], a[1] * rr[j + 1], zs[j + 1])]; ny = a[1] + b[1]; U = (uvf(a[0], a[1], 0, ny), uvf(b[0], b[1], 0, ny)) if av else (.006, .022); UV += [atlas("huile", U[0], zs[j] / h), atlas("huile", U[1], zs[j] / h), atlas("huile", U[1], zs[j + 1] / h), atlas("huile", U[0], zs[j + 1] / h)]; G.append((k_, k_ + 1, k_ + 2, k_ + 3))
    b = make("bidon", V, G, "boites_fer", True, UV); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(b.data); bm.free(); b["uv"] = 1; o = [lisser(b, 40), fer_blanc(moulure(w * .985, d * .985, .010, [(0, h - .0004), (.003, h - .0004), (.0045, h - .003), (.006, h - .003)], "boites_fer", (False, True), n=3))]
    P.append(Piece("bidon_huile", poser(o + [tour(arrondi([(.0170, h - .003), (.0170, h + .006), (.0150, h + .008), (.0150, h + .012)], .001, 1), "zinc_galva", 20, (.040, .022, 0))] + [tube(coude([(-.045, 0, h - .003), (-.045, 0, h + .026), (.012, 0, h + .026), (.012, 0, h - .003)], .010, 4), .0026, "zinc_galva", 8)], M=M), "libre", masse=3.2, son="fer-blanc plein", note="huile d'olive : sert aussi à dégripper la pompe du puits"))
    P.append(Piece("bidon_huile_bouchon", poser([tour(arrondi([(.0190, h + .001), (.0195, h + .003), (.0195, h + .015), (.0170, h + .0175), (0, h + .0175)], .0015, 2), "bakelite_rouge", 24, (.040, .022, 0))], M=M), "libre", masse=.01, son="plastique", contact=("bidon_huile",)))
    L, l, h = .400, .270, .170; M = Tr(4.360, 1.690, 0) @ Rz(PI / 2 - .10); b = "bois_blanc"; o = [planche(.026, .026, h + .030, (sx * (L / 2 - .021), sy * (l / 2 - .021), (h + .030) / 2), b) for sx in (-1, 1) for sy in (-1, 1)]; r = random.Random(21)
    for i in range(3):
        z = .030 + i * .055; o += [planche(L, .007, .044, (r.uniform(-.002, .002), s * (l / 2 - .0035), z), b, rot=(0, r.uniform(-.008, .008), 0)) for s in (-1, 1)] + [planche(.007, l - .016, .044, (s * (L / 2 - .0045), 0, z), b) for s in (-1, 1)]
    o += [planche(L - .018, .046, .006, (0, -l / 2 + .036 + i * .0495, .010), b) for i in range(5)]
    for s in (-1, 1):
        for i in range(3):
            o += [tour(arrondi([(.0024, 0), (.0020, .0008), (0, .0008)], .0003, 1), "fer_rouille", 8, (sx * (L / 2 - .021), s * (l / 2), .030 + i * .055), (s * -PI / 2, 0, 0)) for sx in (-1, 1)]
    P.append(Piece("cageot", poser(o, M=M), "libre", masse=.8, son="bois léger")); q = []
    def oignon(R0, g):
        w = R.randrange(1000); c = tour(arrondi([(0, -.86 * R0), (.40 * R0, -.80 * R0), (R0, -.05 * R0), (.62 * R0, .72 * R0), (.16 * R0, 1.02 * R0), (.10 * R0, 1.42 * R0), (.05 * R0, 1.55 * R0)], [0, .3 * R0, .6 * R0, .4 * R0, .25 * R0, .1 * R0, 0], 2), "oignon", 14); me = c.data; uv = me.uv_layers[0].data
        for p in me.polygons:                                                  # skins run from root to neck
            aa = [math.atan2(me.vertices[me.loops[k].vertex_index].co.y, me.vertices[me.loops[k].vertex_index].co.x) for k in p.loop_indices]; mm = max(aa)
            for k, a in zip(p.loop_indices, aa):
                uv[k].uv = ((a + (2 * PI if mm - a > PI else 0)) / (2 * PI) * 2 + w * .137, me.vertices[me.loops[k].vertex_index].co.z / (2.4 * R0) + .36)
        c["uv"] = 1; out = [c]
        for i in range(g):                                                     # sprouts
            a = i * 2.4; ht = r.uniform(.05, .10); out.append(tube(spline([(0, 0, 1.45 * R0), (.006 * math.cos(a), .006 * math.sin(a), 1.45 * R0 + ht * .5), (.030 * math.cos(a), .030 * math.sin(a), 1.45 * R0 + ht)], 4), [.0032, .0034, .0034, .0032, .0030, .0026, .0020, .0012, .0004], "pousse_verte", 6, flat=.6))
        return out
    lit = [(-.13, -.07), (-.045, -.075), (.045, -.065), (.13, -.075), (-.13, .015), (-.040, .010), (.050, .020), (.135, .005), (-.10, .085), (-.01, .088), (.085, .092)]
    for i, (x, y) in enumerate(lit):
        R0 = r.uniform(.033, .041); q += poser(oignon(R0, 3 if i in (2, 5, 8) else 0), M=Tr(x, y, .0135 + R0 * .86) @ Rz(r.random() * 6) @ Rx(r.uniform(-.5, .5)))
    for x, y in ((-.085, -.030), (.002, -.028), (.090, -.030), (-.055, .050), (.040, .058)):
        R0 = r.uniform(.032, .037); q += poser(oignon(R0, 2 if x > .05 else 0), M=Tr(x, y, .0135 + .066 + R0 * .5) @ Rz(r.random() * 6) @ Rx(r.uniform(-1.2, 1.2)))
    P.append(Piece("oignons", poser(q, M=M), masse=2, son="légumes", note="germés dans le noir ; solidaires du cageot", contact=("cageot",))); return P


@objet((KX0 - .01, 2.60, 1.40), (KX0 + .03, 3.05, 2.02), (2.05, 2.55, 1.74), (KX0, 2.830, 1.735), (2.0, 2.0, 2.1), haut=True, expo=.4)
def calendrier():
    """Tear-off calendar of the oil mill: November 1989, the evenings crossed off until the 17th, the 21st ringed."""
    M = mur_c(2.830, 1.730); w, h = .270, .400; V, UV = [], []; nx, ny = 10, 16
    for k in (0, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                x, y = (i / nx - .5) * w, (j / ny - .5) * h; t = 1 - j / ny; z = .0030 + .0009 * t + .012 * max(0, t - .72) ** 1.6 * (.4 + 1.6 * (i / nx) ** 2) + .0008 * math.sin(x * 25 + y * 9) * t; V.append((x, y, z - k * .0006)); UV.append((.0 + (i / nx) * .270 / .400, j / ny) if not k else (.72 + .25 * i / nx, j / ny))
    m = nx + 1; f = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(ny) for i in range(nx)]; n = m * (ny + 1); o = make("page", V, f + [tuple(q + n for q in g[::-1]) for g in f], "calendrier_1989", True, UV); o["uv"] = 1; b = [o]
    for i in range(3):                                                         # leaves of the months already torn, and December behind
        b.append(box((w - .002 * i, h - .003, .0004), (0, .0010, .0022 - .0006 * i), "coton" if 0 else "carton", bev=0))
    b += [box((w + .004, .016, .0050), (0, h / 2 - .004, .0030), "alu_brosse", bev=.0008), tube(spline([(-.030, h / 2 + .002, .003), (0, h / 2 + .030, .004), (.030, h / 2 + .002, .003)], 5), .0009, "coton_file", 5), tour(arrondi([(.0040, 0), (.0045, .008), (0, .010)], .001, 2), "fer_rouille", 10, (0, h / 2 + .029, 0))]
    for x, y in ((-.05, .0), (.06, .0)):
        pass
    return [Piece("calendrier", poser(b, M=M), "libre", masse=.15, son="papier", note="novembre 1989 ; jours barrés jusqu'au 17, le 21 entouré : à relier au scénario")]


@objet((KX0, 3.10, 0), (1.56, KY1, 1.42), (2.35, 2.35, 1.15), (1.38, 3.44, .66), (2.4, 3.0, 2.0), haut=True, expo=.5)
def balai():
    """Broom in the corner behind the courtyard door."""
    a, b = Vector((1.400, 3.400, .135)), Vector((1.300, 3.560, 1.380)); d = (b - a).normalized(); o = [tube([a, a.lerp(b, .5) + Vector((.002, 0, 0)), b], [.0125, .0120, .0115], "bois_blanc", 12)]; M = Tr(a) @ Rz(.55); o += poser([solide(lambda x, y, z: sunion(rbox(x, y, z + 1.2 * x * x, (0, 0, -.010), (.135, .024, .016), .009), cyl(x, y, z, (0, 0, .012), .019, .020, .004), .010), (-.140, -.026, -.050), (.140, .026, .036), .0050, "bois_blanc", 900, "monture")], M=M); r = random.Random(2)
    for i in range(24):
        for j in range(4):
            x, y = -.126 + .011 * i, -.0165 + .011 * j; e = 1.10 + .5 * abs(x); z0 = -.026 - 1.2 * x * x; q = Vector((x * (1.10 + .10 * r.random()), y * 1.9 + r.uniform(-.006, .006) + .012, -.1335 + r.uniform(0, .004))); o += poser([tube([(x, y, z0 + .004), tuple(Vector((x, y, z0)).lerp(q, .55) + Vector((0, -.002, 0))), tuple(q)], [.0044, .0056, .0066], "plastique_vert" if 0 else "paille", 5)], M=M)
    return [Piece("balai", o, "libre", masse=.7, son="bois")]


@objet((3.18, 3.18, 0), (3.52, 3.52, .42), (3.05, 2.35, .85), (3.34, 3.34, .16), (2.7, 2.7, 1.3), expo=.7, fond=("paillasse",))
def seau_evier():
    """Zinc bucket under the drain, floorcloth over the rim."""
    M = Tr(3.340, 3.345, 0); z = "zinc_galva"; H_ = .255; b = [tour(arrondi([(0, .010), (.088, .010), (.092, 0), (.095, .002), (.1330, H_ - .004), (.1360, H_), (.1335, H_ + .003), (.1305, H_ - .002), (.0930, .014), (0, .012)], [0, .002, .001, .002, .002, .002, .002, .002, .004, 0], 2), z, 40)] + [tour(arrondi([(.095 + .038 * t - .0004, H_ * t - .003), (.095 + .038 * t + .0026, H_ * t), (.095 + .038 * t + .0004, H_ * t + .003)], .001, 1), z, 40) for t in (.38, .72)]
    for s in (-1, 1):
        b += [box((.004, .034, .030), (s * .1330, 0, H_ - .030), z, bev=.001), tour(arrondi([(.0035, 0), (.0035, .010), (0, .011)], .001, 1), z, 10, (s * .134, 0, H_ - .024), (0, s * PI / 2, 0))]
    P = [Piece("seau_evier", poser(b, M=M @ Rz(.5)), "libre", masse=1.1, son="zinc", note="sous l'évier, derrière le rideau")]
    a = [Vector((.1390 * math.cos(t), 0, .139 * math.sin(t))) for t in np.linspace(0, PI, 21)]; P.append(Piece("seau_evier_anse", poser([tube([(.1390, 0, .003)] + a[1:-1] + [(-.1390, 0, .003)], .0026, z, 8)], M=M @ Rz(.5) @ Tr(0, 0, H_ - .024) @ Rx(-1.36)), "ouvrant", tuple(M @ Vector((0, 0, H_ - .024))), tuple(Rz(.5).to_3x3() @ Vector((1, 0, 0))), 78, masse=.1, son="métal", contact=("seau_evier",)))
    from drapes import tomber, garder, drape                                   # floorcloth thrown over the rim: it falls outside, and inside against the wall of the bucket
    def chute_serpilliere(L=.46, l=.36, R_=.1345, graine=5, v=1):
        nu, nv = 74, 96; u, t = np.linspace(-.5, .5, nu), np.linspace(-.44, .56, nv); U, T_ = np.meshgrid(u, t * L, indexing="ij"); an = U * 1.55 + .16 * T_ / L + .20; k = np.clip(np.abs(T_) / .05, 0, 1); on = .013 * np.sin(U * 21 + 1 + 4 * T_) + .006 * np.sin(U * 43 + 2); r = R_ + np.sign(T_) * (.0065 * np.clip(np.abs(T_) / .006, 0, 1)) + on * k * np.where(T_ > 0, 1, .5) + .006 * np.where(T_ > 0, k, -k)
        X = np.stack([r * np.sin(an), -r * np.cos(an), H_ + .0085 - np.maximum(np.abs(T_) - .004, 0) * 1.0], 2); A_ = np.linspace(0, 2 * PI, 41); C = [((R_ * math.cos(p), R_ * math.sin(p), H_), (R_ * math.cos(q), R_ * math.sin(q), H_), .0035, .0035) for p, q in zip(A_, A_[1:])]; I = np.arange(nu * nv).reshape(nu, nv); j0 = int(np.argmin(np.abs(t))); T0 = I[4:-4:8, j0]
        x = tomber(X, np.stack([U * l, T_], 2), cones=C, fixes=T0, duree=1.6, raide=5e-4, ep=.0025, soi=.0055, sous=18, sol=0.0, graine=graine, bavard="serpillière"); q = np.hypot(x[..., 0], x[..., 1]); lim = .0930 + .0375 * np.clip(x[..., 2] / H_, 0, 1) - .0035; m = (T_ < -.006); k = np.where(m & (q > lim), lim / np.maximum(q, 1e-6), 1); x[..., 0] *= k; x[..., 1] *= k; return x
    x = garder("serpilliere", chute_serpilliere); nu, nv = x.shape[:2]; U, V_ = np.meshgrid(np.linspace(0, .36, nu), np.linspace(0, .46, nv), indexing="ij"); d = np.minimum(np.minimum(U, .36 - U), np.minimum(V_, .46 - V_)) + .004 - .007 * bruit(U, V_, U * 0, 40); k = drape("serpilliere", x, "coton", SIZE["coton"], 3400, .0028, (U, V_), garde=(d > 0)[:-1, :-1])
    P.append(Piece("serpilliere", poser([k], M=M @ Rz(.40)), "libre", masse=.3, son="tissu", note="raide, sèche", contact=("seau_evier", "seau_evier_anse"))); return P


@objet((1.50, 3.46, 0), (2.46, KY1 + .01, 2.24), (2.75, 1.85, 1.45), (1.95, 3.58, 1.16), (2.9, 2.9, 2.3), haut=True, expo=.5)
def rideau_perles():
    """Bead curtain in front of the courtyard door. Whoever goes through makes the same small sound as bracelets."""
    x0, x1, z, y = 1.510, 2.390, 2.150, 3.560; P = [Piece("tringle_perles", [planche(x1 - x0 + .02, .022, .026, ((x0 + x1) / 2, y + .002, z), "teck")] + [box((.010, .030, .040), (x, KY1 - .012, z + .004), "fer_rouille", bev=.001) for x in (x0 + .05, x1 - .05)], masse=.5, son="bois", contact=("rideau_perles",))]; n = 24; o = []; r = random.Random(31); lots = {}
    def perle(m, V, G, U, c, d, R_, L, seg):
        """One bead round the string: barrel along d."""
        a = d.orthogonal().normalized(); b = d.cross(a); k = len(V); T = SIZE[m]
        for t, q in ((-.5, .42), (0, 1), (.5, .42)) if seg > 5 else ((-.5, 1), (.5, 1)):
            for i in range(seg):
                w = 2 * PI * i / seg; V.append(tuple(c + d * (t * L) + (a * math.cos(w) + b * math.sin(w)) * R_ * q)); U.append(((i / seg) * .3 + k * .013 % 1, (t * L) / T + k * .0071))
        for j in range(2 if seg > 5 else 1):
            for i in range(seg):
                G.append((k + j * seg + i, k + j * seg + (i + 1) % seg, k + (j + 1) * seg + (i + 1) % seg, k + (j + 1) * seg + i))
    for s in range(n):
        x = x0 + .015 + (x1 - x0 - .030) * s / (n - 1); u = (s + .5) / n; court = {7: .55, 15: .30}.get(s, 1.0); L_ = 1.985 * court + r.uniform(-.012, .012); p = Vector((x, y, z - .013)); l = 0; k = 0; ec = .035 * math.exp(-((u - .52) / .13) ** 2); ph = r.uniform(0, 6)
        while l < L_ - .02:
            v = l / 1.985; gx = ec * math.sin(PI * min(1, v * 1.1)) * (1 if u > .52 else -1) * 1.4; q = lambda t: Vector((x + ec * math.sin(PI * min(1, t / 1.985 * 1.1)) * (1 if u > .52 else -1) * 1.4 + .0025 * math.sin(t * 5 + ph), y + .0030 * math.sin(t * 3.1 + ph * 2) - .010 * (t / 1.985) * (.5 + .5 * math.sin(ph)), z - .013 - t)); longue = k % 2 == 0; h = .0560 if longue else .0140; c = q(l + h / 2); d = (q(l + h) - q(l)).normalized()
            lz = abs((u * 2) % 1 - .5) * 2 + abs((l / 1.985 * 4) % 1 - .5) * 2; m = "teck" if not longue else "plastique_rouge" if lz < .42 else "plastique_creme" if lz < .70 else "plastique_vert" if lz < 1.0 else "plastique_creme"; V, G, U = lots.setdefault(m, ([], [], [])); perle(m, V, G, U, c, d, .0046 if longue else .0076, h * (.985 if longue else 1), 5 if longue else 6); l += h + .0008; k += 1
    for m, (V, G, U) in lots.items():
        b = make("perles", V, G, m, True, U); b["uv"] = 1
        if sum(p.normal.dot(p.center - Vector((p.center.x, p.center.y, p.center.z))) for p in b.data.polygons[:1]) < 0:
            b.data.flip_normals()
        bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(b.data); bm.free(); o.append(lisser(b, 60))
    P.append(Piece("rideau_perles", o, son="perles", note="22 fils entiers, deux cassés ; à simuler fil par fil (câbles) ou en tissu fixé en haut. Le bruit rappelle les bracelets", masse=1.2)); return P


@objet((2.20, 2.38, 2.05), (2.50, 2.72, KH + .01), (1.75, 1.75, 1.85), (2.35, 2.55, 2.42), (2.2, 1.6, 2.4), haut=True, expo=.5)
def attrape_mouches():
    """Sticky spiral that hung there all summer."""
    x, y = 2.350, 2.550; n = 120; L_ = .560; z1 = 2.700; V, UV = [], []
    for i in range(n + 1):
        t = i / n; a = t * 2 * PI * 5.2; w = .0145; r = .0165 + .003 * math.sin(t * 9); z = z1 - .012 - t * L_
        for s in (-1, 1):
            V.append((r * math.cos(a) + .006 * math.sin(t * 4), r * math.sin(a), z + s * w)); UV.append((s * .5 * w / SIZE["cire_use"], t * 1.2 / SIZE["cire_use"]))
    o = make("ruban", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], "cire_use", True, UV); k = o.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = .0007, 0; apply(o); q = [lisser(o, 70), tour(arrondi([(0, 0), (.0170, 0), (.0170, .026), (0, .026)], .002, 1), "carton", 20, (0, 0, z1 - .012)), tour(arrondi([(0, 0), (.0170, 0), (.0170, .020), (0, .020)], .002, 1), "carton", 20, (0, 0, z1 - L_ - .040)), tube([(0, 0, z1 + .012), (.002, 0, (z1 + KH) / 2), (0, 0, KH - .002)], .0007, "coton_file", 5), tour(arrondi([(.0050, 0), (.0050, -.003), (0, -.004)], .001, 1), "fer_rouille", 10, (0, 0, KH))]; r = random.Random(17)
    for i in range(30):                                                        # flies
        t = r.random(); a = t * 2 * PI * 5.2; R_ = .0165 + .003 * math.sin(t * 9); s = r.choice((-1, 1)); d = Vector((math.cos(a), math.sin(a), 0)); p = d * (R_ + s * .0016) + Vector((.006 * math.sin(t * 4), 0, z1 - .012 - t * L_ + r.uniform(-.010, .010))); m = d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Rz(r.random() * 6); q += poser([lathe([(0, -.0032), (.0013, -.0018), (.0015, .0004), (.0010, .0022), (0, .0032)], "noir_use", 6, (0, 0, 0), (PI / 2, 0, 0)), box((.0028, .0052, .0002), (0, -.0020, .0014), "noir_use", bev=0)], M=Tr(p) @ m)
    return [Piece("attrape_mouches", poser(q, (x, y, 0)), son="papier", note="papier tue-mouches ; peut tourner lentement")]


@objet((3.40, 1.30, 0), (4.20, 2.40, .08), (3.10, 2.50, .95), (3.84, 1.86, 0), (3.3, 1.3, 1.6), expo=.5)
def carreaux_partis():
    """The two floor tiles that came off: one beside the hole, the other half over it. Something small fits underneath."""
    P = []
    for i, (x, y, z, rz, inc, cell) in enumerate(((3.700, 1.585, .0135, .16, (.070, .015), 6), (3.980, 2.020, .0215, -.55, (.0, .0), 9))):
        o = carreau([(0, 0), (1, 0), (1, 1), (0, 1)] if i else [(0, 0), (.80, 0), (1, .24), (1, 1), (0, 1)], cell, i, 0.0, (0, 0), -.10, -.10, .20, "carreau_ciment", .0012, .018); q = poser([o], M=Tr(x, y, 0) @ Rz(rz) @ Rx(inc[1]) @ Ry(inc[0])); zz = min(v.co.z for v in o.data.vertices); poser(q, (0, 0, (-.0180 if i == 0 else .0003) - zz)); P.append(Piece("carreau_parti_%d" % (i + 1), q, "libre", masse=1.4, son="carreau de ciment", note=("à demi reposé sur le trou : cachette", "posé à côté")[i]))
    return P


@objet((2.05, 2.05, 0), (2.95, 2.95, .06), (2.05, 1.72, .80), (2.52, 2.45, .01), (3.1, 2.0, 1.4), expo=.5)
def assiette_cassee():
    """A plate dropped between the table and the sink. The shards crunch underfoot."""
    r = random.Random(44); R_ = .118; pr = [(.0, .0030), (R_ * .53, .0002), (R_ * .60, .0030), (R_ * .74, .0205), (R_, .0335), (R_, .0360), (R_ * .73, .0250), (R_ * .52, .0068), (.0, .0062)]; P = []; o = []
    def eclat(a0, a1, r0, r1, n=4):
        """Sector between two radii, broken edges."""
        q = 7; rs = np.linspace(r0, r1, q); up = lambda x: np.interp(x, (0, R_ * .52, R_ * .73, R_), (.0062, .0068, .0250, .0360)); dn = lambda x: np.interp(x, (0, R_ * .53, R_ * .60, R_ * .74, R_), (.0030, .0002, .0030, .0205, .0335)); V, G = [], []; ja = [r.uniform(-.07, .07) for _ in range(q)]; jb = [r.uniform(-.07, .07) for _ in range(q)]; ji = [r.uniform(-.006, .006) for _ in range(n + 1)]
        for f in (up, dn):
            for i, x in enumerate(rs):
                for k in range(n + 1):
                    t = k / n; a = a0 + ja[i] * (1 - t) + (a1 + jb[i] - a0) * t; x_ = x + (ji[k] if i == 0 and r0 > 0 else 0) + (ji[-1 - k] if i == q - 1 and r1 < R_ else 0); V.append((x_ * math.cos(a), x_ * math.sin(a), float(f(min(R_, x_)))))
        m = n + 1; N = q * m; h = [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(q - 1) for k in range(n)]; G = h + [tuple(N + v for v in f[::-1]) for f in h]; tr = [k for k in range(m)] + [i * m + n for i in range(1, q)] + [(q - 1) * m + k for k in range(n - 1, -1, -1)] + [i * m for i in range(q - 2, 0, -1)]
        G += [(tr[i], tr[(i + 1) % len(tr)], N + tr[(i + 1) % len(tr)], N + tr[i]) for i in range(len(tr))]; b = make("eclat", V, G, "porcelaine", True); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(b.data); bm.free(); boxuv(b); return lisser(b, 35)
    lots = [(0.0, 1.3, .055, R_), (1.3, 2.2, .062, R_), (2.2, 3.6, .050, R_), (3.6, 4.3, .066, R_), (4.3, 5.4, .058, R_), (5.4, 6.28, .060, R_), (0.4, 2.6, .004, .054), (2.7, 4.6, .004, .050), (4.7, 6.5, .004, .056)]
    for i, (a0, a1, r0, r1) in enumerate(lots):
        b = eclat(a0, a1, r0, r1); am = (a0 + a1) / 2; c = Vector((math.cos(am), math.sin(am), 0)) * (r0 + r1) / 2; f = r.random() < .3; b.data.transform(Tr(-c)); L_ = .06 + r.random() ** 1.5 * .30; w = am + r.uniform(-.5, .5); M = Tr(2.520 + c.x * .6 + math.cos(w) * L_, 2.450 + c.y * .6 + math.sin(w) * L_, 0) @ Rz(r.uniform(-.8, .8)); tilt = -.23 if r0 > .04 else 0; ax = Vector((-math.sin(am), math.cos(am), 0)); M = M @ Matrix.Rotation(tilt * -1 + (PI if f else 0), 4, ax); q = poser([b], M=M); zz = min(v.co.z for v in b.data.vertices); poser(q, (0, 0, .0004 - zz)); P.append(Piece("eclat_assiette_%d" % (i + 1), q, "libre", masse=.05, son="porcelaine cassée", note="marcher dessus fait du bruit"))
    return P


@objet((3.90, .08, .42), (KX1, .70, 1.22), (2.75, .88, 1.32), (4.18, .36, .74), (2.9, 1.6, 1.9), haut=True, expo=.6, fond=("refrigerateur", "refrigerateur_porte", "refrigerateur_volet", "refrigerateur_clayette_1", "refrigerateur_clayette_2", "refrigerateur_clayette_3"))
def contenu_frigo():
    """What was left in the refrigerator, three days without current."""
    P = []; M = FRI; z1, z2, z3 = (.4712 + .0028, .6612 + .0028, .8612 + .0028); A = lambda n, o, x, y, z, masse, son, note="", rz=0.0, **k: P.append(Piece(n, poser(o, M=M @ Tr(x, y + .060, z) @ Rz(rz)), "libre", masse=masse, son=son, note=note, **k))
    b = [tour(arrondi([(0, .006), (.032, .006), (.037, 0), (.041, .003), (.0415, .150), (.036, .186), (.0145, .225), (.0135, .262), (.0160, .264), (.0160, .278), (.0125, .279), (.0110, .262), (.0120, .225), (.034, .184), (.0385, .150), (.0380, .012), (0, .014)], [0, .003, .002, .003, .02, .03, .02, .003, .002, .002, .002, .01, .02, .03, .02, .006, 0], 3), "verre_vert", 32), tour(arrondi([(.0095, .268), (.0098, .284), (.0125, .286), (.0110, .296), (0, .296)], .001, 1), "carton", 16), tour([(0, .0900), (.0380, .0900)], "verre_vert", 24)]; h = b
    A("bouteille_eau", h, -.150, .150 + .0, z1 - .0, .9, "verre", "couchée, un fond d'eau") if 0 else None
    q = poser(h, M=Tr(0, .0420, .0420) @ Rz(.10) @ Tr(-.140, 0, 0) @ Ry(PI / 2)); A("bouteille_eau", q, 0, .200, z1, .9, "verre", "couchée sur la grille du bas")
    c = [tour(arrondi([(0, .004), (.036, .004), (.041, 0), (.045, .004), (.045, .088), (.038, .098), (.038, .112), (.0355, .112), (.0355, .098), (.042, .087), (.042, .010), (0, .008)], [0, .002, .002, .006, .01, .003, .001, .001, .003, .01, .006, 0], 3), "verre_vitre", 32), tour(arrondi([(.0390, .101), (.0410, .102), (.0410, .116), (.038, .118), (0, .118)], .0015, 2), "alu_cuisine", 32)]; r = random.Random(9)
    for i in range(26):
        t = i * 2.399; rr = .031 * math.sqrt((i % 9 + .5) / 9); c += poser([lathe([(0, -.0105), (.0055, -.0075), (.0078, 0), (.0055, .0075), (0, .0105)], "olive_noire", 8)], M=Tr(rr * math.cos(t), rr * math.sin(t), .019 + .0155 * (i // 9)) @ Rx(r.uniform(-1.5, 1.5)) @ Rz(r.random() * 6))
    A("bocal_olives", c, -.120, .110, z2, .5, "verre", "olives noires")
    A("bol_frigo", bol(.076, .060, "email_vert"), .080, .190, z2, .4, "tôle émaillée", "restes, couverts d'une assiette"); A("assiette_frigo", assiette(.092, False), .082, .190, z2 + .0618, .3, "porcelaine", contact=("bol_frigo",))
    m = [tour(arrondi([(0, .003), (.050, .003), (.054, 0), (.058, .003), (.070, .050), (.066, .076), (.071, .082), (.069, .083), (.0625, .077), (.066, .050), (.053, .008), (0, .007)], [0, .002, .001, .003, .02, .004, .001, .001, .004, .02, .006, 0], 3), "terre_cuite", 36), tour([(0, .062), (.0645, .062)], "smen", 28)]; A("pot_smen", m, -.100, .170, z3, .9, "terre cuite", "pot de smen (beurre rance salé) : l'odeur couvre celle du joueur, idée à garder ou non")
    y = []
    for i in range(3):                                                         # half a lemon, dried, and two whole ones
        y += poser([solide(lambda x, y_, z: np.maximum(ellips(x, y_, z, (0, 0, 0), (.0330, .0255, .0255)) + .0008 * bruit(x, y_, z, 140), x - .002 if i == 0 else x - 1) , (-.036, -.027, -.027), (.036, .027, .027), .0036, "citron", 420, "citron")], M=Tr((.060, .125, .110)[i], (.110, .150, .080)[i], .0258) @ Rz((-1.4, .6, 2.0)[i]))
    A("citrons", y, 0, 0, z3, .25, "fruit", "desséchés")
    e = []
    for i in range(3):
        e.append(lathe([(.0205 * math.sin(t) * (1 + .10 * math.cos(t) * -1), .0270 * (1 - math.cos(t))) for t in np.linspace(0, PI, 13)], "oeuf", 20, (0, 0, 0)))
    P.append(Piece("oeufs", poser([k for i, k in enumerate(e) for k in poser([k], M=Tr(-.120 + .058 * i, .024 - .012, .7640 + .0208) @ Rz(.4 * i) @ Rx(PI / 2) @ Tr(0, 0, -.027))], M=M), "ouvrant", tuple(FRI @ Vector((W_FRI / 2 - .006, .048, .7))), (0, 0, 1), 92, masse=.15, son="œuf", note="dans la porte : même axe et même course que refrigerateur_porte", montre=.75, contact=("refrigerateur_porte", "refrigerateur"))); return P


W_FRI = .560


@objet((1.30, .44, 0), (1.80, .92, .50), (2.45, 1.45, 1.05), (1.55, .66, .22), (2.0, 1.9, 1.7), expo=.5)
def tabouret():
    """Wooden step stool under the fuse board, seat worn hollow."""
    b = "bois_creme"; H_ = .440; o = [solide(lambda x, y, z: np.maximum(rbox(x, y, z, (0, 0, H_ - .015), (.160, .130, .015), .010), z - H_ + .0050 * np.exp(-(x / .08) ** 2 - (y / .07) ** 2)), (-.162, -.132, H_ - .032), (.162, .132, H_ + .001), .0050, b, 900, "assise")]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p, q = Vector((sx * .110, sy * .085, H_ - .028)), Vector((sx * .150, sy * .120, 0)); k = box((.030, .030, (p - q).length + .004), (0, 0, 0), b, bev=.004); k.data.transform(Tr((p + q) / 2) @ (p - q).to_track_quat("Z", "Y").to_matrix().to_4x4()); [setattr(v.co, "z", max(0.0, v.co.z)) for v in k.data.vertices if v.co.z < .010]; o.append(k)
    for s in (-1, 1):
        o += [planche(.262, .016, .030, (0, s * .1105, .120), b), planche(.016, .205, .030, (s * .1360, 0, .200), b)]
    return [Piece("tabouret", poser(o, (1.560, .660, 0), .35), "libre", masse=2.4, son="bois", note="pour atteindre le tableau de fusibles ou le haut du buffet")]


@objet((KX1 - .12, 2.06, 1.00), (KX1 + .01, 2.40, 1.72), (3.45, 1.75, 1.50), (KX1 - .03, 2.23, 1.36), (3.5, 2.6, 2.0), haut=True, expo=.5, fond=("etagere_cuisine",))
def torchon():
    """Tea towel hung on its nail by the loop sewn at one corner: it falls on the bias, in deep uneven folds, against the wall."""
    from drapes import tomber, garder, drape, laisses
    M = mur_d(2.230, 1.640); W, H_ = .42, .47
    def chute(graine=3, v=2):
        nu, nv = 62, 70; U, T_ = np.meshgrid(np.linspace(0, W, nu), np.linspace(0, H_, nv), indexing="ij"); a = math.radians(41); x = U * math.cos(a) - T_ * math.sin(a); z = -U * math.sin(a) - T_ * math.cos(a); p = np.hypot(U, T_); k = np.clip(p / .10, 0, 1); q = np.arctan2(x, -z); r = np.random.default_rng(graine); x = p * np.sin(q * .52) + .010 * k * np.sin(q * 9 + 4 * p); y = -.030 - k * (.013 + .017 * np.cos(q * 8.6 + .7 + 2.2 * p) + .007 * np.sin(q * 15 + 5 * p)) - .10 * np.abs(q) * k * p
        X = np.stack([x, y, -p * np.cos(q * .52)], 2); T0 = np.array([0, 1, nv, nv + 1]); C = [((-3., 60., -.3), (3., 60., -.3), 60. - .0035, 60. - .0035), ((0, .004, .002), (0, -.034, .004), .0030, .0030)]
        return tomber(X, np.stack([U, T_], 2), cones=C, fixes=T0, duree=2.4, raide=1.6e-4, ep=.0028, soi=.0062, sous=18, laisse=laisses(np.dstack([U, T_, U * 0]), T0, 1.01), graine=graine, bavard="torchon")
    x = garder("torchon", chute); nu, nv = x.shape[:2]; U, V_ = np.meshgrid(np.linspace(0, W, nu), np.linspace(0, H_, nv), indexing="ij"); print("torchon", x.reshape(-1, 3).min(0).round(3), x.reshape(-1, 3).max(0).round(3)); T = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    k = drape("torchon", x, "vichy_rouge", SIZE["vichy_rouge"], 1900, .0018, (U, V_)); c = [tube([(0, .002, 0), (0, .002, .030), (0, .012, .036)], .0024, "fer_rouille", 8), tour(arrondi([(.0055, 0), (.0055, .0015), (0, .002)], .0005, 1), "fer_rouille", 10)]; z0 = -.030
    k.data.transform(T); b = tube(spline([(-.004, -.012, .026), (-.006, .004, .027), (0, .0075, .028), (.006, .004, .029), (.004, -.012, .030)], 4), .0011, "coton", 6)
    return [Piece("torchon", poser([k, b] + c, M=M), "libre", masse=.12, son="tissu", note="à simuler comme un tissu fixé au clou, ou à laisser fixe")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
