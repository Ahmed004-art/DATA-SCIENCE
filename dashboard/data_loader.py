from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
INT_DIR = BASE_DIR / "data" / "intermediate"
TAB_DIR = BASE_DIR / "outputs" / "tables"
MODELS_DIR = BASE_DIR / "models"


def _read_csv_safe(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Required dataset or table not found: {path}")
    return pd.read_csv(path)


@st.cache_data
def load_primary_dataset() -> pd.DataFrame:
    return _read_csv_safe(PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv").sort_values("year").reset_index(drop=True)


@st.cache_data
def load_extended_dataset() -> pd.DataFrame:
    return _read_csv_safe(PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv").sort_values("year").reset_index(drop=True)


@st.cache_data
def load_full_integrated_dataset() -> pd.DataFrame:
    return _read_csv_safe(PROC_DIR / "sierra_leone_rice_climate_1981_2024.csv").sort_values("year").reset_index(drop=True)


@st.cache_data
def load_chirps_monthly() -> pd.DataFrame:
    return _read_csv_safe(INT_DIR / "chirps_sierra_leone_monthly_1981_2024.csv").sort_values(["year", "month"]).reset_index(drop=True)


@st.cache_data
def load_table(filename: str) -> pd.DataFrame:
    return _read_csv_safe(TAB_DIR / filename)


@st.cache_resource
def load_ridge_model():
    model_path = MODELS_DIR / "task_b_ridge_ar1_trend.joblib"
    if not model_path.exists():
        raise FileNotFoundError(f"Saved model artifact not found: {model_path}")
    return joblib.load(model_path)


def filter_by_year_range(df: pd.DataFrame, start_year: int, end_year: int) -> pd.DataFrame:
    if start_year > end_year:
        start_year, end_year = end_year, start_year
    return df[df["year"].between(int(start_year), int(end_year))].copy().reset_index(drop=True)


def compute_overview_kpis(primary_df: pd.DataFrame, trend_df: pd.DataFrame) -> dict:
    df = primary_df.sort_values("year").reset_index(drop=True)
    latest = df.iloc[-1]
    earliest = df.iloc[0]
    prod_change_pct = ((latest["rice_production_tonnes"] - earliest["rice_production_tonnes"]) / earliest["rice_production_tonnes"]) * 100.0
    temp_row = trend_df[trend_df["variable"] == "annual_mean_temperature_c"].iloc[0]
    return {
        "latest_year": int(latest["year"]),
        "earliest_year": int(earliest["year"]),
        "latest_production_t": float(latest["rice_production_tonnes"]),
        "latest_yield_t_ha": float(latest["rice_yield_tonnes_per_ha"]),
        "latest_area_ha": float(latest["rice_harvested_area_ha"]),
        "long_term_prod_change_pct": float(prod_change_pct),
        "avg_annual_rainfall_mm": float(df["annual_rainfall_mm"].mean()),
        "temp_slope_per_decade_c": float(temp_row["ols_slope_per_yr"] * 10.0),
        "temp_trend_p": float(temp_row["ols_p_value"]),
    }


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")
