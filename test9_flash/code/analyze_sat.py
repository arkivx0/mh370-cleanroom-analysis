import json,os,sys,numpy as np,cv2
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
import match_sat_fast as ms
R=[json.loads(l) for l in open(f'{ROOT}/data/sat_match.jsonl')]
clips=list(CLIPS)+['SYNTH']; per={}
for c in clips:
    L=sorted([r for r in R if r['clip']==c],key=lambda r:-r['score'])
    if L: per[c]=dict(best=round(L[0]['score'],4),frame=L[0]['frame'],n=len(L),params=L[0]['params'])
ctrl={c:v['best'] for c,v in per.items() if c not in('SHOCKWV','DEPTHSHO')}
bc=max(ctrl,key=ctrl.get)
sw=sorted([r for r in R if r['clip']=='SHOCKWV'],key=lambda r:r['frame'])
out=dict(per_clip=per,shockwv=per['SHOCKWV']['best'],best_control=ctrl[bc],best_control_clip=bc,
         margin=round(per['SHOCKWV']['best']-ctrl[bc],4),shockwv_curve=[round(r['score'],4) for r in sw],
         control_scores_all=sorted([round(r['score'],4) for r in R if r['clip'] not in('SHOCKWV','DEPTHSHO')],reverse=True))
json.dump(out,open(f'{ROOT}/data/sat_match_summary.json','w'),indent=1)
for c,v in per.items(): print(c,v['best'],v['frame'],v['n'])
print('margin',out['margin'],'best ctrl',bc)
# overlay plot of best SHOCKWV vs template and best control
def placed(key,p):
    A0=ms.load(key); A0=cv2.resize(A0,(320,240),interpolation=cv2.INTER_AREA); A=np.clip(A0*p['g'],0,255)
    C,M=warp_to_canvas(A,p['s'],p['rot'],p['asp'],p['mir'],*ms.TPL.shape); Rm=mt(C,ms.TPL,minsd=2.0)
    _,mv,_,(x,y)=cv2.minMaxLoc(Rm); return C[y:y+ms.TPL.shape[0],x:x+ms.TPL.shape[1]],mv
bs=max([r for r in R if r['clip']=='SHOCKWV'],key=lambda r:r['score']); bcr=max([r for r in R if r['clip']==bc],key=lambda r:r['score'])
P1,_=placed(bs['key'],bs['params']); P2,_=placed(bcr['key'],bcr['params'])
f,ax=plt.subplots(1,4,figsize=(16,4.5))
ax[0].imshow(ms.TPL,cmap='gray'); ax[0].set_title('sat flash: added light (1312-1308), L eye')
ax[1].imshow(P1,cmap='gray'); ax[1].set_title(f"SHOCKWV {bs['frame']} NCC {bs['score']:.3f}")
ax[2].imshow(P2,cmap='gray'); ax[2].set_title(f"best control {bc} {bcr['frame']} NCC {bcr['score']:.3f}")
cs=list(per); ax[3].barh(cs,[per[c]['best'] for c in cs],color=['r' if c=='SHOCKWV' else ('orange' if c=='DEPTHSHO' else 'gray') for c in cs]); ax[3].set_xlim(0,1); ax[3].set_title('best NCC per source (sat)')
for a in ax[:3]: a.axis('off')
plt.tight_layout(); plt.savefig(f'{ROOT}/plots/sat_flash_match.png',dpi=80)
