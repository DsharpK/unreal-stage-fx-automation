import unreal, traceback, re
OUT = r"<WORK_DIR>\mirror_bar.log"
out = []
SRC0, DST0 = 942, 1143
OFF = DST0 - SRC0
def mirror(z):            # reflect about the camera axis (boundary between id20 and id21)
    return (41 - z - 1) % 72 + 1
try:
    eal = unreal.EditorAssetLibrary
    src, dst = '/Game/02_Seq/SQ_test_StageFlame', '/Game/_backup_1128/SQ_test_StageFlame_bak_mirrorBar'
    if not eal.does_asset_exist(dst):
        out.append("backup -> %s" % bool(eal.duplicate_asset(src, dst)))
        eal.save_asset(dst)
    sq = unreal.load_asset(src)
    chans = {}   # (zid, prop) -> (track, section, channel)
    for b in sq.get_bindings():
        m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
        if not m:
            continue
        for t in b.get_tracks():
            pn = str(t.get_property_name())
            if pn in ('Extinguish', 'FlameTime'):
                s = t.get_sections()[0]
                chans[(int(m.group(1)), pn)] = (t, s, s.get_all_channels()[0])
    # --- read the source bar (structurally: block B = last 4/3 keys, block A = the 4/3 before it when present)
    srcdata = {}
    modes = set()
    for (zid, pn), (t, s, c) in chans.items():
        keys = c.get_keys()
        n = 4 if pn == 'Extinguish' else 3
        fk = chans[(zid, 'FlameTime')][2].get_keys()
        has_a = len(fk) >= 7 and abs(fk[-4].get_value() - 0.7) < 1e-3 and fk[-6].get_time().frame_number.value >= SRC0
        tail = keys[-(2 * n if has_a else n):]
        rec = []
        for k in tail:
            f = k.get_time().frame_number.value
            if f < SRC0:
                raise RuntimeError("id%d %s: key %d before bar start" % (zid, pn, f))
            im = k.get_interpolation_mode()
            modes.add(str(im))
            rec.append((f, k.get_value(), im))
        srcdata[(zid, pn)] = rec
    out.append("interp modes: %s" % sorted(modes))
    if any(c.get_keys()[-1].get_time().frame_number.value >= DST0 for (_, _, c) in chans.values()):
        raise RuntimeError("keys already exist at/after %d - not applying twice" % DST0)
    # --- write mirrored copy
    nk = 0
    with unreal.ScopedEditorTransaction("Mirrored repeat of StageFlame bar at %d" % DST0):
        for (zid, pn), (t, s, c) in chans.items():
            rec = srcdata[(mirror(zid), pn)]
            t.modify(); s.modify()
            last = max(f for f, _, _ in rec) + OFF
            if s.has_end_frame() and s.get_end_frame() < last + 1:
                s.set_end_frame(last + 1)
            for f, v, im in rec:
                c.add_key(unreal.FrameNumber(f + OFF), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, unreal.MovieSceneKeyInterpolation.LINEAR)
                nk += 1
    out.append("keys added: %d" % nk)
    for z in (20, 21, 19, 22, 1, 40, 50, 62, 53, 61, 63, 52, 51):
        c = chans[(z, 'Extinguish')][2]
        out.append("id%02d (src id%02d) Ext %s" % (z, mirror(z), ' '.join('%d:%g' % (k.get_time().frame_number.value, k.get_value()) for k in c.get_keys() if k.get_time().frame_number.value >= DST0)))
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
