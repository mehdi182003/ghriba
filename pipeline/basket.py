"""One canvas shoe, a child's, right foot, 18 cm: lofted on a last like a real one. Toe towards +Y, inner side towards -X."""
from rustique import *
from skimage.measure import find_contours

L = .182
NPH = 80                                                                        # points round the last, from the toe, by the outer side


def outline(n, e=0.0):
    """Sole seen from below: (n, 2), counter-clockwise from the toe, evenly spaced. e = grown by e."""
    P = np.array([(-.004, 1.0), (.0125, .985), (.0235, .93), (.0305, .82), (.0325, .71), (.0300, .58), (.0262, .44), (.0255, .30), (.0255, .17), (.0215, .06), (.0115, .008), (0, 0), (-.0115, .008), (-.0215, .06), (-.0248, .17), (-.0225, .30), (-.0200, .43), (-.0235, .57), (-.0305, .72), (-.0300, .84), (-.0235, .94), (-.0145, .988)]) * (1, L)
    from scipy.interpolate import splev, splprep
    tck, _ = splprep(np.r_[P, P[:1]].T, s=0, per=True); q = np.array(splev(np.linspace(0, 1, 2000), tck)).T; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, l[-1], n, endpoint=False); r = np.c_[np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1])]; t = np.roll(r, -1, 0) - np.roll(r, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); m = np.c_[t[:, 1], -t[:, 0]]
    if (m * (r - r.mean(0))).sum() < 0: m = -m
    return r + m * np.asarray(e).reshape(-1, 1)


cx = lambda y: np.interp(y, np.array([0, .2, .5, .72, .85, 1]) * L, [0, .0004, .0018, .0012, -.0006, -.0035])
haut = lambda y: np.interp(y, np.array([.2, .30, .42, .52, .62, .72, .80, .84]) * L, [.090, .087, .073, .060, .049, .040, .0345, .032])


def forme(nph, nt, e=0.0):
    """Points of the last (nph + 1, nt, 3), t from the sole to the spine; e = thickness laid over it."""
    O = outline(nph, -.0012); O = np.r_[O, O[:1]]; y0 = O[:, 1]; k = np.clip((y0 + y0[::-1]) / 2 / L, 0, 1); yb = (.20 + .645 * (k ** 1.05)) * L; from scipy.ndimage import gaussian_filter1d; hy = gaussian_filter1d(haut(np.linspace(0, L, 400)), 9, mode="nearest"); S = np.c_[cx(yb), yb, np.interp(yb, np.linspace(0, L, 400), hy)]; t = np.linspace(0, 1, nt)[None, :]; a = (1 - np.cos(t * PI / 2) ** 1.15); z = np.sin(t * PI / 2) ** .92; z0 = .0145; talon = np.clip(1 - y0 / (.30 * L), 0, 1)[:, None]; P = np.zeros((nph + 1, nt, 3)); P[..., :2] = O[:, None] * (1 - a[..., None]) + S[:, None, :2] * a[..., None]; P[..., 2] = z0 + (S[:, 2:] - z0) * z
    P[..., 1] += talon * .0045 * np.sin(np.clip(z * 1.6, 0, 1) * PI) - talon * .0018 * z      # hollow above the heel
    pl = np.exp(-((P[..., 1] / L - .665) / .055) ** 2) * np.clip(t * 1.6, 0, 1); P[..., 2] -= pl * (.0022 * np.sin(P[..., 1] * 690 + P[..., 0] * 26) + .0012)     # creases where the toes bend
    f = np.array([[noise.noise(Vector(p * 38)) for p in l] for l in P]); N = normales(P); P = P + N * (e + .0011 * f * np.clip(t * 2, 0, 1))[..., None]; return P


def normales(P):
    gu = np.empty_like(P); gu[1:-1] = P[2:] - P[:-2]; gu[0] = gu[-1] = P[1] - P[-2]; gv = np.gradient(P, axis=1); N = np.cross(gu, gv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; N[:, -1] = N[:, -2] + N[::-1, -2]; N[:, -1, 0] = 0; N[:, -1] /= np.linalg.norm(N[:, -1], axis=1, keepdims=True) + 1e-12; return N if (N[..., 2] * (P[..., 2] > .03)).sum() > 0 else -N


def garde(P):
    """Metres of canvas left before the edge: ankle opening and lacing slot."""
    x, y, z = P[..., 0], P[..., 1] / L, P[..., 2]; bord = np.interp(y, [0, .06, .16, .28, .38, .46, .50], [.0530, .0520, .0460, .0420, .0440, .0530, .0700]); g = bord - z; s = np.interp(y, [.36, .48, .60], [.0150, .0105, .0065]); f = np.abs(x - cx(P[..., 1])) - s; f = np.where(y > .585, np.hypot(np.maximum(np.abs(x - cx(P[..., 1])) - .0005, 0), (y - .585) * L) - .0062, f); return np.where(y < .36, g, np.minimum(g, f))


def point(P, i, j):
    """Bilinear sample of the grid at fractional indices."""
    i0, j0 = np.clip(np.floor(i).astype(int), 0, P.shape[0] - 2), np.clip(np.floor(j).astype(int), 0, P.shape[1] - 2); a, b = (i - i0)[:, None], (j - j0)[:, None]; return (P[i0, j0] * (1 - a) + P[i0 + 1, j0] * a) * (1 - b) + (P[i0, j0 + 1] * (1 - a) + P[i0 + 1, j0 + 1] * a) * b


def lisse(p, n, s=0.0):
    """Curve through points, resampled evenly."""
    from scipy.interpolate import splev, splprep
    p = np.array([tuple(q) for q in p], float); p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 2e-5]]; tck, _ = splprep(p.T, s=len(p) * s * s, k=min(3, len(p) - 1)); q = np.array(splev(np.linspace(0, 1, 400), tck)).T; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, l[-1], n); return [Vector(np.interp(s, l, q[:, k]) [i] for k in range(3)) for i in range(n)]


def raccord(ch, niv, P):
    """Iso-line of ch as points on P; the two halves that meet on the spine are joined."""
    C = sorted((point(P, c[:, 0], c[:, 1]) for c in find_contours(ch, niv) if len(c) > 7), key=len)[::-1][:2]
    if len(C) == 1: return C[0]
    a, b = C; d = [(np.linalg.norm(a[i] - b[j]), i, j) for i in (0, -1) for j in (0, -1)]; e, i, j = min(d); return a if e > .008 else np.r_[a if i == -1 else a[::-1], b if j == 0 else b[::-1]]


def anneau(prof, n, mat, ferme=False):
    """Band round the sole: prof = (outwards, z) pairs, numbers or arrays of n."""
    R = [np.c_[outline(n, e), np.broadcast_to(z, n)] for e, z in prof]; V, U, F_ = [], [], []; s = SIZE[mat]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[R[0], R[0][:1]], axis=0), axis=1))]; h = np.r_[0, np.cumsum([np.linalg.norm(b - a, axis=1).mean() for a, b in zip(R, R[1:])])]
    for r, v in zip(R, h):
        for i in range(n + 1): V.append(tuple(r[i % n])); U.append((l[i] / s, v / s))
    for k in range(len(R) - 1):
        for i in range(n): a = k * (n + 1) + i; F_.append((a, a + 1, a + n + 2, a + n + 1))
    o = souder(make("bande", V, F_, mat, True, U)); return o


def basket(coudre):
    """All the parts, in metres. coudre = cloth cut along an iso-line (objets_sous_sol)."""
    o = []; n = 64; P = forme(NPH, 26); ph = outline(n)[:, 1] / L; av = np.clip((ph - .78) / .16, 0, 1); av = av * av * (3 - 2 * av); h = .0195 + .0050 * av; dedans = np.array([-np.linalg.norm(np.array([np.interp(h[i], P[k, :, 2], P[k, :, q]) for q in (0, 1)]) - outline(n)[i]) for i in range(n) for k in [int(round(i / n * NPH)) % NPH]]); lev = .0065 * np.clip((ph - .72) / .28, 0, 1) ** 2      # toe cap and toe spring
    s = anneau([(-.0045, .0003 + lev), (-.0010, .0004 + lev), (.0010, .0020 + lev), (.0012, .0050 + lev), (.0004, .0058 + lev), (.0004, .0064 + lev), (.0015, .0072 + lev), (.0017, .0120), (.0016, h - .0035), (.0013, h - .0010), (.0002, h), (dedans + .0012, h + .0006), (dedans - .0010, h + .0004)], n, "gomme_blanche"); o.append(s)
    b = outline(n, -.0045); c = b.mean(0); V = [(p[0], p[1], .0003 + lev[i]) for i, p in enumerate(b)] + [(cx(p[1]) * .5 + p[0] * .5, p[1] * .94 + c[1] * .06, .0006 + lev[i] * .9) for i, p in enumerate(b)]; F_ = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; m = n // 2; F_ += [(n + i, n + (n - i) % n, n + (n - i - 1) % n, n + i + 1) for i in range(1, m - 1)] + [(n, n + n - 1, n + 1)] + [(n + m - 1, n + m + 1, n + m)]; d = make("dessous", V, F_, "gomme_blanche", True); boxuv(d); sens(d, -1); o.append(d)
    B2 = outline(200, -.0075)                                                  # tread: zigzag ribs, the size under the arch
    for y_ in np.arange(.0100, L - .006, .0072):
        if .066 < y_ < .088: continue
        k_ = np.abs(B2[:, 1] - y_) < .0016
        if k_.sum() < 2: continue
        xa, xb = B2[k_, 0].min(), B2[k_, 0].max(); m_ = int((xb - xa) / .0042) + 1; o.append(tube([(xa + (xb - xa) * i / m_, y_ + (.0014 if i % 2 else -.0014), .0004 + .0065 * float(np.clip((y_ / L - .72) / .28, 0, 1)) ** 2) for i in range(m_ + 1)], .0011, "gomme_blanche", 4))
    o.append(poser([lettrage("30", .0092, .0010, "gomme_blanche", Matrix.Identity(4), .22)], M=Tr(cx(.077), .077, .0004) @ Rx(PI))[0]); o.append(tube([(cx(.077) + .0165 * math.cos(t), .077 + .0088 * math.sin(t), .0004) for t in np.linspace(0, 2 * PI, 25)], .0007, "gomme_blanche", 4, cap=False))
    liser = anneau([(.0016, .0128), (.0021, .0131), (.0021, .0146), (.0016, .0149)], n, "toile_rouge"); o.append(liser)
    g = garde(P); ext = coudre(P, "toile_rouge", g, taille=.11); o.append(sens_ext(ext, P))
    q = np.ix_(np.r_[0:NPH + 1:2], np.r_[0:26:3, 25]); PI_ = forme(NPH, 26, -.0016)[q]; o.append(sens_ext(coudre(PI_, "linceul", np.minimum(garde(P)[q] - .0002, (.60 * L - PI_[..., 1]))), P, -1))
    c = max(find_contours(g, 0.0), key=len); B_ = point(forme(NPH, 26, -.0006), c[:, 0], c[:, 1]); B_ = lisse(B_[::3] if len(B_) > 60 else B_, 72); o.append(tube(B_, .0015, "toile_rouge", 6))
    # second layers: lacing band, heel strip, toe cap
    x, y = P[..., 0], P[..., 1] / L; f = np.abs(x - cx(P[..., 1])); bande = np.minimum(np.minimum(g - .0004, .0115 - (f - np.interp(y, [.36, .48, .60], [.0150, .0105, .0065]))), (y - .375 - np.clip(f - .012, 0, 1) * 6) * L); bande = np.where(y > .585, np.minimum(np.minimum(g - .0004, .0060 + .0115 - np.hypot(f, (y - .585) * L)), .0175 - f), bande); E1 = forme(NPH, 26, .0008); o.append(sens_ext(coudre(E1, "toile_rouge", bande, taille=.11), P)); talon = np.minimum(np.minimum(.0085 - f, (.16 - y) * L), g - .0004); o.append(sens_ext(coudre(E1, "toile_rouge", talon, taille=.11), P))
    bout = (y - .800 - 7.5 * (x + .001) ** 2 / L * 1.0) * L; E2 = forme(NPH, 26, .0015); o.append(sens_ext(coudre(E2, "gomme_blanche", bout), P)); cb = raccord(bout, 0.0, forme(NPH, 26, .0009)); o.append(tube(lisse(cb[::2], 30, .0005), .0011, "gomme_blanche", 5))
    for ch, niv, k in ((bande, .0013, 56), (bande, .0033, 56), (talon, .0013, 18)):                          # seams
        o.append(tube(lisse(raccord(ch, niv, forme(NPH, 26, .0009)), k, .0006), .00034, "coton_file", 3, cap=False))
    # tongue
    from scipy.interpolate import LinearNDInterpolator
    Q = forme(NPH, 26, -.0028)[:, 7:].reshape(-1, 3); Q = Q[np.unique(np.round(Q[:, :2], 5), axis=0, return_index=True)[1]]; zi = LinearNDInterpolator(Q[:, :2], Q[:, 2]); nu, nt = 11, 18; G = np.zeros((nu, nt, 3))
    def languette(u, t):
        fin = max(0, t - .84) / .16; yy = (.650 - .325 * t) * L; w = (.0100 + .0085 * min(1, t * 1.25)) * math.sqrt(max(0, 1 - fin ** 2.6 * .55)); x = cx(yy) + u * w; z = float(zi(x, yy)); lib = max(0, t - .60); return np.array((x + 2.2 * lib ** 2 * .010, yy + lib ** 2 * .055 - .0035 * fin * (1 - u * u) + .0035 * fin, z - lib ** 2 * .055 - .0007 * math.sin(u * 5 + t * 6) - .0009 * math.sin(t * 13) * lib * 3 + .0022 * lib * math.cos(u * 3)))
    for j, t in enumerate(np.linspace(0, 1, nt)):
        for i, u in enumerate(np.linspace(-1, 1, nu)): G[i, j] = languette(u, t)
    lg = coudre(G, "toile_rouge", taille=.11); sens(lg, 1); epaissir(lg, .0020); o.append(lg); sur = lambda p: Vector((p.x, p.y, max(p.z, float(languette(np.clip((p.x - cx(p.y)) / .016, -.95, .95), np.clip((.650 - p.y / L) / .325, 0, 1))[2]) + .0013)))
    # eyelets, four pairs, and the lace pulled loose
    OE = {}; mil = lambda y_, sg: _oeillet(E1, y_, sg)
    for k in range(4):
        for sg in (-1, 1): p, nn = mil(.572 - .057 * k, sg); OE[k, sg] = (p, nn); o.append(poser([tour(arrondi([(.0032, -.0002), (.0033, .0005), (.0026, .0011), (.0019, .0009), (.0016, -.0014)], [0, .0004, .0005, .0004, 0], 1), "laiton", 10)], M=Matrix.Translation(p) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4())[0])
    def pt(k, sg, e): p, nn = OE[k, sg]; return p + nn * e
    def ruban(pts, n): o.append(tube([q if min(i, n - 1 - i) < 2 else sur(q) for i, q in enumerate(lisse(pts, n))], .0023, "coton_file", 6, flat=.36))
    a, b = pt(0, -1, 0), pt(0, 1, 0); m = (a + b) / 2; ruban([pt(0, -1, -.0015), pt(0, -1, .0014) * .9 + m * .1, m + Vector((0, 0, .0030)), pt(0, 1, .0014) * .9 + m * .1, pt(0, 1, -.0015)], 12)
    for k in range(3):
        for sg in (-1, 1):
            a, b = pt(k, sg, -.0022), pt(k + 1, -sg, 0); lache = .0012 + .0011 * k; m = (a + b) / 2 + Vector((0, 0, lache + (.0014 if sg > 0 else 0))); ruban([a, a * .72 + b * .28 + Vector((0, 0, lache * .7)), m, b * .80 + a * .20 + Vector((0, 0, lache * .8 + .0008)), pt(k + 1, -sg, .0017), pt(k + 1, -sg, -.0012)], 14)
    for sg, bouts in ((1, [(.030, .064, .0400), (.0385, .069, .0240), (.0415, .076, .0085), (.0470, .088, .0016), (.0580, .097, .0013), (.0660, .089, .0013), (.0610, .078, .0014), (.0660, .066, .0013)]), (-1, [(-.024, .070, .0455), (-.0330, .080, .0330), (-.0375, .092, .0130), (-.0430, .103, .0018), (-.0540, .108, .0013), (-.0600, .121, .0013), (-.0530, .131, .0013)])):
        p = lisse([pt(3, sg, -.0018), pt(3, sg, .0022)] + bouts, 40); o.append(tube(p, .0024, "coton_file", 6, flat=.36)); d = (p[-1] - p[-2]).normalized(); o.append(tube([p[-1] - d * .001, p[-1] + d * .012], .00125, "laiton", 6))
    # insole
    b = outline(48, -.0030); V = [(p[0], p[1], .0135) for p in b]; m = 24; F_ = [(i, (48 - i) % 48, (48 - i - 1) % 48, i + 1) for i in range(1, m - 1)] + [(0, 47, 1), (m - 1, m + 1, m)]; d = make("semelle_int", V, F_, "linceul", False); boxuv(d); sens(d, 1); o.append(d); return o


def _oeillet(E1, y_, sg):
    """Point of the upper at y_ (in shoe lengths), 5 mm outside the slot, and the normal there."""
    N = normales(E1); s = float(np.interp(y_, [.36, .48, .60], [.0150, .0105, .0065])) + .0052; d = (E1[..., 1] / L - y_) ** 2 * L * L + (E1[..., 0] - cx(E1[..., 1]) - sg * s) ** 2 + (E1[..., 2] < .024) * 1; i, j = np.unravel_index(d.argmin(), d.shape); w = np.exp(-d / .0022 ** 2) + (d == d.min()) * 1e-6; w /= w.sum(); return Vector((E1 * w[..., None]).sum((0, 1))), Vector((N * w[..., None]).sum((0, 1))).normalized()


def sens(o, s):
    if np.median([p.normal.z for p in o.data.polygons]) * s < 0: o.data.flip_normals()
    return o


def sens_ext(o, P, s=1):
    """Outward faces (s = 1) or inward faces (s = -1), smooth shading to match."""
    me = o.data; c = Vector((0, .5 * L, .012)); k = sum(p.normal.dot(p.center - c) * p.area for p in me.polygons)
    if k * s < 0: me.flip_normals()
    return o


def epaissir(o, e):
    m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = e; m.offset = -1; m.use_rim = True; apply(o); return o
