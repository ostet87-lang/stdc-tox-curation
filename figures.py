import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from config import DATA_PROCESSED, FIGURES, TABLES


def setup():
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 600,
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
    FIGURES.mkdir(parents=True, exist_ok=True)


def savefig(name):
    plt.tight_layout()
    plt.savefig(FIGURES / f"{name}.png", bbox_inches="tight")
    plt.savefig(FIGURES / f"{name}.tiff", bbox_inches="tight", dpi=600)
    plt.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight")
    plt.savefig(FIGURES / f"{name}.svg", bbox_inches="tight")
    plt.close()


def plot_dataset_evidence():
    manifest = pd.read_csv(TABLES / "dataset_manifest_copy.csv")
    df = pd.read_csv(DATA_PROCESSED / "curation_statistics.csv").drop_duplicates(subset=["dataset", "condition"], keep="first")
    base = df[df["condition"] == "Baseline"][["dataset", "rows_output", "positive_prevalence"]].rename(columns={"rows_output": "baseline_n"})
    full = df[df["condition"] == "FullPipeline_noniso"][["dataset", "rows_output", "duplicate_rows", "conflict_structures"]].rename(columns={"rows_output": "full_n"})
    merged = manifest[["dataset", "rows_raw", "missing_labels"]].merge(base, on="dataset").merge(full, on="dataset")
    merged["retained_fraction"] = merged["full_n"] / merged["baseline_n"]
    merged = merged.sort_values("baseline_n", ascending=True)
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.8), gridspec_kw={"width_ratios": [1.15, 1, 1]})
    axes[0].barh(merged["dataset"], merged["baseline_n"], color="#8DA0CB", label="baseline labelled")
    axes[0].barh(merged["dataset"], merged["full_n"], color="#66C2A5", label="full pipeline")
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Rows (log scale)")
    axes[0].set_ylabel("")
    axes[0].set_title("Dataset size and retention")
    axes[0].legend(frameon=False, loc="lower right")
    sns.scatterplot(data=merged, x="positive_prevalence", y="dataset", size="baseline_n", sizes=(24, 220), color="#4C78A8", ax=axes[1], legend=False)
    axes[1].set_xlabel("Positive prevalence")
    axes[1].set_ylabel("")
    axes[1].set_title("Class balance")
    axes[1].set_xlim(0, 1)
    diag = df[df["condition"].isin(["Dedup_noniso", "ConflictRemoval_noniso", "FullPipeline_noniso"])].copy()
    diag["removed_fraction"] = diag["rows_removed"] / diag["rows_input"].replace(0, np.nan)
    diag = diag[diag["condition"].isin(["Dedup_noniso", "ConflictRemoval_noniso", "FullPipeline_noniso"])]
    sns.heatmap(
        diag.pivot(index="dataset", columns="condition", values="removed_fraction").reindex(merged["dataset"]),
        cmap="YlOrRd",
        annot=True,
        fmt=".2f",
        cbar_kws={"label": "Removed fraction"},
        ax=axes[2],
    )
    axes[2].set_xlabel("")
    axes[2].set_ylabel("")
    axes[2].set_title("Curation pressure")
    savefig("figure_01_dataset_scope_and_curation")


def plot_mcc_heatmap(profile):
    df = pd.read_csv(TABLES / f"model_results_{profile}.csv")
    df = df[df.get("error", pd.Series(index=df.index, dtype=object)).isna()].copy()
    m = df.groupby(["dataset", "condition"])["MCC"].mean().reset_index()
    piv = m.pivot(index="dataset", columns="condition", values="MCC")
    transitions = [
        ("Baseline", "StdSMILES_noniso", "SMILES standardization"),
        ("StdSMILES_noniso", "Validation_noniso", "Structure validation"),
        ("Validation_noniso", "SaltRemoval_noniso", "Salt/fragment handling"),
        ("SaltRemoval_noniso", "Dedup_noniso", "Deduplication"),
        ("Dedup_noniso", "ConflictRemoval_noniso", "Conflict removal"),
        ("ConflictRemoval_noniso", "Outlier_Multivariate_noniso", "Multivariate outlier screen"),
    ]
    if all(prev in piv.columns and curr in piv.columns for prev, curr, _ in transitions):
        delta = pd.DataFrame(index=piv.index)
        for prev, curr, label in transitions:
            delta[label] = piv[curr] - piv[prev]
        delta.to_csv(TABLES / "figure_02_stepwise_delta_mcc_source.csv")
        max_abs = float(np.nanmax(np.abs(delta.values)))
        plt.figure(figsize=(10.6, 4.9))
        sns.heatmap(delta, annot=True, fmt=".3f", cmap="vlag", center=0, vmin=-max_abs, vmax=max_abs, linewidths=0.3, linecolor="white", cbar_kws={"label": "Stepwise delta MCC"})
        plt.title("Endpoint-level stepwise MCC changes")
        plt.xlabel("Curation step, compared with previous condition")
        plt.ylabel("Dataset")
        plt.xticks(rotation=35, ha="right")
        savefig("figure_02_stepwise_delta_mcc_heatmap")


def plot_full_pipeline_forest(profile):
    path = TABLES / f"baseline_comparisons_{profile}.csv"
    if not path.exists() or path.stat().st_size == 0:
        return
    comp = pd.read_csv(path)
    if comp.empty or "metric" not in comp.columns:
        return
    comp = comp[(comp["metric"] == "MCC") & (comp["condition"].isin(["FullPipeline_noniso", "FullPipeline_iso"]))]
    if comp.empty:
        return
    comp["label"] = comp["dataset"] + " | " + comp["model"] + " | " + comp["condition"].str.replace("FullPipeline_", "", regex=False)
    comp = comp.sort_values("mean_delta")
    plt.figure(figsize=(7.2, max(4.8, 0.18 * len(comp))))
    colors = np.where(comp["mean_delta"] >= 0, "#287D8EFF", "#B44B4B")
    plt.barh(comp["label"], comp["mean_delta"], color=colors)
    plt.axvline(0, color="black", linewidth=0.8)
    plt.xlabel("Mean MCC delta vs baseline")
    plt.ylabel("")
    plt.title("Endpoint-dependent effect of full curation")
    savefig("figure_03_full_pipeline_mcc_delta")


def plot_quality_sensitivity():
    stats = pd.read_csv(DATA_PROCESSED / "curation_statistics.csv").drop_duplicates(subset=["dataset", "condition"], keep="first")
    condition_map = {cond: g.set_index("dataset") for cond, g in stats.groupby("condition")}
    datasets = sorted(condition_map["FullPipeline_noniso"].index.tolist())

    def frac_removed(condition, denominator_condition):
        curr = condition_map[condition]
        denom = condition_map[denominator_condition]["rows_output"].replace(0, np.nan)
        return (curr["rows_removed"] / denom).reindex(datasets).fillna(0)

    full = condition_map["FullPipeline_noniso"].reindex(datasets)
    baseline = condition_map["Baseline"].reindex(datasets)
    burden = pd.DataFrame(
        {
            "dataset": datasets,
            "structure_loss": frac_removed("Validation_noniso", "StdSMILES_noniso").values,
            "duplicate_burden": frac_removed("Dedup_noniso", "SaltRemoval_noniso").values,
            "conflict_burden": frac_removed("ConflictRemoval_noniso", "Dedup_noniso").values,
            "imbalance_burden": (np.log2(full["imbalance_ratio"].clip(lower=1)) / np.log2(20)).clip(0, 1).values,
            "outlier_burden": frac_removed("Outlier_Multivariate_noniso", "ConflictRemoval_noniso").values,
            "total_removed_fraction": (1 - full["rows_output"] / baseline["rows_output"].replace(0, np.nan)).values,
        }
    )
    burden.to_csv(TABLES / "quality_diagnostic_burdens_full_noniso.csv", index=False)

    dims = ["structure_loss", "duplicate_burden", "conflict_burden", "imbalance_burden", "outlier_burden"]
    labels = ["Structure\nloss", "Duplicate\nburden", "Conflict\nburden", "Imbalance\nburden", "Outlier\nburden"]
    heat = burden.set_index("dataset").loc[datasets, dims]

    rng = np.random.default_rng(42)
    rank_rows = []
    quality = 1 - heat.to_numpy(float)
    for iteration in range(10000):
        weights = rng.dirichlet(np.ones(len(dims)))
        scores = quality @ weights
        order_idx = np.argsort(-scores)
        for rank, idx in enumerate(order_idx, start=1):
            rank_rows.append({"iteration": iteration, "dataset": datasets[idx], "rank": rank})
    rank_detail = pd.DataFrame(rank_rows)
    rank_detail.to_csv(TABLES / "quality_random_weight_burden_rank_detail.csv", index=False)
    rank_summary = (
        rank_detail.groupby("dataset")["rank"]
        .agg(
            median_rank="median",
            p05=lambda x: np.percentile(x, 5),
            p95=lambda x: np.percentile(x, 95),
            rank_range=lambda x: x.max() - x.min(),
        )
        .reset_index()
    )
    rank_summary.to_csv(TABLES / "quality_random_weight_burden_rank_summary.csv", index=False)
    rank_summary["dataset"] = pd.Categorical(rank_summary["dataset"], categories=datasets, ordered=True)
    rank_summary = rank_summary.sort_values("dataset")
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.9), gridspec_kw={"width_ratios": [1.5, 1]})
    sns.heatmap(
        heat,
        cmap="YlOrRd",
        vmin=0,
        vmax=1,
        annot=True,
        fmt=".2f",
        cbar_kws={"label": "Diagnostic burden (higher = greater issue/cost)"},
        ax=axes[0],
    )
    axes[0].set_xticklabels(labels, rotation=0)
    axes[0].set_xlabel("")
    axes[0].set_ylabel("")
    axes[0].set_title("Curation burden profile")
    axes[1].errorbar(
        rank_summary["median_rank"],
        rank_summary["dataset"].astype(str),
        xerr=[rank_summary["median_rank"] - rank_summary["p05"], rank_summary["p95"] - rank_summary["median_rank"]],
        fmt="o",
        color="#4C78A8",
        ecolor="0.55",
        elinewidth=1.0,
        capsize=2,
        markersize=4,
    )
    axes[1].invert_xaxis()
    axes[1].invert_yaxis()
    axes[1].set_xlabel("Rank from inverse burdens (1 = lowest burden)")
    axes[1].set_ylabel("")
    axes[1].set_title("Ranking uncertainty without fixed weights")
    savefig("figure_04_quality_score_validation")


def plot_correlation(profile):
    df = pd.read_csv(TABLES / f"model_results_{profile}.csv")
    df = df[df.get("error", pd.Series(index=df.index, dtype=object)).isna()].copy()
    full = df[df["condition"].str.contains("FullPipeline", na=False)]
    if full.empty:
        return
    piv = full.pivot_table(index=["model", "seed", "condition"], columns="dataset", values="MCC")
    corr = piv.corr()
    corr.to_csv(TABLES / f"mcc_dataset_correlation_{profile}.csv")
    plt.figure(figsize=(5.5, 4.8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="vlag", center=0, square=True)
    plt.title("Cross-dataset MCC correlation")
    savefig("figure_supp_mcc_correlation_matrix")


def plot_calibration_and_cost(profile):
    df = pd.read_csv(TABLES / f"model_summary_{profile}.csv")
    ece = df[(df["metric"] == "ECE") & (df["condition"].isin(["Baseline", "FullPipeline_noniso", "FullPipeline_iso"]))]
    if not ece.empty:
        plt.figure(figsize=(9.2, 4.8))
        sns.pointplot(data=ece, x="mean", y="dataset", hue="condition", dodge=0.35, errorbar=("ci", 95))
        plt.xlabel("Expected calibration error")
        plt.ylabel("")
        plt.title("Calibration response to full curation")
        savefig("figure_05_expected_calibration_error")
    cost = pd.read_csv(DATA_PROCESSED / "curation_statistics.csv").drop_duplicates(subset=["dataset", "condition"], keep="first")
    keep = cost[cost["condition"].isin(["StdSMILES_noniso", "Validation_noniso", "SaltRemoval_noniso", "Dedup_noniso", "ConflictRemoval_noniso", "Outlier_Multivariate_noniso"])].copy()
    keep["elapsed_seconds"] = keep["elapsed_seconds"].clip(lower=1e-4)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.6), gridspec_kw={"width_ratios": [1.2, 1]})
    total = keep.groupby("dataset", as_index=False)["elapsed_seconds"].sum().sort_values("elapsed_seconds")
    axes[0].barh(total["dataset"], total["elapsed_seconds"], color="#66C2A5")
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Total curation time, seconds (log scale)")
    axes[0].set_ylabel("")
    axes[0].set_title("Total runtime by endpoint")
    step = keep.groupby("condition", as_index=False)["elapsed_seconds"].median().sort_values("elapsed_seconds")
    axes[1].barh(step["condition"], step["elapsed_seconds"], color="#FC8D62")
    axes[1].set_xscale("log")
    axes[1].set_xlabel("Median step time, seconds (log scale)")
    axes[1].set_ylabel("")
    axes[1].set_title("Median runtime by curation step")
    savefig("figure_06_curation_cost")


def make_all_figures(profile="revision"):
    setup()
    plot_dataset_evidence()
    plot_mcc_heatmap(profile)
    plot_full_pipeline_forest(profile)
    plot_quality_sensitivity()
    plot_correlation(profile)
    plot_calibration_and_cost(profile)


if __name__ == "__main__":
    make_all_figures("revision")
