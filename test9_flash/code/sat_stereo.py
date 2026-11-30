"""Satellite side-by-side stereo: does the flash have its own depth? Measure horizontal disparity (R-L) of
flash, plane and background clouds, and how identical the flash is between the two eyes."""
import cv2,numpy as np,json,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
def eyes(n):
    g=cv2.cvtColor(cv2.imread(f'{ROOT}/frames/sat_{n}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g
pre,fl,post=eyes(SAT_PRE),eyes(SAT_FLASH),eyes(SAT_POST)
col=pre.max(0); nz=np.where(col>15)[0]; br=np.where(np.diff(nz)>1)[0]
Lx=(nz[0],nz[br[0]]); Rx=(nz[br[0]+1],nz[-1]); rows=np.where(pre.max(1)>15)[0]; Y=(rows[0],rows[-1])
print('left eye x',Lx,'right eye x',Rx,'rows',Y)
W=min(Lx[1]-Lx[0],Rx[1]-Rx[0])+1
def split(g): return g[Y[0]:Y[1]+1,Lx[0]:Lx[0]+W], g[Y[0]:Y[1]+1,Rx[0]:Rx[0]+W]
(pL,pR),(fL,fR),(qL,qR)=split(pre),split(fl),split(post)
def disp(L,R,y,x,h=48,w=48,rng=60):
    """horizontal shift d so that R[y,x+d] ~ L[y,x]; NCC peak, sub-pixel by parabola. vertical +-2 allowed."""
    t=L[y:y+h,x:x+w]
    if t.std()<3: return None,None
    x0=max(0,x-rng); x1=min(R.shape[1],x+w+rng); y0=max(0,y-2); y1=min(R.shape[0],y+h+2)
    S=R[y0:y1,x0:x1]; Rm=cv2.matchTemplate(S,t,cv2.TM_CCOEFF_NORMED)
    yy,xx=np.unravel_index(np.argmax(Rm),Rm.shape); v=Rm[yy,xx]
    sub=0
    if 0<xx<Rm.shape[1]-1:
        a,b,c=Rm[yy,xx-1],Rm[yy,xx],Rm[yy,xx+1]; den=a-2*b+c; sub=0.5*(a-c)/den if den!=0 else 0
    return x0+xx+sub-x, float(v)
# background disparity grid on pre-flash frame
grid=[]
for y in range(20,pL.shape[0]-70,40):
    for x in range(70,pL.shape[1]-120,40):
        d,v=disp(pL,pR,y,x)
        if d is not None and v>0.8: grid.append((y,x,d,v))
grid=np.array(grid); print('background disparity: n=%d median %.2f  IQR %.2f..%.2f  range %.2f..%.2f'%(len(grid),np.median(grid[:,2]),*np.percentile(grid[:,2],[25,75]),grid[:,2].min(),grid[:,2].max()))
# flash mask = newly saturated pixels
def fmask(f,p):
    m=((f>=240)&(p<240)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); return (lab==k),st[k],cen[k]
mL,stL,cL=fmask(fL,pL); mR,stR,cR=fmask(fR,pR)
print('flash L bbox',stL,'centroid',cL,' R bbox',stR,'centroid',cR)
# shape-based disparity: shift R mask horizontally to maximise IoU with L mask
best=(0,0)
for d in np.arange(-40,40.25,0.25):
    M=np.float32([[1,0,-d],[0,1,0]]); s=cv2.warpAffine(mR.astype(np.float32),M,mR.shape[::-1])>0.5
    iou=(s&mL).sum()/max(1,(s|mL).sum()); best=max(best,(iou,d))
print('flash mask disparity (IoU max) d=%.2f IoU=%.3f, centroid disparity %.2f'%(best[1],best[0],cR[0]-cL[0]))
# per-segment disparity along flash outline: patches straddling the boundary (rim texture vs sky)
cnt,_=cv2.findContours(mL.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cnt=max(cnt,key=len)[:,0]
rim=[]
for k in range(0,len(cnt),max(1,len(cnt)//24)):
    x,y=cnt[k]; d,v=disp(fL,fR,int(y)-16,int(x)-16,32,32,40)
    if d is not None and v>0.7: rim.append((int(x),int(y),d,v))
rim=np.array(rim); print('flash outline patches: n=%d median %.2f IQR %.2f..%.2f'%(len(rim),np.median(rim[:,2]),*np.percentile(rim[:,2],[25,75])))
# background patches near the flash (pre-flash frame, same place)
cx,cy=int(cL[0]),int(cL[1]); near=grid[(np.abs(grid[:,0]-cy)<200)&(np.abs(grid[:,1]-cx)<200)]
print('background near flash: n=%d median %.2f'%(len(near),np.median(near[:,2])))
# plane in pre-flash frame: brightest compact blob near flash centre that is gone after
pm=((pL>200)&(qL<180)).astype(np.uint8); n,lab,st,cen=cv2.connectedComponentsWithStats(pm)
k=1+np.argmin([np.hypot(*(cen[i]-[cx,cy])) if st[i,4]>30 else 1e9 for i in range(1,n)])
px,py,pw,ph=st[k,:4]; dP,vP=disp(pL,pR,max(0,py-6),max(0,px-6),ph+12,pw+12,40)
print('plane (pre-flash) bbox',st[k],'disparity %.2f NCC %.3f'%(dP,vP))
# identity of the flash in the two eyes after removing disparity: NCC of interior/edge
d=best[1]; M=np.float32([[1,0,-d],[0,1,0]]); fRs=cv2.warpAffine(fR,M,fR.shape[::-1])
x0,y0,w0,h0=stL[:4]; pad=30; sl=np.s_[max(0,y0-pad):y0+h0+pad,max(0,x0-pad):x0+w0+pad]
diffimg=np.abs(fL[sl]-fRs[sl]); 
same=dict(mask_iou=best[0],ncc_region=ncc(fL[sl],fRs[sl]),ncc_edges=ncc(edge(fL[sl]),edge(fRs[sl])),mean_abs_diff=float(diffimg.mean()))
# same metric for a background region of identical size elsewhere (pre frame) as a control for how identical the eyes are generally
ctl=[]
for (yy,xx) in [(60,60),(60,300),(400,60),(400,300),(250,180)]:
    s2=np.s_[yy:yy+(sl[0].stop-sl[0].start),xx:xx+(sl[1].stop-sl[1].start)]
    a=pL[s2]; dd=np.median(grid[:,2]); b=cv2.warpAffine(pR,np.float32([[1,0,-dd],[0,1,0]]),pR.shape[::-1])[s2]
    if a.shape==b.shape and a.size>0 and a.std()>2: ctl.append(ncc(edge(a),edge(b)))
print('flash L/R identity',same,' background L/R edge-NCC (control)',np.round(ctl,3))
json.dump(dict(eyes=dict(L=[int(v) for v in Lx],R=[int(v) for v in Rx],rows=[int(v) for v in Y]),
  background=dict(n=len(grid),median=float(np.median(grid[:,2])),p25=float(np.percentile(grid[:,2],25)),p75=float(np.percentile(grid[:,2],75)),min=float(grid[:,2].min()),max=float(grid[:,2].max()),near_flash_median=float(np.median(near[:,2]))),
  flash=dict(mask_disp=float(best[1]),centroid_disp=float(cR[0]-cL[0]),outline_median=float(np.median(rim[:,2])),outline_iqr=[float(v) for v in np.percentile(rim[:,2],[25,75])],outline_all=rim[:,2].round(2).tolist(),area_L=int(stL[4]),area_R=int(stR[4]),**same),
  plane=dict(disp=float(dP),ncc=float(vP)),bg_edge_ncc_controls=ctl),open(f'{ROOT}/data/sat_stereo.json','w'),indent=1)
# background disparity is not uniform: fit plane d=a+bx+cy and compare flash/plane to the local prediction
A_=np.c_[np.ones(len(grid)),grid[:,1],grid[:,0]]; coef,*_=np.linalg.lstsq(A_,grid[:,2],rcond=None); res_=grid[:,2]-A_@coef
pred=lambda x,y: coef[0]+coef[1]*x+coef[2]*y
pxc,pyc=px+pw/2,py+ph/2; rr=rim[:,2]-pred(rim[:,0],rim[:,1])
ramp=dict(coef=coef.tolist(),resid_sd=float(res_.std()),resid_abs_p90=float(np.percentile(np.abs(res_),90)),
  flash_minus_bg=float(best[1]-pred(*cL)),plane_minus_bg=float(dP-pred(pxc,pyc)),outline_resid_median=float(np.median(rr)),outline_resid_iqr=[float(v) for v in np.percentile(rr,[25,75])])
print('background plane fit',ramp)
d_=json.load(open(f'{ROOT}/data/sat_stereo.json')); d_['bg_plane_fit']=ramp; json.dump(d_,open(f'{ROOT}/data/sat_stereo.json','w'),indent=1)
# plot
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(1,3,figsize=(16,5.5))
ax[0].imshow(np.hstack([fL[sl],np.full((fL[sl].shape[0],6),255),fRs[sl]]),cmap='gray'); ax[0].set_title(f'flash L | R shifted by {d:.2f}px'); ax[0].axis('off')
ax[1].imshow(fL[sl]-fRs[sl],cmap='RdBu',vmin=-60,vmax=60); ax[1].set_title('L - R(shifted)'); ax[1].axis('off')
ax[2].hist(grid[:,2],bins=40,alpha=.6,label='background clouds (pre-flash)'); ax[2].hist(rim[:,2],bins=20,alpha=.7,label='flash outline patches')
ax[2].axvline(best[1],c='r',label=f'flash mask {best[1]:.2f}'); ax[2].axvline(dP,c='k',ls='--',label=f'plane {dP:.2f}'); ax[2].legend(); ax[2].set_xlabel('disparity R-L (px)')
plt.tight_layout(); plt.savefig(f'{ROOT}/plots/sat_flash_stereo.png',dpi=90)
