from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
TAB_DIR = BASE_DIR / "outputs" / "tables"
MODELS_DIR = BASE_DIR / "models"

PRIMARY_PATH = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"

CLIMATE_FEATURES = [
    "annual_rainfall_mm",
    "chirps_wet_season_mm",
    "chirps_wet_season_mm_lag1",
    "annual_mean_temperature_c",
    "nasa_wet_max_temp_c",
    "nasa_wet_rel_humidity_pct",
]


def prepare_ml_dataframe() -> pd.DataFrame:
    df = pd.read_csv(PRIMARY_PATH).sort_values("year").reset_index(drop=True)
    # Chronological lag-1 features (strictly t-1, zero future leakage)
    df["chirps_wet_season_mm_lag1"] = df["chirps_wet_season_mm"].shift(1)
    df["rice_yield_lag1"] = df["rice_yield_tonnes_per_ha"].shift(1)
    df["rice_production_lag1"] = df["rice_production_tonnes"].shift(1)
    # Drop 1981 (no lag-1 available) -> 1982-2024 (n=43)
    return df.dropna(subset=["chirps_wet_season_mm_lag1", "rice_yield_lag1", "rice_production_lag1"]).reset_index(drop=True)


def get_task_a_models() -> dict:
    return {
        "LinearRegression_Climate": Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())]),
        "Ridge_Climate_a10": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=10.0, random_state=42))]),
        "Lasso_Climate_a005": Pipeline([("scaler", StandardScaler()), ("model", Lasso(alpha=0.05, random_state=42, max_iter=5000))]),
        "RandomForest_Climate": RandomForestRegressor(n_estimators=100, max_depth=2, min_samples_leaf=4, random_state=42),
    }


def get_task_b_models() -> dict:
    return {
        "LinearTrend": Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())]),
        "Ridge_AR1_Trend": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=5.0, random_state=42))]),
        "Ridge_AR1_Trend_Climate": Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=10.0, random_state=42))]),
    }


def expanding_window_cv(df: pd.DataFrame, cv_start_year: int = 1996, cv_end_year: int = 2019) -> pd.DataFrame:
    """Strict chronological expanding-window CV: train on years < t, predict year t."""
    preds = []
    task_a_models = get_task_a_models()
    task_b_models = get_task_b_models()

    for test_yr in range(cv_start_year, cv_end_year + 1):
        train_df = df[df["year"] < test_yr]
        test_df = df[df["year"] == test_yr]
        assert train_df["year"].max() < test_yr

        # --- Task A: Rice Yield ---
        y_train_a = train_df["rice_yield_tonnes_per_ha"].to_numpy()
        y_test_a = float(test_df["rice_yield_tonnes_per_ha"].iloc[0])

        # Baselines
        preds.append({"task": "TaskA_Yield", "split": "CV_1996_2019", "year": test_yr, "model": "Mean_Baseline", "observed": y_test_a, "predicted": float(np.mean(y_train_a))})
        preds.append({"task": "TaskA_Yield", "split": "CV_1996_2019", "year": test_yr, "model": "Naive_Lag1_Baseline", "observed": y_test_a, "predicted": float(test_df["rice_yield_lag1"].iloc[0])})

        X_train_a = train_df[CLIMATE_FEATURES].to_numpy()
        X_test_a = test_df[CLIMATE_FEATURES].to_numpy()
        for name, est in task_a_models.items():
            est.fit(X_train_a, y_train_a)
            yhat = float(est.predict(X_test_a)[0])
            preds.append({"task": "TaskA_Yield", "split": "CV_1996_2019", "year": test_yr, "model": name, "observed": y_test_a, "predicted": yhat})

        # --- Task B: Rice Production ---
        y_train_b = train_df["rice_production_tonnes"].to_numpy()
        y_test_b = float(test_df["rice_production_tonnes"].iloc[0])
        preds.append({"task": "TaskB_Production", "split": "CV_1996_2019", "year": test_yr, "model": "Mean_Baseline", "observed": y_test_b, "predicted": float(np.mean(y_train_b))})
        preds.append({"task": "TaskB_Production", "split": "CV_1996_2019", "year": test_yr, "model": "Naive_Lag1_Baseline", "observed": y_test_b, "predicted": float(test_df["rice_production_lag1"].iloc[0])})

        feat_map_b = {
            "LinearTrend": ["year"],
            "Ridge_AR1_Trend": ["year", "rice_production_lag1"],
            "Ridge_AR1_Trend_Climate": ["year", "rice_production_lag1", "chirps_wet_season_mm", "nasa_wet_mean_temp_c"],
        }
        for name, est in task_b_models.items():
            cols = feat_map_b[name]
            est.fit(train_df[cols].to_numpy(), y_train_b)
            yhat = float(est.predict(test_df[cols].to_numpy())[0])
            preds.append({"task": "TaskB_Production", "split": "CV_1996_2019", "year": test_yr, "model": name, "observed": y_test_b, "predicted": yhat})

    return pd.DataFrame(preds)


def evaluate_holdout(df: pd.DataFrame, holdout_start: int = 2020) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit once on 1982-2019 (untouched holdout 2020-2024) and record coefficients/importances."""
    train_df = df[df["year"] < holdout_start].copy()
    test_df = df[df["year"] >= holdout_start].copy()
    assert train_df["year"].max() < test_df["year"].min()

    preds = []
    coef_rows = []

    # Task A
    y_train_a = train_df["rice_yield_tonnes_per_ha"].to_numpy()
    X_train_a = train_df[CLIMATE_FEATURES].to_numpy()
    X_test_a = test_df[CLIMATE_FEATURES].to_numpy()
    task_a_models = get_task_a_models()

    for _, row in test_df.iterrows():
        yr = int(row["year"])
        obs = float(row["rice_yield_tonnes_per_ha"])
        preds.append({"task": "TaskA_Yield", "split": "Holdout_2020_2024", "year": yr, "model": "Mean_Baseline", "observed": obs, "predicted": float(np.mean(y_train_a))})
        preds.append({"task": "TaskA_Yield", "split": "Holdout_2020_2024", "year": yr, "model": "Naive_Lag1_Baseline", "observed": obs, "predicted": float(row["rice_yield_lag1"])})

    for name, est in task_a_models.items():
        est.fit(X_train_a, y_train_a)
        yhats = est.predict(X_test_a)
        for yr, obs, yh in zip(test_df["year"], test_df["rice_yield_tonnes_per_ha"], yhats):
            preds.append({"task": "TaskA_Yield", "split": "Holdout_2020_2024", "year": int(yr), "model": name, "observed": float(obs), "predicted": float(yh)})

        if name == "Ridge_Climate_a10":
            coefs = est.named_steps["model"].coef_
            for f, c in zip(CLIMATE_FEATURES, coefs):
                coef_rows.append({"task": "TaskA_Yield", "model": name, "feature": f, "importance_or_std_coef": float(c)})
        elif name == "RandomForest_Climate":
            imps = est.feature_importances_
            for f, imp in zip(CLIMATE_FEATURES, imps):
                coef_rows.append({"task": "TaskA_Yield", "model": name, "feature": f, "importance_or_std_coef": float(imp)})

    # Task B
    y_train_b = train_df["rice_production_tonnes"].to_numpy()
    task_b_models = get_task_b_models()
    for _, row in test_df.iterrows():
        yr = int(row["year"])
        obs = float(row["rice_production_tonnes"])
        preds.append({"task": "TaskB_Production", "split": "Holdout_2020_2024", "year": yr, "model": "Mean_Baseline", "observed": obs, "predicted": float(np.mean(y_train_b))})
        preds.append({"task": "TaskB_Production", "split": "Holdout_2020_2024", "year": yr, "model": "Naive_Lag1_Baseline", "observed": obs, "predicted": float(row["rice_production_lag1"])})

    feat_map_b = {
        "LinearTrend": ["year"],
        "Ridge_AR1_Trend": ["year", "rice_production_lag1"],
        "Ridge_AR1_Trend_Climate": ["year", "rice_production_lag1", "chirps_wet_season_mm", "nasa_wet_mean_temp_c"],
    }
    for name, est in task_b_models.items():
        cols = feat_map_b[name]
        est.fit(train_df[cols].to_numpy(), y_train_b)
        yhats = est.predict(test_df[cols].to_numpy())
        for yr, obs, yh in zip(test_df["year"], test_df["rice_production_tonnes"], yhats):
            preds.append({"task": "TaskB_Production", "split": "Holdout_2020_2024", "year": int(yr), "model": name, "observed": float(obs), "predicted": float(yh)})

        if name == "Ridge_AR1_Trend":
            MODELS_DIR.mkdir(parents=True, exist_ok=True)
            joblib.dump(est, MODELS_DIR / "task_b_ridge_ar1_trend.joblib")
            for f, c in zip(cols, est.named_steps["model"].coef_):
                coef_rows.append({"task": "TaskB_Production", "model": name, "feature": f, "importance_or_std_coef": float(c)})

    return pd.DataFrame(preds), pd.DataFrame(coef_rows)


def run_training_pipeline():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    df = prepare_ml_dataframe()
    cv_preds = expanding_window_cv(df, 1996, 2019)
    holdout_preds, coef_df = evaluate_holdout(df, 2020)

    all_preds = pd.concat([cv_preds, holdout_preds], ignore_index=True)
    all_preds["residual"] = all_preds["observed"] - all_preds["predicted"]
    all_preds.to_csv(TAB_DIR / "prediction_results.csv", index=False)
    coef_df.to_csv(TAB_DIR / "model_coefficients_and_importance.csv", index=False)
    print(f"Training complete: {len(all_preds)} prediction records saved.")


if __name__ == "__main__":
    run_training_pipeline()
