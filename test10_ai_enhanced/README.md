# Test 10: the "AI stabilized, noise reduced" drone video and the "curved dark path" of the first orb

**Claim tested** (Ashton Forbes, X, 30 Nov 2026, https://x.com/AshtonForbes/status/2127508816359227557): an AI-stabilised,
noise-reduced version of the drone video shows "the curved dark path of the first plasma orb as it approaches the plane",
which he interprets as X-rays from fusion reactors, "out of range in thermal".

**Verdict: MIXED.**
- The dark streak is **not simply invented by the AI**. A faint dark trace anchored to the orb is present in the 2014 pixels,
  far below the per-pixel noise. On an original-only search it is weak but significant (p ≈ 0.01). Ordinary denoisers do
  not create it from a clean orb.
- It is **not the path the orb took to approach the plane**. The orb came down from the upper right. The dark streak runs
  off to the right of the orb and swings with it, matching earlier orb positions that have **drifted right at about
  800-1000 px/s** in a frame where the camera, reticle and contrails are fixed.
- "Dark" in the enhanced video mostly comes from how it was converted to grey. Its brightness follows the original's
  **blue** channel, so the hot (green-palette) plane and orbs render dark. In the original palette the streak is a slight
  shift toward the **cold** end (blue −3.7, red +0.75 grey levels).

Clean-room: all code is mine and is in `code/`. I did not read anyone's analysis of this clip. The input is the
public video file from the post.

## Input
| file | source | SHA-256 |
|---|---|---|
| forbes_ai_enhanced.mp4 (958x716, 30 fps, 61.87 s, 1857 frames, H.264) | https://video.twimg.com/amplify_video/2127508772339748864/vid/avc1/958x716/8gwWvqyIRXm-tXj8.mp4 | 50152cbc11ef8b8468ca46a15ea1d7e492c7712ad8db2bb614a92ac47474ce43 |
| original drone clip | `ny_h265-lossless-uav-capture-regicide-anon.mp4` (see FOOTAGE.md) | in footage/SHA256SUMS.txt |

The video is not redistributed. Plots contain small crops for commentary.

## 1. Registration (timesync.py, timesync2.py, register.py, reticle.py, reg.py, validate_reg.py)
- **Timing:** the enhanced video covers the original's first 62 s on the same timeline. Frame-by-frame best matches fall
  at t_orig ≈ t_enh, with the enhanced lagging by about 0.05 s.
- **Grey conversion:** the enhanced grey level matches the original's **blue** channel. Median best NCC is 0.59 for blue,
  against 0.35 (green), 0.43 (red) and 0.39 (luma). In 0-18 s it is 0.81-0.92 for blue, while luma is −0.3.
  - So hot objects, which are green in the rainbow palette and low in blue, render **dark**. The plane and the orb
    centres are dark with bright halos.
- **Geometry:** it covers the original's 4:3 active area (960x720) at a scale of about 0.99-1.01.
  - Each frame is mapped exactly using the four static reticle corners, which are overlay graphics fixed in the original.
  - The tracked orb lands within a median **0.95 px** of the original's orb after mapping.
- **"Stabilised":** the original's framing (reticle, contrails) is already fixed. The enhanced version **adds** jitter of
  SD 7.8 px horizontally and 13.1 px vertically (95th percentile 15 px and 27 px) relative to the original.

## 2. Where the dark path is (track_orb.py, track_enh.py, trace_dp.py, loci.py)
- **Original orb track (green-blob tracker):** the first orb enters at 20.2 s at (947,264). It descends left to about
  (746,505) by 21.3-21.5 s, then rises left past the plane's contrail by about 22.1 s.
- **Dark path in the enhanced video:** it is visible from about 21.2 s and was traced with a minimum-cost path starting
  at the orb.
  - It runs about 250 px to the **right** of the orb, nearly horizontal, below the contrail, and swings as the orb moves.
  - The traced paths are in `data/path_dp.json`.
- **It does not lie on the orb's own earlier positions**, which run steeply up and to the right
  (`plots/path_vs_orb_track.png`, cyan vs red). It also doesn't fit the orb's path relative to the plane.
- **What it does fit:** earlier orb positions that have since drifted right. The trail model is
  q_k = p_orb(t−k) + v·k with v ≈ (+1000, −200) px/s.
  - The model's darkness peaks sharply at that v in the enhanced video (`plots/wake_statistics.png` a).

## 3. Is it in the original pixels? (wake_scan.py, wake_scan2.py, final_scan.py, dense_check.py, lookelsewhere*.py, splithalf.py)
Method: sample the high-pass original blue channel along the trail model.
- Exclusions: hot objects (green > 12, dilated by 30 px) and anything within 40 px of the orb.
- Controls: the same locus rotated about the orb (400 random angles), mirrored, and shifted ±25/40 px.
- Approach window: 20.7-21.6 s, while the orb approaches the plane.

| test | original (blue) | controls | note |
|---|---|---|---|
| enhanced video itself (positive check) | −3.25 | 0.05 ± 0.28 (z −11.8) | the streak is obvious there |
| original at the enhanced-fitted v | **−4.41** | −0.02 ± 0.48 (z −9.2, darkest of 406) | red +0.75 (z +9), green −0.45 |
| same, dense 1-px sampling (2036 px) | **−3.74** | 0.02 ± 0.29 (z −13.2, 0/300) | |
| **original only** (v searched on the original, no enhanced input) | **−4.06** at v = (800, −200) | best of grid on 100 rotated loci: −1.60 ± 0.84, min −4.03 | **rank 0/100 (p ≈ 0.01), z −2.9**. Best v agrees with the enhanced (1000, −200) |
| split-half (v fitted on enhanced in one half, original tested in the other) | −0.61 / −2.91 | z −1.3 / −3.9 | unstable: fitted v jumps to (400,100) and (−200,200) |

How to read this:
- The z −9 to −13 figures are **upper bounds**. The enhanced video is made from the original, so a path traced in it can
  pass through pixels that happen to be dark in the original noise (selection bias).
- The clean figure is the original-only search: weak but real evidence (p ≈ 0.01) for a faint orb-anchored dark trail.
- Its velocity matches the enhanced streak.
- The per-pixel noise SD is about 5.1 grey levels, so the effect (about −4) is **invisible in any single original
  frame**. Averaging is needed to see it.

## 4. Can ordinary stabilise/denoise create it? (denoise_repro.py)
Setup:
- Inputs:
  - the original blue channel;
  - a **synthetic control**: empty-sky original frames with the same looping noise, plus an orb sprite cut from the
    original and moved along the real track with **no** trail;
  - the same synthetic plus an injected trail of −4 (a positive control).
- Filters: ffmpeg hqdn3d (strong temporal), atadenoise, tmix(9), nlmeans, and vidstab+hqdn3d.
- Window: 20.7-22.5 s, v = (700, −100).

| filter | original z | synthetic, no trail z | synthetic + trail z |
|---|---|---|---|
| none | −4.7 | +0.5 | −4.4 |
| hqdn3d strong | −7.0 | +0.1 | −3.4 |
| atadenoise | −7.1 | +0.2 | −1.8 |
| tmix 9 | −4.3 | −1.0 | −3.3 |
| nlmeans | −4.9 | +0.5 | −2.9 |
| vidstab+hqdn3d | −1.4 | −0.5 | −0.6 |

- **Generic denoising doesn't create the drifting trail** from a clean orb (synthetic z between −1.0 and +0.5).
- What temporal blending *does* create is a **screen-fixed ghost along the orb's real track**: tmix gives v = 0
  z −6.7 on the synthetic and −10.3 on the original. That is a different shape from the claimed path.
- In single frames, none of these classic filters make the streak visible the way the AI tool does
  (`plots/denoise_reproduction.png`). The AI tool evidently integrates along the drifting trail far more aggressively.

## 5. Physics (brief, only as far as the data goes)
- The darkness in the enhanced video is mostly the blue-channel grey mapping, under which the plane and orbs are also dark.
- In the original palette the streak moves slightly toward the cold/dark end. That is a "cooler than sky" signature, or
  the palette mapping of one.
- Thermal (MWIR/LWIR) sensors don't record X-rays. An X-ray beam crossing air would show up in thermal only by heating
  something, which would read **warmer**, not darker.
- So "X-rays out of range in thermal" would predict *no* feature, not a dark one. The data can't say what made the
  feature.
- Test 5 already found that the drone's rainbow palette and missing symbology don't match a real targeting-pod sensor.

## What I could not determine
- Whether the air itself drifts on screen. A contrail-texture correlation (air_motion.py, contrail_motion.py) was
  dominated by duplicate frames and 16-px codec/noise block shifts, so it was inconclusive.
- So I can't say whether a trail drifting right at about 900 px/s is air-fixed (physical-like) or a 2D-layer effect.
- The plane moves left on screen at about 500 px/s.
- Where the faint trace came from: a rendered effect, a real phenomenon, or something in how the 2014 file was made.

## Credit where due
- The AI version does reveal a faint orb-associated structure that exists in the original data. It is not pure
  hallucination, and Forbes is right that something is there.
- My objections are to the interpretation: it isn't the orb's approach path, and "dark" isn't evidence of X-rays.
- **It does not change the overall assessment** (README top level).

## Plots
- `plots/path_vs_orb_track.png`: the enhanced streak (red) against the orb's real earlier positions (cyan), and the
  same path on the original blue channel.
- `plots/wake_statistics.png`: the velocity scan, the control distribution, and the original-only look-elsewhere test.
- `plots/denoise_reproduction.png`: denoiser reproduction against the synthetic controls.
