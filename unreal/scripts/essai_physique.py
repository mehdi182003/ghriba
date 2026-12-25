"""Plays with the doors, the drawers and the loose objects of the real living room by itself, inside the open editor.

import essai_physique as e; e.level(); e.start()       about three minutes; results in build/unreal/captures/physique/essai.json, pictures next to it
level()    /Game/Essais/Physique/Physique: the living room as build_maison makes it, 80 cubes on a slab 30 m away, the real player, and a BP_Couloir that stands still (no title, no story)
start(only=("tiroir",))   only the tests whose name contains one of these words
tour(("cuisine",))        in the real house, place by place: does anything move by itself, does every door and drawer open to the end and shut again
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


def quiet(on, kept=[]):
    """The tests play without a sound, then the setting of the editor comes back."""
    d = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
    if on and not kept:
        kept.append(d.get_editor_property("EnableGameSound"))
    if on or kept:
        d.set_editor_property("EnableGameSound", False if on else kept.pop())



# ------------------------------------------------------------------ the level
def level():
    import build_maison as bm
    import build_enigmes as be
    old, place = bm.opened, be.place; bm.opened, be.place = lambda path: old(LEVEL), lambda *a: None       # no puzzle here: it needs the corridor
    try:
        lack = bm.level("salon")
    finally:
        bm.opened, be.place = old, place
    act = bm.OF(unreal.EditorActorSubsystem); spawn = bm.spawner(act); cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    bq.nommer(); bm.picture(spawn, (-3, 5, 1)); spawn(bj.EAL.load_blueprint_class("/Game/Joueur/BP_Couloir"), "couloir_muet", V(0, 0, 0), None, "Essai"); spawn(unreal.PlayerStart, "depart", V(-150, -447, 95), unreal.Rotator(yaw=180))

    def box(name, at, size, cls=unreal.StaticMeshActor, tags=(), **k):
        a = spawn(cls, name, V(*at), None, "Essai", tags, **k); c = a.get_component_by_class(unreal.StaticMeshComponent); c.set_static_mesh(cube); c.set_world_scale3d(V(*[s / 100 for s in size])); return c
    box("dalle", (FAR[0], FAR[1], -10), (1400, 1400, 20)).set_collision_profile_name("BlockAll"); box("mur", (FAR[0] + 400, FAR[1], 150), (20, 1400, 300)).set_collision_profile_name("BlockAll")
    box("couloir", (-60, -447, -10), (200, 300, 20)).set_collision_profile_name("BlockAll")
    lib = bj.EAL.load_blueprint_class(bq.JEU + "/BP_Libre")
    for i in range(80):
        s = 14 + (i * 7) % 12; box("cube_%02d" % i, (FAR[0] - 200 + 45 * (i % 10), FAR[1] - 160 + 45 * (i // 10), s / 2), (s, s, s), lib, ["libre", "cube"], Masse=.4 + (i % 9) * .5, Son=("bois", "métal", "verre", "terre cuite", "tissu")[i % 5]).set_mobility(unreal.ComponentMobility.MOVABLE)
    l = spawn(unreal.PointLight, "lampe_dalle", V(FAR[0], FAR[1], 400), folder="Essai").light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); l.set_editor_property("intensity", 200.0)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property("default_game_mode", bj.EAL.load_blueprint_class("/Game/Joueur/BP_Partie"))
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
        self.lib, self.ouv = lib, ouv; ok, g = self.ok, self.g; self.hall = self.find("BP_Couloir_C")[0]; self.hall.set_actor_tick_enabled(False)
        for k, v in dict(Essai=True, Titre=False, Temps=100.0, Noir=0.0, NoirBut=0.0, Message="", Aide="").items():
            self.hall.set_editor_property(k, v)
        begin = {a: (self.body(a).get_world_location(), self.body(a).get_world_rotation()) for a in lib}
        yield 3.0
        moved = sorted(((dist(self.body(a).get_world_location(), p), str(a.tags[-1] if a.tags else a.get_name())) for a, (p, _) in begin.items()), reverse=True)
        ok("au repos : rien ne bouge au lancement", moved[0][0] < .3 and all(g(a, "Etat") == 0 for a in lib), "%d objets, %d ouvrants, plus grand écart %.3f cm (%s), éveillés %d, sans forme de collision %s" % (len(lib), len(ouv), *moved[0], sum(g(a, "Etat") != 0 for a in lib), [str(a.tags[-1]) for a in lib if g(a, "Inerte")]))
        ok("régie des sons unique", len(self.find("BP_Chocs_C")) == 1); self.regie = self.find("BP_Chocs_C")[0]
        # in front of the sideboard: the way its drawers come out
        d = self.piece("buffet_tiroir_c"); r = d.get_actor_rotation(); f = unreal.MathLibrary.greater_greater_vector_rotator(g(d, "Axe"), r) * g(d, "Sens"); self.front = V(f.x, f.y, 0).normal()
        for t in ("porte", "verrou", "forcer", "main", "gene", "tiroir", "prendre", "lancer", "pousser", "marcher", "cubes", "enfoncer", "passage", "pas_lourds", "monte"):
            if self.pick(t):
                try:
                    yield from getattr(self, "t_" + t)()
                except StopIteration:
                    pass
                for k in list(self.held):
                    self.key(k, False)
                self.move(); yield .3

    def before(self, a, far=105, side=0.0):                                  # stands before a part of the sideboard, looking at its middle
        o, e = self.box(a); s = V(-self.front.y, self.front.x, 0); o = o + self.front * ((abs(self.front.x) * e.x + abs(self.front.y) * e.y - 1) * self.g(a, "Glisse")); p = o + self.front * far + s * side; self.stand(p.x, p.y, o); return o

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
        a = self.piece("buffet_porte_c"); a.set_editor_property("Verrou", True); self.before(a, 120); yield .4; self.key("E", True); yield 0; self.key("E", False); top, seen = 0.0, False
        for _ in range(40):
            top = max(top, self.g(a, "Pos")); seen |= self.g(a, "Etat") == 3; yield .015
        yield .4; self.ok("verrou : la porte cogne et reste fermée", seen and .4 < top < 3 and self.g(a, "Pos") == 0 and self.g(a, "Etat") == 0, "débattement %.2f°, finit à %.2f°" % (top, self.g(a, "Pos"))); a.set_editor_property("Verrou", False)

    def t_forcer(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_porte_c"); self.before(a, 150); yield .3; self.hall.set_editor_property("BruitForce", 0.0); a.call_method("Forcer"); t = GS.get_time_seconds(self.world())
        yield from self.until(lambda: g(a, "Pos") > .95 * g(a, "Fin"), 3); t = GS.get_time_seconds(self.world()) - t; far = self.hall.get_editor_property("BruitForce")
        ok("Forcer : ouverte d'un coup", g(a, "Pos") > .95 * g(a, "Fin") and t < .6, "%.2f s, %.0f°" % (t, g(a, "Pos"))); ok("Forcer : son propre bruit ne l'attire pas", far < 1, "%.0f cm, à %.0f cm de la charnière" % (far, dist(self.hall.get_editor_property("Bruit"), a.get_actor_location())))
        yield from self.rest(a); a.call_method("Aller", (0.0, 1.0)); yield from self.rest(a); a.set_editor_property("Verrou", True); a.call_method("Forcer"); yield .6; ok("Forcer : rien si verrouillée", g(a, "Pos") == 0, g(a, "Pos")); a.set_editor_property("Verrou", False)

    def t_enfoncer(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_porte_c"); o = self.before(a, 170, 50); yield .3; a.set_editor_property("Verrou", True); a.set_editor_property("Tenue", 4.0); self.hall.set_editor_property("BruitForce", 0.0); at = o + self.front * 60; path = []; seen = []
        for k in range(4):
            a.call_method("Enfoncer", (1.0, at)); top = 0.0
            for _ in range(30):
                top = max(top, g(a, "Pos")); seen.append(g(a, "Pos")); yield .02
                if k == 3 and _ == 5:
                    self.photo("10_porte_enfoncee")
            path.append((round(top, 1), g(a, "Verrou")))
        ok("porte verrouillée : tient trois coups, cède au quatrième", all(.4 < p < 5 and v for p, v in path[:3]) and not path[3][1] and path[3][0] > 90 and g(a, "Casse"), path); last = seen[-30:]; shake = last[next((i for i, v in enumerate(last) if v > 98), 0):]; yield 2.0; b = self.piece("buffet_porte_g"); b.set_editor_property("Verrou", True); b.set_editor_property("Solide", True)
        for k in range(6):
            b.call_method("Enfoncer", (1.0, at)); yield .1
        yield .8; ok("un verrou de l'histoire ne cède jamais", g(b, "Verrou") and g(b, "Pos") < .1, "%.1f°" % g(b, "Pos")); b.set_editor_property("Verrou", False); b.set_editor_property("Solide", False)
        ok("elle claque, vibre et s'arrête grande ouverte", max(shake) - min(shake) > 1 and g(a, "Etat") == 0 and abs(g(a, "Pos") - g(a, "Fin")) < .1, "tremble de %.1f°, finit à %.0f°" % (max(shake) - min(shake), g(a, "Pos")))
        ok("son propre vacarme ne l'attire pas", self.hall.get_editor_property("BruitForce") < 1, self.hall.get_editor_property("BruitForce")); a.set_editor_property("Casse", False); a.set_editor_property("Tenue", 4.0); a.call_method("Aller", (0.0, 1.0)); yield from self.rest(a)

    def sweep(self, a, b, speed, parts, photo=None):
        """Teryel's body goes from a to b; returns the highest speed seen among the parts."""
        d = b - a; n = d.normal(); t0 = GS.get_time_seconds(self.world()); top = 0.0; shot = False
        while True:
            x = (GS.get_time_seconds(self.world()) - t0) * speed
            if x > d.length():
                return top
            self.regie.call_method("Passer", (a + n * x, n * speed, 45.0, 110.0)); top = max([top] + [self.body(c).get_physics_linear_velocity().length() for c in parts])
            if photo and not shot and x > d.length() * .75:
                shot = True; self.photo(photo)
            yield 0

    def t_passage(self):
        ok, g = self.ok, self.g; c = self.piece("chaise_salon"); b = self.body(c); keep = (b.get_world_location(), b.get_world_rotation()); o, _ = self.box(c); lib = [x for x in self.lib if unreal.Name("cube") not in x.tags]; p0 = {x: self.body(x).get_world_location() for x in lib}
        for speed, n in ((130.0, "marche"), (420.0, "course")):
            p = b.get_world_location(); r0 = b.get_world_rotation(); w = o + self.front * 150 + V(-self.front.y, self.front.x, 0) * 130; self.stand(w.x, w.y, o); yield .4
            s = V(-self.front.y, self.front.x, 0); top = yield from self.sweep(V(o.x, o.y, 110) - s * 130, V(o.x, o.y, 110) + s * 130, speed, [c], "11_chaise_" + n); yield from self.rest(c, 6); t = unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), r0)
            ok("Teryel bouscule la chaise (%s)" % n, dist(p, b.get_world_location()) > 15 and top < 700 and g(c, "Etat") == 0, "%.0f cm, penchée de %.0f°, vitesse la plus forte %.0f cm/s, arrêtée %s" % (dist(p, b.get_world_location()), abs(t.pitch) + abs(t.roll), top, g(c, "Etat") == 0)); b.set_world_location_and_rotation(keep[0], keep[1], False, True); yield .6
        a = [x for x in self.lib if unreal.Name("cube") in x.tags]; self.stand(FAR[0] - 420, FAR[1], V(FAR[0], FAR[1], 60)); yield .5; p = {x: self.body(x).get_world_location() for x in a}
        near = [x for x in a if abs(p[x].y - FAR[1]) < 50]; top = yield from self.sweep(V(FAR[0] - 330, FAR[1], 110), V(FAR[0] + 330, FAR[1], 110), 420.0, a, "12_cubes_course"); yield 5.0; gone = sum(dist(self.body(x).get_world_location(), p[x]) > 10 for x in near)
        ok("elle traverse les objets sans être gênée", gone >= .7 * len(near) and top < 800 and min(self.body(x).get_world_location().z for x in a) > 3 and all(g(x, "Etat") == 0 for x in a), "écartés %d sur %d, vitesse la plus forte %.0f cm/s, encore éveillés %d" % (gone, len(near), top, sum(g(x, "Etat") != 0 for x in a)))

    def t_pas_lourds(self):
        ok, g = self.ok, self.g; v = self.piece("vase"); o = self.body(v).get_world_location(); at = o + self.front * 110; at = V(at.x, at.y, 110); lib = [x for x in self.lib if unreal.Name("cube") not in x.tags]; p = {x: self.body(x).get_world_location() for x in lib}
        far = o + self.front * 230; self.stand(far.x, far.y, V(o.x, o.y, 170)); yield .5; n = self.regie.get_editor_property("Nombre"); awake = 0
        for k in range(6):
            self.regie.call_method("Pas", (at, 1.0)); yield .12; awake = max(awake, sum(g(x, "Etat") == 1 for x in lib)); yield .4
            if k == 0:                                                       # where the lamp shines, to look at it
                w = o + self.front * 60; self.regie.call_method("Poussiere", (V(w.x, w.y, 283), 1.0)); yield .3
                for i in range(3):
                    self.photo("13_poussiere_%d" % i); yield .45
        dust = len(self.find("BP_Poussiere_C")); yield 3.4; worst = max((round(dist(self.body(x).get_world_location(), p[x]), 2), str(x.tags[-1])) for x in lib)
        ok("ses pas font trembler ce qui est proche", awake > 3 and dust > 0, "éveillés %d, tintements %d, chutes de poussière %d" % (awake, self.regie.get_editor_property("Nombre") - n, dust)); ok("tout se rendort, rien n'a bougé de place", all(g(x, "Etat") == 0 for x in lib) and worst[0] < 2 and not self.find("BP_Poussiere_C"), "éveillés %d, plus grand écart %s, poussières %d" % (sum(g(x, "Etat") != 0 for x in lib), worst, len(self.find("BP_Poussiere_C"))))

    def t_main(self):
        ok, g = self.ok, self.g; a = self.piece("buffet_porte_c"); self.before(a, 115); yield .4; yaw = self.p("Yaw"); self.key("E", True); yield .8
        ok("E tenu : la main prend la porte", g(a, "Etat") == 2 and self.p("Fige") and self.p("Tient"), "état %d" % g(a, "Etat")); path = []
        for k in range(70):                                                  # pull towards oneself, slowly
            self.move(0, -1.2); yield .03; path.append(g(a, "Pos"))
        self.move(); yield .3; half = g(a, "Pos"); ok("à la main : s'ouvre lentement", 8 < half and max((b - c for b, c in zip(path[1:], path)), default=0) < 6, "%.0f° après %d petits gestes, son %s" % (half, len(path), bool(g(a, "Voix"))))
        ok("la vue ne tourne pas pendant ce temps", abs(self.p("Yaw") - yaw) < .01, self.p("Yaw") - yaw); self.key("E", False); yield .8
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
        seen = []
        for h in (45, 70, 100):
            p = b.get_world_location(); self.stand(p.x + self.front.x * h, p.y + self.front.y * h, p); yield .35; seen.append(self.p("Cible") == v)
        ok("invisible à travers le tiroir fermé", not any(seen), seen)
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
            self.move(20, 4); yield .03
        self.move(); yield .2; turned = abs(unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), r0).yaw)
        ok("examiné : tourne avec la souris, la vue reste", turned > 8 and abs(self.p("Yaw") - yaw) < .01, "%.0f°, à %.0f cm" % (turned, dist(b.get_world_location(), cam.get_world_location()))); self.photo("7_vase_examine"); yield .5; self.key("RightMouseButton", False); yield .9
        at = p; self.stand(self.me.get_actor_location().x, self.me.get_actor_location().y, V(at.x, at.y, at.z - self.box(v)[1].z)); yield .5; yield from self.tap("E"); yield from self.rest(v); tilt = unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), q0)
        ok("reposé debout, au même endroit", g(v, "Etat") == 0 and dist(b.get_world_location(), at) < 9 and abs(tilt.pitch) + abs(tilt.roll) < 3 and not self.p("Tient"), "à %.1f cm, hauteur %+.1f, penché %.1f°" % (dist(b.get_world_location(), at), b.get_world_location().z - at.z, abs(tilt.pitch) + abs(tilt.roll))); self.photo("8_vase_repose"); yield .4

    def t_lancer(self):
        ok, g = self.ok, self.g; v = self.piece("vase"); b = self.body(v); p = b.get_world_location(); r = b.get_world_rotation()
        if self.p("Cible") != v:
            yield from self.t_find(v)
        yield from self.tap("E"); yield .8; q = self.me.get_actor_location(); self.stand(q.x, q.y, q + self.front * 200 + V(0, 0, 40)); yield .6; n = self.regie.get_editor_property("Nombre"); self.hall.set_editor_property("BruitForce", 0.0); yield from self.tap("LeftMouseButton"); speed = b.get_physics_linear_velocity().length(); top = 0.0
        for _ in range(12):
            top = max(top, g(v, "Dernier")); yield .1
        yield from self.rest(v, 10); w = b.get_world_location(); _, e = self.box(v); q = b.get_closest_point_on_collision(V(w.x, w.y, w.z - 500)); low = q[1].z if isinstance(q, tuple) else q.z
        ok("lancé : vole, cogne, s'arrête sur le sol", g(v, "Etat") == 0 and dist(w, p) > 60 and -1 < low < 60, "parti à %.0f cm/s, arrêté à %.0f cm, bas à %.1f cm du sol, chocs %d, le plus fort %.0f cm/s, sons %d" % (speed, dist(w, p), low, g(v, "Chocs"), top, self.regie.get_editor_property("Nombre") - n))
        ok("le bruit est noté pour Teryel", self.hall.get_editor_property("BruitForce") > 400, "entendu à %.0f cm" % self.hall.get_editor_property("BruitForce")); b.set_world_location_and_rotation(p, r, False, True); yield .5

    def t_find(self, a):
        p, _ = self.box(a)
        for k in range(12):
            t = math.atan2(self.front.y, self.front.x) + (k + 1) // 2 * .5 * (-1) ** k; self.stand(p.x + 95 * math.cos(t), p.y + 95 * math.sin(t), p); yield .35
            if self.p("Cible") == a:
                break

    def t_pousser(self):
        ok, g = self.ok, self.g; c = self.piece("chaise_salon"); b = self.body(c); yield from self.t_find(c); ok("chaise : trop grande, on la pousse", self.p("Cible") == c and "Pousser" in self.p("Invite"), self.p("Invite")); p = b.get_world_location(); r = b.get_world_rotation()
        yield from self.tap("E"); yield from self.rest(c); t = unreal.MathLibrary.normalized_delta_rotator(b.get_world_rotation(), r); ok("chaise poussée : glisse sans tomber", 3 < dist(p, b.get_world_location()) < 160, "%.0f cm, penchée de %.0f°" % (dist(p, b.get_world_location()), abs(t.pitch) + abs(t.roll))); b.set_world_location_and_rotation(p, r, False, True); yield .5

    def t_monte(self):
        ok, g = self.ok, self.g; t = self.piece("theiere"); l = self.piece("theiere_couvercle"); b, c = self.body(t), self.body(l); gap = lambda: unreal.MathLibrary.less_less_vector_rotator(c.get_world_location() - b.get_world_location(), b.get_world_rotation()); d0 = gap(); l.call_method("Aller", (1.0, 1.0)); yield from self.rest(l)
        ok("couvercle : s'ouvre sans bousculer la théière", abs(g(l, "Pos") - g(l, "Fin")) < 1 and g(t, "Etat") == 0, "%.0f / %.0f" % (g(l, "Pos"), g(l, "Fin"))); l.call_method("Aller", (0.0, 1.0)); yield from self.rest(l); p = b.get_world_location()
        t.call_method("Prendre"); yield 1.0; one = dist(gap(), d0); self.photo("14_theiere_en_main"); yield .4; f = self.me.get_actor_forward_vector(); t.call_method("Lacher", (f * 260 + V(0, 0, 60), V(0, 200, 100))); yield .3; two = dist(gap(), d0); yield from self.rest(t, 6)
        ok("théière prise puis jetée : son couvercle la suit", one < .5 and two < 1.5 and dist(gap(), d0) < .5 and dist(p, b.get_world_location()) > 60, "écart en main %.2f cm, en vol %.2f cm, à terre %.2f cm, partie à %.0f cm" % (one, two, dist(gap(), d0), dist(p, b.get_world_location())))

    def t_marcher(self):
        ok, g = self.ok, self.g; walk = self.me.character_movement; [walk.set_editor_property(k, v) for k, v in bq.PUSH.items()]; a = [x for x in self.lib if unreal.Name("cube") in x.tags]; at = lambda c: self.body(c).get_world_location(); y = min((at(c).y for c in a), key=lambda v: abs(v - FAR[1])); row = sorted((c for c in a if abs(at(c).y - y) < 5), key=lambda c: at(c).x); x = at(row[0]).x; p = {c: self.body(c).get_world_location() for c in row}
        self.stand(x - 90, y, V(x + 300, y, 150)); yield .4; self.photo('8_avant_de_marcher'); yield .4; self.key("W", True); top = 0.0
        for _ in range(60):
            top = max(top, max(self.body(c).get_physics_linear_velocity().length() for c in row)); yield .05
        self.key("W", False); q = self.me.get_actor_location(); gone = sum(dist(self.body(c).get_world_location(), p[c]) > 2 for c in row); ok("marcher dans les objets les écarte sans les projeter", top < 420 and q.x > x + 200 and gone >= 5, "vitesse la plus forte %.0f cm/s, joueur avancé de %.0f cm, déplacés %d sur %d assez grands pour gêner (%d en tout)" % (top, q.x - x + 90, gone, sum(not g(c, "Leger") for c in row), len(row))); yield .5

    def t_cubes(self):
        ok, g = self.ok, self.g; a = [x for x in self.lib if unreal.Name("cube") in x.tags]; self.stand(FAR[0] - 420, FAR[1], V(FAR[0], FAR[1], 60)); yield 1.0
        keep = {k: unreal.SystemLibrary.get_console_variable_float_value(k) for k in ("r.VSync", "r.VSyncEditor", "t.MaxFPS")}
        for k in keep:                                                       # a locked frame rate would hide the cost
            self.console(k + " 0")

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
        yield from pace(1.6); fly = self.data["ms"]
        for k, v in keep.items():
            self.console("%s %g" % (k, v))
        self.photo("9_80_objets"); yield 7.0; low = min(self.body(c).get_world_location().z for c in a); awake = sum(g(c, "Etat") != 0 for c in a)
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
        unreal.unregister_slate_post_tick_callback(self.handle); background(True); quiet(False)
        for k in list(self.held):
            self.key(k, False)
        json.dump(dict(duree=round(time.time() - self.t0), reussis=sum(x["ok"] for x in self.checks), total=len(self.checks), essais=self.checks), open(os.path.join(OUT, "essai.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1); LES.editor_request_end_play()


class Tour(Run):
    """The player looks at some parts of each place from where one can stand, then hovers without a body while every part that opens is opened, then shut."""
    def aim(self, l, parts, P, name, most=9):
        import noms_objets
        bad, good, none = [], [], []; self.me.set_actor_enable_collision(True); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
        for genre in ("ouvrant", "libre"):
            kinds = {}
            for a in parts:
                if P[name(a)]["genre"] == genre and self.g(a, "Actif"):
                    kinds.setdefault(P[name(a)]["objet"], a)                 # one part of each object
            some = list(kinds.values()); some = some[::max(1, -(-len(some) // most))]
            for a in some:
                t, e = self.box(a); n = name(a)
                if genre == "ouvrant" and self.g(a, "Glisse"):
                    w = unreal.MathLibrary.greater_greater_vector_rotator(self.g(a, "Axe"), a.get_actor_rotation()) * self.g(a, "Sens"); t = t + w * (abs(w.x) * e.x + abs(w.y) * e.y + abs(w.z) * e.z - .5)
                s = self.spot(t, self.g(a, "Portee"))
                if not s:
                    none.append(n); continue
                self.me.set_actor_location(V(s[0], s[1], s[2] + 87), False, True); self.me.set_editor_property("Yaw", math.degrees(math.atan2(t.y - s[1], t.x - s[0]))); self.me.set_editor_property("Pitch", math.degrees(math.atan2(t.z - s[2] - 162, math.hypot(t.x - s[0], t.y - s[1])))); yield .45
                c = self.p("Cible"); want = noms_objets.textes(n, genre); want = want.get("Ouvre") or want["Nom"]; said = self.p("Invite")
                step = c and c.get_class().get_name() == "BP_Etape_C" and len(said) > 6                     # a step of a puzzle on this part goes first
                (good if step or c == a and want in said else bad).append("%s : %s" % (n, said if step or c == a else "vise %s" % (c and name(c))))
                if len(good) + len(bad) == 1:
                    self.photo("lieu_" + l); yield .4
        self.ok("%s : visée et noms" % l, good and not bad, "justes %d ; fautifs %s ; sans place pour se tenir %s ; exemples %s" % (len(good), bad, none, good[:4]))

    def play(self):
        import build_maison as bm, enigmes
        self.hall = self.find("BP_Couloir_C")[0]; self.hall.set_actor_tick_enabled(False)
        for k, v in dict(Essai=True, Titre=False, Temps=100.0, Noir=0.0, NoirBut=0.0, Message="", Aide="").items():
            self.hall.set_editor_property(k, v)
        self.me.set_actor_enable_collision(False); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); D = bm.data(); name = lambda a: next((str(t)[6:] for t in a.tags if str(t).startswith("piece:")), a.get_name())
        for l in self.only or [x for x in D["lieux"] if x != "couloir"]:
            P = {n: p for n, p in bm.parts(l, D).items() if p["genre"] in ("ouvrant", "libre")}
            if not P:
                continue
            q = [sum(p["pos"][i] for p in P.values()) / len(P) for i in range(3)]; x, y, z = enigmes.monde(l, (0, 0, 0)); far = V(100 * x, -100 * y, 100 * z); self.me.set_actor_location(far + V(*q) + V(0, 0, 60), False, True); n = -1
            for _ in range(20):                                              # the place is being loaded
                yield 1.0; here = [a for a in GS.get_all_actors_of_class(self.world(), unreal.Actor) if a.get_class().get_name() in ("BP_Ouvrant_C", "BP_Libre_C") and unreal.Name(l) in a.tags]
                if here and len(here) == n:
                    break
                n = len(here)
            yield 2.0; lib = [a for a in here if a.get_class().get_name() == "BP_Libre_C"]; ouv = [a for a in here if a not in lib]; g = self.g
            off = {a: dist(self.body(a).get_world_location(), far + V(*P[name(a)]["pos"])) for a in lib if name(a) in P}; mounted = [name(a) for a in here if a.get_editor_property("Monture")]; moved = sorted(((round(d, 1), name(a)) for a, d in off.items() if d > 1), reverse=True)
            self.ok("%s : rien ne bouge" % l, here and not moved, "%d objets sur %d, éveillés %d ; montés sur un autre %d ; déplacés (cm) %s" % (len(lib), sum(p["genre"] == "libre" for p in P.values()), sum(g(a, "Etat") != 0 for a in lib), len(mounted), moved[:20]))
            yield from self.aim(l, [a for a in ouv + lib if name(a) in P], P, name)
            locked = [name(a) for a in ouv if g(a, "Verrou")]; ouv = [a for a in ouv if not g(a, "Verrou")]; ways = []; before = {a: self.body(a).get_world_location() for a in lib}
            self.me.set_actor_enable_collision(False); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(far + V(*q) + V(0, 0, 60), False, True)
            for part in (1.0, 0.0):
                for a in ouv:
                    if a.get_editor_property("Pret"):
                        a.call_method("Aller", (part, 1.0))
                yield .5; yield from self.until(lambda: all(g(a, "Etat") == 0 for a in ouv), 9)
                ways.append([(name(a), "%.0f/%.0f" % (g(a, "Pos"), g(a, "Fin"))) for a in ouv if abs(g(a, "Pos") - part * g(a, "Fin")) > .02 * g(a, "Fin")])
            self.ok("%s : tout s'ouvre" % l, not ways[0], "%d ouvrants, verrouillés %s ; arrêtés avant la fin %s" % (len(ouv), locked, ways[0])); self.ok("%s : tout se referme" % l, not ways[1], ways[1])
            yield 1.5; swept = sorted(((round(dist(self.body(a).get_world_location(), before[a]), 0), name(a)) for a in lib if name(a) in P), reverse=True); self.ok("%s : objets bousculés par les portes (à lire)" % l, True, [x for x in swept if x[0] > 3][:25])


def tour(places=()):
    """/Game/Maison/Maison is played, never saved."""
    return start(places, "/Game/Maison/Maison", Tour)


def start(only=(), level=LEVEL, cls=Run):
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "essai.json")
    if os.path.exists(f):
        os.remove(f)
    quiet(True); background(False); LES.load_level(level); r = cls(only); r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r
