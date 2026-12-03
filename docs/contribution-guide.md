# Contribution Guide

We welcome dataset contributions via Pull Requests.

## Branching Strategy

- `main` — Production branch (published datasets & GitHub Releases)
- `develop` — Integration branch for validated datasets
- `feature/*` — Dataset creation or update branches (e.g., `feature/add-medical-qa-v1`)

## Workflow

1. Branch off `develop`:
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/add-my-dataset-v1
   ```
2. Add your dataset under `datasets/<dataset-name>/v<major>/`.
3. Validate locally:
   ```bash
   python scripts/validate.py --dataset datasets/<dataset-name>/v<major>
   ```
4. Open a Pull Request targeting `develop`.
5. Automated CI runs `validate.yml` and `package.yml` to verify structure, schemas, and packaging.
6. Once reviewed and merged into `develop`, a release PR from `develop` to `main` publishes the dataset via GitHub Releases.
