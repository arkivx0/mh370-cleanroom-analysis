"""Satellite flash: only one distinct flash image, saturated, lower half merged with cloud. Test the only usable
information (added-light footprint above the cloud line) against SHOCKWV frames and controls, with saturation simulated."""
import numpy as np,cv2,json,sys,os,itertools
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
def eye(n): return cv2.cvtColor(cv2.imread(f'{ROOT}/frames/sat_{n}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)[:,25:615]
add=np.clip(eye(SAT_FLASH)-eye(SAT_PRE),0,None)     # light added by the flash
win=add[90:290,360:580]                               # flash + margin, eye coords (cloud top ~y=200 is included as clipped region)
TPL=cv2.resize(win,(win.shape[1]//2,win.shape[0]//2),interpolation=cv2.INTER_AREA)
SC=np.exp(np.linspace(np.log(0.05),np.log(3.0),14)); ROT=np.arange(0,360,30); ASP=[0.85,1.0,1.2]; GAIN=[1,4]
def load(key): return synth_ring(int(key[3:])) if key.startswith('SYN') else asset_lum(key)
def run(key):
    A0=load(key); best=(-2,None)
    if A0.max()<10: return key,best
    for g in GAIN:
        A=np.clip(A0*g,0,255)
        for s,rot,asp,mir in itertools.product(SC,ROT,ASP,(0,1)):
            C,M=warp_to_canvas(A,s,rot,asp,mir,*TPL.shape)
            v=float(mt(C,TPL).max())
            if v>best[0]: best=(v,dict(g=g,s=float(s),rot=float(rot),asp=asp,mir=mir))
    return key,best
if __name__=='__main__':
    keys=[]
    for c in CLIPS: keys+=[(c,f) for f in clip_frames(c,1 if c in ('SHOCKWV','DEPTHSHO') else (2 if c=='BLUESHOC' else 6))]
    keys+=[('SYNTH','SYN%d'%k) for k in range(25)]
    with Pool(7) as p: r=dict(p.map(run,[k for _,k in keys],chunksize=1))
    out=[dict(clip=c,frame=os.path.basename(k),score=r[k][0],params=r[k][1]) for c,k in keys]
    json.dump(out,open(f'{ROOT}/data/sat_match.json','w'),indent=1)
    for c in list(CLIPS)+['SYNTH']:
        L=sorted([o for o in out if o['clip']==c],key=lambda o:-o['score'])
        print(c,[(o['frame'],round(o['score'],3)) for o in L[:3]])
