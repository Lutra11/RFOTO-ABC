"""Shared statistics helpers, copied VERBATIM from E1_main_suite.py.

These two functions produced the frozen September chain (exp418) and the
December revision campaigns; E1 and E5 both import them from here so a re-run
is bit-for-bit identical to the code that produced the frozen CSVs.

Do NOT reimplement or "fix" them -- they are the frozen definitions.
"""
from __future__ import annotations

import numpy as np
from scipy import stats


def vargha_delaney_smaller(x, y):
    x = np.asarray(x); y = np.asarray(y); u = stats.mannwhitneyu(x, y, alternative="two-sided").statistic
    return float(1 - u / (len(x) * len(y)))


def bootstrap_a12_ci(x, y, seed=2026, reps=2000):
    rng = np.random.default_rng(seed); x = np.asarray(x); y = np.asarray(y); values = []
    for _ in range(reps):
        ix = rng.integers(0, len(x), len(x)); iy = rng.integers(0, len(y), len(y)); values.append(vargha_delaney_smaller(x[ix], y[iy]))
    return np.quantile(values, [0.025, 0.975])
