"""Full strip map: for unique frames t, lag L in {32, 64, null lags 29, 35, 61, 67}, dy in -32..32 step 8 (plus ±1..4 subset),
16-px-wide full-height strips at x0 stride 8 of residual(t) vs every x in residual(t+L). Saves best x and score."""
import os
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np, sys
from multiprocessing import Pool
from res import st, NU
from stripmap import strip_scores
WS = 16; X0 = list(range(0, 960 - WS + 1, 8))
LAGS = [32, 64, 29, 35, 61, 67]
DYS = [-32, -24, -16, -8, -2, 0, 2, 8, 16, 24, 32]
def job(t):
    a = st(t); out = np.zeros((len(LAGS), len(DYS), len(X0), 2), np.float32)
    for i, L in enumerate(LAGS):
        if t + L >= NU: out[i] = np.nan; continue
        b = st(t + L)
        for k, dy in enumerate(DYS):
            S = strip_scores(a, b, WS, X0, dy)
            out[i, k, :, 0] = S.argmax(1); out[i, k, :, 1] = S.max(1)
    return out
if __name__ == '__main__':
    T = list(range(int(sys.argv[1]), int(sys.argv[2])))
    with Pool(8) as p: R = np.stack(p.map(job, T, chunksize=4))
    np.savez_compressed(f'../data/map32_{T[0]}_{T[-1]}.npz', R=R, T=T, LAGS=LAGS, DYS=DYS, X0=X0)
    print('done', R.shape)
