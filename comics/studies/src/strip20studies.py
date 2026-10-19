"""Writes the strip 20 study sheets into studies/20/: study-cast.png, study-queue.png, sample-20.png."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strip20sample import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','20')

def tight(a,pad=12):
    ys,xs=np.nonzero(a<0.5); return a[max(0,ys.min()-pad):ys.max()+pad, max(0,xs.min()-pad):xs.max()+pad]

def sheet_text(im, items):
    d=ImageDraw.Draw(im)
    for (x,y,t,sz,g) in items: d.text((x,y),t,font=ImageFont.truetype(FONT,sz),fill=g)

def cast_sheet(path):
    figs=[(tight(rescale(specs(),1.15)),"SPECS",
           ["head, collar, shirt and back sleeve: strip 16 panel 1,","  mirrored to face right (he was glum, hand on cheek)",
            "near sleeve: his own back sleeve, mirrored","joins: cheek + near lens rim (were under his fist),","  shoulder, arms running out of frame"]),
          (tight(rescale(curly(),1.3)),"CURLY",
           ["head, crew-neck T-shirt, banded sleeve:","  strip 17 panel 1 (aghast at the mess table)",
            "open mouth lifted out, closed mouth drawn in","joins: mouth, arms and back shoulder"]),
          (tight(rescale(spike(),0.85)),"SPIKE",
           ["head, vest, arms, seat: strip 08 panel 1 (on the ledge)","head tipped back 26 deg, torso leaned 9 deg,",
            "  eye shut (lid stroke drawn in)","shoes: Specs' shoe, strip 03 panel 3, mirrored","joins: the stretched-out trouser legs"])]
    H=max(f[0].shape[0] for f in figs); gap=70
    cw=[max(f[0].shape[1],560) for f in figs]
    Wd=sum(cw)+gap*(len(figs)+1)
    top=170; im=Image.new('L',(Wd,top+H+260),255)
    x=gap
    sheet_text(im,[(40,30,"STRIP 20 · cast study, cut-outs from the originals at panel scale",44,0),
                   (40,95,"Only the joining strokes are new pen; everything else is the original line art.",26,70)])
    for (a,name,notes),w in zip(figs,cw):
        im.paste(Image.fromarray(np.uint8(np.clip(a,0,1)*255)),(x,top+H-a.shape[0]))
        items=[(x,top+H+24,name,34,0)]+[(x,top+H+74+i*30,n,21,80) for i,n in enumerate(notes)]
        sheet_text(im,items); x+=w+gap
    im.save(path); print(path,im.size)

def queue_sheet(path):
    c=Canvas(W,H); queue(c); border(c)
    full=Image.fromarray(np.uint8(np.clip(c.a,0,1)*255))
    z=full.crop((1000,48,2150,430)); z=z.resize((int(z.width*1.6),int(z.height*1.6)),Image.LANCZOS)
    Wd=max(W,z.width)+80; im=Image.new('L',(Wd,170+H+40+z.height+120),255)
    sheet_text(im,[(40,30,"STRIP 20 · the queue, background study",44,0),
                   (40,95,"Nearest queuer: the lecturer's legs, strip 16 panel 2. Next two: Spike and Specs walking, strip 07 panel 3, chest down. Then Curly's legs, strip 18 panel 1.",22,70),
                   (40,128,"Everything else is new pen: wall, kerb, far queuers, umbrella, jhola, counter window with grille and the little hole you talk through.",22,70)])
    im.paste(full,(40,170)); im.paste(z,(40,170+H+40))
    sheet_text(im,[(40,170+H+40+z.height+16,"detail at 160%",22,90)])
    im.save(path); print(path,im.size)

if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    cast_sheet(os.path.join(OUT,'study-cast.png'))
    queue_sheet(os.path.join(OUT,'study-queue.png'))
    c=compose(); c.save(os.path.join(OUT,'sample-20.png')); print('sample-20.png')
