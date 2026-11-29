import numpy as np
from res import st, wst, ist
from stripmap import strip_scores
x0s = list(range(0, 945, 16))
for L in [32, 29]:
    res = {}
    for dy in [-16,-8,-4,-2,-1,0,1,2,4,8,16]:
        v = []
        for t in [200, 500, 800, 1100, 1400, 1700]:
            S = strip_scores(ist(t), ist(t+L), 16, x0s, dy)
            v.append(S.max(1).mean())
        res[dy] = round(float(np.mean(v)), 4)
    print(L, res)
