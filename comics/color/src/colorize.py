"""Flat-colour a strip's line art (Oatmeal-style) from seed points.

python3 colorize.py NN            -> color/NN-color.png  (uses seeds/NN.json)
python3 colorize.py NN --map      -> color/work/NN-map.png (regions in random colours + 50 px grid)

seeds/NN.json: {"source": "corrected/08-enhanced.png", "close": 2,
                "palette": {"skin": "#e8b48a", ...},
                "panel_bg": [["#hex", x, y], ...],      # colour a panel's background region
                "fills": [["skin", x, y], ["#hex", x, y], ...]}
A fill colours the region containing (x, y). Unfilled regions stay paper white,
except those inside a panel_bg, which take that panel's colour if larger than "speck".
Line art is multiplied over the fills, so the original ink is untouched.
"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))   # comics/
HERE = os.path.join(ROOT, 'color')

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def regions(gray, close, walls=()):
    ink = gray < 150
    st = ndi.generate_binary_structure(2, 1)
    wall = ndi.binary_dilation(ink, st, iterations=close) if close else ink
    if walls:
        im = Image.new('L', (gray.shape[1], gray.shape[0]), 0); d = ImageDraw.Draw(im)
        for w in walls: d.line([tuple(p) for p in w], fill=255, width=3)
        wall |= np.asarray(im) > 0
    lab, n = ndi.label(~wall)
    # give every wall pixel the label of its nearest open pixel, so fills reach the ink
    idx = ndi.distance_transform_edt(lab == 0, return_distances=False, return_indices=True)
    full = lab[idx[0], idx[1]]
    return full, n

def main():
    nn = sys.argv[1]
    cfg = json.load(open(os.path.join(HERE, 'seeds', nn + '.json')))
    src = Image.open(os.path.join(ROOT, cfg['source'])).convert('RGB')
    rgb = np.asarray(src).astype(np.float32)
    gray = rgb.mean(axis=2)
    lab, n = regions(gray, cfg.get('close', 2), cfg.get('walls', []))
    H, W = gray.shape
    if '--map' in sys.argv:
        rng = np.random.default_rng(1)
        pal = rng.integers(90, 255, (n + 1, 3)); pal[0] = 255
        out = pal[lab].astype(np.uint8)
        out[gray < 150] = 0
        im = Image.fromarray(out); d = ImageDraw.Draw(im)
        for w in cfg.get('walls', []): d.line([tuple(p) for p in w], fill=(255, 0, 255), width=3)
        for x in range(0, W, 50): d.line([(x, 0), (x, H)], fill=(255, 0, 0) if x % 250 == 0 else (200, 200, 200))
        for y in range(0, H, 50): d.line([(0, y), (W, y)], fill=(255, 0, 0) if y % 250 == 0 else (200, 200, 200))
        os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
        im.save(os.path.join(HERE, 'work', nn + '-map.png')); return
    palette = cfg.get('palette', {})
    col = lambda c: hexrgb(palette.get(c, c))
    color = np.full((n + 1, 3), 255.0)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    speck = cfg.get('speck', 0)
    # panel backgrounds: every unfilled region whose bbox lies inside the panel box
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    filled = np.zeros(n + 1, bool)
    wide = []          # seeds with their own, larger gap closing: painted pixel-wise later
    for f in cfg.get('fills', []):
        c, x, y = f[:3]
        if len(f) > 3: wide.append(f); continue
        L = lab[y, x]
        if sizes[L] > cfg.get('max_region', 100000):
            print('WARN: seed', f, 'hits a background-sized region; skipped'); continue
        color[L] = col(c); filled[L] = True
    objs = ndi.find_objects(lab)
    for c, box in cfg.get('panel_bg', []):
        x0, y0, x1, y1 = box
        for L in range(1, n + 1):
            s = objs[L - 1]
            if s is None or filled[L] or sizes[L] < speck: continue
            sub = lab[y0:y1, x0:x1]
            if s[1].start < x1 and s[1].stop > x0 and s[0].start < y1 and s[0].stop > y0 \
               and (sub == L).sum() > 0.9 * sizes[L]:
                color[L] = col(c)
    fill = color[lab]
    free = ~filled[lab]
    for c, pts, *opt in cfg.get('polys', []):
        im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
        m = (np.asarray(im) > 0) & (True if 'over' in opt else free)
        if 'min' in opt: m &= sizes[lab] >= opt[opt.index('min') + 1]
        if 'max' in opt: m &= sizes[lab] <= opt[opt.index('max') + 1]
        fill[m] = col(c); free &= ~m
    cache = {}
    for c, x, y, k in wide:
        if k not in cache: cache[k] = regions(gray, k, cfg.get('walls', []))[0]
        lk = cache[k]; m = (lk == lk[y, x]) & free
        if m.sum() > cfg.get('max_region', 100000):
            print('WARN: wide seed', [c, x, y, k], 'hits a background-sized region; skipped'); continue
        fill[m] = col(c); free &= ~m
    ink = rgb / 255.0
    out = fill * ink
    # invert boxes (e.g. a blackout panel): dark fill, light lettering
    for c, box, light in cfg.get('invert', []):
        x0, y0, x1, y1 = box
        a = 1.0 - ink[y0:y1, x0:x1].mean(axis=2, keepdims=True)     # ink amount
        out[y0:y1, x0:x1] = np.array(col(c)) * (1 - a) + np.array(col(light)) * a
    os.makedirs(os.path.join(HERE, 'fill'), exist_ok=True)   # fills alone, used to colour animation layers
    Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)).save(os.path.join(HERE, 'fill', nn + '-fill.png'))
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    res.save(os.path.join(HERE, nn + '-color.png'))
    res.save(os.path.join(HERE, nn + '-color.webp'), quality=88)
    if '--grid' in sys.argv:
        d = ImageDraw.Draw(res)
        for x in range(0, W, 50): d.line([(x, 0), (x, H)], fill=(255, 0, 0) if x % 250 == 0 else (150, 150, 150))
        for y in range(0, H, 50): d.line([(0, y), (W, y)], fill=(255, 0, 0) if y % 250 == 0 else (150, 150, 150))
        os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
        res.save(os.path.join(HERE, 'work', nn + '-grid.png'))

main()
