"""Redraw Fig09 (resource scarcity heatmaps) and Fig10 (scenario transfer bars)
with the 20-run merged data (exp412b / exp417b), preserving the original
analyze_and_plot.py styling."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from E4_tables_figures import COLORS, clean_axis, save_figure, read

RAW = ROOT / "datas" / "raw_results"


def fig09_20():
    d = pd.read_csv(RAW / "exp412b_resource_scarcity20.csv")
    metrics = [("delay_mean_s", "Mean delay (s)", "Blues"), ("violation_rate", "Violation rate", "Reds"), ("offload_rate", "Offloading ratio", "YlGn")]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.55), gridspec_kw={"wspace": 0.28})
    for ax, (metric, label, cmap) in zip(axes, metrics):
        pivot = d.pivot_table(index="cpu_scale", columns="bandwidth_scale", values=metric, aggfunc="mean").sort_index(ascending=False)
        im = ax.imshow(pivot.to_numpy(), cmap=cmap, aspect="auto")
        for i in range(pivot.shape[0]):
            for j in range(pivot.shape[1]):
                value = pivot.iloc[i, j]
                ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=6.3, color="#111827")
        ax.set_xticks(range(len(pivot.columns)), [f"{v:g}" for v in pivot.columns])
        ax.set_yticks(range(len(pivot.index)), [f"{v:g}" for v in pivot.index])
        ax.set_xlabel(r"Bandwidth scale $\eta_B$")
        ax.set_ylabel(r"Compute scale $\eta_F$" if ax is axes[0] else "")
        ax.set_title(label, fontsize=9, pad=4)
    save_figure(fig, "Fig09_Resource_Scarcity")


def fig10_20():
    d = pd.read_csv(RAW / "exp417b_ood20.csv")
    cases = ["in_distribution", "bursty_heavy_load", "strong_server_heterogeneity", "channel_estimation_shift"]
    labels = ["In-distribution", "Bursty load", "Strong heterogeneity", "Channel shift"]
    algs = ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy"]
    x = np.arange(len(cases))
    width = 0.24
    fig, ax = plt.subplots(figsize=(7.2, 2.65))
    for idx, alg in enumerate(algs):
        g = d[d.algorithm == alg].groupby("ood_case").objective
        mean = g.mean().reindex(cases)
        ci = 1.96 * g.std().reindex(cases) / np.sqrt(g.count().reindex(cases))
        ax.bar(x + (idx - 1) * width, mean, width=width, yerr=ci, color=COLORS[alg], edgecolor="#374151", linewidth=0.5, capsize=2, label=alg)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Composite objective")
    clean_axis(ax)
    ax.legend(frameon=False, ncol=3)
    save_figure(fig, "Fig10_Scenario_Transfer")


if __name__ == "__main__":
    fig09_20()
    fig10_20()
    print("redraw done")
