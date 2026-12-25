"""The puppeteer: a clip is written as curves (hips, spine, head, hands, feet, fingers, jaw) and solved into bone turns.

Feet are nailed to the ground by inverse kinematics, hands reach real places or hang and lag behind like dead weight.
"""
from squelette import *

SQ = Squelette()
CHEVILLE = {n: SQ.tete["foot" + n] for n in "LR"}
ORTEIL = {n: A(c * .125, -.160, 0) for c, n in ((1, "L"), (-1, "R"))}
TALON = {n: A(c * .100, .070, 0) for c, n in ((1, "L"), (-1, "R"))}
if QUATRE:
    import carrure
    ORTEIL, TALON = ({n: carrure.porter("foot" + n, q[n]) for n in "LR"} for q in (ORTEIL, TALON))
SIGNE = dict(L=1, R=-1)


def sol_plat(p):
    return np.zeros(len(p))


_MAIN = {}


def _main(k):
    """Skin points of one hand, bone by bone (the thumb with the palm), a few dozen each: what may not go through the floor."""
    if k not in _MAIN:
        V, _, J, W, _, noms = peau(); dom = np.array(noms)[J[np.arange(len(V)), W.argmax(1)]]; q = {b: V[dom == b] for b in SQ.noms if b.endswith(k) and (b[0] == "f" and b[1].isdigit() or b[:2] in ("t0", "t1") or b.startswith("hand"))}; o = {b: v[::max(1, len(v) // 40)] if len(v) else SQ.bout[b][None] for b, v in q.items() if b[0] == "f"}; o["hand" + k] = np.vstack([v[::4] for b, v in q.items() if b[0] != "f"]); _MAIN[k] = o
    return _MAIN[k]


def _pied(k):
    if "p" + k not in _MAIN:
        V, _, J, W, _, noms = peau(); _MAIN["p" + k] = V[(np.array(noms)[J[np.arange(len(V)), W.argmax(1)]] == "foot" + k) & (V[:, 2] < CHEVILLE[k][2])]
    return _MAIN["p" + k]


def coude_continu(S, W, pole, l1, l2, bas, haut, seuil=40, demi=7):
    """The elbow turns round the line from the shoulder to the hand. Where it would jump from one side to the other between two frames, it goes round in half a second instead, away from the trunk. Elsewhere nothing changes."""
    n = len(S)
    if n < 4:
        return pole
    d = W - S; L = np.linalg.norm(d, axis=1); u = d / np.maximum(L, 1e-6)[:, None]; h = unit(pole - u * (pole * u).sum(1, keepdims=True)); e = np.empty((n, 3)); e[0] = h[0]
    for i in range(1, n):                                                        # a frame carried along without spinning
        v = e[i - 1] - u[i] * (e[i - 1] @ u[i]); e[i] = v / max(np.linalg.norm(v), 1e-9)
    g = np.cross(u, e); p = np.degrees(np.arctan2((h * g).sum(1), (h * e).sum(1))); f = np.degrees(np.unwrap(np.radians(p))); r = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * np.maximum(L, 1e-6)), -1, 1); saut = [i for i in range(1, n) if abs(f[i] - f[i - 1]) > (seuil if np.linalg.norm(d[i] - d[i - 1]) > .02 else seuil / 2) and l1 * np.sqrt(1 - r[i] ** 2) * np.radians(abs(f[i] - f[i - 1])) > .09 + 1.2 * np.linalg.norm(d[i] - d[i - 1])]
    if not saut:
        return pole
    lots = [[saut[0], saut[0]]]
    for i in saut[1:]:
        if i - lots[-1][1] <= 4:
            lots[-1][1] = i
        else:
            lots.append([i, i])
    F = f.copy()
    for a, b in lots:
        for _ in range(8):                                                       # the quick turns next to the jump belong to it
            a = a - 1 if a > 1 and abs(f[a - 1] - f[a - 2]) > 12 else a; b = b + 1 if b < n - 1 and abs(f[b + 1] - f[b]) > 12 else b
        i, j = max(a - demi, 0), min(b + demi, n - 1); D = f[j] - f[i]; D = (D + 180) % 360 - 180; m = (i + j) // 2
        def loin(q):                                                             # how far from the trunk the elbow passes halfway
            q = np.radians(q); k = e[m] * np.cos(q) + g[m] * np.sin(q); E = S[m] + u[m] * l1 * r[m] + k * l1 * np.sqrt(1 - r[m] ** 2); t = haut[m] - bas[m]; z = np.clip(((E - bas[m]) @ t) / (t @ t), -.8, 1.4); return np.linalg.norm(E - bas[m] - z * t) - .25 * max(0, k[2])
        autre = D - 360 * np.sign(D or 1)
        if abs(D) > 110 and loin(f[i] + autre / 2) > loin(f[i] + D / 2) + .03:
            D = autre
        t = np.linspace(0, 1, j - i + 1); F[i:j + 1] = f[i] + D * t * t * t * (t * (6 * t - 15) + 10); F[j + 1:] += f[i] + D - f[j]
    q = np.radians(F); return e * np.cos(q)[:, None] + g * np.sin(q)[:, None]


class Acteur:
    def __init__(s, duree, boucle=False):
        s.boucle = duree if boucle else None; s.n = int(round(duree * IPS)) + 1; s.t = np.arange(s.n) / IPS; s.duree = duree; z = lambda *k: np.zeros((s.n,) + k)
        s.racine, s.lacet = z(3), z()                                             # where the root goes, and where it faces (degrees)
        s.bassin, s.bt, s.br, s.bl = z(3), z(), z(), z()                          # hips: move from rest (root axes), lean, tilt, turn
        s.dt, s.dr, s.dl = z(), z(), z()                                          # back, chest against hips
        s.tt, s.tr, s.tl = z(), z(), z()                                          # head, told against the ground and the root's facing
        s.libre = np.zeros(s.n)                                                   # 1: head told against the chest instead
        s.cou = np.full(s.n, .5)                                                  # share of the turn the neck takes
        s.ep = {n: [z(), z()] for n in "LR"}                                      # collar bones: raised, forward
        s.bras = {n: [np.full(s.n, 4.0), np.full(s.n, 9.0), z(), np.full(s.n, 18.0)] for n in "LR"}      # hanging arm: forward, away from the body, turned in, elbow
        s.poignet = {n: [z(), z(), z()] for n in "LR"}                            # hand against forearm: curl, side, twist
        s.main = {n: None for n in "LR"}                                          # reaching: dict(p, w, pole, vers, paume)
        s.mou = {n: (2.1, .42) for n in "LR"}                                     # spring of the hanging arms, None to lock them
        s.pied = {n: dict(p=np.repeat(CHEVILLE[n][None] * [1, 1, 0], s.n, 0), tangage=z(), lacet=z(), roulis=z()) for n in "LR"}
        s.genou = {n: np.repeat(A(SIGNE[n] * .25, -1, 0)[None], s.n, 0) for n in "LR"}
        s.doigts = {n: np.tile(A(9, 11, 9), (s.n, 4, 1)) for n in "LR"}           # curl of each joint
        s.ecart = {n: np.full(s.n, 2.0) for n in "LR"}; s.pouce = {n: np.full(s.n, 8.0) for n in "LR"}
        s.machoire, s.levre = np.full(s.n, 4.0), z(); s.yeux = z(2)               # degrees: right-left, up-down
        s.sol = sol_plat; s.jambes_libres = False; s.pli = 0.0; s.ecrase = {}; s.descente_auto = True; s.plafond = False; s.touche_sol = True; s.decor = []

    # -------------------------------------------------- helpers to write
    def c(s, *K):
        return cles(s.t, K, s.boucle)

    def b(s, f, amp=1.0, graine=0, d=1):
        return bruit(s.t, f, graine, s.boucle, d) * amp

    def r(s, x, f=2.0, z=.45):
        return ressort(x, f, z, s.boucle is not None)

    def vers_monde(s, p):
        """From root axes to the ground's."""
        return s.racine + ap(rot(HAUT, s.lacet), np.broadcast_to(np.asarray(p, float), (s.n, 3)))

    def respirer(s, f=.28, amp=1.0, graine=0):
        """Slow heavy breath: chest, shoulders, jaw."""
        k = (max(1, round(f * s.boucle)) / s.boucle) if s.boucle else f; ph = 2 * math.pi * k * s.t + graine; x = np.sin(ph) * .8 + np.sin(2 * ph + .7) * .2; s.dt = s.dt - 1.6 * amp * x; s.tt = s.tt - .5 * amp * x; s.machoire = s.machoire + .9 * amp * (1 - x)
        for n in "LR":
            s.ep[n][0] = s.ep[n][0] + 2.0 * amp * x
        return x

    def doigts_vivants(s, amp=9.0, f=.55, graine=0):
        """Each finger lives its own life, a slow wave from the little one to the first."""
        for j, n in enumerate("LR"):
            w = bruit(s.t, f, graine + 31 * j, s.boucle, 4); w = w * .6 + np.stack([np.interp(s.t - .11 * i, s.t, w[:, 0], period=s.boucle) for i in range(4)], 1) * .7; s.doigts[n] = s.doigts[n] + w[..., None] * amp * A(1, .8, .5); s.pouce[n] = s.pouce[n] + bruit(s.t, f * .7, graine + 9 + j, s.boucle) * amp * .5

    def griffes(s, n, ouvert, k=1.0):
        """ouvert 0..1: from a loose hand to a rake: first joints back, last ones hooked, fingers spread."""
        o = np.broadcast_to(np.asarray(ouvert, float), (s.n,))[:, None, None]; s.doigts[n] = s.doigts[n] * (1 - o) + o * A(-16, 26, 30) * k; s.ecart[n] = s.ecart[n] * (1 - o[:, 0, 0]) + 10 * o[:, 0, 0]; s.pouce[n] = s.pouce[n] * (1 - o[:, 0, 0]) - 22 * o[:, 0, 0]

    # -------------------------------------------------- walking
    def allure(s, vitesse, T, ecart=.10, lever=.055, appui=.62, decal=.5, traine=(0, 0), talon=12, pointe=34, avance=0.0, ouverture=(8, 8), phase0=0.0, retard=(0, 0)):
        """Steady walk along the root's path. vitesse m/s, T duration of two steps. traine 0..1 per foot (left, right): the foot is pulled along the ground instead of lifted.
        Returns the phase and the weight carried by the left foot (0..1), for the hips to follow."""
        L = vitesse * T; appuis = []
        for j, n in enumerate("LR"):
            ph = s.t / T + phase0 + decal * j; k = np.floor(ph); u = ph - k; ap_ = appui + retard[j]; y_pose = lambda k: (k - phase0 - decal * j) * L + L * ap_ * .5 + avance            # forward distance where the foot lands at the start of cycle k
            v = np.clip((u - ap_) / (1 - ap_), 0, 1); e = ss(v, 0, 1) * (1 - traine[j]) + traine[j] * ss(v, .08, .92); d = y_pose(k) * (1 - e) + y_pose(k + 1) * e
            z = lever * (1 - .82 * traine[j]) * np.sin(np.pi * v ** .8) ** 1.3 * (u >= ap_); tg = np.where(u < .10, -talon * (1 - ss(u, 0, .10)), 0) + pointe * ss(u, ap_ * .62, ap_) * (u < ap_); tg = np.where(u >= ap_, pointe * (1 - ss(v, 0, .45)) - talon * ss(v, .55, 1.0) + 10 * traine[j] * np.sin(np.pi * v), tg)
            c = SIGNE[n]; s.pied[n]["p"] = np.stack([np.full(s.n, c * ecart) + c * .02 * np.sin(np.pi * v), -d, z], 1); s.pied[n]["tangage"] = tg; s.pied[n]["lacet"] = np.full(s.n, c * ouverture[j]) + c * 6 * np.sin(np.pi * v) * traine[j]; appuis.append(ss(u, 0, .14) * (1 - ss(u, ap_ - .14, ap_)))
        s.racine[:, 1] = -vitesse * s.t; g = appuis[0] / (appuis[0] + appuis[1] + 1e-6); return s.t / T + phase0, g

    def allure_mains(s, vitesse, T, ecart=.24, avance=.55, appui=.60, decal=(.5, 0), lever=.10, phase0=0.0, haut=.012, axe=(0, -1, 0)):
        """Hands walking on the ground, nailed while they carry weight. Call after allure()."""
        L = vitesse * T; u0 = np.asarray(axe, float)
        for j, n in enumerate("LR"):
            c = SIGNE[n]; ph = s.t / T + phase0 + decal[j]; k = np.floor(ph); u = ph - k; f = lambda k: (k - phase0 - decal[j]) * L + L * appui * .5 + avance; v = np.clip((u - appui) / (1 - appui), 0, 1); e = ss(v, .05, .95); d = f(k) * (1 - e) + f(k + 1) * e; h = np.sin(np.pi * v) * (u >= appui)
            p = u0[None] * d[:, None] + A(1, 0, 0) * (c * (ecart + .05 * h))[:, None]; p[:, 2] += .045 + haut + lever * h; s.main[n] = dict(p=p, w=1.0, pole=A(c * .9, .35, .55), vers=unit(A(c * .25, -1, -.10)[None] + h[:, None] * A(0, .2, -.9)), paume=A(0, -.05, -1.0)); s.doigts[n] = np.stack([-6 - 6 * (1 - h), 16 + 18 * h, 20 + 14 * h], 1)[:, None, :] * np.ones((1, 4, 1)); s.ecart[n] = np.full(s.n, 9.0)

    def pas(s, n, t0, t1, p, lacet=None, lever=.05, tangage=22, force=0.0):
        """One step: foot n leaves at t0 and lands at t1 on p (x, y), ground axes. Applies to every later frame."""
        q = s.pied[n]; i = min(s.n - 1, int(round(t0 * IPS))); a, la = q["p"][i].copy(), q["lacet"][i]; la1 = la if lacet is None else lacet; u = np.clip((s.t - t0) / (t1 - t0), 0, 1); e = ss(u, 0, 1) if not force else ss(u, 0, 1) ** (1 + force); m = s.t >= t0; b = A(p[0], p[1], p[2] if len(p) > 2 else 0)
        z = lever * np.sin(np.pi * u ** (.85 + .6 * force)) ** 1.2; q["p"][m] = (a + (b - a) * e[:, None])[m]; q["p"][m, 2] += z[m]; q["lacet"][m] = (la + (la1 - la) * e)[m]; q["tangage"][m] = (tangage * np.sin(np.pi * np.clip(u * 1.6, 0, 1)) * (u < .625) - tangage * .35 * np.sin(np.pi * np.clip((u - .55) / .45, 0, 1)))[m]

    def suivre(s, T=1.0, t0=0.0, t1=None, ecart=.095, lever=.05, appui=.60, premier="L", tangage=20, ouverture=10, traine=(0, 0), fin=True):
        """Plans the steps that carry the root along its path, whatever its turns and speed: each foot lands where the body will be."""
        t1 = s.duree if t1 is None else t1; sw = (1 - appui) * T; vf = (s.racine[-1] - s.racine[-4]) / (3 / IPS); f = lambda t: np.array([np.interp(t, s.t, s.racine[:, 0]), np.interp(t, s.t, s.racine[:, 1])]) + vf[:2] * max(0, t - s.duree); g = lambda t: np.interp(t, s.t, s.lacet); k = 0; ordre = ["L", "R"] if premier == "L" else ["R", "L"]; t = t0; calme = 0
        while t < t1 + (T if fin else 0) and (t + sw < s.duree + .01 or (not fin and t < s.duree)) and calme < 2:
            n = ordre[k % 2]; c = SIGNE[n]; tp = t + sw + appui * T * .5; tp = tp if not fin else min(tp, s.duree); l = g(tp); a = math.radians(l); p = f(tp) + np.array([math.cos(a), math.sin(a)]) * c * ecart + np.array([-math.sin(a), math.cos(a)]) * CHEVILLE[n][1]; i = min(s.n - 1, int(round(t * IPS))); q = s.pied[n]; d = np.linalg.norm(q["p"][i, :2] - p); dl = abs(q["lacet"][i] - l - c * ouverture)
            if d > .03 or dl > 12:
                j = 0 if n == "L" else 1; s.pas(n, t, t + sw * (1 + .25 * traine[j]), p, l + c * ouverture, lever * (1 - .8 * traine[j]) * min(1, .35 + d / .4), tangage); calme = 0
            else:
                calme += t > t1 - T
            k += 1; t += T / 2
        ap_ = {n: s.pied[n]["p"][:, 2] < .004 for n in "LR"}; from scipy.ndimage import gaussian_filter1d
        w = gaussian_filter1d(np.where(ap_["L"] & ~ap_["R"], 1.0, np.where(ap_["R"] & ~ap_["L"], -1.0, 0.0)), T * IPS * .13); s.bassin[:, 0] += .034 * w; s.br += -2.2 * w; return w

    def viser(s, p, w=1.0, os_="head", decal=(0, 0, 0), tours=4, vertical=True, dos=False):
        """Moves the hips so that a bone's head (plus `decal`, told in its rest axes) comes to p, w 0..1 per frame."""
        for _ in range(tours):
            s.resoudre(); d = (np.asarray(p, float) - s.P[os_] - ap(s.G[os_], A(*decal))) * np.broadcast_to(np.asarray(w, float), (s.n,))[:, None]; d = ap(tr(rot(HAUT, s.lacet)), d); 
            if dos:                                                              # the height is found by bending the back, not by sinking the hips
                s.dt = s.dt - np.degrees(np.clip(d[:, 2], -.2, .2) / .75); d[:, 2] = 0
            d[:, 2] *= vertical; s.bassin = s.bassin + d
        return s

    def tenir(s, n, p, w, vers, paume, pole=None, brut=False):
        """The hand reaches p (ground axes) as far as w allows."""
        p = np.broadcast_to(np.asarray(p, float), (s.n, 3)); q = dict(p=p, w=np.broadcast_to(np.asarray(w, float), (s.n,)), vers=vers, paume=paume); q.update(dict(pole=pole) if pole is not None else {}); s.main[n] = q

    # -------------------------------------------------- solving
    def au_sol(s, k, W, Gh, peau_=.003):
        """Finger angles opened until the nails lie on the ground, and how much the wrist must still rise (metres, smooth in time)."""
        from scipy.ndimage import gaussian_filter1d, maximum_filter1d
        c = SIGNE[k]; md = "wrap" if s.boucle else "nearest"; D = np.array(np.broadcast_to(s.doigts[k], (s.n, 4, 3)), float); H = SQ.tete["hand" + k]; N = lambda x: np.broadcast_to(np.asarray(x, float), (s.n,)); ouvert = np.zeros((s.n, 4)); part = (1.0, .75, .45); Q = _main(k)
        doux = lambda x: (lambda y: np.concatenate([y, y[:1]]) if s.boucle else y)(gaussian_filter1d(maximum_filter1d(x[:-1] if s.boucle else x, 5, axis=0, mode=md), 1.5, axis=0, mode=md)); bas_ = lambda g, p, b, av: p[:, 2] + ((Q[b] - av) @ g[:, 2, :].T).min(0)
        def mesurer(o):
            z = np.zeros((s.n, 4))
            for i in range(4):
                g, p, av = Gh, W, H; r = []
                for j in range(3):
                    b = "f%d%d%s" % (i, j, k); p = p + ap(g, SQ.tete[b] - av); av = SQ.tete[b]; cr = rot(A(0, 1, 0), c * (D[:, i, j] - o[:, i] * part[j])); g = g @ (cr @ rot(GAUCHE, (i - 1.5) * N(s.ecart[k])) if j == 0 else cr); r.append(bas_(g, p, b, av))
                z[:, i] = np.min(r, 0) - peau_
            return z
        z = mesurer(ouvert)
        if z.min() >= 0 and (W[:, 2] + ((Q["hand" + k] - H) @ Gh[:, 2, :].T).min(0)).min() > peau_:
            return D, np.zeros(s.n)
        lim = np.minimum(46, 28 + D.max(2))
        for _ in range(6):
            ouvert = np.clip(ouvert + np.degrees(np.maximum(-z, 0) / .15) * .9 - np.where((z > .012) & (ouvert > 0), 4, 0), 0, lim); z = mesurer(ouvert)
        ouvert = doux(ouvert); z = mesurer(ouvert); base = W[:, 2] + ((Q["hand" + k] - H) @ Gh[:, 2, :].T).min(0) - peau_; reste = np.maximum(-np.minimum(z.min(1), base), 0); return D - ouvert[..., None] * A(*part), doux(reste)

    def resoudre(s):
        n = s.n; N = lambda x: np.broadcast_to(np.asarray(x, float), (n,)); Rr = rot(HAUT, N(s.lacet)); R = {}
        R["hips"] = euler(N(s.bt), N(s.br), N(s.bl), n); R["spine"] = euler(N(s.dt) * .5, N(s.dr) * .5, N(s.dl) * .45, n); R["chest"] = euler(N(s.dt) * .5, N(s.dr) * .5, N(s.dl) * .55, n)
        bassin = np.array(s.bassin); C, Gp = {}, {}
        for k in "LR":                                                           # ankles first: where the ground asks them to be
            q = s.pied[k]; tg = N(q["tangage"]); Rl = rot(HAUT, N(q["lacet"])); Rt = rot(GAUCHE, tg); piv = np.where((tg > 0)[:, None], ORTEIL[k] - CHEVILLE[k] * [1, 1, 0], TALON[k] - CHEVILLE[k] * [1, 1, 0]); h = A(0, 0, CHEVILLE[k][2]); Gp[k] = Rl @ rot(AVANT, -N(q["roulis"])) @ Rt
            C[k] = q["p"] + ap(Rl @ rot(AVANT, -N(q["roulis"])), piv + ap(Rt, h - piv)); C[k][:, 2] += s.sol(q["p"])
            if QUATRE and not s.plafond and s.touche_sol:                        # toes neither
                b = C[k][:, 2] + ((_pied(k) - CHEVILLE[k]) @ Gp[k][:, 2, :].T).min(0) - .002; C[k][:, 2] += np.maximum(-b, 0)
            if s.plafond:                                                        # feet hooked to the ceiling
                Gp[k] = Rl @ rot(GAUCHE, 180.0 - tg); C[k] = q["p"] - A(0, 0, CHEVILLE[k][2])
        for _ in range(2 if s.descente_auto and not s.jambes_libres and not s.plafond else 0):       # hips come down when a leg is too short
            G, P = SQ.poser(R, bassin, s.racine, Rr); bas = np.zeros(n)
            for k in "LR":
                H = P["thigh" + k]; q = SQ.par["thigh" + k]; Lm = (q["l1"] + q["l2"]) * .985; d2 = ((H - C[k])[:, :2] ** 2).sum(1); zmax = C[k][:, 2] + np.sqrt(np.maximum(Lm * Lm - d2, .01)); bas = np.minimum(bas, zmax - H[:, 2])
            from scipy.ndimage import gaussian_filter1d, minimum_filter1d
            md = "wrap" if s.boucle else "nearest"; bas = bas[:-1] if s.boucle else bas; bas = gaussian_filter1d(minimum_filter1d(bas, 5, mode=md), 1.6, mode=md); bas = np.r_[bas, bas[:1]] if s.boucle else bas; bassin[:, 2] += bas
        G, P = SQ.poser(R, bassin, s.racine, Rr)
        # head: told against the ground, the neck shares the way
        T = Rr @ euler(N(s.tt), N(s.tr), N(s.tl), n); L_ = G["chest"] @ euler(N(s.tt), N(s.tr), N(s.tl), n); T = melange(T, L_, N(s.libre)) if np.any(s.libre) else T; Gn = melange(G["chest"], T, N(s.cou)); R["neck"] = tr(G["chest"]) @ Gn; R["head"] = tr(Gn) @ T
        R["jaw"] = rot(GAUCHE, np.maximum(N(s.machoire), 0)); R["levre"] = rot(GAUCHE, N(s.levre)); ye = rot(HAUT, N(s.yeux[:, 0])) @ rot(GAUCHE, -N(s.yeux[:, 1])); R["oeilL"] = R["oeilR"] = ye
        for k in "LR":
            c = SIGNE[k]; R["clav" + k] = rot(AVANT, c * N(s.ep[k][0])) @ rot(HAUT, -c * N(s.ep[k][1]))
        G, P = SQ.poser(R, bassin, s.racine, Rr); Gc = G["chest"]
        av = ap(Gc, AVANT); lac = np.degrees(np.unwrap(np.arctan2(av[:, 0], -av[:, 1]))); Rc = rot(HAUT, lac)                                   # arms hang from the way the chest faces, and from gravity
        bout = {}
        for k in "LR":
            c = SIGNE[k]; av_, ec, tw, co = (N(x) for x in s.bras[k]); ec = -ec if s.plafond else ec; S = P["arm" + k]; q = SQ.par["arm" + k]; u = Rc @ rot(AVANT, c * ec) @ rot(GAUCHE, -av_); d = ap(u, A(0, 0, -1)); hz = ap(u @ rot(HAUT, c * -tw), A(-1, 0, 0)); hz = unit(hz - d * (hz * d).sum(1, keepdims=True)); d2 = ap(rot(hz, co), d)
            W = S + d * q["l1"] + d2 * q["l2"]; pole = unit(-(d2 - d * (d2 * d).sum(1, keepdims=True)) + 1e-6 * A(0, 1, 0))
            if s.mou[k]:
                W0 = W; W = ressort(W - s.racine, *s.mou[k], boucle=s.boucle is not None) + s.racine; W[:, 2] = np.maximum(W[:, 2], np.minimum(W0[:, 2], .30))
            pole = unit(pole * .5 + ap(Rc, A(c * .35, 1, -.1)) * .5); m = s.main[k]; w = None
            if m is not None:
                w = N(m.get("w", 1.0))[:, None]; W = W * (1 - w) + np.asarray(m["p"], float) * w; pole = unit(pole * (1 - w) + unit(np.broadcast_to(np.asarray(m.get("pole", ap(Rc, A(c * .6, .7, -.5))), float), (n, 3))) * w)
            if QUATRE:
                pole = coude_continu(S, W, pole, q["l1"], q["l2"], P["chest"], P["neck"] if "neck" in P else P["chest"] + A(0, 0, .3))
            G1, G2, E, W = SQ.deux_os("arm" + k, S, W, pole); f = unit(W - E)
            cu, co_, tw = (N(x) for x in s.poignet[k]); Gh = G2 @ rot(A(0, 1, 0), c * cu) @ rot(GAUCHE, co_) @ rot(HAUT, c * tw)
            if m is not None and "vers" in m:                                    # fingers towards `vers`, palm towards `paume`
                v = unit(np.broadcast_to(np.asarray(m["vers"], float), (n, 3))); pm = unit(np.broadcast_to(np.asarray(m["paume"], float), (n, 3))); Gi = repere(v, pm) @ SQ.par["hand" + k].T; Gh = melange(Gh, Gi, w[:, 0])
            if QUATRE and not s.plafond and s.touche_sol:                        # nails do not go through the floor: the fingers give first, then the elbow
                D, haut = s.au_sol(k, W, Gh); s.doigts[k] = D
                if haut.max() > 1e-4:
                    W = W + haut[:, None] * A(0, 0, 1); G1, G2b, E, W = SQ.deux_os("arm" + k, S, W, pole); G2 = G2b
            M = tr(G2) @ Gh; ax = SQ.par["arm" + k]["F2"][:, 0]; from scipy.spatial.transform import Rotation as Ro                        # most of the twist goes to the forearm, hidden in the sleeve
            qv = Ro.from_matrix(M).as_quat(); pr = (qv[:, :3] * ax).sum(1); ang = np.degrees(2 * np.arctan2(pr, qv[:, 3])); ang = (ang + 180) % 360 - 180; G2 = G2 @ rot(ax, ang * .72)
            R["arm" + k] = tr(G["clav" + k]) @ G1; R["fore" + k] = tr(G1) @ G2; R["hand" + k] = tr(G2) @ Gh; bout[k] = W
            for i in range(4):
                for j in range(3):
                    cr = rot(A(0, 1, 0), c * s.doigts[k][:, i, j]); R["f%d%d%s" % (i, j, k)] = cr @ rot(GAUCHE, (i - 1.5) * N(s.ecart[k])) if j == 0 else cr
            R["t0" + k] = rot(GAUCHE, -N(s.pouce[k]) * .5) @ rot(A(0, 1, 0), c * N(s.pouce[k]) * .5); R["t1" + k] = rot(GAUCHE, -N(s.pouce[k]) * .7)
        for k in "LR":
            if s.jambes_libres:
                break
            H = P["thigh" + k]; Rl = rot(HAUT, N(s.pied[k]["lacet"])); pole = s.genou[k]; pole = ap(Rr, pole) if s.plafond else unit(ap(G["hips"], pole) * .55 + ap(Rl, A(SIGNE[k] * .1, -1, 0)) * .45 + A(0, 0, .15)); G1, G2, K, W = SQ.deux_os("thigh" + k, H, C[k], pole); s.ecrase[k] = np.linalg.norm(W - C[k], axis=1).max()
            R["thigh" + k] = tr(G["hips"]) @ G1; R["shin" + k] = tr(G1) @ G2; R["foot" + k] = tr(G2) @ Gp[k]
        G, P = SQ.poser(R, bassin, s.racine, Rr); s.R, s.bassin_final, s.G, s.P = R, bassin, G, P; return s


# ---------------------------------------------------------------- quick look: a small software renderer
from numba import njit


@njit(cache=True, fastmath=True)
def _raster(Q, F, C, H, W, Z, I):
    for k in range(len(F)):
        a, b, c = F[k]; x0, y0, z0 = Q[a]; x1, y1, z1 = Q[b]; x2, y2, z2 = Q[c]
        if z0 < .05 or z1 < .05 or z2 < .05:
            continue
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9:
            continue
        for y in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
            for x in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d; v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d
                if u < -1e-4 or v < -1e-4 or u + v > 1.0001:
                    continue
                z = z0 + u * (z1 - z0) + v * (z2 - z0)
                if z < Z[y, x]:
                    Z[y, x] = z; I[y, x] = C[k]


def dessiner(X, F, col, cam, cible, angle=36, taille=(300, 420), extra=()):
    """Shaded picture of a triangle soup, lit from the eye and from above. extra: [(points, triangles, colour)]."""
    W, H = taille; e = np.asarray(cam, float); f = unit(np.asarray(cible, float) - e); d = unit(np.cross(f, HAUT)); u = np.cross(d, f); foc = H / 2 / math.tan(math.radians(angle) / 2); Z = np.full((H, W), 1e9); I = np.zeros((H, W, 3)) + A(.10, .11, .13)
    n = 13; g = np.linspace(-3, 3, n); S = np.array([[x, y, 0] for y in g for x in g]) + A(round(cible[0] * 2) / 2, round(cible[1] * 2) / 2, -.002); FS = []; CS = []
    for j in range(n - 1):
        for i in range(n - 1):
            k = j * n + i; FS += [(k, k + 1, k + n + 1), (k, k + n + 1, k + n)]; CS += [A(.23, .22, .21) if (i + j) % 2 else A(.18, .17, .165)] * 2
    lots = [(S, np.array(FS), np.array(CS), False)] + [(np.asarray(a, float), np.asarray(b), np.tile(np.asarray(c, float), (len(b), 1)), True) for a, b, c in extra] + [(X, F, col, True)]
    for V, T, C, om in lots:
        q = V - e; z = q @ f; Q = np.stack([W / 2 + (q @ d) / np.maximum(z, 1e-3) * foc, H / 2 - (q @ u) / np.maximum(z, 1e-3) * foc, z], 1); N_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N_ = unit(N_); v = unit(e - V[T[:, 0]]); l = np.abs((N_ * v).sum(1)) * .62 + .30 * np.clip(N_[:, 2] * np.sign((N_ * v).sum(1)), 0, 1) + .12
        _raster(Q, T.astype(np.int64), C * (l[:, None] if om else 1), H, W, Z, I)
    return (np.clip(I, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)


_PEAU = None


def peau(cible=26000):
    """Light copy of the skinned ogress for the quick looks."""
    global _PEAU
    if _PEAU is None:
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build/apercu_teryel.npz")
        if not os.path.exists(f):
            import bpy
            V, F_, J, W, M, noms = peau_glb(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game/assets/models/teryel_v2.glb")); bpy.ops.wm.read_factory_settings(use_empty=True); from scipy.spatial import cKDTree; lots = []; cc = dict(teryel_robe=(.62, .54, .40), teryel_fouta=(.42, .22, .16), teryel_tete=(.70, .58, .48), teryel_main=(.66, .54, .44), teryel_pied=(.62, .50, .40), oeil=(1, 1, 1), teryel_bouche=(.5, .15, .12), teryel_ongles=(.25, .18, .12))
            for m in np.unique(M):
                T = F_[M == m]; u, i = np.unique(T, return_inverse=True); T = i.reshape(-1, 3); me = bpy.data.meshes.new("m"); me.from_pydata(V[u].tolist(), [], T.tolist()); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; k = o.modifiers.new("d", "DECIMATE"); k.ratio = min(1, dict(teryel_tete=.10, teryel_main=.12, teryel_robe=.16, teryel_fouta=.25).get(m, .12)); bpy.ops.object.modifier_apply(modifier="d"); me = o.data; me.calc_loop_triangles()
                v = np.array([p.co for p in me.vertices]); t = np.array([p.vertices for p in me.loop_triangles]); j = cKDTree(V[u]).query(v)[1]; lots.append((v, t, J[u][j], W[u][j], np.tile(cc.get(m, (.5, .5, .5)), (len(t), 1))))
            k = np.r_[0, np.cumsum([len(l[0]) for l in lots])]; np.savez_compressed(f, V=np.vstack([l[0] for l in lots]), F=np.vstack([l[1] + a for l, a in zip(lots, k)]), J=np.vstack([l[2] for l in lots]), W=np.vstack([l[3] for l in lots]), C=np.vstack([l[4] for l in lots]), noms=np.array(noms))
        d = np.load(f); _PEAU = d["V"].astype(float), d["F"].astype(np.int64), d["J"], d["W"], d["C"], [str(q) for q in d["noms"]]
        if QUATRE:                                                              # the same light copy, on the new build
            V, F_, J, W, C, noms = _PEAU; P = np.zeros((len(V), len(noms))); [np.add.at(P, (np.arange(len(V)), J[:, k]), W[:, k]) for k in range(4)]; _PEAU = carrure.gonfler(V, noms, P), F_, J, W, C, noms
    return _PEAU


def boites(L):
    """Boxes (corner, corner, colour) as triangle soups."""
    out = []
    for lo, hi, c in L:
        v = np.array([[(lo, hi)[(i >> k) & 1][k] for k in range(3)] for i in range(8)], float); f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; out.append((v, np.array(f), c))
    return out


def planche(a, sortie, temps=None, nb=8, vues=(("face", 25), ("profil", 90)), dist=3.6, haut=1.0, angle=38, taille=(250, 360), extra=(), suivre=True, tissu=None):
    """Contact sheet of a solved clip: one row per point of view (degrees round her, 0 = in front)."""
    from PIL import Image, ImageDraw
    extra = list(extra) + boites(a.decor); V, F_, J, W, C, noms = peau(); im = [int(round(t * IPS)) for t in temps] if temps is not None else np.linspace(0, a.n - 1, nb).round().astype(int); out = Image.new("RGB", (taille[0] * len(im), taille[1] * len(vues)))
    fixe = list(extra)
    if tissu is not None:                                                        # simulated cloth in place of the skinned one: (positions per frame, triangles, colours)
        k = ~(np.isclose(C, A(.62, .54, .40)).all(1) | np.isclose(C, A(.42, .22, .16)).all(1)); F_, C = F_[k], C[k]
    for c, i in enumerate(im):
        extra = fixe + ([(tissu[0][i], tissu[1][tissu[2] == q], cc) for q, cc in ((0, (.62, .54, .40)), (1, (.42, .22, .16)))] if tissu is not None else []); X = deformer(V, J, W, noms, a.G, a.P, SQ.tete, i); o = A(a.P["hips"][i, 0], a.P["hips"][i, 1], haut) if suivre else A(0, 0, haut)
        for l, (nom, g) in enumerate(vues):
            if nom == "cam":
                e, ci = g; q = dessiner(X, F_, C, e, ci, angle, taille, extra)
            else:
                h = math.radians(g); q = dessiner(X, F_, C, o + A(math.sin(h) * dist, -math.cos(h) * dist, .35), o, angle, taille, extra)
            q = Image.fromarray(q); ImageDraw.Draw(q).text((5, 4), "%.2f s" % (i / IPS), fill=(255, 220, 120)); out.paste(q, (c * taille[0], l * taille[1]))
    out.save(sortie)
