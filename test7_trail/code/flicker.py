"""Whole-trail flicker vs local change. Per picture: trail contrast in 10-px bins along s (40..200). For each picture-to-picture
step, the change in each bin; split into the common (whole-trail) part = median change across bins, and the local residual.
Then compare the local residual at bins an orb just crossed (orb within 6 px of axis in either picture) vs all other bins."""
import json, numpy as np, cv2
from load import load
V = load(); T = json.load(open('../track.json')); R = json.load(open('../trail.json'))['rows']
S = np.arange(0, 241, 1.0); Q = np.arange(-20, 20.5, 1.0); qa = np.abs(Q); bins = np.arange(40, 200, 10)
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
C = []; ORB = []
for k, rec in enumerate(T):
    u = np.array(R[k]['u']); P = np.array(rec['plane']); nrm = np.array([-u[1], u[0]])
    X = P[0] + S[:, None]*u[0] + Q[None, :]*nrm[0]; Y = P[1] + S[:, None]*u[1] + Q[None, :]*nrm[1]
    st = cv2.remap(frame(rec['n']), X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.nan)
    c = np.nanmean(st[:, qa <= 4], 1) - np.nanmean(st[:, (qa >= 8) & (qa <= 16)], 1)
    C.append([np.nanmean(c[b:b+10]) for b in bins]); ORB.append([((np.array(o[:2]) - P) @ u, (np.array(o[:2]) - P) @ nrm) for o in rec['orbs']])
C = np.array(C); res = {}
steps = [k for k in range(1, len(T)) if T[k]['n'] - T[k-1]['n'] == 4]
dC = np.array([C[k] - C[k-1] for k in steps]); common = np.nanmedian(dC, 1); local = dC - common[:, None]
touched = np.zeros_like(dC, bool); occupied = np.zeros_like(dC, bool)
for i, k in enumerate(steps):
    for kk in (k - 1, k):
        for os_, oq in ORB[kk]:
            for j, b in enumerate(bins):
                if b - 4 <= os_ <= b + 14 and abs(oq) <= 6: touched[i, j] = True
                if b - 14 <= os_ <= b + 24 and abs(oq) <= 16: occupied[i, j] = True   # orb light itself may fall in this bin
# exclude bins where the orb is currently in the measured area (so its own light is not counted): use the step after
after = np.zeros_like(dC, bool)
for i, k in enumerate(steps):
    if i == 0: continue
    after[i] = touched[i-1] & ~occupied[i]
res['n_steps'] = len(steps)
res['whole_trail_change_sd'] = float(np.nanstd(common)); res['local_change_sd_all'] = float(np.nanstd(local[~occupied]))
res['local_change_after_orb'] = dict(n=int(after.sum()), median=float(np.nanmedian(local[after])) if after.sum() else None, sd=float(np.nanstd(local[after])) if after.sum() else None)
res['local_change_no_orb'] = dict(n=int((~occupied & ~after).sum()), median=float(np.nanmedian(local[~occupied & ~after])), sd=float(np.nanstd(local[~occupied & ~after])))
cm = np.nanmean(C, 1); res['trail_mean_contrast_cv'] = float(np.nanstd(cm) / np.nanmean(cm))
res['frac_steps_whole_trail_change_gt_50pct'] = float(np.mean(np.abs(common) > 0.5 * np.nanmean(cm)))
json.dump(res, open('../flicker.json', 'w'), indent=1); print(json.dumps(res, indent=1))
