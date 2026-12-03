#!/usr/bin/env python3
"""Generate release manifests from packaged dataset artifacts."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIST_DIR = REPO_ROOT / "dist"
MANIFESTS_DIR = REPO_ROOT / "releases" / "manifests"


def build_manifests(dist_dir: Path, manifests_dir: Path) -> list[dict[str, Any]]:
    manifests_dir.mkdir(parents=True, exist_ok=True)
    generated: list[dict[str, Any]] = []

    for meta_file in sorted(dist_dir.glob("*.metadata.json")):
        data = json.loads(meta_file.read_text(encoding="utf-8"))
        manifest_name = f"{data['name']}-v{data['version']}.json"
        manifest_path = manifests_dir / manifest_name
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        generated.append(data)
        print(f"Updated manifest: {manifest_path.relative_to(REPO_ROOT)}")

    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Create release manifests from dist/ artifacts.")
    parser.add_argument("--dist-dir", type=Path, default=DEFAULT_DIST_DIR)
    parser.add_argument("--manifests-dir", type=Path, default=MANIFESTS_DIR)
    args = parser.parse_args()

    manifests = build_manifests(args.dist_dir.resolve(), args.manifests_dir.resolve())
    if not manifests:
        print("No packaged metadata found in dist/.")
        return 1

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        latest = manifests[-1]
        with open(github_output, "a", encoding="utf-8") as fh:
            fh.write(f"release_tag=v{latest['version']}\n")
            fh.write(f"dataset_name={latest['name']}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
