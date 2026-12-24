import unreal, traceback
LOG = r"<WORK_DIR>\bak_round6.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    for src, dst in [('/Game/04_FX/BP_StageFlame', '/Game/_backup_1128/BP_StageFlame_bak_haze'),
                     ('/Game/04_FX/vdb/M_StageFlameHaze', '/Game/_backup_1128/M_StageFlameHaze_bak_haze'),
                     ('/Game/02_Seq/LEDdraft/SQ_LEDBallShow_v04', '/Game/_backup_1128/SQ_LEDBallShow_v04_bak_drop943'),
                     ('/Game/01_LEVEL/LV_workSpace_v01', '/Game/_backup_1128/LV_workSpace_v01_bak_shadowLight')]:
        if not eal.does_asset_exist(dst):
            out.append("backup %s -> %s" % (src, bool(eal.duplicate_asset(src, dst)))); eal.save_asset(dst)
        else:
            out.append("exists %s" % dst)
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
