# Reproducibility guide

This package is organized as a self-contained research artifact for the
RFOTO-ABC manuscript. It contains the algorithm implementation, input datasets,
raw result files, curated tables, and publication figures.

## 1. Environment

Use either `pip`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

or `conda`:

```bash
conda env create -f environment.yml
conda activate rfoto-abc
```

The experiments were designed for CPU execution. A GPU is not required.

## 2. Reproduction tiers

| Tier | Purpose | Command |
|---|---|---|
| Curated-data inspection | Use already packaged tables, raw CSVs, and figures. | No computation required. |
| Package validation | Check required files and artifact counts. | `python experiments/check_package.py` |
| Rebuild manifest | Refresh file list, sizes, and optional SHA-256 checksums. | `python experiments/refresh_manifest.py --hash` |
| Rebuild figures/tables | Regenerate manuscript tables and figures from raw result CSV/JSON files. | `python experiments/analyze_and_plot.py` |
| Rerun core experiments | Recompute Sections 4.7--4.18. | `python experiments/run_experiments.py` |
| Rerun enhanced diagnostics | Recompute S2/S4, ablation-anomaly, warm-start, and Alibaba-mapping diagnostics. | `python experiments/enhanced_diagnostic_experiments.py` |
| Rerun advanced comparison | Recompute Table 4-18 and Fig. 4-17. | `python experiments/run_advanced_algorithm_comparison.py --runs 8 --budget 320` |

For a single experiment, use the numbered entry points or:

```bash
python experiments/run_single_experiment.py 4-14
```

## 3. Data regeneration

Alibaba preprocessing uses only:

- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/batch_task.tar.gz`
- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/machine_meta.tar.gz`
- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/machine_usage.tar.gz`

Regenerate compact workload profiles:

```bash
python experiments/preprocess_alibaba.py
```

Regenerate wireless data:

```bash
python experiments/data_process/generate_wireless_dataset.py
```

Alibaba traces provide compute-load heterogeneity only. Wireless topology,
large-scale loss, small-scale fading, blockage, and finite-retransmission
success probabilities are simulated from the documented 3GPP/Rayleigh/Rician
generator.

## 4. Expected outputs

Recomputed raw results are written to `process/results/` by the main scripts.
Curated manuscript artifacts packaged for release are stored in:

- `datas/raw_results/`
- `datas/raw_tables/`
- `datas/result_workbooks/`
- `datas/4-1.xlsx` ... `datas/4-18.xlsx`
- `images/png/`
- `images/pdf/`

The publication figure text is English. Chinese manuscript captions and Word
documents are maintained outside this Git-style package.

## 5. Validity and reporting boundary

The package supports claims about RFOTO-ABC under Alibaba-workload-assisted
MEC simulation with generated 3GPP-inspired wireless channels. It should not be
reported as a measured real-world wireless MEC trace. Boundary cases, including
S2/S4 rule-baseline advantages and the RFOTO-ABC-D ablation anomaly, are
included intentionally to avoid selective reporting.
