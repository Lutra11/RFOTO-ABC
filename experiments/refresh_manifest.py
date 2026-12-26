"""Refresh the RFOTO-ABC git-content manifest.

The manifest is stored under ``datas/manifest`` and records every packaged file
with relative path, byte size, and optional SHA-256 checksum. Run from anywhere:

    python experiments/refresh_manifest.py --hash
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_DIR = ROOT / "datas" / "manifest"
JSON_PATH = MANIFEST_DIR / "MANIFEST.json"
CSV_PATH = MANIFEST_DIR / "MANIFEST.csv"
SHA_PATH = MANIFEST_DIR / "SHA256SUMS.txt"


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def iter_files(with_hash: bool = False) -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    for path in sorted(ROOT.rglob("*")):
        if path.is_dir():
            continue
        if "__pycache__" in path.parts:
            continue
        if path.is_relative_to(MANIFEST_DIR):
            continue
        relative = path.relative_to(ROOT).as_posix()
        row: dict[str, int | str] = {"path": relative, "bytes": path.stat().st_size}
        if with_hash:
            row["sha256"] = sha256_file(path)
        rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--hash",
        action="store_true",
        help="Compute SHA-256 for every packaged file. This can take time because raw archives are large.",
    )
    args = parser.parse_args()
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    files = iter_files(with_hash=args.hash)
    payload = {
        "package": "RFOTO-ABC git-content",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "root": str(ROOT),
        "manifest_excludes": ["datas/manifest/*", "**/__pycache__/*"],
        "hash_algorithm": "sha256" if args.hash else None,
        "file_count": len(files),
        "total_bytes": sum(int(row["bytes"]) for row in files),
        "top_level_format": ["algorithm", "datas", "datasets", "experiments", "images"],
        "files": files,
    }
    JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as handle:
        fieldnames = ["path", "bytes"] + (["sha256"] if args.hash else [])
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(files)
    if args.hash:
        lines = [f"{row['sha256']}  {row['path']}" for row in files]
        SHA_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Manifest refreshed: {len(files)} files, {payload['total_bytes']} bytes")


if __name__ == "__main__":
    main()
