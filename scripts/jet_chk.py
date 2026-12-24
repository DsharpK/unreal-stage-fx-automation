import unreal, traceback
LOG = r"<WORK_DIR>\jet_chk.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    jets = [a for a in sub.get_all_level_actors() if a.get_class().get_name() == 'BP_JetFire_C']
    seen_m = {}
    for a in sorted(jets, key=lambda x: x.get_actor_label()):
        l = a.get_actor_location(); s = a.get_actor_scale3d()
        row = "%s loc(%.0f,%.0f,%.0f) scale(%.2f,%.2f,%.2f)" % (a.get_actor_label(), l.x, l.y, l.z, s.x, s.y, s.z)
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            cn = c.get_class().get_name()
            ex = ''
            if isinstance(c, unreal.StaticMeshComponent):
                sm = c.static_mesh
                ex = " mesh=%s rs=%s forcedLOD=%s streamDistMul=%s" % (sm.get_name() if sm else None, c.get_editor_property('relative_scale3d'), c.get_editor_property('forced_lod_model'), c.get_editor_property('streaming_distance_multiplier'))
            if isinstance(c, unreal.NiagaraComponent):
                ex = " niagara=%s" % (c.get_asset().get_name() if c.get_asset() else None)
            mats = [c.get_material(i) for i in range(c.get_num_materials())]
            row += "\n    %s %s%s mats=%s" % (c.get_name(), cn, ex, [m.get_path_name().split('.')[0] if m else None for m in mats])
            for m in mats:
                if m: seen_m[m.get_path_name().split('.')[0]] = m
        out.append(row)
    for mp, m in seen_m.items():
        out.append("MATERIAL %s (%s)" % (mp, m.get_class().get_name()))
        for t in mel.get_used_textures(m):
            p = lambda n: t.get_editor_property(n)
            try:
                out.append("   TEX %s %dx%d comp=%s group=%s lodbias=%s mipgen=%s neverStream=%s maxSize=%s filter=%s srgb=%s virtual=%s numMips=%s" % (
                    t.get_path_name().split('.')[0], t.blueprint_get_size_x(), t.blueprint_get_size_y(), str(p('compression_settings')).split('.')[-1], str(p('lod_group')).split('.')[-1], p('lod_bias'),
                    str(p('mip_gen_settings')).split('.')[-1], p('never_stream'), p('max_texture_size'), str(p('filter')).split('.')[-1], p('srgb'), p('virtual_texture_streaming'), None))
            except Exception as ex:
                out.append("   TEX %s (%s)" % (t.get_path_name(), str(ex)[:100]))
    for cv in ('r.Streaming.PoolSize', 'r.TextureStreaming', 'r.Streaming.MipBias', 'r.Streaming.FullyLoadUsedTextures', 'r.MipMapLODBias', 'r.Streaming.Boost', 'r.ViewTextureMipBias.Min', 'r.ViewTextureMipBias.Offset', 'r.ScreenPercentage'):
        out.append("%s = %s" % (cv, unreal.SystemLibrary.get_console_variable_string_value(cv)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
