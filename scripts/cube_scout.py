import unreal, traceback
LOG = r"<WORK_DIR>\cube_scout.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    for a in acts:
        lb = a.get_actor_label()
        if 'Drape' in lb or 'Fireworks_Patch' in lb or 'Camera' in a.get_class().get_name() or 'CineCamera' in a.get_class().get_name():
            o, e = a.get_actor_bounds(False)
            l = a.get_actor_location(); r = a.get_actor_rotation()
            out.append("KEY %s | %s | loc(%.0f,%.0f,%.0f) rot(p%.0f y%.0f r%.0f) | bounds o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) | %s" % (lb, a.get_class().get_name(), l.x, l.y, l.z, r.pitch, r.yaw, r.roll, o.x, o.y, o.z, e.x, e.y, e.z, a.get_folder_path()))
    out.append("--- actors overlapping x[-1600,1600] y[-1450,-950]")
    for a in acts:
        o, e = a.get_actor_bounds(False)
        if e.x <= 0 and e.y <= 0: continue
        if o.y - e.y < -950 and o.y + e.y > -1450 and o.x - e.x < 1600 and o.x + e.x > -1600:
            out.append("%s | %s | o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) | hidden=%s | %s" % (a.get_actor_label(), a.get_class().get_name(), o.x, o.y, o.z, e.x, e.y, e.z, a.is_hidden_ed(), a.get_folder_path()))
    # line traces for floor height in the zone
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out.append("--- floor traces (down from z=3000)")
    for x in (-900, -600, -300, 0, 300, 600, 900):
        row = []
        for y in (-1050, -1150, -1250):
            h = unreal.SystemLibrary.line_trace_single(W, unreal.Vector(x, y, 3000), unreal.Vector(x, y, -1000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
            if h:
                t = h.to_tuple()
                row.append("y%d: z=%.0f %s" % (y, t[4].z, t[9].get_actor_label() if t[9] else None))
            else: row.append("y%d: none" % y)
        out.append("x%d  %s" % (x, " | ".join(row)))
    out.append("--- MPC assets")
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for d in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'MaterialParameterCollection')):
        if str(d.package_name).startswith('/Game/') : out.append(str(d.package_name))
    seq = unreal.load_asset('/Game/02_Seq/LS_stage')
    out.append("--- LS_stage root tracks")
    for t in seq.get_tracks():
        extra = ''
        try: extra = t.get_editor_property('mpc').get_path_name()
        except Exception: pass
        out.append("%s '%s' secs=%d %s" % (t.get_class().get_name(), t.get_display_name(), len(t.get_sections()), extra))
    out.append("tick res %s display %s" % (seq.get_tick_resolution().numerator, seq.get_display_rate().numerator))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
