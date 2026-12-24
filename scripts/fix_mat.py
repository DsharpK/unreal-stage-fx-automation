import unreal, traceback
LOG = r"<WORK_DIR>\fix_mat.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    m = unreal.load_asset('/Game/04_FX/mat/M_textureSheet')
    # revert to the original look: Additive + DefaultLit, no opacity input
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    for n in ['MaterialExpressionSaturate_0', 'MaterialExpressionMultiply_3', 'MaterialExpressionMax_0',
              'MaterialExpressionMax_1', 'MaterialExpressionScalarParameter_1', 'MaterialExpressionConstant_0']:
        e = unreal.find_object(None, '/Game/04_FX/mat/M_textureSheet.M_textureSheet:' + n)
        if e:
            mel.delete_material_expression(m, e)
            out.append("deleted " + n)
    mel.recompile_material(m)
    out.append("opacity node=%s" % mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY))
    out.append("blend=%s shading=%s n_expr=%d" % (m.get_editor_property('blend_mode'), m.get_editor_property('shading_model'), mel.get_num_material_expressions(m)))
    out.append("r.Substrate=%s" % unreal.SystemLibrary.get_console_variable_int_value('r.Substrate'))
    unreal.EditorAssetLibrary.save_asset('/Game/04_FX/mat/M_textureSheet', only_if_is_dirty=False)
    out.append("saved")
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w").write("\n".join(out))
