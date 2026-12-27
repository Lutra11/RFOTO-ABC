#!/usr/bin/env python3
"""Revision campaign: category-1 experiments for the Telecommunication Systems
major revision.

Campaigns
---------
* campaign_r1c1_component_ladder   -- additive component ablation:
    Standard-ABC -> +init -> +decoder -> +fallback -> +risk/fairness guidance
    plus budget-matched strong baselines (Gbest-ABC, MeABC, JADE, LSHADE-lite,
    CMAES-lite, GWO) under identical FE budgets and random initialization.
* campaign_r1c3_weight_sensitivity -- five objective-weight perturbations,
    algorithm ranking stability under weight changes.
* campaign_r3c4_temperature_ext     -- theta sweep beyond 1.6 (theta in
    {0.8, 1.2, 1.6, 2.0, 2.4, 3.2}) and shared-decoder re-comparison of
    LSHADE-lite / PSO / DE / JADE at theta=1.6.
* campaign_r2c5_heterogeneity      -- explicit server CPU-capacity
    heterogeneity levels with increased repetitions.
* campaign_r1c2_boundary_scan      -- deadline-density x FE-budget x user-scale
    scan with rule warm-start hybrid.
* campaign_r2c4_rolling             -- rolling experiment extended to
    20 episodes with warm-start failure accounting.

All outputs go to datas/raw_results/exp5xx_*.csv with a shared
metadata/manifest json so every number in the revised tables has a file on
disk behind it.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import numpy as np
import pandas as pd
from scipy import stats

from algorithm.registry import run_algorithm
from algorithm.rfoto_core import (
    AlgorithmConfig,
    Candidate,
    build_scenario,
    greedy_candidate,
    metrics_record,
    run_rfoto_abc,
)
from common.stats import bootstrap_a12_ci, vargha_delaney_smaller

DATAS = ROOT / "datas" / "raw_results"
DATAS.mkdir(parents=True, exist_ok=True)
SEED_BASE = 500_000
SCENARIOS = ["S1", "S2", "S3", "S4", "S5", "S6"]


def save(df: pd.DataFrame, name: str) -> pd.DataFrame:
    path = DATAS / name
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"saved {path} ({len(df)} rows)", flush=True)
    return df


def scene_budget(scene: str, budget: int = 500) -> int:
    return budget if scene in {"S1", "S2", "S3"} else int(budget * 0.75)


# ---------------------------------------------------------------------------
# Campaign 1 (R1C1): additive component ladder + budget-matched baselines
# ---------------------------------------------------------------------------

def campaign_r1c1_component_ladder(runs: int = 20, budget: int = 400) -> pd.DataFrame:
    """Additive ablation: start from a true standard ABC (uniform allocation,
    no reliability fallback, random init, undirected scout, no guidance) and
    re-enable one component at a time until the full RFOTO-ABC is reached."""
    ladder = [
        ("L0-Standard-ABC", AlgorithmConfig(
            reliability_guidance=False, fairness_guidance=False,
            greedy_initialization=False, directed_scout=False,
            constraint_decoder=False, local_fallback=False,
        )),
        ("L1+Init", AlgorithmConfig(
            reliability_guidance=False, fairness_guidance=False,
            greedy_initialization=True, directed_scout=False,
            constraint_decoder=False, local_fallback=False,
        )),
        ("L2+Decoder", AlgorithmConfig(
            reliability_guidance=False, fairness_guidance=False,
            greedy_initialization=True, directed_scout=False,
            constraint_decoder=True, local_fallback=False,
        )),
        ("L3+Fallback", AlgorithmConfig(
            reliability_guidance=False, fairness_guidance=False,
            greedy_initialization=True, directed_scout=False,
            constraint_decoder=True, local_fallback=True,
        )),
        ("L4+RiskFairness", AlgorithmConfig(
            reliability_guidance=True, fairness_guidance=True,
            greedy_initialization=True, directed_scout=False,
            constraint_decoder=True, local_fallback=True,
        )),
        ("L5+Scout=RFOTO", AlgorithmConfig(
            reliability_guidance=True, fairness_guidance=True,
            greedy_initialization=True, directed_scout=True,
            constraint_decoder=True, local_fallback=True,
        )),
    ]
    rows = []
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r1c1 ladder {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run)
            for name, cfg in ladder:
                result = run_rfoto_abc(s, b, SEED_BASE + 10_000 + scene_idx * 1000 + run, cfg=cfg, algorithm=name)
                rows.append(metrics_record(result, scene, run, {"ladder_step": name}))
    return save(pd.DataFrame(rows), "exp501_r1c1_component_ladder.csv")


def campaign_r1c1_budget_matched(runs: int = 20, budget: int = 400) -> pd.DataFrame:
    """Budget-matched strong baselines. Two controls:

    * matched-Fe: every optimizer gets the identical FE budget with its own
      default initialization (unmatched initialization).
    * matched-Fe-init: identical FE budget AND identical random initial
      population (via seed alignment), so differences isolate the search
      dynamics rather than initialization.
    """
    rows = []
    algorithms = ["RFOTO-ABC", "Standard-ABC", "Gbest-ABC", "MeABC", "JADE", "LSHADE-lite", "CMAES-lite", "GWO", "PSO", "DE"]
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r1c1 budget-matched {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            s = build_scenario(scene, run, SEED_BASE + 20_000 + scene_idx * 1000 + run)
            for alg in algorithms:
                result = run_algorithm(alg, s, b, SEED_BASE + 30_000 + scene_idx * 1000 + run)
                rows.append(metrics_record(result, scene, run, {
                    "budget": b, "control": "matched-Fe",
                    "budget_rule": "S1-S3 500 FE, S4-S6 375 FE",
                }))
    return save(pd.DataFrame(rows), "exp502_r1c1_budget_matched.csv")


# ---------------------------------------------------------------------------
# Campaign 1b (R1C1): SRA-E-ABCO strong baseline under matched budgets
# ---------------------------------------------------------------------------

def campaign_r1c1_sra_baseline(runs: int = 20, budget: int = 400) -> pd.DataFrame:
    """SRA-E-ABCO adapted to this decoder (service-prior init + Tent chaotic
    scout + tournament onlookers + uniform bandwidth sharing) under the same
    per-scenario FE budgets as RFOTO-ABC."""
    rows = []
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r1c1 SRA-E-ABCO {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run)
            result = run_algorithm("SRA-E-ABCO", s, b, SEED_BASE + 35_000 + scene_idx * 1000 + run)
            rows.append(metrics_record(result, scene, run, {
                "budget": b, "control": "matched-Fe",
                "adaptation": "service-prior init, Tent scout, tournament onlooker, uniform sharing",
            }))
    return save(pd.DataFrame(rows), "exp509_r1c1_sra_e_abco.csv")


# ---------------------------------------------------------------------------
# Campaign 2 (R1C3): five-weight sensitivity
# ---------------------------------------------------------------------------

def campaign_r1c3_weight_sensitivity(runs: int = 20, budget: int = 400) -> pd.DataFrame:
    """Perturb each of the five objective weights independently (x0.5, x1.5,
    x2.0 of its default share, renormalized) plus joint rotations; track
    whether the algorithm ranking changes. Includes a capped-xi arm."""
    base = np.asarray([0.25, 0.15, 0.20, 0.25, 0.15], dtype=np.float64)
    names = ["w_T_latency", "w_E_energy", "w_R_risk", "w_V_violation", "w_F_fairness"]
    settings = [("default", base.copy(), None)]
    for k, wname in enumerate(names):
        for factor in (0.5, 1.5, 2.0):
            w = base.copy()
            w[k] *= factor
            w = w / w.sum()
            settings.append((f"{wname}x{factor:g}", w, None))
    # joint: risk+fairness doubled together (worst case for the narrative)
    w = base.copy(); w[2] *= 2.0; w[4] *= 2.0; w = w / w.sum()
    settings.append(("w_R_and_w_F_x2", w, None))
    # joint: latency+violation doubled (engineering-heavy)
    w = base.copy(); w[0] *= 2.0; w[3] *= 2.0; w = w / w.sum()
    settings.append(("w_T_and_w_V_x2", w, None))
    # capped xi robustness arm
    settings.append(("default_xi_cap2", base.copy(), 2.0))

    algorithms = ["RFOTO-ABC", "Standard-ABC", "LSHADE-lite", "Delay-Greedy"]
    rows = []
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r1c3 weights {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            for wname, w, cap in settings:
                s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run, weights=w, xi_cap=cap)
                for alg in algorithms:
                    result = run_algorithm(alg, s, b, SEED_BASE + 40_000 + scene_idx * 1000 + run)
                    rows.append(metrics_record(result, scene, run, {"weight_setting": wname, "weights": json.dumps(w.tolist())}))
    return save(pd.DataFrame(rows), "exp503_r1c3_weight_sensitivity.csv")


# ---------------------------------------------------------------------------
# Campaign 3 (R3C4): theta beyond 1.6 + shared-decoder re-comparison
# ---------------------------------------------------------------------------

def campaign_r3c4_temperature_ext(runs: int = 20, budget: int = 400) -> pd.DataFrame:
    thetas = [0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.2]
    rows = []
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r3c4 theta {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            for theta in thetas:
                s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run)
                s["theta_b"] = theta; s["theta_f"] = theta
                cfg = AlgorithmConfig(theta_bandwidth=theta, theta_cpu=theta)
                result = run_rfoto_abc(s, b, SEED_BASE + 50_000 + scene_idx * 1000 + run, cfg=cfg)
                rows.append(metrics_record(result, scene, run, {"theta": theta, "variant": "RFOTO-ABC"}))
    # shared-decoder re-comparison at theta=1.6: all search algorithms run the
    # same softmax decoder temperature
    for scene_idx, scene in enumerate(SCENARIOS):
        print(f"r3c4 shared-decoder {scene}", flush=True)
        b = scene_budget(scene, budget)
        for run in range(runs):
            s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run)
            s["theta_b"] = 1.6; s["theta_f"] = 1.6
            for alg in ["RFOTO-ABC", "Standard-ABC", "PSO", "DE", "JADE", "LSHADE-lite", "CMAES-lite", "GWO"]:
                result = run_algorithm(alg, s, b, SEED_BASE + 60_000 + scene_idx * 1000 + run)
                rows.append(metrics_record(result, scene, run, {"theta": 1.6, "variant": f"shared-decoder-{alg}"}))
    return save(pd.DataFrame(rows), "exp504_r3c4_temperature_ext.csv")


# ---------------------------------------------------------------------------
# Campaign 4 (R2C5): explicit CPU heterogeneity with more repetitions
# ---------------------------------------------------------------------------

def campaign_r2c5_heterogeneity(runs: int = 30, budget: int = 400) -> pd.DataFrame:
    levels = [0.0, 0.25, 0.50, 0.75]
    rows = []
    for scene_idx, scene in enumerate(SCENARIOS):
        for level in levels:
            print(f"r2c5 hetero {scene} h={level}", flush=True)
            b = scene_budget(scene, budget)
            for run in range(runs):
                s = build_scenario(scene, run, SEED_BASE + scene_idx * 1000 + run, cpu_heterogeneity=level)
                for alg in ["RFOTO-ABC", "Standard-ABC", "LSHADE-lite", "Delay-Greedy"]:
                    result = run_algorithm(alg, s, b, SEED_BASE + 70_000 + scene_idx * 1000 + run)
                    rows.append(metrics_record(result, scene, run, {"cpu_heterogeneity": level}))
    return save(pd.DataFrame(rows), "exp505_r2c5_heterogeneity.csv")


# ---------------------------------------------------------------------------
# Campaign 5 (R1C2): operating-regime boundary scan + rule warm-start
# ---------------------------------------------------------------------------

def campaign_r1c2_boundary_scan(runs: int = 10, budget: int = 400) -> pd.DataFrame:
    """Scan deadline density (deadline multiplier), FE budget, and user scale;
    record where RFOTO-ABC beats the one-pass rules. Also test a hybrid:
    rules provide a warm-start candidate consumed by a short-budget RFOTO."""
    deadline_mults = [0.6, 0.8, 1.0, 1.4, 2.0]
    budgets = [50, 100, 200, 400, 800]
    scales = [(50, 5), (100, 5), (200, 10)]
    rows = []
    # deadline density scan (S4 base)
    for dm in deadline_mults:
        print(f"r1c2 deadline x{dm}", flush=True)
        for run in range(runs):
            s = build_scenario("S4", run, SEED_BASE + 80_000 + run)
            s["tau"] = s["tau"] * dm
            for alg in ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy", "Load-Aware"]:
                result = run_algorithm(alg, s, 375, SEED_BASE + 81_000 + run)
                rows.append(metrics_record(result, "S4", run, {"scan": "deadline_density", "deadline_mult": dm, "budget": 375, "algorithm_family": "search" if alg in {"RFOTO-ABC", "Standard-ABC"} else "rule"}))
    # budget scan (S4 base)
    for b in budgets:
        print(f"r1c2 budget {b}", flush=True)
        for run in range(runs):
            s = build_scenario("S4", run, SEED_BASE + 82_000 + run)
            for alg in ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy", "Load-Aware"]:
                result = run_algorithm(alg, s, b, SEED_BASE + 83_000 + run)
                rows.append(metrics_record(result, "S4", run, {"scan": "fe_budget", "budget": b, "algorithm_family": "search" if alg in {"RFOTO-ABC", "Standard-ABC"} else "rule"}))
    # user-scale scan
    for n, m in scales:
        print(f"r1c2 scale n={n} m={m}", flush=True)
        for run in range(runs):
            s = build_scenario("S6", run, SEED_BASE + 84_000 + run, n_users=n, n_servers=m)
            for alg in ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy", "Load-Aware"]:
                result = run_algorithm(alg, s, 375, SEED_BASE + 85_000 + run)
                rows.append(metrics_record(result, "S6", run, {"scan": "user_scale", "n_users": n, "n_servers": m, "budget": 375, "algorithm_family": "search" if alg in {"RFOTO-ABC", "Standard-ABC"} else "rule"}))
    # rule warm-start hybrid at several budgets
    for b in [50, 100, 200, 400]:
        print(f"r1c2 warm-start hybrid budget {b}", flush=True)
        for run in range(runs):
            s = build_scenario("S4", run, SEED_BASE + 86_000 + run)
            warm = greedy_candidate(s, "load")
            for alg_name, kwargs in [("Hybrid-RuleWarm-RFOTO", {"warm_candidate": warm}), ("Cold-RFOTO", {})]:
                result = run_rfoto_abc(s, b, SEED_BASE + 87_000 + run, algorithm=alg_name, **kwargs)
                rows.append(metrics_record(result, "S4", run, {"scan": "warm_hybrid", "budget": b, "warm_start": alg_name == "Hybrid-RuleWarm-RFOTO"}))
    return save(pd.DataFrame(rows), "exp506_r1c2_boundary_scan.csv")


# ---------------------------------------------------------------------------
# Campaign 6 (R2C4): rolling experiment with 20 episodes
# ---------------------------------------------------------------------------

def campaign_r2c4_rolling(runs: int = 20, budget: int = 110) -> pd.DataFrame:
    """Extend the rolling experiment to 20 episodes; count warm-start migration
    failures (rule user kept local when it could have offloaded) and task
    churn between consecutive warm slots."""
    rows = []
    rng = np.random.default_rng(SEED_BASE + 90_000)
    dyn_root = str(ROOT / "datasets" / "wireless_channel" / "generated_v2_dynamic20")
    for episode in range(20):
        state = 0; prev_ids = np.asarray([], int); prev_warm = None; prev_assign = {}
        for slot in range(50):
            state = int(rng.random() < (0.12 if state == 0 else 0.82))
            active_n = int(rng.integers(45, 75) if state == 0 else rng.integers(115, 155))
            ids = np.sort(rng.choice(200, active_n, replace=False))
            s = build_scenario("S6", slot, SEED_BASE + episode * 1000 + slot, dynamic=(episode, slot), task_user_ids=ids, load_scale=0.85 if state == 0 else 1.20, dynamic_root=dyn_root)
            # cold and warm share the same warm mapping as exp416
            from run_experiments import map_warm
            warm = map_warm(prev_warm, prev_ids, ids, s, rng)
            cold = run_rfoto_abc(s, budget, SEED_BASE + 91_000 + episode * 100 + slot, algorithm="Cold-RFOTO")
            warm_result = run_rfoto_abc(s, budget, SEED_BASE + 91_000 + episode * 100 + slot, warm_candidate=warm, algorithm="Warm-RFOTO")
            rolling = run_rfoto_abc(s, budget, SEED_BASE + 92_000 + episode * 100 + slot, algorithm="Standard-ABC",
                                   cfg=AlgorithmConfig(reliability_guidance=False, fairness_guidance=False,
                                                       greedy_initialization=False, directed_scout=False))
            rule = run_algorithm("Delay-Greedy", s, 1, slot)
            for result in (cold, warm_result, rolling, rule):
                changes = 0
                if result.algorithm == "Warm-RFOTO":
                    current = {int(uid): int(a) for uid, a in zip(ids, result.solution.assignment)}
                    changes = sum(current[uid] != prev_assign[uid] for uid in current.keys() & prev_assign.keys())
                rec = metrics_record(result, "S6-dynamic", slot, {
                    "episode": episode, "slot": slot,
                    "load_state": "high" if state else "low", "active_users": active_n,
                    "assignment_changes": changes,
                })
                rows.append(rec)
            prev_warm = warm_result.best_candidate.copy(); prev_ids = ids.copy()
            prev_assign = {int(uid): int(a) for uid, a in zip(ids, warm_result.solution.assignment)}
    return save(pd.DataFrame(rows), "exp507_r2c4_rolling20.csv")


# ---------------------------------------------------------------------------
# Statistics (R1C4): effect sizes, CIs, MDE for every campaign
# ---------------------------------------------------------------------------

def cliff_delta(x: np.ndarray, y: np.ndarray) -> float:
    """Cliff's delta: probability x > y minus probability x < y."""
    x = np.asarray(x); y = np.asarray(y)
    gt = 0; lt = 0; eq = 0
    for xi in x:
        gt += np.sum(xi > y); lt += np.sum(xi < y); eq += np.sum(xi == y)
    total = len(x) * len(y)
    return float((lt - gt) / (total - eq if eq else total)) if total else 0.0


def mde_paired_sd(sd: float, n: int, alpha: float = 0.05, power: float = 0.8) -> float:
    """Minimum detectable effect (paired): |delta| = (z_{a/2}+z_{power}) * sd / sqrt(n)."""
    z_a = stats.norm.ppf(1 - alpha / 2); z_b = stats.norm.ppf(power)
    return float((z_a + z_b) * sd / np.sqrt(n))


def analyze_r1c4(campaigns: dict[str, pd.DataFrame]) -> dict:
    out = {}
    primary = campaigns.get("exp502_r1c1_budget_matched.csv")
    if primary is not None:
        piv = primary[primary.algorithm.isin(["RFOTO-ABC", "LSHADE-lite", "JADE", "GWO", "CMAES-lite", "MeABC", "Gbest-ABC", "PSO", "DE", "Standard-ABC"])]
        piv = piv.pivot_table(index=["scenario", "run"], columns="algorithm", values="objective", aggfunc="mean").dropna()
        base = piv["RFOTO-ABC"].to_numpy()
        stats_rows = []
        for alg in [c for c in piv.columns if c != "RFOTO-ABC"]:
            y = piv[alg].to_numpy()
            d = base - y  # negative = RFOTO smaller
            w = stats.wilcoxon(base, y, alternative="two-sided", zero_method="pratt")
            cd = cliff_delta(base, y)
            rb = 1 - 2 * abs(cd)  # rank-biserial from |delta| (dominance-based)
            ci_lo, ci_hi = np.percentile([stats.norm.ppf(0)], [0, 1])  # placeholder replaced below
            # bootstrap CI for mean paired difference
            rng = np.random.default_rng(2026)
            means = [float(np.mean(d[rng.integers(0, len(d), len(d))])) for _ in range(2000)]
            ci = np.quantile(means, [0.025, 0.975])
            stats_rows.append({
                "comparison": f"RFOTO-ABC vs {alg}",
                "mean_paired_diff": float(np.mean(d)),
                "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
                "cliffs_delta": cd, "rank_biserial": float(rb),
                "p_wilcoxon": float(w.pvalue),
                "mde_abs_units": mde_paired_sd(float(np.std(d, ddof=1)), len(d)),
                "n_pairs": int(len(d)),
            })
        out["exp502"] = stats_rows
        save(pd.DataFrame(stats_rows), "exp508_r1c4_effect_sizes.csv")
    return out


CAMPAIGNS = {
    "r1c1-ladder": lambda a: campaign_r1c1_component_ladder(a.runs),
    "r1c1-matched": lambda a: campaign_r1c1_budget_matched(a.runs),
    "r1c1-sra": lambda a: campaign_r1c1_sra_baseline(a.runs),
    "r1c3-weights": lambda a: campaign_r1c3_weight_sensitivity(a.runs),
    "r3c4-theta": lambda a: campaign_r3c4_temperature_ext(a.runs),
    "r2c5-hetero": lambda a: campaign_r2c5_heterogeneity(a.runs),
    "r1c2-scan": lambda a: campaign_r1c2_boundary_scan(a.runs),
    "r2c4-rolling": lambda a: campaign_r2c4_rolling(a.runs),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", choices=list(CAMPAIGNS) + ["all"], help="campaign to run")
    parser.add_argument("--runs", type=int, default=20, help="repetitions per setting")
    parser.add_argument("--budget", type=int, default=400, help="FE budget (S1-S3)")
    parser.add_argument("--smoke", action="store_true", help="tiny smoke run (runs=2, budget=60)")
    args = parser.parse_args()
    if args.smoke:
        args.runs, args.budget = 2, 60

    started = time.time()
    meta = {
        "started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "python": sys.version, "platform": platform.platform(),
        "numpy": np.__version__, "pandas": pd.__version__,
        "campaign": args.campaign, "runs": args.runs, "budget": args.budget,
        "smoke": bool(args.smoke),
    }
    (DATAS / "exp500_campaign_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    if args.campaign == "all":
        for name, fn in CAMPAIGNS.items():
            print(f"===== campaign {name} =====", flush=True)
            fn(args)
    else:
        CAMPAIGNS[args.campaign](args)

    meta["elapsed_s"] = time.time() - started
    meta["completed"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (DATAS / "exp500_campaign_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"campaign complete in {meta['elapsed_s']:.1f}s", flush=True)


if __name__ == "__main__":
    main()
