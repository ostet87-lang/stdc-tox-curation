from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

from config import DATASETS, DATA_RAW
from utils import sha256_file


def download_file(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with destination.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)


def read_dataset(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def build_manifest(force: bool = False) -> pd.DataFrame:
    rows = []
    for name, meta in DATASETS.items():
        path = DATA_RAW / meta["file"]
        if force or not path.exists():
            download_file(meta["url"], path)
        df = read_dataset(path)
        smiles_col = meta["smiles_col"]
        label_col = meta["label_col"]
        usable = df[[smiles_col, label_col]].copy()
        rows.append(
            {
                "dataset": name,
                "source_url": meta["url"],
                "local_file": str(path),
                "downloaded_at": datetime.now().isoformat(timespec="seconds"),
                "sha256": sha256_file(path),
                "file_size_bytes": path.stat().st_size,
                "rows_raw": len(df),
                "smiles_col": smiles_col,
                "label_col": label_col,
                "missing_smiles": int(usable[smiles_col].isna().sum()),
                "missing_labels": int(usable[label_col].isna().sum()),
                "positive_count": int((usable[label_col] == 1).sum()),
                "negative_count": int((usable[label_col] == 0).sum()),
                "positive_prevalence": float((usable[label_col] == 1).mean(skipna=True)),
            }
        )
    manifest = pd.DataFrame(rows)
    manifest.to_csv(DATA_RAW / "dataset_manifest.csv", index=False)
    return manifest


if __name__ == "__main__":
    print(build_manifest(force=False).to_string(index=False))
