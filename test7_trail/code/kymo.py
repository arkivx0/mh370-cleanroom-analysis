"""Kymograph of trail contrast (mean over |q|<=4 minus mean over 8<=|q|<=16) vs distance behind the plane and time,
plus 1-D shift analysis of the contrast profile between consecutive pictures (background texture largely cancels)."""
import json, numpy as np, cv2, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from load import load
V = load(); T = json.load(open('../track.json')); R = json.load(open('../trail.json'))['rows']
S = np.arange(0, 301, 1.0); Q = np.arange(-20, 20.5, 1.0); qa = np.abs(Q)
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def strip(f, P, u):
    nrm = np.array([-u[1], u[0]]); X = P[0] + S[:, None]*u[0] + Q[None, :]*nrm[0]; Y = P[1] + S[:, None]*u[1] + Q[None, :]*nrm[1]
    return cv2.remap(f, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.nan)
K = []; tt = []; orbmarks = []
for k, rec in enumerate(T):
    u = np.array(R[k]['u']); P = np.array(rec['plane']); st = strip(frame(rec['n']), P, u)
    c = np.nanmean(st[:, qa <= 4], 1) - np.nanmean(st[:, (qa >= 8) & (qa <= 16)], 1); K.append(c); tt.append(rec['t'])
    nrm = np.array([-u[1], u[0]])
    for o in rec['orbs']:
        v = np.array(o[:2]) - P; s = v @ u; q = v @ nrm
        if 0 <= s <= 300 and abs(q) <= 10: orbmarks.append((rec['t'], s))
K = np.array(K); tt = np.array(tt)
# 1-D shift between consecutive pictures of the contrast profile, s in 60..220
SH = np.arange(-20, 41); curves = []; peaks = []
for k in range(1, len(T)):
    if T[k]['n'] - T[k-1]['n'] != 4: continue
    a = K[k-1]; b = K[k]; ib = np.arange(60, 221)
    if np.isnan(a[40:240]).any() or np.isnan(b[40:240]).any(): continue
    ha = a - cv2.GaussianBlur(a.reshape(1, -1), (0, 0), 8).ravel(); hb = b - cv2.GaussianBlur(b.reshape(1, -1), (0, 0), 8).ravel()
    cc = []
    for sh in SH:
        x = ha[ib - sh]; y = hb[ib]; x = x - x.mean(); y = y - y.mean(); cc.append(float((x*y).sum() / (np.sqrt((x*x).sum()*(y*y).sum()) + 1e-9)))
    curves.append(cc); peaks.append(int(SH[np.argmax(cc)]))
m = np.mean(curves, 0); peaks = np.array(peaks)
res = dict(n_pairs=len(curves), mean_curve_peak_px=int(SH[np.argmax(m)]), corr_at_0=float(m[SH == 0][0]), peak_corr=float(m.max()),
           per_pair_peak_median=float(np.median(peaks)), frac_within_2px_of_0=float(np.mean(np.abs(peaks) <= 2)), frac_9_to_17px=float(np.mean((peaks >= 9) & (peaks <= 17))))
# trail visible length: distance at which contrast falls below 25% of its value at s=40..60
L = []
for c in K:
    if np.isnan(c[40:280]).any(): continue
    ref = np.nanmean(c[40:61]); below = np.where(c[60:] < 0.25 * ref)[0]; L.append(60 + below[0] if len(below) else 300)
res['visible_length_px'] = dict(median=float(np.median(L)), iqr=[float(np.percentile(L, 25)), float(np.percentile(L, 75))])
# gap between plane centre and start of trail (contrast exceeds 50% of max within 0..80)
json.dump(res, open('../kymo.json', 'w'), indent=1); print(json.dumps(res, indent=1))
fig, ax = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw=dict(width_ratios=[2.2, 1]))
ax[0].imshow(K.T, aspect='auto', origin='lower', extent=[tt[0], tt[-1], S[0], S[-1]], cmap='magma', vmin=-5, vmax=np.nanpercentile(K, 98))
if orbmarks: om = np.array(orbmarks); ax[0].scatter(om[:, 0], om[:, 1], s=6, c='cyan', label='orb within 10 px of trail axis')
for t0 in np.arange(12, 34, 4): ax[0].plot([t0, t0 + 2], [100, 100 + 2 * 6 * 13.3], 'w--', lw=0.8)
ax[0].set_xlabel('time (s)'); ax[0].set_ylabel('distance behind plane centre (px, unsqueezed)'); ax[0].legend(loc='upper left', fontsize=8)
ax[0].set_title('Trail contrast kymograph. Air-fixed features would slope like the white dashes (~80 px/s);\nfeatures fixed to the plane run horizontally')
ax[1].plot(SH, m, 'k'); ax[1].axvline(0, color='b', ls=':', label='attached (0)'); ax[1].axvline(13.3, color='r', ls='--', label='air-fixed (~13 px)')
ax[1].set_xlabel('shift between consecutive pictures (px)'); ax[1].set_ylabel('mean corr. of trail-contrast profile'); ax[1].legend(fontsize=8); ax[1].set_title(f'{len(curves)} pairs')
plt.tight_layout(); plt.savefig('../plots/trail_kymograph.png', dpi=100)
