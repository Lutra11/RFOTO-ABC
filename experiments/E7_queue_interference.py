#!/usr/bin/env python3
"""R2C3 campaign: sensitivity of the method comparison to (a) the exogenous
background-queue delay proxy and (b) external interference coupling.
Scale the queue-delay proxy coefficient and the interference power
independently; verify that the method ordering is stable.
S4, 20 paired runs, 400 FEs; queue_scale {0, .5, 1, 2, 4}, interf_scale {.5, 1, 2, 4}."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import pandas as pd

from algorithm.rfoto_core import build_scenario, metrics_record
from algorithm.registry import run_algorithm
from common.save import save_raw as save

ROWS: list[dict] = []
METHODS = ["RFOTO-ABC", "Delay-Greedy", "Load-Aware"]


def run_cell(factor: str, level: float, **kw) -> None:
    for run in range(20):
        s = build_scenario("S4", run, 20261200 + run, **kw)
        for idx, m in enumerate(METHODS):
            r = run_algorithm(m, s, 400, 20261300 + run * 10 + idx)
            ROWS.append(metrics_record(r, factor, run, {"level": level}))


def main() -> None:
    for q in [0.0, 0.5, 1.0, 2.0, 4.0]:
        run_cell("queue_delay", q, queue_delay_scale=q)
        print(f"queue_delay scale {q} done", flush=True)
    for w in [0.5, 1.0, 2.0, 4.0]:
        run_cell("interference", w, interference_scale=w)
        print(f"interference scale {w} done", flush=True)
    save(pd.DataFrame(ROWS), "exp511_r2c3_queue_interference.csv")


if __name__ == "__main__":
    main()
