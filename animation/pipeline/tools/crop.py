#!/usr/bin/env python3
"""Zoom into part of a strip with a labelled 50 px grid, to read exact coordinates.

usage: crop.py NN x0 y0 x1 y1 [--layer plate|text-b1|...]   -> work/NN/crops/<name>.png
Coordinates on the grid labels are the strip's own pixels.
"""
import sys

from PIL import Image, ImageDraw

from common import die, strip_id, work

if len(sys.argv) < 6:
    die(__doc__)
nn = strip_id(sys.argv[1])
x0, y0, x1, y1 = map(int, sys.argv[2:6])
wd = work(nn)
src = wd / "source.png"
if "--layer" in sys.argv:
    src = wd / "layers" / (sys.argv[sys.argv.index("--layer") + 1] + ".png")
im = Image.open(src).convert("RGBA")
bg = Image.new("RGBA", im.size, (200, 200, 200, 255))
im = Image.alpha_composite(bg, im).convert("RGB").crop((x0, y0, x1, y1))
s = max(1, min(4, 1400 // max(1, x1 - x0)))
im = im.resize((im.width * s, im.height * s), Image.NEAREST)
d = ImageDraw.Draw(im)
for x in range((x0 // 50 + 1) * 50, x1, 50):
    d.line([((x - x0) * s, 0), ((x - x0) * s, im.height)], fill=(60, 140, 255), width=1)
    d.text(((x - x0) * s + 2, 2), str(x), fill=(30, 90, 230))
for y in range((y0 // 50 + 1) * 50, y1, 50):
    d.line([(0, (y - y0) * s), (im.width, (y - y0) * s)], fill=(60, 140, 255), width=1)
    d.text((2, (y - y0) * s + 2), str(y), fill=(30, 90, 230))
out = wd / "crops" / f"{src.stem}_{x0}_{y0}_{x1}_{y1}.png"
out.parent.mkdir(exist_ok=True)
im.save(out)
print(out)
