import time
import warnings

import numpy as np
import pandas as pd
import torch
from rdkit import Chem
from rdkit import RDLogger
from sklearn.metrics import average_precision_score, balanced_accuracy_score, brier_score_loss, matthews_corrcoef, roc_auc_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, Dataset
from tqdm import tqdm

from config import DATASETS, DATA_PROCESSED, TABLES
from modeling import expected_calibration_error
from utils import set_seed

warnings.filterwarnings("ignore")
RDLogger.DisableLog("rdApp.*")

ATOM_TYPES = [1, 5, 6, 7, 8, 9, 14, 15, 16, 17, 35, 53]
MAX_ATOMS = 128


def atom_feature(atom):
    z = atom.GetAtomicNum()
    out = [1.0 if z == t else 0.0 for t in ATOM_TYPES]
    out.extend(
        [
            atom.GetDegree() / 4.0,
            atom.GetFormalCharge() / 3.0,
            float(atom.GetIsAromatic()),
            atom.GetTotalNumHs() / 4.0,
        ]
    )
    return out


def mol_to_graph(smiles):
    mol = Chem.MolFromSmiles(str(smiles))
    if mol is None:
        return None
    n = min(mol.GetNumAtoms(), MAX_ATOMS)
    x = np.zeros((MAX_ATOMS, len(ATOM_TYPES) + 4), dtype=np.float32)
    a = np.zeros((MAX_ATOMS, MAX_ATOMS), dtype=np.float32)
    for i, atom in enumerate(mol.GetAtoms()):
        if i >= MAX_ATOMS:
            break
        x[i] = atom_feature(atom)
        a[i, i] = 1.0
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if i < MAX_ATOMS and j < MAX_ATOMS:
            a[i, j] = 1.0
            a[j, i] = 1.0
    deg = a.sum(axis=1)
    deg[deg == 0] = 1.0
    d_inv_sqrt = 1.0 / np.sqrt(deg)
    a = d_inv_sqrt[:, None] * a * d_inv_sqrt[None, :]
    mask = np.zeros(MAX_ATOMS, dtype=np.float32)
    mask[:n] = 1.0
    return x, a, mask


class MolDataset(Dataset):
    def __init__(self, df):
        self.items = []
        for _, row in df.iterrows():
            graph = mol_to_graph(row["smiles"])
            if graph is not None:
                self.items.append((*graph, int(row["label"])))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, idx):
        x, a, mask, y = self.items[idx]
        return torch.tensor(x), torch.tensor(a), torch.tensor(mask), torch.tensor(y, dtype=torch.float32)


class SimpleGCN(nn.Module):
    def __init__(self, in_dim, hidden=64):
        super().__init__()
        self.lin1 = nn.Linear(in_dim, hidden)
        self.lin2 = nn.Linear(hidden, hidden)
        self.cls = nn.Sequential(nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(0.2), nn.Linear(hidden, 1))

    def forward(self, x, a, mask):
        h = torch.relu(self.lin1(torch.bmm(a, x)))
        h = torch.relu(self.lin2(torch.bmm(a, h)))
        h = h * mask.unsqueeze(-1)
        pooled = h.sum(dim=1) / mask.sum(dim=1, keepdim=True).clamp_min(1.0)
        return self.cls(pooled).squeeze(-1)


def metrics(y_true, y_prob):
    y_pred = (y_prob >= 0.5).astype(int)
    return {
        "MCC": matthews_corrcoef(y_true, y_pred),
        "ROC_AUC": roc_auc_score(y_true, y_prob) if len(np.unique(y_true)) == 2 else np.nan,
        "PR_AUC": average_precision_score(y_true, y_prob) if len(np.unique(y_true)) == 2 else np.nan,
        "Balanced_Accuracy": balanced_accuracy_score(y_true, y_pred),
        "Brier": brier_score_loss(y_true, y_prob),
        "ECE": expected_calibration_error(y_true, y_prob),
    }


def train_eval(dataset, condition, seed, max_rows=None, epochs=8):
    path = DATA_PROCESSED / dataset / f"{condition}.parquet"
    df = pd.read_parquet(path).dropna(subset=["smiles", "label"]).copy()
    if max_rows and len(df) > max_rows:
        df = df.sample(max_rows, random_state=seed).copy()
    y = df["label"].astype(int).to_numpy()
    stratify = y if min(np.bincount(y)) >= 2 else None
    train_idx, test_idx = train_test_split(np.arange(len(df)), test_size=0.2, random_state=seed, stratify=stratify)
    train_ds = MolDataset(df.iloc[train_idx])
    test_ds = MolDataset(df.iloc[test_idx])
    train_loader = DataLoader(train_ds, batch_size=64, shuffle=True)
    test_loader = DataLoader(test_ds, batch_size=128, shuffle=False)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    set_seed(seed)
    model = SimpleGCN(len(ATOM_TYPES) + 4).to(device)
    labels = df.iloc[train_idx]["label"].astype(int).to_numpy()
    pos = max(labels.sum(), 1)
    neg = max(len(labels) - pos, 1)
    criterion = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([neg / pos], dtype=torch.float32, device=device))
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-5)
    start = time.perf_counter()
    model.train()
    for _ in range(epochs):
        for x, a, mask, yy in train_loader:
            x, a, mask, yy = x.to(device), a.to(device), mask.to(device), yy.to(device)
            opt.zero_grad()
            loss = criterion(model(x, a, mask), yy)
            loss.backward()
            opt.step()
    train_seconds = time.perf_counter() - start
    model.eval()
    probs, truths = [], []
    with torch.no_grad():
        for x, a, mask, yy in test_loader:
            logit = model(x.to(device), a.to(device), mask.to(device))
            probs.append(torch.sigmoid(logit).cpu().numpy())
            truths.append(yy.numpy())
    y_prob = np.concatenate(probs)
    y_true = np.concatenate(truths).astype(int)
    row = {
        "dataset": dataset,
        "condition": condition,
        "model": "SimpleGCN",
        "seed": seed,
        "n_total": len(df),
        "n_train": len(train_ds),
        "n_test": len(test_ds),
        "positive_prevalence": float(y.mean()),
        "train_seconds": float(train_seconds),
        "y_true": "|".join(map(str, y_true.tolist())),
        "y_prob": "|".join(map(lambda v: f"{float(v):.8f}", y_prob.tolist())),
    }
    row.update(metrics(y_true, y_prob))
    return row


def run_gnn():
    datasets = list(DATASETS.keys())
    conditions = ["Baseline", "FullPipeline_noniso", "FullPipeline_iso"]
    seeds = [11, 22, 33]
    checkpoint = TABLES / "gnn_results_checkpoint.csv"
    rows = []
    completed = set()
    if checkpoint.exists():
        old = pd.read_csv(checkpoint)
        rows = old.to_dict("records")
        completed = set(zip(old["dataset"], old["condition"], old["seed"]))
    tasks = [(d, c, s) for d in datasets for c in conditions for s in seeds]
    for dataset, condition, seed in tqdm(tasks, desc="SimpleGCN"):
        if (dataset, condition, seed) in completed:
            continue
        max_rows = 2500 if dataset in {"HIV", "ToxCast_AhR", "ToxCast_Aromatase"} else None
        try:
            rows.append(train_eval(dataset, condition, seed, max_rows=max_rows, epochs=8))
        except Exception as exc:
            rows.append({"dataset": dataset, "condition": condition, "model": "SimpleGCN", "seed": seed, "error": repr(exc)})
        pd.DataFrame(rows).to_csv(checkpoint, index=False)
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "gnn_results.csv", index=False)
    return out


if __name__ == "__main__":
    run_gnn()
