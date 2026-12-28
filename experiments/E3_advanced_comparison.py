#!/usr/bin/env python3
"""Run advanced metaheuristic comparisons under RFOTO-ABC scenarios.

Outputs:

* datas/raw_results/exp423_advanced_algorithm_comparison.csv
* datas/raw_results/exp423_advanced_algorithm_summary.csv
* datas/raw_results/exp423_advanced_algorithm_ranks.csv
* datas/raw_results/exp423_advanced_algorithm_pairwise.csv
* datas/raw_results/exp423_advanced_algorithm_trace.csv
* datas/raw_tables/Table4-18_advanced_comparison.csv
* images/png/Fig3.png (advanced comparison, redrawn by E13)
* images/pdf/Fig3.pdf
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Local fallback for the current Codex workspace. A clean Git checkout should
# instead install dependencies from requirements.txt.
for local_deps in (ROOT.parent / "pydeps_clean", ROOT.parent / "pydeps", ROOT.parent / ".python_deps"):
    if local_deps.exists() and str(local_deps) not in sys.path:
        sys.path.append(str(local_deps))

mpl_config = ROOT / "datas" / ".mplconfig"
mpl_config.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(mpl_config))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithm.registry import run_algorithm
from algorithm.rfoto_core import build_scenario, metrics_record


DATAS = ROOT / "datas"
RAW_RESULTS = DATAS / "raw_results"
RAW_TABLES = DATAS / "raw_tables"
WORKBOOKS = ROOT / "process" / "result_workbooks"
FIG_PNG = ROOT / "process" / "figures" / "png"
FIG_PDF = ROOT / "process" / "figures" / "pdf"
for directory in (RAW_RESULTS, RAW_TABLES, WORKBOOKS, FIG_PNG, FIG_PDF):
    directory.mkdir(parents=True, exist_ok=True)


SEED_BASE = 951_000
SCENARIOS = ["S1", "S2", "S3", "S4", "S5", "S6"]
ALGORITHMS = [
    "RFOTO-ABC",
    "Standard-ABC",
    "GA",
    "PSO",
    "DE",
    "Gbest-ABC",
    "MeABC",
    "JADE",
    "LSHADE-lite",
    "CMAES-lite",
    "GWO",
]


PALETTE = {
    "RFOTO-ABC": "#0F4D92",
    "Standard-ABC": "#B64342",
    "GA": "#8BCF8B",
    "PSO": "#42949E",
    "DE": "#9A4D8E",
    "Gbest-ABC": "#3775BA",
    "MeABC": "#238B45",
    "JADE": "#E69F00",
    "LSHADE-lite": "#7B3294",
    "CMAES-lite": "#5E6472",
    "GWO": "#A6A6A6",
}


def apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "axes.unicode_minus": False,
            "axes.labelsize": 8.5,
            "axes.titlesize": 9.0,
            "xtick.labelsize": 7.2,
            "ytick.labelsize": 7.2,
            "legend.fontsize": 7.2,
            "figure.dpi": 120,
            "savefig.dpi": 300,
        }
    )


def clean_axis(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color="#D8DEE9", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)


def save_csv(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"saved {path} ({len(df)} rows)", flush=True)
    return df


def save_xlsx(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Sheet1", index=False)
    print(f"saved {path}", flush=True)


def save_figure(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG_PNG / f"{name}.png", bbox_inches="tight")
    fig.savefig(FIG_PDF / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"saved {name}.png/pdf", flush=True)


def run_experiment(runs: int, budget: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    trace_rows = []
    started = time.perf_counter()
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"scenario {scene}", flush=True)
        for run in range(runs):
            scenario = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run)
            for alg_idx, algorithm in enumerate(ALGORITHMS):
                seed = SEED_BASE + 100_000 + scene_idx * 10_000 + run * 100 + alg_idx
                result = run_algorithm(algorithm, scenario, budget, seed)
                rows.append(metrics_record(result, scene, run, {"budget": budget, "comparison_suite": "advanced"}))
                if scene in {"S2", "S4", "S6"} and run < min(3, runs):
                    for fe, obj in zip(result.trace_fe, result.trace_objective):
                        trace_rows.append(
                            {
                                "scenario": scene,
                                "run": run,
                                "algorithm": algorithm,
                                "fe": int(fe),
                                "objective": float(obj),
                            }
                        )
        print(f"done {scene}", flush=True)
    df = save_csv(pd.DataFrame(rows), RAW_RESULTS / "exp423_advanced_algorithm_comparison.csv")
    trace = save_csv(pd.DataFrame(trace_rows), RAW_RESULTS / "exp423_advanced_algorithm_trace.csv")
    meta = {
        "script": Path(__file__).name,
        "runs": runs,
        "budget": budget,
        "scenarios": SCENARIOS,
        "algorithms": ALGORITHMS,
        "elapsed_s": time.perf_counter() - started,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "All algorithms use the RFOTO random-key representation and the same decoder/objective evaluator.",
    }
    (RAW_RESULTS / "exp423_advanced_algorithm_metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return df, trace


def vargha_delaney_smaller(x: np.ndarray, y: np.ndarray) -> float:
    u = stats.mannwhitneyu(x, y, alternative="two-sided").statistic
    return float(1.0 - u / (len(x) * len(y)))


def analyze(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    summary = (
        df.groupby("algorithm", as_index=False)
        .agg(
            objective_mean=("objective", "mean"),
            objective_std=("objective", "std"),
            delay_mean_s=("delay_mean_s", "mean"),
            violation_rate=("violation_rate", "mean"),
            reliability_mean=("reliability_mean", "mean"),
            jain=("jain", "mean"),
            runtime_s=("runtime_s", "mean"),
            offload_rate=("offload_rate", "mean"),
        )
        .sort_values("objective_mean")
    )

    pivot = df.pivot_table(index=["scenario", "run"], columns="algorithm", values="objective", aggfunc="mean").dropna()
    ranks = pivot.rank(axis=1, method="average").mean().sort_values().reset_index()
    ranks.columns = ["algorithm", "mean_rank"]

    win_counts = (
        df.groupby(["scenario", "run", "algorithm"], as_index=False)["objective"]
        .mean()
        .sort_values("objective")
        .groupby(["scenario", "run"])
        .head(1)["algorithm"]
        .value_counts()
    )
    summary["mean_rank"] = summary["algorithm"].map(dict(zip(ranks["algorithm"], ranks["mean_rank"])))
    summary["win_count"] = summary["algorithm"].map(win_counts).fillna(0).astype(int)
    best_obj = float(summary["objective_mean"].min())
    summary["gap_to_best_pct"] = 100.0 * (summary["objective_mean"] - best_obj) / max(best_obj, 1e-12)
    save_csv(summary, RAW_RESULTS / "exp423_advanced_algorithm_summary.csv")
    save_csv(ranks, RAW_RESULTS / "exp423_advanced_algorithm_ranks.csv")

    pairwise_rows = []
    baseline = pivot["RFOTO-ABC"].to_numpy()
    for algorithm in ALGORITHMS:
        if algorithm == "RFOTO-ABC":
            continue
        other = pivot[algorithm].to_numpy()
        try:
            wilcoxon = stats.wilcoxon(baseline, other, alternative="two-sided", zero_method="pratt")
            p_value = float(wilcoxon.pvalue)
        except ValueError:
            p_value = 1.0
        pairwise_rows.append(
            {
                "comparison": f"RFOTO-ABC vs {algorithm}",
                "p_raw": p_value,
                "a12_rfoto_smaller": vargha_delaney_smaller(baseline, other),
                "rfoto_mean": float(np.mean(baseline)),
                "other_mean": float(np.mean(other)),
                "relative_gap_pct_positive_other_worse": float(100.0 * (np.mean(other) - np.mean(baseline)) / np.mean(baseline)),
            }
        )
    pairwise = pd.DataFrame(pairwise_rows).sort_values("p_raw").reset_index(drop=True)
    m = len(pairwise)
    running = 0.0
    p_holm = []
    rejects = []
    for idx, p in enumerate(pairwise["p_raw"]):
        adjusted = min(1.0, (m - idx) * p)
        running = max(running, adjusted)
        p_holm.append(running)
        rejects.append(int(running < 0.05))
    pairwise["p_holm"] = p_holm
    pairwise["reject_0_05"] = rejects
    save_csv(pairwise, RAW_RESULTS / "exp423_advanced_algorithm_pairwise.csv")

    scenario_table = (
        df.groupby(["scenario", "algorithm"], as_index=False)
        .agg(objective_mean=("objective", "mean"), objective_std=("objective", "std"))
    )
    scenario_table["objective"] = scenario_table.apply(
        lambda r: f"{r['objective_mean']:.4f}±{r['objective_std']:.4f}", axis=1
    )
    scenario_wide = scenario_table.pivot(index="scenario", columns="algorithm", values="objective").reset_index()
    scenario_wide = scenario_wide[["scenario"] + ALGORITHMS]
    save_csv(scenario_wide, RAW_RESULTS / "exp423_advanced_algorithm_scenario_objectives.csv")

    paper_table = summary.copy()
    paper_table = paper_table.sort_values(["mean_rank", "objective_mean"])
    paper_table = paper_table[
        [
            "algorithm",
            "objective_mean",
            "objective_std",
            "mean_rank",
            "win_count",
            "delay_mean_s",
            "violation_rate",
            "reliability_mean",
            "jain",
            "runtime_s",
            "gap_to_best_pct",
        ]
    ]
    paper_table.columns = [
        "算法",
        "目标均值",
        "目标标准差",
        "平均秩",
        "胜出次数",
        "平均时延(s)",
        "SLA违约率",
        "平均可靠性",
        "Jain公平性",
        "平均运行时间(s)",
        "相对最优差距(%)",
    ]
    for col in ["目标均值", "目标标准差", "平均秩", "平均时延(s)", "SLA违约率", "平均可靠性", "Jain公平性", "平均运行时间(s)", "相对最优差距(%)"]:
        paper_table[col] = paper_table[col].map(lambda x: f"{float(x):.4f}")
    save_csv(paper_table, RAW_TABLES / "Table4-18_advanced_comparison.csv")
    save_xlsx(paper_table, WORKBOOKS / "exp423_advanced_algorithm_paper_table.xlsx")
    save_xlsx(summary, WORKBOOKS / "exp423_advanced_algorithm_summary.xlsx")
    save_xlsx(scenario_wide, WORKBOOKS / "exp423_advanced_algorithm_scenario_objectives.xlsx")
    return summary, ranks, pairwise


def plot_figure(df: pd.DataFrame, summary: pd.DataFrame, ranks: pd.DataFrame) -> None:
    apply_style()
    fig = plt.figure(figsize=(7.2, 5.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], width_ratios=[1.15, 0.85], hspace=0.55, wspace=0.45)
    ax0 = fig.add_subplot(gs[0, :])
    ax1 = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[1, 1])

    scen_alg = df.groupby(["scenario", "algorithm"], as_index=False)["objective"].mean()
    best_by_scene = scen_alg.groupby("scenario")["objective"].transform("min")
    scen_alg["normalized"] = scen_alg["objective"] / best_by_scene
    plot_algs = ["RFOTO-ABC", "Gbest-ABC", "MeABC", "JADE", "LSHADE-lite", "CMAES-lite", "GWO"]
    x = np.arange(len(SCENARIOS))
    width = 0.11
    for idx, alg in enumerate(plot_algs):
        vals = (
            scen_alg[scen_alg["algorithm"] == alg]
            .set_index("scenario")["normalized"]
            .reindex(SCENARIOS)
            .to_numpy()
        )
        ax0.plot(x, vals, marker="o", markersize=3.2, linewidth=1.05, color=PALETTE[alg], label=alg)
    ax0.axhline(1.0, color="#202020", linewidth=0.65, linestyle="--")
    ax0.set_xticks(x, SCENARIOS)
    ax0.set_ylabel("Normalized objective")
    ax0.set_title("(a) Scenario-wise advanced metaheuristic comparison")
    ax0.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.02))
    clean_axis(ax0)

    ranks_plot = ranks.sort_values("mean_rank", ascending=False)
    y = np.arange(len(ranks_plot))
    colors = [PALETTE.get(a, "#CFCECE") for a in ranks_plot["algorithm"]]
    ax1.barh(y, ranks_plot["mean_rank"], color=colors, edgecolor="black", linewidth=0.35)
    ax1.set_yticks(y, ranks_plot["algorithm"])
    ax1.set_xlabel("Mean rank (lower is better)")
    ax1.set_title("(b) Friedman-style average ranks")
    clean_axis(ax1, grid_axis="x")

    top = summary[summary["algorithm"].isin(plot_algs)].copy()
    top = top.sort_values("gap_to_best_pct")
    x2 = np.arange(len(top))
    ax2.bar(
        x2,
        top["gap_to_best_pct"],
        color=[PALETTE.get(a, "#CFCECE") for a in top["algorithm"]],
        edgecolor="black",
        linewidth=0.35,
    )
    ax2.axhline(0, color="#202020", linewidth=0.65)
    ax2.set_xticks(x2, [a.replace("-lite", "") for a in top["algorithm"]], rotation=40, ha="right")
    ax2.set_ylabel("Gap to best (%)")
    ax2.set_title("(c) Gap among RFOTO-aware/search baselines")
    clean_axis(ax2)
    save_figure(fig, "Fig3_Advanced_Comparison")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=8)
    parser.add_argument("--budget", type=int, default=320)
    args = parser.parse_args()
    df, _trace = run_experiment(runs=args.runs, budget=args.budget)
    summary, ranks, pairwise = analyze(df)
    plot_figure(df, summary, ranks)
    print("advanced algorithm comparison completed", flush=True)


if __name__ == "__main__":
    main()
