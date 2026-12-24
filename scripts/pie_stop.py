import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
was = les.is_in_play_in_editor()
if was: les.editor_request_end_play()
open(r"<WORK_DIR>\pie_stop.log", "w").write("was in PIE: %s" % was)
