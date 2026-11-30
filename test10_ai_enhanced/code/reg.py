import json,numpy as np,cv2
R=json.load(open('/workspace/mh370-cleanroom/test10_ai_enhanced/data/reticle.json'))
K=['tl','tr','bl','br']; ORT=np.array([R['orig'][k][:2] for k in K],np.float32)
def A_enh2orig(i):
    """affine (2x3) mapping enhanced pixel coords -> original active-area coords resized to 958x716 (O958)"""
    E=np.array([R['enh'][str(i)][k][:2] for k in K],np.float32); s=np.array([R['enh'][str(i)][k][2] for k in K])
    A,_=cv2.estimateAffinePartial2D(E,ORT)   # similarity
    return A, s.min()
def apply(A,xy): xy=np.atleast_2d(xy); return xy@A[:,:2].T+A[:,2]
