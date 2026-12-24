import unreal, traceback, json, re
OUT = r"<WORK_DIR>\ext_order.log"
out = []
CAM_ANGLE = 90.0      # camera sits on +Y, nearest ring point is at 90 deg
STEP = 2              # frames per 5-degree zone (same as ignition: 2 frames per zone at 60fps)
EXT0, EXT1 = 658, 700 # current extinguish ramp in SQ_test_StageFlame (subsequence frames)
FIRE_OFF = 838        # current RingFireN off key in LS_stage
try:
    eal = unreal.EditorAssetLibrary
    for src, dst in [('/Game/02_Seq/SQ_test_StageFlame', '/Game/_backup_1128/SQ_test_StageFlame_bak_extOrder'),
                     ('/Game/02_Seq/LS_stage', '/Game/_backup_1128/LS_stage_bak_extOrder')]:
        if not eal.does_asset_exist(dst):
            out.append("backup %s -> %s" % (src, bool(eal.duplicate_asset(src, dst))))
            eal.save_asset(dst)

    def adiff(a, b):
        d = abs((a - b + 180.0) % 360.0 - 180.0)
        return d

    # --- VDB zones -------------------------------------------------------
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    n_zone = 0
    for b in sq.get_bindings():
        m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
        if not m:
            continue
        zid = int(m.group(1))
        centre = 5.0 * (zid - 1) - 7.5
        steps = int(adiff(centre, CAM_ANGLE) // 5.0)
        for t in b.get_tracks():
            if str(t.get_property_name()) != 'Extinguish':
                continue
            for s in t.get_sections():
                for c in s.get_all_channels():
                    keys = c.get_keys()
                    if len(keys) != 2:
                        out.append("zone %d: unexpected key count %d, skipped" % (zid, len(keys)))
                        continue
                    keys[0].set_time(unreal.FrameNumber(EXT0 + STEP * steps))
                    keys[1].set_time(unreal.FrameNumber(EXT1 + STEP * steps))
                    n_zone += 1
                    if zid in (1, 20, 21, 22, 37, 56, 57, 72):
                        out.append("zone %d centre %.1f steps %d -> %s" % (zid, centre, steps,
                                   [(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys()]))
    out.append("zones updated: %d" % n_zone)
    eal.save_asset('/Game/02_Seq/SQ_test_StageFlame', only_if_is_dirty=False)

    # --- RingFireN (Niagara) ---------------------------------------------
    actors = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if a.get_class().get_name() == 'BP_RingFire_C'}
    ls = unreal.load_asset('/Game/02_Seq/LS_stage')
    n_rf = 0
    for b in ls.get_bindings():
        nm = str(b.get_display_name())
        if not re.match(r'RingFireN_slot\d+$', nm) or nm not in actors:
            continue
        ang = actors[nm].get_actor_rotation().yaw
        steps = int(round(adiff(ang, CAM_ANGLE) / 5.0))
        for t in b.get_tracks():
            if str(t.get_property_name()) != 'Fire':
                continue
            for s in t.get_sections():
                for c in s.get_all_channels():
                    keys = c.get_keys()
                    if not keys or keys[-1].get_value() is not False:
                        out.append("%s: last key is not an off key, skipped" % nm)
                        continue
                    keys[-1].set_time(unreal.FrameNumber(FIRE_OFF + STEP * steps))
                    n_rf += 1
                    out.append("%s yaw %.1f steps %d -> %s" % (nm, ang, steps,
                               [(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys()]))
    out.append("ring fires updated: %d" % n_rf)
    eal.save_asset('/Game/02_Seq/LS_stage', only_if_is_dirty=False)
    out.append("saved")
except Exception:
    out.append(traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
