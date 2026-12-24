p = r'<WORK_DIR>\led_keys.py'
c = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in c else '\n'
def rep(a, b):
    global c
    a = a.replace('\n', nl); b = b.replace('\n', nl)
    assert a in c, a[:60]
    c = c.replace(a, b)
rep("# Key data for SQ_LEDBallShow_v03", "# Key data for SQ_LEDBallShow_v04")
rep("put('K_Lift', 0, -98.0); put('K_Lift', DROP, -168.0)",
    "# v04: the user wants the formation back at its own height even where the camera frame cuts it\nconst('K_Lift', 0, 0.0)")
rep("const('C_Phase', 0, 0.0); const('C_Radial', 0, 0); const('C_Arms', 0, 0); const('C_Random', 0, 1)\n", "")
rep("def section(b0, balance, radial, arms, rnd, phase, steps, period, decay):\n    f = beat(b0)\n",
    "# col = (C_Radial, C_Arms, C_Random, C_Phase): which balls take colour B. It only changes on a section start,\n# where every tail is cut anyway, and from bar 4 on it never changes again (each ball keeps its colour to the end).\nRINGS = (2, 0, 0, 0.25)       # rings alternate blue / red\nWEDGES = (0, 4, 0, 0.25)      # the eight wedges alternate red / blue\nRANDOM = (0, 0, 1, 0.0)       # random half of the balls\ndef section(b0, balance, radial, arms, rnd, phase, steps, period, decay, col=RANDOM):\n    f = beat(b0)\n    const('C_Radial', f, col[0]); const('C_Arms', f, col[1]); const('C_Random', f, col[2]); const('C_Phase', f, col[3])\n")
rep("section(0, ALL_RED, 1, 0, 0, -0.25, 4, 4, 1.6) ", "section(0, MIX, 1, 0, 0, -0.25, 4, 4, 1.6, RINGS) ")
rep("section(8, ALL_RED, 0, 1, 0, 0.0, 8, 4, 2.2) ", "section(8, MIX, 0, 1, 0, 0.0, 8, 4, 2.2, WEDGES) ")
rep("section(16, ALL_RED,", "section(16, MIX,")
rep("section(24, ALL_RED,", "section(24, MIX,")
rep("section(27, ALL_RED,", "section(27, MIX,")
rep("section(28, ALL_BLUE,", "section(28, MIX,")
c = c.replace("# first half: the balls are black; they flash and die away. Red throughout, blue only for the quiet bar.",
              "# first half: the balls are black; they flash and die away. Red and blue in equal shares all the way through.")
open(p, 'w', encoding='utf-8', newline='').write(c)
import importlib.util, sys
s = importlib.util.spec_from_file_location('k', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
print(sum(len(v) for v in m.SCALARS.values()), m.SCALARS['C_Radial'], m.SCALARS['C_Balance'][:4], m.SCALARS['K_Lift'])
