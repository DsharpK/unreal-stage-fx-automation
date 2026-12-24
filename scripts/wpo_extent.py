import unreal, traceback
LOG = r"<WORK_DIR>\wpo_extent.log"
out = []
VAL = 1500.0
try:
    mel = unreal.MaterialEditingLibrary
    m = unreal.load_asset('/Game/04_FX/LEDball/M_LEDBall')
    names = [n for n in dir(m) if 'displac' in n.lower() or 'wpo' in n.lower() or 'world_position' in n.lower()]
    out.append("props: %s" % names)
    for pn in ['max_world_position_offset_displacement', 'always_evaluate_world_position_offset']:
        try: out.append("%s = %s" % (pn, m.get_editor_property(pn)))
        except Exception as ex: out.append("%s ERR %s" % (pn, str(ex)[:80]))
    m.modify()
    m.set_editor_property('max_world_position_offset_displacement', VAL)
    mel.recompile_material(m)
    out.append("now %s, saved=%s" % (m.get_editor_property('max_world_position_offset_displacement'), unreal.EditorAssetLibrary.save_asset('/Game/04_FX/LEDball/M_LEDBall', only_if_is_dirty=False)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
