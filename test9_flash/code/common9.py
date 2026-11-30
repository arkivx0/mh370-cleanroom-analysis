import cv2, numpy as np, glob, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRONE_FLASH=[2912,2932,2952]   # distinct flash images in drone copy (each held 20 frames)
DRONE_PRE,DRONE_POST=2905,2972
SAT_FLASH=1312; SAT_PRE=1308; SAT_POST=1316   # sat copy: single distinct flash image (held 4 frames)
def drone_signal(n):
    im=cv2.imread(f'{ROOT}/frames/drone_{n}.png')[:,160:1120]
    return (255.0-im[...,0].astype(np.float32))   # thermal palette: B channel falls black<-purple<-blue; flash drawn dark
def asset_lum(path):
    im=cv2.imread(path); im=cv2.resize(im,(640,480),interpolation=cv2.INTER_AREA)  # undo 720x576 PAL resample -> square pixels (source 640x480)
    return cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
CLIPS={'SHOCKWV':'claimed','DEPTHSHO':'same element, squashed (Vol2)','BLUESHOC':'control: other shockwave (Vol2)',
       'SMALLX':'control','BIGX':'control','ZG01':'control','FLAK1':'control','FLAK2':'control','BILLOWY':'control','AERIALEX':'control','SPARKS':'control'}
def clip_frames(name,step=1):
    return sorted(glob.glob(f'{ROOT}/assets/frames/{name}/*.png'))[::step]
def synth_ring(seed,size=480):
    """Generic procedural shockwave: noisy ring + textured core. Null model for 'any ragged ring'."""
    r=np.random.default_rng(seed); h=w=size
    yy,xx=np.mgrid[:h,:w]; cx,cy=w/2+r.normal(0,10),h/2+r.normal(0,10)
    th=np.arctan2(yy-cy,xx-cx); rad=np.hypot(yy-cy,xx-cx)
    R0=r.uniform(80,200); pert=np.zeros_like(th)
    for k in range(2,24):
        pert+=r.normal(0,R0*0.06/k**0.8)*np.cos(k*th+r.uniform(0,6.28))
    R=R0+pert; wid=r.uniform(4,25)
    ring=np.exp(-((rad-R)/wid)**2)*r.uniform(0.5,1.0)
    tex=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),r.uniform(3,12)); tex=(tex-tex.min())/(np.ptp(tex)+1e-6)
    core=np.clip(1-rad/(R*r.uniform(0.3,0.9)),0,1)**r.uniform(0.5,2)*tex*r.uniform(0.3,1.2)
    inner=np.exp(-((rad-R*r.uniform(0.4,0.8))/(wid*2))**2)*tex*r.uniform(0,0.6)
    img=255*np.clip(ring+core+inner,0,1)
    out=np.zeros((480,640),np.float32); out[:, 80:560]=img
    return out
def warp_to_canvas(A,s,rot,asp,mirror,th,tw):
    """scale/rotate/aspect/mirror asset A about its centre into a canvas big enough for template sliding."""
    h,w=A.shape
    if mirror: A=np.ascontiguousarray(A[:,::-1])
    sx,sy=s*np.sqrt(asp),s/np.sqrt(asp)
    c,sn=np.cos(np.radians(rot)),np.sin(np.radians(rot))
    L=np.array([[c,-sn],[sn,c]])@np.diag([sx,sy])
    corners=np.array([[0,0],[w,0],[0,h],[w,h]])-[w/2,h/2]
    tc=corners@L.T; bw,bh=np.ptp(tc[:,0]),np.ptp(tc[:,1])
    CW,CH=int(bw+tw+2),int(bh+th+2)
    M=np.hstack([L,(np.array([CW/2,CH/2])-L@[w/2,h/2])[:,None]]).astype(np.float32)
    return cv2.warpAffine(A,M,(CW,CH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderValue=0),M
def mt(C,t,minsd=4.0):
    """TM_CCOEFF_NORMED, but positions whose canvas window is (near-)flat are invalid (avoids 0/0 artefacts)."""
    R=cv2.matchTemplate(C,t,cv2.TM_CCOEFF_NORMED)
    th,tw=t.shape; S1=cv2.integral(C,sdepth=cv2.CV_64F); S2=cv2.integral(C.astype(np.float64)**2)
    n=th*tw; s1=S1[th:,tw:]-S1[:-th,tw:]-S1[th:,:-tw]+S1[:-th,:-tw]; s2=S2[th:,tw:]-S2[:-th,tw:]-S2[th:,:-tw]+S2[:-th,:-tw]
    sd=np.sqrt(np.maximum(s2/n-(s1/n)**2,0))
    R[(sd<minsd)|~np.isfinite(R)]=-1
    return R
def bandpass(x,s1,s2): return cv2.GaussianBlur(x,(0,0),s1)-cv2.GaussianBlur(x,(0,0),s2)
def edge(x):
    x=cv2.GaussianBlur(x,(0,0),1.5); return np.hypot(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1))
def ncc(a,b,m=None):
    if m is not None: a=a[m];b=b[m]
    a=a-a.mean();b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
