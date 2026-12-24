"""Places to hide in, for Unreal: the slatted cupboard of the corridor, where one watches Teryel go by (clip `passe_cachette`).

usage: objets_cachettes.py [name ...] [--image] [--res=1000x750] [--spp=24]
House space (metres, Z up), like couloir.glb. The gaps between the slats fall every 11.5 cm where her nails expect them: her root goes down the middle of the corridor, clip y = house y - 9.35.
"""
from objets_petits import *
from menuiserie import planche
from maconnerie import maille
import formes

AVANT = set(ATELIER)
formes.FIN = .004
lieu("cachettes")
WOOD.update({"bois_peint", "bois_fume"})
PAS, OY, XF = .115, 9.35, .425                              # pitch of the slats, origin of the clip, outside face
FENTE = lambda k: OY - PAS * k                              # centre of the k-th gap (k = 9 .. 17)


@decor
def couloir(nom, q):
    importer("couloir.glb", lambda c: True)


def latte(y0, y1, z0, z1, x, ep, mat, graine, entailles=(), dos=1):
    """Old board: edges that wander, a little cupped and bowed, its corners worn, bites taken out of the edges. entailles: (z, side, depth, half height)."""
    r = random.Random(graine); n = int((z1 - z0) / .030) + 1; s = SIZE[mat]; V, UV = [], []; du, dv = r.random(), r.random(); w = y1 - y0; pr = [(-1, .30), (-.94, .04), (-.5, 0), (0, 0), (.5, 0), (.94, .04), (1, .30), (1, .72), (.94, .97), (.3, 1), (-.3, 1), (-.94, .97), (-1, .72)]; m = len(pr); N = lambda *q: noise.noise(Vector(q)); arc = r.uniform(-.0035, .0035); creux = r.uniform(.0008, .0028); L = [0]
    for (a, b), (c, d) in zip(pr, pr[1:] + pr[:1]):
        L.append(L[-1] + math.hypot((c - a) * w / 2, (d - b) * ep))
    zs = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
    for z, cote, prof, demi in entailles:                                        # more rows where the edge is broken
        zs += [z + demi * t for t in (-1.05, -.8, -.62, -.45, -.3, -.12, .06, .2, .37, .5, .7, .86, 1.03)]
    zs = sorted(zs)
    for z in zs:
        k = (z - z0) / (z1 - z0); g, d = (.0022 * N(z * 2.1, graine * 3.1, e) + .0009 * N(z * 9, graine * 1.7, e) for e in (0, 8)); fl = arc * 4 * k * (1 - k) + .0010 * N(z * 1.6, graine, 4)
        for ze, cote, prof, demi in entailles:
            t = (z - ze) / demi
            if abs(t) < 1:
                q = prof * (1 - abs(t) ** 2.6) * (1 + .35 * N(z * 70, graine, 2)); g, d = (g + q, d) if cote < 0 else (g, d - q)
        for u, v in pr:
            y = (y0 + y1) / 2 + u * w / 2; y = y + g if u < 0 else y + d if u > 0 else y; bout = min(1, (z - z0) / .010, (z1 - z) / .010); xx = x + dos * (v * ep + fl + creux * (1 - u * u)); V.append((xx, y, z + (.0025 * N(u * 3, graine, z)) * (bout < .5)))
        UV.append([(q / s + du, z / s + dv) for q in L])
    F_, uv = [], []
    for i in range(len(zs) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); F_.append(f if dos > 0 else f[::-1]); q = [UV[i][j], UV[i][j + 1], UV[i + 1][j + 1], UV[i + 1][j]]; uv.append(q if dos > 0 else q[::-1])
    for e in (0, len(zs) - 1):
        f = tuple(e * m + j for j in range(m)); f = f[::-1] if (e == 0) == (dos > 0) else f; F_.append(f); uv.append([((V[q][1]) / s, (V[q][0]) / s + dv) for q in f])
    o = maille("latte", V, F_, [mat], [0] * len(F_), uv); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(38)); return o


def clou(y, z, x, s=-1, r=.0042):
    """Head of a forged nail, not quite round, hammered in a little crooked."""
    g = random.Random(y * 91 + z * 37); return poser([tour([(0, .0016), (r * .55, .0015), (r, .0004), (r * .9, -.0010)], "fer_rouille", 7)], M=Tr(x, y, z) @ Ry(90 * s + g.uniform(-9, 9)) @ Rx(g.uniform(-9, 9)))[0]


def penture(z, y, sens, l=.27):
    """Strap hinge from the blacksmith: eye round the pin, strap that thins out and ends in a split curl."""
    x = XF - .0032; o = []; h0, h1 = .017, .0085; n = 14; V, F_ = [], []
    for i in range(n + 1):
        t = i / n; h = (h0 + (h1 - h0) * t) * (1 + .10 * math.sin(t * 9 + z)); yy = y + sens * (.012 + t * l); b = .0006 * math.sin(t * 13 + z * 5)
        V += [(x + .0030, yy, z - h), (x - .0004 + b, yy, z - h * .93), (x - .0016 + b, yy, z), (x - .0004 + b, yy, z + h * .93), (x + .0030, yy, z + h)]
    for i in range(n):
        for j in range(4):
            a = i * 5 + j; F_.append((a, a + 5, a + 6, a + 1) if sens < 0 else (a, a + 1, a + 6, a + 5))
    F_.append(tuple(range(5))); F_.append(tuple(n * 5 + j for j in range(5))); q = make("penture", V, F_, "fer_rouille"); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); o.append(lisser(boxuv(q), 50))
    for c in (-1, 1):                                                         # the split end
        P = [(x + .0004, y + sens * (.012 + l + .030 * math.sin(a) * (1 - a * .10)), z + c * (.004 + .016 * (1 - math.cos(a)) * (1 - a * .12))) for a in np.linspace(0, 4.1, 13)]; o.append(tube(P, [.0042 - .0024 * i / 12 for i in range(13)], "fer_rouille", 6, flat=.6))
    o += [clou(y + sens * (.012 + l * t), z + dz, x - .0010) for t, dz in ((.16, .004), (.48, -.003), (.80, .002))]; o.append(tube([(x + .001, y, z - .030), (x + .001, y, z + .030)], .0072, "fer_rouille", 10)); o += poser([tour([(0, .009), (.0055, .0065), (.0075, .001), (.006, 0)], "fer_rouille", 10)], M=Tr(x + .001, y, z + .030)); return o


@objet((.38, 7.27, 0), (.95, 8.43, 2.08), (-.72, 6.30, 1.50), (.55, 7.95, .98), lampe=(-.75, 6.75, 2.15), angle=64, expo=.9)
def placard_lattes():
    """Cupboard of the corridor: brooms, coats, whatever one does not want to see. Planed by hand from crates and old doors, painted blue the year of the wedding, open slats so that the damp gets out. From inside one sees the whole corridor in strips."""
    y0, y1, X1, H = 7.300, 8.410, .945, 2.02; r = random.Random(1961); b, f = "bois_peint", "bois_fume"; o = []; yc = (y0 + y1) / 2; D = X1 - XF
    for y in (y0 + .030, y1 - .030):                                           # posts, with worn feet
        for x in (XF + .026, X1 - .024):
            o.append(planche(.046, .054, H - .03, (x, y, (H - .03) / 2), b if x < .6 else f, .0035, .0010))
    for y, s in ((y0 + .010, 1), (y1 - .010, -1)):                              # sides: five boards that shrank
        for i in range(4):
            xa = XF + .050 + i * (D - .098) / 4; xb = xa + (D - .098) / 4 - r.uniform(.0015, .0045); q = latte(xa, xb, .055, H - .055, 0, .015, b, 40 + i + (y > 8) * 7); q.data.transform(Matrix(((0, 1, 0, 0), (s, 0, 0, y), (0, 0, 1, 0), (0, 0, 0, 1)))); q.data.flip_normals() if s > 0 else None; o.append(q)
    for i in range(8):                                                         # back, bare wood
        ya = y0 + .055 + i * (y1 - y0 - .11) / 8; o.append(latte(ya, ya + (y1 - y0 - .11) / 8 - r.uniform(.001, .006), .055, H - .055, X1 - .016, .012, f, 60 + i))
    for i in range(4):                                                         # floor and roof
        xa = XF + .012 + i * (D - .03) / 4; w = (D - .03) / 4 - r.uniform(.001, .004)
        for z, e in ((.080, .018), (H - .040, .016)):
            o.append(planche(w, y1 - y0 - .064, e, (xa + w / 2, yc, z), f, .0014, .0010))
    o += [planche(.030, y1 - y0 - .108, .058, (XF + .022, yc, .058), b, .003, .0010), planche(.030, y1 - y0 - .108, .070, (XF + .022, yc, H - .066), b, .003, .0010)]
    pr = [(0, 0), (.010, .002), (.014, .010), (.024, .017), (.026, .030), (.034, .034), (.034, .044), (0, .046)]; c = [(X1, y0), (XF, y0), (XF, y1), (X1, y1)]; V, F_ = [], []                      # cornice on three sides
    for (x, y), (dx, dy) in zip(c, ((0, -1), (-1, -1), (-1, 1), (0, 1))):
        V += [(x + dx * d, y + dy * d, H - .034 + h) for d, h in pr]
    m = len(pr); F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(3) for j in range(m)] + [tuple(range(m)), tuple(3 * m + j for j in range(m))]; q = make("corniche", V, F_, b); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q.data.set_sharp_from_angle(angle=math.radians(30)); o.append(boxuv(q))
    o.append(planche(.235, y1 - y0 - .070, .016, (X1 - .140, yc, 1.772), f, .0016, .0010)); o += [planche(.200, .022, .034, (X1 - .125, y, 1.746), f, .002, .0006) for y in (y0 + .058, y1 - .058)]      # shelf above the head
    o.append(planche(.018, y1 - y0 - .115, .075, (X1 - .030, yc, 1.585), f, .0025, .0008))                                    # rail with four wooden pegs
    for i in range(4):
        y = yc + (i - 1.5) * .235; a = r.uniform(-.05, .05); o.append(tube([(X1 - .036, y, 1.585), (X1 - .075, y + a * .3, 1.592), (X1 - .108, y + a * .7, 1.606)], [.0085, .0078, .0088], f, 9))
    P = [Piece("placard_lattes", o, "fixe", (0, 0, 0), masse=46, son="bois creux", note="cachette du couloir : 40 cm de profondeur utiles, l'oeil a 1,50 m derriere la cinquieme fente ; matieres deja livrees")]
    E = {4: ((1.470, 1, .016, .075), (.62, 1, .010, .05)), 5: ((1.485, -1, .014, .060), (1.16, 1, .008, .05)), 1: ((.36, -1, .012, .09),), 7: ((1.72, 1, .012, .06), (.21, -1, .014, .08)), 2: ((.95, 1, .008, .04),)}
    for n, k0, yh, sens in (("g", 9, FENTE(9) + .0095 + .0, -1), ("d", 13, FENTE(17) - .0095, 1)):          # g: hinged at the far end, d: at the near end
        o = []; ys = []
        for i in range(4):
            ya, yb = FENTE(k0 + i + 1) + .0125, FENTE(k0 + i) - .0125; ya -= .010 if (n, i) == ("d", 3) else 0; yb += .010 if (n, i) == ("g", 0) else 0; o.append(latte(ya, yb, .096 + r.uniform(-.003, .003), 1.912 + r.uniform(-.004, .003), XF, .017, b, 80 + k0 + i, E.get(i + (4 if n == "d" else 0), ()))); ys.append((ya, yb))
        a, c = min(q[0] for q in ys), max(q[1] for q in ys); xl = XF + .0180
        for z in (.285, 1.010, 1.795):                                         # ledges inside, nails driven through and bent over
            o.append(planche(.020, c - a - .012, .088, (xl + .010, (a + c) / 2, z), f, .0030, .0010))
            for ya, yb in ys:
                for dz in (-.022, .024):
                    y = (ya + yb) / 2 + r.uniform(-.018, .018); o.append(clou(y, z + dz, XF - .0002)); g = r.uniform(0, 6.28); o.append(tube([(xl + .0195, y, z + dz), (xl + .0225, y + .003 * math.cos(g), z + dz + .003 * math.sin(g)), (xl + .0215, y + .013 * math.cos(g), z + dz + .013 * math.sin(g))], [.0016, .0016, .0008], "fer_rouille", 5))
        for zb, zh in ((.330, .965), (1.056, 1.750)):                              # braces from the hinge up
            if zb > 1:
                continue                                                         # the upper half stays open: that is where one looks
            p, q = (c, a) if sens < 0 else (a, c); L = math.hypot(q - p, zh - zb); t = planche(.018, .070, L - .05, (0, 0, 0), f, .003, .0010); t.data.transform(Tr(xl + .009, (p + q) / 2 + (.012 if q < p else -.012), (zb + zh) / 2) @ Rx(-math.degrees(math.atan2(q - p, zh - zb)))); o.append(t)
        for z in (.285, 1.795):
            o += penture(z, yh, sens)
        if n == "d":
            y = FENTE(13) - .040; o += [clou(y, 1.055, XF - .001, r=.006), tube([(XF - .006 - .004 * math.sin(a), y + .0215 * math.sin(a), 1.052 - .0215 + .0215 * math.cos(a)) for a in np.linspace(0, 2 * PI, 22)], .0030, "fer_rouille", 7), tube([(XF + .002, y, 1.055), (XF - .008, y, 1.0555), (XF - .0095, y, 1.051), (XF - .006, y, 1.049)], .0026, "fer_rouille", 6)]
            xi = xl + .0205; o += [tube([(xi - .002, FENTE(13) - .058, 1.012), (xi + .008, FENTE(13) - .058, 1.012), (xi + .0125, FENTE(13) - .058, 1.0165), (xi + .008, FENTE(13) - .058, 1.021), (xi + .003, FENTE(13) - .058, 1.0195)], .0020, "fer_rouille", 6)]
        else:
            xi = xl + .0205; o += [tube([(xi - .002, FENTE(13) + .050, 1.012), (xi + .007, FENTE(13) + .050, 1.012), (xi + .0115, FENTE(13) + .050, 1.0165), (xi + .007, FENTE(13) + .050, 1.021), (xi - .002, FENTE(13) + .050, 1.021)], .0021, "fer_rouille", 6)]
        P.append(Piece("placard_porte_" + n, o, "ouvrant", (XF - .0022, yh, 1.0), (0, 0, 1), -100 if sens < 0 else 100, masse=6, son="bois", note="s'ouvre vers le couloir ; lattes a 11,5 cm, fentes de 25 mm", contact=("placard_lattes", "placard_porte_g", "placard_porte_d", "placard_crochet")))
    xi = XF + .0180 + .0205; ya, yb = FENTE(13) - .058, FENTE(13) + .050; c = [(xi + .0100 + .0030 * math.sin(a), ya + .0048 * math.cos(a), 1.0165 + .0 * a) for a in np.linspace(0, 5.6, 12)]; c = c + [(xi + .013, ya + .012, 1.0160), (xi + .0135, (ya + yb) / 2, 1.0150), (xi + .0130, yb - .010, 1.0155), (xi + .0105, yb + .0065, 1.0160), (xi + .0050, yb + .0075, 1.0150)]
    P.append(Piece("placard_crochet", [tube(c, .0019, "fer_rouille", 7)], "ouvrant", (xi + .0100, ya, 1.0165), (1, 0, 0), 95, masse=.02, son="metal", note="crochet interieur : le joueur le ferme derriere lui ; il ne tient pas si elle tire", contact=("placard_porte_g", "placard_porte_d")))
    return P


if __name__ == "__main__":
    principal([k for k in ATELIER if k not in AVANT])
