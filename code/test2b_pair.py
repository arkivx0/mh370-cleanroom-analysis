"""Test 2b (revised after test2 v1 registration failed on the disputed window - see README).
Registration by brute-force scale search: plane bbox patch from A (from the Otsu mask, padded 6 px) is resized over
scales 0.70..1.45 (step 0.01) and template-matched (TM_CCOEFF_NORMED, blurred Y) inside B; best scale+shift kept,
then sub-pixel refined with ECC (affine) inside the plane box. Only pairs with post-registration raw NCC >= 0.90 count
as 'registered' (same rule for every group). Grain comparison = NCC of Gaussian high-pass residuals inside the plane
body (eroded mask) and in a 4-20 px ring, after cubic warping. Literal-duplicate test: exact / near-exact full-frame
matches (max|diff|<=3) between any two non-consecutive unique frames."""
import os, json, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from common import planes, OUT
from uniq import unique_frames
m, P = planes('drone'); Y = P['Y']; U = unique_frames('drone'); FPS = 24.0
H, W = m['h'], m['w']

def plane_mask(y):
    b = cv2.GaussianBlur(y, (0, 0), 2)
    _, th = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if th.mean() / 255 > 0.5: return None
    n, lab, st, cen = cv2.connectedComponentsWithStats(th)
    if n < 2: return None
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    x, y0, w, h, area = st[k]
    if area < 1500 or w < 2.2 * h: return None
    if x <= 2 or y0 <= 2 or x + w >= W - 2 or y0 + h >= H - 2: return None   # plane cut by frame edge
    return lab == k, (x, y0, w, h)

def hp(img): f = img.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 1.5)
def ncc(a, b, s):
    a = a[s]; b = b[s]
    if a.size < 200: return np.nan
    a = a - a.mean(); b = b - b.mean(); return float((a*b).sum() / (np.sqrt((a*a).sum()*(b*b).sum()) + 1e-9))

def register(pair):
    ia, ib = pair
    A = np.ascontiguousarray(Y[ia]).astype(np.float32); B = np.ascontiguousarray(Y[ib]).astype(np.float32)
    pa = plane_mask(A.astype(np.uint8)); pb = plane_mask(B.astype(np.uint8))
    if pa is None or pb is None: return None
    x, y, w, h = pa[1]; x1, y1 = max(0, x-6), max(0, y-6); x2, y2 = min(W, x+w+6), min(H, y+h+6)
    Ab = cv2.GaussianBlur(A, (0, 0), 1); Bb = cv2.GaussianBlur(B, (0, 0), 1)
    tpl0 = Ab[y1:y2, x1:x2]; best = (-2, None)
    for s in np.arange(0.70, 1.451, 0.01):
        t = cv2.resize(tpl0, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        if t.shape[0] >= H or t.shape[1] >= W: continue
        c = cv2.matchTemplate(Bb, t, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(c)
        if sc > best[0]: best = (sc, (s, loc))
    s, (lx, ly) = best[1]
    Wm = np.float32([[s, 0, lx - s*x1], [0, s, ly - s*y1]])          # A -> B
    roi = np.zeros((H, W), np.uint8); roi[max(0, ly-4):ly+int(s*(y2-y1))+4, max(0, lx-4):lx+int(s*(x2-x1))+4] = 1
    Winv = cv2.invertAffineTransform(Wm)
    try:
        _, Winv = cv2.findTransformECC(Ab, Bb, Winv, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), roi, 1)
    except cv2.error:
        pass
    Aw = cv2.warpAffine(A, Winv, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    valid = cv2.warpAffine(np.ones_like(A), Winv, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
    Bw = cv2.warpAffine(B, np.float32([[1, 0, 0.0], [0, 1, 0.0]]), (W, H), flags=cv2.INTER_CUBIC)
    pm = pb[0].astype(np.uint8)
    body = (cv2.erode(pm, np.ones((5, 5), np.uint8)) > 0) & valid
    ring = (cv2.dilate(pm, np.ones((41, 41), np.uint8)) > 0) & ~(cv2.dilate(pm, np.ones((9, 9), np.uint8)) > 0) & valid
    sc = float(np.sqrt(abs(np.linalg.det(cv2.invertAffineTransform(Winv)[:, :2]))))
    return dict(a=int(ia), b=int(ib), ta=ia/FPS, tb=ib/FPS, scale=sc, tm_score=float(best[0]),
                raw_ncc=ncc(Aw, Bw, body), res_ncc=ncc(hp(Aw), hp(Bw), body), ring_ncc=ncc(hp(Aw), hp(Bw), ring))

if __name__ == '__main__':
    rng = np.random.default_rng(99); Ul = U.tolist()
    vis = [i for i in Ul if plane_mask(np.ascontiguousarray(Y[i])) is not None]
    print('unique frames with whole plane segmented:', len(vis), flush=True)
    groups = {'disputed': [(a, b) for a in vis if 44.5 <= a/FPS <= 45.5 for b in vis if 46.5 <= b/FPS <= 47.5]}
    adj = [(vis[k], vis[k+1]) for k in range(len(vis)-1) if vis[k+1] - vis[k] <= 3]
    groups['adjacent'] = [adj[k] for k in rng.choice(len(adj), min(150, len(adj)), replace=False)]
    vv = np.array(vis); r2 = []
    while len(r2) < 200:
        a = int(rng.choice(vv))
        if 43.5 <= a/FPS <= 48.5: continue
        c = vv[(vv >= a + 36) & (vv <= a + 60)]
        if len(c): r2.append((a, int(rng.choice(c))))
    groups['random_2s'] = r2
    groups['random_any'] = [tuple(int(x) for x in rng.choice(vv, 2, replace=False)) for _ in range(200)]
    res = {}
    with ProcessPoolExecutor(7) as ex:
        for g, pairs in groups.items():
            res[g] = [r for r in ex.map(register, pairs, chunksize=4) if r]
            json.dump(res, open(f'{OUT}/test2/test2b_results.json', 'w'))
            print('done', g, len(res[g]), flush=True)
    # literal duplicates
    th = np.stack([cv2.resize(np.ascontiguousarray(Y[i]), (96, 72), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for i in Ul])
    exact = []
    for k in range(len(Ul)):
        d = np.abs(th[k+2:] - th[k]).max(1)
        for j in np.where(d <= 2)[0]:
            i2 = Ul[k+2+j]; md = int(np.abs(Y[Ul[k]].astype(int) - Y[i2]).max())
            if md <= 3: exact.append((Ul[k], i2, md))
    res['literal_duplicates_nonconsecutive'] = exact
    json.dump(res, open(f'{OUT}/test2/test2b_results.json', 'w'))
    for g in groups:
        R = res[g]; Rr = [r for r in R if r['raw_ncc'] >= 0.90]
        print(f'{g:10s} n={len(R)} registered(raw>=0.9)={len(Rr)}')
        for k in ('res_ncc', 'ring_ncc', 'raw_ncc', 'scale'):
            v = np.array([r[k] for r in Rr]) if Rr else np.array([np.nan])
            print(f'    {k:8s} mean={np.nanmean(v):.4f} median={np.nanmedian(v):.4f} p95={np.nanpercentile(v,95):.4f} max={np.nanmax(v):.4f}')
    D = sorted(res['disputed'], key=lambda r: -r['raw_ncc'])[:8]
    print('top disputed pairs by structural fit:'); [print('   ', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}) for r in D]
    print('non-consecutive literal duplicates (max|diff|<=3):', len(exact), exact[:20])
