"""Teryel's movements. Each function writes one clip; `python pipeline/mouvements.py` solves them all into build/mouvements.npz.

python pipeline/mouvements.py planche out.png marche [t0,t1,...]     contact sheet of one clip
"""
from acteur import *

CLIPS = {}


def clip(boucle=False, note=""):
    def f(fn):
        CLIPS[fn.__name__] = dict(fn=fn, boucle=boucle, note=note or (fn.__doc__ or "").strip()); return fn
    return f


def tenue(a, courbe=24, tete=(4, 9, 0), garde=0.0):
    """Her way of standing: bent back, one shoulder low, neck stretched forward and the chin up, weight on the right leg, arms too long left hanging."""
    courbe = courbe * (.70 if QUATRE else 1)                                     # the fourth one stands taller, her weight in the shoulders
    a.bt = a.bt + courbe * .28; a.dt = a.dt + courbe * .72; a.dr = a.dr - 4; a.dl = a.dl + 5; a.br = a.br + 2; a.tt = a.tt + tete[0]; a.tr = a.tr + tete[1]; a.tl = a.tl + tete[2]; a.bassin = a.bassin + A(-.018, .055, -.055); a.cou = np.full(a.n, .42)
    a.ep["L"][0] = a.ep["L"][0] - 4; a.ep["R"][0] = a.ep["R"][0] + 7; a.ep["L"][1] = a.ep["L"][1] + 9; a.ep["R"][1] = a.ep["R"][1] + 6; a.bras["L"][0] = a.bras["L"][0] + 9; a.bras["R"][0] = a.bras["R"][0] + 3; a.bras["L"][3] = a.bras["L"][3] + 6; a.bras["R"][3] = a.bras["R"][3] + 16
    return a


@clip(True)
def attente():
    """Debout, elle respire. Le cou craque, la tête se remet d'aplomb par à-coups. Les doigts ne s'arrêtent jamais."""
    a = tenue(Acteur(8.0, True)); a.respirer(.25); a.doigts_vivants(10, .5, 3); bal = a.b(.13, 1, 5); a.bassin[:, 0] += .016 * bal; a.br = a.br + 1.4 * bal; a.dr = a.dr - 1.8 * bal; a.bassin[:, 1] += a.b(.16, .008, 6)
    k = a.c((0, 0), (4.7, 0), (4.80, 24), (5.10, 24), (5.17, 9), (5.55, 10), (5.62, 31), (6.0, 30), (6.9, 0), (8, 0)); a.tr = a.tr + a.r(k, 5, .5); a.tl = a.tl + a.b(.10, 6, 8) - .35 * k; a.tt = a.tt + a.b(.12, 2.5, 9) - .12 * k; a.machoire = a.machoire + 7 * coup(a.t, 4.78, .05, .4) + 9 * coup(a.t, 5.6, .05, .5); a.dr = a.dr + .10 * a.r(k, 3, .4)
    return a


@clip(True)
def marche():
    """Marche lourde : la jambe gauche traîne, le corps tombe dessus à chaque pas, la tête reste fixe. 0,55 m/s."""
    a = Acteur(2.2, True); v = .55; ph, g = a.allure(v, 2.2, ecart=.085, lever=.050, appui=.64, decal=.46, traine=(.85, 0), talon=4, pointe=30, ouverture=(16, 5), retard=(-.05, .05)); tenue(a, 30, (2, 11, 0)); p = 2 * np.pi * (ph - .02)
    a.bassin[:, 0] += .034 * (a.r(g, 1.8, .5) - .5) * 2; ch = np.exp(-(((ph + .02) % 1 - .10) / .10) ** 2); a.bassin[:, 2] -= .040 * a.r(ch, 2.6, .35) + .012 * np.cos(2 * p); a.br = a.br - 5.5 * a.r(ch, 2.4, .4) + 2 * np.sin(p); a.bl = a.bl + 8 * np.sin(p + 2.2); a.dl = a.dl - 13 * np.sin(p + 2.0); a.dt = a.dt + 5 * a.r(ch, 2.2, .35); a.dr = a.dr + 6 * a.r(ch, 1.9, .4)
    a.tr = a.tr - 2.5 * a.r(ch, 2.4, .3); a.tt = a.tt + 2.5 * a.r(ch, 2.0, .3); a.bras["L"][0] = a.bras["L"][0] - 13 * np.sin(p + 2.4); a.bras["R"][0] = a.bras["R"][0] + 17 * np.sin(p + 2.3); a.bras["R"][3] = a.bras["R"][3] + 7 * np.sin(p + 1.6); a.doigts_vivants(8, .8, 5); a.machoire = a.machoire + 4 + 4 * a.r(ch, 3, .4); return a


@clip(True)
def ecoute():
    """Elle écoute : plus rien ne bouge, sauf la tête, par à-coups d'oiseau. La main droite reste en l'air."""
    a = tenue(Acteur(7.0, True), 27, (6, 0, 0)); a.respirer(.15, .4); K = [(0, 14), (1.2, 14), (1.27, -22), (3.1, -24), (3.17, -8), (3.6, -8), (3.66, 33), (5.9, 35), (6.0, 14), (7, 14)]; k = a.r(a.c(*K), 6, .55); l = a.r(a.c((0, -10), (1.2, -10), (1.27, 34), (3.1, 36), (3.17, 14), (3.6, 14), (3.66, -30), (5.9, -34), (6.0, -10), (7, -10)), 6, .55)
    a.tr += k; a.tl += l; a.tt += -.10 * np.abs(k); a.dl += .15 * a.r(l, 1.5, .8); a.machoire += 5 + a.b(.3, 1.5, 4)
    a.bras["R"] = [np.full(a.n, 34.0) + a.b(.2, 1.5, 2), np.full(a.n, 16.0), np.full(a.n, 10.0), np.full(a.n, 62.0)]; a.poignet["R"][0] += 28; a.doigts["R"] = np.tile(A(4, 20, 16), (a.n, 4, 1)) + np.arange(4)[None, :, None] * 3.0; m = np.stack([coup(a.t, 1.3 + .07 * i, .05, .3) + coup(a.t, 3.7 + .06 * i, .05, .3) for i in range(4)], 1); a.doigts["R"] = a.doigts["R"] + m[..., None] * 14
    return a


@clip(True)
def traque():
    """À l'affût : pliée en deux, elle pose la pointe du pied d'abord, sans bruit. Les mains tâtent l'air devant elle, la tête flotte à hauteur constante. 0,45 m/s."""
    a = Acteur(2.8, True); v = .45; ph, g = a.allure(v, 2.8, ecart=.12, lever=.10, appui=.66, talon=-14, pointe=22, avance=.05, ouverture=(14, 14)); p = 2 * np.pi * ph; a.bt += 24; a.dt += 40; a.bassin += A(0, .16, -.25); a.bassin[:, 0] += .045 * (a.r(g, 1.2, .8) - .5) * 2; a.bassin[:, 2] += .012 * np.cos(2 * p + .4); a.br += 3 * np.sin(p); a.bl += 9 * np.sin(p + 2.2); a.dl -= 15 * np.sin(p + 2.0); a.dr += 5 * np.sin(p + .3)
    a.tt += 6; a.tr += 13; a.tl += 6 * np.sin(p * 1.0 + .5); a.machoire += 6; a.cou[:] = .45
    for j, n in enumerate("LR"):
        c = SIGNE[n]; q = p + np.pi * j; b = a.vers_monde(A(c * .27, -.66, .66)) + np.stack([c * .06 * np.sin(q + 1), -.13 * np.sin(q + 2.3), .07 * np.cos(q + 2.3)], 1); a.main[n] = dict(p=a.r(b - a.racine, 1.6, .6) + a.racine, w=1.0, pole=A(c * .8, .75, .25), vers=unit(A(c * .10, -1, -.05)[None] + np.stack([0 * q, 0 * q, .45 * np.cos(q + 1.4)], 1)), paume=A(-c * .25, -.1, -1)); w = np.stack([np.sin(q - i * .45 + 2.6) for i in range(4)], 1); a.doigts[n] = np.stack([-4 + 14 * w, 12 + 12 * w, 14 + 10 * w], -1); a.ecart[n][:] = 7
    return a


@clip(True)
def course():
    """Elle court : grandes foulées, buste jeté en avant, mains en râteau qui griffent l'air. 3,4 m/s."""
    a = Acteur(.8, True); v = 3.4; ph, g = a.allure(v, .8, ecart=.075, lever=.30, appui=.36, talon=8, pointe=52, avance=.10, ouverture=(6, 6)); p = 2 * np.pi * ph; a.bt += 20; a.dt += 26; a.bassin[:, 2] += -.10 + .055 * np.cos(2 * (p - 2 * np.pi * .43)); a.bassin[:, 1] -= .02; a.bl += 15 * np.sin(p + 2.0); a.dl -= 32 * np.sin(p + 1.9); a.br += 5 * np.sin(p); a.dr -= 7 * np.sin(p); a.dt += 5 * np.sin(2 * p + 1)
    a.tt += -4 + 2 * np.sin(2 * p); a.tr += 9; a.machoire += 20 + 5 * np.sin(2 * p); a.levre -= 4
    for j, n in enumerate("LR"):
        c = SIGNE[n]; q = p + np.pi * j; w = np.sin(q + 2.2); a.mou[n] = (4.5, .6); a.bras[n] = [32 - 46 * w, 16 + 6 * w, np.full(a.n, 8.0), 46 - 26 * w]; a.griffes(n, .85); a.poignet[n][0] += -22 + 24 * np.sin(q + 1.2); a.ep[n][0] += 9; a.ep[n][1] += 14 - 8 * w
    return a


@clip(True)
def quatre_pattes():
    """À quatre pattes, coudes et genoux écartés comme une araignée, le visage droit devant. Sert aussi au mur et au plafond en tournant l'acteur. 1,35 m/s."""
    a = Acteur(.96, True); v = 1.35; ph, g = a.allure(v, .96, ecart=.26, lever=.12, appui=.58, talon=-26, pointe=20, avance=-.18, ouverture=(38, 38)); a.allure_mains(v, .96, ecart=.33, avance=.62, appui=.58, decal=(.5, 0)); p = 2 * np.pi * ph; a.bt += 62; a.dt += 24; a.bassin += A(0, .30, -.50); a.bassin[:, 2] += .020 * np.cos(2 * p + .5); a.bassin[:, 0] += .030 * np.sin(p + .3); a.br += 7 * np.sin(p + .2); a.dr -= 13 * np.sin(p + .3); a.bl += 9 * np.sin(p + 1.8); a.dl -= 15 * np.sin(p + 1.8)
    for n in "LR":
        a.genou[n] = np.tile(A(SIGNE[n] * 1.6, -.6, .5), (a.n, 1)); a.ep[n][0] += 12
    a.tt += 2 + 3 * np.sin(2 * p); a.tr += 5 * np.sin(p + 2) + 6; a.cou[:] = .62; a.machoire += 15 + 4 * np.sin(2 * p + 1); a.levre -= 3; return a


@clip(True)
def recule():
    """Elle s'éloigne à reculons sans quitter le joueur des yeux, les mains tendues qui restent en arrière du mouvement. 0,42 m/s."""
    a = Acteur(2.6, True); v = -.42; ph, g = a.allure(v, 2.6, ecart=.09, lever=.045, appui=.66, talon=-16, pointe=6, ouverture=(10, 10)); tenue(a, 20, (6, 14, 0)); p = 2 * np.pi * ph; a.bassin[:, 0] += .03 * (a.r(g, 1.4, .7) - .5) * 2; a.bassin[:, 2] -= .02 + .012 * np.cos(2 * p); a.bl += 6 * np.sin(p + 1); a.dl -= 8 * np.sin(p + 1); a.br -= 3 * np.sin(p)
    for j, n in enumerate("LR"):
        c = SIGNE[n]; a.bras[n] = [40 + 6 * np.sin(p + j * np.pi), np.full(a.n, 13.0), np.full(a.n, 0.0), 30 + 8 * np.sin(p + j * np.pi + 1)]; a.poignet[n][0] += -14; a.ecart[n][:] = 7
    a.doigts_vivants(11, .7, 2); a.machoire += 3; return a


def _tourner(cote, angle, duree, pas):
    """The eyes, then the head, then the chest, then the feet."""
    a = tenue(Acteur(duree)); k = duree; s_ = cote; te = angle * s_; a.lacet = a.c((0, 0), (k * .30, 0), (k * .88, te), (k, te)); tete_ = a.r(a.c((0, 0), (k * .06, 0), (k * .22, min(angle, 85) * s_), (k * .55, min(angle * 1.05, angle + 8) * s_), (k * .9, te), (k, te)), 4, .6); a.tl += tete_ - a.lacet; buste = a.c((0, 0), (k * .16, 0), (k * .62, te), (k, te)); a.dl += np.clip(buste - a.lacet, -40, 40); a.yeux[:, 0] = 24 * s_ * (ss(a.t, 0, .08) - ss(a.t, k * .16, k * .35))
    for i, (n, t0, t1, f) in enumerate(pas):
        l = te * f; Rl = rot(HAUT, A(l))[0]; q = Rl @ (CHEVILLE[n] * [1, 1, 0]); a.pas(n, t0 * k, t1 * k, q[:2], l, .06); a.bassin[:, 0] += SIGNE[n] * -.030 * np.exp(-((a.t - (t0 + t1) / 2 * k) / (.12 * k)) ** 2)
    a.bassin[:, 2] -= .03 * np.exp(-((a.t - k * .55) / (.2 * k)) ** 2); a.respirer(.3); a.doigts_vivants(8, .6, 6); a.tr += 10 * s_ * np.exp(-((a.t - k * .25) / (.12 * k)) ** 2); return a


@clip()
def tourne_gauche():
    """Quart de tour à sa gauche : la tête d'abord, le corps suit."""
    return _tourner(1, 90, 1.7, [("L", .34, .55, .62), ("R", .52, .74, 1.0), ("L", .74, .92, 1.0)])


@clip()
def tourne_droite():
    """Quart de tour à sa droite."""
    return _tourner(-1, 90, 1.7, [("R", .34, .55, .62), ("L", .52, .74, 1.0), ("R", .74, .92, 1.0)])


@clip()
def demi_tour():
    """Demi-tour : la tête part seule jusqu'à regarder dans le dos, elle vous a vu, puis le corps se dévisse en trois pas."""
    a = tenue(Acteur(3.0)); a.lacet = a.c((0, 0), (1.25, 0), (2.45, 180), (3, 180)); te = a.r(a.c((0, 0), (.12, 0), (.50, 70), (.62, 72), (.86, 128), (1.0, 131), (1.06, 158), (1.5, 162), (2.2, 180), (3, 180)), 6, .6); a.tl += te - a.lacet; a.dl += np.clip(a.c((0, 0), (.35, 0), (1.0, 46), (1.9, 150), (2.4, 180), (3, 180)) - a.lacet, -50, 52); a.cou[:] = .5; a.tr += 16 * a.c((0, 0), (.6, 0), (1.05, 1), (1.6, 1), (2.4, 0), (3, 0)); a.machoire += 10 * coup(a.t, 1.05, .06, .5) + 5 * coup(a.t, .6, .05, .2)
    for n, t0, t1, f in (("L", 1.25, 1.65, .40), ("R", 1.55, 2.0, .75), ("L", 1.95, 2.35, 1.0), ("R", 2.3, 2.6, 1.0)):
        q = rot(HAUT, A(180 * f))[0] @ (CHEVILLE[n] * [1, 1, 0]); a.pas(n, t0, t1, q[:2], 180 * f, .055); a.bassin[:, 0] -= SIGNE[n] * .030 * np.exp(-((a.t - (t0 + t1) / 2) / .2) ** 2)
    a.bassin[:, 2] -= .05 * np.exp(-((a.t - 1.9) / .45) ** 2); a.respirer(.3); a.doigts_vivants(9, .7, 8); return a


@clip()
def arret_course():
    """Elle s'arrête net au bout de sa course : trois appuis qui dérapent, le buste part en avant, les bras passent devant, puis elle se redresse et cherche."""
    a = Acteur(2.2); y = a.c((0, 0), (.30, .92), (.62, 1.45), (.95, 1.62), (2.2, 1.62)); y = np.where(a.t < .3, 3.4 * a.t * (1 - .1 * a.t), y); a.racine[:, 1] = -y; e = ss(a.t, .1, .75); f = 1 - ss(a.t, 1.0, 2.0); a.bt += 20 - 22 * coup(a.t, .28, .22, .5) * 1.0; a.dt += 26 + 20 * a.r(coup(a.t, .55, .22, .5), 2.2, .4); a.bassin[:, 2] -= .10 + .16 * a.r(coup(a.t, .22, .25, .8), 2.4, .5) - .05 * ss(a.t, 1.2, 2.0); a.bassin[:, 1] += .16 * coup(a.t, .25, .25, .6) + .05 * ss(a.t, 1.1, 2); a.tt += -4 + 6 * ss(a.t, 1, 2)
    for n in "LR":
        q = a.pied[n]; y0 = dict(L=-.42, R=.30)[n]; q["p"][:, 1] = -y0 if False else q["p"][:, 1]
    a.pied["L"]["p"][:, 1] = -.55; a.pas("L", .0, .001, (.09, -.55), 8, 0, 0); a.pas("L", .32, .60, (.12, -1.78), 14, .12); a.pied["R"]["p"][:, 1] = .35; a.pas("R", .0, .30, (-.10, -1.30), -8, .16); m = a.t >= .30; a.pied["R"]["p"][m, 1] -= (.20 * ss(a.t, .30, .62))[m]; m = a.t >= .60; a.pied["L"]["p"][m, 1] -= (.10 * ss(a.t, .60, .90))[m]; a.pas("R", 1.15, 1.55, (-.10, -1.62 + .02), -10, .05)
    for n in "LR":
        c = SIGNE[n]; a.bras[n] = [20 - 40 * c * (1 - ss(a.t, 0, .4)) + 62 * a.r(coup(a.t, .42, .25, .7), 2, .4), 14 + 10 * coup(a.t, .4, .2, .7), np.full(a.n, 5.0), 40 - 14 * ss(a.t, 1, 2)]; a.griffes(n, .85 * (1 - .8 * ss(a.t, 1.1, 1.9)))
    a.tl += a.r(a.c((0, 0), (1.05, 0), (1.18, 38), (1.55, 40), (1.68, -34), (2.2, -36)), 5, .6); a.tr += a.c((0, 9), (1, 6), (1.2, -10), (1.7, 14), (2.2, 14)); a.machoire += 20 * (1 - ss(a.t, .8, 1.6)) + 4; return a


# ------------------------------------------------------------------ she looks for you
@clip()
def renifle():
    """Elle a senti quelque chose : elle s'avance, le nez levé, trois reniflements courts, la tête suit l'odeur, deux autres, puis elle se fige."""
    a = tenue(Acteur(5.0)); e = ss(a.t, .2, 1.1) * (1 - ss(a.t, 4.2, 5)); a.dt += 20 * e; a.bt += 6 * e; a.bassin[:, 1] -= .16 * e; a.bassin[:, 2] -= .05 * e; a.pas("R", .25, .75, (-.10, -.26), -6, .05); a.pas("R", 4.35, 4.85, CHEVILLE["R"][:2], 0, .05); sn = sum(coup(a.t, k, .06, .16) for k in (1.25, 1.55, 1.82, 3.05, 3.32)); a.tt += -13 * e - 6 * sn; a.dt -= 3.5 * sn
    for n in "LR":
        a.ep[n][0] += 9 * sn; a.bras[n][0] = a.bras[n][0] + 12 * e; a.bras[n][3] = a.bras[n][3] + 16 * e; a.poignet[n][0] += -10 * e
    a.tl += a.r(a.c((0, 0), (1, 0), (1.2, -26), (2.0, -24), (2.9, 30), (3.5, 34), (4.4, 0), (5, 0)), 3, .7); a.tr += e * a.b(.3, 6, 3); a.machoire += 4 * sn; a.levre -= 6 * e; a.yeux[:, 0] = a.b(.8, 6, 4) * e; a.doigts_vivants(7, .5, 11); a.respirer(.2, .5); return a


@clip(True)
def cherche():
    """Elle fouille du regard et des mains : le buste balaie la pièce, une main tâte dans le vide, elle se baisse, se relève, regarde derrière elle."""
    a = tenue(Acteur(9.0, True), 30); l = a.r(a.c((0, 0), (.9, 42), (2.2, 48), (3.2, -30), (4.6, -46), (5.6, -40), (6.1, 78), (7.3, 82), (8.2, 0), (9, 0)), 2.2, .6); a.tl += l; a.dl += .52 * a.r(l, 1.0, .8); a.bl += .16 * a.r(l, .8, .9); b = a.c((0, 0), (2.4, .1), (3.8, 1), (5.2, 1), (6.0, .1), (9, 0)); a.dt += 26 * b; a.bassin[:, 2] -= .17 * b; a.bassin[:, 1] += .07 * b; a.tr += a.r(a.c((0, 0), (1.5, 12), (4, -20), (5.5, -20), (6.2, 16), (7.5, 14), (9, 0)), 3, .6); a.bassin[:, 0] += .02 * np.sin(2 * np.pi * a.t / 9)
    for n in "LR":
        c = SIGNE[n]; m = a.c((0, 0), (.8, 1), (2.0, 1), (2.6, 0), (9, 0)) if n == "L" else a.c((0, 0), (3, 0), (3.8, 1), (5.4, 1), (6.2, 0), (9, 0)); a.bras[n] = [a.bras[n][0] + 44 * m, a.bras[n][1] + 16 * m, a.bras[n][2], a.bras[n][3] + 12 * m]; a.poignet[n][0] += -16 * m; a.ecart[n] = a.ecart[n] + 6 * m
    a.machoire += 5; a.doigts_vivants(12, .7, 21); a.respirer(.35, .8); return a


PORTE = ((-.48, -.68, 0), (.48, -.62, 2.0), (.36, .24, .15))


@clip()
def colle_oreille():
    """Contre une porte (placer la racine à 62 cm du bois) : les deux mains se posent à plat, sans bruit, puis l'oreille. Elle écoute de l'autre côté. Un ongle glisse."""
    a = tenue(Acteur(7.0), 20); a.decor = [PORTE]; e = ss(a.t, .3, 1.5) * (1 - ss(a.t, 6.0, 7)); o = ss(a.t, 1.3, 2.5) * (1 - ss(a.t, 5.7, 6.4)); a.tl += 86 * o; a.tr += -4 * o; a.tt += 2 * o; a.dt += 4 * e; g = a.c((0, 0), (4.0, 0), (5.2, .14), (7, .14))
    a.tenir("L", A(.27, -.560, 1.50)[None] + 0 * a.t[:, None], e, A(.10, 0, 1), A(0, -1, 0), A(1, .4, -.6)); a.tenir("R", A(-.29, -.560, 1.30)[None] - g[:, None] * A(.1, 0, 1), ss(a.t, .6, 1.8) * (1 - ss(a.t, 5.8, 6.8)), A(-.25, 0, 1), A(0, -1, 0), A(-1, .4, -.6))
    for n in "LR":
        a.doigts[n] = a.doigts[n] * (1 - e[:, None, None]) + e[:, None, None] * A(-4, 5, 5); a.ecart[n] = a.ecart[n] + 9 * e
    a.doigts["R"][:, 0] += (ss(a.t, 4, 4.3) * (1 - ss(a.t, 5.2, 5.6)))[:, None] * A(4, 16, 18); a.machoire += 5 * o; a.respirer(.16, .35); a.viser(A(.02, -.535, 1.60), o, "head", (0, -.02, .10)); return a


@clip()
def frappe():
    """Trois coups à la porte (racine à 62 cm du bois), lents, puis elle penche la tête et attend."""
    a = tenue(Acteur(4.8), 20, (8, 6, 0)); a.decor = [PORTE]; e = ss(a.t, .1, .8) * (1 - ss(a.t, 3.0, 3.8)); k = sum(np.exp(-((a.t - q) / .055) ** 2) for q in (1.05, 1.70, 2.35)); r = sum(coup(a.t, q - .32, .20, .20) for q in (1.05, 1.70, 2.35)); p = np.stack([np.full(a.n, -.10), -.40 + .10 * r - .125 * np.clip(k, 0, 1), 1.52 + .02 * r], 1); a.tenir("R", p, e, unit(A(0, -1, .55)[None] + (r - k)[:, None] * A(0, .5, .5)), unit(A(.9, .1, -.35)), A(-1, .3, -.8)); a.doigts["R"] = a.doigts["R"] * (1 - e[:, None, None]) + e[:, None, None] * A(62, 78, 50); a.pouce["R"] = a.pouce["R"] + 24 * e
    a.dt += 1.6 * k; a.tt += 2 * k; w = ss(a.t, 2.9, 3.4); a.tr += a.r(26 * w, 3, .5); a.tl += 10 * w; a.dt += 5 * w; a.tl -= 6 * (1 - w); a.respirer(.2, .5); a.doigts_vivants(6, .5, 2); return a


CACHETTE = [((.62, -2.0, 0), (.66, -1.0, 1.95), (.40, .27, .17))]


@clip()
def passe_cachette():
    """Elle longe la cachette du joueur, à 62 cm sur sa gauche. Les ongles raclent le bois latte après latte. Arrivée devant, elle s'arrête. La tête tourne, l'œil vient se coller à la fente. Elle renifle. Rien ne bouge. Un bruit ailleurs : la tête claque de l'autre côté, elle part."""
    a = Acteur(13.0); y = a.c((0, 1.7), (1.0, 1.24), (2.0, .68), (3.0, .12), (4.0, -.44), (5.0, -.98), (5.8, -1.22), (6.2, -1.24), (9.9, -1.24), (10.6, -1.55), (11.4, -2.35), (12.2, -3.25), (13.0, -4.1)); a.racine[:, 1] = y; a.racine[:, 0] = .06 * ss(a.t, 5, 6.5) * (1 - ss(a.t, 9.7, 11)); a.pied["L"]["p"][:, 1] += 1.9; a.pied["R"]["p"][:, 1] += 1.55; tenue(a, 28, (3, 10, 0)); a.suivre(1.9, 0, 5.3, traine=(.8, 0), premier="L", ecart=.085); a.suivre(1.15, 9.85, 13.0, premier="R", fin=False, lever=.07); a.decor = CACHETTE
    o = ss(a.t, 6.1, 7.4) * (1 - ss(a.t, 9.55, 9.75)); arr = ss(a.t, 5.2, 6.0) * (1 - ss(a.t, 9.7, 10.2)); a.tl += a.r(a.c((0, 0), (3.6, 0), (4.4, -12), (5.6, -8), (6.0, 14), (6.6, 58), (7.5, 88), (9.5, 90), (9.62, -62), (10.3, -58), (11.2, -10), (13, 0)), 7, .65); a.dl += 26 * o; a.tr += -8 * o + 14 * np.exp(-((a.t - 8.7) / .5) ** 2); a.dr += 9 * o; sn = coup(a.t, 7.7, .07, .18) + coup(a.t, 8.0, .06, .18) + .7 * coup(a.t, 8.9, .1, .4); a.tt += -5 * sn - 3 * o; a.dt -= 2 * sn; a.machoire += 6 * o + 4 * sn; a.levre -= 6 * o; a.yeux[:, 0] = 12 * o * np.sign(np.sin(a.t * 3.1)) * ss(a.t, 8.1, 8.3)
    lat = .115; ys = np.clip(y - .16, -1.98, -1.02); cr = np.floor(ys / lat); fr = ys / lat - cr; yg = (cr + ss(1 - fr, .55, 1.0) * -1 + 1) * lat; m = ss(a.t, 3.6, 4.4) * (1 - (ss(a.t, 9.46, 9.86) if QUATRE else ss(a.t, 9.62, 9.95))); saute = np.exp(-((fr - .18) / .10) ** 2) * (np.abs(np.gradient(y, a.t)) > .05); a.tenir("L", np.stack([.545 - .018 * saute, a.r(yg, 7, .8), 1.34 - .05 * o + 0 * y], 1), m, unit(A(.62, .40, .68)), unit(A(.72, -.25, -.62)), A(.5, 1, -.5))
    a.doigts["L"] = a.doigts["L"] * (1 - m[:, None, None]) + m[:, None, None] * A(-6, 16, 20); tb = np.stack([coup(a.t, 6.5 + .13 * i, .05, .10) + coup(a.t, 8.35 + .11 * (3 - i), .05, .10) for i in range(4)], 1); a.doigts["L"][..., 0] -= 22 * tb; a.ecart["L"] = a.ecart["L"] + 6 * m; a.respirer(.3, .7); d = a.doigts["L"].copy(); a.doigts_vivants(8, .6, 14); a.doigts["L"] = d; a.viser(A(.445, -1.50, 1.47), o * .999, "head", (0, -.055, .075)); return a


@clip()
def sous_lit():
    """Elle s'agenouille devant le lit (bord à 55 cm de la racine), pose les mains, puis la joue au sol, et regarde dessous. Le bras part d'un coup, fouille, griffe le carrelage. Elle se retire d'un bloc."""
    a = tenue(Acteur(9.0)); a.decor = [((-1.0, -1.9, .34), (1.0, -.55, .62), (.38, .30, .24))]; g = ss(a.t, .3, 1.7) * (1 - ss(a.t, 7.5, 8.9)); h = ss(a.t, 1.5, 3.0) * (1 - ss(a.t, 7.1, 7.9)); a.bt += 26 * g + 34 * h; a.dt += 22 * g + 10 * h; a.bassin += A(0, .16, -.47)[None] * g[:, None] + A(0, .10, .06)[None] * h[:, None]
    a.pas("R", .35, .95, (-.13, .52), -8, .08); a.pas("L", .85, 1.5, (.14, .56), 8, .08); f = ss(a.t, .7, 1.6) * (1 - ss(a.t, 7.7, 8.3))
    for n in "LR":
        a.pied[n]["tangage"] = np.maximum(a.pied[n]["tangage"], 0) * (1 - f) + 74 * f; a.genou[n] = np.tile(A(SIGNE[n] * .35, -1, -.6), (a.n, 1))
    a.pas("L", 7.6, 8.2, CHEVILLE["L"][:2], 0, .07); a.pas("R", 8.1, 8.7, CHEVILLE["R"][:2], 0, .07); a.tr += 92 * h; a.tt += 6 * h - 10 * g * (1 - h); a.tl += a.b(.35, 6, 3) * h; a.dr += 12 * h; a.tenir("L", A(.34, -.30, .05), ss(a.t, .8, 1.7) * (1 - ss(a.t, 7.7, 8.4)), A(.2, -1, 0), A(0, 0, -1), A(1, .5, .6))
    t = a.t; bx = a.c((0, -.33), (4.9, -.33), (5.05, -.10), (5.5, .16), (5.9, -.28), (6.3, .10), (6.75, -.12), (7.05, -.33), (9, -.33)); by = a.c((0, -.28), (4.9, -.28), (5.04, -1.10), (5.5, -1.05), (5.9, -1.12), (6.3, -1.02), (6.8, -.80), (7.05, -.30), (9, -.28)); a.tenir("R", np.stack([bx, by, .055 + .03 * coup(t, 4.88, .06, .1)], 1), ss(t, 1.0, 1.9) * (1 - ss(t, 7.6, 8.3)), A(0, -1, 0), A(0, 0, -1), A(-1, .5, .5)); gr = ss(t, 5.0, 5.1) * (1 - ss(t, 6.9, 7.1)); a.griffes("R", gr); a.ecart["L"] = a.ecart["L"] + 7 * g; a.doigts["R"][..., 1] += (gr * 18 * np.sin(t * 13))[:, None]
    sec = coup(t, 4.92, .07, .6); a.dl += 16 * sec; a.machoire += 6 * h + 20 * gr; a.yeux[:, 0] = h * a.b(.7, 9, 5); a.respirer(.3, .8); a.viser(A(.06, -.60, .165), h, "head", (0, -.03, .06), 7, dos=True); return a


@clip()
def ouvre_armoire():
    """Elle agrippe les deux battants (racine à 60 cm), attend une seconde de trop, puis les arrache et plonge la tête à l'intérieur en criant."""
    a = tenue(Acteur(3.8), 24, (4, 0, 0)); x = a.r(ss(a.t, 1.75, 1.98), 5, .7); a.decor = [((-.55, -1.15, 0), (-.50, -.62, 1.9), (.36, .24, .15)), ((.50, -1.15, 0), (.55, -.62, 1.9), (.36, .24, .15))]; e = ss(a.t, .15, .8) * (1 - ss(a.t, 2.3, 2.9)); an = np.radians(105 * x); f = ss(a.t, 1.85, 2.15) * (1 - ss(a.t, 3.2, 3.8)); tir = ss(a.t, 1.55, 1.75) * (1 - ss(a.t, 1.8, 2.0)); a.dt += -9 * tir + 26 * f; a.bt += 7 * f; a.bassin[:, 1] += .10 * tir - .24 * f; a.bassin[:, 2] -= .03 * tir + .10 * f; a.pas("L", 1.78, 2.05, (.12, -.42), 6, .05, force=.4); a.pas("L", 3.2, 3.6, CHEVILLE["L"][:2], 0, .05)
    for n in "LR":
        c = SIGNE[n]; L = .47; p = np.stack([c * (.52 - L * np.cos(an)), -.62 + L * np.sin(an) + .07, np.full(a.n, 1.22 if n == "L" else 1.32)], 1); a.tenir(n, p, e, unit(np.stack([c * -np.cos(an) * .7, -.7 + 0 * an, .25 + 0 * an], 1)), unit(np.stack([-c * np.sin(an) * .5 - .001, -np.cos(an) * 1.0, -.5 + 0 * an], 1)), A(c, .5, -.3)); a.doigts[n] = a.doigts[n] * (1 - e[:, None, None]) + e[:, None, None] * A(30, 48, 34); a.griffes(n, f * .8); a.bras[n][0] = a.bras[n][0] + 46 * f; a.bras[n][1] = a.bras[n][1] + 14 * f
    tb = coup(a.t, 1.0, .3, .4); a.tr += a.r(16 * tb, 4, .5) + f * 5 * np.sin(a.t * 38); a.tt += -10 * f; a.machoire += 38 * a.r(f, 6, .6); a.levre -= 9 * f; a.tl += 4 * f * np.sin(a.t * 31); a.respirer(.2, .4); return a


@clip()
def passe_porte_basse():
    """Une porte plus basse qu'elle (linteau à 1,80 m, à 1 m devant la racine) : la main prend le linteau, la tête passe dessous, le dos se déplie de l'autre côté."""
    a = Acteur(5.4); a.racine[:, 1] = -a.c((0, 0), (.9, .30), (2.0, .78), (3.2, 1.45), (4.4, 2.05), (5.4, 2.15)); tenue(a, 24); a.suivre(1.7, .1, 4.4, traine=(.6, 0)); a.decor = [((-.75, -1.10, 0), (-.45, -.95, 1.80), (.42, .34, .25)), ((.45, -1.10, 0), (.75, -.95, 1.80), (.42, .34, .25)), ((-.75, -1.10, 1.80), (.75, -.95, 2.05), (.42, .34, .25))]
    y = -a.racine[:, 1]; b = ss(y, .12, .55) * (1 - ss(y, 1.35, 2.0)); k = .22 if QUATRE else 1; a.bt += 18 * b * k; a.dt += 40 * b * k; a.bassin[:, 2] -= .16 * b * k; a.bassin[:, 1] += .13 * b * k; a.tt += 6 * b; a.tr += 10 * b; 
    if QUATRE:                                                                   # the fourth one hooks the true edge, and only bends as much as the wood asks
        import passages
        a.porte = (1.80, .15, .90, .95); a.sens = 1; passages.au_linteau(a, "R", -.20, (.3, 1.0), (2.3, 2.8)); passages.au_montant(a, "L", 1.10, (1.5, 2.1), (3.1, 3.6)); a.tl += a.r(a.c((0, 0), (2.9, 0), (3.3, 32), (3.9, 34), (4.1, -26), (4.8, -24), (5.4, 0)), 4, .6); a.machoire += 4; a.respirer(.3); a.gene = passages.se_glisser(a, tours=6); return a
    m = ss(a.t, .3, 1.0) * (1 - ss(a.t, 2.6, 3.2)); a.tenir("R", A(-.22, -.92, 1.765), m, unit(A(.1, -.8, .55)), unit(A(0, -.5, -.9)), A(-1, .4, -.3)); a.doigts["R"] = a.doigts["R"] * (1 - m[:, None, None]) + m[:, None, None] * A(8, 40, 34)
    m2 = ss(a.t, 1.5, 2.2) * (1 - ss(a.t, 3.3, 3.9)); a.tenir("L", A(.44, -.98, 1.12), m2, unit(A(.2, -.9, .5)), unit(A(1, -.2, 0)), A(.6, 1, .1)); a.doigts["L"] = a.doigts["L"] * (1 - m2[:, None, None]) + m2[:, None, None] * A(14, 30, 26); a.tl += a.r(a.c((0, 0), (2.7, 0), (3.1, 32), (3.7, 34), (3.9, -26), (4.7, -24), (5.4, 0)), 4, .6); a.machoire += 4; a.respirer(.3); d = {n: a.doigts[n].copy() for n in "LR"}; a.doigts_vivants(6, .6, 9); return a


@clip()
def main_porte():
    """Derrière une porte entrouverte (bord du battant à 22 cm à sa droite, dans le plan de la racine) : les doigts passent un par un, puis la moitié du visage, penchée. Elle regarde. Le visage se retire, les doigts en dernier."""
    a = tenue(Acteur(9.0), 14, (2, 4, 0)); a.bras["L"][0] = a.bras["L"][0] - 24; a.bassin[:, 1] += .30; a.pied["L"]["p"][:, 1] += .30; a.pied["R"]["p"][:, 1] += .30; a.pied["L"]["p"][:, 0] += .14; a.pied["R"]["p"][:, 0] += .16; a.bassin[:, 0] += .16; a.decor = [((-.22, -.035, 0), (.75, 0, 2.05), (.36, .24, .15))]
    m = ss(a.t, .1, .9) * (1 - ss(a.t, 8.1, 8.8)); a.tenir("R", A(-.125, .050, 1.42), m, unit(A(-1, -.12, .16)), unit(A(-.1, -1, 0)), A(-.4, .8, -.8)); w = np.stack([ss(a.t, .9 + .28 * (3 - i), 1.25 + .28 * (3 - i)) * (1 - ss(a.t, 7.3 + .22 * i, 7.55 + .22 * i)) for i in range(4)], 1); a.doigts["R"] = a.doigts["R"] * (1 - m[:, None, None]) + m[:, None, None] * (np.stack([-24 + 34 * w, 4 + 66 * w, 4 + 44 * w], -1)); a.pouce["R"] = a.pouce["R"] - 20 * m; tp = np.stack([coup(a.t, 5.2 + .10 * (3 - i), .05, .09) for i in range(4)], 1); a.doigts["R"][..., 0] -= 16 * tp
    o = ss(a.t, 2.7, 4.3) * (1 - ss(a.t, 6.7, 6.95)); a.dr += -15 * o; a.tr += -26 * o + a.r(-12 * ss(a.t, 5.5, 5.6) * o, 5, .5); a.br -= 4 * o; a.tl += -4 * o; a.machoire += 6 * o; a.levre -= 3 * o; a.yeux[:, 0] = -10 * o; a.respirer(.18, .5); a.viser(A(-.275, .16, 1.62), o, "head", (0, 0, .08)); return a


# ------------------------------------------------------------------ she attacks
@clip()
def saisie():
    """Elle saisit le joueur (visage à 85 cm devant la racine, à 1,58 m) : un recul bref, puis tout part en avant, les deux mains au visage, la mâchoire se décroche."""
    a = tenue(Acteur(1.5), 22, (2, 6, 0)); w = coup(a.t, .0, .13, .10) * (1 - ss(a.t, .14, .24)); f = a.r(ss(a.t, .14, .36), 5, .62); a.dt += -14 * w + 7 * f; a.bt += -4 * w + 5 * f; a.bassin[:, 1] += .06 * w - .17 * f; a.bassin[:, 2] -= .05 * w + .05 * f; a.pas("L", .12, .36, (.12, -.52), 6, .07, force=.5); sh = f * np.sin(a.t * 47) * np.exp(-a.t * .8); a.tt += -10 * f + 2 * sh; a.tr += 8 * f + 5 * sh; a.tl += 3 * sh; a.machoire += 40 * a.r(ss(a.t, .22, .42), 6, .55) + 3 * sh; a.levre -= 10 * f; a.dl += 3 * sh
    for n in "LR":
        c = SIGNE[n]; a.bras[n][0] = a.bras[n][0] - 26 * w; a.bras[n][3] = a.bras[n][3] + 40 * w; p = np.stack([c * (.30 - .195 * f), -.15 - .66 * f, 1.36 + .10 * f], 1) + sh[:, None] * A(.008 * c, .006, .01); a.tenir(n, p, ss(a.t, .10, .30), unit(A(-c * .05, -1, .30)), unit(A(-c, -.25, 0)), A(c, .5, -.4)); g = f[:, None, None]; a.doigts[n] = a.doigts[n] * (1 - g) + g * (A(-14, 20, 22) + 26 * ss(a.t, .38, .52)[:, None, None] * A(1, .8, .7)); a.ecart[n] = a.ecart[n] + 9 * f; a.pouce[n] = a.pouce[n] - 14 * f; a.ep[n][1] += 16 * f; a.ep[n][0] += 8 * f
    return a


@clip()
def jaillit():
    """Tapie dans le noir, elle se détend d'un coup : 2,4 m en moins d'une seconde, puis un temps de déséquilibre."""
    a = Acteur(1.9); a.glisse, a.sous_pas = .3, 120; y = a.c((0, 0), (.34, -.03), (.42, .12), (.60, .95), (.82, 1.95), (1.0, 2.36), (1.3, 2.45), (1.9, 2.45)); a.racine[:, 1] = -y; f = ss(a.t, .34, .62); d = 1 - ss(a.t, 1.05, 1.8); acc = 1 - f; tenue(a, 22, (0, 8, 0)); a.dt += 34 * acc + 18 * f * d; a.bt += 18 * acc + 10 * f * d; a.bassin += A(0, .10, -.38)[None] * acc[:, None]; a.bassin[:, 2] += .07 * np.exp(-((a.t - .62) / .10) ** 2) - .16 * coup(a.t, .86, .16, .6); a.bassin[:, 1] -= .05 * f * d; a.dt += 14 * a.r(coup(a.t, .9, .15, .5), 2.5, .5)
    a.pas("R", .36, .58, (-.12, -1.10), -6, .18, force=.3); a.pas("L", .52, .80, (.12, -2.15), 6, .22, force=.3); a.pas("R", .74, 1.0, (-.13, -2.62), -8, .16); a.pas("L", 1.25, 1.55, (.10, -2.42), 6, .05)
    for n in "LR":
        c = SIGNE[n]; a.bras[n] = [10 * acc + 88 * f * d + 6 * (1 - d) - 20 * coup(a.t, .30, .1, .1), np.full(a.n, 13.0) + 4 * f, np.full(a.n, 6.0), 70 * acc + 16 * f + 16 * (1 - d)]; a.mou[n] = (4.5, .55); a.griffes(n, .9 * f * d + .3 * acc); a.ep[n][1] += 18 * f * d; a.ep[n][0] += 10 * acc
    a.tt += -4 * f; a.machoire += 8 * acc + 40 * a.r(f, 5, .6) * d; a.levre -= 8 * f * d; a.tr += 6 * f * d * np.sin(a.t * 24); return a


@clip()
def griffe():
    """Coup de griffes de la main droite : elle s'arme derrière l'épaule, tout le buste se dévisse, la main traverse et l'entraîne."""
    a = tenue(Acteur(1.8), 24, (2, 6, 0)); ar = ss(a.t, .05, .42) * (1 - ss(a.t, .44, .58)); f = ss(a.t, .44, .60); s_ = 1 - ss(a.t, .95, 1.7); co = a.r(f, 3.4, .5) * s_; a.dl += 44 * ar * -1 + 52 * co; a.bl += -14 * ar + 16 * co; a.dt += -6 * ar + 18 * co; a.dr += -10 * ar + 12 * co; a.bassin[:, 1] += .06 * ar - .20 * co; a.bassin[:, 2] -= .05 * ar + .11 * co; a.pas("R", .38, .62, (-.10, -.42), 10, .07, force=.4); a.pas("R", 1.25, 1.65, CHEVILLE["R"][:2], 0, .05)
    K = [(0, (-.30, -.20, .85)), (.10, (-.40, -.05, 1.0)), (.40, (-.62, .22, 1.82)), (.46, (-.62, .10, 1.86)), (.53, (-.34, -.74, 1.52)), (.60, (.24, -.80, 1.22)), (.72, (.50, -.38, .98)), (1.0, (.42, -.30, .92)), (1.8, (-.30, -.20, .85))]; p = a.c(*K); a.main["R"] = dict(p=p, w=ss(a.t, .02, .25) * (1 - ss(a.t, .95, 1.6)), pole=A(-.8, .5, -.2)); a.griffes("R", ss(a.t, .1, .35) * (1 - ss(a.t, .9, 1.5))); a.poignet["R"][0] += -34 * ar + 26 * f * s_; a.poignet["R"][1] += 0
    a.bras["L"][0] = a.bras["L"][0] + 22 * ar - 26 * co; a.bras["L"][1] = a.bras["L"][1] + 14 * co; a.machoire += 10 * ar + 26 * co; a.levre -= 6 * co; a.tr += -10 * ar + 8 * co; a.tt -= 4 * co; return a


@clip()
def tue():
    """La fin (visage du joueur à 62 cm devant la racine, à 1,60 m) : elle le prend à deux mains, l'approche, le regarde d'un œil puis de l'autre, comme un oiseau. La mâchoire descend, trop bas. Elle s'arrête. Puis elle mord."""
    a = tenue(Acteur(7.0), 20, (4, 0, 0)); g = a.r(ss(a.t, .05, .30), 5, .7); r_ = ss(a.t, .7, 2.2); m = ss(a.t, 6.32, 6.42); y = -.62 + .10 * r_; a.pas("L", .05, .32, (.11, -.18), 4, .05); a.dt += 6 * g; a.bassin[:, 1] -= .06 * g
    a.tr += a.r(a.c((0, 0), (2.3, 0), (2.42, 30), (3.5, 32), (3.62, -28), (4.6, -30), (4.8, 0), (7, 0)), 5, .6); a.tl += a.r(a.c((0, 0), (2.3, 0), (2.42, -16), (3.5, -16), (3.62, 17), (4.6, 17), (4.8, 0), (7, 0)), 5, .6); o = a.c((0, 0), (4.7, 2), (5.9, 34), (6.3, 36), (6.42, 52), (6.55, 14), (7, 12)); a.machoire += o; a.levre -= .30 * o; tb = ss(a.t, 5.2, 5.6) * np.sin(a.t * 52); a.machoire += 1.2 * tb; a.tt += -10 * ss(a.t, 4.8, 5.9) + 12 * m; a.yeux[:, 1] = -4
    for n in "LR":
        c = SIGNE[n]; p = np.stack([c * (.36 - .245 * g), y + .16 - .30 * (1 - g) * -.6, 1.44 + .02 * tb + 0 * y], 1); a.tenir(n, p, g, unit(A(-c * .10, -.75, .75)), unit(A(-c, -.12, 0)), A(c, .3, -.7)); e = g[:, None, None]; a.doigts[n] = a.doigts[n] * (1 - e) + e * A(6, 14, 16); a.ecart[n] = a.ecart[n] + 5 * g; a.pouce[n] = a.pouce[n] - 12 * g + 14 * a.b(.5, 1, 3 + c)
        w = np.stack([a.b(.9, 1, 20 + 5 * c + i) for i in range(4)], 1); a.doigts[n] = a.doigts[n] + e * w[..., None] * 5
    a.respirer(.3, .8); a.viser(np.stack([0 * a.t, y + .335 - .10 * r_ - .13 * m, 1.60 + .015 * r_], 1), ss(a.t, .1, .9), "head", (0, -.055, .075)); return a


@clip()
def brulee():
    """La lumière ou le feu l'atteint : un bras devant les yeux, l'autre main repousse, elle se tord et recule de trois pas, puis guette sous son bras."""
    a = Acteur(3.6); a.racine[:, 1] = a.c((0, 0), (.08, 0), (.5, .42), (1.0, .80), (1.6, 1.05), (3.6, 1.10)); tenue(a, 22, (2, 6, 0)); h = a.r(ss(a.t, .02, .16), 4, .5); b = 1 - ss(a.t, 2.6, 3.6) * .7; e = h * b; a.suivre(.62, .06, 1.6, premier="R", lever=.08, tangage=-12); a.dl += -40 * e; a.dr += -14 * e; a.dt += 14 * e - 20 * coup(a.t, 0, .08, .2); a.bassin[:, 2] -= .13 * e; a.tl += -46 * e + 40 * ss(a.t, 2.0, 2.3) * e; a.tr += -18 * e; a.tt += 22 * e - 12 * ss(a.t, 2.0, 2.3) * e; tr_ = e * np.sin(a.t * 41) * (1 - ss(a.t, 1.2, 2.2)); a.tr += 3 * tr_; a.machoire += 34 * a.r(coup(a.t, .06, .12, 1.4), 5, .6); a.levre -= 10 * e
    v = a.vers_monde(A(-.06, -.36, 1.50)); a.tenir("L", v + tr_[:, None] * .008, e, unit(A(-.92, -.05, .35)), unit(A(-.1, -1, -.1)), A(.8, -.5, .1)); v = a.vers_monde(A(-.36, -.62, 1.28)); a.tenir("R", v + tr_[:, None] * .012, e * (1 - ss(a.t, 1.9, 2.6)), unit(A(-.15, -.25, 1)), unit(A(.05, -1, -.1)), A(-1, .4, -.5))
    for n in "LR":
        a.doigts[n] = a.doigts[n] * (1 - e[:, None, None]) + e[:, None, None] * A(-12, 16, 20); a.ecart[n] = a.ecart[n] + 10 * e
    a.respirer(.6, 1.6); return a


@clip()
def cri():
    """Le cri : elle avale l'air, le dos se creuse, les épaules montent ; puis la tête part en avant et la mâchoire se décroche. Tout tremble. Elle retombe."""
    a = tenue(Acteur(4.6), 24, (2, 0, 0)); i = ss(a.t, .1, 1.05) * (1 - ss(a.t, 1.08, 1.24)); f = a.r(ss(a.t, 1.08, 1.24), 5, .55) * (1 - ss(a.t, 3.3, 4.3)); v = f * (np.sin(a.t * 57) * .6 + np.sin(a.t * 83 + 1) * .4); a.dt += -34 * i + 22 * f; a.bt += -8 * i + 12 * f; a.bassin[:, 1] += -.06 * i + .03 * f; a.bassin[:, 2] += .03 * i - .15 * f; a.tt += -30 * i - 8 * f + 2.0 * v; a.tr += 10 * f + 2.6 * v; a.tl += 1.8 * v + 14 * f * np.sin((a.t - 1.2) * 2.6); a.dr += .8 * v; a.machoire += 9 * i + 47 * f + 3 * v; a.levre -= 11 * f; a.pas("L", 1.05, 1.28, (.17, -.20), 14, .05); a.pas("L", 3.7, 4.1, CHEVILLE["L"][:2], 0, .04)
    for n in "LR":
        c = SIGNE[n]; a.ep[n][0] += 20 * i + 4 * f; a.ep[n][1] += -16 * i + 6 * f; a.bras[n] = [a.bras[n][0] - 6 * i - 44 * f + 1.5 * v, a.bras[n][1] + 4 * i + 26 * f, a.bras[n][2], a.bras[n][3] + 20 * i + 14 * f]; a.griffes(n, np.clip(.5 * i + f, 0, 1)); a.poignet[n][0] += -20 * f; a.mou[n] = (3.2, .5)
    a.levre -= 2 * i; return a


@clip()
def bloquee():
    """La ligne de sel (à 45 cm devant la racine) : le pied s'arrête en l'air, se retire. Les mains suivent un mur que personne ne voit. Elle se penche au-dessus, crie sans bruit, recule."""
    a = tenue(Acteur(7.0), 26, (4, 8, 0)); a.decor = [((-1.2, -.52, 0), (1.2, -.45, .012), (.95, .95, .92))]; q = a.pied["R"]; i = a.t; k = ss(i, .15, .55) * (1 - ss(i, .95, 1.2)); q["p"] = q["p"] + np.stack([0 * k, -.36 * k, .10 * k + .015 * k * np.sin(i * 26)], 1); q["tangage"] = q["tangage"] - 16 * k; a.bassin[:, 0] += .05 * k; a.bassin[:, 1] -= .08 * k; e = ss(i, 1.2, 2.0) * (1 - ss(i, 5.4, 6.4)); l = a.c((0, 0), (2.0, 0), (3.1, -.22), (4.2, .24), (4.9, 0), (7, 0)); a.dl += 40 * -l; a.dr += 34 * l; a.bassin[:, 0] += .30 * l * e; a.bassin[:, 1] -= .10 * e; a.tl += a.r(-90 * l, 2, .6); a.tr += a.r(60 * l, 2, .5)
    for n in "LR":
        c = SIGNE[n]; b = np.stack([c * .24 + 1.5 * l + .02 * a.b(1.2, 1, 3 + c), -.475 + .02 * a.b(.9, 1, 6 + c), 1.42 + c * .10 * np.sin(i * 1.9) - .10 * np.abs(l) / .24], 1); a.tenir(n, a.r(b, 2.4, .6), e, unit(A(c * .18, -.10, 1)), unit(A(0, -1, -.05)), A(c, .5, -.6)); a.doigts[n] = a.doigts[n] * (1 - e[:, None, None]) + e[:, None, None] * (A(-8, 8, 8) + 8 * np.stack([a.b(1.1, 1, 40 + 7 * c + j) for j in range(4)], 1)[..., None] * A(1, 1, .8)); a.ecart[n] = a.ecart[n] + 8 * e
    c_ = ss(i, 4.6, 5.0) * (1 - ss(i, 5.5, 6.2)); a.dt += 18 * c_; a.tt += -8 * c_ + 1.5 * c_ * np.sin(i * 50); a.machoire += 3 + 40 * a.r(c_, 4, .6); a.levre -= 8 * c_; a.respirer(.35); a.pas("L", 6.0, 6.35, (.10, .16), 6, .05); a.pas("R", 6.35, 6.7, (-.10, .14), -6, .05); a.bassin[:, 1] += .12 * ss(i, 6.0, 6.8); return a


# ------------------------------------------------------------------ she comes, she goes
@clip()
def se_deplie():
    """Un tas de linge dans un coin. Il respire. Une vertèbre craque, puis une autre : il se déplie jusqu'à deux mètres, la tête en dernier, et la tête se lève."""
    a = Acteur(8.5); a.envers, a.sous_pas = True, 32; u = a.c((0, 0), (1.3, 0), (1.42, .07), (2.0, .08), (2.12, .20), (2.7, .22), (3.4, .42), (3.9, .45), (5.2, .86), (6.4, 1), (8.5, 1)); v = a.r(u, 3, .6); w = np.clip(v, 0, 1.1); q = 1 - w; a.bt += 7 * w + 62 * q; a.dt += 17 * w + (33 if QUATRE else 62) * q; a.bassin += A(-.018, .055, -.055)[None] * w[:, None] + A(0, .30, -.70)[None] * q[:, None]; a.bassin[:, 0] += .05 * np.sin(np.pi * np.clip(w, 0, 1)); a.br += 8 * np.sin(np.pi * np.clip(w, 0, 1)); a.dr += -10 * np.sin(np.pi * np.clip(w, 0, 1)) - 4 * w
    for n, t0 in (("R", 2.6), ("L", 3.9)):
        c = SIGNE[n]; f = 1 - ss(a.t, t0, t0 + 1.4); a.pied[n]["p"][:, 1] += .26 * f * (1 if n == "R" else 1.0); a.pied[n]["tangage"] = 62 * f; a.pied[n]["p"][:, 0] += c * .05 * f; a.genou[n] = np.tile(A(c * .5, -1, .2), (a.n, 1))
    h = a.r(ss(a.t, 6.3, 7.1), 2.5, .55); a.tt += (118 if QUATRE else 100) * q + 46 * np.clip(w, 0, 1) - 42 * h; a.tr += 9 * h - 14 * np.sin(np.pi * np.clip(w, 0, 1)); a.cou[:] = .5 - (.16 * q if QUATRE else 0); k = coup(a.t, 1.34, .05, .3) + coup(a.t, 2.04, .05, .3) + coup(a.t, 6.9, .05, .3); a.tl += 12 * k; a.dr += 5 * k; a.machoire += 4 + 9 * h * coup(a.t, 6.9, .2, .8)
    for n in "LR":
        c = SIGNE[n]; m = 1 - ss(a.t, 2.6 if n == "L" else 3.6, 5.0 if n == "L" else 5.8); a.tenir(n, np.stack([c * (.20 + .10 * (1 - m)), -.30 + .02 * c + 0 * m, .055 + 0 * m], 1), m, A(-c * .35, -1, 0), A(0, 0, -1), A(c, .5, .3)); a.doigts[n] = a.doigts[n] + (20 * m * (1 - ss(a.t, 1.9, 2.3)))[:, None, None]; a.bras[n][0] = a.bras[n][0] + 6
    a.respirer(.22, 1.2); a.doigts_vivants(6, .5, 3); return a


@clip()
def descend_plafond():
    """Du plafond (racine au sol, sous elle, plafond à 2,85 m, crochets des pieds dans l'ombre) : les cheveux descendent d'abord, puis la tête à l'envers, jusqu'aux yeux du joueur. Elle s'arrête. Les bras se déplient et pendent. La tête tourne d'un quart."""
    a = Acteur(8.0); a.plafond = True; a.jupe_serree = True; a.lacet[:] = 180; d = a.r(a.c((0, 0), (.3, 0), (2.6, .74), (3.0, .80), (8, .80)), 1.6, .5); a.bt[:] = 180; a.bassin[:, 2] = 2.62 - .98 - .46 * d + .012 * np.sin(a.t * 1.7); a.bassin[:, 1] = .0; ba = np.exp(-a.t * .15) * np.sin(a.t * 2.1) * ss(a.t, 1, 3); a.dr += 3 * ba; a.dt += 88 * (1 - ss(d, 0, .74)) + 10 + 3 * np.sin(a.t * 1.3); a.dl += 8 * np.sin(a.t * .9) * ss(a.t, 1, 3)
    for n in "LR":
        c = SIGNE[n]; a.pied[n]["p"] = np.tile(A(-c * .24, .10, 2.83), (a.n, 1)); a.pied[n]["lacet"] = np.full(a.n, 180.0 + c * 30); a.genou[n] = np.tile(A(c * 1.2, -.7, -.3), (a.n, 1)); e = ss(a.t, 3.0 + .5 * (n == "R"), 5.0 + .5 * (n == "R")); a.bras[n] = [40 * (1 - e) + 12, 24 - 10 * e, np.full(a.n, 6.0), 120 * (1 - e) + 16 * e]; a.mou[n] = (1.5, .3); a.griffes(n, .4 * e)
    a.tt[:] = 180; a.tt += 60 * (1 - ss(a.t, .6, 2.6)); a.tr += a.r(a.c((0, 0), (4.6, 0), (4.72, 28), (6.0, 30), (6.12, -8), (8, -8)), 4, .5); a.tl += a.b(.2, 4, 3); a.machoire += 6 + 22 * ss(a.t, 6.2, 7.6); a.levre -= 6 * ss(a.t, 6.2, 7.6); a.respirer(.2, .6); a.doigts_vivants(9, .5, 4); return a


@clip()
def recule_noir():
    """Elle disparaît : toujours face au joueur, elle rentre dans le noir à reculons. Le corps d'abord, puis le visage ; la main levée reste la dernière, et les doigts se ferment un par un."""
    a = Acteur(6.0); a.racine[:, 1] = a.c((0, 0), (.5, 0), (1.5, .42), (2.6, .92), (3.6, 1.5), (4.4, 1.9), (6, 1.95)); tenue(a, 18, (6, 0, 0)); a.suivre(1.5, .5, 4.4, premier="R", tangage=-12, lever=.045); a.tr += a.r(a.c((0, 4), (2.2, 6), (2.35, 27), (6, 29)), 3, .5); a.bassin[:, 2] -= .05 * ss(a.t, 0, 2); m = ss(a.t, .1, 1.0) * (1 - ss(a.t, 5.3, 6)); y = a.r(a.racine[:, 1], .55, .9); a.tenir("R", np.stack([-.20 + 0 * y, y - .60, 1.40 + .03 * np.sin(a.t)], 1), m, unit(A(.0, -.72, .55)), unit(A(.2, -.6, -.75)), A(-1, .4, -.5)); w = np.stack([ss(a.t, 3.7 + .32 * (3 - i), 4.1 + .32 * (3 - i)) for i in range(4)], 1); a.doigts["R"] = a.doigts["R"] * (1 - m[:, None, None]) + m[:, None, None] * np.stack([-6 + 50 * w, 10 + 62 * w, 10 + 44 * w], -1); a.ecart["R"] = a.ecart["R"] + 7 * m * (1 - w[:, 0]); a.machoire += 5 * (1 - ss(a.t, 2, 3)); a.respirer(.25, .8); return a


@clip()
def s_effondre():
    """Elle se vide : à 0,45 s le corps n'est plus là (cacher les matières de peau, garder robe et fouta), la robe tombe seule et s'étale au sol."""
    a = tenue(Acteur(3.0), 22, (2, 6, 0)); a.vide = .42; a.touche_sol = False; t = np.maximum(a.t - .42, 0); z = np.minimum(.5 * 9.81 * t * t * .8, .86); q = ss(z, 0, .86); a.bassin[:, 2] -= z; a.bassin[:, 1] += .10 * q; a.dt += 70 * ss(a.t, .50, .95); a.bt += 30 * ss(a.t, .50, .95); a.br += 14 * q; a.dl += 24 * q; a.tt += 80 * ss(a.t, .45, .9); a.machoire += 20 * coup(a.t, .2, .15, .4); a.tr += 20 * a.r(ss(a.t, .12, .2), 5, .5)
    for n in "LR":
        c = SIGNE[n]; a.genou[n] = np.tile(A(c * 1.2, -1, 0), (a.n, 1)); a.bras[n][1] = a.bras[n][1] + 42 * q; a.bras[n][0] = a.bras[n][0] + 24 * q; a.mou[n] = (2.6, .7)
    return a


# ------------------------------------------------------------------ what she does when nobody watches
@clip(True)
def tissage():
    """Debout derrière la chaîne du métier (fils à 42 cm devant la racine) : une main passe la laine, l'autre tasse d'un coup sec. Le corps suit la cadence."""
    a = tenue(Acteur(6.25, True), 26, (10, 6, 0)); T = 6.25 / 4; ph = a.t / T; k = np.floor(ph + 1e-6); u = ph - k; s_ = np.where(k % 2 == 0, 1.0, -1.0); x = .30 * s_ * (1 - 2 * ss(u, .02, .55)); fr = np.exp(-((u - .74) / .035) ** 2) + .8 * np.exp(-((u - .88) / .035) ** 2); lv = ss(u, .55, .70) * (1 - ss(u, .92, 1.0)); a.dl += a.r(-16 * x / .3, 1.6, .7); a.bassin[:, 0] += .02 * a.r(x / .3, 1.0, .8); a.dt += 2.6 * a.r(fr, 4, .5)
    a.tenir("L", np.stack([x * .9 + .05, -.40 + .05 * np.abs(np.sin(np.pi * ss(u, .02, .55))) * 1.0, 1.10 + 0 * x], 1), 1.0, unit(A(-.3, -1, .1)), unit(A(-.6, 0, -.8)), A(1, .4, -.4)); a.tenir("R", np.stack([-.16 + .5 * x, -.36 + .02 * lv, 1.16 + .12 * lv - .09 * fr], 1), 1.0, unit(A(.15, -1, .0)), unit(A(.3, 0, -1)), A(-1, .3, -.2)); a.doigts["L"] = np.stack([np.stack([12 + 14 * np.sin(2 * np.pi * (2 * ph) + i * .8), 26 + 14 * np.sin(2 * np.pi * (2 * ph) + i * .8 + .6), 20 + 0 * ph], 1) for i in range(4)], 1); a.doigts["R"] = np.tile(A(26, 44, 32), (a.n, 4, 1)); a.tl += a.r(-24 * x / .3, 1.4, .7); a.machoire += 3 + 2 * a.b(.5, 1, 3); a.respirer(.32, .7); return a


@clip()
def tissage_vu():
    """Assise au métier, dos au joueur. Les mains s'arrêtent. Le silence. La tête tourne par crans, plus loin que le cou ne le permet, jusqu'à le regarder. Elle sourit."""
    a = tenue(Acteur(9.0), 20, (12, 0, 0)); a.bassin += A(0, .06, -.60); fin = 1 - ss(a.t, 2.2, 2.5); T = 1.5; u = (a.t / T) % 1; x = .22 * np.sin(2 * np.pi * a.t / (2 * T)) * fin
    for n in "LR":
        c = SIGNE[n]; a.pied[n]["p"] = np.tile(A(c * .24, -.30, 0), (a.n, 1)); a.pied[n]["lacet"] = np.full(a.n, c * 26.0); a.genou[n] = np.tile(A(c * 1.0, -1, .3), (a.n, 1)); a.tenir(n, np.stack([c * .14 + x, -.40 + .03 * np.abs(x) / .22 + 0 * x, .74 + .05 * c * np.sin(2 * np.pi * a.t / T) * fin], 1), 1 - .0 * a.t, unit(A(-c * .25, -1, .1)), unit(A(-c * .5, 0, -.85)), A(c, .4, -.5)); a.doigts[n] = np.stack([np.stack([14 + 12 * np.sin(2 * np.pi * 2 * a.t / T + i) * fin, 28 + 0 * x, 22 + 0 * x], 1) for i in range(4)], 1)
    a.dl += a.r(-10 * x / .22, 1.6, .7); l = a.r(a.c((0, 0), (3.3, 0), (3.42, 34), (4.2, 35), (4.32, 78), (5.1, 80), (5.22, 126), (6.0, 128), (6.14, 172), (9, 174)), 6, .55); a.tl += l; a.dl += .14 * l; a.tt += -8 * ss(l, 40, 170); a.tr += 14 * ss(a.t, 6.9, 7.3) + 5 * coup(a.t, 5.2, .05, .3); a.levre -= 9 * ss(a.t, 7.4, 8.4); a.machoire += 5 * ss(a.t, 7.4, 8.4); a.respirer(.25, .5); return a


@clip(True)
def mange():
    """Accroupie dans le garde-manger, elle mange. On ne voit pas quoi. La nuque arrache, les mâchoires travaillent, puis elle s'arrête pour écouter."""
    a = Acteur(6.0, True); a.bt += 26; a.dt += 46; a.bassin += A(0, .16, -.56); ar = sum(coup(a.t, k, .14, .28) for k in (.5, 1.5, 2.3, 5.2)); ec = ss(a.t, 3.1, 3.2) * (1 - ss(a.t, 4.5, 4.8)); a.tt += 44 - 20 * a.r(ar, 3.5, .5) - 30 * a.r(ec, 4, .6); a.tr += 16 * a.r(ar, 3, .5) * np.sign(np.sin(a.t * 2.2 + .5)) + 16 * ec; a.tl += a.r(44 * ec, 4, .6) + a.b(.4, 6, 3); a.dt += -5 * a.r(ar, 3, .5) - 5 * ec; a.machoire += 11 + (9 * np.sin(2 * np.pi * a.t * 3.0) + 4) * (1 - ec) * (1 - np.clip(ar, 0, 1)) + 12 * ar; a.levre -= 4
    for n in "LR":
        c = SIGNE[n]; a.pied[n]["p"][:, 0] = c * .19; a.pied[n]["p"][:, 1] += .02 * c; a.pied[n]["tangage"][:] = 24; a.pied[n]["lacet"][:] = c * 30; a.genou[n] = np.tile(A(c * 1.1, -1, .4), (a.n, 1)); a.ep[n][0] += 12; b = np.stack([c * .055 + 0 * a.t, np.zeros(a.n), np.zeros(a.n)], 1); a.main[n] = dict(p=b, w=1.0, pole=A(c, -.1, -.6), vers=unit(A(-c * .55, -.15, .85)), paume=unit(A(-c * .5, 1, 0))); a.doigts[n] = np.tile(A(22, 40, 34), (a.n, 4, 1)) + (6 * a.b(1.6, 1, 5 + c))[:, None, None]
    for _ in range(3):                                                           # the hands stay under the mouth, wherever it goes, and tug away from it
        a.resoudre(); B = a.P["head"] + ap(a.G["head"], A(0, -.105, -.075))
        for n in "LR":
            c = SIGNE[n]; a.main[n]["p"] = a.r(B, 3, .7) + np.stack([c * (.075 + .01 * ar), -.055 - .05 * ar, -.115 - .07 * ar - .05 * ec], 1)
    return a


@clip(True)
def berce():
    """Elle berce un paquet de laine comme un nourrisson, la joue contre lui. Le balancement est un peu trop lent."""
    a = tenue(Acteur(6.4, True), 20, (26, 0, 0)); w = np.sin(2 * np.pi * a.t / 3.2); w2 = np.sin(2 * np.pi * a.t / 3.2 - .5); a.bassin[:, 0] += .05 * w; a.br += 3 * w; a.dr += 6 * w2; a.dl += 9 * w2 + 5; a.tr += 20 + 5 * w2; a.tl += 16 + 4 * w2; a.dt += 1.5 * np.cos(4 * np.pi * a.t / 3.2)
    a.resoudre(); B = a.P["chest"] + ap(a.G["chest"], A(0, -.30, -.02)); a.tenir("L", B + ap(a.G["chest"], A(-.17, -.03, -.06)), 1.0, unit(A(-.95, -.25, .30)), unit(A(-.1, .55, .8)), A(1, -.2, -.6)); a.tenir("R", B + ap(a.G["chest"], A(.10, -.10, .06)), 1.0, unit(A(.75, -.10, .55)), unit(A(.1, 1, -.1)), A(-1, -.1, -.6)); p = np.maximum(0, np.sin(4 * np.pi * a.t / 3.2)); a.doigts["R"] = np.tile(A(4, 14, 12), (a.n, 4, 1)); a.doigts["R"][..., 0] += (-14 * p)[:, None]; a.doigts["L"] = np.tile(A(16, 26, 20), (a.n, 4, 1)); a.machoire += 2 + 3 * np.maximum(0, np.sin(2 * np.pi * a.t / 1.6 + 1)); a.respirer(.3, .7); return a


@clip()
def tinte():
    """Les bracelets volés : elle lève le poignet gauche à l'oreille, le secoue, écoute l'effet, tête penchée. Encore une fois, plus doucement. Elle attend qu'on lui ouvre."""
    a = tenue(Acteur(7.5), 22, (4, 8, 0)); e = ss(a.t, .2, 1.1) * (1 - ss(a.t, 5.9, 7.0)); f = (ss(a.t, 1.3, 1.45) * (1 - ss(a.t, 2.2, 2.45)) + .7 * ss(a.t, 3.7, 3.85) * (1 - ss(a.t, 4.4, 4.7))); s_ = f * np.sin(2 * np.pi * 5.2 * a.t); a.tenir("L", np.stack([.27 + .018 * s_, -.36 + 0 * s_, 1.60 + .022 * f * np.cos(2 * np.pi * 5.2 * a.t)], 1), e, unit(np.stack([-.30 + .55 * s_, -.25 + 0 * s_, .9 + 0 * s_], 1)), unit(A(-.7, -.7, 0)), A(1, .1, -.8)); a.doigts["L"] = a.doigts["L"] * (1 - e[:, None, None]) + e[:, None, None] * (A(10, 30, 26) + 10 * s_[:, None, None])
    a.tr += a.r(26 * ss(a.t, 2.3, 2.45) * (1 - ss(a.t, 3.4, 3.5)) + 32 * ss(a.t, 4.7, 4.85) * (1 - ss(a.t, 6.3, 6.8)), 5, .55); a.tl += a.r(20 * e, 2, .7); a.levre -= 8 * ss(a.t, 4.9, 5.5) * (1 - ss(a.t, 6.4, 7)); a.machoire += 3 * e; a.dl += 5 * e; a.respirer(.2, .5); a.doigts_vivants(5, .5, 7); return a


@clip(True)
def imite():
    """Elle parle avec la voix de la grand-mère : la bouche articule, un peu en retard et trop grand, le reste du corps est mort. La tête cherche l'intonation."""
    a = tenue(Acteur(8.0, True), 24, (4, 4, 0)); r = np.random.default_rng(5); t0 = .3; m = np.zeros(a.n)
    while t0 < 6.6:
        m += r.uniform(9, 24) * coup(a.t, t0, .07, .12); t0 += r.choice([.17, .20, .24, .24, .30, .75], p=[.2, .25, .2, .15, .12, .08])
    a.machoire += a.r(m, 7, .7); a.levre += a.r(np.roll(m, 3) * .22 - 2.0, 6, .7); a.tr += a.r(a.c((0, 0), (1.1, 6), (1.25, 19), (2.9, 17), (3.05, -9), (4.6, -10), (4.8, 12), (6.6, 12), (8, 0)), 3, .55); a.tt += -.18 * a.r(m, 3, .6) + a.b(.4, 2, 6); a.tl += a.b(.25, 5, 9); a.bras["R"] = [np.full(a.n, 26.0), np.full(a.n, 10.0), np.full(a.n, 8.0), 60 + a.r(m, 1.5, .6) * .6]; a.doigts_vivants(9, .8, 13); a.respirer(.2, .4); return a


@clip(True)
def traine():
    """Elle traîne quelque chose de lourd derrière elle, de la main droite (prise à 45 cm du sol, 75 cm derrière la racine). Elle tire, ça résiste, ça vient. 0,32 m/s."""
    a = Acteur(2.8, True); v = .32; ph, g = a.allure(v, 2.8, ecart=.12, lever=.045, appui=.68, talon=2, pointe=34, avance=.06, ouverture=(18, 18)); p = 2 * np.pi * ph; tenue(a, 34, (0, 10, 0)); a.bt += 8; ti = np.sin(2 * p + .4); a.bassin[:, 1] -= .06 + .025 * ti; a.bassin[:, 2] -= .10 + .02 * np.cos(2 * p); a.dl -= 26 + 6 * np.sin(p); a.dr -= 9; a.bassin[:, 0] += .04 * (a.r(g, 1.3, .7) - .5) * 2; a.dt += 5 * ti; b = a.vers_monde(A(-.30, .62, .50)); b[:, 1] += .05 * ti; b[:, 2] += .025 * np.sin(2 * p + 1); a.tenir("R", b, 1.0, unit(A(-.1, .8, -.6)), unit(A(.9, .2, .1)), A(-1, .2, .5)); a.doigts["R"] = np.tile(A(56, 66, 44), (a.n, 4, 1)); a.bras["L"] = [22 + 16 * np.sin(p + .5), np.full(a.n, 16.0), np.full(a.n, 6.0), np.full(a.n, 34.0)]; a.machoire += 7 + 4 * np.maximum(ti, 0); a.tl += -8 + 4 * np.sin(p); a.doigts_vivants(0.0, .6, 2); a.respirer(.7, 1.3); return a


@clip(True)
def assise():
    """Assise au bord d'un lit ou d'un banc (assise à 45 cm du sol), effondrée, le visage caché par les cheveux, les mains ouvertes sur les genoux. Elle se balance à peine."""
    a = Acteur(7.0, True); a.bt += 14; a.dt += 46; a.bassin += A(0, .10, -.40); w = np.sin(2 * np.pi * a.t / 3.5); a.dt += 3 * w; a.tt += 62 + 4 * np.sin(2 * np.pi * a.t / 3.5 - .8); a.tr += 7; a.tl -= 6
    for n in "LR":
        c = SIGNE[n]; a.pied[n]["p"] = np.tile(A(c * .15, -.36, 0), (a.n, 1)); a.pied[n]["lacet"][:] = -c * 6; a.genou[n] = np.tile(A(c * .1, -1, .3), (a.n, 1)); a.tenir(n, np.stack([c * .13 + 0 * w, -.27 - .012 * w, .60 + 0 * w], 1), 1.0, unit(A(-c * .22, -.85, -.42)), unit(A(-c * .25, -.4, 1)), A(c, .5, -.1)); a.doigts[n] = np.tile(A(14, 24, 20), (a.n, 4, 1))
    a.doigts_vivants(7, .4, 8); a.respirer(.29, 1.3); return a


@clip()
def assise_leve():
    """Suite d'« assise » : le balancement s'arrête, la tête se lève d'un coup, trop haut, les cheveux glissent. Elle se met debout sans s'aider des mains."""
    a = Acteur(5.0); u = ss(a.t, 2.4, 4.1); q = 1 - u; h = a.r(ss(a.t, .75, .87), 5, .5); a.bt += 14 * q + 7 * u + 26 * np.sin(np.pi * u); a.dt += 46 * q * (1 - .35 * h) + 17 * u; a.dr -= 4 * u; a.dl += 5 * u; a.bassin += A(0, .10, -.40)[None] * q[:, None] + A(-.018, .055, -.055)[None] * u[:, None]; a.bassin[:, 1] -= .20 * np.sin(np.pi * u) ** 2; a.tt += 62 * (1 - h) + (-6 * q + 4 * u) * h; a.tr += 7 + 16 * h * q; a.tl += -6 * (1 - h); a.machoire += 8 * h
    for n in "LR":
        c = SIGNE[n]; a.pied[n]["p"] = np.tile(A(c * .15, -.36, 0), (a.n, 1)); a.pied[n]["lacet"][:] = -c * 6; a.genou[n] = np.tile(A(c * .1, -1, .3), (a.n, 1)); m = 1 - ss(a.t, 2.3, 3.0); a.tenir(n, A(c * .13, -.27, .60), m, unit(A(-c * .22, -.85, -.42)), unit(A(-c * .25, -.4, 1)), A(c, .5, -.1)); a.doigts[n] = np.tile(A(14, 24, 20), (a.n, 4, 1)) * (1 - .4 * u[:, None, None])
    a.pas("L", 1.9, 2.25, (.13, -.12), 6, .03); a.pas("R", 2.15, 2.5, (-.12, -.06), -6, .03); a.pas("L", 4.1, 4.5, CHEVILLE["L"][:2], 0, .04); a.pas("R", 4.45, 4.85, CHEVILLE["R"][:2], 0, .04); a.doigts_vivants(6, .5, 8); a.respirer(.3, .8); return a


import passages                                                                  # the doors, too low and too narrow for her


def jouer(nom):
    a = CLIPS[nom]["fn"]().resoudre(); a.nom = nom; return a


if __name__ == "__main__":
    if "planche" in sys.argv:
        i = sys.argv.index("planche")
        for nom in sys.argv[i + 2].split(","):
            a = jouer(nom); T = [float(k) for k in sys.argv[i + 3].split(",")] if len(sys.argv) > i + 3 else None; planche(a, sys.argv[i + 1] % nom if "%" in sys.argv[i + 1] else sys.argv[i + 1], T, taille=(200, 290)); print(nom, a.n, {k: round(float(v), 4) for k, v in a.ecrase.items()}, "bassin le plus bas %.2f" % (a.P["hips"][:, 2].min()))
