"""Capped version of match_sat.py: same idea (match the flash's added-light footprint in the satellite L eye
against asset frames + controls, saturation simulated by gain), but quarter-res template, fewer controls,
results streamed to data/sat_match.jsonl so partial runs are usable."""
import numpy as np,cv2,json,sys,os,itertools,time
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
def eye(n): return cv2.cvtColor(cv2.imread(f'{ROOT}/frames/sat_{n}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)[:,25:615]
add=np.clip(eye(SAT_FLASH)-eye(SAT_PRE),0,None)
win=add[90:290,360:580]
DSF=4
TPL=cv2.resize(win,(win.shape[1]//DSF,win.shape[0]//DSF),interpolation=cv2.INTER_AREA)
SC=np.exp(np.linspace(np.log(0.05),np.log(3.0),14))/ (DSF/2); ROT=np.arange(0,360,30); ASP=[0.85,1.0,1.2]; GAIN=[1,4]
def load(key): return synth_ring(int(key[3:])) if key.startswith('SYN') else asset_lum(key)
def run(key):
    A0=load(key); best=(-2,None)
    if A0.max()<10: return key,best
    A0=cv2.resize(A0,(320,240),interpolation=cv2.INTER_AREA)  # half-res asset; scales doubled to compensate
    for g in GAIN:
        A=np.clip(A0*g,0,255)
        for s,rot,asp,mir in itertools.product(SC*2,ROT,ASP,(0,1)):
            C,M=warp_to_canvas(A,s,rot,asp,mir,*TPL.shape)
            v=float(mt(C,TPL,minsd=2.0).max())
            if v>best[0]: best=(v,dict(g=g,s=float(s),rot=float(rot),asp=asp,mir=mir))
    return key,best
if __name__=='__main__':
    keys=[]
    for c in CLIPS: keys+=[(c,f) for f in clip_frames(c,1 if c=='SHOCKWV' else (3 if c in('DEPTHSHO','BLUESHOC') else 8))]
    keys+=[('SYNTH','SYN%d'%k) for k in range(15)]
    lab={k:c for c,k in keys}
    out=f'{ROOT}/data/sat_match.jsonl'; done=set()
    if os.path.exists(out): done={json.loads(l)['key'] for l in open(out)}
    todo=[k for _,k in keys if k not in done]; print('todo',len(todo),flush=True); t0=time.time()
    with Pool(7) as p, open(out,'a') as fh:
        for j,(k,b) in enumerate(p.imap_unordered(run,todo)):
            fh.write(json.dumps(dict(key=k,clip=lab[k],frame=os.path.basename(k),score=b[0],params=b[1]))+'\n'); fh.flush()
            if j%10==0: print(j,round(time.time()-t0),flush=True)
    print('done',round(time.time()-t0),flush=True)
