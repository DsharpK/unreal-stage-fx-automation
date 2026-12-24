import unreal, traceback
LOG = r"<WORK_DIR>\hud_scout.log"
out = []
try:
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    seq = unreal.load_asset('/Game/02_Seq/LS_stage')
    for t in seq.get_tracks():
        if isinstance(t, unreal.MovieSceneAudioTrack):
            for s in t.get_sections():
                out.append("AUDIO SEC %s..%s sound=%s" % (s.get_start_frame(), s.get_end_frame(), s.get_sound().get_path_name() if s.get_sound() else None))
                for c in s.get_all_channels():
                    ks = c.get_keys()
                    d = ''
                    try: d = "default=%s" % (c.get_default() if c.has_default() else None)
                    except Exception: pass
                    out.append("  CH %s %s %s keys=%s" % (c.get_editor_property('channel_name'), c.get_class().get_name(), d,
                        [(k.get_time(DU).frame_number.value, round(k.get_value(), 4), str(k.get_interpolation_mode()).split('.')[-1], str(k.get_tangent_mode()).split('.')[-1], round(k.get_arrive_tangent(), 5), round(k.get_leave_tangent(), 5)) for k in ks] if ks and hasattr(ks[0], 'get_interpolation_mode') else len(ks)))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            out.append("PPV %s unbound=%s prio=%s blendables=%d" % (a.get_actor_label(), a.get_editor_property('unbound'), a.get_editor_property('priority'), len(a.get_editor_property('settings').get_editor_property('weighted_blendables').get_editor_property('array'))))
    out.append("fonts: %s" % [str(d.package_name) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'Font')) if str(d.package_name).startswith('/Game/')][:20])
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
