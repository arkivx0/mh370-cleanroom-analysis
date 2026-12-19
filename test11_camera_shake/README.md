# Test 11: drone camera shake and the pre-flash orb spacing, checked against @OMApproach

**Claims tested** (@OMApproach, X, video post https://x.com/OMApproach/status/2134026818852143414):
1. In the drone (thermal) clip's first 10 s (240 frames), the wing's vertical position moves over a **4.64 px** range and
   correlates at **r = 0.981** with an After Effects CS6 \`wiggle(12, 1)\` curve (r = 0.294 when shifted by 1 frame). The
   reference curve is credited in the video to **Mick West**.
2. In the last 1/8 s before the flash (F 1274–1277), the spacing between the orbs shrinks **39%** (423 → 375 → 315 → 257 px)
   while the jet's bright outline narrows only **7%** (246 → 230 px).

**Verdict: the pixel measurements hold up; the AE CS6 match is not independently verified here.**
- The wing edge moves over **4.76 px** in frames 0–239 (his 4.64 px), as a **rigid vertical shift** of the picture: left and
  right halves of the wing edge correlate at **r = 0.991**, and the wing and nose move together (+3.14 / +3.16 px) while the
  reticle overlay stays put (+0.04 px).
- The pre-flash orb spacing is **426.3 → 372.8 → 314.5 → 258.3 px (−39.4%)**, matching his series almost exactly; the jet
  width goes 258 → 245 px (**−5.0%**, vs his −7%).
- The r = 0.981 match to AE CS6 \`wiggle(12, 1)\` **cannot be reproduced without After Effects CS6**: its random generator is
  closed-source, and the curve OMApproach compared against was exported by Mick West. Our own spectrum check is consistent
  with a jittery, high-frequency shake, but it does not identify the generator.

Clean-room: all code here is original (\`code/\`). OMApproach's post was used only as the source of the claims (numbers read
off his video). No debunker write-up, curve or code was used.

## Input
| file | source | SHA-256 |
|---|---|---|
| ny_h265-lossless-uav-capture-regicide-anon.mp4 (1280×720, 24 fps) | see FOOTAGE.md | cfab74650c0a5fdf2558c64b9ebb097560cd0588e6774c73590eab57d71f201f |

No video is included in this folder.

## Method (\`code/camera_shake.py\`)
**Camera shake, frames 0–239.**
- *Wing edge:* in the green channel (the wing is bright green), for each column x = 350–1049 find the sub-pixel row where
  the value drops through level 100 at the wing's lower edge, and average over columns. Left half (350–699) and right half
  (700–1049) are also tracked separately.
- *Nose:* phase correlation of the green channel in the nose region (y 230–660, x 165–330) against frame 0.
- *Reticle:* locate the top-left reticle corner bracket on the 240-frame mean (x 434, y 179). Average the 30 frames with the
  highest wing position and the 30 with the lowest, and measure the bracket's vertical shift between the two averages by
  sub-pixel peak fitting.
- *Spectrum:* Hann-windowed power spectrum of the wing trace, share of power per 2 Hz band, turning points and
  zero-crossings.

**Pre-flash orb spacing, F 1274–1277.**
- Orb centres are intensity-weighted centroids on B + 1.5·G, searched in a window above the jet (y 60–235, x 300–520) and
  one below it (y 415–660, x 380–600), so the jet's own bright pixels cannot be picked.
- Jet width is the horizontal span of pixels with G > 80 inside the picture area (x 160–1120).

## Results
### Camera shake (frames 0–239)
| measure | value |
|---|---|
| wing edge vertical range | **4.759 px** (min −3.679, max +1.080, std 0.950 px) |
| wing left half vs right half | **r = 0.9906** |
| nose vertical range / horizontal range | 5.281 px / 3.698 px |
| nose vertical vs wing | r = 0.828 |
| high-30 vs low-30 wing frames: wing / nose / reticle | **+3.142 / +3.164 / +0.042 px** (reticle/wing ratio 0.013) |
| turning points | 151 (15.1 per s); zero crossings 92 (9.2 per s) |
| lag-1 / lag-2 autocorrelation | 0.391 / 0.162 |

Wing spectrum (share of power): 0–2 Hz **43.4%**, 2–4 Hz 20.1%, 4–6 Hz 10.3%, 6–8 Hz 8.6%, 8–10 Hz 3.9%, 10–12 Hz **13.9%**.
The 12 Hz (Nyquist) bin alone holds **10.9%**: even and odd frames sit about **0.59 px** apart on average (nose: 0.49 px),
i.e. a small frame-to-frame alternation on top of the slower drift. The nose trace shows the same pattern (Nyquist bin 4.5%).

Reading: the shake is a rigid vertical translation of the picture under a fixed reticle, a few pixels in range, with a
slow component and a frame-alternating component. That is what a 2D post-process camera-shake effect produces, and it is
hard to square with gimbal or airframe vibration, which would move the reticle with the scene. This agrees with
OMApproach's description of a small shake.

### Pre-flash orb spacing (F 1274–1277)
| frame | top orb (x, y) | bottom orb (x, y) | orb spacing px | jet width px |
|---|---|---|---|---|
| 1274 | 354.6, 90.4 | 436.1, 508.9 | 426.3 | 258 |
| 1275 | 317.9, 129.0 | 420.5, 487.4 | 372.8 | 276 |
| 1276 | 318.1, 156.1 | 425.2, 451.8 | 314.5 | 263 |
| 1277 | 352.8, 202.7 | 450.6, 441.7 | 258.3 | 245 |

Orb spacing **−39.4%**, jet width **−5.0%**.

## Comparison with @OMApproach
| check | ours (primary footage) | OMApproach | agreement |
|---|---|---|---|
| wing vertical range, first 240 frames | 4.76 px | 4.64 px | yes |
| shake is rigid | left/right r = 0.991; reticle static | implied by tracking one wing edge | consistent |
| match to AE CS6 \`wiggle(12, 1)\` | not tested (see caveat) | r = 0.981 (vs Mick West's exported curve) | depends on external reference |
| orb spacing F1274→1277 | 426 → 373 → 315 → 258 px (−39.4%) | 423 → 375 → 315 → 257 px (−39%) | yes |
| jet width F1274→1277 | 258 → 245 px (−5.0%) | 246 → 230 px (−7%) | same direction, threshold-dependent |

Not re-measured in this test: his overhead-view claims (the 3-orb triangle centroid staying within a 5.4 px median gap of
the jet over 438 px of travel; a formation repeat every ~16 frames slowing to ~24 near the flash) and the thermal
nose-pass intervals 16 / 15 / 23 / 23 frames.

## Caveats
- **AE CS6 curve:** the r = 0.981 correlation depends on a reference curve produced by After Effects CS6 and exported by
  Mick West. We did not have AE CS6 and did not use that curve, so we neither confirm nor refute the correlation. What our
  code confirms directly is the small (~4.8 px), rigid, reticle-independent vertical shake.
- Pixel coordinates are from the 1280×720 public copy (YouTube's 2016 re-encode); absolute pixel values depend on the
  detection threshold (jet width especially). Ratios and percentages are the robust quantities.
- Only the first 240 frames were checked for shake.

## Files
- \`code/camera_shake.py\`: both measurements; writes \`data/shake.json\`, \`data/orb_spacing.json\`, \`data/shake_traces.npz\`.
- \`code/make_plots.py\`: writes \`plots/camera_shake_240.png\` and \`plots/preflash_orb_spacing.png\`.
- \`data/summary.json\`: all numbers plus OMApproach's reported values.

## Reproduce
\`\`\`sh
python3 test11_camera_shake/code/camera_shake.py path/to/ny_h265-lossless-uav-capture-regicide-anon.mp4
python3 test11_camera_shake/code/make_plots.py
\`\`\`
(Without an argument the script looks for the file in \`footage/\` at the repo root.)
