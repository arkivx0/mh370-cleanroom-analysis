import numpy as np, cv2, sys
from res import st
rng = np.random.default_rng(1)
for (bw, bh) in [(16,16),(32,32),(16,64),(64,16),(48,48)]:
    out = {}
    for L in [32, 29, 35, 64]:
        mx = []; offs = []
        for t in [300, 700, 1100, 1500]:
            a, b = st(t), st(t+L)
            for k in range(25):
                y0 = int(rng.integers(0, 720-bh)//8*8); x0 = int(rng.integers(0, 960-bw)//8*8)
                tpl = a[y0:y0+bh, x0:x0+bw]
                if (tpl != 0).mean() < .8: continue
                r = cv2.matchTemplate(b, tpl, cv2.TM_CCOEFF_NORMED)
                _, mv, _, ml = cv2.minMaxLoc(r); mx.append(mv); offs.append(((ml[0]-x0)%8, (ml[1]-y0)%8))
        offs = np.array(offs); mx = np.array(mx)
        out[L] = (np.median(mx), np.percentile(mx, 90), np.mean((offs==0).all(1)))
    print((bw,bh), {L: tuple(round(float(x),3) for x in v) for L, v in out.items()})
