from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
TAB_DIR = BASE_DIR / "outputs" / "tables"

PRIMARY_PATH = PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv"
EXTENDED_PATH = PROC_DIR / "sierra_leone_rice_climate_extended_1984_2024.csv"


def mann_kendall_test(y: np.ndarray) -> dict:
    """Two-sided Mann-Kendall trend test with tie correction and Sen's slope."""
    n = len(y)
    s = 0
    slopes = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            diff = y[j] - y[i]
            if diff > 0:
                s += 1
            elif diff < 0:
                s -= 1
            slopes.append(diff / (j - i))
    sen_slope = float(np.median(slopes))

    # Variance with tie correction
    _, counts = np.unique(y, return_counts=True)
    tie_term = np.sum(counts * (counts - 1) * (2 * counts + 5))
    var_s = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    if s > 0:
        z = (s - 1) / np.sqrt(var_s)
    elif s < 0:
        z = (s + 1) / np.sqrt(var_s)
    else:
        z = 0.0
    p_val = float(2.0 * stats.norm.sf(abs(z)))
    tau = float(s / (0.5 * n * (n - 1)))
    return {"mk_S": int(s), "mk_tau": tau, "mk_z": float(z), "mk_p_value": p_val, "sens_slope_per_yr": sen_slope}


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=float)
    prev = 1.0
    for rank_idx in range(m - 1, -1, -1):
        i = order[rank_idx]
        val = min(prev, pvals[i] * m / (rank_idx + 1))
        adj[i] = val
        prev = val
    return adj.tolist()


def run_statistical_analysis():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    primary = pd.read_csv(PRIMARY_PATH).sort_values("year").reset_index(drop=True)
    extended = pd.read_csv(EXTENDED_PATH).sort_values("year").reset_index(drop=True)

    # 1. Trend Tests (OLS + Mann-Kendall)
    trend_vars = [
        ("rice_production_tonnes", primary, "Primary (1981-2024)"),
        ("rice_yield_tonnes_per_ha", primary, "Primary (1981-2024)"),
        ("rice_harvested_area_ha", primary, "Primary (1981-2024)"),
        ("annual_rainfall_mm", primary, "Primary (1981-2024)"),
        ("chirps_wet_season_mm", primary, "Primary (1981-2024)"),
        ("chirps_wet_season_share_pct", primary, "Primary (1981-2024)"),
        ("annual_mean_temperature_c", primary, "Primary (1981-2024)"),
        ("annual_max_temperature_c", primary, "Primary (1981-2024)"),
        ("annual_min_temperature_c", primary, "Primary (1981-2024)"),
        ("nasa_rel_humidity_pct", primary, "Primary (1981-2024)"),
        ("nasa_wet_mean_temp_c", primary, "Primary (1981-2024)"),
        ("nasa_solar_rad_mj_m2_day", extended, "Extended (1984-2024)"),
    ]
    trend_rows = []
    for var, df_src, scope in trend_vars:
        x = df_src["year"].to_numpy(dtype=float)
        y = df_src[var].to_numpy(dtype=float)
        ols = stats.linregress(x, y)
        mk = mann_kendall_test(y)
        trend_rows.append({
            "variable": var,
            "dataset_scope": scope,
            "n": len(y),
            "ols_slope_per_yr": float(ols.slope),
            "ols_r_squared": float(ols.rvalue ** 2),
            "ols_p_value": float(ols.pvalue),
            "ols_std_err": float(ols.stderr),
            **mk,
        })
    trend_df = pd.DataFrame(trend_rows)
    trend_df.to_csv(TAB_DIR / "trend_tests_results.csv", index=False)

    # 2. Correlation Analysis (Pearson & Spearman + BH FDR correction)
    corr_pairs = []
    climate_predictors = [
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
    for target in ["rice_yield_tonnes_per_ha", "rice_production_tonnes"]:
        for pred in climate_predictors:
            corr_pairs.append((target, pred, primary, "Primary (1981-2024)"))

    # Agricultural structural relationships
    corr_pairs.append(("rice_production_tonnes", "rice_harvested_area_ha", primary, "Primary (1981-2024)"))
    corr_pairs.append(("rice_production_tonnes", "rice_yield_tonnes_per_ha", primary, "Primary (1981-2024)"))
    corr_pairs.append(("rice_yield_tonnes_per_ha", "rice_harvested_area_ha", primary, "Primary (1981-2024)"))

    # Extended solar radiation
    corr_pairs.append(("rice_yield_tonnes_per_ha", "nasa_solar_rad_mj_m2_day", extended, "Extended (1984-2024)"))
    corr_pairs.append(("rice_production_tonnes", "nasa_solar_rad_mj_m2_day", extended, "Extended (1984-2024)"))

    # Lagged 1-year rainfall (1982-2024, n=43)
    lag_df = primary.copy()
    lag_df["annual_rainfall_mm_lag1"] = lag_df["annual_rainfall_mm"].shift(1)
    lag_df["chirps_wet_season_mm_lag1"] = lag_df["chirps_wet_season_mm"].shift(1)
    lag_clean = lag_df.dropna(subset=["annual_rainfall_mm_lag1"]).reset_index(drop=True)
    corr_pairs.append(("rice_yield_tonnes_per_ha", "annual_rainfall_mm_lag1", lag_clean, "Lagged Primary (1982-2024)"))
    corr_pairs.append(("rice_yield_tonnes_per_ha", "chirps_wet_season_mm_lag1", lag_clean, "Lagged Primary (1982-2024)"))

    corr_rows = []
    for target, pred, df_src, scope in corr_pairs:
        x = df_src[pred].to_numpy(dtype=float)
        y = df_src[target].to_numpy(dtype=float)
        pr, pp = stats.pearsonr(x, y)
        sr, sp = stats.spearmanr(x, y)
        corr_rows.append({
            "target": target,
            "predictor": pred,
            "dataset_scope": scope,
            "n": len(x),
            "pearson_r": float(pr),
            "pearson_p": float(pp),
            "spearman_rho": float(sr),
            "spearman_p": float(sp),
        })

    corr_df = pd.DataFrame(corr_rows)
    corr_df["pearson_fdr_p"] = benjamini_hochberg(corr_df["pearson_p"].tolist())
    corr_df["spearman_fdr_p"] = benjamini_hochberg(corr_df["spearman_p"].tolist())
    corr_df.to_csv(TAB_DIR / "correlation_analysis_results.csv", index=False)

    # Full correlation matrix for heatmap
    heat_cols = [
        "rice_production_tonnes",
        "rice_yield_tonnes_per_ha",
        "rice_harvested_area_ha",
        "annual_rainfall_mm",
        "chirps_wet_season_mm",
        "annual_mean_temperature_c",
        "annual_max_temperature_c",
        "annual_min_temperature_c",
        "nasa_rel_humidity_pct",
    ]
    primary[heat_cols].corr(method="pearson").to_csv(TAB_DIR / "correlation_matrix_primary.csv")
    print(f"Statistical analysis complete: {len(trend_df)} trend tests, {len(corr_df)} correlation pairs.")


if __name__ == "__main__":
    run_statistical_analysis()
