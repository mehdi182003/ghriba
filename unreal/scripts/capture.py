"""Takes pictures of the corridor, writes them to build/unreal/captures/, then closes the editor.

UnrealEditor.exe <full path>/Ghriba.uproject -ExecCmds="py <full path>/capture.py [--build=meshes+level] [shots.json]"
(-ExecutePythonScript would quit the editor before the first picture)

--build     run these steps of build_couloir.py first
shots.json  list of {"name", "camera", "torch": bool, "off": [light labels], "set": [[actor label, property, value]]}
            changes are undone after each picture, nothing is saved. Default: one plain picture per camera.
"""
import json, os, sys, time
import unreal

ROOT = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", ".."))
OUT = os.path.join(ROOT, "build/unreal/captures")
LEVEL, W, H, SETTLE = "/Game/Couloir/Couloir", 1920, 1080, 3.0           # Lumen needs a few seconds to converge
DEFAULT = [dict(name="couloir", camera="camera_couloir"), dict(name="fond", camera="camera_fond", torch=True, off=["ampoule"]), dict(name="miroir", camera="camera_miroir")]
ACT, LES, UES = (unreal.get_editor_subsystem(c) for c in (unreal.EditorActorSubsystem, unreal.LevelEditorSubsystem, unreal.UnrealEditorSubsystem))


class Shots:
    def __init__(self, args):
        os.makedirs(OUT, exist_ok=True)
        for x in args:
            if x.startswith("--build="):
                sys.path.insert(0, os.path.join(ROOT, "unreal/scripts"))
                import build_couloir
                build_couloir.run(x[8:].split("+"))
        LES.load_level(LEVEL)
        self.a = {a.get_actor_label(): a for a in ACT.get_all_level_actors()}
        f = [x for x in args if x.endswith(".json")]
        self.todo, self.task, self.shot, self.undo, self.t, self.t0 = (json.load(open(f[0])) if f else list(DEFAULT)), None, None, [], 0, time.time()
        for c in ("r.HighResScreenshotDelay 48", "r.Editor.Viewport.OverrideProjectScreenPercentageOnRealtime 0", "r.ScreenPercentage 100", "r.Streaming.FullyLoadUsedTextures 1"):       # let TSR and Lumen settle at the final size
            unreal.SystemLibrary.execute_console_command(None, c)
        self.first = 6.0                                                 # texture streaming at start-up
        self.h = unreal.register_slate_post_tick_callback(self.tick)

    def tick(self, dt):
        try:
            self.step()
        except Exception as e:                                           # never leave the editor hanging
            unreal.log_error("GHRIBA capture: %s" % e); self.end()

    def put(self, label, prop, val):
        """Set a property on whatever owns it: post-process settings, the light or fog component, or the actor."""
        a = self.a[label]
        if isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings"); old = s.get_editor_property(prop)
            s.set_editor_property("override_" + prop, True); s.set_editor_property(prop, self.like(old, val)); a.set_editor_property("settings", s)
        else:
            o = getattr(a, "light_component", None) or (a.component if isinstance(a, unreal.ExponentialHeightFog) else a.root_component)
            old = o.get_editor_property(prop); o.set_editor_property(prop, self.like(old, val))
        self.undo.append((label, prop, old))

    @staticmethod
    def like(old, v):
        if isinstance(old, unreal.EnumBase) and isinstance(v, str):
            return getattr(type(old), v)
        return type(old)(*v) if isinstance(v, list) else v

    def step(self):
        if time.time() - self.t0 > 900:
            raise RuntimeError("timeout")
        if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():
            return
        if self.task:
            if not self.task.is_task_done():
                return
            unreal.log("GHRIBA capture ok " + self.shot["name"]); self.task = None
            for u in reversed(self.undo[:]):
                self.put(*u)
            self.undo = []
            if self.lamp:
                ACT.destroy_actor(self.lamp)
            self.shot = None
        if not self.shot:
            if not self.todo:
                return self.end()
            s = self.shot = self.todo.pop(0); c = self.a[s["camera"]]
            for u in s.get("set", []):
                self.put(*u)
            for n in s.get("off", []):
                self.put(n, "visible", False)
            self.lamp = self.torch(c) if s.get("torch") else None
            UES.set_level_viewport_camera_info(c.get_actor_location(), c.get_actor_rotation())       # let Lumen settle on this view
            unreal.AutomationLibrary.finish_loading_before_screenshot(); self.t = time.time(); return
        if time.time() - self.t > SETTLE + self.first:
            self.first = 0
            self.task = unreal.AutomationLibrary.take_high_res_screenshot(W, H, os.path.join(OUT, self.shot["name"] + ".png"), self.a[self.shot["camera"]])

    def torch(self, c):
        """The player's lamp, held low on the right (game/scripts/joueur.gd)."""
        p, r = c.get_actor_location(), c.get_actor_rotation()
        f, s = r.get_forward_vector(), r.get_right_vector()
        o = p + s * 20 + unreal.Vector(0, 0, -22)
        a = ACT.spawn_actor_from_class(unreal.SpotLight, o, unreal.MathLibrary.find_look_at_rotation(o, p + f * 600)); l = a.light_component
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=260.0, inner_cone_angle=5.0, outer_cone_angle=30.0, attenuation_radius=1600.0, source_radius=1.2, volumetric_scattering_intensity=.35, cast_volumetric_shadow=True).items():
            l.set_editor_property(k, v)
        l.set_light_color(unreal.LinearColor(1, .79, .51, 1)); return a

    def end(self):
        unreal.unregister_slate_post_tick_callback(self.h)
        unreal.log("GHRIBA captures done"); unreal.SystemLibrary.quit_editor()


try:
    shots = Shots(sys.argv[1:])
except Exception:
    import traceback
    unreal.log_error("GHRIBA " + traceback.format_exc()); unreal.SystemLibrary.quit_editor()
