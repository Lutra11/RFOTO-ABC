#!/usr/bin/env python3
"""Supplemental diagnostics for RFOTO-ABC paper revisions.

This script adds four evidence blocks requested after the main Section 4.7--4.18
suite:

1. S2/S4 boundary/failure-scenario diagnosis.
2. Ablation anomaly explanation for RFOTO-ABC-D.
3. Dynamic warm-start diagnosis under evaluation-budget and perturbation levels.
4. Alibaba workload-to-synthetic-task mapping validation.

The outputs are intentionally kept separate from the original experiment files.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
mpl_config_dir = ROOT / "process" / ".mplconfig"
mpl_config_dir.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(mpl_config_dir))
for local_deps in (ROOT / "pydeps_clean", ROOT / "pydeps", ROOT / ".python_deps"):
    if local_deps.exists() and str(local_deps) not in sys.path:
        sys.path.append(str(local_deps))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithm.rfoto_core_v1 import (  # noqa: E402
    AlgorithmConfig,
    Candidate,
    build_scenario,
    metrics_record,
    random_candidate,
    run_rfoto_abc,
)


RESULTS = ROOT / "process" / "results"
TABLES = ROOT / "process" / "tables"
FIG_PNG = ROOT / "process" / "figures" / "png"
FIG_PDF = ROOT / "process" / "figures" / "pdf"
for directory in (RESULTS, TABLES, FIG_PNG, FIG_PDF):
    directory.mkdir(parents=True, exist_ok=True)


SEED_BASE_ORIGINAL = 731_000
SEED_BASE_DIAG = 842_000
WEIGHTS = np.asarray([0.25, 0.15, 0.20, 0.25, 0.15], dtype=float)
COMPONENTS = ["t_hat", "e_hat", "r_hat", "v_hat", "fairness_loss"]
COMPONENT_LABELS = ["Latency", "Energy", "Link risk", "SLA violation", "Fairness loss"]


def setup_style() -> None:
    """Publication-oriented matplotlib style with English figure text."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "axes.unicode_minus": False,
            "axes.labelsize": 8.5,
            "axes.titlesize": 9.0,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.5,
            "figure.dpi": 120,
            "savefig.dpi": 300,
        }
    )


setup_style()

BLUE = "#0F4D92"
ORANGE = "#E69F00"
GREEN = "#238B45"
RED = "#C44E52"
PURPLE = "#7B3294"
GRAY = "#5E6472"
LIGHT = "#EEF2F7"


def clean_axis(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#D8DEE9", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)


def save_figure(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG_PNG / f"{name}.png", bbox_inches="tight")
    fig.savefig(FIG_PDF / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def save_csv(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"saved {path} ({len(df)} rows)", flush=True)
    return df


def mean_std(values: Iterable[float]) -> str:
    arr = np.asarray(list(values), dtype=float)
    return f"{arr.mean():.4f} ± {arr.std(ddof=1):.4f}" if len(arr) > 1 else f"{arr.mean():.4f}"


def pct(value: float) -> str:
    return f"{100.0 * value:.2f}%"


def pp(value: float) -> str:
    return f"{100.0 * value:.2f}"


def scenario_profile(scene: str, runs: int = 30) -> dict[str, float | str]:
    """Reconstruct scenario-level pressure indicators used by the main experiment."""
    scene_order = {"S1": 0, "S2": 1, "S3": 2, "S4": 3, "S5": 4, "S6": 5}
    idx = scene_order[scene]
    rows = []
    for run in range(runs):
        s = build_scenario(scene, run, SEED_BASE_ORIGINAL + idx * 1000 + run)
        q_max_per_user = s["q_grid"].max(axis=(1, 2, 3))
        rows.append(
            {
                "scenario": scene,
                "users": s["n"],
                "servers": s["m"],
                "blocked_link_fraction": float(np.mean(s["blocked"])),
                "los_link_fraction": float(np.mean(s["effective_los"])),
                "median_distance_m": float(np.median(s["distance_m"])),
                "best_link_success_q_mean": float(np.mean(q_max_per_user)),
                "strict_reliability_fraction": float(np.mean(s["rho_min"] >= 0.99)),
                "deadline_p50_s": float(np.median(s["tau"])),
                "compute_p50_gcycles": float(np.median(s["C"]) / 1e9),
                "server_bandwidth_sum_mhz": float(np.sum(s["B"]) / 1e6),
                "server_cpu_sum_ghz": float(np.sum(s["F"]) / 1e9),
                "queue_delay_p50_ms": float(np.median(s["queue_delay"]) * 1e3),
            }
        )
    df = pd.DataFrame(rows)
    out = {"scenario": scene}
    for col in df.columns:
        if col != "scenario":
            out[col] = float(df[col].mean())
    return out


def s2_s4_boundary_diagnosis() -> pd.DataFrame:
    main = pd.read_csv(RESULTS / "exp48_main_comparison.csv")
    focus = main[main["scenario"].isin(["S2", "S4"])].copy()
    rows = []
    for scene in ["S2", "S4"]:
        scene_df = focus[focus["scenario"] == scene]
        means = scene_df.groupby("algorithm", as_index=False).mean(numeric_only=True)
        comp = means[means["algorithm"] != "RFOTO-ABC"].sort_values("objective").iloc[0]
        rfoto = means[means["algorithm"] == "RFOTO-ABC"].iloc[0]
        profile = scenario_profile(scene)
        rec = {
            "scenario": scene,
            "best_competitor": comp["algorithm"],
            "rfoto_objective": float(rfoto["objective"]),
            "best_competitor_objective": float(comp["objective"]),
            "objective_gap_pct_positive_means_rfoto_worse": float(
                100.0 * (rfoto["objective"] - comp["objective"]) / comp["objective"]
            ),
            "rfoto_delay_mean_s": float(rfoto["delay_mean_s"]),
            "best_competitor_delay_mean_s": float(comp["delay_mean_s"]),
            "delay_gap_pct": float(100.0 * (rfoto["delay_mean_s"] - comp["delay_mean_s"]) / comp["delay_mean_s"]),
            "rfoto_violation_rate": float(rfoto["violation_rate"]),
            "best_competitor_violation_rate": float(comp["violation_rate"]),
            "violation_gap_percentage_points": float(100.0 * (rfoto["violation_rate"] - comp["violation_rate"])),
            "rfoto_energy_mean_j": float(rfoto["energy_mean_j"]),
            "best_competitor_energy_mean_j": float(comp["energy_mean_j"]),
            "energy_gap_pct": float(
                100.0 * (rfoto["energy_mean_j"] - comp["energy_mean_j"]) / max(comp["energy_mean_j"], 1e-12)
            ),
            "rfoto_reliability_mean": float(rfoto["reliability_mean"]),
            "best_competitor_reliability_mean": float(comp["reliability_mean"]),
            "reliability_gap_percentage_points": float(
                100.0 * (rfoto["reliability_mean"] - comp["reliability_mean"])
            ),
            "rfoto_jain": float(rfoto["jain"]),
            "best_competitor_jain": float(comp["jain"]),
            "jain_gap": float(rfoto["jain"] - comp["jain"]),
            "rfoto_offload_rate": float(rfoto["offload_rate"]),
            "best_competitor_offload_rate": float(comp["offload_rate"]),
            "offload_rate_gap_percentage_points": float(100.0 * (rfoto["offload_rate"] - comp["offload_rate"])),
        }
        rec.update(profile)
        rows.append(rec)
    diag = save_csv(pd.DataFrame(rows), RESULTS / "exp419_s2s4_failure_diagnosis.csv")

    table_rows = []
    for _, row in diag.iterrows():
        table_rows.append(
            {
                "场景": row["scenario"],
                "最优竞争算法": row["best_competitor"],
                "RFOTO-ABC目标值": f"{row['rfoto_objective']:.4f}",
                "竞争算法目标值": f"{row['best_competitor_objective']:.4f}",
                "目标差异": f"{row['objective_gap_pct_positive_means_rfoto_worse']:+.2f}%",
                "主要边界信号": (
                    f"blocked={pct(row['blocked_link_fraction'])}, "
                    f"q_best={row['best_link_success_q_mean']:.3f}, "
                    f"queue={row['queue_delay_p50_ms']:.1f} ms"
                ),
                "论文解释要点": (
                    "在该边界下，确定性卸载-均分策略减少连续资源搜索自由度，"
                    "RFOTO-ABC的公平/可靠性探索没有转化为目标优势。"
                ),
            }
        )
    save_csv(pd.DataFrame(table_rows), TABLES / "表4-14_S2S4失败场景诊断.csv")

    plot_s2_s4_boundary(main, diag)
    return diag


def plot_s2_s4_boundary(main: pd.DataFrame, diag: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.55))
    algorithms = ["RFOTO-ABC", "Offload-then-Allocate", "Max-SINR", "Delay-Greedy"]
    colors = [BLUE, ORANGE, GREEN, GRAY]
    width = 0.18
    x = np.arange(2)
    scenes = ["S2", "S4"]
    for i, alg in enumerate(algorithms):
        vals = []
        errs = []
        for scene in scenes:
            arr = main[(main["scenario"] == scene) & (main["algorithm"] == alg)]["objective"].to_numpy()
            vals.append(arr.mean())
            errs.append(arr.std(ddof=1))
        axes[0].bar(x + (i - 1.5) * width, vals, width, color=colors[i], edgecolor="black", linewidth=0.35, label=alg)
        axes[0].errorbar(x + (i - 1.5) * width, vals, yerr=errs, fmt="none", ecolor="#333333", lw=0.55, capsize=2)
    axes[0].set_xticks(x, scenes)
    axes[0].set_ylabel("Objective (lower is better)")
    axes[0].set_title("(a) Boundary cases")
    axes[0].legend(frameon=False, ncol=1, loc="upper left")
    clean_axis(axes[0])

    gap_rows = []
    for scene in scenes:
        best = diag.loc[diag["scenario"] == scene, "best_competitor"].iloc[0]
        means = main[main["scenario"] == scene].groupby("algorithm").mean(numeric_only=True)
        r = means.loc["RFOTO-ABC", COMPONENTS].to_numpy(dtype=float)
        b = means.loc[best, COMPONENTS].to_numpy(dtype=float)
        gap_rows.append((r - b) * WEIGHTS)
    gap = np.vstack(gap_rows)
    x2 = np.arange(len(COMPONENTS))
    axes[1].bar(x2 - 0.17, gap[0], 0.34, color=BLUE, edgecolor="black", linewidth=0.35, label="S2")
    axes[1].bar(x2 + 0.17, gap[1], 0.34, color=RED, edgecolor="black", linewidth=0.35, label="S4")
    axes[1].axhline(0, color="#202020", linewidth=0.65)
    axes[1].set_xticks(x2, COMPONENT_LABELS, rotation=30, ha="right")
    axes[1].set_ylabel("Weighted gap vs best competitor")
    axes[1].set_title("(b) RFOTO-ABC component gap")
    axes[1].legend(frameon=False, loc="upper right")
    clean_axis(axes[1])
    save_figure(fig, "Fig4-13_S2_S4_Boundary_Diagnosis")


def resource_skew(sol, s) -> dict[str, float]:
    assigned = sol.assignment > 0
    counts = np.asarray([np.sum(sol.assignment == server) for server in range(1, s["m"] + 1)], dtype=float)
    bw_util = np.asarray(
        [np.sum(sol.bandwidth_hz[sol.assignment == server, server - 1]) / max(s["B"][server - 1], 1e-12) for server in range(1, s["m"] + 1)]
    )
    cpu_util = np.asarray(
        [np.sum(sol.cpu_hz[sol.assignment == server, server - 1]) / max(s["F"][server - 1], 1e-12) for server in range(1, s["m"] + 1)]
    )
    positive_counts = counts[counts > 0]
    probs = positive_counts / max(np.sum(positive_counts), 1e-12)
    entropy = -float(np.sum(probs * np.log(probs + 1e-12)) / math.log(max(len(counts), 2)))
    bw_share_cvs = []
    cpu_share_cvs = []
    for server in range(1, s["m"] + 1):
        ids = np.flatnonzero(sol.assignment == server)
        if len(ids) <= 1:
            continue
        b_values = sol.bandwidth_hz[ids, server - 1]
        f_values = sol.cpu_hz[ids, server - 1]
        bw_share_cvs.append(float(np.std(b_values) / max(np.mean(b_values), 1e-12)))
        cpu_share_cvs.append(float(np.std(f_values) / max(np.mean(f_values), 1e-12)))
    return {
        "assigned_tasks": float(np.sum(assigned)),
        "active_server_count": float(np.sum(counts > 0)),
        "assignment_entropy": entropy,
        "task_count_cv": float(np.std(counts) / max(np.mean(counts), 1e-12)),
        "bandwidth_util_cv": float(np.std(bw_util) / max(np.mean(bw_util), 1e-12)),
        "cpu_util_cv": float(np.std(cpu_util) / max(np.mean(cpu_util), 1e-12)),
        "bandwidth_share_cv": float(np.mean(bw_share_cvs)) if bw_share_cvs else 0.0,
        "cpu_share_cv": float(np.mean(cpu_share_cvs)) if cpu_share_cvs else 0.0,
        "bandwidth_util_mean": float(np.mean(bw_util)),
        "cpu_util_mean": float(np.mean(cpu_util)),
    }


def ablation_anomaly_diagnosis() -> tuple[pd.DataFrame, pd.DataFrame]:
    abl = pd.read_csv(RESULTS / "exp414_ablation.csv")
    summary = abl.groupby("algorithm", as_index=False).agg(
        objective_mean=("objective", "mean"),
        objective_std=("objective", "std"),
        delay_mean_s=("delay_mean_s", "mean"),
        energy_mean_j=("energy_mean_j", "mean"),
        violation_rate=("violation_rate", "mean"),
        link_failure_rate=("link_failure_rate", "mean"),
        jain=("jain", "mean"),
        offload_rate=("offload_rate", "mean"),
        runtime_s=("runtime_s", "mean"),
        t_hat=("t_hat", "mean"),
        e_hat=("e_hat", "mean"),
        r_hat=("r_hat", "mean"),
        v_hat=("v_hat", "mean"),
        fairness_loss=("fairness_loss", "mean"),
    )
    full_obj = float(summary.loc[summary["algorithm"] == "RFOTO-ABC", "objective_mean"].iloc[0])
    summary["objective_gap_pct_vs_full_positive_means_worse"] = 100.0 * (summary["objective_mean"] - full_obj) / full_obj
    summary = summary.sort_values("objective_mean")
    save_csv(summary, RESULTS / "exp420_ablation_anomaly_diagnosis.csv")

    raw_rows = []
    variants = {
        "RFOTO-ABC": AlgorithmConfig(),
        "RFOTO-ABC-D": AlgorithmConfig(constraint_decoder=False),
    }
    start = time.perf_counter()
    for run in range(20):
        base_s = build_scenario("S4", run, SEED_BASE_ORIGINAL + 7000 + run)
        for name, cfg in variants.items():
            result = run_rfoto_abc(base_s.copy(), 400, 70_000 + run, cfg=cfg, algorithm=name)
            rec = metrics_record(result, "S4", run, {"diagnostic": "resource_skew"})
            rec.update(resource_skew(result.solution, base_s))
            raw_rows.append(rec)
    skew_raw = save_csv(pd.DataFrame(raw_rows), RESULTS / "exp420_ablation_resource_skew_raw.csv")
    print(f"ablation skew rerun finished in {time.perf_counter() - start:.1f}s", flush=True)

    d_row = summary[summary["algorithm"] == "RFOTO-ABC-D"].iloc[0]
    full_row = summary[summary["algorithm"] == "RFOTO-ABC"].iloc[0]
    table = pd.DataFrame(
        [
            {
                "诊断项": "目标函数",
                "RFOTO-ABC": f"{full_row['objective_mean']:.4f}",
                "RFOTO-ABC-D": f"{d_row['objective_mean']:.4f}",
                "D相对完整算法": f"{d_row['objective_gap_pct_vs_full_positive_means_worse']:+.2f}%",
                "解释": "D采用均分资源，降低连续随机键自由度，在S4当前权重下偶然更贴合目标函数。",
            },
            {
                "诊断项": "SLA违约率",
                "RFOTO-ABC": pct(full_row["violation_rate"]),
                "RFOTO-ABC-D": pct(d_row["violation_rate"]),
                "D相对完整算法": f"{100*(d_row['violation_rate']-full_row['violation_rate']):+.2f} pp",
                "解释": "均分策略在该场景下减少了部分任务的资源极化，因此违约率更低。",
            },
            {
                "诊断项": "链路失效率",
                "RFOTO-ABC": pct(full_row["link_failure_rate"]),
                "RFOTO-ABC-D": pct(d_row["link_failure_rate"]),
                "D相对完整算法": f"{100*(d_row['link_failure_rate']-full_row['link_failure_rate']):+.2f} pp",
                "解释": "差异很小，不能证明解码器在可靠性项上具有单调优势。",
            },
            {
                "诊断项": "Jain公平性",
                "RFOTO-ABC": f"{full_row['jain']:.4f}",
                "RFOTO-ABC-D": f"{d_row['jain']:.4f}",
                "D相对完整算法": f"{d_row['jain']-full_row['jain']:+.4f}",
                "解释": "D在S4中公平性略高，说明模块贡献与场景和权重相关。",
            },
        ]
    )
    save_csv(table, TABLES / "表4-15_消融异常解释.csv")

    plot_ablation_anomaly(summary, skew_raw)
    return summary, skew_raw


def plot_ablation_anomaly(summary: pd.DataFrame, skew_raw: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.55))
    chosen = summary[summary["algorithm"].isin(["RFOTO-ABC", "RFOTO-ABC-D"])].set_index("algorithm")
    x = np.arange(2)
    bottom = np.zeros(2)
    colors = [BLUE, ORANGE, GREEN, RED, PURPLE]
    for comp, label, color, w in zip(COMPONENTS, COMPONENT_LABELS, colors, WEIGHTS):
        vals = chosen.loc[["RFOTO-ABC", "RFOTO-ABC-D"], comp].to_numpy(dtype=float) * w
        axes[0].bar(x, vals, bottom=bottom, color=color, edgecolor="white", linewidth=0.25, label=label)
        bottom += vals
    axes[0].set_xticks(x, ["Full", "Uniform-decoder"])
    axes[0].set_ylabel("Weighted objective component")
    axes[0].set_title("(a) Objective decomposition")
    axes[0].legend(frameon=False, ncol=1, loc="upper right")
    clean_axis(axes[0])

    metrics = ["task_count_cv", "bandwidth_share_cv", "cpu_share_cv"]
    labels = ["Task-count CV", "Bandwidth-share CV", "CPU-share CV"]
    x2 = np.arange(len(metrics))
    for offset, alg, color in [(-0.17, "RFOTO-ABC", BLUE), (0.17, "RFOTO-ABC-D", ORANGE)]:
        data = skew_raw[skew_raw["algorithm"] == alg]
        means = [data[m].mean() for m in metrics]
        errs = [data[m].std(ddof=1) for m in metrics]
        axes[1].bar(x2 + offset, means, 0.34, color=color, edgecolor="black", linewidth=0.35, label=("Full" if alg == "RFOTO-ABC" else "Uniform-decoder"))
        axes[1].errorbar(x2 + offset, means, yerr=errs, fmt="none", ecolor="#333333", lw=0.55, capsize=2)
    axes[1].set_xticks(x2, labels, rotation=22, ha="right")
    axes[1].set_ylabel("Coefficient of variation")
    axes[1].set_title("(b) Resource-allocation imbalance")
    axes[1].set_ylim(0, 0.90)
    axes[1].legend(frameon=False, loc="upper center", bbox_to_anchor=(0.53, 1.00), ncol=2)
    clean_axis(axes[1])
    save_figure(fig, "Fig4-14_Ablation_Anomaly_Diagnosis")


def map_warm(prev_candidate: Candidate | None, prev_ids: np.ndarray, current_ids: np.ndarray, s: dict, rng: np.random.Generator) -> Candidate:
    warm = random_candidate(s, rng)
    if prev_candidate is None:
        return warm
    prev_map = {int(uid): idx for idx, uid in enumerate(prev_ids)}
    for idx, uid in enumerate(current_ids):
        if int(uid) in prev_map:
            old = prev_map[int(uid)]
            warm.assignment[idx] = min(prev_candidate.assignment[old], s["m"])
            warm.bandwidth_key[idx] = prev_candidate.bandwidth_key[old]
            warm.cpu_key[idx] = prev_candidate.cpu_key[old]
    return warm


def make_trajectories(episodes: int = 2, slots: int = 14) -> dict[str, list[list[dict]]]:
    rng = np.random.default_rng(SEED_BASE_DIAG + 100)
    trajectories: dict[str, list[list[dict]]] = {"mild": [], "abrupt": []}
    population = np.arange(200)
    for perturbation in ["mild", "abrupt"]:
        for episode in range(episodes):
            ep = []
            prev_ids = np.asarray([], dtype=int)
            state = 0
            for slot in range(slots):
                if perturbation == "mild":
                    if len(prev_ids) == 0:
                        active_n = int(rng.integers(90, 112))
                        ids = np.sort(rng.choice(population, active_n, replace=False))
                        overlap = 0.0
                    else:
                        active_n = int(np.clip(len(prev_ids) + rng.integers(-6, 7), 82, 118))
                        keep_n = min(int(round(0.86 * len(prev_ids))), active_n)
                        kept = rng.choice(prev_ids, keep_n, replace=False)
                        remaining = np.setdiff1d(population, kept, assume_unique=False)
                        new = rng.choice(remaining, active_n - keep_n, replace=False)
                        ids = np.sort(np.concatenate([kept, new]))
                        overlap = len(np.intersect1d(prev_ids, ids)) / max(len(ids), 1)
                    load_scale = float(rng.uniform(0.92, 1.08))
                    load_state = "mild"
                else:
                    state = int(rng.random() < (0.12 if state == 0 else 0.82))
                    active_n = int(rng.integers(45, 75) if state == 0 else rng.integers(115, 155))
                    ids = np.sort(rng.choice(population, active_n, replace=False))
                    overlap = len(np.intersect1d(prev_ids, ids)) / max(len(ids), 1) if len(prev_ids) else 0.0
                    load_scale = 0.85 if state == 0 else 1.20
                    load_state = "high" if state else "low"
                ep.append(
                    {
                        "ids": ids,
                        "active_users": len(ids),
                        "load_scale": load_scale,
                        "load_state": load_state,
                        "overlap_fraction": float(overlap),
                    }
                )
                prev_ids = ids.copy()
            trajectories[perturbation].append(ep)
    return trajectories


def dynamic_budget_diagnosis() -> pd.DataFrame:
    budgets = [40, 110, 220]
    episodes = 2
    slots = 14
    trajectories = make_trajectories(episodes=episodes, slots=slots)
    rows = []
    start = time.perf_counter()
    for perturbation, ep_list in trajectories.items():
        for budget in budgets:
            for episode, ep in enumerate(ep_list):
                rng = np.random.default_rng(SEED_BASE_DIAG + budget * 10 + episode)
                prev_ids = np.asarray([], dtype=int)
                prev_warm = None
                prev_assign: dict[int, int] = {}
                for slot, item in enumerate(ep):
                    ids = item["ids"]
                    seed = SEED_BASE_DIAG + (0 if perturbation == "mild" else 50_000) + episode * 1000 + slot
                    s = build_scenario(
                        "S6",
                        slot,
                        seed,
                        dynamic=(episode, slot),
                        task_user_ids=ids,
                        load_scale=item["load_scale"],
                    )
                    warm = map_warm(prev_warm, prev_ids, ids, s, rng)
                    opt_seed = SEED_BASE_DIAG + budget * 1000 + episode * 100 + slot
                    cold = run_rfoto_abc(s, budget, opt_seed, algorithm="Cold-RFOTO")
                    warm_result = run_rfoto_abc(s, budget, opt_seed, warm_candidate=warm, algorithm="Warm-RFOTO")
                    for result in [cold, warm_result]:
                        changes = 0
                        if result.algorithm == "Warm-RFOTO":
                            current = {int(uid): int(a) for uid, a in zip(ids, result.solution.assignment)}
                            changes = sum(current[uid] != prev_assign[uid] for uid in current.keys() & prev_assign.keys())
                        rec = metrics_record(
                            result,
                            "S6-dynamic-budget",
                            slot,
                            {
                                "perturbation": perturbation,
                                "budget": budget,
                                "episode": episode,
                                "slot": slot,
                                "load_state": item["load_state"],
                                "active_users": item["active_users"],
                                "load_scale": item["load_scale"],
                                "overlap_fraction": item["overlap_fraction"],
                                "assignment_changes": changes,
                            },
                        )
                        rows.append(rec)
                    prev_warm = warm_result.best_candidate.copy()
                    prev_ids = ids.copy()
                    prev_assign = {int(uid): int(a) for uid, a in zip(ids, warm_result.solution.assignment)}
            print(f"dynamic diag done: perturbation={perturbation}, budget={budget}", flush=True)
    df = save_csv(pd.DataFrame(rows), RESULTS / "exp421_dynamic_budget_diagnosis.csv")
    print(f"dynamic budget diagnosis finished in {time.perf_counter() - start:.1f}s", flush=True)

    summary = df.groupby(["perturbation", "budget", "algorithm"], as_index=False).agg(
        objective_mean=("objective", "mean"),
        objective_std=("objective", "std"),
        delay_mean_s=("delay_mean_s", "mean"),
        violation_rate=("violation_rate", "mean"),
        runtime_s=("runtime_s", "mean"),
        assignment_changes=("assignment_changes", "mean"),
        overlap_fraction=("overlap_fraction", "mean"),
    )
    pivot = summary.pivot_table(index=["perturbation", "budget"], columns="algorithm", values="objective_mean")
    win_rows = []
    for (perturbation, budget), row in pivot.iterrows():
        cold = row["Cold-RFOTO"]
        warm = row["Warm-RFOTO"]
        win_rows.append(
            {
                "扰动强度": "温和扰动" if perturbation == "mild" else "突发扰动",
                "评价预算": int(budget),
                "Cold目标值": f"{cold:.4f}",
                "Warm目标值": f"{warm:.4f}",
                "Warm相对Cold": f"{100*(warm-cold)/cold:+.2f}%",
                "结论": "热启动有效" if warm < cold else "热启动未带来目标优势",
            }
        )
    save_csv(pd.DataFrame(win_rows), TABLES / "表4-16_动态热启动预算诊断.csv")

    plot_dynamic_budget(df)
    return df


def plot_dynamic_budget(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.55), sharey=True)
    for ax, perturbation, title in zip(axes, ["mild", "abrupt"], ["(a) Mild perturbation", "(b) Abrupt perturbation"]):
        sub = df[df["perturbation"] == perturbation]
        for alg, color, marker in [("Cold-RFOTO", BLUE, "o"), ("Warm-RFOTO", ORANGE, "s")]:
            g = sub[sub["algorithm"] == alg].groupby("budget")
            budgets = sorted(g.groups.keys())
            means = [g.get_group(b)["objective"].mean() for b in budgets]
            errs = [g.get_group(b)["objective"].std(ddof=1) for b in budgets]
            ax.errorbar(budgets, means, yerr=errs, marker=marker, color=color, linewidth=1.1, capsize=2.2, label=alg)
        ax.set_title(title)
        ax.set_xlabel("Function-evaluation budget")
        clean_axis(ax)
    axes[0].set_ylabel("Objective (lower is better)")
    axes[1].legend(frameon=False, loc="upper right")
    save_figure(fig, "Fig4-15_Dynamic_Budget_Diagnosis")


def workload_mapping_validation() -> pd.DataFrame:
    profile_path = ROOT / "datasets" / "processed" / "alibaba_workload_profiles.npz"
    meta_path = ROOT / "datasets" / "processed" / "alibaba_workload_profiles.json"
    data = np.load(profile_path, allow_pickle=False)
    source_compute = data["compute_cycles"].astype(float) / 1e9
    source_util = data["machine_cpu_util_percent"].astype(float)
    source_starts = data["start_time_s"].astype(int)
    source_instance = data["instance_num"].astype(float)
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    generated_rows = []
    for scene_idx, scene in enumerate(["S1", "S2", "S3", "S4", "S5", "S6"]):
        for run in range(30):
            s = build_scenario(scene, run, SEED_BASE_ORIGINAL + scene_idx * 1000 + run)
            generated_rows.append(
                {
                    "scene": scene,
                    "compute_gcycles": s["C"] / 1e9,
                    "input_mbits": s["D"] / 1e6,
                    "deadline_s": s["tau"],
                    "queue_delay_ms": s["queue_delay"] * 1e3,
                    "task_count": np.full(s["n"], s["n"], dtype=float),
                }
            )
    gen_compute = np.concatenate([r["compute_gcycles"] for r in generated_rows])
    gen_input = np.concatenate([r["input_mbits"] for r in generated_rows])
    gen_deadline = np.concatenate([r["deadline_s"] for r in generated_rows])
    gen_queue = np.concatenate([r["queue_delay_ms"] for r in generated_rows])
    gen_task_count = np.concatenate([r["task_count"] for r in generated_rows])

    # Arrival intensity from Alibaba start times is not currently fed into the main
    # optimizer. We still report an empirical 5-minute count distribution as a
    # boundary check, and document this limitation explicitly.
    bin_seconds = 300
    bins = np.arange(source_starts.min(), source_starts.max() + bin_seconds, bin_seconds)
    arrival_counts, _ = np.histogram(source_starts, bins=bins)
    nonzero_arrivals = arrival_counts[arrival_counts > 0]

    rows = []

    def quantiles(arr: np.ndarray) -> tuple[float, float, float, float, float]:
        arr = np.asarray(arr, dtype=float)
        return tuple(float(x) for x in np.quantile(arr, [0.10, 0.25, 0.50, 0.75, 0.90]))

    rows.append(
        {
            "evidence_item": "Task compute demand",
            "source_field": "batch_task(plan_cpu, duration) -> compute_cycles",
            "mapping_status": "directly sampled",
            "source_p10": quantiles(source_compute)[0],
            "source_p25": quantiles(source_compute)[1],
            "source_p50": quantiles(source_compute)[2],
            "source_p75": quantiles(source_compute)[3],
            "source_p90": quantiles(source_compute)[4],
            "generated_p10": quantiles(gen_compute)[0],
            "generated_p25": quantiles(gen_compute)[1],
            "generated_p50": quantiles(gen_compute)[2],
            "generated_p75": quantiles(gen_compute)[3],
            "generated_p90": quantiles(gen_compute)[4],
            "unit": "Gcycles",
            "interpretation": "Generated CPU demand inherits the empirical Alibaba-derived compute-cycle pool.",
        }
    )
    rows.append(
        {
            "evidence_item": "Server background load",
            "source_field": "machine_usage.cpu_util_percent",
            "mapping_status": "directly sampled and mapped to queue delay",
            "source_p10": quantiles(source_util)[0],
            "source_p25": quantiles(source_util)[1],
            "source_p50": quantiles(source_util)[2],
            "source_p75": quantiles(source_util)[3],
            "source_p90": quantiles(source_util)[4],
            "generated_p10": quantiles(gen_queue)[0],
            "generated_p25": quantiles(gen_queue)[1],
            "generated_p50": quantiles(gen_queue)[2],
            "generated_p75": quantiles(gen_queue)[3],
            "generated_p90": quantiles(gen_queue)[4],
            "unit": "source: %, generated: ms",
            "interpretation": "Alibaba CPU-utilization heterogeneity is converted to edge-server queue delay.",
        }
    )
    rows.append(
        {
            "evidence_item": "Task input size",
            "source_field": "conditioned on compute_cycles",
            "mapping_status": "conditional synthetic",
            "source_p10": np.nan,
            "source_p25": np.nan,
            "source_p50": np.nan,
            "source_p75": np.nan,
            "source_p90": np.nan,
            "generated_p10": quantiles(gen_input)[0],
            "generated_p25": quantiles(gen_input)[1],
            "generated_p50": quantiles(gen_input)[2],
            "generated_p75": quantiles(gen_input)[3],
            "generated_p90": quantiles(gen_input)[4],
            "unit": "Mbits",
            "interpretation": "Input size is generated conditionally from compute intensity rather than directly observed in Alibaba.",
        }
    )
    rows.append(
        {
            "evidence_item": "Deadline",
            "source_field": "conditioned on compute_cycles",
            "mapping_status": "conditional synthetic",
            "source_p10": np.nan,
            "source_p25": np.nan,
            "source_p50": np.nan,
            "source_p75": np.nan,
            "source_p90": np.nan,
            "generated_p10": quantiles(gen_deadline)[0],
            "generated_p25": quantiles(gen_deadline)[1],
            "generated_p50": quantiles(gen_deadline)[2],
            "generated_p75": quantiles(gen_deadline)[3],
            "generated_p90": quantiles(gen_deadline)[4],
            "unit": "s",
            "interpretation": "Deadline is scenario-generated from compute intensity; it is not an Alibaba trace field.",
        }
    )
    rows.append(
        {
            "evidence_item": "Task population / arrival intensity",
            "source_field": "batch_task.start_time_s and instance_num",
            "mapping_status": "scenario-controlled; empirically checked",
            "source_p10": quantiles(nonzero_arrivals)[0],
            "source_p25": quantiles(nonzero_arrivals)[1],
            "source_p50": quantiles(nonzero_arrivals)[2],
            "source_p75": quantiles(nonzero_arrivals)[3],
            "source_p90": quantiles(nonzero_arrivals)[4],
            "generated_p10": quantiles(gen_task_count)[0],
            "generated_p25": quantiles(gen_task_count)[1],
            "generated_p50": quantiles(gen_task_count)[2],
            "generated_p75": quantiles(gen_task_count)[3],
            "generated_p90": quantiles(gen_task_count)[4],
            "unit": "counts",
            "interpretation": "Main experiments control wireless-snapshot task counts; Alibaba arrival times are retained for a boundary check.",
        }
    )
    validation = save_csv(pd.DataFrame(rows), RESULTS / "exp422_workload_mapping_validation.csv")

    table_rows = []
    for _, row in validation.iterrows():
        src = "—" if np.isnan(row["source_p50"]) else f"{row['source_p10']:.2f}/{row['source_p50']:.2f}/{row['source_p90']:.2f}"
        gen = f"{row['generated_p10']:.2f}/{row['generated_p50']:.2f}/{row['generated_p90']:.2f}"
        table_rows.append(
            {
                "验证对象": row["evidence_item"],
                "Alibaba字段": row["source_field"],
                "映射状态": row["mapping_status"],
                "源分布P10/P50/P90": src,
                "生成分布P10/P50/P90": gen,
                "单位": row["unit"],
                "解释边界": row["interpretation"],
            }
        )
    save_csv(pd.DataFrame(table_rows), TABLES / "表4-17_Alibaba负载映射验证.csv")

    plot_workload_mapping(source_compute, gen_compute, source_util, gen_queue, source_instance, gen_task_count)
    return validation


def ecdf(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = np.sort(np.asarray(arr, dtype=float))
    y = np.arange(1, len(x) + 1) / len(x)
    return x, y


def plot_workload_mapping(
    source_compute: np.ndarray,
    gen_compute: np.ndarray,
    source_util: np.ndarray,
    gen_queue: np.ndarray,
    source_instance: np.ndarray,
    gen_task_count: np.ndarray,
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(7.1, 2.4))
    x, y = ecdf(np.clip(source_compute, 0, 5.0))
    gx, gy = ecdf(np.clip(gen_compute, 0, 5.0))
    axes[0].plot(x, y, color=GRAY, lw=1.2, label="Alibaba-derived pool")
    axes[0].plot(gx, gy, color=BLUE, lw=1.2, label="Generated tasks")
    axes[0].set_xlabel("Compute demand (Gcycles)")
    axes[0].set_ylabel("Empirical CDF")
    axes[0].set_title("(a) Task compute demand")
    axes[0].legend(frameon=False, loc="lower right")
    clean_axis(axes[0])

    sx, sy = ecdf(source_util)
    qx, qy = ecdf(gen_queue)
    axes[1].plot(sx, sy, color=GRAY, lw=1.2, label="Alibaba CPU util.")
    ax2 = axes[1].twiny()
    ax2.plot(qx, qy, color=ORANGE, lw=1.2, label="Generated queue delay")
    axes[1].set_xlabel("Source CPU utilization (%)")
    ax2.set_xlabel("Queue delay (ms)")
    axes[1].set_ylabel("Empirical CDF")
    axes[1].set_title("(b) Server load mapping")
    axes[1].grid(axis="y", color="#D8DEE9", linewidth=0.6, alpha=0.8)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    ax2.spines["bottom"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    lines = axes[1].lines + ax2.lines
    axes[1].legend(lines, [line.get_label() for line in lines], frameon=False, loc="lower right")

    # Task-count/arrival comparison is shown only as a bounded alignment check.
    src_counts = np.clip(source_instance, 0, np.quantile(source_instance, 0.98))
    axes[2].boxplot(
        [src_counts, gen_task_count],
        tick_labels=["Alibaba\ninstances", "Scenario\nusers"],
        patch_artist=True,
        widths=0.55,
        boxprops={"facecolor": LIGHT, "edgecolor": "#222222", "linewidth": 0.65},
        medianprops={"color": RED, "linewidth": 1.0},
        whiskerprops={"color": "#222222", "linewidth": 0.65},
        capprops={"color": "#222222", "linewidth": 0.65},
        flierprops={"marker": ".", "markersize": 1.3, "markerfacecolor": GRAY, "markeredgecolor": GRAY, "alpha": 0.25},
    )
    axes[2].set_ylabel("Count")
    axes[2].set_title("(c) Scale boundary check")
    clean_axis(axes[2])
    save_figure(fig, "Fig4-16_Alibaba_Workload_Mapping")


def main() -> None:
    started = time.perf_counter()
    print("Running enhanced RFOTO-ABC diagnostic experiments...", flush=True)
    s2_s4_boundary_diagnosis()
    ablation_anomaly_diagnosis()
    dynamic_budget_diagnosis()
    workload_mapping_validation()
    metadata = {
        "script": "enhanced_diagnostic_experiments.py",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_s": time.perf_counter() - started,
        "outputs": [
            "exp419_s2s4_failure_diagnosis.csv",
            "exp420_ablation_anomaly_diagnosis.csv",
            "exp420_ablation_resource_skew_raw.csv",
            "exp421_dynamic_budget_diagnosis.csv",
            "exp422_workload_mapping_validation.csv",
            "表4-14_S2S4失败场景诊断.csv",
            "表4-15_消融异常解释.csv",
            "表4-16_动态热启动预算诊断.csv",
            "表4-17_Alibaba负载映射验证.csv",
            "Fig4-13_S2_S4_Boundary_Diagnosis.png/pdf",
            "Fig4-14_Ablation_Anomaly_Diagnosis.png/pdf",
            "Fig4-15_Dynamic_Budget_Diagnosis.png/pdf",
            "Fig4-16_Alibaba_Workload_Mapping.png/pdf",
        ],
    }
    (RESULTS / "enhanced_diagnostic_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Enhanced diagnostics completed.", flush=True)


if __name__ == "__main__":
    main()
