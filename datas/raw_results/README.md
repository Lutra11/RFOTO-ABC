# RAW_DATA frozen per-run CSVs

39 frozen result files: the per-run raw data behind every figure and table in
the manuscript. Naming is sequential, `RAW_DATA1.csv` ... `RAW_DATA39.csv`,
ordered by experimental chain:

- `RAW_DATA1 ... RAW_DATA16` -- September main chain (Sec. 4.7-4.18, `E1_main_suite.py`)
- `RAW_DATA17 ... RAW_DATA21` -- September diagnostics (Sec. 4.19-4.22, `E2_enhanced_diagnostics.py`)
- `RAW_DATA22 ... RAW_DATA27` -- September advanced-metaheuristic comparison (Sec. 4.23, `E3_advanced_comparison.py`)
- `RAW_DATA28 ... RAW_DATA39` -- December revision campaigns (`E5`-`E10`)

## File map

| File | Origin (experiment id) | Produced by | Content |
|---|---|---|---|
| RAW_DATA1.csv | exp47_small_reference | `E1_main_suite.py` | Sec. 4.7 small-scale reference: per-run objective and gap-to-reference for all algorithms. |
| RAW_DATA2.csv | exp48_main_comparison | `E1_main_suite.py` | Sec. 4.8 unified-budget main comparison: per-run metrics, 11 algorithms x 6 scenarios (Fig. 3). |
| RAW_DATA3.csv | exp49_convergence | `E1_main_suite.py` | Sec. 4.9 convergence behavior: best-so-far objective per iteration and algorithm. |
| RAW_DATA4.csv | exp410_reliability_stress | `E1_main_suite.py` | Sec. 4.10 reliability stress: deadline-density scaling. |
| RAW_DATA5.csv | exp411_fairness_tradeoff | `E1_main_suite.py` | Sec. 4.11 fairness-efficiency trade-off points. |
| RAW_DATA6.csv | exp412_resource_scarcity | `E1_main_suite.py` | Sec. 4.12 resource-scarcity grid (compute x bandwidth), 8-run version. |
| RAW_DATA7.csv | exp412b_resource_scarcity20 | `E8_replication20.py` | Sec. 4.12 resource-scarcity grid extended to 20 runs (revision; Fig. 10). |
| RAW_DATA8.csv | exp413_scalability | `E1_main_suite.py` | Sec. 4.13 scalability: objective and runtime by task count (Fig. 13). |
| RAW_DATA9.csv | exp414_ablation | `E1_main_suite.py` | Sec. 4.14 component ablation (Fig. 6). |
| RAW_DATA10.csv | exp415_sensitivity | `E1_main_suite.py` | Sec. 4.15 parameter-sensitivity sweep, 8-run version. |
| RAW_DATA11.csv | exp415b_sensitivity20 | `E8_replication20.py` | Sec. 4.15 parameter-sensitivity sweep, 20-run version (revision; Fig. 8). |
| RAW_DATA12.csv | exp416_dynamic | `E1_main_suite.py` | Sec. 4.16 dynamic warm-start experiment. |
| RAW_DATA13.csv | exp417_ood | `E1_main_suite.py` | Sec. 4.17 out-of-distribution robustness, 8-run version. |
| RAW_DATA14.csv | exp417b_ood20 | `E8_replication20.py` | Sec. 4.17 out-of-distribution robustness, 20-run version (revision; Fig. 11). |
| RAW_DATA15.csv | exp418_pairwise | `E1_main_suite.py` | Sec. 4.18 pairwise Wilcoxon signed-rank test results. |
| RAW_DATA16.csv | exp418_ranks | `E1_main_suite.py` | Sec. 4.18 mean ranks across scenarios. |
| RAW_DATA17.csv | exp419_s2s4_failure_diagnosis | `E2_enhanced_diagnostics.py` | Sec. 4.19 diagnostics: S2/S4 failure-case analysis. |
| RAW_DATA18.csv | exp420_ablation_anomaly_diagnosis | `E2_enhanced_diagnostics.py` | Sec. 4.20 diagnostics: ablation anomaly analysis. |
| RAW_DATA19.csv | exp420_ablation_resource_skew_raw | `E2_enhanced_diagnostics.py` | Sec. 4.20 diagnostics: resource-skew raw per-run data. |
| RAW_DATA20.csv | exp421_dynamic_budget_diagnosis | `E2_enhanced_diagnostics.py` | Sec. 4.21 diagnostics: dynamic budget diagnosis. |
| RAW_DATA21.csv | exp422_workload_mapping_validation | `E2_enhanced_diagnostics.py` | Sec. 4.22 diagnostics: workload-mapping validation (Fig. 2 CDF/boxplot source). |
| RAW_DATA22.csv | exp423_advanced_algorithm_comparison | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: per-run objectives (Fig. 4). |
| RAW_DATA23.csv | exp423_advanced_algorithm_trace | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: convergence traces. |
| RAW_DATA24.csv | exp423_advanced_algorithm_summary | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: per-scenario mean+SD summary. |
| RAW_DATA25.csv | exp423_advanced_algorithm_ranks | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: mean ranks. |
| RAW_DATA26.csv | exp423_advanced_algorithm_pairwise | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: pairwise tests. |
| RAW_DATA27.csv | exp423_advanced_algorithm_scenario_objectives | `E3_advanced_comparison.py` | Sec. 4.23 advanced-metaheuristic comparison: scenario-objective pivot. |
| RAW_DATA28.csv | exp501_r1c1_component_ladder | `E5_revision_campaigns.py` | Revision r1c1: additive component ladder plus budget-matched strong baselines. |
| RAW_DATA29.csv | exp502_r1c1_budget_matched | `E5_revision_campaigns.py` | Revision r1c1: budget-matched comparison across six scenarios. |
| RAW_DATA30.csv | exp503_r1c3_weight_sensitivity | `E5_revision_campaigns.py` | Revision r1c3: objective-weight perturbation and ranking stability. |
| RAW_DATA31.csv | exp504_r3c4_temperature_ext | `E5_revision_campaigns.py` | Revision r3c4: theta sweep beyond 1.6 and shared-decoder re-comparison (Fig. 8). |
| RAW_DATA32.csv | exp505_r2c5_heterogeneity | `E5_revision_campaigns.py` | Revision r2c5: explicit server CPU-capacity heterogeneity levels. |
| RAW_DATA33.csv | exp506_r1c2_boundary_scan | `E5_revision_campaigns.py` | Revision r1c2: deadline-density x FE-budget x user-scale boundary scan. |
| RAW_DATA34.csv | exp507_r2c4_rolling20 | `E5_revision_campaigns.py` | Revision r2c4: rolling experiment, 20 episodes with warm-start failure accounting (Fig. 14). |
| RAW_DATA35.csv | exp507b_r2c4_rolling20_supp | `E6_rolling_supplement.py` | Revision r2c4 supplement: per-episode rolling detail used by the Fig. 14 load-split panel. |
| RAW_DATA36.csv | exp509_r1c1_sra_e_abco | `E5_revision_campaigns.py` | Revision r1c1: SRA-E-ABCO baseline runs. |
| RAW_DATA37.csv | exp510_r1c4_statistics | `E10_revision_statistics.py` | Revision r1c4: effect-size statistics (Wilcoxon, Cliff's delta, bootstrap CI, MDE). |
| RAW_DATA38.csv | exp511_r2c3_queue_interference | `E7_queue_interference.py` | Revision r2c3: queue-delay interference experiment. |
| RAW_DATA39.csv | exp513_r1c2_warm_all_scenes | `E9_warm_all_scenes.py` | Revision r1c2: warm-start runs across all six scenarios. |

## Renaming note

The frozen files were previously stored under experiment-internal names
(`exp47_*.csv` ... `exp513_*.csv`); they were renamed to `RAW_DATA<n>.csv` for
release without any content change. The mapping table above keeps the original
experiment ids. Run-log evidence files in `supplement_material/` (SP-48, SP-49)
and the docstrings of `E1`/`E2` still quote the original names -- they are
verbatim records of the freeze-time runs, so they were left untouched.

## Reproducing

- Run the numbered experiment files in `experiments/` (see
  `experiments/EXPERIMENT_INDEX.md` for the manuscript-item map).
- `E3`-`E10` write directly back to these `RAW_DATA*.csv` names; they are the
  original producers of the frozen files.
- `E1`/`E2` write to the gitignored `process/results/` directory with
  experiment-internal names (e.g. `exp47_small_reference.csv`); the frozen
  copies here were produced at revision-freeze time. Use the table above to map
  a `RAW_DATA<n>` file to its experiment.
- The optional JSON/log files that appear next to these CSVs after a re-run
  (run metadata, campaign metadata, audit) are local artifacts (gitignored),
  not part of the repository.
