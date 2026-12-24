import unreal, traceback
LOG = r"<WORK_DIR>\src_state.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = {}
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith('LEDShard'):
            c = a.static_mesh_component
            key = (str(a.get_folder_path()), a.get_editor_property('hidden'), a.is_temporarily_hidden_in_editor(), a.is_hidden_ed(), c.get_editor_property('visible'), c.get_editor_property('hidden_in_game'),
                   c.get_editor_property('render_in_main_pass'), c.get_editor_property('cast_shadow'), c.get_editor_property('cast_hidden_shadow'), str(a.get_actor_scale3d().x))
            n[key] = n.get(key, 0) + 1
    out.append("(folder, hidden, tmp_hidden_ed, hidden_ed, comp_visible, comp_hidden_in_game, main_pass, cast, cast_hidden, scale) -> count")
    for k, v in sorted(n.items()): out.append("%s -> %d" % (k, v))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
