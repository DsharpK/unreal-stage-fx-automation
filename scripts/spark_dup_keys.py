import unreal, traceback
LOG = r"<WORK_DIR>\spark_dup_keys.log"
out = []
TU = unreal.MovieSceneTimeUnit.TICK_RESOLUTION
SEQS = ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']
BAK = {'/Game/02_Seq/LS_stage': '/Game/_backup_1128/LS_stage_bak_spark20',
       '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04': '/Game/_backup_1128/LS_stage_LEDdraft_v04_bak_spark20'}

def keysig(ch):
    r = []
    for k in ch.get_keys():
        t = k.get_time(TU)
        v = k.get_value()
        r.append((t.frame_number.value, round(v, 6) if isinstance(v, float) else v))
    return r

def copy_channel(src, dst):
    is_d = isinstance(src, unreal.MovieSceneScriptingDoubleChannel)
    for k in list(dst.get_keys()):
        dst.remove_key(k)
    for k in src.get_keys():
        t = k.get_time(TU)
        if is_d:
            nk = dst.add_key(t.frame_number, k.get_value(), t.sub_frame, TU)
            nk.set_interpolation_mode(k.get_interpolation_mode())
            nk.set_tangent_mode(k.get_tangent_mode())
            nk.set_arrive_tangent(k.get_arrive_tangent())
            nk.set_leave_tangent(k.get_leave_tangent())
            nk.set_tangent_weight_mode(k.get_tangent_weight_mode())
            nk.set_arrive_tangent_weight(k.get_arrive_tangent_weight())
            nk.set_leave_tangent_weight(k.get_leave_tangent_weight())
        else:
            dst.add_key(t.frame_number, k.get_value(), t.sub_frame, TU)
    try:
        if src.has_default(): dst.set_default(src.get_default())
        else: dst.remove_default()
    except Exception as ex:
        out.append("  default ERR %s" % str(ex)[:80])
    if is_d:
        dst.set_pre_infinity_extrapolation(src.get_pre_infinity_extrapolation())
        dst.set_post_infinity_extrapolation(src.get_post_infinity_extrapolation())

try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = {a.get_actor_label(): a for a in sub.get_all_level_actors() if a.get_class().get_name() == 'BP_Spark_C'}
    out.append("spark actors: %d" % len(actors))
    for sp in SEQS:
        if not eal.does_asset_exist(BAK[sp]):
            out.append("backup %s -> %s" % (BAK[sp], bool(eal.duplicate_asset(sp, BAK[sp]))))
            eal.save_asset(BAK[sp], only_if_is_dirty=False)
        seq = unreal.load_asset(sp)
        binds = {str(b.get_display_name()): b for b in seq.get_bindings() if not b.get_parent().is_valid()}
        out.append("=== %s" % sp)
        for i in range(1, 11):
            sn, dn = 'BP_Spark %d' % i, 'BP_Spark %d' % (i + 10)
            if sn not in binds: out.append("NO SRC BINDING %s" % sn); continue
            if dn not in actors: out.append("NO ACTOR %s" % dn); continue
            src = binds[sn]
            dst = binds.get(dn)
            if dst is None:
                dst = seq.add_possessable(actors[dn])
            else:
                for t in dst.get_tracks(): dst.remove_track(t)
            ok = True; nk = 0
            for t in src.get_tracks():
                nt = dst.add_track(t.get_class())
                nt.set_property_name_and_path(str(t.get_property_name()), str(t.get_property_path()))
                nt.set_display_name(t.get_display_name())
                for s in t.get_sections():
                    ns = nt.add_section()
                    if s.has_start_frame(): ns.set_start_frame_bounded(True); ns.set_start_frame(s.get_start_frame())
                    else: ns.set_start_frame_bounded(False)
                    if s.has_end_frame(): ns.set_end_frame_bounded(True); ns.set_end_frame(s.get_end_frame())
                    else: ns.set_end_frame_bounded(False)
                    try:
                        ns.set_completion_mode(s.get_completion_mode())
                        ns.set_row_index(s.get_row_index())
                        ns.set_editor_property('is_active', s.get_editor_property('is_active'))
                    except Exception as ex:
                        out.append("  secprop ERR %s" % str(ex)[:80])
                    sc, dc = s.get_all_channels(), ns.get_all_channels()
                    if len(sc) != len(dc): ok = False; out.append("  channel count mismatch %s" % t.get_display_name()); continue
                    for a, b in zip(sc, dc):
                        copy_channel(a, b)
                        ka, kb = keysig(a), keysig(b)
                        nk += len(kb)
                        if ka != kb: ok = False; out.append("  KEY MISMATCH %s %s" % (t.get_display_name(), a.get_name()))
            bound = [o.get_actor_label() for o in unreal.SequencerTools.get_bound_objects(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), seq, [dst], seq.get_playback_range())[0].bound_objects] if hasattr(unreal.SequencerTools, 'get_bound_objects') else '?'
            out.append("%s -> %s tracks=%d/%d keys=%d match=%s bound=%s" % (sn, dn, len(dst.get_tracks()), len(src.get_tracks()), nk, ok, bound))
        out.append("save %s" % eal.save_asset(sp, only_if_is_dirty=False))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
