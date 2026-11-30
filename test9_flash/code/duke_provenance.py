"""Independent dating: are SHOCKWV frames present in Duke Nukem 3D shareware v1.3D (1996; GRP CRC32 0x983AD923,
size 11035779, listed in JFDuke3D src/grpscan.c since commit 9ac9dc9, 2006-07-07)? Compare each ART tile to every frame of SHOCKWV and of controls."""
import numpy as np,cv2,glob,json,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
z=np.load(f'{ROOT}/data/duke_tiles/tiles.npz'); pal=z['pal']
def norm(g,s=64):
    ys,xs=np.where(g>max(20,g.max()*0.15))
    if len(ys)<20: return None
    c=g[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)
    c=cv2.resize(c,(s,s),interpolation=cv2.INTER_AREA); c-=c.mean(); n=np.linalg.norm(c)
    return c/n if n>0 else None
def tile_gray(t):
    rgb=pal[t].copy(); rgb[t==255]=0; return cv2.cvtColor(rgb.astype(np.uint8),cv2.COLOR_RGB2GRAY), rgb
clips=['SHOCKWV','BLUESHOC','DEPTHSHO','SMALLX','BIGX','ZG01','FLAK1','FLAK2','BILLOWY','AERIALEX','SPARKS']
ref={c:[(i+1,norm(asset_lum(f))) for i,f in enumerate(clip_frames(c))] for c in clips}
ref={c:[(i,v) for i,v in L if v is not None] for c,L in ref.items()}
def best(v,L):
    out=(-1,0)
    for i,s in L:
        for k in range(4):
            for m in (0,1):
                ss=np.rot90(s,k); ss=ss[:,::-1] if m else ss
                out=max(out,(float((v*ss).sum()),i))
    return out
# scan ALL tiles for SHOCKWV hits, then tabulate controls for the hits
allbest=[]
for k in z.files:
    if k=='pal': continue
    t=z[k]
    if min(t.shape)<16: continue
    g,_=tile_gray(t); v=norm(g)
    if v is None: continue
    allbest.append((best(v,ref['SHOCKWV']),int(k)))
allbest.sort(reverse=True)
res={}
for (sc,fr),t in allbest[:20]:
    g,_=tile_gray(z[str(t)]); v=norm(g)
    res[t]={c:best(v,ref[c]) for c in clips}
    print(t,z[str(t)].shape,{c:(round(a,3),b) for c,(a,b) in res[t].items()})
json.dump(dict(n_tiles_scanned=len(allbest),top20={str(k):v for k,v in res.items()}),open(f'{ROOT}/data/duke_provenance.json','w'),indent=1)
rows=[]
for t,r in sorted(res.items()):
    if r['SHOCKWV'][0]<0.9 or not (1360<=t<=1374): continue
    _,rgb=tile_gray(z[str(t)]); a=cv2.resize(rgb[...,::-1].astype(np.uint8),(160,160),interpolation=cv2.INTER_NEAREST)
    f=cv2.imread(clip_frames('SHOCKWV')[r['SHOCKWV'][1]-1]); f=cv2.resize(f,(640,480)); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    ys,xs=np.where(g>max(20,g.max()*0.15)); b=cv2.resize(f[ys.min():ys.max()+1,xs.min():xs.max()+1],(160,160))
    for im,txt in ((a,f'Duke3D 1996 tile {t}'),(b,f"SHOCKWV f{r['SHOCKWV'][1]} r={r['SHOCKWV'][0]:.3f}")):
        cv2.putText(im,txt,(3,152),0,0.4,(0,255,255),1)
    rows.append(np.hstack([a,b,np.zeros((160,8,3),np.uint8)]))
grid=[np.hstack(rows[k:k+4]+[np.zeros_like(rows[0])]*(4-len(rows[k:k+4]))) for k in range(0,len(rows),4)]
cv2.imwrite(f'{ROOT}/plots/duke3d_1996_vs_shockwv.png',np.vstack(grid))
