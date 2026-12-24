import unreal, traceback
LOG = r"<WORK_DIR>\round6_apply.log"
out = []
BAR_CD = 8.0
SPOT_CD = 350.0
SPOT_Z = 2000.0
HAZE = 0.007
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # --- haze default
    bp = unreal.load_asset('/Game/04_FX/BP_StageFlame')
    cdo = unreal.get_default_object(bp.generated_class())
    out.append("haze default %s -> %s" % (cdo.get_editor_property('HazeStrength'), HAZE))
    cdo.set_editor_property('HazeStrength', HAZE)
    bp.modify()
    out.append("save BP -> %s" % eal.save_asset('/Game/04_FX/BP_StageFlame', only_if_is_dirty=False))
    vals = {}
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() == 'BP_StageFlame_C':
            v = round(a.get_editor_property('HazeStrength'), 4); vals[v] = vals.get(v, 0) + 1
    out.append("instance HazeStrength values: %s" % vals)
    # --- light bars
    def chan(c, on1):
        lc = c.get_editor_property('lighting_channels')
        lc.set_editor_property('channel0', True); lc.set_editor_property('channel1', on1)
        c.set_editor_property('lighting_channels', lc)
    for a in sub.get_all_level_actors():
        lb = a.get_actor_label()
        if isinstance(a, unreal.RectLight) and lb.startswith('LightBar_'):
            a.modify(); a.light_component.set_intensity(BAR_CD)
        if lb == 'LEDShadow_Spot':
            sub.destroy_actor(a)
        if lb == 'MainStage':
            a.modify(); chan(a.static_mesh_component, True); out.append("MainStage channel1 on")
        if a.get_class().get_name() == 'CEClonerActor':
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                if c.get_class().get_name() == 'CEClonerComponent':
                    a.modify(); chan(c, True); c.set_editor_property('cast_shadow', True)
                    out.append("%s channel1 on" % lb)
    # --- shadow light: lights only channel 1 (stage floor + LED balls), so nothing else blocks or is lit by it
    l = sub.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(0, 0, SPOT_Z), unreal.Rotator(roll=0, pitch=-90, yaw=0))
    l.set_actor_label('LEDShadow_Spot'); l.set_folder_path('StageLightBar')
    c = l.light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    c.set_intensity(SPOT_CD)
    c.set_light_color(unreal.LinearColor(1, 1, 1, 1))
    c.set_outer_cone_angle(17.0); c.set_inner_cone_angle(14.0)
    c.set_attenuation_radius(SPOT_Z + 600.0)
    c.set_source_radius(0.0); c.set_soft_source_radius(0.0); c.set_source_length(0.0)
    c.set_cast_shadows(True)
    lc = c.get_editor_property('lighting_channels')
    lc.set_editor_property('channel0', False); lc.set_editor_property('channel1', True)
    c.set_editor_property('lighting_channels', lc)
    f = c.get_forward_vector()
    out.append("spot fwd=(%.2f,%.2f,%.2f) int=%s ch=%s/%s" % (f.x, f.y, f.z, c.intensity, c.lighting_channels.channel0, c.lighting_channels.channel1))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
