import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
tr=json.load(open('data/orb_track.json'))
x0,y0,x1,y1=[int(v) for v in sys.argv[2].split(',')]; ts=np.arange(*[float(v) for v in sys.argv[3].split(',')])
ce=cv2.VideoCapture(ENH); tiles=[]
for t in ts:
    ce.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,e=ce.read()
    g=e[...,1].astype(np.float32); hp=g-cv2.GaussianBlur(g,(0,0),25)
    v=cv2.cvtColor(np.clip(128+hp*5,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)[y0:y1,x0:x1].copy()
    d=min(tr,key=lambda d:abs(d['t']-t))
    for b in d['orbs']: cv2.circle(v,(int(b['x'])-x0,int(b['y'])-y0),14,(0,0,255),1)
    cv2.putText(v,f'{t:.2f}',(5,20),0,0.6,(0,255,255),2); tiles.append(v)
n=len(tiles); c=int(sys.argv[4]); 
while len(tiles)%c: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(tiles[k:k+c]) for k in range(0,len(tiles),c)]))
