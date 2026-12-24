import unreal, traceback
LOG = r"<WORK_DIR>\jet_snap.log"
out = []
try:
    eal = unreal.EditorAssetLibrary
    M = '/Game/04_FX/jetFire/M_jetFireSheet'
    B = '/Game/_backup_1128/M_jetFireSheet_bak_snap'
    if not eal.does_asset_exist(B):
        out.append("backup -> %s" % bool(eal.duplicate_asset(M, B)))
        eal.save_asset(B)
    m = unreal.load_asset(M)
    e = unreal.find_object(None, M + '.M_jetFireSheet:MaterialExpressionCustom_0')
    code = e.get_editor_property('code')
    old = "float fr = f - i0;"
    # Snap to the nearest cell instead of cross-fading two neighbouring cells:
    # the cells are baked at the playback rate, and a cross-fade of two cells shows both silhouettes at once.
    new = "float fr = step(0.5, f - i0);"
    if new in code:
        out.append("already patched")
    elif old in code:
        e.set_editor_property('code', code.replace(old, new))
        unreal.MaterialEditingLibrary.recompile_material(m)
        eal.save_asset(M, only_if_is_dirty=False)
        out.append("patched, saved")
    else:
        out.append("PATTERN NOT FOUND")
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
