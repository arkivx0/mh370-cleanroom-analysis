"""Held-out test A (no generator available): transitivity/composition of the measured map.
Lag-64 strip map (t->t+64, thresholded) composed with an UNTHRESHOLDED best match (t+64->t+128) predicts where each strip of
frame t lands in frame t+128. Scored on the independent direct comparison t vs t+128 (argmax over all 953 positions).
Controls: shuffled chains (another strip's prediction in the same frame), random positions."""
import os; os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np, json
from multiprocessing import Pool
from res import st, NU
from stripmap import strip_scores
WS = 8; X0 = np.arange(0, 953, 8); THR = 0.357
def rows(a, b, xs): return strip_scores(a, b, WS, [int(x) for x in xs])
def job(t):
    rng = np.random.default_rng(t)
    a, b, c = st(t), st(t+64), st(t+128)
    S = rows(a, b, X0); hit = np.where(S.max(1) > THR)[0]
    if len(hit) == 0: return []
    x1 = S.argmax(1)[hit]; xs = X0[hit]; x2 = rows(b, c, x1).argmax(1); Sac = rows(a, c, xs); out = []
    for k in range(len(hit)):
        row = Sac[k]; best = row.argmax()
        sh = x2[(k + 1) % len(hit)] if len(hit) > 1 else rng.integers(0, len(row)); rnd = rng.integers(0, len(row))
        out.append(dict(t=t, x=int(xs[k]), x1=int(x1[k]), pred=int(x2[k]), best=int(best), s_pred=float(row[x2[k]]), s_shuf=float(row[sh]),
                        s_rand=float(row[rnd]), hit_pred=bool(abs(best - x2[k]) <= 1), hit_shuf=bool(abs(best - sh) <= 1), hit_rand=bool(abs(best-rnd) <= 1)))
    return out
if __name__ == '__main__':
    T = [t for t in range(380, 1460, 2) if t + 128 < NU]
    with Pool(8) as p: A = sum(p.map(job, T, chunksize=4), [])
    summ = {k: dict(n=len(A), argmax_hit_rate=float(np.mean([r['hit_'+k] for r in A])), mean_score=float(np.mean([r['s_'+k] for r in A]))) for k in ('pred', 'shuf', 'rand')}
    json.dump(dict(summary=summ, rows=A), open('../data/heldout_A.json', 'w')); print(json.dumps(summ, indent=1))
