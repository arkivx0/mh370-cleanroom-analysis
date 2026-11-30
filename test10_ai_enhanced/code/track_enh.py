# track plane + orb in enhanced frames (dark blobs), 20.0-23.3 s, and derive enh->orig translation from plane+orb vs original track
import cv2,numpy as np,sys,json
from scipy import ndimage
sys.path.insert(0,'code'); from load import *
tr={d['j']:d for d in json.load(open('data/orb_track.json'))}
ce=cv2.VideoCapture(ENH); ce.set(cv2.CAP_PROP_POS_FRAMES,600); out=[]
for i in range(600,700):
    ok,e=ce.read(); g=e[...,1].astype(np.float32); bg=cv2.medianBlur(e[...,1],61).astype(np.float32)
    d=g-bg; lab,n=ndimage.label(d<-35); objs=[]
    for k in range(1,n+1):
        yy,xx=np.where(lab==k)
        if len(yy)<15: continue
        objs.append(dict(area=int(len(yy)),x=float(xx.mean()),y=float(yy.mean()),comp=float(len(yy)/((np.ptp(xx)+1)*(np.ptp(yy)+1)))))
    plane=[o for o in objs if o['area']>800]; orbs=[o for o in objs if 15<=o['area']<=400 and o['comp']>0.5]
    t=i/30; j0=int(np.floor(t*24)); f=t*24-j0
    rec=dict(i=i,t=t,plane=plane,orbs=orbs)
    # original positions interpolated
    a,b=tr.get(j0),tr.get(j0+1)
    if a and b and len(a['orbs'])>=1 and len(b['orbs'])>=1 and orbs:
        ox=(1-f)*a['orbs'][0]['x']+f*b['orbs'][0]['x']; oy=(1-f)*a['orbs'][0]['y']+f*b['orbs'][0]['y']
        eo=min(orbs,key=lambda o:(o['x']-ox)**2+(o['y']-oy)**2)
        rec['orb_orig']=(ox,oy); rec['orb_enh']=(eo['x'],eo['y']); rec['dxy']=(eo['x']-ox*958/960,eo['y']-oy*716/720)
    out.append(rec)
    print(i,round(t,2),[(o['area'],round(o['x']),round(o['y'])) for o in plane][:2],[(o['area'],round(o['x']),round(o['y'])) for o in orbs][:3], np.round(rec.get('dxy',(np.nan,np.nan)),1))
json.dump(out,open('data/enh_track.json','w'))
