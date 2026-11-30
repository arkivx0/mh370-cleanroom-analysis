# Split-half: drift velocity chosen on the ENHANCED video in one half of the approach window, original tested (dense) on the other half only.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
src=open('code/dense_check.py').read().split('\nout={}\n')[0]; exec(src)
rng=np.random.default_rng(61)
vxs=np.arange(-1600,1601,200); vys=np.arange(-400,401,100); out={}
for fit,test in [((20.7,21.15),(21.15,21.6)),((21.15,21.6),(20.7,21.15))]:
    FOa,FEa=frames(*fit); FOb,FEb=frames(*test)
    best=(np.inf,None)
    for vy in vys:
        for vx in vxs:
            c,n=dscore(FEa,'E',vx,vy)
            if n>=300 and c<best[0]: best=(c,(int(vx),int(vy)))
    v=best[1]; c,n=dscore(FOb,'B',*v); ctrl=np.array([dscore(FOb,'B',*v,W.rot(a))[0] for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,200)])
    z=(c-ctrl.mean())/ctrl.std(); key=f'fit{fit}_test{test}'
    out[key]=dict(v=v,claim=c,n=n,ctrl_mean=float(ctrl.mean()),ctrl_sd=float(ctrl.std()),z=float(z),rank=int((ctrl<=c).sum()))
    print(key,'v from enhanced',v,f'original path {c:.2f} (n={n}) ctrl {ctrl.mean():.2f}+-{ctrl.std():.2f} z={z:.1f} rank {(ctrl<=c).sum()}/200',flush=True)
json.dump(out,open('data/splithalf.json','w'))
