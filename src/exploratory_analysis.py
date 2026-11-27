from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
TAB_DIR = BASE_DIR / "outputs" / "tables"

PRIMARY_PATH = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"
EXTENDED_PATH = PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv"

CORE_VARS = [
    "rice_production_tonnes",
    "rice_yield_tonnes_per_ha",
    "rice_harvested_area_ha",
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


def compute_descriptive_stats(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = []
    for c in cols:
        s = df[c].dropna()
        mean_val = float(s.mean())
        std_val = float(s.std(ddof=1))
        q25 = float(s.quantile(0.25))
        q75 = float(s.quantile(0.75))
        rows.append({
            "variable": c,
            "n": int(s.count()),
            "mean": mean_val,
            "median": float(s.median()),
            "std": std_val,
            "min": float(s.min()),
            "max": float(s.max()),
            "range": float(s.max() - s.min()),
            "q25": q25,
            "q75": q75,
            "iqr": q75 - q25,
            "cv_pct": (std_val / mean_val * 100.0) if mean_val != 0 else np.nan,
            "skewness": float(s.skew()),
            "kurtosis": float(s.kurt()),
        })
    return pd.DataFrame(rows)


def compute_decomposition(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Exact Shapley-Sun / LMDI-style additive decomposition of Production = Yield * Area."""
    d = df.sort_values("year").reset_index(drop=True)
    yoy_rows = []
    for i in range(1, len(d)):
        p0, p1 = d.loc[i - 1, "rice_production_tonnes"], d.loc[i, "rice_production_tonnes"]
        a0, a1 = d.loc[i - 1, "rice_harvested_area_ha"], d.loc[i, "rice_harvested_area_ha"]
        y0, y1 = d.loc[i - 1, "rice_yield_tonnes_per_ha"], d.loc[i, "rice_yield_tonnes_per_ha"]
        dp_exact = (a1 * y1) - (a0 * y0)
        area_eff = (a1 - a0) * 0.5 * (y0 + y1)
        yield_eff = (y1 - y0) * 0.5 * (a0 + a1)
        yoy_rows.append({
            "year": int(d.loc[i, "year"]),
            "prev_year": int(d.loc[i - 1, "year"]),
            "delta_production_reported_t": p1 - p0,
            "delta_production_exact_t": dp_exact,
            "area_contribution_t": area_eff,
            "yield_contribution_t": yield_eff,
            "yoy_production_pct": (p1 - p0) / p0 * 100.0,
            "yoy_area_pct": (a1 - a0) / a0 * 100.0,
            "yoy_yield_pct": (y1 - y0) / y0 * 100.0,
        })
    yoy_df = pd.DataFrame(yoy_rows)

    # Period summaries (1981-2000, 2000-2024, 1981-2024)
    period_rows = []
    for y_start, y_end, label in [
        (1981, 2000, "1981-2000 (Pre-war & Civil War)"),
        (2000, 2024, "2000-2024 (Post-war Recovery & Expansion)"),
        (1981, 2024, "1981-2024 (Full Research Period)"),
    ]:
        r0 = d[d["year"] == y_start].iloc[0]
        r1 = d[d["year"] == y_end].iloc[0]
        dp = (r1["rice_harvested_area_ha"] * r1["rice_yield_tonnes_per_ha"]) - (
            r0["rice_harvested_area_ha"] * r0["rice_yield_tonnes_per_ha"]
        )
        ae = (r1["rice_harvested_area_ha"] - r0["rice_harvested_area_ha"]) * 0.5 * (
            r0["rice_yield_tonnes_per_ha"] + r1["rice_yield_tonnes_per_ha"]
        )
        ye = (r1["rice_yield_tonnes_per_ha"] - r0["rice_yield_tonnes_per_ha"]) * 0.5 * (
            r0["rice_harvested_area_ha"] + r1["rice_harvested_area_ha"]
        )
        period_rows.append({
            "period": label,
            "start_prod_t": r0["rice_production_tonnes"],
            "end_prod_t": r1["rice_production_tonnes"],
            "delta_prod_t": r1["rice_production_tonnes"] - r0["rice_production_tonnes"],
            "area_contribution_t": ae,
            "yield_contribution_t": ye,
            "area_share_pct": (ae / dp * 100.0) if dp != 0 else np.nan,
            "yield_share_pct": (ye / dp * 100.0) if dp != 0 else np.nan,
        })
    return yoy_df, pd.DataFrame(period_rows)


def investigate_outliers(df: pd.DataFrame) -> pd.DataFrame:
    check_cols = [
        "rice_production_tonnes",
        "rice_yield_tonnes_per_ha",
        "rice_harvested_area_ha",
        "annual_rainfall_mm",
        "chirps_wet_season_mm",
        "annual_mean_temperature_c",
        "annual_max_temperature_c",
    ]
    anomaly_rows = []
    for c in check_cols:
        s = df[c]
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        mean_v, std_v = s.mean(), s.std(ddof=1)
        for idx, val in s.items():
            z = (val - mean_v) / std_v
            is_iqr = bool((val < q1 - 1.5 * iqr) or (val > q3 + 1.5 * iqr))
            is_z2 = bool(abs(z) > 2.0)
            if is_iqr or is_z2:
                anomaly_rows.append({
                    "year": int(df.loc[idx, "year"]),
                    "variable": c,
                    "value": float(val),
                    "z_score": float(z),
                    "iqr_outlier": is_iqr,
                    "z_gt_2": is_z2,
                    "rice_production_flag": df.loc[idx, "rice_production_flag"],
                    "rice_yield_flag": df.loc[idx, "rice_yield_flag"],
                })
    return pd.DataFrame(anomaly_rows).sort_values(["year", "variable"]).reset_index(drop=True)


def run_exploratory_analysis():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    primary = pd.read_csv(PRIMARY_PATH)
    extended = pd.read_csv(EXTENDED_PATH)

    desc_primary = compute_descriptive_stats(primary, CORE_VARS)
    desc_primary.to_csv(TAB_DIR / "descriptive_statistics_primary.csv", index=False)

    desc_ext = compute_descriptive_stats(extended, ["nasa_solar_rad_mj_m2_day"])
    desc_ext.to_csv(TAB_DIR / "descriptive_statistics_extended.csv", index=False)

    yoy_df, period_df = compute_decomposition(primary)
    yoy_df.to_csv(TAB_DIR / "time_series_annual_changes.csv", index=False)
    period_df.to_csv(TAB_DIR / "production_decomposition_periods.csv", index=False)

    # Decadal summary
    bins = [1980, 1990, 2000, 2010, 2020, 2025]
    labels = ["1981-1990", "1991-2000", "2001-2010", "2011-2020", "2021-2024"]
    primary["decade"] = pd.cut(primary["year"], bins=bins, labels=labels)
    dec_df = primary.groupby("decade", observed=True)[
        ["rice_production_tonnes", "rice_yield_tonnes_per_ha", "rice_harvested_area_ha",
         "annual_rainfall_mm", "chirps_wet_season_mm", "annual_mean_temperature_c"]
    ].agg(["mean", "std"]).reset_index()
    dec_df.columns = ["_".join([str(x) for x in col if x]).strip("_") for col in dec_df.columns]
    dec_df.to_csv(TAB_DIR / "decadal_summary.csv", index=False)

    outliers = investigate_outliers(primary)
    outliers.to_csv(TAB_DIR / "outlier_anomaly_investigation.csv", index=False)

    print(f"Exploratory analysis complete: {len(desc_primary)} primary stats, {len(yoy_df)} YoY rows, {len(outliers)} flagged anomalies.")


if __name__ == "__main__":
    run_exploratory_analysis()
