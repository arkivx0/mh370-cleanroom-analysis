import numpy as np, cv2, json
o=np.load('data/o_small.npy').astype(np.float32); e=np.load('data/e_small.npy').astype(np.float32)
def prep(x):
    x=x-np.array([cv2.GaussianBlur(f,(0,0),6) for f in x])
    x=x.reshape(len(x),-1); x-=x.mean(1,keepdims=True); x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-6; return x
E=prep(e[...,1])
res={}
for name,ch in [('B',o[...,0]),('G',o[...,1]),('R',o[...,2]),('L',o@np.array([.114,.587,.299],np.float32))]:
    O=prep(ch); M=E@O.T
    res[name]=M
    best=np.argmax(np.abs(M),1); bv=M[np.arange(len(E)),best]
    print(name,'median best |ncc|',np.median(np.abs(bv)),'sign+ frac',np.mean(bv>0))
np.save('data/M_B.npy',res['B']);np.save('data/M_L.npy',res['L'])
M=np.maximum(np.abs(res['B']),np.abs(res['L']))
best=np.argmax(M,1)
for i in range(0,1857,30): print(i, round(i/30,2), best[i], round(best[i]/24,2), round(M[i,best[i]],3), round(res['B'][i,best[i]],3), round(res['L'][i,best[i]],3))
