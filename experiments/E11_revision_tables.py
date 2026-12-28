#!/usr/bin/env python3
"""Summarize revision campaigns into LaTeX table fragments (numbers only).
Each fragment targets a specific reviewer comment; values are emitted from
the CSVs on disk so every number has a file behind it."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "datas" / "raw_results"
OUT = ROOT / "process" / "revision_tables"
OUT.mkdir(parents=True, exist_ok=True)

import numpy as np
import pandas as pd


def fmt(x, nd=4):
    return f"{x:.{nd}f}"


def mean_pm_std(series, nd=4):
    return f"{series.mean():.{nd}f} $\\pm$ {series.std(ddof=1):.{nd}f}"


def table_ladder():
    d = pd.read_csv(RAW / "exp501_r1c1_component_ladder.csv")
    g = d.groupby("ladder_step").agg(
        obj_mean=("objective", "mean"), obj_std=("objective", lambda s: s.std(ddof=1)),
        feas=("feasible", "mean"),
        vio=("violation_rate", "mean"), off=("offload_rate", "mean"),
    )
    lines = []
    for step, row in g.iterrows():
        lines.append(
            f"{step} & {fmt(row.obj_mean)} $\\pm$ {fmt(row.obj_std)} & {100*row.feas:.1f} & {100*row.vio:.1f} & {100*row.off:.1f} \\\\"
        )
    (OUT / "tab_r1c1_ladder.tex").write_text("\n".join(lines), encoding="utf-8")
    print("tab_r1c1_ladder.tex"); print("\n".join(lines))


def table_matched():
    d = pd.read_csv(RAW / "exp502_r1c1_budget_matched.csv")
    order = d.groupby("algorithm")["objective"].mean().sort_values().index.tolist()
    lines = []
    for alg in order:
        sub = d[d.algorithm == alg]
        lines.append(f"{alg} & {mean_pm_std(sub['objective'])} & {100*sub['violation_rate'].mean():.1f} & {100*sub['feasible'].mean():.1f} \\\\")
    (OUT / "tab_r1c1_matched.tex").write_text("\n".join(lines), encoding="utf-8")
    print("tab_r1c1_matched.tex"); print("\n".join(lines))


def table_theta():
    d = pd.read_csv(RAW / "exp504_r3c4_temperature_ext.csv")
    rf = d[d.variant == "RFOTO-ABC"]
    lines = []
    for theta, sub in rf.groupby("theta"):
        lines.append(f"{theta:g} & {mean_pm_std(sub['objective'])} & {100*sub['violation_rate'].mean():.1f} & {100*sub['offload_rate'].mean():.1f} \\\\")
    (OUT / "tab_r3c4_theta.tex").write_text("\n".join(lines), encoding="utf-8")
    print("tab_r3c4_theta.tex"); print("\n".join(lines))
    sd = d[d.variant.str.startswith("shared-decoder")]
    if len(sd):
        lines = []
        for alg, sub in sd.groupby(sd.variant.str.replace("shared-decoder-", "")):
            lines.append(f"{alg} & {mean_pm_std(sub['objective'])} \\\\")
        (OUT / "tab_r3c4_shared_decoder.tex").write_text("\n".join(lines), encoding="utf-8")
        print("tab_r3c4_shared_decoder.tex"); print("\n".join(lines))


def table_weights():
    d = pd.read_csv(RAW / "exp503_r1c3_weight_sensitivity.csv")
    # rank stability: mean rank of each algorithm within each (scenario, run, weight_setting)
    d["rank"] = d.groupby(["scenario", "run", "weight_setting"])["objective"].rank()
    ranks = d.groupby(["weight_setting", "algorithm"])["rank"].mean().unstack()
    lines = []
    for wsetting, row in ranks.iterrows():
        vals = " & ".join(fmt(v, 2) for v in row.values)
        lines.append(f"{wsetting} & {vals} \\\\")
    header = " & ".join(ranks.columns)
    (OUT / "tab_r1c3_ranks.tex").write_text("\n".join(lines), encoding="utf-8")
    print("tab_r1c3_ranks.tex"); print(" & ".join(["setting", header])); print("\n".join(lines))


def table_hetero():
    d = pd.read_csv(RAW / "exp505_r2c5_heterogeneity.csv")
    piv = d.pivot_table(index="cpu_heterogeneity", columns="algorithm", values="objective", aggfunc="mean")
    lines = []
    for level, row in piv.iterrows():
        vals = " & ".join(fmt(v) for v in row.values)
        lines.append(f"{level:g} & {vals} \\\\")
    (OUT / "tab_r2c5_hetero.tex").write_text("\n".join(lines), encoding="utf-8")
    print("tab_r2c5_hetero.tex"); print(piv.round(4).to_string())


def table_rolling():
    d = pd.read_csv(RAW / "exp507_r2c4_rolling20.csv")
    ep = d.groupby(["episode", "algorithm"])["objective"].mean().unstack()
    lines = []
    for episode, row in ep.iterrows():
        vals = " & ".join(fmt(v) for v in row.values)
        lines.append(f"{episode+1} & {vals} \\\\")
    (OUT / "tab_r2c4_rolling.tex").write_text("\n".join(lines), encoding="utf-8")
    # warm-start migration stats
    warm = d[d.algorithm == "Warm-RFOTO"]
    cold = d[d.algorithm == "Cold-RFOTO"]
    stats = {
        "episodes": int(d.episode.nunique()),
        "warm_mean": float(warm.objective.mean()), "cold_mean": float(cold.objective.mean()),
        "warm_win_rate": float((warm.objective.values < cold.objective.values).mean()),
        "mean_assignment_changes_per_slot": float(warm.assignment_changes.mean()),
        "episodes_where_warm_better": int((warm.groupby('episode').objective.mean() < cold.groupby('episode').objective.mean()).sum()),
    }
    import json
    (OUT / "tab_r2c4_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print("tab_r2c4_rolling.tex + stats"); print(json.dumps(stats, indent=2))


def table_boundary():
    d = pd.read_csv(RAW / "exp506_r1c2_boundary_scan.csv")
    for scan, sub in d.groupby("scan"):
        piv = sub.pivot_table(index=[c for c in ["deadline_mult", "budget", "n_users"] if c in sub.columns and sub[c].nunique() > 1], columns="algorithm", values="objective", aggfunc="mean")
        name = f"tab_r1c2_{scan}.tex"
        lines = []
        for idx, row in piv.iterrows():
            key = idx if not isinstance(idx, tuple) else " & ".join(str(x) for x in idx)
            vals = " & ".join(fmt(v) for v in row.values)
            lines.append(f"{key} & {vals} \\\\")
        (OUT / name).write_text("\n".join(lines), encoding="utf-8")
        print(name); print(piv.round(4).to_string())


def main():
    jobs = {
        "ladder": table_ladder, "matched": table_matched, "theta": table_theta,
        "weights": table_weights, "hetero": table_hetero, "rolling": table_rolling,
        "boundary": table_boundary,
    }
    which = sys.argv[1:] if len(sys.argv) > 1 else list(jobs)
    for name in which:
        try:
            jobs[name]()
        except FileNotFoundError as e:
            print(f"SKIP {name}: {e}")
        print()


if __name__ == "__main__":
    main()
