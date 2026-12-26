"""How the player moves, outside Unreal: called by prepare_joueuse.py, writes one glTF per movement in build/unreal/joueuse/anim/ and gestes.json.

Arms: told in front of the eyes (metres, Blender axes, origin between the eyes): where each wrist goes, where the fingers point, where the palm looks, how much the fingers close.
Legs: feet on the ground, one step per half cycle. The game drives them with the phase that already makes the sound of the steps, so a movement of walk is not played but read at a place.
"""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
from prepare_joueuse import A, MIR, OUT, Sortie, unit
from squelette import cles, repere, rot, ss, bruit

IPS = 30
DEVANT, HAUT, GAUCHE = A(0, -1, 0), A(0, 0, 1), A(1, 0, 0)
FINGERS = ["f0", "f1", "f2", "f3", "t"]
ap = lambda M, v: np.einsum("...ij,...j->...i", M, np.broadcast_to(v, M.shape[:-2] + (3,)))


class Bras:
    """The left arm and hand; the right one is its mirror."""
    def __init__(s, bones):
        s.bones = bones; g = lambda n: bones[n + "L"]; s.sh, s.el, s.wr = g("arm")[0], g("arm")[1], g("fore")[1]; s.d = unit(g("hand")[1] - s.wr); k = unit(g("f00")[0] - g("f30")[0]); p = unit(np.cross(s.d, k)); s.p = p if p[0] < 0 else -p; s.k = unit(k - s.d * (k @ s.d)); s.p = unit(s.p - s.d * (s.p @ s.d))
        s.l1, s.l2 = np.linalg.norm(s.el - s.sh), np.linalg.norm(s.wr - s.el); u, v = unit(s.el - s.sh), unit(s.wr - s.el); s.F1, s.F2 = repere(u, np.cross(u, v)), repere(v, np.cross(u, v)); s.v = v
        s.axe = {}                                                              # what each joint turns around to close
        for f in FINGERS:
            for j in range(3):
                a, b, _ = g(f + str(j)); q = unit(b - a); s.axe[f + str(j)] = unit(np.cross(q, s.p if f != "t" else unit(s.p * .75 - s.k * .65)))
        s.torche = None

    def doigts(s, G, P, plis, ouvre=0.0):
        """plis: per finger, three angles (degrees) per frame, or fixed; the thumb also swings across the palm (fourth value)."""
        T = len(G["hand"]); out, pos = {}, {}
        for i, f in enumerate(FINGERS):
            q = np.broadcast_to(np.asarray(plis[f], float), (T, len(np.asarray(plis[f]).T) if np.ndim(plis[f]) > 1 else len(plis[f]))); up, head = G["hand"], s.wr; at = P["hand"]
            for j in range(3):
                b = f + str(j); a, e, _ = s.bones[b + "L"]; P_ = at + ap(up, a - head); M = rot(s.axe[b], q[:, j])
                if j == 0:
                    M = (rot(s.d, q[:, 3]) if f == "t" else rot(s.p, q[:, 3] if q.shape[1] > 3 else 0 * q[:, 0])) @ M
                out[b] = up @ M; pos[b] = P_; up, head, at = out[b], a, P_
        G.update(out); P.update(pos)

    def pose(s, C, d, p, coude, plis, epaule=None):
        """C: wrist; d: where the fingers point; p: where the palm looks; coude: where the elbow goes. One row per frame."""
        T = len(C); S = np.broadcast_to(s.sh, (T, 3)) + (0 if epaule is None else epaule); d, p = np.broadcast_to(d, (T, 3)), np.broadcast_to(p, (T, 3)); w = C - S; L = np.linalg.norm(w, axis=1); lim = (s.l1 + s.l2) * .995; u = unit(w)
        S = S + u * np.maximum(L - lim, 0)[:, None]; Lc = np.clip(L, .05, lim); c = np.clip((s.l1 ** 2 + Lc ** 2 - s.l2 ** 2) / (2 * s.l1 * Lc), -1, 1); q = np.broadcast_to(coude, (T, 3)); h = unit(q - u * (q * u).sum(1, keepdims=True)); E = S + u * (s.l1 * c)[:, None] + h * (s.l1 * np.sqrt(1 - c * c))[:, None]      # a shoulder comes along when the arm is too short
        a, b = unit(E - S), unit(C - E); n = unit(np.cross(a, b)); G = dict(arm=repere(a, n) @ s.F1.T, fore=repere(b, n) @ s.F2.T); G["hand"] = repere(d, p) @ repere(s.d, s.p).T
        # the wrist does not roll: the forearm does, more and more towards the hand
        R = np.swapaxes(G["fore"], 1, 2) @ G["hand"]; pr = s.p - s.v * (s.p @ s.v); pr = unit(pr); r = ap(R, pr); r = unit(r - s.v * (r @ s.v)[:, None]); ang = np.degrees(np.arctan2(np.cross(np.broadcast_to(pr, r.shape), r) @ s.v, r @ pr)); ang = np.degrees(np.unwrap(np.radians(ang))); G["tw"] = G["fore"] @ rot(s.v, ang * .92)
        P = dict(arm=S, fore=E, hand=C + 0.0); P["tw"] = E + ap(G["fore"], s.bones["twL"][0] - s.el); G["fore"] = G["fore"] @ rot(s.v, ang * .22); s.doigts(G, P, plis); return G, P, E

    def cote(s, G, P, right):
        D = MIR if right else np.eye(3); n = "R" if right else "L"; return {b + n: D @ g @ D for b, g in G.items()}, {b + n: p @ D for b, p in P.items()}

    # ---- the torch, held along the palm: the fingers are closed on it by least squares
    def saisir(s, r=.0172, biais=44.0):
        """Place of the torch in the hand and the angles of the fingers around it."""
        t = np.radians(biais); ax = unit(s.d * np.cos(t) + s.k * np.sin(t)); m = np.mean([s.bones["f%d0L" % i][0] for i in range(4)], 0); o = m - s.d * .010 + s.p * (r + .0125); G0 = dict(hand=np.eye(3)[None]); P0 = dict(hand=s.wr[None]); out = {}
        dist = lambda q: np.linalg.norm((q - o) - ((q - o) @ ax)[..., None] * ax, axis=-1)
        for i, f in enumerate(FINGERS):
            thick = [.0088, .0080, .0072] if f != "t" else [.0105, .0095, .0085]; x0 = [(30, 34, 55, 70)[i], 55, 40, 0] if f != "t" else [10, 15, 15, 25]; lo, hi = ([5, 10, 5, -9], [(60, 60, 92, 92)[i], 108, 72, 9]) if f != "t" else ([-25, -10, -10, -25], [45, 55, 65, 70])
            def err(x):
                G, P = dict(G0), dict(P0); s.doigts(G, P, {g: (x if g == f else [0, 0, 0, 0]) for g in FINGERS}); e = []
                for j in range(3):
                    a, b, _ = s.bones[f + str(j) + "L"]; p0, M = P[f + str(j)][0], G[f + str(j)][0]
                    for u in ((.5, 1.0) if j else (1.0,)) if f != "t" else ((.6, 1.0) if j else ()):
                        e.append((dist(p0 + M @ ((b - a) * u)) - r - thick[j]) * 1000)
                return np.r_[e, (np.array(x) - x0) * (.06 if f == "f0" else .015)]
            q = least_squares(err, x0, bounds=(lo, hi)); out[f] = q.x; print("  torche", f, np.round(q.x), "ecart mm", np.round(q.fun[:-4], 1))
        s.torche = dict(axe=ax, au=o + ax * .020, plis=out); return out


MOLLE = dict(f0=[16, 22, 12, 0], f1=[20, 26, 14, 0], f2=[24, 30, 16, 0], f3=[28, 32, 18, 0], t=[4, 8, 8, 8])           # a hand at rest
OUVERTE = dict(f0=[2, 8, 5, 3], f1=[3, 8, 5, 1], f2=[5, 10, 6, -2], f3=[8, 12, 8, -6], t=[-8, 2, 4, -4])
PLATE = dict(f0=[-12, 6, 4, 4], f1=[-12, 5, 4, 1], f2=[-10, 6, 5, -2], f3=[-7, 8, 6, -7], t=[-10, 0, 2, -8])             # against a door
PRISE = dict(f0=[46, 48, 26, 0], f1=[52, 52, 30, 0], f2=[56, 54, 30, 0], f3=[58, 54, 30, 0], t=[16, 24, 22, 30])
GRIFFE = dict(f0=[8, 40, 30, 5], f1=[6, 42, 32, 1], f2=[8, 42, 32, -3], f3=[12, 44, 32, -8], t=[-4, 22, 20, 6])


def between(t, keys):
    """Hands of the keys (time, fingers), smoothly."""
    return {f: np.stack([cles(t, [(k, h[f][i]) for k, h in keys]) for i in range(4)], 1) for f in FINGERS}


def bras(bones):
    """name -> (turns, places, loop, seconds)"""
    B = Bras(bones); grip = B.saisir(); out = {}; tours = lambda T: np.arange(int(round(T * IPS)) + 1) / IPS
    ax, au = B.torche["axe"], B.torche["au"]
    def lampe(C, vers, roule=0.0):
        """The hand that makes the torch point to `vers`; roule: degrees around the beam, 0 with the thumb on top."""
        f = unit(np.broadcast_to(vers, C.shape)); up = unit(HAUT - f * (f @ HAUT)[:, None]); lat = np.cross(f, up); a = np.radians(np.broadcast_to(roule, (len(C),)))[:, None]; k = up * np.cos(a) + lat * np.sin(a); R = repere(f, k); r0 = repere(ax, unit(B.k - ax * (B.k @ ax))); M = R @ r0.T; return ap(M, B.d), ap(M, B.p)
    # everything is written for a left hand; the right side is mirrored at the end. x > 0: outwards
    L0, R0 = A(.30, -.10, -.62), A(.180, -.340, -.145); bas, dehors = A(.35, .35, -1.0), A(.70, .35, -.75)
    def both(name, t, left, right, loop):
        GL_, PL, _ = left; GR, PR, _ = right; g, p = B.cote(GL_, PL, False); g2, p2 = B.cote(GR, PR, True); g.update(g2); p.update(p2); out[name] = ({b: np.broadcast_to(g[b], (len(t), 3, 3)) for b in bones}, {b: np.broadcast_to(p[b], (len(t), 3)) for b in bones}, loop, t[-1])
    def droite(t, C, vers=A(.02, -1, .015), roule=-58.0, coude=dehors, ep=None):
        d, p = lampe(C, vers, roule); return B.pose(C, d, p, coude, grip, A(.02, -.05, .05) + (0 if ep is None else ep))
    def gauche(t, C, d, p, plis, coude=bas, ep=None):
        return B.pose(C, d, p, coude, plis, ep)
    const = lambda t, v: np.repeat(np.asarray(v, float)[None], len(t), 0)
    # breathing, the torch in the right hand, the left arm down
    T = 5.0; t = tours(T); w = 2 * np.pi * t / T; sway = np.stack([.0022 * np.sin(w + .5), .0016 * np.sin(2 * w), .0042 * np.sin(w)], 1) + bruit(t, .5, 3, T, 3) * .0010; lift = np.stack([0 * w, 0 * w, .003 * np.sin(w - .3)], 1)
    both("repos", t, gauche(t, L0 + sway, A(-.10, -.45, -.9), A(-1, 0, -.1), MOLLE, ep=lift), droite(t, R0 + sway, A(.02, -1, .015) + np.stack([.006 * np.sin(w + 1), 0 * w, .005 * np.sin(w)], 1), ep=lift), True)
    # walk and run: one cycle is two steps, left heel at 0
    for name, T, amp, up in (("marche", 1.0, 1.0, 0.0), ("course", .7, 2.3, 1.0)):
        t = tours(T); w = 2 * np.pi * t / T; s2 = np.abs(np.sin(w)) - .6; c = np.cos(w); R = R0 + A(.012, .015, -.035) * up + np.stack([.0045 * amp * np.sin(w), .0060 * amp * c, .0060 * amp * s2 * (1 + up)], 1); vers = A(.02, -1, .015) + np.stack([.010 * amp * np.sin(w), 0 * w, -.05 * up + .012 * amp * s2], 1)
        L = (L0 if not up else A(.235, -.27, -.40)) + np.stack([-.020 * amp * c * (1 + up * .5), .055 * amp * c * (1 + up * .3), .010 * amp * s2 + .035 * up * -c], 1); dl = A(-.10, -.45, -.9) if not up else unit(A(-.30, -1, .10)); both(name, t, gauche(t, L, dl, A(-1, 0, -.1), MOLLE if not up else PRISE, bas if not up else A(.5, .8, -.6)), droite(t, R, vers), True)
    # the left hand goes and takes
    r = droite(t := tours(.95), const(t, R0) + np.stack([.010 * ss(t, 0, .3) * (1 - ss(t, .5, .95)), .02 * ss(t, 0, .3) * (1 - ss(t, .5, .95)), 0 * t], 1)); path = [(0, L0), (.14, A(.23, -.30, -.40)), (.33, A(.070, -.470, -.115)), (.47, A(.060, -.475, -.115)), (.68, A(.18, -.32, -.36)), (.95, L0)]
    aim = lambda K: np.stack([cles(t, [(k, v[i]) for k, v in K]) for i in range(3)], 1); d = [(0, unit(A(-.10, -.45, -.9))), (.16, unit(A(-.15, -1, -.25))), (.33, unit(A(-.22, -1, .02))), (.50, unit(A(-.30, -1, .06))), (.72, unit(A(-.2, -.9, -.3))), (.95, unit(A(-.10, -.45, -.9)))]; p = [(0, unit(A(-1, 0, -.1))), (.2, unit(A(-.75, 0, -.65))), (.33, unit(A(-.55, -.1, -.8))), (.5, unit(A(-.60, -.1, -.75))), (.95, unit(A(-1, 0, -.1)))]
    both("prendre", t, gauche(t, aim(path), aim(d), aim(p), between(t, [(0, MOLLE), (.20, OUVERTE), (.32, OUVERTE), (.45, PRISE), (.60, PRISE), (.95, MOLLE)]), A(.75, .2, -.65)), r, False)
    # flat against a door, and she leans on it
    t = tours(1.05); path = [(0, L0), (.15, A(.21, -.30, -.36)), (.30, A(.095, -.450, -.120)), (.62, A(.075, -.550, -.110)), (.80, A(.16, -.36, -.32)), (1.05, L0)]; d = [(0, unit(A(-.10, -.45, -.9))), (.15, unit(A(-.12, -.75, .45))), (.28, unit(A(-.16, -.25, 1))), (.62, unit(A(-.20, -.30, 1))), (.80, unit(A(-.15, -.9, .1))), (1.05, unit(A(-.10, -.45, -.9)))]; p = [(0, unit(A(-1, 0, -.1))), (.15, unit(A(-.8, -.5, -.2))), (.28, unit(A(-.1, -1, -.22))), (.62, unit(A(-.12, -1, -.28))), (.82, unit(A(-.9, -.35, -.2))), (1.05, unit(A(-1, 0, -.1)))]
    both("pousser", t, gauche(t, aim(path), aim(d), aim(p), between(t, [(0, MOLLE), (.18, PLATE), (.62, PLATE), (.85, MOLLE), (1.05, MOLLE)]), A(.8, .1, -.6), np.stack([0 * t, -.05 * ss(t, .25, .55) * (1 - ss(t, .65, .95)), 0 * t], 1)), droite(t, const(t, R0) + np.stack([.02 * ss(t, 0, .3) * (1 - ss(t, .6, 1.0)), .05 * ss(t, 0, .3) * (1 - ss(t, .6, 1.0)), -.02 * ss(t, 0, .3) * (1 - ss(t, .6, 1.0))], 1)), False)
    # hidden: the torch against the chest, the other hand over the mouth; she trembles
    T = 3.0; t = tours(T); w = 2 * np.pi * t / T; tr = bruit(t, 5.5, 8, T, 3) * .0011; br = np.stack([0 * w, .0015 * np.sin(2 * w), .003 * np.sin(2 * w)], 1); both("cache", t, gauche(t, A(.115, -.150, -.150) + tr + br, unit(A(-1, -.32, .46)), unit(A(-.10, 1, .12)), dict(MOLLE, f0=[14, 20, 10, 2], f1=[14, 22, 10, 0], f2=[16, 24, 12, -1], f3=[20, 26, 14, -3], t=[6, 8, 10, 10]), A(.8, -.35, -.75)), droite(t, A(.150, -.290, -.215) + tr[::-1] + br, A(.05, -1, -.20), -50.0, dehors), True)
    # caught: both hands up against her wrists, nothing to hold on to
    T = 1.2; t = tours(T); w = 2 * np.pi * t / T; tr = bruit(t, 6.0, 15, T, 3) * .006; both("saisie", t, gauche(t, A(.135, -.330, -.075) + tr, unit(A(-.35, -.55, .85)), unit(A(-.45, -1, -.15)), GRIFFE, A(.8, .1, -.8)), droite(t, A(.205, -.330, -.070) + bruit(t, 6.0, 25, T, 3) * .008, unit(A(-.25, -1, .42)), -40.0, dehors), True)
    # both hands out of the way: reading, looking at an object, scenes
    t = tours(1.0); both("bas", t, gauche(t, const(t, L0), A(-.10, -.45, -.9), A(-1, 0, -.1), MOLLE), droite(t, const(t, A(.30, -.16, -.60)), A(.05, -.8, -.62), -58.0), True); return out, B


# ------------------------------------------------------------------ legs
class Jambes:
    def __init__(s, bones):
        s.b = bones; s.par = {}
        for n in "LR":
            a, k, e = bones["thigh" + n][0], bones["shin" + n][0], bones["shin" + n][1]; u, v = unit(k - a), unit(e - k); w = unit(np.cross(u, v)); s.par[n] = (np.linalg.norm(k - a), np.linalg.norm(e - k), repere(u, w), repere(v, w))

    def pose(s, T, bassin, incline, pieds, bras):
        """bassin: how the hips move; incline: lean of the back; pieds: side -> (ankle, pitch of the foot, yaw, bend of the toes)."""
        b = s.b; I = np.broadcast_to(np.eye(3), (T, 3, 3)); G, P = {}, {}; h = b["hips"][0]; G["hips"] = rot(GAUCHE, incline * .25) @ I; P["hips"] = h + bassin; f = lambda c, p, R: (P[p] + ap(G[p], b[c][0] - b[p][0]), G[p] @ R)
        for c, p, k in (("spine", "hips", .35), ("chest", "spine", .40), ("head", "chest", -.9)):
            P[c], G[c] = f(c, p, rot(GAUCHE, incline * k))
        for n in "LR":
            m = 1 if n == "L" else -1; C, pit, yaw, toe = pieds[n]; S = P["hips"] + ap(G["hips"], b["thigh" + n][0] - h); l1, l2, F1, F2 = s.par[n]; w = C - S; L = np.clip(np.linalg.norm(w, axis=1), .1, (l1 + l2) * .998); u = unit(w); c = np.clip((l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L), -1, 1); q = np.broadcast_to(A(.10 * m, -1, 0), w.shape); k = unit(q - u * (q * u).sum(1, keepdims=True)); K = S + u * (l1 * c)[:, None] + k * (l1 * np.sqrt(1 - c * c))[:, None]; E = S + u * L[:, None]
            a, e = unit(K - S), unit(E - K); ax = unit(np.cross(a, e)); ref = unit(np.cross(F1[:, 0], F2[:, 0])); ax = np.where((ax @ ref)[:, None] < 0, -ax, ax); G["thigh" + n] = repere(a, ax) @ F1.T; P["thigh" + n] = S; G["shin" + n] = repere(e, ax) @ F2.T; P["shin" + n] = K; G["foot" + n] = rot(HAUT, yaw) @ rot(GAUCHE, pit); P["foot" + n] = E; t = "toe" + n; P[t], G[t] = f(t, "foot" + n, rot(GAUCHE, toe))
            P["arm" + n], G["arm" + n] = f("arm" + n, "chest", rot(GAUCHE, bras[n][0])); P["fore" + n], G["fore" + n] = f("fore" + n, "arm" + n, rot(GAUCHE, bras[n][1]))
        return G, P


def jambes(bones):
    J = Jambes(bones); out = {}; an = {n: bones["foot" + n][0] for n in "LR"}; sg = dict(L=1, R=-1)
    def cycle(name, T, pas, leve, bas, lean, appui, large, demi, talon):
        """pas: length of a step (m); appui: part of the cycle a foot stays down; bas: how low the hips go; leve: height of the foot."""
        t = np.arange(int(round(T * IPS)) + 1) / IPS; u = t / T; bass = np.stack([.012 * np.cos(2 * np.pi * u), 0 * u, -bas - .016 * np.abs(np.sin(2 * np.pi * u)) + .008], 1); pieds, bras = {}, {}
        for n in "LR":
            v = (u + (0 if n == "L" else .5)) % 1.0; reach = pas * 2 * appui; st = v < appui; s = np.where(st, v / appui, (v - appui) / (1 - appui)); y = np.where(st, -reach / 2 + reach * s, reach / 2 - reach * ss(s, 0, 1)); y = y - reach * .06
            z = np.where(st, 0, leve * np.sin(np.pi * s) ** 1.2 * (1 - .35 * s)); lift = ss(v / appui, .62, 1.0) * st; pit = np.where(st, -talon * (1 - ss(v / appui, 0, .18)) + 38 * lift * demi, 38 * demi * (1 - ss(s, 0, .55)) - talon * ss(s, .55, 1)); toe = np.where(st, -34 * lift * demi, -34 * demi * (1 - ss(s, 0, .3)))
            up = np.where(st, .062 * lift * demi, .062 * demi * (1 - ss(s, 0, .6))) + .014 * np.clip(-pit / max(talon, 1), 0, 1) * (talon > 1); C = an[n] + np.stack([-sg[n] * large + 0 * u, y - (0 if st is None else 0), z + up], 1); pieds[n] = (C, pit, sg[n] * -6.0 + 0 * u, toe); k = np.cos(2 * np.pi * (u + (0 if n == "L" else .5))); bras[n] = (22 * k * pas - 6, -20 - 12 * (k > 0) * k + 0 * u) if n == "L" else (-20 + 0 * u, -78 + 0 * u)
        out[name] = J.pose(len(t), bass, lean + 0 * u, pieds, bras) + (True, T)
    still = lambda name, T, bas, lean, av, demi: out.__setitem__(name, (lambda t: J.pose(len(t), np.stack([.004 * np.sin(2 * np.pi * t / T), 0 * t, -bas + .002 * np.sin(4 * np.pi * t / T)], 1), lean + .8 * np.sin(2 * np.pi * t / T), {n: (an[n] + A(-sg[n] * .018, av * sg[n], .075 * demi * (n == "R")) + 0 * t[:, None], 40.0 * demi * (n == "R") + 0 * t, -sg[n] * 4.0 + 0 * t, -36.0 * demi * (n == "R") + 0 * t) for n in "LR"}, dict(L=(-6 + 0 * t, -20 + 0 * t), R=(-20 + 0 * t, -78 + 0 * t))))(np.arange(int(T * IPS) + 1) / IPS) + (True, T))
    still("debout", 5.0, .012, 2.0, -.03, 0.0); still("accroupie", 5.0, .400, 14.0, -.13, 1.0); cycle("marche", 1.0, .72, .085, .030, 5.0, .60, .045, 1.0, 16.0); cycle("course", .7, 1.02, .20, .075, 14.0, .40, .060, 1.0, 6.0); cycle("accroupie_marche", 1.2, .40, .060, .385, 14.0, .62, .010, .55, 4.0); return out


def write(C, arms):
    d = os.path.join(OUT, "anim"); os.makedirs(d, exist_ok=True); info = dict(gestes={}); a, B = bras(arms); b = jambes(C.bas)
    for prefix, bones, moves in (("bras_", arms, a), ("corps_", C.bas, b)):
        for n, (G, P, loop, T) in moves.items():
            s = Sortie(); s.joints(bones); s.animation(prefix + n, bones, G, P); s.write(os.path.join(d, prefix + n + ".glb")); info["gestes"][prefix + n] = dict(boucle=loop, duree=round(float(T), 3))
    t = B.torche; k = repere(t["axe"], unit(B.k - t["axe"] * (B.k @ t["axe"]))); info["torche"] = dict(os="handR", au=((t["au"] - B.wr) @ MIR).tolist(), axe=(t["axe"] @ MIR).tolist(), haut=(k[:, 1] @ MIR).tolist())
    json.dump(info, open(os.path.join(OUT, "joueuse.json"), "w", encoding="utf8"), indent=1); print("gestes :", ", ".join(info["gestes"])); return a, b, B
