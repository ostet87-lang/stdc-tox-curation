Reproducible result summary
===========================

Evaluation profile: revision

Baseline-to-full-pipeline MCC deltas:
- BACE | LightGBM | FullPipeline_iso: mean delta=0.0427, positive frequency=0.80, FDR p=0.9776
- BACE | LightGBM | FullPipeline_noniso: mean delta=0.0506, positive frequency=0.80, FDR p=0.8438
- BACE | RandomForest | FullPipeline_iso: mean delta=0.0222, positive frequency=0.60, FDR p=1
- BACE | RandomForest | FullPipeline_noniso: mean delta=0.0334, positive frequency=0.80, FDR p=0.9346
- BACE | XGBoost | FullPipeline_iso: mean delta=0.0323, positive frequency=0.60, FDR p=1
- BACE | XGBoost | FullPipeline_noniso: mean delta=0.0459, positive frequency=0.80, FDR p=0.8804
- BBBP | LightGBM | FullPipeline_iso: mean delta=-0.0737, positive frequency=0.00, FDR p=0.8438
- BBBP | LightGBM | FullPipeline_noniso: mean delta=-0.0221, positive frequency=0.40, FDR p=0.9776
- BBBP | RandomForest | FullPipeline_iso: mean delta=-0.0681, positive frequency=0.00, FDR p=0.8438
- BBBP | RandomForest | FullPipeline_noniso: mean delta=-0.0236, positive frequency=0.40, FDR p=0.9776
- BBBP | XGBoost | FullPipeline_iso: mean delta=-0.0409, positive frequency=0.20, FDR p=0.8804
- BBBP | XGBoost | FullPipeline_noniso: mean delta=0.0008, positive frequency=0.60, FDR p=1
- ClinTox | LightGBM | FullPipeline_iso: mean delta=-0.0989, positive frequency=0.40, FDR p=0.9346
- ClinTox | LightGBM | FullPipeline_noniso: mean delta=0.0152, positive frequency=0.60, FDR p=1
- ClinTox | RandomForest | FullPipeline_iso: mean delta=-0.1863, positive frequency=0.00, FDR p=0.8438
- ClinTox | RandomForest | FullPipeline_noniso: mean delta=-0.0864, positive frequency=0.40, FDR p=0.9346
- ClinTox | XGBoost | FullPipeline_iso: mean delta=-0.0757, positive frequency=0.40, FDR p=1
- ClinTox | XGBoost | FullPipeline_noniso: mean delta=-0.0314, positive frequency=0.60, FDR p=1
- HIV | LightGBM | FullPipeline_iso: mean delta=-0.0483, positive frequency=0.00, FDR p=0.8438
- HIV | LightGBM | FullPipeline_noniso: mean delta=-0.0483, positive frequency=0.00, FDR p=0.8438
- HIV | RandomForest | FullPipeline_iso: mean delta=0.0072, positive frequency=0.20, FDR p=1
- HIV | RandomForest | FullPipeline_noniso: mean delta=0.0072, positive frequency=0.20, FDR p=1
- HIV | XGBoost | FullPipeline_iso: mean delta=-0.0491, positive frequency=0.40, FDR p=0.9346
- HIV | XGBoost | FullPipeline_noniso: mean delta=-0.0491, positive frequency=0.40, FDR p=0.9346
- SIDER_cardiac | LightGBM | FullPipeline_iso: mean delta=0.0370, positive frequency=0.60, FDR p=1
- SIDER_cardiac | LightGBM | FullPipeline_noniso: mean delta=0.0535, positive frequency=0.80, FDR p=0.8804
- SIDER_cardiac | RandomForest | FullPipeline_iso: mean delta=0.0335, positive frequency=0.80, FDR p=0.9776
- SIDER_cardiac | RandomForest | FullPipeline_noniso: mean delta=0.0156, positive frequency=0.60, FDR p=1
- SIDER_cardiac | XGBoost | FullPipeline_iso: mean delta=0.0158, positive frequency=0.60, FDR p=1
- SIDER_cardiac | XGBoost | FullPipeline_noniso: mean delta=0.0045, positive frequency=0.40, FDR p=1
- SIDER_hepatobiliary | LightGBM | FullPipeline_iso: mean delta=-0.0138, positive frequency=0.60, FDR p=1
- SIDER_hepatobiliary | LightGBM | FullPipeline_noniso: mean delta=-0.0492, positive frequency=0.20, FDR p=0.9346
- SIDER_hepatobiliary | RandomForest | FullPipeline_iso: mean delta=0.0223, positive frequency=0.60, FDR p=1
- SIDER_hepatobiliary | RandomForest | FullPipeline_noniso: mean delta=-0.0006, positive frequency=0.60, FDR p=1
- SIDER_hepatobiliary | XGBoost | FullPipeline_iso: mean delta=0.0514, positive frequency=0.80, FDR p=0.8804
- SIDER_hepatobiliary | XGBoost | FullPipeline_noniso: mean delta=-0.0125, positive frequency=0.60, FDR p=1
- SIDER_renal | LightGBM | FullPipeline_iso: mean delta=-0.0096, positive frequency=0.40, FDR p=1
- SIDER_renal | LightGBM | FullPipeline_noniso: mean delta=0.0011, positive frequency=0.60, FDR p=1
- SIDER_renal | RandomForest | FullPipeline_iso: mean delta=-0.0544, positive frequency=0.20, FDR p=0.8438
- SIDER_renal | RandomForest | FullPipeline_noniso: mean delta=-0.0087, positive frequency=0.40, FDR p=1
- SIDER_renal | XGBoost | FullPipeline_iso: mean delta=-0.0507, positive frequency=0.40, FDR p=1
- SIDER_renal | XGBoost | FullPipeline_noniso: mean delta=-0.0764, positive frequency=0.00, FDR p=0.8438
- Tox21_ARE | LightGBM | FullPipeline_iso: mean delta=0.0031, positive frequency=0.60, FDR p=1
- Tox21_ARE | LightGBM | FullPipeline_noniso: mean delta=-0.0127, positive frequency=0.60, FDR p=1
- Tox21_ARE | RandomForest | FullPipeline_iso: mean delta=-0.0021, positive frequency=0.40, FDR p=1
- Tox21_ARE | RandomForest | FullPipeline_noniso: mean delta=-0.0136, positive frequency=0.40, FDR p=1
- Tox21_ARE | XGBoost | FullPipeline_iso: mean delta=-0.0017, positive frequency=0.60, FDR p=1
- Tox21_ARE | XGBoost | FullPipeline_noniso: mean delta=-0.0134, positive frequency=0.40, FDR p=1
- Tox21_AhR | LightGBM | FullPipeline_iso: mean delta=0.0265, positive frequency=0.80, FDR p=0.9776
- Tox21_AhR | LightGBM | FullPipeline_noniso: mean delta=-0.0109, positive frequency=0.20, FDR p=0.9346
- Tox21_AhR | RandomForest | FullPipeline_iso: mean delta=0.0072, positive frequency=0.40, FDR p=1
- Tox21_AhR | RandomForest | FullPipeline_noniso: mean delta=-0.0408, positive frequency=0.20, FDR p=0.8438
- Tox21_AhR | XGBoost | FullPipeline_iso: mean delta=0.0138, positive frequency=0.60, FDR p=0.9776
- Tox21_AhR | XGBoost | FullPipeline_noniso: mean delta=-0.0434, positive frequency=0.20, FDR p=0.8438
- Tox21_p53 | LightGBM | FullPipeline_iso: mean delta=0.0037, positive frequency=0.60, FDR p=1
- Tox21_p53 | LightGBM | FullPipeline_noniso: mean delta=-0.0262, positive frequency=0.20, FDR p=0.8438
- Tox21_p53 | RandomForest | FullPipeline_iso: mean delta=-0.0141, positive frequency=0.40, FDR p=1
- Tox21_p53 | RandomForest | FullPipeline_noniso: mean delta=-0.0376, positive frequency=0.40, FDR p=1
- Tox21_p53 | XGBoost | FullPipeline_iso: mean delta=-0.0120, positive frequency=0.40, FDR p=1
- Tox21_p53 | XGBoost | FullPipeline_noniso: mean delta=-0.0075, positive frequency=0.40, FDR p=1
- ToxCast_AhR | LightGBM | FullPipeline_iso: mean delta=0.0241, positive frequency=0.80, FDR p=0.8804
- ToxCast_AhR | LightGBM | FullPipeline_noniso: mean delta=-0.0081, positive frequency=0.20, FDR p=1
- ToxCast_AhR | RandomForest | FullPipeline_iso: mean delta=0.0383, positive frequency=0.60, FDR p=0.9346
- ToxCast_AhR | RandomForest | FullPipeline_noniso: mean delta=-0.0396, positive frequency=0.20, FDR p=0.9776
- ToxCast_AhR | XGBoost | FullPipeline_iso: mean delta=0.0382, positive frequency=0.80, FDR p=0.8438
- ToxCast_AhR | XGBoost | FullPipeline_noniso: mean delta=-0.0212, positive frequency=0.40, FDR p=0.9346
- ToxCast_Aromatase | LightGBM | FullPipeline_iso: mean delta=-0.0084, positive frequency=0.20, FDR p=1
- ToxCast_Aromatase | LightGBM | FullPipeline_noniso: mean delta=0.0030, positive frequency=0.60, FDR p=1
- ToxCast_Aromatase | RandomForest | FullPipeline_iso: mean delta=-0.0185, positive frequency=0.40, FDR p=1
- ToxCast_Aromatase | RandomForest | FullPipeline_noniso: mean delta=-0.0537, positive frequency=0.20, FDR p=0.8804
- ToxCast_Aromatase | XGBoost | FullPipeline_iso: mean delta=0.0008, positive frequency=0.40, FDR p=1
- ToxCast_Aromatase | XGBoost | FullPipeline_noniso: mean delta=-0.0232, positive frequency=0.40, FDR p=0.9776

Quality diagnostic outputs are available in quality_scores.csv, quality_random_weight_rank_summary.csv and quality_pareto_summary.csv.