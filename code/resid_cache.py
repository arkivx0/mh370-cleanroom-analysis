"""Precompute per-frame noise residuals + validity masks for a clip/channel, minus the clip's static (temporal-mean) residual."""
import os, sys, numpy as np
from common import planes, residual, WORK

def build(name, ch='Y', method='gauss'):
    m, P = planes(name)
    X = P[ch]; n, h, w = X.shape
    rp = os.path.join(WORK, f'{name}_{ch}_{method}_res.f16'); mp = os.path.join(WORK, f'{name}_{ch}_{method}_mask.u8')
    if os.path.exists(mp):
        return (np.memmap(rp, np.float16, 'r', shape=(n, h, w)), np.memmap(mp, np.uint8, 'r', shape=(n, h, w)))
    R = np.memmap(rp + '.tmp', np.float16, 'w+', shape=(n, h, w)); M = np.memmap(mp + '.tmp', np.uint8, 'w+', shape=(n, h, w))
    s = np.zeros((h, w), np.float64); c = np.zeros((h, w), np.float64)
    for t in range(n):
        r, v = residual(np.ascontiguousarray(X[t]), method)
        R[t] = r; M[t] = v; s += r * v; c += v
    static = (s / np.maximum(c, 1)).astype(np.float32)
    for t in range(n):
        R[t] = (R[t].astype(np.float32) - static) * M[t]
    R.flush(); M.flush(); del R, M
    os.rename(rp + '.tmp', rp); os.rename(mp + '.tmp', mp)
    np.save(os.path.join(WORK, f'{name}_{ch}_{method}_static.npy'), static)
    return build(name, ch, method)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'Y', sys.argv[3] if len(sys.argv) > 3 else 'gauss')
