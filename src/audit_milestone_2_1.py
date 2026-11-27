import json
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.io import MemoryFile
from rasterio.windows import from_bounds
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
INT_DIR = BASE_DIR / "data" / "intermediate"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"
TAB_DIR = BASE_DIR / "outputs" / "tables"

PRIMARY_COLS = [
    "year",
    "rice_production_tonnes",
    "rice_harvested_area_ha",
    "rice_yield_tonnes_per_ha",
    "rice_production_flag",
    "rice_harvested_area_flag",
    "rice_yield_flag",
    "annual_rainfall_mm",
    "chirps_wet_season_mm",
    "chirps_wet_season_share_pct",
    "annual_mean_temperature_c",
    "annual_max_temperature_c",
    "annual_min_temperature_c",
    "nasa_rel_humidity_pct",
    "nasa_wet_mean_temp_c",
    "nasa_wet_max_temp_c",
    "nasa_wet_rel_humidity_pct",
]

EXTENDED_COLS = PRIMARY_COLS + [
    "nasa_solar_rad_mj_m2_day",
    "chirps_annual_median_mm",
    "chirps_annual_min_mm",
    "chirps_annual_max_mm",
    "chirps_annual_spatial_std_mm",
    "outlier_flag_production_iqr",
    "outlier_flag_yield_iqr",
    "outlier_flag_chirps_rain_iqr",
]


def run_audit():
    df = pd.read_csv(PROC_DIR / "sierra_leone_rice_climate_1981_2024.csv")
    print(f"=== 1. PROCESSED DATASET AUDIT ===")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} cols")
    print(f"Duplicate years: {df['year'].duplicated().sum()}")
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print(f"Complete-case rows (all 38 cols): {len(df.dropna())}")
    print(f"Complete-case rows (Primary 17 cols): {len(df[PRIMARY_COLS].dropna())}")
    print(f"Complete-case rows (Extended 25 cols, 1984-2024): {len(df[EXTENDED_COLS].dropna())}")

    # 2. FAOSTAT audit
    fao_long = pd.read_csv(INT_DIR / "faostat_sierra_leone_rice_long.csv")
    print(f"\n=== 2. FAOSTAT AUDIT ===")
    print(f"FAOSTAT long rows: {len(fao_long)} ({fao_long['year'].min()}-{fao_long['year'].max()}), missing={fao_long[['rice_production_tonnes','rice_harvested_area_ha','rice_yield_kg_per_ha']].isna().sum().sum()}")
    calc_p = (fao_long["rice_yield_kg_per_ha"] / 1000.0) * fao_long["rice_harvested_area_ha"]
    abs_d = (fao_long["rice_production_tonnes"] - calc_p).abs()
    rel_d = (abs_d / fao_long["rice_production_tonnes"]) * 100.0
    print(f"1961-2024 Production vs Yield*Area: max abs diff={abs_d.max():.4f} t, max rel diff={rel_d.max():.5f}%")

    # 3. CHIRPS verification + reproducible single-month extraction (2020-08)
    print(f"\n=== 3. CHIRPS AUDIT ===")
    chirps_tifs = sorted((RAW_DIR / "chirps").glob("chirps-v3.0.*.tif"))
    print(f"Local raw CHIRPS GeoTIFFs in data/raw/chirps/: {len(chirps_tifs)} ({chirps_tifs[0].name} .. {chirps_tifs[-1].name})")
    chirps_m = pd.read_csv(INT_DIR / "chirps_sierra_leone_monthly_1981_2024.csv")
    print(f"CHIRPS monthly CSV rows: {len(chirps_m)}, unique (year,month): {len(chirps_m[['year','month']].drop_duplicates())}, missing: {chirps_m.isna().sum().sum()}")

    # Reproducible single-month verification: 2020-08
    gdf = gpd.read_file(RAW_DIR / "sierra_leone_boundary.geojson").to_crs("EPSG:4326")
    bounds = tuple(gdf.total_bounds)
    geoms = list(gdf.geometry)
    test_url = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/africa/tifs/chirps-v3.0.2020.08.tif"
    r = requests.get(test_url, timeout=60)
    r.raise_for_status()
    with MemoryFile(r.content) as mf:
        with mf.open() as src:
            win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
            arr = src.read(1, window=win)
            wtrans = src.window_transform(win)
            mask = geometry_mask(geoms, transform=wtrans, invert=False, out_shape=arr.shape)
            valid = (~mask) & np.isfinite(arr) & (arr != src.nodata) & (arr >= 0)
            vals = arr[valid]
            repro_mean = float(np.mean(vals))
            csv_mean = float(chirps_m.loc[(chirps_m["year"] == 2020) & (chirps_m["month"] == 8), "mean_mm"].iloc[0])
            print(f"Reproducible 2020-08 check: pixels={vals.size}, extracted_mean={repro_mean:.6f} mm, csv_mean={csv_mean:.6f} mm, diff={abs(repro_mean-csv_mean):.8f} mm")

    # 4. NASA POWER audit (verify ANN vs monthly mean for T2M_MAX / T2M_MIN)
    print(f"\n=== 4. NASA POWER AUDIT ===")
    nasa_m = pd.read_csv(INT_DIR / "nasa_power_monthly_long.csv")
    print(f"NASA monthly long rows: {len(nasa_m)}, NaN count: {nasa_m['VALUE'].isna().sum()} (expected: 5 regions * 3 yrs * 12 mos = 180)")
    t2m_max_m = nasa_m[nasa_m["PARAMETER"] == "T2M_MAX"].groupby("YEAR")["VALUE"].mean()
    print(f"T2M_MAX mean of 12 monthly maxes (1981-2024): min={t2m_max_m.loc[1981:2024].min():.2f} C, max={t2m_max_m.loc[1981:2024].max():.2f} C")
    print(f"NASA ANN T2M_MAX in processed CSV (annual extreme max): min={df['annual_max_temperature_c'].min():.2f} C, max={df['annual_max_temperature_c'].max():.2f} C")

    # 5. Rainfall disagreement investigation
    print(f"\n=== 5. RAINFALL DISAGREEMENT INVESTIGATION ===")
    c_ann = df["annual_rainfall_mm"]
    n_ann = df["nasa_precip_annual_mm"]
    c_wet = df["chirps_wet_season_mm"]
    n_wet = df["nasa_precip_wet_mm"]

    ann_pearson = c_ann.corr(n_ann, method="pearson")
    ann_spearman = c_ann.rank().corr(n_ann.rank(), method="pearson")
    ann_mad = (c_ann - n_ann).abs().mean()
    ann_rmsd = np.sqrt(((c_ann - n_ann) ** 2).mean())

    wet_pearson = c_wet.corr(n_wet, method="pearson")
    wet_spearman = c_wet.rank().corr(n_wet.rank(), method="pearson")
    wet_mad = (c_wet - n_wet).abs().mean()
    wet_rmsd = np.sqrt(((c_wet - n_wet) ** 2).mean())

    print(f"Annual (n=44): Pearson r={ann_pearson:.4f}, Spearman rho={ann_spearman:.4f}, MAD={ann_mad:.2f} mm, RMSD={ann_rmsd:.2f} mm")
    print(f"Wet Season May-Nov (n=44): Pearson r={wet_pearson:.4f}, Spearman rho={wet_spearman:.4f}, MAD={wet_mad:.2f} mm, RMSD={wet_rmsd:.2f} mm")

    # Comparison figure
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].plot(df["year"], c_ann, "o-", label="CHIRPS v3.0 Annual (mm)", linewidth=2)
    axes[0].plot(df["year"], n_ann, "s--", label="NASA POWER Annual (mm)", linewidth=1.8)
    axes[0].set_title(f"Annual Rainfall Time Series (1981-2024)\nMAD={ann_mad:.1f} mm, RMSD={ann_rmsd:.1f} mm")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Rainfall (mm)")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].scatter(c_ann, n_ann, c=df["year"], cmap="viridis", s=55, edgecolor="k", alpha=0.85)
    lims = [min(c_ann.min(), n_ann.min()) - 100, max(c_ann.max(), n_ann.max()) + 100]
    axes[1].plot(lims, lims, "r--", label="1:1 Identity Line")
    axes[1].set_title(f"CHIRPS vs NASA POWER Scatter\nPearson r={ann_pearson:.4f}, Spearman rho={ann_spearman:.4f}")
    axes[1].set_xlabel("CHIRPS v3.0 Annual Rainfall (mm)")
    axes[1].set_ylabel("NASA POWER PRECTOTCORR Annual (mm)")
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "rainfall_disagreement_audit.png", dpi=150)
    plt.close()

    # 6. Produce Primary (1981-2024, n=44) and Extended (1984-2024, n=41) datasets
    primary_df = df[PRIMARY_COLS].copy()
    extended_df = df[EXTENDED_COLS].dropna(subset=["nasa_solar_rad_mj_m2_day"]).reset_index(drop=True)

    primary_path = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"
    extended_path = PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv"
    primary_df.to_csv(primary_path, index=False)
    extended_df.to_csv(extended_path, index=False)
    print(f"\n=== 6. SAVED PRIMARY & EXTENDED DATASETS ===")
    print(f"Primary:  {primary_path.name} ({primary_df.shape[0]} rows x {primary_df.shape[1]} cols, missing={primary_df.isna().sum().sum()})")
    print(f"Extended: {extended_path.name} ({extended_df.shape[0]} rows x {extended_df.shape[1]} cols, missing={extended_df.isna().sum().sum()})")


if __name__ == "__main__":
    run_audit()
