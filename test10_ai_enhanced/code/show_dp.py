import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
P={p['i']:p for p in json.load(open('data/path_dp.json'))}
ce=cv2.VideoCapture(ENH); tiles=[]
for i in [int(x) for x in sys.argv[2].split(',')]:
    ce.set(1,i); ok,e=ce.read(); g=e[...,1].astype(np.float32); hp=cv2.GaussianBlur(g,(0,0),1)-cv2.GaussianBlur(g,(0,0),20)
    v=cv2.cvtColor(np.clip(128+hp*5,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR); v2=v.copy()
    p=P[i]
    for x,y in zip(p['xs'][::3],p['ys'][::3]): cv2.circle(v2,(x,y),1,(0,0,255),-1)
    t=np.hstack([v,v2])[300:620,450:1916-0]; cv2.putText(t,f'{i/30:.2f}s',(5,20),0,0.6,(0,255,255),2); tiles.append(t)
cv2.imwrite(sys.argv[1],cv2.resize(np.vstack(tiles),None,fx=0.7,fy=0.7))
