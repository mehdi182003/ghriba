"""Props of the courtyard, for Unreal: well, pump, washing trough, bread oven, fig tree, washing, hen house, roof fittings. Goes with objets_cour.py.

usage: objets_jardin.py [name ...] [--image] [--res=1000x750] [--spp=24]       build
       objets_jardin.py name --cam=x,y,z --cible=x,y,z --angle=20 [--ferme]    close look at the delivered files
"""
from objets_cour import *
from objets_cuisine import porte_fusible, chaise_formica, corps_gaz
from formes import tissu, TRACES
from objets_vaisselle import atlas, fer_blanc, boite_ronde
from drapes import tomber, garder, drape, longueurs, laisses
import objets_cour as oc_

AVANT = set(ATELIER)
lieu("cour")
WOOD.update({"bois_gris", "ecorce_vieux_figuier", "ecorce_olivier"})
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
    o = [enroule(.590, -.24, ZM - .055, "moellons_cour", 3, 5200, .028, c=(PX, PY)), enroule(.450, -3.95, ZM - .06, "moellons_cour", 8, 4200, .060, True, .03, c=(PX, PY), k=1.2)]
    G = [(r_, w, d) for r_, w, d in ((-1.45, .014, .020), (-1.60, .011, .013), (-1.30, .012, .016), (1.62, .013, .015))]
    def rim(x, y, z):
        X, Y = x - PX, y - PY; r = np.sqrt(X * X + Y * Y); a = np.arctan2(Y, X); d = np.sqrt(np.maximum(np.abs(r - .528) - .088, 0) ** 2 + np.maximum(np.abs(z - (ZM - .045)) - .028, 0) ** 2) - .020; d = d + .006 * bruit(x, y, z, 7) + .0014 * bruit(x, y, z, 36)
        for g, w, p in G:                                                      # grooves cut by the rope on the inner lip
            t = ((a - g + PI) % (2 * PI) - PI) * .47; d = scut(d, np.sqrt(t * t + ((z - ZM - .004) * .8 + (r - .44) * .55) ** 2) - w - p * .4, .006)
        e = np.sqrt((X - .40) ** 2 + (Y - .46) ** 2 + (z - ZM - .01) ** 2) - .085 + .012 * bruit(x, y, z, 30); return scut(d, e, .003)      # a bite out of the edge
    o.append(solide(rim, (PX - .66, PY - .66, ZM - .11), (PX + .66, PY + .66, ZM + .02), .0125, "ciment_use", 3800, "margelle"))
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
    o = [solide(f, (-.165, -.165, 0), (.165, .165, H_ + .01), .0032, g, 3400, "seau")]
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
    o = [solide(f, (x0, y0, h - .32), (x1, y1, h + .01), .0105, "ciment_use", 6500, "bac")]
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
            x, y = -.058 + i * .0105, -.018 + j * .009; dx, dy = r.uniform(-.005, .005) + x * .06, r.uniform(-.005, .005) + y * .18; V, F_ = [], []
            for q in range(11):                                                # a tuft of couch grass, splayed by use
                a, k = q * 2.4, .0034 * math.sqrt((q + .5) / 11); cx_, cy_ = math.cos(a) * k, math.sin(a) * k; b = len(V); V += [(x + cx_ + .0010 * math.cos(a + w), y + cy_ + .0010 * math.sin(a + w), .0265) for w in (0, 2.09, 4.19)] + [(x + dx + cx_ * 1.9 + r.uniform(-.0022, .0022), y + dy + cy_ * 1.9 + r.uniform(-.0022, .0022), r.uniform(0, .0035))]; F_ += [(b, b + 3, b + 1), (b + 1, b + 3, b + 2), (b + 2, b + 3, b)]
            br.append(make("poils", V, F_, "corde_alfa")); boxuv(br[-1])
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
    q = solide(dome, (FX - .74, FY - .74, ZF - .08), (FX + .74, FY + .74, ZF + .60), .0165, "four_dome", 7600, "dome"); me = q.data; uv = me.uv_layers.new(name="UVMap").data; q["uv"] = 1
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
    def __init__(s, mat="feuilles_figue"):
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


def _interdit_figuier(p, m=0.0):
    """Where no wood may go: over the heads in the yard, in the walls, in the roofs, in the water tank."""
    x, y, z = p; m = m + .06
    if math.hypot(x - AR[0], y - AR[1]) < .95 and z < 2.4 and y < 10.95:
        return False
    if x < 1.45 or y < 4.05:
        return z < 3.32 + m or (.20 < x < 1.25 and 8.45 < y < 9.5 and z < 4.45 + m)
    if y > 10.65 and x < 3.98:
        return z < 2.72 + max(0, y - 10.8) * 1.04 + m
    if y > 10.92:
        return z < 2.62 + m
    if x > 7.02:
        return z < 2.92 + m
    return z < 2.24 + m


def arbre_figuier():
    """The big fig tree: a short trunk wide as a barrel, five limbs that snake out over the well, the yard, the lane and the roofs, hundreds of branches ending in blunt twigs. Returns the grown tree."""
    from arbres import Arbre
    A = Arbre(1977); r = random.Random(1977); x0, y0 = AR; z0 = float(sol(*AR))
    T_ = A.membre([(x0, y0, z0 - .35), (x0 + .02, y0 - .01, z0 + .20), (x0 - .04, y0 - .06, z0 + .75), (x0 - .02, y0 - .14, z0 + 1.28)], .335, .270, pas=.10, tors=.010); M = {}
    def m(nom, parent, pts, r0, r1, **k):
        q = A.membre([tuple(A.P[parent])] + pts, r0, r1, parent, **k); M[nom] = q; return q
    n = len(T_)
    m("puits", T_[-3], [(4.22, 9.62, 1.62), (3.62, 9.12, 2.12), (3.02, 8.62, 2.34), (2.52, 7.86, 2.50), (2.26, 6.98, 2.92), (1.92, 6.30, 3.60)], .185, .050)
    m("cour", T_[-1], [(4.84, 9.46, 1.72), (4.92, 8.72, 2.26), (4.70, 7.90, 2.44), (4.86, 7.02, 2.58), (5.16, 6.22, 3.02), (5.02, 5.52, 3.72)], .195, .048)
    m("portail", T_[-2], [(5.24, 9.76, 1.56), (5.86, 9.34, 2.16), (6.48, 9.06, 2.58), (7.24, 8.62, 2.92), (7.96, 8.46, 3.20), (8.62, 7.96, 3.86)], .170, .048)
    m("mur", T_[-4], [(4.92, 10.44, 1.66), (5.12, 10.80, 2.42), (5.46, 11.32, 3.10), (5.60, 11.96, 3.72), (6.10, 12.42, 4.52)], .140, .042)
    m("toit", T_[-1], [(4.36, 10.02, 1.86), (3.84, 10.10, 2.62), (3.26, 10.02, 3.24), (2.50, 10.16, 3.66), (1.84, 9.72, 4.30), (1.52, 9.30, 5.00)], .165, .044)
    m("tete", T_[-1], [(4.74, 9.86, 1.96), (4.92, 9.54, 2.86), (4.66, 9.20, 3.70), (4.82, 8.96, 4.66), (4.58, 8.80, 5.60)], .175, .042)
    m("tige", T_[2], [(4.98, 9.86, .42), (5.22, 9.58, .92), (5.30, 9.40, 1.62), (5.62, 9.52, 2.44), (5.72, 9.86, 3.24), (6.08, 10.06, 4.10)], .150, .038)      # second stem, as old as the first
    for i in range(8):                                                         # suckers at the foot
        a = r.choice((2.5, 3.3, 5.0, 5.9)) + r.gauss(0, .22); q = r.uniform(.47, .62); h = r.uniform(.4, 1.5); w = r.uniform(-.9, .9); u = Vector((math.cos(a), math.sin(a), 0)); b = Vector((x0, y0, z0)); m("rejet%d" % i, T_[2], [tuple(b + u * q + Vector((0, 0, .02))), tuple(b + u * (q + .10 + .05 * h) + Vector((0, 0, h * .45))), tuple(b + u * (q + .12 + .10 * h) + Vector((-u.y, u.x, 0)) * w * .25 + Vector((0, 0, h)))], .0125 + .003 * h, .0068, pas=.14)
    s = M["puits"]; m("puits2", s[len(s) // 2], [(2.98, 7.82, 2.86), (3.22, 7.12, 3.44), (3.00, 6.42, 4.20)], .092, .036); s = M["cour"]; m("cour2", s[len(s) // 2 - 1], [(5.32, 7.92, 2.74), (5.98, 7.36, 3.06), (6.42, 6.62, 3.66), (6.98, 6.20, 4.40)], .098, .036); s = M["portail"]; m("portail2", s[len(s) // 2 - 2], [(6.32, 9.70, 2.84), (6.86, 10.28, 3.36), (7.48, 10.76, 4.12)], .088, .034); s = M["tete"]; m("tete2", s[len(s) // 3 + 1], [(5.40, 9.56, 3.52), (5.96, 9.20, 4.30), (6.24, 8.90, 5.16)], .092, .034); m("tete3", s[len(s) // 2], [(4.10, 8.80, 4.10), (3.62, 8.34, 4.72), (3.40, 7.98, 5.40)], .086, .034); s = M["toit"]; m("toit2", s[len(s) // 2], [(3.20, 10.62, 3.86), (3.00, 11.22, 4.52), (3.22, 11.72, 5.24)], .078, .032)
    pts = []; g = A.g; C_, R_ = np.array((4.70, 8.95, 3.55)), np.array((4.15, 4.35, 3.10))
    while len(pts) < 3000:                                                     # the crown: a flattened dome with bays in it, denser towards its skin
        q = g.uniform(-1, 1, 3); l = np.linalg.norm(q)
        if q[2] < -.42 or l < .28 or g.random() > .28 + .72 * l:
            continue
        a = math.atan2(q[1], q[0]); u = q / max(l, 1e-6); bord = .90 + .085 * math.sin(3 * a + 1.1) + .06 * math.sin(5 * a + 4 * u[2] + .4) + .05 * math.sin(9 * a + 6 * u[2]); p = C_ + q * R_
        if l < bord and not _interdit_figuier(p, .10):
            pts.append(p)
    A.coloniser(pts, pas=.105, di=1.25, dk=.165, monte=.10, inertie=.70, hasard=.15, interdit=_interdit_figuier, tours=170, depuis=n)
    A.girth(.0060, 2.30); A.adoucir(2, n); return A


@objet((-.2, 4.0, -.80), (9.6, 14.0, 7.2), (1.75, 4.55, 1.62), (4.75, 9.4, 2.6), (.6, 1.2, 3.6), angle=66, expo=.4, fond=("cour_sol", "cour_mur_nord", "cour_mur_axxam", "cour_mur_est", "toit_tuiles"))
def figuier():
    """The great fig tree of the yard, older than the walls. November: half its leaves are down."""
    A = arbre_figuier(); r = random.Random(77); x0, y0 = AR; z0 = float(sol(*AR)); mat = "ecorce_vieux_figuier"; rac = []; ang = [.35, 1.25, 2.35, 3.15, 3.95, 4.65, 5.45]
    for i, (a, L, rr) in enumerate(((.55, .55, .10), (2.35, .60, .11), (2.95, 1.25, .15), (3.75, .80, .10), (4.35, 1.45, .16), (5.35, 1.05, .12), (6.05, .85, .13))):      # roots: shoulders of the trunk that sink into the earth
        def racine(p, a, L, rr, h0, n=6):
            for k in range(n):
                t = (k + 1) / n; a += r.gauss(0, .16); q = Vector((p[0] + math.cos(a) * L / n, p[1] + math.sin(a) * L / n, 0)); q.z = float(sol(q.x, q.y)) + h0 * (1 - t) ** 2.2 - rr * (.10 + .75 * t); r0, r1 = rr * (1 - .60 * (t - 1 / n)), rr * (1 - .60 * t); rac.append((tuple(p), tuple(q), r0, r1)); p = q
                if k == 2 and L > .9:
                    F2.append((p.copy(), a + r.choice((-.7, .7)), L * .55, r1 * .72))
        F2 = []; racine(Vector((x0 + math.cos(a) * .20, y0 + math.sin(a) * .20, z0 + .30 + .5 * rr)), a, L, rr, .24)
        for q in list(F2):
            racine(*q, .0, 5)
    P_ = np.array(A.P); noeuds = []
    for k in r.sample([i for i in range(8, len(A.P)) if A.R[i] > .060], 54):   # scars of lost branches
        d = A.P[k] - A.P[A.pa[k]]; d = d / np.linalg.norm(d); u = np.cross(d, A.g.normal(0, 1, 3)); u = u / np.linalg.norm(u); noeuds.append((A.P[k] + u * A.R[k] * .96, min(.105, A.R[k] * r.uniform(.34, .72))))
    def relief(x, y, z, rr):
        """Muscles that run up the trunk, bumps, folds of old skin across the limbs."""
        k = np.clip(rr / .20, .05, 1.3); g = np.clip((rr - .10) / .16, 0, 1); pli = bruit(x * .8 + 3, y * .8, z * 3.4, 6.5, 3); return g * .034 * bruit(x, y, z * .22, 4.2, 2) + k * (.022 * bruit(x, y, z * .8, 4.6) + .013 * bruit(x, y, z, 11, 1)) + np.clip(rr / .08, .1, 1) * (.0040 * bruit(x, y, z, 30, 2) - .0075 * np.clip(1 - np.abs(pli) * 5.5, 0, 1) ** 2 * np.clip(bruit(x, y, z, 3.1, 1) + .35, 0, 1))
    bois = A.bois(mat, .0165, .0125, 28000, relief, noeuds, rac); ram = A.rameaux(mat, .0165, ((.022, 6), (.012, 4), (0, 3)), .17)
    feu = Feuillage("feuilles_figue"); B = A.bouts(); Z = Vector((0, 0, 1)); n = 0
    for b in B:                                                                # leaves in tufts at the tips, some bare
        if r.random() < .60:
            continue
        ch = [b]
        while len(ch) < 4 and A.pa[ch[-1]] >= 0:
            ch.append(A.pa[ch[-1]])
        a0 = r.uniform(0, 6.28); vieux = r.random()
        for j in range(r.choice((2, 3, 4, 4, 5, 6, 7))):
            q = ch[min(j // 2, len(ch) - 1)]; p = Vector(A.P[q]); d = Vector(A.P[ch[0]] - A.P[ch[min(2, len(ch) - 1)]]).normalized(); a = a0 + j * 2.4; u = d.cross(Z if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u); cote = u * math.cos(a) + w * math.sin(a); fane = min(1, max(0, vieux * .7 + r.gauss(.15, .22))); e = (cote * (1 - .45 * fane) + d * .35 * (1 - fane) + Vector((0, 0, -.25 - .95 * fane))).normalized(); x = e.cross(Z * (1 - .5 * fane) + cote * .5 + Vector((r.gauss(0, .25), r.gauss(0, .25), 0))).normalized(); z = x.cross(e); M = Matrix((x, e, z)).transposed().to_4x4(); M.translation = p + cote * A.R[q] * .7
            if (p + e * .27).z < float(sol(p.x, p.y)) + .02:
                continue
            c = 0 if fane < .34 else 1 if fane < .60 else 2 if fane < .86 else 3; feu.feuille(M, c, r.choice((.16, .20, .24, .27, .30)) * r.uniform(.92, 1.08), .05 + .30 * fane + r.uniform(-.05, .15), r.uniform(.06, .20) + .30 * fane * r.random()); n += 1
    print("figuier :", len(bois.data.polygons), len(ram.data.polygons), len(A.P), "noeuds,", len(B), "bouts,", n, "feuilles"); return [Piece("figuier", [bois], son="bois", note="le grand figuier : tronc et grosses branches ; il passe au-dessus des murs et des toits"), Piece("figuier_rameaux", [ram], son="bois", note="branches fines ; à faire bouger à peine au vent"), Piece("figuier_feuilles", [feu.objet()], son="feuillage", note="feuilles de novembre ; à faire trembler au vent (sommets) ; deux faces, découpe par l'alpha")]


@objet((CX0, CY0 + .3, -.30), (CX1, CY1 + .06, .12), (4.4, 8.0, .75), (4.5, 9.35, -.12), (3.2, 8.6, 1.5), angle=48, expo=.5, fond=("cour_sol", "cour_mur_nord", "figuier"))
def feuilles_mortes():
    """Fallen leaves, thick under the tree, blown against the walls and into the corners."""
    r = random.Random(91); f = Feuillage("feuilles_figue")
    for i in range(620):
        k = r.random()
        if k < .62:
            x, y = AR[0] + r.gauss(-.25, 1.25), AR[1] + r.gauss(-.75, 1.15)
        elif k < .82:
            x, y = r.uniform(CX0 + .1, CX1 - .1), CY1 - .10 - abs(r.gauss(0, .12))
        else:
            x, y = r.uniform(CX0 + .1, CX1 - .1), r.uniform(CY0 + 1.1, CY1 - .3)
        if not (CX0 + .08 < x < CX1 - .08 and CY0 + 1.08 < y < CY1 - .08) or math.hypot(x - PX, y - PY) < .74 or math.hypot(x - AR[0], y - AR[1]) < .42 or math.hypot(x - FX, y - FY) < .75:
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
        V, G = [], []; n = 10; m = len(prof)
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


def chute_drap(s0, s1, H_, revers, graine, pinces, large=1.05, vent=.8, v=1):
    """A sheet on the line, let fall for real: folded over the wire when revers > 0, else pegged by its edge and sagging between the pegs."""
    nu = 190; w = (fil(s1) - fil(s0)).length; L = w * large; nv = int(nu * (H_ + revers) / L); jr = round(revers / (H_ + revers) * (nv - 1)); d = (FB - FA).normalized(); n = d.cross(Vector((0, 0, 1))); u = np.linspace(0, 1, nu); r = np.random.default_rng(graine); ph = r.uniform(0, 6.28, 4)
    B = np.array([fil(s0 + (s1 - s0) * q) for q in u]); h = (np.arange(nv) - jr) / (nv - 1) * (H_ + revers); D_, N_ = np.array(d), np.array(n); k = np.where(h < 0, -1.0, 1.0); amp = math.sqrt(max(large ** 2 - 1, 0)) * w / 9 * .42
    pl = amp * np.sin(u * 2 * PI * 9 + ph[0] + 1.3 * np.sin(u * 5 + ph[1])); X = B[:, None] + N_[None, None] * (np.where(np.abs(h) < .006, 0, .0075) * k + pl[:, None] * np.clip(np.abs(h) / .06, 0, 1)[None])[..., None] - np.array([0, 0, 1.0])[None, None] * (np.abs(h) - (.0065 if revers else -.004))[None, :, None]
    R = np.stack([np.broadcast_to(u[:, None] * L, (nu, nv)), np.broadcast_to(-h[None], (nu, nv))], 2); I = np.arange(nu * nv).reshape(nu, nv); p = [min(nu - 2, max(1, round((q - s0) / (s1 - s0) * (nu - 1)))) for q in pinces]; T_ = np.concatenate([I[q - 1: q + 2, max(0, jr - 1): jr + 2].ravel() for q in p])
    C = [(tuple(fil(s0 - .03 + (s1 - s0 + .06) * q / 16)), tuple(fil(s0 - .03 + (s1 - s0 + .06) * (q + 1) / 16)), .0040, .0040) for q in range(16)] if revers else None; Y = np.dstack([R, np.zeros((nu, nv))]); g = lambda t: tuple(N_ * vent * (.75 + .25 * math.sin(t * 5 + graine)))
    return tomber(X, R, cones=C, fixes=T_, duree=2.6, raide=9e-4, ep=.0035, soi=.0075, sous=20, g=7.5, laisse=laisses(Y, T_, 1.015), vent=g, graine=graine, bavard="drap")


def etendu(s0, s1, H_, revers, graine, mat, tris, pinces, **k):
    x = garder("drap", chute_drap, s0=s0, s1=s1, H_=H_, revers=revers, graine=graine, pinces=pinces, **k); U, V = longueurs(x); return drape("drap", x, mat, SIZE[mat], tris, .0022, (U, V), decal=(graine * .13, graine * .21))


@objet((CX0 - .04, 5.0, -.25), (CX1 + .04, 6.5, 2.40), (2.35, 9.2, 1.35), (4.2, 5.8, 1.20), (4.7, 8.4, 2.6), angle=60, expo=.4, fond=("cour_sol", "cour_mur_sud", "cour_mur_est", "cour_mur_ouest", "cour_trottoir"))
def linge():
    """The washing nobody took in after the funeral: two sheets, and between them a dress that hangs like somebody."""
    r = random.Random(17); w = [tube([fil(k / 40) for k in range(41)], .0016, "fer_rouille", 5)]
    for p, sx in ((FA, -1), (FB, 1)):                                          # eye bolts in the walls
        w += [tube([(p.x + sx * .06, p.y, p.z), (p.x + sx * .012, p.y, p.z)] + [(p.x + .011 * math.cos(a) * sx, p.y, p.z + .011 * math.sin(a)) for a in np.linspace(0, 5.6, 12)], .0032, "fer_rouille", 6)]
    pr = fil(.47); pied = Vector((pr.x + .22, pr.y + .42, float(sol(pr.x + .22, pr.y + .42)) - .03)); h = pr - pied; g = [rondin(pied, pr - h.normalized() * .06, .021, .015, 5, "bois_gris", 12, 7, .9, 3)] + [tube(spline([pr - h.normalized() * .085, pr - h.normalized() * .02 + Vector((sx * .022, 0, 0)), pr + Vector((sx * .034, 0, .045))], 3), [.012, .011, .010, .009, .008, .007, .006], "bois_gris", 6) for sx in (-1, 1)]
    P = [Piece("fil_linge", w, son="métal", note="fil de fer tendu entre deux murs"), Piece("perche_linge", g, "libre", masse=1.4, son="bois", note="perche fourchue qui soutient le fil")]
    p1, p2, p3 = (.305, .375, .445), (.655, .735, .815), (.527, .598); q = []
    P.append(Piece("drap_linge_1", [etendu(.290, .458, 1.52, 0, 3, "drap_lave", 5200, p1, large=1.075)], "libre", masse=.9, son="tissu", note="à simuler (tissu, vent faible) ; tenu par trois pinces")); P.append(Piece("drap_linge_2", [etendu(.640, .830, 1.44, .34, 8, "drap_lave", 5600, p2, large=1.115)], "libre", masse=.9, son="tissu", note="à simuler (tissu, vent faible)"))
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
    ro = tissu(ro, [corps], lambda k: k in tenu, 34, masse=.30, pli=.35, amorti=2.5, tris=3900, ep=.0020, auto=True, raide=22, suivre=(bas, haut_)); bpy.data.objects.remove(corps); galons = [list(q) for q in TRACES]; D = [ro]; ax = c - Vector((0, 0, 1.2))
    for q in galons:                                                           # two rows of red braid above the hem
        L_ = [Vector(p) for p in q]; m_ = sum(L_, Vector()) / len(L_); L_ = [p + Vector(((p - m_).x, (p - m_).y, 0)).normalized() * .0042 for p in L_]; D.append(tube([tuple(p) for p in L_ + [L_[0]]], .0040, "laine_rouge", 5))
    for sx in (-1, 1):                                                         # sleeves, falling straight down against the skirt
        S = []
        for h, x, a, b in ((.022, .176, .020, .012), (.050, .204, .036, .017), (.10, .222, .044, .019), (.18, .230, .050, .021), (.28, .236, .058, .024), (.38, .240, .066, .028), (.47, .243, .070, .031)):
            e = c + d * sx * x + n * (.006 + .03 * h) - Vector((0, 0, h - .012)); S.append([tuple(e + d * (math.cos(t) * a * (1 + .10 * math.sin(t * 4 + 1) * min(1, h * 3))) + n * (math.sin(t) * b * (1 + .45 * math.sin(t * 6 + sx) * min(1, h * 3))) + Vector((0, 0, -sx * math.cos(t) * a * .75 * max(0, 1 - h / .22)))) for t in np.linspace(0, 2 * PI, 25)[:-1]])
        q_ = loft(S, "robe_fleurie", deg=70); mo = q_.modifiers.new("s", "SOLIDIFY"); mo.thickness, mo.offset = .0020, -1; apply(q_); D.append(q_); b_ = [tuple(Vector(v) + Vector((0, 0, .004))) for v in S[-1]]; D.append(tube(b_ + [b_[0]], .0042, "laine_rouge", 5))
    P.append(Piece("robe_linge", D, "libre", masse=.5, son="tissu", note="robe de Nna Tassadit, tenue aux épaules par deux pinces ; à simuler avec un vent faible ; de loin, on croit voir quelqu'un")); return P


# ------------------------------------------------------------------ water: pump, pipes, tank
PO = (1.30, 8.55)                                              # the pump stands against the west wall, level with the well
ZP = CZ + .085                                                 # top of its cement base


def onde(x0, x1, y0, y1, f, mat, pas=.076, h=.018, ep=.0011, n=6):
    """Corrugated sheet, ribs along Y. f(x, y): height of its middle."""
    X = [x0 + (x1 - x0) * i / round((x1 - x0) / pas * n) for i in range(round((x1 - x0) / pas * n) + 1)]; Y = lignes(y0, y1, .16); V = [(x, y, f(x, y) + h / 2 * math.sin(2 * PI * (x - x0) / pas)) for y in Y for x in X]; m = len(X); o = make("tole", V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(Y) - 1) for i in range(m - 1)], mat, True); boxuv(o); k = o.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = ep, 0; apply(o); return lisser(o, 70)


@objet((CX0 - .01, 8.10, -.30), (2.30, 9.02, .66), (2.95, 7.75, .92), (1.62, 8.53, .10), (3.0, 8.9, 1.5), angle=42, expo=.5, fond=("cour_sol", "cour_mur_ouest"))
def pompe_cour():
    """Electric surface pump in its shelter of blocks and corrugated iron: finned motor, cast volute, the seized shaft in between, brass priming plug on top."""
    x0, yc = PO; o = [solide(lambda x, y, z: rbox(x, y, z, (x0 + .34, yc, CZ - .02), (.36, .35, .105), .012) + .004 * bruit(x, y, z, 9) + .001 * bruit(x, y, z, 50), (CX0, yc - .37, CZ - .14), (x0 + .72, yc + .37, ZP + .01), .013, "ciment_use", 900, "socle")]
    for s in (-1, 1):
        for i, (a, l) in enumerate(((.225, .195), (.52, .095))):
            o.append(solide(lambda x, y, z: rbox(x, y, z, (x0 + a, yc + s * .295, ZP + .095), (l - .003, .046, .095), .006) + .0020 * bruit(x + i, y, z, 30) + .0008 * bruit(x, y, z, 80), (x0 + a - l - .01, yc + s * .295 - .06, ZP - .01), (x0 + a + l + .01, yc + s * .295 + .06, ZP + .20), .012, "beton_coffre", 420, "bloc"))
        o.append(solide(lambda x, y, z: rbox(x, y, z, (x0 + .24, yc + s * .295, ZP + .290), (.215, .046, .094), .006) + .0020 * bruit(x + s, y, z, 28) + .0008 * bruit(x, y, z, 80), (x0, yc + s * .295 - .06, ZP + .18), (x0 + .48, yc + s * .295 + .06, ZP + .40), .012, "beton_coffre", 520, "bloc"))
    P = [Piece("abri_pompe", o, son="ciment", note="socle et murets")]; g = lambda x, y: ZP + .432 - (x - x0) * .085 + .006 * math.sin(y * 9) + .010 * max(0, x - x0 - .55) * math.sin(y * 21)
    t = onde(yc - .42, yc + .42, 0, .80, lambda a, b: 0, "zinc_galva"); t.data.transform(Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1))))      # ribs down the slope
    for v in t.data.vertices:
        v.co.x += x0 - .0; v.co.z += g(v.co.x, v.co.y)
    P.append(Piece("tole_abri", [t], "ouvrant", (x0 + .004, yc, g(x0, yc)), (0, 1, 0), -72, masse=6, son="tôle", note="tôle ondulée posée sur les murets ; se relève contre le mur pour atteindre la pompe", montre=1, contact=("abri_pompe", "eau_cour", "tuyaux_cour")))
    c = [gravat(.080, 31, "pierre_meule", .5, 200), gravat(.066, 32, "pierre_meule", .5, 200)]; poser(c[:1], M=Tr(2.10, yc - .22, float(sol(2.10, yc - .22)) + .025) @ Rz(.4)); poser(c[1:], M=Tr(2.16, yc - .06, float(sol(2.16, yc - .06)) + .020)); P.append(Piece("pierres_tole", c, "libre", masse=4, son="pierre", note="elles tenaient la tôle ; quelqu'un les a ôtées"))
    za = ZP + .112; f = "fonte_grasse"; m = "tole_gaz"; O = Tr(x0, yc, za) @ Ry(PI / 2); q = []; RR = []      # the axis of the machine runs along X
    for i in range(44):
        a = 2 * PI * i / 44; RR += [(a - .035, .0665), (a - .022, .0760), (a + .022, .0760), (a + .035, .0665)]
    q.append(loft([[(r_ * math.cos(a), r_ * math.sin(a), z) for a, r_ in RR] for z in (.090, .265)], m, (True, True), 30)); q.append(tour(arrondi([(0, .034), (.060, .034), (.0790, .046), (.0790, .098), (.0755, .098)], [0, .010, .006, .001, 0], 3), m, 40)); q.append(tour(arrondi([(.0660, .262), (.0800, .262), (.0800, .278), (.0500, .296), (.0300, .298), (.0300, .286), (0, .286)], .003, 2), f, 40))
    for i in range(10):                                                        # slots of the fan cover
        a = i * 2 * PI / 10; q.append(box((.026, .0050, .0010), (.040 * math.cos(a), .040 * math.sin(a), .0338), "noir", (0, 0, a), 0))
    for a in (.8, 2.35, 3.95, 5.5):                                            # tie rods across the lantern
        q.append(tube([(.062 * math.cos(a), .062 * math.sin(a), .276), (.062 * math.cos(a), .062 * math.sin(a), .345)], .0062, f, 8))
    poser(q, M=O); xv = x0 + .392
    def volute(x, y, z):
        X, Y, Z = x - xv, y - yc, z - za; a = np.arctan2(Z, Y); r = np.sqrt(Y * Y + Z * Z); R_ = .060 + .013 * ((a + PI) / (2 * PI)); d = np.sqrt((r - R_) ** 2 + (X * 1.05) ** 2) - .031; d = sunion(d, cyl(x, y, z, (xv, yc, za), .078, .024, .006, 0), .008); d = sunion(d, cyl(x, y, z, (xv - .034, yc, za), .068, .012, .003, 0), .006); d = sunion(d, cyl(x, y, z, (xv + .045, yc, za), .030, .034, .004, 0), .008); d = sunion(d, cyl(x, y, z, (xv, yc + .052, za + .075), .023, .062, .003, 2), .010); d = sunion(d, cyl(x, y, z, (xv, yc - .030, za + .085), .0165, .022, .003, 2), .008)
        for s in (-1, 1):
            d = sunion(d, rbox(x, y, z, (xv - .006, yc + s * .062, za - .102), (.022, .030, .0095), .004), .006); d = sunion(d, capsule(x, y, z, (xv - .006, yc + s * .050, za - .050), (xv - .006, yc + s * .062, za - .100), .012, .011), .010)
        return d + .0007 * bruit(x, y, z, 70)
    q.append(solide(volute, (xv - .060, yc - .125, za - .113), (xv + .085, yc + .125, za + .145), .0040, f, 3400, "volute"))
    for s in (-1, 1):
        q += [box((.150, .030, .010), (x0 + .175, yc + s * .062, ZP + .006), m, bev=.0015), box((.140, .006, .050), (x0 + .175, yc + s * .052, ZP + .034), m, (s * .35, 0, 0), .001)]; q += poser([tour([(0, 0), (.0085, 0), (.0085, .006), (0, .006)], "fer_rouille", 6), tour([(0, 0), (.0042, 0), (.0042, .014), (0, .014)], "fer_rouille", 8)], M=Tr(xv - .006, yc + s * .070, za - .0925))
    q += [box((.086, .062, .036), (x0 + .175, yc, za + .092), m, bev=.004, seg=2), box((.090, .066, .004), (x0 + .175, yc, za + .112), m, bev=.0012), box((.046, .0008, .028), (x0 + .175, yc - .0772, za + .004), "alu", bev=.0002)] + [v for sx in (-1, 1) for sy in (-1, 1) for v in vis((x0 + .175 + sx * .037, yc + sy * .026, za + .1138), (0, 0, 1), .0028, "zinc_galva", .5)]
    cb = [(x0 + .132, yc, za + .088), (x0 + .085, yc + .005, za + .078), (x0 + .045, yc + .06, za + .02), (x0 + .012, yc + .16, za + .06), (x0 - .020, yc + .18, za + .10)]; q += [tour([(0, 0), (.0100, 0), (.0100, .012), (0, .016)], "noir", 10, (x0 + .134, yc, za + .088), (0, -PI / 2, 0)), tube(spline(cb, 6), .0052, "noir", 8)]
    P.append(Piece("pompe_cour", q, son="fonte", note="tourne si : fusible en place, disjoncteur POMPE levé, axe dégrippé à l'huile, corps rempli d'eau par le bouchon"))
    w = [tour([(0, .286), (.0095, .286), (.0095, .352), (0, .352)], "fer_rouille", 14), tour(arrondi([(.0095, .306), (.0215, .306), (.0215, .330), (.0095, .330)], .002, 1), "fer_rouille", 6)] + [box((.0060, .0060, .012), (.024, 0, .318), "fer_rouille", bev=.001)]; P.append(Piece("axe_pompe", poser(w, M=O), "ouvrant", (x0, yc, za), (1, 0, 0), 360, masse=.6, son="métal", note="tourne sans fin quand la pompe marche ; grippé au départ : le bidon d'huile de la cuisine le libère", contact=("pompe_cour",)))
    b = [tour(arrondi([(0, -.004), (.0125, -.004), (.0125, .003), (.0190, .003), (.0190, .009), (.0110, .011), (0, .011)], .0012, 1), "laiton", 24), box((.026, .0070, .013), (0, 0, .0165), "laiton", bev=.002, seg=2)]; P.append(Piece("bouchon_amorcage", poser(b, M=Tr(xv, yc - .030, za + .106) @ Rz(.6)), "ouvrant", (xv, yc - .030, za + .106), (0, 0, 1), 720, masse=.09, son="laiton", note="se dévisse ; verser l'eau du seau pour amorcer", contact=("pompe_cour",))); return P


@objet((.18, 8.40, -3.62), (2.75, 9.50, 4.32), (6.1, 7.0, 1.4), (1.35, 8.95, 2.2), (4.4, 7.4, 3.2), haut=True, angle=30, expo=.4, fond=("cour_sol", "cour_mur_ouest", "toit_terrasse", "abri_pompe", "pompe_cour", "puits"))
def eau_cour():
    """Galvanised pipes: from the well to the pump, from the pump up the wall to the tank on the roof."""
    x0, yc = PO; za = ZP + .112; xv = x0 + .392; z = "zinc_galva"; r = .0135; o = []
    def ligne(P, rayon=.022):
        """Pipe with screwed elbows at each corner."""
        P = [Vector(p) for p in P]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            d = (b - a).normalized(); e0, e1 = (0 if i == 0 else rayon), (0 if i == len(P) - 2 else rayon); o.append(tube([a + d * e0, b - d * e1], r, z, 10))
        for a, b, c in zip(P, P[1:], P[2:]):
            u, w = (a - b).normalized(), (c - b).normalized(); q = [b + u * rayon * 1.25, b + u * rayon * .8] + [b + u * rayon * .8 * (1 - t) ** 2 + w * rayon * .8 * t * t for t in (.25, .5, .75)] + [b + w * rayon * .8, b + w * rayon * 1.25]; o.append(tube(q, [r * 1.42, r * 1.30, r * 1.30, r * 1.30, r * 1.30, r * 1.30, r * 1.42], z, 10))
            for v in (u, w):
                k = b + v * rayon * 1.35; o.append(tour([(0, -.005), (r * 1.55, -.005), (r * 1.55, .005), (0, .005)], z, 10)); poser([o[-1]], M=Matrix.Translation(k) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4())
    ligne([(xv + .078, yc, za), (2.36, yc, za), (2.36, yc, ZM + .055), (2.76 - .02, yc - .02, ZM + .055), (2.76 - .02, yc - .02, -3.60)])      # suction
    ligne([(xv, yc + .052, za + .13), (xv, yc + .052, za + .205), (xv, 8.97, za + .205), (CX0 + .034, 8.97, za + .205), (CX0 + .034, 8.97, 2.795), (1.625, 8.97, 2.795), (1.625, 8.97, 3.13), (1.16, 8.97, 3.13), (1.16, 8.97, 4.10), (1.045, 8.97, 4.10)])      # delivery
    for h in (.62, 1.45, 2.30):                                                # collars on the wall
        o += [box((.030, .046, .0025), (CX0 + .016, 8.97, h), "fer_rouille", bev=.0006), tour([(r, -.007), (r * 1.18, -.007), (r * 1.18, .007), (r, .007)], "fer_rouille", 12, (CX0 + .034, 8.97, h))]
    P = [Piece("tuyaux_cour", o, son="métal", note="aspiration dans le puits, refoulement jusqu'à la citerne du toit ; ruisselle quand la pompe tourne")]; cx, cy = .70, 8.97; zt = 3.215; R_, H_ = .345, .98; pr = [(0, zt), (R_ - .01, zt), (R_, zt + .012)]
    for k in range(1, 5):
        h = zt + H_ * k / 5; pr += [(R_, h - .016), (R_ + .010, h - .006), (R_ + .010, h + .006), (R_, h + .016)]
    pr += [(R_, zt + H_ - .012), (R_ + .008, zt + H_), (R_ - .02, zt + H_ + .004), (R_ * .5, zt + H_ + .045), (.13, zt + H_ + .062), (.13, zt + H_ + .078), (.12, zt + H_ + .084), (0, zt + H_ + .088)]; c = [tour(pr, z, 36, (cx, cy, 0)), tube([(cx + R_ - .01, cy, 4.10), (cx + R_ + .02, cy, 4.10)], r * 1.5, z, 10)]
    for a in (.6, 2.2, 3.8, 5.3):
        c.append(solide(lambda x, y, z_: rbox(x, y, z_, (cx + .24 * math.cos(a), cy + .24 * math.sin(a), 3.116), (.10, .098, .098), .006) + .002 * bruit(x + a, y, z_, 30), (cx + .24 * math.cos(a) - .12, cy + .24 * math.sin(a) - .12, 3.0), (cx + .24 * math.cos(a) + .12, cy + .24 * math.sin(a) + .12, 3.23), .016, "beton_coffre", 300, "cale"))
    P.append(Piece("citerne_toit", c, son="métal creux", note="citerne galvanisée de 350 litres : elle alimente la cuisine et la salle d'eau")); return P


@objet((-1.4, 3.8, 3.0), (1.9, 7.2, 5.6), (5.0, 6.4, 1.5), (.35, 5.4, 4.45), (3.4, 4.0, 3.4), haut=True, angle=27, expo=.5, fond=("toit_terrasse", "cour_mur_ouest", "fers_attente"))
def antenne_tele():
    """Television aerial on the roof, turned towards the relay on the mountain; two rods bent by the storks."""
    x, y, z = .35, 5.40, 3.02; a = "alu"; o = [box((.24, .24, .06), (x, y, z + .03), "beton_coffre", bev=.006), tube([(x, y, z), (x + .012, y - .006, z + 1.1), (x + .035, y - .02, z + 2.18)], .0165, "zinc_galva", 12), tour([(0, 0), (.0185, 0), (.0185, .006), (0, .010)], "plastique_noir", 12, (x + .035, y - .02, z + 2.178))]; h = z + 2.02; d = Vector((math.cos(2.2), math.sin(2.2), .035)).normalized(); n = d.cross(Vector((0, 0, 1))).normalized(); c = Vector((x + .031, y - .018, h)); r = random.Random(8)
    o.append(tube([c - d * .62, c + d * .80], .0085, a, 8)); o.append(box((.05, .05, .034), tuple(c), "plastique_noir", (0, 0, 2.2), .004, 2)); L = (.60, .50, .43, .41, .395, .385, .375, .365, .355)
    for i, l in enumerate(L):
        p = c + d * (-.60 + i * .170); k = {2: .16, 6: -.22}.get(i, r.uniform(-.015, .015)); o.append(tube([p - n * l * .5 + Vector((0, 0, r.uniform(-.006, .006))), p, p + n * l * .5 + Vector((0, 0, k * .5)) - n * abs(k) * .08], .0042, a, 6)); o.append(box((.018, .018, .022), tuple(p), "plastique_noir", (0, 0, 2.2), .002, 1))
    for s in (-1, 1):                                                          # folded dipole
        p = c + d * -.43; o.append(tube([p + n * .02 * s + Vector((0, 0, .012)), p + n * .23 * s + Vector((0, 0, .012)), p + n * .25 * s + Vector((0, 0, .026)), p + n * .23 * s + Vector((0, 0, .040)), p + Vector((0, 0, .040))], .0040, a, 6))
    for t in (.5, 2.6, 4.7):                                                   # guy wires
        q = Vector((x + 1.05 * math.cos(t), y + 1.05 * math.sin(t), z)); o += [tube([Vector((x + .022, y - .012, z + 1.62)), q + Vector((0, 0, .03))], .0012, "fer_rouille", 4), tour([(0, 0), (.010, 0), (.008, .035), (0, .040)], "fer_rouille", 8, tuple(q))]
    cb = [c + d * -.41, c + d * -.10 - Vector((0, 0, .06)), Vector((x + .050, y - .022, h - .35)), Vector((x + .034, y - .02, z + 1.0)), Vector((x + .030, y - .02, z + .12)), Vector((x - .18, y + .10, z + .012)), Vector((x - .80, y + .35, z + .010)), Vector((-1.24, y + .42, z + .012))]; o.append(tube(spline(cb, 7), .0036, "noir", 6))
    return [Piece("antenne_tele", o, son="métal", note="le câble part vers le salon ; il est coupé avant d'y arriver : la télévision s'allume quand même")]


# ------------------------------------------------------------------ wood for the oven, block, hatchet, peel
def buche(a, b, r, graine, fendue=0.0):
    """Log for the fire: bark round the outside, pale wood where it was sawn or split. fendue: 0 round, 1 half, 2 quarter."""
    rnd = random.Random(graine); a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; x = t.cross(Vector((0, 0, 1))).normalized(); y = t.cross(x); g0 = rnd.uniform(0, 6.28); ou = {0: 2 * PI, 1: PI, 2: PI / 2 + .25}[int(fendue)]; n = {0: 10, 1: 6, 2: 5}[int(fendue)]; S = [g0 + ou * i / n for i in range(n + (1 if fendue else 0))]; m = len(S) + (1 if fendue else 0); V, F_, idx, uv = [], [], [], []; T0, T1 = SIZE["ecorce_olivier"], SIZE["bois_gris"]; du, dv = rnd.random(), rnd.random(); cb = rnd.uniform(-.05, .05) * L; c0 = Vector((0, 0)) if fendue < 2 else Vector((math.cos(g0 + ou / 2), math.sin(g0 + ou / 2))) * r * .45
    if fendue == 1:
        c0 = Vector((math.cos(g0 + ou / 2), math.sin(g0 + ou / 2))) * r * .35
    for k in (0, .5, 1):
        c = a + t * L * k + x * cb * math.sin(PI * k)
        for g in S:
            q = r * (1 + .16 * noise.noise(Vector((math.cos(g) * 1.3, math.sin(g) * 1.3 + graine, k * 1.4)))); V.append(tuple(c + x * (math.cos(g) * q - c0.x) + y * (math.sin(g) * q - c0.y) + t * (rnd.uniform(-.006, .006) if k != .5 else 0)))
        if fendue:
            V.append(tuple(c - x * c0.x - y * c0.y))
    for j in range(2):
        for i in range(m):
            f = (j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i); bois = fendue and i >= m - 2; F_.append(f); idx.append(1 if bois else 0); T = T1 if bois else T0; uv.append([(i * r * .7 / T + du, j * L * .5 / T + dv), ((i + 1) * r * .7 / T + du, j * L * .5 / T + dv), ((i + 1) * r * .7 / T + du, (j + 1) * L * .5 / T + dv), (i * r * .7 / T + du, (j + 1) * L * .5 / T + dv)])
    for e in (0, 2 * m):
        f = tuple(range(e, e + m)); f = f[::-1] if e == 0 else f; F_.append(f); idx.append(2); o_ = a + t * L * (e > 0) - x * c0.x - y * c0.y; uv.append([(.5 + (Vector(V[q]) - o_).dot(x) / r * .43, .5 + (Vector(V[q]) - o_).dot(y) / r * .43) for q in f])      # the rings turn round the heart
    o = maille("buche", V, F_, ["ecorce_olivier", "bois_gris", "bois_coupe"], idx, uv); c = sum((Vector(v) for v in V), Vector()) / len(V)
    if sum((p.center - c).dot(p.normal) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return lisser(o, 50)


@objet((6.05, 4.90, -.32), (CX1 + .02, 6.62, .84), (4.75, 4.75, 1.25), (6.75, 5.70, .12), (4.9, 6.9, 2.1), angle=38, expo=.5, fond=("cour_sol", "cour_mur_est"))
def bois_four():
    """Olive wood stacked against the wall for the oven, chopping block, hatchet left standing in it."""
    r = random.Random(41); o = []; y0, y1 = 5.30, 6.44; zb = float(sol(6.98, 5.9)); z = zb + .035
    for k, y in enumerate((5.42, 5.85, 6.30)):                                 # skids, to keep it off the mud
        o.append(rondin((6.80, y, zb + .012), (7.23, y + .02, zb + .020), .030, .028, 60 + k, "ecorce_olivier", 3, 7, .4, 1))
    z += .035; rang = 0
    while z < .56:
        y = y0 + (.055 if rang % 2 else 0) + .03 * rang; h = 0
        while y < y1 - .03 * rang:
            q = r.uniform(.044, .066); d = r.uniform(-.022, .022); l = r.uniform(.36, .43); o.append(buche((7.225 - l, y + q + d, z + q * .92), (7.225, y + q - d, z + q * .92), q, 100 + len(o), r.choice((0, 0, 1, 1, 2)))); y += 2 * q * .97; h = max(h, q)
        z += .098; rang += 1
    for i in range(5):                                                         # rolled off the pile
        x, y, a = r.uniform(6.25, 6.62), r.uniform(5.55, 6.40), r.uniform(-.7, .7); q = r.uniform(.036, .052); d = Vector((math.cos(a + 1.2), math.sin(a + 1.2), 0)) * .19; h = float(sol(x, y)) + q * .80; o.append(buche(Vector((x, y, h)) - d, Vector((x, y, h)) + d, q, 300 + i, r.choice((0, 1, 2))))
    P = [Piece("bois_four", o, son="bois", note="bûches d'olivier ; les cinq du devant peuvent devenir libres")]
    bx, by = 6.33, 5.14; bz_ = float(sol(bx, by)); H_ = .37; V = solide(lambda x, y, z: np.maximum(np.sqrt((x - bx) ** 2 + (y - by) ** 2) - .185 - .020 * np.sin(np.arctan2(y - by, x - bx) * 3 + 1) + .010 * bruit(x, y, z * .3, 9) + .0035 * bruit(x, y, z * .25, 34) - .03 * np.maximum(0, bz_ + .08 - z), np.abs(z - bz_ - H_ / 2 + .02) - H_ / 2 - .02 + .003 * bruit(x, y, z, 40)), (bx - .27, by - .27, bz_ - .06), (bx + .27, by + .27, bz_ + H_ + .01), .011, "ecorce_olivier", 2200, "billot"); boxuv(V); repeindre(V, "bois_coupe", lambda c, n: n.z > .7); uv = V.data.uv_layers.active.data
    for p in V.data.polygons:
        if p.material_index == 1:
            for l in p.loop_indices:
                c = V.data.vertices[V.data.loops[l].vertex_index].co; uv[l].uv = (.5 + (c.x - bx) / .215 * .46, .5 + (c.y - by) / .215 * .46)
    P.append(Piece("billot", [V], "libre", masse=22, son="bois", note="billot entaillé"))
    f = lambda x, y, z: rbox(x, y, z, (0, 0, 0), (np.clip(.0115 - .10 * np.maximum(0, .045 - (y + .055)) * 0 - .0115 * np.clip((-y + .010) / .085, 0, 1) + .0006, .0004, .012), .078, .020 + .022 * np.clip((-y + .01) / .085, 0, 1) ** 1.6), .0004)
    A = [[(sx, y, sz) for sx, sz in ((-w, -h), (w, -h), (w, h), (-w, h))] for y, w, h in ((.036, .011, .021), (.028, .013, .024), (-.004, .012, .023), (-.036, .0085, .028), (-.070, .0045, .038), (-.092, .0008, .043))]; T = [loft(A, "fer_rouille", (True, True), 25)]; mc = loft([[(.0095 * math.cos(t) * k, .012 + .015 * math.sin(t) * k + d, z) for t in np.linspace(0, 2 * PI, 11)[:-1]] for z, k, d in ((-.030, .9, 0), (.03, .95, 0), (.10, .95, .003), (.20, 1.0, .006), (.29, 1.12, .000), (.335, 1.25, -.006), (.345, 1.1, -.007))], "bois_gris", (True, True), 50)
    M = Tr(bx - .02, by + .03, bz_ + H_ + .066) @ Rz(.9) @ Rx(PI / 2 * 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Rx(.32)
    P.append(Piece("hachette", poser(T + [mc], M=M), "libre", masse=.9, son="métal", note="plantée dans le billot ; on peut la prendre", contact=("billot",))); return P


@objet((6.75, 7.95, -.25), (CX1 + .02, 8.42, 1.92), (5.35, 8.75, 1.35), (7.05, 8.16, .82), (5.0, 8.0, 2.1), haut=True, angle=42, expo=.5, fond=("cour_sol", "cour_mur_est", "four_pain"))
def pelle_four():
    """Baker's peel cut from one plank, its lip charred."""
    a, b = Vector((6.90, 8.20, float(sol(6.90, 8.20)) + .004)), Vector((7.215, 8.13, 1.84)); L = (b - a).length; pro = [(-.022, L), (-.019, L * .6), (-.020, .60), (-.034, .52), (-.115, .44), (-.150, .36), (-.152, .10), (-.135, .010), (-.06, 0)]; c = pro + [(-x, y) for x, y in pro[::-1]]; q = plaque([c], .016, .0035, "bois_gris"); me = q.data
    for v in me.vertices:                                                      # thinner towards the lip, a little warped
        k = min(1, v.co.y / .4); v.co.z = v.co.z * (.45 + .55 * k) + .010 * math.sin(v.co.y * 2.1) + .15 * v.co.x ** 2
    boxuv(q); m = q.modifiers.new("t", "TRIANGULATE"); apply(q); repeindre(q, "suie", lambda c, n: c.y < .035)
    t = (b - a).normalized(); x = Vector((0, 1, 0)); x = (x - t * x.dot(t)).normalized(); z = x.cross(t); M = Matrix((x, t, z)).transposed().to_4x4(); M.translation = a; return [Piece("pelle_four", poser([q], M=M), "libre", masse=1.6, son="bois", note="pelle à enfourner")]


# ------------------------------------------------------------------ hen house
def panneau_grillage(P, nu, nv, creux=0.0, trou=None, graine=1):
    """Netting between four corners (bottom left, bottom right, top right, top left), bulging; trou: (u, v, ru, rv), torn open, its edges curled."""
    a, b, c, d = (Vector(p) for p in P); n = (b - a).cross(d - a).normalized(); Lu, Lv = (b - a).length, (d - a).length; T = .10; r = random.Random(graine); V, F_, uv = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; p = a.lerp(b, u).lerp(d.lerp(c, u), v); q = creux * math.sin(PI * u) * math.sin(PI * v) + .010 * noise.noise(Vector((u * 5, v * 5, graine)))
            if trou:
                e = math.hypot((u - trou[0]) / trou[2], (v - trou[1]) / trou[3]); q += .10 * math.exp(-((e - 1.0) / .35) ** 2) * (1 + .6 * noise.noise(Vector((u * 9, v * 9, 3 + graine))))
            V.append(tuple(p + n * q))
    for j in range(nv):
        for i in range(nu):
            u, v = (i + .5) / nu, (j + .5) / nv
            if trou and math.hypot((u - trou[0]) / trou[2], (v - trou[1]) / trou[3]) + .25 * noise.noise(Vector((i * .9, j * .9, graine))) < .95:
                continue
            f = (j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i); F_.append(f); uv.append([(k % (nu + 1) / nu * Lu / T, k // (nu + 1) / nv * Lv / T) for k in f])
    return lisser(maille("grillage", V, F_, ["grillage_poule"], [0] * len(F_), uv), 80)


def planche(a, b, w, ep, graine, face, mat="bois_gris", n=4, gauchi=.4):
    """Sawn board from a to b standing on edge: face is the direction its broad side looks at."""
    a, b, k = Vector(a), Vector(b), Vector(face).normalized(); t = (b - a).normalized(); k = (k - t * k.dot(t)).normalized(); o = ais((0, 0, 0), ((b - a).length, 0, 0), w, ep, graine, mat, n, gauchi); M = Matrix((t, k.cross(t), k)).transposed().to_4x4(); M.translation = a; o.data.transform(M); return o


GX0, GX1, GY0, GY1 = 5.45, 6.78, 10.40, 11.02


@objet((GX0 - .40, GY0 - .75, -.30), (GX1 + .25, CY1 + .02, 1.02), (4.75, 8.35, 1.05), (6.10, 10.65, .28), (7.0, 8.6, 2.2), angle=38, expo=.5, fond=("cour_sol", "cour_mur_nord", "cour_mur_est"))
def poulailler():
    """Hen house knocked together from poles, crate boards and netting. The netting is torn outwards; the hens are gone, the feathers are not."""
    r = random.Random(52); o = []; b = "bois_gris"; z = lambda x, y: float(sol(x, y)); zf = CZ + .015; H0, H1 = .70, .84      # heights at the front and at the back
    for x, y, h in ((GX0, GY0, H0), (GX0 + .47, GY0, H0), (GX1, GY0, H0), (GX0, GY1, H1), (GX0 + .47, GY1, H1), (GX1, GY1, H1)):
        o.append(rondin((x, y, z(x, y) - .06), (x + r.uniform(-.012, .012), y, zf + h), .024, .020, int(x * 90 + y * 7), b, 6, 8, .5, 2))
    for a, c, q in (((GX0 - .05, GY0, zf + H0 - .015), (GX1 + .06, GY0, zf + H0 - .01), .019), ((GX0 - .04, GY1, zf + H1 - .015), (GX1 + .05, GY1, zf + H1 - .02), .019), ((GX0, GY0 - .04, zf + H0 + .012), (GX0, GY1 + .02, zf + H1 + .015), .017), ((GX1, GY0 - .04, zf + H0 + .012), (GX1, GY1 + .02, zf + H1 + .012), .017), ((GX0 + .47, GY0 - .05, zf + H0 + .012), (GX0 + .47, GY1 + .02, zf + H1 + .014), .017), ((GX0 + .47, GY0, zf + .05), (GX1, GY0, zf + .045), .016)):
        o.append(rondin(a, c, q, q * .88, int(a[0] * 50 + a[1] * 31 + c[2] * 90), b, 6, 7, .5, 1))
    for i in range(6):                                                         # nest box: boards with gaps, two of them loose
        h = zf + .045 + i * .108; o.append(planche((GX0 - .03 + r.uniform(-.01, .01), GY0 - .030, h), (GX0 + .492, GY0 - .030 - .004 * (i == 4), h + r.uniform(-.008, .008) - .045 * (i == 4)), .100, .013, 400 + i, (0, -1, 0)) if i not in (2, 3) else None)
    for i in range(6):
        h = zf + .045 + i * .108; o.append(planche((GX0 - .032, GY0 - .024, h), (GX0 - .032, GY1 + .02, h + .02 * i / 6), .100, .013, 420 + i, (-1, 0, 0)))
    for q in o[::-1]:
        if q is None:
            o.remove(q)
    t = onde(GX0 - .10, GX1 + .12, 0, .80, lambda x, y: 0, "zinc_galva", .076, .018, .0011, 5); p = (H1 - H0) / (GY1 - GY0); d = zf + H0 + .046       # roof of old corrugated iron, one corner lifted
    for v in t.data.vertices:
        y = GY0 - .10 + v.co.y; k = max(0, (v.co.x - GX1 + .35) / .47) * max(0, 1 - v.co.y / .5); v.co = Vector((v.co.x, y, d + (y - GY0) * p + v.co.z + .10 * k * k))
    o.append(t); x0 = GX0 + .47; xp = x0 + .42                                  # door from x0 to xp
    o.append(rondin((xp, GY0, z(xp, GY0) - .05), (xp, GY0, zf + H0), .018, .016, 77, b, 5, 7, .4, 1))
    o.append(panneau_grillage(((xp, GY0 - .012, zf - .01), (GX1, GY0 - .012, zf - .01), (GX1, GY0 - .012, zf + H0 - .01), (xp, GY0 - .012, zf + H0 - .01)), 10, 14, .012, (.52, .24, .34, .27), 5))
    o.append(panneau_grillage(((GX1 + .012, GY0, zf), (GX1 + .012, GY1, zf), (GX1 + .012, GY1, zf + H1 - .01), (GX1 + .012, GY0, zf + H0 - .01)), 8, 9, .020, None, 6))
    X, Y = lignes(GX0 - .01, GX1 - .02, .07), lignes(GY0 - .25, GY1 + .03, .07); f = lambda x, y: sol(x, y) + .010 + .055 * np.exp(-(((x - GX0 - .23) / .26) ** 2 + ((y - 10.72) / .26) ** 2)) - .040 * np.exp(-(((x - GX0 - .23) / .10) ** 2 + ((y - 10.70) / .10) ** 2)) + .010 * bz((x, y), 12, 4) - .030 * np.clip((GY0 - .04 - y) / .2, 0, 1); o.append(nappe("litiere", f, X, Y, "paille_litiere", None, 700))
    for q in range(2):                                                         # perches
        o.append(rondin((x0 + .02, 10.66 + q * .22, zf + .30 + q * .10), (GX1 - .01, 10.64 + q * .22, zf + .31 + q * .10), .015, .013, 88 + q, b, 5, 7, .7, 2))
    P = [Piece("poulailler", o, son="bois", note="grillage déchiré vers l'extérieur ; nid dans le compartiment de gauche : cachette")]
    dw, dh = xp - x0 - .046, H0 - .10; q = []; O = Vector((x0 + .026, GY0 - .030, zf + .055))
    for a, c in (((0, 0), (0, dh)), ((dw, 0), (dw, dh)), ((0, .012), (dw, .012)), ((0, dh - .012), (dw, dh - .012)), ((0, .02), (dw, dh - .02))):
        q.append(planche(O + Vector((a[0], -.012 * (a[0] != c[0] and a[1] != c[1]), a[1])), O + Vector((c[0], -.012 * (a[0] != c[0] and a[1] != c[1]), c[1])), .034, .0115, int(a[0] * 100 + c[1] * 70 + a[1] * 13) + 500, (0, -1, 0), b, 3, .2))
    q.append(panneau_grillage((O + Vector((0, .008, 0)), O + Vector((dw, .008, 0)), O + Vector((dw, .008, dh)), O + Vector((0, .008, dh))), 5, 7, .008, None, 9)); q += [box((.034, .003, .046), (O.x + .002, O.y - .0085, O.z + h), "cuir_use", bev=.0008) for h in (.09, dh - .09)]
    P.append(Piece("porte_poulailler", q, "ouvrant", (O.x - .012, O.y, O.z), (0, 0, 1), -115, masse=1.2, son="bois", note="charnières de cuir ; bat au vent", montre=.55, contact=("poulailler",)))
    m = [solide(lambda x, y, z_: scut(scut(np.maximum(np.abs(y) - .062 - .25 * z_, np.maximum(np.abs(x) - .15 - .2 * z_, np.abs(z_ - .024) - .024)), np.maximum(np.abs(y) - .058 - .25 * z_, np.maximum(np.abs(x) - .146 - .2 * z_, .003 - z_)), .001), np.sqrt((x - .10) ** 2 + (y + .07) ** 2 + (z_ - .05) ** 2) - .012, .001), (-.17, -.08, 0), (.17, .08, .05), .0030, "zinc_galva", 700, "auge")]; P.append(Piece("auge_poules", poser(m, M=Tr(6.62, 9.98, z(6.62, 9.98) + .012) @ Rz(.35) @ Rx(.05)), "libre", masse=.5, son="tôle", note="renversée quand on la pousse"))
    pl = Feuillage("plumes_poule")
    for i in range(46):
        k = i % 5; x, y = (r.gauss(6.42, .28), r.gauss(10.02, .20)) if k < 3 else (r.uniform(5.55, 6.7), r.uniform(10.46, 10.95)) if k == 3 else (r.gauss(6.1, .35), r.gauss(9.95, .16))
        if not (GX0 - .3 < x < GX1 + .15 and GY0 - .66 < y < GY1 - .04):
            continue
        h = max(z(x, y), float(f(np.array(x), np.array(y))) if y > GY0 - .25 and GX0 - .01 < x < GX1 - .03 else -9); t = r.uniform(.055, .125); a = r.uniform(0, 6.28); g = r.choice((0, 0, 0, 1, 2, 2, 3)); pl.feuille(Tr(x, y, h + .005 + (.06 if i in (7, 21) else 0)) @ Rz(a) @ Rx(r.uniform(-.02, .12)) @ Ry(r.uniform(-.25, .25) + PI * (r.random() < .35)), g, t, r.uniform(-.10, .10), r.uniform(-.05, .22), 4)
    P.append(Piece("plumes", [pl.objet("plumes")], son="", note="plumes de poule ; quelques-unes peuvent s'envoler")); e = [tour(prof([(0, 0), (.012, .002), (.0205, .013), (.0215, .024), (.0165, .042), (.008, .0530), (0, .0555)], 4), "oeuf", 16)]
    P.append(Piece("oeuf_nid", poser(e, M=Tr(GX0 + .235, 10.70, float(f(np.array(GX0 + .235), np.array(10.70))) + .020) @ Rz(.6) @ Rx(1.45) @ Tr(0, 0, -.026)), "libre", masse=.055, son="oeuf", note="un seul œuf, intact, encore tiède")); return P


# ------------------------------------------------------------------ ladder, tools, barrow
@objet((1.40, 9.90, -.30), (2.45, 10.66, 3.62), (4.7, 8.1, 1.45), (1.85, 10.28, 1.62), (4.4, 9.9, 2.6), haut=True, angle=50, expo=.4, fond=("cour_sol", "cour_mur_ouest", "cour_mur_axxam", "toit_terrasse"))
def echelle():
    """Ladder of ash poles leaning against the roof, one rung broken, another mended with wire."""
    A, B = Vector((2.30, 10.28, float(sol(2.30, 10.28)) - .02)), Vector((1.535, 10.28, 3.50)); d = (B - A).normalized(); L = (B - A).length; o = []; w = lambda t: .235 - .045 * t; R_ = lambda s, t: A + d * L * t + Vector((0, s * w(t), 0)); n = 11; r = random.Random(2)
    for s in (-1, 1):
        o.append(rondin(R_(s, 0), R_(s, 1), .029, .023, 11 + s, "bois_gris", 16, 9, .28, 3))
    for i in range(n):
        t = .075 + i * .083
        if i == 6:                                                             # broken: two splintered stubs
            for s in (-1, 1):
                a, c = R_(s, t), R_(-s, t) + Vector((0, 0, -.05)); q = a.lerp(c, .33 if s < 0 else .42); o.append(tube([a - Vector((0, s * -.030, 0)), a.lerp(q, .6), q - Vector((0, 0, .012))], [.0145, .0140, .0045], "bois_gris", 7, wob=.2))
            continue
        o.append(rondin(R_(-1, t) - Vector((0, .034, 0)), R_(1, t) + Vector((0, .034, 0)), .0155, .0145, 30 + i, "bois_gris", 4, 8, .35, 1))
        if i in (3, 8):
            for s in (-1, 1):
                o.append(ligature(R_(s, t), (0, 1, 0), .017, 2.5, .0018, "fer_rouille", i + s, 0, 7))
    return [Piece("echelle", o, "libre", tuple(A), masse=9, son="bois", note="mène au toit-terrasse ; le septième barreau est cassé")]


def manche(L, r0, graine):
    return rondin((0, 0, 0), (0, 0, L), r0, r0 * .92, graine, "bois_gris", 9, 9, .22, 2)


def appuye(p, haut_, tourne):
    """Frame of a tool leaning from the ground p to the point haut_ on a wall; the handle runs along Z, tourne: turn round it."""
    a, b = Vector(p), Vector(haut_); z = (b - a).normalized(); x = z.cross(Vector((0, 0, 1))).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = a; return M @ Rz(tourne)


@objet((CX0 - .01, 4.86, -.30), (2.02, 5.54, 1.42), (3.75, 4.55, 1.2), (1.50, 5.14, .48), (3.4, 5.9, 2.0), haut=True, angle=36, expo=.5, fond=("cour_sol", "cour_mur_ouest", "cour_trottoir"))
def outils_cour():
    """Shovel, broad hoe and olive rake against the wall, clay still on the iron."""
    f = "fer_rouille"; P = []; n, m = 13, 15; V = []
    for j in range(m + 1):                                                     # blade of the shovel, dished, pointed
        v = j / m; w = .112 * (1 - .10 * (1 - v)) * (1 if v < .55 else math.sqrt(max(0, 1 - ((v - .55) / .45) ** 2.2))) + .001
        for i in range(n + 1):
            u = 2 * i / n - 1; V.append((u * w, .030 * (u * u) * (1 - .4 * v) + .022 * v * v - .010 + .028 * max(0, 1 - v * 4) * (1 - min(1, abs(u) * 3)), -v * .285))
    q = make("pale", V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], f, True); boxuv(q); k = q.modifiers.new("s", "SOLIDIFY"); k.thickness, k.offset = .0026, 0; apply(q); o = [lisser(q, 60), tour(arrondi([(.0235, .185), (.0245, .180), (.0235, .02), (.017, -.035), (0, -.075)], .004, 2), f, 12), manche(1.24, .0190, 5)]
    o[2].data.transform(Tr(0, 0, .02)); a = (1.66, 5.02, float(sol(1.66, 5.02)) + .262); P.append(Piece("pelle", poser(o, M=appuye(a, (CX0 + .030, 5.05, 1.22), .2)), "libre", masse=1.9, son="métal", note="contre le mur"))
    h = [loft([[(x, y + c, z) for x, z in rrect(w, e, .0015, 1)] for y, w, e, c in ()], f) if False else None]; W = []
    for y, w, e, z in ((.020, .040, .030, 0), (.045, .070, .012, -.002), (.10, .120, .0065, -.012), (.17, .150, .0050, -.032), (.235, .160, .0030, -.060), (.250, .158, .0010, -.067)):
        W.append([(x, y, z + t) for x, t in rrect(w, e, e * .3, 1)])
    o = [loft(W, f, (True, True), 30), solide(lambda x, y, z: scut(np.sqrt(x * x + y * y * .8) - .0310 + 0 * z + np.maximum(0, np.abs(z) - .026) * 4, np.sqrt(x * x + y * y) - .0185, .001), (-.04, -.04, -.034), (.04, .04, .034), .0030, f, 420, "oeil")]; mc = manche(1.02, .0178, 9); mc.data.transform(Tr(0, 0, -.045)); a = (1.62, 5.24, float(sol(1.62, 5.24)) + .050); K = appuye(a, (CX0 + .028, 5.26, .96), 0); o.append(mc)
    P.append(Piece("houe", poser(o, M=K @ Rz(PI)), "libre", masse=1.7, son="métal", note="aggelzim, la houe kabyle"))
    o = [manche(1.30, .0135, 14)]; t_ = [rondin((-.16, 0, 0), (.16, 0, 0), .014, .013, 15, "bois_gris", 4, 8, .2, 1)]
    for i in range(9):
        x = -.144 + i * .036; t_.append(tube([(x, 0, .004), (x * 1.04, .030, -.030), (x * 1.06, .085, -.052)], [.0058, .0050, .0032], "bois_gris", 6))
    a = (1.56, 5.35, float(sol(1.56, 5.35)) + .060); P.append(Piece("peigne_olives", poser(o + t_, M=appuye(a, (CX0 + .018, 5.38, 1.25), 2.8)), "libre", masse=.7, son="bois", note="peigne pour la cueillette des olives")); return P


@objet((2.40, 10.26, -.30), (4.30, 11.05, .62), (2.55, 9.05, 1.05), (3.35, 10.62, .12), (3.6, 8.9, 2.0), angle=42, expo=.5, fond=("cour_sol", "cour_mur_axxam", "cour_mur_nord"))
def brouette():
    """Mason's barrow: pressed tray lined with old cement, tube frame, solid tyre gone flat on one side."""
    m, f = "tole_verte", "fer_rouille"; o = []; zt = .30
    A = lambda e: [[(x * (1 - 0), y, z) for x, y in q] for z, q in ((.0 + e, rrect(.40 - 2 * e, .52 - 2 * e, .07, 4)), (.06, [(x, y + .01) for x, y in rrect(.47 - 2 * e, .62 - 2 * e, .08, 4)]), (.17, [(x, y + .035) for x, y in rrect(.60 - 2 * e, .80 - 2 * e, .09, 4)]), (.185, [(x, y + .037) for x, y in rrect(.625 - 2 * e * .2, .825 - 2 * e * .2, .10, 4)]))]
    b1, b2 = A(0), A(.0022); o.append(loft(b1, m, (True, False), 40)); q = loft(b2, "ciment_use", (True, False), 40); q.data.flip_normals(); o.append(q); rim = b1[-1]; o.append(tube([(x, y, .186) for _, (x, y, z) in enumerate(rim)] + [(*rim[0][:2], .186)], .0062, m, 7))
    cr = nappe("croute", lambda x, y: .006 + .018 * np.maximum(0, bz((x, y), 5, 3) + .35 + ((y / .26) ** 2 + (x / .20) ** 2) * .4) + .004 * bz((x, y), 22, 5), lignes(-.185, .185, .03), lignes(-.245, .245, .03), "ciment_use", None, 420); o.append(cr)
    for v in [v for q in o for v in q.data.vertices]:
        v.co.z += zt
    for s in (-1, 1):                                                          # one bent tube each side: handle, runner, fork
        P_ = [(s * .275, -.86, .335), (s * .270, -.62, .318), (s * .235, -.32, .285), (s * .195, -.10, .283), (s * .150, .22, .283), (s * .080, .50, .235), (s * .060, .64, .195)]; o += [tube(spline(P_, 5), .0145, m, 10), tube(spline([(s * .275, -.875, .336), (s * .274, -.80, .332), (s * .272, -.73, .326)], 3), .0185, "caoutchouc", 12)]; boxuv(o[-1])
        o += [tube(spline([(s * .215, -.22, .276), (s * .240, -.26, .12), (s * .245, -.27, .012), (s * .238, -.21, .004), (s * .215, -.06, .03), (s * .190, -.02, .272)], 4), .0115, m, 9)]; o.append(box((.030, .050, .005), (s * .058, .655, .190), m, bev=.001))
    o.append(tube([(-.242, -.262, .10), (.242, -.262, .10)], .0085, m, 8)); o.append(tube([(-.078, .655, .190), (.078, .655, .190)], .0085, f, 8))
    roue = [tour(arrondi([(.120, -.026), (.165, -.034), (.186, -.022), (.190, 0), (.186, .022), (.165, .034), (.120, .026)], .012, 3), "caoutchouc", 30, (0, .655, .190), (0, PI / 2, 0)), tour(arrondi([(.018, -.026), (.030, -.022), (.060, -.008), (.105, -.012), (.124, -.027), (.128, -.027), (.128, .027), (.124, .027), (.105, .012), (.060, .008), (.030, .022), (.018, .026)], .004, 2), m, 24, (0, .655, .190), (0, PI / 2, 0))]
    K = Tr(3.36, 10.64, float(sol(3.2, 10.6)) - .002) @ Rz(-PI / 2 + .07); g = K @ Vector((0, .655, .190)); return [Piece("brouette", poser(o, M=K), "libre", masse=16, son="métal", note="croûte de ciment au fond", contact=("brouette_roue",)), Piece("brouette_roue", poser(roue, M=K), "ouvrant", tuple(g), tuple(K.to_3x3() @ Vector((1, 0, 0))), 360, masse=2, son="caoutchouc", note="tourne sans fin ; solidaire de la brouette", contact=("brouette",))]


# ------------------------------------------------------------------ baskets, cans
def olives(P, graine, k=1.0):
    """Olives at the given places, each one a small low solid."""
    r = random.Random(graine); o = []
    for p in P:
        q = tour([(0, -.0112), (.0062, -.0082), (.0082, 0), (.0058, .0085), (0, .0112)], "olive_noire", 5); boxuv(q); lisser(q, 80); q.data.transform(Tr(p) @ Rz(r.uniform(0, 6)) @ Rx(r.uniform(.8, 2.2)) @ Matrix.Scale(k * r.uniform(.85, 1.12), 4)); o.append(q)
    return o


def panier(r0, r1, h, graine):
    """Basket of plaited esparto, soft: its rim wanders, two rope handles."""
    n = 40; A = []; T = SIZE["alfa_tresse"]
    for z, q, e in ((0, .0, 0), (0, r0 * .6, 0), (.004, r0 * .96, 0), (.03, r0 * 1.03, 0), (h * .35, r0 + (r1 - r0) * .55, 0), (h * .7, r0 + (r1 - r0) * .85, 0), (h, r1, 0), (h + .004, r1 - .005, 1), (h * .7, r0 + (r1 - r0) * .85 - .008, 1), (h * .35, r0 + (r1 - r0) * .55 - .008, 1), (.03, r0 * 1.03 - .009, 1), (.012, r0 * .9, 1), (.012, 0.0, 1)):
        q = max(q, .0005); A.append([(q * math.cos(a) * (1 + .05 * z / h * math.sin(2 * a + graine)), q * math.sin(a) * (1 + .05 * z / h * math.sin(2 * a + graine)), z + .014 * (z / h) ** 2 * math.sin(3 * a + graine * 2)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]])
    o = loft(A, "alfa_tresse", (False, False), 60, False); o = souder(o, 2e-4); out = [o]; out.append(tube([tuple(p) for p in A[6]] + [tuple(A[6][0])], .0065, "corde_alfa", 6))
    for s in (0, PI):
        a0, a1 = s - .42, s + .42; p0, p1 = Vector(A[6][round(a0 / (2 * PI) * n) % n]), Vector(A[6][round(a1 / (2 * PI) * n) % n]); m = (p0 + p1) / 2; e = Vector((m.x, m.y, 0)).normalized(); out.append(tube(spline([p0 - Vector((0, 0, .05)), p0 + Vector((0, 0, .012)), m + e * .045 + Vector((0, 0, .062 if s else -.035)), p1 + Vector((0, 0, .012)), p1 - Vector((0, 0, .05))], 5), .0075, "corde_alfa", 7))
    return out


@objet((CX0 - .01, 7.05, -.30), (2.36, 7.98, .42), (3.05, 6.55, .95), (1.74, 7.50, .02), (2.9, 8.1, 1.5), angle=40, expo=.5, fond=("cour_sol", "cour_mur_ouest"))
def paniers_olives():
    """The harvest stopped short: a full basket, another one knocked over, its olives rolled out and trodden on."""
    r = random.Random(36); x, y = 1.60, 7.72; z = float(sol(x, y)) - .002; h = .30; pl = []; dome = lambda u, v: .225 + .055 * max(0, 1 - (u * u + v * v) / .185 ** 2)
    for i in range(400):
        a, q = r.uniform(0, 6.28), .178 * math.sqrt(r.random()); u, v = q * math.cos(a), q * math.sin(a)
        if all((u - s) ** 2 + (v - t) ** 2 > .0162 ** 2 for s, t, _ in pl):
            pl.append((u, v, dome(u, v) + .004))
    lit = make("lit", [(.186 * k * math.cos(a), .186 * k * math.sin(a), dome(.186 * k * math.cos(a), .186 * k * math.sin(a)) - .006) for k in (0.001, .35, .7, 1) for a in np.linspace(0, 2 * PI, 17)[:-1]], [(j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i)[::-1] for j in range(3) for i in range(16)], "olive_noire", True); boxuv(lit); M = Tr(x, y, z) @ Rz(.4)
    P = [Piece("panier_olives", poser(panier(.165, .215, h, 1) + [lit] + olives(pl, 2), M=M), "libre", masse=9, son="vannerie", note="plein")]
    x2, y2 = 1.78, 7.34; M2 = Tr(x2, y2, float(sol(x2, y2)) + .196) @ Rz(-.55) @ Ry(PI / 2 - .13) @ Tr(0, 0, -.05); P.append(Piece("panier_renverse", poser(panier(.155, .200, .28, 2), M=M2), "libre", masse=1.2, son="vannerie", note="renversé")); q = []
    d = (M2.to_3x3() @ Vector((0, 0, 1))); d = Vector((d.x, d.y, 0)).normalized(); c = Vector((x2, y2, 0)) + d * .20; t = Vector((-d.y, d.x, 0))
    while len(q) < 95:
        k = abs(r.gauss(0, .13)); p = c + d * k + t * r.gauss(0, .045 + k * .45); g = float(sol(p.x, p.y))
        if CX0 + .05 < p.x < 2.33 and 7.08 < p.y < 7.95 and all((p.x - s.x) ** 2 + (p.y - s.y) ** 2 > .0165 ** 2 for s in q):
            p.z = g + .0075; q.append(p)
    P.append(Piece("olives_renversees", olives(q, 5), son="", note="roulent sous le pied")); return P


def bidon(graine):
    """Twenty-litre can: pressed cross on the flanks, three handles, cam cap."""
    f = lambda x, y, z: rbox(x, y, z, (0, 0, .225), (.172, .0815, .205), .036)
    def g(x, y, z):
        d = f(x, y, z); s = np.minimum(np.abs((z - .235) - x * 1.02), np.abs((z - .235) + x * 1.02)) * .70; k = np.clip(1 - (s - .010) / .012, 0, 1) * (np.maximum(np.abs(x) / .138, np.abs(z - .235) / .148) < 1); return d + .0055 * k * k * (3 - 2 * k) + .0012 * bruit(x + graine, y, z, 13) + .010 * np.exp(-((x - .08) ** 2 + (z - .12) ** 2) / .0022) * (y < 0) * (graine % 2)
    m = "tole_verte"; o = [solide(g, (-.175, -.085, .018), (.175, .085, .432), .0062, m, 1500, "bidon"), tube([(-.137, 0, .0225), (-.05, 0, .0195), (.05, 0, .0195), (.137, 0, .0225)], .004, m, 6)]
    for y in (-.050, 0, .050):
        o.append(tube(spline([(-.092, y, .428), (-.088, y, .462), (-.062, y, .472), (.034, y, .472), (.058, y, .462), (.062, y, .428)], 4), .0078, m, 8))
    o += [tour(arrondi([(.026, 0), (.027, .030), (.031, .032), (.031, .046), (0, .050)], .003, 2), m, 18, (.118, 0, .424), (0, .42, 0)), box((.012, .046, .008), (.150, 0, .470), "fer_rouille", (0, .42, 0), .001)]; return o


@objet((1.36, 9.14, -.30), (2.12, 9.92, .42), (3.35, 8.95, .95), (1.72, 9.52, .06), (3.0, 10.3, 1.5), angle=30, expo=.5, fond=("cour_sol", "cour_mur_ouest", "cour_mur_axxam", "tuyaux_cour"))
def jerrycans():
    """Two cans, from the years when the water came one day out of three."""
    P = []
    for i, (x, y, a, b) in enumerate(((1.60, 9.42, .35, 0), (1.80, 9.70, -1.05, .055))):
        P.append(Piece("jerrycan_%d" % (i + 1), poser(bidon(i), M=Tr(x, y, float(sol(x, y)) - .012) @ Rz(a) @ Rx(b * .4)), "libre", masse=(18.5, 4.2)[i], son="métal creux", note=("presque plein d'eau", "vide")[i]))
    return P


# ------------------------------------------------------------------ along the house: washroom door, lamp, gas, blocks, steps
_TER = []


def haut(x, y):
    """Height of what one walks on, the cement walk included; and its normal."""
    from mathutils.bvhtree import BVHTree
    if not _TER:
        for o in charger("cour", ("cour_sol", "cour_trottoir")):
            _TER.append(BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])); bpy.data.objects.remove(o)
    h = [q for q in (b.ray_cast(Vector((x, y, .60)), Vector((0, 0, -1)), 2) for b in _TER) if q[0] is not None]; q = max(h, key=lambda k: k[0].z); return q[0].z, q[1]


@objet((PORTE_S[0] - .10, 3.58, -.10), (PORTE_S[1] + .10, CY0 + .12, 2.10), (4.75, 6.35, 1.40), (5.95, 3.9, 1.02), (4.9, 5.2, 2.2), haut=True, angle=30, expo=.5, fond=("cour_sol", "cour_mur_sud", "cour_trottoir"))
def porte_salle_eau():
    """Plank door of the washroom: five boards under flaking blue paint, a lozenge cut out to let the steam go, the foot of the boards rotted."""
    x0, x1, h = PORTE_S; b = "bois_bleu"; r = random.Random(61); o = []; ye = CY0 - .004; ep = .070
    for x in (x0 + .026, x1 - .026):
        o.append(planche((x, ye - ep / 2, -.02), (x, ye - ep / 2, h - .002), .052, ep, int(x * 100), (0, 1, 0), b, 8, .05))
    o.append(planche((x0 + .050, ye - ep / 2, h - .028), (x1 - .050, ye - ep / 2, h - .028), .052, ep, 77, (0, 1, 0), b, 5, .05)); o.append(solide(lambda x, y, z: rbox(x, y, z, ((x0 + x1) / 2, 3.775, -.030), ((x1 - x0) / 2 - .001, .170, .040), .008) + .008 * np.exp(-((x - (x0 + x1) / 2) / .2) ** 2) * (z > -.03) + .0012 * bruit(x, y, z, 24), (x0, 3.60, -.075), (x1, 3.95, .016), .010, "ciment_use", 700, "seuil"))
    o += poser([tube([(0, 0, 0), (0, 0, .030)], .0035, "fer_rouille", 7), tube(spline([(0, 0, .030), (.006, 0, .036), (.014, 0, .030), (.014, 0, .018), (.006, 0, .013)], 4), .0032, "fer_rouille", 7)], M=Tr(x1 - .026, ye - .004, 1.12) @ Rx(-PI / 2)); P = [Piece("encadrement_salle_eau", o, son="bois", note="dormant et seuil ; la salle d'eau vient ensuite")]
    a0, a1, z0, z1 = x0 + .058, x1 - .058, .045, h - .062; W = (a1 - a0) / 5; H_ = z1 - z0; e = .024; q = []; zl = 1.60 - z0      # the leaf in its own plane: u across, v up
    for i in range(5):
        u0, u1 = i * W + .0010, (i + 1) * W - .0010; t = r.uniform(0, 6); bas = [(u0 + (u1 - u0) * k / 22, max(0, (.012, .020, .004, .062, .026)[i] * (.6 + .9 * noise.noise(Vector((k * .16, i * 3.1, t)))) + (.004 + .012 * (i in (1, 3))) * abs(noise.noise(Vector((k * .9, i * 5.3, t)))))) for k in range(23)]; c = bas + [(u1, H_), (u0, H_)]; T = [c]
        if i == 2:
            m = (u0 + u1) / 2; T.append([(m, zl - .075), (m - .036, zl), (m, zl + .075), (m + .036, zl)])
        w = plaque(T, e, .0032, b); w.data.transform(Tr(r.uniform(-1, 1) * .0004, 0, r.uniform(-.0012, .0012))); q.append(w)
    M = Matrix(((-1, 0, 0, a1), (0, 0, 1, ye - .006 - e / 2), (0, 1, 0, z0), (0, 0, 0, 1))); poser(q, M=M); yi = ye - .006 - e - .0125
    for z in (.33, 1.72):
        q.append(planche((a0 + .012, yi, z), (a1 - .012, yi, z), .095, .024, int(z * 50), (0, -1, 0), b, 5, .15))
    q.append(planche((a1 - .05, yi, .395), (a0 + .05, yi, 1.655), .085, .023, 91, (0, -1, 0), b, 7, .15)); yo = ye - .006
    for z in (.33, 1.72):                                                      # strap hinges, forged
        L = .40; pr = [(0, -.022), (.05, -.020), (L - .05, -.011), (L - .030, -.018), (L - .010, -.012), (L, 0), (L - .010, .012), (L - .030, .018), (L - .05, .011), (.05, .020), (0, .022)]; k = plaque([pr], .0044, .0010, "fer_rouille"); q += poser([k] + [v for u in (.045, .16, .29) for v in (tour(arrondi([(0, .0052), (.0062, .0040), (.0070, .0010), (0, .0010)], .001, 1), "fer_rouille", 9, (u, .004 * math.sin(u * 40), .0012)),)], M=Matrix(((1, 0, 0, a0 - .004), (0, 0, -1, yo + .0022), (0, 1, 0, z), (0, 0, 0, 1))) @ Matrix.Rotation(PI, 4, "X")); q.append(tour([(0, -.024), (.0085, -.024), (.0085, .024), (0, .024)], "fer_rouille", 12, (a0 - .008, yo + .004, z)))
    q += [box((.052, .003, .105), (a1 - .075, yo + .0015, 1.02), "fer_rouille", bev=.0008), tube([(a1 - .075 + .027 * math.sin(t), yo + .012 + .004 * math.cos(t), .985 + .031 * math.cos(t)) for t in np.linspace(0, 2 * PI, 19)], .0046, "fer_rouille", 8, cap=False), tour([(0, 0), (.0075, 0), (.0070, .012), (0, .014)], "fer_rouille", 9, (a1 - .075, yo, 1.018), (-PI / 2, 0, 0))]
    q += [tour([(0, 0), (.0045, 0), (.0045, .007), (0, .007)], "fer_rouille", 8, (a1 - .020, yo, 1.12), (-PI / 2, 0, 0)), tube(spline([(a1 - .020, yo + .006, 1.12), (a1 - .012, yo + .010, 1.075), (a1 - .010, yo + .009, 1.03), (a1 - .017, yo + .008, 1.012)], 5), .0026, "fer_rouille", 7)]
    P.append(Piece("porte_salle_eau", q, "ouvrant", (a0 - .008, yo + .004, z0), (0, 0, 1), 105, masse=13, son="bois", note="s'ouvre vers la cour ; fermée au crochet, de l'extérieur", contact=("encadrement_salle_eau",))); return P


@objet((1.55, CY0 - .04, 2.22), (2.14, CY0 + .17, 2.66), (2.9, 5.55, 1.75), (1.92, 3.95, 2.40), (3.3, 5.2, 2.2), angle=22, expo=.5, fond=("cour_mur_sud", "toit_terrasse"))
def applique_cour():
    """Round bulkhead lamp over the kitchen door: cast rim, glass, wire guard with one bar pushed in, its lead tube."""
    m, f = "alu", "fer_rouille"; M = Matrix(((-1, 0, 0, 1.95), (0, 0, 1, CY0 - .003), (0, 1, 0, 2.42), (0, 0, 0, 1))); o = [tour(arrondi([(0, 0), (.098, 0), (.098, .010), (.090, .034), (.090, .046), (.078, .046), (.078, .020), (0, .020)], [0, .002, .003, .004, .003, .003, .003, 0], 3), m, 40)]
    o.append(tour([(0, .020), (.017, .020), (.017, .046), (.012, .050), (0, .050)], "porcelaine", 16)); g = [tube([(.086 * math.cos(a), .086 * math.sin(a), .052) for a in np.linspace(0, 2 * PI, 37)], .0036, m, 7, cap=False)]
    for a, k in ((0, 0), (PI / 3, .014), (2 * PI / 3, 0)):                     # bars of the guard
        pr = [(-.086, .052), (-.072, .086), (-.040, .110 - k), (0, .117 - k * 1.6), (.040, .110 - k), (.072, .086), (.086, .052)]; g.append(tube(spline([(x * math.cos(a), x * math.sin(a), z + .001 * a) for x, z in pr], 3), .0030, m, 7))
    g.append(tube([(.050 * math.cos(a), .050 * math.sin(a), .104) for a in np.linspace(0, 2 * PI, 25)], .0026, m, 6, cap=False)); o += g
    for a in (.52, 2.62, 4.71):
        o += [box((.022, .016, .010), (.094 * math.cos(a), .094 * math.sin(a), .046), m, (0, 0, a), .002, 1)] + vis((.098 * math.cos(a), .098 * math.sin(a), .051), (0, 0, 1), .0034, f, .6)
    o += [tube(spline([(.094, 0, .016), (.115, 0, .015), (.20, .004, .012), (.30, .010, .012), (.345, .012, .008), (.360, .012, -.020)], 4), .0062, "plastique_gris_use", 9), tour(arrondi([(.006, .000), (.016, .000), (.016, .005), (.006, .009)], .002, 1), "ciment_use", 12, (.356, .012, 0))]
    for x in (.17, .29):
        o.append(tube([(x, -.013, .002), (x, -.009, .010), (x, .005, .0205), (x, .018, .010), (x, .022, .002)], .0018, f, 6))
    v = [tour(arrondi([(.076, .030), (.076, .046), (.070, .078), (.040, .100), (0, .106)], [0, .008, .02, .03, 0], 4), "verre", 32)]; amp = [tour(prof([(0, .098), (.012, .095), (.022, .082), (.022, .070), (.013, .055), (.011, .049), (0, .049)], 3), "ampoule", 18)]
    return [Piece("applique_cour", poser(o, M=M), son="métal", note="s'allume quand le courant revient ; la seule lampe de la cour"), Piece("applique_cour_verre", poser(v, M=M), son="verre", note="verre seul"), Piece("applique_cour_ampoule", poser(amp, M=M), son="verre", note="lumière au centre de l'ampoule")]


@objet((4.62, 3.90, -.16), (5.10, 4.42, .56), (4.0, 5.75, .95), (4.86, 4.16, .22), (3.9, 5.2, 1.9), angle=26, expo=.5, fond=("cour_mur_sud", "cour_trottoir", "cour_sol"))
def bouteille_gaz_pleine():
    """The full bottle, delivered and never brought in: seal still on the valve, the delivery man's chalk mark."""
    x, y = 4.86, 4.155; z = haut(x, y)[0] - .0035; o = corps_gaz(); o += [tour(arrondi([(.0200, .505), (.0215, .505), (.0215, .548), (0, .552)], [0, .001, .005, 0], 2), "plastique_rouge", 20), tube(spline([(.0215, 0, .512), (.034, .006, .520), (.044, .004, .508), (.040, -.004, .497)], 4), .0014, "plastique_rouge", 5)]
    return [Piece("bouteille_gaz_pleine", poser(o, M=Tr(x, y, z) @ Rz(3.75)), "libre", (x, y, z), masse=26, son="métal plein", note="à porter dans la cuisine, à la place de la vide ; le plombage rouge s'arrache")]


def parpaing(graine, casse=False):
    """Hollow concrete block, 40 x 20 x 20, its two cells open at both ends."""
    def f(x, y, z):
        d = rbox(x, y, z, (0, 0, 0), (.198, .098, .095), .0035) + .0011 * bruit(x + graine, y, z, 22) + .0007 * bruit(x, y + graine, z, 80) + .010 * np.clip(bruit(x + 2 * graine, y, z, 11) - .42, 0, 1)
        for s in (-1, 1):
            d = scut(d, rbox(x, y, z, (s * .0935, 0, 0), (.0745 - .06 * (z + .1) * .2, .0635, .2), .014), .0025)
        return np.maximum(d, x * .95 + .22 * z + .035 * bruit(x, y + graine, z, 14) - .02) if casse else d
    return solide(f, (-.205, -.105, -.102), (.205, .105, .102), .0062, "bloc_ciment", 1250, "parpaing")


@objet((6.28, 3.88, -.20), (CX1 + .02, 4.86, .60), (4.95, 5.9, 1.15), (6.82, 4.32, .12), (5.0, 5.3, 2.0), angle=30, expo=.5, fond=("cour_mur_sud", "cour_mur_est", "cour_trottoir", "cour_sol"))
def tas_parpaings():
    """Blocks left from the building of the kitchen, and two bags of cement the rain has turned to stone."""
    r = random.Random(23); o = []; X = 7.115; zb = haut(7.05, 4.4)[0]; n = 0
    for y, k, a in ((4.115, 0, .02), (4.535, 0, -.03), (4.13, 1, -.05), (4.545, 1, .04), (4.30, 2, .16)):
        n += 1; o += poser([parpaing(n)], M=Tr(X - .012 * k - r.uniform(0, .02), y, zb + .096 + .1915 * k) @ Rz(PI / 2 + a))
    P = [Piece("tas_parpaings", o, son="ciment", note="empilement ; la trémie du bas peut cacher un objet")]; h, _ = haut(6.42, 4.10); P.append(Piece("parpaing_casse", poser([parpaing(9, True)], M=Tr(6.46, 4.08, h + .096) @ Rz(2.4)), "libre", masse=7, son="ciment", note="on peut le pousser")); sacs = []
    for i, (x, y, dz, a) in enumerate(((6.77, 4.33, 0, .12), (6.75, 4.36, .118, -.20))):
        def f(X, Y, Z, i=i):
            e = np.clip(1 - (np.abs(X) / .325) ** 4, 0, 1); d = rbox(X, Y, Z, (0, 0, 0), (.305, .200, .022 + .040 * e), .020); return d + .010 * bruit(X * 1.3 + i * 5, Y, Z, 7) + .0035 * bruit(X + i, Y, Z * 2, 26) + .003 * np.sin(X * 60 + 2 * np.sin(Y * 9)) * np.exp(-((np.abs(X) - .27) / .05) ** 2)
        s = solide(f, (-.33, -.225, -.080), (.33, .225, .085), .0105, "sac_papier", 1500, "sac"); boxuv(s); k_ = SIZE["sac_papier"]; lay = s.data.uv_layers.active.data
        for p in s.data.polygons:                                              # the print in the middle of the bag, carried round the edges by the paper: never seen in a mirror
            for l in p.loop_indices:
                v = s.data.vertices[s.data.loops[l].vertex_index]; c = v.co; e = max(0, .045 - c.z) if c.z > -.05 else .095; m = max(abs(c.x) / .305, abs(c.y) / .200); w = (abs(c.x) / .305 >= abs(c.y) / .200); lay[l].uv = ((c.x + (math.copysign(e, c.x) if w and m > .85 else 0)) / k_ + .5, (c.y + (math.copysign(e, c.y) if not w and m > .85 else 0)) / k_ + .5)
        g = lambda c, n_, i=i: noise.noise(Vector((c.x * 5 + i * 7, c.y * 5, 3))) > (.10 if i else .30) and c.z > -.03; repeindre(s, "ciment_use", g); s.data.transform(Tr(x, y, haut(x, y)[0] + .066 + dz) @ Rz(a + PI / 2 * 0)); sacs.append(s)
    P.append(Piece("sacs_ciment", sacs, son="ciment", note="durcis par la pluie : une seule masse")); return P


# ------------------------------------------------------------------ the dog, the grass, the steps
def arbre():
    from mathutils.bvhtree import BVHTree
    o = charger("cour", ("figuier",))[0]; b = BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]); bpy.data.objects.remove(o); return b


@objet((2.75, 8.75, -.30), (5.30, 10.70, .62), (2.40, 8.70, .95), (3.95, 9.66, .16), (2.2, 10.0, 1.9), angle=52, expo=.5, fond=("cour_sol", "figuier", "cour_mur_nord", "cour_mur_est", "cour_mur_axxam"))
def chaine_chien():
    """Dog chain fastened to the fig tree, pulled out to its full length towards the house. At the end the collar, still buckled."""
    B_ = arbre(); c = Vector((AR[0], AR[1], float(sol(*AR)) + .60)); T_ = []
    def z(x, y):
        """Ground, or the root lying across the way."""
        q = B_.ray_cast(Vector((x, y, c.z - .25)), Vector((0, 0, -1)), 1.0)[0]; h = float(sol(x, y)); return max(h, q.z) if q else h
    for a in np.linspace(0, 2 * PI, 91)[:-1]:                                  # pulled tight round the trunk: it bridges the hollows
        h = c.z + .05 * math.sin(a + 2.3); d = Vector((math.cos(a), math.sin(a), 0)); q = B_.ray_cast(Vector((c.x, c.y, h)) + d * .85, -d, .85)[0]
        if q:
            T_.append((q.x + d.x * .010, q.y + d.y * .010))
    H_ = []
    for p in sorted(T_) + sorted(T_)[::-1]:                                    # convex outline
        while len(H_) > 1 and (H_[-1][0] - H_[-2][0]) * (p[1] - H_[-2][1]) - (H_[-1][1] - H_[-2][1]) * (p[0] - H_[-2][0]) <= 0:
            H_.pop()
        H_.append(p)
    zt = lambda x, y: c.z + .05 * math.sin(math.atan2(y - c.y, x - c.x) + 2.3); i0 = min(range(len(H_) - 1), key=lambda i: math.hypot(H_[i][0] - 3.9, H_[i][1] - 9.62)); H_ = H_[:-1]; H_ = H_[i0:] + H_[:i0 + 1]; tour_ = [(x, y, zt(x, y)) for x, y in H_]; e = Vector(tour_[-1]); u = Vector((3.86 - e.x, 9.60 - e.y, 0)).normalized()
    ch = [tuple(e + u * .012 - Vector((0, 0, .02))), tuple(e + u * .05 - Vector((0, 0, .20))), tuple(e + u * .11 - Vector((0, 0, .40)))]; k = e + u * .20; ch += [(k.x, k.y, z(k.x, k.y) + .010)]; f = [(3.86, 9.66), (3.74, 9.44), (3.50, 9.40), (3.30, 9.28), (3.16, 9.22)]; f = [(k.x + (f[0][0] - k.x) * t, k.y + (f[0][1] - k.y) * t + .04 * math.sin(t * 6)) for t in (.3, .65)] + f; ch += [(x, y, z(x, y) + .009) for x, y in f]
    o = maillons(tour_, .0046, .052) + maillons(spline(ch, 4), .0046, .052); P = [Piece("chaine_chien", o, son="chaîne", note="nouée au figuier, tendue vers la maison ; physique de chaîne possible")]
    x, y = 3.085, 9.165; h = z(x, y); a0 = np.linspace(0, 2 * PI, 27); anneau = [(.066 * math.cos(a) * (1 + .10 * math.cos(2 * a)), .066 * math.sin(a), 0) for a in a0]; V, U = [], []; T = SIZE["cuir_use"]; pro = [(-.0016, -.0125), (.0016, -.0125), (.0021, 0), (.0016, .0125), (-.0016, .0125), (-.0021, 0)]
    A = [[tuple(Vector(p) * (1 + e / .066) + Vector((0, 0, t + .0135))) for e, t in pro] for p in anneau[:-1]]; q = [loft(A + [A[0]], "cuir_use", deg=50)]; q += [box((.004, .034, .003), (.0745, 0, .0290), "chrome", bev=.0008), box((.004, .034, .003), (.0745, 0, -.0020 + .0135 * .0 + .0005), "chrome", bev=.0008), box((.0035, .003, .031), (.0750, .0165, .0135), "chrome", bev=.0008), box((.0035, .003, .031), (.0750, -.0165, .0135), "chrome", bev=.0008), tube([(.0765, -.016, .0135), (.0780, .006, .0135)], .0014, "chrome", 6), tube([(-.079 - .011 * math.sin(t), .0, .0135 + .011 * math.cos(t)) for t in np.linspace(0, 2 * PI, 15)], .0018, "chrome", 6, cap=False)]
    for i in range(8):
        a = .7 + i * .62; q.append(tour(prof([(0, .0030), (.0024, .0022), (.0032, 0)], 2), "laiton", 8, (.0685 * math.cos(a) * (1 + .10 * math.cos(2 * a)), .0685 * math.sin(a), .0135), (0, PI / 2, 0)))
        q[-1].data.transform(Matrix.Identity(4))
    P.append(Piece("collier_chien", poser(q, M=Tr(x, y, h + .001) @ Rz(.55) @ Rx(.10)), "libre", masse=.08, son="cuir", note="bouclé, et vide : la bête n'a pas été détachée")); return P


@objet((CX0 - .02, 3.95, -.36), (CX1 + .02, CY1 + .06, .40), (5.75, 8.95, .66), (6.55, 10.95, .02), (5.2, 8.4, 1.8), angle=44, expo=.5, fond=("cour_sol", "cour_mur_nord", "cour_mur_est", "cour_mur_ouest", "cour_mur_axxam", "puits", "figuier"))
def herbes_cour():
    """Dead grass where nobody treads: foot of the walls, round the well, along the edge of the walk."""
    r = random.Random(9); f = Feuillage("plantes_sauvages"); n = 0
    def touffe(x, y, h, c, pen=.0, dx=0, dy=0):
        """Two crossed cards; near a wall they lean away from it and stay on this side."""
        a = r.uniform(0, 3.14)
        for k in range(2):
            M = Tr(x, y, float(sol(x, y)) - .014) @ Matrix.Rotation(pen, 4, Vector((-dy, dx, 0)) if dx or dy else Vector((1, 0, 0))) @ Rz(a + k * PI / 2) @ Rx(PI / 2) @ Matrix.Diagonal((r.uniform(.9, 1.35), 1, 1, 1)); m = len(f.V); f.feuille(M, c, h, .10, .10, n=2 if h > .24 else 1)
            for q in range(m, len(f.V)):
                p = f.V[q]; f.V[q] = (min(max(p[0], CX0 + .012), CX1 - .012), min(p[1], CY1 - .004 - .02 * (p[0] > XA)), p[2])
    libre = lambda x, y: not (CX1 - .5 < x and PORTAIL[0] - .1 < y < PORTAIL[1] + .1) and not (x > 6.7 and y < 6.6) and not (x < 2.15 and 8.05 < y < 9.05) and not (5.2 < x < 6.95 and y > 10.2) and not (1.6 < x < 2.6 and y > 10.7)
    for _ in range(330):                                                       # at the foot of the walls: thick, a few nettles where it is damp
        t = abs(r.gauss(0, .11)) + .05; x, y, dx, dy = ((CX1 - t, r.uniform(6.7, 10.9), -1, 0), (r.uniform(3.8, 7.1), CY1 - t, 0, -1), (CX0 + t, r.uniform(5.5, 10.8), 1, 0), (r.uniform(1.4, 3.6), CY1 - .06 - t, 0, -1))[r.randrange(4)]; k = bruit(np.array([x]), np.array([y]), np.array([5.0]), 1.1)[0]
        if libre(x, y) and k > -.22:
            o = r.random() < .16 and k > .10; touffe(x, y, r.uniform(.22, .46) if o else r.uniform(.12, .38) * (1.25 if k > .2 else .9), 1 if o else 0, r.uniform(.05, .30), dx, dy)
    for i in range(46):                                                        # round the well and the tree
        t = r.uniform(0, 6.28); R_, cx, cy = (.74 + abs(r.gauss(0, .06)), PUITS[0], PUITS[1]) if i < 30 else (.40 + abs(r.gauss(0, .12)), AR[0], AR[1]); touffe(cx + R_ * math.cos(t), cy + R_ * math.sin(t), r.uniform(.07, .19), 0, r.uniform(0, .25), math.cos(t), math.sin(t))
    for i in range(60):                                                        # edge of the cement walk
        touffe(r.choice((r.uniform(2.9, 5.2), r.uniform(6.4, 7.1))), 4.89 + abs(r.gauss(0, .035)), r.uniform(.05, .15), 0, r.uniform(0, .3), 0, 1)
    for i in range(70):                                                        # a few in the open
        x, y = r.uniform(1.6, 7.0), r.uniform(5.4, 10.7)
        if libre(x, y) and math.hypot(x - PUITS[0], y - PUITS[1]) > .8 and bruit(np.array([x]), np.array([y]), np.array([9.0]), .8)[0] > .14:
            touffe(x, y, r.uniform(.05, .13), 0)
    return [Piece("herbes_cour", [f.objet("herbes")], son="", note="touffes d'herbe et orties, cartes à deux faces ; sans collision ; vent léger possible")]


@objet((1.50, 3.90, -.30), (5.0, 6.2, .02), (3.35, 6.15, 1.30), (2.45, 4.45, -.08), (3.4, 5.6, 2.2), angle=48, expo=.5, fond=("cour_sol", "cour_trottoir", "cour_mur_sud", "cour_mur_ouest"))
def empreintes_cour():
    """Bare muddy feet, out of the puddle and up to the kitchen door, where they stop, side by side. None goes back."""
    V, F_, U = [], [], []; P = [(4.42, 5.62, 0), (3.72, 5.24, 1), (3.18, 4.72, 0), (2.58, 4.52, 1), (2.04, 4.36, 0), (1.875, 4.11, 1), (2.035, 4.09, 0)]; r = random.Random(4)
    for i, (x, y, g) in enumerate(P):
        a = P[min(i + 1, 5)]; b = P[max(i - 1, 0)] if i < 6 else P[5]; d = Vector((a[0] - b[0], a[1] - b[1])).normalized() if i < 5 else Vector((-.04 if g else .06, -1)).normalized(); an = math.atan2(d.y, d.x) + (.10 if g else -.10) * (i < 5); t = Vector((math.cos(an), math.sin(an), 0)); k = Vector((-t.y, t.x, 0)); m = len(V); W_, L_ = .155, .315; nu, nv = 4, 8      # k: to the left
        for j in range(nv + 1):
            for q in range(nu + 1):
                p = Vector((x, y, 0)) + t * L_ * (j / nv - .5) - k * W_ * (q / nu - .5); V.append((p.x, p.y, haut(p.x, p.y)[0] + .0022)); U.append(((.004 + .492 * q / nu) + .5 * (g == 1), .004 + .992 * j / nv))
        F_ += [(m + j * (nu + 1) + q, m + j * (nu + 1) + q + 1, m + (j + 1) * (nu + 1) + q + 1, m + (j + 1) * (nu + 1) + q) for j in range(nv) for q in range(nu)]
    return [Piece("empreintes_cour", [lisser(maille("pas", V, F_, ["empreintes_boue"], [0] * len(F_), [[U[i] for i in f] for f in F_]), 80)], son="", note="à poser en décalque dans Unreal ; peut n'apparaître qu'après une étape de l'histoire")]


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
