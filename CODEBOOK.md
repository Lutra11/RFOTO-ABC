# RFOTO-ABC package codebook

This codebook defines the data fields, algorithm identifiers, and result-file
conventions used throughout the RFOTO-ABC source and data package.

## Package-level conventions

| Convention | Meaning |
|---|---|
| Lower objective is better | All composite objectives are minimization targets. |
| Scenario labels | `S0` is the small-scale reference; `S1`--`S6` are the main static/dynamic experimental scenarios. |
| Run labels | `run` indexes independent random seeds under the same scenario and algorithm. |
| Evaluation budget | `evaluations` records the objective-function evaluations consumed by metaheuristic methods; rule baselines may use deterministic or nearly deterministic construction. |
| Units | Delay is in seconds, energy is in joules, bandwidth is in Hz, CPU is in cycles/s, channel quantities are linear unless suffixed by `_db`. |
| Randomness | Main scripts use fixed seed blocks documented in each experiment file. |

## Algorithm identifiers

| Identifier | Role |
|---|---|
| `RFOTO-ABC` | Proposed reliability- and fairness-aware artificial bee colony method. |
| `Standard-ABC` | Basic ABC without RFOTO reliability guidance, fairness-aware selection, greedy initialization, or directed scout behavior. |
| `GA`, `PSO`, `DE` | Classical population-based metaheuristic baselines implemented with the same random-key encoding and decoder. |
| `Gbest-ABC`, `MeABC` | ABC-family advanced baselines. |
| `JADE`, `LSHADE-lite` | Adaptive differential-evolution baselines. |
| `CMAES-lite` | Diagonal covariance evolution strategy baseline for bounded random keys. |
| `GWO` | Grey wolf optimizer baseline adapted to the RFOTO random-key space. |
| `Local-only` | Rule baseline that executes all tasks locally. |
| `Random-feasible` | Rule baseline using random feasible offloading and allocation. |
| `Max-SINR` | Rule baseline that prefers servers with stronger radio links. |
| `Delay-Greedy` | Rule baseline that greedily reduces delay. |
| `Load-Aware` | Rule baseline that balances server load. |
| `Offload-then-Allocate` | Rule baseline that aggressively offloads first and then allocates resources. |

## Core result fields

| Field | Definition |
|---|---|
| `scenario` | Scenario identifier or scenario family. |
| `run` | Independent run index. |
| `algorithm` | Algorithm or baseline name. |
| `objective` | Weighted composite minimization objective. |
| `delay_mean_s` | Mean task completion delay. |
| `delay_p95_s` | 95th percentile task completion delay. |
| `energy_mean_j` | Mean device-side energy consumption. |
| `success_rate` | Fraction of tasks satisfying the service/reliability condition used by the decoder. |
| `violation_rate` | Fraction of tasks with deadline/SLA violation. |
| `violation_mean` | Mean normalized violation magnitude. |
| `reliability_mean` | Mean finite-retransmission success probability. |
| `link_failure_rate` | Fraction of selected offloaded links failing the reliability threshold. |
| `attempts_mean` | Mean number of transmission attempts under the finite-retransmission model. |
| `jain` | Jain fairness index of task utility. |
| `utility_p05` | 5th percentile service utility. |
| `utility_min` | Minimum service utility. |
| `utility_cv` | Coefficient of variation of service utility. |
| `offload_rate` | Fraction of tasks assigned to edge servers. |
| `runtime_s` | Wall-clock runtime in seconds on the reported CPU environment. |
| `evaluations` | Number of objective evaluations consumed by the optimizer. |

## Experiment-specific fields

| Field | Used in | Definition |
|---|---|---|
| `reference_objective` | `exp47_small_reference.csv` | Best observed high-budget or compared-run objective used as a small-scale reference. |
| `reference_gap_percent` | `exp47_small_reference.csv` | Percentage gap to the best observed reference. |
| `fe` | convergence traces | Objective-evaluation counter. |
| `additional_blockage_probability` | reliability stress | Extra blockage probability applied to the S4 channel model. |
| `w_fairness` | fairness trade-off | Objective weight assigned to the fairness-loss term. |
| `bandwidth_scale`, `cpu_scale` | resource scarcity | Multipliers applied to available wireless bandwidth and edge CPU. |
| `n_users`, `n_servers` | scalability | Scenario scale used in the synthetic MEC instance. |
| `parameter`, `value` | sensitivity | RFOTO-ABC parameter perturbed in one-factor sensitivity analysis. |
| `episode`, `slot`, `load_state`, `active_users` | dynamic experiment | Rolling dynamic-arrival state descriptors. |
| `assignment_changes` | dynamic experiment | Number of task assignments changed from the previous warm-start state. |
| `ood_case` | OOD robustness | Distribution-shift condition. |
| `p_raw`, `p_holm` | statistical tests | Raw and Holm-adjusted p-values. |
| `a12_rfoto_smaller` | statistical tests | Vargha--Delaney effect size; values above 0.5 favor lower RFOTO-ABC objective. |
| `gap_to_best_pct` | advanced comparison | Mean objective gap relative to the best algorithm in Table 4-18. |

## Dataset array conventions

See also:

- `datasets/processed/CODEBOOK.md` for Alibaba-derived workload profiles.
- `datasets/wireless_channel/generated_v1/CODEBOOK.md` for generated wireless-channel arrays.
- `supplement_material/README.md` for the SP-1 ... SP-49 supplementary data package.
