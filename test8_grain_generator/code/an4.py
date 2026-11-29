"""Hit counts, 16-px quantization, and stability of the lag-64 map over time (from map8.npz)."""
import numpy as np, json
d = np.load('../data/map8.npz'); R = d['R']; LAGS = list(d['LAGS']); X0 = np.array(d['X0'])
z = np.nan_to_num(R[..., 1], nan=0); z[np.abs(np.nan_to_num(R[...,2],nan=0))>1e3]=0
dx = R[..., 0] - X0[None, None, :]
thr = np.percentile(z[:, 4:6][z[:, 4:6] > 0], 99.95); out = {'threshold_score': float(thr), 'by_lag': {}, 'stability': {}}
for i, L in enumerate(LAGS):
    h = z[:, i] > thr
    out['by_lag'][int(L)] = dict(hits=int(h.sum()), frac_dx_mult16=float(np.mean((dx[:, i][h] % 16) == 0)), frac_dx0=float(np.mean(dx[:, i][h] == 0)))
for i, L in [(0, 32), (1, 64)]:
    H = z[:, i] > thr; D = dx[:, i]
    for k in [1, 2, 8, 16, 32, 48, 63, 64, 65]:
        both = H[:-k] & H[k:]; same = (D[:-k] == D[k:]) & both
        out['stability'][f'lag{L}_k{k}'] = dict(common=int(both.sum()), same_dx=float(same.sum()/max(both.sum(),1)))
print(json.dumps(out, indent=1)); json.dump(out, open('../data/hits_stability.json', 'w'), indent=1)
