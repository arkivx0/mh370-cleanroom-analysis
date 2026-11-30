# trace the dark path in each enhanced frame with a dynamic-programming minimum-cost path starting at the orb and running right
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
en={d['i']:d for d in json.load(open('data/enh_track.json'))}
def dp_path(c,x0,y0,x1,step=2):
    # c: cost image (lower = darker). path y(x) for x in [x0,x1], |dy|<=step per column, starting near y0
    H=c.shape[0]; xs=np.arange(x0,x1); ys=np.arange(max(0,y0-40),min(H,y0+140))
    C=np.full((len(xs),len(ys)),np.inf); B=np.zeros((len(xs),len(ys)),int)
    C[0]=c[ys,xs[0]]+np.where(np.abs(ys-y0)<=6,0,np.inf)
    for k in range(1,len(xs)):
        prev=np.stack([np.roll(C[k-1],s) if s>=0 else np.roll(C[k-1],s) for s in range(-step,step+1)]); 
        for a,s in enumerate(range(-step,step+1)):
            if s>0: prev[a,:s]=np.inf
            if s<0: prev[a,s:]=np.inf
        a=np.argmin(prev,0); C[k]=prev[a,np.arange(len(ys))]+c[ys,xs[k]]; B[k]=np.arange(len(ys))-np.array(range(-step,step+1))[a]
    y=np.zeros(len(xs),int); y[-1]=np.argmin(C[-1])
    for k in range(len(xs)-1,0,-1): y[k-1]=B[k,y[k]]
    return xs,ys[y]
def contrast(hp,xs,ys,off=12):
    v=hp[ys,xs]; f1=hp[np.clip(ys-off,0,hp.shape[0]-1),xs]; f2=hp[np.clip(ys+off,0,hp.shape[0]-1),xs]
    return float(np.mean(v-(f1+f2)/2))
ce=cv2.VideoCapture(ENH); out=[]
for i in range(636,690):
    ce.set(1,i); ok,e=ce.read(); g=e[...,1].astype(np.float32); hp=cv2.GaussianBlur(g,(0,0),2)-cv2.GaussianBlur(g,(0,0),20)
    d=en[i]
    if not d['orbs']: continue
    ox,oy=int(d['orbs'][0]['x']),int(d['orbs'][0]['y'])
    xs,ys=dp_path(hp,ox+22,oy,940)
    A,_=A_enh2orig(i); P=apply(A,np.c_[xs,ys].astype(float))
    out.append(dict(i=i,t=i/30,orb=(ox,oy),xs=xs.tolist(),ys=ys.tolist(),orig=P.round(1).tolist(),contrast=contrast(hp,xs,ys)))
    print(i,round(i/30,2),(ox,oy),'contrast',round(out[-1]['contrast'],2),'y at x+50/+150/+300:',[int(ys[min(k,len(ys)-1)]) for k in (50,150,300)])
json.dump(out,open('data/path_dp.json','w'))
