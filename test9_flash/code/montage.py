import subprocess,numpy as np,cv2,sys
path,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
crop=sys.argv[5] if len(sys.argv)>5 else None
vf=f"select='between(n\\,{a}\\,{b})'"+(f",crop={crop}" if crop else "")+",scale="+__import__("os").environ.get("SC","320")+":-2"
p=subprocess.run(['ffmpeg','-v','error','-i',path,'-vf',vf,'-vsync','0','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
ims=[];i=0
while True:
    j=p.find(b'\x89PNG',i+1)
    seg=p[i:j] if j>0 else p[i:]
    im=cv2.imdecode(np.frombuffer(seg,np.uint8),1)
    if im is not None:
        cv2.putText(im,str(a+len(ims)),(4,16),0,0.5,(255,255,255),1); ims.append(im)
    if j<0: break
    i=j
n=8;rows=[]
for k in range(0,len(ims),n):
    r=ims[k:k+n]; r+= [np.zeros_like(ims[0])]*(n-len(r)); rows.append(np.hstack(r))
cv2.imwrite(out,np.vstack(rows))
