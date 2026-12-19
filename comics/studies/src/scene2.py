import sys; sys.path.insert(0,'/home/claude/ref')
from kit import *
from pen import Pen
from scene import curly_ready, specs_ready, road, PW, PH
from cook2 import old_cook

def specs_full():
    sa,seat=specs_ready()
    c=Canvas(sa.shape[1]+50,sa.shape[0]); c.a[:, :sa.shape[1]]=sa
    p=Pen(c.a.shape[1],c.a.shape[0],seed=3)
    p.curve([(436,375),(446,390),(452,416),(451,448),(445,472),(436,484)],4,0.2)
    c.a=np.minimum(c.a,p.ink())
    return c.a,seat

def stove(p,X,top):
    """kerosene stove on the platform, tawa with a paratha, steam; X = centre, top = platform top y"""
    p.poly([(X-30,top-2),(X-26,top-24),(X+26,top-24),(X+30,top-2)],2.8)
    for x in (X-14,X,X+14): p.line([(x,top-4),(x+2,top-20)],1.4,0.2)
    p.curve([(X-46,top-27),(X,top-36),(X+46,top-27),(X,top-20),(X-46,top-27)],3.2,0.2,n=20)
    p.curve([(X-26,top-30),(X,top-36),(X+28,top-30)],2.0,0.2)
    for i in range(3):
        x=X-18+i*18; p.curve([(x,top-44),(x-5,top-56),(x+4,top-68),(x-3,top-82)],1.5,0.3)

def paratha_stack(p,X,top):
    for k in range(4):
        y=top-6-k*5; p.curve([(X-26,y),(X,y-4),(X+26,y),(X,y+3),(X-26,y)],1.8,0.1,n=12)
    p.curve([(X-34,top-2),(X,top+3),(X+34,top-2)],2.4,0.2)

def glasses_kettle(p,X,top):
    p.poly([(X,top-2),(X+4,top-32),(X+38,top-32),(X+42,top-2)],2.8); p.curve([(X+4,top-32),(X+21,top-44),(X+38,top-32)],2.4)
    p.line([(X+42,top-22),(X+56,top-34)],2.8)
    for k,x in enumerate((X-40,X-26,X-12)): p.poly([(x,top-2),(x+11,top-2),(x+10,top-20),(x+1,top-20)],2.0)

# ---- stall A: tin-roofed shack on bamboo posts, open front, raised platform
def stall_A(p, cookx):
    eL,eR=(40,176),(690,160); floor=420; plat=362
    p.poly([(eL[0]-30,eL[1]),(eR[0],eR[1]),(eR[0],eR[1]-30),(eL[0]-14,eL[1]-28)],4)
    for i in range(1,24):
        t=i/24; p.line([(eL[0]-14+(eR[0]-eL[0]+14)*t,eL[1]-28+(eR[1]-eL[1]-2)*t),(eL[0]-30+(eR[0]-eL[0]+30)*t,eL[1]+(eR[1]-eL[1])*t)],1.6,0.2)
    p.line([(eL[0]-30,eL[1]+5),(eR[0],eR[1]+5)],2.0,0.5)
    for x in (70,640):
        yt=eL[1]+(eR[1]-eL[1])*(x-eL[0])/(eR[0]-eL[0])+5
        p.line([(x-6,yt),(x-7,floor)],3.4,0.6); p.line([(x+6,yt),(x+5,floor)],3.4,0.6)
        for yy in range(int(yt)+40,floor-10,60): p.line([(x-6,yy),(x+6,yy+2)],2.0,0.2)
    p.line([(76,204),(634,190)],2.2)                                      # back wall top
    for x in range(120,634,64): p.line([(x,204-(x-76)*0.025),(x+2,plat)],1.4,0.4)   # plank wall
    p.hatch([(78,186),(240,180),(200,240),(78,270)],gap=6,ang=60,t=1.4,cross=True)
    p.hatch([(560,172),(634,170),(634,280),(590,240)],gap=6,ang=120,t=1.4,cross=True)
    p.poly([(250,236),(300,238),(298,290),(248,288)],2.4); p.line([(256,248),(292,250)],1.4); p.curve([(262,262),(280,272),(270,282)],1.4)   # calendar
    p.line([(cookx+200,172),(cookx+200,200)],1.6,0.2); p.curve([(cookx+192,200),(cookx+190,214),(cookx+200,222),(cookx+210,214),(cookx+208,200)],2.2)
    p.poly([(60,plat),(650,plat-6),(650,plat+8),(60,plat+14)],3.4)
    p.line([(60,plat+14),(62,floor)],3.4); p.line([(650,plat+8),(650,floor)],3.4)
    for k,yy in enumerate(range(plat+34,floor,22)):
        p.line([(62,yy),(649,yy-4)],1.3,0.4)
        for x in range(80+(k%2)*30,640,60): p.line([(x,yy-20),(x,yy)],1.3,0.2)
    p.poly([(470,206),(600,203),(600,246),(470,249)],2.8)
    p.line([(0,floor),(PW,floor-4)],2.8)
    return plat

# ---- stall B: tarpaulin lean-to against a old brick wall, painted wall sign, mud chulha on the ground
def stall_B(p, cookx):
    floor=420; plat=362
    # weathered brick wall behind, drawn sparse like strip 18
    p.line([(0,150),(PW,144)],2.4)
    for y in range(176,floor,30): p.line([(0,y),(PW,y-6)],1.2,0.6)
    for (x,y) in [(20,190),(600,186),(560,246),(28,250),(640,306),(14,330)]:
        p.poly([(x,y),(x+36,y-1),(x+36,y+20),(x,y+21)],1.6,0.3)
    # tarpaulin awning from the wall out to two bamboo poles, sagging, roped
    p.curve([(50,170),(250,176),(470,180),(650,170)],3.4,0.6)
    p.curve([(24,214),(250,232),(470,236),(684,214)],4,0.8)
    p.line([(50,170),(24,214)],3.2); p.line([(650,170),(684,214)],3.2)
    for x in (150,300,460,590): p.curve([(x,176),(x-4,204),(x-8,232)],1.5,0.4)
    for x in (60,628):
        p.line([(x-5,214),(x-6,floor)],3.2,0.5); p.line([(x+5,214),(x+4,floor)],3.2,0.5)
        p.curve([(x-8,220),(x+2,226),(x+10,220)],1.6,0.2)
    p.hatch([(66,236),(240,244),(220,300),(66,330)],gap=6,ang=70,t=1.3,cross=True)
    p.hatch([(480,246),(622,232),(622,320),(540,290)],gap=6,ang=110,t=1.3,cross=True)
    # mud-plastered chulha counter
    p.poly([(cookx-80,plat),(cookx+260,plat-4),(cookx+258,floor-4),(cookx-78,floor-2)],3.2)
    for k in range(2): p.curve([(cookx-70,plat+18+k*16),(cookx+90,plat+20+k*16),(cookx+250,plat+14+k*16)],1.2,0.6)
    p.curve([(cookx+40,floor-4),(cookx+60,plat+26),(cookx+90,floor-4)],2.6,0.3)   # fire-mouth
    p.hatch([(cookx+44,floor-6),(cookx+60,plat+30),(cookx+86,floor-6)],gap=4,ang=80,t=1.2)
    p.line([(0,floor),(PW,floor-4)],2.8)
    return plat

# ---- stall C: brick and tin hut with a wide serving hatch, dark inside
def stall_C(p, cookx):
    floor=420; sill=362
    p.poly([(30,162),(660,152),(660,floor-2),(30,floor)],3.6)                # hut front
    p.poly([(10,164),(690,150),(690,128),(30,136)],3.6)                      # tin roof edge
    for i in range(1,22):
        x=30+i*30; p.line([(x,136-i*0.4),(x-10,164-i*0.65)],1.4,0.2)
    hatch_box=[(110,196),(600,188),(600,sill-4),(110,sill)]
    p.poly(hatch_box,3.4)
    p.hatch([(112,198),(598,190),(598,sill-6),(112,sill-2)],gap=6,ang=45,t=1.2,cross=True)  # dark interior
    p.poly([(96,sill),(616,sill-6),(616,sill+10),(96,sill+16)],3)            # wooden counter
    for (x,y) in [(40,200),(40,250),(40,300),(40,350),(620,190),(620,240),(620,290),(620,340)]:
        p.poly([(x,y),(x+30,y-1),(x+30,y+18),(x,y+19)],1.5,0.3)
    p.poly([(250,146),(460,142),(460,176),(250,180)],2.8)                    # signboard over the hatch
    p.line([(0,floor),(PW,floor-4)],2.8)
    return sill

STALLS={'A':(stall_A,[(535,209,'ALOO PARATHA',14),(535,227,'CHAI RS 10',13)]),
        'B':(stall_B,[(345,150,'SHARMA PARATHA CORNER',22)]),
        'C':(stall_C,[(355,152,'PAPPU DHABA',24)])}
from PIL import ImageDraw, ImageFont
def letter(c, items):
    im=Image.fromarray((c.a*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for (x,y,t,sz) in items:
        f=ImageFont.truetype('/home/claude/comic/ArchitectsDaughter.ttf',sz)
        w=d.textlength(t,font=f); d.text((x-w/2,y),t,font=f,fill=20); d.text((x-w/2+0.7,y),t,font=f,fill=20)
    c.a=np.array(im).astype(np.float32)/255

def compose(variant='A', curly_fn=None, extra=None, curb_y=490, specs_x=175, curly_x=560, s_scale=0.66, c_scale=0.66, cook=(236,166,0.6), stove_dx=0):
    p=Pen(PW,PH,seed=21)
    fn,sign=STALLS[variant]
    top=fn(p, cook[0])
    c=Canvas(PW,PH); c.a=p.ink()
    ck=old_cook().a
    c.paste(ck,cook[0],cook[1],scale=cook[2],mask=silhouette(ck,9))
    q=Pen(PW,PH,seed=22)
    hx=cook[0]+cook[2]*318
    stove(q,int(hx+12+stove_dx),top); paratha_stack(q,int(hx+110),top); glasses_kettle(q,int(cook[0]-20),top)
    road(q,curb_y)
    c.a=np.minimum(c.a,q.ink())
    letter(c,sign)
    cu,cseat=(curly_fn or curly_ready)()
    if extra: extra(c)
    c.paste(cu,int(curly_x-c_scale*cseat[0]),int(curb_y-c_scale*cseat[1]),scale=c_scale,mask=silhouette(cu,9))
    sa,sseat=specs_full()
    c.paste(sa,int(specs_x-s_scale*sseat[0]),int(curb_y-s_scale*sseat[1]),scale=s_scale,mask=silhouette(sa,9))
    return c, sign
if __name__=="__main__":
    for v in 'ABC':
        c,_=compose(v); c.save(f'stall{v}.png')
