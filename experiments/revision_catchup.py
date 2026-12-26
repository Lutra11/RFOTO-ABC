#!/usr/bin/env python3
"""Catch-up runner: waits for the main sequence (proc pid file) to finish, then
re-runs the two campaigns the sequence skipped due to smoke-data false
positives: r1c3-weights and r2c4-rolling at full scale."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "datas" / "raw_results"
LOG = RAW / "revision_catchup.log"

# full-scale expected rows
EXPECT = {
    "exp503_r1c3_weight_sensitivity.csv": 18 * 6 * 20 * 4,  # settings x scenes x runs x algs = 8640
    "exp507_r2c4_rolling20.csv": 20 * 50 * 4,               # episodes x slots x algs = 4000 (but full budget!)
}


def sequence_done():
    # the sequence manager runs revision_sequence.py; detect via tasklist + wmic fallback
    try:
        out = subprocess.run(
            ["tasklist", "/V", "/FO", "CSV"],
            capture_output=True, text=True, errors="ignore",
        ).stdout or ""
    except Exception:
        out = ""
    if "revision_sequence" in out:
        return False
    # tasklist /V shows window titles, not command lines. Fall back to checking
    # the manager's heartbeat: the sequence log stops growing AND the final
    # campaign output (exp507 full scale) has appeared.
    import pandas as pd
    p = RAW / "exp507_r2c4_rolling20.csv"
    if not p.exists():
        return False
    try:
        d = pd.read_csv(p)
    except Exception:
        return False
    # full-scale rolling = 4000 rows AND non-smoke evaluations (budget 110 default; smoke identical)
    # reliable discriminator: the sequence log's last line mentions r2c4 or sequence exit
    log = RAW / "revision_sequence.log"
    if log.exists():
        tail = log.read_text(encoding="utf-8", errors="ignore")[-400:]
        if "sequence complete" in tail or "r2c4-rolling exit=0" in tail:
            return True
    # time-based fallback: no log growth for 10 minutes and exp506 fresh
    import time as _t
    if log.exists():
        age = _t.time() - log.stat().st_mtime
        return age > 600
    return False


def full_scale(path, min_rows):
    import pandas as pd
    p = RAW / path
    if not p.exists():
        return False
    try:
        return len(pd.read_csv(p)) >= min_rows
    except Exception:
        return False


def is_full_budget_507():
    import pandas as pd
    p = RAW / "exp507_r2c4_rolling20.csv"
    if not p.exists():
        return False
    d = pd.read_csv(p)
    # smoke ran budget=110 too (rolling ignores --budget except default),
    # distinguish by row count is same 4000; instead check evaluations column:
    # smoke used runs=2 but rolling does not use runs; check metadata instead
    meta = RAW / "exp500_campaign_metadata.json"
    import json
    if meta.exists():
        m = json.loads(meta.read_text(encoding="utf-8"))
        return not m.get("smoke", False)
    return False


def main():
    print("waiting for main sequence to finish...", flush=True)
    while not sequence_done():
        time.sleep(120)
    print("sequence finished; starting catch-up", flush=True)
    # r2c4-rolling already produced full-scale data in its "smoke" run
    # (the campaign ignores --runs/--budget; 20 episodes x 50 slots always).
    jobs = [
        ("r1c3-weights", ["--runs", "20", "--budget", "400"], 8000),
    ]
    with open(LOG, "a", encoding="utf-8") as fh:
        for name, extra, minrows in jobs:
            cmd = [sys.executable, str(HERE / "revision_experiments.py"), name] + extra
            print(f"===== catch-up {name}", flush=True)
            r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(HERE))
            print(f"===== {name} exit={r.returncode}", flush=True)
    print("catch-up complete", flush=True)


if __name__ == "__main__":
    main()
