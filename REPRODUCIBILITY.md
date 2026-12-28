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
| Package validation | Check required files and artifact counts. | `python experiments/common/check_package.py` |
| Rebuild figures/tables | Regenerate manuscript tables and figures from raw result CSV/JSON files. | `python experiments/E4_tables_figures.py` |
| Rerun core experiments | Recompute Sections 4.7--4.18. | `python experiments/E1_main_suite.py` |
| Rerun enhanced diagnostics | Recompute S2/S4, ablation-anomaly, warm-start, and Alibaba-mapping diagnostics. | `python experiments/E2_enhanced_diagnostics.py` |
| Rerun advanced comparison | Recompute Table 4-18 and Fig. 4-17. | `python experiments/E3_advanced_comparison.py --runs 8 --budget 320` |

Single experiments map to the numbered E-files; e.g. the ablation block of
E1 covers Section 4.14, and the revision campaigns each have a CLI selector:

```bash
python experiments/E5_revision_campaigns.py r1c1-ladder --smoke
```

## 3. Data regeneration

Alibaba preprocessing uses only:

- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/batch_task.tar.gz`
- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/machine_meta.tar.gz`
- `datasets/compute_workload/alibaba_cluster_trace_v2018/raw/machine_usage.tar.gz`

Regenerate compact workload profiles:

```bash
python experiments/data/preprocess_alibaba.py
```

Regenerate wireless data:

```bash
python experiments/data/generate_wireless_dataset.py
```

Alibaba traces provide compute-load heterogeneity only. Wireless topology,
large-scale loss, small-scale fading, blockage, and finite-retransmission
success probabilities are simulated from the documented 3GPP/Rayleigh/Rician
generator.

## 4. Expected outputs

Recomputed raw results are written to `process/results/` by the main scripts.
Curated manuscript artifacts packaged for release are stored in:

- `datas/raw_results/` -- `RAW_DATA1.csv` ... `RAW_DATA39.csv` (file map in `datas/raw_results/README.md`)
- `datas/raw_tables/`
- `supplement_material/` (SP-1 ... SP-49)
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
