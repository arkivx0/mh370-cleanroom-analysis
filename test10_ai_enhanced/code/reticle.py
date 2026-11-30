# per-frame enhanced->original translation+scale from the 4 static reticle corners (overlay graphics, fixed in the original)
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
def L(kind,a=40,w=3):
    t=np.zeros((a+10,a+10),np.float32); 
    if kind=='tl': t[5:5+w,5:5+a]=1; t[5:5+a,5:5+w]=1
    if kind=='tr': t[5:5+w,5:5+a]=1; t[5:5+a,5+a-w:5+a]=1
    if kind=='bl': t[5+a-w:5+a,5:5+a]=1; t[5:5+a,5:5+w]=1
    if kind=='br': t[5+a-w:5+a,5:5+a]=1; t[5:5+a,5+a-w:5+a]=1
    return t
def find(img,nom,kind,R=45):
    x,y=nom; a=40; tpl=L(kind)
    ox={'tl':0,'tr':-a,'bl':0,'br':-a}[kind]; oy={'tl':0,'tr':0,'bl':-a,'br':-a}[kind]
    X0=x+ox-5-R; Y0=y+oy-5-R
    win=img[max(Y0,0):Y0+tpl.shape[0]+2*R, max(X0,0):X0+tpl.shape[1]+2*R]
    r=cv2.matchTemplate(win,tpl,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
    return (max(X0,0)+ml[0]+5-ox, max(Y0,0)+ml[1]+5-oy, mv)
def hp(x): x=x.astype(np.float32); return x-cv2.GaussianBlur(x,(0,0),4)
NOM=dict(tl=(272,180),tr=(686,180),bl=(272,540),br=(686,540))
if __name__=='__main__':
    # original: average a few frames, use max over channels of hp
    co=cv2.VideoCapture(ORIG); co.set(1,int(21*24)); acc=0
    for k in range(24): ok,o=co.read(); acc=acc+np.max([hp(o[:,CX0:CX1,c]) for c in range(3)],0)
    oimg=cv2.resize(acc/24,(958,716))
    orig={k:find(oimg,v,k) for k,v in NOM.items()}; print('orig',orig)
    ce=cv2.VideoCapture(ENH); res={}
    i=0
    while True:
        ok,e=ce.read()
        if not ok: break
        if 450<=i<=1100:
            g=hp(e[...,1]); res[i]={k:find(g,v,k) for k,v in NOM.items()}
        i+=1
    json.dump(dict(orig=orig,enh=res),open('data/reticle.json','w'))
    for i in range(600,700,5): print(i, {k:(round(v[0]),round(v[1]),round(v[2],2)) for k,v in res[i].items()})
