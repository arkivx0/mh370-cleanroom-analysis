"""Drone clip: (1) hold pattern of unique frames, (2) palette: map pixel colours onto a 1-D colour ramp and check hue usage,
(3) global brightness (AGC) per unique frame, largest jumps, (4) persistent fixed-pattern check: temporal mean of high-pass residual
over many unique frames while the camera moves (FPN / dead pixels stay fixed to the sensor and survive averaging)."""
import subprocess, json, numpy as np, cv2, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = ROOT + '/footage/ny_h265-lossless-uav-capture-regicide-anon.mp4'
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vf', 'crop=960:720:160:0,scale=480:360', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
V = np.frombuffer(p, np.uint8).reshape(-1, 360, 480, 3); n = len(V)
G = V.astype(np.float32).mean(3)
d = np.abs(np.diff(G, axis=0)).mean((1, 2)); U = np.concatenate([[0], np.where(d >= 0.1)[0] + 1])
runs = np.diff(np.concatenate([U, [n]])); vals, cnt = np.unique(runs, return_counts=True)
res = dict(n_frames=int(n), n_unique=int(len(U)), effective_fps=float(len(U) / n * 24), hold_run_hist={int(a): int(b) for a, b in zip(vals, cnt)})
hsv = cv2.cvtColor(V[U[::10]].reshape(-1, 480, 3), cv2.COLOR_BGR2HSV)
h = hsv[..., 0][hsv[..., 1] > 60]; hh, _ = np.histogram(h, bins=18, range=(0, 180)); res['hue_hist_10deg_bins_over_sat60'] = (hh / hh.sum()).round(3).tolist()
res['frac_saturated_pixels'] = float((hsv[..., 1] > 60).mean())
m = G[U].mean((1, 2)); dm = np.diff(m); idx = np.argsort(-np.abs(dm))[:8]
res['brightness_mean_range'] = [float(m.min()), float(m.max())]; res['largest_brightness_jumps'] = [(int(U[i+1]), round(float(dm[i]), 2)) for i in idx]
hp = lambda f: f - cv2.GaussianBlur(f, (0, 0), 2)
sel = U[::4]; acc = np.zeros((360, 480), np.float32)
for k in sel: acc += hp(G[k])
acc /= len(sel); sd_single = float(np.std(hp(G[sel[len(sel)//2]])))
res['fpn_mean_residual_sd'] = float(acc.std()); res['single_frame_residual_sd'] = sd_single; res['n_avg'] = int(len(sel))
res['fpn_expected_if_pure_random'] = sd_single / np.sqrt(len(sel))
print(json.dumps(res, indent=1))
json.dump(res, open(ROOT + '/test5_sensors/drone_stats.json', 'w'), indent=1)
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
ax[0].bar(np.arange(18) * 10 + 5, hh / hh.sum(), width=9); ax[0].set_xlabel('OpenCV hue (x2 = degrees)'); ax[0].set_title('Hue usage (saturated px)')
ax[1].plot(U / 24, m); ax[1].set_xlabel('s'); ax[1].set_title('Mean brightness per unique frame (AGC)')
a = acc[20:-20, 20:-20]; ax[2].imshow(a, cmap='gray', vmin=-3 * a.std(), vmax=3 * a.std()); ax[2].set_title(f'Mean HP residual over {len(sel)} moving frames\n(sensor-fixed pattern would show here)')
plt.tight_layout(); plt.savefig(ROOT + '/test5_sensors/plots/drone_sensor_stats.png', dpi=100)
