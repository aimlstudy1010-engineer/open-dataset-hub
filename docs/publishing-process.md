# Publishing Process

Datasets are published automatically when `develop` is merged into `main`.

## Release Pipeline

1. **Validation (`validate.yml`)**: Triggered on PRs to `develop` and `main`. Runs `scripts/validate.py` across all datasets.
2. **Packaging (`package.yml`)**: Triggered on PRs to `develop` and pushes to `develop`. Runs `scripts/package.py` to verify ZIP archive creation and SHA-256 checksums.
3. **Publishing (`publish.yml`)**: Triggered on pushes to `main`. Runs `scripts/package.py` and `scripts/release.py` to:
   - Build `<dataset>-v<major>.zip`
   - Compute `<dataset>-v<major>.sha256`
   - Generate `metadata.json`
   - Update `releases/manifests/`
   - Create a GitHub Release tagged `v<version>` with the generated assets.

## Downloading Published Datasets

```bash
wget https://github.com/<org>/open-dataset-hub/releases/download/v1.0.0/medical-qa-v1.zip
```
