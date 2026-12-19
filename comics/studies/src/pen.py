"""Hand-pen strokes on a numpy canvas (1=white). Supersampled, slight wobble and pressure."""
import numpy as np, cv2, random
SS=3
class Pen:
    def __init__(s,w,h,seed=1):
        s.w,s.h=w,h; s.m=np.zeros((h*SS,w*SS),np.uint8); s.rng=random.Random(seed)
    def _pts(s,pts,wob):
        pts=np.array(pts,float)
        # resample densely
        out=[pts[0]]
        for a,b in zip(pts[:-1],pts[1:]):
            n=max(2,int(np.hypot(*(b-a))/6))
            for t in np.linspace(0,1,n)[1:]: out.append(a+(b-a)*t)
        out=np.array(out)
        # low-frequency wobble
        if wob>0 and len(out)>2:
            ph=s.rng.uniform(0,6.28); f=s.rng.uniform(0.02,0.05)
            d=np.diff(out,axis=0,prepend=out[:1]); nrm=np.stack([-d[:,1],d[:,0]],1); nl=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-6; nrm/=nl
            L=np.cumsum(np.linalg.norm(d,axis=1))
            out=out+nrm*(wob*np.sin(L*f+ph))[:,None]
        return out
    def line(s,pts,t=4.0,wob=0.8,taper=True):
        p=s._pts(pts,wob)*SS
        n=len(p)
        for i in range(n-1):
            k=i/(n-1)
            tt=t*(0.75+0.25*np.sin(np.pi*k)) if taper else t
            cv2.line(s.m,tuple(np.int32(p[i])),tuple(np.int32(p[i+1])),255,max(1,int(round(tt*SS))),cv2.LINE_AA)
    def poly(s,pts,t=4,wob=0.8,closed=True):
        pts=list(pts)+([pts[0]] if closed else []); s.line(pts,t,wob,taper=False)
    def curve(s,pts,t=4,wob=0.6,n=40):
        """Catmull-Rom through pts"""
        P=np.array(pts,float); P=np.vstack([P[0],P,P[-1]]); out=[]
        for i in range(1,len(P)-2):
            p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
            for u in np.linspace(0,1,n,endpoint=False):
                out.append(0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3))
        out.append(P[-2]); s.line(out,t,wob)
    def hatch(s,poly,gap=9,ang=45,t=1.8,cross=False):
        m=np.zeros((s.h,s.w),np.uint8); cv2.fillPoly(m,[np.int32(poly)],1)
        ys,xs=np.nonzero(m); 
        if len(xs)==0: return
        cx,cy=xs.mean(),ys.mean(); R=int(np.hypot(xs.max()-xs.min(),ys.max()-ys.min()))
        for a in ([ang,ang+90] if cross else [ang]):
            th=np.radians(a); d=np.array([np.cos(th),np.sin(th)]); nrm=np.array([-d[1],d[0]])
            for off in np.arange(-R,R,gap):
                o=off+s.rng.uniform(-1.5,1.5)
                ts=np.linspace(-R,R,int(2*R))
                seg=np.array([cx,cy])+nrm*o+np.outer(ts,d)
                ok=[(0<=x<s.w and 0<=y<s.h and m[int(y),int(x)]) for x,y in seg]
                run=[]
                for p,k in zip(seg,ok):
                    if k: run.append(p)
                    elif run:
                        if len(run)>3: s.line([run[0],run[-1]],t,0.3,False)
                        run=[]
                if len(run)>3: s.line([run[0],run[-1]],t,0.3,False)
    def ink(s):
        a=cv2.resize(s.m,(s.w,s.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        return 1-a*0.96
