from pathlib import Path
import nbformat as nbf

NB_DIR = Path(__file__).resolve().parent

NOTEBOOKS = {
    "01_dataset_understanding.ipynb": [
        ("markdown", "# 01 — Dataset Understanding\nInspects the Primary (`1981–2024`, $n=44$) and Extended (`1984–2024`, $n=41$) datasets, variable units, missingness, and structural breaks."),
        ("code", "import pandas as pd\nprimary = pd.read_csv('../data/processed/sierra_leone_rice_climate_primary_1981_2024.csv')\nextended = pd.read_csv('../data/processed/sierra_leone_rice_climate_extended_1984_2024.csv')\nprint('Primary:', primary.shape, 'missing:', primary.isna().sum().sum())\nprint('Extended:', extended.shape, 'missing:', extended.isna().sum().sum())\nprimary.head()"),
        ("code", "primary.dtypes"),
    ],
    "02_descriptive_statistics.ipynb": [
        ("markdown", "# 02 — Descriptive Statistics\nLoads and reproduces the descriptive statistics summary tables for rice production, yield, harvested area, rainfall, and temperature."),
        ("code", "import sys; sys.path.append('../src')\nfrom exploratory_analysis import run_exploratory_analysis\nrun_exploratory_analysis()\nimport pandas as pd\npd.read_csv('../outputs/tables/descriptive_statistics_primary.csv')"),
        ("code", "pd.read_csv('../outputs/tables/decadal_summary.csv')"),
    ],
    "03_time_series_analysis.ipynb": [
        ("markdown", "# 03 — Time-Series Analysis & Production Decomposition\nExamines annual trends, OLS and Mann-Kendall tests, and exact Shapley-Sun decomposition of `Production = Yield * Area`."),
        ("code", "import sys; sys.path.append('../src')\nfrom statistical_analysis import run_statistical_analysis\nrun_statistical_analysis()\nimport pandas as pd\npd.read_csv('../outputs/tables/trend_tests_results.csv')"),
        ("code", "pd.read_csv('../outputs/tables/production_decomposition_periods.csv')"),
    ],
    "04_climate_analysis.ipynb": [
        ("markdown", "# 04 — Climate Analysis (CHIRPS v3.0 & NASA POWER)\nAnalyzes annual rainfall, wet-season (May–November) rainfall, monthly climatology, and surface air temperature trends."),
        ("code", "import pandas as pd\nchirps_m = pd.read_csv('../data/intermediate/chirps_sierra_leone_monthly_1981_2024.csv')\nchirps_m.groupby('month')['mean_mm'].agg(['mean', 'std', 'min', 'max'])"),
        ("code", "pd.read_csv('../outputs/tables/outlier_anomaly_investigation.csv')"),
    ],
    "05_statistical_relationships.ipynb": [
        ("markdown", "# 05 — Statistical Relationships & Visualizations\nEvaluates Pearson and Spearman correlations with Benjamini-Hochberg FDR multiple-testing correction, and generates all 12 figures."),
        ("code", "import sys; sys.path.append('../src')\nfrom visualization import generate_all_figures\ngenerate_all_figures()\nimport pandas as pd\npd.read_csv('../outputs/tables/correlation_analysis_results.csv')"),
    ],
}

for fname, cells in NOTEBOOKS.items():
    nb = nbf.v4.new_notebook()
    nb["cells"] = [
        nbf.v4.new_markdown_cell(src) if ctype == "markdown" else nbf.v4.new_code_cell(src)
        for ctype, src in cells
    ]
    nbf.write(nb, NB_DIR / fname)
    print(f"Created {fname}")
