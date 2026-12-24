import unreal, traceback
LOG = r"<WORK_DIR>\fb_dump.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    mi = None
    for ad in ar.get_all_assets():
        if str(ad.asset_name) == 'MI_flameBurst_t01':
            mi = unreal.load_asset(str(ad.package_name)); out.append("MI: %s" % ad.package_name)
    m = mi.get_base_material()
    hp = m.get_path_name().split('.')[0]
    out.append("base: %s blend=%s" % (hp, m.get_editor_property('blend_mode')))
    out.append("scalars: %s" % [(str(n), round(mel.get_material_instance_scalar_parameter_value(mi, n), 3)) for n in mel.get_scalar_parameter_names(m)])
    for cls in ['Custom', 'FlipBook', 'Time', 'TextureSample', 'TextureSampleParameter2D', 'TextureObjectParameter', 'ParticleSubUV', 'TextureSampleParameterSubUV', 'MaterialFunctionCall', 'LinearInterpolate', 'Frac', 'Floor', 'CollectionParameter', 'PerInstanceCustomData', 'DynamicParameter']:
        for k in range(0, 30):
            e = unreal.find_object(None, '%s.%s:MaterialExpression%s_%d' % (hp, hp.split('/')[-1], cls, k))
            if e is None: continue
            info = "%s_%d" % (cls, k)
            for pn in ('parameter_name', 'code', 'material_function', 'texture', 'blend', 'desc', 'description'):
                try: info += " %s=%s" % (pn, str(e.get_editor_property(pn))[:1800])
                except Exception: pass
            try: info += " inputs=%s" % [str(i.input_name) for i in e.get_editor_property('inputs')]
            except Exception: pass
            info += " <- %s" % [x.get_name() if x else None for x in mel.get_inputs_for_material_expression(m, e)]
            out.append("  " + info)
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
