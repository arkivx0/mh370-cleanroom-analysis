"""Calibration for Test 3: composite a small bright 'plane' sprite moving over REAL sky (ctrl_bluesky_2014), 640x640.
  track_framegrain : fresh grain every frame over the whole finished frame (camera-like / overlay after compositing)
  track_layergrain : background gets fresh grain every frame, but the sprite layer (body + ~10 px soft halo) carries one
                     fixed grain pattern that travels with it (compositing-like)
Both pushed through 2 generations of H.264 (1500k then 880k)."""
import os, subprocess, numpy as np, cv2
from common import FOOT, CLIPS
SRC = os.path.join(FOOT, CLIPS['ctrl_bluesky_2014'][0]); S = 640; AMP = 3.0
def sprite():
    a = np.zeros((41, 61), np.float32); cv2.ellipse(a, (30, 20), (18, 4), -20, 0, 360, 1, -1); cv2.ellipse(a, (30, 20), (3, 12), -20, 0, 360, 1, -1)
    body = cv2.GaussianBlur(a, (0, 0), 1.0); halo = np.clip(cv2.GaussianBlur((a > 0).astype(np.float32), (0, 0), 6) * 3, 0, 1)
    return body, halo
def make(kind, seed=5):
    rng = np.random.default_rng(seed); body, halo = sprite(); sh, sw = body.shape
    lg = cv2.GaussianBlur(rng.standard_normal((sh, sw)).astype(np.float32), (0, 0), 0.8); lg = lg / lg.std() * AMP
    out1 = os.path.join(FOOT, f'synth_{kind}_g1.mp4'); out2 = os.path.join(FOOT, f'synth_{kind}.mp4')
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'crop={S}:{S}:320:40', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{S}x{S}', '-r', '24', '-i', '-',
                            '-c:v', 'libx264', '-b:v', '1500k', '-pix_fmt', 'yuv420p', out1], stdin=subprocess.PIPE)
    fs = S * S * 3 // 2; t = 0; pos = []
    while True:
        b = dec.stdout.read(fs)
        if len(b) < fs: break
        f = np.frombuffer(b, np.uint8).copy(); Yp = f[:S*S].reshape(S, S).astype(np.float32)
        x = int(120 + 200 * np.sin(t / 60)) + 160; y = int(200 + 3 * t) % 400 + 60   # moves several px per frame
        fresh = cv2.GaussianBlur(rng.standard_normal((S, S)).astype(np.float32), (0, 0), 0.8); fresh = fresh / fresh.std() * AMP
        sl = (slice(y, y + sh), slice(x, x + sw))
        Yp[sl] = Yp[sl] * (1 - body) + 235 * body
        if kind == 'track_framegrain':
            Yp += fresh
        else:
            g = fresh.copy(); g[sl] = g[sl] * (1 - halo) + lg * halo; Yp += g
        pos.append((x + sw // 2, y + sh // 2))
        f[:S*S] = np.clip(Yp, 0, 255).astype(np.uint8).ravel(); enc.stdin.write(f.tobytes()); t += 1
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out1, '-c:v', 'libx264', '-b:v', '880k', '-pix_fmt', 'yuv420p', out2], check=True); os.remove(out1)
    np.save(os.path.join(FOOT, f'synth_{kind}_pos.npy'), np.array(pos)); return out2, pos[0]
if __name__ == '__main__':
    for k in ('track_framegrain', 'track_layergrain'): print(make(k))
