"""Teryel's skin, second version. The features of her face are the validated ones: nothing above the collarbones moves.

The bust now goes down under the dress, and a second pass over the original paint adds what the torch picks out: veins, marbling, soot in the creases, scabs, pores, grease.
`python pipeline/peau_v2.py [vite] [tete] [mains] [pieds]` writes teryel_tete, teryel_main and teryel_pied.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import visage, mains
from champ import noise, cells, ss, mix, srgb, write, Peau, F
from visage import TEX

A = lambda *a: np.array(a, F)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../build/buste_v2.npz")


# ---------------------------------------------------------------- bust
def buste(bones, yeux, refaire=False):
    """visage.tete() without its lid, the breastbone brought to the front of the chest and the skin carried on 12 cm under the dress."""
    import robe_v2
    if os.path.exists(CACHE) and not refaire:
        d = np.load(CACHE); visage._T = tuple(d[k] for k in ("r", "p", "f", "uv", "fs")); return visage._T
    visage._T = None; R, P, f, uv, fs = visage.tete(); G = robe_v2.corps_solide(bones, yeux); c = uv.mean(1); lid = (c[:, 0] > .68) & (c[:, 0] < .785) & (c[:, 1] > .145) & (c[:, 1] < .302) & (R[f].mean(1)[:, 2] < -.2); f, uv, fs = f[~lid], uv[~lid], fs[~lid]
    u, i = np.unique(f, return_inverse=True); R, P, f = R[u], P[u].astype(np.float64), i.reshape(-1, 4); e = np.concatenate([np.stack([f[:, k], f[:, (k + 1) % 4]], 1) for k in range(4)]); q, inv, nb = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); bord = e[(nb[inv.ravel()] == 1) & (R[e[:, 0], 2] < -.16) & (R[e[:, 1], 2] < -.16)]
    def poser(x, m=.0016, n=14):                                                      # onto the chest, a hair under it
        x = x + yeux
        for _ in range(n):
            g = np.stack([G(x + a) - G(x - a) for a in np.eye(3) * .006], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; x = x - g * (G(x) + m)[:, None] * .8
        return x - yeux
    w = ss(-R[:, 2], .150, .205).astype(np.float64); k = np.nonzero(w > 0)[0]; D = np.zeros_like(P); D[k] = poser(P[k]) - P[k]; from scipy.sparse import coo_matrix
    M = coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 0]])), (len(P), len(P))).tocsr(); dg = np.asarray(M.sum(1))
    for _ in range(10):
        D = D * .4 + .6 * (M @ D) / dg
    P = P + D * w[:, None]; ids = np.unique(bord); th = np.arctan2(P[ids, 0], -(P[ids, 1] - .20)); Ls, Lr, Fc, Fu, n0, prec, x, r = [P], [R], [f], [uv], len(P), {int(a): int(a) for a in ids}, P[ids].copy(), R[ids].copy(); nr = 9; lieu = lambda j: np.stack([.7975 + .18 * np.sin(np.clip(th, -np.pi / 2, np.pi / 2)), np.full(len(th), .437 - .134 * j / nr)], 1)
    B = coo_matrix((np.ones(2 * len(bord)), (np.searchsorted(ids, np.r_[bord[:, 0], bord[:, 1]]), np.searchsorted(ids, np.r_[bord[:, 1], bord[:, 0]]))), (len(ids), len(ids))).tocsr(); bd = np.asarray(B.sum(1)); av = lieu(0)
    for j in range(1, nr + 1):
        x = x + [0, 0, -.0135]; r = r + A(0, 0, -.0135); x = poser(x, .0016 + .0004 * j, 8)
        for _ in range(3):
            x = x * .5 + .5 * (B @ x) / bd
        ap = lieu(j); neuf = {int(a): n0 + (j - 1) * len(ids) + i for i, a in enumerate(ids)}; ia, ib = np.searchsorted(ids, bord[:, 0]), np.searchsorted(ids, bord[:, 1]); Fc.append(np.array([[prec[b], prec[a], neuf[a], neuf[b]] for a, b in bord.tolist()])); Fu.append(np.stack([av[ib], av[ia], ap[ia], ap[ib]], 1)); Ls.append(x.copy()); Lr.append(r.copy()); prec = neuf; av = ap
    R, P, f, uv = np.vstack(Lr).astype(F), np.vstack(Ls).astype(F), np.vstack(Fc), np.vstack(Fu).astype(F); fs = np.r_[fs, np.full(len(f) - len(fs), 35)]; np.savez(CACHE, r=R, p=P, f=f, uv=uv, fs=fs); visage._T = R, P, f, uv, fs; return visage._T


# ---------------------------------------------------------------- paint
class Garde(Peau):
    """Canvas that keeps what the original recipe computes, so that a second pass can go on from there."""
    dernier = None
    def __init__(self, *a, **k):
        super().__init__(*a, **k); Garde.dernier = self
    def normal(self, h, k=1.0):
        self.h = np.asarray(h); return np.zeros((2, 2, 3), F)


def premiere(module, fn):
    """Runs an original painting function without writing anything: (canvas, linear colour, height in m, occlusion, roughness) per texel."""
    pris = {}; av = module.Peau, module.write; module.Peau = Garde; module.write = lambda p, a, *k: pris.__setitem__(os.path.basename(p).split("_")[-1], a)
    try:
        fn()
    finally:
        module.Peau, module.write = av
    c = Garde.dernier; lire = lambda a: a.reshape(-1, 3)[c.idx].astype(F); s = lire(pris["albedo.webp"]); col = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4).astype(F); orm = lire(pris["orm.webp"]); return c, col, c.h.ravel().astype(F), orm[:, 0].copy(), orm[:, 1].copy()


def reseau(r, fq, sd, larg, tors=.35):
    """Branching veins: borders of warped cells, broken up so that they come and go."""
    m = float(np.mean(fq)); w = r + np.stack([noise(r, m * .8, sd + k, 3) for k in range(3)], 1) * (tors / m); f1, f2, _ = cells(w, fq, sd + 5); d = (f2 - f1); return np.exp(-(d / larg) ** 2) * ss(noise(r, m * .45, sd + 6, 2), -.25, .35)


def finir(c, nom, col, h, occ, ro, n, k=1.15):
    write(TEX + nom + "_albedo.webp", srgb(c.full(np.clip(col, .002, 1))), 94); write(TEX + nom + "_normal.webp", Peau.normal(c, h, k) * .5 + .5, 95); write(TEX + nom + "_orm.webp", c.full(np.stack([np.clip(occ, 0, 1), np.clip(ro, .05, 1), np.zeros_like(occ)], 1)), 91, min(n, 2048)); print("ok", nom, flush=True)


def chair(r, col, h, ro, force, dos, n2, veine=1.0, fv=1.0):
    """What old, cold, unwashed skin has everywhere. force: 0..1 where it may show; dos: where veins stand out."""
    m = reseau(r, 58, 210, .16, .5); mar = ss(noise(r, 17, 211, 3), -.2, .5); mix(col, m * mar * force * .42, (.115, .058, .072))                                            # marbling of blood that no longer moves
    mix(col, ss(noise(r, 21, 215, 3) + .3 * n2, .22, .75) * force * .45, (.125, .088, .088)); mix(col, ss(noise(r, 28, 216, 3), .30, .85) * force * .40, (.165, .150, .105))   # bruises, blue then yellow
    v1, v2 = reseau(r, 44 * fv, 220, .070, .9), reseau(r, 95 * fv, 230, .085, .9); v = np.clip(np.maximum(v1, v2 * .7) * dos * veine, 0, 1); mix(col, v * .62, (.052, .060, .082)); h += (np.sqrt(v) * .00016 * force).astype(F)
    f1, _, i = cells(r + (noise(r, 300, 241) * .0010)[:, None], 160, 240); g = (i > .955) * force; croute = g * (1 - ss(f1, .16, .30)); halo = g * (1 - ss(f1, .22, .48)); mix(col, halo * .55, (.200, .055, .040)); bosse = np.clip(croute * (1 + .6 * noise(r, 900, 242, 3)), 0, 1.4); mix(col, np.clip(bosse, 0, 1) * .92, (.034, .012, .009)); h += bosse * .00030; ro += bosse * .10                    # scabs
    e = noise(r, 130, 250, 4); pel = np.exp(-((e - .22) / .020) ** 2) * ss(noise(r, 22, 251, 2), .05, .5) * force; mix(col, pel * .5, (.400, .335, .250)); h += (ss(e, .18, .22) * ss(noise(r, 22, 251, 2), .05, .5) * force * .00007).astype(F); return col, h, ro                 # peeling


def tete(n):
    R, P, f, uv, fs = visage.tete(); c, col, h, occ, ro = premiere(visage, lambda: visage.peindre(n)); r = c.rest; bag, sock, ear = c.extra.T; X, Y, Z = np.abs(r[:, 0]), r[:, 1], r[:, 2]; peau = np.clip((1 - bag) * (1 - sock), 0, 1); n1, n2, n3 = noise(r, 34, 301, 4), noise(r, 95, 302, 4), noise(r, 300, 303, 3)
    front = 1 - ss(Y, .055, .085); cou = ss(-Z, .105, .135); scalp = np.maximum(ss(Z, .075, .098), ss(Y, .045, .075) * ss(Z, .0, .03)) * (1 - ear); mx, mz = r[:, 0], Z - visage.MOUTH; rho = np.hypot(mx / 1.75, mz); levre = (1 - ss(rho, .0050, .0085)) * front; yeux = np.hypot((X - .0323) / 1.18, Z + .001); loin = ss(yeux, .017, .026) * (1 - levre)
    tempe = np.exp(-(((X - .066) / .020) ** 2 + ((Z - .020) / .034) ** 2)) + .8 * np.exp(-(((X - .030) / .022) ** 2 + ((Z - .060) / .024) ** 2)); dos = np.clip(tempe + cou * .95 + .35 * np.exp(-(((X - .052) / .016) ** 2 + ((Z + .060) / .024) ** 2)), 0, 1) * peau * loin
    lum = col.mean(1, keepdims=True); col = (col + (lum * A(1.00, .985, .93) - col) * (.26 * peau)[:, None]).astype(F)                                              # colder, less rosy
    col, h, ro = chair(r, col, h, ro, (peau * loin * (.55 + .45 * cou)).astype(F), dos.astype(F), n2)
    z_ = np.exp(-(((X) / .016) ** 2 + ((Z + .036) / .020) ** 2)) + np.exp(-(((X - .040) / .017) ** 2 + ((Z + .036) / .018) ** 2)) + .5 * np.exp(-((Z - .055) / .025) ** 2) * front; f1, _, i = cells(r, 1150, 310); po = (1 - ss(f1, .10, .34)) * (i > .30) * np.clip(z_, 0, 1) * peau * (1 - levre); h -= po * .000085; mix(col, po * .55, (.070, .044, .032))                                    # open pores
    cav, cav2 = c.cavity(h * 1e3, .45), c.cavity(h * 1e3, 1.6); mix(col, np.clip(-cav * 9, 0, 1) * peau * .62, (.034, .023, .018)); mix(col, np.clip(-cav2 * 5, 0, 1) * peau * .35, (.045, .031, .024)); mix(col, np.clip(cav * 5 - .15, 0, 1) * peau * .22, (.330, .262, .190))   # soot stays in the wrinkles, ridges are rubbed clean
    suie = np.clip(ss(n1 + .5 * n2, .02, .75) * .55 + ss(np.abs(Z - .078) * -1, -.030, -.004) * front * .55 + ss(X, .058, .082) * front * .45 + cou * ss(n2 + n1, -.4, .5) * .55, 0, .85) * peau * (1 - levre); mix(col, suie * .62, (.060, .044, .033))
    coul = np.exp(-((r[:, 0] + .010 - .004 * noise(r, (1, 1, 45), 320)) / .0035) ** 2) * ss(-Z, .150, .165) * (Y < .12) * np.clip(.3 + 1.2 * noise(r, (420, 160, 18), 321, 2), 0, 1); mix(col, coul * .75, (.050, .012, .009))                        # what ran from the chin down to the chest
    tt = visage.tattoo(r) * np.clip(.72 + .35 * n2 + .25 * n3, 0, 1); mix(col, tt * .55, (.018, .034, .038))
    gras = np.clip(np.exp(-(X / .030) ** 2) * front * ss(Z, -.060, -.020) + .8 * np.exp(-(((X - .044) / .016) ** 2 + ((Z + .028) / .014) ** 2)), 0, 1) * peau; ro = ro - gras * .13 + n3 * .05 + suie * .10 + po * .1; ro = ro + (1 - gras) * .04 * peau
    occ = occ * (1 - .30 * np.clip(-cav2 * 3, 0, 1) * peau); finir(c, "teryel_tete", col, h, occ, ro, n, 1.25)


def main_(n, bones):
    c, col, h, occ, ro = premiere(mains, lambda: mains.peindre_main(n, bones)); r = c.rest; src = mains.source()[4:]; _, _, k = mains.relief_main(r, src); n1, n2, n3 = noise(r, 34, 401, 4), noise(r, 95, 402, 4), noise(r, 300, 403, 3); fing = k["fing"].astype(F); dos = ss(k["side"], -.15, .35); J, wr, el = src
    lum = col.mean(1, keepdims=True); col = (col + (lum * A(1.0, .985, .94) - col) * .28).astype(F); dip = np.zeros(len(r), F)
    for i in list(range(4)) + ["t"]:
        d, t = mains.seg(r, J[i][0], J[i][3]); m = d < .016; dip[m] = np.maximum(dip[m], ss(t[m] + .10 * n2[m], .10, .55))
    dip *= fing; col, h, ro = chair(r, col, h, ro, (1 - dip * .85).astype(F), (dos * (1 - fing * .6)).astype(F), n2, 1.0, 1.15); h += (k["vein"] * .00022).astype(F); art = np.exp(-(k["near"] / .0060) ** 2) * (dos > .3)
    fi = reseau(r, (260, 260, 520), 410, .10, .7) * art; mix(col, np.clip(fi * 1.5, 0, 1) * .85, (.120, .014, .010)); h -= fi * .00028; mix(col, art * (1 - fi) * .30, (.170, .080, .062))                                                                             # knuckles split and bleed
    cav, cav2 = c.cavity(h * 1e3, .45), c.cavity(h * 1e3, 1.6); mix(col, np.clip(-cav * 8, 0, 1) * .60, (.024, .017, .014)); mix(col, np.clip(cav * 5 - .1, 0, 1) * .22, (.300, .235, .168)); mix(col, np.clip(cav * 7 - .1, 0, 1) * dip * .40, (.130, .078, .052)); mix(col, ss(n1 + .5 * n2, .0, .7) * .45, (.060, .044, .033))
    sang = dip * ss(noise(r, 75, 420, 3) + .35 * n3, .05, .45); mix(col, dip * .72, (.019, .012, .010)); mix(col, sang * .40, (.034, .008, .006)); ro = ro + dip * .10 - sang * .10 + n3 * .05 + np.clip(-cav * 2, 0, .12); finir(c, "teryel_main", col, h, occ * (1 - .3 * np.clip(-cav2 * 3, 0, 1)), ro, n, 1.25)


if __name__ == "__main__":
    from teryel import BONES, YEUX
    n = 2048 if "vite" in sys.argv else 4096; tout = not {"tete", "mains", "pieds"} & set(sys.argv); buste(BONES, YEUX, "buste" in sys.argv)
    if tout or "tete" in sys.argv:
        tete(n)
    if tout or "mains" in sys.argv:
        main_(n, BONES)
