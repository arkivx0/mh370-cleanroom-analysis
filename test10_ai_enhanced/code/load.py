import cv2, numpy as np, subprocess
ORIG='/workspace/mh370-cleanroom/footage/ny_h265-lossless-uav-capture-regicide-anon.mp4'
ENH='/workspace/mh370-cleanroom/footage/forbes_ai_enhanced.mp4'
CX0,CX1=160,1120  # 4:3 active area in original 1280x720
def read_all(path, every=1, start=0, n=None, crop=None, size=None):
    cap=cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES,start)
    out=[];i=0
    while True:
        ok,f=cap.read()
        if not ok: break
        if i%every==0:
            if crop: f=f[:,crop[0]:crop[1]]
            if size: f=cv2.resize(f,size,interpolation=cv2.INTER_AREA)
            out.append(f)
        i+=1
        if n and len(out)>=n: break
    return np.array(out)
