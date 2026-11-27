# Data-Driven Analysis and Prediction of Rice Production and Agricultural Productivity in Sierra Leone

**Module:** COMP211 – Data Science Fundamentals (Final Project)  
**Primary SDG Alignment:** SDG 2 – Zero Hunger  
**Study Period:** 1981–2024  

## Project Structure
- `app.py` & `dashboard/` — Interactive Streamlit research dashboard (`6` modular pages, Plotly charts, cached data loaders).
- `data/raw/` — Untouched original source files (`FAOSTAT QCL`, `NASA POWER`, `CHIRPS v3.0`, `geoBoundaries`).
- `data/intermediate/` — Extracted Sierra Leone subsets and monthly/annual series.
- `data/processed/` — Authoritative Primary (`1981–2024`, `n=44`) and Extended (`1984–2024`, `n=41`) datasets.
- `src/` — Reproducible acquisition, cleaning, EDA, statistical analysis, ML training/evaluation, and audit scripts.
- `models/` — Audited experimental model artifact (`task_b_ridge_ar1_trend.joblib`).
- `tests/` — Automated `pytest` suite (`17` tests covering data validation, ML leakage/metrics, and dashboard startup/logic).
- `outputs/figures/` & `outputs/tables/` — Publication figures, dashboard screenshots, and validated CSV tables.
- `docs/` — Data dictionary, source register, user guide, and milestone reports (`1` through `5`).

## Quick Start: Launch the Dashboard
```bash
cd data-science-project
pip install -r requirements.txt
streamlit run app.py
```

## Run Automated Tests
```bash
pytest tests/ -v
```
