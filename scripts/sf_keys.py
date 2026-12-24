import unreal, traceback
LOG = r"<WORK_DIR>\sf_keys.log"
out = []
try:
    seq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    n = 0
    for b in seq.get_bindings():
        nm = str(b.get_display_name())
        for t in b.get_tracks():
            for s in t.get_sections():
                for ch in s.get_all_channels():
                    ks = [(k.get_time(DU).frame_number.value, round(k.get_value(), 2)) for k in ch.get_keys()]
                    if ks and n < 14:
                        n += 1
                        out.append("%s | %s | %s" % (nm, t.get_display_name(), ks[:8]))
    out.append("bindings %d" % len(seq.get_bindings()))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
