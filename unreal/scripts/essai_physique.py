"""Plays with the doors, the drawers and the loose objects of the real living room by itself, inside the open editor.

import essai_physique as e; e.joueur(); e.level(); e.start()       about three minutes; results in build/unreal/captures/physique/essai.json, pictures next to it
level()    /Game/Essais/Physique/Physique: the living room as build_maison makes it, 80 cubes on a slab 30 m away, and a copy of the player with build_physique.viser()
start(only=("tiroir",))   only the tests whose name contains one of these words
"""
import json, math, os, sys, time, traceback
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_joueur as bj, build_physique as bq
from essai_couloir import Run as Base, GS, LES, background

DIR = "/Game/Essais/Physique"
LEVEL = DIR + "/Physique"
OUT = os.path.join(bj.ROOT, "build/unreal/captures/physique")
FAR = (3000.0, 0.0)                                                          # the slab of the cubes
V = unreal.Vector


# ------------------------------------------------------------------ the player and the level
def joueur():
    """A copy of the player that lives here, so that /Game/Joueur is never written. It has no corridor to talk to, so no text on screen either."""
    old, fn, ev = bj.blueprint, bj.func, bj.events; BI, BC = unreal.load_asset("/Game/Joueur/BP_Interaction"), unreal.load_asset("/Game/Joueur/BP_Couloir")

    def alone(t):
        for x, y in (("(Couloir::SetCible :self $Couloir :Cible $Cible)", ""), ("(Couloir::Agir :self $Couloir)", ""), ("(Couloir::GetTitre :self $Couloir)", "false")):
            t = t.replace(x, y)
        while "(if (< (Couloir::" in t:                                      # the noise of the steps, told to the corridor
            a = b = t.index("(if (< (Couloir::"); d = 0
            while True:
                d += (t[b] == "(") - (t[b] == ")"); b += 1
                if not d:
                    break
            t = t[:a] + t[b:]
        return t

    def here(n, *a):
        keep, bj.DIR = bj.DIR, DIR
        try:
            return old(n + "_Essai", *a)
        finally:
            bj.DIR = keep
    bj.blueprint, bj.func, bj.events = here, lambda bp, n, p, t: fn(bp, n, p, alone(t)), lambda bp, t: ev(bp, alone(t))
    try:
        BJ = bj.player(BI, BC); bq.viser(BJ); m = bj.B.get_default_object(BJ).character_movement
        for k, v in bq.PUSH.items():
            m.set_editor_property(k, v)
        BG = bj.blueprint("BP_Partie", unreal.GameModeBase); bj.B.get_default_object(BG).set_editor_property("default_pawn_class", BJ.generated_class())
    finally:
        bj.blueprint, bj.func, bj.events = old, fn, ev
    for b in (BJ, BG):
        bj.B.compile_blueprint(b); bj.EAL.save_loaded_asset(b, False)
    return BG


def level():
    """After joueur()."""
    import build_maison as bm
    BG = unreal.load_asset(DIR + "/BP_Partie_Essai")
    import build_enigmes as be
    old, place = bm.opened, be.place; bm.opened, be.place = lambda path: old(LEVEL), lambda *a: None       # no puzzle here: it needs the corridor
    try:
        lack = bm.level("salon")
    finally:
        bm.opened, be.place = old, place
    act = bm.OF(unreal.EditorActorSubsystem); spawn = bm.spawner(act); cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    bq.nommer(); bm.picture(spawn, (-3, 5, 1)); spawn(unreal.PlayerStart, "depart", V(-150, -447, 95), unreal.Rotator(yaw=180))

    def box(name, at, size, cls=unreal.StaticMeshActor, tags=(), **k):
        a = spawn(cls, name, V(*at), None, "Essai", tags, **k); c = a.get_component_by_class(unreal.StaticMeshComponent); c.set_static_mesh(cube); c.set_world_scale3d(V(*[s / 100 for s in size])); return c
    box("dalle", (FAR[0], FAR[1], -10), (1400, 1400, 20)).set_collision_profile_name("BlockAll"); box("mur", (FAR[0] + 400, FAR[1], 150), (20, 1400, 300)).set_collision_profile_name("BlockAll")
    box("couloir", (-60, -447, -10), (200, 300, 20)).set_collision_profile_name("BlockAll")
    lib = bj.EAL.load_blueprint_class(bq.JEU + "/BP_Libre")
    for i in range(80):
        s = 14 + (i * 7) % 12; box("cube_%02d" % i, (FAR[0] - 200 + 45 * (i % 10), FAR[1] - 160 + 45 * (i // 10), s / 2), (s, s, s), lib, ["libre", "cube"], Masse=.4 + (i % 9) * .5, Son=("bois", "métal", "verre", "terre cuite", "tissu")[i % 5]).set_mobility(unreal.ComponentMobility.MOVABLE)
    l = spawn(unreal.PointLight, "lampe_dalle", V(FAR[0], FAR[1], 400), folder="Essai").light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); l.set_editor_property("intensity", 200.0)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", BG.generated_class())
    LES.save_current_level(); return lack


# ------------------------------------------------------------------ the tests
def dist(a, b):
    return (a - b).length()


class Run(Base):
    def __init__(self, only=()):
        super().__init__(); self.only, self.axis, self.data = only, {}, {}

    def photo(self, n):
        self.console('HighResShot 1280x720 filename="%s/%s.png"' % (OUT.replace("\\", "/"), n))

    def piece(self, name):
        return next(a for a in self.all if unreal.Name("piece:" + name) in a.tags)

    def body(self, a):
        return a.get_component_by_class(unreal.StaticMeshComponent)

    def box(self, a):
        o, e, _ = unreal.SystemLibrary.get_component_bounds(self.body(a)); return o, e

    def g(self, a, n):
        return a.get_editor_property(n)

    def stand(self, x, y, t):                                                # feet on the floor of the place, eyes on t
        z = 87 if x < 2000 else 87; self.me.set_actor_location(V(x, y, z), False, True); e = 162.0
        self.me.set_editor_property("Yaw", math.degrees(math.atan2(t.y - y, t.x - x))); self.me.set_editor_property("Pitch", math.degrees(math.atan2(t.z - e, math.hypot(t.x - x, t.y - y))))

    def move(self, x=0.0, y=0.0):
        """Mouse movement, given again at every image."""
        for k, v in (("MouseX", x), ("MouseY", y)):
            self.console("Input.+key %s %.3f" % (k, v)) if v else self.console("Input.-key %s" % k)

    def until(self, f, most):
        t = 0.0
        while not f() and t < most:
            t += .05; yield .05

    def rest(self, a, most=8):
        yield .3; yield from self.until(lambda: self.g(a, "Etat") == 0, most)

    def pick(self, text):
        return not self.only or any(w in text for w in self.only)

    def play(self):
        self.all = GS.get_all_actors_of_class(self.world(), unreal.Actor); lib = [a for a in self.all if a.get_class().get_name() == "BP_Libre_C"]; ouv = [a for a in self.all if a.get_class().get_name() == "BP_Ouvrant_C"]
        self.lib, self.ouv = lib, ouv; ok, g = self.ok, self.g; begin = {a: (self.body(a).get_world_location(), self.body(a).get_world_rotation()) for a in lib}
        yield 3.0
        moved = sorted(((dist(self.body(a).get_world_location(), p), str(a.tags[-1] if a.tags else a.get_name())) for a, (p, _) in begin.items()), reverse=True)
        ok("au repos : rien ne bouge au lancement", moved[0][0] < .3 and all(g(a, "Etat") == 0 for a in lib), "%d objets, %d ouvrants, plus grand écart %.3f cm (%s), éveillés %d, sans forme de collision %s" % (len(lib), len(ouv), *moved[0], sum(g(a, "Etat") != 0 for a in lib), [str(a.tags[-1]) for a in lib if g(a, "Inerte")]))
        ok("régie des sons unique", len(self.find("BP_Chocs_C")) == 1); self.regie = self.find("BP_Chocs_C")[0]
        # in front of the sideboard: the way its drawers come out
        d = self.piece("buffet_tiroir_c"); r = d.get_actor_rotation(); f = unreal.MathLibrary.greater_greater_vector_rotator(g(d, "Axe"), r) * g(d, "Sens"); self.front = V(f.x, f.y, 0).normal()
        for t in ("porte", "verrou", "main", "gene", "tiroir", "prendre", "lancer", "pousser", "marcher", "cubes"):
            if self.pick(t):
                try:
                    yield from getattr(self, "t_" + t)()
                except StopIteration:
                    pass
                for k in list(self.held):
                    self.key(k, False)
                self.move(); yield .3

    def before(self, a, far=105, side=0.0):                                  # stands before a part of the sideboard, looking at its middle
        o, e = self.box(a); s = V(-self.front.y, self.front.x, 0); o = o + self.front * (abs(self.front.x) * e.x + abs(self.front.y) * e.y - 1); p = o + self.front * far + s * side; self.stand(p.x, p.y, o); return o

    def t_porte(self):
        ok, g = self.ok, self.g
        for n in ("buffet_porte_c", "buffet_porte_d", "buffet_porte_g"):
            a = self.piece(n); self.before(a, 125); yield .4
            ok("vise : " + n, self.p("Cible") == a and "Ouvrir" in self.p("Invite"), "%s | %s" % (self.p("Invite"), self.p("Cible") and self.p("Cible").tags))
            t = GS.get_time_seconds(self.world()); yield from self.tap("E"); top = 0.0
            for _ in range(60):
                top = max(top, abs(g(a, "Vit"))); yield .05
                if g(a, "Etat") == 0:
                    break
            t = GS.get_time_seconds(self.world()) - t; yaw = abs(unreal.MathLibrary.normalized_delta_rotator(a.get_actor_rotation(), g(a, "Repos")).yaw)
            ok("course complète : " + n, abs(g(a, "Pos") - g(a, "Fin")) < .1 and abs(yaw - g(a, "Fin")) < 1, "%.1f / %.0f°, vue %.1f°, %.1f s, vitesse %.0f°/s, chocs %d" % (g(a, "Pos"), g(a, "Fin"), yaw, t, top, g(a, "Chocs")))
        self.photo("1_buffet_ouvert"); yield .6
        for n in ("buffet_porte_c", "buffet_porte_d", "buffet_porte_g"):
            a = self.piece(n); self.before(a, 150); yield .4; yield from self.tap("E"); yield from self.rest(a); ok("se referme : " + n, g(a, "Pos") == 0, "%.2f, visait %s" % (g(a, "Pos"), self.p("Cible") and self.p("Cible").tags))

    def t_verrou(self):
        a = self.piece("buffet_porte_c"); a.set_editor_property("Verrou", True); self.before(a, 120); yield .4; yield from self.tap("E"); top, seen = 0.0, False
        for _ in range(14):
            top = max(top, self.g(a, "Pos")); seen |= self.g(a, "Etat") == 3; yield .05
        yield .4; self.ok("verrou : la porte cogne et reste fermée", seen and 0 < top < 3 and self.g(a, "Pos") == 0 and self.g(a, "Etat") == 0, "débattement %.2f°, finit à %.2f°" % (top, self.g(a, "Pos"))); a.set_editor_property("Verrou", False)

    def t_main(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_porte_c"); self.before(a, 115); yield .4; yaw = self.p("Yaw"); self.key("E", True); yield .5
        ok("E tenu : la main prend la porte", g(a, "Etat") == 2 and self.p("Fige") and self.p("Tient"), "état %d" % g(a, "Etat")); path = []
        for k in range(70):                                                  # pull towards oneself, slowly
            self.move(0, -1.2); yield .03; path.append(g(a, "Pos"))
        self.move(); yield .3; half = g(a, "Pos"); ok("à la main : s'ouvre lentement", 8 < half and max((b - c for b, c in zip(path[1:], path)), default=0) < 6, "%.0f° après %d petits gestes, son %s" % (half, len(path), bool(g(a, "Voix"))))
        ok("la vue ne tourne pas pendant ce temps", abs(self.p("Yaw") - yaw) < .01, self.p("Yaw") - yaw); self.key("E", False); yield .5
        ok("lâchée : elle reste où elle est", g(a, "Etat") == 0 and abs(g(a, "Pos") - half) < 4 and not self.p("Tient"), "%.0f°" % g(a, "Pos")); self.photo("2_a_la_main"); yield .4
        yield from self.tap("E"); yield from self.rest(a)
        if g(a, "Pos") > 1:
            self.before(a, 140); yield .3; yield from self.tap("E"); yield from self.rest(a)
        ok("refermée d'un appui", g(a, "Pos") == 0, g(a, "Pos"))

    def t_gene(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_porte_c"); o, e = self.box(a); self.before(a, 34); yield .4; yield from self.tap("E"); yield .9; p = self.me.get_actor_location(); q = g(a, "Pos")
        ok("arrêtée par le joueur", 0 <= q < g(a, "Fin") * .8, "%.0f / %.0f°" % (q, g(a, "Fin"))); yield .5
        ok("le joueur n'est pas poussé", dist(self.me.get_actor_location(), p) < 1.5, "%.2f cm" % dist(self.me.get_actor_location(), p)); w = o + self.front * 150; self.stand(w.x, w.y, o); yield from self.rest(a)
        ok("repart quand la voie est libre", abs(g(a, "Pos") - g(a, "Fin")) < .1, "%.0f°" % g(a, "Pos")); yield from self.tap("E"); yield from self.rest(a)
        if g(a, "Pos") > 1:
            self.before(a, 150); yield .3; yield from self.tap("E"); yield from self.rest(a)
        c = self.piece("chaise_salon"); b = self.body(c); keep = (b.get_world_location(), b.get_world_rotation()); low = b.get_world_location().z; _, ce = self.box(c)
        at = o + self.front * (ce.x + 14); b.set_world_location(V(at.x, at.y, low + .5), False, True); yield .8; self.before(a, 170, 60); yield .2; a.call_method("Aller", (1.0, 1.0)); yield 1.6
        ok("arrêtée par une chaise", 0 <= g(a, "Pos") < g(a, "Fin") * .9, "%.0f / %.0f°, chaise à %.0f cm" % (g(a, "Pos"), g(a, "Fin"), dist(b.get_world_location(), o))); self.photo("3_chaise_devant"); yield .4
        b.set_world_location_and_rotation(keep[0], keep[1], False, True); yield from self.rest(a, 5); a.call_method("Aller", (0.0, 1.0)); yield from self.rest(a)

    def t_tiroir(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_tiroir_c"); self.before(a, 100); yield .4; ok("vise : tiroir", self.p("Cible") == a, self.p("Invite")); yield from self.tap("E"); yield from self.rest(a)
        ok("tiroir : course complète", abs(g(a, "Pos") - g(a, "Fin")) < .05 and dist(a.get_actor_location(), g(a, "Depart")) > g(a, "Fin") - .1, "%.1f / %.0f cm" % (g(a, "Pos"), g(a, "Fin")))
        v = self.piece("verre_1"); b = self.body(v); keep = b.get_world_location(); o, e = self.box(a); _, ve = self.box(v); b.set_world_location(V(o.x, o.y, o.z + 6), False, True); b.wake_rigid_body(); yield 1.6; z = b.get_world_location().z
        ok("un verre posé dans le tiroir y reste", o.z - e.z < z < o.z + 12, "%.1f cm au-dessus du fond" % (z - ve.z - o.z + e.z)); self.photo("4_tiroir"); yield .4
        self.before(a, 125); yield .3; rel = b.get_world_location() - a.get_actor_location(); yield from self.tap("E"); yield from self.rest(a); now = b.get_world_location() - a.get_actor_location()
        ok("il part avec le tiroir", g(a, "Pos") == 0 and dist(rel, now) < .5 and v.get_attach_parent_actor() == a, "écart %.2f cm, tiroir %.1f" % (dist(rel, now), g(a, "Pos")))
        self.before(a, 100); yield .3; yield from self.tap("E"); yield from self.rest(a); p = b.get_world_location(); self.stand(p.x + self.front.x * 45, p.y + self.front.y * 45, p); yield .4
        ok("vise le verre dans le tiroir", self.p("Cible") == v, self.p("Invite")); yield from self.tap("E"); yield .8; ok("repris du tiroir", g(v, "Etat") == 2 and not v.get_attach_parent_actor(), g(v, "Etat")); self.photo("5_verre_en_main"); yield .4
        yield from self.tap("LeftMouseButton"); yield .3; b.set_world_location(keep, False, True); a.call_method("Aller", (0.0, 1.0)); yield from self.rest(a)

    def t_prendre(self):
        ok, g = self.ok, self.g; v = self.piece("vase"); b = self.body(v); p = b.get_world_location(); q0 = b.get_world_rotation()
        spots = [(p.x + 95 * math.cos(t), p.y + 95 * math.sin(t)) for t in [math.atan2(self.front.y, self.front.x) + k * .5 for k in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6)]]
        for x, y in spots:                                                   # a free place from which it can be seen
            self.stand(x, y, p); yield .35
            if self.p("Cible") == v:
                break
        ok("vise : vase", self.p("Cible") == v, self.p("Invite")); yield from self.tap("E"); yield 1.0; cam = next(c for c in self.me.get_components_by_class(unreal.CameraComponent))
        ok("pris en main", g(v, "Etat") == 2 and self.p("Tient") and dist(b.get_world_location(), cam.get_world_location()) < 85, "à %.0f cm des yeux | %s" % (dist(b.get_world_location(), cam.get_world_location()), self.p("Invite"))); self.photo("6_vase_en_main"); yield .5
        yaw = self.p("Yaw"); self.key("RightMouseButton", True); yield .8; r0 = b.get_world_rotation()
        for _ in range(12):
            self.move(1.5, .4); yield .03
        self.move(); yield .2; turned = abs(unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), r0).yaw)
        ok("examiné : tourne avec la souris, la vue reste", turned > 8 and abs(self.p("Yaw") - yaw) < .01, "%.0f°, à %.0f cm" % (turned, dist(b.get_world_location(), cam.get_world_location()))); self.photo("7_vase_examine"); yield .5; self.key("RightMouseButton", False); yield .9
        at = p; self.stand(self.me.get_actor_location().x, self.me.get_actor_location().y, V(at.x, at.y, at.z - self.box(v)[1].z)); yield .5; yield from self.tap("E"); yield from self.rest(v); tilt = unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), q0)
        ok("reposé debout, au même endroit", g(v, "Etat") == 0 and dist(b.get_world_location(), at) < 9 and abs(tilt.pitch) + abs(tilt.roll) < 3 and not self.p("Tient"), "à %.1f cm, hauteur %+.1f, penché %.1f°" % (dist(b.get_world_location(), at), b.get_world_location().z - at.z, abs(tilt.pitch) + abs(tilt.roll))); self.photo("8_vase_repose"); yield .4

    def t_lancer(self):
        ok, g = self.ok, self.g; v = self.piece("vase"); b = self.body(v); p = b.get_world_location(); r = b.get_world_rotation()
        if self.p("Cible") != v:
            yield from self.t_find(v)
        yield from self.tap("E"); yield .8; q = self.me.get_actor_location(); self.stand(q.x, q.y, q + self.front * 200 + V(0, 0, 40)); yield .6; n = self.regie.get_editor_property("Nombre"); yield from self.tap("LeftMouseButton"); speed = b.get_physics_linear_velocity().length(); top = 0.0
        for _ in range(12):
            top = max(top, g(v, "Dernier")); yield .1
        yield from self.rest(v, 10); w = b.get_world_location(); _, e = self.box(v)
        ok("lancé : vole, cogne, s'arrête sur le sol", g(v, "Etat") == 0 and dist(w, p) > 60 and -2 < w.z - e.z < 60, "parti à %.0f cm/s, arrêté à %.0f cm, bas à %.1f cm du sol, chocs %d, le plus fort %.0f cm/s, sons %d" % (speed, dist(w, p), w.z - e.z, g(v, "Chocs"), top, self.regie.get_editor_property("Nombre") - n))
        ok("le bruit est noté pour Teryel", self.regie.get_editor_property("Portee") > 400, "entendu à %.0f cm" % self.regie.get_editor_property("Portee")); b.set_world_location_and_rotation(p, r, False, True); yield .5

    def t_find(self, a):
        p, _ = self.box(a)
        for k in range(12):
            t = math.atan2(self.front.y, self.front.x) + (k + 1) // 2 * .5 * (-1) ** k; self.stand(p.x + 95 * math.cos(t), p.y + 95 * math.sin(t), p); yield .35
            if self.p("Cible") == a:
                break

    def t_pousser(self):
        ok, g = self.ok, self.g; c = self.piece("chaise_salon"); b = self.body(c); yield from self.t_find(c); ok("chaise : trop grande, on la pousse", self.p("Cible") == c and "Pousser" in self.p("Invite"), self.p("Invite")); p = b.get_world_location(); r = b.get_world_rotation()
        yield from self.tap("E"); yield from self.rest(c); t = unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), r); ok("chaise poussée : glisse sans tomber", 3 < dist(p, b.get_world_location()) < 160, "%.0f cm, penchée de %.0f°" % (dist(p, b.get_world_location()), abs(t.pitch) + abs(t.roll))); b.set_world_location_and_rotation(p, r, False, True); yield .5

    def t_marcher(self):
        ok, g = self.ok, self.g; a = [x for x in self.lib if unreal.Name("cube") in x.tags]; row = a[40:50]; y = self.body(row[0]).get_world_location().y; x = self.body(row[0]).get_world_location().x; p = {c: self.body(c).get_world_location() for c in row}
        self.stand(x - 90, y, V(x + 300, y, 150)); yield .4; self.key("W", True); top = 0.0
        for _ in range(60):
            top = max(top, max(self.body(c).get_physics_linear_velocity().length() for c in row)); yield .05
        self.key("W", False); q = self.me.get_actor_location(); ok("marcher dans les objets les écarte sans les projeter", top < 420 and q.x > x + 60, "vitesse la plus forte %.0f cm/s, joueur avancé de %.0f cm, déplacés %d" % (top, q.x - x + 90, sum(dist(self.body(c).get_world_location(), p[c]) > 2 for c in row))); yield .5

    def t_cubes(self):
        ok, g = self.ok, self.g; a = [x for x in self.lib if unreal.Name("cube") in x.tags]; self.stand(FAR[0] - 420, FAR[1], V(FAR[0], FAR[1], 60)); yield 1.0

        def pace(seconds):
            self.ms = []; yield seconds; m = sorted(self.ms); self.data["ms"] = (m[len(m) // 2], m[int(len(m) * .95)])
        yield from pace(3.0); still = self.data["ms"]
        for c in a:
            c.set_actor_tick_enabled(False)
        yield .3; yield from pace(3.0); none = self.data["ms"]
        for c in a:
            c.set_actor_tick_enabled(True)
        n = self.regie.get_editor_property("Nombre")
        for i, c in enumerate(a):
            self.body(c).wake_rigid_body(); self.body(c).set_physics_linear_velocity(V((i % 7 - 3) * 40, (i % 5 - 2) * 40, 330 + i % 9 * 20))
        yield from pace(1.6); fly = self.data["ms"]; self.photo("9_80_objets"); yield 7.0; low = min(self.body(c).get_world_location().z for c in a); awake = sum(g(c, "Etat") != 0 for c in a)
        ok("80 objets jetés en l'air : aucun ne passe sous le sol", low > 3, "le plus bas %.1f cm, encore en mouvement %d, sons joués %d" % (low, awake, self.regie.get_editor_property("Nombre") - n)); ok("80 objets : tous rendormis", awake == 0, awake)
        ok("80 objets : fluidité", fly[0] < still[0] * 1.35 + 2, "image médiane %.1f ms au repos (%.1f sans leur programme), %.1f ms tous en vol (95 %% : %.1f)" % (still[0], none[0], fly[0], fly[1]))

    # ---- same clock as the corridor, other file, and no corridor to look for
    def tick(self, dt):
        try:
            if not self.world() or not GS.get_player_pawn(self.world(), 0):
                if self.last or time.time() - self.t0 > 60:
                    self.ok("la partie va au bout", False, "arrêtée après : " + (self.checks[-1]["essai"] if self.checks else "rien")); self.end()
                return
            if not hasattr(self, "me"):
                self.me = GS.get_player_pawn(self.world(), 0); self.steps = self.play()
            now, game = time.time(), GS.get_time_seconds(self.world())
            if self.last:
                self.ms.append((now - self.last) * 1000)
            self.last = now
            if game >= self.next:
                self.next = game + next(self.steps)
        except StopIteration:
            self.end()
        except BaseException:
            self.ok("script", False, traceback.format_exc()[-900:]); self.end()

    def end(self):
        unreal.unregister_slate_post_tick_callback(self.handle); background(True)
        for k in list(self.held):
            self.key(k, False)
        json.dump(dict(duree=round(time.time() - self.t0), reussis=sum(x["ok"] for x in self.checks), total=len(self.checks), essais=self.checks), open(os.path.join(OUT, "essai.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1); LES.editor_request_end_play()


def start(only=()):
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "essai.json")
    if os.path.exists(f):
        os.remove(f)
    background(False); LES.load_level(LEVEL); r = Run(only); r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r
