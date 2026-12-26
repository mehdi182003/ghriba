"""What only the game alone shows: in the editor a missing permission is added on the fly, in the game the object turns grey.
In the editor, after an import or new materials:  import controle; controle.usages(); controle.posees()
Every Nanite mesh of the given folders: its materials get the Nanite permission and are saved."""
import time
import unreal

EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
NANITE = unreal.MaterialUsage.MATUSAGE_NANITE


def usages(folders=("Couloir", "Salon", "Axxam", "Cuisine", "Objets", "Cachettes", "Cour", "Dehors", "Chambre", "SalleEau", "Facade", "SousSol", "Moulin", "Source", "Foret", "Ecole", "Arbres"), seconds=40):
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


def posees(folders=("Couloir", "Salon", "Axxam", "Cuisine", "Cachettes", "Cour", "Dehors", "Chambre", "SalleEau", "Facade", "SousSol", "Moulin", "Source", "Foret", "Ecole", "Maison")):
    """What usages() cannot see: the materials set on the placed objects themselves (the lit screen, the wool on the loom) and Teryel's. Returns the ones the game alone would show grey.
    It loads every level: close the editor afterwards, without saving."""
    U, bad, n = unreal.MaterialUsage, set(), 0
    for f in folders:
        if EAL.does_asset_exist("/Game/%s/%s" % (f, f)):
            unreal.load_asset("/Game/%s/%s" % (f, f))
    def test(c, needs):
        k = 0
        for m in c.get_materials():
            if m and m.get_path_name().startswith("/Game/"):
                k += 1; bad.update((m.get_name(), str(u)) for u in needs if not MEL.has_material_usage(m, u))
        return k
    for kind, field, usual in ((unreal.StaticMeshComponent, "static_mesh", []), (unreal.SkeletalMeshComponent, "skeletal_mesh_asset", [U.MATUSAGE_SKELETAL_MESH])):
        for c in unreal.ObjectIterator(kind):
            m = c.get_editor_property(field) if c.get_path_name().startswith("/Game/") else None
            if m:
                n += test(c, usual + ([NANITE] if m.get_editor_property("nanite_settings").enabled else []))
    for c in unreal.ObjectIterator(unreal.GroomComponent):
        if c.get_path_name().startswith("/Game/"):
            n += test(c, [U.MATUSAGE_HAIR_STRANDS])
    unreal.log("GHRIBA placed materials : %d seen, grey in the game : %s" % (n, sorted(bad))); return n, sorted(bad)
