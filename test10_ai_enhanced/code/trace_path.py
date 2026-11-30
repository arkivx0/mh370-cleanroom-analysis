# map the 'curved dark path' in the enhanced frames: dark-ridge (Hessian) detector, plane/orb/contrail excluded, mapped into original coords (O958)
import cv2,numpy as np,sys,json
from scipy import ndimage
sys.path.insert(0,'code'); from load import *; from reg import *
en={d['i']:d for d in json.load(open('data/enh_track.json'))}
def ridge_dark(g,s=3):
    g=cv2.GaussianBlur(g,(0,0),s); gxx=cv2.Sobel(g,cv2.CV_32F,2,0,ksize=5); gyy=cv2.Sobel(g,cv2.CV_32F,0,2,ksize=5); gxy=cv2.Sobel(g,cv2.CV_32F,1,1,ksize=5)
    tmp=np.sqrt((gxx-gyy)**2+4*gxy**2); l1=0.5*(gxx+gyy+tmp)   # largest eigenvalue: >0 for dark line
    return l1
ce=cv2.VideoCapture(ENH); I0,I1=618,700; ce.set(1,I0)
occ=np.zeros((716,958),np.float32); cnt=np.zeros_like(occ); per=[]
for i in range(I0,I1):
    ok,e=ce.read(); g=e[...,1].astype(np.float32); hp=g-cv2.GaussianBlur(g,(0,0),20)
    l1=ridge_dark(g); m=np.ones_like(g,np.uint8)
    dk=(hp<-25).astype(np.uint8); lab,n=ndimage.label(dk)
    for k in range(1,n+1):
        if (lab==k).sum()>120: m[cv2.dilate((lab==k).astype(np.uint8),np.ones((61,61)))>0]=0   # plane (dark) + halo
    d=en.get(i)
    if d:
        for b in d['orbs']: cv2.circle(m,(int(b['x']),int(b['y'])),26,0,-1)
    m[:30]=0;m[-30:]=0;m[:,:30]=0;m[:,-30:]=0
    sd=np.median(np.abs(l1[m>0]))*1.4826
    det=((l1>5*sd)&(hp<-2)&(m>0)).astype(np.uint8)
    lab,n=ndimage.label(det); keep=np.zeros_like(det)
    for k in range(1,n+1):
        yy,xx=np.where(lab==k)
        if len(yy)>=60 and max(np.ptp(xx),np.ptp(yy))>=50: keep[lab==k]=1
    A,_=A_enh2orig(i)
    occ+=cv2.warpAffine(keep.astype(np.float32),A,(958,716)); cnt+=cv2.warpAffine(m.astype(np.float32),A,(958,716))
    yy,xx=np.where(keep>0); per.append(dict(i=i,t=i/30,n=int(len(xx)),pts=apply(A,np.c_[xx,yy])[::5].round(1).tolist() if len(xx) else []))
frac=occ/np.maximum(cnt,1)
np.save('data/path_occ.npy',frac); json.dump(per,open('data/path_pts.json','w'))
print([ (p['i'],p['n']) for p in per])
v=np.clip(frac*255*2,0,255).astype(np.uint8); cv2.imwrite('frames/path_occ.png',v)
