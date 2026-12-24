import unreal, traceback
LOG = r"<WORK_DIR>\cleanup_bounds.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    # experiments that turned out not to be the fix: undo them
    for p in eal.list_assets('/Game/04_FX/LEDball', recursive=True):
        ap = p.split('.')[0]
        m = unreal.load_asset(ap)
        if isinstance(m, unreal.StaticMesh) and m.get_name().startswith('SM_LEDShard'):
            m.modify()
            m.set_editor_property('positive_bounds_extension', unreal.Vector(0, 0, 0))
            m.set_editor_property('negative_bounds_extension', unreal.Vector(0, 0, 0))
            out.append("%s ext=%.0f save=%s" % (m.get_name(), m.get_bounds().box_extent.x, eal.save_asset(ap, only_if_is_dirty=False)))
    m = unreal.load_asset('/Game/04_FX/LEDball/M_LEDBall')
    m.modify(); m.set_editor_property('max_world_position_offset_displacement', 0.0)
    mel.recompile_material(m)
    out.append("material maxWPO=%s save=%s" % (m.get_editor_property('max_world_position_offset_displacement'), eal.save_asset('/Game/04_FX/LEDball/M_LEDBall', only_if_is_dirty=False)))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() != 'CEClonerComponent': continue
            a.modify(); c.modify()
            c.set_editor_property('bounds_scale', 1.0)
            sysa = c.get_asset(); sysa.modify()
            sysa.set_editor_property('fixed_bounds', unreal.Box(unreal.Vector(-50000, -50000, -900), unreal.Vector(50000, 50000, 900)))
            o, e, r = unreal.SystemLibrary.get_component_bounds(c)
            out.append("%s comp ext z=%.0f fixed z=%s" % (a.get_actor_label(), e.z, sysa.get_editor_property('fixed_bounds').max.z))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
