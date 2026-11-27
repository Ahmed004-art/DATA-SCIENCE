# MILESTONE 4.1: INDEPENDENT MACHINE LEARNING VALIDATION AUDIT

**Project Title:** Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone  
**Audited Artifact:** `models/task_b_ridge_ar1_trend.joblib`  
**Audit Date:** 2026-11-26  
**Prepared By:** Machine Learning Implementation Engineer  
**For:** Lead Engineer  

---

## 1. Selected Model Inspection (`models/task_b_ridge_ar1_trend.joblib`)

Direct `joblib` inspection and exact re-fitting on `1982–2019` ($n = 38$) confirm:
- **Architecture:** `sklearn.pipeline.Pipeline([('scaler', StandardScaler()), ('model', Ridge(alpha=5.0, random_state=42))])`.
- **Input Features:** `['year', 'rice_production_lag1']` (strictly $t-1$ lagged production).
- **Target Variable:** `rice_production_tonnes` (national annual paddy rice production, tonnes).
- **Training Period:** `1982–2019` ($n = 38$ observations; `1981` used only to construct the `1982` lag).
- **Fitted Parameters:**
  - `StandardScaler` `mean_ = [2000.5, 624111.42]`, `scale_ = [10.97, 282655.92]`.
  - `Ridge` `alpha = 5.0`, standardized `coef_ = [67462.48, 184759.00]`, `intercept_ = 635886.79`.
- **Reproducibility:** Re-fitting on `1982–2019` reproduces `coef_` to machine precision.

---

## 2. Forecasting Methodology Audit: 1-Step-Ahead vs. Recursive 5-Year-Ahead

Inspection of `src/model_training.py` confirms that Milestone 4's `Holdout_2020_2024` predictions were **Approach A (one-step-ahead rolling predictions using each prior year's actual FAOSTAT production `rice_production_lag1`)**—**not** multi-year recursive forecasting.

Evaluating **both** approaches separately on `2020–2024` ($n = 5$) reveals a critical distinction (`outputs/tables/baseline_comparison_audit.csv`):

| Model & Mode | Forecast Horizon / Information | $n$ | MAE (t) | RMSE (t) | $R^2$ | MAPE (%) |
|---|---|---:|---:|---:|---:|---:|
| `Ridge_AR1_Trend_1step` | 1-step-ahead (uses actual $P_{t-1}$) | 5 | **294,465** | **442,763** | **-1.124** | **17.56** |
| `Naive_Lag1_1step` | 1-step-ahead (uses actual $P_{t-1}$) | 5 | 354,069 | 494,909 | -1.653 | 22.00 |
| `LinearTrend` | 5-year-ahead trend (no lag) | 5 | 389,974 | 494,920 | -1.654 | 24.36 |
| `Ridge_AR1_Trend_Recursive5yr` | Recursive 5-year-ahead (from 2019 origin) | 5 | 421,801 | 520,270 | -1.932 | 26.69 |
| `Naive_2019_Persistence_5yr` | 5-year-ahead persistence (from 2019 origin) | 5 | 478,916 | 567,159 | -2.485 | 30.78 |
| `Mean_Baseline` | Static historical mean (`1982–2019`) | 5 | 790,493 | 846,870 | -6.769 | 53.54 |

**Key Takeaway:** Under **1-step-ahead** forecasting, `Ridge_AR1_Trend` beats `Naive_Lag1_1step` (`RMSE 442,763 t` vs `494,909 t`). Under **recursive 5-year-ahead** forecasting from 2019, error compounds to `520,270 t` (`MAPE 26.69%`), performing *worse* than pure `LinearTrend` (`494,920 t`).

### Year-by-Year Holdout Comparison (`outputs/tables/final_holdout_predictions_audit.csv`)
| Year | Observed (t) | `Ridge_AR1_Trend` 1-Step (t) | `Ridge_AR1_Trend` Recursive 5-Yr (t) | `Naive_Lag1` 1-Step (t) | `LinearTrend` (t) |
|---:|---:|---:|---:|---:|---:|
| 2020 | 1,049,795 | 967,212 | 967,212 | 947,464 | 999,148 |
| 2021 | 1,978,905 | 1,040,253 | 986,273 | 1,049,795 | 1,017,777 |
| 2022 | 1,397,000 | 1,653,721 | 1,004,884 | 1,978,905 | 1,036,406 |
| 2023 | 1,315,400 | 1,279,509 | 1,023,201 | 1,397,000 | 1,055,034 |
| 2024 | 1,390,800 | 1,232,323 | 1,041,326 | 1,315,400 | 1,073,663 |

---

## 3. Chronological Backtesting Across Historical Regimes (`outputs/tables/rolling_origin_backtest.csv`)

1-step-ahead expanding-window performance is **not stationary across historical regimes**:
- **1996–2005 (Civil War & Post-War, $n=10$):** `Naive_Lag1_1step` (`RMSE = 95,289 t`, `R² = 0.579`) outperforms `Ridge_AR1_Trend` (`RMSE = 122,178 t`, `R² = 0.309`).
- **2006–2015 (Expansion, $n=10$):** `Naive_Lag1_1step` (`RMSE = 231,941 t`, `R² = -0.204`) outperforms `Ridge_AR1_Trend` (`RMSE = 285,764 t`, `R² = -0.827`).
- **2016–2019 (Stable Pre-Holdout, $n=4$):** `Ridge_AR1_Trend` (`RMSE = 12,758 t`, `R² = 0.772`) outperforms `Naive_Lag1_1step` (`RMSE = 21,106 t`, `R² = 0.375`).
- **1996–2019 (Full CV, $n=24$):** `Naive_Lag1_1step` (`RMSE = 162,089 t`, `R² = 0.749`) outperforms `Ridge_AR1_Trend` (`RMSE = 200,680 t`, `R² = 0.616`).
- **2020–2024 (Expanding-Window Holdout 1-step, $n=5$):** `Ridge_AR1_Trend` (`RMSE = 456,052 t`) outperforms `Naive_Lag1_1step` (`RMSE = 494,909 t`).

---

## 4. Data Leakage Audit

- **Verified Clean:** No future observations enter training; `StandardScaler` is fit strictly inside each training fold; `rice_production_lag1` uses strictly $t-1$; `alpha=5.0` was fixed prior to holdout evaluation.
- **Methodological Finding (Post-Hoc Selection Bias Risk):** In Milestone 4, `Ridge_AR1_Trend` was saved as the final model based on its `2020–2024` holdout win over `Naive_Lag1_1step`, even though `Naive_Lag1_1step` beat `Ridge_AR1_Trend` on `1996–2019` CV (`162,089 t` vs `200,680 t`). In the dashboard, **both `Ridge_AR1_Trend` and `Naive_Lag1_1step` must be displayed side-by-side** so users are not misled into thinking `Ridge_AR1_Trend` universally dominates simple persistence.

---

## 5. Uncertainty & Conformal Interval Audit

- `±RMSE` is **not** a calibrated prediction interval.
- Testing split-conformal intervals calibrated on `1996–2019` CV absolute residuals ($n = 24$):
  - **80% conformal half-width ($q_{0.80} = 238,464\text{ t}$):** Achieves only **`60.0%`** empirical coverage on `2020–2024` (3/5 years).
  - **90% conformal half-width ($q_{0.90} = 278,831\text{ t}$):** Achieves **`80.0%`** empirical coverage on `2020–2024` (4/5 years; misses the 2021 `+938,652 t` residual).
- **Decision:** Do **not** display calibrated prediction intervals as reliable uncertainty guarantees. Display point predictions alongside historical validation error (`CV RMSE = 200,680 t`, `Holdout 1-step RMSE = 442,763 t`) explicitly labeled as historical performance metrics.

---

## 6. Automated Tests & Visualization

- Visualization: `outputs/figures/forecast_validation_audit.png`.
- Full test suite: `pytest tests/ -v` passed **13/13 tests** (`13 passed in 11.47s`).

---

## 7. Final Recommendation for Dashboard Integration

**CONDITIONAL GO** — `Ridge_AR1_Trend` (`task_b_ridge_ar1_trend.joblib`) may be integrated into the Milestone 5 dashboard **only with strict limitations**:
1. Label all outputs explicitly as **experimental 1-step-ahead research demonstrations** (never official agricultural projections or multi-year forecasts).
2. Always display **`Naive_Lag1_1step`** alongside `Ridge_AR1_Trend` so users see that simple persistence is stronger on 1996–2019 CV (`162,089 t` vs `200,680 t`).
3. Present `RMSE`/`MAE` strictly as **historical validation metrics**, not calibrated prediction intervals.
4. Keep the primary focus of the dashboard on **Milestone 3's verified EDA, Shapley-Sun decomposition (`87.65%` area vs `12.35%` yield), and climate trends**, plus the honest Milestone 4 finding that national climate-only yield prediction is not supported ($R^2 \le 0.002$).

**STOPPED AFTER MILESTONE 4.1 AUDIT.** Awaiting Lead Engineer approval before beginning Milestone 5.
