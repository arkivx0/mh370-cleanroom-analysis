"""Collapse held/duplicated frames: keep the first frame of each run whose mean |dY| vs previous frame < TAU."""
import os, numpy as np
from common import planes, WORK
TAU = 0.1
def unique_frames(name):
    p = os.path.join(WORK, f'{name}_uniq.npy')
    if os.path.exists(p): return np.load(p)
    m, P = planes(name); Y = P['Y']
    d = np.array([np.abs(Y[t].astype(np.int16) - Y[t + 1]).mean() for t in range(m['n'] - 1)])
    u = np.concatenate([[0], np.where(d >= TAU)[0] + 1])
    np.save(p, u); np.save(os.path.join(WORK, f'{name}_consec_diff.npy'), d)
    return u
if __name__ == '__main__':
    from common import CLIPS
    for k in CLIPS:
        u = unique_frames(k); n = planes(k)[0]['n']
        print(f'{k}: {n} frames -> {len(u)} unique ({len(u)/n:.2f})')
