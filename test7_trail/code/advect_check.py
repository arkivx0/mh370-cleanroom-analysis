"""Check of the kymograph shift result: same contrast-profile shift analysis on (a) the trail axis and (b) parallel lines 30 px
either side (pure background). If the trail carries its own texture moving with the air, (a) should correlate more strongly than (b).
Also: mean trail-contrast profile vs distance behind the plane (gap between aircraft and trail start)."""
import json, numpy as np, cv2
from load import load
V = load(); T = json.load(open('../track.json')); R = json.load(open('../trail.json'))['rows']
S = np.arange(0, 301, 1.0); Q = np.arange(-60, 60.5, 1.0); SH = np.arange(-20, 41)
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def contrast(st, q0):
    qa = np.abs(Q - q0); return np.nanmean(st[:, qa <= 4], 1) - np.nanmean(st[:, (qa >= 8) & (qa <= 16)], 1)
prof = {0: [], 30: [], -30: []}; mean_profile = []
for k, rec in enumerate(T):
    u = np.array(R[k]['u']); P = np.array(rec['plane']); nrm = np.array([-u[1], u[0]])
    X = P[0] + S[:, None]*u[0] + Q[None, :]*nrm[0]; Y = P[1] + S[:, None]*u[1] + Q[None, :]*nrm[1]
    st = cv2.remap(frame(rec['n']), X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=np.nan)
    for q0 in prof: prof[q0].append(contrast(st, q0))
    mean_profile.append(np.nanmean(st[:, np.abs(Q) <= 3], 1) - np.nanmean(st[:, (np.abs(Q) >= 20) & (np.abs(Q) <= 40)], 1))
res = {}
for q0, K in prof.items():
    K = np.array(K); curves = []
    for k in range(1, len(T)):
        if T[k]['n'] - T[k-1]['n'] != 4: continue
        a, b = K[k-1], K[k]
        if np.isnan(a[40:240]).any() or np.isnan(b[40:240]).any(): continue
        ha = a - cv2.GaussianBlur(a.reshape(1, -1), (0, 0), 8).ravel(); hb = b - cv2.GaussianBlur(b.reshape(1, -1), (0, 0), 8).ravel(); ib = np.arange(60, 221)
        cc = []
        for sh in SH:
            x = ha[ib - sh]; y = hb[ib]; x = x - x.mean(); y = y - y.mean(); cc.append(float((x*y).sum() / (np.sqrt((x*x).sum()*(y*y).sum()) + 1e-9)))
        curves.append(cc)
    m = np.mean(curves, 0); res[f'line_q{q0}'] = dict(n=len(curves), peak_px=int(SH[np.argmax(m)]), peak_corr=float(m.max()), corr_at_0=float(m[SH == 0][0]))
mp = np.nanmedian(np.array(mean_profile), 0); res['median_axis_contrast_by_s'] = {int(s): round(float(mp[int(s)]), 2) for s in range(0, 301, 10)}
json.dump(res, open('../advect_check.json', 'w'), indent=1); print(json.dumps(res, indent=1))
