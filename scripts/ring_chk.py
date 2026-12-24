import unreal, traceback, collections
LOG = r"<WORK_DIR>\ring_chk.log"
out = []
try:
    lib = unreal.LevelSequenceEditorBlueprintLibrary
    out.append("open seq: %s" % (lib.get_current_level_sequence().get_name() if lib.get_current_level_sequence() else None))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = [a for a in sub.get_all_level_actors() if any(k in (a.get_actor_label() + a.get_class().get_name() + str(a.get_folder_path())).lower() for k in ('ring', 'flame', 'fire'))]
    bycls = collections.Counter(a.get_class().get_name() for a in acts)
    out.append("classes: %s" % dict(bycls))
    SKIP = ('Fireworks',)
    for cn in bycls:
        if 'FireWorks' in cn: continue
        grp = [a for a in acts if a.get_class().get_name() == cn]
        cdo = unreal.get_default_object(grp[0].get_class())
        # user-facing BP variables: find float/bool/int properties that differ between instances or from the CDO
        names = []
        for n in dir(grp[0]):
            if n.startswith('_') or n[0].isupper(): continue
            try:
                v = grp[0].get_editor_property(n)
            except Exception: continue
            if isinstance(v, (bool, int, float)): names.append(n)
        out.append("== %s x%d  folder=%s  vars=%d" % (cn, len(grp), grp[0].get_folder_path(), len(names)))
        for n in names:
            try:
                d = cdo.get_editor_property(n)
                vals = collections.Counter(repr(round(a.get_editor_property(n), 4) if isinstance(a.get_editor_property(n), float) else a.get_editor_property(n)) for a in grp)
            except Exception: continue
            if len(vals) > 1 or list(vals)[0] != repr(round(d, 4) if isinstance(d, float) else d):
                out.append("   %s: default=%r  instances=%s" % (n, d, dict(vals.most_common(6))))
                if len(vals) > 1 and len(vals) <= 4:
                    minority = vals.most_common()[-1][0]
                    out.append("      minority %s: %s" % (minority, [a.get_actor_label() for a in grp if repr(round(a.get_editor_property(n), 4) if isinstance(a.get_editor_property(n), float) else a.get_editor_property(n)) == minority][:30]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
