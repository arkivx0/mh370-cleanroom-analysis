"""Overlay/difference figure for a given (ref, orient, frame) from a match json."""
import sys, json, numpy as np, cv2, os, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__)); from match import prep, ORI, B
js, ref, orient, frame, maxside, outp = sys.argv[1:7]; maxside = int(maxside)
R = [r for r in json.load(open(js)) if r['ref'] == ref and r['orient'] == orient and r['frame'] == frame][0]
path = f'{B}/stock/raw_dev/{ref}.jpg' if ref.startswith('IMG') else (f'{B}/stock/{ref}.jpg' if ref.startswith('Aerials') else f'{B}/controls/wikimedia/{ref}.jpg')
g = np.ascontiguousarray(ORI[orient](prep(cv2.imread(path), maxside))); gf = prep(cv2.imread(os.path.join(os.environ.get('FRAMEDIR', f'{B}/frames'), frame)))
H = np.array(R['H']); w = cv2.warpPerspective(g, H, (gf.shape[1], gf.shape[0])); m = cv2.warpPerspective(np.ones_like(g), H, (gf.shape[1], gf.shape[0])) > 0
a = cv2.GaussianBlur(gf, (0, 0), 2).astype(float); b = cv2.GaussianBlur(w, (0, 0), 2).astype(float)
def z(x): v = x[m]; return (x - v.mean()) / v.std()
d = np.where(m, z(a) - z(b), 0)
fig, ax = plt.subplots(1, 4, figsize=(16, 3.4))
ax[0].imshow(gf, cmap='gray'); ax[0].set_title(f'video {frame} (left eye, x2 unsqueezed)', fontsize=8)
ax[1].imshow(np.where(m, w, 0), cmap='gray'); ax[1].set_title(f'{ref} ({orient}) warped by homography', fontsize=8)
rgb = np.dstack([gf, np.where(m, w, 0), gf]).astype(np.uint8); ax[2].imshow(rgb); ax[2].set_title('overlay: magenta=video, green=photo', fontsize=8)
ax[3].imshow(d, cmap='RdBu', vmin=-3, vmax=3); ax[3].set_title(f"z-scored difference; inliers={R['inliers']} NCC={R['ncc']:.3f}", fontsize=8)
for x in ax: x.axis('off')
plt.tight_layout(); plt.savefig(outp, dpi=110)
