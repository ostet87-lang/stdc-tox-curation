Manuscript numerical anchor summary
====================================

Evaluation: 12 endpoints, 10 curation conditions, 3 conventional model families, 5 repeated stratified splits, 1800 model evaluations; no failed evaluations.
SimpleGCN: 12 endpoints, 3 curation conditions, 3 seeds, 108 graph-model evaluations.

Dataset manifest:
- BACE: raw=1513, labelled=1513, positive=691, negative=822, prevalence=0.457
- BBBP: raw=2050, labelled=2050, positive=1567, negative=483, prevalence=0.764
- ClinTox: raw=1484, labelled=1484, positive=112, negative=1372, prevalence=0.075
- HIV: raw=41127, labelled=41127, positive=1443, negative=39684, prevalence=0.035
- SIDER_cardiac: raw=1427, labelled=1427, positive=988, negative=439, prevalence=0.692
- SIDER_hepatobiliary: raw=1427, labelled=1427, positive=743, negative=684, prevalence=0.521
- SIDER_renal: raw=1427, labelled=1427, positive=911, negative=516, prevalence=0.638
- Tox21_ARE: raw=7831, labelled=5832, positive=942, negative=4890, prevalence=0.162
- Tox21_AhR: raw=7831, labelled=6549, positive=768, negative=5781, prevalence=0.117
- Tox21_p53: raw=7831, labelled=6774, positive=423, negative=6351, prevalence=0.062
- ToxCast_AhR: raw=8597, labelled=7950, positive=809, negative=7141, prevalence=0.102
- ToxCast_Aromatase: raw=8597, labelled=7950, positive=1276, negative=6674, prevalence=0.161

FullPipeline_noniso retained 85.1%-95.0% of baseline labelled rows across endpoints.
- BACE: 1438/1513 retained (95.0%)
- BBBP: 1872/2050 retained (91.3%)
- ClinTox: 1353/1484 retained (91.2%)
- HIV: 38704/41127 retained (94.1%)
- SIDER_cardiac: 1266/1427 retained (88.7%)
- SIDER_hepatobiliary: 1266/1427 retained (88.7%)
- SIDER_renal: 1264/1427 retained (88.6%)
- Tox21_ARE: 5469/5832 retained (93.8%)
- Tox21_AhR: 6122/6549 retained (93.5%)
- Tox21_p53: 6336/6774 retained (93.5%)
- ToxCast_AhR: 6782/7950 retained (85.3%)
- ToxCast_Aromatase: 6768/7950 retained (85.1%)

FullPipeline_noniso MCC delta (higher is better): mean across endpoints=-0.0147, range=-0.0342 to 0.0433, improved endpoints=2/12.
- BACE: 0.0433
- SIDER_cardiac: 0.0246
- Tox21_ARE: -0.0132
- BBBP: -0.0150
- SIDER_hepatobiliary: -0.0208
- ToxCast_AhR: -0.0230
- Tox21_p53: -0.0238
- ToxCast_Aromatase: -0.0246
- SIDER_renal: -0.0280
- HIV: -0.0301
- Tox21_AhR: -0.0317
- ClinTox: -0.0342

FullPipeline_noniso ECE delta (lower is better): mean across endpoints=-0.0025, range=-0.0152 to 0.0132, improved endpoints=7/12.
- SIDER_hepatobiliary: 0.0132
- SIDER_renal: 0.0099
- ToxCast_Aromatase: 0.0049
- HIV: 0.0023
- ToxCast_AhR: 0.0000
- Tox21_AhR: -0.0032
- BBBP: -0.0035
- SIDER_cardiac: -0.0062
- Tox21_ARE: -0.0088
- BACE: -0.0088
- ClinTox: -0.0149
- Tox21_p53: -0.0152

FullPipeline_noniso ROC_AUC delta (higher is better): mean across endpoints=-0.0026, range=-0.0275 to 0.0192, improved endpoints=4/12.
- BACE: 0.0192
- SIDER_cardiac: 0.0184
- ToxCast_AhR: 0.0056
- ClinTox: 0.0049
- ToxCast_Aromatase: -0.0005
- Tox21_ARE: -0.0017
- BBBP: -0.0020
- Tox21_p53: -0.0076
- SIDER_hepatobiliary: -0.0118
- HIV: -0.0133
- Tox21_AhR: -0.0150
- SIDER_renal: -0.0275

FullPipeline_noniso PR_AUC delta (higher is better): mean across endpoints=-0.0143, range=-0.0443 to 0.0341, improved endpoints=4/12.
- BACE: 0.0341
- SIDER_cardiac: 0.0179
- SIDER_hepatobiliary: 0.0093
- BBBP: 0.0002
- SIDER_renal: -0.0172
- Tox21_p53: -0.0207
- Tox21_ARE: -0.0221
- HIV: -0.0235
- ToxCast_AhR: -0.0303
- Tox21_AhR: -0.0339
- ToxCast_Aromatase: -0.0405
- ClinTox: -0.0443

Stepwise curation effects, matched conventional-model comparisons:
- SMILES standardization: n=180, mean delta MCC=0.0016, MCC-positive frequency=38.3%, mean delta ECE=0.0013, ECE-improvement frequency=35.0%
- Structure validation: n=180, mean delta MCC=-0.0174, MCC-positive frequency=41.1%, mean delta ECE=-0.0016, ECE-improvement frequency=51.7%
- Salt/fragment handling: n=180, mean delta MCC=0.0059, MCC-positive frequency=47.8%, mean delta ECE=0.0017, ECE-improvement frequency=38.3%
- Deduplication: n=180, mean delta MCC=-0.0049, MCC-positive frequency=50.6%, mean delta ECE=0.0005, ECE-improvement frequency=49.4%
- Conflict removal: n=180, mean delta MCC=0.0077, MCC-positive frequency=57.8%, mean delta ECE=-0.0028, ECE-improvement frequency=60.6%
- Multivariate outlier screen: n=180, mean delta MCC=-0.0077, MCC-positive frequency=40.0%, mean delta ECE=-0.0016, ECE-improvement frequency=50.0%

Multivariate outlier screen: removed 1,645 of 80,285 post-conflict records (2.05%).

Five-dimensional curation-burden diagnosis, FullPipeline_noniso:
- BACE: structure_loss=0.000, duplicate_burden=0.008, conflict_burden=0.023, imbalance_burden=0.067, outlier_burden=0.020
- BBBP: structure_loss=0.009, duplicate_burden=0.040, conflict_burden=0.015, imbalance_burden=0.423, outlier_burden=0.020
- ClinTox: structure_loss=0.016, duplicate_burden=0.021, conflict_burden=0.031, imbalance_burden=0.928, outlier_burden=0.020
- HIV: structure_loss=0.036, duplicate_burden=0.003, conflict_burden=0.001, imbalance_burden=1.000, outlier_burden=0.021
- SIDER_cardiac: structure_loss=0.062, duplicate_burden=0.023, conflict_burden=0.012, imbalance_burden=0.270, outlier_burden=0.020
- SIDER_hepatobiliary: structure_loss=0.062, duplicate_burden=0.022, conflict_burden=0.013, imbalance_burden=0.057, outlier_burden=0.020
- SIDER_renal: structure_loss=0.062, duplicate_burden=0.021, conflict_burden=0.016, imbalance_burden=0.199, outlier_burden=0.020
- Tox21_ARE: structure_loss=0.017, duplicate_burden=0.019, conflict_burden=0.007, imbalance_burden=0.566, outlier_burden=0.020
- Tox21_AhR: structure_loss=0.017, duplicate_burden=0.027, conflict_burden=0.002, imbalance_burden=0.659, outlier_burden=0.020
- Tox21_p53: structure_loss=0.017, duplicate_burden=0.027, conflict_burden=0.000, imbalance_burden=0.921, outlier_burden=0.020
- ToxCast_AhR: structure_loss=0.070, duplicate_burden=0.053, conflict_burden=0.009, imbalance_burden=0.710, outlier_burden=0.020
- ToxCast_Aromatase: structure_loss=0.070, duplicate_burden=0.048, conflict_burden=0.016, imbalance_burden=0.575, outlier_burden=0.020

Random-weight rank sensitivity, inverse-burden ranking:
- BACE: median rank=1.0, 5%-95% rank interval=1.0-2.0, rank range=10
- SIDER_hepatobiliary: median rank=2.0, 5%-95% rank interval=1.0-6.0, rank range=8
- SIDER_renal: median rank=3.0, 5%-95% rank interval=3.0-8.0, rank range=7
- SIDER_cardiac: median rank=4.0, 5%-95% rank interval=4.0-9.0, rank range=8
- BBBP: median rank=5.0, 5%-95% rank interval=2.0-7.0, rank range=8
- Tox21_ARE: median rank=6.0, 5%-95% rank interval=3.0-6.0, rank range=5
- Tox21_AhR: median rank=7.0, 5%-95% rank interval=4.0-8.0, rank range=7
- ToxCast_Aromatase: median rank=8.0, 5%-95% rank interval=7.0-11.0, rank range=5
- ToxCast_AhR: median rank=9.0, 5%-95% rank interval=9.0-12.0, rank range=7
- Tox21_p53: median rank=10.0, 5%-95% rank interval=6.0-11.0, rank range=11
- ClinTox: median rank=11.0, 5%-95% rank interval=8.0-12.0, rank range=9
- HIV: median rank=12.0, 5%-95% rank interval=6.0-12.0, rank range=11

SimpleGCN mean deltas:
- BACE | FullPipeline_iso: delta_MCC=-0.1415, delta_ECE=-0.0133
- BACE | FullPipeline_iso: delta_MCC=-0.0067, delta_ECE=-0.0061
- BACE | FullPipeline_iso: delta_MCC=-0.0002, delta_ECE=0.0042
- BACE | FullPipeline_noniso: delta_MCC=0.0207, delta_ECE=0.0297
- BACE | FullPipeline_noniso: delta_MCC=-0.0552, delta_ECE=-0.0091
- BACE | FullPipeline_noniso: delta_MCC=0.0585, delta_ECE=0.0078
- BBBP | FullPipeline_iso: delta_MCC=-0.0254, delta_ECE=-0.0214
- BBBP | FullPipeline_iso: delta_MCC=0.0311, delta_ECE=-0.0441
- BBBP | FullPipeline_iso: delta_MCC=-0.1603, delta_ECE=0.0831
- BBBP | FullPipeline_noniso: delta_MCC=0.0137, delta_ECE=0.0026
- BBBP | FullPipeline_noniso: delta_MCC=-0.1025, delta_ECE=0.1322
- BBBP | FullPipeline_noniso: delta_MCC=-0.1843, delta_ECE=0.0962
- ClinTox | FullPipeline_iso: delta_MCC=0.1033, delta_ECE=0.0129
- ClinTox | FullPipeline_iso: delta_MCC=0.1068, delta_ECE=0.0299
- ClinTox | FullPipeline_iso: delta_MCC=-0.1141, delta_ECE=0.0644
- ClinTox | FullPipeline_noniso: delta_MCC=-0.0145, delta_ECE=0.0253
- ClinTox | FullPipeline_noniso: delta_MCC=-0.1129, delta_ECE=0.0282
- ClinTox | FullPipeline_noniso: delta_MCC=-0.0727, delta_ECE=0.0478
- HIV | FullPipeline_iso: delta_MCC=-0.0519, delta_ECE=-0.0076
- HIV | FullPipeline_iso: delta_MCC=-0.1138, delta_ECE=-0.0202
- HIV | FullPipeline_iso: delta_MCC=-0.0569, delta_ECE=0.0393
- HIV | FullPipeline_noniso: delta_MCC=-0.0519, delta_ECE=-0.0076
- HIV | FullPipeline_noniso: delta_MCC=-0.1138, delta_ECE=-0.0202
- HIV | FullPipeline_noniso: delta_MCC=-0.0569, delta_ECE=0.0393
- SIDER_cardiac | FullPipeline_iso: delta_MCC=0.1085, delta_ECE=-0.0069
- SIDER_cardiac | FullPipeline_iso: delta_MCC=-0.0155, delta_ECE=-0.0283
- SIDER_cardiac | FullPipeline_iso: delta_MCC=-0.1429, delta_ECE=0.0313
- SIDER_cardiac | FullPipeline_noniso: delta_MCC=0.1216, delta_ECE=-0.0111
- SIDER_cardiac | FullPipeline_noniso: delta_MCC=0.0363, delta_ECE=-0.0369
- SIDER_cardiac | FullPipeline_noniso: delta_MCC=-0.0020, delta_ECE=0.0133
- SIDER_hepatobiliary | FullPipeline_iso: delta_MCC=0.0185, delta_ECE=0.0320
- SIDER_hepatobiliary | FullPipeline_iso: delta_MCC=-0.0511, delta_ECE=0.0025
- SIDER_hepatobiliary | FullPipeline_iso: delta_MCC=0.0399, delta_ECE=-0.0087
- SIDER_hepatobiliary | FullPipeline_noniso: delta_MCC=-0.0335, delta_ECE=0.0016
- SIDER_hepatobiliary | FullPipeline_noniso: delta_MCC=-0.0162, delta_ECE=0.0030
- SIDER_hepatobiliary | FullPipeline_noniso: delta_MCC=0.0162, delta_ECE=-0.0067
- SIDER_renal | FullPipeline_iso: delta_MCC=-0.1401, delta_ECE=0.0198
- SIDER_renal | FullPipeline_iso: delta_MCC=0.0012, delta_ECE=0.0147
- SIDER_renal | FullPipeline_iso: delta_MCC=0.0637, delta_ECE=-0.0072
- SIDER_renal | FullPipeline_noniso: delta_MCC=-0.0024, delta_ECE=0.0061
- SIDER_renal | FullPipeline_noniso: delta_MCC=-0.0126, delta_ECE=0.0095
- SIDER_renal | FullPipeline_noniso: delta_MCC=0.0880, delta_ECE=-0.0329
- Tox21_ARE | FullPipeline_iso: delta_MCC=0.0863, delta_ECE=-0.0614
- Tox21_ARE | FullPipeline_iso: delta_MCC=0.0443, delta_ECE=-0.0430
- Tox21_ARE | FullPipeline_iso: delta_MCC=0.0218, delta_ECE=0.0308
- Tox21_ARE | FullPipeline_noniso: delta_MCC=0.0023, delta_ECE=-0.0230
- Tox21_ARE | FullPipeline_noniso: delta_MCC=0.0333, delta_ECE=-0.0428
- Tox21_ARE | FullPipeline_noniso: delta_MCC=0.0899, delta_ECE=-0.0123
- Tox21_AhR | FullPipeline_iso: delta_MCC=-0.0757, delta_ECE=0.0271
- Tox21_AhR | FullPipeline_iso: delta_MCC=0.0507, delta_ECE=-0.0421
- Tox21_AhR | FullPipeline_iso: delta_MCC=0.0357, delta_ECE=0.0600
- Tox21_AhR | FullPipeline_noniso: delta_MCC=-0.0359, delta_ECE=0.0088
- Tox21_AhR | FullPipeline_noniso: delta_MCC=-0.0080, delta_ECE=0.0091
- Tox21_AhR | FullPipeline_noniso: delta_MCC=-0.0101, delta_ECE=0.0013
- Tox21_p53 | FullPipeline_iso: delta_MCC=0.0432, delta_ECE=-0.0216
- Tox21_p53 | FullPipeline_iso: delta_MCC=-0.0131, delta_ECE=-0.0911
- Tox21_p53 | FullPipeline_iso: delta_MCC=0.0128, delta_ECE=-0.0096
- Tox21_p53 | FullPipeline_noniso: delta_MCC=0.0388, delta_ECE=-0.0538
- Tox21_p53 | FullPipeline_noniso: delta_MCC=-0.0182, delta_ECE=-0.0100
- Tox21_p53 | FullPipeline_noniso: delta_MCC=0.0608, delta_ECE=-0.0205
- ToxCast_AhR | FullPipeline_iso: delta_MCC=-0.0034, delta_ECE=-0.0316
- ToxCast_AhR | FullPipeline_iso: delta_MCC=-0.0163, delta_ECE=0.0424
- ToxCast_AhR | FullPipeline_iso: delta_MCC=0.0053, delta_ECE=-0.0147
- ToxCast_AhR | FullPipeline_noniso: delta_MCC=-0.0224, delta_ECE=0.0296
- ToxCast_AhR | FullPipeline_noniso: delta_MCC=0.0536, delta_ECE=0.0309
- ToxCast_AhR | FullPipeline_noniso: delta_MCC=-0.0101, delta_ECE=-0.0244
- ToxCast_Aromatase | FullPipeline_iso: delta_MCC=-0.0515, delta_ECE=0.0285
- ToxCast_Aromatase | FullPipeline_iso: delta_MCC=0.0377, delta_ECE=0.0531
- ToxCast_Aromatase | FullPipeline_iso: delta_MCC=0.0613, delta_ECE=0.0634
- ToxCast_Aromatase | FullPipeline_noniso: delta_MCC=-0.0432, delta_ECE=0.0263
- ToxCast_Aromatase | FullPipeline_noniso: delta_MCC=0.0959, delta_ECE=0.0725
- ToxCast_Aromatase | FullPipeline_noniso: delta_MCC=0.0673, delta_ECE=0.0706
