import unreal, traceback
LOG = r"<WORK_DIR>\dump3.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    def find(name):
        r = [str(a.package_name) for a in ar.get_all_assets() if str(a.asset_name) == name]
        return r
    for n in ['M_StageFlameHaze', 'BP_StageFlame', 'M_LEDBall']:
        out.append("%s: %s" % (n, find(n)))
    hp = find('M_StageFlameHaze')[0]
    m = unreal.load_asset(hp)
    out.append("haze blend=%s shading=%s two_sided=%s refr=%s" % (m.get_editor_property('blend_mode'), m.get_editor_property('shading_model'), m.get_editor_property('two_sided'), m.get_editor_property('refraction_method') if hasattr(m, 'refraction_method') else '?'))
    out.append("haze scalars: %s" % [(str(n), mel.get_material_default_scalar_parameter_value(m, n)) for n in mel.get_scalar_parameter_names(m)])
    out.append("haze vectors: %s" % [str(n) for n in mel.get_vector_parameter_names(m)])
    out.append("haze textures: %s" % [str(n) for n in mel.get_texture_parameter_names(m)])
    # expressions
    i = 0
    for cls in ['Custom', 'ScalarParameter', 'VectorParameter', 'Time', 'Panner', 'TextureSample', 'TextureSampleParameter2D', 'Multiply', 'Add', 'Constant', 'Noise', 'CollectionParameter', 'WorldPosition', 'Fresnel', 'LinearInterpolate', 'Subtract', 'Saturate', 'SmoothStep', 'Divide', 'TextureCoordinate', 'ComponentMask', 'Power', 'OneMinus', 'Sine', 'Clamp', 'PerInstanceCustomData', 'ObjectPositionWS', 'CameraPositionWS', 'AppendVector', 'Max', 'Min', 'Step']:
        for k in range(0, 40):
            e = unreal.find_object(None, '%s.%s:MaterialExpression%s_%d' % (hp, hp.split('/')[-1], cls, k))
            if e is None: continue
            info = "%s_%d" % (cls, k)
            for pn in ('parameter_name', 'default_value', 'code', 'r', 'const_a', 'const_b', 'texture', 'speed_x', 'speed_y', 'desc'):
                try: info += " %s=%s" % (pn, e.get_editor_property(pn))
                except Exception: pass
            ins = mel.get_inputs_for_material_expression(m, e)
            info += " <- %s" % [x.get_name() if x else None for x in ins]
            out.append("  " + info)
    for prop in ['MP_REFRACTION', 'MP_OPACITY', 'MP_NORMAL', 'MP_EMISSIVE_COLOR', 'MP_BASE_COLOR', 'MP_OPACITY_MASK']:
        try:
            n = mel.get_material_property_input_node(m, getattr(unreal.MaterialProperty, prop))
            out.append("  out %s <- %s" % (prop, n.get_name() if n else None))
        except Exception as ex:
            out.append("  out %s err %s" % (prop, ex))
    # BP
    bp = find('BP_StageFlame')[0]
    cdo = unreal.get_default_object(unreal.load_object(None, bp + '.BP_StageFlame_C'))
    for pn in ['HazeStrength', 'FlameTime', 'Extinguish', 'FlameMaterial']:
        try: out.append("BP default %s = %s" % (pn, cdo.get_editor_property(pn)))
        except Exception as ex: out.append("BP %s: %s" % (pn, str(ex)[:80]))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in sub.get_all_level_actors():
        cn = a.get_class().get_name()
        if cn == 'BP_StageFlame_C' and n < 2:
            n += 1
            for c in a.get_components_by_class(unreal.ActorComponent):
                extra = ''
                if isinstance(c, unreal.StaticMeshComponent):
                    extra = " mesh=%s mats=%s loc=%s scale=%s vis=%s" % (c.static_mesh.get_name() if c.static_mesh else None, [x.get_name() if x else None for x in c.get_materials()], c.get_relative_location() if hasattr(c, 'get_relative_location') else c.get_editor_property('relative_location'), c.get_editor_property('relative_scale3d'), c.is_visible())
                out.append("  %s comp %s (%s)%s" % (a.get_actor_label(), c.get_name(), c.get_class().get_name(), extra))
            out.append("  HazeStrength=%s" % a.get_editor_property('HazeStrength'))
        if cn == 'CEClonerActor':
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                out.append("  %s comp %s (%s) cast=%s vis=%s" % (a.get_actor_label(), c.get_name(), c.get_class().get_name(), c.get_editor_property('cast_shadow'), c.is_visible()))
        if a.get_actor_label().startswith('LEDShard') and a.get_actor_label().endswith('_01_t1'):
            c = a.static_mesh_component
            out.append("  %s cast=%s hidden=%s vis=%s mats=%s mesh=%s" % (a.get_actor_label(), c.get_editor_property('cast_shadow'), a.is_hidden_ed(), c.is_visible(), [x.get_name() for x in c.get_materials()], c.static_mesh.get_name()))
    lm = unreal.load_asset('/Game/04_FX/LEDball/M_LEDBall')
    for pn in ['blend_mode', 'shading_model', 'two_sided', 'cast_dynamic_shadow_as_masked', 'translucency_lighting_mode', 'opacity_mask_clip_value']:
        try: out.append("LED %s = %s" % (pn, lm.get_editor_property(pn)))
        except Exception as ex: out.append("LED %s: %s" % (pn, str(ex)[:60]))
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.Light):
            lc = a.light_component
            out.append("light %s cast=%s int=%s vis=%s mob=%s" % (a.get_actor_label(), lc.cast_shadows, lc.intensity, lc.is_visible(), lc.mobility))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
