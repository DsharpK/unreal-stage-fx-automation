import unreal, traceback, collections
LOG = r"<WORK_DIR>\ring_chk3.log"
out = []
try:
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ring = {a.get_actor_label(): a for a in sub.get_all_level_actors() if a.get_class().get_name() == 'BP_RingFire_C'}
    sq = unreal.load_asset('/Game/02_Seq/LS_stage')
    shown = 0
    rows = collections.defaultdict(lambda: collections.defaultdict(list))
    for b in sq.get_bindings():
        par = b.get_parent()
        actor_name = str(par.get_display_name()) if par.is_valid() else str(b.get_display_name())
        if 'RingFire' not in actor_name: continue
        a = ring.get(actor_name)
        cls = b.get_possessed_object_class().get_name() if b.get_possessed_object_class() else None
        obj = a
        if par.is_valid() and a:
            obj = None
            for c in a.get_components_by_class(unreal.ActorComponent):
                if c.get_name() == str(b.get_display_name()) or c.get_class().get_name() == cls: obj = c
        if shown < 2:
            out.append("BIND '%s' parent='%s' cls=%s obj=%s tracks=%s" % (b.get_display_name(), par.get_display_name() if par.is_valid() else '', cls, obj.get_name() if obj else None, [str(t.get_display_name()) for t in b.get_tracks()])); shown += 1
        if a is None: out.append("  no actor for %s" % actor_name); continue
        for t in b.get_tracks():
            try: pn = str(t.get_property_name())
            except Exception: continue
            k0 = None
            for s in t.get_sections():
                for c in s.get_all_channels():
                    ks = c.get_keys()
                    if ks: k0 = (ks[0].get_time(DU).frame_number.value, ks[0].get_value(), len(ks))
            try: cur = obj.get_editor_property(pn) if obj else 'NOOBJ'
            except Exception as ex: cur = 'ERR'
            if isinstance(cur, float): cur = round(cur, 4)
            rows[pn][(repr(cur), repr(k0[1]) if k0 else None)].append(actor_name)
    for pn, d in rows.items():
        out.append("== %s  (current level value, first key value) -> actors" % pn)
        for k, ls in d.items(): out.append("    %s x%d %s" % (k, len(ls), sorted(ls) if len(ls) <= 12 else ''))
    a = ring.get('RingFireN_slot07')
    for c in a.get_components_by_class(unreal.ActorComponent):
        out.append("comp %s %s" % (c.get_name(), c.get_class().get_name()))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
