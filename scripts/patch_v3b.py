p = 'led_show_code.py'
t = open(p, encoding='utf-8-sig').read()
def rep(a, b):
    global t
    assert a in t, a
    t = t.replace(a, b)
rep("'FloatHeightMin', 'FloatHeightMax', 'FloatDrift', 'FloatSwirl', 'LiftStagger', 'LiftTau', 'FloatSpin', 'FormationRadius']\n\nOFFSET_CODE",
    "'FloatHeightMin', 'FloatHeightMax', 'FloatDrift', 'FloatSwirl', 'LiftStagger', 'LiftTau', 'FloatSpin', 'FormationRadius',\n                 'PC', 'BurstW', 'Cam', 'NearFadeStart', 'NearFadeEnd']\n\nOFFSET_CODE")
rep("return (pos - p0) + (rr - rel);\n",
    "float3 off = (pos - p0) + (rr - rel);\n"
    "// anything that drifts close to the camera shrinks around its own piece centre, so no piece fills the frame\n"
    "float3 cW = PC + (pos - p0);\n"
    "float kc = smoothstep(NearFadeStart, NearFadeEnd, distance(cW, Cam));\n"
    "float3 vF = WP + BurstW + off;\n"
    "return (cW + (vF - cW) * kc) - WP;\n")
rep("('PieceShow', 0.4, 'Burst'),", "('PieceShow', 0.4, 'Burst'), ('NearFadeStart', 150.0, 'Burst'), ('NearFadeEnd', 500.0, 'Burst'),")
t += '''
# local-space centre of the piece after its burst flight (same flight as LEDBallBurst2), used for the near-camera shrink
PIECE_INPUTS = ['UVA', 'UVB', 'UVC', 'T', 'InvScale', 'Speed', 'KeepRatio', 'BurstKick', 'Drift']
PIECE_CODE = r"""
float3 pivot = float3(UVA.x, 1.0 - UVA.y, UVB.x);
float r = saturate(1.0 - UVB.y);
float surv = step(0.5, UVC.x);
float r2 = frac(sin(dot(pivot, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float r3 = frac(r2 * 97.13 + r * 31.7);
float t = max(T, 0.0);
float3 dir = normalize(pivot + (float3(r, r2, r3) - 0.5) * 30.0);
float dist = Speed * t * (0.5 + r3);
float keep = surv * step(r3, KeepRatio);
float distS = BurstKick * (1.0 - exp(-t * 4.0)) * (0.5 + r) + Drift * t * (0.3 + r2);
dist = lerp(dist, distS, keep);
return pivot + dir * dist * InvScale;
"""
'''
open(p, 'w', encoding='utf-8').write(t)
b = open('led_show_build.py', encoding='utf-8-sig').read()
a = """    coff = custom('LEDShowOffset', L.OFFSET_CODE, L.OFFSET_INPUTS, X0 + 1300, Y0)
    add = mk(unreal.MaterialExpressionAdd, X0 + 1700, Y0)
    conn(tr0, add, 'A'); conn(coff, add, 'B')
    out.append("wpo prop: %s" % mel.connect_material_property(add, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
"""
assert a in b
b = b.replace(a, """    cpiece = custom('LEDPieceCentre', L.PIECE_CODE, L.PIECE_INPUTS, X0 + 1300, Y0 - 500)
    pcw = mk(unreal.MaterialExpressionTransformPosition, X0 + 1600, Y0 - 500)
    pcw.set_editor_property('transform_source_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    pcw.set_editor_property('transform_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    conn(cpiece, pcw, '')
    src['PC'] = pcw; src['BurstW'] = tr0
    src['Cam'] = mk(unreal.MaterialExpressionCameraPositionWS, X0 + 900, Y0 + 600)
    coff = custom('LEDShowOffset', L.OFFSET_CODE, L.OFFSET_INPUTS, X0 + 1900, Y0)
    out.append("wpo prop: %s" % mel.connect_material_property(coff, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
""")
a = "burst=cburst.get_name(), body=bc.get_name())"
assert a in b
b = b.replace(a, "burst=cburst.get_name(), body=bc.get_name(), piece=cpiece.get_name())")
open('led_show_build.py', 'w', encoding='utf-8').write(b)
u = open('led_show_update.py', encoding='utf-8-sig').read()
a = "burst=L.BURST_CODE, body=L.BODY_CODE)"
assert a in u
open('led_show_update.py', 'w', encoding='utf-8').write(u.replace(a, "burst=L.BURST_CODE, body=L.BODY_CODE, piece=L.PIECE_CODE)"))
print('patched')
