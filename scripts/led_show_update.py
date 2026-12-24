import unreal, traceback, json, sys, importlib
sys.path.insert(0, r"<WORK_DIR>")
import led_show_code as L
importlib.reload(L)
LOG = r"<WORK_DIR>\led_show_update.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    m = unreal.load_asset(L.MAT)
    base = L.MAT + '.' + L.MAT.split('/')[-1] + ':'
    st = json.load(open(r"<WORK_DIR>\led_show_custom.json"))
    codes = dict(offset=L.OFFSET_CODE, color=L.COLOR_CODE, level=L.LEVEL_CODE, look=L.LOOK_CODE, burst=L.BURST_CODE, body=L.BODY_CODE, piece=L.PIECE_CODE)
    for k, code in codes.items():
        unreal.find_object(None, base + st[k]).set_editor_property('code', code.strip())
    want = {n: d for n, d, g in L.MAT_SCALARS}
    n = 0
    for nm in json.load(open(r"<WORK_DIR>\led_show_nodes.json")):
        e = unreal.find_object(None, base + nm)
        if isinstance(e, unreal.MaterialExpressionScalarParameter):
            pn = str(e.get_editor_property('parameter_name'))
            if pn in want and abs(e.get_editor_property('default_value') - want[pn]) > 1e-6:
                e.set_editor_property('default_value', want[pn]); n += 1
                out.append("%s -> %s" % (pn, want[pn]))
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(L.MAT, only_if_is_dirty=False)
    out.append("defaults changed %d, saved" % n)
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
