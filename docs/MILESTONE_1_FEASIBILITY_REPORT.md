# MILESTONE 1: DATA SCIENCE PROJECT RESEARCH & FEASIBILITY AUDIT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Course / Module:** COMP211 – Data Science Fundamentals (Final Project, 25% / 100 Marks)  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Audit Date:** 2026-11-26  
**Prepared By:** Senior Data Engineering & Research Assistant  
**For:** Lead Engineer  

---

## 1. Executive Summary

This audit evaluates the data availability, data quality, statistical and machine learning feasibility, and technical architecture for the proposed university Data Science project investigating rice production, agricultural productivity, and climate variability in Sierra Leone.

Direct programmatic verification of the four proposed data sources was conducted on 2026-11-26:
- **FAOSTAT (QCL Domain):** **Available and downloadable** via official bulk archive (`4,319,333` bytes). Contains complete annual national rice records (`Area harvested`, `Yield`, `Production`) for Sierra Leone from **1961 to 2024 (64 years, 0 missing values)**. Note that the REST API (`fenixservices.fao.org`) returned `HTTP 521` during testing, making the bulk CSV archive the reliable ingestion path.
- **NASA POWER:** **Available and downloadable** via REST API (`monthly` and `daily` endpoints returned `HTTP 200`). Provides gridded meteorological and agroclimatological variables (`T2M`, `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, `RH2M`, `ALLSKY_SFC_SW_DWN`) from **1981 to 2025 (45 years)**.
- **CHIRPS (v3.0):** **Available and downloadable** via UCSB Climate Hazards Center HTTP archive (`CHIRPS/v3.0/`). Provides high-resolution (`0.05° × 0.05°`) gridded rainfall rasters (`GeoTIFF`, `NetCDF`, `BIL`) from **1981 to 2025**. Note that legacy `CHIRPS-2.0` paths tested returned `HTTP 404`, whereas `CHIRPS/v3.0/` is active and verified (sample annual Africa GeoTIFF `chirps-v3.0.2025.tif`, `5,916,532` bytes).
- **Statistics Sierra Leone (`microdata.statistics.sl`):** **Currently unreachable (connection timeout)**. While the main agency site (`www.statistics.sl`) is online and the FAO Food and Agriculture Microdata (FAM) catalog indexes the *Sierra Leone Annual Agricultural Survey* (2023 and 2024), those catalog entries are remote links pointing back to `microdata.statistics.sl`, which timed out (`WinError 10060`).

**Recommendation:** **CONDITIONAL GO.** The project is feasible and satisfies all 15 COMP211 university requirements using **FAOSTAT QCL + CHIRPS v3.0 + NASA POWER**, *provided* the Lead Engineer approves scoping the primary quantitative and ML analysis to **national-level annual/seasonal data (1981–2024, $n = 44$ years)** and adopting small-sample, time-series-aware modeling rather than complex black-box models.

---

## 2. Project Feasibility Assessment

| Dimension | Feasibility | Verified Basis |
|---|---|---|
| **Historical Rice Production & Yield Analysis** | **High** | FAOSTAT QCL provides 64 continuous annual observations (1961–2024) for Sierra Leone `Rice` (`Area harvested`, `Yield`, `Production`). |
| **Rainfall & Temperature Analysis** | **High** | CHIRPS v3.0 (`0.05°`) and NASA POWER (`0.5° × 0.625°`) provide continuous daily/monthly climate records from 1981 to 2025. |
| **Climate–Production Statistical Relationships** | **Moderate** | 44 overlapping years (1981–2024) support correlation, trend, anomaly, and seasonal-aggregation analysis, though national aggregation masks regional differences. |
| **Defensible Machine Learning Experiment** | **Conditional** | $n = 44$ annual rows is small; defensible only with parsimonious models (Ridge/Lasso, constrained Random Forest), strict Time-Series CV, and honest error reporting. |
| **Sub-National / District-Level Yield Analysis** | **Blocked (Currently)** | Requires `microdata.statistics.sl` (SLAAS 2023/2024), which is currently unreachable due to server timeout. |
| **COMP211 Rubric Alignment (100 Marks)** | **High** | Supports all 15 required sections, with rich real-world cleaning challenges (missing solar irradiance 1981–1983, `-999` sentinels, wide-to-long reshaping, FAOSTAT flag auditing, multi-source spatial/temporal joins) well suited for the **15-mark Data Cleaning & Preparation** criterion. |

---

## 3. Dataset Source Inventory

| Source | Dataset / Endpoint | Verified Access Status | Years Covered | Key Variables | Geographic Coverage | File Formats | License & Attribution | Original URL |
|---|---|---|---|---|---|---|---|---|
| **FAOSTAT** | Production: Crops and Livestock Products (`QCL`) – Africa Bulk Zip | **Downloadable** (`HTTP 200`, `4.32 MB`; REST API `HTTP 521`) | 1961–2024 (64 years) | `Area harvested` (ha), `Yield` (kg/ha), `Production` (t), plus quality flags (`A`, `E`, `I`, `X`, `M`) across crops/livestock | National (Sierra Leone, Area Code `197` / M49) | CSV inside ZIP | **CC BY 4.0** (Attribution to FAO / FAOSTAT required) | [FAOSTAT QCL](https://www.fao.org/faostat/en/#data/QCL) / [Africa Bulk ZIP](https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Africa.zip) |
| **Statistics Sierra Leone** | Microdata Catalog (SLAAS 2023/2024, SLIHS) | **Unreachable** (`microdata.statistics.sl` timed out; `www.statistics.sl` `HTTP 200`; FAO FAM remote links only) | 2023–2024 (indexed in FAO FAM) | Household agricultural production, land/inputs, rice cultivation (unverified directly due to timeout) | National & Sub-national (Sierra Leone) | Unverified (typically CSV/Stata/SPSS in NADA) | Stats SL Open Licence Agreement (attribution required) | [Stats SL Microdata](https://microdata.statistics.sl/) / [FAO FAM Catalog](https://microdata.fao.org/index.php/catalog/3136) |
| **CHIRPS (UCSB CHC)** | CHIRPS v3.0 (`monthly/`, `annual/`, `daily/`, `dekads/`, `pentads/`) | **Downloadable** (`HTTP 200` on `CHIRPS/v3.0/`; `CHIRPS-2.0` test path `HTTP 404`) | 1981–2025 (45 years) | Gridded precipitation estimates (mm) | Quasi-global (`60°N–60°S`), Africa subset at `0.05° × 0.05°` (~5 km) | GeoTIFF, NetCDF, BIL, PNG | **Public Domain** (Cite Funk et al. / CHC UCSB) | [CHIRPS Portal](https://www.chc.ucsb.edu/data/chirps) / [CHIRPS v3.0 Archive](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/) |
| **NASA POWER** | Agroclimatology (`AG`) Temporal API (`monthly/point`, `daily/point`) | **Downloadable** (`HTTP 200`, `24.5 KB` monthly CSV) | 1981–2025 (45 years) | `T2M`, `T2M_MAX`, `T2M_MIN` (°C), `PRECTOTCORR` (mm/day), `RH2M` (%), `ALLSKY_SFC_SW_DWN` (MJ/m²/day) | Point / Grid (`0.5° × 0.625°` MERRA-2; `1.0°` CERES) | CSV, JSON, NetCDF, ASCII | **Public Domain / Open Access** (Acknowledge NASA POWER) | [NASA POWER](https://power.larc.nasa.gov/) |

---

## 4. Dataset Inspection Results

### 4.1 FAOSTAT QCL (`Production_Crops_Livestock_E_Africa.zip`)
- **Archive Contents:** 6 CSV files (`Production_Crops_Livestock_E_Africa.csv`, `_NOFLAG.csv`, `AreaCodes.csv`, `Elements.csv`, `Flags.csv`, `ItemCodes.csv`).
- **Structure & Dimensions:** Wide format with **14,750 rows** for Africa and **252 rows** for `Sierra Leone`, across **201 columns** (9 metadata columns + `Y1961`–`Y2024` with value, flag `F`, and note `N` triplets).
- **Sierra Leone Rice Subset:**
  - Exact item name: `Rice` (**3 rows**: `Area harvested` in `ha`, `Yield` in `kg/ha`, `Production` in `t`).
  - **Missing Values:** `0` missing values across all 64 years (1961–2024) for `Rice` (compared to `18.58%` missing cells across all 252 Sierra Leone crop/livestock rows).
  - **Observed Ranges (1961–2024):**
    - `Area harvested`: `183,214.00` to `1,169,418.00 ha` (mean `458,352.64 ha`).
    - `Yield`: `785.60` to `2,109.80 kg/ha` (mean `1,372.15 kg/ha`).
    - `Production`: `199,134.00` to `1,978,905.17 t` (mean `641,983.97 t`).
  - **Recent 5-Year Values (2020–2024):**
    - Production (t): `1,049,795.00` (2020), `1,978,905.17` (2021), `1,397,000.00` (2022), `1,315,400.00` (2023), `1,390,800.00` (2024).
    - Yield (kg/ha): `1,736.90` (2020), `2,095.30` (2021), `2,109.80` (2022), `1,508.50` (2023), `1,408.60` (2024).
  - **Duplicates:** `0` duplicates on `(Area, Item, Element, Unit)`. Two poultry egg items have two rows for `Production` due to different units (`t` vs `1000 No`).
  - **Mathematical Consistency:** `|(Production * 1000 / Area harvested) - Yield|` max discrepancy across all 64 years is `0.0500 kg/ha` (rounding only).
  - **Quality Flags (1981–2024 Production):** `43` Official (`A`), `1` Estimated (`E`, year 2001). Across 1961–2024, `Area harvested` has `45 A`, `10 E`, `4 X`, `5 I`; `Yield` has `45 A`, `19 E`.

### 4.2 NASA POWER (`monthly/point` at `lat=8.46, lon=-11.78`)
- **Structure & Dimensions:** 14-line metadata header followed by **270 rows × 15 columns** (`PARAMETER`, `YEAR`, `JAN`–`DEC`, `ANN`), covering **1981–2025 (45 years × 6 parameters)**.
- **Missing Values:** Sentinel value `-999` appears **39 times** (3 full years × 13 columns): specifically `ALLSKY_SFC_SW_DWN` is completely missing (`-999`) for **1981, 1982, and 1983** (CERES SYN1deg coverage begins in 1984). All other 5 parameters have `0` missing values across 1981–2025.
- **Observed Annual (`ANN`) Ranges:**
  - `T2M`: `24.97` to `28.03 °C` (mean `26.16 °C`).
  - `T2M_MAX`: `37.16` to `42.72 °C` (mean `40.20 °C`).
  - `T2M_MIN`: `12.61` to `19.04 °C` (mean `14.98 °C`).
  - `RH2M`: `66.29` to `83.10 %` (mean `78.16 %`).
  - `PRECTOTCORR`: `1.36` to `12.34 mm/day` (mean `6.67 mm/day`).
  - `ALLSKY_SFC_SW_DWN` ($n=42$): `17.37` to `18.61 MJ/m²/day` (mean `18.03 MJ/m²/day`).
- **Anomaly Flagged:** `PRECTOTCORR` shows extreme interannual swings in MERRA-2 (e.g., `1.36 mm/day` in 2002 vs `12.34 mm/day` in 2021), which must be cross-validated against CHIRPS v3.0 station-blended rainfall.

### 4.3 CHIRPS v3.0 (`data.chc.ucsb.edu/products/CHIRPS/v3.0/`)
- **Structure:** Africa annual GeoTIFF directory (`annual/africa/tifs/`) contains **45 annual GeoTIFFs** (`chirps-v3.0.1981.tif` through `chirps-v3.0.2025.tif`). Monthly Africa data is available in `tifs/`, `bils/`, and `pngs/`.
- **Download Verification:** `chirps-v3.0.2025.tif` downloaded cleanly (`HTTP 200`, `5,916,532` bytes).
- **Processing Requirement:** Raster files require spatial clipping/zonal statistics over Sierra Leone's national/district polygons (e.g., using `rasterio` + `geopandas` or `xarray`) to produce tabular monthly/annual rainfall series.

### 4.4 Statistics Sierra Leone (`microdata.statistics.sl`)
- **Inspection Result:** Direct HTTP/HTTPS requests to `microdata.statistics.sl` timed out (`WinError 10060`). Therefore, row counts, variable schemas, missingness, and direct downloadability of SLAAS 2023/2024 microdata **could not be verified** and are excluded from the verified data pipeline unless access is restored.

---

## 5. Data Quality Assessment & Integration Feasibility

- **Temporal Alignment:** FAOSTAT (`1961–2024`) overlaps with CHIRPS v3.0 and NASA POWER (`1981–2025`) over **44 complete years (`1981–2024`)**. If `ALLSKY_SFC_SW_DWN` is included without imputation, the complete-case window narrows to **41 years (`1984–2024`)**.
- **Spatial Alignment:** FAOSTAT is national-level (`Sierra Leone`), whereas CHIRPS (`0.05°`) and NASA POWER (`0.5° × 0.625°`) are gridded. They can be reasonably combined by:
  1. Computing national area-weighted (or rice-belt-weighted) monthly/seasonal/annual climate aggregates from CHIRPS v3.0 and representative NASA POWER grid points (e.g., Northern, Eastern, Southern, Western regions).
  2. Reshaping FAOSTAT from wide (`Y1961`–`Y2024`) to tidy long format (`year`, `area_harvested_ha`, `yield_kg_ha`, `production_t`, `flag`).
  3. Joining on `year` (`1981–2024`).
- **Key Data Cleaning Tasks (15-Mark Rubric):**
  - Wide-to-long transformation of FAOSTAT QCL; filtering `NOFLAG` vs preserving quality flags (`A`, `E`, `I`, `X`) for sensitivity checks.
  - Parsing NASA POWER 14-line headers and converting `-999` sentinel values to `NaN` (`ALLSKY_SFC_SW_DWN` 1981–1983).
  - Cross-validating NASA POWER `PRECTOTCORR` anomalies (e.g., 2002, 2003) against CHIRPS v3.0 rainfall.
  - Investigating structural breaks/outliers in FAOSTAT Rice (e.g., 2021 production spike to `1.98M t` and 2023–2024 yield drop to `1,408.6 kg/ha`).

---

## 6. Proposed Research Questions

1. **Historical Production & Yield Trends:** How have Sierra Leone's national rice area harvested, yield (`kg/ha`), and total production (`t`) evolved between 1961 and 2024, and were production gains driven primarily by land expansion or yield improvement?
2. **Climate Variability & Extremes:** What long-term trends and interannual anomalies in rainfall (CHIRPS v3.0) and temperature/humidity (NASA POWER) occurred across Sierra Leone's major agricultural zones from 1981 to 2025?
3. **Growing-Season Climate–Yield Relationships:** To what extent are variations in Sierra Leone's annual rice yield and production (1981–2024) statistically associated with growing-season rainfall (May–November), dry-spell/excess-rain anomalies, and temperature extremes (`T2M_MAX`, `T2M_MIN`)?
4. **Predictive Modeling Feasibility:** Can parsimonious machine learning and regression models using seasonal climate indicators and prior-year agricultural state predict annual rice yield (`kg/ha`) under strict time-series cross-validation, and which climate features contribute most?

---

## 7. SDG Alignment

- **Primary Goal:** **SDG 2 – Zero Hunger** (*End hunger, achieve food security and improved nutrition and promote sustainable agriculture*).
- **Specific Targets:**
  - **Target 2.1:** Universal access to safe, nutritious, and sufficient food (rice is Sierra Leone's primary staple crop; yield shocks directly threaten household food security).
  - **Target 2.3:** Double agricultural productivity and incomes of small-scale food producers (analyzing whether yield per hectare is stagnating or improving).
  - **Target 2.4:** Ensure sustainable food production systems and resilient agricultural practices that strengthen capacity for adaptation to climate change and extreme weather.
- **Development Impact:** Evidence-based insights can help the Ministry of Agriculture and Food Security (MAFS), NGOs, and planners identify whether rice output is overly reliant on area expansion, quantify climate sensitivity, and prioritize climate-resilient seed varieties or irrigation investments.

---

## 8. Machine Learning Feasibility

- **Sample Size Constraint:** With national annual data (`1981–2024`), the merged modeling dataset has **$n = 44$ observations** (or $n = 41$ if solar radiation is included). **Deep learning, complex ensemble stacking, or unregularized high-dimensional models are not defensible** at this sample size due to severe overfitting risk.
- **Target Variable:** `Rice Yield (kg/ha)` (recommended primary target, as it isolates productivity from land expansion) and/or `Rice Production (t)` (secondary).
- **Candidate Input Features (kept compact, e.g., 5–8 features):**
  - Wet-season (May–Oct/Nov) cumulative rainfall and rainfall anomaly (from CHIRPS v3.0).
  - Wet-season mean temperature (`T2M`), mean max temperature (`T2M_MAX`), and relative humidity (`RH2M`) from NASA POWER.
  - Lagged target (`Yield_{t-1}`) or `Area harvested` (for production modeling) to capture agricultural momentum/baseline.
- **Suitable Models:**
  1. **Baseline:** Naive persistence (`Yield_{t-1}`) and Linear Trend.
  2. **Regularized Linear Models:** Ridge Regression and Lasso Regression (handle collinearity among climate variables and prevent overfitting).
  3. **Tree-Based Comparison:** Constrained Random Forest Regressor (e.g., `max_depth=2` or `3`, `min_samples_leaf=4`) to test for non-linear climate thresholds without memorizing noise.
- **Validation Strategy:** **Time-Series Cross-Validation (`TimeSeriesSplit` / expanding window)** or Walk-Forward Validation—never random k-fold shuffling, which leaks future climate/trend information into the past.
- **Evaluation Metrics:** `MAE` (kg/ha), `RMSE` (kg/ha), `MAPE` (%), and out-of-sample $R^2$ (evaluated against the persistence baseline). *No predictive accuracy is promised.*

---

## 9. Proposed Technical Architecture

A lightweight, fully open-source Python architecture aligned with COMP211:
1. **Data Ingestion & Cleaning (`src/etl/`):**
   - Automated scripts fetching FAOSTAT Africa bulk ZIP, NASA POWER multi-point CSVs, and CHIRPS v3.0 Africa rasters.
   - Zonal aggregation of CHIRPS GeoTIFFs over Sierra Leone (`rasterio` / `geopandas`) and reproducible cleaning pipeline (handling `-999`, wide-to-long reshape, flag auditing, anomaly checks).
2. **EDA & Statistical Analysis (`notebooks/` or `src/analysis/`):**
   - Descriptive statistics, trend tests (e.g., Mann-Kendall / linear slope), correlation heatmaps, and FAOSTAT vs. CHIRPS/NASA POWER comparison plots.
3. **Modeling & Evaluation (`src/models/`):**
   - `scikit-learn` pipeline comparing Persistence Baseline, Ridge/Lasso, and constrained Random Forest using `TimeSeriesSplit`, logging `MAE`, `RMSE`, `MAPE`, and feature importances/coefficients.
4. **Practical Application — Streamlit Dashboard (`app.py`):**
   - **Overview & SDG 2 KPIs:** Historical rice production, area harvested, and yield trends (1961–2024) with FAOSTAT flag indicators.
   - **Climate Explorer:** Interactive CHIRPS v3.0 rainfall & NASA POWER temperature/humidity time series and anomaly charts (1981–2025).
   - **Climate–Yield Correlation View:** Scatter/regression plots linking seasonal climate indicators to rice yield.
   - **Scenario / Prediction Explorer:** Transparent interface running the trained Ridge/RF model on user-adjusted seasonal climate inputs, displaying predicted yield alongside model uncertainty (`±RMSE`) and explicit small-sample caveats.

---

## 10. Identified Risks and Limitations

1. **Small Sample Size ($n = 44$):** National annual aggregation limits statistical power and ML generalization.
2. **Missing Sub-National Crop Data:** `microdata.statistics.sl` is unreachable; without district-level rice yields, spatial heterogeneity across Sierra Leone's agro-ecological zones cannot be directly modeled.
3. **NASA POWER Gaps & Reanalysis Artifacts:** `ALLSKY_SFC_SW_DWN` is missing for 1981–1983 (`-999`), and `PRECTOTCORR` exhibits extreme lows (e.g., `1.36 mm/day` in 2002) that diverge from expected humid tropical rainfall—making CHIRPS v3.0 essential for rainfall.
4. **FAOSTAT Data Quality Shifts:** `Yield` includes `19` estimated (`E`) values (1961–2024), and recent years show sharp swings (2021 production jump to `1.98M t`, 2023–2024 yield drop to `1,408.6 kg/ha`) that may reflect survey methodology changes rather than purely climatic drivers.
5. **Non-Climatic Confounders:** Civil war (1991–2002), Ebola (2014–2016), COVID-19, fertilizer/seed policies, and post-war area expansion strongly affect rice output but are not captured in climate datasets.

---

## 11. Recommendations for the Lead Engineer

1. **Approve Conditional Go** for national-level analysis (1981–2024) using **FAOSTAT QCL + CHIRPS v3.0 + NASA POWER**.
2. **Prioritize CHIRPS v3.0 for Rainfall** and use NASA POWER primarily for temperature (`T2M`, `T2M_MAX`, `T2M_MIN`), humidity (`RH2M`), and solar radiation (`ALLSKY_SFC_SW_DWN`, 1984–2024), extracting 4–5 representative Sierra Leone coordinates (e.g., Kambia, Makeni, Kenema, Bo, Freetown) to capture regional climate variation.
3. **Document Every Cleaning Decision** explicitly in code and notebooks to maximize the 15-mark *Data Cleaning & Preparation* score.
4. **Set a Fallback for Stats SL:** Do not block Milestone 2 waiting on `microdata.statistics.sl`; if it remains offline, note its unavailability transparently as a verified limitation.
5. **Enforce Honest ML Reporting:** Require time-series cross-validation and comparison against a naive persistence baseline so the final report remains academically defensible.

---

## 12. Source References

1. **FAOSTAT (QCL):** Food and Agriculture Organization of the United Nations. *Production: Crops and livestock products*. https://www.fao.org/faostat/en/#data/QCL (Bulk archive: `https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Africa.zip`, License: CC BY 4.0).
2. **CHIRPS v3.0:** Climate Hazards Center, UC Santa Barbara. *Climate Hazards Center InfraRed Precipitation with Stations v3.0*. https://www.chc.ucsb.edu/data/chirps (Archive: `https://data.chc.ucsb.edu/products/CHIRPS/v3.0/`, Public Domain).
3. **NASA POWER:** NASA Langley Research Center. *Prediction Of Worldwide Energy Resources (POWER) Project*. https://power.larc.nasa.gov/ (Public Domain / Open Access).
4. **Statistics Sierra Leone / FAO FAM:** Statistics Sierra Leone Microdata Portal (`https://microdata.statistics.sl/` — unreachable during audit) and FAO Food and Agriculture Microdata Catalog (`https://microdata.fao.org/index.php/catalog/3136`).

---

## Final Recommendation

**CONDITIONAL GO** — Proceed to Milestone 2 (Data Collection, Cleaning & EDA) using **FAOSTAT QCL + CHIRPS v3.0 + NASA POWER** at national annual/seasonal granularity (1981–2024), pending Lead Engineer approval of the scoped research questions and small-sample ML strategy.
