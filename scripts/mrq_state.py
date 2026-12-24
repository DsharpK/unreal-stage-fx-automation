import unreal
sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
open(r"<WORK_DIR>\mrq_state.log", "w").write("rendering=%s" % sub.is_rendering())
