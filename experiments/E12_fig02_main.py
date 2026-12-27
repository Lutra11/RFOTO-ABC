"""Redraw the main-comparison figure with the Max-gain label (the rule selects
by maximum channel gain; the old artifact label was Max-SINR)."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from E4_tables_figures import COLORS, MARKERS, clean_axis

d = pd.read_csv(ROOT / "datas" / "raw_results" / "exp48_main_comparison.csv")
d["algorithm"] = d["algorithm"].replace({"Max-SINR": "Max-gain"})
COLORS = dict(COLORS)
COLORS["Max-gain"] = COLORS.pop("Max-SINR")


def line_summary(ax, data, algorithms, ylabel):
    scenarios = ["S1", "S2", "S3", "S4", "S5", "S6"]
    x = np.arange(len(scenarios))
    for idx, alg in enumerate(algorithms):
        g = data[data.algorithm == alg].groupby("scenario").objective
        med = g.median().reindex(scenarios)
        q25 = g.quantile(0.25).reindex(scenarios)
        q75 = g.quantile(0.75).reindex(scenarios)
        color = COLORS.get(alg, plt.cm.tab10(idx))
        ax.plot(x, med, marker=MARKERS[idx % len(MARKERS)], label=alg, color=color)
        ax.fill_between(x, q25.to_numpy(), q75.to_numpy(), color=color, alpha=0.10, linewidth=0)
    ax.set_xticks(x, scenarios)
    ax.set_ylabel(ylabel)
    clean_axis(ax)
    ax.legend(frameon=False, ncol=2, handlelength=2.0)


fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.75), sharey=True, gridspec_kw={"wspace": 0.12})
line_summary(axes[0], d, ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE-RK"], "Composite objective (median)")
line_summary(axes[1], d, ["RFOTO-ABC", "Delay-Greedy", "Load-Aware", "Max-gain", "Offload-then-Allocate"], "")
axes[0].text(-0.15, 1.04, "(a) Metaheuristics", transform=axes[0].transAxes, fontweight="bold")
axes[1].text(-0.08, 1.04, "(b) Rule-based baselines", transform=axes[1].transAxes, fontweight="bold")
out = ROOT / "images" / "revision_pdf" / "Fig02_Main_Comparison.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, facecolor="white")
plt.close(fig)
print("saved", out)
