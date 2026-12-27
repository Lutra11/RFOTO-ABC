#!/usr/bin/env python3
"""Validate the RFOTO-ABC research package layout."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


REQUIRED_PATHS = [
    "README.md",
    "LICENSE",
    "CITATION.cff",
    "requirements.txt",
    "environment.yml",
    "CODEBOOK.md",
    "REPRODUCIBILITY.md",
    "algorithm/rfoto_core.py",
    "algorithm/advanced_metaheuristics.py",
    "algorithm/registry.py",
    "algorithm/rfoto_core_v1.py",
    "experiments/README.md",
    "algorithm/ALGORITHM_INDEX.md",
    "experiments/EXPERIMENT_INDEX.md",
    "experiments/README.md",
    "experiments/config/settings.py",
    "experiments/common/save.py",
    "experiments/common/stats.py",
    "experiments/data/preprocess_alibaba.py",
    "experiments/data/generate_wireless_dataset.py",
    "datasets/DATASET.md",
    "datasets/README.md",
    "datasets/processed/alibaba_workload_profiles.npz",
    "datasets/wireless_channel/generated_v1/README.md",
    "datas/README.md",
    "datas/DATA_DICTIONARY.md",
    "images/README.md",
]


def _count(pattern: str) -> int:
    return sum(1 for _ in ROOT.glob(pattern))


def _check_xlsx(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path) as zf:
            return "[Content_Types].xml" in zf.namelist()
    except zipfile.BadZipFile:
        return False


def main() -> None:
    missing = [path for path in REQUIRED_PATHS if not (ROOT / path).exists()]
    invalid_xlsx = [
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "datas").glob("4-*.xlsx"))
        if not _check_xlsx(path)
    ]
    counts = {
        "algorithm_python_files": _count("algorithm/*.py"),
        "experiment_python_files": _count("experiments/*.py"),
        "curated_workbooks": _count("datas/4-*.xlsx"),
        "raw_result_files": _count("datas/raw_results/*"),
        "raw_table_csv_files": _count("datas/raw_tables/*.csv"),
        "figure_png_files": _count("images/png/*.png"),
        "figure_pdf_files": _count("images/pdf/*.pdf"),
        "wireless_npz_files": _count("datasets/wireless_channel/generated_v1/**/*.npz"),
    }
    payload = {
        "package": "RFOTO-ABC git-content",
        "root": str(ROOT),
        "missing_required_paths": missing,
        "invalid_xlsx": invalid_xlsx,
        "counts": counts,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if missing or invalid_xlsx:
        sys.exit(1)


if __name__ == "__main__":
    main()
