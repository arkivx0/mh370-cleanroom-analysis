"""Test 1 v2 (revised AFTER seeing v1, see README): paired design + optional temporal high-pass.
For K fixed start frames t1, evaluate EVERY lag 1..64 (same t1s for all lags), so lag curves can be compared
within-pair. 'Peak score' at lag L = s(L) - median(s over L-3..L+3 excluding L), averaged over t1, reported as
t-statistic across the K start frames. A real repeating-noise cycle at lag P should give a sharp positive peak at P
(and 2P) that a smooth codec/scene decay cannot.
Usage: python test1v2_lag.py CLIP CH W MODE [K]   MODE in {spatial, st}  (st = residual minus median of t±1..3)"""
import os
os.environ['OMP_NUM_THREADS'] = '1'; os.environ['OPENBLAS_NUM_THREADS'] = '1'
import sys, json, numpy as np
from multiprocessing import Pool
from resid_cache import build
from common import OUT, WORK
from uniq import unique_frames

CLIP, CH, W, MODE = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
K = int(sys.argv[5]) if len(sys.argv) > 5 else 40
LAGS = list(range(1, 65)); MINVALID = 0.5; ROLL = 96
R, M = build(CLIP, CH)
n, h, w = R.shape
if CH != 'Y': W = max(4, W // 2)
U = unique_frames(CLIP)   # lags are counted in UNIQUE frames (held duplicates collapsed); added after v1, see README
nu = len(U)

def get(t):
    r = R[U[t]].astype(np.float32); m = M[U[t]] > 0
    if MODE == 'st':
        nb = [U[u] for u in range(t - 3, t + 4) if u != t and 0 <= u < nu]
        stack = np.stack([R[u].astype(np.float32) for u in nb]); ms = np.stack([M[u] > 0 for u in nb])
        r = (r - np.median(stack, 0)); m = m & ms.all(0); r *= m
    return r, m

def strip_stats(a, ma, b):
    x0s = np.array([x0 for x0 in range(0, w - W + 1, W) if ma[:, x0:x0+W].mean() >= MINVALID and a[:, x0:x0+W].any()])
    if len(x0s) == 0: return np.nan, np.nan, np.nan, [], []
    nd = w - W + 1
    tn = np.sqrt(np.array([(a[:, x0:x0+W]**2).sum() for x0 in x0s]))[:, None]
    res = []
    for bb in (b, np.roll(b, ROLL, 0)):
        G = a.T @ bb
        acc = np.zeros((len(x0s), nd), np.float32)
        for c in range(W): acc += G[x0s + c][:, c:c + nd]
        wn = np.sqrt(np.convolve((bb**2).sum(0), np.ones(W), 'valid'))[None, :]
        res.append(acc / (tn * wn + 1e-9))
    cc, cs = res
    j = cc.argmax(1); i = np.arange(len(x0s))
    return float(cc[i, j].mean()), float(cc[i, x0s].mean()), float(cs.max(1).mean()), (j - x0s).tolist(), cc[i, j].tolist()

def job(args):
    t1, partners = args
    a, ma = get(t1); out = []
    for t2 in partners:
        b, mb = get(t2); both = ma & mb
        whole = float((a[both] * b[both]).sum() / np.sqrt((a[both]**2).sum() * (b[both]**2).sum() + 1e-12))
        smax, ssame, sshuf, dx, sv = strip_stats(a, ma, b)
        out.append(dict(t1=t1, t2=t2, whole=whole, strip_max=smax, strip_same=ssame, shuf_max=sshuf, dx=dx, sv=sv))
    return out

if __name__ == '__main__':
    rng = np.random.default_rng(777)
    lo = 3; hi = nu - 65 - 3
    t1s = np.linspace(lo, hi, K).astype(int)
    jobs = []
    for t in t1s:
        far = [int(u) for u in rng.integers(3, nu - 3, 40) if abs(int(u) - t) > 64][:8]
        jobs.append((int(t), [int(t + L) for L in LAGS] + far))
    with Pool(7) as p: res = p.map(job, jobs, chunksize=1)
    keys = ('whole', 'strip_max', 'strip_same', 'shuf_max')
    S = {k: np.array([[r[k] for r in rr[:64]] for rr in res]) for k in keys}       # K x 64
    N = {k: np.array([r[k] for rr in res for r in rr[64:]]) for k in keys}
    tag = f'{CLIP}_{CH}_w{W}_{MODE}'
    os.makedirs(f'{OUT}/test1v2', exist_ok=True)
    np.savez(f'{OUT}/test1v2/{tag}.npz', t1s=t1s, **{f'S_{k}': S[k] for k in keys}, **{f'N_{k}': N[k] for k in keys},
             dx=np.array([json.dumps(r['dx']) for rr in res for r in rr[:64]]),
             sv=np.array([json.dumps(r['sv']) for rr in res for r in rr[:64]]), svnull=np.array([json.dumps(r['sv']) for rr in res for r in rr[64:]]),
             U=U)
    # strip-level outlier rate: fraction of strips whose best match exceeds the 99.9th pct of far-pair strip values
    nullv = np.concatenate([np.array(r['sv']) for rr in res for r in rr[64:] if len(r['sv'])])
    thr = np.percentile(nullv, 99.9)
    F = np.array([[np.mean(np.array(r['sv']) > thr) if len(r['sv']) else np.nan for r in rr[:64]] for rr in res])
    S['frac_hi'] = F; np.save(f'{OUT}/test1v2/{tag}_frac_hi.npy', F)
    print(f'strip null 99.9pct={thr:.4f}; frac of strips above it, mean over t1, by lag: ' + ' '.join(f'{L}:{v:.3f}' for L, v in zip(LAGS, np.nanmean(F, 0))))
    print(f'== {tag}  K={K} n={n} unique={nu}')
    print('null(far pairs) mean±sd: ' + '  '.join(f'{k}={np.nanmean(N[k]):.4f}±{np.nanstd(N[k]):.4f}' for k in keys))
    for k in ('whole', 'strip_max', 'frac_hi'):
        X = S[k]; pk = np.full_like(X, np.nan)
        for L in range(64):
            nb = [j for j in range(max(0, L - 3), min(64, L + 4)) if j != L]
            pk[:, L] = X[:, L] - np.nanmedian(X[:, nb], 1)
        m = np.nanmean(pk, 0); se = np.nanstd(pk, 0) / np.sqrt(np.isfinite(pk).sum(0)); tt = m / se
        zfar = (np.nanmean(X, 0) - np.nanmean(N[k])) / (np.nanstd(N[k]) / np.sqrt(K)) if k in N else np.full(64, np.nan)
        order = np.argsort(-tt)[:5]
        print(f'[{k}] top peak-scores (lag: peak, t): ' + ', '.join(f'{LAGS[i]}: {m[i]:+.4f}, t={tt[i]:.1f}' for i in order))
        print(f'[{k}] mean by lag: ' + ' '.join(f'{L}:{v:.3f}' for L, v in zip(LAGS, np.nanmean(X, 0))))
        print(f'[{k}] z vs far-pair null at L=16,24,31,32,33,48,64: ' + ' '.join(f'{L}:{zfar[L-1]:.1f}' for L in (16, 24, 31, 32, 33, 48, 64)))
