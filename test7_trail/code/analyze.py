"""Analysis + plots for test 7 (see README)."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = json.load(open('../trail.json')); S = np.array(D['S']); R = D['rows']
t = np.array([r['t'] for r in R]); A = np.array([r['a'] for r in R], float); Dd = np.array([r['d'] for r in R], float); OD = np.array([r['od'] for r in R], float)
res = {}
# --- advection
pairs = [r['adv'] for r in R if r['adv'] and r['adv']['dn'] == 4]
cc = np.array([p['cc'] for p in pairs]); exp = -np.array([p['exp_shift_px'] for p in pairs])   # forward motion -> trail recedes (+s)
shifts_px = 2 * np.arange(-20, 21)
mcc = np.nanmean(cc, 0); res['advection'] = dict(n_pairs=len(pairs), peak_shift_px=float(shifts_px[np.argmax(mcc)]), cc_at_0=float(mcc[20]),
    cc_peak=float(mcc.max()), expected_airfixed_shift_px_median=float(np.median(exp)), expected_iqr=[float(np.percentile(exp, 25)), float(np.percentile(exp, 75))])
per = shifts_px[np.argmax(cc, 1)]; res['advection']['per_pair_peak_px_median'] = float(np.median(per)); res['advection']['frac_pairs_peak_at_0'] = float(np.mean(per == 0))
# --- orb proximity vs displacement / dip
loc = A / np.array([np.nanmedian(A[:, max(0, i-8):i+9], 1) for i in range(len(S))]).T   # amplitude relative to neighbours in same frame
ok = np.isfinite(Dd) & np.isfinite(loc)
near = ok & (OD < 8); far = ok & (OD > 40)
res['orb_near_stations'] = int(near.sum()); res['far_stations'] = int(far.sum())
res['abs_disp_near_median'] = float(np.median(np.abs(Dd[near]))); res['abs_disp_far_median'] = float(np.median(np.abs(Dd[far])))
res['dip_near_median'] = float(np.median(loc[near])); res['dip_far_median'] = float(np.median(loc[far]))
# lagged: stations an orb touched k frames earlier (same station index and advected by the median shift)
adv_samples = int(round(res['advection']['expected_airfixed_shift_px_median'] / 2))
lag = {}
for k in range(1, 6):
    m_same, m_adv = [], []
    for i in range(k, len(R)):
        hit = np.where(OD[i-k] < 8)[0]
        for j in hit:
            if np.isfinite(Dd[i, j]): m_same.append(abs(Dd[i, j]))
            jj = j + k * adv_samples
            if 0 <= jj < len(S) and np.isfinite(Dd[i, jj]): m_adv.append(abs(Dd[i, jj]))
    lag[k] = dict(same_station=float(np.median(m_same)) if m_same else None, advected=float(np.median(m_adv)) if m_adv else None, n=len(m_same))
res['lagged_abs_disp'] = lag
# permutation: shuffle frames of orb-distance map
rng = np.random.default_rng(0); null = []
for _ in range(500):
    p = rng.permutation(len(R)); nr = ok & (OD[p] < 8); null.append(np.median(np.abs(Dd[nr])) if nr.sum() else np.nan)
res['perm_null_abs_disp_near'] = dict(median=float(np.nanmedian(null)), p95=float(np.nanpercentile(null, 95)), p_value_ge=float(np.mean(np.array(null) >= res['abs_disp_near_median'])))
nulld = []
for _ in range(500):
    p = rng.permutation(len(R)); nr = ok & (OD[p] < 8); nulld.append(np.median(loc[nr]) if nr.sum() else np.nan)
res['perm_null_dip_near'] = dict(median=float(np.nanmedian(nulld)), p05=float(np.nanpercentile(nulld, 5)), p_value_le=float(np.mean(np.array(nulld) <= res['dip_near_median'])))
# whole-trail wobble: per-frame mean ridge offset 30-150 px vs time, and its frame-to-frame jumps
C = np.array([r['c'] for r in R], float); band = (S >= 30) & (S <= 150)
cm = np.nanmean(C[:, band], 1); res['trail_mean_offset_frame_to_frame_sd_px'] = float(np.nanstd(np.diff(cm)))
res['residual_disp_sd_px'] = float(np.nanstd(Dd[ok]))
json.dump(res, open('../results.json', 'w'), indent=1); print(json.dumps(res, indent=1))
# --- plots
fig, ax = plt.subplots(1, 3, figsize=(17, 6))
im = ax[0].imshow(loc.T, aspect='auto', origin='lower', extent=[t[0], t[-1], S[0], S[-1]], cmap='gray', vmin=0.4, vmax=1.4)
yy, xx = np.nonzero(OD.T < 8); ax[0].scatter(t[xx], S[yy], s=3, c='red', label='orb within 8 px of trail station')
ax[0].set_xlabel('time (s)'); ax[0].set_ylabel('distance behind plane (px, unsqueezed)'); ax[0].set_title('Trail brightness (rel. to neighbours) vs time\nair-fixed features would drift up as diagonal streaks'); ax[0].legend(loc='upper right', fontsize=7)
ax[1].plot(shifts_px, mcc, 'k-'); ax[1].axvline(np.median(exp), color='r', ls='--', label=f'expected if fixed to air ({np.median(exp):.1f} px)'); ax[1].axvline(0, color='b', ls=':', label='expected if attached to plane (0)')
ax[1].set_xlabel('along-trail shift between consecutive pictures (px)'); ax[1].set_ylabel('mean correlation'); ax[1].legend(fontsize=8); ax[1].set_title('Does the trail texture recede from the plane?')
bins = np.array([0, 4, 8, 12, 16, 24, 32, 48, 64, 100, 200]); mids = []; vals = []; dips = []
for lo, hi in zip(bins[:-1], bins[1:]):
    m = ok & (OD >= lo) & (OD < hi)
    if m.sum() > 20: mids.append((lo + hi) / 2); vals.append(np.median(np.abs(Dd[m]))); dips.append(np.median(loc[m]))
ax[2].plot(mids, vals, 'o-', label='|ridge displacement| (px)'); ax2 = ax[2].twinx(); ax2.plot(mids, dips, 's--', color='orange', label='brightness ratio'); ax[2].set_xscale('log')
ax[2].set_xlabel('distance from nearest orb (px)'); ax[2].set_ylabel('median |displacement| px'); ax2.set_ylabel('median brightness ratio'); ax[2].set_title('Trail disturbance vs orb distance'); ax[2].legend(loc='upper left', fontsize=8); ax2.legend(loc='upper right', fontsize=8)
plt.tight_layout(); plt.savefig('../plots/trail_vs_orbs.png', dpi=100)
