"""Her dress in movement: a light copy of the gandoura and the fouta is simulated on every clip, then a small set of extra bones is fitted to what the cloth did.

python pipeline/drape.py modele                     light cloth, its links and its limits      -> build/drape/modele.npz
python pipeline/drape.py simuler marche,course      one file per clip                          -> build/drape/<clip>.npz
python pipeline/drape.py os                         extra bones, weights, turns on every clip  -> build/drape/os.npz
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acteur import *
from numba import njit, prange
from etoffe import Solveur, aretes, plis

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "build/drape"); SUB = 16
CORPS = [("hips", (-.075, .030, .985), (.075, .030, .985), .108, .108), ("hips", (0, .040, 1.00), (0, .062, 1.16), .108, .098), ("spine", (0, .062, 1.16), (0, .085, 1.36), .098, .112), ("chest", (-.05, .070, 1.40), (.05, .070, 1.40), .110, .110), ("chest", (-.07, .035, 1.52), (.07, .035, 1.52), .085, .085)]
for _c, _n in ((1, "L"), (-1, "R")):
    _q = SQ.tete; CORPS += [("thigh" + _n, _q["thigh" + _n], _q["shin" + _n], .074, .052), ("shin" + _n, _q["shin" + _n], _q["foot" + _n], .052, .036), ("foot" + _n, _q["foot" + _n] - A(0, 0, .035), (_c * .122, -.125, .030), .038, .030), ("arm" + _n, _q["arm" + _n], _q["fore" + _n], .050, .036), ("fore" + _n, _q["fore" + _n], _q["hand" + _n], .036, .024), ("clav" + _n, (_c * .06, .01, 1.60), _q["arm" + _n], .045, .050)]


def modele():
    """Light cloth taken from the draped dress: its rest shape is the drape itself, so that standing still she looks exactly as before."""
    import bpy, teryel_v2, robe_v2; from scipy.spatial import cKDTree
    os.makedirs(D, exist_ok=True); d = np.load(robe_v2.CACHE); lots = []
    for nom, n, m in (("robe", 4600, True), ("fouta", 1300, False)):
        x, p, T = d[nom + "_x"].astype(float), d[nom + "_p"], d[nom + "_t"]; bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new("m"); me.from_pydata(x.tolist(), [], T.tolist()); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; k = o.modifiers.new("d", "DECIMATE"); k.ratio = 2 * n / len(T); bpy.ops.object.modifier_apply(modifier="d"); me = o.data; me.calc_loop_triangles(); v = np.array([q.co for q in me.vertices]); t = np.array([q.vertices for q in me.loop_triangles])
        bs, W = teryel_v2.poids_etoffe(d[nom + "_x"], p, T, m); i = cKDTree(x).query(v)[1]; lots.append((v, t, W[i], p[i], bs))
    n0 = len(lots[0][0]); X = np.vstack([l[0] for l in lots]); T = np.vstack([lots[0][1], lots[1][1] + n0]); W = np.vstack([l[2] for l in lots]); p = np.vstack([l[3] for l in lots]); bs = lots[0][4]; couche = np.r_[np.zeros(n0, int), np.ones(len(X) - n0, int)]; z = X[:, 2]; E = aretes(T); B, _ = plis(T); L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); LB = np.linalg.norm(X[B[:, 0]] - X[B[:, 1]], axis=1)
    f = np.nonzero((couche == 1) & (z < 1.06))[0]; r = np.nonzero(couche == 0)[0]; dd, j = cKDTree(X[r]).query(X[f]); C = np.stack([f, r[j]], 1); k = dd < .05; C, LC = C[k], dd[k]                     # the fouta lies on the skirt
    man = (couche == 0) & (np.abs(p[:, 0]) > .27) & (p[:, 1] > 1.18)
    # how far each point may go from where plain skinning puts it: nothing at the belt and on the shoulders, freely below and in the sleeves
    lim = np.interp(z, [.98, 1.045, 1.075, 1.105, 1.18, 1.32, 1.46, 1.52], [9, .02, .0, .012, .045, .05, .022, .004]); lim = np.where(z < 1.05, np.interp(z, [.80, .98, 1.05, 1.07], [9, .10, .012, 0]), lim); s_ = np.abs(p[:, 0]); cote_ = ss(np.abs(X[:, 0]), .10, .19) * ss(z, 1.10, 1.17) * (1 - ss(z, 1.40, 1.50)); lim = lim + .22 * cote_; haut = ss(z, 1.44, 1.53); lim = np.where(man, np.interp(s_, [.27, .36, .46, .54], [.22, .28, .8, 9]) * (1 - haut) + np.interp(s_, [.24, .34, .46, .54], [.012, .06, .8, 9]) * haut, lim); lim = np.where(lim > 5, np.where(man, .34, np.interp(z, [.0, .5, .9], [.95, .60, .30])), lim)
    np.savez_compressed(os.path.join(D, "modele.npz"), X=X, T=T, W=W, p=p, couche=couche, E=np.vstack([E, B, C]), L=np.r_[L, LB, LC], c=np.r_[np.full(len(L), 3e-7), np.full(len(LB), 2.5e-3), np.full(len(LC), 2e-3)], lim=lim, manche=man, bs=np.array(bs))
    # colliders thinned until the still cloth is outside them
    print("modele", len(X), "points", len(T), "triangles ; longueur moyenne %.1f mm" % (L.mean() * 1e3))


@njit(parallel=True, cache=True, fastmath=True)
def _limite(x, y, lim, w):
    for i in prange(len(x)):
        if lim[i] > 5:
            continue
        a, b, c = x[i, 0] - y[i, 0], x[i, 1] - y[i, 1], x[i, 2] - y[i, 2]; l = np.sqrt(a * a + b * b + c * c) + 1e-9
        if l > lim[i]:
            k = lim[i] / l; x[i, 0] = y[i, 0] + a * k; x[i, 1] = y[i, 1] + b * k; x[i, 2] = y[i, 2] + c * k


@njit(parallel=True, cache=True, fastmath=True)
def _normales(x, T, st, tr, N):
    """Normals of the points of the upper cloth (st, tr: triangles round each point)."""
    for i in prange(len(st) - 1):
        a = b = c = 0.0
        for k in range(st[i], st[i + 1]):
            p, q, r = T[tr[k], 0], T[tr[k], 1], T[tr[k], 2]; ux, uy, uz = x[q, 0] - x[p, 0], x[q, 1] - x[p, 1], x[q, 2] - x[p, 2]; vx, vy, vz = x[r, 0] - x[p, 0], x[r, 1] - x[p, 1], x[r, 2] - x[p, 2]; a += uy * vz - uz * vy; b += uz * vx - ux * vz; c += ux * vy - uy * vx
        l = np.sqrt(a * a + b * b + c * c) + 1e-12; N[i, 0] = a / l; N[i, 1] = b / l; N[i, 2] = c / l


@njit(cache=True, fastmath=True)
def _dessus(x, w, R, V, N, ep):
    """The skirt points R stay under the fouta: V its nearest points there, N their normals (outwards)."""
    for i in range(len(R)):
        r = R[i]
        for k in range(V.shape[1]):
            f = V[i, k]; dx, dy, dz = x[r, 0] - x[f, 0], x[r, 1] - x[f, 1], x[r, 2] - x[f, 2]; n = N[f]; d = dx * n[0] + dy * n[1] + dz * n[2]
            if d > -ep and dx * dx + dy * dy + dz * dz - d * d < .0025 and d < .09:
                q = min(d + ep, .012); s = w[r] + w[f]
                if s == 0:
                    continue
                a, b = q * .45 * w[r], q * .55 * w[f]
                for t in range(3):
                    x[r, t] -= n[t] * a; x[f, t] += n[t] * b


@njit(parallel=True, cache=True, fastmath=True)
def _corps_mobile(x, p, w, qui, A, B, rA, rB, vA, vB, ep, mu):
    """Moving round cones that a point can never cross: the side where it was at the start of the substep is remembered. qui: colliders each point cares about."""
    for i in prange(len(x)):
        if w[i] == 0:
            continue
        for c in range(qui.shape[1]):
            k = qui[i, c]
            if k < 0:
                break
            dx, dy, dz = B[k, 0] - A[k, 0], B[k, 1] - A[k, 1], B[k, 2] - A[k, 2]; dd = dx * dx + dy * dy + dz * dz + 1e-12; ex, ey, ez = x[i, 0] - A[k, 0], x[i, 1] - A[k, 1], x[i, 2] - A[k, 2]; t = min(1.0, max(0.0, (ex * dx + ey * dy + ez * dz) / dd)); nx, ny, nz = ex - t * dx, ey - t * dy, ez - t * dz; l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; r = rA[k] + (rB[k] - rA[k]) * t + ep
            if l > r * 2.5:
                continue
            # where the point was, seen from the limb at the start of the substep
            ax, ay, az = A[k, 0] - vA[k, 0], A[k, 1] - vA[k, 1], A[k, 2] - vA[k, 2]; hx, hy, hz = B[k, 0] - vB[k, 0] - ax, B[k, 1] - vB[k, 1] - ay, B[k, 2] - vB[k, 2] - az; hh = hx * hx + hy * hy + hz * hz + 1e-12; fx, fy, fz = p[i, 0] - ax, p[i, 1] - ay, p[i, 2] - az; u = min(1.0, max(0.0, (fx * hx + fy * hy + fz * hz) / hh)); mx, my, mz = fx - u * hx, fy - u * hy, fz - u * hz; q = np.sqrt(mx * mx + my * my + mz * mz) + 1e-9
            cs = (nx * mx + ny * my + nz * mz) / (l * q)
            if l >= r and cs > -.2:
                continue
            if cs < .3 and q > .3 * r and 0 < t < 1:                              # it went through: back to its side
                nx, ny, nz, l = mx / q, my / q, mz / q, 0.0
                cx, cy, cz = A[k, 0] + t * dx, A[k, 1] + t * dy, A[k, 2] + t * dz; x[i, 0] = cx + nx * r; x[i, 1] = cy + ny * r; x[i, 2] = cz + nz * r; pousse = r
            else:
                nx /= l; ny /= l; nz /= l; pousse = r - l; x[i, 0] += nx * pousse; x[i, 1] += ny * pousse; x[i, 2] += nz * pousse
            gx = x[i, 0] - p[i, 0] - (vA[k, 0] + (vB[k, 0] - vA[k, 0]) * t); gy = x[i, 1] - p[i, 1] - (vA[k, 1] + (vB[k, 1] - vA[k, 1]) * t); gz = x[i, 2] - p[i, 2] - (vA[k, 2] + (vB[k, 2] - vA[k, 2]) * t); n = gx * nx + gy * ny + gz * nz; gx -= n * nx; gy -= n * ny; gz -= n * nz; s = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-12; f = 1.0 if s < mu * pousse else mu * pousse / s; x[i, 0] -= gx * f; x[i, 1] -= gy * f; x[i, 2] -= gz * f


def ranger(m):
    """Which colliders matter to each point: a sleeve minds its own arm, the trunk and the thighs, the skirt the legs and the trunk."""
    noms = [c[0] for c in CORPS]; out = []
    for x, man in zip(m["X"], m["manche"]):
        c = "L" if x[0] > 0 else "R"; k = [i for i, b in enumerate(noms) if (b in ("hips", "spine", "chest") or b[:-1] in ("thigh",) or b in ("arm" + c, "fore" + c, "clav" + c))] if man else [i for i, b in enumerate(noms) if (b in ("hips", "spine", "chest") or b[:-1] in (("thigh", "shin", "foot") if x[2] < 1.05 else ("clav", "arm")))]; out.append(k)
    q = max(map(len, out)); return np.array([k + [-1] * (q - len(k)) for k in out], np.int64)


def dessus(m):
    """Who lies under what: skirt points and their three nearest fouta points; triangles round every point."""
    from scipy.spatial import cKDTree
    X, T, c = m["X"], m["T"], m["couche"]; f = np.nonzero(c == 1)[0]; r = np.nonzero((c == 0) & (X[:, 2] < 1.08))[0]; d, j = cKDTree(X[f]).query(X[r], 3); k = d[:, 0] < .045; o = np.argsort(T.ravel(), kind="stable"); st = np.r_[0, np.cumsum(np.bincount(T.ravel(), minlength=len(X)))]; tr_ = o // 3
    N = np.zeros_like(X); _normales(X, T, st, tr_, N); s_ = np.sign((N[f] * (X[f] - A(0, .03, 0)) * [1, 1, 0]).sum(1).mean()); return r[k], f[j[k]], st, tr_, s_


def cones(G, P, i, X=None):
    a = np.stack([P[b][i] + G[b][i] @ (np.asarray(u, float) - SQ.tete[b]) for b, u, v, r, s in CORPS]); b_ = np.stack([P[b][i] + G[b][i] @ (np.asarray(v, float) - SQ.tete[b]) for b, u, v, r, s in CORPS]); return a, b_


_RA = None


def rayons(X):
    """Radii of the colliders, thinned where the resting cloth is already closer than that."""
    global _RA
    if _RA is None:
        ra, rb = [], []
        for b, u, v, r, s in CORPS:
            u, v = np.asarray(u, float), np.asarray(v, float); d = v - u; t = np.clip(((X - u) @ d) / (d @ d), 0, 1); e = np.linalg.norm(X - u - t[:, None] * d, axis=1) - (r + (s - r) * t); q = np.quantile(np.sort(e)[:40], .25); k = min(0.0, q - .004); ra.append(max(.012, r + k)); rb.append(max(.012, s + k))
        _RA = np.array(ra), np.array(rb)
    return _RA


def peser(m, G, P, i):
    """Plain skinning of the light cloth at frame i."""
    X = m["X"]; y = np.zeros_like(X)
    for j, b in enumerate(m["bs"]):
        w = m["W"][:, j]; k = w > 1e-4; y[k] += w[k, None] * ((X[k] - SQ.tete[str(b)]) @ G[str(b)][i].T + P[str(b)][i])
    return y


class Vue:
    """Turns and places of a solved clip with a run-up in front and, for a loop, two cycles more."""
    def __init__(s, a, elan=1.2, pose=1.0):
        n = a.n; noms = SQ.noms; G = {b: a.G[b] for b in noms}; P = {b: a.P[b] for b in noms}
        if a.boucle:
            N = n - 1; pas = a.racine[-1] - a.racine[0]; c = 3 if N < 90 else 2; idx = np.concatenate([np.arange(N)] * c + [np.array([0])]); dec = np.concatenate([np.full(N, k) for k in range(c)] + [[c]])[:, None] * pas; s.debut = (c - 1) * N; G = {b: G[b][idx] for b in noms}; P = {b: P[b][idx] + dec for b in noms}
        else:
            s.debut = 0
        k = int(elan * IPS); h = int(pose * IPS); R0 = {b: np.eye(3) for b in noms}; u = ss(np.arange(k) / k, 0, 1); L = {}                                   # from the rest pose to the first one, then a moment for the cloth to settle
        for b in noms:
            q = SQ.parent[b]; Rl = G[b][0] if q is None else G[q][0].T @ G[b][0]; L[b] = melange(np.broadcast_to(np.eye(3), (k, 3, 3)), np.broadcast_to(Rl, (k, 3, 3)), u)
        dep = P["hips"][0] - (P["root"][0] + G["root"][0] @ (SQ.tete["hips"] - SQ.tete["root"])); Ge, Pe = {}, {}
        for b in noms:
            q = SQ.parent[b]
            if q is None:
                Ge[b] = L[b]; Pe[b] = P[b][0] * 1.0 + np.zeros((k, 3))
            else:
                Ge[b] = Ge[q] @ L[b]; Pe[b] = Pe[q] + ap(Ge[q], SQ.tete[b] - SQ.tete[q]) + ((dep * u[:, None]) if b == "hips" else 0)
        s.G = {b: np.concatenate([Ge[b], np.repeat(G[b][:1], h, 0), G[b]]) for b in noms}; s.P = {b: np.concatenate([Pe[b], np.repeat(P[b][:1], h, 0), P[b]]) for b in noms}; 
        d0 = (a.racine[-1] - a.racine[0]) / (n - 1) if a.boucle else a.racine[1] - a.racine[0]; d0 = d0 * (np.linalg.norm(d0) * IPS > .3); s.v0 = d0 * IPS; av = np.maximum(k + h - np.arange(len(s.G["hips"])), 0)[:, None] * d0      # already launched when the clip starts at speed
        s.P = {b: s.P[b] - av for b in noms}; s.debut += k + h; s.n = len(s.G["hips"]); s.fin = s.n; bouts = [np.linalg.norm(np.diff(s.P[b], axis=0), axis=1).max() * IPS for b in ("handL", "handR", "footL", "footR", "head")]; s.sub = int(np.clip(np.ceil(max(bouts) / IPS / .013 / 4) * 4, 16, 48))


def simuler(a, m=None, bavard=False):
    """Positions of the light cloth on every frame of clip a, ground axes."""
    m = m or dict(np.load(os.path.join(D, "modele.npz"))); V = Vue(a); X = m["X"]; lim = m["lim"].astype(float).copy(); S = Solveur(X, m["E"], m["L"], m["c"], m["couche"], X, np.where(lim < 1e-3, 0.0, 1.0)); rA, rB = rayons(X); out = np.empty((a.n, len(X), 3), F_); t0 = time.time(); y0 = peser(m, V.G, V.P, 0); A0, B0 = cones(V.G, V.P, 0); qui = ranger(m); S.x[:] = y0; S.p[:] = y0; S.v[:] = V.v0; SUB = V.sub; dt = 1 / IPS / SUB; vide = getattr(a, "vide", None)
    if getattr(a, "jupe_serree", False):
        lim = np.where(X[:, 2] < 1.05, np.minimum(lim, .05), lim)
    Rd, Vd, st, tr_, sg = dessus(m); T = m["T"].astype(np.int64); Nf = np.zeros_like(X); rng = np.random.default_rng(3); vt = np.zeros(3); r = 0
    for i in range(V.n):
        y1 = peser(m, V.G, V.P, i); A1, B1 = cones(V.G, V.P, i); vt = vt * .93 + rng.normal(0, .10, 3) * [1, 1, .2]; L_ = lim; k = 1.0
        if vide is not None and i >= V.debut:                                    # nobody left inside: nothing holds the cloth any more
            k = 1 - float(ss((i - V.debut) / IPS, vide, vide + .12)); L_ = lim + (1 - k) * 9
            if k < 1:
                S.w[:] = 1.0
        vr = .80 * (V.P["hips"][min(i + 1, V.n - 1)] - V.P["hips"][max(i - 2, 0)]) / max(min(i + 1, V.n - 1) - max(i - 2, 0), 1) * IPS * [1, 1, 0]; fr = (.9950 if k == 1 else .985) ** (16 / SUB)                   # the air is half carried along by her
        def borne(S):
            if S.k % 2 == 0:
                _normales(S.x, T, st, tr_, Nf); _dessus(S.x, S.w, Rd, Vd, Nf * sg, .006)
            _limite(S.x, borne.y, L_, S.w)
            if borne.c is not None:
                _corps_mobile(S.x, S.p, S.w, qui, *borne.c, .006, .30)
            fixe = S.w == 0; S.x[fixe] = borne.y[fixe]; b = S.x[:, 2] < .007; S.x[b, 2] = .007; S.x[b, :2] = S.p[b, :2] + (S.x[b, :2] - S.p[b, :2]) * .25
        for j in range(SUB):
            u0, u1 = j / SUB, (j + 1) / SUB; Aa, Ab = A0 + (A1 - A0) * u0, A0 + (A1 - A0) * u1; Ba, Bb = B0 + (B1 - B0) * u0, B0 + (B1 - B0) * u1; borne.y = y0 + (y1 - y0) * u1
            S.v = vr * (1 - fr) + S.v * fr; borne.c = (Ab, Bb, rA * k + 1e-4, rB * k + 1e-4, Ab - Aa, Bb - Ba) if k > .02 else None; S.pas(dt, None, .006, .30, None, frein=1.0, vmax=16.0, vent=vt, extra=borne, soi=.020 if k < 1 else 0.0, mu_soi=.5); borne(S)
        y0, A0, B0 = y1, A1, B1
        if i >= V.debut and r < a.n:
            out[r] = S.x; r += 1
    if a.boucle:                                                                 # the last instants lean towards the first ones
        n = a.n; pas = a.racine[-1] - a.racine[0]; out = out - (V.P["root"][V.debut] - a.P["root"][0]).astype(F_); q = min(n // 2, 12); e = ss(np.arange(n), n - 1 - q, n - 1)[:, None, None]; d = (out[0] + pas) - out[-1]; out = (out + e * d).astype(F_); ecart = np.linalg.norm(d, axis=1).mean()
    else:
        ecart = 0
    et = np.linalg.norm(out[:, m["E"][:2000, 0]] - out[:, m["E"][:2000, 1]], axis=2) / m["L"][:2000]
    print("%-18s %4d images  %.0f s  raccord %.1f mm  etirement %.3f / max %.2f" % (a.nom, a.n, time.time() - t0, ecart * 1e3, et.mean(), np.quantile(et, .999)), flush=True); return out


# ---------------------------------------------------------------- extra bones that carry the cloth (smooth skinning decomposition with rigid bones)
NJ, NM = 52, 14                                                                  # bones in the skirt, in each sleeve
FIXES = ["hips", "spine", "chest", "clavL", "clavR", "armL", "armR"]              # bones of the body the cloth may also follow


def kabsch(H):
    """Best rotations for a stack of 3x3 correlation matrices (rest x now)."""
    U, _, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(np.einsum("...ji,...kj->...ik", Vt, U))); Vt = Vt.copy(); Vt[..., 2, :] *= d[..., None]; return np.einsum("...ji,...kj->...ik", Vt, U)


def choisir(m):
    """Seeds of the extra bones, spread by farthest points over what moves freely."""
    X, z = m["X"], m["X"][:, 2]; g = [np.nonzero((z < 1.0) & ~m["manche"])[0]] + [np.nonzero(m["manche"] & (np.abs(m["p"][:, 0]) > .34) & (np.sign(X[:, 0]) == c))[0] for c in (1, -1)]; out, groupe = [], []
    for q, n, e in zip(g, (NJ, NM, NM), (A(1, 1, .62), A(1.6, 1, .8), A(1.6, 1, .8))):
        Y = X[q] * e; k = [int(np.argmin(Y[:, 2]))]; d = np.linalg.norm(Y - Y[k[0]], axis=1)
        for _ in range(n - 1):
            k.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(Y - Y[k[-1]], axis=1))
        lab = np.linalg.norm(Y[:, None] - Y[k][None], axis=2).argmin(1); out += [q[lab == j] for j in range(n)]; groupe += [len(groupe) and 0] * 0 + [n]
    return out


def transfos_corps(a, idx=None):
    idx = slice(None) if idx is None else idx; return np.stack([a.G[b][idx] for b in FIXES], 1), np.stack([a.P[b][idx] - ap(a.G[b][idx], SQ.tete[b]) for b in FIXES], 1)


def ajuster(X0, Y, W, R, t, nf, tours=1):
    """One sweep of the bones: each takes the rigid motion that best explains what the others leave. Y (f, n, 3); R (f, b, 3, 3); t (f, b, 3). The first nf bones are the body's and never change."""
    pred = np.zeros_like(Y); lots = [np.nonzero(W[:, b] > 1e-3)[0] for b in range(W.shape[1])]
    for b, k in enumerate(lots):
        pred[:, k] += (W[k, b][None, :, None] * (np.einsum("fij,nj->fni", R[:, b], X0[k]) + t[:, b, None])).astype(Y.dtype)
    for _ in range(tours):
        for b in range(nf, W.shape[1]):
            k = lots[b]
            if len(k) < 4:
                continue
            w = W[k, b]; p = X0[k]; mine = w[None, :, None] * (np.einsum("fij,nj->fni", R[:, b], p) + t[:, b, None]); q = Y[:, k] - (pred[:, k] - mine); s = (w * w).sum(); pm = (w[:, None] ** 2 * p).sum(0) / s; qm = np.einsum("n,fni->fi", w, q) / s; H = np.einsum("n,ni,fnj->fij", w, p - pm, q - w[None, :, None] * qm[:, None]); Rn = kabsch(H); tn = qm - np.einsum("fij,j->fi", Rn, pm)
            pred[:, k] += (w[None, :, None] * (np.einsum("fij,nj->fni", Rn, p) + tn[:, None]) - mine).astype(Y.dtype); R[:, b], t[:, b] = Rn, tn
    return R, t, pred


@njit(parallel=True, cache=True)
def _poids(M, v, c, K):
    """Positive weights that sum to one, at most K of them, by coordinate descent on the normal equations. M (n, q, q), v (n, q), c constant."""
    n, q = v.shape; W = np.zeros((n, q))
    for i in prange(n):
        w = np.full(q, 1.0 / q); actif = np.ones(q, np.bool_); lam = 40.0 * M[i, 0, 0] / 1.0
        for passe in range(2):
            for _ in range(60):
                for j in range(q):
                    if not actif[j]:
                        continue
                    g = v[i, j] + lam; s = 0.0; so = 0.0
                    for l in range(q):
                        if l != j and actif[l]:
                            s += M[i, j, l] * w[l]; so += w[l]
                    w[j] = max(0.0, (g - s - lam * so) / (M[i, j, j] + lam + 1e-12))
            if passe == 0:
                o = np.argsort(-w); actif[:] = False
                for l in range(K):
                    actif[o[l]] = w[o[l]] > .02
                for l in range(q):
                    if not actif[l]:
                        w[l] = 0
                s = w.sum(); w /= max(s, 1e-9)
        W[i] = w / max(w.sum(), 1e-9)
    return W


def decomposer(noms, bavard=True):
    """Extra bones for all the clips: weights learnt on samples, turns on every frame."""
    import mouvements; from scipy.spatial import cKDTree
    m = dict(np.load(os.path.join(D, "modele.npz"))); X0 = m["X"]; n = len(X0); t0 = time.time(); clips = {k: mouvements.jouer(k) for k in noms}; Ys, Rs, ts = [], [], []
    for k, a in clips.items():
        i = np.unique(np.linspace(0, a.n - 1, max(4, int(a.n / 26))).round().astype(int)); y = np.load(os.path.join(D, k + ".npz"), mmap_mode="r")["x"][i].astype(F_); r, t = transfos_corps(a, i); Ys.append(y); Rs.append(r); ts.append(t)
    Y, R0, T0 = np.concatenate(Ys).astype(np.float64), np.concatenate(Rs), np.concatenate(ts); f = len(Y); lots = choisir(m); nf, B = len(FIXES), len(FIXES) + len(lots); R, t = np.zeros((f, B, 3, 3)), np.zeros((f, B, 3)); R[:, :nf], t[:, :nf] = R0, T0; C = np.stack([X0[k].mean(0) for k in lots]); print(f, "poses,", B - nf, "os ajoutes")
    for b, k in enumerate(lots):
        p = X0[k]; q = Y[:, k]; Rn = kabsch(np.einsum("ni,fnj->fij", p - p.mean(0), q - q.mean(1, keepdims=True))); R[:, nf + b] = Rn; t[:, nf + b] = q.mean(1) - np.einsum("fij,j->fi", Rn, p.mean(0))
    man = m["manche"]; cote = np.sign(X0[:, 0]); gr = np.r_[np.zeros(NJ), np.ones(NM), -np.ones(NM)]; d = np.linalg.norm((X0[:, None] - C[None]) * A(1, 1, .8), axis=2); mine = np.where(man, cote, 0); d += 9.0 * ((gr[None] != mine[:, None]) & ~((gr[None] != 0) & (gr[None] == cote[:, None]) & (np.abs(X0[:, :1]) > .13)))
    q = 7; pro = np.argsort(d, 1)[:, :q]; fx = np.array([[0, 1, 2, 3, 5] if c > 0 else [0, 1, 2, 4, 6] for c in cote]); cand = np.concatenate([fx, pro + nf], 1); W = np.zeros((n, B))
    for tour in range(4):
        for lo in range(0, n, 900):
            c = cand[lo:lo + 900]; Pp = np.einsum("fbij,nj->fnbi", R, X0[lo:lo + 900], optimize=True) + t[:, None]; Pp = np.take_along_axis(Pp, c[None, :, :, None], 2); Yc = Y[:, lo:lo + 900]; o = Yc.mean(0, keepdims=True) * 0; M = np.einsum("fnai,fnbi->nab", Pp, Pp, optimize=True); v = np.einsum("fnai,fni->na", Pp, Yc, optimize=True)
            # told from the point itself, so that the weights measure errors and not places
            Dp = Pp - Yc[:, :, None]; M = np.einsum("fnai,fnbi->nab", Dp, Dp, optimize=True) + np.eye(c.shape[1]) * 2e-5 * f; loin = np.take_along_axis(np.concatenate([np.full((len(c), nf), .06), d[lo:lo + 900]], 1), c, 1); M += np.eye(c.shape[1]) * (np.minimum(loin, 1.0) ** 2 * 4e-3 * f)[:, None, :]; w = _poids(M, np.zeros((len(c), c.shape[1])), 0.0, 4); W[lo:lo + 900] = 0; np.put_along_axis(W[lo:lo + 900], c, w, 1)
        R, t, pred = ajuster(X0, Y, W, R, t, nf, 2); e = np.linalg.norm(pred - Y, axis=2); print("  tour %d : ecart moyen %.1f mm, 95 %% sous %.1f mm, 99 %% sous %.1f mm (%.0f s)" % (tour, e.mean() * 1e3, np.quantile(e, .95) * 1e3, np.quantile(e, .99) * 1e3, time.time() - t0), flush=True)
    k = W.sum(0) > .5; k[:nf] = True; centre = np.stack([(W[:, b:b + 1] ** 2 * X0).sum(0) / max((W[:, b] ** 2).sum(), 1e-9) for b in range(B)]); np.savez_compressed(os.path.join(D, "os.npz"), W=W, centre=centre[nf:], groupe=gr, garde=k[nf:]); return W


def appliquer(nom, a=None, m=None, o=None):
    """Turns and shifts of the extra bones on every frame of one clip, and what the cloth becomes."""
    import mouvements
    m = m or dict(np.load(os.path.join(D, "modele.npz"))); o = o or dict(np.load(os.path.join(D, "os.npz"))); a = a or mouvements.jouer(nom); W, X0 = o["W"], m["X"]; Y = np.load(os.path.join(D, nom + ".npz"))["x"].astype(np.float64); nf = len(FIXES); B = W.shape[1]; R, t = np.zeros((a.n, B, 3, 3)), np.zeros((a.n, B, 3)); R[:, :nf], t[:, :nf] = transfos_corps(a)
    for b in range(nf, B):
        w = W[:, b]; k = w > .05; w = w[k] / max(w[k].sum(), 1e-9); p = X0[k]; q = Y[:, k]; pm = w @ p; qm = np.einsum("n,fni->fi", w, q); R[:, b] = kabsch(np.einsum("n,ni,fnj->fij", w, p - pm, q - qm[:, None])); t[:, b] = qm - np.einsum("fij,j->fi", R[:, b], pm)
    R, t, pred = ajuster(X0, Y, W, R, t, nf, 5); e = np.linalg.norm(pred - Y, axis=2); print("%-18s ecart moyen %.1f mm, 99 %% sous %.1f mm" % (nom, e.mean() * 1e3, np.quantile(e, .99) * 1e3), flush=True); return a, R[:, nf:], t[:, nf:], pred


F_ = np.float32

if __name__ == "__main__":
    import mouvements
    if "modele" in sys.argv:
        modele()
    if "simuler" in sys.argv:
        L = sys.argv[sys.argv.index("simuler") + 1]; L = list(mouvements.CLIPS) if L == "tout" else L.split(",")
        for nom in L:
            a = mouvements.jouer(nom); np.savez(os.path.join(D, nom + ".npz"), x=simuler(a))
    if "planche" in sys.argv:
        i = sys.argv.index("planche"); m = dict(np.load(os.path.join(D, "modele.npz")))
        for nom in sys.argv[i + 2].split(","):
            a = mouvements.jouer(nom); planche(a, sys.argv[i + 1] % nom, [float(k) for k in sys.argv[i + 3].split(",")] if len(sys.argv) > i + 3 else None, taille=(230, 320), tissu=(np.load(os.path.join(D, nom + ".npz"))["x"], m["T"], m["couche"][m["T"][:, 0]]))
    if "os" in sys.argv:
        decomposer([k for k in mouvements.CLIPS if os.path.exists(os.path.join(D, k + ".npz"))])
    if "tours" in sys.argv:                                                      # turns on every clip
        L = sys.argv[sys.argv.index("tours") + 1]; m, o = (dict(np.load(os.path.join(D, k + ".npz"))) for k in ("modele", "os"))
        for nom in (list(mouvements.CLIPS) if L == "tout" else L.split(",")):
            a, R, t, pred = appliquer(nom, None, m, o); np.savez(os.path.join(D, "tours_" + nom + ".npz"), R=R.astype(F_), t=t.astype(F_), x=pred.astype(F_))
