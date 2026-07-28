import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from config import FIGURES, TABLES


def main():
    df = pd.read_csv(TABLES / "gnn_results.csv")
    df = df[df.get("error", pd.Series(index=df.index, dtype=object)).isna()].copy()
    base = df[df["condition"] == "Baseline"][["dataset", "seed", "MCC", "ECE"]]
    rows = []
    for condition in ["FullPipeline_noniso", "FullPipeline_iso"]:
        cond = df[df["condition"] == condition][["dataset", "seed", "MCC", "ECE"]]
        merged = base.merge(cond, on=["dataset", "seed"], suffixes=("_baseline", "_condition"))
        merged["condition"] = condition
        merged["delta_MCC"] = merged["MCC_condition"] - merged["MCC_baseline"]
        merged["delta_ECE"] = merged["ECE_condition"] - merged["ECE_baseline"]
        rows.append(merged)
    out = pd.concat(rows, ignore_index=True)
    out.to_csv(TABLES / "gnn_baseline_comparisons.csv", index=False)
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
        "font.size": 7,
    })
    mean = out.groupby(["dataset", "condition"], as_index=False)[["delta_MCC", "delta_ECE"]].mean()
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.8), sharex=False)
    sns.scatterplot(data=mean, y="dataset", x="delta_MCC", hue="condition", style="condition", s=42, ax=axes[0])
    axes[0].axhline(0, color="black", linewidth=0.8)
    axes[0].axvline(0, color="black", linewidth=0.8)
    axes[0].set_title("SimpleGCN discrimination effect")
    axes[0].set_ylabel("Delta MCC vs baseline")
    axes[0].set_xlabel("Mean delta MCC")
    axes[0].set_ylabel("")
    sns.scatterplot(data=mean, y="dataset", x="delta_ECE", hue="condition", style="condition", s=42, ax=axes[1])
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].axvline(0, color="black", linewidth=0.8)
    axes[1].set_title("SimpleGCN calibration effect")
    axes[1].set_ylabel("Delta ECE vs baseline")
    axes[1].set_xlabel("Mean delta ECE")
    axes[1].set_ylabel("")
    axes[1].legend([], [], frameon=False)
    axes[0].legend(frameon=False, fontsize=7)
    plt.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.savefig(FIGURES / "figure_07_simplegcn_effects.pdf", bbox_inches="tight")
    plt.savefig(FIGURES / "figure_07_simplegcn_effects.png", bbox_inches="tight", dpi=600)
    plt.savefig(FIGURES / "figure_07_simplegcn_effects.tiff", bbox_inches="tight", dpi=600)
    plt.savefig(FIGURES / "figure_07_simplegcn_effects.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
