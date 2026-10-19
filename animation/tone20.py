import cv2,numpy as np,sys
lo,hi,g=[float(v) for v in sys.argv[1:4]]
im=cv2.imread('/mnt/project-files/IofIa2/comics/20.JPG',0).astype(np.float32)
src=np.float32([[294,450],[3564,482],[3572,1435],[282,1415]])
W,H=2128,628; S=2
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]])*S)
w=cv2.warpPerspective(im,M,(W*S,H*S),flags=cv2.INTER_CUBIC,borderValue=200)
bg=cv2.GaussianBlur(w,(0,0),25)
dark=np.clip(1-w/bg,0,1)
dark=cv2.GaussianBlur(dark,(0,0),0.8)
t=np.clip((dark-lo)/(hi-lo),0,1)**g
# drop specks
b=(t>0.35).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(b,8)
keep=np.isin(lab,[i for i in range(1,n) if st[i,4]>=60])
keep=cv2.dilate(keep.astype(np.uint8),np.ones((7,7),np.uint8))>0
t[~keep]=0
e=16; t[:e]=0;t[-e:]=0;t[:,:e]=0;t[:,-e:]=0
out=(255*(1-t)).astype(np.float32)
out=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA).astype(np.uint8)
canvas=np.full((725,2170),255,np.uint8);x0,y0=21,48
canvas[y0:y0+H,x0:x0+W]=out;cv2.rectangle(canvas,(x0,y0),(x0+W,y0+H),0,4)
cv2.imwrite('20-tone.png',cv2.cvtColor(canvas,cv2.COLOR_GRAY2RGB))
cv2.imwrite('z1.png',canvas[48:520,21:1100]);cv2.imwrite('z2.png',canvas[48:600,1050:2150])
