import unreal, traceback
LOG = r"<WORK_DIR>\led_blob_hide.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ref = None
    for a in sub.get_all_level_actors():
        if a.get_actor_label() == 'LEDShard_C1_01_t1':
            ref = a
    out.append("original: hidden=%s hidden_ed=%s comp_vis=%s comp_hidden_in_game=%s" % (ref.get_editor_property('hidden'), ref.is_temporarily_hidden_in_editor(), ref.static_mesh_component.get_editor_property('visible'), ref.static_mesh_component.get_editor_property('hidden_in_game')))
    n = 0
    for a in sub.get_all_level_actors():
        if str(a.get_folder_path()).startswith('KineticStageLEDball/Shadow') and isinstance(a, unreal.StaticMeshActor):
            a.modify()
            a.set_actor_hidden_in_game(ref.get_editor_property('hidden'))
            a.set_is_temporarily_hidden_in_editor(True)
            a.static_mesh_component.set_editor_property('visible', ref.static_mesh_component.get_editor_property('visible'))
            a.static_mesh_component.set_editor_property('hidden_in_game', ref.static_mesh_component.get_editor_property('hidden_in_game'))
            a.set_editor_property('hidden', True)
            n += 1
        if a.get_class().get_name() == 'CEClonerActor':
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                if c.get_class().get_name() == 'CEClonerComponent':
                    out.append("%s meshes=%s cast=%s" % (a.get_actor_label(), c.get_mesh_count(), c.get_editor_property('cast_shadow')))
    out.append("hidden %d" % n)
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
