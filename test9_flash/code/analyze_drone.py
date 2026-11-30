import json,sys,os,numpy as np,cv2
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(__file__)); from common9 import *
import match_drone as md
D=json.load(open(f'{ROOT}/data/drone_match.json')); R=D['refined']
co={}
for l in open(f'{ROOT}/data/drone_coarse.jsonl'):
    k,b=json.loads(l); co[k]=b
metrics=['ncc_q2','ncc_low','ncc_band','ncc_fine','ncc_edge']
clips=list(CLIPS)+['SYNTH']; summary={}
for i,dn in enumerate(DRONE_FLASH):
    summary[dn]={}
    for m in metrics:
        per={}
        for c in clips:
            L=[r for r in R if r['drone']==dn and r['clip']==c]
            if L: b=max(L,key=lambda r:r[m]); per[c]=(round(b[m],4),b['frame'])
        ctrl=[v[0] for c,v in per.items() if c not in ('SHOCKWV','DEPTHSHO')]
        summary[dn][m]=dict(per_clip=per,shockwv=per['SHOCKWV'][0],best_control=max(ctrl),
            best_control_clip=[c for c,v in per.items() if c not in ('SHOCKWV','DEPTHSHO') and v[0]==max(ctrl)][0],margin=round(per['SHOCKWV'][0]-max(ctrl),4))
# time-shift control: coarse score vs SHOCKWV frame index (does one frame stand out?)
sw=clip_frames('SHOCKWV'); curve=np.array([[co[f][i][0] for f in sw] for i in range(3)])
best_sw=[int(np.argmax(curve[i]))+1 for i in range(3)]
# refined winners (band-pass) and their transforms
win={}
for dn in DRONE_FLASH:
    L=[r for r in R if r['drone']==dn and r['clip']=='SHOCKWV']; b=max(L,key=lambda r:r['ncc_band'])
    win[dn]=b
json.dump(dict(summary=summary,coarse_curve_shockwv=curve.round(4).tolist(),coarse_best_frame=best_sw,
    winners={str(k):dict(frame=v['frame'],params=v['params'],**{m:v[m] for m in metrics}) for k,v in win.items()}),open(f'{ROOT}/data/drone_summary.json','w'),indent=1)
for dn in DRONE_FLASH:
    print('drone',dn)
    for m in metrics: s=summary[dn][m]; print(f"  {m:9s} SHOCKWV {s['shockwv']:.3f} ({s['per_clip']['SHOCKWV'][1]})  DEPTHSHO {s['per_clip'].get('DEPTHSHO',(0,''))[0]:.3f}  best control {s['best_control']:.3f} [{s['best_control_clip']} {s['per_clip'][s['best_control_clip']][1]}]  margin {s['margin']:+.3f}")
print('coarse best SHOCKWV frame per drone frame',best_sw)
# overlay plot
f,ax=plt.subplots(3,4,figsize=(18,11))
for i,dn in enumerate(DRONE_FLASH):
    t2=md.templ(2)[i]; b=win[dn]; A=asset_lum(f"{ROOT}/assets/frames/SHOCKWV/{b['frame']}")
    _,P,_=md.place(A,b['params'],2,t2)
    # best control (band) for comparison
    bc=summary[dn]['ncc_band']['best_control_clip']; Lc=[r for r in R if r['drone']==dn and r['clip']==bc]; c=max(Lc,key=lambda r:r['ncc_band'])
    Ac=synth_ring(int(c['frame'][3:])) if c['clip']=='SYNTH' else asset_lum(f"{ROOT}/assets/frames/{c['clip']}/{c['frame']}")
    _,Pc,_=md.place(Ac,c['params'],2,t2)
    ax[i,0].imshow(t2,cmap='gray'); ax[i,0].set_title(f'drone frame {dn} (inverted B channel)')
    ax[i,1].imshow(P,cmap='gray'); ax[i,1].set_title(f"SHOCKWV {b['frame']} warped  band-NCC {b['ncc_band']:.2f}")
    n=lambda x:(x-x.mean())/(x.std()+1e-6)
    ax[i,2].imshow(np.dstack([np.clip(.5+.15*n(bandpass(t2,1.5,6)),0,1),np.clip(.5+.15*n(bandpass(P,1.5,6)),0,1),np.clip(.5+.15*n(bandpass(t2,1.5,6)),0,1)])); ax[i,2].set_title('band-pass overlay: magenta=drone, green=asset')
    ax[i,3].imshow(Pc,cmap='gray'); ax[i,3].set_title(f"best control {c['clip']} {c['frame']}  band-NCC {c['ncc_band']:.2f}")
    for a in ax[i]: a.axis('off')
plt.tight_layout(); plt.savefig(f'{ROOT}/plots/drone_flash_vs_shockwv.png',dpi=80)
# score chart
f,ax=plt.subplots(1,3,figsize=(18,5))
for i,dn in enumerate(DRONE_FLASH):
    per=summary[dn]['ncc_band']['per_clip']; cs=list(per); v=[per[c][0] for c in cs]
    ax[i].barh(cs,v,color=['r' if c=='SHOCKWV' else ('orange' if c=='DEPTHSHO' else 'gray') for c in cs]); ax[i].set_title(f'drone {dn}: best band-pass NCC per source'); ax[i].set_xlim(min(0,min(v)),1)
plt.tight_layout(); plt.savefig(f'{ROOT}/plots/drone_band_ncc_by_source.png',dpi=80)
f,ax=plt.subplots(figsize=(9,4))
for i,dn in enumerate(DRONE_FLASH): ax.plot(range(1,len(sw)+1),curve[i],'o-',label=f'drone {dn}')
ax.set_xlabel('SHOCKWV frame (archive copy, 36 frames)'); ax.set_ylabel('best coarse NCC (1/8 res)'); ax.legend(); ax.set_title('time-shift control: score vs asset frame')
plt.tight_layout(); plt.savefig(f'{ROOT}/plots/drone_timeshift_curve.png',dpi=80)
