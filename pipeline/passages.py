"""Doors: too low and too narrow for her. She takes the lintel, stoops under it, and the room sees her fingers first.

All lengths here are those of the third version; the fourth one is enlarged by 1.2 at the end: a lintel at 2.05 m in the game is LINTEAU here.
The door starts 1 m in front of the root (x 1.2 = 1.20 m in the game) and is centred on her path.
"""
import mouvements as M
from mouvements import *

K = 1.2
LINTEAU, EPAISSEUR, LARGEUR = 2.05 / K, .20 / K, .82 / K                          # rooms of the house
L_VIEUX, E_VIEUX, W_VIEUX = 1.87 / K, .68 / K, .90 / K                            # old house
MUR = (.42, .34, .25)


def cadre(a, lint, ep, large, y0=1.0, haut=2.4):
    w = large / 2; a.decor = [((-w - .5, -y0 - ep, 0), (-w, -y0, haut), MUR), ((w, -y0 - ep, 0), (w + .5, -y0, haut), MUR), ((-w, -y0 - ep, lint), (w, -y0, haut), MUR)]; a.porte = (lint, ep, large, y0)


_ECH = None


def _echantillon():
    """Points of her trunk, head and shoulders, for the clearance under the lintel."""
    global _ECH
    if _ECH is None:
        V, F_, J, W, C, noms = peau(); g = np.array([n in ("hips", "spine", "chest", "clavL", "clavR", "armL", "armR", "neck", "head", "jaw") for n in noms]); p = J[np.arange(len(V)), W.argmax(1)]; k = np.nonzero(g[p])[0][::7]; _ECH = V[k], J[k], W[k], noms, ~np.isin(np.array(noms)[p[k]], ("armL", "armR"))
    return _ECH


def gene(a):
    """For each frame: how far she goes into the lintel, into the left and into the right jamb (metres, negative when clear)."""
    V, J, W, noms, tronc = _echantillon(); lint, ep, large, y0 = a.porte; out = np.full((a.n, 3), -1.0)
    for i in range(a.n):
        X = deformer(V, J, W, noms, a.G, a.P, SQ.tete, i); m = (X[:, 1] < -y0 + .005) & (X[:, 1] > -y0 - ep - .005)
        if m.any():
            x = X[m]; out[i, 0] = x[:, 2].max() - lint; m &= tronc                # the sleeves are cloth, they may brush the jambs
            if m.any():
                x = X[m]; out[i, 1:] = x[:, 0].max() - large / 2, -x[:, 0].min() - large / 2
    return out


def se_glisser(a, marge=.004, tours=9, plie=.70, large=True, r=6, s=4):
    """Bends the back and lowers the hips, just enough and just in time, until nothing goes through the frame."""
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(tours):
        a.resoudre(); g = gene(a); f = lambda x, r, s: gaussian_filter1d(maximum_filter1d(np.maximum(x, 0), 2 * r + 1, mode="nearest"), s, mode="nearest"); q = f(g[:, 0] + marge, r, s); a.dt += np.degrees(np.minimum(q, .25) * plie / .62) * .9; a.tt -= np.degrees(np.minimum(q, .25) * plie / .62) * .15; a.bassin[:, 2] -= q * (1 - plie); a.bassin[:, 1] += q * plie * .25
        if large:
            u, v = f(g[:, 1] + marge, r, s), f(g[:, 2] + marge, r, s); a.bassin[:, 0] -= (u - v) * .8; a.dl += np.sign(a.sens) * np.degrees(np.minimum(np.minimum(u, v), .12)) * 3.4
    a.resoudre(); return gene(a)


PLI = dict(R=A([[84, 0, 0], [66, 12, 0], [50, 25, 0], [9, 62, 0]]), L=A([[84, 6, 4], [66, 20, 2], [48, 34, 1], [2, 74, 0]])); TENDU = A([-20, 6, 6])      # how each finger folds round an edge: the first joint clears it, the next two lie flat on the far face


def au_linteau(a, n, x, prise, lache, z=None):
    """A hand hooked over the edge of the lintel: the palm under it, the fingers folded up on the room's side. prise, lache: (start, end) of the arrival and of the leaving; fingers land and leave one by one."""
    lint, ep, large, y0 = a.porte; c = SIGNE[n]; L = np.linalg.norm(SQ.bout["hand" + n] - SQ.tete["hand" + n]); y = -y0 - ep + L + .002; m = ss(a.t, prise[0], prise[1]) * (1 - ss(a.t, lache[1], lache[1] + .55)); des = .10 * (1 - ss(a.t, prise[0], prise[1])) + .05 * ss(a.t, lache[1], lache[1] + .4)
    a.tenir(n, np.stack([np.full(a.n, x), np.full(a.n, y) + .10 * (1 - m), np.full(a.n, (z or lint) - .036) - des], 1), m, unit(A(-c * .10, -1, .10)), A(0, .05, 1), A(c * .22, .8, -.55)); d = (prise[1] - prise[0]) * .35; e = (lache[1] - lache[0]) / 4
    w = np.stack([ss(a.t, prise[1] - .1 + d * (3 - i), prise[1] + .22 + d * (3 - i)) * (1 - ss(a.t, lache[0] + e * i, lache[0] + e * i + max(e, .08))) for i in range(4)], 1); a.doigts[n] = a.doigts[n] * (1 - m[:, None, None]) + m[:, None, None] * (TENDU + (PLI[n] - TENDU) * w[..., None]); a.pouce[n] = a.pouce[n] * (1 - m) - 14 * m; a.ecart[n] = a.ecart[n] + 4 * m; return m, w


def au_montant(a, n, z, prise, lache, avance=0.0):
    """A hand wrapped round the jamb of its own side, fingers folded on the room's face."""
    lint, ep, large, y0 = a.porte; c = SIGNE[n]; L = np.linalg.norm(SQ.bout["hand" + n] - SQ.tete["hand" + n]); y = -y0 - ep + L + .002; m = ss(a.t, *prise) * (1 - ss(a.t, *lache)); a.tenir(n, np.stack([np.full(a.n, c * (large / 2 - .034)) - c * .10 * (1 - m), np.full(a.n, y) - avance, np.full(a.n, z) + .05 * (1 - m)], 1), m, unit(A(0, -1, .16)), A(c, .05, 0), A(-c * .2, 1, -.5))
    w = np.stack([ss(a.t, prise[1] - .1 + .10 * i, prise[1] + .15 + .10 * i) * (1 - ss(a.t, lache[0] - .1, lache[0] + .15)) for i in range(4)], 1); a.doigts[n] = a.doigts[n] * (1 - m[:, None, None]) + m[:, None, None] * (TENDU + (PLI[n] - TENDU) * w[..., None]); a.ecart[n] = a.ecart[n] + 5 * m; return m


def _fin(a, t0, t1):
    """How much of the unfolding is done, vertebra after vertebra."""
    d = t1 - t0; return a.c((0, 0), (t0, 0), (t0 + .10 * d, .10), (t0 + .22 * d, .12), (t0 + .30 * d, .34), (t0 + .44 * d, .37), (t0 + .54 * d, .66), (t0 + .66 * d, .70), (t0 + .80 * d, .96), (t1, 1), (a.duree, 1))


def _lente(lint, ep, large, duree=10.0):
    """The slow way in. Same timing whatever the wall."""
    a = Acteur(duree); a.sens = 1; e = ep - EPAISSEUR; a.racine[:, 1] = -a.c((0, 0), (.3, 0), (1.5, .34), (2.4, .40 + .25 * e), (3.3, .62 + .70 * e), (4.9, .64 + .70 * e), (5.7, .96 + .85 * e), (6.6, 1.42 + e), (7.6, 1.86 + e), (8.4, 2.05 + e), (duree, 2.05 + e)); cadre(a, lint, ep, large); tenue(a, 24, (4, 6, 0)); a.suivre(1.75, .2, 8.4, traine=(.5, 0), ecart=.080, lever=.045)
    av = ss(a.t, 1.9, 3.2); fin = _fin(a, 6.0 if e < .1 else 5.45, 8.9); b = av * (1 - fin); grand = ss(a.t, .4, 1.5) * (1 - ss(a.t, 1.75, 2.8)); a.dt -= 11 * grand; a.bt -= 4 * grand; a.bassin[:, 2] += .035 * grand; a.bt += 6 * b; a.dt += 6 * b; a.bassin[:, 2] -= .02 * b; a.bassin[:, 1] += .06 * b
    au_linteau(a, "R", -.13, (.35, 1.15) if e < .1 else (1.75, 2.45), (5.8, 6.35)); au_montant(a, "L", 1.10, (2.5, 3.2), (5.9, 6.5))
    reg = a.r(a.c((0, 0), (2.9, 0), (3.35, -30), (4.05, -38), (4.6, 28), (4.95, 36), (5.05, 4), (6.6, 6), (7.4, 0), (duree, 0)), 5, .62); a.tl += reg; a.yeux[:, 0] = np.clip(-.35 * np.gradient(reg, a.t), -14, 14); a.tt += -26 * b * ss(a.t, 2.9, 3.4); a.tr += 10 * b + a.r(a.c((0, 0), (5.0, 0), (5.1, 20), (6.2, 22), (6.9, 0), (duree, 0)), 5, .5); a.cou[:] = .5
    v = np.abs(np.gradient(a.racine[:, 1], a.t)); racle = av * (1 - ss(a.t, 6.7, 7.2)) * np.minimum(v / .4, 1) * ss(a.t, 5.0, 5.4); a.bassin[:, 2] += racle * (.006 * np.sin(a.t * 41) + .004 * np.sin(a.t * 67)); a.dr += racle * 1.2 * np.sin(a.t * 37)
    a.dl += 24 * np.exp(-((a.t - 5.9) / .55) ** 2) - 8 * np.exp(-((a.t - 7.0) / .45) ** 2); a.br += 5 * np.exp(-((a.t - 6.2) / .6) ** 2); os_ = coup(a.t, 7.24, .05, .3) + coup(a.t, 7.66, .05, .3) + coup(a.t, 8.10, .05, .3); a.dr += 5 * os_; a.tl += 9 * os_; a.machoire += 4 + 7 * ss(a.t, 3.0, 3.6) * (1 - ss(a.t, 5.2, 5.8)) + 8 * os_; a.levre -= 3 * ss(a.t, 4.9, 5.1) * (1 - ss(a.t, 6, 6.6))
    a.respirer(.28, .9); d = {n: a.doigts[n].copy() for n in "LR"}; a.doigts_vivants(7, .6, 9); k = {n: (a.main[n]["w"] > .05)[:, None, None] for n in "LR"}; a.doigts = {n: np.where(k[n], d[n], a.doigts[n]) for n in "LR"}; a.gene = se_glisser(a); return a


def _chasse(lint, ep, large, duree=1.5):
    """Chasing: the hand hits the lintel first, she swings under it, the shoulder knocks the jamb, and she is in."""
    a = Acteur(duree); a.sens = -1; e = ep - EPAISSEUR; f = duree / 1.5; a.racine[:, 1] = -a.r(a.c((0, -.09), (.28 * f, .82), (.52 * f, 1.20 + .4 * e), (.74 * f, 1.52 + .8 * e), (1.0 * f, 2.05 + e), (duree, 3.45 + e)), 9, .95); a.racine[:, 1] -= a.racine[0, 1]; cadre(a, lint, ep, large, 1.15); t = a.t / f
    a.bt += 18; a.dt += 24; a.bassin[:, 2] -= .10; a.tt += -4; a.tr += 8; a.machoire += 18 + 20 * a.r(ss(t, .72, .92), 6, .6); a.levre -= 4 + 5 * ss(t, .7, .9); b = ss(t, .14, .42) * (1 - ss(t, .80, 1.12)); a.bt += 6 * b; a.dt += 6 * b; a.bassin[:, 2] -= .04 * b; a.tt += -16 * b
    a.pied["L"]["p"][:, 1] = .30; a.pied["R"]["p"][:, 1] = -.42; a.suivre(.62 * f, 0, duree, ecart=.075, lever=.17, appui=.44, premier="L", tangage=34, ouverture=6, fin=False)
    for n in "LR":
        c = SIGNE[n]; s_ = np.sin(2 * np.pi * t / .62 + (0 if n == "L" else np.pi) + .8) * (1 - b); a.mou[n] = (4.5, .6); a.bras[n] = [30 + 34 * s_ + 40 * ss(t, .85, 1.05), 15 + 6 * s_ ** 2, np.full(a.n, 8.0), 44 - 18 * s_]; a.griffes(n, .85); a.ep[n][0] += 9; a.ep[n][1] += 12
    a.bl += 9 * np.sin(2 * np.pi * t / .62) * (1 - b); a.dl -= 16 * np.sin(2 * np.pi * t / .62) * (1 - b)
    lint, ep, large, y0 = a.porte; g = {n: a.doigts[n].copy() for n in "LR"}; L = np.linalg.norm(SQ.bout["handR"] - SQ.tete["handR"]); m = ss(t, .10, .25) * (1 - ss(t, .72, .84)); a.tenir("R", np.stack([np.full(a.n, -.12), np.full(a.n, -y0 - ep + L + .002), np.full(a.n, lint - .036)], 1), m, unit(A(.10, -1, .10)), A(0, .05, 1), A(-.25, .8, -.55)); w = ss(t, .20, .27)[:, None, None]; a.doigts["R"] = g["R"] * (1 - m[:, None, None]) + m[:, None, None] * (A(-24, 10, 8) * (1 - w) + PLI["R"] * w); a.ecart["R"] = a.ecart["R"] * (1 - m) + 7 * m
    m2 = ss(t, .30, .44) * (1 - ss(t, .78, .90)); a.tenir("L", np.stack([np.full(a.n, large / 2 - .034), np.full(a.n, -y0 - ep + L + .002), np.full(a.n, 1.18)], 1), m2, unit(A(0, -1, .16)), A(1, .05, 0), A(-.2, 1, -.5)); w = ss(t, .40, .47)[:, None, None]; a.doigts["L"] = g["L"] * (1 - m2[:, None, None]) + m2[:, None, None] * (A(-20, 10, 8) * (1 - w) + PLI["L"] * w)
    ch = coup(t, .235, .03, .16) + 1.3 * coup(t, .56, .03, .20); a.dr += 7 * ch * np.cos((t - .23) * 60) - 9 * coup(t, .56, .04, .25); a.tr += 8 * coup(t, .56, .05, .25); a.tl += -6 * coup(t, .56, .04, .2) + 3 * np.sin(a.t * 40) * ss(t, .75, .9); a.dl += 30 * np.exp(-((t - .58) / .16) ** 2); a.gene = se_glisser(a, tours=9, plie=.6, r=2, s=1.6); return a


@clip()
def passe_porte_lent():
    """Une porte de la maison (linteau à 2,05 m, 1,20 m devant la racine, mur de 20 cm). Quatre doigts passent par-dessus le linteau, un par un. Puis la tête descend dessous. Elle s'arrête, pliée, et regarde la pièce d'un bord à l'autre. L'épaule passe d'abord, la robe frotte les deux montants, et elle se déplie de l'autre côté, vertèbre par vertèbre."""
    return _lente(LINTEAU, EPAISSEUR, LARGEUR)


@clip()
def passe_porte_chasse():
    """La même porte en pleine poursuite (linteau à 2,05 m, 1,38 m devant la racine), en 1,5 s : la main claque sur le linteau, elle se balance dessous sans s'arrêter, l'épaule cogne le montant, et elle repart en courant, la mâchoire ouverte."""
    return _chasse(LINTEAU, EPAISSEUR, LARGEUR)


@clip()
def passe_porte_ancienne():
    """La porte de la vieille maison, plus basse (linteau à 1,87 m, 1,20 m devant la racine, mur de 68 cm) : comme `passe_porte_lent`, mais pliée en deux sur toute l'épaisseur du mur ; le dos racle le linteau quand elle se relève."""
    return _lente(L_VIEUX, E_VIEUX, W_VIEUX, 10.6)


@clip()
def passe_ancienne_chasse():
    """La porte de la vieille maison en pleine poursuite, en 1,8 s (linteau à 1,87 m, 1,38 m devant la racine)."""
    return _chasse(L_VIEUX, E_VIEUX, W_VIEUX, 1.8)


@clip()
def plie_porte():
    """Trop grande pour cette pièce : elle ne passe que la tête et un bras (linteau à 2,05 m, 1,20 m devant la racine). Le bras se déplie dans la pièce, la main tâte l'air et le sol, s'arrête. Elle renifle. Elle retire le bras, puis la tête ; les doigts quittent le linteau en dernier. Pour la cuisine et la salle d'eau."""
    a = Acteur(12.0); a.sens = 1; a.racine[:, 1] = -a.c((0, 0), (.3, 0), (1.5, .34), (2.4, .40), (3.3, .60), (8.9, .60), (10.4, .16), (11.2, 0), (12, 0)); cadre(a, LINTEAU, EPAISSEUR, LARGEUR); tenue(a, 24, (4, 6, 0)); grand = ss(a.t, .4, 1.5) * (1 - ss(a.t, 1.75, 2.8)); a.dt -= 11 * grand; a.bt -= 4 * grand; a.bassin[:, 2] += .035 * grand; a.suivre(1.75, .2, 3.3, ecart=.080, lever=.045); a.suivre(1.5, 8.9, 11.4, ecart=.085, lever=.045, tangage=-12, premier="R")
    b = ss(a.t, 1.9, 3.2) * (1 - ss(a.t, 8.7, 10.1)); o = a.r(ss(a.t, 4.2, 5.3) * (1 - ss(a.t, 8.0, 8.8)), 2.2, .6); a.bt += 7 * b + 8 * o; a.dt += 10 * b + 22 * o; a.bassin[:, 2] -= .03 * b + .13 * o; a.bassin[:, 1] += .06 * b + .05 * o; a.tt -= 20 * o; au_linteau(a, "R", -.13, (.35, 1.15), (10.2, 11.1))
    bx = a.c((0, .20), (4.4, .20), (5.3, .34), (6.1, -.02), (6.8, .30), (7.3, .12), (8.6, .16), (12, .2)); bz = a.c((0, .8), (4.2, .95), (5.2, .90), (6.0, .48), (6.7, .42), (7.2, .72), (8.4, 1.0), (12, .8)); by = -1.0 - .52 * o; a.tenir("L", np.stack([a.r(bx, 2, .6), by, a.r(bz, 2, .6)], 1), ss(a.t, 3.6, 4.5) * (1 - ss(a.t, 8.6, 9.6)), unit(A(.10, -1, -.22)), unit(A(-.15, -.2, -1)), A(.7, .6, .5))
    w = np.stack([np.sin(a.t * 2.6 - i * .6) for i in range(4)], 1); g = a.doigts["L"]; oo = np.clip(o, 0, 1)[:, None, None]; a.doigts["L"] = g * (1 - oo) + oo * (A(-10, 22, 24) + 14 * w[..., None] * A(1, .9, .6)); a.ecart["L"] = a.ecart["L"] + 8 * oo[:, 0, 0]; a.dl += -16 * np.clip(o, 0, 1.1); a.dr += 5 * o
    sn = coup(a.t, 7.25, .07, .18) + coup(a.t, 7.55, .06, .18) + .8 * coup(a.t, 7.95, .1, .35); reg = a.r(a.c((0, 0), (2.9, 0), (3.35, 32), (4.0, 38), (4.5, 8), (5.6, 6), (6.5, -26), (7.1, -30), (7.2, 2), (8.7, 4), (10, 0), (12, 0)), 5, .62); a.tl += reg; a.tt += -24 * b * ss(a.t, 2.9, 3.4) - 6 * sn; a.tr += 9 * b + a.r(a.c((0, 0), (7.15, 0), (7.25, 24), (8.6, 25), (9.2, 0), (12, 0)), 5, .5); a.yeux[:, 0] = np.clip(-.35 * np.gradient(reg, a.t), -14, 14); a.machoire += 5 + 8 * b + 5 * sn; a.levre -= 4 * sn; a.cou[:] = .5
    a.respirer(.26, .9); d = {n: a.doigts[n].copy() for n in "LR"}; a.doigts_vivants(7, .6, 5); a.doigts = {n: np.where((a.main[n]["w"] > .05)[:, None, None], d[n], a.doigts[n]) for n in "LR"}; a.gene = se_glisser(a); return a
