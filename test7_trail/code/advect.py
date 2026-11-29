"""Advection test. In the plane-centred, trail-aligned frame, compare consecutive unique pictures (1/6 s apart).
For each along-trail shift (px), correlate the high-passed texture of picture k (shifted) with picture k+1.
Regions: TRAIL (|q|<=4 px, s=50..200 behind the plane) and CONTROL background bands parallel to the trail (|q| in 25..45 px).
A contrail fixed in the air recedes from the plane at the plane's airspeed, like the background does (expected shift ~ plane motion
relative to background); a layer attached to the plane shows peak at 0."""
import json, numpy as np, cv2, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from load import load
V = load(); T = json.load(open('../track.json')); R = json.load(open('../trail.json'))['rows']
S = np.arange(20, 241, 1.0); Q = np.arange(-45, 45.5, 1.0); SH = np.arange(-20, 41)
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def strip(f, P, u):
    nrm = np.array([-u[1], u[0]]); X = P[0] + S[:, None]*u[0] + Q[None, :]*nrm[0]; Y = P[1] + S[:, None]*u[1] + Q[None, :]*nrm[1]
    return cv2.remap(f, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.nan)
def hp(a): b = np.nan_to_num(a, nan=np.nanmean(a)); return b - cv2.GaussianBlur(b, (0, 0), 4)
qa = np.abs(Q); TR = qa <= 4; CT = (qa >= 25) & (qa <= 45); s0 = (S >= 50) & (S <= 200)
curves = {'trail': [], 'control': []}; exp = []; per = {'trail': [], 'control': []}
for k in range(1, len(T)):
    a, b = T[k-1], T[k]
    if b['n'] - a['n'] != 4 or b['bg'] is None: continue
    u = np.array(R[k]['u']); u0 = np.array(R[k-1]['u'])
    if np.degrees(np.arccos(np.clip(u @ u0, -1, 1))) > 4: continue           # skip pairs where the trail direction estimate jumped
    fa, fb = frame(a['n']), frame(b['n'])
    A = strip(fa, np.array(a['plane']), u); B = strip(fb, np.array(b['plane']), u)   # same axis for both pictures
    if np.isnan(A).mean() > 0.2 or np.isnan(B).mean() > 0.2: continue
    Ah, Bh = hp(A), hp(B)
    rel = np.array(b['plane']) - np.array(a['plane']) - np.array(b['bg'][:2]); exp.append(float(rel @ (-u)))
    for name, cols in (('trail', TR), ('control', CT)):
        cc = []
        for sh in SH:   # picture b at s matches picture a at s - sh
            ib = np.where(s0)[0]; ia = ib - sh
            okk = (ia >= 0) & (ia < len(S)); x = Ah[ia[okk]][:, cols].ravel(); y = Bh[ib[okk]][:, cols].ravel()
            x = x - x.mean(); y = y - y.mean(); cc.append(float((x*y).sum() / (np.sqrt((x*x).sum()*(y*y).sum()) + 1e-9)))
        curves[name].append(cc); per[name].append(int(SH[int(np.argmax(cc))]))
exp = np.array(exp); res = dict(n_pairs=len(exp), expected_airfixed_shift_px=dict(median=float(np.median(exp)), iqr=[float(np.percentile(exp, 25)), float(np.percentile(exp, 75))]))
for name in curves:
    m = np.mean(curves[name], 0); p = np.array(per[name])
    res[name] = dict(mean_curve_peak_px=int(SH[np.argmax(m)]), peak_corr=float(m.max()), corr_at_0=float(m[SH == 0][0]),
                     corr_at_expected=float(np.interp(np.median(exp), SH, m)), per_pair_peak_median=float(np.median(p)),
                     frac_per_pair_peak_within_2px_of_0=float(np.mean(np.abs(p) <= 2)),
                     frac_per_pair_peak_within_4px_of_expected=float(np.mean(np.abs(p - exp) <= 4)))
json.dump(res, open('../advection.json', 'w'), indent=1); print(json.dumps(res, indent=1))
plt.figure(figsize=(7, 4.5))
for name, col in (('trail', 'k'), ('control', 'g')): plt.plot(SH, np.mean(curves[name], 0), col, label=f'{name} (peak {res[name]["mean_curve_peak_px"]} px)')
plt.axvline(np.median(exp), color='r', ls='--', label=f'expected if fixed to the air ({np.median(exp):.1f} px)'); plt.axvline(0, color='b', ls=':', label='attached to the plane (0 px)')
plt.xlabel('along-trail shift between consecutive pictures (px, 1/6 s apart)'); plt.ylabel('mean texture correlation'); plt.legend(fontsize=8)
plt.title(f'Satellite clip, plane-centred frame, {len(exp)} picture pairs (9-35 s)'); plt.tight_layout(); plt.savefig('../plots/trail_advection.png', dpi=110)
