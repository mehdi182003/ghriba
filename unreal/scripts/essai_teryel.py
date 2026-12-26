"""Tries BP_Teryel in a running game, in /Game/Essais/Teryel (build_teryel.essai()). Results in build/unreal/captures/teryel/essai.json, pictures next to it.

import essai_teryel; essai_teryel.start()
"""
import json, os, time
import unreal
from essai_couloir import Run as Base, LES, GS, background
import build_teryel as T

V = unreal.Vector
WHAT = ["scene", "marche", "portes"]


class Run(Base):
    def photo(self, n):
        self.console('HighResShot 1280x720 filename="%s/%s.png"' % (T.PHOTOS.replace("\\", "/"), n))

    def tick(self, dt):
        if not hasattr(self, "me") and self.world() and GS.get_player_pawn(self.world(), 0):      # no corridor here
            self.me = GS.get_player_pawn(self.world(), 0); self.elle = self.find("BP_Teryel_C")[0]; self.steps = self.play()
        super().tick(dt)

    def end(self):
        unreal.unregister_slate_post_tick_callback(self.handle); background(True); ms = sorted(self.ms[60:]) or [0]
        json.dump(dict(duree=round(time.time() - self.t0), images=len(self.ms), reussis=sum(x["ok"] for x in self.checks), total=len(self.checks), ms_median=round(ms[len(ms) // 2], 1), essais=self.checks), open(os.path.join(T.PHOTOS, "essai.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        LES.editor_request_end_play()

    def e(self, n):
        return self.elle.get_editor_property(n)

    def do(self, f, *a):
        self.elle.call_method(f, args=a)

    def gone(self):
        m = self.elle.mesh; return bool(self.elle.get_editor_property("hidden")) and not m.is_component_tick_enabled() and not self.elle.is_actor_tick_enabled() and not self.elle.get_actor_enable_collision()

    def feet(self):
        return min(self.elle.mesh.get_socket_location(n).z for n in ("footL", "footR"))

    def scene(self):
        ok = self.ok; m = self.elle.mesh
        yield 1.0
        ok("cachée au départ", self.gone() and not self.e("Visible"), "hidden %s" % self.elle.get_editor_property("hidden"))
        self.do("Montrer", V(0, 0, 0), V(0, 300, 0), "attente"); yield 1.2
        p = self.elle.get_actor_location(); h = m.get_socket_location("head")
        ok("Montrer : visible, à sa place, tournée vers le point", self.e("Visible") and not self.gone() and abs(p.x) + abs(p.y) < 1 and abs(self.elle.get_actor_rotation().yaw - 90) < 1 and h.y > 5, "lieu %s, lacet %.1f, tête %s, cheville à %.1f cm" % (p, self.elle.get_actor_rotation().yaw, h, self.feet()))
        self.photo("jeu_1_attente"); yield .6
        a = self.elle.get_actor_location(); self.do("Jouer", "marche"); yield .3
        a, t = self.elle.get_actor_location(), GS.get_time_seconds(self.world()); yield 1.0
        self.photo("jeu_2_marche"); yield 1.2
        b, dt = self.elle.get_actor_location(), GS.get_time_seconds(self.world()) - t; ok("Jouer : la marche avance à 66 cm/s, tout droit", abs((b.y - a.y) / dt - 66) < 9 and abs(b.x - a.x) < 3, "%.1f cm/s, écart %.1f" % ((b.y - a.y) / dt, b.x - a.x))
        self.do("Montrer", V(0, 60, 0), V(0, 300, 0), "saisie"); yield .75
        self.photo("jeu_3_saisie"); yield .3
        self.do("Jouer", "un nom qui n'existe pas"); yield .1
        ok("nom inconnu : attente", self.e("EnCours") == "attente", self.e("EnCours")); yield .5
        self.do("Montrer", V(120, -100, 0), V(120, -400, 0), "tissage"); yield .8
        ok("Montrer ailleurs, dos au joueur", abs(abs(self.elle.get_actor_rotation().yaw) - 90) < 1 and self.elle.get_actor_rotation().yaw < 0, self.elle.get_actor_rotation().yaw); self.photo("jeu_4_dos"); yield .6
        self.do("Cacher"); yield .3
        ok("Cacher : plus rien ne tourne", self.gone() and not self.e("Visible")); self.photo("jeu_5_cachee"); yield .6
        self.do("Montrer", V(0, 0, 0), V(0, 300, 0), "cri"); yield 1.9
        self.photo("jeu_6_cri"); yield 3.6
        ok("après un mouvement qui ne boucle pas : elle respire encore", m.get_socket_location("head").z > 120, m.get_socket_location("head"))
        self.do("Montrer", V(0, 0, 0), V(0, 300, 0), "s_effondre"); yield 4.5
        ok("s_effondre : la dernière image reste", m.get_socket_location("head").z < 60, m.get_socket_location("head")); self.photo("jeu_7_effondree"); yield .6
        self.do("Cacher"); yield .2

    def walk(self):
        """Aller and the rest: the camera stands in front, the player is wherever the test puts him."""
        ok, me = self.ok, self.me; where = lambda: self.elle.get_actor_location(); far = lambda x, y: ((where().x - x) ** 2 + (where().y - y) ** 2) ** .5
        me.set_actor_location(V(-250, 300, 100), False, True); yield .5
        N, w = unreal.NavigationSystemV1, self.world(); q = N.find_path_to_location_synchronously(w, V(200, -250, 5), V(-200, 150, 0), self.elle)      # the engine alone, before blaming Aller
        spots = {k: N.project_point_to_navigation(w, V(*k, 0), None, None, V(50, 50, 200)) for k in ((200, -250), (0, 0), (-200, 150))}
        ok("le moteur trouve un chemin dans la pièce", bool(q and q.is_valid() and not q.is_partial()), "points %s, sol navigable %s" % ([(round(x.x), round(x.y), round(x.z)) for x in q.path_points] if q else None, {k: v and (round(v.x), round(v.y), round(v.z)) for k, v in spots.items()}))
        for gait, speed in (("marche", 66), ("course", 408), ("quatre_pattes", 162), ("traque", 54)):
            self.do("Montrer", V(200, -250, 0), V(200, 300, 0), "attente"); yield .4
            self.do("Aller", V(-200, 150, 0), gait); t = GS.get_time_seconds(self.world()); a = where(); path, last, snap, z = 0.0, a, False, [self.feet()]
            while not self.e("Arrivee") and GS.get_time_seconds(self.world()) - t < 16:
                yield .05; b = where(); path += (b - last).length(); last = b; z.append(self.feet())
                if not snap and path > (150 if gait != "course" else 260):
                    snap = True; self.photo("jeu_aller_" + gait)
                self.do("Aller", V(-200, 150, 0), gait)
            dt = GS.get_time_seconds(self.world()) - t; ok("Aller en " + gait, far(-200, 150) < 45 and not self.e("Bloquee") and abs(path / max(dt, .01) - speed) < speed * .25, "%.1f s, %.0f cm parcourus, %.0f cm/s, à %.0f cm du point, chevilles entre %.1f et %.1f cm" % (dt, path, path / max(dt, .01), far(-200, 150), min(z), max(z)))
        self.do("Montrer", V(200, -250, 0), V(200, 300, 0), "attente"); yield .3
        self.do("Aller", V(3000, 3000, 0), "marche"); yield .5
        ok("Aller nulle part : Arrivee et Bloquee", self.e("Arrivee") and self.e("Bloquee") and far(200, -250) < 20, "%s %s %.0f cm" % (self.e("Arrivee"), self.e("Bloquee"), far(200, -250)))
        self.do("Aller", V(-200, 150, 0), "marche"); yield 1.0
        self.do("Arreter", "ecoute"); yield .3
        a = where(); yield .8
        ok("Arreter : sur place, avec le geste demandé", (where() - a).length() < 1 and self.e("EnCours") == "ecoute", "%s %.1f cm" % (self.e("EnCours"), (where() - a).length()))
        self.do("Montrer", V(0, -100, 0), V(0, 300, 0), "tissage"); yield .5
        cam = GS.get_player_camera_manager(self.world(), 0).get_camera_location(); ok("VoitJoueur : devant elle", self.e("VoitJoueur"), "oeil du joueur en %s" % cam)
        self.do("Montrer", V(0, -100, 0), V(0, -300, 0), "tissage"); yield .5
        ok("VoitJoueur : pas dans son dos", not self.e("VoitJoueur"))
        me.set_actor_location(V(0, 150, 100), False, True); self.do("Montrer", V(0, -300, 0), V(0, 300, 0), "attente"); yield .3
        self.do("Aller", V(0, 150, 0), "course"); t = 0
        while not self.e("Attrape") and t < 4:
            yield .05; t += .05
        ok("Attrape : à moins de 85 cm en course", self.e("Attrape"), "après %.1f s" % t); self.do("Cacher"); yield .2

    def view(self, cam, to, cd=260.0):
        """The camera and the lamp of the room go elsewhere. Metres, Blender axes."""
        p, t = (V(100 * q[0], -100 * q[1], 100 * q[2]) for q in (cam, to)); A = {a.get_class().get_name(): a for a in GS.get_all_actors_of_class(self.world(), unreal.Actor) if a.get_class().get_name() in ("CameraActor", "SpotLight")}
        A["CameraActor"].set_actor_location_and_rotation(p, unreal.MathLibrary.find_look_at_rotation(p, t), False, True); o = p + V(12, 0, -22); A["SpotLight"].set_actor_location_and_rotation(o, unreal.MathLibrary.find_look_at_rotation(o, t), False, True); A["SpotLight"].light_component.set_intensity(cd)

    def doors(self):
        """She goes through the two real openings by herself, both ways, prowling and hunting. Every frame: top of the skull under the lintel, hand on the lintel while it holds."""
        info, M = T.info()["moves"], unreal.MathLibrary; self.me.set_actor_location(V(-420, -1550, 100), False, True); inside = lambda x, y: V(100 * x, -100 * y, 0)
        tops = [V(0, T.K * y, T.K * z) for y, z in ((-8, 16.4), (-4, 18.4), (0, 18.9), (4, 18.6), (8, 16.1))]      # on the skull, in the space of the head bone, cm, times K
        runs = [("chambre", "marche", (.1, 8.0), (-3.2, 9.4), ((-2.9, 8.6, 1.35), (-1.1, 9.45, 1.35))), ("chambre", "course", (-3.6, 9.45), (.3, 7.6), ((.55, 7.6, 1.45), (-.9, 9.45, 1.3))), ("ancienne", "marche", (0, 8.6), (.3, 14.2), ((.55, 13.9, 1.3), (0, 11.6, 1.2))), ("ancienne", "course", (0, 14.4), (0, 8.0), ((-.35, 8.3, 1.45), (0, 10.9, 1.2)))]
        for n, gait, at, to, (cam, eye) in runs:
            d = T.DOORS[n]; self.view(cam, eye); a, b = (unreal.Vector(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); u = (b - a).normal(); half = (b - a).length() / 2; mid = (a + b) * .5; H = d["lintel"] * 100
            self.do("Montrer", inside(*at), inside(*to), "attente"); yield .5; self.do("Aller", inside(*to), gait); t0 = GS.get_time_seconds(self.world()); skull, gaps, passed, began, shots, late = -99.0, [], False, 0.0, 0, 0.0; start = self.elle.get_actor_location()
            tries = 0
            while self.e("Bloquee") and tries < 8:
                tries += 1; yield .3; self.do("Aller", inside(*to), gait)
            if tries:
                print("porte", n, gait, "essais", tries, "encore bloquée", self.e("Bloquee"), "points", [(round(q.x), round(q.y)) for q in self.e("Points")], "depuis", start)
            while not self.e("Arrivee") and GS.get_time_seconds(self.world()) - t0 < 40:
                yield 0; m = self.elle.mesh; h = m.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD); now = GS.get_time_seconds(self.world())
                for q in tops:
                    p = M.transform_location(h, q)
                    if abs((p - mid).dot(u)) < half:
                        skull = max(skull, p.z)
                if self.e("Passe"):
                    if not passed:
                        passed, began = True, now; g = info[T.DOORS[n]["lent" if gait == "marche" else "vite"]]["grip"]
                    s = self.e("Temps")
                    if g[0] + .05 < s < g[1] - .05:
                        gaps.append(min(max(abs((w - mid).dot(u)) - half, 0) ** 2 + (w.z - H) ** 2 for w in (m.get_socket_location(k) for k in ("handR", "t0R", "f10R", "f20R"))) ** .5)
                    marks = (g[0] + .1, (g[0] + g[1]) / 2, g[1] - .2)
                    if shots < 3 and s > marks[shots]:
                        self.photo("porte_%s_%s_%d" % (n, gait, shots + 1)); shots += 1
            e = self.elle.get_actor_location(); far_ = ((e.x - 100 * to[0]) ** 2 + (e.y + 100 * to[1]) ** 2) ** .5
            self.ok("porte %s en %s" % (n, gait), passed and far_ < 45 and skull < H and gaps and max(gaps) < 6.5, "passe %s, arrivée à %.0f cm du but en %.1f s ; crâne au plus haut sous le mur %.1f cm pour un linteau à %.0f ; main au plus loin du linteau %.1f cm (os, la peau est 2 à 3 cm plus près) sur %d images" % (passed, far_, GS.get_time_seconds(self.world()) - t0, skull, H, max(gaps or [-1]), len(gaps)))
        # she only looks into the kitchen: here without its wall
        self.do("Cacher"); yield .3

    def play(self):
        for k, f in (("scene", self.scene), ("marche", self.walk), ("portes", self.doors)):
            if k in WHAT:
                yield from f()
        yield 1.8                                                    # the game must not close while a picture is being taken: the editor falls


def start(what=None):
    WHAT[:] = what or WHAT
    os.makedirs(T.PHOTOS, exist_ok=True); f = os.path.join(T.PHOTOS, "essai.json")
    if os.path.exists(f):
        os.remove(f)
    background(False); LES.load_level(T.ROOM); r = Run(); r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r


class House(Base):
    """The same openings in the real house, with the real player and his lamp."""
    def photo(self, n):
        self.console('HighResShot 1280x720 filename="%s/%s.png"' % (T.PHOTOS.replace("\\", "/"), n))

    def begin(self):
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        self.hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime", "courant"]); self.me.set_editor_property("Allumee", True); yield .5
        for h in self.find("BP_Hantise_C"):
            h.set_editor_property("Eveil", -10000.0); h.set_editor_property("Moment", 0)

    def cost(self):
        """What she costs, in the same place, in the mode of the moment: hidden, bald, with the strips, with the real strands over them."""
        yield from self.begin(); self.console("t.MaxFPS 0"); she = self.find("BP_Teryel_C")[0]
        mpc = unreal.load_asset(T.MAT + "/MPC_Lampe")
        grooms = she.get_components_by_class(unreal.GroomComponent); sl = [str(x.get_editor_property("material_slot_name")) for x in unreal.load_asset(T.SK).get_editor_property("materials")]; k = sl.index("teryel_meches") if "teryel_meches" in sl else None
        def strips(on):                                              # Nanite has no sections to hide: by the parameter of the material
            unreal.MaterialLibrary.set_vector_parameter_value(self.world(), mpc, "Meches", unreal.LinearColor(0 if on else 1, 0, 0, 0))
        def strands(on):
            for g in grooms:
                g.set_visibility(on)
        def shade(on):
            ghost.set_cast_shadow(on)
        ghost = next(c for c in she.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Ombre"); there = lambda: she.call_method("Montrer", (V(0, -420, 0), V(0, -2000, 0), "attente"))
        steps = [("sans", lambda: she.call_method("Cacher")), ("chauve", lambda: (there(), strips(False), strands(False))), ("chauve sans ombre", lambda: shade(False)), ("cartes", lambda: (shade(True), strips(True))), ("cartes et brins", lambda: strands(True)), ("sans, encore", lambda: she.call_method("Cacher"))]
        near = [l for l in GS.get_all_actors_of_class(self.world(), unreal.Light) if l.light_component.get_editor_property("cast_shadows") and l.light_component.is_visible() and (l.get_actor_location() - V(0, -420, 100)).length() < 1100]
        self.log.append("lumières à ombre à moins de 11 m : " + ", ".join("%s (%s, %.0f cd)" % (l.get_actor_label(), l.get_class().get_name(), l.light_component.get_editor_property("intensity")) for l in near))
        known = {l.get_name() for l in near}
        def glow(on):                                                # asked again each time: a place that is unloaded takes its lights away
            for q in GS.get_all_actors_of_class(self.world(), unreal.Light):
                if q.get_name() in known:
                    q.light_component.set_cast_shadows(on(q.get_name()))
        for l in near:
            steps.append(("ombre sauf " + l.get_actor_label(), lambda n=l.get_name(): (glow(lambda q: q != n), there())))
        steps.append(("ombre de la torche seule", lambda: glow(lambda q: False))); steps.append(("sans elle, torche seule", lambda: she.call_method("Cacher")))
        steps = [x for x in steps if not STEPS or x[0] in STEPS or "ombre" in STEPS and x[0].startswith(("ombre", "sans elle"))]
        self.console("r.GPUCsvStatsEnabled 1"); d = 200; self.look(0, -420 - d, (0, -420, 150)); there(); yield 6.0                    # everything compiled and loaded before the first number
        for n, f in steps:                                           # one CSV file per step, read afterwards by couts.py: same place, same light, nothing else changes
            f(); yield 1.0
            if n.startswith("cartes et"):
                strands(True)
            yield .5; self.console("csvprofile start"); a = len(self.ms); yield 4.0; self.console("csvprofile stop"); m = sorted(self.ms[a:]); self.ok("cout " + n, True, "%.1f ms médiane, %d images" % (m[len(m) // 2], len(m))); yield 1.2
        glow(lambda q: True)
        there(); yield 1.0; self.photo("cout_loin"); yield 1.5
        self.look(0, -520, (0, -420, 175)); yield 1.5                # one metre: the strips are gone, only the real strands are left
        for n, on in (("pres, avec mèches", True), ("pres, sans mèches", False)):
            strands(on); yield 1.0; self.console("csvprofile start"); a = len(self.ms); yield 4.0; self.console("csvprofile stop"); m = sorted(self.ms[a:]); self.ok("cout " + n, True, "%.1f ms médiane, %d images" % (m[len(m) // 2], len(m))); yield 1.2
        strands(True); yield .5; self.photo("cout_pres"); yield 2.0; yield from self.grab(she)

    def grab(self, she):
        """The grab as the hunt plays it, seen by the player: under the bulb, then in the dark end of the corridor."""
        for n, y in (("ampoule", -330), ("fond", -900)):
            self.look(0, y - 102, (0, y, 190)); she.call_method("Montrer", (V(0, y, 0), V(0, y - 1000, 0), "saisie")); q = she.mesh.get_socket_location("head"); marks = (.45, .8, 1.3); t = 0
            for k, m in enumerate(marks):
                yield m - t; t = m; q = she.mesh.get_socket_location("head"); self.look(0, y - 102, (q.x, q.y, q.z)); self.photo("saisie_%s_%d" % (n, k + 1))
            yield 1.8
        she.call_method("Cacher"); yield 1.8

    def most(self):
        """Max against Haut, with her and without, always from the same place; then the same instant of the same movement with TSR and without."""
        yield from self.begin(); she = self.find("BP_Teryel_C")[0]; s = lambda n: she.get_editor_property(n); self.look(0, -620, (0, -420, 175))
        for n, k, there in (("haut sans elle", 2, False), ("haut avec elle", 2, True), ("max sans elle", 3, False), ("max avec elle", 3, True), ("max sans elle, encore", 3, False), ("max avec elle, encore", 3, True)):
            self.hud.call_method("Regler", (k,)); she.call_method("Montrer", (V(0, -420, 0), V(0, -2000, 0), "attente")) if there else she.call_method("Cacher"); yield 3.0; a = len(self.ms); yield 3.0; m = sorted(self.ms[a:]); self.log.append("%s %s : médiane %.1f ms, pire %.1f, %d images" % (time.strftime("%H:%M:%S"), n, m[len(m) // 2], m[-1], len(m)))
        self.hud.call_method("Regler", (2,)); yield 2.0; was = unreal.SystemLibrary.get_console_variable_int_value("r.AntiAliasingMethod"); self.look(0, -640, (0, -420, 150))
        for n, q in (("tsr", was), ("sans_tsr", 1)):
            self.console("r.AntiAliasingMethod %d" % q); yield .8; she.call_method("Montrer", (V(0, -420, 0), V(0, -2000, 0), "griffe")); yield from self.until(lambda: s("Temps") >= .55, 3); self.log.append("%s : r.AntiAliasingMethod %d, image prise à %.2f s du geste" % (n, q, s("Temps"))); self.photo("mains_" + n); yield 1.8
        self.console("r.AntiAliasingMethod %d" % was); she.call_method("Cacher"); yield 1.8

    def modes(self):
        """The same two views in every graphic mode: never bald, never burnt. Then her hands in full swing, with and without motion blur."""
        yield from self.begin(); she = self.find("BP_Teryel_C")[0]; s = lambda n: she.get_editor_property(n); strands = she.get_components_by_class(unreal.GroomComponent)
        for k, n in enumerate(("bas", "moyen", "haut", "max")):
            self.hud.call_method("Regler", (k,)); yield 1.5; she.call_method("Montrer", (V(0, -420, 0), V(0, -2000, 0), "attente"))
            for far in (110, 200):
                self.look(0, -420 - far, (0, -420, 175)); yield 1.6; a = len(self.ms); yield 2.0; m = sorted(self.ms[a:]); self.log.append("%s à %d cm : %.1f ms, mèches %s, sans cartes %s" % (n, far, m[len(m) // 2], [g.is_visible() for g in strands], s("Eclaircie"))); self.photo("mode_%s_%d" % (n, far)); yield 1.2
                self.ok("mode %s à %d cm : elle a ses cheveux" % (n, far), all(g.is_visible() for g in strands) or s("Eclaircie") < .5, "")
        self.hud.call_method("Regler", (2,)); yield 1.5
        for n, q in (("avec", 4), ("sans", 0)):
            self.console("r.MotionBlurQuality %d" % q); yield .6; self.look(0, -640, (0, -420, 150)); she.call_method("Montrer", (V(0, -420, 0), V(0, -2000, 0), "griffe")); yield .55; self.photo("mains_%s_flou" % n); yield 1.8
        self.console("r.MotionBlurQuality 4"); she.call_method("Cacher"); yield 1.8

    def chair(self):
        """The chair stands where she has to stand in front of the bedroom door: is it knocked away, does she still slide, does the bulb flicker at her steps."""
        yield from self.begin(); she = self.find("BP_Teryel_C")[0]; s = lambda n: she.get_editor_property(n); d = T.DOORS["chambre"]; a, b = (V(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); mid = (a + b) * .5; to = V(-250, -945, 0)
        self.look(-25, -640, (30, -945, 60)); yield from self.until(lambda: any(o.get_actor_label() == "porte_chambre" and (o.get_actor_location() - mid).length() < 160 and o.get_editor_property("Pret") for o in self.find("BP_Ouvrant_C")), 15); yield 1.0
        for o in GS.get_all_actors_of_class(self.world(), unreal.Actor):
            if any("planche" in str(k) for k in o.tags) or "planche" in o.get_actor_label():
                o.set_actor_enable_collision(False); o.set_actor_hidden_in_game(True)
        door = next(o for o in self.find("BP_Ouvrant_C") if o.get_actor_label() == "porte_chambre" and (o.get_actor_location() - mid).length() < 160); door.set_editor_property("Verrou", False); seat = [o for o in self.find("BP_Libre_C") if "chaise" in o.get_actor_label()]
        self.photo("chaise_0"); yield 1.2; piece = lambda: seat[0].get_component_by_class(unreal.StaticMeshComponent); c0, r0 = (piece().get_world_location(), piece().get_world_rotation()) if seat else (V(0, 0, 0), None)
        she.call_method("Montrer", (V(0, -720, 0), V(0, -2000, 0), "attente")); yield .6; she.call_method("Aller", (to, "marche")); t0 = GS.get_time_seconds(self.world()); now = lambda: GS.get_time_seconds(self.world()) - t0; was, t, slip, gap, flick, shots, last = she.get_actor_location(), now(), 0.0, None, 0.0, 0, -9
        while not s("Arrivee") and now() < 22:
            yield 0; p, dt = she.get_actor_location(), now() - t; flick = max(flick, self.hall.get_editor_property("Scintille"))
            if dt > 0:
                slip = max(slip, ((p.x - was.x) ** 2 + (p.y - was.y) ** 2) ** .5 / dt) if s("Passe") else slip; was, t = p, now()
            if s("Passe") and gap is None:
                gap = (V(p.x, p.y, 0) - s("Depart")).length(); self.log.append("au départ du passage : %.0f cm de sa place, patience %.2f" % (gap, s("Patience")))
            if shots < 3 and now() > (1.5, 3.5, 6.0)[shots] and now() - last > 1:
                shots += 1; last = now(); self.photo("chaise_%d" % shots)
        c1, r1 = (piece().get_world_location(), piece().get_world_rotation()) if seat else (c0, r0); self.log.append("chaise : de %s %s à %s %s" % (c0, r0, c1, r1))
        self.ok("la chaise est bousculée", bool(seat) and (c1 - c0).length() > 15, "%d chaise libre, déplacée de %.0f cm" % (len(seat), (c1 - c0).length()))
        self.ok("elle ne glisse plus pour se placer", gap is not None and gap < 30 and slip < 260, "à %.0f cm de sa place au départ, au plus vite %.0f cm/s pendant le passage, arrivée %s en %.1f s" % (gap if gap is not None else -1, slip, s("Arrivee"), now()))
        she.call_method("Montrer", (V(0, -640, 0), V(0, 0, 0), "attente")); self.look(0, -60, (0, -260, 200)); yield .5; she.call_method("Aller", (V(0, -330, 0), "marche")); t0 = GS.get_time_seconds(self.world()); seen, n = [], 0
        while not s("Arrivee") and now() < 8:
            yield 0; f = self.hall.get_editor_property("Scintille"); n += f > .1 and (not seen or seen[-1] <= .1); seen.append(f)
            if n == 2 and shots == 3 and f > .1:
                shots = 4; self.photo("scintille")
        self.ok("l'ampoule tremble à ses pas", n >= 2, "%d tremblements en %.1f s, au plus %.2f ; pendant l'autre trajet %.2f" % (n, now(), max(seen or [0]), flick)); yield 1.5
        she.call_method("Cacher"); yield 1.8

    def kitchen(self):
        """She only leans in at the kitchen door; then a fall that has to stay on the floor; then what he sees, standing 1.5 m in front of her."""
        yield from self.begin(); she = self.find("BP_Teryel_C")[0]; s = lambda n: she.get_editor_property(n); d = T.DOORS["cuisine"]; a, b = (V(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); mid = (a + b) * .5
        near = lambda: [o for o in self.find("BP_Ouvrant_C") if (o.get_actor_location() - mid).length() < 170 and not o.get_editor_property("Glisse") and abs(o.get_editor_property("Course")) > 60]
        u = (b - a).normal() if abs(b.x) > abs(a.x) else (a - b).normal(); eye = mid + u * 260; self.look(eye.x, eye.y - 60, (mid.x, mid.y, 150)); yield from self.until(near, 12); yield 1.0; doors = near()
        for o in doors:
            o.set_editor_property("Verrou", False); o.call_method("Aller", (1.0, 2.0))
        yield 2.0; at = mid - u * 170; she.call_method("Montrer", (V(at.x, at.y + 60, 0), mid, "attente")); yield .3; she.call_method("Passer", (3,)); t0 = GS.get_time_seconds(self.world()); now = lambda: GS.get_time_seconds(self.world()) - t0; shots, under, last = 0, False, -9
        while now() < 16 and not (under and not s("Passe")):
            yield 0; under = under or s("Passe")
            if s("Passe") and shots < 3 and s("Temps") > (1.6, 4.2, 6.4)[shots] and now() - last > 1:
                shots += 1; last = now(); self.photo("cuisine_%d" % shots)
        e = she.get_actor_location(); self.ok("elle se penche dans la cuisine et reste dehors", under and (e - mid).dot(u) < 0, "portes %s, passe %s, finit à %.0f cm du seuil au bout de %.1f s, geste %s" % ([(o.get_actor_label(), round(o.get_editor_property("Pos"))) for o in doors], under, (e - mid).dot(u), now(), s("EnCours"))); yield 1.5
        self.look(0, -560, (0, -400, 40)); she.call_method("Montrer", (V(0, -400, 0), V(0, -2000, 0), "s_effondre")); yield 6.0; h = she.mesh.get_socket_location("head").z; self.ok("effondrée, elle reste à terre", s("EnCours") == "s_effondre" and h < 90, "geste %s, tête à %.0f cm du sol après 6 s" % (s("EnCours"), h)); self.photo("effondre"); yield 1.5
        for n, y, far in (("dessous", -420, 110), ("face", -420, 200)):
            she.call_method("Montrer", (V(0, y, 0), V(0, -2000, 0), "attente")); self.look(0, y - far, (0, y, 175)); yield 1.5; self.photo("vue_" + n); yield 1.5
        she.call_method("Cacher"); yield 1.8

    def haunt(self):
        """The first hunt, as the game starts it: she comes out of the old house, bent under the lintel, towards the player. He is never noticed, or she would run at him before the end."""
        import importlib, enigmes; importlib.reload(enigmes); e = next(h for h in enigmes.HANTISES["couloir"] if h["nom"] == "hantise_couloir"); ue = lambda p: V(100 * p[0], -100 * p[1], 100 * p[2]); a, b = (ue(q) for q in e["zone"])
        nav, M, d = unreal.NavigationSystemV1, unreal.MathLibrary, T.DOORS["ancienne"]; info = T.info()["moves"][d["lent"]]; H = d["lintel"] * 100; p, q = (V(100 * w[0], -100 * w[1], 0) for w in (d["a"], d["b"])); mid, half, u = (p + q) * .5, (q - p).length() / 2, (q - p).normal()
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        self.look(0, -640, (0, 0, 150)); self.me.set_editor_property("Allumee", True); she = self.find("BP_Teryel_C")[0]; s = lambda n: she.get_editor_property(n); mine = None
        for h in self.find("BP_Hantise_C"):
            if str(h.get_editor_property("Nom")) == e["nom"]:
                mine = h; stale = (h.get_editor_property("Depart") - ue(e["depart"])).length()
                for k, v in dict(Depart=ue(e["depart"]), Rondes=[ue(w) for w in e["rondes"]], Declenche=ue(e["declenche"]), Rayon=100.0 * e["rayon"], Duree=float(e["duree"]), Bas=V(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z)), Haut=V(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z))).items():
                    h.set_editor_property(k, v)
            else:
                h.set_editor_property("Eveil", -10000.0); h.set_editor_property("Moment", 0)
        self.ok("hantise du couloir trouvée", mine is not None, "dans le niveau, son départ est à %.0f cm de celui du tableau" % (stale if mine else -1))
        self.hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime"] + e["apres"]); t0 = GS.get_time_seconds(self.world()); now = lambda: GS.get_time_seconds(self.world()) - t0
        yield from self.until(lambda: s("Visible"), 25); self.ok("elle se montre derrière la vieille porte", s("Visible"), "au bout de %.1f s, en %s" % (now(), she.get_actor_location())); t0 = GS.get_time_seconds(self.world())
        lit = "lamp" in STEPS; self.me.set_editor_property("Allumee", not lit); early = None
        self.look(12, -770, (0, -1120, 150)); skull, gaps, shots, up, tops = -99.0, [], 0, None, [V(0, T.K * y, T.K * z) for y, z in ((-8, 16.4), (-4, 18.4), (0, 18.9), (4, 18.6), (8, 16.1))]; g = info["grip"]; self.photo("sortie_0")
        while now() < 45 and not (up and now() - up > 1.4):
            if not lit or not s("Passe") or s("Temps") < (g[0] + g[1]) / 2:
                mine.set_editor_property("Eveil", -100.0)
            else:                                                    # he lights her while she is bent under the lintel, and she notices
                self.me.set_editor_property("Allumee", True); mine.set_editor_property("Eveil", 50.0)
            if lit and s("EnCours") in ("course", "cri", "arret_course") and early is None and s("Passe"):
                early = s("EnCours")
            yield 0; m = she.mesh; h = m.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD); t = s("Temps")
            skull = max([skull] + [w.z for w in (M.transform_location(h, k) for k in tops) if abs((w - mid).dot(u)) < half])
            if s("Passe"):
                if g[0] + .05 < t < g[1] - .05:
                    gaps.append(min(max(abs((w - mid).dot(u)) - half, 0) ** 2 + (w.z - H) ** 2 for w in (m.get_socket_location(k) for k in ("handR", "t0R", "f10R", "f20R"))) ** .5)
                if shots < 4 and t > (.25, g[0] + .15, (g[0] + g[1]) / 2, g[1] - .1)[shots]:
                    shots += 1; self.photo("sortie_%d" % shots)
            elif shots and up is None:
                up = now()
            if up and shots < 5 and now() - up > .7:
                shots = 5; self.photo("sortie_5")
            self.log.append("%.2f %s passe %s temps %.2f en (%.0f, %.0f) crâne %.0f" % (now(), s("EnCours"), s("Passe"), t, she.get_actor_location().x, she.get_actor_location().y, h.translation.z))
        self.log[:] = self.log[::12]
        self.ok("elle sort courbée sous le linteau, main en haut", bool(up) and skull < H and gaps and max(gaps) < 6.5, "sortie en %s s ; crâne au plus haut %.1f pour un linteau à %.0f ; main au plus loin %.1f cm sur %d images ; elle est en %s" % ("%.1f" % up if up else "jamais", skull, H, max(gaps or [99]), len(gaps), she.get_actor_location()))
        if lit:
            yield 1.5; self.ok("éclairée sous le linteau, elle finit de passer avant de charger", early is None and mine.get_editor_property("Moment") == 4, "geste pris trop tôt : %s ; ensuite : %s, moment %s, allant %s" % (early, s("EnCours"), mine.get_editor_property("Moment"), s("Allant")))
        mine.set_editor_property("Moment", 0); she.call_method("Cacher"); yield 1.8

    def hunt(self):
        if ASK[0] == "cost":
            yield from self.cost(); return
        if ASK[0] == "max":
            yield from self.most(); return
        if ASK[0] == "modes":
            yield from self.modes(); return
        if ASK[0] == "chair":
            yield from self.chair(); return
        if ASK[0] == "look":
            yield from self.kitchen(); return
        if ASK[0] == "haunt":
            yield from self.haunt(); return
        if ASK[0] == "grab":
            yield from self.begin(); yield from self.grab(self.find("BP_Teryel_C")[0]); return
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        yield .5; self.go(0, -300, 90); self.hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime", "courant", "objet:La hachette"]); self.me.set_editor_property("Allumee", True); yield 1.0
        she = self.find("BP_Teryel_C")[0]; nav, M = unreal.NavigationSystemV1, unreal.MathLibrary; s = lambda n: she.get_editor_property(n)
        for h in self.find("BP_Hantise_C"):                          # nobody else moves her during the test
            h.set_editor_property("Eveil", -10000.0); h.set_editor_property("Moment", 0)
        def way(a, b):
            w = nav.find_path_to_location_synchronously(self.world(), V(*a, 10), V(*b, 10), None, None); return bool(w and w.is_valid() and not w.is_partial() and len(w.path_points) > 1)
        info = T.info()["moves"]; tops = [V(0, T.K * y, T.K * z) for y, z in ((-8, 16.4), (-4, 18.4), (0, 18.9), (4, 18.6), (8, 16.1))]
        self.log.append("avant recalcul : fond du couloir %s, cartes %s, en cours %s" % (way((0, -1050), (0, -300)), [x.get_name() for x in GS.get_all_actors_of_class(self.world(), unreal.RecastNavMesh)], nav.is_navigation_being_built(self.world())))
        self.console("RebuildNavigation"); yield 1.0; yield from self.until(lambda: not nav.is_navigation_being_built(self.world()), 20); yield .5
        for y in range(-780, -1560, -20):
            self.log.append("carte y %5d %s" % (y, "".join("#" if (lambda q: q and (q.x or q.y))(nav.project_point_to_navigation(self.world(), V(x, y, 10), None, None, V(8, 8, 60))) else "." for x in range(-480, 300, 20))))
        # the player far enough from where she stops: running, she would catch him
        for n, gait, lock, at, to, eye in (("ancienne", "marche", 0, (0, -850), (0, -1250), (45, -1330)), ("chambre", "marche", 2, (0, -800), (-250, -945), (-300, -880)), ("chambre", "marche", 0, (0, -800), (-250, -945), (-300, -880)), ("chambre", "course", 1, (-250, -945), (0, -800), (20, -560)), ("ancienne", "course", 0, (0, -850), (0, -1250), (120, -1480))):
            if STEPS and (n, gait, lock) not in STEPS:
                continue
            d = T.DOORS[n]; a, b = (V(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); u = (b - a).normal(); half = (b - a).length() / 2; mid = (a + b) * .5; H = d["lintel"] * 100
            self.look(eye[0], eye[1], (mid.x, mid.y, 150)); yield from self.until(lambda: n != "chambre" or any(o.get_actor_label() == "porte_chambre" and (o.get_actor_location() - mid).length() < 160 and o.get_editor_property("Pret") for o in self.find("BP_Ouvrant_C")), 15); self.log.append("chambre chargée : %s" % [(o.get_actor_label(), round((o.get_actor_location() - mid).length()), o.get_editor_property("Pret"), o.get_editor_property("Course")) for o in self.find("BP_Ouvrant_C") if "chambre" in o.get_actor_label()]); yield .5            # its room is loaded when the player comes near
            leaves = sorted((o for o in self.find("BP_Ouvrant_C") if not o.get_editor_property("Glisse") and (o.get_actor_location() - mid).length() < 160 and o.get_editor_property("Course") > 60), key=lambda o: (o.get_actor_location() - mid).length()); leaf = leaves[0] if leaves else None; part = lambda: leaf.get_editor_property("Pos") / max(leaf.get_editor_property("Fin"), 1) if leaf else 1.0
            for o in GS.get_all_actors_of_class(self.world(), unreal.Actor) if n == "chambre" and lock < 2 else ():
                if any("planche" in str(k) for k in o.tags) or "planche" in o.get_actor_label():
                    o.set_actor_enable_collision(False); o.set_actor_hidden_in_game(True)
            self.log.append("%s : ouvrants à moins de 3 m : %s" % (n, [(o.get_actor_label(), round((o.get_actor_location() - mid).length()), o.get_editor_property("Course"), o.get_editor_property("Glisse")) for o in self.find("BP_Ouvrant_C") if (o.get_actor_location() - mid).length() < 300][:6]))
            if leaf:                                                 # shut again; the first time with a lock that never yields: she has to turn away. In the chase it holds for a few blows
                leaf.set_editor_property("Verrou", False); leaf.call_method("Aller", (0.0, 3.0)); yield 2.5; leaf.set_editor_property("Verrou", lock > 0); leaf.set_editor_property("Solide", lock == 2); leaf.set_editor_property("Tenue", 3.0)
            self.log.append("%s : battant %s, ouvert à %.2f, verrou %s" % (n, leaf.get_actor_label() if leaf else "aucun", part(), lock)); opened, seen, last, told, trace = -1.0, [], -9.0, -9.0, -9.0
            self.look(eye[0], eye[1], (mid.x, mid.y, 150)); yield from self.until(lambda: way(at, to), 14); there = way(at, to); yield 1.0
            she.call_method("Montrer", (V(*at, 0), V(*to, 0), "attente")); yield .4; she.call_method("Aller", (V(*to, 0), gait)); t0 = GS.get_time_seconds(self.world()); skull, gaps, passed, shots, g = -99.0, [], False, 0, (9, 9); floor = she.get_actor_location().z - T.HALF
            while not s("Arrivee") and GS.get_time_seconds(self.world()) - t0 < 40:
                yield 0; m = she.mesh; h = m.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD)
                skull = max([skull] + [p.z for p in (M.transform_location(h, q) for q in tops) if abs((p - mid).dot(u)) < half])
                if not s("Passe") and s("Porte") >= 0 and GS.get_time_seconds(self.world()) - told > .5:
                    told = GS.get_time_seconds(self.world()); c = she.get_actor_location() - V(0, 0, 5); hit = unreal.SystemLibrary.sphere_trace_single(self.world(), c, c + s("Cap") * 190, 12.0, unreal.TraceTypeQuery.ECC_VISIBILITY, False, [she], unreal.DrawDebugTrace.NONE, True)
                    self.log.append("  porte %s barre %s butée %s coup %.2f patience %.2f allant %s à %.0f cm du départ ; devant elle : %s" % (s("Porte"), s("Barre"), s("Butee"), s("Coup"), s("Patience"), s("Allant"), (she.get_actor_location() - s("Depart")).length(), [str(x)[:90] for x in hit.to_tuple()[9:11]] + [round(hit.to_tuple()[3])] if hit else "rien"))
                if GS.get_time_seconds(self.world()) - trace > 1:
                    trace = GS.get_time_seconds(self.world()); e_ = she.get_actor_location(); self.log.append("  t %4.1f en (%.0f, %.0f, %.0f) porte %s allant %s passe %s barre %s battant %.2f mode %s" % (trace - t0, e_.x, e_.y, e_.z, s("Porte"), s("Allant"), s("Passe"), s("Barre"), part(), str(she.character_movement.movement_mode)[-12:]))
                if s("Butee") and not seen:
                    seen.append(1); self.log.append("%s en %s : elle bute à %.0f cm du seuil" % (n, gait, abs((she.get_actor_location() - mid).dot(u))))
                elif s("Butee") and len(seen) == 1 and s("Attendu") > .7:
                    seen.append(2); self.photo("maison_%s_%s_bute" % (n, gait))
                if s("Passe"):
                    if not passed:
                        passed = True; opened = part(); g = info[T.DOORS[n]["lent" if gait == "marche" else "vite"]]["grip"]
                    t = s("Temps")
                    if g[0] + .05 < t < g[1] - .05:
                        gaps.append(min(max(abs((w - mid).dot(u)) - half, 0) ** 2 + (w.z - H) ** 2 for w in (m.get_socket_location(k) for k in ("handR", "t0R", "f10R", "f20R"))) ** .5)
                    marks = (g[0] + .1, (g[0] + g[1]) / 2, g[1] - .2)
                    if shots < 3 and t > marks[shots] and GS.get_time_seconds(self.world()) - last > 1:
                        self.photo("maison_%s_%s_%d" % (n, gait, shots + 1)); shots += 1; last = GS.get_time_seconds(self.world())
            e = she.get_actor_location(); far = ((e.x - to[0]) ** 2 + (e.y - to[1]) ** 2) ** .5
            if lock == 2:
                self.ok("maison : porte %s fermée à clé, elle renonce" % n, not passed and s("EnCours") == "colle_oreille", "passe %s, geste %s, battant ouvert à %.2f, au bout de %.1f s" % (passed, s("EnCours"), part(), GS.get_time_seconds(self.world()) - t0)); self.photo("maison_renonce"); yield 1.8; continue
            self.ok("maison : porte %s en %s" % (n, gait), there and passed and opened > (.7 if gait == "marche" else .5) and far < 45 and skull < H and gaps and max(gaps) < 6.5, "battant ouvert à %.2f au passage, chemin %s, passe %s, arrivée à %.0f cm en %.1f s ; crâne au plus haut %.1f pour un linteau à %.0f ; main au plus loin %.1f cm sur %d images ; sol %.0f" % (opened, there, passed, far, GS.get_time_seconds(self.world()) - t0, skull, H, max(gaps or [-1]), len(gaps), floor))
        she.call_method("Cacher"); yield 1.8                 # the game must not close while a picture is being taken: the editor falls


ASK, STEPS = ["doors"], []


def house(what="doors", steps=()):
    STEPS[:] = steps
    import essai_couloir as C
    ASK[0] = what; os.makedirs(T.PHOTOS, exist_ok=True); f = os.path.join(T.PHOTOS, "essai.json"); keep = C.OUT
    if os.path.exists(f):
        os.remove(f)
    C.background(False); C.sound(False); LES.load_level("/Game/Maison/Maison"); r = House(); r.tale = "traque"; C.OUT = T.PHOTOS; end = r.end
    def finish():
        end(); C.OUT = keep
    r.end = finish; r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r
