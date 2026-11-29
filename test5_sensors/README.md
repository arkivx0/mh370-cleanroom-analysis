# Test 5: the MH370 clips compared with real sensor data

Date: 2026-11-29. Only primary or official sources are used as evidence. Metabunk, Mick West, Forbes and similar write-ups are not relied on.

## Our own measurements (code/, *.json, plots/, frames/)

### Drone clip (YouTube 2016 itag-22 lossless transcode)
- Picture: 960x720, 4:3, pillarboxed inside 1280x720. The 4:3 shape fits RS-170/640x480 sensors.
- Frame rate: 3282 frames at 24 fps give 2130 unique frames, about 15.6 unique pictures per second. Most frames are new (run length 1: 1683 cases; run length 2: 340 cases). There are also long holds of 12–17 frames and several cuts to black. An RS-170 source (30 Hz) converted to 24 fps would make nearly every frame unique. This result is neutral to weak, because the YouTube re-encode and any screen capture could cause it.
- Palette: false-colour rainbow (cold to hot = dark/blue, green, yellow, red). 91% of saturated pixels are blue (hue bin 240–260°). Plane = green, engine and exhaust spots = yellow/red, orbs = green.
- HUD: only faint corner brackets and a centre cross. There is no text, telemetry, FOV label, polarity label, azimuth/elevation, range, time or coordinates. The mean residual over 533 moving frames (plots/drone_sensor_stats.png) shows the reticle as the only thing fixed to the frame.
- AGC: the 8 largest brightness jumps are all hard cuts to or from black frames (edits). No smooth AGC re-levelling was seen.
- Flash at about 121 s: the explosion or "portal" is drawn in the palette's COLD colours: a black/dark-purple core with a dark ring, darker than the sky (frames/drone_flash_sheet.png). On a thermal imager, an energetic flash should push pixels to the hot end of the scale or saturate them. AGC would darken the background around a hot object, not turn the event itself cold. Without the palette or polarity this is unexplained, and it counts against the clip.
- Thermal look of the plane: the airframe is warm against a cold sky, engines are hottest, and the trail is faintly visible. This is qualitatively right for MWIR/LWIR.
- Noise: Test 1 found the grain repeating every 32 and 64 unique frames, with 16-px block displacements. Fixed-pattern noise on a real focal-plane array is tied to the pixels and stays put; it does not cycle through a 32-frame sequence of shuffled tiles. No sensor-fixed bad-pixel or FPN pattern was found beyond the static reticle.

### Satellite clip (SBS 3D stream, Google Drive mirror, MP4 creation time 2014-05-19 03:59 UTC)
- On-screen text, bottom-left of each eye, with the leading character cut off by the frame edge (frames/sat_text_zoom.png):
  - 1 s: 8.834301, 93.19492
  - 20 s: 8.828827, 93.19593
  - 40 s: 8.824447, 93.209253
  - 60 s: 8.823784, 93.218712
  - 68 s: 8.823168, 93.221609
  - The numbers change smoothly, which is consistent with a panning view. Over about 67 s the change is about -1.24 km in latitude and +2.94 km in longitude, about 3.2 km in total, or about 48 m/s.
- The picture ends at about 68 s. The rest is black.
- Plane scale and speed relative to clouds:
  - The plane is about 50 px long in eye units. A 777-200ER is 63.7 m long, so GSD ≈ 1.3 m/px.
  - Relative to the cloud background the plane moves about 38 px/s (unsqueezed), about 0.75 plane lengths/s, or about 48 m/s (93 kt). This agrees with the coordinate drift.
  - That is below any flyable 777 speed. A typical landing reference speed is about 135–150 kt, and cruise is about 480 kt.
  - Caveat: a moving low-orbit camera adds parallax between a high plane and low clouds, which could be tens of m/s. A geostationary camera would add almost none.
- Stereo (plots/sat_stereo_disparity.png, stereo_map.json, plane_vs_cloud_disparity.json):
  - Disparity between the two eyes ranges from 0 to 8 px. It follows image row closely (r = -0.43 to -0.61), with larger values at the top. It barely follows brightness (r = -0.05 to -0.24).
  - The plane's disparity equals the clouds right around it: plane minus surround = -0.14 ± 0.49 px, n = 24 frames.
  - In a real two-viewpoint pair, an airliner at cruise height (about 10–11 km) should sit at a different depth from cumulus tops (about 1–3 km below). A row-ramp depth map in which objects take the depth of their surroundings is what automatic 2D-to-3D conversion produces. YouTube offered this conversion from 2011.
  - Caveat: an oblique view of a cloud deck can also produce a row gradient, so the gradient alone is not proof. The plane having no depth of its own is the stronger point.
- Colour: the image is nearly monochrome with a blue tint.
- Stock-cloud match (Test 4): Textures.com Aerials0028_4 / IMG_1844 matches satellite frames 1200–1600 (mirrored, 44 inliers, NCC 0.937). The photo's EXIF date is 2012-01-25.

## Real-sensor reference data (primary/official)
- Raytheon MTS-B data sheet (2005): IR fields of view are discrete steps (34x45° down to 0.23x0.31°) plus 2:1/4:1 electronic zoom. Video output RS-170 (525-line). https://bemil.chosun.com/nbrd/data/10040/upfile/200907/20090718001213.pdf
- RAND RR-276 (citing RAND TR-1174-AF): "IR (day-and-night monochrome)". "All modes render FMV in 480 × 640 pixels ... 3:4 proportion". There is no continuous zoom, only discrete modes. https://www.rand.org/content/dam/rand/pubs/research_reports/RR200/RR276/RAND_RR276.pdf
- DoD/Navy targeting-pod videos FLIR1 (2004), GIMBAL and GOFAST (2015), on AARO/DVIDS. These are real released IR pod footage. They are monochrome white-hot/black-hot with dense symbology: FOV, polarity, range/closure, az/el, mode text. https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/ , https://www.dvidshub.net/video/956683/gofast-uap
- Infrared FPA non-uniformity correction (NUC) and bad-pixel replacement: residual fixed-pattern noise is tied to the pixels, and NUC refreshes cause brief, visible re-levels. https://knowledge.sightlineintelligence.com/wp-content/uploads/EAN-NUC-and-DPR.pdf
- SkySat (the only commercial satellite with video in early 2014; SkySat-1 launched Nov 2013): panchromatic only, 30 fps, 30–120 s (90 s in 2014-era specs), about 1.1 m GSD, field of view at least 2.0 x 1.1 km. https://www.eoportal.org/satellite-missions/skysat , https://assets.planet.com/docs/Planet_Combined_Imagery_Product_Specs_letter_screen.pdf
- WorldView-3: still-image pushbroom scanner at 617 km altitude, 0.31 m GSD, launched 2014-08-13 (after MH370). It does not take video. https://www.l3harris.com/sites/default/files/2023-05/Maxar%20WorldView-3%20Data%20Sheet.pdf
- NRO 2.4 m telescopes donated to NASA (2012): spy-satellite-class optics are about Hubble size. https://en.wikipedia.org/wiki/2012_National_Reconnaissance_Office_space_telescope_donation_to_NASA (summary of the NASA/NRO announcement)
- Geostationary diffraction limit (our calculation): a GEO satellite is at 35,786 km. For 1.3 m GSD at 550 nm you need an aperture D ≈ 1.22·λ·R/GSD ≈ 18 m. That is about 7.5 times the 2.4 m class, so a GEO satellite cannot produce this picture. Only low-orbit optics could. A low-orbit satellite can stare at a point for at most about 1–2 minutes (SkySat 90–120 s needs a ±30–45° slew).
- YouTube 2D-to-3D conversion: added Sept 2011, automatic for 1080p uploads from Apr 2012. https://blog.youtube/news-and-events/how-were-making-even-more-3d-video/
- MH370's last primary radar fix was 18:22 UTC at about 6.58°N 96.34°E, heading NW up the Malacca Strait. https://www.atsb.gov.au/sites/default/files/investigation-reports/ae-2014-054_mh370_-_definition_of_underwater_search_areas_18aug2014.pdf . The on-screen 8.82°N 93.2°E is about 430 km further WNW, near the Nicobar Islands. That is about 29 min at 480 kt, so the location itself is reachable. This is a point for the "real" case.
- Day/night (our calculation): about 18:50 UTC at 93.2°E is about 01:00 local solar time, which is night. Sunrise there in early March is about 06:00 local solar time, which is about 23:50 UTC.
  - The satellite clip shows sunlit cumulus with shaded sides, which is a daytime visible-light scene. It also matches a daytime photograph (Test 4). Thermal-IR cloud images do not show sun-side shading.
  - So the clip would require the aircraft to be at 8.8°N 93.2°E in daylight, at least about 5.5 h after the 18:22 radar fix.
  - That conflicts with the official Inmarsat timeline: final handshakes at 00:11 and 00:19 UTC put the aircraft on the 7th arc, thousands of km to the south. The ATSB reports above give these times.
  - People who reject the Inmarsat data can dispute this. But even a loiter scenario has to explain a sunlit scene at that location.
