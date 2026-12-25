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
        tops = [V(0, y, z) for y, z in ((-8, 16.4), (-4, 18.4), (0, 18.9), (4, 18.6), (8, 16.1))]      # on the skull, in the space of the head bone, cm before S
        runs = [("chambre", "marche", (.1, 8.0), (-3.2, 9.4), ((-2.9, 8.6, 1.35), (-1.1, 9.45, 1.35))), ("chambre", "course", (-3.6, 9.45), (.3, 7.6), ((.55, 7.6, 1.45), (-.9, 9.45, 1.3))), ("ancienne", "marche", (0, 8.6), (.3, 14.2), ((.55, 13.9, 1.3), (0, 11.6, 1.2))), ("ancienne", "course", (0, 14.4), (0, 8.0), ((-.35, 8.3, 1.45), (0, 10.9, 1.2)))]
        for n, gait, at, to, (cam, eye) in runs:
            d = T.DOORS[n]; self.view(cam, eye); a, b = (unreal.Vector(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); u = (b - a).normal(); half = (b - a).length() / 2; mid = (a + b) * .5; H = d["lintel"] * 100
            self.do("Montrer", inside(*at), inside(*to), "attente"); yield .5; self.do("Aller", inside(*to), gait); t0 = GS.get_time_seconds(self.world()); skull, gaps, passed, began, shots, late = -99.0, [], False, 0.0, 0, 0.0; start = self.elle.get_actor_location()
            tries = 0
            while self.e("Bloquee") and tries < 8:
                tries += 1; yield .3; self.do("Aller", inside(*to), gait)
            if tries:
                print("porte", n, gait, "essais", tries, "encore bloquée", self.e("Bloquee"), "points", [(round(q.x), round(q.y)) for q in self.e("Points")], "depuis", start)
            while not self.e("Arrivee") and GS.get_time_seconds(self.world()) - t0 < 22:
                yield 0; m = self.elle.mesh; h = m.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD); now = GS.get_time_seconds(self.world())
                for q in tops:
                    p = M.transform_location(h, q)
                    if abs((p - mid).dot(u)) < half:
                        skull = max(skull, p.z)
                if self.e("Passe"):
                    if not passed:
                        passed, began = True, now; g = info[("passe_" if gait == "marche" else "force_") + n]["clear"]["grip"]["R"]
                    s = self.e("Temps")
                    if g[0] + .05 < s < g[1] - .05:
                        gaps.append(min(max(abs((w - mid).dot(u)) - half, 0) ** 2 + (w.z - H) ** 2 for w in (m.get_socket_location(k) for k in ("handR", "t0R", "f10R", "f20R"))) ** .5)
                    marks = (.75, 1.9, 3.4) if gait == "marche" else (1.0, 2.2, 3.0)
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

    def hunt(self):
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        yield .5; self.go(0, -300, 90); self.hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime", "courant", "objet:La hachette"]); self.me.set_editor_property("Allumee", True); yield 1.0
        she = self.find("BP_Teryel_C")[0]; nav, M = unreal.NavigationSystemV1, unreal.MathLibrary; s = lambda n: she.get_editor_property(n)
        for h in self.find("BP_Hantise_C"):                          # nobody else moves her during the test
            h.set_editor_property("Eveil", -10000.0); h.set_editor_property("Moment", 0)
        def way(a, b):
            w = nav.find_path_to_location_synchronously(self.world(), V(*a, 10), V(*b, 10), None, None); return bool(w and w.is_valid() and not w.is_partial() and len(w.path_points) > 1)
        info = T.info()["moves"]; tops = [V(0, y, z) for y, z in ((-8, 16.4), (-4, 18.4), (0, 18.9), (4, 18.6), (8, 16.1))]
        self.console("RebuildNavigation"); yield 1.0; yield from self.until(lambda: not nav.is_navigation_being_built(self.world()), 20); yield .5
        for y in range(-780, -1560, -20):
            self.log.append("carte y %5d %s" % (y, "".join("#" if (lambda q: q and (q.x or q.y))(nav.project_point_to_navigation(self.world(), V(x, y, 10), None, None, V(8, 8, 60))) else "." for x in range(-480, 300, 20))))
        for n, gait, at, to, eye in (("ancienne", "marche", (0, -850), (0, -1250), (45, -1330)), ("chambre", "marche", (0, -800), (-250, -945), (-300, -880)), ("chambre", "course", (-250, -945), (0, -800), (45, -760)), ("ancienne", "course", (0, -850), (0, -1250), (45, -1330))):
            d = T.DOORS[n]; a, b = (V(100 * q[0], -100 * q[1], 0) for q in (d["a"], d["b"])); u = (b - a).normal(); half = (b - a).length() / 2; mid = (a + b) * .5; H = d["lintel"] * 100
            self.look(eye[0], eye[1], (mid.x, mid.y, 150)); yield from self.until(lambda: way(at, to), 14); there = way(at, to); yield 1.0
            she.call_method("Montrer", (V(*at, 0), V(*to, 0), "attente")); yield .4; she.call_method("Aller", (V(*to, 0), gait)); t0 = GS.get_time_seconds(self.world()); skull, gaps, passed, shots, g = -99.0, [], False, 0, (9, 9); floor = she.get_actor_location().z - T.HALF
            while not s("Arrivee") and GS.get_time_seconds(self.world()) - t0 < 20:
                yield 0; m = she.mesh; h = m.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_WORLD)
                skull = max([skull] + [p.z for p in (M.transform_location(h, q) for q in tops) if abs((p - mid).dot(u)) < half])
                if s("Passe"):
                    if not passed:
                        passed = True; g = info[("passe_" if gait == "marche" else "force_") + n]["clear"]["grip"]["R"]
                    t = s("Temps")
                    if g[0] + .05 < t < g[1] - .05:
                        gaps.append(min(max(abs((w - mid).dot(u)) - half, 0) ** 2 + (w.z - H) ** 2 for w in (m.get_socket_location(k) for k in ("handR", "t0R", "f10R", "f20R"))) ** .5)
                    marks = (g[0] + .1, (g[0] + g[1]) / 2, g[1] - .2)
                    if shots < 3 and t > marks[shots]:
                        self.photo("maison_%s_%s_%d" % (n, gait, shots + 1)); shots += 1
            e = she.get_actor_location(); far = ((e.x - to[0]) ** 2 + (e.y - to[1]) ** 2) ** .5
            self.ok("maison : porte %s en %s" % (n, gait), there and passed and far < 45 and skull < H and gaps and max(gaps) < 6.5, "chemin %s, passe %s, arrivée à %.0f cm en %.1f s ; crâne au plus haut %.1f pour un linteau à %.0f ; main au plus loin %.1f cm sur %d images ; sol %.0f" % (there, passed, far, GS.get_time_seconds(self.world()) - t0, skull, H, max(gaps or [-1]), len(gaps), floor))
        she.call_method("Cacher"); yield .3


def house():
    import essai_couloir as C
    os.makedirs(T.PHOTOS, exist_ok=True); f = os.path.join(T.PHOTOS, "essai.json"); keep = C.OUT
    if os.path.exists(f):
        os.remove(f)
    C.background(False); C.sound(False); LES.load_level("/Game/Couloir/Couloir"); r = House(); r.tale = "traque"; C.OUT = T.PHOTOS; end = r.end
    def finish():
        end(); C.OUT = keep
    r.end = finish; r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r
