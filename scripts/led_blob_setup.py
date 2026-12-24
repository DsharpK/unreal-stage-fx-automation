import unreal, traceback
LOG = r"<WORK_DIR>\led_blob_setup.log"
out = []
DIR = '/Game/04_FX/LEDball'
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    dst = '/Game/_backup_1128/LV_workSpace_v01_bak_blobShadow'
    if not eal.does_asset_exist(dst):
        out.append("backup level -> %s" % bool(eal.duplicate_asset('/Game/01_LEVEL/LV_workSpace_v01', dst))); eal.save_asset(dst)
    # ---- shadow material instances (children of A / B so the burst flight parameters match)
    mis = {}
    for k in 'AB':
        p = '%s/MI_LEDBall_Shadow_%s' % (DIR, k)
        if not eal.does_asset_exist(p):
            f = unreal.MaterialInstanceConstantFactoryNew()
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_LEDBall_Shadow_%s' % k, DIR, unreal.MaterialInstanceConstant, f)
        mi = unreal.load_asset(p)
        mel.set_material_instance_parent(mi, unreal.load_asset('%s/MI_LEDBall_%s' % (DIR, k)))
        mel.set_material_instance_scalar_parameter_value(mi, 'ShadowMode', 1.0)
        o = mi.get_editor_property('base_property_overrides')
        o.set_editor_property('override_blend_mode', True); o.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
        o.set_editor_property('override_shading_model', True); o.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        o.set_editor_property('override_opacity_mask_clip_value', True); o.set_editor_property('opacity_mask_clip_value', 0.5)
        mi.set_editor_property('base_property_overrides', o)
        mel.update_material_instance(mi)
        eal.save_asset(p, only_if_is_dirty=False)
        mis['MI_LEDBall_%s' % k] = mi
        out.append("%s parent=%s blend=%s" % (mi.get_name(), mi.get_editor_property('parent').get_name(), mi.get_editor_property('base_property_overrides').get_editor_property('blend_mode')))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    # ---- undo the shadow-map setup
    def chan(c, on1):
        lc = c.get_editor_property('lighting_channels'); lc.set_editor_property('channel1', on1); c.set_editor_property('lighting_channels', lc)
    for a in acts:
        lb = a.get_actor_label()
        if lb == 'LEDShadow_Spot':
            sub.destroy_actor(a); out.append("removed LEDShadow_Spot")
        elif lb == 'MainStage':
            a.modify(); chan(a.static_mesh_component, False)
        elif isinstance(a, unreal.StaticMeshActor) and lb.startswith('SM_Truss'):
            l = a.get_actor_location()
            if abs(abs(l.x) - 230) < 5 and abs(l.z - 607) < 5:
                a.modify(); a.static_mesh_component.set_cast_shadow(True)
        elif lb.endswith('_Shadow') and a.get_class().get_name() in ('CEClonerActor', 'StaticMeshActor'):
            pass
    # remove earlier shadow copies
    for a in sub.get_all_level_actors():
        if str(a.get_folder_path()).startswith('KineticStageLEDball/Shadow'):
            sub.destroy_actor(a)
    # ---- duplicate each cloner with its mesh actors
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() == 'CEClonerComponent':
                a.modify(); chan(c, False)
        kids = a.get_attached_actors()
        group = [a] + list(kids)
        dup = sub.duplicate_actors(group)
        out.append("%s: %d kids -> dup %d" % (a.get_actor_label(), len(kids), len(dup)))
        nc = None
        for d in dup:
            if d.get_class().get_name() == 'CEClonerActor': nc = d
        for d in dup:
            if d is nc:
                d.set_actor_label(a.get_actor_label() + '_Shadow')
                d.set_folder_path('KineticStageLEDball/Shadow')
                for c in d.get_components_by_class(unreal.PrimitiveComponent):
                    if c.get_class().get_name() == 'CEClonerComponent':
                        c.set_editor_property('cast_shadow', False)
                        out.append("   cloner dup meshes=%s" % c.get_mesh_count())
            else:
                smc = d.static_mesh_component
                old = smc.get_material(0)
                new = mis.get(old.get_name() if old else '', None)
                if new: smc.set_material(0, new)
                smc.set_cast_shadow(False)
                p = d.get_attach_parent_actor()
                if p is not nc:
                    d.attach_to_actor(nc, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
                d.set_folder_path('KineticStageLEDball/Shadow')
        if nc:
            out.append("   %s kids=%s mats=%s" % (nc.get_actor_label(), len(nc.get_attached_actors()), sorted(set(k.static_mesh_component.get_material(0).get_name() for k in nc.get_attached_actors() if isinstance(k, unreal.StaticMeshActor)))))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
