import unreal, traceback
LOG = r"<WORK_DIR>\cube_clean.log"
out = []
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    mel = unreal.MaterialEditingLibrary
    eal = unreal.EditorAssetLibrary
    P = '/Game/04_FX/CubeField/M_CubeField'
    m = unreal.load_asset(P)
    base = P + '.M_CubeField:'
    # leftovers of the first build: parameter nodes that the rebuild did not delete
    for cls, lo, hi in (('MaterialExpressionScalarParameter', 0, 10), ('MaterialExpressionVectorParameter', 0, 2)):
        if unreal.find_object(None, base + '%s_%d' % (cls, hi)) is None:
            out.append("no duplicate set for %s" % cls); continue
        for i in range(lo, hi):
            e = unreal.find_object(None, base + '%s_%d' % (cls, i))
            if e: mel.delete_material_expression(m, e)
    mel.recompile_material(m)
    out.append("n_expr=%d save=%s" % (mel.get_num_material_expressions(m), eal.save_asset(P, only_if_is_dirty=False)))
    out.append("scalar params: %s" % [str(n) for n in mel.get_scalar_parameter_names(m)])
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
