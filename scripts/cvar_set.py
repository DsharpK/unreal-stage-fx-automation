import unreal
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(W, 'r.CullInstances 0')
open(r"<WORK_DIR>\cvar_set.log", "w").write("r.CullInstances = %s" % unreal.SystemLibrary.get_console_variable_string_value('r.CullInstances'))
