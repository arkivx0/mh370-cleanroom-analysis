#!/usr/bin/env python3
"""Test 11 plots. Run camera_shake.py first. Writes ../plots/*.png."""
import os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
PLOTS = os.path.join(HERE, "..", "plots")
os.makedirs(PLOTS, exist_ok=True)

BG, PANEL, CYAN, ORANGE, WHITE, MUTED, GRID = "#07101d", "#0b1724", "#00e5ff", "#ff8c00", "#f4f8fc", "#92a8ba", "#1c384a"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": WHITE, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})


def style(ax):
    ax.set_facecolor(PANEL)
    ax.grid(True, color=GRID, lw=0.6)
    for sp in ax.spines.values():
        sp.set_color(GRID)


def shake_plot():
    t = np.load(os.path.join(DATA, "shake_traces.npz"))
    j = json.load(open(os.path.join(DATA, "shake.json")))
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), gridspec_kw={"width_ratios": [1.7, 1, 1.1]})
    fig.patch.set_facecolor(BG)
    tt = np.arange(240) / 24.0
    ax = axs[0]; style(ax)
    ax.plot(tt, t["wing"], color=CYAN, lw=1.4, label=f"wing edge  (range {j['wing_edge']['vertical_range_px']:.2f} px)")
    ax.plot(tt, t["nose_dy"] - t["nose_dy"][0], color=ORANGE, lw=1.0, alpha=0.85,
            label=f"nose, vertical  (r = {j['nose']['vertical_r_with_wing']:.3f})")
    ax.set_xlabel("time (s)"); ax.set_ylabel("vertical displacement (px, rel. frame 0)")
    ax.set_title("Drone clip, first 240 frames", color=WHITE, fontsize=11)
    ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=WHITE, fontsize=8, loc="lower left")

    ax = axs[1]; style(ax)
    ax.plot(t["wing_left"], t["wing_right"], ".", color=CYAN, ms=4)
    ax.set_xlabel("wing edge, left half (px)"); ax.set_ylabel("wing edge, right half (px)")
    ax.set_title(f"Rigid check: r = {j['wing_edge']['left_half_vs_right_half_r']:.3f}", color=WHITE, fontsize=11)
    ax.set_aspect("equal", adjustable="datalim")

    ax = axs[2]; style(ax)
    f = t["freqs"]
    ax.plot(f, 100 * t["psd_wing"], color=CYAN, lw=1.4)
    ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("share of power per bin (%)")
    b = j["spectrum_wing"]["band_power_pct"]
    ax.set_title(f"Wing spectrum  (0-2 Hz: {b['0-2 Hz']}%, 10-12 Hz: {b['10-12 Hz']}%)", color=WHITE, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, "camera_shake_240.png"), dpi=130, facecolor=BG)
    plt.close(fig)


def orb_plot():
    j = json.load(open(os.path.join(DATA, "orb_spacing.json")))
    fr = [r["frame"] for r in j["frames"]]
    d = [r["orb_spacing_px"] for r in j["frames"]]
    w = [r["jet_width_px"] for r in j["frames"]]
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(7.2, 4.4)); fig.patch.set_facecolor(BG); style(ax)
    ax.plot(x, d, "o-", color=CYAN, lw=2, ms=7, label="top-to-bottom orb spacing")
    ax.plot(x, w, "s-", color=ORANGE, lw=2, ms=7, label="jet bright-outline width")
    for i in range(4):
        ax.annotate(f"{d[i]:.0f}", (x[i], d[i]), textcoords="offset points", xytext=(0, 9), ha="center", color=CYAN, fontsize=9)
        ax.annotate(f"{w[i]}", (x[i], w[i]), textcoords="offset points", xytext=(0, 9), ha="center", color=ORANGE, fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels([f"F {f}" for f in fr])
    ax.set_ylim(180, 480); ax.set_ylabel("pixels (1280x720 copy)")
    ax.set_title(f"Before the flash: orb spacing {j['orb_spacing_change_pct']:+.1f}%,  jet width {j['jet_width_change_pct']:+.1f}%",
                 color=WHITE, fontsize=11)
    ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=WHITE, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, "preflash_orb_spacing.png"), dpi=130, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    shake_plot(); orb_plot()
    print("plots written")
