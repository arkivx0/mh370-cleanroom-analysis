"""For pair (t, t+L): NCC of every column strip [x0, x0+Ws) of residual(t) against every horizontal position in residual(t+L), dy=0
(optionally dy search). Returns score matrix S[x0, x] (x = target left edge)."""
import numpy as np
from res import st
def strip_scores(a, b, Ws, x0s, dy=0):
    if dy: b = np.roll(b, dy, 0)
    h, w = a.shape; nd = w - Ws + 1
    G = a.T @ b   # w x w
    acc = np.zeros((len(x0s), nd), np.float32)
    for c in range(Ws): acc += G[np.array(x0s) + c][:, c:c+nd]
    tn = np.sqrt(np.array([(a[:, x:x+Ws]**2).sum() for x in x0s]))[:, None]
    wn = np.sqrt(np.convolve((b**2).sum(0), np.ones(Ws), 'valid'))[None, :]
    return acc / (tn * wn + 1e-9)
if __name__ == '__main__':
    import sys
    t = int(sys.argv[1]); L = int(sys.argv[2]); Ws = int(sys.argv[3])
    a, b = st(t), st(t+L)
    x0s = list(range(0, a.shape[1]-Ws+1, 1))
    S = strip_scores(a, b, Ws, x0s)
    j = S.argmax(1); v = S.max(1)
    for x0 in range(0, 960-Ws+1, 4):
        print(x0, j[x0], j[x0]-x0, round(float(v[x0]),3))
