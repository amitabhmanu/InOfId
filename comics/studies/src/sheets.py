from PIL import Image, ImageDraw, ImageFont
import os, sys
sys.path.insert(0,'.')
F='/home/claude/comic/ArchitectsDaughter.ttf'
def src(n):
    p=f"/mnt/project-files/animation/corrected/{n:02d}-enhanced.png"
    return p if os.path.exists(p) else f"/mnt/project-files/IofIa2/comics/enhanced/{n:02d}-enhanced.png"
def sheet(title, notes, crops, out, th=460):
    f1=ImageFont.truetype(F,44); f2=ImageFont.truetype(F,24); f3=ImageFont.truetype(F,20)
    tiles=[]
    for (n,x0,y0,x1,y1,cap) in crops:
        im=Image.open(src(n)).convert('L').crop((x0,y0,x1,y1)); s=th/im.height
        im=im.resize((int(im.width*s),th),Image.LANCZOS); tiles.append((im,f"STRIP {n:02d} · {cap}"))
    W=2400; x=40; y=150+len(notes)*34+20; rows=[[]]; 
    for im,c in tiles:
        if x+im.width>W-40: rows.append([]); x=40
        rows[-1].append((x,im,c)); x+=im.width+40
    H=y+len(rows)*(th+70)+20
    m=Image.new('L',(W,H),255); d=ImageDraw.Draw(m)
    d.text((40,40),title,font=f1,fill=0)
    for i,nl in enumerate(notes): d.text((40,110+i*34),"• "+nl,font=f2,fill=60)
    for r in rows:
        for (x,im,c) in r:
            m.paste(im,(x,y)); d.rectangle((x-1,y-1,x+im.width,y+th),outline=200); d.text((x,y+th+10),c,font=f3,fill=90)
        y+=th+70
    m.save(out); print(out,m.size)
