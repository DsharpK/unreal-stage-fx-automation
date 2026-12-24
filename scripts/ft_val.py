import unreal, traceback, re
OUT = r"<WORK_DIR>\ft_val.log"
out = []
try:
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    n = 0
    with unreal.ScopedEditorTransaction("FlameTime last key 1.5 -> 1.2"):
        for b in sq.get_bindings():
            m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
            if not m:
                continue
            for t in b.get_tracks():
                if str(t.get_property_name()) != 'FlameTime':
                    continue
                t.modify()
                for s in t.get_sections():
                    s.modify()
                    for c in s.get_all_channels():
                        keys = c.get_keys()
                        if not keys:
                            continue
                        k = keys[-1]
                        v = k.get_value()
                        if abs(v - 1.5) > 1e-4:
                            out.append("id%s: last key value %.4f at %d, skipped" % (m.group(1), v, k.get_time().frame_number.value)); continue
                        k.set_value(1.2)
                        n += 1
                        k2 = c.get_keys()[-1]
                        if m.group(1) in ('1', '20', '21', '72'):
                            out.append("id%s -> (%d, %.3f)" % (m.group(1), k2.get_time().frame_number.value, k2.get_value()))
    out.append("updated: %d" % n)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
