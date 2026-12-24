import unreal, traceback, collections
LOG = r"<WORK_DIR>\ring_chk4.log"
out = []
try:
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    # 1) niagara state of ring fires
    for a in acts:
        if a.get_class().get_name() == 'BP_RingFire_C':
            for c in a.get_components_by_class(unreal.NiagaraComponent):
                out.append("%s niagara auto=%s visible=%s active=%s asset=%s paused=%s" % (a.get_actor_label(), c.get_editor_property('auto_activate'), c.get_editor_property('visible'), c.is_active(), c.get_asset().get_name() if c.get_asset() else None, c.is_paused()))
    # 2) stage flames: which sequences animate them and what the level holds
    sf = [a for a in acts if a.get_class().get_name() == 'BP_StageFlame_C']
    cdo = unreal.get_default_object(sf[0].get_class())
    for sp in ['/Game/02_Seq/LS_stage', '/Game/02_Seq/SQ_test_StageFlame']:
        sq = unreal.load_asset(sp)
        props = collections.Counter(); names = collections.Counter()
        for b in sq.get_bindings():
            oc = b.get_possessed_object_class()
            if oc and 'StageFlame' in oc.get_name():
                names[str(b.get_display_name())[:14]] += 1
                for t in b.get_tracks():
                    try: pn = str(t.get_property_name())
                    except Exception: pn = t.get_class().get_name()
                    ks = [k for s in t.get_sections() for c in s.get_all_channels() for k in c.get_keys()]
                    props[(pn, (ks[0].get_time(DU).frame_number.value, ks[0].get_value()) if ks else None)] += 1
        out.append("%s stageflame bindings=%s tracks=%s" % (sp, dict(names), dict(props)))
    for pn in ('FlameTime', 'Delay', 'Extinguish', 'HazeStrength', 'Flame Time'):
        try:
            d = cdo.get_editor_property(pn)
            vals = collections.Counter(repr(round(a.get_editor_property(pn), 3) if isinstance(a.get_editor_property(pn), float) else a.get_editor_property(pn)) for a in sf)
            out.append("StageFlame %s default=%r instances=%s" % (pn, d, dict(vals.most_common(12))))
        except Exception as ex:
            out.append("StageFlame %s: %s" % (pn, str(ex)[:80]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
