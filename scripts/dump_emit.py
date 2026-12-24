import unreal, traceback, json
OUT = r"<WORK_DIR>\dump_emit.json"
res = {}
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    res['world'] = world.get_path_name()
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    res['mesh_assets'] = [str(a.package_name) for a in ar.get_assets_by_path('/Game/03_Mesh', recursive=True)]
    cand = [p for p in res['mesh_assets'] if p.endswith('SM_EmitMachine')]
    if cand:
        sm = unreal.load_asset(cand[0])
        bb = sm.get_bounding_box()
        res['mesh'] = dict(path=cand[0], min=[bb.min.x, bb.min.y, bb.min.z], max=[bb.max.x, bb.max.y, bb.max.z],
                           mats=[str(m.material_interface.get_path_name()) if m.material_interface else None for m in sm.static_materials])
    acts = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        cn = a.get_class().get_name(); lb = a.get_actor_label()
        fp = str(a.get_folder_path())
        low = (cn + lb + fp).lower()
        if any(k in low for k in ('jet', 'burst', 'emit', 'spark', 'floor', 'stage', 'ground')) and 'StageFlame' not in cn:
            l = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d()
            o, e = a.get_actor_bounds(False)
            par = a.get_attach_parent_actor()
            comps = [(c.get_class().get_name(), c.get_name()) for c in a.get_components_by_class(unreal.SceneComponent)][:8]
            acts.append(dict(label=lb, cls=cn, folder=fp, loc=[round(l.x,1), round(l.y,1), round(l.z,1)], rot=[round(r.pitch,1), round(r.yaw,1), round(r.roll,1)],
                             scale=[s.x, s.y, s.z], bo=[round(o.x,1), round(o.y,1), round(o.z,1)], be=[round(e.x,1), round(e.y,1), round(e.z,1)],
                             parent=par.get_actor_label() if par else None, comps=comps))
    res['actors'] = acts
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w'), default=str, indent=0)
