import sys
from PIL import Image
names = sys.argv[2:]
ims = [Image.open(r"<WORK_DIR>\led_shots\%s.jpg" % n) for n in names]
cols = 3
rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (cols * 640, rows * 400))
for i, im in enumerate(ims):
    s.paste(im.crop((320, 60, 960, 460)), ((i % cols) * 640, (i // cols) * 400))
s.save(r"<WORK_DIR>\led_shots\%s" % sys.argv[1], quality=88)
