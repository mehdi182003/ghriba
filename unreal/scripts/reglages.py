"""Picture settings: five modes the player switches with G, a frame counter with H, and B that tries the modes on this computer and keeps the best one that stays fluid; a first launch does it by itself. Kept in their own save slot, so a new game does not lose them.
   Everything is drawn and applied by BP_Ecran (see build_joueur.screen). "Haut" (3) gives exactly the values of DefaultEngine.ini: what the checks and the pictures are made with."""
import unreal

MODES = ("Mini", "Bas", "Moyen", "Haut", "Max")
HAUT = MODES.index("Haut")
FLUID, SETTLE, COUNT = 30, 2.0, 2.5                                         # images per second to hold; seconds left to a mode to settle, then to be counted
FIRST, WAIT = 2, 8.0                                                         # the mode of a first launch, and the seconds before it tries the others: the shaders of the corridor have to be there
SAYS = ("pour un ordinateur ancien : sans lumière rebondie", "le plus fluide avec toute la lumière", "bon compromis entre fluidité et beauté", "tous les effets : pour une bonne carte graphique", "image la plus nette : pour une carte graphique puissante")
# Max keeps the groups at 3: the "cinematic" 4 took the target laptop to 2 images per second for a picture one can hardly tell apart
# console command: one value per mode. Mini goes without Lumen: a flat light from the sky takes its place, and the house stays readable. The fog stays on everywhere.
# The groups come first: what follows corrects them. A command typed once is never touched again by a group: give it a value for every mode
ORDERS = [("sg.ViewDistanceQuality", (2, 2, 2, 3, 4)), ("sg.AntiAliasingQuality", (1, 1, 2, 3, 4)), ("sg.ShadowQuality", (1, 1, 2, 3, 3)), ("sg.GlobalIlluminationQuality", (0, 1, 2, 3, 3)), ("sg.ReflectionQuality", (0, 1, 2, 3, 3)),
          ("sg.PostProcessQuality", (0, 1, 2, 3, 3)), ("sg.TextureQuality", (1, 1, 2, 3, 4)), ("sg.EffectsQuality", (0, 1, 2, 3, 3)), ("sg.FoliageQuality", (1, 1, 2, 3, 4)), ("sg.ShadingQuality", (1, 1, 2, 3, 4)),
          ("r.ScreenPercentage", (62, 45, 55, 60, 85)), ("r.SecondaryScreenPercentage.GameViewport", (67, 100, 100, 100, 100)), ("r.AntiAliasingMethod", (2, 4, 4, 4, 4)), ("r.MotionBlurQuality", (0, 0, 3, 4, 4)),      # Mini: drawn for 720 lines, without TSR
          ("r.VolumetricFog", (1, 1, 1, 1, 1)), ("r.VolumetricFog.GridPixelSize", (16, 16, 12, 8, 6)), ("r.VolumetricFog.GridSizeZ", (64, 64, 96, 128, 128)),
          ("r.Shadow.Virtual.SMRT.RayCountLocal", (2, 2, 2, 8, 8)), ("r.Shadow.Virtual.SMRT.SamplesPerRayLocal", (2, 2, 2, 4, 4)), ("r.Shadow.Virtual.ResolutionLodBiasLocal", (1, 1, 1, 0, 0)),
          # all the lamps of a room in one pass: 5 ms less in the corridor, the same picture. Bounce light read from probes in the air rather than on the screen: 3 to 6 ms less
          ("r.UseClusteredDeferredShading_ToBeRemoved", (1, 1, 1, 1, 1)), ("r.Lumen.FinalGatherMethod", (0, 0, 0, 1, 1)),
          # video memory (MB, or the size of what is kept there): what Unreal sets aside for itself weighed far more than the textures of the game. 800 MB less in Moyen, without a visible change
          ("r.Streaming.PoolSize", (500, 700, 1100, 1400, 2200)), ("r.Nanite.Streaming.StreamingPoolSize", (128, 128, 160, 256, 512)), ("r.Shadow.Virtual.MaxPhysicalPages", (512, 512, 1024, 2048, 4096)), ("r.LumenScene.SurfaceCache.AtlasSize", (2048, 2048, 2048, 3584, 4096)),
          ("r.LumenScene.GlobalSDF.Resolution", (128, 128, 160, 224, 252)), ("r.DistanceFields.BrickAtlasMaxSizeZ", (8, 8, 16, 32, 32)), ("r.VT.PoolSizeScale", (.5, .5, .75, 1, 1)),
          # the light modes let Unreal draw fewer points where the card struggles, to hold a time per image (ms). Not in the editor, which keeps the percentage above
          ("r.DynamicRes.MinScreenPercentage", (42, 38, 42, 50, 50)), ("r.DynamicRes.MaxScreenPercentage", (70, 55, 60, 100, 100)), ("r.DynamicRes.FrameTimeBudget", (20, 24, 32, 33, 33)), ("r.DynamicRes.OperationMode", (2, 2, 2, 0, 0))]          # not r.HairStrands.Strands: starting at 0, the strands are never made, even once it is back to 1


def saved(J):
    """Edition: 0 in the files written when there were four modes, without Mini. Mode stays at 1 here: a file does not hold what equals the default, and theirs was 1."""
    return J.blueprint("BP_Reglages", unreal.SaveGame, [("Mode", "int", 1), ("Compteur", "bool", False), ("Edition", "int", 0)])


VARS = [("Ordres", ["string"], ["%s " % o for o, _ in ORDERS]), ("Valeurs", ["string"], [str(v) for _, vs in ORDERS for v in vs]), ("Modes", ["string"], list(MODES)), ("Dit", ["string"], list(SAYS)),
        ("Mode", "int", FIRST), ("Rang", "int", 0), ("Compteur", "bool", False), ("Epreuve", "bool", False), ("Neuf", "bool", True), ("Attente", "float", 0.0), ("Montre", "float", 0.0), ("Millis", "float", 33.0),
        ("Banc", "int", -1), ("Duree", "float", 0.0), ("Images", "float", 0.0), ("Vives", "float", 0.0), ("Mieux", "int", 0), ("Mesures", ["string"], [])]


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
            (Class|BP_Reglages|SetEdition :self _asbp_reglages :Edition 1)
            (Class|BP_Reglages|SetCompteur :self _asbp_reglages :Compteur $Compteur)
            (SaveGame|SaveGametoSlot :SaveGameObject _asbp_reglages :SlotName "reglages" :UserIndex 0))))""" % cls)
    J.func(bp, "Lire", [], """
      (Utilities|Casting|CastToBP_Reglages :Object (SaveGame|LoadGamefromSlot :SlotName "reglages" :UserIndex 0)
        (:then
          (@Neuf false)
          (@Mode (+ (Class|BP_Reglages|GetMode :self _asbp_reglages) (select (== (Class|BP_Reglages|GetEdition :self _asbp_reglages) 0) 1 0)))
          (@Compteur (Class|BP_Reglages|GetCompteur :self _asbp_reglages))))""")                         # nothing can follow a cast: BeginPlay applies the mode
    # B: from the lightest mode up, until one falls under FLUID images per second where the player stands. Two images out of three must come in time, rather than an average: on a first launch, a shader being made stops the game now and then
    J.func(bp, "Mesurer", [("Numero", "int")], """
      (if (== Numero 0) (@Mieux 0) (Utilities|Array|Clear $Mesures))
      (@Banc Numero)
      (@Duree 0.0)
      (@Images 0.0)
      (@Vives 0.0)
      (CallFunction|Regler :Numero Numero)""")
    J.func(bp, "Essayer", [("Dt", "float")], """
      (@Montre 5.0)
      (@Duree (+ $Duree Dt))
      (if (> $Duree %(settle)s)
        (@Images (+ $Images 1.0))
        (if (< Dt %(slow)s) (@Vives (+ $Vives 1.0))))
      (if (> $Duree %(end)s)
        (bind tient (> $Vives (* $Images 0.66)))
        (Utilities|Array|Add $Mesures (Utilities|String|ToString(Integer) (Math|Float|Round (/ $Images %(count)s))))
        (if tient (@Mieux $Banc))
        (if (and tient (< $Banc %(last)d))
          (CallFunction|Mesurer :Numero (+ $Banc 1))
        (else
          (@Banc -1)
          (CallFunction|Regler :Numero $Mieux)
          (CallFunction|Garder))))""" % dict(settle=SETTLE, end=SETTLE + COUNT, count=COUNT, slow=round(1.07 / FLUID, 4), last=len(MODES) - 1))
    # first press: shows the mode; the next ones change it
    J.func(bp, "Touches", [("Dt", "float")], """
      (@Millis (+ (* $Millis 0.95) (* Dt 50.0)))
      (@Montre (- $Montre Dt))
      (@Attente (+ $Attente Dt))
      (bind pc (Game|GetPlayerController 0))
      (if (>= $Banc 0) (CallFunction|Essayer :Dt Dt)
      (elif (or %(b)s (and $Neuf (and (not $Epreuve) (> $Attente %(wait)s))))
        (@Neuf false)
        (CallFunction|Mesurer :Numero 0)
      (elif %(g)s
        (if (> $Montre 0.0)
          (CallFunction|Regler :Numero (Math|Integer|%%(Integer) (+ $Mode 1) %(n)d))
          (CallFunction|Garder))
        (@Montre 5.0)
      (elif %(h)s
        (@Compteur (not $Compteur))
        (CallFunction|Garder)))))""" % dict(b=J.pressed("B"), g=J.pressed("G"), h=J.pressed("H"), n=len(MODES), wait=WAIT))
    say = lambda t, x, y, size, a="1.0": "(CallFunction|Ecrire :Phrase %s :X (* X %s) :Y (* Y %s) :Taille (* Y %s) :Force %s)" % (t, x, y, size, a)
    names = "\n".join("        %s" % say('"%s"' % m, round(.34 + .08 * i, 3), .125, .0016, "(select (== $Mode %d) 1.0 0.35)" % i) for i, m in enumerate(MODES))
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
