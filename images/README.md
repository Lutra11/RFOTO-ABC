# Manuscript figures

This directory contains the **14 figures of the revised manuscript** (Telecommunication Systems revision, 2026-12). Files under `pdf/` are the exact one-page vector assets referenced by the LaTeX source. Files under `png/` are matching GitHub previews.

| Manuscript figure | File base name | Source |
|---:|---|---|
| 1 | `Framework` | System model and RFOTO-ABC solution workflow |
| 2 | `Fig01_Workload_Mapping` | `exp422_workload_mapping_validation.csv` |
| 3 | `Fig02_Main_Comparison` | `exp48_main_comparison.csv` |
| 4 | `Fig03_Advanced_Comparison_a_Replaced` | `exp423_advanced_algorithm_*` |
| 5 | `Fig04_Matched_Initialization` | `exp415_sensitivity20.csv` (matched-budget traces) |
| 6 | `Fig05_Ablation_Single_Panel` | `exp414_ablation.csv` |
| 7 | `Fig06_Controlled_Ablation` | revision controlled contrasts (Table 9) |
| 8 | `Fig07_Parameter_Sensitivity` | `exp415b_sensitivity20.csv` |
| 9 | `Fig08_Prespecified_Temperature` | Table 11 frozen numbers |
| 10 | `Fig09_Resource_Scarcity` | `exp412b_resource_scarcity20.csv` |
| 11 | `Fig10_Scenario_Transfer` | `exp417b_ood20.csv` |
| 12 | `Fig11_Prespecified_Configurations` | Table 13 frozen numbers |
| 13 | `Fig12_Scalability` | `exp413_scalability.csv` |
| 14 | `Fig13_Dynamic_Warm_Start` | `exp507_r2c4_rolling20.csv` + `exp507b_r2c4_rolling20_supp.csv` |

The figure filename retains the historical experimental number, while the manuscript number runs one ahead (the framework became Figure 1).

Figures 8, 9, and 12 aggregate frozen table numbers where per-run CSVs were never stored; their per-figure plotting data are released in `../supplement_material/` (see its README). Figure 14 summarizes three independent episodes; its 150 correlated slots are not treated as 150 independent replicates.
