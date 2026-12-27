"""Result-saving helpers shared by the E experiment files.

* ``save_raw``    -- December revision chain convention: datas/raw_results
                     (exp5xx frozen per-run CSVs).
* ``save_process``-- September chain convention: process/results
                     (exp4xx outputs, gitignored working directory).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]  # git-content


def save_raw(df: pd.DataFrame, name: str) -> pd.DataFrame:
    out = ROOT / "datas" / "raw_results" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"saved {out} ({len(df)} rows)", flush=True)
    return df


def save_process(df: pd.DataFrame, name: str) -> pd.DataFrame:
    out = ROOT / "process" / "results" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"saved {out} ({len(df)} rows)", flush=True)
    return df
