"""Positive/negative calibration controls: inject synthetic grain into a REAL control clip, then push it through
two generations of H.264 at a bitrate similar to the MH370 copies (~1.5 Mbps then 880 kbps), and decode.
  loop32_A{amp}: 32 fixed grain fields cycled, vertical 16-px strips re-permuted every cycle (the hypothesis' structure)
  fresh_A{amp}:  independent grain every frame (what a real sensor would do)
This is my own generic construction of 'repeating strip-shuffled grain', not anyone's generator."""
import os, subprocess, sys, numpy as np, cv2
from common import FOOT, WORK, CLIPS
SRC = os.path.join(FOOT, CLIPS['ctrl_flir_flight_2016'][0]); W, H, X, Yo = CLIPS['ctrl_flir_flight_2016'][1]
NF = 1200; PER = 32; SW = 16

def make(kind, amp, seed=1):
    rng = np.random.default_rng(seed)
    base = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(PER)]
    base = [b / b.std() * amp for b in base]
    out1 = os.path.join(FOOT, f'synth_{kind}_A{amp}_gen1.mp4'); out2 = os.path.join(FOOT, f'synth_{kind}_A{amp}.mp4')
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'crop={W}:{H}:{X}:{Yo}', '-frames:v', str(NF), '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-b:v', '1500k', '-pix_fmt', 'yuv420p', out1], stdin=subprocess.PIPE)
    fs = W * H * 3 // 2; t = 0; perm = None
    while True:
        b = dec.stdout.read(fs)
        if len(b) < fs: break
        f = np.frombuffer(b, np.uint8).copy(); Yp = f[:W*H].reshape(H, W).astype(np.float32)
        if kind == 'loop32':
            if t % PER == 0: perm = rng.permutation(W // SW)
            g = base[t % PER].reshape(H, W // SW, SW)[:, perm, :].reshape(H, W)
        else:
            g = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8); g = g / g.std() * amp
        f[:W*H] = np.clip(Yp + g, 0, 255).astype(np.uint8).ravel()
        enc.stdin.write(f.tobytes()); t += 1
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out1, '-c:v', 'libx264', '-preset', 'medium', '-b:v', '880k', '-pix_fmt', 'yuv420p', out2], check=True)
    os.remove(out1)
    return out2

if __name__ == '__main__':
    for kind in ('loop32', 'fresh'):
        for amp in (2, 4):
            print(make(kind, amp))
