# Results Index

The main workflow was run with:

```powershell
.\.venv\Scripts\python.exe run_all.py --profile revision
```

## Main Tables

- `results/tables/dataset_manifest_copy.csv`: source URLs, file hashes, row counts, missing labels, and class prevalence.
- `results/tables/curation_statistics_copy.csv`: sample attrition, duplicate/conflict diagnostics, imbalance ratio, and curation runtime by dataset and condition.
- `results/tables/model_results_revision.csv`: per-seed conventional-model metrics for 12 endpoints, 10 curation conditions, and 3 model families.
- `results/tables/model_summary_revision.csv`: mean, standard deviation, and 95% confidence interval by dataset, condition, model, and metric.
- `results/tables/baseline_comparisons_revision.csv`: paired baseline-vs-condition deltas, positive-improvement frequency, Wilcoxon p-values, and FDR-adjusted p-values.
- `results/tables/step_effect_summary_revision.csv`: six true step-by-step curation effects used in Table 2; the full-pipeline final state is intentionally excluded from this stepwise table.
- `results/tables/endpoint_full_pipeline_summary_revision.csv`: endpoint-level full-pipeline deltas used in Tables 3 and 5.
- `results/tables/reliability_bins_revision.csv`: probability-bin data for reliability diagrams based on revision predictions.
- `results/tables/gnn_results.csv`: SimpleGCN graph-model baseline results.
- `results/tables/gnn_baseline_comparisons.csv`: SimpleGCN full-pipeline delta MCC and ECE comparisons.
- `results/tables/quality_scores.csv`: historical compatibility output containing unweighted diagnostic dimensions.
- `results/tables/quality_diagnostic_burdens_full_noniso.csv`: five curation-burden dimensions used in the current Figure 3.
- `results/tables/quality_random_weight_burden_rank_summary.csv`: rank sensitivity under 10,000 random non-negative weighting schemes.
- `results/tables/manuscript_numeric_anchors.md`: concise numerical anchors used to write the final manuscript.

## Main Figures

- `figure_01_dataset_scope_and_curation`: dataset size, retention, prevalence, and curation pressure.
- `figure_02_delta_mcc_heatmap`: mean MCC change relative to baseline.
- `figure_03_full_pipeline_mcc_delta`: endpoint- and model-specific full-pipeline MCC effect.
- `figure_04_quality_score_validation`: legacy filename for the current five-dimensional curation-burden diagnosis and random-weight rank sensitivity analysis.
- `figure_05_expected_calibration_error`: calibration error by curation condition.
- `figure_06_curation_cost`: total and step-level curation runtime on log scales.
- `figure_07_simplegcn_effects`: graph-model sensitivity to full-pipeline curation.
- `figure_08_reliability_diagrams`: reliability diagrams from stored test-set probabilities.

Main figures are exported as SVG, PDF, PNG, and TIFF where applicable.

## Manuscript Outputs

- `manuscript_outputs/FINAL_ZOTERO_REFERENCED_EN.docx`: local final clean English manuscript with embedded figures, tables and internally linked references.
- `manuscript_outputs/FINAL_ZOTERO_REFERENCED_ZH.docx`: local Chinese clean manuscript matched to the English version.
- `manuscript_outputs/Response_to_Reviewers_Point_by_Point_Latest.docx`: local English point-by-point response letter.
- `manuscript_outputs/Response_to_Reviewers_Point_by_Point_Latest_ZH.docx`: local Chinese point-by-point response letter with reviewer comments preserved in English.
