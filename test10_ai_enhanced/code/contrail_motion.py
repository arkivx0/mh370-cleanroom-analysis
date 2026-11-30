# does the air (contrail texture) move on screen? 1D along-trail cross-correlation of contrail band profiles, original blue channel
import cv2,numpy as np,sys,json
sys.path.insert(0,'code'); from load import *
O=np.load('data/Omean_a.npy'); prof=O[:,720:940].mean(1); 
rows=np.argsort(prof)[-12:]; print('brightest rows (contrail) in 960x720:',sorted(rows.tolist()))
tr={d['j']:d for d in json.load(open('data/orb_track.json'))}
co=cv2.VideoCapture(ORIG); j0,j1=int(21.9*24),int(23.4*24); co.set(1,j0); P=[]
y0,y1=min(rows)-6,max(rows)+6
for j in range(j0,j1):
    ok,o=co.read(); b=o[:,CX0:CX1,0].astype(np.float32); hp=b-cv2.GaussianBlur(b,(0,0),15)
    P.append(hp[y0:y1].mean(0))
P=np.array(P); res=[]
for k in range(len(P)-1):
    a=P[k][560:900]; best=[]
    for s in range(-40,41):
        b=P[k+1][560+s:900+s]; best.append(np.corrcoef(a,b)[0,1])
    res.append((j0+k, int(np.argmax(best))-40, round(max(best),3), round(best[40],3)))
print(res)
sh=np.array([r[1] for r in res]); print('median shift px/frame',np.median(sh),'-> px/s',np.median(sh)*24)
# control: background band 60 px below contrail
