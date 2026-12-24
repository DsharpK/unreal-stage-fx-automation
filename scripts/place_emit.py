import unreal, traceback, math
OUT = r"<WORK_DIR>\place_emit.log"
out = []
FOLDER = 'EmitMachine'
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sm = unreal.load_asset('/Game/03_Mesh/SM_EmitMachine')
    acts = eas.get_all_level_actors()
    existing = {a.get_actor_label() for a in acts}
    n = 0
    with unreal.ScopedEditorTransaction("Place SM_EmitMachine under JetFire / FlameBurst"):
        for a in acts:
            cn = a.get_class().get_name()
            if cn not in ('BP_JetFire_C', 'BP_FlameBurst_C'):
                continue
            lb = 'EmitMachine_' + a.get_actor_label().replace(' ', '')
            if lb in existing:
                out.append("exists: " + lb); continue
            l = a.get_actor_location()
            # same convention as BP_Spark: machine base on the effect origin height, upright, world-aligned
            m = eas.spawn_actor_from_object(sm, unreal.Vector(l.x, l.y, l.z), unreal.Rotator(0, 0, 0))
            m.set_actor_label(lb)
            m.set_folder_path(FOLDER)
            n += 1
            out.append("%s at (%.1f, %.1f, %.1f)" % (lb, l.x, l.y, l.z))
    out.append("spawned: %d" % n)
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
