#!/usr/bin/env python3
"""Stage 3: cut a strip into layers from work/NN/plan.json.

Makes, at the strip's full size so every layer lines up at (0, 0):
  plate.png        the strip with lettering removed and holes under movers filled
  text-<id>.png    one transparent layer per bubble, holding only its letters
  mover-<id>.png   one transparent layer per moving part
Also writes layers.json (with each bubble's text line bands, used for the wipe),
preview.png (source, plate, text, movers) and a recomposition check.

usage: cut.py NN
"""
import sys

import cv2
import numpy as np
from PIL import Image

from common import CFG, die, load, save, strip_id, work
from validate import validate_plan

INK = 160
INK_RGB = 18  # lettering colour; text alpha is solved against the plate so it recomposes exactly


def letters_in(gray, boxes):
    """Ink components that sit wholly inside one of the boxes (letters, not art crossing in)."""
    ink = (gray < INK).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, _ = st[i]
        for b in boxes:
            if x >= b[0] - 3 and y >= b[1] - 3 and x + w <= b[2] + 3 and y + h <= b[3] + 3:
                keep[i] = True
    return keep[lab]


def paper_fill(rgb, gray, hole):
    """Fill the hole with the local paper tone (mean of nearby light, unmasked pixels)."""
    out = rgb.astype(np.float32).copy()
    ok = ((~hole) & (gray > 225)).astype(np.float32)
    fill = None
    for win in (41, 101):
        num = cv2.boxFilter(rgb.astype(np.float32) * ok[..., None], -1, (win, win), normalize=False)
        den = cv2.boxFilter(ok, -1, (win, win), normalize=False)[..., None]
        f = num / np.maximum(den, 1)
        fill = f if fill is None else np.where(fill_den < 20, f, fill)
        fill_den = den if win == 41 else np.maximum(fill_den, den)
    med = np.median(rgb[ok > 0], axis=0) if ok.any() else np.array([250, 250, 250])
    fill = np.where(fill_den < 1, med, fill)
    out[hole] = fill[hole]
    return out.round().astype(np.uint8)


def line_bands(mask):
    """Text lines of a bubble as row bands. Lines are split at near-empty rows (so a
    descender or apostrophe touching the next line doesn't merge them), and bands share
    their boundaries so every inked row belongs to one line."""
    prof = mask.sum(1).astype(float)
    if prof.max() == 0:
        return []
    on = prof > prof.max() * 0.06
    rows = np.nonzero(on)[0]
    bands, start, prev = [], rows[0], rows[0]
    for r in rows[1:]:
        if r - prev > 2:
            bands.append([start, prev + 1])
            start = r
        prev = r
    bands.append([start, prev + 1])
    merged = []
    for bd in bands:  # slivers (dots, commas, accents) join the nearest line
        if merged and (bd[1] - bd[0] < 10 or merged[-1][1] - merged[-1][0] < 10):
            merged[-1][1] = bd[1]
        else:
            merged.append(bd)
    ys = np.nonzero(prof)[0]
    cuts = [int(ys.min())]
    for (_, e0), (s1, _) in zip(merged, merged[1:]):
        cuts.append(e0 + int(np.argmin(prof[e0:s1 + 1])) if s1 > e0 else s1)
    cuts.append(int(ys.max()) + 1)
    out = []
    for y0, y1 in zip(cuts, cuts[1:]):
        cols = np.nonzero(mask[y0:y1].any(0))[0]
        if cols.size:
            out.append({"y0": int(y0) - 3, "y1": int(y1) + 3, "x0": int(cols.min()) - 3, "x1": int(cols.max()) + 4})
    for u, v in zip(out, out[1:]):  # neighbouring bands meet exactly, no gap, no overlap
        mid = (u["y1"] + v["y0"]) // 2
        u["y1"], v["y0"] = mid, mid
    return out


def inpaint(rgb, mask):
    engine = CFG.get("inpaint_engine", "auto")
    if engine in ("auto", "iopaint"):
        try:
            from iopaint_fill import fill  # optional LaMa route, see tools/iopaint_fill.py
            return fill(rgb, mask)
        except Exception as e:  # noqa: BLE001
            if engine == "iopaint":
                die(f"IOPaint inpainting failed: {e}")
    return cv2.inpaint(rgb, mask.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)


def rgba(rgb, alpha):
    return Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), "RGBA")


def composite(base, layers):
    out = base.astype(np.float32)
    for rgb, a in layers:
        f = a[..., None].astype(np.float32) / 255
        out = out * (1 - f) + rgb.astype(np.float32) * f
    return out


def main():
    if len(sys.argv) != 2:
        die(__doc__)
    nn = strip_id(sys.argv[1])
    wd = work(nn)
    plan = load(wd / "plan.json")
    src = np.asarray(Image.open(wd / "source.png").convert("RGB"))
    errs = validate_plan(plan, src.shape[1], src.shape[0], load(wd / "lines.json"))
    if errs:
        die("plan.json is invalid:\n  " + "\n  ".join(errs))
    gray = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY).astype(np.float32)
    ld = wd / "layers"
    for f in ld.glob("*.png") if ld.exists() else []:
        f.unlink()
    ld.mkdir(exist_ok=True)

    # Letters first, then the paper under them, then each text layer as exactly
    # "what the source has on top of that paper", so plate + text == source.
    masks = {}
    for b in plan["bubbles"]:
        m = letters_in(gray, b["boxes"])
        if m.sum() < 30:
            die(f"bubble {b['id']}: no lettering found inside its boxes {b['boxes']}")
        masks[b["id"]] = m
    union = np.zeros(gray.shape, np.uint8)
    for m in masks.values():
        union |= m.astype(np.uint8)
    other_ink = (gray < 200) & ~(cv2.dilate(union, np.ones((5, 5), np.uint8)) > 0)
    guard = cv2.dilate(other_ink.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    zones = {k: (cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0) & ~guard for k, m in masks.items()}
    hole = np.zeros(gray.shape, bool)
    for z in zones.values():
        hole |= z
    plate = paper_fill(src, gray, hole)

    layers, text_layers = [], []
    pg = cv2.cvtColor(plate, cv2.COLOR_RGB2GRAY).astype(np.float32)
    for b in plan["bubbles"]:
        z = zones[b["id"]]
        a = np.clip((pg - gray) / np.maximum(pg - INK_RGB, 1), 0, 1) * z
        a = (a * 255).round().astype(np.uint8)
        ink_rgb = np.full_like(src, INK_RGB)
        rgba(ink_rgb, a).save(ld / f"text-{b['id']}.png")
        ys, xs = np.nonzero(a)
        layers.append({"id": f"text-{b['id']}", "kind": "text", "bubble": b["id"], "file": f"text-{b['id']}.png",
                       "bbox": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                       "lines": line_bands(a > 8)})
        text_layers.append((ink_rgb, a))

    mover_layers, under = [], np.zeros(gray.shape, np.uint8)
    for mv in plan.get("movers", []):
        poly = np.array(mv["polygon"], np.int32)
        m = np.zeros(gray.shape, np.uint8)
        cv2.fillPoly(m, [poly], 255)
        a = m
        rgba(plate, a).save(ld / f"mover-{mv['id']}.png")
        x, y, w, h = cv2.boundingRect(poly)
        default_pivot = [x + w / 2, y] if mv.get("role") == "mouth" else [x + w / 2, y + h / 2]
        entry = {"id": f"mover-{mv['id']}", "kind": "mover", "file": f"mover-{mv['id']}.png",
                 "bbox": [x, y, x + w, y + h], "role": mv.get("role", "prop"),
                 "pivot": mv.get("pivot", default_pivot)}
        if mv.get("parent"):
            entry["parent"] = f"mover-{mv['parent']}"
        layers.append(entry)
        mover_layers.append((plate.copy(), a))
        if not mv.get("parent"):  # a child (a mouth on a head) sits on its parent, no hole of its own
            under |= m
    if under.any():
        # Behind a moving part: clean paper inside, and the lines that meet the part's edge
        # carried a few px in, so a small move reveals paper, not a smear.
        hole = under > 0
        pg = cv2.cvtColor(plate, cv2.COLOR_RGB2GRAY).astype(np.float32)
        plate = paper_fill(plate, pg, hole)
        band = hole & ~(cv2.erode(under, np.ones((9, 9), np.uint8)) > 0)
        plate = inpaint(plate, band)
    # Background lines that ran behind a moving part (a wall edge behind a walker), redrawn on
    # the plate so they show when the part moves away: plan "plate_lines" [{points, width}].
    # Drawn only inside the holes, so the art outside is untouched.
    if plan.get("plate_lines"):
        # The hole is plain paper plus these lines (no edge smear to ghost the part's outline).
        inside = cv2.dilate(under, np.ones((3, 3), np.uint8)) > 0
        drawn = paper_fill(plate, cv2.cvtColor(plate, cv2.COLOR_RGB2GRAY).astype(np.float32), inside)
        for ln in plan["plate_lines"]:
            pts = np.array(ln["points"], np.float32).reshape(-1, 1, 2)
            cv2.polylines(drawn, [np.round(pts * 16).astype(np.int32)], False, (INK_RGB,) * 3,
                          int(ln.get("width", 4)), cv2.LINE_AA, shift=4)
        plate[inside] = drawn[inside]
    Image.fromarray(plate).save(ld / "plate.png")
    layers.insert(0, {"id": "plate", "kind": "plate", "file": "plate.png", "bbox": [0, 0, src.shape[1], src.shape[0]]})

    # The final frame must equal the static strip: recompose and compare.
    back = composite(plate, mover_layers + text_layers)
    diff = np.abs(back - src.astype(np.float32)).mean(2)
    bad = diff > 40
    check = {"mean_abs_diff": round(float(diff.mean()), 3), "pixels_over_40": int(bad.sum())}
    if bad.any():
        ys, xs = np.nonzero(bad)
        check["worst_region"] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    save(wd / "layers.json", {"strip": nn, "size": [src.shape[1], src.shape[0]], "layers": layers,
                              "recompose_check": check})

    grey = np.full_like(src, 200)
    tl = composite(grey, text_layers).astype(np.uint8)
    ml = composite(grey, [(r, a) for r, a in mover_layers]).astype(np.uint8)
    sheet = np.vstack([src, plate, tl, ml])
    Image.fromarray(sheet).resize((sheet.shape[1] // 2, sheet.shape[0] // 2), Image.LANCZOS).save(wd / "preview.png")
    print(f"strip {nn}: {len(text_layers)} text layers, {len(mover_layers)} movers")
    for l in layers:
        if l["kind"] == "text":
            print(f"  {l['id']}: {len(l['lines'])} lines, bbox {l['bbox']}")
    print(f"recompose check: {check} (pixels_over_40 should be under ~200)")
    print(f"wrote {ld}/ and {wd}/preview.png")


if __name__ == "__main__":
    main()
