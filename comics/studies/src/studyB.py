from kit import *
def curly_side():
    k=crop(8,(130,180,600,610))
    c=Canvas(k.shape[1],k.shape[0]); c.a=k.copy()
    c.white([(30,0),(330,0),(330,150),(222,192),(190,196),(150,190),(118,182),(30,175)])
    c.white([(200,0),(470,0),(470,60),(200,60)])
    R=crop(17,(1975,172,2128,345))[:, ::-1].copy()
    R[:, :6]=1  # drop border remnants
    m=silhouette(R,9)
    c.paste(R,94,39,mask=m)
    return c
if __name__=="__main__":
    c=curly_side(); c.save('studyB.png')

def curly_side_tshirt():
    c=curly_side()
    c.white([(96,200),(152,200),(152,246),(96,246)])
    c.line([(112,177),(96,179),(78,183)],4)
    c.line([(104,186),(118,193),(134,194),(150,187)],4)          # crew neck band
    c.line([(106,193),(120,200),(136,200),(152,193)],3)
    c.line([(176,205),(206,214),(222,240),(225,272)],4)          # sleeve outer
    c.line([(225,272),(196,279),(170,283),(150,284)],4)          # hem
    c.line([(223,264),(196,271),(170,275),(150,276)],3)          # sleeve band
    return c
if __name__=="__main__":
    curly_side_tshirt().save('studyB.png')
