"""Teryel's forearms and hands: the CC0 anatomical arm, stretched onto her own skeleton, then aged and painted.

`python pipeline/mains.py` paints the textures; `bras(bones)` returns the left arm for teryel.py (the right one is its mirror).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visage import *

DOIGTS = [(76, 77, 78, 79), (72, 73, 74, 75), (68, 69, 70, 71), (64, 65, 66, 67)]          # index to little finger
POUCE = (80, 81, 82, 83)
_S = None


def source():
    """Anatomical arm: vertices, quads, atlas UV, and its joints read from the phalanx labels."""
    global _S
    if _S is None:
        d = np.load(BASE); v, ls, lv, uv, fs = (d["bras_" + k] for k in ("v", "ls", "lv", "uv", "fs"))
        ok = np.repeat(ls == 4, ls); f = lv[ok].reshape(-1, 4); u = uv[ok].reshape(-1, 4, 2); s = fs[ls == 4]
        t = np.floor(u.mean(1)); k = (t[:, 1] == 2) & (t[:, 0] >= 2); f, u, s, t = f[k], u[k].copy(), s[k], t[k]
        h = t[:, 0] == 2                                                                      # hand tile and forearm tile in one atlas
        u[h] = (u[h] - 2) * .69; u[~h] = (u[~h] - A(3.22, 2.0)) * .52 + A(.695, .01)
        def joint(a, b):
            q = np.intersect1d(f[np.isin(s, a)], f[np.isin(s, b)]); return v[q].mean(0)
        J = {}
        for i, (a, b, c, e) in enumerate(DOIGTS):
            tip = v[np.unique(f[s == e])].mean(0)
            J[i] = [joint(a, 9), joint(a, b), joint(b, (c, e)), tip]
        a, b, c, e = POUCE
        J["t"] = [joint(a, 9), joint(a, b), joint(b, (c, e)), v[np.unique(f[s == e])].mean(0)]
        wr = joint(9, 12); q = v[np.unique(f[s == 12])]; el = q[q[:, 2] > 1.04].mean(0) + A(-.004, 0, .03)
        for _ in range(2):
            v, f, u, s = subdivide(v, f, u, s)
        used, inv = np.unique(f, return_inverse=True)
        _S = v[used], inv.reshape(-1, 4), u, s, J, wr, el
    return _S


def segments(J, wr, el):
    """[(bone, a, b)] of the anatomical arm. Metacarpals all belong to the hand bone."""
    S = [("fore", el, wr)] + [("hand", wr, J[i][0]) for i in range(4)] + [("hand", wr, J["t"][0])]
    S += [("f%d%d" % (i, k), J[i][k], J[i][k + 1]) for i in range(4) for k in range(3)]
    return S + [("t0", J["t"][0], J["t"][1]), ("t1", J["t"][1], J["t"][3])]


def seg(P, a, b):
    d = b - a; t = ((P - a) @ d) / (d @ d); c = np.clip(t, 0, 1)
    return np.linalg.norm(P - a - c[:, None] * d, axis=1), t


def champs(R, J, wr, el):
    """Distance along and to every phalanx, used by both the sculpt and the paint."""
    j = np.stack([J[i][k] for i in range(4) for k in (0, 1, 2)] + [J["t"][0], J["t"][1], J["t"][2]])
    dj = np.linalg.norm(R[:, None] - j[None], axis=2)
    return dj


def etirer(R, src, bones):
    J, wr, el = src
    S = segments(J, wr, el); B = {k[:-1]: (A(*v[0]), A(*v[1])) for k, v in bones.items() if k.endswith("L")}
    tgt = [B["fore"]] + [(B["hand"][0], B["f%d0" % i][0]) for i in range(4)] + [(B["hand"][0], B["t0"][0])] + [B["f%d%d" % (i, k)] for i in range(4) for k in range(3)] + [B["t0"], B["t1"]]
    ks, kt = J[0][0] - J[3][0], B["f00"][0] - B["f30"][0]
    def frame(a, b, k):
        d = (b - a) / np.linalg.norm(b - a); e = k - d * (k @ d); e /= np.linalg.norm(e); return np.stack([d, e, np.cross(d, e)], 1)
    dist = np.stack([seg(R, a, b)[0] for _, a, b in S], 1) + 1.5e-3
    w = (dist.min(1, keepdims=True) / dist) ** 7; w[w < .01] = 0; w /= w.sum(1, keepdims=True)
    P = np.zeros_like(R)
    for q, ((n, a, b), (c, e)) in enumerate(zip(S, tgt)):
        th = n in ("t0", "t1")
        L = np.linalg.norm(e - c) / np.linalg.norm(b - a)
        rad = .74 if n == "fore" else .88 if n == "hand" else .90
        kk = (ks, kt) if not th else (A(1, 0, -.3), A(1, 0, -.3))
        M = frame(c, e, kk[1]) @ np.diag([L, rad, rad]).astype(F) @ frame(a, b, kk[0]).T
        P += w[:, q:q + 1] * ((R - a) @ M.T + c)
    names = sorted({n for n, _, _ in S}); W = np.stack([sum(w[:, q] for q, (n, _, _) in enumerate(S) if n == m) for m in names], 1)
    return P, names, W, w


def relief_main(R, src, N=None):
    J, wr, el = src
    dj = champs(R, J, wr, el); near = dj.min(1); S = segments(J, wr, el)
    ds = np.stack([seg(R, a, b)[0] for _, a, b in S], 1); own = ds.argmin(1)
    al = np.zeros(len(R), F)
    for q, (_, a, b) in enumerate(S):
        m = own == q; d = (b - a) / np.linalg.norm(b - a); al[m] = (R[m] - a) @ d
    fing = own >= 6; ks = J[0][0] - J[3][0]
    ax = (J[1][0] - wr) / np.linalg.norm(J[1][0] - wr); dors = np.cross(ax, ks); dors /= np.linalg.norm(dors); dors *= np.sign(dors[0])
    side = np.zeros(len(R), F)                                                                # > 0 on the back of the hand
    for q, (_, a, b) in enumerate(S):
        m = own == q; d = (b - a) / np.linalg.norm(b - a); x = R[m] - a; x = x - (x @ d)[:, None] * d; side[m] = (x @ dors) / (np.linalg.norm(x, axis=1) + 1e-6)
    big = np.exp(-(near / .0085) ** 2) * (fing | (near < .010)) * .75                             # knotted joints
    big -= fing * (1 - np.exp(-(near / .0095) ** 2)) * .75
    back = ss(side, .05, .55)
    for i in range(4):                                                                         # tendons fan out under the skin
        d, t = seg(R, wr + (J[i][0] - wr) * .10, J[i][0]); lat = (R - J[i][0]) @ (ks / np.linalg.norm(ks))
        a, b = wr, J[i][0]; t = np.clip(((R - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); c = a + t[:, None] * (b - a)
        lat = (R - c) @ (ks / np.linalg.norm(ks))
        big += (np.exp(-(lat / .0024) ** 2) * 1.5 - np.exp(-((np.abs(lat) - .0065) / .0032) ** 2) * .55) * back * ~fing * ss(t, .15, .5) * (own > 0)
    v = 1 - np.abs(noise(R, (58, 58, 34), 141, 2)); vein = ss(v, .88, .985) * ss(side, -.3, .3) * ~fing
    big += vein * .8 + noise(R, 70, 104) * .25
    h = -np.exp(-(near / .0075) ** 2) * np.exp(-(((al + noise(R, 260, 101) * .0005) / .00175) % 1 - .5) ** 2 / .035) * (.30 + .30 * back) * fing
    h += (creases(al + noise(R, 90, 102, 2) * .0030, .0026, .3, 21) * .16 + creases(R[:, 1] + noise(R, 60, 103, 3) * .005, .0034, .28, 22) * .16 * ~fing) * ss(noise(R, 90, 106, 2), -.3, .5)
    f1, f2, _ = cells(R, (900, 900, 700), 1); h -= np.exp(-((f2 - f1) / .20) ** 2) * .060
    f1, f2, _ = cells(R, 430, 5); h -= np.exp(-((f2 - f1) / .16) ** 2) * .060
    h += noise(R, 420, 34, 3) * .05
    return big, h, dict(near=near, fing=fing, side=side, own=own, al=al, vein=vein, S=S, back=back)


def bras(bones):
    """(vertices, faces, uv, bone names, weights, dorsal direction) of the left arm on Teryel's rest pose."""
    R, f, uv, fs, *src = source()
    P, names, W, _ = etirer(R, src, bones)
    big, _, _ = relief_main(R, src)
    P = P + normals(P, f) * (big * 1e-3)[:, None]
    k = (seg(R, src[2], src[1])[1][f] > .10).all(1)                                          # the elbow stays in the sleeve
    return R, P, f[k], uv[k], names, W


def peindre_main(n, bones):
    R, P, f, uv, _, _ = bras(bones); src = source()[4:]
    c = Peau(uv, f, R, P, n); r = c.rest
    big, h, k = relief_main(r, src)
    cav, cav2 = c.cavity(h, .5), c.cavity(big + h, 2.0)
    n1, n2, n3 = noise(r, 34, 61, 4), noise(r, 95, 62, 4), noise(r, 300, 63, 3)
    col = np.broadcast_to(A(.255, .192, .142), (len(r), 3)).copy()
    mix(col, .5 + .6 * n1, (.180, .148, .118)); mix(col, ss(n2, .1, .9) * .5, (.320, .232, .160)); mix(col, np.exp(-(k["near"] / .008) ** 2) * (.45 + .3 * n2), (.270, .125, .085))
    mix(col, k["vein"] * .55, (.105, .118, .128))
    for fq, sd, th, st in ((110, 72, .74, .65), (240, 73, .82, .6)):
        f1, _, i = cells(r + (noise(r, 240, 75) * .0012)[:, None], fq, sd); mix(col, (1 - ss(f1, .10, .40)) * (i > th) * st * k["back"], (.115, .062, .038))
    J, wr, el = src                                                                            # tattooed back of the hand
    ax = J[1][0] - wr; ax = ax / np.linalg.norm(ax); ks = J[0][0] - J[3][0]; ks = ks - ax * (ks @ ax); ks = ks / np.linalg.norm(ks)
    q = np.stack([(r - wr) @ ks, (r - wr) @ ax], 1) + np.stack([noise(r, 500, 51), noise(r, 500, 52)], 1) * .0002
    tt = np.zeros(len(r), F)
    for z in (.020, .027, .052):
        d, _, _ = path(q, [(-.020, z), (-.010, z + .006), (0, z), (.010, z + .006), (.020, z)]); tt = np.maximum(tt, 1 - ss(d, .0007, .0014))
    for x in (-.012, 0, .012):
        tt = np.maximum(tt, 1 - ss(np.hypot(q[:, 0] - x, q[:, 1] - .040), .0014, .0021))
    d, _, _ = path(q, [(0, -.075), (0, .012)]); tt = np.maximum(tt, 1 - ss(d, .0007, .0014))
    mix(col, tt * ss(k["side"], .2, .6) * (.8 + .3 * n2), (.018, .036, .040))
    # henna layered for so many weddings that the fingers went black
    dip = np.zeros(len(r), F)
    for i in list(range(4)) + ["t"]:
        a, b = J[i][0], J[i][3]; d, t = seg(r, a, b); m = d < .016
        dip[m] = np.maximum(dip[m], ss(t[m] + .10 * n2[m], .10, .50))
    dip *= k["fing"]
    mix(col, np.clip(dip * 1.6, 0, 1) * (1 - dip) * 1.6, (.150, .045, .020)); mix(col, dip * .95, (.026, .012, .010)); mix(col, dip * ss(n3, .2, .9) * .45, (.075, .032, .020))
    mix(col, np.clip(noise(r, 60, 91, 4) - .1, 0, 1) * .6, (.095, .070, .054))
    mix(col, np.clip(-cav2 * 1.0, 0, 1) * .75, (.050, .028, .022)); mix(col, np.clip(-cav * 6, 0, 1) * .5, (.070, .040, .030))
    col *= (1 + np.clip(cav * 3.0, -.35, .30))[:, None]
    ro = np.clip(.58 + .05 * n2 + np.clip(-cav * 2, 0, .15) - dip * .10, .05, 1); occ = np.clip(1 + cav2 * .5, .3, 1)
    write(TEX + "peau_main_albedo.webp", srgb(c.full(col)), 93); write(TEX + "peau_main_normal.webp", c.normal(h * 1e-3, 1.15) * .5 + .5, 95)
    write(TEX + "peau_main_orm.webp", c.full(np.stack([occ, ro, np.zeros_like(occ)], 1)), 90, min(n, 1024))
