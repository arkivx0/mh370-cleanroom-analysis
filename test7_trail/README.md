# Test 7: do the orbs disturb the plane's trail? (satellite clip)

## The claim, identified from supporters' and critics' posts and used only to locate it
Supporters (Ashton Forbes and posts on r/AirlinerAbduction2014, 2024) say an orb passes through the "smoke trail" behind the plane in the
satellite video at about 0:33-0:34 and displaces it or leaves a hole, which would be physical interaction that is hard to fake. The cited views are
colour/contrast-enhanced. In our copy the matching moment is file frames 804-840 (33.5-35.0 s); the scene cut follows at 35.2 s.

## Method (code/; satellite left eye, SBS squeeze undone (x2), unique pictures every 4th frame, 9-35 s)
1. track.py: tracks the plane (largest bright blob) and the orbs (small bright blobs within 140 px) in 270 unique pictures.
2. trail.py: works in a plane-centred, trail-aligned frame. The trail direction is found per picture by an angle search; each picture is then straightened into s (distance behind the plane) × q (across the trail).
3. kymo.py and advect_check.py: does the trail's texture recede from the plane like a contrail fixed in the air, or ride with the plane like an attached layer? Each picture's trail-contrast profile is shifted against the next. Background lines 30 px to the side serve as a control.
4. events.py: about 10 distinct orb crossings (16 detections, including repeats of the same crossing). For each, trail contrast and centreline offset are measured at the crossing point for 3 pictures before to 6 after, at both the fixed station and the station moved by the measured recession. Any station with an orb within 14 px is skipped, so the orb's own light is never counted. The baseline is the same distances in pictures with no orb within 40 px.
5. flicker.py: splits each picture-to-picture change in trail brightness into a whole-trail part and a local part, then compares the local change right after an orb crossing with all other points.

## Key measurements
- **No local disturbance after crossings.**
  - Trail contrast at the crossing station before a crossing: 8.5-8.9. After: 7.1-8.6 at the fixed station, 5.3-9.0 at the advected station. Baseline with no orb nearby: median 5.0, 10th-90th percentile -0.7 to 9.6.
  - Centreline offset after a crossing: 0.3-1.4 px at the fixed station, 0.3-3.4 px at the advected station. Baseline: median 1.5 px, 90th percentile 5.6 px.
  - Local brightness change right after an orb crossing: median -0.16 (sd 2.8, n = 13), against 0.00 (sd 4.0, n = 1775) everywhere else.
  - None of these is outside normal frame-to-frame variation.
- **The trail flickers as a whole.**
  - Its mean contrast varies a lot (coefficient of variation 0.57).
  - In 13% of picture-to-picture steps the whole trail's brightness changes by more than 50%, and in some pictures it nearly vanishes, e.g. 824 and 836-840.
  - Brightening single pictures makes this global flicker and compression blocking look like holes or smudges near whichever orb is close at the time.
- **The trail behaves like a contrail fixed in the air, not a layer pinned to the plane.**
  - Its texture recedes from the plane by 13 px per picture. That equals the plane's motion relative to the cloud background: expected 13.3 px, interquartile range 9.7-16.7.
  - There is no peak at 0 shift (correlation -0.005 at 0).
  - The texture on the trail line correlates twice as strongly as on background lines 30 px away (0.16 vs 0.08), so this is the trail's own texture, not background showing through.
- **The trail shape looks like a contrail.**
  - Along the trail axis, contrast is high on the plane itself (out to about 30 px from the plane's centre), dips to about 8 at 50-60 px, then builds to a maximum of about 13 at 100-140 px and fades out by about 200 px.
  - So the trail starts a short distance behind the aircraft and widens or brightens before fading. Real short-lived contrails do the same.
- **Overlap:** whenever an orb overlaps the trail, the orb is drawn at full brightness on top of it. A single 2D view can't tell front from behind, so this check is inconclusive.

## Verdict
- **Orb "disturbing" the trail: not supported.** Measured at the crossings and lined up in time, there is no displacement or hole beyond the trail's normal frame-to-frame flicker. The enhanced clips are consistent with whole-trail flicker plus compression noise.
- **The trail itself is well made.** It recedes from the plane like an air-fixed contrail and has a realistic gap behind the aircraft and build-up along its length. That is a point in the "real" column, or evidence of a careful, world-space particle-style trail. This test can't tell which.
- **It does not change the overall verdict.**

## Limitations
- One copy (the 2014 side-by-side 3D rendition, left eye, squeezed horizontally then stretched back), about 6 unique pictures per second, heavy compression.
- The plane and orb trackers are simple blob trackers, and the trail direction comes from an angle search. A few pictures may be mis-measured.
- There are only about 10 independent crossings, so an effect smaller than about 2 px or about 20% contrast would go undetected.
- The drone clip was not analysed here.
- Expected recession speed comes from the plane's motion relative to the cloud background. Wind between the flight level and the cloud tops would shift it a little.

## Superseded first passes (kept for transparency)
- analyze.py / plots/trail_vs_orbs.png: the first version looked on the wrong side of the plane (the trail-side choice was buggy) and used a noisy ridge finder. Fixed in trail.py; the near-orb statistics in that plot are contaminated by the orbs' own light.
- advect.py / plots/trail_advection.png: the raw-texture version gives a broad peak at about 8 px, mixing the trail's own ridge profile (which doesn't change with shift) with background texture. The contrast-profile version (kymo.py, advect_check.py) replaces it.

## Reproducing
Fetch the satellite clip into `footage/` (FOOTAGE.md). Then, from `test7_trail/code/` (the scripts read and write `../`):

```sh
python3 -c "from load import load, unique; import numpy as np; V=load(); np.save('../uniq.npy', unique(V))"
python3 track.py
python3 trail.py
python3 kymo.py
python3 advect_check.py
python3 events.py
python3 flicker.py
```

`analyze.py` and `advect.py` are the superseded first passes (see above). The decode cache `sat_left_gray.npy` is not committed.
