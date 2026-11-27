from pathlib import Path
import sys
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from dashboard.data_loader import (
    compute_overview_kpis,
    dataframe_to_csv_bytes,
    filter_by_year_range,
    load_chirps_monthly,
    load_extended_dataset,
    load_full_integrated_dataset,
    load_primary_dataset,
    load_ridge_model,
    load_table,
)


def test_dataset_loading_and_missing_values():
    prim = load_primary_dataset()
    ext = load_extended_dataset()
    full = load_full_integrated_dataset()
    cm = load_chirps_monthly()

    assert prim.shape == (44, 17)
    assert prim.isna().sum().sum() == 0
    assert ext.shape == (41, 25)
    assert ext.isna().sum().sum() == 0
    assert "nasa_solar_rad_mj_m2_day" not in prim.columns
    assert "nasa_solar_rad_mj_m2_day" in ext.columns
    assert full["nasa_solar_rad_mj_m2_day"].isna().sum() == 3
    assert len(cm) == 528


def test_kpi_calculations_and_filtering_and_export():
    prim = load_primary_dataset()
    trend = load_table("trend_tests_results.csv")
    kpis = compute_overview_kpis(prim, trend)

    assert kpis["latest_year"] == 2024
    assert kpis["earliest_year"] == 1981
    assert np.isclose(kpis["latest_production_t"], 1390800.0)
    assert np.isclose(kpis["latest_yield_t_ha"], 1.4086)

    sub = filter_by_year_range(prim, 2000, 2010)
    assert len(sub) == 11
    assert sub["year"].min() == 2000 and sub["year"].max() == 2010

    sub_rev = filter_by_year_range(prim, 2010, 2000)
    assert len(sub_rev) == 11

    csv_bytes = dataframe_to_csv_bytes(sub)
    assert b"rice_production_tonnes" in csv_bytes
    assert b"2000" in csv_bytes


def test_model_loading_metrics_and_no_future_leakage_in_recursive():
    est = load_ridge_model()
    holdout = load_table("final_holdout_predictions_audit.csv")
    base_comp = load_table("baseline_comparison_audit.csv")

    assert len(holdout) == 5
    # Verify recursive predictions feed prior prediction, NOT actual t-1
    assert np.isclose(holdout.loc[0, "Ridge_AR1_Trend_1step_t"], holdout.loc[0, "Ridge_AR1_Trend_Recursive5yr_t"])
    for i in range(1, len(holdout)):
        yr = int(holdout.loc[i, "year"])
        prev_rec = float(holdout.loc[i - 1, "Ridge_AR1_Trend_Recursive5yr_t"])
        expected_rec = float(est.predict(np.array([[yr, prev_rec]]))[0])
        assert np.isclose(holdout.loc[i, "Ridge_AR1_Trend_Recursive5yr_t"], expected_rec)

    ridge_1step_row = base_comp[base_comp["model_and_mode"] == "Ridge_AR1_Trend_1step_t"].iloc[0]
    assert np.isclose(ridge_1step_row["rmse"], 442763.184712, atol=1.0)


def test_streamlit_app_startup_and_all_six_pages():
    at = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=90)
    at.run()
    assert not at.exception, f"App startup raised exception: {at.exception}"

    page_names = [
        "1. Overview",
        "2. Rice Production Analytics",
        "3. Climate Intelligence",
        "4. Statistical Insights",
        "5. Predictive Analytics",
        "6. Research & Methodology",
    ]
    for pname in page_names:
        at.sidebar.radio[0].set_value(pname).run()
        assert not at.exception, f"Page {pname} raised exception: {at.exception}"
