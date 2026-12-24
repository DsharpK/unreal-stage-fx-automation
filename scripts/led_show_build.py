import unreal, traceback, json, os, sys, importlib
sys.path.insert(0, r"<WORK_DIR>")
import led_show_code as L
importlib.reload(L)
LOG = r"<WORK_DIR>\led_show_build.log"
STATE = r"<WORK_DIR>\led_show_nodes.json"
out = []
try:
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    for src, dst in [(L.MAT, '/Game/_backup_1128/M_LEDBall_bak_v6'), (L.MPC, '/Game/_backup_1128/MPC_LEDBall_bak_v3')]:
        if not eal.does_asset_exist(dst):
            out.append("backup %s -> %s" % (src, bool(eal.duplicate_asset(src, dst))))
            eal.save_asset(dst)

    # ---- MPC parameters ----
    mpc = unreal.load_asset(L.MPC)
    sc = [p for p in mpc.get_editor_property('scalar_parameters') if str(p.get_editor_property('parameter_name')) not in L.MPC_REMOVE]
    vc = list(mpc.get_editor_property('vector_parameters'))
    by_s = {str(p.get_editor_property('parameter_name')): p for p in sc}
    by_v = {str(p.get_editor_property('parameter_name')): p for p in vc}
    for n, d in L.MPC_SCALARS:
        if n in by_s:
            by_s[n].set_editor_property('default_value', d)
        else:
            p = unreal.CollectionScalarParameter()
            p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', d)
            sc.append(p)
    for n, d in L.MPC_VECTORS:
        if n in by_v:
            by_v[n].set_editor_property('default_value', unreal.LinearColor(*d))
        else:
            p = unreal.CollectionVectorParameter()
            p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', unreal.LinearColor(*d))
            vc.append(p)
    mpc.modify()
    mpc.set_editor_property('scalar_parameters', sc)
    mpc.set_editor_property('vector_parameters', vc)
    t = unreal.AssetExportTask(); t.object = mpc; t.filename = r'<WORK_DIR>\MPC_LEDBall.t3d'; t.automated = True; t.prompt = False; t.replace_identical = True
    unreal.Exporter.run_asset_export_task(t)
    eal.save_asset(L.MPC, only_if_is_dirty=False)

    # ---- material ----
    m = unreal.load_asset(L.MAT)
    base = L.MAT + '.' + L.MAT.split('/')[-1] + ':'
    def find(n):
        return unreal.find_object(None, base + n)
    if os.path.exists(STATE):
        for n in json.load(open(STATE)):
            e = find(n)
            if e:
                mel.delete_material_expression(m, e)
        out.append("removed previous show nodes")
    created = []
    def mk(cls, x, y):
        e = mel.create_material_expression(m, cls, x, y)
        created.append(e.get_name())
        return e
    def conn(a, b, pin, aout=''):
        ok = mel.connect_material_expressions(a, aout, b, pin)
        if not ok:
            out.append("connect FAILED: %s -> %s.%s" % (a.get_name(), b.get_name(), pin))
        return ok
    X0, Y0 = -2600, 1400
    src = {}
    y = Y0
    for n in sorted([n for n, _ in L.MPC_SCALARS] + [n for n, _ in L.MPC_VECTORS]):
        e = mk(unreal.MaterialExpressionCollectionParameter, X0, y); y += 90
        e.set_editor_property('collection', mpc)
        e.set_editor_property('parameter_name', n)
        src[n] = e
    y = Y0
    for n, d, g in L.MAT_SCALARS:
        e = mk(unreal.MaterialExpressionScalarParameter, X0 + 350, y); y += 90
        e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', d); e.set_editor_property('group', g)
        src[n] = e
    zero = mk(unreal.MaterialExpressionConstant3Vector, X0 + 700, Y0)
    zero.set_editor_property('constant', unreal.LinearColor(0, 0, 0, 0))
    piv = mk(unreal.MaterialExpressionTransformPosition, X0 + 900, Y0)
    piv.set_editor_property('transform_source_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    piv.set_editor_property('transform_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    conn(zero, piv, '')
    src['Piv'] = piv
    wp = mk(unreal.MaterialExpressionWorldPosition, X0 + 900, Y0 + 200)
    wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    src['WP'] = wp
    for k, n in L.BURST_SRC.items():
        e = find(n)
        if e is None:
            raise RuntimeError("missing existing node " + n)
        src.setdefault(k, e)
    src['N'] = mk(unreal.MaterialExpressionVertexNormalWS, X0 + 900, Y0 + 400)
    src['V'] = mk(unreal.MaterialExpressionCameraVectorWS, X0 + 900, Y0 + 500)

    def custom(desc, code, inputs, x, yy):
        c = mk(unreal.MaterialExpressionCustom, x, yy)
        c.set_editor_property('description', desc)
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ins = []
        for n in inputs:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        c.set_editor_property('inputs', ins)
        c.set_editor_property('code', code.strip())
        for n in inputs:
            conn(src[n], c, n)
        return c
    # WPO = Transform(burst, instance->world) + show offset
    cburst = custom('LEDBallBurst2', L.BURST_CODE, L.BURST_INPUTS, X0 + 1300, Y0 - 900)
    tr0 = find('MaterialExpressionTransform_0')
    out.append("burst2 -> transform: %s" % conn(cburst, tr0, ''))
    cpiece = custom('LEDPieceCentre', L.PIECE_CODE, L.PIECE_INPUTS, X0 + 1300, Y0 - 500)
    pcw = mk(unreal.MaterialExpressionTransformPosition, X0 + 1600, Y0 - 500)
    pcw.set_editor_property('transform_source_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    pcw.set_editor_property('transform_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    conn(cpiece, pcw, '')
    src['PC'] = pcw; src['BurstW'] = tr0
    src['Cam'] = mk(unreal.MaterialExpressionCameraPositionWS, X0 + 900, Y0 + 600)
    coff = custom('LEDShowOffset', L.OFFSET_CODE, L.OFFSET_INPUTS, X0 + 1900, Y0)
    out.append("wpo prop: %s" % mel.connect_material_property(coff, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))

    # colour / level are per-vertex, the look is per-pixel
    ccol = custom('LEDShowColor', L.COLOR_CODE, L.COLOR_INPUTS, X0 + 1300, Y0 + 1700)
    clvl = custom('LEDShowLevel', L.LEVEL_CODE, L.LEVEL_INPUTS, X0 + 1300, Y0 + 2100)
    vic = mk(unreal.MaterialExpressionVertexInterpolator, X0 + 1700, Y0 + 1700); conn(ccol, vic, '')
    vil = mk(unreal.MaterialExpressionVertexInterpolator, X0 + 1700, Y0 + 2100); conn(clvl, vil, '')
    src['Col'] = vic; src['Lvl'] = vil
    clook = custom('LEDBallLook', L.LOOK_CODE, L.LOOK_INPUTS, X0 + 2000, Y0 + 1700)
    pc = find('MaterialExpressionParticleColor_0')
    mul = mk(unreal.MaterialExpressionMultiply, X0 + 2300, Y0 + 1700)
    conn(pc, mul, 'A'); conn(clook, mul, 'B')
    # shadow copies emit nothing (their instance is unlit + masked)
    oms = mk(unreal.MaterialExpressionOneMinus, X0 + 2300, Y0 + 1500); conn(src['ShadowMode'], oms, '')
    mul2 = mk(unreal.MaterialExpressionMultiply, X0 + 2550, Y0 + 1700)
    conn(mul, mul2, 'A'); conn(oms, mul2, 'B')
    out.append("emis prop: %s" % mel.connect_material_property(mul2, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    # the shadow instances are translucent (a dithered mask left trails under temporal AA); opacity is ignored by the opaque base
    out.append("opacity prop: %s" % mel.connect_material_property(src['ShadowOpacity'], '', unreal.MaterialProperty.MP_OPACITY))
    bc = custom('LEDBallBody', L.BODY_CODE, L.BODY_INPUTS, X0 + 2300, Y0 + 2000)
    out.append("basecolor prop: %s" % mel.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR))
    rough = find('MaterialExpressionScalarParameter_9')
    if rough:
        rough.set_editor_property('default_value', 0.15)

    json.dump(created, open(STATE, 'w'))
    json.dump(dict(offset=coff.get_name(), color=ccol.get_name(), level=clvl.get_name(), look=clook.get_name(), burst=cburst.get_name(), body=bc.get_name(), piece=cpiece.get_name()), open(STATE.replace('nodes', 'custom'), 'w'))
    mel.recompile_material(m)
    out.append("created %d nodes, n_expr=%d" % (len(created), mel.get_num_material_expressions(m)))
    eal.save_asset(L.MAT, only_if_is_dirty=False)
    out.append("saved")
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
