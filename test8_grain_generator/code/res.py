"""Clean-room residual loader for test 8 (drone clip). Residual = Y - Gauss(1.5), then minus per-pixel median of
the residuals of unique frames t-3..t+3 (excl t), which removes scene detail and any static pattern."""
import os, sys, numpy as np, cv2, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))
from common import planes
from uniq import unique_frames
M, P = planes('drone'); Y = P['Y']; U = unique_frames('drone'); NU = len(U)
H, W = Y.shape[1:]

@functools.lru_cache(maxsize=64)
def hp(t, ch='Y'):
    X = P[ch]
    f = X[U[t]].astype(np.float32)
    return f - cv2.GaussianBlur(f, (0, 0), 1.5)

@functools.lru_cache(maxsize=16)
def st(t, ch='Y'):
    nb = [u for u in range(t - 3, t + 4) if u != t and 0 <= u < NU]
    med = np.median(np.stack([hp(u, ch) for u in nb]), 0)
    r = hp(t, ch) - med
    f = P[ch][U[t]].astype(np.float32)
    s = cv2.GaussianBlur(f, (0, 0), 3); gx = cv2.Sobel(s, cv2.CV_32F, 1, 0) / 8; gy = cv2.Sobel(s, cv2.CV_32F, 0, 1) / 8
    bad = (np.hypot(gx, gy) > 2) | (f < 12) | (f > 243)
    bad = cv2.dilate(bad.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    r[bad] = 0
    return np.clip(r, -15, 15)

# ---- grid-artifact suppression: whiten by the clip's mean amplitude spectrum and notch codec-grid harmonics ----
_SPEC = None
def _spec():
    global _SPEC
    if _SPEC is None:
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'mean_amp_spec.npy')
        if os.path.exists(p): _SPEC = np.load(p)
        else:
            acc = 0
            for t in range(50, NU - 50, 40): acc = acc + np.abs(np.fft.rfft2(st(t)))
            _SPEC = acc / len(range(50, NU - 50, 40)); np.save(p, _SPEC)
    return _SPEC
def notch_mask(h, w, period=8, width=1):
    ky = np.fft.fftfreq(h) * h; kx = np.fft.rfftfreq(w) * w
    m = np.ones((h, len(kx)), np.float32)
    for k in range(1, period):           # harmonics of 1/period cycles/px  -> index k*N/period
        cy = k * h / period; cx = k * w / period
        m[np.abs(np.abs(ky) - cy) <= width, :] = 0
        if cx <= w / 2: m[:, np.abs(kx - cx) <= width] = 0
    return m
_NM = None
@functools.lru_cache(maxsize=16)
def wst(t, ch='Y'):
    global _NM
    r = st(t, ch); S = _spec()
    if _NM is None: _NM = notch_mask(*r.shape)
    F = np.fft.rfft2(r) / (S + 1e-3 * S.mean()) * _NM
    out = np.fft.irfft2(F, r.shape).astype(np.float32)
    out[r == 0] = 0
    return out

_BM = None
def bmask(h=720, w=960, g=8):
    yy = np.arange(h) % g; xx = np.arange(w) % g
    return ((yy != 0) & (yy != g - 1))[:, None] & ((xx != 0) & (xx != g - 1))[None, :]
@functools.lru_cache(maxsize=24)
def ist(t, ch='Y', g=8):
    """block-interior residual: codec block-boundary rows/cols (y%g, x%g in {0, g-1}) zeroed."""
    r = st(t, ch).copy(); r[~bmask(*r.shape, g)] = 0
    return r
