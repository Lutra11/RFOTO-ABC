<div align="center">

# RFOTO-ABC

**Reliability- and Fairness-Aware Task Offloading and Resource Allocation with Artificial Bee Colony Optimization**

</div>

RFOTO-ABC jointly optimizes execution locations, bandwidth shares, and CPU shares in mobile edge computing, combining finite-retransmission reliability, deadline penalties, terminal energy, and service-utility fairness.

This repository contains the **reproducible code, raw per-run data, supplementary material, and all 14 figures** for the revised manuscript (Telecommunication Systems major revision, December 2026).

![Framework](images/png/Framework.png)

## Results at a glance

![Main comparison](images/png/Fig02_Main_Comparison.png)

Across six workload scenarios (S1–S6, 20 paired runs each), RFOTO-ABC achieves the best mean objective in **all six scenarios** against 11 optimizers, with a **97.9% paired win rate** (705/720) and Holm-corrected significance versus every baseline.

![Advanced comparison](images/png/Fig03_Advanced_Comparison_a_Replaced.png)

Against advanced metaheuristics (JADE, LSHADE-lite, CMAES-lite, GWO, Gbest-ABC, MeABC, DE, GA, PSO), RFOTO-ABC keeps the top Friedman rank under identical budgets and matched initializations.

![Parameter sensitivity](images/png/Fig07_Parameter_Sensitivity.png)

![Dynamic warm start](images/png/Fig13_Dynamic_Warm_Start.png)

## Repository structure

```
algorithm/            RFOTO-ABC, baselines, decoder, and model
experiments/          Numbered entry points + revision campaign code (20-run, matched)
datas/raw_results/    Frozen per-run CSVs for every experiment
supplement_material/ SP-1 … SP-49: complete supplementary data package
images/               14 manuscript figures (pdf + png)
datasets/             Alibaba workload + wireless channel setup guide
tools/                Validation, replay, table export, figure regeneration
docs/                 Manuscript alignment and reporting boundaries
```

## Quick start

```bash
pip install -r requirements.txt
python experiments/run_single_experiment.py 4-8   # main comparison, S1-S6
```

- **Per-figure plotting data**: `supplement_material/` (SP-1 … SP-49, see its README)
- **Reproduction protocol**: [REPRODUCIBILITY.md](REPRODUCIBILITY.md)
- **Data dictionary**: [datas/DATA_DICTIONARY.md](datas/DATA_DICTIONARY.md)
- **Package validation**: `python tools/validate_release.py`

## Reproducibility boundaries

- Alibaba Cluster Trace v2018 supplies workload profiles; wireless channels are 3GPP-inspired simulations, not measured MEC traces.
- Revision campaigns use 20 paired runs at 320/1000-FE budgets; historical experiments used 8–15 runs at 500 FE. Overlapping summaries do not create additional independent experiments.
- Tables 7/9/11/13 (new-instance campaigns) are published as frozen table numbers; their per-run CSVs were never stored (see `supplement_material/README.md`).
- Several baselines are documented project adapters, not certified reproductions of their original authors' implementations.
- Funding, competing interests, and author contributions remain author-confirmation items.

## Citation and license

Code is released under the **MIT License** ([LICENSE](LICENSE)); see [CITATION.cff](CITATION.cff) for citation metadata and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for dataset terms.
