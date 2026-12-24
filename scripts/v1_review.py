import sys
from PIL import Image
d = r"<UE_PROJECT_DIR>\Saved\MovieRenders\v01_20261129_04.13.37\LS_stage_LEDdraft.Layer1.%04d.jpeg"
fr = [300, 1060, 1300, 1420, 1700]
ims = [Image.open(d % f) for f in fr]
W = 640
sheet = Image.new("RGB", (W*len(fr), 360 + 480))
for i, im in enumerate(ims):
    sheet.paste(im.resize((W, 360)), (i*W, 0))
    # 1:1 crop of the centre region
    cx, cy = 1280, (300 if fr[i] < 900 else 760)
    sheet.paste(im.crop((cx-320, cy-240, cx+320, cy+240)), (i*W, 360))
sheet.save(r"<WORK_DIR>\led_shots\v1_review.jpg", quality=88)
