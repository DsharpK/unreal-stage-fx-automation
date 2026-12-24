import unreal, traceback
LOG = r"<WORK_DIR>\jet_info2.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    out.append("n actors %d, world %s" % (len(acts), unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()))
    cls = {}
    for a in acts:
        cls[a.get_class().get_name()] = cls.get(a.get_class().get_name(), 0) + 1
    out.append(str(sorted(cls.items())))
    for a in acts:
        lb = a.get_actor_label()
        if 'Group' in a.get_class().get_name() or 'JetFire' in lb or 'FlameBurst' in lb:
            p = a.get_attach_parent_actor()
            g = None
            try:
                g = unreal.GroupActor.get_parent_for_actor(a) if hasattr(unreal.GroupActor, 'get_parent_for_actor') else None
            except Exception as ex:
                g = str(ex)
            out.append("%s | %s | folder=%s | parent=%s | group=%s" % (lb, a.get_class().get_name(), a.get_folder_path(), p.get_actor_label() if p else None, g))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
