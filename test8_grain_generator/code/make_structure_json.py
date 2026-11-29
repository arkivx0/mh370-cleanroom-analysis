"""Collect the measured noise structure of the drone clip into data/noise_structure.json."""
import numpy as np, json
from collections import Counter
d = np.load('../data/map32_0_1979.npz'); R = d['R']; DYS = list(d['DYS']); X0 = d['X0']; s = R[..., 1]
null = s[:, 2:]; k0 = DYS.index(0)
dy = {}
for k, v in enumerate(DYS):
    thr = np.nanpercentile(null[:, :, k], 99.9)
    dy[int(v)] = dict(lag32=int(np.nansum(s[:, 0, k] > thr)), lag64=int(np.nansum(s[:, 1, k] > thr)), null_mean_per_lag=float(np.nansum(null[:, :, k] > thr) / 4))
thr = np.nanpercentile(null[:, :, k0], 99.9); q = {}
for i, L in [(0, 32), (1, 64)]:
    tt, jj = np.where(s[:, i, k0] > thr); dx = (R[tt, i, k0, jj, 0] - X0[jj]).astype(int)
    q[L] = dict(n=int(len(dx)), frac_dx_multiple_of_16=float(np.mean(dx % 16 == 0)), frac_dx_zero=float(np.mean(dx == 0)),
                hits_per_100_unique_frames=np.histogram(tt, bins=range(0, 2001, 100))[0].tolist())
L = np.load('../data/lagscan.npy'); m = np.nanmean(L, 0)
m8 = np.load('../data/map8.npz'); R8 = m8['R']; X8 = np.array(m8['X0']); s8 = np.nan_to_num(R8[..., 1], nan=0); xb = R8[..., 0]
wins = {}
for lo, hi in [(440, 500), (560, 620), (700, 760), (800, 860), (889, 923), (925, 987), (1180, 1240), (1260, 1320)]:
    mm = {}
    for j, x in enumerate(X8):
        v = [int(round(xb[t, 1, j])) for t in range(lo, hi) if s8[t, 1, j] > 0.30]
        if len(v) >= 3:
            c = Counter(v).most_common(1)[0]
            if c[1] >= 3: mm[int(x)] = int(c[0] - x)
    wins[f'{lo}-{hi}'] = mm
out = dict(
    clip='ny_h265-lossless-uav-capture-regicide-anon.mp4 (active area 960x720 at x=160), 3282 frames -> 2045 unique (held frames collapsed)',
    residual='Y minus Gaussian(1.5), minus per-pixel median of residuals of unique frames t-3..t+3; scene-edge/saturated pixels zeroed',
    cycle=dict(description='fraction of 16-px full-height strips with a strong sideways match (z>6.5), mean over 60 start frames 500-1400',
               baseline_median=float(np.nanmedian(m[8:])), by_lag={int(k): float(m[k-1]) for k in (32, 64, 96, 128, 160, 192, 224, 256)},
               main_period_unique_frames=64, note='64, 128, 192, 256 strongest (~4.5x baseline); 32 and 96 weaker (~1.8x); no other lag stands out'),
    vertical_offset_scan=dy, horizontal_shift_quantization=q,
    lag64_map_stability=json.load(open('../data/hits_stability.json'))['stability'],
    lag64_consensus_maps_dx_by_strip_x=wins,
    segment_structure='Columns move as whole-height segments 32 or 48 px wide (2-3 units of 16 px); shifts are exact multiples of 16 px (sub-pixel profile peaks are 1 px sharp at the 16-px multiples). Between epochs the lag-64 map is often an involution: segments swap pairwise (+/-48), or reverse order within groups of 4 segments (~176 px) or 16 segments (~700 px).',
    chroma=json.load(open('../data/chroma_check.json')),
    grain_size='matched-strip correlation drops to ~0.5 of peak at +/-1 px: grain correlation length ~1 px at 960x720 after two codec generations',
)
json.dump(out, open('../data/noise_structure.json', 'w'), indent=1); print('ok', list(out))
