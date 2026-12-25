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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "build/v4/drape" if QUATRE else "build/drape"); SUB = 16
_T = SQ.tete
if QUATRE:                                                                       # told on the third version's body, then brought to the new build
    import teryel, carrure
    _T = {k: np.array(q[0], float) for k, q in teryel.BONES.items()}
CORPS = [("hips", (-.075, .030, .985), (.075, .030, .985), .108, .108), ("hips", (0, .040, 1.00), (0, .062, 1.16), .108, .098), ("spine", (0, .062, 1.16), (0, .085, 1.36), .098, .112), ("chest", (-.05, .070, 1.40), (.05, .070, 1.40), .110, .110), ("chest", (-.07, .035, 1.52), (.07, .035, 1.52), .085, .085)]
for _c, _n in ((1, "L"), (-1, "R")):
    _q = _T; CORPS += [("thigh" + _n, _q["thigh" + _n], _q["shin" + _n], .074, .052), ("shin" + _n, _q["shin" + _n], _q["foot" + _n], .052, .036), ("foot" + _n, _q["foot" + _n] - A(0, 0, .035), (_c * .122, -.125, .030), .038, .030), ("arm" + _n, _q["arm" + _n], _q["fore" + _n], .050, .036), ("fore" + _n, _q["fore" + _n], _q["hand" + _n], .036, .024), ("clav" + _n, (_c * .06, .01, 1.60), _q["arm" + _n], .045, .050)]
if QUATRE:
    CORPS = carrure.capsules(CORPS)


NC, HAUT_D, BAS_D = 72, 1.03, .10                                                # lining: columns, top, bottom


def doublure(X):
    """An unseen closed tube just under the ragged skirt: the rags are so torn that a leg would slip through them, not through this. Returns (points, vertical edges, edges round it, triangles)."""
    z = np.arange(HAUT_D, BAS_D - .001, -.031); th = np.arange(NC) / NC * 2 * np.pi; c = A(0, .035, 0); P = np.zeros((len(z), NC)); a = np.arctan2(X[:, 1] - c[1], X[:, 0]); rr = np.hypot(X[:, 0], X[:, 1] - c[1])
    for i, h in enumerate(z):
        for j, t in enumerate(th):
            k = (np.abs(X[:, 2] - h) < .05) & (np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < .16); P[i, j] = np.quantile(rr[k], .15) if k.sum() > 2 else np.nan
    for i in range(len(z)):
        k = np.isnan(P[i]); P[i, k] = np.interp(th[k], th[~k], P[i, ~k], period=2 * np.pi)
    for _ in range(3):
        P = P * .5 + .25 * (np.roll(P, 1, 1) + np.roll(P, -1, 1)); P[1:-1] = P[1:-1] * .5 + .25 * (P[2:] + P[:-2])
    P -= .006; jambes = [(np.asarray(u, float), np.asarray(v, float), ra, rb) for b, u, v, ra, rb in CORPS if b[:-1] in ("thigh", "shin")]
    for _ in range(40):                                                          # wide enough for the whole legs
        Q = np.stack([P * np.cos(th), P * np.sin(th) + c[1], np.broadcast_to(z[:, None], P.shape)], 2); e = np.full(P.shape, 9.0)
        for u, v, ra, rb in jambes:
            d = v - u; t = np.clip(((Q - u) @ d) / (d @ d), 0, 1); e = np.minimum(e, np.linalg.norm(Q - u - t[..., None] * d, axis=2) - (ra + (rb - ra) * t))
        P = np.where(e < .010, P + .004, P)
    P = np.maximum(P, .5 * (np.roll(P, 1, 1) + np.roll(P, -1, 1))); P[0] = P[1]; V = np.stack([P * np.cos(th), P * np.sin(th) + c[1], np.broadcast_to(z[:, None], P.shape)], 2).reshape(-1, 3); I = np.arange(len(V)).reshape(len(z), NC); J = np.roll(I, -1, 1)
    return V, np.stack([I[:-1], I[1:]], 2).reshape(-1, 2), np.concatenate([np.stack([I, J], 2).reshape(-1, 2), np.stack([I[:-1], J[1:]], 2).reshape(-1, 2), np.stack([J[:-1], I[1:]], 2).reshape(-1, 2)]), np.concatenate([np.stack([I[:-1], I[1:], J[1:]], 2).reshape(-1, 3), np.stack([I[:-1], J[1:], J[:-1]], 2).reshape(-1, 3)])


def ancrer(X, V, F_d):
    """Nearest triangle of the lining and place in it, for every point."""
    from scipy.spatial import cKDTree
    c = V[F_d].mean(1); k = cKDTree(c).query(X, 8)[1]; best = np.full(len(X), 1e9); t = np.zeros(len(X), int); B = np.zeros((len(X), 3))
    for q in range(8):
        a, b, e = (V[F_d[k[:, q], i]] for i in range(3)); u, v, w = b - a, e - a, X - a; uu, uv, vv, wu, wv = ((p * q_).sum(1) for p, q_ in ((u, u), (u, v), (v, v), (w, u), (w, v))); D_ = uu * vv - uv * uv; s, r = (vv * wu - uv * wv) / D_, (uu * wv - uv * wu) / D_; bb = np.clip(np.stack([1 - s - r, s, r], 1), 0, 1); bb /= bb.sum(1, keepdims=True); d = np.linalg.norm(a * bb[:, :1] + b * bb[:, 1:2] + e * bb[:, 2:] - X, axis=1); m = d < best; best[m] = d[m]; t[m] = k[m, q]; B[m] = bb[m]
    return t, B, best


@njit(cache=True, fastmath=True)
def _doublure(x, w, ed, Lm, qui, F_d, tri, B, dmax, dmin, sens):
    """The lining may widen up to Lm, no further; the rags stay outside it and within dmax of their place on it."""
    for g in range(2 * len(ed)):
        k = g if g < len(ed) else 2 * len(ed) - 1 - g; a, b = ed[k, 0], ed[k, 1]; dx, dy, dz = x[b, 0] - x[a, 0], x[b, 1] - x[a, 1], x[b, 2] - x[a, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz); s = w[a] + w[b]
        if l > Lm[k] and s > 0:
            q = (l - Lm[k]) / l / s * .8; x[a, 0] += dx * q * w[a]; x[a, 1] += dy * q * w[a]; x[a, 2] += dz * q * w[a]; x[b, 0] -= dx * q * w[b]; x[b, 1] -= dy * q * w[b]; x[b, 2] -= dz * q * w[b]
    for n in range(len(qui)):
        i = qui[n]; t = tri[n]; a, b, c = F_d[t, 0], F_d[t, 1], F_d[t, 2]; ux, uy, uz = x[b, 0] - x[a, 0], x[b, 1] - x[a, 1], x[b, 2] - x[a, 2]; vx, vy, vz = x[c, 0] - x[a, 0], x[c, 1] - x[a, 1], x[c, 2] - x[a, 2]; nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12; nx *= sens / l; ny *= sens / l; nz *= sens / l
        px = x[a, 0] * B[n, 0] + x[b, 0] * B[n, 1] + x[c, 0] * B[n, 2]; py = x[a, 1] * B[n, 0] + x[b, 1] * B[n, 1] + x[c, 1] * B[n, 2]; pz = x[a, 2] * B[n, 0] + x[b, 2] * B[n, 1] + x[c, 2] * B[n, 2]; ex, ey, ez = x[i, 0] - px, x[i, 1] - py, x[i, 2] - pz; d = ex * nx + ey * ny + ez * nz; gx = gy = gz = 0.0
        if d < dmin[n]:
            q = dmin[n] - d; gx += nx * q; gy += ny * q; gz += nz * q
        l = np.sqrt((ex + gx) ** 2 + (ey + gy) ** 2 + (ez + gz) ** 2) + 1e-12
        if l > dmax[n]:
            q = dmax[n] / l; gx, gy, gz = (ex + gx) * q - ex, (ey + gy) * q - ey, (ez + gz) * q - ez
        if w[i] == 0:
            continue
        x[i, 0] += gx * .85; x[i, 1] += gy * .85; x[i, 2] += gz * .85
        for k, j in ((0, a), (1, b), (2, c)):
            if w[j] > 0:
                q = .15 * B[n, k]; x[j, 0] -= gx * q; x[j, 1] -= gy * q; x[j, 2] -= gz * q


def modele():
    """Light cloth taken from the draped dress: its rest shape is the drape itself, so that standing still she looks exactly as before."""
    import bpy, teryel_v2, robe_v2; from scipy.spatial import cKDTree
    os.makedirs(D, exist_ok=True); d = np.load(robe_v2.CACHE); lots = []
    for nom, n, m in (("robe", 4600, True), ("fouta", 1300, False)):
        x, p, T = d[nom + "_x"].astype(float), d[nom + "_p"], d[nom + "_t"]; bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new("m"); me.from_pydata(x.tolist(), [], T.tolist()); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; k = o.modifiers.new("d", "DECIMATE"); k.ratio = 2 * n / len(T); bpy.ops.object.modifier_apply(modifier="d"); me = o.data; me.calc_loop_triangles(); v = np.array([q.co for q in me.vertices]); t = np.array([q.vertices for q in me.loop_triangles])
        bs, W = teryel_v2.poids_etoffe(d[nom + "_x"], p, T, m); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; il = connected_components(coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(v),) * 2), False)[1]; gros = np.bincount(il).argmax(); t = t[il[t[:, 0]] == gros]; u, k = np.unique(t, return_inverse=True); v, t = v[u], k.reshape(-1, 3)      # shreds that hold to nothing are left out
        i = cKDTree(x).query(v)[1]; lots.append((v, t, W[i], p[i], bs))
    n0 = len(lots[0][0]); X = np.vstack([l[0] for l in lots]); T = np.vstack([lots[0][1], lots[1][1] + n0]); W = np.vstack([l[2] for l in lots]); p = np.vstack([l[3] for l in lots]); bs = lots[0][4]; couche = np.r_[np.zeros(n0, int), np.ones(len(X) - n0, int)]; z = X[:, 2]; E = aretes(T); B, _ = plis(T); L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); LB = np.linalg.norm(X[B[:, 0]] - X[B[:, 1]], axis=1)
    f = np.nonzero((couche == 1) & (z < 1.06))[0]; r = np.nonzero(couche == 0)[0]; dd, j = cKDTree(X[r]).query(X[f]); C = np.stack([f, r[j]], 1); k = dd < .05; C, LC = C[k], dd[k]                     # the fouta lies on the skirt
    man = (couche == 0) & (np.abs(p[:, 0]) > .27) & (p[:, 1] > 1.18)
    # how far each point may go from where plain skinning puts it: nothing at the belt and on the shoulders, freely below and in the sleeves
    lim = np.interp(z, [.98, 1.045, 1.075, 1.105, 1.18, 1.32, 1.46, 1.52], [9, .02, .0, .012, .045, .05, .022, .004]); lim = np.where(z < 1.05, np.interp(z, [.80, .98, 1.05, 1.07], [9, .10, .012, 0]), lim); s_ = np.abs(p[:, 0]); cote_ = ss(np.abs(X[:, 0]), .10, .19) * ss(z, 1.10, 1.17) * (1 - ss(z, 1.40, 1.50)); lim = lim + .22 * cote_; haut = ss(z, 1.44, 1.53); lim = np.where(man, np.interp(s_, [.27, .36, .46, .54], [.22, .28, .8, 9]) * (1 - haut) + np.interp(s_, [.24, .34, .46, .54], [.012, .06, .8, 9]) * haut, lim); lim = np.where(lim > 5, np.where(man, .34, np.interp(z, [.0, .5, .9], [.95, .60, .30])), lim)
    # lining, behind the points that are seen
    jupe = np.nonzero(~man & (z < 1.04))[0]; V, Ev, Er, Fd = doublure(X[jupe]); nv = len(X); q = cKDTree(X[jupe]).query(V)[1]; W = np.vstack([W, W[jupe[q]]]); limd = np.interp(V[:, 2], [.0, .5, .80, .98, 1.02], [.95, .60, .34, .06, .0]); lim = np.r_[lim, limd]; tri, Ba, e0 = ancrer(X[jupe], V, Fd); zj = X[jupe, 2]; dmax = np.maximum(e0 + .008, np.interp(zj, [0, .15, .5, .9], [.22, .13, .06, .02])); large = np.interp(V[Er, 2].mean(1), [.10, .45, .85, 1.0], [2.3, 2.1, 1.35, 1.03]); N_ = np.cross(V[Fd[:, 1]] - V[Fd[:, 0]], V[Fd[:, 2]] - V[Fd[:, 0]]); sens = np.sign((N_ * (V[Fd].mean(1) - A(0, .035, 0)) * [1, 1, 0]).sum()); an = (V[Fd[tri]] * Ba[:, :, None]).sum(1); nn = N_[tri] * sens; nn /= np.linalg.norm(nn, axis=1, keepdims=True); s0 = ((X[jupe] - an) * nn).sum(1); dmin = np.minimum(.004, s0 - .003); print("dehors de la doublure : %.0f %%, au plus %.0f mm dedans" % ((s0 > 0).mean() * 100, -s0.min() * 1e3))
    h = np.abs((X[E[:, 0]] - X[E[:, 1]])[:, :2]); h = np.linalg.norm(h, axis=1) / L; souple = np.where(man[E].any(1), 0, ss(1.0 - z[E].mean(1), .10, .55) * h ** 2)                          # pleats: the skirt gives in width, not in length
    np.savez_compressed(os.path.join(D, "modele.npz"), X=np.vstack([X, V]), T=T, W=W, p=p, couche=np.r_[couche, np.full(len(V), 2)], E=np.vstack([E, B, C, Ev + nv]), L=np.r_[L, LB, LC, np.linalg.norm(V[Ev[:, 0]] - V[Ev[:, 1]], axis=1)], c=np.r_[3e-7 + souple * 6e-6, np.full(len(LB), 2.5e-3), np.full(len(LC), 2e-3), np.full(len(Ev), 3e-7)], lim=lim, manche=np.r_[man, np.zeros(len(V), bool)], nv=nv, ne=len(E), Dqui=jupe, Dtri=tri, DB=Ba, Ddmax=dmax, Ddmin=dmin, DF=Fd + nv, DE=Er + nv, DL=np.hypot(np.linalg.norm((V[Er[:, 0]] - V[Er[:, 1]])[:, :2], axis=1) * large, (V[Er[:, 0]] - V[Er[:, 1]])[:, 2]), Dsens=sens, bs=np.array(bs))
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
    X, T, c = m["X"], m["T"], m["couche"]; f = np.nonzero(c == 1)[0]; r = np.nonzero((c == 0) & (X[:, 2] < 1.08) & ~m["manche"])[0]; d, j = cKDTree(X[f]).query(X[r], 3); k = d[:, 0] < .045; o = np.argsort(T.ravel(), kind="stable"); st = np.r_[0, np.cumsum(np.bincount(T.ravel(), minlength=len(X)))]; tr_ = o // 3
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


RA0, RB0 = np.array([c[3] for c in CORPS]), np.array([c[4] for c in CORPS])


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
        s.P = {b: s.P[b] - av for b in noms}; s.debut += k + h; s.n = len(s.G["hips"]); s.fin = s.n; bouts = [np.linalg.norm(np.diff(s.P[b], axis=0), axis=1).max() * IPS for b in ("handL", "handR", "footL", "footR", "head")]; s.sub = max(getattr(a, "sous_pas", 0), int(np.clip(np.ceil(max(bouts) / IPS / .013 / 4) * 4, 16, 48)))


def simuler(a, m=None, bavard=False, entier=False):
    """Positions of the light cloth on every frame of clip a, ground axes."""
    if getattr(a, "envers", False):                                              # rising from the ground: simulated backwards, from standing to folded, so that the skirt is where it belongs once she is up
        import copy
        b = copy.copy(a); b.envers = False; b.G, b.P, b.racine = {k: v[::-1] for k, v in a.G.items()}, {k: v[::-1] for k, v in a.P.items()}, a.racine[::-1]; return simuler(b, m, bavard, entier)[::-1].copy()
    m = m or dict(np.load(os.path.join(D, "modele.npz"))); V = Vue(a); X = m["X"]; lim = m["lim"].astype(float).copy(); S = Solveur(X, m["E"], m["L"], m["c"], m["couche"], X, np.where(lim < 1e-3, 0.0, 1.0)); rA, rB = rayons(X[:int(m["nv"])]); out = np.empty((a.n, int(m["nv"]), 3), F_); t0 = time.time(); y0 = peser(m, V.G, V.P, 0); A0, B0 = cones(V.G, V.P, 0); qui = ranger(m); nv = int(m["nv"]); DD = [m[k] for k in ("DE", "DL", "Dqui", "DF", "Dtri", "DB", "Ddmax", "Ddmin")] + [float(m["Dsens"])]; S.x[:] = y0; S.p[:] = y0; S.v[:] = V.v0; SUB = V.sub; dt = 1 / IPS / SUB; vide = getattr(a, "vide", None)
    if entier:                                                                   # the run-up as well, to see where things go wrong
        V.debut0, V.debut = V.debut, 0; a.n, a.boucle = V.n, False; out = np.empty((a.n, len(X), 3), F_)
    if getattr(a, "jupe_serree", False):
        lim = np.where(X[:, 2] < 1.05, np.minimum(lim, .05), lim)
    glisse = getattr(a, "glisse", 1.0)                                           # less than 1: wool that slides better on her knees, for clips that start from a crouch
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
            _doublure(S.x, S.w, *DD); _limite(S.x, borne.y, L_, S.w)
            if borne.c is not None:
                a_, b_, ra_, rb_, va_, vb_ = borne.c; _corps_mobile(S.x[:nv], S.p[:nv], S.w[:nv], qui[:nv], a_, b_, ra_, rb_, va_, vb_, .006, .30 * glisse); _corps_mobile(S.x[nv:], S.p[nv:], S.w[nv:], qui[nv:], a_, b_, RA0 * k, RB0 * k, va_, vb_, .003, .10 * glisse)
            fixe = S.w == 0; S.x[fixe] = borne.y[fixe]; b = S.x[:, 2] < .007; S.x[b, 2] = .007; S.x[b, :2] = S.p[b, :2] + (S.x[b, :2] - S.p[b, :2]) * .25
        for j in range(SUB):
            u0, u1 = j / SUB, (j + 1) / SUB; Aa, Ab = A0 + (A1 - A0) * u0, A0 + (A1 - A0) * u1; Ba, Bb = B0 + (B1 - B0) * u0, B0 + (B1 - B0) * u1; borne.y = y0 + (y1 - y0) * u1
            S.v = vr * (1 - fr) + S.v * fr; borne.c = (Ab, Bb, rA * k + 1e-4, rB * k + 1e-4, Ab - Aa, Bb - Ba) if k > .02 else None; S.pas(dt, None, .006, .30, None, frein=1.0, vmax=16.0, vent=vt, extra=borne, soi=.020 if k < 1 else 0.0, mu_soi=.5); borne(S)
        y0, A0, B0 = y1, A1, B1
        if i >= V.debut and r < a.n:
            out[r] = S.x[:out.shape[1]]; r += 1
    if a.boucle:                                                                 # the last instants lean towards the first ones
        n = a.n; pas = a.racine[-1] - a.racine[0]; out = out - (V.P["root"][V.debut] - a.P["root"][0]).astype(F_); q = min(n // 2, 12); e = ss(np.arange(n), n - 1 - q, n - 1)[:, None, None]; d = (out[0] + pas) - out[-1]; out = (out + e * d).astype(F_); ecart = np.linalg.norm(d, axis=1).mean()
    else:
        ecart = 0
    et = np.linalg.norm(out[:, m["E"][:2000, 0]] - out[:, m["E"][:2000, 1]], axis=2) / m["L"][:2000]
    print("%-18s %4d images  %.0f s  raccord %.1f mm  etirement %.3f / max %.2f" % (a.nom, a.n, time.time() - t0, ecart * 1e3, et.mean(), np.quantile(et, .999)), flush=True); return out


@njit(parallel=True, cache=True)
def _perce(x, T, a, b):
    """Triangles of every frame crossed by the segment a-b (f, 3)."""
    n = np.zeros(len(x), np.int64)
    for f in prange(len(x)):
        d0, d1, d2 = b[f, 0] - a[f, 0], b[f, 1] - a[f, 1], b[f, 2] - a[f, 2]
        for t in range(len(T)):
            p, q, r = T[t, 0], T[t, 1], T[t, 2]; o0, o1, o2 = x[f, p, 0], x[f, p, 1], x[f, p, 2]; e0, e1, e2 = x[f, q, 0] - o0, x[f, q, 1] - o1, x[f, q, 2] - o2; g0, g1, g2 = x[f, r, 0] - o0, x[f, r, 1] - o1, x[f, r, 2] - o2; h0, h1, h2 = d1 * g2 - d2 * g1, d2 * g0 - d0 * g2, d0 * g1 - d1 * g0; det = e0 * h0 + e1 * h1 + e2 * h2
            if abs(det) < 1e-14:
                continue
            s0, s1, s2 = a[f, 0] - o0, a[f, 1] - o1, a[f, 2] - o2; u = (s0 * h0 + s1 * h1 + s2 * h2) / det
            if u < 0 or u > 1:
                continue
            k0, k1, k2 = s1 * e2 - s2 * e1, s2 * e0 - s0 * e2, s0 * e1 - s1 * e0; v = (d0 * k0 + d1 * k1 + d2 * k2) / det
            if v < 0 or u + v > 1:
                continue
            w = (g0 * k0 + g1 * k1 + g2 * k2) / det
            if 0 <= w <= 1:
                n[f] += 1
    return n


def percees(P, x, m):
    """How often a limb goes through the cloth it should wear: {limb: crossings on each frame}. The foot end is left out, the hem may lie on it."""
    T, X = m["T"].astype(np.int64), m["X"]; j = (~m["manche"][T].any(1)) & (X[T][:, :, 2].max(1) < 1.03); out = {}; x = np.ascontiguousarray(x, np.float64)
    for c in "LR":
        q = m["manche"][T].any(1) & (np.sign(X[T][:, 0, 0]) == (1 if c == "L" else -1)); e = {b: P[b + c].astype(np.float64) for b in ("thigh", "shin", "foot", "arm", "fore", "hand")}
        for n, a, b, U in (("cuisse", e["thigh"] * .75 + e["shin"] * .25, e["shin"], j), ("tibia", e["shin"], e["shin"] * .25 + e["foot"] * .75, j), ("bras", e["arm"] * .75 + e["fore"] * .25, e["fore"], q), ("avant-bras", e["fore"], e["fore"] * .3 + e["hand"] * .7, q)):
            out[n + c] = _perce(x, T[U], np.ascontiguousarray(a), np.ascontiguousarray(b))
    return out


# ---------------------------------------------------------------- extra bones that carry the cloth (smooth skinning decomposition with rigid bones)
NJ, NM = 80, 30                                                                  # bones in the skirt, in each sleeve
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


def visible(m):
    """The light cloth without its lining."""
    n = int(m["nv"]); return dict(m, X=m["X"][:n], W=m["W"][:n], manche=m["manche"][:n], lim=m["lim"][:n], couche=m["couche"][:n])


@njit(parallel=True, cache=True)
def _sortir(Y, qui, A, B, rA, rB, D_):
    """How far each point must move to be out of the limbs. Y (f, n, 3); A, B (f, c, 3)."""
    for f in prange(len(Y)):
        for i in range(Y.shape[1]):
            D_[f, i, 0] = D_[f, i, 1] = D_[f, i, 2] = 0.0; best = 0.0
            for q in range(qui.shape[1]):
                k = qui[i, q]
                if k < 0:
                    break
                dx, dy, dz = B[f, k, 0] - A[f, k, 0], B[f, k, 1] - A[f, k, 1], B[f, k, 2] - A[f, k, 2]; ex, ey, ez = Y[f, i, 0] - A[f, k, 0], Y[f, i, 1] - A[f, k, 1], Y[f, i, 2] - A[f, k, 2]; t = min(1.0, max(0.0, (ex * dx + ey * dy + ez * dz) / (dx * dx + dy * dy + dz * dz + 1e-12))); nx, ny, nz = ex - t * dx, ey - t * dy, ez - t * dz; l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; p = rA[k] + (rB[k] - rA[k]) * t - l
                if p > best:
                    best = p; D_[f, i, 0] = nx / l * p; D_[f, i, 1] = ny / l * p; D_[f, i, 2] = nz / l * p


def lier(W, m, paires, M, tours):
    """Weights that change smoothly along the cloth, the same for the skirt and for the fouta lying on it, four bones a point."""
    W = W.copy()
    for _ in range(tours):
        W = .45 * W + .55 * (M @ W); r, v = paires; c = W[v].mean(1); W[r] = c
    k = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, k, 0, 1); W[W < .02] = 0; return W / W.sum(1, keepdims=True)


def decomposer(noms, bavard=True):
    """Extra bones for all the clips: weights learnt on samples, turns on every frame."""
    import mouvements; from scipy.spatial import cKDTree
    m = visible(np.load(os.path.join(D, "modele.npz"))); X0 = m["X"]; n = len(X0); t0 = time.time(); clips = {k: mouvements.jouer(k) for k in noms}; Ys, Rs, ts = [], [], []
    for k, a in clips.items():
        i = np.unique(np.linspace(0, a.n - 1, max(4, int(a.n / 26))).round().astype(int)); y = np.load(os.path.join(D, k + ".npz"), mmap_mode="r")["x"][i].astype(F_); r, t = transfos_corps(a, i); Ys.append(y); Rs.append(r); ts.append(t)
    Y, R0, T0 = np.concatenate(Ys).astype(np.float64), np.concatenate(Rs), np.concatenate(ts); f = len(Y); lots = choisir(m); nf, B = len(FIXES), len(FIXES) + len(lots); R, t = np.zeros((f, B, 3, 3)), np.zeros((f, B, 3)); R[:, :nf], t[:, :nf] = R0, T0; C = np.stack([X0[k].mean(0) for k in lots]); print(f, "poses,", B - nf, "os ajoutes")
    for b, k in enumerate(lots):
        p = X0[k]; q = Y[:, k]; Rn = kabsch(np.einsum("ni,fnj->fij", p - p.mean(0), q - q.mean(1, keepdims=True))); R[:, nf + b] = Rn; t[:, nf + b] = q.mean(1) - np.einsum("fij,j->fi", Rn, p.mean(0))
    man = m["manche"]; cote = np.sign(X0[:, 0]); gr = np.r_[np.zeros(NJ), np.ones(NM), -np.ones(NM)]; d = np.linalg.norm((X0[:, None] - C[None]) * A(1, 1, .8), axis=2); mine = np.where(man, cote, 0); d += 9.0 * ((gr[None] != mine[:, None]) & ~((gr[None] != 0) & (gr[None] == cote[:, None]) & (np.abs(X0[:, :1]) > .13)))
    q = 7; pro = np.argsort(d, 1)[:, :q]; fx = np.array([[0, 1, 2, 3, 5] if c > 0 else [0, 1, 2, 4, 6] for c in cote]); cand = np.concatenate([fx, pro + nf], 1); W = np.zeros((n, B))
    from scipy.sparse import coo_matrix, diags
    E = m["E"][:int(m["ne"])]; Ml = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); Ml = diags(1 / np.maximum(np.asarray(Ml.sum(1)).ravel(), 1)) @ Ml; paires = dessus(m)[:2]
    for tour in range(4):
        for lo in range(0, n, 900):
            c = cand[lo:lo + 900]; Pp = np.einsum("fbij,nj->fnbi", R, X0[lo:lo + 900], optimize=True) + t[:, None]; Pp = np.take_along_axis(Pp, c[None, :, :, None], 2); Yc = Y[:, lo:lo + 900]; o = Yc.mean(0, keepdims=True) * 0; M = np.einsum("fnai,fnbi->nab", Pp, Pp, optimize=True); v = np.einsum("fnai,fni->na", Pp, Yc, optimize=True)
            # told from the point itself, so that the weights measure errors and not places
            Dp = Pp - Yc[:, :, None]; M = np.einsum("fnai,fnbi->nab", Dp, Dp, optimize=True) + np.eye(c.shape[1]) * 2e-5 * f; loin = np.take_along_axis(np.concatenate([np.full((len(c), nf), .06), d[lo:lo + 900]], 1), c, 1); M += np.eye(c.shape[1]) * (np.minimum(loin, 1.0) ** 2 * 4e-3 * f)[:, None, :]; w = _poids(M, np.zeros((len(c), c.shape[1])), 0.0, 4); W[lo:lo + 900] = 0; np.put_along_axis(W[lo:lo + 900], c, w, 1)
        W = lier(W, m, paires, Ml, 4 if tour < 3 else 3); R, t, pred = ajuster(X0, Y, W, R, t, nf, 2 if tour < 3 else 5); e = np.linalg.norm(pred - Y, axis=2); print("  tour %d : ecart moyen %.1f mm, 95 %% sous %.1f mm, 99 %% sous %.1f mm (%.0f s)" % (tour, e.mean() * 1e3, np.quantile(e, .95) * 1e3, np.quantile(e, .99) * 1e3, time.time() - t0), flush=True)
    k = W.sum(0) > .5; k[:nf] = True; centre = np.stack([(W[:, b:b + 1] ** 2 * X0).sum(0) / max((W[:, b] ** 2).sum(), 1e-9) for b in range(B)]); np.savez_compressed(os.path.join(D, "os.npz"), W=W, centre=centre[nf:], groupe=gr, garde=k[nf:]); return W


def appliquer(nom, a=None, m=None, o=None):
    """Turns and shifts of the extra bones on every frame of one clip, and what the cloth becomes."""
    import mouvements
    m = visible(m or np.load(os.path.join(D, "modele.npz"))); o = o or dict(np.load(os.path.join(D, "os.npz"))); a = a or mouvements.jouer(nom); W, X0 = o["W"], m["X"]; Y = np.load(os.path.join(D, nom + ".npz"))["x"].astype(np.float64); nf = len(FIXES); B = W.shape[1]; R, t = np.zeros((a.n, B, 3, 3)), np.zeros((a.n, B, 3)); R[:, :nf], t[:, :nf] = transfos_corps(a)
    for b in range(nf, B):
        w = W[:, b]; k = w > .05; w = w[k] / max(w[k].sum(), 1e-9); p = X0[k]; q = Y[:, k]; pm = w @ p; qm = np.einsum("n,fni->fi", w, q); R[:, b] = kabsch(np.einsum("n,ni,fnj->fij", w, p - pm, q - qm[:, None])); t[:, b] = qm - np.einsum("fij,j->fi", R[:, b], pm)
    R, t, pred = ajuster(X0, Y, W, R, t, nf, 4); vide = getattr(a, "vide", None); qui = ranger(m); ab = [cones(a.G, a.P, i) for i in range(a.n)]; Aa, Ba = np.stack([q[0] for q in ab]), np.stack([q[1] for q in ab]); rA, rB = rayons(X0); rA, rB = np.maximum(rA, RA0 * .86) + .004, np.maximum(rB, RB0 * .86) + .004; memb = np.array([c[0][:-1] in ("thigh", "shin", "arm", "fore") for c in CORPS]); qui = np.where((qui >= 0) & memb[np.maximum(qui, 0)], qui, -1); qui = -np.sort(-qui, 1); D_ = np.zeros_like(Y); cible = Y.copy(); av = ap_ = 0
    for tour in range(7 if vide is None else 0):                                 # the error must never let a limb show through: aim further out where it does
        _sortir(pred, qui, Aa, Ba, rA, rB, D_); q = (np.linalg.norm(D_, axis=2) > .006).mean(); av = q if tour == 0 else av; ap_ = q
        if tour < 6:
            cible += D_ * 1.3; R, t, pred = ajuster(X0, cible, W, R, t, nf, 2)
    e = np.linalg.norm(pred - Y, axis=2); print("%-18s ecart moyen %.1f mm, 99 %% sous %.1f mm ; points dans un membre %.2f %% puis %.2f %%" % (nom, e.mean() * 1e3, np.quantile(e, .99) * 1e3, av * 100, ap_ * 100), flush=True); return a, R[:, nf:], t[:, nf:], pred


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
            a = mouvements.jouer(nom); planche(a, sys.argv[i + 1] % nom, [float(k) for k in sys.argv[i + 3].split(",")] if len(sys.argv) > i + 3 else None, taille=(230, 320), tissu=(np.load(os.path.join(D, ("tours_" if "OS_CUIT" in os.environ else "") + nom + ".npz"))["x"], m["T"], m["couche"][m["T"][:, 0]]))
    if "os" in sys.argv:
        decomposer([k for k in mouvements.CLIPS if os.path.exists(os.path.join(D, k + ".npz"))])
    if "tours" in sys.argv:                                                      # turns on every clip
        L = sys.argv[sys.argv.index("tours") + 1]; m, o = (dict(np.load(os.path.join(D, k + ".npz"))) for k in ("modele", "os"))
        for nom in (list(mouvements.CLIPS) if L == "tout" else L.split(",")):
            a, R, t, pred = appliquer(nom, None, m, o); np.savez(os.path.join(D, "tours_" + nom + ".npz"), R=R.astype(F_), t=t.astype(F_), x=pred.astype(F_))
