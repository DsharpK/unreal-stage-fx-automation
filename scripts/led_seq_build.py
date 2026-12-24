import unreal, traceback, sys, importlib
sys.path.insert(0, r"<WORK_DIR>")
import led_show_code as L
importlib.reload(L)
import led_keys as K
importlib.reload(K)
LOG = r"<WORK_DIR>\led_seq_build.log"
out = []
DIR = '/Game/02_Seq/LEDdraft'
SQ = DIR + '/SQ_LEDBallShow_v04'
LSD = DIR + '/LS_stage_LEDdraft_v04'
END = 1858
try:
    eal = unreal.EditorAssetLibrary
    at = unreal.AssetToolsHelpers.get_asset_tools()
    mpc = unreal.load_asset(L.MPC)
    if not eal.does_asset_exist(SQ):
        sq = at.create_asset('SQ_LEDBallShow_v04', DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        out.append("created " + SQ)
    else:
        sq = unreal.load_asset(SQ)
    sq.set_display_rate(unreal.FrameRate(60, 1))
    sq.set_playback_start(0); sq.set_playback_end(END)
    for t in list(sq.get_tracks()):
        sq.remove_track(t)
    tr = sq.add_track(unreal.MovieSceneMaterialParameterCollectionTrack)
    tr.set_editor_property('mpc', mpc)
    tr.set_display_name('MPC_LEDBall (show)')
    sec = tr.add_section()
    sec.set_start_frame_bounded(False); sec.set_end_frame_bounded(False)
    res = sq.get_tick_resolution(); tpf = int(res.numerator / res.denominator / 60)
    out.append("ticks per frame %d" % tpf)
    # seed channels
    for n in K.SCALARS:
        sec.add_scalar_parameter_key(n, unreal.FrameNumber(0), 0.0)
    for n in K.COLORS:
        sec.add_color_parameter_key(n, unreal.FrameNumber(0), unreal.LinearColor(1, 1, 1, 1))
    chans = {}
    for c in sec.get_all_channels():
        nm = str(c.get_editor_property('channel_name'))
        chans[nm] = c
        for k in c.get_keys():
            c.remove_key(k)
    out.append("channels: %s" % sorted(chans))
    IM = dict(L=unreal.MovieSceneKeyInterpolation.LINEAR, C=unreal.MovieSceneKeyInterpolation.CONSTANT, A=unreal.MovieSceneKeyInterpolation.AUTO)
    nk = 0
    def put(ch, keys):
        global nk
        c = chans[ch]
        seen = set()
        for f, v, i in keys:
            if f in seen:
                continue
            seen.add(f)
            c.add_key(unreal.FrameNumber(int(f)), float(v), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, IM[i])
            nk += 1
    for n, keys in K.SCALARS.items():
        put(n, keys)
    for n, keys in K.COLORS.items():
        cand = [c for c in chans if c.startswith(n)]
        m = {}
        for c in cand:
            suffix = c[len(n):].strip('. _').upper()
            m[suffix[:1]] = c
        for idx, comp in enumerate('RGB'):
            put(m[comp], [(f, col[idx], i) for f, col, i in keys])
        if 'A' in m:
            put(m['A'], [(0, 1.0, 'C')])
    out.append("keys added: %d" % nk)
    c = chans['F_Time']
    out.append("F_Time keys: %s" % [(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys()])
    eal.save_asset(SQ, only_if_is_dirty=False)

    # master copy with the show as a subsequence
    if not eal.does_asset_exist(LSD):
        out.append("dup LS_stage -> %s" % bool(eal.duplicate_asset('/Game/02_Seq/LS_stage', LSD)))
        ls = unreal.load_asset(LSD)
        st = ls.add_track(unreal.MovieSceneSubTrack)
        st.set_display_name('LEDBallShow')
        ss = st.add_section()
        ss.set_sequence(sq)
        ss.set_range(0, END)
        eal.save_asset(LSD, only_if_is_dirty=False)
        out.append("sub section added")
    # what the user keyed on the MPC in LS_stage (burst timing), for reference
    for t0 in unreal.load_asset('/Game/02_Seq/LS_stage').get_tracks():
        if isinstance(t0, unreal.MovieSceneMaterialParameterCollectionTrack):
            for s0 in t0.get_sections():
                for c0 in s0.get_all_channels():
                    out.append("LS_stage MPC %s: %s" % (c0.get_editor_property('channel_name'), [(k.get_time().frame_number.value, round(k.get_value(), 3)) for k in c0.get_keys()]))
    out.append("done")
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
