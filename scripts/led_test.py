import unreal, traceback, json, os, sys
sys.path.insert(0, r"<WORK_DIR>")
import led_show_code as L
CFG = json.load(open(r"<WORK_DIR>\led_test.json"))
LOG = r"<WORK_DIR>\led_test.log"
out = []
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mpc = unreal.load_asset(L.MPC)
    vals = {n: d for n, d in L.MPC_SCALARS}
    vals.update({'BurstA': 0.0, 'BurstB': 0.0})
    vals.update(CFG.get('values', {}))
    for n, v in (vals.items() if not CFG.get('nomc') else []):
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc, n, float(v))
    vecs = {n: d for n, d in L.MPC_VECTORS}
    vecs.update(CFG.get('vectors', {}))
    for n, v in (vecs.items() if not CFG.get('nomc') else []):
        unreal.MaterialLibrary.set_vector_parameter_value(world, mpc, n, unreal.LinearColor(*v))
    if CFG.get('open'):
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(unreal.load_asset(CFG['open']))
    if CFG.get('frame') is not None:
        unreal.LevelSequenceEditorBlueprintLibrary.set_global_position(unreal.MovieSceneSequencePlaybackParams(frame=unreal.FrameTime(unreal.FrameNumber(int(CFG['frame']))), position_type=unreal.MovieScenePositionType.FRAME, update_method=unreal.UpdatePositionMethod.SCRUB))
    shot = CFG.get('shot')
    if shot:
        if os.path.exists(shot):
            os.remove(shot)
        cam = None
        if CFG.get('cam', True):
            for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
                if 'CineCamera' in a.get_class().get_name():
                    cam = a
        if CFG.get('showcam') and CFG.get('frame') is not None:
            # approximate show camera from its keys (linear between keys)
            ks = [(0, 1247.0, 294.0, -8.0), (934, 1079.0, 408.0, -14.0), (1616, 958.0, 180.0, 0.0)]
            fr = float(CFG['frame'])
            a, b = (ks[0], ks[1]) if fr <= 934 else (ks[1], ks[2])
            u = max(0.0, min(1.0, (fr - a[0]) / (b[0] - a[0])))
            CFG['view'] = [0.0, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, -90.0]
        if CFG.get('view'):
            v = CFG['view']
            unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(*v[:3]), unreal.Rotator(roll=0, pitch=v[3], yaw=v[4]))
            cam = None
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, shot, cam)
        out.append("shot requested cam=%s" % (cam.get_actor_label() if cam else None))
    out.append("ok")
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
