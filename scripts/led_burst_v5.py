import unreal, traceback
LOG = r"<WORK_DIR>\led_burst_v5.log"
out = []
BURST = 1354; END = 1858
TAU0 = 0.30          # seconds: smaller = harder brake
KICK = 120.0
def curve(sec):
    f = lambda s: 1.0 - 1.0 / (1.0 + s / TAU0)
    return 0.995 * f(sec) / f((END - BURST) / 60.0)
SECS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.45, 0.6, 0.9, 1.2, 1.8, 2.4, 3.6, 5.0, 6.7]
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    dst = '/Game/_backup_1128/M_LEDBall_bak_v5'
    if not eal.does_asset_exist(dst):
        out.append("backup M -> %s" % bool(eal.duplicate_asset('/Game/04_FX/LEDball/M_LEDBall', dst))); eal.save_asset(dst)
    dst = '/Game/_backup_1128/LS_stage_bak_burstKeys'
    if not eal.does_asset_exist(dst):
        out.append("backup LS -> %s" % bool(eal.duplicate_asset('/Game/02_Seq/LS_stage', dst))); eal.save_asset(dst)
    # BurstKick default on the base material
    e = unreal.find_object(None, '/Game/04_FX/LEDball/M_LEDBall.M_LEDBall:MaterialExpressionScalarParameter_3')
    out.append("%s %s -> %s" % (e.get_editor_property('parameter_name'), e.get_editor_property('default_value'), KICK))
    if str(e.get_editor_property('parameter_name')) != 'BurstKick': raise RuntimeError('not BurstKick')
    e.set_editor_property('default_value', KICK)
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    keys = [(BURST + int(round(s * 60)), curve(s)) for s in SECS] + [(END, 0.995)]
    out.append("new keys: %s" % [(f, round(v, 3)) for f, v in keys])
    for sp in ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']:
        seq = unreal.load_asset(sp)
        for t in seq.get_tracks():
            if isinstance(t, unreal.MovieSceneMaterialParameterCollectionTrack):
                for s in t.get_sections():
                    for c in s.get_all_channels():
                        nm = str(c.get_editor_property('channel_name'))
                        if nm in ('BurstA', 'BurstB'):
                            old = [(k.get_time(DU).frame_number.value, round(k.get_value(), 3), str(k.get_interpolation_mode())) for k in c.get_keys()]
                            out.append("%s %s old: %s" % (sp.split('/')[-1], nm, old))
                            for k in list(c.get_keys()): c.remove_key(k)
                            for f, v in keys:
                                c.add_key(unreal.FrameNumber(f), float(v), 0.0, DU, unreal.MovieSceneKeyInterpolation.AUTO)
                            ev = []
                            for f in (1354, 1360, 1366, 1381, 1408, 1440, 1500, 1700, 1858):
                                try:
                                    r = c.evaluate_keys(unreal.SequencerScriptingRange(has_start=True, has_end=True, inclusive_start=f, exclusive_end=f + 1, internal_rate=unreal.FrameRate(60, 1)), unreal.FrameRate(60, 1))
                                    ev.append((f, round(r[0], 3)))
                                except Exception as ex:
                                    ev.append(str(ex)[:60]); break
                            out.append("   eval: %s" % ev)
        out.append("save %s -> %s" % (sp, eal.save_asset(sp, only_if_is_dirty=False)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
