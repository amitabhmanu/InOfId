import numpy as np, cv2
from PIL import Image
from sheets import src
def strip(n): return np.array(Image.open(src(n)).convert('L')).astype(np.float32)/255.0
def crop(n,box):
    x0,y0,x1,y1=box; a=strip(n)[y0:y1,x0:x1].copy()
    return np.clip((a-0.08)/0.8,0,1)
class Canvas:
    def __init__(s,w,h): s.a=np.ones((h,w),np.float32)
    def white(s,pts):  # polygon to white
        m=np.zeros(s.a.shape,np.uint8); cv2.fillPoly(m,[np.int32(pts)],1); s.a[m>0]=1
    def paste(s,img,x,y,scale=1.0,flip=False,mask=None):
        if flip: img=img[:,::-1]; mask=None if mask is None else mask[:,::-1]
        if scale!=1: 
            img=cv2.resize(img,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
            if mask is not None: mask=cv2.resize(mask,(img.shape[1],img.shape[0]))
        h,w=img.shape; H,W=s.a.shape
        x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
        sub=img[y0-y:y1-y,x0-x:x1-x]; sub=np.clip(np.where(sub>0.72,1.0,sub),0,1); reg=s.a[y0:y1,x0:x1]
        if mask is not None:
            mk=mask[y0-y:y1-y,x0-x:x1-x]>0.5; reg[mk]=1
        s.a[y0:y1,x0:x1]=np.minimum(reg,sub) if mask is None else np.where(mask[y0-y:y1-y,x0-x:x1-x]>0.5,np.minimum(reg,sub),reg)
    def line(s,pts,t=4):
        m=np.zeros(s.a.shape,np.uint8); cv2.polylines(m,[np.int32(pts)],False,255,t,cv2.LINE_AA); s.a=np.minimum(s.a,1-m/255.0*0.95)
    def save(s,p): Image.fromarray((np.clip(s.a,0,1)*255).astype(np.uint8)).save(p)
def silhouette(img,close=6):
    ink=(img<0.55).astype(np.uint8)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close))
    d=cv2.dilate(ink,k)
    h,w=d.shape; ff=d.copy(); m=np.zeros((h+2,w+2),np.uint8)
    for (x,y) in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
        if ff[y,x]==0: cv2.floodFill(ff,m,(x,y),2)
    sil=(ff!=2).astype(np.uint8)
    sil=cv2.erode(sil,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    return sil.astype(np.float32)
