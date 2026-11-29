"""Test 5 helpers (run from repo root): (1) zoomed crops of the satellite on-screen coordinate text over time,
(2) plane-vs-local-cloud stereo disparity along the Test 3 track, (3) plane motion relative to the cloud background."""
import os, subprocess, json, numpy as np, cv2
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = ROOT + '/footage/gd_sat_5Ok1A1fSzxY.mp4'; T5 = ROOT + '/test5_sensors'
# (1) text crops
rows = []
for t in [1, 20, 40, 60, 68, 70, 72]:
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', S, '-frames:v', '1', '-vf', 'crop=200:24:22:696', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    im = cv2.resize(np.frombuffer(p, np.uint8).reshape(24, 200, 3), (1000, 120), interpolation=cv2.INTER_LANCZOS4)
    cv2.putText(im, f'{t}s', (940, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1); rows.append(im)
cv2.imwrite(T5 + '/frames/sat_text_zoom.png', np.vstack(rows))
# load frames 213..585 (tracked range)
tr = json.load(open(ROOT + '/out/test3/sat_left.json'))['track']; keys = sorted(int(k) for k in tr)
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vf', 'select=between(n\\,213\\,585)', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
V = np.frombuffer(p, np.uint8).reshape(-1, 720, 1280).astype(np.float32)
def disp(L, R, y, x, h):
    a = L[y-h:y+h, x-h:x+h]; best = None
    for dx10 in range(-20, 121):
        dx = dx10 / 10; M = np.float32([[1, 0, -dx], [0, 1, 0]])
        c = cv2.warpAffine(R[y-h-2:y+h+2, x-h-14:x+h+14], M, (2*h+28, 2*h+4), flags=cv2.INTER_CUBIC)[2:-2, 14:-14]
        e = np.corrcoef(a.ravel(), c.ravel())[0, 1]
        if best is None or e > best[1]: best = (dx, e)
    return best
# (2) plane vs surround disparity
rows = []
for n in keys[::6]:
    x, y, _ = tr[str(n)]; x, y = int(x), int(y)
    if not (70 <= x < 520 and 70 <= y < 620): continue
    f = V[n-213]; L = f[0:690, 26:616]; R = f[0:690, 666:1256]
    pd = disp(L, R, y, x, 10); ring = [disp(L, R, y+dy, x+dx, 16) for dy, dx in [(-45, 0), (45, 0), (0, -45), (0, 45)]]
    ring = [r[0] for r in ring if r[1] > 0.85]
    if pd[1] > 0.9 and len(ring) >= 2: rows.append((n, pd[0], float(np.median(ring))))
a = np.array(rows); d = a[:, 1] - a[:, 2]
json.dump(dict(rows=rows, mean=float(d.mean()), median=float(np.median(d)), sd=float(d.std())), open(T5 + '/plane_vs_cloud_disparity.json', 'w'), indent=1)
print(len(rows), 'plane-minus-surround disparity mean %.2f sd %.2f' % (d.mean(), d.std()))
# (3) plane motion relative to background (phase correlation of whole left eye)
rel = []
for a_, b_ in zip(keys[:-1], keys[1:]):
    (dx, dy), _ = cv2.phaseCorrelate(V[a_-213][0:690, 26:616], V[b_-213][0:690, 26:616])
    xa, ya, _ = tr[str(a_)]; xb, yb, _ = tr[str(b_)]; rel.append(((xb-xa)-dx, (yb-ya)-dy, b_-a_))
r = np.array(rel); sec = r[:, 2].sum() / 24
print('relative px/s: x(squeezed) %.2f  y %.2f  -> unsqueezed speed %.1f px/s' % (r[:, 0].sum()/sec, r[:, 1].sum()/sec, np.hypot(2*r[:, 0].sum()/sec, r[:, 1].sum()/sec)))
x, y, _ = tr['400']; c = V[400-213][0:690, 26:616][int(y)-30:int(y)+30, int(x)-30:int(x)+30]
cv2.imwrite(T5 + '/frames/sat_plane_zoom.png', cv2.resize(c, (480, 480), interpolation=cv2.INTER_NEAREST).astype(np.uint8))
