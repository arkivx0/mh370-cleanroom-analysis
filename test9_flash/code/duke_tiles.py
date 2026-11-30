# Parse Duke Nukem 3D shareware DUKE3D.GRP (1996, CRC32 0x983AD923) and render ART tiles.
import struct,numpy as np,cv2,os,sys
grp=open('assets/duke3d/DUKE3D.GRP','rb').read()
assert grp[:12]==b'KenSilverman'
n=struct.unpack('<I',grp[12:16])[0]
files={};off=16+16*n
for i in range(n):
    name=grp[16+16*i:28+16*i].rstrip(b'\0').decode(); sz=struct.unpack('<I',grp[28+16*i:32+16*i])[0]
    files[name]=grp[off:off+sz]; off+=sz
pal=np.frombuffer(files['PALETTE.DAT'][:768],np.uint8).reshape(256,3).astype(int)*4
pal=np.clip(pal,0,255).astype(np.uint8)
tiles={}
for name in sorted(k for k in files if k.endswith('.ART')):
    d=files[name]; ver,num,lo,hi=struct.unpack('<4i',d[:16]); cnt=hi-lo+1
    xs=np.frombuffer(d[16:16+2*cnt],'<i2'); ys=np.frombuffer(d[16+2*cnt:16+4*cnt],'<i2')
    p=16+8*cnt
    for k in range(cnt):
        w,h=int(xs[k]),int(ys[k]); 
        if w*h==0: continue
        if p+w*h>len(d): break
        a=np.frombuffer(d[p:p+w*h],np.uint8).reshape(w,h).T; p+=w*h
        tiles[lo+k]=a
os.makedirs('data/duke_tiles',exist_ok=True)
np.savez_compressed('data/duke_tiles/tiles.npz',**{str(k):v for k,v in tiles.items()},pal=pal)
print(len(tiles),'tiles', [k for k in files][:30])
