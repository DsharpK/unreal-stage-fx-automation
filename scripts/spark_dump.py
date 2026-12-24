import unreal, traceback
LOG = r"<WORK_DIR>\spark_dump.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = [a for a in sub.get_all_level_actors() if 'spark' in a.get_actor_label().lower()]
    for a in sorted(acts, key=lambda x: x.get_actor_label()):
        l = a.get_actor_location()
        out.append("ACTOR %s | %s | %s | (%.0f,%.0f,%.0f) | folder=%s" % (a.get_actor_label(), a.get_name(), a.get_class().get_name(), l.x, l.y, l.z, a.get_folder_path()))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    seqs = [str(d.package_name) for d in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/LevelSequence', 'LevelSequence')) if str(d.package_name).startswith('/Game/') and '_backup' not in str(d.package_name)]
    def dump_tracks(owner, ind):
        for t in owner.get_tracks():
            secs = t.get_sections()
            nm = ''
            try: nm = str(t.get_property_name()) + '/' + str(t.get_property_path())
            except Exception: pass
            out.append("%sTRACK %s '%s' %s secs=%d" % (ind, t.get_class().get_name(), t.get_display_name(), nm, len(secs)))
            for s in secs:
                out.append("%s  SEC %s range=%s..%s" % (ind, s.get_class().get_name(), s.get_start_frame() if s.has_start_frame() else None, s.get_end_frame() if s.has_end_frame() else None))
                for ch in s.get_all_channels():
                    try:
                        ks = ch.get_keys()
                        if ks:
                            out.append("%s    CH %s %s n=%d first=%s" % (ind, ch.get_name(), ch.get_class().get_name(), len(ks), [(k.get_time().frame_number.value, k.get_value()) for k in ks[:6]]))
                    except Exception as ex:
                        out.append("%s    CH %s %s (%s)" % (ind, ch.get_name(), ch.get_class().get_name(), str(ex)[:60]))
    for sp in seqs:
        seq = unreal.load_asset(sp)
        hits = []
        def walk(b, ind):
            if 'spark' in str(b.get_display_name()).lower() or 'spark' in b.get_name().lower():
                hits.append((b, ind))
            for c in b.get_child_possessables(): walk(c, ind + '  ')
        for b in seq.get_bindings():
            if not b.get_parent().is_valid(): walk(b, '')
        if not hits: continue
        out.append("=== %s  (%d spark bindings)" % (sp, len(hits)))
        for b, ind in hits:
            out.append("%sBIND '%s' name=%s id=%s parent='%s' cls=%s" % (ind, b.get_display_name(), b.get_name(), b.get_id().to_string(), b.get_parent().get_display_name() if b.get_parent().is_valid() else '', b.get_possessed_object_class().get_name() if b.get_possessed_object_class() else None))
            dump_tracks(b, ind + '  ')
            for c in b.get_child_possessables():
                out.append("%s  CHILD '%s' cls=%s" % (ind, c.get_display_name(), c.get_possessed_object_class().get_name() if c.get_possessed_object_class() else None))
                dump_tracks(c, ind + '    ')
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
