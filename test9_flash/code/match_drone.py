"""Search every asset frame (claimed SHOCKWV + controls + synthetic rings) for the best similarity/aspect/mirror
transform onto each distinct drone flash image; score by NCC. Coarse at 1/8, refine at 1/4, final scores at 1/2."""
import numpy as np, cv2, json, sys, os, itertools, time
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
DS=8
T={}
def templ(ds):
    if ds not in T:
        T[ds]=[cv2.resize(drone_signal(n),(960//ds,720//ds),interpolation=cv2.INTER_AREA) for n in DRONE_FLASH]
    return T[ds]
SC=np.exp(np.linspace(np.log(0.04),np.log(2.5),15)); ROT=np.arange(0,360,30); ASP=[0.8,1.0,1.25]
def load(key):
    if key.startswith('SYN'): return synth_ring(int(key[3:]))
    return asset_lum(key)
def coarse(key):
    A=load(key); tp=templ(DS); best=[(-2,None)]*len(tp)
    if A.max()<10: return key,best
    for s,rot,asp,mir in itertools.product(SC,ROT,ASP,(0,1)):
        C,M=warp_to_canvas(A,s,rot,asp,mir,tp[0].shape[0],tp[0].shape[1])
        if C.std()<1e-3: continue
        for i,t in enumerate(tp):
            mv=float(mt(C,t).max())
            if mv>best[i][0]: best[i]=(mv,dict(s=float(s),rot=float(rot),asp=asp,mir=mir))
    return key,best
def place(A,p,ds,tpl):
    f=DS/ds; C,M=warp_to_canvas(A,p['s']*f,p['rot'],p['asp'],p['mir'],tpl.shape[0],tpl.shape[1])
    R=mt(C,tpl); _,mv,_,(x,y)=cv2.minMaxLoc(R)
    return mv,C[y:y+tpl.shape[0],x:x+tpl.shape[1]],(x,y,M)
def final_scores(P,t2):
    return dict(ncc_low=ncc(cv2.GaussianBlur(P,(0,0),3),cv2.GaussianBlur(t2,(0,0),3)),
            ncc_band=ncc(bandpass(P,1.5,6),bandpass(t2,1.5,6)), ncc_fine=ncc(bandpass(P,1,3),bandpass(t2,1,3)),
            ncc_edge=ncc(edge(P),edge(t2)))
def refine(job):
    key,i,p=job; A=load(key); tp=templ(4)[i]; best=(-2,p)
    for ds_,dr,da in itertools.product([0.88,0.94,1,1.06,1.13],np.arange(-15,16,3),[0.93,1,1.07]):
        q=dict(p); q['s']=p['s']*ds_; q['rot']=p['rot']+dr; q['asp']=p['asp']*da
        mv,_,_=place(A,q,4,tp)
        if mv>best[0]: best=(mv,q)
    q=best[1]; t2=templ(2)[i]; mv2,P,_=place(A,q,2,t2)
    return key,i,q,dict(ncc_q4=best[0],ncc_q2=mv2,**final_scores(P,t2))
if __name__=='__main__':
    keys=[]
    for c in CLIPS: keys+= [(c,f) for f in clip_frames(c, 1 if c in ('SHOCKWV','DEPTHSHO') else (2 if c=='BLUESHOC' else 6))]
    keys+= [('SYNTH','SYN%d'%k) for k in range(25)]
    lab={f:c for c,f in keys}
    t0=time.time()
    ck=f'{ROOT}/data/drone_coarse.jsonl'; co={}
    if os.path.exists(ck):
        for l in open(ck): k,b=json.loads(l); co[k]=[tuple(x) for x in b]
    todo=[f for _,f in keys if f not in co]; print('todo',len(todo),'of',len(keys),flush=True)
    with Pool(7) as pool, open(ck,'a') as fh:
        for j,(k,b) in enumerate(pool.imap_unordered(coarse,todo)):
            co[k]=b; fh.write(json.dumps([k,b])+'\n'); fh.flush()
            if j%10==0: print(j,time.time()-t0,flush=True)
    print('coarse done',time.time()-t0,flush=True)
    jobs=[]
    for i in range(3):
        for c in list(CLIPS)+['SYNTH']:
            fr=[f for cc,f in keys if cc==c and co[f][i][1] is not None]
            fr.sort(key=lambda f:-co[f][i][0])
            jobs+=[(f,i,co[f][i][1]) for f in fr[:6]]
    with Pool(7) as pool: rf=pool.map(refine,jobs,chunksize=1)
    out=[dict(clip=lab[k],frame=os.path.basename(k) if not k.startswith('SYN') else k,drone=DRONE_FLASH[i],coarse=co[k][i][0],params=q,**sc) for k,i,q,sc in rf]
    json.dump(dict(coarse={k:[b[0] for b in v] for k,v in co.items()},refined=out),open(f'{ROOT}/data/drone_match.json','w'),indent=1,default=float)
    print('done',time.time()-t0)
