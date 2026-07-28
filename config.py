from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_INTERIM = PROJECT_ROOT / "data" / "interim"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
FEATURES = PROJECT_ROOT / "data" / "features"
RESULTS = PROJECT_ROOT / "results"
TABLES = RESULTS / "tables"
FIGURES = RESULTS / "figures"
REPORTS = RESULTS / "reports"
LOGS = PROJECT_ROOT / "logs"

for path in [DATA_RAW, DATA_INTERIM, DATA_PROCESSED, FEATURES, TABLES, FIGURES, REPORTS, LOGS]:
    path.mkdir(parents=True, exist_ok=True)

DATASETS = {
    "BBBP": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/BBBP.csv",
        "file": "BBBP.csv",
        "smiles_col": "smiles",
        "label_col": "p_np",
        "task_type": "ADME",
    },
    "BACE": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/bace.csv",
        "file": "bace.csv",
        "smiles_col": "mol",
        "label_col": "Class",
        "task_type": "target",
    },
    "ClinTox": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/clintox.csv.gz",
        "file": "clintox.csv.gz",
        "smiles_col": "smiles",
        "label_col": "CT_TOX",
        "task_type": "toxicity",
    },
    "HIV": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/HIV.csv",
        "file": "HIV.csv",
        "smiles_col": "smiles",
        "label_col": "HIV_active",
        "task_type": "ADME",
    },
    "SIDER_hepatobiliary": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz",
        "file": "sider.csv.gz",
        "smiles_col": "smiles",
        "label_col": "Hepatobiliary disorders",
        "task_type": "toxicity",
    },
    "Tox21_p53": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz",
        "file": "tox21.csv.gz",
        "smiles_col": "smiles",
        "label_col": "SR-p53",
        "task_type": "toxicity",
    },
    "Tox21_AhR": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz",
        "file": "tox21.csv.gz",
        "smiles_col": "smiles",
        "label_col": "NR-AhR",
        "task_type": "toxicity",
    },
    "Tox21_ARE": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz",
        "file": "tox21.csv.gz",
        "smiles_col": "smiles",
        "label_col": "SR-ARE",
        "task_type": "toxicity",
    },
    "SIDER_cardiac": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz",
        "file": "sider.csv.gz",
        "smiles_col": "smiles",
        "label_col": "Cardiac disorders",
        "task_type": "toxicity",
    },
    "SIDER_renal": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz",
        "file": "sider.csv.gz",
        "smiles_col": "smiles",
        "label_col": "Renal and urinary disorders",
        "task_type": "toxicity",
    },
    "ToxCast_AhR": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/toxcast_data.csv.gz",
        "file": "toxcast_data.csv.gz",
        "smiles_col": "smiles",
        "label_col": "TOX21_AhR_LUC_Agonist",
        "task_type": "toxicity",
    },
    "ToxCast_Aromatase": {
        "url": "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/toxcast_data.csv.gz",
        "file": "toxcast_data.csv.gz",
        "smiles_col": "smiles",
        "label_col": "TOX21_Aromatase_Inhibition",
        "task_type": "toxicity",
    },
}

ALLOWED_ELEMENTS = {"H", "B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "Br", "I"}

DESCRIPTOR_COLUMNS = [
    "MolWt",
    "MolLogP",
    "TPSA",
    "NumHDonors",
    "NumHAcceptors",
    "NumRotatableBonds",
    "RingCount",
    "HeavyAtomCount",
    "NumAromaticRings",
]

CURATION_CONDITIONS = [
    "Baseline",
    "StdSMILES_noniso",
    "StdSMILES_iso",
    "Validation_noniso",
    "SaltRemoval_noniso",
    "Dedup_noniso",
    "ConflictRemoval_noniso",
    "Outlier_MW_IQR_noniso",
    "Outlier_Multivariate_noniso",
    "FullPipeline_noniso",
    "Validation_iso",
    "SaltRemoval_iso",
    "Dedup_iso",
    "ConflictRemoval_iso",
    "Outlier_MW_IQR_iso",
    "Outlier_Multivariate_iso",
    "FullPipeline_iso",
]

MODELS = ["RandomForest", "XGBoost", "LightGBM", "TorchMLP"]

EVAL_PROFILES = {
    "smoke": {
        "datasets": ["BBBP", "BACE"],
        "conditions": ["Baseline", "FullPipeline_noniso", "FullPipeline_iso"],
        "models": ["RandomForest", "XGBoost", "LightGBM", "TorchMLP"],
        "seeds": [42, 123, 2026],
        "test_size": 0.2,
        "max_rows": 2500,
        "torch_epochs": 12,
    },
    "full": {
        "datasets": list(DATASETS.keys()),
        "conditions": CURATION_CONDITIONS,
        "models": MODELS,
        "seeds": [11, 22, 33, 44, 55],
        "test_size": 0.2,
        "max_rows": None,
        "dataset_max_rows": {"HIV": 5000},
        "torch_epochs": 35,
        "torch_conditions": ["Baseline", "FullPipeline_noniso", "FullPipeline_iso"],
    },
    "extended": {
        "datasets": list(DATASETS.keys()),
        "conditions": CURATION_CONDITIONS,
        "models": MODELS,
        "seeds": [11, 22, 33, 44, 55, 66, 77, 88, 99, 123],
        "test_size": 0.2,
        "max_rows": None,
        "dataset_max_rows": {"HIV": 10000},
        "torch_epochs": 35,
        "torch_conditions": ["Baseline", "FullPipeline_noniso", "FullPipeline_iso"],
    },
    "supplemental": {
        "datasets": list(DATASETS.keys()),
        "conditions": ["Baseline", "FullPipeline_noniso", "FullPipeline_iso", "ConflictMajority_noniso"],
        "models": ["RandomForest", "XGBoost", "LightGBM"],
        "seeds": [11, 22, 33, 44, 55],
        "test_size": 0.2,
        "max_rows": None,
        "dataset_max_rows": {"HIV": 5000},
        "torch_epochs": 0,
        "torch_conditions": [],
        "save_predictions": True,
    },
    "revision": {
        "datasets": list(DATASETS.keys()),
        "conditions": [
            "Baseline",
            "StdSMILES_noniso",
            "Validation_noniso",
            "SaltRemoval_noniso",
            "Dedup_noniso",
            "ConflictRemoval_noniso",
            "Outlier_Multivariate_noniso",
            "FullPipeline_noniso",
            "FullPipeline_iso",
            "ConflictMajority_noniso",
        ],
        "models": ["RandomForest", "XGBoost", "LightGBM"],
        "seeds": [11, 22, 33, 44, 55],
        "test_size": 0.2,
        "max_rows": None,
        "dataset_max_rows": {"HIV": 5000, "ToxCast_AhR": 5000, "ToxCast_Aromatase": 5000},
        "torch_epochs": 0,
        "torch_conditions": [],
        "save_predictions": True,
    },
}

FINGERPRINT_RADIUS = 2
FINGERPRINT_BITS = 2048

QUALITY_WEIGHTS = {
    "structural_integrity": 30,
    "label_consistency": 25,
    "distribution_balance": 20,
    "data_purity": 15,
    "descriptor_reasonableness": 10,
}
