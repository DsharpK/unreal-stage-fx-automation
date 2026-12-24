import unreal, traceback, json
LOG = r"<WORK_DIR>\round9_apply.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    import sys, importlib
    sys.path.insert(0, r"<WORK_DIR>")
    import led_show_code as L
    importlib.reload(L)
    mel = unreal.MaterialEditingLibrary
    eal = unreal.EditorAssetLibrary
    m = unreal.load_asset(L.MAT)
    base = L.MAT + '.' + L.MAT.split('/')[-1] + ':'
    st = json.load(open(r"<WORK_DIR>\led_show_custom.json"))
    unreal.find_object(None, base + st['offset']).set_editor_property('code', L.OFFSET_CODE.strip())
    want = {n: d for n, d, g in L.MAT_SCALARS}
    for nm in json.load(open(r"<WORK_DIR>\led_show_nodes.json")):
        e = unreal.find_object(None, base + nm)
        if isinstance(e, unreal.MaterialExpressionScalarParameter):
            pn = str(e.get_editor_property('parameter_name'))
            if pn in want and abs(e.get_editor_property('default_value') - want[pn]) > 1e-6:
                e.set_editor_property('default_value', want[pn]); out.append("%s -> %s" % (pn, want[pn]))
    # small moving translucent blobs (the shadow instances) leave trails under temporal AA unless they are responsive
    for pn in ['enable_responsive_aa']:
        try:
            out.append("%s %s -> True" % (pn, m.get_editor_property(pn)))
            m.set_editor_property(pn, True)
        except Exception as ex:
            out.append("%s ERR %s" % (pn, str(ex)[:100]))
    mel.recompile_material(m)
    out.append("saved %s" % eal.save_asset(L.MAT, only_if_is_dirty=False))
    for k in 'AB':
        mi = unreal.load_asset('/Game/04_FX/LEDball/MI_LEDBall_Shadow_%s' % k)
        mel.update_material_instance(mi)
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(W, 'r.CullInstances 0')
    out.append("r.CullInstances = %s" % unreal.SystemLibrary.get_console_variable_string_value('r.CullInstances'))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
