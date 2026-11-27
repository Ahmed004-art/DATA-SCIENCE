# MILESTONE 2: VERIFIED DATA ACQUISITION, CLEANING & PREPARATION REPORT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Module:** COMP211 – Data Science Fundamentals (Final Project)  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Date:** 2026-11-26  
**Prepared By:** Senior Data Engineering & Research Assistant  
**For:** Lead Engineer  

---

## 1. Executive Summary

Milestone 2 has been executed in full accordance with the Milestone 1 Conditional Go approval. All three approved primary data sources (**FAOSTAT QCL**, **NASA POWER**, and **CHIRPS v3.0**) plus the official **geoBoundaries Sierra Leone ADM0** country boundary have been programmatically acquired, preserved untouched in `data/raw/`, cleaned, spatially/temporally aligned, integrated into `data/processed/sierra_leone_rice_climate_1981_2024.csv` (**44 rows × 38 columns**, 1981–2024), and verified via automated `pytest` checks (**6/6 passed**).

---

## 2. Project Structure & Reproducibility

All artifacts are organized under `data-science-project/`:
- `data/raw/` — Untouched source files (`faostat_Production_Crops_Livestock_E_Africa.zip`, `nasa_power/*.csv`, `chirps/chirps-v3.0.*.tif`, `sierra_leone_boundary.geojson`) and JSON metadata registers.
- `data/intermediate/` — Extracted Sierra Leone subsets (`faostat_sierra_leone_rice_wide.csv`, `faostat_sierra_leone_rice_long.csv`, `nasa_power_monthly_long.csv`, `nasa_power_annual_1981_2024.csv`, `chirps_sierra_leone_monthly_1981_2024.csv`, `chirps_sierra_leone_annual_1981_2024.csv`).
- `data/processed/sierra_leone_rice_climate_1981_2024.csv` — Final cleaned annual analytical dataset.
- `src/` — `acquire_faostat.py`, `acquire_nasa_power.py`, `acquire_chirps.py`, `clean_and_integrate.py`.
- `tests/test_validation.py` — Automated validation suite (`pytest`).
- `outputs/tables/` — `cleaning_log.csv`, `data_quality_summary.csv`.
- `outputs/figures/` — `missing_data_and_quality_comparison.png`, `chirps_vs_nasa_precipitation.png`, `rice_production_yield_1981_2024.png`.
- `docs/` — `DATA_DICTIONARY.md`, `DATA_SOURCE_REGISTER.md`, and this report.

---

## 3. Source-by-Source Acquisition & Verification

### 3.1 FAOSTAT QCL (`src/acquire_faostat.py`)
- **Source:** `Production_Crops_Livestock_E_Africa.zip` (`4,319,333` bytes, CC BY 4.0).
- **Extraction:** Filtered `14,750` Africa rows to `252` Sierra Leone rows, then extracted the `3` `Rice` rows (`Area harvested` in `ha`, `Yield` in `kg/ha`, `Production` in `t`).
- **Coverage:** Complete annual series from **1961 to 2024 (64 years, 0 missing values)**; aligned to **1981–2024 (44 years)** for climate integration.
- **Internal Consistency:** Verified `Production = Yield × Area harvested` across all 44 years; maximum relative discrepancy is **`0.0038%`** (maximum absolute difference `26.79 t` due to FAOSTAT yield rounding to `0.1 kg/ha`).

### 3.2 NASA POWER (`src/acquire_nasa_power.py`)
- **Source:** NASA POWER `AG` (Agroclimatology) `monthly/point` API (`1981–2025`) for 5 representative agricultural coordinates across Sierra Leone:
  - Central (Bo/Moyamba): `(8.46, -11.78)`
  - North-West (Kambia): `(9.12, -12.92)`
  - North (Makeni/Bombali): `(8.88, -12.05)`
  - East (Kenema): `(7.88, -11.19)`
  - South (Pujehun/Bonthe): `(7.35, -11.72)`
- **Explanation of the 270-Row Dataset:** Each raw point CSV contains **270 rows** because NASA POWER returns a wide-month table (`YEAR`, `JAN`–`DEC`, `ANN`) with **6 parameters × 45 years (1981–2025) = 270 rows**. It does **not** represent 45 complete years across all parameters: `ALLSKY_SFC_SW_DWN` (CERES SYN1deg solar irradiance) contains the missing-value sentinel **`-999`** for all months of **1981, 1982, and 1983** (39 sentinel cells per location), because CERES coverage begins in 1984.
- **Preservation & Aggregation:** All 16,200 monthly observations (5 points × 6 parameters × 45 years × 12 months) are preserved in `data/intermediate/nasa_power_monthly_long.csv` with `-999` converted to `NaN` (never fabricated). Annual and wet-season (May–November) indicators are aggregated across the 5 points for 1981–2024.

### 3.3 CHIRPS v3.0 (`src/acquire_chirps.py`)
- **Country Boundary & Masking:** Acquired official Sierra Leone ADM0 polygon from `geoBoundaries` (`sierra_leone_boundary.geojson`, CRS `EPSG:4326`).
- **Spatial Resolution & Aggregation:** Extracted **all 44 annual GeoTIFFs (`1981–2024`)** and **all 528 monthly GeoTIFFs (`1981-01` to `2024-12`)** at **`0.05° × 0.05°`** resolution (`EPSG:4326`), masking strictly to Sierra Leone's land boundary (**`2,393` valid pixels per slice**).
- **CHIRPS vs. NASA POWER Precipitation Comparison:**
  - CHIRPS v3.0 annual rainfall ranges from **`2,515.1 mm` to `3,252.6 mm`** (`86.5%–95.7%` occurring in May–November), consistent with Sierra Leone's humid tropical monsoon climate.
  - NASA POWER MERRA-2 `PRECTOTCORR` ranges from **`610.1 mm` to `4,634.0 mm`**, with near-zero correlation against CHIRPS (**$r = 0.0093$**, mean difference `401.3 mm`, single-year divergences up to `2,350.6 mm`).
  - **Decision:** Use **CHIRPS v3.0** as the primary rainfall source (`annual_rainfall_mm`, `chirps_wet_season_mm`) and retain NASA POWER for temperature, humidity, and solar radiation.

---

## 4. Data Cleaning & Quality Summary

Full step-by-step transformations are logged in `outputs/tables/cleaning_log.csv` and column-level metrics in `outputs/tables/data_quality_summary.csv`:
1. **Reshaping & Temporal Alignment:** Wide FAOSTAT (`Y1961`–`Y2024`) reshaped to tidy long format and aligned to `1981–2024` (`n = 44`).
2. **Missing-Value Handling:** `-999` sentinels converted to `NaN`. In the final `44 × 38` dataset, **37 of 38 columns have `0` missing values (`100%` complete)**; only `nasa_solar_rad_mj_m2_day` has **`3` missing values (`6.82%`)** for `1981–1983`, preserved honestly as `NaN`.
3. **Unit Standardization:** `rice_yield_kg_per_ha` standardized to `rice_yield_tonnes_per_ha` (`/ 1000`).
4. **Non-Destructive Outlier Flagging:** 1.5×IQR flags added (`outlier_flag_production_iqr`: 1 year, `outlier_flag_yield_iqr`: 2 years, `outlier_flag_chirps_rain_iqr`: 1 year, `outlier_flag_nasa_precip_iqr`: 1 year). Extreme values (e.g., 2021 production `1,978,905.17 t`) are **preserved**, not deleted.
5. **Visualizations Generated:**
   - `outputs/figures/missing_data_and_quality_comparison.png`
   - `outputs/figures/chirps_vs_nasa_precipitation.png`
   - `outputs/figures/rice_production_yield_1981_2024.png`

---

## 5. Automated Validation Results (`pytest`)

All **6 automated tests** in `tests/test_validation.py` passed (`6 passed in 3.04s`):
- `test_year_coverage_and_no_duplicates`: Verified 44 unique years (1981–2024).
- `test_agricultural_values_valid`: Verified positive production/yield and non-negative area.
- `test_production_equals_yield_times_area`: Verified `< 0.05%` relative discrepancy across all years.
- `test_no_missing_sentinel_codes`: Verified zero unhandled `-999` sentinels in processed and monthly data.
- `test_chirps_annual_vs_monthly_sum_consistency`: Verified annual raster vs. 12-month sum within `< 15 mm`.
- `test_no_synthetic_observations`: Verified all FAOSTAT quality flags are authentic FAO codes (`A`, `E`, `I`, `X`).

---

## 6. Final Milestone 2 Decision & Sign-Off

1. **Recommendation:** **GO** — Proceed to Milestone 3 (Exploratory Data Analysis, Statistical Analysis & Modeling).
2. **Actual Validated Annual Observations:** **44 annual observations (`1981–2024`)** in `data/processed/sierra_leone_rice_climate_1981_2024.csv` (with `41` complete-case years `1984–2024` if solar radiation is included).
3. **Outstanding Data Issues:**
   - `microdata.statistics.sl` remains unreachable (sub-national district crop yields unavailable).
   - `nasa_solar_rad_mj_m2_day` is `NaN` for `1981–1983` (CERES satellite record begins 1984).
   - NASA POWER `PRECTOTCORR` diverges sharply from CHIRPS v3.0 ($r = 0.0093$) and should not be used as the primary rainfall predictor.
4. **Reproducibility Confirmation:** Running `acquire_faostat.py`, `acquire_nasa_power.py`, `acquire_chirps.py`, `clean_and_integrate.py`, and `pytest tests/test_validation.py -v` reproduces the cleaned dataset and passes all validation checks from raw sources.

**STOPPING HERE.** Awaiting Lead Engineer approval before beginning Milestone 3.
