# MILESTONE 5: INTERACTIVE RESEARCH DASHBOARD IMPLEMENTATION REPORT

**Project:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Study Period:** 1981–2024  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Date:** 2026-11-26  
**Prepared By:** Senior Full-Stack Data Scientist & Dashboard Engineer  
**For:** Project Lead  

---

## 1. Executive Summary

Milestone 5 delivers a complete, modular, interactive Streamlit + Plotly research dashboard (`app.py` and `dashboard/`) built directly on the audited datasets, statistical tables, and model artifacts from Milestones 1–4.1. All six required sections are implemented, verified via automated tests (`17/17 passed` in `pytest`), and visually verified via local Playwright browser captures.

---

## 2. Final Dashboard Architecture

- `app.py` — Main Streamlit entry point with editorial agricultural-research header, sidebar navigation (`1`–`6`), and bookmarkable `?page=` query parameter support.
- `dashboard/styles.py` — Custom light-theme CSS (`#F8FAF8` background, `#1B5E20` primary agricultural green accent, `#1E293B` dark text), KPI card renderer, and disclaimer callouts.
- `dashboard/data_loader.py` — Cached data loaders (`@st.cache_data`, `@st.cache_resource`) for Primary (`1981–2024`, $n=44$), Extended (`1984–2024`, $n=41$), CHIRPS monthly (`528` rows), audited CSV tables, and `models/task_b_ridge_ar1_trend.joblib`, plus pure filtering, KPI, and CSV export helpers.
- `dashboard/pages/`:
  - `overview.py` — Page 1: Overview
  - `production.py` — Page 2: Rice Production Analytics
  - `climate.py` — Page 3: Climate Intelligence
  - `statistics.py` — Page 4: Statistical Insights
  - `predictive.py` — Page 5: Predictive Analytics
  - `methodology.py` — Page 6: Research & Methodology

---

## 3. Implemented Sections

1. **Overview:** Study scope (`1981–2024`, Sierra Leone, SDG 2), 6 KPI cards with explicit `2024` latest-year labels, 4 interactive Plotly trend charts, and executive findings.
2. **Rice Production Analytics:** Interactive year-range slider, metric selector, Reset Filters button, period KPIs, YoY growth bar chart, decadal averages (±1 SD), Shapley-Sun decomposition (`87.65%` area expansion vs. `12.35%` yield improvement), and downloadable filtered CSV.
3. **Climate Intelligence:** CHIRPS v3.0 annual and May–November wet-season rainfall, monthly climatology (`1981–2024`), NASA POWER temperature indicators, Extended solar radiation (`1984–2024`, $n=41$, preserving `1981–1983` missingness), and transparent CHIRPS vs. NASA POWER `PRECTOTCORR` disagreement view ($r = 0.0093$, `MAD = 788.07 mm`).
4. **Statistical Insights:** Tabbed display of descriptive/decadal tables, OLS & Mann–Kendall trend tests, Pearson vs. Spearman correlations with Benjamini–Hochberg FDR correction, shared time-trend confounding explanation, correlation heatmap, scatter plot, decomposition, and 1.5×IQR / $|z|>2$ outliers.
5. **Predictive Analytics:** Side-by-side comparison of `Ridge_AR1_Trend` and `Naive_Lag1_Baseline` across `CV_1996_2019` ($n=24$) and `Holdout_2020_2024` ($n=5$), plus audited multi-regime backtest and year-by-year holdout tables.
6. **Research & Methodology:** Objectives, data sources (FAOSTAT QCL, CHIRPS v3.0, NASA POWER, geoBoundaries), Statistics Sierra Leone unavailability note, cleaning/statistical/ML methodology, all 7 principal limitations, and full 38-column data quality summary.

---

## 4. Data Sources & Datasets Used

- `data/processed/sierra_leone_rice_climate_primary_1981_2024.csv` (`44 × 17`, 0 missing)
- `data/processed/sierra_leone_rice_climate_extended_1984_2024.csv` (`41 × 25`, 0 missing)
- `data/processed/sierra_leone_rice_climate_1981_2024.csv` (`44 × 38`, used for NASA POWER `PRECTOTCORR` comparison)
- `data/intermediate/chirps_sierra_leone_monthly_1981_2024.csv` (`528 × 9`)
- `outputs/tables/*.csv` (Milestone 2–4.1 validated tables)
- `models/task_b_ridge_ar1_trend.joblib` (Milestone 4–4.1 audited `Ridge(alpha=5.0)` pipeline)

---

## 5. Interactive Features

- Sidebar section navigation + `?page=` URL parameter support.
- Year-range sliders on Production and Climate pages.
- Metric selector & Reset Filters button on Production page.
- Multi-select temperature indicator selector on Climate page.
- Target filter dropdown & tabbed exploration on Statistical Insights page.
- Evaluation-period toggle (`CV 1996–2019` vs. `Holdout 2020–2024`) on Predictive Analytics page (kept strictly separate from historical chart filters so reported model metrics cannot be altered).
- Downloadable filtered CSV exports on Production and Climate pages.

---

## 6. Predictive Analytics Restrictions Implemented (Milestone 4.1 Compliance)

- Visible amber disclaimer: *"Experimental research demonstration. Model performance is based on historical validation and does not constitute an official agricultural production forecast."*
- `Naive_Lag1_Baseline` is always shown alongside `Ridge_AR1_Trend`, explicitly noting that `Naive_Lag1_Baseline` outperformed `Ridge_AR1_Trend` on `1996–2019` CV (`RMSE 162,089 t` vs. `200,680 t`).
- Explicit distinction between **rolling 1-step-ahead evaluation** (using actual $P_{t-1}$) and **recursive 5-year-ahead forecasting** (where `Ridge_AR1_Trend` degraded to `RMSE 520,270 t`, worse than `LinearTrend` `494,920 t`).
- **No prediction intervals displayed:** Neither `±RMSE` nor split-conformal intervals (which under-covered at `60.0%`/`80.0%` on `2020–2024`) are shown as calibrated intervals; `RMSE`/`MAE`/`MAPE`/`R²` are labeled strictly as historical validation metrics.
- Task A climate-only yield models remain excluded from deployment, with an explicit explanation.

---

## 7. Testing Results (`pytest`)

`pytest tests/ -v` executed **17 tests** across `test_validation.py` (`8`), `test_ml.py` (`5`), and `test_dashboard.py` (`4`):
- **Result:** **17 passed in 39.45s** (`0` failures, `0` skipped).
- Covers app startup & all 6 pages via `streamlit.testing.v1.AppTest`, dataset loading, missing-value policy, KPI reconciliation, year filtering, CSV export, model loading, metric consistency, and recursive vs. 1-step-ahead non-leakage.

---

## 8. Known Limitations & Outstanding Issues

1. National annual sample size remains small (`n = 44` primary, `n = 41` extended).
2. Sub-national district rice yields remain unavailable (`microdata.statistics.sl` offline).
3. No operational multi-year rice production forecasting capability is supported by the data.
4. No known runtime errors or missing assets in the dashboard.

---

## 9. How to Launch the Application

```bash
cd data-science-project
pip install -r requirements.txt
streamlit run app.py
```

---

## 10. Screenshot Locations

Real Playwright captures of all 6 running dashboard pages are stored in `outputs/figures/dashboard_screenshots/`:
- `01_overview.png`
- `02_rice_production_analytics.png`
- `03_climate_intelligence.png`
- `04_statistical_insights.png`
- `05_predictive_analytics.png`
- `06_research_and_methodology.png`

**STOPPED AFTER MILESTONE 5.** Awaiting Project Lead review and approval before any final academic report writing.
