"""Own-code background match: SIFT + Lowe ratio + RANSAC homography, then NCC after warping.
Parameters fixed before running: CLAHE(2.0, 8x8) gray; reference images scaled so max side = MAXSIDE; 4 orientations
(id, hflip, vflip, rot180) tried for EVERY image (claimed and control alike); ratio 0.75; RANSAC reproj 8 px, 5000 iters;
NCC on Gaussian(2)-blurred CLAHE gray over the warped overlap, only if overlap >= 20% of the frame."""
import os, sys, glob, json, numpy as np, cv2
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAXSIDE = int(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else 2000
TAG = sys.argv[2] if __name__ == "__main__" and len(sys.argv) > 2 else "main"
clahe = cv2.createCLAHE(2.0, (8, 8)); sift = cv2.SIFT_create(nfeatures=40000)
def prep(img, maxside=None):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    if maxside and max(g.shape) > maxside:
        s = maxside / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return clahe.apply(g)
ORI = {'id': lambda g: g, 'hflip': lambda g: g[:, ::-1], 'vflip': lambda g: g[::-1], 'rot180': lambda g: g[::-1, ::-1]}
def refs():
    out = []
    if not TAG.startswith('thumbs'):
        claimed = {f'IMG_{n}' for n in range(1840, 1846)}
        for f in sorted(glob.glob(f'{B}/stock/raw_dev/*.jpg')):
            n = os.path.basename(f)[:-4]; out.append((n, 'claimed' if n in claimed else 'control_same_flight', f))
        for f in sorted(glob.glob(f'{B}/controls/wikimedia/*.jpg')): out.append((os.path.basename(f)[:-4], 'control_wikimedia', f))
    else:  # low-res textures.com public thumbnails vs Wikimedia controls at the same size
        for f in sorted(glob.glob(f'{B}/stock/Aerials0028_[2-5]_download600.jpg')): out.append((os.path.basename(f)[:-4], 'claimed_textures_thumb', f))
        for f in sorted(glob.glob(f'{B}/controls/wikimedia/*.jpg')): out.append((os.path.basename(f)[:-4], 'control_wikimedia', f))
    return out
def ncc(a, b, m):
    a = a[m].astype(np.float64); b = b[m].astype(np.float64); a -= a.mean(); b -= b.mean()
    return float((a*b).sum() / np.sqrt((a*a).sum() * (b*b).sum()))
if __name__ == '__main__':
    frames = sorted(glob.glob(os.environ.get('FRAMES', f'{B}/frames/sat_f*.png')))
    F = {}
    for f in frames:
        g = prep(cv2.imread(f)); k, d = sift.detectAndCompute(g, None); F[f] = (g, k, d)
    bf = cv2.BFMatcher(cv2.NORM_L2); rows = []
    for name, group, path in refs():
        g0 = prep(cv2.imread(path), MAXSIDE)
        for oname, fn in ORI.items():
            g = np.ascontiguousarray(fn(g0)); kr, dr = sift.detectAndCompute(g, None)
            for f, (gf, kf, df) in F.items():
                row = dict(ref=name, group=group, orient=oname, frame=os.path.basename(f), n_kp_ref=len(kr), inliers=0, good=0, ncc=np.nan, overlap=0.0)
                if dr is not None and len(kr) >= 10:
                    mm = bf.knnMatch(df, dr, k=2); good = [m for m, n in (p for p in mm if len(p) == 2) if m.distance < 0.75 * n.distance]
                    row['good'] = len(good)
                    if len(good) >= 8:
                        src = np.float32([kr[m.trainIdx].pt for m in good]); dst = np.float32([kf[m.queryIdx].pt for m in good])
                        H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 8.0, maxIters=5000, confidence=0.999)
                        if H is not None:
                            row['inliers'] = int(inl.sum()); row['H'] = H.tolist()
                            w = cv2.warpPerspective(g, H, (gf.shape[1], gf.shape[0])); m = cv2.warpPerspective(np.ones_like(g), H, (gf.shape[1], gf.shape[0])) > 0
                            m = cv2.erode(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; row['overlap'] = float(m.mean())
                            if m.mean() >= 0.2:
                                row['ncc'] = ncc(cv2.GaussianBlur(w, (0, 0), 2), cv2.GaussianBlur(gf, (0, 0), 2), m)
                rows.append(row)
            best = max((r for r in rows if r['ref'] == name and r['orient'] == oname), key=lambda r: r['inliers'])
            print(f"{name:22s} {group:22s} {oname:6s} best inliers={best['inliers']:4d} ({best['frame']}) ncc={best['ncc']:.3f}", flush=True)
    os.makedirs(f'{B}/out', exist_ok=True); json.dump(rows, open(f'{B}/out/match_{TAG}.json', 'w'), default=float)
