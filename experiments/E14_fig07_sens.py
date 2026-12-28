#!/usr/bin/env python3
"""H4/H5: redraw Fig07 (parameter sensitivity) from the 20-run exp415b CSV.

Design copied verbatim from analyze_and_plot.py::fig415() (median line +
IQR band, same colors/axes/order); only the data source changes from the
6-run exp415 to the 20-run exp415b so the figure matches Table 14.
No new experiment is run.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BLUE = "#0F4D92"
FIG_PDF = ROOT / "images" / "revision_pdf"
FIG_PDF.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(ROOT / "datas" / "raw_results" / "RAW_DATA11.csv")
params = [
    ("population", "Population"),
    ("abandonment_limit", "Abandonment limit"),
    ("greedy_ratio", "Greedy ratio"),
    ("candidate_limit", "Candidate count"),
    ("resource_temperature", "Resource temp."),
    ("reliability_risk_weight", "Reliability risk"),
    ("fairness_strength", "Fairness strength"),
    ("objective_reliability_weight", "Objective rel. weight"),
]
fig, axes = plt.subplots(2, 4, figsize=(7.2, 4.8), layout="constrained")
for panel_idx, (ax, (param, label)) in enumerate(zip(axes.flat, params)):
    sd = d[d.parameter == param]
    g = sd.groupby("value").objective
    x = g.median().index.to_numpy()
    med = g.median().to_numpy()
    ax.plot(x, med, color=BLUE, marker="o")
    ax.fill_between(x, g.quantile(0.25).to_numpy(), g.quantile(0.75).to_numpy(), color=BLUE, alpha=0.14, linewidth=0)
    ax.set_xlabel(label)
    ax.set_ylabel("Objective" if panel_idx % 4 == 0 else "")
    ax.xaxis.label.set_size(7.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#D6DCE5", linewidth=0.55, alpha=0.7)
    ax.set_axisbelow(True)
out = FIG_PDF / "Fig07_Parameter_Sensitivity.pdf"
fig.savefig(out, dpi=300, facecolor="white")
plt.close(fig)
print("saved", out)

# verify the figure's medians against the CSV (spot check temperature panel)
g = d[d.parameter == "resource_temperature"].groupby("value").objective.median()
print("temperature medians:", {k: round(v, 4) for k, v in g.items()})
