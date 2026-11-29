import os; os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from multiprocessing import Pool
from res import st, NU
from stripmap import strip_scores
X0 = list(range(0, 945, 16)); LAGS = list(range(1, 260))
def job(t):
    a = st(t); out = []
    for L in LAGS:
        if t + L >= NU: out.append(np.nan); continue
        S = strip_scores(a, st(t+L), 16, X0)
        z = (S.max(1) - np.median(S, 1)) / (1.4826*np.median(np.abs(S - np.median(S,1)[:,None]),1))
        out.append(float(np.mean(z > 6.5)))
    return out
if __name__ == '__main__':
    T = list(range(500, 1400, 15))
    with Pool(8) as p: R = np.array(p.map(job, T))
    np.save('../data/lagscan.npy', R)
    m = np.nanmean(R, 0); base = np.nanmedian(m[8:])
    print('baseline frac', base)
    for i in np.argsort(-m)[:30]: print(LAGS[i], round(m[i], 4))
