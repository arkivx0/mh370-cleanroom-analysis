"""Trail measurements in the plane-centred, trail-aligned frame (satellite left eye, unsqueezed x2).
For each tracked unique frame: straighten a strip along the trail (s = 10..250 px behind the plane, perpendicular -20..20 px).
 - ridge offset c(s) and peak amplitude a(s) per station; residual displacement d(s) = c(s) - smooth quadratic fit
 - orb-to-station distances
 - advection: along-trail shift between consecutive frames' straightened strips (air-fixed contrail -> shift = plane's motion
   relative to background; plane-attached layer -> shift 0)."""
import json, numpy as np, cv2
from load import load
V = load(); T = json.load(open('../track.json'))
S = np.arange(10, 251, 2.0); Q = np.arange(-20, 20.5, 1.0)
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def strip(f, P, u):
    nrm = np.array([-u[1], u[0]])
    X = P[0] + S[:, None] * u[0] + Q[None, :] * nrm[0]; Y = P[1] + S[:, None] * u[1] + Q[None, :] * nrm[1]
    return cv2.remap(f, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderValue=np.nan), X, Y
rows = []; prevstrip = None; prevrec = None
for rec in T:
    f = frame(rec['n']); th = f - cv2.GaussianBlur(f, (0, 0), 25); P = np.array(rec['plane']); ax = np.array(rec['axis'])
    # trail direction: search angles within +-30 deg of both ends of the plane axis; maximise mean top-hat brightness on the line 40-160 px
    best = None; a0 = np.arctan2(ax[1], ax[0])
    for base in (a0, a0 + np.pi):
        for da in np.radians(np.arange(-30, 30.5, 1.5)):
            uu = np.array([np.cos(base + da), np.sin(base + da)]); ss = np.arange(40, 160, 2.0)
            xs = P[0] + ss * uu[0]; ys = P[1] + ss * uu[1]; okk = (xs > 0) & (xs < 1179) & (ys > 0) & (ys < 689)
            if okk.sum() < 30: continue
            v = th[ys[okk].astype(int), xs[okk].astype(int)].mean()
            if best is None or v > best[0]: best = (v, uu)
    u = best[1]; st, X, Y = strip(th, P, u); raw, _, _ = strip(f, P, u)
    sm = cv2.GaussianBlur(np.nan_to_num(st), (0, 0), 1.0)
    ok = ~np.isnan(st).any(1)
    c = np.full(len(S), np.nan); a = np.full(len(S), np.nan)
    for i in np.where(ok)[0]:
        p = sm[i]; k = int(np.argmax(p[8:33])) + 8
        if 0 < k < len(Q) - 1:
            y0, y1, y2 = p[k-1], p[k], p[k+1]; den = y0 - 2*y1 + y2
            c[i] = Q[k] + (0.5 * (y0 - y2) / den if den != 0 else 0); a[i] = y1
    good = ok & (a > 4)
    d = np.full(len(S), np.nan)
    if good.sum() > 20:
        co = np.polyfit(S[good], c[good], 2); d[good] = c[good] - np.polyval(co, S[good])
    # orb distance per station (station centre = ridge point)
    od = np.full(len(S), np.inf)
    for o in rec['orbs']:
        dist = np.hypot(X[:, 20] - o[0], Y[:, 20] - o[1]); od = np.minimum(od, dist)
    adv = None
    if prevstrip is not None and prevrec['n'] == rec['n'] - 4 or (prevstrip is not None and rec['n'] - prevrec['n'] <= 8):
        A = np.nan_to_num(prevstrip[:, 14:27]); B = np.nan_to_num(raw[:, 14:27])
        A = A - cv2.GaussianBlur(A, (0, 0), 6); B = B - cv2.GaussianBlur(B, (0, 0), 6)
        cc = []
        for sh in range(-20, 21):        # B(s) vs A(s - sh): positive sh = pattern moved further behind the plane
            if sh >= 0: a1, b1 = A[20:len(S)-20-sh], B[20+sh:len(S)-20]
            else: a1, b1 = A[20-sh:len(S)-20], B[20:len(S)-20+sh]
            a1 = a1.ravel() - a1.mean(); b1 = b1.ravel() - b1.mean()
            cc.append(float((a1*b1).sum() / (np.sqrt((a1*a1).sum() * (b1*b1).sum()) + 1e-9)))
        # expected shift for an air-fixed trail: plane motion relative to background, projected on -u (behind), in strip units (2 px per sample)
        pm = np.array(rec['plane']) - np.array(prevrec['plane']); bgm = np.array(rec['bg'][:2]) if rec['bg'] else np.zeros(2)
        rel = pm - bgm; exp_s = float(np.dot(rel, -(-u)))   # trail points recede at the plane's relative speed along the axis
        adv = dict(cc=cc, exp_shift_px=exp_s, dn=rec['n'] - prevrec['n'])
    rows.append(dict(n=rec['n'], t=rec['t'], u=u.tolist(), c=c.tolist(), a=a.tolist(), d=d.tolist(), od=od.tolist(), adv=adv))
    prevstrip = raw; prevrec = rec
json.dump(dict(S=S.tolist(), rows=rows), open('../trail.json', 'w'))
print('frames', len(rows), 'with advection pairs', sum(r['adv'] is not None for r in rows))
