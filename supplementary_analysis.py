import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from config import FIGURES, TABLES


def setup():
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "font.size": 7,
            "axes.titlesize": 8,
            "axes.labelsize": 7,
            "legend.fontsize": 6,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def _split_vector(value, dtype=float):
    if pd.isna(value) or value == "":
        return np.array([], dtype=dtype)
    return np.array([dtype(x) for x in str(value).split("|") if x != ""], dtype=dtype)


def calibration_bins(y_true, y_prob, n_bins=10):
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    rows = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        mask = (y_prob >= lo) & (y_prob < hi if hi < 1 else y_prob <= hi)
        if mask.sum() == 0:
            continue
        rows.append(
            {
                "bin_mid": (lo + hi) / 2,
                "mean_predicted": float(y_prob[mask].mean()),
                "observed_frequency": float(y_true[mask].mean()),
                "n": int(mask.sum()),
            }
        )
    return pd.DataFrame(rows)


def plot_reliability_diagram(profile="revision"):
    setup()
    df = pd.read_csv(TABLES / f"model_results_{profile}.csv")
    df = df[df["model"].isin(["RandomForest", "XGBoost", "LightGBM"])]
    df = df[df["condition"].isin(["Baseline", "FullPipeline_noniso", "FullPipeline_iso", "ConflictMajority_noniso"])]
    if df.empty:
        return
    curves = []
    for (dataset, condition), g in df.groupby(["dataset", "condition"]):
        ys = []
        ps = []
        for _, r in g.iterrows():
            y = _split_vector(r.get("y_true"), int)
            p = _split_vector(r.get("y_prob"), float)
            if len(y) and len(y) == len(p):
                ys.append(y)
                ps.append(p)
        if not ys:
            continue
        b = calibration_bins(np.concatenate(ys), np.concatenate(ps), n_bins=10)
        b["dataset"] = dataset
        b["condition"] = condition
        curves.append(b)
    out = pd.concat(curves, ignore_index=True)
    out.to_csv(TABLES / f"reliability_bins_{profile}.csv", index=False)
    datasets = sorted(out["dataset"].unique())
    n = len(datasets)
    ncols = 4 if n > 8 else 3
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(3.05 * ncols, 2.35 * nrows), sharex=True, sharey=True)
    axes = np.asarray(axes).ravel()
    colors = {
        "Baseline": "#4C78A8",
        "FullPipeline_noniso": "#F58518",
        "FullPipeline_iso": "#54A24B",
        "ConflictMajority_noniso": "#B279A2",
    }
    for ax, dataset in zip(axes, datasets):
        sub = out[out["dataset"] == dataset]
        ax.plot([0, 1], [0, 1], linestyle="--", color="0.55", linewidth=0.8)
        for condition, g in sub.groupby("condition"):
            ax.plot(g["mean_predicted"], g["observed_frequency"], marker="o", linewidth=1.2, markersize=3, label=condition, color=colors.get(condition))
        ax.set_title(dataset)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    for ax in axes[len(datasets):]:
        ax.axis("off")
    axes[0].legend(frameon=False, fontsize=6, loc="upper left")
    fig.supxlabel("Mean predicted probability")
    fig.supylabel("Observed positive frequency")
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(FIGURES / "figure_08_reliability_diagrams.pdf", bbox_inches="tight")
    plt.savefig(FIGURES / "figure_08_reliability_diagrams.png", bbox_inches="tight", dpi=600)
    plt.savefig(FIGURES / "figure_08_reliability_diagrams.tiff", bbox_inches="tight", dpi=600)
    plt.savefig(FIGURES / "figure_08_reliability_diagrams.svg", bbox_inches="tight")
    plt.close()


def summarize_conflict_control():
    stats = pd.read_csv(TABLES / "curation_statistics_copy.csv")
    rows = stats[stats["condition"].isin(["ConflictRemoval_noniso", "ConflictRemoval_iso", "Dedup_noniso", "Dedup_iso"])]
    rows.to_csv(TABLES / "conflict_control_summary.csv", index=False)
    return rows


if __name__ == "__main__":
    plot_reliability_diagram("revision")
    summarize_conflict_control()
