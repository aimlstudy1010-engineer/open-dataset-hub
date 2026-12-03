#!/usr/bin/env python3
"""Package validated datasets into ZIP archives, SHA-256 checksums, and metadata.json."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = REPO_ROOT / "datasets"
DEFAULT_DIST_DIR = REPO_ROOT / "dist"


def discover_datasets(root: Path) -> list[Path]:
    if not root.exists():
        return []
    found: list[Path] = []
    for ds_dir in sorted(root.iterdir()):
        if not ds_dir.is_dir() or ds_dir.name.startswith((".", "_")):
            continue
        for ver_dir in sorted(ds_dir.iterdir()):
            if ver_dir.is_dir() and ver_dir.name.startswith("v"):
                found.append(ver_dir)
    return found


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def count_split_records(dataset_dir: Path) -> dict[str, int]:
    splits: dict[str, int] = {}
    for jsonl_path in sorted(dataset_dir.glob("*.jsonl")):
        with jsonl_path.open("r", encoding="utf-8") as f:
            splits[jsonl_path.stem] = sum(1 for line in f if line.strip())
    for csv_path in sorted(dataset_dir.glob("*.csv")):
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header
            splits[csv_path.stem] = sum(1 for row in reader if row)
    return splits


def package_dataset(dataset_dir: Path, output_dir: Path) -> dict[str, Any]:
    with (dataset_dir / "metadata.yaml").open("r", encoding="utf-8") as f:
        metadata = yaml.safe_load(f)

    name = metadata["name"]
    version_folder = dataset_dir.name  # e.g., v1
    archive_stem = f"{name}-{version_folder}"

    output_dir.mkdir(parents=True, exist_ok=True)
    zip_path = output_dir / f"{archive_stem}.zip"
    sha_path = output_dir / f"{archive_stem}.sha256"
    meta_json_path = output_dir / "metadata.json"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(dataset_dir.rglob("*")):
            if file_path.is_file():
                arcname = Path(archive_stem) / file_path.relative_to(dataset_dir)
                zf.write(file_path, arcname=str(arcname))

    checksum = sha256_file(zip_path)
    sha_path.write_text(f"{checksum}  {zip_path.name}\n", encoding="utf-8")

    release_metadata: dict[str, Any] = {
        **metadata,
        "archive": zip_path.name,
        "sha256": checksum,
        "size_bytes": zip_path.stat().st_size,
        "splits": count_split_records(dataset_dir),
        "packaged_at": datetime.now(timezone.utc).isoformat(),
    }

    meta_json_path.write_text(json.dumps(release_metadata, indent=2) + "\n", encoding="utf-8")
    (output_dir / f"{archive_stem}.metadata.json").write_text(
        json.dumps(release_metadata, indent=2) + "\n", encoding="utf-8"
    )
    return release_metadata


def main() -> int:
    parser = argparse.ArgumentParser(description="Package dataset(s) for release.")
    parser.add_argument(
        "--dataset",
        type=Path,
        help="Path to a specific dataset version directory (e.g., datasets/medical-qa/v1).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_DIST_DIR,
        help="Directory to write release assets into (default: dist/).",
    )
    args = parser.parse_args()

    targets = [args.dataset.resolve()] if args.dataset else discover_datasets(DATASETS_DIR)
    if not targets:
        print("No datasets found to package.")
        return 0

    for target in targets:
        info = package_dataset(target, args.output_dir.resolve())
        print(
            f"Packaged {info['archive']} (version={info['version']}, "
            f"records={info['records']}, sha256={info['sha256'][:12]}...)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
