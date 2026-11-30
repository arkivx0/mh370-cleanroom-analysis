# Visual check: average frames in a frame co-moving with the wake velocity v* so the wake (if present) becomes a static curve.
# Original blue channel vs enhanced (registered), hot objects masked; orb's laid-down track overlaid as the predicted curve.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
src=open('code/wake_scan2.py').read().split('\nout={}\n')[0]; exec(src)
vx,vy=1000,-200; T0,T1=20.7,21.6; tref=T1
FO,FE=frames(T0,T1)
def stack(F,ch):
    S=np.zeros((716,2300),np.float32); N=np.zeros_like(S)
    for t,I in F:
        dx,dy=vx*(tref-t),vy*(tref-t); M=np.float32([[1,0,dx],[0,1,dy]])
        m=I['M'].astype(np.float32); ox,oy=W.orb(t); cv2.circle(m,(int(ox),int(oy)),40,0,-1)
        S+=cv2.warpAffine(I[ch]*m,M,(2300,716)); N+=cv2.warpAffine(m,M,(2300,716))
    A=S/np.maximum(N,1); A[N<3]=np.nan; return A,N
EO,_=stack(FE,'E'); OB,N=stack(FO,'B')
taus=np.arange(20.3,T1,1/48); px,py=W.orb(taus); cx=px+vx*(tref-taus); cy=py+vy*(tref-taus)
np.savez('data/comoving.npz',enh=EO,orig=OB,N=N,cx=cx,cy=cy,taus=taus)
# quantitative: mean along predicted curve vs same curve shifted +-25/40 px vertically
def along(A,dy=0):
    xi=np.round(cx).astype(int); yi=np.round(cy+dy).astype(int); ok=(xi>0)&(xi<2300)&(yi>0)&(yi<716); v=A[yi[ok],xi[ok]]; return float(np.nanmean(v))
for nm,A in [('enh',EO),('orig_B',OB)]:
    As=cv2.GaussianBlur(np.nan_to_num(A),(0,0),2)
    print(nm,'curve',round(along(As),2),'shifted',[round(along(As,d),2) for d in (-40,-25,25,40)])
