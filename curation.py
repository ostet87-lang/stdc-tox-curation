from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit import RDLogger
from rdkit.Chem import Descriptors, Lipinski, rdMolDescriptors
from sklearn.covariance import MinCovDet
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from config import (
    ALLOWED_ELEMENTS,
    DATASETS,
    DATA_PROCESSED,
    DATA_RAW,
    DESCRIPTOR_COLUMNS,
)
from utils import timed

RDLogger.DisableLog("rdApp.*")


def read_raw_dataset(dataset: str) -> pd.DataFrame:
    meta = DATASETS[dataset]
    df = pd.read_csv(DATA_RAW / meta["file"])
    out = df[[meta["smiles_col"], meta["label_col"]]].copy()
    out.columns = ["raw_smiles", "label"]
    out["dataset"] = dataset
    out["row_id"] = np.arange(len(out))
    return out


def parse_mol(smiles):
    if pd.isna(smiles) or str(smiles).strip() == "":
        return None
    try:
        return Chem.MolFromSmiles(str(smiles))
    except Exception:
        return None


def canonicalize(smiles, isomeric: bool):
    mol = parse_mol(smiles)
    if mol is None:
        return None
    try:
        return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=isomeric)
    except Exception:
        return None


def largest_fragment_smiles(smiles, isomeric: bool):
    mol = parse_mol(smiles)
    if mol is None:
        return None
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=True)
    if not frags:
        return None
    largest = max(frags, key=lambda m: m.GetNumHeavyAtoms())
    return Chem.MolToSmiles(largest, canonical=True, isomericSmiles=isomeric)


def element_valid(smiles):
    mol = parse_mol(smiles)
    if mol is None:
        return False
    return all(atom.GetSymbol() in ALLOWED_ELEMENTS for atom in mol.GetAtoms())


def descriptor_row(smiles):
    mol = parse_mol(smiles)
    if mol is None:
        return {c: np.nan for c in DESCRIPTOR_COLUMNS}
    return {
        "MolWt": Descriptors.MolWt(mol),
        "MolLogP": Descriptors.MolLogP(mol),
        "TPSA": rdMolDescriptors.CalcTPSA(mol),
        "NumHDonors": Lipinski.NumHDonors(mol),
        "NumHAcceptors": Lipinski.NumHAcceptors(mol),
        "NumRotatableBonds": Lipinski.NumRotatableBonds(mol),
        "RingCount": rdMolDescriptors.CalcNumRings(mol),
        "HeavyAtomCount": mol.GetNumHeavyAtoms(),
        "NumAromaticRings": rdMolDescriptors.CalcNumAromaticRings(mol),
    }


def add_descriptors(df):
    desc = pd.DataFrame([descriptor_row(s) for s in df["smiles"]], index=df.index)
    return pd.concat([df.reset_index(drop=True), desc.reset_index(drop=True)], axis=1)


def remove_duplicates_and_conflicts(df, remove_conflicts=False):
    counts = df.groupby("smiles")["label"].nunique()
    conflict_smiles = set(counts[counts > 1].index)
    same_label = df[~df["smiles"].isin(conflict_smiles)].copy()
    deduped = same_label.drop_duplicates(subset=["smiles", "label"], keep="first")
    if remove_conflicts:
        return deduped, len(df) - len(deduped), len(conflict_smiles)
    conflicts = df[df["smiles"].isin(conflict_smiles)]
    combined = pd.concat([deduped, conflicts], ignore_index=True)
    return combined, len(df) - len(combined), len(conflict_smiles)


def resolve_conflicts_by_majority_vote(df):
    if df.empty:
        return df.copy()
    rows = []
    for smiles, grp in df.groupby("smiles", sort=False):
        if grp["label"].nunique() == 1:
            rows.append(grp.iloc[[0]])
            continue
        label_counts = grp["label"].value_counts()
        if label_counts.iloc[0] == label_counts.iloc[1] if len(label_counts) > 1 else False:
            continue
        winner = int(label_counts.idxmax())
        kept = grp[grp["label"] == winner].iloc[[0]].copy()
        kept["conflict_resolution"] = "majority_vote"
        rows.append(kept)
    if not rows:
        return df.iloc[0:0].copy()
    out = pd.concat(rows, ignore_index=True)
    return out


def remove_mw_iqr_outliers(df, multiplier=3.0):
    d = add_descriptors(df) if "MolWt" not in df.columns else df.copy()
    q1, q3 = d["MolWt"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - multiplier * iqr, q3 + multiplier * iqr
    return d[(d["MolWt"] >= lo) & (d["MolWt"] <= hi)].copy()


def remove_multivariate_outliers(df, contamination=0.02):
    d = add_descriptors(df) if not set(DESCRIPTOR_COLUMNS).issubset(df.columns) else df.copy()
    x = d[DESCRIPTOR_COLUMNS].replace([np.inf, -np.inf], np.nan).dropna()
    if len(x) < 25:
        return d.copy()
    scaler = StandardScaler()
    xs = scaler.fit_transform(x)
    contamination = min(max(contamination, 0.005), 0.08)
    try:
        fit_x = xs
        if len(xs) > 12000:
            rng = np.random.default_rng(42)
            fit_x = xs[rng.choice(len(xs), size=12000, replace=False)]
        iso = IsolationForest(contamination=contamination, random_state=42)
        iso.fit(fit_x)
        keep = iso.predict(xs) == 1
        kept_index = x.index[keep]
    except Exception:
        mcd = MinCovDet(random_state=42).fit(xs)
        dist = mcd.mahalanobis(xs)
        cutoff = np.quantile(dist, 1 - contamination)
        kept_index = x.index[dist <= cutoff]
    return d.loc[kept_index].copy()


def summarize_frame(dataset, condition, df, input_n=None, elapsed=0.0, notes=""):
    n = len(df)
    pos = int((df["label"] == 1).sum()) if n else 0
    neg = int((df["label"] == 0).sum()) if n else 0
    minority = max(min(pos, neg), 1)
    majority = max(pos, neg)
    duplicates = int(df.duplicated(subset=["smiles"]).sum()) if "smiles" in df.columns else 0
    conflicts = 0
    if "smiles" in df.columns and n:
        conflicts = int((df.groupby("smiles")["label"].nunique() > 1).sum())
    return {
        "dataset": dataset,
        "condition": condition,
        "rows_input": int(input_n if input_n is not None else n),
        "rows_output": int(n),
        "rows_removed": int((input_n if input_n is not None else n) - n),
        "positive_count": pos,
        "negative_count": neg,
        "positive_prevalence": float(pos / n) if n else np.nan,
        "imbalance_ratio": float(majority / minority) if n else np.nan,
        "duplicate_rows": duplicates,
        "conflict_structures": conflicts,
        "elapsed_seconds": float(elapsed),
        "notes": notes,
    }


def baseline_dataset(dataset):
    raw = read_raw_dataset(dataset)
    df = raw.dropna(subset=["raw_smiles", "label"]).copy()
    df = df[df["label"].isin([0, 1])].copy()
    df["label"] = df["label"].astype(int)
    df["smiles"] = df["raw_smiles"].astype(str)
    return df[["dataset", "row_id", "raw_smiles", "smiles", "label"]]


def build_arm(dataset, isomeric):
    base = baseline_dataset(dataset)
    arm = "iso" if isomeric else "noniso"
    snapshots = {}
    stats = []

    current = base.copy()
    snapshots["Baseline"] = current.copy()
    stats.append(summarize_frame(dataset, "Baseline", current, len(read_raw_dataset(dataset)), 0.0))

    with timed() as elapsed:
        current = current.copy()
        current["smiles"] = current["raw_smiles"].map(lambda s: canonicalize(s, isomeric=isomeric))
        current = current.dropna(subset=["smiles"]).copy()
    name = f"StdSMILES_{arm}"
    snapshots[name] = current.copy()
    stats.append(summarize_frame(dataset, name, current, len(base), elapsed()))

    with timed() as elapsed:
        valid = current["smiles"].map(element_valid)
        current = current[valid].copy()
    name = f"Validation_{arm}"
    snapshots[name] = current.copy()
    stats.append(summarize_frame(dataset, name, current, len(snapshots[f"StdSMILES_{arm}"]), elapsed()))

    with timed() as elapsed:
        current = current.copy()
        current["had_multiple_fragments"] = current["smiles"].str.contains(".", regex=False)
        current["smiles"] = current["smiles"].map(lambda s: largest_fragment_smiles(s, isomeric=isomeric))
        current = current.dropna(subset=["smiles"]).copy()
    name = f"SaltRemoval_{arm}"
    snapshots[name] = current.copy()
    stats.append(summarize_frame(dataset, name, current, len(snapshots[f"Validation_{arm}"]), elapsed()))

    with timed() as elapsed:
        current, removed, conflicts = remove_duplicates_and_conflicts(current, remove_conflicts=False)
    name = f"Dedup_{arm}"
    snapshots[name] = current.copy()
    stats.append(summarize_frame(dataset, name, current, len(snapshots[f"SaltRemoval_{arm}"]), elapsed(), f"conflict_structures_retained={conflicts}"))

    with timed() as elapsed:
        current, removed, conflicts = remove_duplicates_and_conflicts(current, remove_conflicts=True)
    name = f"ConflictRemoval_{arm}"
    snapshots[name] = current.copy()
    stats.append(summarize_frame(dataset, name, current, len(snapshots[f"Dedup_{arm}"]), elapsed(), f"conflict_structures_removed={conflicts}"))

    with timed() as elapsed:
        mw = remove_mw_iqr_outliers(current)
    name = f"Outlier_MW_IQR_{arm}"
    snapshots[name] = mw.copy()
    stats.append(summarize_frame(dataset, name, mw, len(snapshots[f"ConflictRemoval_{arm}"]), elapsed()))

    with timed() as elapsed:
        mv = remove_multivariate_outliers(current)
    name = f"Outlier_Multivariate_{arm}"
    snapshots[name] = mv.copy()
    stats.append(summarize_frame(dataset, name, mv, len(snapshots[f"ConflictRemoval_{arm}"]), elapsed()))

    snapshots[f"FullPipeline_{arm}"] = mv.copy()
    stats.append(summarize_frame(dataset, f"FullPipeline_{arm}", mv, len(snapshots[f"Baseline"]), 0.0, "validation+salt+dedup+conflict+multivariate_outlier"))

    with timed() as elapsed:
        majority = resolve_conflicts_by_majority_vote(snapshots[f"SaltRemoval_{arm}"])
    if not majority.empty:
        majority = remove_multivariate_outliers(majority)
    name = f"ConflictMajority_{arm}"
    snapshots[name] = majority.copy()
    stats.append(summarize_frame(dataset, name, majority, len(snapshots[f"SaltRemoval_{arm}"]), elapsed(), "majority_vote_conflict_resolution"))
    return snapshots, stats


def build_all_curation_outputs():
    all_stats = []
    for dataset in DATASETS:
        print(f"curation:{dataset}", flush=True)
        dataset_dir = DATA_PROCESSED / dataset
        dataset_dir.mkdir(parents=True, exist_ok=True)
        combined_snapshots = {}
        for isomeric in [False, True]:
            snapshots, stats = build_arm(dataset, isomeric)
            combined_snapshots.update(snapshots)
            all_stats.extend(stats)
        seen = set()
        for condition, df in combined_snapshots.items():
            if condition in seen:
                continue
            seen.add(condition)
            df.to_parquet(dataset_dir / f"{condition}.parquet", index=False)
            df.to_csv(dataset_dir / f"{condition}.csv", index=False)
    stats_df = pd.DataFrame(all_stats)
    stats_df.to_csv(DATA_PROCESSED / "curation_statistics.csv", index=False)
    return stats_df


if __name__ == "__main__":
    print(build_all_curation_outputs().to_string(index=False))
