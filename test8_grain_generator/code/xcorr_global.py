import numpy as np, sys
from res import st, NU
def xc(a, b):
    A = np.fft.rfft2(a); B = np.fft.rfft2(b)
    c = np.fft.irfft2(A.conj() * B, a.shape)
    return c / np.sqrt((a*a).sum() * (b*b).sum())
for t in [100, 600, 1200]:
    for L in [1, 2, 16, 31, 32, 33, 48, 64, 96, 128]:
        if t + L >= NU: continue
        c = xc(st(t), st(t + L)); h, w = c.shape
        flat = np.argsort(c.ravel())[::-1][:6]
        pk = [(int((i // w + h//2) % h - h//2), int((i % w + w//2) % w - w//2), round(float(c.ravel()[i]), 4)) for i in flat]
        print(t, L, 'sd', round(float(c.std()), 5), pk)
