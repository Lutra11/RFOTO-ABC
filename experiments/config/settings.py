"""Shared experiment configuration: seeds, scenarios, budget rules.

Two engine lines exist and both must stay runnable:

* ``algorithm/rfoto_core_v1.py`` -- v1 engine, byte-identical to the
  ``experiments/rfoto_core.py`` that produced the frozen September chain
  (exp47...exp418). E1 (main suite) and E2 (enhanced diagnostics) import it.
* ``algorithm/rfoto_core.py``    -- v2 engine used by the September advanced
  comparison (E3, via algorithm/registry) and by all December revision
  campaigns (E5...E9). Its new parameters default to v1 behaviour.

Seed bases are frozen constants; changing any of them breaks the
experiment-to-CSV pairing of the frozen campaigns.
"""
from __future__ import annotations

# ---------------------------------------------------------------- seeds
SEED_BASE_E1 = 731_000      # September main suite (E1/E2/E8 helpers)
SEED_BASE_DIAG = 842_000    # E2 enhanced diagnostics block
SEED_BASE_E3 = 951_000      # E3 advanced metaheuristic comparison
SEED_BASE_E9 = 500_000      # December revision campaigns (E5 family)
SEED_BASE_WARM = 20260820   # E9 warm-start all-scene replication

# ---------------------------------------------------------------- scenarios
SCENARIOS = ["S1", "S2", "S3", "S4", "S5", "S6"]
MAIN_BUDGET = 500          # September suite, S1-S3 (S4-S6: 0.75x)
REVISION_BUDGET = 400      # December revision campaigns, S1-S3 (S4-S6: 0.75x)


def scene_budget(scene: str, budget: int) -> int:
    """FE budget rule shared by both chains: S4-S6 get 75% of the S1-S3 budget."""
    return budget if scene in {"S1", "S2", "S3"} else int(budget * 0.75)
