import unreal, traceback
LOG = r"<WORK_DIR>\truss_noshadow.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith('SM_Truss'):
            l = a.get_actor_location()
            # the two overhead runs above the stage (x = 228 / -232, z = 607)
            if abs(abs(l.x) - 230) < 5 and abs(l.z - 607) < 5:
                a.modify()
                a.static_mesh_component.set_cast_shadow(False)
                n += 1; out.append("%s (%.0f,%.0f,%.0f) cast=%s" % (a.get_actor_label(), l.x, l.y, l.z, a.static_mesh_component.cast_shadow))
    out.append("changed %d" % n)
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
