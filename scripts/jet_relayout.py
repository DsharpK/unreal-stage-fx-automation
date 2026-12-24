import unreal, traceback
LOG = r"<WORK_DIR>\jet_relayout.log"
out = []
# slot angle -> (old label, new label, material, seconds the Fire key stays on in frames)
MI = '/Game/04_FX/jetFire/mat/'
PLAN = [
    ('JetFire_tap_t01_a010',   'JetFire_loop_a000_s010', 'MI_jetFire_loop_a000', 40),
    ('JetFire_hold_t04_a030',  'JetFire_loop_a060_s030', 'MI_jetFire_loop_a060', 40),
    ('JetFire_loop_a000_s050', 'JetFire_hold_t04_a050',  'MI_jetFire_hold_t04',  2),
    ('JetFire_hold_t01_a070',  'JetFire_tap_t01_a070',   'MI_jetFire_tap_t01',   2),
    ('JetFire_tap_t03_a090',   'JetFire_tap_t03_a090',   'MI_jetFire_tap_t03',   2),
    ('JetFire_loop_a060_s110', 'JetFire_tap_t05_a110',   'MI_jetFire_tap_t05',   2),
    ('JetFire_loop_a120_s130', 'JetFire_hold_t02_a130',  'MI_jetFire_hold_t02',  2),
    ('JetFire_hold_t02_a150',  'JetFire_loop_a120_s150', 'MI_jetFire_loop_a120', 40),
    ('JetFire_tap_t05_a170',   'JetFire_loop_a060_s170', 'MI_jetFire_loop_a060', 40),
]
SEQS = ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']
try:
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    for src, dst in [('/Game/01_LEVEL/LV_workSpace_v01', '/Game/_backup_1128/LV_workSpace_v01_bak_jetLayout'),
                     ('/Game/02_Seq/LS_stage', '/Game/_backup_1128/LS_stage_bak_jetLayout')]:
        if not eal.does_asset_exist(dst):
            out.append("backup %s -> %s" % (src, bool(eal.duplicate_asset(src, dst))))
            eal.save_asset(dst)
    find = unreal.MaterialEditingLibrary
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    by = {a.get_actor_label(): a for a in sub.get_all_level_actors()}
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    # sequences first (bindings are looked up by the old names)
    for sp in []:
        seq = unreal.load_asset(sp)
        bs = {str(b.get_display_name()): b for b in seq.get_bindings()}
        for old, new, mat, dur in PLAN:
            for pre in ('', 'EmitMachine_'):
                b = bs.get(pre + old)
                if b is None:
                    if pre == '':
                        out.append("%s: NO BINDING %s" % (sp, old))
                    continue
                if pre == '':
                    n = 0
                    for t in b.get_tracks():
                        for s in t.get_sections():
                            for ch in s.get_all_channels():
                                keys = sorted(ch.get_keys(), key=lambda k: k.get_time(DU).frame_number.value)
                                on = None
                                for k in keys:
                                    f = k.get_time(DU).frame_number.value
                                    if k.get_value():
                                        on = f
                                    elif on is not None:
                                        if f != on + dur:
                                            k.set_time(unreal.FrameNumber(on + dur), 0.0, DU); n += 1
                                        on = None
                    out.append("%s: %s -> %s, off keys moved %d" % (sp.split('/')[-1], old, new, n))
                if old != new:
                    b.set_display_name(pre + new)
                    try: b.set_name(pre + new)
                    except Exception: pass
        eal.save_asset(sp, only_if_is_dirty=False)
    # level actors
    for old, new, mat, dur in PLAN:
        a = by[old]; m = by['EmitMachine_' + old]
        a.modify(); m.modify()
        mi = unreal.load_asset(MI + mat)
        if mi is None: raise RuntimeError('missing ' + mat)
        a.set_editor_property('FireMaterial', mi)
        if a.get_attach_parent_actor() is None:
            a.attach_to_actor(m, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            m.set_folder_path('JetFire')
        a.set_actor_label(new); m.set_actor_label('EmitMachine_' + new)
        l = a.get_actor_location()
        out.append("%s mat=%s parent=%s loc=(%.0f,%.0f,%.0f)" % (a.get_actor_label(), a.get_editor_property('FireMaterial').get_name(), a.get_attach_parent_actor().get_actor_label(), l.x, l.y, l.z))
    u = unreal.EditorLoadingAndSavingUtils
    out.append("save -> %s" % u.save_dirty_packages(True, True))
    out.append("still dirty: %s" % ([p.get_name() for p in u.get_dirty_map_packages()] + [p.get_name() for p in u.get_dirty_content_packages()]))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))

