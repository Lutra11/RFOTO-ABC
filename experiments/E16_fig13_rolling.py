#!/usr/bin/env python3
"""Fig13 replacement: rolling optimization over 20 episodes (R2C4 extension).
Mirrors the style of analyze_and_plot.fig416 but reads exp507 (20 episodes)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "datas" / "raw_results"
OUT = ROOT / "images" / "revision_pdf"
OUT.mkdir(parents=True, exist_ok=True)

BLUE = "#0F4D92"
GREEN = "#238B45"
GRAY = "#6B7280"
COLORS = {
    "Cold-RFOTO": BLUE,
    "Warm-RFOTO": GREEN,
    "Standard-ABC": GRAY,
    "Delay-Greedy": "#C05C21",
}


def clean_axis(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", alpha=0.25, linewidth=0.4)
    ax.tick_params(labelsize=6.8)


def main():
    d = pd.read_csv(RAW / "RAW_DATA34.csv")
    algs = ["Cold-RFOTO", "Warm-RFOTO", "Standard-ABC", "Delay-Greedy"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.55), gridspec_kw={"wspace": 0.36})

    # (a) slot-index mean objective across episodes
    for alg in algs:
        sd = d[d.algorithm == alg]
        g = sd.groupby("slot")["objective"].mean()
        axes[0].plot(g.index, g.values, color=COLORS[alg], label=alg, alpha=0.95, linewidth=0.9)
    axes[0].set_xlabel("Time slot")
    axes[0].set_ylabel("Mean objective (20 episodes)")
    axes[0].legend(frameon=False, ncol=1, fontsize=6.8)
    clean_axis(axes[0])

    # (b) decision time per slot
    means = d.groupby("algorithm")["runtime_s"].mean().reindex(algs)
    axes[1].bar(range(len(algs)), means, color=[COLORS[a] for a in algs], edgecolor="#374151", linewidth=0.5)
    axes[1].set_xticks(range(len(algs)), ["Cold", "Warm", "ABC", "Greedy"], rotation=25)
    axes[1].set_ylabel("Decision time per slot (s)")
    clean_axis(axes[1])

    # (c) assignment changes split by per-slot load state (state is
    # episode-dependent; the old cross-episode slot mean mixed states)
    warm = d[d.algorithm == "Warm-RFOTO"]
    hi = warm[warm.load_state == "high"]
    lo = warm[warm.load_state == "low"]
    axes[2].plot(hi.slot, hi.assignment_changes, color="#B2182B", lw=0.5,
                 marker="o", ms=1.7, alpha=0.5, label="High-load state")
    axes[2].plot(lo.slot, lo.assignment_changes, color=GREEN, lw=0.5,
                 marker="o", ms=1.7, alpha=0.5, label="Low-load state")
    axes[2].axhline(hi.assignment_changes.mean(), color="#B2182B", lw=0.8, ls="--", alpha=0.7)
    axes[2].axhline(lo.assignment_changes.mean(), color=GREEN, lw=0.8, ls="--", alpha=0.7)
    axes[2].set_xlabel("Time slot")
    axes[2].set_ylabel("Assignment changes")
    axes[2].legend(frameon=False, fontsize=6.2)
    clean_axis(axes[2])

    fig.tight_layout()
    out = OUT / "Fig13_Dynamic_Warm_Start.pdf"
    fig.savefig(out, bbox_inches="tight")
    print(f"saved {out}")


if __name__ == "__main__":
    main()
