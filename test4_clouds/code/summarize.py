import json, numpy as np, os, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = {}
for tag in ('main', 'dense2817', 'dense1000', 'thumbs', 'thumbsdense'):
    R = json.load(open(f'{B}/out/match_{tag}.json')); groups = sorted(set(r['group'] for r in R)); S[tag] = {}
    for g in groups:
        rr = [r for r in R if r['group'] == g]; refs = sorted(set(r['ref'] for r in rr))
        best = {k: max((r for r in rr if r['ref'] == k), key=lambda r: (r['inliers'], np.nan_to_num(r['ncc'], nan=-1))) for k in refs}
        nccs = [r['ncc'] for r in rr if r['inliers'] >= 4 and np.isfinite(r['ncc'])]
        S[tag][g] = dict(n_refs=len(refs), n_trials=len(rr), max_inliers=max(b['inliers'] for b in best.values()),
                         best_per_ref={k: (b['inliers'], None if not np.isfinite(b['ncc']) else round(b['ncc'], 3), b['orient'], b['frame']) for k, b in best.items()},
                         ncc_when_4plus_inliers=dict(n=len(nccs), max=float(max(nccs)) if nccs else None, p95=float(np.percentile(nccs, 95)) if nccs else None))
        print(f"{tag:11s} {g:24s} refs={len(refs):2d} trials={len(rr):5d} max_inliers={S[tag][g]['max_inliers']:3d} ncc(>=4 inl) n={len(nccs)} max={S[tag][g]['ncc_when_4plus_inliers']['max']}")
    # per-frame coverage for claimed
    cl = [r for r in R if r['group'].startswith('claimed')]
    for fr in sorted(set(r['frame'] for r in cl)):
        b = max((r for r in cl if r['frame'] == fr), key=lambda r: r['inliers'])
        if b['inliers'] >= 8: print(f"    {fr}: best claimed {b['ref']} {b['orient']} inliers={b['inliers']} ncc={b['ncc']:.3f}")
json.dump(S, open(f'{B}/out/summary.json', 'w'), indent=1, default=str)
# plot: best inliers per reference, dense2817 + thumbsdense
fig, axs = plt.subplots(1, 2, figsize=(13, 4))
for ax, tag, title in ((axs[0], 'dense2817', 'Jonas De Ro RAWs (developed, 2817 px) vs 17 video frames'), (axs[1], 'thumbsdense', 'Textures.com public 600-px thumbnails vs 17 video frames')):
    pts = []
    for g, col in (('claimed', 'crimson'), ('claimed_textures_thumb', 'crimson'), ('control_same_flight', 'orange'), ('control_wikimedia', 'gray')):
        if g not in S[tag]: continue
        for k, (inl, ncc, o, f) in S[tag][g]['best_per_ref'].items(): pts.append((inl, ncc if ncc is not None else 0, col, k))
    pts.sort(key=lambda p: -p[0])
    ax.bar(range(len(pts)), [p[0] for p in pts], color=[p[2] for p in pts]); ax.set_xticks(range(len(pts)), [p[3].replace('_download600', '') for p in pts], rotation=90, fontsize=6)
    ax.set_ylabel('best RANSAC inliers (any frame, any flip)'); ax.set_title(title + '\nred=claimed, orange=same-flight other photos, gray=Wikimedia clouds', fontsize=8)
plt.tight_layout(); plt.savefig(f'{B}/plots/inliers_claimed_vs_controls.png', dpi=110)
