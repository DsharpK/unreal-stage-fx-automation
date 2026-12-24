from PIL import Image, ImageDraw, ImageFont
OUT = r"<WORK_DIR>\hud_tex"
import os
os.makedirs(OUT, exist_ok=True)

# ---- countdown digits: bold + italic (sheared), one 512 cell each, order 3 2 1 ----
CELL = 512
f = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 400)
atlas = Image.new("L", (CELL * 3, CELL), 0)
for i, ch in enumerate("321"):
    big = Image.new("L", (CELL * 2, CELL * 2), 0)
    d = ImageDraw.Draw(big)
    bb = d.textbbox((0, 0), ch, font=f)
    d.text((CELL - (bb[0] + bb[2]) / 2, CELL - (bb[1] + bb[3]) / 2), ch, font=f, fill=255)
    sh = 0.22   # shear: top leans right
    big = big.transform(big.size, Image.AFFINE, (1, sh, -sh * CELL, 0, 1, 0), resample=Image.BICUBIC)
    cell = big.crop((CELL // 2, CELL // 2, CELL // 2 + CELL, CELL // 2 + CELL))
    bbx = cell.getbbox()
    print(ch, "glyph bbox", bbx)
    atlas.paste(cell, (i * CELL, 0))
atlas.save(os.path.join(OUT, "T_HUD_Count.png"))

# ---- credit: two lines, drawn 1:1 for a 1440-high frame ----
W, H = 2048, 256
PX = 50
f2 = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansJP-VF.ttf", PX)
f2.set_variation_by_name("Bold")
img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(img)
lines = ["<SONG TITLE>", "Song by <ARTIST>"]
LH = 76
y0 = H - 2 * LH - 16
for i, t in enumerate(lines):
    d.text((8, y0 + i * LH), t, font=f2, fill=255)
print("credit bbox", img.getbbox())
img.save(os.path.join(OUT, "T_HUD_Credit.png"))
