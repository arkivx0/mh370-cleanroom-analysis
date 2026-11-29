"""Test 3: does the noise residual near the plane move WITH the plane, stay fixed to the frame, or move with the background?
For unique-frame pairs (t, t+L), L=1..4, we compare residual patches under three alignments:
  fixed  : same frame coordinates
  bg     : shifted by the global background motion (phase correlation on the frame with the plane area blanked)
  plane  : shifted by the tracked plane displacement
Regions: 'body' = 28x28 box centred on the plane (unmasked high-pass, so plane structure also contributes),
         'ring' = 10..36 px annulus around the plane (structure-masked residual), 'far' = rest of frame (structure-masked).
Only pairs where the plane moves >=3 px relative to BOTH the frame and the background are used, so the alignments differ.
Usage: python test3_track.py CLIP INIT_FRAME X Y [LMAX]"""
import os, sys, json, numpy as np, cv2
from common import planes, OUT
from uniq import unique_frames
from resid_cache import build

CLIP = sys.argv[1]; F0 = int(sys.argv[2]); X0 = int(sys.argv[3]); Y0 = int(sys.argv[4]); LMAX = int(sys.argv[5]) if len(sys.argv) > 5 else 4
m, P = planes(CLIP); Yp = P['Y']; U = unique_frames(CLIP); R, M = build(CLIP, 'Y')
h, w = m['h'], m['w']
TS = 12; SEARCH = 40

def hp(img, s=1.5):
    f = img.astype(np.float32); return f - cv2.GaussianBlur(f, (0, 0), s)

def track():
    k0 = int(np.searchsorted(U, F0)); pos = {}
    for direction in (1, -1):
        x, y = X0, Y0; k = k0; tpl = None
        while 0 <= k < len(U):
            img = cv2.GaussianBlur(np.ascontiguousarray(Yp[U[k]]).astype(np.float32), (0, 0), 1)
            if tpl is None:
                # refine init on local brightness peak of a band-passed image
                bp = cv2.GaussianBlur(img, (0, 0), 1.5) - cv2.GaussianBlur(img, (0, 0), 6)
                y1, y2, x1, x2 = max(0, y-15), min(h, y+16), max(0, x-15), min(w, x+16)
                yy, xx = np.unravel_index(np.argmax(bp[y1:y2, x1:x2]), (y2-y1, x2-x1)); x, y = x1 + xx, y1 + yy
                tpl = img[y-TS:y+TS+1, x-TS:x+TS+1].copy(); pos[int(U[k])] = (x, y, 1.0); k += direction; continue
            y1, y2, x1, x2 = max(0, y-TS-SEARCH), min(h, y+TS+SEARCH+1), max(0, x-TS-SEARCH), min(w, x+TS+SEARCH+1)
            win = img[y1:y2, x1:x2]
            if win.shape[0] <= tpl.shape[0] or win.shape[1] <= tpl.shape[1]: break
            c = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(c)
            if sc < 0.6: break
            x, y = x1 + loc[0] + TS, y1 + loc[1] + TS
            if not (TS + 40 <= x < w - TS - 40 and TS + 40 <= y < h - TS - 40): break
            tpl = 0.7 * tpl + 0.3 * img[y-TS:y+TS+1, x-TS:x+TS+1]; pos[int(U[k])] = (int(x), int(y), float(sc)); k += direction
    return pos

def bg_shift(fa, fb, pa, pb):
    a = hp(Yp[fa], 3).copy(); b = hp(Yp[fb], 3).copy()
    for img, (x, y) in ((a, pa), (b, pb)): img[max(0, y-50):y+51, max(0, x-50):x+51] = 0
    win = cv2.createHanningWindow((w, h), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(a, b, win)
    return int(round(dx)), int(round(dy)), float(resp)

def patch_ncc(A, B, MA, MB, cx, cy, sx, sy, region, rin=10, rout=36, use_mask=True):
    yy, xx = np.mgrid[0:h, 0:w]
    if region == 'body':
        sel = (np.abs(xx - cx) <= 14) & (np.abs(yy - cy) <= 14)
    elif region == 'ring':
        d = np.hypot(xx - cx, yy - cy); sel = (d >= rin) & (d <= rout)
    else:
        sel = np.hypot(xx - cx, yy - cy) > 60
    ys, xs = np.where(sel); ys2, xs2 = ys + sy, xs + sx
    ok = (ys2 >= 0) & (ys2 < h) & (xs2 >= 0) & (xs2 < w); ys, xs, ys2, xs2 = ys[ok], xs[ok], ys2[ok], xs2[ok]
    if use_mask:
        v = (MA[ys, xs] > 0) & (MB[ys2, xs2] > 0); ys, xs, ys2, xs2 = ys[v], xs[v], ys2[v], xs2[v]
    if len(ys) < 100: return np.nan
    a = A[ys, xs]; b = B[ys2, xs2]; a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a*a).sum() * (b*b).sum()) + 1e-9))

if __name__ == '__main__':
    pos = track(); fr = sorted(pos)
    print(f'{CLIP}: tracked {len(fr)} unique frames ({fr[0]}..{fr[-1]})')
    rows = []
    for i, fa in enumerate(fr):
        for L in range(1, LMAX + 1):
            if i + L >= len(fr): break
            fb = fr[i + L]
            if np.searchsorted(U, fb) - np.searchsorted(U, fa) != L: continue
            (xa, ya, _), (xb, yb, _) = pos[fa], pos[fb]
            px, py = xb - xa, yb - ya
            bx, by, resp = bg_shift(fa, fb, (xa, ya), (xb, yb))
            if np.hypot(px, py) < 3 or np.hypot(px - bx, py - by) < 3: continue
            A = R[fa].astype(np.float32); B = R[fb].astype(np.float32)
            HA = hp(Yp[fa]); HB = hp(Yp[fb])
            row = dict(fa=int(fa), fb=int(fb), L=L, plane_shift=(int(px), int(py)), bg_shift=(int(bx), int(by)), bg_resp=resp)
            for reg in ('body', 'ring', 'far'):
                for name, (sx, sy) in (('fixed', (0, 0)), ('bg', (bx, by)), ('plane', (px, py))):
                    if reg == 'body':
                        row[f'{reg}_{name}'] = patch_ncc(HA, HB, None, None, xa, ya, sx, sy, reg, use_mask=False)
                    else:
                        row[f'{reg}_{name}'] = patch_ncc(A, B, M[fa], M[fb], xa, ya, sx, sy, reg)
                # alignment-peak sharpness: smooth plane structure barely changes under a 1-px offset, fine grain does
                    if name == 'plane':
                        offs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
                        if reg == 'body':
                            o = [patch_ncc(HA, HB, None, None, xa, ya, sx+ox, sy+oy, reg, use_mask=False) for ox, oy in offs]
                        else:
                            o = [patch_ncc(A, B, M[fa], M[fb], xa, ya, sx+ox, sy+oy, reg) for ox, oy in offs]
                        row[f'{reg}_plane_sharp'] = row[f'{reg}_plane'] - float(np.nanmean(o))
            rows.append(row)
    os.makedirs(f'{OUT}/test3', exist_ok=True)
    json.dump(dict(track={str(k): v for k, v in pos.items()}, rows=rows), open(f'{OUT}/test3/{CLIP}.json', 'w'), default=float)
    print(f'usable pairs: {len(rows)}')
    for reg in ('body', 'ring', 'far'):
        for L in sorted(set(r['L'] for r in rows)) + ['all']:
            rr = [r for r in rows if L == 'all' or r['L'] == L]
            s = ' '.join(f"{n}={np.nanmean([r[f'{reg}_{n}'] for r in rr]):+.4f}" for n in ('fixed', 'bg', 'plane'))
            d = np.array([r[f'{reg}_plane'] - max(r[f'{reg}_fixed'], r[f'{reg}_bg']) for r in rr]); d = d[np.isfinite(d)]
            t = d.mean() / (d.std() / np.sqrt(len(d))) if len(d) > 2 else np.nan
            sh = np.array([r.get(f'{reg}_plane_sharp', np.nan) for r in rr]); sh = sh[np.isfinite(sh)]
            print(f'{reg:4s} L={L}: n={len(rr):3d} {s}  plane-minus-best-other={d.mean():+.4f} (t={t:.1f})  plane-peak-sharpness={sh.mean():+.4f} (sd {sh.std():.4f})')
