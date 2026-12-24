"""usage: python sheet.py out.jpg cols name1 name2 ...  [crop via env CROP=x0,y0,x1,y1]"""
import sys, os
from PIL import Image
d = r'<WORK_DIR>\led_shots'
out, cols, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
crop = os.environ.get('CROP')
ims = []
for n in names:
    p = os.path.join(d, n + '.jpg')
    if not os.path.exists(p):
        print('missing', n); continue
    im = Image.open(p)
    if crop:
        im = im.crop(tuple(int(v) for v in crop.split(',')))
    ims.append(im)
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims):
    s.paste(im, ((i % cols) * w, (i // cols) * h))
if s.size[0] > 1800:
    s = s.resize((1800, int(s.size[1] * 1800 / s.size[0])))
s.save(os.path.join(d, out), quality=85)
print('sheet', s.size)
