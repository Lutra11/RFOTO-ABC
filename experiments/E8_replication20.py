#!/usr/bin/env python3
"""R2C5 follow-up: raise replication counts.
- exp412 (Fig. 9 capacity): 8 -> 20 runs/cell (adds runs 8..19)
- exp415 (Table 13 sensitivity): 6 -> 20 runs/setting (adds runs 6..19)
- exp417 (Fig. 10 scenario transfer): 15 -> 20 runs/case (adds runs 15..19)
Seed formulas copied verbatim from run_experiments.py so paired instances match."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import numpy as np
import pandas as pd

from algorithm.rfoto_core import AlgorithmConfig, build_scenario, metrics_record, run_rfoto_abc, run_rule
from algorithm.registry import run_algorithm
from common.save import save_raw as save
from config import SEED_BASE_E1 as SEED_BASE

RAW = ROOT / "datas" / "raw_results"


def exp412_new() -> None:
    old = pd.read_csv(RAW / "exp412_resource_scarcity.csv")
    rows = []
    for b_scale in [0.5, 0.75, 1.0, 1.25, 1.5]:
        for f_scale in [0.5, 0.75, 1.0, 1.25, 1.5]:
            for run in range(8, 20):
                s = build_scenario("S3", run, SEED_BASE + 5000 + run, bandwidth_scale=b_scale, cpu_scale=f_scale)
                result = run_rfoto_abc(s, 280, 50_000 + run)
                rows.append(metrics_record(result, "S3", run, {"bandwidth_scale": b_scale, "cpu_scale": f_scale}))
        print(f"exp412 b={b_scale} done", flush=True)
    save(pd.concat([old, pd.DataFrame(rows)], ignore_index=True), "exp412b_resource_scarcity20.csv")


def exp415_new() -> None:
    old = pd.read_csv(RAW / "exp415_sensitivity.csv")
    settings = []
    for value in [8, 14, 20, 28]: settings.append(("population", value, AlgorithmConfig(population=value), None))
    for value in [15, 35, 55]: settings.append(("abandonment_limit", value, AlgorithmConfig(abandonment_limit=value), None))
    for value in [0.15, 0.35, 0.55, 0.75]: settings.append(("greedy_ratio", value, AlgorithmConfig(greedy_ratio=value), None))
    for value in [2, 4, 6, 8]: settings.append(("candidate_limit", value, AlgorithmConfig(candidate_limit=value), None))
    for value in [0.4, 0.8, 1.2, 1.6]: settings.append(("resource_temperature", value, AlgorithmConfig(theta_bandwidth=value, theta_cpu=value), None))
    for value in [0.15, 0.35, 0.55]:
        rw = np.asarray([value, 0.30, 0.15, 0.20]); rw /= rw.sum(); settings.append(("reliability_risk_weight", value, AlgorithmConfig(risk_weights=rw), None))
    for value in [0.0, 0.5, 1.0, 2.0]: settings.append(("fairness_strength", value, AlgorithmConfig(fairness_strength=value), None))
    for value in [0.10, 0.20, 0.30]:
        w = np.asarray([0.25, 0.15, value, 0.25, 0.15]); w /= w.sum(); settings.append(("objective_reliability_weight", value, AlgorithmConfig(), w))
    rows = []
    for group, value, cfg, weights in settings:
        for run in range(6, 20):
            s = build_scenario("S4", run, SEED_BASE + 8000 + run, weights=weights)
            s["theta_b"] = cfg.theta_bandwidth; s["theta_f"] = cfg.theta_cpu
            result = run_rfoto_abc(s, 280, 80_000 + run, cfg=cfg)
            rows.append(metrics_record(result, "S4", run, {"parameter": group, "value": value}))
        print(f"exp415 {group}={value} done", flush=True)
    save(pd.concat([old, pd.DataFrame(rows)], ignore_index=True), "exp415b_sensitivity20.csv")


def exp417_new() -> None:
    old = pd.read_csv(RAW / "exp417_ood.csv")
    cases = [
        ("in_distribution", dict(scenario="S2")),
        ("bursty_heavy_load", dict(scenario="S3", load_scale=1.35)),
        ("strong_server_heterogeneity", dict(scenario="S5", cpu_scale=0.70, bandwidth_scale=1.20)),
        ("channel_estimation_shift", dict(scenario="S4", q_scale=0.80, channel_loss_db=2.0)),
    ]
    rows = []
    for case, kwargs in cases:
        scene = kwargs.pop("scenario")
        for run in range(15, 20):
            s = build_scenario(scene, run, SEED_BASE + 10_000 + run, **kwargs)
            for alg in ["RFOTO-ABC", "Standard-ABC", "Delay-Greedy"]:
                from E1_main_suite import run_optimizer
                result = run_optimizer(alg, s, 350, 100_000 + run)
                rows.append(metrics_record(result, scene, run, {"ood_case": case}))
        print(f"exp417 {case} done", flush=True)
    save(pd.concat([old, pd.DataFrame(rows)], ignore_index=True), "exp417b_ood20.csv")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "412"): exp412_new()
    if which in ("all", "415"): exp415_new()
    if which in ("all", "417"): exp417_new()
