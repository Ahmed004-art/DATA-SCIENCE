# MILESTONE 2.1: INDEPENDENT DATA QUALITY AND SCIENTIFIC VALIDATION AUDIT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Audit Date:** 2026-11-26  
**Prepared By:** Senior Data Engineering & Research Assistant  
**For:** Lead Engineer  

---

## 1. Dataset Integrity Assessment (`sierra_leone_rice_climate_1981_2024.csv`)

Independent inspection of `data/processed/sierra_leone_rice_climate_1981_2024.csv` via `src/audit_milestone_2_1.py` and `outputs/tables/data_quality_summary.csv` confirms:
- **Exact Dimensions:** **44 rows × 38 columns** (`1981–2024`, 1 row per calendar year).
- **Duplicates:** `0` duplicate years; `0` duplicate rows.
- **Missing Values:** `0` missing values in 37 of 38 columns; **`3` missing values (`6.82%`)** in `nasa_solar_rad_mj_m2_day` for years `1981, 1982, 1983`.
- **Complete-Case Counts:**
  - All 38 columns: **41 rows** (`1984–2024`).
  - Essential Primary features (17 columns, excluding solar radiation): **44 rows** (`1981–2024`).
  - Extended features (25 columns, including solar radiation): **41 rows** (`1984–2024`).
- **Variables Redundant, Derived, or Unsuitable for Modeling:**
  - *Constant identifiers / metadata:* `area` (`Sierra Leone`), `item` (`Rice`), `chirps_valid_pixels` (`2393`).
  - *Algebraically redundant / target-leaking:* `rice_yield_kg_per_ha` (duplicate of `rice_yield_tonnes_per_ha × 1000`), `calc_production_tonnes`, `prod_yield_area_abs_diff_t`, `prod_yield_area_rel_diff_pct`. Note also that `rice_production_tonnes`, `rice_harvested_area_ha`, and `rice_yield_tonnes_per_ha` are algebraically coupled (`Production ≈ Yield × Area`).
  - *Redundant / discredited rainfall diagnostics:* `chirps_monthly_sum_mm` (near-identical to `annual_rainfall_mm`), `nasa_precip_mm_day`, `nasa_precip_annual_mm`, `nasa_precip_wet_mm`, `precip_diff_chirps_minus_nasa_mm` (excluded from modeling due to MERRA-2 rainfall divergence; see Section 5).
  - *Boolean diagnostic flags:* `outlier_flag_*_iqr` (audit indicators only).

*(All 38 column definitions, types, units, and min/max ranges are documented in `docs/DATA_DICTIONARY.md` and `outputs/tables/data_quality_summary.csv`.)*

---

## 2. FAOSTAT Verification

- **Historical Coverage:** `data/intermediate/faostat_sierra_leone_rice_long.csv` contains **64 continuous annual rows (`1961–2024`)**, `0` missing years.
- **Units & Ranges (`1981–2024`):**
  - `rice_production_tonnes` (`t`): `199,134.00` to `1,978,905.17 t`.
  - `rice_harvested_area_ha` (`ha`): `183,214.00` to `1,169,418.00 ha`.
  - `rice_yield_kg_per_ha` (`kg/ha`): `785.60` to `2,109.80 kg/ha` (`0.7856` to `2.1098 t/ha`).
- **Algebraic Consistency (`Production = Yield × Harvested Area`):**
  - Across `1961–2024`: max absolute difference = **`26.7864 t`**, max relative difference = **`0.00405%`**.
  - Across `1981–2024`: max relative difference = **`0.00382%`**.
  - **Explanation:** FAOSTAT reports `Yield` rounded to `0.1 kg/ha` (`0.0001 t/ha`); multiplying rounded yield by `~600,000–900,000 ha` accounts for the `≤ 26.8 t` (`≤ 0.004%`) rounding difference.
- **Independence Warning:** The three FAOSTAT metrics are **not independent observations** (`Production` is the product of `Area harvested` and `Yield`). Modeling `Yield` must never include `Production` or `calc_production_tonnes` as predictors.

---

## 3. CHIRPS v3.0 Verification

- **Downloaded Raw Files:** `data/raw/chirps/` contains **44 annual Africa GeoTIFFs** (`chirps-v3.0.1981.tif` through `chirps-v3.0.2024.tif`).
- **Monthly Extraction:** All **528 monthly records (`1981-01` to `2024-12`)** in `data/intermediate/chirps_sierra_leone_monthly_1981_2024.csv` were extracted directly from UCSB's `CHIRPS/v3.0/monthly/africa/tifs/` archive via `rasterio.io.MemoryFile` (`0` missing rows, `528` unique `(year, month)` pairs).
- **Mask, CRS & NoData Verification:** Official `geoBoundaries` SLE ADM0 polygon (`EPSG:4326`) masks the `0.05° × 0.05°` grid to **`2,393` valid pixels per slice**, excluding NoData (`-9999.0`) and negative values.
- **Reproducible Single-Month Check (`2020-08`):** Independently downloading `chirps-v3.0.2020.08.tif` and masking to Sierra Leone yielded **`2,393` pixels** with mean **`413.038910 mm`**, matching the stored CSV value (`413.038910 mm`) to **`0.00000000 mm`**.
- **Temporal Aggregation:** `annual_rainfall_mm` (from annual GeoTIFFs) and `chirps_monthly_sum_mm` (sum of 12 monthly GeoTIFF means) agree within `< 15 mm` across all 44 years.

---

## 4. NASA POWER Verification

- **270-Row Structure:** Each raw file in `data/raw/nasa_power/` has `270` rows = **6 parameters × 45 years (`1981–2025`)** in wide-month format (`JAN`–`DEC`, `ANN`). Across 5 Sierra Leone coordinates, this yields **`16,200` monthly observations** (`5 × 6 × 45 × 12`).
- **Missing-Value Handling:** Raw `-999` sentinels appear **`180` times** in monthly long format (`5 regions × 3 years [1981–1983] × 12 months`) exclusively in `ALLSKY_SFC_SW_DWN` (CERES SYN1deg starts in 1984). All `-999` values are converted to `NaN`.
- **Important Audit Finding on `ANN` Aggregation:**
  - `T2M` `ANN` (`25.04–27.69 °C`) is the annual mean of monthly temperatures.
  - However, NASA POWER's `ANN` column for `T2M_MAX` (`35.91–40.92 °C`) and `T2M_MIN` (`12.93–19.72 °C`) represents the **annual extreme maximum and minimum**, whereas the mean of the 12 monthly `T2M_MAX` values is `31.50–36.67 °C`, and `nasa_wet_max_temp_c` (`29.68–34.73 °C`) is the May–November monthly max mean. Both are valid physical definitions and are now explicitly documented.

---

## 5. Rainfall Disagreement Investigation (CHIRPS v3.0 vs. NASA POWER)

Under identical year alignment (`1981–2024`, `n = 44`), identical units (`mm`), and zero missing values:
- **Annual Total Rainfall (`n = 44`):**
  - Pearson $r = \mathbf{0.0093}$, Spearman $\rho = \mathbf{0.0075}$
  - Mean Absolute Difference (`MAD`) = **`788.07 mm`**
  - Root Mean Squared Difference (`RMSD`) = **`1,062.37 mm`**
- **Wet Season May–November (`n = 44`):**
  - Pearson $r = \mathbf{0.1292}$, Spearman $\rho = \mathbf{0.1290}$
  - `MAD` = **`746.27 mm`**, `RMSD` = **`991.90 mm`**
- **Visualization:** `outputs/figures/rainfall_disagreement_audit.png`.
- **Scientific Explanation:** CHIRPS v3.0 blends `0.05°` (~5 km) thermal-infrared satellite imagery with in-situ rain gauge stations, yielding realistic Sierra Leone totals (`2,515–3,253 mm/yr`). NASA POWER `PRECTOTCORR` comes from coarse `0.5° × 0.625°` MERRA-2 atmospheric reanalysis sampled at 5 points; reanalysis convective parameterization struggles in coastal West African monsoon regimes, producing implausible dry/wet swings (`610 mm` in 2002 to `4,634 mm` in 2021). **CHIRPS v3.0 is retained as the authoritative rainfall source.**

---

## 6. Missing-Data Policy & Revised Dataset Specifications

Per the non-fabrication policy, missing `ALLSKY_SFC_SW_DWN` values for `1981–1983` are **not** imputed. Two clean, zero-missingness analytical datasets are now provided:
1. **Primary Dataset:** `data/processed/sierra_leone_rice_climate_primary_1981_2024.csv`
   - **Coverage:** **44 rows × 17 columns (`1981–2024`, `0` missing values)**.
   - **Contents:** `year`, FAOSTAT rice metrics & flags, CHIRPS v3.0 annual & wet-season rainfall, NASA POWER temperature (`T2M`, `T2M_MAX`, `T2M_MIN`) & relative humidity (`RH2M`) annual and wet-season indicators.
2. **Extended Dataset:** `data/processed/sierra_leone_rice_climate_extended_1984_2024.csv`
   - **Coverage:** **41 rows × 25 columns (`1984–2024`, `0` missing values)**.
   - **Contents:** All Primary columns plus `nasa_solar_rad_mj_m2_day`, CHIRPS spatial dispersion metrics, and IQR outlier flags.

---

## 7. Automated Test Results (`pytest`)

`pytest tests/test_validation.py -v` executed all **8 tests** and passed (**`8 passed in 5.50s`**):
- `test_annual_coverage_and_uniqueness` — Verified 44 unique years (1981–2024) in Primary/Full and 41 unique years (1984–2024) in Extended.
- `test_source_traceability` — Verified all raw archives, 44 CHIRPS GeoTIFFs, boundary GeoJSON, and metadata JSONs exist.
- `test_agricultural_values_and_units` — Verified valid physical bounds for production, area, and yield (`0.1–10 t/ha`).
- `test_climate_units_and_no_impossible_values` — Verified physical bounds for rainfall, temperature, humidity, and solar radiation.
- `test_missing_value_policy` — Verified `0` missing values in Primary & Extended, `3` expected `NaN`s in `nasa_solar_rad_mj_m2_day`, `0` unhandled `-999` sentinels, and unique monthly keys.
- `test_production_equals_yield_times_area` — Verified `< 0.05%` relative discrepancy across all 44 years.
- `test_chirps_monthly_completeness_and_aggregation` — Verified `528` unique monthly CHIRPS rows, `2,393` pixels/slice, and `< 15 mm` annual-vs-monthly-sum agreement.
- `test_no_synthetic_observations` — Verified authentic FAOSTAT quality flags (`A`, `E`, `I`, `X`).

---

## 8. Outstanding Limitations

1. **Small Sample Size:** $n = 44$ (Primary) / $n = 41$ (Extended) national annual rows.
2. **No Sub-National Yields:** `microdata.statistics.sl` remains unreachable.
3. **NASA POWER Rainfall Unreliable:** `PRECTOTCORR` should not be used for modeling due to $r = 0.0093$ divergence from CHIRPS v3.0.
4. **FAOSTAT Estimated Values & Structural Breaks:** `Yield` includes estimated (`E`) years and sharp 2021–2024 shifts; non-climatic shocks (1991–2002 civil war, 2014–2016 Ebola) are unmeasured.

---

## 9. Final Recommendation

**GO TO MILESTONE 3** — Use `sierra_leone_rice_climate_primary_1981_2024.csv` (`n = 44`) as the primary modeling & EDA dataset and `sierra_leone_rice_climate_extended_1984_2024.csv` (`n = 41`) for sensitivity analysis with solar radiation.

**STOPPED.** Awaiting Lead Engineer approval before beginning Milestone 3.
