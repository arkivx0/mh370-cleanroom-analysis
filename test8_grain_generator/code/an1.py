import numpy as np
d = np.load('../data/map32_0_1979.npz'); R = d['R']; T = d['T']; LAGS = list(d['LAGS']); DYS = list(d['DYS']); X0 = d['X0']
x = R[..., 0]; s = R[..., 1]   # T, lag, dy, strip
null = s[:, [2,3,4,5]]
for k, dy in enumerate(DYS):
    thr = np.nanpercentile(null[:, :, k], 99.9)
    line = f'dy={dy:+3d} thr={thr:.3f} '
    for i, L in enumerate(LAGS):
        v = s[:, i, k]; hit = v > thr
        line += f' L{L}:{np.nansum(hit):5d}'
    print(line)
# focus dy=0
k0 = DYS.index(0); thr = np.nanpercentile(null[:, :, k0], 99.9)
for i, L in enumerate(LAGS[:2]):
    hit = s[:, i, k0] > thr; tt, jj = np.where(hit)
    dx = (x[tt, i, k0, jj] - X0[jj]).astype(int)
    print('L', L, 'hits', hit.sum(), 'dx mod 8', np.bincount(dx % 8, minlength=8), 'mod16', np.bincount(dx % 16, minlength=16), 'dx==0', (dx==0).sum())
    print('  hits per 100 unique frames:', np.histogram(T[tt], bins=range(0, 2001, 100))[0])
    print('  x0 of hits mod 16:', np.bincount(X0[jj] % 16, minlength=16))
