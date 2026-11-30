# temporal stacks: enhanced (each frame aligned to a reference frame by translation on the static contrails/sky) and original (static camera)
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
en={d['i']:d for d in json.load(open('data/enh_track.json'))}; tr={d['j']:d for d in json.load(open('data/orb_track.json'))}
T0,T1=float(sys.argv[1]),float(sys.argv[2]); tag=sys.argv[3]
def hp(x,s=20): x=x.astype(np.float32); return x-cv2.GaussianBlur(x,(0,0),s)
def emask(i,shape):
    m=np.ones(shape,np.float32); d=en.get(i)
    if d:
        for b in d['plane']: cv2.circle(m,(int(b['x']),int(b['y'])),110,0,-1)
        for b in d['orbs']: cv2.circle(m,(int(b['x']),int(b['y'])),24,0,-1)
    return m
def omask(j,shape):
    m=np.ones(shape,np.float32); d=tr.get(j)
    if d:
        for b in d['plane']: cv2.circle(m,(int(b['x']),int(b['y'])),110,0,-1)
        for b in d['orbs']: cv2.circle(m,(int(b['x']),int(b['y'])),24,0,-1)
    return m
ce=cv2.VideoCapture(ENH); i0=int(round(T0*30)); ce.set(cv2.CAP_PROP_POS_FRAMES,i0)
ref=None; S=np.zeros((716,958),np.float32); W=np.zeros_like(S); shifts=[]
for i in range(i0,int(round(T1*30))):
    ok,e=ce.read(); g=hp(e[...,1]); m=emask(i,g.shape)
    if ref is None: ref=g*m; refm=m
    (dx,dy),r=cv2.phaseCorrelate(ref,g*m) if i>i0 else ((0,0),1)
    if abs(dx)>40 or abs(dy)>40: dx=dy=0
    M=np.float32([[1,0,-dx],[0,1,-dy]]); shifts.append((i,dx,dy,r))
    S+=cv2.warpAffine(g*m,M,(958,716)); W+=cv2.warpAffine(m,M,(958,716))
Emean=S/np.maximum(W,1e-3); Emean[W<3]=0
co=cv2.VideoCapture(ORIG); j0=int(round(T0*24)); co.set(cv2.CAP_PROP_POS_FRAMES,j0)
S=np.zeros((720,960),np.float32); W=np.zeros_like(S); n=0
for j in range(j0,int(round(T1*24))):
    ok,o=co.read(); b=hp(o[:,CX0:CX1,0]); m=omask(j,b.shape); S+=b*m; W+=m; n+=1
Omean=S/np.maximum(W,1e-3); Omean[W<3]=0
np.save(f'data/Emean_{tag}.npy',Emean); np.save(f'data/Omean_{tag}.npy',Omean)
print('enh shifts',np.round(np.array(shifts)[:,1:],1).tolist()[:10],'... n orig',n)
def vis(x,k): return np.clip(128+x*k,0,255).astype(np.uint8)
Om=cv2.resize(Omean,(958,716))
cv2.imwrite(f'frames/stack_{tag}.png',np.hstack([vis(Emean,6),vis(Om,6)]))
