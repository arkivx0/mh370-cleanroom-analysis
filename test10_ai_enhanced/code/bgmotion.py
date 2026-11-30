# frame-to-frame background (sky/cloud) motion, plane/orb masked, via phase correlation on band-passed images
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
tr={d['j']:d for d in json.load(open('data/orb_track.json'))}
def bp(x,s1,s2): x=x.astype(np.float32); return cv2.GaussianBlur(x,(0,0),s1)-cv2.GaussianBlur(x,(0,0),s2)
def mask(j,shape,scale=1.0):
    m=np.ones(shape,np.float32); d=tr.get(j)
    if d:
        for b in d['plane']: cv2.circle(m,(int(b['x']*scale),int(b['y']*scale)),int(130*scale),0,-1)
        for b in d['orbs']: cv2.circle(m,(int(b['x']*scale),int(b['y']*scale)),int(30*scale),0,-1)
    return cv2.GaussianBlur(m,(0,0),5)
co=cv2.VideoCapture(ORIG); co.set(cv2.CAP_PROP_POS_FRAMES,470); prev=None; res={}
win=cv2.createHanningWindow((960,720),cv2.CV_32F)
for j in range(470,561):
    ok,o=co.read(); b=o[:,CX0:CX1,0]
    cur=bp(b,3,25)*mask(j,b.shape)*win
    if prev is not None:
        (dx,dy),r=cv2.phaseCorrelate(prev,cur); res[j]=(dx,dy,r)
    prev=cur
ce=cv2.VideoCapture(ENH); ce.set(cv2.CAP_PROP_POS_FRAMES,int(470/24*30)); prev=None; rese={}
win2=cv2.createHanningWindow((958,716),cv2.CV_32F)
for i in range(int(470/24*30),int(561/24*30)):
    ok,e=ce.read(); g=e[...,1]; j=int(round(i*24/30))
    cur=bp(g,3,25)*mask(j,g.shape,958/960)*win2
    if prev is not None:
        (dx,dy),r=cv2.phaseCorrelate(prev,cur); rese[i]=(dx,dy,r)
    prev=cur
for j in range(471,561): print(j,np.round(res[j],2))
print('enh (per 1/30 s):')
for i in sorted(rese): print(i, round(i/30,2), np.round(rese[i],2))
json.dump(dict(orig={str(k):v for k,v in res.items()},enh={str(k):v for k,v in rese.items()}),open('data/bgmotion.json','w'))
