# Air motion on screen from the plane's contrail texture (enhanced, mapped to original coords by reticle registration) and from the original blue channel.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
def warped(i):
    ce.set(1,i); ok,e=ce.read(); A,_=A_enh2orig(i); g=cv2.warpAffine(e[...,1].astype(np.float32),A,(958,716),borderValue=np.nan); return g
ce=cv2.VideoCapture(ENH); res=[]
prev=None
for i in range(int(22.0*30),int(23.6*30)):
    g=warped(i); hp=g-cv2.GaussianBlur(np.nan_to_num(g,nan=np.nanmedian(g)),(0,0),10)
    band=np.nanmean(hp[395:440,:],0)   # both contrails, O958 rows
    if prev is not None:
        x0,x1=420,860; cs=[]
        for s in range(-60,61):
            a=prev[x0:x1]; b=band[x0+s:x1+s]; ok=np.isfinite(a)&np.isfinite(b); cs.append(np.corrcoef(a[ok],b[ok])[0,1] if ok.sum()>100 else np.nan)
        cs=np.array(cs); res.append((i,int(np.nanargmax(cs))-60,float(np.nanmax(cs)),float(cs[60])))
    prev=band
r=np.array(res); good=r[r[:,2]>0.5]
print('enh frame pairs',len(r),'good',len(good)); print(r[:40].round(2).tolist())
print('median shift per enh frame (px, O958)',np.median(good[:,1]),'-> px/s',np.median(good[:,1])*30, 'frac zero', np.mean(good[:,1]==0))
json.dump(dict(pairs=r.tolist()),open('data/air_motion.json','w'))
