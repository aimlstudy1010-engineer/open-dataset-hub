#!/usr/bin/env python3
"""Validate dataset structure, metadata.yaml, and JSONL records against schemas."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = REPO_ROOT / "datasets"
SCHEMAS_DIR = REPO_ROOT / "schemas"

REQUIRED_FILES = ("README.md", "LICENSE", "metadata.yaml")
TASK_TO_SCHEMA = {
    "question-answering": "qa",
    "instruction-tuning": "instruction",
    "chat": "chat",
    "recommendation": "recommendation",
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def discover_datasets(root: Path) -> list[Path]:
    """Find all dataset version directories (datasets/<name>/v<N>)."""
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


def resolve_record_schema_name(metadata: dict[str, Any]) -> str | None:
    if "schema" in metadata and isinstance(metadata["schema"], str):
        return metadata["schema"]
    task = metadata.get("task")
    if isinstance(task, str):
        return TASK_TO_SCHEMA.get(task)
    return None


def validate_dataset(dataset_dir: Path) -> list[str]:
    """Validate a single dataset version directory and return a list of errors."""
    errors: list[str] = []

    if not dataset_dir.is_dir():
        return [f"Dataset path does not exist or is not a directory: {dataset_dir}"]

    for req in REQUIRED_FILES:
        if not (dataset_dir / req).is_file():
            errors.append(f"Missing required file: {req}")

    metadata_path = dataset_dir / "metadata.yaml"
    if not metadata_path.is_file():
        return errors

    try:
        with metadata_path.open("r", encoding="utf-8") as f:
            metadata = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        return errors + [f"Invalid YAML in metadata.yaml: {exc}"]

    if not isinstance(metadata, dict):
        return errors + ["metadata.yaml must parse to a YAML mapping/object."]

    metadata_schema = load_json(SCHEMAS_DIR / "metadata.schema.json")
    try:
        jsonschema.validate(instance=metadata, schema=metadata_schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"metadata.yaml schema error: {exc.message}")

    expected_name = dataset_dir.parent.name
    if metadata.get("name") != expected_name:
        errors.append(
            f"metadata.yaml 'name' ({metadata.get('name')!r}) must match folder name ({expected_name!r})."
        )

    version = str(metadata.get("version", ""))
    major = version.split(".")[0] if "." in version else ""
    if major and dataset_dir.name != f"v{major}":
        errors.append(
            f"Version folder ({dataset_dir.name!r}) must match major version 'v{major}' in metadata.yaml."
        )

    jsonl_files = sorted(dataset_dir.glob("*.jsonl"))
    csv_files = sorted(dataset_dir.glob("*.csv"))
    if not jsonl_files and not csv_files:
        errors.append(
            "Dataset must contain at least one .jsonl or .csv split file (e.g., train.jsonl or train.csv)."
        )
        return errors

    schema_name = resolve_record_schema_name(metadata)
    record_schema: dict[str, Any] | None = None
    if schema_name:
        schema_path = SCHEMAS_DIR / f"{schema_name}.schema.json"
        if not schema_path.is_file():
            errors.append(f"Referenced schema not found: {schema_path.name}")
        else:
            record_schema = load_json(schema_path)

    validator = (
        jsonschema.Draft202012Validator(record_schema) if record_schema is not None else None
    )

    total_records = 0
    seen_ids: set[str] = set()

    for jsonl_path in jsonl_files:
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line_num, raw_line in enumerate(f, start=1):
                line = raw_line.strip()
                if not line:
                    errors.append(f"{jsonl_path.name}:{line_num}: Empty line is not allowed in JSONL.")
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(f"{jsonl_path.name}:{line_num}: Invalid JSON: {exc}")
                    continue

                total_records += 1
                if validator is not None:
                    for err in validator.iter_errors(record):
                        errors.append(f"{jsonl_path.name}:{line_num}: {err.message}")

                if isinstance(record, dict) and "id" in record:
                    rec_id = str(record["id"])
                    if rec_id in seen_ids:
                        errors.append(f"{jsonl_path.name}:{line_num}: Duplicate record id {rec_id!r}.")
                    seen_ids.add(rec_id)

    schema_props = record_schema.get("properties", {}) if isinstance(record_schema, dict) else {}
    for csv_path in csv_files:
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                errors.append(f"{csv_path.name}: Missing CSV header row.")
                continue
            for row_num, row in enumerate(reader, start=2):
                if None in row:
                    errors.append(f"{csv_path.name}:{row_num}: Extra columns beyond header.")
                    continue
                record: dict[str, Any] = {}
                for key, val in row.items():
                    if val is None or val == "":
                        continue
                    prop_type = schema_props.get(key, {}).get("type")
                    if prop_type == "number":
                        try:
                            record[key] = float(val)
                        except ValueError:
                            record[key] = val
                    elif prop_type == "integer":
                        try:
                            record[key] = int(val)
                        except ValueError:
                            record[key] = val
                    else:
                        record[key] = val

                total_records += 1
                if validator is not None:
                    for err in validator.iter_errors(record):
                        errors.append(f"{csv_path.name}:{row_num}: {err.message}")

                if "id" in record:
                    rec_id = str(record["id"])
                    if rec_id in seen_ids:
                        errors.append(f"{csv_path.name}:{row_num}: Duplicate record id {rec_id!r}.")
                    seen_ids.add(rec_id)

    declared_records = metadata.get("records")
    if isinstance(declared_records, int) and total_records != declared_records:
        errors.append(
            f"Record count mismatch: metadata.yaml declares {declared_records}, found {total_records}."
        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate dataset-forge / open-dataset-hub datasets.")
    parser.add_argument(
        "--dataset",
        type=Path,
        help="Path to a specific dataset version directory (e.g., datasets/medical-qa/v1).",
    )
    args = parser.parse_args()

    targets = [args.dataset.resolve()] if args.dataset else discover_datasets(DATASETS_DIR)
    if not targets:
        print("No datasets found to validate.")
        return 0

    has_errors = False
    for target in targets:
        rel = target.relative_to(REPO_ROOT) if target.is_relative_to(REPO_ROOT) else target
        errs = validate_dataset(target)
        if errs:
            has_errors = True
            print(f"[FAIL] {rel}")
            for err in errs:
                print(f"  - {err}")
        else:
            print(f"[PASS] {rel}")

    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())
