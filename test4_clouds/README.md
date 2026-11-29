# Test 4: is the MH370 "satellite" background made from stock cloud photos?

This is a clean-room test written with my own code. I looked up which images were claimed and what the dispute arguments are,
because I needed them as test inputs. I did **not** use anyone's match images, overlays or analysis as evidence.

## Inputs and provenance
- **Claimed stock set:** Textures.com **Aerials0028** (photoSetId 75131, "sky clouds blue white light"). The photographer is Jonas De Ro.
  The public API JSON is saved at provenance/api_75131.json, fetched 2026-11-29: set createdAt 2012-05-25 10:37 UTC, its 5 photo
  records have createdAt 2014-10-25. Full-res downloads need paid credits, so I used (a) the public 600-px thumbnails
  `/system/gallery/photos/Landscapes/Aerials/<id>/Aerials0028_<n>_download600.jpg`. Thumbnail #1 is now a 62-frame slideshow GIF and was
  not used. I also used (b) the photographer's public RAW archive, Google Drive id 1JT0KOI1yJEtZVzdQtVBHWzyKujFDlBrb (438 MB zip,
  19 CR2 files IMG_1827-1855, not included in the zip). These were developed with rawpy (half size, camera white balance).
- **Correspondence (my own NCC at thumbnail scale, out/textures_thumb_to_cr2.json):** Aerials0028_2/3/4/5 = IMG_1842/1843/1844/1845,
  NCC 0.976-0.984. The next-best other photo is ≤0.31. The Textures.com images and the RAWs are the same photographs.
- **Video:** footage/gd_sat_5Ok1A1fSzxY.mp4, left eye (crop 590x690+26+0), stretched x2 horizontally
  to undo the side-by-side squeeze. 6 frames for the main run (0, 300, 600, 900, 1200, 1400) and 17 frames for the dense run (0-1600, step 100).
- **Controls (35 photos):** 13 other RAWs from the same flight and camera (IMG_1827-1839, 1853-1855), which are hard negatives, plus
  22 random "Category:Clouds from above" photos from Wikimedia Commons (2000 px; list in provenance/wikimedia_controls_used.json).

## Method (code/match.py)
CLAHE grayscale → SIFT (40k features) → Lowe ratio 0.75 → RANSAC homography (8 px, 5000 iterations) → warp the photo into the frame →
NCC of Gaussian(2)-blurred images over the overlap (only computed if the overlap is ≥20%). Every reference image, claimed or control, is tried
in 4 orientations (identity, h-flip, v-flip, 180°) against every frame, and the best result is kept. The main run (6 frames, 2000-px references)
was fixed in advance. The dense runs (17 frames; 2817 px and 1000 px references) and the thumbnail runs are sensitivity checks I added after the main run.
A bug briefly made the first "dense" run use thumbnails instead of RAWs. It was kept as the thumbnail-dense run and relabelled.

## Results (out/summary.json, plots/inliers_claimed_vs_controls.png)
| run | claimed: max inliers / NCC | same-flight controls: max inliers / max NCC | Wikimedia controls: max inliers / max NCC |
|---|---|---|---|
| main (6 frames, 2000 px) | **30 / 0.61** (IMG_1844, mirrored) | 5 / 0.11 | 5 / 0.25 |
| dense (17 frames, 2817 px) | **44 / 0.937** (IMG_1844, mirrored, frame 1600) | 5 / 0.27 | 6 / 0.28 |
| dense (17 frames, 1000 px) | **39 / 0.937** | 5 / 0.25 | 5 / 0.39 |
| Textures.com thumbnails, dense | **16 / 0.934** (Aerials0028_4, mirrored) | n/a | 6 / 0.28 |

- Across all runs (about 8,000 control trials: 35 photos x 4 orientations x 6-17 frames x 5 runs), the highest control result was 6 inliers. IMG_1844 reached 24-44 inliers on frames 1400-1600, and 11-16 on frames 1200-1300.
- The match only works **mirrored**. H-flip and v-flip are equivalent once a homography is fitted, since they differ by a 180° rotation.
- At frames 1200-1400 only the right-hand cloud mass matches (NCC about 0.61). The left part of those frames does not come from IMG_1844, so
  that background is a composite, or comes from another image I didn't detect. Frames 0-1100 matched **none** of the claimed photos
  with my pipeline. That stretch of the clip is hazier and more heavily graded, so it remains unverified here.
- **Ceiling for a genuine match (code/degrade_ceiling.py):** I pushed the matched photo region itself through a stereo squeeze, gamma/contrast
  grading, added grain, H.264 compression (crf 23-36) and an unsqueeze. Its NCC against the clean version is 0.923-0.927. The observed video-vs-photo NCC
  is 0.937. A true source match is expected to be "not pixel-perfect" at about this level.
- **Footprint:** a video frame covers about 4-5% of the photo's area, at roughly 2.4 full-resolution photo pixels per left-eye video pixel.

## Dating evidence (what I could and could not verify)
- **CR2 EXIF:** Canon EOS 5D Mark II, DateTimeOriginal 2012-01-25 08:51:25 (IMG_1842) to 08:51:47 (IMG_1845). The zip entry times agree.
  *Both are editable, so they are consistent with 2012 but don't prove it.*
- **Textures.com API (provenance/api_*.json):** I checked 13 set IDs and 10 of them returned data. Every set created between 2010 and 2012 has photo
  records dated **2014-10-23 to 2014-10-25**, including Thatched0062 (set 2010-11-24), Various0292 (2010-03-09) and PlasterDamaged0206 (2011-08-17).
  So "the photos were uploaded in Oct 2014" is a site-wide re-ingestion artifact and **not evidence of a late upload**. The flip side is that the API
  can't show these particular photos were online in 2012 either. The set record says 2012-05-25.
- **Wayback (via the archive.org availability API, provenance/wayback_available.txt):** a capture exists for cgtextures.com
  Aerials0029_1_thumblarge.jpg dated **2014-02-14**, for Aerials0027_1_thumblarge.jpg dated **2013-09-30**, and for a cgtextures browse page dated 2012-07-02.
  There is **no capture of any Aerials0028 image**. web.archive.org itself is blocked from my machine, so I could **not open those captures** to
  check what they show.
- **Not verified:** a pre-May-2014 public copy of Aerials0028 images 2-5 specifically.

## Assessment of the dispute arguments
- *"Uploaded Oct 2014, after the video":* refuted as stated. The same 2014 photo-record date appears on every old set I checked, including 2010 sets.
- *"Not pixel-perfect":* expected. A known-true region pushed through plausible processing only reaches NCC of about 0.92-0.93, and the video reaches 0.937.
- *"Planted/backdated" (photos made from the video):* I can't rule this out from metadata alone. Points against it: the photos are an
  ordinary RAW sequence from one shoot, timed seconds apart, with 13 sibling frames that do *not* match. The matched frame is a small
  piece (about 5%) of a much larger, higher-resolution scene. Sibling sets from the same upload batch (Aerials0027, Aerials0029) have
  independently archived thumbnails from 2013 and early 2014. Points that remain open: I couldn't open any archived copy of Aerials0028 itself.

## Verdict
**Supports the stock-cloud match** for the late part of the clip (frames about 1200-1600): one specific photo (IMG_1844 = Textures.com Aerials0028_4),
mirrored, matches far above all 35 controls. **Dating:** strong circumstantial support for pre-2014 existence, but no direct pre-May-2014 copy of these
exact images was verifiable from my machine.

## Reproduce
```
. ../venv/bin/activate
python3 code/prep.py                                  # needs provenance/jonas_raw.bin (gdown 1JT0KOI1yJEtZVzdQtVBHWzyKujFDlBrb)
python3 code/match.py 2000 main
FRAMES="frames_dense/*.png" python3 code/match.py 2817 dense2817
FRAMES="frames_dense/*.png" python3 code/match.py 1000 dense1000
python3 code/match.py 600 thumbs ; FRAMES="frames_dense/*.png" python3 code/match.py 600 thumbsdense
python3 code/summarize.py ; python3 code/degrade_ceiling.py
FRAMEDIR=frames_dense python3 code/overlay.py out/match_dense2817.json IMG_1844 vflip sat_f1500.png 2817 plots/overlay_IMG1844_f1500.png
```
