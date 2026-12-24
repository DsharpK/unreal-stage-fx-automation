import unreal, traceback
LOG = r"<WORK_DIR>\led_to_stage.log"
out = []
LS = '/Game/02_Seq/LS_stage'
BAK = '/Game/_backup_1128/LS_stage_bak_preLEDShow'
SQ = '/Game/02_Seq/LEDdraft/SQ_LEDBallShow_v04'
DRAFT = '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04'
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    u = unreal.EditorLoadingAndSavingUtils
    out.append("dirty before: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
    if not eal.does_asset_exist(BAK):
        out.append("backup -> %s" % bool(eal.duplicate_asset(LS, BAK)))
        eal.save_asset(BAK)
    ls = unreal.load_asset(LS); sq = unreal.load_asset(SQ)
    def mpc_keys(seq):
        r = []
        for t in seq.get_tracks():
            if isinstance(t, unreal.MovieSceneMaterialParameterCollectionTrack):
                for s in t.get_sections():
                    for c in s.get_all_channels():
                        r.append((str(c.get_editor_property('channel_name')), [(k.get_time().frame_number.value, round(k.get_value(), 3)) for k in c.get_keys()]))
        return sorted(r)
    a = mpc_keys(ls); b = mpc_keys(unreal.load_asset(DRAFT))
    out.append("MPC track same as draft: %s" % (a == b))
    if a != b:
        out.append("LS_stage: %s" % a); out.append("draft:    %s" % b)
    have = False
    for t in ls.get_tracks():
        if isinstance(t, unreal.MovieSceneSubTrack):
            for s in t.get_sections():
                if s.get_sequence() == sq: have = True
    if not have:
        st = ls.add_track(unreal.MovieSceneSubTrack)
        st.set_display_name('LEDBallShow')
        ss = st.add_section()
        ss.set_sequence(sq)
        ss.set_range(0, 1858)
        out.append("sub section added")
    else:
        out.append("already present")
    out.append("save -> %s" % eal.save_asset(LS, only_if_is_dirty=False))
    for t in ls.get_tracks():
        for s in t.get_sections():
            sub = None
            try: sub = s.get_sequence()
            except Exception: pass
            out.append("  %s | %s | %s" % (t.get_display_name(), sub.get_name() if sub else None, (s.get_start_frame(), s.get_end_frame()) if s.has_start_frame() else None))
    out.append("dirty after: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
