# open-dataset-hub

An open-source dataset publishing platform with automated schema validation, ZIP packaging, SHA-256 verification, and GitHub Release publishing.

## Branching Strategy

- `main` — Production (published datasets & GitHub Releases)
- `develop` — Integration branch
- `feature/*` — Dataset creation and update branches

```text
feature/* ─▶ PR ─▶ develop (Validation + Packaging CI) ─▶ PR ─▶ main (Publish Release)
```

## Repository Structure

```text
open-dataset-hub/
├── datasets/                  # Self-contained versioned datasets
│   └── medical-qa/
│       └── v1/
│           ├── README.md
│           ├── LICENSE
│           ├── metadata.yaml
│           ├── train.jsonl
│           ├── validation.jsonl
│           ├── test.jsonl
│           └── examples/
├── schemas/                   # JSON Schemas for dataset records & metadata
│   ├── qa.schema.json
│   ├── instruction.schema.json
│   ├── chat.schema.json
│   └── metadata.schema.json
├── scripts/                   # Validation, packaging, and release tooling
│   ├── validate.py
│   ├── package.py
│   └── release.py
├── releases/
│   └── manifests/             # Published release manifests
├── docs/                      # Contributor and publishing guides
│   ├── contribution-guide.md
│   ├── dataset-guidelines.md
│   └── publishing-process.md
└── .github/workflows/         # Automated CI/CD workflows
    ├── validate.yml
    ├── package.yml
    └── publish.yml
```

## Quickstart

Install dependencies:

```bash
pip install -r requirements.txt
```

Validate all datasets:

```bash
python scripts/validate.py
```

Package datasets into `dist/` (`.zip`, `.sha256`, `metadata.json`):

```bash
python scripts/package.py
```

See [docs/contribution-guide.md](docs/contribution-guide.md) and [docs/dataset-guidelines.md](docs/dataset-guidelines.md) for details on submitting new datasets.
