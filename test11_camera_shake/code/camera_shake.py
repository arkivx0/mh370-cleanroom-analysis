#!/usr/bin/env python3
"""Test 11: camera shake in the first 240 drone frames, plus the pre-flash orb spacing (F1274-1277).

Usage (from anywhere):
    python3 camera_shake.py [path/to/ny_h265-lossless-uav-capture-regicide-anon.mp4]

Default input is <repo root>/footage/ny_h265-lossless-uav-capture-regicide-anon.mp4.
Writes ../data/shake.json, ../data/orb_spacing.json, ../data/shake_traces.npz (small).
Original code. No third-party analysis was used.
"""
import os, sys, json
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VID = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "footage", "ny_h265-lossless-uav-capture-regicide-anon.mp4")
DATA = os.path.join(HERE, "..", "data")
os.makedirs(DATA, exist_ok=True)

N = 240          # first 10 s at 24 fps
FPS = 24.0
LEVEL = 100.0    # green-channel level of the wing's lower edge
X0, X1 = 350, 1050   # columns used for the wing edge (clear of the nose and the pillarboxes)


def read_frames(path, start, count):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    out = []
    for _ in range(count):
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    cap.release()
    if len(out) != count:
        raise SystemExit(f"could not read {count} frames from {path} at {start}")
    return out


def wing_edge(g, cols):
    """Sub-pixel row where the green channel falls through LEVEL, going down, per column."""
    ys = []
    for x in cols:
        prof = g[20:180, x]
        idx = np.where(prof < LEVEL)[0]
        if len(idx) and idx[0] > 0:
            k = idx[0]
            ys.append(20 + (k - 1) + (prof[k-1] - LEVEL) / (prof[k-1] - prof[k] + 1e-9))
    return float(np.mean(ys)), np.array(ys)


def peak_sub(p):
    k = int(np.argmax(p))
    if 0 < k < len(p) - 1:
        d = p[k-1] - 2*p[k] + p[k+1]
        if abs(d) > 1e-6:
            return k + 0.5 * (p[k-1] - p[k+1]) / d
    return float(k)


def spectrum(y):
    y = y - np.mean(y)
    n = len(y)
    f = np.fft.rfftfreq(n, d=1.0/FPS)
    p = np.abs(np.fft.rfft(y * np.hanning(n))) ** 2
    p = p / p.sum()
    bands = {}
    for lo, hi in [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 12.01)]:
        m = (f >= lo) & (f < hi)
        bands[f"{lo:.0f}-{min(hi, 12):.0f} Hz"] = round(float(p[m].sum() * 100), 1)
    d1 = np.diff(y)
    turns = int(np.sum(d1[:-1] * d1[1:] < 0))
    zc = int(np.sum(y[:-1] * y[1:] < 0))
    alt = float(np.mean(y * (-1.0) ** np.arange(n)))
    return f, p, {
        "nyquist_12Hz_bin_power_pct": round(float(p[-1] * 100), 1),
        "even_minus_odd_frame_offset_px": round(-2 * alt, 3),
        "band_power_pct": bands,
        "turning_points": turns, "turning_points_per_s": round(turns / (n / FPS), 2),
        "zero_crossings": zc, "zero_crossings_per_s": round(zc / (n / FPS), 2),
        "lag1_autocorr": round(float(np.corrcoef(y[:-1], y[1:])[0, 1]), 4),
        "lag2_autocorr": round(float(np.corrcoef(y[:-2], y[2:])[0, 1]), 4),
        "peak_freq_hz_above_1Hz": round(float(f[1:][np.argmax(p[1:])]), 2),
    }


def shake():
    fr = read_frames(VID, 0, N)
    cols = np.arange(X0, X1)
    mid = len(cols) // 2
    all_y, left_y, right_y = [], [], []
    for f in fr:
        g = f[:, :, 1].astype(np.float32)
        m, ys = wing_edge(g, cols)
        all_y.append(m); left_y.append(float(ys[:mid].mean())); right_y.append(float(ys[mid:].mean()))
    wy = np.array(all_y); wy -= wy[0]
    wl = np.array(left_y); wl -= wl[0]
    wr = np.array(right_y); wr -= wr[0]

    # Nose: phase correlation of the left-side nose region (green channel) against frame 0
    ny0, ny1, nx0, nx1 = 230, 660, 165, 330
    ref = fr[0][ny0:ny1, nx0:nx1, 1].astype(np.float32)
    win = cv2.createHanningWindow((nx1 - nx0, ny1 - ny0), cv2.CV_32F)
    ndx, ndy = [0.0], [0.0]
    for i in range(1, N):
        (dx, dy), _ = cv2.phaseCorrelate(ref, fr[i][ny0:ny1, nx0:nx1, 1].astype(np.float32), win)
        ndx.append(float(dx)); ndy.append(float(dy))
    ndx, ndy = np.array(ndx), np.array(ndy)

    # Reticle: locate the top-left corner bracket on the 240-frame mean, then compare its
    # position between the 30 frames where the wing is lowest and the 30 where it is highest.
    mean_g = np.mean([f.astype(np.float32) for f in fr], axis=0).mean(axis=2)
    patch = mean_g[160:230, 410:490]
    rm = patch.mean(axis=1); cm = patch.mean(axis=0)
    row_hp = rm - cv2.GaussianBlur(rm.reshape(-1, 1), (1, 9), 0).ravel()
    col_hp = cm - cv2.GaussianBlur(cm.reshape(1, -1), (9, 1), 0).ravel()
    ry = 160 + int(np.argmax(row_hp)); rx = 410 + int(np.argmax(col_hp))
    hi = np.argsort(wy)[-30:]; lo = np.argsort(wy)[:30]
    m_hi = np.mean([fr[i].astype(np.float32) for i in hi], axis=0).mean(axis=2)
    m_lo = np.mean([fr[i].astype(np.float32) for i in lo], axis=0).mean(axis=2)
    p_hi = m_hi[ry-15:ry+25, rx-15:rx+45]; p_lo = m_lo[ry-15:ry+25, rx-15:rx+45]
    ret_shift = peak_sub(p_hi[:, 15:45].mean(axis=1)) - peak_sub(p_lo[:, 15:45].mean(axis=1))
    wing_shift = float(wy[hi].mean() - wy[lo].mean())
    nose_shift = float(ndy[hi].mean() - ndy[lo].mean())

    freqs, psd, spec = spectrum(wy)
    _, _, spec_nose = spectrum(ndy)
    out = {
        "input": os.path.basename(VID),
        "frames": [0, N - 1], "fps": FPS,
        "wing_edge": {
            "method": f"green channel, sub-pixel crossing of level {LEVEL:.0f} at the wing's lower edge, mean over columns {X0}-{X1-1}",
            "vertical_range_px": round(float(wy.max() - wy.min()), 3),
            "min_px": round(float(wy.min()), 3), "max_px": round(float(wy.max()), 3),
            "std_px": round(float(wy.std()), 3),
            "left_half_vs_right_half_r": round(float(np.corrcoef(wl, wr)[0, 1]), 5),
        },
        "nose": {
            "method": f"phase correlation of green-channel ROI y{ny0}-{ny1}, x{nx0}-{nx1} vs frame 0",
            "vertical_range_px": round(float(ndy.max() - ndy.min()), 3),
            "horizontal_range_px": round(float(ndx.max() - ndx.min()), 3),
            "vertical_r_with_wing": round(float(np.corrcoef(wy, ndy)[0, 1]), 5),
        },
        "hi_vs_lo_wing_frames": {
            "definition": "mean of 30 frames with highest wing position minus mean of 30 frames with lowest",
            "reticle_corner_xy": [rx, ry],
            "wing_dy_px": round(wing_shift, 3),
            "nose_dy_px": round(nose_shift, 3),
            "reticle_dy_px": round(float(ret_shift), 3),
            "reticle_to_wing_ratio": round(float(ret_shift / (wing_shift + 1e-9)), 3),
        },
        "spectrum_wing": spec,
        "spectrum_nose": spec_nose,
    }
    np.savez_compressed(os.path.join(DATA, "shake_traces.npz"), wing=wy, wing_left=wl, wing_right=wr,
                        nose_dy=ndy, nose_dx=ndx, freqs=freqs, psd_wing=psd)
    with open(os.path.join(DATA, "shake.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    return out


def centroid(img, y0, x0, cy, cx, r=8):
    p = img[y0+cy-r:y0+cy+r+1, x0+cx-r:x0+cx+r+1]
    p = np.maximum(0, p - np.median(p))
    yy, xx = np.mgrid[-r:r+1, -r:r+1]
    s = p.sum() + 1e-9
    return (x0 + cx + float((p*xx).sum()/s), y0 + cy + float((p*yy).sum()/s))


def orbs():
    frames = [1274, 1275, 1276, 1277]
    fr = read_frames(VID, frames[0], 4)
    rows = []
    for idx, f in zip(frames, fr):
        b, g = f[:, :, 0].astype(np.float32), f[:, :, 1].astype(np.float32)
        jet = g[:, 160:1120] > 80
        xs = np.where(jet)[1]
        jw = int(xs.max() - xs.min() + 1)
        img = b + 1.5 * g
        # top orb: above the jet (y < 235); bottom orb: below the jet (y > 415)
        (ty0, ty1, tx0, tx1), (by0, by1, bx0, bx1) = (60, 235, 300, 520), (415, 660, 380, 600)
        tr = img[ty0:ty1, tx0:tx1]; br = img[by0:by1, bx0:bx1]
        ty, tx = np.unravel_index(np.argmax(tr), tr.shape)
        by, bx = np.unravel_index(np.argmax(br), br.shape)
        tp = centroid(img, ty0, tx0, ty, tx); bp = centroid(img, by0, bx0, by, bx)
        d = float(np.hypot(tp[0]-bp[0], tp[1]-bp[1]))
        rows.append({"frame": idx, "top_orb": [round(tp[0], 1), round(tp[1], 1)],
                     "bottom_orb": [round(bp[0], 1), round(bp[1], 1)],
                     "orb_spacing_px": round(d, 1), "jet_width_px": jw})
    d0, d1 = rows[0]["orb_spacing_px"], rows[-1]["orb_spacing_px"]
    w0, w1 = rows[0]["jet_width_px"], rows[-1]["jet_width_px"]
    out = {"input": os.path.basename(VID), "frames": rows,
           "orb_spacing_change_pct": round((d1 - d0) / d0 * 100, 1),
           "jet_width_change_pct": round((w1 - w0) / w0 * 100, 1),
           "method": "orb centres = intensity-weighted centroids (B + 1.5*G) in windows above y=235 and below y=415; jet width = horizontal span of G > 80 within x 160-1120"}
    with open(os.path.join(DATA, "orb_spacing.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    print(json.dumps(shake(), indent=2))
    print(json.dumps(orbs(), indent=2))
