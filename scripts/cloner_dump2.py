import unreal, traceback
LOG = r"<WORK_DIR>\cloner_dump2.log"
out = []
try:
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    W = ues.get_editor_world()
    out.append("editor world: %s" % (W.get_path_name() if W else None))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    first = True
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() != 'CEClonerActor': continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_class().get_name() != 'CEClonerComponent': continue
            sysa = c.get_asset()
            o, e = a.get_actor_bounds(False)
            out.append("%s asset=%s actor_bounds ext=(%.0f,%.0f,%.0f) fixed=%s scale=%s" % (a.get_actor_label(), sysa.get_path_name() if sysa else None, e.x, e.y, e.z, sysa.get_editor_property('fixed_bounds') if sysa else None, a.get_actor_scale3d()))
            if first:
                first = False
                names = [pn for pn in sorted(set(dir(c))) if not pn.startswith('_') and not callable(getattr(type(c), pn, None))]
                own = [pn for pn in names if pn not in dir(unreal.NiagaraComponent)]
                out.append("own props: %s" % own)
                for pn in own:
                    try: out.append("  %s = %s" % (pn, str(c.get_editor_property(pn))[:200]))
                    except Exception as ex: out.append("  %s ERR" % pn)
                out.append("own methods: %s" % [m for m in dir(c) if not m.startswith('_') and m not in dir(unreal.NiagaraComponent) and callable(getattr(type(c), m, None))])
    eal = unreal.EditorAssetLibrary
    for p in eal.list_assets('/Game/04_FX/LEDball', recursive=True):
        m = unreal.load_asset(p.split('.')[0])
        if isinstance(m, unreal.StaticMesh):
            b = m.get_bounds()
            out.append("%s ext=(%.0f,%.0f,%.0f) pos_ext=%s neg_ext=%s" % (m.get_name(), b.box_extent.x, b.box_extent.y, b.box_extent.z, m.get_editor_property('positive_bounds_extension'), m.get_editor_property('negative_bounds_extension')))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
