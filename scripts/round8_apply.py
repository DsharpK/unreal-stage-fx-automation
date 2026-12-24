import unreal, traceback
LOG = r"<WORK_DIR>\round8_apply.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    # ---- shadow instances: translucent, unlit
    for k in 'AB':
        p = '/Game/04_FX/LEDball/MI_LEDBall_Shadow_%s' % k
        mi = unreal.load_asset(p)
        o = mi.get_editor_property('base_property_overrides')
        o.set_editor_property('override_blend_mode', True); o.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
        o.set_editor_property('override_shading_model', True); o.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        o.set_editor_property('override_opacity_mask_clip_value', False)
        mi.set_editor_property('base_property_overrides', o)
        mel.update_material_instance(mi)
        out.append("%s blend=%s save=%s" % (mi.get_name(), mi.get_editor_property('base_property_overrides').get_editor_property('blend_mode'), eal.save_asset(p, only_if_is_dirty=False)))
    # ---- FlameBurst sheet: no cross-fade between neighbouring cells
    src = '/Game/04_FX/mat/M_textureSheet'; dst = '/Game/_backup_1128/M_textureSheet_bak_blend'
    if not eal.does_asset_exist(dst):
        out.append("backup -> %s" % bool(eal.duplicate_asset(src, dst))); eal.save_asset(dst)
    m = unreal.load_asset(src)
    e = unreal.find_object(None, src + '.M_textureSheet:MaterialExpressionTextureSampleParameterSubUV_0')
    out.append("SubUV blend %s -> False" % e.get_editor_property('blend'))
    e.set_editor_property('blend', False)
    mel.recompile_material(m)
    out.append("save sheet -> %s" % eal.save_asset(src, only_if_is_dirty=False))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
