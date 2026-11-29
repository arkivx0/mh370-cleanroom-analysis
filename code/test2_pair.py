"""Test 2: drone clip, ~00:45 vs ~00:47 (paste/rescale dispute).
For each pair (A,B): segment plane (largest bright component), initialise scale from mask-area ratio and shift from
centroids, refine with ECC (affine) on blurred Y, warp A onto B (cubic). Then measure inside B's plane region:
  raw_ncc   : NCC of Y (structure)
  res_ncc   : NCC of high-pass residuals (grain/fine detail), computed AFTER warping, same pipeline for every pair
  halo_ncc  : residual NCC in a 4..20 px ring around the plane (background grain travelling with the plane)
Groups (all unique frames only): 'disputed' = every A in 44.5-45.5 s x every B in 46.5-47.5 s;
'adjacent' = consecutive unique frames anywhere the plane is visible; 'random_2s' = pairs ~2 s apart elsewhere;
'random_any' = random pairs with plane visible. Plus literal-duplicate search over the whole clip."""
import os, json, numpy as np, cv2
from common import planes, OUT
from uniq import unique_frames
m, P = planes('drone'); Y = P['Y']; U = unique_frames('drone'); FPS = 24.0
rng = np.random.default_rng(2024)

def plane_mask(y):
    b = cv2.GaussianBlur(y, (0, 0), 2)
    _, th = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if th.mean() / 255 > 0.5: return None
    n, lab, st, cen = cv2.connectedComponentsWithStats(th)
    if n < 2: return None
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); area = st[k, cv2.CC_STAT_AREA]
    if area < 1500 or st[k, cv2.CC_STAT_WIDTH] < 2.2 * st[k, cv2.CC_STAT_HEIGHT]: return None  # want an elongated airliner
    return (lab == k), area, cen[k]

def hp(img):
    f = img.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), 1.5)

def ncc(a, b, msk):
    a = a[msk]; b = b[msk]; a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a*a).sum() * (b*b).sum()) + 1e-9))

cache = {}
def pm(i):
    if i not in cache: cache[i] = plane_mask(np.ascontiguousarray(Y[i]))
    return cache[i]

def register(ia, ib):
    pa, pb = pm(ia), pm(ib)
    if pa is None or pb is None: return None
    s = np.sqrt(pb[1] / pa[1]); ca, cb = pa[2], pb[2]
    Wm = np.array([[s, 0, cb[0] - s * ca[0]], [0, s, cb[1] - s * ca[1]]], np.float32)
    A = np.ascontiguousarray(Y[ia]).astype(np.float32); B = np.ascontiguousarray(Y[ib]).astype(np.float32)
    roi = cv2.dilate(pb[0].astype(np.uint8), np.ones((31, 31), np.uint8))
    try:
        # ECC finds warp mapping B coords -> A coords when used with WARP_INVERSE_MAP
        Winv = cv2.invertAffineTransform(Wm)
        _, Winv = cv2.findTransformECC(cv2.GaussianBlur(A, (0, 0), 1), cv2.GaussianBlur(B, (0, 0), 1), Winv, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), roi, 5)
    except cv2.error:
        return None
    Aw = cv2.warpAffine(A, Winv, (A.shape[1], A.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    valid = cv2.warpAffine(np.ones_like(A), Winv, (A.shape[1], A.shape[0]), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
    body = cv2.erode(pb[0].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ring = (cv2.dilate(pb[0].astype(np.uint8), np.ones((41, 41), np.uint8)) > 0) & ~(cv2.dilate(pb[0].astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    body &= valid; ring &= valid
    if body.sum() < 500: return None
    # same Gaussian high-pass applied to B and to the cubic-warped A (warping B too so both get one interpolation pass)
    Bw = cv2.warpAffine(B, np.float32([[1, 0, 0], [0, 1, 0]]), (B.shape[1], B.shape[0]), flags=cv2.INTER_CUBIC)
    scale = float(np.sqrt(abs(np.linalg.det(cv2.invertAffineTransform(Winv)[:, :2]))))
    return dict(a=int(ia), b=int(ib), ta=ia / FPS, tb=ib / FPS, scale=scale,
                raw_ncc=ncc(Aw, Bw, body), res_ncc=ncc(hp(Aw), hp(Bw), body), halo_ncc=ncc(hp(Aw), hp(Bw), ring),
                maxabs_full=int(np.abs(np.ascontiguousarray(Y[ia]).astype(int) - Y[ib]).max()))

if __name__ == '__main__':
    Uset = U.tolist()
    vis = [i for i in Uset if pm(i) is not None]
    print('unique frames with plane segmented:', len(vis), 'of', len(Uset))
    res = {'disputed': [], 'adjacent': [], 'random_2s': [], 'random_any': []}
    A_win = [i for i in vis if 44.5 <= i / FPS <= 45.5]; B_win = [i for i in vis if 46.5 <= i / FPS <= 47.5]
    for a in A_win:
        for b in B_win:
            r = register(a, b); r and res['disputed'].append(r)
    adj = [(vis[k], vis[k + 1]) for k in range(len(vis) - 1) if vis[k + 1] - vis[k] <= 3]
    for k in rng.choice(len(adj), min(200, len(adj)), replace=False):
        r = register(*adj[k]); r and res['adjacent'].append(r)
    vv = np.array(vis)
    tries = 0
    while len(res['random_2s']) < 300 and tries < 3000:
        tries += 1; a = int(rng.choice(vv))
        if 43.5 <= a / FPS <= 48.5: continue
        cands = vv[(vv >= a + 40) & (vv <= a + 56)]
        if len(cands) == 0: continue
        r = register(a, int(rng.choice(cands))); r and res['random_2s'].append(r)
    while len(res['random_any']) < 300:
        a, b = (int(x) for x in rng.choice(vv, 2, replace=False))
        r = register(a, b); r and res['random_any'].append(r)
    # literal duplicate search: non-adjacent unique frames whose 64x48 thumbnails nearly coincide
    th = np.stack([cv2.resize(np.ascontiguousarray(Y[i]), (64, 48), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for i in Uset])
    dups = []
    for k in range(len(Uset)):
        d = np.abs(th[k + 3:] - th[k]).mean(1)
        for j in np.where(d < 0.5)[0]:
            dups.append((Uset[k], Uset[k + 3 + j], float(d[j])))
    res['near_duplicates_nonadjacent'] = dups[:200]; res['n_near_duplicates'] = len(dups)
    os.makedirs(f'{OUT}/test2', exist_ok=True)
    json.dump(res, open(f'{OUT}/test2/test2_results.json', 'w'))
    for g in ('disputed', 'adjacent', 'random_2s', 'random_any'):
        R = res[g]
        for k in ('res_ncc', 'halo_ncc', 'raw_ncc', 'scale'):
            v = np.array([r[k] for r in R])
            print(f'{g:10s} n={len(R):3d} {k:8s} mean={v.mean():.4f} sd={v.std():.4f} p50={np.median(v):.4f} max={v.max():.4f}')
    D = res['disputed']; best = max(D, key=lambda r: r['res_ncc'])
    print('best disputed pair by res_ncc:', best)
    for k in ('res_ncc', 'halo_ncc'):
        for g in ('random_2s', 'random_any', 'adjacent'):
            v = np.array([r[k] for r in res[g]])
            print(f'  {k}: best disputed {best[k]:.4f} -> pct rank among {g}: {100*np.mean(v < best[k]):.1f}%  z={(best[k]-v.mean())/v.std():.2f}')
    print('non-adjacent near-duplicate unique frames:', len(dups), dups[:10])
