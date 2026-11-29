import numpy as np
d = np.load('../data/map32_0_1979.npz'); R = d['R']; T = d['T']; DYS = list(d['DYS']); X0 = d['X0']
k0 = DYS.index(0); x = R[:, :, k0, :, 0]; s = R[:, :, k0, :, 1]
thr = np.nanpercentile(s[:, 2:], 99.9)
for i, L in [(0, 32), (1, 64)]:
    print('=== lag', L)
    for t in range(880, 1000, 3):
        hit = np.where(s[t, i] > thr)[0]
        if len(hit) < 3: continue
        print(t, ' '.join(f'{X0[j]}->{int(x[t,i,j])}' for j in hit))
