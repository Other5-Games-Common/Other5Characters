# Lets the playable characters' materials fade out as the camera closes in on them (Other5's camera fade,
# Source/Other5/Public/Other5CameraFade.h): Other5StandIns.AddCameraFade (Other5Licensed) on every base material of the
# meshes below. Bring in does the same to the Countess and Gideon as it brings them in (StandIns.json "Fixups"), so run
# this only for a project that brought them in before that, or after adding a mesh here. Brought-in materials are copied
# back to the Other5 library too, so Bring in and Clean up still see them as the library's. Rerunnable:
#   UnrealEditor-Cmd Other5.uproject -run=pythonscript -script="<this file>"
# Or for other meshes, KEY=VALUE each (MESHES comma-separated), as the Other5 guide "Add a character from Fab" does for a
# character in the creator's own plugin (only Other5Characters' materials are copied to the library):
#   py "<this file>" MESHES=/MyFirstCreation/Characters/Shinbi/Characters/Heroes/Shinbi/Meshes/Shinbi PLUGIN=MyFirstCreation
# FOLDER=/MyFirstCreation/Characters/Shinbi instead of MESHES takes every skeletal mesh under that folder.
import filecmp
import os
import shutil
import sys
import unreal
import Other5StandIns

MESHES = [
    "/Other5Characters/Mannequin/Meshes/SKM_Manny",
    "/Other5Characters/Mannequin/Meshes/SKM_Quinn",
    "/Other5Characters/Countess/Characters/Heroes/Countess/Meshes/SM_Countess",
    "/Other5Characters/Gideon/Characters/Heroes/Gideon/Meshes/Gideon",
]
PLUGIN = "Other5Characters"

ARGS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
if "MESHES" in ARGS:
    MESHES = [m.split(".")[0] for m in ARGS["MESHES"].split(",") if m]
if "FOLDER" in ARGS:   # every skeletal mesh under it, e.g. a character just brought into a plugin
    MESHES = [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets(unreal.ARFilter(
        package_paths=[ARGS["FOLDER"].rstrip("/")], recursive_paths=True,
        class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")]))]
PLUGIN = ARGS.get("PLUGIN", PLUGIN)
PREFIX = ARGS.get("PREFIX", "/" + PLUGIN + "/")


def log(s):
    unreal.log_warning("AddCameraFade: " + s)


def library():
    # As Other5Setup::LibraryDir: OTHER5_LIBRARY, else Other5Library next to the project folder (a LibraryDir set in
    # the Other5 Setup window isn't read here).
    env = os.environ.get("OTHER5_LIBRARY")
    if env:
        return env
    project = os.path.abspath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
    return os.path.join(os.path.dirname(project.rstrip("/\\")), "Other5Library")


plugin_content = os.path.join(Other5StandIns.PluginDir(PLUGIN), "Content")
lib_content = os.path.join(library(), PLUGIN, "Content")   # only Other5Characters is in the library
changed = synced = 0
done = set()
for path in MESHES:
    mesh = unreal.load_asset(path)
    if mesh is None:
        log("MISSING " + path)
        continue
    for slot in mesh.get_editor_property("materials"):
        mi = slot.get_editor_property("material_interface")
        base = mi.get_base_material() if mi else None
        if base is None or base.get_path_name() in done or not base.get_path_name().startswith(PREFIX):
            continue
        done.add(base.get_path_name())
        changed += Other5StandIns.AddCameraFade(base)
        rel = base.get_path_name().split(".")[0][len(PREFIX):] + ".uasset"
        mine, theirs = os.path.join(plugin_content, rel), os.path.join(lib_content, rel)
        if os.path.exists(theirs) and os.path.exists(mine) and not filecmp.cmp(mine, theirs, shallow=False):
            shutil.copyfile(mine, theirs)
            synced += 1
log("END %d materials, %d changed, %d copied to the library (%s)" % (len(done), changed, synced, lib_content))
