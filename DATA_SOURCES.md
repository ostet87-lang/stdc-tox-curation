# Data Sources

Raw benchmark datasets are downloaded from the DeepChem MoleculeNet data mirror.

| Dataset | Source URL | Endpoint used |
|---|---|---|
| BBBP | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/BBBP.csv` | `p_np` |
| BACE | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/bace.csv` | `Class` |
| ClinTox | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/clintox.csv.gz` | `CT_TOX` |
| HIV | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/HIV.csv` | `HIV_active` |
| SIDER hepatobiliary | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz` | `Hepatobiliary disorders` |
| SIDER cardiac | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz` | `Cardiac disorders` |
| SIDER renal | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/sider.csv.gz` | `Renal and urinary disorders` |
| Tox21 p53 | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz` | `SR-p53` |
| Tox21 AhR | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz` | `NR-AhR` |
| Tox21 ARE | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz` | `SR-ARE` |
| ToxCast AhR | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/toxcast_data.csv.gz` | `TOX21_AhR_LUC_Agonist` |
| ToxCast aromatase | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/toxcast_data.csv.gz` | `TOX21_Aromatase_Inhibition` |

The download workflow records SHA256 hashes, file sizes, source URLs, row counts, missing-value counts, and class prevalence in `data/raw/dataset_manifest.csv`.

Raw datasets are not committed by default. They can be reproduced by running:

```powershell
.\.venv\Scripts\python.exe download_data.py
```
