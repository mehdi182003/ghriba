"""Plays the corridor by itself inside the open editor: walks, runs, bumps into things, uses everything, listens at the old door.

import essai_couloir; essai_couloir.start()                                 everything one can touch in the corridor
essai_couloir.start("/Game/Maison/Maison", tale=True)                       the story, from the letter to the open door
essai_couloir.start("/Game/Maison/Maison", tale="feu")                      the old house, from the bracelets to what waits in the corridor
essai_couloir.start("/Game/Maison/Maison", tale="traque")                   she walks the corridor, one hides, one is caught
essai_couloir.start("/Game/Maison/Maison", tale=["cuisine", "cour"])         every step of enigmes.py in these places, in the order a player can do them; what only another place gives is lent, and said so
essai_couloir.start("/Game/Maison/Maison", tale="image")                    the four picture modes: keys, frame time, pictures (modes.json)
essai_couloir.start("/Game/Maison/Maison", tale="mesure")                   frame time in each place, looking all around (fluidite.json)
essai_couloir.start("/Game/Maison/Maison", tale="marche foret")               the player walks the whole path of a place on foot, doors included (foret, ecole)
essai_couloir.start("/Game/Maison/Maison", tale="visite")                   the visit (V on the title screen): every stop, a picture of each, flying
About one minute each; results in build/unreal/captures/jeu/essai.json, pictures next to it
"""
import json, math, os, time, traceback
import unreal
import reglages

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
OUT = os.path.join(ROOT, "build/unreal/captures/jeu")
LES, UES, GS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem), unreal.GameplayStatics
EYE, LOW = 162.0, 70.0
FOCUS = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")       # the editor drops to a few images a second behind another window


def background(slow):
    FOCUS.set_editor_property("bThrottleCPUWhenNotForeground", slow)


def sound(on):
    """The checks run at night: nobody should hear her scream."""
    try:
        unreal.get_default_object(unreal.LevelEditorPlaySettings).set_editor_property("enable_game_sound", on)
    except Exception as e:
        unreal.log_warning("GHRIBA son : %s" % e)


# the way through a place, metres in its own frame: (x, y), then what happens there: "bas" stoop from here, "haut" stand up again, "piece:..." open this, "photo:..." take a picture
TRAJETS = dict(foret=[(-7, -66), (-5.6, -58.5), (-4.75, -56.2), "photo:sentier", (-3.9, -54), (-1, -49), (2.1, -44.6), "photo:passerelle", (3.2, -42), (4.4, -39), (4.75, -36.2), "photo:tronc", "bas", (3.9, -33.6), (3.0, -30.8), "haut", (1, -28), (-2.4, -25.8), (-4, -22.5), "photo:chene", (-3.5, -16), (-.4, -10.5), "photo:clairiere", (.9, -3.2), (2.05, -1.5), "piece:porte_voix_3", "photo:porte", (2.05, .2), (2.05, 1.5), "bas", (2.30, 3.0), (2.95, 4.6), "photo:passage", (2.95, 6.3), (2.0, 7.9), (.9, 9.0), "haut", "photo:grotte"],
               ecole=[(4.9, -16.0), "piece:portail_ecole_d", (5.5, -14.2), (4.9, -11.5), "photo:cour", (4.9, -7), (1.2, -4.6), (1.2, -1.4), "piece:porte_classe", "photo:preau", (1.2, 1.0), "photo:classe", (2.1, 1.9), (2.1, 4.0), "photo:tableau"],
              sous_sol=[(-3.3, 18.35), "bas", (-3.3, 19.55), (-3, 20.45), (-2.7, 21.35), (-2.25, 22.1), "photo:escalier", (-2.25, 23.3), "photo:silos", (-1.2, 22.25), (-0.45, 22.7), (0.15, 23.3), (0.45, 24.2), (1.2, 24.65), (1.95, 25.1), "photo:galerie", (2.7, 25.55), (3.45, 26), (4.05, 26.6), (4.5, 27.35), (4.95, 28.1), (5.25, 29), "photo:etai", (5.1, 30.05), (4.8, 30.95), (4.35, 31.7), (3.75, 32.3), (3, 33), "haut", "photo:ossuaire", "bas", (2.1, 33.05), (1.2, 33.35), (0, 33.35), (-0.75, 32.9), "photo:descente", (-1.35, 32.3), (-2.1, 31.85), (-2.4, 30.95), (-2.7, 30.05), (-2.7, 28.85), "haut", "photo:garde_manger", "bas", (-2.7, 27.65), (-2.7, 26.45), (-2.55, 25.6), "photo:corde"])

# settings tried one by one by "mesure <place>"
COUTS = [("r.Lumen.DiffuseIndirect.Allow", 0), ("r.Lumen.ScreenProbeGather.AdaptiveProbeAllocationFraction", 0.15), ("r.Lumen.ScreenProbeGather.NumAdaptiveProbes", 0), ("r.Lumen.ScreenProbeGather.ScreenTraces", 0), ("r.Lumen.ScreenProbeGather.TracingOctahedronResolution", 6), ("r.Lumen.ScreenProbeGather.RadianceCache", 0), ("r.Lumen.ScreenProbeGather.DownsampleFactor", 32), ("r.Lumen.ScreenProbeGather.IntegrationTileClassification", 0), ("r.Lumen.TranslucencyVolume.Enable", 0), ("r.Lumen.ScreenProbeGather.Temporal", 0), ("r.VolumetricFog", 0)]
PIEDS = dict(foret=(-5.6, 1.6), ecole=(-.4, 1.6), sous_sol=(-2.9, 8.0))      # metres: height of the ground where he starts, how far down he may go
SAIT = dict(sous_sol=["porte_ouverte", "feu_ranime", "apparition", "paille"])


class Run:
    def __init__(self):
        self.checks, self.held, self.t0, self.next, self.ms, self.last, self.log = [], set(), time.time(), 0.0, [], None, []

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
        self.me.set_actor_location(unreal.Vector(x, y, 87), False, True); self.put("Yaw", yaw); self.put("Pitch", pitch)

    def put(self, name, value):
        """A variable of the player, without telling the editor: told, it builds her components again, and the torch leaves her hand."""
        self.me.set_editor_property(name, value, unreal.PropertyAccessChangeNotifyMode.NEVER)

    def look(self, x, y, t):                                     # stand at x, y and look at the point t
        dx, dy, dz = t[0] - x, t[1] - y, t[2] - EYE
        self.go(x, y, math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, math.hypot(dx, dy))))

    def photo(self, n): self.console('HighResShot 1280x720 filename="%s/%s.png"' % (OUT.replace("\\", "/"), n))

    def ok(self, name, good, seen=""):
        self.checks.append(dict(essai=name, ok=bool(good), vu=str(seen)))

    # ---- what happens
    def title(self):
        """Through the title screen into a new game. "Essai" keeps the run away from the real saved game."""
        yield .8; self.ok("écran titre", self.c("Titre") and self.c("Noir") == 1 and self.c("Message") == "GHRIBA", self.c("Aide")); self.photo("0_titre"); yield .5
        q = self.me.get_actor_location(); self.key("W", True); yield .4; self.key("W", False); self.ok("on ne bouge pas pendant le titre", (self.me.get_actor_location() - q).length() < 3)
        yield from self.tap("N"); self.ok("N : nouvelle partie", not self.c("Titre"))

    def play(self):
        ok, use = self.ok, {a.get_editor_property("Id"): a for a in self.find("BP_Interaction_C")}
        yield from self.title(); yield 5.0
        ok("texte d'arrivée", "changé" in self.c("SousTitre") and self.c("FinSousTitre") > self.c("Temps"), self.c("SousTitre"))
        mute = "-nosound" in unreal.SystemLibrary.get_command_line().lower()                   # nothing plays, nothing to check: said as such
        ok("pluie, vent, tonalité jouent" if not mute else "son coupé, non vérifié : pluie, vent, tonalité", mute or all(self.plays(n) for n in ("Pluie", "Vent", "Tonalite")), [n for n in ("Pluie", "Vent", "Nappe", "Tonalite", "Coeur", "Souffle") if self.plays(n)])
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
        ok("fermée à clé", "Fermée" in self.c("SousTitre") and self.c("Etat") == 0, self.c("SousTitre")); self.photo("4_vieille_porte"); yield .5
        self.go(0, -80); yield .5
        yield from self.tap("Escape"); ok("Échap met en pause", self.p("Pause")); self.photo("7_pause"); yield .4
        yield from self.tap("LeftMouseButton"); ok("clic reprend", not self.p("Pause"))

    # ---- the story: letter, key, knocks, the wrong voice, the bracelets, the open door
    def knows(self, n): return n in [str(x) for x in self.c("Connait")]

    def until(self, f, most):
        t = 0.0
        while not f() and t < most:
            t += .1; yield .1

    def step(self, name, x, y):                                  # stand at x, y, look at a step of enigmes.py and use it
        a = next((b for b in self.find("BP_Etape_C") if b.get_editor_property("Nom") == name), None)
        self.ok("étape posée : " + name, a)
        if a:
            yield .2; t = a.get_actor_location(); self.look(x, y, (t.x, t.y, t.z)); yield .4
            yield from self.until(lambda: self.p("Cible") == a, 1.5); self.ok("vise : " + name, self.p("Cible") == a, self.p("Invite")); yield from self.tap("E"); yield .5
            self.ok("fait : " + name, self.knows(name))

    def story(self):
        ok, use = self.ok, {a.get_editor_property("Id"): a for a in self.find("BP_Interaction_C")}; yield from self.title(); yield 2.5
        self.go(0, -447, 180); yield 1.5
        for name, words in (("lettre", "Ma fille"), ("cle", "vieille maison")):
            yield from self.step(name, -250, -500)
            ok("lit : " + name, self.p("Lit") and words in self.p("Page"), self.p("Page")[:60]); self.photo("h_" + name); yield .6
            yield from self.tap("E"); ok("repose : " + name, not self.p("Lit"))
        self.key("Tab", True); yield .3; self.photo("h_sac"); yield .5; self.key("Tab", False)
        yield from self.until(lambda: self.c("Etat") == 2, 14); ok("on frappe", self.c("Etat") == 2)
        t = use[5].get_actor_location(); self.look(5, -1010, (t.x, t.y, t.z)); yield .4; yield from self.tap("E"); yield 2.6
        ok("ouvrir à la voix tue", self.c("Noir") > .9 and "voix" in self.c("Message"), self.c("Message")); self.photo("h_mort")
        yield from self.until(lambda: not self.c("Occupe"), 8); ok("on recommence devant la porte", self.c("Etat") == 2 and abs(self.me.get_actor_location().y + 800) < 60, self.c("Etat"))
        for n, words, state in ((1, "respire", 2), (2, "tintent", 4)):
            yield from self.until(lambda: self.c("Etat") == state and use[6].get_editor_property("Actif"), 30)
            t = use[6].get_actor_location(); self.look(-15, -1020, (t.x, t.y, t.z)); yield .4; yield from self.tap("E")
            yield from self.until(lambda: words in self.c("SousTitre"), 8); ok("écoute %d" % n, words in self.c("SousTitre"), self.c("SousTitre"))
            yield from self.until(lambda: self.c("AEcoute"), 8)
        yield .5; t = use[5].get_actor_location(); self.look(5, -1010, (t.x, t.y, t.z)); yield .4; yield from self.tap("E")
        yield from self.until(lambda: self.c("Angle") > 100, 8); ok("la porte s'ouvre", self.c("Angle") > 100, round(self.c("Angle"))); self.photo("h_ouverte"); yield .6
        self.go(-10, -1040, -90); self.key("W", True); yield 2.2; self.key("W", False); q = self.me.get_actor_location()
        ok("on entre dans l'axxam", q.y < -1180 and q.z > 40, "x %.0f y %.0f z %.0f" % (q.x, q.y, q.z)); self.photo("h_axxam"); yield .6

    # ---- the old house: bracelets, the fire that dies, the embers, what waits at the end of the corridor
    def fire(self):
        ok = self.ok; feu = (self.find("BP_Feu_C") or [None])[0]; yield .5
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0).items():
            self.hall.set_editor_property(k, v)
        if feu is None:                                          # the axxam only loads once the player is near
            self.go(0, -900, -90); yield 3.0; feu = (self.find("BP_Feu_C") or [None])[0]
        ok("le foyer est là", feu)
        if feu is None:
            return
        f = lambda n: feu.get_editor_property(n)
        self.hall.set_editor_property("Connait", ["porte_ouverte", "objet:La clé de la vieille maison"]); self.hall.set_editor_property("Etat", 5); self.hall.set_editor_property("AngleBut", 104.0); yield .5
        a = next((b for b in self.find("BP_Etape_C") if b.get_editor_property("Nom") == "bracelets"), None); ok("les bracelets sont posés", a)
        t = a.get_actor_location(); self.go(t.x, t.y + 130, -90); yield 1.0; self.photo("f_metier"); yield from self.step("bracelets", t.x, t.y + 130)
        yield from self.until(lambda: f("Moment") == 2, 9); ok("le feu meurt, la porte claque", f("Niveau") < .1 and abs(self.hall.get_editor_property("Angle")) < 5, "niveau %.2f" % f("Niveau")); self.photo("f_noir")
        h = feu.get_actor_location(); self.look(h.x - 20, h.y + 125, (h.x, h.y, h.z)); yield .5; ok("vise : les braises", self.p("Cible") == feu, self.p("Invite"))
        self.key("E", True); yield from self.until(lambda: f("Haleine") > .2, 3); ok("souffler ranime les braises", f("Haleine") > .2, round(f("Haleine"), 2)); yield from self.until(lambda: f("Moment") == 3, 7); self.key("E", False); ok("le feu reprend", f("Moment") == 3)
        yield from self.until(lambda: self.knows("feu_ranime"), 12); self.photo("f_feu"); yield 3.2; ok("la porte se rouvre", self.hall.get_editor_property("Angle") > 60, round(self.hall.get_editor_property("Angle")))
        self.go(0, -1000, 90); yield .3; self.go(0, -930, 90); yield 1.6; ok("apparition", self.hall.get_editor_property("Etat") == 6); self.photo("f_apparition")
        yield from self.until(lambda: self.knows("cuisine_ouverte") or not self.find("BP_Etape_C"), 14); ok("elle disparaît, l'histoire continue", self.knows("apparition"), [str(x) for x in self.hall.get_editor_property("Connait")])

    # ---- the puzzles: each step of the table, from a spot where a player can stand and see it
    def ray(self, a, b):
        h = unreal.SystemLibrary.line_trace_single(self.world(), a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [self.me], unreal.DrawDebugTrace.NONE, True)
        return h.to_tuple() if h else None                       # 4 location, 6 normal, 9 actor

    def spot(self, t, reach, sur="", crouch=False):
        """Where to use the point t from: floor under the feet, room for the body, nothing in front of the eyes but the object it sits on (as BP_Joueur.Chercher). x, y, floor, crouched; None if there is no such place, and self.why says what is in the way."""
        V, kinds, why = unreal.Vector, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], {}
        no = lambda what: why.__setitem__(what, why.get(what, 0) + 1); name = lambda a: a.get_actor_label() if a else "?"
        for low in (False, True) if crouch else (False,):
            for d in (95, 125, 65, 150):
                if d > reach - 8:
                    continue
                for k in range(16):
                    x, y = t.x + d * math.cos(k * math.pi / 8), t.y + d * math.sin(k * math.pi / 8); h = self.ray(V(x, y, t.z + 40), V(x, y, t.z - 260))
                    if not h or h[6].z < .7:
                        no("pas de sol"); continue
                    z = h[4].z; hit = self.ray(V(x, y, z + (LOW if low else EYE)), t)
                    if hit and (hit[4] - t).length() > 24 and not (sur and hit[9] and hit[9].actor_has_tag(sur)):
                        no("vue: " + name(hit[9])); continue
                    c = unreal.SystemLibrary.capsule_overlap_actors(self.world(), V(x, y, z + (56 if low else 104)), 26.0, 26.0 if low else 70.0, kinds, None, [self.me])
                    if c:
                        no("place: " + name(c[0])); continue
                    return x, y, z, low
        self.why = ", ".join("%s %d" % (a, b) for a, b in sorted(why.items(), key=lambda q: -q[1])[:5]); return None

    def puzzles(self, places):
        import enigmes
        ok, hall = self.ok, self.hall; yield .5
        # "Traque" taken: she stays away. She caught the player in the bathroom once, in the middle of the steps
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0, Traque=True).items():
            hall.set_editor_property(k, v)
        know = lambda: [str(x) for x in self.c("Connait")]
        hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime"]); yield .5
        todo = [(l, e) for l in places for e in enigmes.etapes(l)]; shots = os.path.join(OUT, "enigmes"); os.makedirs(shots, exist_ok=True)
        tried, opening = set(), False
        while todo:
            have = set(know()); k = next((i for i, (_, e) in enumerate(todo) if e["nom"] in have or set(e["apres"] + e["exige"]) <= have), None)
            if k is None:                                        # nothing more can be done with what these places give
                m = next((m for m in ("vis_basse", "presse", "bassin_3", "source_ouverte") if m not in have and m not in tried and any(m in e["apres"] for _, e in todo) and (m != "presse" or "vis_posee" in have)), None)
                if m:                                            # a mechanism gives it
                    tried.add(m); yield from dict(vis_basse=self.mill, presse=self.press, bassin_3=self.basins, source_ouverte=self.basins)[m](); continue
                need = set(todo[0][1]["apres"] + todo[0][1]["exige"]) - have; hall.set_editor_property("Connait", know() + sorted(need)); self.checks.append(dict(essai="prêté", ok=True, vu=", ".join(sorted(need)))); yield .3; continue
            if opening:                                                      # leaves still swinging: where he will stand and look from is chosen once they are at rest
                yield 2.5
            l, e = todo.pop(k); opening = bool(e["ouvre"]); n = e["nom"]; x, y, z = enigmes.monde(l, e["ou"]); t = unreal.Vector(100 * x, -100 * y, 100 * z); me = lambda: next((b for b in self.find("BP_Etape_C") if b.get_editor_property("Nom") == n), None)
            if n in know() and not e["garder"]:                                  # another step gave it (coming up through the trap moves the straw)
                yield .3; ok("%s : %s, déjà fait par ailleurs" % (l, n), not me() or not me().get_editor_property("Actif")); continue
            if (self.me.get_actor_location() - t).length() > 1500 or not me():       # let the place load around the player, who does not fall meanwhile
                self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(t + unreal.Vector(0, 0, 60), False, True); yield from self.until(me, 12); yield .4; self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
            a = me()
            if not a:
                ok("%s : %s" % (l, n), False, "étape absente du niveau"); continue
            if e["auto"]:
                yield from self.until(lambda: self.knows(n), e["delai"] + 4); ok("%s : %s (seule)" % (l, n), self.knows(n)); continue
            t = a.get_actor_location(); s = self.spot(t, e["portee"], e["sur"], True)
            for _ in range(9):                                              # the floor belongs to another place, still loading
                if s or not self.why.startswith("pas de sol"):
                    break
                self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(t + unreal.Vector(0, 0, 60), False, True)      # or he falls out of the zone that loads it
                yield 1.0; s = self.spot(t, e["portee"], e["sur"], True); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
            if not s:
                ok("%s : %s" % (l, n), False, "aucune place d'où on la voie | " + self.why); hall.set_editor_property("Connait", know() + [n] + e["donne"]); yield .2; continue
            self.look(s[0], s[1], (t.x, t.y, t.z - s[2])); q = self.me.get_actor_location(); self.me.set_actor_location(unreal.Vector(q.x, q.y, s[2] + 87), False, True); self.key("C", s[3]); yield .35
            if s[3]:
                yield .5; self.put("Pitch", math.degrees(math.atan2(t.z - s[2] - LOW, math.hypot(t.x - s[0], t.y - s[1])))); yield .2
            yield from self.until(lambda: self.p("Cible") == a, 1)
            aim = self.p("Cible"); seen = self.p("Invite"); self.console('HighResShot 960x540 filename="%s/%s_%s.png"' % (shots.replace("\\", "/"), l, n)); yield .25
            yield .3; yield from self.until(lambda: self.p("Cible") == a, 3); b = self.p("Cible"); yield from self.tap("E"); c = self.p("Cible"); yield from self.until(lambda: self.knows(n) or self.p("Lit"), 1.5); again = not self.knows(n) and not self.p("Lit")
            if again:                                                         # a picture can swallow the key: a second press, held as a finger does, tells a lost key from a step that refuses
                self.log.append("%s : premier appui perdu ; visait %s, puis %s, puis %s ; actif %s, utilise %s" % (n, *(x.get_actor_label() if x else "rien" for x in (b, c, self.p("Cible"))), a.get_editor_property("Actif"), a.get_editor_property("Utilise")))
                q = self.me.get_actor_location(); eye = q.z - (42 if s[3] else 87) + (LOW if s[3] else EYE)      # pushed aside by a curtain, a stool: he looks at it again from where he is
                self.put("Yaw", math.degrees(math.atan2(t.y - q.y, t.x - q.x))); self.put("Pitch", math.degrees(math.atan2(t.z - eye, math.hypot(t.x - q.x, t.y - q.y)))); yield .5
                self.key("E", True); yield 0 if e["page"] else .12; self.key("E", False); yield from self.until(lambda: self.knows(n), 2.5)      # held, Input.+key presses again at every frame: a page would close as soon as it opens
            if e["page"]:                                                     # known a little before the page is up
                yield from self.until(lambda: self.p("Lit"), 1.5)
            page = self.p("Lit")
            if page:
                self.console('HighResShot 960x540 filename="%s/%s_%s_page.png"' % (shots.replace("\\", "/"), l, n)); yield .3; yield from self.tap("E"); yield from self.until(lambda: not self.p("Lit"), 1)
                if self.p("Lit"):                                              # the picture swallowed the key
                    yield from self.tap("E"); yield from self.until(lambda: not self.p("Lit"), 1)
            if e["vers"]:                                                      # there, on his feet, with the picture back: the step is unloaded on the way
                q = self.me.get_actor_location(); far = lambda: (self.me.get_actor_location() - q).length(); yield from self.until(lambda: far() > 150 and not self.c("Occupe") and self.c("Noir") < .05, 14); yield .5
                ok("%s : %s emmène ailleurs" % (l, n), far() > 150 and not self.c("Occupe") and self.c("Noir") < .05 and abs(self.me.get_velocity().z) < 5, "%.0f m, noir %.1f, vitesse %.0f" % (far() / 100, self.c("Noir"), self.me.get_velocity().length())); self.photo("va_" + n); yield .3
            ok("%s : %s" % (l, n), aim == a and self.knows(n) and bool(page) == bool(e["page"]) and not self.p("Lit"), seen if aim == a else "vise %s (%s)%s" % (aim.get_actor_label() if aim else "rien", seen, " cachée" if aim and aim.get_editor_property("hidden") else "")); self.checks[-1]["vu"] += " (accroupi)" * s[3] + " (2e appui)" * again + ("" if self.knows(n) else " | pas fait, dit : %s | place %s, joueur %s, objet %s" % (self.c("SousTitre"), tuple(round(v) for v in s[:3]), self.me.get_actor_location().to_tuple(), t.to_tuple())); self.key("C", False)

    # ---- mechanisms of build_mecanismes.py, used the way a player does
    def land(self, x, y):                                       # metres, Blender axes: on whatever floor is there, once the place is loaded
        V = unreal.Vector; self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(V(100 * x, -100 * y, 150), False, True); yield 1.5
        h = self.ray(V(100 * x, -100 * y, 150), V(100 * x, -100 * y, -250)); z = h[4].z if h else 0; self.me.set_actor_location(V(100 * x, -100 * y, z + 88), False, True); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING); yield .3

    def mill(self):
        yield from self.land(401.8, -2.5); yield from self.until(lambda: self.find("BP_Meule_C"), 10); w = (self.find("BP_Meule_C") or [None])[0]; ok = self.ok; ok("la meule est là", w)
        if not w:
            return
        f = lambda n: w.get_editor_property(n); axle = f("Axe").get_actor_location(); t = w.get_actor_location(); a = math.atan2(t.y - axle.y, t.x - axle.x); back = unreal.Vector(axle.x + 260 * math.cos(a), axle.y + 260 * math.sin(a), 0)
        yield from self.land(back.x / 100, -back.y / 100); me = self.me.get_actor_location(); self.put("Yaw", math.degrees(math.atan2(t.y - me.y, t.x - me.x))); self.put("Pitch", -20.0); yield .5
        ok("vise : la flèche", self.p("Cible") == w, self.p("Invite")); self.photo("m_meule"); yield .3; self.key("E", True); yield .3
        for sign, stop, most, name in ((-1, lambda: f("Moment") >= 2, 6, "dans le sens de Settut, ça cogne"), (1, lambda: f("Moment") == 4, 45, "dans l'autre sens, la vis descend")):
            self.key("W", True); t0 = time.time()
            while not stop() and time.time() - t0 < most:
                q = self.me.get_actor_location(); a = math.degrees(math.atan2(q.y - axle.y, q.x - axle.x)); r = math.hypot(q.x - axle.x, q.y - axle.y); self.put("Yaw", a + sign * (90 + max(-35, min(35, (r - 235) * .8)))); yield 0
            self.key("W", False); ok(name, stop(), "moment %s, angle %.0f, à %.0f cm de l'axe" % (f("Moment"), f("Angle"), r)); yield .3
        self.key("E", False); self.photo("m_vis_basse"); yield .5; ok("vis_basse", self.knows("vis_basse"))

    def press(self):
        w = (self.find("BP_Presse_C") or [None])[0]; ok = self.ok; ok("le pressoir est là", w)
        if not w:
            return
        t = w.get_actor_location(); s = self.spot(t, 190); ok("on peut se tenir devant le pressoir", s)
        if s:
            self.look(s[0], s[1], (t.x, t.y, t.z - s[2])); q = self.me.get_actor_location(); self.me.set_actor_location(unreal.Vector(q.x, q.y, s[2] + 87), False, True); yield .5
            ok("vise : le pressoir", self.p("Cible") == w, self.p("Invite")); self.key("E", True); yield from self.until(lambda: w.get_editor_property("Moment") == 1, 8); self.photo("m_jus"); yield from self.until(lambda: self.knows("presse"), 12); self.key("E", False); self.photo("m_huile"); yield .5
        ok("presse", self.knows("presse"))

    def basins(self):
        import enigmes
        P = enigmes.pieces("source"); hall, ok = self.hall, self.ok; yield from self.land(-402.9, -4.6); hall.set_editor_property("Connait", [str(x) for x in self.c("Connait")] + [x for x in enigmes.LAMPES + [enigmes.HUILE_NEUVE] if not self.knows(x)]); yield .3
        for rank, n in enumerate((2, 1, 7, 9)):
            if rank == 2:
                yield from self.bride()
            x, y, z = enigmes.monde("source", P["place_lampe_%d" % n]["origine"]); t = unreal.Vector(100 * x, -100 * y, 100 * z + 8); w = min(self.find("BP_Lampe_C") or [None], key=lambda b: (b.get_actor_location() - t).length() if b else 0)
            s = self.spot(w.get_actor_location(), 170) if w else None; ok("place de lampe %d atteinte" % n, s, w)
            if s:
                t = w.get_actor_location(); self.look(s[0], s[1], (t.x, t.y, t.z - s[2])); q = self.me.get_actor_location(); self.me.set_actor_location(unreal.Vector(q.x, q.y, s[2] + 87), False, True); yield .4; yield from self.tap("E"); yield .4; ok("lampe %d posée" % n, w.get_editor_property("Eclaire"), self.p("Invite")); self.photo("s_lampe_%d" % n); yield .3
        yield from self.until(lambda: self.knows("source_ouverte"), 4); ok("les cinq bassins gardent la lumière", self.knows("source_ouverte"), [x for x in map(str, self.c("Connait")) if "bassin" in x]); yield 3.0; self.photo("s_ouverte"); yield .3

    def bride(self):
        """Two basins hold a light, three are dark: she comes behind his back, lifts her face when he walks up to her, and is gone."""
        ok, w = self.ok, (self.find("BP_Mariee_C") or [None])[0]; ok("la mariée est prête", w and not w.get_editor_property("La"), w)
        if not w:
            return
        f = lambda n: w.get_editor_property(n); shown = lambda n: all(a.static_mesh_component.is_visible() for a in f(n)); eye = lambda: GS.get_player_camera_manager(self.world(), 0).get_camera_location()
        yield from self.land(-399.7, 1.0); self.put("Yaw", -90.0); yield .5; w.set_editor_property("Repos", .1); yield from self.until(lambda: f("La"), 4); d = f("Ou") - eye(); sight = GS.get_player_camera_manager(self.world(), 0).get_camera_rotation().get_forward_vector()
        ok("elle vient dans son dos, à plus de 3 m", f("La") and shown("Loin") and not shown("Pres") and d.normal().dot(sight) < .2 and d.length() > 300, "à %.0f cm, cosinus %.2f" % (d.length(), d.normal().dot(sight)))
        if not f("La"):
            return
        q = self.me.get_actor_location(); t = f("Ou"); self.put("Yaw", math.degrees(math.atan2(t.y - q.y, t.x - q.x))); self.put("Pitch", -8.0); yield .6; ok("elle reste tant qu'il la regarde", f("La") and shown("Loin")); self.photo("s_mariee_loin"); yield .4
        k = 170 / max(1, math.hypot(t.x - q.x, t.y - q.y)); self.me.set_actor_location(unreal.Vector(t.x + (q.x - t.x) * k, t.y + (q.y - t.y) * k, q.z), False, True); yield .15; ok("de près, elle lève le visage", shown("Pres") and not shown("Loin")); self.photo("s_mariee_pres"); yield 1.0
        ok("puis il n'y a plus personne", not f("La") and not shown("Pres") and not shown("Loin")); self.put("Pitch", 0.0)

    # ---- a whole place on foot, with the keys: nothing may stop him
    def walk(self, place):
        import enigmes
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=5, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        self.hall.set_editor_property("Connait", SAIT.get(place, ["porte_ouverte"])); self.put("Allumee", True); way = TRAJETS[place]; spot = lambda q: [100 * a * b for a, b in zip(enigmes.monde(place, (*q, 0))[:2], (1, -1))]; x, y = enigmes.monde(place, (*way[0], 0))[:2]
        z, deep = [100 * q for q in PIEDS[place]]; self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(unreal.Vector(100 * x, -100 * y, z + 200), False, True)
        yield from self.until(lambda: self.ray(unreal.Vector(100 * x, -100 * y, z + 200), unreal.Vector(100 * x, -100 * y, z - 200)), 25); yield 2.0
        h = self.ray(unreal.Vector(100 * x, -100 * y, z + 200), unreal.Vector(100 * x, -100 * y, z - 200)); self.ok("le lieu est chargé, on a pied", h)
        if not h:
            return
        self.me.set_actor_location(unreal.Vector(100 * x, -100 * y, h[4].z + 88), False, True); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING); self.put("Pitch", -6.0); stuck = []; yield .5; low = 1e9
        for q in way[1:]:
            if isinstance(q, str):
                if q in ("bas", "haut"):
                    self.key("C", q == "bas"); yield .4; yield from self.until(lambda: self.me.get_editor_property("is_crouched") == (q == "bas"), 2)      # a place still being loaded delays it
                    if q == "bas":
                        self.ok("il s'accroupit", self.me.get_editor_property("is_crouched"))
                    if q == "haut":
                        self.ok("il se relève", not self.me.get_editor_property("is_crouched"), self.me.get_actor_location())
                elif q.startswith("piece:"):
                    leaf = next((a for a in self.find("BP_Ouvrant_C") if q in [str(t) for t in a.tags]), None); self.ok(q[6:] + " est là", leaf)
                    if leaf:
                        t = self.me.get_actor_location(); c = leaf.get_actor_bounds(False)[0]; self.put("Yaw", math.degrees(math.atan2(c.y - t.y, c.x - t.x))); yield .5; self.log.append("devant %s : vise %s, %s" % (q, self.p("Cible"), self.p("Invite"))); leaf.call_method("Aller", (1.0, 1.0)); yield from self.until(lambda: leaf.get_editor_property("Pos") > .95 * leaf.get_editor_property("Fin"), 6); self.ok(q[6:] + " s'ouvre", leaf.get_editor_property("Pos") > .8 * leaf.get_editor_property("Fin"), leaf.get_editor_property("Pos"))
                else:
                    yield .3; self.photo("p_%s_%s" % (place, q[6:])); yield .4
                continue
            t = spot(q); far = lambda: math.hypot(t[0] - self.me.get_actor_location().x, t[1] - self.me.get_actor_location().y); best, since = far(), GS.get_time_seconds(self.world()); self.key("W", True)
            while far() > 30:
                if (far() > 220) != ("LeftShift" in self.held):      # he runs, and slows down before each corner: at 13 images a second he would miss it
                    self.key("LeftShift", far() > 220)
                a = self.me.get_actor_location(); self.put("Yaw", math.degrees(math.atan2(t[1] - a.y, t[0] - a.x))); low = min(low, a.z); now = GS.get_time_seconds(self.world())
                if far() < best - 8:
                    best, since = far(), now
                if now - since > 2.5:
                    stuck.append(q); self.photo("p_%s_bloque_%d" % (place, len(stuck))); self.log.append("bloqué vers %s : à %.0f cm, en %s, touche %s" % (q, far(), a, (self.ray(a, a + unreal.Vector(t[0] - a.x, t[1] - a.y, 0).normal() * 90) or [None] * 10)[9])); yield .4
                    self.me.set_actor_location(unreal.Vector(t[0], t[1], a.z + 60), False, True); yield .5; break
                yield 0
            self.key("W", False); self.key("LeftShift", False)
        self.key("C", False); self.ok("tout le chemin à pied, sans rester pris", not stuck, stuck); self.ok("il n'est pas tombé sous le sol", low > z - deep, "au plus bas %.0f cm" % low)
        loose = next((a for a in self.find("BP_Libre_C") if "piece:passerelle_planche" in [str(t) for t in a.tags]), None)
        if loose:
            self.ok("la planche de la passerelle est tombée", loose.get_actor_location().z < -500, loose.get_actor_location())

    # ---- the visit: every stop, then flying
    def visit(self):
        ok = self.ok; yield .8; ok("titre propose la visite", "visiter" in self.c("Aide"), self.c("Aide")); yield from self.tap("V"); yield 1.0; ok("la visite commence", self.c("Visite") and not self.c("Titre")); names = [str(x) for x in self.p("Noms")]; points = list(self.p("Points"))
        for k in range(len(names)):
            if k:
                yield from self.tap("T")
            yield 1.0; yield from self.until(lambda: not self.p("Retombe") and not self.c("Voile") and self.c("Noir") < .02, 20); yield .7; q = self.me.get_actor_location(); d = q - points[k]; ok(names[k], math.hypot(d.x, d.y) < 60 and abs(d.z) < 160 and not self.p("Retombe") and self.p("Lieu") == k, "écart %.0f cm, hauteur %.0f, regarde %s" % (math.hypot(d.x, d.y), d.z, self.p("Regarde"))); self.photo("v_%02d" % k); yield .35
        yield 1.0; yield from self.tap("V"); yield .2
        if not self.p("Vole"):                                                 # a picture being written can swallow a key
            yield from self.tap("V"); yield .2
        z = self.me.get_actor_location().z; self.key("SpaceBar", True); yield .8; self.key("SpaceBar", False); up = self.me.get_actor_location().z - z; ok("V vole, Espace monte", self.p("Vole") and up > 80, "%.0f cm" % up)
        yield from self.tap("L"); yield .4; ok("L éclaire", self.p("Eclaire")); self.photo("v_eclaire"); yield 1.0; self.key("C", True); yield from self.until(lambda: self.me.get_actor_location().z < z + 60, 4); self.key("C", False); yield .1; yield from self.tap("V"); yield .2      # down first: from above the ceiling he would land on it
        if self.p("Vole"):
            yield from self.tap("V")
        yield 1.2; ok("V marche", not self.p("Vole") and self.me.get_actor_location().z < z + 40, "%.0f cm" % (self.me.get_actor_location().z - z)); ok("rien n'est sauvegardé, personne ne chasse", self.c("Essai") and self.c("Traque"))

    # ---- frame time of each place, turning on the spot: the worst direction is what counts
    def measure(self):
        import enigmes
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=5, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        self.hall.set_editor_property("Connait", ["porte_ouverte"]); self.table = []; spots = [("couloir", (0, 2)), ("couloir", (0, 8.6)), ("salon", (-1.6, 4.5)), ("axxam", (0, 13.4))]
        for l in enigmes.ETAPES:
            if l not in ("couloir", "axxam", "salon", "objets"):
                E = [e for e in enigmes.etapes(l) if not e["auto"]]; spots += [(l, e["ou"]) for e in (E[:1] + E[-1:] if len(E) > 1 else E)]
        spots += [("foret", (-3.5, -16, 1.0)), ("foret", (0, -5, 1.4)), ("foret", (-.4, 9.8, 1.0)), ("ecole", (4.9, -9, .8)), ("ecole", (2.05, 1.6, 1.4))]
        only = self.tale[7:]; spots = [q for q in spots if only in ("", q[0])]; frame = unreal.SystemLibrary.get_frame_count                # "mesure foret": this place only, and what each pass of the picture costs (Saved/Profiling/CSV, rows counted from "debut")
        if only:
            self.console("r.GPUCsvStatsEnabled 1"); self.console("csvprofile start"); yield .3; first = frame()
        for l, at in spots:
            if len(at) == 2:
                yield from self.land(*at)
            else:
                x, y, z = enigmes.monde(l, at); t = unreal.Vector(100 * x, -100 * y, 100 * z); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(t + unreal.Vector(0, 0, 60), False, True); yield 3.0
                s = self.spot(t, 190); self.me.set_actor_location(unreal.Vector(s[0], s[1], s[2] + 88) if s else t + unreal.Vector(0, 0, 60), False, True)
            yield 1.0; q = self.me.get_actor_location(); seen, rows = [], []
            for yaw in range(0, 360, 60):
                self.put("Yaw", float(yaw)); yield .5; n, f = len(self.ms), frame(); yield 1.0; m = sorted(self.ms[n:]) or [0]; seen.append((round(m[len(m) // 2], 1), yaw)); rows.append((f, frame()))
            worst = max(seen); self.put("Yaw", float(worst[1])); yield .4; self.photo("v_%s_%d" % (l, len(self.table))); yield .3
            self.table.append(dict(lieu=l, z=round(q.z), ou=[round(q.x / 100, 1), round(-q.y / 100, 1)], ms=[a for a, _ in seen], pire=worst, **(dict(debut=first, images=rows) if only else {}))); self.ok("%s (%.1f, %.1f)" % (l, q.x / 100, -q.y / 100), True, "médiane %.0f ms, pire %.0f ms vers %d°" % (sorted(a for a, _ in seen)[3], *worst))
        if only:
            for t in self.table:                                                     # the worst heading again, one setting changed at a time: what it costs
                self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(unreal.Vector(100 * t["ou"][0], -100 * t["ou"][1], t["z"]), False, True); self.put("Yaw", float(t["pire"][1])); yield 2.0; t["reglages"] = {}
                for name, value in [("rien", 0)] + COUTS:
                    old = unreal.SystemLibrary.get_console_variable_float_value(name) if value != 0 or name != "rien" else 0; self.console("%s %s" % (name, value)) if name != "rien" else None; yield 1.0; n = len(self.ms); yield 1.0; m = sorted(self.ms[n:]) or [0]
                    t["reglages"]["%s %s (%g)" % (name, value, old)] = round(m[len(m) // 2], 1); self.console("%s %g" % (name, old)) if name != "rien" else None; yield .3
            self.console("csvprofile stop"); yield 2.0
        json.dump(self.table, open(os.path.join(OUT, "fluidite%s.json" % ("_" + only if only else "")), "w", encoding="utf8"), ensure_ascii=False, indent=1)

    # ---- the four picture modes: the keys, then the time and the look of each in three places
    def pictures(self):
        ok, h = self.ok, lambda n: self.hud.get_editor_property(n); yield 1.0; names = [str(x) for x in h("Modes")]; yield from self.tap("G"); yield .3; ok("G montre le réglage sans le changer", h("Mode") == reglages.HAUT and h("Montre") > 0, h("Mode")); self.photo("i_titre"); yield .5
        yield from self.tap("G"); yield .3; ok("G encore passe au suivant", h("Mode") == reglages.HAUT + 1, names[h("Mode")]); yield from self.tap("H"); yield .2; ok("H affiche le compteur", h("Compteur")); yield from self.tap("H")
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=5, AngleBut=104.0).items():
            self.hall.set_editor_property(k, v)
        self.hall.set_editor_property("Connait", ["porte_ouverte", "feu_ranime", "cuisine_ouverte", "courant"]); self.table = []
        for place, x, y, yaw in (("couloir", 0, 1.0, -90), ("axxam", 0, 13.4, -60)):
            yield from self.land(x, y); self.put("Yaw", float(yaw)); self.hud.call_method("Regler", (0,)); yield 4.0      # what has just been loaded slows the first mode down
            for m, name in enumerate(names):
                self.hud.call_method("Regler", (m,)); yield 2.5; n = len(self.ms); yield 2.0; a = sorted(self.ms[n:]) or [0]; self.table.append(dict(lieu=place, mode=name, ms=round(a[len(a) // 2], 1))); self.photo("i_%s_%d" % (place, m)); yield .6
        yield from self.tap("B"); yield .5; ok("B lance la mesure", h("Banc") == 0 and h("Mode") == 0, h("Banc")); yield from self.until(lambda: h("Banc") < 0, 30); ok("la mesure choisit un mode", h("Banc") < 0 and h("Mode") == h("Mieux") and len(h("Mesures")) > 0, "%s gardé, images par seconde : %s" % (names[h("Mode")], ", ".join(str(x) for x in h("Mesures")))); self.photo("i_mesure"); yield .5
        self.hud.call_method("Regler", (reglages.HAUT,)); self.console("r.ScreenPercentage 0"); t = {p: [r["ms"] for r in self.table if r["lieu"] == p] for p in ("couloir", "axxam")}
        for p, v in t.items():
            ok("%s : chaque mode coûte plus que le précédent" % p, v == sorted(v), "  ".join("%s %.0f ms" % (a, b) for a, b in zip(names, v)))
        json.dump(self.table, open(os.path.join(OUT, "modes.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

    # ---- the hunt: she comes, he hides and holds his breath, she goes; then he is seen and caught
    def hunt(self):
        ok, hall = self.ok, self.hall; yield .5
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            hall.set_editor_property(k, v)
        self.go(0, -300, 90); hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime", "courant", "objet:La hachette"]); yield 1.0          # his back to the far end: she never comes where he looks
        she = (self.find("BP_Teryel_C") or [None])[0]; h = next((b for b in self.find("BP_Hantise_C") if b.get_editor_property("Nom") == "hantise_couloir"), None); den = (self.find("BP_Cachette_C") or [None])[0]
        ok("Teryel, la traque et le placard sont là", she and h and den, "%s %s %s" % (she, h, den))
        if not (she and h and den):
            return
        m = lambda: h.get_editor_property("Moment"); s = lambda n: she.get_editor_property(n); far = lambda: (she.get_actor_location() - self.me.get_actor_location()).length()
        self.spy = lambda: (m(), s("EnCours"), s("Bloquee"), s("Attrape"), round(h.get_editor_property("Eveil"), 1), self.c("Saisi"), self.c("Occupe"), self.p("Allumee"), self.p("Cache"))
        t = GS.get_time_seconds(self.world()); nav, V = unreal.NavigationSystemV1, unreal.Vector; self.console("t.MaxFPS 0")
        def way(a, b):
            w = nav.find_path_to_location_synchronously(self.world(), V(*a, 10), V(*b, 10), None, None); return bool(w and w.is_valid() and not w.is_partial() and len(w.path_points) > 1)
        yield from self.until(lambda: way((0, -1050), (0, -300)), 25); a = way((0, -1050), (0, -300)); ok("la carte des déplacements va du fond du couloir à l'entrée", a, "%.1f s" % (GS.get_time_seconds(self.world()) - t))
        for y in range(-60, -1700, -40):                                 # what she can walk on, seen from above: a column every 10 cm from wall to wall
            self.log.append("carte y %5d %s" % (y, "".join("#" if (lambda q: q and (q.x or q.y))(nav.project_point_to_navigation(self.world(), V(x, y, 10), None, None, V(4, 4, 60))) else "." for x in range(-95, 100, 10))))
        self.put("Allumee", False); yield from self.until(lambda: m() in (1, 3), 8); ok("elle arrive sans se jeter sur lui", m() in (1, 3) and s("Visible"), m()); q = she.get_actor_location(); yield .6; self.put("Yaw", -90.0); yield 1.0; self.photo("t_arrive"); yield from self.until(lambda: (she.get_actor_location() - q).length() > 80, 9)
        ok("elle avance", (she.get_actor_location() - q).length() > 80, "%.0f cm, %s" % ((she.get_actor_location() - q).length(), s("EnCours"))); self.photo("t_rode"); yield .4
        h.set_editor_property("Eveil", -1.0); h.set_editor_property("Moment", 1)
        she.call_method("Montrer", (unreal.Vector(0, -1000, 0), unreal.Vector(0, 0, 0), "attente")); t = den.get_actor_location(); self.look(-30, t.y, (t.x, t.y, t.z)); yield .4; yield from self.until(lambda: self.p("Cible") == den, 2.0); ok("vise : placard", self.p("Cible") == den, self.p("Invite")); yield from self.tap("E"); yield .4; ok("caché", self.p("Cache")); self.photo("t_placard"); yield .4
        yield from self.until(lambda: self.p("Souffle") > 9, 4); self.key("SpaceBar", True); yield 2.0; ok("retient son souffle", self.p("Retient") and self.p("Souffle") < 9, round(self.p("Souffle"), 1)); self.key("SpaceBar", False)
        yield from self.tap("E"); yield .4; ok("sort du placard", not self.p("Cache") and self.me.get_actor_location().x < 20, self.me.get_actor_location())
        self.go(0, -200, -90); h.set_editor_property("Eveil", -.6); she.call_method("Montrer", (unreal.Vector(0, -1000, 0), unreal.Vector(0, 0, 0), "attente")); h.set_editor_property("Moment", 1); yield .1; self.put("Allumee", True); seen = []
        yield from self.until(lambda: seen.append(m()) or m() == 4, 12); ok("elle le remarque d'abord, puis elle charge", 2 in seen and m() == 4, "moments %s à %.0f cm" % (sorted(set(seen)), far())); yield .5; self.photo("t_course")
        def snap(name):                                                       # who is where at that moment
            cam = GS.get_player_camera_manager(self.world(), 0); c, r, e, hd = cam.get_camera_location(), cam.get_camera_rotation(), she.get_actor_location(), she.mesh.get_socket_location("head")
            self.log.append("%s t %.2f | joueur %.0f %.0f %.0f cam %.0f %.0f %.0f lacet %.0f tangage %.0f | elle %.0f %.0f %.0f lacet %.0f tete %.0f %.0f %.0f cachee %s | %s saisi %s empoigne %.2f noir %.2f" % (
                name, GS.get_time_seconds(self.world()), *(getattr(self.me.get_actor_location(), k) for k in "xyz"), c.x, c.y, c.z, r.yaw, r.pitch, e.x, e.y, e.z, she.get_actor_rotation().yaw, hd.x, hd.y, hd.z, she.get_editor_property("hidden"), s("EnCours"), self.c("Saisi"), self.p("Empoigne"), self.c("Noir")))
        slow = lambda k: GS.set_global_time_dilation(self.world(), k); z = self.hall_eye(); yield from self.until(lambda: self.c("Saisi"), 12); snap("prise"); slow(.12);          # a picture stops the game for a second: slowly, or the scene is over before it is seen
        ok("elle l'empoigne", self.c("Saisi") and s("EnCours") == "saisie", s("EnCours")); 
        t0 = GS.get_time_seconds(self.world()); up, near = 0, 9999
        for i, t1 in enumerate((.25, .6, 1.1)):
            yield from self.until(lambda: GS.get_time_seconds(self.world()) - t0 > t1, 20); up = max(up, self.hall_eye() - z); near = min(near, (she.mesh.get_socket_location("head") - GS.get_player_camera_manager(self.world(), 0).get_camera_location()).length()); snap("photo %d" % i); self.photo("t_saisie_%d" % i); yield .5; snap("apres %d" % i)
        ok("soulevé, face à elle", up > 10 and near < 110, "%.0f cm plus haut, à %.0f cm de ses yeux" % (up, near)); slow(1.0)
        yield from self.until(lambda: "senti" in self.c("Message"), 12); ok("puis le noir", "senti" in self.c("Message"), self.c("Message")); yield from self.until(lambda: not self.c("Occupe"), 8); yield .5; ok("on repart, elle n'est plus là", not s("Visible") and m() == 0, m())
        q = self.me.get_actor_location(); self.key("Z", True); yield 1.0; self.key("Z", False); ok("on remarche", (self.me.get_actor_location() - q).length() > 50 and abs(self.me.get_actor_location().z - 87) < 8, self.me.get_actor_location())

    def hall_eye(self):
        return GS.get_player_camera_manager(self.world(), 0).get_camera_location().z

    # ---- where she can walk: what keeps the map from being finished, and the map itself
    def views(self):
        """tale=dict(vues=[(name, x, y, yaw, pitch)], connait=[...], z={name: floor}, sans={name: [lights to put out]}, lampes=True to compare with every lamp of the house lit): a picture from each point (metres, Blender axes; degrees, Unreal), torch on, nobody around."""
        hall, V = self.hall, unreal.Vector; yield .5
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            hall.set_editor_property(k, v)
        hall.set_editor_property("Connait", self.tale.get("connait", ["porte_ouverte", "apparition", "feu_ranime"])); self.put("Allumee", True)
        for n, x, y, yaw, pitch in self.tale["vues"]:
            z = self.tale.get("z", {}).get(n, 0); self.me.character_movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING); self.me.set_actor_location(V(100 * x, -100 * y, 100 * z + 87), False, True)
            self.put("Yaw", yaw); self.put("Pitch", pitch); yield 3.0
            off = [a for a in unreal.GameplayStatics.get_all_actors_of_class(self.world(), unreal.Light) if a.get_actor_label() in self.tale.get("sans", {}).get(n, [])]      # the same view without these lights: what they cost, what they bring
            [a.set_actor_hidden_in_game(True) for a in off]; yield 1.5 if off else 0; t = len(self.ms); yield 1.5; ms = sorted(self.ms[t:]) or [0]
            self.photo("v_" + n); self.ok("vue " + n, True, "%.1f ms, vise %s, %d lumières éteintes" % (ms[len(ms) // 2], self.p("Invite") or "rien", len(off))); yield .8; [a.set_actor_hidden_in_game(False) for a in off]
            if self.tale.get("lampes"):                                            # again with every lamp of the house, the ones BP_Couloir.Lampes had put out included: the two pictures must be the same
                hid = [a for a in unreal.GameplayStatics.get_all_actors_with_tag(self.world(), "compte") if a.get_editor_property("hidden")]; hall.set_editor_property("VueLampes", 1e9); [a.set_actor_hidden_in_game(False) for a in hid]; yield 1.5
                t = len(self.ms); yield 1.5; ms = sorted(self.ms[t:]) or [0]; self.photo("w_" + n); self.ok("toutes les lampes " + n, True, "%.1f ms, %d rallumées : %s" % (ms[len(ms) // 2], len(hid), " ".join(a.get_actor_label() for a in hid))); yield .8; hall.set_editor_property("VueLampes", 0.0)

    def paths(self):
        ok, hall, w = self.ok, self.hall, self.world(); nav, V = unreal.NavigationSystemV1, unreal.Vector; yield .5
        for k, v in dict(Titre=False, Message="", Aide="", Noir=0.0, NoirBut=0.0, Etat=6, AngleBut=104.0).items():
            hall.set_editor_property(k, v)
        self.go(0, -300, 90); hall.set_editor_property("Connait", ["porte_ouverte", "apparition", "feu_ranime"]); yield 6.0
        def way(a, b):
            q = nav.find_path_to_location_synchronously(w, V(*a, 10), V(*b, 10), None, None); return bool(q and q.is_valid() and not q.is_partial() and len(q.path_points) > 1)
        def tiles():                                                     # how many points of each 10 m tile of the house have ground she can walk on
            out = {}
            for x in range(-650, 1800, 50):
                for y in range(-1950, 50, 50):
                    q = nav.project_point_to_navigation(w, V(x, y, 20), None, None, V(10, 10, 150))
                    if q and (q.x or q.y):
                        k = (x // 1000, y // 1000); out[k] = out.get(k, 0) + 1
            return out
        say = lambda n: self.log.append("%s : %s, fond du couloir %s, calcul en cours %s" % (n, tiles(), way((0, -1050), (0, -300)), nav.is_navigation_being_built(w)))
        for a in GS.get_all_actors_of_class(w, unreal.RecastNavMesh):
            self.log.append("carte %s fixe %s %s" % (a.get_name(), a.get_editor_property("fixed_tile_pool_size"), a.get_editor_property("tile_pool_size")))
        for a in GS.get_all_actors_of_class(w, unreal.NavMeshBoundsVolume):
            o, e = a.get_actor_bounds(False); self.log.append("zone %s centre %s demi %s" % (a.get_name(), [round(v) for v in o.to_tuple()], [round(v) for v in e.to_tuple()]))
        kinds, T = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY4], unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        for n, x, y in (("fond", 0, -1030), ("fond", 20, -1070), ("seuil ancien", 0, -1130), ("maison", 0, -1250), ("maison", -50, -1320), ("maison", 100, -1400), ("porte salon", -105, -447), ("porte chambre", -105, -945), ("porte cuisine", 110, -150), ("cuisine", 300, -150), ("cour", 450, -600)):
            h = unreal.SystemLibrary.line_trace_single(w, V(x, y, 150), V(x, y, -120), T, True, [self.me], unreal.DrawDebugTrace.NONE, True); d = h.to_tuple() if h else None
            q = unreal.SystemLibrary.capsule_overlap_components(w, V(x, y, 105), 28, 80, kinds, None, [self.me]) or []
            self.log.append("point %s %d %d : sol %s ; touche %s" % (n, x, y, "%s z %.0f pente %.2f" % (d[9].get_actor_label() if d[9] else None, d[5].z, d[7].z) if d else "aucun", sorted({c.get_owner().get_actor_label() for c in q})[:8]))
        say("au départ"); self.console("RebuildNavigation"); yield 1.0; yield from self.until(lambda: not nav.is_navigation_being_built(w), 20); yield .5; say("après recalcul")
        for n, b in dict(maison=(0, -1250), salon=(-250, -450), chambre=(-250, -945), cuisine=(300, -150), cour=(450, -600)).items():
            ok("chemin de l'entrée vers " + n, way((0, -300), b))
        for y in range(-60, -1700, -40):
            self.log.append("carte y %5d %s" % (y, "".join("#" if (lambda q: q and (q.x or q.y))(nav.project_point_to_navigation(w, V(x, y, 10), None, None, V(4, 4, 60))) else "." for x in range(-195, 200, 10))))

    # ---- one step per frame
    def tick(self, dt):
        try:
            if not self.world() or not GS.get_player_pawn(self.world(), 0):
                if self.last or time.time() - self.t0 > 40:
                    self.ok("la partie va au bout", False, "arrêtée après : " + (self.checks[-1]["essai"] if self.checks else "rien")); self.end()
                return
            if not hasattr(self, "me"):
                self.me, self.hall = GS.get_player_pawn(self.world(), 0), self.find("BP_Couloir_C")[0]; self.hall.set_editor_property("Essai", True); self.hud = GS.get_player_controller(self.world(), 0).get_hud(); self.hud.set_editor_property("Epreuve", True); self.hud.call_method("Regler", (reglages.HAUT,))     # always checked with the picture meant for the game
                self.steps = self.pictures() if self.tale == "image" else self.views() if isinstance(self.tale, dict) else self.puzzles(self.tale) if isinstance(self.tale, list) else self.hunt() if self.tale == "traque" else self.paths() if self.tale == "chemins" else self.measure() if str(self.tale).startswith("mesure") else self.visit() if self.tale == "visite" else self.walk(self.tale[7:]) if str(self.tale).startswith("marche ") else self.fire() if self.tale == "feu" else self.story() if self.tale else self.play()
            now, game = time.time(), GS.get_time_seconds(self.world())       # waits follow the game's clock, speed is read on the wall clock: Slate cuts its own at 125 ms
            if self.last:
                self.ms.append((now - self.last) * 1000)
                if self.ms[-1] > 700:
                    self.log.append("saccade %.0f ms à %.1f s, après « %s »" % (self.ms[-1], now - self.t0, self.checks[-1]["essai"] if self.checks else ""))
            self.last = now
            if hasattr(self, "spy"):
                now_ = self.spy()
                if now_ != getattr(self, "spied", None):
                    self.spied = now_; self.log.append("%.1f %s" % (game, " ".join(str(x) for x in now_)))
            if game >= self.next:
                self.next = game + next(self.steps)
        except StopIteration:
            if getattr(self, "closing", False):
                self.end()
            else:                                                             # a picture still being taken when the game closes brings the editor down
                self.closing = True; self.steps = iter(()); self.next = game + 1.5
        except BaseException:
            self.ok("script", False, traceback.format_exc()[-600:]); self.end()

    def end(self):
        unreal.unregister_slate_post_tick_callback(self.handle); background(True); sound(True)
        for k in list(self.held):
            self.key(k, False)
        ms = sorted(self.ms[60:]) or [0]
        json.dump(dict(duree=round(time.time() - self.t0), images=len(self.ms), reussis=sum(x["ok"] for x in self.checks), total=len(self.checks), ms_median=round(ms[len(ms) // 2], 1), ms_99=round(ms[int(len(ms) * .99)], 1), essais=self.checks, journal=self.log), open(os.path.join(OUT, "essai.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
        self.me = self.hall = self.hud = self.steps = self.spy = None; LES.editor_request_end_play()


def start(level="/Game/Couloir/Couloir", tale=False):
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(os.path.join(OUT, "essai.json")):
        os.remove(os.path.join(OUT, "essai.json"))
    background(False); sound(False); LES.load_level(level); r = Run(); r.tale = tale; r.handle = unreal.register_slate_post_tick_callback(r.tick); LES.editor_request_begin_play()
    return r
