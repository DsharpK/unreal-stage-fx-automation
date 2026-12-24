import unreal, traceback, re
OUT = r"<WORK_DIR>\bars34.log"
out = []
SRC0 = 1143                      # bar 2 (right-start); every key at/after this frame belongs to it
JOBS = [(1353, True), (1556, False)]   # (start frame, mirror bar 2?)  -> left-start, right-start
def mirror(z):
    return (41 - z - 1) % 72 + 1
try:
    eal = unreal.EditorAssetLibrary
    src, dst = '/Game/02_Seq/SQ_test_StageFlame', '/Game/_backup_1128/SQ_test_StageFlame_bak_bars34'
    if not eal.does_asset_exist(dst):
        out.append("backup -> %s" % bool(eal.duplicate_asset(src, dst)))
        eal.save_asset(dst)
    sq = unreal.load_asset(src)
    chans = {}
    for b in sq.get_bindings():
        m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
        if not m:
            continue
        for t in b.get_tracks():
            pn = str(t.get_property_name())
            if pn in ('Extinguish', 'FlameTime'):
                s = t.get_sections()[0]
                chans[(int(m.group(1)), pn)] = (t, s, s.get_all_channels()[0])
    srcdata = {}
    for key, (t, s, c) in chans.items():
        rec = [(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys() if k.get_time().frame_number.value >= SRC0]
        if len(rec) not in (3, 4, 6, 8):
            raise RuntimeError("%s: unexpected key count %d in bar 2" % (key, len(rec)))
        if max(f for f, _ in rec) >= JOBS[0][0]:
            raise RuntimeError("%s: keys already exist at/after %d - not applying twice" % (key, JOBS[0][0]))
        srcdata[key] = rec
    out.append("source keys: %d" % sum(len(r) for r in srcdata.values()))
    nk = 0
    with unreal.ScopedEditorTransaction("StageFlame bars 3 and 4"):
        for start, mir in JOBS:
            off = start - SRC0
            for (zid, pn), (t, s, c) in chans.items():
                rec = srcdata[(mirror(zid) if mir else zid, pn)]
                t.modify(); s.modify()
                last = max(f for f, _ in rec) + off
                if s.has_end_frame() and s.get_end_frame() < last + 1:
                    s.set_end_frame(last + 1)
                for f, v in rec:
                    c.add_key(unreal.FrameNumber(f + off), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.LINEAR)
                    nk += 1
    out.append("keys added: %d" % nk)
    for z in (20, 21, 51, 60, 53, 62):
        c = chans[(z, 'Extinguish')][2]
        out.append("id%02d Ext %s" % (z, ' '.join('%d:%g' % (k.get_time().frame_number.value, k.get_value()) for k in c.get_keys() if k.get_time().frame_number.value >= 1353)))
    allk = [k.get_time().frame_number.value for (_, _, c) in chans.values() for k in c.get_keys()]
    out.append("last key %d, SQ range end %d" % (max(allk), sq.get_playback_end()))
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
