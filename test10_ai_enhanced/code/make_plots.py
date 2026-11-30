import cv2,numpy as np,json,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'code'); from load import *; from reg import *
en=json.load(open('data/enh_track.json')); P={p['i']:p for p in json.load(open('data/path_dp.json'))}
# fig1: dark path vs orb's real approach track
ce=cv2.VideoCapture(ENH); co=cv2.VideoCapture(ORIG)
O=[(d['t'],d['orbs'][0]['x'],d['orbs'][0]['y']) for d in en if d['orbs'] and 20.2<d['t']<22.9]
fig,ax=plt.subplots(2,2,figsize=(12,8))
for col,i in enumerate([650,656]):
    ce.set(1,i); ok,e=ce.read(); g=e[...,1].astype(np.float32); hp=cv2.GaussianBlur(g,(0,0),1)-cv2.GaussianBlur(g,(0,0),20)
    a=ax[0,col]; a.imshow(np.clip(hp*5,-128,127)[300:600,450:958],cmap='gray',extent=(450,958,600,300))
    p=P[i]; a.plot(p['xs'],p['ys'],'r-',lw=1,label='dark path (traced in enhanced)')
    tr=[(x,y) for t,x,y in O if t<=i/30 and t>=20.2]; tr=np.array(tr); a.plot(tr[:,0],tr[:,1],'c.',ms=3,label="orb's actual earlier positions")
    a.set_title(f'Enhanced (Forbes) t={i/30:.2f}s, high-pass'); a.legend(fontsize=7,loc='lower left'); a.set_xlim(450,958); a.set_ylim(600,300)
    j=int(round((i/30-0.05)*24)); co.set(1,j); ok,o=co.read(); o=cv2.resize(o[:,CX0:CX1],(958,716)); b=o[...,0].astype(np.float32); hb=cv2.GaussianBlur(b,(0,0),1)-cv2.GaussianBlur(b,(0,0),20)
    A,_=A_enh2orig(i); q=apply(A,np.c_[p['xs'],p['ys']].astype(float))
    a=ax[1,col]; a.imshow(np.clip(hb*3,-128,127)[300:600,450:958],cmap='gray',extent=(450,958,600,300)); a.plot(q[:,0],q[:,1]+12,'r:',lw=0.8)
    a.set_title(f'Original 2014 frame {j}, blue channel, high-pass\n(red dotted = same path, drawn 12 px low so pixels stay visible)',fontsize=9); a.set_xlim(450,958); a.set_ylim(600,300)
plt.tight_layout(); plt.savefig('plots/path_vs_orb_track.png',dpi=80)
# fig2: wake statistics
F=json.load(open('data/final_scan.json'))['approach']; L=json.load(open('data/lookelsewhere_dense.json')); D=json.load(open('data/dense_check.json'))['approach']
fig,ax=plt.subplots(1,3,figsize=(15,4))
vxs=np.array(F['vxs']); vys=F['vys']; k=vys.index(-200)
ax[0].plot(vxs,np.array(F['enh']['grid'])[k],'o-',label='enhanced'); ax[0].plot(vxs,np.array(F['orig_B']['grid'])[k],'s-',label='original blue ch.')
ax[0].axhline(0,color='k',lw=0.5); ax[0].set_xlabel('drift velocity vx of orb-anchored trail (px/s), vy=-200'); ax[0].set_ylabel('mean high-pass along locus'); ax[0].legend(); ax[0].set_title('Trail model: earlier orb positions drifting at v')
c=np.array(F['orig_B']['ctrl']); ax[1].hist(c,40,color='gray'); ax[1].axvline(F['orig_B']['claim'],color='r'); ax[1].set_title(f"Original at enhanced-fitted v: {F['orig_B']['claim']:.2f}\nvs {len(c)} rotated/mirrored/shifted controls (z={F['orig_B']['z']:.1f})\n(vulnerable to selection bias, see README)",fontsize=9)
ax[2].hist(L['nulls'],25,color='gray'); ax[2].axvline(L['real'][0],color='r',lw=2); ax[2].set_xlim(L['real'][0]-0.4,0); ax[2].set_title(f"Original ONLY (no enhanced input): best of v-grid {L['real'][0]:.2f} at v={tuple(L['real'][1])}\nvs best of grid on 100 rotated loci: {np.mean(L['nulls']):.2f}+-{np.std(L['nulls']):.2f} (rank 0/100, z={L['z']:.1f})",fontsize=9)
plt.tight_layout(); plt.savefig('plots/wake_statistics.png',dpi=80)
# fig3: denoise reproduction
R=json.load(open('data/denoise_repro.json')); filt=list(R['original'].keys())
fig,ax=plt.subplots(1,2,figsize=(14,4))
for a,key,ttl in [(ax[0],'v_star','orb-anchored drifting trail (the dark-path model)'),(ax[1],'v_zero','screen-fixed ghost along orb\'s real track (v=0)')]:
    w=0.27
    for n,(tag,c) in enumerate([('original','C0'),('synthetic_nowake','C1'),('synthetic_wake4','C2')]):
        a.bar(np.arange(len(filt))+(n-1)*w,[R[tag][f][key]['z'] for f in filt],w,label=tag,color=c)
    a.set_xticks(range(len(filt))); a.set_xticklabels(filt,rotation=20,fontsize=8); a.axhline(-3,ls='--',color='k',lw=0.6); a.set_ylabel('z vs rotated controls (negative = darker)'); a.set_title(ttl); a.legend(fontsize=8)
plt.tight_layout(); plt.savefig('plots/denoise_reproduction.png',dpi=80)
print('ok')
