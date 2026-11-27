from pathlib import Path
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
INT_DIR = BASE_DIR / "data" / "intermediate"
PROC_DIR = BASE_DIR / "data" / "processed"

PROC_FILE = PROC_DIR / "sierra_leone_rice_climate_1981_2024.csv"
PRIMARY_FILE = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"
EXTENDED_FILE = PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv"
NASA_MONTHLY = INT_DIR / "nasa_power_monthly_long.csv"
CHIRPS_MONTHLY = INT_DIR / "chirps_sierra_leone_monthly_1981_2024.csv"


@pytest.fixture(scope="module")
def df():
    assert PROC_FILE.exists(), f"Processed dataset missing: {PROC_FILE}"
    return pd.read_csv(PROC_FILE)


@pytest.fixture(scope="module")
def primary_df():
    assert PRIMARY_FILE.exists(), f"Primary dataset missing: {PRIMARY_FILE}"
    return pd.read_csv(PRIMARY_FILE)


@pytest.fixture(scope="module")
def extended_df():
    assert EXTENDED_FILE.exists(), f"Extended dataset missing: {EXTENDED_FILE}"
    return pd.read_csv(EXTENDED_FILE)


def test_annual_coverage_and_uniqueness(df, primary_df, extended_df):
    for d, exp_len, min_yr in [(df, 44, 1981), (primary_df, 44, 1981), (extended_df, 41, 1984)]:
        assert d["year"].is_unique, "Duplicate year records found"
        assert len(d) == exp_len
        assert d["year"].min() == min_yr
        assert d["year"].max() == 2024


def test_source_traceability():
    assert (RAW_DIR / "faostat_Production_Crops_Livestock_E_Africa.zip").exists()
    assert (RAW_DIR / "faostat_metadata.json").exists()
    assert (RAW_DIR / "nasa_power" / "nasa_power_metadata.json").exists()
    assert (RAW_DIR / "chirps_metadata.json").exists()
    assert (RAW_DIR / "sierra_leone_boundary.geojson").exists()
    assert len(list((RAW_DIR / "chirps").glob("chirps-v3.0.*.tif"))) == 44


def test_agricultural_values_and_units(primary_df):
    assert (primary_df["rice_production_tonnes"] > 0).all()
    assert (primary_df["rice_harvested_area_ha"] >= 0).all()
    assert (primary_df["rice_yield_tonnes_per_ha"] > 0.1).all()
    assert (primary_df["rice_yield_tonnes_per_ha"] < 10.0).all()


def test_climate_units_and_no_impossible_values(primary_df, extended_df):
    assert primary_df["annual_rainfall_mm"].between(500, 6000).all()
    assert primary_df["chirps_wet_season_mm"].between(500, 6000).all()
    assert primary_df["annual_mean_temperature_c"].between(15, 38).all()
    assert primary_df["annual_max_temperature_c"].between(20, 48).all()
    assert primary_df["annual_min_temperature_c"].between(5, 30).all()
    assert primary_df["nasa_rel_humidity_pct"].between(0, 100).all()
    assert extended_df["nasa_solar_rad_mj_m2_day"].between(5, 30).all()


def test_missing_value_policy(df, primary_df, extended_df):
    assert primary_df.isna().sum().sum() == 0, "Primary dataset must have 0 missing values"
    assert extended_df.isna().sum().sum() == 0, "Extended dataset must have 0 missing values"
    assert df["nasa_solar_rad_mj_m2_day"].isna().sum() == 3
    numeric_cols = [c for c in df.select_dtypes(include="number").columns if c != "precip_diff_chirps_minus_nasa_mm"]
    for col in numeric_cols:
        assert not (df[col] <= -990).any(), f"Unhandled sentinel value <= -990 in {col}"

    nasa_m = pd.read_csv(NASA_MONTHLY)
    assert not (nasa_m["VALUE"] <= -990).any(), "Unhandled -999 sentinel in NASA monthly data"
    assert len(nasa_m.drop_duplicates(subset=["REGION", "PARAMETER", "YEAR", "MONTH"])) == len(nasa_m)


def test_production_equals_yield_times_area(df):
    calc_prod = df["rice_yield_tonnes_per_ha"] * df["rice_harvested_area_ha"]
    rel_diff = ((df["rice_production_tonnes"] - calc_prod).abs() / df["rice_production_tonnes"]) * 100.0
    assert (rel_diff < 0.05).all(), f"Max relative diff too high: {rel_diff.max():.4f}%"


def test_chirps_monthly_completeness_and_aggregation(df):
    cm = pd.read_csv(CHIRPS_MONTHLY)
    assert len(cm) == 528, f"Expected 528 monthly records (44*12), got {len(cm)}"
    assert len(cm.drop_duplicates(subset=["year", "month"])) == 528
    assert cm.isna().sum().sum() == 0
    assert (cm["valid_pixels"] == 2393).all()

    diff = (df["annual_rainfall_mm"] - df["chirps_monthly_sum_mm"]).abs()
    assert (diff < 15.0).all(), f"CHIRPS annual raster vs monthly sum mismatch: max diff {diff.max():.2f} mm"


def test_no_synthetic_observations(df):
    valid_flags = {"A", "E", "I", "X"}
    assert set(df["rice_production_flag"].unique()).issubset(valid_flags)
    assert set(df["rice_yield_flag"].unique()).issubset(valid_flags)
    assert set(df["rice_harvested_area_flag"].unique()).issubset(valid_flags)
