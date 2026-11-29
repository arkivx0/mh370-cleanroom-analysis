import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load('../data/map8.npz'); R = d['R']; T = np.array(d['T']); LAGS = list(d['LAGS']); X0 = np.array(d['X0'])
s = np.nan_to_num(R[..., 1], nan=0); s[np.abs(np.nan_to_num(R[...,2],nan=0))>1e3]=0; dx = R[..., 0] - X0[None, None, :]
thr = np.percentile(s[:, 4:6][s[:, 4:6] > 0], 99.95)
fig, ax = plt.subplots(3, 1, figsize=(16, 12), sharex=True)
for a, (i, L) in zip(ax, [(0, 32), (1, 64), (4, 29)]):
    h = s[:, i] > thr; tt, jj = np.where(h)
    sc = a.scatter(T[tt], X0[jj], c=dx[tt, i, jj], cmap='twilight', vmin=-960, vmax=960, s=6)
    a.set_ylabel(f'strip x (px)\nlag {L}'); a.set_title(f'lag {L}{" (control, not a cycle lag)" if L == 29 else ""}: 8-px strips whose noise reappears {L} unique frames later (score > null 99.95% = {thr:.2f}); colour = sideways shift; n={h.sum()}')
    for e in range(0, 2050, 64): a.axvline(e, color='0.85', lw=0.5, zorder=0)
plt.colorbar(sc, ax=ax, label='shift dx (px)'); ax[-1].set_xlabel('unique frame t (held/duplicate frames removed)')
plt.savefig('../plots/strip_map_kymograph.png', dpi=110, bbox_inches='tight')
