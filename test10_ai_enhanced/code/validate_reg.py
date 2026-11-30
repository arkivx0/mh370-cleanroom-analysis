import json,numpy as np,sys
sys.path.insert(0,'code'); from reg import *
en=json.load(open('data/enh_track.json')); tr=json.load(open('data/orb_track.json'))
T=np.array([d['t'] for d in tr if d['orbs']]); X=np.array([d['orbs'][0]['x'] for d in tr if d['orbs']])*958/960; Y=np.array([d['orbs'][0]['y'] for d in tr if d['orbs']])*716/720
ok=(T>20.2)&(T<22.85); T,X,Y=T[ok],X[ok],Y[ok]
rows=[]
for d in en:
    if not d['orbs'] or not (20.3<d['t']<22.8): continue
    A,q=A_enh2orig(d['i']); p=apply(A,[d['orbs'][0]['x'],d['orbs'][0]['y']])[0]
    best=min(((np.hypot(p[0]-np.interp(d['t']+dl,T,X),p[1]-np.interp(d['t']+dl,T,Y)),dl) for dl in np.arange(-0.1,0.1001,1/120)))
    rows.append((d['t'],best[0],best[1],q, A[0,0]))
r=np.array(rows); print('orb mapped-vs-original residual px: median',np.median(r[:,1]).round(2),'90%',np.percentile(r[:,1],90).round(2)); print('time offset median',np.median(r[:,2]).round(3),'scale median',np.median(r[:,4]).round(4))
print('no time shift residual:'); 
