# Toxicity Data Curation Reproducibility Study

This repository contains a reproducible workflow for evaluating how standardized chemical data curation affects QSAR model reliability on public toxicity and ADME benchmarks.

Repository URL: https://github.com/ostet87-lang/stdc-tox-curation

## Scope

The workflow downloads raw datasets, applies stepwise chemical data curation, evaluates classical machine-learning and graph neural-network models under repeated stratified splits, performs robustness analyses, and exports publication-ready tables and figures.

## Main Features

- Raw-data download with SHA256 manifest
- Twelve endpoint-level benchmarks from BBBP, BACE, ClinTox, HIV, SIDER, Tox21, and ToxCast
- Stepwise curation snapshots for each endpoint
- Non-isomeric and isomeric canonical SMILES control arms
- Duplicate and label-conflict diagnostics
- Univariate and multivariate outlier detection
- Repeated stratified evaluation with confidence intervals
- Random Forest, XGBoost, LightGBM, and SimpleGCN baselines
- Calibration, Brier score, PR-AUC, ROC-AUC, MCC, balanced accuracy, and applicability-domain analysis
- Five-dimensional curation-burden diagnosis without fixed author-defined weights
- Computational-cost reporting
- Publication-ready SVG/PDF/PNG/TIFF figures

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_all.py --profile revision
.\.venv\Scripts\python.exe supplementary_analysis.py
.\.venv\Scripts\python.exe gnn_baseline.py
.\.venv\Scripts\python.exe plot_gnn.py
```

For a faster smoke test:

```powershell
.\.venv\Scripts\python.exe run_all.py --profile smoke
```

## Outputs

- `data/raw/`: downloaded raw datasets
- `data/processed/`: curated dataset snapshots
- `results/tables/`: machine-readable results
- `results/figures/`: publication-ready figures
- `results/reports/`: concise result summaries
- `manuscript_outputs/`: local manuscript and response files. Manuscript `.docx` files are not intended for GitHub upload.

## Reproducibility

All random seeds, dataset URLs, curation settings, model parameters, and evaluation profiles are stored in `config.py`. Raw downloaded files are tracked by SHA256 hash in `data/raw/dataset_manifest.csv` and `results/tables/dataset_manifest_copy.csv`. Figure source data are exported under `results/tables/`, and figures are exported as SVG, PDF, PNG and TIFF where applicable.

## Main Result

The revision benchmark completed 1,800 conventional model evaluations and 108 SimpleGCN evaluations. Full non-isomeric curation did not universally improve discrimination: mean MCC increased in two of 12 endpoints and decreased in most others, whereas calibration measured by expected calibration error improved in seven of 12 endpoints. The repository therefore supports an endpoint-dependent interpretation of data curation rather than a universal performance-improvement claim.

## Repository Boundary

This repository is for reproducible code, source-data manifests, derived tables, figures and supplementary materials. Manuscript drafts and reviewer-response letters are kept locally and excluded from GitHub by `.gitignore`.
