# Test 9 — Is the "portal"/implosion flash a stock VFX element (Pyromania SHOCKWV)?

## Verdict: **LIKELY** (drone clip) · **INCONCLUSIVE** (satellite clip on its own)

* **Asset identity and age: confirmed.** The SHOCKWV frames are inside Duke Nukem 3D's 1996 data file as tiles
  1360–1372 (`COOLEXPLOSION1` in Duke3D's `names.h`). They match SHOCKWV frames 3→14 *in order*, r = 0.92–0.99,
  so this element existed by 1996, long before March 2014. The 2017 zip dates on Archive.org don't change that.
* **Drone flash ↔ SHOCKWV: likely.** On ring/edge structure (band-pass NCC), SHOCKWV is the best real
  Pyromania element for all 3 distinct drone flash images. The clearest image, 2952, scores **0.47 against 0.24** for the
  best other element. The weakest, 2932, scores 0.12 against 0.10. A generic synthetic ring ties SHOCKWV on 2912
  (0.26 vs 0.26), although every real non-SHOCKWV element scores 0.11 or less there. That's a real but not crushing margin on a heavily processed, thermal-palette YouTube re-encode.
  It isn't a pixel-perfect match by my own measurement.
* **Satellite flash: can't tell.** The single satellite flash image is saturated, and its lower half merges into cloud.
  SHOCKWV (0.82) does no better than the controls (best 0.84, ZG01). This test can neither support nor rule out the claim.
* **Stereo:** the satellite flash shows no depth of its own. It sits at the cloud background's disparity (fit
  residual −0.09 px, against a background scatter SD of 0.43 px). It is about 0.7 px off the plane's disparity, and the left and right
  eye flashes are nearly identical (NCC 0.999, mask IoU 0.94).

Clean-room rules: primary files only (the two leaked clips as used in tests 1–8, the 1990s Pyromania
QuickTime files, the 1996 Duke Nukem 3D shareware data file), own code in `code/`, no debunker write-up used as evidence.

## Claim under test
The flash at the end of both MH370 "teleport" clips is the **"ShockWave Explosion"** element (`SHOCKWV.MOV`)
from VCE's *Pyromania! Vol. 1* stock-effects CD, which was also used (as sprite tiles) in *Duke Nukem 3D* (1996).

## Evidence files (hashes in `assets/MOV_SHA256SUMS.txt`)
| file | source | notes |
|---|---|---|
| `Pyromania_Vol.1.zip`, `Pyromania_Vol.2.zip` | Internet Archive item `pyromania-playing-with-fire-quicktime` ("Pyromania! – Playing With Fire", 1998 release of Vol 1/2/PRO) | zip-entry dates are 2017-04-09 (upload/repack date), PDF entry dated 1998-04-21 |
| `SHOCKWV.MOV` (Vol 1), `DEPTHSHO.MOV`, `BLUESHOC.MOV` (Vol 2) + 8 other elements as controls | extracted from the zips | 720×576 raw QuickTime, 36 frames each; internal `mvhd` creation time **2007-01-27 14:28:44** (SHOCKWV) |
| `Pyromania.pdf` | in both zips | lists "ShockWave Explosion" under Vol 1 Explosions; Vol 2 lists "Depth Shockwave", "Blue Shockwave" |
| `duke3d/DUKE3D.GRP` | Duke Nukem 3D shareware v1.3D (1996) | size 11,035,779 B, CRC32 **0x983AD923** — matches the shareware 1.3D entry in JFDuke3D's `grpscan.c` (listed since 2006) |

## Method (own code)
* `find_flash.py` — locate the flash frames by frame-difference spikes. Drone copy: 3 distinct flash images
  (frames 2912, 2932, 2952, each held ~20 frames). Satellite copy: 1 distinct flash image (frame 1312, held 4 frames).
* `match_drone.py` — for each drone flash image, search **every** SHOCKWV frame and DEPTHSHO frame, plus sampled
  frames of 9 other Pyromania elements and 25 procedurally generated "generic ragged shockwave rings" (null model),
  over scale (0.04–2.5×), rotation (30° steps, refined ±15°), aspect (0.8–1.25) and mirror. Coarse NCC at 1/8 res,
  refine at 1/4, final scores at 1/2 res: plain NCC, low-pass NCC, **band-pass NCC (σ 1.5–6 px — ring/edge structure)**,
  fine-band NCC, gradient NCC. `analyze_drone.py` tabulates the best score per source.
* `duke_tiles.py` / `duke_provenance.py` — extract all ART tiles from the 1996 GRP (1,159 usable) and compare each,
  over 4 rotations × mirror, to every frame of SHOCKWV and the controls.
* `sat_stereo.py` — measure L/R disparity of the satellite flash vs the cloud background and the plane.
* `match_sat_fast.py` — capped version of `match_sat.py` (see below).


## Results

### 1. Provenance and dates (primary files)
* **Duke Nukem 3D shareware v1.3D (1996):** my `DUKE3D.GRP` is 11,035,779 bytes with CRC32 0x983AD923, the exact
  shareware 1.3D signature listed in JFDuke3D's `grpscan.c`. I scanned all 1,159 usable ART tiles against every SHOCKWV frame,
  allowing for rotation and mirroring. The top hits form one consecutive run, tiles 1360–1372, that match SHOCKWV frames 3,5,6,6,7,8,9,10,11,13,14
  in time order (`plots/duke3d_1996_vs_shockwv.png`):

  | tile | SHOCKWV r (frame) | best other element r |
  |---|---|---|
  | 1360 | 0.964 (f3) | 0.961 BLUESHOC |
  | 1362 | 0.952 (f5) | 0.907 BLUESHOC |
  | 1364 | 0.980 (f6) | 0.860 BLUESHOC |
  | 1365 | 0.984 (f7) | 0.831 BLUESHOC |
  | 1367 | 0.977 (f9) | 0.791 BLUESHOC |
  | 1368 | 0.980 (f10) | 0.739 BLUESHOC |
  | 1370 | 0.990 (f11) | 0.760 FLAK1 |
  | 1372 | 0.966 (f14) | 0.898 FLAK2 |

  The early frames are small, blurry blobs that anything matches. From frame 6 on, where the ragged ring and radial streaks appear,
  SHOCKWV wins by 0.09–0.23. Tile 1360 is `COOLEXPLOSION1` in Duke3D's `names.h`.
* **Pyromania itself:** the PDF in the Archive.org copy (file date 1998-04-21) lists "ShockWave Explosion" in Vol 1.
  The MOV's internal QuickTime creation time is 2007-01-27. The zip entries are dated 2017-04-09, which is the repack or upload date, not
  the authoring date. VCE's own 1998 web page (Wayback snapshot 1998-01-30, `vce.com/pyro1.html`) lists "Shockwave explosion,
  42 frames". *The Wayback pages could not be downloaded from the analysis machine (TLS refused), so that line comes from the search
  index's copy of the snapshot.*

### 2. Drone clip (3 distinct flash images, frames 2912 / 2932 / 2952)
For each source, the best score after a full scale, rotation, aspect and mirror search (`data/drone_summary.json`):

| drone image | metric | SHOCKWV | DEPTHSHO (same family) | best other Pyromania | synthetic ring |
|---|---|---|---|---|---|
| 2912 | band-pass | **0.257** | 0.109 | 0.102 BLUESHOC | 0.262 |
| 2932 | band-pass | **0.123** | 0.061 | 0.099 AERIALEX | 0.046 |
| 2952 | band-pass | **0.469** | 0.168 | 0.240 BIGX | 0.025 |
| 2952 | fine band | **0.271** | 0.108 | 0.172 BIGX | −0.003 |
| 2912/2932/2952 | plain NCC (½ res) | 0.80 / 0.85 / 0.88 | — | 0.75 / 0.82 / 0.87 | 0.78 / 0.81 / 0.85 |

* Plain NCC hardly separates anything, because any bright blob on a dark field scores 0.7–0.87. The band-pass score, which
  measures how well the ring edge and inner texture line up, is the one that carries information.
* **Time-shift control** (`plots/drone_timeshift_curve.png`): at coarse resolution the score is almost flat across SHOCKWV frames.
  It peaks around frames 3–6, the frames where the ring has just separated from the core, and drops for frame 1 and frame 8.
  The best-scoring frames are 7, 3 and 4 for drone images 2912, 2932 and 2952. So the first drone image matches a *later* stage of the element than
  the next two, which is at least partly reversed playback and fits an "implosion". Frame-level timing is weak evidence here.
* Overlay: `plots/drone_flash_vs_shockwv.png` (magenta = drone, green = SHOCKWV). The ring outline and the core edge
  line up on 2932 and 2952. The 2912 match comes mostly from the outer ring, which is why a synthetic ring ties it.

### 3. Satellite clip (1 distinct flash image, frame 1312)
`code/match_sat_fast.py` → `data/sat_match.jsonl`, `data/sat_match_summary.json`, `plots/sat_flash_match.png`.
I used the flash's added light (1312 minus 1308) at quarter resolution, with saturation simulated by gain ×1 and ×4, and tested 152 source frames: all 36
SHOCKWV frames, 2,016 transforms each. **SHOCKWV scores 0.821, the best control 0.841 (ZG01), and synthetic rings 0.813.** No discrimination:
the saturated blob matches any round bright element. The original `match_sat.py` (half resolution, all controls) was replaced
by this capped run to keep it to about 10 minutes, and its log was empty.

### 4. Satellite stereo (`data/sat_stereo.json`, `plots/sat_flash_stereo.png`)
| | disparity R−L (px) |
|---|---|
| cloud background, 134 patches | median 4.92 (IQR 3.58–6.04); plane fit residual SD 0.43 |
| flash (mask) | 5.25, residual vs background plane **−0.09** |
| flash outline patches | median 4.88 (IQR 4.40–5.57) |
| plane | 5.99, residual **+0.50** |

The flash sits at the depth of the cloud deck behind it, not at the plane's. The two eyes' flashes are almost the same
image (NCC 0.999, edge NCC 0.987 against 0.95–0.98 for background cloud controls). That fits a flat element given the same
offset as the background in both eyes. Caveat: at satellite range the true parallax between an airliner and the cloud tops is small,
and the plane itself is only about 1 SD off the background (test 5), so this is supporting evidence at most, not proof.

## Credit where due, both sides
* **Fair points from the "real" side (e.g. Ashton Forbes and others):** the Archive.org zip dates are 2017, and the MOV metadata
  is 2007. Neither of those alone proves the element existed before 2014, so questioning them was reasonable. My drone match
  is also clearly not "pixel-perfect" on this copy. The satellite flash can't be tied to SHOCKWV by my method, and its stereo
  result is weak. The archive copy has 36 frames, while VCE's 1998 page says 42, which is an open discrepancy (probably trimmed
  frames in the QuickTime release, but I haven't verified that).
* **What settles the date question:** the 1996 Duke Nukem 3D file I verified independently, with a 2006-listed checksum, holds the same frames in
  sequence. Nobody could have planted the element there after 2014.
* **Limitations:** one degraded thermal-palette re-encode of the drone clip, possibly different from the earliest upload.
  Matches use NCC after warping, and the hoaxer's colour, blur and masking steps weren't modelled, so absolute scores are low.
  Controls are 9 other Pyromania elements plus synthetic rings, not every explosion element ever made. The tile comparison
  is at 64×64. I didn't test the 2007 *Killing Time* comparison others cite, or Pond5 or HD versions.

## Files
`code/` (all scripts), `data/` (raw results), `plots/drone_flash_vs_shockwv.png`, `plots/drone_band_ncc_by_source.png`,
`plots/drone_timeshift_curve.png`, `plots/duke3d_1996_vs_shockwv.png`, `plots/sat_flash_match.png`, `plots/sat_flash_stereo.png`.
**Not included (copyright):** the Pyromania zips/MOVs, their extracted frames, `DUKE3D.GRP` and the extracted tile
cache (`data/duke_tiles/tiles.npz`). Hashes are in `data/MOV_SHA256SUMS.txt`. The comparison plots contain small crops for
commentary/analysis (fair use); rights stay with their owners.

## Reproducing
1. Download `Pyromania_Vol.1.zip` and `Pyromania_Vol.2.zip` from https://archive.org/details/pyromania-playing-with-fire-quicktime,
   check them against `data/MOV_SHA256SUMS.txt`, extract the MOVs into `test9_flash/assets/`, and export each to
   `assets/frames/<NAME>/NNN.png` with `ffmpeg -i X.MOV assets/frames/X/%03d.png`.
2. Put the Duke Nukem 3D shareware v1.3D `DUKE3D.GRP` (CRC32 0x983AD923) in `assets/duke3d/`, then run `code/duke_tiles.py`
   and `code/duke_provenance.py`.
3. Drone/satellite frames are in `frames/` (`code/find_flash.py`, run from `test9_flash/`, locates the flash frames in the footage from FOOTAGE.md).
   Run `code/match_drone.py` then `code/analyze_drone.py` (about 80 min on 7 cores), `code/sat_stereo.py`, and
   `code/match_sat_fast.py` then `code/analyze_sat.py` (about 10 min).
