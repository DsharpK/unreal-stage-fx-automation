import unreal, traceback
LOG = r"<WORK_DIR>\jet_fix.log"
out = []
try:
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE/simulate is running - stop it first")
    eal = unreal.EditorAssetLibrary
    # the sheets used by the placed JetFire actors that are still streamed (the three loop sheets already have Never Stream on)
    for n in ('TS_jetFire_hold_t02', 'TS_jetFire_hold_t04', 'TS_jetFire_tap_t01', 'TS_jetFire_tap_t03', 'TS_jetFire_tap_t05'):
        p = '/Game/04_FX/jetFire/tex/' + n
        b = '/Game/_backup_1128/%s_bak_stream' % n
        if not eal.does_asset_exist(b):
            out.append("backup %s -> %s" % (n, bool(eal.duplicate_asset(p, b)))); eal.save_asset(b)
        t = unreal.load_asset(p)
        t.modify()
        t.set_editor_property('never_stream', True)
        out.append("%s never_stream=%s save=%s" % (n, t.get_editor_property('never_stream'), eal.save_asset(p, only_if_is_dirty=False)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
