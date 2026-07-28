# Reproducibility Run Note

Project directory: `D:\toxicity_curation_reproducibility`

Main workflow completed with `--profile revision`.

- Conventional model result rows: 1800
- SimpleGCN result rows: 108
- Endpoints covered: BBBP, BACE, ClinTox, HIV, SIDER_hepatobiliary, Tox21_p53, Tox21_AhR, Tox21_ARE, SIDER_cardiac, SIDER_renal, ToxCast_AhR, ToxCast_Aromatase
- Models: RandomForest, XGBoost, LightGBM, SimpleGCN
- Seeds in main profile: 11, 22, 33, 44, 55
- HIV and ToxCast modeling rows in the revision profile: fixed reproducible stratified samples capped at 5000 rows per seed for conventional models; curation statistics were generated from the full downloaded datasets
- Main result tables: `results/tables/`
- Publication figures: `results/figures/`
- Local final manuscripts: `manuscript_outputs/FINAL_ZOTERO_REFERENCED_EN.docx` and `manuscript_outputs/FINAL_ZOTERO_REFERENCED_ZH.docx`

The main result indicates that curation effects on MCC are endpoint-dependent rather than universally positive. Full non-isomeric curation improved mean conventional-model MCC in two of 12 endpoints and decreased it in most others, while calibration measured by ECE improved in seven of 12 endpoints.
