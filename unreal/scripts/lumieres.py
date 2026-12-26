"""Which lamps can be seen from where. A lamp behind a wall costs as much as the one overhead (its light and its shadow are worked out for every pixel it could reach):
in the corridor they took half of the time given to light. BP_Couloir.Lampes hides the ones that cannot be seen from the room the player stands in, doors taken into account.

In the editor, on /Game/Maison/Maison, when a lamp, a wall or a door has moved:
    import lumieres; lumieres.calcul()      rays, one to two minutes, writes lumieres.json beside this file (call again while it answers False)
    lumieres.poser()                        puts the tags on the lamps of the open levels and saves those levels
The builders put the same tags on when they make a lamp (tags()): a lamp the file does not know has none and stays lit, which is slower but never wrong.

How: a walk through the whole house from the cameras of the visit, doors open. From each step, rays all around; at the end and somewhere along each ray, can a lamp of the neighbourhood be reached?
What the two lines cross of closed doors is kept with the answer. Glass, lace, leaves and what throws no shadow let the rays through; what can be moved or opened is not in the way."""
import json
import math
import os
import random
import time

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumieres.json")
# rooms, Unreal centimetres, middle of the player's body (90 above the floor); the first that holds the point wins. build_joueur writes the same list into the Blueprint
ROOMS = [("source", (-99999, -99999, -9999), (-30000, 99999, 9999)), ("moulin", (39990, -590, -500), (40970, 8, 900)), ("aire", (30000, -99999, -9999), (99999, 99999, 9999)),
         ("grotte", (-600, -52000, -500), (600, -50040, 400)), ("foret", (-99999, -99999, -9999), (99999, -30000, 9999)), ("classe", (-215, 49360, -100), (870, 50002, 400)), ("ecole", (-99999, 30000, -9999), (99999, 99999, 9999)),
         ("caverne", (-900, -4000, -2000), (900, -1500, -700)), ("ossuaire", (100, -4000, -700), (900, -3156, -80)), ("silos", (-900, -2745, -700), (75, -2168, -200)), ("escalier", (-900, -2250, -700), (-200, -1640, 8)), ("galerie", (-900, -4000, -700), (900, -1870, -80)),
         ("axxam", (-460, -1880, -80), (345, -1122, 400)), ("couloir", (-100, -1122, -50), (100, 0, 400)), ("salon", (-545, -768, -50), (-100, -285, 400)), ("chambre", (-545, -1100, -50), (-100, -768, 400)),
         ("cuisine", (100, -372, -50), (462, 5, 400)), ("salle_eau", (462, -380, -50), (712, -140, 400)), ("cour", (100, -1130, -100), (760, -372, 400)), ("rue", (-99999, -99999, -9999), (99999, 99999, 9999))]
PASSAGES = ("porte_cuisine", "porte_chambre", "porte_cour", "porte_salle_eau", "trappe", "porte_moulin_d", "porte_moulin_g", "porte_ancienne", "porte_voix_3", "porte_classe")
FREE = ("lune_dehors", "rayon_dedans")                       # BP_Couloir.Lune has its own rule for these
WALK = ((-1000, -1900, -1200, 1300, 900, 400), (-900, -3700, -1300, 900, -1500, 200), (39800, -800, -300, 41400, 1000, 400), (-40800, -900, -300, -39200, 1000, 400), (-800, -51400, -300, 800, -48900, 400), (-450, 49300, -100, 1350, 51450, 400))      # nobody goes further
STEP, RAYS, AHEAD, ENOUGH = 50.0, 144, 3, .0005                  # centimetres; rays per step; the player walks AHEAD steps before the next look at the lamps; share of what one sees from a room that a lamp must light to count there (less is the crack under a door)
S = {}


def room(x, y, z):
    return next(n for n, a, b in ROOMS if a[0] <= x <= b[0] and a[1] <= y <= b[1] and a[2] <= z <= b[2])


def table():
    return json.load(open(FILE, encoding="utf8")) if os.path.exists(FILE) else {}


def tags(place, name):
    """Tags of a lamp: "compte" (looked after), "vue:<room>" (seen from there), "vue:<room>+<door>" (seen when that door is open), "vue:<room>+2" (when at least two are)."""
    t = table().get("%s/%s" % (place, name))
    return [] if t is None else ["compte"] + ["vue:" + v for v in t]


def crosses(a, b, box):
    """Does the segment go through the box?"""
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = b[i] - a[i]
        if abs(d) < 1e-6:
            if not box[0][i] <= a[i] <= box[1][i]:
                return False
            continue
        u, v = (box[0][i] - a[i]) / d, (box[1][i] - a[i]) / d
        t0, t1 = max(t0, min(u, v)), min(t1, max(u, v))
        if t0 > t1:
            return False
    return True


def ready():
    import unreal
    import build_maison as bm
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); every = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    S.clear(); S.update(W=W, doors={}, lamps=[], clear={}, off=[], bare=[], need={}, why={}, at=0)
    for a in every:
        n, t = a.get_actor_label(), [str(q) for q in a.tags]
        if n in PASSAGES:
            o, e, _ = unreal.SystemLibrary.get_component_bounds(next(c for c in a.get_components_by_class(unreal.StaticMeshComponent)))      # not the bounds of the actor: they take in the icon of the editor
            S["doors"][n] = ((o.x - e.x - 1, o.y - e.y - 1, o.z - e.z - 1), (o.x + e.x + 1, o.y + e.y + 1, o.z + e.z + 1))
        if place(a) == "couloir" and isinstance(a, unreal.StaticMeshActor) and not n.startswith("bloc_") and n not in PASSAGES:
            c = a.static_mesh_component                      # its walls stop nobody, unseen blocks do it for them: here the walls count, and not the blocks (one of them closes the window)
            if c.get_editor_property("cast_shadow") and str(c.get_collision_profile_name()) == "NoCollision":
                c.set_collision_profile_name("BlockAll"); S["bare"].append(c)
        if n in PASSAGES or n.startswith("bloc_") or a.get_class().get_name().startswith("BP_") or a.get_editor_property("hidden") or "rechange" in t:
            if a.get_actor_enable_collision():
                a.set_actor_enable_collision(False); S["off"].append(a)
        if isinstance(a, unreal.Light) and not isinstance(a, unreal.DirectionalLight) and not set(FREE) & set(t):
            c, p, f = a.light_component, a.get_actor_location(), a.get_actor_forward_vector(); spot = isinstance(a, unreal.SpotLight)
            S["lamps"].append(dict(key="%s/%s" % (place(a), n), p=p, f=f, r=c.get_editor_property("attenuation_radius"), cos=math.cos(math.radians(c.get_editor_property("outer_cone_angle"))) if spot else 0.0 if isinstance(a, unreal.RectLight) else -2.0))
    S["need"] = {l["key"]: {} for l in S["lamps"]}
    S["seeds"] = [bm.ue(*[c + s for c, s in zip(v[1], SHIFT.get(k, (0, 0, 0)))]) for k, l in bm.CAMERAS.items() for v in l] + [bm.ue(0, y, 1.6) for y in (1, 4, 8)]
    unreal.log("GHRIBA lumieres : %d lamps, doors %s" % (len(S["lamps"]), sorted(S["doors"])))


SHIFT = dict(moulin=(400, 0, 0), source=(-400, 0, 0), foret=(0, 500, 0), ecole=(0, -500, 0))        # these are built far away (enigmes.LOIN)


def place(a):
    return a.get_path_name().split("/")[-1].split(".")[0].lower()


def through(c, face):
    """Does this face let light through? Glass, lace, leaves, and what throws no shadow."""
    import unreal
    k = c.get_path_name()
    if k not in S["clear"]:
        thin = [bool(m) and m.get_base_material().get_editor_property("blend_mode") != unreal.BlendMode.BLEND_OPAQUE for m in c.get_materials()]
        S["clear"][k] = True if not c.get_editor_property("cast_shadow") or (thin and all(thin)) else False if not any(thin) else None
    v = S["clear"][k]
    if v is None:
        m = c.get_material_from_collision_face_index(face); m = m[0] if isinstance(m, tuple) else m
        return bool(m) and m.get_base_material().get_editor_property("blend_mode") != unreal.BlendMode.BLEND_OPAQUE
    return v


def ray(a, b):
    """First solid point from a to b, or None."""
    import unreal
    d = b - a; n = d.length(); d = d * (1 / n) if n else d
    for _ in range(12):
        h = unreal.SystemLibrary.line_trace_single(S["W"], a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h:
            return None
        q = h.to_tuple()
        if not q[10] or not through(q[10], q[15]):
            return q[4]
        a = q[4] + d * 1.0
        if (b - a).dot(d) <= 0:
            return None
    return None                                              # a whole hedge: say it is clear


def walk():
    """Every step a player can stand on, reached on foot from the cameras: S["steps"] = {cell: (eye, [neighbours, doors in between])}."""
    import unreal
    V, seen, todo = unreal.Vector, {}, []
    def floor(x, y, z):                                      # the ground under a point, no more than a tall step away
        g = ray(V(x, y, z), V(x, y, z - 330)); return g.z if g else None
    def cell(x, y, g):
        return (round(x / STEP), round(y / STEP), round(g / 60))
    def add(x, y, g):
        k = cell(x, y, g)
        for dz in (0, 1, -1):
            if (k[0], k[1], k[2] + dz) in seen:
                return (k[0], k[1], k[2] + dz)
        seen[k] = [V(x, y, g + 160), []]; todo.append(k); return k
    for s in S["seeds"]:
        x, y = round(s.x / STEP) * STEP, round(s.y / STEP) * STEP; g = floor(x, y, s.z)
        if g is not None:
            add(x, y, g)
    while todo and len(seen) < 12000:
        k = todo.pop(); e = seen[k][0]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = e.x + dx * STEP, e.y + dy * STEP
            if not any(w[0] <= x <= w[3] and w[1] <= y <= w[4] and w[2] <= e.z <= w[5] for w in WALK):
                continue
            to = V(x, y, e.z)
            if ray(e, to) or ray(V(e.x, e.y, e.z - 75), V(x, y, e.z - 75)):
                continue
            g = floor(x, y, e.z)
            if g is None or abs(g + 160 - e.z) > 60:
                continue
            seen[k][1].append((add(x, y, g), [n for n, b in S["doors"].items() if crosses((e.x, e.y, e.z - 60), (x, y, g + 100), b)]))
    S["steps"] = seen; S["order"] = sorted(seen); random.Random(7).shuffle(S["order"])


def rooms(k):
    """The room of a step and the ones the player can be in before the next look at the lamps, closed doors excepted."""
    out, now, been = set(), {k}, {k}
    for i in range(AHEAD + 1):
        for q in now:
            e = S["steps"][q][0]; out.add(room(e.x, e.y, e.z - 70))
        now = {n for q in now for n, d in S["steps"][q][1] if not d and n not in been and n in S["steps"]}; been |= now
    return out


def calcul(seconds=80):
    import unreal
    t0, V = time.time(), unreal.Vector
    if "order" not in S:
        ready(); walk(); unreal.log("GHRIBA lumieres : %d steps, %s" % (len(S["steps"]), {n: sum(room(e[0].x, e[0].y, e[0].z - 70) == n for e in S["steps"].values()) for n, _, _ in ROOMS}))
        S["rooms"] = {k: rooms(k) for k in S["order"]}; S["least"] = {n: max(3, ENOUGH * 2 * RAYS * sum(n in r for r in S["rooms"].values())) for n, _, _ in ROOMS}
    dice, doors, need = random.Random(S["at"]), S["doors"], S["need"]
    while S["at"] < len(S["order"]):
        if time.time() - t0 > seconds:
            unreal.log("GHRIBA lumieres : %d / %d" % (S["at"], len(S["order"]))); return False
        k = S["order"][S["at"]]; S["at"] += 1; e = S["steps"][k][0]; here = S["rooms"][k]; turn = dice.random() * 6.2832
        near = [l for l in S["lamps"] if any(frozenset() not in need[l["key"]].get(r, ()) for r in here) and abs(l["p"].z - e.z) < 3000 and (l["p"] - e).length() < l["r"] + 3000]
        for i in range(RAYS):
            near = [l for l in near if any(frozenset() not in need[l["key"]].get(r, ()) for r in here)]
            if not near:
                break
            z = 1 - 2 * (i + .5) / RAYS; w = math.sqrt(1 - z * z); u = V(w * math.cos(turn + i * 2.39996), w * math.sin(turn + i * 2.39996), z)
            end = ray(e, e + u * 3000); far = (end - e).length() if end else 3000.0
            for d in (far - 3.0, far * dice.random()):
                if d < 5:
                    continue
                p = e + u * d; D1 = None
                for l in near:
                    v = l["p"] - p; n = v.length()
                    if n > l["r"] or n < 1 or -v.dot(l["f"]) < l["cos"] * n:
                        continue
                    if D1 is None:
                        D1 = [n_ for n_, b in doors.items() if crosses((e.x, e.y, e.z), (p.x, p.y, p.z), b)]
                    q = l["p"]; D = frozenset(D1 + [n_ for n_, b in doors.items() if crosses((p.x, p.y, p.z), (q.x, q.y, q.z), b)])
                    todo = [r for r in here if not any(o <= D for o in need[l["key"]].get(r, ()))]
                    q = q - v * (min(4.0, n * .5) / n)
                    if todo and not ray(p, q) and not ray(q, p):          # both ways: a wall met from behind lets a ray through
                        for r in todo:
                            k_ = (r, l["key"], D); S["why"].setdefault(k_, []).append((e, p))
                            if len(S["why"][k_]) >= S["least"][r]:
                                need[l["key"]][r] = [o for o in need[l["key"]].get(r, ()) if not D <= o] + [D]
    out = {}
    for l, by in need.items():
        t = []
        for r, sets in sorted(by.items()):
            one = {next(iter(o)) for o in sets if len(o) == 1}
            t += [r] if frozenset() in sets else [r + "+" + d for d in sorted(one)] + ([r + "+2"] if any(len(o) > 1 for o in sets) else [])
        out[l] = t
    with open(FILE, "w", encoding="utf8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=0, sort_keys=True)
    for a in S["off"]:
        a.set_actor_enable_collision(True)
    for c in S["bare"]:
        c.set_collision_profile_name("NoCollision")
    unreal.log("GHRIBA lumieres : done, " + ", ".join("%s %d (+%d)" % (n, sum(n in t for t in out.values()), sum(any(q.startswith(n + "+") for q in t) for t in out.values())) for n, _, _ in ROOMS)); S.pop("order"); return True


def poser(save=True):
    """Tags on the lamps of the open levels."""
    import unreal
    n, T = 0, table()
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.Light) and "%s/%s" % (place(a), a.get_actor_label()) in T:
            old = [t for t in a.tags if str(t) != "compte" and not str(t).startswith("vue:")]; new = old + [unreal.Name(t) for t in tags(place(a), a.get_actor_label())]
            if [str(t) for t in new] != [str(t) for t in a.tags]:
                a.modify(); a.set_editor_property("tags", new); n += 1
    unreal.log("GHRIBA lumieres : %d lamps tagged" % n)
    return n, bool(save and unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
