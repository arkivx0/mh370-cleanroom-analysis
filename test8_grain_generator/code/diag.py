import numpy as np
from res import wst
from stripmap import strip_scores
x0s = list(range(0, 945, 16)); prof = np.zeros(720); dxs = []
for t in [200, 500, 800, 1100]:
    a, b = wst(t), wst(t+29)
    S = strip_scores(a, b, 16, x0s); j = S.argmax(1)
    for i, x0 in enumerate(x0s):
        p = (a[:, x0:x0+16] * b[:, j[i]:j[i]+16]).sum(1); prof += p; dxs.append(j[i]-x0)
prof /= np.abs(prof).sum()
print('row-energy share of top 5% rows', np.sort(np.abs(prof))[::-1][:36].sum())
top = np.argsort(-prof)[:30]; print(sorted(top.tolist()))
print('row index mod 16 hist of top 60', np.bincount(np.argsort(-prof)[:60] % 16, minlength=16))
dxs = np.array(dxs); print('dx mod 16', np.bincount(dxs % 16, minlength=16))
# column variance profile
v = np.mean([ (wst(t)**2).mean(0) for t in range(100,1900,200)], 0); print('col var mod 16', np.round([v[k::16].mean() for k in range(16)],3))
v = np.mean([ (wst(t)**2).mean(1) for t in range(100,1900,200)], 0); print('row var mod 16', np.round([v[k::16].mean() for k in range(16)],3))
