import unreal, traceback, collections
LOG = r"<WORK_DIR>\ring_chk2.log"
out = []
try:
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ring = {a.get_actor_label(): a for a in sub.get_all_level_actors() if a.get_class().get_name() == 'BP_RingFire_C'}
    cdo = unreal.get_default_object(list(ring.values())[0].get_class())
    props = collections.OrderedDict()
    seqs = ['/Game/02_Seq/LS_stage']
    seq = unreal.load_asset(seqs[0])
    for t in seq.get_tracks():
        if isinstance(t, unreal.MovieSceneSubTrack):
            for s in t.get_sections():
                ss = s.get_sequence()
                if ss: seqs.append(ss.get_path_name().split('.')[0])
    out.append("sequences: %s" % seqs)
    first = {}
    for sp in seqs:
        sq = unreal.load_asset(sp)
        n = 0
        for b in sq.get_bindings():
            nm = str(b.get_display_name())
            if 'RingFire' not in nm and not (b.get_parent().is_valid() and 'RingFire' in str(b.get_parent().get_display_name())): continue
            n += 1
            for t in b.get_tracks():
                try: pn = str(t.get_property_name())
                except Exception: pn = t.get_class().get_name()
                props.setdefault(pn, t.get_class().get_name())
                for s in t.get_sections():
                    for c in s.get_all_channels():
                        ks = c.get_keys()
                        if ks:
                            k0 = (ks[0].get_time(DU).frame_number.value, ks[0].get_value())
                            first.setdefault(pn, collections.Counter())[repr(k0)] += 1
        out.append("%s: ring bindings %d" % (sp, n))
    out.append("animated props: %s" % dict(props))
    for pn, c in first.items(): out.append("  first key of %s: %s" % (pn, dict(c.most_common(5))))
    for pn in props:
        try:
            d = cdo.get_editor_property(pn)
        except Exception as ex:
            out.append("  %s: cannot read (%s)" % (pn, str(ex)[:60])); continue
        vals = collections.defaultdict(list)
        for lb, a in ring.items(): vals[repr(a.get_editor_property(pn))].append(lb)
        out.append("  %s default=%r" % (pn, d))
        for v, ls in vals.items(): out.append("      %s x%d %s" % (v, len(ls), sorted(ls)[:26] if len(ls) < 25 else ''))
    # niagara / particle components state
    a = ring.get('RingFireN_slot07') or list(ring.values())[0]
    for c in a.get_components_by_class(unreal.ActorComponent):
        extra = ''
        for p in ('auto_activate', 'visible', 'hidden_in_game'):
            try: extra += " %s=%s" % (p, c.get_editor_property(p))
            except Exception: pass
        out.append("comp %s %s%s" % (c.get_name(), c.get_class().get_name(), extra))
    vis = collections.Counter()
    for lb, a in ring.items():
        for c in a.get_components_by_class(unreal.SceneComponent):
            if c.get_class().get_name() in ('NiagaraComponent', 'StaticMeshComponent', 'ParticleSystemComponent'):
                vis[(c.get_name(), c.get_editor_property('visible'), c.get_editor_property('auto_activate') if hasattr(c, 'auto_activate') else None)] += 1
    out.append("component states: %s" % dict(vis))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
