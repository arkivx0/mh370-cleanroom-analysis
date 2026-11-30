# Robustness: same test but sampling the locus densely (1-px steps along the polyline between lag points, 3-px band average)
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
src=open('code/wake_scan2.py').read().split('\nout={}\n')[0]; exec(src)
rng=np.random.default_rng(31)
def dense(x,y):
    if len(x)<2: return x,y
    seg=np.hypot(np.diff(x),np.diff(y)); s=np.r_[0,np.cumsum(seg)]; u=np.arange(0,s[-1],1.0); return np.interp(u,s,x),np.interp(u,s,y)
def dscore(F,ch,vx,vy,tf=None):
    vals=[]
    for t,I in F:
        x,y,ks=locus(t,vx,vy); ox,oy=W.orb(t)
        if tf is not None: dx,dy=tf(x-ox,y-oy); x,y=dx+ox,dy+oy
        x,y=dense(x,y); img=cv2.blur(I[ch],(3,3))
        ok=(np.hypot(x-ox,y-oy)>=40)&(x>20)&(x<938)&(y>20)&(y<696)
        xi=np.round(x).astype(int).clip(0,957); yi=np.round(y).astype(int).clip(0,715); ok&=I['M'][yi,xi]
        vals.append(img[yi[ok],xi[ok]])
    v=np.concatenate(vals); return float(v.mean()),len(v)
out={}
for wname,(T0,T1),v in [('approach',(20.7,21.6),(1000,-200)),('all',(20.7,22.5),(700,-100))]:
    FO,FE=frames(T0,T1); out[wname]={}
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B')]:
        c,n=dscore(F,ch,*v); ctrl=np.array([dscore(F,ch,*v,W.rot(a))[0] for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,300)])
        out[wname][name]=dict(claim=c,n=n,ctrl_mean=float(ctrl.mean()),ctrl_sd=float(ctrl.std()),z=float((c-ctrl.mean())/ctrl.std()),rank=int((ctrl<=c).sum()))
        print(wname,name,f'path {c:.2f} (n={n} px) ctrl {ctrl.mean():.2f}+-{ctrl.std():.2f} z={out[wname][name]["z"]:.1f} rank {(ctrl<=c).sum()}/300')
json.dump(out,open('data/dense_check.json','w'))
