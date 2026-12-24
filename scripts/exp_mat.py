import unreal, traceback
LOG = r"<WORK_DIR>\exp_mat.log"
out = []
try:
    for name in ['M_LEDBall', 'MI_LEDBall_A', 'MI_LEDBall_B']:
        m = unreal.load_asset('/Game/04_FX/LEDball/' + name)
        t = unreal.AssetExportTask()
        t.object = m
        t.filename = r"<WORK_DIR>\%s.t3d" % name
        t.automated = True; t.prompt = False; t.replace_identical = True
        out.append("%s export %s" % (name, unreal.Exporter.run_asset_export_task(t)))
    m = unreal.load_asset('/Game/04_FX/LEDball/M_LEDBall')
    out.append("n_expr=%d blend=%s" % (unreal.MaterialEditingLibrary.get_num_material_expressions(m), m.get_editor_property('blend_mode')))
    for sm in ['SM_LEDShard_t01', 'SM_LEDShard_t05']:
        s = unreal.load_asset('/Game/04_FX/LEDball/' + sm)
        bb = s.get_bounding_box()
        out.append("%s bb %s %s  mats %s" % (sm, bb.min, bb.max, [str(x.material_interface.get_name()) for x in s.static_materials]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
