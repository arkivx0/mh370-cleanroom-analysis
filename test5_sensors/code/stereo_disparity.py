"""Measure left/right disparity in the SBS satellite stream: per-tile horizontal shift (phase correlation) between eyes,
and the plane's own disparity vs surrounding clouds (plane positions from test3 tracking)."""
import subprocess, json, numpy as np, cv2
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = ROOT + '/footage/gd_sat_5Ok1A1fSzxY.mp4'
tr = json.load(open(ROOT + '/out/test3/sat_left.json'))['track']
def frame(n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(720, 1280).astype(np.float32)
out = {}
for n in [300, 480, 1000, 1500]:
    f = frame(n); L = f[0:690, 26:616]; R = f[0:690, 666:1256]
    g, resp = cv2.phaseCorrelate(L, R); d = []
    for y in range(0, 690 - 96, 96):
        for x in range(0, 590 - 96, 96):
            (dx, dy), r = cv2.phaseCorrelate(L[y:y+96, x:x+96], R[y:y+96, x:x+96])
            if r > 0.2: d.append(round(dx, 2))
    rec = dict(global_shift=[round(g[0], 2), round(g[1], 2)], global_resp=round(resp, 3), tile_dx_median=float(np.median(d)) if d else None,
               tile_dx_p10_p90=[float(np.percentile(d, 10)), float(np.percentile(d, 90))] if d else None, n_tiles=len(d),
               absdiff_LR_mean=float(np.abs(L - R).mean()))
    key = str(n)
    if key in tr:
        x, y, _ = tr[key]; x, y = int(x), int(y)
        if 20 <= x < 570 and 20 <= y < 670:
            pl = L[y-16:y+16, x-16:x+16]; best = None
            for dx in range(-12, 13):
                c = R[y-16:y+16, x-16+dx:x+16+dx]
                if c.shape != pl.shape: continue
                e = float(((pl - pl.mean()) * (c - c.mean())).sum() / (pl.std() * c.std() * pl.size + 1e-6))
                if best is None or e > best[1]: best = (dx, e)
            rec['plane_disparity_px'] = best
    out[key] = rec; print(n, rec)
json.dump(out, open(ROOT + '/test5_sensors/stereo_disparity.json', 'w'), indent=1)
