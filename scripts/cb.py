import unreal, traceback
LOG = r"<WORK_DIR>\cb.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() != 'CEClonerComponent': continue
            o, e, r = unreal.SystemLibrary.get_component_bounds(c)
            sysa = c.get_asset()
            fb = sysa.get_editor_property('fixed_bounds')
            out.append("%s comp bounds origin=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f) r=%.0f | fixed z=%.0f..%.0f | bounds_scale=%s | sys=%s" % (a.get_actor_label(), o.x, o.y, o.z, e.x, e.y, e.z, r, fb.min.z, fb.max.z, c.get_editor_property('bounds_scale'), sysa.get_name()))
            for pn in ['override_system_fixed_bounds', 'system_fixed_bounds', 'allow_scalability', 'force_solo', 'max_time_before_force_update_transform', 'cull_distance', 'cached_max_draw_distance']:
                try: out.append("   %s = %s" % (pn, str(c.get_editor_property(pn))[:150]))
                except Exception as ex: out.append("   %s ERR" % pn)
            try:
                out.append("   get_system_fixed_bounds = %s" % c.get_system_fixed_bounds())
            except Exception as ex: out.append("   gsfb ERR %s" % str(ex)[:60])
            break
        break
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
