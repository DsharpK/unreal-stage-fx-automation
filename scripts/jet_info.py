import unreal, traceback, math
LOG = r"<WORK_DIR>\jet_info.log"
out = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        lb = a.get_actor_label()
        if isinstance(a, unreal.GroupActor):
            mem = []
            try:
                mem = [m.get_actor_label() for m in a.get_editor_property('group_actors')]
            except Exception as ex:
                mem = [str(ex)]
            out.append("GROUP %s folder=%s members=%s" % (lb, a.get_folder_path(), mem))
        elif 'JetFire' in lb:
            l = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d()
            fm = None
            try: fm = a.get_editor_property('FireMaterial')
            except Exception: pass
            out.append("ACT %s cls=%s folder=%s loc=(%.0f,%.0f,%.0f) ang=%.0f yaw=%.0f scale=%.2f mat=%s" % (lb, a.get_class().get_name(), a.get_folder_path(), l.x, l.y, l.z, math.degrees(math.atan2(l.y, l.x)), r.yaw, s.x, fm.get_name() if fm else None))
    seq = unreal.load_asset('/Game/02_Seq/LS_stage')
    fps = seq.get_display_rate(); tr = seq.get_tick_resolution()
    k = tr.numerator / tr.denominator / (fps.numerator / fps.denominator)
    def dump(b, ind=""):
        for t in b.get_tracks():
            for s in t.get_sections():
                for ch in s.get_all_channels():
                    keys = ch.get_keys()
                    out.append("%s  %s %s.%s keys=%s" % (ind, b.get_display_name(), t.get_display_name(), ch.get_name(), [(int(x.get_time(unreal.MovieSceneTimeUnit.TICK_RESOLUTION).frame_number.value / k), x.get_value()) for x in keys]))
    for b in seq.get_bindings():
        n = str(b.get_display_name())
        if 'JetFire' in n and 'EmitMachine' not in n:
            dump(b)
    eal = unreal.EditorAssetLibrary
    out.append("MIs: %s" % sorted(x.split('.')[-1] for x in eal.list_assets('/Game/04_FX/jetFire', recursive=True) if 'MI_' in x))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
