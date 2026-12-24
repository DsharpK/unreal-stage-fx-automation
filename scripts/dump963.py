import unreal, traceback, json, re
OUT = r"<WORK_DIR>\dump963.json"
res = {}
try:
    sq = unreal.load_asset('/Game/02_Seq/SQ_test_StageFlame')
    res['range'] = [sq.get_playback_start(), sq.get_playback_end()]
    for b in sq.get_bindings():
        m = re.match(r'StageFlame_id(\d+)_type', str(b.get_display_name()))
        if not m:
            continue
        zid = int(m.group(1))
        d = {}
        for t in b.get_tracks():
            pn = str(t.get_property_name()) if hasattr(t, 'get_property_name') else t.get_class().get_name()
            for si, s in enumerate(t.get_sections()):
                for ci, c in enumerate(s.get_all_channels()):
                    try:
                        keys = [(k.get_time().frame_number.value, k.get_value()) for k in c.get_keys()]
                    except Exception as e:
                        keys = str(e)
                    d["%s/%d/%d" % (pn, si, ci)] = keys
        res.setdefault(str(zid), []).append(d)
except Exception:
    res['error'] = traceback.format_exc()
json.dump(res, open(OUT, 'w'), default=str)
