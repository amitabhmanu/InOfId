import json,sys,numpy as np
from PIL import Image
sys.argv=['x',sys.argv[1]]
exec(open('src/colorize.py').read().replace('\nmain()\n','\n'))
nn=sys.argv[1]; cfg=json.load(open('seeds/%s.json'%nn))
g=np.asarray(Image.open('../'+cfg['source']).convert('L')).astype(float)
lab,n=regions(g,cfg.get('close',2),cfg.get('walls',[]))
sizes=np.bincount(lab.ravel())
for f in cfg["fills"]:
    c,x,y=f[:3]; print(c,x,y,lab[y,x],sizes[lab[y,x]])
