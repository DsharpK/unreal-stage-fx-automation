import unreal
out = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    cn = a.get_class().get_name()
    if 'Skeletal' in cn or 'anny' in a.get_actor_label() or 'annequin' in a.get_actor_label() or 'Character' in cn:
        o, e = a.get_actor_bounds(False)
        l = a.get_actor_location()
        out.append("%s [%s] loc=(%.0f,%.0f,%.0f) top=%.0f ext=(%.0f,%.0f,%.0f)" % (a.get_actor_label(), cn, l.x, l.y, l.z, o.z + e.z, e.x, e.y, e.z))
open(r"<WORK_DIR>\mann.log", "w", encoding="utf-8").write("\n".join(out) or "none")
