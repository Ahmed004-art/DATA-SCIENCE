from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = BASE_DIR / "data" / "processed"
INT_DIR = BASE_DIR / "data" / "intermediate"
TAB_DIR = BASE_DIR / "outputs" / "tables"
FIG_DIR = BASE_DIR / "outputs" / "figures"

plt.rcParams.update({
    "figure.dpi": 150,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _add_source(fig, text: str):
    fig.text(0.01, 0.005, text, fontsize=8, color="#555555")


def generate_all_figures():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROC_DIR / "sierra_leone_rice_climate_primary_1981_2024.csv")
    yoy = pd.read_csv(TAB_DIR / "time_series_annual_changes.csv")
    chirps_m = pd.read_csv(INT_DIR / "chirps_sierra_leone_monthly_1981_2024.csv")

    # 1. Rice production trend (1981-2024)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["year"], df["rice_production_tonnes"] / 1e6, "o-", color="#1b7837", linewidth=2, markersize=4.5, label="Annual Production")
    z = np.polyfit(df["year"], df["rice_production_tonnes"] / 1e6, 1)
    ax.plot(df["year"], np.polyval(z, df["year"]), "--", color="#762a83", linewidth=1.5, label=f"Linear Trend ({z[0]*1000:.1f} kt/yr)")
    ax.axvspan(1991, 2002, color="#f4a582", alpha=0.2, label="Civil War Period (1991-2002)")
    ax.set_title("Sierra Leone Rice Production Trend (1981–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Rice Production (Million Tonnes)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: FAOSTAT QCL (CC BY 4.0)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig01_rice_production_trend.png")
    plt.close(fig)

    # 2. Rice yield trend
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["year"], df["rice_yield_tonnes_per_ha"], "o-", color="#2166ac", linewidth=2, markersize=4.5, label="Annual Yield")
    zy = np.polyfit(df["year"], df["rice_yield_tonnes_per_ha"], 1)
    ax.plot(df["year"], np.polyval(zy, df["year"]), "--", color="#b2182b", linewidth=1.5, label=f"Linear Trend ({zy[0]:.3f} t/ha/yr)")
    ax.set_title("Sierra Leone Rice Yield Trend (1981–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Rice Yield (tonnes/ha)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: FAOSTAT QCL (CC BY 4.0)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig02_rice_yield_trend.png")
    plt.close(fig)

    # 3. Harvested area trend
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["year"], df["rice_harvested_area_ha"] / 1e3, "o-", color="#d95f02", linewidth=2, markersize=4.5, label="Harvested Area")
    za = np.polyfit(df["year"], df["rice_harvested_area_ha"] / 1e3, 1)
    ax.plot(df["year"], np.polyval(za, df["year"]), "--", color="#1b9e77", linewidth=1.5, label=f"Linear Trend ({za[0]:.1f} kha/yr)")
    ax.set_title("Sierra Leone Rice Harvested Area Trend (1981–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Harvested Area (Thousand Hectares)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: FAOSTAT QCL (CC BY 4.0)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig03_harvested_area_trend.png")
    plt.close(fig)

    # 4. Production vs Yield & Area comparison (indexed 1981=100)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for col, lbl, clr in [
        ("rice_production_tonnes", "Production Index (1981=100)", "#1b7837"),
        ("rice_harvested_area_ha", "Harvested Area Index (1981=100)", "#d95f02"),
        ("rice_yield_tonnes_per_ha", "Yield Index (1981=100)", "#2166ac"),
    ]:
        idx_series = df[col] / df[col].iloc[0] * 100.0
        ax.plot(df["year"], idx_series, linewidth=2, label=lbl, color=clr)
    ax.axhline(100, color="#888888", linestyle=":", linewidth=1)
    ax.set_title("Indexed Growth: Production vs. Harvested Area vs. Yield (1981 = 100)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Index (1981 = 100)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: FAOSTAT QCL (CC BY 4.0)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig04_production_vs_yield_comparison.png")
    plt.close(fig)

    # 5. Annual & Wet-Season Rainfall trend
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["year"], df["annual_rainfall_mm"], "o-", color="#0570b0", linewidth=2, markersize=4, label="Annual Total (CHIRPS v3.0)")
    ax.plot(df["year"], df["chirps_wet_season_mm"], "s--", color="#74a9cf", linewidth=1.8, markersize=3.5, label="Wet Season May–Nov (CHIRPS v3.0)")
    ax.set_title("Sierra Leone Country-Masked Rainfall Trends (CHIRPS v3.0, 1981–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Precipitation (mm)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: CHIRPS v3.0 (UCSB CHC) masked to geoBoundaries SLE ADM0")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig05_annual_and_wet_rainfall_trend.png")
    plt.close(fig)

    # 6. Temperature trends
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(df["year"], df["annual_mean_temperature_c"], "o-", color="#e31a1c", linewidth=2, markersize=4, label="Annual Mean Temp (T2M)")
    ax.plot(df["year"], df["nasa_wet_mean_temp_c"], "s--", color="#fd8d3c", linewidth=1.8, markersize=3.5, label="Wet-Season Mean Temp (May–Nov)")
    zt = np.polyfit(df["year"], df["annual_mean_temperature_c"], 1)
    ax.plot(df["year"], np.polyval(zt, df["year"]), ":", color="#800026", linewidth=1.5, label=f"Mean Temp Trend ({zt[0]*10:.2f} °C/decade)")
    ax.set_title("Sierra Leone Surface Air Temperature Trends (NASA POWER, 1981–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Source: NASA POWER AG (5-point mean across Sierra Leone)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig06_temperature_trends.png")
    plt.close(fig)

    # 7. Rice yield vs rainfall scatter
    fig, ax = plt.subplots(figsize=(7.5, 5))
    sc = ax.scatter(df["chirps_wet_season_mm"], df["rice_yield_tonnes_per_ha"], c=df["year"], cmap="viridis", s=60, edgecolor="k")
    zr = np.polyfit(df["chirps_wet_season_mm"], df["rice_yield_tonnes_per_ha"], 1)
    xs = np.linspace(df["chirps_wet_season_mm"].min(), df["chirps_wet_season_mm"].max(), 100)
    ax.plot(xs, np.polyval(zr, xs), "r--", linewidth=1.5, label="OLS Fit")
    fig.colorbar(sc, ax=ax, label="Year")
    ax.set_title("Rice Yield vs. Wet-Season Rainfall (May–Nov, 1981–2024)")
    ax.set_xlabel("Wet-Season Rainfall (mm, CHIRPS v3.0)")
    ax.set_ylabel("Rice Yield (tonnes/ha)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Sources: FAOSTAT QCL & CHIRPS v3.0")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig07_yield_vs_rainfall_scatter.png")
    plt.close(fig)

    # 8. Rice yield vs temperature scatter
    fig, ax = plt.subplots(figsize=(7.5, 5))
    sc = ax.scatter(df["annual_mean_temperature_c"], df["rice_yield_tonnes_per_ha"], c=df["year"], cmap="plasma", s=60, edgecolor="k")
    zt2 = np.polyfit(df["annual_mean_temperature_c"], df["rice_yield_tonnes_per_ha"], 1)
    xs2 = np.linspace(df["annual_mean_temperature_c"].min(), df["annual_mean_temperature_c"].max(), 100)
    ax.plot(xs2, np.polyval(zt2, xs2), "k--", linewidth=1.5, label="OLS Fit")
    fig.colorbar(sc, ax=ax, label="Year")
    ax.set_title("Rice Yield vs. Annual Mean Temperature (1981–2024)")
    ax.set_xlabel("Annual Mean Temperature (°C, NASA POWER T2M)")
    ax.set_ylabel("Rice Yield (tonnes/ha)")
    ax.legend()
    ax.grid(alpha=0.25)
    _add_source(fig, "Sources: FAOSTAT QCL & NASA POWER")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig08_yield_vs_temperature_scatter.png")
    plt.close(fig)

    # 9. Correlation heatmap
    corr_mat = pd.read_csv(TAB_DIR / "correlation_matrix_primary.csv", index_col=0)
    short_names = {
        "rice_production_tonnes": "Production (t)",
        "rice_yield_tonnes_per_ha": "Yield (t/ha)",
        "rice_harvested_area_ha": "Area (ha)",
        "annual_rainfall_mm": "Annual Rain (mm)",
        "chirps_wet_season_mm": "Wet Rain (mm)",
        "annual_mean_temperature_c": "Mean Temp (C)",
        "annual_max_temperature_c": "Max Temp (C)",
        "annual_min_temperature_c": "Min Temp (C)",
        "nasa_rel_humidity_pct": "Rel Humidity (%)",
    }
    corr_disp = corr_mat.rename(index=short_names, columns=short_names)
    fig, ax = plt.subplots(figsize=(9, 7.5))
    sns.heatmap(corr_disp, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, square=True, ax=ax)
    ax.set_title("Pearson Correlation Matrix: Rice Productivity & Climate (1981–2024, n=44)")
    _add_source(fig, "Sources: FAOSTAT QCL, CHIRPS v3.0, NASA POWER")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig09_correlation_heatmap.png")
    plt.close(fig)

    # 10. Distribution plots
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.5))
    dist_vars = [
        ("rice_production_tonnes", "Rice Production (tonnes)", "#1b7837"),
        ("rice_yield_tonnes_per_ha", "Rice Yield (tonnes/ha)", "#2166ac"),
        ("annual_rainfall_mm", "Annual Rainfall (mm, CHIRPS v3.0)", "#0570b0"),
        ("annual_mean_temperature_c", "Annual Mean Temperature (°C)", "#e31a1c"),
    ]
    for ax, (col, lbl, clr) in zip(axes.ravel(), dist_vars):
        sns.histplot(df[col], kde=True, bins=12, color=clr, ax=ax)
        ax.axvline(df[col].mean(), color="k", linestyle="--", linewidth=1.2, label=f"Mean: {df[col].mean():.2f}")
        ax.axvline(df[col].median(), color="gray", linestyle=":", linewidth=1.2, label=f"Median: {df[col].median():.2f}")
        ax.set_xlabel(lbl)
        ax.set_ylabel("Years")
        ax.legend(fontsize=8)
    fig.suptitle("Distributions of Core Agricultural & Climate Indicators (1981–2024)", fontweight="bold")
    _add_source(fig, "Sources: FAOSTAT QCL, CHIRPS v3.0, NASA POWER")
    fig.tight_layout(rect=[0, 0.025, 1, 0.96])
    fig.savefig(FIG_DIR / "fig10_distributions_box_hist.png")
    plt.close(fig)

    # 11. Annual production growth & decomposition
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    colors = ["#2ca02c" if v >= 0 else "#d62728" for v in yoy["yoy_production_pct"]]
    axes[0].bar(yoy["year"], yoy["yoy_production_pct"], color=colors, alpha=0.85)
    axes[0].axhline(0, color="k", linewidth=0.8)
    axes[0].set_title("Annual Percentage Growth in Rice Production (1982–2024)")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("YoY Change (%)")
    axes[0].grid(alpha=0.25)

    axes[1].bar(yoy["year"], yoy["area_contribution_t"] / 1e3, label="Area Expansion Effect (kt)", color="#d95f02", alpha=0.8)
    axes[1].bar(yoy["year"], yoy["yield_contribution_t"] / 1e3, bottom=0, label="Yield Change Effect (kt)", color="#2166ac", alpha=0.7)
    axes[1].axhline(0, color="k", linewidth=0.8)
    axes[1].set_title("Additive Decomposition of YoY Production Change")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Production Change (Thousand Tonnes)")
    axes[1].legend()
    axes[1].grid(alpha=0.25)
    _add_source(fig, "Source: Derived from FAOSTAT QCL (Shapley-Sun exact decomposition)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig11_annual_production_growth_and_decomposition.png")
    plt.close(fig)

    # 12. Monthly CHIRPS climatology (1981-2024)
    clim = chirps_m.groupby("month")["mean_mm"].agg(["mean", "std"]).reset_index()
    months_lbl = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.bar(clim["month"], clim["mean"], yerr=clim["std"], capsize=3, color="#3182bd", alpha=0.85, label="Monthly Mean ± 1 SD")
    ax.axvspan(4.5, 11.5, color="#deebf7", alpha=0.5, zorder=0, label="Rice Wet/Growing Season (May–Nov)")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(months_lbl)
    ax.set_title("Sierra Leone Monthly Rainfall Climatology (CHIRPS v3.0, 1981–2024)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Rainfall (mm/month)")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    _add_source(fig, "Source: CHIRPS v3.0 (528 monthly Sierra Leone masked slices)")
    fig.tight_layout(rect=[0, 0.025, 1, 1])
    fig.savefig(FIG_DIR / "fig12_chirps_monthly_climatology.png")
    plt.close(fig)

    print("Generated all 12 publication-quality figures in outputs/figures/.")


if __name__ == "__main__":
    generate_all_figures()
