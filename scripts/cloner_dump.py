import unreal, traceback
LOG = r"<WORK_DIR>\cloner_dump.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); W = ues.get_editor_world() or ues.get_game_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
        out.append('A ' + a.get_actor_label() + ' ' + a.get_class().get_name()) if 'loner' in a.get_class().get_name() else None
        if a.get_class().get_name() == 'CEClonerActor' and len([x for x in out if x.startswith('asset')]) == 0:
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                if c.get_class().get_name() != 'CEClonerComponent': continue
                out.append("class chain: %s" % [k.__name__ for k in type(c).__mro__][:8])
                sysa = c.get_asset() if hasattr(c, 'get_asset') else None
                out.append("asset: %s" % (sysa.get_path_name() if sysa else None))
                for pn in sorted(set(dir(c))):
                    if pn.startswith('_') or callable(getattr(type(c), pn, None)): continue
                    try:
                        v = c.get_editor_property(pn)
                        s = str(v)
                        if len(s) < 140 and any(w in pn.lower() for w in ('cull','bound','shadow','render','visib','mesh','sort','tick','pause','scal','warm','auto','seed','enabled','lod','distance')): out.append("  %s = %s" % (pn, s))
                    except Exception:
                        pass
                b = c.bounds if hasattr(c, 'bounds') else None
                o, e = a.get_actor_bounds(False)
                out.append("bounds %s %s" % (o, e))
                if sysa:
                    for pn in ['fixed_bounds', 'b_fixed_bounds', 'support_large_world_coordinates', 'effect_type', 'override_scalability_settings', 'b_allow_culling_for_local_players', 'max_pool_size', 'cast_shadow']:
                        try: out.append("  sys.%s = %s" % (pn, sysa.get_editor_property(pn)))
                        except Exception as ex: out.append("  sys.%s ERR" % pn)
    for n in ['SM_LEDShard_t01']:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        for ad in ar.get_all_assets():
            if str(ad.asset_name) == n:
                m = unreal.load_asset(str(ad.package_name))
                ns = m.get_editor_property('nanite_settings')
                out.append("%s nanite=%s bounds=%s tris=%s" % (n, ns.enabled, m.get_bounds().box_extent, m.get_num_triangles(0)))
    for cv in ['Niagara.GPUCulling', 'fx.Niagara.GPUCulling', 'r.RayTracing.Shadows', 'r.Shadow.Virtual.Enable', 'r.RayTracing', 'r.Lumen.HardwareRayTracing', 'fx.Niagara.Mesh.EnableCulling', 'r.AllowOcclusionQueries']:
        try: out.append("%s = %s" % (cv, unreal.SystemLibrary.get_console_variable_string_value(cv)))
        except Exception as ex: out.append("%s ERR %s" % (cv, str(ex)[:50]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
