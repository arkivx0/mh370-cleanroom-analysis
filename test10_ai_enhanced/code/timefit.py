import json,numpy as np
tr=json.load(open('data/orb_track.json')); en=json.load(open('data/enh_track.json'))
T=np.array([d['t'] for d in tr if d['orbs']]); X=np.array([d['orbs'][0]['x'] for d in tr if d['orbs']]); Y=np.array([d['orbs'][0]['y'] for d in tr if d['orbs']])
ok=(T>=20.2)&(T<=22.85); T,X,Y=T[ok],X[ok],Y[ok]
E=[(d['t'],d['orb_enh']) for d in en if 'orb_enh' in d and 20.3<d['t']<22.8]
te=np.array([e[0] for e in E]); xe=np.array([e[1][0] for e in E]); ye=np.array([e[1][1] for e in E])
best=None
for dl in np.arange(-0.5,0.5,0.01):
    xo=np.interp(te+dl,T,X)*958/960; yo=np.interp(te+dl,T,Y)*716/720
    dx=xe-xo; dy=ye-yo; r=np.median(np.hypot(dx-np.median(dx),dy-np.median(dy)))
    if best is None or r<best[0]: best=(r,dl,np.median(dx),np.median(dy))
print('best residual px, delay s, dx, dy:',np.round(best,3))
json.dump(dict(delay=best[1],dx=best[2],dy=best[3],resid=best[0]),open('data/timefit.json','w'))
r,dl,mx,my=best
xo=np.interp(te+dl,T,X)*958/960+mx; yo=np.interp(te+dl,T,Y)*716/720+my
print(np.round(np.c_[te,xe-xo,ye-yo],1))
