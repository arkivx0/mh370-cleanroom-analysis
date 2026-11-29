"""Track plane and orbs in the satellite left eye (unsqueezed x2) over unique frames 9-35 s.
Plane = largest bright top-hat blob; orbs = compact bright top-hat blobs within 140 px of the plane (excluding plane).
Also background shift between consecutive unique frames (phase correlation, plane/trail area masked by blurring is not needed: it is small)."""
import json, numpy as np, cv2
from load import load
V = load(); U = np.load('../uniq.npy')
sel = [int(n) for n in U if 9*24 <= n <= 35.1*24]
def frame(n): return cv2.resize(np.ascontiguousarray(V[n]), (1180, 690), interpolation=cv2.INTER_CUBIC).astype(np.float32)
out = []; prev = None; prevf = None
for n in sel:
    f = frame(n); th = f - cv2.GaussianBlur(f, (0, 0), 10); th[:, :30] = 0; th[-35:] = 0
    b = cv2.GaussianBlur(th, (0, 0), 1.5)
    thr = max(25, np.percentile(b, 99.7))
    m = (b > thr).astype(np.uint8)
    k, lab, st, cen = cv2.connectedComponentsWithStats(m)
    if k < 2: continue
    areas = st[1:, 4]; j = 1 + int(np.argmax(areas))
    if prev is not None:   # prefer the large blob nearest previous plane position
        cand = [i for i in range(1, k) if st[i, 4] >= 0.4 * st[j, 4]]
        j = min(cand, key=lambda i: np.hypot(*(cen[i] - prev)))
    P = cen[j]; pm = lab == j
    # plane axis via second moments
    ys, xs = np.nonzero(pm); cov = np.cov(np.vstack([xs, ys])); w, v = np.linalg.eigh(cov); ax = v[:, 1]
    orbs = []
    for i in range(1, k):
        if i == j: continue
        d = np.hypot(*(cen[i] - P))
        if 12 < d < 140 and 4 <= st[i, 4] <= 400 and max(st[i, 2], st[i, 3]) < 30:
            orbs.append([float(cen[i][0]), float(cen[i][1]), float(b[int(cen[i][1]), int(cen[i][0])]), int(st[i, 4])])
    bg = None
    if prevf is not None:
        (dx, dy), r = cv2.phaseCorrelate(prevf, f); bg = [float(dx), float(dy), float(r)]
    out.append(dict(n=n, t=n/24, plane=[float(P[0]), float(P[1])], plane_area=int(st[j, 4]), axis=[float(ax[0]), float(ax[1])], orbs=orbs, bg=bg))
    prev = P; prevf = f
json.dump(out, open('../track.json', 'w'))
print(len(out), 'frames; orbs per frame:', np.bincount([len(o['orbs']) for o in out]))
pa = np.array([o['plane_area'] for o in out]); print('plane area median', np.median(pa), 'min', pa.min(), 'max', pa.max())
