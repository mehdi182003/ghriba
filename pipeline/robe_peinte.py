"""Paints Teryel's gandoura and fouta from the simulated cloth: every texel knows its place on the pattern and its place on her body.

peindre(n) writes teryel_robe_{albedo,normal,orm}.webp and teryel_fouta_*.webp; objets() returns the two game meshes with their UVs.
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robe_v2 import *
from robe_v2 import _bas, _haut, _miroir
from champ import _raster, mix, srgb, cells, creases
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from PIL import Image

TEX = os.path.join(ROOT, "game/assets/textures/"); SC, SF = 2.05, 1.08                                     # metres covered by one sheet
ROUGE, OCRE, VERT, NOIR, ECRU = (.150, .020, .014), (.230, .115, .026), (.022, .050, .028), (.013, .012, .014), (.42, .37, .28)


def uv_robe(P, T, face):
    """Per corner UVs: front, back, and four sleeve halves."""
    c = P[T].mean(1); man = (np.abs(c[:, 0]) > .33) & (c[:, 1] > 1.2); X, Z = P[T][..., 0], P[T][..., 1]; f = face[:, None]; s = np.where(c[:, 0] > 0, 1, -1)[:, None]; g = np.where(f == 0, 1, -1)
    u = np.where(man[:, None], .225 + .45 * (2 * f + (s > 0)) + g * (X - s * .545), .46 + .92 * f + g * X); v = np.where(man[:, None], 1.645 + Z - 1.25, Z - .06); return np.stack([u, v], -1) / SC


def occlusion(X, T, N, rayons=28, portee=.25):
    """Open sky seen from every point, by casting rays against the clothes themselves."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    t = BVHTree.FromPolygons(X.tolist(), T.tolist()); r = np.random.default_rng(1); k = np.arange(rayons) + .5; ph = k * 2.399963; ct = np.sqrt(1 - k / rayons); st = np.sqrt(k / rayons); o = np.empty(len(X), F)
    a = np.where(np.abs(N[:, :1]) > .8, [[0, 1, 0]], [[1, 0, 0]]); U = np.cross(N, a); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(N, U)
    for i in range(len(X)):
        q = r.random() * 6.28; D = (np.cos(ph + q) * st)[:, None] * U[i] + (np.sin(ph + q) * st)[:, None] * W[i] + ct[:, None] * N[i]; p = Vector(X[i] + N[i] * .0025); h = 0.0
        for d in D:
            z = t.ray_cast(p, d.tolist(), portee)[3]; h += 1.0 if z is None else (z / portee) ** .7
        o[i] = h / rayons
    return o


class Etoffe:
    """Canvas of one cloth: pattern position, body position, normal and occlusion of every texel."""
    def __init__(self, X, P, T, uv, sc, n, ao, marge=0):
        self.n, self.sc = n, sc; N = normales(X.astype(np.float64), T); a, b, c = (X[T[:, k]].astype(np.float64) for k in range(3)); ua, ub, uc = (uv[:, k] * sc for k in range(3)); d1, d2 = ub - ua, uc - ua; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)
        Tu = ((b - a) * d2[:, 1:] - (c - a) * d1[:, 1:]) / det[:, None]; Tv = ((c - a) * d1[:, :1] - (b - a) * d2[:, :1]) / det[:, None]; tv = [np.zeros_like(X, np.float64) for _ in range(2)]
        for q, t in zip(tv, (Tu, Tv)):
            for k in range(3):
                np.add.at(q, T[:, k], t)
        Ps = np.repeat(np.asarray(P, F)[T].reshape(-1, 2), 1, 0).reshape(-1, 3, 2); at = np.concatenate([Ps, X[T], N[T], ao[T][..., None], np.repeat(Tu[:, None], 3, 1), np.repeat(Tv[:, None], 3, 1)], 2).astype(F)
        img, self.hit = _raster(uv.astype(np.float64), at, n); fl = img.reshape(n * n, -1); self.idx = np.nonzero(self.hit.ravel())[0]; q = fl[self.idx]; self.near = distance_transform_edt(~self.hit, return_distances=False, return_indices=True)
        self.p, self.x, self.N, self.ao = (np.ascontiguousarray(q[:, a:b]) for a, b in ((0, 2), (2, 5), (5, 8), (8, 9))); self.N /= np.linalg.norm(self.N, axis=1, keepdims=True); self.ao = self.ao[:, 0]
        o = lambda t: t - self.N * (t * self.N).sum(1, keepdims=True); u = lambda t: t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9); self.U = u(o(q[:, 9:12])); self.V = u(o(q[:, 12:15]))

    def plein(self, a):
        a = a.reshape(len(self.idx), -1); im = np.zeros((self.n * self.n, a.shape[1]), F); im[self.idx] = a; return im.reshape(self.n, self.n, -1)[self.near[0], self.near[1]]

    def normale(self, h):
        """Object-space normal of the cloth bent by a height in metres."""
        H = self.plein(h)[..., 0]; e = self.sc / self.n; gx, gy = ((np.roll(H, -1, a) - np.roll(H, 1, a)).ravel()[self.idx] / (2 * e) for a in (1, 0)); g = np.clip(np.stack([gx, gy], 1), -1.2, 1.2)
        q = self.N - g[:, :1] * self.U - g[:, 1:] * self.V; return q / np.linalg.norm(q, axis=1, keepdims=True)

    def cavite(self, h, mm):
        H = self.plein(h)[..., 0]; return (H - gaussian_filter(H, mm * 1e-3 * self.n / self.sc)).ravel()[self.idx]


def fils(p, s, pas=.0013):
    """Uneven hand-spun threads: height of a plain weave and tint of each thread."""
    X, Z = p[:, 0], p[:, 1]; q = np.c_[X, Z, X * 0 + s].astype(F); a = noise(q, (1 / pas / 1.1, 7, 1), s + 1, 2); b = noise(q, (7, 1 / pas / 1.1, 1), s + 2, 2); ch = np.sin(X / pas * np.pi * 2) * np.sign(np.sin(Z / pas * np.pi)); return (.5 * (a + b) + .22 * ch).astype(F), (a - b * .7).astype(F)


def fourche(q, f, s, octv=3):
    """Ridged noise: creases of cloth that dried crumpled."""
    return 1 - np.abs(noise(q, f, s, octv))


def galon(s, t, larg, per, amp):
    """Serpentine braid along s: mask and height."""
    d = np.abs(t - amp * np.sin(s / per * 2 * np.pi)) / np.sqrt(1 + (amp * 2 * np.pi / per * np.cos(s / per * 2 * np.pi)) ** 2); return 1 - ss(d.astype(F), larg * .80, larg * 1.05), np.sqrt(np.clip(1 - (d / larg) ** 2, 0, 1)).astype(F)


def frange_alpha(sd, p, q, dirx, s):
    """Worn edge: sd distance to the cut (negative inside), thread ends of random length. dirx: how much the loose threads run along x."""
    m = .0012 + .0075 * ss(noise(q, 13, s, 2), -.25, .55); L = lambda c, k: np.clip(noise(np.c_[c * 700, np.floor(p[:, 0] * 14 + p[:, 1] * 14) * 3.1, c * 0 + k].astype(F), 1, s + k, 1) * .75 + .55, 0, 1)
    bout = np.where(dirx, L(p[:, 1], 1), L(p[:, 0], 2)); return ss(-(sd + m * (1 - bout)), -.00025, .00035), m


def peindre_robe(d, n, ao):
    P, T, face, X = d["robe_p"], d["robe_t"], d["robe_face"], d["robe_x"]; uv = uv_robe(P, T, face); c = Etoffe(X, P, T, uv, SC, n, ao); p, x = c.p, c.x; m = len(p); r = np.zeros(m, F); f = np.zeros(m, int)
    U = c.idx % n / n * SC; Vv = c.idx // n / n * SC; f = np.where(Vv > 1.63, (U > .90).astype(int), (U > .92).astype(int)); px, pz = p[:, 0], p[:, 1]; q = np.c_[p, f * 3.0].astype(F); sd = np.empty(m, F)
    for k in (0, 1):
        i = f == k; sd[i] = etoffe_sdf(p[i], k, cousu=False)
    n1, n2, n3 = noise(q, 5, 61, 4), noise(q, 17, 62, 4), noise(q, 70, 63, 3); th, tt = fils(p + np.c_[n2, n1] * .0006, 3); man = np.abs(px) > .33
    col = np.broadcast_to(np.array((.365, .312, .222), F), (m, 3)).copy(); mix(col, ss(n1, -.35, .6) * .75, (.262, .196, .112)); mix(col, ss(n2, .05, .8) * .45, (.205, .150, .088)); col *= (1 + tt * .11)[:, None]
    # creases of cloth that was never ironed again
    pl = ss(fourche(q + np.c_[n2, n1, n1 * 0] * .012, (16, 9, 1), 71, 2), .80, 1.0) * .8 + ss(fourche(q, (34, 26, 1), 72, 2), .84, 1.0) * .4; h = th * .00011 + pl * .00075
    # sewn braids, rubbed away where she rubs
    use = lambda s, a=-.45, b=.25: ss(noise(q, 11, s, 3) + .35 * n3, a, b); bh = np.zeros(m, F); ell = np.hypot(px / .088, (pz - 1.662) / np.where(f == 0, .046, .018)); an = np.arctan2(px, 1.662 - pz)
    def pose(s, t, coul, k, larg=.0021, per=.0165, amp=.0032, ou=None):
        a, b = galon(s, t, larg, per, amp); w = a * use(k) * (1 if ou is None else ou); mix(col, a * (.30 if ou is None else .30 * ou), np.array(coul) * .5 + (.10, .08, .05)); mix(col, w * .93, np.array(coul) * (1 + .25 * float(k % 3 - 1))); bh[:] = np.maximum(bh, w * b)
    cou = np.where(f == 0, 1, 0) * (ell < 1.9) * (~man); te = (ell - 1) * np.where(f == 0, .050, .030)
    for i, (t0, cl) in enumerate(((.0085, ROUGE), (.0165, OCRE), (.0245, NOIR))):
        pose(an * .085, te - t0, cl, 80 + i, ou=cou.astype(F))
    pl_ = ((f == 0) & (np.abs(px) < .128) & (pz < 1.585) & (pz > 1.292) & (te > .032)).astype(F)                                            # breast panel in rows
    for i, z in enumerate(np.arange(1.302, 1.585, .0185)):
        pose(px + i * .004, pz - z, (ROUGE, NOIR, OCRE, ROUGE, VERT)[i % 5], 90 + i, per=(.0165, .022, .0125)[i % 3], amp=(.0032, .0048, .0024)[i % 3], ou=pl_)
    for i, e in enumerate((.1345, .1425, .1505)):
        pose(pz, np.abs(px) - e, (NOIR, ROUGE, OCRE)[i], 110 + i, ou=((f == 0) & (pz > 1.285) & (pz < 1.60) & (te > .03)).astype(F))
    for i, e in enumerate((.585, .5935, .602, .640, .6485)):
        pose(pz, np.abs(px) - e, (ROUGE, OCRE, NOIR, VERT, ROUGE)[i], 115 + i, ou=man.astype(F))
    for i, z in enumerate((.330, .3385, .347, .418, .4265, .435)):
        pose(px, pz - z - .004 * np.sin(px * 9), (ROUGE, OCRE, NOIR, NOIR, OCRE, ROUGE)[i], 120 + i, ou=(~man).astype(F))
    lo = np.abs(((px / .046) % 1) - .5) * 2; dz = np.abs(pz - .004 * np.sin(px * 9) - .3835) / .030; los = np.abs(lo + dz - 1); lz = (1 - ss(los * .021, .0016, .0024)) * (dz < 1) * ~man * use(130); mix(col, lz * .9, ROUGE); bh = np.maximum(bh, lz * .7); pt = (1 - ss(np.hypot((((px / .046) % 1) - .5) * .046, pz - .004 * np.sin(px * 9) - .3835), .0032, .0040)) * ~man * use(131); mix(col, pt * .9, OCRE); bh = np.maximum(bh, pt * .8)
    tr = np.sin((px + pz) / .0016 * 2 * np.pi) * bh; h += bh * .0010 + tr * .00012; col *= (1 + tr * .18)[:, None]
    # felled seams at the sides and under the sleeves
    cs, ct, _ = path(p, _bas); cs2, _, _ = path(p * [-1, 1], _bas); cs = np.minimum(cs, cs2); st = np.sin(pz / .0042 * 2 * np.pi) > .1; h += ss(-cs, -.0075, -.0065) * .0006 - np.exp(-((cs - .0062) / .0006) ** 2) * st * .00035; mix(col, np.exp(-((cs - .0062) / .0007) ** 2) * st * .6, (.10, .07, .045))
    # what the years left: smoke on the shoulders, tides of mud from the hem, blood under the chin and on the sleeves
    ao, zz = c.ao, x[:, 2]; creux = np.clip(1 - ao, 0, 1); q3 = x.astype(F); coul = noise(q3, (60, 60, 5), 140, 3); larges = noise(q3, 3.2, 141, 3)
    mix(col, ss(creux + .25 * n2, .25, .95) * .75, (.075, .050, .030)); mix(col, ss(n1 + .6 * n2 + larges * .8, .15, 1.25) * .72, (.100, .070, .042))
    for z0, w, s, k in ((.86, .20, 142, .35), (.60, .16, 143, .55), (.40, .12, 144, .75), (.24, .09, 145, .9)):
        l = z0 + noise(q3, 4.5, s, 3) * w + coul * .030; mix(col, ss(l - zz, .0, .05) * k * .62, (.050, .034, .021)); mix(col, np.exp(-((zz - l) / .006) ** 2) * k * .55, (.028, .018, .011))
    mix(col, ss(.20 + larges * .06 + coul * .05 - zz, 0, .16) * .85, (.017, .012, .009)); boue = ss(noise(q3, 26, 146, 3), .15, .6) * ss(.55 - zz, 0, .35); mix(col, boue * .7, (.060, .043, .029)); h += boue * .0007 * (.6 + .4 * n3)
    suie = ss(np.abs(px) + .12 * n2 + .05 * n1, .56, .76) * man; mix(col, suie * .85, (.026, .020, .016))
    co = np.exp(-((x[:, 0] - .010 - .02 * n1) / (.050 + .05 * ss(1.60 - zz, 0, .3))) ** 2) * (x[:, 1] < .02) * (zz < 1.62) * (zz > .95); bv = ss(co * (1.05 - ss(1.58 - zz, .0, .52) * .85) + coul * .33 + n2 * .16, .34, .62); br = np.exp(-((co * (1.05 - ss(1.58 - zz, .0, .52) * .85) + coul * .33 + n2 * .16 - .36) / .035) ** 2) * (co > .05)
    ma = ss(np.abs(px) - .56 + n2 * .10 + coul * .10, .02, .10) * man * (x[:, 0] > 0) * ss(noise(q3, 7, 147, 3), -.3, .3); sang = np.maximum(bv, ma * .8); mix(col, sang * .90, (.052, .0125, .0080)); mix(col, np.clip(sang * ss(n3 + n2, -.1, .8), 0, 1) * .6, (.026, .0075, .0055)); mix(col, br * .6, (.022, .0070, .0055)); h += sang * .00012 * (1 + n3)
    g1, _, gi = cells(q, (150, 150, 1), 150); moisi = (1 - ss(g1, .16, .42)) * (gi > .55) * ss(noise(q, 4.0, 151, 3), .22, .60); mix(col, moisi * .75, (.020, .021, .017))
    mix(col, ss(-ao + .5, -.55, -.40) * 0, (0, 0, 0)); clair = ss(c.cavite(pl * .001, 3), .00005, .0003); mix(col, clair * .10 * (1 - sang) * ss(zz, .3, .8), (.33, .28, .20))
    usure = ss(noise(q, 2.6, 190, 3) + .35 * n1, -.55, .55); mix(col, .16 + .40 * usure, (.052, .036, .023)); col *= (.80 + .14 * n1)[:, None]                                       # smoke of the hearth on everything
    al, mg = frange_alpha(sd, p, q, man, 160); bord = 1 - ss(-sd, mg * .5, mg + .006); mix(col, bord * .55, (.060, .043, .029)); h += bord * .0003 * np.sin((px if True else pz) / .0016 * 2 * np.pi)
    hum = ss(.30 + larges * .08 + coul * .06 - zz, 0, .2); ro = np.clip(.90 + .04 * tt - sang * .22 - hum * .20 - bh * .08, .35, 1); return c, uv, col, h, ro, np.clip(.25 + .75 * ao ** .8, 0, 1), al


def peindre_fouta(d, n, ao):
    P, T, X = d["fouta_p"], d["fouta_t"], d["fouta_x"]; uv = (P[T] + [FL / 2 + .02, .02]) / SF; c = Etoffe(X, P, T, uv, SF, n, ao); p, x = c.p, c.x; m = len(p); px, pz = p[:, 0], p[:, 1]; q = np.c_[p, px * 0 + 9].astype(F); sd = fouta_sdf(p).astype(F); n1, n2, n3 = noise(q, 6, 161, 4), noise(q, 19, 162, 4), noise(q, 80, 163, 3)
    wx = px + .0012 * n2; rg = np.random.default_rng(9); bandes = []; e = -FL / 2 - .01                                       # stripes of the warp, in families, never twice the same width
    pal = dict(r=(.185, .022, .014), o=(.250, .078, .014), j=(.300, .185, .035), n=(.016, .014, .016), b=(.40, .35, .26), v=(.030, .060, .034))
    while e < FL / 2 + .02:
        for k, w in rg.permutation(np.array([["n", 34], ["r", 11], ["j", 3], ["o", 9], ["n", 3], ["r", 5], ["b", 1.6], ["r", 14], ["j", 4], ["v", 5]], dtype=object)).tolist() if rg.random() < .35 else (("n", 30), ("j", 2.4), ("r", 9), ("o", 6), ("j", 3.5), ("o", 6), ("r", 9), ("j", 2.4), ("n", 12), ("r", 3), ("b", 1.5), ("r", 3), ("v", 4)):
            w = float(w) * rg.uniform(.85, 1.15) * 1e-3; bandes.append((e, e + w, k)); e += w
    b0 = np.array([b[0] for b in bandes]); i = np.clip(np.searchsorted(b0, wx, "right") - 1, 0, len(bandes) - 1); pc = np.array([pal[b[2]] for b in bandes], F); col = pc[i].copy(); clef = np.array([b[2] == "n" for b in bandes])[i]
    th = np.sin(px / .0011 * 2 * np.pi); tw = np.sin((px * 1.0 + pz * .7) / .0021 * 2 * np.pi); sl = noise(q, (850, 9, 1), 164, 2); h = (sl * .5 + tw * .35 + th * .15) * .00016; col *= (1 + sl * .16 + tw * .08)[:, None]
    pas_ = np.array((.150, .110, .072), F); mix(col, ss(n1 + .5 * n2, -.6, .9) * .30, pas_); mix(col, clef * ss(n1, -.3, .7) * .30, (.062, .048, .036))                                    # faded, the black gone brown
    pl = ss(fourche(q + np.c_[n2, n1, n1 * 0] * .010, (15, 8, 1), 171, 2), .82, 1.0); h += pl * .0006; ao, zz = c.ao, x[:, 2]; creux = np.clip(1 - ao, 0, 1); q3 = x.astype(F); coul = noise(q3, (60, 60, 5), 172, 3); larges = noise(q3, 3.2, 173, 3)
    # a woven row of lozenges near the lower edge
    lo = np.abs(((px / .036) % 1) - .5) * 2; dz = np.abs(pz - .115) / .026; lz = (1 - ss(np.abs(lo + dz - 1) * .017, .0018, .0026)) * (dz < 1) * ss(n1 + .4 * n3, -.5, .1); mix(col, lz * .85, (.30, .25, .17)); h += lz * .0005
    for z0 in (.082, .148):
        t = (1 - ss(np.abs(pz - z0), .0022, .0030)) * ss(n1 + .4 * n3, -.5, .1); mix(col, t * .85, pal["j"]); h += t * .0005
    mix(col, ss(creux + .25 * n2, .25, .95) * .72, (.030, .021, .015)); mix(col, ss(n1 + .6 * n2 + larges * .9, .05, 1.2) * .60, (.058, .041, .028))
    for z0, w, s, k in ((.74, .14, 174, .5), (.52, .12, 175, .7), (.36, .08, 176, .85)):
        l = z0 + noise(q3, 4.5, s, 3) * w + coul * .03; mix(col, ss(l - zz, .0, .06) * k * .55, (.032, .022, .015)); mix(col, np.exp(-((zz - l) / .005) ** 2) * k * .4, (.018, .012, .008))
    boue = ss(noise(q3, 26, 177, 3), .15, .6) * ss(.60 - zz, 0, .3); mix(col, boue * .75, (.056, .040, .027)); h += boue * .0007
    # she wipes her hands on it: long smears, four fingers wide
    sm = np.zeros(m, F); rs = np.random.default_rng(15)
    for _ in range(9):
        cx, cz, a, L = rs.uniform(-.26, .22), rs.uniform(.46, .70), rs.normal(0, .35), rs.uniform(.10, .20); u = (px - cx) * math.cos(a) + (pz - cz) * math.sin(a); v = -(px - cx) * math.sin(a) + (pz - cz) * math.cos(a)
        for k in range(4):
            sm = np.maximum(sm, np.exp(-((u - (k - 1.5) * .021 - v * .05 * (k - 1.5)) / .0075) ** 2) * ss(v, -L, -L * .5 + .02 * k) * (1 - ss(v, .02 - .006 * abs(k - 1.4), .035)))
    sm = ss(sm * (.75 + .5 * noise(q, (260, 14, 1), 178, 2)) + n2 * .10, .28, .62); mix(col, sm * .85, (.040, .010, .0068)); mix(col, sm * ss(n3, 0, .6) * .5, (.020, .006, .005)); h += sm * .0001
    g1, _, gi = cells(q, (150, 150, 1), 180); mix(col, (1 - ss(g1, .16, .42)) * (gi > .6) * ss(noise(q, 4, 181, 3), .25, .6) * .6, (.060, .062, .050))
    usure = ss(noise(q, 2.6, 191, 3) + .35 * n1, -.55, .55); lum = col.mean(1, keepdims=True); col += (lum - col) * .30; mix(col, .20 + .38 * usure, (.034, .024, .016)); col *= (.82 + .12 * n1)[:, None]
    al, mg = frange_alpha(sd, p, q, np.abs(px) > FL / 2 - .02, 182); bord = 1 - ss(-sd, mg * .5, mg + .005); mix(col, bord * .45, (.045, .032, .022)); ro = np.clip(.86 + .05 * sl - sm * .22 - lz * .05, .35, 1); return c, uv, col, h, ro, np.clip(.25 + .75 * ao ** .8, 0, 1), al


def maille(nom, X, T, uv, cible):
    """Game mesh: the simulated cloth, thinned out where it is flat."""
    import bpy
    me = bpy.data.meshes.new(nom); me.from_pydata(X.tolist(), [], T.tolist()); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv.astype(F).ravel()); me.shade_smooth(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["uv"] = 1
    if cible < len(T):
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = cible / len(T); m.use_collapse_triangulate = True; bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="d")
    return o


def ecrire_planche(nom, o, r):
    from cuisson import tangente
    c, uv, col, h, ro, ao, al = r; n = c.n; Nn = c.normale(h); nt = tangente(o, c.hit, Nn, n); a = np.concatenate([srgb(c.plein(col)), (c.plein(al) * c.hit[..., None])], 2); im = lambda q: Image.fromarray((np.clip(q[::-1], 0, 1) * 255 + .5).astype(np.uint8))
    im(a).save(TEX + nom + "_albedo.webp", quality=92, method=4, exact=True); im(nt).save(TEX + nom + "_normal.webp", quality=94, method=4); im(c.plein(np.stack([ao, ro, ro * 0], 1))).resize((n // 2, n // 2), Image.LANCZOS).save(TEX + nom + "_orm.webp", quality=90, method=4); print("   ", nom, n, "%d %% de la planche" % (100 * c.hit.mean()), flush=True)


def etoffes():
    d = dict(np.load(CACHE)); return maille("robe", d["robe_x"], d["robe_t"], uv_robe(d["robe_p"], d["robe_t"], d["robe_face"]), 46000), maille("fouta", d["fouta_x"], d["fouta_t"], (d["fouta_p"][d["fouta_t"]] + [FL / 2 + .02, .02]) / SF, 14000)


if __name__ == "__main__":
    from bl import reset
    t0 = time.time(); k = 2048 if "vite" in sys.argv else 4096; quoi = [a for a in sys.argv[1:] if a in ("robe", "fouta")] or ["robe", "fouta"]; reset(); d = dict(np.load(CACHE)); X = np.vstack([d["robe_x"], d["fouta_x"]]).astype(np.float64); nr = len(d["robe_x"]); T = np.vstack([d["robe_t"], d["fouta_t"] + nr]); N = np.vstack([normales(d["robe_x"].astype(np.float64), d["robe_t"]), normales(d["fouta_x"].astype(np.float64), d["fouta_t"])])
    f = os.path.join(ROOT, "build/robe_ao.npy"); ao = np.load(f) if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(CACHE) else occlusion(X, T, N); np.save(f, ao); print("occlusion %.0f s" % (time.time() - t0), ao.mean(), flush=True); o1, o2 = etoffes()
    if "robe" in quoi:
        ecrire_planche("teryel_robe", o1, peindre_robe(d, k, ao[:nr])); print("%.0f s" % (time.time() - t0), flush=True)
    if "fouta" in quoi:
        ecrire_planche("teryel_fouta", o2, peindre_fouta(d, k // 2, ao[nr:])); print("%.0f s" % (time.time() - t0), flush=True)
