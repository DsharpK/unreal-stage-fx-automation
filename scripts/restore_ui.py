import unreal, traceback
LOG = r"<WORK_DIR>\restore_ui.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(unreal.load_asset('/Game/02_Seq/LS_stage'))
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(-53.3, 1498.5, 711.9), unreal.Rotator(roll=0, pitch=-26.4, yaw=-86.8))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("current seq: %s" % unreal.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence().get_path_name())
    out.append("world: %s" % unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
    out.append("dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
