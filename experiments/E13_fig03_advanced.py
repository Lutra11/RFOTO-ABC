"""Redraw Fig03 (advanced comparison) from the frozen exp423 CSVs.

No experiment is re-run; the input is the on-disk raw results. The only
change versus the previous revision figure is the legend/axis label
DE -> DE-RK, matching the unified naming in the tables.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for local_deps in (ROOT.parent / "pydeps_clean", ROOT.parent / "pydeps", ROOT.parent / ".python_deps"):
    if local_deps.exists() and str(local_deps) not in sys.path:
        sys.path.append(str(local_deps))

mpl_config = ROOT / "datas" / ".mplconfig"
mpl_config.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(mpl_config))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, str(ROOT / "experiments"))

import E3_advanced_comparison as base

RAW_RESULTS = ROOT / "datas" / "raw_results"
FIG_PDF = ROOT / "images" / "revision_pdf"
FIG_PDF.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_RESULTS / "exp423_advanced_algorithm_comparison.csv")
summary = pd.read_csv(RAW_RESULTS / "exp423_advanced_algorithm_summary.csv")
ranks = pd.read_csv(RAW_RESULTS / "exp423_advanced_algorithm_ranks.csv")

# unified naming: DE -> DE-RK everywhere in the plot inputs
for frame in (df, summary, ranks):
    frame["algorithm"] = frame["algorithm"].replace({"DE": "DE-RK"})

base.PALETTE["DE-RK"] = base.PALETTE.pop("DE")

base.apply_style()
fig = plt.figure(figsize=(7.2, 5.2))
gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], width_ratios=[1.15, 0.85], hspace=0.55, wspace=0.45)
ax0 = fig.add_subplot(gs[0, :])
ax1 = fig.add_subplot(gs[1, 0])
ax2 = fig.add_subplot(gs[1, 1])

scen_alg = df.groupby(["scenario", "algorithm"], as_index=False)["objective"].mean()
best_by_scene = scen_alg.groupby("scenario")["objective"].transform("min")
scen_alg["normalized"] = scen_alg["objective"] / best_by_scene
plot_algs = ["RFOTO-ABC", "Gbest-ABC", "MeABC", "JADE", "LSHADE-lite", "CMAES-lite", "GWO"]
x = np.arange(len(base.SCENARIOS))
for idx, alg in enumerate(plot_algs):
    vals = (
        scen_alg[scen_alg["algorithm"] == alg]
        .set_index("scenario")["normalized"]
        .reindex(base.SCENARIOS)
        .to_numpy()
    )
    ax0.plot(x, vals, marker="o", markersize=3.2, linewidth=1.05, color=base.PALETTE[alg], label=alg)
ax0.axhline(1.0, color="#202020", linewidth=0.65, linestyle="--")
ax0.set_xticks(x, base.SCENARIOS)
ax0.set_ylabel("Normalized objective")
ax0.set_title("(a) Scenario-wise advanced metaheuristic comparison")
ax0.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.02))
base.clean_axis(ax0)

ranks_plot = ranks.sort_values("mean_rank", ascending=False)
y = np.arange(len(ranks_plot))
colors = [base.PALETTE.get(a, "#CFCECE") for a in ranks_plot["algorithm"]]
ax1.barh(y, ranks_plot["mean_rank"], color=colors, edgecolor="black", linewidth=0.35)
ax1.set_yticks(y, ranks_plot["algorithm"])
ax1.set_xlabel("Mean rank (lower is better)")
ax1.set_title("(b) Friedman-style average ranks")
base.clean_axis(ax1, grid_axis="x")

top = summary[summary["algorithm"].isin(plot_algs)].copy()
top = top.sort_values("gap_to_best_pct")
x2 = np.arange(len(top))
ax2.bar(
    x2,
    top["gap_to_best_pct"],
    color=[base.PALETTE.get(a, "#CFCECE") for a in top["algorithm"]],
    edgecolor="black",
    linewidth=0.35,
)
ax2.axhline(0, color="#202020", linewidth=0.65)
ax2.set_xticks(x2, [a.replace("-lite", "") for a in top["algorithm"]], rotation=40, ha="right")
ax2.set_ylabel("Gap to best (%)")
ax2.set_title("(c) Gap among RFOTO-aware/search baselines")
base.clean_axis(ax2)

out = FIG_PDF / "Fig03_Advanced_Comparison_a_Replaced.pdf"
fig.savefig(out, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("saved", out)
