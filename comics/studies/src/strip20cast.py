"""Strip 20 cast: figures recombined from cut-outs of strips 01-19 (read-only sources)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from pen import Pen
from scipy import ndimage

def keep(a, poly, fill=1.0):
    """whiten everything outside poly"""
    m=np.zeros(a.shape,np.uint8); cv2.fillPoly(m,[np.int32(poly)],1); a=a.copy(); a[m==0]=fill; return a

def wipe(a, poly):
    m=np.zeros(a.shape,np.uint8); cv2.fillPoly(m,[np.int32(poly)],1); a=a.copy(); a[m>0]=1; return a

def drop_inside(a, box, thr=0.5):
    """remove ink strokes (connected components) lying wholly inside box"""
    x0,y0,x1,y1=box; lab,n=ndimage.label(a<thr); a=a.copy()
    for i,sl in enumerate(ndimage.find_objects(lab)):
        if sl and sl[1].start>=x0 and sl[1].stop<=x1 and sl[0].start>=y0 and sl[0].stop<=y1:
            m=lab==i+1; m=ndimage.binary_dilation(m,iterations=2); a[m]=1
    return a

def ink_on(a, fn, seed=1):
    p=Pen(a.shape[1],a.shape[0],seed=seed); fn(p); return np.minimum(a,p.ink())

def rescale(a, s, target=None):
    """resize line art; when enlarging, pull stroke weight back so pen weight stays ~house weight"""
    b=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    if s>1.05:
        k=int(round((s-1)*3))
        if k>=1: b=ndimage.grey_dilation(b,size=(k+1,k+1))  # lighten = thinner ink
        b=cv2.GaussianBlur(b,(0,0),0.7)
        b=np.clip((b-0.15)/0.6,0,1)
    return np.clip(b,0,1)

# ---------------- SPECS: strip 16 panel 1 (3/4 head, speaking, shirt) mirrored to face right
def specs():
    a=crop(16,(220,180,640,660))[:, ::-1].copy()          # 420x480, now faces right
    body=keep(a,[(126,4),(318,46),(318,66),(290,66),(287,108),(284,178),(266,198),(244,226),(300,250),(304,262),
                 (240,262),(236,330),(240,480),(96,480),(96,205),(120,175)])
    body=wipe(body,[(96,330),(130,330),(130,480),(96,480)])          # chair seat / elbow clutter at the back
    body=wipe(body,[(268,96),(300,96),(300,200),(262,200)])          # fist remnants by the cheek
    body=wipe(body,[(250,238),(310,238),(310,480),(250,480)])        # raised upper arm
    body=wipe(body,[(218,322),(250,322),(250,384),(218,384)])        # desk edges
    body=wipe(body,[(120,400),(250,400),(250,480),(120,480)])        # desk front
    sl=a[205:330, 18:96][:, ::-1].copy()                            # back sleeve, mirrored for the near sleeve
    sl=keep(sl,[(0,0),(78,0),(78,125),(0,125)])
    c=Canvas(470,560); c.a[:480,:420]=body
    back=keep(a,[(18,205),(96,205),(96,300),(18,330)])               # back sleeve kept in place
    c.a[:480,:420]=np.minimum(c.a[:480,:420],back)
    c.paste(sl,236,248,mask=silhouette(sl,7))
    def joins(p):
        p.line([(266,87),(279,86),(279,133),(266,134)],3.8,0.1)         # near lens rim, was under the fist
        p.curve([(279,140),(280,160),(274,180),(262,198)],4.2,0.15)     # cheek and jaw
        p.curve([(78,214),(96,200),(121,180)],4.0,0.15)                 # back shoulder
        p.curve([(30,330),(28,400),(30,470),(34,560)],4.4,0.3)         # back arm down out of frame
        p.curve([(82,322),(84,400),(88,470),(92,560)],4.0,0.3)
        p.curve([(250,372),(254,450),(258,560)],4.0,0.3)               # near arm
        p.curve([(306,372),(312,450),(316,560)],4.4,0.3)
    c.a=ink_on(c.a,joins,seed=3)
    return c.a

# ---------------- CURLY: strip 17 panel 1 (3/4 facing left, crew-neck T-shirt); aghast mouth closed
def curly():
    a=crop(17,(440,180,760,700)).copy()                     # 320x520
    a=keep(a,[(52,18),(272,18),(276,180),(298,226),(298,372),(262,372),(200,368),(140,340),(92,318),(92,240),(60,200)])
    a=drop_inside(a,(125,185,190,232))                                 # aghast open mouth out
    c=Canvas(380,620); c.a[:520,:320]=a
    def joins(p):
        p.curve([(138,199),(152,201),(166,199),(176,196)],3.6,0.1)      # closed mouth, a little sceptical
        p.line([(149,214),(163,214)],2.6,0.1)                          # lower lip
        p.curve([(96,300),(97,380),(100,470),(104,620)],4.2,0.3)        # near arm hangs down
        p.curve([(140,300),(143,380),(146,470),(150,620)],4.0,0.3)
        p.curve([(292,240),(318,262),(332,310),(336,400),(340,620)],4.4,0.3)   # back shoulder and arm
        p.curve([(296,372),(300,470),(304,620)],3.6,0.3)
    c.a=ink_on(c.a,joins,seed=5)
    return c.a

def rotate(a, deg, pivot, size=None):
    h,w=a.shape; M=cv2.getRotationMatrix2D(tuple(map(float,pivot)),deg,1.0)
    return np.clip(cv2.warpAffine(a,M,size or (w,h),flags=cv2.INTER_CUBIC,borderValue=1.0),0,1)

# ---------------- SPIKE: strip 08 panel 1 (seated, vest, facing right); head tipped back asleep, legs stretched out
def spike_upper():
    a=crop(8,(150,190,580,630)).copy()                        # 430x440
    a=drop_inside(a,(152,96,186,126))                          # open eye out (redrawn shut)
    a=ink_on(a,lambda p:(p.curve([(158,112),(166,117),(176,114)],3.6,0.1),
                         p.line([(160,108),(176,104)],2.4,0.1)),seed=7)   # shut lid + lid crease
    a=drop_inside(a,(50,382,290,445))                          # crosshatched ledge under him
    a=drop_inside(a,(180,0,215,60))                            # speech-tail stroke above the head
    a=keep(a,[(0,0),(222,0),(222,172),(200,182),(200,262),(196,300),(214,340),(214,390),(130,416),(60,392),(0,312)])
    a=wipe(a,[(0,205),(22,205),(18,236),(0,236)])               # ledge stub behind his back
    head=keep(a,[(30,0),(222,0),(222,176),(150,180),(120,172),(60,150),(30,90)])
    body=wipe(a,[(30,0),(222,0),(222,176),(150,180),(120,172),(60,150),(30,90)])
    body=np.minimum(body,keep(a,[(100,150),(150,168),(150,200),(100,200)]))   # keep the neck
    head=rotate(head,26,(118,170))                             # tip the head back against the wall
    up=np.minimum(body,head)
    P=np.ones((480,500),np.float32); P[40:480,70:500]=up       # pad so the lean stays in frame
    return rotate(P,9,(190,440))                              # lean the whole torso back a little

def shoe(deg=65):
    """specs' shoe from strip 03 panel 3 (left foot), mirrored and tipped heel-down/toe-up"""
    a=crop(3,(1695,525,1835,650))
    a=keep(a,[(0,0),(140,0),(140,60),(125,106),(0,106)])
    a=wipe(a,[(0,0),(140,0),(140,20),(0,20)])                 # trouser leg above the hem
    P=np.ones((260,260),np.float32); P[60:185,60:200]=a[:, ::-1]
    r=rotate(P,deg,(130,120))
    ys,xs=np.nonzero(r<0.5); return r[ys.min()-4:ys.max()+4, xs.min()-4:xs.max()+4]

def spike(ankle=(520,414)):
    up=spike_upper()
    c=Canvas(820,500); c.a[:480,:500]=up
    c.white([(200,384),(300,384),(300,470),(200,470)])         # old ledge seat curve; the legs take over here
    ax,ay=ankle
    def legs(p):
        p.curve([(262,364),(340,368),(410,374),(430,370),(470,378),(ax,ay-24)],4.2,0.3)   # near leg top, knee bump
        p.curve([(196,446),(330,448),(450,446),(ax,ay+22)],4.4,0.3)                         # underside on the floor
        p.curve([(306,358),(420,362),(520,370),(ax+34,ay-44)],3.4,0.3)                      # far leg behind
        p.curve([(418,382),(432,392),(450,388)],2.2,0.2)                                    # knee crease
        p.line([(300,420),(350,424)],1.8,0.3); p.line([(470,414),(512,418)],1.8,0.3)      # trouser folds
    c.a=ink_on(c.a,legs,seed=9)
    fa=rescale(shoe(38),0.94); h,w=fa.shape                    # far foot: tipped outwards, a touch smaller
    c.paste(fa,ax+38-14,ay-60-h//2,mask=silhouette(fa,7))
    sh=shoe(66); h,w=sh.shape                                  # near foot: toe straight up
    c.paste(sh,ax-12,ay-h//2-2,mask=silhouette(sh,7))
    return c.a

if __name__=="__main__":
    out=sys.argv[1] if len(sys.argv)>1 else 'cast.png'
    for f in (specs,curly,spike):
        Image.fromarray(np.uint8(np.clip(f(),0,1)*255)).save(out.replace('.png','-'+f.__name__+'.png'))
