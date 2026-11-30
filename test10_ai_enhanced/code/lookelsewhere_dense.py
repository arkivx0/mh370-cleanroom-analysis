# Original-only look-elsewhere test with dense locus sampling (see dense_check.py); grid vx -1600..1600 step 400, vy -400..400 step 200; cells with <500 px skipped.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
src=open('code/dense_check.py').read().split('\nout={}\n')[0]; exec(src)
rng=np.random.default_rng(51)
FO,FE=frames(20.7,21.6)
vxs=np.arange(-1600,1601,400); vys=np.arange(-400,401,200)
def gridmin(tf=None):
    best=(np.inf,None)
    for vy in vys:
        for vx in vxs:
            c,n=dscore(FO,'B',vx,vy,tf)
            if n>=500 and c<best[0]: best=(c,(int(vx),int(vy)))
    return best
real=gridmin(); print('original-only best (dense):',real,flush=True)
nulls=np.array([gridmin(W.rot(a))[0] for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,100)])
z=(real[0]-nulls.mean())/nulls.std()
print(f'null grid-minimum {nulls.mean():.2f}+-{nulls.std():.2f}, min {nulls.min():.2f}; real {real[0]:.2f}; z={z:.1f}; rank {(nulls<=real[0]).sum()}/100')
json.dump(dict(real=real,nulls=nulls.tolist(),z=float(z)),open('data/lookelsewhere_dense.json','w'))
