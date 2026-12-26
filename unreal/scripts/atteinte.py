"""Can the player walk to everything? In the editor, on /Game/Maison/Maison, no game running: from the front door, or from where a journey sets him down, his capsule goes everywhere it can, 15 cm at a time.

import atteinte; atteinte.explore("maison"); print(atteinte.bilan("maison"), atteinte.sols("maison"))      # explore() works for SECONDS and returns the places still to look at: call it again until 0
Doors (the old one and the block that shuts it, too), drawers and loose things are looked through: a locked door is the business of enigmes.py, a pot can be pushed away.
"""
import json, math, os, time
import unreal
import enigmes
from build_couloir import ROOT

G, R, LOW, TALL, UP, DROP = 15.0, 23.5, 40.0, 85.0, 26.0, 90.0                # cm: step of the grid, capsule of BP_Joueur (radius, half heights crouched and standing), what it climbs, how far it may fall
DEPARTS = dict(maison=("couloir", (0, .9, 0)), moulin=None, source=None)      # None: where vers=(place, ...) of enigmes.py sets him down
BORDS = dict(maison=(-900, 1300, -4000, 500), moulin=(39000, 41200, -1200, 1000), source=(-41000, -39000, -1200, 1000))      # cm, x and y: no use walking up the whole street, nor the hillside
ETAT = {}
S = unreal.SystemLibrary


def monde():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def tenus():
    """What does not count as an obstacle."""
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_editor_property("hidden") or a.get_actor_label() in ("porte_ancienne", "bloc_05") or a.get_class().get_name().startswith(("BP_Ouvrant", "BP_Libre", "BP_Joueur", "BP_Teryel", "BP_Mariee"))]


class Tour:
    def __init__(s, place):
        s.place, s.w, s.skip, s.seen, s.todo, s.faits, s.sauts = place, monde(), tenus(), {}, [], set(), []
        at = DEPARTS[place] or next(((l, e["vers"][1]) for steps in enigmes.ETAPES.values() for e in steps if e.get("vers") and e["vers"][0] == place for l in [place]), None)
        x, y, z = enigmes.monde(*at); s.start = unreal.Vector(100 * x, -100 * y, 100 * z + LOW + 30); h = s.down(s.start, 200); s.why = "" if h else "no floor at the start"
        if h:
            s.add(s.start.x, s.start.y, h, None)

    def go(s, a, b, half=LOW):
        """-> how far the capsule goes from a to b (0..1), what it meets; None when it is stuck from the start"""
        h = S.capsule_trace_single_by_profile(s.w, a, b, R, half, "Pawn", False, s.skip, unreal.DrawDebugTrace.NONE, True)
        if not h:
            return 1.0, None
        t = h.to_tuple(); return (None if t[1] else t[2]), t

    def down(s, a, far):
        f, t = s.go(a, a - unreal.Vector(0, 0, far))
        if f is None or t is None:
            return None
        z = a.z - f * far
        if max(t[6].z, t[7].z) < .71:                                       # resting on an edge: what counts is the slope under his middle, as for the engine
            h = S.line_trace_single_by_profile(s.w, unreal.Vector(a.x, a.y, z), unreal.Vector(a.x, a.y, z - LOW - 30), "Pawn", False, s.skip, unreal.DrawDebugTrace.NONE, True)
            if not h or h.to_tuple()[7].z < .71:
                return None
        return z

    def add(s, x, y, z, back):
        k = (round(x / G), round(y / G), round(z / 25)); near = [(k[0], k[1], k[2] + d) for d in (0, -1, 1)]
        e = BORDS.get(s.place)
        if any(q in s.seen for q in near) or e and not (e[0] < x < e[1] and e[2] < y < e[3]):
            return
        s.seen[k] = (x, y, z + 2, back); s.todo.append(k)

    def move(s, p, d):
        """A few centimetres sideways, as a walker does them: straight on, or else over a step; then down to the floor. -> where he stands, or None"""
        for h in (0.0, UP):
            if h:
                f, _ = s.go(p, p + unreal.Vector(0, 0, UP)); h = (f or 0) * UP - .5
                if h < 3:
                    return None
            a = p + unreal.Vector(0, 0, h); f, _ = s.go(a, a + d)
            if f == 1.0:
                q = s.down(a + d, h + DROP); return None if q is None else unreal.Vector(a.x + d.x, a.y + d.y, q + 2)
        return None

    def step(s, k):
        x, y, z, _ = s.seen[k]
        for dx, dy in ((G, 0), (-G, 0), (0, G), (0, -G)):
            c = (round((x + dx) / G), round((y + dy) / G), round(z / 25))
            if c in s.seen:
                continue
            p = unreal.Vector(x, y, z)
            for _ in range(3):                                              # by thirds: on low stairs the ceiling comes down as fast as the floor
                p = s.move(p, unreal.Vector(dx / 3, dy / 3, 0))
                if p is None:
                    break
            if p is not None:
                s.add(p.x, p.y, p.z - 2, k)

    def voyages(s):
        """Steps within his reach that set him down somewhere else in this walk."""
        for l, e in etapes(s.place):
            if e.get("vers") and e["vers"][0] in lieux(s.place) and (l, e["nom"]) not in s.faits and s.near(centre(l, e)) <= e.get("portee", enigmes.DEFAUTS["portee"]) - 15:
                s.faits.add((l, e["nom"])); x, y, z = enigmes.monde(*e["vers"][:2]); p = unreal.Vector(100 * x, -100 * y, 100 * z - 30); q = s.down(p, 150); s.sauts.append((e["nom"], q is not None))
                if q is not None:
                    s.add(p.x, p.y, q, None)

    def near(s, c):
        return min(((x - c[0]) ** 2 + (y - c[1]) ** 2 + max(0, z - LOW + 70 - c[2], c[2] - z + LOW - 160) ** 2) ** .5 for x, y, z, _ in s.seen.values()) if c else 1e9


def lieux(place):
    return [l for l in enigmes.ETAPES if l not in ("moulin", "source", "foret", "ecole")] if place == "maison" else [place]


def etapes(place):
    return [(l, e) for l in lieux(place) for e in enigmes.ETAPES.get(l, ())]


PIECES = {}


def centre(l, e):
    """Where a step is, cm; None when its part is nowhere."""
    if e.get("piece"):
        PIECES.update(PIECES or json.load(open(os.path.join(ROOT, "build/unreal/maison.json"), encoding="utf8"))["pieces"]); p = PIECES.get("%s/%s" % (l, e["piece"])); o = enigmes.LOIN.get(l, (0, 0, 0)); return [(a + b) / 2 + 100 * d for a, b, d in zip(*p["monde"], (o[0], -o[1], o[2]))] if p else None
    x, y, z = enigmes.monde(l, e["ou"]); return (100 * x, -100 * y, 100 * z)


def explore(place, seconds=45):
    t = ETAT.get(place) or ETAT.setdefault(place, Tour(place)); t0 = time.time()
    while t.todo and time.time() - t0 < seconds:
        batch, t.todo = t.todo[:200], t.todo[200:]
        for k in batch:
            t.step(k)
        if not t.todo:
            t.voyages()
    return len(t.todo)


def bilan(place):
    """Each step of enigmes.py that belongs to this walk, and how near he gets: (place, step, centimetres from his eyes, reach)."""
    t = ETAT[place]; far = []; todo = etapes(place)
    for l, e in todo:
        c = centre(l, e); d = t.near(c); reach = e.get("portee", enigmes.DEFAUTS["portee"])
        if d > reach - 15:
            far.append((l, e["nom"], round(d), reach) if c else (l, e["nom"], "no part"))
    return dict(points=len(t.seen), etapes=len(todo), trop_loin=far, voyages=t.sauts, bas=round(min(q[2] for q in t.seen.values()) - LOW), pourquoi=t.why)


def chemin(place, x, y, z, every=8):
    """The way he took to the point nearest to (x, y, z), Blender metres, as places to walk through."""
    t = ETAT[place]; k = min(t.seen, key=lambda q: (t.seen[q][0] - 100 * x) ** 2 + (t.seen[q][1] + 100 * y) ** 2 + 4 * (t.seen[q][2] - LOW - 100 * z) ** 2); way = []
    while k:
        way.append(t.seen[k]); k = t.seen[k][3]
    way.reverse(); return [(round(a / 100, 2), round(-b / 100, 2), round((c - LOW) / 100, 2)) for a, b, c, _ in way[::every] + way[-1:]]


def sols(place, margin=100.0):
    """Floors he can stand on whose place would not be loaded in the game, since its zone (build_maison.AREAS) stops short of them: {floor: (points, one of them in metres, Blender axes)}. margin: cm he still has to walk before the edge.
    The 168 points of rue_sol west of the house are fine: a wall stops the lane 40 cm before the edge."""
    t, w, skip, seen, out = ETAT[place], monde(), tenus(), {}, {}            # the level may have been built again since
    for x, y, z, _ in t.seen.values():
        h = S.line_trace_single_by_profile(w, unreal.Vector(x, y, z), unreal.Vector(x, y, z - LOW - 40), "Pawn", False, skip, unreal.DrawDebugTrace.NONE, True); a = h.to_tuple()[9] if h else None
        if not a:
            continue
        p = a.get_outermost().get_name()
        if p not in seen:
            s = unreal.GameplayStatics.get_streaming_level(w, p.split("/")[-1]); seen[p] = [v.get_actor_bounds(False) for v in s.get_editor_property("editor_streaming_volumes") if v] if s else []
        eye = (x, y, z - LOW + 150)
        if seen[p] and not any(all(abs(e - c) <= b - m for e, c, b, m in zip(eye, o.to_tuple(), ext.to_tuple(), (margin, margin, 0))) for o, ext in seen[p]):
            n, q = out.get(a.get_actor_label(), (0, None)); out[a.get_actor_label()] = (n + 1, q or (round(x / 100, 1), round(-y / 100, 1), round((z - LOW) / 100, 1)))
    return out
