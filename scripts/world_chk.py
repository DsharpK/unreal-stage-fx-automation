import unreal, traceback
LOG = r"<WORK_DIR>\world_chk.log"
out = []
try:
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    ew = ues.get_editor_world(); out.append("editor world: %s" % (ew.get_path_name() if ew else None))
    gw = ues.get_game_world()
    out.append("game world: %s" % (gw.get_path_name() if gw else None))
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    out.append("in PIE/SIE: %s" % les.is_in_play_in_editor())
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    cls = {}
    for a in acts:
        cls[a.get_class().get_name()] = cls.get(a.get_class().get_name(), 0) + 1
    out.append("n=%d %s" % (len(acts), sorted(cls.items())))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
    out.append("seq: %s" % unreal.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence())
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
