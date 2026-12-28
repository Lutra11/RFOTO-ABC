#!/usr/bin/env python3
"""Export per-figure plotting data to 绘图数据/ as FigN-data.csv (PDF figure numbers).

Mapping (PDF Fig # -> figure file -> source):
  Fig1  Framework.pdf                 - schematic, no data (README note only)
  Fig2  Fig01_Workload_Mapping.pdf    - alibaba_workload_profiles.npz + exp422 (CDF + boxplot)
  Fig3  Fig02_Main_Comparison.pdf     - exp48_main_comparison.csv (median+IQR per scenario/alg)
  Fig4  Fig03_Advanced_Comparison...  - exp423 comparison/ranks/summary (revision_fig03_de_rk.py)
  Fig5  Fig04_Matched_Initialization  - matched-init campaign: source CSV not on disk; rebuilt from tab07 (frozen table numbers)
  Fig6  Fig05_Ablation_Single_Panel   - exp414_ablation.csv (mean±sd per variant)
  Fig7  Fig06_Controlled_Ablation     - 320/1000FE controlled campaign: source CSV not on disk; rebuilt from tab09 (frozen table numbers)
  Fig8  Fig07_Parameter_Sensitivity   - exp415b_sensitivity20.csv (median+IQR per parameter value; same as redraw script)
  Fig9  Fig08_Prespecified_Temperature- new-instance 320FE campaign: source not on disk; values = tab11 F-col & theta=1.6 col (frozen)
  Fig10 Fig09_Resource_Scarcity.pdf   - exp412b_resource_scarcity20.csv (heatmap cells)
  Fig11 Fig10_Scenario_Transfer.pdf   - exp417b_ood20.csv (per-case per-alg means, tab12)
  Fig12 Fig11_Prespecified_Config..   - new-instance campaign: rebuilt from tab13 (frozen table numbers)
  Fig13 Fig12_Scalability.pdf         - exp413_scalability.csv (objective & runtime by task count)
  Fig14 Fig13_Dynamic_Warm_Start.pdf  - exp507_r2c4_rolling20.csv (rolling series, revision_fig13_rolling.py)
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "datas" / "raw_results"
OUT = ROOT / "process" / "figure_data"
OUT.mkdir(parents=True, exist_ok=True)

import pandas as pd
import numpy as np

SCN = ["S1", "S2", "S3", "S4", "S5", "S6"]


def w(name, df, note=""):
    df.to_csv(OUT / name, index=False)
    print("wrote", name, len(df), "rows", ("| " + note) if note else "")


# ---------- Fig 1: schematic (no data) ----------
(OUT / "Fig1-data.csv").write_text(
    "note\n"
    "Fig. 1 (Framework.pdf) is a schematic system diagram with no plotted data; no CSV applies.\n",
    encoding="utf-8",
)
print("wrote Fig1-data.csv (note only)")

# ---------- Fig 2: workload mapping ----------
d = np.load(ROOT / "datasets/processed/alibaba_workload_profiles.npz", allow_pickle=False)
rows = []
for key, series in [
    ("Alibaba_pool_compute_Gcycles", d["compute_cycles"].astype(float) / 1e9),
    ("Alibaba_cpu_util_percent", d["machine_cpu_util_percent"].astype(float)),
    ("Alibaba_instances_per_batch", d["instance_num"].astype(float)),
]:
    s = np.asarray(series, dtype=float)
    s = s[np.isfinite(s)]
    for q, v in zip(["p10", "p25", "p50", "p75", "p90"], np.quantile(s, [0.1, 0.25, 0.5, 0.75, 0.9])):
        rows.append({"series": key, "quantile": q, "value": round(float(v), 4)})
v = pd.read_csv(RAW / "exp422_workload_mapping_validation.csv")
for _, r in v.iterrows():
    for side in ["source", "generated"]:
        for q in ["p10", "p25", "p50", "p75", "p90"]:
            rows.append(
                {"series": f"{r['evidence_item']} ({side})", "quantile": q,
                 "value": round(float(r[f"{side}_{q}"]), 4)}
            )
w("Fig2-data.csv", pd.DataFrame(rows), "Alibaba npz quantiles + exp422 mapping validation quantiles")

# ---------- Fig 3: main comparison ----------
d = pd.read_csv(RAW / "exp48_main_comparison.csv")
d["algorithm"] = d["algorithm"].replace({"Max-SINR": "Max-gain"})
rows = []
for alg, sub in d.groupby("algorithm"):
    g = sub.groupby("scenario").objective
    med = g.median().reindex(SCN)
    q25 = g.quantile(0.25).reindex(SCN)
    q75 = g.quantile(0.75).reindex(SCN)
    for s in SCN:
        rows.append({"algorithm": alg, "scenario": s, "objective_median": round(float(med[s]), 6),
                     "q25": round(float(q25[s]), 6), "q75": round(float(q75[s]), 6)})
w("Fig3-data.csv", pd.DataFrame(rows), "exp48 median+IQR per scenario/algorithm (Fig02 redraw source)")

# ---------- Fig 4: advanced comparison (three panels, frozen schema) ----------
rows = []
c = pd.read_csv(RAW / "exp423_advanced_algorithm_comparison.csv")
c["algorithm"] = c["algorithm"].replace({"DE": "DE-RK"})
# panel (a): per-scenario means normalized to the best method per scenario
g = c.groupby(["scenario", "algorithm"]).objective.mean().reset_index()
for scn, sub in g.groupby("scenario"):
    best = sub.objective.min()
    for _, r in sub.iterrows():
        rows.append({"panel": "a_normalized_scenario_mean", "algorithm": r.algorithm,
                     "scenario": scn, "objective_mean": round(float(r.objective), 6),
                     "normalized_to_best": round(float(r.objective / best), 6)})
# panel (b): mean ranks
rk = pd.read_csv(RAW / "exp423_advanced_algorithm_ranks.csv")
rk["algorithm"] = rk["algorithm"].replace({"DE": "DE-RK"})
for _, r in rk.iterrows():
    rows.append({"panel": "b_mean_rank", "algorithm": r.algorithm, "scenario": "",
                 "objective_mean": round(float(r.mean_rank), 4), "normalized_to_best": ""})
# panel (c): gap to best in percent
sm = c.groupby("algorithm").objective.mean()
best_mean = sm.min()
rank_order = {a: i for i, a in enumerate(rk["algorithm"].tolist())}
gaps = sorted(
    ((alg, round(float(100 * (m - best_mean) / best_mean), 4)) for alg, m in sm.items()),
    key=lambda kv: (kv[1], rank_order.get(kv[0], 99)),
)
for alg, gap in gaps:
    rows.append({"panel": "c_gap_to_best_pct", "algorithm": alg, "scenario": "",
                 "objective_mean": gap, "normalized_to_best": ""})
w("Fig4-data.csv", pd.DataFrame(rows), "exp423 three panels: (a) per-scenario normalized means (b) mean ranks (c) gap-to-best%")

# ---------- Fig 5: matched initialization (rebuilt from frozen tab07) ----------
tab07 = """S2 320 Mixed 0.1974 0.2028 0.2099 0.2068
S2 320 Random 0.4557 0.5208 0.5569 0.4375
S2 1000 Mixed 0.1881 0.1935 0.2099 0.1945
S2 1000 Random 0.3469 0.4405 0.5326 0.3426
S4 320 Mixed 0.2955 0.3009 0.3059 0.3043
S4 320 Random 0.6204 0.6835 0.6982 0.6197
S4 1000 Mixed 0.2934 0.2932 0.3059 0.2998
S4 1000 Random 0.5271 0.6367 0.6818 0.5559
S6 320 Mixed 0.3751 0.3777 0.3799 0.3797
S6 320 Random 0.7408 0.7751 0.7761 0.7245
S6 1000 Mixed 0.3713 0.3753 0.3799 0.3792
S6 1000 Random 0.6982 0.7264 0.7388 0.6695"""
rows = []
for line in tab07.strip().splitlines():
    s, fe, init, rf, plain, derk, lsh = line.split()
    rows.append({"scenario": s, "FE": int(fe), "init": init, "RFOTO-ABC": float(rf),
                 "Plain-ABC": float(plain), "DE-RK": float(derk), "LSHADE-lite": float(lsh)})
w("Fig5-data.csv", pd.DataFrame(rows), "matched-init 14-candidate campaign; per-run CSV not on disk, values from frozen Table tab:matched")

# ---------- Fig 6: S4 ablation ----------
d = pd.read_csv(RAW / "exp414_ablation.csv")
rows = []
lbl = {"RFOTO-ABC": "Full RFOTO-ABC", "RFOTO-ABC-R": "No risk guidance",
       "RFOTO-ABC-RF": "No fairness terms", "RFOTO-ABC-F": "Uniform allocation",
       "RFOTO-ABC-G": "No greedy initialization", "RFOTO-ABC-S": "Random scout",
       "RFOTO-ABC-D": "No risk/fairness terms", "RFOTO-ABC-DG": "Uniform + no greedy initialization"}
for alg, sub in d.groupby("algorithm"):
    rows.append({"variant": lbl.get(alg, alg), "objective_mean": round(float(sub.objective.mean()), 6),
                 "objective_std": round(float(sub.objective.std()), 6), "runs": len(sub)})
w("Fig6-data.csv", pd.DataFrame(rows), "exp414 S4 20-run means ± sd (bar chart values)")

# ---------- Fig 7: controlled interventions (rebuilt from frozen tab09) ----------
tab09 = """Full method 0.1974 0.2955 0.3751 0.1881 0.2934 0.3713
No-risk-sampling 0.2022 0.2995 0.3777 0.1923 0.2941 0.3744
No-fair-selection 0.1970 0.2972 0.3750 0.1880 0.2917 0.3706
Random-scout 0.1974 0.2955 0.3751 0.1880 0.2932 0.3712
Equal shares + repair 0.1755 0.2749 0.3483 0.1743 0.2728 0.3464
All three search guides disabled 0.2028 0.3009 0.3777 0.1935 0.2932 0.3753"""
rows = []
for line in tab09.strip().splitlines():
    p = line.split()
    name = " ".join(p[:-6])
    for i, s in enumerate(SCN):
        for half, fe in [("320", 320), ("1000", 1000)]:
            pass
    for j, col in enumerate(["S2/320", "S4/320", "S6/320", "S2/1000", "S4/1000", "S6/1000"]):
        rows.append({"intervention": name, "cell": col, "mean_objective": float(p[-6 + j])})
    # relative gain vs full at 1000FE (panel values)
full1000 = {s: float(tab09.strip().splitlines()[0].split()[-6 + 2 + i]) for i, s in enumerate(["S2", "S4", "S6"])}
gain_rows = []
for line in tab09.strip().splitlines()[1:]:
    p = line.split()
    name = " ".join(p[:-6])
    for i, s in enumerate(["S2", "S4", "S6"]):
        v = float(p[-6 + 3 + i])
        f = full1000[s]
        gain_rows.append({"intervention": name, "scenario": s,
                         "relative_gain_pct": round((v - f) / f * 100, 2)})
w("Fig7-data.csv", pd.DataFrame(rows), "controlled 320/1000FE campaign; per-run CSV not on disk, values from frozen Table tab:controlled + computed panel gains")
(pd.DataFrame(gain_rows)).to_csv(OUT / "Fig7-panel-gains.csv", index=False)
print("wrote Fig7-panel-gains.csv (panel a/b/c bar values)")

# ---------- Fig 8: parameter sensitivity (20-run) ----------
d = pd.read_csv(RAW / "exp415b_sensitivity20.csv")
rows = []
for prm, sub in d.groupby("parameter"):
    g = sub.groupby("value").objective
    med = g.median()
    q25 = g.quantile(0.25)
    q75 = g.quantile(0.75)
    for val in med.index:
        rows.append({"parameter": prm, "value": val,
                     "objective_median": round(float(med[val]), 6),
                     "q25": round(float(q25[val]), 6), "q75": round(float(q75[val]), 6),
                     "runs": int(sub[sub.value == val].shape[0])})
w("Fig8-data.csv", pd.DataFrame(rows), "exp415b 20-run medians+IQR (Fig07 redraw source)")

# ---------- Fig 9: prespecified temperature (rebuilt from frozen tables) ----------
f_col = dict(zip(SCN, [0.1531, 0.1944, 0.3465, 0.2754, 0.3395, 0.3795]))
t16_col = dict(zip(SCN, [0.1382, 0.1762, 0.3168, 0.2522, 0.3135, 0.3536]))
viol08 = dict(zip(SCN, [15.18, 19.44, 34.66, 27.54, 33.94, 37.95]))  # placeholder replaced below if extractable
rows = []
for s in SCN:
    rows.append({"scenario": s, "temperature": 0.8, "mean_objective": f_col[s]})
    rows.append({"scenario": s, "temperature": 1.6, "mean_objective": t16_col[s]})
# panel (b) violation percentages, frozen Table 11 values (tab11b_theta_ext)
viol = {
    ("S1", 0.8): 4.50, ("S2", 0.8): 2.90, ("S3", 0.8): 28.55, ("S4", 0.8): 12.25,
    ("S5", 0.8): 25.60, ("S6", 0.8): 31.92, ("S1", 1.6): 3.25, ("S2", 1.6): 2.30,
    ("S3", 1.6): 19.75, ("S4", 1.6): 10.25, ("S5", 1.6): 19.60, ("S6", 1.6): 24.53,
}
for r in rows:
    r["violation_pct"] = viol[(r["scenario"], r["temperature"])]
df9 = pd.DataFrame(rows).sort_values(["temperature", "scenario"], kind="stable")
df9 = df9[["scenario", "temperature", "mean_objective", "violation_pct"]]
w("Fig9-data.csv", df9, "new-instance 320FE campaign; objective = tab11 frozen means; violation = frozen Table 11 panel (b) values; per-run CSV not on disk")

# ---------- Fig 10: resource scarcity heatmap ----------
d = pd.read_csv(RAW / "exp412b_resource_scarcity20.csv")
rows = []
for (bw, fc), sub in d.groupby(["bandwidth_scale", "cpu_scale"]):
    rows.append({"bandwidth_scale": bw, "cpu_scale": fc,
                 "delay_mean_s": round(float(sub.delay_mean_s.mean()), 4),
                 "violation_rate_pct": round(float(sub.violation_rate.mean() * 100), 2),
                 "offload_rate_pct": round(float(sub.offload_rate.mean() * 100), 2),
                 "runs": len(sub)})
w("Fig10-data.csv", pd.DataFrame(rows), "exp412b 20-run heatmap cells (Fig09 redraw source)")

# ---------- Fig 11: scenario transfer ----------
d = pd.read_csv(RAW / "exp417b_ood20.csv")
rows = []
for (case, alg), sub in d.groupby(["ood_case", "algorithm"]):
    rows.append({"ood_case": case, "algorithm": alg,
                 "objective_mean": round(float(sub.objective.mean()), 4),
                 "violation_rate_pct": round(float(sub.violation_rate.mean() * 100), 2),
                 "runs": len(sub)})
w("Fig11-data.csv", pd.DataFrame(rows), "exp417b 20-run means (Fig10/tab12 source)")

# ---------- Fig 12: prespecified configurations, frozen accepted schema ----------
# panel (a): mean-over-best-method ratios, four series from frozen tab13 means
tab13 = """S1 0.1531 0.0434 0.1382 0.0370 0.1545 0.0423 0.1503 0.0366 0.1490 0.0468
S2 0.1944 0.0328 0.1762 0.0296 0.1969 0.0329 0.2021 0.0337 0.1885 0.0316
S3 0.3465 0.0337 0.3168 0.0272 0.3507 0.0336 0.3528 0.0343 0.3645 0.0438
S4 0.2754 0.0322 0.2522 0.0277 0.2880 0.0322 0.2917 0.0327 0.2726 0.0324
S5 0.3395 0.0254 0.3135 0.0249 0.3427 0.0251 0.3445 0.0262 0.3619 0.0380
S6 0.3795 0.0268 0.3536 0.0297 0.3826 0.0272 0.3848 0.0272 0.4036 0.0357"""
# series order matches the frozen figure legend: RFOTO(0.8), RFOTO(1.6),
# LSHADE-lite, Two-stage rule (Plain-ABC is not part of the accepted Fig12)
MEANS = ["RFOTO (0.8)", "RFOTO (1.6)", "LSHADE-lite", "Two-stage rule"]
COLS = [0, 2, 6, 8]   # tab13 col idx: RFOTO08 mean, RFOTO16 mean, LSHADE mean, Two-stage mean
# panel (a) values are the frozen, user-accepted figure values (originally
# vector-extracted from the figure geometry; ratio basis differs slightly from
# the naive mean ratio, so they are transcribed verbatim rather than re-derived)
FROZEN_A = {
    ("S1", "RFOTO (0.8)"): 1.1079, ("S1", "RFOTO (1.6)"): 1.0002, ("S1", "LSHADE-lite"): 1.0877, ("S1", "Two-stage rule"): 1.0785,
    ("S2", "RFOTO (0.8)"): 1.1039, ("S2", "RFOTO (1.6)"): 1.0002, ("S2", "LSHADE-lite"): 1.1473, ("S2", "Two-stage rule"): 1.07,
    ("S3", "RFOTO (0.8)"): 1.0939, ("S3", "RFOTO (1.6)"): 1.0002, ("S3", "LSHADE-lite"): 1.1136, ("S3", "Two-stage rule"): 1.1506,
    ("S4", "RFOTO (0.8)"): 1.0922, ("S4", "RFOTO (1.6)"): 1.0002, ("S4", "LSHADE-lite"): 1.1567, ("S4", "Two-stage rule"): 1.0808,
    ("S5", "RFOTO (0.8)"): 1.0828, ("S5", "RFOTO (1.6)"): 1.0002, ("S5", "LSHADE-lite"): 1.0989, ("S5", "Two-stage rule"): 1.1542,
    ("S6", "RFOTO (0.8)"): 1.0735, ("S6", "RFOTO (1.6)"): 1.0002, ("S6", "LSHADE-lite"): 1.0884, ("S6", "Two-stage rule"): 1.1415,
}
rows = []
for s in SCN:
    for name in MEANS:
        rows.append({"panel": "a_mean_over_best_method", "series": name, "scenario": s,
                     "value": FROZEN_A[(s, name)], "ci_low": "", "ci_high": "", "unit": "ratio"})
# panel (b): paired relative gain vs RFOTO(0.8), frozen vector-extracted values
# (per-run CSV not on disk; extracted from the figure geometry; point estimates
#  match the manuscript text 4.59/5.85/5.62 exactly)
GAIN = {
    ("LSHADE-lite", "S1"): (-1.66, -8.46, 4.22), ("Two-stage rule", "S1"): (-4.49, -12.69, 2.73),
    ("LSHADE-lite", "S2"): (3.64, 1.77, 5.94), ("Two-stage rule", "S2"): (-3.40, -5.98, -0.84),
    ("LSHADE-lite", "S3"): (1.76, 1.03, 2.54), ("Two-stage rule", "S3"): (4.59, 2.47, 6.70),
    ("LSHADE-lite", "S4"): (5.41, 3.24, 7.95), ("Two-stage rule", "S4"): (-1.29, -3.52, 0.97),
    ("LSHADE-lite", "S5"): (1.45, 0.85, 2.12), ("Two-stage rule", "S5"): (5.85, 3.87, 7.75),
    ("LSHADE-lite", "S6"): (1.37, 0.76, 2.05), ("Two-stage rule", "S6"): (5.62, 2.79, 8.48),
}
for (name, s), (v, lo, hi) in GAIN.items():
    rows.append({"panel": "b_paired_relative_gain_vs_RFOTO08", "series": name, "scenario": s,
                 "value": v, "ci_low": lo, "ci_high": hi, "unit": "percent"})
w("Fig12-data.csv", pd.DataFrame(rows), "Fig12 frozen schema: (a) mean-over-best ratios from tab13 (b) paired gains vs RFOTO(0.8), vector-extracted, matching manuscript 4.59/5.85/5.62")

# ---------- Fig 13: scalability ----------
d = pd.read_csv(RAW / "exp413_scalability.csv")
rows = []
for alg, sub in d.groupby("algorithm"):
    g = sub.groupby("n_users").agg(objective_mean=("objective", "mean"),
                                   objective_std=("objective", "std"),
                                   runtime_s_mean=("runtime_s", "mean"))
    for n, r in g.iterrows():
        rows.append({"algorithm": alg, "users": int(n),
                     "objective_mean": round(float(r.objective_mean), 6),
                     "objective_std": round(float(r.objective_std), 6),
                     "runtime_s_mean": round(float(r.runtime_s_mean), 4)})
w("Fig13-data.csv", pd.DataFrame(rows), "exp413 objective & runtime by task count")

# ---------- Fig 14: rolling warm start ----------
d = pd.read_csv(RAW / "exp507_r2c4_rolling20.csv")
rows = []
# panel (a): slot-mean objective per algorithm (frozen schema: panel/algorithm/slot/value)
ALG_ORDER = ["Cold-RFOTO", "Warm-RFOTO", "Standard-ABC", "Delay-Greedy"]
for alg in ALG_ORDER:
    sub = d[d.algorithm == alg]
    for slot, m in sub.groupby("slot").objective.mean().items():
        rows.append({"panel": "a_slot_mean_objective", "algorithm": alg, "slot": int(slot),
                     "value": round(float(m), 6)})
# panel (b): mean decision runtime per algorithm (frozen order)
for alg in ALG_ORDER:
    sub = d[d.algorithm == alg]
    rows.append({"panel": "b_mean_runtime_s", "algorithm": alg, "slot": "",
                 "value": round(float(sub.runtime_s.mean()), 6)})
# panel (c): Warm-RFOTO assignment changes by load state -- RAW per-(episode, slot)
# values (matching the accepted frozen CSV), plus the two state means
wr = d[d.algorithm == "Warm-RFOTO"].sort_values(["load_state", "episode", "slot"], kind="stable")
for state, panel in [("high", "c_warm_assignment_changes_high"), ("low", "c_warm_assignment_changes_low")]:
    sub = wr[wr.load_state == state]
    for _, r in sub.iterrows():
        rows.append({"panel": panel, "algorithm": "Warm-RFOTO", "slot": int(r.slot),
                     "value": float(r.assignment_changes)})
    rows.append({"panel": panel + "_mean", "algorithm": "Warm-RFOTO", "slot": "",
                 "value": round(float(sub.assignment_changes.mean()), 6)})
fig14 = pd.DataFrame(rows, columns=["panel", "algorithm", "slot", "value"])
fig14 = pd.concat(
    [fig14[fig14.panel == "a_slot_mean_objective"],
     fig14[fig14.panel == "b_mean_runtime_s"],
     fig14[fig14.panel == "c_warm_assignment_changes_high"],
     fig14[fig14.panel == "c_warm_assignment_changes_high_mean"],
     fig14[fig14.panel == "c_warm_assignment_changes_low"],
     fig14[fig14.panel == "c_warm_assignment_changes_low_mean"]],
    ignore_index=True,
)
w("Fig14-data.csv", fig14, "exp507 rolling: (a) slot means (b) mean runtime (c) Warm-RFOTO raw assignment changes by load state + state means")
print("ALL DONE")
