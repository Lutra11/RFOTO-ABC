#!/usr/bin/env python3
"""Extract Fig 12 (Fig11_Prespecified_Configurations.pdf) panel data from vector geometry.

Panel (a): mean/best-method-mean ratios for 4 configurations (no error bars).
  Verified: values reproduce Table 13 (tab:newinstances) ratios exactly (<=0.0005).
Panel (b): paired relative gain vs RFOTO(theta=0.8) for LSHADE-lite and Two-stage
  rule: point estimates (marker centers) + error-bar (whisker) endpoints.
  Verified: Two-stage S3/S5/S6 point estimates reproduce the manuscript-text
  values 4.59 / 5.85 / 5.62 exactly.

Extraction is fully geometry-driven (colors for series identity, axis ticks for
calibration, whisker strokes for intervals); nothing is hard-coded from tables.
"""
from pathlib import Path

import pandas as pd
import numpy as np
import pymupdf

ROOT = Path("C:/Project/RFOTO-ABC/RFOTO-ABC")
FIG = ROOT / "latex/TS_第一次返修/revised_latex/figures/Fig11_Prespecified_Configurations.pdf"
OUT = ROOT / "latex/TS_第一次返修/绘图数据"

SCN = ["S1", "S2", "S3", "S4", "S5", "S6"]
# legend swatch fills (verified against legend text positions):
SERIES_FILL = {
    "RFOTO (0.8)": (0.545, 0.102, 0.102),      # dark red
    "RFOTO (1.6)": (0.714, 0.263, 0.259),      # light red
    "LSHADE-lite": (0.059, 0.302, 0.573),      # blue
    "Two-stage rule": (0.259, 0.580, 0.620),   # teal
}


def fill_id(c):
    return tuple(round(v, 3) for v in c)


doc = pymupdf.open(FIG)
pg = doc[0]

# ---- calibrations (tick-label bbox CENTERS) ----
# panel (a): 1.00@230.4, 1.16@70.2 (centers); panel (b): gridlines -10@210.2, 0@136.3, 5@99.3
YA = np.polyfit([230.4, 70.2], [1.00, 1.16], 1)
VA = lambda y: YA[0] * y + YA[1]
VB = lambda y: (136.3 - y) * 5.0 / 37.0

# ---- markers ----
a_markers, b_markers = [], []
for d in pg.get_drawings():
    if d["type"] in ("f", "fs"):
        r = d["rect"]
        if 1 < r.width < 8 and 1 < r.height < 8 and d.get("fill"):
            m = (round(r.x0, 1), r.y0 + r.height / 2, fill_id(d["fill"]))
            if r.x0 < 270 and 55 < r.y0 < 245:
                a_markers.append(m)
            elif 308 < r.x0 < 520 and 55 < r.y0 < 210:
                b_markers.append(m)

# ---- whiskers (vertical strokes, panel b only) ----
whisk = []
for d in pg.get_drawings():
    if d["type"] == "s":
        for it in d["items"]:
            if it[0] == "l":
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) < 0.6 and abs(p1.y - p2.y) > 1:
                    x = round(p1.x, 1)
                    if 308 < x < 520 and 60 < min(p1.y, p2.y) < 200:
                        whisk.append((x, min(p1.y, p2.y), max(p1.y, p2.y)))

ax_groups = {"S1": (40, 65), "S2": (82, 107), "S3": (124, 149),
             "S4": (166, 191), "S5": (208, 233), "S6": (250, 270)}
bx_groups = {"S1": (312, 337), "S2": (347, 372), "S3": (381, 406),
             "S4": (416, 441), "S5": (450, 475), "S6": (485, 510)}

rows = []
# ---------- panel (a) ----------
for s, (lo, hi) in ax_groups.items():
    grp = [m for m in a_markers if lo <= m[0] <= hi]
    for name, color in SERIES_FILL.items():
        cand = [m for m in grp if m[2] == color]
        if cand:
            rows.append({"panel": "a_mean_over_best_method", "series": name,
                         "scenario": s, "value": round(VA(cand[0][1]), 4),
                         "ci_low": "", "ci_high": "", "unit": "ratio"})

# ---------- panel (b) ----------
for s, (lo, hi) in bx_groups.items():
    grp = [m for m in b_markers if lo <= m[0] <= hi]
    for name, color in SERIES_FILL.items():
        cand = [m for m in grp if m[2] == color]
        if not cand:
            continue
        m = cand[0]
        ws = [w for w in whisk if 0 < w[0] - m[0] < 6]
        if ws:
            ws.sort(key=lambda w: abs(w[0] - m[0] - 2.9))
            _, lo_y, hi_y = ws[0]
            rows.append({"panel": "b_paired_relative_gain_vs_RFOTO08",
                         "series": name, "scenario": s,
                         "value": round(VB(m[1]), 2),
                         "ci_low": round(VB(hi_y), 2), "ci_high": round(VB(lo_y), 2),
                         "unit": "percent"})
        else:
            rows.append({"panel": "b_paired_relative_gain_vs_RFOTO08",
                         "series": name, "scenario": s, "value": round(VB(m[1]), 2),
                         "ci_low": "", "ci_high": "", "unit": "percent"})

df = pd.DataFrame(rows)
df.to_csv(OUT / "Fig12-data.csv", index=False)
print(df.to_string(index=False))
print("wrote", OUT / "Fig12-data.csv", len(df), "rows")
