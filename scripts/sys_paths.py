import unreal
out = []
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if a.get_class().get_name() != 'CEClonerActor': continue
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        if c.get_class().get_name() == 'CEClonerComponent':
            out.append("%s|%s" % (a.get_actor_label(), c.get_asset().get_path_name()))
open(r"<WORK_DIR>\sys_paths.log", "w").write("\n".join(out))
