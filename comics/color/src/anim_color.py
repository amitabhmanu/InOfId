"""Make the colour version of a strip's animation from its published original.

python3 anim_color.py NN [NN ...]

Reads anim/NN/ (the original animation) and color/fill/NN-fill.png (the flat fills
colorize.py made for that strip) and writes anim-color/NN/ plus its entry in
anim-color/manifest.json. Nothing in anim/ is changed.

Every layer is aligned with the strip at (0, 0), so a layer is coloured the same way
the strip is: its ink is multiplied over the fills. Text layers keep their black
lettering, except in "invert" panels (blackout), where lettering turns light.
"""
import fcntl, json, os, shutil, sys, time
import numpy as np
from PIL import Image

COMICS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC, DST, COLOR = (os.path.join(COMICS, d) for d in ('anim', 'anim-color', 'color'))


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def colour_layer(im, fill, inverts, kind):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3:]
    if kind != 'text':
        out = fill * rgb / 255.0
    else:
        out = rgb.copy()
    for dark, (x0, y0, x1, y1), light in inverts:
        ink = 1.0 - rgb[y0:y1, x0:x1].mean(axis=2, keepdims=True) / 255.0
        if kind == 'text':
            out[y0:y1, x0:x1] = light
        else:
            out[y0:y1, x0:x1] = dark * (1 - ink) + light * ink
    return Image.fromarray(np.concatenate([np.clip(out, 0, 255), alpha], axis=2).astype(np.uint8), 'RGBA')


def build(nn):
    seeds = json.load(open(os.path.join(COLOR, 'seeds', nn + '.json')))
    pal = seeds.get('palette', {})
    col = lambda c: hexrgb(pal.get(c, c))
    inverts = [(col(d), box, col(l)) for d, box, l in seeds.get('invert', [])]
    fill = np.asarray(Image.open(os.path.join(COLOR, 'fill', nn + '-fill.png')).convert('RGB')).astype(np.float32)
    src, out = os.path.join(SRC, nn), os.path.join(DST, nn)
    script = json.load(open(os.path.join(src, 'script.json')))
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    kinds = {l['src']: l['kind'] for l in script['layers']}
    for f in sorted(os.listdir(src)):
        p = os.path.join(src, f)
        if f in kinds:
            im = colour_layer(Image.open(p), fill, inverts, kinds[f])
            im.save(os.path.join(out, f), 'WEBP', quality=90, method=6)
        elif f.endswith(('.ogg', '.mp3', '.wav', '.opus')):
            shutil.copyfile(p, os.path.join(out, f))
    with open(os.path.join(SRC, 'manifest.json')) as fh:
        entry = dict(json.load(fh)['strips'][nn])
    version = time.strftime('%Y%m%d%H%M%S')
    entry['version'] = version
    script['version'] = version
    if 'still' in entry:
        colour_layer(Image.open(os.path.join(SRC, entry['still'])), fill, inverts, 'still').convert('RGB').save(os.path.join(out, 'still.png'))
    if 'start' in entry:
        # the start pose: coloured layers composed with each walking part at its first keyframe
        first = {}
        for b in script['beats']:
            if 'move' in b and b['move']['layer'] not in first:
                first[b['move']['layer']] = b['move']['keyframes'][0]
        W, H = script['size']
        pose = Image.new('RGBA', (W, H), (255, 255, 255, 255))
        for l in script['layers']:
            im = Image.open(os.path.join(out, l['src'])).convert('RGBA')
            k = first.get(l['id']) or first.get(l['id'].replace('mover-', '')) or {}
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            layer.paste(im, (round(k.get('x', 0)), round(k.get('y', 0))))
            pose = Image.alpha_composite(pose, layer)
        pose.convert('RGB').save(os.path.join(out, 'start.webp'), 'WEBP', quality=90, method=6)
    if 'rest' in entry or 'still' not in entry:
        entry['rest'] = f'color/{nn}-color.webp'
    json.dump(script, open(os.path.join(out, 'script.json'), 'w'), ensure_ascii=False)

    mf = os.path.join(DST, 'manifest.json')
    with open(os.path.join(DST, '.manifest.lock'), 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        manifest = json.load(open(mf)) if os.path.exists(mf) else {'version': 1, 'palette': 'color', 'strips': {}}
        manifest['strips'][nn] = entry
        manifest['strips'] = dict(sorted(manifest['strips'].items()))
        tmp = mf + '.tmp'
        json.dump(manifest, open(tmp, 'w'), indent=2)
        os.replace(tmp, mf)
    kb = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)) // 1024
    print(f'{nn}: {len(os.listdir(out))} files, {kb} KB')


if __name__ == '__main__':
    os.makedirs(DST, exist_ok=True)
    for a in sys.argv[1:]:
        build(f'{int(a):02d}')
