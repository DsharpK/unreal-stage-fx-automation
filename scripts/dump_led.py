import unreal, traceback, json
OUT = r"<WORK_DIR>\dump_led.json"
res = {}
def props(o, names):
    d = {}
    for n in names:
        try:
            d[n] = str(o.get_editor_property(n))
        except Exception as e:
            d[n] = 'ERR ' + str(e)[:60]
    return d
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    cl = []
    for a in acts:
        cn = a.get_class().get_name()
        if cn == 'CEClonerActor':
            comp = a.get_component_by_class(unreal.CEClonerComponent)
            d = dict(label=a.get_actor_label(), name=a.get_name(), loc=str(a.get_actor_location()), rot=str(a.get_actor_rotation()), scale=str(a.get_actor_scale3d()))
            d['comp'] = props(comp, ['enabled', 'seed', 'color', 'global_scale', 'global_rotation', 'layout_name', 'tree_update_interval'])
            try:
                d['layout_names'] = [str(x) for x in comp.get_cloner_layout_names()]
            except Exception as e:
                d['layout_names'] = str(e)
            try:
                lay = comp.get_active_layout()
                d['layout_cls'] = lay.get_class().get_name()
                d['layout'] = {p: str(lay.get_editor_property(p)) for p in ['base_count', 'height_count', 'height', 'radius', 'angle_start', 'angle_ratio', 'orient_mesh', 'plane', 'rotation', 'scale'] if hasattr(lay, p)}
            except Exception as e:
                d['layout_err'] = str(e)
            try:
                exts = comp.get_active_extensions()
                d['exts'] = {}
                for x in exts:
                    xn = x.get_class().get_name()
                    pd = {}
                    for p in dir(x):
                        if p.startswith('_') or p.startswith('get_') or p.startswith('set_') or p in ('call_method', 'cast', 'modify', 'rename', 'static_class', 'is_a', 'is_editor_only'):
                            continue
                        try:
                            v = x.get_editor_property(p)
                            pd[p] = str(v)[:200]
                        except Exception:
                            pass
                    d['exts'][xn] = pd
            except Exception as e:
                d['exts_err'] = str(e)
            cl.append(d)
        if 'Effector' in cn:
            cl.append(dict(label=a.get_actor_label(), cls=cn, loc=str(a.get_actor_location())))
    res['cloners'] = cl
    # MPC
    mpc = unreal.load_asset('/Game/04_FX/LEDball/MPC_LEDBall')
    if mpc:
        res['mpc'] = dict(scalars=[(str(p.get_editor_property('parameter_name')), p.get_editor_property('default_value')) for p in mpc.get_editor_property('scalar_parameters')],
                          vectors=[(str(p.get_editor_property('parameter_name')), str(p.get_editor_property('default_value'))) for p in mpc.get_editor_property('vector_parameters')])
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    res['led_assets'] = [(str(a.package_name), str(a.asset_class_path.asset_name)) for a in ar.get_assets_by_path('/Game/04_FX/LEDball', recursive=True)]
    # LS_stage: LED related tracks + beat metronome + audio
    ls = unreal.load_asset('/Game/02_Seq/LS_stage')
    seq = dict(range=[ls.get_playback_start(), ls.get_playback_end()], roots=[], bindings=[])
    def tinfo(t):
        d = dict(name=str(t.get_display_name()), cls=t.get_class().get_name(), sections=[])
        for s in t.get_sections():
            sd = dict(cls=s.get_class().get_name(), start=s.get_start_frame() if s.has_start_frame() else None, end=s.get_end_frame() if s.has_end_frame() else None, ch=[])
            for c in s.get_all_channels():
                try:
                    ks = [(k.get_time().frame_number.value, k.get_value() if not isinstance(k.get_value(), unreal.Object) else str(k.get_value())) for k in c.get_keys()]
                except Exception as e:
                    ks = str(e)[:80]
                if ks:
                    sd['ch'].append(dict(name=str(c.get_editor_property('channel_name')), keys=ks if len(ks) <= 80 else ks[:80]))
            if isinstance(s, unreal.MovieSceneAudioSection):
                sd['sound'] = str(s.get_sound().get_path_name()) if s.get_sound() else None
                sd['start_offset'] = str(s.get_start_offset())
            d['sections'].append(sd)
        return d
    for t in ls.get_tracks():
        seq['roots'].append(tinfo(t))
    for b in ls.get_bindings():
        nm = str(b.get_display_name())
        low = nm.lower()
        if any(k in low for k in ('cloner', 'led', 'metronome', 'beat', 'ball', 'shard', 'effector')):
            seq['bindings'].append(dict(name=nm, tracks=[tinfo(t) for t in b.get_tracks()]))
    seq['all_binding_names'] = sorted({str(b.get_display_name()) for b in ls.get_bindings()})[:400]
    res['LS_stage'] = seq
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w', encoding='utf-8'), default=str, indent=1, ensure_ascii=False)
