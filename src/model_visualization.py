from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
TAB_DIR = BASE_DIR / "outputs" / "tables"
FIG_DIR = BASE_DIR / "outputs" / "figures"

plt.rcParams.update({
    "figure.dpi": 150,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def generate_ml_figures():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    preds = pd.read_csv(TAB_DIR / "prediction_results.csv")
    comp = pd.read_csv(TAB_DIR / "model_comparison.csv")
    coefs = pd.read_csv(TAB_DIR / "model_coefficients_and_importance.csv")

    # 1. Actual vs Predicted (Task A & Task B across CV + Holdout)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    ta = preds[preds["task"] == "TaskA_Yield"]
    obs_a = ta[ta["model"] == "Naive_Lag1_Baseline"].sort_values("year")
    axes[0].plot(obs_a["year"], obs_a["observed"], "ko-", label="Observed Yield", linewidth=2)
    for m, clr, ls in [("Naive_Lag1_Baseline", "#1b9e77", "--"), ("Ridge_Climate_a10", "#d95f02", "-.")]:
        sub = ta[ta["model"] == m].sort_values("year")
        axes[0].plot(sub["year"], sub["predicted"], linestyle=ls, color=clr, label=m, linewidth=1.8)
    axes[0].axvline(2019.5, color="gray", linestyle=":", label="Holdout Start (2020)")
    axes[0].set_title("Task A: Rice Yield Observed vs. Predicted (CV & Holdout)")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Yield (tonnes/ha)")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.25)

    tb = preds[preds["task"] == "TaskB_Production"]
    obs_b = tb[tb["model"] == "Naive_Lag1_Baseline"].sort_values("year")
    axes[1].plot(obs_b["year"], obs_b["observed"] / 1e6, "ko-", label="Observed Production", linewidth=2)
    for m, clr, ls in [("Naive_Lag1_Baseline", "#1b9e77", "--"), ("Ridge_AR1_Trend", "#2166ac", "-.")]:
        sub = tb[tb["model"] == m].sort_values("year")
        axes[1].plot(sub["year"], sub["predicted"] / 1e6, linestyle=ls, color=clr, label=m, linewidth=1.8)
    axes[1].axvline(2019.5, color="gray", linestyle=":", label="Holdout Start (2020)")
    axes[1].set_title("Task B: Rice Production Observed vs. Predicted (CV & Holdout)")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Production (Million Tonnes)")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ml01_actual_vs_predicted.png")
    plt.close(fig)

    # 2. Model Performance Comparison (CV RMSE)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for ax, task, title, scale, unit in [
        (axes[0], "TaskA_Yield", "Task A: Yield Expanding-Window CV RMSE (1996–2019)", 1.0, "RMSE (t/ha)"),
        (axes[1], "TaskB_Production", "Task B: Production Expanding-Window CV RMSE (1996–2019)", 1e3, "RMSE (kt)"),
    ]:
        sub = comp[(comp["task"] == task) & (comp["split"] == "CV_1996_2019")].sort_values("rmse")
        ax.barh(sub["model"], sub["rmse"] / scale, color="#3182bd", alpha=0.85)
        ax.set_title(title)
        ax.set_xlabel(unit)
        ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ml02_model_performance_comparison.png")
    plt.close(fig)

    # 3. Residual Analysis & Error Distribution
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    res_a = ta[ta["model"] == "Ridge_Climate_a10"].sort_values("year")
    res_b = tb[tb["model"] == "Ridge_AR1_Trend"].sort_values("year")
    axes[0].axhline(0, color="k", linestyle="--", linewidth=1)
    axes[0].plot(res_a["year"], res_a["residual"], "o-", color="#d95f02")
    axes[0].set_title("Task A (Ridge Climate) Out-of-Sample Residuals")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Residual (t/ha)")
    axes[0].grid(alpha=0.25)

    axes[1].hist(res_b["residual"] / 1e3, bins=10, color="#2166ac", edgecolor="k", alpha=0.8)
    axes[1].axvline(0, color="r", linestyle="--", linewidth=1.2)
    axes[1].set_title("Task B (Ridge AR1+Trend) Residual Distribution")
    axes[1].set_xlabel("Residual (Thousand Tonnes)")
    axes[1].set_ylabel("Frequency")
    axes[1].grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ml03_residual_analysis.png")
    plt.close(fig)

    # 4. Feature Coefficients & Importance
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.5))
    c_ridge = coefs[(coefs["task"] == "TaskA_Yield") & (coefs["model"] == "Ridge_Climate_a10")].sort_values("importance_or_std_coef")
    axes[0].barh(c_ridge["feature"], c_ridge["importance_or_std_coef"], color="#e6550d", alpha=0.85)
    axes[0].axvline(0, color="k", linewidth=0.8)
    axes[0].set_title("Task A: Ridge Standardized Coefficients (1982–2019)")
    axes[0].set_xlabel("Standardized Coefficient")

    c_rf = coefs[(coefs["task"] == "TaskA_Yield") & (coefs["model"] == "RandomForest_Climate")].sort_values("importance_or_std_coef")
    axes[1].barh(c_rf["feature"], c_rf["importance_or_std_coef"], color="#31a354", alpha=0.85)
    axes[1].set_title("Task A: Random Forest Feature Importances (1982–2019)")
    axes[1].set_xlabel("Gini Importance (Not Causal)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ml04_feature_importance_and_coefficients.png")
    plt.close(fig)

    print("Generated ML evaluation figures in outputs/figures/.")


if __name__ == "__main__":
    generate_ml_figures()
