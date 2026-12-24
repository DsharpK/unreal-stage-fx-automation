import unreal, traceback
LOG = r"<WORK_DIR>\led_shadow_inval.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() != 'CEClonerComponent': continue
            a.modify(); c.modify()
            c.set_editor_property('shadow_cache_invalidation_behavior', unreal.ShadowCacheInvalidationBehavior.ALWAYS)
            sysa = c.get_asset()
            out.append("%s inval=%s bounds_scale=%s fixed_z=%s" % (a.get_actor_label(), c.get_editor_property('shadow_cache_invalidation_behavior'), c.get_editor_property('bounds_scale'), sysa.get_editor_property('fixed_bounds').max.z))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
