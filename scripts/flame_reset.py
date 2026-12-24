import unreal, traceback, collections
LOG = r"<WORK_DIR>\flame_reset.log"
out = []
try:
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE/simulate is running - stop it first")
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    d = '/Game/_backup_1128/LV_workSpace_v01_bak_flameReset'
    if not eal.does_asset_exist(d):
        out.append("backup level -> %s" % bool(eal.duplicate_asset('/Game/01_LEVEL/LV_workSpace_v01', d))); eal.save_asset(d)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sf = [a for a in sub.get_all_level_actors() if a.get_class().get_name() == 'BP_StageFlame_C']
    cdo = unreal.get_default_object(sf[0].get_class())
    n = 0
    for a in sf:
        ch = False
        for pn in ('FlameTime', 'Extinguish'):
            dv = cdo.get_editor_property(pn)
            if abs(a.get_editor_property(pn) - dv) > 1e-6:
                a.modify(); a.set_editor_property(pn, dv); ch = True
        if ch:
            n += 1   # set_editor_property already re-runs the construction script
    out.append("reset %d of %d stage flames" % (n, len(sf)))
    for pn in ('FlameTime', 'Extinguish'):
        out.append("%s now: %s" % (pn, dict(collections.Counter(round(a.get_editor_property(pn), 3) for a in sf))))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
