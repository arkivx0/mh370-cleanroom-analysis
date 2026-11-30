import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
tr=json.load(open('data/orb_track.json'))
ce=cv2.VideoCapture(ENH); co=cv2.VideoCapture(ORIG); rows=[]
for t in [float(x) for x in sys.argv[2].split(',')]:
    ce.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,e=ce.read()
    co.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*24))); ok,o=co.read(); o=cv2.resize(o[:,CX0:CX1],(958,716))
    g=e[...,1].astype(np.float32); hp=g-cv2.GaussianBlur(g,(0,0),20); v=np.clip(128+hp*6,0,255).astype(np.uint8)
    v=cv2.cvtColor(v,cv2.COLOR_GRAY2BGR); e2=e.copy()
    for d in tr:
        if d['t']<=t:
            for b in d['orbs']: cv2.circle(v,(int(b['x']),int(b['y'])),2,(0,0,255),-1)
    b=o[...,0].astype(np.float32); hb=b-cv2.GaussianBlur(b,(0,0),20); vb=cv2.cvtColor(np.clip(128+hb*3,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    r=np.hstack([e2,v,vb]); cv2.putText(r,f'{t:.2f}s',(10,40),0,1.2,(0,0,255),3); rows.append(cv2.resize(r,None,fx=0.5,fy=0.5))
cv2.imwrite(sys.argv[1],np.vstack(rows))
