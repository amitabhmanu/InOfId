import sys; sys.path.insert(0,'.')
from kit import *
from pen import Pen
from studyA import specs_sit, PAD
from studyB import curly_side_tshirt
PW,PH=690,585

def cook_cut():
    a=crop(2,(150,200,560,640)).copy()
    keep=np.zeros(a.shape,np.uint8)
    cv2.fillPoly(keep,[np.int32([(185,95),(230,70),(300,80),(330,180),(380,215),(375,400),(230,400),(160,330),(100,300),(95,240),(130,230),(185,240),(190,180)])],1)
    a[keep==0]=1
    a[300:345,90:200]=1   # the plate he was holding
    return a

def stall(p, eave_l=(80,192), eave_r=(700,170), floor=392, plat=318, stove_x=338):
    (xl,yl),(xr,yr)=eave_l,eave_r
    # roof: corrugated tin, seen slightly from below
    p.poly([(xl-30,yl),(xr,yr),(xr,yr-34),(xl-14,yl-30)],4.2)
    for i in range(1,26):
        t=i/26; x0=xl-14+(xr-xl+14)*t; y0=yl-30+(yr-yl)*t; x1=xl-30+(xr-xl+30)*t; y1=yl+(yr-yl)*t
        p.line([(x0,y0),(x1,y1)],1.8,0.2)
    p.line([(xl-30,yl+5),(xr,yr+5)],2.2,0.5)
    # posts (bamboo, with nodes)
    for x in (xl+30, 610):
        yt=yl+(yr-yl)*(x-xl)/(xr-xl)+4
        p.line([(x-6,yt),(x-7,floor)],3.6,0.6); p.line([(x+6,yt),(x+5,floor)],3.6,0.6)
        for yy in range(int(yt)+40,floor-10,62): p.line([(x-6,yy),(x+6,yy+2)],2.2,0.2)
    # back wall top line and a few planks
    p.line([(xl+36,yl+28),(605,yr+30)],2.4)
    # dingy corners: scribble hatching under the roof
    p.hatch([(xl+38,yl+8),(260,yl-2),(230,yl+40),(xl+38,yl+70)],gap=7,ang=60,t=1.6,cross=True)
    p.hatch([(520,yr+10),(604,yr+6),(604,yr+90),(560,yr+60)],gap=7,ang=120,t=1.6,cross=True)
    # shelf with steel glasses and tins (left), calendar (right), bulb
    p.line([(xl+40,250),(250,248)],3); p.line([(xl+40,256),(250,254)],2)
    for x in (130,150,170):
        p.poly([(x,248),(x+14,248),(x+12,226),(x+2,226)],2.4)
    for x,h in ((196,34),(224,26)):
        p.poly([(x,248),(x+22,248),(x+22,248-h),(x,248-h)],2.6); p.line([(x,248-h+5),(x+22,248-h+5)],1.6)
    p.poly([(520,212),(574,214),(572,282),(518,280)],2.6)
    p.line([(526,224),(566,226)],1.6); p.line([(530,238),(560,262)],1.6,0.8)
    for k in range(3): p.line([(526,268+k*4),(566,270+k*4)],1.2,0.2)
    p.line([(420,yl-6),(420,214)],1.8,0.2); p.curve([(412,214),(410,228),(420,236),(430,228),(428,214)],2.4)
    # platform (thada) the cook sits on, plastered brick
    p.poly([(xl+20,plat),(612,plat-6),(612,plat+8),(xl+20,plat+14)],3.6)
    p.line([(xl+20,plat+14),(xl+22,floor)],3.6); p.line([(612,plat+8),(612,floor)],3.6)
    for k,yy in enumerate(range(plat+34,floor,22)):
        p.line([(xl+22,yy),(611,yy-3)],1.4,0.4)
        for x in range(xl+40+(k%2)*30,600,60): p.line([(x,yy-20),(x,yy)],1.4,0.2)
    # stove + tawa with a paratha, stack of parathas, kettle
    X=stove_x
    p.poly([(X-38,plat-2),(X-32,plat-28),(X+32,plat-28),(X+38,plat-2)],3)
    for x in (X-20,X,X+20): p.line([(x,plat-4),(x+2,plat-22)],1.6,0.2)
    p.curve([(X-54,plat-32),(X,plat-42),(X+54,plat-32),(X,plat-24),(X-54,plat-32)],3.4,0.2,n=20)
    p.curve([(X-32,plat-36),(X,plat-43),(X+34,plat-36)],2.2,0.2)
    for i in range(3):
        x=X-22+i*22; p.curve([(x,plat-50),(x-6,plat-64),(x+4,plat-78),(x-4,plat-94)],1.6,0.3)
    for k in range(4):
        y=plat-8-k*6; p.curve([(X+80,y),(X+110,y-5),(X+140,y),(X+110,y+4),(X+80,y)],2.0,0.1,n=12)
    p.poly([(X-130,plat-2),(X-126,plat-34),(X-90,plat-34),(X-86,plat-2)],3); p.curve([(X-126,plat-34),(X-108,plat-46),(X-90,plat-34)],2.6)
    p.line([(X-86,plat-24),(X-70,plat-36)],3)
    # footpath edge
    p.line([(0,floor),(PW,floor-4)],3.0)

def road(p, yc, slope=0.0, face=34):
    p.line([(0,yc-16),(PW,yc-18)],3.0,0.8)          # back edge of the curb top
    p.line([(0,yc+4),(PW,yc+2)],4.2,0.8)            # front edge
    p.line([(0,yc+4+face),(PW,yc+2+face)],4.2,0.8)  # foot of the curb face
    for x in range(70,PW,150):
        j=p.rng.uniform(-8,8); p.line([(x+j,yc+4),(x+j+2,yc+4+face)],2.6,0.3); p.line([(x+j+6,yc-16),(x+j,yc+4)],1.8,0.3)
    for (x,y) in [(560,60),(250,96),(430,84),(650,104),(90,110)]:
        p.curve([(x,yc+y),(x+4,yc+y-2),(x+8,yc+y),(x+4,yc+y+2),(x,yc+y)],1.4,0.1,n=6)

def rot(img,deg):
    h,w=img.shape; M=cv2.getRotationMatrix2D((w/2,h/2),deg,1.0)
    cos,sin=abs(M[0,0]),abs(M[0,1]); nw,nh=int(h*sin+w*cos),int(h*cos+w*sin)
    M[0,2]+=nw/2-w/2; M[1,2]+=nh/2-h/2
    return cv2.warpAffine(img,M,(nw,nh),borderValue=1.0), M

def curly_ready(deg=14):
    from studyB import curly_side_tshirt
    c=curly_side_tshirt()
    c.white([(0,180),(48,180),(48,265),(0,265)]); c.white([(0,330),(72,330),(72,430),(0,430)])
    c.white([(436,360),(471,360),(471,430),(436,430)]); c.white([(380,395),(471,395),(471,430),(380,430)])
    a=c.a[:, ::-1].copy()
    r,M=rot(a,deg)
    k=Canvas(r.shape[1],r.shape[0]); k.a=r
    k.white([(120,470),(178,470),(178,510),(120,510)]); k.white([(205,452),(300,446),(400,430),(470,404),(490,404),(490,520),(205,520)]); k.line([(206,447),(260,446),(320,440),(400,424),(440,412),(470,400)],4); k.white([(472,230),(520,230),(520,320),(472,320)])
    return k.a, np.array([330,447.0])

def specs_ready():
    sp=specs_sit()
    sp.white([(0,230),(92,230),(92,255),(0,255)]); sp.white([(400,180),(460,180),(460,228),(400,228)])
    sp.white([(0,515),(460,515),(460,530),(0,530)])
    return sp.a, np.array([225,402.0])

def compose(specs_scale=0.72, curly_scale=0.72, curb_y=470, curly_x=560, specs_x=150, cook=True, cook_xy=(300,168), stove_x=372):
    p=Pen(PW,PH,seed=11)
    stall(p, plat=330, stove_x=stove_x)
    c=Canvas(PW,PH); c.a=p.ink()
    if cook:
        ck=cook_cut(); c.paste(ck,cook_xy[0],cook_xy[1],scale=0.5,mask=silhouette(ck,9))
    pr=Pen(PW,PH,seed=13); road(pr,curb_y,0.0)
    c.a=np.minimum(c.a,pr.ink())
    cu,cseat=curly_ready()
    c.paste(cu,int(curly_x-curly_scale*cseat[0]),int(curb_y-curly_scale*cseat[1]),scale=curly_scale,mask=silhouette(cu,9))
    sa,sseat=specs_ready()
    c.paste(sa,int(specs_x-specs_scale*sseat[0]),int(curb_y-specs_scale*sseat[1]),scale=specs_scale,mask=silhouette(sa,9))
    return c
if __name__=="__main__":
    compose().save('scene1.png')
