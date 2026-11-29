import numpy as np, cv2, sys
from res import st
t, L, bw, bh = map(int, sys.argv[1:5])
a, b = st(t), st(t+L)
rows = []
for y0 in range(0, 720-bh+1, bh):
    line = []
    for x0 in range(0, 960-bw+1, bw):
        tpl = a[y0:y0+bh, x0:x0+bw]
        if (tpl != 0).mean() < .7: line.append('   ----   '); continue
        r = cv2.matchTemplate(b, tpl, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        r2 = r.copy(); r2[max(0,ml[1]-3):ml[1]+4, max(0,ml[0]-3):ml[0]+4] = -1
        second = r2.max()
        line.append(f'{ml[0]-x0:+4d},{ml[1]-y0:+4d}' + ('*' if mv > second*1.5 else ' '))
    rows.append(' '.join(line))
print('\n'.join(rows))
