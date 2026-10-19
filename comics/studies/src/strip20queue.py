"""Strip 20 background: the queue receding to a counter window, in pen (pen.py) plus one cut-out pair of legs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strip20cast import *
W,H=2170,725
BX0,BY0,BX1,BY1=21,48,2149,676            # panel border, as in enhanced/20
HZ=176                                    # horizon (eye level is low: we sit on the floor)
VX=2060                                   # where the queue line meets the horizon

def qpos(k):
    """feet position of a queuer at depth scale k (1 = just behind spike)"""
    return VX-(VX-1130)*k/1.35, HZ+(398-HZ)*k/1.35

def lecturer_legs():
    """the lecturer's standing legs and shoes, strip 16 panel 2, desk removed"""
    a=crop(16,(790,150,1010,590))
    a=keep(a,[(40,166),(106,172),(104,212),(96,262),(108,330),(114,340),(160,370),(164,404),(46,404),(48,330),(40,300)])
    a=wipe(a,[(0,166),(37,166),(37,404),(0,404)])
    a=wipe(a,[(111,326),(176,356),(170,368),(130,366),(110,350)])      # desk edge running past his shin
    a=wipe(a,[(126,339),(180,383),(180,392),(126,349)])
    a=wipe(a,[(146,362),(170,366),(170,380),(150,378)])                # its last stub at the toe
    a=ink_on(a,lambda p:(p.curve([(52,172),(40,214),(36,262),(42,318),(56,366)],4.0,0.2)),seed=11)   # back of the trousers (was the desk leg)
    ys,xs=np.nonzero(a<0.5); return a[ys.min()-3:ys.max()+3, xs.min()-3:xs.max()+3]

def walking_pair():
    """Spike and Specs walking, strip 07 panel 3 -- shown only from the chest down as two queuers shuffling up"""
    a=crop(7,(1740,230,2000,660))
    a=keep(a,[(40,20),(200,20),(205,60),(240,170),(240,210),(205,250),(205,330),(215,350),(205,372),(150,372),(135,392),(150,412),(30,412),(25,330),(30,200),(40,150)])
    a=wipe(a,[(0,270),(62,270),(62,295),(0,295)]); a=wipe(a,[(190,265),(260,265),(260,290),(190,290)]); a=wipe(a,[(34,64),(56,64),(56,86),(34,86)])
    ys,xs=np.nonzero(a<0.5); return a[ys.min()-3:ys.max()+3, xs.min()-3:xs.max()+3]

def curly_legs():
    """Curly's standing legs, strip 18 panel 1 (brick courses behind him lifted out), shoes added"""
    a=crop(18,(150,180,400,670)); a[:252]=1
    ink=(a<0.5).astype(np.uint8)
    hor=cv2.morphologyEx(ink,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(31,1)))
    a=a.copy(); a[cv2.dilate(hor,np.ones((5,5),np.uint8))>0]=1
    a=keep(a,[(40,252),(150,252),(150,300),(155,470),(25,470),(40,300)])
    a=wipe(a,[(0,300),(40,300),(40,360),(0,360)])
    a=ink_on(a,lambda p:(p.curve([(32,466),(36,474),(60,476),(70,470),(58,462)],3.6,0.1),
                         p.curve([(130,466),(136,474),(162,476),(170,468),(150,460)],3.6,0.1),
                         p.line([(52,290),(50,312)],3.6,0.1), p.line([(143,414),(144,432)],3.6,0.1),
                         p.curve([(55,262),(54,200),(56,120)],3.6,0.3), p.curve([(141,256),(143,200),(146,120)],3.6,0.3)),seed=13)   # shoes, joins, shirt up out of frame
    ys,xs=np.nonzero(a<0.5); return a[ys.min()-3:ys.max()+3, xs.min()-3:xs.max()+3]

def person(p, x, y, h, kind=0, rng=None):
    """a far-off queuer, side-on facing right, feet at (x,y), height h, in loose outline like the
    originals' background people (strip 13 back rows, strip 16 gallery, strip 19 pump).
    kind: 0 arms down, 1 hands in pockets, 2 arms folded, 3 bag on back, 4 hand on hip, 5 reading a paper"""
    rng=rng or np.random.default_rng(0)
    t=max(1.4,min(3.2,h/75)); u=h/100.0
    lean=rng.uniform(-3,3)
    P=lambda dx,dy:(x+(dx+lean*dy/100)*u, y-dy*u)
    w=rng.uniform(0.9,1.15)                      # build
    # head: back of skull, crown, brow, nose, chin, jaw
    p.curve([P(-1,83),P(-5,86),P(-6,93),P(-3,99),P(2,100),P(6,96),P(6,92),P(8,89),P(6,88),P(6,85),P(3,83)],t,0.2,n=5)
    p.curve([P(-6,93),P(-4,99),P(2,101),P(6,97)],t*1.5,0.3,n=5)                    # hair mass
    if rng.random()<0.5: p.line([P(-1,90),P(0,92)],t*0.8,0.1)                      # ear
    # shirt
    p.curve([P(-2,82),P(-8*w,78),P(-9*w,64),P(-8*w,50)],t,0.4,n=8)
    p.curve([P(3,82),P(7*w,77),P(8*w,64),P(7*w,50)],t,0.4,n=8)
    p.curve([P(-8*w,50),P(0,49),P(7*w,50)],t*0.8,0.3,n=6)
    # arms
    if kind==2:   p.curve([P(-1,79),P(-4,67),P(1,63),P(8*w,65)],t*0.9,0.3,n=6)
    elif kind==1: p.curve([P(-1,79),P(-4,64),P(-1,51)],t*0.9,0.3,n=6)
    elif kind==4: p.curve([P(-1,79),P(-11*w,66),P(-8*w,54)],t*0.9,0.3,n=6)
    elif kind==5:
        p.curve([P(1,78),P(2,68),P(10,66)],t*0.9,0.3,n=6)
        p.poly([P(9,73),P(16,74),P(15,62),P(8,61)],t*0.8,0.2)                     # the form he is filling
    else:         p.curve([P(-1,79),P(-3,65),P(-2,51),P(0,47)],t*0.9,0.3,n=6)
    if kind==3:   p.poly([P(-8*w,77),P(-15*w,75),P(-16*w,59),P(-9*w,57)],t*0.9,0.3)
    # trousers, weight on one leg, other knee eased
    kb=rng.uniform(1,5); sp=rng.uniform(-1,3)
    p.curve([P(-8*w,50),P(-7,27),P(-6,3)],t,0.5,n=8); p.curve([P(-1,48),P(-1,27),P(0,3)],t,0.5,n=8)
    p.curve([P(0,46),P(3+kb,27),P(4+sp,3)],t*0.9,0.5,n=8); p.curve([P(7*w,50),P(9+kb,27),P(10+sp,3)],t,0.5,n=8)
    p.curve([P(-7,2),P(-1,0),P(2,2)],t*1.2,0.1,n=4); p.curve([P(4+sp,2),P(12+sp,0),P(14+sp,2)],t*1.2,0.1,n=4)

def put_person(c, x, y, h, kind, rng, seed):
    """draw one far queuer on its own layer and let it hide whoever stands behind it"""
    q=Pen(W,H,seed=seed); person(q,x,y,h,kind,rng); ink=q.ink()
    m=silhouette(ink,max(5,int(h/18))); c.a[m>0]=1; c.a=np.minimum(c.a,ink)

def umbrella(p, x, y, h):
    """a closed umbrella leaning against the queue line, ferrule on the ground"""
    u=h/100.0; P=lambda dx,dy:(x+dx*u, y-dy*u)
    p.line([P(0,0),P(-1,8)],2.4,0)                                             # ferrule
    p.curve([P(-1,8),P(-6,40),P(-10,70),P(-12,82)],3.0,0.2)                 # folded canopy, near side
    p.curve([P(2,9),P(1,40),P(-3,70),P(-7,83)],3.0,0.2)                     # far side
    p.curve([P(-12,82),P(-10,86),P(-7,83)],2.6,0.1)
    p.curve([P(-4,30),P(-7,54)],1.6,0.2); p.curve([P(-8,62),P(-6,70)],1.6,0.2)  # folds
    p.line([P(-2,48),P(1,52)],2.2,0)                                           # strap button
    p.line([P(-10,86),P(-13,100)],2.8,0.1)                                     # shaft
    p.curve([P(-13,100),P(-15,108),P(-10,113),P(-5,110),P(-5,104)],3.4,0.1)  # crook handle

def satchel(p, c, x, y):
    """cloth shoulder bag (jhola) hanging at the near queuer's hip, strap over the shoulder"""
    bag=[(x-58,y),(x+24,y+6),(x+20,y+104),(x-62,y+98)]
    c.white(bag)
    p.poly(bag,3.6,0.4)
    p.curve([(x-60,y+32),(x-18,y+40),(x+22,y+36)],2.6,0.2)                    # flap edge
    p.curve([(x-24,y+38),(x-22,y+52),(x-12,y+54),(x-10,y+40)],2.2,0.1)        # buckle tab
    p.curve([(x-50,y),(x-36,y-40),(x-20,y-90),(x-12,y-140)],3.6,0.3)          # strap
    p.curve([(x+14,y+4),(x+18,y-40),(x+24,y-90),(x+28,y-140)],3.0,0.3)
    for k in range(3): p.line([(x-56+k*4,y+70+k*8),(x-40+k*4,y+74+k*8)],1.4,0.2)   # wear

def background(p):
    # the low wall behind the seated three, running off towards the queue
    p.line([(BX0,296),(1010,268)],2.8,0.6); p.line([(BX0,302),(1010,274)],1.6,0.6)
    p.line([(BX0,452),(1010,404)],2.8,0.6)
    for x in (230,520,800):
        y0=296-(x-BX0)*28/990; y1=452-(x-BX0)*48/990; p.line([(x,y0+8),(x+2,y1-2)],1.6,0.3)
    # the counter building at the far end
    bx=1905
    p.poly([(bx,BY0+4),(bx+6,192),(BX1,186),(BX1,BY0+4)],3.0,0.4)
    p.poly([(bx+24,74),(bx+126,72),(bx+128,150),(bx+26,154)],2.8,0.3)          # counter window
    for i in range(8): p.line([(bx+32+i*12,76),(bx+32+i*12,150)],1.4,0.1)      # grille
    p.poly([(bx+62,128),(bx+92,128),(bx+92,151),(bx+62,151)],2.2,0.1)           # the little hole you talk through
    p.line([(bx+16,156),(bx+138,152)],3.0,0.2); p.line([(bx+16,162),(bx+138,158)],1.6,0.2)   # sill
    p.poly([(bx+170,98),(bx+226,97),(bx+226,188),(bx+170,189)],2.6,0.3)         # side door
    p.line([(bx+180,142),(bx+186,142)],2.4,0)
    p.poly([(bx+30,56),(bx+124,55),(bx+124,66),(bx+30,67)],1.8,0.2)            # board over the window

def kerb(p):
    # kerb in front of the queue, running to the counter; a few joints and pebbles
    kx0,ky0,kx1,ky1=930,470,VX-90,HZ+20
    p.line([(kx0,ky0),(kx1,ky1)],2.8,0.6); p.line([(kx0+40,ky0+14),(kx1-10,ky1+5)],2.0,0.6)
    for t in (0.1,0.27,0.42,0.55,0.66,0.75,0.83,0.89):
        x=kx0+(kx1-kx0)*t; y=ky0+(ky1-ky0)*t; p.line([(x,y),(x+14*(1-t)+3,y+14*(1-t)+5)],1.6,0.2)
    for (x,y) in [(1500,520),(1700,430),(1260,610),(1890,330),(1620,600),(1990,290)]:
        p.curve([(x,y),(x+5,y-2),(x+10,y),(x+5,y+2),(x,y)],1.4,0.1,n=6)

def queue(c, seed=21):
    rng=np.random.default_rng(seed)
    p=Pen(W,H,seed=seed); background(p)
    # far queuers, small and simple, getting packed tighter towards the window
    ks=[0.58,0.50,0.43,0.355,0.31,0.27,0.225,0.20,0.17,0.15,0.125,0.11,0.095,0.082,0.07,0.06]
    kinds=[5,3,4,2,0,1,3,0,2,5,1,0,4,2,0,1]
    c.a=np.minimum(c.a,p.ink())
    for k,kd in zip(ks[::-1],kinds[::-1]):                      # far first, so nearer ones hide them
        x,y=qpos(k); x+=rng.uniform(-6,6)*k
        put_person(c,x,y,520*k*rng.uniform(0.9,1.06),kd,rng,int(k*1000))
    kp=Pen(W,H,seed=seed+7); kerb(kp); c.a=np.minimum(c.a,kp.ink())       # kerb runs in front of the queue
    # two queuers shuffling up: Spike and Specs from strip 07, chest down
    Pr=walking_pair(); s=1.05; Ps=rescale(Pr,s)
    x,y=qpos(0.98); c.paste(Ps,int(x-Ps.shape[1]*0.45),int(y-Ps.shape[0]),mask=silhouette(Ps,9))
    Cl=curly_legs(); Cs=rescale(Cl,0.95)
    x,y=qpos(0.74); c.paste(Cs,int(x-Cs.shape[1]*0.5),int(y-Cs.shape[0]),mask=silhouette(Cs,9))
    u=Pen(W,H,seed=seed+3); ux,uy=qpos(0.64); umbrella(u,ux-14,uy+6,150); c.a=np.minimum(c.a,u.ink())
    # nearest queuer: the lecturer's legs (strip 16), with a jhola
    L=lecturer_legs(); s=1.42; Ls=rescale(L,s)
    x,y=qpos(1.35)
    c.paste(Ls,int(x-Ls.shape[1]*0.5),int(y-Ls.shape[0]),mask=silhouette(Ls,9))
    q=Pen(W,H,seed=seed+1); satchel(q,c,int(x-24),BY0+120)
    c.a=np.minimum(c.a,q.ink())
    return c

def border(c):
    p=Pen(W,H,seed=51); p.poly([(BX0,BY0),(BX1,BY0),(BX1,BY1),(BX0,BY1)],4.6,0.5)
    c.a[:BY0,:]=1; c.a[BY1:,:]=1; c.a[:,:BX0]=1; c.a[:,BX1:]=1
    c.a=np.minimum(c.a,p.ink())

if __name__=="__main__":
    c=Canvas(W,H); queue(c); border(c)
    c.save(sys.argv[1] if len(sys.argv)>1 else 'queue.png')
