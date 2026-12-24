import re
p = 'led_show_code.py'
t = open(p, encoding='utf-8-sig').read()
def rep(a, b, count=1):
    global t
    assert t.count(a) >= 1, a
    t = t.replace(a, b)
rep("('C_GatePhase', 0.0), ('C_GateRadial', 0.0), ('C_GateArms', 0.0), ('C_GateRandom', 0.0), ('C_GateSharp', 0.0),",
    "('C_GatePhase', 0.0), ('C_GateRadial', 0.0), ('C_GateArms', 0.0), ('C_GateRandom', 0.0),\n    ('C_Beat', 0.0), ('C_GatePeriod', 4.0), ('C_GateSteps', 4.0), ('C_Decay', 2.0), ('C_SectionBeat', -1000.0),")
rep("MPC_REMOVE = ['K_Twist', 'C_Sparkle', 'C_SparklePhase']", "MPC_REMOVE = ['K_Twist', 'C_Sparkle', 'C_SparklePhase', 'C_GateSharp']")
rep("('GlintIntensity', 6.0, 'Look'), ('BodyTint', 0.6, 'Look'),", "('GlintIntensity', 6.0, 'Look'), ('BodyTint', 0.6, 'Look'), ('DarkBody', 0.03, 'Look'),")
rep("('PieceSizeMin', 0.15, 'Burst'), ('PieceSizeMax', 0.6, 'Burst'), ('PieceSizeBias', 2.5, 'Burst'),",
    "('PieceSizeMin', 0.08, 'Burst'), ('PieceSizeMax', 0.35, 'Burst'), ('PieceSizeBias', 2.5, 'Burst'), ('PieceShow', 0.4, 'Burst'),")
# level: per-ball envelope (flash, then fade) driven by a beat clock
rep("'C_GatePhase', 'C_GateRadial', 'C_GateArms', 'C_GateRandom', 'C_GateSharp', 'C_Twinkle', 'G_Time', 'FormationRadius']",
    "'C_GatePhase', 'C_GateRadial', 'C_GateArms', 'C_GateRandom', 'C_Beat', 'C_GatePeriod', 'C_GateSteps', 'C_Decay', 'C_SectionBeat',\n                'C_Twinkle', 'G_Time', 'FormationRadius']")
rep("""float pat2 = C_GatePhase - rn * C_GateRadial - angN * C_GateArms - r3 * C_GateRandom;
float g = pow(max(0.5 + 0.5 * cos(TAU * pat2), 0.0001), C_GateSharp);
float b = C_Brightness * (C_Base + C_Flash * g);""",
"""// every ball fires once per C_GatePeriod beats, at a slot given by its ring / angle / random number,
// then fades: level = exp(-C_Decay * beats since it fired). Hits from before the section began are ignored.
float steps = max(C_GateSteps, 1.0);
float gq = floor(frac(rn * C_GateRadial + angN * C_GateArms + r3 * C_GateRandom + C_GatePhase) * steps + 0.5) / steps;
float P = max(C_GatePeriod, 0.001);
float tau = frac(C_Beat / P - gq) * P;
float env = exp(-C_Decay * tau) * step(tau, C_Beat - C_SectionBeat + 0.001);
float b = C_Brightness * (C_Base + C_Flash * env);""")
# look: black glossy ball when the LED is off
rep("float3 hot = lerp(Col, float3(1.0, 1.0, 1.0), 0.35);", "float lit = saturate(b);\nfloat3 hot = lerp(float3(1.0, 1.0, 1.0), lerp(Col, float3(1.0, 1.0, 1.0), 0.35), lit);")
rep("e += hot * (sp1 + sp2) * HighlightIntensity * (0.35 + 0.65 * saturate(b));", "e += hot * (sp1 + sp2) * HighlightIntensity * (0.35 + 0.65 * lit);")
rep("e += Col * rim * RimIntensity * (0.3 + b);", "e += Col * rim * RimIntensity * b;")
rep("e += hot * Lvl.y * GlintIntensity;", "e += lerp(Col, float3(1.0, 1.0, 1.0), 0.2) * Lvl.y * GlintIntensity;")
# burst: fewer, smaller pieces
rep("'PieceSizeMin', 'PieceSizeMax', 'PieceSizeBias', 'K_Pulse', 'PulseScale']", "'PieceSizeMin', 'PieceSizeMax', 'PieceSizeBias', 'K_Pulse', 'PulseScale', 'PieceShow']")
rep("s *= lerp(1.0, 0.35, saturate(dist / 600.0));", "s *= lerp(1.0, 0.25, saturate(dist / 500.0));")
rep("float3 axis = normalize(float3(r2 - 0.5, r3 - 0.5, r - 0.5) + 0.001);\nfloat3 rel = (P - pivot) * s;",
    "// only PieceShow of the pieces stay; the rest shrink away inside the burst itself\nfloat rk = frac(rs * 43.7 + r2 * 5.3);\ns *= rk > PieceShow ? 1.0 - smoothstep(0.05, 0.3, t) : 1.0;\nfloat3 axis = normalize(float3(r2 - 0.5, r3 - 0.5, r - 0.5) + 0.001);\nfloat3 rel = (P - pivot) * s;")
t += '''
# base colour: near-black chrome while the LED is off, takes the ball colour as it lights
BODY_INPUTS = ['Col', 'Lvl', 'BodyTint', 'DarkBody']
BODY_CODE = r"""
return lerp(float3(DarkBody, DarkBody, DarkBody), Col * BodyTint, saturate(Lvl.x));
"""
'''
open(p, 'w', encoding='utf-8').write(t)
b = open('led_show_build.py', encoding='utf-8-sig').read()
for a, c in [("M_LEDBall_bak_v2", "M_LEDBall_bak_v3"), ("MPC_LEDBall_bak_v2", "MPC_LEDBall_bak_v3"),
             ("    bc = mk(unreal.MaterialExpressionMultiply, X0 + 2300, Y0 + 2000)\n    conn(vic, bc, 'A'); conn(src['BodyTint'], bc, 'B')\n", "    bc = custom('LEDBallBody', L.BODY_CODE, L.BODY_INPUTS, X0 + 2300, Y0 + 2000)\n"),
             ("look=clook.get_name(), burst=cburst.get_name())", "look=clook.get_name(), burst=cburst.get_name(), body=bc.get_name())")]:
    assert a in b, a
    b = b.replace(a, c)
open('led_show_build.py', 'w', encoding='utf-8').write(b)
u = open('led_show_update.py', encoding='utf-8-sig').read()
a = "look=L.LOOK_CODE, burst=L.BURST_CODE)"
assert a in u
open('led_show_update.py', 'w', encoding='utf-8').write(u.replace(a, "look=L.LOOK_CODE, burst=L.BURST_CODE, body=L.BODY_CODE)"))
import led_show_code as L
print(len(L.MPC_SCALARS), len(L.MAT_SCALARS), 'ok')
