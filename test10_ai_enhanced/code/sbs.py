import cv2,numpy as np,sys
sys.path.insert(0,'code'); from load import *
t0,t1,dt=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]
co=cv2.VideoCapture(ORIG); ce=cv2.VideoCapture(ENH); rows=[]
for t in np.arange(t0,t1,dt):
    ce.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,e=ce.read()
    co.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*24))); ok,o=co.read()
    o=cv2.resize(o[:,CX0:CX1],(958,716)); b=cv2.cvtColor(o[...,0],cv2.COLOR_GRAY2BGR)
    r=np.hstack([e,o,b]); r=cv2.resize(r,None,fx=0.4,fy=0.4)
    cv2.putText(r,f'{t:.2f}s',(5,20),0,0.6,(0,0,255),2); rows.append(r)
cv2.imwrite(out,np.vstack(rows))
