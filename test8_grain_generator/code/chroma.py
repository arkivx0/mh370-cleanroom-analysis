"""Does chroma noise follow the same strip map as luma (window unique frames 925-987, lag 64)? Cb/Cr are half resolution."""
import numpy as np, json
from res import st
from stripmap import strip_scores
pairs = {16: 640, 32: 640, 152: 384, 280: 128, 320: 48, 368: -48, 408: -128, 536: -384, 664: -640}
out = {}
for ch in ('Y', 'Cb', 'Cr'):
    f = 1 if ch == 'Y' else 2; sp, sr = [], []
    for t in range(927, 985, 2):
        a, b = st(t, ch), st(t + 64, ch); xs = [x // f for x in pairs]; S = strip_scores(a, b, 8 // f, xs)
        for k, x in enumerate(pairs): sp.append(S[k, (x + pairs[x]) // f]); sr.append(np.median(S[k]))
    out[ch] = dict(score_at_luma_map=float(np.mean(sp)), median_elsewhere=float(np.mean(sr)))
print(json.dumps(out, indent=1)); json.dump(out, open('../data/chroma_check.json', 'w'), indent=1)
