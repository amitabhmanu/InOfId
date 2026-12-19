from kit import *
from pen import Pen
def prof_cut():
    a=crop(16,(780,140,1120,560)).copy()
    keep=np.zeros(a.shape,np.uint8)
    cv2.fillPoly(keep,[np.int32([(140,24),(228,24),(228,104),(200,118),(214,172),(332,232),(328,272),(268,266),(180,214),(120,214),(56,190),(108,104),(146,98)])],1)
    a[keep==0]=1
    c=Canvas(a.shape[1],a.shape[0]); c.a=a
    c.white([(221,15),(236,15),(236,115),(221,115)]); c.white([(212,15),(219,15),(219,48),(212,48)]); c.white([(212,92),(219,92),(219,114),(212,114)])
    c.white([(212,176),(240,176),(240,188),(212,188)])
    return c
def old_cook(seed=5):
    c=prof_cut()
    # bald crown: remove the full hair, keep a fringe at the back
    c.white([(150,22),(214,22),(212,50),(196,49),(178,52),(162,60),(150,64)])
    p=Pen(c.a.shape[1],c.a.shape[0],seed=seed)
    p.curve([(206,56),(204,40),(188,28),(168,30),(154,44),(150,60)],3.4,0.3)       # dome
    for (x,y,dx,dy) in [(152,52,-6,8),(156,60,-7,9),(160,66,-6,10),(165,70,-4,9),(150,64,-6,10)]:
        p.line([(x,y),(x+dx,y+dy)],2.0,0.3)                                       # scraggly fringe
    p.line([(190,38),(200,40)],1.6,0.2); p.line([(186,44),(199,46)],1.6,0.2)      # forehead lines
    p.curve([(205,80),(203,88),(198,94)],1.8,0.2)                                 # cheek crease
    p.line([(196,72),(203,73)],1.4,0.2)                                           # eye bag
    rng=np.random.default_rng(seed)
    for _ in range(36):
        x=rng.uniform(186,214); y=rng.uniform(92,110)
        if (x-200)**2/220+(y-100)**2/90<1.3: p.line([(x,y),(x+0.8,y+0.8)],1.5,0)   # stubble
    # gamchha draped over the near shoulder: front fall and back fall, checked, frayed ends
    front=[(166,104),(186,110),(206,184),(184,192)]
    back=[(156,106),(140,100),(80,168),(96,178)]
    for poly in (front,back):
        p.poly(poly,3.0,0.5)
    c.white(front); c.white(back)
    p.hatch(front,gap=8,ang=75,t=1.4,cross=True); p.hatch(back,gap=8,ang=-55,t=1.4,cross=True)
    for i in range(6):
        x0=184+i*4; p.line([(x0,191-i*1.3),(x0+1,199-i*1.3)],1.4,0.2)
        x1=81+i*3; p.line([(x1,168+i*2),(x1-3,176+i*2)],1.4,0.2)
    # rolled sleeve near the elbow, then bare forearm with a few hair strokes
    p.curve([(192,183),(200,178),(212,186),(206,196)],3.0,0.3); p.line([(194,190),(208,196)],2.2,0.2)
    for (x,y) in [(240,214),(258,224),(276,234),(250,226)]: p.line([(x,y),(x+5,y-3)],1.3,0.2)
    # dirt: stains with scribble hatching, a torn patch with stitches
    for (cx,cy,r) in [(178,156,9),(130,184,8),(252,226,6)]:
        pts=[(cx+r*np.cos(t)*(1+0.3*np.sin(3*t)),cy+r*0.7*np.sin(t)*(1+0.3*np.cos(2*t))) for t in np.linspace(0,6.28,14)]
        p.poly(pts,1.6,0.4); p.hatch(pts,gap=3.5,ang=30,t=1.2)
    p.poly([(118,128),(136,124),(138,140),(120,143)],1.8,0.3)
    for k in range(4): p.line([(117+k*6,125+k*-1),(120+k*6,129+k*-1)],1.2,0.1)
    # squatting legs in a lungi, feet on the counter
    p.curve([(58,190),(50,236),(58,284),(78,322)],3.4,0.4)
    p.line([(78,322),(200,326)],3.2,0.3)
    p.curve([(182,214),(212,222),(236,240)],3.2,0.3)
    p.curve([(236,240),(240,280),(238,320)],3.2,0.3)
    p.curve([(206,246),(210,286),(212,322)],2.6,0.3)
    p.curve([(200,326),(222,330),(250,328),(252,320),(238,318)],3.0,0.2)
    p.curve([(206,300),(222,304),(240,300)],1.8,0.3)
    p.curve([(76,300),(150,268),(232,232)],3.0,0.3)                      # thigh under the lungi
    p.curve([(226,228),(240,226),(246,236)],2.6,0.2)                     # knee
    p.curve([(96,250),(130,236),(160,232)],1.5,0.4); p.curve([(90,312),(130,300),(180,292)],1.5,0.4)
    c.a=np.minimum(c.a,p.ink())
    return c
if __name__=="__main__":
    c=old_cook(); a=c.a[0:290,40:345]
    Image.fromarray((a*255).astype(np.uint8)).resize((a.shape[1]*2,a.shape[0]*2),Image.LANCZOS).save('cook2.png')
