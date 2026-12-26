#!/usr/bin/env python3
"""Run the full revision campaign sequence serially after the currently
running r1c1 job finishes. Order follows the reviewer-priority list:
R1C1 (ladder/matched already running separately) -> SRA -> R1C3 -> R3C4 ->
R2C5 -> R1C2 -> R2C4. Each step overwrites only its own exp50x CSV."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEQ = [
    ["r1c1-sra", ["--runs", "20", "--budget", "400"]],
    ["r1c3-weights", ["--runs", "20", "--budget", "400"]],
    ["r3c4-theta", ["--runs", "20", "--budget", "400"]],
    ["r2c5-hetero", ["--runs", "30", "--budget", "400"]],
    ["r1c2-scan", ["--runs", "10", "--budget", "400"]],
    ["r2c4-rolling", ["--runs", "20", "--budget", "110"]],
]
LOG = HERE.parent / "datas" / "raw_results" / "revision_sequence.log"


def already(name):
    # a campaign is done if its output exists with full-scale rows (>= 1000)
    import pandas as pd
    mapping = {
        "r1c1-sra": "exp509_r1c1_sra_e_abco.csv",
        "r1c3-weights": "exp503_r1c3_weight_sensitivity.csv",
        "r3c4-theta": "exp504_r3c4_temperature_ext.csv",
        "r2c5-hetero": "exp505_r2c5_heterogeneity.csv",
        "r1c2-scan": "exp506_r1c2_boundary_scan.csv",
        "r2c4-rolling": "exp507_r2c4_rolling20.csv",
    }
    path = HERE.parent / "datas" / "raw_results" / mapping[name]
    if not path.exists():
        return False
    try:
        return len(pd.read_csv(path)) >= 500
    except Exception:
        return False


def main():
    # wait for the externally started r1c1-ladder/matched pair to finish
    print("waiting for running r1c1 jobs...", flush=True)
    while True:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq python.exe"], capture_output=True, text=True).stdout
        # crude: if exp501 has full-scale rows (>=600), the ladder is done
        import pandas as pd
        p1 = HERE.parent / "datas" / "raw_results" / "exp501_r1c1_component_ladder.csv"
        p2 = HERE.parent / "datas" / "raw_results" / "exp502_r1c1_budget_matched.csv"
        n1 = len(pd.read_csv(p1)) if p1.exists() else 0
        n2 = len(pd.read_csv(p2)) if p2.exists() else 0
        if n1 >= 720 and n2 >= 1200:
            print("r1c1 jobs complete", flush=True)
            break
        time.sleep(60)
    for name, extra in SEQ:
        if already(name):
            print(f"skip {name} (already complete)", flush=True)
            continue
        cmd = [sys.executable, str(HERE / "revision_experiments.py"), name] + extra
        print(f"===== starting {name}: {' '.join(cmd)}", flush=True)
        with open(LOG, "a", encoding="utf-8") as fh:
            r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(HERE))
        print(f"===== {name} exit={r.returncode}", flush=True)
    print("sequence complete", flush=True)


if __name__ == "__main__":
    main()
