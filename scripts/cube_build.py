import unreal, traceback, random, math
LOG = r"<WORK_DIR>\cube_build.log"
out = []
DIR = '/Game/04_FX/CubeField'
MPCP = DIR + '/MPC_CubeField'
MATP = DIR + '/M_CubeField'
FOLDER = 'CubeField'
SEQS = ['/Game/02_Seq/LS_stage', '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04']
END = 1858

# ---- layout ----
N_SIDE = 95
X_IN, X_OUT = 60.0, 1500.0          # each cluster spans |x| in [X_IN, X_OUT]
Y_BACK, Y_FRONT = -1300.0, -1010.0  # wall (drape) .. fireworks launchers
SWAP_DIST = X_IN + X_OUT
EDGE_MIN, EDGE_MAX = 12.0, 70.0     # cube edge, cm
SPEED = (9.0, 20.0)                 # rise speed, cm/s
TOP = (450.0, 730.0)                # height of the cube centre when it has fully dissolved
DISSOLVE_SEC = 1.3
SWAP0, SWAP1 = 795, 975              # left/right exchange (was 840-930)
GLOW_END = 223                      # glow rises from frame 120 to here (4 beats)
LIGHT_CD = 40.0                     # each of the four fill lights behind the stage
LIGHT_X = (480.0, 1080.0)
Z_PLACE = 300.0

MPC_SCALARS = [('CubeTime', 0.0), ('CubeSwap', 0.0), ('CubeGlow', 0.05)]
MAT_SCALARS = [('GlowIntensity', 11.0), ('EdgeIntensity', 60.0), ('EdgeWidth', 0.3), ('DissolveSec', DISSOLVE_SEC), ('LineWidth', 0.07), ('LineIntensity', 3.0), ('SwapDist', SWAP_DIST)]
CPD = ['Phase0', 'Side', 'Rate', 'Travel', 'Radius']

WPO_CODE = """
float ph = frac(Phase0 + T * Rate);
float zc = -Radius - 4.0 + ph * Travel;
// mirror about the stage centre (x -> -x); each cube starts a little earlier or later so they do not all cross the centre at once
// Swap is keyed linear 0..1; the ease in / ease out is applied here per cube
float s = saturate(Swap);   // every cube starts and arrives together
s = s * s * s * (s * (s * 6.0 - 15.0) + 10.0);
// half of the cubes mirror about the stage centre (x -> -x), the other half slide across keeping their order
float dx = frac(Phase0 * 7.31) < 0.5 ? -2.0 * ObjPos.x : Side * SwapDist;
return float3(dx * s, 0.0, zc - ObjPos.z);
"""
MASK_CODE = """
float ph = frac(Phase0 + T * Rate);
float DL = clamp(DissolveSec * Rate, 0.001, 0.9);
float d = saturate((ph - (1.0 - DL)) / DL);
float rz = Rel.z / max(Radius, 1.0);
float thr = lerp(1.25, -1.25, d);
float m = rz < thr ? 1.0 : 0.0;
float e = d > 0.0 ? smoothstep(thr - EdgeWidth, thr, rz) * m : 0.0;
return float3(m, e, d);
"""
EMIS_CODE = """
float face = step(0.9, normalize(LN).z);
float3 col = Side > 0.0 ? ColL : ColR;
float3 a = abs(LP) / 50.0;
float mx = max(a.x, max(a.y, a.z));
float mn = min(a.x, min(a.y, a.z));
float mid = a.x + a.y + a.z - mx - mn;
float ln = smoothstep(1.0 - LineWidth, 1.0 - LineWidth * 0.35, mid);   // the 12 edges of the cube
return col * (face * GlowIntensity + ln * LineIntensity) * Glow * (1.0 - ME.y) + float3(1.0, 1.0, 1.0) * ME.y * EdgeIntensity;
"""

def srgb(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

try:
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE/simulate is running - stop it first")
    unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for s, d in [('/Game/01_LEVEL/LV_workSpace_v01', '/Game/_backup_1128/LV_workSpace_v01_bak_cubes'),
                 (SEQS[0], '/Game/_backup_1128/LS_stage_bak_cubes'), (SEQS[1], '/Game/_backup_1128/LS_stage_LEDdraft_v04_bak_cubes')]:
        if not eal.does_asset_exist(d):
            out.append("backup %s -> %s" % (d, bool(eal.duplicate_asset(s, d)))); eal.save_asset(d)

    # ---- MPC ----
    if eal.does_asset_exist(MPCP): mpc = unreal.load_asset(MPCP)
    else: mpc = at.create_asset('MPC_CubeField', DIR, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    sc = list(mpc.get_editor_property('scalar_parameters'))
    have = {str(p.get_editor_property('parameter_name')): p for p in sc}
    for n, d in MPC_SCALARS:
        if n in have: have[n].set_editor_property('default_value', d)
        else:
            p = unreal.CollectionScalarParameter(); p.set_editor_property('parameter_name', n); p.set_editor_property('default_value', d); sc.append(p)
    mpc.modify(); mpc.set_editor_property('scalar_parameters', sc)
    out.append("mpc params %s save=%s" % ([str(p.get_editor_property('parameter_name')) for p in mpc.get_editor_property('scalar_parameters')], eal.save_asset(MPCP, only_if_is_dirty=False)))

    # ---- material ----
    if eal.does_asset_exist(MATP):
        m = unreal.load_asset(MATP); mel.delete_all_material_expressions(m)
        for cn in ('ScalarParameter', 'VectorParameter', 'CollectionParameter', 'Custom', 'Constant', 'Constant3Vector', 'ComponentMask', 'Subtract', 'Transform', 'VertexNormalWS', 'WorldPosition', 'ObjectPositionWS'):
            for i in range(80):
                e = unreal.find_object(None, MATP + '.M_CubeField:MaterialExpression%s_%d' % (cn, i))
                if e: mel.delete_material_expression(m, e)
    else:
        m = at.create_asset('M_CubeField', DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    def mk(cls, x, y): return mel.create_material_expression(m, cls, x, y)
    def conn(a, b, pin, aout=''):
        ok = mel.connect_material_expressions(a, aout, b, pin)
        if not ok: out.append("connect FAILED %s -> %s.%s" % (a.get_name(), b.get_name(), pin))
    src = {}
    y = 0
    for n, _ in MPC_SCALARS:
        e = mk(unreal.MaterialExpressionCollectionParameter, -1800, y); y += 100
        e.set_editor_property('collection', mpc); e.set_editor_property('parameter_name', n); src[n] = e
    for i, n in enumerate(CPD):
        e = mk(unreal.MaterialExpressionScalarParameter, -1800, y); y += 100
        e.set_editor_property('parameter_name', n); e.set_editor_property('group', 'PerCube (custom primitive data)')
        e.set_editor_property('default_value', {'Phase0': 0.4, 'Side': 1.0, 'Rate': 0.03, 'Travel': 500.0, 'Radius': 40.0}[n])
        e.set_editor_property('use_custom_primitive_data', True); e.set_editor_property('primitive_data_index', i); src[n] = e
    for n, d in MAT_SCALARS:
        e = mk(unreal.MaterialExpressionScalarParameter, -1800, y); y += 100
        e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', d); e.set_editor_property('group', 'CubeField'); src[n] = e
    for n, rgb in [('ColL', (255, 0, 50)), ('ColR', (0, 50, 255))]:
        e = mk(unreal.MaterialExpressionVectorParameter, -1800, y); y += 220
        e.set_editor_property('parameter_name', n); e.set_editor_property('group', 'CubeField')
        e.set_editor_property('default_value', unreal.LinearColor(srgb(rgb[0]), srgb(rgb[1]), srgb(rgb[2]), 1.0)); src[n] = e
    src['T'] = src['CubeTime']; src['Swap'] = src['CubeSwap']; src['Glow'] = src['CubeGlow']
    src['ObjPos'] = mk(unreal.MaterialExpressionObjectPositionWS, -1400, 0)
    wp = mk(unreal.MaterialExpressionWorldPosition, -1400, 150)
    wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    rel = mk(unreal.MaterialExpressionSubtract, -1200, 150); conn(wp, rel, 'A'); conn(src['ObjPos'], rel, 'B'); src['Rel'] = rel
    vn = mk(unreal.MaterialExpressionVertexNormalWS, -1400, 350)
    ln = mk(unreal.MaterialExpressionTransform, -1200, 350)
    ln.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    ln.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    conn(vn, ln, ''); src['LN'] = ln
    lp = mk(unreal.MaterialExpressionTransform, -1000, 250)
    lp.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    lp.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    conn(rel, lp, ''); src['LP'] = lp
    def custom(desc, code, inputs, x, yy):
        c = mk(unreal.MaterialExpressionCustom, x, yy)
        c.set_editor_property('description', desc)
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ins = []
        for n in inputs:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        c.set_editor_property('inputs', ins); c.set_editor_property('code', code.strip())
        for n in inputs: conn(src[n], c, n)
        return c
    cw = custom('CubeRise', WPO_CODE, ['T', 'Swap', 'Phase0', 'Side', 'Rate', 'Travel', 'Radius', 'ObjPos', 'SwapDist'], -800, 0)
    out.append("wpo %s" % mel.connect_material_property(cw, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
    cm = custom('CubeDissolve', MASK_CODE, ['T', 'Phase0', 'Rate', 'Rel', 'Radius', 'DissolveSec', 'EdgeWidth'], -800, 400)
    src['ME'] = cm
    msk = mk(unreal.MaterialExpressionComponentMask, -500, 400)
    msk.set_editor_property('r', True); msk.set_editor_property('g', False); msk.set_editor_property('b', False); msk.set_editor_property('a', False)
    conn(cm, msk, '')
    out.append("mask %s" % mel.connect_material_property(msk, '', unreal.MaterialProperty.MP_OPACITY_MASK))
    ce = custom('CubeEmissive', EMIS_CODE, ['Side', 'LN', 'Glow', 'GlowIntensity', 'ME', 'EdgeIntensity', 'ColL', 'ColR', 'LP', 'LineWidth', 'LineIntensity'], -800, 800)
    out.append("emis %s" % mel.connect_material_property(ce, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    bc = mk(unreal.MaterialExpressionConstant3Vector, -500, 1100); bc.set_editor_property('constant', unreal.LinearColor(0.012, 0.012, 0.014, 1))
    out.append("bc %s" % mel.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR))
    ro = mk(unreal.MaterialExpressionConstant, -500, 1250); ro.set_editor_property('r', 0.3)
    out.append("rough %s" % mel.connect_material_property(ro, '', unreal.MaterialProperty.MP_ROUGHNESS))
    mel.recompile_material(m)
    out.append("material save=%s n_expr=%d" % (eal.save_asset(MATP, only_if_is_dirty=False), mel.get_num_material_expressions(m)))

    # ---- actors ----
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old = [a for a in sub.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]
    for a in old: sub.destroy_actor(a)
    out.append("removed old cubes: %d" % len(old))
    mesh = unreal.load_asset('/Engine/BasicShapes/Cube')
    rnd = random.Random(20261201)
    rnd2 = random.Random(77)
    CAMS = [(cx, 1100.0, cz) for cx in (-600.0, 0.0, 600.0) for cz in (150.0, 600.0)]
    def face_rot(x, yv, rot):
        return rot   # facing bias switched off: plain random orientation
        # the glowing face is local +Z: retry the rotation until that face is turned toward every front camera position,
        # from the cube's own place and from its mirrored place, low and high
        for _ in range(400):
            up = unreal.MathLibrary.get_up_vector(rot)
            worst = 1.0
            for px in (x, -x):
                for pz in (0.0, 700.0):
                    for cx, cy, cz in CAMS:
                        d = unreal.Vector(cx - px, cy - yv, cz - pz); l = d.length()
                        worst = min(worst, (up.x * d.x + up.y * d.y + up.z * d.z) / l)
            if worst > 0.12: return rot
            rot = unreal.Rotator(roll=rnd2.uniform(-180, 180), pitch=rnd2.uniform(-90, 90), yaw=rnd2.uniform(-180, 180))
        out.append("face_rot gave up at x=%.0f" % x)
        return rot
    n = 0
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for i in range(N_SIDE):
            edge = EDGE_MIN + (EDGE_MAX - EDGE_MIN) * (rnd.random() ** 2.2)
            R = edge * 0.866
            ax = X_IN + edge * 0.5 + rnd.random() * (X_OUT - X_IN - edge)
            x = -ax if side > 0 else ax
            yv = Y_BACK + R + rnd.random() * (Y_FRONT - Y_BACK - 2 * R)
            speed = SPEED[0] + rnd.random() * (SPEED[1] - SPEED[0])
            top = TOP[0] + rnd.random() * (TOP[1] - TOP[0])
            travel = top + R + 4.0
            rate = speed / travel
            a = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, yv, Z_PLACE), face_rot(x, yv, unreal.Rotator(roll=rnd.uniform(-180, 180), pitch=rnd.uniform(-90, 90), yaw=rnd.uniform(-180, 180))))
            a.set_actor_label('Cube_%s_%02d' % (tag, i + 1)); a.set_folder_path(FOLDER)
            a.set_actor_scale3d(unreal.Vector(edge / 100.0, edge / 100.0, edge / 100.0))
            c = a.static_mesh_component
            c.set_mobility(unreal.ComponentMobility.STATIC)
            c.set_static_mesh(mesh); c.set_material(0, m)
            c.set_editor_property('cast_shadow', False)
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            c.set_editor_property('bounds_scale', max(1.0, 3400.0 / R))
            for idx, v in enumerate([rnd.random(), side, rate, travel, R]):
                c.set_default_custom_primitive_data_float(idx, float(v))
            n += 1
    out.append("spawned cubes: %d" % n)
    lights = []
    for side, tag, rgb in ((1.0, 'L', (255, 0, 50)), (-1.0, 'R', (0, 50, 255))):
        for j, lx in enumerate(LIGHT_X):
            a = sub.spawn_actor_from_class(unreal.PointLight, unreal.Vector(-lx * side, -1150.0, 280.0), unreal.Rotator(0, 0, 0))
            a.set_actor_label('CubeLight_%s%d' % (tag, j + 1)); a.set_folder_path(FOLDER)
            lc = a.light_component
            lc.set_mobility(unreal.ComponentMobility.MOVABLE)
            lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
            lc.set_editor_property('intensity', LIGHT_CD * 0.05)
            lc.set_editor_property('light_color', unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
            lc.set_editor_property('attenuation_radius', 1600.0)
            lc.set_editor_property('source_radius', 150.0)
            lc.set_editor_property('cast_shadows', False)
            lights.append((a, -lx * side))
    out.append("spawned lights: %d" % len(lights))

    # ---- sequencer ----
    DU = unreal.MovieSceneTimeUnit.DISPLAY_RATE
    KI = unreal.MovieSceneKeyInterpolation
    KEYS = {'CubeTime': [(0, 0.0, KI.LINEAR), (END, END / 60.0, KI.LINEAR)],
            'CubeSwap': [(SWAP0, 0.0, KI.LINEAR), (SWAP1, 1.0, KI.LINEAR)],
            'CubeGlow': [(0, 0.05, KI.AUTO), (120, 0.05, KI.AUTO), (GLOW_END, 1.0, KI.AUTO), (END, 1.0, KI.AUTO)]}
    for sp in SEQS:
        seq = unreal.load_asset(sp)
        for t in list(seq.get_tracks()):
            if isinstance(t, unreal.MovieSceneMaterialParameterCollectionTrack) and t.get_editor_property('mpc') == mpc:
                seq.remove_track(t)
        for b in list(seq.get_bindings()):
            if str(b.get_display_name()).startswith('CubeLight') and not b.get_parent().is_valid():
                for ch in b.get_child_possessables(): ch.remove()
                b.remove()
        for a, x0 in lights:
            b = seq.add_possessable(a)
            tt = b.add_track(unreal.MovieScene3DTransformTrack)
            ts = tt.add_section(); ts.set_start_frame_bounded(False); ts.set_end_frame_bounded(False)
            loc = a.get_actor_location()
            for c in ts.get_all_channels():
                cn = str(c.get_editor_property('channel_name'))
                if cn == 'Location.X':
                    for f, v in ((SWAP0, x0), (SWAP1, -x0)):
                        k = c.add_key(unreal.FrameNumber(f), float(v), 0.0, DU, KI.USER)
                        k.set_arrive_tangent(0.0); k.set_leave_tangent(0.0)
                else:
                    c.set_default({'Location.Y': loc.y, 'Location.Z': loc.z, 'Scale.X': 1.0, 'Scale.Y': 1.0, 'Scale.Z': 1.0}.get(cn, 0.0))
            cb = seq.add_possessable(a.light_component)
            ft = cb.add_track(unreal.MovieSceneFloatTrack); ft.set_property_name_and_path('Intensity', 'Intensity')
            fs = ft.add_section(); fs.set_start_frame_bounded(False); fs.set_end_frame_bounded(False)
            fc = fs.get_all_channels()[0]
            for f, v in ((0, 0.05), (120, 0.05), (GLOW_END, 1.0), (END, 1.0)): fc.add_key(unreal.FrameNumber(f), float(v * LIGHT_CD), 0.0, DU, KI.AUTO)
            out.append("%s light %s parent='%s' xch=%s" % (sp.split('/')[-1], a.get_actor_label(), cb.get_parent().get_display_name() if cb.get_parent().is_valid() else 'NONE', [str(c.get_editor_property('channel_name')) for c in ts.get_all_channels()][:3]))
        tr = seq.add_track(unreal.MovieSceneMaterialParameterCollectionTrack)
        tr.set_editor_property('mpc', mpc); tr.set_display_name('MPC_CubeField')
        sec = tr.add_section(); sec.set_start_frame_bounded(False); sec.set_end_frame_bounded(False)
        for nme in KEYS: sec.add_scalar_parameter_key(nme, unreal.FrameNumber(0), 0.0)
        for c in sec.get_all_channels():
            nme = str(c.get_editor_property('channel_name'))
            for k in list(c.get_keys()): c.remove_key(k)
            for f, v, im in KEYS[nme]:
                c.add_key(unreal.FrameNumber(f), float(v), 0.0, DU, im)
            out.append("%s %s: %s" % (sp.split('/')[-1], nme, [(k.get_time(DU).frame_number.value, round(k.get_value(), 3)) for k in c.get_keys()]))
        out.append("save %s -> %s" % (sp, eal.save_asset(sp, only_if_is_dirty=False)))
except Exception:
    out.append(traceback.format_exc())
open(LOG, "w", encoding="utf-8").write("\n".join(out))
