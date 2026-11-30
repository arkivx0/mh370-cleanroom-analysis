# per-frame affine (ECC) registration: enhanced frame -> original blue channel (4:3 active area), same timeline (t_orig = t_enh)
import numpy as np, cv2, json, sys
sys.path.insert(0,'code'); from load import *
co=cv2.VideoCapture(ORIG); ce=cv2.VideoCapture(ENH)
O=[]
while True:
    ok,f=co.read()
    if not ok: break
    O.append(f[:,CX0:CX1,0].copy())   # blue channel 960x720
    if len(O)>=24*62+5: break
O=np.array(O); print(O.shape)
res=[]; W=None
def hp(x): x=x.astype(np.float32); return x-cv2.GaussianBlur(x,(0,0),8)
i=0
while True:
    ok,f=ce.read()
    if not ok: break
    g=f[...,1]
    best=None
    for j in sorted(set([int(round(i*24/30))+d for d in (-1,0,1)])):
        if j<0 or j>=len(O): continue
        warp=np.array([[1,0,0],[0,1,0]],np.float32) if W is None else W.copy()
        try:
            cc,warp=cv2.findTransformECC(hp(cv2.resize(O[j],(958,716))) ,hp(g),warp,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-5),None,5)
        except cv2.error: continue
        if best is None or cc>best[0]: best=(cc,j,warp)
    if best is None: res.append(dict(i=i,cc=None)); i+=1; continue
    cc,j,warp=best
    if cc>0.5: W=warp
    else: W=None
    res.append(dict(i=i,j=j,cc=float(cc),warp=warp.tolist()))
    if i%60==0: print(i,j,round(cc,3),np.round(warp,3).tolist(),flush=True)
    i+=1
json.dump(res,open('data/registration.json','w'))
