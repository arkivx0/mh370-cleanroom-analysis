"""Test 1: temporal noise repetition at lags 1..64, whole-region and per vertical strip with free horizontal re-placement.
Usage: python test1_lag.py CLIP CH WIDTH [K]
Pre-registered: lags 1-64, K pairs/lag evenly spaced (seeded jitter), null = 400 random far pairs (|dt|>64),
shuffled baseline = partner frame rolled vertically by 96 px (multiple of the 16px macroblock grid) (destroys true alignment, keeps the max-search bias)."""
import os
os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys, json, numpy as np, cv2
from multiprocessing import Pool
from resid_cache import build
from common import OUT

CLIP, CH, W = sys.argv[1], sys.argv[2], int(sys.argv[3])
K = int(sys.argv[4]) if len(sys.argv) > 4 else 48
LAGS = list(range(1, 65)); MINVALID = 0.5
ROLL = 96  # changed from 97 during benchmarking: a non-multiple of 16 breaks codec block-grid alignment and biases the baseline low
R, M = build(CLIP, CH)
n, h, w = R.shape
if CH != 'Y': W = max(4, W // 2)  # chroma planes are half resolution

def pair_stats(t1, t2):
    a = R[t1].astype(np.float32); b = R[t2].astype(np.float32)
    ma = M[t1] > 0; mb = M[t2] > 0
    both = ma & mb
    whole = float((a[both] * b[both]).sum() / np.sqrt((a[both]**2).sum() * (b[both]**2).sum() + 1e-12))
    br = np.roll(b, ROLL, axis=0)
    out = {'whole': whole, 'strip_max': [], 'strip_same': [], 'shuf_max': [], 'dx': []}
    x0s = np.array([x0 for x0 in range(0, w - W + 1, W) if ma[:, x0:x0+W].mean() >= MINVALID and a[:, x0:x0+W].any()])
    if len(x0s) == 0: return out | {'strip_max_mean': np.nan, 'strip_same_mean': np.nan, 'shuf_max_mean': np.nan}
    nd = w - W + 1
    tn = np.sqrt(np.array([(a[:, x0:x0+W]**2).sum() for x0 in x0s]))[:, None]
    for bb, key in ((b, 'strip_max'), (br, 'shuf_max')):
        G = a.T @ bb                     # G[c1, c2] = sum_y a[y,c1] b[y,c2]
        acc = np.zeros((len(x0s), nd), np.float32)
        for c in range(W):
            acc += G[x0s + c][:, c:c + nd]
        wn = np.sqrt(np.convolve((bb**2).sum(0), np.ones(W), 'valid'))[None, :]
        cc = acc / (tn * wn + 1e-9)
        j = cc.argmax(1)
        out[key] = cc[np.arange(len(x0s)), j].tolist()
        if key == 'strip_max':
            out['strip_same'] = cc[np.arange(len(x0s)), x0s].tolist(); out['dx'] = (j - x0s).tolist()
    for k in ('strip_max', 'strip_same', 'shuf_max'):
        out[k + '_mean'] = float(np.mean(out[k])) if out[k] else np.nan
    return out

def job(args):
    t1, t2 = args
    s = pair_stats(t1, t2)
    return dict(t1=t1, t2=t2, whole=s['whole'], strip_max=s['strip_max_mean'], strip_same=s['strip_same_mean'],
                shuf_max=s['shuf_max_mean'], frac_hi=None, dx=s['dx'], strip_vals=s['strip_max'])

if __name__ == '__main__':
    rng = np.random.default_rng(12345)
    jobs = []
    for L in LAGS:
        base = np.linspace(0, n - 65, K).astype(int)
        t1s = np.clip(base + rng.integers(0, max(1, (n - 65) // K), K), 0, n - 65)
        jobs += [(int(t), int(t + L)) for t in t1s]
    nul = []
    while len(nul) < 400:
        t1, t2 = rng.integers(0, n, 2)
        if abs(int(t1) - int(t2)) > 64: nul.append((int(t1), int(t2)))
    with Pool(7) as p:
        res = p.map(job, jobs + nul, chunksize=4)
    lagres, nullres = res[:len(jobs)], res[len(jobs):]
    for r, (t1, t2) in zip(lagres, jobs): r['lag'] = t2 - t1
    os.makedirs(f'{OUT}/test1', exist_ok=True)
    json.dump(dict(clip=CLIP, ch=CH, W=W, K=K, n=n, lag=lagres, null=nullres), open(f'{OUT}/test1/{CLIP}_{CH}_w{W}.json', 'w'))
    # summary
    nm = {k: np.array([r[k] for r in nullres]) for k in ('whole', 'strip_max', 'strip_same', 'shuf_max')}
    print(f'{CLIP} {CH} W={W} K={K} null strip_max {np.nanmean(nm["strip_max"]):.4f}±{np.nanstd(nm["strip_max"]):.4f} shuf {np.nanmean(nm["shuf_max"]):.4f} whole {np.nanmean(nm["whole"]):.4f}±{np.nanstd(nm["whole"]):.4f}')
    for L in LAGS:
        rr = [r for r in lagres if r['lag'] == L]
        line = f'L={L:2d}'
        for k in ('whole', 'strip_max', 'strip_same', 'shuf_max'):
            v = np.array([r[k] for r in rr]); z = (np.nanmean(v) - np.nanmean(nm[k])) / (np.nanstd(nm[k]) / np.sqrt(np.isfinite(v).sum()))
            line += f' {k}={np.nanmean(v):.4f}(z={z:6.1f})'
        print(line)
