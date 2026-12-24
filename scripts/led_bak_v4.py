import unreal, traceback
LOG = r"<WORK_DIR>\led_bak_v4.log"
out = []
try:
    eal = unreal.EditorAssetLibrary
    dst = '/Game/_backup_1128/M_LEDBall_bak_v4'
    if not eal.does_asset_exist(dst):
        out.append("backup -> %s" % bool(eal.duplicate_asset('/Game/04_FX/LEDball/M_LEDBall', dst)))
        eal.save_asset(dst)
    else:
        out.append("backup exists")
    for n in ['MI_LEDBall_A', 'MI_LEDBall_B']:
        o = unreal.load_asset('/Game/04_FX/LEDball/' + n)
        out.append("%s overrides: %s" % (n, [(str(p.parameter_info.name), p.parameter_value) for p in o.get_editor_property('scalar_parameter_values')]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
