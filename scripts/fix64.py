import unreal, traceback, re
OUT = r"<WORK_DIR>\fix64.log"
out = []
try:
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    with unreal.ScopedEditorTransaction("Fix id64 swapped Extinguish keys"):
        for b in sq.get_bindings():
            if not re.match(r'StageFlame_id64_type', str(b.get_display_name())):
                continue
            for t in b.get_tracks():
                if str(t.get_property_name()) != 'Extinguish':
                    continue
                t.modify()
                for s in t.get_sections():
                    s.modify()
                    for c in s.get_all_channels():
                        for k in c.get_keys():
                            f = k.get_time().frame_number.value
                            if f == 1030 and k.get_value() == 0.0: k.set_value(1.0); out.append("1030 -> 1")
                            elif f == 1031 and k.get_value() == 1.0: k.set_value(0.0); out.append("1031 -> 0")
                        out.append(str([(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys()][-6:]))
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
