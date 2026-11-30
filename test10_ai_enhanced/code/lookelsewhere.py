# Original-only test (no input from the enhanced video): search the drift velocity grid in the ORIGINAL blue channel for the darkest orb-wake locus,
# and compare that best value with the best value found the same way on 150 randomly rotated loci (look-elsewhere / selection-bias control).
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
src=open('code/wake_scan2.py').read().split('out={}')[0]; exec(src)
rng=np.random.default_rng(41)
FO,FE=frames(20.7,21.6)
vxs=np.arange(-1600,1601,200); vys=np.arange(-400,401,200)
def gridmin(tf=None):
    S=np.array([[score(FO,'B',vx,vy,tf)[0] for vx in vxs] for vy in vys]); a=np.unravel_index(np.nanargmin(S),S.shape); return float(S[a]),(int(vxs[a[1]]),int(vys[a[0]]))
real=gridmin(); print('original-only best:',real,flush=True)
nulls=[gridmin(W.rot(a))[0] for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,150)]
nulls=np.array(nulls); z=(real[0]-nulls.mean())/nulls.std()
print(f'null grid-minimum {nulls.mean():.2f}+-{nulls.std():.2f}, min {nulls.min():.2f}; real {real[0]:.2f}; z={z:.1f}; rank {(nulls<=real[0]).sum()}/150')
json.dump(dict(real=real,nulls=nulls.tolist(),z=float(z)),open('data/lookelsewhere.json','w'))
