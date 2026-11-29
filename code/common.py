"""Shared helpers for the clean-room MH370 noise tests. Written from first principles."""
import json, os, subprocess, numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
FOOT = os.path.join(ROOT, 'footage')
OUT = os.path.join(ROOT, 'out')
PLOTS = os.path.join(ROOT, 'plots')

# clip name -> (file, ffmpeg crop w:h:x:y of the active picture)  [fixed before any test was run]
CLIPS = {
    'drone':     ('ny_h265-lossless-uav-capture-regicide-anon.mp4', (960, 720, 160, 0)),
    'sat_left':  ('gd_sat_5Ok1A1fSzxY.mp4', (590, 690, 26, 0)),   # left eye of the SBS stereo stream; bottom text row excluded
    'ctrl_flir_airshow_2012': ('ctrl_ojO7AJITGcE.mp4', (716, 476, 2, 0)),
    'ctrl_flir_flight_2016':  ('ctrl_VXarlq-0Wxg.mp4', (960, 640, 0, 40)),
    'ctrl_bluesky_2014':      ('ctrl_3UFWZ9-dgKM.mp4', (1280, 720, 0, 0)),
}

def decode(name, src=None, crop=None):
    """Decode a clip's cropped active area to on-disk uint8 memmaps (Y full res, U/V half res)."""
    if src is None:
        f, crop = CLIPS[name]; src = os.path.join(FOOT, f)
    w, h, x, y = crop
    os.makedirs(WORK, exist_ok=True)
    meta_p = os.path.join(WORK, name + '.json')
    if os.path.exists(meta_p):
        return json.load(open(meta_p))
    cmd = ['ffmpeg', '-v', 'error', '-i', src, '-map', '0:v:0', '-vf', f'crop={w}:{h}:{x}:{y}',
           '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = w * h * 3 // 2
    tmpY = open(os.path.join(WORK, name + '_Y.u8'), 'wb'); tmpU = open(os.path.join(WORK, name + '_U.u8'), 'wb'); tmpV = open(os.path.join(WORK, name + '_V.u8'), 'wb')
    n = 0
    while True:
        b = p.stdout.read(fs)
        if len(b) < fs: break
        tmpY.write(b[:w*h]); tmpU.write(b[w*h:w*h + w*h//4]); tmpV.write(b[w*h + w*h//4:])
        n += 1
    for t in (tmpY, tmpU, tmpV): t.close()
    meta = dict(name=name, src=src, crop=crop, n=n, w=w, h=h)
    json.dump(meta, open(meta_p, 'w'))
    return meta

def planes(name):
    m = decode(name)
    n, w, h = m['n'], m['w'], m['h']
    Y = np.memmap(os.path.join(WORK, name + '_Y.u8'), np.uint8, 'r', shape=(n, h, w))
    U = np.memmap(os.path.join(WORK, name + '_U.u8'), np.uint8, 'r', shape=(n, h//2, w//2))
    V = np.memmap(os.path.join(WORK, name + '_V.u8'), np.uint8, 'r', shape=(n, h//2, w//2))
    return m, {'Y': Y, 'Cb': U, 'Cr': V}

# ---- noise residual (pre-registered parameters) ----
RES_SIGMA = 1.5     # high-pass: frame minus Gaussian(sigma=1.5)
STRUCT_SIGMA = 3.0  # structure map smoothing
GRAD_THR = 2.0      # DN/pixel; pixels with smoothed gradient above this are treated as scene structure, not noise
SAT_LO, SAT_HI = 12, 243

def residual(img, method='gauss'):
    f = img.astype(np.float32)
    if method == 'gauss':
        r = f - cv2.GaussianBlur(f, (0, 0), RES_SIGMA)
    else:  # 'median' robustness check
        r = f - cv2.medianBlur(img, 5).astype(np.float32)
    s = cv2.GaussianBlur(f, (0, 0), STRUCT_SIGMA)
    gx = cv2.Sobel(s, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(s, cv2.CV_32F, 0, 1, ksize=3) / 8
    bad = (np.hypot(gx, gy) > GRAD_THR) | (f < SAT_LO) | (f > SAT_HI)
    bad = cv2.dilate(bad.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    return r, ~bad

def ncc(a, b, m=None):
    if m is not None: a = a[m]; b = b[m]
    a = a - a.mean(); b = b - b.mean()
    d = np.sqrt((a*a).sum() * (b*b).sum())
    return float((a*b).sum() / d) if d > 0 else np.nan

# synthetic calibration clips (built by synth_controls.py from ctrl_flir_flight_2016)
for _k in ('loop32', 'fresh'):
    for _a in (2, 4):
        CLIPS[f'synth_{_k}_A{_a}'] = (f'synth_{_k}_A{_a}.mp4', (960, 640, 0, 0))
for _k in ('track_framegrain', 'track_layergrain'):
    CLIPS[f'synth_{_k}'] = (f'synth_{_k}.mp4', (640, 640, 0, 0))
