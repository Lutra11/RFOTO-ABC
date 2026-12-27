#!/usr/bin/env python3
"""Audit RFOTO-ABC experiment outputs and create publication-ready tables/figures."""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "process" / "results"
TABLES = ROOT / "process" / "tables"
FIG_PNG = ROOT / "process" / "figures" / "png"
FIG_PDF = ROOT / "process" / "figures" / "pdf"
for directory in (TABLES, FIG_PNG, FIG_PDF):
    directory.mkdir(parents=True, exist_ok=True)

BLUE = "#0F4D92"
BLUE2 = "#4C78A8"
GREEN = "#238B45"
RED = "#C44E52"
ORANGE = "#E18727"
PURPLE = "#7A5195"
GRAY = "#6B7280"
LIGHT = "#D9E6F2"

COLORS = {
    "RFOTO-ABC": BLUE,
    "Cold-RFOTO": BLUE,
    "Warm-RFOTO": GREEN,
    "Standard-ABC": RED,
    "Rolling-ABC": RED,
    "GA": ORANGE,
    "PSO": PURPLE,
    "DE": GRAY,
    "Delay-Greedy": "#D95F02",
    "Load-Aware": "#1B9E77",
    "Max-SINR": "#7570B3",
    "Offload-then-Allocate": "#A6761D",
    "RFOTO-ABC-R": "#E66101",
}
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "<", ">"]

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "font.size": 8.5,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 7.5,
        "axes.linewidth": 0.8,
        "lines.linewidth": 1.6,
        "lines.markersize": 4.5,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)


def clean_axis(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color="#D6DCE5", linewidth=0.55, alpha=0.7)
    ax.set_axisbelow(True)


def save_figure(fig, stem):
    fig.savefig(FIG_PNG / f"{stem}.png", dpi=300, facecolor="white")
    fig.savefig(FIG_PDF / f"{stem}.pdf", facecolor="white")
    plt.close(fig)


def read(name):
    return pd.read_csv(RESULTS / name)


def flatten_columns(df):
    df = df.copy()
    df.columns = ["_".join(str(v) for v in c if v).strip("_") if isinstance(c, tuple) else c for c in df.columns]
    return df


def save_table(df, name):
    path = TABLES / name
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def audit_results():
    expected = {
        "exp47_small_reference.csv": 60,
        "exp48_main_comparison.csv": 1980,
        "exp49_convergence.csv": 12200,
        "exp410_reliability_stress.csv": 300,
        "exp411_fairness_tradeoff.csv": 90,
        "exp412_resource_scarcity.csv": 200,
        "exp413_scalability.csv": 150,
        "exp414_ablation.csv": 160,
        "exp415_sensitivity.csv": 174,
        "exp416_dynamic.csv": 750,
        "exp417_ood.csv": 180,
        "exp418_pairwise.csv": 5,
        "exp418_ranks.csv": 6,
    }
    report = {"files": {}, "checks": {}, "warnings": []}
    for name, rows in expected.items():
        df = read(name)
        numeric = df.select_dtypes(include=[np.number])
        finite = bool(np.isfinite(numeric.to_numpy()).all())
        report["files"][name] = {
            "rows": int(len(df)),
            "expected_rows": rows,
            "row_count_ok": bool(len(df) == rows),
            "finite_numeric": finite,
        }
        if len(df) != rows or not finite:
            raise RuntimeError(f"Audit failed for {name}: rows={len(df)}, finite={finite}")

    main = read("exp48_main_comparison.csv")
    report["checks"]["main_scenarios"] = sorted(main["scenario"].unique().tolist())
    report["checks"]["main_algorithms"] = sorted(main["algorithm"].unique().tolist())
    report["checks"]["main_all_resource_feasible"] = bool(main["feasible"].eq(1).all())
    report["checks"]["main_objective_range"] = [float(main.objective.min()), float(main.objective.max())]
    report["checks"]["small_reference_negative_gaps"] = int(
        (read("exp47_small_reference.csv")["reference_gap_percent"] < -1e-9).sum()
    )
    if not report["checks"]["main_all_resource_feasible"]:
        report["warnings"].append("Some decoded solutions violate hard resource constraints.")
    if report["checks"]["small_reference_negative_gaps"]:
        raise RuntimeError("Small-reference table contains negative gaps.")
    report["warnings"].extend(
        [
            "Section 4.7 uses the best observed value, not a certified global optimum or lower bound.",
            "The SLA violation_rate is a performance metric and is distinct from hard resource feasibility.",
            "RFOTO-ABC-D replaces the constraint-aware allocation with equal allocation; it is not a direct-variable penalty implementation.",
            "Dynamic warm start did not outperform cold start under the tested budget and must be reported as a negative result.",
        ]
    )
    (RESULTS / "result_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def create_tables():
    d47 = read("exp47_small_reference.csv")
    t47 = flatten_columns(
        d47.groupby("algorithm")[["objective", "reference_gap_percent", "runtime_s"]]
        .agg(["mean", "std", "median", "max"])
        .reset_index()
    )
    save_table(t47, "Table4-1_small_reference.csv")

    main = read("exp48_main_comparison.csv")
    metrics = [
        "objective",
        "delay_mean_s",
        "energy_mean_j",
        "success_rate",
        "violation_rate",
        "reliability_mean",
        "jain",
        "runtime_s",
    ]
    t48 = flatten_columns(main.groupby(["scenario", "algorithm"])[metrics].agg(["mean", "std"]).reset_index())
    save_table(t48, "Table4-2_unified_budget_main.csv")

    conv = read("exp49_convergence.csv")
    checkpoint_rows = []
    for (scenario, algorithm, run), group in conv.groupby(["scenario", "algorithm", "run"]):
        group = group.sort_values("fe")
        max_fe = float(group.fe.max())
        for frac in (0.2, 0.5, 1.0):
            target = frac * max_fe
            available = group[group.fe <= target]
            row = available.iloc[-1] if len(available) else group.iloc[0]
            checkpoint_rows.append(
                {
                    "scenario": scenario,
                    "algorithm": algorithm,
                    "run": run,
                    "budget_fraction": frac,
                    "objective": row.objective,
                }
            )
    checkpoints = pd.DataFrame(checkpoint_rows)
    t49 = flatten_columns(
        checkpoints.groupby(["scenario", "algorithm", "budget_fraction"])["objective"]
        .agg(["median", lambda x: x.quantile(0.25), lambda x: x.quantile(0.75)])
        .reset_index()
    )
    t49 = t49.rename(columns={"objective_<lambda_0>": "objective_q25", "objective_<lambda_1>": "objective_q75"})
    save_table(t49, "Table4-3_convergence_checkpoints.csv")

    specs = [
        (
            "exp410_reliability_stress.csv",
            ["additional_blockage_probability", "algorithm"],
            ["objective", "violation_rate", "reliability_mean", "attempts_mean", "link_failure_rate"],
            "Table4-4_reliability_stress.csv",
        ),
        (
            "exp411_fairness_tradeoff.csv",
            ["w_fairness"],
            ["objective", "delay_mean_s", "energy_mean_j", "jain", "utility_p05", "utility_min"],
            "Table4-5_fairness_efficiency.csv",
        ),
        (
            "exp412_resource_scarcity.csv",
            ["bandwidth_scale", "cpu_scale"],
            ["objective", "delay_mean_s", "violation_rate", "offload_rate"],
            "Table4-6_resource_scarcity.csv",
        ),
        (
            "exp413_scalability.csv",
            ["n_users", "n_servers", "algorithm"],
            ["objective", "runtime_s", "delay_mean_s", "violation_rate"],
            "Table4-7_scalability.csv",
        ),
        (
            "exp414_ablation.csv",
            ["algorithm"],
            ["objective", "violation_rate", "link_failure_rate", "jain", "runtime_s"],
            "Table4-8_ablation.csv",
        ),
        (
            "exp415_sensitivity.csv",
            ["parameter", "value"],
            ["objective", "violation_rate", "jain", "runtime_s"],
            "Table4-9_parameter_sensitivity.csv",
        ),
        (
            "exp416_dynamic.csv",
            ["algorithm"],
            ["objective", "delay_mean_s", "violation_rate", "runtime_s", "assignment_changes"],
            "Table4-10_dynamic_scenario.csv",
        ),
        (
            "exp417_ood.csv",
            ["ood_case", "algorithm"],
            ["objective", "delay_mean_s", "violation_rate", "jain"],
            "Table4-11_ood_robustness.csv",
        ),
    ]
    for source, groups, metrics_, target in specs:
        table = flatten_columns(read(source).groupby(groups)[metrics_].agg(["mean", "std", "median"]).reset_index())
        save_table(table, target)

    save_table(read("exp418_ranks.csv"), "Table4-12_friedman_ranks.csv")
    save_table(read("exp418_pairwise.csv"), "Table4-13_wilcoxon_holm_a12.csv")


def fig_method_framework():
    fig, ax = plt.subplots(figsize=(7.2, 2.35))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    boxes = [
        (0.02, "Input", "Workload / channel\nServer states"),
        (0.265, "Initialization", "Reliable candidates\nMixed seeds"),
        (0.51, "Guided search", "Reliability guidance\nFairness guidance"),
        (0.755, "Decode & output", "Constraint repair\nAssignment / allocation"),
    ]
    for i, (x, title, subtitle) in enumerate(boxes):
        box = patches.FancyBboxPatch(
            (x, 0.32),
            0.205,
            0.42,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor="#EEF4FA" if i != 2 else "#E6F3EA",
            edgecolor=BLUE if i != 2 else GREEN,
            linewidth=1.25,
        )
        ax.add_patch(box)
        ax.text(x + 0.1025, 0.61, title, ha="center", va="center", fontsize=9, fontweight="bold", color="#1F2937")
        ax.text(x + 0.1025, 0.44, subtitle, ha="center", va="center", fontsize=7.8, color="#4B5563", linespacing=1.35)
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + 0.245, 0.53), xytext=(x + 0.208, 0.53), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.annotate(
        "Elite retention and slot warm start",
        xy=(0.59, 0.28),
        xytext=(0.84, 0.13),
        ha="center",
        fontsize=7.6,
        color=GREEN,
        arrowprops=dict(arrowstyle="-|>", connectionstyle="arc3,rad=-0.25", color=GREEN, lw=1.1),
    )
    save_figure(fig, "Fig3-1_RFOTO-ABC_Framework")


def fig47():
    d = read("exp47_small_reference.csv")
    order = ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE", "Delay-Greedy"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.65), gridspec_kw={"wspace": 0.32})
    data = [d.loc[d.algorithm == alg, "reference_gap_percent"] for alg in order]
    bp = axes[0].boxplot(data, tick_labels=order, patch_artist=True, showfliers=False, widths=0.65)
    for i, box in enumerate(bp["boxes"]):
        box.set_facecolor(BLUE if i == 0 else "#D7DCE3")
        box.set_edgecolor(BLUE if i == 0 else GRAY)
    axes[0].axhline(0, color="#111827", lw=0.8)
    axes[0].set_ylabel("Gap to best observed value (%)")
    axes[0].tick_params(axis="x", rotation=30)
    clean_axis(axes[0])

    means = d.groupby("algorithm").runtime_s.mean().reindex(order)
    axes[1].bar(np.arange(len(order)), means, color=[BLUE] + ["#B8C0CC"] * (len(order) - 1), edgecolor="#374151", linewidth=0.6)
    axes[1].set_xticks(np.arange(len(order)), order, rotation=30, ha="right")
    axes[1].set_ylabel("Mean runtime (s)")
    clean_axis(axes[1])
    axes[0].text(-0.15, 1.04, "(a)", transform=axes[0].transAxes, fontweight="bold")
    axes[1].text(-0.15, 1.04, "(b)", transform=axes[1].transAxes, fontweight="bold")
    save_figure(fig, "Fig4-1_Small_Scale_Reference")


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


def fig48():
    d = read("exp48_main_comparison.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.75), sharey=True, gridspec_kw={"wspace": 0.12})
    line_summary(axes[0], d, ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE"], "Composite objective (median)")
    line_summary(axes[1], d, ["RFOTO-ABC", "Delay-Greedy", "Load-Aware", "Max-SINR", "Offload-then-Allocate"], "")
    axes[0].text(-0.15, 1.04, "(a) Metaheuristics", transform=axes[0].transAxes, fontweight="bold")
    axes[1].text(-0.08, 1.04, "(b) Rule-based baselines", transform=axes[1].transAxes, fontweight="bold")
    save_figure(fig, "Fig4-2_Main_Comparison")


def fig49():
    d = read("exp49_convergence.csv")
    scenarios = ["S2", "S4", "S6"]
    algorithms = ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.35), gridspec_kw={"wspace": 0.28})
    for ax, scenario in zip(axes, scenarios):
        sd = d[d.scenario == scenario]
        max_fe = int(sd.fe.max())
        grid = np.linspace(max(1, int(sd.fe.min())), max_fe, 80)
        for idx, alg in enumerate(algorithms):
            curves = []
            for _, group in sd[sd.algorithm == alg].groupby("run"):
                group = group.sort_values("fe")
                curves.append(np.interp(grid, group.fe, group.objective))
            arr = np.asarray(curves)
            if arr.size == 0:
                continue
            color = COLORS[alg]
            med = np.median(arr, axis=0)
            ax.plot(grid, med, color=color, marker=None, label=alg)
            ax.fill_between(grid, np.quantile(arr, 0.25, axis=0), np.quantile(arr, 0.75, axis=0), color=color, alpha=0.10, linewidth=0)
        ax.set_xlabel("Function evaluations")
        ax.set_title(scenario, fontsize=9, pad=4)
        clean_axis(ax)
    axes[0].set_ylabel("Best-so-far objective")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.04))
    fig.subplots_adjust(top=0.80)
    save_figure(fig, "Fig4-3_Convergence")


def fig410():
    d = read("exp410_reliability_stress.csv")
    algorithms = ["RFOTO-ABC", "RFOTO-ABC-R", "Standard-ABC", "Max-SINR"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.45), gridspec_kw={"wspace": 0.30})
    metrics = [("objective", "Composite objective"), ("violation_rate", "Deadline violation rate"), ("attempts_mean", "Mean transmission attempts")]
    for ax, (metric, ylabel) in zip(axes, metrics):
        for idx, alg in enumerate(algorithms):
            g = d[d.algorithm == alg].groupby("additional_blockage_probability")[metric]
            x = g.mean().index.to_numpy()
            mean = g.mean().to_numpy()
            ci = 1.96 * g.std().to_numpy() / np.sqrt(g.count().to_numpy())
            ax.errorbar(x, mean, yerr=ci, color=COLORS.get(alg, GRAY), marker=MARKERS[idx], capsize=2, label=alg)
        ax.set_xlabel("")
        ax.set_ylabel(ylabel)
        clean_axis(ax)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.04))
    fig.supxlabel("Additional blockage probability", y=0.005, fontsize=9)
    fig.subplots_adjust(top=0.80, bottom=0.19)
    save_figure(fig, "Fig4-4_Reliability_Stress")


def fig411():
    d = read("exp411_fairness_tradeoff.csv")
    g = d.groupby("w_fairness").mean(numeric_only=True).reset_index()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.45), gridspec_kw={"wspace": 0.34})
    pairs = [("delay_mean_s", "Mean delay (s)"), ("energy_mean_j", "Mean energy (J)"), ("utility_p05", "5th-percentile utility")]
    for ax, (metric, ylabel) in zip(axes, pairs):
        ax.plot(g.jain, g[metric], color=BLUE, marker="o")
        for _, row in g.iterrows():
            ax.annotate(f"{row.w_fairness:.2f}", (row.jain, row[metric]), xytext=(2, 2), textcoords="offset points", fontsize=6.5, color=GRAY)
        ax.set_xlabel("Jain's fairness index")
        ax.set_ylabel(ylabel)
        clean_axis(ax)
    save_figure(fig, "Fig4-5_Fairness_Efficiency")


def fig412():
    d = read("exp412_resource_scarcity.csv")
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
    save_figure(fig, "Fig4-6_Resource_Scarcity")


def fig413():
    d = read("exp413_scalability.csv")
    algorithms = ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.55), gridspec_kw={"wspace": 0.30})
    for idx, alg in enumerate(algorithms):
        g = d[d.algorithm == alg].groupby("n_users")
        x = g.objective.mean().index.to_numpy()
        axes[0].errorbar(x, g.objective.mean(), yerr=1.96 * g.objective.std() / np.sqrt(g.objective.count()), marker=MARKERS[idx], color=COLORS[alg], capsize=2, label=alg)
        axes[1].errorbar(x, g.runtime_s.mean(), yerr=1.96 * g.runtime_s.std() / np.sqrt(g.runtime_s.count()), marker=MARKERS[idx], color=COLORS[alg], capsize=2, label=alg)
    axes[0].set_ylabel("Composite objective")
    axes[1].set_ylabel("Mean runtime (s)")
    for ax in axes:
        ax.set_xlabel("Number of users, N")
        ax.set_xticks([20, 50, 100, 150, 200])
        clean_axis(ax)
    axes[0].legend(frameon=False)
    axes[1].set_yscale("log")
    save_figure(fig, "Fig4-7_Scalability")


def fig414():
    d = read("exp414_ablation.csv")
    g = d.groupby("algorithm").mean(numeric_only=True)
    order = g.objective.sort_values().index.tolist()
    base = g.loc["RFOTO-ABC", "objective"]
    delta = 100 * (g.loc[order, "objective"] - base) / base
    y = np.arange(len(order))
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.05), gridspec_kw={"wspace": 0.38})
    colors = [BLUE if a == "RFOTO-ABC" else GREEN if v < 0 else RED for a, v in zip(order, delta)]
    axes[0].barh(y, delta, color=colors, edgecolor="#374151", linewidth=0.5)
    axes[0].set_yticks(y, order)
    axes[0].axvline(0, color="#111827", lw=0.8)
    axes[0].set_xlabel("Objective change vs. full model (%)")
    clean_axis(axes[0], grid_axis="x")
    width = 0.36
    axes[1].barh(y - width / 2, g.loc[order, "violation_rate"], height=width, color=RED, alpha=0.78, label="Violation rate")
    axes[1].barh(y + width / 2, 1 - g.loc[order, "jain"], height=width, color=BLUE, alpha=0.78, label="1−Jain")
    axes[1].set_yticks(y, [])
    axes[1].set_xlabel("Performance loss")
    axes[1].legend(frameon=False)
    clean_axis(axes[1], grid_axis="x")
    save_figure(fig, "Fig4-8_Ablation")


def fig415():
    d = read("exp415_sensitivity.csv")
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
        clean_axis(ax)
    save_figure(fig, "Fig4-9_Sensitivity")


def fig416():
    d = read("exp416_dynamic.csv")
    algs = ["Cold-RFOTO", "Warm-RFOTO", "Standard-ABC", "Delay-Greedy", "Max-SINR"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.55), gridspec_kw={"wspace": 0.36})
    for idx, alg in enumerate(algs):
        sd = d[d.algorithm == alg]
        g = sd.groupby("slot")
        axes[0].plot(g.objective.mean().index, g.objective.mean(), color=COLORS.get(alg, GRAY), label=alg, alpha=0.95)
    axes[0].set_xlabel("Time slot")
    axes[0].set_ylabel("Mean objective")
    axes[0].legend(frameon=False, ncol=1, fontsize=6.8)
    clean_axis(axes[0])
    means = d.groupby("algorithm").runtime_s.mean().reindex(algs)
    axes[1].bar(range(len(algs)), means, color=[COLORS.get(a, GRAY) for a in algs], edgecolor="#374151", linewidth=0.5)
    axes[1].set_xticks(range(len(algs)), ["Cold", "Warm", "ABC", "Greedy", "SINR"], rotation=25)
    axes[1].set_ylabel("Decision time per slot (s)")
    clean_axis(axes[1])
    warm = d[d.algorithm == "Warm-RFOTO"].groupby("slot").assignment_changes.mean()
    axes[2].plot(warm.index, warm, color=GREEN, marker="o", markevery=5)
    axes[2].set_xlabel("Time slot")
    axes[2].set_ylabel("Assignment changes")
    clean_axis(axes[2])
    save_figure(fig, "Fig4-10_Dynamic_Warm_Start")


def fig417():
    d = read("exp417_ood.csv")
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
    save_figure(fig, "Fig4-11_OOD_Robustness")


def fig418():
    ranks = read("exp418_ranks.csv").sort_values("mean_rank", ascending=False)
    pairs = read("exp418_pairwise.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.75), gridspec_kw={"wspace": 0.42})
    y = np.arange(len(ranks))
    axes[0].barh(y, ranks.mean_rank, color=[BLUE if a == "RFOTO-ABC" else "#B8C0CC" for a in ranks.algorithm], edgecolor="#374151", linewidth=0.5)
    axes[0].set_yticks(y, ranks.algorithm)
    axes[0].set_xlabel("Friedman mean rank (lower is better)")
    clean_axis(axes[0], grid_axis="x")
    labels = pairs.comparison.str.replace("RFOTO-ABC vs ", "", regex=False)
    y2 = np.arange(len(pairs))
    center = pairs.a12_rfoto_smaller.to_numpy()
    low = center - pairs.a12_ci_low.to_numpy()
    high = pairs.a12_ci_high.to_numpy() - center
    axes[1].errorbar(center, y2, xerr=np.vstack([low, high]), fmt="o", color=BLUE, ecolor=BLUE2, capsize=3)
    axes[1].axvline(0.5, color=RED, linestyle="--", linewidth=1.0)
    axes[1].set_yticks(y2, labels)
    axes[1].set_xlim(0.45, 1.02)
    axes[1].set_xlabel(r"$A_{12}$ (>0.5 favors RFOTO-ABC)")
    clean_axis(axes[1], grid_axis="x")
    save_figure(fig, "Fig4-12_Statistical_Ranks_Effect_Sizes")


def main():
    audit_results()
    create_tables()
    fig_method_framework()
    fig47()
    fig48()
    fig49()
    fig410()
    fig411()
    fig412()
    fig413()
    fig414()
    fig415()
    fig416()
    fig417()
    fig418()
    print(f"created {len(list(FIG_PNG.glob('*.png')))} PNG figures and {len(list(TABLES.glob('*.csv')))} tables")


if __name__ == "__main__":
    main()
