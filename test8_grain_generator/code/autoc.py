import numpy as np
from res import st
acc = 0
for t in range(200, 1800, 100):
    a = st(t); A = np.fft.rfft2(a); acc = acc + np.fft.irfft2(A.conj() * A, a.shape) / (a*a).sum()
c = acc / 16; h, w = c.shape
c2 = np.fft.fftshift(c)
cy, cx = h//2, w//2
m = c2.copy(); m[cy-3:cy+4, cx-3:cx+4] = 0
idx = np.argsort(m.ravel())[::-1][:15]
print('sd', m.std(), [(int(i//w-cy), int(i%w-cx), round(float(m.ravel()[i]),4)) for i in idx])
print('row0 (dy=0) dx 0..20:', np.round(c2[cy, cx:cx+21], 3))
print('col0 (dx=0) dy 0..20:', np.round(c2[cy:cy+21, cx], 3))
