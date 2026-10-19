"""Strip 20 final: "The queue". Layout from strip20sample (owner-approved studies), with the
far queuers loosened up, a clearer jhola and umbrella, and Spike's feet varied (in strip20cast).
Writes studies/20/strip-20-final.png (RGB)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from strip20sample import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','20','strip-20-final.png')

# ---------------------------------------------------------------- far queuers
def sk(p, pts, t, rng, wob=0.7, gap=0.18):
    """a loose pen stroke: sometimes lifted for a moment part-way, like a quick sketch line"""
    pts=[tuple(q) for q in pts]
    if len(pts)>=3 and rng.random()<gap:
        k=int(rng.integers(1,len(pts)-1))
        p.curve(pts[:k+1],t,wob,n=6); p.curve(pts[k:],t,wob,n=6)
        # restart a hair off the old line, as a pen does
    else:
        p.curve(pts,t,wob,n=6)

def queuer(p, x, y, h, rng, face=1, pose='down', hair='flat', look=None, shift=0.0):
    """one background queuer, side-on, feet at (x,y), height h. face=+1 faces the counter (right),
    -1 faces back; look overrides which way the head turns. Loose outline, no shading, as the
    originals draw people in the distance."""
    t=max(1.3,min(3.0,h/80)); u=h/100.0; f=face; hf=look if look is not None else face
    lean=rng.uniform(-2.5,2.5)+shift
    wf=rng.uniform(1.15,1.35)                                    # build: heavier than a stick figure
    P=lambda dx,dy:(x+(f*dx*(wf if dy<84 else 1)+lean*dy/100)*u, y-dy*u)
    H=lambda dx,dy:(x+(hf*dx+lean*dy/100)*u, y-dy*u)           # head points, turned by `look`
    if pose=='paper': H=lambda dx,dy,_H=H:_H(dx+ (2 if dy>84 else 0), dy-2)   # head bowed over the form
    small=h<75
    # ---- head
    if small:
        sk(p,[H(-4,85),H(-5,93),H(0,99),H(5,95),H(5,87),H(0,84),H(-4,85)],t,rng,0.4,0)
    else:
        sk(p,[H(-1,83),H(-5,86),H(-6,93),H(-3,99),H(2,100),H(5,97)],t,rng,0.4,0)        # back of skull to crown
        sk(p,[H(5,97),H(6,93),H(8,90),H(6,88.5),H(6.5,86),H(4,84),H(1,83)],t,rng,0.3,0) # brow, nose, mouth, chin
        if hair=='flat':  sk(p,[H(-6,93),H(-4,100),H(3,101.5),H(6,98)],t*1.5,rng,0.3,0)
        elif hair=='spiky':
            for a in range(4): p.line([H(-4+a*3,98),H(-6+a*3.5,104)],t,0.2)
        elif hair=='curly':                                                          # bumpy mop
            pts=[]
            for a in range(9):
                th=np.pi*(1.05-a/8*1.15); r=8.5+(1.8 if a%2 else 0)
                pts.append(H(r*np.cos(th)*0.85, 92+r*np.sin(th)))
            sk(p,pts,t*1.2,rng,0.2,0)
        elif hair=='pony':
            sk(p,[H(-6,93),H(-4,100),H(3,101.5),H(6,98)],t*1.4,rng,0.3,0); sk(p,[H(-5,95),H(-10,92),H(-11,86)],t*1.4,rng,0.4,0)
        if rng.random()<0.6: p.line([H(-1,91),H(0,93)],t*0.8,0.1)                       # ear
    # ---- shirt
    sk(p,[P(-2,82),P(-8,78),P(-9,64),P(-8,50)],t,rng)
    sk(p,[P(3,82),P(7,77),P(8,64),P(7,50)],t,rng)
    sk(p,[P(-8,50),P(0,49),P(7,50)],t*0.8,rng,0.3,0)
    # ---- arms
    if pose=='fold':     sk(p,[P(-1,79),P(-4,67),P(1,63),P(8,65)],t*0.9,rng)
    elif pose=='pocket': sk(p,[P(-1,79),P(-4,64),P(-1,51)],t*0.9,rng)
    elif pose=='hip':    sk(p,[P(-1,79),P(-12,66),P(-7,55)],t*0.9,rng)
    elif pose=='behind': sk(p,[P(-1,79),P(-6,66),P(-10,56),P(-7,53)],t*0.9,rng)
    elif pose=='scratch':
        sk(p,[P(1,79),P(11,82),P(5,95),P(2,99)],t*0.9,rng); p.line([P(1,99),P(4,101)],t,0.1)
    elif pose=='watch':
        sk(p,[P(1,79),P(2,68),P(11,72)],t*0.9,rng); p.line([P(8,70),P(9,73)],t*1.6,0.1)
    elif pose=='paper':
        sk(p,[P(1,78),P(2,68),P(10,66)],t*0.9,rng)
        p.poly([P(8,74),P(16,75),P(15,62),P(7,61)],t*0.8,0.3)
        for k in range(2): p.line([P(9,71-k*4),P(14,71.5-k*4)],max(1,t*0.5),0.1)
    else:                sk(p,[P(-1,79),P(-3,65),P(-2,51),P(0,47)],t*0.9,rng)
    if pose=='bag' or hair=='pony':
        p.poly([P(-8,77),P(-16,74),P(-17,58),P(-9,57)],t*0.9,0.4)                  # bag on the back
    # ---- legs: weight on the back leg, front knee eased; trousers; shoes
    kb=rng.uniform(1.5,5); sp=rng.uniform(-1,4)
    sk(p,[P(-8,50),P(-7.5,27),P(-6,3)],t,rng)
    sk(p,[P(-1,48),P(-1.5,27),P(0,3)],t,rng)
    sk(p,[P(0,46),P(3+kb,26),P(4+sp,3)],t*0.9,rng)
    sk(p,[P(7,50),P(9+kb,27),P(10+sp,3)],t,rng)
    sk(p,[P(-7,2),P(-1,0),P(2,2)],t*1.2,rng,0.1,0); sk(p,[P(4+sp,2),P(12+sp,0),P(14+sp,2)],t*1.2,rng,0.1,0)

def put_queuer(c, x, y, h, rng, seed, **kw):
    q=Pen(W,H,seed=seed); queuer(q,x,y,h,rng,**kw); ink=q.ink()
    m=silhouette(ink,max(5,int(h/14))); c.a[m>0]=1; c.a=np.minimum(c.a,ink)

LINE=[  # (depth k, x nudge, height factor, kwargs)  -- far to near is drawn reversed below
    (0.585, -4, 1.04, dict(pose='paper', hair='flat')),
    (0.50,  8, 0.95, dict(pose='hip', hair='curly')),
    (0.43,  0, 1.08, dict(pose='pocket', hair='spiky')),
    (0.36,  4, 0.88, dict(pose='bag', hair='pony')),
    (0.318, 2, 0.97, dict(pose='watch', hair='flat', look=-1)),           # turned round to grumble...
    (0.29, -6, 0.95, dict(face=-1, pose='fold', hair='flat')),            # ...to this one, facing back
    (0.255, 4, 1.06, dict(pose='behind', hair='curly')),
    (0.228,-2, 0.94, dict(pose='scratch', hair='flat', look=-1)),
    (0.205, 2, 1.02, dict(pose='down', hair='spiky')),
    (0.18,  0, 0.96, dict(pose='paper', hair='flat')),
    (0.158, 3, 1.05, dict(pose='fold', hair='flat')),
    (0.138, 0, 0.92, dict(pose='down', hair='curly')),
    (0.12,  2, 1.00, dict(pose='pocket', hair='flat')),
    (0.105, 0, 1.06, dict(pose='down', hair='flat')),
    (0.092, 1, 0.95, dict(pose='hip', hair='flat')),
    (0.08,  0, 1.00, dict(pose='down', hair='flat')),
    (0.07,  1, 0.97, dict(pose='down', hair='flat')),
    (0.061, 0, 1.03, dict(pose='down', hair='flat')),
]

# ---------------------------------------------------------------- props
def jhola(p, c, x, y):
    """cloth shoulder bag hanging at the near queuer's hip: soft sagging body, flap, strap up over
    the shoulder (out of frame), a patch pocket and a couple of creases"""
    body=[(x-62,y+6),(x+26,y+2),(x+30,y+60),(x+22,y+104),(x-6,y+114),(x-44,y+110),(x-64,y+90),(x-68,y+48)]
    c.white(body)
    p.curve(body+[body[0]],3.8,0.4,n=10)
    p.curve([(x-64,y+40),(x-30,y+46),(x+4,y+44),(x+28,y+36)],2.8,0.3)          # flap edge
    p.curve([(x-62,y+8),(x-56,y+26),(x-64,y+40)],2.2,0.3)                       # flap fold at the side
    p.curve([(x-34,y+58),(x-32,y+90),(x-4,y+92),(x-4,y+60)],2.2,0.3)           # patch pocket
    p.line([(x-30,y+66),(x-8,y+67)],1.6,0.1)
    p.curve([(x+12,y+56),(x+16,y+80),(x+10,y+100)],1.6,0.4)                   # creases
    p.curve([(x-52,y+60),(x-56,y+84)],1.6,0.4)
    sw=[(x-54,y+8),(x-40,y-40),(x-22,y-90),(x-8,y-150)]                         # strap, two edges
    p.curve(sw,3.6,0.3); p.curve([(q[0]+16,q[1]+2) for q in sw],3.2,0.3)
    c.white([(sw[0][0]+3,sw[0][1]),(sw[1][0]+3,sw[1][1]),(sw[2][0]+3,sw[2][1]),(sw[3][0]+3,sw[3][1]),
             (sw[3][0]+13,sw[3][1]),(sw[2][0]+13,sw[2][1]),(sw[1][0]+13,sw[1][1]),(sw[0][0]+13,sw[0][1])])

def brolly(p, c, x, y, h):
    """a long black umbrella, furled, leaning on the queue rope-line: ferrule on the ground,
    canopy wrapped in loose folds with its strap, wooden crook at the top"""
    u=h/100.0; P=lambda dx,dy:(x+dx*u, y-dy*u)
    can=[P(-1,8),P(-6,42),P(-11,72),P(-13,82),P(-7,84),P(-3,72),P(1,42),P(2,9)]
    c.white(can)
    p.line([P(0,0),P(0.5,8)],2.8,0)                                                # ferrule
    p.curve([P(-1,8),P(-6,42),P(-11,72),P(-13,82)],3.4,0.2)                      # canopy edges
    p.curve([P(2,9),P(1,42),P(-3,72),P(-7,84)],3.4,0.2)
    p.curve([P(-13,82),P(-10,86),P(-7,84)],3.0,0.1)
    p.hatch(can,gap=4.5,ang=62,t=1.3)                                              # black cloth
    p.curve([P(-1,20),P(-4,40),P(-6,58)],2.0,0.2)                                 # folds
    p.curve([P(-5,26),P(-9,52)],1.4,0.2)
    p.line([P(-6,54),P(0,57)],2.4,0.1); p.line([P(-6,58),P(0,61)],2.4,0.1)       # strap round it
    c.white([P(-12,84),P(-8,84),P(-11,100),P(-2,102),P(-2,112),P(-15,114),P(-16,100)])
    p.line([P(-10,86),P(-13,100)],3.0,0.1)                                       # shaft
    p.curve([P(-13,100),P(-14,108),P(-9,113),P(-4,111),P(-3,104)],4.2,0.1)     # crook

# ---------------------------------------------------------------- queue
def queue_final(c, seed=21):
    rng=np.random.default_rng(seed)
    p=Pen(W,H,seed=seed); background(p); c.a=np.minimum(c.a,p.ink())
    for i,(k,dx,hf,kw) in enumerate(LINE[::-1]):                 # far first, nearer ones hide them
        x,y=qpos(k); put_queuer(c,x+dx,y+rng.uniform(-1,1),520*k*hf,rng,300+i,**kw)
    kp=Pen(W,H,seed=seed+7); kerb(kp); c.a=np.minimum(c.a,kp.ink())
    Pr=walking_pair(); Ps=rescale(Pr,1.05)
    x,y=qpos(0.98); c.paste(Ps,int(x-Ps.shape[1]*0.45),int(y-Ps.shape[0]),mask=silhouette(Ps,9))
    Cl=curly_legs(); Cs=rescale(Cl,0.95)
    x,y=qpos(0.74); c.paste(Cs,int(x-Cs.shape[1]*0.5),int(y-Cs.shape[0]),mask=silhouette(Cs,9))
    u=Pen(W,H,seed=seed+3); ux,uy=qpos(0.64); brolly(u,c,ux+12,uy+6,205); c.a=np.minimum(c.a,u.ink())
    L=lecturer_legs(); Ls=rescale(L,1.42); x,y=qpos(1.35)
    c.paste(Ls,int(x-Ls.shape[1]*0.5),int(y-Ls.shape[0]),mask=silhouette(Ls,9))
    q=Pen(W,H,seed=seed+1); jhola(q,c,int(x-14),BY0+112); c.a=np.minimum(c.a,q.ink())
    return c

def compose_final():
    c=Canvas(W,H); queue_final(c)
    sp=spike(); place(c,sp,826,104,0.85,close=41)
    q=Pen(W,H,seed=61)
    q.hatch([(900,486),(1060,490),(1180,497),(1060,506),(900,503)],gap=6,ang=135,t=1.3,cross=True)
    c.a=np.minimum(c.a,q.ink())
    cu=curly(); place(c,cu,514,142,1.3)
    s=specs(); place(c,s,-69,164,1.15)
    say(c,384,66,["OUT HERE, QUEUE IS A SYLLABLE","THAT SPANS AN ETERNITY!"],30,tail=[(366,128),(338,166)])
    border(c)
    return c

if __name__=="__main__":
    c=compose_final()
    out=sys.argv[1] if len(sys.argv)>1 else OUT
    Image.fromarray((np.clip(c.a,0,1)*255).astype(np.uint8)).convert('RGB').save(out); print(out)
