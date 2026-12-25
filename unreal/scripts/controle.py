"""What only the game alone shows: in the editor a missing permission is added on the fly, in the game the object turns grey.
In the editor, after an import or new materials:  import controle; controle.usages()
Every Nanite mesh of the given folders: its materials get the Nanite permission and are saved."""
import time
import unreal

EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
NANITE = unreal.MaterialUsage.MATUSAGE_NANITE


def usages(folders=("Couloir", "Salon", "Axxam", "Cuisine", "Objets", "Cachettes", "Cour", "Dehors", "Chambre", "SalleEau", "Facade", "SousSol", "Moulin", "Source"), seconds=40):
    """Returns (materials fixed, folders left for the next call when time runs out)."""
    t0, done, left, seen = time.time(), [], [], set()
    for f in folders:
        if time.time() - t0 > seconds:
            left.append(f); continue
        for p in EAL.list_assets("/Game/%s/Mesh" % f, True) if EAL.does_directory_exist("/Game/%s/Mesh" % f) else []:
            m = unreal.load_asset(p)
            if not isinstance(m, unreal.StaticMesh) or not m.get_editor_property("nanite_settings").enabled:
                continue
            for s in m.static_materials:
                a = s.material_interface
                if not a or a.get_path_name() in seen or not a.get_path_name().startswith("/Game/"):
                    continue
                seen.add(a.get_path_name())
                if isinstance(a, unreal.MaterialInstanceConstant) and not (MEL.has_material_usage_override(a, NANITE) and MEL.has_material_usage(a, NANITE)):
                    MEL.set_material_usage_override(a, NANITE, True, True); EAL.save_loaded_asset(a, False); done.append(a.get_name())
    unreal.log("GHRIBA nanite : %d materials fixed, %d seen, left %s" % (len(done), len(seen), left)); return done, left
