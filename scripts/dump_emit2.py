import unreal, traceback, json
OUT = r"<WORK_DIR>\dump_emit2.json"
res = {}
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    out = []
    for a in acts:
        cn = a.get_class().get_name()
        if cn in ('BP_Spark_C', 'BP_JetFire_C', 'BP_FlameBurst_C'):
            lb = a.get_actor_label()
            if cn == 'BP_Spark_C' and lb not in ('BP_Spark 1', 'BP_Spark 5'):
                continue
            d = dict(label=lb, cls=cn, comps=[])
            for c in a.get_components_by_class(unreal.SceneComponent):
                rl = c.get_editor_property('relative_location'); rr = c.get_editor_property('relative_rotation'); rs = c.get_editor_property('relative_scale3d')
                wl = c.get_world_location(); wr = c.get_world_rotation()
                e = dict(cls=c.get_class().get_name(), name=c.get_name(), rl=[rl.x, rl.y, rl.z], rr=[rr.pitch, rr.yaw, rr.roll], rs=[rs.x, rs.y, rs.z],
                         wl=[round(wl.x,1), round(wl.y,1), round(wl.z,1)], wr=[round(wr.pitch,1), round(wr.yaw,1), round(wr.roll,1)])
                if isinstance(c, unreal.StaticMeshComponent):
                    sm = c.static_mesh
                    e['mesh'] = sm.get_path_name() if sm else None
                    if sm:
                        bb = sm.get_bounding_box(); e['mesh_bb'] = [[bb.min.x, bb.min.y, bb.min.z], [bb.max.x, bb.max.y, bb.max.z]]
                    e['visible'] = c.is_visible()
                d['comps'].append(e)
            # trace down to find what is under the actor
            l = a.get_actor_location()
            hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(l.x, l.y, 300), unreal.Vector(l.x, l.y, -300),
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [a], unreal.DrawDebugTrace.NONE, True)
            if hit:
                t = hit.to_tuple()
                d['hit'] = dict(z=round(t[5].z, 2) if hasattr(t[5], 'z') else str(t[5]), actor=str(t[9].get_actor_label()) if t[9] else None)
            out.append(d)
    res['actors'] = out
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w'), default=str, indent=1)
