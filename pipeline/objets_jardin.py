"""Props of the courtyard, for Unreal: well, pump, washing trough, bread oven, fig tree, washing, hen house, roof fittings. Goes with objets_cour.py.

usage: objets_jardin.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_jardin.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_cour import *
from objets_cuisine import porte_fusible, chaise_formica
from formes import tissu, TRACES
from objets_vaisselle import atlas, fer_blanc, boite_ronde
import objets_cour as oc_

AVANT = set(ATELIER)
lieu("cour")
WOOD.update({"bois_gris", "ecorce_figuier", "ecorce_olivier"})
PX, PY = PUITS


def repeindre(o, mat, f):
    """Second material on the faces where f(centre, normal) is true; the UVs keep the real scale."""
    me = o.data; a = SIZE.get(o["mat"], 1.0); b = SIZE.get(mat, 1.0); me.materials.append(material(mat)); k = len(me.materials) - 1; uv = me.uv_layers.active.data
    for p in me.polygons:
        if f(p.center, p.normal):
            p.material_index = k
            for l in p.loop_indices:
                uv[l].uv = uv[l].uv * (a / b)
    return o


def enroule(rayon, z0, z1, mat, graine, tris, pas=.030, dedans_=False, bosse=.02, c=(0, 0), k=1.0, plus=None):
    """Round wall of rubble: the relief of the stones wrapped on a cylinder. dedans_: seen from the inside."""
    T = SIZE[mat]; tour__ = 2 * PI * rayon; nt = max(1, round(tour__ / T)); ech = nt * T / tour__; n = max(12, int(tour__ / pas)); Z = lignes(z0, z1, pas); V, F_, uv = [], [], []; sg = -1 if dedans_ else 1
    for z in Z:
        s = np.arange(n + 1) / n * tour__ * ech; h = relief(mat, s, np.full(n + 1, z * ech)); h[-1] = h[0]
        for i in range(n + 1):
            a = 2 * PI * (i % n) / n * (-1 if dedans_ else 1); e = bosse * noise.noise(Vector((math.cos(a) * 1.3 + graine, math.sin(a) * 1.3, z * 1.5))); r = rayon + sg * (h[i] * k - .012 + e) + (plus(z) if plus else 0); V.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z))
    m = n + 1; F_ = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(Z) - 1) for i in range(n)]; uv = [[((q % m) / n * nt, Z[q // m] * ech / T) for q in f] for f in F_]
    return affiner(souder(maille("tour", V, F_, [mat], [0] * len(F_), uv), 1e-5), tris)


# ------------------------------------------------------------------ the well
ZM = .56                                                       # top of the kerb
AX = 1.36                                                      # axis of the windlass


@objet((PX - .80, PY - .72, -4.05), (PX + .80, PY + .72, 1.66), (5.05, 6.55, 1.50), (PX, PY, .62), (5.0, 8.9, 2.3), angle=52, expo=.4, fond=("cour_sol", "cour_mur_ouest"))
def puits():
    """Rubble kerb with a cement rim, grooved by a century of ropes; two posts; a shaft that goes down into the dark."""
    o = [enroule(.590, -.24, ZM - .055, "moellons_cour", 3, 5200, .028, c=(PX, PY)), enroule(.450, -3.95, ZM - .06, "moellons_cour", 8, 5600, .060, True, .03, c=(PX, PY), k=1.2)]
    G = [(r_, w, d) for r_, w, d in ((-1.45, .014, .020), (-1.60, .011, .013), (-1.30, .012, .016), (1.62, .013, .015))]
    def rim(x, y, z):
        X, Y = x - PX, y - PY; r = np.sqrt(X * X + Y * Y); a = np.arctan2(Y, X); d = np.sqrt(np.maximum(np.abs(r - .528) - .088, 0) ** 2 + np.maximum(np.abs(z - (ZM - .045)) - .028, 0) ** 2) - .020; d = d + .006 * bruit(x, y, z, 7) + .0014 * bruit(x, y, z, 36)
        for g, w, p in G:                                                      # grooves cut by the rope on the inner lip
            t = ((a - g + PI) % (2 * PI) - PI) * .47; d = scut(d, np.sqrt(t * t + ((z - ZM - .004) * .8 + (r - .44) * .55) ** 2) - w - p * .4, .006)
        e = np.sqrt((X - .40) ** 2 + (Y - .46) ** 2 + (z - ZM - .01) ** 2) - .085 + .012 * bruit(x, y, z, 30); return scut(d, e, .003)      # a bite out of the edge
    o.append(solide(rim, (PX - .66, PY - .66, ZM - .11), (PX + .66, PY + .66, ZM + .02), .0125, "ciment_use", 5200, "margelle"))
    for s in (-1, 1):                                                          # posts bedded in the kerb, forked at the top
        x = PX + s * .555; q = solide(lambda X, Y, Z: scut(rbox(X, Y, Z, (x + .012 * np.sin(Z * 2.3 + s), PY, .92), (.040, .048, .60), .008) + .0024 * bruit(X * 2.2, Y * 2.2, Z * .35, 22) + .0016 * bruit(X * 6, Y * 6, Z * .5, 18), np.sqrt((Y - PY) ** 2 + (np.maximum(AX - Z, 0) * 1.0 - 0 * Z + np.minimum(0, AX - Z) * .0) ** 2) - .0205, .003), (x - .075, PY - .075, .30), (x + .075, PY + .075, 1.54), .0085, "bois_gris", 1500, "poteau"); boxuv(q); o.append(q)
        o.append(tube([(x - .043, PY - .049, AX + .055), (x + .043, PY - .049, AX + .055), (x + .046, PY, AX + .060), (x + .043, PY + .049, AX + .055), (x - .043, PY + .049, AX + .055), (x - .046, PY, AX + .060), (x - .043, PY - .049, AX + .055)], .0024, "fer_rouille", 5))          # wire that keeps the axle in
        o += [solide(lambda X, Y, Z: np.sqrt((X - x) ** 2 + (Y - PY) ** 2 + ((Z - ZM - .004) * 1.9) ** 2) - .092 + .012 * bruit(X, Y, Z, 26), (x - .11, PY - .11, ZM - .06), (x + .11, PY + .11, ZM + .06), .010, "ciment_use", 420, "scellement")]
    o.append(ais((PX - .64, PY, 1.545), (PX + .64, PY, 1.550), .105, .040, 31, "bois_gris", 10, .3))
    for s in (-1, 1):
        for d in (-.02, .022):
            o += poser([tour(arrondi([(.0058, 0), (.0050, .0022), (0, .0028)], .001, 1), "fer_rouille", 8)], M=Tr(PX + s * .555 + d, PY + d * .8, 1.5655))
    eau = make("eau", [(PX + .47 * math.cos(2 * PI * i / 32), PY + .47 * math.sin(2 * PI * i / 32), -3.38) for i in range(32)], [tuple(range(32))], "eau_noire"); boxuv(eau)
    tr = [rondin((PX - .485, PY, AX), (PX + .485, PY, AX), .062, .060, 7, "bois_gris", 10, 14, .15, 1)]          # axle: trunk, iron pins, square end for the crank
    for s in (-1, 1):
        tr += [tour(arrondi([(.0665, -.013), (.0680, -.012), (.0680, .012), (.0665, .013)], .001, 1), "fer_rouille", 24, (PX + s * .455, PY, AX), (0, PI / 2, 0)), tour([(0, 0), (.0150, 0), (.0150, .155), (0, .155)], "fer_rouille", 14, (PX + s * .47, PY, AX), (0, s * PI / 2, 0))]
    tr.append(box((.052, .021, .021), (PX + .648, PY, AX), "fer_rouille", bev=.0015)); r = random.Random(3); T = []; n = 13; rc = .0085
    for i in range(n * 14 + 1):                                                # turns of rope, a second layer started
        a = 2 * PI * i / 14; k = i / 14; x = PX - .115 + k * .0182 + .004 * math.sin(k * 5) + r.uniform(-.0006, .0006); T.append((x, PY + math.cos(a) * (.0625 + rc), AX + math.sin(a) * (.0625 + rc)))
    fin = T[-1]; tr.append(tube(T, rc, "corde_alfa", 6)); xb = fin[0]
    P = [Piece("puits", o, son="pierre", note="margelle, conduit de 4,5 m, poteaux ; passer sous la terre : cour_sol est percé"), Piece("puits_eau", [eau], son="eau", note="3,4 m plus bas ; à remplacer si possible par une matière d'eau"), Piece("treuil_puits", tr, "ouvrant", (PX, PY, AX), (1, 0, 0), 360, masse=11, son="bois", note="tourne sans fin ; un tour remonte le seau de 45 cm ; la manivelle s'emmanche sur le carré à droite", contact=("puits", "corde_puits"))]
    c = [(xb, PY + .0715, AX), (xb, PY + .0722, AX - .10), (xb, PY + .071, .955)]; P.append(Piece("corde_puits", [tube(c, rc, "corde_alfa", 7), tube(spline([(xb, PY + .071, .965), (xb + .014, PY + .082, .950), (xb + .004, PY + .094, .925), (xb - .013, PY + .078, .915), (xb - .004, PY + .058, .935), (xb + .010, PY + .066, .958), (xb + .002, PY + .080, .972)], 5), rc * .95, "corde_alfa", 6)], "libre", (xb, PY + .071, AX), masse=.6, son="corde", note="partie pendante : l'allonger (échelle Z) quand le seau descend, jusqu'à 4,3 m")); return P


XB, YB, ZB = PX - .115 + 13 * .0182 + .004 * math.sin(65), PY + .071, .640            # the bucket hangs here


@objet((XB - .17, YB - .17, ZB - .02), (XB + .17, YB + .17, ZB + .33), (XB + .62, YB - .72, 1.42), (XB, YB, ZB + .13), (4.4, 7.6, 1.9), angle=34, expo=.5, fond=("puits", "treuil_puits", "corde_puits"))
def seau_puits():
    """Bucket cut from a tyre, wire handle, the tin afloat in what is left of the water: inside, the fuse for the kitchen."""
    M = Tr(XB, YB, ZB); H_ = .215; g = "caoutchouc"
    def f(x, y, z):
        r = np.sqrt(x * x + y * y); a = np.arctan2(y, x); R_ = .108 + .105 * np.clip(z / H_, 0, 1) * .36 + .0035 * np.sin(2 * a + 1) * z / H_; h = H_ + .006 * np.sin(2 * a + .4); d = np.maximum(np.abs(r - R_ + .0045) - .0045, z - h); fond = np.maximum(np.abs(z - .012) - .0055, r - R_ + .002); d = sunion(d, fond, .004); d = d - .0018 * np.clip(np.sin(a * 26 + z * 60) * 2, 0, 1) * (z > .03) * (z < .175) * (r > R_ - .003); return np.maximum(d, -z)
    o = [solide(f, (-.165, -.165, 0), (.165, .165, H_ + .01), .0032, g, 5200, "seau")]
    for i in range(16):                                                        # seam sewn with wire
        z = .025 + i * .011; R_ = .108 + .0378 * z / H_ + .0025; a = -.7 + (.045 if i % 2 else -.045); b = -.7 + (-.045 if i % 2 else .045); o.append(tube([(R_ * math.cos(a), R_ * math.sin(a), z), ((R_ + .002) * math.cos(-.7), (R_ + .002) * math.sin(-.7), z + .005), (R_ * math.cos(b), R_ * math.sin(b), z + .011)], .0011, "fer_rouille", 5))
    A = [Vector((math.cos(t) * .147, 0, H_ - .022 + max(0, math.sin(t)) ** .8 * .118)) for t in np.linspace(0, PI, 17)]; e = [tube([(.128, 0, H_ - .045), (.152, 0, H_ - .040)] + A + [(-.152, 0, H_ - .040), (-.128, 0, H_ - .045)], .0030, "fer_rouille", 7)]
    for s in (-1, 1):
        o.append(tour(arrondi([(.004, 0), (.0135, 0), (.0135, .0016), (.004, .0022)], .0005, 1), "fer_rouille", 12, (s * .1465, 0, H_ - .040), (0, s * PI / 2, 0)))
    eau = make("eau", [(.1225 * math.cos(2 * PI * i / 28), .1225 * math.sin(2 * PI * i / 28), .120) for i in range(28)], [tuple(range(28))], "eau_noire"); boxuv(eau); K = Rz(.55)
    P = [Piece("seau_puits", poser(o, M=M @ K), "libre", (XB, YB, ZB), masse=2.2, son="caoutchouc", note="au départ : 3,85 m plus bas, au ras de l'eau ; ici remonté à hauteur de main ; cinq litres d'eau, de quoi amorcer la pompe"), Piece("seau_puits_eau", poser([eau], M=M), "libre", (XB, YB, ZB + .12), masse=5, son="eau", note="disparaît quand on verse le seau dans la pompe"), Piece("seau_puits_anse", poser(e, M=M @ K), "ouvrant", tuple(M @ Vector((0, 0, H_ - .040))), tuple(K.to_3x3() @ Vector((1, 0, 0))), 95, masse=.15, son="métal", note="solidaire du seau", contact=("seau_puits",))]
    c, l = boite_ronde("levure", .0370, .066); B = M @ Tr(-.028, .022, .092) @ Rx(.16) @ Ry(-.10); f_ = porte_fusible(); P += [Piece("boite_fusible", poser(c, M=B), "libre", masse=.06, son="fer-blanc", note="flotte dans le seau ; contient fusible_cuisine", contact=("seau_puits",)), Piece("boite_fusible_couvercle", poser(l, M=B), "libre", masse=.02, son="fer-blanc", note="s'enlève", contact=("boite_fusible",)), Piece("fusible_cuisine", poser(f_, M=B @ Tr(0, 0, .0335) @ Rz(.4) @ Rx(PI / 2) @ Tr(0, 0, -.012)), "libre", masse=.05, son="porcelaine", note="dans la boîte ; va dans l'emplacement vide du tableau de la cuisine", contact=("boite_fusible",))]
    return P


MANIV = Tr(2.115, .230, .6975)                                                 # at the bottom of the right-hand drawer of the sideboard


@objet((1.71, .05, .68), (2.35, .45, .80), (2.62, .80, 1.10), (2.08, .23, .70), (2.5, .1, 1.5), expo=.6)
def manivelle_puits():
    """Crank for the windlass: square socket, forged arm with a swan neck, handle of olive wood polished by hands."""
    f = "fer_rouille"; o = [solide(lambda x, y, z: scut(sunion(cyl(x, y, z, (0, 0, .022), .0225, .022, .003), rbox(x, y, z, (.035, 0, .009), (.045, .0125, .0065), .003), .006), rbox(x, y, z, (0, 0, .022), (.0114, .0114, .06), .001), .0008) + .0004 * bruit(x, y, z, 120), (-.026, -.026, 0), (.082, .026, .046), .0022, f, 1100, "douille"), loft([[(x, y * w, zc + z * h) for y, z in rrect(1, 1, .25, 2)] for x, w, h, zc in ((.070, .025, .013, .009), (.12, .024, .012, .010), (.17, .023, .012, .018), (.215, .023, .012, .023), (.255, .026, .013, .023), (.268, .020, .013, .023))], f, (True, True), 40), tour([(0, 0), (.0070, 0), (.0070, .014), (0, .014)], f, 12, (.252, 0, .029))]
    b = [tour(arrondi([(.0075, .040), (.0150, .040), (.0165, .046), (.0175, .075), (.0160, .110), (.0172, .138), (.0140, .147), (.0075, .148)], [0, .002, .004, .02, .02, .006, .004, 0], 3), "bois_fume", 22, (.252, 0, 0)), tour(arrondi([(.0, .1475), (.0115, .1475), (.0115, .1490), (.0075, .1530), (0, .1530)], .001, 1), f, 12, (.252, 0, 0))]
    b = [q for q in b]; K = MANIV @ Rz(2.9) @ Tr(-.13, 0, .0245) @ Rx(-PI / 2) @ Tr(0, 0, -.022 + .022)
    o.append(tour([(0, .014), (.0068, .014), (.0068, .147), (0, .147)], f, 10, (.252, 0, 0)))
    P = [Piece("manivelle_puits", poser(o + b, M=K), "libre", masse=1.3, son="métal", note="rangée dans le tiroir droit du buffet de la cuisine ; s'emmanche sur le carré du treuil, en (%.3f, %.2f, %.2f), le long de X" % (PX + .648, PY, AX))]
    return P


# ------------------------------------------------------------------ washing trough
@objet((2.93, CY0 - .03, -.16), (4.54, 4.98, 1.10), (4.95, 6.0, 1.45), (3.70, 4.2, .52), (2.7, 5.6, 2.2), angle=40, expo=.4, fond=("cour_sol", "cour_trottoir", "cour_mur_sud"))
def lavoir():
    """Cement washing trough: rinsing basin, ribbed board worn hollow, two walls of blocks under it, brass tap."""
    x0, x1, y0, y1, h = 3.00, 4.46, CY0 + .006, 4.505, .72; xm = 3.72
    def f(x, y, z):
        d = rbox(x, y, z, ((x0 + x1) / 2, (y0 + y1) / 2, h - .15), ((x1 - x0) / 2, (y1 - y0) / 2, .15), .016); a = rbox(x, y, z, ((x0 + xm) / 2 + .015, (y0 + y1) / 2 + .01, h), ((xm - x0) / 2 - .055, (y1 - y0) / 2 - .065, .235), .045)
        t = np.clip((y - y0 - .06) / (y1 - y0 - .12), 0, 1); pl = h - .055 - .150 * (1 - t) - .012 * np.exp(-((x - 4.10) / .16) ** 2); us = 1 - .55 * np.exp(-((x - 4.10) / .15) ** 2 - ((t - .55) / .3) ** 2); pl = pl + .0085 * us * np.sin((y - y0) * 2 * PI / .034) * (np.abs(x - (xm + x1) / 2) < .285) * (t > .22) * (t < .96)
        b = np.maximum(rbox(x, y, z, ((xm + x1) / 2 - .005, (y0 + y1) / 2 + .01, h + .1), ((x1 - xm) / 2 - .050, (y1 - y0) / 2 - .060, .35), .030), (pl - z) * .85); d = scut(scut(d, a, .012), b, .012); d = scut(d, cyl(x, y, z, (3.36, 4.08, h - .24), .019, .08, .001), .003); d = scut(d, cyl(x, y, z, (xm + .02, y0 + .10, h - .135), .016, .08, .001, 0), .003)
        return d + .0022 * bruit(x, y, z, 9) + .0008 * bruit(x, y, z, 45)
    o = [solide(f, (x0, y0, h - .32), (x1, y1, h + .01), .0105, "ciment_use", 9500, "bac")]
    for x, g in ((x0 + .13, 1), (x1 - .13, 2)):                                # two piers of hollow blocks
        for i in range(2):
            z = -.065 + i * .200; o.append(solide(lambda X, Y, Z: scut(rbox(X, Y, Z, (x + .004 * (-1) ** i, y0 + .26, z + .1), (.075, .235 + .01 * i, .0965), .006) + .0020 * bruit(X, Y, Z, 30 + g) + .0010 * bruit(X, Y, Z, 80), rbox(X, Y, Z, (x, y0 + .26 + .5, z + .1), (.040, .30, .060), .008), .003), (x - .09, y0, z - .002), (x + .09, y0 + .52, z + .20), .011, "beton_coffre", 520, "parpaing"))
    o += [tour([(.019, -.004), (.0225, -.004), (.0225, -.090), (.019, -.090)], "plastique_gris_use", 14, (3.36, 4.08, h - .295)), tube(spline([(3.36, 4.08, h - .36), (3.36, 4.08, .22), (3.38, 4.12, .10), (3.42, 4.30, .02), (3.46, 4.66, -.055), (3.47, 4.93, -.115)], 6), .0205, "plastique_gris_use", 12, wob=.02)]
    o += [tour(arrondi([(.0100, .0), (.0215, .0), (.0215, .002), (.0165, .0045), (.0100, .0045)], .001, 1), "chrome", 20, (3.36, 4.08, h - .2325))]
    P = [Piece("lavoir", o, son="ciment", note="bac à rincer et planche à laver ; l'eau s'écoule sur le trottoir")]
    xr = 3.36; zr = .93; l = "laiton"; t = [tour(arrondi([(0, 0), (.0230, 0), (.0230, .003), (.0120, .010), (.0120, .020)], .002, 1), l, 20, (xr, CY0 + .004, zr), (-PI / 2, 0, 0)), tube([(xr, CY0 + .012, zr), (xr, CY0 + .072, zr)], .0092, l, 14), solide(lambda x, y, z: sunion(sunion(ellips(x, y, z, (xr, CY0 + .082, zr), (.0165, .0190, .0165)), capsule(x, y, z, (xr, CY0 + .082, zr), (xr, CY0 + .082, zr + .030), .0110, .0100), .005), sunion(capsule(x, y, z, (xr, CY0 + .092, zr), (xr, CY0 + .125, zr - .006), .0100, .0095), capsule(x, y, z, (xr, CY0 + .125, zr - .006), (xr, CY0 + .132, zr - .034), .0095, .0088), .006), .005), (xr - .022, CY0 + .055, zr - .046), (xr + .022, CY0 + .15, zr + .042), .0018, l, 1200, "corps"), tour(arrondi([(.0072, -.042), (.0108, -.042), (.0108, -.030), (.0085, -.028)], .001, 1), l, 16, (xr, CY0 + .1335, zr))]
    P.append(Piece("robinet_lavoir", t, son="métal", note="laiton ; coule quand la pompe tourne")); k = [tour([(0, 0), (.0045, 0), (.0045, .022), (0, .022)], l, 10, (xr, CY0 + .082, zr + .028)), solide(lambda x, y, z: sunion(cyl(x, y, z, (0, 0, 0), .0085, .006, .002), capsule(x, y, z, (-.027, 0, .003), (.027, 0, .003), .0042, .0052), .004), (-.036, -.012, -.008), (.036, .012, .012), .0015, l, 420, "papillon")]; poser(k[1:], M=Tr(xr, CY0 + .082, zr + .052) @ Rz(.35))
    P.append(Piece("robinet_lavoir_clef", k, "ouvrant", (xr, CY0 + .082, zr + .05), (0, 0, 1), -90, masse=.05, son="métal", note="solidaire du robinet", contact=("robinet_lavoir",)))
    sv = solide(lambda x, y, z: rbox(x, y, z, (0, 0, .017), (.036, .027 - .004 * np.cos(x * 40), .017 - .004 * (x / .036) ** 2), .008) + .0010 * bruit(x, y, z, 60) + .0006 * np.maximum(0, np.sin(x * 400)) * (z > .028), (-.04, -.03, 0), (.04, .03, .036), .0019, "cire_use", 800, "savon"); P.append(Piece("savon_lavoir", poser([sv], M=Tr(4.24, y0 + .032, h + .001) @ Rz(.3)), "libre", masse=.2, son="savon", note="savon de Marseille fendu"))
    br = [solide(lambda x, y, z: rbox(x, y, z, (0, 0, .034), (.070 - .3 * np.abs(y), .026, .009), .006), (-.075, -.03, .022), (.075, .03, .046), .0026, "bois_gris", 420, "dos")]; r = random.Random(4)
    for i in range(12):
        for j in range(5):
            x, y = -.058 + i * .0105, -.018 + j * .009; dx, dy = r.uniform(-.006, .006) + x * .05, r.uniform(-.006, .006) + y * .15; br.append(make("poils", [(x - .0036, y - .003, .026), (x + .0036, y - .003, .026), (x + .0036, y + .003, .026), (x - .0036, y + .003, .026), (x + dx - .0050, y + dy - .0042, 0), (x + dx + .0050, y + dy - .0042, .001), (x + dx + .0050, y + dy + .0042, 0), (x + dx - .0050, y + dy + .0042, .002)], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 7, 6, 5)], "corde_alfa")); boxuv(br[-1])
    P.append(Piece("brosse_lavoir", poser(br, M=Tr(4.07, 4.26, h - .098) @ Rz(1.35) @ Ry(-.0) @ Rx(.0) @ Ry(.27)), "libre", masse=.15, son="bois", note="brosse de chiendent, oubliée sur la planche")); return P


# ------------------------------------------------------------------ bread oven
FX, FY = 6.44, 7.36                                            # centre of the dome


@objet((FX - 1.05, FY - .78, -.24), (CX1 + .02, FY + .78, 1.12), (3.9, 6.55, 1.35), (FX - .12, FY, .42), (4.6, 5.9, 2.4), angle=34, expo=.4, fond=("cour_sol", "cour_mur_est"))
def four_pain():
    """Clay dome on a round base of stones, a flat stone at the mouth, black with soot; the dead ashes of the last batch."""
    ZF = .36; o = [enroule(.640, -.22, ZF - .02, "moellons_cour", 21, 3600, .030, c=(FX, FY))]
    def dome(x, y, z):
        X, Y, Zz = x - FX, y - FY, z - ZF; r = np.sqrt(X * X + Y * Y + (np.maximum(Zz, 0) * 1.12) ** 2 + (np.minimum(Zz, 0) * .2) ** 2); w = .018 * bruit(x, y, z, 3.2) + .007 * bruit(x, y, z, 9) + .0022 * bruit(x, y, z, 30); d = np.maximum(r - .600 + w, -.05 - Zz); banc = np.maximum(np.sqrt(X * X + Y * Y) - .672 + w * .9, np.abs(Zz + .012 + .012 * bruit(x, y, z, 6)) - .040); d = sunion(d, banc, .03); cav = np.maximum(np.sqrt(X * X + Y * Y + (np.maximum(Zz, 0) * 1.20) ** 2) - .490, .030 - Zz)
        m = np.maximum(np.maximum(np.sqrt(Y * Y + (np.maximum(Zz - .17, 0)) ** 2) - .165, X + .10), .030 - Zz); lev = np.sqrt((np.sqrt(Y * Y + np.maximum(Zz - .17, 0) ** 2) - .195) ** 2 + ((X + .545 + .10 * np.maximum(Zz, 0)) * .9) ** 2) - .040; lev = np.maximum(lev, -Zz); d = sunion(d, lev, .035); return scut(scut(d, cav, .02), m, .015)
    q = solide(dome, (FX - .74, FY - .74, ZF - .08), (FX + .74, FY + .74, ZF + .60), .0165, "four_dome", 11000, "dome"); me = q.data; uv = me.uv_layers.new(name="UVMap").data; q["uv"] = 1
    for l in me.loops:                                                         # unrolled from the top, the mouth to the left
        c = me.vertices[l.vertex_index].co - Vector((FX, FY, ZF)); r_ = math.hypot(c.x, c.y); s_ = .60 * math.atan2(r_, max(c.z, 0) * 1.12) + max(0, -c.z) + max(0, r_ - .60); a = math.atan2(c.y, c.x); uv[l.index].uv = (.5 + s_ * math.cos(a) / 2, .5 + s_ * math.sin(a) / 2)
    def noirci(c, n):
        X, Y, Zz = c.x - FX, c.y - FY, c.z - ZF; r = math.sqrt(X * X + Y * Y + (max(Zz, 0) * 1.15) ** 2)
        return r < .535 and Zz < .47
    o.append(repeindre(q, "suie", noirci))
    o.append(solide(lambda x, y, z: rbox(x, y, z, (FX - .70, FY, ZF - .012), (.155, .235 - .05 * np.abs(x - FX + .70), .026), .010) + .008 * bruit(x, y, z, 8) + .0016 * bruit(x, y, z, 50), (FX - .88, FY - .27, ZF - .05), (FX - .53, FY + .27, ZF + .03), .010, "pierre_meule", 700, "seuil"))
    for s in (-1, 1):                                                          # corbels under the shelf
        o.append(solide(lambda x, y, z: rbox(x, y, z, (FX - .66, FY + s * .13, ZF - .115), (.10 + .4 * (z - ZF + .115), .045, .075), .015) + .008 * bruit(x + s, y, z, 12), (FX - .82, FY + s * .13 - .07, ZF - .21), (FX - .50, FY + s * .13 + .07, ZF - .02), .011, "pierre_meule", 320, "corbeau"))
    X, Y = lignes(FX - .60, FX + .47, .035), lignes(FY - .46, FY + .46, .035); g = lambda x, y: ZF + .036 + .050 * np.exp(-(((x - FX - .16) / .24) ** 2 + ((y - FY + .05) / .22) ** 2)) + .010 * bz((x, y), 9, 3) + .005 * bz((x, y), 26, 4) - .020 * np.maximum(0, (FX - .30 - x) / .3)
    o.append(nappe("cendres", g, X, Y, "cendre_fine", lambda x, y: math.hypot(x - FX, y - FY) < .465 or (x < FX - .3 and abs(y - FY) < .14), 1100)); r = random.Random(8)
    for i in range(12):
        x, y, t = FX + .10 + r.gauss(0, .13), FY - .03 + r.gauss(0, .12), r.uniform(.014, .030); o += poser([gravat(t, 960 + i, "charbon_bois", .6, 70)], M=Tr(x, y, float(g(np.array(x), np.array(y))) + t * .2) @ Rz(r.uniform(0, 6)))
    P = [Piece("four_pain", o, son="terre", note="creux : on peut y cacher un objet, au fond de la cendre")]
    c = [(-.185, 0), (.185, 0), (.185, .19)] + [(.185 * math.cos(a), .19 + .16 * math.sin(a)) for a in np.linspace(0, PI, 15)[1:-1]] + [(-.185, .19)]; p = [plaque([c], .0035, .0008, "fer_rouille")]
    p += poser([tube(spline([(-.055, .17, .002), (-.055, .17, .030), (-.030, .17, .042), (.030, .17, .042), (.055, .17, .030), (.055, .17, .002)], 4), .0058, "fer_rouille", 8)]); p += [box((.300, .024, .004), (0, y, .0035), "fer_rouille", bev=.001) for y in (.06, .245)] + [tour(arrondi([(.0055, 0), (.0045, .003), (0, .004)], .001, 1), "fer_rouille", 8, (x, y, .0055)) for x in (-.135, .135) for y in (.06, .245)]
    t = .26; P.append(Piece("porte_four", poser(p, M=Tr(FX - .765, FY - .395, float(sol(FX - .765, FY - .40)) + .004) @ Rz(-PI / 2 + .35) @ Rx(PI / 2 - t)), "libre", masse=2.4, son="métal", note="plaque de tôle qui ferme la bouche ; ici posée contre le four")); return P


# ------------------------------------------------------------------ the fig tree
AR = (4.72, 10.12)                                             # foot of the tree


class Feuillage:
    """Leaves cut out by their alpha, gathered in one mesh: a bent sheet of 2 x 2 for each."""
    def __init__(s, mat="feuilles_figuier"):
        s.V, s.F, s.U, s.mat = [], [], [], mat

    def feuille(s, M, cellule, t, plie=.2, creux=.15, n=2):
        """M: place of the end of the stalk, the leaf runs along +Y, its face up. t: height of the cell in metres."""
        k = len(s.V); cx, cy = cellule % 2, cellule // 2
        for j in range(n + 1):
            for i in range(n + 1):
                x, y = (i / n - .5) * t, j / n * t; s.V.append(tuple(M @ Vector((x, y, -plie * t * (y / t) ** 2 * 1.2 + creux * abs(x) * 1.4)))); s.U.append(((cx + .02 + i / n * .96) / 2, 1 - (cy + 1 - .01 - j / n * .98) / 2))
        s.F += [(k + j * (n + 1) + i, k + j * (n + 1) + i + 1, k + (j + 1) * (n + 1) + i + 1, k + (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]

    def objet(s, nom="feuilles"):
        o = maille(nom, s.V, s.F, [s.mat], [0] * len(s.F), [[s.U[i] for i in f] for f in s.F]); return lisser(o, 80)


@objet((2.4, 8.2, -.45), (7.4, 12.1, 4.55), (4.1, 5.1, 1.55), (4.75, 10.1, 1.75), (2.4, 6.4, 3.4), angle=54, expo=.4, fond=("cour_sol", "cour_mur_nord", "cour_mur_axxam", "cour_mur_est"))
def figuier():
    """Old fig tree in November: a short grey trunk, limbs spread like a candlestick with their tips turned up, bare but for a few leaves."""
    r = random.Random(77); C = []; T = []; F_ = Feuillage(); B = Vector((AR[0], AR[1], float(sol(*AR)) - .10)); o = []
    def pousse(p, d, L, r0, r1, n, monte, tors):
        """A limb: wanders, turns up towards the light."""
        P, Rr = [Vector(p)], [r0]; d = Vector(d).normalized()
        for i in range(n):
            k = (i + 1) / n; d = (d + Vector((r.gauss(0, tors), r.gauss(0, tors), r.gauss(0, tors * .7) + monte * k))).normalized(); q = P[-1] + d * L / n
            if q.y > 10.55 and q.x < 3.9:                                      # keeps clear of the tiles
                d.y -= .35; q = P[-1] + d.normalized() * L / n
            if q.y > 11.9 or q.x > 7.1 or q.x < 2.7 or q.y < 8.5:
                d = (d + Vector((AR[0] - q.x, AR[1] - q.y, .5)) * .5).normalized(); q = P[-1] + d * L / n
            P.append(q); Rr.append(r0 + (r1 - r0) * k ** .8)
        return P, Rr
    tr, rt = pousse(B, (.10, -.12, 1), .80, .150, .118, 5, .0, .06); C.append((tr, rt)); tete = tr[-1]
    M1 = []
    for i, (a, el, L, q) in enumerate(((-2.75, .62, 1.55, .088), (-1.35, .55, 1.45, .080), (.10, .60, 1.65, .090), (1.55, .95, 1.35, .078), (2.75, 1.05, 1.15, .070))):
        d = (math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)); P, Rr = pousse(tete - Vector((0, 0, .06 + .03 * (i % 3))), d, L, q, q * .52, 7, .16, .10); C.append((P, Rr)); M1.append((P, Rr))
    M2 = []
    for P, Rr in M1:                                                           # second forks, still in one piece with the trunk
        for k, sg in ((4, 1), (6, -1), (7, 1), (7, -1)):
            d = (P[k] - P[k - 1]).normalized(); c = Vector((-d.y, d.x, 0)).normalized() * sg; e = (d * .75 + c * r.uniform(.55, .95) + Vector((0, 0, r.uniform(-.05, .35)))).normalized(); L = r.uniform(.62, 1.05); q = Rr[k] * r.uniform(.60, .78); Q, Qr = pousse(P[k] - d * .02, e, L, q, max(.0105, q * .42), 6, .22, .12); M2.append((Q, Qr))
    seg = [(P[i], P[i + 1], Rr[i], Rr[i + 1]) for P, Rr in C for i in range(len(P) - 1)] + [(Q[i], Q[i + 1], Qr[i], Qr[i + 1]) for Q, Qr in M2 for i in range(2)]
    for a in (.4, 1.9, 3.3, 4.6, 5.6):                                         # roots showing at the foot
        e = Vector((math.cos(a), math.sin(a), 0)); seg.append((B + Vector((0, 0, .20)), B + e * r.uniform(.26, .38) + Vector((0, 0, .03)), .085, .030))
    A_ = np.array([[*a, *b, ra, rb] for a, b, ra, rb in seg], np.float32)
    def tronc(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z); s_ = x.shape; X = np.stack([x.ravel(), y.ravel(), z.ravel()], 1).astype(np.float32); d = np.full(len(X), 9.0, np.float32); k = .030
        for g in A_:
            a, b = g[:3], g[3:6]; m = np.linalg.norm(b - a) / 2 + .35; w = np.nonzero((np.abs(X - (a + b) / 2) < m).all(1))[0]
            if len(w) == 0:
                continue
            e = b - a; t = np.clip((X[w] - a) @ e / (e @ e), 0, 1); q = np.linalg.norm(X[w] - a - t[:, None] * e, axis=1) - (g[6] + (g[7] - g[6]) * t); h = np.clip(.5 + .5 * (d[w] - q) / k, 0, 1); d[w] = d[w] * (1 - h) + q * h - k * h * (1 - h)
        d = d.reshape(s_); return d + .0050 * bruit(x, y, z, 7) + .0018 * bruit(x * 1.0, y * 1.0, z * 2.6, 17)
    lo = np.minimum(A_[:, :3], A_[:, 3:6]).min(0) - .12; hi = np.maximum(A_[:, :3], A_[:, 3:6]).max(0) + .12; t_ = solide(tronc, lo, hi, .0165, "ecorce_figuier", 15000, "tronc"); boxuv(t_); o.append(t_); bouts = []
    for Q, Qr in M2:
        o.append(tube(spline(Q[1:], 2), [Qr[1] + (Qr[-1] - Qr[1]) * i / (2 * (len(Q) - 2)) for i in range(2 * (len(Q) - 2) + 1)], "ecorce_figuier", 7, wob=.10)); bouts.append((Q[-1], (Q[-1] - Q[-2]).normalized(), Qr[-1]))
        for k in (2, 3, 4, 5, 6):                                              # twigs, blunt, a bud at the end
            for _ in range(2 if k > 3 else 1):
                d = (Q[k] - Q[k - 1]).normalized(); a = r.uniform(0, 6.28); u = d.cross(Vector((0, 0, 1))).normalized(); w = d.cross(u); e = (d * .65 + (u * math.cos(a) + w * math.sin(a)) * .8 + Vector((0, 0, .45))).normalized(); q = min(Qr[k] * .8, r.uniform(.0062, .0088)); L = r.uniform(.14, .46); G, Gr = pousse(Q[k], e, L, q, q * .72, 4, .22, .10); o.append(tube(G, Gr[:-1] + [q * .85], "ecorce_figuier", 5)); bouts.append((G[-1], (G[-1] - G[-2]).normalized(), q))
    for p, d, q in bouts:                                                      # pointed bud
        o.append(tour([(0, 0), (q * 1.0, 0), (q * .95, q * 1.2), (0, q * 3.6)], "ecorce_figuier", 5)); poser([o[-1]], M=Matrix.Translation(p - d * q * .3) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    r.shuffle(bouts); feu = Feuillage()
    for p, d, q in bouts[:46]:                                                 # the last leaves, hanging by their stalk
        a = r.uniform(0, 6.28); e = Vector((math.cos(a) * .55, math.sin(a) * .55, -r.uniform(.5, 1.1))).normalized(); z = Vector((math.cos(a), math.sin(a), .6)); y = e; x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p - d * r.uniform(0, .05); feu.feuille(M, r.choice((0, 0, 1, 1, 3)), r.uniform(.17, .27), r.uniform(-.1, .35), r.uniform(.05, .35))
    return [Piece("figuier", o, son="bois", note="nu en novembre ; branches au-dessus du mur et du toit"), Piece("figuier_feuilles", [feu.objet()], son="feuillage", note="dernières feuilles ; à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha")]


@objet((CX0, CY0 + .3, -.30), (CX1, CY1 + .06, .12), (4.4, 8.0, .75), (4.5, 9.35, -.12), (3.2, 8.6, 1.5), angle=48, expo=.5, fond=("cour_sol", "cour_mur_nord", "figuier"))
def feuilles_mortes():
    """Fallen leaves, thick under the tree, blown against the walls and into the corners."""
    r = random.Random(91); f = Feuillage()
    for i in range(230):
        k = r.random()
        if k < .62:
            x, y = AR[0] + r.gauss(-.25, .95), AR[1] + r.gauss(-.35, .75)
        elif k < .82:
            x, y = r.uniform(CX0 + .1, CX1 - .1), CY1 - .10 - abs(r.gauss(0, .12))
        else:
            x, y = r.uniform(CX0 + .1, CX1 - .1), r.uniform(CY0 + 1.1, CY1 - .3)
        if not (CX0 + .08 < x < CX1 - .08 and CY0 + 1.08 < y < CY1 - .08) or math.hypot(x - PX, y - PY) < .74 or math.hypot(x - AR[0], y - AR[1]) < .17 or math.hypot(x - FX, y - FY) < .75:
            continue
        t = r.uniform(.13, .25); e = .02; n = Vector((float(sol(x - e, y) - sol(x + e, y)) / (2 * e), float(sol(x, y - e) - sol(x, y + e)) / (2 * e), 1)).normalized(); q = n.to_track_quat("Z", "Y").to_matrix().to_4x4(); dos = r.random() < .4; pl = r.uniform(.05, .28) * (-1 if not dos else 1); M = Tr(x, y, float(sol(x, y)) + .006 + (abs(pl) * t * .10 if pl > 0 else 0) + (.004 + r.random() * .012)) @ q @ Rz(r.uniform(0, 6.28)) @ (Rx(PI) if dos else Matrix.Identity(4)) @ Rx(r.uniform(-.06, .06)) @ Tr(0, -t * .5, 0); f.feuille(M, r.choice((1, 1, 2, 2, 2, 3, 0)), t, pl, r.uniform(-.05, .30) * (-1 if dos else 1))
    return [Piece("feuilles_mortes", [f.objet()], son="feuilles", note="bruit de pas différent dessus ; deux faces, découpe par l'alpha")]


# ------------------------------------------------------------------ prickly pear, behind the east wall
@objet((CX1 - .30, 5.0, -.45), (9.4, 8.9, 3.95), (4.3, 6.2, 1.6), (7.7, 7.0, 2.55), (4.6, 4.6, 3.4), angle=40, expo=.4, fond=("cour_mur_est",))
def figuier_barbarie():
    """Prickly pear grown against the outside of the wall; its pads lean over the broken glass."""
    r = random.Random(63); o = []; P_ = []; prof = [(0, .055), (.10, .15), (.25, .30), (.45, .44), (.62, .50), (.78, .47), (.90, .35), (.97, .18), (1, 0)]
    def raq(M, L, l, e):
        """One pad: egg-shaped outline, thick at the base."""
        V, G = [], []; n = 14; m = len(prof)
        for t, w in prof:
            for i in range(n):
                a = 2 * PI * i / n; ep = e * (1 - .55 * t) * math.sqrt(max(.0, min(1, w * 2.6))) * (1 if t < 1 else 0); x = math.cos(a) * w * l; V.append((x + .02 * L * math.sin(t * 5 + L * 40), math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * ep + .10 * L * (t - .5) ** 2 * math.sin(L * 91), t * L))
        G = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1]]; q = souder(make("raquette", V, G, "raquette", True)); boxuv(q); lisser(q, 70); q.data.transform(M); o.append(q)
    def pousse(M, niv, L):
        if niv > 8 or len(o) > 70:
            return
        h = (M.to_3x3() @ Vector((0, 0, 1))); droit = Vector((h.x * .45, h.y * .45, max(.55, h.z))).normalized()      # each pad grows back towards the light
        M = Matrix.Translation(M.translation) @ (h.rotation_difference(droit).to_matrix() @ M.to_3x3()).to_4x4()
        l, e = L * r.uniform(.62, .74), .020 + .012 * max(0, 3 - niv) + L * .03
        for essai in range(9):                                                 # never through the wall, nor far over it
            q = [M @ Vector((x * l * .5, 0, t * L)) for x, t in ((0, 0), (-1, .5), (1, .5), (0, 1), (-.7, .9), (.7, .9))]
            if all((p.x > CX1 + .24 or p.z > 2.46) and 7.02 < p.x < 9.3 and 5.1 < p.y < 8.8 and p.z < 3.88 for p in q):
                break
            M = M @ Ry(r.uniform(-.35, .35)) @ Rx(r.uniform(-.25, .25)) @ Rz(r.uniform(-.6, .6))
        else:
            return
        raq(M, L, l, e); P_.append((M, L, l)); nb = (1, 1, 2, 1, 2, 2, 2, 1, 0)[niv]
        for j in range(nb):
            a = (r.uniform(-.25, .25) if nb == 1 else (-1 if j == 0 else 1) * r.uniform(.30, .85)); t = .92 - .25 * abs(a); x = math.sin(a) * l * .47; pousse(M @ Tr(x, 0, L * (.96 - .22 * abs(a) ** 1.4)) @ Ry(a * .95) @ Rz(r.uniform(-1.3, 1.3)) @ Rx(r.uniform(-.28, .28)), niv + 1, L * r.uniform(.86, 1.0) if niv else L * .95)
    for y, a, L in ((6.55, .2, .52), (7.35, -.5, .54), (7.85, .9, .48), (6.0, 1.2, .46)):
        k = Tr(7.78 + .1 * math.sin(y * 9), y, -.35) @ Rz(PI / 2 + a) @ Rx(r.uniform(-.10, .06)); pousse(k, 0, L)
    for M, L, l in P_[-26:]:                                                   # fruit left on the rims
        for a in r.sample((-.5, -.25, 0, .25, .5), r.choice((0, 1, 2, 2))):
            q = tour(arrondi([(0, 0), (.011, .002), (.019, .022), (.020, .040), (.015, .055), (.010, .053), (0, .050)], [0, .004, .012, .012, .004, .002, 0], 2), "raquette", 9); boxuv(q); q.data.transform(M @ Tr(math.sin(a) * l * .50, 0, L * (.985 - .30 * a * a)) @ Ry(a * 1.1)); o.append(q)
    return [Piece("figuier_barbarie", o, son="plante", note="dehors, contre le mur de clôture ; dépasse au-dessus des tessons, en contre-jour de la lune")]


# ------------------------------------------------------------------ washing on the line
FA, FB, FS = Vector((CX0 + .035, 5.42, 2.12)), Vector((CX1 - .035, 6.02, 2.12)), .20       # hooks, sag


def fil(s):
    """Point of the line at the fraction s; the prop holds it up in the middle."""
    a = abs(s - .47); d = .47 if s < .47 else .53; t = a / d; return FA.lerp(FB, s) + Vector((0, 0, -FS * math.sin(PI * t) * .55 + .02 * (1 - t)))


def pince(s, ouvre=.12):
    """Wooden peg astride the line."""
    o = []; p = fil(s); d = (FB - FA).normalized(); z = Vector((0, 0, 1)); n = z.cross(d)
    for k in (-1, 1):
        o.append(loft([[(x, y + k * e, h) for x, y in rrect(.0095, w, .0015, 1)] for h, w, e in ((-.034, .0040, .0040), (-.010, .0070, .0050), (.004, .0065, .0052), (.036, .0050, .0095))], "bois_gris", (True, True), 40))
    o.append(tour([(0, -.0060), (.0052, -.0060), (.0052, .0060), (0, .0060)], "fer_rouille", 8, (0, 0, 0), (0, PI / 2, 0))); M = Matrix((d, n, z)).transposed().to_4x4(); M.translation = p + Vector((0, 0, .004)); return poser(o, M=M @ Rx(random.uniform(-.2, .2)))


def etendu(s0, s1, H_, revers, graine, mat, tris, pinces, nu=46, vent=.05, coin=None):
    """A sheet thrown over the line and pegged: falls as cloth does, heavier at the hem."""
    r = random.Random(graine); L = (fil(s1) - fil(s0)).length * 1.035; d = (FB - FA).normalized(); n = d.cross(Vector((0, 0, 1))); nv = int(nu * (H_ + revers) / L); V, U = [], []; T = SIZE[mat]; jr = round(revers / (H_ + revers) * nv)
    for j in range(nv + 1):
        for i in range(nu + 1):
            u = i / nu; h = (j - jr) / nv * (H_ + revers); p = fil(s0 + (s1 - s0) * u); k = -1 if h < 0 else 1; e = (.010 + .012 * min(1, abs(h) / .2)) * k * min(1, abs(h) / .02); w = (.042 * math.sin(u * 17 + graine) + .022 * math.sin(u * 31 + graine * 2)) * min(1, abs(h) / .25); V.append(tuple(p + n * (e + w * k * .8 + vent * (abs(h) / H_) ** 1.5 * math.sin(u * 3 + graine)) - Vector((0, 0, abs(h) - .006)))); U.append((u * L / T + graine * .13, -h / T + graine * .21))
    m = nu + 1; o = make("drap", V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nv) for i in range(nu)], mat, True, U); tenus = [round((s - s0) / (s1 - s0) * nu) for s in pinces]
    c = tube([fil(s0 - .02 + (s1 - s0 + .04) * k / 24) for k in range(25)], .0050, "noir", 8)
    o = tissu(o, [c], lambda k: abs(k // m - jr) <= 1 and any(abs(k % m - t) <= 1 for t in tenus), 30, masse=.45, pli=.5, amorti=2.2, tris=tris, ep=.0022, auto=True, raide=24); bpy.data.objects.remove(c); return o


@objet((CX0 - .04, 5.0, -.25), (CX1 + .04, 6.5, 2.40), (2.35, 9.2, 1.35), (4.2, 5.8, 1.20), (4.7, 8.4, 2.6), angle=60, expo=.4, fond=("cour_sol", "cour_mur_sud", "cour_mur_est", "cour_mur_ouest", "cour_trottoir"))
def linge():
    """The washing nobody took in after the funeral: two sheets, and between them a dress that hangs like somebody."""
    r = random.Random(17); w = [tube([fil(k / 40) for k in range(41)], .0016, "fer_rouille", 5)]
    for p, sx in ((FA, -1), (FB, 1)):                                          # eye bolts in the walls
        w += [tube([(p.x + sx * .06, p.y, p.z), (p.x + sx * .012, p.y, p.z)] + [(p.x + .011 * math.cos(a) * sx, p.y, p.z + .011 * math.sin(a)) for a in np.linspace(0, 5.6, 12)], .0032, "fer_rouille", 6)]
    pr = fil(.47); pied = Vector((pr.x + .22, pr.y + .42, float(sol(pr.x + .22, pr.y + .42)) - .03)); h = pr - pied; g = [rondin(pied, pr - h.normalized() * .06, .021, .015, 5, "bois_gris", 12, 7, .9, 3)] + [tube(spline([pr - h.normalized() * .085, pr - h.normalized() * .02 + Vector((sx * .022, 0, 0)), pr + Vector((sx * .034, 0, .045))], 3), [.012, .011, .010, .009, .008, .007, .006], "bois_gris", 6) for sx in (-1, 1)]
    P = [Piece("fil_linge", w, son="métal", note="fil de fer tendu entre deux murs"), Piece("perche_linge", g, "libre", masse=1.4, son="bois", note="perche fourchue qui soutient le fil")]
    p1, p2, p3 = (.305, .375, .445), (.655, .735, .815), (.527, .598); q = []
    P.append(Piece("drap_linge_1", [etendu(.290, .458, 1.62, .13, 3, "drap_lave", 6200, p1)], "libre", masse=.9, son="tissu", note="à simuler (tissu, vent faible) ; tenu par trois pinces")); P.append(Piece("drap_linge_2", [etendu(.640, .830, 1.48, .30, 8, "drap_lave", 6200, p2)], "libre", masse=.9, son="tissu", note="à simuler (tissu, vent faible)"))
    for s in p1 + p2 + p3 + (.12, .165, .905):
        q += pince(s)
    P.append(Piece("pinces_linge", q, son="bois", note="pinces en bois"))
    c = (fil(p3[0]) + fil(p3[1])) / 2; d = (FB - FA).normalized(); n = d.cross(Vector((0, 0, 1))); T = SIZE["robe_fleurie"]; ha = (fil(p3[1]) - fil(p3[0])).length / 2      # the dress: a flattened tube held at the shoulders, then let fall
    rows = [(0, .198, .010), (.030, .200, .018), (.07, .198, .028), (.13, .194, .040), (.20, .190, .046), (.28, .188, .050), (.36, .186, .052), (.44, .188, .056), (.50, .196, .066)] + [(.50 + k * .082, .200 + .017 * k, .070 + .006 * k) for k in range(1, 12)]; nt = 72; V, U = [], []
    for j, (h, a, b) in enumerate(rows):
        k = min(1, max(0, (h - .40) / .5))
        for i in range(nt):
            t = 2 * PI * i / nt; f = 1 + k * (.30 * math.sin(t * 11 + 1) + .16 * math.sin(t * 19 + h * 2)); x = math.copysign(abs(math.cos(t)) ** (.55 if h < .3 else .85), math.cos(t)) * a * (1 + .03 * k * math.sin(t * 11)); y = math.sin(t) * b * f; cr = max(0, 1 - (x / .088) ** 2) ** .5; dz = -(.080 if math.sin(t) > 0 else .040) * cr * max(0, 1 - h / .13); V.append(tuple(c + d * x + n * y + Vector((0, 0, -h + dz + .012)))); U.append((i / nt * 1.5 / T, -h / T))
    F_ = [(j * nt + i, (j + 1) * nt + i, (j + 1) * nt + (i + 1) % nt, j * nt + (i + 1) % nt) for j in range(len(rows) - 1) for i in range(nt)]; ro = maille("robe", V, F_, ["robe_fleurie"], [0] * len(F_), [[(U[q][0] + (1.5 / T if q % nt == 0 and i == nt - 1 else 0), U[q][1]) for q in f] for f, i in ((f, k % nt) for k, f in enumerate(F_))])
    if sum((p.center - (c - Vector((0, 0, .6)))).dot(p.normal) for p in ro.data.polygons) < 0:
        ro.data.flip_normals()
    tenu = {k for k, v in enumerate(V) if k < 2 * nt and abs(abs((Vector(v) - c).dot(d)) - ha) < .016}; bas = [(len(rows) - 2) * nt + i for i in range(nt)] ; haut_ = [(len(rows) - 4) * nt + i for i in range(nt)]
    corps = loft([[tuple(c + d * math.cos(t) * a * .90 + n * math.sin(t) * b * .55 - Vector((0, 0, h - .012))) for t in np.linspace(0, 2 * PI, 25)[:-1]] for h, a, b in rows[4:-1]], "noir", (True, True))      # nobody inside; only what keeps the skirt from closing up
    ro = tissu(ro, [corps], lambda k: k in tenu, 34, masse=.30, pli=.35, amorti=2.5, tris=5200, ep=.0020, auto=True, raide=22, suivre=(bas, haut_)); bpy.data.objects.remove(corps); galons = [list(q) for q in TRACES]; D = [ro]; ax = c - Vector((0, 0, 1.2))
    for q in galons:                                                           # two rows of red braid above the hem
        L_ = [Vector(p) for p in q]; m_ = sum(L_, Vector()) / len(L_); L_ = [p + Vector(((p - m_).x, (p - m_).y, 0)).normalized() * .0020 for p in L_]; D.append(tube([tuple(p) for p in L_ + [L_[0]]], .0040, "laine_rouge", 5))
    for sx in (-1, 1):                                                         # sleeves, falling straight down against the skirt
        S = []
        for h, x, a, b in ((.022, .176, .020, .012), (.050, .204, .036, .017), (.10, .222, .044, .019), (.18, .230, .050, .021), (.28, .236, .058, .024), (.38, .240, .066, .028), (.47, .243, .070, .031)):
            e = c + d * sx * x + n * (.006 + .03 * h) - Vector((0, 0, h - .012)); S.append([tuple(e + d * (math.cos(t) * a * (1 + .10 * math.sin(t * 4 + 1) * min(1, h * 3))) + n * (math.sin(t) * b * (1 + .45 * math.sin(t * 6 + sx) * min(1, h * 3))) + Vector((0, 0, -sx * math.cos(t) * a * .75 * max(0, 1 - h / .22)))) for t in np.linspace(0, 2 * PI, 25)[:-1]])
        q_ = loft(S, "robe_fleurie", deg=70); mo = q_.modifiers.new("s", "SOLIDIFY"); mo.thickness, mo.offset = .0020, -1; apply(q_); D.append(q_); b_ = [tuple(Vector(v) + Vector((0, 0, .004))) for v in S[-1]]; D.append(tube(b_ + [b_[0]], .0042, "laine_rouge", 5))
    P.append(Piece("robe_linge", D, "libre", masse=.5, son="tissu", note="robe de Nna Tassadit, tenue aux épaules par deux pinces ; à simuler avec un vent faible ; de loin, on croit voir quelqu'un")); return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
