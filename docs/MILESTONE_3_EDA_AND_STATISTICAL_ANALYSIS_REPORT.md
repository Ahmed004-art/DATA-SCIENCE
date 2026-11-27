# MILESTONE 3: EXPLORATORY DATA ANALYSIS & STATISTICAL INVESTIGATION REPORT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Research Period:** 1981–2024  
**Date:** 2026-11-26  
**Prepared By:** Data Science Implementation Engineer  
**For:** Lead Engineer  

---

## 1. Executive Summary

Rigorous exploratory data analysis (EDA) and statistical hypothesis testing were conducted on the validated **Primary dataset** (`data/processed/sierra_leone_rice_climate_primary_1981_2024.csv`, $n = 44$ years, `0` missing values) and **Extended dataset** (`data/processed/sierra_leone_rice_climate_extended_1984_2024.csv`, $n = 41$ years, `0` missing values, used exclusively for solar radiation).

**Key Findings:**
1. **Production Growth Driven by Land Expansion, Not Yield:** Sierra Leone's rice production rose from `500,000 t` (1981) to `1,390,800 t` (2024), with a statistically significant upward trend (`+23,275 t/yr`, OLS $p = 6.42 \times 10^{-10}$; Mann-Kendall $p = 2.97 \times 10^{-6}$). Exact Shapley-Sun decomposition proves that **`87.65%` (`+780,758 t`)** of net 1981–2024 production growth came from **harvested area expansion**, whereas **yield improvement contributed only `12.35%` (`+110,016 t`)**.
2. **Climate Trends:** CHIRPS v3.0 national rainfall averaged `2,930.3 mm/yr` (`92.4%` in May–November) with **no significant long-term trend** ($p = 0.951$). By contrast, NASA POWER surface air temperature (`T2M`) exhibited a **statistically significant warming trend** of **`+0.0264 °C/yr` (`+0.26 °C/decade`)** ($p = 2.11 \times 10^{-4}$; Mann-Kendall $p = 4.58 \times 10^{-5}$).
3. **Weak Bivariate Climate–Yield Correlations:** At national annual resolution ($n = 44$), **no climate variable shows a statistically significant bivariate correlation with rice yield** after Benjamini-Hochberg FDR correction (e.g., wet-season rainfall $r = 0.034, p = 0.826$; mean temperature $r = -0.034, p = 0.824$; wet-season relative humidity $r = 0.230, p = 0.134$). An apparent correlation between *total production* and *temperature* ($\rho = 0.448$, FDR $p = 0.020$) reflects **shared time-trend confounding** (post-war area expansion coinciding with global warming), not a causal climate effect.

---

## 2. Phase A & B — Dataset Understanding & Descriptive Statistics

- **Primary Scope ($n = 44$, 1981–2024):** Used for all agricultural, rainfall, temperature, and humidity analyses.
- **Extended Scope ($n = 41$, 1984–2024):** Used solely for `nasa_solar_rad_mj_m2_day` (`ALLSKY_SFC_SW_DWN`).
- **Algebraic Dependence Note:** `rice_production_tonnes ≈ rice_yield_tonnes_per_ha × rice_harvested_area_ha`; these three indicators are treated as algebraically linked components rather than independent variables.

### Summary Table (Primary Dataset, 1981–2024, $n = 44$)
| Variable | Mean | Median | SD | Min | Max | IQR | CV (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `rice_production_tonnes` (t) | 722,627.2 | 524,244.5 | 385,590.1 | 199,134.0 | 1,978,905.2 | 510,707.5 | 53.36 |
| `rice_yield_tonnes_per_ha` (t/ha) | 1.382 | 1.306 | 0.293 | 0.786 | 2.110 | 0.336 | 21.20 |
| `rice_harvested_area_ha` (ha) | 510,993.2 | 426,178.0 | 222,241.3 | 183,214.0 | 1,169,418.0 | 302,330.0 | 43.49 |
| `annual_rainfall_mm` (mm) | 2,930.3 | 2,966.0 | 177.3 | 2,515.1 | 3,252.6 | 199.7 | 6.05 |
| `chirps_wet_season_mm` (mm) | 2,708.5 | 2,744.4 | 172.5 | 2,353.5 | 2,998.4 | 227.5 | 6.37 |
| `annual_mean_temperature_c` (°C) | 26.02 | 25.94 | 0.64 | 25.04 | 27.69 | 0.80 | 2.45 |
| `annual_max_temperature_c` (°C) | 38.16 | 38.09 | 1.16 | 35.91 | 40.92 | 1.34 | 3.04 |
| `annual_min_temperature_c` (°C) | 15.37 | 14.96 | 1.48 | 12.93 | 19.72 | 2.03 | 9.60 |
| `nasa_rel_humidity_pct` (%) | 79.92 | 81.21 | 3.18 | 69.78 | 83.67 | 2.98 | 3.98 |

*(Full table with skewness/kurtosis in `outputs/tables/descriptive_statistics_primary.csv`; Extended solar radiation $n=41$: mean `17.56`, SD `0.29`, range `16.93–18.15 MJ/m²/day` in `descriptive_statistics_extended.csv`.)*

---

## 3. Phase C & D — Time-Series Trends & Production Decomposition

### 3.1 Trend Test Results (`outputs/tables/trend_tests_results.csv`)
| Variable | $n$ | OLS Slope / yr | OLS $R^2$ | OLS $p$-value | Mann-Kendall $\tau$ | MK $p$-value | Sen's Slope / yr |
|---|---:|---:|---:|---:|---:|---:|---:|
| `rice_production_tonnes` | 44 | +23,275.2 | 0.601 | $6.42 \times 10^{-10}$ | +0.489 | $2.97 \times 10^{-6}$ | +20,976.5 |
| `rice_harvested_area_ha` | 44 | +13,503.0 | 0.609 | $4.19 \times 10^{-10}$ | +0.548 | $1.70 \times 10^{-7}$ | +12,330.7 |
| `rice_yield_tonnes_per_ha` | 44 | +0.0084 | 0.136 | 0.0137 | +0.209 | 0.0463 | +0.0059 |
| `annual_rainfall_mm` | 44 | -0.132 | 0.0001 | 0.9507 | -0.011 | 0.9275 | -0.263 |
| `chirps_wet_season_mm` | 44 | -0.144 | 0.0001 | 0.9448 | +0.049 | 0.6490 | +0.906 |
| `annual_mean_temperature_c` | 44 | +0.0264 | 0.282 | $2.11 \times 10^{-4}$ | +0.427 | $4.58 \times 10^{-5}$ | +0.0253 |
| `nasa_wet_mean_temp_c` | 44 | +0.0229 | 0.357 | $1.87 \times 10^{-5}$ | +0.461 | $1.08 \times 10^{-5}$ | +0.0222 |
| `nasa_solar_rad_mj_m2_day` | 41 | -0.0116 | 0.251 | 0.00085 | -0.361 | 0.00092 | -0.0119 |

*Caveat:* Standard OLS and Mann-Kendall $p$-values assume serially independent residuals; positive autocorrelation in agricultural time series (civil war shock and post-war recovery) inflates significance, so trend $p$-values should be interpreted as descriptive of monotonic drift rather than independent random shocks.

### 3.2 Exact Decomposition of Production Changes (`outputs/tables/production_decomposition_periods.csv`)
| Period | $\Delta$ Production (t) | Area Contribution (t) | Yield Contribution (t) | Area Share (%) | Yield Share (%) |
|---|---:|---:|---:|---:|---:|
| **1981–2000** (Pre-war & Civil War) | -300,866.0 | -253,303.6 | -47,561.1 | **84.19%** | 15.81% |
| **2000–2024** (Post-war Recovery & Expansion) | +1,191,666.0 | +1,003,354.5 | +188,284.4 | **84.20%** | 15.80% |
| **1981–2024** (Full Research Period) | +890,800.0 | +780,757.7 | +110,016.5 | **87.65%** | 12.35% |

---

## 4. Phase E & F — Climate Analysis & Statistical Relationships

Full results across 27 tested pairs (with Benjamini-Hochberg FDR correction) are in `outputs/tables/correlation_analysis_results.csv`:
- **Yield vs. Climate (`1981–2024`, $n=44$):**
  - `annual_rainfall_mm`: $r = 0.053$ ($p = 0.731$, FDR $p = 0.951$); $\rho = 0.113$ ($p = 0.464$).
  - `chirps_wet_season_mm`: $r = 0.034$ ($p = 0.826$); $\rho = 0.082$ ($p = 0.597$).
  - `annual_mean_temperature_c`: $r = -0.034$ ($p = 0.824$); $\rho = 0.056$ ($p = 0.720$).
  - `nasa_wet_max_temp_c`: $r = -0.170$ ($p = 0.270$); $\rho = -0.017$ ($p = 0.911$).
  - `nasa_wet_rel_humidity_pct`: $r = 0.230$ ($p = 0.134$, FDR $p = 0.515$); $\rho = 0.128$ ($p = 0.408$).
  - **Lagged 1-year rainfall ($n=43$):** `annual_rainfall_mm_lag1` ($r = -0.019, p = 0.901$); `chirps_wet_season_mm_lag1` ($r = -0.092, p = 0.558$).
  - **Solar radiation (Extended $n=41$):** `nasa_solar_rad_mj_m2_day` ($r = -0.012, p = 0.938$).
- **Production vs. Agricultural Components ($n=44$):**
  - `rice_harvested_area_ha`: $r = 0.846$ ($p = 4.66 \times 10^{-13}$), $\rho = 0.906$ ($p = 3.05 \times 10^{-17}$).
  - `rice_yield_tonnes_per_ha`: $r = 0.704$ ($p = 9.98 \times 10^{-8}$), $\rho = 0.658$ ($p = 1.20 \times 10^{-6}$).

---

## 5. Phase G — Outlier & Anomaly Investigation

`outputs/tables/outlier_anomaly_investigation.csv` documents **13 flagged observations** (1.5×IQR or $|z| > 2.0$), all **retained without modification**:
- **Agricultural Extremes:** `2018` (`area = 1,169,418 ha`, $z=+2.96$; `yield = 0.786 t/ha`, $z=-2.04$, Official `A`); `2021` (`production = 1,978,905 t`, $z=+3.26$; `yield = 2.095 t/ha`, $z=+2.43$, Official `A`); `2022` (`yield = 2.110 t/ha`, $z=+2.48$, Estimated `E`); `2024` (`area = 987,345 ha`, $z=+2.14$, Estimated `E`).
- **Climate Extremes:** Dry rainfall years `1991` (`2,515.1 mm`, $z=-2.34$) and `2024` (`2,539.0 mm`, $z=-2.21$); warm years `2002` (`T2M = 27.57 °C`, $z=+2.41$), `2003` (`T2M = 27.69 °C`, $z=+2.60$; `T2M_MAX = 40.92 °C`, $z=+2.37$), and `2006` (`T2M_MAX = 40.87 °C`, $z=+2.33$).

---

## 6. Phase H — Visualizations Produced (`outputs/figures/`)

1. `fig01_rice_production_trend.png`
2. `fig02_rice_yield_trend.png`
3. `fig03_harvested_area_trend.png`
4. `fig04_production_vs_yield_comparison.png`
5. `fig05_annual_and_wet_rainfall_trend.png`
6. `fig06_temperature_trends.png`
7. `fig07_yield_vs_rainfall_scatter.png`
8. `fig08_yield_vs_temperature_scatter.png`
9. `fig09_correlation_heatmap.png`
10. `fig10_distributions_box_hist.png`
11. `fig11_annual_production_growth_and_decomposition.png`
12. `fig12_chirps_monthly_climatology.png`

---

## 7. Phase I — Evidence-Based Answers to Research Questions

- **RQ1 (Rice Production 1981–2024):** Answerable. Production declined sharply during the 1991–2002 civil war (trough `199,134 t` in 2000) and expanded strongly post-war to `1,390,800 t` in 2024 (peak `1,978,905 t` in 2021), with a significant long-term upward trend (`+23,275 t/yr`, $p = 6.42 \times 10^{-10}$).
- **RQ2 (Yield vs. Area Contributions):** Answerable. Land expansion (`87.65%` of net 1981–2024 growth) dominated over yield improvement (`12.35%`). Productivity (`t/ha`) grew slowly (`+0.0084 t/ha/yr`, $p = 0.0137$) and fell back to `1.409 t/ha` in 2024.
- **RQ3 (Rainfall & Temperature Patterns):** Answerable at national/5-point scale. Rainfall is stable in its long-term mean (`~2,930 mm/yr`, no trend, $p = 0.951$) and strongly seasonal (`92.4%` May–Nov). Surface temperature warmed significantly (`+0.26 °C/decade`, $p = 2.11 \times 10^{-4}$). National averages mask regional agro-ecological differences.
- **RQ4 (Climate–Yield Statistical Relationships):** Answerable with important null findings. No bivariate national climate indicator significantly correlates with annual rice yield ($p > 0.13$ before FDR, $p > 0.51$ after FDR).
- **RQ5 (Strongest Associations with Rice Productivity):** Total production is structurally driven by harvested area ($r = 0.846$) and yield ($r = 0.704$). Rice yield itself is weakly correlated with harvested area ($\rho = 0.330$, non-significant after FDR) and shows no significant bivariate linear/monotonic link to national climate aggregates—indicating that non-climatic factors (conflict, seed/fertilizer access, mechanization, upland vs. mangrove/boliland ecology) and sub-national weather timing likely play larger roles than national annual climate averages.

---

## 8. Quality Control & Next Steps

- All scripts (`exploratory_analysis.py`, `statistical_analysis.py`, `visualization.py`) and 5 notebooks (`01`–`05`) executed cleanly.
- All **8 automated `pytest` checks** in `tests/test_validation.py` passed (`8 passed in 3.26s`).
- **Outstanding Limitations:** Small sample size ($n = 44$), lack of district-level rice yields (`microdata.statistics.sl` offline), and inability of national annual climate aggregates to capture localized dry spells or flood timing.

**STOPPED AFTER MILESTONE 3.** Awaiting Lead Engineer approval before proceeding to Milestone 4 (Machine Learning & Dashboard Development).
