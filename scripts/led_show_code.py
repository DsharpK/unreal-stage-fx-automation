# Shared definitions for the LED ball show material, version 2 (imported by the build / update scripts)
MAT = '/Game/04_FX/LEDball/M_LEDBall'
MPC = '/Game/04_FX/LEDball/MPC_LEDBall'

# MPC scalars keyed from Sequencer: name -> default
MPC_SCALARS = [
    # formation motion
    ('K_WaveAmp', 0.0), ('K_WavePhase', 0.0), ('K_WaveRadial', 1.0), ('K_WaveArms', 0.0),
    ('K_Spread', 1.0), ('K_Spin', 0.0), ('K_Lift', 0.0), ('K_Pulse', 0.0),
    ('K_WaveRate', 0.0), ('K_SpinRate', 0.0),          # motion that carries on after the keys are frozen at the drop
    # light
    ('C_Brightness', 1.0), ('C_Base', 1.0), ('C_Flash', 0.0),
    ('C_Phase', 0.0), ('C_Radial', 0.0), ('C_Arms', 0.0), ('C_Random', 1.0), ('C_Balance', 0.5),
    ('C_GatePhase', 0.0), ('C_GateRadial', 0.0), ('C_GateArms', 0.0), ('C_GateRandom', 0.0),
    ('C_Beat', 0.0), ('C_GatePeriod', 4.0), ('C_GateSteps', 4.0), ('C_Decay', 2.0), ('C_SectionBeat', -1000.0),
    ('C_Twinkle', 0.0),
    # second half
    ('F_Time', 0.0), ('G_Float', 0.0), ('G_Time', 0.0),
]
MPC_VECTORS = [('C_ColorA', (1.0, 0.03, 0.02, 1.0)), ('C_ColorB', (0.02, 0.10, 1.0, 1.0))]
MPC_REMOVE = ['K_Twist', 'C_Sparkle', 'C_SparklePhase', 'C_GateSharp']

# Material scalar parameters (constants, tunable per instance): name, default, group
MAT_SCALARS = [
    ('FloorZ', 52.5, 'Show'), ('Gravity', 980.0, 'Show'), ('Restitution', 0.4, 'Show'), ('FallStagger', 0.2, 'Show'),
    ('FallSpread', 30.0, 'Show'), ('Inertia', 1.5, 'Show'),
    ('RollSpeed', 150.0, 'Show'), ('RollFriction', 0.7, 'Show'), ('RollLimit', 420.0, 'Show'), ('BallRadius', 2.5, 'Show'),
    ('FloatHeightMin', 90.0, 'Show'), ('FloatHeightMax', 380.0, 'Show'), ('FloatDrift', 10.0, 'Show'), ('FloatSwirl', 8.0, 'Show'),
    ('LiftStagger', 1.2, 'Show'), ('LiftTau', 2.0, 'Show'), ('FloatSpin', 0.6, 'Show'),
    ('PulseScale', 0.6, 'Show'), ('FormationRadius', 160.0, 'Show'),
    ('GlowIntensity', 4.0, 'Look'), ('GlowFalloff', 1.6, 'Look'), ('EdgeLevel', 0.12, 'Look'),
    ('HighlightIntensity', 3.0, 'Look'), ('HighlightPower', 40.0, 'Look'), ('RimIntensity', 0.5, 'Look'),
    ('GlintIntensity', 6.0, 'Look'), ('BodyTint', 0.6, 'Look'), ('DarkBody', 0.03, 'Look'),
    ('PieceSizeMin', 0.08, 'Burst'), ('PieceSizeMax', 0.35, 'Burst'), ('PieceSizeBias', 2.5, 'Burst'), ('PieceShow', 0.4, 'Burst'), ('PieceBallShow', 1.0, 'Burst'), ('PieceResidual', 0.13, 'Burst'), ('NearFadeStart', 150.0, 'Burst'), ('NearFadeEnd', 500.0, 'Burst'),
    # blob shadow copy of the balls (MI_LEDBall_Shadow_*): the same motion, flattened onto the stage floor
    ('ShadowMode', 0.0, 'Shadow'), ('ShadowZ', 50.4, 'Shadow'), ('ShadowOpacity', 0.3, 'Shadow'), ('ShadowRadius', 496.0, 'Shadow'), ('ShadowSize', 1.5, 'Shadow'),
]

PRE = r"""
float3 p0 = Piv;
float rad = length(p0.xy);
float ang = atan2(p0.y, p0.x);
// The random numbers must be identical in every render pass. The pivot differs by float noise between the main pass and
// a shadow pass (different view translation), which gave every ball other random numbers in its shadow, so hash a snapped pivot.
float3 pq = floor(p0 / 2.7 + 0.137);
float r1 = frac(sin(dot(pq, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float r2 = frac(sin(dot(pq, float3(39.346, 11.135, 83.155))) * 24634.6345);
float r3 = frac(sin(dot(pq, float3(73.156, 52.235, 9.151))) * 17431.213);
float r4 = frac(sin(dot(pq, float3(27.619, 91.733, 55.397))) * 35871.917);
float TAU = 6.2831853;
float rn = rad / max(FormationRadius, 1.0);
float angN = ang / TAU + 0.5;
"""

OFFSET_INPUTS = ['Piv', 'WP',
                 'K_WaveAmp', 'K_WavePhase', 'K_WaveRadial', 'K_WaveArms', 'K_Spread', 'K_Spin', 'K_Lift', 'K_WaveRate', 'K_SpinRate',
                 'F_Time', 'G_Float', 'G_Time',
                 'FloorZ', 'Gravity', 'Restitution', 'FallStagger', 'FallSpread', 'Inertia', 'RollSpeed', 'RollFriction', 'RollLimit', 'BallRadius',
                 'FloatHeightMin', 'FloatHeightMax', 'FloatDrift', 'FloatSwirl', 'LiftStagger', 'LiftTau', 'FloatSpin', 'FormationRadius',
                 'PC', 'BurstW', 'Cam', 'NearFadeStart', 'NearFadeEnd', 'UVA', 'UVB', 'T', 'PieceResidual',
                 'ShadowMode', 'ShadowZ', 'ShadowRadius', 'ShadowSize']

OFFSET_CODE = PRE + r"""
// ---- formation. After the drop the keys are frozen and K_WaveRate / K_SpinRate carry the motion on
//      until this ball's own release time, so a ball is released while it is still moving ----
float tRel = r1 * FallStagger;
float tf = F_Time - tRel;
float te = min(max(F_Time, 0.0), tRel);
float3 pe0 = p0;
float3 pe1 = p0;
for (int k = 0; k < 2; k++)
{
    float tk = te + k * 0.02;
    float wave = sin(TAU * (K_WavePhase + K_WaveRate * tk - rn * K_WaveRadial - angN * K_WaveArms));
    float yaw = radians(K_Spin + K_SpinRate * tk);
    float cs = cos(yaw);
    float sn = sin(yaw);
    float3 q = float3((p0.x * cs - p0.y * sn) * K_Spread, (p0.x * sn + p0.y * cs) * K_Spread, p0.z + K_Lift + K_WaveAmp * wave);
    if (k == 0) { pe0 = q; } else { pe1 = q; }
}
float3 pos = pe0;

// ---- power cut: ballistic fall with the velocity the ball had, bounce, roll (stateless, function of F_Time) ----
float rollAng = 0.0;
float3 rollAxis = float3(1.0, 0.0, 0.0);
if (tf > 0.0)
{
    float a1 = r4 * TAU;
    float2 d1 = float2(cos(a1), sin(a1));
    float3 v0 = (pe1 - pe0) / 0.02 * Inertia;
    float2 vh = v0.xy + d1 * FallSpread * r2;
    float vz = v0.z;
    float h = max(pos.z - FloorZ, 0.0);
    float t0 = (vz + sqrt(vz * vz + 2.0 * Gravity * h)) / Gravity;
    float e = Restitution * (0.7 + 0.6 * r3);
    float z = 0.0;
    float tr = 0.0;
    if (tf < t0)
    {
        z = h + vz * tf - 0.5 * Gravity * tf * tf;
    }
    else
    {
        float tt = tf - t0;
        tr = tt;
        float v = (Gravity * t0 - vz) * e;
        for (int i = 0; i < 6; i++)
        {
            float T = 2.0 * v / Gravity;
            if (tt < T) { z = v * tt - 0.5 * Gravity * tt * tt; break; }
            tt -= T;
            v *= e;
        }
    }
    float2 land = pos.xy + vh * t0;
    float a2 = r2 * TAU;
    float2 vr = vh * 0.7 + float2(cos(a2), sin(a2)) * RollSpeed * (0.2 + r3);
    float2 fin = land + vr / max(RollFriction, 0.01);
    float fl = length(fin);
    fin *= min(1.0, RollLimit / max(fl, 1.0));
    float u = 1.0 - exp(-RollFriction * tr);
    float2 xy = tf < t0 ? pos.xy + vh * tf : lerp(land, fin, u);
    float2 rd = fin - land;
    float rl = length(rd);
    float2 rdir = rl > 0.001 ? rd / rl : d1;
    rollAxis = float3(-rdir.y, rdir.x, 0.0);
    rollAng = (rl * u + length(vh) * min(tf, t0) * 0.3) / max(BallRadius, 0.1);
    pos = float3(xy, FloorZ + z);
}

// ---- weightless lift: added on top of whatever the ball is doing, never comes to rest ----
float tl = max(G_Time - r4 * LiftStagger, 0.0);
float s = G_Float * tl * tl / (tl * tl + LiftTau * LiftTau);
float sw = radians(FloatSwirl) * tl * s * (0.4 + 1.2 * r3);
float cw = cos(sw);
float sw2 = sin(sw);
pos = float3(pos.x * cw - pos.y * sw2, pos.x * sw2 + pos.y * cw, pos.z + lerp(FloatHeightMin, FloatHeightMax, r2) * s);
pos += FloatDrift * s * float3(sin(G_Time * 0.7 + r1 * TAU), sin(G_Time * 0.9 + r3 * TAU), sin(G_Time * 0.5 + r4 * TAU));

// ---- rotate the ball around its own centre (rolling, slow tumble while floating) ----
float3 rel = WP - p0;
float3 rr = rel;
float c1 = cos(rollAng);
float s1 = sin(rollAng);
rr = rr * c1 + cross(rollAxis, rr) * s1 + rollAxis * dot(rollAxis, rr) * (1.0 - c1);
float3 ax2 = normalize(float3(r1 - 0.5, r2 - 0.5, r3 - 0.5) + 0.001);
float a3 = tl * FloatSpin * (r4 - 0.5) * 2.0 * s;
float c2 = cos(a3);
float s2 = sin(a3);
rr = rr * c2 + cross(ax2, rr) * s2 + ax2 * dot(ax2, rr) * (1.0 - c2);
// After the burst the pieces seen in the air ARE this rotation term: the burst node shrinks every piece to a point
// and (rr - rel) gives it back a size of about the rotation delta. PieceResidual is the fraction of pieces that keep it;
// the others stay collapsed (invisible). Random per piece and per ball.
float3 pv = float3(UVA.x, 1.0 - UVA.y, UVB.x);
float hp = frac(sin(dot(pv, float3(91.345, 47.853, 12.345)) + dot(pq, float3(0.6171, 0.2341, 0.4785))) * 43758.5453);
float showRot = (T > 0.0 && hp > PieceResidual) ? 0.0 : 1.0;
float3 off = (pos - p0) + (rr - rel) * showRot;
// anything that drifts close to the camera shrinks around its own piece centre, so no piece fills the frame
float3 cW = PC + (pos - p0);
float kc = smoothstep(NearFadeStart, NearFadeEnd, distance(cW, Cam));
float3 vF = WP + BurstW + off;
float3 vOut = cW + (vF - cW) * kc;
if (ShadowMode > 0.5)
{
    // blob shadow: the same vertex dropped straight down onto the stage floor, a little larger than the ball / piece
    float3 anchor = T > 0.0 ? cW : pos;
    // after the burst the pieces are a few millimetres across and high in the air: their shadows fade out with the burst
    float2 sxy = anchor.xy + (vF.xy - anchor.xy) * ShadowSize * (1.0 - smoothstep(0.02, 0.45, T));
    float sz = ShadowZ;
    // hidden per ball / per piece (never per vertex, that would stretch triangles): everything collapses to one point
    if (length(anchor.xy) > ShadowRadius - 8.0) { sxy = anchor.xy; sz = -2000.0; }
    vOut = float3(sxy, sz);
}
return vOut - WP;
"""

# which of the two colours a ball takes: never a blend, so the hue stays inside the two families
COLOR_INPUTS = ['Piv', 'C_ColorA', 'C_ColorB', 'C_Phase', 'C_Radial', 'C_Arms', 'C_Random', 'C_Balance', 'FormationRadius']
COLOR_CODE = PRE + r"""
float pat = frac(C_Phase + rn * C_Radial + angN * C_Arms + r1 * C_Random);
return pat >= C_Balance ? C_ColorB.rgb : C_ColorA.rgb;
"""

# x = LED level, y = glint (per piece, after the burst)
LEVEL_INPUTS = ['Piv', 'UVA', 'UVB', 'C_Brightness', 'C_Base', 'C_Flash',
                'C_GatePhase', 'C_GateRadial', 'C_GateArms', 'C_GateRandom', 'C_Beat', 'C_GatePeriod', 'C_GateSteps', 'C_Decay', 'C_SectionBeat',
                'C_Twinkle', 'G_Time', 'FormationRadius']
LEVEL_CODE = PRE + r"""
// every ball fires once per C_GatePeriod beats, at a slot given by its ring / angle / random number,
// then fades: level = exp(-C_Decay * beats since it fired). Hits from before the section began are ignored.
float steps = max(C_GateSteps, 1.0);
float gq = floor(frac(rn * C_GateRadial + angN * C_GateArms + r3 * C_GateRandom + C_GatePhase) * steps + 0.5) / steps;
float P = max(C_GatePeriod, 0.001);
float tau = frac(C_Beat / P - gq) * P;
float env = exp(-C_Decay * tau) * step(tau, C_Beat - C_SectionBeat + 0.001);
float b = C_Brightness * (C_Base + C_Flash * env);
float3 pivL = float3(UVA.x, 1.0 - UVA.y, UVB.x);
float rp = frac(sin(dot(pivL, float3(12.9898, 78.233, 37.719))) * 43758.5453 + r1 * 17.31);
float rq = frac(rp * 91.7 + r3 * 3.17);
float tw = pow(0.5 + 0.5 * sin(TAU * (G_Time * (0.5 + 2.0 * rp) + rq)), 14.0);
b *= lerp(1.0, 0.25 + 1.5 * rq, saturate(C_Twinkle));
return float3(max(b, 0.0), C_Twinkle * tw, 0.0);
"""

# pixel: lit-from-inside glass body (dark edge), two fixed highlights and a thin rim so a few-pixel ball still reads as a sphere
LOOK_INPUTS = ['N', 'V', 'Col', 'Lvl', 'GlowIntensity', 'GlowFalloff', 'EdgeLevel', 'HighlightIntensity', 'HighlightPower', 'RimIntensity', 'GlintIntensity']
LOOK_CODE = r"""
float3 n = normalize(N);
float3 v = normalize(V);
float ndv = saturate(dot(n, v));
float3 up = float3(0.0, 0.0, 1.0);
float3 rt = normalize(cross(up, v) + 0.0001);
float3 L1 = normalize(v * 0.55 + up * 0.7 - rt * 0.45);
float3 L2 = normalize(v * 0.3 - up * 0.8 + rt * 0.5);
float sp1 = pow(saturate(dot(n, normalize(L1 + v))), HighlightPower);
float sp2 = pow(saturate(dot(n, normalize(L2 + v))), HighlightPower * 0.35) * 0.25;
float body = lerp(EdgeLevel, 1.0, pow(ndv, GlowFalloff));
float rim = pow(1.0 - ndv, 3.0);
float b = Lvl.x;
float lit = saturate(b);
float3 hot = lerp(float3(1.0, 1.0, 1.0), lerp(Col, float3(1.0, 1.0, 1.0), 0.35), lit);
float3 e = Col * b * GlowIntensity * body;
e += hot * (sp1 + sp2) * HighlightIntensity * (0.35 + 0.65 * lit);
e += Col * rim * RimIntensity * b;
e += lerp(Col, float3(1.0, 1.0, 1.0), 0.2) * Lvl.y * GlintIntensity;
return e;
"""

# replaces the old LEDBallBurst node: same flight, plus random piece size and the beat pulse (after the burst only)
BURST_INPUTS = ['UVA', 'P', 'T', 'PieceScale', 'InvScale', 'Speed', 'KeepRatio', 'BurstKick', 'Drift', 'RotSpeed', 'UVB', 'UVC',
                'PieceSizeMin', 'PieceSizeMax', 'PieceSizeBias', 'K_Pulse', 'PulseScale', 'PieceShow', 'PieceBallShow', 'Piv']
BURST_SRC = {'UVA': 'MaterialExpressionTextureCoordinate_0', 'UVB': 'MaterialExpressionTextureCoordinate_1', 'UVC': 'MaterialExpressionTextureCoordinate_2',
             'P': 'MaterialExpressionPreSkinnedPosition_0', 'T': 'MaterialExpressionAdd_1', 'PieceScale': 'MaterialExpressionCollectionParameter_2',
             'InvScale': 'MaterialExpressionDivide_0', 'Speed': 'MaterialExpressionScalarParameter_1', 'KeepRatio': 'MaterialExpressionScalarParameter_2',
             'BurstKick': 'MaterialExpressionScalarParameter_3', 'Drift': 'MaterialExpressionScalarParameter_4', 'RotSpeed': 'MaterialExpressionScalarParameter_5'}
BURST_CODE = r"""
float3 pivot = float3(UVA.x, 1.0 - UVA.y, UVB.x);
float r = saturate(1.0 - UVB.y);
float surv = step(0.5, UVC.x);
float r2 = frac(sin(dot(pivot, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float r3 = frac(r2 * 97.13 + r * 31.7);
float rs = frac(r2 * 57.31 + r * 13.7 + r3 * 7.9);
float t = max(T, 0.0);
float3 dir = normalize(pivot + (float3(r, r2, r3) - 0.5) * 30.0);
float delay = max(r2 - 0.7, 0.0) / 0.3 * 0.3333;
float s = 1.0 - smoothstep(0.5 + delay, 1.0 + delay, t);
float dist = Speed * t * (0.5 + r3);
float keep = surv * step(r3, KeepRatio);
float distS = BurstKick * t * (0.5 + r) + Drift * t * (0.3 + r2);   // linear in T: the BurstA/BurstB key curve IS the flight curve
float ang = RotSpeed * t * (r - 0.5) * 2.0 * keep;
float grow = smoothstep(0.0, 0.12, t);
float sz = lerp(1.0, lerp(PieceSizeMin, PieceSizeMax, pow(rs, PieceSizeBias)) * (1.0 + PulseScale * K_Pulse), grow);
s = lerp(s, lerp(1.0, PieceScale, grow), keep) * sz;
dist = lerp(dist, distS, keep);
s *= lerp(1.0, 0.25, saturate(dist / 450.0)) * (1.0 - smoothstep(450.0, 800.0, dist));   // pieces that fly far (toward the camera) get smaller
// only PieceShow of the pieces stay; the rest shrink away inside the burst itself
float rk = frac(rs * 43.7 + r2 * 5.3);
// rk only depends on the piece inside the mesh (few distinct values), so the per-ball random rb does the real thinning
float rb = frac(sin(dot(floor(Piv / 2.7 + 0.137), float3(61.713, 23.417, 47.853))) * 28461.371);
s *= (rk > PieceShow || rb > PieceBallShow) ? 1.0 - smoothstep(0.05, 0.3, t) : 1.0;
float3 axis = normalize(float3(r2 - 0.5, r3 - 0.5, r - 0.5) + 0.001);
float3 rel = (P - pivot) * s;
float c = cos(ang);
float sn = sin(ang);
rel = rel * c + cross(axis, rel) * sn + axis * dot(axis, rel) * (1.0 - c);
float3 newP = pivot + rel + dir * dist * InvScale;
return newP - P;
"""

# base colour: near-black chrome while the LED is off, takes the ball colour as it lights
BODY_INPUTS = ['Col', 'Lvl', 'BodyTint', 'DarkBody']
BODY_CODE = r"""
return lerp(float3(DarkBody, DarkBody, DarkBody), Col * BodyTint, saturate(Lvl.x));
"""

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
float distS = BurstKick * t * (0.5 + r) + Drift * t * (0.3 + r2);
dist = lerp(dist, distS, keep);
return pivot + dir * dist * InvScale;
"""

# screen-door transparency for the blob shadows (temporal dither, the same idea as DitherTemporalAA)
DITHER_CODE = r"""
float2 sp = Parameters.SvPosition.xy + ResolvedView.StateFrameIndexMod8 * float2(32.665, 11.815);
float n = frac(52.9829189 * frac(dot(sp, float2(0.06711056, 0.00583715))));
float a = n < ShadowOpacity ? 1.0 : 0.0;
return float3(a, a, a);
"""
