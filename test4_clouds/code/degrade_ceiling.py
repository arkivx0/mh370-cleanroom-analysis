"""How 'pixel-perfect' can a true match be? Take the photo warped into the video geometry (frame 1500), push it through a
plausible chain (SBS half-width squeeze, gamma/contrast grade, grain, H.264 at low quality, unsqueeze) and measure NCC
against the clean version with the same metric used in match.py. Gives a ceiling for a genuine source match."""
import json, subprocess, os, numpy as np, cv2, sys
sys.path.insert(0, os.path.dirname(__file__)); from match import prep, ORI, B, ncc
R = [r for r in json.load(open(f'{B}/out/match_dense2817.json')) if r['ref'] == 'IMG_1844' and r['orient'] == 'vflip' and r['frame'] == 'sat_f1500.png'][0]
g = np.ascontiguousarray(ORI['vflip'](prep(cv2.imread(f'{B}/stock/raw_dev/IMG_1844.jpg'), 2817)))
gf = prep(cv2.imread(f'{B}/frames_dense/sat_f1500.png')); H = np.array(R['H'])
w = cv2.warpPerspective(g, H, (gf.shape[1], gf.shape[0])); m = cv2.erode((cv2.warpPerspective(np.ones_like(g), H, (gf.shape[1], gf.shape[0])) > 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
rng = np.random.default_rng(0); out = {}
for crf in (23, 30, 36):
    x = cv2.resize(w, (590, 690), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = np.clip(1.15 * (x ** 0.8) - 0.05, 0, 1) * 255 + rng.normal(0, 3, x.shape)
    x = np.clip(x, 0, 255).astype(np.uint8)
    cv2.imwrite('/tmp/deg.png', x)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/deg.png', '-c:v', 'libx264', '-crf', str(crf), '-pix_fmt', 'yuv420p', '/tmp/deg.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/deg.mp4', '-frames:v', '1', '/tmp/deg_out.png'], check=True)
    y = cv2.resize(cv2.imread('/tmp/deg_out.png', 0), (gf.shape[1], gf.shape[0]), interpolation=cv2.INTER_CUBIC)
    y = cv2.createCLAHE(2.0, (8, 8)).apply(y)
    out[f'crf{crf}'] = ncc(cv2.GaussianBlur(w, (0, 0), 2), cv2.GaussianBlur(y, (0, 0), 2), m)
out['observed_video_vs_photo'] = R['ncc']; print(out); json.dump(out, open(f'{B}/out/degradation_ceiling.json', 'w'), indent=1)
