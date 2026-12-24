import unreal, traceback
LOG = r"<WORK_DIR>\src_hide.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith('LEDShard'):
            a.modify()
            a.set_editor_property('hidden', True)
            a.set_is_temporarily_hidden_in_editor(True)
            a.static_mesh_component.set_cast_shadow(False)
            n += 1
    out.append("hidden %d source actors" % n)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() == 'CEClonerActor':
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                if c.get_class().get_name() == 'CEClonerComponent':
                    out.append("%s meshes=%s" % (a.get_actor_label(), c.get_mesh_count()))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
