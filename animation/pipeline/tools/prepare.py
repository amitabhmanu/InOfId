#!/usr/bin/env python3
"""Stage 1: copy a strip into work/NN, list its dialogue, and detect panels and text blocks.

Writes work/NN/source.png, lines.json, detect.json and overlay.png (candidates drawn
with ids and a 100 px grid, for the beat planner to read).

usage: prepare.py NN
"""
import shutil
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from common import CFG, die, lines_for, save, source_image, strip_id, work


def detect_panels(ink):
    """Panels are the big regions enclosed by long straight border lines."""
    h, w = ink.shape
    hl = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (w // 12, 1)))
    vl = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, h // 6)))
    lines = cv2.dilate(hl | vl, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats((lines == 0).astype(np.uint8), 4)
    panels = []
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        touches_edge = x == 0 or y == 0 or x + bw >= w or y + bh >= h
        if not touches_edge and bw > w * 0.12 and bh > h * 0.4:
            panels.append([int(x), int(y), int(x + bw), int(y + bh)])
    panels.sort(key=lambda b: (b[0], b[1]))
    return panels


def detect_text(ink, panels):
    """Lettering is rows of small, similar-height components; group them into blocks."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    letters = np.zeros_like(ink)
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if 8 <= bh <= 48 and bw <= 60 and area >= 12:
            letters[lab == i] = 255
    blob = cv2.dilate(letters, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 17)))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(blob, 8)
    blocks = []
    for i in range(1, n2):
        x, y, bw, bh, area = st2[i]
        inside = letters[y:y + bh, x:x + bw] & ((lab2[y:y + bh, x:x + bw] == i) * 255).astype(np.uint8)
        k = cv2.connectedComponentsWithStats(inside, 8)[0] - 1
        if k >= 6 and bw >= 80:
            ys, xs = np.nonzero(inside)
            blocks.append([int(xs.min() + x), int(ys.min() + y), int(xs.max() + x + 1), int(ys.max() + y + 1)])
    for b in blocks:
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        b.append(next((j for j, q in enumerate(panels) if q[0] <= cx <= q[2] and q[1] <= cy <= q[3]), -1))
    blocks.sort(key=lambda b: (b[4], b[1], b[0]))
    return [{"id": f"T{i}", "box": b[:4], "panel": b[4]} for i, b in enumerate(blocks)]


def overlay(img, panels, texts, out):
    im = Image.fromarray(img).convert("RGB")
    d = ImageDraw.Draw(im)
    w, h = im.size
    for x in range(0, w, 100):
        d.line([(x, 0), (x, h)], fill=(120, 200, 255) if x % 500 else (40, 120, 255), width=1)
        d.text((x + 2, 2), str(x), fill=(40, 120, 255))
    for y in range(0, h, 100):
        d.line([(0, y), (w, y)], fill=(120, 200, 255) if y % 500 else (40, 120, 255), width=1)
        d.text((2, y + 2), str(y), fill=(40, 120, 255))
    for i, b in enumerate(panels):
        d.rectangle(b, outline=(0, 170, 0), width=3)
        d.text((b[0] + 6, b[3] - 16), f"P{i}", fill=(0, 140, 0))
    for t in texts:
        d.rectangle(t["box"], outline=(230, 0, 0), width=2)
        d.text((t["box"][0], t["box"][1] - 12), t["id"], fill=(230, 0, 0))
    im.save(out)


def main():
    if len(sys.argv) != 2:
        die(__doc__)
    nn = strip_id(sys.argv[1])
    src = source_image(nn)
    if not src.exists():
        die(f"no image for strip {nn} at {src}")
    wd = work(nn)
    shutil.copyfile(src, wd / "source.png")
    gray = np.asarray(Image.open(src).convert("L"))
    if list(gray.shape[::-1]) != CFG["strip_size"]:
        print(f"note: strip is {gray.shape[1]}x{gray.shape[0]}, not {CFG['strip_size']}; coordinates use its own pixels")
    ink = (gray < 150).astype(np.uint8) * 255
    panels = detect_panels(ink)
    texts = detect_text(ink, panels)
    lines = lines_for(nn)
    save(wd / "lines.json", [{"line": i, **l} for i, l in enumerate(lines)])
    save(wd / "detect.json", {"strip": nn, "source": str(src), "size": [gray.shape[1], gray.shape[0]],
                              "panels": panels, "texts": texts})
    overlay(gray, panels, texts, wd / "overlay.png")
    print(f"strip {nn}: source {src.name} from {src.parent.name}/, {len(panels)} panels, "
          f"{len(texts)} text blocks, {len(lines)} dialogue lines")
    print(f"wrote {wd}/source.png lines.json detect.json overlay.png")


if __name__ == "__main__":
    main()
