"""Teryel, the ogress, inside Unreal. Two halves in one file:

python unreal/scripts/build_teryel.py            outside the editor: splits teryel_v3.glb (mesh, bracelets, one file per movement), converts the textures, finds when feet and hands touch the ground -> build/unreal/teryel/
build_teryel.run(["import_", ...])               inside the editor. steps: import_, matieres, cheveux, sons, blueprint, essai (default: all). Needs the editor in English (-culture=en)

Can be run again at any time: a file that has not changed is not imported twice, assets are updated in place.
"""
import hashlib, json, math, os, struct, sys
try:
    import unreal
except ImportError:
    unreal = None
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
GAME, SRC = os.path.join(ROOT, "game/assets"), os.path.join(ROOT, "build/unreal/teryel")
DIR = "/Game/Teryel"
ANIM, TEX, MAT, SND, MESH, HAIR = (DIR + "/" + d for d in ("Mouvements", "Textures", "Matieres", "Sons", "Mesh", "Cheveux"))
SK, BRACELETS = MESH + "/SK_Teryel", MESH + "/SK_Teryel_Bracelets"

SKIN = ["teryel_tete", "teryel_main", "teryel_bras", "teryel_jambe"]
SETS = SKIN + ["teryel_bouche", "teryel_ongles", "teryel_parure", "teryel_robe", "teryel_fouta"]
S = 1.2                                                                      # Mehdi wants her taller and more imposing: scale of the whole body, hair and jewels included. Read by the other scripts
COMMON = ["argent_emaille", "argent_use", "corail"]                          # made by matieres.py


# ------------------------------------------------------------------ outside the editor
def fingerprint(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:16]


class Glb:
    TYPES = {5126: ("f4", 4), 5121: ("u1", 1), 5123: ("u2", 2), 5125: ("u4", 4)}; WIDTH = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)

    def __init__(s, p):
        b = open(p, "rb").read(); n, = struct.unpack("<I", b[12:16]); s.j = json.loads(b[20:20 + n]); m, = struct.unpack("<I", b[20 + n:24 + n]); s.b = b[28 + n:28 + n + m]; s.nodes = s.j["nodes"]
        s.par = {c: i for i, q in enumerate(s.nodes) for c in q.get("children", [])}; s.joints = s.j["skins"][0]["joints"]

    def acc(s, i):
        import numpy as np
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; d, _ = s.TYPES[a["componentType"]]; n = s.WIDTH[a["type"]]
        return np.frombuffer(s.b, "<" + d, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)

    def nails(s):
        """The end of each finger, in the space of its last joint."""
        import numpy as np
        if not hasattr(s, "tips"):
            I, names, s.tips = s.acc(s.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float), [s.nodes[j]["name"] for j in s.joints], {}
            for q in s.j["meshes"][0]["primitives"]:
                a = q["attributes"]; v, j, w = (s.acc(a[k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")); k = j[np.arange(len(j)), w.argmax(1)]
                for b in [f + c for f in ("f02", "f12", "f22", "f32") for c in "LR"]:
                    m = k == names.index(b)
                    if m.any():
                        x = (I[names.index(b)] @ np.c_[v[m], np.ones(m.sum())].T).T[:, :3]; y = x[np.linalg.norm(x, axis=1).argmax()]
                        if b not in s.tips or np.linalg.norm(y) > np.linalg.norm(s.tips[b]):
                            s.tips[b] = y
        return s.tips

    def poses(s, anim, only):
        """World matrices of some bones on every frame, Blender axes, metres."""
        import numpy as np
        T = max(s.j["accessors"][q["input"]]["count"] for q in anim["samplers"]); L, W = {}, {}
        for c in anim["channels"]:
            x = s.acc(anim["samplers"][c["sampler"]]["output"]).astype(float); L.setdefault(c["target"]["node"], {})[c["target"]["path"]] = np.repeat(x[:1], T, 0) if len(x) != T else x

        def world(i):
            if i in W:
                return W[i]
            n, l = s.nodes[i], L.get(i, {}); r = l.get("rotation", np.tile(n.get("rotation", [0, 0, 0, 1]), (T, 1))); x, y, z, w = (r / np.linalg.norm(r, axis=1, keepdims=True)).T; M = np.zeros((T, 4, 4)); M[:, 3, 3] = 1
            M[:, :3, :3] = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
            M[:, :3, :3] *= np.array(n.get("scale", [1, 1, 1])); M[:, :3, 3] = l.get("translation", np.tile(n.get("translation", [0, 0, 0]), (T, 1))); W[i] = world(s.par[i]) @ M if i in s.par else M; return W[i]
        return {s.nodes[i]["name"]: AXES() @ world(i) for i in s.joints if s.nodes[i]["name"] in only}


def AXES():
    import numpy as np
    B = np.eye(4); B[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]; return B       # glTF -> Blender


def write_glb(path, J, blobs):
    """blobs: bytes of each bufferView, in order."""
    out = bytearray(); views = []
    for b in blobs:
        out += b"\0" * (-len(out) % 4); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b))); out += b
    out += b"\0" * (-len(out) % 4); J = dict(J, bufferViews=views, buffers=[dict(byteLength=len(out))]); js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    data = struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(out), 0x004E4942) + bytes(out)
    if not os.path.exists(path) or open(path, "rb").read() != data:
        open(path, "wb").write(data); return True


def subset(g, prims, m=None, stained=False):
    """glTF with only these primitives, and this movement (name, Geste)."""
    acc, blobs, new = [], [], {}
    def take(i):
        if i not in new:
            a = dict(g.j["accessors"][i]); v = g.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0); new[i] = len(acc); a["bufferView"] = len(blobs); blobs.append(g.b[o:o + v["byteLength"]]); acc.append(a)
        return new[i]
    def paint(p):
        import numpy as np
        x = stains(g.j["materials"][p["material"]]["name"], g.acc(p["attributes"]["POSITION"]).astype(float)); acc.append(dict(bufferView=len(blobs), componentType=5126, count=len(x), type="VEC4")); blobs.append(np.asarray(x, "<f4").tobytes()); return len(acc) - 1
    def outwards(p, d):
        """The eyes of the source file are inside out: their red back was seen through the front."""
        import numpy as np
        n, i = -g.acc(p["attributes"]["NORMAL"]).astype(float), g.acc(p["indices"]).reshape(-1, 3)[:, ::-1]
        acc.append(dict(bufferView=len(blobs), componentType=5126, count=len(n), type="VEC3")); blobs.append(np.asarray(n, "<f4").tobytes()); d["attributes"]["NORMAL"] = len(acc) - 1
        acc.append(dict(bufferView=len(blobs), componentType=5125, count=i.size, type="SCALAR")); blobs.append(np.asarray(i, "<u4").tobytes()); d["indices"] = len(acc) - 1
    mats = sorted({p["material"] for p in prims}); sk = g.j["skins"][0]
    J = dict(asset=g.j["asset"], scene=0, scenes=g.j["scenes"], nodes=g.nodes, materials=[g.j["materials"][m] for m in mats], skins=[dict(sk, inverseBindMatrices=take(sk["inverseBindMatrices"]))],
             meshes=[dict(name=g.j["meshes"][0]["name"], primitives=[dict(attributes=dict({k: take(i) for k, i in p["attributes"].items()}, **({"COLOR_0": paint(p)} if stained else {})), indices=take(p["indices"]), material=mats.index(p["material"])) for p in prims])], accessors=acc)
    for p, d in zip(prims, J["meshes"][0]["primitives"]):
        if stained and g.j["materials"][p["material"]]["name"] == "oeil":
            outwards(p, d)
    if m:
        import numpy as np
        def add(x, kind, **k):
            acc.append(dict(bufferView=len(blobs), componentType=5126, count=len(x), type=kind, **k)); blobs.append(np.asarray(x, "<f4").tobytes()); return len(acc) - 1
        name, q = m; t = np.arange(q.n) / 30; time = add(t, "SCALAR", min=[0.0], max=[float(t[-1])]); tr = q.tracks()
        J["animations"] = [dict(name=name, channels=[dict(sampler=k, target=dict(node=i, path=p)) for k, (i, p) in enumerate(tr)], samplers=[dict(input=time, output=add(v, dict(rotation="VEC4").get(p, "VEC3")), interpolation="LINEAR") for (i, p), v in tr.items()])]
    return J, blobs


def contacts(g, anim, m):
    """Seconds at which each foot and hand lands, how far the root goes, how far it turns."""
    import numpy as np
    B, inv = AXES(), g.acc(g.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); names = [g.nodes[j]["name"] for j in g.joints]
    W = g.poses(anim, {"root", "head", "footL", "footR", "handL", "handR", "f22L", "f22R"}); rest = {n: B @ np.linalg.inv(inv[names.index(n)]) for n in W}; out = {}
    height = lambda b, p: (W[b] @ (np.linalg.inv(rest[b]) @ np.array([*p, 1.0])))[:, 2]
    def land(z, up, down):
        ev, high = [], False
        for k, v in enumerate(z):
            if v > up:
                high = True
            elif v < down and high:
                ev.append(round(k / 30, 3)); high = False
        return ev
    for s, x in (("L", 1), ("R", -1)):
        out["foot" + s] = land(np.minimum(height("foot" + s, (x * .115, -.10, 0)), height("foot" + s, (x * .10, .05, 0))), .030, .018)
        out["hand" + s] = land(np.minimum(height("hand" + s, rest["hand" + s][:3, 3] - [0, 0, .10]), height("f22" + s, rest["f22" + s][:3, 3])), .12, .05)
    r, R = m.pos("root"), m.rot("root"); t = R[-1] @ R[0].T
    return dict(out, frames=len(r), start=[round(float(v), 4) for v in r[0]], travel=[round(float(v), 4) for v in r[-1] - r[0]], turn=round(float(np.degrees(np.arctan2(t[1, 0], t[0, 0]))), 1), head=[round(float(v), 3) for v in m.pos("head")[0]])


# ---- the movements, reworked before the import: a heavier build, a higher run, doors that are too low for her
BUILD = dict(chest=1.18, arm=.94, hand=1.08, shoulder=.030)                         # thicker back, longer arms and fingers, wider shoulders (metres each side). The head keeps its size: the face is not to be touched
# the openings of the house she meets, measured in the files (metres, Blender axes): lintel, width, middle of the floor on one side and on the other. goes: she enters; if not she only leans in and looks
DOORS = dict(salon=dict(lintel=2.06, width=.87, a=(-.92, 4.47), b=(-1.17, 4.47), goes=True), chambre=dict(lintel=2.04, width=.78, a=(-.92, 9.45), b=(-1.18, 9.45), goes=True), ancienne=dict(lintel=1.87, width=.90, a=(0, 10.96), b=(0, 11.64), goes=True),
             cuisine=dict(lintel=2.04, width=.80, a=(.92, 1.50), b=(1.29, 1.50), goes=False))
TOUCH = dict(frappe="R", colle_oreille="LR", passe_cachette="L", sous_lit="LR", ouvre_armoire="LR", main_porte="R", saisie="LR", tue="LR", quatre_pattes="LR", tissage="LR", tissage_vu="LR", mange="LR", berce="LR", tinte="LR", assise="LR", assise_leve="LR", bloquee="LR",
             traine="R", se_deplie="LR")                                     # hands that touch something: they stay where the movement had put them, the elbows bend more


def unit(v):
    import numpy as np
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def spin(ax, deg):
    """Rotations about ax (one, or one per frame), degrees (one per frame)."""
    import numpy as np
    from scipy.spatial.transform import Rotation as R
    deg = np.atleast_1d(np.asarray(deg, float)); return R.from_rotvec(np.broadcast_to(unit(np.asarray(ax, float)), (len(deg), 3)) * np.radians(deg)[:, None]).as_matrix()


class Geste:
    """One movement, all frames at once, changed joint by joint. World = Blender axes, metres, before S. times: other instants of the movement than its own frames."""

    def __init__(s, g, anim, times=None):
        import numpy as np
        from scipy.spatial.transform import Rotation as R
        s.g, s.id = g, {g.nodes[j]["name"]: j for j in g.joints}; ch = {}
        for c in anim["channels"]:
            q = anim["samplers"][c["sampler"]]; ch.setdefault(c["target"]["node"], {})[c["target"]["path"]] = (g.acc(q["input"])[:, 0].astype(float), g.acc(q["output"]).astype(float))
        last = max(t[-1] for c in ch.values() for t, _ in c.values()); s.T = np.arange(int(round(last * 30)) + 1) / 30 if times is None else np.asarray(times, float); s.n = len(s.T); s.t, s.r, s.k, s.W = {}, {}, {}, {}
        def read(i, p, d):
            if p not in ch.get(i, {}):
                return np.tile(np.array(g.nodes[i].get(p, d), float), (s.n, 1))
            t, v = ch[i][p]
            if p == "rotation":
                f = np.ones(len(v))
                for k in range(1, len(v)):
                    f[k] = f[k - 1] * (1 if v[k] @ v[k - 1] >= 0 else -1)
                v = v * f[:, None]
            return np.stack([np.interp(s.T, t, v[:, c]) for c in range(v.shape[1])], 1) if len(t) > 1 else np.tile(v[:1], (s.n, 1))
        i, todo = 0, [j for j in g.joints] + [g.par[j] for j in g.joints if j in g.par]
        for i in set(todo) | {g.par[j] for j in todo if j in g.par}:
            s.t[i], s.r[i], s.k[i] = read(i, "translation", [0, 0, 0]), R.from_quat(read(i, "rotation", [0, 0, 0, 1])).as_matrix(), read(i, "scale", [1, 1, 1])[:, 0].copy()

    def world(s, b):
        import numpy as np
        i = s.id[b] if isinstance(b, str) else b
        if i not in s.W:
            m = np.zeros((s.n, 4, 4)); m[:, 3, 3] = 1; m[:, :3, :3] = s.r[i] * s.k[i][:, None, None]; m[:, :3, 3] = s.t[i]; s.W[i] = (s.world(s.g.par[i]) if i in s.g.par else AXES()[None]) @ m
        return s.W[i]

    def pos(s, b):
        return s.world(b)[:, :3, 3]

    def rot(s, b):
        import numpy as np
        m = s.world(b)[:, :3, :3]; return m / np.cbrt(np.linalg.det(m))[:, None, None]

    def grow(s, b, k):
        s.k[s.id[b]] = s.k[s.id[b]] * k; s.W = {}

    def move(s, b, d):
        import numpy as np
        i = s.id[b]; s.t[i] = s.t[i] + np.einsum("nij,nj->ni", np.linalg.inv(s.world(s.g.par[i])[:, :3, :3]), np.broadcast_to(d, (s.n, 3))); s.W = {}

    def aim(s, b, R, w=None):
        """This world rotation, or only a part w of the way to it."""
        import numpy as np
        from scipy.spatial.transform import Rotation as Q
        if w is not None:
            a = s.rot(b); R = Q.from_rotvec(Q.from_matrix(R @ a.transpose(0, 2, 1)).as_rotvec() * np.broadcast_to(w, (s.n,))[:, None]).as_matrix() @ a
        i = s.id[b]; s.r[i] = s.rot(s.g.par[i]).transpose(0, 2, 1) @ R; s.W = {}

    def turn(s, b, ax, deg):
        import numpy as np
        s.aim(b, spin(ax, np.broadcast_to(np.asarray(deg, float), (s.n,))) @ s.rot(b))

    def reach(s, side, goal, w=1.0, elbow=None):
        """The hand goes to goal (part w of the way) by the shoulder and the elbow, and keeps its own direction. elbow: a point it turns towards. Returns what is missing, in metres."""
        import numpy as np
        a, b, e = "arm" + side, "fore" + side, "hand" + side; w = np.broadcast_to(np.asarray(w, float), (s.n,)); P, Q, H = s.pos(a), s.pos(b), s.pos(e); goal = H + (goal - H) * w[:, None]; keep = s.rot(e); u, v = np.linalg.norm(Q - P, axis=1), np.linalg.norm(H - Q, axis=1)
        D = np.clip(np.linalg.norm(goal - P, axis=1), abs(u - v) + .02, (u + v) * .995); now = np.degrees(np.arccos(np.clip(((P - Q) * (H - Q)).sum(1) / (u * v), -1, 1))); want = np.degrees(np.arccos(np.clip((u ** 2 + v ** 2 - D ** 2) / (2 * u * v), -1, 1)))
        s.turn(b, np.cross(P - Q, H - Q), want - now); x, y = unit(s.pos(e) - P), unit(goal - P); s.aim(a, spin(np.cross(x, y) + 1e-9, np.degrees(np.arctan2(np.linalg.norm(np.cross(x, y), axis=1), (x * y).sum(1)))) @ s.rot(a))
        if elbow is not None:
            d = unit(goal - P); x = s.pos(b) - P; y = np.broadcast_to(elbow, (s.n, 3)) - P; x, y = (q - (q * d).sum(1, keepdims=True) * d for q in (x, y)); s.aim(a, spin(d, np.degrees(np.arctan2((np.cross(x, y) * d).sum(1), (x * y).sum(1))) * w) @ s.rot(a))
        s.aim(e, keep); return np.linalg.norm(s.pos(e) - goal, axis=1)

    def build(s):
        across = unit(s.pos("armL") - s.pos("armR")); s.grow("chest", BUILD["chest"]); s.grow("neck", 1 / BUILD["chest"])
        for c, x in (("L", 1), ("R", -1)):
            s.move("arm" + c, across * x * BUILD["shoulder"]); s.grow("arm" + c, BUILD["arm"]); s.grow("hand" + c, BUILD["hand"])

    def claws(s, c):
        """Height of the lowest nail of a hand, frame by frame."""
        import numpy as np
        return np.min([(s.world(b) @ np.r_[v, 1.0])[:, 2] for b, v in s.g.nails().items() if b.endswith(c)], 0)

    def ground(s, c, gap=.004):
        """A hand whose nails would go into the floor is raised until it stands on them."""
        import numpy as np
        for _ in range(2):
            up = np.maximum(gap - s.claws(c), 0)
            if up.max() > .002:
                up = np.convolve(np.pad(np.maximum.reduce([up, np.r_[up[1:], up[-1]], np.r_[up[0], up[:-1]]]), 2, mode="edge"), [.1, .2, .4, .2, .1], "valid"); s.reach(c, s.pos("hand" + c) + up[:, None] * np.array([0, 0, 1.0]))

    def straighten(s, a):
        """Back raised by a degrees; the head keeps looking where it did."""
        k = s.rot("head"); s.turn("spine", (1, 0, 0), -.55 * a); s.turn("chest", (1, 0, 0), -.45 * a); s.turn("neck", (1, 0, 0), .55 * a); s.aim("head", k)

    def tracks(s):
        """What goes back in the file: (joint, path) -> values."""
        import numpy as np
        from scipy.spatial.transform import Rotation as R
        out = {}
        for b, i in s.id.items():
            if b != "root":
                q = R.from_matrix(s.r[i]).as_quat(); f = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) >= 0, 1, -1)]); out[i, "rotation"] = q * f[:, None]
                if np.ptp(s.k[i]) > 1e-6 or abs(s.k[i][0] - 1) > 1e-6:
                    out[i, "scale"] = np.repeat(s.k[i][:, None], 3, 1)
            out[i, "translation"] = s.t[i]
        i = s.id["root"]; out[i, "rotation"] = R.from_matrix(s.r[i]).as_quat(); return out


def rework(g, anim):
    """The delivered movement on the heavier body."""
    m, o = Geste(g, anim), Geste(g, anim); n = anim["name"]; m.build()
    if n == "course":                                                        # she towers over the player instead of diving
        m.straighten(14)
        for c in "LR":
            m.turn("arm" + c, (1, 0, 0), 6)
    for c in TOUCH.get(n, ""):
        m.aim("hand" + c, o.rot("hand" + c)); m.reach(c, o.pos("f10" + c) - (m.pos("f10" + c) - m.pos("hand" + c)))
    if n not in ("s_effondre", "descend_plafond"):                           # one has no body any more, the other hangs
        m.ground("L"); m.ground("R")
    return m


def ease(t, a, b):
    import numpy as np
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


class Skin:
    """A part of her surface, to know what would touch the walls."""

    def __init__(s, g, step=20):
        import numpy as np
        s.I, s.names, V, J, W = g.acc(g.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float), [g.nodes[j]["name"] for j in g.joints], [], [], []
        for q in g.j["meshes"][0]["primitives"]:
            a = q["attributes"]; w = g.acc(a["WEIGHTS_0"])[::step].astype(float); V.append(g.acc(a["POSITION"])[::step].astype(float)); J.append(g.acc(a["JOINTS_0"])[::step].astype(int)); W.append(w / w.sum(1, keepdims=True))
        s.V, s.J, s.W = map(np.concatenate, (V, J, W)); s.by = np.array(s.names)[s.J[np.arange(len(s.J)), s.W.argmax(1)]]
        R = np.linalg.inv(s.I)[:, :3, :3]; s.rest = {n: r / np.cbrt(np.linalg.det(r)) for n, r in zip(s.names, R)}

    def at(s, m, k=slice(None)):
        import numpy as np
        B = np.stack([m.world(b) for b in s.names], 1) @ s.I[None]; V = np.c_[s.V[k], np.ones(len(s.V[k]))]
        return sum(s.W[k][None, :, a, None] * np.einsum("tvij,vj->tvi", B[:, s.J[k][:, a], :3, :], V, optimize=True) for a in range(4))


def flat_hand(m, c, sk, w):
    """Hand laid open against a wall: fingers spread and slightly bent so that the nails touch, thumb out of the way."""
    import numpy as np
    x = 1 if c == "R" else -1; H = m.rot("hand" + c); each = lambda b, par: m.rot(par) @ (sk.rest[par].T @ sk.rest[b])
    for i in range(4):
        par = "hand" + c
        for j, bend in enumerate((-6, 22, 26)):
            b = "f%d%d%s" % (i, j, c); R = spin(H[:, :, 2] * x, np.full(m.n, bend)) @ (spin(H[:, :, 0] * x, np.full(m.n, (1.5 - i) * 9 * x)) if j == 0 else np.eye(3)) @ each(b, par); m.aim(b, R, w); par = b
    m.aim("t0" + c, spin(H[:, :, 1], np.full(m.n, 70.0 * x)) @ each("t0" + c, "hand" + c), w); m.aim("t1" + c, each("t1" + c, "t0" + c), w)


def doorway(g, sk, anim, d, hold):
    """passe_porte_basse remade for a real opening. The claws come first, on the far side of the lintel, then the face passes under it; the other hand takes the jamb.
    The back is as high as the lintel allows. hold: seconds bent under it, the head in the room, looking (0: a chase). An opening she does not enter: she leans in, then goes back.
    The wall starts one metre in front of the root (times S in the game)."""
    import numpy as np
    H, th, half = d["lintel"] / S, math.dist(d["a"], d["b"]) / S, d["width"] / 2 / S; far = -(1 + th); src, T, Z, X = 2.45, 5.4, np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
    end = T + hold if d["goes"] else 2 * src + hold; t = np.arange(int(round(end * 30)) + 1) / 30; after = t - hold if d["goes"] else 2 * src + hold - t
    tau = np.where(t < src, t, np.where(t < src + hold, src + .03 * np.sin((t - src) / max(hold, .01) * np.pi), after)); tau = np.clip(np.convolve(np.pad(tau, 4, mode="edge"), np.ones(9) / 9, "valid"), 0, T); m = Geste(g, anim, tau); m.build()
    # wider than the opening: she twists along her own spine, right shoulder up
    tw = -34 * ease(tau, .7, 1.5) * (1 - ease(tau, 3.3, 4.2)); head, neck = m.rot("head"), m.rot("neck"); m.turn("spine", unit(m.pos("neck") - m.pos("spine")), .35 * tw); m.turn("chest", unit(m.pos("neck") - m.pos("chest")), .65 * tw); m.aim("neck", neck); m.aim("head", head)
    # how far the back can be raised, image by image
    body = np.array([b in ("head", "neck", "chest", "spine", "clavL", "clavR", "armL") or (b.startswith("e_") and not b.endswith("R")) for b in sk.by]); save = dict(m.r); lo, hi = np.full(m.n, -14.0), np.full(m.n, 46.0)
    for _ in range(6):
        a = (lo + hi) / 2; m.r = dict(save); m.W = {}; m.straighten(a); p = sk.at(m, body); over = np.where((p[:, :, 1] < -.90) & (p[:, :, 1] > far - .10), p[:, :, 2], -9).max(1) > H - .05; hi, lo = np.where(over, a, hi), np.where(over, lo, a)
    a = lo * ease(tau, .8, 1.5) * (1 - ease(tau, 3.2, 3.9)); b = a.copy()
    for k in range(1, 9):
        b[k:] = np.minimum(b[k:], a[:-k]); b[:-k] = np.minimum(b[:-k], a[k:])
    w = np.hanning(15); m.r = dict(save); m.W = {}; m.straighten(np.convolve(np.pad(b, 7, mode="edge"), w / w.sum(), "valid"))
    # the face straight ahead, then by jerks, like a bird, while she waits
    jerk = lambda ts, v: sum(x * ease(t, src + u, src + u + .10) for u, x in zip(ts, v)) * (hold > 0) * (1 - ease(t, src + hold - .1, src + hold + .3)); yaw, roll = jerk((.15, .70, 1.40, 1.90), (-26, 40, -22, 8)), jerk((.40, 1.10, 1.90), (14, -26, 12))
    G, U = np.array([0, .201, .98]), np.array([0, .98, -.201]); R = spin(Z, yaw) @ spin(X, np.full(m.n, -4.0)) @ spin((0, 1, 0), roll); f, u = -R[:, :, 1], R[:, :, 2]; look = np.stack([np.cross(u, f), u, f], 2) @ np.stack([np.cross(U, G), U, G], 1).T
    m.aim("head", look, .92 * ease(tau, 1.0, 1.8) * (1 - ease(tau, 3.4, 4.2)))
    if hold:
        k = m.rot("head"); m.turn("chest", X, 1.6 * np.sin(t * 2 * np.pi / 2.4) * ease(t, src, src + .4) * (1 - ease(t, src + hold - .3, src + hold))); m.aim("head", k)
    grip = {}
    for c, x, E, F, near in (("R", -1, np.array([-min(.21, half - .11), far - .028, H - .030]), np.array([.22, .02, 1.0]), .20), ("L", 1, np.array([half - .012, far - .030, H * .60]), np.array([1.0, .03, .30]), .10)):
        at = lambda b: m.pos(b + c); sh = at("arm"); long = np.linalg.norm(at("fore") - sh, axis=1) + np.linalg.norm(at("hand") - at("fore"), axis=1); can = (np.linalg.norm(sh - E, axis=1) < .963 * long) & ((tau > 1.2) | (c == "R"))
        first = t[np.argmax(can)] if c == "R" else max(t[np.argmax(can)], grip["R"][0] + .55); last = t[np.where(can & (sh[:, 1] > far - (.42 if c == "R" else .30)))[0][-1]]; grip[c] = (round(float(first), 3), round(float(last), 3)); off = 1 - ease(t, last, last + .45)
        side = lambda q, n: np.stack([-x * n, unit(q), np.cross(-x * n, unit(q))], 1); flat = side(F, unit(np.array([0, 1.0, 0]) - unit(F)[1] * unit(F))); q = unit(np.array([0, -.97, .25]) if c == "R" else np.array([-.05, -1.0, .1])); n0 = np.array([0, .25, .97]) if c == "R" else X; into = side(q, unit(n0 - (n0 @ q) * q))
        u, v = ease(t, first - .58, first - .12) * off, ease(t, first - .25, first) * off; past = ease(-sh[:, 1], -far - .75, -far - .25)[:, None]
        elbow = (np.array([-half - .05, -.6, H - .8]) * (1 - past) + (sh + np.array([-.30, -.22, -.9])) * past) if c == "R" else np.array([half - .22, -.75, H * .42])       # never in the masonry
        m.aim("hand" + c, np.where((v < .02)[:, None, None], into, flat), u); m.aim("hand" + c, np.broadcast_to(flat, (m.n, 3, 3)), v); h = at("hand"); goal = E + np.stack([-x * 0 * v if c == "R" else -.10 * (1 - v), -(.10 if c == "R" else .12) * (1 - v), -(.16 if c == "R" else 0) * (1 - v)], 1); way = h + (goal - h) * u[:, None]
        k = ease(-way[:, 1], .66, .86) * (way[:, 1] > goal[:, 1] + .03); way[:, 0] += x * (np.minimum(x * way[:, 0], half - .085) - x * way[:, 0]) * k; way = way + (E - way) * v[:, None]                 # first in front of the opening, then through it
        under = ease(-h[:, 1], .45, .80) * (v <= 0) * (t < last); top = H - .11; way[:, 2] += (np.minimum(way[:, 2], top) - way[:, 2]) * under      # the delivered gesture reaches higher than this lintel
        m.reach(c, way, 1.0 * ((u > 0) | (under > 0)), elbow=elbow); flat_hand(m, c, sk, u)
    m.ground("L"); m.ground("R"); m.grip = grip; return m


def clearance(m, sk, d):
    """Centimetres in the game: room left above the head and above all that is not a hand, distance from the hand to the lintel while it holds."""
    import numpy as np
    H, th = d["lintel"] / S, math.dist(d["a"], d["b"]) / S; far = -(1 + th); p = sk.at(m); under = (p[:, :, 1] < -1) & (p[:, :, 1] > far); hand = np.array([b[:2] in ("ha", "f0", "f1", "f2", "f3", "t0", "t1") for b in sk.by]); right = hand & np.array([b.endswith("R") for b in sk.by]); t = np.arange(m.n) / 30; k = (t >= m.grip["R"][0]) & (t <= m.grip["R"][1])
    q = p[k][:, right]; gap = np.sqrt((np.clip(q[:, :, 1] + 1, 0, None) + np.clip(far - q[:, :, 1], 0, None)) ** 2 + (q[:, :, 2] - H) ** 2).min(1)
    return dict(head=round(float((H - np.where(under & (sk.by == "head"), p[:, :, 2], -9).max()) * 100 * S), 1), body=round(float((H - np.where(under & ~hand, p[:, :, 2], -9).max()) * 100 * S), 1), hand=round(float(gap.max()) * 100 * S, 1), grip=m.grip)


def noise(p, size):
    """0..1, smooth, from points in metres"""
    import numpy as np
    q = np.asarray(p) / size; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for c in ((a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)):
        k = i + c; h = (k[:, 0] * 73856093 ^ k[:, 1] * 19349663 ^ k[:, 2] * 83492791) & 0x7fffffff; h = (h * 48271 % 2147483647) / 2147483647.0; out = out + h * np.prod(np.where(np.array(c), f, 1 - f), axis=1)
    return out


def step(x, a, b):
    import numpy as np
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def stains(mat, v):
    """What life in the earth left on her, one colour per point: red = wet, green = earth, blue = ash. Metres, axes of the source file (y up, z in front)."""
    import numpy as np
    near = lambda c, r: np.exp(-(((v - np.array(c)) / r) ** 2).sum(1)); x, y, z = v.T; n1, n2 = noise(v, .11), noise(v, .028); n = .6 * n1 + .4 * n2; wet = earth = ash = np.zeros(len(v))
    if mat in ("teryel_robe", "teryel_fouta"):
        wet = step(y + .34 * (n1 - .5), .62, .16); neck = step(np.hypot(x, z - .02), .20, .10) * step(y, 1.44, 1.52); cuffs = step(abs(x), .20, .30) * step(y, 1.25, 1.02); earth = np.clip(step(y + .3 * (n - .5), .95, .35) + .9 * neck + .95 * cuffs + step(n, .50, .72) * .75, 0, 1); ash = step(noise(v + 7, .07), .60, .78) * step(y, 1.15, 1.45) * .7
    elif mat == "teryel_main":
        earth = np.clip(step(y, .98, .64) * (.35 + .9 * n2) + .25 * step(n, .5, .8), 0, 1)
    elif mat == "teryel_ongles":
        earth = .55 + .4 * n2
    elif mat == "teryel_bras":
        earth = step(n, .52, .80) * .6 + .3 * step(y, 1.25, 1.12); ash = step(noise(v + 3, .05), .55, .8) * .35
    elif mat == "teryel_jambe":
        earth = np.clip(step(y, .42, .02) * (.5 + .7 * n2), 0, 1); wet = step(y, .20, .02) * .5
    elif mat == "teryel_tete":
        eyes = near((.032, 1.846, .212), .017) + near((-.032, 1.846, .212), .017); wet = np.clip(.9 * near((0, 1.774, .225), (.036, .020, .05)) + .8 * eyes + .5 * near((0, 1.735, .20), (.018, .035, .05)), 0, 1)          # the mouth, what runs from it, the rims of the eyes
        earth = np.clip(step(n, .50, .80) * .45 + step(y, 1.72, 1.58) * .5 + .45 * eyes + step(y, 1.90, 1.95) * .5, 0, 1); ash = step(noise(v + 5, .035), .55, .80) * step(y, 1.80, 1.90) * .45
    return np.stack([wet, earth, ash, np.ones(len(v))], 1)


LOCKS = [(-.084, .80), (-.074, .46), (-.066, .62), (-.057, .30), (-.012, .17), (.004, .16), (.014, .20), (.021, .58), (.028, .40), (.035, .74), (.042, .33), (.050, .66), (.058, .50), (.067, .78), (.078, .60)]        # where each lock hangs (x at the brow, metres) and how long it is: her right eye and the mouth stay free
FRONT = {"teryel_v2_cheveux": .075, "teryel_v2_cheveux_gris": .085, "teryel_v2_cheveux_laine": 0}      # part of the strands that comes down in front of the face


def strands(b):
    """An Alembic curve file (Ogawa): where its points are written, the points, how many each strand has."""
    import numpy as np
    u8 = lambda o: struct.unpack("<Q", b[o:o + 8])[0]; assert b[:5] == b"Ogawa"; todo, seen, data = [u8(8)], set(), {}
    while todo:
        o = todo.pop()
        if o and o not in seen:
            seen.add(o)
            for k in range(u8(o)):
                c = u8(o + 8 + 8 * k); d = c & ((1 << 63) - 1)
                if not c >> 63:
                    todo.append(c)
                elif d:
                    data[d + 8] = u8(d)
    big = sorted(data.items(), key=lambda q: -q[1]); at = big[0][0] + 16; p = np.frombuffer(b, "<f4", (big[0][1] - 16) // 4, at).reshape(-1, 3).astype(float)
    n = next(i for i in (np.frombuffer(b, "<i4", (z - 16) // 4, o + 16) for o, z in big[1:6]) if (i > 0).all() and i.sum() == len(p)); return at, p, n


def greasy(p, c, face, share, seed):
    """The same strands, not combed any more: glued in locks, and some of them hanging in front of the face. Also gives the lock of each strand: its chief, or -1 - k for the k-th of LOCKS."""
    import numpy as np
    from scipy.spatial import cKDTree
    from scipy.ndimage import maximum_filter
    rng = np.random.default_rng(seed)
    G = np.full((66, 150), -1.0); i, j = ((face[:, 0] + .13) / .004).astype(int), ((face[:, 1] - 1.4) / .004).astype(int); k = (i >= 0) & (i < 66) & (j >= 0) & (j < 150); np.maximum.at(G, (i[k], j[k]), face[k, 2]); G = maximum_filter(G, 3)
    skin = lambda x, y: np.where(y < 1.402, -1, G[np.clip(((x + .13) / .004).astype(int), 0, 65), np.clip(((y - 1.4) / .004).astype(int), 0, 149)])                   # how far in front the face is
    s = np.r_[0, np.cumsum(c)[:-1]]; r, q, n = p[s], p.copy(), len(c); L = np.array([np.linalg.norm(np.diff(p[a:a + k], axis=0), axis=1).sum() for a, k in zip(s, c)]); of = np.arange(n)
    front = rng.permutation(np.where((r[:, 2] > .125) & (r[:, 1] > 1.90) & (L > .30))[0])[:int(share * n)]; front = front[np.argsort(r[front, 0] + rng.normal(0, .010, len(front)))]
    w = np.array([1.0 if l > .4 else .55 for _, l in LOCKS]); lock = np.searchsorted(np.cumsum(w) / w.sum(), (np.arange(len(front)) + .5) / max(len(front), 1)); ph, gap = np.random.default_rng(3).uniform(0, 6.28, (len(LOCKS), 3)), np.random.default_rng(4).uniform(.003, .013, len(LOCKS)); of[front] = -1 - lock
    for f, k in zip(front, lock):
        a, m, (xh, l), (x0, y0, z0), own = s[f], c[f], LOCKS[k], r[f], rng.normal(0, 1, 2); l *= rng.uniform(.62, 1.0); y = y0 - np.linspace(0, 1, 200) * (y0 - 1.86 + l); d = y0 - y; t = step(d, 0, .075); tight = 1 - .75 * step(d, .05, .40)
        x = x0 + (xh - x0) * t + own[0] * .0055 * tight * t + (.0055 * np.sin(17 * d + ph[k, 0]) + .0030 * np.sin(41 * d + ph[k, 1])) * step(d, .05, .25) + np.sign(xh) * .020 * np.exp(-((y - 1.775) / .045) ** 2) * (abs(xh) < .034) * (l > .22)
        z = np.maximum(skin(x, y) + gap[k] + abs(own[1]) * .0035 * tight + .0035 * (1 + np.sin(23 * d + ph[k, 2])), z0 * (1 - t) + .10 * t); z = np.maximum.accumulate(z + .22 * d) - .22 * d; z = np.convolve(np.pad(z, 9, mode="edge"), np.ones(19) / 19, "valid"); z[0] = z0
        line = np.stack([x, y, z], 1); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; q[a:a + m] = np.stack([np.interp(np.linspace(0, D[-1], m), D, line[:, e]) for e in range(3)], 1); q[a] = r[f]
    rest = np.setdiff1d(np.where(L > .28)[0], front); chief = rng.permutation(rest)[:max(len(rest) // 38, 1)]; _, k = cKDTree(r[chief]).query(r[rest]); of[rest] = chief[k]                       # the short flyaways are left alone
    for i, h in zip(rest, chief[k]):
        if h != i:
            a, m, b, k = s[i], c[i], s[h], c[h]; u = np.linspace(0, 1, m) * min(L[i] / L[h], 1.0) * (k - 1); lead = np.stack([np.interp(u, np.arange(k), q[b:b + k, e]) for e in range(3)], 1); w = (.92 * step(np.linspace(0, 1, m), .03, .40) * rng.uniform(.80, 1.0))[:, None]
            q[a:a + m] = q[a:a + m] * (1 - w) + (lead + (q[a] - q[b]) * .20 + rng.normal(0, .0018, 3)) * w
    return q, of


def fill(a):
    """Colour under the cut-out parts taken from the nearest threads, so that the small mips have no black or white edge."""
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    hole = a[..., 3] < 128; i = distance_transform_edt(hole, return_distances=False, return_indices=True); a = a.copy(); a[..., :3] = a[i[0], i[1], :3]; return a


def prepare():
    import numpy as np
    from PIL import Image
    for d in ("tex", "anim", "cheveux"):
        os.makedirs(os.path.join(SRC, d), exist_ok=True)
    g = Glb(os.path.join(GAME, "models/teryel_v3.glb")); prims = g.j["meshes"][0]["primitives"]; names = [q["name"] for q in g.j["materials"]]; new = 0
    new += bool(write_glb(os.path.join(SRC, "SK_Teryel.glb"), *subset(g, prims, None, True)))
    face = np.concatenate([g.acc(p["attributes"]["POSITION"]).astype(float) for p in prims if names[p["material"]] in ("teryel_tete", "oeil", "teryel_bouche")])
    for k, (n, share) in enumerate(FRONT.items()):
        b = bytearray(open(os.path.join(GAME, "models", n + ".abc"), "rb").read()); at, p, c = strands(bytes(b))
        if share:
            x = np.asarray(greasy(p, c, face, share, 7 + k)[0], "<f4").tobytes(); b[at:at + len(x)] = x; b[at - 16:at] = hashlib.md5(x).digest()
        o = os.path.join(SRC, "cheveux", n + ".abc")
        if not os.path.exists(o) or open(o, "rb").read() != bytes(b):
            open(o, "wb").write(b); new += 1
    b = Glb(os.path.join(GAME, "models/teryel_v3_bracelets.glb")); new += bool(write_glb(os.path.join(SRC, "SK_Teryel_Bracelets.glb"), *subset(b, b.j["meshes"][0]["primitives"], None)))
    small = [min(prims, key=lambda p: g.j["accessors"][p["indices"]]["count"])]                        # a movement needs a skinned mesh to be recognised: the lightest part
    info = {}
    for a in g.j["animations"]:
        m = rework(g, a); new += bool(write_glb(os.path.join(SRC, "anim", a["name"] + ".glb"), *subset(g, small, (a["name"], m)))); info[a["name"]] = contacts(g, a, m)
    low, sk = next(a for a in g.j["animations"] if a["name"] == "passe_porte_basse"), Skin(g)
    for n, d in DOORS.items():                                               # one movement per opening: slow when she prowls, without the wait when she hunts
        for name, hold in ((("passe_" + n, 2.2), ("force_" + n, 0.0)) if d["goes"] else (("guette_" + n, 3.4),)):
            m = doorway(g, sk, low, d, hold); new += bool(write_glb(os.path.join(SRC, "anim", name + ".glb"), *subset(g, small, (name, m)))); c = clearance(m, sk, d); info[name] = dict(contacts(g, low, m), door=n, clear=c, axis=[round(float(m.pos("root")[0, 1] - y) * 100 * S, 2) for y in m.pos("root")[::3, 1]]); print(name, "%.1f s" % ((m.n - 1) / 30), c)
    tris = {names[p["material"]]: g.j["accessors"][p["indices"]]["count"] // 3 for p in prims}
    k = [g.nodes[j]["name"] for j in g.joints].index("head"); M = np.linalg.inv(g.acc(g.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)[k]); Q = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]]); R = Q @ M[:3, :3] @ Q      # the head at rest, Unreal axes
    json.dump(dict(scalp=dict(axes=R.round(5).tolist(), at=(-R.T @ (Q @ M[:3, 3]) * 100).round(3).tolist()), bones=[g.nodes[j]["name"] for j in g.joints], triangles=tris, moves=info), open(os.path.join(SRC, "teryel.json"), "w"), indent=0)
    conv = 0
    for n in [s + "_" + k for s in SETS for k in ("albedo", "normal", "orm")] + ["oeil_albedo"]:
        s, o = os.path.join(GAME, "textures", n + ".webp"), os.path.join(SRC, "tex", n + ".png")
        if os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(s):
            continue
        i = Image.open(s); i = Image.fromarray(fill(np.asarray(i))) if i.mode == "RGBA" else i.convert("RGB"); i.save(o, compress_level=3); conv += 1
    print("glb written:", new, "| textures converted:", conv, "|", len(info), "movements,", sum(tris.values()), "triangles")


if unreal is None:
    if __name__ == "__main__":
        prepare()
    sys.exit()


# ------------------------------------------------------------------ inside the editor
EAL, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
ABL, SMES, P = unreal.AnimationLibrary, unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem), unreal.MaterialProperty
TAG = "ghriba"


def info():
    return json.load(open(os.path.join(SRC, "teryel.json")))


def put(o, **k):
    for a, b in k.items():
        o.set_editor_property(a, b)
    return o


def fresh(a, s):
    return a is not None and EAL.get_metadata_tag(a, TAG) == s


def seal(a, s):
    EAL.set_metadata_tag(a, TAG, s); EAL.save_loaded_asset(a, False)


def importer(src, dest, skeleton=None, move=False):
    """One glTF, without materials: the mesh, or only the movement."""
    p = unreal.InterchangeGenericAssetsPipeline(); get = p.get_editor_property
    put(get("material_pipeline"), import_materials=False)
    put(get("common_meshes_properties"), recompute_normals=False, recompute_tangents=True, use_mikk_t_space=True, keep_sections_separate=False)
    put(get("mesh_pipeline"), import_static_meshes=False, import_skeletal_meshes=not move, create_physics_asset=False, build_nanite=False, import_morph_targets=False, import_geometry_caches=False)
    put(get("animation_pipeline"), import_animations=move, import_bone_tracks=True, custom_bone_animation_sample_rate=30)
    s = get("common_skeletal_meshes_and_animations_properties"); put(s, import_only_animations=move)
    if skeleton:
        put(s, skeleton=skeleton)
    r = put(unreal.ImportAssetParameters(), is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(p.get_path_name())])
    unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dest, unreal.InterchangeManager.create_source_data(src), r)


def body():
    """Mesh and bracelets, on one skeleton. Checks that nothing was split or lost."""
    I = info(); out = []
    for path in (SK, BRACELETS):
        n = path.split("/")[-1]; src = os.path.join(SRC, n + ".glb"); f = fingerprint(src); m = unreal.load_asset(path)
        if fresh(m, f) and m.skeleton:
            continue
        importer(src, MESH, unreal.load_asset(SK).skeleton if EAL.does_asset_exist(SK) else None); m = unreal.load_asset(path); assert isinstance(m, unreal.SkeletalMesh), "not imported: %s, folder has %s" % (path, EAL.list_assets(MESH))
        assert m.skeleton, "no skeleton: " + path
        EAL.save_loaded_asset(m.skeleton, False); seal(m, f); out.append(n)
    return out


def moves(names=None):
    """The movements that changed, root motion where the root travels or turns."""
    I = info()["moves"]; sk = unreal.load_asset(SK).skeleton; out = []; assert sk, "no skeleton: run body() first"
    for n, d in I.items():
        if names is not None and n not in names:
            continue
        src = os.path.join(SRC, "anim", n + ".glb"); f = fingerprint(src); path = ANIM + "/" + n; a = unreal.load_asset(path) if EAL.does_asset_exist(path) else None
        if fresh(a, f) and a.get_editor_property("skeleton") == sk:
            continue
        importer(src, ANIM, sk, True); a = unreal.load_asset(path); assert isinstance(a, unreal.AnimSequence), "not imported: %s, folder has %s" % (path, EAL.list_assets(ANIM))
        assert a.get_editor_property("skeleton") == sk, "%s has lost its skeleton and a new import keeps it that way: remove the file with the editor closed" % n
        moving = abs(d["travel"][1]) > .02 or abs(d["turn"]) > 5
        ABL.set_root_motion_enabled(a, moving); ABL.set_root_motion_lock_type(a, unreal.RootMotionRootLock.REF_POSE)
        seal(a, f); out.append(n)
    return out


def check():
    """What Unreal holds against the source files: length, travel and turn of the root, place of the head on the first and last frame."""
    I, bad = info(), []; chain = ["root", "hips", "spine", "chest", "neck", "head"]
    def head(a, t):
        T = None
        for b in chain:
            q = ABL.get_bone_pose_for_time(a, b, t, False); T = q if T is None else unreal.MathLibrary.compose_transforms(q, T)
        return T.translation
    for n, d in I["moves"].items():
        a = unreal.load_asset(ANIM + "/" + n)
        if not a or not a.get_editor_property("skeleton"):       # reading a movement without skeleton brings the whole editor down
            bad.append((n, "no skeleton" if a else "absent")); continue
        L = a.get_play_length(); e = ABL.extract_root_track_transform(a, L); s = ABL.extract_root_track_transform(a, 0.0); go = e.translation - s.translation; turn = unreal.MathLibrary.normalized_delta_rotator(e.rotation.rotator(), s.rotation.rotator()).yaw; h = head(a, 0.0)
        for what, got, want, tol in (("length", L, (d["frames"] - 1) / 30, .002), ("x", go.x, d["travel"][0] * 100, .2), ("y", go.y, -d["travel"][1] * 100, .2), ("turn", abs(turn), abs(d["turn"]), .5), ("head x", h.x, d["head"][0] * 100, .5), ("head y", h.y, -d["head"][1] * 100, .5), ("head z", h.z, d["head"][2] * 100, .5)):
            if abs(got - want) > tol:
                bad.append((n, what, round(got, 2), round(want, 2)))
    return bad


# ------------------------------------------------------------------ textures and materials
def tex(n):
    return unreal.load_asset(TEX + "/T_" + n) if n.startswith(("teryel", "oeil")) else unreal.load_asset("/Game/Commun/Textures/T_" + n)


def textures():
    C = unreal.TextureCompressionSettings; todo = []
    for n in [s + "_" + k for s in SETS for k in ("albedo", "normal", "orm")] + ["oeil_albedo"]:
        src = os.path.join(SRC, "tex", n + ".png"); f = fingerprint(src); p = TEX + "/T_" + n
        if not fresh(unreal.load_asset(p) if EAL.does_asset_exist(p) else None, f):
            todo.append((n, src, f))
    AT.import_asset_tasks([put(unreal.AssetImportTask(), filename=s, destination_path=TEX, destination_name="T_" + n, automated=True, replace_existing=True, save=False) for n, s, _ in todo])
    for n, _, f in todo:
        t, k = tex(n), n.split("_")[-1]; assert t, "texture not imported: " + n
        put(t, srgb=k == "albedo", compression_settings=dict(albedo=C.TC_DEFAULT, normal=C.TC_NORMALMAP, orm=C.TC_MASKS)[k])
        if k == "normal":
            t.set_editor_property("flip_green_channel", True)                     # OpenGL relief -> DirectX
        if n in ("teryel_robe_albedo", "teryel_fouta_albedo"):
            put(t, do_scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .5))      # the threads of the hem survive in the small mips
        seal(t, f)
    return [n for n, _, _ in todo]


def material(n, **k):
    m = unreal.load_asset(MAT + "/" + n) if EAL.does_asset_exist(MAT + "/" + n) else None
    if m:
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(n, MAT, unreal.Material, unreal.MaterialFactoryNew())
    return put(m, **k)


def asset(n, folder, cls, factory):
    p = folder + "/" + n; return unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, folder, cls, factory)


def profile(n, **k):
    """How light travels under the skin. Distances in centimetres."""
    a = asset(n, MAT, unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory()); s = a.get_editor_property("settings"); put(s, **k); a.set_editor_property("settings", s); EAL.save_loaded_asset(a, False); return a


def collection():
    """The torch, as the eyes see it: written every frame by BP_Teryel."""
    c = asset("MPC_Lampe", MAT, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    if not c.get_editor_property("vector_parameters"):
        c.set_editor_property("vector_parameters", [put(unreal.CollectionVectorParameter(), parameter_name=n, default_value=unreal.LinearColor(0, 0, 0, 0)) for n in ("Lieu", "Sens")])       # Lieu.w: candelas
        EAL.save_loaded_asset(c, False)
    return c


def common_nodes(m, bc, shade=.35, stained=True):
    """Albedo * tint * (part of the occlusion), relief, roughness: the inputs every material of hers shares."""
    S = unreal.MaterialSamplerType; X = lambda c: getattr(unreal, "MaterialExpression" + c)
    al = bc.node(m, X("TextureSampleParameter2D"), -1000, 0, parameter_name="Albedo", texture=tex("teryel_tete_albedo"), sampler_type=S.SAMPLERTYPE_COLOR)
    no = bc.node(m, X("TextureSampleParameter2D"), -1000, 300, parameter_name="Normal", texture=tex("teryel_tete_normal"), sampler_type=S.SAMPLERTYPE_NORMAL)
    orm = bc.node(m, X("TextureSampleParameter2D"), -1000, 600, parameter_name="ORM", texture=tex("teryel_tete_orm"), sampler_type=S.SAMPLERTYPE_MASKS)
    code = "Relief_ = normalize(float3(N.xy * Relief, max(N.z, 0.05))); float3 a = A * Teinte * lerp(1.0, ORM.r, Creux); float r = ORM.g * Rugosite; "
    if stained:                                                                # vertex colours, made by stains()
        code += "a = lerp(a, float3(.040, .027, .017) * (0.45 + 1.4 * dot(A, float3(.3, .6, .1))), Tache.g * Salete); a = lerp(a, float3(.20, .19, .17), Tache.b * Salete * 0.6); r = lerp(r, 0.95, saturate(Tache.g + Tache.b) * Salete * 0.5); a *= lerp(1.0, 0.45, Tache.r); r = lerp(r, Mouille, Tache.r); "
    c = bc.custom(m, code + "Rugosite_ = clamp(r, 0.04, 1.0); return a;", ["A", "N", "ORM", "Teinte", "Relief", "Rugosite", "Creux"] + (["Tache", "Salete", "Mouille"] if stained else []), [("Relief_", 3), ("Rugosite_", 1)], "Teryel")
    if stained:
        bc.link(bc.node(m, X("VertexColor"), -1000, 1500), "", c, "Tache"); bc.link(bc.node(m, X("ScalarParameter"), -1000, 1600, parameter_name="Salete", default_value=1.0), "", c, "Salete"); bc.link(bc.node(m, X("ScalarParameter"), -1000, 1700, parameter_name="Mouille", default_value=.22), "", c, "Mouille")
    bc.link(al, "RGB", c, "A"); bc.link(no, "RGB", c, "N"); bc.link(orm, "RGB", c, "ORM")
    bc.link(bc.node(m, X("VectorParameter"), -1000, 850, parameter_name="Teinte", default_value=unreal.LinearColor(1, 1, 1, 1)), "", c, "Teinte")
    for k, (n, v) in enumerate((("Relief", 1.0), ("Rugosite", 1.0), ("Creux", shade))):
        bc.link(bc.node(m, X("ScalarParameter"), -1000, 1050 + 100 * k, parameter_name=n, default_value=v), "", c, n)
    bc.to(c, "return", P.MP_BASE_COLOR); bc.to(c, "Relief_", P.MP_NORMAL); bc.to(c, "Rugosite_", P.MP_ROUGHNESS); bc.to(orm, "R", P.MP_AMBIENT_OCCLUSION)
    bc.to(bc.node(m, X("ScalarParameter"), -400, 700, parameter_name="Speculaire", default_value=.4), "", P.MP_SPECULAR)
    return al, orm, c


RETRO = r"""
float3 L = Lieu.xyz - W; float d = length(L); L /= d;
float cone = smoothstep(0.80, 0.92, dot(-L, Sens.xyz));                       // inside the beam
float back = pow(saturate(dot(V, L)), 26.0);                                    // only for an eye close to the lamp
float r = length(UV - 0.5), far_ = smoothstep(200.0, 900.0, d), R = lerp(0.115, 0.22, far_);        // the iris only; a little larger from far, where it is smaller than a pixel
float iris = smoothstep(R, R * 0.72, r);
float lux = Lieu.w / max(d * d * 0.0001, 0.02);
return Couleur * (Retro * lerp(0.10, 6.0, far_) * iris * back * cone * lux * 0.318);
"""


def matieres():
    import build_couloir as bc
    X = lambda c: getattr(unreal, "MaterialExpression" + c); SM, BM = unreal.MaterialShadingModel, unreal.BlendMode; print("textures:", len(textures()))
    skin = profile("SP_Peau", surface_albedo=unreal.LinearColor(.62, .36, .28, 1), mean_free_path_color=unreal.LinearColor(1, .35, .20, 1), mean_free_path_distance=.3, world_unit_scale=.1, roughness0=.80, roughness1=1.35, lobe_mix=.75, ior=1.45, extinction_scale=1.0, normal_scale=.08, scattering_distribution=.93)
    flesh = profile("SP_Bouche", surface_albedo=unreal.LinearColor(.70, .16, .12, 1), mean_free_path_color=unreal.LinearColor(1, .12, .08, 1), mean_free_path_distance=1.6, world_unit_scale=.1, roughness0=.55, roughness1=1.2, lobe_mix=.7)
    # skin, nails, mouth
    m = material("M_Peau", shading_model=SM.MSM_SUBSURFACE_PROFILE, subsurface_profile=skin, used_with_skeletal_mesh=True, used_with_nanite=True)
    al, orm, c = common_nodes(m, bc); bc.to(bc.node(m, X("ScalarParameter"), -400, 850, parameter_name="Chair", default_value=1.0), "", P.MP_OPACITY); bc.finish(m); peau = m
    # torn wool, thin enough for the light to come through
    m = material("M_Etoffe", shading_model=SM.MSM_TWO_SIDED_FOLIAGE, blend_mode=BM.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.5, used_with_skeletal_mesh=True, used_with_nanite=True)
    al, orm, c = common_nodes(m, bc, .6); bc.to(al, "A", P.MP_OPACITY_MASK)
    bc.to(bc.mul(m, c, "return", bc.node(m, X("ScalarParameter"), -400, 950, parameter_name="Transparence", default_value=.30), "", -200, 900), "", P.MP_SUBSURFACE_COLOR); bc.finish(m); etoffe = m
    # belt, necklace, silver, coral
    m = material("M_Parure", used_with_skeletal_mesh=True, used_with_nanite=True); al, orm, c = common_nodes(m, bc, stained=False); bc.to(orm, "B", P.MP_METALLIC); bc.finish(m); parure = m
    # wet eyes that throw the torch back
    m = material("M_Oeil", used_with_skeletal_mesh=True, used_with_nanite=True); col = collection()
    a = bc.node(m, X("TextureSampleParameter2D"), -900, 0, parameter_name="Albedo", texture=tex("oeil_albedo"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_BIAS, const_mip_value=-3)
    k = bc.custom(m, "float r = length(UV - 0.5); return A * lerp(float3(.80, .78, .72), float3(.16, .10, .08), smoothstep(0.12, 0.27, r));", ["A", "UV"], [], "Blanc sale, cerne")
    bc.link(a, "RGB", k, "A"); bc.link(bc.node(m, X("TextureCoordinate"), -900, 150), "", k, "UV"); bc.to(k, "", P.MP_BASE_COLOR)
    bc.to(bc.node(m, X("ScalarParameter"), -300, 200, parameter_name="Rugosite", default_value=.07), "", P.MP_ROUGHNESS); bc.to(bc.node(m, X("ScalarParameter"), -300, 300, parameter_name="Speculaire", default_value=.5), "", P.MP_SPECULAR)
    c = bc.custom(m, RETRO, ["Lieu", "Sens", "W", "V", "UV", "Couleur", "Retro"], [], "Oeil qui renvoie la lampe")
    for k, n in enumerate(("Lieu", "Sens")):
        bc.link(bc.node(m, X("CollectionParameter"), -900, 500 + 100 * k, collection=col, parameter_name=n), "", c, n)
    bc.link(bc.node(m, X("WorldPosition"), -900, 700), "", c, "W"); bc.link(bc.node(m, X("CameraVectorWS"), -900, 800), "", c, "V"); bc.link(bc.node(m, X("TextureCoordinate"), -900, 900), "", c, "UV")
    bc.link(bc.node(m, X("VectorParameter"), -900, 1000, parameter_name="Couleur", default_value=unreal.LinearColor(1.0, .90, .66, 1)), "", c, "Couleur"); bc.link(bc.node(m, X("ScalarParameter"), -900, 1200, parameter_name="Retro", default_value=.55), "", c, "Retro")
    bc.to(c, "", P.MP_EMISSIVE_COLOR); bc.finish(m); oeil = m
    # instances. relief, roughness, specular
    sets = lambda n: dict(Albedo=tex(n + "_albedo"), Normal=tex(n + "_normal"), ORM=tex(n + "_orm"))
    for n in SKIN:
        instance(n, peau, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.42, Chair=.6, Creux=.35), dict(Teinte=(.71, .67, .64)))      # the tint of the mock-up, linear
    instance("teryel_ongles", peau, sets("teryel_ongles"), dict(Relief=1.0, Rugosite=.9, Speculaire=.5, Chair=.5, Creux=.35))
    instance("teryel_bouche", peau, sets("teryel_bouche"), dict(Relief=1.0, Rugosite=.75, Speculaire=.6, Chair=.8, Creux=.6))
    b = put(unreal.load_asset(MAT + "/MI_teryel_bouche"), override_subsurface_profile=True, subsurface_profile=flesh); EAL.save_loaded_asset(b, False)
    for n, t in (("teryel_robe", (.31, .255, .185)), ("teryel_fouta", (.40, .36, .33))):        # wool that has lain in the earth: the lamp must not bleach it
        instance(n, etoffe, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.20, Creux=.85, Transparence=.10, Mouille=.34), dict(Teinte=t))
    for n in ["teryel_parure"] + COMMON:
        instance(n, parure, sets(n), dict(Relief=1.0, Rugosite=1.0, Speculaire=.4, Creux=.35))
    instance("oeil", oeil)
    dress()


def instance(n, parent, tx={}, sc={}, ve={}):
    i = asset("MI_" + n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, parent)
    for k, v in tx.items():
        assert v, "no texture %s for %s" % (k, n)
        MEL.set_material_instance_texture_parameter_value(i, k, v)
    for k, v in sc.items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in ve.items():
        MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1))
    MEL.update_material_instance(i); EAL.save_loaded_asset(i, False); return i


def dress():
    """Slots are named after the materials."""
    for p in (SK, BRACELETS):
        m = unreal.load_asset(p); sl = list(m.get_editor_property("materials"))
        for s in sl:
            s.set_editor_property("material_interface", unreal.load_asset("%s/MI_%s" % (MAT, s.get_editor_property("material_slot_name"))))
        m.set_editor_property("materials", sl); EAL.save_loaded_asset(m, False)


# ------------------------------------------------------------------ hair
# name: file, linear colour, random spread of the brightness, strand diameter at the root (cm), tip / root
GROOMS = dict(GR_Noir=("teryel_v2_cheveux.abc", (.017, .0125, .011), .35, .0340, .35), GR_Gris=("teryel_v2_cheveux_gris.abc", (.074, .064, .052), .34, .0340, .35), GR_Laine=("teryel_v2_cheveux_laine.abc", (.095, .014, .011), .25, .0300, .80))


KEEP = (.30, .35)                                              # part of the strands, and of the points of each, that is left


def hair_material(bc):
    X = lambda c: getattr(unreal, "MaterialExpression" + c)
    m = material("M_Cheveux", shading_model=unreal.MaterialShadingModel.MSM_HAIR, used_with_hair_strands=True, two_sided=True)
    h = bc.node(m, X("HairAttributes"), -900, 0)
    c = bc.custom(m, "float g = lerp(1.0 - Ecart, 1.0 + Ecart, Graine); float a = frac(Graine * 7.31), b = frac(Graine * 13.7); float3 c = Couleur.rgb * g * lerp(0.32, 1.0, smoothstep(0.0, 0.45, Long)); c = lerp(c, float3(.050, .036, .024), Poussiere * a * smoothstep(0.30, 0.95, Long)); return lerp(c, float3(.21, .20, .18), Poussiere * 0.7 * step(0.86, b) * smoothstep(0.05, 0.2, Long) * smoothstep(0.65, 0.35, Long));", ["Couleur", "Ecart", "Graine", "Poussiere", "Long"], [], "Cheveux gras, sombres a la racine, terre aux pointes, un peu de cendre")
    bc.link(bc.node(m, X("VectorParameter"), -900, 300, parameter_name="Couleur", default_value=unreal.LinearColor(.017, .0125, .011, 1)), "", c, "Couleur"); bc.link(bc.node(m, X("ScalarParameter"), -900, 500, parameter_name="Ecart", default_value=.3), "", c, "Ecart")
    bc.link(h, "Seed", c, "Graine"); bc.link(h, "U", c, "Long"); bc.link(bc.node(m, X("ScalarParameter"), -900, 600, parameter_name="Poussiere", default_value=.5), "", c, "Poussiere"); bc.to(c, "", P.MP_BASE_COLOR)
    for k, (n, v, p) in enumerate((("Rugosite", .46, P.MP_ROUGHNESS), ("Speculaire", .16, P.MP_SPECULAR), ("Diffusion", .10, P.MP_METALLIC))):
        bc.to(bc.node(m, X("ScalarParameter"), -400, 300 + 100 * k, parameter_name=n, default_value=v), "", p)
    bc.finish(m); return m


def cheveux(only=None, force=False):
    """The three files, turned into the mesh's axes (the file is Y up and mirrored for Unreal), widths rewritten in centimetres."""
    import build_couloir as bc
    m = hair_material(bc); out = []
    for n, (f, col, spread, w, tip) in GROOMS.items():
        if only and n not in only:
            continue
        mi = instance("Cheveux_" + n[3:], m, sc=dict(Ecart=spread, Poussiere=.55, Rugosite=.46 if n != "GR_Laine" else .7, Speculaire=.16, Diffusion=.10), ve=dict(Couleur=col))
        src = os.path.join(SRC, "cheveux", f); p = HAIR + "/" + n; g = unreal.load_asset(p) if EAL.does_asset_exist(p) else None; tag = fingerprint(src) + "b"
        if force or not fresh(g, tag):
            o = unreal.GroomImportOptions(); o.set_editor_property("conversion_settings", put(unreal.GroomConversionSettings(), rotation=unreal.Vector(-90, 0, 0), scale=unreal.Vector(1, 1, -1)))
            AT.import_asset_tasks([put(unreal.AssetImportTask(), filename=src, destination_path=HAIR, destination_name=n, automated=True, replace_existing=True, save=False, options=o)])
            g = unreal.load_asset(p); assert isinstance(g, unreal.GroomAsset), "groom not imported: " + n; out.append(n)
        if n != "GR_Laine":                                     # three strands out of ten, twice as thick, with a third of their points: 13 000 strands took more than half of the image
            q = list(g.get_editor_property("hair_groups_interpolation"))
            for x in q:
                x.set_editor_property("decimation_settings", put(unreal.HairDecimationSettings(), curve_decimation=KEEP[0], vertex_decimation=KEEP[1]))
            g.set_editor_property("hair_groups_interpolation", q)
        r = list(g.get_editor_property("hair_groups_rendering"))
        for x in r:
            q = x.get_editor_property("geometry_settings"); put(q, hair_width=w, hair_width_override=True, hair_root_scale=1.0, hair_tip_scale=tip); x.set_editor_property("geometry_settings", q); x.import_text('(MaterialSlotName="cheveux")')
        g.set_editor_property("hair_groups_rendering", r); g.set_editor_property("hair_groups_materials", [put(unreal.HairGroupsMaterial(), material=mi, slot_name="cheveux")]); seal(g, tag)
    return out


# ------------------------------------------------------------------ Blueprint
"""BP_Teryel, a Character. One in the game, hidden until it is asked for.
Montrer(Ou, Vers, Geste)   feet at Ou (cm, on the floor), facing Vers, plays the movement called Geste; unknown name: attente
Jouer(Geste)               changes movement on the spot, short blend. A movement that does not loop falls back to attente, except HELD (last image stays)
Cacher()                   gone: no picture, no collision, no sound, nothing ticks
Aller(Ou, Allure)          walks there along the navigation mesh with marche, traque, course or quatre_pattes, at the speed of the movement itself times S (root motion: the feet do not slide). May be called at every image
Arreter(Geste)             stops there and plays Geste
Passer(Seuil)              number of an opening in DOORS (salon 0, chambre 1, ancienne 2, cuisine 3): she goes in front of it, bends under the lintel with her hand on it, and comes out on the other side; at cuisine she only leans in, looks and goes back.
                           Aller does it alone when the way crosses one of them, slowly when she prowls, twice as fast during course. Passe (bool, to read): true while she is under it. Arreter waits for the end of it
Visible, EnCours (string, what is playing), Bracelets (bool, read by Montrer), Regard (0 to 1: head and neck turn towards the player)
Arrivee: within 40 cm of the point, or no way there, then Bloquee too. VoitJoueur: see SIGHT. Attrape: the player within CATCH during course; put it back to false after use
In a scene (Montrer) she goes through walls, as the scenes were set by hand; from Aller on she collides with them.
"""
LOOPS = ["attente", "marche", "ecoute", "traque", "course", "quatre_pattes", "recule", "cherche", "tissage", "mange", "berce", "imite", "traine", "assise"]
HELD = ["s_effondre", "tue", "recule_noir"]
HALF = 90.0                                                    # half height of the capsule: under a 1.80 m lintel
CATCH = 85.0 * S                                               # cm: where saisie takes the face
DROP = dict(descend_plafond=-32.0)                             # cm: hung lower, or her face would come down above the player's; the feet are in the ceiling
SIGHT = dict(loin=900.0, lampe=1400.0, cone=70.0, pres=150.0, cone_pres=120.0)    # cm, and degrees each side of the gaze
RUSH = 2.2                                                     # how much faster she forces a door when she hunts
STAND = 100.0 * S                                              # cm from the wall when the passage begins
BP, ABP = DIR + "/BP_Teryel", DIR + "/ABP_Teryel"


def animation_blueprint(J):
    """attente underneath, the asked movement in a slot on top, then the neck and the head turned a little more (Cou, Tete)."""
    B, f = J.B, put(unreal.AnimBlueprintFactory(), target_skeleton=unreal.load_asset(SK).skeleton)
    bp = unreal.load_asset(ABP) if EAL.does_asset_exist(ABP) else AT.create_asset("ABP_Teryel", DIR, unreal.AnimBlueprint, f)
    have = B.list_variables(bp)
    for n in ("Cou", "Tete"):
        if n not in have:
            B.add_variable(bp, n, "Rotator"); B.set_variable_instance_editable(bp, n, True)
    B.compile_blueprint(bp); g = B.get_graph(bp, "AnimGraph"); root = None
    for n in B.find_nodes(g):
        if n.get_class().get_name() == "AnimGraphNode_Root":
            root = n
        else:
            B.delete_node(n)
    at = lambda t, x, y=0: B.create_node(g, t, unreal.IntPoint(x, y)); ins, outs = lambda n: B._get_node_info(n).input_pins, lambda n: B._get_node_info(n).output_pins
    pose = lambda n: next(q for q in ins(n) if q.name in ("Result", "Source", "ComponentPose", "LocalPose"))
    join = lambda a, b: B.connect_pins(outs(a)[0].pin_id, pose(b).pin_id)
    base = at("Animation|Sequences|Play'attente'", -1400); d = base.get_editor_property("node"); d.set_editor_property("loop_animation", True); base.set_editor_property("node", d)
    slot = at("Animation|Montage|Slot'DefaultSlot'", -1100); join(base, slot); last, x = at("Animation|ConvertSpaces|LocalToComponent", -850), -600; join(slot, last)
    for bone, var in (("neck", "Cou"), ("head", "Tete")):
        k = at("Animation|SkeletalControls|Transform(Modify)Bone", x); d = k.get_editor_property("node")
        put(d, bone_to_modify=put(unreal.BoneReference(), bone_name=bone), rotation_mode=unreal.BoneModificationMode.BMM_ADDITIVE, rotation_space=unreal.BoneControlSpace.BCS_COMPONENT_SPACE); k.set_editor_property("node", d)
        B.connect_pins(outs(at("Variables|Default|Get" + var, x - 200, 250))[0].pin_id, next(q for q in ins(k) if q.name == "Rotation").pin_id); join(last, k); last = k; x += 300
    end = at("Animation|ConvertSpaces|ComponentToLocal", x); join(last, end); join(end, root)
    B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False); return bp


def blueprint():
    import build_joueur as J
    B, V3, ROT = J.B, J.V3, J.ROT; I = info(); abp = animation_blueprint(J); J.DIR = DIR; names = list(I["moves"]); names.remove("attente"); names.insert(0, "attente"); floor = lambda p: unreal.Vector(100 * p[0], -100 * p[1], 0)
    try:
        bp = J.blueprint("BP_Teryel", unreal.Character, [
            ("Visible", "bool", False), ("Attrape", "bool", False), ("EnCours", "string", None), ("Numero", "int", 0), ("Temps", "float", 0.0), ("Fin", "float", 0.0), ("Regard", "float", 0.0), ("Bracelets", "bool", True), ("Oriente", "Rotator", None), ("Longueur", "float", 1.0),
            ("But", "Vector", None), ("Allant", "int", -1), ("Arrivee", "bool", False), ("Bloquee", "bool", False), ("VoitJoueur", "bool", False), ("Points", ["Vector"], None), ("Rang", "int", 0), ("Recalcul", "float", 0.0),
            ("Anim", abp.generated_class(), None), ("Noms", ["string"], names), ("Mouvements", [unreal.AnimSequence], [unreal.load_asset(ANIM + "/" + n) for n in names]), ("Tours", ["int"], [1000 if n in LOOPS else 1 for n in names]),
            ("Tenu", ["bool"], [n in HELD for n in names]), ("Baisse", ["float"], [DROP.get(n, 0.0) for n in names]), ("Passe", "bool", False), ("Porte", "int", -1), ("Patience", "float", 0.0), ("Depart", "Vector", None), ("Cap", "Vector", None), ("Avance", ["float"], sum((I["moves"][n].get("axis", []) for n in names), [])), ("AvanceDe", ["int"], [sum(len(I["moves"][q].get("axis", [])) for q in names[:k]) for k in range(len(names))]), ("Cadence", "float", 1.0), ("Ensuite", "string", None),
            ("SeuilA", ["Vector"], [floor(d["a"]) for d in DOORS.values()]), ("SeuilB", ["Vector"], [floor(d["b"]) for d in DOORS.values()]), ("Large", ["float"], [d["width"] * 50.0 + 12 for d in DOORS.values()]), ("Entre", ["bool"], [d["goes"] for d in DOORS.values()]),
            ("GesteLent", ["string"], [("passe_" if d["goes"] else "guette_") + n for n, d in DOORS.items()]), ("GesteVite", ["string"], [("force_" if d["goes"] else "guette_") + n for n, d in DOORS.items()])], [(unreal.AudioComponent, "Voix")])
    finally:
        J.DIR = "/Game/Joueur"
    there = {x.get_name().replace("_GEN_VARIABLE", "") for x in J.ActorTools.get_components(B.get_default_object(bp))}
    for cls, n in [(unreal.SkeletalMeshComponent, "Bijoux")] + [(unreal.GroomComponent, g) for g in GROOMS]:          # children of the body
        if n not in there:
            J.ActorTools.add_component(B.get_default_object(bp).mesh, cls.static_class(), n)
    B.compile_blueprint(bp)
    d = B.get_default_object(bp); c = {x.get_name().replace("_GEN_VARIABLE", ""): x for x in J.ActorTools.get_components(d)}; cap, mesh, mov = d.capsule_component, d.mesh, d.character_movement
    cap.set_editor_property("capsule_radius", 30.0); cap.set_editor_property("capsule_half_height", HALF)
    put(mesh, skeletal_mesh_asset=unreal.load_asset(SK), animation_mode=unreal.AnimationMode.ANIMATION_BLUEPRINT, relative_location=unreal.Vector(0, 0, -HALF), relative_rotation=unreal.Rotator(0, 0, -90), relative_scale3d=unreal.Vector(S, S, S), visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES, bounds_scale=1.6)
    mesh.set_editor_property("anim_class", abp.generated_class()); mesh.set_collision_profile_name("NoCollision")
    cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK)      # the player's lamp measures how far things are on this channel, and dims: she was burnt white without it
    cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PHYSICS_BODY, unreal.CollisionResponseType.ECR_IGNORE)      # what is loose is knocked by BP_Chocs, it does not stop her
    put(mov, run_physics_with_no_controller=True, max_walk_speed=340.0, max_acceleration=1200.0, orient_rotation_to_movement=False, max_step_height=20.0)
    put(d, hidden=True, auto_possess_ai=unreal.AutoPossessAI.DISABLED, use_controller_rotation_yaw=False)
    put(c["Bijoux"], skeletal_mesh_asset=unreal.load_asset(BRACELETS)); c["Bijoux"].set_collision_profile_name("NoCollision")
    a = info()["scalp"]; back = unreal.MathLibrary.make_rotation_from_axes(*[unreal.Vector(*x) for x in a["axes"]])
    for n in GROOMS:                                           # hung on the head bone by BeginPlay; until then the strands are where the file has them, so the rest pose of the head is taken off
        put(c[n], groom_asset=unreal.load_asset(HAIR + "/" + n), cast_shadow=False, attachment_name="", relative_location=unreal.Vector(*a["at"]), relative_rotation=back)
    put(c["Voix"], auto_activate=False)
    M, CM = "(Variables|Character|GetMesh)", "(Variables|Character|GetCharacterMovement)"
    ANIMI = "(Components|SkeletalMesh|GetAnimInstance :self %s)" % M; FEET = "(- (Transformation|GetActorLocation) (%s 0.0 0.0 %s))" % (V3, HALF - 5)
    # one movement, blended in Fondu seconds; the last image of the ones that end the scene is kept by EventTick
    J.func(bp, "Lancer", [("Nom", "string"), ("Fondu", "float")], """
      (@Numero (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem :TargetArray $Noms :ItemToFind Nom)))
      (@EnCours (Utilities|Array|Get(acopy) $Noms $Numero))
      (@Temps 0.0)
      (bind anim (Utilities|Array|Get(acopy) $Mouvements $Numero))
      (@Longueur (Animation|GetPlayLength :self anim))
      (@Fin (select (Utilities|Array|Get(acopy) $Tenu $Numero) (- (Animation|GetPlayLength :self anim) 0.08) 1000000.0))
      (Components|SkinnedMesh|ShowAllMaterialSections :self %(m)s :LODIndex 0)
      (Animation|Montage|PlaySlotAnimationasDynamicMontage :self (Components|SkeletalMesh|GetAnimInstance :self %(m)s) :Asset anim :SlotNodeName "DefaultSlot" :BlendInTime Fondu :BlendOutTime (select (Utilities|Array|Get(acopy) $Tenu $Numero) 0.0 0.25) :InPlayRate $Cadence
        :LoopCount (Utilities|Array|Get(acopy) $Tours $Numero) :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)""" % dict(m=M))
    J.func(bp, "Jouer", [("Geste", "string")], "      (if $Visible (@Allant -1) (@Passe false) (@Porte -1) (@Cadence 1.0) (CallFunction|Lancer :Nom Geste :Fondu 0.2))")
    ticks = lambda on: "(for x (Actor|GetComponentsByClass :ComponentClass \"/Script/Engine.ActorComponent\") (Components|Tick|SetComponentTickEnabled :self x :bEnabled %s))" % on
    solid = lambda r: "".join('(Collision|SetCollisionResponsetoChannel :self (Variables|Character|GetCapsuleComponent) :Channel "%s" :NewResponse "%s")' % (ch, r) for ch in ("ECC_WorldStatic", "ECC_WorldDynamic"))      # a scene goes where it was told to, walls or not
    J.func(bp, "Montrer", [("Ou", "Vector"), ("Vers", "Vector"), ("Geste", "string")], """
      (@Visible true)
      (@Attrape false)
      (@VoitJoueur false)
      (@Allant -1)
      (@Passe false)
      (@Porte -1)
      (@Cadence 1.0)
      (Rendering|SetActorHiddenInGame :bNewHidden false)
      (Collision|SetActorEnableCollision :bNewActorEnableCollision true)
      (Actor|Tick|SetActorTickEnabled :bEnabled true)
      %(on)s
      (Pawn|Components|CharacterMovement|StopMovementImmediately :self %(cm)s)
      (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Flying")
      (Transformation|SetActorLocationAndRotation :NewLocation (+ Ou (%(v)s 0.0 0.0 (+ %(h)s (Utilities|Array|Get(acopy) $Baisse (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem :TargetArray $Noms :ItemToFind Geste)))))) :NewRotation (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Math|Rotator|FindLookatRotation Ou Vers))) :bTeleport true)
      (Rendering|SetVisibility :self $Bijoux :bNewVisibility $Bracelets)
      %(libre)s
      (CallFunction|Lancer :Nom Geste :Fondu 0.0)""" % dict(on=ticks("true"), libre=solid("ECR_Ignore"), cm=CM, v=V3, rot=ROT, h=HALF))
    J.func(bp, "Cacher", [], """
      (@Visible false)
      (@EnCours "")
      (@Allant -1)
      (@Passe false)
      (@Porte -1)
      (@VoitJoueur false)
      (Rendering|SetActorHiddenInGame :bNewHidden true)
      (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
      (AudioComponent!!Audio|Components|Audio|Stop :self $Voix)
      (Animation|Montage|MontageStop :self (Components|SkeletalMesh|GetAnimInstance :self %(m)s) :InBlendOutTime 0.0)
      (Pawn|Components|CharacterMovement|StopMovementImmediately :self %(cm)s)
      (Pawn|Components|CharacterMovement|DisableMovement :self %(cm)s)
      %(off)s
      (Actor|Tick|SetActorTickEnabled :bEnabled false)""" % dict(m=M, cm=CM, off=ticks("false")))
    # stands in front of an opening, on the side where she is
    J.func(bp, "Viser", [("Seuil", "int")], """
      (bind a (Utilities|Array|Get(acopy) $SeuilA Seuil))
      (bind b (Utilities|Array|Get(acopy) $SeuilB Seuil))
      (bind ici (Transformation|GetActorLocation))
      (bind presA (< (Math|Vector|Distance2D(Vector) ici a) (Math|Vector|Distance2D(Vector) ici b)))
      (@Porte Seuil)
      (@Patience 0.0)
      (@Cap (Math|Vector|Normalize (select presA (- b a) (- a b))))
      (@Depart (- (select presA a b) (* $Cap %s)))""" % STAND)
    # does the way cross one of the openings, and is it the next thing on it
    J.func(bp, "Reconnaitre", [], """
      (for d (range 0 (Utilities|Array|Length $SeuilA))
        (bind a (Utilities|Array|Get(acopy) $SeuilA d))
        (bind b (Utilities|Array|Get(acopy) $SeuilB d))
        (bind milieu (* (+ a b) 0.5))
        (bind u (Math|Vector|Normalize (- b a)))
        (if (and (Utilities|Array|Get(acopy) $Entre d) (< $Porte 0))
          (for i (range 0 (Math|Integer|Min(Integer) 3 (- (Utilities|Array|Length $Points) 1)))
            (bind p (Utilities|Array|Get(acopy) $Points i))
            (bind q (Utilities|Array|Get(acopy) $Points (+ i 1)))
            (bind sp (Math|Vector|DotProduct (- p milieu) u))
            (bind sq (Math|Vector|DotProduct (- q milieu) u))
            (if (and (<= (* sp sq) 0.0) (> (Math|Float|Absolute(Float) (Math|Vector|DotProduct (- (Transformation|GetActorLocation) milieu) u)) 45.0))
              (bind x (+ p (* (- q p) (/ sp (- sp sq)))))
              (if (and (< (Math|Vector|Distance2D(Vector) x milieu) (Utilities|Array|Get(acopy) $Large d)) (< (Math|Vector|Distance2D(Vector) (Transformation|GetActorLocation) milieu) 330.0))
                (CallFunction|Viser :Seuil d))))))""")
    # the way there; Bloquee when there is none or when it stops short of the point
    J.func(bp, "Chemin", [], """
      (@Recalcul 0.3)
      (@Rang 1)
      (bind chemin (AI|Navigation|FindPathtoLocationSynchronously :PathStart %(feet)s :PathEnd $But :PathfindingContext self))
      (if (SystemLibrary!!Utilities|IsValid chemin)
        (@Points (Class|NavigationPath|GetPathPoints :self chemin))
        (@Bloquee (or (< (Utilities|Array|Length $Points) 2) (AI|Navigation|IsPartial :self chemin)))
      (else (@Bloquee true)))
      (if (and (not $Bloquee) (< $Porte 0)) (CallFunction|Reconnaitre))""" % dict(feet=FEET))
    J.func(bp, "Aller", [("Ou", "Vector"), ("Allure", "string")], """
      (if $Visible
        (@But Ou)
        (if (< $Allant 0) (CallFunction|Chemin))
        (if (or (and (< $Allant 0) $Bloquee) (and (not $Passe) (< (Math|Vector|Distance2D(Vector) (Transformation|GetActorLocation) Ou) 40.0)))
          (if (< $Allant 0) (@Arrivee true))
        (else
          (@Arrivee false)
          (if (< $Allant 0) %(plein)s (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Walking"))
          (bind n (Utilities|Array|FindItem :TargetArray $Noms :ItemToFind Allure))
          (if (!= $Allant n) (@Allant n) (if (not $Passe) (CallFunction|Lancer :Nom Allure :Fondu 0.2))))))""" % dict(plein=solid("ECR_Block"), cm=CM))
    J.func(bp, "Arreter", [("Geste", "string")], "      (if $Passe (@Ensuite Geste) (else (CallFunction|Jouer :Geste Geste)))")
    J.func(bp, "Passer", [("Seuil", "int")], """
      (if (and $Visible (not $Passe))
        (CallFunction|Viser :Seuil Seuil)
        (@Arrivee false)
        (@Bloquee false)
        (@But (+ $Depart (* $Cap (select (Utilities|Array|Get(acopy) $Entre Seuil) %(loin)s 0.0))))
        (if (< $Allant 0) %(plein)s (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Walking") (@Allant %(marche)d) (CallFunction|Lancer :Nom "marche" :Fondu 0.2)))""" % dict(plein=solid("ECR_Block"), cm=CM, marche=names.index("marche"), loin=258.0 * S / 1.2))
    # in front of the opening, then under it: the movement carries her, she is only brought back on the axis of the door
    J.func(bp, "Franchir", [("Dt", "float")], """
      (bind ici (Transformation|GetActorLocation))
      (bind reste (- $Depart ici))
      (if (not $Passe)
        (@Patience (+ $Patience Dt))
        (bind vers (.yaw (Math|Rotator|FindLookatRotation (%(v)s 0.0 0.0 0.0) (select (> (Math|Vector|Distance2D(Vector) ici $Depart) 45.0) (%(v)s (.x reste) (.y reste) 0.0) $Cap))))
        (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterpTo (Transformation|GetActorRotation) (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw vers) Dt (select (== $Allant %(course)d) 10.0 5.0)) :bTeleportPhysics false)
        (if (or (> $Patience 3.0) (< (Math|Vector|Distance2D(Vector) ici $Depart) (select (== $Allant %(course)d) 45.0 25.0)))
          (@Passe true)
          %(libre)s
          (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Flying")
          (bind vite (== $Allant %(course)d))
          (@Cadence (select vite %(force)s 1.0))
          (CallFunction|Lancer :Nom (select vite (Utilities|Array|Get(acopy) $GesteVite $Porte) (Utilities|Array|Get(acopy) $GesteLent $Porte)) :Fondu (select vite 0.15 0.25)))
      (else
        (bind pas (* 10.0 $Temps))
        (bind rang (Math|Float|Floor pas))
        (bind ici_ (+ (Utilities|Array|Get(acopy) $AvanceDe $Numero) rang))
        (bind x0 (Utilities|Array|Get(acopy) $Avance ici_))
        (bind x1 (Utilities|Array|Get(acopy) $Avance (+ ici_ 1)))
        (bind du (+ reste (* $Cap (+ x0 (* (- x1 x0) (- pas rang))))))
        (bind avant (Math|Float|Clamp(Float) (/ (- $Temps (* Dt $Cadence)) 0.45) 0.0 0.98))
        (bind part (Math|Float|Clamp(Float) (/ (- (/ $Temps 0.45) avant) (- 1.0 avant)) 0.0 1.0))
        (Transformation|AddActorWorldOffset :DeltaLocation (* (%(v)s (.x du) (.y du) 0.0) part) :bSweep false :bTeleport false)
        (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterpTo (Transformation|GetActorRotation) (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Math|Rotator|FindLookatRotation (%(v)s 0.0 0.0 0.0) $Cap))) Dt (* 12.0 $Cadence)) :bTeleportPhysics false)
        (if (> $Temps (- $Longueur (select (== $Allant %(course)d) 1.2 0.3)))
          (@Passe false)
          (@Porte -1)
          (@Cadence 1.0)
          (@Recalcul 0.0)
          %(plein)s
          (Pawn|Components|CharacterMovement|SetMovementMode :self %(cm)s :NewMovementMode "MOVE_Walking")
          (if (Utilities|String|IsEmpty $Ensuite) (CallFunction|Lancer :Nom (Utilities|Array|Get(acopy) $Noms (Math|Integer|Max(Integer) 0 $Allant)) :Fondu 0.25)
            (else (CallFunction|Jouer :Geste $Ensuite) (@Ensuite ""))))))""" % dict(v=V3, rot=ROT, cm=CM, course=names.index("course"), force=RUSH, libre=solid("ECR_Ignore"), plein=solid("ECR_Block")))
    # turned towards the next corner of the way; the movement itself carries her forward
    J.func(bp, "Suivre", [("Dt", "float")], """
      (@Recalcul (- $Recalcul Dt))
      (if (and (<= $Recalcul 0.0) (< $Porte 0)) (CallFunction|Chemin))
      (bind ici (Transformation|GetActorLocation))
      (if (>= $Porte 0) (CallFunction|Franchir :Dt Dt)
      (elif (or $Bloquee (< (Math|Vector|Distance2D(Vector) ici $But) 40.0))
        (@Arrivee true)
        (CallFunction|Jouer :Geste "attente")
      (else
        (if (and (< $Rang (- (Utilities|Array|Length $Points) 1)) (< (Math|Vector|Distance2D(Vector) ici (Utilities|Array|Get(acopy) $Points $Rang)) 30.0)) (@Rang (+ $Rang 1)))
        (bind cap (.yaw (Math|Rotator|FindLookatRotation ici (Utilities|Array|Get(acopy) $Points $Rang))))
        (Transformation|SetActorRotation :NewRotation (Math|Interpolation|RInterpTo (Transformation|GetActorRotation) (%(rot)s :Roll 0.0 :Pitch 0.0 :Yaw cap) Dt (select (== $Allant %(course)d) 9.0 4.5)) :bTeleportPhysics false))))""" % dict(rot=ROT, course=names.index("course")))
    # her eyes, the player's, and what stands between. The third axis of the head bone is where the face looks
    J.func(bp, "Observer", [("Dt", "float")], """
      (bind oeil (Transformation|GetSocketLocation :self %(m)s :InSocketName "head"))
      (bind lui (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager 0)))
      (bind loin (Math|Vector|Distance(Vector) oeil lui))
      (bind face (Math|Vector|DotProduct (Math|Vector|Normalize (- lui oeil)) (Math|Vector|RotateVector (%(v)s 0.0 0.9796 0.2009) (Transformation|GetSocketRotation :self %(m)s :InSocketName "head"))))
      (@VoitJoueur false)
      (bind lampe (Actor|GetComponentbyClass :self (Game|GetPlayerPawn 0) :ComponentClass "/Script/Engine.SpotLightComponent"))
      (bind portee (select (SystemLibrary!!Utilities|IsValid lampe) (select (> (Class|LightComponentBase|GetIntensity :self lampe) 1.0) %(lampe)s %(loin)s) %(loin)s))
      (if (and (< loin portee) (> face (select (< loin %(pres)s) %(cpres)s %(cone)s)))
        (bind (h touche) (Collision|LineTraceByChannel :Start oeil :End lui))
        (@VoitJoueur (not touche)))
      (if (and (== $Allant %(course)d) (< (Math|Vector|Distance2D(Vector) (Transformation|GetActorLocation) (Transformation|GetActorLocation :self (Game|GetPlayerPawn 0))) %(prise)s)) (@Attrape true))
      (bind ecart (Math|Rotator|Delta(Rotator) (Math|Rotator|FindLookatRotation oeil lui) (Transformation|GetActorRotation)))
      (@Oriente (Math|Interpolation|RInterpTo $Oriente (%(rot)s :Roll 0.0 :Pitch (* $Regard (Math|Float|Clamp(Float) (.pitch ecart) -30.0 30.0)) :Yaw (* $Regard (Math|Float|Clamp(Float) (.yaw ecart) -65.0 65.0))) Dt 5.0))
      (Anim::SetCou :self $Anim :Cou (%(rot)s :Roll (* 0.4 (.pitch $Oriente)) :Pitch 0.0 :Yaw (* 0.4 (.yaw $Oriente))))
      (Anim::SetTete :self $Anim :Tete (%(rot)s :Roll (* 0.6 (.pitch $Oriente)) :Pitch 0.0 :Yaw (* 0.6 (.yaw $Oriente))))""" % dict(m=M, v=V3, rot=ROT, prise=CATCH, course=names.index("course"), loin=SIGHT["loin"], lampe=SIGHT["lampe"], pres=SIGHT["pres"], cone=round(math.cos(math.radians(SIGHT["cone"])), 4), cpres=round(math.cos(math.radians(SIGHT["cone_pres"])), 4)))
    J.events(bp, """
    (event EventBeginPlay
      (Components|SkinnedMesh|SetLeaderPoseComponent :self $Bijoux :NewLeaderBoneComponent %(m)s)
      %(cheveux)s
      (if (not $Visible) (CallFunction|Cacher))
      (Utilities|Casting|CastToABP_Teryel :Object %(anim)s (:then (@Anim _asabp_teryel)) (:CastFailed)))
    (event EventTick (DeltaSeconds)
      (if $Visible
        (@Temps (+ $Temps (* DeltaSeconds $Cadence)))
        (if (> $Temps $Fin) (@Fin 1000000.0) (Animation|Montage|MontagePause :self %(anim)s))
        (if (>= $Allant 0) (CallFunction|Suivre :Dt DeltaSeconds))
        (if (SystemLibrary!!Utilities|IsValid $Anim) (CallFunction|Observer :Dt DeltaSeconds))))
    """ % dict(m=M, anim=ANIMI, cheveux="".join('(Transformation|AttachComponentToComponent :self $%s :Parent %s :SocketName "head" :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative" :bWeldSimulatedBodies false)' % (n, M) for n in GROOMS)))
    B.compile_blueprint(bp); EAL.save_loaded_asset(bp, False); return bp


# ------------------------------------------------------------------ a dark room to look at her, and the pictures
ROOM = "/Game/Essais/Teryel"
PHOTOS = os.path.join(ROOT, "build/unreal/captures/teryel")
VIEW = dict(actor=None, extra=[], rt=None)


def essai():
    """A bare room of 6 x 7 m, same exposure as the corridor, a dying ember behind her, a camera and BP_Teryel. She faces -y in metres, like the source file."""
    import build_maison as bm, build_couloir as bc
    les, act = bm.opened(ROOM); spawn = bm.spawner(act); cube = unreal.load_asset("/Engine/BasicShapes/Cube"); V = unreal.Vector
    for n, at, size, mat in (("sol", (0, 0, -.10), (6, 7, .2), "MI_granito_salon"), ("plafond", (0, 0, 2.95), (6, 7, .2), "MI_chaux"), ("mur_fond", (0, 3.6, 1.42), (6, .2, 2.85), "MI_chaux"), ("mur_devant", (0, -3.6, 1.42), (6, .2, 2.85), "MI_chaux"),
                             ("mur_g", (-3.1, 0, 1.42), (.2, 7.4, 2.85), "MI_chaux"), ("mur_d", (3.1, 0, 1.42), (.2, 7.4, 2.85), "MI_chaux")):
        c = spawn(unreal.StaticMeshActor, n, bm.ue(*at), folder="Piece").static_mesh_component; c.set_static_mesh(cube); c.set_world_scale3d(V(*size)); c.set_material(0, unreal.load_asset("/Game/Commun/Matieres/" + mat)); c.set_collision_profile_name("BlockAll")
    bm.picture(spawn, (0, 0, 1)); bm.light(spawn, "point", "braise", (1.9, 2.6, .35), None, 6.0, (1, .36, .10), .08, 6, 1, {})
    spawn(unreal.load_asset(BP).generated_class(), "Teryel", V(0, 0, HALF), unreal.Rotator(0, 0, 90)); cam = spawn(unreal.CameraActor, "camera", bm.ue(0, -2.6, 1.62), unreal.Rotator(0, 0, -90)); cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
    l = spawn(unreal.SpotLight, "torche", bm.ue(.2, -2.6, 1.40), unreal.MathLibrary.find_look_at_rotation(bm.ue(.2, -2.6, 1.40), bm.ue(0, 0, 1.1)), "Lumieres").light_component; torch(l)
    spawn(unreal.PlayerStart, "depart", bm.ue(0, -2.8, .95), unreal.Rotator(0, 0, -90))
    # further on, the end of the corridor with its two real openings (DOORS), the bedroom and the old house as bare boxes
    def box(n, p, q, mat="MI_chaux"):
        c = spawn(unreal.StaticMeshActor, n, bm.ue(*[(a + b) / 2 for a, b in zip(p, q)]), folder="Portes").static_mesh_component; c.set_static_mesh(cube); c.set_world_scale3d(V(*[abs(b - a) for a, b in zip(p, q)])); c.set_material(0, unreal.load_asset("/Game/Commun/Matieres/" + mat)); c.set_collision_profile_name("BlockAll")
    ch, an = DOORS["chambre"], DOORS["ancienne"]; h = 2.85; c0, c1, o1 = ch["a"][1] - ch["width"] / 2, ch["a"][1] + ch["width"] / 2, an["width"] / 2
    box("sol_b", (-5, 7, -.2), (5, 16, 0), "MI_granito_salon"); box("plafond_b", (-5, 7, h), (5, 16, h + .2)); box("droite", (.92, 7, 0), (1.2, 10.96, h)); box("debut", (-5, 6.8, 0), (1.2, 7, h)); box("bout", (-5, 16, 0), (5, 16.2, h)); box("ouest", (-5.2, 7, 0), (-5, 16, h)); box("est", (5, 10.96, 0), (5.2, 16, h))
    box("chambre_1", (-1.18, 7, 0), (-.92, c0, h)); box("chambre_2", (-1.18, c1, 0), (-.92, 10.96, h)); box("chambre_linteau", (-1.18, c0, ch["lintel"]), (-.92, c1, h), "MI_enduit"); box("ancienne_1", (-5, 10.96, 0), (-o1, 11.64, h)); box("ancienne_2", (o1, 10.96, 0), (5, 11.64, h)); box("ancienne_linteau", (-o1, 10.96, an["lintel"]), (o1, 11.64, h), "MI_enduit")
    bm.light(spawn, "point", "foyer", (1.6, 14.6, .35), None, 9.0, (1, .36, .10), .08, 7, 1, {}); bm.light(spawn, "point", "lune", (-3.8, 7.8, 2.3), None, 2.0, (.45, .6, 1), .10, 7, 1, {})
    nav = spawn(unreal.NavMeshBoundsVolume, "navigation_b", bm.ue(0, 11.5, 1)); nav.set_actor_scale3d(V(5.2, 4.8, 2))
    nav = spawn(unreal.NavMeshBoundsVolume, "navigation", V(0, 0, 100)); nav.set_actor_scale3d(V(4, 4.5, 2)); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); act.destroy_actors([a for a in act.get_all_level_actors() if isinstance(a, unreal.RecastNavMesh)]); unreal.SystemLibrary.execute_console_command(w, "RebuildNavigation")
    for shape, at, size in (("Cylinder", (0, 0, .75), (.30, .20, 1.46)), ("Cylinder", (0, 0, 1.18), (.42, .24, .46)), ("Sphere", (0, 0, 1.63), (.20, .22, .24))):        # 1.75 m, out of the light unless a picture needs it
        c = spawn(unreal.StaticMeshActor, "repere", bm.ue(at[0] + 2.6, at[1] - 3.2, at[2]), folder="Repere", tags=("repere",)).static_mesh_component; c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/" + shape)); c.set_world_scale3d(V(*size)); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_profile_name("NoCollision")
        c.set_editor_property("can_ever_affect_navigation", False)
    les.save_current_level(); return ROOM


def torch(l, cd=260.0):
    """The player's lamp."""
    l.set_mobility(unreal.ComponentMobility.MOVABLE); put(l, intensity_units=unreal.LightUnits.CANDELAS, inner_cone_angle=26.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True, light_function_material=unreal.load_asset("/Game/Commun/Matieres/M_Faisceau"))
    l.set_editor_property("intensity", cd); l.set_light_color(unreal.LinearColor(1, .79, .51, 1))


def pose(name="attente", t=0.0, hair=True, at=(0, 0, 0), yaw=0.0):
    """She stands in the editor in one image of a movement. Never saved: leave() takes her away."""
    import build_maison as bm
    leave(); act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); p = bm.ue(*at); a = act.spawn_actor_from_class(unreal.load_asset(BP).generated_class(), p + unreal.Vector(0, 0, HALF), unreal.Rotator(0, 0, 90 + yaw)); VIEW["actor"] = a
    a.set_actor_hidden_in_game(False); m = a.mesh; anim = unreal.load_asset(ANIM + "/" + name); assert anim and anim.get_editor_property("skeleton"), "no movement " + name
    b = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Bijoux")
    for c in (m, b):
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.set_update_animation_in_editor(True); c.set_animation(anim); c.set_play_rate(0.0); c.set_position(t, False)
    for c in a.get_components_by_class(unreal.GroomComponent):
        c.set_visibility(hair)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([]); return a


def camera(cam, to, fov=45.0, lamp=(20, -22), cd=260.0, size=(1280, 720)):
    """Camera in metres, Blender axes. lamp: right and up of the eye, in cm, or None. Then shot() a few seconds later."""
    import build_maison as bm
    act = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); act.destroy_actors([x for x in VIEW["extra"] if x]); VIEW["extra"] = []; p, t = bm.ue(*cam), bm.ue(*to); r = unreal.MathLibrary.find_look_at_rotation(p, t)
    unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 1")
    a = act.spawn_actor_from_class(unreal.SceneCapture2D, p, r); c = a.capture_component2d; VIEW["extra"].append(a); VIEW["cap"] = c; world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    VIEW["rt"] = unreal.RenderingLibrary.create_render_target2d(world, *size, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    put(c, texture_target=VIEW["rt"], fov_angle=fov, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True); q = c.get_editor_property("post_process_settings")
    for k, v in dict(dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=unreal.ReflectionMethod.LUMEN).items():
        q.set_editor_property("override_" + k, True); q.set_editor_property(k, v)
    put(c, post_process_settings=q, post_process_blend_weight=1.0, show_flag_settings=[unreal.EngineShowFlagsSetting(n, True) for n in ("LocalExposure", "VolumetricFog", "LumenGlobalIllumination", "LumenReflections")])
    col = collection(); L = unreal.MaterialLibrary
    if lamp:
        f, s = r.get_forward_vector(), r.get_right_vector(); o = p + s * lamp[0] + unreal.Vector(0, 0, lamp[1]); d = unreal.MathLibrary.find_look_at_rotation(o, t); x = act.spawn_actor_from_class(unreal.SpotLight, o, d); VIEW["extra"].append(x); l = x.light_component
        torch(l, cd); g = d.get_forward_vector(); eye = (unreal.LinearColor(o.x, o.y, o.z, cd), unreal.LinearColor(g.x, g.y, g.z, 0))
    else:
        eye = (unreal.LinearColor(0, 0, 0, 0),) * 2
    for n, v in zip(("Lieu", "Sens"), eye):
        L.set_vector_parameter_value(world, col, n, v)
    for _ in range(4):
        c.capture_scene()


def shot(name, n=24):
    for _ in range(n):
        VIEW["cap"].capture_scene()
    os.makedirs(PHOTOS, exist_ok=True); unreal.RenderingLibrary.export_render_target(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), VIEW["rt"], PHOTOS, name + ".png")


def leave():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actors([a for a in [VIEW["actor"]] + VIEW["extra"] if a]); VIEW.update(actor=None, extra=[], cap=None); unreal.SystemLibrary.execute_console_command(None, "r.Streaming.FullyLoadUsedTextures 0")
