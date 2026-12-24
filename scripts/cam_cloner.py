import unreal, traceback
out = []
try:
    seq = unreal.load_asset('/Game/02_Seq/LS_stage')
    for b in seq.get_spawnables() + seq.get_possessables():
        nm = str(b.get_display_name())
        if 'amera' not in nm:
            continue
        out.append("binding %s" % nm)
        try:
            t = b.get_object_template()
            c = t.get_cine_camera_component()
            fb = c.get_editor_property('filmback')
            out.append(" template focal=%s sensor=%sx%s loc=%s" % (c.get_editor_property('current_focal_length'), fb.sensor_width, fb.sensor_height, t.get_actor_location()))
        except Exception as e:
            out.append(" template: %s" % e)
        for tr in b.get_tracks():
            for s in tr.get_sections():
                for ch in s.get_all_channels():
                    ks = ch.get_keys()
                    if ks:
                        out.append("  %s.%s: %s" % (tr.get_display_name(), ch.get_editor_property('channel_name'), [(k.get_time().frame_number.value, round(k.get_value(), 2)) for k in ks][:12]))
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label().startswith('Cloner'):
            comp = [c for c in a.get_components_by_class(unreal.ActorComponent) if 'Cloner' in c.get_class().get_name()]
            out.append("%s z=%s comps=%s" % (a.get_actor_label(), a.get_actor_location().z, [c.get_class().get_name() for c in comp]))
            for c in comp:
                try:
                    lay = c.get_active_layout()
                    out.append("  layout %s" % lay.get_class().get_name())
                    for p in ['radius', 'height', 'base_count', 'height_count', 'plane', 'rotation', 'scale', 'angle_start', 'angle_ratio']:
                        try: out.append("   %s=%s" % (p, lay.get_editor_property(p)))
                        except Exception as e: pass
                except Exception as e:
                    out.append("  layout: %s" % e)
except Exception:
    out.append(traceback.format_exc())
open(r"<WORK_DIR>\cam_cloner.log", "w", encoding="utf-8").write("\n".join(out))
