"""Disparity map (64-px tiles, step 32) between SBS eyes; correlate disparity with tile row (y) and tile brightness.
Real two-viewpoint stereo of a flat cloud deck from orbit -> disparity tied to cloud height, not to image row or brightness.
Heuristic 2D->3D conversion (e.g. depth-from-position/brightness) -> disparity tracks y and/or brightness."""
import subprocess, json, numpy as np, cv2, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = ROOT + '/footage/gd_sat_5Ok1A1fSzxY.mp4'
def frame(n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(720, 1280).astype(np.float32)
res = {}; fig, axs = plt.subplots(1, 4, figsize=(14, 4))
for ax, n in zip(axs, [300, 600, 1200, 1500]):
    f = frame(n); L = f[0:690, 26:616]; R = f[0:690, 666:1256]; T = 64; st = 32
    ys = list(range(0, 690 - T, st)); xs = list(range(0, 590 - T, st)); D = np.full((len(ys), len(xs)), np.nan); Bm = np.zeros_like(D)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            a = L[y:y+T, x:x+T]; Bm[i, j] = a.mean()
            if a.std() < 3: continue
            (dx, dy), r = cv2.phaseCorrelate(a, R[y:y+T, x:x+T])
            if r > 0.25 and abs(dy) < 1.5: D[i, j] = dx
    yy = np.repeat(np.array(ys)[:, None], len(xs), 1); ok = np.isfinite(D)
    cy = float(np.corrcoef(yy[ok], D[ok])[0, 1]); cb = float(np.corrcoef(Bm[ok], D[ok])[0, 1])
    res[n] = dict(n_tiles=int(ok.sum()), corr_disp_vs_row=cy, corr_disp_vs_brightness=cb, disp_range=[float(np.nanmin(D)), float(np.nanmax(D))])
    im = ax.imshow(D, cmap='viridis', vmin=0, vmax=8); ax.set_title(f'frame {n}: r(y)={cy:.2f} r(bright)={cb:.2f}', fontsize=8); plt.colorbar(im, ax=ax, fraction=0.04)
    print(n, res[n])
fig.suptitle('Left/right eye horizontal disparity (px, half-width units), satellite SBS stream', fontsize=9)
plt.tight_layout(); plt.savefig(ROOT + '/test5_sensors/plots/sat_stereo_disparity.png', dpi=110)
json.dump(res, open(ROOT + '/test5_sensors/stereo_map.json', 'w'), indent=1)
