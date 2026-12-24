import unreal, traceback
LOG = r"<WORK_DIR>\jet_dump.log"
out = []
try:
    M = '/Game/04_FX/jetFire/M_jetFireSheet'
    m = unreal.load_asset(M)
    base = M + '.M_jetFireSheet:'
    for i in range(0, 12):
        e = unreal.find_object(None, base + 'MaterialExpressionCustom_%d' % i)
        if e:
            out.append("==== %s [%s] inputs=%s" % (e.get_name(), e.get_editor_property('description'), [str(x.get_editor_property('input_name')) for x in e.get_editor_property('inputs')]))
            out.append(e.get_editor_property('code'))
    mel = unreal.MaterialEditingLibrary
    for n in mel.get_scalar_parameter_names(m):
        out.append("S %s = %s" % (n, mel.get_material_default_scalar_parameter_value(m, n)))
    for n in mel.get_vector_parameter_names(m):
        out.append("V %s = %s" % (n, mel.get_material_default_vector_parameter_value(m, n)))
    eal = unreal.EditorAssetLibrary
    for a in sorted(eal.list_assets('/Game/04_FX/jetFire', recursive=False)):
        o = unreal.load_asset(a.split('.')[0])
        if isinstance(o, unreal.MaterialInstanceConstant):
            out.append("MI %s : %s | %s" % (o.get_name(),
                [(str(p.parameter_info.name), round(p.parameter_value, 4)) for p in o.get_editor_property('scalar_parameter_values')],
                [(str(p.parameter_info.name), [round(v, 3) for v in (p.parameter_value.r, p.parameter_value.g, p.parameter_value.b, p.parameter_value.a)]) for p in o.get_editor_property('vector_parameter_values')]))
    # level actors
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if 'JetFire' in a.get_actor_label():
            fm = None
            try: fm = a.get_editor_property('FireMaterial')
            except Exception: pass
            l = a.get_actor_location()
            out.append("ACT %s mat=%s loc=(%.0f,%.0f,%.0f)" % (a.get_actor_label(), fm.get_name() if fm else None, l.x, l.y, l.z))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
