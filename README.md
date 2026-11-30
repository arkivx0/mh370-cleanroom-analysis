# MH370 "teleportation" videos: clean-room forensic analysis

This is an independent analysis of the two 2014 MH370 videos, the "drone/UAV" thermal clip and the "satellite" stereo clip. It runs nine tests and asks whether the clips are genuine sensor recordings or composites.

**Clean-room statement.** No code, data, match images, overlays or written analysis by Mick West, Metabunk, Alex Boge
(DrestinBlack), WSAdvisor (WSA) or similar debunk or support write-ups were used. The claims being tested were taken
only as *hypotheses*. Third-party sites were used only as **file mirrors**: nyxwulf/forensic_video for the video files, Google Drive mirrors, and Textures.com and the photographer's own
archive for the claimed stock photos. All code here is original. The sensor comparison (Test 5) cites only manufacturer and agency documents
or our own measurements.

## Results at a glance

| # | Question | Result | Verdict |
|---|---|---|---|
| 1 | Does the noise/grain repeat in a loop? | **Drone:** grain repeats at lags of 32 and 64 unique frames (t = 9.0 / 9.3 in luma, 7.6 / 8.7 in Cb). Matching strips are displaced by multiples of 16 px in 19/19 and 48/52 cases. Controls and fresh-grain calibration show nothing; an injected 32-frame loop is detected. **Satellite:** nothing detected | Drone: supports a **looped, re-shuffled grain overlay** (not sensor noise). Satellite: inconclusive (weak copy). **Corrected by Test 8:** the primary cycle is **64** unique frames (also 128/192/256); 32 is a weaker half-cycle. The video's 16-px compression block grid adds some false matches at 16-px shifts, so the 19/19 and 48/52 counts above overstate the effect; Test 8 counts only matches above a non-cycle-lag baseline, and the 16-px-multiple shifts still hold (88–94%) |
| 2 | Is the plane at 00:47 a rescaled copy of 00:45? | Frame 1083 → frame 1132 at scale 1.16 has a template-match score of 0.9994, above all 200 random 2-s pairs (max 0.9971) and above the 99th percentile of adjacent frames. Not a literal duplicate | Supports **paste/rescale** of the plane layer; grain-level comparison inconclusive |
| 3 | Does the grain near the plane move with the plane (satellite)? | The ring around the plane follows the background, not the plane | Inconclusive, leaning against "grain moves with plane" |
| 4 | Is the satellite background a stock cloud photo? | Textures.com Aerials0028_4 = RAW IMG_1844 (EXIF 2012-01-25), mirrored, matches frames 1200–1600: up to 44 RANSAC inliers, NCC 0.937. In about 8,000 control trials the best control reached 6 inliers. The simulated ceiling for a true match after processing is NCC about 0.92–0.93 | **Supports stock-photo composite** for the late part of the clip. Frames 0–1100 not matched. Pre-2014 public availability of these exact images not directly verified |
| 5 | Does either clip look like a real sensor of the claimed type? | **Drone:** rainbow palette and no symbology at all (MTS-class IR is monochrome white-hot/black-hot with dense symbology); grain cycles rather than being fixed to the sensor; the flash renders *colder* than the sky. **Satellite:** shows a sunlit daylight scene, which conflicts with the radar/Inmarsat timeline (the location would be in darkness about 18:50 UTC); geostationary orbit can't resolve this detail (about 18 m aperture needed); the 3D is a depth ramp with the plane at the clouds' depth (consistent with 2D-to-3D conversion); plane speed relative to clouds is about 93 kt (well below a 777's minimum) | Neither clip matches the claimed sensor. Some features do fit (see test5_sensors/README.md) |
| 6 | Does resizing explain the 00:45/00:47 plane match, and does the fine noise match? | Fine residual NCC for the disputed pair is 0.31, below registered control pairs (0.40–0.46): **the fine noise does not match**, and Ashton Forbes is right on that point. But across 1,811 other same-plane pairs 2 s apart, in 10 control windows, the best structural NCC was 0.80–0.955; none reached 0.99. The disputed pair scores 0.9912. Each frame also sits in a continuous zoom ramp, so neither is a re-encode duplicate. | Resizing and re-encode do **not** explain the plane-window match. Fine-grain match is not supported |
| 7 | Do orbs disturb the smoke trail in the satellite clip? | Across about 10 orb crossings (including 0:33–0:34), post-crossing brightness (7.1–8.6 vs no-orb median 5.0) and centreline shift (0.3–1.4 px vs no-orb median 1.5 px) stay inside normal flicker. Apparent holes are consistent with whole-trail flicker (CV 0.57) plus compression and contrast enhancement. The trail texture recedes at about 13 px per frame, matching an air-fixed contrail (expected 13.3 px). | **No measurable disturbance.** The trail is either real or a careful scene-fixed effect. Does not change the overall verdict |
| 8 | Was the drone grain made by After Effects "Add Grain" (from Visual Infinity's Grain Surgery)? | The noise is synthetic. It repeats on a **64-frame** cycle (weaker at 32/96). Full-height columns move **sideways only**, in 32/48-px blocks, by whole **multiples of 16 px** (88–94% of strong matches; 1–3.5% unshifted). Colour channels follow the same map. Held-out predictions: chaining the 64-frame maps predicts the 128-frame match 27.4% of the time (shuffled 2.7%, random 0.16%); an even-frame map predicts odd frames 21.6% of the time (distant window 8.5%, shuffled 1.8%, chance 0.3%). The 2003 Grain Surgery 2 Photoshop demo (archived 2004 magazine cover disc) installed under Wine but produced no grain in a non-Photoshop host, and as a still-image plug-in it has no time axis anyway; After Effects was not available | **Inconclusive** on Add Grain specifically. The structure fits Adobe's own description (grain positions moved between frames, a finite set of seed variations) but is not unique to it. Rules out sensor noise, simple grain loops and single sliding plates |
| 9 | Is the end flash/"implosion" the stock Pyromania "ShockWave Explosion" (SHOCKWV.MOV, also in Duke Nukem 3D)? | **Asset date:** the 1996 Duke Nukem 3D shareware data file (CRC32 0x983AD923, a checksum listed in a 2006 source tree) contains SHOCKWV frames 3→14 *in order* as tiles 1360–1372 (r = 0.92–0.99; from frame 6 on SHOCKWV beats the other elements by 0.09–0.23, e.g. 0.99 vs 0.76). **Drone:** on ring/edge structure (band-pass NCC) SHOCKWV is the best real Pyromania element for all 3 distinct flash images: 0.47 vs 0.24 (BIGX), 0.12 vs 0.10, 0.26 vs ≤0.11. A synthetic ring ties SHOCKWV on one image (0.26). Plain NCC does not discriminate (all 0.7–0.88). Best frames 7, 3, 4 suggest partly reversed playback. **Satellite:** the one saturated flash image matches everything equally (SHOCKWV 0.82, best control 0.84). Stereo puts the flash at the cloud deck's depth (residual −0.09 px vs background SD 0.43), not the plane's (+0.50) | Drone: **likely** SHOCKWV (real margin, not pixel-perfect on this copy). The element provably existed by 1996, so the 2017 Archive.org zip dates don't matter. Satellite: **inconclusive** |

**Overall assessment:** about 90–95% likely that both clips are fabricated composites (CGI plane layer, looped grain, stock
cloud background). On sensor evidence alone (Test 5) it is medium-high, about 80%. Tests 6, 7, 8 and 9 do not change this.
Points that genuinely fit the "real" case: the drone's 4:3 frame matches RS-170 targeting-pod video; the thermal signature is plausible (warm
airframe, hottest engines); the satellite coordinates change smoothly and sit near the Nicobar Islands, within reach of the last radar fix;
low-orbit satellites can reach this level of detail; the satellite trail recedes from the plane like an air-fixed contrail (Test 7).
Ashton Forbes is also right that the fine noise in the 00:45/00:47 pair does not match (Test 6), and that a grain-tool "match" is unproven without the generator in hand: Test 8 could not reproduce Add Grain's output. On the flash (Test 9), questioning the 2017 zip and 2007 MOV dates was reasonable (the 1996 game file is what settles it). The drone match is not pixel-perfect, the satellite flash cannot be tied to SHOCKWV by these methods, and VCE's 1998 page lists 42 frames against 36 in the archive copy, which is unexplained.

## Layout
- `TESTS_1-3.md`: full method and results for Tests 1–3. Code in `code/`, results in `out/`, plots in `plots/`.
- `test4_clouds/`: stock-cloud match (README, code, out, plots, provenance metadata).
- `test5_sensors/`: comparison with real sensors (README with primary-source URLs, code, json, plots, frames).
- `test6_forbes/`: window-control follow-up to Test 2, checking Ashton Forbes's 00:45/00:47 objections (README, code, out).
- `test7_trail/`: orb-trail disturbance check on the satellite clip (README, code, plots, frames, json).
- `test8_grain_generator/`: precise map of the drone noise's repeat structure and the Add Grain / Grain Surgery check (README, code, json, plots, provenance hashes for the demo installer; no binaries).
- `test9_flash/`: flash vs Pyromania SHOCKWV, Duke Nukem 3D 1996 tile dating, satellite flash match and stereo (README, code, json, plots, video frames, asset hashes; no Pyromania or Duke3D files).
- `FOOTAGE.md`: where every input comes from and how to fetch it. `footage/SHA256SUMS.txt` has the hashes.
- `requirements.txt`: Python packages (Python 3.12+). The `ffmpeg` binary is also required.

## Reproducing
1. `python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt`
2. Fetch the footage (FOOTAGE.md).
3. Tests 1–3: see TESTS_1-3.md. The decode/residual cache in `work/` takes about 50 GB.
4. Test 4: see test4_clouds/README.md. It needs the photographer's RAW archive and the Wikimedia controls (FOOTAGE.md).
5. Test 5: run from the repo root: `sh test5_sensors/code/extract_frames.sh; python3 test5_sensors/code/drone_stats.py; python3 test5_sensors/code/stereo_disparity.py; python3 test5_sensors/code/stereo_map.py; python3 test5_sensors/code/sat_text_and_speed.py`.
6. Test 6: after the Test 1–3 cache is in `work/`, from the repo root: `python3 test6_forbes/code/window_control2.py`. See test6_forbes/README.md.
7. Test 7: from `test7_trail/code/`, run `track.py`, `trail.py`, `kymo.py`, `advect_check.py`, `events.py` and `flicker.py` (see test7_trail/README.md).
8. Test 8: after the Test 1–3 cache is in `work/`, from `test8_grain_generator/code/` run `map32.py 0 1980`, `map8.py`, `lagscan.py`, then `an4.py`, `heldout_a.py`, `heldout_b.py`, `chroma.py`, `make_structure_json.py`, `plot_kymo.py`, `plot_summary.py` (see test8_grain_generator/README.md).
9. Test 9: fetch the Pyromania zips and Duke3D shareware GRP (hashes in test9_flash/data/), then from `test9_flash/` run the scripts listed in test9_flash/README.md.

Large intermediates (residual caches, `.npz` files over 5 MB, Test 7's `sat_left_gray.npy` decode cache) are not included. Every number in the READMEs can be regenerated.

## Limitations (read before citing)
- **The originals are unavailable.** The drone copy is YouTube's 2016 re-encode. The satellite copy is the 2014 *side-by-side 3D* rendition (horizontally squeezed). At least two lossy generations sit between the source and these pixels, so null results (satellite Tests 1 and 3) are weak.
- **Methods changed after seeing data** (all disclosed in TESTS_1-3.md and test4_clouds/README.md):
  - Test 1 v1 (pre-registered) was uninformative because scene and codec texture dominated. Test 1 v2 added a paired design, temporal high-pass, lags counted in unique frames, peak scores, the 16-px displacement count and calibration clips.
  - The baseline roll was changed from 97 to 96 px.
  - Test 2 v1 registration failed and v2 uses a scale search.
  - Test 3 added a peak-sharpness measure.
  - Test 4's dense and thumbnail runs are post-hoc sensitivity checks. One run was relabelled after a bug.
  - Test 5 analyses were chosen after viewing the clips.
- The controls are lower-bitrate modern YouTube encodes. Synthetic calibration clips partly make up for this.
- **Test 4 dating:** CR2 EXIF and zip times say 2012-01-25, but these can be edited. The Textures.com photo-record dates (Oct 2014) are a site-wide re-ingestion artifact. Wayback shows sibling sets' thumbnails in 2013 and Feb 2014 but no capture of Aerials0028 itself, and web.archive.org could not be opened from the analysis machine.
- **Test 5:**
  - The speed estimate depends on the plane-length scale and on parallax from a moving low-orbit camera.
  - The daylight argument relies on the official radar and Inmarsat timeline.
  - The 3D row gradient alone could come from an oblique view. The plane having no depth of its own is the stronger point.
  - The drone palette and missing symbology could come from re-display or cropping.
- **Test 6:** the window control reuses the Test 2b registration procedure. The disputed pair itself is excluded from the 1,811 control pairs. The 0.9912 score for that pair comes from Test 2b (`out/logs/test2b.txt`).
- **Test 7:** only one compressed copy was used (the 2014 side-by-side 3D rendition). Effects smaller than about 2 px or about 20% contrast would go undetected. The drone clip was not analysed here.
- **Test 8:** the candidate generator was not run (the Grain Surgery demo produced no output outside Photoshop, and After Effects was unavailable), so no generator-based prediction was possible; the held-out tests check the measured structure only. Detection works only in flat-sky frames (unique frames about 450–1450). The Grain Surgery binaries are not redistributed; only hashes and the archive.org source are given.
- **Test 9:** one degraded thermal-palette re-encode of the drone clip. The hoaxer's colour, blur and masking steps were not modelled, so absolute scores are low. Controls are 9 other Pyromania elements plus synthetic rings, not every explosion element. Game tiles were compared at 64×64. The satellite stereo result is weak because real aircraft-to-cloud parallax at satellite range is small. The 2007 *Killing Time* comparison and HD/Pond5 versions were not tested. The 1998 VCE page was read through a search-index copy of the Wayback snapshot.
- This is statistical and physical evidence, not proof of who made the clips or how.

## Third-party material
- **Not included:** video files, the photographer's RAW files, Textures.com images, Wikimedia images, or the nyxwulf ffmpeg log. They are referenced by URL or ID in FOOTAGE.md.
- **Included under fair use for commentary/analysis:** small video stills and contact sheets (`out/frames/`, `test5_sensors/frames/`, `test7_trail/frames/`, `test9_flash/frames/`) and plots containing small crops of the video and of the claimed stock photo (`test4_clouds/plots/overlay_*.png`, `test7_trail/plots/`, and `test9_flash/plots/`, which contain small crops of Pyromania SHOCKWV frames and Duke Nukem 3D tiles). The Pyromania and Duke3D files themselves are not redistributed. Rights stay with their owners.
- **Code** is MIT-licensed (LICENSE).
