import sys, glob, os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
nn, framedir, before, out, after_label = sys.argv[1:6]
FPS = 12; W = 760
frames = sorted(glob.glob(f'{framedir}/f*.png'))
fw, fh = Image.open(frames[0]).size
H = round(fh * W / fw); BAR = 30
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
def card(im, label, dot):
    c = Image.new('RGB', (W, H + BAR), '#fffdf8')
    c.paste(im.convert('RGB').resize((W, H), Image.LANCZOS), (0, 0))
    d = ImageDraw.Draw(c)
    d.rectangle([0, H, W, H + BAR], fill='#151310')
    d.ellipse([12, H + 10, 22, H + 20], fill=dot)
    d.text((32, H + 6), label, font=font, fill='#fffdf8')
    d.text((W - 12, H + 6), f'Strip {int(nn)}', font=font, fill='#bdb5a6', anchor='ra')
    return c
b = Image.open(before).convert('RGB').resize((fw, fh), Image.LANCZOS)
seq = []
bc = card(b, 'BEFORE  the original scan, as drawn', '#9a9a9a')
seq += [bc] * int(FPS * 2.2)
first = card(Image.open(frames[0]), after_label, '#e4572e')
for i in range(1, 6):
    seq.append(Image.blend(bc, first, i / 6))
seq += [card(Image.open(f), after_label, '#e4572e') for f in frames]
seq += [seq[-1]] * int(FPS * 1.5)
tmp = f'/tmp/seq{nn}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i, im in enumerate(seq): im.save(f'{tmp}/{i:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{tmp}/%04d.png',
  '-vf', 'split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',
  '-loop', '0', out], check=True)
print(out, os.path.getsize(out) // 1024, 'KB', len(seq), 'frames')
