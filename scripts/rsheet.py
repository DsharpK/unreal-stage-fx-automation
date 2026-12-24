import sys
from PIL import Image
d = sys.argv[1] + r"\LS_stage_LEDdraft_v04.Layer1.%04d.jpeg"
out = sys.argv[2]
mode = sys.argv[3]
fr = [int(x) for x in sys.argv[4:]]
cols = 4
rows = (len(fr) + cols - 1) // cols
if mode == "full":
    w, h = 640, 360
    s = Image.new("RGB", (cols * w, rows * h))
    for i, f in enumerate(fr):
        s.paste(Image.open(d % f).resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
else:
    cx, cy = [int(v) for v in mode.split(",")]
    w, h = 640, 400
    s = Image.new("RGB", (cols * w, rows * h))
    for i, f in enumerate(fr):
        s.paste(Image.open(d % f).crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)), ((i % cols) * w, (i // cols) * h))
s.save(r"<WORK_DIR>\led_shots\%s" % out, quality=88)
