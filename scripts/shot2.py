"""Decode the newest Unreal image tool-result (Slate Screenshot / CaptureViewport) into a PNG.
usage: python shot2.py out.png [x0 y0 x1 y1 (fractions 0..1 crop)] [maxwidth]
Looks in every session's tool-results folder under the project and takes the newest file.
"""
import sys, os, glob, base64, io, re
ROOT = r"<CLAUDE_PROJECT_DIR>"
files = sorted(glob.glob(os.path.join(ROOT, "*", "tool-results", "mcp-unreal-mcp-call_tool-*.txt")),
               key=os.path.getmtime)
src = files[-1]
txt = open(src, encoding="utf-8").read()
m = re.search(r'\\?"data\\?"\s*:\s*\\?"([A-Za-z0-9+/=]+)', txt)
raw = base64.b64decode(m.group(1))
from PIL import Image
im = Image.open(io.BytesIO(raw)).convert("RGB")
out = sys.argv[1]
args = sys.argv[2:]
maxw = 1400
if len(args) >= 4:
    x0, y0, x1, y1 = [float(a) for a in args[:4]]
    W, H = im.size
    im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    args = args[4:]
if args:
    maxw = int(args[0])
if im.size[0] > maxw:
    im = im.resize((maxw, int(im.size[1] * maxw / im.size[0])), Image.LANCZOS)
im.save(out)
print(src, im.size)
