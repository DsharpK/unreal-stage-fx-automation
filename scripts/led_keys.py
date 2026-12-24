# Key data for SQ_LEDBallShow_v04 (frames at 60 fps, LS_stage time).
# Beat grid from BeatCube_Metronome: beat 0 = frame 120, 25.7143 frames per beat (BPM 140), 4 beats per bar.
# v03: black balls that flash and fade (per-ball envelope driven by C_Beat), no colour switching;
#      from the drop on every ball keeps one colour and only its level changes; formation kept inside the camera frame.
BEAT0, BPF = 120.0, 60.0 * 60.0 / 140.0
def beat(b): return int(round(BEAT0 + BPF * b))
def bar(k): return beat(4 * k)

DROP = bar(6)        # 737: power cut (v05: moved up from bar 8 = 943 on the user's request)
FLOAT = bar(10)      # 1149: weightless lift starts
BURST = 1354         # user's BurstA/BurstB keys in LS_stage start here (bar 12)
END = 1858

RED = (1.0, 0.03, 0.02)
BLUE = (0.02, 0.16, 1.0)

S, C = {}, {}
def put(ch, f, v, i='L'):
    S.setdefault(ch, {})[int(f)] = (v, i)
def const(ch, f, v):
    put(ch, f, v, 'C')
def hit(ch, f, peak, dur=22):
    d = S.setdefault(ch, {})
    if (f - 1) not in d:
        prev = [k for k in d if k < f]
        if not prev or d[max(prev)][0] == 0:
            d[f - 1] = (0.0, 'L')
    d[f] = (peak, 'L'); d[f + int(dur * 0.35)] = (peak * 0.4, 'L'); d[f + dur] = (0.0, 'L')

# ================= motion (unchanged from v02 except the height) =================
WAVE_RATE = 0.2
put('K_WaveAmp', 0, 0); put('K_WaveAmp', bar(0), 0); put('K_WaveAmp', bar(2), 12); put('K_WaveAmp', bar(5), 18)
const('K_WaveRadial', 0, 0.75); const('K_WaveArms', 0, 1)
put('K_WavePhase', 0, 0); put('K_WavePhase', DROP, WAVE_RATE * DROP / 60.0)
const('K_WaveRate', 0, WAVE_RATE)
put('K_Spread', 0, 1.0); put('K_Spread', bar(2), 1.0); put('K_Spread', DROP, 1.12)
# The camera rises and tilts down, so the formation is lowered slowly to stay whole inside the frame
# (top of the formation is z 580; from the camera keys it needs about -80 at frame 0, -116 at 300, -141 at 600, -159 at 934).
# v04: the user wants the formation back at its own height even where the camera frame cuts it
const('K_Lift', 0, 0.0)
def spin_rate(f):
    if f < bar(2): return 0.0
    if f < bar(4): return 10.0 * (f - bar(2)) / float(bar(4) - bar(2))
    if f < bar(5): return 10.0
    return 10.0 + 12.0 * min(1.0, (f - bar(5)) / float(DROP - bar(5)))
a = 0.0
put('K_Spin', 0, 0.0)
for f in range(bar(2), DROP + 1):
    if (f - bar(2)) % 6 == 0 or f == DROP:
        put('K_Spin', f, a)
    a += spin_rate(f) / 60.0
const('K_SpinRate', 0, spin_rate(DROP))

# ================= light =================
C['C_ColorA'] = [(0, RED, 'C')]
C['C_ColorB'] = [(0, BLUE, 'C')]
put('C_Beat', 0, -BEAT0 / BPF); put('C_Beat', END, (END - BEAT0) / BPF)       # beat clock, 1 per beat

# col = (C_Radial, C_Arms, C_Random, C_Phase): which balls take colour B. It only changes on a section start,
# where every tail is cut anyway, and from bar 4 on it never changes again (each ball keeps its colour to the end).
RINGS = (2, 0, 0, 0.25)       # rings alternate blue / red
WEDGES = (0, 4, 0, 0.25)      # the eight wedges alternate red / blue
RANDOM = (0, 0, 1, 0.0)       # random half of the balls
def section(b0, balance, radial, arms, rnd, phase, steps, period, decay, col=RANDOM):
    f = beat(b0)
    const('C_Radial', f, col[0]); const('C_Arms', f, col[1]); const('C_Random', f, col[2]); const('C_Phase', f, col[3])
    const('C_SectionBeat', f, float(b0)); const('C_Balance', f, balance)
    const('C_GateRadial', f, radial); const('C_GateArms', f, arms); const('C_GateRandom', f, rnd); const('C_GatePhase', f, phase)
    const('C_GateSteps', f, steps); const('C_GatePeriod', f, period); const('C_Decay', f, decay)
ALL_RED, ALL_BLUE, MIX = 1.01, 0.0, 0.5

# first half: the balls are black; they flash and die away. Red and blue in equal shares all the way through.
const('C_Base', 0, 0.0); const('C_Flash', 0, 1.0); const('C_Brightness', 0, 1.8)
section(0, MIX, 1, 0, 0, -0.25, 4, 4, 1.6, RINGS)        # bars 0-1: one ring per beat, travelling outward
section(8, MIX, 0, 1, 0, 0.0, 8, 4, 2.2, WEDGES)          # bars 2-3: a wedge of light steps round, an eighth of a turn per eighth note
section(16, MIX, 0, 0, 1, 0.0, 8, 4, 2.5)         # bar 4: every ball fires once a bar on a random eighth note
section(20, MIX, 0, 0, 0, 0.0, 1, 1, 2.0)         # bar 5: all together on every beat
section(23, MIX, 0, 0, 0, 0.0, 1, 0.25, 6.0)      #   last beat: sixteenth-note stutter

# DROP: power cut. From here every ball has one fixed colour (random half red, half blue); only the level changes.
section(24, MIX, 0, 0, 1, 0.0, 4, 4, 1.5)             # each ball fires once a bar, on a random beat
const('C_Base', DROP, 0.25)
for f, v in [(DROP - 1, 1.8), (DROP, 0.0), (DROP + 3, 1.0), (DROP + 5, 0.0), (DROP + 9, 0.5), (DROP + 12, 0.0), (DROP + 24, 1.4)]:
    put('C_Brightness', f, v)
put('C_Flash', DROP, 0.3); put('C_Flash', FLOAT - 1, 1.0)                    # the flashes come back gradually on the floor

# weightless: the whole field pulses together every two beats, growing toward the burst
section(40, MIX, 0, 0, 0, 0.0, 1, 2, 1.5)
put('C_Flash', FLOAT, 0.6); put('C_Flash', BURST - 1, 1.2)
put('C_Base', FLOAT, 0.25); put('C_Base', BURST - 1, 0.5)

# burst and after: same colours, pieces glitter on their own, the beat is a light accent plus the scale pulse
section(48, MIX, 0, 0, 1, 0.0, 4, 4, 1.5)
const('C_Base', BURST, 0.45); const('C_Flash', BURST, 0.8)
put('C_Brightness', BURST, 1.4); put('C_Brightness', END, 1.1)
put('C_Twinkle', 0, 0.0); put('C_Twinkle', BURST - 1, 0.0); put('C_Twinkle', BURST + 8, 1.0)
put('K_Pulse', 0, 0.0)
b = 48
while beat(b) < END - 20:
    hit('K_Pulse', beat(b), 1.0 if b % 4 == 0 else 0.6, dur=16)
    b += 1

# ================= second half =================
put('F_Time', 0, 0); put('F_Time', DROP, 0); put('F_Time', END, (END - DROP) / 60.0)
put('G_Time', 0, 0); put('G_Time', FLOAT, 0); put('G_Time', END, (END - FLOAT) / 60.0)
const('G_Float', 0, 0.0); const('G_Float', FLOAT, 1.0)

SCALARS = {k: [(f, v, i) for f, (v, i) in sorted(d.items())] for k, d in S.items()}
COLORS = C
