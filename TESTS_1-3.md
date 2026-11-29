# MH370 "teleportation" videos: clean-room noise forensics

This is an independent test of the footage. I did **not** open or read Mick West's repo or Metabunk threads, Alex Boge's
(DrestinBlack) repo, WSAdvisor's write-ups, or any blog analysis of the grain. Search-result snippets that listed
archive URLs were used only to find the video files. The hypotheses tested (a 32-frame repeat with re-shuffled vertical
strips, a pasted/rescaled plane at 00:45 vs 00:47, grain that moves with the plane) came from the task brief. All code
here is mine.

## Footage (see footage/SHA256SUMS.txt and FOOTAGE.md)
| clip | file | provenance | video |
|---|---|---|---|
| drone/UAV (RegicideAnon, 12 Jun 2014, YouTube ShapuD290K0) | ny_h265-lossless-uav-capture-regicide-anon.mp4 (sha256 cfab7465...) | github.com/nyxwulf/forensic_video, well_known/mh370/web-archive. Their ffmpeg log (in the nyxwulf repo; not redistributed here) shows a **lossless** x265 transcode of the Wayback capture `web.archive.org/web/20190107190546oe_/...googlevideo.com/videoplayback?itag=22...lmt=1471808991...` (YouTube 720p H.264 Main, 883 kb/s, 24 fps, re-processed by YouTube Aug 2016). Decoded pixels = that stream. | 1280x720, 24 fps, 3282 frames; picture area 960x720 at x=160 (pillarboxed) |
| satellite (RegicideAnon, 19 May 2014, YouTube 5Ok1A1fSzxY) | gd_sat_5Ok1A1fSzxY.mp4 (sha256 e6575034...) | Public Google Drive mirror (id 1TSuA8seAsySro30VZv7ao-YwAViLx1Jy). The MP4 creation time is 2014-05-19 03:59:26 UTC, and the audio handler is "IsoMedia File Produced by Google". All 2959 decoded frames are bit-identical to nyxwulf's lossless transcode of the Wayback copy, so the two copies agree. This is the **side-by-side stereo (3D) rendition**. The 2D itag-22 copy could not be fetched because web.archive.org is TLS-blocked from this machine. | H.264 1280x720, 24 fps, 613 kb/s; left eye used (590x690 at x=26) |
| control: FLIR air show (2012) | ctrl_ojO7AJITGcE.mp4 | youtube.com/watch?v=ojO7AJITGcE (uploaded 2012-11-11), yt-dlp format 135 | H.264 720x480 30 fps 434 kb/s |
| control: FLIR flight (2016) | ctrl_VXarlq-0Wxg.mp4 | youtube.com/watch?v=VXarlq-0Wxg (2016-01-02), format 136 | H.264 960x720 29.97 fps 139 kb/s |
| control: contrails / blue sky (2014) | ctrl_3UFWZ9-dgKM.mp4 | youtube.com/watch?v=3UFWZ9-dgKM (2014-04-10), format 136 | H.264 1280x720 23.98 fps 111 kb/s |
| calibration | synth_*.mp4 | made by code/synth_controls.py and code/synth_track.py from the real control clips, then 2 generations of x264 (1500k then 880k) | |

Important property of the footage: frames are held/duplicated. In the satellite stream a new picture appears only every 4th
frame (586 unique frames out of 2959), and the drone has 2045 unique out of 3282. **All lags below are counted in unique
frames** (code/uniq.py: a frame counts as new if mean|dY| from the previous frame is at least 0.1).

## How to reproduce
```
python3 -m venv venv && . venv/bin/activate && pip install yt-dlp opencv-python-headless numpy scipy matplotlib gdown
# footage
curl -L -o footage/ny_h265-lossless-uav-capture-regicide-anon.mp4 https://github.com/nyxwulf/forensic_video/raw/main/well_known/mh370/web-archive/h265-lossless-uav-capture-regicide-anon.mp4
gdown 1TSuA8seAsySro30VZv7ao-YwAViLx1Jy -O footage/gd_sat_5Ok1A1fSzxY.mp4
for id in ojO7AJITGcE VXarlq-0Wxg 3UFWZ9-dgKM; do yt-dlp -f "bv*[height<=720][vcodec^=avc1]" -o "footage/ctrl_%(id)s.%(ext)s" https://www.youtube.com/watch?v=$id; done
cd code
python3 -c "import common; [common.decode(k) for k in common.CLIPS]"   # decode cropped Y/Cb/Cr to work/ (large, about 50 GB with residuals)
python3 synth_controls.py; python3 synth_track.py                       # calibration clips (decode them as above)
for k in <clip>; do for ch in Y Cb Cr; do python3 resid_cache.py $k $ch; done; done
python3 uniq.py
python3 test1_lag.py <clip> Y 16                 # v1 (pre-registered, superseded, kept for honesty)
python3 test1v2_lag.py <clip> <Y|Cb|Cr> <8|16|32> <st|spatial> <K>    # e.g. drone Y 16 st 120
python3 test2b_pair.py                           # (test2_pair.py = failed v1)
python3 test3_track.py sat_left 480 196 309 4
python3 test3_track.py synth_track_framegrain 0 310 280 4 ; python3 test3_track.py synth_track_layergrain 0 310 280 4
python3 make_plots.py
```
The logs for every run are in out/logs/. Raw numbers are in out/test1/*.json, out/test1v2/*.npz, out/test2/*.json, out/test3/*.json,
and out/summary_test1.json.

## Method changes made after seeing data (disclosed)
1. Test 1 v1 (out/test1, logs t1_*.txt) was fixed in advance: spatial high-pass residual, raw file-frame lags, z-scores
   against random far pairs. It turned out to be dominated by persistent scene/codec texture: every lag looked "significant" in
   every clip, controls included, so it was uninformative. During benchmarking I also computed **one** lag-32 pair on the drone
   before running the full test.
2. I changed the shuffled-baseline vertical roll from 97 px to 96 px so it keeps the 16-px codec block grid. I made this change before any lag results.
3. Test 1 v2 adds a paired design (the same start frames at every lag), a temporal high-pass ('st' = residual minus the median of
   the residuals at t±1..3), counting lags in unique frames once the frame holds were discovered, a "peak score" (each lag against its
   ±3 neighbours), and a count of strips that reappear displaced by multiples of 16 px. The 16-px figure came from the
   strip width I used and the codec grid, not from anyone's write-up. Calibration clips with injected loop vs. fresh grain were
   added so the method's sensitivity is shown rather than assumed.
4. Test 2 v1 registration (mask-centroid + ECC) failed on the disputed window, where the plane is cut off or merged with the orbs, so
   v2 uses a brute-force scale search plus ECC. Results from both versions are kept.
5. Test 3 added a 1-px "alignment-peak sharpness" measure after the first run, because the plane-body numbers are dominated by the plane's own shape.

## Results
### Test 1: temporal noise repetition
Method: noise residual = Y (or Cb/Cr) minus a Gaussian(1.5) blur, with structured pixels masked and the static pattern removed,
then minus the temporal median of its neighbours. For each of K start frames and every lag 1-64, 16-px vertical strips of
frame t are matched anywhere horizontally in frame t+L (best NCC), giving "permuted strip" matching. Whole-frame NCC (plain
repeat) is also computed. Peak t-score = how much lag L beats lags L±1..3, across K start frames.

| clip | t at lag 32 | t at lag 64 | top lags (excluding 1-8) |
|---|---|---|---|
| MH370 drone, Y, K=120 | **9.0** | **9.3** | 64, 32, 24, 46, 54 |
| MH370 drone, Cb | **7.6** | **8.7** | 64, 32 |
| MH370 drone, Cr (K=40) | 6.2 | 8.0 | 64, 32 |
| drone Y with 8-px / 32-px strips, or the spatial-only residual | 5.4/6.1/5.2 | 5.2/5.9/5.6 | 32 & 64 are the top two in each |
| MH370 satellite (Y; also Y w8, Cb, spatial) | 0.8 | 1.1 | nothing stands out |
| control FLIR 2012 / FLIR 2016 / blue sky 2014 | 0.0 / 0.8 / -0.1 | -0.3 / 1.3 / 0.8 | nothing stands out |
| calibration: injected 32-loop shuffled grain | 6.2 | 5.9 | 32, 64 |
| calibration: injected fresh grain | -0.6 | -0.7 | nothing stands out |

Whole-frame (same-position) correlation shows **no** peak at 32 in the drone (it is actually below the far-pair null, z = -7.7),
so the frames do not plainly repeat. Strips do repeat once they are allowed to move sideways. Strong strip matches at lag 32 / 64 in the drone
are displaced by **non-zero multiples of 16 px in 19/19 and 48/52 cases** (K=40 run); chance would be about 1/16. Controls show
none of this. The matches cluster in unique frames ~450-1450.
**Correction (Test 8):** a finer scan over lags 1–259 shows the primary cycle is **64** unique frames (also 128/192/256), with 32 a weaker half-cycle. The 16-px codec block grid also inflates matches at 16-px shifts in any frame pair, so the 19/19 and 48/52 counts overstate the effect. With a baseline from non-cycle lags, the repeats and the 16-px-multiple shifts still hold. See test8_grain_generator/README.md.

Verdict: **drone supports West's repeating, strip-reshuffled noise claim**, reproduced independently with my own method. Satellite: **inconclusive**.
My detector finds nothing there, but this copy is the horizontally squeezed stereo version with only 586 unique frames, so a null here is weak.

### Test 2: 00:45 vs 00:47 (drone)
Method: plane segmented, then every A in 44.5-45.5 s against every B in 46.5-47.5 s. The plane patch is scale-searched
(0.70-1.45), template-matched, ECC-refined and warped. The comparison groups are adjacent frames, random pairs about 2 s apart,
and random pairs.
- Frame 1083 (00:45.13) → frame 1132 (00:47.17): best scale **1.16**, template-match score **0.9994**, post-warp NCC 0.991.
  The highest of 200 random ~2 s pairs is 0.9971. Adjacent-frame pairs (1/24 s apart) have a median of 0.989 and a 99th percentile of 0.9988.
  The neighbours of 1132 (frames 1130 and 1131) score only 0.990. One specific frame is a near-perfect 1.16x copy of the plane from 2 s earlier, closer than
  consecutive frames normally are.
- Fine-residual (grain) correlation inside the plane for that pair: 0.31, against 0.40-0.46 for registered same-scale control pairs. Resampling
  by 1.16 and recompression wipe out pixel-level grain, so the grain can't decide this either way. Forbes' observation that the
  difference image isn't blank is correct. It is also expected for a rescaled paste.
- Literal duplicates: none of the plane frames. The only exact non-consecutive duplicates are three pure-black frames (1489, 2584, 3132).
- Side note: one random pair (2474 vs 1263, about 50 s apart, scale 1.0) also scored 0.9995, which may be another reused plane frame. I did not follow it up.
Verdict: **supports the paste/rescale reading (West side)** on structure. It is **not literally the same frame** (Forbes is right on that narrow point), and
the grain-level comparison is inconclusive.

### Test 3: does the grain near the plane follow it? (satellite)
Method: the plane is tracked through 168 unique frames (frames 213-585). For L=1-4 the residual is compared under three alignments: frame-fixed,
background-motion (phase correlation), and plane-motion. Regions: a 10-36 px ring around the plane (structure-masked), the plane body, and the far field.
The same pipeline was run on two calibration composites: grain fixed to the frame, and grain on the plane layer.

| | ring: fixed / bg / plane | body plane-aligned peak sharpness |
|---|---|---|
| MH370 satellite | 0.051 / 0.071 / **0.013** | 0.165 |
| calib: frame-fixed grain | 0.083 / 0.081 / 0.049 | 0.167 |
| calib: plane-layer grain | 0.054 / 0.053 / **0.077** | 0.186 |

The sky around the plane follows the background, not the plane. The body measure in the satellite clip (0.165) matches the frame-fixed
calibration (0.167) rather than the layer-grain one (0.186), but the gap between calibrations is small compared with the spread (sd about 0.04-0.06).
Verdict: **inconclusive, leaning against "grain moves with the plane"** in this copy. This is the stereo rendition, though, with heavy holds and
compression. I could not reproduce the claim from it, which is different from disproving it.

## Limitations
- The originals are not available. The drone is YouTube's 2016 re-encode, and the satellite is the 2014 3D/stereo rendition (horizontally squeezed and resampled).
  At least two lossy generations sit between the source and these pixels.
- The controls are modern YouTube re-encodes at lower bitrates (110-430 kb/s) than the MH370 copies (610-880 kb/s), so
  they are weaker at carrying grain. The injected-grain calibration clips partly make up for this.
- Several analysis choices were revised after looking at the data (listed above). The drone 32/64 result held up under every
  variant tried (Y/Cb/Cr, strip widths 8/16/32, spatial or temporal residual, K=40 or 120).
- In Test 2 the "disputed" group is a max over 240 combinations, while the control groups are random samples. The 0.9994 score still beats every
  random 2 s pair and the 99th percentile of adjacent pairs.
- I don't know exactly which two frames Forbes used. I searched the whole 44.5-45.5 s × 46.5-47.5 s window.
