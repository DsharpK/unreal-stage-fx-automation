import unreal, traceback
LOG = r"<WORK_DIR>\hud_build.log"
out = []
DIR = '/Game/04_FX/HUD'
MPCP = DIR + '/MPC_HUD'
MATP = DIR + '/M_HUD'
SEQS = ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']
TEXDIR = r"<WORK_DIR>\hud_tex"
MPC_SCALARS = [('HudCount', 0.0), ('HudCredit', 0.0)]
MAT_SCALARS = [('DigitH', 0.175), ('CreditScale', 1.0), ('CreditX', 0.024), ('CreditBottom', 0.022), ('ShadowAmount', 0.45)]

HUD_CODE = """
float asp = VS.x / VS.y;
float2 p = float2(UV.x * asp, UV.y);           // screen position in units of the frame height
// ---- countdown: Count = frame / 30, so 1..2 shows '3', 2..3 shows '2', 3..4 shows '1'
float idx = floor(Count);
float t = frac(Count);
float a = 0.0;
float s = 0.0;
if (idx >= 1.0 && idx <= 3.0)
{
    float pin = saturate(t / 0.2);
    float e = 1.0 - pow(1.0 - pin, 3.0);
    float q = saturate((t - 0.72) / 0.26);
    float sc = lerp(2.2, 1.0, e) * lerp(1.0, 0.72, q * q);   // slams in from large, shrinks away
    float al = saturate(t / 0.1) * (1.0 - q);
    float2 c = (p - float2(0.5 * asp, 0.5)) / (DigitH * sc) + 0.5;
    if (c.x > 0.0 && c.x < 1.0 && c.y > 0.0 && c.y < 1.0)
        a = Texture2DSampleLevel(DigTex, DigTexSampler, float2((idx - 1.0 + c.x) / 3.0, c.y), 0).r * al;
    float2 c2 = saturate(c - 5.0 / 1440.0 / (DigitH * sc));
    s = Texture2DSampleLevel(DigTex, DigTexSampler, float2((idx - 1.0 + c2.x) / 3.0, c2.y), 0).r * al;
}
// ---- credit, bottom left (texture is 2048 x 256, drawn 1:1 for a 1440-high frame)
float CH = 256.0 / 1440.0 * CreditScale;
float CW = CH * 8.0;
float2 cu = float2((p.x - CreditX) / CW, (p.y - (1.0 - CreditBottom - CH)) / CH);
float b = 0.0;
if (cu.x > 0.0 && cu.x < 1.0 && cu.y > 0.0 && cu.y < 1.0)
{
    b = Texture2DSampleLevel(CredTex, CredTexSampler, cu, 0).r * Credit;
    float2 o = float2(2.5 / 1440.0 / CW, 2.5 / 1440.0 / CH);
    s = max(s, Texture2DSampleLevel(CredTex, CredTexSampler, saturate(cu - o), 0).r * Credit);
}
return float3(a, b, s);
"""
MIX_CODE = """
float3 c = Scene.rgb * (1.0 - ShadowAmount * M.z);
return lerp(c, float3(1.0, 1.0, 1.0), saturate(M.x + M.y));
"""
try:
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE/simulate is running - stop it first")
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for s, d in [(SEQS[0], '/Game/_backup_1128/LS_stage_bak_hud'), (SEQS[1], '/Game/_backup_1128/LS_stage_LEDdraft_v04_bak_hud'),
                 ('/Game/01_LEVEL/LV_workSpace_v01', '/Game/_backup_1128/LV_workSpace_v01_bak_hud')]:
        if not eal.does_asset_exist(d):
            out.append("backup %s -> %s" % (d, bool(eal.duplicate_asset(s, d)))); eal.save_asset(d)

    # ---- textures ----
    tex = {}
    for n in ('T_HUD_Count', 'T_HUD_Credit'):
        t = unreal.AssetImportTask()
        t.filename = TEXDIR + '\\' + n + '.png'; t.destination_path = DIR; t.destination_name = n
        t.automated = True; t.replace_existing = True; t.save = False
        at.import_asset_tasks([t])
        tx = unreal.load_asset(DIR + '/' + n)
        tx.set_editor_property('srgb', False)
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
        tx.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tx.set_editor_property('address_x', unreal.TextureAddress.TA_CLAMP); tx.set_editor_property('address_y', unreal.TextureAddress.TA_CLAMP)
        out.append("%s %dx%d save=%s" % (n, tx.blueprint_get_size_x(), tx.blueprint_get_size_y(), eal.save_asset(DIR + '/' + n, only_if_is_dirty=False)))
        tex[n] = tx

    # ---- MPC ----
    if eal.does_asset_exist(MPCP): mpc = unreal.load_asset(MPCP)
    else: mpc = at.create_asset('MPC_HUD', DIR, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    sc = list(mpc.get_editor_property('scalar_parameters'))
    have = {str(p.get_editor_property('parameter_name')): p for p in sc}
    for n, d in MPC_SCALARS:
        if n in have: have[n].set_editor_property('default_value', d)
        else:
            p = unreal.CollectionScalarParameter(); p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', d); sc.append(p)
    mpc.modify(); mpc.set_editor_property('scalar_parameters', sc)
    out.append("mpc save=%s" % eal.save_asset(MPCP, only_if_is_dirty=False))

    # ---- post process material ----
    if eal.does_asset_exist(MATP):
        m = unreal.load_asset(MATP); mel.delete_all_material_expressions(m)
        for cn in ('ScalarParameter', 'CollectionParameter', 'Custom', 'TextureObject', 'SceneTexture', 'ScreenPosition', 'ViewSize'):
            for i in range(60):
                e = unreal.find_object(None, MATP + '.M_HUD:MaterialExpression%s_%d' % (cn, i))
                if e: mel.delete_material_expression(m, e)
    else:
        m = at.create_asset('M_HUD', DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('material_domain', unreal.MaterialDomain.MD_POST_PROCESS)
    bl = [n for n in dir(unreal.BlendableLocation) if 'AFTER_TONEMAP' in n or 'AFTER_TONE' in n]
    out.append("blendable locations: %s" % [n for n in dir(unreal.BlendableLocation) if n.startswith('BL_')])
    m.set_editor_property('blendable_location', getattr(unreal.BlendableLocation, bl[0]))
    def mk(cls, x, y): return mel.create_material_expression(m, cls, x, y)
    def conn(a, b, pin, aout=''):
        ok = mel.connect_material_expressions(a, aout, b, pin)
        if not ok: out.append("connect FAILED %s[%s] -> %s.%s" % (a.get_name(), aout, b.get_name(), pin))
    src = {}
    y = 0
    for n, k in (('HudCount', 'Count'), ('HudCredit', 'Credit')):
        e = mk(unreal.MaterialExpressionCollectionParameter, -1400, y); y += 100
        e.set_editor_property('collection', mpc); e.set_editor_property('parameter_name', n); src[k] = e
    for n, d in MAT_SCALARS:
        e = mk(unreal.MaterialExpressionScalarParameter, -1400, y); y += 100
        e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', d); src[n] = e
    for k, n in (('DigTex', 'T_HUD_Count'), ('CredTex', 'T_HUD_Credit')):
        e = mk(unreal.MaterialExpressionTextureObject, -1400, y); y += 220
        e.set_editor_property('texture', tex[n]); e.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE); src[k] = e
    sp = mk(unreal.MaterialExpressionScreenPosition, -1400, y); y += 150
    vs = mk(unreal.MaterialExpressionViewSize, -1400, y); y += 150
    st = mk(unreal.MaterialExpressionSceneTexture, -1400, y)
    st.set_editor_property('scene_texture_id', unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    src['VS'] = vs
    def custom(desc, code, inputs, x, yy, outs=None):
        c = mk(unreal.MaterialExpressionCustom, x, yy)
        c.set_editor_property('description', desc)
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ins = []
        for n in inputs:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        c.set_editor_property('inputs', ins); c.set_editor_property('code', code.strip())
        for n in inputs:
            if n in src: conn(src[n], c, n)
        return c
    ch = custom('HUDMask', HUD_CODE, ['UV', 'VS', 'Count', 'Credit', 'DigitH', 'CreditScale', 'CreditX', 'CreditBottom', 'DigTex', 'CredTex'], -900, 0)
    conn(sp, ch, 'UV', 'ViewportUV')
    src['M'] = ch
    cx = custom('HUDMix', MIX_CODE, ['Scene', 'M', 'ShadowAmount'], -500, 300)
    conn(st, cx, 'Scene', 'Color')
    out.append("emis %s" % mel.connect_material_property(cx, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    mel.recompile_material(m)
    out.append("material save=%s n_expr=%d" % (eal.save_asset(MATP, only_if_is_dirty=False), mel.get_num_material_expressions(m)))

    # ---- unbound post process volume carrying only this material ----
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_actor_label() == 'HUD_PostProcess': sub.destroy_actor(a)
    v = sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, -500), unreal.Rotator(0, 0, 0))
    v.set_actor_label('HUD_PostProcess'); v.set_folder_path('HUD')
    v.set_editor_property('unbound', True); v.set_editor_property('priority', 10.0)
    st_ = v.get_editor_property('settings')
    wb = unreal.WeightedBlendable(); wb.set_editor_property('weight', 1.0); wb.set_editor_property('object', m)
    wbs = unreal.WeightedBlendables(); wbs.set_editor_property('array', [wb])
    st_.set_editor_property('weighted_blendables', wbs)
    v.set_editor_property('settings', st_)
    out.append("ppv blendables=%d" % len(v.get_editor_property('settings').get_editor_property('weighted_blendables').get_editor_property('array')))

    # ---- sequencer ----
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    KI = unreal.MovieSceneKeyInterpolation
    for sp_ in SEQS:
        seq = unreal.load_asset(sp_)
        vol = None
        for t in seq.get_tracks():
            if isinstance(t, unreal.MovieSceneAudioTrack):
                for c in t.get_sections()[0].get_all_channels():
                    if str(c.get_editor_property('channel_name')) == 'Volume': vol = c
        if sp_ == SEQS[0]: vk = [(k.get_time(DU).frame_number.value, k.get_value()) for k in vol.get_keys()]   # the draft copy follows the master's audio keys
        vmax = max(v_ for _, v_ in vk) or 1.0
        KEYS = {'HudCount': [(0, 0.0, KI.LINEAR), (120, 4.0, KI.LINEAR)],
                'HudCredit': [(f, v_ / vmax, KI.AUTO) for f, v_ in vk]}
        for t in list(seq.get_tracks()):
            if isinstance(t, unreal.MovieSceneMaterialParameterCollectionTrack) and t.get_editor_property('mpc') == mpc:
                seq.remove_track(t)
        tr = seq.add_track(unreal.MovieSceneMaterialParameterCollectionTrack)
        tr.set_editor_property('mpc', mpc); tr.set_display_name('MPC_HUD')
        sec = tr.add_section(); sec.set_start_frame_bounded(False); sec.set_end_frame_bounded(False)
        for nme in KEYS: sec.add_scalar_parameter_key(nme, unreal.FrameNumber(0), 0.0)
        for c in sec.get_all_channels():
            nme = str(c.get_editor_property('channel_name'))
            for k in list(c.get_keys()): c.remove_key(k)
            for f, v_, im in KEYS[nme]: c.add_key(unreal.FrameNumber(f), float(v_), 0.0, DU, im)
            out.append("%s %s: %s" % (sp_.split('/')[-1], nme, [(k.get_time(DU).frame_number.value, round(k.get_value(), 3)) for k in c.get_keys()]))
        out.append("save %s -> %s" % (sp_, eal.save_asset(sp_, only_if_is_dirty=False)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
