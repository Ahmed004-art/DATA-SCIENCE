from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
TAB_DIR = BASE_DIR / "outputs" / "tables"
FIG_DIR = BASE_DIR / "outputs" / "figures"
MODELS_DIR = BASE_DIR / "models"

PRIMARY_PATH = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    return {
        "n": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)) if len(y_true) > 1 else np.nan,
        "mape_pct": float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0),
    }


def run_ml_audit():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Inspect saved joblib model
    model_path = MODELS_DIR / "task_b_ridge_ar1_trend.joblib"
    saved_est = joblib.load(model_path)
    scaler = saved_est.named_steps["scaler"]
    ridge = saved_est.named_steps["model"]
    print("=== 1. SAVED MODEL AUDIT ===")
    print("Pipeline steps:", list(saved_est.named_steps.keys()))
    print("Scaler mean_:", scaler.mean_.tolist(), "scale_:", scaler.scale_.tolist())
    print("Ridge alpha:", ridge.alpha, "coef_:", ridge.coef_.tolist(), "intercept_:", float(ridge.intercept_))

    # Prepare chronological dataframe (1982-2024, n=43)
    raw_df = pd.read_csv(PRIMARY_PATH).sort_values("year").reset_index(drop=True)
    raw_df["rice_production_lag1"] = raw_df["rice_production_tonnes"].shift(1)
    df = raw_df.dropna(subset=["rice_production_lag1"]).reset_index(drop=True)

    train_df = df[df["year"] <= 2019].copy()
    test_df = df[df["year"] >= 2020].copy().reset_index(drop=True)

    # Verify exact reproduction of saved model on 1982-2019
    repro_est = Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=5.0, random_state=42))])
    repro_est.fit(train_df[["year", "rice_production_lag1"]].to_numpy(), train_df["rice_production_tonnes"].to_numpy())
    assert np.allclose(repro_est.named_steps["model"].coef_, ridge.coef_)

    # 2 & 3. Holdout 2020-2024: Approach A (1-step-ahead) vs Approach B (Recursive 5-step-ahead)
    y_train = train_df["rice_production_tonnes"].to_numpy()
    mean_pred = float(np.mean(y_train))
    p_2019 = float(train_df.loc[train_df["year"] == 2019, "rice_production_tonnes"].iloc[0])

    lin_trend = Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())])
    lin_trend.fit(train_df[["year"]].to_numpy(), y_train)

    holdout_rows = []
    # Recursive predictions for Ridge_AR1_Trend
    rec_lag = p_2019
    for _, row in test_df.iterrows():
        yr = int(row["year"])
        obs = float(row["rice_production_tonnes"])
        actual_lag1 = float(row["rice_production_lag1"])

        pred_1step = float(saved_est.predict(np.array([[yr, actual_lag1]]))[0])
        pred_rec = float(saved_est.predict(np.array([[yr, rec_lag]]))[0])
        pred_trend = float(lin_trend.predict(np.array([[yr]]))[0])

        holdout_rows.append({
            "year": yr,
            "observed_t": obs,
            "actual_lag1_t": actual_lag1,
            "Ridge_AR1_Trend_1step_t": pred_1step,
            "Ridge_AR1_Trend_Recursive5yr_t": pred_rec,
            "Naive_Lag1_1step_t": actual_lag1,
            "Naive_2019_Persistence_5yr_t": p_2019,
            "LinearTrend_t": pred_trend,
            "Mean_Baseline_t": mean_pred,
        })
        rec_lag = pred_rec  # feed model's own prediction forward

    holdout_audit = pd.DataFrame(holdout_rows)
    holdout_audit.to_csv(TAB_DIR / "final_holdout_predictions_audit.csv", index=False)

    # Baseline comparison summary on Holdout 2020-2024
    y_obs = holdout_audit["observed_t"].to_numpy()
    comp_rows = []
    for col, horizon in [
        ("Ridge_AR1_Trend_1step_t", "1-step-ahead (uses actual t-1)"),
        ("Naive_Lag1_1step_t", "1-step-ahead (uses actual t-1)"),
        ("Ridge_AR1_Trend_Recursive5yr_t", "Recursive 5-year-ahead (from 2019 origin)"),
        ("Naive_2019_Persistence_5yr_t", "5-year-ahead persistence (from 2019 origin)"),
        ("LinearTrend_t", "5-year-ahead trend (no lag)"),
        ("Mean_Baseline_t", "Static historical mean (1982-2019)"),
    ]:
        m = _metrics(y_obs, holdout_audit[col].to_numpy())
        comp_rows.append({"model_and_mode": col, "forecast_mode": horizon, **m})
    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(TAB_DIR / "baseline_comparison_audit.csv", index=False)
    print("\n=== 2 & 3. HOLDOUT 2020-2024 COMPARISON ===")
    print(comp_df.to_string(index=False))

    # 4. Multi-origin chronological backtesting (1-step-ahead across historical regimes)
    cv_records = []
    for test_yr in range(1996, 2025):
        tr = df[df["year"] < test_yr]
        te = df[df["year"] == test_yr]
        est = Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=5.0, random_state=42))])
        est.fit(tr[["year", "rice_production_lag1"]].to_numpy(), tr["rice_production_tonnes"].to_numpy())
        lt = Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())])
        lt.fit(tr[["year"]].to_numpy(), tr["rice_production_tonnes"].to_numpy())

        obs = float(te["rice_production_tonnes"].iloc[0])
        lag1 = float(te["rice_production_lag1"].iloc[0])
        cv_records.append({
            "year": test_yr,
            "observed": obs,
            "Ridge_AR1_Trend_1step": float(est.predict(np.array([[test_yr, lag1]]))[0]),
            "Naive_Lag1_1step": lag1,
            "LinearTrend": float(lt.predict(np.array([[test_yr]]))[0]),
            "Mean_Baseline": float(tr["rice_production_tonnes"].mean()),
        })
    cv_all = pd.DataFrame(cv_records)

    regimes = [
        ("1996-2005 (Civil War & Post-War)", 1996, 2005),
        ("2006-2015 (Expansion)", 2006, 2015),
        ("2016-2019 (Pre-Holdout)", 2016, 2019),
        ("1996-2019 (Full CV)", 1996, 2019),
        ("2020-2024 (Holdout 1-step)", 2020, 2024),
    ]
    bt_rows = []
    for label, y0, y1 in regimes:
        sub = cv_all[cv_all["year"].between(y0, y1)]
        for mcol in ["Ridge_AR1_Trend_1step", "Naive_Lag1_1step", "LinearTrend", "Mean_Baseline"]:
            m = _metrics(sub["observed"].to_numpy(), sub[mcol].to_numpy())
            bt_rows.append({"regime": label, "model": mcol, **m})
    bt_df = pd.DataFrame(bt_rows)
    bt_df.to_csv(TAB_DIR / "rolling_origin_backtest.csv", index=False)
    print("\n=== 4. REGIME BACKTEST SUMMARY ===")
    print(bt_df[bt_df["model"].isin(["Ridge_AR1_Trend_1step", "Naive_Lag1_1step"])].to_string(index=False))

    # 6. Empirical / Split-Conformal Interval Check (calibrated on 1996-2019 CV residuals)
    cv_cal = cv_all[cv_all["year"] <= 2019]
    abs_res_cal = np.abs(cv_cal["observed"].to_numpy() - cv_cal["Ridge_AR1_Trend_1step"].to_numpy())
    q80 = float(np.quantile(abs_res_cal, 0.80))
    q90 = float(np.quantile(abs_res_cal, 0.90))
    holdout_err = np.abs(holdout_audit["observed_t"].to_numpy() - holdout_audit["Ridge_AR1_Trend_1step_t"].to_numpy())
    cov80 = float(np.mean(holdout_err <= q80) * 100.0)
    cov90 = float(np.mean(holdout_err <= q90) * 100.0)
    print(f"\n=== 6. CONFORMAL INTERVAL AUDIT (calibrated on 1996-2019, n=24) ===")
    print(f"80% half-width q80 = {q80:,.0f} t -> Holdout 2020-2024 empirical coverage: {cov80:.1f}%")
    print(f"90% half-width q90 = {q90:,.0f} t -> Holdout 2020-2024 empirical coverage: {cov90:.1f}%")

    # Audit visualization
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    axes[0].plot(holdout_audit["year"], holdout_audit["observed_t"] / 1e6, "ko-", linewidth=2, label="Observed (FAOSTAT)")
    axes[0].plot(holdout_audit["year"], holdout_audit["Ridge_AR1_Trend_1step_t"] / 1e6, "s--", color="#2166ac", label="Ridge_AR1_Trend (1-step)")
    axes[0].plot(holdout_audit["year"], holdout_audit["Ridge_AR1_Trend_Recursive5yr_t"] / 1e6, "^:", color="#d95f02", label="Ridge_AR1_Trend (Recursive 5-yr)")
    axes[0].plot(holdout_audit["year"], holdout_audit["Naive_Lag1_1step_t"] / 1e6, "x:", color="#1b9e77", label="Naive Lag-1 (1-step)")
    axes[0].set_title("Holdout 2020–2024: 1-Step-Ahead vs. Recursive 5-Year")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Rice Production (Million Tonnes)")
    axes[0].set_xticks(holdout_audit["year"])
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.25)

    sub_bt = bt_df[bt_df["model"].isin(["Ridge_AR1_Trend_1step", "Naive_Lag1_1step"])]
    piv = sub_bt.pivot(index="regime", columns="model", values="rmse") / 1e3
    piv.plot(kind="barh", ax=axes[1], color=["#1b9e77", "#2166ac"], alpha=0.85)
    axes[1].set_title("1-Step-Ahead RMSE Across Historical Regimes")
    axes[1].set_xlabel("RMSE (Thousand Tonnes)")
    axes[1].set_ylabel("")
    axes[1].grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "forecast_validation_audit.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    run_ml_audit()
