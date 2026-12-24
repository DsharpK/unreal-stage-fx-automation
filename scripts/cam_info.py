import unreal, traceback
LOG = r"<WORK_DIR>\cam_info.log"
out = []
try:
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        cn = a.get_class().get_name()
        if 'Camera' in cn or 'Camera' in a.get_actor_label():
            l = a.get_actor_location(); r = a.get_actor_rotation()
            fov = ''
            c = a.get_component_by_class(unreal.CineCameraComponent)
            if c:
                fov = 'fov=%.2f focal=%.1f' % (c.get_horizontal_field_of_view(), c.current_focal_length)
            out.append("%s | %s | (%.1f, %.1f, %.1f) pitch %.2f yaw %.2f roll %.2f %s" % (a.get_actor_label(), cn, l.x, l.y, l.z, r.pitch, r.yaw, r.roll, fov))
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ls = unreal.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
    out.append("current seq %s" % ls.get_path_name())
    for b in ls.get_bindings():
        if 'CineCamera' in str(b.get_display_name()):
            for bo in unreal.SequencerTools.get_bound_objects(world, ls, [b], ls.get_playback_range()):
                for o in bo.bound_objects:
                    l = o.get_actor_location(); r = o.get_actor_rotation()
                    cs = o.get_components_by_class(unreal.CameraComponent)
                    out.append("BOUND %s cls %s (%.1f, %.1f, %.1f) pitch %.2f yaw %.2f roll %.2f comps %s fov %s" % (o.get_name(), o.get_class().get_name(), l.x, l.y, l.z, r.pitch, r.yaw, r.roll, [x.get_class().get_name() for x in cs], [x.get_editor_property('field_of_view') for x in cs]))
            for t in b.get_tracks():
                for s2 in t.get_sections():
                    for ch in s2.get_all_channels():
                        ks = [(k.get_time().frame_number.value, round(k.get_value(), 2)) for k in ch.get_keys()]
                        if ks: out.append("  %s %s %s" % (t.get_display_name(), ch.get_editor_property('channel_name'), ks[:12]))
    l, r = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_level_viewport_camera_info()
    out.append("viewport (%.1f, %.1f, %.1f) pitch %.2f yaw %.2f" % (l.x, l.y, l.z, r.pitch, r.yaw))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
