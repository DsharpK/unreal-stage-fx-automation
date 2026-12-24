import unreal, traceback
LOG = r"<WORK_DIR>\lightbar_int.log"
INTENSITY = 12.0
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.RectLight) and a.get_actor_label().startswith('LightBar_'):
            a.modify(); a.light_component.set_intensity(INTENSITY)
            out.append("%s -> %s" % (a.get_actor_label(), a.light_component.intensity))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
