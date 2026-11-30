# Can ordinary stabilise/denoise pipelines create (or reveal) the dark path?
# Inputs (O958 coords, blue channel, 20.25-22.6 s): (a) the original; (b) synthetic control = later empty-sky frames of the original (same looping noise)
# with an orb sprite cut from the original pasted along the real orb track (no wake); (c) synthetic positive control = (b) + injected advected wake
# of amplitude -4 (like the original's measured value). Each is run through ffmpeg hqdn3d (strong temporal), atadenoise, tmix(9), nlmeans, and vidstab+hqdn3d.
import cv2,numpy as np,sys,json,subprocess,os
sys.path.insert(0,'code'); from load import *; import wake_scan as W
rng=np.random.default_rng(12)
J0,J1=int(20.25*24),int(22.6*24)
co=cv2.VideoCapture(ORIG)
def ofr(j): co.set(1,j); ok,o=co.read(); return cv2.resize(o[:,CX0:CX1],(958,716))
orig=[ofr(j) for j in range(J0,J1)]
B=[o[...,0] for o in orig]; Gm=[(cv2.dilate((o[...,1]>12).astype(np.uint8),np.ones((61,61)))==0) for o in orig]
# empty-sky donor frames (no plane/orb): 23.4-25.7 s
donor=[ofr(j)[...,0] for j in range(int(23.4*24),int(23.4*24)+len(B))]
# orb sprite from original at 21.0 s
jj=int(21.0*24)-J0; ox,oy=W.orb(21.0); ox,oy=int(ox),int(oy); spr=B[jj][oy-22:oy+23,ox-22:ox+23].astype(np.float32); bgv=np.median(donor[0])
alpha=np.clip((orig[jj][oy-22:oy+23,ox-22:ox+23,1].astype(np.float32)-5)/40,0,1); alpha=cv2.GaussianBlur(alpha,(0,0),2)
def synth(wake_amp=0.0,vx=700,vy=-100):
    out=[]
    for n,d in enumerate(donor):
        f=d.astype(np.float32).copy(); t=(J0+n)/24
        if wake_amp:
            x,y,ks=__import__('wake_scan2').locus(t,vx,vy) if False else (None,None,None)
            ks=np.arange(1,25); tt=t-ks/24; ok=tt>=20.25; X,Y=W.orb(tt[ok]); X=X+vx*ks[ok]/24; Y=Y+vy*ks[ok]/24
            wk=np.zeros_like(f)
            for a,b in zip(X,Y):
                if 0<a<958 and 0<b<716: cv2.circle(wk,(int(a),int(b)),3,1,-1)
            # draw as polyline for continuity
            pts=np.c_[X,Y].astype(np.int32); cv2.polylines(wk,[pts],False,1,5)
            f+=wake_amp*cv2.GaussianBlur(np.minimum(wk,1),(0,0),1.5)
        x,y=W.orb(t)
        if 20.25<=t<=22.85:
            x,y=int(x),int(y); y0,y1,x0,x1=y-22,y+23,x-22,x+23
            if y0>=0 and x0>=0 and y1<=716 and x1<=958: f[y0:y1,x0:x1]=alpha*spr+(1-alpha)*f[y0:y1,x0:x1]
        out.append(np.clip(f,0,255).astype(np.uint8))
    return out
def write(frames,path):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','958x716','-r','24','-i','-','-c:v','ffv1',path],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
def read(path):
    p=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True); a=np.frombuffer(p.stdout,np.uint8)
    return a.reshape(-1,716,958)
FILTERS={'none':None,'hqdn3d_strong':'hqdn3d=2:2:20:20','atadenoise':'atadenoise=0a=0.3:0b=0.6:1a=0.3:1b=0.6:s=9','tmix9':'tmix=frames=9','nlmeans':'nlmeans=s=8:p=7:r=15'}
os.makedirs('/workspace/mh370-cleanroom/work/t10',exist_ok=True); WD='/workspace/mh370-cleanroom/work/t10'
def run_filters(frames,tag):
    src=f'{WD}/{tag}_src.mkv'; write(frames,src); outs={}
    for k,flt in FILTERS.items():
        if flt is None: outs[k]=np.array(frames); continue
        dst=f'{WD}/{tag}_{k}.mkv'; subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',flt,'-c:v','ffv1',dst]); outs[k]=read(dst)
    # vidstab two-pass + hqdn3d
    trf=f'{WD}/{tag}.trf'; dst=f'{WD}/{tag}_vidstab.mkv'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',f'vidstabdetect=result={trf}:shakiness=5','-f','null','-'])
    r=subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf',f'vidstabtransform=input={trf}:smoothing=15,hqdn3d=2:2:20:20','-c:v','ffv1',dst],capture_output=True)
    if os.path.exists(dst): outs['vidstab+hqdn3d']=read(dst)
    return outs
def prep(stack): return [W.hp(f) if 20.7<=(J0+n)/24<=22.5 else None for n,f in enumerate(stack)]
def score(stack,vx,vy,tf=None):
    vals=[]
    for n,I in enumerate(stack):
        t=(J0+n)/24
        if I is None: continue
        ks=np.arange(1,25); tt=t-ks/24; ok=tt>=20.25; x,y=W.orb(tt[ok]); x=x+vx*ks[ok]/24; y=y+vy*ks[ok]/24; ox,oy=W.orb(t)
        if tf is not None: dx,dy=tf(x-ox,y-oy); x,y=dx+ox,dy+oy
        xi=np.round(x).astype(int).clip(0,957); yi=np.round(y).astype(int).clip(0,715)
        m=(np.hypot(x-ox,y-oy)>=40)&(x>20)&(x<938)&(y>20)&(y<696)&Gm[n][yi,xi]
        vals.append(I[yi[m],xi[m]])
    v=np.concatenate(vals); return float(v.mean())
def test(stack,vx,vy):
    c=score(stack,vx,vy); ctrl=np.array([score(stack,vx,vy,W.rot(a)) for a in rng.uniform(np.pi/6,2*np.pi-np.pi/6,150)])
    return dict(path=c,ctrl_mean=float(ctrl.mean()),ctrl_sd=float(ctrl.std()),z=float((c-ctrl.mean())/ctrl.std()))
VS=(700,-100)
res={}
for tag,frames in [('original',B),('synthetic_nowake',synth(0)),('synthetic_wake4',synth(-4.0))]:
    outs=run_filters(frames,tag); res[tag]={}
    for k,st in outs.items():
        H=prep(st); a=test(H,*VS); b=test(H,0,0); res[tag][k]=dict(v_star=a,v_zero=b)
        print(f'{tag:18s} {k:15s} advected-wake z={a["z"]:6.1f} (path {a["path"]:.2f} vs {a["ctrl_mean"]:.2f}+-{a["ctrl_sd"]:.2f}) | screen-fixed v=0 z={b["z"]:6.1f}',flush=True)
    if tag!='original':
        n=int((21.7-20.25)*24); cv2.imwrite(f'frames/repro_{tag}.png',np.hstack([outs['none'][n],outs['hqdn3d_strong'][n],outs['tmix9'][n]]))
    else:
        n=int((21.7-20.25)*24); np.save('data/repro_orig_frames.npy',np.array([outs[k][n] for k in outs]))
json.dump(res,open('data/denoise_repro.json','w'),indent=1)
