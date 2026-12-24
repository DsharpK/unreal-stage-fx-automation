import unreal
out = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label().startswith('Cloner'):
        o, e = a.get_actor_bounds(False)
        out.append("%s loc=%s origin=%s ext=%s" % (a.get_actor_label(), a.get_actor_location(), o, e))
open(r"<WORK_DIR>\cloner_info.log", "w").write("\n".join(out))
