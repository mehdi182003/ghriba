"""Picture settings: four modes the player switches with G, a frame counter with H, and B that tries the modes on this computer and keeps the best one that stays fluid. Kept in their own save slot, so a new game does not lose them.
   Everything is drawn and applied by BP_Ecran (see build_joueur.screen). "Haut" (2) gives exactly the values of DefaultEngine.ini: what the checks and the pictures are made with."""
import unreal

MODES = ("Bas", "Moyen", "Haut", "Max")
FLUID, SETTLE, COUNT = 30, 2.0, 2.5                                         # images per second to hold; seconds left to a mode to settle, then to be counted
FIRST = 1                                                                    # the mode of a first launch: the best one the target laptop holds at 30 images per second (32 measured in 1080p over eight places, the kitchen at 26)
SAYS = ("le plus fluide : ombres et reflets simplifiés", "bon compromis entre fluidité et beauté", "tous les effets : pour une bonne carte graphique", "image la plus nette : pour une carte graphique puissante")
# Max keeps the groups at 3: the "cinematic" 4 took the target laptop to 2 images per second for a picture one can hardly tell apart
# console command: one value per mode. Lumen and the fog stay on everywhere, the house is black without them.
# The groups come first: what follows corrects them, and what DefaultEngine.ini pins (fog grid, texture memory) has to be set by hand
ORDERS = [("sg.ViewDistanceQuality", (2, 2, 3, 4)), ("sg.AntiAliasingQuality", (1, 2, 3, 4)), ("sg.ShadowQuality", (1, 2, 3, 3)), ("sg.GlobalIlluminationQuality", (1, 2, 3, 3)), ("sg.ReflectionQuality", (1, 2, 3, 3)),
          ("sg.PostProcessQuality", (1, 2, 3, 3)), ("sg.TextureQuality", (1, 2, 3, 4)), ("sg.EffectsQuality", (1, 2, 3, 3)), ("sg.FoliageQuality", (1, 2, 3, 4)), ("sg.ShadingQuality", (1, 2, 3, 4)),
          ("r.ScreenPercentage", (45, 55, 60, 85)), ("r.VolumetricFog", (1, 1, 1, 1)), ("r.VolumetricFog.GridPixelSize", (16, 12, 8, 6)), ("r.VolumetricFog.GridSizeZ", (64, 96, 128, 128)), ("r.Streaming.PoolSize", (700, 1100, 1400, 2200)),
          ("r.Shadow.Virtual.SMRT.RayCountLocal", (2, 2, 8, 8)), ("r.Shadow.Virtual.SMRT.SamplesPerRayLocal", (2, 2, 4, 4)), ("r.Shadow.Virtual.ResolutionLodBiasLocal", (1, 1, 0, 0)),
          # the two light modes let Unreal draw fewer points where the card struggles, to hold a time per image (ms). Not in the editor, which keeps the percentage above
          ("r.DynamicRes.MinScreenPercentage", (38, 42, 50, 50)), ("r.DynamicRes.MaxScreenPercentage", (55, 60, 100, 100)), ("r.DynamicRes.FrameTimeBudget", (24, 32, 33, 33)), ("r.DynamicRes.OperationMode", (2, 2, 0, 0))]          # not r.HairStrands.Strands: starting at 0, the strands are never made, even once it is back to 1


def saved(J):
    return J.blueprint("BP_Reglages", unreal.SaveGame, [("Mode", "int", FIRST), ("Compteur", "bool", False)])


VARS = [("Ordres", ["string"], ["%s " % o for o, _ in ORDERS]), ("Valeurs", ["string"], [str(v) for _, vs in ORDERS for v in vs]), ("Modes", ["string"], list(MODES)), ("Dit", ["string"], list(SAYS)),
        ("Mode", "int", FIRST), ("Rang", "int", 0), ("Compteur", "bool", False), ("Epreuve", "bool", False), ("Montre", "float", 0.0), ("Millis", "float", 33.0),
        ("Banc", "int", -1), ("Duree", "float", 0.0), ("Images", "float", 0.0), ("Mieux", "int", 0), ("Mesures", ["string"], [])]


def functions(J, bp):
    """Regler applies a mode, Garder writes it down, Lire reads it back, Touches listens to G and H, Panneau draws."""
    cls = J.DIR + "/BP_Reglages.BP_Reglages_C"
    J.func(bp, "Regler", [("Numero", "int")], """
      (@Mode Numero)
      (@Rang 0)
      (for ordre $Ordres
        (Development|ExecuteConsoleCommand :Command (Utilities|String|Append ordre (Utilities|Array|Get(acopy) $Valeurs (+ (* $Rang %d) Numero))))
        (@Rang (+ $Rang 1)))""" % len(MODES))
    J.func(bp, "Garder", [], """
      (if (not $Epreuve)
        (Utilities|Casting|CastToBP_Reglages :Object (SaveGame|CreateSaveGameObject :SaveGameClass "%s")
          (:then
            (Class|BP_Reglages|SetMode :self _asbp_reglages :Mode $Mode)
            (Class|BP_Reglages|SetCompteur :self _asbp_reglages :Compteur $Compteur)
            (SaveGame|SaveGametoSlot :SaveGameObject _asbp_reglages :SlotName "reglages" :UserIndex 0))))""" % cls)
    J.func(bp, "Lire", [], """
      (Utilities|Casting|CastToBP_Reglages :Object (SaveGame|LoadGamefromSlot :SlotName "reglages" :UserIndex 0)
        (:then
          (@Mode (Class|BP_Reglages|GetMode :self _asbp_reglages))
          (@Compteur (Class|BP_Reglages|GetCompteur :self _asbp_reglages))))""")                         # nothing can follow a cast: BeginPlay applies the mode
    # B: from the lightest mode up, until one falls under FLUID images per second where the player stands
    J.func(bp, "Mesurer", [("Numero", "int")], """
      (if (== Numero 0) (@Mieux 0) (Utilities|Array|Clear $Mesures))
      (@Banc Numero)
      (@Duree 0.0)
      (@Images 0.0)
      (CallFunction|Regler :Numero Numero)""")
    J.func(bp, "Essayer", [("Dt", "float")], """
      (@Montre 5.0)
      (@Duree (+ $Duree Dt))
      (if (> $Duree %(settle)s) (@Images (+ $Images 1.0)))
      (if (> $Duree %(end)s)
        (bind tient (> $Images %(need)s))
        (Utilities|Array|Add $Mesures (Utilities|String|ToString(Integer) (Math|Float|Round (/ $Images %(count)s))))
        (if tient (@Mieux $Banc))
        (if (and tient (< $Banc %(last)d))
          (CallFunction|Mesurer :Numero (+ $Banc 1))
        (else
          (@Banc -1)
          (CallFunction|Regler :Numero $Mieux)
          (CallFunction|Garder))))""" % dict(settle=SETTLE, end=SETTLE + COUNT, count=COUNT, need=FLUID * COUNT, last=len(MODES) - 1))
    # first press: shows the mode; the next ones change it
    J.func(bp, "Touches", [("Dt", "float")], """
      (@Millis (+ (* $Millis 0.95) (* Dt 50.0)))
      (@Montre (- $Montre Dt))
      (bind pc (Game|GetPlayerController 0))
      (if (>= $Banc 0) (CallFunction|Essayer :Dt Dt)
      (elif %(b)s (CallFunction|Mesurer :Numero 0)
      (elif %(g)s
        (if (> $Montre 0.0)
          (CallFunction|Regler :Numero (Math|Integer|%%(Integer) (+ $Mode 1) %(n)d))
          (CallFunction|Garder))
        (@Montre 5.0)
      (elif %(h)s
        (@Compteur (not $Compteur))
        (CallFunction|Garder)))))""" % dict(b=J.pressed("B"), g=J.pressed("G"), h=J.pressed("H"), n=len(MODES)))
    say = lambda t, x, y, size, a="1.0": "(CallFunction|Ecrire :Phrase %s :X (* X %s) :Y (* Y %s) :Taille (* Y %s) :Force %s)" % (t, x, y, size, a)
    names = "\n".join("        %s" % say('"%s"' % m, round(.38 + .08 * i, 3), .125, .0016, "(select (== $Mode %d) 1.0 0.35)" % i) for i, m in enumerate(MODES))
    rate = '(Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (/ 1000.0 (Math|Float|Max(Float) $Millis 1.0)))) " images par seconde")'
    J.func(bp, "Panneau", [("X", "float"), ("Y", "float")], """
      (if (> $Montre 0.0)
        (HUD|DrawRect :RectColor (Utilities|Struct|MakeLinearColor :R 0.0 :G 0.0 :B 0.0 :A 0.72) :ScreenX (* X 0.32) :ScreenY (* Y 0.045) :ScreenW (* X 0.36) :ScreenH (* Y 0.225))
        %s
%s
        %s
        %s
        %s
      (elif $Compteur %s))""" % (say('"Qualité de l\'image"', .5, .075, .0012, "0.7"), names, say('(select (>= $Banc 0) "Je mesure ton ordinateur : quelques secondes..." (Utilities|Array|Get(acopy) $Dit $Mode))', .5, .172, .00105, "0.85"), say(rate, .5, .208, .00105, "0.85"),
                                  say('"G : changer     B : choisir pour mon ordinateur     H : compteur"', .5, .245, .0009, "0.55"), say(rate, .925, .03, .00095, "0.75")))
