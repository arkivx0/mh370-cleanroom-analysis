import numpy as np, cv2, sys, json
sys.path.insert(0,'code'); from load import *
S=(96,72)
o=read_all(ORIG,crop=(CX0,CX1),size=S).astype(np.float32)   # all 3282 frames, BGR
e=read_all(ENH,size=S).astype(np.float32)
np.save('data/o_small.npy',o.astype(np.uint8)); np.save('data/e_small.npy',e.astype(np.uint8))
print(o.shape,e.shape)
