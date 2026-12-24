import unreal, traceback, json, math
OUT = r"<WORK_DIR>\dump_ext.json"
res = {}
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if 'LV_workSpace_v01' not in world.get_path_name():
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/01_LEVEL/LV_workSpace_v01')
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    res['world'] = world.get_path_name()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    info = {}
    for a in actors:
        cn = a.get_class().get_name()
        if cn in ('BP_StageFlame_C', 'BP_RingFire_C', 'CineCameraActor') or 'Camera' in cn:
            l = a.get_actor_location(); r = a.get_actor_rotation()
            info[a.get_actor_label()] = dict(cls=cn, name=a.get_name(), loc=[l.x, l.y, l.z], yaw=r.yaw)
    res['actors'] = info

    def dump_seq(path):
        seq = unreal.load_asset(path)
        tr = seq.get_tick_resolution(); dr = seq.get_display_rate()
        k = (tr.numerator / tr.denominator) / (dr.numerator / dr.denominator)
        d = dict(tick_per_frame=k, start=seq.get_playback_start(), end=seq.get_playback_end(), bindings={}, tracks=[])
        def sec_info(t):
            out = []
            for s in t.get_sections():
                si = dict(cls=s.get_class().get_name(), start=s.get_start_frame() if s.has_start_frame() else None,
                          end=s.get_end_frame() if s.has_end_frame() else None, ch=[])
                if isinstance(s, unreal.MovieSceneSubSection):
                    si['sub'] = s.get_sequence().get_path_name() if s.get_sequence() else None
                    si['params'] = str(s.get_editor_property('parameters'))
                for c in s.get_all_channels():
                    keys = [(kk.get_time().frame_number.value, kk.get_value()) for kk in c.get_keys()]
                    si['ch'].append(dict(name=str(c.get_editor_property('channel_name')) if hasattr(c, 'channel_name') else c.get_name(), keys=keys))
                out.append(si)
            return out
        for t in seq.get_tracks():
            d['tracks'].append(dict(name=str(t.get_display_name()), cls=t.get_class().get_name(), sections=sec_info(t)))
        for b in seq.get_bindings():
            nm = str(b.get_display_name())
            if not ('StageFlame' in nm or 'RingFire' in nm or 'SF15' in nm or 'Camera' in nm):
                continue
            bd = dict(id=str(b.get_id()), tracks=[])
            for t in b.get_tracks():
                bd['tracks'].append(dict(name=str(t.get_display_name()), prop=str(t.get_property_name()) if hasattr(t, 'get_property_name') else '', sections=sec_info(t)))
            d['bindings'].setdefault(nm, []).append(bd)
        return d
    res['LS_stage'] = dump_seq('/Game/02_Seq/LS_stage')
    res['SQ_test_StageFlame'] = dump_seq('/Game/02_Seq/SQ_test_StageFlame')
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w'), default=str)
