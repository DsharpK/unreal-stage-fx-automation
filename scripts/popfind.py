import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
# usage: popfind.py <render dir name> <out name> f0 f1 [f2 ...]   -> marks blobs that exist in one frame and not in the neighbour
root = r"<UE_PROJECT_DIR>\Saved\MovieRenders\%s\LS_stage_LEDdraft_v04.Layer1.%04d.jpeg"
d, name = sys.argv[1], sys.argv[2]
fr = [int(x) for x in sys.argv[3:]]
def load(f): return np.asarray(Image.open(root % (d, f)).convert('RGB')).astype(int)
def blobs(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    m = ((R > 110) & (G < R * 0.5) & (B < R * 0.55)) | ((B > 110) & (R < B * 0.55) & (G < B * 0.75))
    lab, n = ndimage.label(m)
    s = ndimage.sum(m, lab, range(1, n + 1)); c = ndimage.center_of_mass(m, lab, range(1, n + 1))
    return [(x, y, k) for (y, x), k in zip(c, s) if 12 < k < 700]
imgs = [load(f) for f in fr]
bl = [blobs(a) for a in imgs]
sheet = Image.new('RGB', (2560, 1080 * len(fr) // 2 + 1))
for i, f in enumerate(fr):
    im = Image.fromarray(imgs[i].astype('uint8'))
    dr = ImageDraw.Draw(im)
    new = []; gone = []
    if i > 0:
        new = [b for b in bl[i] if not any(abs(b[0] - p[0]) < 22 and abs(b[1] - p[1]) < 22 for p in bl[i - 1])]
    if i < len(fr) - 1:
        gone = [b for b in bl[i] if not any(abs(b[0] - p[0]) < 22 and abs(b[1] - p[1]) < 22 for p in bl[i + 1])]
    for x, y, k in new: dr.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(0, 255, 0), width=2)
    for x, y, k in gone: dr.rectangle((x - 20, y - 20, x + 20, y + 20), outline=(255, 255, 0), width=2)
    print(f, 'blobs', len(bl[i]), 'new', len(new), 'gone-next', len(gone), [(int(x), int(y)) for x, y, k in new][:14])
    im.save(r"<WORK_DIR>\led_shots\%s_%d.jpg" % (name, f), quality=88)
