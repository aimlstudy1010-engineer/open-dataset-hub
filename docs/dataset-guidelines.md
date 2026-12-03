# Dataset Guidelines

Each dataset version must be self-contained under `datasets/<name>/v<major>/`.

## Required Directory Structure

```text
datasets/<name>/v<major>/
├── README.md
├── LICENSE
├── metadata.yaml
├── train.jsonl
├── validation.jsonl   # optional
├── test.jsonl         # optional
└── examples/          # optional sample records or preview scripts
```

## `metadata.yaml` Specification

```yaml
name: medical-qa
version: 1.0.0
author: yourname
license: cc-by-4.0
task: question-answering
language: en
records: 50000
schema: qa
```

### Required Fields

- `name`: Lowercase alphanumeric with hyphens (must match parent folder name).
- `version`: Semantic version (`MAJOR.MINOR.PATCH`).
- `author`: Maintainer or organization name.
- `license`: SPDX license identifier (e.g., `cc-by-4.0`, `mit`, `apache-2.0`).
- `task`: One of `question-answering`, `instruction-tuning`, `chat`, `reasoning`, `code`, `other`.
- `language`: ISO 639-1 code (e.g., `en`) or list of codes.
- `records`: Total number of records across all `.jsonl` split files.

## Data Format

- Use UTF-8 encoded JSON Lines (`.jsonl`), one JSON object per line.
- Records must conform to the corresponding schema in `schemas/`:
  - `qa.schema.json`
  - `instruction.schema.json`
  - `chat.schema.json`
