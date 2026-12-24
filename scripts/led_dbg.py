import unreal, traceback, json
LOG = r"<WORK_DIR>\led_dbg.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    M = '/Game/04_FX/LEDball/M_LEDBall'
    m = unreal.load_asset(M)
    base = M + '.M_LEDBall:'
    st = json.load(open(r"<WORK_DIR>\led_show_custom.json"))
    out.append(str(st))
    b = unreal.find_object(None, base + st['burst'])
    out.append("burst desc=%s has PieceBallShow=%s" % (b.get_editor_property('description'), 'PieceBallShow' in b.get_editor_property('code')))
    names = [str(x.get_editor_property('input_name')) for x in b.get_editor_property('inputs')]
    ins = mel.get_inputs_for_material_expression(m, b)
    out.append("burst inputs: %s" % [(n, i.get_name() if i else None) for n, i in zip(names, ins)])
    tr = unreal.find_object(None, base + 'MaterialExpressionTransform_0')
    out.append("transform_0 inputs: %s" % [i.get_name() if i else None for i in mel.get_inputs_for_material_expression(m, tr)])
    o = unreal.find_object(None, base + st['offset'])
    names = [str(x.get_editor_property('input_name')) for x in o.get_editor_property('inputs')]
    out.append("offset inputs: %s" % [(n, i.get_name() if i else None) for n, i in zip(names, mel.get_inputs_for_material_expression(m, o))])
    w = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    out.append("WPO <- %s" % (w.get_name() if w else None))
    for n in ['PieceShow', 'PieceBallShow', 'PieceSizeMax']:
        out.append("%s default=%s" % (n, mel.get_material_default_scalar_parameter_value(m, n)))
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label().startswith('Cloner'):
            for c in a.get_components_by_class(unreal.NiagaraComponent):
                out.append("%s niagara=%s asset=%s" % (a.get_actor_label(), c.get_name(), c.get_asset().get_path_name() if c.get_asset() else None))
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                try:
                    out.append("  %s mats=%s" % (c.get_name(), [(x.get_path_name(), x.get_base_material().get_path_name()) for x in c.get_materials() if x]))
                except Exception as ex:
                    out.append("  %s err %s" % (c.get_name(), ex))
            for ch in a.get_attached_actors():
                for c in ch.get_components_by_class(unreal.StaticMeshComponent):
                    out.append("  child %s mesh=%s mats=%s" % (ch.get_actor_label(), c.static_mesh.get_name() if c.static_mesh else None, [(x.get_name(), x.get_base_material().get_path_name()) for x in c.get_materials() if x]))
                    break
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
