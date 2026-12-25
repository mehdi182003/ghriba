"""Tries BP_Teryel in a running game, in /Game/Essais/Teryel (build_teryel.essai()). Results in build/unreal/captures/teryel/essai.json, pictures next to it.

import essai_teryel; essai_teryel.start()
"""
import json, os, time
import unreal
from essai_couloir import Run as Base, LES, GS, background
import build_teryel as T

V = unreal.Vector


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
        b, dt = self.elle.get_actor_location(), GS.get_time_seconds(self.world()) - t; ok("Jouer : la marche avance à 55 cm/s, tout droit", abs((b.y - a.y) / dt - 55) < 9 and abs(b.x - a.x) < 3, "%.1f cm/s, écart %.1f" % ((b.y - a.y) / dt, b.x - a.x))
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
        me.set_actor_location(V(-250, 300, 100), False, True)
        for gait, speed in (("marche", 55), ("course", 340), ("quatre_pattes", 135), ("traque", 45)):
            self.do("Montrer", V(200, -250, 0), V(200, 300, 0), "attente"); yield .4
            self.do("Aller", V(-200, 150, 0), gait); t = GS.get_time_seconds(self.world()); a = where(); path, last, snap, z = 0.0, a, False, []
            while not self.e("Arrivee") and GS.get_time_seconds(self.world()) - t < 16:
                yield .05; b = where(); path += (b - last).length(); last = b; z.append(self.feet())
                if not snap and path > (150 if gait != "course" else 260):
                    snap = True; self.photo("jeu_aller_" + gait)
                self.do("Aller", V(-200, 150, 0), gait)
            dt = GS.get_time_seconds(self.world()) - t; ok("Aller en " + gait, far(-200, 150) < 45 and not self.e("Bloquee") and abs(path / max(dt, .01) - speed) < speed * .2, "%.1f s, %.0f cm parcourus, %.0f cm/s, à %.0f cm du point, chevilles entre %.1f et %.1f cm" % (dt, path, path / max(dt, .01), far(-200, 150), min(z), max(z)))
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

    def play(self):
        yield from self.scene(); yield from self.walk()


def start():
    os.makedirs(T.PHOTOS, exist_ok=True); f = os.path.join(T.PHOTOS, "essai.json")
    if os.path.exists(f):
        os.remove(f)
    background(False); LES.load_level(T.ROOM); r = Run(); r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play(); return r
