"""Teryel's face: sculpt and paint, on top of the CC0 anatomical head from Blender's "Human Base Meshes".

Frame used here: origin between the eyes, x to her left, -y forward, z up, metres.
`python pipeline/visage.py` paints the textures; `geometrie()` returns the meshes for teryel.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from champ import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "game/assets/textures/")
BASE = os.path.join(ROOT, "pipeline/base/humain_cc0.npz")
EYE, REYE = np.array([.0323, 0, 0], F), .0120
MOUTH = -.0725
HINGE = np.array([0, .058, -.030], F)                # jaw joint
BAG, SOCKETS = (7,), (5, 6)
A = lambda *a: np.array(a, F)


# ---------------------------------------------------------------- sculpt
def subdivide(v, f, uv, fs):
    import bpy
    me = bpy.data.meshes.new("t"); me.from_pydata(v.tolist(), [], f.tolist())
    l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv.astype(F).ravel())
    a = me.attributes.new("fs", "INT", "FACE"); a.data.foreach_set("value", fs.astype(np.int32))
    o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; m.boundary_smooth = "PRESERVE_CORNERS"
    dg = bpy.context.evaluated_depsgraph_get()
    e = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    V = np.empty(len(e.vertices) * 3, F); e.vertices.foreach_get("co", V)
    L = np.empty(len(e.loops), np.int32); e.loops.foreach_get("vertex_index", L)
    U = np.empty(len(e.loops) * 2, F); e.uv_layers[0].data.foreach_get("uv", U)
    S = np.empty(len(e.polygons), np.int32); e.attributes["fs"].data.foreach_get("value", S)
    bpy.data.objects.remove(o)
    return V.reshape(-1, 3), L.reshape(-1, 4), U.reshape(-1, 4, 2), S


def normals(v, f):
    a = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    n = np.zeros_like(v)
    for k in range(4):
        np.add.at(n, f[:, k], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def vmask(n, f, fs, ids):
    m = np.zeros(n, bool); m[f[np.isin(fs, ids)].ravel()] = True
    return m


def sculpt(R, f, fs):
    """Rest anatomy to Teryel: age, hunger, something not quite human in the proportions."""
    p = R.copy(); X = np.abs(R[:, 0]); s = np.where(R[:, 0] < 0, -1, 1)
    inner = vmask(len(R), f, fs, BAG + SOCKETS)
    N = normals(R, f)
    D = np.zeros_like(p)

    def push(c, r, d, sym=True, k=1.0):               # move flesh; mirrored on both sides
        q = np.stack([(X if sym else R[:, 0]) - c[0], R[:, 1] - c[1], R[:, 2] - c[2]], 1) / np.asarray(r, F)
        w = np.exp(-(q * q).sum(1) * 1.2) * k
        D[:, 0] += w * d[0] * (s if sym else 1) * 1e-3; D[:, 1] += w * d[1] * 1e-3; D[:, 2] += w * d[2] * 1e-3

    # skull shows through: temples, cheeks, sockets
    push((.066, .020, .028), (.016, .030, .026), (-6.5, 1, 0))
    push((.056, .012, -.052), (.017, .026, .020), (-9.0, 3.5, 0))
    push((.040, -.004, -.052), (.012, .016, .016), (-1.5, 4.0, 0))
    push((.054, -.002, -.024), (.016, .014, .009), (2.2, -2.2, 1.0))
    push((.020, -.014, .014), (.010, .010, .008), (0, 5.0, 0))
    push((.040, -.010, .015), (.013, .012, .007), (-1, 4.0, -1.0))
    push((.018, -.016, -.012), (.009, .010, .007), (0, 4.0, 0))
    push((.034, -.012, -.0195), (.013, .010, .0045), (0, -1.8, -1.2))
    push((.036, -.010, -.028), (.014, .012, .005), (0, 2.8, 0))
    push((.030, -.016, .026), (.020, .012, .007), (0, -.6, -2.4))              # drooping brow
    push((.048, -.004, .022), (.010, .012, .010), (0, 0, -3.0))
    # hooked nose, long upper lip, thin sucked-in mouth
    push((0, -.028, -.010), (.007, .020, .008), (0, -3.4, 0), False)
    push((0, -.043, -.036), (.010, .014, .010), (0, -2.5, -5.0), False)
    push((.013, -.024, -.040), (.006, .012, .008), (-1.6, 1.2, 1.2))
    push((0, -.026, -.058), (.026, .016, .010), (0, 3.4, 0), False)
    push((0, -.030, -.066), (.030, .012, .0045), (0, 2.6, 1.2), False)
    push((0, -.028, -.079), (.030, .012, .0045), (0, 2.6, -1.4), False)
    push((.026, -.018, -.0735), (.008, .012, .007), (1.5, 1.5, -2.6))
    push((0, -.016, -.106), (.014, .016, .012), (0, -4.0, -4.5), False)          # long pointed chin
    push((0, -.020, -.092), (.022, .012, .006), (0, 2.5, 0), False)
    push((.036, .004, -.104), (.013, .018, .012), (1.8, -1.0, -4.0))              # jowls
    push((.079, .080, -.040), (.012, .02, .014), (1.0, 0, -7.0))                 # stretched ear lobes
    # eyelids pulled wide: she never blinks
    push((.0315, -.0125, .0052), (.013, .008, .0035), (0, .6, 2.3))
    push((.0315, -.0125, -.0056), (.013, .008, .0035), (0, .6, -1.3))
    p += D
    p[:, 0] *= 1 - .11 * ss(-R[:, 2], .0, .09) * (1 - ss(R[:, 1], .03, .09))
    p[:, 2] -= .010 * ss(-R[:, 2], .035, .10) * (1 - ss(-R[:, 2], .13, .19))       # lower face too long
    p += N * (noise(R, 26, 3) * .0011 + noise(R, 70, 5) * .00035)[:, None] * (~inner)[:, None]
    # neck: starved, pushed forward, tendons and windpipe
    low = np.maximum(ss(R[:, 1], .015, .07) * ss(-R[:, 2], .03, .09), ss(-R[:, 2], .122, .135))
    back = np.interp(-R[:, 2], [.04, .07, .116, .19, .26], [0, .008, .036, .084, .112]).astype(F)
    ax = np.interp(-R[:, 2], [.06, .116, .19, .26], [.075, .082, .108, .12]).astype(F)
    q = np.stack([R[:, 0], (R[:, 1] - ax) * .92], 1); r = np.linalg.norm(q, axis=1) + 1e-6
    an = np.arctan2(np.abs(q[:, 0]), -q[:, 1])                                    # 0 at the throat
    lim = np.interp(-R[:, 2], [.05, .10, .14, .172, .195, .215, .26], [.076, .051, .0415, .045, .066, .115, .30]).astype(F)
    bands = np.exp(-((an - .62) / .16) ** 2) * .0062 + np.exp(-((an - .13) / .10) ** 2) * .0035 + np.exp(-((an - 1.35) / .25) ** 2) * .003
    bands -= np.exp(-((an - .36) / .12) ** 2) * .0040 + np.exp(-((an - .95) / .15) ** 2) * .0035
    tgt = np.minimum(r, lim) + bands * ss(-R[:, 2], .10, .14) * (1 - ss(-R[:, 2], .185, .21))
    k = (tgt / r - 1) * ss(-R[:, 2], .085, .135) * low
    p[:, 0] += R[:, 0] * k; p[:, 1] += (R[:, 1] - ax) * k + back * low
    # collarbones stand out over hollow pits
    X2 = np.abs(p[:, 0]); fr = (1 - ss(R[:, 1], .085, .12)) * ss(-R[:, 2], .17, .19)
    d, t, _ = path(np.stack([X2, R[:, 2]], 1), [(.012, -.212), (.045, -.206), (.085, -.196), (.135, -.194)])
    lift = np.exp(-(d / .0065) ** 2) * 7.5 - np.exp(-(np.hypot((X2 - .055) / .034, (R[:, 2] + .186) / .011)) ** 2) * 9 - np.exp(-(np.hypot(X2 / .010, (R[:, 2] + .206) / .012)) ** 2) * 6
    p[:, 1] -= lift * fr * 1e-3 * .8; p[:, 2] += np.exp(-(d / .0065) ** 2) * fr * .003
    # keep the lids on the eyeballs
    for sg in (-1, 1):
        c = EYE * A(sg, 1, 1); d = p - c; l = np.linalg.norm(d, axis=1); l0 = np.linalg.norm(R - c, axis=1)
        m = (l0 < .020) & (l0 > REYE * .97) & (l < REYE + .0004)
        p[m] = c + d[m] / l[m][:, None] * (REYE + .0004)
    return p


STROKES = [  # front-view polyline (|x|, z), width mm, depth mm, side bulge
    ([(.0185, -.034), (.0255, -.046), (.0315, -.060), (.0345, -.076)], 1.7, 2.6, .9),        # nasolabial
    ([(.0275, -.0745), (.0305, -.086), (.0305, -.100)], 1.4, 2.0, .6),                       # marionette
    ([(.0165, -.006), (.0225, -.0165), (.0330, -.0215), (.0440, -.0165)], 1.1, 1.3, .5),       # eye bag
    ([(.0270, -.0265), (.0390, -.0310), (.0500, -.0270)], 1.1, .9, .3),
    ([(.0140, .0065), (.0220, .0128), (.0330, .0142), (.0440, .0085)], .9, 1.3, .4),           # lid fold
    ([(.0065, .012), (.0080, .024), (.0068, .038)], 1.2, 1.7, .6), ([(.0130, .018), (.0145, .029), (.0130, .040)], 1.0, 1.0, .4),   # frown
    ([(-.006, .0010), (.0, -.0005), (.006, .0010)], .8, .9, .3), ([(-.007, .0055), (.0, .0040), (.007, .0055)], .8, .8, .2),
    ([(-.017, -.0935), (0, -.0900), (.017, -.0935)], 1.6, 1.8, .4),                             # chin fold
    ([(.0400, -.055), (.0440, -.070), (.0420, -.088)], 1.3, 1.1, .3), ([(.0480, -.050), (.0530, -.066), (.0520, -.083)], 1.3, .8, .3)]


def relief(R, fine=True):
    """Height of the skin in millimetres over the sculpt: (folds the mesh can carry, detail for the normal map)."""
    X, Y, Z = np.abs(R[:, 0]), R[:, 1], R[:, 2]
    front = 1 - ss(Y, .055, .085)
    P2 = np.stack([X, Z], 1) + np.stack([noise(R, 62, 8), noise(R, 62, 9)], 1) * .0013
    brk = lambda f, s, a=-.35, b=.45: ss(noise(R, f, s, 2), a, b)          # folds fade in and out along their length
    big = np.zeros(len(R), F)
    for pts, w, d, b in STROKES:
        dist, t, _ = path(P2, pts)
        w = w * 1e-3; g = np.sin(np.clip(t * .86 + .10, 0, 1) * np.pi) ** .6
        big += (-d * np.exp(-(dist / w) ** 2) + b * np.exp(-((dist - 2.4 * w) / (1.4 * w)) ** 2)) * g * front
    # forehead: furrows that rise over the brows
    fore = ss(Z, .032, .046) * (1 - ss(Z, .082, .100)) * (1 - ss(X, .046, .064))
    u = Z - .0055 * np.exp(-((X - .030) / .018) ** 2) + noise(R, (34, 34, 26), 11, 2) * .0036
    big += creases(u, .0092, .24, 1) * fore * 1.30 * (.25 + .75 * brk((34, 30, 90), 12))
    # crow's feet
    ex, ez = X - .0405, Z - .0005; r = np.hypot(ex, ez); th = np.arctan2(ez, ex)
    crow = ss(r, .006, .011) * (1 - ss(r, .024, .040)) * (1 - ss(np.abs(th + .1), .75, 1.15)) * front
    big += creases(th + noise(R, 70, 13) * .13, .30, .26, 2) * crow * .85 * brk(95, 15)
    # neck rings
    nk = ss(-Z, .118, .132)
    big += creases(Z + noise(R, (24, 24, 14), 14, 2) * .0060, .0150, .18, 3) * nk * 1.2 * brk((26, 26, 80), 16)
    if not fine:
        return big, None
    h = np.zeros(len(R), F)
    face = front * (1 - nk)
    e = np.hypot((X - .0323) / 1.25, Z)
    n1 = noise(R, 230, 21)
    # crepe under the eyes and on the lids: thin arcs around the eyeball
    lid = ss(e, .0085, .011) * (1 - ss(e, .022, .031)) * (Y < .02)
    h += creases(e + noise(R, 90, 22, 2) * .0015, .0015, .36, 4) * lid * .24 * brk(170, 35)
    # purse-string lines around the mouth
    mx, mz = R[:, 0], Z - MOUTH; rho = np.hypot(mx / 1.75, mz); ph = np.arctan2(mz * 1.75, mx)
    pur = ss(rho, .0040, .0075) * (1 - ss(rho, .015, .024)) * front * (np.abs(mz) < .03)
    h += creases(ph + noise(R, 110, 23, 2) * .12, .200, .22, 5) * pur * .72 * brk(120, 24) + creases(ph + noise(R, 130, 33, 2) * .10, .088, .30, 15) * pur * .22 * brk(150, 36)
    lips = (1 - ss(rho, .0055, .0085)) * front
    h += creases(mx + noise(R, 260, 25) * .0006, .00135, .34, 6) * lips * .30
    # slack skin: two crossing families that follow the pull of gravity
    a1 = X * .80 + Z * .60 + noise(R, 48, 26, 3) * .0042; a2 = X * .45 - Z * .89 + noise(R, 48, 27, 3) * .0042
    chk = face * ss(X, .020, .036) * (1 - lid)
    h += (creases(a1, .0027, .30, 7) * brk(85, 28, -.2, .6) + creases(a2, .0033, .28, 8) * brk(85, 29, -.2, .6)) * chk * .20
    h += creases(X * .97 + Z * .25 + noise(R, 40, 37, 2) * .0045, .0095, .15, 17) * chk * .38 * brk((60, 60, 26), 38, .0, .6)
    h += (creases(u + noise(R, 90, 39, 2) * .0015, .0026, .30, 9) * .16 * brk(80, 40) + creases(R[:, 0] + noise(R, 60, 30, 2) * .006, .0060, .2, 10) * .14 * brk(60, 42)) * fore
    h += (creases(Z * .9 + R[:, 0] * .3 + noise(R, 60, 31, 3) * .006, .0028, .3, 11) + creases(R[:, 0] - Z * .4 + noise(R, 60, 32, 3) * .006, .0034, .3, 12)) * nk * .22
    # the skin itself: cell pattern stretched by the folds, pores, small bumps
    f1, f2, _ = cells(R, (1100, 1100, 1350), 1); h -= np.exp(-((f2 - f1) / .20) ** 2) * .050
    f1, f2, _ = cells(R, (520, 520, 600), 5); h -= np.exp(-((f2 - f1) / .16) ** 2) * .055
    por = face * np.clip(np.exp(-(X / .030) ** 2) * ss(-Z, -.005, .02) * (1 - ss(-Z, .046, .060)) + .35 + .25 * fore, 0, 1) * (1 - lips)
    f1, _, i = cells(R, 720, 9); h -= np.exp(-(f1 / .24) ** 2) * .13 * por * (i > .25)
    f1, _, i = cells(R, 210, 13); h += np.exp(-(f1 / .30) ** 2) * .20 * (i > .86) * (1 - lips)
    h += noise(R, 420, 34, 3) * .045
    # veins under parchment skin
    v = 1 - np.abs(noise(R, (62, 62, 42), 41, 2)); h += ss(v, .90, .985) * veins(X, Y, Z) * .30
    return big, h


def veins(X, Y, Z):
    return np.clip(np.exp(-(((X - .058) / .020) ** 2 + ((Z - .035) / .030) ** 2)) + ss(-Z, .125, .15) * .8 + .35 * ss(Z, .04, .07), 0, 1).astype(F)


def tattoo(R):
    """Faded facial tattoos of old Amazigh women: chin line, brow cross, cheek dots."""
    q = np.stack([R[:, 0], R[:, 2]], 1) + np.stack([noise(R, 500, 51), noise(R, 500, 52)], 1) * .00016
    m = np.zeros(len(R), F); w = .00062
    def line(*pts, k=1.0):
        d, _, _ = path(q, pts); m[:] = np.maximum(m, (1 - ss(d, w * k, w * k + .0007)))
    def dot(x, z, r=.0011):
        m[:] = np.maximum(m, 1 - ss(np.hypot(q[:, 0] - x, q[:, 1] - z), r, r + .0006))
    line((0, -.0845), (0, -.1165), k=1.25)
    for z in (-.0925, -.0985, -.1045):
        line((-.0052, z + .0032), (0, z), (.0052, z + .0032))
    for s in (-1, 1):
        line((s * .0088, -.0870), (s * .0088, -.1090)); dot(s * .0045, -.1115); dot(s * .0128, -.0905); dot(s * .0128, -.0970); dot(s * .0128, -.1035)
        dot(s * .0520, -.0335); dot(s * .0480, -.0365); dot(s * .0560, -.0365); dot(s * .0520, -.0395)
    line((0, .0215), (0, .0345)); line((-.0058, .0280), (.0058, .0280))
    for x, z in ((-.0040, .0320), (.0040, .0320), (-.0040, .0240), (.0040, .0240)):
        dot(x, z, .0008)
    return m * (1 - ss(R[:, 1], .03, .05))


def peindre(n):
    R, P, f, uv, fs = tete()
    lab = np.stack([vmask(len(R), f, fs, BAG), vmask(len(R), f, fs, SOCKETS), vmask(len(R), f, fs, (3, 4))], 1).astype(F)
    c = Peau(uv, f, R, P, n, lab)
    r = c.rest; bag, sock, ear = c.extra.T
    X, Y, Z = np.abs(r[:, 0]), r[:, 1], r[:, 2]
    big, h = relief(r)
    h *= (1 - bag * .8) * (1 - sock)
    front = 1 - ss(Y, .055, .085); nk = ss(-Z, .118, .135)
    cav, cav2 = c.cavity(h, .5), c.cavity(big + h, 2.2)
    e = np.hypot((X - .0323) / 1.18, Z + .001); ball = np.linalg.norm(np.stack([X, Y, Z], 1) - EYE, axis=1)
    mx, mz = r[:, 0], Z - MOUTH; rho = np.hypot(mx / 1.75, mz)
    n1, n2, n3, n4 = noise(r, 34, 61, 4), noise(r, 95, 62, 4), noise(r, 300, 63, 3), noise(r, 15, 64, 2)

    col = np.broadcast_to(A(.265, .200, .148), (len(r), 3)).copy()
    mix(col, .5 + .6 * n1, (.190, .155, .122)); mix(col, ss(n2, .1, .9) * .55, (.330, .240, .165)); mix(col, ss(n4, -.1, .7) * .6, (.150, .130, .112))
    red = np.exp(-((X / .017) ** 2 + ((Z + .034) / .017) ** 2)) + .75 * np.exp(-(((X - .050) / .017) ** 2 + ((Z + .034) / .013) ** 2)) + .8 * ear
    mix(col, red * (.55 + .5 * n2), (.300, .115, .075))
    f1, f2, _ = cells(r, (260, 260, 200), 70)
    mix(col, ss(1 - np.abs(noise(r, 230, 71, 3)), .93, .99) * np.clip(red, 0, 1) * .6, (.26, .045, .035))              # broken capillaries
    vn = ss(1 - np.abs(noise(r, (62, 62, 42), 41, 2)), .84, .97) * veins(X, Y, Z)
    mix(col, vn * .50, (.120, .125, .135))
    for fq, sd, th, st in ((85, 72, .80, .60), (190, 73, .84, .65), (420, 74, .86, .5)):                              # age spots
        f1, _, i = cells(r + (noise(r, 240, 75) * .0012)[:, None], fq, sd)
        mix(col, (1 - ss(f1, .10, .38)) * (i > th) * st * (.7 + .4 * n3), (.125, .070, .042))
    # hollow eyes: bruised, then smudged with kohl that ran
    mix(col, np.exp(-(np.maximum(e - .012, 0) / .0125) ** 2) * front * (.80 + .25 * n2), (.125, .066, .062))
    mix(col, np.exp(-(np.maximum(e - .0118, 0) / .0042) ** 2) * front * (.92 + .3 * n3), (.022, .015, .015))
    tr = np.maximum(np.exp(-((X - .030 - .003 * noise(r, (1, 1, 60), 81)) / .0042) ** 2), .8 * np.exp(-((X - .0195 - .002 * noise(r, (1, 1, 60), 83)) / .0024) ** 2))
    tr = tr * ss(-Z, .008, .015) * (1 - ss(-Z, .035, .078)) * front * np.clip(.55 + .9 * noise(r, (520, 200, 28), 82, 2), 0, 1)
    mix(col, np.clip(tr * 1.5, 0, .92), (.024, .017, .016))
    # cracked lips, dried black-red around and below
    lips = (1 - ss(rho, .0050, .0080)) * front * (np.abs(mz) < .02)
    mix(col, lips * .92, (.120, .040, .034)); mix(col, lips * ss(n3, .1, .7) * .7, (.250, .150, .115))
    st = np.exp(-(np.maximum(rho - .006, 0) / .0060) ** 2) * front * np.clip(.40 + .9 * n2, 0, 1)
    dr = np.exp(-((r[:, 0] - .004) / .017) ** 2) * ss(-Z, .074, .080) * (1 - ss(-Z, .105, .165)) * np.clip(-.15 + 1.5 * noise(r, (330, 100, 14), 84, 2), 0, 1) * (Y < .06)
    dry = np.clip(np.maximum(st * .85, dr), 0, 1)
    mix(col, np.clip(dry * 1.35, 0, .94), (.050, .012, .009))
    tt = tattoo(r) * np.clip(.80 + .35 * n2 + .25 * n3, 0, 1)
    mix(col, tt * .93, (.018, .036, .040))
    # scalp and neck
    scalp = np.maximum(ss(Z, .082, .100), ss(Y, .045, .075) * ss(Z, .0, .03)) * (1 - ear)
    f1, _, i = cells(r, 900, 90); mix(col, scalp * .45, (.150, .115, .095)); mix(col, scalp * np.exp(-(f1 / .22) ** 2) * .8, (.02, .016, .014))
    mix(col, nk * (.35 + .4 * n1), (.180, .130, .102))
    mix(col, np.clip(noise(r, 60, 91, 4) - .15, 0, 1) * .55, (.105, .078, .060))                                        # grime
    mix(col, np.clip(-cav2 * 1.05, 0, 1) * .80, (.075, .040, .030)); mix(col, np.clip(-cav * 7, 0, 1) * .55, (.090, .050, .038))
    col *= (1 + np.clip(cav * 3.2, -.35, .30))[:, None]
    # mouth and sockets
    deep = ss(Y, -.020, .045)
    mix(col, bag, (.115, .022, .020)); mix(col, bag * deep, (.022, .005, .005)); mix(col, bag * np.clip(n2, 0, 1) * .5, (.17, .055, .045))
    rim = np.exp(-(np.maximum(ball - .0126, 0) / .0010) ** 2) * front * (1 - sock)
    mix(col, rim * .85, (.200, .050, .042)); mix(col, sock, (.16, .04, .035))

    ro = .56 + .05 * n2 - .11 * np.exp(-((X / .024) ** 2)) * front * ss(-Z, -.07, .0) - .06 * red + np.clip(-cav * 2.2, 0, .18)
    ro = ro + .10 * dry + scalp * .10 + nk * .05
    ro = ro * (1 - lips * .30) - tr * .10
    ro = np.where(rim > .4, .12, ro); ro = ro * (1 - bag) + bag * (.20 + .08 * n3)
    occ = np.clip(1 + cav2 * .55, .25, 1) * (1 - .75 * bag * deep)
    nm = c.normal(h * 1e-3, 1.15)
    write(TEX + "peau_tete_albedo.webp", srgb(c.full(col)), 93)
    write(TEX + "peau_tete_normal.webp", nm * .5 + .5, 95)
    write(TEX + "peau_tete_orm.webp", c.full(np.stack([occ, np.clip(ro, .05, 1), np.zeros_like(occ)], 1)), 90, min(n, 2048))


# ---------------------------------------------------------------- eyes
def oeil(n=1024):
    """Azimuthal map of the eyeball: the centre is the pupil, the border 100 degrees away."""
    y, x = np.mgrid[0:n, 0:n].astype(F); x = (x + .5) / n * 2 - 1; y = (y + .5) / n * 2 - 1
    a = np.hypot(x, y).ravel() * 100; t = np.arctan2(y, x).ravel()
    p = np.stack([x.ravel(), y.ravel(), np.zeros(n * n, F)], 1)
    n1, n2 = noise(p, 3, 1, 4), noise(p, 14, 2, 4)
    col = np.broadcast_to(A(.50, .43, .33), (n * n, 3)).copy()
    mix(col, .5 + .5 * n1, (.42, .33, .23)); mix(col, ss(a, 34, 75) * .85, (.30, .085, .060))
    w = p + np.stack([n2, noise(p, 14, 3, 4), n2 * 0], 1) * .030
    ph = np.arctan2(w[:, 1], w[:, 0]); rad = np.hypot(w[:, 0], w[:, 1])
    for fq, sd, wd in ((3.2, 5, .035), (7.0, 6, .05), (13, 7, .07)):                     # vessels creep towards the iris
        q = np.stack([np.cos(ph) * fq, np.sin(ph) * fq, rad * 1.6], 1).astype(F)
        v = np.exp(-(noise(q, 1, sd, 2) / wd) ** 2) * ss(a, 29 + 6 * n1, 52)
        mix(col, v * .80, (.36, .030, .022))
    q = np.stack([np.cos(t) * 9, np.sin(t) * 9, a * .03], 1).astype(F)
    fib = noise(q, 1, 9, 3) * .6 + noise(q, (3, 3, 1), 10, 2) * .4
    ir = np.stack([.235 + .10 * fib, .260 + .11 * fib, .255 + .12 * fib], 1)
    mix(ir, np.exp(-((a - 12) / 4) ** 2) * .55, (.30, .22, .11)); mix(ir, ss(a, 20, 26) * .92, (.028, .034, .038))
    pup = 1 - ss(a + fib * .8, 6.2, 8.0); mix(ir, pup, (.030, .032, .036))
    mix(ir, (1 - ss(a, 2, 25)) * (.58 + .25 * n1), (.46, .50, .49))                         # cataract
    m = (1 - ss(a, 25.0, 28.5))[:, None]; col = col * (1 - m) + ir * m
    write(TEX + "oeil_albedo.webp", srgb(col).reshape(n, n, 3), 93)


def geo_oeil(nu=48, nv=40):
    v, uv = [], []
    for j in range(nv + 1):
        a = (j / nv) ** 1.25 * np.pi
        r = REYE + .0010 * max(0, 1 - (np.degrees(a) / 27) ** 2) ** .8                       # cornea
        for i in range(nu):
            t = i / nu * 2 * np.pi
            v.append((np.sin(a) * np.cos(t) * r, -np.cos(a) * r, np.sin(a) * np.sin(t) * r))
            k = min(np.degrees(a) / 100, 1) * .5
            uv.append((.5 + np.cos(t) * k, .5 + np.sin(t) * k))
    f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    return A(*v), f, A(*uv)


# ---------------------------------------------------------------- mesh, jaw, teeth
_T = None


def tete():
    """(rest, sculpted, faces, uv per corner, face sets) at the density used in game."""
    global _T
    if _T is None:
        d = np.load(BASE)
        v, f, uv, fs = subdivide(d["tete_v"], d["tete_f"], d["tete_uv"].reshape(-1, 4, 2), d["tete_fs"])
        p = sculpt(v, f, fs)
        inner = vmask(len(v), f, fs, BAG + SOCKETS)
        big, _ = relief(v, False)
        p += normals(p, f) * (big * 1e-3 * ~inner)[:, None]
        k = (v[f][:, :, 2] > -.252).all(1)                                                    # the rest stays under the dress
        f, uv, fs = f[k], uv[k], fs[k]
        u, i = np.unique(f, return_inverse=True)
        _T = v[u], p[u], i.reshape(-1, 4), uv, fs
    return _T


def machoire(R, f, fs):
    """Jaw weight of every vertex, relaxed over the surface between the parts that must and must not move."""
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import cg
    n = len(R); X, Y, Z = np.abs(R[:, 0]), R[:, 1], R[:, 2]
    bag = vmask(n, f, fs, BAG); low = vmask(n, f, fs, (24,)); top = vmask(n, f, fs, (33, 9, 10, 11, 3, 4, 5, 6))
    w = np.full(n, -1, F)
    w[top & ~low & ((Z > -.047) | (X < .0100))] = 0
    w[(Z < -.150) | (Y > .085)] = 0
    w[low & ~top & (X < .0090) & (Y < .03)] = 1; w[low & (Z < -.092) & (X < .030) & (Y < .035) & (Z > -.122)] = 1
    w[bag & ~low & ~top & (Z < -.078) & (Y < .045)] = 1; w[bag & (Z > -.056)] = 0
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    M = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); M.data[:] = 1
    L = diags(np.asarray(M.sum(1)).ravel()) - M
    fr = w < 0; b = -L[fr][:, ~fr] @ w[~fr]
    x, _ = cg(L[fr][:, fr], b, rtol=1e-4, maxiter=1500)
    w[fr] = np.clip(x, 0, 1)
    return w


def levre(R, f, fs):
    """Upper lip weight, so that she can bare her teeth."""
    X, Y, Z = np.abs(R[:, 0]), R[:, 1], R[:, 2]
    top = vmask(len(R), f, fs, (33,)) & (Z > MOUTH - .002)
    return np.where(top, np.exp(-(X / .024) ** 4) * ss(-Z, .050, .064), 0).astype(F) * (Y < .02)


def dents():
    """Gums, tongue and what is left of her teeth. Returns [(v, faces, colour, jaw?)]."""
    d = np.load(BASE); v0, ls, lv, fs = d["dents_v"], d["dents_ls"], d["dents_lv"], d["dents_fs"]
    st = np.r_[0, np.cumsum(ls)]; rg = np.random.default_rng(5); out = []
    gone = {161, 174, 168, 180, 164, 178}
    def upper(q):
        return q[:, 2].mean() > 0
    for s in np.unique(fs):
        if s in gone or s == 157:
            continue
        ii = np.nonzero(fs == s)[0]; fc = [lv[st[i]:st[i + 1]] for i in ii]
        u, inv = np.unique(np.concatenate(fc), return_inverse=True); v = v0[u].copy()
        k = 0; faces = []
        for q in fc:
            faces.append(inv[k:k + len(q)].tolist()); k += len(q)
        tooth = s >= 158
        up = (s in (31, 93) or 159 <= s <= 164 or 173 <= s <= 178 or s in (171, 185)) if tooth or s in (31, 93) else False
        sg = 1 if up else -1
        n3 = noise(v, 260, int(s), 3)
        if tooth:
            c = v.mean(0); L = v[:, 2] * sg; t = 1 - (L - L.min()) / (L.max() - L.min())         # 1 at the biting edge
            front = c[1] < -.012
            v[:, :2] = c[:2] + (v[:, :2] - c[:2]) * (1.02 - (.12 + .22 * t) * front)[:, None]                 # worn into pegs, gaps between
            v[:, 2] -= sg * t * (rg.uniform(.001, .0050) if front else .0005)
            if front:
                v[:, 0] += t * rg.normal(0, .0011); v[:, 1] += t * rg.normal(-.0006, .0010)
            v += (noise(v, 420, int(s) + 9)[:, None]) * .00022
            col = np.broadcast_to(A(.43, .33, .17) * rg.uniform(.65, 1.05), (len(v), 3)).copy()
            mix(col, ss(1 - t, .35, .85) * (.8 + .3 * n3), (.085, .040, .022)); mix(col, ss(n3, .2, .8) * .7, (.10, .055, .030)); mix(col, ss(t, .85, 1) * .5, (.16, .10, .055))
        else:
            v += (noise(v, 180, 4)[:, None]) * .0007
            col = np.broadcast_to(A(.135, .035, .032), (len(v), 3)).copy()
            mix(col, .5 + .6 * n3, (.075, .018, .020)); mix(col, ss(np.abs(v[:, 2]), .004, .009) * 0, (0, 0, 0))
        v += A(0, -.0010, -.0042) if up else A(0, .0022, .0012)
        out.append((v * .93 + A(0, .0130, MOUTH), faces, col, not up, "dent" if tooth else "gencive"))
    # tongue
    nu, nv = 28, 30; v, fc = [], []
    for j in range(nv + 1):
        t = j / nv; y = .052 - .066 * t; w = .0185 * np.sqrt(max(0, 1 - max(0, (t - .55) / .45) ** 2.4)) + 1e-4; h = .0085 * (1 - .45 * t) * min(1, w / .008)
        z = -.0085 + .006 * np.sin(t * 2.6) - .003 * t
        for i in range(nu):
            a = i / nu * 2 * np.pi
            v.append((np.cos(a) * w, y, z + np.sin(a) * h - .0022 * np.exp(-(np.cos(a) / .16) ** 2) * (np.sin(a) > 0)))
    fc = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)] + [tuple(range(nv * nu, (nv + 1) * nu))]
    v = A(*v); v += (noise(v, 340, 3, 2) * .0005)[:, None]
    col = np.broadcast_to(A(.150, .040, .040), v.shape).copy(); mix(col, .5 + .6 * noise(v, 210, 8, 3), (.075, .028, .030)); mix(col, ss(v[:, 1], .0, .05), (.03, .008, .008))
    out.append((v * A(.95, 1, 1) + A(0, 0, MOUTH - .004), fc, col, True, "gencive"))
    return out


if __name__ == "__main__":
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
    peindre(n); oeil()
