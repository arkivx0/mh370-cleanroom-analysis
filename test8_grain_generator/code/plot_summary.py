import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 2, figsize=(15, 10))
# (a) lag scan
L = np.load('../data/lagscan.npy'); m = np.nanmean(L, 0); lags = np.arange(1, 260)
a = ax[0, 0]; a.plot(lags, m, lw=1); a.axhline(np.nanmedian(m[8:]), color='0.6', ls='--', label='median (lags 9-259)')
for k in (32, 64, 96, 128, 192, 256): a.annotate(str(k), (k, m[k-1]), textcoords='offset points', xytext=(0, 5), ha='center', fontsize=8)
a.set_xlabel('lag (unique frames)'); a.set_ylabel('fraction of 16-px strips with a strong match (z>6.5)'); a.set_title('(a) Where the noise repeats: 64-frame cycle (and multiples), weaker at 32/96'); a.legend()
# (b) dy scan
d = np.load('../data/map32_0_1979.npz'); R = d['R']; DYS = list(d['DYS']); s = R[..., 1]
null = s[:, 2:]; hits = {L_: [] for L_ in ('32', '64', 'null(29,35,61,67)/4')}
for k, dy in enumerate(DYS):
    thr = np.nanpercentile(null[:, :, k], 99.9)
    hits['32'].append(np.nansum(s[:, 0, k] > thr)); hits['64'].append(np.nansum(s[:, 1, k] > thr)); hits['null(29,35,61,67)/4'].append(np.nansum(null[:, :, k] > thr) / 4)
a = ax[0, 1]; w = 0.27; xx = np.arange(len(DYS))
for i, (k, v) in enumerate(hits.items()): a.bar(xx + (i - 1) * w, v, w, label=f'lag {k}')
a.set_xticks(xx); a.set_xticklabels(DYS); a.set_xlabel('vertical offset dy tested (px)'); a.set_ylabel('strong strip matches (> null 99.9%)')
a.set_title('(b) Matches only at dy = 0: whole columns move sideways, never up/down'); a.legend()
# (c) dx mod 16
X0 = d['X0']; k0 = DYS.index(0); thr = np.nanpercentile(null[:, :, k0], 99.9)
a = ax[1, 0]
for i, lab in [(0, 'lag 32'), (1, 'lag 64')]:
    tt, jj = np.where(s[:, i, k0] > thr); dx = (R[tt, i, k0, jj, 0] - X0[jj]).astype(int)
    a.plot(np.arange(16), np.bincount(dx % 16, minlength=16) / len(dx), 'o-', label=f'{lab} (n={len(dx)}, dx=0 only {np.mean(dx==0):.1%})')
a.set_xlabel('sideways shift dx mod 16 (px)'); a.set_ylabel('fraction of strong matches'); a.set_title('(c) Sideways shifts are whole multiples of 16 px'); a.legend()
# (d) one epoch's map
pairs = {16: 640, 24: 640, 32: 640, 40: 640, 56: 560, 64: 560, 104: 464, 112: 464, 120: 464, 128: 464, 144: 384, 152: 384, 160: 384, 168: 384, 192: 304, 200: 304, 208: 304, 232: 208, 240: 208, 248: 208, 256: 208, 280: 128, 288: 128, 312: 48, 320: 48, 328: 48, 336: 48, 344: 48}
a = ax[1, 1]
for x, sh in pairs.items():
    for sgn in (1, -1):
        x0 = x if sgn == 1 else x + sh
        a.annotate('', xy=(x0 + sgn * sh + 4, 0), xytext=(x0 + 4, 1), arrowprops=dict(arrowstyle='->', color='C0' if sgn == 1 else 'C3', lw=0.8, alpha=.7))
a.set_xlim(0, 720); a.set_ylim(-0.1, 1.1); a.set_yticks([0, 1]); a.set_yticklabels(['frame t+64', 'frame t']); a.set_xlabel('x (px)')
a.set_title('(d) Unique frames 925-987, lag 64: column segments (32-48 px) swap\nin mirror order around x~350 (blue: left->right, red: right->left)')
plt.tight_layout(); plt.savefig('../plots/structure_summary.png', dpi=110)
