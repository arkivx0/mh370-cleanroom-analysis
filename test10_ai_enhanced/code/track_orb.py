# track orbs + plane in original (frames 480-560, 20.0-23.3 s) via green channel blobs; coordinates in 960x720 active area
import cv2,numpy as np,sys,json
from scipy import ndimage
sys.path.insert(0,'code'); from load import *
co=cv2.VideoCapture(ORIG); co.set(cv2.CAP_PROP_POS_FRAMES,480); out=[]
for j in range(480,561):
    ok,o=co.read(); o=o[:,CX0:CX1].astype(np.float32); g=o[...,1]
    lab,n=ndimage.label(g>40); objs=[]
    for k in range(1,n+1):
        yy,xx=np.where(lab==k)
        if len(yy)<20: continue
        w=g[yy,xx]; objs.append(dict(area=int(len(yy)),x=float((xx*w).sum()/w.sum()),y=float((yy*w).sum()/w.sum())))
    plane=[b for b in objs if b['area']>=2000]; orbs=[b for b in objs if b['area']<2000]
    out.append(dict(j=j,t=j/24,plane=plane,orbs=orbs))
    print(j, round(j/24,2), [(b['area'],round(b['x']),round(b['y'])) for b in plane], [(b['area'],round(b['x']),round(b['y'])) for b in orbs])
json.dump(out,open('data/orb_track.json','w'))
