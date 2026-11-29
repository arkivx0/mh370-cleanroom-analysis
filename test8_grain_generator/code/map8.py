"""8-px strip map for lags 32,64,96,128 over all unique frames; stores best target x and robust z per strip."""
import os; os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from multiprocessing import Pool
from res import st, NU
from stripmap import strip_scores
X0 = list(range(0, 953, 8)); LAGS = [32, 64, 96, 128, 29, 61]
def job(t):
    a = st(t); out = np.full((len(LAGS), len(X0), 3), np.nan, np.float32)
    for i, L in enumerate(LAGS):
        if t + L >= NU: continue
        S = strip_scores(a, st(t+L), 8, X0)
        med = np.median(S, 1); mad = 1.4826*np.median(np.abs(S - med[:,None]), 1)
        out[i, :, 0] = S.argmax(1); out[i, :, 1] = S.max(1); out[i, :, 2] = (S.max(1) - med) / mad
    return out
if __name__ == '__main__':
    T = list(range(0, NU - 32))
    with Pool(8) as p: R = np.stack(p.map(job, T, chunksize=8))
    np.savez_compressed('../data/map8.npz', R=R, T=T, LAGS=LAGS, X0=X0); print('done', R.shape)
