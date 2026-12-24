import unreal, traceback
OUT = r"<WORK_DIR>\sub_offset.log"
out = []
try:
    eal = unreal.EditorAssetLibrary
    for src, dst in [('/Game/02_Seq/SQ_test_StageFlame', '/Game/_backup_1128/SQ_test_StageFlame_bak_subOffset'),
                     ('/Game/02_Seq/LS_stage', '/Game/_backup_1128/LS_stage_bak_subOffset')]:
        if not eal.does_asset_exist(dst):
            out.append("backup %s -> %s" % (src, bool(eal.duplicate_asset(src, dst))))
            eal.save_asset(dst)
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    ls = unreal.load_asset('/Game/02_Seq/LS_stage')

    # find the subsequence section in LS_stage
    sub = None
    for t in ls.get_tracks():
        for s in t.get_sections():
            if isinstance(s, unreal.MovieSceneSubSection) and s.get_sequence() == sq:
                sub = s
    if sub is None:
        raise RuntimeError("sub section not found")
    OFF = sub.get_start_frame()
    sub_end = sub.get_end_frame()
    p = sub.get_editor_property('parameters')
    out.append("sub section %d..%d start_offset=%s  SQ range %d..%d" % (OFF, sub_end, p.start_frame_offset.value, sq.get_playback_start(), sq.get_playback_end()))
    if OFF == 0:
        raise RuntimeError("already at 0, nothing to do")
    if p.start_frame_offset.value != 0:
        raise RuntimeError("unexpected start offset")

    stats = dict(tracks=0, sections=0, ranges=0, channels=0, keys=0, bad=0, classes={})
    def shift_track(t):
        stats['tracks'] += 1
        cn = t.get_class().get_name()
        stats['classes'][cn] = stats['classes'].get(cn, 0) + 1
        t.modify()
        for s in t.get_sections():
            stats['sections'] += 1
            s.modify()
            hs, he = s.has_start_frame(), s.has_end_frame()
            st = s.get_start_frame() if hs else None
            en = s.get_end_frame() if he else None
            # move the end first so the range never inverts
            if he: s.set_end_frame(en + OFF)
            if hs: s.set_start_frame(st + OFF)
            if hs or he: stats['ranges'] += 1
            for c in s.get_all_channels():
                try:
                    keys = c.get_keys()
                except Exception as e:
                    out.append("channel without keys api: %s %s" % (cn, e)); continue
                if not keys:
                    continue
                old = [k.get_time().frame_number.value for k in keys]
                for k in reversed(keys):
                    k.set_time(unreal.FrameNumber(k.get_time().frame_number.value + OFF))
                new = [k.get_time().frame_number.value for k in c.get_keys()]
                stats['channels'] += 1; stats['keys'] += len(old)
                if new != [f + OFF for f in old]:
                    stats['bad'] += 1
                    out.append("MISMATCH %s: %s -> %s" % (cn, old[:6], new[:6]))

    with unreal.ScopedEditorTransaction("Remove StageFlame subsequence offset"):
        for t in sq.get_tracks():
            shift_track(t)
        for b in sq.get_bindings():
            for t in b.get_tracks():
                shift_track(t)
        old_end = sq.get_playback_end()
        sq.set_playback_end(old_end + OFF)      # start stays 0
        sub.modify()
        sub.set_start_frame(0)                   # end stays where it was
    out.append("stats %s" % stats)
    out.append("marked frames in SQ: %d (not shifted)" % len(sq.get_marked_frames()))
    out.append("after: sub section %d..%d  SQ range %d..%d" % (sub.get_start_frame(), sub.get_end_frame(), sq.get_playback_start(), sq.get_playback_end()))
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
