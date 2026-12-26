# Experiment code mapping

This folder stores all reproducibility scripts for the RFOTO-ABC experiments.
The numbered scripts mirror the manuscript/table numbering, while the full
suite scripts can regenerate larger groups of outputs.

| Entry | Description |
|---|---|
| `4-7_small_reference.py` ... `4-18_statistics.py` | Numbered main-experiment entry points corresponding to manuscript Sections 4.7--4.18. |
| `4-19_s2s4_failure_diagnosis.py` ... `4-23_advanced_algorithm_comparison.py` | Numbered diagnostic/supplementary entry points. |
| `run_single_experiment.py` | Shared dispatcher for the numbered entry points. |
| `run_experiments.py` | Full evidence suite corresponding to Sections 4.7--4.18: small-scale reference, main comparison, convergence, reliability stress, fairness trade-off, resource scarcity, scalability, ablation, sensitivity, dynamic warm-start, OOD robustness, and statistical tests. |
| `enhanced_diagnostic_experiments.py` | Supplemental diagnostics: S2/S4 boundary cases, RFOTO-ABC-D ablation anomaly, dynamic warm-start budget/perturbation checks, and Alibaba workload mapping validation. |
| `run_advanced_algorithm_comparison.py` | Advanced multi-algorithm comparison for Table 4-18 and Fig. 4-17. It evaluates RFOTO-ABC against Standard-ABC, GA, PSO, DE, Gbest-ABC, MeABC, JADE, LSHADE-lite, CMAES-lite, and GWO under the same RFOTO scenario builder, decoder, objective, and evaluation budget. |
| `analyze_and_plot.py` | Converts raw experiment files into manuscript tables and publication-ready figures. |
| `preprocess_alibaba.py` | Builds compact Alibaba workload profiles from `batch_task.tar.gz`, `machine_meta.tar.gz`, and `machine_usage.tar.gz`. |
| `data_process/generate_wireless_dataset.py` | Generates the 3GPP-inspired Rayleigh/Rician wireless-channel dataset used by the scenarios. |
| `generate_thesis_documents.py` | Generates Chinese thesis Chapter 3 and Chapter 4 Word documents from experiment results. |
| `generate_sci_experimental_sections.py` | Generates SCI-style experimental-result and supplementary Word documents. |
| `translate_sci_docs_to_chinese.py` | Produces Chinese versions of the SCI-style Word documents. |
| `update_diagnostic_word_docs.py` | Appends the enhanced diagnostic experiments to the four thesis/manuscript Word documents. |
| `render_pdf_contact_sheets.py` | Renders Word-exported PDFs into page images/contact sheets for visual QA. |
| `check_package.py` | Validates the source/data/figure package layout before archiving or submission. |
| `refresh_manifest.py` | Rebuilds `datas/manifest/MANIFEST.*` and SHA-256 checksum files. |

For a detailed table-to-script map, see [`EXPERIMENT_INDEX.md`](EXPERIMENT_INDEX.md).

## Unified experimental parameters

| Parameter | Setting |
|---|---:|
| Main scenarios | S1--S6 |
| Small reference scenario | S0 |
| Main comparison runs | 30 per scenario |
| Main comparison budget | 500 function evaluations for S1--S3; 375 for S4--S6 |
| Reliability stress runs | 15 per blockage level |
| Fairness trade-off runs | 15 per weight setting |
| Resource scarcity runs | 8 per bandwidth/CPU scale pair |
| Scalability runs | 10 per scale setting |
| Ablation runs | 20 on S4 |
| Sensitivity runs | 6 per parameter setting |
| Dynamic warm-start | 3 episodes × 50 slots in the original experiment |
| Enhanced dynamic diagnosis | 2 episodes × 14 slots × 2 perturbation regimes × 3 budgets |
| Advanced algorithm comparison | 8 runs × 6 scenarios × 11 algorithms, 320 evaluations per run |
| Default RFOTO-ABC population | 14 |
| Default objective weights | `(0.25, 0.15, 0.20, 0.25, 0.15)` for latency, energy, reliability risk, SLA violation, and fairness loss |

## Reproduction

From the repository root:

```bash
python experiments/check_package.py
python experiments/preprocess_alibaba.py
python experiments/data_process/generate_wireless_dataset.py
python experiments/run_experiments.py
python experiments/analyze_and_plot.py
python experiments/enhanced_diagnostic_experiments.py
python experiments/run_advanced_algorithm_comparison.py --runs 8 --budget 320
```

The generated files are written to `process/results`, `process/tables`, and
`process/figures` when scripts are run from this package. The curated outputs
already included in this `git-content` package are stored in `datas/` and
`images/`.
