import numpy as np
from res import st
from stripmap import strip_scores
t, L = 964, 64
a, b = st(t), st(t+L)
for Ws, step in [(16, 16), (8, 8)]:
    X0 = list(range(0, 960-Ws+1, step)); S = strip_scores(a, b, Ws, X0)
    j = S.argmax(1); v = S.max(1)
    srt = np.sort(S, 1); z = (v - np.median(S,1)) / (1.4826*np.median(np.abs(S - np.median(S,1)[:,None]),1))
    print(f'Ws={Ws}:', ' '.join(f'{x}->{jj}({zz:.0f})' for x, jj, zz in zip(X0, j, z) if zz > 5))
# halves
for half, sl in [('top', slice(0, 360)), ('bot', slice(360, 720))]:
    X0 = list(range(0, 945, 16)); S = strip_scores(a[sl], b[sl], 16, X0); j = S.argmax(1); v = S.max(1)
    z = (v - np.median(S,1)) / (1.4826*np.median(np.abs(S - np.median(S,1)[:,None]),1))
    print(half, ' '.join(f'{x}->{jj}({zz:.0f})' for x, jj, zz in zip(X0, j, z) if zz > 5))
# flipped
S = strip_scores(a, b[:, ::-1].copy(), 16, list(range(0, 945, 16))); print('flipped-content max mean', S.max(1).mean())
