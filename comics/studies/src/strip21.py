import sys,os; sys.path.insert(0,'/home/claude/ref'); os.chdir('/home/claude/ref')
from scene2 import *
from curlymouth import curly_open
from PIL import ImageDraw, ImageFont
FONT='/home/claude/comic/ArchitectsDaughter.ttf'
W,H=2170,725; PX=[30,740,1450]; PY=70

def bidi(c):
    p=Pen(PW,PH,seed=31)
    p.line([(360,226),(373,229)],3.0,0.1)
    p.curve([(375,226),(371,216),(378,206),(372,194),(378,184)],1.5,0.3)
    c.a=np.minimum(c.a,p.ink())

def say(c, x, y, lines, size=27, anchor='l', tail=None, track=2.5):
    im=Image.fromarray((c.a*255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,size)
    for i,l in enumerate(lines):
        w=sum(d.textlength(ch,font=f)+track for ch in l)-track; xx=x if anchor=='l' else x-w
        yy=y+i*size*1.3
        for ch in l:
            d.text((xx,yy),ch,font=f,fill=10); d.text((xx+0.8,yy),ch,font=f,fill=10)
            xx+=d.textlength(ch,font=f)+track
    c.a=np.array(im).astype(np.float32)/255
    if tail:
        p=Pen(PW,PH,seed=41); p.line(tail,3.2,0.1); c.a=np.minimum(c.a,p.ink())

def shift(c,dy):
    a=np.ones_like(c.a); a[dy:]=c.a[:-dy]; c.a=a

def panels():
    out=[]; D=20
    c,_=compose('C',curly_fn=curly_open); shift(c,D)
    say(c,24,14,["“THE UNEXAMINED LIFE IS","NOT WORTH LIVING.”","SOCRATES."],24,tail=[(150,114),(160,138)])
    say(c,670,62,["“LET THEM EAT CAKE.”","MARIE ANTOINETTE!"],24,'r',tail=[(600,128),(592,146)])
    out.append(c)
    c,_=compose('C',curly_fn=curly_open); shift(c,D)
    say(c,24,18,["“CIGARETTE SMOKING IS","INJURIOUS TO HEALTH.”"],27,tail=[(150,92),(160,134)])
    say(c,670,92,["WHO SAID THAT?"],27,'r',tail=[(596,130),(588,148)])
    out.append(c)
    c,_=compose('C',extra=bidi); shift(c,D)
    say(c,40,34,["STATUTOR."],40,tail=[(160,94),(168,134)])
    out.append(c)
    return out

if __name__=="__main__":
    S=Canvas(W,H)
    for px,c in zip(PX,panels()):
        S.a[PY:PY+PH,px:px+PW]=c.a
    p=Pen(W,H,seed=51)
    p.poly([(14,48),(W-14,48),(W-14,H-48),(14,H-48)],4.4,0.6)
    for px in PX: p.poly([(px,PY),(px+PW,PY),(px+PW,PY+PH),(px,PY+PH)],4.6,0.5)
    S.a=np.minimum(S.a,p.ink())
    S.save('strip21.png')
