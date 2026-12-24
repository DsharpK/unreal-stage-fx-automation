import unreal, traceback
LOG = r"<WORK_DIR>\led_bounds_fix.log"
out = []
EXT = 20000.0      # mesh units; instances are scaled down, see global scale below
ZB = 900.0         # system fixed bounds half height (cm)
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    for p in eal.list_assets('/Game/04_FX/LEDball', recursive=True):
        ap = p.split('.')[0]
        m = unreal.load_asset(ap)
        if isinstance(m, unreal.StaticMesh) and m.get_name().startswith('SM_LEDShard'):
            dst = '/Game/_backup_1128/%s_bak_bounds' % m.get_name()
            if not eal.does_asset_exist(dst):
                eal.duplicate_asset(ap, dst); eal.save_asset(dst)
            m.modify()
            m.set_editor_property('positive_bounds_extension', unreal.Vector(EXT, EXT, EXT))
            m.set_editor_property('negative_bounds_extension', unreal.Vector(EXT, EXT, EXT))
            try: m.post_edit_change()
            except Exception as ex: out.append("post_edit_change: %s" % str(ex)[:80])
            b = m.get_bounds()
            out.append("%s bounds ext now (%.0f,%.0f,%.0f) r=%.0f save=%s" % (m.get_name(), b.box_extent.x, b.box_extent.y, b.box_extent.z, b.sphere_radius, eal.save_asset(ap, only_if_is_dirty=False)))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() != 'CEClonerComponent': continue
            a.modify(); c.modify()
            sysa = c.get_asset()
            sysa.modify()
            sysa.set_editor_property('fixed_bounds', unreal.Box(unreal.Vector(-50000, -50000, -ZB), unreal.Vector(50000, 50000, ZB)))
            c.set_editor_property('bounds_scale', 10.0)
            o, e = a.get_actor_bounds(False)
            out.append("%s global_scale=%s fixed=%s bounds_scale=%s actor ext z=%.0f" % (a.get_actor_label(), c.get_global_scale(), sysa.get_editor_property('fixed_bounds').max.z, c.get_editor_property('bounds_scale'), e.z))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
