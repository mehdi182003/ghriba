"""Great trees, grown rather than drawn: the first limbs are laid by hand, the rest climbs towards points of light scattered in the crown (space colonisation), the girths follow from the number of tips they feed.
Big wood is one skin meshed from a distance field, twigs are swept tubes, all with the grain along the branch. Used by objets_jardin.py (fig tree) and objets_rue.py (olive tree).
"""
import math, os, random
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from formes import *
from formes import F
PI = math.pi
from bl import make, SIZE, apply, noise, Vector, Matrix, bpy
from bl import spline


def _u(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Arbre:
    def __init__(s, graine):
        s.g = np.random.default_rng(graine); s.r = random.Random(graine); s.P, s.pa, s.imp, s.niv = [], [], [], []

    def noeud(s, p, parent, imp=0.0, niv=0):
        s.P.append(np.asarray(p, float)); s.pa.append(parent); s.imp.append(imp); s.niv.append(niv); return len(s.P) - 1

    def membre(s, pts, r0, r1, parent=-1, pas=.12, tors=.012):
        """A limb laid by hand through pts, r0 to r1 thick. Returns the indices of its nodes."""
        C = np.array([tuple(q) for q in spline([tuple(p) for p in pts], 12)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = max(2, int(L[-1] / pas)); T = np.linspace(0, L[-1], n + 1); Q = np.stack([np.interp(T, L, C[:, k]) for k in range(3)], 1); f = s.g.uniform(0, 6.28, (3, 3)); out = []
        for i, q in enumerate(Q):
            t = i / n; w = np.array([sum(math.sin(T[i] * (3.1 + 2.7 * j) + f[k][j]) / (1 + j) for j in range(3)) for k in range(3)]) * tors * min(1, i / 3)
            if i == 0 and parent >= 0:
                out.append(parent); continue
            out.append(s.noeud(q + w, out[-1] if out else parent, r0 + (r1 - r0) * t ** .8))
        return out

    def coloniser(s, A, pas=.12, di=1.0, dk=.24, monte=.10, inertie=.55, hasard=.16, interdit=None, tours=160, depuis=0, niv=1):
        """Grows from the nodes numbered `depuis` and up, towards the points A."""
        A = np.asarray(A, float)
        for _ in range(tours):
            if len(A) == 0:
                break
            P = np.array(s.P); T = cKDTree(P[depuis:]); d, i = T.query(A, distance_upper_bound=di); ok = np.isfinite(d)
            if not ok.any():
                break
            i = i[ok] + depuis; S_ = np.zeros((len(P), 3)); np.add.at(S_, i, _u(A[ok] - P[i])); K = np.unique(i); neufs = []
            for k in K:
                q = s.pa[k]; di_ = _u(P[k] - P[q]) if q >= 0 else np.array((0, 0, 1.)); v = _u(_u(S_[k]) + inertie * di_ + np.array((0, 0, monte)) + s.g.normal(0, hasard, 3)); p = P[k] + v * pas
                if interdit is None or not interdit(p):
                    neufs.append((k, p))
            if neufs:
                Q = np.array([p for _, p in neufs]); dd, _ = cKDTree(P).query(Q); g = 0
                for (k, p), e in zip(neufs, dd):
                    if e > pas * .55:
                        s.noeud(p, int(k), 0, niv); g += 1
                if not g:
                    break
            else:
                break
            d, _ = cKDTree(np.array(s.P)).query(A); A = A[d > dk]

    def enfants(s):
        E = [[] for _ in s.P]
        for i, p in enumerate(s.pa):
            if p >= 0:
                E[p].append(i)
        return E

    def bouts(s):
        E = s.enfants(); return [i for i in range(len(s.P)) if not E[i] and s.pa[i] >= 0]

    def girth(s, bout=.006, n=2.3, k=1.0):
        """Girth of every node: the branches together weigh what the parent weighs."""
        E = s.enfants(); R = np.zeros(len(s.P))
        for i in range(len(s.P) - 1, -1, -1):
            R[i] = max(s.imp[i], (sum(R[c] ** n for c in E[i])) ** (1 / n) if E[i] else bout)
        s.R = R * k; return s.R

    def adoucir(s, fois=3, fixe=0):
        E = s.enfants(); P = np.array(s.P); R = s.R
        for _ in range(fois):
            Q = P.copy()
            for i in range(fixe, len(P)):
                if E[i] and s.pa[i] >= 0:
                    c = max(E[i], key=lambda j: R[j]); Q[i] = .5 * P[i] + .25 * (P[s.pa[i]] + P[c])
            P = Q
        s.P = [p for p in P]

    def brins(s):
        """The tree as strands: each follows its thickest child to the tip. [(first node belongs to the parent?, [nodes])]"""
        E = s.enfants(); out = []; pile = [(False, i) for i, p in enumerate(s.pa) if p < 0]
        while pile:
            joint, i = pile.pop(); B = [s.pa[i], i] if joint else [i]
            while E[i]:
                c = max(E[i], key=lambda j: (s.imp[j] > 0, s.R[j])); pile += [(True, j) for j in E[i] if j != c]; i = c; B.append(i)
            out.append((joint, B))
        return out

    # ---------------------------------------------------------------- big wood
    def bois(s, mat, rmin, pas, tris, relief, noeuds=(), racines=(), T=None, fondu=.22, nom="bois", creux=None):
        """One skin for all that is thicker than rmin. relief(x, y, z, r): height added to the bark, metres. noeuds: [(place, radius)] healed scars. racines: more segments (a, b, ra, rb)."""
        T = T or SIZE[mat]; G = []; s.fin = {}
        for b, (joint, B) in enumerate(s.brins()):
            v = 0.0; X = None; n0 = None
            for a, c in zip(B, B[1:]):
                ra, rc = s.R[a], s.R[c]
                if joint and a == B[0]:
                    ra = min(ra, rc * 1.35)
                if rc < rmin:
                    s.fin[b] = c; break
                pa, pc = s.P[a], s.P[c]; L = np.linalg.norm(pc - pa); d = (pc - pa) / max(L, 1e-9); X = np.array((1., 0, 0)) if X is None and abs(d[0]) < .9 else np.array((0, 1., 0)) if X is None else X; X = _u(X - d * (X @ d)); n0 = n0 or max(1, round(2 * PI * max(ra, rc) / T)); per = 2 * PI * (ra + rc) / 2 / n0; dv = L / per; G.append((*pa, *pc, ra, rc, *X, v, dv, n0, b)); v += dv
        for a, c, ra, rc in racines:
            a, c = np.array(a, float), np.array(c, float); d = _u(c - a); X = _u(np.cross(d, (0, 0, 1.)) + 1e-6); G.append((*a, *c, ra, rc, *X, .3, np.linalg.norm(c - a) / (2 * PI * (ra + rc) / 2), 1, -1))
        G = np.array(G); a, c, ra, rc = G[:, :3], G[:, 3:6], G[:, 6], G[:, 7]; e = c - a; ee = np.einsum("ij,ij->i", e, e); rm = np.maximum(ra, rc); NO = np.array([(*p, r) for p, r in noeuds]) if len(noeuds) else None; nr = -1; BR = G[:, 14].copy(); BR[BR < 0] = [-1 - k for k in np.repeat(np.arange((BR < 0).sum()), 1)] if (BR < 0).any() else 0
        if len(racines):                                                       # chained roots count as one strand
            w = np.nonzero(G[:, 14] < 0)[0]; k = -1
            for q in w:
                if q > w[0] and not np.allclose(a[q], c[q - 1]):
                    k -= 1
                BR[q] = k
        L_ = [np.nonzero(BR == q)[0] for q in np.unique(BR)]; L_.sort(key=lambda w: -rm[w].max()); B_ = [(w, np.minimum(a[w], c[w]).min(0) - rm[w].max(), np.maximum(a[w], c[w]).max(0) + rm[w].max(), cKDTree((a[w] + c[w]) / 2)) for w in L_]

        def dist(X, marge=.10):
            """Distance to the wood, strand by strand, each melted into the ones before. Also the girth there, the nearest segment and the place along it."""
            n = len(X); d, r, g, tt, dur = np.full(n, 9.0), np.full(n, .01), np.zeros(n, int), np.zeros(n), np.full(n, 9.0)
            for w, l0, h0, K in B_:
                q = np.nonzero(((X > l0 - marge) & (X < h0 + marge)).all(1))[0]
                if not len(q):
                    continue
                x = X[q]; _, j = K.query(x, k=min(3, len(w))); j = w[j.reshape(len(q), -1)]; v = x[:, None] - a[j]; t = np.clip(np.einsum("nkj,nkj->nk", v, e[j]) / ee[j], 0, 1); R_ = ra[j] + (rc[j] - ra[j]) * t; D = np.linalg.norm(v - t[..., None] * e[j], axis=2) - R_; m = D.argmin(1); i = np.arange(len(q)); D, R_, t, j = D[i, m], R_[i, m], t[i, m], j[i, m]; k = np.clip(fondu * 4 * np.minimum(R_, r[q] if len(w) else R_), .006, .16); k = np.where(d[q] > 8, .006, k); h = np.clip(.5 + .5 * (d[q] - D) / k, 0, 1)
                nd = d[q] * (1 - h) + D * h - k * h * (1 - h); mi = D < dur[q]; r[q] = np.where(d[q] > 8, R_, r[q] * (1 - h) + R_ * h); d[q] = nd; z = q[mi]; g[z], tt[z], dur[z] = j[mi], t[mi], D[mi]
            return d, r, g, tt

        def f(x, y, z):
            x, y, z = np.broadcast_arrays(x, y, z); sh = x.shape; X = np.stack([x.ravel(), y.ravel(), z.ravel()], 1).astype(np.float64); so, r, _, _ = dist(X)
            if NO is not None:
                l0, h0 = X.min(0), X.max(0)
                for px, py, pz, R_ in NO:
                    if ((l0 - 2.6 * R_ > (px, py, pz)) | (h0 + 2.6 * R_ < (px, py, pz))).any():
                        continue
                    w = np.nonzero((np.abs(X - (px, py, pz)) < 2.6 * R_).all(1))[0]
                    if len(w):
                        h = np.linalg.norm(X[w] - (px, py, pz), axis=1) / R_; so[w] += R_ * (-.34 * np.exp(-((h - .95) / .36) ** 2) + .40 * np.exp(-(h / .52) ** 2) + .035 * np.cos(h * 20) * np.exp(-(h / .9) ** 2)) * np.clip(2.6 - h, 0, 1)
            so = so - relief(X[:, 0], X[:, 1], X[:, 2], r)
            if creux:                                                          # hollows
                so = np.maximum(so, -creux(X[:, 0], X[:, 1], X[:, 2]))
            return so.reshape(sh).astype(F)
        o = _creux(f, dist, np.minimum(a, c).min(0) - .15 - rm.max() * .3, np.maximum(a, c).max(0) + .15 + rm.max() * .3, pas, mat, tris, nom); me = o.data; lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ce = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", ce); ce = ce.reshape(-1, 3); _, _, g, _ = dist(ce)
        ax = e / np.sqrt(ee)[:, None]; X_ = G[:, 8:11]; Y_ = np.cross(ax, X_); vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); vi = vi.reshape(-1, 3); UV = np.zeros((len(ce), 3, 2)); br = BR[g]
        for w, _, _, K in B_:                                                  # girth and length along the strand, averaged over the near segments: no seam where it bends
            q = np.nonzero(br == BR[w[0]])[0]
            if not len(q):
                continue
            def plan(p):
                _, j = K.query(p, k=min(9, len(w))); j = w[j.reshape(len(p), -1)]; v = p[:, None] - a[j]; l = np.linalg.norm(p[:, None] - (a[j] + c[j]) / 2, axis=2); po = np.exp(-(l - l.min(1)[:, None]) / (.035 + .25 * rm[j])) + 1e-9; po /= po.sum(1)[:, None]; co_, si = np.einsum("nkj,nkj->nk", v, X_[j]), np.einsum("nkj,nkj->nk", v, Y_[j]); h = np.hypot(co_, si) + 1e-9
                return np.arctan2((si / h * po).sum(1), (co_ / h * po).sum(1)), ((G[j, 11] + np.einsum("nkj,nkj->nk", v, ax[j]) / np.sqrt(ee[j]) * G[j, 12]) * po).sum(1)
            a0, _ = plan(ce[q]); n0 = G[w[0], 13]; dec = (BR[w[0]] * .37) % 1
            for k in range(3):
                b, v = plan(co[vi[q, k]]); b = a0 + (b - a0 + PI) % (2 * PI) - PI; UV[q, k, 0] = b / (2 * PI) * n0 + dec; UV[q, k, 1] = v
        lay.data.foreach_set("uv", UV.reshape(-1).astype(np.float32)); o["uv"] = 1; s.surface = f; return o

    # ---------------------------------------------------------------- twigs
    def rameaux(s, mat, rmax, cotes=((.020, 6), (.011, 4), (0, 3)), tol=.10, bourgeon=3.2, T=None, nom="rameaux", rmin=0.0):
        """All that is thinner than rmax, one mesh. tol: how far a node may lie off the line, in girths, before it is kept. bourgeon: length of the pointed bud, in girths. rmin: strands thinner than this all along are left out."""
        T = T or SIZE[mat]; V, Fc, U = [], [], []
        for b, (joint, B) in enumerate(s.brins()):
            if getattr(s, "fin", None) is not None and any(s.R[c] >= rmax for c in B[1:]):
                if b not in s.fin:
                    continue
                k = B.index(s.fin[b]); B = B[max(0, k - 2):]; joint = False
            if len(B) < 2 or max(s.R[i] for i in B[1:]) < rmin:
                continue
            Pn = [s.P[i] for i in B]; Rn = [s.R[i] for i in B]
            if joint:
                Rn[0] = min(Rn[0], Rn[1] * 1.30)
            keep = [0]                                                        # fewer rings where it runs straight
            for i in range(1, len(B) - 1):
                p0 = Pn[keep[-1]]; e = Pn[i + 1] - p0; w = Pn[i] - p0; t = (w @ e) / max(e @ e, 1e-12)
                if np.linalg.norm(w - e * t) > tol * Rn[i] + .0075 or i - keep[-1] >= 4:
                    keep.append(i)
            keep.append(len(B) - 1); Pn, Rn = [Pn[i] for i in keep], [Rn[i] for i in keep]; m = next(c for r_, c in cotes if max(Rn[1:]) >= r_); X = None; v = s.r.random() * 5; k0 = len(V); u0 = s.r.random()
            for i, (p, r) in enumerate(zip(Pn, Rn)):
                d = _u(Pn[min(i + 1, len(Pn) - 1)] - Pn[max(i - 1, 0)]); X = (np.array((1., 0, 0)) if abs(d[0]) < .9 else np.array((0, 1., 0))) if X is None else X; X = _u(X - d * (X @ d)); Y = np.cross(d, X); v += (np.linalg.norm(p - Pn[i - 1]) / (2 * PI * max(r, .012)) if i else 0)
                for c in range(m + 1):
                    a = 2 * PI * c / m; V.append(p + (X * math.cos(a) + Y * math.sin(a)) * r); U.append((c / m + u0, v))
            n = len(Pn); Fc += [(k0 + i * (m + 1) + c, k0 + i * (m + 1) + c + 1, k0 + (i + 1) * (m + 1) + c + 1, k0 + (i + 1) * (m + 1) + c) for i in range(n - 1) for c in range(m)]; k1 = len(V); d = _u(Pn[-1] - Pn[-2])
            for c in range(m):
                V.append(Pn[-1] + d * Rn[-1] * bourgeon); U.append(((c + .5) / m + u0, v + .3)); Fc.append((k0 + (n - 1) * (m + 1) + c, k0 + (n - 1) * (m + 1) + c + 1, k1 + c))
        o = make(nom, [tuple(p) for p in V], Fc, mat, True, U); o["uv"] = 1; return lisser(o, 180)


def _creux(f, dist, lo, hi, pas, mat, tris, nom):
    """Marching cubes on the blocks that hold wood, the rest is left empty. Then as formes.solide."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / pas).astype(int) + 1; vol = np.full(n, .5, F); b = 16; I = [np.arange(0, k, b) for k in n]; C = np.stack(np.meshgrid(*I, indexing="ij"), -1).reshape(-1, 3); C = C[np.concatenate([np.abs(dist(q, b * pas + .06)[0]) for q in np.array_split(lo + (C + b / 2) * pas, max(1, len(C) // 60000))]) < b * pas * .87 + .07]; ax = [lo[k] + np.arange(n[k]) * pas for k in range(3)]
    C = C[np.lexsort((C[:, 2] // 64, C[:, 1] // 64, C[:, 0] // 64))]
    def bloc(L):
        X, Y, Z, W = [], [], [], []
        for i, j, k in L:
            x, y, z = np.meshgrid(ax[0][i:i + b], ax[1][j:j + b], ax[2][k:k + b], indexing="ij"); W.append(x.shape); X.append(x.ravel()); Y.append(y.ravel()); Z.append(z.ravel())
        v = f(np.concatenate(X), np.concatenate(Y), np.concatenate(Z)); q = 0
        for (i, j, k), w in zip(L, W):
            m = w[0] * w[1] * w[2]; vol[i:i + b, j:j + b, k:k + b] = v[q:q + m].reshape(w); q += m
    with ThreadPoolExecutor(int(os.environ.get("FILS", 3))) as ex:
        list(ex.map(bloc, np.array_split(C, max(1, len(C) // 40))))
    v, t, _, _ = marching_cubes(vol, 0.0, spacing=(pas,) * 3, gradient_direction="descent"); v = v + lo; _, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(v), len(v))), directed=False); lt = lab[t[:, 0]]; nb = np.bincount(lt); t = t[lt == nb.argmax()]; ut, t = np.unique(t, return_inverse=True); t = t.reshape(-1, 3); v = v[ut].astype(F); eps = pas * .6
    v = v - gradient(f, v, eps) * f(*v.T)[:, None] * .9; o = make(nom, v, t.tolist(), mat, True)
    if len(t) > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / len(t); apply(o)
    return ombrer(o, f, eps)
