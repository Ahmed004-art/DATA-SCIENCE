# MILESTONE 4: MACHINE LEARNING FEASIBILITY, MODEL DEVELOPMENT & EVALUATION REPORT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Research Period:** 1981–2024 (`1982–2024` with 1-year lags, $n = 43$)  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Date:** 2026-11-26  
**Prepared By:** Machine Learning Implementation Engineer  
**For:** Lead Engineer  

---

## 1. Executive Summary

Chronological, zero-leakage machine learning experiments were conducted for **Task A (Rice Yield Prediction)** and **Task B (Rice Production Forecasting)** using `data/processed/sierra_leone_rice_climate_primary_1981_2024.csv`.

**Core Finding:**
- **Task A (Climate-Only Rice Yield Prediction):** **Not reliably predictable from national annual/wet-season climate indicators alone.** Across both expanding-window CV (`1996–2019`, $n=24$) and the untouched holdout (`2020–2024`, $n=5$), no climate model outperformed the simple `Naive_Lag1_Baseline` (`CV RMSE = 0.240 t/ha`, `R² = 0.391`; `Holdout RMSE = 0.325 t/ha`). The best climate model (`Ridge_Climate_a10`) achieved `CV R² = 0.002` (`RMSE = 0.307 t/ha`) and `Holdout R² = -3.196` (`RMSE = 0.595 t/ha`).
- **Task B (Rice Production Forecasting):** Historical production exhibits strong trend and autoregressive persistence. On CV (`1996–2019`), `Naive_Lag1_Baseline` (`RMSE = 162,089 t`, `R² = 0.749`) and `Ridge_AR1_Trend` (`RMSE = 200,680 t`, `R² = 0.616`) substantially beat `Mean_Baseline` (`RMSE = 365,036 t`, `R² = -0.271`). On the untouched `2020–2024` holdout, `Ridge_AR1_Trend` achieved the lowest error (`MAE = 294,465 t`, `RMSE = 442,763 t`, `MAPE = 17.56%`), outperforming `Naive_Lag1_Baseline` (`RMSE = 494,909 t`) and `Mean_Baseline` (`RMSE = 846,870 t`).

---

## 2. Leakage Prevention & Validation Strategy

- **Chronological Ordering:** All splits preserve strict temporal order (`1982–2024`, $n = 43$ after creating $t-1$ lags); zero random shuffling.
- **No Target Leakage:** `rice_production_tonnes` and `rice_harvested_area_ha` are excluded from Task A yield predictors. `StandardScaler` is fit **only** inside each training window.
- **Expanding-Window CV (`1996–2019`, $n = 24$ steps):** For each year $t$, models train exclusively on `1982..(t-1)` and predict year $t$.
- **Untouched Final Holdout (`2020–2024`, $n = 5$ years):** Models fit once on `1982–2019` and evaluated on `2020–2024`. *Limitation:* With only 5 holdout observations—including the 2021 production spike (`1,978,905 t`)—single-year shocks heavily dominate holdout `RMSE` and produce negative `R²` whenever prediction errors exceed variance around the 5-year holdout mean.

---

## 3. Model Comparison Results (`outputs/tables/model_comparison.csv`)

### Task A — Rice Yield (`rice_yield_tonnes_per_ha`)
| Split | Model | $n$ | MAE (t/ha) | RMSE (t/ha) | $R^2$ | MAPE (%) |
|---|---|---:|---:|---:|---:|---:|
| `CV_1996_2019` | `Naive_Lag1_Baseline` | 24 | **0.163** | **0.240** | **0.391** | **12.08** |
| `CV_1996_2019` | `Ridge_Climate_a10` | 24 | 0.247 | 0.307 | 0.002 | 18.61 |
| `CV_1996_2019` | `Lasso_Climate_a005` | 24 | 0.259 | 0.309 | -0.009 | 19.65 |
| `CV_1996_2019` | `Mean_Baseline` | 24 | 0.265 | 0.313 | -0.037 | 20.34 |
| `CV_1996_2019` | `RandomForest_Climate` | 24 | 0.274 | 0.329 | -0.146 | 21.38 |
| `CV_1996_2019` | `LinearRegression_Climate` | 24 | 0.286 | 0.339 | -0.218 | 22.05 |
| `Holdout_2020_2024` | `Naive_Lag1_Baseline` | 5 | **0.247** | **0.325** | **-0.250** | **14.82** |
| `Holdout_2020_2024` | `Mean_Baseline` | 5 | 0.437 | 0.525 | -2.267 | 22.59 |
| `Holdout_2020_2024` | `Lasso_Climate_a005` | 5 | 0.476 | 0.564 | -2.775 | 24.78 |
| `Holdout_2020_2024` | `RandomForest_Climate` | 5 | 0.481 | 0.578 | -2.958 | 24.97 |
| `Holdout_2020_2024` | `LinearRegression_Climate` | 5 | 0.494 | 0.593 | -3.168 | 25.72 |
| `Holdout_2020_2024` | `Ridge_Climate_a10` | 5 | 0.501 | 0.595 | -3.196 | 26.13 |

### Task B — Rice Production (`rice_production_tonnes`)
| Split | Model | $n$ | MAE (t) | RMSE (t) | $R^2$ | MAPE (%) |
|---|---|---:|---:|---:|---:|---:|
| `CV_1996_2019` | `Naive_Lag1_Baseline` | 24 | **113,861** | **162,089** | **0.749** | **18.33** |
| `CV_1996_2019` | `Ridge_AR1_Trend` | 24 | 141,078 | 200,680 | 0.616 | 22.95 |
| `CV_1996_2019` | `Ridge_AR1_Trend_Climate` | 24 | 153,037 | 201,040 | 0.614 | 24.20 |
| `CV_1996_2019` | `LinearTrend` | 24 | 203,884 | 270,298 | 0.303 | 28.03 |
| `CV_1996_2019` | `Mean_Baseline` | 24 | 299,818 | 365,036 | -0.271 | 40.89 |
| `Holdout_2020_2024` | `Ridge_AR1_Trend` | 5 | **294,465** | **442,763** | **-1.124** | **17.56** |
| `Holdout_2020_2024` | `Ridge_AR1_Trend_Climate` | 5 | 304,123 | 452,191 | -1.215 | 18.31 |
| `Holdout_2020_2024` | `Naive_Lag1_Baseline` | 5 | 354,069 | 494,909 | -1.653 | 22.00 |
| `Holdout_2020_2024` | `LinearTrend` | 5 | 389,974 | 494,920 | -1.654 | 24.36 |
| `Holdout_2020_2024` | `Mean_Baseline` | 5 | 790,493 | 846,870 | -6.769 | 53.54 |

---

## 4. Interpretation, Visualizations & Saved Artifacts

- **Why Negative $R^2$ Occurs:** On `Holdout_2020_2024` ($n = 5$), the 2021 production spike (`1,978,905 t`) and 2021–2022 yield jump (`2.10–2.11 t/ha`) deviate sharply from 1982–2019 dynamics, causing out-of-sample squared errors to exceed the variance around the 5-year holdout mean.
- **Selected Model:** `Ridge_AR1_Trend` (`models/task_b_ridge_ar1_trend.joblib`) is saved for Task B as an **illustrative autoregressive trend tool** (`±200,680 t` CV RMSE). No Task A climate-only yield model is saved as a production forecaster because it does not beat the persistence baseline.
- **Visualizations Generated (`outputs/figures/`):** `ml01_actual_vs_predicted.png`, `ml02_model_performance_comparison.png`, `ml03_residual_analysis.png`, `ml04_feature_importance_and_coefficients.png`.
- **Automated Quality Control:** `pytest tests/ -v` passed **12/12 tests** (`8` data validation + `4` ML pipeline tests).

---

## 5. Recommendation for Dashboard Integration

**CONDITIONAL GO** — Proceed to Milestone 5 (Streamlit Dashboard), integrating:
1. All verified Milestone 3 EDA, trend, decomposition (`87.65%` area vs `12.35%` yield), and climate visualizations.
2. **Task B (`Ridge_AR1_Trend`)** as a transparent **Production Trend & Baseline Comparison Explorer** with explicit `±RMSE` error bands and comparison against `Naive_Lag1_Baseline`.
3. **Honest Task A Scientific Finding:** Clearly present that national-level climate indicators alone do **not** outperform persistence for annual rice yield prediction ($R^2 \le 0.002$), motivating future sub-national data collection (`Statistics Sierra Leone` district surveys).

**STOPPED AFTER MILESTONE 4.** Awaiting Lead Engineer approval before beginning Milestone 5.
