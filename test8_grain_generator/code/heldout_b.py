"""Held-out test B: epoch constancy. In each 64-frame window the lag-64 strip map is learned from EVEN frames only (per strip:
modal target among confident even-frame matches) and predicts the best-match position (argmax over all 953 positions, no
threshold) of the same strip in ODD frames. Controls: map learned in a window 3 windows (192 frames) away; learned map with
targets shuffled across strips; same procedure at non-cycle lag 61."""
import numpy as np, json
from collections import Counter
d = np.load('../data/map8.npz'); R = d['R']; X0 = np.array(d['X0']); LAGS = list(d['LAGS'])
s = np.nan_to_num(R[..., 1], nan=0); s[np.abs(np.nan_to_num(R[..., 2], nan=0)) > 1e3] = 0; xb = R[..., 0]
THR = 0.30; rng = np.random.default_rng(5)
def learn(lo, hi, li):
    m = {}
    for j in range(len(X0)):
        v = [int(xb[t, li, j]) for t in range(lo, hi, 2) if s[t, li, j] > THR]
        if len(v) >= 2:
            c = Counter(v).most_common(1)[0]
            if c[1] >= 2: m[j] = c[0]
    return m
def score(m, lo, hi, li):
    ok = n = 0
    for j, tx in m.items():
        for t in range(lo + 1, hi, 2): n += 1; ok += abs(xb[t, li, j] - tx) <= 1
    return ok, n
res = {k: [0, 0] for k in ('same_window', 'distant_window', 'shuffled', 'lag61_same_window')}
wins = list(range(380, 1460, 64))
for w in wins:
    m = learn(w, w + 64, 1)
    if not m: continue
    o = wins[(wins.index(w) + 3) % len(wins)]; md = learn(o, o + 64, 1)
    for k, mm in [('same_window', m), ('distant_window', {j: v for j, v in md.items() if j in m}),
                  ('shuffled', dict(zip(m.keys(), rng.permutation(list(m.values())))))]:
        a, b = score(mm, w, w + 64, 1); res[k][0] += a; res[k][1] += b
    li = LAGS.index(61); a, b = score(learn(w, w + 64, li), w, w + 64, li); res['lag61_same_window'][0] += a; res['lag61_same_window'][1] += b
out = {k: dict(hits=int(a), trials=int(b), rate=round(a / max(b, 1), 4)) for k, (a, b) in res.items()}
out['chance_rate_pm1px'] = round(3 / 953, 4)
print(json.dumps(out, indent=1)); json.dump(out, open('../data/heldout_B.json', 'w'), indent=1)
