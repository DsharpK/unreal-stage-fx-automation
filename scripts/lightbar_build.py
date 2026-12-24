import unreal, traceback
LOG = r"<WORK_DIR>\lightbar_build.log"
out = []
INTENSITY = 80.0     # candela per light (3 lights per bar)
FOLDER = 'StageLightBar'
MATDIR = '/Game/04_FX/stageLight'
BARS = [('L', -232.0), ('R', 228.0)]
Y0, Y1 = -849.0, 951.0      # truss run (back to front)
Z_BAR = 600.0               # just under the truss (truss bottom is 606)
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    dst = '/Game/_backup_1128/LV_workSpace_v01_bak_lightBar'
    if not eal.does_asset_exist(dst):
        out.append("backup level -> %s" % bool(eal.duplicate_asset('/Game/01_LEVEL/LV_workSpace_v01', dst))); eal.save_asset(dst)
    mp = MATDIR + '/M_lightBar'
    if not eal.does_asset_exist(mp):
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_lightBar', MATDIR, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
        col.set_editor_property('parameter_name', 'Color'); col.set_editor_property('default_value', unreal.LinearColor(1, 1, 1, 1))
        it = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 250)
        it.set_editor_property('parameter_name', 'Intensity'); it.set_editor_property('default_value', 15.0)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100)
        mel.connect_material_expressions(col, '', mul, 'A'); mel.connect_material_expressions(it, '', mul, 'B')
        mel.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m); eal.save_asset(mp)
        out.append("material created")
    m = unreal.load_asset(mp)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if str(a.get_folder_path()) == FOLDER:
            sub.destroy_actor(a)
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    ymid = (Y0 + Y1) / 2; ln = Y1 - Y0; seg = ln / 3
    for tag, x in BARS:
        bar = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, ymid, Z_BAR))
        bar.set_actor_label('LightBar_%s' % tag); bar.set_folder_path(FOLDER)
        c = bar.static_mesh_component
        c.set_static_mesh(cube); c.set_material(0, m)
        c.set_editor_property('cast_shadow', False)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        bar.set_actor_scale3d(unreal.Vector(0.14, ln / 100.0, 0.05))
        for i in range(3):
            y = Y0 + seg * (i + 0.5)
            l = sub.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, Z_BAR - 6), unreal.Rotator(roll=0, pitch=-90, yaw=0))
            l.set_actor_label('LightBar_%s_light%d' % (tag, i + 1)); l.set_folder_path(FOLDER)
            lc = l.light_component
            lc.set_mobility(unreal.ComponentMobility.MOVABLE)
            lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
            lc.set_intensity(INTENSITY)
            lc.set_light_color(unreal.LinearColor(1, 1, 1, 1))
            lc.set_source_width(seg); lc.set_source_height(12.0)
            lc.set_barn_door_angle(88.0); lc.set_barn_door_length(0.0)
            lc.set_attenuation_radius(2500.0)
            lc.set_cast_shadows(True)
            l.attach_to_actor(bar, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            f = lc.get_forward_vector()
            out.append("%s loc=%s fwd=(%.2f,%.2f,%.2f) int=%s w=%s" % (l.get_actor_label(), l.get_actor_location(), f.x, f.y, f.z, lc.intensity, lc.source_width))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
