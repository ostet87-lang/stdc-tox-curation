# Figure QA Notes

The quantitative figures are generated with Python/matplotlib from machine-readable tables under `results/tables/`.

## Export contract

- Backend: Python/matplotlib only.
- Formats: SVG, PDF, PNG and TIFF are exported where applicable.
- Raster resolution: TIFF exports use 600 dpi.
- Text: SVG text remains editable and PDF fonts use TrueType embedding (`pdf.fonttype = 42`).
- Style: sans-serif font stack with Arial/Helvetica/DejaVu Sans fallback; no rainbow colormap is used.

## Preflight result

`figures.py` passes the source preflight with no failures.

Two warnings are expected:

- Some multipanel figures use a wide working canvas so labels remain readable before Word or journal-layout scaling. Vector PDF/SVG files are provided for final layout.
- `np.random.default_rng(42)` is used for the fixed-seed random-weight sensitivity analysis in Figure 3. It is a reproducible robustness calculation, not synthetic demo data.

## Source-data traceability

- Figure 1: `results/tables/dataset_manifest_copy.csv` and `data/processed/curation_statistics.csv`
- Figure 2: `results/tables/figure_02_stepwise_delta_mcc_source.csv`
- Figure 3: `results/tables/quality_diagnostic_burdens_full_noniso.csv` and `results/tables/quality_random_weight_burden_rank_summary.csv`
- Figure 4: `results/tables/reliability_bins_revision.csv`
- Figure 5: `data/processed/curation_statistics.csv`
- Figure 6: `results/tables/gnn_baseline_comparisons.csv`
