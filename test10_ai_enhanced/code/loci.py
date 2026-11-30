import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
en=json.load(open('data/enh_track.json'))
# enhanced-frame tracks (use largest plane blob = fuselage; orb = first)
P=[(d['t'],max(d['plane'],key=lambda b:b['area'])['x'],max(d['plane'],key=lambda b:b['area'])['y']) for d in en if d['plane'] and 20.79<d['t']<22.9]
O=[(d['t'],d['orbs'][0]['x'],d['orbs'][0]['y']) for d in en if d['orbs'] and 20.2<d['t']<22.9]
P=np.array(P);O=np.array(O)
def interp(A,t): return np.interp(t,A[:,0],A[:,1]),np.interp(t,A[:,0],A[:,2])
ce=cv2.VideoCapture(ENH); tiles=[]
for t in [21.5,21.8,22.1,22.4]:
    ce.set(cv2.CAP_PROP_POS_FRAMES,int(round(t*30))); ok,e=ce.read(); g=e[...,1].astype(np.float32)
    hp=cv2.GaussianBlur(g,(0,0),1.5)-cv2.GaussianBlur(g,(0,0),20)
    v=cv2.cvtColor(np.clip(128+hp*5,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    px,py=interp(P,t)
    for tk in np.arange(20.8,t,0.033):
        ox,oy=interp(O,tk); qx,qy=interp(P,tk)
        cv2.circle(v,(int(ox),int(oy)),3,(0,0,255),-1)             # A: air-fixed
        cv2.circle(v,(int(ox-qx+px),int(oy-qy+py)),3,(0,255,0),-1)  # B: plane-relative
    cv2.putText(v,f'{t:.2f}s red=orb path (air/screen) green=orb path rel. to plane',(10,30),0,0.7,(0,255,255),2); tiles.append(v)
cv2.imwrite('frames/loci.png',cv2.resize(np.vstack([np.hstack(tiles[:2]),np.hstack(tiles[2:])]),None,fx=0.6,fy=0.6))
