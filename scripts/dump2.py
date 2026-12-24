import unreal, traceback
LOG = r"<WORK_DIR>\dump2.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    NAMES = ['Speed', 'KeepRatio', 'BurstKick', 'Drift', 'RotSpeed', 'PieceResidual', 'UseBurstB']
    m = unreal.load_asset('/Game/04_FX/LEDball/M_LEDBall')
    out.append("M: %s" % [(n, mel.get_material_default_scalar_parameter_value(m, n)) for n in NAMES])
    for p in unreal.EditorAssetLibrary.list_assets('/Game/04_FX/LEDball', recursive=True):
        a = unreal.load_asset(p.split('.')[0])
        if isinstance(a, unreal.MaterialInstanceConstant):
            out.append("%s: %s | overrides %s" % (a.get_name(), [(n, round(mel.get_material_instance_scalar_parameter_value(a, n), 3)) for n in NAMES],
                [(str(s.parameter_info.name), round(s.parameter_value, 3)) for s in a.get_editor_property('scalar_parameter_values')]))
    mpc = unreal.load_asset('/Game/04_FX/LEDball/MPC_LEDBall')
    for t0 in unreal.load_asset('/Game/02_Seq/LS_stage').get_tracks():
        if isinstance(t0, unreal.MovieSceneMaterialParameterCollectionTrack):
            for s0 in t0.get_sections():
                for c0 in s0.get_all_channels():
                    out.append("LS_stage MPC %s: %s" % (c0.get_editor_property('channel_name'), [(k.get_time().frame_number.value, round(k.get_value(), 3)) for k in c0.get_keys()]))
    # T expression chain
    def desc(e, d=0):
        if e is None or d > 5: return
        info = e.get_class().get_name()
        for pn in ('parameter_name', 'const_a', 'const_b', 'r', 'desc'):
            try: info += " %s=%s" % (pn, e.get_editor_property(pn))
            except Exception: pass
        out.append("  " * d + info)
        for inp in mel.get_inputs_for_material_expression(m, e):
            desc(inp, d + 1)
    for e in m.get_editor_property('expressions') if hasattr(m, 'expressions') else []:
        pass
    it = unreal.ObjectIterator() if hasattr(unreal, 'ObjectIterator') else []
    add1 = unreal.find_object(None, '/Game/04_FX/LEDball/M_LEDBall.M_LEDBall:MaterialExpressionAdd_1')
    out.append("T chain:"); desc(add1)
    # level actors
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out.append("---- actors")
    for a in sub.get_all_level_actors():
        cn = a.get_class().get_name()
        lb = a.get_actor_label()
        if lb.startswith(('JetFire', 'EmitMachine', 'FlameBurst', 'Spark')): continue
        o, e = a.get_actor_bounds(False)
        l = a.get_actor_location(); r = a.get_actor_rotation()
        sm = ''
        if isinstance(a, unreal.StaticMeshActor):
            mesh = a.static_mesh_component.static_mesh
            sm = mesh.get_path_name() if mesh else ''
        extra = ''
        if isinstance(a, unreal.Light):
            lc = a.light_component
            extra = " int=%s units=%s vis=%s" % (lc.intensity, getattr(lc, 'intensity_units', ''), lc.is_visible())
        p = a.get_attach_parent_actor()
        out.append("%s | %s | folder=%s | parent=%s | loc=(%.0f,%.0f,%.0f) rot=(%.0f,%.0f,%.0f) | bc=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f) | %s%s" % (
            lb, cn, a.get_folder_path(), p.get_actor_label() if p else None, l.x, l.y, l.z, r.pitch, r.yaw, r.roll, o.x, o.y, o.z, e.x, e.y, e.z, sm, extra))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
