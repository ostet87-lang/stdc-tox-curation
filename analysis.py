import itertools

import numpy as np
import pandas as pd
from scipy import stats

from config import (
    DATA_PROCESSED,
    REPORTS,
    TABLES,
)


def ci95(values):
    v = pd.Series(values).dropna().astype(float)
    if len(v) <= 1:
        return pd.Series({"mean": v.mean() if len(v) else np.nan, "sd": np.nan, "ci95_low": np.nan, "ci95_high": np.nan})
    mean = v.mean()
    sem = stats.sem(v)
    half = stats.t.ppf(0.975, len(v) - 1) * sem
    return pd.Series({"mean": mean, "sd": v.std(ddof=1), "ci95_low": mean - half, "ci95_high": mean + half})


def summarize_model_results(profile="full"):
    df = pd.read_csv(TABLES / f"model_results_{profile}.csv")
    df = df[df.get("error", pd.Series(index=df.index, dtype=object)).isna()].copy()
    metrics = ["MCC", "ROC_AUC", "PR_AUC", "Balanced_Accuracy", "Brier", "ECE", "AD_in_ROC_AUC", "AD_out_ROC_AUC", "train_seconds"]
    summary_parts = []
    for metric in metrics:
        if metric not in df.columns:
            continue
        part = df.groupby(["dataset", "condition", "model"])[metric].apply(ci95).unstack().reset_index()
        part.insert(3, "metric", metric)
        summary_parts.append(part)
    summary = pd.concat(summary_parts, ignore_index=True)
    summary.to_csv(TABLES / f"model_summary_{profile}.csv", index=False)

    baseline = df[df["condition"] == "Baseline"]
    comparisons = []
    for metric in ["MCC", "ROC_AUC", "PR_AUC", "Brier", "ECE"]:
        for (dataset, model), base_group in baseline.groupby(["dataset", "model"]):
            for condition, cond_group in df[(df["dataset"] == dataset) & (df["model"] == model) & (df["condition"] != "Baseline")].groupby("condition"):
                merged = base_group[["seed", metric]].merge(cond_group[["seed", metric]], on="seed", suffixes=("_baseline", "_condition"))
                if len(merged) < 2:
                    continue
                delta = merged[f"{metric}_condition"] - merged[f"{metric}_baseline"]
                try:
                    p = stats.wilcoxon(delta).pvalue if len(delta) >= 3 and np.any(delta != 0) else np.nan
                except Exception:
                    p = np.nan
                comparisons.append(
                    {
                        "dataset": dataset,
                        "model": model,
                        "condition": condition,
                        "metric": metric,
                        "n_pairs": len(delta),
                        "mean_delta": float(delta.mean()),
                        "median_delta": float(delta.median()),
                        "positive_frequency": float((delta > 0).mean()),
                        "wilcoxon_p": p,
                    }
                )
    comp_columns = [
        "dataset",
        "model",
        "condition",
        "metric",
        "n_pairs",
        "mean_delta",
        "median_delta",
        "positive_frequency",
        "wilcoxon_p",
    ]
    comp = pd.DataFrame(comparisons, columns=comp_columns)
    if not comp.empty:
        comp["fdr_bh_p"] = np.nan
        for metric, idx in comp.groupby("metric").groups.items():
            pvals = comp.loc[idx, "wilcoxon_p"].fillna(1.0).to_numpy()
            order = np.argsort(pvals)
            ranked = np.empty_like(pvals, dtype=float)
            m = len(pvals)
            prev = 1.0
            for rank, pos in enumerate(order[::-1], start=1):
                original_rank = m - rank + 1
                val = min(prev, pvals[pos] * m / original_rank)
                ranked[pos] = val
                prev = val
            comp.loc[idx, "fdr_bh_p"] = ranked
    comp.to_csv(TABLES / f"baseline_comparisons_{profile}.csv", index=False)
    return summary, comp


STEPWISE_TRANSITIONS = [
    ("Baseline", "StdSMILES_noniso", "SMILES standardization"),
    ("StdSMILES_noniso", "Validation_noniso", "Structure validation"),
    ("Validation_noniso", "SaltRemoval_noniso", "Salt/fragment handling"),
    ("SaltRemoval_noniso", "Dedup_noniso", "Deduplication"),
    ("Dedup_noniso", "ConflictRemoval_noniso", "Conflict removal"),
    ("ConflictRemoval_noniso", "Outlier_Multivariate_noniso", "Multivariate outlier screen"),
]


def stepwise_effect_summary(profile="full"):
    df = pd.read_csv(TABLES / f"model_results_{profile}.csv")
    df = df[df.get("error", pd.Series(index=df.index, dtype=object)).isna()].copy()
    rows = []
    key = ["dataset", "model", "seed"]
    baseline = df[df["condition"] == "Baseline"][key + ["MCC"]].rename(columns={"MCC": "MCC_baseline"})
    for prev, curr, label in STEPWISE_TRANSITIONS:
        prev_df = df[df["condition"] == prev][key + ["MCC", "ECE"]].rename(columns={"MCC": "MCC_prev", "ECE": "ECE_prev"})
        curr_df = df[df["condition"] == curr][key + ["MCC", "ECE"]].rename(columns={"MCC": "MCC_curr", "ECE": "ECE_curr"})
        matched = prev_df.merge(curr_df, on=key).merge(baseline, on=key, how="left")
        if matched.empty:
            continue
        mcc_delta = matched["MCC_curr"] - matched["MCC_prev"]
        ece_delta = matched["ECE_curr"] - matched["ECE_prev"]
        baseline_delta = matched["MCC_curr"] - matched["MCC_baseline"]
        rows.append(
            {
                "condition": curr,
                "step_label": label,
                "n_pairs": int(len(matched)),
                "mean_step_delta_MCC": float(mcc_delta.mean()),
                "median_step_delta_MCC": float(mcc_delta.median()),
                "positive_step_frequency_MCC": float((mcc_delta > 0).mean()),
                "mean_step_delta_ECE": float(ece_delta.mean()),
                "ece_improvement_frequency": float((ece_delta < 0).mean()),
                "mean_delta_MCC_vs_baseline": float(baseline_delta.mean()),
                "positive_frequency_MCC_vs_baseline": float((baseline_delta > 0).mean()),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / f"step_effect_summary_{profile}.csv", index=False)
    return out


def distribution_balance_score(ir):
    if pd.isna(ir):
        return 0.0
    if ir <= 1.5:
        return 1.0
    if ir <= 3:
        return 0.8
    if ir <= 5:
        return 0.6
    if ir <= 10:
        return 0.4
    return 0.2


QUALITY_DIMS = ["structural_integrity", "label_consistency", "distribution_balance", "data_purity", "descriptor_reasonableness"]


def quality_scores():
    stats_df = pd.read_csv(DATA_PROCESSED / "curation_statistics.csv")
    stats_df = stats_df.drop_duplicates(subset=["dataset", "condition"], keep="first")
    rows = []
    for _, r in stats_df.iterrows():
        n = max(r["rows_output"], 1)
        structural = 1.0
        label = 1.0 - min(r.get("conflict_structures", 0) / n, 1)
        balance = distribution_balance_score(r["imbalance_ratio"])
        purity = 1.0 - min(r.get("duplicate_rows", 0) / n, 1)
        descriptor = 1.0 - min(max(r.get("rows_removed", 0), 0) / max(r["rows_input"], 1), 1)
        rows.append(
            {
                "dataset": r["dataset"],
                "condition": r["condition"],
                "structural_integrity": structural,
                "label_consistency": label,
                "distribution_balance": balance,
                "data_purity": purity,
                "descriptor_reasonableness": descriptor,
                "unweighted_mean_diagnostic": float(np.mean([structural, label, balance, purity, descriptor])),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "quality_scores.csv", index=False)
    return out


def pareto_summary(q):
    rows = []
    for condition, g in q.groupby("condition"):
        g = g[["dataset", *QUALITY_DIMS]].drop_duplicates("dataset").reset_index(drop=True)
        values = g[QUALITY_DIMS].to_numpy(float)
        for i, row in g.iterrows():
            dominated_by = 0
            dominates = 0
            for j, other in g.iterrows():
                if i == j:
                    continue
                vi, vj = values[i], values[j]
                if np.all(vj >= vi) and np.any(vj > vi):
                    dominated_by += 1
                if np.all(vi >= vj) and np.any(vi > vj):
                    dominates += 1
            rows.append(
                {
                    "condition": condition,
                    "dataset": row["dataset"],
                    "dominated_by_count": dominated_by,
                    "dominates_count": dominates,
                    "pareto_front": dominated_by == 0,
                }
            )
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "quality_pareto_summary.csv", index=False)
    return out


def quality_sensitivity(n_samples=10000, seed=42):
    q = quality_scores()
    dims = QUALITY_DIMS
    rng = np.random.default_rng(seed)
    rows = []
    full = q[q["condition"].isin(["FullPipeline_noniso", "FullPipeline_iso"])].copy()
    for i in range(n_samples):
        weights = rng.dirichlet(np.ones(len(dims)))
        scores = full[dims].to_numpy() @ weights
        temp = full[["dataset", "condition"]].copy()
        temp["score"] = scores
        for condition, g in temp.groupby("condition"):
            rank = g.sort_values("score", ascending=False)["dataset"].tolist()
            rows.append({"iteration": i, "condition": condition, "ranking": "|".join(rank), **{f"w_{d}": weights[j] for j, d in enumerate(dims)}})
    sens = pd.DataFrame(rows)
    sens.to_csv(TABLES / "quality_weight_sensitivity.csv", index=False)
    rank_rows = []
    for _, r in sens.iterrows():
        ranking = str(r["ranking"]).split("|")
        for pos, dataset in enumerate(ranking, start=1):
            rank_rows.append({"iteration": r["iteration"], "condition": r["condition"], "dataset": dataset, "rank": pos})
    rank_df = pd.DataFrame(rank_rows)
    rank_summary = (
        rank_df.groupby(["condition", "dataset"])["rank"]
        .agg(
            median_rank="median",
            mean_rank="mean",
            p05=lambda x: np.quantile(x, 0.05),
            p95=lambda x: np.quantile(x, 0.95),
            rank_range=lambda x: int(x.max() - x.min()),
        )
        .reset_index()
    )
    rank_summary.to_csv(TABLES / "quality_random_weight_rank_summary.csv", index=False)
    pareto_summary(q)
    return sens


def write_report(profile="full"):
    summary, comp = summarize_model_results(profile)
    stepwise_effect_summary(profile)
    q = quality_scores()
    quality_sensitivity(n_samples=10000)
    REPORTS.mkdir(parents=True, exist_ok=True)
    lines = []
    lines.append("Reproducible result summary")
    lines.append("===========================")
    lines.append("")
    lines.append(f"Evaluation profile: {profile}")
    lines.append("")
    if not comp.empty:
        key = comp[(comp["metric"] == "MCC") & (comp["condition"].str.contains("FullPipeline"))]
        lines.append("Baseline-to-full-pipeline MCC deltas:")
        for _, r in key.sort_values(["dataset", "model", "condition"]).iterrows():
            lines.append(
                f"- {r['dataset']} | {r['model']} | {r['condition']}: mean delta={r['mean_delta']:.4f}, positive frequency={r['positive_frequency']:.2f}, FDR p={r['fdr_bh_p']:.4g}"
            )
    lines.append("")
    lines.append("Quality diagnostic outputs are available in quality_scores.csv, quality_random_weight_rank_summary.csv and quality_pareto_summary.csv.")
    (REPORTS / f"result_summary_{profile}.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    write_report("revision")
