import cv2,numpy as np,sys
sys.path.insert(0,'code'); from load import *
co=cv2.VideoCapture(ORIG); co.set(cv2.CAP_PROP_POS_FRAMES,int(21*24)); ok,o=co.read(); o=o[:,CX0:CX1].astype(int)
print('bg median BGR',np.median(o.reshape(-1,3),0))
g=o[...,1]; ys,xs=np.where(g>np.percentile(g,99.9)); print('bright G pts',len(xs), xs.min(),xs.max(),ys.min(),ys.max())
from scipy import ndimage
lab,n=ndimage.label(g>np.median(g)+40); 
for k in range(1,n+1):
    yy,xx=np.where(lab==k)
    if len(yy)>5: print(k,len(yy),xx.mean(),yy.mean(),o[yy,xx].max(0), o[yy,xx].mean(0))
# unique frames
prev=None;d=[]
co.set(cv2.CAP_PROP_POS_FRAMES,480)
for i in range(72):
    ok,f=co.read(); f=f.astype(np.float32)
    if prev is not None: d.append(np.abs(f-prev).mean())
    prev=f
print(np.round(d,2))
