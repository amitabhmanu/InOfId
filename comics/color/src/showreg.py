# python3 showreg.py NN x y x0 y0 x1 y1 [scale]: show the region containing (x,y) in red, with walls in magenta
import json,sys,numpy as np
from PIL import Image, ImageDraw
args=sys.argv[1:]; sys.argv=['x',args[0]]
exec(open('src/colorize.py').read().replace('\nmain()\n','\n'))
nn=args[0]; x,y,x0,y0,x1,y1=map(int,args[1:7]); sc=float(args[7]) if len(args)>7 else 1
cfg=json.load(open('seeds/%s.json'%nn))
src=Image.open('../'+cfg['source']).convert('RGB'); g=np.asarray(src.convert('L')).astype(float)
lab,n=regions(g,cfg.get('close',2),cfg.get('walls',[]))
a=np.asarray(src).copy(); m=lab==lab[y,x]; a[m]=(a[m]*0.4+np.array([255,60,60])*0.6).astype(np.uint8)
im=Image.fromarray(a); d=ImageDraw.Draw(im)
for w in cfg.get('walls',[]): d.line([tuple(p) for p in w],fill=(255,0,255),width=3)
for gx in range(0,im.width,50): d.line([(gx,0),(gx,im.height)],fill=(0,160,255) if gx%250==0 else (170,170,170))
for gy in range(0,im.height,50): d.line([(0,gy),(im.width,gy)],fill=(0,160,255) if gy%250==0 else (170,170,170))
im=im.crop((x0,y0,x1,y1)); im=im.resize((int(im.width*sc),int(im.height*sc)))
im.save('work/%s-reg.png' % nn)
