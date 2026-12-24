import unreal, traceback
LOG = r"<WORK_DIR>\led_in_stage.log"
out = []
try:
    for sp in ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']:
        seq = unreal.load_asset(sp)
        out.append("== %s" % sp)
        for t in seq.get_tracks():
            for s in t.get_sections():
                sub = None
                try: sub = s.get_sequence()
                except Exception: pass
                out.append("  track %s | %s | sub=%s | range %s-%s" % (t.get_class().get_name(), t.get_display_name(), sub.get_path_name() if sub else None,
                    s.get_start_frame() if s.has_start_frame() else None, s.get_end_frame() if s.has_end_frame() else None))
        led = [str(b.get_display_name()) for b in seq.get_bindings() if 'LED' in str(b.get_display_name()).upper()]
        out.append("  LED bindings: %d %s" % (len(led), led[:10]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
