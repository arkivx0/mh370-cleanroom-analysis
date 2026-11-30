# Matched-filter test of the 'dark path' as an advected wake of the first orb.
# Locus at time t for advection velocity v (px/s, along x): q_k = p_orb(t-k*dt) + (v*k*dt, 0), k=2..K.
# Signal = mean high-pass value along the locus (negative = darker), frames 21.2-22.2 s.
# Run on (a) the enhanced video mapped into original coords (reticle registration), (b) the original's B,G,R channels.
# Controls: same locus rotated about the orb by random angles, mirrored (y -> -y about orb), shifted +-20/40 px perpendicular.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
rng=np.random.default_rng(10)
tr=json.load(open('data/orb_track.json'))
OT=np.array([d['t'] for d in tr if len(d['orbs'])>=1]); OX=np.array([d['orbs'][0]['x'] for d in tr if d['orbs']])*958/960; OY=np.array([d['orbs'][0]['y'] for d in tr if d['orbs']])*716/720
ok=(OT>=20.2)&(OT<=22.85); OT,OX,OY=OT[ok],OX[ok],OY[ok]
PL={d['t']:[(b['x']*958/960,b['y']*716/720) for b in d['plane']] for d in tr}
def orb(t): return np.interp(t,OT,OX),np.interp(t,OT,OY)
def hp(x): x=x.astype(np.float32); return cv2.GaussianBlur(x,(0,0),2)-cv2.GaussianBlur(x,(0,0),20)
T0,T1,DT,K=21.2,22.2,1/24,24
def frames_orig():
    co=cv2.VideoCapture(ORIG); out=[]
    for j in range(int(T0*24),int(T1*24)+1):
        co.set(1,j); ok,o=co.read(); o=cv2.resize(o[:,CX0:CX1],(958,716))
        out.append((j/24,{c:hp(o[...,k]) for k,c in enumerate('BGR')}))
    return out
def frames_enh():
    ce=cv2.VideoCapture(ENH); out=[]
    for i in range(int((T0+0.05)*30),int((T1+0.05)*30)+1):
        ce.set(1,i); ok,e=ce.read(); A,_=A_enh2orig(i)
        g=cv2.warpAffine(e[...,1].astype(np.float32),A,(958,716),borderValue=np.nan)
        g=np.nan_to_num(g,nan=float(np.nanmedian(g)))
        out.append((i/30-0.05,{'E':hp(g)}))
    return out
def mask_ok(t,x,y):
    ox,oy=orb(t); ok=(np.hypot(x-ox,y-oy)>24)&(x>20)&(x<938)&(y>20)&(y<696)
    pl=PL.get(min(PL,key=lambda s:abs(s-t)),[])
    for (px,py) in pl: ok&=np.hypot(x-px,y-py)>110
    return ok
def locus(t,v):
    ks=np.arange(2,K+1); tt=t-ks*DT; ok=tt>=20.25
    x,y=orb(tt[ok]); return x+v*ks[ok]*DT, y
def sample(img,x,y):
    xi=np.round(x).astype(int); yi=np.round(y).astype(int); return img[yi,xi]
def score(frames,ch,v,transform=None):
    vals=[]
    for t,imgs in frames:
        x,y=locus(t,v); ox,oy=orb(t)
        if transform is not None: x,y=transform(x-ox,y-oy); x=x+ox; y=y+oy
        m=mask_ok(t,x,y)
        if m.sum()<3: continue
        vals.append(sample(imgs[ch],x[m],y[m]))
    return float(np.mean(np.concatenate(vals))) if vals else np.nan
def rot(a): return lambda dx,dy:(dx*np.cos(a)-dy*np.sin(a),dx*np.sin(a)+dy*np.cos(a))
def run(frames,ch,vs):
    claim=[score(frames,ch,v) for v in vs]
    return claim
if __name__=='__main__':
    FO=frames_orig(); FE=frames_enh()
    vs=np.arange(-1200,1201,100)
    res={}
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B'),('orig_G',FO,'G'),('orig_R',FO,'R')]:
        prof=run(F,ch,vs); vbest=vs[int(np.argmin(prof))]
        # controls at the enhanced best-fit velocity (fixed a priori from the enhanced: see below) 
        res[name]=dict(v=vs.tolist(),profile=prof)
        print(name,'profile',np.round(prof,2).tolist())
    vstar=int(vs[int(np.argmin(res['enh']['profile']))]); print('enhanced best v',vstar)
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B'),('orig_G',FO,'G'),('orig_R',FO,'R')]:
        c=score(F,ch,vstar)
        ctr_rot=[score(F,ch,vstar,rot(a)) for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,200)]
        ctr_mir=score(F,ch,vstar,lambda dx,dy:(dx,-dy))
        ctr_sh=[score(F,ch,vstar,lambda dx,dy,s=s:(dx,dy+s)) for s in (-40,-20,20,40)]
        ctrl=np.array(ctr_rot+[ctr_mir]+ctr_sh); ctrl=ctrl[np.isfinite(ctrl)]
        z=(c-ctrl.mean())/ctrl.std(); p=(np.sum(ctrl<=c)+1)/(len(ctrl)+1)
        res[name].update(claim=c,ctrl_mean=float(ctrl.mean()),ctrl_sd=float(ctrl.std()),z=float(z),p_one_sided=float(p),mirror=ctr_mir,shifts=ctr_sh,n_ctrl=int(len(ctrl)))
        print(f'{name}: claimed-path mean hp {c:.2f}, controls {ctrl.mean():.2f}+-{ctrl.std():.2f} (n={len(ctrl)}), z={z:.2f}, p={p:.3f}, mirror {ctr_mir:.2f}, shifts {np.round(ctr_sh,2).tolist()}')
    # noise scale: per-pixel sd of hp in empty sky for reference
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B')]:
        res[name]['pix_sd']=float(np.median([np.std(im[ch][50:250,50:900]) for _,im in F])); print(name,'pixel sd',res[name]['pix_sd'])
    res['vstar']=vstar
    json.dump(res,open('data/wake_scan.json','w'),indent=1)
