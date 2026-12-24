import unreal, traceback, json, os
OUT = r"<WORK_DIR>\dump963b.json"
res = {}
try:
    res['pid'] = os.getpid()
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    dr = sq.get_display_rate(); tr = sq.get_tick_resolution()
    res['sq_rate'] = [dr.numerator, dr.denominator, tr.numerator, tr.denominator]
    cur = unreal.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
    foc = unreal.LevelSequenceEditorBlueprintLibrary.get_focused_level_sequence()
    res['current'] = cur.get_path_name() if cur else None
    res['focused'] = foc.get_path_name() if foc else None
    res['local_time'] = unreal.LevelSequenceEditorBlueprintLibrary.get_local_position(unreal.MovieSceneTimeUnit.DISPLAY_RATE)
    res['global_time'] = unreal.LevelSequenceEditorBlueprintLibrary.get_global_position(unreal.MovieSceneTimeUnit.DISPLAY_RATE)
    ls = unreal.load_asset('/Game/02_Seq/LS_stage')
    res['ls_range'] = [ls.get_playback_start(), ls.get_playback_end()]
    subs = []
    for t in ls.get_tracks():
        for s in t.get_sections():
            if isinstance(s, unreal.MovieSceneSubSection):
                subs.append([s.get_sequence().get_path_name() if s.get_sequence() else None, s.get_start_frame(), s.get_end_frame(), str(s.get_editor_property('parameters'))])
    res['subs'] = subs
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w'), default=str)
