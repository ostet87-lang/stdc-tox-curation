import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit import RDLogger
from rdkit.Chem import AllChem
from scipy import sparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    matthews_corrcoef,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.utils.class_weight import compute_sample_weight
from tqdm import tqdm

from config import (
    DATA_PROCESSED,
    EVAL_PROFILES,
    FEATURES,
    FINGERPRINT_BITS,
    FINGERPRINT_RADIUS,
    TABLES,
)
from curation import add_descriptors
from utils import set_seed

warnings.filterwarnings("ignore")
RDLogger.DisableLog("rdApp.*")


def smiles_to_fp(smiles):
    mol = Chem.MolFromSmiles(str(smiles))
    if mol is None:
        return np.zeros(FINGERPRINT_BITS, dtype=np.uint8)
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, FINGERPRINT_RADIUS, nBits=FINGERPRINT_BITS)
    arr = np.zeros((FINGERPRINT_BITS,), dtype=np.uint8)
    DataStructs.ConvertToNumpyArray(fp, arr)
    return arr


def featurize(df):
    arr = np.vstack([smiles_to_fp(s) for s in df["smiles"]])
    return arr.astype(np.float32)


def featurize_cached(dataset, condition, df):
    FEATURES.mkdir(parents=True, exist_ok=True)
    cache = FEATURES / f"{dataset}__{condition}__morgan{FINGERPRINT_BITS}.npz"
    smiles_cache = FEATURES / f"{dataset}__{condition}__rows.csv"
    if cache.exists() and smiles_cache.exists():
        cached_rows = pd.read_csv(smiles_cache)
        if len(cached_rows) == len(df) and cached_rows["smiles"].astype(str).tolist() == df["smiles"].astype(str).tolist():
            return np.load(cache)["x"]
    x = featurize(df)
    np.savez_compressed(cache, x=x)
    df[["smiles", "label"]].to_csv(smiles_cache, index=False)
    return x


def expected_calibration_error(y_true, y_prob, bins=10):
    y_true = np.asarray(y_true)
    y_prob = np.asarray(y_prob)
    edges = np.linspace(0.0, 1.0, bins + 1)
    ece = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        mask = (y_prob >= lo) & (y_prob < hi if hi < 1 else y_prob <= hi)
        if mask.sum() == 0:
            continue
        ece += (mask.sum() / len(y_prob)) * abs(y_true[mask].mean() - y_prob[mask].mean())
    return float(ece)


def leverage_ad_flags(x_train, x_test):
    train_dense = np.asarray(x_train, dtype=np.float32)
    test_dense = np.asarray(x_test, dtype=np.float32)
    active = train_dense.var(axis=0) > 0
    active_idx = np.where(active)[0][:256]
    if len(active_idx) < 5:
        return np.ones(len(test_dense), dtype=bool)
    tr = train_dense[:, active_idx]
    te = test_dense[:, active_idx]
    mu = tr.mean(axis=0)
    cov = np.cov(tr, rowvar=False) + np.eye(tr.shape[1]) * 1e-4
    inv = np.linalg.pinv(cov)
    train_dist = np.sum((tr - mu) @ inv * (tr - mu), axis=1)
    test_dist = np.sum((te - mu) @ inv * (te - mu), axis=1)
    cutoff = np.quantile(train_dist, 0.95)
    return test_dist <= cutoff


def metrics_dict(y_true, y_prob, ad_in=None):
    y_pred = (y_prob >= 0.5).astype(int)
    out = {
        "MCC": matthews_corrcoef(y_true, y_pred),
        "ROC_AUC": roc_auc_score(y_true, y_prob) if len(np.unique(y_true)) == 2 else np.nan,
        "PR_AUC": average_precision_score(y_true, y_prob) if len(np.unique(y_true)) == 2 else np.nan,
        "Balanced_Accuracy": balanced_accuracy_score(y_true, y_pred),
        "Brier": brier_score_loss(y_true, y_prob),
        "ECE": expected_calibration_error(y_true, y_prob),
    }
    if ad_in is not None and len(np.unique(ad_in)) > 1:
        for label, mask in [("AD_in", ad_in), ("AD_out", ~ad_in)]:
            if mask.sum() >= 5 and len(np.unique(y_true[mask])) == 2:
                out[f"{label}_ROC_AUC"] = roc_auc_score(y_true[mask], y_prob[mask])
            else:
                out[f"{label}_ROC_AUC"] = np.nan
            out[f"{label}_n"] = int(mask.sum())
    return out


def build_model(name, seed):
    if name == "RandomForest":
        return RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            class_weight="balanced",
            n_jobs=-1,
            random_state=seed,
        )
    if name == "XGBoost":
        from xgboost import XGBClassifier

        return XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="binary:logistic",
            eval_metric="logloss",
            n_jobs=-1,
            random_state=seed,
        )
    if name == "LightGBM":
        from lightgbm import LGBMClassifier

        return LGBMClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            class_weight="balanced",
            n_jobs=-1,
            random_state=seed,
            verbose=-1,
        )
    if name == "TorchMLP":
        return MLPClassifier(
            hidden_layer_sizes=(256, 64),
            activation="relu",
            solver="adam",
            alpha=1e-4,
            batch_size=128,
            max_iter=35,
            random_state=seed,
            early_stopping=True,
        )
    raise ValueError(f"Unknown model: {name}")


def evaluate_one(dataset, condition, model_name, seed, test_size, max_rows=None):
    path = DATA_PROCESSED / dataset / f"{condition}.parquet"
    if not path.exists():
        return None
    df = pd.read_parquet(path)
    df = df.dropna(subset=["smiles", "label"]).copy()
    if max_rows and len(df) > max_rows:
        df = df.sample(max_rows, random_state=seed).copy()
    if len(df) < 50 or df["label"].nunique() < 2:
        return None
    y = df["label"].astype(int).to_numpy()
    stratify = y if min(np.bincount(y)) >= 2 else None
    train_idx, test_idx = train_test_split(
        np.arange(len(df)),
        test_size=test_size,
        random_state=seed,
        stratify=stratify,
    )
    x = featurize_cached(dataset, condition, df)
    x_train, x_test = x[train_idx], x[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    set_seed(seed)
    model = build_model(model_name, seed)
    start = time.perf_counter()
    if model_name == "XGBoost":
        sample_weight = compute_sample_weight("balanced", y_train)
        model.fit(x_train, y_train, sample_weight=sample_weight)
    else:
        model.fit(x_train, y_train)
    train_seconds = time.perf_counter() - start
    if hasattr(model, "predict_proba"):
        y_prob = model.predict_proba(x_test)[:, 1]
    else:
        y_prob = model.decision_function(x_test)
    ad_in = leverage_ad_flags(x_train, x_test)
    row = {
        "dataset": dataset,
        "condition": condition,
        "model": model_name,
        "seed": seed,
        "n_total": len(df),
        "n_train": len(train_idx),
        "n_test": len(test_idx),
        "positive_prevalence": float(y.mean()),
        "train_seconds": float(train_seconds),
    }
    row.update(metrics_dict(y_test, y_prob, ad_in=ad_in))
    row["y_true"] = "|".join(map(str, y_test.tolist()))
    row["y_prob"] = "|".join(map(lambda v: f"{float(v):.8f}", np.asarray(y_prob).tolist()))
    return row


def run_evaluation(profile="full"):
    cfg = EVAL_PROFILES[profile]
    models_by_condition = {}
    for condition in cfg["conditions"]:
        models = list(cfg["models"])
        if profile == "full" and "torch_conditions" in cfg and condition not in cfg["torch_conditions"]:
            models = [m for m in models if m != "TorchMLP"]
        models_by_condition[condition] = models
    rows = []
    checkpoint = TABLES / f"model_results_{profile}_checkpoint.csv"
    completed = set()
    if checkpoint.exists() and checkpoint.stat().st_size > 0:
        old = pd.read_csv(checkpoint)
        if {"dataset", "condition", "model", "seed"}.issubset(old.columns):
            rows = old.to_dict("records")
            completed = set(zip(old["dataset"], old["condition"], old["model"], old["seed"]))
    tasks = [
        (d, c, m, s)
        for d in cfg["datasets"]
        for c in cfg["conditions"]
        for m in models_by_condition[c]
        for s in cfg["seeds"]
    ]
    for dataset, condition, model, seed in tqdm(tasks, desc=f"evaluation:{profile}"):
        if (dataset, condition, model, seed) in completed:
            continue
        try:
            row = evaluate_one(
                dataset,
                condition,
                model,
                seed,
                test_size=cfg["test_size"],
                max_rows=cfg.get("dataset_max_rows", {}).get(dataset, cfg["max_rows"]),
            )
            if row:
                rows.append(row)
        except Exception as exc:
            rows.append(
                {
                    "dataset": dataset,
                    "condition": condition,
                    "model": model,
                    "seed": seed,
                    "error": repr(exc),
                }
            )
        if rows:
            pd.DataFrame(rows).to_csv(checkpoint, index=False)
    out = pd.DataFrame(rows)
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / f"model_results_{profile}.csv", index=False)
    return out


if __name__ == "__main__":
    print(run_evaluation("smoke").head().to_string(index=False))
