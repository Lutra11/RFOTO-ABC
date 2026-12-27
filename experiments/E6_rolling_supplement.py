"""Supplement the rolling experiment with Max-gain and an alternative-seed
Cold-RFOTO so Table 22 keeps all five rows, now over 20 episodes.
Reuses the same slot/episode rng as exp507 (SEED_BASE+90_000) so episodes pair."""
import sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import numpy as np
import pandas as pd

from algorithm.registry import run_algorithm
from algorithm.rfoto_core import build_scenario, metrics_record, run_rfoto_abc
from config import SEED_BASE_E9 as SEED_BASE
from common.save import save_raw as save

dyn_root = str(ROOT / "datasets" / "wireless_channel" / "generated_v2_dynamic20")
rng = np.random.default_rng(SEED_BASE + 90_000)
rows = []
t0 = time.time()
for episode in range(20):
    state = 0
    for slot in range(50):
        state = int(rng.random() < (0.12 if state == 0 else 0.82))
        active_n = int(rng.integers(45, 75) if state == 0 else rng.integers(115, 155))
        ids = np.sort(rng.choice(200, active_n, replace=False))
        s = build_scenario("S6", slot, SEED_BASE + episode * 1000 + slot,
                           dynamic=(episode, slot), task_user_ids=ids,
                           load_scale=0.85 if state == 0 else 1.20, dynamic_root=dyn_root)
        alt = run_rfoto_abc(s, 110, SEED_BASE + 93_000 + episode * 100 + slot, algorithm="Cold-RFOTO")
        mg = run_algorithm("Max-gain", s, 1, slot)
        for result in (alt, mg):
            rec = metrics_record(result, "S6-dynamic", slot, {
                "episode": episode, "slot": slot,
                "load_state": "high" if state else "low", "active_users": active_n,
                "assignment_changes": 0,
            })
            rows.append(rec)
    if episode % 5 == 4:
        print(f"episode {episode+1}/20, {time.time()-t0:.0f}s", flush=True)

df = pd.DataFrame(rows)
out = ROOT / "datas" / "raw_results" / "exp507b_r2c4_rolling20_supp.csv"
df.to_csv(out, index=False)
print("saved", out, len(df), "rows")

ep = df.groupby(["algorithm", "episode"])["objective"].agg(["mean", "std"])
summ = ep.groupby(level=0).agg({"mean": ["mean", "std"], "std": "mean"}).round(5)
print(summ)
# per-slot time and violation
t = df.groupby("algorithm").agg(time_s=("time_s", "mean") if "time_s" in df.columns else ("objective", "mean"))
print(df.groupby("algorithm")[["time_s" if "time_s" in df.columns else "objective"]].mean())
viol = df.groupby("algorithm")["violation_rate"].mean() * 100
print("violation %:", viol.round(2).to_dict() if "violation_rate" in df.columns else "n/a")
