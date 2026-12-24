import unreal
eal = unreal.EditorAssetLibrary
open(r"<WORK_DIR>\mi_paths.log", "w").write("\n".join(sorted(x for x in eal.list_assets('/Game/04_FX/jetFire', recursive=True) if 'MI_jetFire_loop_a' in x or 'MI_jetFire_tap_t01' in x)))
