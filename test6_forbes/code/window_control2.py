"""Same as window_control.py but on the windows where the whole plane is visible (it is only fully in frame at ~35-53 s and ~101-120 s).
Each window pair: A in [sa, sa+1] s, B in [sa+2, sa+3] s, all combinations, best raw_ncc among registered pairs (the Test 2b 'disputed' statistic).

Run from the repo root:  python3 test6_forbes/code/window_control2.py
Requires the Test 1–3 decode cache in work/ (see TESTS_1-3.md). Writes test6_forbes/out/window_control2.json.
"""
import os, sys, json, time, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import test2b_pair as T
from concurrent.futures import ProcessPoolExecutor
FPS = 24.0
W = [45.5, 46.0, 46.5, 47.0, 47.5, 101.0, 101.5, 102.0, 102.5, 103.0]
OUT_JSON = os.path.join(ROOT, 'test6_forbes', 'out', 'window_control2.json')
if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    t0 = time.time(); vis = [i for i in T.U.tolist() if T.plane_mask(np.ascontiguousarray(T.Y[i])) is not None]
    out = []
    with ProcessPoolExecutor(7) as ex:
        for s in W:
            A = [a for a in vis if s <= a/FPS <= s+1]; B = [b for b in vis if s+2 <= b/FPS <= s+3]
            pairs = [(a, b) for a in A for b in B if not (a == 1083 and b == 1132)]
            R = [r for r in ex.map(T.register, pairs, chunksize=4) if r]
            if not R: print('window', s, 'no pairs', flush=True); continue
            best = max(R, key=lambda r: r['raw_ncc']); n99 = sum(r['raw_ncc'] >= 0.99 for r in R); n9 = sum(r['raw_ncc'] >= 0.9 for r in R)
            out.append(dict(start=s, n_pairs=len(pairs), best=best, n_ge_090=int(n9), n_ge_099=int(n99)))
            print(f'window {s:5.1f}s pairs={len(pairs):3d} best raw_ncc={best["raw_ncc"]:.4f} tm={best["tm_score"]:.4f} scale={best["scale"]:.2f} ({best["a"]}->{best["b"]}) n>=0.9: {n9} n>=0.99: {n99}  t={time.time()-t0:.0f}s', flush=True)
            json.dump(out, open(OUT_JSON, 'w'), indent=1)
