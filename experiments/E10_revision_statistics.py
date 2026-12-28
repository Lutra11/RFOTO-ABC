#!/usr/bin/env python3
"""R1C4 statistics for the revision campaigns: paired effect sizes (Cliff's
delta + rank-biserial), bootstrap CIs, Wilcoxon+Holm, MDE per comparison."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
from scipy import stats

RAW = ROOT / "datas" / "raw_results"


def cliff_delta(x, y):
    x = np.asarray(x); y = np.asarray(y)
    gt = sum(int(np.sum(xi > y)) for xi in x)
    lt = sum(int(np.sum(xi < y)) for xi in x)
    eq = sum(int(np.sum(xi == y)) for xi in x)
    total = len(x) * len(y)
    dom = total - eq
    return float((lt - gt) / dom) if dom else 0.0


def rank_biserial_from_wilcoxon(x, y):
    """Rank-biserial r for paired data from Wilcoxon signed-rank statistic."""
    d = np.asarray(x) - np.asarray(y)
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    ranks = stats.rankdata(np.abs(d))
    w = float(np.sum(ranks[d < 0]))  # negative ranks
    n = len(d)
    return float(1 - 2 * w / (n * (n + 1) / 2))


def paired_stats(x, y, seed=2026, reps=2000):
    x = np.asarray(x); y = np.asarray(y)
    d = x - y
    w = stats.wilcoxon(x, y, alternative="two-sided", zero_method="pratt")
    cd = cliff_delta(x, y)
    rb = rank_biserial_from_wilcoxon(x, y)
    rng = np.random.default_rng(seed)
    means = [float(np.mean(d[rng.integers(0, len(d), len(d))])) for _ in range(reps)]
    lo, hi = np.quantile(means, [0.025, 0.975])
    sd = float(np.std(d, ddof=1))
    z = stats.norm.ppf(0.975) + stats.norm.ppf(0.8)
    mde = z * sd / np.sqrt(len(d))
    return {
        "n_pairs": int(len(d)),
        "mean_diff": float(np.mean(d)),
        "ci95_low": float(lo), "ci95_high": float(hi),
        "cliffs_delta": cd, "rank_biserial": rb,
        "p_wilcoxon": float(w.pvalue),
        "mde_abs": mde,
        "rel_mde_pct": float(100 * mde / max(abs(np.mean(y)), 1e-12)),
    }


def holm(pvals):
    order = np.argsort(pvals)
    m = len(pvals); running = 0.0; adj = [0.0] * m
    for rank, idx in enumerate(order):
        a = min(1.0, (m - rank) * pvals[idx]); running = max(running, a)
        adj[idx] = running
    return adj


def main():
    out_rows = []

    # 1) budget-matched: RFOTO vs each baseline, pooled across scenarios
    d = pd.read_csv(RAW / "RAW_DATA29.csv")
    piv = d.pivot_table(index=["scenario", "run"], columns="algorithm", values="objective", aggfunc="mean").dropna()
    base = piv["RFOTO-ABC"].to_numpy()
    comps = []
    for alg in [c for c in piv.columns if c != "RFOTO-ABC"]:
        st = paired_stats(piv["RFOTO-ABC"].to_numpy(), piv[alg].to_numpy(), seed=100 + len(comps))
        st["comparison"] = f"RFOTO-ABC vs {alg}"; st["campaign"] = "exp502 budget-matched"
        comps.append(st)
    padj = holm([c["p_wilcoxon"] for c in comps])
    for c, p in zip(comps, padj):
        c["p_holm"] = float(p); out_rows.append(c)

    # 2) SRA-E-ABCO: paired against RFOTO on the same instances
    try:
        sra = pd.read_csv(RAW / "RAW_DATA36.csv")
        m = sra.merge(d[d.algorithm == "RFOTO-ABC"][["scenario", "run", "objective"]], on=["scenario", "run"], suffixes=("_sra", "_rf"))
        st = paired_stats(m["objective_rf"].to_numpy(), m["objective_sra"].to_numpy(), seed=201)
        st["comparison"] = "RFOTO-ABC vs SRA-E-ABCO"; st["campaign"] = "exp509 sra-baseline"
        st["p_holm"] = st["p_wilcoxon"]; out_rows.append(st)
    except FileNotFoundError:
        print("exp509 missing, skipped", flush=True)

    # 3) ladder: consecutive-step paired contrasts
    try:
        lad = pd.read_csv(RAW / "RAW_DATA28.csv")
        piv = lad.pivot_table(index=["scenario", "run"], columns="ladder_step", values="objective", aggfunc="mean").dropna()
        steps = ["L0-Standard-ABC", "L1+Init", "L2+Decoder", "L3+Fallback", "L4+RiskFairness", "L5+Scout=RFOTO"]
        for a, b in zip(steps, steps[1:]):
            st = paired_stats(piv[a].to_numpy(), piv[b].to_numpy(), seed=300 + steps.index(a))
            st["comparison"] = f"{a} -> {b} (additive step)"; st["campaign"] = "exp501 ladder"
            st["p_holm"] = st["p_wilcoxon"]; out_rows.append(st)
    except FileNotFoundError:
        print("exp501 missing, skipped", flush=True)

    df = pd.DataFrame(out_rows)
    df.to_csv(RAW / "RAW_DATA37.csv", index=False, encoding="utf-8-sig")
    print(f"saved RAW_DATA37.csv ({len(df)} comparisons)", flush=True)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        cols = ["campaign", "comparison", "n_pairs", "mean_diff", "ci95_low", "ci95_high", "cliffs_delta", "rank_biserial", "p_wilcoxon", "p_holm", "mde_abs", "rel_mde_pct"]
        print(df[cols].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
