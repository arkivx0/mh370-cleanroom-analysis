# Robustness version of wake_scan: mask = any green (hot) object in the ORIGINAL frame dilated 30 px (plane, orbs), points >=40 px from current orb,
# two time windows (approach: 20.7-21.6 s; after: 21.6-22.5 s), 2-D velocity scan, lag (age) profile at best velocity, random-rotation controls.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
rng=np.random.default_rng(11)
def gmask(o):
    g=(o[...,1]>12).astype(np.uint8); return cv2.dilate(g,np.ones((61,61),np.uint8))==0
def frames(T0,T1):
    co=cv2.VideoCapture(ORIG); ce=cv2.VideoCapture(ENH); FO=[];FE=[]
    for j in range(int(T0*24),int(T1*24)+1):
        co.set(1,j); ok,o=co.read(); o=cv2.resize(o[:,CX0:CX1],(958,716)); m=gmask(o); t=j/24
        i=int(round((t+0.05)*30)); ce.set(1,i); ok,e=ce.read(); A,_=A_enh2orig(i)
        g=cv2.warpAffine(e[...,1].astype(np.float32),A,(958,716),borderValue=np.nan); g=np.nan_to_num(g,nan=float(np.nanmedian(g)))
        FO.append((t,dict(B=W.hp(o[...,0]),G=W.hp(o[...,1]),R=W.hp(o[...,2]),M=m)))
        FE.append((t,dict(E=W.hp(g),M=m)))
    return FO,FE
def locus(t,vx,vy,K=24):
    ks=np.arange(1,K+1); tt=t-ks/24; ok=tt>=20.25; x,y=W.orb(tt[ok]); return x+vx*ks[ok]/24, y+vy*ks[ok]/24, ks[ok]
def score(F,ch,vx,vy,tf=None,kmin=1,per_k=False):
    vals=[];kk=[]
    for t,I in F:
        x,y,ks=locus(t,vx,vy); ox,oy=W.orb(t)
        if tf is not None: dx,dy=tf(x-ox,y-oy); x,y=dx+ox,dy+oy
        ok=(np.hypot(x-ox,y-oy)>=40)&(x>20)&(x<938)&(y>20)&(y<696)&(ks>=kmin)
        xi=np.round(x).astype(int).clip(0,957); yi=np.round(y).astype(int).clip(0,715); ok&=I['M'][yi,xi]
        vals.append(I[ch][yi[ok],xi[ok]]); kk.append(ks[ok])
    v=np.concatenate(vals); k=np.concatenate(kk)
    if per_k: return {int(a):(float(v[k==a].mean()),int((k==a).sum())) for a in np.unique(k)}
    return float(v.mean()) if len(v)>20 else np.nan, len(v)
out={}
for wname,(T0,T1) in dict(approach=(20.7,21.6),after=(21.6,22.5),all=(20.7,22.5)).items():
    FO,FE=frames(T0,T1); R={}
    vxs=np.arange(-1000,1001,100); vys=np.arange(-400,401,100)
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B'),('orig_R',FO,'R'),('orig_G',FO,'G')]:
        S=np.array([[score(F,ch,vx,vy)[0] for vx in vxs] for vy in vys])
        R[name]=dict(grid=S.tolist())
    # best velocity chosen on the ENHANCED only, then applied unchanged to the original
    S=np.array(R['enh']['grid']); a=np.unravel_index(np.nanargmin(S),S.shape); vy,vx=int(vys[a[0]]),int(vxs[a[1]])
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B'),('orig_R',FO,'R'),('orig_G',FO,'G')]:
        c,n=score(F,ch,vx,vy)
        ctrl=[score(F,ch,vx,vy,W.rot(ang))[0] for ang in rng.uniform(np.pi/6,2*np.pi-np.pi/6,300)]
        ctrl+= [score(F,ch,vx,vy,lambda dx,dy:(dx,-dy))[0], score(F,ch,vx,vy,lambda dx,dy:(-dx,dy))[0]]
        ctrl+= [score(F,ch,vx,vy,lambda dx,dy,s=s:(dx,dy+s))[0] for s in (-40,-25,25,40)]
        ctrl=np.array(ctrl); ctrl=ctrl[np.isfinite(ctrl)]
        z=(c-ctrl.mean())/ctrl.std(); p=(np.sum(ctrl<=c)+1)/(len(ctrl)+1)
        Sg=np.array(R[name]['grid']); b=np.unravel_index(np.nanargmin(Sg),Sg.shape)
        R[name].update(claim=c,n_pts=n,ctrl_mean=float(ctrl.mean()),ctrl_sd=float(ctrl.std()),n_ctrl=int(len(ctrl)),z=float(z),p=float(p),own_best_v=(int(vxs[b[1]]),int(vys[b[0]])),
                       lag=score(F,ch,vx,vy,per_k=True))
        print(f'[{wname}] {name}: v*=({vx},{vy}) path {c:.2f} (n={n}) ctrl {ctrl.mean():.2f}+-{ctrl.std():.2f} z={z:.1f} p={p:.4f}; own best v={R[name]["own_best_v"]}')
    R['vstar']=(vx,vy); R['vxs']=vxs.tolist(); R['vys']=vys.tolist(); out[wname]=R
json.dump(out,open('data/wake_scan2.json','w'))
