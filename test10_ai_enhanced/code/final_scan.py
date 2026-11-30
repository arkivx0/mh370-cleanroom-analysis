# Final numbers for the README/plots: approach window (20.7-21.6 s, orb approaching the plane), wide velocity scan, controls, lag profile.
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *; from reg import *
import wake_scan as W
rng=np.random.default_rng(21)
src=open('code/wake_scan2.py').read().split('\nout={}\n')[0]; exec(src)   # reuse frames(), locus(), score() definitions
R={}
for wname,(T0,T1) in dict(approach=(20.7,21.6),all=(20.7,22.5)).items():
    FO,FE=frames(T0,T1); vxs=np.arange(-1600,1601,100); vys=np.arange(-400,401,100); r={}
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B')]:
        S=np.array([[score(F,ch,vx,vy)[0] for vx in vxs] for vy in vys]); r[name]=dict(grid=S.tolist())
    S=np.array(r['enh']['grid']); a=np.unravel_index(np.nanargmin(S),S.shape); vy,vx=int(vys[a[0]]),int(vxs[a[1]])
    for name,F,ch in [('enh',FE,'E'),('orig_B',FO,'B'),('orig_R',FO,'R'),('orig_G',FO,'G')]:
        c,n=score(F,ch,vx,vy)
        ctrl=[score(F,ch,vx,vy,W.rot(ang))[0] for ang in rng.uniform(np.pi/6,2*np.pi-np.pi/6,400)]
        mir=[score(F,ch,vx,vy,lambda dx,dy:(dx,-dy))[0], score(F,ch,vx,vy,lambda dx,dy:(-dx,dy))[0]]
        sh=[score(F,ch,vx,vy,lambda dx,dy,s=s:(dx,dy+s))[0] for s in (-40,-25,25,40)]
        allc=np.array(ctrl+mir+sh); allc=allc[np.isfinite(allc)]
        own=None
        if name in r: Sg=np.array(r[name]['grid']); b=np.unravel_index(np.nanargmin(Sg),Sg.shape); own=(int(vxs[b[1]]),int(vys[b[0]]))
        r.setdefault(name,{}).update(claim=c,n_pts=n,ctrl=allc.tolist(),ctrl_mean=float(allc.mean()),ctrl_sd=float(allc.std()),z=float((c-allc.mean())/allc.std()),
            rank=int(np.sum(allc<=c)),n_ctrl=int(len(allc)),mirror=mir,shift=sh,own_best=own,lag=score(F,ch,vx,vy,per_k=True))
        print(f'[{wname}] {name}: v*=({vx},{vy}) path {c:.2f} n={n} ctrl {allc.mean():.2f}+-{allc.std():.2f} z={r[name]["z"]:.1f} rank {r[name]["rank"]}/{len(allc)} mirror {np.round(mir,2)} shifts {np.round(sh,2)} own best {own}')
    r.update(vstar=(vx,vy),vxs=vxs.tolist(),vys=vys.tolist()); R[wname]=r
json.dump(R,open('data/final_scan.json','w'))
