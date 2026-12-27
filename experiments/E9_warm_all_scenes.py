#!/usr/bin/env python3
"""R1C2 follow-up: complete warm-start (rule-solution-initialized) data across
ALL SIX main scenarios (exp506 covered S4 only; 20 S6 rows exist for the
rolling protocol). For each scenario: RFOTO-ABC cold, Hybrid-RuleWarm-RFOTO
(rule solution seeded), plus the two strongest rules, 20 paired runs, 400 FEs."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import pandas as pd

from algorithm.rfoto_core import build_scenario, metrics_record, run_rfoto_abc, run_rule
from common.save import save_raw as save

RAW = ROOT / "datas" / "raw_results"
SEED_BASE = 20260820
SCENARIOS = ["S1", "S2", "S3", "S4", "S5", "S6"]


def main() -> None:
    rows = []
    for scene in SCENARIOS:
        for run in range(20):
            s = build_scenario(scene, run, SEED_BASE + 30_000 + run)
            # rule solution as warm seed
            rule_res = run_rule(s, "Load-Aware", 30_000 + run)
            rule_cand = rule_res.best_candidate
            rf = run_rfoto_abc(s, 400, 30_100 + run, algorithm="RFOTO-ABC")
            hyb = run_rfoto_abc(s, 400, 30_100 + run, warm_candidate=rule_cand, algorithm="Hybrid-RuleWarm-RFOTO")
            dg = run_rule(s, "Delay-Greedy", 30_000 + run)
            rows.append(metrics_record(rf, scene, run, {"warm_start": "cold"}))
            rows.append(metrics_record(hyb, scene, run, {"warm_start": "rule"}))
            rows.append(metrics_record(rule_res, scene, run, {"warm_start": "rule_solution"}))
            rows.append(metrics_record(dg, scene, run, {"warm_start": "rule_solution"}))
        print(f"{scene} done", flush=True)
    save(pd.DataFrame(rows), "exp513_r1c2_warm_all_scenes.csv")


if __name__ == "__main__":
    main()
