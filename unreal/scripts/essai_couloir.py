"""Plays the corridor by itself inside the open editor: walks, runs, bumps into things, uses everything, listens at the old door.

import essai_couloir; essai_couloir.start()      about one minute; results in build/unreal/captures/jeu/essai.json, pictures next to it
"""
import json, math, os, time, traceback
import unreal

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
OUT = os.path.join(ROOT, "build/unreal/captures/jeu")
LES, UES, GS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem), unreal.GameplayStatics
EYE = 162.0
FOCUS = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")       # the editor drops to a few images a second behind another window


def background(slow):
    FOCUS.set_editor_property("bThrottleCPUWhenNotForeground", slow)


class Run:
    def __init__(self):
        self.checks, self.held, self.t0, self.next, self.ms, self.last = [], set(), time.time(), 0.0, [], None

    # ---- tools
    def world(self): return UES.get_game_world()
    def find(self, cls): return [a for a in GS.get_all_actors_of_class(self.world(), unreal.Actor) if a.get_class().get_name() == cls]
    def console(self, c): unreal.SystemLibrary.execute_console_command(self.world(), c)
    def p(self, n): return self.me.get_editor_property(n)
    def c(self, n): return self.hall.get_editor_property(n)
    def speed(self): return self.me.get_velocity().length()
    def plays(self, n): return self.c(n).audio_component.is_playing()

    def key(self, k, down):
        if self.world() and GS.get_player_pawn(self.world(), 0):              # a key sent without a running game crashes the whole editor
            self.console("Input.%skey %s" % ("+" if down else "-", k))
        (self.held.add if down else self.held.discard)(k)

    def tap(self, k):
        self.key(k, True); yield 0; self.key(k, False); yield .25           # one frame only: Input.+key presses the key again at every frame

    def go(self, x, y, yaw=-90, pitch=0):
        self.me.set_actor_location(unreal.Vector(x, y, 87), False, True); self.me.set_editor_property("Yaw", yaw); self.me.set_editor_property("Pitch", pitch)

    def look(self, x, y, t):                                     # stand at x, y and look at the point t
        dx, dy, dz = t[0] - x, t[1] - y, t[2] - EYE
        self.go(x, y, math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, math.hypot(dx, dy))))

    def photo(self, n): self.console('HighResShot 1280x720 filename="%s/%s.png"' % (OUT.replace("\\", "/"), n))

    def ok(self, name, good, seen=""):
        self.checks.append(dict(essai=name, ok=bool(good), vu=str(seen)))

    # ---- what happens
    def play(self):
        ok, use = self.ok, {a.get_editor_property("Id"): a for a in self.find("BP_Interaction_C")}
        yield 3.6
        ok("texte d'arrivée", "changé" in self.c("SousTitre") and self.c("FinSousTitre") > self.c("Temps"), self.c("SousTitre"))
        ok("pluie, vent, tonalité jouent", all(self.plays(n) for n in ("Pluie", "Vent", "Tonalite")), [n for n in ("Pluie", "Vent", "Nappe", "Tonalite", "Coeur", "Souffle") if self.plays(n)])
        self.photo("1_arrivee"); yield .6
        self.key("W", True); yield 1.5; ok("marche à 155", abs(self.speed() - 155) < 8, round(self.speed()))
        self.key("LeftShift", True); yield 1.0; ok("course à 310", abs(self.speed() - 310) < 12, round(self.speed())); self.key("LeftShift", False); self.key("W", False)
        yield .8; ok("s'arrête", self.speed() < 5, round(self.speed()))
        yield from self.tap("F"); ok("F éteint", not self.p("Allumee")); self.photo("2_sans_lampe"); yield .5
        yield from self.tap("F"); ok("F rallume", self.p("Allumee")); yield from self.tap("F"); yield from self.tap("F"); ok("F deux fois de plus", self.p("Allumee"))
        ok("aide au clavier", "marcher" in self.c("Aide"), self.c("Aide"))
        for name, x, y, yaw, bad in (("mur droit", 0, -200, 0, lambda q: q.x > 72), ("mur gauche", 0, -200, 180, lambda q: q.x < -72), ("porte d'entrée", 0, -80, 90, lambda q: q.y > -23), ("console", 0, -275, 0, lambda q: q.x > 35),
                                      ("bidons", 0, -475, 0, lambda q: q.x > 32), ("vieille porte", 0, -1010, -90, lambda q: q.y < -1087)):
            self.go(x, y, yaw); self.key("W", True); yield 1.5; self.key("W", False); q = self.me.get_actor_location()
            ok("bloqué par : " + name, not bad(q) and q.z > 80, "x %.0f y %.0f z %.0f" % (q.x, q.y, q.z)); yield .15
        self.go(0, -447, 180); self.key("W", True); yield 2.8; self.key("W", False); q = self.me.get_actor_location()
        if 4 in use:
            ok("salon fermé", q.x > -73, "x %.0f" % q.x)
        else:
            ok("on entre au salon", q.x < -150 and q.z > 80, "x %.0f y %.0f z %.0f" % (q.x, q.y, q.z)); self.look(-150, -447, (-330, -560, 90)); yield .5; self.photo("8_salon"); yield .5
        for i, name, x, y, said in ((1, "téléphone", -5, -260, None), (2, "miroir", -20, -275, "couvert"), (3, "sortie", 10, -90, "ouvre plus"), (4, "salon", -10, -447, "Coincée")):
            if i not in use:
                continue
            t = use[i].get_actor_location(); self.look(x, y, (t.x, t.y, t.z)); yield .3
            ok("vise : " + name, self.p("Cible") == use[i] and self.p("Invite").startswith("[E]"), self.p("Invite"))
            if i == 2:
                self.photo("3_miroir"); yield .3
            yield from self.tap("E"); yield .4
            ok("utilise : " + name, said in self.c("SousTitre") if said else not self.plays("Tonalite") and not use[i].get_editor_property("Actif"), self.c("SousTitre"))
        t = use[5].get_actor_location(); self.look(5, -1010, (t.x, t.y, t.z)); yield .3
        ok("vise : vieille porte", self.p("Cible") == use[5], self.p("Invite")); yield from self.tap("E"); yield .3
        ok("fermée à clé", "Fermée" in self.c("SousTitre") and self.c("Etat") == 1, self.c("SousTitre")); self.photo("4_vieille_porte")
        yield 7.0; ok("la voix", "tabburt" in self.c("SousTitre"), self.c("SousTitre")); ok("on peut écouter", use[6].get_editor_property("Actif")); self.photo("5_voix"); yield .5
        t = use[6].get_actor_location(); self.look(-15, -1020, (t.x, t.y, t.z)); yield .3
        ok("vise : écouter", self.p("Cible") == use[6], self.p("Invite")); yield from self.tap("E"); yield 2.4
        ok("le cœur, puis le souffle", self.plays("Coeur") and self.plays("Souffle")); yield 3.6
        ok("quelqu'un respire", "respire" in self.c("SousTitre"), self.c("SousTitre"))
        i = 0
        while self.c("Niveau") > .5 and i < 60:
            i += 1; yield .2
        ok("la lampe tombe", self.c("Niveau") < .5, self.c("Niveau")); self.photo("6_coup"); yield .5
        self.go(0, -80); yield .5
        yield from self.tap("Escape"); ok("Échap met en pause", self.p("Pause")); self.photo("7_pause"); yield .4
        yield from self.tap("LeftMouseButton"); ok("clic reprend", not self.p("Pause"))

    # ---- one step per frame
    def tick(self, dt):
        try:
            if not self.world() or not GS.get_player_pawn(self.world(), 0):
                if self.last or time.time() - self.t0 > 40:
                    self.ok("la partie va au bout", False, "arrêtée après : " + (self.checks[-1]["essai"] if self.checks else "rien")); self.end()
                return
            if not hasattr(self, "me"):
                self.me, self.hall = GS.get_player_pawn(self.world(), 0), self.find("BP_Couloir_C")[0]; self.steps = self.play()
            now, game = time.time(), GS.get_time_seconds(self.world())       # waits follow the game's clock, speed is read on the wall clock: Slate cuts its own at 125 ms
            if self.last:
                self.ms.append((now - self.last) * 1000)
            self.last = now
            if game >= self.next:
                self.next = game + next(self.steps)
        except StopIteration:
            self.end()
        except BaseException:
            self.ok("script", False, traceback.format_exc()[-600:]); self.end()

    def end(self):
        unreal.unregister_slate_post_tick_callback(self.handle); background(True)
        for k in list(self.held):
            self.key(k, False)
        ms = sorted(self.ms[60:]) or [0]
        json.dump(dict(duree=round(time.time() - self.t0), images=len(self.ms), reussis=sum(x["ok"] for x in self.checks), total=len(self.checks), ms_median=round(ms[len(ms) // 2], 1), ms_99=round(ms[int(len(ms) * .99)], 1), essais=self.checks), open(os.path.join(OUT, "essai.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        LES.editor_request_end_play()


def start(level="/Game/Couloir/Couloir"):
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(os.path.join(OUT, "essai.json")):
        os.remove(os.path.join(OUT, "essai.json"))
    background(False); LES.load_level(level); r = Run(); r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play()
    return r
