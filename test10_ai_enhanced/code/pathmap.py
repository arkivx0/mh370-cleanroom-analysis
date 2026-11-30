import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
en=json.load(open('data/enh_track.json'))
ce=cv2.VideoCapture(ENH); tiles=[]
orbp=[(d['t'],d['orbs'][0]['x'],d['orbs'][0]['y']) for d in en if d['orbs'] and 20.2<d['t']<22.9]
for t in [21.5,21.8,22.1,22.4]:
    ce.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,e=ce.read(); g=e[...,1].astype(np.float32)
    hp=cv2.GaussianBlur(g,(0,0),1.5)-cv2.GaussianBlur(g,(0,0),20)
    v=cv2.cvtColor(np.clip(128+hp*5,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    for (tt,x,y) in orbp:
        c=(0,0,255) if tt<=t else (255,128,0)
        cv2.circle(v,(int(x),int(y)),3,c,-1)
    cv2.putText(v,f'enh {t:.2f}s  red=orb past, blue=orb future',(10,30),0,0.8,(0,255,255),2); tiles.append(v)
cv2.imwrite('frames/pathmap.png',cv2.resize(np.vstack([np.hstack(tiles[:2]),np.hstack(tiles[2:])]),None,fx=0.6,fy=0.6))
