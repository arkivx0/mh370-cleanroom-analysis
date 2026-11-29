"""Event study: does the trail change after an orb crosses it?
Crossing event = an orb centre within 6 px of the trail axis (|q|<=6) at 40<=s<=220 px behind the plane.
For k = -3..+6 pictures relative to the crossing, measure at the crossing station (both fixed-s and advected by the
measured recession of ~13 px/picture): trail contrast (inner |q|<=4 minus outer 8..16, mean over 10 px of s) and
ridge offset (contrast-weighted centroid within |q|<=8). Stations with any orb within 14 px in that picture are skipped
(so the orb's own light is never measured). Baseline: same station distance in pictures with no orb within 40 px."""
import json, numpy as np, cv2, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from load import load
V = load(); T = json.load(open('../track.json')); R = json.load(open('../trail.json'))['rows']
S = np.arange(0, 301, 1.0); Q = np.arange(-20, 20.5, 1.0); qa = np.abs(Q); ADV = 13.0
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
STR = []; ORB = []
for k, rec in enumerate(T):
    u = np.array(R[k]['u']); P = np.array(rec['plane']); nrm = np.array([-u[1], u[0]])
    X = P[0] + S[:, None]*u[0] + Q[None, :]*nrm[0]; Y = P[1] + S[:, None]*u[1] + Q[None, :]*nrm[1]
    STR.append(cv2.remap(frame(rec['n']), X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.nan))
    ORB.append([((np.array(o[:2]) - P) @ u, (np.array(o[:2]) - P) @ nrm) for o in rec['orbs']])
def meas(k, s0):
    s0 = int(round(s0))
    if s0 < 30 or s0 > 290: return None
    if any(np.hypot(os_ - s0, oq) < 14 for os_, oq in ORB[k]): return None
    blk = STR[k][s0-5:s0+6]
    if np.isnan(blk).any(): return None
    prof = blk.mean(0); c = prof[qa <= 4].mean() - prof[(qa >= 8) & (qa <= 16)].mean()
    w = np.clip(prof[qa <= 8] - prof[(qa >= 8) & (qa <= 16)].mean(), 0, None); off = float((w * Q[qa <= 8]).sum() / (w.sum() + 1e-6))
    return c, off
events = []
for k in range(len(T)):
    for os_, oq in ORB[k]:
        if abs(oq) <= 6 and 40 <= os_ <= 220:
            if events and events[-1][0] >= k - 2 and abs(events[-1][1] - os_) < 30: continue   # same crossing seen in consecutive pictures
            events.append((k, float(os_)))
KS = list(range(-3, 7)); out = {m: {kk: [] for kk in KS} for m in ('fixed', 'advected')}
for k0, s0 in events:
    for kk in KS:
        k = k0 + kk
        if not (0 <= k < len(T)) or T[k]['n'] - T[k0]['n'] != 4 * kk: continue
        for mode, s in (('fixed', s0), ('advected', s0 + ADV * max(kk, 0))):
            r = meas(k, s)
            if r: out[mode][kk].append(r)
# baseline at the same distances, pictures with no orb within 40 px of the station
base = []
for k in range(len(T)):
    for _, s0 in events:
        if all(np.hypot(os_ - s0, oq) > 40 for os_, oq in ORB[k]):
            r = meas(k, s0)
            if r: base.append(r)
base = np.array(base); bc, bo = base[:, 0], base[:, 1]
res = dict(n_events=len(events), events=[(T[k]['n'], round(T[k]['t'], 2), round(s, 1)) for k, s in events],
           baseline=dict(n=len(base), contrast_median=float(np.median(bc)), contrast_p10_p90=[float(np.percentile(bc, 10)), float(np.percentile(bc, 90))],
                         abs_offset_median=float(np.median(np.abs(bo))), abs_offset_p90=float(np.percentile(np.abs(bo), 90))))
for mode in out:
    res[mode] = {kk: (dict(n=len(v), contrast_median=float(np.median([x[0] for x in v])), abs_offset_median=float(np.median([abs(x[1]) for x in v])))
                      if v else None) for kk, v in out[mode].items()}
json.dump(res, open('../events.json', 'w'), indent=1); print(json.dumps(res, indent=1))
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
for mode, col in (('fixed', 'k'), ('advected', 'm')):
    ks = [kk for kk in KS if res[mode][kk]]; ax[0].plot(ks, [res[mode][kk]['contrast_median'] for kk in ks], 'o-', color=col, label=mode)
    ax[1].plot(ks, [res[mode][kk]['abs_offset_median'] for kk in ks], 'o-', color=col, label=mode)
for a, key, p in ((ax[0], bc, 'contrast'), (ax[1], np.abs(bo), '|offset|')):
    a.axhspan(np.percentile(key, 25), np.percentile(key, 75), color='gray', alpha=0.3, label='baseline IQR (no orb near)'); a.axhline(np.median(key), color='gray')
    a.axvline(0, color='c', ls=':'); a.set_xlabel('pictures after the orb crosses (1 picture = 1/6 s)'); a.legend(fontsize=8)
ax[0].set_ylabel('trail contrast at crossing station'); ax[1].set_ylabel('|ridge offset| px'); ax[0].set_title(f'{len(events)} orb-trail crossings: trail brightness'); ax[1].set_title('trail centreline displacement')
plt.tight_layout(); plt.savefig('../plots/orb_crossing_events.png', dpi=100)
