"""Fix Fig13(c): plot assignment changes split by the per-slot load state
(load state is episode-dependent, so the old cross-episode slot mean mixed
high and low states). Shows the 36.7/8.4 group means the text reports."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "datas" / "raw_results" / "RAW_DATA34.csv")
w = d[d.algorithm == "Warm-RFOTO"].copy()

hi = w[w.load_state == "high"]
lo = w[w.load_state == "low"]
print("high mean %.2f (n=%d)  low mean %.2f (n=%d)  overall %.2f" % (
    hi.assignment_changes.mean(), len(hi),
    lo.assignment_changes.mean(), len(lo),
    w.assignment_changes.mean()))

GREEN = "#238B45"
fig, ax = plt.subplots(figsize=(3.2, 2.6))
ax.plot(hi.slot, hi.assignment_changes, color="#B2182B", lw=0.6, marker="o",
        ms=1.8, alpha=0.55, label="High-load state")
ax.plot(lo.slot, lo.assignment_changes, color=GREEN, lw=0.6, marker="o",
        ms=1.8, alpha=0.55, label="Low-load state")
ax.axhline(hi.assignment_changes.mean(), color="#B2182B", lw=0.8, ls="--", alpha=0.75)
ax.axhline(lo.assignment_changes.mean(), color=GREEN, lw=0.8, ls="--", alpha=0.75)
ax.set_xlabel("Time slot")
ax.set_ylabel("Assignment changes per slot")
ax.legend(frameon=False, fontsize=6.8)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", alpha=0.25, lw=0.4)
fig.tight_layout()
out = ROOT / "images" / "revision_pdf" / "Fig13c_load_split.pdf"
fig.savefig(out, bbox_inches="tight")
print("saved", out)
