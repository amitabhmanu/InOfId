from kit import *
PAD=40
def specs_head11():
    H=crop(11,(260,150,460,334))
    keep=np.zeros(H.shape,np.uint8)
    cv2.fillPoly(keep,[np.int32([(48,72),(72,36),(120,24),(172,26),(170,80),(166,170),(132,184),(100,184),(58,160),(44,110)])],1)
    H[keep==0]=1
    return H
def specs_sit(head=None, hs=1.15, hx=82, hy=15-23):
    b=crop(3,(1680,160,2140,650))
    c=Canvas(b.shape[1],b.shape[0]+PAD); c.a[PAD:]=b
    c.white([(0,0),(460,0),(460,30+PAD),(0,30+PAD)])
    c.white([(0,0),(14,0),(14,530),(0,530)]); c.white([(440,0),(460,0),(460,530),(440,530)])
    c.white([(92,30+PAD),(280,30+PAD),(270,150+PAD),(250,190+PAD),(222,203+PAD),(190,195+PAD),(150,170+PAD),(100,125+PAD)])
    c.white([(295,0),(345,0),(345,85),(295,85)])
    H=specs_head11() if head is None else head
    c.paste(H,hx,hy+PAD,scale=hs,mask=silhouette(H,9))
    c.line([(98,158+PAD),(128,162+PAD),(158,178+PAD)],4)
    return c
if __name__=="__main__":
    specs_sit().save('studyA.png')
