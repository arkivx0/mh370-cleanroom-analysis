import subprocess,numpy as np,json,sys
def frames(path,w=320,h=180):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(w*h)
        if len(b)<w*h: break
        yield np.frombuffer(b,np.uint8).reshape(h,w).astype(np.float32)
out={}
for name,f in [('drone','ny_h265-lossless-uav-capture-regicide-anon.mp4'),('sat','gd_sat_5Ok1A1fSzxY.mp4')]:
    m=[];mx=[];d=[];prev=None
    for fr in frames('../footage/'+f):
        m.append(fr.mean()); mx.append(np.percentile(fr,99.9))
        d.append(0 if prev is None else np.abs(fr-prev).mean()); prev=fr
    m=np.array(m);d=np.array(d)
    top=np.argsort(d)[::-1][:15]
    print(name,len(m),'top diff frames',sorted(top.tolist()))
    out[name]=dict(mean=m.tolist(),p999=mx,diff=d.tolist())
    np.save(f'data/{name}_series.npy',np.stack([m,np.array(mx),d]))
