"""Figures + summary tables from saved results (no new measurements except the test-2 pair visual)."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, cv2
from common import OUT, PLOTS, planes
T1 = f'{OUT}/test1v2'
def peak(tag, key='S_strip_max'):
    z = np.load(f'{T1}/{tag}.npz'); X = z[key]; pk = np.full_like(X, np.nan)
    for L in range(64):
        nb = [j for j in range(max(0, L-3), min(64, L+4)) if j != L]; pk[:, L] = X[:, L] - np.nanmedian(X[:, nb], 1)
    m = np.nanmean(pk, 0); se = np.nanstd(pk, 0) / np.sqrt(np.isfinite(pk).sum(0)); return m / se
def quant(tag):
    z = np.load(f'{T1}/{tag}.npz'); K = len(z['t1s'])
    nullv = np.concatenate([json.loads(s) for s in z['svnull'] if s != '[]']); thr = np.percentile(nullv, 99.9)
    q = np.zeros(64); tot = np.zeros(64)
    for i, (d, v) in enumerate(zip(z['dx'], z['sv'])):
        L = i % 64; d = np.array(json.loads(d)); v = np.array(json.loads(v))
        if len(v): sel = v > thr; tot[L] += sel.sum(); q[L] += (sel & (d % 16 == 0) & (d != 0)).sum()
    return q / K, tot / K
sets = [('drone_Y_w16_st', 'MH370 drone (Y)'), ('drone_Cb_w8_st', 'MH370 drone (Cb)'), ('sat_left_Y_w16_st', 'MH370 satellite (Y)'),
        ('ctrl_flir_airshow_2012_Y_w16_st', 'control: FLIR airshow 2012'), ('ctrl_flir_flight_2016_Y_w16_st', 'control: FLIR flight 2016'),
        ('ctrl_bluesky_2014_Y_w16_st', 'control: blue sky 2014'), ('synth_loop32_A4_Y_w16_st', 'calibration: injected 32-loop shuffled grain'),
        ('synth_fresh_A4_Y_w16_st', 'calibration: injected fresh grain')]
L = np.arange(1, 65)
fig, axs = plt.subplots(len(sets), 1, figsize=(11, 15), sharex=True)
summary = {}
for ax, (tag, lab) in zip(axs, sets):
    t = peak(tag); summary[tag] = {'t_lag32': float(t[31]), 't_lag64': float(t[63]), 'top5_lags_excl_1to8': [int(x) for x in (np.argsort(-np.nan_to_num(t[8:]))[:5] + 9)]}
    c = ['crimson' if l in (32, 64) else 'gray' for l in L]; ax.bar(L, np.nan_to_num(t), color=c); ax.axhline(0, color='k', lw=0.5)
    ax.set_ylabel('t'); ax.set_title(f'{lab}: strip-match peak score vs lag (red = 32, 64)', fontsize=9); ax.axvspan(0.5, 8.5, color='y', alpha=0.15)
axs[-1].set_xlabel('lag (unique frames). Yellow band = lags 1-8, dominated by codec/temporal-filter structure')
plt.tight_layout(); plt.savefig(f'{PLOTS}/test1_lag_peaks.png', dpi=110); plt.close()
fig, ax = plt.subplots(figsize=(11, 4))
for tag, lab, col in [('drone_Y_w16_st', 'MH370 drone', 'crimson'), ('ctrl_flir_flight_2016_Y_w16_st', 'control FLIR 2016', 'gray'),
                      ('ctrl_flir_airshow_2012_Y_w16_st', 'control FLIR 2012', 'silver'), ('synth_loop32_A4_Y_w16_st', 'injected 32-loop', 'royalblue'), ('synth_fresh_A4_Y_w16_st', 'injected fresh', 'skyblue')]:
    q, tot = quant(tag); ax.plot(L, q, '-o', ms=3, label=lab, color=col); summary.setdefault(tag, {}).update(quant_per_pair_L32=float(q[31]), quant_per_pair_L64=float(q[63]), quant_median_L9_64=float(np.median(q[8:])))
ax.set_xlabel('lag (unique frames)'); ax.set_ylabel('strong strip matches per frame pair\nwith shift = nonzero multiple of 16 px'); ax.legend(fontsize=8); ax.set_title('Test 1: strips that reappear displaced by whole 16-px strip widths')
plt.tight_layout(); plt.savefig(f'{PLOTS}/test1_strip_shift_quantization.png', dpi=110); plt.close()
# test 2 visual
r = json.load(open(f'{OUT}/test2/test2b_results.json'))
m, P = planes('drone'); Y = P['Y']; a, b = 1083, 1132
best = [x for x in r['disputed'] if x['a'] == a and x['b'] == b][0]
fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
for g, col in [('adjacent', 'gray'), ('random_2s', 'k'), ('disputed', 'crimson')]:
    v = np.array([x['tm_score'] for x in r[g]]); axs[0].hist(v[v > 0.95], bins=40, alpha=0.5, color=col, label=f'{g} (n={len(v)})', density=True)
axs[0].axvline(best['tm_score'], color='crimson', ls='--'); axs[0].set_xlabel('plane template-match score after best scale+shift'); axs[0].legend(fontsize=7)
axs[0].set_title(f"frame {a} ({a/24:.2f}s) vs {b} ({b/24:.2f}s): score {best['tm_score']:.4f} at scale {best['scale']:.2f}", fontsize=8)
A = Y[a]; B = Y[b]; axs[1].imshow(np.hstack([A, B]), cmap='gray'); axs[1].set_title('left: 00:45.13   right: 00:47.17', fontsize=8); axs[1].axis('off')
plt.tight_layout(); plt.savefig(f'{PLOTS}/test2_pair_match.png', dpi=110); plt.close()
# test 3 bars
fig, axs = plt.subplots(1, 3, figsize=(12, 3.5))
for ax, (clip, lab) in zip(axs, [('sat_left', 'MH370 satellite'), ('synth_track_framegrain', 'calib: grain fixed to frame'), ('synth_track_layergrain', 'calib: grain on plane layer')]):
    rows = json.load(open(f'{OUT}/test3/{clip}.json'))['rows']; x = np.arange(3); wd = 0.25
    for k, (al, col) in enumerate([('fixed', 'gray'), ('bg', 'tan'), ('plane', 'crimson')]):
        ax.bar(x + (k-1)*wd, [np.nanmean([q[f'{reg}_{al}'] for q in rows]) for reg in ('body', 'ring', 'far')], wd, color=col, label=al)
    ax.set_xticks(x, ['plane body*', 'ring 10-36px', 'far']); ax.set_title(lab, fontsize=9); ax.legend(fontsize=7)
axs[0].set_ylabel('residual NCC, frame t vs t+L (L=1-4)')
fig.text(0.01, 0.01, '*body includes plane structure, so plane-aligned is high in every case', fontsize=7)
plt.tight_layout(); plt.savefig(f'{PLOTS}/test3_alignment.png', dpi=110); plt.close()
json.dump(summary, open(f'{OUT}/summary_test1.json', 'w'), indent=1); print(json.dumps(summary, indent=1))
