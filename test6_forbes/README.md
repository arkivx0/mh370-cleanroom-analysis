# Test 6: Ashton Forbes's 2026-11-29 posts (x.com/AshtonForbes/status/2127141736552038568 and thread)

## Claims
- The noise in the two frames does not match ("reverse pixel comparison").
- The debunkers resized one frame and called it a match, but the same plane at a different zoom will look the same anyway.
- The duplicate is a re-encoding error.
- There are no other matching frames in either video.

## Quick checks (drone clip, frame numbers as in Test 2)
1. **Plane size continuity** (largest warm-coloured blob, frames 1070-1145): the camera zooms in steadily.
   - Frame 1083 has a plane area of 64,800 px, between its neighbours (1082: 64,477; 1084: 65,286).
   - Frame 1132 has 87,600 px, between its neighbours (1131: 86,375; 1133: 86,724).
   - Each frame fits its own place in the zoom ramp, and the area ratio 1.35 equals 1.16². So neither frame is a time-displaced duplicate. A re-encode cannot rescale a frame by 1.16.
2. **Window control for "same plane, rescaled, will match anyway"** (code/window_control2.py, out/window_control2.json):
   - The exact Test 2b procedure was run on 10 other window pairs where the whole plane is visible (A in a 1-s window, B in a 1-s window 2 s later, scale search 0.70-1.45, ECC). That is 1,811 pairs.
   - Best structural NCC per window: 0.80-0.955. **No pair reached 0.99.**
   - The disputed pair 1083→1132 scores 0.9912. The next-best pair in its own window scores 0.888.
   - Conclusion: other rescaled frames of the same plane do not match this well, so the objection is tested and does not explain the pair.
3. **Noise inside the plane** (from Test 2b): residual NCC for 1083→1132 is 0.31, below registered control pairs (0.40-0.46). **The fine noise does not match. Forbes is right on that point.**
4. **Keyframes** in the available copies are irregular, about 8-10 s apart, unrelated to the 32/64 unique-frame lag found in Test 1.
5. **Open lead:** pair 1263 (52.6 s) vs 2474 (103.1 s), scale 1.00: template-match score 0.9995, structural NCC 0.9885. This may be another reused plane frame or a natural pose coincidence. It is not verified.

## Reproducing
After the Test 1–3 decode cache is in `work/` (see TESTS_1-3.md), from the repo root:

```sh
python3 test6_forbes/code/window_control2.py
```

The committed `out/window_control2.json` and `out/window_control2.log` are from the original run. The only change to the script in this repo is the output path (it writes `test6_forbes/out/window_control2.json` and adds `code/` to `sys.path` so it can be run from the repo root).
