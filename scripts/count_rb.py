import numpy as np
from PIL import Image
d = r"<UE_PROJECT_DIR>\Saved\MovieRenders\v01_20261130_13.03.10\LS_stage_LEDdraft_v04.Layer1.%04d.jpeg"
tot = [0, 0]
for lo, hi, name in [(120, 326, "bars0-1"), (326, 531, "bars2-3"), (531, 737, "bars4-5"), (737, 840, "bar6"), (840, 943, "bar7")]:
    r = b = 0
    for f in range(lo, hi, 3):
        a = np.asarray(Image.open(d % f).convert("RGB")).astype(int)[:330, 900:1660]   # ball formation area at the top of the frame
        R, G, B = a[..., 0], a[..., 1], a[..., 2]
        r += int(((R > 110) & (G < R * 0.45) & (B < R * 0.5)).sum())
        b += int(((B > 110) & (R < B * 0.5) & (G < B * 0.7)).sum())
    tot[0] += r; tot[1] += b
    print(name, "red px", r, "blue px", b, "blue share %.2f" % (b / max(r + b, 1)))
print("first half blue share %.2f" % (tot[1] / max(sum(tot), 1)))
