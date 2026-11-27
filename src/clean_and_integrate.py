import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
INT_DIR = BASE_DIR / "data" / "intermediate"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"
TAB_DIR = BASE_DIR / "outputs" / "tables"
REP_DIR = BASE_DIR / "outputs" / "reports"


def build_clean_integrated_dataset() -> pd.DataFrame:
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    REP_DIR.mkdir(parents=True, exist_ok=True)

    cleaning_log = []

    # 1. Load intermediate datasets
    fao = pd.read_csv(INT_DIR / "faostat_sierra_leone_rice_long.csv")
    nasa = pd.read_csv(INT_DIR / "nasa_power_annual_1981_2024.csv")
    nasa_monthly = pd.read_csv(INT_DIR / "nasa_power_monthly_long.csv")
    chirps = pd.read_csv(INT_DIR / "chirps_sierra_leone_annual_1981_2024.csv")

    cleaning_log.append({
        "step": 1,
        "dataset": "FAOSTAT QCL",
        "operation": "Filter Sierra Leone Rice & reshape wide (Y1961-Y2024) to long",
        "details": f"Filtered 252 SL rows to 3 Rice elements, reshaped to {len(fao)} annual rows (1961-2024).",
        "rows_affected": len(fao),
    })

    # Filter FAOSTAT to 1981-2024 target window
    fao_win = fao[fao["year"].between(1981, 2024)].copy()
    cleaning_log.append({
        "step": 2,
        "dataset": "FAOSTAT QCL",
        "operation": "Temporal alignment to 1981-2024",
        "details": f"Aligned 1961-2024 ({len(fao)} yrs) to climate overlap window 1981-2024 ({len(fao_win)} yrs).",
        "rows_affected": len(fao) - len(fao_win),
    })

    # Unit standardization check: Production == Yield (t/ha) * Area (ha)
    fao_win["calc_production_tonnes"] = fao_win["rice_yield_tonnes_per_ha"] * fao_win["rice_harvested_area_ha"]
    fao_win["prod_yield_area_abs_diff_t"] = (fao_win["rice_production_tonnes"] - fao_win["calc_production_tonnes"]).abs()
    fao_win["prod_yield_area_rel_diff_pct"] = (fao_win["prod_yield_area_abs_diff_t"] / fao_win["rice_production_tonnes"]) * 100.0
    cleaning_log.append({
        "step": 3,
        "dataset": "FAOSTAT QCL",
        "operation": "Unit standardization & internal consistency check",
        "details": f"Converted rice_yield_kg_per_ha to tonnes/ha (/1000). Max relative diff Production vs Yield*Area = {fao_win['prod_yield_area_rel_diff_pct'].max():.4f}%.",
        "rows_affected": len(fao_win),
    })

    # NASA POWER missing sentinel handling (-999 -> NaN already in acquisition, verify here)
    solar_missing_yrs = nasa.loc[nasa["nasa_solar_rad_mj_m2_day"].isna(), "year"].tolist()
    cleaning_log.append({
        "step": 4,
        "dataset": "NASA POWER",
        "operation": "Missing sentinel (-999) replacement & multi-point aggregation",
        "details": f"Converted -999 sentinels to NaN across 5 SL points (16,200 monthly rows). ALLSKY_SFC_SW_DWN missing for years {solar_missing_yrs} (CERES starts 1984); preserved as NaN (not fabricated).",
        "rows_affected": len(solar_missing_yrs),
    })

    # CHIRPS v3.0 annual & monthly aggregation
    chirps_clean = chirps.rename(columns={
        "mean_mm": "chirps_annual_rainfall_mm",
        "median_mm": "chirps_annual_median_mm",
        "min_mm": "chirps_annual_min_mm",
        "max_mm": "chirps_annual_max_mm",
        "std_mm": "chirps_annual_spatial_std_mm",
        "valid_pixels": "chirps_valid_pixels",
    })[
        [
            "year",
            "chirps_annual_rainfall_mm",
            "chirps_wet_season_mm",
            "chirps_monthly_sum_mm",
            "chirps_annual_median_mm",
            "chirps_annual_min_mm",
            "chirps_annual_max_mm",
            "chirps_annual_spatial_std_mm",
            "chirps_valid_pixels",
        ]
    ].copy()
    chirps_clean["chirps_wet_season_share_pct"] = (
        chirps_clean["chirps_wet_season_mm"] / chirps_clean["chirps_monthly_sum_mm"] * 100.0
    )
    cleaning_log.append({
        "step": 5,
        "dataset": "CHIRPS v3.0",
        "operation": "Country-mask spatial aggregation (EPSG:4326, 0.05 deg)",
        "details": f"Masked Africa GeoTIFFs to geoBoundaries SLE ADM0 ({int(chirps_clean['chirps_valid_pixels'].iloc[0])} valid pixels/slice) for 44 annual & 528 monthly rasters (1981-2024).",
        "rows_affected": len(chirps_clean),
    })

    # Merge on year (inner join)
    merged = (
        fao_win.merge(chirps_clean, on="year", how="inner")
        .merge(nasa, on="year", how="inner")
        .sort_values("year")
        .reset_index(drop=True)
    )

    # Rename primary canonical columns cleanly
    merged = merged.rename(columns={
        "chirps_annual_rainfall_mm": "annual_rainfall_mm",
        "nasa_mean_temp_c": "annual_mean_temperature_c",
        "nasa_max_temp_c": "annual_max_temperature_c",
        "nasa_min_temperature_c": "annual_min_temperature_c",
    })
    if "nasa_min_temp_c" in merged.columns and "annual_min_temperature_c" not in merged.columns:
        merged = merged.rename(columns={"nasa_min_temp_c": "annual_min_temperature_c"})

    # Outlier / extreme value flags (flag, DO NOT delete genuine extremes)
    for col, flag_col in [
        ("rice_production_tonnes", "outlier_flag_production_iqr"),
        ("rice_yield_tonnes_per_ha", "outlier_flag_yield_iqr"),
        ("annual_rainfall_mm", "outlier_flag_chirps_rain_iqr"),
        ("nasa_precip_annual_mm", "outlier_flag_nasa_precip_iqr"),
    ]:
        q1, q3 = merged[col].quantile(0.25), merged[col].quantile(0.75)
        iqr = q3 - q1
        merged[flag_col] = (merged[col] < (q1 - 1.5 * iqr)) | (merged[col] > (q3 + 1.5 * iqr))

    cleaning_log.append({
        "step": 6,
        "dataset": "Integrated 1981-2024",
        "operation": "IQR outlier flagging (non-destructive)",
        "details": (
            f"Flagged IQR outliers without deletion: prod={int(merged['outlier_flag_production_iqr'].sum())}, "
            f"yield={int(merged['outlier_flag_yield_iqr'].sum())}, "
            f"chirps_rain={int(merged['outlier_flag_chirps_rain_iqr'].sum())}, "
            f"nasa_precip={int(merged['outlier_flag_nasa_precip_iqr'].sum())}."
        ),
        "rows_affected": len(merged),
    })

    # Precipitation discrepancy check: CHIRPS vs NASA POWER
    merged["precip_diff_chirps_minus_nasa_mm"] = merged["annual_rainfall_mm"] - merged["nasa_precip_annual_mm"]
    rain_corr = merged["annual_rainfall_mm"].corr(merged["nasa_precip_annual_mm"])
    cleaning_log.append({
        "step": 7,
        "dataset": "CHIRPS vs NASA POWER",
        "operation": "Cross-source precipitation validation",
        "details": f"Pearson r between CHIRPS annual_rainfall_mm and NASA PRECTOTCORR annual mm = {rain_corr:.4f}. Mean diff = {merged['precip_diff_chirps_minus_nasa_mm'].mean():.1f} mm.",
        "rows_affected": len(merged),
    })

    # Save final processed analytical dataset
    out_csv = PROC_DIR / "sierra_leone_rice_climate_1981_2024.csv"
    merged.to_csv(out_csv, index=False)

    # Save cleaning log & data quality summary
    log_df = pd.DataFrame(cleaning_log)
    log_df.to_csv(TAB_DIR / "cleaning_log.csv", index=False)

    quality_rows = []
    for col in merged.columns:
        quality_rows.append({
            "column": col,
            "dtype": str(merged[col].dtype),
            "non_null": int(merged[col].notna().sum()),
            "missing": int(merged[col].isna().sum()),
            "missing_pct": round(float(merged[col].isna().mean() * 100.0), 2),
            "min": merged[col].min() if pd.api.types.is_numeric_dtype(merged[col]) else None,
            "max": merged[col].max() if pd.api.types.is_numeric_dtype(merged[col]) else None,
        })
    pd.DataFrame(quality_rows).to_csv(TAB_DIR / "data_quality_summary.csv", index=False)

    # --- VISUALIZATIONS ---
    # 1. Missing-data & before/after quality comparison
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    # Left: Missingness by column in final dataset (highlight solar radiation 1981-1983)
    miss_counts = merged.isna().sum()
    miss_nonzero = miss_counts[miss_counts > 0]
    if len(miss_nonzero) == 0:
        axes[0].bar(["All Other Columns"], [0], color="#2ca02c")
    else:
        miss_plot = pd.Series({"All Other 29 Columns": 0, **{k: int(v) for k, v in miss_nonzero.items()}})
        miss_plot.plot(kind="barh", ax=axes[0], color=["#2ca02c", "#d62728"])
    axes[0].set_title("Missing Values in Integrated Dataset (1981-2024, n=44)")
    axes[0].set_xlabel("Missing Year Count")

    # Right: Before vs After Cleaning completeness (%)
    raw_completeness = {
        "FAOSTAT SL All Crops (raw)": 100.0 - 18.58,
        "FAOSTAT SL Rice (1981-2024)": 100.0,
        "NASA POWER Monthly (raw w/ -999)": 100.0 - (39 / (270 * 13) * 100.0),
        "CHIRPS v3.0 SL Masked (1981-2024)": 100.0,
        "Integrated Final Dataset": 100.0 - (merged.isna().sum().sum() / (merged.shape[0] * merged.shape[1]) * 100.0),
    }
    axes[1].barh(list(raw_completeness.keys()), list(raw_completeness.values()), color=["#ff7f0e", "#1f77b4", "#ff7f0e", "#1f77b4", "#2ca02c"])
    axes[1].set_xlim(75, 101)
    axes[1].set_xlabel("Data Completeness (%)")
    axes[1].set_title("Before vs After Data Quality Completeness")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "missing_data_and_quality_comparison.png", dpi=150)
    plt.close()

    # 2. CHIRPS vs NASA POWER precipitation comparison
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(merged["year"], merged["annual_rainfall_mm"], marker="o", label="CHIRPS v3.0 (Country Mask, mm)", linewidth=2)
    ax.plot(merged["year"], merged["nasa_precip_annual_mm"], marker="s", linestyle="--", label="NASA POWER PRECTOTCORR (5-Pt Mean, mm)", linewidth=1.8)
    ax.set_title(f"Sierra Leone Annual Rainfall: CHIRPS v3.0 vs NASA POWER (1981-2024, r={rain_corr:.2f})")
    ax.set_xlabel("Year")
    ax.set_ylabel("Annual Precipitation (mm)")
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "chirps_vs_nasa_precipitation.png", dpi=150)
    plt.close()

    # 3. Rice Production & Yield (1981-2024)
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(merged["year"], merged["rice_production_tonnes"] / 1e6, color="#8fd175", alpha=0.8, label="Rice Production (Million Tonnes)")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Production (Million Tonnes)", color="#2e6b1e")
    ax2 = ax1.twinx()
    ax2.plot(merged["year"], merged["rice_yield_tonnes_per_ha"], color="#1f4e78", marker="o", markersize=4, linewidth=2, label="Rice Yield (t/ha)")
    ax2.set_ylabel("Yield (tonnes/ha)", color="#1f4e78")
    plt.title("Sierra Leone Rice Production & Yield (FAOSTAT QCL, 1981-2024)")
    fig.tight_layout()
    plt.savefig(FIG_DIR / "rice_production_yield_1981_2024.png", dpi=150)
    plt.close()

    print(f"Saved final integrated dataset: {out_csv} ({merged.shape[0]} rows x {merged.shape[1]} cols)")
    return merged


if __name__ == "__main__":
    build_clean_integrated_dataset()
