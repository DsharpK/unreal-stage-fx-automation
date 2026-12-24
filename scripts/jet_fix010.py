import unreal, traceback
LOG = r"<WORK_DIR>\jet_fix010.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mi = unreal.load_asset('/Game/04_FX/jetFire/mat/MI_jetFire_loop_a000')
    for a in sub.get_all_level_actors():
        if a.get_actor_label() == 'JetFire_loop_a000_s010':
            out.append("before: %s" % a.get_editor_property('FireMaterial').get_name())
            a.modify()
            a.set_editor_property('FireMaterial', mi)
            out.append("after: %s plane=%s" % (a.get_editor_property('FireMaterial').get_name(), [m.get_name() for c in a.get_components_by_class(unreal.StaticMeshComponent) for m in c.get_materials()]))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
