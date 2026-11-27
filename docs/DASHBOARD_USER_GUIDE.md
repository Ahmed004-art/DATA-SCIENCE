# Dashboard User Guide

**Application:** Sierra Leone Rice Production & Climate Analytics (`app.py`)

## 1. Installation & Launch
From `data-science-project/`:
```bash
pip install -r requirements.txt
streamlit run app.py
```
The dashboard opens in your browser at `http://localhost:8501`.

## 2. Navigating the Six Sections
Use the left sidebar radio menu to switch between:
1. **Overview:** Project scope (`1981–2024`, SDG 2), 6 headline KPIs, and summary trends.
2. **Rice Production Analytics:** Interactive year-range slider, metric selector, YoY growth bars, decadal averages, Shapley-Sun decomposition (`87.65%` area vs. `12.35%` yield), and CSV download.
3. **Climate Intelligence:** CHIRPS v3.0 annual/wet-season rainfall, monthly climatology (`1981–2024`), NASA POWER temperature indicators, Extended solar radiation (`1984–2024`), and transparent CHIRPS vs. NASA POWER precipitation comparison.
4. **Statistical Insights:** Tabbed view of descriptive statistics, OLS & Mann–Kendall trends, Pearson vs. Spearman correlations with Benjamini–Hochberg FDR correction, and 1.5×IQR / $|z| > 2$ outlier records.
5. **Predictive Analytics:** Audited experimental demonstration comparing `Ridge_AR1_Trend` and `Naive_Lag1_Baseline` under 1-step-ahead CV (`1996–2019`), 1-step-ahead Holdout (`2020–2024`), and recursive 5-year-ahead evaluation.
6. **Research & Methodology:** Data sources, cleaning pipeline, statistical/ML methods, and project limitations.
