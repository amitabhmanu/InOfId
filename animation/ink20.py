import cv2,numpy as np,sys
from skimage.morphology import skeletonize
from skimage.filters import apply_hysteresis_threshold
lo,hi,R,bl,cl=[float(v) for v in sys.argv[1:6]]
im=cv2.imread('/mnt/project-files/IofIa2/comics/20.JPG',0).astype(np.float32)
src=np.float32([[294,450],[3564,482],[3572,1435],[282,1415]])
W,H=2128,628; S=2
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]])*S)
w=cv2.warpPerspective(im,M,(W*S,H*S),flags=cv2.INTER_CUBIC,borderValue=200)
bg=cv2.GaussianBlur(w,(0,0),30)
dark0=np.clip((1-np.clip(w/bg,0,1.2))/0.16,0,1)
# text box (output coords) -> handled separately with fine threshold
tx0,ty0,tx1,ty1=[v*S for v in (330,12,975,98)]
dark=cv2.GaussianBlur(dark0,(0,0),bl)
m=apply_hysteresis_threshold(dark,lo,hi).astype(np.uint8)
k=int(cl); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
e=14; m[:e]=0;m[-e:]=0;m[:,:e]=0;m[:,-e:]=0
m[ty0:ty1,tx0:tx1]=0
n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
m=np.isin(lab,[i for i in range(1,n) if st[i,4]>=150]).astype(np.uint8)
sk=skeletonize(m>0).astype(np.uint8)
K=np.ones((3,3),np.float32)
def endpoints(a): return (a>0)&(cv2.filter2D(a,-1,K,borderType=cv2.BORDER_CONSTANT)==2)
def branchpts(a): return (a>0)&(cv2.filter2D(a,-1,K,borderType=cv2.BORDER_CONSTANT)>=4)
orig=sk.copy()
removed=np.zeros_like(sk)
for _ in range(int(sys.argv[6])):
    ep=endpoints(sk); sk[ep]=0; removed[ep]=1
# regrow ends of real lines: restore removed pixels connected to surviving lines but only along chains not ending at a removed spur from a branch
# simple: dilate survivors back along orig for same number of steps
grow=sk.copy()
for _ in range(int(sys.argv[6])):
    grow=(cv2.dilate(grow,np.ones((3,3),np.uint8))&orig)
# a regrown pixel is kept only if its chain doesn't start at a branch point of the pruned skeleton
bp=branchpts(sk).astype(np.uint8)
nl,lab=cv2.connectedComponents((grow&(1-sk)).astype(np.uint8),connectivity=8)
nearbp=cv2.dilate(bp,np.ones((5,5),np.uint8))
bad=np.unique(lab[(nearbp>0)&(lab>0)])
regrow=(lab>0)&~np.isin(lab,bad)
sk=(sk|regrow).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(sk,8)
sk=np.isin(lab,[i for i in range(1,n) if st[i,4]>=30]).astype(np.uint8)
dt=cv2.distanceTransform(1-sk,cv2.DIST_L2,5)
ink=np.clip(R+0.5-dt,0,1)
ink=cv2.GaussianBlur(ink,(0,0),2.0); ink=np.clip((ink-0.5)*3+0.5,0,1)   # smooth wobble
# lettering: fine threshold, as drawn
t=cv2.GaussianBlur(dark0,(0,0),0.9)
tink=np.clip((t-0.42)/0.25,0,1)
tb=(tink>0.5).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(tb,8)
tink[np.isin(lab,[i for i in range(1,n) if st[i,4]<40])]=0
ink[ty0:ty1,tx0:tx1]=np.maximum(ink[ty0:ty1,tx0:tx1],tink[ty0:ty1,tx0:tx1])
out=(255*(1-ink)).astype(np.float32)
out=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA).astype(np.uint8)
canvas=np.full((725,2170),255,np.uint8);x0,y0=21,48
canvas[y0:y0+H,x0:x0+W]=out;cv2.rectangle(canvas,(x0,y0),(x0+W,y0+H),0,4)
cv2.imwrite('20-enhanced.png',cv2.cvtColor(canvas,cv2.COLOR_GRAY2RGB))
cv2.imwrite('20-zoom.png',canvas[48:520,21:1100]);cv2.imwrite('20-zoom2.png',canvas[48:600,1050:2150])
cv2.imwrite('20-prev.png',cv2.resize(canvas,(1085,362),interpolation=cv2.INTER_AREA))
