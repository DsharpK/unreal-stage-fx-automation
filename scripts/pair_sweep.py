import unreal, traceback, re
OUT = r"<WORK_DIR>\pair_sweep.log"
out = []
START = 829        # id21's current start of the last block (stays fixed)
FIRST_ID = 21
EXT_SHAPE = [0, 1, 56, 75]   # off, off+1, ramp start, ramp end
FT_SHAPE = [0, 1, 75]
try:
    eal = unreal.EditorAssetLibrary
    src, dst = '/Game/02_Seq/SQ_test_StageFlame', '/Game/_backup_1128/SQ_test_StageFlame_bak_pairSweep'
    if not eal.does_asset_exist(dst):
        out.append("backup -> %s" % bool(eal.duplicate_asset(src, dst)))
        eal.save_asset(dst)
    sq = unreal.load_asset(src)
    n = 0
    with unreal.ScopedEditorTransaction("Pair sweep timing (StageFlame last block)"):
        for b in sq.get_bindings():
            m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
            if not m:
                continue
            zid = int(m.group(1))
            nb = START + ((zid - FIRST_ID) % 72) // 2
            line = "id%02d" % zid
            for t in b.get_tracks():
                pn = str(t.get_property_name())
                shape = EXT_SHAPE if pn == 'Extinguish' else FT_SHAPE if pn == 'FlameTime' else None
                if shape is None:
                    continue
                t.modify()
                for s in t.get_sections():
                    s.modify()
                    for c in s.get_all_channels():
                        keys = c.get_keys()
                        if len(keys) < len(shape) + 1:
                            out.append("id%d %s: too few keys, skipped" % (zid, pn)); continue
                        tail = keys[-len(shape):]
                        old = [k.get_time().frame_number.value for k in tail]
                        prev = keys[-len(shape) - 1].get_time().frame_number.value
                        if nb <= prev:
                            out.append("id%d %s: would cross previous key %d, skipped" % (zid, pn, prev)); continue
                        for k, off in zip(tail, shape):
                            k.set_time(unreal.FrameNumber(nb + off))
                        new = [k.get_time().frame_number.value for k in c.get_keys()][-len(shape):]
                        line += "  %s %s -> %s" % (pn[:3], old, new)
                        n += 1
            out.append(line)
    out.append("channels updated: %d" % n)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
