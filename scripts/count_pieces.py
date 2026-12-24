import sys
import numpy as np
from PIL import Image
from scipy import ndimage
root = r"<UE_PROJECT_DIR>\Saved\MovieRenders"
for f in (1380, 1420, 1500, 1650, 1760, 1830, 1850):
    r = []
    for d in ("v01_20261130_08.26.29", "v01_20261130_09.06.22"):
        a = np.asarray(Image.open(r"%s\%s\LS_stage_LEDdraft_v03.Layer1.%04d.jpeg" % (root, d, f)).convert("RGB")).astype(int)
        R, G, B = a[..., 0], a[..., 1], a[..., 2]
        # red or blue pieces: saturated, not fire-yellow / white lights
        m = ((R > 90) & (G < R * 0.55) & (B < R * 0.7)) | ((B > 90) & (R < B * 0.6) & (G < B * 0.8))
        lab, n = ndimage.label(m)
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        r.append((n, int(m.sum()), int((sizes > 40).sum())))
    print(f, "old blobs/pixels/big:", r[0], "new:", r[1], "ratio blobs %.2f pixels %.2f" % (r[1][0] / max(r[0][0], 1), r[1][1] / max(r[0][1], 1)))
