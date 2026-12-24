import re
p = r'<WORK_DIR>\led_show_code.py'
c = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in c else '\n'
a = c.index('// the burst displacement is rotated with the ball too')
b = c.index('return (cW + (vF - cW) * kc) - WP;')
new = nl.join([
 "float3 rel = WP - p0;",
 "float3 rr = rel;",
 "float c1 = cos(rollAng);",
 "float s1 = sin(rollAng);",
 "rr = rr * c1 + cross(rollAxis, rr) * s1 + rollAxis * dot(rollAxis, rr) * (1.0 - c1);",
 "float3 ax2 = normalize(float3(r1 - 0.5, r2 - 0.5, r3 - 0.5) + 0.001);",
 "float a3 = tl * FloatSpin * (r4 - 0.5) * 2.0 * s;",
 "float c2 = cos(a3);",
 "float s2 = sin(a3);",
 "rr = rr * c2 + cross(ax2, rr) * s2 + ax2 * dot(ax2, rr) * (1.0 - c2);",
 "// After the burst the pieces seen in the air ARE this rotation term: the burst node shrinks every piece to a point",
 "// and (rr - rel) gives it back a size of about the rotation delta. PieceResidual is the fraction of pieces that keep it;",
 "// the others stay collapsed (invisible). Random per piece and per ball.",
 "float3 pv = float3(UVA.x, 1.0 - UVA.y, UVB.x);",
 "float hp = frac(sin(dot(pv, float3(91.345, 47.853, 12.345)) + dot(p0, float3(0.6171, 0.2341, 0.4785))) * 43758.5453);",
 "float showRot = (T > 0.0 && hp > PieceResidual) ? 0.0 : 1.0;",
 "float3 off = (pos - p0) + (rr - rel) * showRot;",
 "// anything that drifts close to the camera shrinks around its own piece centre, so no piece fills the frame",
 "float3 cW = PC + (pos - p0);",
 "float kc = smoothstep(NearFadeStart, NearFadeEnd, distance(cW, Cam));",
 "float3 vF = WP + BurstW + off;",
 ""])
c = c[:a] + new + c[b:]
c = c.replace("'PC', 'BurstW', 'Cam', 'NearFadeStart', 'NearFadeEnd']", "'PC', 'BurstW', 'Cam', 'NearFadeStart', 'NearFadeEnd', 'UVA', 'UVB', 'T', 'PieceResidual']")
c = c.replace("('PieceBallShow', 1.0, 'Burst'),", "('PieceBallShow', 1.0, 'Burst'), ('PieceResidual', 0.5, 'Burst'),")
open(p, 'w', encoding='utf-8', newline='').write(c)
import ast; ast.parse(c); print('ok', 'PieceResidual' in c, c.count('showRot'))
