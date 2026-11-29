# Test 8: Was the drone clip's noise made by After Effects "Add Grain" / Grain Surgery?

**Verdict: INCONCLUSIVE on "it was Add Grain specifically". The noise is definitely synthetic and repeating, and its structure
is CONSISTENT WITH (but not unique to) a grain plug-in that reuses a fixed set of grain frames and moves them around.**
I could not run Add Grain or Grain Surgery, so I can't confirm or rule out that it was this tool.

Clean-room rules: I did not open Mick West's noise-generator repo or README, Metabunk, Boge's repo, or any rebuttal write-ups.
All code here is mine. The only outside sources were Adobe's own help page and a 2003 Grain Surgery demo from an archived
magazine cover disc (provenance below).

## 1. What the noise actually does (drone clip, measured)
Clip: `ny_h265-lossless-uav-capture-regicide-anon.mp4`, 960x720 active area, 3282 frames, which is 2045 unique frames
once held/duplicate frames are removed. "Lag" means unique frames. The residual is the frame minus a 1.5-px blur, minus the
median of its 6 neighbouring frames, with scene edges masked out. Numbers are in `data/noise_structure.json`.

| property | measured | evidence |
|---|---|---|
| Main cycle | **64 unique frames**, repeating at 128, 192 and 256. Lags 32 and 96 repeat weakly | Matches at 64/128/192/256 run ~4.5x the background rate; 32/96 run ~1.8x; no other lag up to 259 stands out (`plots/structure_summary.png` a) |
| Direction | **Sideways only.** Whole full-height columns move; nothing shifts up or down | Strong matches at lag 32: 1283 at dy=0 vs ~250 at every other dy (chance level). Lag 64: 4316 vs ~200 (panel b) |
| Shift size | **Whole multiples of 16 px** | 88% (lag 32) and 94% (lag 64) of strong matches; only 1-3.5% have zero shift. Sub-pixel profiles peak sharply, within 1 px, at the 16-px multiples |
| Unit that moves | Column segments **32 or 48 px wide**, i.e. 2-3 blocks of 16 px | Consensus maps per window (`lag64_consensus_maps_dx_by_strip_x`) |
| Rearrangement pattern | Fixed within an epoch of about 64 frames, then changes. Often swaps pairs of segments (+/-48 px), or reverses segment order within groups of 4 (~176 px) or 16 (~700 px) | Same shift at t and t+k: 67% at k=1, 50% at k=32, 0% at k=64. Panel d shows the full mirror swap in unique frames 925-987 |
| Colour | Cb and Cr follow the **same** column map as luma, so it's one colour noise layer | Score at the luma-predicted position: Y 0.26, Cb 0.35, Cr 0.21, vs ~0.003 elsewhere (`data/chroma_check.json`) |
| Grain size | About 1 px correlation length at 960x720, after 2+ codec generations | Match peak falls to about half at +/-1 px |
| Where it shows | Unique frames ~450-1450 (flat sky); fewer detections where the scene is busy | `plots/strip_map_kymograph.png` |

Correction to my own Test 1: the codec's 16-px block grid makes any frame pair correlate slightly at 16-px multiples.
That's why Test 8 only counts matches above a null threshold taken from non-cycle lags 29/35/61/67. Even so, the
real repeats stand out at 32/64 and nowhere else.

## 2. Held-out tests (no generator, so these test the measured structure, not Add Grain)
- **A, composition.** I chained the lag-64 map (t to t+64) with the next one (t+64 to t+128) to predict where each strip of
  frame t lands in frame t+128. I then checked the prediction against a direct t vs t+128 comparison that was never used for
  fitting. Over 621 strips: predicted position is the best match **27.4%** of the time (mean NCC 0.18). Shuffled-chain
  control: 2.7% (NCC 0.03). Random positions: 0.16% (NCC 0.008). (`data/heldout_A.json`)
- **B, epoch constancy.** I learned the lag-64 map from even frames only and predicted odd frames' best matches (exact to
  +/-1 px out of 953 positions). Same window: **21.6%** (2335/10816). Map from a window 192 frames away: 8.5%. Targets
  shuffled across strips: 1.8%. Same procedure at non-cycle lag 61: 6% (6/96). Chance: 0.3%. (`data/heldout_B.json`)

Conclusion: the noise is a fixed bank of grain re-used every 64 frames, cut into 16-px-quantised column segments that get
rearranged in fixed per-epoch patterns. A real camera sensor doesn't do this, and neither does fresh per-frame noise.

## 3. Trying to get the candidate generator
- **Adobe's documentation** (helpx.adobe.com, "Noise and Grain effects") says Add Grain and Match Grain "have an internal
  randomizer that changes the positions of the noise pixels between frames". It also says each Random Seed is "one of 100
  possible variations". That fits a re-used grain source being repositioned, which matches the shape of what I measured.
  But the docs say nothing about 64-frame cycles, 16-px quantisation, or column segments.
- **Grain Surgery 2 demo.** `GS2PSDemoInstall.exe`, dated 2003-01-07, comes from the PC World May 2004 cover CD on the
  Internet Archive (item `2004_02_18_PCWMAY04-CD`, ISO path `Software/Featured/Grain Surgery v2/`). SHA-256 hashes are
  in `data/grain_surgery_demo_provenance_sha256.txt`. It installed under Wine and gave
  `Add Grain 2.8bf` ("Add Grain 2.0 DEMO build (Jan 1 2003)", 8-bit RGB only).
  - Running it failed. Hosted in IrfanView's 8BF host under Wine, the filter returned at once, with no dialog and no
    grain added (the output was identical to the flat grey input). It may need a real Photoshop host. I stopped there.
  - Static look: the grain isn't stored as an embedded tile. The resources are UI bitmaps and the plugin descriptors
    (PIPL/AETE), so the grain is generated in code. I didn't reverse-engineer the code.
  - Even if it had run, it's the **Photoshop still-image** version. It has no time axis, and the quick-start guide doesn't
    mention seeds or animation. The 64-frame cycle and the per-epoch rearrangement can only come from the video side
    (After Effects), so this demo couldn't have confirmed the key temporal fingerprint anyway.
- **After Effects** itself: I didn't use it. There's no legitimate free pre-2014 copy, and it won't run here.
- The Wayback Machine (web.archive.org) can't be reached from this box, so I couldn't check archived visinf.com pages.

## 4. How specific is this structure to Add Grain?
| generator type | expected fingerprint | matches the footage? |
|---|---|---|
| Real sensor / fresh random noise each frame | no repeats | **No** |
| Pre-rendered grain plate looped every N frames | repeats with **zero** shift | **No** (zero shift is only 1-3.5% of matches) |
| One big grain plate moved by a random 2-D offset each frame | matches at many lags, often vertical shifts, one shift for the whole frame | **No** (vertical shift is always 0; several different shifts per frame) |
| Random shuffle of 16-px strips each cycle (my own synthetic control from Test 1) | 16-px shifts, period = cycle | Partly. But the footage moves 32/48-px segments in mirror/swap patterns, not independent 16-px strips |
| A grain effect that re-uses a finite set of grain frames (finite seeds) and repositions blocks between frames, which is how Adobe describes Add Grain | a cycle, block-quantised sideways moves | **Consistent**, but I couldn't verify Add Grain's actual cycle length, block size or rearrangement rule |

The structure is unusual and clearly synthetic. It rules out simple loops, plates and sensor noise. Without the real
generator I can't say whether Add Grain is the only tool that makes it, or even one that does.

## Credit where due
- **To those who flagged the noise:** the repeating, sideways-shifted noise is real and independently reproduced here.
  The noise was added by software.
- **To Ashton Forbes and others pushing back:** a fingerprint "match" without the generator in hand is a claim, not a
  proof. I couldn't make Add Grain or Grain Surgery produce this pattern, so "it's Add Grain" is unconfirmed by me. Also,
  synthetic noise on the final video doesn't by itself say what's underneath. Noise can be added during later re-processing,
  so this test speaks to how the file was processed. It's one strand of the fake case,
  not all of it.

## Limitations
- One compressed copy (2016 YouTube re-encode, then a lossless re-wrap). Detection only works in flat regions (unique frames ~450-1450).
- Unique-frame lags assume the frame holds were added after the noise. The tidy 64/128/192/256 peaks support that.
- The satellite clip was not analysed here; Test 1 found nothing there.

## Files
- `code/`: `res.py` residuals; `stripmap.py` strip matcher; `map32.py`/`map8.py` full maps; `lagscan.py`;
  `an1-an4.py`; `heldout_a.py`, `heldout_b.py`; `chroma.py`; `plot_*.py`; `make_structure_json.py`. Exploratory/discarded:
  `xcorr_global.py`, `blockmap.py`, `tilesig.py`, `dyscan.py`, `diag.py`, `autoc.py` (these showed the codec-grid confound).
- `data/`: `noise_structure.json` (main summary), `heldout_A.json`, `heldout_B.json`, `hits_stability.json`, `chroma_check.json`, maps (.npz), provenance hashes.
- `plots/structure_summary.png`, `plots/strip_map_kymograph.png`.
- The Grain Surgery binaries are NOT in this repo; they're copyrighted. Only their SHA-256 hashes are included.
- Not included (over 5 MB; regenerate with `map32.py` / `map8.py`): `data/map32_0_1979.npz` (84 MB), `data/map8.npz` (13 MB).
- Run from `test8_grain_generator/code/` after the Test 1–3 decode cache exists in `work/` (`res.py` imports the root `code/` helpers).
