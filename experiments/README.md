# Experiments

Eighteen numbered experiment files, plus three shared folders:

| Folder / file | What it is |
|---|---|
| `E1.py`-style numbered files | One experiment each, sequential numbering, runnable top to bottom |
| `common/` | Reusable helpers: saving results (`save.py`), frozen statistics definitions (`stats.py`), package validation (`check_package.py`) |
| `config/` | Shared configuration: frozen seed bases, scenario labels, budget rules (`settings.py`) |
| `data/` | Dataset preprocessing: Alibaba trace profiles and wireless-channel dataset generation |

## Main experiments (September chain, frozen)

| File | Experiment | Output |
|---|---|---|
| `E1_main_suite.py` | Sections 4.7-4.18 evidence suite: small reference (exp47), main comparison + convergence (exp48/49), reliability stress, fairness trade-off, resource scarcity, scalability, ablation, sensitivity, dynamic warm-start, OOD, statistics (exp410-418) | `process/results/` (gitignored working dir; frozen copies in `datas/raw_results/`) |
| `E2_enhanced_diagnostics.py` | S2/S4 boundary diagnosis, ablation anomaly, dynamic warm-start budget checks, Alibaba workload mapping validation (exp419-422) | `process/results/` |
| `E3_advanced_comparison.py` | Advanced metaheuristic comparison vs Gbest-ABC, MeABC, JADE, LSHADE-lite, CMAES-lite, GWO (exp423) | `datas/raw_results/exp423_*.csv` |
| `E4_tables_figures.py` | Rebuild all manuscript tables and figures from raw result CSVs (no re-run) | `process/tables/`, `process/figures/` |

## Revision campaigns (December chain, frozen)

| File | Experiment | Output |
|---|---|---|
| `E5_revision_campaigns.py` | Eight revision campaigns: component ladder, budget-matched baselines, SRA-E-ABCO, weight sensitivity, theta sweep, CPU heterogeneity, boundary scan, rolling 20-episode (exp501-507) | `datas/raw_results/exp50x_*.csv` |
| `E6_rolling_supplement.py` | Rolling 20-episode supplement: Max-gain + alt-seed Cold-RFOTO (exp507b) | `exp507b_*.csv` |
| `E7_queue_interference.py` | Queue-delay and interference scaling campaign (exp511) | `exp511_*.csv` |
| `E8_replication20.py` | 20-run replication of main comparison/convergence/ablation/sensitivity/OOD (exp412b/415b/417b) | `exp4xx_*.csv` |
| `E9_warm_all_scenes.py` | Warm-start across all six scenarios (exp513) | `exp513_*.csv` |
| `E10_revision_statistics.py` | R1C4 paired statistics: Cliff's delta, rank-biserial, bootstrap CIs, Wilcoxon+Holm, MDE (exp510) | `exp510_*.csv` |
| `E11_revision_tables.py` | Rebuild revision tables from frozen raw CSVs (no re-run) | `process/revision_tables/ (gitignored)` |

## Figure redraw scripts (read frozen CSVs; no re-run)

| File | Figure | Reads |
|---|---|---|
| `E12_fig02_main.py` | Fig. 2 main comparison (Max-gain label) | `exp48_main_comparison.csv` |
| `E13_fig03_advanced.py` | Fig. 3 advanced comparison (DE-RK naming) | `exp423_*.csv` |
| `E14_fig07_sens.py` | Fig. 7 parameter sensitivity | `exp415b_sensitivity20.csv` |
| `E15_fig09_fig10.py` | Fig. 9 temperature + Fig. 10 resource scarcity | `tab11 / exp412b` |
| `E16_fig13_rolling.py` | Fig. 13 dynamic warm start | `exp507_r2c4_rolling20.csv` |
| `E17_fig13c_load_split.py` | Fig. 13(c) load-state split | `exp507_r2c4_rolling20.csv` |
| `E18_export_figure_data.py` | All Fig1-Fig14 plotting data CSVs | frozen tables + raw CSVs |

## Data preprocessing

| File | Purpose |
|---|---|
| `data/preprocess_alibaba.py` | Build compact Alibaba workload profiles from the official tars |
| `data/generate_wireless_dataset.py` | Generate the 3GPP-inspired Rayleigh/Rician channel dataset |

## Reproduction

```bash
# frozen raw results are already in datas/raw_results/ -- table/figure
# regeneration needs NO re-run:
python experiments/E4_tables_figures.py        # September tables+figures
python experiments/E11_revision_tables.py      # revision tables (LaTeX)
python experiments/E18_export_figure_data.py  # Fig1-14 plotting CSVs

# full re-runs (expensive; overwrite the frozen CSVs in place):
python experiments/E1_main_suite.py            # ~days on a laptop
python experiments/E5_revision_campaigns.py r1c1-ladder --smoke   # smoke first
python experiments/E3_advanced_comparison.py --runs 8 --budget 320
```

Two engine lines are frozen (see `config/settings.py`): `algorithm/rfoto_core_v1.py` (September chain, imported by E1/E2) and `algorithm/rfoto_core.py` (v2, used by E3 and all December campaigns). Re-runs match the frozen CSVs bit-for-bit only on the matching engine line and seed base.

## Run smoke checks

```bash
python experiments/common/check_package.py     # validates package layout
python experiments/E5_revision_campaigns.py r1c1-ladder --smoke
```
