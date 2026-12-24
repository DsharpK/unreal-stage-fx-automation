import unreal, traceback
# usage: write "frame name [console command;console command]" to shot_arg.txt, then run. Screenshot -> led_shots/vp_<name>.png
LOG = r"<WORK_DIR>\shot.log"
out = []
try:
    arg = open(r"<WORK_DIR>\shot_arg.txt").read().strip().split(' ', 2)
    frame, name = int(arg[0]), arg[1]
    import os
    OFF = [float(v) for v in open(r'<WORK_DIR>\cam_off.txt').read().split()] if os.path.exists(r'<WORK_DIR>\cam_off.txt') else [0.0, 0.0, 0.0]
    lib = unreal.LevelSequenceEditorBlueprintLibrary
    cur = lib.get_current_level_sequence()
    if cur is None or cur.get_name() != 'LS_stage':
        lib.open_level_sequence(unreal.load_asset('/Game/02_Seq/LS_stage'))
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if len(arg) > 2:
        for c in arg[2].split(';'):
            if c.strip():
                unreal.SystemLibrary.execute_console_command(W, c.strip()); out.append("cmd " + c.strip())
    lib.pause()
    lib.set_current_time(frame)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(-20.0 + OFF[0], 1150.0 + OFF[1], 620.0 + OFF[2]), unreal.Rotator(roll=0, pitch=-30.0 + (OFF[3] if len(OFF) > 3 else 0.0), yaw=-89.0))
    p = r"<WORK_DIR>\led_shots\vp_%s.png" % name
    unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, p)
    out.append("requested %s at frame %d" % (p, frame))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
