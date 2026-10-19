"""Strip 20 rough full-panel layout: queue background + the three cut-out figures + lettering."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strip20queue import *
from PIL import ImageDraw, ImageFont
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','source','21','ArchitectsDaughter.ttf')

def say(c, x, y, lines, size=30, track=3.0, tail=None):
    """same lettering routine as strip21.py: Architects Daughter, tracked out, double-struck"""
    im=Image.fromarray((np.clip(c.a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,size)
    for i,l in enumerate(lines):
        xx=x; yy=y+i*size*1.3
        for ch in l:
            d.text((xx,yy),ch,font=f,fill=10); d.text((xx+0.8,yy),ch,font=f,fill=10)
            xx+=d.textlength(ch,font=f)+track
    c.a=np.array(im).astype(np.float32)/255
    if tail:
        p=Pen(W,H,seed=41); p.line(tail,3.4,0.1); c.a=np.minimum(c.a,p.ink())

def place(c, img, x, y, s, close=9):
    im=rescale(img,s) if s!=1 else img
    c.paste(im,x,y,mask=silhouette(im,close))

def compose():
    c=Canvas(W,H); queue(c)
    sp=spike(); place(c,sp,826,104,0.85,close=41)
    q=Pen(W,H,seed=61)                                            # a little floor shadow under spike
    q.hatch([(900,486),(1060,490),(1180,497),(1060,506),(900,503)],gap=6,ang=135,t=1.3,cross=True)
    c.a=np.minimum(c.a,q.ink())
    cu=curly(); place(c,cu,514,142,1.3)
    s=specs(); place(c,s,-69,164,1.15)
    say(c,384,66,["OUT HERE, QUEUE IS A SYLLABLE","THAT SPANS AN ETERNITY!"],30,tail=[(366,128),(338,166)])
    border(c)
    return c

if __name__=="__main__":
    compose().save(sys.argv[1] if len(sys.argv)>1 else 'sample-20.png')
