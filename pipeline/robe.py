"""Teryel's dress: a worn cotton gandoura, grown around her body as one sewn piece, belted, then dropped with Blender's cloth solver.

`python pipeline/robe.py [frames]` simulates and caches build/robe.npz; teryel.py loads it.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
import corps, visage
from champ import ss, noise as bruit

CACHE = os.path.join(ROOT, "build/robe.npz")
WAIST, HEM, CUFF = 1.075, .165, .40                  # heights; cuff: how far down the forearm


def tri_mesh(name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def verts(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)


def soutien(bones, yeux):
    """What cloth and hair rest on: body and bust, as one closed-enough mesh."""
    P, f, *_ = corps.corps(bones)
    R, H, hf, _, hs = visage.tete(); H = H + yeux
    k = (H[hf][:, :, 2] < 1.72).all(1); hf = hf[k]; u, i = np.unique(hf, return_inverse=True)
    return P, f, H[u], i.reshape(-1, 4)


def grow(bones, P, f, H):
    """Dress volume: body dilated, long narrow skirt from the hips down. Returned as an even quad mesh."""
    from corps import normals
    step = .0125; lo, hi = np.array((-.50, -.36, .06)), np.array((.50, .36, 1.74))
    ax = [np.arange(a, b, step, dtype=np.float32) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); q = G.reshape(-1, 3)
    N = normals(P, f)
    n_arm = np.ones(len(P), bool)
    for s, n in ((1, "L"), (-1, "R")):                                   # bare from mid forearm
        a, b = (np.array(bones["fore" + n][j], np.float32) for j in (0, 1)); d = b - a; t = ((P - a) @ d) / (d @ d)
        n_arm &= ~((t > CUFF) & (P[:, 0] * s > .20))
    keep = n_arm & (P[:, 2] > .85)
    d, i = cKDTree(P[keep]).query(q, workers=-1); sg = ((q - P[keep][i]) * N[keep][i]).sum(1); d = np.where((sg < 0) & (d < .12), -d, d)
    arm = np.abs(q[:, 0]) > .215 - .05 * ss(q[:, 2], 1.40, 1.55)
    pad = np.where(arm, .020 + .020 * ss(1.52 - q[:, 2], 0, .42), np.interp(q[:, 2], [.95, 1.075, 1.25, 1.45, 1.60], [.034, .026, .032, .024, .012]))
    d = d - pad
    db, _ = cKDTree(H).query(q, workers=-1); d = np.minimum(d, np.where(q[:, 2] > 1.52, db - .012, 9))
    z = q[:, 2]; rx, ry = .165 + (1.05 - z) * .125, .125 + (1.05 - z) * .145
    c = (np.hypot(q[:, 0] / rx, (q[:, 1] - .035 + (1.05 - z) * .010) / ry) - 1) * ry; c = np.maximum(c, z - 1.02)
    h = np.clip(.5 + .5 * (d - c) / .05, 0, 1); d = d * (1 - h) + c * h - .05 * h * (1 - h)
    D = gaussian_filter(d.reshape(G.shape[:3]), .8)
    D[[0, -1]] = D[:, [0, -1]] = 1; D[:, :, [0, -1]] = 1                    # closed, for the remesher
    v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3, gradient_direction="ascent"); v = v + lo
    print("volume", len(v))
    o = tri_mesh("robe", v, t)
    m = o.modifiers.new("r", "REMESH"); m.mode, m.voxel_size = "VOXEL", .0125; o = apply(o)
    m = o.modifiers.new("s", "SMOOTH"); m.iterations = 4; m.factor = .5
    return apply(o)


def tailler(o, bones):
    """Cut neckline, cuffs and hem, then lay out the cloth: (faces, corner uvs, pinned, belt)."""
    v = verts(o); f = np.array([list(p.vertices) for p in o.data.polygons if len(p.vertices) == 4], np.int32)
    c = v[f].mean(1); wob = bruit(c.astype(np.float32), 16, 3, 2)
    out = (np.hypot(c[:, 0] / .104, (c[:, 1] + .030) / .108) < 1) & (c[:, 2] > 1.50) & ((c[:, 2] > 1.612) | (c[:, 1] > -.02)) | (c[:, 2] > 1.665)
    out |= c[:, 2] < HEM + wob * .012
    T = np.zeros(len(v), np.float32); side = np.zeros(len(v), np.int8); L = np.zeros(len(v), np.float32); TH = np.zeros(len(v), np.float32)
    for s, n in ((1, "L"), (-1, "R")):
        S0, E, W = (np.array(q, np.float32) for q in (bones["arm" + n][0], bones["fore" + n][0], bones["fore" + n][1]))
        tf = ((c - E) @ (W - E)) / ((W - E) @ (W - E)); out |= (tf > CUFF - .03) & (c[:, 0] * s > .20) & (c[:, 2] > .85)
        da, ta = corps.seg(v, S0, E); db, tb = corps.seg(v, E, W)
        m = (v[:, 0] * s > .170) & (v[:, 2] > .99) & ((v[:, 2] > 1.20) | (np.minimum(da, db) < .072) & (v[:, 0] * s > .212)) & (ta > .06) & (np.abs(v[:, 0]) > .200 - .035 * ss(v[:, 2], 1.40, 1.56)); side[m] = s
        l1, l2 = np.linalg.norm(E - S0), np.linalg.norm(W - E); al = np.where(tb > 0, l1 + tb * l2, np.minimum(ta, 1) * l1); L[m] = (l1 + (CUFF - .03) * l2 - al)[m]
        ax = np.where((tb > 0)[:, None], E + np.clip(tb, 0, 1)[:, None] * (W - E), S0 + np.clip(ta, 0, 1)[:, None] * (E - S0)); r = v - ax; TH[m] = np.arctan2(r[:, 1], r[:, 0] * s)[m]
    f = f[~out]; u, i = np.unique(f, return_inverse=True); f = i.reshape(-1, 4); v, side, L, TH = v[u], side[u], L[u], TH[u]
    ang = np.arctan2(v[:, 0], -(v[:, 1] - .035)) / math.tau + .5
    sl = (side[f] != 0).sum(1) >= 3
    U = np.where(sl[:, None], .1 + (TH[f] / math.tau + .5) * .42, ang[f]); V = np.where(sl[:, None], .015 + L[f] / 1.52, (v[f][:, :, 2] - HEM) / 1.52)
    per = np.where(sl, .42, 1.0)[:, None]; U = U - per * np.round((U - U[:, :1]) / per)
    # cloth is wider than the body: pleats give it that extra length before it falls
    from corps import normals
    N = normals(v, f); z = v[:, 2]; a = ang * math.tau; k = side == 0; w = bruit(v, 5, 9) * 4
    pl = np.where(k, np.sin(a * 17 + w) * np.interp(z, [.15, .8, 1.02, 1.12, 1.45, 1.62], [.020, .017, .013, .011, .010, .004]) + np.sin(a * 7 + w * 2) * np.interp(z, [.15, 1.0, 1.1], [.016, .006, .004]), np.sin(TH * 6 + w) * .008)
    v = v + N * pl[:, None].astype(np.float32)
    rim = np.hypot(v[:, 0] / .104, (v[:, 1] + .030) / .108)
    return v, f, np.stack([U, V], -1).astype(np.float32), (rim < 1.22) & (z > 1.585), np.exp(-((z - WAIST) / .035) ** 2) * k, side


def simuler(bones, yeux, frames=44):
    reset()
    P, f, H, hf = soutien(bones, yeux)
    for n, a, b in (("corps", P, f), ("buste", H, hf)):
        o = tri_mesh(n, a, b); o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .004; o.collision.cloth_friction = 9
    g = grow(bones, P, f, H); v, f, uv, pin, belt, side = tailler(g, bones); bpy.data.objects.remove(g)
    o = tri_mesh("robe", v, f)
    a = o.vertex_groups.new(name="col"); a.add(np.nonzero(pin)[0].tolist(), 1, "REPLACE")
    b = o.vertex_groups.new(name="ceinture")
    for i in np.nonzero(belt > .05)[0]:
        b.add([int(i)], float(belt[i]), "REPLACE")
    c = o.modifiers.new("t", "CLOTH"); s = c.settings
    s.quality, s.mass, s.air_damping = 6, .25, 1.2
    s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 4; s.bending_stiffness = .06
    s.tension_damping = s.compression_damping = 6
    s.vertex_group_mass, s.vertex_group_shrink, s.shrink_min, s.shrink_max = "col", "ceinture", 0, .42
    c.collision_settings.distance_min = .004; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = False
    c.point_cache.frame_end = frames; sc = bpy.context.scene; sc.frame_end = frames
    for fr in range(1, frames + 1):
        sc.frame_set(fr)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    w = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", w); w = w.reshape(-1, 3)
    np.savez_compressed(CACHE, v=w, f=f, uv=uv, side=side)
    print("robe", len(w), w.min(0), w.max(0), "moved", np.abs(w - v).max())


if __name__ == "__main__":
    import teryel
    simuler(teryel.BONES, teryel.YEUX, int(sys.argv[1]) if len(sys.argv) > 1 else 44)
