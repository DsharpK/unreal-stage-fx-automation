import unreal, traceback
LOG = r"<WORK_DIR>\save_all.log"
out = []
try:
    # close Sequencer first so animated values are restored before the level is saved
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    u = unreal.EditorLoadingAndSavingUtils
    maps = [p.get_name() for p in u.get_dirty_map_packages()]
    cont = [p.get_name() for p in u.get_dirty_content_packages()]
    out.append("dirty maps: %s" % maps)
    out.append("dirty content: %s" % cont)
    out.append("world: %s" % unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
    ok = u.save_dirty_packages(True, True)
    out.append("save_dirty_packages -> %s" % ok)
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
