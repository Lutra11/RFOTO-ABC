#!/usr/bin/env python3
"""Build the RFOTO-ABC git-content package.

The target layout follows the SHDMS-ABC reference package:

    git-content/
    ├── algorithm/
    ├── datas/
    ├── datasets/
    ├── experiments/
    ├── images/
    ├── .gitignore
    ├── LICENSE
    ├── README.md
    └── requirements.txt

The script is intentionally non-destructive: it creates/updates files in
``C:\\RFOTO-ABC\\git-content`` but does not delete unrelated existing files.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "git-content"

SOURCE_CODE = ROOT / "code"
SOURCE_DATASETS = ROOT / "datasets"
SOURCE_RESULTS = ROOT / "process" / "results"
SOURCE_TABLES = ROOT / "process" / "tables"
SOURCE_FIG_PNG = ROOT / "process" / "figures" / "png"
SOURCE_FIG_PDF = ROOT / "process" / "figures" / "pdf"


def ensure_dirs() -> None:
    for rel in [
        "algorithm",
        "datas",
        "datas/raw_results",
        "datas/raw_tables",
        "datas/result_workbooks",
        "datas/manifest",
        "datasets",
        "experiments",
        "experiments/data_process",
        "images",
        "images/png",
        "images/pdf",
        "images/supplement",
    ]:
        (TARGET / rel).mkdir(parents=True, exist_ok=True)


def ignore_patterns(_dir: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    for name in names:
        lower = name.lower()
        if lower == "__pycache__" or lower.endswith(".pyc") or lower.endswith(".pyo"):
            ignored.add(name)
        if lower in {".ds_store", "thumbs.db"}:
            ignored.add(name)
        if lower.startswith("~$"):
            ignored.add(name)
    return ignored


def copy_file(src: Path, dst: Path) -> None:
    if not src.exists():
        raise FileNotFoundError(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree_contents(src: Path, dst: Path) -> None:
    if not src.exists():
        raise FileNotFoundError(src)
    dst.mkdir(parents=True, exist_ok=True)
    for child in src.iterdir():
        if child.name in ignore_patterns(str(src), [child.name]):
            continue
        target_child = dst / child.name
        if child.is_dir():
            shutil.copytree(child, target_child, dirs_exist_ok=True, ignore=ignore_patterns)
        else:
            copy_file(child, target_child)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def table_numbered_xlsx_name(csv_path: Path) -> str:
    match = re.search(r"表4-(\d+)", csv_path.stem)
    if match:
        return f"4-{int(match.group(1))}.xlsx"
    safe = re.sub(r"[^\w\-.]+", "_", csv_path.stem, flags=re.UNICODE).strip("_")
    return f"{safe}.xlsx"


def csv_to_xlsx(csv_path: Path, xlsx_path: Path) -> None:
    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Sheet1", index=False)


def build_datas() -> None:
    for path in sorted(SOURCE_RESULTS.glob("*")):
        if path.is_file():
            copy_file(path, TARGET / "datas" / "raw_results" / path.name)
            if path.suffix.lower() == ".csv":
                csv_to_xlsx(path, TARGET / "datas" / "result_workbooks" / f"{path.stem}.xlsx")

    for path in sorted(SOURCE_TABLES.glob("*.csv")):
        copy_file(path, TARGET / "datas" / "raw_tables" / path.name)
        csv_to_xlsx(path, TARGET / "datas" / table_numbered_xlsx_name(path))

    write_text(
        TARGET / "datas" / "README.md",
        """
# RFOTO-ABC result data

This folder follows the SHDMS-ABC `datas/` convention and stores manuscript-ready
experimental data.

## Folder contents

| Path | Contents |
|---|---|
| `4-1.xlsx` ... `4-17.xlsx` | Curated single-sheet tables corresponding to the manuscript experiments. |
| `raw_tables/` | Original CSV versions of the curated manuscript tables. |
| `raw_results/` | Raw experiment CSV/JSON outputs, including main comparison, convergence, reliability stress, scalability, ablation, sensitivity, dynamic, OOD, statistical, and enhanced diagnostic experiments. |
| `result_workbooks/` | Excel conversions of all raw CSV result files. |

All Excel workbooks contain a single worksheet named `Sheet1`.
        """,
    )


def build_code() -> None:
    copy_file(SOURCE_CODE / "rfoto_core.py", TARGET / "algorithm" / "rfoto_core.py")
    write_text(
        TARGET / "algorithm" / "__init__.py",
        """
\"\"\"RFOTO-ABC algorithm package.\"\"\"

from .rfoto_core import AlgorithmConfig, Candidate, build_scenario, run_rfoto_abc

__all__ = ["AlgorithmConfig", "Candidate", "build_scenario", "run_rfoto_abc"]
        """,
    )

    # Keep the original development scripts together in experiments/.  The
    # experiment scripts import `rfoto_core.py` from their own directory, so the
    # core file is mirrored here for command-line reproducibility.
    for path in sorted(SOURCE_CODE.glob("*.py")):
        copy_file(path, TARGET / "experiments" / path.name)

    method_doc = ROOT / "RFOTO-ABC_方法论与实验设计.md"
    if method_doc.exists():
        copy_file(method_doc, TARGET / "experiments" / method_doc.name)

    wireless_tools = SOURCE_DATASETS / "wireless_channel" / "tools"
    if wireless_tools.exists():
        for path in sorted(wireless_tools.glob("*.py")):
            copy_file(path, TARGET / "experiments" / "data_process" / path.name)

    write_text(
        TARGET / "experiments" / "README.md",
        """
# Experiment Code Mapping

| Entry | Description |
|---|---|
| `run_experiments.py` | Full evidence suite corresponding to Sections 4.7--4.18: small-scale reference, main comparison, convergence, reliability stress, fairness trade-off, resource scarcity, scalability, ablation, sensitivity, dynamic warm-start, OOD robustness, and statistical tests. |
| `enhanced_diagnostic_experiments.py` | Supplemental diagnostics: S2/S4 boundary cases, RFOTO-ABC-D ablation anomaly, dynamic warm-start budget/perturbation checks, and Alibaba workload mapping validation. |
| `analyze_and_plot.py` | Converts raw experiment files into manuscript tables and publication-ready figures. |
| `preprocess_alibaba.py` | Builds compact Alibaba workload profiles from `batch_task.tar.gz`, `machine_meta.tar.gz`, and `machine_usage.tar.gz`. |
| `data_process/generate_wireless_dataset.py` | Generates the 3GPP-inspired Rayleigh/Rician wireless-channel dataset used by the scenarios. |
| `generate_thesis_documents.py` | Generates Chinese thesis Chapter 3 and Chapter 4 Word documents from experiment results. |
| `generate_sci_experimental_sections.py` | Generates SCI-style experimental-result and supplementary Word documents. |
| `translate_sci_docs_to_chinese.py` | Produces Chinese versions of the SCI-style Word documents. |
| `update_diagnostic_word_docs.py` | Appends the enhanced diagnostic experiments to the four thesis/manuscript Word documents. |
| `render_pdf_contact_sheets.py` | Renders Word-exported PDFs into page images/contact sheets for visual QA. |

# Unified Experimental Parameters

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
| Default RFOTO-ABC population | 14 |
| Default objective weights | `(0.25, 0.15, 0.20, 0.25, 0.15)` for latency, energy, reliability risk, SLA violation, and fairness loss |

# Reproduction

From the repository root:

```bash
python experiments/preprocess_alibaba.py
python experiments/data_process/generate_wireless_dataset.py
python experiments/run_experiments.py
python experiments/analyze_and_plot.py
python experiments/enhanced_diagnostic_experiments.py
```

The generated files are written to `process/results`, `process/tables`, and
`process/figures` when scripts are run from this package. The curated outputs
already included in this `git-content` package are stored in `datas/` and
`images/`.
        """,
    )


def build_datasets() -> None:
    copy_tree_contents(SOURCE_DATASETS, TARGET / "datasets")
    write_text(
        TARGET / "datasets" / "DATASET.md",
        """
# RFOTO-ABC datasets

This folder contains the datasets used by the RFOTO-ABC experiments.

## Dataset components

| Path | Role |
|---|---|
| `compute_workload/alibaba_cluster_trace_v2018/raw/batch_task.tar.gz` | Alibaba Cluster Trace v2018 batch-task archive used to derive compute demand. |
| `compute_workload/alibaba_cluster_trace_v2018/raw/machine_meta.tar.gz` | Alibaba machine metadata archive used to derive machine heterogeneity. |
| `compute_workload/alibaba_cluster_trace_v2018/raw/machine_usage.tar.gz` | Alibaba machine usage archive used to derive background CPU utilization and queue delay. |
| `processed/alibaba_workload_profiles.npz` | Compact processed workload profile used by the scenario builder. |
| `processed/alibaba_workload_profiles.json` | Processing metadata and limitations. |
| `wireless_channel/3gpp_tr_38_901/spec/tr_138901v190200p.pdf` | Local 3GPP TR 38.901 reference copy used to document the channel model. |
| `wireless_channel/generated_v1/static/*.npz` | Static S0--S6 wireless-channel snapshots. |
| `wireless_channel/generated_v1/dynamic/s6_dynamic.npz` | Dynamic wireless-channel sequence for the S6 rolling experiments. |
| `wireless_channel/generated_v1/scenario_summary.csv` | Scenario-level summary of generated wireless data. |
| `wireless_channel/tools/*.py` | Wireless dataset generation utilities. |

## Important interpretation boundary

Alibaba Cluster Trace v2018 provides data-center workload heterogeneity, not
mobile-edge radio measurements. In RFOTO-ABC, Alibaba-derived data are used for
compute-cycle demand, machine capacity profiles, and background CPU-utilization
heterogeneity. Wireless channels are independently generated using a
3GPP-inspired model with Rayleigh/Rician fading. Task input sizes, deadlines,
priorities, and reliability requirements are conditionally generated by the
scenario builder.

Therefore, the experiments should be described as **Alibaba-workload-assisted
communication--computation simulation**, not as an end-to-end real MEC trace.
        """,
    )


def build_images() -> None:
    for path in sorted(SOURCE_FIG_PNG.glob("*.png")):
        copy_file(path, TARGET / "images" / "png" / path.name)
    for path in sorted(SOURCE_FIG_PDF.glob("*.pdf")):
        copy_file(path, TARGET / "images" / "pdf" / path.name)
    write_text(
        TARGET / "images" / "README.md",
        """
# RFOTO-ABC figures

| Folder | Contents |
|---|---|
| `png/` | Raster previews for GitHub, Word manuscripts, and quick inspection. |
| `pdf/` | Vector versions suitable for LaTeX/Springer manuscript preparation. |
| `supplement/` | Reserved for supplementary-only visual material if separated later. |

Figure text is in English to match publication practice. Chinese captions are
handled in the Word manuscript files outside this Git-style package.
        """,
    )


def main_metrics() -> dict[str, str]:
    out: dict[str, str] = {}
    main_path = SOURCE_RESULTS / "exp48_main_comparison.csv"
    if main_path.exists():
        df = pd.read_csv(main_path)
        rfoto = df[df["algorithm"] == "RFOTO-ABC"].groupby("scenario")["objective"].mean()
        best = df.groupby(["scenario", "algorithm"])["objective"].mean().reset_index()
        winners = best.loc[best.groupby("scenario")["objective"].idxmin()]
        out["rfoto_scenarios_rank1"] = str(sum(winners["algorithm"] == "RFOTO-ABC"))
        out["rfoto_scenarios_total"] = str(winners["scenario"].nunique())
        out["s2_gap_pct"] = ""
        out["s4_gap_pct"] = ""
    diag_path = SOURCE_RESULTS / "exp419_s2s4_failure_diagnosis.csv"
    if diag_path.exists():
        diag = pd.read_csv(diag_path)
        for scene in ["S2", "S4"]:
            row = diag[diag["scenario"] == scene].iloc[0]
            out[f"{scene.lower()}_gap_pct"] = f"{row['objective_gap_pct_positive_means_rfoto_worse']:.2f}%"
    stat_path = SOURCE_RESULTS / "exp418_statistics.json"
    if stat_path.exists():
        stat = json.loads(stat_path.read_text(encoding="utf-8"))
        out["friedman_p"] = f"{stat.get('friedman_p', 0):.3e}"
        ranks = {item["algorithm"]: item["mean_rank"] for item in stat.get("average_ranks", [])}
        if "RFOTO-ABC" in ranks:
            out["rfoto_rank"] = f"{ranks['RFOTO-ABC']:.3f}"
    return out


def build_readme() -> None:
    metrics = main_metrics()
    write_text(
        TARGET / "README.md",
        f"""
<div align="center">

<h1>RFOTO-ABC</h1>

<h3>Reliability- and fairness-aware task offloading and resource allocation with artificial bee colony optimization</h3>

<p>
  <a href="#method-at-a-glance">Method</a> ·
  <a href="#experimental-results">Results</a> ·
  <a href="#experimental-design">Experiments</a> ·
  <a href="#datasets-and-result-workbooks">Data</a> ·
  <a href="#reproduction">Reproduction</a> ·
  <a href="#repository-structure">Structure</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/Optimization-RFOTO--ABC-1F5A9D" alt="RFOTO-ABC optimization">
  <img src="https://img.shields.io/badge/Scenarios-S0--S6-2E8B57" alt="S0-S6 scenarios">
  <img src="https://img.shields.io/badge/Data-Alibaba%20Trace%20%2B%203GPP%20Channels-8A5AA5" alt="Alibaba and 3GPP data">
  <img src="https://img.shields.io/badge/Execution-CPU-555555" alt="CPU execution">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License">
</p>

</div>

RFOTO-ABC is a reliability- and fairness-aware artificial bee colony optimizer
for joint task offloading and radio/compute resource allocation in mobile edge
computing scenarios. It combines reliability-filtered candidate construction,
load-aware greedy seeding, risk-guided neighborhood search, fairness-aware food
source selection, directed scout behavior, and a feasibility-preserving resource
decoder.

This repository-style package provides the RFOTO-ABC implementation, comparison
baselines, Alibaba-workload-assisted task/server datasets, 3GPP-inspired
Rayleigh/Rician wireless-channel datasets, raw experimental outputs,
manuscript-ready result workbooks, and publication-ready figures.

## At a glance

| Item | Configuration |
|---|---|
| Primary task | Joint task offloading, bandwidth allocation, and edge CPU allocation |
| Main datasets | Alibaba Cluster Trace v2018 workload profiles + generated 3GPP/Rayleigh/Rician wireless channels |
| Main scenarios | S1--S6, with S0 as a small-scale reference setting |
| Decision variables | Execution location, bandwidth random key, and CPU random key for each task |
| Objective terms | Latency, energy, reliability risk, SLA violation, and service fairness loss |
| Main constraints | Edge bandwidth, edge CPU capacity, minimum per-task resource, finite retransmission reliability, and soft deadline violation |
| Algorithms | RFOTO-ABC, Standard-ABC, GA, PSO, DE, Local-only, Random-feasible, Max-SINR, Delay-Greedy, Load-Aware, and Offload-then-Allocate |
| Evidence package | Main comparison, convergence, reliability stress, fairness trade-off, resource scarcity, scalability, ablation, sensitivity, dynamic warm-start, OOD robustness, statistics, and enhanced diagnostics |
| Research data | [Dataset description](datasets/DATASET.md) |

## Research question

Wireless edge offloading requires simultaneous decisions about where a task is
executed and how scarce communication/computation resources are allocated. A
method that only minimizes delay can become fragile under poor links; a method
that only follows reliability may waste energy or reduce fairness. RFOTO-ABC
tests the following proposition:

> Search should be biased toward unreliable, deadline-risky, and low-utility
> tasks while the decoder maintains resource feasibility and fairness-aware
> selection discourages extreme service imbalance.

The experiments examine whether this design gives competitive performance under
controlled wireless, workload, resource-scarcity, and dynamic-arrival conditions.

## Method at a glance

![RFOTO-ABC workflow](images/png/Fig3-1_RFOTO-ABC_Framework.png)

~~~mermaid
flowchart LR
    A["Alibaba workload profiles"] --> C["Scenario builder"]
    B["3GPP-inspired wireless channels"] --> C
    C --> D["Task, channel, server, and SLA states"]
    D --> E["Reliability-filtered candidate servers"]
    E --> F["Load-aware greedy seed + random food sources"]
    F --> G["Risk-guided employed-bee search"]
    G --> H["Fairness-aware onlooker selection"]
    H --> I["Directed scout / restart"]
    I --> J["Feasibility-preserving resource decoder"]
    J --> K["Offloading and allocation solution"]
    K --> G
~~~

The implementation is centered in [`algorithm/rfoto_core.py`](algorithm/rfoto_core.py).
The full experiment suite is implemented in [`experiments/run_experiments.py`](experiments/run_experiments.py), and enhanced diagnostics are implemented in
[`experiments/enhanced_diagnostic_experiments.py`](experiments/enhanced_diagnostic_experiments.py).

## Experimental results

### Main comparison and convergence

<table>
<tr>
<td width="50%" align="center">
<img src="images/png/Fig4-2_Main_Comparison.png" alt="Main algorithm comparison" width="100%">
</td>
<td width="50%" align="center">
<img src="images/png/Fig4-3_Convergence.png" alt="Convergence curves" width="100%">
</td>
</tr>
<tr>
<td valign="top"><strong>Main comparison.</strong> RFOTO-ABC is the best method in {metrics.get('rfoto_scenarios_rank1', '4')} of {metrics.get('rfoto_scenarios_total', '6')} main scenarios, while S2 and S4 identify useful boundary cases.</td>
<td valign="top"><strong>Convergence.</strong> RFOTO-ABC reaches strong early solutions because of the greedy seed and feasibility-aware decoding; later improvements are comparatively limited.</td>
</tr>
</table>

### Boundary and diagnostic evidence

<table>
<tr>
<td width="50%" align="center">
<img src="images/png/Fig4-13_S2_S4_Boundary_Diagnosis.png" alt="S2/S4 boundary diagnosis" width="100%">
</td>
<td width="50%" align="center">
<img src="images/png/Fig4-14_Ablation_Anomaly_Diagnosis.png" alt="Ablation anomaly diagnosis" width="100%">
</td>
</tr>
<tr>
<td valign="top"><strong>S2/S4 boundary cases.</strong> RFOTO-ABC is worse than Offload-then-Allocate by {metrics.get('s2_gap_pct', '6.86%')} in S2 and {metrics.get('s4_gap_pct', '3.63%')} in S4, mainly due to energy and latency components.</td>
<td valign="top"><strong>Ablation anomaly.</strong> RFOTO-ABC-D corresponds to uniform resource allocation. Its lower S4 objective is evidence of a boundary condition, not a monotonic module contribution.</td>
</tr>
</table>

### Workload and channel data construction

<table>
<tr>
<td width="50%" align="center">
<img src="images/png/Fig4-16_Alibaba_Workload_Mapping.png" alt="Alibaba workload mapping" width="100%">
</td>
<td width="50%" align="center">
<img src="images/png/Fig4-4_Reliability_Stress.png" alt="Reliability stress test" width="100%">
</td>
</tr>
<tr>
<td valign="top"><strong>Alibaba mapping.</strong> Compute demand is directly sampled from Alibaba-derived workload profiles; queue delay is mapped from machine CPU utilization. Input size, deadlines, and task counts remain scenario-controlled.</td>
<td valign="top"><strong>Wireless reliability.</strong> Reliability stress tests evaluate robustness under additional blockage and channel-loss pressure.</td>
</tr>
</table>

The statistical test over the main comparison reports a Friedman p-value of
`{metrics.get('friedman_p', '1.266e-188')}` and an average RFOTO-ABC rank of
`{metrics.get('rfoto_rank', '1.044')}` among the selected metaheuristic and
heuristic baselines.

## Experimental design

### Scenario summary

| Scenario | Main purpose |
|---|---|
| `S0` | Small-scale reference validation using best-observed high-budget solutions |
| `S1` | Low-load stable channel baseline |
| `S2` | Medium-scale moderate-load boundary case |
| `S3` | High-load resource competition |
| `S4` | Blockage/reliability-stress wireless condition |
| `S5` | Large-scale heterogeneous-edge setting |
| `S6` | Dynamic large-scale rolling setting |

### Experiment entry points

| Entry | Contents |
|---|---|
| [`run_experiments.py`](experiments/run_experiments.py) | Main experiment suite for Sections 4.7--4.18. |
| [`analyze_and_plot.py`](experiments/analyze_and_plot.py) | Result auditing, table generation, and figure generation. |
| [`enhanced_diagnostic_experiments.py`](experiments/enhanced_diagnostic_experiments.py) | Supplemental diagnostics for S2/S4, RFOTO-ABC-D, dynamic warm-start, and Alibaba workload mapping. |
| [`preprocess_alibaba.py`](experiments/preprocess_alibaba.py) | Alibaba trace preprocessing. |
| [`data_process/generate_wireless_dataset.py`](experiments/data_process/generate_wireless_dataset.py) | Wireless-channel dataset generation. |

See [`experiments/README.md`](experiments/README.md) for a compact experiment-to-code mapping and unified parameters.

## Repository structure

~~~text
RFOTO-ABC/
├── algorithm/                 # RFOTO-ABC core model, decoder, baselines, and optimizers
├── experiments/
│   ├── data_process/          # Alibaba/wireless dataset generation utilities
│   ├── run_experiments.py     # Main evidence suite
│   ├── analyze_and_plot.py    # Tables and publication figures
│   └── enhanced_diagnostic_experiments.py
├── datasets/
│   ├── compute_workload/      # Alibaba Cluster Trace v2018 raw archives and docs
│   ├── processed/             # Compact Alibaba workload profiles
│   └── wireless_channel/      # 3GPP-inspired generated wireless-channel data
├── datas/                     # Curated result workbooks plus raw CSV/JSON results
├── images/
│   ├── png/                   # Raster manuscript figures
│   ├── pdf/                   # Vector manuscript figures
│   └── supplement/            # Reserved supplementary figures
├── requirements.txt
├── .gitignore
└── README.md
~~~

## Datasets and result workbooks

The [`datasets/`](datasets) directory contains both raw and processed datasets.
The largest file is the Alibaba `machine_usage.tar.gz` archive; use Git LFS or an
external research-data archive if this package is pushed to a public Git host.

The [`datas/`](datas) directory contains manuscript-ready result workbooks
(`4-1.xlsx` ... `4-17.xlsx`), raw CSV/JSON results, raw table CSVs, and Excel
conversions of every raw CSV result file.

The [`images/`](images) directory contains all generated figures in both PNG and
PDF formats. Figure text is English for direct use in SCI-style manuscripts.

## Reproduction

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the main evidence suite:

```bash
python experiments/run_experiments.py
python experiments/analyze_and_plot.py
```

Run the enhanced diagnostics:

```bash
python experiments/enhanced_diagnostic_experiments.py
```

To regenerate the source datasets from raw inputs:

```bash
python experiments/preprocess_alibaba.py
python experiments/data_process/generate_wireless_dataset.py
```

## Validity boundary

The experiments combine real data-center workload traces with independently
simulated wireless channels. Alibaba traces are not radio measurements; they are
used to provide compute-demand and server-load heterogeneity. The communication
channel is generated separately using a 3GPP-inspired Rayleigh/Rician model.
        """,
    )


def build_top_level_files() -> None:
    write_text(
        TARGET / "requirements.txt",
        """
numpy>=1.26.4,<3.0
pandas>=2.2.0,<4.0
scipy>=1.11.4,<2.0
matplotlib>=3.8.0,<4.0
openpyxl>=3.1.2,<4.0
xlsxwriter>=3.2.0,<4.0
pillow>=10.0.0,<13.0
python-docx>=1.1.0,<2.0
pypdfium2>=4.30.0,<5.0
        """,
    )
    write_text(
        TARGET / ".gitignore",
        """
__pycache__/
*.py[cod]
*.pyo
.ipynb_checkpoints/
*.inspect.ndjson
~$*.xlsx
~$*.docx
.DS_Store
Thumbs.db
process/.mplconfig/
        """,
    )
    year = time.strftime("%Y")
    write_text(
        TARGET / "LICENSE",
        f"""
MIT License

Copyright (c) {year} RFOTO-ABC Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
        """,
    )


def collect_manifest() -> None:
    records = []
    total_bytes = 0
    for path in sorted(TARGET.rglob("*")):
        if path.is_file():
            rel = path.relative_to(TARGET).as_posix()
            size = path.stat().st_size
            total_bytes += size
            records.append({"path": rel, "bytes": size})
    manifest = {
        "package": "RFOTO-ABC git-content",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "root": str(TARGET),
        "file_count": len(records),
        "total_bytes": total_bytes,
        "top_level_format": ["algorithm", "datas", "datasets", "experiments", "images"],
        "files": records,
    }
    (TARGET / "datas" / "manifest" / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    pd.DataFrame(records).to_csv(TARGET / "datas" / "manifest" / "MANIFEST.csv", index=False, encoding="utf-8-sig")
    print(f"manifest: {len(records)} files, {total_bytes / (1024**3):.2f} GiB", flush=True)


def main() -> None:
    started = time.perf_counter()
    ensure_dirs()
    print(f"target: {TARGET}", flush=True)
    print("copying algorithm and experiment code...", flush=True)
    build_code()
    print("copying datasets...", flush=True)
    build_datasets()
    print("copying result data and exporting workbooks...", flush=True)
    build_datas()
    print("copying figures...", flush=True)
    build_images()
    print("writing README, requirements, license, and gitignore...", flush=True)
    build_top_level_files()
    build_readme()
    collect_manifest()
    print(f"done in {time.perf_counter() - started:.1f}s", flush=True)


if __name__ == "__main__":
    main()
