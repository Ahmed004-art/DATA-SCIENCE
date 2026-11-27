from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

import sys
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from model_training import CLIMATE_FEATURES, prepare_ml_dataframe
from model_evaluation import compute_metrics

TAB_DIR = BASE_DIR / "outputs" / "tables"
MODELS_DIR = BASE_DIR / "models"


def test_chronological_split_integrity_and_no_leakage():
    df = prepare_ml_dataframe()
    assert df["year"].is_monotonic_increasing
    assert df["year"].min() == 1982
    assert df["year"].max() == 2024
    # Verify lag-1 is strictly t-1
    primary = pd.read_csv(BASE_DIR / "data" / "processed" / "sierra_leone_rice_climate_primary_1981_2024.csv")
    y1981 = float(primary.loc[primary["year"] == 1981, "rice_yield_tonnes_per_ha"].iloc[0])
    assert np.isclose(float(df.loc[df["year"] == 1982, "rice_yield_lag1"].iloc[0]), y1981)
    # Verify target/area not in CLIMATE_FEATURES
    assert "rice_production_tonnes" not in CLIMATE_FEATURES
    assert "rice_harvested_area_ha" not in CLIMATE_FEATURES
    assert "rice_yield_tonnes_per_ha" not in CLIMATE_FEATURES


def test_missing_value_handling_and_output_integrity():
    df = prepare_ml_dataframe()
    assert df[CLIMATE_FEATURES].isna().sum().sum() == 0
    preds = pd.read_csv(TAB_DIR / "prediction_results.csv")
    assert preds.isna().sum().sum() == 0
    assert set(preds["split"].unique()) == {"CV_1996_2019", "Holdout_2020_2024"}


def test_metric_calculations():
    preds = pd.read_csv(TAB_DIR / "prediction_results.csv")
    sub = preds[(preds["task"] == "TaskA_Yield") & (preds["split"] == "CV_1996_2019") & (preds["model"] == "Ridge_Climate_a10")]
    m = compute_metrics(sub)
    assert np.isclose(m["mae"], mean_absolute_error(sub["observed"], sub["predicted"]))
    assert np.isclose(m["rmse"], np.sqrt(mean_squared_error(sub["observed"], sub["predicted"])))


def test_saved_model_serialization_and_reproducibility():
    model_path = MODELS_DIR / "task_b_ridge_ar1_trend.joblib"
    assert model_path.exists()
    est = joblib.load(model_path)
    df = prepare_ml_dataframe()
    holdout = df[df["year"] >= 2020]
    yhat = est.predict(holdout[["year", "rice_production_lag1"]].to_numpy())
    assert len(yhat) == 5
    assert np.all(np.isfinite(yhat))


def test_audit_tables_exist_and_consistent():
    for fname in [
        "final_holdout_predictions_audit.csv",
        "baseline_comparison_audit.csv",
        "rolling_origin_backtest.csv",
    ]:
        p = TAB_DIR / fname
        assert p.exists(), f"Missing audit table: {p}"
    h = pd.read_csv(TAB_DIR / "final_holdout_predictions_audit.csv")
    assert len(h) == 5
    assert list(h["year"]) == [2020, 2021, 2022, 2023, 2024]
