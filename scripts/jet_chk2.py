import unreal, traceback
LOG = r"<WORK_DIR>\jet_chk2.log"
out = []
try:
    mel = unreal.MaterialEditingLibrary
    eal = unreal.EditorAssetLibrary
    for p in sorted(eal.list_assets('/Game/04_FX/jetFire', recursive=True)):
        ap = p.split('.')[0]
        o = unreal.load_asset(ap)
        if isinstance(o, unreal.Texture2D):
            g = lambda n: o.get_editor_property(n)
            out.append("TEX %s %dx%d comp=%s group=%s lodbias=%s mipgen=%s neverStream=%s maxSize=%s vt=%s" % (ap, o.blueprint_get_size_x(), o.blueprint_get_size_y(), str(g('compression_settings')).split('.')[-1].split(':')[0], str(g('lod_group')).split('.')[-1].split(':')[0], g('lod_bias'), str(g('mip_gen_settings')).split('.')[-1].split(':')[0], g('never_stream'), g('max_texture_size'), g('virtual_texture_streaming')))
        elif isinstance(o, unreal.MaterialInstanceConstant):
            tx = [(str(n), mel.get_material_instance_texture_parameter_value(o, n).get_name() if mel.get_material_instance_texture_parameter_value(o, n) else None) for n in mel.get_texture_parameter_names(o)]
            sc = [(str(n), round(mel.get_material_instance_scalar_parameter_value(o, n), 3)) for n in mel.get_scalar_parameter_names(o)]
            out.append("MI %s parent=%s tex=%s scalars=%s" % (ap, o.get_editor_property('parent').get_name(), tx, sc))
        elif isinstance(o, unreal.Material):
            out.append("MAT %s" % ap)
        elif isinstance(o, unreal.StaticMesh):
            out.append("MESH %s bounds=%s" % (ap, o.get_bounds().box_extent))
    for cv in ('r.Streaming.PoolSize', 'r.TextureStreaming', 'r.Streaming.MipBias', 'r.Streaming.FullyLoadUsedTextures', 'r.Streaming.Boost', 'r.Streaming.LimitPoolSizeToVRAM', 'r.Streaming.UseAllMips', 'r.Streaming.HiddenPrimitiveScale', 'r.Streaming.MaxEffectiveScreenSize'):
        out.append("%s = %s" % (cv, unreal.SystemLibrary.get_console_variable_string_value(cv)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
