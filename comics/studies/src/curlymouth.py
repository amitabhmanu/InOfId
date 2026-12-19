from scene import *
def curly_open():
    cu,seat=curly_ready()
    k=Canvas(cu.shape[1],cu.shape[0]); k.a=cu.copy()
    k.white([(286,201),(314,201),(314,231),(286,231)])
    p=Pen(cu.shape[1],cu.shape[0],seed=9)
    p.curve([(275,196),(279,201),(287,201)],3.4,0.1); p.curve([(287,201),(287,205),(289,208)],3.4,0.1)
    p.curve([(292,221),(293,227),(298,232),(306,236)],3.4,0.1)
    p.line([(304,212),(306,206)],2.0,0.1)
    k.a=np.minimum(k.a,p.ink())
    m=np.zeros(cu.shape,np.uint8); cv2.fillPoly(m,[np.int32([(289,207),(306,210),(305,216),(292,222)])],1)
    k.a[m>0]=0.05
    return k.a,seat
if __name__=="__main__":
    a,_=curly_open()
    Image.fromarray((a[100:280,220:420]*255).astype(np.uint8)).resize((600,540)).save('dbg.png')
